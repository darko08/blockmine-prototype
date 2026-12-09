# Chance that one run to the lowest floor comes out carrying the key.
import random, math
import pavia_sim as S
def run(n,act,rng,known,esc=.8,L=10):
    name,m,gm=act; nb=S.bell_bitcoin(rng); t=S.LADDER
    G=lambda f: S.nguards(f-1,gm)
    for f in range(2,L+1):
        dt=S.CORR/S.WALK+S.GATE+S.LADDER
        if rng.random()<1-math.exp(-S.SPOT*G(f-1)*dt) and rng.random()>esc: return 'caught',0
        t+=dt
    if nb<t: return 'sealed',0
    keyAt=0 if known else rng.randrange(4); got=False; kg=0; xw=0
    for k in range(n):
        dt=400/S.WALK+(3.05+.45*(L-1))+3.0+4*.7
        if rng.random()<1-math.exp(-S.SPOT*3*G(L)*dt):
            if rng.random()>esc: return 'caught',0
            break
        t+=dt; xw+=400
        if nb<t: return 'sealed',0
        kg+=4*(1.4+.6*L)
        if k==keyAt: got=True; break      # found it: stop and run
    sf=1-.45*min(1,kg/30)
    up=(xw/S.WALK+(L-1)*(S.CORR/S.WALK+S.LADDER)+S.LADDER)/sf
    for f in range(L,0,-1):
        if rng.random()<1-math.exp(-S.SPOT*G(f)*S.CORR/S.WALK/sf*.5) and rng.random()>esc*.8: return 'caught',0
    if nb<t+up-S.SEAL: return 'sealed',0
    return 'out',int(got)
N=60000
for known in (False,True):
    print('\nKEY VAULT', 'SHOWN' if known else 'HIDDEN (1 of 4 doors)')
    for act in S.ACTS:
        row=[]
        for n in (1,2,3,4):
            rng=random.Random(n*7+len(act[0]));r=[run(n,act,rng,known) for _ in range(N)]
            row.append(f'{n} charge{"s" if n>1 else " "}: key {100*sum(x[1] for x in r)/N:4.1f}%  (out {100*sum(x[0]=="out" for x in r)/N:.0f}%, sealed {100*sum(x[0]=="sealed" for x in r)/N:.0f}%, caught {100*sum(x[0]=="caught" for x in r)/N:.0f}%)')
        print(act[0]);[print('   ',x) for x in row]
