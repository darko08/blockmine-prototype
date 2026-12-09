import pot_sim as P
P.TYPES['grinder']=dict(share=.02,floors=(1,1),ch=(2,2),spot=.6,esc=.9,rest=(5,10))   # same bot as the sniper but plays always
P.TYPES['casual']['share']=.58
b=P.sim(hours=24);P.sim.sref=b['s_mean']
P.show('BASE + grinder bot, 24 h',P.sim(hours=24))
P.show('1000 players, 3 h',P.sim(N=1000,hours=3))
P.show('10 players, 48 h',P.sim(N=10,hours=48))
P.show('10 players, small pot K=20k',P.sim(N=10,hours=48,K=20000,seed_pot=5000))
for k in P.TYPES:P.TYPES[k]['share']=0
P.TYPES['pro']['share']=.9;P.TYPES['sniper']['share']=.05;P.TYPES['grinder']['share']=.05
P.show('only pros and bots, 24 h',P.sim(hours=24))
