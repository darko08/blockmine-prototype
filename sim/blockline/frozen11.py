# Value of every item inside recorded games (simulation 11, Normal): what it adds per block to the company that has it,
# using the game's own formulas, then the price that makes it pay back in a set number of days. Recorded every 2nd block.
import sim11 as m, numpy as np, json
P=m.scaled(r=.0008,fare=1.75,ELAST=3.); m.PLAYERS['builder']['pm']=.9
BP=dict(m.BASE); BP.update(P); FARE=np.array([.57,1.44,3.0])*BP['FARE']; RUN=np.array([6,15,36.]); TT=np.array([90,180,360.])
def world(strat):
    m.REC=[]; m.sim(m.vy,m.py,strat,P,N=200,T=4032,seed=41); R=m.REC; m.REC=None
    return {k:np.array([r[k] for r in R]) for k in R[0] if k!='pm'},R[0]['pm']
def per_day(x,W):   # mean over live company-blocks, x per block -> per day
    a=W['alive'][...,None] if x.ndim==3 else W['alive']; return float(np.sum(x*a)/np.sum(a)*144) if np.sum(a) else 0.
def share_of(W,seats,appeal):
    my=(seats*appeal[...,None]*W_pm**(-3.))**.8; return np.where(seats>0,my/(my+W['rs']**.8),0)
out={}
for strat in ('builder','careful'):
    W,W_pm=world(strat); ev=W['evb']; v={}
    cap=lambda WS:WS*W['ws']*W['trips']
    carried=lambda md,WS:np.minimum(md*.85,cap(WS))+np.minimum(md*.15,15*W['wf']*W['trips'])
    base_car=carried(W['mydem'],30)
    # café and restaurant upgrades (as simulation 11)
    cafe_cap=BP['CAFE_CAP']; sp=W['spend']; caf=W['cafe']; rest=W['rest']; staff=W['staff']
    def cafe_gain(cr,cc): return caf*(np.minimum(cafe_cap+cc,sp*cr)-np.minimum(cafe_cap,sp))
    def rest_gain(rr,rc,cook=45): return rest*(np.minimum(np.minimum(staff*cook,300+rc),sp*1.5*rr)-np.minimum(np.minimum(staff*45,300),sp*1.5))
    v['coffee']=cafe_gain(1.25,30); v['fridge']=cafe_gain(1.30,35); v['beer']=cafe_gain(1.20,30)
    v['barista']=caf*(np.minimum(cafe_cap*1.5,sp)-np.minimum(cafe_cap,sp))-6
    v['grill']=rest_gain(1.25,80); v['secondcook']=rest_gain(1.20,0); v['headchef']=rest_gain(1.60,60)-14*rest; v['wine']=rest_gain(1.15,0); v['waiter']=rest_gain(1.,0,54)-7*rest
    tot=W['tot']; app=W['appeal']
    for nm,rv,mg,cp,up in (('v_snacks',.004,2,40,1.5),('v_drinks',.005,2,40,1.5),('v_coffee',.006,2,40,2),('v_news',.002,1,20,.5),('v_chargers',.004,3,40,1),('v_souvenir',.0015,6,20,1)):
        v[nm]=np.minimum(cp,rv*tot*app)*mg*ev-up
    # station items: bins and toilets mean fewer cleaners for the same crowd; benches, lighting, board win passengers through appeal
    pe=W['pax_ema']; lit=.02*pe+3*caf+6*rest; sick=5*pe/400
    need=lambda l,s_:np.ceil((l+s_)/7*1.5)
    v['bins']=(need(lit,sick)-need(lit*.75,sick))*8; v['toilets']=(need(lit,sick)-need(lit,sick*.4))*8
    seats=30*W['ws']+15*W['wf']; sh0=share_of(W,seats,app)
    for nm,ab in (('benches',.03),('lighting',.04),('board',.03)):
        sh1=share_of(W,seats,np.minimum(app+ab,1.1+ab)); md1=W['dem']*sh1
        v[nm]=((carried(md1,30)-base_car)*W['tick']).sum(-1)
    # wagons: value of ONE extra item on the busiest line, per block
    lo=W['lo']; et=W['trips']
    dd=((carried(W['mydem'],30+25/np.maximum(W['ws'],1))-base_car)*W['tick']).sum(-1)     # one double-deck instead of one standard wagon
    v['doubledeck_premium']=dd-1
    v['dining_car']=np.where(lo.sum(-1)>0,W['pax'].sum(-1)/np.maximum(lo.sum(-1),1)*.05*2*ev*W_pm,0)-8
    v['mail_van']=np.where(lo[...,0]>0,np.minimum(W['d']*2*.55*np.minimum(1,W['mydem'][...,0]/np.maximum(W['dem'][...,0],1)),80*et[...,0])*FARE[0]*.1,0)-5
    v['sleeper']=np.where(lo[...,2]>0,np.minimum(.15*W['mydem'][...,2]*.8/np.maximum(lo[...,2],1),20*et[...,2])*W['tick'][...,2]*6,0)-4
    v['bar_car']=np.where(lo[...,2]>0,W['pax'][...,2]/np.maximum(lo[...,2],1)*.3*2.5*ev,0)-6
    # locomotive types: one more train of that type on the near line, compared with the standard one
    def train_net(k,spd,maxw,up):
        t=np.floor(W['d'][...,None]/(TT[k]/spd))[...,0]; seats_t=maxw*30
        free=np.maximum(0,W['mydem'][...,k]-cap(30)[...,k])+W['mydem'][...,k]/np.maximum(lo[...,k]+1,1)
        return np.minimum(free,seats_t*t)*W['tick'][...,k]-(t+1)*(RUN[k]+maxw)-up-maxw*3
    for t,(spd,mw,up) in {'mule':(.8,2,12),'standard':(1.,6,20),'regional':(1.15,6,28),'express':(1.4,6,40),'flagship':(1.6,8,60)}.items():
        for k in range(3): v[f'loco_{t}_line{k}']=train_net(k,spd,mw,up)
    out[strat]={k:per_day(x,W) for k,x in v.items()}
json.dump(out,open('frozen11_out.json','w'),indent=1)
for k in out['builder']: print(f"{k:20s} builder {out['builder'][k]:9.0f}/day   careful {out['careful'][k]:9.0f}/day")
