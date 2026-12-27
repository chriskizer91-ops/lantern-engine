/* ==== THE LIVING AIR ====
   Birds, drifting seeds, mist, snow. Loaded after kit.js and slow.js, hung on the game from outside like they are.
   Everything is worked out from K.s, the shot's own clock, and a seed: nothing remembers or counts steps, so two runs
   give the same picture, slow motion slows the birds too, and the 24 moments of the slow camera are 24 true moments.
   K.begin switches all of it off. Ask for things in the shot's init, or in each: asking again only changes the numbers.
   Every number that says how much (k, col, sun ...) may be a function of (T,s).

   K.birds('id',{path:s=>[x,y,z],   where the first bird is (y is height above sea, not above the ground). Must work for
                                    any s, also before the shot begins: the last bird flies where the first one was
       n:14, spread:14,             how many; half the width of the flock in metres
       size:2.1, kind:'crane',      from wing tip to wing tip in metres; 'crane' (neck and legs) or 'goose' (1.6)
       flap:1.6, glide:.4,          wing beats a second; how much of the time the wings are held still
       wave:7,                      seconds from one glide to the next; it runs through the flock from front to back
       vee:.55,                     0 a loose cloud, 1 a clean V
       float:.5,                    metres each bird wanders from its place
       col:[.17,.165,.16],          the colour of the feathers. .17 is a dark shape against a bright sky, .6 a white bird
       glow:1,                      sunlight through the feathers when the sun is behind them
       mirror:0,                    see below
       seed:1, k:1})                k 0 hides them. K.birdAt('id',i) gives [x,y,z] of one, for a lens or a camera
     Water: the game mirrors by looking along the ray in the picture itself, so birds that are in the picture and within
     260 m of the water are mirrored without doing anything. mirror:1.36 (the water's height) draws the mirrored flock on
     its own instead, at any distance, also when the birds themselves are above the edge of the picture.

   K.motes({n:600, box:[24,8,24],   seeds and pollen in a low sun. The box is [long, high, wide] metres round the camera
       ahead:7, yaw:0,              how far in front of the lens its middle is; which way its long side lies (kit yaw)
       size:.004, k:1,              half a seed's width in metres; how bright
       drift:[.35,.05,.12],         metres a second
       col:[1,.9,.72], near:1.3,    none nearer to the lens than this (a long lens wants 4 or more: near ones turn to discs)
       id:'a'})                     they are bright only towards the sun, and only where the sun really shines
   K.snowfall({n:900, box:[26,12,26], ahead:8, yaw:0, size:.007, k:1, wind:[.7,-.85,.25], col:[1,1,1],
       veil:[{x,z,r,h,k}]})         a few large slow flakes; veil is handed to K.spindrift

   K.mist([{x,z, y,                 the middle; y is the level it lies on (left out: the water there, or the ground)
       r:60 or [long,wide], rot:0,  how far it reaches in metres; which way its long side lies (kit yaw)
       h:2.2,                       how thick, in metres; its top is uneven, from a third to one and a half times this
       deep:h*1.5,                  how far down it still fills hollows below its level
       k:.05,                       how dense, looking straight down through it. With the lens inside it: .02 a breath, .05 you
                                    half see the far bank, .12 it is gone. Seen from high above: .35 a white sea
       drift:[.4,.1], size:r*.28,   metres a second; the size of its wisps in metres
       hug:false,                   true: it follows the lie of the land and fills the hollows (then y lifts it above that)
       sun:1, amb:1, lamps:1, col:[1,1,1], near:3, mirror:1, steps}])   steps: looks along each line; left out, 8 of them in
                                    each of 24 moments (within 1% of the true sum, no grain)
     Real thickness, not cards: every dot of the picture adds up the air between the lens and whatever stands behind,
     so it closes softly round reeds, wheels and banks and has no edges. near: clear air this close to the lens.
   K.spindrift([{x,z, r:40, h:.7, k:.2, wind:[7,2], size:9, len:5, ...as mist}])
     snow blown low over the ground: thin, in long threads along the wind, and off the far side of a ridge as a banner. */
(()=>{
const {add,sub,dot,cross,nrm,cl,ss,mix}=K,G=R.G,S3=SL3.GLSL,TAU2=Math.PI*2,N=K.nat={birds:new Map(),motes:new Map(),snow:new Map(),mist:[],veil:[],land:new Map()};
const val=v=>typeof v==='function'?v(K.T,K.s):v,fr=x=>x-Math.floor(x);
/* its own dice: the game's stay as they are */
const dice=a=>()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};

/* ---------- birds: where each one is ---------- */
/* places in the flock: b metres behind the first, z to the right, u up */
const seats=(n,sp,vee,seed,gap)=>{const r=dice(seed*7919+13),A=[],m=Math.max(1,Math.ceil((n-1)/2));
  for(let i=0;i<n;i++){let best=null,bd=-1;for(let c=0;c<24;c++){const a=r()*TAU2,q=Math.sqrt(r()),p=[sp*(1.15+1.15*q*Math.cos(a)),sp*q*Math.sin(a),sp*.22*(r()-.5)];let d=1e9;for(const o of A)d=Math.min(d,Math.hypot(p[0]-o.c[0],p[1]-o.c[1],1.5*(p[2]-o.c[2])));if(d>bd){bd=d;best=p;}}
    const k=Math.ceil(i/2),g=i%2?1:-1,V=[k/m*sp*1.5+(r()-.5)*sp*.10,g*k/m*sp+(r()-.5)*sp*.07,(r()-.5)*sp*.06],f=()=>r()*TAU2;
    A.push({c:best,b:Math.max(0,mix(best[0],V[0],vee)),z:mix(best[1],V[1],vee),u:mix(best[2],V[2],vee),ph:r(),f:1+(r()-.5)*.12,g:r(),sc:.92+.16*r(),sh:.85+.3*r(),w:[.23+.2*r(),.51+.3*r(),.19+.2*r(),.47+.3*r(),.15+.15*r()],p:[f(),f(),f(),f(),f()]});}
  /* nobody flies in anybody's wings */
  for(let t=0;t<60;t++)for(let i=0;i<n;i++)for(let j=0;j<i;j++){const a=A[i],b=A[j],d=[a.b-b.b,a.z-b.z,a.u-b.u],l=Math.hypot(...d)||1;if(l<gap){const k=(gap-l)/l*.5;a.b+=d[0]*k;a.z+=d[1]*k;a.u+=d[2]*k;b.b-=d[0]*k;b.z-=d[1]*k;b.u-=d[2]*k;}}
  const b0=Math.min(...A.map(a=>a.b));for(const a of A)a.b-=b0;return A;};
/* every bird at the clock s: 12 numbers each: x y z, forward, lean, wing phase, how hard it beats, size, shade */
const flock=(q,s)=>{const n=q.A.length,o=q.at||(q.at=new Float64Array(n*12)),h=.25,Y=(a,b)=>Math.atan2(a[2]-b[2],b[0]-a[0]),P=q.path,a0=P(s-h),b0=P(s+h),v=Math.max(.5,Math.hypot(b0[0]-a0[0],b0[1]-a0[1],b0[2]-a0[2])/(2*h)),fl=q.float??cl(q.spread*.04,.2,1.2),
    gl=val(q.glide),th=.5-.5*Math.cos(Math.PI*cl(gl)),fp=q.flap;
  for(let i=0;i<n;i++){const c=q.A[i],j=i*12,W=k=>Math.sin(s*c.w[k]+c.p[k]),t=s-(c.b+fl*.8*W(4))/v,A=P(t-h),C=P(t),B=P(t+h),d=[(B[0]-A[0])/(2*h),(B[1]-A[1])/(2*h),(B[2]-A[2])/(2*h)],vh=Math.hypot(d[0],d[2]);
    const fx=vh>.05?d[0]/vh:1,fz=vh>.05?d[2]/vh:0,yr=vh>.05?K.wrap(Y(C,B)-Y(A,C))/h:0,z=c.z+fl*(W(0)+.45*W(1)),u=c.u+fl*.55*(W(2)+.4*W(3)),py=cl(d[1]/Math.max(vh,.5),-.7,.7),pl=Math.hypot(1,py);
    o[j]=C[0]-fz*z;o[j+1]=C[1]+u;o[j+2]=C[2]+fx*z;o[j+3]=fx/pl;o[j+4]=py/pl;o[j+5]=fz/pl;
    o[j+6]=cl(-Math.atan(vh*yr/9.81)*.9,-.6,.6)+.07*Math.cos(s*c.w[0]+c.p[0]);
    /* the beat: slower going down than coming up; the glide passes through the flock from front to back */
    const p=fr(fp*c.f*s+c.ph*.22-c.b*.045),g=.5+.5*Math.sin(TAU2*(s/q.wave-c.b/(q.spread*3.2)+c.g*.12));
    o[j+7]=TAU2*p+.4*Math.cos(TAU2*p)-.4;o[j+8]=gl<=0?1:gl>=1?0:ss(th-.17,th+.17,g);o[j+9]=q.size*c.sc;o[j+10]=c.sh;o[j+11]=0;}
  return o;};
K.birds=(id,o)=>{let q=N.birds.get(id);if(!q)N.birds.set(id,q={n:14,spread:14,size:o.kind==='goose'?1.6:2.1,kind:'crane',flap:1.6,glide:.4,wave:7,vee:.55,col:[.17,.165,.16],glow:1,mirror:0,seed:1,k:1});Object.assign(q,o);
  const key=[q.n,q.spread,q.vee,q.seed,q.size].join();if(q.key!==key){q.key=key;q.A=seats(q.n|0,q.spread,q.vee,q.seed,q.size*1.7);q.at=null;q.pv=null;}return q;};
K.birdAt=(id,i=0,s=K.s)=>{const q=N.birds.get(id);if(!q)return null;const o=flock(q,s);return [o[i*12],o[i*12+1],o[i*12+2]];};
N.flock=flock;

/* ---------- a bird's body and wings. One wing-span is 1; x ahead, y up, z right ---------- */
/* along the wing: how far out (0 shoulder, 1 tip), its front edge, how deep it is from front to back */
const WINGS={crane:[[0,.055,.150],[.12,.062,.158],[.28,.080,.160],[.42,.086,.156],[.56,.079,.148],[.70,.060,.136],[.82,.034,.118],[.92,.004,.098],[.97,-.010,.078],[1,-.034,.030]],
             goose:[[0,.050,.135],[.12,.058,.142],[.28,.076,.142],[.42,.082,.136],[.56,.074,.124],[.70,.050,.106],[.82,.018,.084],[.92,-.016,.056],[1,-.052,.016]]};
/* from the bill to the tail: x, y, half its height, half its width, how light */
const BODY={crane:[[.375,.018,.0010,.0010,.45],[.330,.020,.0045,.0040,.45],[.310,.023,.0100,.0085,.9],[.288,.024,.0108,.0095,1],[.265,.021,.0068,.0062,.8],[.205,.013,.0058,.0054,.7],[.155,.005,.0080,.0076,.8],[.110,.000,.0215,.0200,1],[.055,-.004,.0370,.0340,1],[0,-.005,.0420,.0385,1],[-.055,-.003,.0360,.0330,1],[-.105,.001,.0230,.0250,.9],[-.150,.004,.0100,.0290,.6],[-.195,.005,.0015,.0310,.45]],
            goose:[[.305,.014,.0015,.0015,.12],[.275,.017,.0110,.0090,.12],[.252,.020,.0150,.0120,.16],[.228,.018,.0108,.0100,.12],[.185,.011,.0100,.0095,.12],[.145,.004,.0160,.0155,.3],[.100,-.002,.0380,.0360,1.2],[.040,-.006,.0530,.0500,1.1],[-.030,-.006,.0530,.0490,1],[-.095,-.001,.0390,.0370,1.2],[-.140,.003,.0190,.0300,1.5],[-.180,.005,.0050,.0320,.4],[-.205,.005,.0010,.0250,.2]]};
const V4=[[0,0,0],[.3,1,-.55],[.7,.6,-.3],[1,0,0]];   /* back from the front edge; the upper and the under side */
N.mesh=kind=>{const W=WINGS[kind]||WINGS.crane,B=BODY[kind]||BODY.crane,v=[],ix=[],put=(...a)=>{v.push(...a);return v.length/8-1;},SD=8,quad=(a,b,c,d)=>ix.push(a,b,c,a,c,d);
  const tube=(P,sd)=>{let last=null;P.forEach((p,i)=>{const a=P[Math.max(0,i-1)],b=P[Math.min(P.length-1,i+1)],sl=((b[2]+b[3])-(a[2]+a[3]))/2/((a[0]-b[0])||1),row=[];for(let k=0;k<=sd;k++){const t=k/sd*TAU2,c=Math.cos(t),s=Math.sin(t),n=nrm([sl,c/Math.max(p[2],1e-3),s/Math.max(p[3],1e-3)].map((q,i)=>i?q*Math.min(p[2],p[3]):q));row.push(put(p[0],p[1]+c*p[2],(p[5]||0)+s*p[3],0,n[0],n[1],n[2],p[4]));}
    if(last)for(let k=0;k<sd;k++)quad(last[k],last[k+1],row[k+1],row[k]);last=row;});};
  tube(B,SD);if(kind!=='goose')for(const z of [-.009,.009])tube([[-.09,-.010,.004,.004,.3,z],[-.20,-.006,.0034,.0034,.25,z],[-.285,-.004,.003,.003,.25,z],[-.320,-.006,.001,.0045,.25,z]],4);
  for(const side of [-1,1])for(const top of [1,-1]){let last=null;for(const [u,f,c] of W){const th=.017*(1-.85*u),row=V4.map(([b,t,d])=>put(f-b*c,u,(top>0?t:d)*th,side,top,b,mix(1,kind==='goose'?.55:.34,Math.max(ss(.52,.80,u),.85*ss(.5,.85,b))),1));if(last)for(let k=0;k<3;k++)quad(last[k],last[k+1],row[k+1],row[k]);last=row;}}
  return {v:new Float32Array(v),ix:new Uint16Array(ix)};};

/* the shader's half of it: the wing is walked out from the shoulder, the outer part always a little behind the inner */
const BIRD_VS=`
layout(location=0) in vec4 aP;layout(location=1) in vec4 aQ;layout(location=2) in vec4 iA;layout(location=3) in vec4 iB;layout(location=4) in vec4 iC;layout(location=5) in vec4 iD;
uniform vec2 nSwing;uniform float nWater;uniform int nPass;
out vec3 vP;out vec3 vN;out vec4 vA;out vec4 vB;out vec3 vW;out vec2 vS;
vec3 bird(float ph,float E,out vec3 n){
  float c=cos(ph),s=sin(ph),bob=-.016*E*cos(ph-.6);
  if(aP.w==0.){n=aQ.xyz;return aP.xyz+vec3(0.,bob,0.);}
  float u=aP.y,f=max(-s,0.);f*=f*E;
  float a1=.09+nSwing.x*E*c,a2=.02+nSwing.y*E*cos(ph-.85),du=u/8.;vec2 p=vec2(0.);
  for(int i=0;i<8;i++){float x=(float(i)+.5)*du,a=mix(a1,a2,smoothstep(.26,.62,x))+.20*x*x*x;p+=vec2(cos(a),sin(a))*du;}
  p*=.47*(1.-.09*f);
  float a=mix(a1,a2,smoothstep(.26,.62,u))+.20*u*u*u,inc=.07-.30*E*s*u,x=aP.x-.09*f*smoothstep(.25,1.,u);
  n=normalize(vec3(-inc,cos(a),-sin(a)*aP.w));
  vec3 q=vec3(x,.014+bob+p.y+x*inc,aP.w*(.030+p.x))+n*aP.z;n*=aQ.x;return q;}
vec3 put(vec3 q,vec3 F,float roll){vec3 R=normalize(cross(F,vec3(0.,1.,0.))),U=cross(R,F);float c=cos(roll),s=sin(roll);return F*q.x+(U*c+R*s)*q.y+(R*c-U*s)*q.z;}
void main(){vec3 n,m;vec3 q=bird(iA.w,iC.w,n),w=iA.xyz+put(q,iB.xyz,iB.w)*iD.x,b=iA.xyz-iC.xyz+put(bird(iA.w-iD.y,iC.w,m),iB.xyz,iB.w)*iD.x;
  vN=put(n,iB.xyz,iB.w);vP=w;vW=vec3(aP.y,aQ.y,abs(aP.w));vS=vec2(aP.w==0.?aQ.w:aQ.z,iD.z);
  if(nPass==2)w.y=2.*nWater-w.y;vA=uVPnj*vec4(w,1.);vB=uPrevVP*vec4(b,1.);gl_Position=uVP*vec4(w,1.);}`;
const BIRD_FS=`
in vec3 vP;in vec3 vN;in vec4 vA;in vec4 vB;in vec3 vW;in vec2 vS;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;layout(location=2) out vec4 o2;
uniform vec3 uFogAmb;uniform vec3 nCol;uniform float nGlow;uniform float nWater;uniform int nPass;
void main(){float fw=fwidth(vW.y*5.);if(vW.z>.5&&vW.x>.70&&fw<.6){float g=fract(vW.y*5.);if(g>1.-.55*smoothstep(.70,1.,vW.x)&&vW.y<.97)discard;}   /* the fingers at the wing tip */
  vec3 e=uCam;if(nPass==2)e.y=2.*nWater-e.y;vec3 r=vP-e;float D=length(r);r/=D;vec3 n=normalize(vN);if(dot(n,r)>0.)n=-n;
  float l=dot(n,uSunDir),b=pow(max(dot(r,uSunDir),0.),6.);
  vec3 c=nCol*vS.x*vS.y*(mix(uAmbDn,uAmbUp,n.y*.5+.5)+uSunCol*max(l,0.)/PI);
  c+=uSunCol*mix(vec3(1.),nCol/max(max(nCol.r,nCol.g),max(nCol.b,.01)),.6)*nGlow*vW.z*(.30+.70*vS.x)*(.018*max(-l,0.)+.030*b);
  float f=1.-exp(-uFogDen*exp(-max(vP.y,0.)*uFogFall)*max(D-(nPass==2?0.:160.),0.));c=mix(c,uSkyHor*.75+uFogAmb*.5,f);
  o0=vec4(c,nPass==0?min(vA.w,59000.):1.);o1=nPass==0?vec4(octEnc(n),.05,0.):vec4(0.);o2=nPass==0?vec4((vA.xy/vA.w-vB.xy/vB.w)*.5,0.,0.):vec4(0.);}`;
/* the mirrored flock was drawn on its own, as flat water would show it; here the ripples bend it and it takes the place
   of the sky the game had put in the water */
const POOL_FS=`
in vec2 vT;out vec4 o;uniform highp sampler2D uDepth;uniform highp sampler2D uNrm;uniform highp sampler2D uSSR;uniform highp sampler2D uFog;uniform highp sampler2D nFlock;uniform vec2 nPool;
void main(){float d=texture(uDepth,vT).r;vec4 g=texture(uNrm,vT);if(d>=1.||g.w<=.004||g.z>.40)discard;
  vec4 q=uInvVP*vec4(vT*2.-1.,d*2.-1.,1.);vec3 P=q.xyz/q.w,n=octDec(g.xy);if(abs(P.y-nPool.x)>.6||n.y<.8)discard;
  vec3 r=normalize(P-uCam);vec4 b=vec4(0.);
  for(int i=0;i<3;i++){vec3 m=normalize(mix(vec3(0.,1.,0.),n,.7+.3*float(i))),R=reflect(r,m);vec4 c=uVP*vec4(P+vec3(R.x,-max(R.y,.001),R.z)*nPool.y,1.);if(c.w<=0.)continue;vec2 t=c.xy/c.w*.5+.5;if(any(lessThan(t,vec2(0.)))||any(greaterThan(t,vec2(1.))))continue;b+=texture(nFlock,t)/3.;}
  if(b.a<.003)discard;o=vec4((b.rgb-texture(uSSR,vT).rgb*b.a)*g.w*texture(uFog,vT).a,0.);}`;

/* ---------- seeds and flakes: points that lie still in the air of the place; only the box round the camera moves ---------- */
const PH=`float hg(float c,float g){float g2=g*g;return (1.-g2)/(4.*PI*pow(1.+g2-2.*g*c,1.5));}
float csmVis(vec3 X){if(uCSMOn<=0.)return 1.;for(int k=0;k<3;k++){vec4 q=uCSMM[k]*vec4(X,1.);vec3 p=q.xyz*.5+.5;if(all(greaterThan(p,vec3(.001)))&&all(lessThan(p,vec3(.999))))return csmTap(k,vec3(p.xy,p.z-.0004));}return 1.;}`;
const DOT_VS=PH+`
layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;
uniform vec3 nBox;uniform vec3 nOff;uniform vec3 nMid;uniform vec4 nTurn;uniform vec4 nWob;uniform vec4 nSize;uniform vec3 nTint;uniform vec4 nLight;uniform vec3 nRt;uniform vec3 nUp;
out vec2 vQ;out vec4 vC;out float vZ;out float vR;
void main(){vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;gl_Position=vec4(2.,2.,2.,1.);vQ=q;vC=vec4(0.);vZ=1.;vR=0.;
  float t=nWob.w;vec3 a=6.28319*iB.xyz,w=nWob.xyx*vec3(sin(t*nWob.z*(.7+iB.w)+a.x)+.4*sin(t*nWob.z*2.3+a.y),sin(t*nWob.z*(.5+.8*iB.z)+a.z),cos(t*nWob.z*(.6+iB.w)+a.y)+.4*sin(t*nWob.z*2.1+a.x));
  vec3 g=fract(iA.xyz+nOff+w/nBox)-.5,h=g*nBox,p=uCam+nMid+vec3(nTurn.x*h.x-nTurn.y*h.z,h.y,nTurn.y*h.x+nTurn.x*h.z);
  vec3 e=smoothstep(vec3(.5),vec3(.36),abs(g));vec4 c=uVP*vec4(p,1.);float z=c.w;if(z<.35)return;
  float px=uProj[1][1]*uRes.y*.5,r=nSize.x*(.6+.8*iA.w*iA.w+.4*iA.w)*px/z,coc=min(abs(1./z-nSize.w)*nSize.z,48.),R=sqrt(max(r*r,nSize.y*nSize.y)+coc*coc);
  vec3 d=p-uCam;d/=length(d);float cs=dot(d,uSunDir),sh=csmVis(p),tw=mix(1.,.30+1.1*pow(.5+.5*sin(t*nWob.z*(1.5+2.*iB.w)+a.y*3.),3.),nLight.w);
  vec3 L=nTint*(uSunCol*sh*(min(hg(cs,.76),1.4)*nLight.x+nLight.y)+mix(uAmbDn,uAmbUp,.62)*nLight.z)*tw;
  float k=min(1.,r*r/(R*R))*e.x*e.y*e.z*smoothstep(nTurn.z*.3,nTurn.z,z)*exp(-uFogDen*z);if(k<.0015)return;
  vC=vec4(L*k,k);vZ=z;vR=clamp(coc/max(r,nSize.y),0.,1.);gl_Position=uVP*vec4(p+(nRt*q.x+nUp*q.y)*R*z/px,1.);}`;
const DOT_FS=`
in vec2 vQ;in vec4 vC;in float vZ;in float vR;out vec4 o;uniform highp sampler2D uDepth;uniform vec2 nOut;uniform float nSolid;
void main(){float r=dot(vQ,vQ);if(r>=1.)discard;float d=texture(uDepth,gl_FragCoord.xy/nOut).r,z=2.*uNear*uFar/(uFar+uNear-(d*2.-1.)*(uFar-uNear));
  float a=mix((1.-r)*(1.-r)*1.35,.62*(1.-smoothstep(.72,1.,sqrt(r))),vR)*clamp((z-vZ)/.12,0.,1.);if(a<=0.)discard;o=vec4(vC.rgb*a,min(1.,vC.a*a)*nSolid);}`;

/* ---------- mist and blown snow: the air between the lens and what is behind it, added up ---------- */
const AIR_VS=`uniform vec4 nRect;out vec2 vT;void main(){vT=mix(nRect.xy,nRect.zw,vec2(gl_VertexID&1,gl_VertexID>>1));gl_Position=vec4(vT*2.-1.,0.,1.);}`;
const AIR_FS=PH+`
in vec2 vT;out vec4 o;uniform highp sampler2D uDepth;uniform highp sampler2D uNrm;uniform highp sampler2D nNoise;uniform highp sampler2D nLand;
uniform vec3 uFogAmb;uniform vec3 nC;uniform vec4 nE;uniform vec4 nH;uniform vec4 nD;uniform vec4 nM;uniform vec4 nG;uniform vec4 nY;uniform vec3 nTint;uniform vec3 nLit;uniform float nPx;uniform int nN;uniform int nKind;
float gR,gY;vec2 gA;
float nz(vec2 p,float l,int k){vec4 v=textureLod(nNoise,p,l);return k==0?v.r:k==1?v.g:v.b;}
float den(vec3 X,float lod){vec3 L=X-nC;vec2 q=vec2(nE.z*L.x+nE.w*L.z,nE.z*L.z-nE.w*L.x)*nE.xy;float e=1.-dot(q,q);if(e<=0.)return 0.;e=e*e*(3.-2.*e);
  float y=L.y;if(nKind>0){vec2 g=textureLod(nLand,L.xz*nY.z+.5,0.).rg;y-=nKind==1?g.x:g.y;}gY=y;
  vec2 a=vec2(dot(L.xz,nD.xy)*nD.w,dot(L.xz,vec2(-nD.y,nD.x)))*nD.z;mat2 m=mat2(.8,.6,-.6,.8);
  if(nKind==1){float g=smoothstep(.36,.66,nz(a*vec2(.9,.33)+nG.xy,lod,0)),s=nz(a*vec2(1.9,2.9)+nM.zw,lod+1.4,1),t=nz(a+nM.xy,lod,2),hh=nH.x*(.35+1.3*s);
    return e*g*smoothstep(.40,.95,t*.68+s*.44)*(y>0.?exp(-y/hh):exp(y/(1.3*nH.x)));}
  a+=vec2(.35,.22)*y*nD.z;gA=a;float n=nz(a+nM.xy,lod,0);gR=n;n=n*.66+nz(m*a*2.7+nM.zw,lod+1.4,1)*.34;
  float hh=nH.x*(.30+1.35*n),v=y<0.?1.:exp(-y*y/(hh*hh));return e*v*smoothstep(.24,.74,n+.26*e-.10);}
void main(){float d=texture(uDepth,vT).r;vec4 h4=uInvVP*vec4(vT*2.-1.,min(d,.999999)*2.-1.,1.);vec3 P=h4.xyz/h4.w,rd=P-uCam;float tS=length(rd);rd/=tS;if(d>=1.)tS=1e9;
  /* in and out of the round wall, and of the floor and the lid */
  vec3 O=uCam-nC;vec2 oq=vec2(nE.z*O.x+nE.w*O.z,nE.z*O.z-nE.w*O.x)*nE.xy,dq=vec2(nE.z*rd.x+nE.w*rd.z,nE.z*rd.z-nE.w*rd.x)*nE.xy;
  float A=max(dot(dq,dq),1e-12),B=dot(oq,dq),C=dot(oq,oq)-1.,q=B*B-A*C;if(q<=0.)discard;q=sqrt(q);float t0=(-B-q)/A,t1=(-B+q)/A;
  float dy=abs(rd.y)<1e-5?1e-5:rd.y,ya=(nY.x-O.y)/dy,yb=(nY.y-O.y)/dy;t0=max(max(t0,min(ya,yb)),.02);
  /* over still water the same mist is seen a second time, upside down */
  float w=0.;if(nY.w>0.&&d<1.&&rd.y<0.){vec4 g=texture(uNrm,vT);if(g.w>.004&&g.z<.40&&abs(P.y-nC.y)<nY.w&&octDec(g.xy).y>.8)w=min(g.w*1.15,1.);}
  t1=w>0.?min(t1,tS+(nY.y+nC.y-P.y)/max(-rd.y,1e-3)):min(min(t1,max(ya,yb)),tS);if(t1<=t0)discard;
  float len=t1-t0,pw=1.+clamp(1.-t0/(.35*len),0.,1.),j=ign(gl_FragCoord.xy,uFrame),cs=dot(rd,uSunDir),ph=min(hg(cs,.55)*.83+hg(cs,-.2)*.17,.42);bool back=nKind==1&&d<1.&&t1>=tS-.01;
  vec3 hF=uHL[2].xyz,hR=uHL[3].xyz,hU=cross(hR,hF),hP=(uHL[0].xyz+uHL[1].xyz)*.5,S=vec3(0.),am=uFogAmb*.6+uSkyHor*.22+uAmbUp*.25;float T=1.,Tb=1.,tm=0.,wt=0.;
  for(int i=0;i<64;i++){if(i>=nN)break;float f=(float(i)+j)/float(nN),t,dt;
    if(back){t=t1-len*pow(1.-f,2.2);dt=len*2.2*pow(1.-f,1.2)/float(nN);}else{t=t0+len*pow(f,pw);dt=len*pw*pow(max(f,1e-4),pw-1.)/float(nN);}
    vec3 X=uCam+rd*t;bool un=t>tS;if(un)X.y=2.*P.y-X.y;float lod=max(0.,log2(t*nPx*256.*nD.z));
    float r=den(X,lod)*smoothstep(nH.z*.3,nH.z,t);if(r<.002)continue;
    float rel=nKind==1?1.:clamp(1.+1.7*(gR-nz(gA+nG.zw+nM.xy,lod,0)),.40,1.75),top=clamp(gY/nH.x*.9+.30,0.,1.);
    vec3 Li=am*nLit.y*(.72+.28*top)+uSunCol*nLit.x*csmVis(X)*rel*(.55+.45*top)*(ph+.035);
    if(uHL[0].w>0.&&nLit.z>0.){vec3 v=hP-X;float d2=dot(v,v);if(d2<uHL[4].w*uHL[4].w){vec3 l=v*inversesqrt(d2);float b=beam(-l,hF,hR,hU,uHL[1].w);if(b>0.)Li+=uHL[4].rgb*b*falloff(max(d2,4.),uHL[4].w)*hg(dot(rd,l),.45)*.12*nLit.z*uHL[0].w;}}
    float x=r*nH.y*dt,k=1.-exp(-x);float g=k*T*(un?Tb*w:1.);S+=Li*g;tm+=t*g;wt+=g;if(un)Tb*=1.-k;else T*=1.-k;
    if(T<.006)break;}
  float a=1.-T*(1.-w+w*Tb);if(a<.0008)discard;
  float hz=exp(-uFogDen*1.2*min(tm/max(wt,1e-4),400.));S=S*nTint*hz+(am+uSunCol*ph)*(1.-hz)*a;
  if(any(isnan(S))||any(isinf(S)))discard;o=vec4(S,a);}`;

/* ---------- what is made once ---------- */
/* a square of cloudy numbers that joins up with itself: red soft, green finer, blue threads, alpha broad */
N.noise=(n=256)=>{const F=(cells,oct,seed,ridge)=>{const o=new Float32Array(n*n);let amp=1;for(let k=0;k<oct;k++,cells*=2,amp*=.52){const r=dice(seed*101+k*17+5),V=new Float32Array(cells*cells).map(()=>r());for(let y=0;y<n;y++){const fy=y/n*cells,j=Math.floor(fy),v=K.s5(fy-j),a=j%cells*cells,b=(j+1)%cells*cells;for(let x=0;x<n;x++){const fx=x/n*cells,i=Math.floor(fx),u=K.s5(fx-i),p=i%cells,q=(i+1)%cells,w=(V[a+p]*(1-u)+V[a+q]*u)*(1-v)+(V[b+p]*(1-u)+V[b+q]*u)*v;o[y*n+x]+=amp*(ridge?1-Math.abs(2*w-1):w);}}}
    let m=0,s=0;for(const v of o)m+=v;m/=o.length;for(const v of o)s+=(v-m)**2;s=Math.sqrt(s/o.length);return o.map(v=>cl(.5+(v-m)/s*.2));};
  const C=[F(4,5,1),F(6,5,2),F(8,4,3,true),F(3,2,4)],d=new Uint8Array(n*n*4);for(let i=0;i<n*n;i++)for(let c=0;c<4;c++)d[i*4+c]=Math.round(C[c][i]*255);return d;};
/* the lie of the land under a patch: red, where blown snow flies (it leaves a crest straight on and sinks slowly);
   green, the ground with its bumps smoothed away. Heights above the ground in the middle */
N.lie=(x,z,r,wind,n=96)=>{const c=2*r/n,H=new Float32Array(n*n),y0=K.gy(x,z);let lo=1e9,hi=-1e9;for(let j=0;j<n;j++)for(let i=0;i<n;i++){const h=H[j*n+i]=K.gy(x-r+(i+.5)*c,z-r+(j+.5)*c)-y0;lo=Math.min(lo,h);hi=Math.max(hi,h);}
  const l=Math.hypot(wind[0],wind[1])||1,ux=wind[0]/l,uz=wind[1]/l,at=(i,j)=>{i=cl(i,0,n-1.001);j=cl(j,0,n-1.001);const a=i|0,b=j|0,u=i-a,v=j-b,k=b*n+a;return (H[k]*(1-u)+H[k+1]*u)*(1-v)+(H[k+n]*(1-u)+H[k+n+1]*u)*v;};
  let D=new Float32Array(n*n);for(let j=0;j<n;j++)for(let i=0;i<n;i++){let m=H[j*n+i];for(let k=1;k<=20;k++)m=Math.max(m,at(i-ux*k,j-uz*k)-k*c*.17);D[j*n+i]=m;}
  const soft=(A,t)=>{for(;t>0;t--){const B=new Float32Array(n*n);for(let j=0;j<n;j++)for(let i=0;i<n;i++){let s=0;for(let b=-1;b<2;b++)for(let a=-1;a<2;a++)s+=A[cl(j+b,0,n-1)*n+cl(i+a,0,n-1)];B[j*n+i]=s/9;}A=B;}return A;};
  D=soft(D,2);const M=soft(H,24),d=new Float32Array(n*n*2);for(let i=0;i<n*n;i++){d[i*2]=Math.max(D[i],H[i]);d[i*2+1]=M[i];}return {n,y0,lo,hi,d};};
const plain=()=>{gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);};
const landOf=q=>{const r=Math.max(q.rx,q.rz)*1.02,w=q.drift,key=[q.x,q.z,r,w[0],w[1]].join();let L=N.land.get(key);if(!L){L=N.lie(q.x,q.z,r,w);L.r=r;plain();L.t=G.texture(L.n,L.n,'rg32f',{filter:G.ext.flt?'linear':'nearest',data:L.d});L.d=null;if(N.land.size>15){const k=N.land.keys().next().value;G.del(N.land.get(k).t);N.land.delete(k);}N.land.set(key,L);}return L;};
const vao=(at,data,ix)=>{const m={vao:gl.createVertexArray(),vb:gl.createBuffer(),n:ix?ix.length:0};gl.bindVertexArray(m.vao);gl.bindBuffer(gl.ARRAY_BUFFER,m.vb);gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);at(m);if(ix){gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ix,gl.STATIC_DRAW);}gl.bindVertexArray(null);return m;};
const atr=(l,st,off,div)=>{gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,4,gl.FLOAT,false,st,off);gl.vertexAttribDivisor(l,div);};
const birdM=k=>N['m_'+k]||(N['m_'+k]=(()=>{const g=N.mesh(k);return vao(m=>{atr(0,32,0,0);atr(1,32,16,0);m.ib=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,m.ib);for(let i=0;i<4;i++)atr(2+i,64,i*16,1);},g.v,g.ix);})());
const MAXD=4096;N.dots=()=>{const r=dice(4711),d=new Float32Array(MAXD*8);for(let i=0;i<d.length;i++)d[i]=r();return d;};
const dotM=()=>N.dm||(N.dm=vao(()=>{atr(0,32,0,1);atr(1,32,16,1);},N.dots()));
const noiseT=()=>{if(!N.nt){plain();N.nt=G.texture(256,256,'rgba8',{wrap:'repeat',mips:true,data:N.noise()});}return N.nt;};
/* (NOISE in front of PACK everywhere: with the evening patches PACK has the stars in it, and they are made of noise) */
N.src={bird:[S3.FRAME+S3.NOISE+S3.PACK+BIRD_VS,S3.FRAME+S3.NOISE+S3.PACK+BIRD_FS],pool:[SL3.FS_VS,S3.FRAME+S3.NOISE+S3.PACK+POOL_FS],dot:[S3.FRAME+S3.NOISE+S3.LIGHTING+DOT_VS,S3.FRAME+DOT_FS],air:[AIR_VS,S3.FRAME+S3.NOISE+S3.PACK+S3.LIGHTING+AIR_FS]};
const prog=k=>N['p_'+k]||(N['p_'+k]=G.program('nature '+k,N.src[k][0],N.src[k][1],{NOTOWN:1}));

/* ---------- drawing ---------- */
const birdsNow=q=>{const n=q.A.length;if(q.pT===K.T&&q.pv)return n;const o=flock(q,K.s),B=q.buf&&q.buf.length===n*16?q.buf:(q.buf=new Float32Array(n*16));
  /* how far each has come since the moment before, for the streak it draws */
  const same=q.pv&&q.pT!==undefined&&K.T>q.pT&&K.T-q.pT<.1,V=q.pv||(q.pv=new Float64Array(n*4));
  for(let i=0;i<n;i++){const j=i*12,b=i*16,v=i*4;B[b]=o[j]-RO[0];B[b+1]=o[j+1]-RO[1];B[b+2]=o[j+2]-RO[2];B[b+3]=o[j+7];B[b+4]=o[j+3];B[b+5]=o[j+4];B[b+6]=o[j+5];B[b+7]=o[j+6];
    for(let k=0;k<3;k++)B[b+8+k]=same?o[j+k]-V[v+k]:0;B[b+11]=o[j+8];B[b+12]=o[j+9];B[b+13]=same?K.wrap(o[j+7]-V[v+3]):0;B[b+14]=o[j+10];B[b+15]=0;V[v]=o[j];V[v+1]=o[j+1];V[v+2]=o[j+2];V[v+3]=o[j+7];}
  q.pT=K.T;return n;};
/* pass 0 solid, with its distance; 1 as light only; 2 the mirrored flock */
const drawBirds=(q,U,pass)=>{const n=birdsNow(q),m=birdM(q.kind),P=G.use(prog('bird'));G.set(P,U);G.uni(P,'nSwing',q.swing||(q.kind==='goose'?[.46,.70]:[.40,.62]));G.uni(P,'nWater',val(q.mirror)||0);G.uni(P,'nPass',pass);G.uni(P,'nCol',val(q.col));G.uni(P,'nGlow',val(q.glow));
  gl.bindVertexArray(m.vao);gl.bindBuffer(gl.ARRAY_BUFFER,m.ib);gl.bufferData(gl.ARRAY_BUFFER,q.buf,gl.DYNAMIC_DRAW);gl.drawElementsInstanced(gl.TRIANGLES,m.n,gl.UNSIGNED_SHORT,0,n);gl.bindVertexArray(null);};
const seen=q=>q.path&&q.A.length&&val(q.k)>0;
N.opaque=U=>{for(const q of N.birds.values())if(seen(q)&&!val(q.mirror)){gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);drawBirds(q,U,0);}};
N.glass=U=>{for(const q of N.birds.values())if(seen(q)&&val(q.mirror)){gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);drawBirds(q,U,1);}};
const pool=(r,U,L)=>{if(!N.ft||N.ft.w!==r.W||N.ft.h!==r.H){if(N.ft){G.del(N.ft);G.delTarget(N.fb);}N.ft=G.texture(r.W,r.H,'rgba16f');N.fb=G.target([N.ft]);}
  for(const q of L){G.bind(N.fb);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.disable(gl.BLEND);drawBirds(q,U,2);G.bind(r.mbFB);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
    let D=0;for(let i=0;i<q.A.length;i++)D+=Math.hypot(q.buf[i*16]-U.uCam[0],q.buf[i*16+1]-U.uCam[1],q.buf[i*16+2]-U.uCam[2])/q.A.length;
    const P=G.use(prog('pool'));G.set(P,U);G.uni(P,'nPool',[val(q.mirror),D]);G.tex(P,{uDepth:r.dT,uNrm:r.nT,uSSR:r.ssrT,uFog:r.fogT,nFlock:N.ft});G.fullscreen();const z=noiseT();G.tex(P,{uDepth:z,uNrm:z,uSSR:z,uFog:z,nFlock:z});}};
/* the part of the picture a patch can be in, 0..1; null: none of it */
N.rect=(M,c,rx,rz,cs,sn,y0,y1)=>{let a=1,b=1,u=0,v=0;for(let i=0;i<8;i++){const p=(i&1?1:-1)*rx,q=(i&2?1:-1)*rz,X=c[0]+cs*p-sn*q,Z=c[2]+sn*p+cs*q,Y=c[1]+(i&4?y1:y0),w=M[3]*X+M[7]*Y+M[11]*Z+M[15];if(w<.3)return N.behind(M,c,rx,rz,cs,sn,y0,y1)?null:[0,0,1,1];
    const x=(M[0]*X+M[4]*Y+M[8]*Z+M[12])/w*.5+.5,y=(M[1]*X+M[5]*Y+M[9]*Z+M[13])/w*.5+.5;a=Math.min(a,x);b=Math.min(b,y);u=Math.max(u,x);v=Math.max(v,y);}
  a=cl(a);b=cl(b);u=cl(u);v=cl(v);return u-a<1e-5||v-b<1e-5?null:[a,b,u,v];};
N.behind=(M,c,rx,rz,cs,sn,y0,y1)=>{for(let i=0;i<8;i++){const p=(i&1?1:-1)*rx,q=(i&2?1:-1)*rz;if(M[3]*(c[0]+cs*p-sn*q)+M[7]*(c[1]+(i&4?y1:y0))+M[11]*(c[2]+sn*p+cs*q)+M[15]>=.3)return false;}return true;};
/* one patch, made ready: all its numbers for the clock s */
N.air=(q,kind)=>{const s=K.s,[rx,rz]=Array.isArray(q.r)?q.r:[q.r,q.r],dr=q.drift,w=Math.hypot(dr[0],dr[1]),dx=w>1e-4?dr[0]/w:1,dz=w>1e-4?dr[1]/w:0,size=q.size||(kind===1?9:Math.max(5,Math.min(rx,rz)*.28)),T=size*4.5,st=q.len||(kind===1?5:1.7),e=(q.seed||0)*.377+fr(q.x*.0137+q.z*.0091),
    a=-w*s/(st*T),f=(x,y,c)=>[.8*x-.6*y,.6*x+.8*y].map(v=>v*c),sd=SKY.sun,sl=Math.hypot(sd[0],sd[2])||1,so=.30*size,sx=sd[0]/sl*so,sz=sd[2]/sl*so;
  /* the second layer goes a little faster and slowly across, so the shapes change as they drift */
  const m=kind===1?[1.45*a*1.9,.004*s*2.9]:f(1.35*a+.0016*s,.0023*s,2.7);
  Object.assign(q,{rx,rz});return {rx,rz,cs:Math.cos(q.rot||0),sn:-Math.sin(q.rot||0),D:[dx,dz,1/T,1/st],M:[fr(a+e),fr(e*1.7),fr(m[0]+e*2.3),fr(m[1]+e*3.1)],G:[fr(a*.9*.7+e*1.3),fr(e*.7+.0011*s),(sx*dx+sz*dz)/(st*T),(-sx*dz+sz*dx)/T]};};
const drawAir=(r,U)=>{const L=[];for(const q of N.mist)L.push([q,q.hug?2:0]);for(const q of N.veil)L.push([q,1]);if(!L.length)return;const eye=[U.uCam[0]+RO[0],U.uCam[1],U.uCam[2]+RO[2]];
  for(const l of L)l[2]=Math.hypot(l[0].x-eye[0],l[0].z-eye[2]);L.sort((a,b)=>b[2]-a[2]);const P=G.use(prog('air')),slow=!!K.moment;
  for(const [q,kind] of L){const k=val(q.k);if(!(k>0))continue;const a=N.air(q,kind),h=val(q.h),g=kind?landOf(q):null;if(q.y0===undefined){const w=K.water(q.x,q.z);q.y0=w>-1e8?w:K.gy(q.x,q.z);}
    const y=g?g.y0+(q.y||0):q.y??q.y0,c=[q.x-RO[0],y-RO[1],q.z-RO[2]],lo=g?g.lo-(kind===1?.5:h):-(q.deep??h*1.5),hi=g?g.hi+h*(kind===1?6:3.4):h*3.4,W=N.rect(U.uVP,c,a.rx,a.rz,a.cs,a.sn,g?lo:lo-(q.mirror?hi:0),hi);if(!W)continue;
    G.use(P);G.set(P,U);G.uni(P,'nRect',W);G.uni(P,'nC',c);G.uni(P,'nE',[1/a.rx,1/a.rz,a.cs,a.sn]);G.uni(P,'nH',[h,k/h,Math.max(.02,q.near),0]);G.uni(P,'nD',a.D);G.uni(P,'nM',a.M);G.uni(P,'nG',a.G);G.uni(P,'nY',[lo,hi,g?1/(2*g.r):0,q.mirror&&!g?.6:0]);
    G.uni(P,'nTint',val(q.col));G.uni(P,'nLit',[val(q.sun),val(q.amb),val(q.lamps)]);G.uni(P,'nPx',2*Math.tan(r.fov/2)/r.H);G.uni(P,'nN',q.steps||(slow?cl(Math.ceil((kind===1?260:180)/K.moment.n),6,30):30));G.uni(P,'nKind',kind);
    G.tex(P,{uCSM0:r.csm[0],uCSM1:r.csm[1],uCSM2:r.csm[2],uHLSh:r.hlSh,uDepth:r.dT,uNrm:r.nT,nNoise:noiseT(),nLand:g?g.t:noiseT()});G.procedural(4,1,gl.TRIANGLE_STRIP);}
  G.tex(P,{uDepth:noiseT(),uNrm:noiseT()});};
/* seeds and flakes: where the box is, to the millimetre, wherever on the map the camera stands */
N.box=(q,eye,f,s)=>{const c=Math.cos(q.yaw||0),n=-Math.sin(q.yaw||0),a=q.ahead,m=[f[0]*a,f[1]*a,f[2]*a],W=[eye[0]+m[0],eye[1]+m[1],eye[2]+m[2]],D=q.drift,B=q.box,L=(x,z)=>[c*x+n*z,c*z-n*x],w=L(W[0],W[2]),d=L(D[0],D[2]),e=(q.seed||0)*.6180339;
  return {turn:[c,n,Math.max(.1,q.near),0],mid:m,off:[fr((d[0]*s-w[0])/B[0]+e),fr((D[1]*s-W[1])/B[1]+e*1.7),fr((d[1]*s-w[1])/B[2]+e*2.3)]};};
const drawDots=(r,U,q,snow)=>{const k=val(q.k),n=Math.min(MAXD,q.n|0);if(!(k>0)||n<1)return;const C=K.C,m=K.moment,b=N.box(q,[U.uCam[0]+RO[0],U.uCam[1],U.uCam[2]+RO[2]],C.f,K.s),P=G.use(prog('dot'));G.set(P,U);
  G.uni(P,'nBox',q.box);G.uni(P,'nOff',b.off);G.uni(P,'nMid',b.mid);G.uni(P,'nTurn',b.turn);G.uni(P,'nWob',[q.sway,q.sway*.5,q.rate,K.s]);G.uni(P,'nSize',[q.size,1.1,m&&m.coc?m.coc*2.1/Math.sqrt(m.n):0,m&&m.D?1/m.D:0]);
  G.uni(P,'nTint',val(q.col).map(v=>v*k));G.uni(P,'nLight',snow?[.30,.13,.85,.25]:[.85,.004,.05,.85]);G.uni(P,'nRt',r.camBasis.r);G.uni(P,'nUp',r.camBasis.up);G.uni(P,'nOut',[r.W,r.H]);G.uni(P,'nSolid',snow?.85*Math.min(1,k):.25);
  G.tex(P,{uCSM0:r.csm[0],uCSM1:r.csm[1],uCSM2:r.csm[2],uHLSh:r.hlSh,uDepth:r.dT});gl.bindVertexArray(dotM().vao);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,n);gl.bindVertexArray(null);G.tex(P,{uDepth:noiseT()});};
/* over the finished moment, before the glow and before the slow camera adds it up */
N.over=(r,U)=>{const L=[...N.birds.values()].filter(q=>seen(q)&&val(q.mirror));if(!L.length&&!N.mist.length&&!N.veil.length&&!N.motes.size&&!N.snow.size)return;
  gl.enable(gl.BLEND);gl.blendEquation(gl.FUNC_ADD);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);
  if(L.length)pool(r,U,L);drawAir(r,U);for(const q of N.snow.values())drawDots(r,U,q,true);for(const q of N.motes.values())drawDots(r,U,q,false);gl.bindVertexArray(null);};

/* ---------- asking for them ---------- */
const keep=(M,o,d)=>{const id=o.id||'a';let q=M.get(id);if(!q)M.set(id,q=Object.assign({},d));return Object.assign(q,o);};
K.motes=(o={})=>{const q=keep(N.motes,o,{n:600,box:[24,8,24],ahead:7,yaw:0,size:.004,k:1,drift:[.35,.05,.12],col:[1,.9,.72],sway:.22,rate:.8,near:1.3});if(q.drift.length<3)q.drift=[q.drift[0],.04,q.drift[1]];return q;};
K.snowfall=(o={})=>{const {veil,wind,...a}=o,q=keep(N.snow,a,{n:900,box:[26,12,26],ahead:8,yaw:0,size:.007,k:1,drift:[.7,-.85,.25],col:[1,1,1],sway:.30,rate:1.5,near:1.3});if(wind)q.drift=wind.length<3?[wind[0],-.85,wind[1]]:wind;if(veil)K.spindrift(veil);return q;};
const patches=(old,L,d)=>L.map((o,i)=>{const q=old[i],n=Object.assign({},d,o);if(o.wind)n.drift=o.wind;if(n.drift.length>2)n.drift=[n.drift[0],n.drift[2]];if(q&&q.x===n.x&&q.z===n.z)n.y0=q.y0;return n;});
K.mist=L=>N.mist=patches(N.mist,L,{r:60,h:2.2,k:.05,drift:[.4,.1],sun:1,amb:1,lamps:1,col:[1,1,1],near:3,mirror:1});
K.spindrift=L=>N.veil=patches(N.veil,L,{r:40,h:.7,k:.2,drift:[7,2],sun:1,amb:1,lamps:.5,col:[1,1,1],near:2,mirror:0});
/* nothing of it stays from one shot to the next */
N.clear=()=>{N.birds.clear();N.motes.clear();N.snow.clear();N.mist=[];N.veil=[];};
if(!K.nature0){const b0=K.nature0=K.begin;K.begin=(S,T0)=>{K.nat.clear();return b0(S,T0);};}   /* the mark is on K, not on K.begin: others wrap that too */
/* one hook in the game, however often this file is read */
const H=window.__natHook||(window.__natHook={});H.opaque=(r,U)=>K.nat&&K.nat.opaque(U);H.glass=(r,U)=>K.nat&&K.nat.glass(U);H.particles=(r,U)=>K.nat&&K.nat.over(r,U);if(!R.extra.includes(H))R.extra.push(H);
return 'living air ready';})()
