// Aethermoor as a film set.  const f=await start({W,H,sub,film:{...},code}); await f.shot({x,h|y,z,look|yaw+pitch,roll,fov,t},'out.jpg',{n:9}); f.close()
const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js');
const fs=require('fs'),PAD=16,PADY=32;
exports.start=async({W=960,H=408,dpr=1,film={},code='',quality='laptop',file='aether-film.html'}={})=>{
  const t0=Date.now();
  const {b,p}=await open({W:W+PAD,H:H+PADY,dpr,init:`(()=>{
    const F=window.FILM=Object.assign({cap:3e7,slots:4000,msaa:0,treeCap:8000,treeMul:1,treeRoom:12,treeTris:6e6,far:210000},${JSON.stringify(film)});
    ${code}
    F.W=${W};F.H=${H};F.PAD=${PAD};F.PADY=${PADY};F.now=1000;F.real=performance.now.bind(performance);
    let cb=[];
    window.requestAnimationFrame=f=>{cb.push(f);return cb.length};window.cancelAnimationFrame=()=>{};
    performance.now=()=>F.now;
    F.tick=ms=>{F.now+=ms;const q=cb;cb=[];for(const f of q)f(F.now)};
    F.waiting=()=>cb.length;
    try{localStorage.setItem('aethermoor.epoch',F.age||'coven')}catch(e){}
  })()`});
  await p.goto('file:///tmp/claude-0/s/342291951561/scratchpad/world/'+file);
  await p.waitForFunction(()=>window.AETHER&&window.AETHER.ui&&window.FILM.waiting()>0,null,{timeout:120000,polling:200});
  await p.evaluate(([quality])=>{
    const F=window.FILM,A=window.AETHER,cam=A.camera,R=A.renderer,U=A.uniforms;
    A.ui.hideToggle();for(const e of document.body.children)if(e.id!=='aether'&&e.tagName!=='SCRIPT')e.style.display='none';
    document.getElementById('aether').style.visibility='hidden';
    A.cancel();A.setQuality(quality);A.steadiness=null;
    const V=cam.position.constructor;
    A.tape.before=()=>{};A.tape.after=()=>{};
    F.draw=A.draw;A.draw=()=>{};
    F.seat=s=>{ // -> {x,y,z,yaw,pitch,roll,fov}
      const g=Math.max(A.groundY(s.x,s.z),A.waterY(s.x,s.z)),y=s.y??(g+(s.h??100));
      let yaw=s.yaw||0,pitch=s.pitch||0;
      if(s.look){const [lx,ly,lz]=s.look,dx=lx-s.x,dy=(ly===null?Math.max(A.groundY(lx,lz),0):ly)-y,dz=lz-s.z;yaw=Math.atan2(-dx,-dz);pitch=Math.atan2(dy,Math.hypot(dx,dz))}
      return {x:s.x,y,z:s.z,yaw,pitch,roll:s.roll||0,fov:s.fov||40,g};
    };
    const put=q=>{A.tape.pose={eye:new V(q.x,q.y,q.z),aim:null,yaw:q.yaw,pitch:q.pitch,range:Infinity,airborne:true};A.control.roll=q.roll;A.control.fov=2*180/Math.PI*Math.atan(Math.tan(q.fov*Math.PI/360)*(F.H+F.PADY)/F.H)};
    F.step=(q,t,dt)=>{put(q);A.time=t-dt;F.tick(dt*1000)};
    F.settle=(q,t,max=60)=>{let n=0,a=F.real(),last='',same=0;
      while(n<max){F.step(q,t,1/30);n++;const k=A.liveTiles+'/'+A.pending+'/'+A.budget?.demand;same=k===last?same+1:0;last=k;if(!A.pending&&same>=3)break}
      return {n,ms:F.real()-a|0,pending:A.pending,live:A.liveTiles,b:A.budget,wood:A.woodStats,faults:A.faults.map(f=>f.key)}};
    // one finished picture out of n sub-pictures: smooth edges, true see-through fades, motion blur
    const lin=new Float32Array(256);for(let i=0;i<256;i++)lin[i]=Math.pow(i/255,2.2);
    let sum=null,buf=null;const gl=R.getContext(),order=[0,4,-1,3,-2,2,-3,1,-4],hx=[.5,.25,.75,.125,.625,.375,.875,.0625,.5625],hy=[.333,.667,.111,.444,.778,.222,.556,.889,.05];
    F.film=(q,q2,t,dt,n)=>{ // q at t, q2 at the end of the shutter
      const w=R.domElement.width,h0=R.domElement.height,W=w-F.PAD*A.dpr,h=h0-F.PADY*A.dpr,S=(sum??=new Float32Array(W*h*3)).fill(0);buf??=new Uint8Array(w*h0*4);
      const times=[];
      for(let i=0;i<n;i++){
        const a=F.real(),u=n>1?i/n:0,m=(k)=>q[k]+(q2[k]-q[k])*u;
        cam.position.set(m('x'),m('y'),m('z'));cam.rotation.set(m('pitch'),m('yaw'),m('roll'),'YXZ');cam.updateMatrixWorld();
        U.eyeOffset.value.copy(cam.position).sub(U.aetherOrigin.value);U.aetherTime.value=t+dt*u;if(F.breeze)F.breeze.value=t+dt*u;
        const k=order[i%9],sx=k+hx[i%9]-.5,sy=hy[i%9]-.5;
        cam.updateProjectionMatrix();const P=cam.projectionMatrix;if(n>1){P.elements[8]-=2*sx/w;P.elements[9]-=2*sy/h0}cam.projectionMatrixInverse.copy(P).invert();
        F.before?.(A,m,t+dt*u);
        F.draw();gl.readPixels(0,0,w,h0,gl.RGBA,gl.UNSIGNED_BYTE,buf);
        const x0=F.PAD*A.dpr/2+(n>1?k:0);
        for(let y=0,o=0;y<h;y++){let c=((h0-1-y-F.PADY*A.dpr/2)*w+x0)*4;for(let x=0;x<W;x++,o+=3,c+=4){S[o]+=lin[buf[c]];S[o+1]+=lin[buf[c+1]];S[o+2]+=lin[buf[c+2]]}}
        times.push(F.real()-a|0);
      }
      const c=F.c2??=document.createElement('canvas');c.width=W;c.height=h;const g=c.getContext('2d'),im=g.createImageData(W,h),D=im.data;
      for(let i=0,o=0;i<D.length;i+=4,o+=3){for(let j=0;j<3;j++)D[i+j]=255*Math.pow(S[o+j]/n,1/2.2)+.5;D[i+3]=255}
      g.putImageData(im,0,0);cam.updateProjectionMatrix();
      return {times,tris:R.info.render.triangles,calls:R.info.render.calls};
    };
    F.url=(q=.93)=>F.c2.toDataURL(q>=1?'image/png':'image/jpeg',q);
  },[quality]);
  const f={b,p,load:Date.now()-t0,errs:p.errs};
  f.shot=async(s,out,o={})=>{
    const r=await p.evaluate(([s,o])=>{const F=window.FILM,q=F.seat(s),t=s.t??20;const r=F.settle(q,t,o.max||60);const d=F.film(q,q,t,1/60,o.n||5);const c=Math.max(1,0);return {...r,...d,q,url:F.url(o.q)}},[s,o]);
    if(out)fs.writeFileSync(out,Buffer.from(r.url.split(',')[1],'base64'));delete r.url;return r};
  f.close=()=>b.close();
  return f;
};
