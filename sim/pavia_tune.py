import pavia_sim as S
from multiprocessing import Pool
def grid(args):
    acts,base=args
    S.BASE=base
    out=[]
    for act in acts:
        best=max((S.ret(L,n,w,act,S.bell_cardano,N=4000)[0],L,n,w) for L in range(1,11) for n in (1,2,3,4) for w in (0,120,200))
        out.append((act[0],round(best[0]*100,1),best[1:]))
    return out
B0=[290,320,360,410,480,560,660,780,1010,1250]
cands={
 'now':([('quiet',.85,0),('market',1.0,1),('friday',1.1,2)],B0),
 'A':([('quiet',.82,0),('market',.95,1),('friday',1.0,2)],B0),
 'B':([('quiet',.82,0),('market',.95,1),('friday',1.0,2)],[275,300,340,390,460,540,640,760,980,1180]),
 'C':([('quiet',.8,0),('market',.93,1),('friday',.98,2)],[270,295,335,385,455,535,630,745,960,1150]),
}
with Pool(4) as p:
    for k,r in zip(cands,p.map(grid,list(cands.values()))):print(k,r)
