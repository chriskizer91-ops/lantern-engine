const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js');
(async()=>{const [W,H]=[+(process.argv[2]||1280),+(process.argv[3]||544)];const {b,p}=await open({W,H,init:()=>{(window.AETHER_PARTS=window.AETHER_PARTS||[]).push((T,A)=>{window.__AIRSHIP_T=T});}});let t=Date.now();const T=()=>((Date.now()-t)/1000).toFixed(1);
await p.goto('file:///home/user/Thariea-system-maps/playable/Aethermoor-Tidemark.html',{waitUntil:'commit'});
await p.waitForFunction('window.AETHER&&AETHER.ready&&AETHER.spots&&AETHER.spots.length&&window.__AIRSHIP_T',null,{timeout:200000});console.log('ready',T());
await p.addStyleTag({content:'body>*:not(canvas):not(:has(canvas)){display:none!important}'});
await p.addScriptTag({path:__dirname+'/work/airship-kit.js'});await p.addScriptTag({path:__dirname+'/work/ship-in-tidemark.js'});
console.log('kit',T(),JSON.stringify(await p.evaluate(()=>({rev:__AIRSHIP_T.REVISION,has:!!window.AIRSHIP,spots:AETHER.spots.length}))));
// a place to look from: over Wickhollow, the ship ahead
const wait=async(n,max)=>{const f=await p.evaluate(()=>AETHER.frameCount);const t0=Date.now();while(Date.now()-t0<max){await p.waitForTimeout(400);const s=await p.evaluate(()=>[AETHER.frameCount,AETHER.pending]);if(s[0]-f>=n&&!s[1])break;if(s[0]-f>=n*4)break}const s=await p.evaluate(()=>[AETHER.frameCount,AETHER.pending,JSON.stringify(AETHER.budget)]);console.log('  waited',Date.now()-t0,'ms frames',s[0]-f,'pending',s[1],s[2])};
const info=await p.evaluate(async()=>{const A=AETHER,t=performance.now();const R=AIRSHIP.FLEET.find(r=>r.id==='brig');await SHIP_IN_TIDEMARK('brig',{recipe:{...R,rail:{h:1,step:.33,quarterH:.95}},guns:false});
 A.view(13650,18900,150,-.16,.12);return {ms:performance.now()-t,tri:AIR.s.stats.triangles}});console.log('ship',T(),JSON.stringify(info));
await wait(3,15000);
const S=JSON.parse(process.argv[4]||'null')||{};
const place=async(d,side,up,yawOff,name,cam)=>{console.log(JSON.stringify(await p.evaluate(([d,side,up,yawOff,cam])=>{const A=AETHER,c=A.camera,T=__AIRSHIP_T,f=c.getWorldDirection(new T.Vector3());f.y=0;f.normalize();const r=new T.Vector3(-f.z,0,f.x),P=c.position.clone().addScaledVector(f,d).addScaledVector(r,side);const g=Math.max(A.groundY(P.x,P.z),A.waterY(P.x,P.z));AIR.at(P.x,P.z,c.position.y+up-g,Math.atan2(f.x,f.z)+yawOff);AIR.pose({t:3,roll:.05,rudder:.2});AIR.cam=cam?cam:null;return {eye:c.position.toArray(),ship:AIR.s.root.position.toArray(),ground:g,fov:c.fov,near:c.near}},[d,side,up,yawOff,cam])));await wait(3,20000);await p.screenshot({path:`${__dirname}/pics/${name}.jpg`,type:'jpeg',quality:92});console.log('saved',name,T())};
await place(52,4,-3,2.3,'tide-brig-a');
await place(40,-6,-6,-.6,'tide-brig-b');
console.log(JSON.stringify(await p.evaluate(()=>({faults:AETHER.faults,err:AETHER.renderer.info.programs.length}))),p.errs.slice(0,6));
await b.close();})().catch(e=>{console.log("FAIL",e.message.slice(0,600));process.exit(1)});
