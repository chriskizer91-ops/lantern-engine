// node ae.js W H prefix shots.json [file]    env: CAP, NAMES, PRE, OUTW (downscale width)
const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js');const fs=require('fs');
(async()=>{
 const W=+process.argv[2],H=+process.argv[3],pre=process.argv[4],shots=JSON.parse(fs.readFileSync(process.argv[5]));
 const file=process.argv[6]||'/tmp/claude-0/s/342291951561/scratchpad/places/aether-cap.html';
 const {b,p}=await open({W,H,dpr:+process.env.DPR||1,init:`window.FILMCAP=${+process.env.CAP||14e6};`+(process.env.INIT||'')});const t0=Date.now();
 await p.goto('file://'+file);
 await p.waitForFunction(()=>window.AETHER&&AETHER.ready,null,{timeout:200000});
 console.log('ready',Date.now()-t0);
 await p.addStyleTag({content:'body>*:not(canvas){display:none!important} #aeHelm,#aeNames,#aeTest,#ageBook{display:none!important}'});
 await p.evaluate(()=>{const A=AETHER;const d=A.draw;window.__draw=d;window.__on=false;const g=A.renderer.getContext(),px=new Uint8Array(4);A.draw=()=>{if(window.__on){d();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);window.__n=(window.__n||0)+1}}});
 if(process.env.PRE)console.log(JSON.stringify(await p.evaluate(process.env.PRE)));
 for(const s of shots){const t=Date.now();
  const r=await p.evaluate(async s=>{const A=AETHER;window.__on=false;
   if(s.spot){const q=A.spots.find(x=>x.name===s.spot);if(!q)return 'no spot';q.go()}
   if(s.js){const e=await eval('(async()=>{'+s.js+'})()');if(e!==undefined)window.__r=e}
   const t=performance.now();let ok=0,n=0;
   while(performance.now()-t<(s.max||22000)){await new Promise(r=>requestAnimationFrame(r));n++;
     ok=(A.pending?0:ok+1);if(ok>(s.quiet||12)&&performance.now()-t>(s.min||1500))break}
   if(s.after)await eval('(async()=>{'+s.after+'})()');
   const load=Math.round(performance.now()-t);window.__n=0;window.__on=true;const t1=performance.now();
   while(window.__n<(s.draws||2))await new Promise(r=>requestAnimationFrame(r));
   const dr=Math.round((performance.now()-t1)/(s.draws||2));
   const c=A.camera;return {load,n,dr,pending:A.pending,fov:+c.fov.toFixed(1),pos:c.position.toArray().map(v=>+v.toFixed(2)),yp:[A.control?.yaw,A.control?.pitch].map(v=>v&&+v.toFixed(3)),h:+(A.stats?.height||0).toFixed(2),kind:A.stats?.kind,budget:A.budget,r:window.__r,faults:A.faults.map(f=>f.key)}},s);
  await p.screenshot({path:`${pre}-${s.n}.jpg`,type:'jpeg',quality:s.q||93});
  await p.evaluate(()=>{window.__on=false});
  console.log(s.n,Date.now()-t,JSON.stringify(r));}
 console.log(p.errs.slice(0,6));await b.close();
})().catch(e=>{console.error(String(e).slice(0,800));process.exit(1)});
