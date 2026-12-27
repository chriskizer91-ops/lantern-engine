/* THE FILM KIT. Runs inside the driving game (Redline County: Hollow Creek) and turns it into a film set:
   a stunt driver that puts every truck exactly where the music wants it, a camera, dark skies, and pictures that
   come out the same every time. The game itself is not changed: all of this is hung on it from outside.

   Two clocks. T is film time, in seconds from the start of the song. s is the stunt's own clock: s=0 is the moment
   that has to land on the beat (shot.key says where that is in the song), and it can run slow (shot.warp).

   Turning: yaw + is left, pitch + is nose up, roll + leans right. x is east, z is south, y is up; metres, radians. */
(()=>{
const first=!window.__own,K=window.K={A:window.K?window.K.A:[],n:0,s:0,T:0,shot:null},DT_=1/240,TAU_=Math.PI*2;
/* the game's own versions of everything that gets wrapped below, so that this file can be loaded again */
const O=window.__own||(window.__own={trafficSub,mlCars,hcsEmit,fxEmit,mlvDraw,raceCars,drawWorldCar,mlCoat,envNow,carLights,camMats,sasNear,rcLifePlot,render:R.render,probePass:R.probePass,step:Vehicle.prototype.step,_steer:Vehicle.prototype._steer});
({trafficSub,mlCars,hcsEmit,fxEmit,mlvDraw,raceCars,drawWorldCar,mlCoat,envNow,carLights,camMats,sasNear}=O);R.render=O.render;R.probePass=O.probePass;
/* ---------- small sums ---------- */
const add=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],
  cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],len=a=>Math.hypot(...a),nrm=a=>{const l=len(a)||1;return [a[0]/l,a[1]/l,a[2]/l];},
  mix=(a,b,t)=>Array.isArray(a)?a.map((v,i)=>v+(b[i]-v)*t):a+(b-a)*t,cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t);},s5=u=>{u=cl(u);return u*u*u*(u*(6*u-15)+10);},
  wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),
  noise=(t,k=0)=>Math.sin(t*1.7+k*7.1)*.5+Math.sin(t*2.9+k*3.7+1.3)*.3+Math.sin(t*5.3+k*1.9+4.1)*.2;
const qm=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]],
  qa=(ax,a)=>{const s=Math.sin(a/2);return [ax[0]*s,ax[1]*s,ax[2]*s,Math.cos(a/2)];},
  qE=(y,p,r)=>qm(qm(qa([0,1,0],y),qa([0,0,1],p)),qa([1,0,0],r)),
  slerp=(a,b,t)=>{let d=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3],k=1;if(d<0){d=-d;k=-1;}let u,v;if(d>.9995){u=1-t;v=t;}else{const o=Math.acos(d),so=Math.sin(o);u=Math.sin((1-t)*o)/so;v=Math.sin(t*o)/so;}v*=k;const q=[0,1,2,3].map(i=>a[i]*u+b[i]*v),l=Math.hypot(...q);return q.map(x=>x/l);};
const yawOf=M=>Math.atan2(-M[6],M[0]);
Object.assign(K,{add,sub,dot,cross,len,nrm,mix,cl,ss,s5,wrap,noise,qE,yawOf});
const Go={y:0,n:[0,1,0],surf:''};
K.gy=(x,z)=>{RANCH.world.groundAt(x,z,Go);return Go.y;};
K.water=(x,z)=>{const w=mlWL(x,z);return w>-90?w+MLS.h0:-1e9;};

/* ---------- the set: nothing on the screen but the picture, nothing that runs by itself ---------- */
if(first){
mltSand();__mlr.testClear();MLR.off=true;
R.timer=null;RESO.enabled=false;R.Q.maxScale=2;RESO.max=2;R.resize(PIC.w,PIC.h,K.scale||1);if(HCSELF.b)hcTuneSet(0);HCSELF.k=1;GFXW.said=true;
CAMSET.jump=false;CAMSET.dir=false;CAMSET.slow=false;DEVW.view='far';DEVW.hud='off';TEX.t0=-10;
APP.photo=true;drawHud=()=>{};hudUpload=()=>{};say=()=>{};buzz=()=>{};hcLap=()=>{};HCSLO.cls=true;C2.lane=false;APP.cam=0;APP.traffic=false;APP.police=false;APP.level='real';APP.bigMap=false;
GAME.msgs.length=0;GAME.hold=true;frame=()=>{};
rcCushion=()=>{};mlDeep=()=>1;RANCH.world.colliders=null;mlUploadCap=1e9;
WORLD.forceLocal=true;try{workerDown();}catch(e){}WORLD.rush=1e9;
{const s=document.createElement('style');s.textContent='body>*:not(canvas):not(#stage){visibility:hidden!important}';document.head.appendChild(s);}
/* the big spray gets room for a pack of five */
hcsInit&&!HCS.N&&hcsInit();HCS.N=9000;HCS.P=new Float32Array(9000*18);HCS.B=new Float32Array(9000*12);HCS.n=0;HCS_RATE=1;
}

/* ---------- more trucks: own springs, tracks, spray, mud ---------- */
K.list=[];
const TS=trafficSub;trafficSub=function(dt){TS(dt);for(const o of K.list)o.step(dt,o.inp);};
const MC=mlCars;mlCars=function(dt,t){MC(dt,t);const k=[MLS.wd,MLS.buoy,MLS.plough,MLS.res,GAME.dirt];for(const o of K.list)mlStepCar(dt,o);[MLS.wd,MLS.buoy,MLS.plough,MLS.res,GAME.dirt]=k;};
const HE=hcsEmit,FE=fxEmit,sv=q=>({air:q.air,vy:q.vy,lastC:q.lastC});
hcsEmit=function(dt,t){HE(dt,t);if(t!==GAME.car)return;const k=sv(HCS);for(const o of K.list){Object.assign(HCS,o._hs||{air:0,vy:0,lastC:null});HE(dt,o);o._hs=sv(HCS);}Object.assign(HCS,k);};
fxEmit=function(dt,t){FE(dt,t);if(t===GAME.car)for(const o of K.list)FE(dt,o);};
const VD=mlvDraw;mlvDraw=function(eye){let n=VD(eye);for(const o of K.list)if(mlrSeen(o.p,5))n+=drawWorldCar(o,o.fx||null,0,false,false)||0;return n;};
const RCS=raceCars;raceCars=function(){return K.list.length?RCS().concat(K.list):RCS();};
const DW=drawWorldCar;drawWorldCar=function(t,v,d,far,dep){return DW(t,v,d,dep&&ML_PLAY(t)?false:far,dep);};
const C0=mlCoat;mlCoat=function(t){if(t===GAME.car)return C0(t);return t.__coat||(t.__coat={q:Array.from({length:4},()=>new Float32Array([.05,0,0,.15])),tread:new Float32Array(4).fill(.1),wet:new Float32Array(4),time:0});};
K.make=(id,look)=>{const i=mlSuvIdx(id),car=BUILDS[i].car,o=makeCar(i,RANCH.world,simOpts(),plusK(car),plusG(car));o.setAssists('real');devFit(o);truck(i);hcLow(i);if(!RECENT.includes(BUILDS[i].id))RECENT.push(BUILDS[i].id);
  o.build=Object.assign({},o.build,look);o.pt.st='run';o.pt.we=o.pt.e.idle*TAU/60;o.inp={steer:0,thr:0,brk:0,hb:0,park:true};return o;};
K.paint=(t,look)=>{t.build=Object.assign({},t.build,look);};

/* ---------- THE STUNT DRIVER ----------
   A truck follows path(s) -> [x,z] to the centimetre, and points where it is going plus slip(s) (a drift: + is nose
   left of the way it moves). Its height, its lean and its springs are still the game's own, so it bounces, squats and
   throws dirt like the real thing. air:[{a,b,...}] is a flight from s=a to s=b: a true thrown-ball arc from wherever
   it left the ground to wherever it comes down, with whole turns on the way (roll, flip, spin), wheels down at b. */
class Stunt{
  constructor(d){Object.assign(this,{slip:0,spin:0,brake:0,air:[]},d);this.s=0;this.fl=null;}
  f(k,s){const v=this[k];return typeof v==='function'?v(s):v;}
  at(s){const h=1/480,A=this.path(s-h),B=this.path(s+h),P=this.path(s),vx=(B[0]-A[0])/(2*h),vz=(B[1]-A[1])/(2*h),v=Math.hypot(vx,vz);let y;
    if(this.face!==undefined)y=this.f('face',s);else{if(v>.15)this._y=Math.atan2(-vz,vx);y=(this._y??0)+this.f('slip',s);}return {x:P[0],z:P[1],vx,vz,v,yaw:y};}
  /* the flight, once it has begun: where and how at s */
  begin(t,a){const e=this.at(a.b),n=[0,1,0];K.gy(e.x,e.z);const g=Go.y;n[0]=Go.n[0];n[1]=Go.n[1];n[2]=Go.n[2];
    const w=K.water(e.x,e.z),yl=Math.max(g,w>g?w-.25:-1e9)+t.c.hcg+(t.c.R>.44?.15:.12)+(a.dy||0),f=[Math.cos(e.yaw),0,-Math.sin(e.yaw)],F=nrm(sub(f,[n[0]*dot(f,n),n[1]*dot(f,n),n[2]*dot(f,n)])),
      pitch=Math.asin(cl(F[1],-1,1))+(a.nose1??.05),Rr=[Math.sin(e.yaw),0,Math.cos(e.yaw)],roll=-Math.asin(cl(-(n[0]*Rr[0]+n[2]*Rr[2]),-1,1))*-1;
    return {a,y0:t.p[1],y1:yl,q0:[...t.q],yaw0:yawOf(t.M),yaw1:e.yaw,q1:qE(e.yaw,pitch,roll),T:a.b-a.a,g:a.g||9.81};}
  pose(s){const L=this.fl,a=L.a,u=cl((s-a.a)/L.T),h=s-a.a,P=this.path(s),y=L.y0+(L.y1-L.y0)*u+.5*L.g*h*(L.T-h),e=a.even?u:s5(u),t0=a.hold||0,r=a.even?u:s5(cl((u-t0)/(1-t0-(a.done||0))));
    let q=slerp(L.q0,L.q1,e);if(a.spin)q=qm(qa([0,1,0],TAU_*a.spin*r),q);if(a.flip||a.nose)q=qm(q,qa([0,0,1],TAU_*(a.flip||0)*r+(a.nose||0)*Math.sin(Math.PI*u)));if(a.roll||a.lean)q=qm(q,qa([1,0,0],TAU_*(a.roll||0)*r+(a.lean||0)*Math.sin(Math.PI*u)));
    return {p:[P[0],y,P[1]],q};}
}
K.Stunt=Stunt;
const turnTo=(t,yaw)=>{const h=wrap(yaw-yawOf(t.M))/2,S=Math.sin(h),C=Math.cos(h),q=t.q,x=q[0],y=q[1],z=q[2],w=q[3];q[0]=C*x+S*z;q[1]=C*y+S*w;q[2]=C*z-S*x;q[3]=C*w-S*y;qToM(t.M,q);};
const VP=Vehicle.prototype;
VP.step0=O.step;
VP.step=function(dt,inp){const F=this.film;if(!F)return this.step0(dt,inp);
  const s=F.s,a=F.air.find(q=>s>=q.a-1e-6&&s<q.b-1e-6);
  if(a){ /* flying */
    if(!F.fl||F.fl.a!==a)F.fl=F.begin(this,a);
    const A=F.pose(s),B=F.pose(s+dt),v=[0,1,2].map(k=>(B.p[k]-A.p[k])/dt),d=qm(B.q,[-A.q[0],-A.q[1],-A.q[2],A.q[3]]),k=d[3]<0?-2/dt:2/dt,w=[d[0]*k,d[1]*k,d[2]*k];
    const put=q=>{this.p.set(q.p);this.q.set(q.q);this.v.set(v);this.w.set(w);qToM(this.M,this.q);};
    put(A);this.step0(dt,{steer:0,thr:.3,brk:0,hb:0});put(B);
    if(s+dt>=a.b-1e-6){this.v[1]=Math.max(this.v[1],-(a.hard||7));this.w.fill(0);F.fl=null;F.tl=a.b;}
    const c=F.at(s);this.steer+=(0-this.steer)*Math.min(1,dt*6);this._spin(F,c,s,dt,1);
  }else{ /* on the ground, or hopping over it */
    const set=(q,yr)=>{this.p[0]=q.x;this.p[2]=q.z;this.v[0]=q.vx;this.v[2]=q.vz;turnTo(this,q.yaw);this.w[1]=yr;};
    const c=F.at(s),e=F.at(s+dt),yr=wrap(e.yaw-c.yaw)/dt;set(c,yr);
    if(F.lift){const L=F.lift(s,this);if(L)this.v[1]+=L*dt;}
    else{ /* it holds the ground: small hops are its own, big ones and the bounce after a landing are pulled down (hug:0 turns this off) */
      const u=F.hug===undefined?1:F.f('hug',s),g=K.gy(c.x,c.z),h=this.p[1]-this.c.hcg-g;if(h>.25)this.v[1]-=cl((h-.25)*60,0,45)*u*dt;
      if(F.tl!==undefined&&s-F.tl<.5){const r=this.v[1]-(K.gy(e.x,e.z)-g)/dt;if(r>.5)this.v[1]-=(r-.5)*Math.min(1,dt*22)*u;}}
    const b=F.f('slip',s);let st=F.steer!==undefined?F.f('steer',s):cl(b-(yr*2.89/Math.max(c.v,3))*(c.v>1?1:0),-.6,.6);this._fs=this._fs===undefined?st:this._fs+cl(st-this._fs,-3.2*dt,3.2*dt);
    this.step0(dt,{steer:0,thr:.35,brk:0,hb:0});set(e,yr);this._spin(F,c,s,dt,0);}
  this.brkIn=F.f('brake',s)?1:0;F.s=s+dt;};
/* the wheels turn with the ground, and the driven ones as much faster as spin(s) says (metres a second) */
VP._spin=function(F,c,s,dt,air){const x=F.f('spin',s),b=F.f('slip',s)||0,v=c.v*Math.cos(b)*(F.back?-1:1);for(const h of this.wheels){const W=(v+(h.front?x*.55:x))/h.R,n=h.w+cl(W-h.w,-dt*400,dt*400);h.ang+=(n-h.w)*dt;h.w=n;}};
VP._steer=function(dt,q,vb,wb){return this.film?(this._fs||0):O._steer.call(this,dt,q,vb,wb);};
/* every scene begins with a clean memory. The game remembers how deep each tyre sank, how far it has turned, the ripples on the water and the
   spray that hangs in the air; without this the same scene drives a centimetre differently every time, and the pieces of a long scene don't meet */
const NEW={},prim=v=>v===null||typeof v!=='object'&&typeof v!=='function',copy=(a,b,keep)=>{for(const k of new Set([...Object.keys(a),...Object.keys(b)]))if(prim(a[k])&&prim(b[k])&&!Object.is(a[k],b[k])&&!(keep&&keep.test(k)))a[k]=b[k];};
K.fresh=cars=>{
  for(const t of cars){const id=t.build.id;if(!NEW[id]){const i=BUILDS.findIndex(b=>b.id===id),c=BUILDS[i].car;NEW[id]=makeCar(i,RANCH.world,simOpts(),plusK(c),plusG(c));}
    const o=NEW[id];t.wheels.forEach((w,i)=>copy(w,o.wheels[i],/^__/));copy(t.pt,o.pt);copy(t.TY,o.TY);for(const k of ['speed','vf','beta','thrIn','brkIn','hcPl','mlStall','assistTorque'])t[k]=o[k];t.mlRingT=0;}
  MLS.clock=100;if(MLS.fill)MLS.fill.clear();MLWK.t=MLWK.dripT=-9;MLWK.n=MLWK.dripK=0;MLWK.lv=-99;for(const q of MLWK.R)Object.assign(q,{x:0,z:0,k:0,on:false,seen:-9,qt:-9,filmTime:undefined,filmBeat:0,spT:undefined});
  Object.assign(MLRP,{lvl:'',on:false,flip:0,film:undefined,pk:0,lastClock:undefined,lv:-99});MLRP.ph.fill(0);Object.assign(HCS,{k:0,tk:0,nd:0,area:0});HCS.was.fill(1);
  if(typeof HCplume!=='undefined'){Object.assign(HCplume,{age:0,acc:0,peak:0,active:false,dirty:true});for(const k of ['f','tmp','wet','rgba'])if(HCplume[k])HCplume[k].fill(0);}};
/* put a truck down at the start of its path, on its springs, already rolling */
const start=(t,F,s)=>{t.film=null;F.s=s;F.fl=null;const c=F.at(s),y=K.gy(c.x,c.z);t.p.set([c.x,y+t.c.hcg+.02,c.z]);t.q.set(qE(c.yaw,0,0));qToM(t.M,t.q);
  /* lay it on the slope */
  K.gy(c.x,c.z);const n=Go.n.slice(),f=[Math.cos(c.yaw),0,-Math.sin(c.yaw)],r=[Math.sin(c.yaw),0,Math.cos(c.yaw)];t.q.set(qE(c.yaw,-Math.asin(cl(dot(n,f),-1,1)),Math.asin(cl(dot(n,r),-1,1))));qToM(t.M,t.q);
  t.v.set([c.vx,0,c.vz]);t.w.fill(0);for(const w of t.wheels){w.xs=undefined;w.xd=0;w.ta7=0;w.FyB=0;w.jk=0;w.arb7=0;w.contact=false;w.dig=0;w.hcIm=0;w.hcWt=0;w.w=c.v/w.R;}
  t.steer=0;t._fs=undefined;t.air=false;t.airT=0;t.rev=false;t.revT=0;const pt=t.pt;pt.rev=false;pt.hold=false;pt.st='run';pt.gear=Math.min(pt.e.nG,c.v>30?4:c.v>18?3:c.v>9?2:1);t.drawPrev=null;t.mlDrowned=t.mlWet=t.mlFlood=0;t._hs=null;t.film=F;};
/* a truck that is drawn a little further on than its last whole step, so slow motion glides */
const ahead=(t,e)=>{const k={p:[...t.p],q:[...t.q],a:t.wheels.map(w=>w.ang)},F=t.film;if(K.moment)for(const w of t.wheels)w.ang+=w.w*e;if(F&&F.fl){const P=F.pose(F.s+e);t.p.set(P.p);t.q.set(P.q);}else{for(let i=0;i<3;i++)t.p[i]+=t.v[i]*e;const w=t.w,h=qa(nrm([...w]),len([...w])*e);t.q.set(qm(h,[...t.q]));}qToM(t.M,t.q);return k;},back=(t,k)=>{t.p.set(k.p);t.q.set(k.q);t.wheels.forEach((w,i)=>{w.ang=k.a[i];});qToM(t.M,t.q);};
/* fn(t) as the truck will be drawn, not as it was at the last whole step */
K.asDrawn=(t,fn)=>{const k=ahead(t,Math.max(0,Math.min(DT_,GAME.acc))),r=fn(t);back(t,k);return r;};

/* ---------- skies ---------- */
const AIR={fog:1,amb:1,key:1};Object.defineProperty(DYB,'air',{get(){return AIR;},configurable:true});
const sunAt=(az,el)=>[Math.cos(el)*Math.cos(az),Math.sin(el),-Math.cos(el)*Math.sin(az)];K.sunAt=sunAt;   /* az as yaw: 0 east, + toward north */
K.LOOKS={};
K.look=(o)=>{const b=typeof o==='string'?K.LOOKS[o]:o,B=b.like?Object.assign({},K.LOOKS[b.like]||TOD[b.like],b):b,base=TOD[B.base||'golden'];APP.tod=(B.night??base.night)>.5?'night':'golden';Object.assign(SKY,base,B);if(B.sunDir)SKY.sun=nrm(sunAt(...B.sunDir));SKY.draw=0;Object.assign(AIR,{fog:1,amb:1,key:1},B.air||{});
  APP.lights=!!B.lamps;WX.w=B.wx||0;WX.wet=B.wet||0;if(WX.w>.5||B.rain)rainInit();window.__rain=B.rain;Object.assign(LOOK,{sat:1,con:1,key:1,haze:1,hl:1,dust:1,rain:1,sun:1,moon:1,bloom:1,stars:1,beam:1},B.LOOK||{});R.probeFilled=0;K.L=B;};
K.flash=0;K.expo=1;K.lampK=1;
R.Q.fogSteps=56;R.Q.ssr=140;   /* light in the air and mirrors: fine steps, no dots */
{const e0=envNow;envNow=function(){const E=e0(),f=K.flash||0;if(window.__rain!=null){E.rain=window.__rain;E.wet=Math.max(E.wet,Math.min(1,window.__rain*1.2));E.puddles=E.wet;}
  if(f){const c=[.72,.82,1];E.ambUp=E.ambUp.map((v,i)=>v+f*1.5*c[i]);E.skyZen=E.skyZen.map((v,i)=>v+f*.7*c[i]);E.skyHor=E.skyHor.map((v,i)=>v+f*1.2*c[i]);E.sunCol=E.sunCol.map((v,i)=>v+f*2.5*c[i]);}
  E.expoBias*=Math.max(.002,K.expo);if(K.env)K.env(E);return E;};}
/* lamps: the roof pods really light the road, on every truck; and any lamp a shot asks for */
{const c0=carLights;carLights=function(t,L){const keep=APP.lights;APP.lights=keep&&!t.dark;c0(t,L);if(L.headlights)L.headlights.col=L.headlights.col.map(v=>v*K.lampK);APP.lights=keep;
  if(keep)for(const o of [t,...K.list]){if(o.dark||L.dyn.length>=13)continue;const M=o.M,x=-.13-o.cg[0],y=2.2-o.cg[1],k=(K.L.pods??1)*K.lampK*(o.lampK??1);if(k>.01)L.dyn.push({pos:[0,1,2].map(a=>o.p[a]-RO[a]+M[a*3]*x+M[a*3+1]*y),r:60,col:[620*k,570*k,500*k],type:1,dir:nrm([M[0]-M[1]*.12,M[3]-M[4]*.12,M[6]-M[7]*.12]),cosO:Math.cos(.5)});}
  for(const q of K.lamps||[])if(L.dyn.length<16)L.dyn.push(Object.assign({},q,{pos:[q.p[0]-RO[0],q.p[1]-RO[1],q.p[2]-RO[2]]}));};}

/* ---------- the renderer: roll, near things, every shadow every picture, clean cuts ---------- */
{const m0=camMats,n0=sasNear;camMats=(c,a)=>{const q=window.__cam;if(q&&q.up)c.up=q.up.slice();return m0(c,a);};sasNear=()=>K.near||n0();}
{const r0=R.render.bind(R),pp=R.probePass.bind(R);let was=0;   /* wet ground mirrors a box of six small pictures, one redrawn each time: after a cut, and while lightning changes the light, all six, or the box's edges show */
 R.probePass=S=>{const f=K.flash||0,all=S.cut||Math.abs(f-was)>.004;was=f;if(all){R.probeFace=0;for(let i=0;i<6;i++)pp(S);}else pp(S);};
 R.render=S=>{S.hud=null;S.after=null;S.led=null;S.shutter=K.shutter??.5;R.shadowAll=true;if(S.cut)R.hasPrev=false;return r0(S);};}
K.settle=eye=>{let n=0;do{worldUpdate(eye,GAME.car);n++;}while(WORLD.st.queue&&n<4000);if(RANGE.todo)for(const q of RANGE.todo.splice(0))rangeAdd(q,WG.genRange(q.tx,q.tz,q.low));if(typeof rcLifePrepare==='function')for(let i=0;i<70;i++)try{rcLifePrepare(eye);}catch(e){break;}return n;};

/* no plant in front of the lens: a shot can keep circles free of them, clear:[[x,z,radius],...] */
rcLifePlot=function(i,j){const q=O.rcLifePlot(i,j),C=K.clear||[],R=(K.road||[]).filter(c=>c[0]>i*16-3&&c[0]<i*16+19&&c[1]>j*16-3&&c[1]<j*16+19);if(!C.length&&!R.length)return q;const d=q.d,o=[];
  for(let k=0;k<d.length;k+=10){const x=d[k],z=d[k+2],kind=d[k+5];if(!C.some(c=>Math.hypot(x-c[0],z-c[1])<c[2])&&(kind===0||kind===5||kind===6||!R.some(c=>Math.hypot(x-c[0],z-c[1])<1.9)))for(let n=0;n<10;n++)o.push(d[k+n]);}q.d=new Float32Array(o);return q;};
/* the same for the reeds and grasses on the water's edge, which the game keeps in a list of their own */
{const v0=O.mlVergePlot||(O.mlVergePlot=mlVergePlot);mlVergePlot=function(i,j,key){const q=v0(i,j,key),C=K.clear||[];if(!C.length)return q;const d=q.d,o=[];for(let k=0;k<d.length;k+=12)if(!C.some(c=>Math.hypot(d[k]-c[0],d[k+2]-c[1])<c[2]))for(let n=0;n<12;n++)o.push(d[k+n]);q.d=new Float32Array(o);return q;};}
/* nor under a truck: where each one drives (not where it flies), bushes and yuccas are taken away; grass may stay */
const road=(S,list)=>{const o=[],s0=clock(S,S.a)-.8,s1=clock(S,S.b)+.1;for(const d of list){const F=new Stunt(d);for(let s=s0;s<s1;s+=.04){if(F.air.some(a=>s>a.a+.2&&s<a.b-.12))continue;const p=F.path(s),l=o[o.length-1];if(!l||Math.hypot(p[0]-l[0],p[1]-l[1])>.8)o.push([p[0],p[1]]);}}return o;};

/* ---------- bursts, splashes, dirt ---------- */
const RND=()=>Math.random();
/* a shot may throw a little dust in every picture; the slow camera asks many times a picture, and only the first time counts */
const enough=()=>K.moment&&K.moment.i>0&&!K.inOnce;
K.burst=(x,y,z,o={})=>{if(enough())return;const k=o.kind||4,c=o.col||HCS_COL.sand,v=o.v||[0,0,0],sp=o.speed||6,up=o.up||5;for(let i=0;i<(o.n||300);i++){const a=RND()*6.283,b=RND(),r=(o.r||.4)*Math.sqrt(RND());
  hcsAdd(x+Math.cos(a)*r,y+.05,z+Math.sin(a)*r,v[0]*.35+Math.cos(a)*sp*(.4+.8*b),up*(.35+.9*RND()),v[2]*.35+Math.sin(a)*sp*(.4+.8*b),(o.life||1.1)*(.6+.8*RND()),(o.size||.13)*(.7+.6*RND()),o.grow||1.3,o.alpha||.78,k,c,k===4?1.3:k===5?.55:.35,y-.1);}};
K.land=(t,o={})=>{for(const w of t.wheels)K.burst(w.cp[0],w.cp[1],w.cp[2],Object.assign({n:260,speed:7,up:6,v:[...t.v]},o));};
K.splash=(t,k=1)=>{const y=K.water(t.p[0],t.p[2]);if(y<-1e8)return;const q=MLWK.R[4],l=Math.hypot(t.v[0],t.v[2])||1;q.spT=-9;q.x=t.p[0];q.z=t.p[2];q.ux=t.v[0]/l;q.uz=t.v[2]/l;q.w0=1;mlWkSplash(q,22*k,y,2);mlRpPoke(t.p[0],t.p[2],1.4*k);K.burst(t.p[0],y,t.p[2],{kind:5,col:hcsWater(t.p[0],t.p[2]),n:900*k|0,speed:8,up:9*k,v:[...t.v],r:1.4});};
K.dust=(x,y,z,n=14,o={})=>{if(enough())return;const c=o.col||[.55,.42,.3];for(let i=0;i<n;i++)fxAdd('dust',[x+(RND()-.5)*(o.r||2),y+.2,z+(RND()-.5)*(o.r||2)],[(RND()-.5)*3+(o.v?o.v[0]*.2:0),.6+RND()*1.6,(RND()-.5)*3+(o.v?o.v[2]*.2:0)],(o.size||.5)*(.7+.6*RND()),(o.life||2.4)*(.6+.7*RND()),c);};
K.dirt=(t,m=[.04,.02,.08,.12],tread=.3,wet=.1)=>{const C=mlCoat(t);for(const q of C.q)q.set(m);C.tread.fill(tread);C.wet.fill(wet);};
K.flame=(t,k)=>{if(t===GAME.car){GAME.voice.flame=k;GAME.voice.flameL=1.5;}else t.fx={flame:k,flameL:1.5};};

/* ---------- one shot ---------- */
const seed=a=>{Math.random=()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};ML_WD=2463534242;ML_DICE=12345;};
const speedAt=(S,T)=>{const w=S.warp;if(!w)return 1;if(typeof w==='number')return w;if(T<=w[0][0])return w[0][1];for(let i=1;i<w.length;i++)if(T<w[i][0])return mix(w[i-1][1],w[i][1],ss(w[i-1][0],w[i][0],T));return w[w.length-1][1];};
/* the stunt clock at film time T: 0 at S.key, running at the shot's speed on either side */
const clock=(S,T)=>{const n=Math.max(1,Math.ceil(Math.abs(T-S.key)*240)),h=(T-S.key)/n;let a=0;for(let i=0;i<n;i++)a+=speedAt(S,S.key+(i+.5)*h)*h;return a;};
K.clock=clock;K.speedAt=speedAt;
K.pre=(dt)=>{for(let k=dt;k>1e-9;){const h=Math.min(k,.045);K.hs=h;step(h);k-=h;}};
/* and what grows round the lens. The game sows it square by square, a few in every picture, so without this yuccas and shrubs pop up during the first second of a scene */
K.plants=eye=>{if(typeof rcLifePrepare!=='function')return 0;const c={eye,VPw:new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1])};let n=0,m;do{m=RCLIFE.made;rcLifePrepare(c);n++;}while(RCLIFE.made>m&&n<900);return n;};

K.begin=(S,T0)=>{K.shot=S;if(typeof mlUploadCap!=='undefined')mlUploadCap=K.dry?4:1e9;   /* the fine ground round the truck comes all at once, not square by square while we look */
  K.moment=K.was=null;K.lastT=undefined;if(K.rib)K.rib.clear();K.near=S.near||0;K.shutter=S.shutter;K.flash=0;K.expo=1;K.lampK=1;K.lamps=[];K.env=null;K.done={};seed(S.seed||7);
  K.look(S.look);APP.t=100+T0;const list=S.trucks(K,S);GAME.car.film=null;for(const o of K.A)if(o)o.film=null;
  K.list=[];const cars=list.map((d,i)=>{const t=i?K.A[i]:GAME.car;if(i)K.list.push(t);t.dark=!!d.dark;t.lampK=1;t.fx=null;K.paint(t,d.paint?{paint:d.paint,rim:d.rim||'#121214',clad:d.clad||'#0d0d0f'}:K.PAINT[i]);return t;});
  const pre=S.pre??2,warm=S.warm??9,s0=clock(S,T0-warm/30)-pre;K.F=list.map(d=>new Stunt(d));
  const c=K.F[0].at(s0);placeCar(c.x,c.z,c.yaw);WORLD.rush=1e9;MLR.off=true;mlRake();MLS.wc=[NaN,NaN];/* all the fine ground anew: after a rake the game itself only brings back the squares that had tracks */FX.length=0;HCS.n=0;HCS.air=0;HCS.vy=0;HCS.lastC=null;MLWK.fx.length=0;GAME.voice.flame=0;HCdive.drops=0;
  K.clear=S.clear||null;K.road=road(S,list);for(const q of RCLIFE.plots.values())rcSolidDrop(q);RCLIFE.plots.clear();if(K.clear||K.wasClear)MLVERGE.plots.clear();K.wasClear=!!K.clear;
  const E=K.F[0].at(clock(S,T0));if(!K.dry)K.settle([E.x,K.gy(E.x,E.z)+3,E.z]);
  window.mlFirm=S.firm||0;K.fresh(cars);
  cars.forEach((t,i)=>{K.dirt(t,...(list[i].dirt||S.dirt||[]));start(t,K.F[i],s0);if(S.turn&&!i)t.wheels.forEach((w,j)=>{w.ang=S.turn[j]||0;});});GAME.acc=0;K.s=s0;K.cs={};K.T=T0-warm/30;S.init&&S.init(K);
  /* drive in: dust in the air, springs settled, nothing drawn */
  const n=Math.max(1,Math.round(pre*60));for(let i=0;i<n;i++){const h=pre/n;APP.t+=h;step(h);K.s+=h;S.each&&S.each(K,K.s,0);if(S.cam&&i>n-90)S.cam(K,K.T,K.s,h);}
  viewCut();CAM.cut=true;R.hasPrev=false;R.resetTAA=true;TLIST.forEach(L=>L.k.fill(NaN));for(const t of cars)t.drawPrev=null;
  K.N=warm;K.first=true;return {warm,s:K.s};};
/* something that must happen once, the first time the stunt clock passes a */
K.once=(id,a,s,fn)=>{if(s>=a&&!K.done[id]){K.done[id]=1;if(s-a<.2){K.inOnce=true;fn();K.inOnce=false;}}};
/* the picture at film time T (they must be asked for in order) */
K.picture=(T,dt=1/30)=>{const S=K.shot,s1=clock(S,T),h=Math.max(0,s1-K.s);APP.t+=h;K.pre(h);K.s=s1;K.T=T;[GAME.car,...K.list].forEach((t,i)=>K.dirt(t,...(K.F[i].dirt||S.dirt||[])));const V=GAME.voice;V.flame=Math.max(0,V.flame-dt*7);for(const o of K.list)if(o.fx)o.fx.flame=Math.max(0,o.fx.flame-dt*7);
  S.each&&S.each(K,s1,T);const cars=[GAME.car,...K.list],e=GAME.acc,keep=cars.map(t=>ahead(t,Math.max(0,Math.min(DT_,e))));
  const C=S.cam(K,T,s1,dt);let eye=C.eye.slice(),f=C.fwd||nrm(sub(C.at,eye));if(!C.free){const g=K.gy(eye[0],eye[2]),w=K.water(eye[0],eye[2]);eye[1]=Math.max(eye[1],g+.28,w>g?w+.22:-1e9);if(C.at)f=nrm(sub(C.at,eye));}
  const r=nrm(cross(f,[0,1,0])),u=cross(r,f),q=C.roll||0,up=C.up?nrm(add(C.up,f,-dot(C.up,f))):[0,1,2].map(i=>u[i]*Math.cos(q)+r[i]*Math.sin(q));
  if(K.moment){const L=K.lensAt({eye,f,up,fov:C.fov||.9},T,s1);eye=L.eye;f=L.f;}   /* the slow camera looks through another spot of the lens every moment */
  window.__cam={eye,fwd:f,up,fov:C.fov||.9};
  K.C={eye,f,r:C.up?cross(f,up):r,u:up,fov:C.fov||.9};if(K.dry){cars.forEach((t,i)=>back(t,keep[i]));return s1;}
  if(K.first){K.settle(eye);K.plants(eye);K.first=false;for(const t of cars)t.drawPrev=null;}
  CAM.shake=0;render(dt);cars.forEach((t,i)=>back(t,keep[i]));return s1;};
K.grab=(T,q=.96)=>{K.picture(T);return R.canvas.toDataURL('image/jpeg',q);};

/* a rehearsal: drive the shot without painting it, and say what went wrong */
K.rehearse=(S,fps=30)=>{K.dry=true;const N0=Math.ceil(S.a*fps-1e-6),N1=Math.ceil(S.b*fps-1e-6),r=K.begin(S,N0/fps),o={id:S.id,n:N1-N0,bad:[]},say=(k,v)=>{if(!o.bad.some(b=>b[0]===k))o.bad.push([k,v]);};let first=null,vis=0,near=1e9,far=0,sizes=[];
  for(let i=N0-r.warm;i<N1;i++){const T=i/fps;K.picture(T);const cars=[GAME.car,...K.list],C=K.C;cars.forEach((t,j)=>{const g=K.gy(t.p[0],t.p[2]),F=t.film,fly=F.air.some(q=>F.s>=q.a&&F.s<q.b);if(fly&&t.p[1]-g<.55)say('flies through the ground '+j,[+F.s.toFixed(2),+(t.p[1]-g).toFixed(2)]);if(!fly&&t.M[4]<.6)say('tips over '+j,[+F.s.toFixed(2),+t.M[4].toFixed(2)]);if(!fly&&t.p[1]-g>4)say('thrown up '+j,[+F.s.toFixed(2),+(t.p[1]-g).toFixed(1)]);if(![...t.p].every(Number.isFinite))say('lost '+j,F.s);});
    if(i<N0)continue;const t=cars[0],d=sub(t.p,C.eye),z=dot(d,C.f),x=dot(d,C.r)/z,y=dot(d,C.u)/z,h=Math.tan(C.fov/2),w=h*(R.canvas.width/R.canvas.height),dist=len(d);near=Math.min(near,...cars.map(q=>len(sub(q.p,C.eye))));far=Math.max(far,dist);
    const on=z>0&&Math.abs(x)<w&&Math.abs(y)<h;let clear=1;for(let k=1;k<12;k++){const q=add(C.eye,d,k/12);if(K.gy(q[0],q[2])>q[1]+.1){clear=0;break;}}if(on&&clear)vis++;sizes.push(+(2.0/dist/h/2).toFixed(2));if(!clear)say('ground in the way',+K.s.toFixed(2));}
  K.dry=false;o.seen=+(vis/o.n).toFixed(2);o.near=+near.toFixed(1);o.far=+far.toFixed(1);o.size=[sizes[0],sizes[sizes.length>>1],sizes[sizes.length-1]];return o;};

/* ---------- cameras. Each returns {eye,at,fov,roll}; T film seconds, s stunt seconds ---------- */
const car=i=>i?K.A[i]:GAME.car;K.car=car;
/* the way a truck is going, smoothed: a frame that doesn't shake with the springs */
K.ride=(i,dt,k=5)=>{const t=car(i),id='r'+i,F=t.film,c=F.at(F.s),v=c.v>.3?Math.atan2(-c.vz,c.vx):c.yaw;let q=K.cs[id];const y=t.p[1];if(!q)q=K.cs[id]={y,yaw:v,vy:0};q.yaw+=wrap(v-q.yaw)*(1-Math.exp(-dt*k*1.4));{const vy=dt>0?cl((y-(q.y0??y))/dt,-30,30):0;q.vy+=(vy-q.vy)*(1-Math.exp(-dt*6));q.y0=y;}q.y+=(y+q.vy/k-q.y)*(1-Math.exp(-dt*k));return {p:[t.p[0],q.y,t.p[2]],f:[Math.cos(q.yaw),0,-Math.sin(q.yaw)],r:[Math.sin(q.yaw),0,Math.cos(q.yaw)],yaw:q.yaw,v:c.v,y};};
/* fixed to the way it goes: o [ahead, right, up], a the same for where it looks */
K.track=(o,a,fov,opt={})=>(K,T,s,dt)=>{const g=x=>typeof x==='function'?x(T,s):x,q=K.ride(opt.car||0,dt||1/30,opt.k||5),O=g(o),A=g(a),h=(opt.hand??.05),P=v=>[q.p[0]+q.f[0]*v[0]+q.r[0]*v[1],q.p[1]+v[2],q.p[2]+q.f[2]*v[0]+q.r[2]*v[1]];const e=P(O),l=P(A);
  return {eye:[e[0]+noise(T,1)*h,e[1]+noise(T,2)*h*.7,e[2]+noise(T,3)*h],at:[l[0]+noise(T*.8,4)*h,l[1]+noise(T*.8,5)*h+(K.thump(T)*(opt.thump??.05)),l[2]],fov:g(fov),roll:(opt.roll?g(opt.roll):0)+noise(T*.6,6)*h*.12};};
/* standing somewhere (world), following a truck with a long or a wide lens */
K.stand=(eye,fov,opt={})=>(K,T,s,dt)=>{const g=x=>typeof x==='function'?x(T,s):x,E=g(eye).slice();if(opt.gnd!==false)E[1]+=K.gy(E[0],E[2]);const t=car(opt.car||0),k=1-Math.exp(-(dt||1/30)*(opt.k||9)),a=opt.at?g(opt.at):[t.p[0],t.p[1]+(opt.up??.2),t.p[2]];let q=K.cs.st;if(!q)q=K.cs.st=a.slice();for(let i=0;i<3;i++)q[i]+=(a[i]-q[i])*k;const h=opt.hand??.04;
  return {eye:[E[0]+noise(T,1)*h,E[1]+noise(T,2)*h,E[2]+noise(T,3)*h],at:[q[0]+noise(T*.8,4)*h,q[1]+noise(T*.8,5)*h+K.thump(T)*(opt.thump??.05),q[2]],fov:g(fov),roll:(opt.roll?g(opt.roll):0),free:opt.free};};
/* bolted to the body: o, a in the truck's own frame from its middle [ahead, up, right] */
K.bolt=(o,a,fov,opt={})=>(K,T,s,dt)=>{const g=x=>typeof x==='function'?x(T,s):x,t=car(opt.car||0),M=t.M,P=v=>[0,1,2].map(i=>t.p[i]+M[i*3]*v[0]+M[i*3+1]*v[1]+M[i*3+2]*v[2]),k=opt.level||0;const U=nrm(mix([M[1],M[4],M[7]],[0,1,0],k));return {eye:P(g(o)),at:P(g(a)),fov:g(fov),up:U,roll:0,free:true};};
/* the drums, as a push that swells to the hit and dies away: K.hits is [[T,strength]...] */
K.hits=[];K.thump=T=>{let a=0;for(const [t,k] of K.hits){const d=T-t;if(d>-.05&&d<.5)a+=k*(d<0?1+d/.05:Math.exp(-d*9));}return a;};
return 'kit ready';
})()
