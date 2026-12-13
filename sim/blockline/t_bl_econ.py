# Plays the real game page headless for many blocks and compares with simulation 10.
import re,time,json
from playwright.sync_api import sync_playwright
U='http://localhost:8814/blockline/'
JS='''([mode,policy,blocks,seed])=>{
 let s=seed;const rnd=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};Math.random=rnd;
 __bl.newGame(mode,false);const S=__bl.S;let bust=-1;
 const gauss=()=>(rnd()+rnd()+rnd()-1.5)*1.41;
 for(let b=0;b<blocks&&!S.bust;b++){
  const d=Math.max(12,-Math.log(1-rnd())*600);for(let t=0;t<d;t+=1)__bl.step(1);
  __bl.bell(Math.min(3,Math.max(.2,Math.exp(-.125+.5*gauss()))),'t');
  if(S.bust){bust=b;break}
  S.cleaners=Math.ceil((.02*S.paxEma+3*S.cafe+6*S.rest+5*S.paxEma/400)/7*1.5);
  if(policy==='builder'&&b%6===0&&b>144){
   const L=S.lines[0];const w=L.trains.reduce((a,t)=>a+t.ws+t.wf,0);
   const tryit=(a,k)=>{const c0=S.debt+S.cash;__bl.act(a,k);return S.debt+S.cash!==c0};
   if(L.wait+L.waitR>40&&w<6*L.trains.length)tryit('wag',0);
   else if(L.wait+L.waitR>80)tryit('train',0);
   else if(!S.lines[1].open&&S.cash>20000)tryit('open',1);
   else if(S.lines[1].open&&S.lines[1].wait>40)tryit('wag',1);
   S.mechs=Math.ceil(S.lines.reduce((a,L)=>a+L.trains.length,0)/6);
  }
 }
 return {bust,blocks:S.blocks,debt:Math.round(S.debt),cash:Math.round(S.cash),net:Math.round(__bl.worth()-S.debt),trains:S.lines.reduce((a,L)=>a+L.trains.length,0),appeal:+S.appeal.toFixed(2)}}'''
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(); c.route(re.compile('mempool'),lambda r:r.abort())
    p=c.new_page(); p.goto(U); time.sleep(1.5)
    for mode in ('normal','hard'):
        for pol in ('careful','builder'):
            t0=time.time(); res=[p.evaluate(JS,[mode,pol,4032,1000+i]) for i in range(30)]
            alive=[r for r in res if r['bust']<0]; wk1=sum(1 for r in res if 0<=r['bust']<1008)
            import statistics as S
            print(f"{mode:6s} {pol:8s} survive 4 weeks {len(alive)}/30, bankrupt week 1 {wk1}, median net worth {S.median([r['net'] for r in alive]) if alive else 0:.0f}, trains {S.median([r['trains'] for r in alive]) if alive else 0}, in debt {sum(1 for r in alive if r['debt']>0)}  ({time.time()-t0:.0f}s)")
    b.close()
