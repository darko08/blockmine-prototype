import json,math,random,statistics as S,os,collections
D=os.path.dirname(os.path.abspath(__file__))+'/'
ACTS=['QUIET NIGHT','BUSY AFTERNOON','SETTLEMENT RUSH']
AG=[i*2+1 for i in range(100)]  # A grid midpoints 0..200
AW=[math.exp(-(a-1)/600)-math.exp(-(a+1)/600) for a in AG]; ATAIL=math.exp(-200/600)
def load(tag,sub='data'):
    p=D+sub+'/'+tag+'.jsonl'
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
def haul(r,A,f=1.0):
    return sum(round(round(b['b']*min(1,.4+(A+f*b['t'])/200))/4) for b in r['bars'])
def ehaul(r,mode='any',f=1.0):
    if mode=='bell': return haul(r,0,f)
    return sum(w*haul(r,a,f) for a,w in zip(AG,AW))+ATAIL*haul(r,1e9,f)
def traj(r,C,mode='any',f=1.0,nocatch=False,mean=600.0):
    """expected money back and outcome shares for one played run, over the bell (and block age)"""
    cost=300+250*(C-1); used=r.get('used',0); refund=250*min(C-used,C-1)
    stuck=bool(r.get('stuck')); kind=r['kind']
    if stuck or kind=='SEALED IN': return dict(cost=cost,back=0,pout=0,pc=0,ps=1,dur=min(r['tEnd'],1e9),T=None)
    if kind=='CAUGHT' and not nocatch:
        pc=math.exp(-max(0,f*r['tEnd']-3)/mean); return dict(cost=cost,back=0,pout=0,pc=pc,ps=1-pc,dur=f*r['tEnd'],T=None)
    if kind=='CAUGHT': return None
    tl=f*r['tLad0']; pout=math.exp(-max(0,tl-1.8)/mean)
    return dict(cost=cost,back=pout*(ehaul(r,mode,f)+refund),pout=pout,pc=0,ps=1-pout,dur=f*r['tEnd'],T=f*r['tEnd'],full=ehaul(r,mode,f)+refund)
def summarize(rows,C,mode='any',f=1.0,nocatch=False,mean=600.0,rng=None):
    tr=[traj(r,C,mode,f,nocatch,mean) for r in rows]; tr=[t for t in tr if t]
    n=len(tr)
    if not n: return None
    cost=tr[0]['cost']; backs=[t['back'] for t in tr]
    mb=S.mean(backs); se=(S.pstdev(backs)/math.sqrt(n)) if n>1 else float('nan')
    dur=S.mean(mean*(1-math.exp(-t['dur']/mean))+3*math.exp(-t['dur']/mean) if t['dur']<1e8 else mean for t in tr)
    # median net by sampling the bell
    rng=rng or random.Random(1); nets=[]
    for t in tr:
        for k in range(60):
            u=rng.random()
            nets.append((t.get('full',0)-cost) if u<t['pout'] else -cost)
    return dict(n=n,ret=100*mb/cost,se=100*se/cost,caught=100*S.mean(t['pc'] for t in tr),sealed=100*S.mean(t['ps'] for t in tr),out=100*S.mean(t['pout'] for t in tr),
                net=mb-cost,med=S.median(nets),mins=dur/60,cost=cost,rawcaught=sum(1 for r in rows if r['kind']=='CAUGHT' and not r.get('stuck')),stuck=sum(1 for r in rows if r.get('stuck')),
                Tmed=S.median([t['T'] for t in tr if t['T']]) if any(t['T'] for t in tr) else None)
PLANS=[('a  floor 1, 1 charge','F1c1',1),('   floor 1, 2 charges','F1c2',2),('   floor 1, 4 charges','F1c4',4),
 ('b  floor 2, 1 charge','F2c1',1),('   floor 2, 2 charges','F2c2',2),('   floor 2, 4 charges (3 used)','F2c4',4),
 ('   floor 3, 1 charge','F3c1',1),('   floor 3, 2 charges','F3c2',2),('   floor 3, 4 charges (2 used)','F3c2',4),
 ('   floor 4, 1 charge','F4c1',1),('   floor 4, 2 charges','F4c2',2),('   floor 4, 4 charges (2 used)','F4c2',4),
 ('c  floor 5, 2 charges','F5c2',2),('   floor 5, 4 charges (2 used)','F5c2',4),('   floor 6, 2 charges (1 used)','F6c1',2),('   floor 6, 4 charges (1 used)','F6c1',4),
 ('d  floor 8, 4 charges (1 used)','F8c1',4),('   floor 8, 1 charge','F8c1',1),
 ('e  floor 10, 4 charges (1 used)','F10c1',4),('   floor 10, 1 charge','F10c1',1),('   floor 10, 1 charge, 3 bars','F10c1p3',1),
 ('h  floor 1, 4 ch, read all first','F1c4r',4),('   floor 3, 2 ch, read all first','F3c2r',2),('   floor 4, 2 ch, read all first','F4c2r',2)]
def table(sub='data',plans=PLANS,mode='any',mean=600.0):
    print(f"{'plan':34s} {'runs':>4s} {'caught%':>7s} {'sealed%':>7s} {'avg net':>8s} {'med net':>8s} {'back/100':>9s} {'±se':>5s} {'min/run':>7s} | {'QUIET':>10s} {'BUSY':>10s} {'RUSH':>10s}")
    for lab,tag,C in plans:
        rows=load(tag,sub)
        if not rows: continue
        s=summarize(rows,C,mode,mean=mean)
        acts=[]
        for a in ACTS:
            q=summarize([r for r in rows if r['act']==a],C,mode,mean=mean)
            acts.append(f"{q['ret']:5.1f}±{q['se']:3.1f}" if q else '   -   ')
        print(f"{lab:34s} {s['n']:4d} {s['caught']:7.1f} {s['sealed']:7.1f} {s['net']:8.0f} {s['med']:8.0f} {s['ret']:9.1f} {s['se']:5.1f} {s['mins']:7.2f} | "+' '.join(f"{x:>10s}" for x in acts)+f"   rawC {s['rawcaught']} stuck {s['stuck']} Tmed {s['Tmed'] and round(s['Tmed'])}")
if __name__=='__main__':
    import sys
    table(sys.argv[1] if len(sys.argv)>1 else 'data')
