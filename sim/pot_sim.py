# Pot model, 100 players at once. Each player has his own copy of the building; all doors are paid from ONE pot.
# Rules tested: house takes 10% of every fee first; 90% goes in the pot; a door pays weight * (pot / K), locked when drilling starts;
# a vault you robbed stays empty for you until the next bell (so you must go deeper); loot of caught/sealed runners returns to the pot.
import random, math, heapq, statistics as st, sys
import pavia_sim as S
W=[275,300,340,390,460,540,640,760,980,1180]           # door weights per floor
RUN,EXTRA,HOUSE=300,250,0.10
TYPES={ # share, floors they try, charges, spot multiplier, escape chance, think time between runs (s)
 'casual': dict(share=.60,floors=(1,3),ch=(1,2),spot=1.6,esc=.6,rest=(30,240)),
 'regular':dict(share=.30,floors=(1,6),ch=(1,3),spot=1.0,esc=.8,rest=(20,120)),
 'pro':    dict(share=.08,floors=(1,10),ch=(1,4),spot=.6,esc=.9,rest=(5,40)),
 'sniper': dict(share=.02,floors=(1,1),ch=(2,2),spot=.6,esc=.9,rest=(5,10)),   # bot: only plays when the pot is fat
}
def one_run(L,n,T,gm,rng,t0,bell_at):
    """returns outcome, list of door weights taken, duration"""
    spot=S.SPOT*T['spot'];esc=T['esc'];G=lambda f:S.nguards(f-1,gm);t=S.LADDER
    br=[1 if T.get('bribe') else 0]
    def caught():
        if br[0]:br[0]=0;return False      # bribe: the first guard who catches you lets you go, once per run
        return True
    for f in range(2,L+1):
        dt=S.CORR/S.WALK+S.GATE+S.LADDER
        if rng.random()<1-math.exp(-spot*G(f-1)*dt) and rng.random()>esc and caught(): return 'caught',[],t
        t+=dt
    if t0+t>bell_at: return 'sealed',[],t
    got=[];kg=0;xw=0
    for k in range(n):
        dt=400/S.WALK+(3.05+.45*(L-1))+3.0+2.8
        if rng.random()<1-math.exp(-spot*3*G(L)*dt):
            if rng.random()>esc:
                if caught(): return 'caught',got,t
            else: break
        t+=dt;xw+=400
        if t0+t>bell_at: return 'sealed',got,t
        got.append(W[L-1]*rng.uniform(.8,1.25));kg+=4*(1.4+.6*L)
    sf=1-.45*min(1,kg/30);up=(xw/S.WALK+(L-1)*(S.CORR/S.WALK+S.LADDER)+S.LADDER)/sf
    for f in range(L,0,-1):
        if rng.random()<1-math.exp(-spot*G(f)*S.CORR/S.WALK/sf*.5) and rng.random()>esc*.8 and caught(): return 'caught',got,t+up/2
    if t0+t+up-S.SEAL>bell_at: return 'sealed',got,bell_at-t0
    return 'out',got,t+up
def sim(N=100,hours=48,K=150000,seed_pot=30000,casual_bad=1.0,snipe=1.15,seed=1,quiet=False,ctrl=0):
    rng=random.Random(seed);pot=float(seed_pot);house=0.0;t=0;END=hours*3600
    bells=[];b=0
    while b<END+3600: b+=rng.expovariate(1/600);bells.append(b)
    names=list(TYPES);players=[]
    for i in range(N):
        r=rng.random();acc=0
        for nm in names:
            acc+=TYPES[nm]['share']
            if r<=acc:break
        players.append(dict(type=nm,paid=0,won=0,runs=0,used={},blk=-1))
    q=[(rng.uniform(0,300),i) for i in range(N)];heapq.heapify(q)
    bi=0;sc=1.0;short=0;sser=[];minpot=pot;outs={'out':0,'sealed':0,'caught':0};eq=[]
    while q:
        t,i=heapq.heappop(q)
        if t>END:break
        while bells[bi]<=t:
            bi+=1
            if ctrl:sc=max(.3,min(3,sc*(1+ctrl*(pot/K-1))))   # slow steering, once per bell
        P=players[i];T=dict(TYPES[P['type']])
        if P['type']=='casual':T['spot']*=casual_bad
        if P['blk']!=bi:P['blk']=bi;P['used']={}
        s=sc if ctrl else pot/K
        if P['type']=='sniper' and s<snipe*sim.sref:
            heapq.heappush(q,(t+60,i));continue
        L=rng.randint(*T['floors']);n=rng.randint(*T['ch'])
        while P['used'].get(L,0)>=(4 if L==10 else 5) and L<10:L+=1      # robbed floors stay empty until the bell
        n=min(n,(4 if L==10 else 5)-P['used'].get(L,0))
        if n<=0:heapq.heappush(q,(bells[bi]+rng.uniform(1,30),i));continue
        gm=int(bells[bi]*7)%3
        out,got,dur=one_run(L,n,T,gm,rng,t,bells[bi])
        fee=RUN+EXTRA*(n-1)
        if out=='out':fee-=EXTRA*(n-len(got))                              # unused charges are paid back
        P['used'][L]=P['used'].get(L,0)+len(got)
        house+=HOUSE*fee;pot+=(1-HOUSE)*fee
        pay=0
        if out=='out':
            for w in got:
                age=t-(bells[bi-1] if bi else 0)+(L-1)*(S.CORR/S.WALK+S.GATE+S.LADDER)+20
                want=w*(sc if ctrl else pot/K)*(S.fill(age) if sim.fill else 1);v=min(want,pot);short+=want-v;pot-=v;pay+=v                          # locked at the pot's level, never more than the pot holds
        P['paid']+=fee;P['won']+=pay;P['runs']+=1;P['out']=P.get('out',0)+(out=='out');outs[out]+=1
        minpot=min(minpot,pot);sser.append((t,sc if ctrl else pot/K))
        heapq.heappush(q,(t+dur+rng.uniform(*T['rest']),i))
    res={};det={}
    for nm in names:
        ps=[p for p in players if p['type']==nm];pd=sum(p['paid'] for p in ps)
        res[nm]=(len(ps),sum(p['runs'] for p in ps),100*sum(p['won'] for p in ps)/pd if pd else 0);rr=sum(p['runs'] for p in ps) or 1;det[nm]=(pd/rr,sum(p['won'] for p in ps)/rr,100*sum(p.get('out',0) for p in ps)/rr)
    late=[x for tt,x in sser if tt>END/2]
    tot=sum(p['paid'] for p in players)
    return dict(det=det,short=short,res=res,house=house,house_pct=100*house/tot,pot_end=pot,minpot=minpot,s_mean=st.mean(late),s_cv=st.pstdev(late)/st.mean(late),s_min=min(late),s_max=max(late),runs=len(sser),outs=outs,
                t90=next((tt/3600 for tt,x in sser if abs(x-st.mean(late))<.1*st.mean(late)),None))
sim.sref=1.0;sim.fill=False
def show(tag,r):
    print(f"\n== {tag} ==  runs {r['runs']}  house {r['house']:.0f} pts = {r['house_pct']:.2f}% of fees  pot end {r['pot_end']:.0f} (lowest ever {r['minpot']:.0f}; doors paid short by {r['short']:.0f})")
    print(f"   door scale: mean {r['s_mean']:.2f}, swings ±{100*r['s_cv']:.0f}%, range {r['s_min']:.2f}–{r['s_max']:.2f}; settles after {r['t90']:.1f} h; outcomes {r['outs']}")
    print('   returned to players: '+'  '.join(f"{k} ({v[0]} players, {v[1]} runs) {v[2]:.0f}%" for k,v in r['res'].items()))
if __name__=='__main__':
    base=sim();sim.sref=base['s_mean'];show('BASE: 100 players, 48 h, K=150k, seed pot 30k',sim())
    for K in (30000,600000):show(f'pot depth K={K}',sim(K=K))
    show('casuals twice as clumsy',sim(casual_bad=2.0))
    show('no seed money (pot starts at 0)',sim(seed_pot=0))
    show('1000 players',sim(N=1000,hours=12))
    show('10 players only',sim(N=10))
    # all-pro table: nobody to win from
    TYPES['casual']['share']=0;TYPES['regular']['share']=0;TYPES['pro']['share']=.98
    show('only pros and bots',sim())
