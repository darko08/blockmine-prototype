// init script: evenly sped-up clock (fixed 1/60 s steps), drawing skipped via window.__nodraw (injected flag), page timers follow the fake clock
(()=>{
 const realNow=performance.now.bind(performance), realST=window.setTimeout.bind(window);
 window.__realST=realST;window.__nodraw=true;
 const C=CanvasRenderingContext2D.prototype,nop=function(){};
 for(const m of ['drawImage','fillRect','clearRect','strokeRect','fill','stroke','arc','ellipse','fillText','strokeText','putImageData'])C[m]=nop;
 let fake=0;const rafQ=[];let timers=[];
 performance.now=()=>fake;
 window.requestAnimationFrame=cb=>{rafQ.push(cb);return 1};
 window.setTimeout=(fn,ms,...a)=>{if(typeof fn!=='function')return realST(fn,ms);timers.push({t:fake+(+ms||0),fn,a});return 0};
 window.setInterval=()=>0;
 const step=()=>{fake+=1000/60;
  if(timers.length){const due=timers.filter(x=>x.t<=fake);if(due.length){timers=timers.filter(x=>x.t>fake);for(const x of due){try{x.fn(...x.a)}catch(e){console.error(e)}}}}
  const q=rafQ.splice(0);for(const cb of q){try{cb(fake)}catch(e){console.error(e)}}
  if(window.__botTick)try{window.__botTick(fake/1000)}catch(e){console.error('bot',e&&e.stack||e)}};
 const mc=new MessageChannel();mc.port1.onmessage=()=>{const t0=realNow();let n=0;const N=window.__N===undefined?4000:window.__N;while(n<N&&realNow()-t0<30){step();n++}window.__frames=(window.__frames||0)+n;if(N===0)realST(()=>mc.port2.postMessage(0),20);else mc.port2.postMessage(0)};
 addEventListener('DOMContentLoaded',()=>mc.port2.postMessage(0));
 window.__gameNow=()=>fake/1000;
 // a touch-free desktop
})();
