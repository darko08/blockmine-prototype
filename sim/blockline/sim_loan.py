# BLOCK LINE first simulation, 13 Dec 2026. Real Bitcoin fee history (mempool.space) drives fares; the bank loan charges interest every block.
# One block: lasts d seconds (exponential, mean 600). Passengers arrive 1 per second; rivals take a share. A train makes one trip per 120 s and
# carries 20. Whoever is still on the platform when the block comes is lost. Fare per passenger = real fee level (1.0 = recent normal) x block noise.
# Trip cost 10, upkeep 3 per train per block, train price 3000. Debt limit = 1.5 x the price of the trains owned; over it = bankrupt.
import json,random,math,statistics as S,sys
random.seed(11)
def series(p,trail=None):
    d=json.load(open(f'fees{p}.json')); f=[x['avgFees'] for x in d]; h=[x['avgHeight'] for x in d]
    if trail:  # fare relative to the median of the trailing window (the game would re-base fares slowly)
        v=[f[i]/S.median(f[max(0,i-trail):i+1]) for i in range(len(f))][trail:]; h=h[trail:]
    else:
        m=S.median(f); v=[x/m for x in f]
    per=max(1,round((h[-1]-h[0])/len(h)))
    return v,per
SIG=0.5; MU=-SIG*SIG/2
def run(v,per,start,blocks,strat,r,rival=.3,PRICE=3000,TRIP=10,UP=3,maxtr=4):
    trains=1; debt=PRICE; cash=0; free_at=None; lowest=0
    if strat in('greedy','greedy_smart'): trains=maxtr; debt=PRICE*maxtr
    for b in range(blocks):
        V=v[min(len(v)-1,start+b//per)]; fare=V*math.exp(random.gauss(MU,SIG)); d=random.expovariate(1/600)
        avail=d*(1-rival); trips=int(d//120)
        run_trains=trains
        if strat in('careful','greedy_smart','steady') and 20*fare<TRIP: run_trains=0          # he sees the fares waiting and parks the trains
        cap=run_trains*20*trips; loaded=min(avail,cap); used=math.ceil(loaded/20) if run_trains else 0
        cash+=loaded*fare-used*TRIP-trains*UP
        debt*=1+r
        pay=min(debt,max(0,cash)); debt-=pay; cash-=pay
        if cash<0: debt-=cash; cash=0                                                         # losses go on the loan
        if debt>1.5*PRICE*trains: return dict(bust=True,at=b,free=free_at,worth=0,trains=trains)
        if debt<=0 and free_at is None: free_at=b
        if trains<maxtr:
            if strat=='careful' and debt<=0 and cash>=PRICE: cash-=PRICE; trains+=1
            if strat=='steady' and debt<=0: debt+=PRICE; trains+=1
    return dict(bust=False,at=None,free=free_at,worth=cash+trains*PRICE*.5-debt,trains=trains)
def table(name,v,per,blocks,N=3000):
    print(f'== {name}: {blocks} blocks ({blocks/144:.0f} days) per game, {N} games per row')
    print(f"{'player':13s} {'interest':>8s} {'bankrupt':>8s} {'debt-free':>9s} {'in blocks':>9s} {'trains':>6s} {'end worth':>9s}")
    for strat in('careful','steady','greedy_smart','greedy'):
        for r in(.001,.0025,.005,.01):
            res=[run(v,per,random.randrange(0,max(1,len(v)-blocks//per-1)),blocks,strat,r) for _ in range(N)]
            fr=[x['free'] for x in res if x['free'] is not None]
            print(f"{strat:13s} {100*r:7.2f}% {100*S.mean(x['bust'] for x in res):7.1f}% {100*len(fr)/N:8.1f}% {S.median(fr) if fr else float('nan'):9.0f} {S.mean(x['trains'] for x in res):6.1f} {S.median(x['worth'] for x in res):9.0f}")
v3,p3=series('3m'); table('last 3 months of real fees',v3,p3,1008)
vy,py=series('3y',trail=60); table('last 3 years of real fees, fares re-based on the trailing 30 days',vy,py,1008)
print('rivals stronger (50%) and weaker (10%), last 3 months, interest 0.5%')
for rv in(.1,.5):
    for strat in('careful','greedy'):
        res=[run(v3,p3,random.randrange(0,len(v3)-90),1008,strat,.005,rival=rv) for _ in range(3000)]
        fr=[x['free'] for x in res if x['free'] is not None]
        print(f"  rivals {rv:.0%} {strat:8s} bankrupt {100*S.mean(x['bust'] for x in res):5.1f}% debt-free {100*len(fr)/3000:5.1f}% after {S.median(fr) if fr else float('nan'):.0f} blocks, end worth {S.median(x['worth'] for x in res):.0f}")
