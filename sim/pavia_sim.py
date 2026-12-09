# Pavia balance sim: numbers read from pavia/index.html; bell = Cardano rule or Bitcoin for comparison.
import random, math, statistics as st
FLOORS=10; WALK=165.0; CORR=2992.0; GATE=7.0; LADDER=1.6; SEAL=3.0
RUN=300; EXTRA=250
BASE=[290,320,360,410,480,560,660,780,1010,1250]
ACTS=[('quiet',.85,0),('market',1.0,1),('friday',1.1,2)]   # (name, value multiplier, guard modifier)
fill=lambda age: min(1.0,.4+age/200)
SPOT=.0012
def nguards(i,g):  # i = 0-based floor, as in the game
    b=1+(i+1)//3
    return max(1,b-1) if g==0 else b if g==1 else b+1
def bell_cardano(rng,odds=30,blk=20.0):
    t=0.0
    while True:
        t+=rng.expovariate(1/blk)
        if rng.random()<1/odds: return t
def bell_bitcoin(rng): return rng.expovariate(1/600)
def run(L,n,wait,act,rng,bell,esc=.8):
    name,m,gm=act; cost=RUN+(n-1)*EXTRA
    nb=bell(rng); t=LADDER
    G=lambda f: nguards(f-1,gm)
    for f in range(2,L+1):
        dt=CORR/WALK+GATE+LADDER
        if rng.random()<1-math.exp(-SPOT*G(f-1)*dt) and rng.random()>esc: return -cost,'caught'
        t+=dt
    if nb<t: return -cost,'sealed'
    loot=0;kg=0;xw=0;used=0
    for k in range(n):
        dt=400/WALK+(3.05+.45*(L-1))+3.0+4*.7
        if rng.random()<1-math.exp(-SPOT*3*G(L)*dt):
            if rng.random()>esc: return -cost,'caught'
            break
        t+=dt; xw+=400; used+=1
        if nb<t: return -cost,'sealed'
        loot+=BASE[L-1]*m*rng.uniform(.8,1.25)*fill(wait+t); kg+=4*(1.4+.6*L)
    sf=1-.45*min(1,kg/30)
    up=(xw/WALK+(L-1)*(CORR/WALK+LADDER)+LADDER)/sf
    for f in range(L,0,-1):
        if rng.random()<1-math.exp(-SPOT*G(f)*CORR/WALK/sf*.5) and rng.random()>esc*.8: return -cost,'caught'
    if nb<t+up-SEAL: return -cost,'sealed'
    refund=(n-used)*EXTRA
    return loot+refund-cost,'out'
def ret(L,n,w,act,bell,N=20000,seed=7):
    rng=random.Random(seed+L*101+n*7+int(w))
    res=[run(L,n,w,act,rng,bell) for _ in range(N)]
    cost=RUN+(n-1)*EXTRA
    return (st.mean(r[0] for r in res)+cost)/cost, sum(r[1]=='out' for r in res)/N
if __name__=='__main__':
    rng=random.Random(1)
    c=[bell_cardano(rng) for _ in range(200000)];b=[bell_bitcoin(rng) for _ in range(200000)]
    q=lambda xs,p: sorted(xs)[int(p*len(xs))]
    print('BELL  mean  10%  50%  90%  P(<2min) P(>20min)')
    for nm,xs in [('cardano',c),('bitcoin',b)]:
        print(f'{nm:8s} {st.mean(xs):5.0f} {q(xs,.1):4.0f} {q(xs,.5):4.0f} {q(xs,.9):5.0f}  {sum(x<120 for x in xs)/len(xs):.3f}   {sum(x>1200 for x in xs)/len(xs):.3f}')
    for bname,bell in [('cardano',bell_cardano),('bitcoin',bell_bitcoin)]:
        print(f'\n== {bname} bell: best plan per tonight (players see it before going down) ==')
        for act in ACTS:
            best=[]
            for L in range(1,11):
                for n in (1,2,3,4):
                    for w in (0,60,120,200):
                        r,o=ret(L,n,w,act,bell,N=6000)
                        best.append((r,L,n,w,o))
            best.sort(reverse=True)
            print(act[0],' '.join(f'{r*100:5.1f}% (cellar {L}, {n} pick{"s" if n>1 else ""}, wait {w}s, out {o*100:.0f}%)' for r,L,n,w,o in best[:3]))
