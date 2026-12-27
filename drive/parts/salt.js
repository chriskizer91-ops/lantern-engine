/* THE FLOODED SALT. The salt plain under a finger of still water: a true mirror, the pale crust under it, water that
   answers the wheels, and spray that looks like water. Loaded after kit.js and models.js; nothing in the game is patched.

   TURN IT ON   look.flood:1 (0..1, how much of the full depth is in; 0 leaves the game as it is). The looks 'sea' and 'deep' have it.
   K.flood      null, a number, or {on, depth, vary, ripple, wind, swell, rims, clear, tint, salt, mirror, wake, spray, mist, res}: changes any of
                the numbers of K.FLOOD (below, with their units) for as long as it stands there. A look may carry the same object: look.flood:{depth:.03}
                It is NOT emptied at a cut: a shot that sets it in each() needs the others to say K.flood=null, or its glow leaks into them.
   K.floodHit(x,z,strength,at)   something hits the water at (x,z): a crown of spray and rings that run outward. strength 1 is a wheel of a
                truck falling 3 m; 'at' is the STUNT clock (s; 0 is the beat; left out: now). Saying the same hit again every picture does no harm.
                Trucks need none of this: their wheels, their flights and their landings are read from their paths.
   K.splash(t,k), K.burst(...), K.land(t,...), K.dust(...) of the kit make water, not sand, wherever the flood is on.
   Everything is worked out from the stunt clock and the trucks' own paths, never stepped from the picture before: any picture comes out
   the same whichever were drawn before it, and slow motion is truly slow. Only water thrown by hand (K.burst, K.land, K.splash, and
   K.floodHit without 'at') has to be said in its own picture first, like every K.once.
   MUD          K.flood / look.flood {mud:1}: the same plain at low tide: dark wet mud, bars a few centimetres high, more than half of it still mirror.
                .3 to .6 is salt going over into mud. ruts, keep, creep, shift, bars, grit, foam, glow, glowCol: below, among the numbers.
                Behind every wheel a rut stays: the print of the tyre, two lips of crumbs, and where the truck slides a broad scraped band with the mud
                heaped up on its outer side. K.MUD={wet,dry} are the mud's two colours, for everybody who paints with it.
   K.tracks     [{path:s=>[x,z], s0, s1, w, k, glow, col, grow, mid, reach, halo, front}, ...] set anew in every picture (each()): tyre tracks that already
                lie there, however long. Needs the flood. A path may be a new function each time, it is known by where it goes.
                s0,s1   from where to where on the path (its own clock; the light runs from s0 to s1, so s0 may be the larger one)
                w       1: how far apart the twin tracks lie and how wide, 1 a truck's
                k       1: how deep. Over 1 (to 3) also how broad they look from high up: 1.4 for a drawing seen from 150 m and more; 0 light only, no rut
                glow    0: neon, 0..3. 1 is right for night, dusk and dawn alike (it follows the sky); 2 is strong
                col     flood.glowCol
                grow    1: how much of it is lit, 0..1, with a brighter front running ahead. Counted along the track from s0, or, with
                mid     [x,z], from a middle outward: at grow 0 everything nearer than reach[0] metres is lit, at grow 1 all of it
                reach   [0,200]: metres. Set it to the smallest and the largest distance of the drawing from its middle
                halo    1: how far the light reaches into the water beside it, 1 is .3 m to half, and never less than the picture can show
                front   2 % of the length, 3..22: metres the brighter front is long
   K.flooded(x,z) tells whether a place is under this water. A shot with several trucks needs K.crew(n) once, as ever.
   land:true in K.flood also mirrors the game's hills (slower; only where they stand at the water's edge).

   How it works. The plain is one flat sheet with a painter of its own. (1) The trucks, props and sky are drawn a second time upside down
   (the mirror picture), and the ripples bend where the sheet looks into it. (2) The crust is one big tile of polygons, raised and crumbled.
   (3) Wind ripples are real waves added up afresh for every picture. (4) Behind each wheel lies a ribbon that carries the exact waves a line
   pressed into shallow water sends out sideways; ribbons and rings add up, so wakes cross each other as they do on a pond.
   (5) Mud: ribbons again, the old first and the new over it, into a picture the size of the film's (heights, slopes, how much water is still pushed out); close to
   the lens the line of sight is followed over that ground, so lips and prints stand up. From high up the same ribbons say only how much of a dot is
   bare mud, and are never thinner than a dot: lines, not dots. Light is a layer of its own. All of it is a second set of painters: without mud, ruts,
   glow and K.tracks not one of them runs. (6) Spray: curtains of water that tear, single drops drawn as long as they fly while the shutter is open, and a mist. */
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
  scat:[0,0,0],        /* what the water itself gives back by day, once it is deep enough to swallow the floor: [.01,.20,.36] is a lagoon */
  caus:1,              /* the bright threads of light on the floor; painted shallows (a strong tint in a finger of water) want 10 to 20 */
  salt:[.88,.86,.82],  /* the colour of the crust */
  mirror:1,            /* 1 real water; more keeps the mirror when looking down */
  wake:1,              /* the wheels' ripples */
  spray:1,mist:1,      /* the curtains and drops, and the haze after them */
  res:.6,              /* size of the mirror picture against the film picture */
  /* --- from here on: only for mud, ruts and light. All neutral as they stand --- */
  mud:0,               /* 0 white salt .. 1 a brown mud flat at low tide */
  ruts:null,           /* how deep the wheels dig, 0..1 (null: as mud) */
  keep:20,             /* seconds of the stunt clock a rut stays (the last third of them it sinks away) */
  creep:2.6,           /* seconds until the water has mostly run back into a rut */
  shift:[160,20],      /* metres the pattern of bars is moved by: as it stands, the middle of the film's stage (0, -17000) is a wide mirror with bars round it */
  bars:1,              /* how high the mud bars stand: 0 a flat floor, all of it under water; 1.5 much dry land */
  grit:1,              /* gravel, crumbs and cracks in the mud, close to the lens */
  foam:1,              /* bubbles where wheels churn */
  glow:0,              /* the water shines where it is touched: ripples, churned water, foam, rings of drops. 0..2, 1 clear. May change from picture to picture */
  glowCol:[.05,.55,1.0], /* its colour; weak light goes over into a deeper blue by itself */
  y:-.06,              /* the ground's height under the crust */
  box:[-46000,46000,-46000,-1010]}; /* x0 x1 z0 z1 */
K.flood=K.flood??null;K.hitsOnWater=[];
const par=()=>{const a=K.flood,b=K.L&&K.L.flood,q=a??b;if(!q)return null;const o=Object.assign({},K.FLOOD,typeof b==='object'?b:{},typeof a==='object'&&a?a:{});o.on=typeof q==='number'?q:(q.on??1);if(!(o.on>.001))return null;o.lev=o.y+o.depth*o.on;o.ruts=o.ruts??o.mud;return o;};
K.MUD=K.MUD||{wet:[.105,.070,.045],dry:[.36,.28,.20]};   /* the mud's own colour, wet and dry: everybody's */
K.tracks=K.tracks||[];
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
/* the light of touched water: the crests as thin lines (how sharp they are falls off with their age, so it is measured against that), and the churned middle torn into threads */
const WKF=`in vec4 vA;in vec4 vB;out vec4 o;uniform sampler2D uL;uniform sampler2D uTear;
void main(){float d=vA.z,t=max(vA.w,0.),m=vB.z,amp=vB.w;if(amp<=0.)discard;
#ifdef LIGHT
  if(abs(d)>1.6||t>5.)discard;
#endif
float s=sign(d);vec2 n=normalize(vB.xy);
  /* no two hand's breadths of the track press alike: the lines run uneven, break and fade */
  vec4 q=textureLod(uTear,vec2(m*.19,s*.21+.31),1.5),q2=textureLod(uTear,vec2(m*.047+.4,s*.17+.6),0.);
  float a=abs(d)+(q.r-.5)*.16*smoothstep(0.,.5,t)+(q2.r-.5)*.30*smoothstep(.3,3.,t);
  vec2 l=texture(uL,vec2(a/${WD.toFixed(2)},t/${WT.toFixed(2)})).rg;float k=amp*(.45+1.1*q.r)*(.55+.9*q2.r)*(1.-smoothstep(${(WD-.6).toFixed(2)},${WD.toFixed(2)},abs(d)))*(1.-smoothstep(${WT-2}.,${WT.toFixed(2)},t));
  float ch=exp(-pow(d/(.20+.17*t),2.))*exp(-t*.75),gone=exp(-pow(d/.17,2.))*(1.-smoothstep(.10,.75,t));
  o=vec4(n*s*l.r*k*smoothstep(0.,.07,t),ch*min(amp*1.3,1.5),gone*min(amp*1.5,1.));
#ifdef LIGHT
  float cr=clamp(-l.g/(128.*exp(-.80*t)+1.),0.,1.);cr=smoothstep(.16,.75,cr)*(.35+1.1*q2.r)*exp(-t/1.05)*smoothstep(.10,.35,t)*(1.-smoothstep(1.5,2.8,t));vec4 e=texture(uTear,vec2(m*.42,d*.42));
  /* first the whole track boils with light, brightest along its two edges; then it tears into patches, and those go out one by one */
  vec4 e2=texture(uTear,vec2(m*.15+.3,d*.62+m*.021)),e3=texture(uTear,vec2(m*.061+.7,d*.23+.2+m*.008));float w0=(e3.r-.5)*.30+(e2.r-.5)*.20,lump=e.r*.34+e2.r*.40+e3.r*.26,th=mix(.20,.66,smoothstep(0.,2.8,t)),hw=(.11+.16*t)*(1.+w0*1.6),da=abs(d+(e3.g-.4)*.05*min(t*3.,1.)),
    ed=exp(-pow((da-hw)/(.028+.05*t),2.)),body=exp(-pow(da/(hw*1.1),6.)),st=smoothstep(.42,.80,e2.a*.55+e.r*.45);
  float mid=smoothstep(th,th+.34,lump)*(body*(.10+.55*st+.30*e.g*st)+ed*(.35+.75*e2.r))*(exp(-t/.55)*.55+.75*exp(-t/1.5))*(1.-smoothstep(3.2,5.,t));o=vec4(0.,0.,0.,(cr*.60+mid)*min(amp*1.2,1.2));
#endif
}`;
const RGF=`in vec4 vA;in vec4 vB;out vec4 o;uniform sampler2D uL;uniform sampler2D uTear;
void main(){vec2 e=vB.xy;float r=length(e),t=vA.z,amp=vA.w,seed=vB.z;if(r>${RD.toFixed(2)}||t<=0.)discard;vec2 n=e/max(r,1e-3);float an=atan(n.y,n.x)*.1591549;
  vec4 q=textureLod(uTear,vec2(an*2.+seed,seed*.37),2.),q2=textureLod(uTear,vec2(an+seed*.7,seed),3.);
  float bg=smoothstep(.02,.40,amp/3.2),sc=mix(.30,2.6,bg);   /* a single drop: small even rings, not a truck's */
  float a=max(r+((q2.r-.5)*.34*smoothstep(0.,2.,t)+(q.r-.5)*.08)*bg,.001);vec2 l=texture(uL,vec2(min(a/(${RD.toFixed(2)}*sc),.999),t*mix(1.8,1.,bg)/${WT.toFixed(2)})).rg;   /* a truck is a big stone: its rings are 2.6 times as wide as a pebble's, and run as much faster */
  float k=amp*mix(24.,1.,bg)*(.5+q.r*bg+.5*(1.-bg))*(1.-smoothstep(${(RD-1).toFixed(2)},${RD.toFixed(2)},r))*(1.-smoothstep(${(WT-2.5).toFixed(2)},${WT.toFixed(2)},t));
  o=vec4(n*l.r*k*smoothstep(0.,.1,t),exp(-pow(r/(.35+.3*t),2.))*exp(-t*2.4)*min(amp*.3,1.4),exp(-pow(r/(.30+.5*min(t,.5)),2.))*(1.-smoothstep(.15,1.1,t))*min(amp*.3,1.));
#ifdef LIGHT
  /* one thin ring of light runs ahead, a fainter one after it; a drop makes a thinner one than a truck, not a much darker one */
  float am=amp/3.2,big=smoothstep(.02,1.,am),st=am/(am+.006),R=mix(.28,.50,smoothstep(.01,.2,am))*pow(t+.02,.93),w=mix(.0045,.034,big)*(1.+.9*t),ds=r+(q2.r-.5)*.10*big*smoothstep(0.,1.,t),x=(ds-R)/w,y=(ds-R*.62)/(w*.9);
  float life=exp(-t/mix(.95,1.5,big))*(1.-smoothstep(2.6,4.,t))*smoothstep(0.,.05,t);o=vec4(0.,0.,0.,st*life*(exp(-x*x)+.20*exp(-y*y)*smoothstep(.1,.3,t))*mix(1.,.45+1.1*q.r,big));
#endif
}`;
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
  /* where the water shines by itself the same ribbons and rings are drawn once more, for their light */
  const lit=p.glow>0&&W.ruT;if(lit){G.bind(W.glF,[0,0,w,h]);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);if(W.wkL!==W.wkK){W.wkL=W.wkK;W.wkG=G.program('salt wakes lit',WKV,WKF,{LIGHT:1});W.rgG=G.program('salt rings lit',WKV,RGF,{LIGHT:1});}}
  const shineOn=(P,tx,go)=>{if(!lit)return;G.bind(W.glF,[0,0,w,h]);G.use(P);G.uni(P,'uVP',U.uVP);G.uni(P,'uY',p.lev);G.tex(P,tx);go();G.bind(W.wkF);};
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
  if(n){W.rib.put(A,B,n*NS*2);const P=G.use(W.wkP);G.uni(P,'uVP',U.uVP);G.uni(P,'uY',p.lev);G.tex(P,{uL:W.line,uTear:W.tear});gl.bindVertexArray(W.rib.vao);const go=()=>gl.drawElements(gl.TRIANGLES,n*(NS-1)*6,gl.UNSIGNED_SHORT,0);go();shineOn(W.wkG,{uL:W.line,uTear:W.tear},go);}
  const f=falls(s).slice(-64);W.falls=f;if(f.length){f.forEach((h,i)=>{const t=s-h.at,r=Math.min(RD,1+1.7*t);for(let k=0;k<4;k++){const x=(k&1?r:-r),z=(k&2?r:-r),q=i*16+k*4;W.qA.set([h.x+x-RO[0],h.z+z-RO[2],t,h.q*p.wake*3.2],q);W.qB.set([x,z,h.seed,0],q);}});W.rgs.put(W.qA,W.qB,f.length*4);const P=G.use(W.rgP);G.uni(P,'uVP',U.uVP);G.uni(P,'uY',p.lev);G.tex(P,{uL:W.ring,uTear:W.tear});gl.bindVertexArray(W.rgs.vao);const go=()=>gl.drawElements(gl.TRIANGLES,f.length*6,gl.UNSIGNED_SHORT,0);go();shineOn(W.rgG,{uL:W.ring,uTear:W.tear},go);}
  gl.bindVertexArray(null);gl.disable(gl.BLEND);};

/* ---------- THE MUD ----------
   Made once. Heights are true metres here, up and down from the mean ground (half floats), because wet mud shines and shows every step.
   uMT, a square of 24 m: layer 0 height*20, shade, how slick, (height*20)^2;  layer 1 slope x, slope z, how open to the sky.
   uMF, a square of 1.28 m: layer 0 grit, pebbles and pits (slope, height in mm, shade); layer 1 fine cracks (the same); layer 2 foam (how much, how bright) */
const MDL=24,MDN=2048,MFL=1.28;
const bakeA=(name,n,L,list,tmp)=>{const T=G.texture(n,n,'rgba16f',{layers:L,mips:true,wrap:'repeat',aniso:8});let H=null,hf=null;gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);
  if(tmp){H=G.texture(n,n,'rgba16f',{filter:'nearest',wrap:'repeat'});hf=G.target([H]);const P=G.program('mud '+name,FSV,tmp);G.use(P);G.bind(hf);G.fullscreen();}
  list.forEach((fs,i)=>{const P=G.program('mud '+name+i,FSV,fs),fb=G.target([{tex:T,layer:i}]);G.use(P);if(H)G.tex(P,{uA:H});G.bind(fb);G.fullscreen();G.delTarget(fb);});
  gl.bindTexture(gl.TEXTURE_2D_ARRAY,T.t);gl.generateMipmap(gl.TEXTURE_2D_ARRAY);if(H){G.delTarget(hf);G.del(H);}return T;};
/* low lumps, little steps, ripple marks left by the ebb, runnels between them */
const MUDH=`in vec2 vT;out vec4 o;${TILE}
void main(){vec2 m=vT*${MDL}.;const float L=${MDL}.;
  vec2 w=(vec2(tn(m*.5,L*.5,1.),tn(m*.5,L*.5,2.))-.5)*1.0+(vec2(tn(m*1.5,L*1.5,3.),tn(m*1.5,L*1.5,4.))-.5)*.30+(vec2(tn(m*5.,L*5.,13.),tn(m*5.,L*5.,14.))-.5)*.10;
  float a=tn((m+w)*.75,L*.75,5.),b=tn((m+w*.6)*2.,L*2.,6.),c=tn((m+w*.3)*5.,L*5.,7.),d=tn((m+w*.2)*12.,L*12.,8.),e=tn(m*28.,L*28.,9.);
  /* ripple marks: a hand apart, steep on the lee side, only here and there */
  vec2 r=m+w*.75+(vec2(c,d)-.5)*.055;float ph=dot(r,vec2(5.,4.)),s=fract(ph),rp=s<.66?smoothstep(0.,.66,s):1.-smoothstep(.66,1.,s),pm=smoothstep(.56,.80,tn((m+w)*.5,L*.5,12.)*.6+.4*b)*(.4+.6*c);
  /* runnels, where the last water ran off */
  float rn=abs(tn((m+w)*.5,L*.5,15.)-.5),rv=(1.-smoothstep(.0,.13,rn))*smoothstep(.40,.65,tn((m+w)*.25,L*.25,16.));
  /* the lumps end in small soft steps: mud settles in sheets */
  float st=a*.62+b*.38,sh=mix(st,floor(st*7.)/7.+smoothstep(.62,1.,fract(st*7.))/7.,.25);
  float h=(sh-.5)*.021+(c-.5)*.0055+(d-.5)*.0026+(e-.5)*.0011+pm*(rp-.5)*.0062-rv*.0055;
  float shade=clamp((.5+.16*(b-.5)+.24*(c-.5)+.30*(d-.5)+.24*(e-.5)-.05*rv+.10*pm*(rp-.5)),0.,1.),slick=smoothstep(.35,.75,tn(m*1.,L,21.)*.6+c*.4);
  o=vec4(h*20.,shade,slick,h*h*400.);}`;
const MUDC=`in vec2 vT;out vec4 o;uniform sampler2D uA;void main(){o=texelFetch(uA,ivec2(gl_FragCoord.xy),0);}`;
const MUDS=`in vec2 vT;out vec4 o;uniform sampler2D uA;void main(){ivec2 s=textureSize(uA,0),p=ivec2(gl_FragCoord.xy);
#define H(x,y) (texelFetch(uA,(p+ivec2(x,y)+s)%s,0).r*.05)
  float k=${(MDN/MDL/2).toFixed(4)},h=H(0,0),a=0.;for(int i=0;i<12;i++){float w=float(i)*.5236,q=i%2==0?4.:10.;a+=max(0.,(H(int(round(cos(w)*q)),int(round(sin(w)*q)))-h)/(q*.0117));}
  o=vec4((H(1,0)-H(-1,0))*k,(H(0,1)-H(0,-1))*k,1./(1.+a/12.*2.6),1.);}`;
/* grit: lumps the size of a thumb down to sand, some gravel, a few pebbles, holes where air came up */
const MGR=`in vec2 vT;out vec4 o;${TILE}
float dome(vec2 p,float n,float k,float have,float r0,float r1){vec2 i=floor(p),f=fract(p);float e=hh(i,n,k);if(e>have)return 0.;float r=mix(r0,r1,hh(i,n,k+1.)*hh(i,n,k+2.));vec2 c=.5+(h2(i,n,k+3.)-.5)*(1.-2.*r)*.96;vec2 d=(f-c)*mix(vec2(1.),.75+.6*h2(i,n,k+6.),.8);float q=1.-dot(d,d)/(r*r);return q>0.?sqrt(q)*r:0.;}
float H(vec2 u,out float peb){float g=(tn(u*30.,30.,1.)-.5)*3.0+(tn(u*74.,74.,2.)-.5)*1.7+(tn(u*171.,171.,3.)-.5)*.95+(tn(u*380.,380.,4.)-.5)*.5;
  float a=dome(u*34.,34.,5.,.13,.14,.42)*26.,b=dome(u*90.,90.,15.,.20,.14,.42)*9.,c=dome(u*60.+.37,60.,25.,.11,.10,.26);peb=clamp(a*.35+b*.4,0.,1.);
  return g*(1.-.6*peb)+a+b-c*13.;}
void main(){float e=1./1024.,p,q,h=H(vT,p);float s=.001/(2.*e*${MFL});o=vec4((H(vT+vec2(e,0.),q)-H(vT-vec2(e,0.),q))*s,(H(vT+vec2(0.,e),q)-H(vT-vec2(0.,e),q))*s,h,clamp(.5+.05*h+.34*(tn(vT*171.,171.,31.)-.5)+p*(tn(vT*34.,34.,32.)-.35)*.7,0.,1.));}`;
/* cracks no wider than a match, plates that lift a little at their edges */
const MCR=`in vec2 vT;out vec4 o;${TILE}
float H(vec2 u,out float c){vec2 w=(vec2(tn(u*9.,9.,1.),tn(u*9.,9.,2.))-.5)*.05+(vec2(tn(u*40.,40.,3.),tn(u*40.,40.,4.))-.5)*.016+(vec2(tn(u*130.,130.,5.),tn(u*130.,130.,6.))-.5)*.005;
  vec3 a=pans((u+w)*13.,13.,7.,.35),b=pans((u+w*1.3)*31.,31.,8.,.3);float n=tn(u*22.,22.,9.),ea=a.x*98.,eb=b.x*41.,wa=mix(1.6,4.2,n),wb=mix(.8,2.0,n);   /* millimetres from the crack's middle */
  float ca=1.-smoothstep(wa*.35,wa,ea),cb=(1.-smoothstep(wb*.35,wb,eb))*smoothstep(.45,.7,a.z*.6+n*.4);c=max(ca,cb*.8);return -3.4*ca-1.7*cb*(1.-ca)+1.1*exp(-max(ea-wa,0.)/7.)*(1.-ca);}
void main(){float e=1./1024.,c,q,h=H(vT,c);float s=.001/(2.*e*${MFL});o=vec4((H(vT+vec2(e,0.),q)-H(vT-vec2(e,0.),q))*s,(H(vT+vec2(0.,e),q)-H(vT-vec2(0.,e),q))*s,h,c);}`;
/* foam: big bubbles few, small ones many; a bubble is a bright rim round a clear middle */
const MFO=`in vec2 vT;out vec4 o;${TILE}
vec2 bub(vec2 u,float n,float k,float have,float r0,float r1){vec2 p=u*n,i0=floor(p),f=fract(p),b=vec2(0.);for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 g=vec2(i,j),q=i0+g;float e=hh(q,n,k);if(e>have)continue;float r=mix(r0,r1,hh(q,n,k+1.)*hh(q,n,k+2.));vec2 c=g+.5+(h2(q,n,k+3.)-.5)*.7-f;float d=length(c)/r;if(d>1.15)continue;
  float rim=smoothstep(.62,.92,d)*(1.-smoothstep(.95,1.12,d)),in_=1.-smoothstep(.9,1.1,d),gl=1.-smoothstep(.0,.24,length(c/r-vec2(.38,-.34)));b=max(b,vec2(max(in_*.42,rim),max(rim*.85,gl*in_)));}return b;}
void main(){vec2 u=vT;float den=tn(u*5.,5.,40.)*.6+tn(u*13.,13.,41.)*.4;vec2 a=bub(u,24.,1.,.34,.25,.62),b=bub(u,58.,11.,.62,.25,.62),c=bub(u,130.,21.,.85,.30,.62);vec2 f=max(a,max(b*vec2(1.,.92),c*vec2(.95,.80)));f*=smoothstep(.22,.55,den+.18*a.x);o=vec4(f,0.,1.);}`;
/* what a mud tyre presses: big blocks at its shoulders, turned about, a zigzag down the middle. 36 cm across, 52 cm along; height in metres, slope across and along */
const TREAD=`in vec2 vT;out vec4 o;${TILE}
float blk(vec2 p,vec2 c,vec2 s,float sk){vec2 q=p-c;q.y-=q.x*sk;vec2 d=abs(q)-s;float e=length(max(d,0.))+min(max(d.x,d.y),0.);return 1.-smoothstep(-.004,.0055,e);}
float H(vec2 u){vec2 p=vec2((u.x-.5)*.36,u.y*.52);float l=0.;const float P=.065;for(int i=-1;i<=1;i++){float y=(floor(p.y/P)+.5+float(i))*P,k=mod(floor(y/P),2.);
    l=max(l,blk(p,vec2(-.122,y),vec2(.040-.006*k,.0205),.22));l=max(l,blk(p,vec2(.122,y+P*.5),vec2(.034+.006*k,.0205),-.22));
    l=max(l,blk(p,vec2(-.036,y+P*.42),vec2(.030,.0175),-.55));l=max(l,blk(p,vec2(.036,y+P*.92),vec2(.030,.0175),.55));l=max(l,blk(p,vec2(.036,y-P*.08),vec2(.030,.0175),.55));}
  vec2 q=vec2(u.x*.36,u.y*.52);float n=tn(vec2(u.x*12.,u.y*16.),16.,3.),n2=tn(vec2(u.x*52.,u.y*75.),75.,4.),n3=tn(vec2(u.x*130.,u.y*190.),190.,5.);return mix(.0085+.004*(n-.5),-.0045,l)+(n2-.5)*.0030+(n3-.5)*.0016;}
void main(){vec2 e=vec2(1./256.,1./512.);o=vec4(H(vT),(H(vT+vec2(e.x,0.))-H(vT-vec2(e.x,0.)))/(2.*e.x*.36),(H(vT+vec2(0.,e.y))-H(vT-vec2(0.,e.y)))/(2.*e.y*.52),1.);}`;
const makeMud=()=>{const key=[MUDH,MUDS,MGR,MCR,MFO,TREAD].join('')+MDN;if(W.mudKey===key)return;for(const k of ['muT','muF','trd'])G.del(W[k]);W.muT=bakeA('ground',MDN,2,[MUDC,MUDS],MUDH);W.muF=bakeA('grit',1024,3,[MGR,MCR,MFO]);W.trd=bake('tread',256,512,'rgba16f',TREAD);W.mudKey=key;};

/* ---------- ruts: what the wheels leave in the ground, and it stays ----------
   A ribbon lies along the way of every wheel, sampled at fixed moments of the stunt clock, so nothing in it ever moves; a dot of it knows when the
   wheel came by. Painted old to new into two pictures the size of the film's: what is newer covers what is older.
   layer 0: height it adds (m), slope x, slope z, how much of the old ground is gone.   layer 1: the rut's floor (m), how much water is still pushed out,
   bare mud too small to see as a shape (from high up), the same how-much.   layer 2: light, r g b of the drawn tracks, and in a the glow of the water.
   K.tracks go the same way, only they lie there from the start */
const RTV=`layout(location=0) in vec4 aA;layout(location=1) in vec4 aB;layout(location=2) in vec4 aC;uniform mat4 uVP;uniform float uY;uniform vec2 uOff,uPix,uOver;uniform vec4 uGrow;out vec4 vA;out vec4 vB;out vec2 vT;out vec2 vW;
void main(){vec2 n=vec2(-aB.y,aB.x),c=aA.xy+uOff;vec4 p=uVP*vec4(c.x,uY,c.y,1.),q=uVP*vec4(c.x+n.x,uY,c.y+n.y,1.);float s=sign(aA.z);
  /* never thinner than the picture can show */
  vec2 e=p.w>.05&&q.w>.05?(q.xy/q.w-p.xy/p.w)*.5*uPix:vec2(1e3);float px=1./max(length(e),1e-3),E=max(aA.w+uGrow.x,uGrow.y*px)+uGrow.z*px;vA=vec4(s*E,aB.z,aB.w,aA.w);vB=aC;vT=aB.xy;vW=c+n*s*E;gl_Position=uVP*vec4(vW.x,uY,vW.y,1.);gl_Position.xy*=uOver;}`;
const RTF=`in vec4 vA;in vec4 vB;in vec2 vT;in vec2 vW;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;uniform sampler2D uTear,uTread;uniform vec4 uCut;uniform vec4 uRk;uniform vec3 uSunDir;
/* a band of half width w round c, its edges as soft as s: right in sum however small it gets */
float band(float d,float c,float w,float s){return smoothstep(-s,s,d-c+w)-smoothstep(-s,s,d-c-w);}
float D,H,hw,sf,oS,S;
float prof(float d){return -D*band(d,0.,hw-.012,.030+sf)+H*band(d*S,hw+.058+.055*oS,.028+.022*oS,.048+.060*oS+sf);}
void main(){float d=vA.x,m=vA.y,age=uCut.x-vA.z;if(vA.z<uCut.z||vA.z>uCut.w||age<0.)discard;float k=vB.y*uRk.x*(1.-smoothstep(uCut.y*.7,uCut.y,age));if(k<.004)discard;
  float a=fwidth(d),am=fwidth(m),sd=vB.w,sk=vB.x,ask=abs(sk),far=smoothstep(.05,.22,a),lm=log2(max(am,1e-5)*1024.);vec2 t=normalize(vT),n=vec2(-t.y,t.x);sf=.5*a;
#define TE(u,s) textureLod(uTear,u,max(lm+s,0.))
  vec4 e1=TE(vec2(m*.085+sd*.37,sd*.217+.1),-3.6),e2=TE(vec2(m*.31+sd*.7,sd*.137+.6),-1.7);d+=(TE(vec2(m*.021+sd*.13,.77),-5.6).r-.5)*.16;S=d>0.?1.:-1.;   /* nobody drives the same line twice */
  hw=max(vA.w,.72*a*uRk.z*uRk.w)*(1.+.30*(e1.r-.5)+.16*(e2.r-.5));D=k*(.010+.030*e1.r+.040*smoothstep(.25,.75,TE(vec2(m*.22+sd*.41,d*.5+.55),-2.).r*.6+e2.r*.4));
  /* a sideways wheel shoves the mud out over one side and hardly any over the other; here a heap, there hardly anything */
  float o=smoothstep(.04,.45,ask),q1=d>0.?e2.r*.75+e1.r*.30:TE(vec2(m*.29+sd*.31+.5,sd*.337+.2),-1.8).r*.75+e1.r*.30,g1=TE(vec2(m*.055+sd*.23,.18+sd*.1)+(d>0.?vec2(0.):vec2(.4,.45)),-4.2).r;
  oS=sk*S>0.?o:0.;H=k*(.010+.050*smoothstep(.12,.74,q1))*(sk*S>0.?1.+.55*o:1.-.75*o)*(.68+.32*smoothstep(.22,.60,g1));
  float ee=max(.007,sf),h=prof(d),sx=(prof(d+ee)-prof(d-ee))/(2.*ee),sm=0.,in_=band(d,0.,hw,.025+sf),lip=band(d*S,hw+.055+.055*oS,.050+.03*oS,.03+.04*oS+sf);
  if(a<.08){float fi=1.-smoothstep(.03,.08,a);
    /* the print, soft where the wheel spun, gone where it slid; there long scratches run along the way instead */
    if(in_>.002){float w=in_*(1.-.5*vB.z)*(1.-smoothstep(.12,.55,ask))*fi*k;if(w>.002){vec4 q=texture(uTread,vec2(d/.36+.5,m/.52));h+=q.r*w;sx+=q.g*w;sm+=q.b*w;}
      vec2 c=vec2(m*.55+sd*.3,d*1.55+sd*.11);c.y+=(e2.r-.5)*.10+(e1.r-.5)*.12;const float ce=.0055;float s0=texture(uTear,c).a,s1=texture(uTear,c+vec2(0.,ce*1.55)).a,br=smoothstep(.30,.62,TE(vec2(m*.37+sd,d*.9),-1.4).r);w=in_*k*(.0025+.0085*max(.45*vB.z,smoothstep(.1,.6,ask)))*fi*(.25+.75*br);h+=(s0-.5)*w;sx+=(s1-s0)/ce*w;}
    /* what is pushed up is lumps and crumbs */
    if(lip>.002){vec2 g=vec2(m,d)*2.1+vec2(sd*.17,.3);const float ge=.006;float l0=texture(uTear,g).r,l1=texture(uTear,g+vec2(ge*2.1,0.)).r,l2=texture(uTear,g+vec2(0.,ge*2.1)).r,w=lip*k*.050*fi;h+=(l0-.5)*w;sm+=(l1-l0)/ge*w;sx+=(l2-l0)/ge*w;}}
  float w=min(1.,k*1.6)*band(d,0.,hw+.085+.115*oS,.05+.05*oS+sf),fr=exp(-age*uRk.y);
  /* from high up: a dot is wider than the lip. Then it is told how much of it is bare mud, and that the lip's sunny side faces the light */
  float bare=clamp(lip*.95+in_*(.30+.6*uRk.z)+.25*band(d,0.,hw+.2,.12+sf),0.,1.)*far*min(k,1.)*mix(.72+.5*e2.r,1.,uRk.z);vec2 su=uSunDir.xz/max(length(uSunDir.xz),1e-4);float sn=dot(n,su);
  vec2 sl=n*sx+t*sm;sl=mix(sl,-n*sign(sn)*.34*clamp(lip+.4*in_,0.,1.)*k*(.06+2.6*max(e2.b*e2.r-.12,0.)+.12*e1.r),far);   /* (a slope falls away from the light it faces) */
  o0=vec4(h,sl,1.)*w;o1=vec4(-D*in_,fr*in_,bare,1.)*w;}`;
/* the light of the drawn tracks: a thin line where each wheel ran, and what it throws into the water beside it */
const GLF=`in vec4 vA;in vec4 vB;in vec2 vT;in vec2 vW;out vec4 o;uniform sampler2D uTear;uniform vec4 uCut,uRun,uMid;uniform vec3 uCol;uniform float uHalo,uClk;
void main(){float d=vA.x,m=vA.y;if(vA.z<uCut.z||vA.z>uCut.w)discard;float a=max(fwidth(d),1e-4),cw=vA.w*.42,q=max(cw,.75*a),L=max(.30*uHalo,1.6*a);
  /* how far the light has come: along the track, or outward from a middle */
  float x=uMid.w>=0.?uMid.z-length(vW-uMid.xy):(uRun.z-abs(m-uRun.x)),fr=uRun.w,lit=smoothstep(-fr*.12,fr*.10,x);if(lit<.002)discard;float head=exp(-max(x,0.)/fr)*uRun.y;
  /* never quite even: brighter places wander along it, slowly */
  float v=.86+.20*texture(uTear,vec2(m*.012-uClk*.010,.31)).r+.22*texture(uTear,vec2(m*.0031+uClk*.004,.73)).r;
  float n=texture(uTear,vec2(m*.8,d*1.6+.2)).r,near=1.-smoothstep(.02,.07,a),core=exp(-d*d/(q*q))*mix(1.,.45+1.0*n,near)*pow(cw/q,.55),halo=.115/(1.+d*d/(L*L))+.035*exp(-abs(d)/(1.1*uHalo+2.*a));
  float R=abs(d)/(2.6*uHalo+7.*a);halo*=1.-smoothstep(.45,1.,R);{float er=min(vA.z-uCut.z,uCut.w-vA.z)/max(fwidth(vA.z),1e-6);halo*=smoothstep(0.,24.,er);core*=smoothstep(0.,3.,er);}   /* the light of a line fades out at its ends, it is not cut off */
  /* close to the lens it is no tube: light in stirred water, threads and gaps */
  {float nr=1.-smoothstep(.005,.028,a);if(nr>0.){vec4 x1=texture(uTear,vec2(m*.31,d*1.7+.2)),x2=texture(uTear,vec2(m*.83+.4,d*3.9+.6));core*=mix(1.,.30+1.15*smoothstep(.22,.78,x1.r*.6+x2.r*.4)+.25*x2.a,nr);}}
  float I=(core*1.25+halo)*v*lit*(1.+1.2*head);o=vec4(uCol*vec3(mix(.25,1.,smoothstep(.2,1.4,I)),mix(.50,1.,smoothstep(.1,.9,I)),1.)*I,0.);}`;   /* the weaker, the deeper the blue */
const strip=(cap,L)=>{const vao=gl.createVertexArray(),b=gl.createBuffer(),ib=gl.createBuffer(),id=new Uint32Array(cap*L*6);let q=0;for(let i=0;i<cap;i++)for(let l=0;l<L;l++){const a=(i*L+l)*2,c=a+L*2;id.set([a,a+1,c,a+1,c+1,c],q);q+=6;}
  gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,(cap+1)*L*96,gl.DYNAMIC_DRAW);for(let i=0;i<3;i++){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,48,i*16);}gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,id,gl.STATIC_DRAW);gl.bindVertexArray(null);
  return {vao,L,put(a,row){gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferSubData(gl.ARRAY_BUFFER,row*L*96,a);},draw(i0,i1){if(i1<=i0)return;gl.drawElements(gl.TRIANGLES,(i1-i0)*L*6,gl.UNSIGNED_INT,i0*L*24);},del(){gl.deleteVertexArray(vao);gl.deleteBuffer(b);gl.deleteBuffer(ib);}};};
const RATE=40,TRK=W.trk||(W.trk={cars:new Map(),laid:new Map()});
/* the four wheels of a truck, 40 moments a second */
const carRut=(F,s,keep)=>{let q=TRK.cars.get(F);const k1=Math.ceil(s*RATE)+2,kw=Math.floor((s-keep)*RATE)-1;
  if(!q||k1>=q.k0+q.cap||kw<q.k0){if(q)q.st.del();const cap=Math.ceil((keep+14)*RATE)+8;q={k0:kw,cap,k1:kw-1,R:[],at:new Map(),st:strip(cap,4)};TRK.cars.set(F,q);q.o=was(F,kw/RATE);q.m0=odo(F,kw/RATE);}
  const row=k=>{const i=k-q.k0+1;if(q.R[i])return q.R[i];const T=k/RATE,c=was(F,T),a=Math.cos(c.yaw),b=-Math.sin(c.yaw);return q.R[i]={p:WHEELS.map(w=>[c.x+a*w[0]-b*w[1],c.z+b*w[0]+a*w[1]]),a,b,w:c.w,sp:Math.max(0,+F.f('spin',T)||0),x:c.x,z:c.z};};
  if(q.k1<k1){const n=k1-q.k1,A=new Float32Array(n*96);for(let j=0;j<n;j++){const k=q.k1+1+j,r=row(k),u=row(k-1),v=row(k+1);r.m=k===q.k0?q.m0:u.m+Math.hypot(r.x-u.x,r.z-u.z);
      WHEELS.forEach((wh,l)=>{let tx=v.p[l][0]-u.p[l][0],tz=v.p[l][1]-u.p[l][1];const d=Math.hypot(tx,tz);if(d<1e-3){tx=r.a;tz=r.b;}else{tx/=d;tz/=d;}const sk=r.a*tz-r.b*tx,co=Math.abs(r.a*tx+r.b*tz),hw=.150*co+.30*Math.abs(sk),sm=cl(r.sp*(l<2?.55:1)/13);
        for(let e=0;e<2;e++)A.set([r.p[l][0]-q.o.x,r.p[l][1]-q.o.z,e?1:-1,hw, tx,tz,r.m+l*3.1,k/RATE, sk,r.w,sm,l*.731+(TRK.cars.size%7)*.213],(j*8+l*2+e)*12);});}
    q.st.put(A,q.k1+1-q.k0);for(let k=q.k1+1;k<=k1;k++)lap(q,k);q.k1=k1;}
  return q;};
/* a truck that goes round and round on one line: what it has run over twice more since then nobody sees any longer, and it need not be painted */
const lap=(q,k)=>{const r=row_(q,k),u=row_(q,k-1);if(!r||!u)return;let tx=r.x-u.x,tz=r.z-u.z;const d=Math.hypot(tx,tz),X=Math.round(r.x*2),Z=Math.round(r.z*2);r.hit=0;r.last=-1e9;r.gone=1e9;
  if(d>.02&&r.w>.7){tx/=d;tz/=d;for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)for(const [n,o] of q.at.get((X+i)+','+(Z+j))||[]){if(n>k-60||o.last>k-30||o.hit>1)continue;const dx=o.x-r.x,dz=o.z-r.z;if(Math.abs(dx*tz-dz*tx)<.12&&Math.abs(dx*tx+dz*tz)<.40&&o.a*r.a+o.b*r.b>.997){o.last=k;if(++o.hit===2)o.gone=k;}}}
  const c=X+','+Z;if(!q.at.has(c))q.at.set(c,[]);q.at.get(c).push([k,r]);};
const row_=(q,k)=>q.R[k-q.k0+1],BIT=30,unseen=(q,k,now)=>{for(let i=k;i<=k+BIT;i++){const r=row_(q,i);if(!r||!(r.gone<=now))return false;}return true;};
/* a drawn track: any path(s); known again by a few of its places, so the film may make the function afresh for every picture */
const laid=t=>{const w=t.w??1,a=Math.min(t.s0,t.s1),b=Math.max(t.s0,t.s1),f=u=>t.path(u),sig=[0,1.37,5.1,11.3,-3.3,40.7].map(u=>f(u).map(v=>v.toFixed(2))).join()+'/'+w;let q=TRK.laid.get(sig);if(q&&a>=q.a-1e-6&&b<=q.b+1e-6){q.used=K.n0;return q;}
  const pad=q?(b-a)*.35+1:0,A0=Math.min(a,q?q.a:a)-(q&&a<q.a?pad:0),B0=Math.max(b,q?q.b:b)+(q&&b>q.b?pad:0);if(q)q.st.del();
  let vm=0;for(let i=0;i<200;i++){const u=mix(A0,B0,i/199),p=f(u),r=f(u+1e-3);vm=Math.max(vm,Math.hypot(r[0]-p[0],r[1]-p[1])*1e3);}
  const n=Math.max(8,Math.min(30000,Math.ceil((B0-A0)*vm/.9))),ds=(B0-A0)/n,o=f(A0),st=strip(n,2),V=new Float32Array((n+1)*48),M=new Float32Array(n+1);let m=0,P=o;
  for(let i=0;i<=n;i++){const u=A0+i*ds,p=f(u),h=ds*.5,g=f(u-h),e=f(u+h);let tx=e[0]-g[0],tz=e[1]-g[1];const l=Math.hypot(tx,tz)||1;tx/=l;tz/=l;m+=Math.hypot(p[0]-P[0],p[1]-P[1]);P=p;M[i]=m;
    for(let j=0;j<2;j++)for(let e2=0;e2<2;e2++)V.set([p[0]-tz*(j?.87:-.87)*w-o[0],p[1]+tx*(j?.87:-.87)*w-o[1],e2?1:-1,.155*w, tx,tz,m+j*17.3,u, 0,1,.25,j*.731+.4],(i*4+j*2+e2)*12);}
  st.put(V,0);q={st,a:A0,b:B0,ds,n,o,M,used:K.n0,at(u){const x=cl((u-A0)/ds,0,n),i=Math.min(n-1,Math.floor(x));return mix(M[i],M[i+1],x-i);}};TRK.laid.set(sig,q);
  if(TRK.laid.size>10){const L=[...TRK.laid].sort((x,y)=>x[1].used-y[1].used)[0];if(L[1]!==q){L[1].st.del();TRK.laid.delete(L[0]);}}return q;};
/* how bright "1" is: at night a little light is plenty, at dusk it has the sky to beat (as in light.js) */
const shine=()=>{const l=K.L||{};if(l.glow)return l.glow;const m=c=>.2126*c[0]+.7152*c[1]+.0722*c[2],q=(m(SKY.skyHor)+m(SKY.ambUp))*.5;return cl(2.8*Math.pow(q/.23,.68),.12,6);};
const laidList=()=>(K.tracks||[]).filter(t=>t&&t.path&&Math.abs(t.s1-t.s0)>1e-4);
const rutRoom=()=>{const w=R.iw,h=R.ih;if(W.ruT&&W.ruW===w&&W.ruH===h)return;if(W.ruT){G.del(W.ruT);G.delTarget(W.ruF);G.delTarget(W.glF);}W.ruW=w;W.ruH=h;const g=W.ruM=Math.round(h*.07);W.ruT=G.texture(w+2*g,h+2*g,'rgba16f',{layers:3});   /* a margin all round: a lip just outside the picture still stands in front of what is inside */
  W.ruF=G.target([{tex:W.ruT,layer:0},{tex:W.ruT,layer:1}]);W.glF=G.target([{tex:W.ruT,layer:2}]);};
const ruts=(U,p,s)=>{const w=R.iw,h=R.ih;
  if(W.ruK!==RTV+RTF+GLF){W.ruK=RTV+RTF+GLF;W.ruP=G.program('mud ruts',RTV,RTF);W.gtP=G.program('mud lit tracks',RTV,GLF);}
  const L=laidList();W.ruOn=(p.ruts>0&&K.F&&K.F.length>0)||L.length>0;gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);
  if(W.ruOn){G.bind(W.ruF);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);const P=G.use(W.ruP);G.uni(P,'uVP',U.uVP);G.uni(P,'uY',p.lev);G.uni(P,'uPix',[w,h]);G.uni(P,'uOver',[w/W.ruT.w,h/W.ruT.h]);G.uni(P,'uSunDir',U.uSunDir);G.tex(P,{uTear:W.tear,uTread:W.trd});
    for(const t of L){const k=t.k??1;if(k<=0)continue;const q=laid(t),a=Math.min(t.s0,t.s1),b=Math.max(t.s0,t.s1);G.uni(P,'uGrow',[.19*(t.w??1),0,2.4,0]);G.uni(P,'uOff',[q.o[0]-RO[0],q.o[1]-RO[2]]);G.uni(P,'uCut',[1e6,1e9,a,b]);G.uni(P,'uRk',[1.15*k,9,1,cl(k,1,3)]);gl.bindVertexArray(q.st.vao);q.st.draw(Math.max(0,Math.floor((a-q.a)/q.ds)),Math.min(q.n,Math.ceil((b-q.a)/q.ds)));}
    if(p.ruts>0&&K.F&&K.F.length){const C=K.F.slice(0,6).map(F=>carRut(F,s,p.keep)),k1=Math.ceil(s*RATE),k0=Math.floor((s-p.keep)*RATE/BIT)*BIT;G.uni(P,'uGrow',[.34,0,1.2,0]);G.uni(P,'uCut',[s,p.keep,-1e9,1e9]);G.uni(P,'uRk',[p.ruts,1/p.creep,0,0]);
      for(let k=k0;k<k1;k+=BIT)for(const q of C){if(unseen(q,k,k1))continue;G.uni(P,'uOff',[q.o.x-RO[0],q.o.z-RO[2]]);gl.bindVertexArray(q.st.vao);q.st.draw(Math.max(0,k-q.k0),Math.min(q.k1-q.k0,Math.min(k+BIT,k1)-q.k0));}}}
  W.glOn=p.glow>0||L.some(t=>(t.glow??0)>0);const g=shine();
  if(L.some(t=>(t.glow??0)>0)){G.bind(W.glF,[0,0,w,h]);if(!(p.glow>0)){gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);}gl.enable(gl.BLEND);gl.blendEquation(gl.MAX);gl.blendFunc(gl.ONE,gl.ONE);const P=G.use(W.gtP);G.uni(P,'uVP',U.uVP);G.uni(P,'uY',p.lev);G.uni(P,'uPix',[w,h]);G.uni(P,'uOver',[1,1]);G.tex(P,{uTear:W.tear});G.uni(P,'uClk',K.T||0);
    for(const t of L){const f=t.grow??1;if(!((t.glow??0)>0)||f<=0)continue;const q=laid(t),a=Math.min(t.s0,t.s1),b=Math.max(t.s0,t.s1),ha=t.halo??1,m0=q.at(t.s0),len=Math.abs(q.at(t.s1)-m0),fr=t.front??cl(len*.02,3,22);
      G.uni(P,'uGrow',[2.6*ha,0,7,0]);G.uni(P,'uOff',[q.o[0]-RO[0],q.o[1]-RO[2]]);G.uni(P,'uCut',[0,0,a,b]);G.uni(P,'uCol',(t.col||p.glowCol).map(v=>v*t.glow*g*.8));G.uni(P,'uHalo',ha);
      const hd=1-ss(.93,1,f);G.uni(P,'uRun',[m0,hd,f>=1?1e9:len*f,fr]);G.uni(P,'uMid',t.mid?[t.mid[0]-RO[0],t.mid[1]-RO[2],f>=1?1e9:mix(...(t.reach||[0,200]),f),1]:[0,0,0,-1]);
      gl.bindVertexArray(q.st.vao);q.st.draw(Math.max(0,Math.floor((a-q.a)/q.ds)),Math.min(q.n,Math.ceil((b-q.a)/q.ds)));}
    gl.blendEquation(gl.FUNC_ADD);}
  gl.bindVertexArray(null);gl.disable(gl.BLEND);};
const freeCars=()=>{for(const q of TRK.cars.values())q.st.del();TRK.cars.clear();};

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
uniform vec3 uTint,uSalt;uniform vec4 uScat;uniform vec2 uOrgW,uC0,uR0,uR1,uG0;uniform vec4 uWind;uniform vec3 uRG;uniform float uMirOn,uShut;
uniform sampler2D uCA,uCB,uGr,uRip0,uRip1,uWake,uMir,uMirV;
#ifdef RICH
uniform highp sampler2DArray uMT,uMF,uRut;   /* the mud by the metre and by the hand; what the wheels did, and light */
uniform vec4 uMu,uMb;                  /* how muddy, are there ruts, is there light, stunt clock; bars' height, how far the ground lies up, grit, foam */
uniform vec3 uMWet,uMDry,uGlowC;uniform vec4 uC1,uFo;uniform vec2 uOver,uR2,uBar;uniform int uMarg;
#endif
#define HM ${HM}
vec3 fogOver(vec3 col,vec3 P,float vd){float far=max(vd-160.,0.);
#ifdef RICH
  /* from high up most of the way down runs through clear air: the haze lies low */
  {float h=max(uCam.y-P.y,0.)*max(uFogFall,.004);far*=(1.-exp(-h))/max(h,1e-3);}
#endif
  float a=1.-exp(-uFogDen*exp(-max(P.y,0.)*uFogFall)*far);if(a<=.002)return col;vec3 h=normalize(vec3(P.x-uCam.x,.02*vd,P.z-uCam.z));return mix(col,mix(uFogCol,uSkyOn>.5?skyDome(h,4.):uSkyHor,smoothstep(160.,700.,vd)),a);}
/* how much of the sky water gives back: real water, a little helped when looking down at it, as a polished picture would */
float fres(float c){float p=1.-clamp(c,0.,1.),q=p*p;return .045+.955*q*q*mix(p,1.,.35);}
/* the light the whole sky throws on the ground */
vec3 skyFill(float up){return mix(uAmbDn,mix(uAmbUp,uSkyHor*.36+uSkyZen*.64,.55),up);}
#ifdef PROBE
/* in the little mirror box round the truck: only what its paint shows of the water */
void main(){vec3 E=uCam-vP;float d=length(E);vec3 V=E/d,R=reflect(-V,vec3(0,1,0));float F=clamp(fres(V.y)*uB.z,0.,1.);vec3 sky=uSkyOn>.5?skyDome(R,2.):mix(uSkyHor,uSkyZen,saturate(R.y*2.));
  Surf s;s.P=vP;s.V=V;s.N=vec3(0,1,0);s.Nc=s.N;s.diff=uSalt*.8;
#ifdef RICH
  s.diff=mix(s.diff,uMWet*1.2,uMu.x);
#endif
  s.F0=vec3(.02);s.rough=.3;s.ao=1.;s.clear=0.;s.clearR=.05;s.spec=0.;s.trans=0.;vec3 f=directAll(s,gl_FragCoord.xy,d)+skyFill(1.)*s.diff;oCol=vec4(fogOver(mix(f,sky,F),vP,d),1.);}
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
#ifdef RICH
/* low bars drawn out along the ebb, broad and narrow, with stretches of open water between: about -1..1 */
float bars(vec2 p,float fp){vec2 q=vec2(dot(p,vec2(.83,.557)),dot(p,vec2(-.557,.83)));q+=(vec2(vn(p*.021+3.),vn(p*.021+vec2(41.,7.)))-.5)*46.+(vec2(vn(p*.094),vn(p*.094+vec2(9.,33.)))-.5)*9.;
  float a=vn(q*vec2(.020,.078)),b=vn(q*vec2(.055,.21)+7.),c=vn(q*vec2(.19,.52)+3.),e=vn(p*.0063+11.);return ((a-.5)*1.40+(b-.5)*.74+(c-.5)*.30*(1.-smoothstep(1.,3.,fp))+(e-.5)*.70)*1.25;}
bool hasR=false;float mm=0.,lodM=0.,lodD=0.,levG=0.,hLow=0.;vec2 pS,pG,pM,pF;vec4 cl0,clV;
/* how far the ground, or the water that stands on it, rises over the still water at d (t: the same place along the line of sight) */
float sAt(vec2 d,float t){float e=0.;if(mm<1.)e=(textureLod(uCA,(pS+d)/${CRL}.,lodA).r*HM*uB.x+(textureLod(uGr,(pG+d)/.62,lodG).b-.45)*.011)*(1.-mm);
  if(mm>0.){float g=textureLod(uMT,vec3((pM+d)/${MDL}.,0.),lodM).r*.05;if(lodD<5.&&g-levG>-.009)g+=textureLod(uMF,vec3((pF+d)/${MFL},0.),lodD).b*.001*uMb.z;e+=g*mm;}
  if(hasR){vec4 c=cl0+clV*t;vec2 u=c.xy/c.w*uOver*.5+.5;vec4 a=textureLod(uRut,vec3(u,0.),0.),b=textureLod(uRut,vec3(u,1.),0.);e=mix(e,hLow,a.a*.85)+a.r-levG;return max(e,min(0.,hLow+b.r-.004-levG)*b.g);}
  return max(e-levG,0.);}
/* foam in small rafts, each turning slowly about itself */
vec2 rafts(vec2 p,float c,float k,float amt,float lod){vec2 i=mod(floor(p/c),256.),h=h22(i+k),h2=h22(i+k+71.),q=p/c-floor(p/c)-(.5+(h-.5)*.34);float on=smoothstep(h2.x*.85,h2.x*.85+.22,amt);if(on<=0.)return vec2(0.);
  float an=h.x*6.28+uMu.w*(h2.y-.5)*1.5,cs=cos(an),sn=sin(an);q=vec2(cs*q.x-sn*q.y,sn*q.x+cs*q.y);float e=length(q*vec2(1.,1.15+1.7*h.y))*(1.5+2.*h2.y)+(vn(q*3.1+h*91.)-.5)*.9+(texture(uGr,q*.33+h).b-.5)*1.1;float in_=1.-smoothstep(.25,.95,e);if(in_<=0.)return vec2(0.);
  vec2 b=textureLod(uMF,vec3(q*c/.30+h2,2.),lod).rg;return vec2(b.x*in_*on,b.y);}
#endif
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
#ifdef RICH
  /* from high up the one square of long waves would show as a grid: there a second one, turned and larger, breaks it up */
  if(fp>.10){float w=smoothstep(.10,.35,fp);const vec2 cs=vec2(.6632,.2650);vec4 b=soft4(uRip1,vec2(X.x*cs.x-X.y*cs.y,X.x*cs.y+X.y*cs.x)/uRG.y+uR2,fp/uRG.y*.71);b.xy=vec2(b.x*.9286+b.y*.3710,-b.x*.3710+b.y*.9286);r1=mix(r1,vec4((r1.xy+b.xy)*.707,(r1.z+b.z)*.707,.5*(r1.w+b.w)),w);}
#endif
  float ch=wk.b,k0=.050*am+.13*ch,k1=.026*am+.0055*uB.w;        /* root mean square slope of the small waves and the long ones */
  vec2 sl=r0.xy*k0+r1.xy*k1+wk.xy*.19;
  float s2=max(r0.w-dot(r0.xy,r0.xy),0.)*k0*k0+max(r1.w-dot(r1.xy,r1.xy),0.)*k1*k1+ch*ch*.003;   /* what is too small to see here */
  float cu=(r0.z*k0*6.2832/uRG.x+r1.z*k1*6.2832/uRG.y)*(1.-smoothstep(.01,.05,fp));
  if(fp<.2)cu+=.19*clamp(dot(dFdx(wk.xy),dx)/dot(dx,dx)+dot(dFdy(wk.xy),dy)/dot(dy,dy),-60.,60.)*(1.-smoothstep(.06,.2,fp));
  sl*=1.-.35*smoothstep(.0,.05,s2);
  vec3 N=normalize(vec3(-sl.x,1.,-sl.y));{float nv=dot(N,V),lo=min(V.y,.01)*.5;if(nv<lo)N=normalize(N+V*(lo-nv));}
  float sg=sqrt(s2*.5);
  /* ---- the ground under it */
#ifdef RICH
  float near=1.-smoothstep(1200.,2200.,dist),cover=0.,dep=uA.x,ao=1.,wetK=1.,spark=0.,foam=0.,foamG=0.,rgM=.3;vec3 alb=mix(uSalt*.70,uMWet,uMu.x),Nc=vec3(0,1,0),foamA=vec3(0.);vec4 ru0=vec4(0.),ru1=vec4(0.);
  if(near>0.){
    vec2 bend=vec2(vn(wp*.031),vn(wp*.031+vec2(51.,17.)))*5.+vec2(vn(wp*.0083+3.),vn(wp*.0083+vec2(9.,77.)))*17.;
    /* salt goes over into mud patch by patch */
    mm=uMu.x>=.999?1.:uMu.x<=.001?0.:0.;float stain=0.;if(uMu.x>.001&&uMu.x<.999){float q=((vn(wp*.10+5.)*.5+vn(wp*.37+1.)*.3+vn(wp*1.7+9.)*.2)-.5)*1.7+.5,u=uMu.x*1.5-.25;mm=smoothstep(q-.16,q+.16,u);stain=smoothstep(q-.55,q+.25,u);}
    lodA=max(0.,log2(fn/.0143));lodG=max(1.,log2(fn/.0012)+.5);lodM=max(0.,log2(fn/.0117));lodD=max(0.,log2(fn/.00125)+.35);
    pS=X+uC0+bend;pG=X+uG0;pM=X+uC1.xy+bend*1.2;pF=X+uC1.zw;
    float base=0.;if(mm<1.){base=((vn(wp*.047+7.)*.6+vn(wp*.013+1.7)*.4+.16*vn(wp*.19))/1.16-.5)*2.;base*=abs(base)*.4+.8;}
    float lev=mix(uA.x-base*uA.y,uA.x-uMb.y-(mm>0.?bars(wp+uBar,fp)*uMb.x:0.),mm);levG=lev;hLow=mix(.30*HM*uB.x,mm>0.?textureLod(uMT,vec3(pM/${MDL}.,0.),max(lodM,5.5)).r*.05:0.,mm);
    cl0=uVP*vec4(X.x,uY,X.y,1.);clV=uVP*vec4(V.x,0.,V.z,0.);
    float dep0=clamp(lev-hLow,0.,.05);vec2 off=V.xz/max(sqrt(1.-.56*(1.-V.y*V.y)),.4)*.75*-dep0+sl*dep0*1.2;off*=1.-smoothstep(.02,.2,fp);
    /* close to the lens the ground really stands up, and a rut that the water has not filled again really goes down: the line of sight is followed to where it meets one or the other */
    float rl=(1.-smoothstep(6.,13.,dist))*(1.-smoothstep(.02,.10,mwl)),hit=0.,tz=0.;rimT=0.;
    if(uMu.y>.5){ru0=texelFetch(uRut,ivec3(ivec2(gl_FragCoord.xy)+uMarg,0),0);ru1=texelFetch(uRut,ivec3(ivec2(gl_FragCoord.xy)+uMarg,1),0);}
    if(rl>0.){float hi=max(HM*uB.x*.62*(1.-mm),.019*mm);
      /* is there a rut anywhere under this line of sight? two looks along it */
      if(uMu.y>.5){hasR=ru0.a>.002;if(!hasR){float T=min((hi+.050-lev)*rl/max(V.y,.07),1.2);if(T>0.){vec4 c=cl0+clV*T,b=cl0+clV*T*.5;hasR=textureLod(uRut,vec3(c.xy/c.w*uOver*.5+.5,0.),0.).a+textureLod(uRut,vec3(b.xy/b.w*uOver*.5+.5,0.),0.).a>.002;}}}
      float top=hi+(hasR?.050:0.)-lev;
      if(top>0.){float T=top*rl/max(V.y,.07),n=hasR?12.:8.,st=T/n,t=T,lo=t;for(int i=0;i<12;i++){if(sAt(V.xz*t,t)>t*V.y/rl){for(int k=0;k<4;k++){float m=(t+lo)*.5;if(sAt(V.xz*m,m)>m*V.y/rl)t=m;else lo=m;}hit=1.;tz=t;break;}lo=t;t-=st;if(t<=.0001)break;}
        if(hit<.5)for(int i=1;i<6;i++){float q=T*float(i)/5.;rimT=max(rimT,smoothstep(-.0012,.0012,sAt(-V.xz*q,-q)-.0004-q*V.y/rl)*rl);}}
      if(hit<.5&&ru1.g>.02&&sAt(vec2(0.),0.)<-.0012){float st=.055*rl/max(V.y,.10)/9.,t=0.,lo=0.;rimT=0.;for(int i=0;i<9;i++){lo=t;t-=st;if(sAt(V.xz*t,t)>t*V.y/rl){for(int k=0;k<4;k++){float m=(t+lo)*.5;if(sAt(V.xz*m,m)>m*V.y/rl)t=m;else lo=m;}break;}}tz=t;}
      if(tz!=0.){off=V.xz*tz;if(uMu.y>.5){vec4 c=cl0+clV*tz;vec2 u=c.xy/c.w*uOver*.5+.5;ru0=textureLod(uRut,vec3(u,0.),0.);ru1=textureLod(uRut,vec3(u,1.),0.);}}}
    float gk=1.-smoothstep(.0015,.012,fp),h=0.,sd=0.,hg=0.;vec2 cs=vec2(0.);run=smoothstep(.012,.05,mwl);vec3 alS=uSalt;vec4 gr=vec4(.5,.5,.45,.5);
    if(mm<1.){vec2 cp=pS+off,uv=cp/${CRL}.,ux=gx/${CRL}.,uy=gy/${CRL}.;vec4 a=textureGrad(uCA,uv,ux,uy),b=textureGrad(uCB,uv,ux,uy);if(gk>0.)gr=mix(gr,textureGrad(uGr,(pG+off)/.62,gx/.62,gy/.62),gk*(1.-.85*run));
      hg=a.r*HM*uB.x;sd=sqrt(max(a.a-a.r*a.r,0.))*HM*uB.x*smoothstep(.006,.03,max(fp,mwl));h=hg+(gr.b-.45)*mix(.0055,.011,rl);cs=(b.rg-.5)*2.5*uB.x*(1.-.55*run)+(gr.rg-.5)*gk*(hit>0.||h>lev?2.6:.28);ao=b.b;
      float shade=.62+.55*a.g;alS=uSalt*shade;alS=mix(alS,alS*vec3(.86,.74,.60),a.b*.55);alS*=mix(1.,.62+.5*gr.b,gk);alS=mix(alS,uMDry*(.55+.75*a.g),stain*.86);}
    if(mm>0.){vec3 g=vec3((pM+off)/${MDL}.,0.);vec4 a=textureGrad(uMT,g,gx/${MDL}.,gy/${MDL}.),b=textureGrad(uMT,vec3(g.xy,1.),gx/${MDL}.,gy/${MDL}.),d=vec4(0.,0.,0.,.5);float dk=(1.-smoothstep(.006,.024,fp))*(1.-.7*run)*uMb.z,ck=0.,crk=0.;
      if(dk>0.){vec2 q=(pF+off)/${MFL};d=textureGrad(uMF,vec3(q,0.),gx/${MFL},gy/${MFL});d.rgb*=dk*mix(1.,.40,a.b);
        /* cracks only where it has begun to dry */
        ck=smoothstep(.46,.66,vn(wp*.23+9.)*.65+vn(wp*.9+4.)*.35)*smoothstep(.003,.012,a.r*.05-lev)*(1.-ru0.a);if(ck>0.){vec4 c=textureGrad(uMF,vec3(q*1.37+.31,1.),gx*1.37/${MFL},gy*1.37/${MFL});d.rgb=d.rgb*(1.-.5*ck)+vec3(c.rg*1.37,c.b)*ck*dk;crk=c.a*ck*dk;}}
      float hm=a.r*.05+d.b*.001,sm=sqrt(max(a.a-a.r*a.r,0.))*.05*smoothstep(.006,.03,max(fp,mwl))+.0012*uMb.z*smoothstep(.002,.02,fp);vec2 c2=b.rg*(1.-.5*run)+d.rg;
      float up=max(hm-lev,0.),wt=1.-.38*smoothstep(.008,.034,up);wt=max(wt,ru0.a*.92);vec3 al=mix(uMDry,uMWet,wt)*(.60+.80*a.g)*mix(1.,.62+.76*d.a,dk);al*=mix(vec3(1.05,1.,.94),vec3(.92,.98,1.05),vn(wp*.06+2.));al*=(1.-.6*crk)*(1.-.30*ru0.a-.28*ru0.a*smoothstep(.004,.03,ru0.r))*(1.-.66*ru1.b);
      rgM=mix(.50,.27,wt)-.07*a.b*wt;ao=mix(ao,b.b,mm);
      hg=mix(hg,a.r*.05,mm);h=mix(h,hm,mm);sd=mix(sd,sm,mm);cs=mix(cs,c2,mm);alb=mix(alS,al,mm);wetK=wt;}else alb=alS;
    /* the wheels have pressed it flat, dug in and pushed it up */
    h=mix(h,hLow,ru0.a*.85)+ru0.r;cs=cs*(1.-.85*ru0.a)+ru0.gb;sd*=1.-.6*ru0.a;ao=mix(ao,1.,ru0.a*.6)*clamp(1.+ru0.r*9.,.45,1.);alb*=1.-.42*smoothstep(.30,1.1,length(ru0.gb))*ru0.a;if(mm<1.)alb=mix(alb,uMWet*1.4,ru0.a*.7*(1.-mm));
    float levL=lev+min(0.,hLow+ru1.r-.004-lev)*ru1.g;dep=levL-h;float wdt=max(length(cs)*fp*.6,.00025)+sd*1.25;cover=max(max(smoothstep(-wdt,wdt,-dep),hit),ru1.b)*near;
    if(mm<1.){float w2=1.-smoothstep(.0008,.0045,h-lev)*(1.-smoothstep(.0,.01,sd)*.4);wetK=mix(w2,wetK,mm);alb*=mix(mix(1.05,.74,w2),1.,mm);spark=(1.-mm)*gk*cover*(1.-w2)*step(.90,gr.a);}
    Nc=normalize(vec3(-cs.x,1.,-cs.y));ao=mix(1.,ao,.8);
    /* where a dot covers many little slopes the shine is broad, not a spark that comes and goes */
    {vec3 nx=dFdx(Nc),ny=dFdy(Nc);float r2=rgM*rgM;rgM=sqrt(sqrt(min(r2*r2+min(.40*(dot(nx,nx)+dot(ny,ny)),.16)+.06*smoothstep(.004,.03,fp),1.)));}
    float cau=1./clamp(1.+cu*max(dep,0.)*1.6*uScat.w,.45,2.2);alb*=mix(1.,cau,(1.-cover)*(1.-.7*mm));dep=max(dep,0.);
    /* bubbles */
    float fa=uMb.w*smoothstep(.25,.75,vn(wp*1.3)*.6+vn(wp*4.1+5.)*.4)*1.3*min(pow(max(wk.b,0.),.6)*.95,1.)*mix(1.-cover,1.-.8*ru1.g,min(ru0.a*1.3,1.))*(1.-smoothstep(16.,34.,dist));if(fa>.02){float lf=max(0.,log2(fp/.00029));vec2 a=rafts(X+uFo.xy,.21,3.,fa,lf),b=rafts(X+uFo.zw,.12,37.,fa*.9,lf);foam=clamp(max(a.x,b.x)*1.35,0.,1.)*.88;foamG=max(a.y,b.y);foamA=mix(uSalt*.8,uMDry*1.15+vec3(.10),mm)*(.45+.95*foamG);alb=mix(alb,foamA,foam);}
  }
#else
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
    float cau=1./clamp(1.+cu*max(dep,0.)*1.6*uScat.w,.45,2.2);alb*=mix(1.,cau,1.-cover);
    dep=max(dep,0.);}
#endif
  /* the wheels stir the bottom up and push the water aside: for a moment the crust shows wet and bare */
  float gone=clamp(wk.a,0.,1.)*(1.-cover)*(1.-.85*smoothstep(.06,.18,dep));dep*=1.-.85*gone;alb*=1.-(.30*gone+.26*min(ch,1.))*(1.-cover);
  float F=clamp(fres(max(dot(N,V),V.y*.5)+.55*sg)*uB.z,0.,1.);F*=1.-.35*gone;
#ifdef RICH
  F*=1.-.9*foam;
#endif
  float road=dep*(1.+1./max(V.y,.25));vec3 thru=exp(-uTint*road*2.2)*mix(1.,exp(-road*22.),1.-uB.y);
#ifdef RICH
  /* mud hangs in the water: it takes the floor away and is itself a brown a little paler than the wet ground */
  float mk=mm*(1.-exp(-road*mix(60.,16.,uB.y)*(1.+2.*min(ch,1.))));vec3 body=(alb*thru+uScat.rgb*(1.-thru.r))*(1.-mk)+mix(uMWet,uMDry,.42)*mk;body=mix(body,foamA,foam);
#endif
  /* ---- light on both */
  Surf s;s.P=vP+vec3(0.,.05*step(.01,cover),0.);s.V=V;s.ao=ao;s.clear=0.;s.clearR=.05;s.trans=0.;
  s.N=normalize(mix(N,Nc,cover));s.Nc=Nc;s.diff=mix(alb*thru+uScat.rgb*(1.-thru.r),alb,cover);s.F0=vec3(mix(.02,.035,cover));
#ifdef RICH
  s.diff=mix(body,alb,cover);
#endif
  s.rough=mix(clamp(sqrt(sqrt(4.*s2+.0002)),.055,.6),mix(.62,.42,wetK),cover);
#ifdef RICH
  s.rough=mix(s.rough,rgM,cover*mm);
#endif
  float rough2=smoothstep(.004,.030,sqrt(dot(sl,sl))*.7+sg);   /* on glassy water a lamp is mirrored, not smeared: the mirror picture has it */
  s.spec=mix(rough2*.40,1.,cover);gWet=1.-cover;gRing=mix((.10+.9*rough2)*2.5,1.,cover);   /* (.40: a lamp's streak in the water may not outshine the lamp) */
  float occ=carOcc(vP);s.ao*=mix(1.,occ,.75);
  vec3 col=directAll(s,gl_FragCoord.xy,dist),lit=col;col+=uScat.rgb*(1.-thru.r)*(1.-cover)*uSunCol*max(uSunDir.y,0.)*(1.-gSunSh)*.11;   /* the lit water around lends its blue to the shade under a truck */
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
    #ifdef RICH
    if(rimT>0.)mir=mix(mir,mix(uSalt*.85,uMWet*1.1,mm)*(lit/max(lum(s.diff),.05)*.8+skyFill(.3)*.6)+mir*.10*mm,rimT*mix(1.,.85,mm));}
#else
    if(rimT>0.)mir=mix(mir,uSalt*.85*(lit/max(lum(s.diff),.05)*.8+skyFill(.3)*.6),rimT);}
#endif
  col+=mir*wm;
#ifdef RICH
  /* wet mud shines too: every facet shows the piece of sky it is turned to, and where something stands there, that */
  if(cover*mm>.01){vec3 Rm=reflect(-V,Nc);Rm.y=max(Rm.y,.015+.12*rgM);float nv=clamp(dot(Nc,V),.04,1.),q=1.-nv,f=.036+(1.-rgM*.9)*.80*q*q*q*q*q;vec3 sk=uSkyOn>.5?skyDome(normalize(Rm),1.5+rgM*7.5):mix(uSkyHor,uSkyZen,saturate(Rm.y*2.));
    if(uMirOn>.5){vec3 Rn=reflect(-V,normalize(mix(vec3(0.,1.,0.),Nc,.30)));Rn.y=max(abs(Rn.y),.001);vec2 u0=gl_FragCoord.xy/uRes;float A0=textureLod(uMir,u0,0.).a,D0=A0>1.001?dist*max(A0/vCur.w-1.,0.):60.;vec2 u=mirAt(vP,Rn,max(D0,.5));if(u.x>.002&&u.x<.998&&u.y>.002&&u.y<.998){vec4 c=textureLod(uMir,u,0.);if(c.a>1.001)sk=mix(sk,min(c.rgb,vec3(14.)),.8);}}
    col+=sk*f*cover*mm*mix(.35,1.,ao)*mix(1.,occ,.5);}
  /* light: the drawn tracks, and all water that is touched */
  float litK=0.;if(uMu.z>.5){vec3 c0=col;vec4 g=texelFetch(uRut,ivec3(ivec2(gl_FragCoord.xy),2),0);float I=(1.-.85*cover*(1.-ru0.a))*(g.a+foam*foamG*.5);col+=g.rgb*(1.-.35*cover*mm)+uGlowC*vec3(mix(.25,1.,smoothstep(.2,1.4,I)),mix(.50,1.,smoothstep(.1,1.1,I)),1.)*I;litK=lum(col-c0)/max(lum(col),1e-5);}
#endif
  col=fogOver(col,vP,dist);
  if(any(isnan(col))||any(isinf(col)))col=vec3(0.);oCol=vec4(min(col,vec3(6e4)),clamp(vCur.w,0.,59000.));
  oNrm=vec4(octEnc(vec3(0,1,0)),.05,0.);   /* .05: the game's own corner shadows leave it alone, we have ours */
  /* what is mirrored moves as the thing mirrored moves, the crust as the crust: each dot is smeared and steadied as the one that shows more */
  bool sky_=wm>.10||run>.6;
#ifdef RICH
  if(litK>.22||ru1.b>.2)sky_=false;   /* light and tracks lie on the ground, and move with it */
#endif
  oVel=sky_?texture(uMirV,clamp(mv,vec2(.002),vec2(.998))).xy:vs;
}
#endif
`;
const defs={NOTOWN:1};
const programs=()=>{const f=SF(),key=f+SFV;if(W.sKey===key)return;W.sKey=key;W.sf=G.program('salt water',SFV,f,defs);G.finish(W.sf);W.sfp=G.program('salt water probe',SFV,f,Object.assign({PROBE:1},defs));G.finish(W.sfp);W.sfr=null;};
/* the same sheet with mud, ruts and light in it: made when a shot first asks for any of them */
const programsR=()=>{if(W.sfr)return;const f=SF();const a=G.program('mud water',SFV,f,Object.assign({RICH:1},defs));G.finish(a);W.sfrp=G.program('mud water probe',SFV,f,Object.assign({RICH:1,PROBE:1},defs));G.finish(W.sfrp);W.sfr=a;};
const sheet=()=>{if(W.sheet)return W.sheet;const vao=gl.createVertexArray(),n=24,v=[],id=[];for(let j=0;j<=n;j++)for(let i=0;i<=n;i++)v.push(i/n,0,j/n);for(let j=0;j<n;j++)for(let i=0;i<n;i++){const a=j*(n+1)+i;id.push(a,a+n+1,a+1,a+1,a+n+1,a+n+2);}
  gl.bindVertexArray(vao);const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(id),gl.STATIC_DRAW);gl.bindVertexArray(null);return W.sheet={vao,n:id.length};};
const md=(x,m)=>((x%m)+m)%m;
const uniforms=(P,p,t)=>{const x=RO[0],z=RO[2],w=K.nrm([p.wind[0],0,p.wind[1]]),dm=Math.sqrt(RIP.length);G.uni(P,'uY',p.lev);G.uni(P,'uBox',[p.box[0]-x,p.box[1]-x,p.box[2]-z,p.box[3]-z]);G.uni(P,'uA',[p.depth*p.on,p.vary*p.on,p.ripple,p.calm]);G.uni(P,'uB',[p.rims,p.clear,p.mirror,p.swell]);
  G.uni(P,'uTint',p.tint);G.uni(P,'uScat',[...p.scat,p.caus]);G.uni(P,'uSalt',p.salt);G.uni(P,'uOrgW',[x,z]);G.uni(P,'uC0',[md(x,CRL),md(z,CRL)]);G.uni(P,'uG0',[md(x,.62),md(z,.62)]);G.uni(P,'uR1',[md(x,RIP[1].L),md(z,RIP[1].L)]);
  /* (the second look into the fine ripples is turned and scaled: its corner may only move in whole steps of both, so the fine ones count from the origin itself) */
  G.uni(P,'uR0',[0,0]);G.uni(P,'uWind',[w[0],w[2],t%4096,0]);G.uni(P,'uRG',[RIP[0].L,RIP[1].L,1]);G.uni(P,'uShut',K.shutter??.5);G.uni(P,'uMirOn',W.mir?1:0);G.tex(P,{uCA:W.crA,uCB:W.crB,uGr:W.grain,uRip0:W.rip[0].T,uRip1:W.rip[1].T,uWake:W.wkT,uMir:W.mT,uMirV:W.mV,uSkyTex:K.skyTex});
  if(W.rich){const M=K.MUD,g=p.glow>0?p.glow*shine()*.8:0;G.uni(P,'uMu',[p.mud,W.ruOn?1:0,W.glOn?1:0,(K.s||0)%4096]);G.uni(P,'uMb',[.036*p.bars,.0085*p.bars*p.on,p.grit,p.foam]);G.uni(P,'uOver',[W.ruW/W.ruT.w,W.ruH/W.ruT.h]);G.uni(P,'uMarg',W.ruM);G.uni(P,'uBar',p.shift);G.uni(P,'uR2',[md((x*.6632-z*.2650)/RIP[1].L,1),md((x*.2650+z*.6632)/RIP[1].L,1)]);G.uni(P,'uMWet',M.wet);G.uni(P,'uMDry',M.dry);G.uni(P,'uGlowC',p.glowCol.map(v=>v*g));
    G.uni(P,'uC1',[md(x,MDL),md(z,MDL),md(x,MFL),md(z,MFL)]);G.uni(P,'uFo',[md(x,.21*256),md(z,.21*256),md(x,.12*256),md(z,.12*256)]);G.tex(P,{uMT:W.muT,uMF:W.muF,uRut:W.ruT});}};
const draw=(P,U,texs,p,t)=>{G.use(P);G.set(P,U);G.tex(P,texs);uniforms(P,p,t);const m=sheet();gl.bindVertexArray(m.vao);gl.disable(gl.CULL_FACE);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-1,-6);gl.drawElements(gl.TRIANGLES,m.n,gl.UNSIGNED_SHORT,0);gl.disable(gl.POLYGON_OFFSET_FILL);gl.bindVertexArray(null);};
const copyM=o=>{const q={};for(const k in o){const v=o[k];q[k]=v&&v.length===16?v.slice():v&&v.M0?{...v,M0:v.M0.slice()}:v;}return q;};
const HOOK={isSalt:true,
  prepare(R,S){P0=K.shot?par():null;if(!P0)return;make();programs();W.rich=P0.mud>0||P0.ruts>0||P0.glow>0||laidList().length>0;if(W.rich){makeMud();programsR();rutRoom();}W.t=S.time;W.was=[GAME.car,...(K.list||[])].map(t=>t&&t.drawPrev?copyM(t.drawPrev):null);const vp=gl.getParameter(gl.VIEWPORT);rips(S.time,P0.wind);if(W.build)W.build(S,P0);gl.viewport(vp[0],vp[1],vp[2],vp[3]);gl.enable(gl.DEPTH_TEST);},
  probe(R,U,texs){if(!P0)return;W.ruOn=W.glOn=false;draw(W.rich?W.sfrp:W.sfp,U,texs,P0,W.t);gl.enable(gl.CULL_FACE);},
  opaque(R,U,texs){if(!P0)return;mirror(this,U,texs,P0);wakes(U,P0,K.s);if(W.rich)ruts(U,P0,K.s);G.bind(R.mainFB);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.depthMask(true);gl.disable(gl.BLEND);draw(W.rich?W.sfr:W.sf,U,texs,P0,W.t);},
  particles(R,U,texs){if(P0&&W.spray)W.spray(U,texs,R.mbFB,false);}};
/* after the trucks (what they hide is never worked out), before the game's own ground (which the sheet hides) */
R.extra=R.extra.filter(h=>!h.isSalt);R.extra.splice(R.extra.indexOf(LAND),0,HOOK);
const b0=K.begin.__b0||K.begin;K.begin=(S,T0)=>{K.hitsOnWater.length=0;K.tracks=[];freeCars();W.ext=[];W.extM=[];W.pe=null;return b0(S,T0);};K.begin.__b0=b0;
/* what the spray (spray.js) needs to know of all this */
K.SALT={W,GL,FSV,TA,WHEELS,WT,WD,now:()=>P0,dyn,was,odo,falls,par,inBox,island,xf};
return 'the plain is under water';
})()
