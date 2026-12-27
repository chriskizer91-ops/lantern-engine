/* THE SPRAY. Water and mud that the wheels throw up from the flooded plain, and what a thing makes that falls into it.
   Loaded after salt.js, which knows where the wheels have been and calls W.build and W.spray for every picture.

   WHAT THERE IS   curtains: thin sheets with ropes of water along them, in which holes open until only threads are left
                   ropes: strings of water off the crest and off the tyres that neck and break up into beads
                   drops: from fine rain to thumb-thick beads; from two dots across a drop is a little lens with the world upside down in it
                   clods: solid lumps of mud, tumbling (mud only)          haze: what is too fine to see, and hangs for 2 to 4 seconds
   A straight run throws a curtain to each side. In a drift (slip) the leading side piles the water up and throws it ahead of the truck and outward,
   and spinning wheels (spin) throw a tail back along the way the truck points.

   THE KNOBS are numbers of the flood: look.flood:{...} for a shot, K.flood={...} (or K.flood.x=..) from picture to picture
     spray 1     0..2      how much water: how thick the curtains and how many drops (0 none)
     big   1     .3..2.6   height and reach, at 27 m/s.  1 the wheel hub (.5 m; a tail of 1 m), as it always was    1.6 the bonnet (1.3 m; in a drift 2.3 m)
                           2 the roof (2.3 m; in a drift the wall and the tail come to 4 m)
     mist  1     0..2      how much haze
     mud   0     0..1      clear water .. dirty water with a few clods (.5) .. a mud fight (1). Colours from K.MUD
     glow  0     0..1      fresh water shines by itself: all of it at the wheel, gone .5 to .9 s later. As bright under every sky as the tracks are (K.L.glow counts here, too)
     glowCol [.05,.55,1]   its colour; weak light goes over into a deeper blue.    glowK 1  the water's share alone, if it should shine less or more than the tracks
     shut  .35   .1..1     for how much of the time the camera's shutter is open the water is smeared: .8 soft and streaky, .2 frozen like a photograph
     dirt        0..1      how much mud is in the thrown water, when it should be another number than the ground's own mud (left out: the same)
     glass       0..1      how clear the sheets are: 0 white with air, as rushing water is, 1 glass with holes growing in it. Left out: glass below a quarter of the speed, white at full speed
     ropes       0..1.6    how many strings of water, when it should be another number than fine (in slow motion many of them look like scratches)
     sheet 1     0..1      the sheets alone, without the drops: .2 where a tall curtain in slow motion would look like plastic film
     fine  1     .3..2     how many drops are drawn against the everyday number: 1.6 for a hero in slow motion, .5 to save time
   K.floodHit(x,z,strength,at,[vx,vz])    (salt.js) a crown where something fell: 1 a wheel from 3 m; the water goes on with a bit of vx,vz (m/s).
                             .004 to .02 one drop of water, to be seen from a hand away: a cup 2 to 4 cm high, a column that rises out of it and lets a bead go, over in half a second
   K.drop({p:[x,z],at,r:.005,h:1.2})      that drop on its way down: radius r and height of fall h in metres, touches the water at 'at'. Say it in every picture (each(), props), before and after
   K.burst, K.land, K.splash, K.dust and the game's own sprays turn into water here.

   How it works. Nothing remembers anything: every bit of water has a number, and the number says when it left the wheel, how fast and which way; where it
   is now follows from that (a thrown thing, slowed by the air). So any picture comes out the same whichever was drawn before it, and slow motion is slow.
   The way of every truck over the last seconds lies in a small picture (uHis); the graphics program reads the wheel's place, speed, slip and spin from it. */
(()=>{
const K=window.K,G=R.G,{W,GL,FSV,TA,WHEELS,was,falls,par,inBox,island,xf}=K.SALT,{cl,ss,mix}=K,X=window.__spray||(window.__spray={P:{}});
const hsh=(n,k)=>{let h=Math.imul(n^Math.imul(k+1,0x9E3779B1),0x85EBCA6B);h^=h>>>13;h=Math.imul(h,0xC2B2AE35);h^=h>>>16;return (h>>>0)/4294967296;};
const vn1=(x,k)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return hsh(i,k)*(1-u)+hsh(i+1,k)*u;};
const prog=(name,vs,fs,defs={})=>{const id=name+JSON.stringify(defs),q=X.P[id];if(q&&q.vs===vs&&q.fs===fs)return q.p;const p=G.program('spray '+name,vs,fs,defs);p.own=true;G.finish(p);X.P[id]={vs,fs,p};return p;};
const lum=c=>c[0]*.21+c[1]*.72+c[2]*.07;

/* ---------- made once: the pattern the sheets tear along, and noise ---------- */
const TILE=`float hh(vec2 p,vec2 n,float k){p=mod(p,n);vec3 q=fract(vec3(p.xyx)*.1031+k*.137);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h2(vec2 p,vec2 n,float k){return vec2(hh(p,n,k),hh(p+vec2(37.,91.),n,k+3.7));}
float tn(vec2 m,vec2 n,float k){vec2 p=m*n,i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(hh(i,n,k),hh(i+vec2(1,0),n,k),u.x),mix(hh(i+vec2(0,1),n,k),hh(i+vec2(1,1),n,k),u.x),u.y);}
/* cells: x how far to the nearest wall, y how far to the cell's middle, z the cell's number */
vec3 cells(vec2 m,vec2 n,float k){vec2 p=m*n,i0=floor(p),f=fract(p),mr=vec2(0.),mg=vec2(0.);float md=9.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 g=vec2(i,j),r=g+.12+.76*h2(i0+g,n,k)-f;float d=dot(r,r);if(d<md){md=d;mr=r;mg=g;}}
  float ed=9.;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){vec2 g=mg+vec2(i,j),r=g+.12+.76*h2(i0+g,n,k)-f,q=r-mr;float l=dot(q,q);if(l>1e-5)ed=min(ed,dot(.5*(mr+r),q/sqrt(l)));}return vec3(ed,sqrt(md),hh(i0+mg,n,k+5.));}
`;
/* A SHEET OF WATER, u along its crest, v up it. FILM: R how thick (broad ropes run up it, fine ripples lie across), G,B the slope of that.
   HOLE: when a place opens (R; its slope in G,B): holes begin in the middle of cells, some early, some late, and grow until only the threads between them are left */
const FILM=`in vec2 vT;out vec4 o;${TILE}
float H(vec2 m){vec2 w=vec2(tn(m,vec2(4.,3.),1.)-.5,0.)*.16;float r=tn(m+w,vec2(9.,2.),2.),r2=tn(m+w*1.3,vec2(21.,3.),3.);r=1.-abs(2.*r-1.);r2=1.-abs(2.*r2-1.);r*=r;return r*r*.50+r2*r2*.20+tn(m+w,vec2(7.,13.),5.)*.18+tn(m+w,vec2(38.,9.),4.)*.07+tn(m,vec2(19.,29.),6.)*.05;}
void main(){vec2 m=vT;float e=1./1024.,h=H(m);vec2 g=vec2(H(m+vec2(e,0.))-H(m-vec2(e,0.)),H(m+vec2(0.,e))-H(m-vec2(0.,e)));o=vec4(h,g*7.+.5,1.);}`;
const HOLE=`in vec2 vT;out vec4 o;${TILE}
float H(vec2 m){vec2 w=vec2(tn(m,vec2(6.,5.),11.)-.5,tn(m,vec2(6.,5.),12.)-.5)*.13+vec2(tn(m,vec2(17.,13.),13.)-.5,tn(m,vec2(17.,13.),14.)-.5)*.030;
  vec3 a=cells(m+w,vec2(6.,4.),1.),b=cells(m+w*1.1,vec2(15.,9.),2.);float ha=a.y/(a.y+a.x*1.25+1e-4),hb=b.y/(b.y+b.x*1.25+1e-4);return clamp(ha*.50+a.z*.27+hb*.15+b.z*.08,0.,1.);}
void main(){vec2 m=vT;float e=1./1024.,h=H(m);vec2 g=vec2(H(m+vec2(e,0.))-H(m-vec2(e,0.)),H(m+vec2(0.,e))-H(m-vec2(0.,e)));o=vec4(h,clamp(g*6.+.5,0.,1.),1.);}`;
/* R long combed streaks, G broader ones, B clouds, A torn clouds */
const NOI=`in vec2 vT;out vec4 o;${TILE}
void main(){vec2 m=vT;vec2 w=vec2(tn(m,vec2(4.),1.)-.5,tn(m,vec2(4.),2.)-.5)*.10;float a=tn(m,vec2(4.,61.),3.)*.5+tn(m,vec2(9.,127.),4.)*.5,b=tn(m,vec2(3.,17.),5.)*.6+tn(m,vec2(6.,37.),6.)*.4;
  float c=0.,k=.5,r=0.;vec2 n=vec2(4.);for(int i=0;i<5;i++){float q=tn(m+w,n,7.+float(i));c+=k*q;r+=k*(1.-abs(2.*q-1.));k*=.5;n*=2.;}o=vec4(a,b,c,r);}`;
const bake=(name,w,fs)=>{const T=G.texture(w,w,'rgba8',{mips:true,wrap:'repeat',aniso:4}),fb=G.target([T]),P=prog('bake '+name,FSV,fs);G.use(P);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);G.bind(fb);G.fullscreen();gl.bindTexture(gl.TEXTURE_2D,T.t);gl.generateMipmap(gl.TEXTURE_2D);G.delTarget(fb);return T;};

/* ---------- what every painter here shares ---------- */
const CUT=`uniform sampler2D uNoi;uniform vec4 uWh;
/* how far up a sheet the water gets at tread metre m, 1 the crest; lod: how much of that is smeared away */
float cutR(float m,float w,float lod){float b=textureLod(uNoi,vec2(w*.173+.11,m*.17),lod).b;return mix(.52,1.10,smoothstep(.26,.74,b));}
`;
const FLY=CUT+`uniform highp sampler2D uHis;uniform vec4 uHt;uniform vec4 uKn;uniform float uS,uLev,uDt;uniform vec3 uVcam;uniform vec2 uPix;
/* a number 0..1 for a thing's own number n, and noise along a line */
float H(int n,int k){uint h=(uint(n)^(uint(k+1)*0x9E3779B1u))*0x85EBCA6Bu;h^=h>>13;h*=0xC2B2AE35u;h^=h>>16;return float(h>>8)/16777216.;}
float N1(float x,int k){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);int n=int(i);return mix(H(n,k),H(n+1,k),f);}
/* a wheel at the moment t: p its foot, V how the truck goes over the ground, h which way it points, v its speed, w how much it is in the water, sp how much
   faster its tread runs than the ground, m metres of tread run since the beat: what is uneven in the spray is pinned to that */
struct E{vec3 p;vec2 V,h;float v,w,sp,m;};
E em(float t){float u=clamp(t/uHt.y-uHt.x,0.,uHt.z-1.001);int i=int(u),r=int(uHt.w)*2;float f=u-float(i);vec4 a=mix(texelFetch(uHis,ivec2(i,r),0),texelFetch(uHis,ivec2(i+1,r),0),f),b=mix(texelFetch(uHis,ivec2(i,r+1),0),texelFetch(uHis,ivec2(i+1,r+1),0),f);
  E e;e.h=vec2(cos(b.x),-sin(b.x));vec2 o=uWh.x*e.h+uWh.y*vec2(-e.h.y,e.h.x);e.p=vec3(a.x+o.x,uLev+.01,a.y+o.y);e.V=a.zw;e.v=length(a.zw);e.w=b.y;e.sp=b.z;e.m=b.w+uWh.x*.9;return e;}
/* where something thrown from p at v, slowed by the air at rate k, is after t seconds; and how fast it goes then */
vec3 fly(vec3 p,vec3 v,float k,float t){float e=exp(-k*t),f=(1.-e)/k,g=9.81/k;return vec3(p.x+v.x*f,p.y+(v.y+g)*f-g*t,p.z+v.z*f);}
vec3 flyV(vec3 v,float k,float t){float e=exp(-k*t),g=9.81/k;return vec3(v.x*e,(v.y+g)*e-g,v.z*e);}
/* how hard a wheel throws at v metres a second, 1 at 27: it soon has all the water there is */
float hard(float v){return 1.147*(1.-exp(-v/13.));}
#define FING 2.6
/* the crest of a curtain: long heaves, lumps, and fingers every 40 cm */
float finger(float m,int k,out float dm){float x=m*FING,i=floor(x),f=x-i;int n=int(i);float c=.32+.36*H(n,k+2),d=clamp((f-c)/.31,-1.,1.);d=1.-d*d;dm=(c-f)/FING;return d*d*(.35+.65*H(n,k+3));}
/* the crest of a curtain heaves slowly; its ragged edge, jets a hand wide, is cut out of the sheet afterwards (cutR) */
float crest(float m,int k){return .60+.52*N1(m*.15,k)+.18*N1(m*.47,k+1);}
/* a sheet is light: it leaves fast, and the air soon stops it. How fast it must leave to come h metres high */
float leadOf(E q){vec2 r=vec2(-q.h.y,q.h.x)*uWh.z;return smoothstep(.12,.60,dot(q.V,r)/max(q.v,.5));}
float airS(E q){return mix(3.3,1.7,leadOf(q));}
float rise(float h,float k){float a=sqrt(19.62*h);return a*(1.+.067*k*a*.51*.98);}
/* the water a wheel pushes aside. e: 0 at the water, 1 the crest, more: fingers beyond it. ly 0 the outer curtain, 1 a steeper one inside it */
vec3 vSheet(E q,float e,int ly){vec2 r=vec2(-q.h.y,q.h.x)*uWh.z;float sl=dot(q.V,r)/max(q.v,.5),lead=leadOf(q),trail=smoothstep(.10,.60,-sl),a=hard(q.v),b=uKn.x;int k=int(uWh.w)*20+ly*7;
  float n=crest(q.m,k),n2=N1(q.m*.9+e*1.7,k+5)-.5,n3=N1(q.m*2.3+e*3.1,k+6)-.5,kd=mix(3.3,1.7,lead),up=rise(.50*pow(b,2.33)*a*a*mix(n*n,.70+.22*(n*n-.70),lead)*(1.+1.35*lead*clamp((b-1.)*1.25,0.,1.))*mix(1.,.62+.38*smoothstep(1.,1.5,b),lead)*(1.-.8*trail)*mix(.68,1.,step(0.,uWh.x)),kd),out_=4.3*pow(b,1.07)*a*(.65+.5*n)*mix(1.,.72,lead);
  if(ly==1){up*=1.10;out_*=.42;}
  float pe=e*(1.12-.12*e);float vr=dot(q.V,r),vh=dot(q.V,q.h);vec2 H2=q.V*(.20+.20*e)*(1.-lead)+(r*vr*mix(.30,1.36,smoothstep(0.,.55,e))+q.h*vh*(.35+.30*e))*lead+r*out_*(.22+.78*e+.26*n2+.10*n3)*mix(1.,.50,lead)*(1.-.5*trail)+q.h*(n2*5.+n3*1.5)*lead*e;
  return vec3(H2.x,up*pe*(1.+.20*n2+.07*n3)+.25*e,H2.y);}
/* what a turning tyre carries up and lets go: a 0 low and far .. 1 steep, s -1..1 across the tread */
vec3 vTail(E q,float a,float s){int k=int(uWh.w)*20+13;float b=uKn.x,W=max(q.sp,0.),U=(2.2*pow(b,1.46)*hard(q.v)+.32*min(W,22.)*pow(b,1.2))*(.66+.42*N1(q.m*.30,k)+.14*N1(q.m*.9,k+1)),th=mix(.26,1.22,a),bk=(.30*q.v+.50*W)*cos(th);vec2 r=vec2(-q.h.y,q.h.x);
  vec2 H2=q.V*.62-q.h*bk+r*(s*(.7+.05*U)+uWh.z*.35);return vec3(H2.x,U*sin(th),H2.y);}
float wetS(E q){return q.w*smoothstep(3.5,11.,q.v);}
float wetT(E q){return q.w*clamp(.30*smoothstep(7.,22.,q.v)+.85*smoothstep(2.,11.,q.sp),0.,1.)*mix(1.,.35,step(0.,uWh.x));}
`;
const LIT=GL.FRAME+K.GL_SKY+`uniform int uNL;uniform vec4 uLp[21];uniform sampler2D uTau;uniform mat4 uVPt;uniform vec3 uGnd,uMudW,uMudC;uniform float uCap,uIn,uAk;uniform vec4 uGl;uniform vec3 uRt,uUp,uFogAmb;
/* how much spray lies over a place, as the camera sees it: a small rough picture made beforehand */
float tau(vec3 P){vec4 c=uVPt*vec4(P,1.);if(c.w<.1)return 0.;return textureLod(uTau,c.xy/c.w*.5+.5,0.).r;}
float p5(float x){x=clamp(1.-x,0.,1.);float q=x*x;return .02+.98*q*q*x;}   /* how much water mirrors, seen at this slant (1 straight on) */
float hg(float m,float g){return (1.-g*g)/pow(1.+g*g-2.*g*m,1.5)*.0796;}
/* the world as a drop sees it: the sky, and under the horizon the water that mirrors it */
vec3 env(vec3 d,float lod){float y=abs(d.y);vec3 s=uSkyOn>.5?skyDome(vec3(d.x,max(y,.004),d.z),lod):mix(uSkyHor,uSkyZen,y);if(d.y<0.){float p=1.-y,q=p*p;p=.08+.9*q*q*p;s=s*p+uGnd*(1.-p);}return s;}
/* THE LIGHT IN THE SPRAY at P, seen from V away. A: what comes from all round, a cloud of drops gives nearly all of it back; darker deep inside and low down.
   F: from the sun and the lamps; little of it comes back, most goes on nearly the way it was going, so spray before a lamp is bright, and brightest where it is thin */
void light(vec3 P,vec3 V,out vec3 A,out vec3 F){float t0=tau(P),tu=tau(P+vec3(0.,.55,0.)),op=exp(-.62*tu-.10*t0);
  vec3 thr=uSkyOn>.5?skyDome(normalize(vec3(-V.x,.10+.8*max(-V.y,0.),-V.z)),6.5):mix(uSkyHor,uSkyZen,.2);
  A=((thr*.44+uAmbUp*.50)*mix(.36,1.,op)+uAmbDn*.22)*uAk;
  float mu=dot(-V,uSunDir),ts=(t0+tau(P+uSunDir*.6)+tau(P+uSunDir*1.5))*.333;F=uSunCol*(.055+.42*hg(mu,.72)+.10*hg(mu,.93))*exp(-.62*ts);
  vec3 c=vec3(0.);for(int i=0;i<uNL;i++){vec4 a=uLp[i*3],b=uLp[i*3+1],d=uLp[i*3+2];vec3 L=a.xyz-P;float ty=b.w;if(ty>2.5){vec3 h=-L+d.xyz*dot(L,d.xyz);L+=h/max(length(h),1e-3)*d.w;}float d2=dot(L,L),x=d2/(a.w*a.w);if(x>1.)continue;L*=inversesqrt(d2);float at=1.-x*x;at=at*at/(d2+(ty>.5&&ty<1.5?3.:.5));if(ty>.5&&ty<1.5){float q=dot(-L,d.xyz),w=max(.5+.5*q,0.);w*=w;at*=smoothstep(d.w,d.w+.14,q)+.10*w*w;/* (the lit mist lights what stands beside the beam) */}if(at<=1e-5)continue;
    float m=dot(-V,L);c+=b.rgb*at*(.050+.30*hg(m,.70))*exp(-t0*mix(.25,.75,saturate(m)));}
  /* it never drowns the picture: how bright it may get follows how bright the evening is */
  F+=c/(1.+dot(c,vec3(.25,.65,.10))/uCap);}
/* the glow of fresh water: weak light goes over into a deeper blue, as it does on the ground (salt.js) */
vec3 glowC(float I){return uGl.rgb*vec3(mix(.25,1.,smoothstep(.2,1.4,I)),mix(.50,.88,smoothstep(.1,1.1,I)),1.)*uGl.w*I;}
/* how strong it is by its age */
float glowAt(float t){return exp(-t*3.6)*(1.-smoothstep(.50,.90,t));}
`;
const OUT=`layout(location=0) out vec4 o;layout(location=1) out vec4 oZ;
`;
const SOFT=`uniform highp sampler2D uDepth;uniform vec2 uOutRes;
float linz(float d){float z=d*2.-1.;return 2.*uNear*uFar/(uFar+uNear-z*(uFar-uNear));}
float soft(float vz,float r){return uIn>.5?1.:saturate((linz(textureLod(uDepth,gl_FragCoord.xy/uOutRes,0.).r)-vz)/r+.5);}
vec3 haze(vec3 c,float d){return mix(c,uFogCol+uFogAmb,1.-exp(-uFogDen*d*.8));}
`;

/* ---------- curtains ---------- */
const SHV=LIT+FLY+`uniform ivec2 uGr;uniform vec4 uLy;uniform vec4 uHit;uniform vec4 uHiv;out vec3 vP,vN,vA,vF;out vec4 vQ;out vec3 vG;out float vZ,vR;
/* uLy: which sheet (0 1 curtains, 2 a tail, 3 a crown), seconds a column, 1/the seconds it lasts, its number */
vec3 pS(float t0,float e,float t){E q=em(t0);int ly=int(uLy.x);vec3 v=ly==2?vTail(q,.12+.80*e,uLy.w):vSheet(q,e,ly);if(ly==2){q.p.xz+=vec2(-q.h.y,q.h.x)*uLy.w*.13;q.p.y+=.05+.25*e;}else q.p.xz+=q.h*(e-1.)*.30;return fly(q.p,v,ly==2?1.9:airS(q),max(t,0.));}
/* a crown: a round wall that leaves the water over a tenth of a second, its rim first, and opens as it rises. uHit: x z strength age, uHiv: vx vz number */
vec3 pC(float w,float e){float q=uHit.z,sq=sqrt(q),sd=uHiv.z*97.,ph=w*6.2831853,L=uLy.w,c=cos(ph),d=sin(ph),ph2=ph+.7*sin(ph*2.+sd)*.3;float f=ph2*(5.+4.*sq)/6.2831853*2.,fi=floor(f);
  float nn=clamp(.52+.20*sin(ph*3.+sd+L)+.12*sin(ph*7.+sd*1.7+L*2.),0.,1.),x=ph*(9.+floor(sq*5.))+sd+.8*sin(ph*4.+sd);nn+=.10*(.5+.5*sin(x))*e*e+.04*sin(x*2.7+1.)*e;
  float t=uHit.w-(1.-e)*.11*sq-L*.03,o=(1.4+2.9*sq)*(L>.5?.52:1.)*(.50+.50*e)*(.72+.55*nn),u=(1.2+3.9*sq)*(L>.5?1.15:.74)*(.28+.72*e)*(.55+.80*nn);vec3 p=vec3(uHit.x+c*.16*sq,uLev,uHit.y+d*.16*sq);if(t<=0.)return p-vec3(0.,.02,0.);return fly(p,vec3(c*o+uHiv.x,u,d*o+uHiv.y),1.2,t);}
void main(){int i=gl_VertexID/uGr.y,j=gl_VertexID-i*uGr.y;float e=float(j)/float(uGr.y-1),t0,t,am,m,lh=.05;vec3 a,b;vR=0.;
  if(uLy.x>2.5){float w=float(i)/float(uGr.x-1),q=min(uHit.z,4.),e1=e*1.06;t=uHit.w;vP=pC(w,e1);a=pC(w+.004,e1)-vP;b=pC(w,e1+.02)-vP;am=min(1.,q*1.6);m=abs(2.*w-1.)*4.6*sqrt(q)+uHiv.z*7.;e*=1.06;vQ=vec4(m,e,t/(.36+.17*sqrt(q)),am);vR=uDt*4.;}
  else{t0=(floor(uS/uLy.y)-float(i)+1.)*uLy.y;t0=min(t0,uS);t=uS-t0;E q=em(t0);int ly=int(uLy.x);am=ly==2?wetT(q)*.8:wetS(q)*(ly==1?.8:1.);e*=1.10;
    /* vR: how far the water runs past the lens while the shutter is open */
    {float ld=leadOf(q);vec2 g=(ly==2?q.V*.62-q.h*(.25*q.v+.4*q.sp):q.V*mix(.30,.85,ld))-uVcam.xz;vR=(length(g)+2.)*uDt;}
    /* where a sheet comes down on the water again it is torn already: it thins out over a hand to a forearm, never along a line */
    lh=mix(.05,.14+.42*N1(q.m*1.9,int(uWh.w)*20+ly*3+9),smoothstep(.05,.30,t));
    vP=pS(t0,e,t);a=pS(t0-uLy.y*.5,e,t+uLy.y*.5)-vP;b=pS(t0,e+.05,t)-vP;m=q.m;vQ=vec4(m,e,t*uLy.z,am);}
  vN=cross(a,b);float l=length(vN);vN=l>1e-7?vN/l:vec3(0.,1.,0.);
  vQ.w*=smoothstep(-.01,lh,vP.y-uLev)*(uLy.x>2.5?1.:smoothstep(0.,.016,t))*(uLy.x>2.5?1.:smoothstep(1.,.72,vQ.z));vP.y=max(vP.y,uLev-.02);
#ifndef TAU
  vec3 V=normalize(uCam-vP);light(vP,V,vA,vF);vG=glowC(glowAt(t)*(uLy.x>2.5?1.:1.35-.75*min(e,1.)));
#endif
  vec4 c=uVP*vec4(vP,1.);vZ=c.w;gl_Position=c;}`;
const TAUF=`in vec4 vQ;in vec3 vP;out vec4 o;uniform float uFade;void main(){float e=vQ.y;o=vec4(vQ.w*uFade*.55*(1.-smoothstep(.75,1.,e))*(1.-.6*vQ.z));}`;
const SHF=LIT+OUT+`in vec3 vP,vN,vA,vF;in vec4 vQ;in vec3 vG;in float vZ,vR;uniform sampler2D uFilm,uHole,uScn,uHz,uHzZ;uniform float uFade,uMd,uPxm,uGs;uniform vec4 uLy;${CUT}${SOFT}
void main(){float m=vQ.x,e=vQ.y,u=vQ.z,fa=vQ.w;if(fa<.004||fa>1.05||e<-.01||e>1.14||u<-.01||u>1.05||vZ<.05)discard;   /* (slivers: the renderer's sums run away there) */
  /* a sheet that rushes by while the shutter is open: only its long streaks are left */
  float cr=uLy.x>2.5?1.:0.,wn=mix(uWh.w+uLy.x*.37+uLy.w*.71,uLy.w*3.1,cr),mt=mix(m*.80,m,cr)+wn*3.7;vec2 p=vec2(mt,e*.92+uLy.w*.31),px=dFdx(p),py=dFdy(p);
  float fp=max(length(px),length(py)),fm=max(abs(px.x),abs(py.x)),run=smoothstep(.03,.15,vR),far=smoothstep(3.2,5.2,log2(max(fp*1024.,1.))),soft_=max(max(run,far),.72*(1.-uGs)),shp=1.-soft_;
  vec3 V=normalize(uCam-vP),N0=normalize(vN);if(dot(N0,V)<0.)N0=-N0;vec3 N=N0;float sd=soft(vZ,.12);if(sd<=0.)discard;
  /* jets run up the sheet from the wheel to the crest; what the shutter smears runs along it */
  float lj=log2(max(max(fm,vR*.6)*512.*.13,1.)),lc=log2(max(max(fm,vR*.6)*512.*.17,1.));
  float cu=cr>.5?.46+.58*cutR(m*1.6,wn,max(lc,3.)):mix(cutR(m,wn,max(lc,3.2)),cutR(m,wn,lc),soft_);if(e>cu*1.02+min(1.,soft_*1.4)*.50)discard;
  vec2 J2=textureLod(uNoi,vec2(e*.16+wn*.137,mt*.13+e*.05),lj).rg,S2=textureLod(uNoi,vec2(mt*.045+wn*.21,e*.62+wn*.37),log2(max(fp*512.*.6,1.))).rg,C2=textureLod(uNoi,vec2(mt*.16+wn*.21,e*.34+mt*.02),log2(max(fp*512.*.3,1.))).ba;
  float J3=textureLod(uNoi,vec2(e*.31+wn*.21,mt*.37-e*.04),lj+1.5).r,jet=smoothstep(.26,.74,J2.x*.34+J2.y*.38+J3*.28),st=smoothstep(.25,.75,S2.x*.5+S2.y*.5),clump=smoothstep(.25,.75,C2.x*.6+C2.y*.4),comb=mix(jet,st,run*.5)*.62+clump*.38,rope=comb,body=0.,rim=0.,lip=0.;
  float th=mix(-.04,1.0,smoothstep(.05,.92,u+.16*(e-.5)));
  if(soft_<1.){vec4 f=texture(uFilm,p),q=texture(uHole,p);
    /* first an unbroken skin; then holes that grow, each with a round thread of water along its edge, as the crest has; then only the threads; then nothing */
    float x=clamp((e-cu*.68)/(cu*.34),0.,1.),lipe=x*x*(3.-2.*x)*1.15,d=q.r-th-lipe;vec2 g=(q.gb-.5)/6.*512.,gs=vec2(dot(g,px),dot(g,py));if(x>0.&&x<1.){float dc=(cutR(m+.012,wn,max(lc,3.2))-cutR(m-.012,wn,max(lc,3.2)))/.024;gs-=6.*x*(1.-x)*1.15/(cu*.34)*(vec2(dFdx(e),dFdy(e))-(cr>.5?0.:e/cu*dc)*vec2(dFdx(m),dFdy(m)));}float gsl=max(length(gs),1e-5),dp=d/gsl,wr=max(uPxm/vZ*.0075,1.3);
    body=saturate(dp+.5)*smoothstep(0.,.03,q.r-th*.98+.03);float k=clamp(dp/wr,0.,2.);rim=(1.-smoothstep(1.2,2.,k))*mix(1.,.25+.9*jet,smoothstep(0.,.3,lipe));vec2 o_=-gs/gsl;float tl=k<1.?1.-k:-.55*(1.-abs(k*2.-3.));
    vec2 b=(f.gb-.5)*(1.+.8*uMd);N=normalize(N0+(uRt*b.x+uUp*b.y)*1.15*(1.-rim)+(uRt*o_.x+uUp*o_.y)*tl*2.2*smoothstep(1.3,2.6,wr));rope=mix(comb,f.r*.6+comb*.4,shp);lip=rim*step(.02,lipe);}
  /* smeared, or far away: thick at the wheel, torn into jets towards the crest */
  float ds=(cu-e)*1.25+(comb-.52)*1.15-th*.62,bs=smoothstep(-.05,.42,ds)*mix(.14+.36*far,1.,smoothstep(.12,.74,comb))*(uLy.x>1.5&&uLy.x<2.5?.70:1.);body=mix(body,bs,soft_);rim*=shp;
  /* no straight cuts: a tail frays out below as it does above, a smeared sheet thins out before its last row, and none reaches the glass of the lens */
  float ta=step(1.5,uLy.x)*step(uLy.x,2.5),lo=smoothstep(0.,mix(mix(.05,.30,(1.-cr)*soft_),.46,ta),e-mix(.16*(1.-cr)*soft_,.30,ta)*(1.-comb)),hi=1.-min(1.,soft_*1.4)*smoothstep(.80,1.07-.03*cr,e+.12*(1.-comb));
  float al=min(body*lo*hi*fa*sd*uFade*(1.+.45*uMd),1.)*(uIn>.5?1.:smoothstep(.30,1.40,vZ));al*=mix(1.,smoothstep(.02,.38,abs(dot(N0,V))),min(1.,soft_*1.4));   /* where a rushing sheet folds away from the eye it thins out: else its fold is a line drawn with a ruler */
  if(al<.003)discard;
  float nv=max(dot(N,V),.02),n0=max(dot(N0,V),.05),F=p5(nv);
  /* what is white in it: ropes, bubbles, everything that rushes; the skin itself is glass */
  float air=clump;float foam=mix(.05+.42*smoothstep(.45,.92,rope)+.26*smoothstep(.50,.95,air)*(1.-.5*rim)+.14*rim+.22*smoothstep(.45,.95,u),.62+.55*smoothstep(.25,.75,rope),soft_)*mix(1.,.72,smoothstep(.2,.9,u)*soft_);foam=clamp(foam*(1.+.6*uMd),0.,1.);
  float as=al*foam*mix(min(1.,.45+.25/n0),1.,soft_),ag=al*(1.-foam)*(uIn>.5?.25:.94)*(1.-.8*soft_);
  vec3 c=vA*(.42+1.0*rope)+vF*(1.55-1.05*rope+.6*rim);c=mix(c,c*uMudC,uMd);
  vec3 rl=vec3(0.);if(ag>.02){vec3 R=reflect(-V,N);rl=env(R,4.5)*F*1.15;float sp=max(dot(R,uSunDir),0.);rl+=uSunCol*(pow(sp,120.)*2.2+pow(sp,14.)*.06);}
  vec3 bg=vA*.55;if(uIn<.5){vec2 q=gl_FragCoord.xy/uOutRes,f=vec2(dot(N-N0*.85,uRt),dot(N-N0*.85,uUp))*(rim>.3?1.6:.55);bg=textureLod(uScn,clamp(q-f*vec2(uOutRes.y/uOutRes.x,1.)*.050/max(vZ*.30,.7),.002,.998),0.).rgb*(.98-.30*rim*(1.-nv));}
  /* white water lets through some of what shines behind it: it is never a dark rag before a lamp */
  c+=bg*.42*(1.-.6*rope)*(1.-uMd);bg*=mix(vec3(1.),uMudC*1.4,uMd*.85);
  vec3 col=c*as+(bg*(1.-F)+rl+vF*(.10+.5*rim))*ag;float A=as+ag;
  col+=vG*al*mix(.12+.95*rope*rope+.95*rim,.22+1.05*rope*rope,soft_);
  if(A>1.){col/=A;A=1.;}col=mix(col,(uFogCol+uFogAmb)*A,1.-exp(-uFogDen*vZ*.8));
  /* the haze is painted first; what of it hangs nearer than this sheet comes back over it */
  if(uIn<.5){vec2 q=gl_FragCoord.xy/uOutRes;vec4 h=textureLod(uHz,q,0.);if(h.a>.004){float f=smoothstep(1.05,1.6,vZ*textureLod(uHzZ,q,0.).r/h.a);col=col*(1.-h.a*f)+h.rgb*f*A;}}
  o=vec4(col,A);oZ=vec4(A/vZ,0.,0.,A);}`;

/* ---------- drops: a point of light far away, a lens near by ---------- */
const DRHEAD=LIT+FLY+`uniform sampler2D uHz,uHzZ;uniform int uN0,uSt;uniform float uGs,uRate,uFade,uLife,uRmin,uRmul,uOdd,uMd;
flat out vec4 vD;flat out vec4 vE;flat out vec3 vA,vF,vG;out vec2 vQ;out float vZ;
void off(){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;vD=vE=vec4(0.);vA=vF=vG=vec3(0.);vQ=vec2(0.);vZ=1.;}
/* puts a drop of radius r at P going at v on the picture: drawn as long as it flies while the shutter is open */
void put(vec3 P,vec3 v,float r,float al,float age,float k,int cv){vec3 rel=(v-uVcam)*uDt*.5;vec4 a=uVP*vec4(P-rel,1.),b=uVP*vec4(P+rel,1.),c=uVP*vec4(P,1.);if(a.w<.06||b.w<.06||abs(c.x)>c.w*1.25||abs(c.y)>c.w*1.3){off();return;}
  vec2 A=a.xy/a.w*uPix*.5,B=b.xy/b.w*uPix*.5,d=B-A;float l=length(d);vec2 t=l>.01?d/l:vec2(0.,1.);float w=r*abs(uProj[1][1])*uPix.y*.5/c.w,Wd=max(w,.60);l=min(l,uPix.x*.07);
  al*=pow(min(1.,w/Wd),1.15)*pow((2.*Wd)/(2.*Wd+l),mix(.62,1.05,smoothstep(1.,4.,Wd)))*smoothstep(.10,.35,c.w)*(1.-smoothstep(2.5,8.,Wd)*smoothstep(1.,3.5,l/Wd))*(1.-(1.-uGs)*smoothstep(5.,13.,Wd*1920./uPix.x));if(al<.004){off();return;}
  vec3 V=normalize(uCam-P),La,Lf;light(P,V,La,Lf);float h=l*.5+Wd+.75;
#ifdef PT
  gl_PointSize=2.*h;gl_Position=c;vQ=vec2(h);
#else
  vec2 q=vec2((cv&1)==1?1.:-1.,(cv&2)==2?1.:-1.),n=vec2(-t.y,t.x),C=c.xy/c.w*uPix*.5+n*q.x*(Wd+.75)+t*q.y*h;gl_Position=vec4(C/(uPix*.5)*c.w,c.z,c.w);vQ=vec2(q.x*(Wd+.75),q.y*h);
#endif
  /* what one small drop shows of the world: one bit of it, always the same */
  float q1=H(int(k*65535.),31),q2=H(int(k*65535.),32)*6.283,dl=q1*1.15;vec3 rd=normalize(-V*cos(dl)-(uRt*cos(q2)+uUp*sin(q2))*sin(dl)),e=env(rd,5.);
  vA=mix(La*(.85+1.3*q1),e,.25);vF=Lf*(.45+4.2*k*k*k);vA=mix(vA,vA*uMudC*.8,uMd);vF=mix(vF,vF*uMudC,uMd);float fg=1.-exp(-uFogDen*c.w*.8);vA=mix(vA,uFogCol,fg);vF*=1.-fg;
  vG=glowC(glowAt(age)*(.30+1.9*k*k));
  if(uIn<.5){vec2 q=c.xy/c.w*.5+.5;vec4 h=textureLod(uHz,q,0.);if(h.a>.004){float f=smoothstep(1.05,1.6,c.w*textureLod(uHzZ,q,0.).r/h.a),g=1.-h.a*f;vA=vA*g+h.rgb*f;vF*=g;vG*=g;}}   /* haze nearer than the drop */
  vD=vec4(t,l*.5,Wd);vE=vec4(V,al*uFade);vZ=c.w;}
`;
const DRV=DRHEAD+`void main(){
#ifdef PT
  int id=gl_VertexID,cv=0;
#else
  int id=gl_VertexID>>2,cv=gl_VertexID&3;
#endif
  int n=(uN0-id)*uSt;float t0=float(n)/uRate,t=uS-t0;if(t<=0.||t>uLife){off();return;}
  E q=em(t0);if(q.w<.01){off();return;}
  float a=H(n,0),b=H(n,1),c=H(n,2),d=H(n,3),z=H(n,4),f=H(n,5),wT=wetT(q)*(uWh.x<0.?.50:.40),wS=wetS(q)*(1.-(uWh.x<0.?.46:.16));int k=int(uWh.w)*20;
  bool tail=a<wT;if(!tail&&a>wT+wS){off();return;}
  /* the water comes off in clots and strings, not evenly: what leaves together flies together */
  float g1=N1(q.m*.62,k+15),g2=N1(q.m*3.1,k+16);if(d>(.16+1.25*g1*g2+.30*g2)*uKn.y){off();return;}
  vec3 v;float kd,al=1.;
  if(tail){float th=c*.92+.08*f;/* off the tread's blocks, one arc after the other */float x=q.m*3.6,fx=fract(x);t0-=(fx-.5)*.75/3.6/max(q.v+.4*q.sp,2.);t0=min(t0,uS);t=uS-t0;q=em(t0);v=vTail(q,.10+.90*th*cutR(q.m,uWh.w+.74,1.),(b+f-1.)*1.3)*(.78+.34*z);q.p.xz+=vec2(-q.h.y,q.h.x)*(b-.5)*.30;q.p.y+=.04+.30*th;kd=1.9*(.45+1.3*(1.-z)*(1.-z));}
  else{float dm,e;finger(q.m,k,dm);bool rim=c<.62;if(rim){t0+=dm*(.55+.42*d)/max(q.v+.4*q.sp,2.);t=uS-t0;if(t<=0.){off();return;}q=em(t0);e=.72+.46*b*(.5+.5*f);}else e=sqrt(b)*.96+.02;e*=cutR(q.m,uWh.w+(f<.36?1.08:0.),1.);
    int ly=f<.36?1:0;v=vSheet(q,e,ly)*(.93+.16*z);kd=airS(q)*(.42+1.15*(1.-z)*(1.-z));al=rim?1.:.75*smoothstep(.02,.22,t);}
  vec3 jit=vec3(H(n,6),H(n,7),H(n,8))-.5;v+=jit*(.35+.055*length(v));
  float r=min(uRmin*pow(max(1.-z*.997,1e-4),-.50),uRmin*13.)*uRmul;r=min(r,max(.0105,uRmin*2.5));
  vec3 P=fly(q.p,v,kd,t);if(P.y<uLev){off();return;}al*=smoothstep(0.,.02,t)*smoothstep(uLife,uLife*.8,t);if(((uN0-id)&1)==1)al*=uOdd;
  put(P,flyV(v,kd,t),r,al,t,H(n,9),cv);}`;
/* drops worked out by the film (bursts, crowns): two dots of a picture each. p r, v alpha; the age in the third */
const DXV=DRHEAD+`uniform highp sampler2D uExt;void main(){
#ifdef PT
  int id=gl_VertexID,cv=0;
#else
  int id=gl_VertexID>>2,cv=gl_VertexID&3;
#endif
  ivec2 u=ivec2((id%128)*2,id/128);vec4 a=texelFetch(uExt,u,0),b=texelFetch(uExt,u+ivec2(1,0),0);float k=floor(b.w)/1000.,al=fract(b.w)*1.0001;put(a.xyz,b.xyz,a.w,al,k<0.?1.:mod(k*10.,1.)*2.,H(id*7+int(a.w*1e6),9),cv);}`;
const DRF=LIT+OUT+`flat in vec4 vD;flat in vec4 vE;flat in vec3 vA,vF,vG;in vec2 vQ;in float vZ;uniform sampler2D uScn2;uniform float uMd;${SOFT}
void main(){
#ifdef PT
  vec2 s=vec2(gl_PointCoord.x-.5,.5-gl_PointCoord.y)*2.*vQ.x,p=vec2(dot(s,vec2(-vD.y,vD.x)),dot(s,vD.xy));
#else
  vec2 p=vQ;
#endif
  float L=vD.z,Wd=vD.w,al=vE.w,y=max(abs(p.y)-L,0.)*sign(p.y),d=length(vec2(p.x,y)),cov=saturate(Wd-d+.5);cov*=1.-.95*smoothstep(.25,1.,abs(p.y)/(L+Wd))*smoothstep(.5,2.5,L/Wd);if(cov*al<.003)discard;
  float a=cov*al*soft(vZ,.05);vec3 c=vA+vF;
  if(Wd>1.7){float k=smoothstep(1.7,3.4,Wd);vec2 q=vec2(p.x,y)/Wd,sd=vec2(-vD.y,vD.x)*q.x+vD.xy*q.y;float r=min(length(sd),.985),dl=2.*(asin(r)-asin(r*.752));vec3 V=vE.xyz,rad=uRt*sd.x+uUp*sd.y;rad-=V*dot(rad,V);rad/=max(length(rad),1e-4);vec3 rd=normalize(-V*cos(dl)-rad*sin(dl)),N=V*sqrt(1.-r*r)+rad*r,rl=reflect(-V,N);
    /* the world upside down: the picture itself where it can be found there, else the sky */
    float F=p5(sqrt(1.-r*r)),lod=clamp(6.5-log2(Wd),3.,6.);vec3 w=env(rd,lod);
    if(uIn<.5){vec2 g=gl_FragCoord.xy/uOutRes-sd*Wd/uOutRes*1.-sd*(.10+.55*r*r)*vec2(uOutRes.y/uOutRes.x,1.);float in_=smoothstep(0.,.08,min(min(g.x,1.-g.x),min(g.y,1.-g.y)));if(in_>0.)w=mix(w,textureLod(uScn2,g,clamp(6.8-log2(Wd),1.5,5.5)).rgb,in_*.8);}
    float sg=max(dot(rd,uSunDir),0.),sr=max(dot(rl,uSunDir),0.);
    vec3 b=w*(1.-F)*(1.-.35*r*r)+env(rl,lod)*F*1.6+uSunCol*(pow(sg,60.)*3.+pow(sr,300.)*9.)+vF*(.25+2.2*pow(max(1.-r,0.),3.))+vA*.12;b=mix(b,(vA+vF*.6)*(.30+.62*max(dot(N,normalize(vec3(0.,1.,0.)+V*.7)),0.))+env(rl,6.)*min(F-.01,.22)*.9+uSunCol*pow(sr,60.)*.8,uMd*.97);c=mix(c,b,k);a*=mix(1.,.96,k);
    c+=vG*(k*(.4+1.4*pow(max(1.-r,0.),1.5)));c+=vG*(1.-k);}
  else c+=vG;
  o=vec4(c*a,a);oZ=vec4(a/vZ,0.,0.,a);}`;

/* ---------- ropes: strings of water that neck and break into beads ---------- */
const ROV=LIT+FLY+`uniform int uN0,uSt;uniform float uRate,uFade,uLife,uOdd,uMd;flat out vec4 vD;out vec4 vQ;flat out vec3 vA,vF,vG,vVw;out float vZ;
#define J 9
void off(){gl_Position=vec4(2.,2.,2.,1.);vD=vQ=vec4(0.);vA=vF=vG=vVw=vec3(0.);vZ=1.;}
/* one string: water that left at one moment, its tip thrown a little harder than its foot */
vec3 at(int n,float x,float t0,float s,out vec3 v){float a=H(n,0),b=H(n,1),f=H(n,5);t0+=(x*(f-.5)+.10*sin(x*2.2+b*6.))*.010;E q=em(t0);
  if(s>1.5){v=vTail(q,.10+.85*a,(b-.5)*1.6)*(.80+.10*f+x*(.05+.16*b*b));q.p.y+=.04+.3*a;}else v=vSheet(q,(.84+.14*a+x*(.05+.17*b*b))*cutR(q.m,uWh.w+(f<.30?1.08:0.),1.),f<.30?1:0);return fly(q.p,v,s>1.5?1.9:airS(q),uS-t0);}
void main(){int id=gl_VertexID/(J*2),j=(gl_VertexID-id*J*2)>>1;float side=(gl_VertexID&1)==1?1.:-1.;int n=(uN0-id)*uSt;float t0=float(n)/uRate,t=uS-t0;if(t<=0.||t>uLife){off();return;}
  E q=em(t0);float d=H(n,3),z=H(n,4),cc=H(n,2),wT=wetT(q)*(uWh.x<0.?.45:.1),wS=wetS(q)*(uWh.x<0.?.55:.9);float s;if(cc<wT)s=2.;else if(cc<wT+wS)s=0.;else{off();return;}
  if(d>(.12+.80*N1(q.m*.62,int(uWh.w)*20+15))*uKn.y){off();return;}
  if(s<.5){float dm;finger(q.m,int(uWh.w)*20,dm);t0+=dm*(.75+.25*d)/max(q.v+.4*q.sp,2.);t=uS-t0;if(t<=.0){off();return;}}
  float x=float(j)/float(J-1);vec3 v,v2,P=at(n,x,t0,s,v),Q=at(n,x+.06,t0,s,v2);
  vec4 c=uVP*vec4(P,1.),c2=uVP*vec4(Q,1.);if(c.w<.08||c2.w<.08){off();return;}vec2 A=c.xy/c.w*uPix*.5,B=c2.xy/c2.w*uPix*.5,T=B-A;float l=length(T);T=l>.001?T/l:vec2(0.,1.);vec2 N=vec2(-T.y,T.x);
  float r=(.0024+.0070*z*z*z)*(1.15-.5*x)*(1.-smoothstep(uLife*.45,uLife,t))*smoothstep(.0,.03,t),px=abs(uProj[1][1])*uPix.y*.5/c.w,w=r*px,Wd=max(w,.62);
  /* smeared sideways by as much as it moves across itself while the shutter is open */
  vec3 rel=(v-uVcam)*uDt;vec4 c3=uVP*vec4(P+rel,1.);vec2 M=c3.xy/max(c3.w,.05)*uPix*.5-A;float bl=min(abs(dot(M,N)),uPix.x*.05),hw=Wd+bl*.5;
  float al=min(1.,w/Wd)*pow(Wd/hw,.85)*(1.-smoothstep(.06,.17,length(rel)))*(1.-smoothstep(3.,9.,hw)*smoothstep(.4,1.6,bl/Wd))*uFade*smoothstep(-.005,.03,P.y-uLev)*smoothstep(.30,1.1,c.w/max(uProj[1][1]*.4,1.));if(((uN0-id)&1)==1)al*=uOdd;if(al<.004)al=0.;
  vec3 V=normalize(uCam-P);light(P,V,vA,vF);vA=mix(vA,vA*uMudC,uMd);vF=mix(vF,vF*uMudC,uMd);vG=glowC(glowAt(t)*(.8+1.4*z));vVw=V;
  float nb=2.+floor(3.*H(n,6));vD=vec4(N,smoothstep(.02,.20,t)*(.6+.6*H(n,7)),6.2831853*H(n,8));vQ=vec4(side*(hw+.75)/hw,x*nb,al,hw);vZ=c.w;gl_Position=vec4((A+N*side*(hw+.75))/(uPix*.5)*c.w,c.z,c.w);}`;
const ROF=LIT+OUT+`flat in vec4 vD;in vec4 vQ;flat in vec3 vA,vF,vG,vVw;in float vZ;uniform float uMd;${SOFT}
void main(){if(abs(vQ.x)>1.6||vZ<.05||vQ.z>1.01)discard;float x=vQ.y,hw=vQ.w,ends=smoothstep(0.,.35,x)*1.;float s_=2.*fract(x+vD.w*.159)-1.,w=mix(.72,sqrt(max(1.-s_*s_*1.35,0.)),clamp(vD.z,0.,1.))*ends;float y=clamp(vQ.x/max(w,.001),-1.,1.),cov=saturate((w-abs(vQ.x))*hw+.5)*step(.02,w);float a=cov*vQ.z*soft(vZ,.05);if(a<.003)discard;
  vec3 c=(vA+vF*1.2)*(.75+.5*(1.-y*y));float k=smoothstep(1.6,3.5,hw*w);if(k>0.){y=clamp(y,-.98,.98);vec3 V=normalize(vVw),S=uRt*vD.x+uUp*vD.y;S=normalize(S-V*dot(S,V));vec3 N=V*sqrt(1.-y*y)+S*y;float dl=2.*(asin(abs(y))-asin(abs(y)*.752))*sign(y);vec3 rd=normalize(-V*cos(dl)-S*sin(dl)),rl=reflect(-V,N);float F=p5(sqrt(1.-y*y));
    vec3 b=env(rd,4.5)*(1.-F)+env(rl,4.5)*F*1.5+uSunCol*(pow(max(dot(rd,uSunDir),0.),50.)*2.5+pow(max(dot(rl,uSunDir),0.),200.)*6.)+vF*(.35+1.2*(1.-abs(y)))+vA*.15;b=mix(b,c,uMd*.85);c=mix(c,b,k);}
  c+=vG*(.35+1.0*(1.-abs(vQ.x)));o=vec4(c*a,a);oZ=vec4(a/vZ,0.,0.,a);}`;

/* ---------- clods: solid mud. A shape is stretched along its way by as much as it moves while the shutter is open, and thins out by as much ---------- */
const CLV=LIT+FLY+`layout(location=0) in vec4 aP;layout(location=1) in vec3 aN;layout(location=2) in vec4 iA;layout(location=3) in vec4 iB;layout(location=4) in vec4 iC;layout(location=5) in vec4 iD;out vec3 vN,vP,vL;flat out vec3 vA,vF,vG;flat out vec2 vK;out float vZ,vO;
void main(){vec4 q=iC;vec3 s=iD.xyz,p=aP.xyz*s*iA.w;/* the long ones are bent */p.y+=iA.w*.35*(s.x-1.)*cos(p.x/(iA.w*s.x)*1.6+iD.w*6.);vec3 n=normalize(aN/s);p+=2.*cross(q.xyz,cross(q.xyz,p)+q.w*p);n+=2.*cross(q.xyz,cross(q.xyz,n)+q.w*n);
  vec3 rel=(iB.xyz-uVcam)*uDt;float l=length(rel),r=iA.w*1.1;vec3 dir=l>1e-6?rel/l:vec3(0.,1.,0.);p+=dir*(l*.5)*clamp(dot(p,dir)/r*3.,-1.,1.);vec3 P=iA.xyz+p;vP=P;vN=n;vL=aP.xyz*2.3+iD.w*17.;vO=aP.w;
  vec3 V=normalize(uCam-iA.xyz);light(iA.xyz,V,vA,vF);vG=glowC(iB.w);vK=vec2(pow(2.*r/(2.*r+l),.8)*smoothstep(uLev-.01,uLev+.02,iA.y),iA.w*abs(uProj[1][1])*uPix.y*.5);vec4 c=uVP*vec4(P,1.);vZ=c.w;vK.y/=c.w;vK.x*=min(1.,vK.y/.5)*smoothstep(.12,.4,c.w);gl_Position=c;}`;
const CLF=GL.NOISE+LIT+OUT+`in vec3 vN,vP,vL;flat in vec3 vA,vF,vG;flat in vec2 vK;in float vZ,vO;${SOFT}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
void main(){float a=vK.x*soft(vZ,.04);if(a<.01)discard;vec3 N=normalize(vN),V=normalize(uCam-vP);float g=.5,k=smoothstep(6.,16.,vK.y);if(k>0.){float b=n3(vL*3.)*.6+n3(vL*7.5)*.4;g=mix(.5,b,k);vec3 e=vec3(dFdx(b),dFdy(b),0.)*vK.y*.095*k;N=normalize(N-uRt*e.x-uUp*e.y);}
  float nv=saturate(dot(N,V)),F=.02+p5(nv);vec3 R=reflect(-V,N),al=uMudW*(.75+.5*g)*mix(.55,1.1,vO);
  vec3 c=al*(mix(uAmbDn+uGnd*.6,uAmbUp,N.y*.5+.5)*1.2+uSunCol*max(dot(N,uSunDir),0.)*.32+vF*2.2)*(.6+.4*vA/max(vA,vec3(1e-5)));
  /* wet: it shines where it looks at the sky or a lamp */
  c+=env(R,5.)*F*(.35+.65*g)*1.1+uSunCol*pow(max(dot(R,uSunDir),0.),40.)*.9*g+vF*(.10+1.6*pow(max(1.-nv,0.),3.));c+=vG*(.25+.75*pow(max(1.-nv,0.),2.));
  c=mix(c,uFogCol+uFogAmb,1.-exp(-uFogDen*vZ*.8));o=vec4(c*a,a);oZ=vec4(a/vZ,0.,0.,a);}`;

/* ---------- one drop falling into still water ---------- a cup of water with a thick lip and little fingers, then a column that rises out of the middle,
   necks and lets a bead go. Both are turned shapes, worked out from the age alone; the far side is drawn first. uD: x z size age, uD2: number, 0 cup 1 column, which half, light */
const ONV=LIT+`uniform vec4 uD,uD2;uniform float uLev;out vec3 vN,vP;flat out vec3 vA,vF,vG;out float vZ,vY,vW;
#define RW 41
vec3 cup(float th,float v){float L=uD.z,k=sqrt(L/.05),t=uD.w/k,sd=uD2.x,x=clamp(t/.135,0.,1.),h=L*.60*sin(3.14159*pow(x,.72)),R=L*(.26+.52*(1.-exp(-t/.055))),n=9.+floor(sd*5.);
  float a=th*n+sd*40.+.5*sin(th*2.+sd*9.),f=pow(.5+.5*cos(a),1.7)*(.75+.35*sin(th*3.+sd*17.)),g=smoothstep(.05,.6,x);h*=.80+.55*f*g+.08*sin(th*2.+sd*30.);float lr=L*(.030+.034*f*f*g)*min(1.,h/(L*.12)),w=L*.016;
  /* from the water outside, up the wall, over the lip, down inside to the middle */
  float y,q;if(v<.42){float s=v/.42;y=h*s*s*(3.-2.*s)*.5+h*s*.5;q=R+w+h*.42*pow(y/max(h,1e-5),1.8)+L*.34*pow(1.-s,3.);if(s>.75)q+=lr*.55*smoothstep(.75,1.,s);}
  else if(v<.62){float s=(v-.42)/.20*3.14159;y=h+lr*sin(s);q=R+h*.42+lr*cos(s)*1.1;}
  else{float s=(v-.62)/.38;y=h*(1.-s)*(1.-s);q=(R-w+h*.42*pow(y/max(h,1e-5),1.8))*(s<.6?1.:mix(1.,0.,(s-.6)/.4))-lr*.55*(1.-smoothstep(0.,.25,s));q=max(q,0.);}
  return vec3(cos(th)*q,y+.0004,sin(th)*q);}
vec3 col(float th,float v){float L=uD.z,k=sqrt(L/.05),t=uD.w-.070*k,sd=uD2.x,H=L*(1.25+.55*sd),U=sqrt(19.62*H),tp=U/9.81*(.82+.2*sd),rb=L*(.100+.03*sd),y,q;if(t<0.)return vec3(0.);
  float yt=U*t-4.905*t*t,gr=smoothstep(0.,.03*k,t),nk=1.-pow(min(t/tp,1.),2.6),wob=.20*exp(-max(t-tp,0.)*9./k)*sin(max(t-tp,0.)*75./k),lean=.10*(sd-.5);
  float yp=U*tp-4.905*tp*tp,tq=max(t-tp,0.),ys=t<tp?yt:yp-rb*2.6-U*.30*tq-4.905*tq*tq*1.4,st=L*.040*(.6+.4*nk);
  if(v<.60){float s=v/.60,tp_=max(t<tp?yt-rb*1.9:ys,0.);y=tp_*s;q=st+L*.26*exp(-y/(L*.15))*min(1.,max(ys,0.)/(L*.25)+.12)*(t<tp?1.:exp(-tq*5./k));q=mix(q,st*max(nk,0.),smoothstep(.55,1.,s)*smoothstep(.3,1.,t/tp));q+=st*.35*sin(y/L*16.-t*20.)*smoothstep(.1,.4,s)*(1.-s);if(t>=tp)q*=sqrt(max(1.-pow(s,6.),0.));q*=gr;}
  else{float s=(v-.60)/.40,a0=t<tp?asin(clamp(st*nk/rb,0.,.9)):0.,a=mix(a0,3.14159,s);y=yt-rb-rb*cos(a)*(1.+wob);q=rb*sin(a)*(1.-wob*.5);if(t<tp){float e=1.-s;q=max(q,0.);y-=rb*.9*e*e*e*(1.-min(t/tp,1.)*.6);}q*=gr;}
  return vec3(cos(th)*max(q,0.)+lean*y,y,sin(th)*max(q,0.));}
vec3 at(float th,float v){return uD2.y<.5?cup(th,v):col(th,v);}
void main(){int i=gl_VertexID/RW,j=gl_VertexID-i*RW;vec3 c0=vec3(uD.x,uLev,uD.y);float far=atan(uCam.z-uD.y,uCam.x-uD.x)+3.14159,th=far+uD2.z*float(i)/48.*3.14159,v=float(j)/float(RW-1),e=.004;
  vec3 p=at(th,v),a=at(th+.03,v)-at(th-.03,v),b=at(th,min(v+e,1.))-at(th,max(v-e,0.));vec3 n=cross(b,a);float l=length(n);vN=l>1e-14?n/l:vec3(0.,v>.8?1.:0.,0.);vP=c0+p;vY=p.y/uD.z;vW=uD2.y<.5?smoothstep(.34,.44,v)*(1.-smoothstep(.60,.70,v)):1.;
  vec3 V=normalize(uCam-vP);light(vP,V,vA,vF);vG=glowC(uD2.w*exp(-uD.w*4.5));vec4 c=uVP*vec4(vP,1.);vZ=c.w;gl_Position=c;}`;
const ONF=LIT+OUT+`in vec3 vN,vP;flat in vec3 vA,vF,vG;in float vZ,vY,vW;uniform vec4 uD,uD2;uniform sampler2D uScn2;uniform float uMd;${SOFT}
void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);float nv=dot(N,V),a=saturate(nv/max(fwidth(nv),1e-4))*soft(vZ,.012);a*=smoothstep(.0,.10,vY)*(uD2.y<.5?.93:1.);if(a<.004)discard;nv=clamp(nv,.02,1.);
  float r=sqrt(1.-nv*nv),dl=2.*(asin(min(r,.985))-asin(min(r,.985)*.752))*mix(.22,1.,vW);vec3 ra=N-V*nv;ra/=max(length(ra),1e-4);vec3 rd=normalize(-V*cos(dl)-ra*sin(dl)),rl=reflect(-V,N),w=env(rd,3.5);
  if(uIn<.5){vec2 sd=vec2(dot(ra,uRt),dot(ra,uUp))*r,g=gl_FragCoord.xy/uOutRes-sd*(.10+.50*r*r)*mix(.25,1.,vW)*vec2(uOutRes.y/uOutRes.x,1.);float in_=smoothstep(0.,.06,min(min(g.x,1.-g.x),min(g.y,1.-g.y)));if(in_>0.)w=mix(w,textureLod(uScn2,g,1.+2.*r).rgb,in_*.85);}
  float F=p5(nv),sg=max(dot(rd,uSunDir),0.),sr=max(dot(rl,uSunDir),0.);
  vec3 c=w*(1.-F)*(1.-.45*r*r*r*vW)*mix(vec3(1.),uMudC*1.3,uMd)+env(rl,3.)*F*1.35+uSunCol*(pow(sg,60.)*2.5+pow(sr,260.)*8.)+vF*(.12+1.6*pow(1.-nv,2.5))+vA*.06;
  c+=vG*(.05+.95*pow(1.-nv,2.2)+.16*vW);o=vec4(c*a,a);oZ=vec4(a/vZ,0.,0.,a);}`;

/* ---------- haze ---------- */
const MIV=LIT+`layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;uniform float uLev;out vec2 vQ,vS;flat out vec3 vA,vF,vG;flat out vec4 vD;out float vZ,vY;
void main(){int v=gl_VertexID;vec2 q=vec2(v==1||v==2||v==4?1.:-1.,v==2||v==4||v==5?1.:-1.);float an=iB.y*6.28+iB.w*(iB.z-.5)*.6;vS=vec2(cos(an)*q.x-sin(an)*q.y,sin(an)*q.x+cos(an)*q.y);vec3 w=iA.xyz+(uRt*q.x+uUp*q.y)*iA.w,V=normalize(uCam-iA.xyz);vec4 c=uVP*vec4(w,1.);vZ=c.w;vY=w.y-uLev;vQ=q;
#ifndef TAU
  light(iA.xyz,V,vA,vF);vG=glowC(exp(-iB.w*2.2)*.16);
#endif
  vD=vec4(iB.x*smoothstep(.5,4.5,c.w),iB.y*7.3,iB.z+iB.y*3.1,iB.w);gl_Position=c;}`;
const MTF=`in vec2 vQ;flat in vec4 vD;out vec4 o;void main(){float r=dot(vQ,vQ);if(r>1.)discard;r=1.-r;o=vec4(vD.x*r*r*1.8);}`;
const MIF=LIT+OUT+`in vec2 vQ,vS;flat in vec3 vA,vF,vG;flat in vec4 vD;in float vZ,vY;uniform sampler2D uNoi;uniform float uMd;${SOFT}
void main(){float r=dot(vQ,vQ);if(r>1.)discard;vec2 p=vS*.13+vD.yz;float n=texture(uNoi,p).b*.62+texture(uNoi,p*2.7+.3).a*.38,b=1.-r;b*=b;float a=vD.x*b*smoothstep(.34,.78,n+.24*b)*1.5*soft(vZ,.5)*smoothstep(0.,.22,vY);if(a<.0015)discard;
  vec3 c=vA*(.72+.42*n+.16*vQ.y)+vF*1.5*(.6+.8*(1.-b));c=mix(c,c*uMudC,uMd*.75)+vG*(.5+n);o=vec4(haze(c,vZ)*a,a);oZ=vec4(a/vZ,0.,0.,a);}`;
const LAYF=`in vec2 vT;layout(location=0) out vec4 o;layout(location=1) out vec4 oZ;uniform sampler2D uSrc,uSrcZ;void main(){o=textureLod(uSrc,vT,0.);if(o.a<.0015)discard;oZ=vec4(textureLod(uSrcZ,vT,0.).r,0.,0.,o.a);}`;
/* the spray's own distance goes into the picture's, where there is enough of it: then the lens keeps it as sharp or as soft as the place it hangs in */
const DEPF=`in vec2 vT;uniform sampler2D uSrc,uSrcZ;uniform float uNear,uFar;void main(){float a=textureLod(uSrc,vT,0.).a;if(a<.30)discard;float z=a/max(textureLod(uSrcZ,vT,0.).r,1e-5);gl_FragDepth=clamp(((uFar+uNear)-2.*uNear*uFar/z)/(uFar-uNear)*.5+.5,0.,1.);}`;

/* ---------- shapes and lists ---------- */
const inst=n=>{const vao=gl.createVertexArray(),b=[0,1].map(()=>gl.createBuffer()),A=new Float32Array(n*4),B=new Float32Array(n*4);gl.bindVertexArray(vao);b.forEach((f,i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,f);gl.bufferData(gl.ARRAY_BUFFER,n*16,gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,0,0);gl.vertexAttribDivisor(i,1);});gl.bindVertexArray(null);
  return {vao,A,B,n:0,max:n,add(x,y,z,s,a,b2,c,d){const i=this.n;if(i>=n)return;this.n++;const o=i*4;A[o]=x;A[o+1]=y;A[o+2]=z;A[o+3]=s;B[o]=a;B[o+1]=b2;B[o+2]=c;B[o+3]=d;},
    put(){if(!this.n)return;b.forEach((f,i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,f);gl.bufferSubData(gl.ARRAY_BUFFER,0,(i?B:A).subarray(0,this.n*4));});},draw(){if(!this.n)return;gl.bindVertexArray(vao);gl.drawArraysInstanced(gl.TRIANGLES,0,6,this.n);gl.bindVertexArray(null);}};};
const idxVao=(n,f)=>{const v=gl.createVertexArray(),b=gl.createBuffer();gl.bindVertexArray(v);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,b);const a=f(n);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,a,gl.STATIC_DRAW);gl.bindVertexArray(null);return {vao:v,n:a.length};};
const QMAX=70000,RMAX=6000,J=9;
const quads=n=>{const a=new Uint32Array(n*6);for(let i=0;i<n;i++){const k=i*6,q=i*4;a[k]=q;a[k+1]=q+1;a[k+2]=q+2;a[k+3]=q+2;a[k+4]=q+1;a[k+5]=q+3;}return a;};
const strips=n=>{const a=new Uint32Array(n*(J-1)*6);let k=0;for(let i=0;i<n;i++)for(let j=0;j<J-1;j++){const q=i*J*2+j*2;a[k++]=q;a[k++]=q+1;a[k++]=q+2;a[k++]=q+2;a[k++]=q+1;a[k++]=q+3;}return a;};
const grid=(c,r)=>()=>{const a=new Uint32Array((c-1)*(r-1)*6);let k=0;for(let i=0;i<c-1;i++)for(let j=0;j<r-1;j++){const q=i*r+j;a[k++]=q;a[k++]=q+1;a[k++]=q+r;a[k++]=q+r;a[k++]=q+1;a[k++]=q+r+1;}return a;};
/* lumps of mud: a ball cut in triangles, dented and pulled by noise; six different ones, coarse and fine */
const NSH=6,lumps=()=>{const t=(1+Math.sqrt(5))/2;let P=[[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]].map(K.nrm),F=[[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]];
  const cut=()=>{const m={},mid=(a,b)=>{const k=a<b?a+'_'+b:b+'_'+a;if(m[k]===undefined){m[k]=P.length;P.push(K.nrm(K.add(P[a],P[b])));}return m[k];};F=F.flatMap(([a,b,c])=>{const x=mid(a,b),y=mid(b,c),z=mid(c,a);return [[a,x,z],[b,y,x],[c,z,y],[x,y,z]];});};
  const n3=(p,k)=>{const i=p.map(Math.floor),f=p.map((v,j)=>{const u=v-i[j];return u*u*(3-2*u);});let s=0;for(let q=0;q<8;q++){const a=q&1,b=q>>1&1,c=q>>2;s+=hsh((i[0]+a)*73+(i[1]+b)*179+(i[2]+c)*283,k)*(a?f[0]:1-f[0])*(b?f[1]:1-f[1])*(c?f[2]:1-f[2]);}return s;};
  const make=()=>{const v=[],id=[];for(let s=0;s<NSH;s++){const base=v.length/7,R0=P.map(p=>{const q=k=>p.map(x=>x*k+9);let r=.62+.62*n3(q(1.3),s*9)+.34*(n3(q(2.9),s*9+1)-.5)+.17*(n3(q(6.1),s*9+2)-.5);return r;}),X_=P.map((p,i)=>p.map((x,a)=>x*R0[i]*(a===1?.80:1))),N=P.map(()=>[0,0,0]);
      for(const [a,b,c] of F){const n=K.cross(K.sub(X_[b],X_[a]),K.sub(X_[c],X_[a]));for(const i of [a,b,c])N[i]=K.add(N[i],n);id.push(a+base,b+base,c+base);}X_.forEach((p,i)=>v.push(...p,cl((R0[i]-.6)*1.6),...K.nrm(N[i])));}
    const vao=gl.createVertexArray(),b=gl.createBuffer(),ib=gl.createBuffer(),q=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,28,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,3,gl.FLOAT,false,28,16);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(id),gl.STATIC_DRAW);gl.bindBuffer(gl.ARRAY_BUFFER,q);gl.bufferData(gl.ARRAY_BUFFER,64*NSH*CMAX,gl.DYNAMIC_DRAW);for(let k=2;k<6;k++){gl.enableVertexAttribArray(k);gl.vertexAttribDivisor(k,1);}gl.bindVertexArray(null);
    return {vao,buf:q,each:F.length*3,D:Array.from({length:NSH},()=>new Float32Array(16*CMAX)),n:new Array(NSH).fill(0)};};
  cut();const lo=make();cut();const hi=make();return [lo,hi];};
const CMAX=1200;

/* ---------- where the trucks have been ---------- */
const DS=1/90,NH=400,PAST=new WeakMap();
/* a truck's way in steps of 1/90 s, counted from the beat outward, so that what is pinned to it stays where it is */
const past=(F,k)=>{let q=PAST.get(F);if(!q)PAST.set(F,q={a:[],b:[]});const g=k<0?-1:1,L=k<0?q.b:q.a,n=Math.abs(k);while(L.length<=n){const i=L.length,c=was(F,g*i*DS),sp=F.f('spin',g*i*DS)||0,p=i?L[i-1]:null,ra=(c.v+.4*Math.max(sp,0)+.3)*DS;L.push({x:c.x,z:c.z,vx:c.vx,vz:c.vz,v:c.v,yaw:p?p.yaw+K.wrap(c.yaw-p.yaw):c.yaw,w:c.w,sp:Math.max(0,sp),m:p?p.m+g*(ra+p.ra)/2:0,ra});}return L[n];};
const V3=[0,0,0],fly=(p,vx,vy,vz,k,t,o)=>{const e=Math.exp(-k*t),f=(1-e)/k,g=9.81/k;o[0]=p[0]+vx*f;o[1]=p[1]+(vy+g)*f-g*t;o[2]=p[2]+vz*f;V3[0]=vx*e;V3[1]=(vy+g)*e-g;V3[2]=vz*e;return o;};
const hard=v=>1.147*(1-Math.exp(-v/13));

W.ext=W.ext||[];W.extM=W.extM||[];
const EXW=256,EXH=200;
const ready=()=>{const key=FILM+HOLE+NOI.length+'/'+RMAX+'/'+QMAX+'/5';if(X.key===key)return;for(const k of ['film','hole','noi','his','ext'])if(X[k])G.del(X[k]);
  X.film=bake('film',1024,FILM);X.hole=bake('holes',1024,HOLE);X.noi=bake('noise',512,NOI);X.his=G.texture(NH,12,'rgba32f',{filter:'nearest'});X.H=new Float32Array(NH*12*4);X.ext=G.texture(EXW,EXH,'rgba32f',{filter:'nearest'});X.E=new Float32Array(EXW*EXH*4);
  X.quad=idxVao(QMAX,quads);X.rope=idxVao(RMAX,strips);X.g0=idxVao(0,grid(120,33));X.g1=idxVao(0,grid(64,9));X.gt=idxVao(0,grid(40,7));X.gc=idxVao(0,grid(150,15));X.go=idxVao(0,grid(49,41));X.mist=inst(4200);X.lump=lumps();X.vao=gl.createVertexArray();X.key=key;};
/* the strongest lamps for a truck's spray, headlights among them */
const lampsFor=(U,c)=>{const L=[],D=U.uDyn,add=(q,k)=>{const d=Math.hypot(q[0]-c[0],q[1]-c[1],q[2]-c[2]);if(d<q[3]+4)L.push([lum([q[4],q[5],q[6]])*k/(d*d+3),q]);};for(let i=0;i<U.uNDyn;i++)add(Array.from(D.subarray?D.subarray(i*12,i*12+12):D.slice(i*12,i*12+12)),1);
  const h=U.uHL;if(h&&h[3]>0)add([(h[0]+h[4])/2,(h[1]+h[5])/2,(h[2]+h[6])/2,h[19],h[16]*.6,h[17]*.6,h[18]*.6,1,h[8],h[9],h[10],.80],1);L.sort((a,b)=>b[0]-a[0]);const n=Math.min(7,L.length),o=new Float32Array(84);for(let i=0;i<n;i++)o.set(L[i][1],i*12);return {n,o};};

const build=(S,p)=>{ready();const s=K.s,U=R.U,Y=p.lev,X0=RO[0],Z0=RO[2],o=[0,0,0],q0=[0,0,0],eye=[S.cam.pos[0]+X0,S.cam.pos[1],S.cam.pos[2]+Z0],big=p.big??1,mud=cl(p.dirt??p.mud??0),fine=p.fine??1,M=X.mist,sb=Math.sqrt(big);M.n=0;let ne=0;const EX=X.E;
  /* while the shutter is open this much of the stunt's time goes by. (With K.subs a picture is several, each with its own short shutter.) */
  const sub=window.__lens&&window.__lens.pass&&window.__lens.pass.n>1,gap=K.T-(W.pT??-9),sp=K.shot?K.speedAt(K.shot,K.T):1;W.dt=sp*(K.shutter??.5)*(sub&&gap>0&&gap<.06?gap:1/30)*mix(.22,1,ss(.12,.75,sp))*(p.shut??.35);   /* (water is filmed with a short shutter, and slow motion with a very short one: there drops are round) */
  {const h=sp*(gap>1e-5&&gap<.06?gap:1/30);X.gs=p.glass??.7*(1-ss(.25,.85,sp));W.vc=W.pe&&!S.cut&&K.T>W.pT&&gap<.06&&h>1e-6?[0,1,2].map(i=>(eye[i]-W.pe[i])/h):[0,0,0];W.pe=eye;W.pT=K.T;}
  const px=R.H/2*Math.abs(U.uProj[5]);   /* dots a metre is wide at a distance of a metre */
  const drop=(x,y,z,r,vx,vy,vz,a,age)=>{if(ne>=EXW/2*EXH)return;const i=ne++*8;EX[i]=x-X0;EX[i+1]=y;EX[i+2]=z-Z0;EX[i+3]=r;EX[i+4]=vx;EX[i+5]=vy;EX[i+6]=vz;EX[i+7]=Math.floor(cl(age*.5,0,.999)*100)+cl(a,0,.99);};
  /* ---- the trucks ---- */
  const T=[];X.list=T;for(const l of X.lump)l.n.fill(0);
  if(p.spray>0||p.mist>0)K.F.slice(0,6).forEach((F,fi)=>{const k0=Math.floor(s/DS)-NH+3;let any=false;for(let i=0;i<NH;i++){const q=past(F,k0+i),a=(fi*2*NH+i)*4,b=((fi*2+1)*NH+i)*4,A=X.H;A[a]=q.x-X0;A[a+1]=q.z-Z0;A[a+2]=q.vx;A[a+3]=q.vz;A[b]=q.yaw;A[b+1]=q.w;A[b+2]=q.sp;A[b+3]=q.m;if(q.w>.01&&(q.v>3||q.sp>2))any=true;}
    if(!any)return;const c0=was(F,s),far=Math.max(2.5,Math.hypot(c0.x-eye[0],eye[1]-.8,c0.z-eye[2]));if(far>900)return;const ppm=px/far;T.push({F,fi,k0,far,ppm,c:[c0.x-X0,Y+.8,c0.z-Z0],lp:lampsFor(U,[c0.x-X0,Y+.8,c0.z-Z0])});
    const at=t=>{const u=t/DS,i=Math.floor(u),f=u-i,a=past(F,i),b=past(F,i+1),y=mix(a.yaw,b.yaw,f);return {x:mix(a.x,b.x,f),z:mix(a.z,b.z,f),vx:mix(a.vx,b.vx,f),vz:mix(a.vz,b.vz,f),v:mix(a.v,b.v,f),c:Math.cos(y),d:-Math.sin(y),w:mix(a.w,b.w,f),sp:mix(a.sp,b.sp,f),m:mix(a.m,b.m,f)};};
    WHEELS.forEach((wh,wi)=>{const side=wh[1]<0?-1:1,front=wi<2,sd=fi*100+wi*10,ox=wh[0]+(front?.10:-.16),oz=wh[1]+side*.13;
      /* haze: thrown up with the rest, soon stopped by the air, then it drifts with the wind, sinks a little and thins out */
      if(p.mist>0){const st=far>90?2:1,RATE=(front?24:40)/st,LM=3.9,n0=Math.ceil((s-LM)*RATE),n1=Math.floor(s*RATE);for(let n=n0;n<=n1;n++){const t=s-n/RATE;if(t<=0)continue;const q=at(s-t),a=hsh(n,sd+31),b=hsh(n,sd+32),c=hsh(n,sd+33),e=hsh(n,sd+34),L=1.7+2.2*a,u=t/L;if(u>=1||q.w<.05)continue;
          const rx=-q.d*side,rz=q.c*side,sl=(q.vx*rx+q.vz*rz)/Math.max(q.v,.5),lead=ss(.12,.6,sl),h=hard(q.v),tl=!front&&e<.6*ss(2,11,q.sp);let vx,vy,vz;
          if(tl){const U_=(1.5*Math.pow(big,1.43)*h+.23*Math.min(q.sp,22)*Math.pow(big,1.15))*(.5+.7*b),th=.3+.95*c,bk=(.3*q.v+.5*q.sp)*Math.cos(th);vx=q.vx*.62-q.c*bk+rx*(a-.4);vz=q.vz*.62-q.d*bk+rz*(a-.4);vy=U_*Math.sin(th);}
          else{const O=4*big**1.08*h*(.2+.8*a);vx=q.vx*mix(.3,.7,lead)+rx*O;vz=q.vz*mix(.3,.7,lead)+rz*O;vy=3.2*Math.pow(big,1.45)*h*(1+.5*lead)*b;}
          const k=2.2,f=(1-Math.exp(-k*t))/k,dr=Math.max(0,t-.2+.2*Math.exp(-t*5)),x=q.x+q.c*ox-q.d*oz+vx*f+p.wind[0]*.9*dr,z=q.z+q.d*ox+q.c*oz+vz*f+p.wind[1]*.9*dr,am=q.w*Math.max(ss(4,17,q.v),tl?ss(3,12,q.sp):0),sz=(.24+.18*h)*(1+a*.5)+.68*Math.sqrt(t)*(.55+.45*sb)*(.7+.5*c),y=Math.max(Y+.10+vy*f-.12*t*t*.5,Y+sz*.30);
          M.add(x-X0,y,z-Z0,sz,.145*Math.min(1.4,p.mist)*st**.5*am*cl(t*9)*Math.pow(1-u,1.35)*(front?.75:1)*(.70+.50*vn1(n*.11,sd+9)),b,c,t);}}
      /* clods: the plough turns a few up, the driven tread throws them in arcs */
      if(mud>.02&&far<60&&p.spray>0){const RATE=(front?170:360)*mud*(.35+.65*mud)*Math.min(1.5,p.spray),LC=1.5,n0=Math.ceil((s-LC)*RATE),n1=Math.floor(s*RATE);for(let n=n0;n<=n1;n++){let t=s-n/RATE;if(t<=0)continue;let q=at(s-t);const a=hsh(n,sd+51),b=hsh(n,sd+52),c=hsh(n,sd+53),e=hsh(n,sd+54),f=hsh(n,sd+55),wT=q.w*cl(.3*ss(7,22,q.v)+.85*ss(2,11,q.sp))*(front?.3:.8),wS=q.w*ss(5,14,q.v)*(front?.6:.2);
          let vx,vy,vz,y0=.02,tl=a<wT;if(!tl&&a>wT+wS)continue;const rx=-q.d*side,rz=q.c*side,g=vn1(q.m*.62,sd+15);if(hsh(n,sd+56)>.25+1.1*g)continue;
          if(tl){const U_=(2.0*Math.pow(big,1.18)*hard(q.v)+.30*Math.min(q.sp,22)*big**.92)*(.48+.55*vn1(q.m*.6,sd+16)+.3*vn1(q.m*2.1,sd+17))*(.62+.5*b),th=.22+.98*c,bk=(.3*q.v+.5*q.sp)*Math.cos(th);vx=q.vx*.62-q.c*bk+rx*(e-.35)*1.6;vz=q.vz*.62-q.d*bk+rz*(e-.35)*1.6;vy=U_*Math.sin(th);y0=.05+.3*c;}
          else{const sl=(q.vx*rx+q.vz*rz)/Math.max(q.v,.5),lead=ss(.12,.6,sl),O=(1.5+4.5*b)*sb*hard(q.v);vx=q.vx*mix(.3,.8,lead)+rx*O;vz=q.vz*mix(.3,.8,lead)+rz*O;vy=(1+3.6*c)*Math.pow(big,.75)*hard(q.v)*(1+.5*lead);}
          vx+=(e-.5)*1.4;vz+=(f-.5)*1.4;q0[0]=q.x+q.c*ox-q.d*oz;q0[1]=Y+y0;q0[2]=q.z+q.d*ox+q.c*oz;fly(q0,vx,vy,vz,.45,t,o);if(o[1]<Y-.03)continue;
          const r=.006+.034*Math.pow(f,4)+.006*e,z=Math.max(.3,Math.hypot(o[0]-eye[0],o[1]-eye[1],o[2]-eye[2])),long=hsh(n,sd+57)<.22?1.8+2.2*b:1+.5*b;clod(o,r,V3,long,n*7+sd,t,px*r/z);}}
    });});
  function clod(P,r,v,long,id,t,pr){const h=hsh(id,3),k=Math.floor(h*NSH*.9999),L=X.lump[pr>9?1:0];if(L.n[k]>=CMAX)return;const A=L.D[k],i=L.n[k]++*16,ax=K.nrm([hsh(id,4)-.5,hsh(id,5)-.5,hsh(id,6)-.5]),w=(4+15*hsh(id,7))*(hsh(id,8)<.5?-1:1)/Math.sqrt(long),an=(6.28*hsh(id,9)+w*t)/2,S_=Math.sin(an),sq=1/Math.sqrt(long);
    A[i]=P[0]-X0;A[i+1]=P[1];A[i+2]=P[2]-Z0;A[i+3]=r;A[i+4]=v[0];A[i+5]=v[1];A[i+6]=v[2];A[i+7]=Math.exp(-t*3.6)*(1-ss(.5,.9,t))*.7;A[i+8]=ax[0]*S_;A[i+9]=ax[1]*S_;A[i+10]=ax[2]*S_;A[i+11]=Math.cos(an);A[i+12]=long;A[i+13]=sq*(.8+.4*hsh(id,10));A[i+14]=sq*(.8+.4*hsh(id,11));A[i+15]=hsh(id,12);}
  /* ---- crowns: where something came down ---- */
  X.crowns=[];X.tiny=[];
  for(const h of falls(s)){const t1=s-h.at;if(t1>1.8)continue;if(h.q<.08){const L=.42*Math.sqrt(h.q),k=Math.sqrt(L/.05),sd=(h.seed*7.13)%1,N0=Math.hypot(h.x-eye[0],Y-eye[1],h.z-eye[2]);if(p.spray<=0||t1>.85*k||L*px/N0<2)continue;X.tiny.push({h,t:t1,L,sd,d:N0});
      const n1=9+Math.floor(sd*5),so=Math.floor(h.seed*977);for(let n=0;n<n1*3;n++){const a=hsh(n,so),b=hsh(n,so+1),c=hsh(n,so+2),t=t1-(.022+.05*c)*k;if(t<=0)continue;const an=(Math.round(a*n1)*TA-sd*40)/n1+(b-.5)*.10,R0=L*(.40+.45*c),u_=(.40+.55*b)*Math.sqrt(9.81*L)*(1.2-.4*c),v_=(.55+.75*c)*Math.sqrt(19.62*L*.75);q0[0]=h.x+Math.cos(an)*R0;q0[1]=Y+L*.45*(.5+c);q0[2]=h.z+Math.sin(an)*R0;fly(q0,Math.cos(an)*u_,v_,Math.sin(an)*u_,.8,t,o);if(o[1]<Y)continue;drop(o[0],o[1],o[2],L*(.010+.030*Math.pow(hsh(n,so+3),2.2)),V3[0],V3[1],V3[2],.98,t);}
      continue;}const hv=[h.v[0]*.42,h.v[1]*.42],q=Math.min(h.q*1.5,5)*Math.min(big,1.6),sq=Math.sqrt(q),sd=Math.floor(h.seed*97),near=Math.hypot(h.x-eye[0],h.z-eye[2]);
    if(p.spray>0&&near<300){X.crowns.push({h,q,t:t1,hv});
      const N=Math.min(7000,Math.floor(3000*q*Math.min(1.5,p.spray)));for(let n=0;n<N;n++){const a=hsh(n,sd+1),b=hsh(n,sd+2),c=hsh(n,sd+3),e=hsh(n,sd+4),t=t1-.10*sq*c;if(t<=0)continue;const ph=a*TA,fi=Math.round(ph*(9+Math.floor(sq*5))/TA+hsh(n,sd+5)*.3)/(9+Math.floor(sq*5))*TA,an=b<.6?fi+(a*37%1-.5)*.10:ph,nn=cl(.5+.34*Math.sin(an*3+sd)+.16*Math.sin(an*7+sd*1.7)+.12*Math.sin(an*17+sd*2.3)),out=(.6+4.2*sq)*(.2+.95*b)*(.5+nn),up=(1.0+5.0*sq)*(.10+.75*c*(.35+.65*e)+.25*(1-b))*(.5+nn);q0[0]=h.x+Math.cos(an)*.2*sq;q0[1]=Y;q0[2]=h.z+Math.sin(an)*.2*sq;fly(q0,Math.cos(an)*out+hv[0],up,Math.sin(an)*out+hv[1],1.0+2.0*(1-e)*(1-e),t,o);if(o[1]<Y)continue;drop(o[0],o[1],o[2],.0019*Math.min(8,Math.pow(1-e*.99,-.52)),V3[0],V3[1],V3[2],.95*ss(1.8,1.3,t1),t);}
      if(mud>.02)for(let n=0;n<Math.min(260,90*q*mud);n++){const a=hsh(n,sd+21),b=hsh(n,sd+22),c=hsh(n,sd+23),e=hsh(n,sd+24),t=t1-.08*sq*c;if(t<=0)continue;const an=a*TA,out=(.5+3.2*sq)*(.2+.9*b),up=(1+4.4*sq)*(.2+.8*c);q0[0]=h.x+Math.cos(an)*.2*sq;q0[1]=Y;q0[2]=h.z+Math.sin(an)*.2*sq;fly(q0,Math.cos(an)*out+hv[0],up,Math.sin(an)*out+hv[1],.45,t,o);if(o[1]<Y-.02)continue;const r=.006+.032*Math.pow(e,4);clod(o,r,V3,hsh(n,sd+25)<.25?1.8+2*b:1+.5*b,n*13+sd,t,px*r/Math.max(.3,Math.hypot(o[0]-eye[0],o[1]-eye[1],o[2]-eye[2])));}}
    if(p.mist>0)for(let n=0;n<Math.min(22,9*q+3);n++){const a=hsh(n,sd+11),b=hsh(n,sd+12),t=t1-.05*b;if(t<=0||t>1.8)continue;const f=(1-Math.exp(-2.6*t))/2.6,an=a*TA,sz=(.25+.55*Math.sqrt(t))*(.7+.5*sq);M.add(h.x+(Math.cos(an)*2.2*sq*b+h.v[0]*.35)*f-X0,Y+sz*.3+(1+2.6*sq)*b*f,h.z+(Math.sin(an)*2.2*sq*b+h.v[1]*.35)*f-Z0,sz,.17*p.mist*Math.min(1,q)*cl(t*12)*Math.pow(1-t/1.8,1.5),b,a,t);}}
  /* single drops on their way down */
  for(const d of X.fall||[]){const t=d.at-s,H=d.h;if(t<=0||t>Math.sqrt(H/4.905))continue;const v=Math.sqrt(19.62*H),y=Y+v*t-4.905*t*t;drop(d.p[0],y+d.r,d.p[1],d.r,0,-(v-9.81*t),0,.99,2);}X.fall=[];
  /* what the film threw in by hand */
  W.ext=W.ext.filter(e=>s-e.at<e.life&&e.at<=s+.001);for(const e of W.ext){const t=s-e.at;fly(e.p,e.v[0],e.v[1],e.v[2],e.k,t,o);if(o[1]<Y)continue;drop(o[0],o[1],o[2],e.size,V3[0],V3[1],V3[2],e.a*cl((e.life-t)*4),t);}
  W.extM=W.extM.filter(e=>s-e.at<e.life&&e.at<=s+.001);for(const e of W.extM){const t=s-e.at,f=(1-Math.exp(-2.4*t))/2.4;M.add(e.p[0]+e.v[0]*f+p.wind[0]*.7*t-X0,Math.max(Y+.2,e.p[1]+e.v[1]*f),e.p[2]+e.v[2]*f+p.wind[1]*.7*t-Z0,e.size*(1+2.2*t),.16*p.mist*cl(t*8)*(1-t/e.life),e.r,1-e.r,t);}
  M.put();if(T.length)G.upload(X.his,X.H);X.ne=ne;if(ne)G.upload(X.ext,EX.subarray(0,EXW*4*Math.ceil(ne*2/EXW)),0,0,EXW,Math.ceil(ne*2/EXW));
  X.on=T.length||X.crowns.length||X.tiny.length||ne||M.n;X.p={big,mud,fine,mudK:Math.pow(mud,.6)};if(!X.on)return;
  /* how much spray lies where, small and rough: it shades itself with this */
  const w=Math.max(8,R.W>>3),h=Math.max(8,R.H>>3);if(!X.tau||X.tau.w!==w||X.tau.h!==h){if(X.tau){G.del(X.tau);G.delTarget(X.tauF);}X.tau=G.texture(w,h,'r16f');X.tauF=G.target([X.tau]);}
  X.all=T.length?T.reduce((a,b)=>a.far<b.far?a:b).lp:lampsFor(U,[eye[0]-X0,Y+.5,eye[2]-Z0].map((v,i)=>v+S.cam.fwd?.[i]*4||v));
  G.bind(X.tauF);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.disable(gl.SCISSOR_TEST);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
  if(M.n){const P=common(prog('haze',MIV,MTF,{TAU:1}),p,U,U.uVPnj,0);M.draw();}
  if(T.length&&p.spray>0)sheets(prog('sheet',SHV,TAUF,{TAU:1}),p,U,U.uVPnj,0,true);
  gl.disable(gl.BLEND);};
W.build=build;

/* ---------- drawing ---------- */
const common=(P,p,U,VP,inM,w=R.W,h=R.H)=>{G.use(P);G.set(P,U);const B=R.camBasis,mw=(K.MUD&&K.MUD.wet)||[.105,.070,.045],m=X.p||{},night=lum(U.uSkyHor),gk=p.glow||0,gc=p.glowCol||[.05,.55,1];G.uni(P,'uVP',VP);G.uni(P,'uVPt',R.U.uVPnj);G.uni(P,'uIn',inM);G.uni(P,'uOutRes',[w,h]);G.uni(P,'uPix',[w,h]);G.uni(P,'uLev',p.lev);G.uni(P,'uS',K.s);G.uni(P,'uDt',W.dt);G.uni(P,'uVcam',inM?[W.vc[0],-W.vc[1],W.vc[2]]:W.vc);
  G.uni(P,'uRt',B.r);G.uni(P,'uUp',B.up);G.uni(P,'uGs',X.gs);G.uni(P,'uPxm',h*.5*Math.abs(U.uProj[5]));G.uni(P,'uKn',[m.big,p.spray,m.mud,gk]);G.uni(P,'uMd',m.mudK);G.uni(P,'uGl',[...gc,gk*(p.glowK??1)*(gk?shine(R.U)*.85:0)]);G.uni(P,'uMudW',mw);G.uni(P,'uMudC',mw.map(v=>cl(.07+v*3.5)));
  const sa=p.salt||[.88,.86,.82];G.uni(P,'uGnd',U.uAmbUp.map((v,i)=>v*mix(sa[i]*.30,mw[i]*1.1,m.mud)));G.uni(P,'uCap',.10+1.9*night);G.uni(P,'uAk',1.25+.65*(1-ss(.01,.15,night)));G.uni(P,'uNL',X.all?X.all.n:0);if(X.all)G.uni(P,'uLp',X.all.o);
  G.tex(P,{uHis:X.his,uFilm:X.film,uHole:X.hole,uNoi:X.noi,uTau:X.tau,uExt:X.ext});if(K.skyTex)G.tex(P,{uSkyTex:K.skyTex});
  /* the mirror picture asks for none of these, but something harmless must lie there: what is left over from before may be the very picture being painted, and
     then the graphics program refuses to paint, and the spray has no reflection */
  G.tex(P,inM?{uDepth:X.noi,uScn:X.noi,uScn2:X.noi,uHz:X.noi,uHzZ:X.noi}:{uDepth:R.dT,uScn:R.mbT,uScn2:R.pyr});return P;};
/* the finished haze, for what is painted after it */
const hazed=P=>G.tex(P,{uHz:X.h,uHzZ:X.hz});
/* how bright a thing must shine to be seen under this sky: the same rule as in salt.js, so that water and ground agree */
const shine=U=>{const l=K.L||{};if(l.glow)return l.glow;const q=(lum(U.uSkyHor)+lum(U.uAmbUp))*.5;return cl(2.8*Math.pow(q/.23,.68),.12,6);};
/* one wheel of one truck */
const wheel=(P,q,wi)=>{const wh=WHEELS[wi],side=wh[1]<0?-1:1,front=wi<2;G.uni(P,'uHt',[q.k0,DS,NH,q.fi]);G.uni(P,'uWh',[wh[0]+(front?.10:-.16),wh[1]+side*.13,side,q.fi*4+wi]);};
const lampsOf=(P,q)=>{const l=q.lp||q;G.uni(P,'uNL',l.n);G.uni(P,'uLp',l.o);};
const sheets=(P,p,U,VP,inM,rough)=>{common(P,p,U,VP,inM);rough||inM||hazed(P);G.uni(P,'uFade',Math.min(1.6,p.spray)*(p.sheet??1));for(const q of X.now||X.list){if(q.far>420)continue;lampsOf(P,q);const near=!rough&&!inM&&q.ppm>42,g=rough?X.gt:near?X.g0:X.g1,gr=rough?[40,7]:near?[120,33]:[64,9],life=.80,hc=life/(gr[0]-3);gl.bindVertexArray(g.vao);G.uni(P,'uGr',gr);
    for(let i=0;i<4;i++){wheel(P,q,i);const L=i<2?[[0,0],[1,1]]:[[0,2],[2,.35]];for(const [ly,sd] of L){if((rough||inM)&&(ly===1||sd))continue;/* (ripples hide the second skin in the mirror) */G.uni(P,'uLy',[ly,hc,1/life,sd]);gl.drawElements(gl.TRIANGLES,g.n,gl.UNSIGNED_INT,0);}}}
  if(X.crowns.length&&!(X.now&&X.now.length)){const g=X.gc;gl.bindVertexArray(g.vao);G.uni(P,'uGr',[150,15]);G.uni(P,'uNL',X.all.n);G.uni(P,'uLp',X.all.o);for(const c of X.crowns){if(c.t>.36+.17*Math.sqrt(c.q))continue;G.uni(P,'uHit',[c.h.x-RO[0],c.h.z-RO[2],c.q,c.t]);G.uni(P,'uHiv',[c.hv[0],c.hv[1],c.h.seed,0]);for(const L of [0,1]){G.uni(P,'uLy',[3,0,1,L]);gl.drawElements(gl.TRIANGLES,g.n,gl.UNSIGNED_INT,0);}}}
  gl.bindVertexArray(null);};
/* a step between "every number", "every second", "every fourth" that nobody sees: the odd ones fade first */
const thin=(q,k)=>{const L=Math.max(0,Math.log2(k)),a=Math.floor(L);return {st:1<<Math.min(a,6),odd:1-(L-a)};};
const drops=(p,U,VP,inM,w,h)=>{const sm=W.dt;
  for(const q of X.now||X.list){if(q.far>500)continue;const f=X.p.fine*(inM?.2:1),streak=sm*13*q.ppm,PT=streak<13,
      /* how many: as many as the picture can show at this distance; a long streak covers for its neighbours */
      want=37000*f*cl(q.ppm/95,.12,1.5)*mix(1.2,.62,ss(4,40,streak)),R0=60000,lod=thin(q,R0/want),life=1.25,cnt=Math.min(QMAX,Math.ceil(life*R0/lod.st)),rmul=Math.pow(Math.max(1,R0/want),.30);
    for(const fam of [0,1]){/* fam 1: the few thumb-thick ones, drawn as squares so that they do not vanish at the picture's edge */
      const pt=fam===0&&PT;if(fam&&(q.ppm<40||inM))continue;const P=common(prog('drops',DRV,DRF,pt?{PT:1}:{}),p,U,VP,inM,w,h);inM||hazed(P);lampsOf(P,q);G.uni(P,'uFade',Math.min(1,.55+.45*p.spray));G.uni(P,'uLife',life);G.uni(P,'uOdd',fam?1:lod.odd);const rate=fam?1500*Math.min(2,Math.max(.6,X.p.fine)):R0,st=fam?1:lod.st,c=fam?Math.ceil(life*rate):cnt;G.uni(P,'uRate',rate);G.uni(P,'uSt',st);G.uni(P,'uRmin',fam?.0030:cl(.14/q.ppm,.0011,.006));G.uni(P,'uRmul',fam?1:rmul);G.uni(P,'uN0',Math.floor(K.s*rate/st));
      gl.bindVertexArray(pt?X.vao:X.quad.vao);for(let i=0;i<4;i++){wheel(P,q,i);if(pt)gl.drawArrays(gl.POINTS,0,c);else gl.drawElements(gl.TRIANGLES,c*6,gl.UNSIGNED_INT,0);}}}
  if(X.ne&&!(X.now&&X.now.length)){const P=common(prog('drops by hand',DXV,DRF,{}),p,U,VP,inM,w,h);inM||hazed(P);G.uni(P,'uFade',1);gl.bindVertexArray(X.quad.vao);gl.drawElements(gl.TRIANGLES,X.ne*6,gl.UNSIGNED_INT,0);}
  gl.bindVertexArray(null);};
const ropes=(p,U,VP,inM,w,h)=>{for(const q of X.now||X.list){if(q.ppm<45||W.dt>.013)continue;const P=common(prog('ropes',ROV,ROF),p,U,VP,inM,w,h);lampsOf(P,q);const rate=900*Math.min(1.6,p.ropes??X.p.fine),life=.62,c=Math.min(RMAX,Math.ceil(rate*life));G.uni(P,'uFade',ss(45,110,q.ppm)*Math.min(1,.5+.5*p.spray));G.uni(P,'uRate',rate);G.uni(P,'uLife',life);G.uni(P,'uSt',1);G.uni(P,'uOdd',1);G.uni(P,'uN0',Math.floor(K.s*rate));gl.bindVertexArray(X.rope.vao);for(let i=0;i<4;i++){wheel(P,q,i);gl.drawElements(gl.TRIANGLES,c*(J-1)*6,gl.UNSIGNED_INT,0);}}gl.bindVertexArray(null);};
const clods=(p,U,VP,inM,w,h)=>{if(!X.lump.some(l=>l.n.some(n=>n)))return;const P=common(prog('clods',CLV,CLF),p,U,VP,inM,w,h);gl.enable(gl.CULL_FACE);gl.cullFace(gl.BACK);for(const l of X.lump){gl.bindVertexArray(l.vao);for(let k=0;k<NSH;k++)if(l.n[k]){gl.bindBuffer(gl.ARRAY_BUFFER,l.buf);gl.bufferSubData(gl.ARRAY_BUFFER,0,l.D[k].subarray(0,l.n[k]*16));for(let a=0;a<4;a++)gl.vertexAttribPointer(2+a,4,gl.FLOAT,false,64,a*16);gl.drawElementsInstanced(gl.TRIANGLES,l.each,gl.UNSIGNED_SHORT,k*l.each*2,l.n[k]);}}gl.bindVertexArray(null);gl.disable(gl.CULL_FACE);};
const ones=(p,U,VP,inM,w,h)=>{if(!X.tiny.length)return;const P=common(prog('one drop',ONV,ONF),p,U,VP,inM,w,h);gl.bindVertexArray(X.go.vao);for(const q of [...X.tiny].sort((a,b)=>b.d-a.d)){const lp=lampsFor(R.U,[q.h.x-RO[0],p.lev,q.h.z-RO[2]]);lampsOf(P,lp);G.uni(P,'uD',[q.h.x-RO[0],q.h.z-RO[2],q.L,q.t]);const k=Math.sqrt(q.L/.05);
    for(const m of [0,1,2]){if(m!==1&&q.t>.135*k)continue;if(m===1&&q.t<.070*k)continue;/* the cup's far half, the column, the cup's near half */for(const sg of [1,-1]){G.uni(P,'uD2',[q.sd,m===1?1:0,sg,1]);if(m===1)gl.drawElements(gl.TRIANGLES,X.go.n,gl.UNSIGNED_INT,0);else{const n=X.go.n/2;gl.drawElements(gl.TRIANGLES,n,gl.UNSIGNED_INT,m?n*4:0);}}}}
  gl.bindVertexArray(null);};
/* a drop of radius r (m) that will touch the water at p=[x,z] at the stunt clock's 'at', from h metres up. To be said in every picture; K.floodHit(...,at) makes what follows */
K.drop=d=>{(X.fall=X.fall||[]).push({p:d.p,at:d.at,r:d.r||.005,h:d.h||1.2});};
const over=()=>{gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.disable(gl.CULL_FACE);gl.depthMask(false);};
/* one truck after the other, the farthest first, so that a far truck's dark drops never lie on a near one's bright water; then what belongs to no truck */
const trucks=(p,U,VP,inM,w,h)=>{for(const q of [...X.list].sort((a,b)=>b.far-a.far)){X.now=[q];sheets(prog('sheet',SHV,SHF),p,U,VP,inM);inM||ropes(p,U,VP,inM,w,h);drops(p,U,VP,inM,w,h);}
  X.now=[];sheets(prog('sheet',SHV,SHF),p,U,VP,inM);ones(p,U,VP,inM,w,h);drops(p,U,VP,inM,w,h);X.now=null;};
/* draws all of it: over the finished picture (fb the picture, inMir false), or into the mirror picture */
W.spray=(U,texs,fb,inMir)=>{const p=K.SALT.now();if(!p||!X.on)return;const w=fb.w,h=fb.h,VP=inMir?U.uVP:U.uVPnj;
  if(inMir){over();gl.enable(gl.DEPTH_TEST);if(X.mist.n){common(prog('haze',MIV,MIF),p,U,VP,1,w,h);X.mist.draw();}if(p.spray>0)trucks(p,U,VP,1,w,h);return;}
  if(!X.S||X.S.w!==w||X.S.h!==h){for(const k of ['S','Z','h','hz'])if(X[k])G.del(X[k]);for(const k of ['SF','hF','SF1','dF'])if(X[k])G.delTarget(X[k]);X.S=G.texture(w,h,'rgba16f');X.Z=G.texture(w,h,'r16f');X.SF=G.target([X.S,X.Z]);X.SF1=G.target([X.S]);X.h=G.texture(w>>1,h>>1,'rgba16f');X.hz=G.texture(w>>1,h>>1,'r16f');X.hF=G.target([X.h,X.hz]);X.dT=null;}
  gl.disable(gl.SCISSOR_TEST);gl.disable(gl.DEPTH_TEST);const lens=K.lens&&K.lens.blur!==0,SF=X.SF;
  G.bind(X.hF);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);over();if(X.mist.n){common(prog('haze',MIV,MIF),p,U,VP,0,w>>1,h>>1);X.mist.draw();}
  G.bind(SF);gl.clear(gl.COLOR_BUFFER_BIT);over();if(X.mist.n){const L=G.use(prog('lay',FSV,LAYF));G.tex(L,{uSrc:X.h,uSrcZ:X.hz});G.fullscreen();}
  if(p.spray>0){trucks(p,U,VP,0,w,h);clods(p,U,VP,0,w,h);}
  G.bind(fb);over();{const L=G.use(prog('over',FSV,`in vec2 vT;out vec4 o;uniform sampler2D uSrc;void main(){o=textureLod(uSrc,vT,0.);if(o.a<.0015&&o.g<1e-5)discard;}`));G.tex(L,{uSrc:X.S});G.fullscreen();}
  if(lens&&R.dT){if(X.dT!==R.dT){if(X.dF)G.delTarget(X.dF);X.dF=G.target(null,R.dT);X.dT=R.dT;}const P=prog('depth',FSV,DEPF);G.use(P);G.uni(P,'uNear',R.near);G.uni(P,'uFar',R.far);G.tex(P,{uSrc:X.S,uSrcZ:X.Z});G.bind(X.dF);gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LESS);gl.depthMask(true);G.fullscreen();gl.depthMask(false);gl.depthFunc(gl.LEQUAL);gl.disable(gl.DEPTH_TEST);G.bind(fb);}
  gl.enable(gl.BLEND);gl.depthMask(true);};
/* the game's own dust and spray stay away from the flood, and what a film throws by hand becomes water there */
if(!W.o)W.o={hcsAdd,hcsEmit,fxEmit,fxAdd};
hcsAdd=function(x,y,z,vx,vy,vz,life,s,gr,al,kind,c,drag,g){if(island(x,z))return;if(!inBox(x,z,par()))return W.o.hcsAdd(x,y,z,vx,vy,vz,life,s,gr,al,kind,c,drag,g);if(W.ext.length>14000)return;const id=Math.round((x*911.3+y*127.1+z*577.7+vx*313.9+vz*197.3)*1e3)|0,r=hsh(id,3);W.ext.push({p:[x,Math.max(y,K.FLOOD.y+.03),z],v:[vx,vy,vz],at:K.s,life:Math.min(life*1.3,1.8),size:.0012+.005*r*r*r,k:1.2+1.6*(1-r),a:.95});
  if(r<.012&&W.extM.length<200)W.extM.push({p:[x,y+.1,z],v:[vx*.8,vy*.6,vz*.8],at:K.s,life:1.6,size:.35,r:r*80});};
hcsEmit=function(dt,t){if(t&&t.p&&(inBox(t.p[0],t.p[2],par())||island(t.p[0],t.p[2])))return;return W.o.hcsEmit(dt,t);};
fxEmit=function(dt,t){if(t&&t.p&&(inBox(t.p[0],t.p[2],par())||island(t.p[0],t.p[2])))return;return W.o.fxEmit(dt,t);};
fxAdd=function(kind,p,v,size,life,col){if(island(p[0],p[2]))return;if(!inBox(p[0],p[2],par()))return W.o.fxAdd(kind,p,v,size,life,col);if(W.extM.length<240)W.extM.push({p:[...p],v:[...v],at:K.s,life,size:size*.8,r:hsh(Math.round((p[0]*911.3+p[1]*127.1+p[2]*577.7)*1e3)|0,3)});};
return 'the wheels throw water';
})()
