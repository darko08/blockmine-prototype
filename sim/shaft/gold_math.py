# Floor 10 questions, 13 Dec 2026. Bell: exponential, mean 600 s. Trip to safety with four gold bars: 515.4 s (measured, check.py).
import math,random,statistics as S
random.seed(7)
P1=math.exp(-515.4/600); P2=math.exp(-(515.4+7.1)/600)      # thick door: drilling takes twice as long (7.1 s more)
def session(stake,vmean,p,runs,start=3000):
    pts=start; low=start
    for _ in range(runs):
        if pts<stake: return pts,low,True
        pts-=stake
        if random.random()<p: pts+=vmean*random.uniform(.94,1.06)
        low=min(low,pts)
    return pts,low,False
print('A one charge 300, door 648 | B thick door two charges 600, door 1311')
for name,stake,v,p in (('A',300,648,P1),('B',600,1311,P2)):
    print(name,'gets out %.0f%%'%(100*p),'back per 100: %.1f'%(100*v*p/stake),'win +%d'%(v-stake),'loss -%d'%stake)
    for runs in (10,30):
        r=[session(stake,v,p,runs) for _ in range(40000)]
        print('   %d runs from 3,000 points: ahead %.0f%%, broke before the end %.0f%%, average end %d, best 1 in 20 ends above %d'%(runs,100*S.mean(x[0]>3000 for x in r),100*S.mean(x[2] for x in r),S.mean(x[0] for x in r),sorted(x[0] for x in r)[int(.95*len(r))]))
# ---- the Bay 48 prize: a slice of every run fee goes into one fund; the bay opens in 1 block out of K; first player to carry it out takes the fund
def relic(N,slice_=.02,K=20,share10=.25,blocks=200000):
    fund=0;taken=[];gaps=[];last=0
    for b in range(blocks):
        L=random.expovariate(1/600)                      # how long this block stays open
        # each player starts runs back to back; a run is floor 10 with chance share10 (8:40), otherwise about 3 minutes
        fees=0;best=None
        for _ in range(N):
            t=random.uniform(0,60)
            while t<L:
                fees+=300
                if random.random()<share10:
                    if t+515.4<L and (best is None or t+515.4<best): best=t+515.4
                    t+=520+20
                else: t+=180+20
        fund+=fees*slice_
        if b%K==0 and best is not None: taken.append(fund);gaps.append(b-last);last=b;fund=0
    return S.mean(taken),S.median(taken),S.mean(gaps)*10/60
print('Bay 48 prize, 2% of every run fee, bay opens 1 block in 20, a quarter of runs go to floor 10')
for N in (3,10,30,100):
    m,md,h=relic(N); print('  %3d players: average prize %6d (median %6d), taken about every %.1f hours'%(N,m,md,h))
for sl,K in ((.02,50),(.03,20)):
    m,md,h=relic(10,sl,K); print('  10 players, slice %.0f%%, 1 block in %d: average prize %d, every %.1f hours'%(100*sl,K,m,h))
