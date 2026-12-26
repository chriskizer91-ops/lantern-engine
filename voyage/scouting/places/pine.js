const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js');
(async()=>{const [W,H]=[+process.argv[2],+process.argv[3]];const D='/home/user/Thariea-system-maps/not-on-the-thariea-globe/engine-pieces-pine-wood/';
 const {b,p}=await open({W,H,dpr:+process.env.DPR||1});
 for(const f of ['Thariea-The-Fallen-Giant','Thariea-The-Spring-Among-the-Boulders','Thariea-The-Sunlit-Gap']){const t=Date.now();
  await p.goto('file://'+D+f+'.html');await p.waitForFunction(()=>window.done===1,null,{timeout:120000});
  await p.addStyleTag({content:'body *:not(canvas):not(:has(canvas)){visibility:hidden!important} canvas{visibility:visible!important}#cover{display:none!important}'});
  const l=Date.now()-t;
  for(const st of (process.argv[4]||'0,1').split(',').map(Number)){
   const r=await p.evaluate(st=>{WOOD.reset(st);const t=performance.now();WOOD.paint();const g=WOOD.renderer.getContext();g.finish();const o=WOOD.pose;return {ms:Math.round(performance.now()-t),tri:WOOD.renderer.info.render.triangles,p:o.p.toArray().map(v=>+v.toFixed(2)),t:o.t.toArray().map(v=>+v.toFixed(2)),fov:o.fov||WOOD.camera.fov}},st);
   await p.waitForTimeout(300);await p.screenshot({path:`pine-${f.slice(12,30)}-${st}.jpg`,type:'jpeg',quality:93});console.log(f,st,'load',l,JSON.stringify(r))}
 }
 console.log(p.errs.slice(0,5));await b.close()})().catch(e=>{console.error(String(e).slice(0,500));process.exit(1)});
