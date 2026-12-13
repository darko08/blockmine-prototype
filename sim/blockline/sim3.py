# BLOCK LINE simulation 2 (13 Dec 2026): Mempool Central + destinations by distance + an expensive bank loan with a term.
# All passengers arrive at Mempool Central. Each wants a near, mid or far destination (55/30/15% of the crowd); rival lines take 30%.
# A train serves one destination, round trip 90/180/360 s, 30 seats. A trip still running when the block comes earns nothing
# (those passengers were confirmed elsewhere) but its running cost is paid. Fares 1/2.5/6 x real fee level (mempool.space history) x block noise.
# The bank lends the first train. Interest every block. The whole debt is due after one week (1008 blocks); debt above the limit = bankrupt.
import numpy as np, json, statistics as S, sys
rng=np.random.default_rng(5)
def series(p,trail=None):
    d=json.load(open(f'fees{p}.json')); f=np.array([x['avgFees'] for x in d],float); h=[x['avgHeight'] for x in d]
    if trail: v=np.array([f[i]/np.median(f[max(0,i-trail):i+1]) for i in range(len(f))])[trail:]
    else: v=f/np.median(f)
    return v,max(1,round((h[-1]-h[0])/len(h)))
TT=np.array([90.,180.,360.]); FARE=np.array([1.,2.5,6.]); RUN=np.array([6.,15.,36.]); SHARE=np.array([.55,.30,.15])
def sim(v,per,strat,P,r,N=4000,T=1008,LAM=.5,RIV=.3,UP=None,ST=None,LIM=1.6,C=30,cafe=None,K=.006,CAFE=(6000,40,250),REST=(14000,90,600)):
    UP=P*.004 if UP is None else UP                      # upkeep per train per block
    ST=np.array([0,P*.8,P*1.6]) if ST is None else ST     # price of opening the mid and far stations
    start=rng.integers(0,len(v)-T//per-1,N)
    tr=np.zeros((N,3)); tr[:,0]=1; opened=np.array([[1,0,0]]*N,bool); debt=np.full(N,float(P)); cash=np.zeros(N); borrowed=np.full(N,float(P))
    if strat=='bold':   # borrows on day one for the mid station and a second train there
        opened[:,1]=True; tr[:,1]=1; debt+=ST[1]+P; borrowed+=ST[1]+P
    if strat=='reckless':
        opened[:,1:]=True; tr[:,1]=1; tr[:,2]=1; debt+=ST[1]+ST[2]+2*P; borrowed+=ST[1]+ST[2]+2*P
    # cafe / restaurant at Mempool Central: price, upkeep per block, most it can take per block. Passengers spend K points per second
    # they wait, times the fee level (busy mempool = richer crowd). Carried passengers waited about half a round trip; the ones the
    # block took waited from arrival to the block, about half the block.
    shop=np.zeros(N); shopcap=np.zeros(N); shopup=np.zeros(N)
    if cafe in('cafe_loan','both_loan'):
        shop[:]=1; shopcap[:]=CAFE[2]; shopup[:]=CAFE[1]; debt+=CAFE[0]; borrowed+=CAFE[0]
    if cafe=='both_loan':
        shopcap+=REST[2]; shopup+=REST[1]; debt+=REST[0]; borrowed+=REST[0]
    shopin=np.zeros(N)
    alive=np.ones(N,bool); paid=np.zeros(N,bool); paid_at=np.full(N,-1)
    for b in range(T):
        V=v[start+b//per]*np.exp(rng.normal(-.125,.5,N)); d=rng.exponential(600,N)
        trips=np.floor(d[:,None]/TT)                     # finished trips per train
        dem=(d*LAM*(1-RIV))[:,None]*SHARE
        run=tr.copy()
        if strat!='reckless':                            # he parks trains that would lose money on this block's fares
            run*= (C*FARE*V[:,None]*np.minimum(1,dem/np.maximum(1,C*tr*np.maximum(trips,1)))>RUN)
        carried=np.minimum(dem,run*C*trips)
        unfinished=(run*(trips+1)).sum(1)                # every trip started is paid for, the one cut by the block earns nothing
        waitsec=(carried*TT/2).sum(1)+(dem-carried).sum(1)*d/2
        shopin+=np.minimum(shopcap,K*waitsec*V)*(shop>0)
        cash+=(carried*FARE).sum(1)*V-(run*(trips+1)*RUN).sum(1)-tr.sum(1)*UP+np.minimum(shopcap,K*waitsec*V)*(shop>0)-shopup
        if cafe=='cafe_cash':
            m=(shop==0)&(cash>CAFE[0]*1.1); shop[m]=1; shopcap[m]=CAFE[2]; shopup[m]=CAFE[1]; cash[m]-=CAFE[0]
        debt*=1+r
        pay=np.minimum(debt,np.maximum(0,cash-(0 if strat=='careful' else P*.3))); 
        if strat in('bold','reckless'): pay=np.where(b<T*.6,np.minimum(pay,debt*.02),pay)   # reinvests first, repays late
        debt-=pay; cash-=pay; neg=cash<0; debt[neg]-=cash[neg]; cash[neg]=0
        # growth
        if strat in('steady','bold'):
            can=alive&(~paid)&(cash>P*1.2)
            nxt=np.where(~opened[:,1],1,np.where(~opened[:,2],2,-1))
            op=can&(nxt>0)&(cash>ST[np.clip(nxt,0,2)]+P)
            for k in(1,2):
                m=op&(nxt==k); opened[m,k]=True; cash[m]-=ST[k]+P; tr[m,k]+=1
        bust=alive&(debt>LIM*borrowed); alive&=~bust; tr[bust]=0; cash[bust]=0
        newpaid=alive&(~paid)&(debt<=0.5); paid|=newpaid; paid_at[newpaid]=b
    return dict(paid=paid.mean(),bust=1-alive.mean(),late=(alive&~paid).mean(),when=np.median(paid_at[paid]) if paid.any() else np.nan,trains=tr[alive].sum(1).mean() if alive.any() else 0,shop=shopin.mean()/T)
v3,p3=series('3m'); vy,py=series('3y',trail=60)
