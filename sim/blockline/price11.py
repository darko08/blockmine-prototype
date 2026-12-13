# Prices from measured value: price = value per day (growing company, Normal) x target payback days, rounded to 500.
import json, numpy as np, sim11 as m
F=json.load(open('frozen11_out.json')); B=F['builder']; C=F['careful']
R=lambda x:max(500,int(round(x/500.))*500)
T={'coffee':3.5,'fridge':3.5,'beer':3.5,'grill':3.5,'wine':3.5,'secondcook':2,'waiter':2,'headchef':2,'barista':2,
   'v_snacks':5,'v_drinks':5,'v_coffee':5,'v_news':5,'v_chargers':5,'v_souvenir':5,'bins':5,'toilets':5,'benches':5,'lighting':5,'board':5,
   'dining_car':4,'mail_van':4,'sleeper':4,'doubledeck_premium':4}
prices={k:R(B[k]*d) for k,d in T.items()}
prices['doubledeck']=4500+prices.pop('doubledeck_premium')
# locomotives: value of a full train per day on each line, with no shortage of passengers (share 40%), Normal fares, fee level 1
FARE=np.array([.57,1.44,3.0])*1.75*1.1; RUN=np.array([6,15,36.]); TT=np.array([90,180,360.]); SH=np.array([.55,.3,.15])*3000*.4
def et(T_): e=np.exp(-T_/600); return e/(1-e)
L={'mule':(.8,2,12),'standard':(1.,6,20),'regional':(1.15,6,28),'express':(1.4,6,40),'flagship':(1.6,8,60)}
val={t:[(min(SH[k],mw*30*et(TT[k]/sp))*FARE[k]-(et(TT[k]/sp)+1)*(RUN[k]+mw)-up-mw*3)*144 for k in range(3)] for t,(sp,mw,up) in L.items()}
std=max(val['standard'])
loco={t:R(36000*max(v)/std) for t,v in val.items()}
print('locomotive value per day by line (near, middle, far) and price for the same payback as the standard one:')
for t,v in val.items(): print(f"  {t:9s} {' / '.join('%6.0f'%x for x in v)}   price {loco[t]:6d}")
json.dump(dict(items=prices,loco=loco,loco_val=val),open('prices11.json','w'),indent=1)
print(f"{'item':12s} {'price':>7s} {'pays back, growing co.':>23s} {'careful co.':>12s}")
for k,p in prices.items():
    kk='doubledeck_premium' if k=='doubledeck' else k; pr=p-4500 if k=='doubledeck' else p
    cb=C.get(kk,0); print(f"{k:12s} {p:7d} {pr/B[kk]:20.1f} d {('%.1f d'%(pr/cb)) if cb>0 else 'never':>12s}")
