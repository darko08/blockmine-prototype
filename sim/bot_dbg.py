# Does hiding the pot level stop a pot-watching bot?  7% cut, deep pot, 100 players, 48 h, 8 independent seeds per case.
# All bots have the same skill and play the same way (floor 1, two charges). They differ only in what they know:
#   grinder : knows nothing, always plays (the yardstick)
#   sniper  : OPEN board. Sees the exact pot level for free, plays only when it is above its line.
#   prober  : HIDDEN board. Learns the level only from door labels it reads inside its own paid runs; naps when they look poor.
#   ring    : HIDDEN board. One scout always plays and reports labels; the members play only when the scout's labels look rich.
# door_noise = how much one door differs from the next (0.45 = today: 0.80 to 1.25).  secret=False means the bot can work out
# each door's own factor (as today, where it comes from the public block hash), so one label gives the pot level exactly.
import random, heapq, statistics as st, sys
import pot_sim as P
import pavia_sim as S
P.HOUSE=.07
BOT=dict(floors=(1,1),ch=(2,2),spot=.6,esc=.9,rest=(5,10))
COUNTS=[('casual',58),('regular',30),('pro',8),('grinder',2),('sniper',2),('prober',2),('scout',1),('ringer',3)]
def sim(hours=48,K=600000,sref=1.0,seed=1,thr=1.05,nap=1800,win=900,reads=5,noise=.45,secret=True,counts=COUNTS):
    rng=random.Random(seed);pot=sref*K;house=0.0;END=hours*3600
    bells=[];b=0
    while b<END+3600:b+=rng.expovariate(1/600);bells.append(b)
    players=[dict(type=nm,paid=0,won=0,runs=0,used={},blk=-1,rd=[]) for nm,c in counts for _ in range(c)]
    q=[(rng.uniform(0,300),i) for i in range(len(players))];heapq.heapify(q);bi=0;ss=[];shared=[];short=0
    lo,hi=1-noise*.444,1+noise*.556;mu=(lo+hi)/2
    def est(rd,t):
        v=[x for tt,x in rd if tt>t-win];return sum(v)/len(v) if v else None
    while q:
        t,i=heapq.heappop(q)
        if t>END:break
        while bells[bi]<=t:bi+=1
        p=players[i];ty=p['type'];T=dict(P.TYPES[ty]) if ty in ('casual','regular','pro') else dict(BOT)
        if p['blk']!=bi:p['blk']=bi;p['used']={}
        s=pot/K
        if ty=='sniper' and s<thr*sref:heapq.heappush(q,(t+60,i));continue
        if ty=='prober':
            e=est(p['rd'],t)
            if e is not None and e<thr*sref:p['rd']=[];heapq.heappush(q,(t+nap,i));continue
        if ty=='ringer':
            e=est(shared,t)
            if e is None or e<thr*sref:heapq.heappush(q,(t+60,i));continue
        L=rng.randint(*T['floors']);n=rng.randint(*T['ch'])
        while p['used'].get(L,0)>=(4 if L==10 else 5) and L<10:L+=1
        n=min(n,(4 if L==10 else 5)-p['used'].get(L,0))
        if n<=0:heapq.heappush(q,(bells[bi]+rng.uniform(1,30),i));continue
        out,got,dur=P.one_run(L,n,T,int(bells[bi]*7)%3,rng,t,bells[bi])
        fee=P.RUN+P.EXTRA*(n-1)
        if out=='out':fee-=P.EXTRA*(n-len(got))
        p['used'][L]=p['used'].get(L,0)+len(got)
        house+=P.HOUSE*fee;pot+=(1-P.HOUSE)*fee;pay=0
        if out=='out':
            for w in got:
                want=P.W[L-1]*rng.uniform(lo,hi)*s;v=min(want,pot);short+=want-v;pot-=v;pay+=v
        if ty in ('prober','scout','ringer'):
            r=[(t,s*(rng.uniform(lo,hi)/mu if secret else 1)) for _ in range(reads)]
            (p['rd'] if ty=='prober' else shared).extend(r)
            if len(shared)>400:del shared[:200]
        p['paid']+=fee;p['won']+=pay;p['runs']+=1;ss.append(s);p['ss']=p.get('ss',0)+s;p['LL']=p.get('LL',0)+L;p['o']=p.get('o',0)+(out=='out');p['nn']=p.get('nn',0)+len(got)
        heapq.heappush(q,(t+dur+rng.uniform(*T['rest']),i))
    R={}
    for nm in ('casual','regular','pro','grinder','sniper','prober','ring'):
        ps=[p for p in players if p['type']==nm or (nm=='ring' and p['type'] in ('scout','ringer'))]
        pd=sum(p['paid'] for p in ps);rr=sum(p['runs'] for p in ps) or 1;R[nm]=(100*sum(p['won'] for p in ps)/pd if pd else None,rr,sum(p['won']-p['paid'] for p in ps),sum(p.get('ss',0) for p in ps)/rr,sum(p.get('LL',0) for p in ps)/rr,sum(p.get('o',0) for p in ps)/rr,sum(p.get('nn',0) for p in ps)/rr)
    late=ss[len(ss)//2:]
    return dict(R=R,all=st.mean(ss),mean=st.mean(late),cv=st.pstdev(late)/st.mean(late),house=100*house/sum(p['paid'] for p in players),short=short)
def case(tag,n=8,**kw):
    K=kw.get('K',600000)
    s0=st.mean(sim(hours=24,K=K,seed=90+i,thr=9,counts=[c for c in COUNTS if c[0] in('casual','regular','pro','grinder')])['mean'] for i in range(3))
    rs=[sim(sref=s0,seed=i,**kw) for i in range(n)]
    def f(nm):
        v=[r['R'][nm][0] for r in rs if r['R'][nm][0] is not None]
        prof=st.mean(r['R'][nm][2] for r in rs);runs=st.mean(r['R'][nm][1] for r in rs)
        return f"{nm} {st.mean(v):5.1f}% ({runs:5.0f} runs, {prof:+7.0f} pts)" if v else f"{nm}  -"
    print(f"{tag:58s} swing ±{100*st.mean(r['cv'] for r in rs):.1f}%  house {st.mean(r['house'] for r in rs):.2f}%  short {sum(r['short'] for r in rs):.0f}")
    print('     '+' | '.join(f(nm) for nm in ('grinder','sniper','prober','ring')))
    print('     '+' | '.join(f(nm) for nm in ('casual','regular','pro')))
    sys.stdout.flush()

s0=1.057
for seed in range(3):
    r=sim(sref=s0,seed=seed,secret=False)
    print('mean scale over all runs',round(r['all'],3))
    for k,v in r['R'].items():
        if v[0]: print(f"  {k:8s} ret {v[0]:6.1f}%  runs {v[1]:6d}  scale at its runs {v[3]:.3f} ({100*(v[3]/r['all']-1):+.1f}%)  avg floor {v[4]:.2f}  out {100*v[5]:.0f}%  doors/run {v[6]:.2f}")
