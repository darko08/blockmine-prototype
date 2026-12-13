# Is the game still viable with every item in it? Items bought on day 2 at their new prices, against the same games without them.
import sim11 as m, numpy as np, json
from multiprocessing import Pool
PJ=json.load(open('prices11.json')); IP=dict(PJ['items']); 
P=m.scaled(r=.0008,fare=1.75,ELAST=3.); m.PLAYERS['builder']['pm']=.9
# per-unit items are charged for a typical fleet: dining car per train (5), mail van per line (2), sleeper per far train (1), double-deck premium per wagon (12)
units={'dining_car':5,'mail_van':2,'sleeper':1,'doubledeck':12}
name={'dining_car':'dining','mail_van':'mail','sleeper':'sleeper','doubledeck':'doubledeck'}
prices={name.get(k,k):(v-(4500 if k=='doubledeck' else 0))*units.get(k,1) for k,v in IP.items()}  # charged for a typical fleet when bought
for t,p in PJ['loco'].items(): prices['loco_'+t]=p
G={'none':(),'cafe & restaurant':('coffee','fridge','beer','barista','grill','secondcook','headchef','wine','waiter'),
   'vending':('v_snacks','v_drinks','v_coffee','v_news','v_chargers','v_souvenir'),'station items':('bins','toilets','benches','lighting','board'),
   'wagons':('dining','mail','sleeper','doubledeck')}
G['everything']=tuple(i for g in list(G.values())[1:] for i in g)
jobs=[(s,g,'standard') for s in ('careful','builder') for g in G]+[('builder','none',t) for t in ('mule','regional','express','flagship')]
def run(a):
    s,g,l=a; return a,m.sim(m.vy,m.py,s,P,N=400,T=4032,seed=51,items=G[g],loco=l,prices=prices)
with Pool(2) as pool: out=pool.map(run,jobs)
print(f"{'player':8s} {'items available':22s} {'locos':9s} {'survive':>7s} {'worth median':>12s} {'top 10%':>9s}")
for (s,g,l),x in out: print(f"{s:8s} {g:22s} {l:9s} {x['alive']*100:6.0f}% {x['worth']:12.0f} {x['top']:9.0f}  bought: "+', '.join(f'{k} {v*100:.0f}%' for k,v in x['owned'].items()))
