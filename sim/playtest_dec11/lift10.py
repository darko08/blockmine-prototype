# Lift on floor 10 only: re-score the real floor-10 runs. Way down and door time as played; then cross the floor to the lift, call it, ride to the street.
import copy,random,sys
import evalx as E
def lift(rows,walk,call,ride,seed=7):
    rng=random.Random(seed);out=[]
    for r in rows:
        r=copy.copy(r)
        if not(r.get('stuck') or r['kind']!='OUT' or not r.get('bars')):
            t=r['tLeave']+rng.uniform(*walk)+call+ride
            r['tLad0']=t;r['tEnd']=t+2
        out.append(r)
    return out
rows=E.load('F10c1')
print(f"{'floor 10, 1 charge':46s} "+'  '.join(f"{'times x'+str(f):>18s}" for f in (1,.8,.65)))
def line(name,rs,mult=1):
    rs=[dict(r,bars=[dict(b,b=b['b']*mult) for b in r.get('bars',[])]) for r in rs];c=[]
    for f in (1,.8,.65):
        s=E.summarize(rs,1,'any',f=f);c.append(f"{s['ret']:4.0f} /{s['sealed']:3.0f}% /{(s['Tmed'] or 0)/60:5.1f}m")
    print(f"{name:46s} "+'  '.join(c))
line('today: climb back (back per 100 / sealed / trip)',rows)
for walk in ((8,40),(30,90),(60,150)):
    for ride in (30,50):
        line(f'lift: walk {walk[0]}-{walk[1]} s, call 4 s, ride {ride} s',lift(rows,walk,4,ride))
print()
for m in (.9,.85,.8):line(f'lift: walk 30-90, ride 50, door values x{m}',lift(rows,(30,90),4,50),m)
import statistics as S
ok=[r for r in rows if r['kind']=='OUT' and r.get('bars') and not r.get('stuck')]
print('\nruns',len(rows),'reached a door and got out as played',len(ok),'| median haul at full vaults',round(S.median(sum(b['b'] for b in r['bars']) for r in ok)),'| by activity',{a:sum(1 for r in rows if r['act']==a) for a in E.ACTS})
