import re,time,json
from playwright.sync_api import sync_playwright
JS='''([seed,buy])=>{let s=seed;const rnd=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};Math.random=rnd;
 __bl.newGame('normal',false);const S=__bl.S;const gauss=()=>(rnd()+rnd()+rnd()-1.5)*1.41;let shops=0,fares=0;const bought=[];
 for(let b=0;b<1008&&!S.bust;b++){const d=Math.max(12,-Math.log(1-rnd())*600);for(let t=0;t<d;t+=1)__bl.step(1);
  fares+=S.earnBlock;__bl.bell(Math.min(3,Math.max(.2,Math.exp(-.125+.5*gauss()))),'t');shops+=S.shopBlock||0;
  S.cleaners=Math.ceil(((.02*S.paxEma+3*S.cafe+6*S.rest)*(S.up.bins?.75:1)+5*S.paxEma/400*(S.up.toilets?.4:1))/7*1.5);
  if(buy&&b>288&&b%12===0){for(const id of buy){if(!S.up[id]&&S.cash>20000){__bl.act('up',0,id);if(S.up[id])bought.push(id+'@'+b)}}
   if(S.cash>30000&&S.lines[0].trains.every(t=>t.ws+t.wf+t.dc<6)){__bl.act('w',0,'dc')}}}
 return {bust:S.bust,blocks:S.blocks,net:Math.round(__bl.worth()-S.debt),debt:Math.round(S.debt),shopsPerBlock:Math.round(shops/S.blocks),faresPerBlock:Math.round(fares/S.blocks),appeal:+S.appeal.toFixed(2),bought,dc:S.lines[0].trains.map(t=>t.dc)}}'''
errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':1366,'height':900}); c.route(re.compile('mempool'),lambda r:r.abort())
    p=c.new_page(); p.on('pageerror',lambda e:errs.append(str(e)[:300])); p.goto('http://localhost:8814/blockline/'); time.sleep(1.5)
    for buy in (None,['coffee','fridge','bins','lighting','v_chargers']):
        print('buy' if buy else 'none',[p.evaluate(JS,[200+i,buy]) for i in range(3)])
    # UI: open practice, look at the panel
    p.click('#mP'); p.click('#go'); time.sleep(1); p.evaluate("__bl.S.cash=200000;__bl.refresh()")
    p.click('[data-loco="mule"]'); p.click('[data-a="train"][data-k="0"]'); time.sleep(.3)
    p.click('[data-a="up"][data-x="coffee"]'); p.click('[data-a="w"][data-k="0"][data-x="wf"]'); time.sleep(.3)
    print('ui:',p.evaluate("({trains:__bl.S.lines[0].trains.map(t=>t.type+':'+t.ws+'/'+t.wf),up:__bl.S.up,cash:__bl.S.cash|0})"))
    p.screenshot(path='/home/claude/work/shots/bl_items_panel.jpg',type='jpeg',quality=75,full_page=True)
    p.evaluate("document.getElementById('side').scrollTop=2000"); time.sleep(.3); p.screenshot(path='/home/claude/work/shots/bl_items_panel2.jpg',type='jpeg',quality=75)
    b.close()
print('errors',errs)
