# Shared-pot model, 30 days. Every run fee (300) goes 7% to the house, 93% into the pot.
# Payout rule: a player who gets out is paid  haul_points * pot / REF  where haul_points is what the game shows today
# (door roll, shift, fill, bars) and REF is the pot size at which payouts equal today's table.  => a full average floor-10 door (~900) pays ~900/REF of the pot.
import json,math,random,statistics as S,sys
sys.path.insert(0,'/tmp/agent_econ2'); import ev2
FEE=300; CUT=.07; DAY=86400
ACTS=ev2.ACTS; SHARE=ev2.SHARE
def pool(rows): return {a:[r for r in rows if r['act']==a] for a in ACTS}
def play(rng,P):
    """one run for a style: returns (duration s, haul points or 0)"""
    a=rng.choices(ACTS,SHARE)[0]; r=rng.choice(P[a]); bell=rng.expovariate(1/600); age=rng.expovariate(1/600)
    if r.get('stuck') or r['kind']=='SEALED IN': return bell+3,0
    if r['kind']=='CAUGHT': return (r['tEnd'],0) if bell>r['tEnd']-3 else (bell+3,0)
    tl=(r['tEnd']-3) if r.get('tLift') is not None else r['tLad0']-1.8
    if bell<tl: return bell+3,0
    return r['tEnd'],ev2.haul(r,age)
def sim(rng,pools,nplayers,nfast,seed_fees,ref_fees,runs_per_day=6,bank_fees=20,days=30):
    REF=ref_fees*FEE; pot=seed_fees*FEE; house=0
    pl=[dict(fast=i<nfast,w=bank_fees*FEE,broke=None,runs=0,paid=0,won=0,wins=0) for i in range(nplayers)]
    ev=[]   # (time, player) session starts; each session = runs_per_day runs back to back
    import heapq
    for d in range(days):
        for i in range(nplayers): heapq.heappush(ev,(d*DAY+rng.uniform(0,DAY-3*3600),0,i,0,runs_per_day))   # (t, kind 0=start run 1=finish, player, haul, runs left)
    potlog=[];pays=[];seed_left=seed_fees*FEE
    seed_gone=None
    while ev:
        t,kind,i,h,left=heapq.heappop(ev); p=pl[i]
        if kind==0:
            if p['w']<FEE:
                if p['broke'] is None: p['broke']=t/DAY
                continue
            p['w']-=FEE; p['runs']+=1; p['paid']+=FEE; house+=FEE*CUT; pot+=FEE*(1-CUT)
            dur,hl=play(rng,pools['fast' if p['fast'] else 'care'])
            heapq.heappush(ev,(t+dur,1,i,hl,left-1))
        else:
            if h>0:
                pay=min(pot,h*pot/REF); pot-=pay; p['w']+=pay; p['won']+=pay; p['wins']+=1; pays.append(pay)
                seed_left*=max(0,1-h/REF)
                if seed_gone is None and seed_fees and seed_left<.1*seed_fees*FEE: seed_gone=t/DAY
            if left>0: heapq.heappush(ev,(t+20,0,i,0,left))
        potlog.append((t,pot))
    return dict(pl=pl,pot=pot,house=house,potlog=potlog,pays=pays,seed_left=seed_left,seed_gone=seed_gone)
def run(pools,crowds=((2,1),(3,1),(5,2),(10,3),(30,9)),seeds=(0,30,100),ref=32,reps=40,**k):
    out=[]
    for n,nf in crowds:
        for sd in seeds:
            R=[sim(random.Random(1000*n+sd+7*j),pools,n,nf,sd,ref,**k) for j in range(reps)]
            # time-weighted pot (sample at the events of the last 20 days), payout per win, returns by style, broke
            def lat(r): 
                x=[p for t,p in r['potlog'] if t>5*DAY]; return x or [r['pot']]
            potm=S.mean(S.mean(lat(r)) for r in R)/FEE
            pot10=S.mean(sorted(lat(r))[len(lat(r))//10] for r in R)/FEE
            pay=S.mean(S.mean(r['pays']) if r['pays'] else 0 for r in R)/FEE
            payl=S.mean(S.mean([x for x in r['pays'][-max(1,len(r['pays'])//2):]]) if r['pays'] else 0 for r in R)/FEE
            def ret(fast): 
                a=sum(p['won'] for r in R for p in r['pl'] if p['fast']==fast); b=sum(p['paid'] for r in R for p in r['pl'] if p['fast']==fast); return 100*a/b if b else float('nan')
            def broke(fast):
                P=[p for r in R for p in r['pl'] if p['fast']==fast]; b=[p['broke'] for p in P if p['broke'] is not None]
                return 100*len(b)/len(P), (S.median(b) if b else float('nan'))
            out.append(dict(n=n,nf=nf,seed=sd,pot=potm,pot10=pot10,pay=pay,paylate=payl,retF=ret(True),retC=ret(False),brokeC=broke(False),brokeF=broke(True),end=S.mean(r['pot'] for r in R)/FEE,seedleft=S.mean(r['seed_left'] for r in R)/FEE,house=S.mean(r['house'] for r in R)/FEE,seedgone=S.median([r['seed_gone'] if r['seed_gone'] is not None else 99 for r in R]),fastwin=100*sum(p['won']-p['paid'] for r in R for p in r['pl'] if p['fast'])/max(1,len(R)*FEE),carewin=100*sum(p['won']-p['paid'] for r in R for p in r['pl'] if not p['fast'])/max(1,len(R)*FEE),runs=S.mean(sum(p['runs'] for p in r['pl']) for r in R)))
    return out
def show(out,title):
    print('==',title)
    print('players(fast) seed | pot avg  pot low10% | win pays (fees) late | fast back/100  careful back/100 | careful broke% (median day) fast broke% | pot at end  seed left | house take  runs')
    for o in out:
        print(f"{o['n']:3d} ({o['nf']})      {o['seed']:4d} | {o['pot']:6.1f}  {o['pot10']:6.1f}     | {o['pay']:5.2f}  {o['paylate']:5.2f}       | {o['retF']:6.1f}        {o['retC']:6.1f}          | {o['brokeC'][0]:4.0f}% (d{o['brokeC'][1]:4.1f})        {o['brokeF'][0]:4.0f}% (d{o['brokeF'][1]:4.1f}) | {o['end']:6.1f}   {o['seedleft']:6.2f} | {o['house']:6.1f} {o['runs']:6.0f} | seed 90% gone by day {o['seedgone']:.1f} | net fees: fast {o['fastwin']/100:+.0f} careful {o['carewin']/100:+.0f}")
if __name__=='__main__':
    care=ev2.load(sys.argv[1]); fast=ev2.load(sys.argv[2]); pools=dict(care=pool(care),fast=pool(fast))
    show(run(pools,ref=32),'payout = game points x pot/(32 fees); 6 runs/day each; bankroll 20 fees')
    show(run(pools,ref=32,seeds=(30,),bank_fees=1e6),'same, bottomless wallets (nobody goes broke)')
    show(run(pools,ref=64,seeds=(0,30)),'payout = game points x pot/(64 fees)')
    show(run(pools,ref=32,seeds=(30,),runs_per_day=20),'32 fees, 20 runs a day')
