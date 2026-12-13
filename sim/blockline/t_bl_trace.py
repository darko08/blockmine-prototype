import re,time
from playwright.sync_api import sync_playwright
JS='''([mode,seed])=>{let s=seed;const rnd=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};Math.random=rnd;
 __bl.newGame(mode,false);const S=__bl.S;const gauss=()=>(rnd()+rnd()+rnd()-1.5)*1.41;let fares=0,pax=0,n=0,dsum=0;const out=[];
 for(let b=0;b<300&&!S.bust;b++){const d=Math.max(12,-Math.log(1-rnd())*600);const c0=S.totalEarn;for(let t=0;t<d;t+=1)__bl.step(1);
  fares+=S.earnBlock;pax+=S.blockPax;dsum+=d;n++;__bl.bell(Math.min(3,Math.max(.2,Math.exp(-.125+.5*gauss()))),'t');
  S.cleaners=Math.ceil((.02*S.paxEma+3*S.cafe+6*S.rest+5*S.paxEma/400)/7*1.5);}
 return {blocks:n,bust:S.bust,fares_minus_run_per_block:Math.round(fares/n),pax_per_block:Math.round(pax/n),avg_d:Math.round(dsum/n),debt:Math.round(S.debt),share:S.lines[0].share.toFixed(2),appeal:S.appeal.toFixed(2),cleaners:S.cleaners}}'''
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(); c.route(re.compile('mempool'),lambda r:r.abort())
    p=c.new_page(); p.goto('http://localhost:8814/blockline/'); time.sleep(1.5)
    for sd in (1,2,3): print(p.evaluate(JS,['hard',sd]))
    b.close()
