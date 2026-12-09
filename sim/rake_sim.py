# Compare the house cut at 5%, 7% and 10% in the pot model (deep pot, 100 players, 48 h, 6 independent seeds each).
# The pot is seeded at its own steady level for each cut, so seed money does not flatter or hurt the result.
import statistics as st
import pot_sim as P
P.TYPES['grinder']=dict(share=.02,floors=(1,1),ch=(2,2),spot=.6,esc=.9,rest=(5,10));P.TYPES['casual']['share']=.58
K=600000;DEP=3000
for h in (.05,.07,.10):
    P.HOUSE=h;P.sim.sref=1.0
    s0=st.mean(P.sim(hours=24,K=K,seed_pot=K,seed=90+i)['s_mean'] for i in range(3))
    P.sim.sref=s0
    rs=[P.sim(hours=48,K=K,seed_pot=s0*K,snipe=1.05,seed=i) for i in range(6)]
    print(f"\n== cut {h:.0%} ==  steady door scale {s0:.3f}  house {st.mean(r['house_pct'] for r in rs):.2f}% of fees  "
          f"house pts/48h {st.mean(r['house'] for r in rs):.0f}  lowest pot {min(r['minpot'] for r in rs):.0f}  paid short {sum(r['short'] for r in rs):.0f}")
    for nm in P.TYPES:
        ret=[r['res'][nm][2] for r in rs];paid=st.mean(r['det'][nm][0] for r in rs);won=st.mean(r['det'][nm][1] for r in rs)
        loss=paid-won
        line=f"   {nm:8s} return {st.mean(ret):5.1f}% (range {min(ret):.0f}-{max(ret):.0f})  fee/run {paid:.0f}  net/run {-loss:+.0f}"
        if loss>0: line+=f"  | a {DEP}-pt deposit lasts {DEP/loss:.0f} runs, house earns {h*paid*DEP/loss:.0f} pts from it"
        print(line)
