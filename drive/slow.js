/* ==== THE SLOW CAMERA ====
   A game takes one snapshot per picture. This takes many moments inside one picture and adds them up as light, before
   the glow and the exposure, the way film does: things that move draw soft streaks, water and dust turn to silk, a
   lens as wide as you like throws the background out of focus, the sun gives soft shadows, and every edge is clean.

   K.slow=24 (or {n:24}) turns it on for every shot; render.js does that with --slow 24. A shot can say more:
     slow:{n:32,          moments in one picture (or a function of film time T)
           shutter:.5,    how much of the picture's time the shutter is open: .5 is cinema, 1 is dreamy
           sun:.012,      half the width of the sun, in radians: how soft the shadows are
           lens:.012,     half the width of the lens in metres: how blurred everything is that is not in focus
                          (.006 beside a wheel, .03 for a whole truck, .2 for a landscape; or a function of T,s)
           on:0,          in focus: truck 0, 1, 2 ...; or a point [x,y,z]; or a function of T,s that gives either
           near:1.6}      metres this side of the truck's middle that are sharp
     slow:false           this shot stays quick

   Ribbons of light, as if the shutter had been open for seconds: call K.lamps3(truck) for where its lamps are, and
   K.ribbon(name,point,{col,w,k,life,on}) in the shot's each(). They hang in the air where the lamp passed, behind and
   in front of things as they should. K.glow(name,n) lets a ribbon light the ground. */
(()=>{
const {add,sub,dot,cross,nrm,cl,ss}=K,G=R.G,first=!K.moment0;
const hal=(i,b)=>{let f=1,r=0;for(;i>0;i=Math.floor(i/b)){f/=b;r+=f*(i%b);}return r;};
const disc=(a,b)=>{const r=Math.sqrt(a),t=b*2*Math.PI;return [r*Math.cos(t),r*Math.sin(t)];};
if(first)K.moment0=K.picture;

/* ---------- adding up ---------- */
const A={t:null,fb:null,w:0,h:0,P:null};
const FS='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.0-1.0,1.0,1.0);}';
const fit=()=>{if(A.t&&A.w===R.W&&A.h===R.H)return;if(A.t){G.del(A.t);G.delTarget(A.fb);}
  A.fmt=gl.getExtension('EXT_float_blend')&&gl.getExtension('EXT_color_buffer_float')?'rgba32f':'rgba16f';A.w=R.W;A.h=R.H;A.t=G.texture(R.W,R.H,A.fmt,{filter:'nearest'});A.fb=G.target([A.t]);
  if(!A.P){A.P=G.program('slowadd',FS,'in vec2 vT;out vec4 o;uniform highp sampler2D uSrc;uniform float uK;void main(){vec3 c=texture(uSrc,vT).rgb;if(any(isnan(c))||any(isinf(c)))c=vec3(0.);o=vec4(min(c,vec3(600.))*uK,1.);}');
    /* through a wide lens every moment is also softened a little, just enough to close the gaps between the spots of
       the lens: otherwise a lamp out of focus is 24 dots instead of one round disc */
    A.D=G.program('slowlens',FS,`#define TAPS 28
in vec2 vT;out vec4 o;uniform highp sampler2D uSrc;uniform highp sampler2D uDepth;uniform float uK;uniform float uNear;uniform float uFar;uniform float uCoc;uniform float uInv;uniform vec2 uPx;uniform float uTurn;
float lz(float d){float z=d*2.-1.;return 2.*uNear*uFar/(uFar+uNear-z*(uFar-uNear));}
float coc(vec2 t){return min(abs(1./lz(texture(uDepth,t).r)-uInv)*uCoc,26.);}
vec3 S(vec2 t){vec3 c=texture(uSrc,t).rgb;return any(isnan(c))||any(isinf(c))?vec3(0.):min(c,vec3(600.));}
void main(){float d0=texture(uDepth,vT).r,r0=coc(vT);vec3 c=S(vT);float w=1.;float big=r0;for(int i=0;i<4;i++){float a=float(i)*1.5708+.6;big=max(big,coc(vT+vec2(cos(a),sin(a))*uPx*max(r0,6.)));}
  if(big>.7){float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uTurn);for(int i=0;i<TAPS;i++){float a=(float(i)+j)*2.39996,q=sqrt((float(i)+.5)/float(TAPS))*big;vec2 t=vT+vec2(cos(a),sin(a))*q*uPx;float g=coc(t);if(texture(uDepth,t).r>d0+1e-7)g=min(g,r0);float k=smoothstep(q-1.,q+.5,max(g,.01));c+=S(t)*k;w+=k;}}
  o=vec4(c/w*uK,1.);}`);}};
const lay=(fb,src,k,blend)=>{G.bind(fb);if(blend){gl.enable(gl.BLEND);gl.blendEquation(gl.FUNC_ADD);gl.blendFunc(gl.ONE,gl.ONE);}else gl.disable(gl.BLEND);gl.disable(gl.DEPTH_TEST);const P=G.use(A.P);G.uni(P,'uK',k);G.tex(P,{uSrc:src});G.fullscreen();gl.disable(gl.BLEND);};
/* called by the picture maker when one moment is drawn: true means "that was not the last, leave it at that" */
K.collect=S=>{const q=K.moment;fit();
  if(q.coc>0){G.bind(A.fb);if(q.i>0){gl.enable(gl.BLEND);gl.blendEquation(gl.FUNC_ADD);gl.blendFunc(gl.ONE,gl.ONE);}else gl.disable(gl.BLEND);gl.disable(gl.DEPTH_TEST);const P=G.use(A.D);G.set(P,{uK:1/q.n,uNear:R.near,uFar:R.far,uCoc:q.coc*2.1/Math.sqrt(q.n),uInv:1/q.D,uPx:[1/R.W,1/R.H],uTurn:q.i*.618%1});G.tex(P,{uSrc:R.mbT,uDepth:R.dT});G.fullscreen();gl.disable(gl.BLEND);}
  else lay(A.fb,R.mbT,1/q.n,q.i>0);if(q.i<q.n-1)return true;lay(R.mbFB,A.t,1,false);S.dt=q.dt;return false;};

if(first){
  const r0=R.render.bind(R),c0=R.cascades.bind(R),p0=R.probePass.bind(R);
  R.render=S=>{const q=K.moment;if(!q)return r0(S);
    R.frameN=65536*(1+(q.pic&63))+q.i;S.jit=q.jit;S.jitR=[(K.jx??-1)*q.jit[0],(K.jy??-1)*q.jit[1]];S.collect=K.collect;R.resetTAA=true;K.shutter=q.blur;
    /* how things moved since the moment before, seen through the same spot of the lens */
    if(q.was&&!S.cut){const w=q.was;R.camera(Object.assign({},S,{cam:Object.assign({},S.cam,{pos:[0,1,2].map(i=>w.eye[i]-RO[i]),fwd:w.f,up:w.up,fov:w.fov})}));R.prevVP=R.VPnj.slice();}
    else if(R.prevVP)R.prevVP=R.prevVP.slice();
    return r0(S);};
  R.cascades=S=>{const q=K.moment;if(!q||!q.sun)return c0(S);const e=S.env,s=nrm([...e.sunDir]),x=nrm(cross(s,[0,1,0])),y=cross(x,s);S.env=Object.assign({},e,{sunDir:nrm(add(add(s,x,q.sun[0]),y,q.sun[1]))});c0(S);S.env=e;};
  /* the box of mirrors: twice a picture is enough */
  R.probePass=S=>{const q=K.moment;if(q&&!S.cut&&q.i!==0&&q.i!==(q.n>>1)&&R.probeFilled>0)return;return p0(S);};
  /* the game counts its spray in whole steps of 1/240 s; a moment is shorter than that */
  const h0=hcsStep;hcsStep=dt=>h0(K.moment?K.hs:dt);
  R.extra.push({glass:(r,U)=>K.drawRibbons&&K.drawRibbons(U)});
}

/* ---------- one picture ---------- */
const val=(v,T,s)=>typeof v==='function'?v(T,s):v;
K.slowFor=S=>{if(!K.slow||S.slow===false)return null;return Object.assign({n:24,shutter:.5,sun:.012,lens:0,on:0,near:1.6},typeof K.slow==='number'?{n:K.slow}:K.slow,S.slow||{});};
K.picture=(T,dt=1/30)=>{const S=K.shot,o=K.slowFor(S);if(!o||K.dry||K.N>0){if(K.N>0)K.N--;K.moment=null;K.was=null;K.lastT=T;return K.moment0(T,dt);}
  const n=Math.max(2,Math.round(val(o.n,T,K.s)*(K.slowK||1))),open=o.shutter*dt,keep=K.shutter,pic=K.pic=(K.pic||0)+1,frame=R.frameN;let r;
  for(let i=0;i<n;i++){const t=T+(i+.5)/n*open,j=i+1,gap=K.lastT!==undefined?t-K.lastT:open/n,step=open/n;
    K.moment={i,n,dt,pic,jit:[hal(j,2)-.5,hal(j,3)-.5],lens:disc(hal(j,5),hal(j,7)),sun:o.sun?disc(hal(j,3),hal(j,11)).map(v=>v*val(o.sun,T,K.s)):null,o,blur:cl(step/Math.max(gap,1e-6),0,1)};
    r=K.moment0(t,i?step:dt-open+step);K.lastT=t;}
  K.moment=null;K.shutter=keep;R.frameN=frame+1;return r;};
/* the lens: every moment looks through another spot of it, always at the same thing. Gives back the camera to use */
K.lensPoint=d=>({d});   /* in focus: whatever is d metres away */
K.lensAt=(b,T,s)=>{const q=K.moment;if(!q)return b;const o=q.o,a=val(o.lens,T,s)||0;let on=val(o.on,T,s),D;
  if(Array.isArray(on))D=dot(sub(on,b.eye),b.f);else if(on&&on.d)D=on.d;else if(typeof on==='number'){const t=K.car(on);D=dot(sub([...t.p],b.eye),b.f)-o.near;}D=Math.max(.4,D);q.D=D;q.coc=a?a*R.H/(2*Math.tan(b.fov/2)):0;
  const via=c=>{if(!a)return c;const r=nrm(cross(c.f,c.up)),e=add(add(c.eye,r,q.lens[0]*a),c.up,q.lens[1]*a);return Object.assign({},c,{eye:e,f:nrm(sub(add(c.eye,c.f,D),e))});};
  q.was=K.was?via(K.was):null;K.was=b;return via(b);};

/* ---------- ribbons of light ---------- */
/* where a truck's lamps are now: tail, head and roof, left and right */
K.lamps3=t=>K.asDrawn(t,lampsOf);
const lampsOf=t=>{const M=t.M,D=carD(t),l=liftOf(t),P=(x,y,z)=>[0,1,2].map(i=>t.p[i]+M[i*3]*(x-t.cg[0])+M[i*3+1]*(y+l-t.cg[1])+M[i*3+2]*z),L=D.L/2;
  return {tailL:P(-L-.02,.86,-.66),tailR:P(-L-.02,.86,.66),headL:P(L+.02,.80,-.60),headR:P(L+.02,.80,.60),roofL:P(.35,1.98-l,-.45),roofR:P(.35,1.98-l,.45)};};
const RB={P:null,vao:null,vb:null,data:null};K.rib=K.rib||new Map();
K.ribbon=(id,p,o={})=>{let q=K.rib.get(id);if(!q)K.rib.set(id,q={pts:[]});Object.assign(q,{col:[1,.05,.02],w:.05,k:9,life:1e9,core:.32,gap:.07},o);q.end=p.slice();q.endT=K.T;const l=q.pts[q.pts.length-1];if(!l||Math.hypot(p[0]-l[0],p[1]-l[1],p[2]-l[2])>=q.gap)q.pts.push([p[0],p[1],p[2],K.T]);if(q.pts.length>6000)q.pts.splice(0,1000);};
/* n lamps along a ribbon, so that it lights the ground: give them to K.lamps */
K.glow=(id,n=3,o={})=>{const q=K.rib.get(id),L=[];if(!q||q.pts.length<2)return L;let i0=0;while(i0<q.pts.length-2&&K.T-q.pts[i0][3]>1.4*q.life)i0++;for(let i=0;i<n;i++){const p=q.pts[i0+Math.floor((i+.5)/n*(q.pts.length-1-i0))],a=Math.exp(-(K.T-p[3])/q.life);L.push({p:[p[0],p[1]+.05,p[2]],r:o.r||9,col:q.col.map(v=>v*(o.k||6)*a),type:0});}return L;};
/* rounds the corners of a line, over n points each way, and leaves its ends where they are */
const round=(P,n)=>{const X=[[0,0,0]];for(const p of P){const l=X[X.length-1];X.push([l[0]+p[0],l[1]+p[1],l[2]+p[2]]);}for(let i=0;i<P.length;i++){const k=Math.min(n,i,P.length-1-i),a=X[i-k],b=X[i+k+1],m=2*k+1;P[i]=[(b[0]-a[0])/m,(b[1]-a[1])/m,(b[2]-a[2])/m,P[i][3]];}};
K.drawRibbons=U=>{if(!K.rib.size)return;const C=K.C;if(!C)return;const px=2*Math.tan(C.fov/2)/R.H,V=[];
  for(const q of K.rib.values()){const P=q.pts.slice();if(q.end)P.push([...q.end,q.endT]);if(P.length<2)continue;if(q.soft)round(P,q.soft);let last=null;
    for(let i=0;i<P.length;i++){const p=P[i],a=P[Math.max(0,i-1)],b=P[Math.min(P.length-1,i+1)],d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],e=sub(C.eye,p),D=Math.max(.3,Math.hypot(...e)),c=cross(d,e),l=Math.hypot(...c);if(l<1e-7){continue;}
      const w=Math.max(q.w,1.7*px*D),k=q.k*(q.w/w)*Math.exp(-Math.max(0,K.T-p[3])/q.life)*(q.fade?q.fade(p,K.T):1),x=c.map(v=>v/l*w/2),pt=[p[0]-RO[0],p[1]-RO[1],p[2]-RO[2]],now={a:[pt[0]-x[0],pt[1]-x[1],pt[2]-x[2]],b:[pt[0]+x[0],pt[1]+x[1],pt[2]+x[2]],k};
      if(k<.004){last=null;continue;}
      if(last){const u=(z,s,k)=>V.push(z[0],z[1],z[2],s,q.col[0]*k,q.col[1]*k,q.col[2]*k,q.core);u(last.a,-1,last.k);u(last.b,1,last.k);u(now.b,1,now.k);u(last.a,-1,last.k);u(now.b,1,now.k);u(now.a,-1,now.k);}last=now;}}
  if(!V.length)return;
  if(!RB.P){RB.P=G.program('ribbon','layout(location=0) in vec4 aP;layout(location=1) in vec4 aC;uniform mat4 uVP;uniform mat4 uVPnj;uniform mat4 uPrevVP;out float vX;out vec4 vC;out vec4 vA;out vec4 vB;void main(){vX=aP.w;vC=aC;vA=uVPnj*vec4(aP.xyz,1.);vB=uPrevVP*vec4(aP.xyz,1.);gl_Position=uVP*vec4(aP.xyz,1.);}',
      'in float vX;in vec4 vC;in vec4 vA;in vec4 vB;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;layout(location=2) out vec4 o2;uniform int uPass;void main(){float p=1.-vX*vX;float m=dot(vC.rgb,vec3(.34));vec3 c=vC.a<0.?vC.rgb*p*p:vC.rgb*(.25+.9*p)+vec3(m)*vC.a*p*p*p;if(uPass>0){if(max(c.r,max(c.g,c.b))<.4)discard;o0=o1=vec4(0.);o2=vec4((vA.xy/vA.w-vB.xy/vB.w)*.5,0.,0.);}else{o0=vec4(c,0.);o1=vec4(0.);o2=vec4(0.);}}');
    RB.vao=gl.createVertexArray();RB.vb=gl.createBuffer();gl.bindVertexArray(RB.vao);gl.bindBuffer(gl.ARRAY_BUFFER,RB.vb);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,32,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,4,gl.FLOAT,false,32,16);}
  gl.bindVertexArray(RB.vao);gl.bindBuffer(gl.ARRAY_BUFFER,RB.vb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(V),gl.DYNAMIC_DRAW);const P=G.use(RB.P);for(const k of ['uVP','uVPnj','uPrevVP'])G.uni(P,k,U[k]);G.uni(P,'uPass',0);
  /* first the light, added to what is there; then, where it is bright, its distance and its movement, for the lens and the blur */
  gl.bindVertexArray(RB.vao);gl.drawArrays(gl.TRIANGLES,0,V.length/8);
  gl.disable(gl.BLEND);gl.depthMask(true);gl.drawBuffers([gl.NONE,gl.NONE,gl.COLOR_ATTACHMENT2]);G.uni(P,'uPass',1);gl.drawArrays(gl.TRIANGLES,0,V.length/8);
  gl.drawBuffers([gl.COLOR_ATTACHMENT0,gl.COLOR_ATTACHMENT1,gl.COLOR_ATTACHMENT2]);gl.enable(gl.BLEND);gl.depthMask(false);gl.bindVertexArray(null);};
return 'slow camera ready';})()
