import sys,json
sys.path.insert(0,'/tmp/agent_econ2'); import ev2
def w(rows,**k):
    W,tot=ev2.weighted(rows,**k); return W,tot
def line(lab,care,fast,**k):
    c,ct=w(care,**k); f,ft=w(fast,**k)
    print(f"{lab:44s} careful {c['ret']:5.1f} (q{ct[ev2.ACTS[0]]['ret']:4.0f} b{ct[ev2.ACTS[1]]['ret']:4.0f} r{ct[ev2.ACTS[2]]['ret']:3.0f}) sealed {c['sealed']:3.0f} | fast {f['ret']:5.1f}±{f['se']:3.1f} (q{ft[ev2.ACTS[0]]['ret']:4.0f} b{ft[ev2.ACTS[1]]['ret']:4.0f} r{ft[ev2.ACTS[2]]['ret']:3.0f}) sealed {f['sealed']:3.0f}")
if __name__=='__main__':
    care=ev2.load(sys.argv[1]); fast=ev2.load(sys.argv[2])
    line('as built',care,fast)
    for m in (.95,.9,.85,.8): line(f'door value x{m} ({round(960*m)})',care,fast,mult=m)
    for e in (15,30,45,60,90): line(f'ride {50+e} s',care,fast,extra=e)
    for f in (.05,.1,.15,.2): line(f'hoist fee {int(f*100)}% of bag',care,fast,fee=f)
    for q in (.9,.8): line(f'quiet shifts x{q} on this floor',care,fast,actmult={ev2.ACTS[0]:q,ev2.ACTS[1]:1,ev2.ACTS[2]:1})
    for q in (.92,.85): line(f'quiet and busy x{q}',care,fast,actmult={ev2.ACTS[0]:q,ev2.ACTS[1]:q,ev2.ACTS[2]:1})
