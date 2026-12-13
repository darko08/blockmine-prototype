# BLOCK LINE simulation 7 (13 Dec 2026). Four weeks per game, real Bitcoin fee history (mempool.space) for fares and spending.
# Map: Mempool Central and three lines (near/mid/far, round trips 90/180/360 s). 12 train slots per line, shared with rival companies.
# A train = locomotive (6,000) + up to 6 wagons: standard (1,200, 30 seats) or first class (2,500, 15 seats, only the richest 15% of
# passengers - the high-fee transactions - who pay 4x). Opening a line: station + track (mid 5,000+5,000, far 10,000+10,000).
# Passengers pick a company by seats x station appeal. Appeal falls with dirt: passengers drop litter, the café and restaurant add more,
# and now and then someone is sick. Cleaners (wage 8/block) remove dirt. Restaurant needs staff (wage 10/block each, each serves up to 45).
# Ageing: locomotive upkeep 20 + 15 per week of age, wagon upkeep 3 + 2 per week, track upkeep grows with traffic carried.
# Research workshop (12,000, upkeep 30) unlocks in order: cheaper maintenance (8,000), faster locomotives (12,000), longer platforms (+4 slots, 18,000).
# A trip cut short by the block earns nothing but costs its run. Bank: interest 0.3%/block, bankrupt above 80% of company value + 20,000.
import numpy as np, json
from sim5 import v3,p3,vy,py
rng=np.random.default_rng(77)
TRACE=None
TT0=np.array([90.,180.,360.]); RUN=np.array([6.,15.,36.]); SHARE=np.array([.55,.30,.15]); FARE=np.array([.57,1.44,3.0])
LOCO,WAG,FCW=6000.,1200.,2500.; STN=np.array([0.,10000.,20000.]); SUP=np.array([5.,25.,50.])
CAFE=(6000.,30.,80.); REST=(14000.,40.); RSTUDY=(12000.,30.); RSTEP=(8000.,12000.,18000.)
def Etrips(tt): e=np.exp(-tt/600.); return e/(1-e)
def sim(v,per,strat,N=800,T=4032,r=.003,g=.002,LAM=5.,clean=True,CREDIT=20000.,LIM=.8,DIRT_PER_PAX=.02,K=.0008):
    lev={'careful':-1,'saver':0.,'builder':.5,'reckless':.85}[strat]
    start=rng.integers(0,len(v)-T//per-1,N); I=np.arange(N)
    lo=np.zeros((N,3)); lo[:,0]=1; ws=np.zeros((N,3)); ws[:,0]=2; wf=np.zeros((N,3))
    loage=np.zeros((N,3)); wage_=np.zeros((N,3)); opened=np.zeros((N,3),bool); opened[:,0]=True
    q=np.ones((N,3)); cafe=np.ones(N); rest=np.zeros(N); staff=np.zeros(N); cleaners=np.zeros(N); dirt=np.zeros(N)
    research=np.zeros(N); rstep=np.zeros(N,int); slots=np.full(N,12.); trk=np.zeros((N,3))
    debt=np.full(N,LOCO+2*WAG+CAFE[0]); cash=np.zeros(N)
    alive=np.ones(N,bool); bust_at=np.full(N,-1); appeal_sum=np.zeros(N); paid=np.zeros(N,bool)
    def worth():
        return (.6*(lo*LOCO*np.clip(1-loage/6048,.2,1)+(ws*WAG+wf*FCW)*np.clip(1-wage_/6048,.2,1))).sum(1)+.5*(opened*STN).sum(1)+.5*(cafe*CAFE[0]+rest*REST[0]+research*RSTUDY[0])+cash
    def borrow_ok(cost):
        if strat=='saver': return (debt<1)&(cash>cost+2000)
        if strat=='careful': return np.zeros(N,bool)
        return (debt+np.maximum(0,cost-cash))<lev*(worth()+.5*cost)+CREDIT*lev
    def pay(m,cost):
        nonlocal cash,debt
        c=np.broadcast_to(cost,(N,))[m]; pc=np.minimum(cash[m],c); cash[m]-=pc; debt[m]+=c-pc
    for b in range(T):
        TT=TT0*np.where(rstep[:,None]>=2,.8,1.)
        V=v[start+b//per]*np.exp(rng.normal(-.125,.5,N)); d=rng.exponential(600,N)
        trips=np.floor(d[:,None]/TT)
        appeal=np.clip(1.1-dirt/150,.35,1.1); appeal_sum+=appeal
        seats=30*ws+15*wf; rseats=90*q
        dem=(d*LAM)[:,None]*SHARE
        myshare=np.where(seats>0,seats*appeal[:,None]/(seats*appeal[:,None]+rseats),0)
        mydem=dem*myshare; rich=.15*mydem
        fcc=np.minimum(rich,15*wf*trips); norm=np.minimum(mydem-fcc,30*ws*trips)
        pax=fcc+norm
        fares=((fcc*4+norm)*FARE).sum(1)*V
        runc=((trips+1)*lo*(RUN+ (ws+wf)*1.)).sum(1)
        maint=.7 if True else 1
        mf=np.where(rstep>=1,.7,1.)
        upk=((lo*(20+15*loage/1008)+(ws+wf)*(3+2*wage_/1008))).sum(1)*mf+(opened*SUP).sum(1)+(opened*SUP).sum(1)*(b/2016)
        tot=pax.sum(1)
        shops_c=np.minimum(cafe*CAFE[2],K*tot*d/60*V*appeal)
        shops_r=np.minimum(rest*np.minimum(staff*45,250),K*1.5*tot*d/60*V*appeal)
        wages=staff*10+cleaners*8
        net=fares-runc-upk+shops_c+shops_r-cafe*CAFE[1]-rest*REST[1]-wages-research*RSTUDY[1]
        cash+=net*alive; trk+=pax
        if TRACE is not None and b<300 and b%50==0: TRACE.append((b,alive.mean(),fares[alive].mean(),runc[alive].mean(),upk[alive].mean(),shops_c[alive].mean(),wages[alive].mean(),net[alive].mean(),debt[alive].mean(),cleaners[alive].mean(),q[alive].mean(0).round(1).tolist(),myshare[alive].mean(0).round(2).tolist(),(LIM*worth()+CREDIT)[alive].mean()))
        # dirt: litter from passengers and shops, now and then someone is sick; cleaners remove 7 each
        dirt+=DIRT_PER_PAX*tot+3*cafe+6*rest+5*rng.poisson(tot/400)
        dirt=np.maximum(0,dirt-7*cleaners)
        loage+=lo>0; wage_+=(ws+wf)>0
        rivals_full=(q*90*trips)<dem*(1-myshare)*1.1
        q+=((lo+q)<slots[:,None])&(rng.random((N,3))<g)&rivals_full
        debt*=1+r
        p_=np.minimum(debt,np.maximum(0,cash-2000)); debt-=p_; cash-=p_
        neg=cash<0; debt[neg]-=cash[neg]; cash[neg]=0; paid|=alive&(debt<1)
        if b%6==0:
            # staff decisions (every strategy): cleaners keep appeal up; restaurant staff to its demand
            if clean:
                need=np.ceil((DIRT_PER_PAX*tot+3*cafe+6*rest+5*tot/400)*600/np.maximum(d,60)/7*.5+.5)
                cleaners=np.where(alive,np.where(dirt>40,np.maximum(cleaners,need),np.minimum(cleaners,need)),0)
            want=np.ceil(np.minimum(250,K*1.5*tot*300/60*V)/45)*rest; staff=np.where(alive,want,0)
            # old locomotives: replace the oldest line's locomotives when upkeep passes 65/block
            old=(20+15*loage/1008)*np.where(rstep>=1,.7,1)[:,None]>65
            k=np.argmax(loage*(lo>0),1); m=alive&old[I,k]&borrow_ok(LOCO*lo[I,k]) if strat!='careful' else alive&old[I,k]&(cash>LOCO+2000)
            pay(m,LOCO*lo[I,k]); loage[I[m],k[m]]=0
            if lev>=0:
                et=Etrips(TT)
                # value of each option per block, minus its upkeep, divided by price -> buy the best one if worth it
                free_norm=np.maximum(0,mydem*.85-30*ws*et)          # passengers he could still carry
                free_rich=np.maximum(0,mydem*.15-15*wf*et)
                g_ws=np.minimum(free_norm,30*et)*FARE-3; g_fc=np.minimum(free_rich,15*et)*FARE*4-3
                cap_ok=(ws+wf)<6*lo
                g_ws=np.where(cap_ok&opened,g_ws,-1e9)/WAG; g_fc=np.where(cap_ok&opened,g_fc,-1e9)/FCW
                newcost=LOCO+2*WAG+np.where(opened,0,STN)
                lineshare=dem*(60*appeal[:,None]/(60*appeal[:,None]+rseats+seats))
                g_lo=(np.minimum(lineshare,60*et)*FARE-RUN*et-26-np.where(opened,0,SUP))
                g_lo=np.where((lo+q)<slots[:,None],g_lo,-1e9)/newcost
                opts=np.concatenate([g_ws,g_fc,g_lo],1); j=np.argmax(opts,1); best=opts[I,j]
                cost=np.concatenate([np.full((N,3),WAG),np.full((N,3),FCW),newcost],1)[I,j]
                m=alive&(best>r*1.3)&borrow_ok(cost)
                k=j%3; typ=j//3
                pay(m,cost)
                a=m&(typ==0); ws[I[a],k[a]]+=1
                a=m&(typ==1); wf[I[a],k[a]]+=1
                a=m&(typ==2); lo[I[a],k[a]]+=1; ws[I[a],k[a]]+=2; opened[I[a],k[a]]=True
                # restaurant once there are 3 locomotives; research workshop and its steps once there are 5
                n=lo.sum(1)
                a=alive&(rest==0)&(n>=3)&borrow_ok(REST[0]); pay(a,REST[0]); rest[a]=1
                a=alive&(research==0)&(n>=5)&borrow_ok(RSTUDY[0]); pay(a,RSTUDY[0]); research[a]=1
                c=np.array(RSTEP+(1e12,))[np.minimum(rstep,3)]
                a=alive&(research==1)&(rstep<3)&(n>=6)&borrow_ok(c); pay(a,c); rstep[a]+=1; slots[a&(rstep==3)]=16
        bust=alive&(debt>LIM*worth()+CREDIT); bust_at[bust]=b; alive&=~bust
        lo[bust]=0; ws[bust]=0; wf[bust]=0; cafe[bust]=0; rest[bust]=0; research[bust]=0; cleaners[bust]=0; staff[bust]=0
    W=worth()-debt; a=alive; f=lambda x: np.median(x[a]) if a.any() else 0
    return dict(alive=a.mean(),bust1=((bust_at>=0)&(bust_at<1008)).mean(),indebt=(debt[a]>1).mean() if a.any() else 0,
        worth=f(W),top=np.percentile(W[a],90) if a.any() else 0,lo=lo[a].sum(1).mean() if a.any() else 0,
        ws=ws[a].sum(1).mean() if a.any() else 0,wf=wf[a].sum(1).mean() if a.any() else 0,cl=f(cleaners),
        appeal=f(appeal_sum/T),rs=rstep[a].mean() if a.any() else 0,rest=rest[a].mean() if a.any() else 0)
if __name__=='__main__':
    for label,kw in (('cleaners hired as needed',{}),('no cleaners (dirty stations)',dict(clean=False))):
        for name,(v,pp) in (('last 3 years',(vy,py)),('last 3 months',(v3,p3))):
            print(f'== {label}; {name}; 4 weeks; 800 games per row')
            print(f"{'player':9s} {'survive':>7s} {'bust wk1':>8s} {'in debt end':>11s} {'locos':>5s} {'wagons':>6s} {'1st cl':>6s} {'cleaners':>8s} {'appeal':>6s} {'research':>8s} {'worth median':>12s} {'top 10%':>9s}")
            for s in ('careful','saver','builder','reckless'):
                x=sim(v,pp,s,**kw)
                print(f"{s:9s} {x['alive']*100:6.0f}% {x['bust1']*100:7.0f}% {x['indebt']*100:10.0f}% {x['lo']:5.1f} {x['ws']:6.1f} {x['wf']:6.1f} {x['cl']:8.0f} {x['appeal']:6.2f} {x['rs']:8.1f} {x['worth']:12.0f} {x['top']:9.0f}")
