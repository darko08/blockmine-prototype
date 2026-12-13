// Scripted player for the no-guards version: frame-perfect keys, shortest route. Plan: {floor, doors, take} (take = items from the last door)
(()=>{
 const floorY=i=>400+270*i,segX=k=>k%2===0?104:3096,held=new Set();
 const kd=c=>window.dispatchEvent(new KeyboardEvent('keydown',{code:c,bubbles:true})),ku=c=>window.dispatchEvent(new KeyboardEvent('keyup',{code:c,bubbles:true}));
 const setK=w=>{for(const c of [...held])if(!w.has(c)){held.delete(c);ku(c)}for(const c of w)if(!held.has(c)){held.add(c);kd(c)}};
 const R=window.__run={results:[],done:true,jobs:[],st:'idle'};
 R.start=j=>{R.jobs=j.slice();R.results=[];R.done=false;R.st='next'};
 let B=null;
 window.__botTick=now=>{
  if(R.done)return;const vh=window.__vh,t=window.__t;
  if(R.st==='next'){if(!R.jobs.length){R.done=true;return}R.job=R.jobs.shift();t.save.pts=1e7;t.newSeed();vh.openBoard();t.buy=R.job.doors;t.blockT=5000;t.nextBell=R.job.bell?t.T-600*Math.log(1-Math.random()):1e12;R.until=now+1;R.st='board';return}
  if(R.st==='board'){if(now<R.until)return;const p0=t.save.pts;t.buy=R.job.doors;vh.startRun();B={t0:now,ph:'down',p0,q:null,log:Object.assign({},R.job)};R.st='run';return}
  if(vh.mode!=='run'){B.log.tEnd=+(now-B.t0).toFixed(2);B.log.kind=document.getElementById('rT').textContent;B.log.net=t.save.pts-B.p0;setK(new Set());R.results.push(B.log);R.st='next';return}
  const P=vh.P,J=R.job,F=J.floor-1,w=new Set(),tt=now-B.t0;if(tt>1500&&!B.log.stuck){B.log.stuck={ph:B.ph,st:P.st,seg:P.seg,lvl:P.lvl,x:Math.round(P.x),y:Math.round(P.y),q:B.q&&B.q.length,pr:document.getElementById('prompt').textContent};vh.forceBell()}B.log.kg=P.kg;B.log.val=P.val;
  if(P.st==='climb'){const sg=P.seg,top=sg===0?156:floorY(sg-1),bot=floorY(sg),side=segX(sg)<1600?'KeyD':'KeyA';
   if(B.ph==='down'){if(Math.abs(P.y-bot)<12)w.add(side);else w.add('KeyS')}
   else{if(sg===0&&B.log.tLad0===undefined)B.log.tLad0=+tt.toFixed(2);if(sg>0&&Math.abs(P.y-top)<12)w.add(side);else w.add('KeyW')}
  }else{const l=P.lvl,x=P.x;const go=gx=>w.add(gx>x?'KeyD':'KeyA');
   if(B.ph==='down'&&l<F){const dn=segX(l+1);if(Math.abs(x-dn)>60)go(dn);else if(!t.gates[l+1].open)w.add('KeyE');else w.add('KeyS')}
   else if(B.ph==='down'){
    if(!B.q){B.q=vh.vaults.filter(v=>v.lvl===l&&!v.nine).sort((a,b)=>Math.abs(a.x-segX(l))-Math.abs(b.x-segX(l))).slice(0,J.doors);B.log.reach=+tt.toFixed(2);B.log.base=B.q.map(v=>Math.round(v.base))}
    const v=B.q[0];if(!v){B.ph='up'}else{const want=B.q.length===1?(J.take||4):4;
     if(v.left<=4-want||(v.left===0)){B.q.shift()}
     else if(Math.abs(x-v.x)>20)go(v.x);else w.add('KeyE')}}
   if(B.ph==='up'){const up=segX(l);if(Math.abs(x-up)>80)go(up);else w.add('KeyW')}
  }
  setK(w)};
})();
