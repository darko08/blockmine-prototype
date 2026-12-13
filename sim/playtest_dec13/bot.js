// Scripted player v3. Inputs: KeyboardEvents only. It observes what the screen shows: own state, guards on its own floor
// within VIEW px (their state/direction with a REACT-second delay), the door it stands at, the HUD.
(()=>{
 const WW=3200,GROUND=156,AX=[300,655,790,1195,1330,1735,1870,2275,2410,2800,2900],VX=[520,1060,1600,2140,2680],BASE=[265,295,345,390,445,525,625,725,875,960];
 const HS0=[140,...AX,3060];const PER=(i,a)=>{const g=1+Math.floor((i+1)/4);return a===0?Math.max(1,g-1):a===1?g:g+1};
 const floorY=i=>400+270*i,segX=k=>k%2===0?104:3096,inAlc=x=>AX.some(a=>Math.abs(a-x)<30);
 const VIEW=620,REACT=0.25,SIGHT=222;
 const BOTH=new Set(['pause','look','search','investigate','suspect']);
 const held=new Set();
 const kd=c=>window.dispatchEvent(new KeyboardEvent('keydown',{code:c,bubbles:true})),ku=c=>window.dispatchEvent(new KeyboardEvent('keyup',{code:c,bubbles:true}));
 function setKeys(w){for(const c of [...held])if(!w.has(c)){held.delete(c);ku(c)}for(const c of w)if(!held.has(c)){held.add(c);kd(c)}}
 const tap=c=>{kd(c);ku(c)};
 const r2=v=>Math.round(v*100)/100;
 const B=window.__bot={on:false,log:null,cfg:null};
 B.start=cfg=>{B.cfg=Object.assign({floor:1,charges:1,thr:1},cfg);B.log={reach:{},up:{},bars:[],sus:0,chase:0,drops:0,used:0,ev:[]};B.t0=null;B.phase='down';B.mem=new Map();B.lastLvl=-9;B.hideT=null;B.work=null;B.on=true;B.lastSeen=-9;B.diveOK=false;B.lure=null;B.lureRun=null;B.phaseT=0;B.trace=[];B.prevSt=new Map();B.actMin=0;B.seenG=new Set();B.hs=null;setKeys(new Set())};
 B.tick=function(now){
  if(!B.on)return;const vh=window.__vh,tt=window.__t;const L=B.log,cfg=B.cfg;
  if(vh.mode!=='run'){if(B.t0!==null){L.tEnd=r2(now-B.t0);L.kind=document.getElementById('rT').textContent;L.endLvl=B.lastLvl+1;L.endPhase=B.phase;if(cfg.trace)L.trace=(L.kind==='CAUGHT'&&cfg.trace!=='full')?B.trace.slice(-80):B.trace}setKeys(new Set());B.on=false;return}
  const P=vh.P;if(B.t0===null)B.t0=now;const t=now-B.t0;const want=new Set();
  if(P.down&&L.tDown===undefined)L.tDown=r2(t);
  if(t-B.phaseT>(cfg.stuck||700)&&!L.stuck){L.stuck={t:r2(t),lvl:P.lvl,x:r2(P.x),phase:B.phase};vh.forceBell()}
  const lamp=on=>{if(!!P.lamp!==on)tap('KeyL')};
  const setPhase=p=>{B.phase=p;B.phaseT=t;B.hideT=null};
  if(P.st==='lift'){if(L.tLift===undefined)L.tLift=r2(t);setKeys(want);return}
  if(P.st==='climb'){
   lamp(false);const sg=P.seg,top=sg===0?GROUND:floorY(sg-1),bot=floorY(sg),side=segX(sg)<1600?'KeyD':'KeyA';
   if(B.phase==='down'){if(P.y<bot-1)want.add('KeyS');else want.add(side)}
   else{if(sg===0){if(L.tLad0===undefined)L.tLad0=r2(t);want.add('KeyW')}else if(P.y>top+1)want.add('KeyW');else want.add(side)}
   setKeys(want);return}
  const lvl=P.lvl,x=P.x;const L10=lvl===9,HS=L10?HS0.slice(1):HS0;
  if(lvl!==B.lastLvl){B.seenG=new Set();B.lure=null;B.lureRun=null;B.mem=new Map();B.lastLvl=lvl;B.hideT=null;B.phaseT=t;
   if(B.phase==='down'&&L.reach[lvl+1]===undefined)L.reach[lvl+1]=r2(t);
   if(B.phase==='up'&&L.up[lvl+1]===undefined)L.up[lvl+1]=r2(t);
   if(B.phase==='down'&&lvl===cfg.floor-1&&cfg.fast){setPhase('fwork');B.work={st:'approach',taken:0,lastLeft:4,zt:null,di:cfg.doorIdx||0,cur:null,got:0,arr:false}}
   else if(B.phase==='down'&&lvl===cfg.floor-1){setPhase('work');B.work={door:null,st:'stage',taken:0,queue:null,read:{},rd:null}}}
  // ---- perception ----
  const gs=[];
  for(const g of vh.guards){if(g.lvl!==lvl)continue;
   const ps=B.prevSt.get(g);if(ps!==g.st){if(g.st==='suspect')L.sus++;if(g.st==='chase'){L.chase++;L.ev.push([r2(t),'chase',lvl+1,B.phase,Math.round(x),Math.round(g.x)])}B.prevSt.set(g,g.st)}
   let m=B.mem.get(g);if(!m){m={h:[{t:now-REACT,st:g.st,dir:g.dir}]};B.mem.set(g,m)}
   const h=m.h,la=h[h.length-1];if(la.st!==g.st||la.dir!==g.dir)h.push({t:now,st:g.st,dir:g.dir,k:la.st!==g.st});
   while(h.length>1&&h[1].t<=now-REACT)h.shift();if(h[0].st==='patrol')m.pd=h[0].dir;
   if(Math.abs(g.x-x)<VIEW)B.seenG.add(g);if(Math.abs(g.x-x)<VIEW)gs.push({x:g.x,st:h[0].st,dir:h[0].dir,since:h[0].t+REACT,known:!!h[0].k,pd:m.pd||0,alert:!!g.alert,g})}
  if(cfg.trace&&Math.round(t*60)%6===0){B.trace.push([r2(t),B.phase,lvl+1,Math.round(x),P.crouch?1:0,P.lamp?1:0,r2(P.kg),[...held].join('+')+' '+(B.dbg||''),vh.guards.filter(g=>g.lvl===lvl).map(g=>[Math.round(g.x),g.st,g.dir,r2(g.sus)])]);if(B.trace.length>20000)B.trace.shift()}
  const kk=1-.45*Math.min(1,P.kg/30),sp=165*kk,snk=70*kk,NR=(P.kg>12?180:120)+12;
  const gap=g=>Math.abs(g.x-x);
  const mv=tx=>{want.add(tx>x?'KeyD':'KeyA');if(gs.some(g=>g.st!=='chase'&&g.st!=='suspect'&&gap(g)<NR))want.add('ShiftLeft')};
  while(B.actMin<2&&PER(lvl,B.actMin)<B.seenG.size)B.actMin++;const inZone=(x<158&&!L10)||x>3042,hidden=P.crouch&&inAlc(x)&&!P.lamp;
  function travel(x0,x1){const dist=Math.abs(x1-x0),lo=Math.min(x0,x1),hi=Math.max(x0,x1);let sn=0;
   for(const g of gs){if(g.st==='chase'||g.st==='suspect')continue;const a=Math.max(lo,g.x-NR),b=Math.min(hi,g.x+NR);if(b>a)sn=Math.max(sn,b-a)}
   return (dist-sn)/sp+sn/snk}
  const hideAt=h=>{if(h<200||h>3000){if(h<200?x<154:x>3046)return true;mv(h);return false}
   if(Math.abs(x-h)<24){if(!P.crouch)want.add('KeyS');return P.crouch}mv(h);return false};
  function flee(chase){
   let C=chase[0];for(const g of chase)if(gap(g)<gap(C))C=g;const away=Math.sign(x-C.x)||1,cg=gap(C);
   if(chase.some(g=>gap(g)<212&&g.dir===Math.sign(x-g.x)))B.lastSeen=now;
   if(inZone)return;
   if(hidden&&B.diveOK)return;
   if(inAlc(x)&&now-B.lastSeen>0.8&&cg>215){want.add('KeyS');B.diveOK=true;return}
   B.diveOK=false;
   const zx=away>0?3060:140;let blk=null;for(const g of gs){if(g.st==='chase'||(g.x-x)*away<=0)continue;if(!blk||gap(g)<gap(blk))blk=g}
   if(blk){// someone between me and the stairs: an alcove before him, if any
    let h=null;for(const a of AX){if((a-x)*away>-24&&(blk.x-a)*away>30&&(h===null||Math.abs(a-x)<Math.abs(h-x)))h=a}
    if(h!==null){if(Math.abs(x-h)<24){if(now-B.lastSeen>0.8&&cg>215){want.add('KeyS');B.diveOK=true;return}
       if(gap(blk)<230||cg<40){want.add('KeyS');return}return}
     want.add(h>x?'KeyD':'KeyA');return}}
   if(L10&&away<0&&x<=110){want.add('KeyE');return}
   if(P.val>0&&cg<45&&sp<112&&Math.abs(zx-x)>40&&(cfg.drop!==false)&&!L10){tap('KeyQ');L.drops++;L.ev.push([r2(t),'drop',lvl+1])}
   want.add(away>0?'KeyD':'KeyA')}
  // ---- navigation to goal x. Returns true when there. ----
  function nav(goal,bound){
   const d=Math.sign(goal-x)||1;lamp(false);
   const chase=gs.filter(g=>g.st==='chase');if(chase.length){B.hideT=null;flee(chase);return false}
   B.diveOK=false;
   const isEnd=goal<200||goal>3000,arrived=isEnd?(goal<200?x<152:x>3048):Math.abs(goal-x)<6;
   const rel=g=>(g.x-x)*d,facing=g=>g.dir===Math.sign(x-g.x);
   const thr=g=>g.st!=='talk'&&(BOTH.has(g.st)||facing(g)||gap(g)<17);
   const ahead=gs.filter(g=>rel(g)>0).sort((a,b)=>gap(a)-gap(b)),behind=gs.filter(g=>rel(g)<=0).sort((a,b)=>gap(a)-gap(b));
   const TB=behind.find(thr),N=ahead[0];
   const stay=()=>{if(inAlc(x)&&!P.crouch)want.add('KeyS')};
   const backSpot=()=>{let b=null;for(const h of HS){if((h-x)*d<=-20&&(b===null||(h-b)*d>0))b=h}return b===null?(d>0?(L10?300:140):3060):b};
   if(arrived&&isEnd)return true;
   if((hidden||inZone)&&gs.some(g=>g.st!=='talk'&&(gap(g)<NR||((BOTH.has(g.st)||facing(g))&&gap(g)<SIGHT+12)))){B.dbg='sit';return false}
   if(!N){B.hideT=null;
    if((hidden||inZone)&&((TB&&gap(TB)<240)||behind.some(g=>gap(g)<NR))){return false}
    if(arrived)return true;mv(goal);return false}
   if(N.st==='talk'){
    let far=N;for(const g of ahead)if(g.st==='talk'&&Math.abs(g.x-N.x)<70&&rel(g)>rel(far))far=g;
    const remain=4-(now-N.since)-REACT-.3;let hp=null;for(const h of (d>0?HS:[...HS].reverse())){if((h-far.x)*d>=30){hp=h;break}}
    const blocked=hp===null||ahead.some(g=>g.st!=='talk'&&rel(g)<(hp-x)*d+235)||(TB&&gap(TB)<235);
    if(!blocked&&(bound===undefined||(hp-bound)*d<=40)&&travel(x,hp)<=remain){B.hideT=null;hideAt(hp);return false}
    let best=null;for(const h of HS){if((h-x)*d<-24||(N.x-h)*d<26)continue;if(best===null||(h-best)*d>0)best=h}
    if(best===null){if(hidden||inZone)return false;best=backSpot()}
    hideAt(best);return false}
   const fm=facing(N),both=BOTH.has(N.st);
   if(!fm&&!both){// he walks away from me: follow just outside earshot
    B.hideT=null;
    if(TB){// a guard coming up behind while I trail another: move only from cover to cover
     const c=HS.filter(h=>(h-x)*d>-24&&(Math.abs(h-x)<24||((N.x-h)*d>=NR+10&&gap(TB)+(h-x)*d-65*travel(x,h)>=SIGHT)));
     if(c.length){B.dbg='hop';hideAt(d>0?Math.max(...c):Math.min(...c));return false}
     if(inAlc(x)){stay();return false}
     const cb=HS.filter(h=>(h-x)*d<=-20&&(h-TB.x)*d>=26&&gap(TB)-Math.abs(h-x)-65*travel(x,h)>=SIGHT);
     if(cb.length){B.dbg='hopback';hideAt(d>0?Math.max(...cb):Math.min(...cb));return false}}
    if((hidden||inZone)&&((TB&&gap(TB)<240)||behind.some(g=>gap(g)<NR)))return false;
    const lim=N.x-d*(NR+10),tgt=(goal-lim)*d<0?goal:lim;
    if((tgt-x)*d>2){mv(tgt);return false}
    if(tgt===goal&&arrived)return true;
    return false}
   // he faces me, or may turn any moment: get out of sight
   if(N.st==='look'&&!fm&&gap(N)>=SIGHT+6){B.hideT=null;stay();B.dbg='lookhold';return false}
   const awayStill=!fm&&(N.st==='pause'||N.st==='look');
   const budget=awayStill?((N.st==='pause'?(N.alert?.85:1.4):.8)-(now-N.since)-REACT-.12):-1;
   const vT=g=>(g.st==='look'||g.st==='suspect'||g.st==='search')?20:(g.st==='investigate'?88:62)*(g.alert?1.3:1);
   const marg=(g,h,T)=>{const s=Math.sign(g.x-x)||1;if((g.x-h)*s<26)return -1e9;return (g.x-h)*s-vT(g)*T};
   let best=null,bs=-1e9,fb=null,fs=-1e9;
   for(const h of HS){if(bound!==undefined&&(h-bound)*d>40)continue;
    const here=(h>200&&h<3000&&Math.abs(h-x)<24)||(h<200&&x<154)||(h>3000&&x>3046);
    let sc;if(here)sc=1e9;else{const T=travel(x,h);sc=(awayStill&&(h-x)*d>0&&T<=budget&&(N.x-h)*d>=26)?1e9:marg(N,h,T);if(TB)sc=Math.min(sc,marg(TB,h,T))}
    if(sc>=SIGHT+(B.hideT===h?-12:6)){if(best===null||(h-best)*d>0)best=h}
    if(sc>fs){fs=sc;fb=h}}
   if(best===null){const walking=N.st==='patrol'||N.st==='return'||N.st==='investigate';
    if(!walking&&gap(N)>=SIGHT+6&&N.st!=='pause'){stay();B.dbg='hold';return false}
    best=fb}
   B.hideT=best;B.dbg='hide'+best;hideAt(best);return false}

  // ---- fast, risk-taking navigation (cfg.fast). Same eyes: guards on this floor within VIEW, seen REACT late. ----
  // Rules a practised player learns: never touch a guard unless hidden in an alcove; a guard cannot outrun an empty-handed runner;
  // the ends of a floor are out of reach; a dive into an alcove works if the chaser is about 100 px or more behind.
  function navF(goal){
   const d=Math.sign(goal-x)||1;lamp(false);const S=cfg.S||196,LEAD=cfg.lead||100;
   if(goal<200?x<152:goal>3000?x>3048:Math.abs(goal-x)<6)return true;
   const rel=g=>(g.x-x)*d,still=g=>g.st==='pause'||g.st==='look'||g.st==='search'||g.st==='suspect';
   const vOf=g=>g.st==='chase'?105:g.st==='investigate'?84:60*(g.alert?1.3:1);
   const here=h=>(h>200&&h<3000)?Math.abs(h-x)<24:(h<200?x<152:x>3048);
   const safeNow=hidden||inZone;
   if(hidden&&gs.some(g=>g.st!=='talk'&&gap(g)<24)){B.dbg='under';return false}
   const nF=cfg.knowAct?vh.guards.filter(g=>g.lvl===lvl).length:PER(lvl,B.actMin);   // the board no longer shows the activity level: he assumes the fewest guards consistent with what he has seen so far
   let loud=false;
   const go=tx=>{want.add(tx>x?'KeyD':'KeyA');if(!loud&&gs.some(g=>g.st!=='chase'&&g.st!=='suspect'&&gap(g)<NR))want.add('ShiftLeft')};
   const goSpot=h=>{if(h>200&&h<3000&&Math.abs(x-h)<24){if(!P.crouch)want.add('KeyS');return}go(h)};
   // a guard close behind who is looking around, not walking off: alone on his floor he cannot catch a runner, so run; otherwise stay put
   {const lk=gs.find(g=>rel(g)<=0&&gap(g)<S&&(g.st==='search'||g.st==='suspect'||g.st==='investigate'||g.st==='look'||g.st==='pause'));
    if(lk){if(nF===1)loud=true;else if(safeNow){B.dbg='lurk';return false}}}
   // lure: the guard ahead walks away and is past the middle of his beat. Run up noisily to the alcove just behind him and hide:
   // he comes back to look, then heads for the middle of his beat, which is now behind me.
   if(cfg.lure!==false){let N=null;for(const g of gs)if(g.st!=='talk'&&rel(g)>0&&(!N||gap(g)<gap(N)))N=g;
    if(B.lureRun!==null&&B.lureRun!==undefined){const A=B.lureRun;B.dbg='lureR';if(Math.abs(x-A)<30){want.add('KeyS');if(P.crouch||hidden){B.lureRun=null;B.lure=null}}else if((A-x)*d>0&&(A-x)*d<90)want.add(d>0?'KeyD':'KeyA');else{B.lureRun=null;B.lure=null}
     if(B.lureRun!==null)return false}
    let on=false;
    if(N&&(nF===1||cfg.lureMulti)&&!gs.some(g=>g!==N&&g.st!=='talk'&&gap(g)<420)&&((N.st==='patrol'&&N.dir===d)||(B.lure!==null&&N.st==='look'&&N.known&&N.pd===d))){
     const span=2600/nF,c=300+(Math.min(nF-1,Math.max(0,Math.floor((N.x-300)/span)))+.5)*span;
     let A=B.lure;if(A===null)for(const h of (d>0?AX:[...AX].reverse()))if((h-x)*d>=60&&(h-c)*d>=40&&(h-goal)*d<=0){A=h;break}
     if(A!==null){const gh=(N.x-A)*d,mine=(A-x)*d;
      if(gh>=-150&&gh<=58&&mine>=29){on=true;B.lure=A;
       if(N.st==='look'&&!(mine<=70&&gh>=26)&&cfg.lookBack!==false){B.dbg='lureBack';if(gap(N)<226)want.add(d>0?'KeyA':'KeyD');return false}
       if((gh>=35||N.st==='look')&&mine<=70){B.lureRun=A;L.lures=(L.lures||0)+1;want.add(d>0?'KeyD':'KeyA');B.dbg='lureR';return false}
       const tgt=Math.min(mine-67,(N.x-x)*d-45);B.dbg='lureA';if(tgt>2){want.add(d>0?'KeyD':'KeyA');if(gap(N)<NR)want.add('ShiftLeft')}return false}}}
    if(!on)B.lure=null}
   const okSit=h=>{const T=travel(x,h),zone=h<200||h>3000,dd=Math.sign(h-x)||d;
    if(here(h)){if(safeNow)return true;if(!zone)return !gs.some(g=>g.st==='chase'&&gap(g)<LEAD)}
    for(const g of gs){const r=(g.x-x)*dd,gh=(g.x-h)*dd;
     if(r>0){
      if(gh<26)return false;
      if(g.st==='talk')continue;
      if(g.st==='chase'){if(gh-105*T<LEAD&&!zone)return false;continue}
      if(g.dir===-dd||still(g)){
       const el=now-g.since+REACT;
       if(g.known&&g.st==='pause'&&g.dir===dd&&T<=(g.alert?.85:1.4)-el-.1)continue;
       if(g.known&&g.st==='look'&&T<=.8-el-.05)continue;
       if(gh-(still(g)?0:vOf(g))*T<S)return false}
      else if(gh<30)return false}
     else if(g.st==='chase'&&!zone&&(h-g.x)*dd-105*T<LEAD)return false}
    return true};
   const fwd=(d>0?HS:[...HS].reverse()).filter(h=>(h-x)*d>=-24&&(h-goal)*d<=1);
   let best=null;for(const h of fwd)if(okSit(h))best=h;
   const back=(d>0?[...HS].reverse():HS).filter(h=>(h-x)*d<-24);
   if(best===null||here(best)){ // a guard ahead who stands still and is about to walk on, away from me: close up to just outside his sight
    let N=null;for(const g of gs)if(g.st!=='talk'&&rel(g)>0&&(!N||gap(g)<gap(N)))N=g;
    if(N&&gap(N)>=S+10&&((N.st==='pause'&&N.dir===-d)||(N.st==='look'&&N.pd===d))&&!gs.some(g=>g!==N&&g.st!=='talk'&&gap(g)<S+40)){const lim=N.x-d*(S+12);B.dbg='hold';if((lim-x)*d>2)go(lim);return false}}
   if(best===null){best=back.find(okSit);
    if(best===undefined){ // nowhere is safe: take the spot that keeps every dangerous guard farthest away on arrival
     const score=h=>{const dd=Math.sign(h-x)||d,T=travel(x,h);let sc=1e9;for(const g of gs){if(g.st==='talk')continue;const r=(g.x-x)*dd,gh=(g.x-h)*dd;
       if(r>0){if(gh<26)return -1e9;if(g.dir===-dd||still(g)||g.st==='chase')sc=Math.min(sc,gh-(still(g)?0:vOf(g))*T)}
       else if(g.st==='chase'||g.st==='suspect'||(g.st==='look'&&gap(g)<S))sc=Math.min(sc,(h-g.x)*dd-105*T)}return sc};
     let bs=-2e9;for(const h of [...fwd,...back]){const sc=score(h);if(sc>bs){bs=sc;best=h}}
     if(best===undefined)best=goal;B.dbg='worst'}}
   B.dbg=(B.dbg==='worst'?'W':'F')+best;
   if(best>200&&best<3000){goSpot(best);return false}
   if(here(best))return best===goal;
   go(best);return false}
  // ---- phases ----
  if(B.phase==='down'){
   const goal=segX(lvl+1),gz=goal<1600?140:3060,atEnd=goal<1600?x<152:x>3048;
   if(atEnd){const gt=tt.gates[lvl+1];if(!gt.open){lamp(true);want.add('KeyE')}else{lamp(false);want.add('KeyS')}}
   else if(cfg.fast)navF(gz);else nav(gz)
  }else if(B.phase==='up'){
   const goal=segX(lvl),gz=goal<1600?140:3060,atEnd=goal<1600?x<152:x>3048;
   if(atEnd){lamp(false);want.add('KeyW')}else if(cfg.fast)navF(gz);else nav(gz)
  }else if(B.phase==='hoist'){
   // freight hoist (build 12 Dec): the left end of floor 10 is no longer out of the guards' reach, and the motor is heard 520 px away.
   // Wait hidden in the alcove at 300 until no guard he can see could get to him before the hoist leaves; then walk to the wall and hold E.
   const hm=cfg.hm===undefined?(cfg.fast?0.7:3):cfg.hm,chase=gs.filter(g=>g.st==='chase');
   const tNeed=Math.max(0,x-106)/sp+4*(1-(x<160?(P.hoistP||0):0))+.3;
   const tTh=g=>(g.st==='talk'&&g.x>500)?(4-(now-g.since)+(g.x-304)/84+2.6):Math.max(0,g.x-304)/(g.st==='chase'?105:84)+(g.st==='chase'?1:2.6);
   const safe=gs.every(g=>tTh(g)>tNeed+hm);
   if(B.hs===null)B.hs=safe&&!chase.length?'go':'wait';
   if(B.hs==='wait'){
    if(chase.length&&!hidden){if(cfg.fast){if(Math.abs(x-300)<24)want.add('KeyS');else if(x>300)want.add('KeyA');else {B.hs='go'}}else flee(chase)}
    else if(hidden&&Math.abs(x-300)<30){lamp(false);if(safe&&!gs.some(g=>g.st==='chase'||g.st==='suspect')){if(B.hsT===undefined||B.hsT===null)B.hsT=now;if(now-B.hsT>(cfg.hDwell||0.3)){B.hs='go';B.hsT=null}}else B.hsT=null}
    else if(x<276){lamp(false);want.add('KeyD')}
    else{const ar=cfg.fast?navF(300):nav(300,300);if(ar||Math.abs(x-300)<24)want.add('KeyS')}}
   if(B.hs==='go'){lamp(false);
    const minTh=gs.length?Math.min(...gs.map(tTh)):1e9,ng=gs.length?Math.min(...gs.map(g=>g.x)):1e9;
    if(!safe&&minTh<tNeed&&x<300+40&&ng>300+84*(Math.abs(x-300)/sp)+235&&!chase.length){B.hs='wait';L.ev.push([r2(t),'hoistBack',Math.round(x),Math.round(ng)])}
    else if(!safe&&x>330&&!chase.length){B.hs='wait'}
    else if(x>106){want.add('KeyA')}
    else{if(L.tAtHoist===undefined)L.tAtHoist=r2(t);want.add('KeyE')}}
  }else if(B.phase==='fwork'){
   // smash and grab at the door(s) nearest the way out. Lamp on while no guard is near; break off when one comes.
   // Floors 1-9: the stair end is out of the guards' reach, so run there. Floor 10: the hoist end is not, so hide in the alcove at 300.
   const W=B.work,s=(L10||segX(lvl)<1600)?-1:1;
   const doors=vh.vaults.filter(q=>q.lvl===lvl&&!q.nine).sort((a,b)=>s<0?a.x-b.x:b.x-a.x);
   const v=doors[W.di],vx=v.x,wg=+(1.4+lvl*.6).toFixed(1),room=Math.floor((30.0001-P.kg)/wg);
   if(W.cur!==v){W.cur=v;W.lastLeft=v.left;W.got=0;W.wb=!!v.broken}
   if(v.left<W.lastLeft){for(let i=v.left;i<W.lastLeft;i++){L.bars.push({t:r2(t),b:r2(v.base),l:lvl+1});W.taken++;W.got++}W.lastLeft=v.left}
   if(v.broken&&!W.wb){W.wb=true;L.used++}
   const RX=L10?(W.di>0?AX.filter(h=>h<vx-30).pop():300):(s<0?140:3060),inRef=L10?(hidden&&Math.abs(x-RX)<30):inZone;
   const farSpot=s<0?AX.filter(h=>h>vx+30)[0]:AX.filter(h=>h<vx-30).pop();
   const exitG=gs.filter(g=>(g.x-x)*s>-24),farG=gs.filter(g=>(g.x-x)*s<=-24).sort((a,b)=>gap(a)-gap(b)),N=farG[0];
   const away=g=>g.dir===-s&&g.st==='patrol',facing=g=>g.dir===s||BOTH.has(g.st);
   const alarm=gs.some(g=>g.st==='chase'||g.st==='suspect');
   const tzR=Math.abs(x-RX)/sp;
   const need=L10?(200+84*(tzR+.3)+(cfg.lead10===undefined?30:cfg.lead10)):((cfg.lead0||34)+105*REACT+tzR*Math.max(0,105-sp));
   const dv=g=>Math.abs(g.x-vx);
   const okStart=!exitG.length&&farG.every(g=>g.st==='talk'||(away(g)?dv(g)>=(L10?(v.broken?(cfg.wA2||150):(cfg.wA||340)):40):dv(g)>=(L10?(cfg.wT||560):(cfg.goGap||330))));
   const leave=()=>{L.tLeave=r2(t);lamp(false);setPhase(L10?'hoist':'up');B.hs=null};
   const doneDoor=W.got>=4||room<=0||(v.broken&&v.left===0);
   if(doneDoor){
    if(W.di+1<(cfg.doors||1)+(cfg.doorIdx||0)&&tt.charges>0&&room>0&&W.di+1<doors.length){W.di++;W.st='approach';W.arr=true;setKeys(want);return}
    leave();setKeys(want);return}
   if(W.st==='approach'){
    if(L10&&!W.arr){if(x>farSpot+24){navF(farSpot)}else W.arr=true}
    if(!L10||W.arr){
     if(okStart&&!alarm){W.st='go'}
     else{lamp(false);const T0=(L10||exitG.length)?((L10&&x<vx-60)?RX:farSpot):RX;
      if(T0>200&&T0<3000){if(Math.abs(x-T0)<24){if(!P.crouch)want.add('KeyS')}else if(hidden&&gs.some(g=>gap(g)<230)){}else navF(T0)}
      else if(!inZone)want.add(T0<x?'KeyA':'KeyD')}}}
   if(W.st==='go'){
    if(alarm){lamp(false);W.st='flee';L.ev.push([r2(t),'fleeAlarm',W.taken])}
    else if(exitG.length){lamp(false);W.st='approach';L.ev.push([r2(t),'exitGuard',lvl+1])}
    else if(N&&N.st!=='talk'&&!away(N)&&gap(N)<Math.max(need,(L10&&facing(N))?(cfg.lampGap||510):0)){lamp(false);W.st='flee';L.ev.push([r2(t),'flee',W.taken])}
    else if(Math.abs(x-vx)>30){lamp(false);mv(vx)}
    else if(!v.broken&&!v.charged&&N&&N.st!=='chase'&&N.st!=='investigate'&&gap(N)<(cfg.drillGap||334)){lamp(false);B.dbg='waitdrill';
     if(N.st!=='talk'&&!away(N)&&gap(N)<210){W.st='flee';L.ev.push([r2(t),'fleeW',W.taken])}}
    else{lamp(true);want.add('KeyE')}}
   if(W.st==='flee'){lamp(false);
    if(!inRef){W.zt=null;
     if(L10){if(Math.abs(x-RX)<24)want.add('KeyS');else want.add(x>RX?'KeyA':'KeyD')}
     else want.add(s<0?'KeyA':'KeyD')}
    else{if(W.zt===null)W.zt=t;
     const clear=L10?(okStart&&!alarm&&!gs.some(g=>gap(g)<60)):(!gs.length||gs.every(g=>(g.x-vx)*(-s)>(cfg.backGap||260)&&away(g)));
     if(W.taken>=(cfg.minBars||4)||(W.taken>=1&&t-W.zt>(cfg.patience||40))){leave()}
     else if(clear)W.st='go'}}
  }else if(B.phase==='work'){
   const W=B.work,wg=+(1.4+lvl*.6).toFixed(1),maxBars=Math.min(cfg.maxBars||99,Math.floor(30.0001/wg)),upLeft=segX(lvl)<1600;
   const doors=vh.vaults.filter(v=>v.lvl===lvl&&!v.nine).sort((a,b)=>(upLeft||cfg.near==='hoist')?a.x-b.x:b.x-a.x);
   const chase=gs.filter(g=>g.st==='chase');
   // optional: read every door first (lamp on, standing at the closed door)
   if(cfg.read&&!W.readDone){
    const nx=doors.filter(v=>W.read[v.x]===undefined).slice(0,cfg.read===true?9:cfg.read)[0];
    if(Object.keys(W.read).length>=(cfg.read===true?doors.length:cfg.read)||!nx){W.readDone=true;L.tRead=r2(t);L.readVals=Object.assign({},W.read)}
    else{const vx=nx.x,fac=g=>g.st==='talk'||BOTH.has(g.st)||g.dir===Math.sign(x-g.x);
     if(nx.broken){W.read[vx]=nx.left?nx.base*nx.left/4:0}
     else if(W.rd&&W.rd.x===vx){lamp(true);if(now-W.rd.t>0.45){W.read[vx]=nx.base;lamp(false);W.rd=null}}
     else if(Math.abs(x-vx)<70&&!chase.length){if(!gs.some(g=>fac(g)&&gap(g)<470)){lamp(true);W.rd={x:vx,t:now}}else nav(vx,vx)}
     else nav(vx,vx)}
    if(!W.readDone){setKeys(want);return}}
   if(W.queue===null){
    if(cfg.read){const est=v=>W.read[v.x]===undefined?BASE[lvl]*.95:W.read[v.x];
     const ranked=[...doors].sort((a,b)=>est(b)-est(a));let cap=maxBars,ch=tt.charges;const pick=[];
     for(const v of ranked){if(cap<=0)break;const n=Math.min(v.broken?v.left:4,cap);if(n<=0)continue;if(!v.broken){if(ch<=0)continue;if(pick.length&&n*est(v)/4<=250*cfg.thr)continue;ch--}pick.push(v);cap-=n}
     W.queue=pick.sort((a,b)=>upLeft?b.x-a.x:a.x-b.x).map(v=>v.x)}   // farthest first, come back towards the stairs
    else W.queue=doors.map(v=>v.x)}
   if(W.door===null){
    let nxt=null;
    while(W.queue.length){const vx=W.queue.shift(),v=doors.find(q=>q.x===vx),room=maxBars-W.taken;
     if(room<=0)break;
     if(v.broken){if(v.left>0){nxt=v;break}continue}
     if(tt.charges<=0)break;
     if(W.taken>0&&!cfg.read&&Math.min(4,room)*BASE[lvl]*.95/4<=250*cfg.thr)break;
     nxt=v;break}
    if(!nxt){L.tLeave=r2(t);setPhase(cfg.hoist&&lvl===9?'hoist':'up');setKeys(want);return}
    W.door=nxt.x;W.tSel=t;W.st='stage';W.got=0;W.need=Math.min(nxt.broken?nxt.left:4,maxBars-W.taken);W.lastLeft=nxt.left;W.stopped=false;W.cT=0;W.wasBroken=!!nxt.broken;
    let s=HS[0];for(const h of HS)if(Math.abs(h-nxt.x)<Math.abs(s-nxt.x))s=h;W.sx=s}
   const vx=W.door,v=doors.find(q=>q.x===vx);
   if(v.left<W.lastLeft){for(let i=v.left;i<W.lastLeft;i++){L.bars.push({t:r2(t),b:r2(v.base),l:lvl+1});W.taken++;W.got++}W.lastLeft=v.left}
   if(v.broken&&!W.wasBroken){W.wasBroken=true;L.used++}
   const dv=g=>Math.abs(g.x-vx),fac=g=>g.st==='talk'||BOTH.has(g.st)||g.dir===Math.sign(vx-g.x);
   const tEsc=Math.abs(W.sx-vx)/sp+.35,R1=!v.broken?345:165;
   const bad=m=>gs.some(g=>g.st==='chase'||g.st==='suspect'||g.st==='investigate'||g.st==='search'||dv(g)<R1+m||(fac(g)&&dv(g)<432+68*tEsc+m));
   const expMe=gs.some(g=>g.st!=='talk'&&(gap(g)<NR||((BOTH.has(g.st)||g.dir===Math.sign(x-g.x))&&gap(g)<SIGHT+12)))||gs.some(g=>(g.x-x)*(vx-x)>0&&Math.abs(g.x-x)<Math.abs(vx-x)+30);
   const done=W.got>=W.need||(v.broken&&v.left===0);
   if(t-W.tSel>(cfg.doorWait||120)&&!v.charged&&W.st==='stage'){L.ev.push([r2(t),'doorSkip',lvl+1,vx]);W.door=null;if(!W.queue.length){L.gaveUp=1}setKeys(want);return}
   if(chase.length){lamp(false);W.st='stage';nav(W.sx,W.sx)}
   else if(W.st==='stage'){
    if(!bad(70)&&!expMe){W.st='go'}
    else{lamp(false);const ar=nav(W.sx,W.sx);if(ar&&inAlc(x)&&!P.crouch)want.add('KeyS')}}
   if(W.st==='go'&&!chase.length){
    if((bad(0)||(Math.abs(x-vx)>30&&expMe))&&!(done&&W.cT)){lamp(false);W.st='stage';L.ev.push([r2(t),'workAbort',lvl+1])}
    else if(Math.abs(x-vx)>30){lamp(false);mv(vx)}
    else if(!done){lamp(true);want.add('KeyE')}
    else{// finished with this door
     if(!W.stopped){W.stopped=true;if(v.left>0){want.add(x<vx?'KeyD':'KeyA');setKeys(want);return}}
     const last=!W.queue.length||maxBars-W.taken<=0;
     if(!v.open||(cfg.close===false)||(last&&!gs.length)||(W.cT&&now-W.cT>1.7)){lamp(false);W.door=null}
     else{lamp(true);if(!W.cT&&v.oa>.9){tap('KeyC');W.cT=now}}}}
  }
  setKeys(want);
 };
})();
