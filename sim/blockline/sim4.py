# BLOCK LINE simulation 4 (13 Dec 2026): grow or be squeezed. Four weeks per game.
# Mempool Central, destinations near/mid/far. Computer-run rival lines keep adding trains, and passengers board in proportion to
# the trains serving each destination, so a line that stops growing loses its share while its upkeep stays. The bank loan is a
# credit line: interest every block; bankrupt when debt exceeds 80% of what the company is worth (trains, stations, shops at resale).
# Fares and café spending follow real Bitcoin fee history (mempool.space). A train still on its trip when the block comes earns nothing.
import numpy as np, json
rng=np.random.default_rng(9)
def series(p,trail=None):
    d=json.load(open(f'fees{p}.json')); f=np.array([x['avgFees'] for x in d],float); h=[x['avgHeight'] for x in d]
    v=np.array([f[i]/np.median(f[max(0,i-trail):i+1]) for i in range(len(f))])[trail:] if trail else f/np.median(f)
    return v,max(1,round((h[-1]-h[0])/len(h)))
TT=np.array([90.,180.,360.]); FARE=np.array([.7,2.2,8.]); RUN=np.array([6.,15.,36.]); SHARE=np.array([.55,.30,.15])
P=10000.; STN=np.array([0.,8000.,16000.]); CAFE=(6000.,40.,250.); REST=(14000.,90.,600.)
def sim(v,per,strat,r=.003,g=.004,N=2000,T=4032,LAM=5.,K=.002,C=30,UP=25.,SUP=np.array([0.,40.,80.]),LIM=.8,CREDIT=20000.):
    lev={'careful':-1,'saver':0.,'builder':.45,'reckless':.75}[strat]
    start=rng.integers(0,len(v)-T//per-1,N)
    p=np.zeros((N,3)); p[:,0]=1; opened=np.zeros((N,3),bool); opened[:,0]=True; q=np.ones((N,3))
    cafe=np.ones(N); rest=np.zeros(N); debt=np.full(N,P+CAFE[0]); cash=np.zeros(N)
    alive=np.ones(N,bool); bust_at=np.full(N,-1); debtfree=np.zeros(N)
    worth=lambda: .6*P*p.sum(1)+.5*(opened*STN).sum(1)+.5*(cafe*CAFE[0]+rest*REST[0])+cash
    for b in range(T):
        V=v[start+b//per]*np.exp(rng.normal(-.125,.5,N)); d=rng.exponential(600,N)
        trips=np.floor(d[:,None]/TT); dem=(d*LAM)[:,None]*SHARE
        capk=C*np.maximum(trips,1)
        # rivals add trains, mostly where the platforms are still crowded, a little everywhere
        crowded=dem>(p+q)*capk
        q+=rng.random((N,3))<g*(np.where(crowded,2.5,.5))
        fill=np.minimum(1,dem/np.maximum(1,(p+q)*capk))          # passengers board whichever train is there; a crowded market fills every train
        run=p*(C*fill*FARE*V[:,None]>RUN)
        carried=run*C*trips*fill
        mine=p*capk*fill+0*dem
        wait=(carried*TT/2).sum(1)+np.maximum(0,dem*p/(p+q)-carried).sum(1)*d/2
        shops=np.minimum(cafe*CAFE[2]+rest*REST[2],K*wait*V)
        cash+=(carried*FARE).sum(1)*V-(run*(trips+1)*RUN).sum(1)-p.sum(1)*UP-(opened*SUP).sum(1)+shops-cafe*CAFE[1]-rest*REST[1]
        cash*=alive
        debt*=1+r
        pay=np.minimum(debt,np.maximum(0,cash-2000)); debt-=pay; cash-=pay
        neg=cash<0; debt[neg]-=cash[neg]; cash[neg]=0
        debtfree+=(debt<1)&alive
        # growth: buy the next thing if debt after buying stays under his leverage (saver: only with cash and no debt)
        if lev>=0 and b%6==0:
            W=worth()
            gain=FARE*np.minimum(1,(LAM*600*SHARE)/((p+q+1)*C*600/TT))*np.where(opened,1,.6)/TT                 # what one more train would add at each destination
            k=np.argmax(gain,1); cost=P+np.where(opened[np.arange(N),k],0,STN[k])
            if strat=='saver': ok=alive&(debt<1)&(cash>cost+2000)
            else: ok=alive&((debt+np.maximum(0,cost-cash))<lev*(W+.6*cost)+CREDIT*lev)
            m=ok; pay_c=np.minimum(cash[m],cost[m]); cash[m]-=pay_c; debt[m]+=cost[m]-pay_c
            opened[m,k[m]]=True; p[m,k[m]]+=1
            rm=alive&(rest==0)&(p.sum(1)>=5)&(debt+REST[0]<max(lev,.3)*(W+.5*REST[0])); rest[rm]=1; debt[rm]+=REST[0]
        bust=alive&(debt>LIM*worth()+CREDIT)
        bust_at[bust]=b; alive&=~bust; p[bust]=0
    W=worth()-debt
    return dict(alive=alive.mean(),bust1=(bust_at>=0).mean()-((bust_at>=1008)).mean(),late=(bust_at>=1008).mean(),
                worth=np.median(W[alive]) if alive.any() else 0,top=np.percentile(W[alive],90) if alive.any() else 0,
                free=(debtfree/T)[alive].mean() if alive.any() else 0,trains=p[alive].sum(1).mean() if alive.any() else 0,share=None)
v3,p3=series('3m'); vy,py=series('3y',trail=60)
