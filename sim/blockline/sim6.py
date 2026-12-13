# BLOCK LINE simulation 6 (13 Dec 2026): sim5 plus TRACKS and TRAIN AGEING.
# Tracks: each line needs its track built (near 4,000, mid 10,000, far 20,000, longer = dearer) and pays track upkeep every block
# (10 / 20 / 40). The near track is part of the starting loan.
# Ageing: a train's upkeep starts at 25 a block and rises by 25 for every week (1,008 blocks) of age. Old trains are replaced
# (bought new, the old one sold for 1,000) when the owner can afford it under his rule, or scrapped when they lose money.
import numpy as np, json
from sim5 import series, v3,p3,vy,py
rng=np.random.default_rng(33)
TT=np.array([90.,180.,360.]); RUN=np.array([6.,15.,36.]); SHARE=np.array([.55,.30,.15]); SLOTS=12; C=30
def sim(v,per,strat,P=10000.,r=.003,g=.002,N=1000,T=4032,LAM=5.,FARE=(.57,1.44,3.0),UP0=25.,AGE=25./1008,
        STN=(0.,8000.,16000.),SUP=(0.,30.,60.),TRK=(4000.,10000.,20000.),TUP=(10.,20.,40.),
        CAFE=(6000.,30.,80.),REST=(14000.,70.,180.),K=.0005,CREDIT=20000.,LIM=.8,SCRAP=1000.,ageing=True,tracks=True):
    FARE=np.array(FARE); STN=np.array(STN); SUP=np.array(SUP); TRK=np.array(TRK)*tracks; TUP=np.array(TUP)*tracks
    lev={'careful':-1,'saver':0.,'builder':.5,'reckless':.85}[strat]
    start=rng.integers(0,len(v)-T//per-1,N)
    age=np.full((N,3,SLOTS),-1.); age[:,0,0]=0            # -1 = no train in that slot
    opened=np.zeros((N,3),bool); opened[:,0]=True; q=np.ones((N,3))
    cafe=np.ones(N); rest=np.zeros(N); debt=np.full(N,P+CAFE[0]+TRK[0]); cash=np.zeros(N)
    alive=np.ones(N,bool); bust_at=np.full(N,-1); paid_at=np.full(N,-1); repl=np.zeros(N); upk=np.zeros(N)
    pcount=lambda: (age>=0).sum(2).astype(float)
    worth=lambda: (P*np.clip(1-age/4032,.1,1)*(age>=0)).sum((1,2))*.6+.5*(opened*(STN+TRK)).sum(1)+.5*(cafe*CAFE[0]+rest*REST[0])+cash
    def buy(m,k,cost):
        nonlocal cash,debt
        pc=np.minimum(cash[m],cost[m]); cash[m]-=pc; debt[m]+=cost[m]-pc
    for b in range(T):
        p=pcount()
        V=v[start+b//per]*np.exp(rng.normal(-.125,.5,N)); d=rng.exponential(600,N)
        trips=np.floor(d[:,None]/TT); dem=(d*LAM)[:,None]*SHARE; capk=C*np.maximum(trips,.5)
        fill=np.minimum(1,dem/np.maximum(1,(p+q)*capk))
        run=p*(C*fill*FARE*V[:,None]>RUN); carried=run*C*trips*fill
        unmet=np.maximum(0,dem-(p+q)*C*trips).sum(1)
        shops=np.minimum(cafe*CAFE[2]+rest*REST[2],K*unmet*d/2*V)
        tu=((UP0+(AGE*age if ageing else 0))*(age>=0)).sum((1,2)); upk+=tu*alive
        net=(carried*FARE).sum(1)*V-(run*(trips+1)*RUN).sum(1)-tu-(opened*(SUP+TUP)).sum(1)+shops-cafe*CAFE[1]-rest*REST[1]
        cash+=net*alive
        age[age>=0]+=1
        room=(p+q)<SLOTS; q+=room&(rng.random((N,3))<g)&(fill>.6)
        debt*=1+r
        pay=np.minimum(debt,np.maximum(0,cash-2000)); debt-=pay; cash-=pay
        neg=cash<0; debt[neg]-=cash[neg]; cash[neg]=0
        newpaid=alive&(paid_at<0)&(debt<1); paid_at[newpaid]=b
        if b%6==0:
            W=worth(); p=pcount()
            per_train=FARE*C*600/TT*np.minimum(1,(LAM*600*SHARE)/((p+q)*C*600/TT+1e-9))-RUN*600/TT     # what a train on that line brings a block
            # old trains: replace if he can, otherwise scrap one that loses money
            if ageing:
                oldest=age.max(2); k=np.argmax(oldest,1); a_=oldest[np.arange(N),k]; slot=np.argmax(age[np.arange(N),k],1)
                loses=(UP0+AGE*a_)>per_train[np.arange(N),k]
                cost=np.full(N,P-SCRAP)
                if strat=='careful': can=alive&loses&(cash>cost+2000)
                elif strat=='saver': can=alive&loses&(((debt<1)&(cash>cost+2000)))
                else: can=alive&loses&((debt+np.maximum(0,cost-cash))<max(lev,.3)*(W+.6*P)+CREDIT*max(lev,.3))
                buy(can,k,cost); age[np.arange(N)[can],k[can],slot[can]]=0; repl+=can
                scrap=alive&loses&~can&(a_>2016)
                age[np.arange(N)[scrap],k[scrap],slot[scrap]]=-1; cash[scrap]+=SCRAP
            if lev>=0:
                p=pcount()
                gain=FARE*C*600/TT*np.minimum(1,(LAM*600*SHARE)/((p+q+1)*C*600/TT))-RUN*600/TT
                gain=np.where((p+q)<SLOTS,gain,-1e9); k=np.argmax(gain,1); best=gain[np.arange(N),k]
                newl=~opened[np.arange(N),k]
                cost=P+np.where(newl,STN[k]+TRK[k],0)
                worthit=best>UP0+(SUP[k]+TUP[k])*newl+P*r
                if strat=='saver': ok=alive&worthit&(debt<1)&(cash>cost+2000)
                else: ok=alive&worthit&((debt+np.maximum(0,cost-cash))<lev*(W+.6*cost)+CREDIT*lev)
                free=age[np.arange(N),k]<0; slot=np.argmax(free,1); ok&=free.any(1)
                buy(ok,k,cost); opened[np.arange(N)[ok],k[ok]]=True; age[np.arange(N)[ok],k[ok],slot[ok]]=0
                p=pcount()
                rm=alive&(rest==0)&(p.sum(1)>=4)&(((debt+REST[0])<lev*(W+.5*REST[0])+CREDIT*lev)|((strat=='saver')&(debt<1)&(cash>REST[0]+2000)))
                buy(rm,None,np.full(N,REST[0])); rest[rm]=1
        bust=alive&(debt>LIM*worth()+CREDIT)
        bust_at[bust]=b; alive&=~bust; age[bust]=-1
    W=worth()-debt; a=alive; p=pcount()
    f=lambda x: np.median(x[a]) if a.any() else 0
    return dict(alive=a.mean(),bust1=((bust_at>=0)&(bust_at<1008)).mean(),late=(bust_at>=1008).mean(),paid=(paid_at>=0).mean(),
                indebt=(debt[a]>1).mean() if a.any() else 0,debt_end=f(debt),trains=p[a].sum(1).mean() if a.any() else 0,
                worth=f(W),top=np.percentile(W[a],90) if a.any() else 0,repl=f(repl),upk=f(upk/T))
if __name__=='__main__':
    for label,kw in (('before: no tracks, no ageing',dict(ageing=False,tracks=False)),('tracks only',dict(ageing=False)),('tracks and ageing',{})):
        print(f'== {label}; last 3 years of real fees; 4 weeks; 1000 games per row')
        print(f"{'player':9s} {'survive':>7s} {'bust wk1':>8s} {'bust later':>10s} {'in debt at end':>14s} {'trains':>6s} {'replaced':>8s} {'upkeep/blk':>10s} {'worth median':>12s} {'top 10%':>9s}")
        for s in ('careful','saver','builder','reckless'):
            x=sim(vy,py,s,**kw)
            print(f"{s:9s} {x['alive']*100:6.0f}% {x['bust1']*100:7.0f}% {x['late']*100:9.0f}% {x['indebt']*100:13.0f}% {x['trains']:6.1f} {x['repl']:8.0f} {x['upk']:10.0f} {x['worth']:12.0f} {x['top']:9.0f}")
