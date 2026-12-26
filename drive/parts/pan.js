/* THE STEEL PAN. A real tenor pan of chromed steel, two mallets that play it, its twin the size of a valley that trucks
   drive on, and an orchestra of far ones. Loaded after models.js; everything hangs on K.PAN.  Metres, seconds.

   K.PAN.notes            the 29 notes, C4..E6 (midi 60..88), lowest first: {midi,ring,spoke,x,z,a,b,turn,warm}. x,z,a,b as parts of the pan's radius,
                          x to the player's right, z towards the player. Twelve outside in fifths, their octaves inside them, five in the middle
   K.PAN.index(midi)      which of them plays it: lower notes fold up an octave, higher ones down
   K.PAN.play(T,list,o)   how brightly each note glows at film time T, from [[time,strength,midi],...]: swells 30 ms before, bright on the hit,
                          gone after about 1.2 s. o: gain 1, last 1.2. The answer is a list of 29 with .rip on it (how much each one trembles)
   K.PAN.small(o)         the real one, 57 cm across: pushes its shapes and lamps. o: at [x,y,z] the middle of the rim, yaw, tilt (towards the player),
                          glow (from play), gain 1 how bright the light is for this scene, stand true, lamps 2, lamp 1, sticks (from K.PAN.sticks), wet 0..1 drops
   K.PAN.noteAt(i,o)      where a note's middle is in the world on that pan: {p,n}.  K.PAN.frame(o) the pan's own frame as a matrix
   K.PAN.sticks(T,list,o) two mallets playing the list on the pan small(o) draws: pushes them, and answers with where they are. Call it before small
                          and give small the answer (sticks:...), so that the chrome mirrors them
   K.PAN.ground(on=true)  puts the valley's ground under the wheels: call it in the shot's trucks(), before they are put down. false takes it away
   K.PAN.valley(o)        the one the size of a valley, middle at x 0, z -3400, radius 170: pushes it. o: glow, gain, lamps 2, lamp 1, sunShade true,
                          soft 0 (blurs what the steel mirrors, .02 a little, .1 much: for a camera that rises through 150..420 m, where a hollow mirror turns its picture over)
   K.PAN.valleyAt(i)      a note's middle on it {x,y,z,a,b,turn} (a,b half its size in metres; turn: the way outwards, as a yaw).  K.PAN.valleyY(x,z) its height
   K.PAN.move(x,z)        puts the valley's middle, and the far pans with it, somewhere else (once, before the shots)
   K.PAN.field(o)         49 more pans standing in the water out to 2.5 km: seconds, cellos, basses. o: list (the tune: it runs outward over the plain at speed 1500 m/s,
                          each pan taking the notes that are its own) or glow(k,i,T), T, gain, only [numbers]. K.PAN.far is where they stand {x,z,kind}
   Good to know: shots of the small pan want near:.012 in the shot. gain that looks right: 1.5..2 at dusk (field 3), .4 in the blue hour, .12 at night.
   The valley's ground stays until K.PAN.ground(false). Trucks hop over the notes of themselves from about 14 m/s; above 20 fly them (air) or they slam */
(()=>{
const K=window.K,PI=Math.PI,TAU=PI*2,{cl,ss,s5,mix,add,sub,dot,cross,nrm,len}=K,G=R.G,PAN=K.PAN={},SH=window.__pan||(window.__pan={});

/* ---------- the notes ---------- */
const N=PAN.notes=[],RINGS=[[12,.765],[12,.455],[5,.187]];
for(let m=60;m<89;m++){const k=m<72?0:m<84?1:2,pc=m%12,spoke=k<2?pc*7%12:[0,3,1,4,2][pc],n=RINGS[k][0],rc=RINGS[k][1],A=spoke/n*TAU,t=pc/11;
  N.push({midi:m,i:m-60,ring:k,spoke,x:-Math.sin(A)*rc,z:Math.cos(A)*rc,a:[.168-.018*t,.096-.012*t,.073-.012*t][k],b:[.158-.018*t,.092-.012*t,.067-.010*t][k],turn:A,warm:[5,1,9].includes(pc)?1:0,slot:[0,12,24][k]+spoke});}
PAN.index=m=>{m=Math.round(m);while(m<60)m+=12;while(m>88)m-=12;return m-60;};
/* the two shapes. All in parts of the radius: depth of the bowl, height of the dents, of the hollow round them */
const SMALL={R:.285,D:.19/.285,dome:[.0045,.0020,.0012].map(v=>v/.285),moat:[.0007,.0004,.0003].map(v=>v/.285)},
  BIG={R:170,D:26/170,dome:[2.8,1.8,1.2].map(v=>v/170),moat:[.40,.28,.2].map(v=>v/170),x:0,y:.6,z:-3400};
PAN.SMALL=SMALL;PAN.BIG=BIG;
/* how far out in its own note a place is: 0 in the middle, 1 on the groove (the same sums as in the shader below) */
const find=(x,z)=>{const r=Math.hypot(x,z),k=r>.578?0:r>.309?1:2,n=RINGS[k][0],st=TAU/n;let i=Math.floor(Math.atan2(-x,z)/st+.5);i=((i%n)+n)%n;return SLOT[(k===0?0:k===1?12:24)+i];},SLOT=[];for(const n of N)SLOT[n.slot]=n;
for(const n of N){n.sx=-Math.sin(n.turn);n.sz=Math.cos(n.turn);}
const CURV=[.75,.3,0],inNote=(x,z,n)=>{const c=x*n.sx+z*n.sz,r=Math.hypot(x,z),q=CURV[n.ring],rc=RINGS[n.ring][1],v=(c+(r-c)*q)-rc,u=(-x*n.sz+z*n.sx)/(1+.15*q*v/n.b),X=Math.abs(u/n.a),Y=Math.abs(v/n.b);return Math.pow(Math.pow(X,2.5)+Math.pow(Y,2.5)+1e-9,.4);};
const height=(x,z,S)=>{const n=find(x,z),d=inNote(x,z,n);let h=S.D*(x*x+z*z);if(d<1){const q=1-d*d;h+=S.dome[n.ring]*q*q;}const w=(d-.8)/.33;if(w>0&&w<1)h-=S.moat[n.ring]*16*w*w*(1-w)*(1-w);return h;};
PAN.height=height;

/* ---------- which notes sound ---------- */
PAN.play=(T,list,o={})=>{const g=Array(29).fill(0),r=Array(29).fill(0),L=(o.last||1.2)/1.2,k=o.gain??1;for(const [t,s,m] of list||[]){const d=T-t;if(d<-.034||d>1.7*L)continue;const i=PAN.index(m),a=ss(-.034,0,d),e=d<0?0:d/L,f=(.38+.72*Math.min(s,1))*a,q=f*(.72*Math.exp(-e*2.9)+.28*Math.exp(-e*16))*(1-ss(.9,1.65,e)),w=f*Math.exp(-e*3.4)*(1-ss(.8,1.6,e));g[i]+=q*q;r[i]+=w*w;}
  for(let i=0;i<29;i++){g[i]=Math.sqrt(g[i])*k;r[i]=Math.sqrt(r[i]);}g.rip=r;return g;};
const noteU=(glow,S,warm)=>{const a=new Float32Array(116),r=new Float32Array(29);for(const n of N){const o=n.slot*4;a[o]=n.a;a[o+1]=n.b;a[o+2]=glow?glow[n.i]||0:0;a[o+3]=warm?+warm(n):n.warm;r[n.slot]=glow&&glow.rip?glow.rip[n.i]||0:0;}
  const hot=N.filter(n=>glow&&glow[n.i]>.002).sort((x,y)=>glow[y.i]-glow[x.i]).slice(0,4),hu=new Float32Array(16);hot.forEach((n,i)=>{hu.set([n.sx,n.sz,n.slot,n.ring],i*4);const c=hot.length===4?glow[hot[3].i]:0;});
  return {uHot:hu,uNHot:hot.length,uNote:a,uRip:r,uRingN:RINGS.flatMap(([n,rc],k)=>[n,rc,CURV[k],S.dome[k]]),uMoat:S.moat,uPanS:[S.D,S.R,.578,.309]};};
const TURQ=[.0098,.767,.658],CORAL=[1,.16,.085];

/* ---------- shader pieces ---------- */
/* the pan's shape, in parts of its radius, the same as height() above; what a note's light looks like; what a mirror inside the bowl sees */
const GL_NOTES=`
uniform vec4 uNote[29];uniform vec4 uRingN[3];uniform vec4 uPanS;uniform vec3 uMoat;uniform vec3 uGlowA;uniform vec3 uGlowB;
struct PN{int id;int k;vec2 rad;vec4 n;vec4 q;float m;};
PN panFind(vec2 p){PN o;float r=length(p);o.k=r>uPanS.z?0:r>uPanS.w?1:2;o.q=uRingN[o.k];float n=o.q.x,st=6.2831853/n,i=floor(atan(-p.x,p.y)/st+.5);i=mod(i+n,n);float A=i*st;o.rad=vec2(-sin(A),cos(A));
  o.id=int(i+.5)+(o.k==0?0:o.k==1?int(uRingN[0].x+.5):int(uRingN[0].x+uRingN[1].x+.5));o.n=uNote[o.id];o.m=o.k==0?uMoat.x:o.k==1?uMoat.y:uMoat.z;return o;}
vec2 panUV(vec2 p,PN o){float c=dot(p,o.rad),v=mix(c,length(p),o.q.z)-o.q.y,u=dot(p,vec2(-o.rad.y,o.rad.x))/(1.+.15*o.q.z*v/o.n.y);return vec2(u/o.n.x,v/o.n.y);}
float panD(vec2 p,PN o){vec2 X=abs(panUV(p,o));return pow(pow(X.x,2.5)+pow(X.y,2.5)+1e-9,.4);}
float panHd(vec2 p,float d,PN o){float h=uPanS.x*dot(p,p),q=max(1.-d*d,0.),w=clamp((d-.8)/.33,0.,1.);w=w*(1.-w);return h+o.q.w*q*q-o.m*16.*w*w;}
float panH(vec2 p){PN o=panFind(p);return panHd(p,panD(p,o),o);}
/* light coming up through the steel: brightest in the groove, e=0 (e: parts of the radius away from it), and a breath of it swelling over the dent */
uniform vec4 uHot[4];uniform int uNHot;
vec3 panCol(vec4 n){return mix(uGlowA,uGlowB,n.w)*n.z;}
vec3 panLight(float d,float e,vec4 n,float w,float fw,float pin){if(n.z<=.0005)return vec3(0.);float W=max(w,fw),core=exp(-e*e/(W*W))*pow(w/W,.62),edge=exp(-abs(e)/(w*4.))*smoothstep(1.17,1.,d),q=max(1.-d*d,0.);return panCol(n)*(core*6.*pin+edge*.75+(d<1.?.16+.34*exp(-(1.-d)*3.4)+.10*q*q:0.));}
/* and what of it lies on the metal round a sounding note */
vec3 panHalo(vec2 p){vec3 c=vec3(0.);for(int i=0;i<uNHot;i++){PN o;o.rad=uHot[i].xy;o.id=int(uHot[i].z+.5);o.k=int(uHot[i].w+.5);o.q=uRingN[o.k];o.n=uNote[o.id];float d=panD(p,o);if(d>1.&&d<2.6){d=mix(d,length(panUV(p,o)),smoothstep(1.02,1.7,d));c+=panCol(o.n)*(.42*exp(-(d-1.)*7.5)+.08*exp(-(d-1.)*2.6))*smoothstep(2.3,1.4,d);}}return c;}
`;
/* the sky: the film's own picture of it, or the game's sky as its mirrors draw it */
const GL_HC=`uniform sampler2D uCumulus;
vec3 hcSky(vec3 d){float h=clamp(d.y,0.,1.),sd=clamp(dot(d,uSunDir),0.,1.),lunar=smoothstep(.6,.92,uNight),day=1.-lunar,amber=(1.-smoothstep(.16,.49,uSunDir.y))*day,cover=1.-smoothstep(.54,.98,uCloud),graze=exp(-4.1*h),dusk=(1.-smoothstep(.18,.48,uSunDir.y))*day;
  vec3 c=mix(uSkyZen,uSkyHor,graze),sun=mix(uSunCol,uSunCol*.022,lunar)*cover;c+=sun*(pow(sd,19.)*.082+pow(sd,4.)*.020+pow(sd,160.)*.095)+sun*vec3(1.,.56,.24)*amber*pow(sd,3.)*graze*.26+vec3(.28,.074,.038)*amber*exp(-59.*(h-.13)*(h-.13))*cover;
  if(d.y>.025){vec3 v=normalize(vec3(d.x,1.06*d.y,d.z));v.xz+=(vec2(sin(uTime*.0098),sin(uTime*.005+.2)-.2)*.39+uCam.xz/5700.)*(.93*h+.084);v=normalize(v);vec3 vol=textureLod(uCumulus,vec2(atan(v.z,v.x+.0000001)*.1591549431,asin(clamp(v.y,0.,1.))*.63661977),1.).rgb;
    float a=smoothstep(.046,.153,h)*smoothstep(.025,.34,uCloud)*mix(1.,.65,lunar),op=clamp(vol.r,0.,1.)*a,lit=min(mix(vol.g,vol.b,dusk),vol.r)*a;vec3 sh=mix(mix(vec3(.27,.345,.48),vec3(.165,.153,.239),dusk),vec3(.017,.025,.047),lunar),si=mix(mix(vec3(1.41,1.38,1.33),vec3(1.42,.54,.185),dusk),vec3(.064,.083,.141),lunar);
    c=c*(1.-op)+sh*op+si*lit*(1.+.36*sd)+uSunCol*(lit+.38*op)*pow(sd,48.)*mix(.22,.018,lunar);c+=uSunCol*(pow(sd,460.)*.23+pow(sd,2460.)*1.6)*(1.-.70*op)*day;}return c;}
`;
const GL_SKY=`vec3 panSky(vec3 d,float ro){float y=d.y;d.y=abs(y);d=normalize(d+vec3(0.,.004+.12*ro*ro,0.));if(d.y>.99999)d.x+=.004;   /* straight up there is no way round */
  vec3 c=uSkyOn>.5?skyDome(d,ro*7.):hcSky(d);
  /* below the horizon: the flooded salt, itself a mirror */
  if(y<0.)c=c*mix(.82,.34,smoothstep(0.,.55,-y));return c;}
`;
/* what is seen from p (in the bowl, parts of the radius, y from its floor) along r: the far wall, with its own notes and the sky in it, or the sky.  B turns the pan's frame into the world's */
const GL_SEE=(extra='',miss='panSky(B*r,ro)')=>`
#define PANMISS ${miss}
vec3 panSee(vec3 p,vec3 r,float ro,mat3 B){float a=uPanS.x*dot(r.xz,r.xz),b=2.*uPanS.x*dot(p.xz,r.xz)-r.y,c=min(uPanS.x*dot(p.xz,p.xz)-p.y,0.)-3e-4,t=(-b+sqrt(max(b*b-4.*a*c,0.)))/(2.*a+1e-7);vec3 h=p+r*min(t,50.);float far=length(h.xz),wd=.008+ro*ro*1.1,in_=smoothstep(1.+wd,1.-wd,far)*step(h.y,uPanS.x*1.5);vec3 col=vec3(0.);
  if(in_<1.)col=PANMISS;
  if(in_>0.){PN o=panFind(h.xz);const float E=.006;float d=panD(h.xz,o),dx=panD(h.xz+vec2(E,0.),o)-d,dz=panD(h.xz+vec2(0.,E),o)-d;vec2 g=vec2(dx,dz)/E;float q=max(1.-d*d,0.),w=clamp((d-.8)/.33,0.,1.),k=-4.*d*q*o.q.w-o.m*32.*w*(1.-w)*(1.-2.*w)/.33;
    vec3 n=normalize(vec3(-2.*uPanS.x*h.x-k*g.x,1.,-2.*uPanS.x*h.z-k*g.y)),r2=reflect(r,n);r2.y=max(r2.y,.04);float e=(d-1.)/max(length(g),.5);
    col=mix(col,panSky(B*normalize(r2),min(ro*1.3+.04,.6))*vec3(.60,.615,.63)*(1.-.35*exp(-abs(e)*140.))+panLight(d,e,o.n,uGlowW,.004+.02*ro,1.)+panHalo(h.xz),in_);}
${extra}  return col;}
/* is the sun hidden behind the rim? */
float panSun(vec3 p,vec3 s){float a=dot(s.xz,s.xz),b=dot(p.xz,s.xz),c=dot(p.xz,p.xz)-1.,t=(-b+sqrt(max(b*b-a*c,0.)))/max(a,1e-5),y=p.y+t*s.y-uPanS.x;return smoothstep(-.012,.012,y/(1.+t));}
`;
/* soft round dents of a hammer: the slope of the metal, one blow a cell, each melting into the next */
const GL_BEAT=`
uniform mat4 uM;uniform float uRip[29];uniform float uGlowW;
vec2 dents(vec2 p){vec2 n=floor(p),f=p-n,g=vec2(0.);float w=0.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 o=vec2(i,j),h=h22(n+o),q=o+.15+.7*h-f;float k=exp(-3.4*dot(q,q));g-=q*k*(.35+1.3*fract(h.x*7.3+h.y*3.1));w+=k;}return g/w;}
/* fine scratches lying one way: slope across them (xy), and how much of the place is scratch (z). w: how far apart, metres */
vec3 scratch(vec2 p,float an,float w,float fw){float c=cos(an),s=sin(an);vec2 q=vec2(c*p.x+s*p.y,c*p.y-s*p.x);q.x+=sin(q.y*(.05/w)/7.+an*7.)*w*2.;float x=q.x/w,i=floor(x),h=h11(i*1.37+an*91.),y=q.y/(w*(22.+60.*h))+h*17.,hh=h12(vec2(i+an*13.,floor(y)));if(hh>.20)return vec3(0.);
  float fy=fract(y),len=smoothstep(0.,.25,fy)*smoothstep(1.,.55,fy),wd=.05+.11*h,ww=max(wd,fw/w),g=(x-i-.5-(hh*5.-.5)*.6)/ww,k=exp(-g*g)*len*wd/ww;return vec3(vec2(c,s)*(-g*k),k);}
`;
const SURF_COMMON=`float gSunK=1.;float gSleek=.1;float gOwnL=0.;float gFar=0.;   /* gFar 1: the game's own shadows fall on it (their grain is centimetres: nothing for a lens this close) */   /* lamps with a reach of 95.25 or .8125 m are the pans' own: the metal they sit under has them in its mirrors already */
vec3 panLamps(Surf s){vec3 c=vec3(0.);for(int i=0;i<uNDyn;i++){vec4 A=uDyn[i*3],B=uDyn[i*3+1],C=uDyn[i*3+2];float own=(A.w==95.25||A.w==.8125)?gOwnL:1.;if(own>0.)c+=own*evalRec(s,A,B,C,vec4(C.w+.12,.03,0,0));}return c;}
/* the haze lies low: looked at from high up there is little of it in the way (the shop's sums take it as thick all along) */
float gHaze=1.;float panHaze(float y1){float y0=max(uCam.y,0.),f=max(uFogFall,1e-4);y1=max(y1,0.);float a=exp(-y1*f),d=y0-y1;return abs(d)<1.?1.:min((exp(-y0*f)-a)/(-f*d)/a,1.);}
vec3 panDirect(inout Surf s,vec2 px,float vd){gHaze=panHaze(s.P.y);vec3 c=vec3(0.);if(gSunK>0.&&dot(uSunCol,uSunCol)>1e-6){float sh=(gFar>.5?sunShadow(s.P,s.N,vd,px):1.)*gSunK;if(sh>0.){Surf q=s;if(gFar>.5)q.rough=max(q.rough,.24);c+=brdfL(q,uSunDir,uSunCol*sh,${SL3.GLSL.SHADE.includes('uniform float uSunSoft')?'uSunSoft':'.003'});}}c+=(panLamps(s)+headlights(s))*.22;   /* (.22: on polished steel a beam's streak may not outshine the lamp) */
  /* these are so close to the lens that the game's soft shadows in corners, 12 cm wide, would come out as patches: polished enough, a thing is let off them */
  s.rough=min(s.rough,gSleek);return c;}
#define directAll(a,b,c) panDirect(a,b,c)
#define uFogDen (uFogDen*gHaze)
`;

/* ---------- the chromed bowl, near enough to breathe on ---------- */
const STK=`
  /* the mallets and their mirror images */
  for(int i=0;i<uNStk;i++){vec3 A=uStk[i*2].xyz,Bb=uStk[i*2+1].xyz-A,w0=p-A;float L2=dot(Bb,Bb),bb=dot(r,Bb),dd=dot(r,w0),ee=dot(Bb,w0),de=L2-bb*bb,sc=clamp((ee-bb*dd)/max(de,1e-6),0.,1.);float tc=max(dot(A+Bb*sc-p,r),0.);vec3 cq=p+r*tc-(A+Bb*sc);float m=sc*sqrt(L2),tip=1.-smoothstep(.088,.094,m),R0=mix(uStk[i*2+1].w,uStk[i*2].w,tip),dq=length(cq),cv=1.-smoothstep(R0-.002-.02*ro*tc,R0+.002+.03*ro*tc,dq);
    if(cv>0.&&tc>.0){vec3 nn=normalize(cq+1e-6);float lit=.45+.55*nn.y;vec3 al=mix(vec3(.34,.20,.095)*(.85+.3*sin(m*260.)*.3),vec3(.022,.020,.021),tip);vec3 cc=al*(mix(uAmbDn,uAmbUp,lit)*1.3+panSky(B*normalize(nn+vec3(0.,.3,0.)),.8)*.55)+panSky(B*reflect(r,nn),.5)*.035;col=mix(col,cc,cv);}}
`;
const M_DISH=()=>K.mat('pan dish',{decl:GL_HC+GL_NOTES+GL_BEAT+`uniform vec4 uStk[4];uniform int uNStk;uniform float uDrops;
`+GL_SKY+GL_SEE(STK)+SURF_COMMON+`
/* finger marks: here and there a print, ridges and all */
float prints(vec2 p,float fw){vec2 q=p/.034,n=floor(q);vec2 h=h22(n+3.7);if(h.x>.30)return 0.;vec2 o=(fract(q)-.35-.3*h22(n))*.034;float a=h.y*6.28;o=mat2(cos(a),sin(a),-sin(a),cos(a))*o;o.y*=.72;float l=length(o),m=smoothstep(.0074,.0040,l);if(m<=0.)return 0.;
  float d=length(o-vec2(0.,.0022))+.0004*sin(o.x*900.+h.x*9.)+.0011*vn(o*420.+h*30.),rd=.5+.5*sin(d/.00046*6.2832);rd=mix(.5,smoothstep(.25,.75,rd),smoothstep(.00030,.00010,fw));return m*(.35+.65*rd)*(.55+.6*vn(o*700.+9.));}
`,surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){
  mirror=0.;vec2 m=vL.xz,p=m/uPanS.y;float fw=max(length(dFdx(m)),length(dFdy(m))),dist=length(uCam-vP);mat3 B=mat3(uM);
  PN o=panFind(p);const float E=.0012;float d=panD(p,o);vec2 gd=vec2(panD(p+vec2(E,0.),o),panD(p+vec2(0.,E),o))-d;gd/=E;float lg=max(length(gd),.5),e=(d-1.)/lg,em_=e*uPanS.y;   /* em_: metres from the groove */
  float q=max(1.-d*d,0.),w=clamp((d-.8)/.33,0.,1.),dh=-4.*d*q*o.q.w-o.m*32.*w*(1.-w)*(1.-2.*w)/.33;vec2 g=2.*uPanS.x*p+dh*gd;
  float inside=smoothstep(.0012,-.0012,em_),near=exp(-abs(em_)/.010);
  /* it trembles: standing waves across the dent, dying away */
  float rip=uRip[o.id];if(rip>.002&&d<1.){float ph=d*11.;g+=gd*rip*uPanS.y*.35*q*(sin(ph-uTime*31.)*.6+sin(ph*1.7+uTime*23.))*.42;}
  /* the hammer's work: strong between the notes, almost planished away on them */
  float v2=0.;{float k=mix(1.,.10,inside)*(1.-.7*near),f1=smoothstep(.8,.25,fw/.0125);g+=dents(m/.0125)*.052*k*f1;v2+=.0009*k*k*(1.-f1);float f2=smoothstep(.8,.25,fw/.031);g+=dents(m/.031+7.3)*.055*mix(1.,.20,inside)*(1.-.5*near)*f2;g+=(vnd(m*21.+4.).yz)*.021;}
  {float f=smoothstep(.0007,.00018,fw);if(f>0.)g+=vnd(m*620.).yz*.0042*f;}   /* the skin of the plating */
  /* the groove: a row of small blows from a round punch */
  float pin=1.;{float along=atan(panUV(p,o).y*o.n.y,panUV(p,o).x*o.n.x)*sqrt(o.n.x*o.n.y)*uPanS.y,k=along/.00165,pk=smoothstep(.00055,.00018,fw),pu=mix(1.,.62+.38*cos(6.2832*k),pk),W=max(.00062,fw*.8),x=em_/W,pr=exp(-x*x)*.00062/W;g+=gd/lg*(-x*pr)*.62*pu;vec2 tg=vec2(-gd.y,gd.x)/lg;g+=tg*pr*.30*sin(6.2832*k)*pk;s.ao*=1.-.55*pr*pu;v2+=.02*pr*(1.-pk);{vec2 pc=vec2((fract(k+.5)-.5)*1.65,em_*1000./.8);pin=mix(1.,2.6*exp(-dot(pc,pc)*3.2)+.18,pk);}}
  /* scratches: playing, polishing, carrying */
  float sc=0.;{for(int i=0;i<3;i++){float an=.5+float(i)*1.17+(i==2?0.:.0);vec3 c=scratch(m+float(i)*.013,an,i==0?.0016:.0027,fw);g+=c.xy*.030*(1.-.3*float(i));sc+=c.z;}}
  vec3 n=normalize(vec3(-g.x,1.,-g.y));
  /* veils over the mirror: breath, dust, fingers */
  float cl_=vn(m*17.+3.)*.6+vn(m*46.)*.4,veil=.035+.16*smoothstep(.52,.86,cl_)+sc*.16,pf=0.;if(fw<.0016)pf=prints(m+vec2(.011,.02),fw)*smoothstep(.0016,.0007,fw);veil=clamp(veil+pf*.30,0.,.6);
  /* drops of water, if asked for */
  float drop=0.;if(uDrops>0.){for(int k=0;k<2&&drop<.5;k++){float cs=k==0?.0125:.0058;vec2 c=m/cs+float(k)*5.3,i=floor(c),h=h22(i+91.);if(h.x<uDrops*(k==0?.34:.42)){vec2 dv=(c-i-.5-(h22(i+7.)-.5)*.42);float rr=(.16+.20*h.y),l=length(dv)/rr;if(l<1.){float hh=sqrt(1.-l*l*.82);n=normalize(n+vec3(dv.x,0.,dv.y)/rr*(.62/hh));drop=1.;veil=0.;s.ao*=1.-.35*smoothstep(.72,1.,l);}else if(l<1.25)s.ao*=mix(.75,1.,(l-1.)/.25);}}}
  /* the blue and straw that heat leaves round a tuned note, faint under the chrome */
  vec3 F=vec3(.70,.712,.722);{float x=clamp((d-1.)*5.,0.,1.),h=smoothstep(0.,.25,x)*smoothstep(1.,.45,x)*(.5+.8*vn(m*31.+1.));vec3 t=mix(vec3(1.,.86,.64),mix(vec3(.88,.70,.86),vec3(.66,.80,1.),smoothstep(.35,.75,x)),smoothstep(.1,.4,x));F*=mix(vec3(1.),t,.34*h);}
  s.N=normalize(B*n);float NoV=max(dot(s.N,s.V),1e-3);vec3 dx=dFdx(s.N),dy=dFdy(s.N);float ro=sqrt(sqrt(clamp(.0016+v2*4.+min(.35*(dot(dx,dx)+dot(dy,dy)),.10),0.,1.)));
  vec3 pl=vec3(p.x,panHd(p,d,o),p.y),rl=reflect(-s.V,s.N)*B;rl=normalize(rl);vec3 seen=panSee(pl,rl,ro,B),F1=F+(1.-F)*pow(1.-NoV,5.);
  vec3 haze=panSky(B*normalize(rl*.7+vec3(0.,.55,0.)),.75);em=mix(seen*F1,haze*vec3(.42,.43,.45),veil*.55)*s.ao;
  if(drop>0.)em=em*.9+panSky(reflect(-s.V,s.N),.03)*(.03+.97*pow(1.-NoV,5.));
  em+=(panLight(d,e,o.n,uGlowW,fw/uPanS.y*.8,pin)*(1.+.30*sin(d*19.-uTime*9.)*rip)+panHalo(p))*(.86+.28*vn(m*260.));
  s.diff=vec3(.012+.05*veil);s.F0=F;s.rough=mix(max(ro,.13),.34,clamp(veil*1.2,0.,1.));gSunK=panSun(pl,uSunDir*B);
}
`});

/* ---------- rim, skirt, underside, stand: turned and drawn steel ---------- */
const M_METAL=()=>K.mat('pan metal',{decl:GL_HC+GL_BEAT+`uniform vec4 uHole;
`+GL_SKY+SURF_COMMON+`
`,surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){mirror=0.;float part=vC.a;mat3 B=mat3(uM);vec3 q=vL;
  if(part<.3){vec3 h=q-vec3(sign(q.x)*uHole.x,uHole.y,0.);if(length(h.yz)<uHole.z&&abs(h.x)<.03)discard;}
  float a=atan(q.z,q.x),fw=max(length(dFdx(q)),length(dFdy(q)));vec2 m=vec2(a*.285,q.y);vec3 n=normalize(vN);float v=0.;
  if(part<.3){vec3 T=normalize(vec3(-q.z,0.,q.x));vec2 g=vnd(m*vec2(14.,19.)).yz*.012+vnd(m*vec2(47.,40.)+5.).yz*.004;vec3 c=scratch(m,1.45,.0024,fw);g+=c.xy*.14;v+=c.z*.1;n=normalize(n-B*(T*g.x+vec3(0.,1.,0.)*g.y));}
  else{vec3 g=vec3(vn(q.xy*60.),vn(q.yz*60.),vn(q.zx*60.))-.5;n=normalize(n+g*.03);}
  v+=.05+.18*smoothstep(.5,.85,vn(m*23.+2.)*.6+vn(m*71.)*.4);s.N=n;float NoV=max(dot(n,s.V),1e-3);vec3 dx=dFdx(n),dy=dFdy(n);float ro=sqrt(sqrt(clamp(.002+min(.35*(dot(dx,dx)+dot(dy,dy)),.12),0.,1.)));
  vec3 F=part>.8?vec3(.52,.53,.55):vec3(.68,.695,.705),R0=reflect(-s.V,n),F1=F+(1.-F)*pow(1.-NoV,5.);float ao=vC.r;
  vec3 e=panSky(R0,ro);em=mix(e*F1,panSky(normalize(R0+n),.8)*.4,v*.5)*ao;s.diff=vec3(.012+.04*v)*ao;s.F0=F;s.rough=max(ro,.16);s.ao=ao;}
`,two:true});
const M_CORD=()=>K.mat('pan cord',{decl:`
`,surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){float a=vUV.x*6.2832,x=vUV.y*46.+vUV.x*2.;float k=abs(fract(x)-.5);s.N=normalize(s.N+vec3(0.,(fract(x)-.5)*.9,0.));s.diff=mix(vec3(.30,.055,.035),vec3(.42,.10,.06),k)*(.55+.9*k)*vC.r;s.rough=.85;s.F0=vec3(.03);if(vC.a>.5){s.diff=vec3(.018);s.rough=.7;}}`});
const M_STICK=()=>K.mat('pan mallet',{decl:GL_HC+GL_BEAT+GL_SKY+SURF_COMMON+`uniform float uLit;uniform vec3 uUp;
`,surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){mirror=0.;gOwnL=.4;float y=vL.y,a=atan(vL.z,vL.x),fw=length(fwidth(vL))*.7;vec3 n=s.N,ax=normalize(uM[1].xyz);bool tip=vC.a<.5;
  if(tip){float r=vn(vec2(a*7.,y*2600.))*.5+vn(vec2(a*30.,y*900.))*.5;s.diff=mix(vec3(.078,.066,.062),vec3(.125,.106,.098),smoothstep(.35,.8,r));float dust=smoothstep(.45,.9,vn(vec2(a*2.+3.,y*240.)));s.diff+=vec3(.045,.042,.038)*dust;s.rough=.62+.2*dust;s.F0=vec3(.04);n=normalize(n+ax*(vn(vec2(a*9.,y*1500.))-.5)*.10);}
  else{float u=a*.0052,wv=.0011*sin(y*31.)+.0006*sin(y*83.+1.),ring=.5+.5*sin((vL.x+wv)*1900.+vL.z*620.+3.4*vn(vec2(y*22.,3.))),ff=smoothstep(.00045,.00012,fw),pore=smoothstep(.60,.82,vn(vec2(u*3300.,y*46.)))*smoothstep(.15,.6,vn(vec2(u*900.+9.,y*13.)))*mix(.35,1.,ff),fl=mix(.5,vn(vec2(u*1900.,y*75.+5.)),mix(.4,1.,ff));
    bool cap=y>.1995;if(cap){vec2 q=vL.xz+vec2(.0011,-.0007);float rr=length(q);ring=.5+.5*sin(rr*7200.+1.4*vn(q*900.));pore=smoothstep(.60,.80,vn(vL.xz*5200.))*.8;fl=vn(vL.xz*1700.+7.);}
    vec3 c=mix(vec3(.60,.40,.205),vec3(.37,.205,.088),ring*ring*.75);c*=.84+.30*fl;c*=1.-.50*pore;float grip=smoothstep(.085,.15,y)*(.5+.5*vn(vec2(u*600.,y*42.)));c*=mix(vec3(1.),vec3(.60,.52,.45),grip*.75);
    if(cap)c*=.62;s.diff=c*.82;s.rough=.40-.08*grip;s.clear=.5;s.clearR=.16+.2*pore;s.Nc=n;if(!cap)n=normalize(n+cross(ax,n)*(fl-.5)*.10-cross(ax,n)*pore*.12);}
  s.N=n;s.ao=vC.r;gSunK=smoothstep(uLit-.012,uLit+.012,y);{float up=dot(n,uUp);em=panSky(n,.7)*s.diff*s.ao*mix(.22,1.05,smoothstep(-.75,.8,up))*mix(.55,1.,smoothstep(0.,.05,y));}em+=panSky(reflect(-s.V,n),s.rough)*(.03+.5*pow(1.-max(dot(n,s.V),0.),5.))*s.ao;}
`});

/* ---------- shapes of the small one ---------- */
const dishMesh=S=>{const A=360,Rr=130,pos=[],nrmA=[],idx=[],R=S.R;for(let j=0;j<=A;j++){const a=j/A*TAU,c=Math.cos(a),s=Math.sin(a);for(let i=0;i<=Rr;i++){const r=i/Rr,x=c*r,z=s*r;pos.push(x*R,height(x,z,S)*R,z*R);nrmA.push(0,1,0);}}
  for(let j=0;j<A;j++)for(let i=0;i<Rr;i++){const a=j*(Rr+1)+i,b=a+Rr+1;idx.push(a,b,a+1, b,b+1,a+1);}return {pos,nrm:nrmA,idx};};
const colr=(s,c)=>{s.col=c;return s;};
const drumMesh=()=>{const R=SMALL.R,D=.19,rim=[];const C=(cx,cy,r,a0,a1,n)=>{for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n;rim.push([cx+Math.cos(a)*r,cy+Math.sin(a)*r]);}};
  /* the rolled chime: from the bowl's edge over the top and down into the skirt */
  rim.push([R-.0008,D-.0006]);C(R+.0052,D+.0020,.0062,PI*1.02,-PI*.45,22);rim.push([R+.0032,D-.0095]);
  const skirt=[];for(let i=0;i<=46;i++){const y=D-.0095-.150*i/46,h=y-(D-.105);skirt.push([R+.0030+.0045*Math.exp(-((h/.0055)**2)),y]);}skirt.push([R+.0018,D-.1605],[R-.0002,D-.1600]);const inner=[];for(let i=0;i<=20;i++)inner.push([R-.0004,D-.1598+.148*i/20]);
  const bowl=[];for(let i=0;i<=40;i++){const r=1-i/40;bowl.push([r*(R-.002),height(0,r,{...SMALL,dome:[0,0,0],moat:[0,0,0]})*R-.0055]);}
  return K.join([rim,skirt].map(p=>colr(K.lathe(p,300),[1,1,1,.2])),colr(K.lathe(inner,160),[.35,.35,.35,.2]),colr(K.lathe(bowl,160),[.55,.55,.55,.5]));};
/* the stand: two chrome tubes with hooks, a crossbar, long feet; the pan hangs on two cords. h: height of the rim */
const bend=(P,r=.03,n=8)=>{const o=[P[0]];for(let i=1;i<P.length-1;i++){const a=P[i-1],b=P[i],c=P[i+1],u=nrm(sub(a,b)),v=nrm(sub(c,b)),q=Math.min(r,len(sub(a,b))*.49,len(sub(c,b))*.49),A=add(b,u,q),C=add(b,v,q);for(let k=0;k<=n;k++){const t=k/n;o.push([0,1,2].map(j=>(1-t)*(1-t)*A[j]+2*t*(1-t)*b[j]+t*t*C[j]));}}o.push(P[P.length-1]);return o;};
const standMesh=h=>{const X=SMALL.R+.062,S=[],W=[1,1,1,.9];for(const s of [-1,1]){S.push(colr(K.tube(bend([[s*X,.02,0],[s*X,h+.030,0],[s*(X-.024),h+.046,0],[s*(X-.046),h+.022,0],[s*(X-.046),h+.004,0]],.017),.0085,20),W));
    S.push(colr(K.tube([[s*X,.022,-.27],[s*X,.022,.27]],.0105,20),W));for(const z of [-.27,.27])S.push(colr(K.moved(K.lathe([[0,-.004],[.011,-.004],[.0145,0],[.0145,.034],[.012,.037],[0,.037]],24),K.M4([s*X,.022,z*1.02],0,z>0?PI/2:-PI/2,0)),[.12,.12,.12,.9]));
    S.push(colr(K.moved(K.lathe([[.0086,0],[.0125,.001],[.0125,.032],[.0086,.033]],24),K.M4([s*X,h*.55,0])),W));}
  S.push(colr(K.tube([[-X,h*.3,0],[X,h*.3,0]],.007,18),W));return K.join(S);};
const cordMesh=()=>{const S=[];for(const s of [-1,1]){const L=[];for(let i=0;i<40;i++){const a=i/40*TAU;L.push([s*(SMALL.R+.0085+.0125*Math.cos(a)*(.8+.2*Math.sin(a))),.19-.009+.0245*Math.sin(a)-.006,.0035*Math.sin(a*2+s)]);}S.push(colr(K.tube(L,.0022,10,true),[1,1,1,.2]));}return K.join(S);};
const stickMesh=()=>{const T=[],W=[];for(let i=0;i<=12;i++){const a=-PI/2+PI/2*i/12;T.push([.0074*Math.cos(a),.0074+.0074*Math.sin(a)]);}T.push([.0076,.013],[.0075,.021],[.0073,.0262],[.0066,.0272],[.0050,.0274]);for(let i=0;i<=24;i++){const t=i/24;W.push([.0047+.0010*ss(0,.5,t),.0268+(.198-.0268)*t]);}W.push([.0053,.2000],[.0040,.2012],[0,.2015]);return K.join(colr(K.lathe(T,40),[1,1,1,.2]),colr(K.lathe(W,40),[1,1,1,.9]));};
/* loaded again: the old painters and shapes go, they are heavy */
for(const k in SH.mesh||{}){const m=SH.mesh[k];for(const b in m.bufs)gl.deleteBuffer(m.bufs[b]);gl.deleteVertexArray(m.vao);}SH.mesh={};
{const L=window.__shop.mats;for(const k in L)if(k.startsWith('pan ')){for(const q of ['P','Pp','Pd'])if(L[k][q])gl.deleteProgram(L[k][q].p);delete L[k];}}
const mesh=(k,f)=>SH.mesh[k]||(SH.mesh[k]=K.mesh(f()));

/* ---------- the small one in the shot ---------- */
const FRAME0={at:[0,.95,-1800],yaw:0,tilt:.10};
PAN.frame=(o={})=>{const q=Object.assign({},FRAME0,o),R0=K.M4([0,0,0],q.yaw,0,0),c=Math.cos(q.tilt),s=Math.sin(q.tilt),X=[1,0,0],Y=[0,c,s],Z=[0,-s,c],w=v=>[0,1,2].map(i=>R0[i]*v[0]+R0[4+i]*v[1]+R0[8+i]*v[2]),x=w(X),y=w(Y),z=w(Z),D=.19;return K.M4b([0,1,2].map(i=>q.at[i]-y[i]*D),x,y,z);};
const on=(M,p,w=1)=>[0,1,2].map(i=>M[i]*p[0]+M[4+i]*p[1]+M[8+i]*p[2]+w*M[12+i]);
/* a place on the playing side, and the way out of the metal there */
const local=(x,z)=>{const e=.004,S=SMALL,h=height(x,z,S),gx=(height(x+e,z,S)-height(x-e,z,S))/(2*e),gz=(height(x,z+e,S)-height(x,z-e,S))/(2*e);return {p:[x*S.R,h*S.R,z*S.R],n:nrm([-gx,1,-gz])};};
PAN.noteAt=(i,o)=>{const M=PAN.frame(o),q=local(N[i].x,N[i].z);return {p:on(M,q.p),n:on(M,q.n,0)};};
/* the brightest notes really light what is near them */
const lampsFor=(glow,n,f)=>{if(!glow)return;const L=N.map(q=>[glow[q.i]||0,q]).sort((a,b)=>b[0]-a[0]),cut=L[n]?L[n][0]:0;for(let k=0;k<n;k++){const g=L[k][0]-cut;if(g>.004)f(g,L[k][1],k);}};
PAN.small=(o={})=>{const M=PAN.frame(o),u=noteU(o.glow,SMALL,o.warm),g=o.gain??1,st=o.sticks||[],stk=new Float32Array(16),R0=SMALL.R;st.forEach((q,i)=>{stk.set([q.tip[0]/R0,q.tip[1]/R0,q.tip[2]/R0,.0075/R0,q.end[0]/R0,q.end[1]/R0,q.end[2]/R0,.0054/R0],i*8);});
  const sky={uCumulus:R.seenRanges.uCumulus},base=Object.assign(u,{uGlowA:TURQ.map(v=>v*g),uGlowB:CORAL.map(v=>v*g),uGlowW:.00085/R0});const id=o.id||'pan';
  K.props.push({id:id+' dish',mesh:mesh('dish',()=>dishMesh(SMALL)),mat:M_DISH(),M,u:Object.assign({uStk:stk,uNStk:st.length,uDrops:o.wet||0},base),tex:sky,mirror:false});
  K.props.push({id:id+' drum',mesh:mesh('drum',drumMesh),mat:M_METAL(),M,u:{uHole:[R0+.003,.19-.021,.0062,0]},tex:sky,mirror:false});
  K.props.push({id:id+' cord',mesh:mesh('cord',cordMesh),mat:M_CORD(),M,mirror:false});
  if(o.stand!==false){const at=o.at||FRAME0.at,gy=o.floor??K.gy(at[0],at[2]),h=at[1]-gy;K.props.push({id:id+' stand',mesh:mesh('stand'+h.toFixed(3),()=>standMesh(h)),mat:M_METAL(),M:K.M4([at[0],gy,at[2]],(o.yaw||0)),u:{uHole:[9,9,0,0]},tex:sky,mirror:false});}
  lampsFor(o.glow,o.lamps??2,(k,n)=>{const q=local(n.x,n.z),c=n.warm&&!o.warm||o.warm&&o.warm(n)?CORAL:TURQ;K.lamps.push({p:on(M,add(q.p,q.n,-.012)),r:.8125,col:c.map(v=>v*k*g*1.1*(o.lamp??1)),type:0});});return M;};

/* ---------- the two mallets ----------
   who plays what is worked out once for a list: the cheapest way for two hands, no crossing, no hand in two places at once */
const share=list=>{if(list._hand&&list._hand.length===list.length)return list._hand;const L=list.map(q=>N[PAN.index(q[2])]),n=list.length;let st=new Map([['-1,-1',{c:0,h:null}]]);
  for(let i=0;i<n;i++){const nx=new Map(),q=L[i],t=list[i][0];for(const [k,v] of st){const last=k.split(',').map(Number);for(const h of [0,1]){const a=last[h],b=last[1-h];let c=v.c;const side=h?1:-1;c+=.5*Math.max(0,-side*q.x*1.4)**2;   /* the left hand likes the left */
        if(a>=0){const p=L[a],dt=t-list[a][0],d=Math.hypot(p.x-q.x,p.z-q.z);c+=dt<.04?50:Math.min(20,(.02+d*d)*.12/(dt*dt));}
        if(b>=0){const p=L[b],dt=t-list[b][0],w=Math.exp(-dt*2.5),x=(q.x-p.x)*side;if(x<.05)c+=(.4+3.2*(.05-x))*w;if(dt<.05&&p===q)c+=8;}
        const l=last.slice();l[h]=i;const key=l.join(','),o=nx.get(key);if(!o||c<o.c)nx.set(key,{c,h:[h,v.h]});}}
    /* only the best few ways stay open */
    st=new Map([...nx].sort((a,b)=>a[1].c-b[1].c).slice(0,24));}
  const H=Array(n);let b=[...st.values()][0];b=b&&b.h;for(let i=n-1;i>=0;i--){H[i]=b[0];b=b[1];}const hands=[[],[]];list.forEach((q,i)=>hands[H[i]].push({t:q[0],s:Math.min(1,q[1]),n:L[i]}));Object.defineProperty(list,'_hand',{value:H,enumerable:false,writable:true});Object.defineProperty(list,'_hands',{value:hands,enumerable:false,writable:true});return H;};
const herm=(t,a,b)=>{const h=b[0]-a[0],u=cl((t-a[0])/h),u2=u*u,u3=u2*u;return a[1]*(2*u3-3*u2+1)+a[2]*h*(u3-2*u2+u)+b[1]*(3*u2-2*u3)+b[2]*h*(u3-u2);};
/* one hand at time t: where the tip is over (x,z in parts of the radius), how high off the metal (metres) */
const rest=h=>[h?.33:-.33,.42];
const hand=(L,h,t)=>{let i=-1;while(i+1<L.length&&L[i+1].t<=t)i++;const A=L[i],B=L[i+1],r=rest(h),HOV=.052;const g=n=>[n.x,n.z],sway=[.018*K.noise(t*.55,3+h),.018*K.noise(t*.5,6+h)];
  const ta=A?A.t:-1e3,tb=B?B.t:1e3,D=tb-ta,up=x=>.045+.055*x;let y;
  /* height: it leaves the note fast, slows, hangs, is lifted a little and thrown down; at the note itself it turns like a ball */
  const kup=A?Math.min(.17,D*.42):.2,kdn=B?Math.min(.15,D*.40):.2,ha=A?up(A.s)*Math.min(1,D/.30):HOV,hb=B?up(B.s)*Math.min(1,D/.30)*1.12:HOV;const keys=[];
  if(A)keys.push([ta,0,2.0*ha/kup],[ta+kup,ha,0]);if(B){if(D>.75){if(A)keys.push([ta+kup+.22,HOV,0]);keys.push([tb-kdn-.20,HOV,0]);}keys.push([tb-kdn,hb,0],[tb,0,-2.3*hb/kdn]);}else if(A)keys.push([ta+kup+.35,HOV,0]);
  if(!keys.length||t<=keys[0][0])y=keys.length&&A?0:HOV;else if(t>=keys[keys.length-1][0])y=B?0:HOV;else{let k=0;while(keys[k+1][0]<t)k++;y=herm(t,keys[k],keys[k+1]);}
  y=Math.max(y,0);const free=Math.min(A?ss(0,.4,t-ta):1,B?ss(0,.4,tb-t):1);y+=.006*free*K.noise(t*.8,9+h);
  /* across: still while it touches, then over to the next one; in a long rest it drifts home first */
  let p;const a=A?g(A.n):r,b=B?g(B.n):r;const E=(u)=>s5(u);if(D<.9||!A&&tb-t<.5){const u=A?E((t-ta-.02)/Math.max(D-.05,.03)):E(1-(tb-t-.03)/.47);p=mix(a,b,u);}else{const home=mix(mix(a,b,.5),r,.5),u=A?E((t-ta-.05)/.55):1,w=B?E(1-(tb-t-.04)/.42):0;p=mix(mix(a,A?home:r,u),b,w);}
  return {x:p[0]+sway[0]*free,z:p[1]+sway[1]*free,y};};
/* how far up the mallet the rim's shadow reaches, with the sun low */
const lit=(tip,d,M)=>{const s=SKY.sun,L=[0,1,2].map(i=>s[0]*M[i*4]+s[1]*M[i*4+1]+s[2]*M[i*4+2]),R0=SMALL.R;let k=.2;for(let q=.2;q>=0;q-=.01){const p=add(tip,d,q),a=L[0]*L[0]+L[2]*L[2],b=p[0]*L[0]+p[2]*L[2],c=p[0]*p[0]+p[2]*p[2]-R0*R0,t=(-b+Math.sqrt(Math.max(b*b-a*c,0)))/Math.max(a,1e-5),y=p[1]+t*L[1]-.19;if(y<0){const p1=y;return Math.min(.25,q+.01*cl(-p1/.004));}k=q;}return -1;};
PAN.sticks=(T,list,o={})=>{share(list);const M=PAN.frame(o),out=[];for(const h of [0,1]){const L=list._hands[h],q=hand(L,h,T),l=local(q.x,q.z),r=.0074;const tip=add(l.p,mix(l.n,[0,1,0],ss(.01,.05,q.y)*.6),r+q.y);
    /* the wrist: follows slowly, stays on its own side, higher when the note is under the near wall */
    let wx=0,wz=0,wy=0;for(let k=-3;k<=3;k++){const a=hand(L,h,T+k*.055);wx+=a.x/7;wz+=a.z/7;wy+=a.y/7;}const R0=SMALL.R,W=[(h?.62:-.62)*.55+wx*.62,.19/R0,.90+wz*.55],dir=[W[0]-tip[0]/R0,0,W[2]-tip[2]/R0],fl=Math.hypot(dir[0],dir[2])||1,dx=dir[0]/fl,dz=dir[2]/fl;
    /* how steep it must be to come over the rim */
    const x=tip[0]/R0,z=tip[2]/R0,b=x*dx+z*dz,go=-b+Math.sqrt(Math.max(b*b-(x*x+z*z-1.0),.0)),need=Math.atan2(.19+.022-tip[1],Math.max(go,.05)*R0),el=Math.max(.52,need)+.10*Math.exp(-(((need-.52)/.25)**2))+.35*(q.y-wy)*-6*.35,d=nrm([dx*Math.cos(el),Math.sin(el),dz*Math.cos(el)]);
    const base=add(tip,d,-r),end=add(tip,d,.193);out.push({tip,end,dir:d,y:q.y,hand:h});
    const Y=on(M,d,0),X=nrm(cross(Y,[.13,.2,.97])),Z=cross(X,Y);if(!o.dry)K.props.push({id:'mallet '+h,mesh:mesh('stick',stickMesh),mat:M_STICK(),M:K.M4b(on(M,base),X,Y,Z),u:{uLit:lit(tip,d,M),uUp:[M[4],M[5],M[6]]},tex:{uCumulus:R.seenRanges.uCumulus},mirror:false,shadow:false});}
  return out;};

/* ---------- THE VALLEY: the same pan, 340 metres across ----------
   The ground under the wheels, the shape on the screen and the light on it all come from the one formula above, so nothing floats or sinks.
   The grid that is drawn is laid out afresh round the lens for every picture: a hand's breadth between its corners at your feet, metres far away */
const GRID_A=288,GRID_R=150;
const gridMesh=()=>{const pos=[],nr=[],idx=[];for(let j=0;j<=GRID_R;j++)for(let i=0;i<=GRID_A;i++){const a=i/GRID_A*TAU;pos.push(Math.cos(a),j/GRID_R,Math.sin(a));nr.push(0,1,0);}const w=GRID_A+1;for(let j=0;j<GRID_R;j++)for(let i=0;i<GRID_A;i++){const a=j*w+i,b=a+w;idx.push(a,a+1,b, b,a+1,b+1);}return {pos,nrm:nr,idx};};
/* under a truck there is no sky to mirror */
const GL_UNDER=`float panUnder(vec3 P,vec3 r){return carOcc(P)*carOcc(P+r*.7);}
`;
const M_VALLEY=()=>K.mat('pan valley',{vdecl:GL_NOTES,vert:`void vertex(inout vec3 p,inout vec3 n){vec3 c=uCam-uM[3].xyz;float Rm=uPanS.y;vec2 q=c.xz;float l=length(q);if(l>Rm-3.){q*=(Rm-3.)/l;}
  float hg=max(abs(c.y-panH(q/Rm)*Rm),length(c.xz-q)*.5),h0=clamp(hg*.75,1.1,120.),far=Rm+length(q)+2.,t=p.y,rho=h0*(exp(t*log(1.+far/h0))-1.);vec2 d=p.xz,w=q+d*rho;
  if(dot(w,w)>Rm*Rm){float b=dot(q,d),e=dot(q,q)-Rm*Rm;w=q+d*(-b+sqrt(max(b*b-e,0.)));}
  p=vec3(w.x,panH(w/Rm)*Rm,w.y);n=vec3(0.,1.,0.);}`,
decl:GL_HC+GL_NOTES+GL_BEAT+GL_SKY+GL_SEE()+SURF_COMMON+GL_UNDER+`vec3 gP=vec3(0.);
uniform float uSoft;
#define envAt(d,r) panSee(gP,d,r,mat3(1.))
/* the sheets it is made of: x how far from the nearest seam (metres), y a number of its own, zw which way across the seam */
vec4 sheet(vec2 m,float wd){float r=length(m),k=floor(r/wd),n=max(floor(6.2831853*(k+.5)*wd/(wd*1.25)),3.),a=atan(m.y,m.x)/6.2831853+.5,u=a*n+.5*mod(k,2.),i=floor(u),du=(fract(u)-.5),e1=(.5-abs(du))*6.2831853*r/n,f=r/wd-k-.5,e2=(.5-abs(f))*wd;vec2 er=m/max(r,1e-3),et=vec2(-er.y,er.x);return e1<e2?vec4(e1,h12(vec2(i,k)),et*sign(du)):vec4(e2,h12(vec2(i,k)),er*sign(f));}
`,surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){
  vec2 m=vL.xz,p=m/uPanS.y,fx=dFdx(m),fy=dFdy(m);float l1=length(fx),l2=length(fy),la=max(l1,l2),lb=max(min(l1,l2),1e-5),fw=sqrt(la*lb)*1.35,fb=pow(la,.72)*pow(lb,.28)*1.2,vd=length(uCam-vP);gSleek=1.;gFar=1.;
  PN o=panFind(p);const float E=.0010;float d=panD(p,o);vec2 gd=(vec2(panD(p+vec2(E,0.),o),panD(p+vec2(0.,E),o))-d)/E;float lg=max(length(gd),.5),e=(d-1.)/lg,em_=e*uPanS.y;
  float q=max(1.-d*d,0.),w=clamp((d-.8)/.33,0.,1.),dh=-4.*d*q*o.q.w-o.m*32.*w*(1.-w)*(1.-2.*w)/.33;vec2 g=2.*uPanS.x*p+dh*gd;float inside=smoothstep(.6,-.6,em_),v2=0.;
  float rip=uRip[o.id];if(rip>.002&&d<1.){float ph=d*17.;g+=gd/lg*rip*q*(sin(ph-uTime*17.)*.6+sin(ph*1.7+uTime*13.)*.4)*.045;}
  /* hammered: blows of a few metres, their overlaps catching the light */
  {float ed=dot(normalize(vec3(-g.x,1.,-g.y)),s.V),gz=mix(.16,1.,smoothstep(.02,.34,ed));   /* edge on, every blow would throw the picture from sky to wall and back: a real eye blurs that, so they sink there */
    float f=smoothstep(.62,.12,fb/3.3),k=mix(1.,.28,inside)*gz*mix(.30,1.,smoothstep(230.,40.,vd));if(f>0.)g+=dents(m/3.3)*.026*k*f;v2+=.0003*k*k*(1.-f)+.00016*(1.-gz);f=smoothstep(.62,.12,fb/8.7);if(f>0.)g+=dents(m/8.7+3.1)*.032*k*f;v2+=.0003*k*(1.-f);f=smoothstep(.5,.12,fb/.55);if(f>0.)g+=vnd(m/.55).yz*.0055*f;v2+=.00006*(1.-f);}
  /* the sheets and their welds */
  vec4 sh=sheet(m,15.5);float weld=0.,hi=mix(.30,1.,smoothstep(240.,50.,vd));   /* from high up it is one piece of steel, not paving */
  {float W=max(.075,fw*.8),x=sh.x/W,pr=exp(-x*x)*.075/W*mix(1.,.35,inside)*hi;weld=pr;g+=sh.zw*x*pr*.55;s.ao*=1.-.42*pr;g+=(vec2(h11(sh.y*91.),h11(sh.y*37.+3.))-.5)*.011*(1.-inside)*hi;
    /* a row of rivets either side, a hand apart */
    float f=smoothstep(.05,.012,fw);if(f>0.&&sh.x<.5){vec2 t=vec2(-sh.w,sh.z);float u=dot(m,t)/.42,y=(sh.x-.21)/.42;vec2 c=vec2(fract(u)-.5,y);float r=length(c)/.085;if(r<1.4){float b=smoothstep(1.4,.9,r);g+=(t*c.x+sh.zw*c.y)/.085*b*sqrt(max(1.-min(r*r,1.),0.)+.05)*-1.1*f*r;s.ao*=1.-.35*smoothstep(.75,1.,r)*b*f;}}}
  /* the groove round a note: half a metre wide, beaten in with a round punch */
  float pin=1.;{vec2 uv=panUV(p,o);float along=atan(uv.y*o.n.y,uv.x*o.n.x)*sqrt(o.n.x*o.n.y)*uPanS.y,k=along/1.05,pk=smoothstep(.22,.06,fb),W=max(.21,fw*.8),x=em_/W,pr=exp(-x*x)*.21/W,pu=mix(1.,.985+.015*cos(6.2832*k),pk);vec2 gn=gd/lg;g+=gn*(-x*pr)*.34*pu+vec2(-gn.y,gn.x)*pr*.006*sin(6.2832*k)*pk;s.ao*=1.-.34*pr*(.7+.3*pu);v2+=.010*pr*(1.-pk);
    vec2 pc=vec2((fract(k+.5)-.5)*1.05/.30,em_/.24);pin=mix(1.,2.6*exp(-dot(pc,pc))+.16,pk);}
  /* what tyres and the wind have drawn on it */
  float sc=0.;if(fw<.02)for(int i=0;i<3;i++){vec3 c=scratch(m+float(i)*1.3,.35+float(i)*1.21,i==0?.016:.034,fw);g+=c.xy*.05;sc+=c.z;}
  vec3 n=normalize(vec3(-g.x,1.,-g.y));float dirt=vn(m*.21+3.)*.55+vn(m*.83)*.30+vn(m*3.7)*.15,grit=smoothstep(.60,.05,fw)*vn(m*26.),veil=clamp(.05+.55*smoothstep(.50,.88,dirt)+.22*(sh.y-.5)*(1.-.7*inside)*hi+sc*.25+.10*weld,0.,.75);
  vec3 F=vec3(.65,.662,.672)*(1.-.20*mix(.5,sh.y,hi)*(1.-.7*inside))*mix(1.,s.ao,.6);{float x=clamp((d-1.)*5.,0.,1.),h=smoothstep(0.,.25,x)*smoothstep(1.,.45,x);F*=mix(vec3(1.),mix(vec3(1.,.90,.74),vec3(.78,.84,1.),smoothstep(.2,.6,x)),.22*h);}
  s.N=n;float ro=.085+.12*veil+.03*grit*veil;ro=sqrt(sqrt(clamp(ro*ro*ro*ro+v2*4.,0.,.12)));s.rough=ro;s.F0=F;s.diff=vec3(.020+.075*veil*(.5+.5*grit))*vec3(1.,.97,.93);
  vec3 pl=vec3(p.x,panHd(p,d,o),p.y);gP=pl;gSunK=panSun(pl,uSunDir);mirror=1.-.30*veil;
  em=(panLight(d,e,o.n,uGlowW,fw/uPanS.y*.8,pin)*(1.+.30*sin(d*19.-uTime*5.)*rip)+panHalo(p))*(.85+.30*vn(m*.9));
  /* what it mirrors is worked out here, pixel by pixel; the game's search of the screen only adds what stands on it (see below) */
  {vec3 nx=dFdx(n),ny=dFdy(n);float a2=ro*ro,rw=sqrt(sqrt(clamp(a2*a2+min(.5*(dot(nx,nx)+dot(ny,ny)),.2)+uSoft,0.,1.)));vec3 rl=reflect(-s.V,n);em+=panSee(pl,rl,rw,mat3(1.))*envMix(F,max(dot(n,s.V),1e-3),rw)*mirror*s.ao*panUnder(s.P,rl);}
#ifdef PROBE
  mirror=0.;
#endif
}
`});
/* rim and skirt from outside: sheets of steel standing in the water */
const hullMesh=(S,seg=420)=>{const R0=S.R,D=S.D*R0,q=S.R/170,P=[],Y0=S.foot??-2.4;P.push([R0-.12*q,D-.05*q]);const RQ=S.hoops?12:26,RW=S.hoops?26:64;for(let i=0;i<=RQ;i++){const a=PI*1.02+(-PI*.45-PI*1.02)*i/RQ;P.push([R0+2.1*q+2.45*q*Math.cos(a),D+.55*q+2.45*q*Math.sin(a)]);}const x0=R0+1.55*q,top=D-3.2*q;
  for(let i=0;i<=RW;i++){const y=top+(Y0-top)*i/RW,h1=S.hoops?y-(top+(Y0-top)*S.hoops[0]):y-(D*.44),h2=S.hoops?y-(top+(Y0-top)*S.hoops[1]):y-D*.12;P.push([x0+1.25*q*Math.exp(-((h1/(1.05*q))**2))+.8*q*Math.exp(-((h2/(.9*q))**2)),y]);}return K.lathe(P,seg);};
const M_HULL=()=>K.mat('pan hull',{two:true,decl:GL_HC+GL_BEAT+GL_SKY+SURF_COMMON+`uniform vec4 uHull;
`,surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){mirror=0.;gSleek=1.;gFar=1.;vec3 q=vL;float Rm=uHull.x,k=uHull.y,a=atan(q.z,q.x),ax=min(abs(a),3.14159265-abs(a)),fw=max(length(dFdx(q)),length(dFdy(q)));vec2 m=vec2(a*Rm,q.y);
  /* the two holes it would hang by */
  float hr=length(vec2(ax*Rm,q.y-uHull.z)),rim=0.;if(hr<uHull.w*1.35){if(hr<uHull.w){s.N=normalize(vN);s.diff=vec3(.004);s.F0=vec3(.02);s.rough=.8;em=uAmbDn*.02;return;}rim=smoothstep(1.35,1.02,hr/uHull.w);}
  vec3 n=normalize(vN),T=normalize(vec3(-q.z,0.,q.x));vec2 g=vec2(0.);float v2=0.,row=0.,W1=6.2831853*Rm/14.,u=m.x/W1,iu=floor(u),id=h12(vec2(iu,row)),e1=(.5-abs(fract(u)-.5))*W1,e2=1e3,W=max(.05*k,fw*.8);
  /* sheets that never lie quite flat: each leans a little its own way, and buckles between its seams */
  float nr_=mix(.40,1.,smoothstep(.55,.06,fw/k));g+=vnd(m/vec2(17.*k,9.*k)+id*9.).yz*vec2(.030,.034)*nr_;g+=vnd(m/vec2(4.6*k,3.4*k)).yz*.011*nr_;{float f=smoothstep(.6,.12,fw/(2.1*k));g+=dents(m/(2.1*k))*.020*f;v2+=.0002*(1.-f);}g.x+=(vn(vec2(m.x*7./k,q.y*.22/k))-.5)*.05*smoothstep(.12,.02,fw/k);v2+=.0004*(1.-nr_);{float f=smoothstep(.8,.2,fw/(1.6*k));g+=vnd(m/(1.6*k)).yz*.006*f;}
  float ln=exp(-e1*e1/(W*W))*.05*k/W*.6;g.x+=(fract(u)<.5?1.:-1.)*e1/W*exp(-e1*e1/(W*W))*.05*k/W*.8;
  {float f=smoothstep(.09,.02,fw/k);if(f>0.){vec2 c=vec2(e1<e2?fract(q.y/(.7*k))-.5:fract(m.x/(.7*k))-.5,(min(e1,e2)-.34*k)/(.7*k));float r=length(c)/.10;ln+=.6*f*smoothstep(1.2,.8,r)*smoothstep(.4,.9,r);}}
  n=normalize(n-T*g.x-vec3(0.,1.,0.)*g.y+normalize(vec3(q.x,0.,q.z))*0.);
  float run=vn(vec2(m.x*.9/k,q.y*.05/k))*.6+vn(vec2(m.x*3.1/k,q.y*.12/k))*.4,wetline=smoothstep(3.4*k,0.,q.y+uHull.y*0.-.0),veil=clamp(.10+.5*smoothstep(.45,.9,run)+.35*wetline+.12*(id-.5),0.,.9),ro=.25+.15*veil;ro=sqrt(ro*ro+v2*8.);s.N=n;float NoV=max(dot(n,s.V),1e-3);
  vec3 F=vec3(.67,.665,.655)*(1.-.05*id)*mix(vec3(1.),vec3(1.,.93,.84),.5*smoothstep(.4,.9,run)),R0=reflect(-s.V,n),F1=F+(1.-F)*pow(1.-NoV,5.);s.ao=(1.-.7*ln)*(1.-.45*smoothstep(3.*k,0.,q.y)*.6)*vC.r*(1.-.35*rim);em=mix(panSky(R0,min(ro*1.9,.85))*F1,panSky(normalize(n+vec3(0.,.25,0.)),.9)*.30,veil*.55)*s.ao;s.diff=vec3(.03+.06*veil);s.F0=F;s.rough=ro+.05;}
`});
/* the rim's shadow for the trucks in the bowl: a hoop that is only there for the sun */
const M_SHADE=()=>K.mat('pan shade',{two:true,vert:`void vertex(inout vec3 p,inout vec3 n){
#ifdef NOTOWN
p=vec3(0.);
#endif
}`,surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){discard;}`});
PAN.move=(x,z)=>{const a=x-BIG.x,b=z-BIG.z;BIG.x=x;BIG.z=z;for(const f of PAN.far||[]){f.x+=a;f.z+=b;}};   /* the valley, and the orchestra with it, stand somewhere else */
PAN.valleyY=(x,z)=>{const p=(x-BIG.x)/BIG.R,q=(z-BIG.z)/BIG.R;return p*p+q*q<1?BIG.y+height(p,q,BIG)*BIG.R:K.gy(x,z);};
PAN.valleyAt=i=>{const n=N[i],x=BIG.x+n.x*BIG.R,z=BIG.z+n.z*BIG.R;return {x,y:PAN.valleyY(x,z),z,a:n.a*BIG.R,b:n.b*BIG.R,turn:Math.atan2(-n.sz,n.sx),ring:n.ring,midi:n.midi};};
const PLACE={pan:1,in:(x,z)=>(x-BIG.x)**2+(z-BIG.z)**2<BIG.R*BIG.R,at:(x,z,o)=>{const p=(x-BIG.x)/BIG.R,q=(z-BIG.z)/BIG.R,e=.0012,h=height(p,q,BIG),gx=(height(p+e,q,BIG)-height(p-e,q,BIG))/(2*e),gz=(height(p,q+e,BIG)-height(p,q-e,BIG))/(2*e),l=Math.hypot(gx,1,gz);o.y=BIG.y+h*BIG.R;if(o.n){o.n[0]=-gx/l;o.n[1]=1/l;o.n[2]=-gz/l;}o.surf='concrete';}};
PAN.ground=(on=true)=>{K.grounds=(K.grounds||[]).filter(g=>!g.pan);if(on)K.grounds.push(PLACE);};
PAN.valley=(o={})=>{if(!K.grounds.includes(PLACE))PAN.ground();const g=o.gain??1,u=Object.assign(noteU(o.glow,BIG,o.warm),{uGlowA:TURQ.map(v=>v*g),uGlowB:CORAL.map(v=>v*g),uGlowW:.0016,uSoft:o.soft||0}),at=[BIG.x,BIG.y,BIG.z],M=K.M4(at),sky={uCumulus:R.seenRanges.uCumulus};
  K.props.push({id:'valley',panV:[...at,BIG.R],mesh:mesh('grid',gridMesh),mat:M_VALLEY(),M,u,tex:sky,shadow:false});
  K.props.push({id:'valley hull',mesh:mesh('hull',()=>hullMesh(BIG)),mat:M_HULL(),M,u:{uHull:[BIG.R+1.55,1,20.6,2.1]},tex:sky,shadow:false});
  if(o.sunShade!==false)K.props.push({id:'valley shade',mesh:mesh('shade',()=>K.lathe([[BIG.R+.5,-1],[BIG.R+.5,26.4]],96)),mat:M_SHADE(),M,mirror:false});
  lampsFor(o.glow,o.lamps??2,(k,n)=>{const q=PAN.valleyAt(n.i),c=(o.warm?o.warm(n):n.warm)?CORAL:TURQ;const nn=nrm([-2*BIG.D*n.x,1,-2*BIG.D*n.z]),dn=BIG.dome[n.ring]*BIG.R+.7;   /* a ring of light just under the metal: it lights what stands or flies over it, not the metal itself */
    K.lamps.push({p:add([q.x,q.y,q.z],nn,-dn),r:95.25,col:c.map(v=>v*k*g*26*(o.lamp??1)),type:3,dir:nn,cosO:(q.a+q.b)*.5});});return M;};

/* ---------- THE ORCHESTRA: the pan's big sisters, far out on the plain ----------
   seconds in pairs, cellos in threes, basses in sixes and as tall as whole barrels. rings: how many notes and how far out; h: how tall in the water */
const KINDS={second:{R:112,h:62,D:.19,rings:[[7,.70],[5,.36],[3,.13]],b:[.19,.115,.075],dome:.020},cello:{R:122,h:128,D:.20,rings:[[5,.62],[3,.22],[1,.9]],b:[.25,.15,0],dome:.024},bass:{R:134,h:236,D:.17,rings:[[3,.47],[1,.9],[1,.95]],b:[.30,0,0],dome:.030}};
for(const k in KINDS){const S=KINDS[k];S.notes=[];S.rings.forEach(([n,rc],q)=>{for(let i=0;i<n;i++)S.notes.push({ring:q,slot:S.notes.length,i,a:S.b[q]?rc*Math.sin(PI/n)*(n<4?.72:.80):1e-4,b:S.b[q]||1e-4,turn:i/n*TAU,real:!!S.b[q]});});S.cut=[S.b[1]?(S.rings[0][1]-S.b[0]+S.rings[1][1]+S.b[1])/2:.02,S.b[2]?(S.rings[1][1]-S.b[1]+S.rings[2][1]+S.b[2])/2:.01];S.curv=[.7,.25,0];S.hoops=[.36,.70];}
const farHeight=(S,x,z)=>{const r=Math.hypot(x,z),k=r>S.cut[0]?0:r>S.cut[1]?1:2,[n,rc]=S.rings[k],st=TAU/n;let i=Math.floor(Math.atan2(-x,z)/st+.5);i=((i%n)+n)%n;const q=S.notes[(k>0?S.rings[0][0]:0)+(k>1?S.rings[1][0]:0)+i],A=q.turn,sx=-Math.sin(A),sz=Math.cos(A),c=x*sx+z*sz,v=c+(r-c)*S.curv[k]-rc,u=(-x*sz+z*sx)/(1+.15*S.curv[k]*v/q.b),d=Math.pow(Math.pow(Math.abs(u/q.a),2.5)+Math.pow(Math.abs(v/q.b),2.5)+1e-9,.4),w=Math.max(1-d*d,0);return S.D*r*r+S.dome*w*w;};
const farDish=S=>{const A=132,Q=46,pos=[],nr=[],idx=[];for(let j=0;j<=A;j++)for(let i=0;i<=Q;i++){const r=i/Q,a=j/A*TAU,x=Math.cos(a)*r,z=Math.sin(a)*r;pos.push(x*S.R,farHeight(S,x,z)*S.R,z*S.R);nr.push(0,1,0);}for(let j=0;j<A;j++)for(let i=0;i<Q;i++){const a=j*(Q+1)+i,b=a+Q+1;idx.push(a,b,a+1, b,b+1,a+1);}return {pos,nrm:nr,idx};};
const M_FAR=()=>K.mat('pan far',{decl:GL_HC+GL_NOTES+GL_BEAT+GL_SKY+GL_SEE()+SURF_COMMON,surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){mirror=0.;gSleek=1.;vec2 m=vL.xz,p=m/uPanS.y,fx=dFdx(m),fy=dFdy(m);float fw=sqrt(max(length(fx),length(fy))*max(min(length(fx),length(fy)),1e-4))*1.3;
  PN o=panFind(p);const float E=.002;float d=panD(p,o);vec2 gd=(vec2(panD(p+vec2(E,0.),o),panD(p+vec2(0.,E),o))-d)/E;float lg=max(length(gd),.5),e=(d-1.)/lg,q=max(1.-d*d,0.),W=max(.0022,fw/uPanS.y),x=e/W,pr=exp(-x*x)*.0022/W;vec2 g=2.*uPanS.x*p-4.*d*q*o.q.w*gd-gd/lg*x*pr*.5;float f=smoothstep(.7,.15,fw/9.);g+=dents(m/9.)*.05*f*(d<1.?.4:1.);
  float r=length(m),k=floor(r/15.),n=max(floor(6.2831*(k+.5)/1.25),3.),id=h12(vec2(floor((atan(m.y,m.x)/6.2831853+.5)*n+.5*mod(k,2.)),k));s.N=normalize(vec3(-g.x,1.,-g.y));vec3 F=vec3(.62,.632,.642)*(1.-.18*id)*(1.-.4*pr);float NoV=max(dot(s.N,s.V),1e-3),ro=.12+.10*id;vec3 pl=vec3(p.x,panHd(p,d,o),p.y);
  em=panSee(pl,reflect(-s.V,s.N),ro,mat3(1.))*(F+(1.-F)*pow(1.-NoV,5.))+panLight(d,e,o.n,uGlowW,fw/uPanS.y*.8,1.)+panHalo(p);s.F0=F;s.rough=.3;s.diff=vec3(.03);gSunK=panSun(pl,uSunDir);}
`});
/* where they stand: [x,z,kind], rings of sections round the tenor */
PAN.far=[];{const put=(rad,a,kind,n)=>{const S=KINDS[kind],cx=BIG.x+Math.cos(a)*rad,cz=BIG.z+Math.sin(a)*rad,tx=-Math.sin(a),tz=Math.cos(a),ox=Math.cos(a),oz=Math.sin(a),g=S.R*2.16;for(let i=0;i<n;i++){const row=n>3?i%2:0,c=n>3?(i>>1)-(n/2-1)/2:i-(n-1)/2,bow=n>3?0:Math.abs(c)*Math.abs(c)*.35;PAN.far.push({x:cx+(tx*c-ox*bow+ox*row*.9)*g+(n>3?tx*row*g*.5:0),z:cz+(tz*c-oz*bow+oz*row*.9)*g+(n>3?tz*row*g*.5:0),kind,turn:a});}};
  for(let i=0;i<5;i++)put(640,.35+i*TAU/5,'second',2);for(let i=0;i<5;i++)put(1290,.95+i*TAU/5,'cello',3);for(let i=0;i<4;i++)put(2120,.62+i*TAU/4,'bass',6);}
PAN.field=(o={})=>{const g=o.gain??1,T=o.T??K.T,sky={uCumulus:R.seenRanges.uCumulus},only=o.only||PAN.far.map((_,k)=>k);
  for(const k of only){const F=PAN.far[k],S=KINDS[F.kind],n=S.notes.filter(q=>q.real).length,a=new Float32Array(116),lv=[],far=Math.hypot(F.x-BIG.x,F.z-BIG.z);
    /* the sound takes its time to reach them: the tune runs outward over the plain, each section taking the notes that are its own */
    let G0=null;if(!o.glow){G0=Array(n).fill(0);const t=T-far/(o.speed||1500);for(const [h,st,m] of o.list||[]){const d=t-h;if(d<-.05||d>2.2)continue;const i=(Math.round(m)*5+k*3)%n,v=(.45+.6*st)*ss(-.05,0,d)*(.75*Math.exp(-d*1.9)+.25*Math.exp(-d*12))*(1-ss(1.3,2.2,d));G0[i]+=v*v;}G0=G0.map(Math.sqrt);}
    S.notes.forEach(q=>{const v=q.real?(o.glow?o.glow(k,q.slot,T)||0:G0[q.slot]||0):0,j=q.slot*4;a[j]=q.a;a[j+1]=q.b;a[j+2]=v;a[j+3]=(q.slot+k)%3===0?1:0;if(v>.002)lv.push([v,q]);});lv.sort((x,y)=>y[0]-x[0]);const hot=new Float32Array(16),H=lv.slice(0,4);H.forEach(([v,q],i)=>hot.set([-Math.sin(q.turn),Math.cos(q.turn),q.slot,q.ring],i*4));
    const M=K.M4([F.x,S.h-S.D*S.R,F.z]),u={uNote:a,uRip:new Float32Array(29),uRingN:S.rings.flatMap(([c,rc],q)=>[c,rc,S.curv[q],S.dome]),uMoat:[0,0,0],uPanS:[S.D,S.R,S.cut[0],S.cut[1]],uHot:hot,uNHot:H.length,uGlowA:TURQ.map(v=>v*g),uGlowB:CORAL.map(v=>v*g),uGlowW:.0045};
    K.props.push({id:'far'+k,mesh:mesh('far'+F.kind,()=>farDish(S)),mat:M_FAR(),M,u,tex:sky,shadow:false},{id:'far hull'+k,mesh:mesh('hull'+F.kind,()=>hullMesh({R:S.R,D:S.D,foot:S.D*S.R-S.h-2,hoops:S.hoops},128)),mat:M_HULL(),M,u:{uHull:[S.R*(1+.0091),S.R/170*1.3,S.D*S.R*.55,S.R*.012]},tex:sky,shadow:false});}};

/* ---------- mirrors that know they are in the bowl ----------
   The game finds what a mirror shows by searching the screen, and falls back on a small blurred picture box. In the valley the fallback is worked out
   instead: the far wall with its lit notes, or the sky; and the search is only believed where it finds something standing on the metal (a truck, a mallet of light) */
Object.assign(R.U,{uPanV:[0,0,0,0],uPanSkyP:[0,1,0],uNHot:0});
const OCC=(()=>{const a=SL3.GLSL,t=Object.values(a).find(v=>typeof v==='string'&&/float carOcc\s*\(/.test(v))||'',i=t.indexOf('uniform vec4 uOcc'),j=t.indexOf('float carOcc'),k=t.indexOf('return o;',j);return i<0||k<0?'float carOcc(vec3 P){return 1.;}\n':t.slice(i,t.indexOf('}',k)+1)+'\n';})();
const mirrors=()=>{const P=R.P.ssr;if(P.pan===PAN)return;const base=P.pan?P.base:P;let f=base.srcF;const has=t=>f.split(t).length===2;if(!has('void main(){')||!has('vec3 col=env;')){console.warn('pan: the mirrors of this game are different inside');P.pan=PAN;return;}
  const sky=(/vec3 hcSky\s*\(/.test(f)?'':GL_HC.replace('uniform sampler2D uCumulus;',f.includes('uCumulus')?'':'uniform sampler2D uCumulus;'))+GL_SKY.replace('uSkyOn>.5','uPanSkyP.x>.5').replace('skyDome(','panDome(');
  f=f.replace('void main(){',()=>`uniform vec4 uPanV;uniform float uGlowW;uniform sampler2D uPanSky;uniform vec3 uPanSkyP;
vec3 panDome(vec3 d,float lod){float e=asin(clamp(d.y,-1.,1.))*.63661977;vec2 uv=vec2(atan(d.z,d.x)*.1591549431+uPanSkyP.z,sqrt(max(e,0.)));return textureLod(uPanSky,uv,lod).rgb*uPanSkyP.y;}
${sky}${GL_NOTES}${GL_SEE()}${/float carOcc\s*\(/.test(f)?'':OCC}${GL_UNDER}
vec3 panIn(vec3 P){vec3 p=(P-uPanV.xyz)/uPanV.w;return p;}
void main(){`);
  /* on the valley's metal: nothing, unless the search has found something standing on it; then that, less what the metal already shows there */
  f=f.replace('vec3 col=env;',()=>`vec3 pP=vec3(0.);bool pI=false;if(uPanV.w>0.){pP=panIn(P);float pr=dot(pP.xz,pP.xz);pI=pr<1.&&pP.y>uPanS.x*pr-.03&&pP.y<uPanS.x*pr+.022&&pP.y<panH(pP.xz)+.0012+.00001*length(P-uCam);if(pI){pP.y=max(pP.y,uPanS.x*pr);env=vec3(0.);}}
  vec3 col=env;`);
  if(has('col=mix(env,hc,conf);'))f=f.replace('col=mix(env,hc,conf);',()=>`if(uPanV.w>0.){vec3 pp=panIn(Xh);if(dot(pp.xz,pp.xz)<1.){float dd=length(Xh-uCam);conf*=smoothstep(.015+.0008*dd,.07+.0020*dd,(pp.y-panH(pp.xz))*uPanV.w);}else if(pI)conf=0.;if(pI&&conf>.001)env=panSee(pP,R,rough,mat3(1.))*panUnder(P,R);}
    col=pI?(hc-env)*conf:mix(env,hc,conf);`);
  const Q=G.program('ssr',base.srcV,f,base.defs);Q.own=true;G.finish(Q);Q.pan=PAN;Q.base=base;if(P.pan)gl.deleteProgram(P.p);R.P.ssr=Q;};
SH.before=()=>{const v=K.props.find(p=>p.panV),U=R.U;if(v){mirrors();Object.assign(U,v.u);U.uPanV=[v.panV[0]-RO[0],v.panV[1]-RO[1],v.panV[2]-RO[2],v.panV[3]];U.uPanSkyP=[U.uSkyOn||0,U.uSkyGain??1,U.uSkyTurn||0];}else U.uPanV=[0,0,0,0];if(R.po&&R.po.ssrTex)R.po.ssrTex.uPanSky=K.skyTex;};
if(!SH.wrapped){SH.wrapped=true;const r0=R.render;R.render=function(S){SH.before();return r0.call(this,S);};}
return 'pan: '+N.length+' notes';
})()
