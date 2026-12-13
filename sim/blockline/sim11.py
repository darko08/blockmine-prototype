# BLOCK LINE simulation 11: every item (locomotive types, wagon types, menu upgrades, vending, station items, staff) on top of 10
# BLOCK LINE simulation 10 (adds ticket prices and breakdowns to simulation 8)
# BLOCK LINE simulation 8 (13 Dec 2026): the full economy with a sensible player and a search for balanced prices.
# Everything from sim7 (locomotives + standard/first-class wagons, ageing, track wear, research workshop, café, restaurant with staff,
# cleaners, dirt and station appeal, rival companies, real Bitcoin fee history, block-cut trips, bank loan with interest) plus:
#  - a ticket has a fixed part and a fee-linked part, so a quiet mempool hurts but does not wipe a line out
#  - passengers split between companies by (seats x appeal)^0.8, so piling on seats gives less and less
#  - rivals copy success: they add trains faster on lines where you are doing well
#  - profit tax every block, so fortunes do not run away
#  - the player keeps a cash reserve for quiet stretches, hires cleaners for his expected crowd, and buys the item that pays back fastest
import numpy as np, json, sys, itertools
from sim5 import v3,p3,vy,py
TT0=np.array([90.,180.,360.]); RUN=np.array([6.,15.,36.]); SHARE=np.array([.55,.30,.15]); FARE0=np.array([.57,1.44,3.0])
BASE=dict(LOCO=8000.,WAG=1500.,FCW=3000.,STN_MID=12000.,STN_FAR=24000.,r=.003,g=.003,FARE=1.0,FIX=.4,TAX=.25,EXP=.8,
          CAFE=6000.,CAFE_UP=30.,CAFE_CAP=90.,REST=14000.,REST_UP=40.,K=.012,CLEAN_W=8.,STAFF_W=10.,CREDIT=20000.,RISK=0.,PW=0.,BANKCAP=1.,VCAP=1e9,ELAST=1.5,BRK=.0004,REPAIR=800.,MECH_W=12.)
PLAYERS={'careful':dict(lev=-1,pay=0,res=0,cl=1,pm=1.,mech=0),'saver':dict(lev=0,pay=500,res=3000,cl=1,pm=1.,mech=1),'builder':dict(lev=.35,pay=450,res=None,cl=1,pm=1.,mech=1),
         'reckless':dict(lev=.85,pay=1500,res=0,cl=1,pm=.85,mech=0),'dirty':dict(lev=.35,pay=450,res=None,cl=0,pm=1.,mech=1)}
TR=None
REC=None
ON=288
LOCOS={'standard':dict(p=1.,spd=1.,maxw=6,up=20),'mule':dict(p=.5,spd=.8,maxw=2,up=12),'regional':dict(p=1.5,spd=1.15,maxw=6,up=28),
       'express':dict(p=2.5,spd=1.4,maxw=6,up=40),'flagship':dict(p=5.,spd=1.6,maxw=8,up=60)}
def Etrips(tt): e=np.exp(-tt/600.); return e/(1-e)
def sim(v,per,strat,prm=None,N=600,T=4032,seed=1,LAM=5.,pm=None,items=(),loco='standard',prices=None,buyat=None):
    P=dict(BASE); P.update(prm or {}); S=dict(PLAYERS[strat]); IT=set(items); PR=dict(prices or {}); LT0=LOCOS[loco]; LT=LOCOS['standard']; LOCO0=P['LOCO']; O={i:np.zeros(N) for i in IT}; o=lambda i:O[i] if i in O else 0.; BUYAT=dict(buyat or {}); S['pm']=S['pm'] if pm is None else pm; rng=np.random.default_rng(seed)
    STN=np.array([0.,P['STN_MID'],P['STN_FAR']]); SUP=np.array([5.,25.,50.]); FARE=FARE0*P['FARE']
    start=rng.integers(0,len(v)-T//per-1,N); I=np.arange(N)
    lo=np.zeros((N,3)); lo[:,0]=1; ws=np.zeros((N,3)); ws[:,0]=2; wf=np.zeros((N,3)); loage=np.zeros((N,3)); opened=np.zeros((N,3),bool); opened[:,0]=True
    rs=np.full((N,3),90.); cafe=np.ones(N); rest=np.zeros(N); staff=np.zeros(N); cleaners=np.zeros(N); dirt=np.zeros(N); rstep=np.zeros(N,int); slots=np.full(N,12.)
    debt=np.full(N,P['LOCO']+2*P['WAG']+P['CAFE']); cash=np.zeros(N); alive=np.ones(N,bool); bust_at=np.full(N,-1)
    Vema=np.ones(N); pax_ema=np.full(N,300.); app_sum=np.zeros(N); taxed=np.zeros(N); dayp=np.zeros(N); nema=np.zeros(N); mechs=np.zeros(N); nbrk=np.zeros(N); lema=np.zeros((N,3)); maxdebt=debt.copy()
    def worth(): return .6*(lo*P['LOCO']*np.clip(1-loage/6048,.2,1)+ws*P['WAG']+wf*P['FCW']).sum(1)+.5*(opened*STN).sum(1)+.5*(cafe*P['CAFE']+rest*P['REST'])+cash
    def fixed(): return (lo*(20+15*loage/1008)).sum(1)+(ws+wf).sum(1)*4+(opened*SUP).sum(1)*2+cafe*P['CAFE_UP']+rest*P['REST_UP']+staff*P['STAFF_W']+cleaners*P['CLEAN_W']
    def can(cost):
        if S['lev']<0: return np.zeros(N,bool)
        res=fixed()*150 if S['res'] is None else S['res']
        if S['lev']==0: return (debt<1)&(cash>cost+res)
        L=min(S['lev'],P['BANKCAP'])                     # the bank never lends beyond its cap, however bold the player
        return (nema>0)&((debt+np.maximum(0,cost-cash))<L*(worth()+.5*cost)+P['CREDIT']*L)&(cash+np.maximum(0,P['CREDIT']*S['lev']*1.5-debt)>res)
    def pay(m,cost):
        nonlocal cash,debt
        c=np.broadcast_to(cost,(N,))[m]; pc=np.minimum(cash[m],c); cash[m]-=pc; debt[m]+=c-pc
    for b in range(T):
        sp=np.where(rstep>=2,1.25,1.)[:,None]*LT['spd']; TT=TT0/sp; act=True
        V=np.minimum(P['VCAP'],v[start+b//per]*np.exp(rng.normal(-.125,.5,N)));     # tickets follow fees, but never above VCAP x normal
        d=rng.exponential(600,N); Vema+=.01*(V-Vema)
        trips=np.floor(d[:,None]/TT); abon=.03*o('benches')+.04*o('lighting')+.03*o('board'); appeal=np.clip(1.1+abon-dirt/150,.35,1.1+abon); app_sum+=appeal
        WS=30+25*o('doubledeck'); WS=WS[:,None] if np.ndim(WS) else WS; seats=WS*ws+15*wf; my=(seats*appeal[:,None]*LT['spd']*S['pm']**(-P['ELAST']))**P['EXP']; share=np.where(seats>0,my/(my+rs**P['EXP']),0)
        dem=(d*LAM)[:,None]*SHARE; mydem=dem*share
        fcc=np.minimum(.15*mydem,15*wf*trips); nrm=np.minimum(mydem-fcc,WS*ws*trips); pax=fcc+nrm; tot=pax.sum(1)
        tick=FARE*(P['FIX']+(1-P['FIX'])*V[:,None])*S['pm']*(1-P['PW']*share**2)      # price war: the more of a line you hold, the harder rivals undercut you
        pbrk=P['BRK']*(1+2*loage/1008)*np.where(mechs[:,None]>=np.ceil(lo/6),.5,1.)
        brk=rng.binomial(lo.astype(int),np.clip(pbrk,0,1)).astype(float)        # locomotives broken this block
        lostfrac=np.where(lo>0,np.minimum(1,brk/np.maximum(lo,1)),0)
        fcc=fcc*(1-lostfrac); nrm=nrm*(1-lostfrac); pax=fcc+nrm; tot=pax.sum(1)
        fares=((fcc*4+nrm)*tick).sum(1)
        xtra=np.zeros(N); xup=np.zeros(N); xlit=np.zeros(N)
        beds=np.minimum(.15*mydem[:,2]*.8,20*lo[:,2]*trips[:,2])*(1-lostfrac[:,2]); xtra+=o('sleeper')*beds*tick[:,2]*6; xup+=o('sleeper')*lo[:,2]*4
        xtra+=o('dining')*(pax.sum(1))*.05*2.0*(P['FIX']+(1-P['FIX'])*V)*S['pm']; xup+=o('dining')*lo.sum(1)*8
        dust=(d*2.)[:,None]*SHARE*share; parcels=np.minimum(dust,80*np.minimum(lo,1)*trips)[:,:2].sum(1); xtra+=o('mail')*parcels*FARE[0]*.1; xup+=o('mail')*np.minimum(lo,1)[:,:2].sum(1)*5
        repairs=brk.sum(1)*P['REPAIR']; nbrk+=brk.sum(1)*alive
        runl=(trips+1)*(lo*RUN+(ws+wf)); runc=runl.sum(1)
        mf=np.where(rstep>=1,.7,1.)
        upl=(lo*(LT['up']+15*loage/1008)+(ws+wf)*(3+2*loage/1008))*mf[:,None]
        lnet=(fcc*4+nrm)*FARE*(P['FIX']+(1-P['FIX'])*V[:,None])*(1-P['PW']*share**2)-runl-upl
        lema+=.01*(lnet-lema)
        upk=((lo*(LT['up']+15*loage/1008)+(ws+wf)*(3+2*loage/1008))).sum(1)*mf+(opened*SUP).sum(1)*(1+b/2016)
        evb=(P['FIX']+(1-P['FIX'])*V)
        spend=P['K']*tot*np.minimum(d,1200)/60*evb*appeal
        cr=1+.25*o('coffee')+.30*o('fridge')+.20*o('beer'); cc=30*o('coffee')+35*o('fridge')+30*o('beer'); xlit+=2*o('beer')
        cc=cc+o('barista')*.5*(P['CAFE_CAP']+cc); xup+=6*o('barista')
        rr=1+.25*o('grill')+.20*o('secondcook')+.60*o('headchef')+.15*o('wine'); rc=80*o('grill')+60*o('headchef'); xup+=14*o('headchef')+7*o('waiter'); xlit+=o('wine')
        cook=45+9*o('waiter')
        for nm,rv,mg,cp,up,lit in (('v_snacks',.004,2,40,1.5,1),('v_drinks',.005,2,40,1.5,1),('v_coffee',.006,2,40,2,.5),('v_news',.002,1,20,.5,.5),('v_chargers',.004,3,40,1,0),('v_souvenir',.0015,6,20,1,0)):
            xtra+=o(nm)*np.minimum(cp,rv*tot*appeal)*mg*evb; xup+=o(nm)*up; xlit+=o(nm)*lit
        shops=np.minimum(cafe*(P['CAFE_CAP']+cc),spend*cr)+np.minimum(rest*np.minimum(staff*cook,300+rc),spend*1.5*rr)
        net=fares+xtra-xup-runc-upk-repairs-mechs*P['MECH_W']+shops-cafe*P['CAFE_UP']-rest*P['REST_UP']-staff*P['STAFF_W']-cleaners*P['CLEAN_W']
        dayp+=net
        tax=np.where(b%144==143,np.maximum(0,dayp)*P['TAX'],0); dayp=np.where(b%144==143,0,dayp); net=net-tax; taxed+=tax*alive
        cash+=net*alive; nema+=.007*(net-nema)
        if REC is not None and b%2==0: REC.append(dict(pax=pax.astype(np.float32),fcc=fcc.astype(np.float32),mydem=mydem.astype(np.float32),dem=dem.astype(np.float32),trips=trips.astype(np.float32),lo=lo.astype(np.float32),ws=ws.astype(np.float32),wf=wf.astype(np.float32),rs=rs.astype(np.float32),appeal=appeal.astype(np.float32),spend=spend.astype(np.float32),cafe=cafe.copy(),rest=rest.copy(),staff=staff.copy(),evb=evb.astype(np.float32),tick=tick.astype(np.float32),d=d.astype(np.float32),alive=alive.copy(),pax_ema=pax_ema.copy(),tot=tot.astype(np.float32),pm=S['pm']))
        if TR is not None and b%150==0: TR.append((b,round(alive.mean(),2),*[round(float(x[alive].mean()),1) for x in (fares,runc,upk,shops,staff*P['STAFF_W']+cleaners*P['CLEAN_W'],tax,net,debt,lo.sum(1),(ws+wf).sum(1),appeal,share.sum(1),rs.sum(1)/90)]))
        lm=1-.25*o('bins'); sm=1-.6*o('toilets')
        dirt=np.maximum(0,dirt+(.02*tot+3*cafe+6*rest+xlit)*lm+5*rng.poisson(tot/400)*sm-7*cleaners)
        pax_ema+=.02*(tot*600/np.maximum(d,30)-pax_ema)
        loage+=lo>0
        # rivals: add trains where they still fill up, faster where you are winning
        rfill=(dem*(1-share))/np.maximum(1,rs/30*30*np.maximum(trips,1))
        rs+=90*(((lo+rs/90)<slots[:,None])&(rng.random((N,3))<P['g']*(1+2*share))&(rfill>.6))
        debt*=1+P['r']*(1+P['RISK']*np.clip((debt-P['CREDIT'])/np.maximum(worth(),1000),0,3))      # the bank charges more the deeper in debt you are
        p_=np.minimum(debt,np.maximum(0,cash-(S['res'] if S['res'] is not None else fixed()*150)*(S['lev']>=0)-500)); debt-=p_; cash-=p_
        neg=cash<0; debt[neg]-=cash[neg]; cash[neg]=0; maxdebt=np.maximum(maxdebt,debt)
        # each company buys an item once it can pay for it from cash, keeping a reserve (a sensible player); none before day 2
        if b>=ON and IT and b%6==0:
            for i in IT:
                c=PR.get(i,0)*BUYAT.get(i,1.); m_=alive&(O[i]==0)&(cash>c+3*fixed()*6+2000)
                cash[m_]-=c; O[i][m_]=1.
        if b==ON and loco!='standard':
            LT=LT0; P['LOCO']=LOCO0*PR.get('loco_'+loco,LOCO0*LT0['p'])/LOCO0; debt[alive]+=(P['LOCO']-LOCO0)*lo.sum(1)[alive]; loage[:]=0     # the fleet is upgraded on day 2
        if b%6==0:
            exp_litter=(.02*pax_ema+3*cafe+6*rest)*(1-.25*o('bins'))+5*pax_ema/400*(1-.6*o('toilets'))
            cleaners=np.where(alive,np.ceil(exp_litter/7*1.5)*S['cl'],0)
            staff=np.where(alive,np.ceil(np.minimum(300,1.5*P['K']*pax_ema*10)/(45+9*o('waiter')))*rest,0)
            mechs=np.where(alive,np.ceil(lo.sum(1)/6)*S['mech'],0)
            old=(20+15*loage/1008)*mf[:,None]>70; k=np.argmax(loage*(lo>0),1); c=P['LOCO']*lo[I,k]
            m=alive&old[I,k]&(can(c)|((S['lev']<0)&(cash>c+2000))); pay(m,c); loage[I[m],k[m]]=0
            per_lo=lema/np.maximum(lo,1); bad=(lema<0)&(lo>1); kb=np.argmin(np.where(bad,per_lo,1e9),1); sb=alive&bad[I,kb]
            if S['lev']>=0:
                wsell=np.ceil(ws[I,kb]/np.maximum(lo[I,kb],1)); fsell=np.floor(wf[I,kb]/np.maximum(lo[I,kb],1))
                val=.5*(P['LOCO']*np.clip(1-loage[I,kb]/6048,.2,1)+wsell*P['WAG']+fsell*P['FCW'])
                cash[sb]+=val[sb]; lo[I[sb],kb[sb]]-=1; ws[I[sb],kb[sb]]-=wsell[sb]; wf[I[sb],kb[sb]]=np.maximum(0,wf[I[sb],kb[sb]]-fsell[sb]); lema[I[sb],kb[sb]]=0
            if S['lev']>=0:
                et=Etrips(TT); ev=P['FIX']+(1-P['FIX'])*Vema[:,None]
                free_n=np.maximum(0,dem.mean()*0+(600*LAM*SHARE)*share*.85-30*ws*et); free_r=np.maximum(0,(600*LAM*SHARE)*share*.15-15*wf*et)
                pw=(1-P['PW']*share**2); g_ws=np.minimum(free_n,30*et)*FARE*ev*pw-et-7; g_fc=np.minimum(free_r,15*et)*FARE*ev*4*pw-et-7
                room=((ws+wf)<LT['maxw']*lo)&opened
                newc=P['LOCO']+2*P['WAG']+np.where(opened,0,STN)
                s1=((60*appeal[:,None])**P['EXP']); s1=s1/(s1+rs**P['EXP'])
                g_lo=np.minimum(600*LAM*SHARE*s1,60*et)*FARE*ev*(1-P['PW']*np.minimum(1,share+s1)**2)-(RUN+2)*et-(50+2*7)-np.where(opened,0,SUP*2)
                g_lo=np.where((lo+rs/90)<slots[:,None],g_lo,-1)
                cost=np.concatenate([np.full((N,3),P['WAG']),np.full((N,3),P['FCW']),newc],1)
                gain=np.concatenate([np.where(room,g_ws,-1),np.where(room,g_fc,-1),g_lo],1)*(1-P['TAX'])
                payback=np.where(gain>0,cost/np.maximum(gain,1e-9),1e9); j=np.argmin(payback,1)
                m=alive&(payback[I,j]<S['pay'])&can(cost[I,j]); k=j%3; t=j//3; pay(m,cost[I,j])
                a=m&(t==0); ws[I[a],k[a]]+=1
                a=m&(t==1); wf[I[a],k[a]]+=1
                a=m&(t==2); lo[I[a],k[a]]+=1; ws[I[a],k[a]]+=2; opened[I[a],k[a]]=True
                n=lo.sum(1)
                a=alive&(rest==0)&(n>=3)&can(P['REST']); pay(a,P['REST']); rest[a]=1
                rc=np.array([12000.,8000.,12000.,18000.,1e12])[np.minimum(rstep,4)]
                a=alive&(rstep<4)&(n>=4+rstep)&can(rc); pay(a,rc); rstep[a]+=1; slots[a&(rstep==4)]=16
        bust=alive&(debt>.8*worth()+P['CREDIT']); bust_at[bust]=b; alive&=~bust
        for arr in (lo,ws,wf): arr[bust]=0
        cafe[bust]=0; rest[bust]=0; cleaners[bust]=0; staff[bust]=0
    W=worth()-debt; a=alive; f=lambda x: float(np.median(x[a])) if a.any() else 0.
    return dict(alive=a.mean(),bust1=((bust_at>=0)&(bust_at<1008)).mean(),indebt=(debt[a]>1).mean() if a.any() else 0,
        worth=f(W),top=float(np.percentile(W[a],90)) if a.any() else 0.,lo=lo[a].sum(1).mean() if a.any() else 0,
        wag=(ws+wf)[a].sum(1).mean() if a.any() else 0,fc=wf[a].sum(1).mean() if a.any() else 0,cl=f(cleaners),appeal=f(app_sum/T),
        rs=rstep[a].mean() if a.any() else 0,rest=rest[a].mean() if a.any() else 0,maxdebt=f(maxdebt),brk=nbrk[a].mean() if a.any() else 0,Wall=worth()-debt,alive_mask=alive,owned={i:float(O[i][a].mean()) if a.any() else 0 for i in O})
def score(R):
    c,s,b,k,d=(R[x] for x in ('careful','saver','builder','reckless','dirty'))
    pen=0
    pen+=abs(c['bust1']-.25)*4                                  # careful: hard first week, about 1 in 4 fails
    pen+=abs(b['alive']-.55)*3                                  # builder survives about half the time
    pen+=max(0,.30-s['alive'])*3+max(0,s['alive']-.70)*3        # saver between
    pen+=max(0,k['alive']-.20)*3                                # reckless rarely survives
    ratio=b['worth']/max(1,c['worth']); pen+=abs(np.log(max(ratio,.1)/3))      # builder ends about 3x the careful player
    pen+=max(0,np.log(max(k['top'],1)/max(1,c['worth']*10)))   # no runaway: reckless top 10% under 10x careful
    pen+=max(0,d['alive']-b['alive']*.5)*3                      # dirty stations: at most half the builder's survival
    pen+=max(0,.25-b['indebt'])*2                               # the loan still matters at the end
    return pen
if __name__=='__main__' and sys.argv[1:2]==['search']:
    from multiprocessing import Pool
    grid=[dict(FARE=f,LOCO=12000.,r=r,TAX=.4,g=.003,PW=pw,CREDIT=20000.) for f in (1.2,1.3,1.45,1.6) for r in (.002,.003) for pw in (0.,.4,.6)]
    rng=np.random.default_rng(3); idx=np.arange(len(grid))
    def ev(prm):
        R={s:sim(vy,py,s,prm,N=250,T=2016,seed=7) for s in PLAYERS}
        return score(R),prm,{s:(round(R[s]['alive'],2),round(R[s]['bust1'],2),int(R[s]['worth'])) for s in R}
    with Pool(2) as pool: out=pool.map(ev,[grid[i] for i in idx])
    out.sort(key=lambda x:x[0])
    for sc,prm,r in out[:8]: print(round(sc,2),prm,r)
    json.dump([o[1] for o in out[:3]],open('best_prm.json','w'))

def scaled(k=3,r=.0012,fare=1.45,credit=12000.,**kw):
    d=dict(FARE=fare,LOCO=12000.*k,WAG=1500.*k,FCW=3000.*k,STN_MID=12000.*k,STN_FAR=24000.*k,CAFE=6000.*k,REST=14000.*k,REPAIR=800.*k,
           r=r,TAX=.4,g=.003,BANKCAP=.5,CREDIT=credit*k,VCAP=3.); d.update(kw); return d
