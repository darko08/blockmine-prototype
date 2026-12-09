# Calibrate door weights on each floor's BEST plan (1-4 charges), then value the bribe there.
import random, pot_sim as P
T0=dict(spot=1.0,esc=.8)
def E(L,n,bribe,N=15000,seed=3):
    rng=random.Random(seed+L*13+n*101+bribe*7);P.W[:]=[1]*10;u=0;fee=0;out=0
    for _ in range(N):
        gm=rng.randrange(3);bell=rng.expovariate(1/600)
        o,got,d=P.one_run(L,n,dict(T0,bribe=bribe),gm,rng,0,bell);f=P.RUN+P.EXTRA*(n-1)
        if o=='out':u+=sum(got);f-=P.EXTRA*(n-len(got));out+=1
        fee+=f
    return u/N,fee/N,out/N
OLD=[275,300,340,390,460,540,640,760,980,1180];NEW=[];VAL=[]
print('floor | return with OLD weights for 1,2,3,4 charges | best | NEW weight | bribe worth at best plan (pts, % of that run fee)')
for L in range(1,11):
    r=[E(L,n,0) for n in (1,2,3,4)];ret=[OLD[L-1]*u/f for u,f,o in r];bn=max(range(4),key=lambda i:r[i][0]/r[i][1])
    u,f,o=r[bn];w=.90*f/u;NEW.append(round(w/5)*5);ub,fb,ob=E(L,bn+1,1);v=w*(ub-u);VAL.append(round(v))
    print(f'{L:4d}  | '+' '.join(f'{100*x:4.0f}%' for x in ret)+f' | {bn+1} ch, out {100*o:.0f}% | {NEW[-1]:5d} | {v:5.0f} pts = {100*v/f:3.0f}% of fee, out with bribe {100*ob:.0f}%')
print('NEW=',NEW);print('VAL=',VAL)
