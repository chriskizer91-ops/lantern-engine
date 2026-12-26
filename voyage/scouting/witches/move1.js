// one directed move with real motion: she stands on the rail, tips backwards, falls, rolls into a dive, opens her arms and levels out. 30 pictures a second, nothing but the clock.
const t0=Date.now();
await p.evaluate((K)=>{const S=STAGE,{T,P}=S,TH=S.THREE;S.K=K;S.only(K);S.ship.visible=true;S.meadow.visible=false;S.film(true);S.setVeil(T.kore,0.4);
 const V=(...a)=>new TH.Vector3(...a),sm=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*x*(x*(x*6-15)+10);};
 const free={hd:P.onRail.hd};const keys=[[0,P.onRail],[0.55,Object.assign({},P.onRail,{sp:[0,-0.16,0],hd:[0.05,-0.25,0]})],[1.15,P.leapBack],[1.75,P.leapBack],[2.45,P.dive],[3.05,P.dive],[3.75,P.level],[4.6,P.level]];
 const REST=T.kore.coven.debug.REST;const aim0={f:[0,-1,0.1],n:[0,0,1]};
 const mix=(t)=>{let i=0;while(i<keys.length-2&&t>keys[i+1][0])i++;const [a,A]=keys[i],[b,B]=keys[i+1],k=sm(a,b,t),o={};for(const c in REST){const x=A[c]??REST[c],y=B[c]??REST[c];o[c]=typeof REST[c]==='number'?x+(y-x)*k:REST[c].map((_,j)=>{const p=x[j]??REST[c][j],q=y[j]??REST[c][j];return p+(q-p)*k;});}
  for(const h of ['aR','aL']){const x=A[h]||aim0,y=B[h]||aim0;o[h]={f:x.f.map((v,j)=>v+(y.f[j]-v)*k),n:x.n.map((v,j)=>v+(y.n[j]-v)*k)};}return o;};
 // the path: where her waist is, and how she is turned. facing the ship at first (yaw pi), falling backwards away from it
 const at=(t)=>{const f=Math.max(0,t-0.75),q=new TH.Quaternion(),e=(p,y,r)=>new TH.Quaternion().setFromEuler(new TH.Euler(p,y,r,'YXZ'));
  const lean=-1.25*sm(0.45,1.5,t);                                   // tips backwards about her heels
  const z=0.40+1.35*sm(0.5,1.3,t)+1.6*f*sm(0.9,2.0,t)+0; let y=0.98+1.0-0.35*sm(0.6,1.05,t)-0.5*6.0*f*f*(1-0.55*sm(2.2,3.6,t)); if(t>3)y+=0;
  q.copy(e(lean,Math.PI,0.10*sm(0.8,1.5,t)));const dive=e(2.45,-0.35,0.0),lev=e(1.22,0.45,-0.30);q.slerp(dive,sm(1.55,2.5,t));q.slerp(lev,sm(2.95,3.85,t));
  return {p:V(0.1+0.35*sm(2,4,t)*f*0.4,y,z),q};};
 const w=T[K],D=w.D;S.mv={t:0,at,last:null};
 S.mvStep=(dt)=>{const M=S.mv;const a=at(M.t);const v=M.last?a.p.clone().sub(M.last).divideScalar(dt):V();M.last=a.p.clone();M.v=v;const c=V(0,1,0).applyQuaternion(a.q);w.root.quaternion.copy(a.q);w.root.position.copy(a.p).sub(c);
  D.wind=v.clone().multiplyScalar(-2.0).clampLength(0,20).add(V(-1.2,0,-0.8));D.floorY=-99;D.floor=M.t<0.7?0.0:null;D.set(mix(M.t));D.step(dt);M.t+=dt;};
 w.coven.reset();S.mv.t=0;for(let i=0;i<30;i++){S.mvStep(1/30);S.mv.t=0;S.mv.last=null;}
 S.sun(-0.80,0.30,0.35,4.2);},KIND);
let sim=0,drw=0,n=0;const N=135;
for(let i=0;i<N;i++){const r=await p.evaluate((i)=>{const S=STAGE,M=S.mv,t0=performance.now();S.mvStep(1/30);const t1=performance.now();if(i%SKIP)return [t1-t0,0,0];const a=M.last;S.light(a.x,a.y,a.z);const g=S.renderer.getContext();S.look(-3.6+0.25*M.t,a.y*0.86+0.55,a.z+2.6-0.25*M.t,a.x,a.y-0.05,a.z,32);S.draw();const px=new Uint8Array(4);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);return [t1-t0,performance.now()-t1,1];},i);sim+=r[0];drw+=r[1];if(r[2]){n++;await shot('mv/'+KIND+'_'+String(i).padStart(4,'0')+'.jpg',90);}}
return {kind:KIND,frames:N,drawn:n,sim_ms_per_step:+(sim/N).toFixed(1),draw_ms:+(drw/n).toFixed(0),wall_s:(Date.now()-t0)/1000};
