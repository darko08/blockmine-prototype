# Builds shaft/index.html (no guards, cash above, gold and a freight hoist that takes 35% on floor 10) from vault/index.html.
# Every replacement is asserted, so a change in the guard version that breaks one is noticed here.
import re,sys,json,os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s=open(ROOT+'/vault/index.html',encoding='utf-8').read()
BASE=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/base.json'))
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
# ---- head, assets, save keys
rep('A stealth heist under the city. Crack vaults','A heist under the city with no guards, only the bell. Crack vaults')
rep('blockmine-prototype/vault/">','blockmine-prototype/shaft/">')
rep("You sneak down a ladder into vaults under a city, drill vault doors, grab gold and climb out before an unpredictable bell seals the doors, while guards with flashlights patrol.","You climb down a ladder into vaults under a city, drill vault doors, grab cash and gold and climb out before an unpredictable bell seals the doors. No guards.")
rep("im.src='art/'","im.src='../vault/art/'")
rep("fetch('snd/'","fetch('../vault/snd/'");rep("fetch('snd/radio'","fetch('../vault/snd/radio'")
rep('vaulthours.v1','vaulthours.shaft.v1',3); rep('vaulthours.run','vaulthours.shaft.run',3)
rep("const BUILD='Build 13 Dec 2026 c'","const BUILD='Shaft build 13 Dec 2026 e · no guards'")
# ---- page text
rep("For a few minutes it belongs to no one. Then the bell rings, and the doors seal on whoever is still down there.","The night guards were let go in the same cuts as the clerks, so nobody walks the floors now. The building guards itself: when the bell rings, the doors seal on whoever is still down there.")
rep('#doorBtn[hidden]{display:none}','#doorBtn[hidden]{display:none}#lampBtn,#doorBtn{display:none!important}')
rep('<button data-k="close">CLOSE</button><button data-k="drop">DROP</button><button data-k="sneak" style="font-size:13px">SNEAK</button><button data-k="lampT" style="font-size:14px">LAMP</button>','<button data-k="drop">DROP</button>')
rep('Each extra charge costs 250 and comes back','Each extra charge costs 300 and comes back')
a=s.index('<h3>THE RUN</h3>'); b=s.index('<div class="note" style="margin-bottom:16px">')
s=s[:a]+'''<h3>THE RUN</h3>
 <ul>
  <li>Climb down from the street, drill a vault, fill your bag and get back out. A run costs 300 points for each drill charge you take. Charges you don't use are paid back when you get out, except the first.</li>
  <li>Each vault door takes one drill charge. Floors 1 to 9 hold cash, 4 bundles a door. Deeper floors hold more, but the way back is longer.</li>
  <li>Floor 10 holds gold: 4 bars a door, worth far more than any cash, and 7.5 kg each. Four bars fill the bag and you climb at about half speed. Walk away from the door to stop taking bars.</li>
  <li>The number over a door is what that vault holds right now. You can read it standing at the door. A <b>~</b> in front means the vault is still filling.</li>
 </ul>
 <h3>THE BELL</h3>
 <ul>
  <li>There are no guards. The Clearing let them go, and the building guards itself with the bell.</li>
  <li>The bell is the next real Bitcoin block: about 10 minutes on average, and nobody can predict it. When it rings you have 3 seconds. Anyone on the street ladder gets out. Anyone deeper is sealed in and loses the bag and the run cost.</li>
  <li>After every bell the vaults drop to 40% and fill up over the next 2 minutes. The board and the top right of the screen show how full they are.</li>
  <li>There is no pause. If you close or reload the page during a run, the run cost is lost.</li>
 </ul>
 <h3>GETTING AROUND</h3>
 <ul>
  <li>There are 10 floors and one way in and out. The ladder down is at the far end of each floor, behind a locked gate: hold <kbd>E</kbd> to pick it.</li>
  <li>A heavy bag slows you down, on the ladders too. Hold <kbd>Q</kbd> for a second to drop it.</li>
 </ul>
 <h3>CONTROLS</h3>
 <ul>
  <li class="kb"><kbd>A</kbd> <kbd>D</kbd> move · <kbd>W</kbd> <kbd>S</kbd> ladder · hold <kbd>E</kbd> to pick, drill and grab · hold <kbd>Q</kbd> to drop the bag · <kbd>M</kbd> sound</li>
  <li class="tc2">The arrow pad moves and climbs. Hold USE to pick, drill and grab, and hold DROP to drop the bag. Where the rules name a key, use the button with that job: E is USE, Q is DROP.</li>
 </ul>
 '''+s[b:]
# ---- rules of the game
rep('CAP=30, EXTRA=250;','CAP=30, EXTRA=300;')
rep('AX=[300,655,790,1195,1330,1735,1870,2275,2410,2800,2900];','AX=[];')
rep('const BASE=[265,295,345,390,445,525,625,725,875,960],','const BASE=%s,'%json.dumps(BASE).replace(' ',''))
rep("{n:'QUIET NIGHT',m:.82,d:.62,g:0,f:[62,78]},{n:'BUSY AFTERNOON',m:.95,d:.76,g:1,f:[80,93]}","{n:'QUIET NIGHT',m:1,d:1,g:0,f:[62,78]},{n:'BUSY AFTERNOON',m:1,d:1,g:1,f:[80,93]}")
rep('(.8+RS()*.45)','(.94+RS()*.12)')
rep('return a.g===0?Math.max(1,g-1):a.g===1?g:g+1});','return 0});')
rep("ph:0,lamp:false,crouch:false","ph:0,lamp:true,crouch:false")
rep("function toggleLamp(){if(mode!=='run'||!P)return;","function toggleLamp(){return;")
rep(",KeyQ:'drop',ShiftLeft:'sneak',ShiftRight:'sneak'}",",KeyQ:'drop'}")
rep("(TOUCH?'▼ to climb down · your headlamp is off (L)':'W / S to climb down · headlamp is off, L turns it on')","(TOUCH?'▼ to climb down':'W / S to climb down')")
rep("say(TOUCH?'Find a vault door · L toggles your lamp':'Find a vault door · L toggles your lamp',.2)","say('Find a vault door',.2)")
rep("const wg=+(1.4+P.lvl*.6).toFixed(1);","const gold=P.lvl===LV-1,wg=gold?7.5:+(.5+P.lvl*.25).toFixed(2);")
rep("P.prog=[P.grab,'BAR '+(5-v.left)+'/4']","P.prog=[P.grab,(gold?'BAR ':'BUNDLE ')+(5-v.left)+'/4']")
rep("say(`Vault empty · ${TOUCH?'CLOSE':'C'} to shut the door`,2)","say('Vault empty',2)")
rep("say(`Bag is full · climb out, or Q to drop it · ${TOUCH?'hold CLOSE':'C'} shuts the door`,.2)","say('Bag is full · climb out, or Q to drop it',.2)")
rep("say(`Press E to take all ${v.left} bars · ${fillNow()<1?'~':''}${(Math.round(vv(v)/4)*v.left).toLocaleString()} total · ${TOUCH?'hold CLOSE':'press C'} to shut the door`,.2)","say(gold?`Press E to take gold · ${v.left} bars, ${fillNow()<1?'~':''}${Math.round(vv(v)/4).toLocaleString()} and 7.5 kg each · walk away to stop`:`Press E to take all ${v.left} bundles · ${fillNow()<1?'~':''}${(Math.round(vv(v)/4)*v.left).toLocaleString()} total`,.2)")
rep("say(`Empty · ${TOUCH?'hold CLOSE':'press C'} to shut the door so guards don’t notice`,.2)","say('Empty',.2)")
rep("say('Open! Press E to take the gold',2.5)","say(P.lvl===LV-1?'Open! Press E to take the gold':'Open! Press E to take the cash',2.5)")
# cash floors: the painted gold inside the vault is tinted to banknote green
# floors 1-9: the painted gold room is used only on floor 10; cash vaults are drawn in code (steel room, banknote bundles)
rep("if(ART.inside){c.drawImage(ART.inside","if(ART.inside&&v.lvl===LV-1){c.drawImage(ART.inside")
rep("let ig=c.createLinearGradient(0,cy-90,0,cy+88);ig.addColorStop(0,'#3a2a10');ig.addColorStop(1,'#1a1208');","const cash=v.lvl<LV-1;let ig=c.createLinearGradient(0,cy-90,0,cy+88);ig.addColorStop(0,cash?'#2a302c':'#3a2a10');ig.addColorStop(1,cash?'#121614':'#1a1208');")
rep("for(let s=0;s<3;s++){const sy=cy-50+s*42;c.fillStyle='#4a3a20';c.fillRect(x-80,sy,160,4);",
    "for(let s=0;s<3;s++){const sy=cy-50+s*42;c.fillStyle=cash?'#4a504c':'#4a3a20';c.fillRect(x-80,sy,160,4);if(cash){const n=Math.max(0,Math.min(6,Math.round(v.left*1.5-s)));for(let b=0;b<n;b++){const bx=x-74+b*25;for(let h=0;h<3;h++){const by=sy-9-h*9;c.fillStyle=h%2?'#a9c79a':'#bcd6a8';c.fillRect(bx,by,22,8);c.fillStyle='rgba(40,70,40,.55)';c.fillRect(bx,by+7,22,1);c.fillStyle='#e9dfc4';c.fillRect(bx+9,by,4,8)}}continue}")

# ---- the Bay 48 fund: 2% of every fee paid goes into a fund; the sealed bay on floor 10 is unlocked in 1 block out of 20;
# whoever carries its strongbox out takes the fund. Door values are 2 points lower to pay for it (base.json).
rep("salt:typeof s.salt==='string'&&/^[0-9a-f]{16}$/.test(s.salt)?s.salt:null};","salt:typeof s.salt==='string'&&/^[0-9a-f]{16}$/.test(s.salt)?s.salt:null,fund:Number.isFinite(s.fund)?clamp(s.fund,0,1e9):0};")
rep("save.pts=s.pts;save.ledger=s.ledger;save.runs=s.runs;save.lootL=s.lootL;","save.pts=s.pts;save.ledger=s.ledger;save.runs=s.runs;save.fund=s.fund||0;save.lootL=s.lootL;")
rep("guards=[];const per=","shift.prize=RS()<.05&&!save.looted.m[99];guards=[];const per=")
rep("if(v.nine){say('BAY 48 · sealed. Something is knocking.',.2);","if(v.nine&&shift.prize&&!P.prize){const fd=Math.round(save.fund||0).toLocaleString();if(P.kg+2>CAP){P.grab=0;say('BAY 48 is unlocked · the strongbox weighs 2 kg and your bag is full · Q drops the bag',.2)}else if(A){act=true;P.grab+=dt/5;P.prog=[P.grab,'BAY 48'];say('Dragging the strongbox out…',.2);if(P.grab>=1){P.grab=0;P.prize=true;P.kg+=2;sfx.clink();shake=3;float(v.x,f-200,'THE BAY 48 FUND','#e3a845');say(`You have the Bay 48 strongbox · ${fd} if you get it out`,4)}}else{P.grab=0;say(`BAY 48 is unlocked this block · hold E to take the strongbox · the fund holds ${fd}`,.2)}}\n   else if(v.nine){say(P.prize?'BAY 48 · empty. You have what was in it.':'BAY 48 · sealed. Something is knocking.',.2);")
rep("function dropBag(){if(mode!=='run'||!P||P.val<=0)return;","function dropBag(){if(mode!=='run'||!P||(P.val<=0&&!P.prize))return;P.prize=false;")
rep("if(keys.drop&&P.val>0&&P.st!=='lift')","if(keys.drop&&(P.val>0||P.prize)&&P.st!=='lift')")
rep("if(kind==='out'){haul=P.val;if(haul<=0)kind='empty'}","let prize=0;if(kind==='out'&&P.prize){const s=readSave();prize=Math.max(0,Math.round(s?s.fund:(save.fund||0)));save.fund=0;save.looted.m[99]=1}if(kind==='out'){haul=P.val+prize;if(haul<=0)kind='empty'}")
rep("if(kind==='void')refund=runCost;","if(kind==='void')refund=runCost;else save.fund=(save.fund||0)+(runCost-refund)*.02;")
rep("const fl=FLAVOR[kind];","if(prize)$('rS').textContent+=` · that includes the Bay 48 fund, ${prize.toLocaleString()}`;const fl=FLAVOR[kind];")
rep("${keys.sneak?' · <b>SNEAKING</b>':''}","${P.prize?' · <b>BAY 48 STRONGBOX</b>':''}")
rep("const t=v.nine?'SEALED':","const t=v.nine?(shift&&shift.prize&&!(P&&P.prize)?'UNLOCKED':'SEALED'):")
rep('<div class="row">Your points <b id="bPts">2000</b></div>','<div class="row">Your points <b id="bPts">2000</b></div>\n  <div class="row" style="display:block">Bay 48 fund <b id="bFund" class="gold" style="float:right">0</b><small style="display:block;color:var(--dim);font-size:15px">2% of every run fee. Bay 48 on floor 10 is unlocked about 1 block in 20, and you only find out down there.</small></div>')
rep("$('bPts').textContent=save.pts.toLocaleString();","$('bPts').textContent=save.pts.toLocaleString();$('bFund').textContent=Math.round(save.fund||0).toLocaleString();")
rep("  <li>The number over a door is what that vault holds right now. You can read it standing at the door.","  <li>2% of every run fee goes into the Bay 48 fund, shown on the board. Bay 48 is the sealed door in the middle of floor 10. About 1 block in 20 it is unlocked, and nothing tells you until you stand in front of it. Carry its strongbox (2 kg) to the street and the whole fund is yours.</li>\n  <li>The number over a door is what that vault holds right now. You can read it standing at the door.")
rep("window.__vh={get P(){return P},","window.__vh={get P(){return P},get shift(){return shift},get save(){return save},")
# ---- freight hoist on floor 10: the operator takes 35% of everything carried up, the Bay 48 strongbox included (13 Dec 2026)
rep("if(P.y<=GROUND+1){P.y=GROUND;P.st='out';endRun('out')}return}","if(P.y<=GROUND+1){P.y=GROUND;P.st='out';P.hoisted=true;endRun('out')}return}")
rep("if(kind==='out'){haul=P.val+prize;if(haul<=0)kind='empty'}","let cut=0;if(kind==='out'){haul=P.val+prize;if(P.hoisted&&haul>0){cut=Math.round(haul*.35);haul-=cut}if(haul<=0)kind='empty'}")
rep("if(prize)$('rS').textContent+=` · that includes the Bay 48 fund, ${prize.toLocaleString()}`;","if(prize)$('rS').textContent+=` · that includes the Bay 48 fund, ${prize.toLocaleString()}`;if(cut)$('rS').textContent+=` · the hoist operator took 35%, ${cut.toLocaleString()}`;")
rep("say(`Freight hoist · hold E to start · ${RIDE} s to the street`,.2)","say(`Freight hoist · hold E to start · ${RIDE} s to the street · the operator takes 35% of your bag`,.2)")
rep("say('Starting the hoist… the motor is loud',.2)","say('Starting the hoist…',.2)")
rep("  <li>A heavy bag slows you down, on the ladders too.","  <li>Floor 10 has a freight hoist at the far end from the ladder. Hold <kbd>E</kbd> for 4 seconds to start it; it rides to the street in 50 seconds and stops nowhere else. The operator takes 35% of everything you carry up, the Bay 48 strongbox included. If the bell rings during the ride, the hoist stops and you are sealed in.</li>\n  <li>A heavy bag slows you down, on the ladders too.")
rep("<li>There are 10 floors and one way in and out.","<li>There are 10 floors. The way in and out is the ladders.")
# ---- tester fixes (13 Dec 2026 e)
# the fire doors close over the full 3 seconds, so the seal window the rules promise is real (it was about 1.8 s)
rep("doorClose=clamp((3-sealing)/2.4,0,1);hatch=clamp((3-sealing)/3,0,1);","doorClose=clamp((3-sealing)/2.85,0,1);hatch=clamp((3-sealing)/3,0,1);if(mode==='run'&&P&&P.st!=='out')say(P.st==='lift'?'THE BELL · the hoist has stopped':P.st==='climb'&&P.seg===0?'THE BELL · keep climbing, you are on the street ladder':'THE BELL · get onto the street ladder within '+sealing.toFixed(1)+' s or be sealed in',.2);")
rep("if(doorClose>.75&&P.lvl!==0)","if(sealing>0&&sealing<.3&&P.lvl!==0)")
rep("if(doorClose>.75&&((P.x>=fd&&nx<fd)||(P.x<=fd&&nx>fd)))","if(sealing>0&&sealing<.3&&((P.x>=fd&&nx<fd)||(P.x<=fd&&nx>fd)))")
# closing a vault door only mattered for hiding from guards: C does nothing now
rep("if(e.code==='KeyC')keys.close=true;","")
# wording
rep("'One door on the first floor rarely covers the run. Deeper doors hold more, and extra drill charges open more of them.'","'This run cost more than it brought up. Deeper doors hold more, and extra drill charges open more of them.'")
rep("4 bars a door, worth far more than any cash,","4 bars a door, the richest doors in the Clearing,")
# Bay 48: the board always shows SEALED (it must not give the unlock away); in a run, at the door, an unlocked bay reads UNLOCKED in gold
rep("const t=v.nine?(shift&&shift.prize&&!(P&&P.prize)?'UNLOCKED':'SEALED'):","const t=v.nine?(mode==='run'&&shift&&shift.prize&&!(P&&P.prize)?'UNLOCKED':'SEALED'):")
rep("c.strokeStyle=v.nine?'rgba(200,60,60,.6)':'rgba(61,220,132,.55)';c.lineWidth=1;c.strokeRect(x-w/2+.5,y-16.5,w-1,22);\n c.fillStyle=v.nine?'#ff6a6a':'#5cf29a';","const un=t==='UNLOCKED';c.strokeStyle=un?'rgba(227,168,69,.8)':v.nine?'rgba(200,60,60,.6)':'rgba(61,220,132,.55)';c.lineWidth=1;c.strokeRect(x-w/2+.5,y-16.5,w-1,22);\n c.fillStyle=un?'#ffd36b':v.nine?'#ff6a6a':'#5cf29a';")
open(ROOT+'/shaft/index.html','w',encoding='utf-8').write(s)
print('ok',len(s))
