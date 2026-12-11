# What a lift out, and fewer floors, do to Vault Hours. Re-scores the scripted player's real runs (data/*.jsonl, Dec 11 build):
# the way down and the time at the doors are kept as played; the way back is replaced by walk-to-lift + ride.
import json,math,random,statistics as S,sys,copy
import evalx as E
rng=random.Random(7)
def with_lift(rows,ride,walk=(8,40),call=3):
    out=[]
    for r in rows:
        r=copy.copy(r)
        if r.get('stuck') or r['kind']!='OUT' or not r.get('bars'):out.append(r);continue   # runs that never finished at the door stay losses
        L=r['plan']['floor'];w=rng.uniform(*walk)*(1.25 if len(r['bars'])>4 else 1)        # heavier bag walks slower
        t=r['tLeave']+w+call+ride*L
        if t<r['tLad0']:r['tLad0']=t;r['tEnd']=t+2
        out.append(r)
    return out
PL=[('F1c2',2,1),('F2c2',2,2),('F3c2',2,3),('F4c2',2,4),('F5c2',2,5),('F6c1',1,6),('F8c1',1,8),('F10c1',1,10)]
def line(name,fn,f=1.0,mult=None):
    cells=[]
    for tag,C,L in PL:
        rows=fn(E.load(tag))
        if mult:
            rows=[dict(r,bars=[dict(b,b=b['b']*mult.get(L,1)) for b in r.get('bars',[])]) for r in rows]
        s=E.summarize(rows,C,'any',f=f)
        cells.append(f"{s['ret']:5.0f}/{s['sealed']:2.0f}%/{(s['Tmed'] or 0)/60:4.1f}m")
    print(f"{name:34s} "+' '.join(cells))
print(f"{'back per 100 / sealed / median trip':34s} "+' '.join(f"{'floor '+str(L)+' ('+str(C)+'ch)':>16s}" for _,C,L in PL))
line('as played, no lift',lambda r:r)
for ride in (3,5,8):line(f'lift, {ride} s per floor',lambda r,ride=ride:with_lift(r,ride))
print('\nfaster players (lift 5 s per floor): all times x0.8 and x0.65')
line('lift 5 s, 20% faster',lambda r:with_lift(r,5),f=.8)
line('lift 5 s, 35% faster',lambda r:with_lift(r,5),f=.65)
if len(sys.argv)>1:
    m=json.loads(sys.argv[1]);m={int(k):v for k,v in m.items()}
    print('\nwith door values multiplied by',m)
    for f in (1,.8,.65):line(f'lift 5 s, times x{f}',lambda r:with_lift(r,5),f=f,mult=m)
