/* THE LIGHT. Things that shine: a neon ring in the air, a tower of melted ice lit from inside, rings and waves of light
   lying on the ground, and the glow that wheels leave in the water.  All hang on K and are called in a shot's each(),
   for every picture again: what is not asked for in a picture is not in it.  Nothing here needs K.props or K.lamps
   (its lamps are put with the shot's own by itself).  Metres, radians, seconds; colours are plain numbers r,g,b.

   K.TEAL, K.CORAL     the film's two colours of light (#19e3d4 and #ff6a4d)
   k (everywhere)      how strong, 1 is right for the light the shot is in (found from how bright the sky of the shot
                       is; a look can say it itself: look.glow, about 3 at dusk, .8 in the blue hour, .3 at night)

   K.halo({p,r,w,dir,col,k,lamp,aura,reach,spin,heart,grow,id})       a neon ring in the air
       p middle [x,y,z] · r radius 6 · w thickness of the tube .05 (half of it) · dir the way it faces [0,1,0] (lying flat) · lamp 1 how much it lights
       ground and trucks (0: no lamp) · aura 1 the glow in the air round it, reach how far that goes (.28 r) · spin 1 how fast the brighter
       places wander round · heart 1 how white-hot the middle is · grow 0..1 how much of its round is drawn
       id only for more than one that move and change places in the list
   K.mark({x,z,r | a,b,rot, w,glow,col,k,fill,grow,heart,y})             a ring (r) or ellipse (a,b half axes, rot) of light lying on water, salt, sand or steel
       w half the line's thickness .06 · glow how far it shines on the ground beside it (7 w) · fill 0..1 light inside · grow 0..1 how much of its round is drawn,
       y its height if K.gy and K.water should not say.  All marks of a picture are drawn in one go, up to 256
   K.ripple(x,z,T0,{speed,col,k,life,w,tail,wave,y})                      a ring born at film time T0 that runs outward (speed 9 m/s) and dies (life 3 s): a thin bright
       front w .18, light left in the water behind it for tail (7) metres, wave 1 how much it tips the mirror as it goes by.  Call it in every picture; before T0 and after its life it is nothing
   K.trail({path,s0,s1,col,k,w,life,track,air,head})                      the light wheels leave in the water, along a stunt's path(s) from s0 to s1 (now), fading with
       age (life 2.5 s) · w .16 · track 1.7 between the lines · air [{a,b}] no light while it flies (found by itself for a truck of the shot)
   K.crystal({p:[x,y,z],h,yaw,k,seed,lamp,pool,top,mid,low})              a tower of melted ice, h (18) metres tall, standing in the water (y left out: found), lit from inside.
       k is the strength of its light: let it breathe with the music · seed which stone (5; every whole number is another one) · lamp, pool: how much it lights the world and the water at its foot
   K.pool({x,z,r,glow,col,k})                                             light spreading in the water round something of radius r (3)
   K.ripples .0032     how much the game's own wet ground breaks up the mirror of a ring; K.calm 1: 0 leaves that ground its grain
   Lying light follows the ground (K.gy, K.water) and the finger of water of parts/salt.js.  Mirrors: on the game's own wet ground and on paint the ring is
   worked out exactly; on the flooded salt it stands in that part's mirror picture, ring and stone alike.
*/
(()=>{
const K=window.K,G=R.G,L=SL3.GLSL,W=window.__light||(window.__light={});
const {nrm,cross,cl,ss,mix}=K,HN=8,SN=3,SCULPT=7;
K.hex=h=>[1,3,5].map(i=>Math.pow(parseInt(h.slice(i,i+2),16)/255,2.2));
K.TEAL=K.hex('#19e3d4');K.CORAL=K.hex('#ff6a4d');
/* how bright "1" is: at night a small light is plenty, at dusk it has the sky to beat */
const glow=()=>{const l=K.L||{};if(l.glow)return l.glow;const m=c=>.2126*c[0]+.7152*c[1]+.0722*c[2],q=(m(SKY.skyHor)+m(SKY.ambUp))*.5;return cl(2.8*Math.pow(q/.23,.68),.12,6);};
const LT=W.LT=W.LT||{};
const clear=W.clear=()=>{LT.halos=[];LT.stones=[];LT.lamps=[];LT.marks=[];LT.trails=[];LT.old=false;},fresh=()=>{if(LT.old)clear();};clear();   /* old: what is in the lists has been painted */

/* ---------- the ring, as sums ---------- */
/* five numbers-of-four for each ring: middle+radius, facing+tube, colour+heart, aura reach phase grow, first direction */
const GL_RING=`
#define HN ${HN}
uniform vec4 uLtHalo[${HN*5}];uniform int uLtNHalo;uniform float uLtT;uniform vec4 uLtStone[${SN*4}];uniform int uLtNStone;
/* the place on the ring that a ray passes closest to, walking there from t; gives how far it passes */
float ringNear(vec3 o,vec3 d,vec3 c,vec3 n,float r,inout float t,out vec3 e){vec3 q;for(int i=0;i<5;i++){q=o+d*t-c;q-=n*dot(q,n);e=q*(r/max(length(q),1e-5));t=max(dot(c+e-o,d),0.);}return length(o+d*t-c-e);}
/* its life: slow brighter places wandering round it, and how much of the round is there */
float ringLife(vec3 e,int i){vec3 n=uLtHalo[i*5+1].xyz,X=uLtHalo[i*5+4].xyz;vec4 D=uLtHalo[i*5+3];float a=atan(dot(e,cross(n,X)),dot(e,X)),p=D.z;
  float v=.86+.13*sin(a*2.-p)+.08*sin(a*5.+p*1.7+1.)+.05*sin(a*11.-p*2.9+4.)+.30*pow(.5+.5*cos(a-p*.6),14.);
  if(D.w<.999){float h=D.w*3.14159;v*=smoothstep(0.,.05,h-abs(a)+.05*(D.w-.5))+.6*smoothstep(.09,0.,abs(h-abs(a)))*smoothstep(0.,.02,D.w);}return max(v,0.);}
`;
/* the ring itself: a sleeve round it, always some dots thick, on which every dot works out how close it passes to the tube */
const HVS=`layout(location=0) in vec2 aA;out vec3 vP;flat out int vI;uniform float uLtMir;
${L.FRAME}${GL_RING}
void main(){int i=gl_InstanceID;vI=i;vec4 A=uLtHalo[i*5],B=uLtHalo[i*5+1];vec3 n=B.xyz,X=uLtHalo[i*5+4].xyz,Y=cross(n,X),e=X*cos(aA.x)+Y*sin(aA.x),c=A.xyz+e*A.w;
  float px=2./(uProj[1][1]*uRes.y)*length(c-uCam)*max(uLtMir,1.),q=max(B.w*1.4,B.w*.2+3.2*px);if(uLtMir>0.)q+=min(uLtHalo[i*5+3].y*2.5,A.w*.7);vP=c+(e*cos(aA.y)+n*sin(aA.y))*q*1.09;gl_Position=uVP*vec4(vP,1.);}`;
const HFS=`${L.FRAME}${GL_RING}in vec3 vP;flat in int vI;uniform float uLtMir;uniform vec4 uLtHaloP[${HN*3}];
layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec4 oVel;
void main(){int i=vI;vec4 A=uLtHalo[i*5],B=uLtHalo[i*5+1],C=uLtHalo[i*5+2],D=uLtHalo[i*5+3];vec3 d=normalize(vP-uCam),e;float t=length(vP-uCam);
  float m=ringNear(uCam,d,A.xyz,B.xyz,A.w,t,e),px=2./(uProj[1][1]*uRes.y)*t*max(uLtMir,1.),w=B.w,q=max(w,.8*px);if(uLtMir<=0.&&m>q*1.7+px)discard;
  /* close: a glass tube, its light as deep as the tube is there; far: a soft line at least 1.3 dots wide, as much dimmer as it is wider */
  float x=m/q,near=smoothstep(1.2,3.,w/px),tube=sqrt(max(1.-x*x,0.))*smoothstep(1.+.6*px/q,1.-.6*px/q,x),line=exp(-x*x*1.5),b=mix(line,tube,near)*(w/q);
  float hot=mix(line*line,pow(max(1.-x*x,0.),4.)*.62,near)*(w/q),v=ringLife(e,i);
  vec3 col=C.rgb,heart=mix(col,vec3(dot(col,vec3(.33))),.62)*2.4*C.w;
  float far=exp(-uFogDen*.45*max(t-160.,0.));vec3 c=(col*b+heart*hot)*v*far;if(uLtMir>0.)c+=C.rgb*D.x*2.4*exp(-m/D.y*1.3)*max(0.,1.-m/(D.y*2.5))/(m+w*3.+.01*A.w)*far;
  float a=x<1.2?saturate(b*1.1)*near*min(v,1.):0.;
  vec4 f=uVP*vec4(A.xyz+e,1.);gl_FragDepth=clamp(f.z/f.w*.5+.5-1e-7,0.,.9999999);
  /* where this place of the ring was one picture ago, so that a moving one blurs rightly */
  vec4 a0=uLtHaloP[i*3],b0=uLtHaloP[i*3+1],x0=uLtHaloP[i*3+2];vec3 X=uLtHalo[i*5+4].xyz,Y=cross(B.xyz,X),u=e/A.w;vec3 e0=x0.xyz*dot(u,X)+cross(b0.xyz,x0.xyz)*dot(u,Y);
  vec4 cu=uVPnj*vec4(A.xyz+e,1.),pr=uPrevVP*vec4(a0.xyz+e0*a0.w,1.);vec2 vel=(cu.xy/cu.w-pr.xy/pr.w)*.5;float o=x<1.3?1.:0.;
  oCol=vec4(c,a);oNrm=vec4(0.,0.,0.,a);oVel=vec4(vel*o,0.,o);}`;
/* the glow in the air: the air between the eye and whatever is behind, lit by the ring. Twelve looks along the line of sight,
   closest together where it passes the ring, both on the near side and the far one */
const AIR=`
vec3 haloAir(vec3 o,vec3 d,float tM,float jit){vec3 s=vec3(0.);
  for(int i=0;i<HN;i++){if(i>=uLtNHalo)break;vec4 A=uLtHalo[i*5],B=uLtHalo[i*5+1],C=uLtHalo[i*5+2],D=uLtHalo[i*5+3];if(D.x<=0.)continue;
    vec3 oc=A.xyz-o;float r=A.w,lam=D.y,tc=dot(oc,d),b=sqrt(max(dot(oc,oc)-tc*tc,0.)),wide=1.-smoothstep(r+lam*3.,r+lam*6.,b);if(wide<=0.||tc<-r-lam*6.)continue;
    float h=sqrt(max(r*r-b*b,0.)),t1=max(tc-h,0.),t2=max(tc+h,0.);vec3 e;float ta=t1,tb=t2,m=min(ringNear(o,d,A.xyz,B.xyz,r,ta,e),ringNear(o,d,A.xyz,B.xyz,r,tb,e));
    float eps=B.w*1.5+.004*r,g=m+eps+.01*r,T=min(tM,tc+r+lam*8.);if(T<=0.)continue;
    float a0=atan(-t1/g),a1=atan((T-t1)/g),c0=atan(-t2/g),c1=atan((T-t2)/g),sum=0.;
    for(int k=0;k<12;k++){bool one=k<6;float u=(float(one?k:k-6)+jit)/6.,t=one?t1+g*tan(mix(a0,a1,u)):t2+g*tan(mix(c0,c1,u));
      float p=g/((a1-a0)*(g*g+(t-t1)*(t-t1)))+g/((c1-c0)*(g*g+(t-t2)*(t-t2)));vec3 q=o+d*t-A.xyz;float z=dot(q,B.xyz);q-=B.xyz*z;float l=length(q),dl=sqrt(z*z+(l-r)*(l-r));
      sum+=exp(-dl/lam)/(dl*dl+eps*eps)*(D.w<.999?ringLife(q/max(l,1e-4),i):1.)/max(p*6.,1e-9);}
    s+=C.rgb*D.x*sum*wide*exp(-uFogDen*.45*max(tc-160.,0.));}
  return s;}
/* and round the stones: a soft breath of light, as far as the air reaches before something stands in it */
vec3 stoneAir(vec3 o,vec3 d,float tM){vec3 s=vec3(0.);for(int i=0;i<uLtNStone;i++){vec4 A=uLtStone[i*4],T=uLtStone[i*4+1],M=uLtStone[i*4+2];float h=A.w;vec3 e=A.xyz+vec3(0.,h*.5,0.)-o;
    /* where the line of sight passes closest to the stone's axis */
    float dy=d.y,ey=e.y,b=max(1.-dy*dy,1e-4),de=dot(d,e),v=clamp((dy*de-ey)/b,-h*.40,h*.36);float t=max(de+dy*v,0.);float x=length(o+d*t-(o+e+vec3(0.,v,0.)));
    float g=max(x-h*.07,0.),k=.5+atan((tM-t)/(g+h*.06))*.3183;s+=mix(M.rgb,T.rgb,.55+.4*v/h)*T.w*.075*k*exp(-g/(h*.22))/(1.+g*g/(h*h*.012))*exp(-uFogDen*.45*max(t-160.,0.));}
  return s;}
`;
/* the ring in a mirror: what a ray leaving the water (or the paint of a truck) sees of it. foot: how wide the ray has become at distance 1 */
const MIRROR=`
vec3 haloMirror(vec3 o,vec3 d,float far,float px,float foot,float stop){vec3 s=vec3(0.);
  for(int i=0;i<HN;i++){if(i>=uLtNHalo)break;vec4 A=uLtHalo[i*5],B=uLtHalo[i*5+1],C=uLtHalo[i*5+2],D=uLtHalo[i*5+3];
    vec3 oc=A.xyz-o,e1,e2;float r=A.w,tc=dot(oc,d);if(tc<-r)continue;float b2=max(dot(oc,oc)-tc*tc,0.),h=sqrt(max(r*r-b2,0.)),t1=max(tc-h,0.),t2=max(tc+h,0.);
    float m1=ringNear(o,d,A.xyz,B.xyz,r,t1,e1),m2=ringNear(o,d,A.xyz,B.xyz,r,t2,e2);
    for(int k=0;k<2;k++){float m=k==0?m1:m2,t=k==0?t1:t2;if(t>stop)continue;if(k==1&&distance(e1,e2)<.02*r)break;vec3 e=k==0?e1:e2;
      float q=max(B.w,.8*px*(far+t)+foot*t),x=m/q,v=ringLife(e,i);
      s+=(C.rgb*exp(-x*x*1.3)+mix(C.rgb,vec3(dot(C.rgb,vec3(.33))),.62)*2.4*C.w*exp(-x*x*3.))*(B.w/q)*v*exp(-uFogDen*.45*max(far+t-160.,0.));}
    float m=min(m1,m2);s+=C.rgb*D.x*3.*exp(-m/D.y)/(m+B.w*3.+.01*r);}
  return s;}
/* a stone as a mirror sees it where the picture itself does not show it (its head is often above the frame): a soft pillar in the stone's colours */
vec4 stoneMirror(vec3 o,vec3 d,float stop,float foot){vec4 s=vec4(0.);
  for(int i=0;i<uLtNStone;i++){vec4 A=uLtStone[i*4],T=uLtStone[i*4+1],M=uLtStone[i*4+2],B=uLtStone[i*4+3];float h=A.w;vec2 e=A.xz-o.xz,g=d.xz;float gg=dot(g,g);if(gg<1e-5)continue;float t=dot(e,g)/gg;if(t<=0.||t>stop)continue;
    float y=(o.y+d.y*t-A.y)/h,x=abs(e.x*g.y-e.y*g.x)/sqrt(gg)/h,rad=.085+.045*exp(-pow((y-.40)/.22,2.))-.052*smoothstep(.62,.98,y),q=.006+foot*t/h;
    float a=smoothstep(rad+q,rad-q,x)*smoothstep(1.01+q,.95-q,y)*smoothstep(-.01,.01,y);if(a<=0.)continue;
    vec3 c=mix(mix(B.rgb,M.rgb,smoothstep(.01,.145,y)),T.rgb,smoothstep(.40,.84,y));s=mix(s,vec4(c*T.w*(.22+.75*exp(-x*x/.0035))*(.75+.5*vn(vec2(x*60.,y*9.))),1.),a);}
  return s;}
`;
/* two of the renderer's own passes get a last word from us: the haze (the glow in the air) and the mirrors. Their own main comes after ours, so that a
   part that comes later (parts/pan.js) can still put its things in front of the one 'void main(){' */
const wrap=(name,fn)=>{const P=R.P[name],o=P.__own||(P.base&&P.base.__own)||P;let s=fn(o.srcF);const Q=G.program(name,o.srcV,s,o.defs);G.finish(Q);Q.own=true;Q.__own=o;R.P[name]=Q;};
wrap('fog',s=>{const i=s.lastIndexOf('void main(){');return s.slice(0,i)+GL_RING+AIR+`void hazeMain();
void main(){hazeMain();if(uLtNHalo+uLtNStone==0)return;float z=texture(uDepth,vT).r;vec3 P=wpos(vT,min(z,.99999)),d=P-uCam;float l=length(d);if(z>=1.)l=1e6;
  o.rgb+=haloAir(uCam,normalize(d),l,ign(gl_FragCoord.xy,uFrame))+stoneAir(uCam,normalize(d),l);}
void hazeMain(){`+s.slice(i+12);});
wrap('ssr',s=>{s=s.replace('float hitT=0.0;','').replace('col=mix(env,hc,conf);','col=mix(env,hc,conf);gConf=conf;');const i=s.lastIndexOf('void main(){');return s.slice(0,i)+'float hitT=0.,gConf=0.;uniform float uLtRip;uniform float uLtCalm;'+GL_RING+MIRROR+`void mirrorMain();
void main(){mirrorMain();if(uLtNHalo+uLtNStone==0)return;vec4 nr=texture(uNrm,vT);if(nr.w<=0.)return;float z=texture(uDepth,vT).r;if(z>=1.)return;
  vec3 P=wpos(vT,z),N=octDec(nr.xy),V=normalize(uCam-P);float l=length(uCam-P),a=nr.z*nr.z,px=2./(uProj[1][1]*uRes.y)*2.;
  /* the skin of the water is never quite still: it breaks a thin line into pieces and draws it out towards the eye */
  float flat_=smoothstep(.97,.995,N.y),wv=uLtRip*flat_*(1.-smoothstep(60.,600.,l));vec2 g=vec2(0.);
  if(wv>0.){vec2 p=P.xz;g=(vnd(p*.9+uLtT*vec2(.21,.13)).yz*.9+vnd(p*2.7-uLtT*vec2(.17,.29)).yz*1.1*(1.-smoothstep(20.,90.,l)))*wv;}
  /* a film of water covers the grain of the salt: between the ridges the mirror lies level */
  vec3 n=normalize(mix(N,vec3(0.,1.,0.),.88*uLtCalm*uWet*smoothstep(.990,.9985,N.y))+vec3(g.x,0.,g.y)),r=reflect(-V,n);if(r.y<.004&&flat_>.5)r=normalize(vec3(r.x,.004,r.z));if(dot(r,N)<=0.)r=reflect(-V,N);
  /* on flooded ground the ring is in the whole mirror, not only in the puddles the game chose */
  float wet=uWet*flat_,gain=mix(1.,clamp((.02+.98*pow(1.-clamp(V.y,0.,1.),5.))/max(nr.w,.01),1.,9.),wet);a=mix(a,min(a,.004),wet);
  if(uLtNStone>0&&gConf<1.){vec4 st=stoneMirror(P,r,hitT>0.&&gConf>.05?hitT:1e6,a*.5+uLtRip*.3);o.rgb=mix(o.rgb,st.rgb,st.a*(1.-gConf));}
  float stop=gConf>.05&&hitT>0.?hitT+.3:1e6;
  o.rgb+=min(haloMirror(P,r,l,px,a*.8+uLtRip*.35*flat_,stop)*gain,vec3(60.));}
void mirrorMain(){`+s.slice(i+12);});
Object.assign(R.U,{uLtHalo:new Float32Array(HN*20),uLtNHalo:0,uLtStone:new Float32Array(SN*16),uLtNStone:0,uLtT:0,uLtRip:.0032,uLtCalm:1,uLtHaloP:new Float32Array(HN*12)});
const PH=G.program('halo',HVS,HFS);G.finish(PH);
/* the sleeve: 384 places round, 8 sides */
const sleeve=(()=>{const M=384,S=8,v=[],x=[];for(let i=0;i<=M;i++)for(let j=0;j<=S;j++)v.push(i/M*Math.PI*2,j/S*Math.PI*2);for(let i=0;i<M;i++)for(let j=0;j<S;j++){const a=i*(S+1)+j,b=a+S+1;x.push(a,b,a+1,b,b+1,a+1);}
  const o={vao:gl.createVertexArray(),n:x.length};gl.bindVertexArray(o.vao);const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
  const e=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(x),gl.STATIC_DRAW);gl.bindVertexArray(null);return o;})();
K.halo=(o={})=>{fresh();const n=nrm(o.dir||[0,1,0]),r=o.r??6,w=o.w??.05,k=(o.k??1)*glow(),c=(o.col||K.TEAL),X=nrm(o.x?o.x:cross(Math.abs(n[0])<.9?[1,0,0]:[0,0,1],n)),q={p:o.p,n,r,w,X,c:c.map(v=>v*k*3.2),heart:o.heart??1,aura:(o.aura??1)*.017*Math.sqrt(w*Math.max(r,1)),reach:o.reach??cl(r*.28,.5,60),spin:o.spin??1,grow:o.grow??1,id:o.id??('h'+LT.halos.length)};
  if(k<=0||q.grow<=0)return;LT.halos.push(q);const lm=(o.lamp??1)*q.grow;
  if(lm>0)LT.lamps.push({p:o.p,r:cl(r*7,30,240),col:c.map(v=>(v*.92+.08)*k*lm*2.1*Math.pow(r,.75)),type:3,dir:n,cosO:r});};

/* ---------- light lying on the ground ---------- */
/* the height light lies at: the water if there is any, else the ground */
const lay=(x,z)=>{let y=Math.max(K.gy(x,z),K.water(x,z));const q=K.flood??(K.L||{}).flood,F=K.FLOOD;if(q&&F&&F.y!==undefined&&Math.abs(y-F.y)<.05)y=Math.max(y,F.y+(typeof q==='object'&&q.depth||F.depth)*(typeof q==='number'?q:1));return y;};   /* parts/salt.js lays a finger of water over the plain */
const MN=64,GL_LIE=`
/* the skin of the water: a slope that wanders, for breaking things up. fw is the size of a dot there: what is smaller is left out */
float skin(vec2 p,float fw,float T){float a=vn(p*.55+T*vec2(.16,.11)),b=vn(p*1.9-T*vec2(.21,.27)+a*1.5),c=vn(p*6.1+T*vec2(.5,-.35)+b*2.);return mix(.5,a,1.-smoothstep(.6,2.5,fw))*.45+mix(.5,b,1.-smoothstep(.18,.7,fw))*.33+mix(.5,c,1.-smoothstep(.05,.2,fw))*.22;}
/* tiny living lights in the water: one to a cell, each with its own size and its own time; seen from far they are only their mean */
float sparks(vec2 p,float fw,float T,out float when){vec2 id=floor(p),f=fract(p);vec2 h=h22(id+3.7);when=h12(id+91.3);vec2 c=.14+.72*h;float r=.035+.085*pow(h12(id+17.),2.);float d=length(f-c),k=1.-smoothstep(.12,.45,fw),q=max(r,fw*.8);
  return mix(.07,exp(-d*d/(q*q)*2.2)*(r*r)/(q*q)*(.35+.65*h.y*h.y)*(.55+.45*sin(T*(1.5+3.*h.x)+h.y*40.))*3.4,k);}
`;
const LVS=`layout(location=0) in vec4 aP;layout(location=1) in vec4 aQ;out vec3 vP;out vec4 vQ;flat out vec4 vA;flat out vec4 vB;flat out vec4 vC;flat out vec4 vD;
${L.FRAME}uniform vec4 uMk[${MN*4}];
void main(){int i=int(aP.w+.5);vA=uMk[i*4];vB=uMk[i*4+1];vC=uMk[i*4+2];vD=uMk[i*4+3];vP=aP.xyz;vQ=aQ;vec3 e=uCam-vP;float l=length(e);
  /* pulled towards the lens, more so far away, so that neither bumps nor grass nor the rounding of the depth cut into it */
  vec3 w=vP+e*min((.05+.006*l)/max(l,.01),.5);gl_Position=uVP*vec4(w,1.);gl_Position.z=min(gl_Position.z,gl_Position.w*.999999);}`;
const LOUT=`layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec4 oVel;`;
const LFS=`${L.FRAME+L.NOISE+L.PACK+GL_LIE}uniform float uLtT;in vec3 vP;in vec4 vQ;flat in vec4 vA;flat in vec4 vB;flat in vec4 vC;flat in vec4 vD;${LOUT}
void main(){oNrm=vec4(0.);oVel=vec4(0.);vec2 q=vP.xz-vA.xy;q=vec2(q.x*vB.x+q.y*vB.y,-q.x*vB.y+q.y*vB.x);vec3 V=uCam-vP;float l=length(V);V/=l;
  vec2 wp=vP.xz+uROl;float rho=length(q),fr=max(fwidth(vP.x)+fwidth(vP.z),1e-4)*.6,thru=1.-.5*pow(1.-clamp(V.y,0.,1.),5.);
  vec3 col=vC.rgb,pale=mix(col,vec3(dot(col,vec3(.33))),.6),c=vec3(0.);float w=vB.z,near=1.-smoothstep(30.,140.,l);
  float s0=skin(wp,fr,uLtT);vec2 sl=vec2(0.);float sa=0.;
  if(vC.w<.5){ /* a ring or an ellipse */
    vec2 m=q/vA.zw;float f=length(m),gr=max(length(m/vA.zw)/max(f,1e-4),1e-6);float d=(f-1.)/gr;d+=(s0-.5)*w*1.6*near;
    float fw=fwidth(d),W=max(w,.75*fw),e=pow(w/W,.55),x=d/W,line=exp(-x*x*1.1)*e,hot=exp(-x*x*4.)*e,g=vB.w,far=vD.w,edge=1.-smoothstep(far*.45,far,abs(d));
    float on=1.;if(vD.y<.999){float a=atan(m.y,m.x),h=vD.y*3.14159;on=smoothstep(0.,.06,h-abs(a)+.06*(vD.y-.5));}
    float gl=g*g/(g*g+d*d*2.)*edge*edge,in_=vD.x*(1.-smoothstep(-W-fw,W+fw,d))*(.30+.70*f*f*f)*(.8+.4*s0);
    /* what lies in the water glows in clouds, not evenly */
    float cl=.55+.9*s0*s0*1.8;
    c=((col*line*(.75+.5*s0)+pale*hot*2.2*vD.z)+col*(gl*.26*cl+in_*.24)*thru)*on;
  }else if(vC.w<1.5){ /* a wave running out: x is how far behind its front we are */
    float R=vA.z,age=vA.w,tail=vB.w;vec2 un=q/max(rho,.01);float far_=1.-smoothstep(.05,.6,fr/max(w,.01)*.25);
    float x=R-rho+(vn(un*2.6+vA.xy)-.5)*.045*R+(vn(un*7.+vA.yx)-.5)*.012*R+(s0-.5)*min(.10+w*1.1,.35)*far_;float fw=fwidth(x),W=max(w,.7*fw),e=pow(w/W,.55);
    /* the front: a crest that is steep in front and soft behind, strong in some places and nearly nothing in others; two smaller ones follow it */
    float along=vn(un*1.7+vA.xy*.37+age*.2)*.6+vn(un*5.3+vA.yx*.7-age*.3)*.4;along=.18+1.5*along*along*1.5;
    float u=x/W,front=(x<0.?exp(-u*u*6.):1./(1.+u*u*.9))*exp(-max(u,0.)*.35)*e,lam=w*4.5+.35,k2=x-lam+(s0-.5)*w,k3=x-lam*2.2-(s0-.5)*w*2.;
    float second=exp(-k2*k2/(W*W*1.1))*.30*e+exp(-k3*k3/(W*W*2.))*.15*e;
    /* it is a real wave: it tips the mirror as it goes by */
    {float g1=-2.*u*exp(-u*u),v2=k2/(W*1.3),v3=k3/(W*1.6);sl=un*(g1*.34-v2*exp(-v2*v2)*.24-v3*exp(-v3*v3)*.14)*vD.x;sa=clamp((exp(-u*u*.5)+exp(-v2*v2*.5)*.8+exp(-v3*v3*.5)*.6)*1.4,0.,1.)*vD.x*(1.-smoothstep(.6,2.,fw/w));}
    /* behind it the stirred water glows from below: broad clouds and swirls, thinning out; and sparks, each lit when the front has passed it, each dying in its own time */
    float b=step(0.,x)*exp(-max(x,0.)/tail)*smoothstep(0.,1.,x/(w*2.));
    vec2 low=wp-V.xz/max(V.y,.2)*.25;float s1=skin(low*.8+7.,fr*.8,uLtT*.7),s2=vn(low*.42+vA.xy+.6*s1),when,sp=sparks(low*3.1,fr*3.1,uLtT,when),when2,sp2=sparks(wp*8.3+13.,fr*8.3,uLtT,when2);
    float cloud=smoothstep(.38,.90,s1*.6+s2*.5),lit=exp(-pow((x-when*tail*.9)/(tail*.3),2.)),lit2=exp(-pow((x-when2*tail*.5)/(tail*.2),2.));
    c=(col*front+pale*pow(front,3.)*1.1)*along*(.55+.9*s0)+col*second*(.2+1.6*s0*s0)*along
      +(col*b*(.015+.80*cloud*cloud)*(.45+.55*along)*(.6+.8*s0)+pale*(sp*lit*1.5+sp2*lit2*1.6)*step(0.,x)*near)*thru;
  }else{ /* a pool: light coming out of a stone into the water round it */
    float r0=vA.z,g=vB.w,x=max(rho-r0,0.),a=atan(q.y,q.x);vec2 un=wp-V.xz/max(V.y,.25)*.5;float s1=skin(un*.9+3.,fr,uLtT*.8);
    /* bright threads, as sunlight makes on the floor of a pool, streaming outward */
    float th=vn(vec2(a*7./6.2831853*6.,x*.35-uLtT*.25)+s1*1.8);float web=pow(1.-abs(2.*vn(un*1.1+vec2(uLtT*.2,-uLtT*.15)+s1)-1.),5.);
    float fall=exp(-x/g)*(1.-smoothstep(vD.w*.5,vD.w,x));c=col*fall*(.30+.7*s1*s1*1.5+.35*web*(1.-smoothstep(.2,.8,fr))+.35*th*th)*thru*smoothstep(-r0*.5,0.,rho-r0*.6);
    c+=pale*exp(-x/(g*.18))*.35*thru;
  }
  c*=exp(-uFogDen*max(l-160.,0.));oCol=vec4(max(c,0.),0.);oNrm=vec4(octEnc(normalize(vec3(sl.x,1.,sl.y)))*sa,.05*sa,sa);}`;
/* the two lines a truck leaves */
const TFS=`${L.FRAME+L.NOISE+L.PACK+GL_LIE}uniform float uLtT;in vec3 vP;in vec4 vQ;flat in vec4 vA;flat in vec4 vB;flat in vec4 vC;flat in vec4 vD;${LOUT}
void main(){oNrm=vec4(0.);oVel=vec4(0.);vec3 V=uCam-vP;float l=length(V);V/=l;vec2 wp=vP.xz+uROl;float fr=max(fwidth(vP.x)+fwidth(vP.z),1e-4)*.6,near=1.-smoothstep(30.,140.,l),thru=1.-.5*pow(1.-clamp(V.y,0.,1.),5.);
  float x=vQ.x,age=max(vQ.y,0.),end=vQ.z,al=vQ.w,w=vB.z,life=vB.w;
  /* the water along the track: stirred into threads that lie the way the wheel went, coarse, finer, finest; what is smaller than a dot is left out */
  float k2=1.-smoothstep(.2,.8,fr),k3=1.-smoothstep(.07,.3,fr);vec2 low=V.xz/max(V.y,.22)*.12;
  float n1=vn(vec2(al*.42,x*1.3+7.*sign(vA.w)+uLtT*.13)),n2=mix(.5,vn(vec2(al*1.35+4.+low.x,x*3.1+n1*2.6+low.y)),k2),n3=mix(.5,vn(vec2(al*3.9-uLtT*.3,x*8.5+n2*3.+low.x)),k3);
  /* a thin bright line at the wheel; then it spreads, curls and forgets */
  float sp=w*(1.+1.25*sqrt(age)),old=min(age*2.2,1.),xx=x+((n1-.5)*2.2+(n2-.5)*1.1)*sp*old,fw=fwidth(x),W=max(w*.62,.7*fw),Wb=max(sp*1.15,fw);
  float line=exp(-xx*xx/(W*W))*pow(min(w*.62/W,1.),.45),body=exp(-xx*xx/(Wb*Wb))*pow(min(sp*1.15/Wb,1.),.6),tex=smoothstep(.30,.92,n2*.55+n3*.52),fil=pow(1.-abs(2.*n2-1.),5.)*(.4+1.2*n3);
  float fade=exp(-age/life*1.7)*(.45+1.1*n1*n1*1.6),hot=exp(-age*5.),when,a1=sparks((wp-V.xz/max(V.y,.22)*.15)*4.1,fr*4.1,uLtT,when),when2,a2=sparks(wp*9.3+5.,fr*9.3,uLtT,when2);
  float l1=exp(-age/(life*(.25+1.1*when)))*exp(-x*x/(sp*sp*3.)),l2=exp(-age/(life*(.12+.5*when2)))*exp(-x*x/(sp*sp*2.));
  vec3 col=vC.rgb,pale=mix(col,vec3(dot(col,vec3(.33))),.5);
  vec3 c=(col*.9+pale*.8)*line*hot*(.5+n3)+col*body*fade*(.05+.12*(1.-k2)+.75*tex*tex+.55*fil)*thru+col*line*fade*.45*tex+pale*(a1*l1*1.5+a2*l2*1.7)*near*smoothstep(1.,3.,l)*thru;
  c*=end*exp(-uFogDen*max(l-160.,0.));oCol=vec4(max(c,0.),0.);}`;
const PL=G.program('light on the ground',LVS,LFS.replace('uniform float uLtT;','uniform float uLtT;uniform vec2 uROl;')),PT=G.program('light of the wheels',LVS,TFS.replace('uniform float uLtT;','uniform float uLtT;uniform vec2 uROl;'));G.finish(PL);G.finish(PT);
/* one bag of corners for all of them, filled again for every picture */
const bag=()=>{const o={vao:gl.createVertexArray(),vb:gl.createBuffer(),ib:gl.createBuffer(),V:new Float32Array(8*4096),I:new Uint32Array(3*4096),nv:0,ni:0};gl.bindVertexArray(o.vao);gl.bindBuffer(gl.ARRAY_BUFFER,o.vb);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,32,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,4,gl.FLOAT,false,32,16);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,o.ib);gl.bindVertexArray(null);return o;};
const room=(b,nv,ni)=>{if((b.nv+nv)*8>b.V.length){const q=new Float32Array(Math.max(b.V.length*2,(b.nv+nv)*16));q.set(b.V);b.V=q;}if(b.ni+ni>b.I.length){const q=new Uint32Array(Math.max(b.I.length*2,(b.ni+ni)*2));q.set(b.I);b.I=q;}};
const bagL=bag(),bagT=bag();
const pour=(b,P,U,mk)=>{if(!b.ni)return;G.use(P);G.set(P,U);G.uni(P,'uMk',mk);G.uni(P,'uROl',[RO[0]%4096,RO[2]%4096]);gl.bindVertexArray(b.vao);gl.bindBuffer(gl.ARRAY_BUFFER,b.vb);gl.bufferData(gl.ARRAY_BUFFER,b.V.subarray(0,b.nv*8),gl.DYNAMIC_DRAW);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,b.I.subarray(0,b.ni),gl.DYNAMIC_DRAW);gl.drawElements(gl.TRIANGLES,b.ni,gl.UNSIGNED_INT,0);gl.bindVertexArray(null);};
/* a flat band round an ellipse, from s0 to s1 times its size, laid on whatever is there. Level ground needs only its two edges; else it is cut finely */
const band=(b,id,m,eye,px)=>{const {x,z,a,b:bb,C,S,reach}=m,big=Math.max(a,bb),sm=Math.min(a,bb);let level=true,y0=m.y;if(y0===undefined){y0=lay(x,z);for(let i=0;i<10&&level;i++){const t=i*.62832,q=(i&1?1:1+reach/sm);const cx=Math.cos(t)*a*q,cz=Math.sin(t)*bb*q;if(Math.abs(lay(x+cx*C-cz*S,z+cx*S+cz*C)-y0)>.012)level=false;}}
  const n=Math.round(cl(Math.PI*Math.sqrt(big/.03),40,level?900:420)),full=m.full,rows=level?1:Math.round(cl((full?big:reach*2)/Math.max(.35,big/60),4,28));room(b,(n+1)*(rows+1),n*rows*6);const v0=b.nv;
  for(let i=0;i<=n;i++){const t=i/n*Math.PI*2,ct=Math.cos(t)*a,st=Math.sin(t)*bb,ex=x+ct*C-st*S,ez=z+ct*S+st*C,far=Math.hypot(ex-eye[0],y0-eye[1],ez-eye[2]),rc=reach+5*px*far,s1=1+rc/sm,s0=full?0:Math.max(0,1-(m.back??rc)/sm);
    for(let j=0;j<=rows;j++){const q=s0+(s1-s0)*j/rows,X=x+(ct*C-st*S)*q,Z=z+(ct*S+st*C)*q,o=b.nv*8;b.V[o]=X-RO[0];b.V[o+1]=(level?y0:lay(X,Z))-RO[1];b.V[o+2]=Z-RO[2];b.V[o+3]=id;b.V[o+4]=b.V[o+5]=b.V[o+6]=b.V[o+7]=0;b.nv++;}}
  for(let i=0;i<n;i++)for(let j=0;j<rows;j++){const p=v0+i*(rows+1)+j,q=p+rows+1;b.I[b.ni++]=p;b.I[b.ni++]=q;b.I[b.ni++]=p+1;b.I[b.ni++]=q;b.I[b.ni++]=q+1;b.I[b.ni++]=p+1;}};
K.mark=(o={})=>{fresh();const a=Math.max(.05,o.a??o.r??5),b=Math.max(.05,o.b??o.r??a),w=o.w??.06,g=o.glow??w*7,k=(o.k??1)*glow(),c=(o.col||K.TEAL).map(v=>v*k*2.2),rot=o.rot||0;if(k<=0||(o.grow??1)<=0)return;const reach=Math.max(g*4,w*3);
  LT.marks.push({x:o.x,z:o.z,y:o.y,a,b,C:Math.cos(rot),S:-Math.sin(rot),reach,full:(o.fill||0)>0,u:[a,b,w,g,c,0,o.fill||0,o.grow??1,o.heart??1,reach]});};
K.ripple=(x,z,T0,o={})=>{fresh();const t=(K.T||0)-T0,life=o.life??3;if(t<=0||t>=life)return;const sp=o.speed??9,R=Math.max(.05,sp*(t-.0)*(1-.12*t/life)),w=(o.w??.18)*(1+t*.5),tail=Math.min(o.tail??7,R*.45+.2),u=t/life,k=(o.k??1)*glow()*ss(0,.12,t)*Math.pow(1-u,1.4)*(1-ss(.8,1,u))*Math.pow(1+R/(sp*.9),-.35);if(k<=0)return;
  const c=(o.col||K.TEAL).map(v=>v*k*2.4),a=R;LT.marks.push({x,z,y:o.y,a,b:a,C:1,S:0,reach:w*3+.8,back:tail*4.5,full:tail*4.5>R*.9,u:[a,t,w,tail,c,1,(o.wave??1)*cl((K.L.wet||0)+(K.water(x,z)>-1e8?1:0))*(1-ss(.35,1,u)),1,1,0]});};
K.pool=(o={})=>{fresh();const r=o.r??3,g=o.glow??r*2,k=(o.k??1)*glow(),c=(o.col||K.TEAL).map(v=>v*k);if(k<=0)return;LT.marks.push({x:o.x,z:o.z,y:o.y,a:r,b:r,C:1,S:0,reach:g*4,big:1,full:true,u:[r,r,.1,g,c,2,0,1,1,g*4]});};
K.trail=(o={})=>{fresh();const life=o.life??2.5,s1=o.s1,s0=Math.max(o.s0??-1e9,s1-life*3.2),k=(o.k??1)*glow();if(!(s1>s0)||k<=0)return;let air=o.air;if(!air){const F=(K.F||[]).find(f=>f.path===o.path);air=F?F.air:[];}
  LT.trails.push({path:o.path,s0,s1,born:o.s0??-1e9,life,air,w:o.w??.16,tr:(o.track??1.7)/2,head:o.head??1.35,y:o.y,c:(o.col||K.TEAL).map(v=>v*k*2.2)});};
/* the ribbon of one wheel track: cut every half metre or so, wide enough for how far the light has spread by then */
const ribbon=(b,id,t,eye,px)=>{const h=1/240,V=t.path(t.s1),V2=t.path(t.s1-h),v=Math.max(Math.hypot(V[0]-V2[0],V[1]-V2[1])/h,.5),lead=Math.min(t.head/v,.4),a=t.s0,e=t.s1+lead,n=Math.round(cl((e-a)*v/.55,8,700));
  const P=[];for(let i=0;i<=n;i++){const u=i/n,s=e-(e-a)*u*(.35+.65*u),p=t.path(s),q=t.path(s-h),q2=t.path(s+h),dx=q2[0]-q[0],dz=q2[1]-q[1],l=Math.hypot(dx,dz)||1,age=Math.max(0,e-s);
    /* wheels off the ground leave nothing; the ends are soft */
    let on=ss(0,.02,e-s+1e-4)*ss(3.2,2.6,age/t.life)*ss(t.born,t.born+.12,s-lead*0);for(const f of t.air||[])on*=1-ss(f.a-.05,f.a+.03,s)*(1-ss(f.b-.02,f.b+.05,s));
    P.push([p[0],p[1],-dz/l,dx/l,age,on,s*11]);}
  for(const side of [-1,1]){room(b,(n+1)*2,n*6);const v0=b.nv;for(let i=0;i<=n;i++){const [x,z,nx,nz,age,on,al]=P[i],cx=x+nx*t.tr*side,cz=z+nz*t.tr*side,y=t.y??lay(cx,cz),hw=t.w*(1+1.6*Math.sqrt(age))*3.4+4*px*Math.hypot(cx-eye[0],y-eye[1],cz-eye[2]);
      for(const j of [-1,1]){const X=cx+nx*hw*j,Z=cz+nz*hw*j,o=b.nv*8;b.V[o]=X-RO[0];b.V[o+1]=(t.y??lay(X,Z))-RO[1];b.V[o+2]=Z-RO[2];b.V[o+3]=id;b.V[o+4]=hw*j;b.V[o+5]=age;b.V[o+6]=on;b.V[o+7]=al;b.nv++;}}
    for(let i=0;i<n;i++){if(P[i][5]<=0&&P[i+1][5]<=0)continue;const p=v0+i*2;b.I[b.ni++]=p;b.I[b.ni++]=p+1;b.I[b.ni++]=p+2;b.I[b.ni++]=p+1;b.I[b.ni++]=p+3;b.I[b.ni++]=p+2;}}};
const lie=(U)=>{const eye=[U.uCam[0]+RO[0],U.uCam[1]+RO[1],U.uCam[2]+RO[2]],px=2/(U.uProj[5]*U.uRes[1]);
  for(let k=0;k<LT.marks.length&&k<256;k+=MN){bagL.nv=bagL.ni=0;const mk=new Float32Array(MN*16);LT.marks.slice(k,k+MN).forEach((m,i)=>{const [a,b,w,g,c,kind,fill,grow,heart,reach]=m.u;if(m.big){m=Object.assign({},m,{reach:m.reach});}band(bagL,i,m,eye,px);mk.set([m.x-RO[0],m.z-RO[2],a,b,m.C,m.S,w,g,...c,kind,fill,grow,heart,reach],i*16);});pour(bagL,PL,U,mk);}
  if(LT.trails.length){bagT.nv=bagT.ni=0;const mk=new Float32Array(MN*16);LT.trails.slice(0,MN).forEach((t,i)=>{ribbon(bagT,i,t,eye,px);mk.set([0,0,0,0,1,0,t.w,t.life,...t.c,0,0,0,0,0],i*16);});pour(bagT,PT,U,mk);}};

/* ---------- the stone: a tower of melted ice ---------- */
/* small noises for sculpting: soft bumps (n3), and the distance to the nearest of many scattered places (c3), whose cells make the cups of melted ice */
const hs=(i,j,k)=>{let n=Math.imul(i,374761393)+Math.imul(j,668265263)+Math.imul(k,1274126177)|0;n=Math.imul(n^n>>>13,1274126177);return ((n^n>>>16)>>>0)/4294967296;};
const n3=(x,y,z)=>{const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z);x-=i;y-=j;z-=k;const u=x*x*(3-2*x),v=y*y*(3-2*y),w=z*z*(3-2*z),l=(a,b,t)=>a+(b-a)*t;
  return l(l(l(hs(i,j,k),hs(i+1,j,k),u),l(hs(i,j+1,k),hs(i+1,j+1,k),u),v),l(l(hs(i,j,k+1),hs(i+1,j,k+1),u),l(hs(i,j+1,k+1),hs(i+1,j+1,k+1),u),v),w);};
const c3=(x,y,z)=>{const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z);let m=9;for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)for(let c=-1;c<2;c++){const I=i+a,J=j+b,Q=k+c,dx=I+hs(I,J,Q)-x,dy=J+hs(I+71,J,Q)-y,dz=Q+hs(I,J+37,Q)-z,d=dx*dx+dy*dy+dz*dz;if(d<m)m=d;}return m;};
/* one stone, 1 tall, its foot under the water. The rough form first: columns that ran together, a wide foot, hollows melted out of it. Then, near the
   surface only: long flutes where water ran down, cups with sharp edges between them as on all old ice, a notch where the sea laps at it */
const sculpt=seed=>{let r0=seed*7919+13|0;const rnd=()=>{r0=Math.imul(r0^r0>>>15,2246822519)+0x9E3779B9|0;return ((r0^r0>>>13)>>>0)/4294967296;};for(let i=0;i<4;i++)rnd();
  const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25;},smax=(a,b,k)=>-smin(-a,-b,k);
  const ph=rnd()*6.28,lean=rnd()*6.28,bx=y=>.030*Math.sin(y*4.3+ph)+Math.cos(lean)*.035*y*y,bz=y=>.026*Math.sin(y*3.7+ph*1.7+1)+Math.sin(lean)*.035*y*y;
  /* a trunk that swells in the middle and narrows to a bent head; thinner stems that lean on it, some standing free for a while, so that light shows between */
  const swell=(y,a)=>.082+.050*Math.exp(-Math.pow((y-.40-.05*a)/.22,2))+.020*Math.exp(-Math.pow((y-.70)/.07,2))-.052*ss(.62,.98,y)+.012*Math.sin(y*19+ph*3)*ss(.06,.2,y);
  const stems=[];const N=6;for(let i=0;i<N;i++){const a=ph+i/N*6.283+(rnd()-.5)*.6,q=.092+.040*rnd(),h=[.77,.42,.60,.30,.52,.22][i]+(rnd()-.5)*.08;stems.push({a,q,h,r0:.050+.018*rnd(),r1:.020+.012*rnd(),in:.45+.25*rnd(),wv:rnd()*6});}
  const foot=[];for(let i=0;i<11;i++){const a=i/11*6.283+rnd()*.5,q=.085+.055*rnd();foot.push([Math.cos(a)*q,-.034+.022*rnd(),Math.sin(a)*q,.034+.028*rnd(),.026+.030*rnd()]);}
  const cut=[];for(let i=0;i<15;i++){const a=rnd()*6.283,y=.12+.80*i/15+.05*rnd(),q=(.150-.09*Math.max(0,y-.5)*1.3)*(.86+.34*rnd());cut.push([Math.cos(a)*q,y,Math.sin(a)*q,(.024+.034*rnd())*(1.15-.5*y),1.5+1.9*rnd()]);}
  /* where pieces broke off: flat faces, three that make the peak and four down the sides */
  const flat=[];{const a0=rnd()*6.283;for(let i=0;i<3;i++){const a=a0+i*2.094+(rnd()-.5)*.9,t=.95+.40*rnd();flat.push([Math.cos(a)*Math.cos(t-.55),Math.sin(t-.55),Math.sin(a)*Math.cos(t-.55),0,[.99,.91,.95][i],.010]);}
    for(let i=0;i<4;i++){const a=a0+.9+i*1.75+(rnd()-.5)*.8,t=.10+.22*rnd(),y=[.80,.66,.50,.72][i]+.06*rnd();flat.push([Math.cos(a)*Math.cos(t),Math.sin(t),Math.sin(a)*Math.cos(t),[.055,.080,.108,.062][i]+.012*rnd(),y,.012]);}
    for(const f of flat)f[6]=f[0]*bx(f[4])+f[2]*bz(f[4])+f[1]*f[4]+f[3];}
  const o1=rnd()*50,o2=rnd()*50;
  const rough=(x0,y,z0)=>{const x=x0-bx(y),z=z0-bz(y);let d;
    {const a=Math.atan2(z,x),r=swell(y,Math.sin(a+ph))*(1+.10*Math.sin(a*2+ph+y*5)+.07*Math.sin(a*3-y*8+ph*2)),q=Math.hypot(x,z);d=y>.90?Math.hypot(q,(y-.90)*.9)-r:q-r;d*=.86;}
    for(const c of stems){const t=y/c.h,u=cl(t),q0=c.q*(1-c.in*u*u)*(1+.10*Math.sin(y*11+c.wv)),aa=c.a+.35*Math.sin(y*5+c.wv),cx=Math.cos(aa)*q0,cz=Math.sin(aa)*q0,r=(c.r0+(c.r1-c.r0)*u)*(1+.16*ss(.04,.16,y)*Math.sin(y*27+c.wv*3)+.16*Math.exp(-Math.max(y,0)/.05)),dy=Math.max(0,y-c.h),q=Math.hypot(x-cx,z-cz,dy)-r;d=smin(d,q*.9,.020);}
    for(const f of foot){const qx=x0-f[0],qy=(y-f[1])*f[3]/f[4],qz=z0-f[2],q=(Math.hypot(qx,qy,qz)-f[3])*Math.min(1,f[4]/f[3]*1.1);d=smin(d,q,.042);}
    for(const c of cut){const q=Math.hypot(x-c[0],(y-c[1])/c[4],z-c[2])-c[3];d=smax(d,-q,.028);}
    for(const f of flat)d=smax(d,x0*f[0]+y*f[1]+z0*f[2]-f[6],f[5]);
    return d;};
  const fine=(x,y,z)=>{const w=n3(x*9+o1,y*5,z*9)-.5,w2=n3(x*9,y*5+o2,z*9+7)-.5,up=ss(.03,.12,y);
    const f=n3((x+w*.05)*21+o2,y*2.6+o1,(z+w2*.05)*21),g=n3((x+w2*.03)*46,y*5.2+o2,(z+w*.03)*46+o1),flute=(1-Math.abs(2*f-1))*.024+(1-Math.abs(2*g-1))*.0075;
    const cup=(.42-Math.min(.42,c3((x+w*.05)*15+o1,(y+w2*.04)*8.5,(z+w2*.05)*15)))*.034,cup2=(.42-Math.min(.42,c3(x*37+w*2,y*24+o2,z*37+w2*2)))*.0095;
    return (.0165-flute*(.35+.65*up)+cup*(.55+.45*up)+cup2*.9)*(1-.62*ss(.78,.97,y))+(n3(x*70,y*50,z*70)-.5)*.0016+.0035*Math.exp(-Math.pow((y-.022-.05*w)/.012,2))*(.4+1.6*n3(x*13+o2,3,z*13));};
  const D=1/210,X=.30,nx=Math.ceil(2*X/D),y0=-.05,ny=Math.ceil(1.09/D),F=new Float32Array(nx*nx*ny),at=(i,j,k)=>(j*nx+k)*nx+i;
  /* looked at in blocks of four first: most of the box is empty */
  for(let j=0;j<ny;j+=4)for(let k=0;k<nx;k+=4)for(let i=0;i<nx;i+=4){const c=rough(-X+(i+1.5)*D,y0+(j+1.5)*D,-X+(k+1.5)*D),far=Math.abs(c)>.060;
    for(let b=j;b<Math.min(j+4,ny);b++)for(let q=k;q<Math.min(k+4,nx);q++)for(let a=i;a<Math.min(i+4,nx);a++){const x=-X+a*D,y=y0+b*D,z=-X+q*D;let d=c;if(!far){d=rough(x,y,z);if(Math.abs(d)<.040)d+=fine(x,y,z);}F[at(a,b,q)]=d;}}
  /* the skin between inside and outside: one corner in each little cube it passes through, put where it crosses (surface nets) */
  const id=new Int32Array(nx*nx*ny).fill(-1),pos=[],idx=[];const co=[[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]],ed=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]],v=new Float32Array(8);
  for(let j=0;j<ny-1;j++)for(let k=0;k<nx-1;k++)for(let i=0;i<nx-1;i++){let m=0;for(let c=0;c<8;c++){v[c]=F[at(i+co[c][0],j+co[c][1],k+co[c][2])];if(v[c]<0)m|=1<<c;}if(m===0||m===255)continue;
    let sx=0,sy=0,sz=0,n=0;for(const [a,b] of ed){if((v[a]<0)===(v[b]<0))continue;const t=v[a]/(v[a]-v[b]),A=co[a],B=co[b];sx+=A[0]+(B[0]-A[0])*t;sy+=A[1]+(B[1]-A[1])*t;sz+=A[2]+(B[2]-A[2])*t;n++;}
    id[at(i,j,k)]=pos.length/3;pos.push(-X+(i+sx/n)*D,y0+(j+sy/n)*D,-X+(k+sz/n)*D);}
  for(let j=1;j<ny-1;j++)for(let k=1;k<nx-1;k++)for(let i=1;i<nx-1;i++){const s0=F[at(i,j,k)]<0;const quad=(a,b,c,d,f)=>{if(a<0||b<0||c<0||d<0)return;f?idx.push(a,b,c,a,c,d):idx.push(a,c,b,a,d,c);};
    if(s0!==F[at(i+1,j,k)]<0)quad(id[at(i,j-1,k-1)],id[at(i,j,k-1)],id[at(i,j,k)],id[at(i,j-1,k)],s0);
    if(s0!==F[at(i,j+1,k)]<0)quad(id[at(i-1,j,k-1)],id[at(i-1,j,k)],id[at(i,j,k)],id[at(i,j,k-1)],s0);
    if(s0!==F[at(i,j,k+1)]<0)quad(id[at(i-1,j-1,k)],id[at(i,j-1,k)],id[at(i,j,k)],id[at(i-1,j,k)],s0);}
  /* which way each corner faces, how much ice is behind it (light goes through thin ice), how open it lies */
  const f=(x,y,z)=>{const a=cl((x+X)/D,0,nx-1.01),b=cl((y-y0)/D,0,ny-1.01),c=cl((z+X)/D,0,nx-1.01),i=a|0,j=b|0,k=c|0,u=a-i,q=b-j,w=c-k,l=(s,e,t)=>s+(e-s)*t;return l(l(l(F[at(i,j,k)],F[at(i+1,j,k)],u),l(F[at(i,j,k+1)],F[at(i+1,j,k+1)],u),w),l(l(F[at(i,j+1,k)],F[at(i+1,j+1,k)],u),l(F[at(i,j+1,k+1)],F[at(i+1,j+1,k+1)],u),w),q);};
  const nn=[],col=[],e=D*.8;for(let i=0;i<pos.length;i+=3){const x=pos[i],y=pos[i+1],z=pos[i+2],n=nrm([f(x+e,y,z)-f(x-e,y,z),f(x,y+e,z)-f(x,y-e,z),f(x,y,z+e)-f(x,y,z-e)]);nn.push(...n);
    let t=.006;for(let q=0;q<34;q++){const d=f(x-n[0]*t,y-n[1]*t,z-n[2]*t);if(d>0)break;t+=Math.max(.007,-d*.7);}
    let ao=0,ws=0;for(const h of [.012,.03,.06,.10]){ao+=cl(f(x+n[0]*h,y+n[1]*h,z+n[2]*h)/h)*1;ws++;}
    col.push(Math.min(1,t*2.2),ao/ws,cl(.5+f(x+n[0]*.012,y+n[1]*.012,z+n[2]*.012)*40-.48),1);}
  return {pos,idx,nrm:nn,col};};

/* what the ice is made of. Light goes in, is bent, and is followed for a short way: past the glow in the heart of the stone, through veils of
   trapped bubbles, across old breaks that flash; what is left comes out on the other side and shows the sky there, bent and tinted */
const ICE={decl:`uniform mat4 uM;uniform float uK;uniform float uH;uniform float uSeed;uniform vec3 uTop;uniform vec3 uMid;uniform vec3 uLow;uniform float uLtT;uniform vec4 uCr[5];
float in3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 iceHue(float y){return mix(mix(uLow,uMid,smoothstep(-.01,.115,y)),uTop,smoothstep(.40,.84,y));}`,
surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){
  vec3 V=s.V,N0=s.N;float thick=vC.r/2.2,open=vC.g,vd=length(uCam-vP);vec3 w=vL*uH;float dotw=vd*2./(uProj[1][1]*uRes.y);
  /* the wet skin: dimples and runnels a hand wide, then a finger wide, as long as they can be seen */
  float n1=1.-smoothstep(.15,.5,dotw*2.2),n2=1.-smoothstep(.15,.5,dotw*9.),n3=1.-smoothstep(.12,.42,dotw*26.),hgt=0.,cre=1.;
  if(n1>0.){float a=in3(w*vec3(2.3,.75,2.3)+uSeed);hgt+=(a*.07-abs(2.*a-1.)*.045)*n1;cre+=(pow(1.-abs(2.*a-1.),3.)*.12-.05+(a-.5)*.75)*n1;}if(n2>0.){float a=in3(w*vec3(7.5,2.6,7.5)+uSeed);hgt+=(a*.014-abs(2.*a-1.)*.011)*n2;cre+=(pow(1.-abs(2.*a-1.),3.)*.10-.03+(a-.5)*.34)*n2;}if(n3>0.)hgt+=(in3(w*vec3(27.,17.,27.)+uSeed)-.5)*.0032*n3;
  {vec3 dx=dFdx(vP),dy=dFdy(vP),r1=cross(dy,N0),r2=cross(N0,dx);float det=dot(dx,r1);vec3 g=sign(det)*(dFdx(hgt)*r1+dFdy(hgt)*r2);s.N=normalize(abs(det)*N0-g*.85+N0*1e-9);if(dot(s.N,V)<.03)s.N=normalize(s.N+V*(.05-dot(s.N,V)));}
  vec3 Rd=refract(-V,s.N,.763);mat3 Q=mat3(uM);vec3 rl=transpose(Q)*Rd;rl/=max(length(rl),1e-5);
  float go=clamp(thick/max(dot(-N0,Rd),.40),.045,.42);
  /* the short walk inside: the glow in the heart of the stone, spreading in its foot */
  vec3 sum=vec3(0.);float Tr=1.;float jit=ign(gl_FragCoord.xy,uFrame),dt=go/6.;float big=in3(vL*vec3(7.,4.,7.)+uSeed*3.);
  for(int i=0;i<6;i++){vec3 q=vL+rl*dt*(float(i)+jit);float y=q.y,r=length(q.xz);
    float heart=exp(-r*r/.0032)*1.25+exp(-r*r/.012)*.42+.05+exp(-max(y,0.)*20.)*(.10+.55*exp(-r*r/.012));
    {float hn=in3(vec3(q.xz*10.,y*4.2-uLtT*.05)+uSeed);heart*=.16+1.9*hn*hn*(.8+.4*big);}
    float milk=mix(.50,1.25,smoothstep(.05,.30,y)*(1.-smoothstep(.45,.86,y)));
    {float am=1.-smoothstep(-.01,.125,y+(big-.5)*.10);vec3 hu=iceHue(y+(big-.5)*.16);hu=mix(hu,mix(uLow*vec3(1.,.55,.30),uLow*.62+vec3(.46,.25,.17),clamp(heart*1.5,0.,1.))*1.7,am);sum+=hu*heart*milk*Tr*dt;}Tr*=exp(-dt*7.*milk);}
  /* veils of trapped bubbles: curtains that hang in the ice at three depths, and sprays of single bubbles; they catch the light of the heart */
  float veils=0.,vt=1.;for(int i=0;i<3;i++){float t=.010+.022*float(i*i)+.008*float(i);if(t>go)break;vec3 q=vL+rl*t;float f=1.+.35*float(i);
    float a=in3(q*vec3(17.,4.6,17.)*f+uSeed*5.+float(i)*7.),c=in3(q*vec3(41.,13.,41.)*f+a*3.),v=pow(1.-abs(2.*a-1.),9.)*(.35+1.3*c*c);
    if(n3>0.){vec3 bq=q*uH*vec3(30.,11.,30.)+a*3.,bi=floor(bq),bf=fract(bq)-.5;float bh=h13(bi+uSeed);v+=smoothstep(.86,.90,bh)*exp(-dot(bf,bf)*(24.+300.*fract(bh*77.)))*smoothstep(.42,.66,a)*2.2*n3;}
    float r=length(q.xz);veils+=v*vt*(.10+exp(-r*r/.010));vt*=1.-.45*clamp(v,0.,1.);vt*=.80;}
  /* breaks in the ice: thin sheets with a crooked edge, bright where they face the light or the eye just so */
  float brk=0.;for(int i=0;i<5;i++){vec4 c=uCr[i];float cu=(big-.5)*.05;float d0=dot(vL,c.xyz)-c.w+cu,dv=dot(rl,c.xyz),t=-d0/(abs(dv)<1e-3?1e-3:dv);if(t<0.||t>go)continue;vec3 q=vL+rl*t;float m=smoothstep(.46,.72,in3(q*vec3(13.,8.,13.)+float(i)*9.+uSeed));float face=pow(1.-abs(dv),3.);
    brk+=smoothstep(0.,.014,t)*(1.-smoothstep(go*.7,go,t))*m*(.12+.88*face)*exp(-t*9.)*(.6+.8*in3(q*60.));}
  /* out on the far side */
  vec3 out_=normalize(mix(-V,Rd,.25+1.65*smoothstep(.01,.10,go))+(vec3(big,in3(vL*11.+4.),in3(vL*13.+8.))-.5)*.35*smoothstep(.0,.06,go));   /* a thin piece bends the view little */
  float metres=go*uH;vec3 dim=exp(-vec3(.42,.10,.075)*metres*.55);vec3 sky=envAt(out_,.24)*dim*Tr;
  float rim=pow(1.-max(dot(N0,V),0.),2.5),thin=exp(-thick*26.);vec3 hue=iceHue(vL.y+(big-.5)*.10);
  em=uK*max(cre,.3)*(sum*mix(19.,30.,smoothstep(.62,.92,vL.y))+mix(hue,vec3(dot(hue,vec3(.33))),.45)*veils*.62+hue*(thin*.085+rim*.035+.008)*(.35+.65*open)+mix(hue,vec3(dot(hue,vec3(.33))),.4)*brk*.9)+sky*(.55+.45*open)+envAt(normalize(vec3(V.x,.2,V.z)*-1.+N0),.4)*brk*.25;
  s.diff=mix(vec3(.05,.085,.10),vec3(.30,.36,.38),clamp((1.-Tr)*.8,0.,1.))*.55*(.6+.4*open);s.trans=thin*1.6;s.ao=.35+.65*open;s.F0=vec3(.021);s.rough=mix(.075,.16,vC.b);
}`};
/* the stones already cut are kept, by their number */
W.stones=W.stones||{};
const stoneOf=seed=>{const key=seed+':'+SCULPT;return W.stones[key]||(W.stones[key]=Object.assign(K.mesh(sculpt(seed)),{cr:(()=>{let q=seed*31+7;const r=()=>hs(q++,seed,5)*2-1,o=[];for(let i=0;i<5;i++){const n=nrm([r(),r()*.8,r()]);o.push(...n,n[1]*(.18+.15*i)+r()*.02);}return o;})()}));};
K.crystal=(o={})=>{fresh();const [x,,z]=o.p,h=o.h??18,y=o.p[1]??lay(x,z),seed=o.seed??5,k=(o.k??1)*glow()*1.45*Math.pow(glow()/.9,glow()<.9?.72:-.25),yaw=o.yaw||0,top=o.top||K.TEAL,low=o.low||[1,.40,.20],mid=o.mid||[.40,.79,1],mesh=stoneOf(seed);
  LT.stones.push({id:o.id??('s'+LT.stones.length),mesh,mat:K.mat('ice',ICE),M:K.M4([x,y,z],yaw,0,0,h),shadow:false,u:{uK:k,uH:h,uSeed:seed*1.7,uTop:top,uMid:mid,uLow:low,uLtT:K.T||0,uCr:mesh.cr},h,x,y,z,k,top,mid,low});
  const lm=o.lamp??1,c=mix(top,mid,.45);if(lm>0)LT.lamps.push({p:[x,y+h*.38,z],r:h*7,col:c.map(v=>v*k*lm*Math.pow(h,1.7)*.30),type:0});
  if((o.pool??1)>0){K.pool({x,z,r:h*.105,glow:h*.20,col:top.map((v,i)=>v*.8+mid[i]*.2),k:(o.k??1)*(o.pool??1)*2.0});}};

/* ---------- the painter's hooks ---------- */
const HOOK={was:{},
  stones(f){const k=K.props;K.props=LT.stones;try{f();}finally{K.props=k;}},
  shadow(){},
  opaque(R,U,texs){if(LT.stones.length)this.stones(()=>window.__shop.hook.opaque(R,U,texs));},
  probe(R,U,texs){if(LT.stones.length)this.stones(()=>window.__shop.hook.probe(R,U,texs));},
  prepare(){for(const p of LT.stones){const m=Float32Array.from(p.M);m[12]=p.M[12]-RO[0];m[13]=p.M[13]-RO[1];m[14]=p.M[14]-RO[2];p._m=p._q=m;}
    const U=R.U,H=LT.halos.slice(0,HN),A=U.uLtHalo,B=U.uLtHaloP,now={};U.uLtNHalo=H.length;U.uLtT=K.T||0;{const e=(window.__cam||{}).eye;U.uLtCalm=K.calm??(e&&(K.grounds||[]).some(g=>g.in(e[0],e[2]))?0:1);U.uLtRip=K.ripples??.0032;}
    H.forEach((h,i)=>{const p=[0,1,2].map(a=>h.p[a]-RO[a]),d=[...p,h.r,...h.n,h.w,...h.c,h.heart,h.aura,h.reach,((K.T||0)*.35*h.spin)%(Math.PI*200),h.grow,...h.X,0];A.set(d,i*20);
      const q=!CAM.cut&&this.was[h.id]||h;B.set([q.p[0]-RO[0],q.p[1]-RO[1],q.p[2]-RO[2],q.r,...q.n,0,...q.X,0],i*12);now[h.id]=h;});this.was=now;const Z=LT.stones.slice(0,SN);U.uLtNStone=Z.length;Z.forEach((q,i)=>U.uLtStone.set([q.x-RO[0],q.y-RO[1],q.z-RO[2],q.h,...q.top,q.k,...q.mid,0,...q.low,0],i*16));},
  glass(R,U,texs){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.blendFuncSeparate(gl.ONE,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);const mir=U!==R.U;if(!mir){gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-2.5,-14);lie(U);gl.disable(gl.POLYGON_OFFSET_FILL);}   /* the flooded salt draws everything once more, upside down: light that lies on it is not in its mirror */
    if(U.uLtNHalo){G.use(PH);G.set(PH,U);G.uni(PH,'uLtMir',mir?1/((K.FLOOD||{}).res||1):0);gl.enable(gl.CULL_FACE);gl.cullFace(gl.BACK);gl.bindVertexArray(sleeve.vao);gl.drawElementsInstanced(gl.TRIANGLES,sleeve.n,gl.UNSIGNED_SHORT,0,U.uLtNHalo);gl.bindVertexArray(null);gl.disable(gl.CULL_FACE);}gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);}
};
if(W.hook)Object.assign(W.hook,HOOK);else{W.hook=HOOK;R.extra.push(HOOK);}
/* a clean slate for every picture, also when one film picture is painted several times over (sub: of parts/lens.js); and our lamps among the shot's */
if(!R.render.light){const r0=R.render;R.render=function(S){const l=window.__light.LT;if(l.old)window.__light.clear();try{return r0.call(this,S);}finally{l.old=true;}};R.render.light=1;}
if(!K.picture.light){const p0=K.picture;K.picture=(T,dt)=>{K.T=T;clear();return p0(T,dt);};K.picture.light=1;}
if(!carLights.light){const c0=carLights;carLights=function(t,l){if(window.__light.LT.old){c0(t,l);return;}const k=K.lamps;K.lamps=(k||[]).concat(window.__light.LT.lamps);c0(t,l);K.lamps=k;};carLights.light=1;}
return 'light ready';
})()
