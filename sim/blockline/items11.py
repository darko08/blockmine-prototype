# Test every item against the same games without it, then price it so it pays for itself in a set number of days.
import sim11 as m, numpy as np, json, sys
from multiprocessing import Pool
P=m.scaled(r=.0008,fare=1.75,ELAST=3.)      # Normal
m.PLAYERS['builder']['pm']=.9
N,T,SEED=400,4032,31
DAYS=(T-m.ON)/144
P0={'coffee':6000,'fridge':4500,'beer':12000,'barista':0,'grill':15000,'secondcook':0,'headchef':0,'wine':6000,'waiter':0,
    'v_snacks':2400,'v_drinks':2700,'v_coffee':3600,'v_news':1500,'v_chargers':4500,'v_souvenir':6000,
    'bins':4500,'toilets':12000,'benches':6000,'lighting':7500,'board':9000,
    'doubledeck':0,'dining':0,'mail':0,'sleeper':0,'barcar':0}
TARGET={'coffee':3,'fridge':3,'beer':4,'grill':4,'wine':3,'v_snacks':4,'v_drinks':4,'v_coffee':4,'v_news':5,'v_chargers':4,'v_souvenir':5,
        'bins':4,'toilets':5,'benches':4,'lighting':5,'board':5}
def run(a):
    strat,items,loco=a
    return a,m.sim(m.vy,m.py,strat,P,N=N,T=T,seed=SEED,items=items,loco=loco,prices=P0)
jobs=[(s,(),'standard') for s in ('builder','careful')]+[(s,(i,),'standard') for s in ('builder','careful') for i in P0]+[('builder',(),t) for t in ('mule','regional','express','flagship')]
with Pool(2) as pool: out=dict(pool.map(run,jobs))
res={}
for s in ('builder','careful'):
    base=out[(s,(),'standard')]
    for i in P0:
        x=out[(s,(i,),'standard')]
        both=base['alive_mask']&x['alive_mask']
        dW=(x['Wall']-base['Wall'])[both]+P0[i]
        g=np.median(dW)/DAYS
        res.setdefault(i,{})[s]=dict(gain_day=float(g),surv=float(x['alive']-base['alive']),payback=float(P0[i]/g) if g>0 and P0[i] else None)
loco={}
b=out[('builder',(),'standard')]
for t in ('mule','regional','express','flagship'):
    x=out[('builder',(),t)]; both=b['alive_mask']&x['alive_mask']
    loco[t]=dict(surv=float(x['alive']),base_surv=float(b['alive']),dW=float(np.median((x['Wall']-b['Wall'])[both])) if both.any() else None,worth=float(x['worth']))
json.dump(dict(res=res,loco=loco),open('items11_out.json','w'))
print(f"{'item':12s} {'price':>7s} | builder: gain/day  payback  surv Δ | careful: gain/day  payback  surv Δ")
for i in P0:
    r=res[i]; f=lambda d:(f"{d['gain_day']:8.0f} {('%.1fd'%d['payback']) if d['payback'] else '   -':>8s} {d['surv']*100:+5.1f}")
    print(f"{i:12s} {P0[i]:7.0f} | {f(r['builder'])} | {f(r['careful'])}")
print('locomotive types (whole fleet switched on day 2), builder:'); 
for t,v in loco.items(): print(' ',t,v)
