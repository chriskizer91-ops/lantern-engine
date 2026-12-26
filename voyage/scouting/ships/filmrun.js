// node filmrun.js W H n mood shots.json
const {start}=require('./tm/film.js'),look=require('./tm/look.js'),fs=require('fs');
(async()=>{const [W,H,n,mood,file]=[+process.argv[2],+process.argv[3],+process.argv[4],process.argv[5],process.argv[6]];const L=look(look.moods[mood]||{});
const t0=Date.now(),T=()=>((Date.now()-t0)/1000).toFixed(1);
const f=await start({W,H,film:{treeMul:2},code:L.code+'\nF.sun='+JSON.stringify(L.sun)+';'});console.log('open',T(),f.errs.slice(0,3));
await f.p.evaluate(()=>{window.__AIRSHIP_T=THREE});await f.p.addScriptTag({path:__dirname+'/work/airship-kit.js'});await f.p.addScriptTag({path:__dirname+'/work/ship-in-film.js'});
console.log('ship',T(),JSON.stringify(await f.p.evaluate(()=>SHIPF.load('brig',{rail:1,wood:true,pilot:true}))),f.errs.slice(0,4));
for(const s of JSON.parse(fs.readFileSync(file))){const a=Date.now();const q=await f.p.evaluate(s=>{const A=AETHER,g=(x,z)=>Math.max(A.groundY(x,z),A.waterY(x,z));SHIPF.near=s.near||.4;const y=s.alt!=null?g(s.x,s.z)+s.alt:s.y;SHIPF.seat=t=>({x:s.x,y,z:s.z,yaw:s.yaw||0,roll:s.roll||0,pitch:s.climb||0,rudder:s.rudder||0,wheel:s.wheel||0,furnace:s.furnace||1});if(s.noi){const n=SHIPF.noi.root;n.position.set(s.noi[0],s.noi[1],s.noi[2]);n.rotation.y=s.noi[3]}if(s.move){SHIPF.noi.play(s.move);for(let i=0;i<(s.into||12);i++)SHIPF.noi.update(.1)}return {...SHIPF.cam(20,s.cam,s.aim,s.fov),shipY:y,g:g(s.x,s.z)}},s);
 const r=await f.shot(q,`${__dirname}/pics/${s.name}.jpg`,{n,q:.93});console.log(s.name,T(),'s',((Date.now()-a)/1000).toFixed(1),JSON.stringify({shipY:q.shipY,g:q.g,cam:[q.x|0,q.y|0,q.z|0],settle:r.n,ms:r.ms,pending:r.pending,times:r.times,tris:r.tris,calls:r.calls,faults:r.faults}))}
console.log(f.errs.slice(0,6));await f.close();})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
