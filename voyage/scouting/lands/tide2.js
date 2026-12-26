// orbit shots of the structures in the big map. node tide2.js W H shots.json outdir [names]
const {start}=require('./tfilm.js');const fs=require('fs');
(async()=>{const [,,W,H,file,out,names]=process.argv,only=(names||'').split(',').filter(Boolean);const S=JSON.parse(fs.readFileSync(file)).filter(s=>!only.length||only.includes(s.name));
 for(const age of ['altars','coven']){const L=S.filter(s=>(s.age||'altars')===age);if(!L.length)continue;
 const f=await start({W:+W,H:+H,dpr:+(process.env.DPR||1),film:{age,...(process.env.SUN?{sun:JSON.parse(process.env.SUN)}:{}),...(process.env.FILMX?JSON.parse(process.env.FILMX):{})},quality:process.env.QUAL||'laptop'});console.log(age,'load',f.load);
 try{for(const s of L){const t=Date.now();try{
  const pose=await f.p.evaluate(s=>{const A=AETHER,g=(x,z)=>Math.max(A.groundY(x,z),A.waterY(x,z));const y=g(s.tx,s.tz),x=s.tx+Math.sin(s.a)*s.d,z=s.tz+Math.cos(s.a)*s.d;if(s.sun!=null&&A.setSun)A.setSun(s.sun);return{x,z,y:Math.max(y+s.h,g(x,z)+(s.min??1.5)),look:[s.tx,y+(s.lh||0),s.tz],fov:s.fov||40,t:s.t??20,ty:y}},s);
  const r=await f.shot(pose,out+'/'+s.name+'.jpg',{max:s.max||90,w:+W,h:+H});console.log(s.name,(Date.now()-t)+'ms','tris',r.budget.triangles,'pend',r.pending,'pose',JSON.stringify([+pose.x.toFixed(1),+pose.y.toFixed(1),+pose.z.toFixed(1),+r.yaw.toFixed(3),+r.pitch.toFixed(3),s.fov||40]),'ty',pose.ty.toFixed(1),r.faults.join())}catch(e){console.log(s.name,'ERR',e.message.slice(0,300))}}
 console.log(f.errs.slice(0,4))}finally{await f.close()}}})();
