/* THE FLOODED SALT. The salt plain under a finger of still water: a true mirror, the pale crust under it, water that
   answers the wheels, and spray that looks like water. Loaded after kit.js and models.js; nothing in the game is patched.

   TURN IT ON   look.flood:1 (0..1, how much of the full depth is in; 0 leaves the game as it is). The looks 'sea' and 'deep' have it.
   K.flood      null, a number, or {on, depth, vary, ripple, wind, swell, rims, clear, tint, salt, mirror, wake, spray, mist, res}: changes any of
                the numbers of K.FLOOD (below, with their units) for as long as it stands there. A look may carry the same object: look.flood:{depth:.03}
   K.floodHit(x,z,strength,at)   something hits the water at (x,z): a crown of spray and rings that run outward. strength 1 is a wheel of a
                truck falling 3 m; 'at' is the STUNT clock (s; 0 is the beat; left out: now). Saying the same hit again every picture does no harm.
                Trucks need none of this: their wheels, their flights and their landings are read from their paths.
   K.splash(t,k), K.burst(...), K.land(t,...), K.dust(...) of the kit make water, not sand, wherever the flood is on.
   Everything is worked out from the stunt clock and the trucks' own paths, never stepped from the picture before: any picture comes out
   the same whichever were drawn before it, and slow motion is truly slow. Only water thrown by hand (K.burst, K.land, K.splash, and
   K.floodHit without 'at') has to be said in its own picture first, like every K.once.
   K.flooded(x,z) tells whether a place is under this water. A shot with several trucks needs K.crew(n) once, as ever.
   land:true in K.flood also mirrors the game's hills (slower; only where they stand at the water's edge).

   How it works. The plain is one flat sheet with a painter of its own. (1) The trucks, props and sky are drawn a second time upside down
   (the mirror picture), and the ripples bend where the sheet looks into it. (2) The crust is one big tile of polygons, raised and crumbled.
   (3) Wind ripples are real waves added up afresh for every picture. (4) Behind each wheel lies a ribbon that carries the exact waves a line
   pressed into shallow water sends out sideways; ribbons and rings add up, so wakes cross each other as they do on a pond.
   (5) Spray: curtains of water that tear, single drops drawn as long as they fly while the shutter is open, and a mist. */
(()=>{
const K=window.K,G=R.G,GL=SL3.GLSL,W=window.__flood||(window.__flood={}),{cl,ss,mix}=K,TA=Math.PI*2;
K.FLOOD={on:1,
  depth:.020,          /* metres of water over the pans */
  vary:.013,           /* metres the ground goes up and down over tens of metres: where it is high the rims stand dry */
  ripple:1,            /* wind ripples in the cat's paws, 1 a light breeze */
  calm:.045,           /* what is left of them between the paws */
  wind:[-.55,.83],     /* the way the wind blows (x,z) */
  swell:1,             /* the long slow heave that stretches far reflections */
  rims:1,              /* how high the rims are: 0 a smooth floor, 1.5 a rough one */
  clear:1,             /* how clear the water is; .3 is milky */
  tint:[1.5,.22,.34],    /* what a metre of it swallows of red, green and blue (it is only centimetres) */
  salt:[.88,.86,.82],  /* the colour of the crust */
  mirror:1,            /* 1 real water; more keeps the mirror when looking down */
  wake:1,              /* the wheels' ripples */
  spray:1,mist:1,      /* the curtains and drops, and the haze after them */
  res:.6,              /* size of the mirror picture against the film picture */
  y:-.06,              /* the ground's height under the crust */
  box:[-46000,46000,-46000,-1010]}; /* x0 x1 z0 z1 */
K.flood=K.flood??null;K.hitsOnWater=[];
const par=()=>{const a=K.flood,b=K.L&&K.L.flood,q=a??b;if(!q)return null;const o=Object.assign({},K.FLOOD,typeof b==='object'?b:{},typeof a==='object'&&a?a:{});o.on=typeof q==='number'?q:(q.on??1);if(!(o.on>.001))return null;o.lev=o.y+o.depth*o.on;return o;};
let P0=null;                                        /* this picture's numbers, null when the flood is off */
const inBox=(x,z,p=P0||par())=>!!p&&x>p.box[0]&&x<p.box[1]&&z>p.box[2]&&z<p.box[3]&&!(K.grounds||[]).some(g=>g.in(x,z)); /* what stands on the plain is dry: a ramp, the steel valley */
K.flooded=(x,z)=>inBox(x,z,par());
const island=(x,z)=>!!par()&&(K.grounds||[]).some(g=>g.in(x,z));   /* steel standing in the water: no spray there, and no desert dust either */
for(const n of ['sea','deep'])if(K.LOOKS[n]&&K.LOOKS[n].flood===undefined)K.LOOKS[n].flood=1;

/* ---------- things made once: the crust, the waves of a wheel, the noise the spray tears along ---------- */
const FSV=`out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}`;
const half=v=>{const f=new Float32Array(1),i=new Int32Array(f.buffer);f[0]=v;const x=i[0],s=(x>>16)&0x8000;let e=((x>>23)&255)-112,m=(x>>12)&0x7ff;if(e<=0)return s;if(e>30)return s|0x7bff;return (s|(e<<10)|(m>>1))+(m&1);};
const CRL=44,CRN=3072,HM=.045;                      /* the crust tile: metres, dots, and the height that is 1 */
const bake=(name,w,h,fmt,fs,opt={},uni={},tex={})=>{const T=G.texture(w,h,fmt,Object.assign({mips:true,wrap:'repeat',aniso:8},opt)),fb=G.target([T]),P=G.program('salt '+name,FSV,fs,opt.defs||{});G.use(P);for(const k in uni)G.uni(P,k,uni[k]);G.tex(P,tex);
  gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);G.bind(fb);G.fullscreen();if(opt.mips!==false){gl.bindTexture(gl.TEXTURE_2D,T.t);gl.generateMipmap(gl.TEXTURE_2D);}G.delTarget(fb);return T;};
/* noise that repeats every n cells */
const TILE=`float hh(vec2 p,float n,float k){p=mod(p,n);vec3 q=fract(vec3(p.xyx)*.1031+k*.137);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h2(vec2 p,float n,float k){return vec2(hh(p,n,k),hh(p+vec2(37.,91.),n,k+3.7));}
float tn(vec2 p,float n,float k){vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(hh(i,n,k),hh(i+vec2(1,0),n,k),u.x),mix(hh(i+vec2(0,1),n,k),hh(i+vec2(1,1),n,k),u.x),u.y);}
/* pans of very different sizes: a cell's weight pushes its walls out. x distance to the wall, y how lopsided the wall is, z the cell's number */
vec3 pans(vec2 p,float n,float k,float wt){vec2 i0=floor(p),f=fract(p),mr=vec2(0.),mg=vec2(0.);float md=9.,mw=0.;
  for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){vec2 g=vec2(i,j),o=.12+.76*h2(i0+g,n,k),r=g+o-f;float w=wt*hh(i0+g+vec2(11.,5.),n,k+9.),d=dot(r,r)-w;if(d<md){md=d;mr=r;mg=g;mw=w;}}
  float ed=9.,s=0.;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){vec2 g=mg+vec2(i,j),o=.12+.76*h2(i0+g,n,k),r=g+o-f,q=r-mr;float l=dot(q,q);if(l<1e-5)continue;float w=wt*hh(i0+g+vec2(11.,5.),n,k+9.),e=((dot(r,r)-w)-(dot(mr,mr)-mw))/(2.*sqrt(l));if(e<ed){ed=e;s=hh(i0+mg+i0+g,n,k+21.)-.5;}}
  return vec3(ed,s,hh(i0+mg,n,k+5.));}
`;
const CRUST=`in vec2 vT;out vec4 o;${TILE}
void main(){const float L=${CRL}.;vec2 m=vT*L;
  /* every wall wanders a little: big bends, small ones, crumbs */
  vec2 w=(vec2(tn(m*.5,L*.5,1.),tn(m*.5,L*.5,2.))-.5)*.5+(vec2(tn(m*2.,L*2.,3.),tn(m*2.,L*2.,4.))-.5)*.13+(vec2(tn(m*8.,L*8.,5.),tn(m*8.,L*8.,6.))-.5)*.030;
  vec3 a=pans((m+w)*.5,L*.5,1.,.42),b=pans((m*1.+w*1.6)*1.5,L*1.5,2.,.30);
  float ea=a.x*2.,eb=b.x/1.5,n1=tn(m*1.,L,7.),n2=tn(m*4.,L*4.,8.),n3=tn(m*12.,L*12.,9.),n4=tn(m*32.,L*32.,10.),n5=tn(m*72.,L*72.,11.),big=tn(m*.25,L*.25,12.);
  /* the big walls: a few centimetres wide, lopsided, broken off here and there, lumps along them */
  vec2 m2=vec2(m.x+m.y,m.y-m.x);float lu=mix(tn(m2*4.,L*4.,31.),mix(tn(m2*11.,L*11.,32.),n3,.45),smoothstep(.25,.75,tn(m*1.5,L*1.5,33.)));   /* lumps of every size, laid askew, or a wall looks like a rope */
  float wd=mix(.030,.105,n1*n1)*(.55+1.0*n2)*(.80+.4*lu),al=smoothstep(.12,.62,tn(m*.75,L*.75,13.)*.6+n1*.4),t=clamp(ea/wd,0.,1.),pr=(1.-t)*(1.-t)*(1.+2.*t),cr=.46+.46*lu+.34*(n4-.5)+.34*(n5-.5);
  float hr=mix(.10,.86,al*(.45+.55*n2))*pr*cr;
  /* loose crumbs fallen beside them */
  float cb=smoothstep(.62,.80,n4*.6+n3*.4+.18*(1.-smoothstep(0.,.16,ea)))*(1.-smoothstep(.05,.22,ea))*.15;
  /* finer cracks inside some of the pans, hardly raised */
  float wb=mix(.012,.030,n2),tb=clamp(eb/wb,0.,1.),pb=(1.-tb)*(1.-tb)*(1.+2.*tb)*smoothstep(.42,.80,tn(m*.5,L*.5,14.)*.7+n2*.3+.22*(a.z-.5));
  float h=.10+hr+cb+pb*(.10+.12*n3)+(n2-.5)*.035+(n3-.5)*.030+(n4-.5)*.022+(n5-.5)*.014+.05*(big-.5)-.030*smoothstep(0.,.5,ea);
  h=clamp(h,0.,1.);
  /* colour: each pan its own white, tan where the mud shows through, fresh salt along the walls */
  float mud=smoothstep(.50,.86,tn(m*.5+vec2(3.),L*.5,15.)*.55+tn(m*3.,L*3.,16.)*.28+.17*a.z)*smoothstep(.05,.4,ea);
  float c=.70+.12*(a.z-.5)+.10*(n2-.5)+.10*(n3-.5)+.06*(n5-.5)+.22*pr*(.6+.8*n4)+.03*pb-.12*smoothstep(1.2,2.2,ea/wd)*(1.-smoothstep(2.2,5.,ea/wd))*al;
  o=vec4(h,clamp(c,0.,1.),mud,h*h);}`;
/* its slopes, and how sunk-in each place is */
const CRUST2=`in vec2 vT;out vec4 o;uniform sampler2D uA;void main(){ivec2 s=textureSize(uA,0),p=ivec2(gl_FragCoord.xy);
#define H(x,y) texelFetch(uA,(p+ivec2(x,y)+s)%s,0).r
  float k=${(HM/(CRL/CRN)/2).toFixed(4)};vec2 g=vec2(H(1,0)-H(-1,0),H(0,1)-H(0,-1))*k;float a=0.;for(int i=0;i<8;i++){float w=float(i)*.785;a+=H(int(round(cos(w)*4.)),int(round(sin(w)*4.)));}
  float c=(a/8.-H(0,0))*6.;o=vec4(g*.4+.5,clamp(1.-c,0.,1.),1.);}`;
/* a hand's breadth of crystals: slope, height, and one number each for the glitter */
const GRAIN=`in vec2 vT;out vec4 o;${TILE}
float H(vec2 m){vec2 w=(vec2(tn(m*31.,31.,5.),tn(m*31.,31.,6.))-.5)*.035;vec3 a=pans((m+w)*38.,38.,3.,.5),b=pans((m+w)*96.,96.,4.,.5);float lump=tn(m*7.,7.,1.)*.4+tn(m*17.,17.,2.)*.3+tn(m*43.,43.,8.)*.2+tn(m*110.,110.,9.)*.1,big=smoothstep(.55,.95,a.z)*smoothstep(0.,.42,a.x);
  return clamp(.62*lump+.30*big*(.6+.4*tn(m*110.,110.,11.))+.16*smoothstep(.35,1.,b.z)*smoothstep(0.,.35,b.x),0.,1.);}
void main(){vec2 m=vT;float e=1./512.,h=H(m);vec2 g=vec2(H(m+vec2(e,0.))-H(m-vec2(e,0.)),H(m+vec2(0.,e))-H(m-vec2(0.,e)))*.5;o=vec4(g*3.+.5,h,pans(m*96.,96.,4.,.5).z);}`;
/* what the spray tears along: R lumps, G a web of threads, B drops, A long combed streaks */
const TEAR=`in vec2 vT;out vec4 o;${TILE}
void main(){vec2 m=vT;vec2 w=(vec2(tn(m*7.,7.,1.),tn(m*7.,7.,2.))-.5)*.10;float f=tn(m*6.,6.,3.)*.42+tn(m*14.,14.,4.)*.28+tn(m*31.,31.,5.)*.18+tn(m*66.,66.,6.)*.12;
  vec3 a=pans((m+w)*vec2(11.,11.),11.,5.,.35),b=pans((m+w*1.4)*27.,27.,6.,.35);float web=max(1.-smoothstep(.02,.17,a.x),.75*(1.-smoothstep(.02,.20,b.x)));
  float d=0.;for(int k=0;k<3;k++){float n=k==0?22.:k==1?43.:76.;vec2 p=m*n,i=floor(p),q=fract(p)-.5;vec2 r=(h2(i,n,7.+float(k))-.5)*.6;float s=.10+.24*pow(hh(i,n,8.+float(k)),2.);d=max(d,(1.-smoothstep(s*.55,s,length(q-r)))*step(.35,hh(i,n,9.+float(k))));}
  float st=tn(m*vec2(1.,1.)*vec2(4.,38.),38.,12.)*.55+tn(m*vec2(9.,90.),90.,13.)*.45;o=vec4(f,web,d,st);}`;
/* The waves a pressed line (a wheel's track) or a pressed spot (a landing) sends out over water this deep, worked out from how fast each
   length of wave runs (gravity, surface tension, the bottom) and how soon it dies: for every distance and every moment since.
   R the slope away from the line, G how curved the water is there (for the light it gathers on the floor) */
const WD=3,WT=7,RD=4.2;                             /* metres and seconds the pictures reach */
const waves=(ring,H)=>{const nx=ring?768:1024,ny=256,N=360,dk=.8,gx=9.81,sg=7.3e-5,J1=x=>{const a=Math.abs(x);if(a<8){const y=x*x;return x*(72362614232+y*(-7895059235+y*(242396853.1+y*(-2972611.439+y*(15704.4826+y*-30.16036606)))))/(144725228442+y*(2300535178+y*(18583304.74+y*(99447.43394+y*(376.9991397+y)))));}const z=8/a,y=z*z,q=a-2.356194491;return Math.sign(x)*Math.sqrt(.636619772/a)*(Math.cos(q)*(1+y*(.00183105+y*-.00003516396))-z*Math.sin(q)*(.04687499995+y*-.0002002690873));},
    S=new Float32Array(nx*N),C=new Float32Array(nx*N),X=ring?RD:WD;
  for(let i=0;i<nx;i++)for(let j=0;j<N;j++){const k=(j+.5)*dk,x=(i+.5)/nx*X;if(ring){S[i*N+j]=J1(k*x);C[i*N+j]=(k*x<.02?.5:J1(k*x+.04)-J1(k*x-.04))/(k*x<.02?1:.08);}else{S[i*N+j]=Math.sin(k*x);C[i*N+j]=Math.cos(k*x);}}
  const o=new Float32Array(nx*ny*2),A=new Float32Array(N);let pk=0;
  for(let t=0;t<ny;t++){const T=(t+.5)/ny*WT;for(let j=0;j<N;j++){const k=(j+.5)*dk,w=Math.sqrt((gx*k+sg*k*k*k)*Math.tanh(k*H)),a=ring?.040:.022,sp=(k*a)*Math.exp(-k*a)+.10*(k*a*.35)*Math.exp(-k*a*.35);A[j]=sp*Math.cos(w*T)*Math.exp(-(.30+.0016*k+2.4e-6*k*k)*T)*k*(ring?k*.08:1);}
    for(let i=0;i<nx;i++){let s=0,c=0;for(let j=0,q=i*N;j<N;j++){s+=A[j]*S[q+j];c+=A[j]*C[q+j]*(j+.5)*dk;}const u=(t*nx+i)*2;o[u]=-s;o[u+1]=-c;if(T>.25)pk=Math.max(pk,Math.abs(s));}}
  const h=new Uint16Array(nx*ny*2);for(let i=0;i<h.length;i+=2){h[i]=half(o[i]/pk);h[i+1]=half(o[i+1]/pk);}
  const T=G.texture(nx,ny,'rg16f',{mips:true,aniso:4});G.upload(T,h);gl.generateMipmap(gl.TEXTURE_2D);return T;};
const make=()=>{const key=[CRUST,CRUST2,GRAIN,TEAR].join().length+'/'+CRN;if(W.key===key)return;for(const k of ['crA','crB','grain','tear','line','ring'])G.del(W[k]);
  W.crA=bake('crust',CRN,CRN,'rgba8',CRUST);W.crB=bake('crust slopes',CRN,CRN,'rgba8',CRUST2,{},{},{uA:W.crA});W.grain=bake('grain',512,512,'rgba8',GRAIN);W.tear=bake('tear',1024,1024,'rgba8',TEAR,{aniso:4});W.line=waves(false,.02);W.ring=waves(true,.022);W.key=key;};

/* ---------- wind ripples: two squares of real waves, added up afresh for every picture ----------
   Each wave runs at its own true speed. x,z slope, how curved, and the mean square of the slope: far off, where a dot covers many waves,
   that last one says how rough the water is there */
const RN=256,RW=40,RIP=[{L:1.7,lo:4,hi:36,sp:1.05,f:1.5},{L:15,lo:2,hi:30,sp:.62,f:2.3}];
const RIPFS=`in vec2 vT;out vec4 o;uniform vec4 uW[${RW}];void main(){vec2 s=vec2(0.);float c=0.;for(int i=0;i<${RW};i++){vec4 w=uW[i];float a=6.2831853*dot(w.xy,vT)+w.w,S=sin(a),k=w.z;s+=w.xy*(-S*k);c-=dot(w.xy,w.xy)*cos(a)*k;}o=vec4(s,c,dot(s,s));}`;
const rnd=a=>()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const rips=(t,wind)=>{if(!W.rp){W.rp=G.program('salt ripples',FSV,RIPFS);W.rip=RIP.map(()=>{const T=G.texture(RN,RN,'rgba16f',{mips:true,wrap:'repeat',aniso:8});return {T,fb:G.target([T])};});}
  const a0=Math.atan2(wind[1],wind[0]);RIP.forEach((r,q)=>{const R0=rnd(91+q),w=new Float32Array(RW*4);let sum=0;for(let i=0;i<RW;i++){const u=(i+R0())/RW,n=r.lo*Math.pow(r.hi/r.lo,u),a=a0+(R0()+R0()+R0()-1.5)*r.sp*1.6,nx=Math.round(n*Math.cos(a)),ny=Math.round(n*Math.sin(a)),m=Math.hypot(nx,ny)||1,k=TA*m/r.L,om=Math.sqrt((9.81*k+7.3e-5*k*k*k)*Math.tanh(k*.025)),s=Math.pow(m/r.lo,-r.f*.5)/m;
      w.set([nx||(ny?0:1),ny,s,R0()*TA-om*t],i*4);sum+=s*s*m*m/2;}
    /* the mean square slope of each square is 1; the painter says how much of it there is */
    const g=1/Math.sqrt(sum);for(let i=0;i<RW;i++)w[i*4+2]*=g;r.g=g;const P=G.use(W.rp);G.uni(P,'uW',w);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);G.bind(W.rip[q].fb);G.fullscreen();gl.bindTexture(gl.TEXTURE_2D,W.rip[q].T.t);gl.generateMipmap(gl.TEXTURE_2D);});};

/* ---------- what the wheels have done to the water: ribbons behind them, rings where something fell ----------
   Drawn into a picture the size of the film's, seen from the same lens. Everything in it simply adds up.
   R,G slope of the water; B how churned it is; A how much of it has been pushed aside */
const WKV=`layout(location=0) in vec4 aA;layout(location=1) in vec4 aB;uniform mat4 uVP;uniform float uY;out vec4 vA;out vec4 vB;void main(){vA=aA;vB=aB;gl_Position=uVP*vec4(aA.x,uY,aA.y,1.);}`;
const WKF=`in vec4 vA;in vec4 vB;out vec4 o;uniform sampler2D uL;uniform sampler2D uTear;
void main(){float d=vA.z,t=max(vA.w,0.),m=vB.z,amp=vB.w;if(amp<=0.)discard;float s=sign(d);vec2 n=normalize(vB.xy);
  /* no two hand's breadths of the track press alike: the lines run uneven, break and fade */
  vec4 q=textureLod(uTear,vec2(m*.19,s*.21+.31),1.5),q2=textureLod(uTear,vec2(m*.047+.4,s*.17+.6),0.);
  float a=abs(d)+(q.r-.5)*.16*smoothstep(0.,.5,t)+(q2.r-.5)*.30*smoothstep(.3,3.,t);
  vec2 l=texture(uL,vec2(a/${WD.toFixed(2)},t/${WT.toFixed(2)})).rg;float k=amp*(.45+1.1*q.r)*(.55+.9*q2.r)*(1.-smoothstep(${(WD-.6).toFixed(2)},${WD.toFixed(2)},abs(d)))*(1.-smoothstep(${WT-2}.,${WT.toFixed(2)},t));
  float ch=exp(-pow(d/(.20+.17*t),2.))*exp(-t*.75),gone=exp(-pow(d/.17,2.))*(1.-smoothstep(.10,.75,t));
  o=vec4(n*s*l.r*k*smoothstep(0.,.07,t),ch*min(amp*1.3,1.5),gone*min(amp*1.5,1.));}`;
const RGF=`in vec4 vA;in vec4 vB;out vec4 o;uniform sampler2D uL;uniform sampler2D uTear;
void main(){vec2 e=vB.xy;float r=length(e),t=vA.z,amp=vA.w,seed=vB.z;if(r>${RD.toFixed(2)}||t<=0.)discard;vec2 n=e/max(r,1e-3);float an=atan(n.y,n.x)*.1591549;
  vec4 q=textureLod(uTear,vec2(an*2.+seed,seed*.37),2.),q2=textureLod(uTear,vec2(an+seed*.7,seed),3.);
  float a=max(r+(q2.r-.5)*.34*smoothstep(0.,2.,t)+(q.r-.5)*.08,.001);vec2 l=texture(uL,vec2(a/${(RD*2.6).toFixed(2)},t/${WT.toFixed(2)})).rg;   /* a truck is a big stone: its rings are 2.6 times as wide as a pebble's, and run as much faster */
  float k=amp*(.5+q.r)*(1.-smoothstep(${(RD-1).toFixed(2)},${RD.toFixed(2)},r))*(1.-smoothstep(${(WT-2.5).toFixed(2)},${WT.toFixed(2)},t));
  o=vec4(n*l.r*k*smoothstep(0.,.1,t),exp(-pow(r/(.35+.3*t),2.))*exp(-t*2.4)*min(amp*.3,1.4),exp(-pow(r/(.30+.5*min(t,.5)),2.))*(1.-smoothstep(.15,1.1,t))*min(amp*.3,1.));}`;
const NS=60,dyn=(n,idx)=>{const vao=gl.createVertexArray(),b=[0,1].map(()=>gl.createBuffer());gl.bindVertexArray(vao);b.forEach((f,i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,f);gl.bufferData(gl.ARRAY_BUFFER,n*16,gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,0,0);});
  if(idx){const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,idx,gl.STATIC_DRAW);}gl.bindVertexArray(null);return {vao,put(a,B,m){gl.bindBuffer(gl.ARRAY_BUFFER,b[0]);gl.bufferSubData(gl.ARRAY_BUFFER,0,a.subarray(0,m*4));gl.bindBuffer(gl.ARRAY_BUFFER,b[1]);gl.bufferSubData(gl.ARRAY_BUFFER,0,B.subarray(0,m*4));}};};
/* the wheels of a truck in its own frame: ahead, right */
const WHEELS=[[1.53,-.87],[1.53,.87],[-1.36,-.87],[-1.36,.87]];
/* where a truck's middle was at stunt time s, which way it faced, how fast it went, and whether its wheels were on the water */
const was=(F,s)=>{const y=F._y,c=F.at(s);F._y=y;c.fly=F.air.some(a=>s>a.a+.03&&s<a.b);c.on=!c.fly&&inBox(c.x,c.z);c.w=c.on?1:0;for(const a of F.air)if(s>a.b)c.w*=ss(0,.13,s-a.b);else if(s>a.a-.05)c.w*=1-ss(-.05,.03,s-a.a);return c;};
/* how many metres a truck has gone since stunt time 0: the unevenness of its track is pinned to this, and stays where it was laid */
const ODO=new WeakMap(),odo=(F,s)=>{let q=ODO.get(F);if(!q)ODO.set(F,q={a:[0],b:[0]});const n=Math.floor(Math.abs(s)*40)+1,g=s<0?-1:1,L=s<0?q.b:q.a;while(L.length<=n){const k=L.length,a=was(F,g*(k-1)/40),b=was(F,g*k/40);L.push(L[k-1]+g*Math.hypot(b.x-a.x,b.z-a.z));}const u=Math.abs(s)*40;return mix(L[n-1],L[n],u-(n-1));};
/* everything that has fallen in and still shows: the landings of the trucks, and what the film asked for */
const falls=s=>{const o=[];K.F&&K.F.forEach((F,i)=>{for(const a of F.air)if(a.b<=s&&s-a.b<WT){const c=F.at(a.b+.01),e=F.at(a.b-.02),q=cl((a.b-a.a)*(a.g||9.81)/2/7.7,.25,1.7)*(a.wet??1);if(!inBox(c.x,c.z))continue;const f=[Math.cos(c.yaw),-Math.sin(c.yaw)];
      WHEELS.forEach((w,k)=>o.push({x:c.x+f[0]*w[0]-f[1]*w[1],z:c.z+f[1]*w[0]+f[0]*w[1],q:q*(k<2?.85:1),at:a.b+(k<2?.03:0),seed:(i*7+k*3+Math.abs(a.b*13.7))%31,v:[e.vx,e.vz]}));}});
  for(const h of K.hitsOnWater)if(h.at<=s&&s-h.at<WT)o.push(h);return o;};
K.floodHit=(x,z,q=1,at=K.s,v=[0,0])=>{const L=K.hitsOnWater;if(!L.some(h=>Math.abs(h.x-x)<.02&&Math.abs(h.z-z)<.02&&Math.abs(h.at-at)<.02))L.push({x,z,q,at,seed:Math.abs(x*3.1+z*7.7+at*13.7)%31,v});};
/* the kit's splash only knows the game's own lakes: on the salt it is a truck's four wheels falling in */
const sp0=K.splash.__s0||K.splash;K.splash=(t,k=1)=>{if(!inBox(t.p[0],t.p[2],par()))return sp0(t,k);t.wheels.forEach((w,i)=>K.floodHit(w.cp[0],w.cp[2],k*(i<2?.9:1.05),K.s,[t.v[0],t.v[2]]));};K.splash.__s0=sp0;
const wakes=(U,p,s)=>{const w=R.iw,h=R.ih;if(!W.wkT||W.wkT.w!==w||W.wkT.h!==h){if(W.wkT){G.del(W.wkT);G.delTarget(W.wkF);}W.wkT=G.texture(w,h,'rgba16f',{filter:'nearest'});W.wkF=G.target([W.wkT]);}
  if(W.wkK!==WKV+WKF+RGF){W.wkK=WKV+WKF+RGF;W.wkP=G.program('salt wakes',WKV,WKF);W.rgP=G.program('salt rings',WKV,RGF);}
  if(!W.rib){const id=[],MX=6*4;for(let r=0;r<MX;r++)for(let i=0;i<NS-1;i++){const a=(r*NS+i)*2;id.push(a,a+1,a+2,a+1,a+3,a+2);}W.rib=dyn(MX*NS*2,Uint16Array.from(id));W.rA=new Float32Array(MX*NS*8);W.rB=new Float32Array(MX*NS*8);
    const q=[];for(let i=0;i<64;i++)q.push(i*4,i*4+1,i*4+2,i*4+2,i*4+1,i*4+3);W.rgs=dyn(256,Uint16Array.from(q));W.qA=new Float32Array(1024);W.qB=new Float32Array(1024);}
  G.bind(W.wkF);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);if(!p.wake)return;
  gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
  const A=W.rA,B=W.rB;let n=0;
  for(const F of K.F.slice(0,6)){const H=[];let m=0;for(let i=0;i<NS;i++){const u=i/(NS-1),t=WT*(.12*u+.88*u*u),c=was(F,s-t);c.t=t;if(i)m-=Math.hypot(c.x-H[i-1].x,c.z-H[i-1].z);c.m=m;H.push(c);}
    const run=odo(F,s);
    for(const [ox,oz] of WHEELS){const o=n*NS*8,P=H.map(c=>{const a=Math.cos(c.yaw),b=-Math.sin(c.yaw);return [c.x+a*ox-b*oz,c.z+b*ox+a*oz];});
      for(let i=0;i<NS;i++){const c=H[i],a=P[Math.max(0,i-1)],b=P[Math.min(NS-1,i+1)];let tx=a[0]-b[0],tz=a[1]-b[1];const l=Math.hypot(tx,tz);if(l<1e-3){tx=Math.cos(c.yaw);tz=-Math.sin(c.yaw);}else{tx/=l;tz/=l;}
        const wd=Math.min(WD,.42+.52*c.t),am=c.w*ss(.4,4,c.v)*(.5+.5*Math.min(1,c.v/18))*p.wake;
        for(let k=0;k<2;k++){const e=k?1:-1,q=o+(i*2+k)*4;A[q]=P[i][0]-tz*e*wd-RO[0];A[q+1]=P[i][1]+tx*e*wd-RO[2];A[q+2]=e*wd;A[q+3]=c.t;B[q]=-tz;B[q+1]=tx;B[q+2]=run+c.m+oz*9.3;B[q+3]=am;}}
      n++;}}
  if(n){W.rib.put(A,B,n*NS*2);const P=G.use(W.wkP);G.uni(P,'uVP',U.uVP);G.uni(P,'uY',p.lev);G.tex(P,{uL:W.line,uTear:W.tear});gl.bindVertexArray(W.rib.vao);gl.drawElements(gl.TRIANGLES,n*(NS-1)*6,gl.UNSIGNED_SHORT,0);}
  const f=falls(s).slice(-64);W.falls=f;if(f.length){f.forEach((h,i)=>{const t=s-h.at,r=Math.min(RD,1+1.7*t);for(let k=0;k<4;k++){const x=(k&1?r:-r),z=(k&2?r:-r),q=i*16+k*4;W.qA.set([h.x+x-RO[0],h.z+z-RO[2],t,h.q*p.wake*3.2],q);W.qB.set([x,z,h.seed,0],q);}});W.rgs.put(W.qA,W.qB,f.length*4);const P=G.use(W.rgP);G.uni(P,'uVP',U.uVP);G.uni(P,'uY',p.lev);G.tex(P,{uL:W.ring,uTear:W.tear});gl.bindVertexArray(W.rgs.vao);gl.drawElements(gl.TRIANGLES,f.length*6,gl.UNSIGNED_SHORT,0);}
  gl.bindVertexArray(null);gl.disable(gl.BLEND);};

/* ---------- the mirror picture: everything that stands on the water, drawn once more upside down ----------
   The camera's own matrix times "flip about the water", so a thing's reflection falls on the very dot where flat water would show it.
   The near plane is laid along the water: what is under it (tyres' feet, the sunk part of a prop) is not mirrored */
const mul4=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++){let s=0;for(let k=0;k<4;k++)s+=a[k*4+r]*b[c*4+k];o[c*4+r]=s;}return o;};
const flip=y=>new Float32Array([1,0,0,0, 0,-1,0,0, 0,0,1,0, 0,2*y,0,1]);
const xf=(m,v)=>[0,1,2,3].map(r=>m[r]*v[0]+m[4+r]*v[1]+m[8+r]*v[2]+m[12+r]*v[3]);
const mirror=(self,U,texs,p)=>{const w=Math.round(R.iw*p.res),h=Math.round(R.ih*p.res);if(!W.mT||W.mT.w!==w||W.mT.h!==h){for(const k of ['mT','mN','mV','mD'])G.del(W[k]);for(const k of ['mF','mS'])if(W[k])G.delTarget(W[k]);W.mT=G.texture(w,h,'rgba16f');W.mN=G.texture(w,h,'rgba16f');W.mV=G.texture(w,h,'rg16f');W.mD=G.texture(w,h,'depth32f',{filter:'nearest'});W.mF=G.target([W.mT,W.mN,W.mV],W.mD);W.mS=null;}
  if(!W.mS)W.mS=G.target([W.mT],W.mD);   /* the spray paints colour only, and may not be drawn into a picture of three layers */
  /* where the horizon lies in the picture: above it there is no water */
  let top=-1;for(const x of [-1,1]){const a=xf(U.uInvVP,[x,-1,1,1]),b=xf(U.uInvVP,[x,1,1,1]),ya=a[1]/a[3]-U.uCam[1],yb=b[1]/b[3]-U.uCam[1];if(ya<0)top=Math.max(top,yb<0?1:ya/(ya-yb)*2-1);}
  if(top<=-1){W.mir=0;return;}W.mir=1;const sh=Math.min(h,Math.ceil((top*.5+.5)*h)+6);
  const Y=flip(p.lev),VPm=mul4(U.uVP,Y),inv=mul4(Y,U.uInvVP),cam=[U.uCam[0],2*p.lev-U.uCam[1],U.uCam[2]];
  let al=1e9;for(const x of [-1,1])for(const y of [-1,1]){const q=xf(inv,[x,y,1,1]),X=q.map(v=>v/q[3]),wq=xf(VPm,X)[3],c=X[1]-p.lev;if(c>0)al=Math.min(al,2*wq/c);}if(al>1e8)al=8;
  const cut=Float32Array.from(VPm);for(let c=0;c<4;c++)cut[c*4+2]=al*[0,1,0,-p.lev][c]-VPm[c*4+3];
  const U2=Object.assign(W.U2||(W.U2={}),U,{uVP:cut,uVPnj:mul4(U.uVPnj,Y),uPrevVP:mul4(U.uPrevVP,Y),uCam:cam,uInvVP:inv,uView:mul4(U.uView,Y)});
  G.bind(W.mF);gl.enable(gl.SCISSOR_TEST);gl.scissor(0,0,w,sh);gl.clearColor(0,0,0,0);gl.clearDepth(1);gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.BLEND);gl.frontFace(gl.CW);
  const last=CAM.last,TK=[GAME.car,...(K.list||[])],kept=TK.map(t=>t&&t.drawPrev);try{CAM.last=Object.assign({},last,{VPw:toWorld(cut)});MLR.frT=null;
    TK.forEach((t,i)=>{if(t&&W.was&&W.was[i])t.drawPrev=W.was[i];});   /* where each was a picture ago: the first drawing has already forgotten it */
    for(const q of R.extra)if(q!==self&&q.opaque&&(q!==LAND||p.land))q.opaque(R,U2,texs);
    gl.disable(gl.CULL_FACE);const Ps=G.use(R.P.sky);G.set(Ps,U2);mlVista(R,Ps);G.fullscreen();
    gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);for(const q of R.extra)if(q!==self&&q.glass)q.glass(R,U2,texs);
    if(W.spray){G.bind(W.mS);gl.enable(gl.SCISSOR_TEST);gl.scissor(0,0,w,sh);W.spray(U2,texs,W.mS,true);}
  }finally{CAM.last=last;TK.forEach((t,i)=>{if(t)t.drawPrev=kept[i];});MLR.frT=null;gl.frontFace(gl.CCW);gl.disable(gl.SCISSOR_TEST);gl.disable(gl.BLEND);gl.depthMask(true);}};

/* ---------- the sheet itself ---------- */
/* the game's light sums, with two things of our own: what is under the water is lit by its own slope, the shine by the water's; and a ring
   lamp gives no false spot on calm water (there the ring itself is mirrored) */
/* light that comes in low mostly glances off the water: getIn is what gets through to the ground */
const LIT=()=>{let s='float gWet=0.;\nfloat getIn(float c){float p=1.-clamp(c,0.,1.),q=p*p;return 1.-.98*q*q*p;}\n'+GL.LIGHTING.split("c=(s.diff*(1.0-F)*(1.0/PI)+sp)*NoL;\n    /*").join("c=s.diff*(1.0-F)*(1.0/PI)*max(dot(s.Nc,L),0.)*mix(1.,getIn(L.y),gWet)+sp*NoL;\n    /*");s=s.split('if(type==3){').join('if(type==3){s.spec*=gRing;').replace('vec3 evalRec(','float gRing=1.;\nvec3 evalRec(');return s;};
const SFV=`layout(location=0) in vec3 aP;uniform mat4 uVP;uniform mat4 uVPnj;uniform mat4 uPrevVP;uniform float uY;uniform vec4 uBox;out vec3 vP;out vec4 vCur;out vec4 vPrev;
void main(){vP=vec3(mix(uBox.x,uBox.y,aP.x),uY,mix(uBox.z,uBox.w,aP.z));vec4 w=vec4(vP,1.);gl_Position=uVP*w;vCur=uVPnj*w;vPrev=uPrevVP*w;}`;
const SF=()=>GL.FRAME+GL.NOISE+GL.PACK+K.GL_SKY+LIT()+GL.SHADE+`
in vec3 vP;in vec4 vCur;in vec4 vPrev;layout(location=0) out vec4 oCol;
#ifndef PROBE
layout(location=1) out vec4 oNrm;layout(location=2) out vec2 oVel;
#endif
uniform float uY;uniform vec4 uA;      /* water over the pans, how uneven the ground, ripples, what is left between the paws */
uniform vec4 uB;                       /* rims, clearness, mirror, swell */
uniform vec3 uTint,uSalt;uniform vec2 uOrgW,uC0,uR0,uR1,uG0;uniform vec4 uWind;uniform vec3 uRG;uniform float uMirOn,uShut;
uniform sampler2D uCA,uCB,uGr,uRip0,uRip1,uWake,uMir,uMirV;
#define HM ${HM}
vec3 fogOver(vec3 col,vec3 P,float vd){float far=max(vd-160.,0.),a=1.-exp(-uFogDen*exp(-max(P.y,0.)*uFogFall)*far);if(a<=.002)return col;vec3 h=normalize(vec3(P.x-uCam.x,.02*vd,P.z-uCam.z));return mix(col,mix(uFogCol,uSkyOn>.5?skyDome(h,4.):uSkyHor,smoothstep(160.,700.,vd)),a);}
/* how much of the sky water gives back: real water, a little helped when looking down at it, as a polished picture would */
float fres(float c){float p=1.-clamp(c,0.,1.),q=p*p;return .045+.955*q*q*mix(p,1.,.35);}
/* the light the whole sky throws on the ground */
vec3 skyFill(float up){return mix(uAmbDn,mix(uAmbUp,uSkyHor*.36+uSkyZen*.64,.55),up);}
#ifdef PROBE
/* in the little mirror box round the truck: only what its paint shows of the water */
void main(){vec3 E=uCam-vP;float d=length(E);vec3 V=E/d,R=reflect(-V,vec3(0,1,0));float F=clamp(fres(V.y)*uB.z,0.,1.);vec3 sky=uSkyOn>.5?skyDome(R,2.):mix(uSkyHor,uSkyZen,saturate(R.y*2.));
  Surf s;s.P=vP;s.V=V;s.N=vec3(0,1,0);s.Nc=s.N;s.diff=uSalt*.8;s.F0=vec3(.02);s.rough=.3;s.ao=1.;s.clear=0.;s.clearR=.05;s.spec=0.;s.trans=0.;vec3 f=directAll(s,gl_FragCoord.xy,d)+skyFill(1.)*s.diff;oCol=vec4(fogOver(mix(f,sky,F),vP,d),1.);}
#else
/* what the mirror picture shows for a ray leaving P in direction R: how far off the thing is comes from the picture itself, so a wheel's
   foot hardly bends and the far shore bends a lot */
/* a wave square read smoothly: near the lens its dots are bigger than the picture's, and a mirror shows every corner between them */
vec4 soft4(sampler2D T,vec2 u,float f){float n=float(textureSize(T,0).x);if(f>1.2/n)return texture(T,u);vec2 p=u*n-.5,i=floor(p),q=p-i,q2=q*q,q3=q2*q;vec2 w0=(1.-3.*q+3.*q2-q3)/6.,w1=(4.-6.*q2+3.*q3)/6.,w3=q3/6.,w2=1.-w0-w1-w3,a=w0+w1,b=w2+w3;vec2 A=(i-.5+w1/a)/n,B=(i+1.5+w3/b)/n;
  return (textureLod(T,vec2(A.x,A.y),0.)*a.x+textureLod(T,vec2(B.x,A.y),0.)*b.x)*a.y+(textureLod(T,vec2(A.x,B.y),0.)*a.x+textureLod(T,vec2(B.x,B.y),0.)*b.x)*b.y;}
vec2 mirAt(vec3 P,vec3 R,float D){vec4 q=uVP*vec4(P+vec3(R.x,-R.y,R.z)*D,1.);return q.xy/max(q.w,.01)*.5+.5;}
float rimT=0.,run=0.;   /* run: this spot rushes past, and is smeared here, not by the game */
/* how far the crust stands out of the water at a place, crumbs and all */
float lodA=0.,lodG=1.;
float rimAt(vec2 cb,vec2 X,vec2 d,float lev){float e=textureLod(uCA,(cb+d)/${CRL}.,lodA).r*HM*uB.x-lev;if(e>-.008)e+=(textureLod(uGr,(X+uG0+d)/.62,lodG).b-.45)*.011;return e;}
uniform vec4 uPanV;
void main(){if(uPanV.w>0.&&length(vP.xz-uPanV.xz)<uPanV.w-2.)discard;   /* the steel valley holds no water */
  vec3 E=uCam-vP;float dist=length(E);vec3 V=E/dist;vec2 X=vP.xz,wp=X+uOrgW,dx=dFdx(X),dy=dFdy(X);float fp=max(length(dx),length(dy)),fn=min(length(dx),length(dy));
  /* how far the ground slides past while the shutter is open: the crust is smoothed along that way here, so the camera's own blur finds nothing sharp to stutter over */
  vec2 vs=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5,sp=vs*uRes*uShut,mw=dx*sp.x+dy*sp.y;float mwl=length(mw);vec2 gx=dx,gy=dy;if(length(sp)>1.){vec2 d=mw/mwl,q=vec2(-d.y,d.x);float a=max(abs(dot(dx,d)),abs(dot(dy,d)))+mwl*.8,b=max(max(abs(dot(dx,q)),abs(dot(dy,q))),a/3.5);gx=d*a;gy=q*b;}
  vec4 wk=texelFetch(uWake,ivec2(gl_FragCoord.xy),0);
  /* ---- the water's face. Cat's paws: patches where the wind touches down, drawn out along it, drifting with it; between them it is glass */
  vec2 wd=uWind.xy,wq=vec2(dot(wp,wd),dot(wp,vec2(-wd.y,wd.x)));float tw=uWind.z;
  float g1=vn(vec2(wq.x*.011-tw*.016,wq.y*.027)+vn(wq*.021)*1.1),g2=vn(vec2(wq.x*.05-tw*.085,wq.y*.13)+4.*g1),g3=vn(vec2(wq.x*.21-tw*.42,wq.y*.42)+3.);
  float paw=smoothstep(.50,.78,g1*.55+g2*.33+g3*.12+.05);
  float am=uA.z*(uA.w+paw*(.55+.45*g2)*(1.-.7*smoothstep(500.,3000.,dist)));
  vec4 r0=vec4(0.),r1=soft4(uRip1,(X+uR1)/uRG.y,fp/uRG.y);
  if(fp<3.){vec2 u=(X+uR0)/uRG.x;vec4 a=soft4(uRip0,u,fp/uRG.x),b=soft4(uRip0,vec2(u.x*.73-u.y*.52,u.x*.52+u.y*.73)*.79+.37,fp/uRG.x);r0=vec4((a.xy+vec2(b.x*.73+b.y*.52,-b.x*.52+b.y*.73))*.707,(a.z+b.z)*.707,.5*(a.w+b.w));}else r0.w=1.;
  float ch=wk.b,k0=.050*am+.13*ch,k1=.026*am+.0055*uB.w;        /* root mean square slope of the small waves and the long ones */
  vec2 sl=r0.xy*k0+r1.xy*k1+wk.xy*.19;
  float s2=max(r0.w-dot(r0.xy,r0.xy),0.)*k0*k0+max(r1.w-dot(r1.xy,r1.xy),0.)*k1*k1+ch*ch*.003;   /* what is too small to see here */
  float cu=(r0.z*k0*6.2832/uRG.x+r1.z*k1*6.2832/uRG.y)*(1.-smoothstep(.01,.05,fp));
  if(fp<.2)cu+=.19*clamp(dot(dFdx(wk.xy),dx)/dot(dx,dx)+dot(dFdy(wk.xy),dy)/dot(dy,dy),-60.,60.)*(1.-smoothstep(.06,.2,fp));
  sl*=1.-.35*smoothstep(.0,.05,s2);
  vec3 N=normalize(vec3(-sl.x,1.,-sl.y));if(dot(N,V)<.01)N=normalize(N+V*(.02-dot(N,V)));
  float sg=sqrt(s2*.5);
  /* ---- the ground under it */
  float near=1.-smoothstep(500.,900.,dist),cover=0.,dep=uA.x,ao=1.,wetK=1.,spark=0.;vec3 alb=uSalt*.70,Nc=vec3(0,1,0);
  if(near>0.){
    vec2 bend=vec2(vn(wp*.031),vn(wp*.031+vec2(51.,17.)))*5.+vec2(vn(wp*.0083+3.),vn(wp*.0083+vec2(9.,77.)))*17.;
    float base=((vn(wp*.047+7.)*.6+vn(wp*.013+1.7)*.4+.16*vn(wp*.19))/1.16-.5)*2.;base*=abs(base)*.4+.8;
    float lev=uA.x-base*uA.y;lodA=max(0.,log2(fn/.0143));lodG=max(1.,log2(fn/.0012)+.5);                                /* how deep it is over the mean ground here */
    /* seen through the water the ground lies a little nearer, and wobbles with the ripples */
    float dep0=clamp(lev-.3*HM*uB.x,0.,.05);vec2 off=V.xz/max(sqrt(1.-.56*(1.-V.y*V.y)),.4)*.75*-dep0+sl*dep0*1.2;off*=1.-smoothstep(.02,.2,fp);
    /* close to the lens the rims really stand up: the line of sight is followed over them, down to the water */
    vec2 cb=X+uC0+bend;float rl=(1.-smoothstep(5.,11.,dist))*(1.-smoothstep(.02,.10,mwl)),top=HM*uB.x*.62-lev,hit=0.;rimT=0.;
    if(rl>0.&&top>0.){float T=top*rl/max(V.y,.07),st=T/14.,t=T,lo=t;for(int i=0;i<14;i++){float e=rimAt(cb,X,V.xz*t,lev);if(e>t*V.y/rl){for(int k=0;k<4;k++){float m=(t+lo)*.5;if(rimAt(cb,X,V.xz*m,lev)>m*V.y/rl)t=m;else lo=m;}hit=1.;off=V.xz*t;break;}lo=t;t-=st;if(t<=0.)break;}
      /* and the water shows their feet upside down */
      if(hit<.5)for(int i=1;i<11;i++){float q=T*float(i)/10.;rimT=max(rimT,smoothstep(-.0012,.0012,textureLod(uCA,(cb-V.xz*q)/${CRL}.,0.).r*HM*uB.x-lev-q*V.y/rl)*rl);}}
    vec2 cp=cb+off;vec2 uv=cp/${CRL}.,ux=gx/${CRL}.,uy=gy/${CRL}.;vec4 a=textureGrad(uCA,uv,ux,uy),b=textureGrad(uCB,uv,ux,uy);
    vec4 gr=vec4(.5,.5,.45,.5);float gk=1.-smoothstep(.0015,.012,fp);run=smoothstep(.012,.05,mwl);if(gk>0.)gr=mix(gr,textureGrad(uGr,(X+uG0+off)/.62,gx/.62,gy/.62),gk*(1.-.85*run));
    float mean=a.r*HM*uB.x,sd=sqrt(max(a.a-a.r*a.r,0.))*HM*uB.x*smoothstep(.006,.03,max(fp,mwl)),h=mean+(gr.b-.45)*mix(.0055,.011,rl);
    dep=lev-h;float wdt=max(length(b.rg-.5)*2.5*uB.x*fp*.6,.00025)+sd*1.25;cover=max(smoothstep(-wdt,wdt,-dep),hit);
    /* rushing past the lens a rim's edge is smeared like everything else: seven looks along the way it moved while the shutter was open */
    if(run>0.&&(cover>0.||sd>.0012)){vec2 d=mw/mwl,u=d*mwl/(6.*${CRL}.),w=vec2(-d.y,d.x)*max(fp,mwl/20.)/${CRL}.;float c=0.;for(int i=0;i<7;i++){vec4 e=textureGrad(uCA,uv+mw*((float(i)-3.)/7.)/${CRL}.,u,w);float g=.0012+1.5*HM*uB.x*sqrt(max(e.a-e.r*e.r,0.));c+=smoothstep(-g,g,e.r*HM*uB.x-lev);}cover=mix(cover,c/7.,run);}
    cover*=near;
    wetK=1.-smoothstep(.0008,.0045,h-lev)*(1.-smoothstep(.0,.01,sd)*.4);   /* the foot of a rim is soaked, its top is dry */
    float shade=.62+.55*a.g;alb=uSalt*shade;alb=mix(alb,alb*vec3(.86,.74,.60),a.b*.55);alb*=mix(1.,mix(.92,.78,cover)+mix(.17,.62,cover)*gr.b,gk);
    alb*=mix(1.05,.74,wetK);vec2 cs=(b.rg-.5)*2.5*uB.x*(1.-.55*run);cs+=(gr.rg-.5)*gk*mix(.28,2.6,cover);if(cover>0.&&dist<6.&&run<1.)cs+=(1.-run)*(textureGrad(uGr,(X+uG0+off).yx/.155,gx.yx/.155,gy.yx/.155).rg-.5)*1.6*cover*(1.-smoothstep(2.5,6.,dist));Nc=normalize(vec3(-cs.x,1.,-cs.y));ao=mix(1.,b.b,.8);
    spark=gk*cover*(1.-wetK)*step(.90,gr.a);
    /* a finger of water gathers what light falls through it into bright threads on the floor */
    float cau=1./clamp(1.+cu*max(dep,0.)*1.6,.45,2.2);alb*=mix(1.,cau,1.-cover);
    dep=max(dep,0.);}
  /* the wheels stir the bottom up and push the water aside: for a moment the crust shows wet and bare */
  float gone=clamp(wk.a,0.,1.)*(1.-cover);dep*=1.-.85*gone;alb*=1.-(.30*gone+.26*min(ch,1.))*(1.-cover);
  float F=clamp(fres(max(dot(N,V),V.y*.5)+.55*sg)*uB.z,0.,1.);F*=1.-.35*gone;
  float road=dep*(1.+1./max(V.y,.25));vec3 thru=exp(-uTint*road*2.2)*mix(1.,exp(-road*22.),1.-uB.y);
  /* ---- light on both */
  Surf s;s.P=vP+vec3(0.,.05*step(.01,cover),0.);s.V=V;s.ao=ao;s.clear=0.;s.clearR=.05;s.trans=0.;
  s.N=normalize(mix(N,Nc,cover));s.Nc=Nc;s.diff=alb*mix(thru,vec3(1.),cover);s.F0=vec3(mix(.02,.035,cover));
  s.rough=mix(clamp(sqrt(sqrt(4.*s2+.0002)),.055,.6),mix(.62,.42,wetK),cover);
  float rough2=smoothstep(.004,.030,sqrt(dot(sl,sl))*.7+sg);   /* on glassy water a lamp is mirrored, not smeared: the mirror picture has it */
  s.spec=mix(rough2*.40,1.,cover);gWet=1.-cover;gRing=mix((.10+.9*rough2)*2.5,1.,cover);   /* (.40: a lamp's streak in the water may not outshine the lamp) */
  float occ=carOcc(vP);s.ao*=mix(1.,occ,.75);
  vec3 col=directAll(s,gl_FragCoord.xy,dist),lit=col;
  col+=skyFill(.5+.5*Nc.y)*s.diff*s.ao*(1.-F*(1.-cover));
  if(spark>0.){float q=h12(floor((X+uG0)*103.)+floor(V.xz*9.));col+=spark*smoothstep(.93,1.,q)*(uSunCol*.8*gSunSh+uAmbUp*2.);}
  /* ---- the mirror */
  vec3 mir=vec3(0.);vec2 mv=vec2(0.);float wm=F*(1.-cover);
  if(uMirOn>.5&&wm>.003){vec3 R=reflect(-V,N);R.y=max(abs(R.y),.0008);vec2 u0=gl_FragCoord.xy/uRes;float w0=vCur.w,A0=textureLod(uMir,u0,0.).a,D0=A0>1.001?dist*max(A0/w0-1.,0.):4000.;
    vec2 u=mirAt(vP,R,D0);float A1=textureLod(uMir,u,0.).a,D=min(A1>1.001?dist*max(A1/w0-1.,0.):4000.,D0<3999.?max(D0,1.)*3.:4000.);
    /* where a dot covers many ripples the reflection is their crowd: a few looks, spread as they lean */
    int n=sg<.0012?1:sg<.006?4:7;float j=ign(gl_FragCoord.xy,uFrame),j2=fract(j*7.13+.37);
    for(int i=0;i<n;i++){vec3 q=R;if(n>1){float e=(float(i)+j)/float(n),rr=sqrt(-2.*log(max(1.-e*.985,.015))),an=6.2831853*(fract(float(i)*.61803+j2));vec2 o=sg*rr*vec2(cos(an),sin(an));vec3 Nk=normalize(vec3(-sl.x+o.x,1.,-sl.y+o.y));q=reflect(-V,Nk);q.y=max(abs(q.y),.0008);}
      vec2 v=mirAt(vP,q,D);vec4 c=textureLod(uMir,clamp(v,vec2(.002),vec2(.998)),0.);float cap=mix(400.,14.,smoothstep(.002,.02,sg));mir+=min(c.rgb,vec3(cap));if(i==0)mv=v;}
    mir/=float(n);
    /* a dry rim just beyond this spot stands in the way of the sky */
    if(rimT>0.)mir=mix(mir,uSalt*.85*(lit/max(lum(s.diff),.05)*.8+skyFill(.3)*.6),rimT);}
  col+=mir*wm;
  col=fogOver(col,vP,dist);
  if(any(isnan(col))||any(isinf(col)))col=vec3(0.);oCol=vec4(min(col,vec3(6e4)),clamp(vCur.w,0.,59000.));
  oNrm=vec4(octEnc(vec3(0,1,0)),.05,0.);   /* .05: the game's own corner shadows leave it alone, we have ours */
  /* what is mirrored moves as the thing mirrored moves, the crust as the crust: each dot is smeared and steadied as the one that shows more */
  oVel=wm>.10||run>.6?texture(uMirV,clamp(mv,vec2(.002),vec2(.998))).xy:vs;
}
#endif
`;
/*SPRAY*/
/* ---------- the spray ----------
   Nothing here remembers anything: every curtain, drop and puff knows when it left the wheel, and where it is now follows from that (a thrown
   thing slowed by the air). SW: the numbers of one truck's way over the last seconds, which all three read */
const hsh=(n,k)=>{let h=Math.imul(n^Math.imul(k+1,0x9E3779B1),0x85EBCA6B);h^=h>>>13;h=Math.imul(h,0xC2B2AE35);h^=h>>>16;return (h>>>0)/4294967296;};
const vn1=(x,k)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return hsh(i,k)*(1-u)+hsh(i+1,k)*u;};
const LM=2.6,DS=1/90,SW=(F,s)=>{const n=Math.ceil(LM/DS)+2,k0=Math.floor(s/DS)-n+2,o={k0,n,x:new Float64Array(n),z:new Float64Array(n),c:new Float32Array(n),d:new Float32Array(n),v:new Float32Array(n),on:new Uint8Array(n),w:new Float32Array(n),any:false};
  for(let i=0;i<n;i++){const c=was(F,(k0+i)*DS);o.x[i]=c.x;o.z[i]=c.z;o.c[i]=Math.cos(c.yaw);o.d[i]=-Math.sin(c.yaw);o.v[i]=c.v;o.on[i]=c.on?1:0;o.w[i]=c.w;if(c.on&&c.v>2)o.any=true;
    /* the way it goes, not the way it points, throws the water */
    o.gx=o.gx||new Float32Array(n);o.gz=o.gz||new Float32Array(n);o.gx[i]=c.v>.2?c.vx/c.v:o.c[i];o.gz[i]=c.v>.2?c.vz/c.v:o.d[i];}return o;};
const LAY=[{ /* the low wide curtain */ out:.50,out1:-.22,up:.05,up1:.27,fw:.42,k:1.5,T:.60},{ /* a steeper one behind it */ out:.30,out1:-.16,up:.10,up1:.40,fw:.32,k:1.9,T:.74},{ /* the plume straight up off the tread */ out:.14,out1:-.28,up:.30,up1:.16,fw:.40,k:2.1,T:.80}];
/* how hard a wheel throws at v metres a second: it soon has all the water there is */
const hard=v=>12.5*(1-Math.exp(-v/13));
const NT=30,NQ=9,MSH=72,MDR=64000,MMI=1600;
const SPV=`${GL.FRAME+GL.NOISE+K.GL_SKY}
uniform vec4 uDyn[48];uniform int uNDyn;uniform vec4 uHL[5];uniform vec3 uFogAmb;
/* the light in a drop or a veil of them at X, seen from V away: little of it comes back, most goes on the way it was going */
vec3 inDrop(vec3 X,vec3 V,out vec3 sun){float sd=saturate(dot(-V,uSunDir));sun=uSunCol*(.030+.16*pow(sd,5.)+.55*pow(sd,40.));vec3 c=vec3(0.);
  for(int i=0;i<uNDyn;i++){vec4 A=uDyn[i*3],B=uDyn[i*3+1],C=uDyn[i*3+2];vec3 L=A.xyz-X;int ty=int(B.w+.5);if(ty==3){vec3 h=-L+C.xyz*dot(L,C.xyz);L+=h/max(length(h),1e-3)*C.w;B*=.35;}float d2=dot(L,L);if(d2>A.w*A.w)continue;L*=inversesqrt(d2);float x=d2/(A.w*A.w),a=(1.-x*x);a=a*a/(d2+(ty==1?4.:.6));a*=1.-.65*saturate((B.r-max(B.g,B.b))/max(B.r,1e-4));if(ty==1)a*=smoothstep(C.w,C.w+.12,dot(-L,C.xyz));c+=B.rgb*a*(.045+.30*pow(saturate(dot(-V,L)),4.));}
  if(uHL[0].w>0.){vec3 L=(uHL[0].xyz+uHL[1].xyz)*.5-X;float d2=dot(L,L);if(d2<uHL[4].w*uHL[4].w){L*=inversesqrt(d2);float z=dot(-L,uHL[2].xyz);c+=uHL[4].rgb*smoothstep(.80,.97,z)/(d2+4.)*(.03+.16*pow(saturate(dot(-V,L)),4.))*uHL[0].w;}}
  /* it never drowns the picture: how bright it may get follows how bright the evening is */
  const vec3 Y=vec3(.21,.72,.07);return c/(1.+dot(c,Y)/(.26+1.9*dot(uSkyHor,Y)));}
/* a drop shows the sky behind it, upside down and squeezed: k is which part of it */
vec3 skyAt(vec3 V,float k){vec3 c=mix(uSkyHor,uSkyZen,saturate(k))*.55+mix(uAmbDn,uAmbUp,.6)*.7+uFogAmb*1.5;if(uSkyOn>.5)c=c*.45+skyDome(normalize(vec3(-V.x,.05+.7*k*k,-V.z)),4.)*.72;return c;}
`;
const SOFT=`uniform highp sampler2D uDepth;uniform vec2 uOutRes;uniform float uIn;
float linz(float d){float z=d*2.-1.;return 2.*uNear*uFar/(uFar+uNear-z*(uFar-uNear));}
float soft(float vz,float r){return uIn>.5?1.:saturate((linz(texture(uDepth,gl_FragCoord.xy/uOutRes).r)-vz)/r);}
`,HAZE=`vec3 haze(vec3 c,float d){return mix(c,uFogCol+uFogAmb,1.-exp(-uFogDen*d*.8));}
`;
const SHV=SPV+`layout(location=0) in vec4 aA;layout(location=1) in vec4 aB;out vec4 vA;out vec3 vP,vSun,vLm,vSky;out float vZ,vK;
void main(){vA=vec4(aB.xyz,aA.w);vK=aB.w;vP=aA.xyz;vec3 V=normalize(uCam-vP);vLm=inDrop(vP,V,vSun);vSky=skyAt(V,.35*aB.y+.1);vec4 c=uVP*vec4(vP,1.);vZ=c.w;gl_Position=c;}`;
const SHF=GL.FRAME+`in vec4 vA;in vec3 vP,vSun,vLm,vSky;in float vZ,vK;out vec4 o;uniform sampler2D uTear;uniform vec3 uFogAmb;uniform vec2 uBl;uniform float uFade;${SOFT+HAZE}
vec4 tear(vec2 p){float w=max(length(dFdx(p)),length(dFdy(p)));return texture(uTear,p);}
void main(){float m=vA.x,q=vA.y,t=vA.z,fa=vA.w;if(fa<.004)discard;
  /* while the shutter is open the water runs on: the pattern is drawn out along the track by that much */
  vec2 p=vec2(m*.33,q*.36+floor(vA.x*0.));vec4 a=vec4(0.),b=vec4(0.);for(int i=0;i<3;i++){float e=(float(i)-1.)*uBl.x*.33;a+=texture(uTear,p+vec2(e,0.));b+=texture(uTear,p*vec2(2.3,2.7)+vec2(e*2.3+.31,.17));}a/=3.;b/=3.;
  float comb=texture(uTear,vec2(m*.030+q*.05,q*1.15+m*.011)).a;
  float u=t,edge=smoothstep(0.,.16,q)*(1.-smoothstep(.62,1.,q+(a.r-.5)*.6))*(1.-smoothstep(.80,.98,q));
  if(vK>.5){float e=abs(2.*q-1.);edge=smoothstep(.02,.55,e+(a.r-.5)*.5)*(1.-smoothstep(.75,1.,e));}   /* the plume has no ridge along its top: it frays out there */
  /* first an unbroken film, then a web of threads round growing holes, then rows of drops */
  float thick=a.r*.62+b.r*.38,hole=smoothstep(mix(.20,.62,smoothstep(.02,.75,u))-.05,mix(.24,.72,smoothstep(.02,.75,u))+.05,thick);
  float film=hole*(1.-smoothstep(.12,.75,u))*(.34+.62*comb),web=max(a.g,b.g*.8)*smoothstep(.05,.22,u)*(1.-smoothstep(.45,.95,u))*smoothstep(.22,.5,thick),drops=max(a.b,b.b)*smoothstep(.22,.5,u)*smoothstep(.30,.6,thick)*.85;
  float al=min(film*.66+web*(.24+.40*comb)+drops*.62,1.)*edge*fa*(1.-smoothstep(.72,1.,u))*soft(vZ,.10)*uFade;if(al<.004)discard;
  vec3 V=normalize(uCam-vP),N=normalize(cross(dFdx(vP),dFdy(vP))+vec3(a.r-.5,b.r-.5,a.g-.5)*1e-6);float nv=abs(dot(N,V)),gl0=pow(1.-nv,3.);al*=smoothstep(.02,.30,nv);
  vec3 sky=vSky*(.85+.3*comb);float br=.55+.9*web+.8*drops+.35*comb;
  vec3 c=sky*(.42+.5*gl0+.28*br)+vSun*br*(.8+.5*thick)+vLm*br*1.2;c=haze(c,length(vP-uCam));o=vec4(c*al,al*.62);}`;
const DRV=SPV+`layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;uniform vec3 uVcam;uniform float uDt;uniform vec2 uPix;out vec2 vQ;out vec4 vC;out float vZ,vR;uniform float uFogA;
void main(){int v=gl_VertexID;vec2 q=vec2(v==1||v==2||v==4?1.:-1.,v==2||v==4||v==5?1.:-1.);vec3 p=iA.xyz,rel=(iB.xyz-uVcam)*uDt*.5;vec4 a=uVP*vec4(p-rel,1.),b=uVP*vec4(p+rel,1.),c=uVP*vec4(p,1.);
  if(a.w<.12||b.w<.12){gl_Position=vec4(2.,2.,2.,1.);return;}
  vec2 A=a.xy/a.w*uPix*.5,B=b.xy/b.w*uPix*.5,d=B-A;float l=length(d);vec2 t=l>.01?d/l:vec2(0.,1.),n=vec2(-t.y,t.x);
  float w=iA.w*abs(uProj[1][1])*uPix.y*.5/c.w,W=max(w,.62),al=iB.w*min(1.,w*w/(W*W)*1.0+.0)*pow((2.*W)/(2.*W+l),.55)*smoothstep(.15,.7,c.w)*mix(1.,.22,smoothstep(1.6,5.,w));   /* a big drop close by is clear, not white */
  l=min(l,uPix.x*.06);vec2 C=c.xy/c.w*uPix*.5+n*q.x*(W+.5)+t*q.y*(l*.5+W+.5);
  vec3 V=normalize(uCam-p),sun,lm=inDrop(p,V,sun);float k=fract(iA.w*9173.+iB.x*7.);vec3 col=skyAt(V,k*.9)*(.55+.5*k)+(sun*1.5+lm*2.2)*(.35+1.9*k*k*k);float fg=1.-exp(-uFogDen*c.w*.8);col=mix(col,uFogCol+uFogAmb,fg);
  vC=vec4(col,al);vQ=vec2(q.x*(W+.5),q.y*(l*.5+W+.5));vR=W;vZ=c.w;vC.a=al;gl_Position=vec4(C/(uPix*.5)*c.w,c.z,c.w);vQ.y=q.y*(l*.5+W+.5);vC.rgb=col;gl_PointSize=1.;
  vQ=vec2(vQ.x/(W+.5),abs(l)<.01?q.y:vQ.y/(l*.5+W+.5));}`;
const DRF=GL.FRAME+`in vec2 vQ;in vec4 vC;in float vZ,vR;out vec4 o;${SOFT}
void main(){float x=1.-smoothstep(.35,1.,abs(vQ.x)),y=1.-smoothstep(.45,1.,abs(vQ.y)),a=vC.a*x*y*soft(vZ,.03);if(a<.003)discard;
  /* a drop is a tiny lens: bright in the middle, and most of what is behind it still comes through */
  o=vec4(vC.rgb*(.75+.6*x*smoothstep(1.2,3.,vR))*a,a*.38);}`;
const MIV=SPV+`layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;uniform vec3 uRt,uUp;out vec2 vQ,vS;out vec4 vC;out float vZ;out vec3 vW;
void main(){int v=gl_VertexID;vec2 q=vec2(v==1||v==2||v==4?1.:-1.,v==2||v==4||v==5?1.:-1.);float an=iB.y*6.28;vec2 r=vec2(cos(an)*q.x-sin(an)*q.y,sin(an)*q.x+cos(an)*q.y);vec3 w=iA.xyz+(uRt*q.x+uUp*q.y)*iA.w;vec3 V=normalize(uCam-iA.xyz),sun,lm=inDrop(iA.xyz,V,sun);
  vec4 c=uVP*vec4(w,1.);vZ=c.w;vC=vec4(skyAt(V,.25)*.95+sun*2.3+lm*2.,iB.x*smoothstep(.3,1.6,c.w));vQ=q;vS=r;vW=vec3(iB.y,iB.z,w.y);gl_Position=c;}`;
const MIF=GL.FRAME+`in vec2 vQ,vS;in vec4 vC;in float vZ;in vec3 vW;out vec4 o;uniform sampler2D uTear;uniform vec3 uFogAmb;uniform float uY;${SOFT+HAZE}
void main(){float r=dot(vQ,vQ);if(r>1.)discard;vec2 p=vS*.16+vec2(vW.x*7.3,vW.y+vW.x*3.1);float n=texture(uTear,p).r*.65+texture(uTear,p*2.7+.3).r*.35,b=(1.-r);b*=b;float a=vC.a*b*smoothstep(.30,.72,n+.18*b)*soft(vZ,.45)*smoothstep(0.,.18,vW.z-uY);if(a<.002)discard;o=vec4(haze(vC.rgb*(.8+.5*n),vZ)*a,a);}`;
const LAYF=`in vec2 vT;out vec4 o;uniform sampler2D uSrc;void main(){o=textureLod(uSrc,vT,0.);if(o.a<.0015)discard;}`;
const inst=n=>{const vao=gl.createVertexArray(),b=[0,1].map(()=>gl.createBuffer()),A=new Float32Array(n*4),B=new Float32Array(n*4);gl.bindVertexArray(vao);b.forEach((f,i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,f);gl.bufferData(gl.ARRAY_BUFFER,n*16,gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,0,0);gl.vertexAttribDivisor(i,1);});gl.bindVertexArray(null);
  return {vao,A,B,n:0,max:n,add(x,y,z,s,a,b2,c,d){const i=this.n;if(i>=n)return;this.n++;const o=i*4;A[o]=x;A[o+1]=y;A[o+2]=z;A[o+3]=s;B[o]=a;B[o+1]=b2;B[o+2]=c;B[o+3]=d;},
    put(){if(!this.n)return;b.forEach((f,i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,f);gl.bufferSubData(gl.ARRAY_BUFFER,0,(i?B:A).subarray(0,this.n*4));});},draw(){if(!this.n)return;gl.bindVertexArray(vao);gl.drawArraysInstanced(gl.TRIANGLES,0,6,this.n);gl.bindVertexArray(null);}};};
/* where something thrown from (p) at (v), slowed by the air at rate k, is after t seconds; its speed in V3 */
const V3=[0,0,0],fly=(p,vx,vy,vz,k,t,o)=>{const e=Math.exp(-k*t),f=(1-e)/k,g=9.81/k;o[0]=p[0]+vx*f;o[1]=p[1]+(vy+g)*f-g*t;o[2]=p[2]+vz*f;V3[0]=vx*e;V3[1]=(vy+g)*e-g;V3[2]=vz*e;return o;};
W.ext=W.ext||[];W.extM=W.extM||[];
const build=(S,p)=>{const s=K.s;if(!W.drops){W.drops=inst(MDR);W.mist=inst(MMI);const id=[];for(let q=0;q<MSH;q++)for(let i=0;i<NT-1;i++)for(let j=0;j<NQ-1;j++){const a=(q*NT+i)*NQ+j;id.push(a,a+1,a+NQ,a+1,a+NQ+1,a+NQ);}W.cur=dyn(MSH*NT*NQ,Uint16Array.from(id));W.cA=new Float32Array(MSH*NT*NQ*4);W.cB=new Float32Array(MSH*NT*NQ*4);}
  const D=W.drops,M=W.mist,A=W.cA,B=W.cB,Y=p.lev,X0=RO[0],Z0=RO[2],o=[0,0,0],q0=[0,0,0];D.n=M.n=0;let nc=0;const eye=[S.cam.pos[0]+X0,S.cam.pos[1],S.cam.pos[2]+Z0];
  W.dt=K.shot?K.speedAt(K.shot,K.T)/30*(K.shutter??.5):1/60;
  if(p.spray>0||p.mist>0)K.F.slice(0,6).forEach((F,fi)=>{const w=SW(F,s);if(!w.any)return;const c0=was(F,s),far=Math.hypot(c0.x-eye[0],eye[1],c0.z-eye[2]);if(far>900)return;
    const at=t=>{const u=t/DS-w.k0,i=cl(Math.floor(u),0,w.n-2);return [i,cl(u-i)];},step=far>120?6:far>60?3:1,near2=K.F.length>2&&far>25;
    WHEELS.forEach((wh,wi)=>{const side=wh[1]<0?-1:1,front=wi<2,sd=fi*100+wi*10;
      const birth=t=>{const [i,f]=at(t),x=mix(w.x[i],w.x[i+1],f),z=mix(w.z[i],w.z[i+1],f),c=mix(w.c[i],w.c[i+1],f),d=mix(w.d[i],w.d[i+1],f),R=.47;const bx=wh[0]+(front?.10:-.16),bz=wh[1]+side*.13;q0[0]=x+c*bx-d*bz;q0[1]=Y+.02;q0[2]=z+d*bx+c*bz;return [mix(w.w[i],w.w[i+1],f),w.v[i],w.gx[i],w.gz[i]];};
      /* curtains */
      if(p.spray>0&&nc<MSH&&far<260)for(let l=0;l<3;l++){if(l===2&&front||nc>=MSH)continue;const Q=LAY[l],O=nc*NT*NQ;let seen=false;
        for(let i=0;i<NT;i++){const u=i/(NT-1),t=Q.T*u*(.55+.45*u),t0=s-t,[on,v,gx,gz]=birth(t0),U=hard(v),m=odo(F,t0)*(l?1.0:.8)+wi*3.7+l*11.3,px=q0[0],pz=q0[2],am=on*ss(3.5,11,v)*(front?1:.72)*(l===2?.75:1);if(am>.01)seen=true;
          for(let j=0;j<NQ;j++){const e=j/(NQ-1),n1=vn1(t0*4.6+e*.8,sd+l),n2=vn1(t0*9.5+e*1.2,sd+l+3),kq=.68+.50*n1+.14*n2,lat=(Q.out+Q.out1*e)*U*(l===2?1:side)*(.82+.36*n1),up=.12+(Q.up+Q.up1*(l===2?1-Math.abs(2*e-1):e))*U*kq,fw=Q.fw*v*(.90+.2*n2);
            q0[0]=px;q0[1]=Y+.01;q0[2]=pz;fly(q0,gx*fw-gz*lat,up,gz*fw+gx*lat,Q.k,t,o);const g=(O+i*NQ+j)*4;A[g]=o[0]-X0;A[g+1]=Math.max(o[1],Y-.02);A[g+2]=o[2]-Z0;A[g+3]=am*cl((o[1]-Y+.03)/.06);B[g]=m;B[g+1]=e;B[g+2]=u;B[g+3]=l===2?1:0;}}
        if(seen)nc++;}
      /* drops */
      if(p.spray>0&&far<420){const RATE=front?4200:3600,n0=Math.floor((s-1.3)*RATE),n1=Math.floor(s*RATE),st=step*(near2?2:1);for(let n=n0-n0%st;n<=n1;n+=st){const t0=n/RATE,t=s-t0;if(t<=0)continue;const r=hsh(n,sd),i=Math.floor(t0/DS)-w.k0;if(i<0||i>w.n-2||!w.on[i])continue;const v=w.v[i],m=t0*v;
          /* the water comes off in clots and strings, not evenly: what leaves together flies together */
          const g1=vn1(m*2.3,sd+77),g2=vn1(m*9.,sd+78);if(r>ss(2,15,v)*(.25+1.1*g1*g2+.25*g2))continue;
          const a=cl(.75*vn1(m*5.1,sd+71+n%7)+.5*hsh(n,sd+1)-.12),b=cl(.7*vn1(m*6.7,sd+81+n%7)+.55*hsh(n,sd+2)-.12),c=hsh(n,sd+3),e=hsh(n,sd+4),[,,gx,gz]=birth(t0),U=hard(v);let lat,up,fw;
          if(front?r<2:hsh(n,sd+5)<.5){lat=side*U*(.08+.50*a);up=.3+U*(.03+.50*b*(1.1-.7*a))*(.6+.8*g1);fw=v*(.22+.36*c);}else{lat=U*(a-.5)*.34+side*.5;up=.4+U*(.08+.58*b*b)*(.6+.8*g1);fw=v*(.10+.55*c);}
          const sz=.0013+.0062*e*e*e*e*e+.0012*c,kd=1.0+2.8*(1-e)*(1-e)+.3;fly(q0,gx*fw-gz*lat,up,gz*fw+gx*lat,kd,t,o);if(o[1]<Y)continue;D.add(o[0]-X0,o[1],o[2]-Z0,sz*Math.sqrt(st),V3[0],V3[1],V3[2],Math.min(1,t*30)*p.spray);}}
      /* mist */
      if(p.mist>0&&far<900){const RATE=front?24:46,n0=Math.ceil((s-LM+.05)*RATE),n1=Math.floor(s*RATE);for(let n=n0;n<=n1;n++){const t=s-n/RATE,[on,v,gx,gz]=birth(s-t);if(on<.05||v<4||t<=0)continue;const a=hsh(n,sd+31),b=hsh(n,sd+32),c=hsh(n,sd+33),U=v/(1+v/60),lat=side*hard(v)*(.06+.26*a),up=.3+hard(v)*.24*b,fw=v*(.22+.4*c),k=2.6;
          const e=Math.exp(-k*t),f=(1-e)/k,x=q0[0]+(gx*fw-gz*lat)*f+p.wind[0]*.9*Math.max(0,t-.15),z=q0[2]+(gz*fw+gx*lat)*f+p.wind[1]*.9*Math.max(0,t-.15),y=Y+.12+up*f-.05*t,L=1.3+1.25*a,u=t/L;if(u>=1)continue;const sz=(.16+U*.012)*(1+a*.6)+.62*Math.sqrt(t)*(.6+.05*U);
          M.add(x-X0,Math.max(y,Y+sz*.25),z-Z0,sz*(.8+.5*c),.13*p.mist*ss(4,16,v)*cl(u*9)*Math.pow(1-u,1.5)*(front?.7:1)*(.65+.55*vn1(n*.13,sd+9)),b,c,0);}}});});
  /* crowns: where something came down */
  for(const h of falls(s)){const t1=s-h.at;if(t1>1.6)continue;const hv=[h.v[0]*.42,h.v[1]*.42],q=Math.min(h.q*1.5,5),sq=Math.sqrt(q),sd=Math.floor(h.seed*97);
    if(p.spray>0){for(let l=0;l<4&&nc<MSH;l++){const O=nc*NT*NQ,L=l>>1;for(let i=0;i<NT;i++){const w=(i/(NT-1)+(l&1))*.5,ph=w*TA,cc=Math.cos(ph),d=Math.sin(ph),nn=cl(.5+.22*Math.sin(ph*3+sd+L)+.12*Math.sin(ph*7+sd*1.7+L*2)),c=cc;
          for(let j=0;j<NQ;j++){const e=j/(NQ-1),t0=(1-e)*.11*sq+L*.03,t=t1-t0,g=(O+i*NQ+j)*4;const out=(1.5+3.0*sq)*(L?.55:1)*(.55+.45*e)*(.75+.5*nn),up=(1.2+3.9*sq)*(L?1.15:.72)*(.30+.70*e)*(.55+.75*nn);q0[0]=h.x+c*.16*sq;q0[1]=Y;q0[2]=h.z+d*.16*sq;if(t>0)fly(q0,c*out+hv[0],up,d*out+hv[1],1.3,t,o);else{o[0]=q0[0];o[1]=Y-.02;o[2]=q0[2];}
            A[g]=o[0]-X0;A[g+1]=Math.max(o[1],Y-.02);A[g+2]=o[2]-Z0;A[g+3]=(t>0?1:0)*cl((o[1]-Y+.03)/.06)*Math.min(1,q*1.6);B[g]=ph*1.27+h.seed;B[g+1]=.12+.88*e;B[g+2]=cl(t1/(.50+.22*sq));B[g+3]=0;}}nc++;}
      const N=Math.min(2600,Math.floor(1000*q));for(let n=0;n<N;n++){const a=hsh(n,sd+1),b=hsh(n,sd+2),c=hsh(n,sd+3),e=hsh(n,sd+4),t=t1-.10*sq*c;if(t<=0)continue;const an=a*TA,nn=cl(.5+.34*Math.sin(an*3+sd)+.16*Math.sin(an*7+sd*1.7)+.12*Math.sin(an*17+sd*2.3)),out=(.6+4.2*sq)*(.2+.95*b)*(.5+nn),up=(1.0+5.0*sq)*(.10+.75*c*(.35+.65*e)+.25*(1-b))*(.5+nn);q0[0]=h.x+Math.cos(an)*.2*sq;q0[1]=Y;q0[2]=h.z+Math.sin(an)*.2*sq;fly(q0,Math.cos(an)*out+hv[0],up,Math.sin(an)*out+hv[1],1.2+1.8*(1-e),t,o);if(o[1]<Y)continue;D.add(o[0]-X0,o[1],o[2]-Z0,.0016+.0070*e*e*e*e+.0012*b,V3[0],V3[1],V3[2],.95);}}
    if(p.mist>0)for(let n=0;n<Math.min(22,9*q+3);n++){const a=hsh(n,sd+11),b=hsh(n,sd+12),t=t1-.05*b;if(t<=0||t>1.5)continue;const f=(1-Math.exp(-2.6*t))/2.6,an=a*TA,sz=(.25+.55*Math.sqrt(t))*(.7+.5*sq);M.add(h.x+(Math.cos(an)*2.2*sq*b+h.v[0]*.35)*f-X0,Y+sz*.3+(1+2.6*sq)*b*f,h.z+(Math.sin(an)*2.2*sq*b+h.v[1]*.35)*f-Z0,sz,.20*p.mist*Math.min(1,q)*cl(t*12)*Math.pow(1-t/1.5,1.5),b,a,0);}}
  /* what the film threw in by hand */
  W.ext=W.ext.filter(e=>s-e.at<e.life&&e.at<=s+.001);for(const e of W.ext){const t=s-e.at;fly(e.p,e.v[0],e.v[1],e.v[2],e.k,t,o);if(o[1]<Y)continue;D.add(o[0]-X0,o[1],o[2]-Z0,e.size,V3[0],V3[1],V3[2],e.a*cl((e.life-t)*4));}
  W.extM=W.extM.filter(e=>s-e.at<e.life&&e.at<=s+.001);for(const e of W.extM){const t=s-e.at,f=(1-Math.exp(-2.4*t))/2.4;M.add(e.p[0]+e.v[0]*f+p.wind[0]*.7*t-X0,Math.max(Y+.2,e.p[1]+e.v[1]*f),e.p[2]+e.v[2]*f+p.wind[1]*.7*t-Z0,e.size*(1+2.2*t),.16*p.mist*cl(t*8)*(1-t/e.life),e.r,1-e.r,0);}
  D.put();M.put();if(nc)W.cur.put(A,B,nc*NT*NQ);W.nc=nc;
  const c=S.cam.pos,e=[c[0]+X0,c[1],c[2]+Z0],h=K.shot?K.speedAt(K.shot,K.T)/30:1/30;W.vc=W.pe&&!S.cut&&K.T>W.pT&&K.T-W.pT<.05&&h>1e-6?[0,1,2].map(i=>(e[i]-W.pe[i])/h):[0,0,0];W.pe=e;W.pT=K.T;};
W.build=build;
/* draws all of it: over the finished picture (fb the picture, inMir false), or into the mirror picture */
W.spray=(U,texs,fb,inMir)=>{const p=P0,nc=W.nc;if(!W.drops||!(W.drops.n||W.mist.n||nc))return;if(W.spKey!==SHV+SHF+DRV+DRF+MIV+MIF){W.spKey=SHV+SHF+DRV+DRF+MIV+MIF;W.shP=G.program('salt curtains',SHV,SHF);W.drP=G.program('salt drops',DRV,DRF);W.miP=G.program('salt mist',MIV,MIF);W.laP=G.program('salt lay',FSV,LAYF);}
  const VP=inMir?U.uVP:U.uVPnj,w=fb.w,h=fb.h,B=R.camBasis,tx={uTear:W.tear,uDepth:inMir?null:R.dT};if(inMir)delete tx.uDepth;const go=(P,x)=>{G.use(P);G.set(P,U);G.uni(P,'uVP',VP);G.uni(P,'uIn',inMir?1:0);G.uni(P,'uOutRes',x||[w,h]);G.uni(P,'uY',p.lev);G.tex(P,tx);if(K.skyTex)G.tex(P,{uSkyTex:K.skyTex});return P;};
  const st=()=>{gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.disable(gl.CULL_FACE);gl.depthMask(false);if(inMir)gl.enable(gl.DEPTH_TEST);else gl.disable(gl.DEPTH_TEST);};
  /* the haze is soft: drawn at half the size, then laid over */
  if(W.mist.n){let hw=w,hh=h;if(!inMir){hw=w>>1;hh=h>>1;if(!W.hzT||W.hzT.w!==hw||W.hzT.h!==hh){if(W.hzT){G.del(W.hzT);G.delTarget(W.hzF);}W.hzT=G.texture(hw,hh,'rgba16f');W.hzF=G.target([W.hzT]);}/* only the part of the picture that has haze in it is touched */
      let x0=1,x1=-1,y0=1,y1=-1;const A=W.mist.A;for(let i=0;i<W.mist.n;i++){const a=i*4,q=xf(VP,[A[a],A[a+1],A[a+2],1]),z=A[a+3];if(q[3]<z){if(q[3]>-z){x0=y0=-1;x1=y1=1;}continue;}const e=z*1.2*Math.abs(U.uProj[5])/q[3],f=e*h/w;x0=Math.min(x0,q[0]/q[3]-f);x1=Math.max(x1,q[0]/q[3]+f);y0=Math.min(y0,q[1]/q[3]-e);y1=Math.max(y1,q[1]/q[3]+e);}
      const c=(v,n)=>cl(Math.round((v*.5+.5)*n),0,n);W.sc=[c(x0,hw),c(y0,hh),c(x1,hw),c(y1,hh)];G.bind(W.hzF);if(W.sc[2]>W.sc[0]&&W.sc[3]>W.sc[1]){gl.disable(gl.SCISSOR_TEST);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.SCISSOR_TEST);gl.scissor(W.sc[0],W.sc[1],W.sc[2]-W.sc[0],W.sc[3]-W.sc[1]);}else W.sc=null;}
    if(inMir||W.sc){st();const P=go(W.miP,[hw,hh]);G.uni(P,'uRt',B.r);G.uni(P,'uUp',inMir?[B.up[0],B.up[1],B.up[2]]:B.up);W.mist.draw();
    if(!inMir){G.bind(fb);st();gl.scissor(W.sc[0]*2,W.sc[1]*2,(W.sc[2]-W.sc[0])*2,(W.sc[3]-W.sc[1])*2);const L=G.use(W.laP);G.tex(L,{uSrc:W.hzT});G.fullscreen();gl.disable(gl.SCISSOR_TEST);}}}
  st();if(nc){const P=go(W.shP);G.uni(P,'uBl',[W.dt*8,0]);G.uni(P,'uFade',p.spray);gl.bindVertexArray(W.cur.vao);gl.drawElements(gl.TRIANGLES,nc*(NT-1)*(NQ-1)*6,gl.UNSIGNED_SHORT,0);gl.bindVertexArray(null);}
  if(W.drops.n){const P=go(W.drP);G.uni(P,'uVcam',inMir?[W.vc[0],-W.vc[1],W.vc[2]]:W.vc);G.uni(P,'uDt',W.dt);G.uni(P,'uPix',[w,h]);W.drops.draw();}};
/* the game's own dust and spray stay away from the flood, and what a film throws by hand becomes water there */
if(!W.o)W.o={hcsAdd,hcsEmit,fxEmit,fxAdd};
hcsAdd=function(x,y,z,vx,vy,vz,life,s,gr,al,kind,c,drag,g){if(island(x,z))return;if(!inBox(x,z,par()))return W.o.hcsAdd(x,y,z,vx,vy,vz,life,s,gr,al,kind,c,drag,g);if(W.ext.length>14000)return;const r=Math.random();W.ext.push({p:[x,Math.max(y,K.FLOOD.y+.03),z],v:[vx,vy,vz],at:K.s,life:Math.min(life*1.3,1.8),size:.0012+.005*r*r*r,k:1.2+1.6*(1-r),a:.95});
  if(r<.012&&W.extM.length<200)W.extM.push({p:[x,y+.1,z],v:[vx*.8,vy*.6,vz*.8],at:K.s,life:1.6,size:.35,r:r*80});};
hcsEmit=function(dt,t){if(t&&t.p&&(inBox(t.p[0],t.p[2],par())||island(t.p[0],t.p[2])))return;return W.o.hcsEmit(dt,t);};
fxEmit=function(dt,t){if(t&&t.p&&(inBox(t.p[0],t.p[2],par())||island(t.p[0],t.p[2])))return;return W.o.fxEmit(dt,t);};
fxAdd=function(kind,p,v,size,life,col){if(island(p[0],p[2]))return;if(!inBox(p[0],p[2],par()))return W.o.fxAdd(kind,p,v,size,life,col);if(W.extM.length<240)W.extM.push({p:[...p],v:[...v],at:K.s,life,size:size*.8,r:Math.random()});};
/*END*/
const defs={NOTOWN:1};
const programs=()=>{const f=SF(),key=f+SFV;if(W.sKey===key)return;W.sKey=key;W.sf=G.program('salt water',SFV,f,defs);G.finish(W.sf);W.sfp=G.program('salt water probe',SFV,f,Object.assign({PROBE:1},defs));G.finish(W.sfp);};
const sheet=()=>{if(W.sheet)return W.sheet;const vao=gl.createVertexArray(),n=24,v=[],id=[];for(let j=0;j<=n;j++)for(let i=0;i<=n;i++)v.push(i/n,0,j/n);for(let j=0;j<n;j++)for(let i=0;i<n;i++){const a=j*(n+1)+i;id.push(a,a+n+1,a+1,a+1,a+n+1,a+n+2);}
  gl.bindVertexArray(vao);const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(id),gl.STATIC_DRAW);gl.bindVertexArray(null);return W.sheet={vao,n:id.length};};
const md=(x,m)=>((x%m)+m)%m;
const uniforms=(P,p,t)=>{const x=RO[0],z=RO[2],w=K.nrm([p.wind[0],0,p.wind[1]]),dm=Math.sqrt(RIP.length);G.uni(P,'uY',p.lev);G.uni(P,'uBox',[p.box[0]-x,p.box[1]-x,p.box[2]-z,p.box[3]-z]);G.uni(P,'uA',[p.depth*p.on,p.vary*p.on,p.ripple,p.calm]);G.uni(P,'uB',[p.rims,p.clear,p.mirror,p.swell]);
  G.uni(P,'uTint',p.tint);G.uni(P,'uSalt',p.salt);G.uni(P,'uOrgW',[x,z]);G.uni(P,'uC0',[md(x,CRL),md(z,CRL)]);G.uni(P,'uG0',[md(x,.62),md(z,.62)]);G.uni(P,'uR1',[md(x,RIP[1].L),md(z,RIP[1].L)]);
  /* (the second look into the fine ripples is turned and scaled: its corner may only move in whole steps of both, so the fine ones count from the origin itself) */
  G.uni(P,'uR0',[0,0]);G.uni(P,'uWind',[w[0],w[2],t%4096,0]);G.uni(P,'uRG',[RIP[0].L,RIP[1].L,1]);G.uni(P,'uShut',K.shutter??.5);G.uni(P,'uMirOn',W.mir?1:0);G.tex(P,{uCA:W.crA,uCB:W.crB,uGr:W.grain,uRip0:W.rip[0].T,uRip1:W.rip[1].T,uWake:W.wkT,uMir:W.mT,uMirV:W.mV,uSkyTex:K.skyTex});};
const draw=(P,U,texs,p,t)=>{G.use(P);G.set(P,U);G.tex(P,texs);uniforms(P,p,t);const m=sheet();gl.bindVertexArray(m.vao);gl.disable(gl.CULL_FACE);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-1,-6);gl.drawElements(gl.TRIANGLES,m.n,gl.UNSIGNED_SHORT,0);gl.disable(gl.POLYGON_OFFSET_FILL);gl.bindVertexArray(null);};
const copyM=o=>{const q={};for(const k in o){const v=o[k];q[k]=v&&v.length===16?v.slice():v&&v.M0?{...v,M0:v.M0.slice()}:v;}return q;};
const HOOK={isSalt:true,
  prepare(R,S){P0=K.shot?par():null;if(!P0)return;make();programs();W.t=S.time;W.was=[GAME.car,...(K.list||[])].map(t=>t&&t.drawPrev?copyM(t.drawPrev):null);const vp=gl.getParameter(gl.VIEWPORT);rips(S.time,P0.wind);if(W.build)W.build(S,P0);gl.viewport(vp[0],vp[1],vp[2],vp[3]);gl.enable(gl.DEPTH_TEST);},
  probe(R,U,texs){if(!P0)return;draw(W.sfp,U,texs,P0,W.t);gl.enable(gl.CULL_FACE);},
  opaque(R,U,texs){if(!P0)return;mirror(this,U,texs,P0);wakes(U,P0,K.s);G.bind(R.mainFB);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.depthMask(true);gl.disable(gl.BLEND);draw(W.sf,U,texs,P0,W.t);},
  particles(R,U,texs){if(P0&&W.spray)W.spray(U,texs,R.mbFB,false);}};
/* after the trucks (what they hide is never worked out), before the game's own ground (which the sheet hides) */
R.extra=R.extra.filter(h=>!h.isSalt);R.extra.splice(R.extra.indexOf(LAND),0,HOOK);
const b0=K.begin.__b0||K.begin;K.begin=(S,T0)=>{K.hitsOnWater.length=0;W.ext=[];W.extM=[];W.pe=null;return b0(S,T0);};K.begin.__b0=b0;
return 'the plain is under water';
})()
