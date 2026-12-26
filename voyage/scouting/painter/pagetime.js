const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js'),cpu=require('/tmp/claude-0/s/342291951561/scratchpad/world/cpu.js');
(async()=>{const {b,p}=await open({W:1920,H:816});try{await p.goto('file:///home/user/Thariea-system-maps/playable/Aethermoor-Tidemark.html',{waitUntil:'commit'});
await p.waitForFunction('window.AETHER&&AETHER.ready&&AETHER.spots&&AETHER.spots.length',null,{timeout:200000});
await p.evaluate(()=>{const A=AETHER;A.setQuality('high');window.__dr=A.draw;A.draw=()=>{}});
for(const [n,v] of [['wood','Beneath the canopy'],['town','Wickhollow rooftops'],['falls',[10630,22821,82,-.14,.20]]]){
 await p.evaluate(v=>{const A=AETHER;A.control.paused=false;A.draw=()=>{};typeof v==='string'?A.spots.find(s=>s.name===v).go():A.view(...v)},v);
 await p.evaluate(async()=>{const A=AETHER;let k=0,t=Date.now();while(k<30&&Date.now()-t<60000){await new Promise(r=>setTimeout(r,200));k=A.pending?0:k+1}A.control.paused=true});
 const grab=()=>p.evaluate(()=>{const t=performance.now();__dr();const g=AETHER.renderer.getContext(),a=new Uint8Array(4);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,a);return Math.round(performance.now()-t)});
 await grab();const c=cpu(),w=Date.now(),L=[];for(let i=0;i<5;i++)L.push(await grab());const c1=cpu(),w1=Date.now();
 const t=Date.now();const u=await p.evaluate(()=>{__dr();return AETHER.renderer.domElement.toDataURL('image/jpeg',.95).length});
 console.log(n,'draw only ms',L.join(' '),'| cpu s a picture',((c1-c)/5).toFixed(2),'wall',((w1-w)/5000).toFixed(2),'| draw+jpeg out wall',((Date.now()-t)/1000).toFixed(2),'triangles',await p.evaluate(()=>AETHER.renderer.info.render.triangles),'load',fs.readFileSync('/proc/loadavg','utf8').slice(0,5))}
}finally{await b.close()}process.exit(0)})().catch(e=>{console.log('ERR',e);process.exit(1)});const fs=require('fs');
