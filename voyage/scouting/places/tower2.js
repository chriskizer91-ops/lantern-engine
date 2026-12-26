// node tower2.js W H shots.json   shot: {n, view?, light, eye?, at?, fov?, fog?, shadow?}
const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js');const fs=require('fs');
(async()=>{
 const [W,H]=[+process.argv[2],+process.argv[3]],shots=JSON.parse(fs.readFileSync(process.argv[4]));
 const {b,p}=await open({W,H,dpr:+process.env.DPR||1});const t0=Date.now();
 await p.goto('file:///home/user/Thariea-system-maps/playable/Honeysuckle-Tower-Microcosm.html#check');
 await p.waitForFunction(()=>window.demo,null,{timeout:400000});console.log('loaded',Date.now()-t0);
 await p.addStyleTag({content:'#ui,#start,#restore,#aim{display:none!important}'});
 await p.evaluate(()=>{const h=demo.w.haze;let d=h.density;window.FOG=1;Object.defineProperty(h,'density',{get(){return d},set(v){d=v}});
   // the page sets density twice a frame; scale only what the painter reads
   const r=demo.glass.render;demo.glass.render=x=>{const s=d;d=s*FOG;const o=r(x);d=s;return o};
   window.SHADOW=(size=4096,half=0)=>{const g=demo.gfx,s=demo.w.sun;g.shadowMap.enabled=true;g.shadowMap.type=2;s.castShadow=true;s.shadow.mapSize.set(size,size);if(s.shadow.map){s.shadow.map.dispose();s.shadow.map=null}
     if(half){Object.assign(s.shadow.camera,{left:-half,right:half,bottom:-half,top:half});s.shadow.camera.updateProjectionMatrix()}
     s.shadow.bias=-.0006;s.shadow.normalBias=.08;demo.w.world.traverse(o=>{if(o.isMesh){for(const m of [].concat(o.material)){m.needsUpdate=true}if(/ShaderMaterial/.test(o.material.type))return;o.receiveShadow=true;if(!/aura|lamp|mist|pane/i.test(o.material.name||''))o.castShadow=true}})};
 });
 for(const s of shots){const t=Date.now();
  const r=await p.evaluate(async s=>{const V=demo.point.constructor;if(s.shadow)SHADOW(s.shadow===true?4096:s.shadow,s.half||0);if(s.shadow===false){demo.gfx.shadowMap.enabled=false;demo.w.world.traverse(o=>{if(o.isMesh)[].concat(o.material).forEach(m=>m.needsUpdate=true)})}
   FOG=s.fog??1;demo.setLight(s.light||0);await demo.show(s.view||'main');
   if(s.js)await eval('(async()=>{'+s.js+'})()');
   if(s.eye){demo.aimAt(new V(...s.at),new V(...s.eye),s.fov||50);demo.paint();await demo.field.settle();demo.paint()}
   const t=performance.now();demo.paint();const px=new Uint8Array(4),g=demo.gfx.getContext();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);
   return {frame:Math.round(performance.now()-t),tri:demo.count,pos:demo.cam.position.toArray().map(x=>+x.toFixed(2)),fov:demo.cam.fov,shadow:demo.gfx.shadowMap.enabled,sun:demo.w.sun.position.toArray().map(x=>+x.toFixed(0)),map:demo.w.sun.shadow.mapSize.x}},s);
  await p.screenshot({path:`tw2-${s.n}.jpg`,type:'jpeg',quality:93});console.log(s.n,Date.now()-t,JSON.stringify(r))}
 console.log(p.errs.slice(0,8));await b.close();
})().catch(e=>{console.error(String(e).slice(0,600));process.exit(1)});
