# Bribe in the pot model: paid in the token and burned (it never enters the pot). Effect: the first guard who catches you lets you go.
import pot_sim as P, copy
base=copy.deepcopy(P.TYPES)
def setup(bribers):
    P.TYPES.clear();P.TYPES.update(copy.deepcopy(base));del P.TYPES['sniper']
    P.TYPES['casual']['share']=.50;P.TYPES['regular']['share']=.26;P.TYPES['pro']['share']=.06
    for nm,fl in (('f1',(1,1)),('f5',(5,5)),('f10',(10,10))):               # fixed-floor probes, regular skill, with and without a bribe
        for b in (0,1):P.TYPES[nm+('+bribe' if b else '')]=dict(share=.03,floors=fl,ch=(2,2),spot=1.0,esc=.8,rest=(20,120),bribe=b)
    if bribers:                                                                # everyone decent bribes on every run
        P.TYPES['regular']['bribe']=1;P.TYPES['pro']['bribe']=1
def run(tag,bribers):
    setup(bribers);r=P.sim(N=200,hours=20,K=600000,seed_pot=600000,seed=5)
    print(f"\n== {tag} ==  house {r['house_pct']:.2f}% of fees, doors paid short {r['short']:.0f}, door scale {r['s_mean']:.2f}")
    for k,(n,runs,rtp) in r['res'].items():
        fee,won,out=r['det'][k];print(f"   {k:11s} {n:3d} players {runs:6d} runs  fee/run {fee:5.0f}  won/run {won:5.0f}  got out {out:3.0f}%  returned {rtp:4.0f}%")
    d=r['det'];print('   BRIBE IS WORTH (extra points won per run): '+'  '.join(f"floor {k[1:]}: {d[k+'+bribe'][1]-d[k][1]:+.0f}" for k in ('f1','f5','f10')))
    return r
import sys
P.sim.fill=True
a=run('WITH the fill rule (doors pay 40% right after a bell, full after 2 min) · few bribers',False)
b=run('WITH the fill rule · every regular and pro bribes',True)
