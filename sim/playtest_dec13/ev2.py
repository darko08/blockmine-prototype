import json,math,random,statistics as S,sys,glob
ACTS=['QUIET NIGHT','BUSY AFTERNOON','SETTLEMENT RUSH']; SHARE=[.30,.42,.28]
AG=[i*2+1 for i in range(100)]; AW=[math.exp(-(a-1)/600)-math.exp(-(a+1)/600) for a in AG]; ATAIL=math.exp(-200/600)
def haul(r,A,mult=1.0,fee=0.0,actmult=None):
    m=mult*(actmult[r['act']] if actmult else 1)
    return (1-fee)*sum(round(round(b['b']*m*min(1,.4+(A+b['t'])/200))/4) for b in r['bars'])
def ehaul(r,**k): return sum(w*haul(r,a,**k) for a,w in zip(AG,AW))+ATAIL*haul(r,1e9,**k)
def traj(r,extra=0.0,mean=600.0,**k):
    C=r['plan']['charges']; cost=300+250*(C-1); used=r.get('used',0); refund=250*min(C-used,C-1)
    if r.get('stuck') or r['kind']=='SEALED IN': return dict(cost=cost,back=0,pout=0,pc=0,ps=1,full=0,T=None)
    if r['kind']=='CAUGHT':
        pc=math.exp(-max(0,r['tEnd']-3)/mean); return dict(cost=cost,back=0,pout=0,pc=pc,ps=1-pc,full=0,T=None)
    hoist=r.get('tLift') is not None
    tl=(r['tEnd']+extra-3) if hoist else r['tLad0']-1.8
    pout=math.exp(-max(0,tl)/mean); full=ehaul(r,**k)+refund
    return dict(cost=cost,back=pout*full,pout=pout,pc=0,ps=1-pout,full=full,T=r['tEnd']+(extra if hoist else 0))
def summ(rows,**k):
    tr=[traj(r,**k) for r in rows]; n=len(tr)
    if not n: return None
    cost=tr[0]['cost']; b=[t['back'] for t in tr]
    return dict(n=n,ret=100*S.mean(b)/cost,se=100*S.pstdev(b)/math.sqrt(n)/cost,caught=100*S.mean(t['pc'] for t in tr),sealed=100*S.mean(t['ps'] for t in tr),
       rawc=sum(r['kind']=='CAUGHT' for r in rows),stuck=sum(bool(r.get('stuck')) for r in rows),trip=S.median([t['T'] for t in tr if t['T']] or [float('nan')]),full=S.mean([t['full'] for t in tr if t['T']] or [0]))
fm=lambda s:'-' if s is None or s!=s else '%d:%02d'%(s//60,s%60)
med=lambda a:S.median(a) if a else float('nan')
def weighted(rows,**k):
    tot={a:summ([r for r in rows if r['act']==a],**k) for a in ACTS}
    if any(v is None for v in tot.values()): return None,tot
    w=lambda key:sum(sh*tot[a][key] for a,sh in zip(ACTS,SHARE))
    return dict(ret=w('ret'),se=math.sqrt(sum((sh*tot[a]['se'])**2 for a,sh in zip(ACTS,SHARE))),caught=w('caught'),sealed=w('sealed'),trip=w('trip'),n=sum(tot[a]['n'] for a in ACTS)),tot
def report(rows,label,quiet=False,**k):
    fl=str(rows[0]['plan']['floor'])
    W,tot=weighted(rows,**k)
    if not quiet:
        print('==',label,'runs',len(rows),k or '')
        print(f"{'level':10s} {'n':>4s} {'reach':>6s} {'door>lift':>9s} {'trip':>6s} {'caught%':>7s} {'sealed%':>7s} {'back/100':>12s} rawC stuck  haul")
        for a in ACTS:
            rr=[r for r in rows if r['act']==a]; s=tot[a]
            if not s: continue
            ok=[r for r in rr if r['kind']=='OUT' and not r.get('stuck')]
            d2h=med([r['tLift']-r['tLeave'] for r in ok if r.get('tLift') and r.get('tLeave')])
            print(f"{a[:10]:10s} {s['n']:4d} {fm(med([r['reach'][fl] for r in rr if fl in r['reach']])):>6s} {fm(d2h):>9s} {fm(s['trip']):>6s} {s['caught']:7.1f} {s['sealed']:7.1f} {s['ret']:7.1f}±{s['se']:4.1f} {s['rawc']:4d} {s['stuck']:4d} {s['full']:6.0f}")
        if W: print(f"{'WEIGHTED':10s} {W['n']:4d} {'':6s} {'':9s} {fm(W['trip']):>6s} {W['caught']:7.1f} {W['sealed']:7.1f} {W['ret']:7.1f}±{W['se']:4.1f}")
    return W,tot
def load(f): return [json.loads(l) for l in open(f)]
if __name__=='__main__':
    for f in sys.argv[1:]:
        rows=load(f)
        for tag in sorted(set(r['tag'] for r in rows)): report([r for r in rows if r['tag']==tag],f.split('/')[-1]+' '+tag)
