# BLOCK LINE simulation 5 (13 Dec 2026): fixed map, limited platforms, everything costs money, rivals squeeze. Four weeks per game.
# Mempool Central (where every passenger arrives) and three lines: near, mid, far. Each line has 12 train slots shared with
# computer-run rival companies. The crowd is large (about 3,000 passengers a block, as real blocks hold thousands of transactions);
# when more trains serve a line than its crowd needs, every train on it runs partly empty. Rivals add trains while a line pays.
# A line's first train also needs its station built. Café and restaurant at Central earn from everyone waiting there.
# Bank: interest every block; bankrupt when debt exceeds 80% of company value plus a 20,000 starting credit.
# Fares and café spending follow real Bitcoin fee history (mempool.space). A trip cut by the block earns nothing but costs its run.
import numpy as np, json
rng=np.random.default_rng(21)
def series(p,trail=None):
    d=json.load(open(f'fees{p}.json')); f=np.array([x['avgFees'] for x in d],float); h=[x['avgHeight'] for x in d]
    v=np.array([f[i]/np.median(f[max(0,i-trail):i+1]) for i in range(len(f))])[trail:] if trail else f/np.median(f)
    return v,max(1,round((h[-1]-h[0])/len(h)))
v3,p3=series('3m'); vy,py=series('3y',trail=60)
TT=np.array([90.,180.,360.]); RUN=np.array([6.,15.,36.]); SHARE=np.array([.55,.30,.15]); SLOTS=12; C=30
def sim(v,per,strat,P=10000.,r=.003,g=.01,N=2000,T=4032,LAM=5.,FARE=(.57,1.44,3.0),UP=25.,STN=(0.,8000.,16000.),SUP=(0.,30.,60.),
        CAFE=(6000.,30.,80.),REST=(14000.,70.,180.),K=.0005,CREDIT=20000.,LIM=.8,cafe_first=True):
    FARE=np.array(FARE); STN=np.array(STN); SUP=np.array(SUP)
    lev={'careful':-1,'saver':0.,'builder':.5,'reckless':.85}[strat]
    start=rng.integers(0,len(v)-T//per-1,N)
    p=np.zeros((N,3)); p[:,0]=1; opened=np.zeros((N,3),bool); opened[:,0]=True; q=np.ones((N,3))
    cafe=np.full(N,1. if cafe_first else 0.); rest=np.zeros(N)
    debt=np.full(N,P+(CAFE[0] if cafe_first else 0)); cash=np.zeros(N)
    alive=np.ones(N,bool); bust_at=np.full(N,-1); paid_at=np.full(N,-1); inc=np.zeros(N)
    worth=lambda: .6*P*p.sum(1)+.5*(opened*STN).sum(1)+.5*(cafe*CAFE[0]+rest*REST[0])+cash
    for b in range(T):
        V=v[start+b//per]*np.exp(rng.normal(-.125,.5,N)); d=rng.exponential(600,N)
        trips=np.floor(d[:,None]/TT); dem=(d*LAM)[:,None]*SHARE
        capk=C*np.maximum(trips,.5)
        fill=np.minimum(1,dem/np.maximum(1,(p+q)*capk))
        run=p*(C*fill*FARE*V[:,None]>RUN)
        carried=run*C*trips*fill
        unmet=np.maximum(0,dem-(p+q)*C*trips).sum(1)
        shops=np.minimum(cafe*CAFE[2]+rest*REST[2],K*unmet*d/2*V)
        net=(carried*FARE).sum(1)*V-(run*(trips+1)*RUN).sum(1)-p.sum(1)*UP-(opened*SUP).sum(1)+shops-cafe*CAFE[1]-rest*REST[1]
        cash+=net*alive; inc+=net*alive
        # rivals: add a train to a line that is still paying them (fill above 60%) while slots remain
        room=(p+q)<SLOTS
        q+=room&(rng.random((N,3))<g)&(fill>.6)
        debt*=1+r
        pay=np.minimum(debt,np.maximum(0,cash-2000)); debt-=pay; cash-=pay
        neg=cash<0; debt[neg]-=cash[neg]; cash[neg]=0
        newpaid=alive&(paid_at<0)&(debt<1); paid_at[newpaid]=b
        if lev>=0 and b%6==0:
            W=worth()
            gain=(FARE*C*600/TT*np.minimum(1,(LAM*600*SHARE)/((p+q+1)*C*600/TT))-RUN*600/TT)   # what one more train would bring a block
            gain=np.where((p+q)<SLOTS,gain,-1e9); k=np.argmax(gain,1); best=gain[np.arange(N),k]
            cost=P+np.where(opened[np.arange(N),k],0,STN[k])
            worthit=best>UP+SUP[k]*(~opened[np.arange(N),k])+P*r
            if strat=='saver': ok=alive&worthit&(debt<1)&(cash>cost+2000)
            else: ok=alive&worthit&((debt+np.maximum(0,cost-cash))<lev*(W+.6*cost)+CREDIT*lev)
            m=ok; pc=np.minimum(cash[m],cost[m]); cash[m]-=pc; debt[m]+=cost[m]-pc
            opened[m,k[m]]=True; p[m,k[m]]+=1
            rm=alive&(rest==0)&(p.sum(1)>=4)&(((debt+REST[0])<lev*(W+.5*REST[0])+CREDIT*lev)|((strat=='saver')&(debt<1)&(cash>REST[0]+2000)))
            pc=np.minimum(cash[rm],REST[0]); cash[rm]-=pc; debt[rm]+=REST[0]-pc; rest[rm]=1
        bust=alive&(debt>LIM*worth()+CREDIT)
        bust_at[bust]=b; alive&=~bust; p[bust]=0
    W=worth()-debt
    a=alive
    return dict(alive=a.mean(),bust1=((bust_at>=0)&(bust_at<1008)).mean(),paid=(paid_at>=0).mean(),
                worth=np.median(W[a]) if a.any() else 0,top=np.percentile(W[a],90) if a.any() else 0,
                trains=p[a].sum(1).mean() if a.any() else 0,rivals=q[a].sum(1).mean() if a.any() else 0,
                debt_end=np.median(debt[a]) if a.any() else 0)
if __name__=='__main__':
    for name,(v,pp) in (('last 3 years',(vy,py)),('last 3 months',(v3,p3))):
        print(f'== {name}: 4 weeks, 2000 games per row; start = one train on the near line and a café, all on the loan')
        print(f"{'player':9s} {'survive':>7s} {'bust wk1':>8s} {'ever debt-free':>14s} {'debt at end':>11s} {'trains':>6s} {'rivals':>6s} {'worth median':>12s} {'top 10%':>9s}")
        for s in ('careful','saver','builder','reckless'):
            x=sim(v,pp,s)
            print(f"{s:9s} {x['alive']*100:6.0f}% {x['bust1']*100:7.0f}% {x['paid']*100:13.0f}% {x['debt_end']:11.0f} {x['trains']:6.1f} {x['rivals']:6.1f} {x['worth']:12.0f} {x['top']:9.0f}")
