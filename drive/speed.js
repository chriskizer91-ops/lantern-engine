/* ==== THE QUICK HANDS ====  read after kit.js and slow.js
   The slow camera draws a whole game picture for every moment and adds the moments up. Most of what a game picture is
   made of hardly changes from one moment to the next, or is averaged away by the adding. This leaves that part out.
   Nothing in the running files is changed: passes are wrapped, and K.fast.on=false gives back exactly what was there.

   K.fast={...}                 what may be left out (below). A shot can say more:  fast:{fogSteps:24}   or  fast:false
   K.timing('shot',T)           how long every part of a moment takes, in milliseconds, measured by waiting for each
   K.tryFast('shot',T,{...})    the same picture with other settings: how much time, how much difference
   K.moments('shot')            how many moments a shot needs, from how far things move across the picture
   K.hush(true), K.hush('peek'), K.hush(false)   drive on with nothing drawn, every grain of dust in its place; look again
   K.eyeNow() / K.eyeSet(v)     the brightness the eye has settled on: read it, put it back
   K.fastScale(.8)              every moment in fewer dots, the sum in full size */
(()=>{
const {add,cross,nrm,sub,dot}=K,G=R.G,first=!K.fast0,RP=Object.getPrototypeOf(R);
if(!K.moment0||!K.collect)throw Error('speed.js comes after slow.js');
/* read a second time: the hands of the first time let everything through from now on */
if(window.__fastOff)window.__fastOff();window.__fastOff=()=>{F=null;Z=null;};
const O2=K.fast0||(K.fast0={moment:K.moment0,render:R.render,cascades:R.cascades,shadow:R.shadowPass,probe:R.probePass,use:G.use,fresh:G.fresh,full:G.fullscreen,mips:gl.generateMipmap,lod:hcLodOf,verge:mlVergePrepare,life:rcLifePrepare,twig:rcTwigPrepare});
if(!K.collect.fast)O2.collect=K.collect;
if(!K.slowFor.fast)O2.slowFor=K.slowFor;

/* safe for calm shots. Every number is a number of moments unless it says otherwise; 1 means as before */
K.fast=Object.assign({
  on:true,
  shadowEvery:[1,2,3],   // the sun's shadow maps, near (to 14 m), middle (45 m), far (140 m): a map stays for so many moments
  hlEvery:4,             // the headlights' own shadow map
  lag:.6,                // ... but never so long that a moving truck leaves its shadow behind by more than this many of the map's dots
  fogEvery:2,            // light in the air, drawn every second moment
  fogSteps:16,           // steps along each ray (the kit has 56). 24 for mist that lies on water or in a hollow
  ssrEvery:2,            // mirrors in water and wet paint
  ssrSteps:84,           // steps of a mirrored ray (the kit has 140); the steps grow so that they still reach 260 m
  probe:1,               // sides of the box of mirrors drawn in one picture: 2 as before, 1, or .5
  prepEvery:4,           // the plants near the lens laid out again
  aniso:4,               // how carefully the ground's photographs are read at a slant: 8 as before, 4, 2
  truck:.5,              // the thin truck (2 mm from the full one) as long as 2 mm is less than so many dots; the game says .3. 'full': as before
  taps:14,               // looks around each dot for a lens out of focus (slow.js: 28)
  soft:2.1,              // how far each moment is softened to close the gaps between the spots of the lens
  spread:true,           // spots of lens, sun and dot spread evenly for exactly n moments
  pcf:1,                 // the soft edge of a shadow map, times this
  skipMb:false,          // leave out the blur between two moments (saves about a hundredth; it closes the last gap in moving things)
  eye:'slow',            // 'now': every picture finds its own brightness, so any picture can be drawn alone, in any order
  n:0},                  // moments in a picture for every shot, whatever the shot says; 0: what the shot says
 K.fast||{});

/* ---------- what holds for the picture being drawn ---------- */
let F=null;const X={pic:-1,fog:1,ssr:1,sunR:0,map:[1,1,1],hl:1};
const settings=S=>{if(!S||S.fast===false)return null;const f=Object.assign({},K.fast,S.fast||{},K.fastOver||{});return f.on===false?null:f;};
K.slowFor=S=>{const o=O2.slowFor(S),f=o&&settings(S);if(f&&f.n)o.n=f.n;return o;};K.slowFor.fast=true;
K.moment0=(t,dt)=>{const q=K.moment;mark('between moments');
  if(!q)F=null;else if(!F||X.pic!==q.pic){F=settings(K.shot);if(F)plan(q,t,dt);X.pic=q.pic;}
  if(!K.hushed)aniso(F?F.aniso:8);if(F&&F.spread){const p=points(q.n);q.jit=p.jit[q.i*p.a%q.n];q.lens=p.disc[q.i*p.b%q.n];}
  return O2.moment(t,dt);};
if(K.ringHang)K.ringHang();   /* rings.js was here before: its drops go in front again */
/* how far the quickest truck goes in one moment, and so how long a map may stay */
const plan=(q,t,dt)=>{const o=q.o,S=K.shot,open=o.shutter*q.dt/q.n;X.step=Math.max(0,...[GAME.car,...K.list].map(c=>Math.hypot(...c.v)))*(K.speedAt?K.speedAt(S,t):1)*open;
  const s=typeof o.sun==='function'?o.sun(t,K.s):o.sun;X.sunR=s||0;X.fog=Math.max(1,F.fogEvery|0);X.ssr=Math.max(1,F.ssrEvery|0);X.hl=stay(F.hlEvery,.03);};
const stay=(e,dotM)=>Math.max(1,Math.min(e||1,1+Math.floor(F.lag*dotM/Math.max(X.step,1e-9))));

/* n points evenly over a dot (a lattice) and over a disc (a sunflower), and an order in which neighbours in time lie far apart */
const PT=new Map(),gcd=(a,b)=>b?gcd(b,a%b):a,hop=(n,g)=>{let s=Math.max(1,Math.round(n*g));while(gcd(s,n)>1)s++;return s;};
const points=n=>{let p=PT.get(n);if(p)return p;let best=-1,g=1;
  for(let a=1;a<Math.max(2,n);a++){if(gcd(a,n)>1)continue;let d=9;for(let i=1;i<n;i++){const x=Math.min(i/n,1-i/n),y0=i*a/n%1,y=Math.min(y0,1-y0);d=Math.min(d,Math.hypot(x,y));}if(d>best+1e-9){best=d;g=a;}}
  const line=g===1||g===n-1,h=hop(n+1,.382),row=i=>line&&n>3?(i+1)*h%(n+1)-1:i*g%n;   /* with 4 or 6 every such lattice is one slanting line */
  p={jit:[],disc:[],a:hop(n,.618),b:hop(n,.382)};for(let i=0;i<n;i++){p.jit.push([(i+.5)/n-.5,(row(i)+.5)/n-.5]);const r=Math.sqrt((i+.5)/n),w=i*2.399963;p.disc.push([r*Math.cos(w),r*Math.sin(w)]);}
  PT.set(n,p);return p;};

/* ---------- shadow maps that stay ---------- */
const SH={pic:-1,ro:[NaN,NaN],M:[0,1,2].map(()=>new Float32Array(16)),due:[true,true,true],hl:null,hlPic:-1,hlRo:[NaN,NaN]};
R.cascades=S=>{const q=K.moment;if(!F||!q)return O2.cascades(S);
  const e=S.env,C=R.cs,s=nrm([...e.sunDir]),x=nrm(cross(s,[0,1,0])),y=cross(x,s),all=S.cut||SH.pic!==q.pic||RO[0]!==SH.ro[0]||RO[2]!==SH.ro[1];
  const under=p=>{S.env=p?Object.assign({},e,{sunDir:nrm(add(add(s,x,p[0]*X.sunR),y,p[1]*X.sunR))}):e;try{RP.cascades.call(R,S);}finally{S.env=e;}};
  if(SH.pic!==q.pic){under(null);for(let k=0;k<3;k++){const M=C.M[k],dotM=2/Math.hypot(M[0],M[4],M[8])/R.Q.csm;X.map[k]=stay(F.shadowEvery[k],dotM);}}
  for(let k=0;k<3;k++){const e=X.map[k];SH.due[k]=all||q.i%e===0;if(!SH.due[k])continue;const m=Math.ceil(q.n/e),p=points(m);under(X.sunR?p.disc[(Math.floor(q.i/e)*p.b+k)%m]:null);SH.M[k].set(C.M[k]);}
  for(let k=0;k<3;k++){C.M[k].set(SH.M[k]);R.U.uCSMM.set(SH.M[k],k*16);}
  R.U.uCSMS[3]=1.5/R.Q.csm*(F.pcf||1);SH.pic=q.pic;SH.ro[0]=RO[0];SH.ro[1]=RO[2];};
R.shadowPass=function(S){const q=K.moment;mark('plants laid out, numbers');if(!F||!q||R.tiles.length||R.dyn){O2.shadow.call(R,S);mark('shadow maps, all');return;}
  R.shadowAll=false;const U=R.U,P=R.P.depth;gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LESS);gl.depthMask(true);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.5,3);gl.disable(gl.CULL_FACE);G.use(P);G.uni(P,'uModel',R.ident);
  const one=(fb,M,kind,k)=>{G.bind(fb);gl.clear(gl.DEPTH_BUFFER_BIT);G.uni(P,'uVP',M);for(const h of R.extra)if(h.shadow)h.shadow(R,P,M,kind,k);};
  if(U.uCSMOn>0)for(let k=0;k<3;k++)if(SH.due[k]){one(R.csmFB[k],R.csmM[k],'sun',k);mark('shadow map '+['near','middle','far'][k]);}
  if(U.uHLShOn>0){const ro=RO[0]!==SH.hlRo[0]||RO[2]!==SH.hlRo[1];if(!SH.hl||S.cut||ro||SH.hlPic!==q.pic||q.i%X.hl===0){SH.hl=R.hlM.slice();SH.hlPic=q.pic;SH.hlRo[0]=RO[0];SH.hlRo[1]=RO[2];one(R.hlFB,SH.hl,'hl');mark('shadow map headlights');}U.uHLMat=SH.hl;}
  gl.disable(gl.POLYGON_OFFSET_FILL);};
/* the box of mirrors */
R.probePass=S=>{const q=K.moment;if(F&&q&&!S.cut&&R.probeFilled>0&&F.probe<2&&(q.i>0||F.probe<1&&q.pic%Math.round(1/F.probe)))return;O2.probe(S);mark('box of mirrors');};
/* plants near the lens: they were laid out a few thousandths of a second ago */
{const seldom=f=>{const w={pic:-1,x:NaN,z:NaN};return cam=>{const q=K.moment;if(F&&q&&F.prepEvery>1&&w.pic===q.pic&&q.i%F.prepEvery&&w.x===RO[0]&&w.z===RO[2])return;w.pic=q?q.pic:-1;w.x=RO[0];w.z=RO[2];return f(cam);};};
 mlVergePrepare=seldom(O2.verge);rcLifePrepare=seldom(O2.life);rcTwigPrepare=seldom(O2.twig);}
/* the truck: Studio 2's 780,000 triangles, or the same body in 218,000 when nobody can tell */
hcLodOf=function(t,S,depth){const r=O2.lod(t,S,depth);if(!F||depth||S.low||r!==S||HCLODOFF.on||F.truck==='full')return r;const lo=hcLow(t.bi);if(!lo||!lo.far)return r;const c=R.U.uCam,v=R.U.uVPnj,d=Math.hypot(t.p[0]-RO[0]-c[0],t.p[1]-RO[1]-c[1],t.p[2]-RO[2]-c[2])-2.2;
  return F.truck==='thin'||d>3&&.002*Math.hypot(v[1],v[5],v[9])*R.ih*.5/d<F.truck?lo:r;};
/* photographs of the ground */
let AN=8;const aniso=k=>{if(k===AN||!TEX.arr||!G.ext.aniso)return;AN=k;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D_ARRAY,TEX.arr.t);gl.texParameterf(gl.TEXTURE_2D_ARRAY,G.ext.aniso.TEXTURE_MAX_ANISOTROPY_EXT,k);};

/* ---------- passes left out: their last picture stays where it is ---------- */
let cur=null,skip=false,noMips=false;
G.use=P=>{if(Z&&P===R.P.ssr)mark('glass, ribbons');const r=O2.use(P);cur=P;skip=false;const q=K.moment;
  if(F&&q){if(P===R.P.ssr)skip=q.i%X.ssr!==0;else if(P===R.P.fog)skip=q.i%X.fog!==0;else if(P===R.P.down4)noMips=skip=(q.i+1)%q.n%X.ssr!==0;}return r;};
G.fresh=T=>{if(!skip)O2.fresh(T);};
G.fullscreen=()=>{if(skip){skip=false;return;}
  if(cur===R.P.expo&&(K.eyeOnce||F&&F.eye==='now')){G.uni(cur,'uReset',1);K.eyeOnce=false;}
  O2.full();if(Z&&cur)mark(NAMES[cur.name.split('_')[0]]||cur.name);};
gl.generateMipmap=t=>{if(noMips&&t===gl.TEXTURE_2D){noMips=false;return;}O2.mips.call(gl,t);if(Z&&t===gl.TEXTURE_2D)mark(NAMES.down4);};
const NAMES={sky:'sky, clouds, far mountains',skyProbe:'box of mirrors',ssr:'mirrors',fog:'light in the air',comp:'putting together, corners',taa:'dots to full size',down4:'small copy for the mirrors',mb:'blur between moments',copy:'blur between moments',slowadd:'lens and adding up',slowlens:'lens and adding up',fastadd:'lens and adding up',fastlens:'lens and adding up',bdown:'glow, eye, finish (once a picture)',bup:'glow, eye, finish (once a picture)',expo:'glow, eye, finish (once a picture)',final:'glow, eye, finish (once a picture)'};

/* fog and mirrors from the game's own shaders, with better arithmetic for few steps */
const own=(key,name,change)=>{const P0=R.P[key],C=own.c||(own.c=new Map());if(C.get(name)?.from===P0)return C.get(name).P;let s=P0.srcF,ok=true;for(const [a,b] of change){if(s.split(a).length!==2){ok=false;console.error('speed: the '+key+' shader is different, left as it is: '+a.slice(0,50));break;}s=s.replace(a,()=>b);}
  let P=null;if(ok){P=G.program(name,P0.srcV,s,P0.defs);P.own=true;}C.set(name,{from:P0,P});return P;};
/* each step stands for its own stretch of the ray, all of it: even mist comes out exact and without grain, with 56 steps or with 10 */
const fogP=()=>own('fog','fog_even',[['float dt=t-tPrev;tPrev=t;','float dt=tMax*(2.*float(i)+1.)/float(N*N);tPrev=t;'],['float ext=dens*dt;S+=Li*ext*Tr;Tr*=exp(-ext);','float ext=1.-exp(-dens*dt);S+=Li*ext*Tr;Tr*=1.-ext;']]);
/* a ray's steps are 20 cm, then grow by g each time: g so that n steps reach 260 m */
const growth=n=>{let a=.03,b=.4;for(let i=0;i<30;i++){const g=(a+b)/2;1/g+Math.log(1300*g)/Math.log(1+g)>n-2?a=g:b=g;}return (a+b)/2;};
const ssrP=n=>n>=140?null:own('ssr','ssr_'+n,[['uSteps>100?.045:','true?'+growth(n).toFixed(4)+':']]);
R.render=S=>{
  if(K.hushed){const q=K.moment;
    if(K.hushed==='peek'&&(!q||q.i===q.n-1)){const f=F;F=null;if(cutDue){S.cut=true;cutDue=false;}if(q)K.moment=Object.assign({},q,{i:0,n:1});try{O2.render(S);}finally{K.moment=q;F=f;}return;}
    R.camera(S);if(!q||q.i===0)for(const h of R.extra)if(h.prepare)h.prepare(R,S);return;}
  mark('driving, camera, lamps');const Q=R.Q,P=R.P;if(!F||!K.moment){O2.render(S);mark('rest');return;}
  const k={f:Q.fogSteps,s:Q.ssr,fog:P.fog,ssr:P.ssr,mb:P.mb};
  try{Q.fogSteps=F.fogSteps;Q.ssr=F.ssrSteps;P.fog=fogP()||P.fog;P.ssr=ssrP(F.ssrSteps)||P.ssr;if(F.skipMb)P.mb=P.copy;O2.render(S);}
  finally{Q.fogSteps=k.f;Q.ssr=k.s;P.fog=k.fog;P.ssr=k.ssr;P.mb=k.mb;skip=noMips=false;}mark('rest');};

/* ---------- adding up, with fewer looks around each dot ---------- */
const A={t:null,fb:null,w:0,h:0,P:null,D:new Map()};
const VS='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.0-1.0,1.0,1.0);}';
const fit=()=>{if(!A.P){A.P=G.program('fastadd',VS,'in vec2 vT;out vec4 o;uniform highp sampler2D uSrc;uniform float uK;void main(){vec3 c=textureLod(uSrc,vT,0.).rgb;if(any(isnan(c))||any(isinf(c)))c=vec3(0.);o=vec4(min(c,vec3(600.))*uK,1.);}');A.P.own=true;}
  if(A.t&&A.w===R.W&&A.h===R.H)return;if(A.t){G.del(A.t);G.delTarget(A.fb);}A.w=R.W;A.h=R.H;A.t=G.texture(R.W,R.H,gl.getExtension('EXT_float_blend')&&gl.getExtension('EXT_color_buffer_float')?'rgba32f':'rgba16f',{filter:'nearest'});A.fb=G.target([A.t]);};
const lensP=n=>{let P=A.D.get(n);if(!P){P=G.program('fastlens',VS,`#define TAPS ${n}
in vec2 vT;out vec4 o;uniform highp sampler2D uSrc;uniform highp sampler2D uDepth;uniform float uK;uniform float uNear;uniform float uFar;uniform float uCoc;uniform float uInv;uniform vec2 uPx;uniform float uTurn;
float coc(float d){float z=d*2.-1.;return min(abs((uFar+uNear-z*(uFar-uNear))/(2.*uNear*uFar)-uInv)*uCoc,30.);}
float at(vec2 t){return textureLod(uDepth,t,0.).r;}
vec3 S(vec2 t){vec3 c=textureLod(uSrc,t,0.).rgb;return any(isnan(c))||any(isinf(c))?vec3(0.):min(c,vec3(600.));}
void main(){float d0=at(vT),r0=coc(d0),big=r0;vec3 c=S(vT);float w=1.;for(int i=0;i<4;i++){float a=float(i)*1.5708+.6;big=max(big,coc(at(vT+vec2(cos(a),sin(a))*uPx*max(r0,6.))));}
  if(big>.7){float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uTurn);for(int i=0;i<TAPS;i++){float a=(float(i)+j)*2.39996,q=sqrt((float(i)+.5)/float(TAPS))*big;vec2 t=vT+vec2(cos(a),sin(a))*q*uPx;float d=at(t),g=coc(d);if(d>d0+1e-7)g=min(g,r0);float k=smoothstep(q-1.,q+.5,max(g,.01));if(k>0.){c+=S(t)*k;w+=k;}}}
  o=vec4(c/w*uK,1.);}`);P.own=true;A.D.set(n,P);}return P;};
const lay=(fb,P,set,tex,more)=>{G.bind(fb);if(more){gl.enable(gl.BLEND);gl.blendEquation(gl.FUNC_ADD);gl.blendFunc(gl.ONE,gl.ONE);}else gl.disable(gl.BLEND);gl.disable(gl.DEPTH_TEST);G.use(P);G.set(P,set);G.tex(P,tex);G.fullscreen();gl.disable(gl.BLEND);};
K.collect=S=>{const q=K.moment;if(!F||!F.taps)return O2.collect(S);fit();
  if(q.coc>0)lay(A.fb,lensP(F.taps),{uK:1/q.n,uNear:R.near,uFar:R.far,uCoc:q.coc*F.soft/Math.sqrt(q.n),uInv:1/q.D,uPx:[1/R.W,1/R.H],uTurn:q.i*.618%1},{uSrc:R.mbT,uDepth:R.dT},q.i>0);
  else lay(A.fb,A.P,{uK:1/q.n},{uSrc:R.mbT},q.i>0);
  if(q.i<q.n-1)return true;lay(R.mbFB,A.P,{uK:1},{uSrc:A.t},false);S.dt=q.dt;return false;};K.collect.fast=true;

/* ---------- fewer dots ---------- */
K.fastScale=k=>{R.Q.maxScale=Math.max(R.Q.maxScale,k);R.resize(PIC.w,PIC.h,k);return [R.iw,R.ih,'shown in',R.W,R.H].join(' ');};

/* ---------- drive on without looking, and look again ---------- */
K.hushed=false;let cutDue=false;
/* true: the truck drives, dust flies and settles, tracks are pressed, plants and ground are fetched, all in the same small steps as ever, but
   nothing is painted.  'peek': the same, but the last moment of every picture is painted, so that the eye gets used to the light and the mirrors
   fill (one moment instead of ten).  false: paint again */
K.hush=on=>{const was=K.hushed;K.hushed=on||false;const cut=()=>{K.first=true;R.hasPrev=false;R.resetTAA=true;TLIST.forEach(L=>L.k.fill(NaN));for(const t of [GAME.car,...K.list])t.drawPrev=null;F=null;X.pic=-1;};
  if(on==='peek'){if(was!=='peek'){cut();cutDue=true;}return 'one eye open';}
  if(on)return 'nobody looks';if(was===true){cut();viewCut();CAM.cut=true;K.eyeOnce=true;}return 'eyes open';};
K.eyeNow=()=>{const p=new Float32Array(4);gl.bindFramebuffer(gl.FRAMEBUFFER,R.expoFB[R.expoI].fb);gl.readPixels(0,0,1,1,gl.RGBA,gl.FLOAT,p);gl.bindFramebuffer(gl.FRAMEBUFFER,null);return +p[0].toPrecision(6);};
K.eyeSet=v=>{if(!(v>0))return false;for(const T of R.expoFB){gl.bindFramebuffer(gl.FRAMEBUFFER,T.fb);gl.clearBufferfv(gl.COLOR,0,new Float32Array([v,0,0,1]));}gl.bindFramebuffer(gl.FRAMEBUFFER,null);K.eyeOnce=false;return true;};

/* ---------- the stop-watch ----------
   gl.finish() in Chrome does not wait. Reading back one dot that was painted after everything else does. */
let Z=null;const W1={fb:null,px:new Uint8Array(4),z:new Float32Array(4)};
const wait=()=>{if(!W1.fb)W1.fb=G.target([G.texture(1,1,'rgba8',{filter:'nearest'})]).fb;const b=gl.getParameter(gl.FRAMEBUFFER_BINDING);gl.bindFramebuffer(gl.FRAMEBUFFER,W1.fb);gl.clearBufferfv(gl.COLOR,0,W1.z);gl.finish();gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,W1.px);gl.bindFramebuffer(gl.FRAMEBUFFER,b);};
const mark=n=>{if(!Z)return;wait();const t=performance.now();Z.sum[n]=(Z.sum[n]||0)+t-Z.t;Z.t=performance.now();};
K.wait=wait;
/* while the watch runs, the parts of the ground are told apart too */
const apart=f=>{const undo=[],wrap=(get,set,before,after)=>{const g=get();set(function(...a){if(!Z||!Z.main)return g.apply(this,a);mark(before);const r=g.apply(this,a);mark(after);return r;});undo.push(()=>set(g));};
  for(const h of R.extra)for(const k of ['opaque','particles'])if(h[k]){const g=h[k],had=Object.prototype.hasOwnProperty.call(h,k);h[k]=function(...a){if(Z)Z.main=h===LAND&&k==='opaque';const r=g.apply(this,a);if(Z)Z.main=false;mark(k==='particles'?'spray, dust':h===LAND?'land: far':h===CARHOOK?'trucks':'other');return r;};undo.push(()=>{if(had)h[k]=g;else delete h[k];});}
  wrap(()=>drawTreesW,v=>drawTreesW=v,'land: set up','land: trees');wrap(()=>mlPatchDraw,v=>mlPatchDraw=v,'land: ground','land: ground by the truck');
  wrap(()=>mlVergeDraw,v=>mlVergeDraw=v,'land: ground','land: plants');wrap(()=>rcLifeDraw,v=>rcLifeDraw=v,'land: plants','land: plants');wrap(()=>rcTwigDraw,v=>rcTwigDraw=v,'land: plants','land: plants');wrap(()=>hcWaterDraw,v=>hcWaterDraw=v,'land: plants','land: water');
  try{return f();}finally{for(const u of undo.reverse())u();}};
const find=id=>{const S=typeof id==='object'?id:K.SHOTS.find(s=>s.id===id);if(!S)throw Error('no shot '+id);return S;};
const upTo=(S,T,warm)=>{K.dry=false;K.hushed=false;if(!K.slow)K.slow=24;K.pic=64;R.frameN=4096;SH.pic=SH.hlPic=X.pic=-1;const w=S.warm;S.warm=warm;const r=K.begin(S,T);S.warm=w;if(w===undefined)delete S.warm;for(let i=r.warm;i>0;i--)K.picture(T-i/30);};
/* K.timing('p1',2.5)  the parts of one moment, in milliseconds;  {fast:false} as it was before;  {n:6} with six moments to save time;  {over:{...}} other settings */
K.timing=(id,T,o={})=>{const S=find(id),keep=K.fastOver,t=T??(S.a+S.b)/2;K.fastOver=Object.assign({},keep||{},o.fast===false?{on:false}:{},o.over||{});const f0=O2.slowFor,n=o.n;if(n)O2.slowFor=s=>{const q=f0(s);if(q)q.n=n;return q;};
  try{upTo(S,t,2);K.picture(t);wait();const t0=performance.now();K.picture(t+1/30);wait();const free=performance.now()-t0,q=K.slowFor(S),N=q?Math.max(2,Math.round((typeof q.n==='function'?q.n(t,K.s):q.n)*(K.slowK||1))):1;
    const sum=apart(()=>{Z={t:performance.now(),sum:{},main:false};wait();Z.t=performance.now();K.picture(t+2/30);mark('rest');const s=Z.sum;Z=null;return s;}),all=Object.values(sum).reduce((a,b)=>a+b,0),L=Object.entries(sum).sort((a,b)=>b[1]-a[1]);
    K.timed={shot:S.id,T:t,n:N,free:free/N,stops:all/N,parts:Object.fromEntries(L.map(([k,v])=>[k,+(v/N).toFixed(1)]))};
    return `${S.id} at ${t.toFixed(2)} s, ${N} moments, ${R.iw}x${R.ih}, ${o.fast===false?'as before':'quick hands'}\n${(free/1000).toFixed(1)} s a picture, ${(free/N).toFixed(0)} ms a moment (${(all/N).toFixed(0)} with a stop after every part)\ntriangles: trucks ${APP.carTris||0}, land ${LAND.tris||0}\n`+L.map(([k,v])=>`${(v/N).toFixed(1).padStart(8)} ms ${(100*v/all).toFixed(1).padStart(5)} %  ${k}`).join('\n');
  }finally{Z=null;K.fastOver=keep;O2.slowFor=f0;}};
/* K.tryFast('p1',2.5,{fog8:{fogSteps:8},n8:{n:8}})  first as it was, then as K.fast has it, then each of these. Every picture is kept in K.tried[name] */
K.tryFast=(id,T,list={},o={})=>{const S=find(id),keep=K.fastOver,out=[];K.tried={};let ref=null;const W=R.canvas.width,H=R.canvas.height;
  try{for(const [name,over] of [['before',{on:false}],['fast',{}],...Object.entries(list)]){K.fastOver=Object.assign({},keep||{},over);upTo(S,T,2);wait();const t0=performance.now();K.picture(T);const px=new Uint8Array(W*H*4);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,px);const s=(performance.now()-t0)/1000;K.tried[name]=R.canvas.toDataURL('image/jpeg',.96);
      let d2=0,d1=0,far=0,worst=0,at=[0,0];if(!ref)ref=px;else for(let y=0;y+16<=H;y+=16)for(let x=0;x+16<=W;x+=16){let m=0;for(let j=0;j<16;j++)for(let i=0;i<16;i++){const p=((y+j)*W+x+i)*4;for(let c=0;c<3;c++){const d=px[p+c]-ref[p+c];d1+=Math.abs(d);d2+=d*d;m+=d;if(d>6||d<-6)far++;}}m=Math.abs(m)/768;if(m>worst){worst=m;at=[x,H-16-y];}}
      const N=(W>>4)*(H>>4)*768;out.push(`${name.padEnd(12)} ${s.toFixed(1).padStart(6)} s   `+(ref===px?'the picture to compare with':`mean difference ${(d1/N).toFixed(2)} of 255, ${(100*far/N).toFixed(1)} % more than 6, ${(10*Math.log10(65025/Math.max(d2/N,1e-6))).toFixed(1)} dB, the most changed spot by ${worst.toFixed(1)} at ${at}`));}
  }finally{K.fastOver=keep;}return out.join('\n');};
/* how far things travel over the picture while the shutter is open, and so how many moments a shot needs: one for every px dots, 8 at least */
K.moments=(id,o={})=>{const S=find(id),dry=K.dry,h0=K.hushed;K.dry=true;K.hushed=false;let last=null;const m={truck:[0,0],ground:[0,0]};
  try{const a=Math.ceil(S.a*30-1e-6),b=Math.ceil(S.b*30-1e-6),r=K.begin(S,a/30);for(let i=a-r.warm;i<b;i++){K.picture(i/30);const c=K.C,C={eye:[...c.eye],f:[...c.f],r:[...c.r],u:[...c.u],fov:c.fov},P=[GAME.car,...K.list].map(t=>[...t.p]);
      const see=(C,p)=>{const d=sub(p,C.eye),z=dot(d,C.f);if(z<.4)return null;const k=PIC.h/2/Math.tan(C.fov/2)/z,q=[dot(d,C.r)*k,dot(d,C.u)*k];return Math.abs(q[0])<PIC.w*.6&&Math.abs(q[1])<PIC.h*.6?q:null;},gap=(p,q)=>p&&q?Math.hypot(p[0]-q[0],p[1]-q[1]):0;
      if(last&&i>=a){P.forEach((p,j)=>{const g=gap(see(last.C,last.P[j]),see(C,p));if(g>m.truck[0])m.truck=[g,i/30];});const v=add(C.f,C.u,-Math.tan(C.fov/2)*.8),g=K.gy(C.eye[0],C.eye[2]);if(v[1]<-1e-3){const p=add(C.eye,v,(g-C.eye[1])/v[1]),e=gap(see(last.C,p),see(C,p));if(e>m.ground[0])m.ground=[e,i/30];}}
      last={C,P};}
  }finally{K.dry=dry;K.hushed=h0;}
  const sh=((typeof K.slow==='object'&&K.slow||{}).shutter)??.5,open=(S.slow&&S.slow.shutter)??sh,px=Math.max(m.truck[0],m.ground[0])*open,lens=S.slow&&S.slow.lens?10:8;
  return {shot:S.id,truck:+(m.truck[0]*open).toFixed(1),truckAt:+m.truck[1].toFixed(2),ground:+(m.ground[0]*open).toFixed(1),groundAt:+m.ground[1].toFixed(2),n:Math.min(o.max||24,Math.max(lens,Math.ceil(px/(o.px||2))))};};
return 'quick hands ready';})()
