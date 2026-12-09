import pot_sim as P
P.TYPES.clear();P.TYPES['f10']=dict(share=1,floors=(10,10),ch=(2,2),spot=1.0,esc=.8,rest=(20,120))
print([round(P.sim(N=30,hours=20,K=600000,seed_pot=600000,seed=s)['det']['f10'][2]) for s in (1,2,3,4,5,6,7,8)])
