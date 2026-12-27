/* THE LENS AND THE TRUCK'S FINISH: what makes a picture look filmed. Loaded after kit.js, with lens.patch.js.
   Nothing here changes a film that asks for nothing: with K.film, K.finish, K.lens unset and K.subs 1 the picture is the game's own.

   K.lens={focus,blur,near}      depth of field. null (or left out): everything sharp, costs nothing. Set anew for every shot (K.begin clears it)
     focus   metres from the lens, or a place [x,y,z], or a function (T,s)=>either
     blur    how wide a point at the horizon is smeared, in dots of a 1920 picture. 3-6 gentle, 8-14 clear, 20-40 a long lens close up
     near    the same for things in front (default: as blur; 0 keeps them sharp)    max 90
     blades  0 round, 5-9 corners     rim .55 brighter edge of the discs     cat .35 lens-shaped discs at the edges     hi 1.6 how eagerly bright dots turn into discs
     Mirrored things on wet ground are as far as the way there and back.          K.lens={focus:()=>K.car(0).p,blur:10}
     In a shot: {lens:{focus:[0,1,-1800],blur:12}, ...}, or set K.lens in its each(), where it may change from picture to picture
   K.subs=n (or sub:n in a shot)  every picture is n pictures spread over the open shutter, added up as light: true motion blur of wheels, spray, shadows
     and mirrors, clean edges. Costs n times. 1 everyday, 2 for fast shots, 3-4 for heroes. Works with everything here
   K.film={...} or film:1 / film:{...} in a look    the glass in front and the film behind it. K.film=0 switches it off whatever the look says
     glow .15   part of the light that spreads softly            veil .010  a thin haze from bright things over all
     hal .22    halCol   warm ring round the very bright           streak .035 streakCol   thin sideways line on the brightest lamps
     keep .85   how much bright colours keep their colour (0 the game's: they go white)
     fill .07   lifts what is dark      toe .10  the deepest black is not quite black      vig .22  darker corners
     shade [1,1,1]  a colour for everything that is not bright: [1.02,.80,1.5] turns the brown of a sunset into plum
     grain .012   sharp .25   flare .5 (sun)   ghosts 0   glare 1 (stars round lamps that look into the lens; they grow with the angle)
     The look's own contrast (LOOK.con) bends here instead of cutting, so the shadows keep their detail
   K.glares=[{p:[x,y,z],L:[r,g,b],r:.05,dir:[..]}]    other lamps that should dazzle (r: their size in metres; dir: they shine one way). Set in each()
   K.finish  follows K.film; K.finish=false switches it off, true switches it on without the film. Or {
     probe 512  dots across the mirror box      shine 1.7  the varnish      fill 2  light from all round on the truck
     wet 0..1   wet tyres (they get wet with the ground by themselves)      letters .25  how white the writing on the tyres is      mud 0..1  the game's mud (default 0: clean)
     driver 1   somebody at the wheel (0: nobody; car.empty=true for one truck)}
     paint with flakes under a clear coat, see-through tinted windows, lamps with bowls, bulbs and small lights, tyres with a moulded wall
   K.saltDirt=0..1   salt dried on the lower body and behind the wheels (0)
   K.mudDirt=0..1    mud on the trucks (0), needs the finish. car.mud=0..1 for one truck (K.car(1).mud=.8; undefined: K.mudDirt). Set it in each().
     .15 arches, flaps and tyres   .3 and splatter low down   .6 a hard night: sills brown, fans up the doors   .9 mud to the door handles, the tail brown   1 all over, paint only in places
     The front window keeps its two wiped arcs, lamps go dim under it, tyres fill. Colours: K.MUD {wet,dry} from salt.js
   K.mudWet=0..1     how wet that mud is (1): it shines; 0 dried, pale and dull. car.mudWet for one truck
   K.body=0..1       a clearer body (0, the game's look with the finish): the horizon draws a line of light along the doors, black plastic, tyres and
                     the shadow side show their shape. 1 for beauty shots at dusk and dawn, .5 at night. In a look: body:1, or K.finish={body:1}; costs nothing */
(()=>{
const K=window.K,G=R.G,L=SL3.GLSL,first=!window.__lens,X=window.__lens||(window.__lens={P:{},T0:-1e9});
const base=f=>f.base||f,wrap=(o,k,mk)=>{const f0=base(o[k]),f=mk(f0);f.base=f0;o[k]=f;};
/* a painting program, made once for each text */
const VS='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.0-1.0,1.0,1.0);}';
const prog=(name,fs,vs=VS,defs={})=>{const key=vs+fs+JSON.stringify(defs),h=X.P[name];if(h&&h.key===key)return h.p;const p=G.program('lens '+name,vs,fs,defs);G.finish(p);p.own=true;X.P[name]={key,p};return p;};
const run=(P,fb,u,t,blend)=>{G.use(P);G.bind(fb);if(u)G.set(P,u);if(t)G.tex(P,t);if(blend){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);}G.fullscreen();if(blend)gl.disable(gl.BLEND);};
/* ---------- canvases, made when first needed ---------- */
const need=(k,w,h,f,o)=>{const q=X[k];if(q&&q.w===w&&q.h===h)return q;if(q)G.del(q);const t=G.texture(w,h,f,o);X[k]=t;t.fb=G.target([t]);return t;};

/* ---------- 1. DEPTH OF FIELD ---------- */
const LUM='float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}\n#define sat(x) clamp(x,0.,1.)\n';
/* how large a circle every dot of the picture is smeared into: + behind the sharp plane, - in front of it, in dots across. What a wet floor mirrors is as far away as the way there and back */
const ADD=prog('add',LUM+`in vec2 vT;out vec4 o;uniform sampler2D uSrc;uniform sampler2D uNrm;uniform sampler2D uSSR;uniform highp sampler2D uDepth;uniform float uNear;uniform float uFar;uniform float uW;uniform vec4 uLens;uniform mat4 uInvVP;uniform mat4 uVPnj;uniform vec3 uCam;
float coc(float iz){float q=1.-uLens.x*iz;return q>0.?q*uLens.y:max(q*uLens.z,-uLens.w);}
void main(){vec3 c=texture(uSrc,vT).rgb;float a=0.;if(uLens.y+uLens.z>0.){float d=texture(uDepth,vT).r,z=d*2.-1.,iz=d>=1.?0.:(uFar+uNear-z*(uFar-uNear))/(2.*uNear*uFar);a=coc(iz);
  /* the flooded salt is a mirror of its own (salt.js marks it: straight up, .05 rough, no mirrored picture of ours): what stands in it is found where the same line, turned upward, meets the picture */
  vec4 nr=texture(uNrm,vT);float w=nr.w;if(w<=0.&&d<1.&&abs(nr.z-.05)<.001&&abs(nr.x)<.004&&abs(nr.y-1.)<.004){vec4 q=uInvVP*vec4(vT*2.-1.,z,1.);vec3 D=normalize(q.xyz/q.w-uCam);float F=pow(1.-min(1.,abs(D.y)),5.);
    vec4 e=uVPnj*vec4(uCam+vec3(D.x,abs(D.y),D.z)*2e3,1.);vec2 v=e.xy/e.w*.5+.5;float iz2=0.;if(e.w>0.&&v.x>0.&&v.y>0.&&v.x<1.&&v.y<1.){float d2=texture(uDepth,v).r;iz2=d2>=1.?0.:(uFar+uNear-(d2*2.-1.)*(uFar-uNear))/(2.*uNear*uFar);}
    float b=coc(min(iz2,iz)),k=smoothstep(.10,.45,F),m=mix(abs(a),abs(b),k);a=a<0.&&(b<0.||k<.35)?-m:m;}
  if(w>0.&&d<1.){vec4 s=texture(uSSR,vT);float b=coc(s.a>0.?1./(1./iz+1./s.a):0.),k=smoothstep(.12,.6,lum(s.rgb)*w/max(lum(c),1e-5));float m=mix(abs(a),abs(b),k);a=a<0.&&(b<0.||k<.35)?-m:m;}}
  o=vec4(min(c,vec3(3e4)),a)*uW;}`);
/* half size: what lies behind and what lies in front, each only with its own dots, and the size of the circles; what is far brighter than all round it is taken out and drawn as discs */
const halfP=near=>prog('half'+(near?' near':''),LUM+`in vec2 vT;layout(location=0) out vec4 oF;layout(location=1) out vec4 oN;layout(location=2) out vec4 oC;layout(location=3) out vec4 oE;
#ifdef NEAR
layout(location=4) out vec4 oR;
#endif
uniform sampler2D uSrc;uniform sampler2D uPyr;uniform sampler2D uExpo;uniform vec2 uPx;uniform float uHi;
void main(){vec3 m=textureLod(uPyr,vT,4.).rgb;float ex=texture(uExpo,vec2(.5)).r,lim=max(uHi/max(ex,1e-5),5.*lum(m));vec4 F=vec4(0.),N=vec4(0.),Z=vec4(0.);float cf=0.,cn=0.;vec3 E=vec3(0.);float ce=0.,we=0.;
  for(int i=0;i<4;i++){vec4 s=texture(uSrc,vT+uPx*vec2(float(i&1)-.5,float(i>>1)-.5));float r=s.a*.25,l=max(max(s.r,s.g),s.b);if(abs(r)>1.){vec3 e=s.rgb*max(0.,1.-lim/max(l,1e-6));E+=e*.25;float q=lum(e)+1e-9;ce+=r*q;we+=q;s.rgb-=e;}
    float a=sat(r*1.5-.25),b=sat(-r*1.5-.25);F+=vec4(s.rgb*a,a);cf+=max(r,0.)*a;N+=vec4(s.rgb*b,b);cn+=max(-r,0.)*b;Z+=vec4(s.rgb,1.)*(1.-sat(-r*2.));}
#ifdef NEAR
  oR=Z*.25;
#endif

  oF=F*.25;oN=N*.25;oC=vec4(cf/max(F.a,1e-3),cn/max(N.a,1e-3),0.,1.);oE=vec4(E,we>0.?ce/we:0.);}`,VS,near?{NEAR:1}:{});
/* the largest circle in front, for a neighbourhood: how far to look for something that spreads over us */
const TILE=prog('tile',`in vec2 vT;out vec4 o;uniform sampler2D uC;uniform vec2 uPx;void main(){float m=0.;for(int j=0;j<4;j++)for(int i=0;i<4;i++)m=max(m,texture(uC,vT+uPx*(vec2(i,j)*2.-3.)).g);o=vec4(m);}`);
const WIDE=prog('wide',`in vec2 vT;out vec4 o;uniform sampler2D uC;uniform vec2 uPx;uniform float uR;void main(){float m=0.;int n=int(uR);for(int j=-n;j<=n;j++)for(int i=-n;i<=n;i++){float q=texture(uC,vT+uPx*vec2(i,j)).r;float d=length(vec2(max(abs(i)-1,0),max(abs(j)-1,0)))*8.;if(q>d)m=max(m,q);}o=vec4(m);}`);
const PTS=(()=>{const p=[];[[8,.36],[14,.68],[20,.95]].forEach(([n,r],k)=>{for(let i=0;i<n;i++){const a=(i+.5*(k&1))/n*Math.PI*2;p.push([Math.cos(a)*r,Math.sin(a)*r]);}});return p;})();
const PT=`const vec2 PT[${PTS.length}]=vec2[](${PTS.map(p=>`vec2(${p[0].toFixed(4)},${p[1].toFixed(4)})`).join(',')});\n`;
/* the shape of the hole: blades 0 is round; otherwise a rounded polygon */
const HOLE=`uniform vec2 uHole;float hole(float a){if(uHole.x<3.)return 1.;float s=6.2831853/uHole.x;a=mod(a+uHole.y,s)-.5*s;return mix(cos(.5*s)/cos(a),1.,.35);}\n`;
const BACK=prog('back',LUM+PT+HOLE+`in vec2 vT;out vec4 o;uniform sampler2D uF;uniform sampler2D uC;uniform vec2 uPx;
void main(){float R=max(texture(uC,vT).r,0.);vec4 s=textureLod(uF,vT,0.);float R1=max(R,3.);vec4 a=s*.6;float lod=max(0.,log2(R1*.27));
  for(int i=0;i<${PTS.length};i++){vec2 q=PT[i]*hole(atan(PT[i].y,PT[i].x))*R1;float r=length(q);vec2 uv=vT+q*uPx;float c=texture(uC,uv).r,w=sat(c-r+1.2)*(1.+.25*step(.9,r/R1));if(w>0.)a+=textureLod(uF,uv,lod)*w;}
  o=a.a>1e-3?vec4(a.rgb/a.a,sat(a.a)):vec4(0.);}`);
const FRONT=prog('front',LUM+PT+HOLE+`in vec2 vT;out vec4 o;uniform sampler2D uF;uniform sampler2D uC;uniform sampler2D uT;uniform vec2 uPx;
void main(){float R=texture(uT,vT).r;if(R<.6){o=vec4(0.);return;}vec4 a=textureLod(uF,vT,0.);float w0=max(R*R/pow(max(texture(uC,vT).g,1.),2.),1.);a*=min(w0,4.);float n=1.,lod=max(0.,log2(R*.27));
  for(int i=0;i<${PTS.length};i++){vec2 q=PT[i]*hole(atan(PT[i].y,PT[i].x))*R;float r=length(q);vec2 uv=vT+q*uPx;float c=texture(uC,uv).g,w=sat(c-r+1.);n+=1.;if(w>0.)a+=textureLod(uF,uv,lod)*w*min(R*R/max(c*c,1.),6.);}
  float al=sat(a.a/n*1.15);o=a.a>1e-3?vec4(a.rgb/a.a*al,al):vec4(0.);}`);
/* the bright points: gathered by squares of 4x4 small dots, with where in the square their light is, so that they glide */
const SPOT=prog('spot',LUM+`in vec2 vT;layout(location=0) out vec4 oE;layout(location=1) out vec4 oP;uniform sampler2D uE;
void main(){ivec2 b=ivec2(gl_FragCoord.xy)*4;vec3 s=vec3(0.);vec2 p=vec2(0.);float w=0.,c=0.;for(int j=0;j<4;j++)for(int i=0;i<4;i++){vec4 e=texelFetch(uE,b+ivec2(i,j),0);float l=lum(e.rgb);s+=e.rgb;p+=(vec2(b)+vec2(i,j)+.5)*l;c+=e.a*l;w+=l;}oE=vec4(s,w>0.?c/w:0.);oP=vec4(w>0.?p/w:vec2(0.),0.,1.);}`);
const DISC=prog('disc',LUM+HOLE+`in vec2 vQ;flat in vec4 vE;flat in vec3 vS;out vec4 o;uniform sampler2D uC;uniform vec2 uPx;uniform float uRim;uniform float uCat;
void main(){float r=length(vQ),R=vS.x;float e=R*hole(atan(vQ.y,vQ.x));float m=sat(e-r+.5);if(uCat>0.)m*=sat((e*1.02-length(vQ+vS.yz*uCat*R))*.6+.5);if(m<=0.)discard;vec2 c=texture(uC,gl_FragCoord.xy*uPx).rg;
  if(vE.a>0.)m*=smoothstep(.12,.55,c.r/R);float u=r/max(e,1.);m*=(1.+uRim*smoothstep(.62,.97,u))/(1.+uRim*.42);o=vec4(vE.rgb*m,0.);}`,
`uniform highp sampler2D uSE;uniform highp sampler2D uSP;uniform vec2 uPx;uniform float uSide;out vec2 vQ;flat out vec4 vE;flat out vec3 vS;
void main(){ivec2 z=textureSize(uSE,0),t=ivec2(gl_InstanceID%z.x,gl_InstanceID/z.x);vec4 e=texelFetch(uSE,t,0);vec2 q=vec2(gl_VertexID==1||gl_VertexID==2||gl_VertexID==4?1.:-1.,gl_VertexID==2||gl_VertexID==4||gl_VertexID==5?1.:-1.);
  float R=max(abs(e.a),1.5);bool on=dot(e.rgb,vec3(1.))>0.&&e.a*uSide>0.;if(!on){gl_Position=vec4(2.,2.,2.,1.);vQ=vec2(0.);vE=vec4(0.);vS=vec3(1.,0.,0.);return;}
  vec2 p=texelFetch(uSP,t,0).xy;vQ=q*(R+1.);vS=vec3(R,(p*uPx-.5)*vec2(2.));vE=vec4(e.rgb/(3.14159*R*R),e.a);gl_Position=vec4((p+vQ)*uPx*2.-1.,0.,1.);}`);
const LAY=prog('lay',LUM+`in vec2 vT;out vec4 o;uniform sampler2D uSrc;uniform sampler2D uB;uniform sampler2D uF;uniform sampler2D uR;uniform float uOn;
void main(){vec4 s=texture(uSrc,vT);if(uOn<.5){o=vec4(s.rgb,1.);return;}float r=s.a*.5;vec4 b=texture(uB,vT),f=texture(uF,vT);vec3 c=mix(s.rgb,b.rgb,smoothstep(.45,1.9,r)*step(1e-4,b.a));float n=smoothstep(.45,1.9,-r);if(n>0.){float l=log2(max(-r,1.));vec4 a=textureLod(uR,vT,l),e=textureLod(uR,vT,l+2.5);a+=e*(1.-a.a);c=mix(c,a.rgb/max(a.a,1e-3),n*sat(a.a*50.));}c=c*(1.-f.a)+f.rgb;o=vec4(max(c,0.),1.);}`);
const fbs=(k,ts)=>{const q=X[k];if(q&&q.ts.every((t,i)=>t===ts[i]))return q.fb;X[k]={ts,fb:G.target(ts)};return X[k].fb;};
const lensNow=S=>{const q=K.lens;if(!q||!(q.blur>0||q.near>0))return [1,0,0,0];const g=v=>typeof v==='function'?v(K.T,K.s):v;let f=g(q.focus);if(f&&f.length>2)f=K.dot(K.sub3(f,K.C.eye),K.C.f);f=Math.max(.3,Number.isFinite(f)?f:10);const k=R.W/1920,b=g(q.blur)*k,n=(q.near!==undefined?g(q.near)*k:b);return [f,b,n,(q.max||90)*k];};
K.sub3=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
/* ---------- 3. THE GLASS IN FRONT AND THE FILM BEHIND IT ---------- */
/* what K.film={} means until a film says otherwise; K.film=null is the game's own picture */
const FILM={glow:.15,veil:.010,hal:.22,halCol:[1,.30,.10],streak:.035,streakCol:[.35,.85,1],keep:.85,fill:.07,toe:.10,vig:.22,shade:[1,1,1],grain:.012,sharp:.25,flare:.5,glare:1};
const filmNow=()=>{const q=K.film??(K.L&&K.L.film);if(!q)return null;return Object.assign({},FILM,typeof q==='object'?q:{});};
/* the longest sideways smear of the very brightest things: a squeezed lens does that */
const STR0=prog('streak in',LUM+`in vec2 vT;out vec4 o;uniform sampler2D uSrc;uniform sampler2D uExpo;uniform vec2 uPx;void main(){float ex=texture(uExpo,vec2(.5)).r;vec3 c=vec3(0.);for(int i=0;i<8;i++){vec3 s=texture(uSrc,vT+uPx*vec2(float(i)*1.-3.5,(i&1)==0?-.5:.5)).rgb*ex;float l=max(max(s.r,s.g),s.b);c+=s*smoothstep(7.,26.,l)*min(1.,60./max(l,1.));}o=vec4(c*.125,1.);}`);
const STR1=prog('streak',`in vec2 vT;out vec4 o;uniform sampler2D uSrc;uniform float uStep;void main(){vec3 c=texture(uSrc,vT).rgb;float w=1.;for(int i=1;i<=4;i++){float k=exp(-float(i)*.42);vec2 d=vec2(uStep*float(i),0.);c+=(texture(uSrc,vT+d).rgb+texture(uSrc,vT-d).rgb)*k;w+=2.*k;}o=vec4(c/w,1.);}`);
/* glare: light from a lamp that strays inside the lens. It hangs on how straight the lamp looks at us and how much of it is not hidden, never on a drawn star */
const GLN=72,GLA=prog('glare',LUM+`in vec2 vQ;flat in vec4 vE;flat in float vR;out vec4 o;float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}float n1(float x,float m){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h1(mod(i,m)),h1(mod(i+1.,m)),f);}
void main(){float r=length(vQ),u=r/vR;if(u>=1.)discard;float w=(1.-u*u);w*=w;float a=atan(vQ.y,vQ.x)*.15915494+.5,ray=n1(a*46.,46.)*n1(a*121.+5.,121.);ray=ray*ray*2.*smoothstep(0.,.10,u)*(1.-u);o=vec4(vE.rgb*w/(r*r+vE.a*vE.a+6.)*(.82+ray),0.);}`,
`uniform vec4 uL[${GLN*2}];uniform mat4 uVPnj;uniform highp sampler2D uDepth;uniform sampler2D uExpo;uniform float uNear;uniform float uFar;uniform vec2 uOut;uniform float uK;uniform float uFl;out vec2 vQ;flat out vec4 vE;flat out float vR;
float linz(float d){float z=d*2.-1.;return 2.*uNear*uFar/(uFar+uNear-z*(uFar-uNear));}
void main(){vec4 A=uL[gl_InstanceID*2],B=uL[gl_InstanceID*2+1];vec4 c=uVPnj*vec4(A.xyz,1.);gl_Position=vec4(2.,2.,2.,1.);vQ=vec2(0.);vE=vec4(0.);vR=1.;if(c.w<.15)return;vec2 s=c.xy/c.w*.5+.5;float rp=A.w*uFl/c.w;
  float v=0.;for(int i=0;i<13;i++){float a=float(i)*2.39996,q=sqrt(float(i)/13.)*.85;vec2 p=s+vec2(cos(a),sin(a))*q*max(rp,.7)/uOut;if(p.x>0.&&p.y>0.&&p.x<1.&&p.y<1.){float z=linz(textureLod(uDepth,p,0.).r);v+=smoothstep(c.w-.30,c.w-.12,z);}}v/=13.;if(v<=0.)return;
  float ex=texture(uExpo,vec2(.5)).r;vec3 P=B.rgb*uK*v*3.14159*rp*rp;float m=max(P.r,max(P.g,P.b));float R=min(sqrt(m*ex/.012),uOut.y*.55);if(R<2.)return;R+=rp;vR=R;vE=vec4(P,rp*.8);
  vec2 q=vec2(gl_VertexID==1||gl_VertexID==2||gl_VertexID==4?1.:-1.,gl_VertexID==2||gl_VertexID==4||gl_VertexID==5?1.:-1.);vQ=q*R;gl_Position=vec4((s+vQ/uOut)*2.-1.,0.,1.);}`);
const LSPOT=[[2.365,1.185,.565,.048,1,.9,.72],[2.365,1.185,.715,.048,1,.9,.72],[1.08,1.487,.853,.045,1,.9,.72],[-.115,2.22,.17,.044,1,.955,.88],[-.115,2.22,.5,.044,1,.955,.88],[2.605,.942,.6,.04,1,.955,.88]],beamJ=c=>{c=Math.max(c,0);return .05+.45*c**5+4*c**36+30*c**420;};
K.glares=[];
const lampsNow=(rr)=>{const o=[],eye=rr.U.uCam;for(const t of cars()){const on=lampOf(t),M=t.drawPrev&&t.drawPrev.body;if(!M||on<=0)continue;for(const q of LSPOT)for(const z of [-1,1]){const x=q[0],y=q[1],w=q[2]*z,P=[0,1,2].map(k=>M[k]*x+M[4+k]*y+M[8+k]*w+M[12+k]),v=K.sub3(eye,P),d=K.len(v),c=(v[0]*M[0]+v[1]*M[1]+v[2]*M[2])/d,I=25*beamJ(c)*on*(q[1]===2.22||q[0]>2.5?.8:1);if(I>2.2)o.push([I/d/d,...P,q[3],I*q[4],I*q[5],I*q[6]]);}
    if(t.brkIn>.05)for(const z of [-.777,.777]){const P=[0,1,2].map(k=>M[k]*-2.375+M[4+k]*1.333+M[8+k]*z+M[12+k]),v=K.sub3(eye,P),d=K.len(v),c=-(v[0]*M[0]+v[1]*M[1]+v[2]*M[2])/d;if(c>.1){const I=9*on*c*c;o.push([I/d/d,...P,.07,I,I*.05,I*.025]);}}}
  for(const g of K.glares||[]){const P=[0,1,2].map(k=>g.p[k]-RO[k]),v=K.sub3(eye,P),d=K.len(v),b=g.dir?beamJ(K.dot(v,g.dir)/d):1;o.push([1e9,...P,g.r||.05,...g.L.map(k=>k*b)]);}
  return o.sort((a,b)=>b[0]-a[0]).slice(0,GLN);};
const glare=function(rr,f,i,n){const gw=rr.W>>2,gh=rr.H>>2,t=need('gla',gw,gh,'rgba16f');if(i===0){G.bind(t.fb);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);}if(!(f.glare>0))return;const list=lampsNow(rr);if(!list.length)return;const a=X.gl||(X.gl=new Float32Array(GLN*8));a.fill(0);list.forEach((q,k)=>{a.set(q.slice(1),k*8);});
  G.use(GLA);G.bind(t.fb);G.set(GLA,{uL:a,uVPnj:rr.U.uVPnj,uNear:rr.near,uFar:rr.far,uOut:[gw,gh],uK:f.glare*.0035/n,uFl:rr.U.uView&&gh*.5/Math.tan(rr.fov/2)});G.tex(GLA,{uDepth:rr.dT,uExpo:rr.expo[rr.expoI]});gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.bindVertexArray(G.empty);gl.drawArraysInstanced(gl.TRIANGLES,0,6,list.length);gl.disable(gl.BLEND);};
const film0=R.P.final.film?R.P.final.base:R.P.final;X.final=film0;
const FILMP=(()=>{let s=film0.srcF;const r=(a,b)=>{if(s.split(a).length!==2){console.warn('lens: the film cannot find '+a);return;}s=s.replace(a,()=>b);};
  r('void main(){\n  vec2 uv=vT;','uniform sampler2D uStr;uniform sampler2D uB1;uniform sampler2D uB3;uniform sampler2D uGla;uniform vec4 uF0;uniform vec4 uF1;uniform vec4 uF2;uniform vec4 uHalC;uniform vec3 uStrC;uniform vec3 uShade;\n'+
    '/* bright light rolls off towards its own colour, not towards white; only the very brightest goes pale in the middle */\n'+
    'vec3 roll(vec3 c){vec3 a=aces(c);float m=max(max(c.r,c.g),c.b);if(m<1e-5)return a;vec3 h=c/m;float t=aces(vec3(m)).g;float pale=smoothstep(1.,5.5,log2(max(m,1e-3)))*.62;vec3 k=mix(h,vec3(1.),pale*pale);k=pow(k,vec3(mix(1.,.80,smoothstep(.2,2.5,m))));return mix(a,k*t,uF0.w*smoothstep(.12,.9,m));}\n'+
    'void main(){\n  vec2 uv=vT;');
  r('(4.*c-a-b-d-e)*.45','(4.*c-a-b-d-e)*uF2.y');
  r('c=c+b*uBloomK;','{/* the glow is light that was taken from somewhere: the picture gives what the glow gets */vec3 wide=texture(uB3,uv).rgb*(1./3.);c=mix(c,b*(1./6.),uF0.x)+wide*uF0.y+texture(uGla,uv).rgb;\n   vec3 hb=texture(uB1,uv).rgb*.2;float hl=max(max(hb.r,hb.g),hb.b);c+=uHalC.rgb*hb*uHalC.w*smoothstep(1.2,9.,hl*ex);\n   /* a little light is let into the dark parts, as a printer does with a hand under the lamp */float yl=max(dot(c,vec3(.25,.65,.1))*ex,1e-5);if(yl<.2)c*=min(pow(.2/yl,uF1.x),3.2);}');
  r('c=aces(c);','c+=texture(uStr,uv).rgb*uStrC;{vec2 v=cq*vec2(1.,.82);float e2=dot(v,v);c*=mix(1.,1./pow(1.+2.6*e2,2.),uF1.z);}c=roll(c);if(uShade.r!=1.||uShade.g!=1.||uShade.b!=1.){const vec3 lw=vec3(.25,.65,.1);float ys=dot(c,lw);c=mix(c*uShade/dot(uShade,lw),c,smoothstep(.04,.62,ys));}c+=uF1.y*vec3(.0075,.0085,.0105)*exp(-c*26.);');
  r('float e=dot(cq,cq);c*=1.0-e*uVig;','');
  /* the game's contrast is a straight line that cuts everything dark to black; film bends instead: the same number, but dark keeps its detail */
  r('c=clamp((c-.5)*uGrade.y+.5,0.,1.);','{c=clamp(c,0.,1.);float y=max(dot(c,vec3(.2126,.7152,.0722)),1e-5),x=pow(y,.4545),g=1.+(uGrade.y-1.)*1.25,n=x<.45?.45*pow(x/.45,g):1.-.55*pow((1.-x)/.55,g);c=min(c*pow(n/x,2.2),vec3(1.));}');
  r('c+=(h12(gl_FragCoord.xy+fract(uTime*7.3)*97.)-.5)*uGrain;','{vec2 gp=gl_FragCoord.xy+floor(fract(uTime*7.3)*97.)*vec2(17.,31.);float gr=(h12(gp)+h12(gp+vec2(1.,0.))+h12(gp+vec2(0.,1.))+h12(gp+vec2(1.,1.)))*.5-1.;float y=dot(c,vec3(.25,.65,.1));c+=gr*uF1.w*(.35+.9*y*(1.-y)*2.6);}');
  s=s.replaceAll('c+=w*vis*','c+=uF2.x*w*vis*').replaceAll('c+=vec3(1.,.72,.50)*vis*','c+=uF2.x*vec3(1.,.72,.50)*vis*').replaceAll(/c\+=vec3\((\.95,\.60,\.28|\.40,\.72,\.55|\.45,\.50,\.95)\)\*vis/g,'c+=uF2.z*vec3($1)*vis');
  const p=prog('film',s,film0.srcV,film0.defs);p.film=true;p.base=film0;return p;})();
const film=function(rr){const f=filmNow();rr.P.final=f?FILMP:film0;if(!f)return;const ps=X.pass||{n:1};if(ps.n===1&&!X.glDone)glare(rr,f,0,1);X.glDone=false;const w=rr.W,h=rr.H,a=need('st0',w>>3,h>>1,'rgba16f'),b=need('st1',w>>3,h>>1,'rgba16f');
  if(f.streak>0){run(STR0,a.fb,{uPx:[1/w,1/h]},{uSrc:rr.mbT,uExpo:rr.expo[rr.expoI]});run(STR1,b.fb,{uStep:1/a.w},{uSrc:a});run(STR1,a.fb,{uStep:3.2/a.w},{uSrc:b});run(STR1,b.fb,{uStep:9.5/a.w},{uSrc:a});}
  G.use(FILMP);G.set(FILMP,{uF0:[f.glow,f.veil,0,f.keep],uF1:[f.fill,f.toe,f.vig,f.grain],uF2:[f.flare,f.sharp,f.ghosts??0,0],uHalC:[...f.halCol,f.hal],uShade:f.shade,uStrC:f.streak>0?f.streakCol.map(v=>v*f.streak):[0,0,0]});
  Object.assign(rr.po.finTex,{uStr:b,uB1:rr.bl[1].t,uB3:rr.bl[3].t,uGla:need('gla',w>>2,h>>2,'rgba16f')});};
/* the renderer calls this when the light of the picture is finished, before the glow. true: not yet, there are more to add */
R.lens=function(S){if(gather.call(this,S))return true;
  if(K.__wet){/* water and dust on the front glass, parts/glass.js: they need to know where lamps dazzle */const f=K.__wet.on&&K.__wet.on()?filmNow():null;if(f&&(X.pass||{n:1}).n===1){glare(this,f,0,1);X.glDone=true;}K.__wet(this,f?X.gla:null);}
  film(this);return false;};
const gather=function(S){const ps=X.pass||{i:0,n:1},n=ps.n;if(n>1){const f=filmNow();if(f)glare(this,f,ps.i,n);}const w=this.W,h=this.H,U=lensNow(S),on=U[1]+U[2]>0;if(n===1&&!on)return false;
  const acc=need('acc',w,h,'rgba16f');G.bind(acc.fb);if(ps.i===0){gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);}
  run(ADD,acc.fb,{uNear:this.near,uFar:this.far,uW:1/n,uLens:U,uInvVP:this.U.uInvVP,uVPnj:this.U.uVPnj,uCam:this.U.uCam},{uSrc:this.mbT,uNrm:this.nT,uSSR:this.ssrT,uDepth:this.dT},true);
  if(ps.i<n-1){X.cut=X.cut||S.cut;this.prevVP=this.VPnj;this.frameN++;return true;}
  S.cut=S.cut||X.cut;X.cut=false;
  if(!on){run(LAY,this.mbFB,{uOn:0},{uSrc:acc,uB:acc,uF:acc,uR:acc});return false;}
  const hw=w>>1,hh=h>>1,px=[1/hw,1/hh],F=need('hF',hw,hh,'rgba16f',{mips:true}),N=need('hN',hw,hh,'rgba16f',{mips:true}),C=need('hC',hw,hh,'rg16f'),E=need('hE',hw,hh,'rgba16f',{filter:'nearest'}),q=K.lens,hole=[q.blades||0,q.turn||.3];
  const near=U[2]>0,Z=near?need('hZ',hw,hh,'rgba16f',{mips:true}):null;run(halfP(near),fbs(near?'fbHn':'fbH',near?[F,N,C,E,Z]:[F,N,C,E]),{uPx:[1/w,1/h],uHi:q.hi??1.6},{uSrc:acc,uPyr:this.pyr,uExpo:this.expo[this.expoI]});
  for(const t of near?[F,N,Z]:[F]){gl.bindTexture(gl.TEXTURE_2D,t.t);gl.generateMipmap(gl.TEXTURE_2D);}
  const B=need('bB',hw,hh,'rgba16f'),A=need('bA',hw,hh,'rgba16f');run(BACK,B.fb,{uPx:px,uHole:hole},{uF:F,uC:C});
  if(U[2]>0){const tw=hw>>3,th=hh>>3,T1=need('t1',tw,th,'r16f'),T2=need('t2',tw,th,'r16f');run(TILE,T1.fb,{uPx:px},{uC:C});run(WIDE,T2.fb,{uPx:[1/tw,1/th],uR:Math.min(6,Math.ceil(U[3]/4/8)+1)},{uC:T1});run(FRONT,A.fb,{uPx:px,uHole:hole},{uF:N,uC:C,uT:T2});}
  else{G.bind(A.fb);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);}
  const sw=hw>>2,sh=hh>>2,SE=need('sE',sw,sh,'rgba16f',{filter:'nearest'}),SP=need('sP',sw,sh,'rgba16f',{filter:'nearest'});run(SPOT,fbs('fbS',[SE,SP]),null,{uE:E});
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);for(const [fb,s] of U[2]>0?[[B.fb,1],[A.fb,-1]]:[[B.fb,1]]){G.use(DISC);G.bind(fb);G.set(DISC,{uPx:px,uSide:s,uHole:hole,uRim:q.rim??.55,uCat:q.cat??.35});G.tex(DISC,{uSE:SE,uSP:SP,uC:C});gl.bindVertexArray(G.empty);gl.drawArraysInstanced(gl.TRIANGLES,0,6,sw*sh);}gl.disable(gl.BLEND);
  run(LAY,this.mbFB,{uOn:1},{uSrc:acc,uB:B,uF:A,uR:Z||B});return false;};

/* ---------- 4. THE TRUCK UP CLOSE ---------- */
/* K.finish=true (or {probe:512, wet:0..1}) gives every truck real paint, glass you can see through, lamps with something in them and tyres with a wall. K.saltDirt=0..1 dries salt on the lower body */
const LAMPS=`
uniform vec4 uFin;uniform vec4 uFloor;
/* how strongly a lamp shines along a line that leaves it c=cos(angle) from straight ahead */
float beamK(float c){c=max(c,0.);return .05+.45*pow(c,5.)+4.*pow(c,36.)+30.*pow(c,420.);}
/* which lamp of the front is this dot part of: middle (z,y), half its size, 0 round with a mirror bowl, 1 a pod of nine small ones */
vec4 lampAt(vec3 p){float z=abs(p.z);if(p.y>2.1)return vec4(z<.33?.17:.5,2.22,.044,1.);if(p.x>2.5)return vec4(.6,.942,.040,1.);if(p.x>2.2)return vec4(z<.64?.565:.715,1.185,.050,0.);return vec4(.853,1.487,.047,0.);}
`;
const MIRROR=`
/* what a shiny place sees in direction R: the sky picture above, below it the floor where the line really meets it, darker under the truck itself */
vec3 lnEnv(vec3 R,vec3 P,float rough){vec3 d=R;float oc=1.;if(R.y<-.015){float t=min((P.y-uFloor.w)/-R.y,90.);vec3 h=P+R*t;d=normalize(h-uFloor.xyz+vec3(0.,1e-3,0.));oc=carOcc(vec3(h.x,uFloor.w+.04,h.z));}
  vec3 b=textureLod(uProbe,d,rough*uProbeLod).rgb*mix(.18,1.,oc);if(uSkyOn>.5)b=mix(b,skyDome(R,rough*7.+max(rough-.12,0.)*9.),smoothstep(-.01,.03,R.y)*(1.-smoothstep(.16,.36,rough)));return b;}
`;
/* MUD. Wet brown mud where wheels throw it: a ragged coat from the sills up, a crust round the arches, fans of splatter that fly back and up from each
   wheel and sag as they go, a veil between, runs that the water drew. p: the truck's own place (x ahead, y up, z right; the wheels at x 1.53 and -1.36, y .49),
   nl: which way it faces, fp: metres to a dot. x how thick (0..1), y the veil (0..1), z how high it stands (metres), w a number for its colour */
const MUD=`
uniform vec4 uMk;uniform vec3 uMwet;uniform vec3 uMdry;
float msat(float x){return clamp(x,0.,1.);}
float mh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float mn(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(mh(i),mh(i+vec2(1,0)),u.x),mix(mh(i+vec2(0,1)),mh(i+vec2(1,1)),u.x),u.y);}
/* the same with slopes at the corners instead of heights: no grid to be seen in a shine */
float gn(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);vec4 a=6.2831853*vec4(mh(i),mh(i+vec2(1,0)),mh(i+vec2(0,1)),mh(i+vec2(1,1))),c=cos(a),s=sin(a);
  return .5+.75*mix(mix(c.x*f.x+s.x*f.y,c.y*(f.x-1.)+s.y*f.y,u.x),mix(c.z*f.x+s.z*(f.y-1.),c.w*(f.x-1.)+s.w*(f.y-1.),u.x),u.y);}
/* clots: p in cells of one clot at most, n how many of the cells have one, st how long drawn along x, e a ragged edge. x covered, y height in cells */
vec2 clots(vec2 p,float n,float st,float sm,float e){if(n<.004)return vec2(0.);if(sm<.35){p+=vec2(mn(p*1.5+3.),mn(p*1.5+31.))*.40-.20;e+=(mn(p*4.3)-.5)*1.1+(mn(p*9.1+5.)-.5)*.6;}   /* no two alike, none round */
  vec2 c=floor(p),f=p-c,o=vec2(0.);sm=max(sm,.02);
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 g=vec2(i,j),id=c+g+uMk.z;float u=mh(id);if(u>n)continue;float v=mh(id+19.7),w=mh(id+7.1),z=mh(id+41.3);
    vec2 d=g+.2+.6*vec2(v,w)-f;d.x*=d.x>0.?1./st:1.6/st;float R=(.05+.40*z*z*z*z)*smoothstep(0.,.30,n-u+.03),l=length(d)+e*R,a=1.-smoothstep(R-sm,R+sm,l);o=max(o,vec2(a,a*R*sqrt(max(0.,1.-l*l/(R*R+1e-5)))));}
  return o;}
vec4 mudAt(vec3 p,vec3 nl,float fp){float k=uMk.x;vec3 a=abs(nl);float fine=1.-smoothstep(.006,.02,fp);vec2 q=a.z>.6?p.xy+vec2(p.z>0.?0.:31.,0.):a.x>.6?p.zy+vec2(p.x>0.?57.:77.,3.):p.xz+vec2(0.,113.);
  float n1=mn(q*2.1),n2=mn(q*6.7+9.),n3=gn(q*(a.y>.6?vec2(24.):vec2(27.,17.))+n2*1.5),n4=fine>0.?gn(q*79.+n1*4.):.5,y=p.y;vec2 cf=p.xy-vec2(1.53,.49),cr=p.xy-vec2(-1.36,.49);float ar=min(length(cf),length(cr)),A=smoothstep(1.02,.62,ar);
  float fh=smoothstep(.0045,.0012,fp),th=0.,veil=0.,h=0.,rag=(n3-.5)*.9+(n4-.5)*.5,lmp=.12+1.1*smoothstep(.38,.74,mn(q*3.7+61.));vec2 c;   /* lmp: smooth here, lumpy there */
  if(a.z>.6||a.y<=.6&&a.x<=.6){
    /* the flank. The fan of a wheel: r along it, b across it; what flies far has fallen a little */
    float L=.27+.32*k+.50*k*k,W=0.,S=0.,cl=0.,ch=0.;
    for(int i=0;i<2;i++){vec2 v=i==0?cf:cr;float r=length(v),b=atan(v.y,-v.x)+.16*max(r-.5,0.)*max(r-.5,0.),w=exp(-max(r-.55,0.)/(.16+.80*k))*smoothstep(-.42,-.02,b)*(1.-smoothstep(.55+.5*k,1.25+.75*k,b))*smoothstep(.40,.60,r);if(w<.02)continue;
      float lr=log(max(r,.1)),s=mn(vec2(lr*2.6,b*21.))*.6+mn(vec2(lr*6.,b*53.)+7.)*.4;W=max(W,w);S=max(S,s*w);
      float e=(n3-.5)*.9;c=clots(vec2(lr*6.5,b*11.)+float(i)*37.,w*(.06+.60*k),1.6,fp/r*11.,e);cl=max(cl,c.x);ch=max(ch,c.y*r*.09);c=clots(vec2(lr*17.,b*30.)+float(i)*17.,w*(.20+1.15*k),1.9,fp/r*30.,e);cl=max(cl,c.x);ch=max(ch,c.y*r*.033);
      if(fine>0.){c=clots(vec2(lr*44.,b*74.),w*(.4+1.4*k),1.5,fp/r*74.,0.);cl=max(cl,c.x*fine);ch=max(ch,c.y*r*.013);}}
    float f=(L-y)*2.7+A*(.55+.9*k)*smoothstep(1.15,.9,y)+(n1-.5)*1.05+(n2-.5)*.75+rag*.30+(S-.25*W)*1.7*k;th=smoothstep(.02,.34,f)*msat(k*4.);
    veil=smoothstep(-1.7,.25,f)*(.35+.65*n2)*.8+1.35*S+.5*W*W;
    /* loose splatter over all of it, less the higher up */
    float up=smoothstep(.45+1.35*k,.35+.35*k,y);c=clots(q*vec2(13.,15.),up*(.10+.34*k),1.25,fp*14.,(n3-.5)*.8);cl=max(cl,c.x);ch=max(ch,c.y*.07);if(fine>0.){c=clots(q*57.,up*(.18+.8*k),1.,fp*57.,0.);cl=max(cl,c.x*fine);ch=max(ch,c.y*.017);}
    h=max(ch*.33*fh,smoothstep(.0,1.1,f)*(.004+.008*n2+.0062*n3*lmp+.0018*n4*fh*lmp));th=max(th,cl);
    /* what the water drew down through it: thin runs, clean in the middle, thicker at the rims */
    float ru=mn(vec2(q.x*118.+n2*1.6,y*2.3+n1*3.)),rv=smoothstep(.70,.80,ru)*smoothstep(.35,.6,mn(q*vec2(9.,3.)+41.));veil*=1.-.42*rv;veil+=.30*smoothstep(.52,.66,ru)*(1.-smoothstep(.68,.76,ru))*veil;}
  else if(a.x>.6){bool bk=nl.x<0.;
    /* behind the truck the air whirls and paints the whole tail; the nose only drives through what others throw */
    float L=bk?.34+.50*k+.62*k*k:.32+.40*k+.12*k*k,f=(L-y)*(bk?1.9:2.6)+(n1-.5)*1.1+(n2-.5)*.8+rag*.35;th=smoothstep(.05,.42,f)*msat(k*4.);veil=smoothstep(bk?-1.7:-1.2,.3,f)*(.35+.65*n2)*(bk?1.:.8);
    float up=smoothstep((bk?.8:.55)+1.5*k,.5+.3*k,y);c=clots(q*11.,up*(.10+.42*k),1.2,fp*11.,(n3-.5)*.9);float cl=c.x,ch=c.y*.09;c=clots(q*33.,up*(.12+.6*k),1.1,fp*33.,(n4-.5)*.5);cl=max(cl,c.x);ch=max(ch,c.y*.03);h=max(ch*.33*fh,smoothstep(.0,1.1,f)*(.004+.008*n2+.006*n3*lmp));th=max(th,cl);
    float ru=mn(vec2(q.x*61.+n2*1.6,y*2.+n1*3.)),rv=smoothstep(.68,.78,ru)*smoothstep(.35,.6,mn(q*vec2(8.,3.)+41.));veil*=1.-.65*rv;veil+=.30*smoothstep(.52,.66,ru)*(1.-smoothstep(.68,.76,ru))*veil;th*=1.-.45*rv*smoothstep(.9,1.2,y);}
  else{/* what looks up catches what comes down: thick on steps and bumpers, specks on the bonnet, the roof, the rack */
    float f=(.62+.62*k-y)*2.4+(n1-.5)*1.2+(n2-.5)*.9+rag*.4;if(nl.y<0.)f=(.55+.7*k-y)*2.4+(n1-.5)*.8+(n2-.5)*.6;th=smoothstep(.0,.35,f)*msat(k*4.);veil=smoothstep(-1.6,.3,f)*(.3+.7*n2)*.9;
    float up=mix(1.,.45,smoothstep(1.2,2.0,y))*(1.-.35*smoothstep(.9,-.6,p.x)*step(1.2,y));c=clots(q*12.,up*(.03+.30*k*k+.08*k),1.3,fp*12.,(n3-.5)*.9);float cl=c.x,ch=c.y*.08;c=clots(q*38.,up*(.05+.62*k),1.2,fp*38.,0.);cl=max(cl,c.x);ch=max(ch,c.y*.026);h=max(ch*.33*fh,smoothstep(.0,1.1,f)*(.004+.007*n2+.005*n3*lmp));th=max(th,cl);veil=max(veil,.35*k*n2*up);}
  veil=msat(veil);if(fine>0.){float g=mn(q*210.)*.6+mn(q*410.)*.4;if(fp<.0008)g=mix(g,mn(q*930.),.45);veil=mix(veil,veil*.55+.75*smoothstep(1.-veil,1.25-veil,g+.22),fine*smoothstep(.0030,.0010,fp));}return vec4(th,msat(veil)*msat(k*2.2),h,n1*.45+n2*.35+n3*.2);}
/* the colour of mud: dark where it is deep and wet, lighter where it is thin and dries */
vec3 mudHue(vec4 m,float wet){return mix(uMdry,uMwet,msat(wet*(.72+.45*m.x)-.36*smoothstep(.45,.8,m.w)*(1.-.5*m.x)))*(.72+.55*m.w);}
`;
const BODY=`
uniform float uBody;uniform mat4 uM;uniform sampler2D uTyT;uniform float uTyre;uniform float uShine;
/* metal flakes: always about a dot and a half wide on the screen, finer ones melting together as they get far */
vec3 lnN0=vec3(0.);float lnK=1.;
void lnPaint(vec3 pc,inout vec3 alb,inout vec3 N,vec3 V,inout float mt){float o=max(log2(max(gFP,1e-6)*1.3/.0007),0.),l=floor(o),f=o-l;vec3 n=vec3(0.);
  for(int k=0;k<2;k++){vec3 c=floor(vL/(.0007*exp2(l+float(k))));n+=(vec3(h13(c),h13(c+17.1),h13(c+31.7))-.5)*(k==0?1.-f:f);}
  float NoV=max(dot(N,V),0.),y=lum(pc),e=pow(1.-NoV,1.6);lnN0=N;N=normalize(N+n*.11*pow(.60,o)*uDetail);mt=mix(.55,.28,sat(y*1.3));
  alb=pc*mix(vec3(1.02,1.,.965),vec3(.90,.985,1.06),e*sat(y*1.6));alb*=1.-.35*e*(1.-sat(y*1.4));}
/* the wall of a tyre, as a height: rings, letters, a knurled band */
float tyreH(float r,float a,float s){float h=0.;h+=smoothstep(.004,.0,abs(r-.268))*.6+smoothstep(.003,.0,abs(r-.281))*.4+smoothstep(.003,0.,abs(r-.392))*.5;
  h+=smoothstep(.0,.004,r-.396)*smoothstep(.004,0.,r-.408)*(.5+.5*sin(a*220.))*.7;
  h+=smoothstep(.0,.003,r-.292)*smoothstep(.003,0.,r-.300)*(.5+.5*sin(a*300.))*.35;
  float v=(r-.313)/.062;if(v>0.&&v<1.){vec2 uv=vec2(a*s*.31830989,v);h+=textureGrad(uTyT,uv,vec2(gFP/1.09,0.),vec2(0.,gFP/.062)).r*1.1;}
  return h;}
void lnParts(int m,vec3 V,bool tyre,inout vec3 N,inout vec3 Ng,inout vec3 alb,inout vec3 emc,inout float spec,inout float shin,inout float metal,inout float clear,inout float clearR,inout float ao){
  mat3 Mr=mat3(uM);vec3 Vl=normalize(transpose(Mr)*V);float on=uLamps,z=abs(vL.z);
  if(tyre){
    if(m==76||m==77){float r=length(vL.xy),a=atan(vL.y,vL.x),fade=1.-smoothstep(.002,.012,gFP);vec3 Nl=transpose(Mr)*Ng;float sw=smoothstep(.55,.8,abs(Nl.z))*step(r,.43);
      alb=vec3(.034,.0335,.033)*(.85+.3*vn3(vL*55.))*(1.+.25*uBody);spec=.12+.75*uBody;shin=4.;
      if(sw*fade>.01){float s=-sign(determinant(Mr))*sign(vL.z),e=.0012,h=tyreH(r,a,s),hr=tyreH(r+e,a,s),ha=tyreH(r,a+e/r,s);vec3 er=vec3(vL.xy/r,0.),et=vec3(-er.y,er.x,0.);N=normalize(N-Mr*(er*(hr-h)+et*(ha-h))/e*.0021*sw*fade);alb*=1.+.35*sat(h)*sw*fade;{float v=(r-.313)/.062;if(v>0.&&v<1.)alb=mix(alb,vec3(.42,.41,.39)*(.75+.35*vn3(vL*90.)),textureGrad(uTyT,vec2(a*s*.31830989,v),vec2(gFP/1.09,0.),vec2(0.,gFP/.062)).r*sw*uTyre);}shin=mix(4.,9.,sat(h)*sw);}
      float wt=sat(max(uFin.y,uWet*.9)*(.55+.9*vn3(vL*vec3(9.,9.,22.))+.5*smoothstep(.36,.46,r)-.25));alb*=1.-.45*wt;clear=.85*wt;clearR=.16+.14*vn3(vL*31.);Ng=normalize(mix(Ng,N,.7)+(vec3(vn3(vL*80.),vn3(vL*80.+7.),vn3(vL*80.+13.))-.5)*.10*wt*fade);}
    /* tyres full of mud: the grooves shut, the wall smeared from the edge inward, all of it wet */
    if(uMk.x>.001){float k=uMk.x,r=length(vL.xy);vec3 nl=transpose(Mr)*Ng;float s=sign(vL.z)*9.+uMk.z;vec2 pt=vL.xy+vL.z*vec2(.6,.8);float n1=mn(pt*6.5+s),n2=mn(pt*25.+s),n3=gn(pt*30.+s+n2),fl=smoothstep(.75,.45,abs(nl.z));
      float gv=smoothstep(.0,.012,.437+.030*k+.012*(n2-.5)+.006*(n3-.5)-r),wall=smoothstep(.0,.30,k*1.25+(r-.45)*mix(9.,3.2,k)+(n1-.5)*.8+(n2-.5)*.6+(n3-.5)*.25),th=msat(mix(wall,max(gv,.55*wall*n2*k),fl*step(.40,r)))*msat(k*4.);
      vec2 c=clots(pt*18.+s,.15+.6*k,1.,gFP*18.,(n3-.5)*.8);th=max(th,c.x*msat(k*3.)*(1.-fl));
      vec4 q=vec4(th,0.,th*(.003+.005*n2+.002*n3)+c.y*.012,n1*.45+n2*.3+n3*.25);float w=uMk.y;alb=mix(alb,mudHue(q,w),th*.96);metal*=1.-th;spec=mix(spec,.45,th);shin=mix(shin,8.,th);clear=mix(clear,.60*w,th);clearR=mix(clearR,mix(.12,.24,q.w)+min(.2,gFP*25.),th);
      vec3 ra=cross(dFdy(vP),Ng),rb=cross(Ng,dFdx(vP));float dt=dot(dFdx(vP),ra);vec3 gr=(dFdx(q.z)*ra+dFdy(q.z)*rb)*sign(dt)/max(abs(dt),1e-9);gr*=.8*smoothstep(.010,.0015,gFP)*inversesqrt(1.+2.2*dot(gr,gr));N=normalize(N-gr);Ng=normalize(Ng-gr*.32);}
  }else if(m==81&&(vL.x>1.&&(vL.x>2.2&&vL.y>1.1||vL.x<1.2))){
    /* a mirror bowl cut in facets, with the bulb seen in it */
    vec4 q=lampAt(vL);vec2 p=(vec2(z,vL.y)-q.xy)/q.z;float x0=vL.x>2.?2.268:1.032,xx=(vL.x-x0)/q.z,an=atan(p.y,p.x),r=length(p);float ca=(floor(an*2.8647890)+.5)/2.8647890,cr=(min(floor(r*3.),2.)+.5)/3.;vec2 c=vec2(cos(ca),sin(ca))*cr,w=mix(p,c*1.02,.62);
    float sz=vL.z<0.?-1.:1.;vec3 nb=normalize(vec3(.62,-w.y,-w.x*sz)),B=vec3(.62,0.,0.),rf=reflect(-Vl,nb),tb=normalize(B-vec3(xx,p.y,p.x*sz));float g=max(dot(rf,tb),0.);r=min(r,.999);
    vec3 lc=vec3(1.,.90,.72);float bk=beamK(Vl.x);emc=lc*on*(.10*pow(g,3.)+2.2*pow(g,26.)+14.*pow(g,300.)+.35*bk+3.*smoothstep(.20,.05,length(vec2(xx-.45,r)))) ;N=normalize(Mr*nb);alb=vec3(.86);metal=1.;spec=1.;shin=900.;clear=0.;}
  else if(vL.x>2.26&&vL.x<2.36&&vL.y>1.1&&length(vec2(min(abs(z-.565),abs(z-.715)),vL.y-1.185))<.021&&m!=81){/* the bulb itself */emc=vec3(1.,.86,.62)*on*(3.+9.*sat(Vl.x));}
  else if(m==96){/* one small lamp: a yellow chip in a white cup */float bk=beamK(Vl.x);emc=vec3(1.,.95,.86)*on*(1.4+1.6*bk);alb=vec3(.7,.62,.25);metal=0.;}
  else if(m==83||m==98||m==82||m==7||m==10){
    /* red and amber lamps: a clear skin, a honeycomb of prisms under it, and lights at the back that move against it as you pass */
    bool red=m==83||m==98||m==7;vec3 Nl=transpose(Mr)*Ng;bool back=abs(Nl.x)>.55;vec2 p=back?vec2(z,vL.y):vec2(vL.x,vL.y),v2=back?vec2(Vl.z*sign(vL.z),Vl.y)/max(abs(Vl.x),.3):vec2(Vl.x,Vl.y)/max(abs(Vl.z),.3);
    vec2 d1=p-v2*.007,d2=p-v2*.022;float fd=1.-smoothstep(.0012,.005,gFP);
    vec2 hq=d1*vec2(1.,1.1547)/.0062,hc=vec2(hq.x+hq.y*.5,hq.y),hf=abs(fract(hc)-.5);float hx=mix(.5,1.-smoothstep(.0,.5,max(hf.x,hf.y)),fd);
    float br=red?uBrake:0.,E=0.,base=0.;vec3 lc=red?vec3(1.,.026,.010):vec3(1.,.36,.03),deep=red?vec3(.16,.003,.002):vec3(.30,.085,.006);
    if(red&&vL.x<-2.1&&vL.y>1.1&&vL.y<1.5){vec2 c=vec2(.777,1.333),hs=vec2(.080,.052),q=abs(d2-c)-hs;if(!back){c=vec2(-2.27,1.333);hs=vec2(.065,.052);q=abs(d2-c)-hs;}float sd=length(max(q,0.))+min(max(q.x,q.y),0.);
      float tube=exp(-pow(abs(sd+.010)/.0055,2.)),halo=exp(-abs(sd+.010)/.018);vec2 g=(d2-c)/.0235,gi=clamp(floor(g+.5),vec2(-2.,-1.),vec2(2.,1.));float dt=length(g-gi);
      E=on*(tube*2.1+halo*.30)+br*(tube*3.+exp(-dt*dt*14.)*7.+exp(-dt*2.2)*1.1+.5);base=.05*on+.3*br;}
    else{float g=(p.x-v2.x*.012)/.0165,dt=abs(fract(g)-.5);float yy=1.;E=(on*(red?.9:1.)+br*3.)*(exp(-dt*dt*34.)*1.5+.28)*yy;base=.04*on;}
    emc=lc*(E*mix(.72,1.35,hx)+base*hx)*(m==98?.12:1.);alb=deep*(.6+.9*hx);metal=0.;spec=.6;shin=60.;clear=1.;clearR=.02;}
  else if(!tyre){
    /* salt that dried where the spray hit: a pale film low down, thick behind the wheels, drops and runs above it */
    if(uFin.z>.001&&(m==1||m==4||m==5||m==13||m==72||m==78||m==81||m==88||m==95||m==100||m==103||m==104||m==94)){
      vec3 nl=abs(transpose(Mr)*Ng);vec2 q=nl.z>.6?vL.xy:nl.x>.6?vL.zy+7.:vL.xz+vec2(0.,13.);float up=vL.y,arch=max(exp(-pow((vL.x-1.0)/.42,2.)),exp(-pow((vL.x+1.95)/.42,2.)));
      float n1=vn(q*vec2(3.1,2.3)),n2=vn(q*vec2(17.,9.)),n3=vn(q*vec2(71.,64.)),run=vn(vec2(q.x*46.,q.y*3.2));
      float lvl=.42+.62*uFin.z+.30*arch*uFin.z+(n1-.5)*.42,film=1.-smoothstep(lvl-.55,lvl+.05,up);
      vec4 c1=cell(q*78.),c2=cell(q*vec2(41.,30.));float th=1.-smoothstep(lvl-.1,lvl+.75,up);float dr=(1.-smoothstep(.10+.22*c1.w,.16+.24*c1.w,c1.x))*step(c1.w,th*.62)+(1.-smoothstep(.10+.2*c2.w,.17+.2*c2.w,c2.x*(1.+.3*n3)))*step(c2.w,th*.24);
      float fd=1.-smoothstep(.004,.016,gFP);dr=mix(th*.16,dr,fd);float k=sat(film*(.30+.45*n2+.25*n3)*(.75+.5*run)*1.1+dr*.62)*uFin.z*(nl.y>.8?.45:1.);k=sat(k*1.25);
      vec3 salt=vec3(.56,.545,.52)*(.8+.3*n3);alb=mix(alb,salt,k);metal*=1.-k;spec=mix(spec,.1,k);shin=mix(shin,2.,k*.9);clear*=1.-.93*k;clearR=mix(clearR,.22,sat(film*uFin.z*1.4));}
    /* mud, over everything but what is inside */
    if(uMk.x>.001&&!(m==73||m==74||m==75||m==84||m==85||m==89||m==90)){
      vec4 q=mudAt(vL,transpose(Mr)*Ng,gFP);float und=max(smoothstep(.93,.80,z)*smoothstep(.86,.70,vL.y),smoothstep(.93,.86,z)*smoothstep(.86,.66,min(length(vL.xy-vec2(1.53,.49)),length(vL.xy-vec2(-1.36,.49)))));q.x=max(q.x,und*msat(uMk.x*1.5)*(.55+.45*q.w));   /* the frame and the axles sit in it */
      float w=uMk.y,a=msat(max(q.x,q.y*.62)),r=smoothstep(.020,.003,gFP);vec3 mc=mudHue(q,w);alb=mix(alb,mc,a);emc*=1.-.86*q.x-.25*q.y;metal*=1.-a;spec=mix(spec,.30,a);shin=mix(shin,mix(5.,8.,w),a);clear=mix(clear*(1.-.55*q.y),.52*w,q.x);clearR=mix(clearR,mix(.13,.27,q.w),a);
      vec3 ra=cross(dFdy(vP),Ng),rb=cross(Ng,dFdx(vP));float dt=dot(dFdx(vP),ra);vec3 gr=(dFdx(q.z)*ra+dFdy(q.z)*rb)*sign(dt)/max(abs(dt),1e-9);gr*=r*.8*inversesqrt(1.+3.2*dot(gr,gr));N=normalize(N-gr);Ng=normalize(Ng-gr*.32);}
    /* black plastic and black metal have a skin that shines a little: light from the bright water and the horizon shows their shape */
    if(uBody>0.&&(m==13||m==14||m==27||m==72||m==78||m==87||m==88||m==94||m==95||m==100||m==102||m==103||m==104)){float g=vn3(vL*160.),d=1.-smoothstep(.02,.12,lum(alb));alb=mix(alb,max(alb,vec3(.052,.051,.052)*(.8+.4*g)),uBody*d*(1.-metal));spec=mix(spec,max(spec,1.7),uBody*(1.-metal));shin=mix(shin,max(shin,9.),uBody*(1.-metal));lnK=1.+1.1*uBody*(1.-metal);}
    /* the steel bars and plates are powder coated: satin, a soft sheen with a fine grain (a hard varnish there mirrors streaks of cloud, and it looks like planks of wood) */
    if(uBody>0.&&m==103){float w=1.-smoothstep(.0008,.004,gFP);clear*=mix(1.,.40,uBody);clearR=mix(clearR,max(clearR,.42),uBody);N=normalize(N+(vec3(vn3(vL*420.),vn3(vL*420.+9.),vn3(vL*420.+21.))-.5)*.10*w*uBody);}
    /* nothing on a truck is blacker than this */
    alb=max(alb,vec3(.018,.0182,.019));
    /* a coat of varnish is never quite flat */
    if(m==1&&gFP<.01)Ng=normalize(Ng+(vec3(vn3(vL*150.),vn3(vL*150.+9.),vn3(vL*150.+21.))-.5)*.0065*(1.-smoothstep(.003,.01,gFP)));
  }}
/* light from all round: what the mirror box round the truck sees in that direction, blurred to nothing but colour */
vec3 lnAmb(Surf s){vec3 a=textureLod(uProbe,normalize(s.N+vec3(0.,.45,0.)),uProbeLod-.6).rgb;return mix(ambient(s),a*s.diff*s.ao*uFin.w*(1.+.8*uBody)*mix(2.2,1.,sat(lum(s.diff)*4.)),.85);}
`;
const truckP=()=>{const S=rutShaders(),D=Object.assign({},P_LAND.defs);let f=S.FS;const r=(a,b)=>{if(f.split(a).length!==2){console.warn('lens: the truck cannot find '+a.slice(0,60));return;}f=f.replace(a,()=>b);};
  r('void main(){\n#ifdef TUFT',(f.includes('vec3 skyDome(')?'':K.GL_SKY)+LAMPS+MIRROR+MUD+BODY+'void main(){\n#ifdef TUFT');
  r('alb=pc;vec3 fc=floor(vL*420.);float fl=h13(fc);alb*=.975+.05*fl;','');
  r('N=normalize(N+(vec3(fl,h13(fc+17.1),h13(fc+31.7))-.5)*.35*sat(1.-gFP/.004)*uDetail);','');
  r('spec=.5;shin=60.;metal=.4;clear=1.;clearR=.035;dirty=true;','lnPaint(pc,alb,N,V,metal);spec=.5;shin=20.;clear=1.;clearR=.010;dirty=true;');
  /* the truck's own roof lamps are set to clear its nose: near a strong lamp their light is held back */
  r('c+=evalRec(s,A,B,C,vec4(C.w+.12,.03,0,0));','{float near=dot(B.rgb,vec3(1.))>90.?mix(.004,1.,smoothstep(2.8,6.,length(A.xyz-s.P))):1.;c+=near*evalRec(s,A,B,C,vec4(C.w+.12,.03,0,0));}');
  r('float load=coat.x,rain=max(uWet,uRain)','float load=max(coat.x-.05,0.)*uFin.x,rain=max(uFin.y,uRain)');
  r('  /* ---------- light it ---------- */','  lnParts(m,V,uMudOff>.01,N,Ng,alb,emc,spec,shin,metal,clear,clearR,ao);if(m==70||m==90||m==91)ssr=0.;\n');
  r('s.ao*=mix(.10,1.,ca);s.diff*=mix(.5,1.,sat(ca*1.6));','s.ao*=mix(.20,1.,ca);s.diff*=mix(.7,1.,sat(ca*1.6));');
  r('s.F0=mix(vec3(.04*sat(spec*3.)*f0k),alb,metal);','s.F0=mix(vec3(.04*sat(spec*3.)*f0k*lnK),alb,metal);');
  r('*filteredSun+ambient(s)+','*filteredSun+lnAmb(s)+');
  r('refl=textureLod(uProbe,reflect(-V,s.N),s.rough*uProbeLod).rgb*ew*so;ssr=0.;','refl=lnEnv(reflect(-V,dot(lnN0,lnN0)>0.?lnN0:s.N),vP,s.rough)*ew*so;ssr=0.;');
  r('vec3 cc=textureLod(uProbe,reflect(-V,Ng),s.clearR*uProbeLod*2.).rgb;','vec3 cR=reflect(-V,Ng);vec3 cc=lnEnv(cR,vP,s.clearR)*mix(.35,1.,sat(s.ao*1.3))*uShine;if(uBody>0.){float e=cR.y-.075;cc*=mix(1.,(2.0+3.2*exp(-e*e/(e>0.?.020:.0022)))*mix(1.,.50,smoothstep(.0,-.10,cR.y)),uBody*(1.-.8*sat(s.clearR*6.)));}');
  const key='truck'+f.length+JSON.stringify(D),h=X.P.truck;if(h&&h.src===f)return h.p;const p=G.program('lens truck',S.VS,f,D);G.finish(p);if(h)landDrop([h.p]);X.P.truck={src:f,p};return p;};
/* the windows and the lamps' front glasses, laid over what is behind them */
const glassP=()=>{const S=rutShaders();return prog2('glass',`
in vec3 vP;in vec3 vN;in vec4 vC;in float vMat;in vec3 vL;in vec4 vCur;in vec4 vPrev;in vec2 vUV;
layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec4 oVel;uniform mat4 uM;uniform float uLamps;uniform float uSide;
${LAMPS+MIRROR+MUD}
vec3 glLight(Surf s){vec3 c=dynLights(s);if(uCSMOn>0.){float h=length(uCam-s.P)<uCSMS.x?csmLayer(s.P,s.N,0,.6):csmLayer(s.P,s.N,1,.6);c+=brdfL(s,uSunDir,uSunCol*(h<0.?1.:h),.003);}return c;}
void main(){int m=int(vMat+.5);vec3 N=normalize(vN),V=normalize(uCam-vP);bool fr=dot(N,V)>0.;if(fr!=(uSide>0.))discard;if(!fr)N=-N;mat3 Mr=mat3(uM);vec3 Vl=normalize(transpose(Mr)*V);float px=length(fwidth(vP)),al=0.,z=abs(vL.z);vec3 E=vec3(0.);vec4 mu=vec4(0.);
  Surf s;s.P=vP;s.V=V;s.N=N;s.Nc=N;s.diff=vec3(0.);s.F0=vec3(.045);s.rough=.03;s.ao=1.;s.clear=0.;s.clearR=.03;s.spec=1.;s.trans=0.;float NoV=max(dot(N,V),1e-3),F=.045+.955*pow(1.-NoV,5.);F=min(1.,F*1.75);
  if(m==2||m==3){
    /* car glass: grey-green, darker in the back; a breath of dried spray on it that catches the light, wiped in two arcs in front */
    float T=m==3?.66:.26;T=pow(T,1./max(NoV,.35)*.8);float wipe=0.;if(m==3&&vL.x>.1&&abs((transpose(Mr)*N).y)>.3){vec2 q=vec2(vL.z,(vL.x-.98)*-1.25);for(int i=0;i<2;i++){float r=length(q-vec2(i==0?-.52:.10,.0));wipe=max(wipe,smoothstep(.60,.585,r)*smoothstep(.12,.14,r));}}
    vec2 q=vec2(vL.x+vL.z,vL.y);float dust=(.35+.4*vn(q*5.)+.25*vn(q*41.))*(1.-.85*wipe)*(.012+.16*uFin.z*(1.-smoothstep(1.35,2.0,vL.y)*.6));
    s.diff=vec3(.62,.61,.60);s.trans=.8;s.rough=.05;vec3 d=glLight(s)+textureLod(uProbe,N,uProbeLod-.6).rgb*s.diff;E+=d*dust;al=1.-T*(1.-dust);al=mix(al,1.,F);
    if(uMk.x>.001){vec3 nl=transpose(Mr)*N*uSide;if(m==3&&nl.x>.25)nl=vec3(1.,0.,0.);mu=mudAt(vL,nl,px);float k=uMk.x,g1=mn(q*3.3),g2=mn(q*vec2(90.,31.));mu.y=max(mu.y,k*(.22+.75*g1*g1)*(.7+.6*g2)*(m==3?1.1:mix(1.,.45,smoothstep(1.45,1.95,vL.y))));
      if(m==3&&nl.x>.1){/* two arcs wiped clean, with the mud the blades pushed aside lying in a line at their ends */float rim=0.;for(int i=0;i<2;i++){float r=length(vec2(vL.z,(vL.x-.98)*-1.25)-vec2(i==0?-.52:.10,0.));rim=max(rim,exp(-pow((r-.612)/.012,2.)));}
        mu.x=max(mu.x,rim*step(wipe,.5)*k*(.4+g1));mu.x*=1.-.97*wipe;mu.y*=1.-.86*wipe;mu.y+=.05*k*wipe*(.4+g2);}
      mu.y*=.62;}
    s.diff=vec3(0.);}
  else{
    al=.10;if(m==108&&uSide>0.){vec4 k=lampAt(vL);float sz=vL.z<0.?-1.:1.;vec2 p=(vec2(z,vL.y)-k.xy)/k.z;vec3 lc=k.w>.5?vec3(1.,.955,.88):vec3(1.,.90,.72);vec2 v2=vec2(Vl.z*sz,Vl.y);
      if(k.w<.5){/* round: upright ribs with a plain window in the middle, each rib bending the view a little */
        float r=length(p),rb=fract(p.x*4.5+.5)-.5,cr=abs(rb),bnd=mix(1.,.0,smoothstep(.010,.030,px/k.z*4.5));vec2 t=vec2(rb*.55*bnd,(fract(p.y*1.5)-.5)*.10);if(r<.30)t*=.15;vec3 w=normalize(Vl+vec3(0.,t.y,t.x*sz));
        float b=beamK(w.x)*.5+beamK(Vl.x)*.5,edge=smoothstep(1.02,.90,r);E+=lc*uLamps*25.*b*(.55+.45*cos(rb*6.28)*bnd)*edge*(.55+.6*exp(-r*r*2.6));N=normalize(N+Mr*vec3(0.,0.,rb*.35*bnd*sz));al=.14+.10*cr*bnd;}
      else{/* a pod: nine cups behind a flat glass */float pt=vL.y>2.?.024:.020;vec2 q=vec2(z,vL.y)-k.xy;vec2 qq=q+v2/max(Vl.x,.3)*.004;vec2 id=clamp(floor(qq/pt+.5),-1.,1.),l=(qq-id*pt)/(pt*.5);float r=length(l),cup=smoothstep(1.04,.92,r);vec2 off=v2/max(Vl.x,.25)*.55;
        float b=beamK(Vl.x),cres=exp(-dot(l+off,l+off)*3.2);E+=lc*uLamps*25.*cup*(b*(.35+.65*(1.-r*r*.7))+.16*cres+.03);E+=lc*uLamps*25.*(1.-cup)*b*.05;al=.10;}}
    al=mix(al,1.,F);if(uMk.x>.001&&uSide>0.){mu=mudAt(vL,transpose(Mr)*N,px);mu.xy*=vec2(.55,.45);E*=(1.-.9*mu.x)*(1.-.5*mu.y);}}
  vec3 R=reflect(-V,N);vec3 c=E+lnEnv(R,vP,.03)*F;s.N=N;s.F0=vec3(.045);if(uSide>0.)c+=glLight(s);
  if(mu.x+mu.y>.003){float a=msat(max(mu.x,mu.y));s.diff=mudHue(mu,uMk.y)*(uSide>0.?1.:.16);s.trans=.25*(1.-mu.x);s.F0=vec3(.03);s.rough=.35;vec3 d=glLight(s)+textureLod(uProbe,normalize(N+vec3(0.,.45,0.)),uProbeLod-.6).rgb*s.diff*1.3+lnEnv(R,vP,.3)*F*uMk.y*.6;c=mix(c,d,a);al=mix(al,1.,a);}
  if(any(isnan(c))||any(isinf(c)))c=vec3(0.);oCol=vec4(min(c,vec3(6e4)),al);oNrm=vec4(0.);oVel=vec4(0.);}`,S.VS);};
const prog2=(n,fs,vs)=>{const p=prog(n,K.GL_LIT().replace(/vec3 envAt[\s\S]*$/,'')+fs,vs,{NOTOWN:1});p.own=false;return p;};
/* what is moulded into the wall of the tyres */
const tyreT=()=>{if(X.tyT)return X.tyT;const c=document.createElement('canvas');c.width=4096;c.height=128;const g=c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,4096,128);g.fillStyle='#fff';g.textBaseline='middle';
  g.font='900 112px "Saira Condensed",Impact,sans-serif';g.fillText('NOIZY STUDIO',60,68,1250);g.font='800 70px "Saira Condensed",Impact,sans-serif';g.fillText('MUD  TERRAIN',1560,68,760);g.font='600 46px "Saira Condensed",sans-serif';g.fillText('LT315/75R16   127/124Q   M+S',2560,40,900);g.fillText('TUBELESS   LOAD RANGE E   ROTATION',2560,94,900);
  g.fillRect(3560,24,8,80);for(let i=0;i<7;i++)g.fillRect(3620+i*44,34+(i%2)*10,26,60-(i%2)*20);
  const t=G.texture(4096,128,'rgba8',{mips:true,wrap:'repeat',aniso:8});gl.bindTexture(gl.TEXTURE_2D,t.t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.generateMipmap(gl.TEXTURE_2D);return X.tyT=t;};
const fin=()=>{const q=K.finish??(filmNow()?true:null);return q?(typeof q==='object'?q:{}):null;};
const cars=()=>[GAME.car,...K.list];
const MUDC={wet:[.105,.070,.045],dry:[.36,.28,.20]};
const finU=()=>{const t=GAME.car,f=fin()||{},y=Math.max(K.gy(t.p[0],t.p[2]),K.water(t.p[0],t.p[2])>-1e8?K.water(t.p[0],t.p[2]):-1e9);return {uFin:[f.mud??0,f.wet??0,Math.max(0,Math.min(1,K.saltDirt||0)),f.fill??2],uMwet:(K.MUD||MUDC).wet,uMdry:(K.MUD||MUDC).dry,uBody:f.body??K.body??(K.L&&K.L.body)??0,uTyre:f.letters??.25,uShine:f.shine??1.7,uFloor:[t.p[0]-RO[0],t.p[1]+1.1-RO[1],t.p[2]-RO[2],y-RO[1]]};};
/* somebody at the wheel. A cap, dark glasses, a cloth over nose and mouth against the salt, a hooded jacket, both hands on the wheel; made once as one smooth skin over simple bodies (a net laid where their distance is 0) */
const driver=()=>{if(X.man&&X.man.v===4)return X.man;const cap=(p,a,b,r0,r1)=>{const d=K.sub3(b,a),q=K.sub3(p,a),h=Math.max(0,Math.min(1,K.dot(q,d)/K.dot(d,d)));return Math.hypot(q[0]-d[0]*h,q[1]-d[1]*h,q[2]-d[2]*h)-(r0+(r1-r0)*h);},ell=(p,c,r)=>{const x=(p[0]-c[0])/r[0],y=(p[1]-c[1])/r[1],z=(p[2]-c[2])/r[2],l=Math.hypot(x,y,z),g=Math.hypot(x/r[0],y/r[1],z/r[2]);return g>1e-6?l*(l-1)/g:-Math.min(...r);},sm=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25;};
  const parts=p=>{const z=Math.abs(p[2]),q=[p[0],p[1],z];let skin=ell(p,[-.128,1.722,0],[.096,.118,.076]);skin=sm(skin,ell(p,[-.092,1.662,0],[.066,.058,.054]),.04);skin=sm(skin,ell(p,[-.030,1.708,0],[.020,.026,.014]),.02);skin=sm(skin,ell(q,[-.135,1.708,.079],[.024,.034,.010]),.012);skin=sm(skin,cap(p,[-.165,1.64,0],[-.20,1.52,0],.054,.06),.03);
    const hand=sm(ell(q,[.335,1.375,.155],[.046,.050,.034]),cap(q,[.33,1.375,.155],[.24,1.33,.175],.028,.030),.03);
    let c=Math.max(ell(p,[-.142,1.752,0],[.112,.106,.092]),1.748-p[1]);c=Math.min(c,Math.max(ell(p,[-.045,1.752,0],[.118,.013,.074]),-.075-p[0]));
    let j=cap([p[0],p[1],p[2]*.60],[-.205,1.40,0],[-.19,1.03,0],.108,.112);j=sm(j,cap(q,[-.205,1.475,.03],[-.205,1.445,.165],.062,.064),.05);j=sm(j,ell(p,[-.225,1.535,0],[.088,.050,.092]),.05);j=sm(j,cap(q,[-.20,1.44,.185],[-.02,1.235,.245],.062,.050),.045);j=sm(j,cap(q,[-.02,1.235,.245],[.255,1.335,.175],.050,.036),.035);
    j+=.0035*Math.sin(p[1]*61+Math.sin(p[0]*37)*1.6)*Math.sin(z*43+p[0]*29);let f=ell(p,[-.094,1.664,0],[.080,.070,.064]);f=sm(f,ell(p,[-.030,1.700,0],[.026,.024,.018]),.03);f=sm(f,cap(p,[-.155,1.65,0],[-.205,1.53,0],.066,.078),.05)+.0022*Math.sin(p[1]*150+p[0]*40+z*30);
    const g=Math.min(ell(q,[-.048,1.727,.033],[.020,.019,.027]),ell(p,[-.034,1.732,0],[.008,.005,.02]),cap(q,[-.06,1.732,.062],[-.13,1.728,.079],.0045,.004));return [skin,c,j,hand,f,g];};
  const pos=[],nrm=[],col=[],mat=[],idx=[];
  /* every piece has its own net, fine where it is small, so the edges between cloth, skin and glass stay clean */
  const net=(w,o,size,h,C,M)=>{const D=p=>parts(p)[w],n=size.map(v=>Math.ceil(v/h)),V=new Float32Array((n[0]+1)*(n[1]+1)*(n[2]+1)),at=(i,j,k)=>i+(n[0]+1)*(j+(n[1]+1)*k),pt=(i,j,k)=>[o[0]+i*h,o[1]+j*h,o[2]+k*h];
    for(let k=0;k<=n[2];k++)for(let j=0;j<=n[1];j++)for(let i=0;i<=n[0];i++)V[at(i,j,k)]=D(pt(i,j,k));const id=new Int32Array(V.length).fill(-1);
    for(let k=0;k<n[2];k++)for(let j=0;j<n[1];j++)for(let i=0;i<n[0];i++){let m=0;const c=[0,0,0];for(let e=0;e<12;e++){const a=e>>2,b=(a+1)%3,d=(a+2)%3,u=[0,0,0],v=[0,0,0];u[b]=v[b]=e&1;u[d]=v[d]=e>>1&1;v[a]=1;const f=V[at(i+u[0],j+u[1],k+u[2])],g=V[at(i+v[0],j+v[1],k+v[2])];if(f<0===g<0)continue;const t=f/(f-g);m++;for(let q=0;q<3;q++)c[q]+=u[q]+(v[q]-u[q])*t;}if(!m)continue;
      const p=pt(i+c[0]/m,j+c[1]/m,k+c[2]/m),E=h*.3,a=[0,1,2].map(d=>{const u=p.slice(),v=p.slice();u[d]+=E;v[d]-=E;return D(u)-D(v);}),l=Math.hypot(...a)||1;id[at(i,j,k)]=pos.length/3;pos.push(p[0],p[1],p[2]-.42);nrm.push(a[0]/l,a[1]/l,a[2]/l);col.push(...C,0);mat.push(M);}
    for(let k=1;k<n[2];k++)for(let j=1;j<n[1];j++)for(let i=1;i<n[0];i++)for(let a=0;a<3;a++){const s=[i,j,k],t=s.slice();t[a]++;const f=V[at(...s)],g=V[at(...t)];if(f<0===g<0)continue;const b=(a+1)%3,d=(a+2)%3,c=(x,y)=>{const u=s.slice();u[b]-=x;u[d]-=y;return id[at(...u)];},Q=[c(1,1),c(0,1),c(0,0),c(1,0)];if(Q.includes(-1))continue;idx.push(Q[0],Q[1],Q[2],Q[0],Q[2],Q[3]);}};
  net(0,[-.25,1.5,-.12],[.27,.38,.24],.0085,[.20,.105,.065],73);net(1,[-.28,1.72,-.12],[.38,.16,.24],.0075,[.010,.011,.012],75);net(2,[-.36,.98,-.34],[.68,.66,.68],.014,[.040,.046,.050],75);net(3,[.18,1.27,-.24],[.24,.18,.48],.0095,[.20,.105,.065],73);net(4,[-.31,1.44,-.12],[.34,.34,.24],.0085,[.022,.105,.112],75);net(5,[-.16,1.69,-.10],[.16,.08,.20],.0042,[.004,.004,.005],72);
  if(X.man)freeMesh(X.man);X.man=makeMesh({pos:new Float32Array(pos),nrm:new Float32Array(nrm),col:new Float32Array(col),mat:new Float32Array(mat),idx:new Uint32Array(idx)});X.man.v=4;return X.man;};
const seated=(rr,U)=>{const u=CUR.u,m=driver();gl.disable(gl.CULL_FACE);for(const t of cars()){const M=t.drawPrev&&t.drawPrev.body;if(!M||t.empty)continue;const c=U.uCam,d=Math.hypot(M[12]-c[0],M[13]-c[1],M[14]-c[2]);if(d>45)continue;
    carUniformsW(t,null,0);gl.uniform1f(u.uMudLocal,1);gl.uniform1f(u.uMudOff,0);gl.uniform1f(u.uPrevOn,1);gl.uniform1f(u.uHC,1);gl.uniform1f(u.uDirt,0);const o=RO[0]+RO[2]*1e5;if(t.lnF!==rr.frameN){t.lnPrev=t.lnO===o?t.lnCur:null;t.lnCur=M.slice();t.lnO=o;t.lnF=rr.frameN;}const p=t.lnPrev||M;gl.uniformMatrix4fv(u.uM,false,M);gl.uniformMatrix4fv(u.uPrevM,false,p);drawMesh(m);}
  gl.uniform1f(u.uMudLocal,0);gl.uniform1f(u.uPrevOn,0);gl.uniform1f(u.uLamps,0);gl.uniform1f(u.uBrake,0);gl.bindVertexArray(null);};
/* the truck exists three times: the hero's fine model, the one other trucks use, and that one from afar */
const mods=()=>{const S=HCLOW.crawler&&HCLOW.crawler.S;return [S,S&&S.far,DYB.S2.get('crawler')].filter(Boolean);};
const modOf=t=>{const S=(t===GAME.car&&rcS2Drive()?s2For(t.bi):null)||hcLow(t.bi);return S?hcLodOf(t,S,false):null;};
wrap(CARHOOK,'opaque',o0=>function(rr,U,texs){const f=fin();if(!f)return o0.call(this,rr,U,texs);
    X.smooth();const keep=P_LAND,Pt=truckP(),off=[];for(const q of mods()){for(const k of ['bodyG','hoodG'])if(q[k]){off.push([q,k,q[k]]);q[k]=null;}}
  P_LAND=Pt;G.use(Pt);const u=finU();for(const k in u)G.uni(Pt,k,u[k]);G.tex(Pt,{uTyT:tyreT(),uSkyTex:K.skyTex});
  try{o0.call(this,rr,U,texs);if(f.driver!==0&&f.driver!==false)seated(rr,U);}finally{P_LAND=keep;for(const [q,k,m] of off)q[k]=m;}});
if(!X.glass){X.glass={glass(rr,U,texs){window.K.__glass&&window.K.__glass(rr,U,texs);}};R.extra.push(X.glass);}
K.__glass=(rr,U,texs)=>{if(!fin())return;const P=glassP();G.use(P);G.set(P,U);G.tex(P,texs);G.tex(P,{uSkyTex:K.skyTex});const u=finU();for(const k in u)G.uni(P,k,u[k]);for(const k of ['uInst','uMLv'])G.uni(P,k,0);G.uni(P,'uPrevOn',1);G.uni(P,'uFarDrop',[0,0,0,0]);
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);
  for(const t of cars()){const M=t.drawPrev&&t.drawPrev.body;if(!M)continue;const c=U.uCam,d=Math.hypot(M[12]-c[0],M[13]-c[1],M[14]-c[2]);if(d>220)continue;const S=modOf(t);if(!S)continue;const pn=['bodyG','hoodG'].map(k=>S[k]).filter(Boolean);if(!pn.length)continue;G.uni(P,'uM',M);G.uni(P,'uPrevM',M);G.uni(P,'uLamps',lampOf(t));G.uni(P,'uMk',mudOf(t));for(const s of [-1,1]){G.uni(P,'uSide',s);pn.forEach(drawMesh);}}
  gl.bindVertexArray(null);};
/* how muddy one truck is: car.mud, or K.mudDirt for all; how wet (car.mudWet, K.mudWet, 1), and its own pattern */
const mudOf=t=>{const c=(v,d)=>Math.max(0,Math.min(1,v??d));return [c(t.mud??K.mudDirt,0),c(t.mudWet??K.mudWet,1),(cars().indexOf(t)%7)*53,0];};
/* how bright a truck's own lamps are: out when it is dark, and dimmed with the light they throw */
const lampOf=t=>APP.lights&&!t.dark?(K.lampK??1)*(t.lampK??1)*((K.L&&K.L.face)??1):0;
{const c0=carUniformsW.base||carUniformsW;carUniformsW=function(t,v,d){c0(t,v,d);if(fin()){gl.uniform1f(CUR.u.uLamps,lampOf(t));if(CUR.P&&CUR.P.u.uMk)G.uni(CUR.P,'uMk',mudOf(t));}};carUniformsW.base=c0;}
/* the red pool behind a truck fades out instead of ending in a hard arc */
{const c0=carLights.lens?carLights.base:carLights,e0=Math.cos(1.3);carLights=function(t,L){c0(t,L);if(fin())for(const q of L.dyn)if(q.type===1&&Math.abs(q.cosO-e0)<1e-9){q.type=0;q.pos=q.pos.map((v,i)=>v+q.dir[i]*.4);q.r=q.r>8?8:5;q.col=q.col.map(v=>v*.35);}};carLights.lens=true;carLights.base=c0;}
/* the box of six small pictures that shiny things mirror: how fine */
const probeSize=n=>{const q=R.Q;q.probe=n;G.del(R.probe);G.del(R.probeDepth);R.probe=G.texture(n,n,'rgba16f',{cube:true,mips:true});R.probeDepth=G.texture(n,n,'depth32f');R.probeFB=[0,1,2,3,4,5].map(f=>G.target([{tex:R.probe,face:f}],R.probeDepth));R.probeFace=0;R.probeFilled=0;R.texs=null;R.passObjects();R.U.uProbeLod=Math.log2(n)-1;};

X.probe0=X.probe0||256;

/* ---------- 2. A PICTURE OUT OF SEVERAL ---------- */
K.subs=K.subs||1;
wrap(K,'begin',B0=>(S,T0)=>{K.lens=S.lens||null;X.T0=T0;X.pass=null;{const f=fin(),n=f?f.probe||512:X.probe0;if(R.Q.probe!==n)probeSize(n);}X.cut=false;X.last=undefined;return B0(S,T0);});
wrap(K,'picture',P0=>(T,dt=1/30)=>{const n=K.dry||T<X.T0-1e-4?1:Math.max(1,Math.min(8,Math.round(K.shot.sub??K.subs??1)));
  if(n===1){X.pass=null;X.last=T;return P0(T,dt);}
  const sh=K.shutter??.5,d=sh*dt/n;let r;for(let i=0;i<n;i++){const t=T+sh*dt*((i+.5)/n-.5),gap=Math.max(1e-4,t-(X.last??t-dt));X.pass={i,n};const k=K.shutter;K.shutter=Math.min(1,d/gap);try{r=P0(t,gap);}finally{K.shutter=k;}X.last=t;}
  X.pass=null;return r;});
wrap(K,'still',S0=>o=>{const n=o.n??10,T=o.T||10;X.hold=T+(n-1)/30;return S0(Object.assign({lens:null},o,{init(k){X.T0=X.hold;o.init&&o.init(k);}}));});
wrap(R,'probePass',p0=>S=>{if(X.pass&&X.pass.i>0&&!S.cut)return;return p0(S);});
/* the trucks' surfaces come with their slopes rounded to 1 part in 127: enough for a game, but a mirror shows it as patches. Here every slope is
   moved, within the rounding, to agree with its neighbours. Once, when this file is first loaded (half a second) */
/* a pane is one gently curved sheet: the sheet that fits its corners best gives the slopes */
const panes=(N,vb,d,q)=>{const nv=q.nv,P=i=>[0,1,2].map(a=>q.mn[a]+(q.mx[a]-q.mn[a])*d.getUint16(i*12+a*2,true)/65535),G4={};for(let i=0;i<nv;i++){const m=vb[i*12+9];if(m!==2&&m!==3)continue;const x=N[i*3],z=N[i*3+2],p=P(i),k=Math.abs(z)>.6?(p[2]>0?'l':'r'):Math.abs(x)>.25&&Math.abs(p[2])<.95?(p[0]>0?'f':'b'):0;if(k)(G4[k]=G4[k]||[]).push([i,p]);}
  for(const k in G4){const L4=G4[k],side=k==='l'||k==='r',uv=p=>side?[p[0],p[1]-1.7]:[p[1]-1.7,p[2]],h=p=>side?p[2]:p[0],row=(u,v)=>[1,u,v,u*u,u*v,v*v],A=Array.from({length:6},()=>Array(7).fill(0));
    for(const [,p] of L4){const b=row(...uv(p)),y=h(p);for(let i=0;i<6;i++){for(let j=0;j<6;j++)A[i][j]+=b[i]*b[j];A[i][6]+=b[i]*y;}}
    for(let i=0;i<6;i++){A[i][i]+=1e-6;let m=i;for(let j=i+1;j<6;j++)if(Math.abs(A[j][i])>Math.abs(A[m][i]))m=j;[A[i],A[m]]=[A[m],A[i]];for(let j=0;j<6;j++)if(j!==i){const f=A[j][i]/A[i][i];for(let c=i;c<7;c++)A[j][c]-=f*A[i][c];}}const C=A.map((r,i)=>r[6]/r[i]);
    for(const [i,p] of L4){const [u,v]=uv(p),du=C[1]+2*C[3]*u+C[4]*v,dv=C[2]+C[4]*u+2*C[5]*v;let n=side?[-du,-dv,1]:[1,-du,-dv];const l=Math.hypot(...n),g=n[0]*N[i*3]+n[1]*N[i*3+1]+n[2]*N[i*3+2]<0?-1:1;if(Math.abs(n[0]*N[i*3]+n[1]*N[i*3+1]+n[2]*N[i*3+2])/l<.9)continue;for(let a=0;a<3;a++)N[i*3+a]=n[a]/l*g;}}};
const slopes=async()=>{if(X.slopes&&X.slopes.v===3||typeof HC_LOWD==='undefined'||!HC_LOWD.crawler)return;const S=HCLOW.crawler&&HCLOW.crawler.S;if(!S)return;const [J,b64]=HC_LOWD.crawler;await HC_MO.ready;const z=await(await fetch('data:application/octet-stream;base64,'+b64)).blob(),B=new Uint8Array(await new Response(z.stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());X.slopes={v:3};if(HCLOW.crawler.S)HCLOW.crawler.S.slopes=0;
  for(const nm of ['body','bodyG','hood','wheel']){const q=J.p[nm],nv=q.nv,vb=new Uint8Array(nv*12),ib=new Uint8Array(q.ni*4);HC_MO.decodeVertexBuffer(vb,nv,12,B.subarray(q.v[0],q.v[0]+q.v[1]));HC_MO.decodeIndexBuffer(ib,q.ni,4,B.subarray(q.x[0],q.x[0]+q.x[1]));
    const I=new Uint32Array(ib.buffer),d=new DataView(vb.buffer),id=new Uint32Array(nv),map=new Map(),q0=[];
    for(let i=0;i<nv;i++){const o=i*12,k=d.getUint16(o,true)+','+d.getUint16(o+2,true)+','+d.getUint16(o+4,true)+','+d.getInt8(o+6)+','+d.getInt8(o+7)+','+d.getInt8(o+8);let m=map.get(k);if(m===undefined){m=map.size;map.set(k,m);q0.push(d.getInt8(o+6)/127,d.getInt8(o+7)/127,d.getInt8(o+8)/127);}id[i]=m;}
    const n=map.size,c=Float32Array.from(q0),a=new Float32Array(q0),s=new Float32Array(n*3),w=new Float32Array(n),h=.62/127;
    for(let it=0;it<24;it++){s.fill(0);w.fill(0);for(let t=0;t<I.length;t+=3)for(let e=0;e<3;e++){const u=id[I[t+e]]*3,v=id[I[t+(e+1)%3]]*3;if(u===v)continue;if(c[u]*c[v]+c[u+1]*c[v+1]+c[u+2]*c[v+2]<.985)continue;for(let k=0;k<3;k++){s[u+k]+=a[v+k];s[v+k]+=a[u+k];}w[u/3]++;w[v/3]++;}
      for(let i=0;i<n;i++)if(w[i]){const o=i*3,f=.75/w[i];for(let k=0;k<3;k++)a[o+k]=Math.min(c[o+k]+h,Math.max(c[o+k]-h,a[o+k]*.25+s[o+k]*f));}}
    const N=new Float32Array(nv*3);for(let i=0;i<nv;i++){const o=id[i]*3,l=Math.hypot(a[o],a[o+1],a[o+2])||1;for(let k=0;k<3;k++)N[i*3+k]=a[o+k]/l;}X.slopes[nm]=N;if(nm==='bodyG')panes(N,vb,d,q);}};
const smooth=()=>{const S=HCLOW.crawler&&HCLOW.crawler.S;if(!S||!X.slopes||S.slopes)return;S.slopes=true;for(const k in X.slopes)if(k!=='v'){const m=S[k];if(m&&m.bufs&&m.bufs[1]){gl.bindBuffer(gl.ARRAY_BUFFER,m.bufs[1]);gl.bufferSubData(gl.ARRAY_BUFFER,0,X.slopes[k]);}}};
X.smooth=smooth;
return slopes().then(()=>'the lens is on');
})()
