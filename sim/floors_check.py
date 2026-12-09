# Game-accurate check (activity multiplier, vaults filling after the bell, waiting allowed): best plan per floor, OLD vs NEW door values,
# for a regular player and for a skilled one (spotted 40% less often, escapes 90% of chases).
import pavia_sim as S, random, math, statistics as st, sys
from multiprocessing import Pool
ACTS=[('quiet',.82,0),('busy',.95,1),('rush',1.0,2)]
OLD=[275,300,340,390,460,540,640,760,980,1180];NEW=[265,295,345,390,445,525,625,725,875,1130]
def best(args):
    base,L,spot,esc=args;S.BASE=base;S.SPOT=.0012*spot;out=[]
    for act in ACTS:
        b=0
        for n in (1,2,3,4):
            for w in (0,120,200):
                rng=random.Random(L*101+n*7+w);cost=S.RUN+(n-1)*S.EXTRA
                r=st.mean(S.run(L,n,w,act,rng,S.bell_bitcoin,esc)[0] for _ in range(2500))
                b=max(b,(r+cost)/cost)
        out.append(b)
    return out
if __name__=='__main__':
    jobs=[(b,L,sp,es) for b in (OLD,NEW) for (sp,es) in ((1,.8),(.6,.9)) for L in range(1,11)]
    with Pool(2) as p:res=p.map(best,jobs)
    i=0
    for bn in ('OLD','NEW'):
        for sk in ('regular','skilled'):
            rows=res[i:i+10];i+=10
            print(bn,sk,' '.join(f"{100*st.mean(r):4.0f}" for r in rows),'| best floor on any night',f"{100*max(max(r) for r in rows):.0f}%")
