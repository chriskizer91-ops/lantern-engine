// const {start}=require('./film.js'); const f=await start({W,H,dpr,film:{sun,cap,slots,msaa},quality}); await f.shot({x,y|h,z,yaw,pitch,roll,fov,t},'out.jpg'); await f.close()
const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js');
const fs=require('fs');
exports.start=async({W=960,H=408,dpr=1,film={},quality='laptop',post='',file='tide.html',look=null}={})=>{
  const t0=Date.now();
  const {b,p}=await open({W,H,dpr,init:`(()=>{
    const F=window.FILM=${JSON.stringify(film)};
    F.now=1000;F.real=performance.now.bind(performance);
    let cb=[];
    window.requestAnimationFrame=f=>{cb.push(f);return cb.length};window.cancelAnimationFrame=()=>{};
    performance.now=()=>F.now;
    F.tick=ms=>{F.now+=ms;const q=cb;cb=[];for(const f of q)f(F.now)};
    F.waiting=()=>cb.length;
    try{localStorage.setItem('aethermoor.epoch',F.age||'coven')}catch(e){}
  })()`});
  p.on('console',m=>{if(process.env.LOG)console.log('page:',m.text().slice(0,300))});
  await p.goto('file:///tmp/claude-0/s/342291951561/scratchpad/lands/'+file);
  await p.waitForFunction(()=>window.AETHER&&window.AETHER.ui&&window.FILM.waiting()>0,null,{timeout:120000,polling:200});
  await p.evaluate(([quality])=>{
    const F=window.FILM,A=window.AETHER;
    A.ui.hideToggle();for(const e of document.body.children)if(e.id!=='aether'&&e.tagName!=='SCRIPT')e.style.display='none';
    document.getElementById('aether').style.visibility='hidden';
    A.cancel();A.setQuality(quality);
    F.V=A.camera.position.clone().constructor;
    A.tape.before=()=>{};A.tape.after=()=>{};A.steadiness=null;
    F.tape=A.tape;
    // absolute pose. y = metres above sea, or h = metres above the ground / water
    F.pose=s=>{
      const g=Math.max(A.groundY(s.x,s.z),A.waterY(s.x,s.z));
      const y=s.y??(g+(s.h??100));
      let yaw=s.yaw||0,pitch=s.pitch||0;
      if(s.look){const [lx,ly,lz]=s.look,dx=lx-s.x,dy=(ly===null?A.groundY(lx,lz):ly)-y,dz=lz-s.z;yaw=Math.atan2(-dx,-dz);pitch=Math.atan2(dy,Math.hypot(dx,dz))}
      A.tape.pose={eye:new F.V(s.x,y,s.z),aim:null,yaw,pitch,range:Infinity,airborne:true};
      A.control.roll=s.roll||0;A.control.fov=s.fov||40;
      return {y,g,yaw,pitch};
    };
    F.step=(t,dt)=>{A.time=t-dt;F.tick(dt*1000)};
    // settle: step without moving time until nothing is pending and nothing changed
    F.settle=(t,max=60)=>{
      let n=0,a=F.real(),last=-1,same=0;const draw=A.draw;A.draw=()=>{};
      while(n<max){F.step(t,1/30);n++;const k=A.liveTiles+'/'+A.pending+'/'+A.budget.demand;same=k===last?same+1:0;last=k;if(!A.pending&&same>=4)break}
      A.draw=draw;const b=F.real();F.step(t,0);
      return {n,ms:b-a,draw:F.real()-b,pending:A.pending,live:A.liveTiles,budget:A.budget,faults:A.faults.map(f=>f.key)};
    };
    F.grab=(w,h,q)=>{const c=A.renderer.domElement;if(!F.c2||F.c2.width!==w||F.c2.height!==h){F.c2=document.createElement('canvas');F.c2.width=w;F.c2.height=h;F.g2=F.c2.getContext('2d',{willReadFrequently:true});F.g2.imageSmoothingQuality='high'}
      F.g2.drawImage(c,0,0,w,h);return F.c2.toDataURL(q?'image/jpeg':'image/png',q||undefined)};
  },[quality]);
  if(post)await p.evaluate(post);
  const f={b,p,load:Date.now()-t0,errs:p.errs};
  f.shot=async(s,out,o={})=>{
    const r=await p.evaluate(([s,o,W,H])=>{const F=window.FILM,where=F.pose(s);const r=F.settle(s.t??20,o.max||60);const a=F.real();const url=F.grab(o.w||W,o.h||H,o.png?0:.95);return {...r,...where,grab:F.real()-a,url}},[s,o,W,H]);
    if(out)fs.writeFileSync(out,Buffer.from(r.url.split(',')[1],'base64'));delete r.url;return r};
  f.close=()=>b.close();
  return f;
};
