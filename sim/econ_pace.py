# Vault Hours economy at the real pace of play.
# The door values (Dec 9) were balanced with pavia_sim.run, which lets the player cross a floor in 26.7 s
# (walk + gate + ladder, no waiting for guards). Darko measured about 57 s per floor going down in the old build.
# This reruns the same model with a waiting time per floor added, for the old build and for the Dec 10 build
# (gate 3 s, guards 1+(i+1)//4), then finds door values that bring a regular player back to about 85% on every
# floor, and checks what a fast, skilled player gets from those values (the house must not lose on fixed values).
import random, math, statistics as st, sys
from multiprocessing import Pool
WALK=165.0;CORR=2992.0;LADDER=1.6;SEAL=3.0;RUN=300;EXTRA=250
ACTS=[('quiet',.82,0),('busy',.95,1),('rush',1.0,2)]
fill=lambda age: min(1.0,.4+age/200)
def run(L,n,wait,act,rng,P):
    name,m,gm=act;cost=RUN+(n-1)*EXTRA;nb=rng.expovariate(1/600);t=LADDER
    def G(f):
        b=1+f//P['gdiv'];return max(1,b-1) if gm==0 else b if gm==1 else b+1   # f is the 1-based floor
    spot=.0012*P['spot'];esc=P['esc']
    for f in range(2,L+1):
        exposed=CORR/WALK+P['gate']+LADDER
        if rng.random()<1-math.exp(-spot*G(f-1)*exposed) and rng.random()>esc: return -cost
        t+=exposed+P['wait']
    if nb<t: return -cost
    loot=0;kg=0;xw=0;used=0
    # P['see']: the player can read every door's counter from afar and drills the richest ones first
    draws=sorted((rng.uniform(.8,1.25) for _ in range(5)),reverse=True) if P.get('see') else None
    for k in range(n):
        dt=400/WALK+(3.05+.45*(L-1))+3.0+4*.7
        if rng.random()<1-math.exp(-spot*3*G(L)*dt):
            if rng.random()>esc: return -cost
            break
        t+=dt;xw+=400;used+=1
        if nb<t: return -cost
        loot+=P['base'][L-1]*m*(draws[k] if draws else rng.uniform(.8,1.25))*fill(wait+t);kg+=4*(1.4+.6*L)
    sf=1-.45*min(1,kg/30)
    up=(xw/WALK+(L-1)*(CORR/WALK+LADDER+P['wait'])+LADDER)/sf
    for f in range(L,0,-1):
        if rng.random()<1-math.exp(-spot*G(f)*CORR/WALK/sf*.5) and rng.random()>esc*.8: return -cost
    if nb<t+up-SEAL: return -cost
    return loot+(n-used)*EXTRA-cost
def best(args):
    P,L,N=args;out=[]
    for act in ACTS:
        b=0
        for n in (1,2,3,4):
            for w in (0,120,200):
                rng=random.Random(L*101+n*7+w);cost=RUN+(n-1)*EXTRA
                r=st.mean(run(L,n,w,act,rng,P) for _ in range(N));b=max(b,(r+cost)/cost)
        out.append(b)
    return st.mean(out)
BASE=[265,295,345,390,445,525,625,725,875,1130]
def table(pool,P,N=1500): return pool.map(best,[(P,L,N) for L in range(1,11)])
if __name__=='__main__':
    reg=dict(spot=1,esc=.8);fast=dict(spot=.6,esc=.9)
    S={'as balanced: no waiting, 4 guards deep, gate 7 s':dict(base=BASE,gate=7,wait=0,gdiv=3,**reg),
       'old build at the measured pace (57 s a floor)':dict(base=BASE,gate=9.5,wait=28,gdiv=3,**reg),
       'new build, regular player (about 43 s a floor)':dict(base=BASE,gate=3,wait=20,gdiv=4,**reg),
       'new build, fast skilled player (about 33 s a floor)':dict(base=BASE,gate=2,wait=10,gdiv=4,**fast)}
    with Pool(2) as pool:
        for k,P in S.items(): print(f'{k:52s}',' '.join(f'{100*r:4.0f}' for r in table(pool,P)))
        # door values that give the regular player about 85% on every floor at the new pace
        nb=BASE[:]
        for it in range(3):
            r=table(pool,dict(base=nb,gate=3,wait=20,gdiv=4,**reg))
            nb=[round(b*min(1.6,max(.7,.85/x))/5)*5 for b,x in zip(nb,r)]
        print('door values for 85% at the new pace:',nb)
        print(f"{'  regular player on those values':52s}",' '.join(f'{100*r:4.0f}' for r in table(pool,dict(base=nb,gate=3,wait=20,gdiv=4,**reg))))
        print(f"{'  fast skilled player on those values':52s}",' '.join(f'{100*r:4.0f}' for r in table(pool,dict(base=nb,gate=2,wait=10,gdiv=4,**fast))))
