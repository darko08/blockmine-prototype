import pot_sim as P
P.TYPES['grinder']=dict(share=.02,floors=(1,1),ch=(2,2),spot=.6,esc=.9,rest=(5,10));P.TYPES['casual']['share']=.58
P.sim.sref=1.07
P.show('PROPORTIONAL, deep pot K=600k, sniper plays above +5%',P.sim(hours=24,K=600000,snipe=1.05))
P.show('PROPORTIONAL, very deep pot K=2M, sniper above +3%',P.sim(hours=24,K=2000000,seed_pot=400000,snipe=1.03))
P.show('PROPORTIONAL, K=2M, 1000 players 3 h, sniper above +3%',P.sim(N=1000,hours=3,K=2000000,seed_pot=2000000,snipe=1.03))
