// The deck of the ship close to the lens, inside cloud (group DECK, shot a2). The page's own ship is a game model: painted crystals, 18-sided cups, one flat light.
//   scripts:['lib/raillight-page.js','lib/railset-page.js','lib/deck-page.js'], in setup (after the cloud's own):  DECK.build({…})      before every picture:  DECK.at(s,X,k)   k = how bright the lamps are
// What it does: the two crystal lamps are built anew (cut crystals with fire inside, turned and engraved brass, claws, beads, real furnace windows), a real grating in the hatch,
// and everything of the ship gets one light: ten crystals as lamps, the cloud all round as sky, wet planks and brass that mirror both, people who throw shadows across the deck.
// All sums are done in the ship's own metres (x port, y up, z bow).
window.DECK=(()=>{const OLD=window.DECK,T=THREE,V=(...a)=>new T.Vector3(...a),V4=(...a)=>new T.Vector4(...a),TAU=Math.PI*2;
 const rndA=i=>{const x=Math.sin(i*127.1+17.3)*43758.5453;return x-Math.floor(x)};const LAMPS=[-4.78,3.31],Y0=-.035;
 const U={kEye:{value:V()},kA:{value:Array.from({length:10},()=>V4())},kB:{value:Array.from({length:10},()=>V4())},kP:{value:1},pA:{value:Array.from({length:3},()=>V4(0,-9,0,0))},pB:{value:Array.from({length:3},()=>V4(0,-9,0,0))},
  kTime:{value:0},cNoi:{value:null},kUp:{value:V(.30,.27,.52)},kSide:{value:V(.20,.17,.36)},kDown:{value:V(.018,.020,.070)},kKey:{value:V(.34,.28,.46)},kDir:{value:V(.75,.35,.66).normalize()},kFog:{value:1},kLampC:{value:V(1.75,.62,.155)},tScroll:{value:null},tScr:{value:null},uTime:{value:0}};
 // ---------- pictures made by arithmetic: a band of leaf scrolls in relief, and worn metal
 const toTex=(D,w,h,wrap=T.RepeatWrapping)=>{const t=new T.DataTexture(D,w,h,T.RGBAFormat);t.wrapS=t.wrapT=wrap;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=8;t.needsUpdate=true;return t};
 let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
 const blur=(H,w,h,r)=>{const o=new Float32Array(w*h),q=new Float32Array(w*h);for(let y=0;y<h;y++){let s=0;for(let i=-r;i<=r;i++)s+=H[y*w+((i+w)%w)];for(let x=0;x<w;x++){o[y*w+x]=s/(2*r+1);s+=H[y*w+(x+r+1)%w]-H[y*w+(x-r+w)%w]}}for(let x=0;x<w;x++){let s=0;for(let i=-r;i<=r;i++)s+=o[Math.max(0,Math.min(h-1,i))*w+x];for(let y=0;y<h;y++){q[y*w+x]=s/(2*r+1);s+=o[Math.min(h-1,y+r+1)*w+x]-o[Math.max(0,y-r)*w+x]}}return q};
 const pack=(H,w,h,k,wrapY)=>{const B=blur(H,w,h,9),D=new Uint8Array(w*h*4),at=(x,y)=>H[(wrapY?(y+h)%h:Math.max(0,Math.min(h-1,y)))*w+(x+w)%w];for(let y=0;y<h;y++)for(let x=0;x<w;x++){const dx=(at(x-1,y)-at(x+1,y))*k,dy=(at(x,y-1)-at(x,y+1))*k,l=Math.hypot(dx,dy,1),o=(y*w+x)*4;D[o]=(dx/l*.5+.5)*255;D[o+1]=(dy/l*.5+.5)*255;D[o+2]=Math.max(0,Math.min(1,.5+(H[y*w+x]-B[y*w+x])*.09))*255;D[o+3]=Math.max(0,Math.min(1,H[y*w+x]/14))*255}return D};
 const scroll=()=>{const w=1024,h=512,H=new Float32Array(w*h);
  const dot=(x,y,r,k=1)=>{r=Math.max(r,.6);const x0=Math.floor(x-r),x1=Math.ceil(x+r),y0=Math.max(0,Math.floor(y-r)),y1=Math.min(h-1,Math.ceil(y+r));for(let j=y0;j<=y1;j++)for(let i=x0;i<=x1;i++){const d=((i-x)**2+(j-y)**2)/(r*r);if(d<1){const o=j*w+((i%w)+w)%w,v=Math.sqrt(1-d)*r*k;if(v>H[o])H[o]=v}}};
  // the ground: punched with small round dots
  for(let j=0;j<h;j+=9)for(let i=0;i<w;i+=9){const x=i+(j/9%2)*4.5+rnd()*2,y=j+rnd()*2;for(let b=-3;b<=3;b++)for(let a=-3;a<=3;a++){const d=(a*a+b*b)/10;if(d<1&&y+b>=0&&y+b<h)H[(Math.floor(y+b)%h)*w+((Math.floor(x+a)+w)%w)]-=2.2*(1-d)}}
  const leaf=(x,y,a,L,W)=>{for(let t=0;t<=1;t+=.012){const q=W*Math.sin(Math.PI*Math.pow(t,.72))*(1-.35*t),b=a+.9*t*t;const px=x+Math.cos(b)*L*t,py=y+Math.sin(b)*L*t,n=[-Math.sin(b),Math.cos(b)];for(let s=-1;s<=1;s+=.25)dot(px+n[0]*q*s,py+n[1]*q*s,Math.max(1.2,q*.36*(1-.25*Math.abs(s))),.95)}for(let t=.04;t<.8;t+=.02){}};
  const mid=h/2,A=74,sy=x=>mid+A*Math.sin(x/512*TAU);
  for(let x=0;x<w;x+=1)dot(x,sy(x),9.5,1.15);
  for(let k=0;k<4;k++){const up=k%2?1:-1,cx=128+k*256+4,cy=mid-up*18;    // a curl fills every bow of the stem
   for(let t=0;t<1;t+=.0016){const r=100*Math.pow(1-t,.85)+7,a=(up>0?-1:1)*(t*TAU*1.62)+(up>0?Math.PI*.5:-Math.PI*.5)+Math.PI;dot(cx+Math.cos(a)*r,cy+Math.sin(a)*r*.93,9*(1-t*.45),1.1);if(Math.abs(t*13%1)<.03&&t>.05&&t<.72)leaf(cx+Math.cos(a)*r,cy+Math.sin(a)*r*.93,a+(up>0?-.75:.75),40*(1-t*.6),13*(1-t*.45))}
   dot(cx,cy,17,1.1);for(let i=0;i<6;i++)dot(cx+Math.cos(i*TAU/6)*20,cy+Math.sin(i*TAU/6)*20,8,1.2);
   const ex=k*256+256,ey=sy(ex);for(const s of[-1,1])leaf(ex,ey,s*1.35+(up>0?0:.0),64,17)}
  for(let i=0;i<w;i+=32){dot(i+16,30,13,1.15);dot(i+16,h-31,13,1.15)}                                     // two rows of beads between two fillets
  for(let x=0;x<w;x++)for(const[y,r]of[[9,6],[52,5],[h-10,6],[h-53,5]])for(let j=-r;j<=r;j++){const o=Math.round(y+j)*w+x;H[o]=Math.max(H[o],Math.sqrt(1-(j/r)**2)*r*1.5)}
  return pack(blur(H,w,h,1),w,h,.62,false)};
 const worn=()=>{const w=1024,h=1024,H=new Float32Array(w*h);   // hair scratches, a few deep ones, dents
  for(let i=0;i<2600;i++){let x=rnd()*w,y=rnd()*h,a=rnd()<.7?(rnd()-.5)*.7:rnd()*TAU;const n=30+rnd()*rnd()*420,k=.15+.9*rnd()*rnd()*rnd()*(i%19===0?3:1),c=(rnd()-.5)*.004;for(let t=0;t<n;t++){x+=Math.cos(a);y+=Math.sin(a);a+=c;const o=((Math.floor(y)%h+h)%h)*w+(Math.floor(x)%w+w)%w;H[o]-=k*Math.sin(Math.PI*t/n)}}
  for(let i=0;i<260;i++){const x=rnd()*w,y=rnd()*h,r=3+rnd()*rnd()*16,k=.25+rnd()*.7;for(let b=-r;b<=r;b++)for(let a=-r;a<=r;a++){const d=(a*a+b*b)/(r*r);if(d<1)H[((Math.floor(y+b)+h)%h)*w+(Math.floor(x+a)+w)%w]-=k*(1-d)*(1-d)*r*.22}}
  return pack(H,w,h,.55,true)};
 // ---------- one light for all
 const VERT=`#include <common>
#include <logdepthbuf_pars_vertex>
 varying vec3 vP,vN;varying vec2 vU,vM;varying float vK;uniform float uTime;
 #ifdef FINE
 attribute vec2 uv2m;attribute float aK;
 #endif
 #ifdef BILLOW
 attribute float billow;
 #endif
 #ifdef GEM
 attribute vec4 aE,aO;attribute vec3 aX;varying vec4 vE,vO;varying vec3 vX;
 #endif
 #ifdef VCOL
 varying vec3 vC;
 #endif
 void main(){vec3 p=position;vN=normal;
 #ifdef BILLOW
  #ifdef FLAG
  p.x+=billow*(sin(uTime*5.5-billow*9.)*.32+sin(uTime*3.1-billow*5.)*.12);p.y-=billow*billow*.35;
  #else
  p+=normal*billow*(sin(uTime*2.3+p.x*.9+p.y*.6)*.05+sin(uTime*3.7+p.z*1.3)*.025);
  #endif
 #endif
  vP=p;vU=uv;vM=uv;vK=0.;
 #ifdef FINE
  vM=uv2m;vK=aK;
 #endif
 #ifdef GEM
  vE=aE;vO=aO;vX=aX;
 #endif
 #ifdef VCOL
  vC=color;
 #endif
  gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
#include <logdepthbuf_vertex>
 }`;
 const LIGHT=`#include <common>
#include <logdepthbuf_pars_fragment>
 varying vec3 vP,vN;varying vec2 vU,vM;varying float vK;
 uniform highp sampler3D cNoi;uniform vec3 kEye,kUp,kSide,kDown,kKey,kDir,kLampC;uniform vec4 kA[10],kB[10],pA[3],pB[3];uniform float kP,kTime,kFog;
 float nz(vec3 q,float l){return textureLod(cNoi,q,l).g;}
 // the cloud all round as a mirror sees it: pale above and ahead to port, deep blue below, streaming aft
 vec3 sky(vec3 R,float ro){float y=R.y,w=.5+.5*dot(R,kDir);vec3 c=y>0.?mix(kSide,kUp,smoothstep(0.,.75,y)):mix(kSide,kDown,smoothstep(0.,-.22,y));c+=kKey*w*w*w*smoothstep(-.12,.3,y)*1.6;
  vec3 q=R/(abs(R.y)+abs(R.x)+.35);float n=nz(vec3(q.xy*.42,q.z*.20+kTime*.55),1.+ro*5.)+.5*nz(vec3(q.yx*1.3,q.z*.5+kTime*1.3),1.5+ro*5.)-.25;return c*mix(clamp(.15+3.6*(n-.27),.08,2.4),1.,min(1.,ro*1.25));}
 vec3 amb(vec3 N){float w=.5+.5*dot(N,kDir);return (N.y>0.?mix(kSide,kUp,N.y):mix(kSide,kDown+vec3(.035,.018,.012)*kP,-N.y))+kKey*w*w*.9;}
 // how much of a lamp a standing person lets through on the way from P to L
 float seg(vec3 P,vec3 L,vec4 a,vec4 b){vec3 u=L-P,v=b.xyz-a.xyz,w=P-a.xyz;float A=dot(u,u),B=dot(u,v),C=dot(v,v),D=dot(u,w),E=dot(v,w),d=max(A*C-B*B,1e-5),s=clamp((B*E-C*D)/d,0.,1.),t=clamp((B*s+E)/C,0.,1.);s=clamp((B*t-D)/A,0.,1.);float l=length(P+u*s-a.xyz-v*t);float pen=.06+.12*s*sqrt(A);return smoothstep(a.w-pen,a.w+pen,l);}
 float bodies(vec3 P,vec3 L){float s=1.;for(int i=0;i<3;i++)if(pA[i].w>0.)s*=mix(.10,1.,seg(P,L,pA[i],pB[i]));return s;}
 // the ten crystals as lamps: dull light on a surface looking along N (wrap: how far light creeps round)
 vec3 lamps(vec3 P,vec3 N,float wrap,float thru){vec3 S=vec3(0.);for(int g=0;g<2;g++){vec3 s=vec3(0.);float z=g==0?${LAMPS[0]}:${LAMPS[1]};
   for(int i=0;i<5;i++){vec4 a=kA[g*5+i],b=kB[g*5+i];vec3 c=mix(a.xyz,b.xyz,.42)-P;float d2=dot(c,c),nl=dot(N,c)/sqrt(d2);float big=a.w*a.w*7.;s+=(max((nl+wrap)/(1.+wrap),0.)+thru*max(-nl,0.))*big/(d2+big*.55);}
   #ifdef SHADOWS
   float r=length(P.xz-vec2(0.,z));s*=mix(1.,smoothstep(.95,2.0,r),smoothstep(1.7,.9,P.y));     // the furnace's own roof keeps its light off the planks at its foot
   s*=bodies(P,vec3(0.,3.6,z));
   #endif
   S+=s;}
  return S*kLampC*kP;}
 // the crystals seen in a mirror of roughness ro, from P along R
 vec3 fires(vec3 P,vec3 R,float ro){vec3 S=vec3(0.);for(int i=0;i<10;i++){vec3 a=kA[i].xyz,u=kB[i].xyz-a,w=P-a;float r=kA[i].w,B=dot(R,u),C=dot(u,u),D=dot(R,w),E=dot(u,w),d=max(C-B*B,1e-4),s=clamp((E-B*D)/d,0.,1.),t=dot(a+u*s-P,R);
   if(t<=.02)continue;vec3 q=P+R*t-a-u*s;float rr=r*(1.-.75*s*s),l=length(q),sp=ro*t*.85+.006,k=smoothstep(rr+sp,max(0.,rr-sp),l)*rr/(rr+sp*.75);
   S+=k*mix(vec3(3.0,.85,.13),vec3(4.4,2.6,.95),smoothstep(rr*.9,0.,l)*(1.-s*.4));}
  return S*kP;}
 // what the brass and the wet planks throw back: cloud, fires, and the deck itself when the ray goes down
 vec3 mirror(vec3 P,vec3 R,float ro){vec3 c=sky(R,ro);
  if(R.y<-.01&&P.y>.25){float t=(P.y+.03)/-R.y;vec3 Q=P+R*t;float in_=smoothstep(2.95,2.7+.2*ro,abs(Q.x))*smoothstep(9.2,8.,Q.z)*smoothstep(26.,9.,t);float pl=mix(.55+.45*smoothstep(.04,.10,abs(fract(Q.x*5.6)-.5)),.92,min(1.,ro*t*3.));
   c=mix(c,vec3(.150,.062,.030)*pl*(amb(vec3(0.,1.,0.))+lamps(Q,vec3(0.,1.,0.),.1,0.)*1.1),in_);}
  return c+fires(P,R,ro);}
 vec3 ramp(float h){vec3 c=mix(vec3(.055,.004,.001),vec3(.40,.036,.002),smoothstep(0.,.32,h));c=mix(c,vec3(.98,.17,.007),smoothstep(.26,.60,h));c=mix(c,vec3(1.15,.42,.030),smoothstep(.55,.84,h));return mix(c,vec3(1.35,.80,.17),smoothstep(.82,1.08,h));}
 vec3 turn(vec3 N,vec2 uv,vec3 m){vec3 q0=dFdx(vP),q1=dFdy(vP);vec2 a=dFdx(uv),b=dFdy(uv);vec3 p=cross(q1,N),q=cross(N,q0),X=p*a.x+q*b.x,Y=p*a.y+q*b.y;float d=max(dot(X,X),dot(Y,Y));return d<=0.?N:normalize((X*m.x+Y*m.y)*inversesqrt(d)+N*m.z);}
 `;
 const TAIL=`gl_FragColor=vec4(max(col,0.),1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <logdepthbuf_fragment>
 gl_FragColor.a=.6;`;
 const METAL=`uniform sampler2D tScroll,tScr;uniform vec3 mF0;uniform float mRo;
 void main(){vec3 W=vP-kEye,I=normalize(W);float dist=length(W);vec3 N=normalize(vN);if(dot(N,I)>0.)N=-N;vec3 G=N;float cav=.5,rel=0.,ro=mRo;vec3 F0=mF0;
 #ifdef FINE
  float on=step(0.,vU.y)*step(vU.y,1.)*step(vK,.5);
  {vec4 s=texture2D(tScroll,vU);vec3 m=vec3(s.xy*2.-1.,0.);m.z=sqrt(max(.05,1.-dot(m.xy,m.xy)));if(on>.5){N=turn(N,vU,normalize(vec3(m.xy*1.15,m.z)));cav=s.z;rel=s.w;}}
  {vec4 s=texture2D(tScr,vM*1.55),e=texture2D(tScr,vM.yx*4.3+.37);float f=smoothstep(9.,2.5,dist);vec2 m=(s.xy*2.-1.)*.55+(e.xy*2.-1.)*.35;N=turn(N,vM,normalize(vec3(m*f,1.)));cav+=(s.z-.5)*.5;}
  if(vK>1.5)F0=vec3(.10,.085,.08);else if(vK>.5)F0=vec3(.62,.34,.155);
 #endif
  // tarnish: brown in the hollows and in clouds over the smooth parts, bright on every edge that hands and rags reach
  float n=nz(vP*.83,0.)*.6+nz(vP.zxy*3.1,0.)*.4,old=clamp((.55-cav)*2.6+(n-.47)*2.6+.14,0.,1.);ro=clamp(ro+old*.26+(nz(vP*7.,0.)-.5)*.14,.09,.8);F0=mix(F0,F0*vec3(.46,.38,.31),old*.85);F0*=1.+.35*smoothstep(.55,.75,cav);
  // drops of the cloud's own water on it
  float nv=max(dot(N,-I),0.);vec3 R=reflect(I,N);if(dot(R,G)<0.)R=normalize(R-G*dot(R,G)*1.02);
  vec3 F=F0+(1.-F0)*pow(1.-nv,5.)*(1.-ro);float ao=clamp(.55+cav*.75,.35,1.);
 #ifdef FINE
  ao*=mix(1.,.55,smoothstep(.2,-.9,G.y)*step(1.5,vP.y));
 #endif
  vec3 col=mirror(vP,R,ro)*F*ao;vec3 L=lamps(vP,N,.15,0.);col+=F0*(amb(N)*.16+L*.17)*ao+vec3(.030,.020,.011)*old*(amb(N)+L)*ao;
  ${TAIL}}`;
 const WOOD=`uniform sampler2D map,nmap;
 uniform float ambK;const float skyK=.40;
 // the furnace in the wet planks: its eight windows, stretched by the wood
 vec3 furnace(vec3 P,vec3 R,float ro){vec3 S=vec3(0.);for(int g=0;g<2;g++){vec2 e=P.xz-vec2(0.,g==0?${LAMPS[0]}:${LAMPS[1]}),d=R.xz;float A=dot(d,d),B=dot(e,d),C=dot(e,e)-.7569,D=B*B-A*C;if(C<0.||A<1e-5)continue;float q=D/(A*(C+.7569)),t=(-B-sqrt(max(D,0.)))/A;if(t<=0.)continue;float bl=.012+ro*t*.55;vec3 H=P+R*t;float th=atan(H.x,H.z-(g==0?${LAMPS[0]}:${LAMPS[1]}))/6.2831853*8.,c=abs(fract(th)-.5)*.683;float edge=smoothstep(-bl*1.6,bl*1.6,sqrt(max(D/A,0.))*sign(D));
   float w=smoothstep(.205+bl,.205-bl,c)*smoothstep(1.14+bl,1.14-bl,H.y+max(0.,c-.05)*.5)*smoothstep(.33-bl,.33+bl,H.y)*min(1.,.205/(.205+bl*.6));w*=1.-.55*smoothstep(.02,.0,min(c,min(abs(H.y-.855),abs(H.y-.575))))*smoothstep(.05,.01,bl);
   float bdy=smoothstep(1.65+bl,1.5-bl,H.y);S+=edge*(w*ramp(.78)*1.25+bdy*vec3(.045,.018,.006)*(1.-w));}return S*kP;}uniform vec2 rep;uniform vec3 tint;uniform float wet,bumpK;
 void main(){vec3 W=vP-kEye,I=normalize(W);vec3 N=normalize(vN);if(dot(N,I)>0.)N=-N;vec3 G=N;vec2 u=vU*rep;vec3 A=texture2D(map,u).rgb,m=texture2D(nmap,u).xyz*2.-1.;float far=length(W);N=turn(N,u,normalize(vec3(m.xy*bumpK,m.z)));
  float Y=dot(A,vec3(.35,.5,.15));A=mix(vec3(Y),A,.62)*tint;A*=.72+.75*nz(vP*vec3(1.7,1.7,.22),0.);
  // rain-wet: dark where the water stands, and there it mirrors
  float pud=smoothstep(.42,.66,nz(vec3(vP.x*.33,vP.y*.3,vP.z*.16),0.)*.65+nz(vP.zxy*vec3(.7,1.,1.1),0.)*.35+(1.-Y)*.10)*smoothstep(.5,.95,G.y),w=wet*(.42+.58*pud);
  A*=mix(1.,.56,w);float ao=1.;
 #ifdef SHADOWS
  if(G.y>.7){for(int g=0;g<2;g++){float r=length(vP.xz-vec2(0.,g==0?${LAMPS[0]}:${LAMPS[1]}));if(vP.y<.2)ao*=mix(.35,1.,smoothstep(1.02,1.45,r));}for(int i=0;i<3;i++)if(pA[i].w>0.)ao*=mix(.45,1.,smoothstep(.10,.55,length(vP.xz-pA[i].xz)+max(0.,vP.y-pA[i].y-.3)));}
 #endif
  vec3 L=lamps(vP,N,.05,0.);
 #ifdef SHADOWS
  // the furnace windows lie as eight warm patches on the planks
  if(G.y>.7&&vP.y<.2)for(int g=0;g<2;g++){vec2 e=vP.xz-vec2(0.,g==0?${LAMPS[0]}:${LAMPS[1]});float r=length(e),a=atan(e.x,e.y)*8./6.2831853;float f=abs(fract(a)-.5);float k=smoothstep(.36,.16+.05*r,f)*(1.-.45*smoothstep(.03,.0,abs(f-.0))*smoothstep(2.6,1.2,r));L+=vec3(2.0,.62,.12)*kP*k*smoothstep(1.02,1.25,r)*exp(-(r-1.)*1.25)*bodies(vP,vec3(0.,.8,g==0?${LAMPS[0]}:${LAMPS[1]}));}
 #endif
  vec3 col=A*(amb(N)*ambK+L)*ao;
  vec3 Nw=normalize(mix(N,G,.55+.4*pud));float nv=max(dot(Nw,-I),0.),ro=mix(.34,.07,pud*wet);vec3 R=reflect(I,Nw);if(dot(R,G)<0.)R=normalize(R-G*dot(R,G)*1.02);float F=(.026+.95*pow(1.-nv,4.2))*mix(.25,1.,w);
  float sh=1.;
 #ifdef SHADOWS
  sh=.35+.65*bodies(vP+R*.05,vP+R*6.);
 #endif
  vec3 mir=sky(R,ro)*ao*skyK+fires(vP,R,ro)*sh;
 #ifdef SHADOWS
  if(G.y>.7&&vP.y<.25){vec3 f=furnace(vP,R,ro);mir=mix(mir,f,smoothstep(.0,.10,dot(f,vec3(1.)))*.8)+f*.7;}
 #endif
  col+=mir*F*mix(1.,1.5,pud);
  ${TAIL}}`;
 const CLOTH=`uniform sampler2D map;uniform vec3 tint;uniform float thru;
 #ifdef VCOL
 varying vec3 vC;
 #endif
 void main(){vec3 I=normalize(vP-kEye);vec3 N=normalize(vN);if(dot(N,I)>0.)N=-N;
 #ifdef VCOL
  vec3 A=vC*tint;
 #else
  vec4 t=texture2D(map,vU);if(t.a<.45)discard;vec3 A=t.rgb*tint;A*=.80+.45*nz(vP*vec3(2.2,.6,2.2),0.);
  float we=sin(vP.z*340.)*sin(vP.y*340.);A*=1.+.05*we*smoothstep(5.,2.,length(vP-kEye));
 #endif
  vec3 col=A*(amb(N)+amb(-N)*thru*vec3(1.1,.9,.75)+lamps(vP,N,.3,thru*.8));
  ${TAIL}}`;
 const PARTS=`uniform sampler2D map,omap,gmap;uniform float glowK;
 void main(){vec4 t=texture2D(map,vU);if(t.a<.45)discard;vec3 I=normalize(vP-kEye);vec3 N=normalize(vN);if(dot(N,I)>0.)N=-N;vec4 o=texture2D(omap,vU);vec3 g=texture2D(gmap,vU).rgb;vec3 R=reflect(I,N);
  vec3 col=t.rgb*(1.-.9*o.b)*(amb(N)+lamps(vP,N,.1,0.))+mirror(vP,R,o.g)*t.rgb*o.b+g*glowK*kP;
  ${TAIL}}`;
 // the crystal: the eye goes in through a facet, is bent, and sees veils, cracks and the burning heart through it
 const GEMF=`varying vec4 vE,vO;varying vec3 vX;
 void main(){vec3 I=normalize(vP-kEye);vec3 G=normalize(vN);if(dot(G,I)>0.)G=-G;vec3 a=vO.xyz,u=vX;float r=vO.w,H=length(u);
  float far=length(vP-kEye),e=min(min(vE.x,vE.y),min(vE.z,vE.w)),bev=r*.030,edge=1.-smoothstep(bev*.55,bev,e);
  vec3 ax=u/H;float hh=dot(vP-a,ax),side=1.-smoothstep(.25,.5,abs(dot(G,ax)));
  // growth lines run across the long faces, the point stays smooth; a few shallow chips
  float g1=nz(vec3(hh*2.1,G.x*3.,G.z*3.),0.),g2=nz(vec3(hh*2.1+.006,G.x*3.,G.z*3.),0.),g3=nz(vec3(hh*7.3,G.z*5.,.2),0.),g4=nz(vec3(hh*7.3+.02,G.z*5.,.2),0.);
  vec3 nq=vec3(nz(vP*1.9,1.),nz(vP.yzx*1.9,1.),nz(vP.zxy*1.9,1.))-.5;vec3 N=normalize(G+nq*.10+ax*side*((g1-g2)*2.2+(g3-g4)*1.3));
  vec3 q=vP,d=refract(I,N,1./1.52);float E=0.,Tr=1.,st=r*.27;
  for(int i=0;i<9;i++){q+=d*st;float h=clamp(dot(q-a,ax)/H,0.,1.),l=length(q-a-ax*h*H)/r;if(l>1.15&&i>1)break;
   float heart=exp(-l*l*6.5)*smoothstep(1.0,.42,h)*(.45+.75*smoothstep(-.08,.16,h)),v1=nz(q*.80,1.3),v2=nz(q.zxy*vec3(1.9,.8,1.9)+.4,1.);
   float veil=smoothstep(.49,.57,v1*.65+v2*.35),crack=smoothstep(.010,.0,abs(v1-.485))*smoothstep(.40,.50,v2);
   E+=Tr*(heart*2.3*(.45+1.1*v2)+.42*veil*(1.15-.6*h)+crack*.9*(.35+heart*2.)+.07);Tr*=exp(-.30*(.30+1.3*veil));}
  float nv=max(dot(N,-I),0.),F=.043+.957*pow(1.-nv,5.);vec3 R=reflect(I,N);
  // cut edges are ground off a little: they catch the cloud's light and the fire behind them
  float heat=(1.-exp(-E*.50))*mix(.50,1.04,smoothstep(0.,.5,nv))*(.86+.28*fract(dot(G,vec3(3.7,5.1,2.9))))+edge*.34*(.3+.7*nz(vP*9.,0.));
  vec3 col=ramp(heat)*kP*1.05*(1.-F)+sky(R,.06)*(F*2.2+.03)+fires(vP,R,.05)*F*.25;
  // chips and frost at the foot, where it was broken out of the rock
  {float h=dot(vP-a,ax)/H;float f=smoothstep(.17,.02,h+(nz(vP*4.,0.)-.5)*.22);col=mix(col,ramp(.25+.6*nz(vP*11.,0.))*kP,f*.6);}
  ${TAIL}}`;
 // a furnace window: fire behind old glass in a brass arch, riveted plates between
 const FURN=`uniform sampler2D tScroll,tScr;
 float arch(vec2 p,vec2 b){p.y-=b.y-b.x;if(p.y>0.)return length(p)-b.x;return max(abs(p.x)-b.x,-p.y-(2.*b.y-b.x));}
 void main(){vec3 I=normalize(vP-kEye);vec3 G=normalize(vN);if(dot(G,I)>0.)G=-G;float zc=abs(vP.z-(${LAMPS[0]}))<2.?${LAMPS[0]}:${LAMPS[1]};vec2 e=vP.xz-vec2(0.,zc);float th=atan(e.x,e.y)/6.2831853*8.,c=fract(th)-.5;float x=c*6.2831853/8.*.87,y=vP.y-.735;vec2 p=vec2(x,y);
  vec3 X=normalize(vec3(e.y,0.,-e.x)),Y=vec3(0.,1.,0.);
  float s=arch(p,vec2(.205,.40)),w=.045;vec2 g=vec2(arch(p+vec2(.003,0.),vec2(.205,.40))-arch(p-vec2(.003,0.),vec2(.205,.40)),arch(p+vec2(0.,.003),vec2(.205,.40))-arch(p-vec2(0.,.003),vec2(.205,.40)))/.006;
  float bar=min(abs(abs(x)-.0),min(abs(y-.12),abs(y+.16)))-.011;vec3 N=G;float ro=.26,cav=.5;vec3 F0=vec3(.93,.62,.27);vec3 col;
  if(s<0.&&bar>0.){ // glass, and fire on a grate a hand behind it
   float t=.16/max(.15,-dot(I,G));vec3 Q=vP+I*t;float th2=atan(Q.x,Q.z-zc),yy=Q.y-.33;float f=nz(vec3(th2*.9,yy*.55-kTime*.42,kTime*.05),0.)*.62+nz(vec3(th2*2.3,yy*1.5-kTime*.95,.3),0.)*.38;
   float fl=smoothstep(.31+yy*.33,.66+yy*.16,f+.03);vec3 fire=ramp(.20*(1.-yy*.6)+fl*.78+.40*smoothstep(.12,-.05,yy)*(.4+nz(Q*5.,0.)));float soot=smoothstep(.0,-.075,s)*(.65+.35*nz(vP*6.,0.));vec3 R=reflect(I,normalize(G+(vec3(nz(vP*3.,0.),nz(vP.yzx*3.,0.),nz(vP.zxy*3.,0.))-.5)*.05));float F=.04+.96*pow(1.-max(dot(G,-I),0.),5.);col=fire*soot*kP*1.05+mirror(vP,R,.05)*F;}
  else{
   if(s<0.){float b=bar/.011;N=normalize(G+(abs(abs(x))<.012?X*sign(x)*1.2:Y*sign(y+.02)*1.0)*(1.+b)*.8);ro=.3;}
   else if(s<w){float k=(s/w-.5)*2.;N=normalize(G*sqrt(max(.1,1.-k*k*.7))+(X*g.x+Y*g.y)*k*.8);cav=.62-.4*abs(k);}
   else{float cc=fract(th+.5)-.5;vec2 u=vec2(vP.y*2.9,cc*.683/.165+.5);ro=.30;F0*=.9;if(abs(u.y-.5)<.5&&abs(vP.y-.72)<.44){vec4 q=texture2D(tScroll,u);vec2 m=q.xy*2.-1.;N=normalize(G+(Y*m.x+X*m.y)*1.1);cav=q.z;}else cav=.40;
    vec2 rv=vec2(abs(abs(c)-.5)*6.2831853/8.*.87,abs(abs(y)-.46));float d=length(rv)/.026;if(d<1.){N=normalize(G*sqrt(1.-d*d*.9)+(X*-sign(c)*sign(abs(c)-.5)*rv.x+Y*sign(y)*(abs(y)-.46))/.026);cav=.6;}else if(d<1.5)cav=.15;}
   float old=clamp((.55-cav)*2.4+(nz(vP*1.3,0.)-.45)*2.2+.2,0.,1.);F0=mix(F0,F0*vec3(.42,.34,.28),old);vec3 R=reflect(I,N);col=mirror(vP,R,ro+old*.2)*F0*clamp(.5+cav,.3,1.)+F0*(amb(N)*.15+lamps(vP,N,.1,0.)*.06);
   col+=F0*vec3(1.6,.45,.07)*kP*.35*smoothstep(.14,.0,s)*step(0.,s);}   // the frame glows from the fire beside it
  ${TAIL}}`;
 const make=(name,frag,uni,def={},o={})=>{const m=new T.ShaderMaterial({name:'deck '+name,vertexShader:VERT,fragmentShader:LIGHT+frag,uniforms:{...U,...Object.fromEntries(Object.entries(uni).map(([k,v])=>[k,v&&v.isShared?v.u:{value:v}]))},defines:def,side:o.side??T.DoubleSide,vertexColors:!!def.VCOL});m.__rail=true;m.envMap=null;return m};
 // ---------- shapes
 class Pile{constructor(){this.P=[];this.N=[];this.U=[];this.M=[];this.K=[];this.I=[]}
  grid(nu,nv,f,k=0,uv=(a,b)=>[a,-1],mm=(a,b)=>[a,b],wrap=true,mat=null){const o=this.P.length/3,p=[],W=nu+1;for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++)p.push(f(i/nu,j/nv,i,j));const at=(i,j)=>p[Math.max(0,Math.min(nv,j))*W+(wrap?((i%nu)+nu)%nu:Math.max(0,Math.min(nu,i)))];
   for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const a=at(i+1,j),b=at(i-1,j),c=at(i,j+1),d=at(i,j-1),x=[a[0]-b[0],a[1]-b[1],a[2]-b[2]],y=[c[0]-d[0],c[1]-d[1],c[2]-d[2]];let n=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]];const l=Math.hypot(...n)||1;let q=at(i,j);if(!wrap)q=p[j*W+i];n=n.map(v=>-v/l);if(mat){const v=V(...q).applyMatrix4(mat),w=V(...n).transformDirection(mat);q=v.toArray();n=w.toArray()}
    this.P.push(...q);this.N.push(...n);this.U.push(...uv(i/nu,j/nv,i,j));this.M.push(...mm(i/nu,j/nv,i,j));this.K.push(k)}
   for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=o+j*W+i;this.I.push(a,a+W,a+1,a+1,a+W,a+W+1)}return this}
  // a turned piece. prof: [r,y,fillet?] from bottom to top; band [s0,s1] in metres along the profile gets the leaf scroll, n times round; lobes(θ,s) multiplies the radius
  turn(prof,seg,at,o={}){const q=[];prof.forEach((p,i)=>{if(i===0||i===prof.length-1){q.push([p[0],p[1]]);return}const A=prof[i-1],B=prof[i+1],la=Math.hypot(p[0]-A[0],p[1]-A[1]),lb=Math.hypot(p[0]-B[0],p[1]-B[1]),r=Math.min(p[2]??o.fillet??.008,la*.48,lb*.48),a=[p[0]+(A[0]-p[0])/la*r,p[1]+(A[1]-p[1])/la*r],b=[p[0]+(B[0]-p[0])/lb*r,p[1]+(B[1]-p[1])/lb*r];for(let t=0;t<=4;t++){const u=t/4;q.push([a[0]*(1-u)**2+2*p[0]*u*(1-u)+b[0]*u*u,a[1]*(1-u)**2+2*p[1]*u*(1-u)+b[1]*u*u])}});
   const Q=[q[0]];for(let i=1;i<q.length;i++){const l=Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]),n=Math.max(1,Math.ceil(l/(o.step??.05)));for(let j=1;j<=n;j++)Q.push([q[i-1][0]+(q[i][0]-q[i-1][0])*j/n,q[i-1][1]+(q[i][1]-q[i-1][1])*j/n])}
   const S=[0];for(let i=1;i<Q.length;i++)S.push(S[i-1]+Math.hypot(Q[i][0]-Q[i-1][0],Q[i][1]-Q[i-1][1]));const R=Math.max(...Q.map(v=>v[0]));const m=o.mat||new T.Matrix4().makeTranslation(...at);
   return this.grid(seg,Q.length-1,(u,v,i,j)=>{const a=u*TAU,r=Math.max(1e-4,Q[j][0]*(o.lobes?o.lobes(a,S[j],Q[j]):1));return [Math.sin(a)*r,Q[j][1]+(o.dy?o.dy(a,S[j],Q[j]):0),Math.cos(a)*r]},o.k||0,(u,v,i,j)=>o.band?[u*o.n,(S[j]-o.band[0])/(o.band[1]-o.band[0])]:[u,-1],(u,v,i,j)=>[u*TAU*R,S[j]],true,m)}
  tube(pts,rad,seg,n,k=0){const c=new T.CatmullRomCurve3(pts.map(p=>V(...p)),false,'centripetal'),F=c.computeFrenetFrames(n,false),L=c.getLength(),C=Array.from({length:n+1},(_,i)=>c.getPointAt(i/n));return this.grid(seg,n,(u,v,i,j)=>{const a=u*TAU,r=typeof rad==='function'?rad(v,a):rad,x=Math.cos(a)*r,y=Math.sin(a)*r,p=C[j],A=F.normals[j],B=F.binormals[j];return [p.x+A.x*x+B.x*y,p.y+A.y*x+B.y*y,p.z+A.z*x+B.z*y]},k,(u)=>[u,-1],(u,v)=>[u*.4,v*L])}
  ball(c,r,k=0,sy=1){return this.grid(12,7,(u,v)=>{const a=u*TAU,b=(v-.5)*Math.PI;return [c[0]+Math.sin(a)*Math.cos(b)*r,c[1]+Math.sin(b)*r*sy,c[2]+Math.cos(a)*Math.cos(b)*r]},k,()=>[0,-1],(u,v)=>[u*r*6,v*r*3])}
  geo(){const g=new T.BufferGeometry(),f=(n,a,s)=>g.setAttribute(n,new T.Float32BufferAttribute(a,s));f('position',this.P,3);f('normal',this.N,3);f('uv',this.U,2);f('uv2m',this.M,2);f('aK',this.K,1);g.setIndex(this.I);g.computeBoundingSphere();return g}}
 // a crystal cut by planes, so that every facet is truly flat: list of [normal, distance]
 const cut=(planes,big)=>{const F=[];planes.forEach(([n,d],i)=>{const N=V(...n).normalize(),t=Math.abs(N.y)<.9?V(0,1,0):V(1,0,0),X=t.clone().cross(N).normalize(),Y=N.clone().cross(X);let P=[[1,1],[-1,1],[-1,-1],[1,-1]].map(([a,b])=>N.clone().multiplyScalar(d).addScaledVector(X,a*big).addScaledVector(Y,b*big));
   planes.forEach(([m,e],j)=>{if(j===i||!P.length)return;const M=V(...m).normalize(),Q=[];for(let k=0;k<P.length;k++){const A=P[k],B=P[(k+1)%P.length],a=M.dot(A)-e,b=M.dot(B)-e;if(a<=1e-7)Q.push(A);if(a*b<0)Q.push(A.clone().lerp(B,a/(a-b)))}P=Q});
   const C=[];for(const p of P)if(!C.length||p.distanceTo(C[C.length-1])>1e-4&&(p!==P[P.length-1]||p.distanceTo(C[0])>1e-4))C.push(p);if(C.length>2)F.push({n:N,p:C})});return F};
 const crystal=(G,base,ax,H,r,sd)=>{seed=sd;const pl=[],n=6,tw=rnd()*TAU;const up=V(...ax).normalize(),q=new T.Quaternion().setFromUnitVectors(V(0,1,0),up);
  for(let i=0;i<n;i++){const a=tw+i/n*TAU+(rnd()-.5)*.16,tilt=.035+rnd()*.02,k=r*(.80+.16*rnd());pl.push([[Math.sin(a),-tilt,Math.cos(a)],k]);             // sides, a little wider towards the shoulder
   const s=.60+.12*rnd()+(i%2?.05:0),top=H*(.985+.05*rnd());pl.push([[Math.sin(a),s*r*1.55/(H*.42),Math.cos(a)],0]);const N=V(...pl[pl.length-1][0]).normalize();pl[pl.length-1][1]=N.dot(V((rnd()-.5)*r*.16,top,(rnd()-.5)*r*.16));   // the six faces of the point
   if(rnd()<.55){const b=a+TAU/12,M=V(Math.sin(b),.55,Math.cos(b)).normalize();pl.push([M.toArray(),M.dot(V(Math.sin(b)*r*.90,H*(.50+.1*rnd()),Math.cos(b)*r*.90))])}                                     // small shoulder cuts
   const c=a+.2,D=V(Math.sin(c),-1.15,Math.cos(c)).normalize();pl.push([D.toArray(),D.dot(V(Math.sin(c)*r*.80,.05*H,Math.cos(c)*r*.80))])}
  pl.push([[0,-1,0],.10*H]);
  for(const f of cut(pl,H*3)){const m=f.p.length,ln=f.p.map((p,i)=>{const s=f.p[(i+1)%m].clone().sub(p).normalize();return x=>x.clone().sub(p).cross(s).length()});const D=f.p.map(p=>ln.map(l=>l(p)));const w=f.n.clone().applyQuaternion(q);
   // the four edges that matter for a corner of this fan triangle: its own outer edge and the neighbours of the fan point
   for(let i=1;i<m-1;i++){const E=[...new Set([i,0,m-1,(i+1)%m])].slice(0,4);while(E.length<4)E.push(E[0]);for(const j of[0,i,i+1]){const p=f.p[j].clone().applyQuaternion(q).add(V(...base));G.P.push(p.x,p.y,p.z);G.N.push(w.x,w.y,w.z);G.E.push(...E.map(e=>D[j][e]));G.O.push(...base,r);G.X.push(up.x*H,up.y*H,up.z*H);G.U.push(0,0)}}}
 };
 const D={U,mats:null,group:null,LAMPS,
 build(o={}){const S=SHIPF.s,M=S.art.M,F=FILM;U.cNoi=F.U.cNoi;if(!U.tScroll.value){U.tScroll.value=toTex(scroll(),1024,512);U.tScroll.value.wrapT=T.ClampToEdgeWrapping;U.tScr.value=toTex(worn(),1024,1024)}
  for(const k in o)if(U[k])U[k].value.set?U[k].value.set(...o[k]):U[k].value=o[k];
  for(const q of[D.group,OLD?.group])if(q){S.body.remove(q);q.traverse(e=>e.geometry?.dispose())}
  // 1. the old lamps and the painted hatch go: triangles whose middle lies there
  if(!D.keep)D.keep=[];const inLamp=(x,y,z)=>LAMPS.some(c=>Math.hypot(x,z-c)<1.47)&&y>-.2&&y<5.6,H_=S.hull,rail=(x,y,z)=>!!o.rail&&z>-8.86&&z<8.6&&y-H_.deckY(z)>.012&&y-H_.deckY(z)<1.36&&(Math.abs(Math.abs(x)-(H_.deckHalf(Math.min(z,8.48))-.06))<.13||z>8.3&&Math.abs(x)<H_.deckHalf(8.4)),away=(x,y,z)=>(o.cut||[]).some(c=>Math.hypot(x-c[0],z-c[1])<c[2]&&y>(c[3]??-.09)&&y<(c[4]??1.2)),inHatch=(x,y,z)=>Math.abs(x)<1.05&&z>-1.75&&z<1.0-.05-.45&&y>-.2&&y<.45;
  S.root.traverse(e=>{if(!e.isMesh||!e.name||e.userData.cutDone===JSON.stringify(o.cut||0))return;if(!['brass','bronze','gem','parts','crystal','dark','wood','band','rope'].includes(e.name))return;const g=e.geometry,P=g.attributes.position,n=P.count/3,ok=[];const all=['brass','bronze','gem','parts'].includes(e.name);for(let i=0;i<n;i++){let x=0,y=0,z=0;for(let j=0;j<3;j++){x+=P.getX(i*3+j)/3;y+=P.getY(i*3+j)/3;z+=P.getZ(i*3+j)/3}if(!((all&&(inLamp(x,y,z)||rail(x,y,z)&&e.name!=='parts'))||inHatch(x,y,z)||away(x,y,z)))ok.push(i)}
   if(ok.length<n){const h=new T.BufferGeometry();for(const [k,a]of Object.entries(g.attributes)){const s=a.itemSize,b=new Float32Array(ok.length*3*s);ok.forEach((i,j)=>b.set(a.array.subarray(i*3*s,(i+1)*3*s),j*3*s));h.setAttribute(k,new T.BufferAttribute(b,s))}h.computeBoundingSphere();e.geometry=h;D.keep.push([e.name,n-ok.length])}e.userData.cutDone=JSON.stringify(o.cut||0)});
  // the soft round glows drawn over the old lamps go too (they change size with the picture's size)
  {const g=S.glow.geometry,P=g.attributes.position,s=g.attributes.size;for(let i=0;i<P.count;i++)if(LAMPS.some(c=>Math.hypot(P.getX(i),P.getZ(i)-c)<1.5)&&P.getY(i)>0)s.setX(i,0);s.needsUpdate=true}
  // 2. everything else of the ship wears the new light
  const wood=(m,t,wet,b,sh=true)=>make('wood',WOOD,{map:m.map,nmap:m.normalMap,rep:m.map.repeat,tint:V(...t),wet,bumpK:b,ambK:wet>.9?.55:.85},sh?{SHADOWS:1}:{});
  if(!D.mats)D.mats={deck:wood(M.deck,[.98,.82,.68],1,.9),wood:wood(M.wood,[.80,.62,.50],.45,.8),cask:wood(M.hull,[.80,.58,.46],.5,1.),hull:wood(M.hull,[.9,.85,.85],.4,.8),brass:make('brass',METAL,{mF0:V(.93,.63,.28),mRo:.24},{SHADOWS:1}),bronze:make('bronze',METAL,{mF0:V(.62,.34,.155),mRo:.32},{SHADOWS:1}),
   rope:make('rope',`void main(){vec3 N=normalize(vN);vec3 I=normalize(vP-kEye);if(dot(N,I)>0.)N=-N;vec3 col=vec3(.105,.060,.032)*(.7+.6*nz(vP*5.,0.))*(amb(N)+lamps(vP,N,.3,.0));${TAIL}}`,{}),dark:make('dark',`void main(){vec3 col=vec3(.004);${TAIL}}`,{}),
   canvas:make('sail',CLOTH,{map:M.canvas.map,tint:V(.72,.62,.55),thru:.55},{BILLOW:1}),flag:make('flag',CLOTH,{map:M.canvas.map,tint:V(1.2,1.2,1.2),thru:.6},{BILLOW:1,FLAG:1,VCOL:1}),
   parts:make('parts',PARTS,{map:M.parts.map,omap:M.parts.metalnessMap,gmap:M.parts.emissiveMap,glowK:1.4}),band:make('band',PARTS,{map:M.band.map,omap:M.band.metalnessMap,gmap:M.parts.emissiveMap,glowK:0}),
   fine:make('fine brass',METAL,{mF0:V(.95,.64,.28),mRo:.17},{FINE:1}),gem:make('crystal',GEMF,{},{GEM:1}),furn:make('furnace',FURN,{})};
  D.mats.canvas.uniforms.uTime=D.mats.flag.uniforms.uTime=M.canvas.userData.time;
  S.root.traverse(e=>{if(e.isMesh&&!Array.isArray(e.material)&&D.mats[e.name]&&e.name!=='gem'&&!e.isSkinnedMesh){let p=e,noi=false;while(p){if(p.name==='noi')noi=true;p=p.parent}if(!noi)e.material=D.mats[e.name]}});
  // 3. the new lamps
  const g=D.group=new T.Group();g.name='deck fine';const B=new Pile(),G={P:[],N:[],E:[],O:[],X:[],U:[]},FP=new Pile();let id=0;
  for(const zc of LAMPS){const r=.87,near=zc===LAMPS[o.near??1],sg=near?144:72,at=[0,Y0,zc],y=v=>v;
   B.turn([[.001,.0],[1.05,0],[1.055,.05],[1.02,.075],[1.045,.105],[1.0,.135],[.93,.15],[.915,.185],[.90,.20]],sg,at,{fillet:.012});
   FP.grid(sg,6,(u,v)=>[Math.sin(u*TAU)*r,Y0+.2+v*1.066,zc+Math.cos(u*TAU)*r],0);
   for(const [yy,w]of[[.215,.030],[1.245,.036]])B.grid(sg,14,(u,v)=>{const a=u*TAU,b=v*TAU,q=r+.012+Math.cos(b)*w;return [Math.sin(a)*q,Y0+yy+Math.sin(b)*w,zc+Math.cos(a)*q]},0);
   for(let i=0;i<48;i++){const a=(i+.5)/48*TAU;B.ball([Math.sin(a)*(r+.046),Y0+1.245,zc+Math.cos(a)*(r+.046)],.015)}
   // the roof: a leaf frieze round its lip, then twenty four flutes running up to the neck
   const fl=(a,s)=>{const k=EASE(.22,.32,s)*(1-EASE(.62,.70,s));return 1-.028*k*Math.pow(Math.abs(Math.cos(a*12)),6)},rf=[[.84,1.255],[.95,1.262],[.965,1.285],[.955,1.375,.006],[.915,1.392],[.885,1.402],[.80,1.445,.05],[.60,1.505,.05],[.535,1.535],[.53,1.575],[.50,1.585]];
   B.turn(rf,near?288:144,at,{fillet:.010,step:.02,band:[.137,.226],n:20,lobes:fl,dy:(a,s)=>{const k=EASE(.24,.34,s)*(1-EASE(.60,.68,s));return .012*k*(1-Math.pow(Math.abs(Math.cos(a*12)),6))}});
   // the drum: a leaf panel between two mouldings, ten slim pillars before it
   B.turn([[.50,1.56],[.515,1.60],[.475,1.625],[.458,1.65],[.452,1.95],[.470,1.972],[.505,1.99],[.515,2.02],[.505,2.05],[.46,2.062],[.20,2.075],[.17,2.10]],sg,at,{fillet:.008,step:.03,band:[.115,.40],n:5,k:0});
   for(let i=0;i<10;i++){const a=i/10*TAU,m=new T.Matrix4().makeTranslation(Math.sin(a)*.493,Y0,zc+Math.cos(a)*.493);B.turn([[.001,1.595],[.030,1.597],[.032,1.625],[.019,1.64],[.0175,1.70],[.022,1.80],[.0175,1.92],[.019,1.955],[.031,1.97],[.031,1.99],[.001,1.992]],14,null,{mat:m,fillet:.005,step:.03})}
   for(let i=0;i<40;i++){const a=(i+.5)/40*TAU;B.ball([Math.sin(a)*.517,Y0+2.02,zc+Math.cos(a)*.517],.0145)}
   // stem with two knops
   B.turn([[.17,2.085],[.155,2.13],[.115,2.17],[.10,2.22],[.135,2.25],[.16,2.285],[.135,2.32],[.10,2.35],[.095,2.42],[.12,2.46],[.125,2.52]],48,at,{fillet:.02,step:.03});
   const cups=[{x:0,z:0,y:2.766,h:2.35,w:.94,c:.94/.42*.86}];for(let i=0;i<4;i++){const a=Math.PI/4+i/4*TAU,h=1.25*(.92+.16*((i*7)%3)/2);cups.push({x:Math.sin(a)*1.05,z:Math.cos(a)*1.05,y:2.566,h,w:h*.46,c:h*.46/.42,a})}
   cups.forEach((c,i)=>{const s=c.c,p=[c.x,Y0+c.y,zc+c.z],m=new T.Matrix4().makeTranslation(...p),seg=near?96:56;
    // the cup: foot, knop, a bowl of sixteen petals under a frieze, a rolled lip
    const N=i?14:18,pet=(a,t,q)=>{const k=EASE(-.10*s,-.055*s,q[1])*(1-EASE(.035*s,.055*s,q[1]));return 1+.050*k*(Math.sqrt(Math.abs(Math.sin(a*N/2)))-.62)};
    const pf=[[.001,-.185],[.040,-.182],[.052,-.165],[.040,-.150],[.046,-.138],[.075,-.128],[.088,-.112],[.075,-.098],[.090,-.088],[.135,-.055,.03],[.176,.000,.03],[.196,.040],[.202,.052],[.206,.058],[.214,.128,.004],[.226,.138],[.236,.150],[.232,.166],[.214,.170],[.200,.150],[.186,.08],[.150,.045],[.001,.03]].map(([a,b,f])=>[a*s,b*s,f?f*s:undefined]);
    let L=0,s0=0,s1=0;for(let j=1;j<pf.length;j++){const d=Math.hypot(pf[j][0]-pf[j-1][0],pf[j][1]-pf[j-1][1]);if(j===14){s0=L+.004*s;s1=L+d-.002*s}L+=d}
    B.turn(pf,near?(i?168:216):84,null,{mat:m,fillet:.006*s,step:.02*s,lobes:pet,band:[s0-.0,s1],n:i?11:16});
    const nb=near?(i?40:52):28;for(let j=0;j<nb;j++){const a=(j+.5)/nb*TAU;B.ball([p[0]+Math.sin(a)*.2045*s,p[1]+.056*s,p[2]+Math.cos(a)*.2045*s],.0085*s)}
    // claws hold the crystal
    for(let j=0;j<6;j++){const a=(j+.5)/6*TAU+i*.4,f=(R,Y)=>[p[0]+Math.sin(a)*R*s,p[1]+Y*s,p[2]+Math.cos(a)*R*s];B.tube([f(.212,.155),f(.236,.205),f(.232,.262),f(.206,.312),f(.186,.330)],v=>s*(.0155-.010*v*v),9,14);B.ball(f(.186,.330),.0085*s)}
    if(i){const q=[Math.sin(c.a),Math.cos(c.a)],P=(R,Y)=>[q[0]*R,Y0+Y,zc+q[1]*R];
     // the arm: rises out of the roof, swells, is bound with rings, and carries a curl on its outer side
     const A=[P(.50,1.60),P(.66,1.585),P(.90,1.72),P(1.035,1.98),P(1.05,2.20),P(1.05,2.385)];B.tube(A,v=>.058+.016*Math.sin(Math.PI*Math.min(1,v*1.15))-.012*v,near?28:14,near?70:30);
     const cv=new T.CatmullRomCurve3(A.map(e=>V(...e)),false,'centripetal');for(const [v,w]of[[.10,.080],[.135,.074],[.60,.079],[.635,.084],[.67,.079],[.955,.070]]){const e=cv.getPointAt(v),t=cv.getTangentAt(v),mm=new T.Matrix4().compose(e,new T.Quaternion().setFromUnitVectors(V(0,1,0),t),V(1,1,1));B.turn([[.04,-.014],[w,-.012],[w+.006,0],[w,.012],[.04,.014]],28,null,{mat:mm,fillet:.006})}
     const cs=[];for(let t=0;t<=1.001;t+=.05){const R=.150*(1-t)+.022,an=-Math.PI*.55+t*TAU*1.35;cs.push(P(.985+.185+Math.cos(an)*R*1.0-.02,1.80+Math.sin(an)*R))}B.tube([P(.93,1.735),P(1.03,1.66),...cs],v=>.026*(1-v*.55),14,near?90:40);B.ball(cs[cs.length-1],.034)}
    // the crystal and small ones sprouting beside it
    const base=[p[0],p[1]+.02+.02*c.h,p[2]],k=id++;U.kA.value[k].set(base[0],base[1],base[2],c.w*.5);U.kB.value[k].set(base[0],base[1]+c.h*.97,base[2],0);
    crystal(G,base,[(rndA(k)-.5)*.05,1,(rndA(k+9)-.5)*.05],c.h,c.w*.5,1031+k*77);
    const ns=o.sprouts?(i?3:5):0;for(let j=0;j<ns;j++){const a=j/ns*TAU+k*1.7,q=c.w*.5,t=.34+.12*rndA(k*5+j),h=c.h*(.20+.13*rndA(k*3+j+40));crystal(G,[base[0]+Math.sin(a)*q*.66,base[1]+.165*s,base[2]+Math.cos(a)*q*.66],[Math.sin(a)*t,1,Math.cos(a)*t],h,q*(.17+.09*rndA(j+k)),5000+k*131+j*17)}
   })}
  // 4. the hatch: a brass bound coaming and a real grating over a dim glow from below
  if(o.hatch!==false){const z=-.33,l=2.3,w=1.7,h=.24,bx=(cx,cy,cz,a,b,c,k)=>{const f=.012;for(const [n,u,v]of[[0,1,2],[1,2,0],[2,0,1]])for(const s of[1,-1]){const d=[a/2,b/2,c/2];B.grid(3,3,(p,q)=>{const e=[0,0,0];const pe=[-1,-1+f/d[u]*2,1-f/d[u]*2,1][Math.round(p*3)],qe=[-1,-1+f/d[v]*2,1-f/d[v]*2,1][Math.round(q*3)];e[n]=s*d[n]-(Math.abs(pe)===1||Math.abs(qe)===1?s*f*.55:0);e[u]=pe*d[u]*(s);e[v]=qe*d[v];return [cx+e[0],cy+e[1],cz+e[2]]},k,()=>[0,-1],(p,q)=>[cx+p*a+q*.3,cz+q*c+p*.2],false)}};
   const W=new Pile(),b0=B;
   for(const s of[1,-1]){bx(s*w/2,Y0+h/2,z,.11,h,l+.11,0);bx(0,Y0+h/2,z+s*l/2,w-.11,h,.11,0)}
   for(let i=1;i<9;i++)bx(-w/2+i*w/9,Y0+h-.045,z,.055,.05,l-.1,2);for(let i=1;i<12;i++)bx(0,Y0+h-.03,z-l/2+i*l/12,w-.1,.05,.05,2);
   for(const x of[1,-1])for(let i=0;i<8;i++)B.ball([x*(w/2+.055),Y0+h*.55,z-l/2+(i+.5)*l/8],.014);
   const pg=new T.PlaneGeometry(w,l);pg.rotateX(-Math.PI/2);pg.translate(0,Y0+.03,z);const pm=new T.Mesh(pg,make('hold',`void main(){vec2 q=vP.xz-vec2(0.,-.33);float f=nz(vec3(q*.9,kTime*.12),0.);vec3 col=vec3(.75,.21,.035)*kP*(.10+.9*f*f)*smoothstep(1.4,.2,length(q));${TAIL}}`,{}));g.add(pm)}
  if(o.rail){const H=S.hull,h=1,z0=-8.92,z1=8.48,ins=.06,pt=[],n=Math.ceil((z1-z0)/.2);for(const sd of[1,-1])for(let i=0;i<=n;i++){const z=sd>0?z0+(z1-z0)*i/n:z1-(z1-z0)*i/n;pt.push([sd*(H.deckHalf(z)-ins),H.deckY(z),z])}
   const pipe=(y,r,seg)=>B.grid(seg,pt.length-1,(u,v,i,j)=>{const a=u*TAU,p=pt[j],A=pt[Math.max(0,j-1)],C=pt[Math.min(pt.length-1,j+1)],tx=C[0]-A[0],tz=C[2]-A[2],l=Math.hypot(tx,tz)||1,nx=tz/l,nz=-tx/l;return [p[0]+nx*Math.cos(a)*r,p[1]+y+Math.sin(a)*r,p[2]+nz*Math.cos(a)*r]},0,()=>[0,-1],(u,v,i,j)=>[u*r*TAU,j*.2]);
   pipe(h,.042,20);pipe(.05,.055,16);pipe(h*.2,.022,12);
   const step=.33/1.14,sq=(a,q,p)=>p[1]>1.02?1:Math.pow(Math.pow(Math.abs(Math.sin(a)),9)+Math.pow(Math.abs(Math.cos(a)),9),-1/9);let carry=0,c=0;
   for(let i=0;i<pt.length-1;i++){const a=pt[i],b=pt[i+1],len=Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2]);let d=carry;while(d<len){const t=d/len,p=a.map((v,j)=>v+(b[j]-v)*t),yaw=Math.atan2(b[0]-a[0],b[2]-a[2]),m=new T.Matrix4().makeRotationY(yaw).setPosition(p[0],p[1],p[2]),nearR=p[2]>-3&&p[2]<6.5&&Math.abs(p[0])>2.2;
     if(c%10===0){B.turn([[.001,0],[.066,0],[.066,.09],[.052,.115],[.046,.13],[.046,.86],[.052,.875],[.062,.90],[.062,.955],[.050,.975],[.044,1.01],[.030,1.045],[.034,1.06],[.052,1.075],[.071,1.115,.03],[.060,1.165,.03],[.030,1.205,.02],[.014,1.245],[.001,1.29]],nearR?48:24,null,{mat:m,fillet:.006,step:.12,lobes:sq})}
     else B.turn([[.001,.05],[.044,.052],[.044,.085],[.032,.105],[.036,.125],[.021,.155,.02],[.021,.22,.06],[.034,.40,.12],[.039,.52,.10],[.030,.65,.10],[.019,.76,.03],[.027,.785],[.019,.81],[.023,.86,.02],[.036,.885],[.042,.90],[.042,.955]],nearR?24:12,null,{mat:m,fillet:.008,step:nearR?.035:.12,k:1});
     c++;d+=step}carry=d-len}}
  const WP=new Pile();for(const [bx_,bz_,k=1.1,by=0]of o.barrels||[]){const m=new T.Matrix4().makeTranslation(bx_,Y0+by,bz_),n=15,st=(a,q,p)=>{const f=Math.abs(((a/TAU*n)%1)-.5)*2;return 1-.030*Math.pow(f,14)};
    WP.turn([[.232,.05],[.236,0,.004],[.250,.003,.006],[.287,.16,.08],[.302,.33,.10],[.287,.50,.08],[.250,.657,.006],[.236,.66,.004],[.230,.615,.004]].map(([r,y,f])=>[r*k,y*k,f&&f*k]),150,null,{mat:m,fillet:.004,step:.03,lobes:st,band:[0,1],n:1.9});
    WP.grid(60,8,(u,v)=>{const a=u*TAU,r=(1-v)*.233*k;return [bx_+Math.sin(a)*r,Y0+by+.617*k,bz_+Math.cos(a)*r]},0,(u,v)=>[(1-v)*.233*k*Math.sin(u*TAU)*.8,(1-v)*.233*k*Math.cos(u*TAU)*1.4]);
    for(const [y,r,w]of[[.045,.262,.030],[.165,.291,.024],[.495,.291,.024],[.615,.262,.030]]){B.turn([[r-.02,y-w],[r+.0035,y-w],[r+.0065,y],[r+.0035,y+w],[r-.02,y+w]].map(q=>q.map(v=>v*k)),72,null,{mat:m,fillet:.003,k:2});B.ball([bx_+Math.sin(bz_*3+y*9)*(r+.006)*k,Y0+by+y*k,bz_+Math.cos(bz_*3+y*9)*(r+.006)*k],.011*k,2)}}
  const add=(geo,mat,n)=>{const e=new T.Mesh(geo,mat);e.name='deck '+n;e.castShadow=true;e.frustumCulled=false;g.add(e);return e};
  add(B.geo(),D.mats.fine,'brass');add(FP.geo(),D.mats.furn,'furnace');if(WP.I.length)add(WP.geo(),D.mats.cask,'casks');
  {const q=new T.BufferGeometry(),f=(n,a,s)=>q.setAttribute(n,new T.Float32BufferAttribute(a,s));f('position',G.P,3);f('normal',G.N,3);f('uv',G.U,2);f('aE',G.E,4);f('aO',G.O,4);f('aX',G.X,3);add(q,D.mats.gem,'gem')}
  S.body.add(g);if(o.drops){const n=o.drops,p=[],c=[],ix=[];for(let i=0;i<n;i++){const a=[rndA(i*3+1),rndA(i*3+2),rndA(i*3+3)],r=.5+rndA(i+900);for(const [x,y]of[[-1,0],[1,0],[-1,1],[1,1]]){p.push(...a);c.push(x,y,r)}const k=i*4;ix.push(k,k+1,k+2,k+2,k+1,k+3)}const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(p,3));q.setAttribute('aC',new T.Float32BufferAttribute(c,3));q.setIndex(ix);
   const m=make('drops',`void main(){vec3 I=normalize(vP-kEye);vec3 col=lamps(vP,I,1.,0.)*(.05+.10*vK);${TAIL}}`,{},{});
   m.vertexShader=`#include <common>
#include <logdepthbuf_pars_vertex>
   attribute vec3 aC;varying vec3 vP,vN;varying vec2 vU,vM;varying float vK;uniform vec3 kEye;uniform float kTime;void main(){float v=17.+9.*aC.z;vec3 p=vec3((position.x-.5)*8.,.15+position.y*5.2,0.);p.z=11.5-mod(position.z*14.+kTime*v,14.);p.y+=.10*sin(kTime*2.+position.x*40.);vec3 d=normalize(vec3(.03*sin(position.z*50.),-.05,-1.));vec3 w=normalize(cross(d,p-kEye));
   float far=length(p-kEye);p+=d*(aC.y-.5)*v*.0165+w*aC.x*(.0012+.0013*aC.z)*smoothstep(.7,1.6,far);vP=p;vN=vec3(0.,1.,0.);vU=vec2(0.);vM=vU;vK=aC.z;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
#include <logdepthbuf_vertex>
   }`;m.transparent=true;m.depthWrite=false;m.blending=T.CustomBlending;m.blendSrc=m.blendDst=T.OneFactor;m.blendSrcAlpha=T.ZeroFactor;m.blendDstAlpha=T.OneFactor;const e=new T.Mesh(q,m);e.frustumCulled=false;e.renderOrder=4;e.name='deck drops';g.add(e)}
  return {cut:D.keep,fine:B.I.length/3,gem:G.P.length/9}},
 // before every picture: where the eye is, who stands where (people: [[x,z,radius,height],…] in the ship's metres), k = how bright the lamps burn
 at(s,k=1,people=[]){const S=SHIPF.s,m=S.body;m.updateWorldMatrix(true,false);const i=(D.inv??=new T.Matrix4()).copy(m.matrixWorld).invert();U.kEye.value.copy(AETHER.camera.position).applyMatrix4(i);U.kP.value=k;U.kTime.value=s;for(let j=0;j<3;j++){const p=people[j];if(p){U.pA.value[j].set(p[0],p[4]??0,p[1],p[2]);U.pB.value[j].set(p[0]+(p[5]||0),(p[4]??0)+p[3],p[1],0)}else U.pA.value[j].set(0,-9,0,0)}}};
 return D})();
