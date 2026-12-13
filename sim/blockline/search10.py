import sim10 as m, numpy as np, json
from multiprocessing import Pool
m.PLAYERS['builder']['pm']=.9; m.PLAYERS['dirty']['pm']=.9
grid=[dict(r=r,fare=f,ELAST=3.) for r in (.0008,.001,.0012) for f in (1.45,1.6,1.75)]
def ev(a):
    gi,s=a; return gi,s,m.sim(m.vy,m.py,s,m.scaled(**grid[gi]),N=300,T=4032,seed=9)
jobs=[(gi,s) for gi in range(len(grid)) for s in m.PLAYERS]
with Pool(2) as pool: out=pool.map(ev,jobs)
res={}
for gi,s,x in out: res.setdefault(gi,{})[s]=x
def score(R):
    c,b,k,d,sv=R['careful'],R['builder'],R['reckless'],R['dirty'],R['saver']
    pen=abs(c['bust1']-.2)*4+abs(b['alive']-.5)*3+abs(np.log(max(b['worth'],1)/max(c['worth']*2,1)))+max(0,k['alive']-.2)*3+max(0,d['alive']-.5*b['alive'])*3+max(0,.25-b['indebt'])*2+abs(sv['alive']-.6)
    return pen
rank=sorted(res,key=lambda g:score(res[g]))
for g in rank:
    R=res[g]; print(round(score(R),2),grid[g],' | '.join(f"{s[:5]} {R[s]['alive']*100:.0f}%/{R[s]['bust1']*100:.0f}% {R[s]['worth']/1000:.0f}k" for s in m.PLAYERS))
json.dump(grid[rank[0]],open('best10.json','w'))
