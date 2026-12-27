// Small things in the air or on water, placed by pure arithmetic so that every picture comes out the same: petals, drops, foam, sparks.
//   scripts:['lib/flecks.js'],  in setup:  FLECKS.add('petals',{n:200,shape:'petal'|'dot'|'streak',color:[r,g,b],vary:.2,glow:[r,g,b],place:(i,s,R,o)=>{o.x=…;o.y=…;o.z=…;o.size=…;o.ax=…;o.ay=…;o.az=…}})
//   in page:   X.before=s=>FLECKS.at(s)
//   FLECKS.eye=X.cam  and  o.vel=[m/s]  (instead of o.dir): the fleck is drawn out along its way across the PICTURE, as long as it moves in FLECKS.shut seconds, so that a quick drop is one line and not a row of dots
//   R(i,k) = the k-th fixed random number (0..1) of fleck i.   size 0 = not there.   o.face=true turns it to the lens.   o.len = length against width.
window.FLECKS={all:{},eye:null,shut:1/60/3.2,
 base(s){const c=this.eye(s),L=c.look,l=Array.isArray(L)?L:[L.x,L.y,L.z],f=[l[0]-c.x,l[1]-c.y,l[2]-c.z],n=Math.hypot(...f);f.forEach((v,i)=>f[i]=v/n);const m=Math.hypot(f[0],f[2]),r=[-f[2]/m,0,f[0]/m],u=[r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]];return {e:[c.x,c.y,c.z],f,r,u}},R:(i,k=0)=>{const x=Math.sin(i*127.1+k*311.7+17.3)*43758.5453;return x-Math.floor(x)},
 add(name,o){const T=THREE;let G;
  if(o.shape==='petal'){G=new T.PlaneGeometry(1,1.35,4,5);const p=G.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i)/1.35+.5,w=Math.sin(Math.PI*Math.min(1,.12+y*.80))**.7*(1-.18*Math.max(0,1-Math.abs(x)*5)*(y>.99?1:0));p.setXYZ(i,x*w,(y-.5)*1.35,.34*x*x+.22*(y-.5)*(y-.5))}G.computeVertexNormals()}
  else if(o.shape==='streak'){G=new T.CylinderGeometry(.5,.18,1,5,1)}else G=o.shape==='flat'?new T.CircleGeometry(.5,9):new T.IcosahedronGeometry(.5,1);
  const M=o.basic?new T.MeshBasicMaterial({color:0xffffff}):new T.MeshStandardMaterial({color:0xffffff,roughness:o.rough??.7,metalness:0,side:T.DoubleSide,emissive:new T.Color(...(o.glow||[0,0,0]))});
  if(o.opacity){M.transparent=true;M.opacity=o.opacity;M.depthWrite=false}
  const m=new T.InstancedMesh(G,M,o.n);m.frustumCulled=false;m.name='flecks '+name;m.renderOrder=o.order||0;const c=new T.Color();for(let i=0;i<o.n;i++){const v=1+(this.R(i,91)-.5)*2*(o.vary??.2),w=(this.R(i,92)-.5)*(o.hue??.12);c.setRGB(o.color[0]*v*(1+w),o.color[1]*v,o.color[2]*v*(1-w));m.setColorAt(i,c)}
  AETHER.scene.add(m);return this.all[name]={m,o,q:new T.Quaternion(),e:new T.Euler(),v:new T.Vector3(),k:new T.Vector3(),M:new T.Matrix4()}},
 at(s){const h=.004,B0=this.eye&&this.base(s),B1=this.eye&&this.base(s+h);for(const n in this.all){const w=this.all[n],f={};for(let i=0;i<w.o.n;i++){f.size=0;f.len=1;f.ax=f.ay=f.az=0;f.x=f.y=f.z=0;f.dir=f.vel=null;w.o.place(i,s,this.R,f);
   if(f.size>0&&f.vel&&B0){const q=[f.x+f.vel[0]*h-B1.e[0],f.y+f.vel[1]*h-B1.e[1],f.z+f.vel[2]*h-B1.e[2]],d=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],a=d(q,B1.r),b=d(q,B1.u),c=d(q,B1.f),g=[0,1,2].map(j=>(B0.e[j]+B0.r[j]*a+B0.u[j]*b+B0.f[j]*c-[f.x,f.y,f.z][j])/h);g[2]+=1e-4;f.dir=g;f.len=Math.max(1.3,Math.hypot(...g)*this.shut/f.size)}
   if(!(f.size>0)){w.M.makeScale(0,0,0);w.M.setPosition(f.x||0,-500,f.z||0)}else{if(f.dir)w.q.setFromUnitVectors(w.k.set(0,1,0),w.v.set(...f.dir).normalize());else w.q.setFromEuler(w.e.set(f.ax,f.ay,f.az,'YXZ'));w.M.compose(w.v.set(f.x,f.y,f.z),w.q,w.k.set(f.size,f.size*f.len,f.size))}w.m.setMatrixAt(i,w.M)}w.m.instanceMatrix.needsUpdate=true}}};
