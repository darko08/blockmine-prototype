import pot_sim as P
P.TYPES['grinder']=dict(share=.02,floors=(1,1),ch=(2,2),spot=.6,esc=.9,rest=(5,10));P.TYPES['casual']['share']=.58
for g in (.02,.05,.15):
    b=P.sim(hours=24,ctrl=g);P.sim.sref=b['s_mean']
    P.show(f'STEERED doors, step {g} per bell, 100 players 24 h (sniper plays only above +15%)',P.sim(hours=24,ctrl=g))
b=P.sim(hours=24,ctrl=.05);P.sim.sref=b['s_mean']
P.show('STEERED .05, sniper plays whenever above +3%',P.sim(hours=24,ctrl=.05,snipe=1.03))
P.show('STEERED .05, 1000 players 3 h',P.sim(N=1000,hours=3,ctrl=.05,snipe=1.03))
P.show('STEERED .05, casuals twice as clumsy',P.sim(hours=24,ctrl=.05,casual_bad=2,snipe=1.03))
P.show('STEERED .05, tiny seed 3000 and K=150k',P.sim(hours=24,ctrl=.05,seed_pot=3000,snipe=1.03))
