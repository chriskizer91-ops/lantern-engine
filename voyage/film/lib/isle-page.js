// Floating islands close to the lens (group DECK, shot b6). The game's own drift stones are plain cones with painted lines on them.
//   scripts:['lib/isle-page.js'], in setup (after the cloud's own):  ISLE.build([{…},{…}])      before every picture:  ISLE.at(s)
// What it does: carves each island out of solid stone by a distance field (fangs, strata, broken blocks, crevices, a turf lip), lays moss, lichen and wet streaks on it, lets thin veins of light run through the rock,
// and hangs roots, vines in flower, grass, clusters of amethyst and a wind-bent tree in blossom on it.  ISLE.fall({…}) is a waterfall with its mist.
// Everything is painted with its own light and written with alpha .6 (lib/raillight.js keeps it so).
window.ISLE=(()=>{const OLD=window.ISLE,T=THREE,A=AETHER,V=(...a)=>new T.Vector3(...a),V4=(...a)=>new T.Vector4(...a),TAU=Math.PI*2,{sqrt,abs,min,max,sin,cos,floor,exp,pow,hypot}=Math;
 let nd=null;const sm=(a,b,x)=>{x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t;
 let seed=11;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
 const h1=i=>{let x=Math.imul(i|0,0x9E3779B1);x^=x>>>15;x=Math.imul(x,0x85EBCA77);x^=x>>>13;return (x>>>0)/4294967296},h3=(x,y,z)=>h1(x*73856093^y*19349663^z*83492791);
 // the film's own cloud of noise, read here exactly as the painter reads it (0 … 1, middle .5)
 const nz=(x,y,z,c)=>{x=x*128-.5;y=y*128-.5;z=z*128-.5;const X=floor(x),Y=floor(y),Z=floor(z),u=x-X,v=y-Y,w=z-Z,x0=X&127,x1=X+1&127,y0=(Y&127)<<7,y1=(Y+1&127)<<7,z0=(Z&127)<<14,z1=(Z+1&127)<<14,g=(a,b,d)=>nd[(a+b+d)*4+c];
  return ((((g(x0,y0,z0)*(1-u)+g(x1,y0,z0)*u)*(1-v)+(g(x0,y1,z0)*(1-u)+g(x1,y1,z0)*u)*v)*(1-w))+((g(x0,y0,z1)*(1-u)+g(x1,y0,z1)*u)*(1-v)+(g(x0,y1,z1)*(1-u)+g(x1,y1,z1)*u)*v)*w)/255};
 const U={kEye:{value:V()},kSun:{value:V(...A.sunDir.toArray())},cNoi:{value:null},uTime:{value:0},cSub:{value:0},kSunC:{value:V(2.9,1.08,.40)},kUp:{value:V(.30,.34,.70)},kSide:{value:V(.38,.31,.57)},kDown:{value:V(.29,.225,.35)},kWarm:{value:V(.62,.235,.115)},kGem:{value:V(.42,.14,1.0)},gA:{value:Array.from({length:10},()=>V4(0,-999,0,0))}};
 // ---------- the stone as a distance field; metres, y=0 is the turf, the point hangs at y=-H
 const field=o=>{const C=o.fangs,q=o.q||1,sd=o.seed||0;
  const base=(x,y,z)=>{let d=99;for(const c of C){let t=-y/c[3],r,dy=0;if(t<0){t=0}if(t>1){dy=(t-1)*c[3];t=1}const ax=c[0]+(c[5]||0)*t,az=c[1]+(c[6]||0)*t;r=c[2]*pow(1-t,c[4]||.8)*(1+.10*sin(t*9+c[0]));const e=(hypot(x-ax,z-az)-r);const k=.78;const f=dy>0?hypot(max(e,0),dy):e*k;const K=o.k||.8,h=max(K-abs(d-f),0)/K;d=min(d,f)-h*h*K*.25}return d};
  const block=(x,y,z,out)=>{const X=floor(x),Y=floor(y),Z=floor(z);let a=9,b=9,id=0,ex=0,ey=0,ez=0;for(let k=-1;k<2;k++)for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){const cx=X+i,cy=Y+j,cz=Z+k,h=h3(cx,cy,cz+sd),e=cx+.12+.76*h-x,f=cy+.12+.76*(h*57.3%1)-y,g=cz+.12+.76*(h*913.7%1)-z,d=e*e+f*f+g*g;if(d<a){b=a;a=d;id=h;ex=e;ey=f;ez=g}else if(d<b)b=d}out[0]=id;out[1]=sqrt(b)-sqrt(a);out[2]=-(ex*((id*31.7%1)-.5)+ey*((id*77.1%1)-.35)+ez*((id*143.3%1)-.5))};
  const ob=[0,0,0];let gap=1;
  const mound=(x,z)=>(o.mound??1.1)*max(0,1-(x*x+z*z)/(o.R*o.R))+3.2*q*(nz(x/(29*q)+.3,.2,z/(29*q),1)-.5);
  // lod 0: the great form with its ledges, 1: blocks and crevices, 2: every roughness the mesh can hold
  const sdf=(x,y,z,lod)=>{let d=base(x,y,z);const e=1/q;const w=nz(x*e/23,y*e/23+sd*.13,z*e/23,0)-.5;d-=q*1.9*w;if(d>2.4*q)return max(d-1.2*q,.6*q);
   const s=(y*e+2.6*w+1.1*(nz(x*e/7.1,.4+sd*.07,z*e/7.1,1)-.5))/1.45,L=floor(s),f=s-L,m=sm(.0,-1.0,y*e);const dn=sm(.74,1.,f),g3=min(1,f/.74);d-=q*m*(mix(h1(L*31+sd),h1(L*31+31+sd),dn)*.62-.31+.36*g3*g3*g3*(1-dn)-.12);
   if(lod>0){const wx=(nz(x*e/3.3,y*e/3.3,z*e/3.3,2)-.5)*.7;block(x*e/1.75+wx,y*e/2.9-wx,z*e/1.75+wx*.6,ob);gap=ob[1];d-=q*(((ob[0]*7.31%1)-.5)*.72+ob[2]*1.05)*m*sm(.02,.42,gap);d+=q*.17*m*sm(.24,.0,gap);block(x*e/.68+wx*1.6+9.,y*e/1.15-wx,z*e/.68+wx,ob);d-=q*(((ob[0]*7.31%1)-.5)*.10+ob[2]*.26)*m*sm(.0,.50,ob[1]);d+=q*.030*m*sm(.30,.0,ob[1]);gap=min(gap,ob[1]*.7+.04);
    if(lod>1){d-=q*(.42*(nz(x*e/7.9,y*e/6.1,z*e/7.9+.6,1)-.5)+.06*(nz(x*e/2.13+.2,y*e/1.7,z*e/2.13,0)-.5))*(m*.8+.2)}}
   // the turf: a soft lip that hangs over the edge
   const lip=sm(-.62*q,-.10*q,y);d-=q*lip*(.34+.9*(nz(x*e/4.7,.7,z*e/4.7,1)-.5));const t=y-mound(x,z),K=.34*q,h=max(K-abs(d-t),0)/K;return max(d,t)+h*h*K*.25};
  return {sdf,base,mound,gap:()=>gap}};
 // ---------- a net over the surface: only the blocks the surface can pass through are looked at
 const net=(S,o)=>{const h=o.cell,B=8,bh=h*B,lo=[-o.R*1.45,-o.H-1.5*(o.q||1),-o.R*1.45],nb=[0,1,2].map(i=>Math.ceil(((i===1?1.9*(o.q||1)+(o.mound??1.1):o.R*1.45)-lo[i])/bh)),N=B+2,val=new Float32Array(N*N*N);const P=[],ix=[],key=new Map(),nx=nb[0]*B+4,ny=nb[1]*B+4;
  const see=o.see;let blocks=0;
  for(let bz=0;bz<nb[2];bz++)for(let by=0;by<nb[1];by++)for(let bx=0;bx<nb[0];bx++){const cx=lo[0]+(bx+.5)*bh,cy=lo[1]+(by+.5)*bh,cz=lo[2]+(bz+.5)*bh;if(see&&cx*see[0]+cz*see[1]<see[2]||o.keep&&!o.keep(cx,cz))continue;if(abs(S.sdf(cx,cy,cz,0))>bh*.95+.75*(o.q||1))continue;blocks++;
   const X=bx*B,Y=by*B,Z=bz*B;let any=0;for(let k=0;k<N;k++)for(let j=0;j<N;j++)for(let i=0;i<N;i++){const v=S.sdf(lo[0]+(X+i-1)*h,lo[1]+(Y+j-1)*h,lo[2]+(Z+k-1)*h,2);val[i+N*(j+N*k)]=v;any|=v<0?1:2}
   if(any<3)continue;const id=(i,j,k)=>{const K=(X+i)+nx*((Y+j)+ny*(Z+k));let g=key.get(K);if(g===undefined){let n=0,x=0,y=0,z=0;const o0=i+N*(j+N*k);for(let e=0;e<12;e++){const a=E[e][0],b=E[e][1],va=val[o0+(a&1)+N*((a>>1&1)+N*(a>>2))],vb=val[o0+(b&1)+N*((b>>1&1)+N*(b>>2))];if((va<0)!==(vb<0)){const t=va/(va-vb);x+=mix(a&1,b&1,t);y+=mix(a>>1&1,b>>1&1,t);z+=mix(a>>2,b>>2,t);n++}}g=P.length/3;P.push(lo[0]+(X+i-1+x/n)*h,lo[1]+(Y+j-1+y/n)*h,lo[2]+(Z+k-1+z/n)*h);key.set(K,g)}return g};
   for(let k=1;k<=B;k++)for(let j=1;j<=B;j++)for(let i=1;i<=B;i++){const v=val[i+N*(j+N*k)]<0;
    if(v!==(val[i+1+N*(j+N*k)]<0)){const a=id(i,j-1,k-1),b=id(i,j,k-1),c=id(i,j,k),d=id(i,j-1,k);v?ix.push(a,b,c,a,c,d):ix.push(a,c,b,a,d,c)}
    if(v!==(val[i+N*(j+1+N*k)]<0)){const a=id(i-1,j,k-1),b=id(i,j,k-1),c=id(i,j,k),d=id(i-1,j,k);v?ix.push(a,c,b,a,d,c):ix.push(a,b,c,a,c,d)}
    if(v!==(val[i+N*(j+N*(k+1))]<0)){const a=id(i-1,j-1,k),b=id(i,j-1,k),c=id(i,j,k),d=id(i-1,j,k);v?ix.push(a,b,c,a,c,d):ix.push(a,c,b,a,d,c)}}}
  return {P:new Float32Array(P),ix:new Uint32Array(ix),blocks}};
 const E=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
 const grad=(S,x,y,z,h,lod)=>{const a=S.sdf(x+h,y-h,z-h,lod),b=S.sdf(x-h,y-h,z+h,lod),c=S.sdf(x-h,y+h,z-h,lod),d=S.sdf(x+h,y+h,z+h,lod);let X=a-b-c+d,Y=-a-b+c+d,Z=-a+b-c+d,l=hypot(X,Y,Z)||1;return [X/l,Y/l,Z/l]};
 // open sky over a point, and how much of the low sun comes through
 const lightAt=(S,p,n,q,sun)=>{let ao=0,w=0;for(const [d,k]of[[.16,.8],[.42,1],[1.0,1.1],[2.2,1]]){const e=S.sdf(p[0]+n[0]*d*q,p[1]+n[1]*d*q,p[2]+n[2]*d*q,1)/q;ao+=k*max(0,min(1,e/d+.05));w+=k}
  let s=1,t=.12*q;if(n[0]*sun[0]+n[1]*sun[1]+n[2]*sun[2]<-.15)s=0;else for(let i=0;i<16&&s>.02&&t<16*q;i++){const e=S.sdf(p[0]+n[0]*.06*q+sun[0]*t,p[1]+n[1]*.06*q+sun[1]*t,p[2]+n[2]*.06*q+sun[2]*t,1);s=min(s,.5+9*e/t);t+=max(e*.85,.10*q)}return [ao/w,max(0,min(1,s))]};
 // ---------- shapes gathered into one mesh: position, normal, uv, light (open sky, sun), kind and how far it may sway
 class Pile{constructor(){this.p=[];this.n=[];this.u=[];this.l=[];this.k=[];this.i=[]}
  v(p,n,u,v,l,k,s){const i=this.p.length/3;this.p.push(p[0],p[1],p[2]);this.n.push(n[0],n[1],n[2]);this.u.push(u,v);this.l.push(l[0],l[1]);this.k.push(k,s||0);return i}
  tube(path,rad,m,l,k,sway){let N=null;const prev=[];for(let i=0;i<path.length;i++){const a=path[max(0,i-1)],b=path[min(path.length-1,i+1)],t=nrm([b[0]-a[0],b[1]-a[1],b[2]-a[2]]);if(!N)N=abs(t[1])<.9?nrm(crs(t,[0,1,0])):nrm(crs(t,[1,0,0]));const d=dot(N,t);N=nrm([N[0]-t[0]*d,N[1]-t[1]*d,N[2]-t[2]*d]);const B=crs(t,N),r=rad(i/(path.length-1)),L=typeof l==='function'?l(i):l;const row=[];for(let j=0;j<=m;j++){const a=j/m*TAU,c=cos(a),s=sin(a),n=[N[0]*c+B[0]*s,N[1]*c+B[1]*s,N[2]*c+B[2]*s],w=r*(1+.16*sin(a*3+i*.4)*(m>5?1:0));row.push(this.v([path[i][0]+n[0]*w,path[i][1]+n[1]*w,path[i][2]+n[2]*w],n,j/m,i*.12,L,k,sway?sway(i):0))}if(i)for(let j=0;j<m;j++)this.i.push(prev[j],prev[j+1],row[j+1],prev[j],row[j+1],row[j]);prev.length=0;prev.push(...row)}}
  geo(){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(this.p,3));g.setAttribute('normal',new T.Float32BufferAttribute(this.n,3));g.setAttribute('uv',new T.Float32BufferAttribute(this.u,2));g.setAttribute('aL',new T.Float32BufferAttribute(this.l,2));g.setAttribute('aK',new T.Float32BufferAttribute(this.k,2));g.setIndex(this.i);return g}}
 const nrm=a=>{const l=hypot(a[0],a[1],a[2])||1;return [a[0]/l,a[1]/l,a[2]/l]},crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],add=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k];
 // ---------- light and stone
 const VERT=`#include <common>
#include <logdepthbuf_pars_vertex>
 attribute vec2 aL,aK;varying vec3 vP,vN;varying vec2 vU,vL,vK;uniform float uTime;
 void main(){vec3 p=position;float h=aK.y;if(h>0.){float a=h*h/(h+1.4);p.x+=a*(.055*sin(uTime*1.7+position.x*.9+position.y*.25)+.02*sin(uTime*3.9+position.z*2.));p.z+=a*(.05*sin(uTime*1.45+position.z*.8+position.y*.3+1.)+.02*sin(uTime*4.3+position.x*2.));}
  vP=p;vN=normal;vU=uv;vL=aL;vK=aK;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
#include <logdepthbuf_vertex>
 }`;
 const HEAD=`#include <common>
#include <logdepthbuf_pars_fragment>
 varying vec3 vP,vN;varying vec2 vU,vL,vK;uniform highp sampler3D cNoi;uniform vec3 kEye,kSun,kSunC,kUp,kSide,kDown,kWarm,kGem;uniform vec4 gA[10];uniform float uTime,kQ;
 vec4 n4(vec3 q,float per,float px){return textureLod(cNoi,q/per,max(0.,log2(px*128./per)));}
 vec3 amb(vec3 N){vec3 c=N.y>0.?mix(kSide,kUp,N.y):mix(kSide,kDown,-N.y);return c+kWarm*pow(max(0.,dot(N,normalize(vec3(.86,-.16,-.42)))),1.5)*.55+kWarm*.32*pow(max(0.,dot(N,normalize(vec3(-.8,.05,.55)))),1.5);}
 // the crystals throw violet light on the stone round them
 vec3 gems(vec3 P,vec3 N,float w){vec3 S=vec3(0.);for(int i=0;i<10;i++){if(gA[i].w<=0.)continue;vec3 c=gA[i].xyz-P;float d=dot(c,c);S+=kGem*gA[i].w*max(0.,(dot(N,c)*inversesqrt(d)+w)/(1.+w))/(.30+d*1.5)*exp(-sqrt(d)*.35);}return S;}
 vec3 sky(vec3 R){float s=max(0.,dot(R,kSun));vec3 c=mix(vec3(.10,.10,.27),vec3(.05,.055,.20),smoothstep(0.,.8,R.y));c=mix(c,vec3(.10,.07,.12),smoothstep(0.,-.3,R.y));c+=vec3(.75,.27,.13)*exp(-pow((R.y+.03)/.13,2.))*(.35+.65*smoothstep(-.5,1.,dot(R.xz,vec2(.9,-.3))));return c+vec3(5.,2.0,.75)*pow(s,24.)+vec3(.9,.34,.15)*pow(s,4.);}
 `;
 const TAIL=`gl_FragColor=vec4(max(col,0.),1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <logdepthbuf_fragment>
 gl_FragColor.a=.6;`;
 const STONE=`
 float hgt(vec3 p,float px){vec4 a=n4(p.zxy+.31,1.31,px),b=n4(p.yzx*vec3(1.,1.3,1.),.47,px),c=n4(p,.17,px);float s=n4(p*vec3(.35,2.4,.35)+.17,2.3,px).r;return (a.g-.5)*.030+(a.b-.5)*.010+(b.r-.5)*.010+(b.g-.5)*.008+(c.g-.5)*.0035+(s-.5)*.040;}
 void main(){vec3 P=vP/kQ,W=vP-kEye;float far=length(W),px=max(length(dFdx(vP)),length(dFdy(vP)))/kQ;px=min(px,far*.0009/kQ+.001);vec3 I=W/far,N=normalize(vN),G=N;
  // roughness finer than the mesh
  float e=max(.007,px*1.2),h0=hgt(P,px);vec3 g=vec3(hgt(P+vec3(e,0.,0.),px),hgt(P+vec3(0.,e,0.),px),hgt(P+vec3(0.,0.,e),px))-h0;g/=e;g-=N*dot(N,g);N=normalize(N-g*.85);
  vec4 a=n4(P,9.7,px),b=n4(P.zxy,3.1,px),c=n4(P.yzx,.83,px),d=n4(P.zyx,.23,px);
  float lay=n4(vec3(P.x*.12,P.y+2.6*(textureLod(cNoi,P/23.,0.).r-.5),P.z*.12),6.1,px).g,cav=clamp(.5+h0*16.,0.,1.);
  vec3 A=mix(vec3(.16,.135,.16),vec3(.46,.38,.365),clamp(.5+(lay-.5)*2.6+(b.g-.5)*1.2,0.,1.));A=mix(A,vec3(.38,.20,.115),.55*smoothstep(.58,.74,a.r*.6+b.b*.4));A=mix(A,vec3(.50,.43,.42),.55*smoothstep(.60,.70,lay+.12*(c.g-.5)));
  A*=.42+1.05*cav+.5*(c.g-.5)+.5*(d.g-.5);A*=mix(.42,1.,smoothstep(.0,.22,vK.x));
  float wetS=smoothstep(.54,.68,n4(vec3(P.x*1.6,P.y*.11,P.z*1.6)+.4,4.3,px).g)*smoothstep(-1.,-2.5,P.y);A*=mix(1.,.46,wetS);
  // lichen in small round crusts
  float li=smoothstep(.60,.66,n4(P+.7,.61,px).r)*smoothstep(.50,.62,b.r);A=mix(A,mix(vec3(.36,.38,.28),vec3(.47,.27,.085),smoothstep(.48,.56,n4(P.zyx,2.1,px).b)),li*(.35+.65*d.g)*.8*(1.-wetS));
  // moss: on every ledge, down from the turf and in the damp crevices
  float up=N.y*.55+G.y*.45,mo=up*.85+.70*(b.g-.5)*2.+.55*(c.r-.5)*2.+.75*smoothstep(-2.2,-.1,P.y)+.45*smoothstep(.22,.05,vK.x)-.42;mo=smoothstep(.02,.30,mo);float turf=smoothstep(-.75,-.25,P.y+(c.g-.5)*.8)*smoothstep(-.35,.35,G.y+.35);mo=max(mo,turf);
  float tuft=clamp(.5+(c.g-.5)*1.9+(d.r-.5)*1.7+(n4(P,.085,px).g-.5)*1.5,0.,1.);vec3 M=mix(vec3(.022,.048,.012),vec3(.17,.29,.050),tuft);M=mix(M,M*vec3(1.5,1.05,.55),smoothstep(.45,.7,a.b));A=mix(A,M,mo);
  vec3 Nm=normalize(mix(N,G,.45)+vec3(c.r-.5,c.g-.5,c.b-.5)*.8+vec3(d.r-.5,d.g-.5,d.b-.5)*.8);N=normalize(mix(N,Nm,mo));
  float ao=(.07+.93*pow(vL.x,1.55))*mix(.55+.45*cav,.35+.65*tuft,mo),nl=dot(N,kSun),sh=smoothstep(.25,.75,vL.y);
  vec3 L=amb(N)*ao+kSunC*max(0.,mix(nl,(nl+.35)/1.35,mo*.8))*sh*mix(1.,tuft*.7+.5,mo)+gems(vP,N,.25)*(.35+.65*ao);
  {vec2 b2=normalize(P.xz+vec2(.001))*smoothstep(0.,3.,length(P.xz));float form=smoothstep(-.75,.85,dot(b2,normalize(kSun.xz))+.25*G.y);L*=mix(vec3(.80,.88,1.10),vec3(1.62,1.36,1.16),form);}   // the great shape: warm towards the sun, cool behind
  vec3 col=A*L;
  float nv=max(0.,dot(N,-I)),fr=pow(1.-nv,5.);vec3 R=reflect(I,N);float w2=max(wetS*(1.-mo),.12);col+=sky(R)*(.03+.5*fr)*w2*ao*mix(.4,1.,sh);col+=kSunC*pow(max(0.,dot(R,kSun)),28.)*sh*wetS*(1.-mo)*.5;
  col+=mo*vec3(.10,.085,.035)*pow(1.-nv,3.)*(ao*.8+sh*1.2);
  // veins of light: thin, winding, broken off, widest where three of them meet
  {vec3 q=P+(vec3(b.g,b.r,b.b)-.5)*.22+(vec3(c.g,c.r,c.b)-.5)*.05;float per=13.7;vec3 o=vec3(.09,0.,0.);float v0=textureLod(cNoi,q/per,1.6).g-.5,vx=textureLod(cNoi,(q+o.xyy)/per,1.6).g-.5,vy=textureLod(cNoi,(q+o.yxy)/per,1.6).g-.5,vz=textureLod(cNoi,(q+o.yyx)/per,1.6).g-.5;vec3 k=(vec3(vx,vy,vz)-v0)/.09;k-=G*dot(k,G);float kl=length(k),dist=abs(v0)/max(kl,.012);
   float on=smoothstep(.50,.60,n4(P.yzx+3.1,7.9,px).r+.05*(c.g-.5))*smoothstep(-.6,-2.2,P.y)*(1.-mo*.75)*smoothstep(.030,.060,kl);float wd=.0105*on*(.35+1.5*smoothstep(.35,.7,c.b))+.0004,co=smoothstep(wd+px*.8,max(0.,wd-px*.8),dist)*min(1.,wd/(px*.7))*on;float br=.75+.25*sin(uTime*1.3+P.y*1.7+P.x);
   col*=mix(1.,.25,smoothstep(wd*4.5+px,wd,dist)*on);col+=on*br*(vec3(1.35,.52,2.5)*co+kGem*(.30*exp(-dist*15.)+.045*exp(-dist*4.2))*(.35+A*5.));}
  ${TAIL}}`;
 const PLANT=`
 void main(){vec3 W=vP-kEye;float far=length(W),px=far*.0009;vec3 I=W/far,N=normalize(vN);bool back=dot(N,I)>0.;if(back)N=-N;float k=vK.x,ao=.05+.95*pow(vL.x,1.6),sh=smoothstep(.2,.8,vL.y);vec3 A;float thru=0.,gl=0.;vec4 a=n4(vP,3.3,px),b=n4(vP.zxy,.37,px);
  if(k<.5){       // roots and bark: long ridges, moss on top
   float r=n4(vec3(vU.x*.9,vU.y*.16,a.g),1.,.01).g;A=mix(vec3(.050,.028,.020),vec3(.30,.165,.095),clamp(r*1.6-.35+(b.g-.5)*.8,0.,1.));N=normalize(N+(vec3(b.r,b.g,b.b)-.5)*1.1+vec3(r-.5)*.4);A=mix(A,vec3(.105,.14,.030),smoothstep(.15,.6,N.y+(a.g-.5)*1.6+(b.g-.5))*.85);
  }else if(k<1.5){ // leaves
   float m=abs(vU.x-.5)*2.;A=mix(vec3(.040,.088,.020),vec3(.13,.19,.030),a.g*1.3-.15+.25*(b.g-.5));A=mix(A,vec3(.34,.12,.05),smoothstep(.62,.72,a.r));A*=.72+.5*smoothstep(.0,.16,m);N=normalize(N+cross(N,vec3(0.,1.,0.))*(vU.x-.5)*.9);thru=.75;
  }else if(k<2.5){ // blossom
   A=mix(vec3(.62,.20,.36),vec3(.92,.55,.66),clamp(vU.y*1.1+.5*(a.g-.5),0.,1.));A=mix(A,vec3(.80,.12,.26),.55*smoothstep(.55,.66,a.b));A=mix(A,vec3(1.,.66,.22),smoothstep(.16,.04,vU.y)*.8);thru=.7;
  }else{           // grass
   A=mix(vec3(.030,.055,.012),mix(vec3(.17,.23,.045),vec3(.34,.27,.075),smoothstep(.45,.65,a.g)),vU.y);thru=.8;ao*=.35+.65*vU.y;}
  float nl=dot(N,kSun);vec3 L=amb(N)*ao+amb(-N)*ao*thru*.4+kSunC*(max(0.,nl)+thru*vec3(1.,.95,.6)*max(0.,-nl)*.8)*sh+gems(vP,N,.6)*(.4+.6*ao);vec3 col=A*L;
  vec3 R=reflect(I,N);float fr=pow(1.-max(0.,dot(N,-I)),5.);col+=sky(R)*(.018+.10*fr)*ao*(k<.5?.6:1.);
  ${TAIL}}`;
 const GEM=`varying vec3 vA;
 void main(){vec3 W=vP-kEye;float far=length(W),px=far*.0009/kQ;vec3 I=W/far,G=normalize(cross(dFdx(vP),dFdy(vP)));if(dot(G,I)>0.)G=-G;vec3 P=vP/kQ;float t=vU.y;   // t: 0 at the root, 1 at the point
  vec4 a=n4(P,1.9,px),b=n4(P.zxy,.61,px);vec3 N=normalize(G+(vec3(b.r,b.g,b.b)-.5)*.10);vec3 X=normalize(vA);
  float gr=n4(vec3(dot(P,X)*2.6,dot(P,G)*.1,t),.9,px).g-.5;N=normalize(N+X*gr*.22*(1.-smoothstep(.3,.6,abs(dot(G,X)))));
  // look into it: veils and cracks at two depths
  vec3 d=refract(I,N,1./1.54);float nv=max(0.,dot(N,-I));vec3 col=vec3(0.);float veil=0.,sp=0.;for(int i=1;i<4;i++){vec3 q=P+d*.10*float(i*i);vec4 v=n4(q*vec3(1.,.6,1.),.93,px),u=n4(q.yzx,2.7,px);veil+=smoothstep(.52,.66,v.g*.6+u.r*.4)/float(i);sp+=smoothstep(.018,.0,abs(v.b-.5))*smoothstep(.5,.6,u.g)/float(i);}
  float face=.55+.45*dot(G,normalize(vec3(.2,.75,.6))),edge=vL.y;
  vec3 deep=vec3(.022,.004,.070),mid=vec3(.170,.034,.46),lit=vec3(.66,.31,1.10);float heat=(.80-.62*t)*(.5+.5*nv)+.50*veil*(.25+.75*nv)+.5*(a.g-.5);
  col=mix(deep,mid,smoothstep(.12,.72,heat));col=mix(col,lit,smoothstep(.68,1.35,heat));col*=.55+.75*face;col+=lit*sp*.35;col+=lit*.50*smoothstep(.86,1.,edge)*(.4+.6*b.g);
  float s2=max(0.,dot(d,normalize(kSun+vec3(0.,.2,0.))));vec3 bl=refract(I,G,1./1.54);float th=pow(max(0.,dot(reflect(bl,-G),kSun)*.5+.5),6.);col+=vec3(1.5,.45,.62)*th*.42*(.4+.6*veil)*smoothstep(.2,.8,vL.x);
  vec3 R=reflect(I,N);float F=.045+.955*pow(1.-nv,5.);col+=sky(R)*F*(.55+.45*vL.x)*1.5;
  ${TAIL}}`;
 const FALL=`uniform float kLen,kSp;
 void main(){vec3 W=vP-kEye;float far=length(W),px=far*.0009;float x=vU.x,y=vU.y*kLen;   // y metres fallen
  float t=sqrt(y+1.5)*.4515-uTime*kSp;                                // seconds of falling: the streaks keep pace with real water
  float tr=vU.y,l=px*.55;vec4 a=textureLod(cNoi,vec3(x*.10+vL.x,t*.42,.13+vL.x),max(0.,log2(px*128./30.))),b=textureLod(cNoi,vec3(x*.27,t*.9,.57+vL.x),max(0.,log2(px*128./9.))),c=textureLod(cNoi,vec3(x*.8,t*1.7,.31),max(0.,log2(px*128./4.)));
  float s=a.g*.55+b.r*.30+c.g*.15,e=abs(vL.y*2.-1.);float body=smoothstep(.30+.10*tr,.56+.12*tr,s+.34*(1.-e*e)-.10);float al=mix(.35,1.,body)*smoothstep(1.,.45,e+.9*(b.g-.5))*mix(1.,.7,tr)*smoothstep(.97,.50,tr+.30*(a.g-.5))*smoothstep(0.,.022,tr-.010*e*e);
  vec3 N=normalize(vN+vec3(a.g-.5,0.,0.)*2.);vec3 col=(amb(N)*1.7+kSunC*.20*max(0.,dot(N,kSun)+.35))*mix(vec3(.50,.62,.86),vec3(.98,1.,1.06),smoothstep(.40,.64,a.g*.3+b.r*.4+c.g*.3));
  
 #ifdef MARK
 if(al<.05+.90*fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))+uTime*150.+floor(uTime*24.+.01)*.0773))discard;${TAIL}
 #else
 if(al<.03)discard;${TAIL} gl_FragColor.a=al;
 #endif
 }`;
 const MIST=`void main(){vec2 q=vU*2.-1.;float r=dot(q,q);if(r>1.)discard;vec3 W=vP-kEye;float far=length(W);vec4 a=textureLod(cNoi,vec3(vU*.33+vL.x,vL.x*3.+uTime*.035),0.),b=textureLod(cNoi,vec3(vU*.9+vL.x*2.-vec2(0.,uTime*.02),vL.x),0.);float d=pow(1.-r,1.6)*smoothstep(.34,.72,a.g*.62+b.r*.38);float al=d*vL.y;
  vec3 N=normalize(vec3(q.x,q.y+.25,.7));vec3 col=(amb(N)*1.5+kSunC*.30*max(0.,dot(N,kSun)+.45))*vec3(.92,.90,.98);if(al<.004)discard;${TAIL} gl_FragColor.a=al;}`;
 const make=(name,frag,uni={},o={})=>{const m=new T.ShaderMaterial(Object.assign({name:'isle '+name,uniforms:Object.assign({},U,{kQ:{value:1}},uni),vertexShader:o.vert||VERT,fragmentShader:HEAD+frag,side:o.side??T.DoubleSide},o.set||{}));return m};
 const blend={transparent:true,blending:T.CustomBlending,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor};
 const drop=g=>{g?.parent?.remove(g);g?.traverse(o=>{o.geometry?.dispose();o.material?.dispose?.()})};if(OLD?.all)OLD.all.forEach(drop);const all=[],movers=[];
 const skin=(G,kind,Q)=>{const m=kind==='stone'?make('stone',STONE,Q,{side:T.FrontSide}):kind==='growth'?make('growth',PLANT,Q):make('amethyst',GEM,Q,{vert:VERT.replace('varying vec3 vP','attribute vec3 aX;varying vec3 vA;varying vec3 vP').replace('vP=p;','vP=p;vA=aX;')}),e=new T.Mesh(G,m);e.frustumCulled=false;e.userData.kind=kind;return e};
 // ---------- one island
 const isle=o=>{const t0=FILM.real?.()||0,S=field(o),q=o.q||1,g=new T.Group();g.name='isle '+(o.name||'');g.position.set(...o.pos);seed=(o.seed||0)*97+11;const sun=A.sunDir.toArray();
  // the side that comes close to the lens is netted finer; the two nets overlap a little
  const fi=o.fine,ps=fi?[[o.cell,(x,z)=>x*fi.n[0]+z*fi.n[1]<fi.d+.35],[fi.cell,(x,z)=>x*fi.n[0]+z*fi.n[1]>fi.d-.35]]:[[o.cell,null]],nets=ps.map(([cell,keep])=>net(S,Object.assign({},o,{cell,keep}))),n=nets.reduce((a,m)=>a+m.P.length/3,0),M={P:new Float32Array(n*3),ix:new Uint32Array(nets.reduce((a,m)=>a+m.ix.length,0)),blocks:nets.map(m=>m.blocks)},Nn=new Float32Array(n*3),L=new Float32Array(n*2),K=new Float32Array(n*2);
  {let v=0,j=0;nets.forEach((m,pi)=>{const c=ps[pi][0],h=c*.5,N=m.P.length/3;M.P.set(m.P,v*3);for(let i=0;i<m.ix.length;i++)M.ix[j+i]=m.ix[i]+v;for(let i=v;i<v+N;i++){let x=M.P[i*3],y=M.P[i*3+1],z=M.P[i*3+2];const G=grad(S,x,y,z,h,2),d=S.sdf(x,y,z,2);K[i*2]=S.gap();const k=max(-c,min(c,d));x-=G[0]*k;y-=G[1]*k;z-=G[2]*k;M.P[i*3]=x;M.P[i*3+1]=y;M.P[i*3+2]=z;Nn.set(G,i*3);const l=lightAt(S,[x,y,z],G,q,sun);L[i*2]=l[0];L[i*2+1]=l[1]}v+=N;j+=m.ix.length})}
  const ge=new T.BufferGeometry();ge.setAttribute('position',new T.BufferAttribute(M.P,3));ge.setAttribute('normal',new T.BufferAttribute(Nn,3));ge.setAttribute('aL',new T.BufferAttribute(L,2));ge.setAttribute('aK',new T.BufferAttribute(K,2));ge.setIndex(new T.BufferAttribute(M.ix,1));
  const Q={kQ:{value:q}},gA=Array.from({length:10},()=>V4(0,-999,0,0));Q.gA={value:gA};const mesh=(G,kind)=>g.add(skin(G,kind,Q));mesh(ge,'stone');
  // where a straight look from outside meets the stone
  const hit=(a,y,r0=o.R*1.5)=>{let r=r0;for(let i=0;i<60;i++){const d=S.sdf(cos(a)*r,y,sin(a)*r,1);if(d<.03*q)break;r-=d*.8;if(r<.1)return null}const p=[cos(a)*r,y,sin(a)*r];return {p,n:grad(S,...p,.12*q,1)}};
  const lit=(p,n)=>lightAt(S,p,n,q,sun),W=new Pile(),gem=new Pile(),ax=[];
  // amethyst
  const sink=(p,d,w)=>{for(let i=0;i<14;i++){const D=S.sdf(p[0],p[1],p[2],1);if(D<-w)break;const G=grad(S,...p,.12*q,1);p=add(add(p,G,-.75*(D+w*1.1)),d,-.25*(D+w))}return p};const prism=(p,d,L,R,l)=>{p=sink(p,d,R*.9);const u=nrm(abs(d[1])<.9?crs(d,[0,1,0]):crs(d,[1,0,0])),v=crs(d,u),m=6,tw=rnd()*TAU,ring=[],sk=[];for(let j=0;j<m;j++){const a=tw+j/m*TAU+(rnd()-.5)*.35,k=R*(.82+.36*rnd());ring.push([u[0]*cos(a)*k+v[0]*sin(a)*k,u[1]*cos(a)*k+v[1]*sin(a)*k,u[2]*cos(a)*k+v[2]*sin(a)*k]);sk.push((rnd()-.5)*R*.9)}const tip=add(p,d,L),off=[(rnd()-.5)*R*.5,(rnd()-.5)*R*.5];const T1=[tip[0]+u[0]*off[0]+v[0]*off[1],tip[1]+u[1]*off[0]+v[1]*off[1],tip[2]+u[2]*off[0]+v[2]*off[1]];
   const at=(j,t,s)=>add(add(p,d,t*L+(s||0)),ring[j%m],t<.01?.82:1);const put=(P,t,e)=>{ax.push(...d);return gem.v(P,d,0,t,[l,e],0,0)};for(let j=0;j<m;j++){const k=(j+1)%m,b=.70+.05*0;const s0=sk[j],s1=sk[k];
     // each face is its own four corners, a seam of brighter light runs along every edge
     const mid=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2],a0=at(j,0),a1=at(k,0),b0=at(j,b,s0),b1=at(k,b,s1),am=mid(a0,a1),bm=mid(b0,b1);let i=[put(a0,0,1),put(am,0,0),put(a1,0,1),put(b0,b,1),put(bm,b,0),put(b1,b,1)];gem.i.push(i[0],i[1],i[4],i[0],i[4],i[3],i[1],i[2],i[5],i[1],i[5],i[4]);const c=mid(bm,T1);i=[put(b0,b,1),put(b1,b,1),put(T1,1,1),put(c,.85,0)];gem.i.push(i[0],i[1],i[3],i[1],i[2],i[3],i[2],i[0],i[3])}};
  (o.gems||[]).forEach(([a,y,L,k=1],gi)=>{const H=hit(a,y);if(!H)return;const d0=nrm([H.n[0]*.75+.0,H.n[1]*.35-.72,H.n[2]*.75]),b=add(H.p,d0,-.22*L);const l=lit(add(H.p,H.n,.3*q),H.n)[0];prism(b,d0,L*1.22,L*.155,l);const m=12+floor(rnd()*6);for(let i=0;i<m;i++){const an=i/m*TAU+rnd()*.5,u=nrm(crs(d0,[.3,.8,.5])),v=crs(d0,u),far=.10+.26*sqrt(rnd()),sp=(.10+1.9*far*rnd()),e=nrm(add(add(d0,u,cos(an)*sp),v,sin(an)*sp)),s=L*(1.05-2.1*far)*(.45+.65*rnd()),at=add(add(b,u,cos(an)*L*far),v,sin(an)*L*far);prism(at,e,max(.22*L,s)*1.2,max(.22*L,s)*(.10+.07*rnd()),l)}
    if(gi<10){const c=add(H.p,add([0,0,0],H.n),.45*L);gA[gi].set(...c,k*L*.55)}});
  // roots: they creep over the stone, find the edge and hang
  const root=(p,v,len,r0,dep,hang0=0)=>{const ds=max(.05*q,min(.14*q,len/14)),n=max(4,floor(len/ds)),path=[],lt=[],hg=[];let hang=hang0,ph=rnd()*9;for(let i=0;i<n;i++){path.push(p);const D=S.sdf(p[0],p[1],p[2],1),r=r0*(1-i/n)+.01*q;if(D<.5*q){const G=grad(S,...p,.08*q,1);if(i%3===0||!lt.length)lt.push(lit(p,G));else lt.push(lt[lt.length-1]);if(D<r*.7)p=add(p,G,r*.7-D);v=nrm(add(v,G,D<r?.35:-.10));hang=max(0,hang-ds)}else{hang+=ds;lt.push(i%5===0||!lt.length?[.95,lit(p,[sun[0],0,sun[2]])[1]]:lt[lt.length-1])}hg.push(hang);const w=.22;v=nrm([v[0]*(hang>0?.93:1)+w*(nz(p[0]/(1.9*q)+ph,p[1]/(1.9*q),p[2]/(1.9*q),0)-.5)*2,v[1]-(hang>0?.16:.05),v[2]*(hang>0?.93:1)+w*(nz(p[0]/(1.9*q)+ph,p[1]/(1.9*q)+.5,p[2]/(1.9*q),1)-.5)*2]);p=add(p,v,ds)}
   W.tube(path,t=>r0*pow(1-t,.75)*(1+.25*sin(t*17+ph)*.4)+.0025*q,r0>.05*q?9:r0>.02*q?6:4,i=>lt[i],0,i=>hg[i]*.5);if(dep>0){const m=1+floor(rnd()*3)+(dep>1?1:0);for(let i=0;i<m;i++){const t=.15+.75*rnd(),j=floor(t*(n-1)),a=path[j],b=path[min(n-1,j+1)],e=nrm(add([b[0]-a[0],b[1]-a[1],b[2]-a[2]].map(x=>x/ds),[rnd()-.5,-rnd()*.3,rnd()-.5],1.3));root(a,e,len*(1-t)*(.55+.6*rnd())+.12*q,r0*pow(1-t,.75)*(.45+.25*rnd())+.002*q,dep-1,hg[j])}}};
  const near=o.near||[0,TAU];for(let i=0;i<(o.roots||0);i++){const a=mix(near[0],near[1],(i+rnd())/o.roots),y=-(.35+rnd()*rnd()*4.6)*q,H=hit(a,y);if(!H)continue;const big=rnd();root(add(H.p,H.n,-.05*q),nrm([H.n[0]*.5+(rnd()-.5)*.8,-.5-.3*rnd(),H.n[2]*.5+(rnd()-.5)*.8]),q*(1.1+3.9*rnd()*(.4+.6*big)),q*(.018+.085*big*big*big),2)}
  // vines in flower
  const leaf=(p,d,up,L,w,l,k,s,cup=.25)=>{const x=nrm(crs(d,up)),n=nrm(crs(x,d)),B=[];const put=(P,u,v,nn)=>W.v(P,nn,u,v,l,k,s);const a=put(p,.5,0,n);const m=add(add(p,d,L*.42),n,-L*.10),m1=add(p,d,L*.42);const l1=put(add(add(m1,x,w),n,L*cup*.4),1,.42,nrm(add(n,x,-cup))),l2=put(add(add(m1,x,-w),n,L*cup*.4),0,.42,nrm(add(n,x,cup))),c=put(m,.5,.42,n),e=put(add(add(p,d,L),n,-L*cup*.55),.5,1,nrm(add(n,d,cup)));W.i.push(a,l1,c,a,c,l2,l1,e,c,c,e,l2)};
  const bloom=(p,d,R,l,s)=>{const u=nrm(crs(d,[.21,.9,.37])),v=crs(d,u);for(let j=0;j<5;j++){const a=j/5*TAU+rnd()*.3,e=nrm(add(add([d[0]*.55,d[1]*.55,d[2]*.55],u,cos(a)),v,sin(a)));leaf(p,e,d,R*(.85+.3*rnd()),R*.40,l,2,s,.35)}};
  for(let i=0;i<(o.vines||0);i++){const a=mix(near[0],near[1],(i+.15+.7*rnd())/o.vines),H=hit(a,-.12*q);if(!H)continue;let p=add(add(H.p,H.n,-.5*q),[0,.35*q,0]),v=nrm([H.n[0],.0,H.n[2]]);const len=q*(1.6+4.6*rnd()*rnd()+(i%4===0?1.5:0)),ds=.09*q,n=floor(len/ds),path=[],lt=[],hg=[];let hang=0;const ph=rnd()*9;for(let j=0;j<n;j++){path.push(p);const D=S.sdf(...p,1);if(D<.06*q){const G=grad(S,...p,.1*q,1);p=add(p,G,.06*q-D);v=nrm(add(v,G,.3))}else hang+=ds;if(j%3===0)lt.push(lit(p,nrm([H.n[0],.2,H.n[2]])));else lt.push(lt[lt.length-1]);hg.push(hang*.8);v=nrm([v[0]*.86+.13*(nz(p[1]/3+ph,.1,ph,0)-.5)*2,v[1]-.17,v[2]*.86+.13*(nz(p[1]/3+ph,.6,ph,1)-.5)*2]);p=add(p,v,ds)}
   W.tube(path,t=>q*(.017*(1-t)+.005),5,j=>lt[j],0,j=>hg[j]);for(let j=1;j<n;j++){const t=j/n,m=t<.85?3:2;for(let e=0;e<m;e++){if(rnd()<.22)continue;const an=rnd()*TAU,d=nrm([cos(an),-.35-.5*rnd(),sin(an)]);leaf(path[j],d,[0,1,0],q*(.10+.11*rnd())*(1-.45*t),q*(.036+.03*rnd())*(1-.4*t),lt[j],1,hg[j])}if(rnd()<.17){const an=rnd()*TAU;bloom(add(path[j],[cos(an),.1,sin(an)],.05*q),nrm([cos(an),.25,sin(an)]),q*(.055+.04*rnd()),lt[j],hg[j])}}}
  // grass on the turf and on every ledge the light finds
  if(o.grass){const c=[];for(let i=0;i<n;i++)if(Nn[i*3+1]>.45&&(!o.see||M.P[i*3]*o.see[0]+M.P[i*3+2]*o.see[1]>o.see[2]+1))c.push(i);const rim=c.filter(i=>M.P[i*3+1]<S.mound(M.P[i*3],M.P[i*3+2])-.02||hypot(M.P[i*3],M.P[i*3+2])>o.R*.62);for(let k=0;k<o.grass&&rim.length;k++){const i=rim[floor(rnd()*rim.length)],p0=[M.P[i*3]+(rnd()-.5)*o.cell,M.P[i*3+1]-.01*q,M.P[i*3+2]+(rnd()-.5)*o.cell],low=p0[1]<-1*q;if(nz(p0[0]/(3.7*q),p0[1]/(3.7*q),p0[2]/(3.7*q),1)<(low?.55:.36))continue;const an=rnd()*TAU,L=q*(low?.6:1)*(.10+.26*rnd()*rnd()+.05),w=q*(.006+.006*rnd()),bx=cos(an),bz=sin(an),le=.25+.75*rnd(),l=[L_(i,0),L_(i,1)];const N=nrm([bz*.8,.5,-bx*.8]),sw=L/q*1.2;const a=W.v([p0[0]-bx*w,p0[1],p0[2]-bz*w],N,0,0,l,3,0),b=W.v([p0[0]+bx*w,p0[1],p0[2]+bz*w],N,1,0,l,3,0),mx=p0[0]+bz*L*.22*le,mz=p0[2]-bx*L*.22*le,c1=W.v([mx-bx*w*.8,p0[1]+L*.6,mz-bz*w*.8],N,0,.6,l,3,sw*.5),d=W.v([mx+bx*w*.8,p0[1]+L*.6,mz+bz*w*.8],N,1,.6,l,3,sw*.5),e=W.v([p0[0]+bz*L*.62*le,p0[1]+L*(1-.25*le),p0[2]-bx*L*.62*le],N,.5,1,l,3,sw);W.i.push(a,b,d,a,d,c1,c1,d,e)}}
  function L_(i,k){return L[i*2+k]}
  // a wind-bent tree in blossom
  if(o.tree){const [tx,tz,H,lean]=o.tree,ty=S.mound(tx,tz),tips=[];const br=(p,v,len,r,dep)=>{const n=max(4,floor(len/(.16*q))),path=[];for(let i=0;i<=n;i++){path.push(p);v=nrm([v[0]+.20*(rnd()-.5)*2+lean[0]*.07,v[1]+.14*(rnd()-.5)*2+(dep<3?.04:.02),v[2]+.20*(rnd()-.5)*2+lean[1]*.07]);p=add(p,v,len/n)}W.tube(path,t=>r*(1-.45*t)*(dep===4?1+.7*pow(1-t,7):1),r>.06*q?10:r>.02*q?6:4,i=>[dep>3?.75:.6,.75],0,i=>0);if(dep<3)tips.push([p,dep]);if(dep===0)return;const m=dep===4?4:3+(rnd()<.5?1:0);for(let i=0;i<m;i++){const an=i/m*TAU+rnd()*1.2,k=i===0&&dep<4?.35:.85,e=nrm([v[0]*.75+cos(an)*k,v[1]*.6+.22,v[2]*.75+sin(an)*k]);br(path[max(1,n-(i%3))],e,len*(.62+.2*rnd()),r*.56,dep-1)}};
   br([tx,ty-.2*q,tz],nrm([lean[0]*.25,1,lean[1]*.25]),H*.36,H*.050,4);const c0=[0,0,0];tips.forEach(([p])=>add(c0,p).forEach((x,i)=>c0[i]=x));const cc=c0.map(x=>x/tips.length);let R=0;tips.forEach(([p])=>R=max(R,hypot(p[0]-cc[0],p[1]-cc[1],p[2]-cc[2])));const each=o.blossom/tips.length;for(const [p,dep]of tips)for(let i=0;i<each;i++){const u=nrm([rnd()-.5,rnd()-.5,rnd()-.5]),r=q*.46*pow(rnd(),.45)*(dep?.8:1.1),P=add(p,u,r),out=nrm([P[0]-cc[0],P[1]-cc[1]+.1,P[2]-cc[2]]),f=hypot(P[0]-cc[0],P[1]-cc[1],P[2]-cc[2])/R,s=max(0,min(1,.5+.9*dot(out,sun)*min(1,f*1.3)+.55*(rnd()-.5)));const l=[min(1,.42+.55*f*(.55+.45*u[1])),s],d=nrm(add(u,out,.7));if(i%4===3)leaf(P,d,[0,1,0],q*(.10+.06*rnd()),q*.035,l,1,.3);else{const e=nrm(add(d,[rnd()-.5,rnd()-.5,rnd()-.5],.8));leaf(P,e,nrm(add(d,[0,.3,0])),q*(.075+.06*rnd()),q*(.034+.02*rnd()),l,2,.3,.4)}}}
  if(W.i.length)mesh(W.geo(),'growth');
  if(gem.i.length){const G=gem.geo();G.setAttribute('aX',new T.Float32BufferAttribute(ax,3));mesh(G,'amethyst')}
  A.scene.add(g);all.push(g);g.userData.isle={name:o.name,pos:o.pos,q,gA:gA.map(v=>v.toArray())};return {name:o.name,verts:n,tris:M.ix.length/3,growth:W.i.length/3,gem:gem.i.length/3,blocks:M.blocks,ms:Math.round((FILM.real?.()||0)-t0)}};
 // ---------- a waterfall in strands, and the mist it goes up in
 const fall=o=>{const g=new T.Group();g.name='isle fall';g.position.set(...o.pos);seed=77;const P=new Pile();for(const [x0,z0,w0,x1,z1,w1,ph]of o.strands){const n=48,m=6;for(let i=0;i<=n;i++){const t=i/n,k=pow(t,.8),y=-o.len*t,out=o.out*(1-exp(-t*9)),w=mix(w0,w1,k),cx=mix(x0,x1,k)+.5*sin(t*7+ph),cz=mix(z0,z1,k)+out;for(let j=0;j<=m;j++){const e=j/m*2-1;P.v([cx+e*w*.5,y,cz-.25*w*e*e],nrm([e*.8,.1,1]),e*w*.5+ph*7,t,[ph*.37,j/m],0,0)}if(i)for(let j=0;j<m;j++){const a=(P.p.length/3)-(m+1)*2+j;P.i.push(a,a+1,a+m+2,a,a+m+2,a+m+1)}}}
  const f=new T.Mesh(P.geo(),make('fall',FALL,{kLen:{value:o.len},kSp:{value:1}},{set:Object.assign({depthWrite:false},blend)}));f.frustumCulled=false;f.renderOrder=3;g.add(f);const f0=new T.Mesh(f.geometry,make('fall mark','#define MARK\n'+FALL,{kLen:{value:o.len},kSp:{value:1}},{set:{transparent:true,depthWrite:true,blending:T.CustomBlending,blendSrc:T.ZeroFactor,blendDst:T.OneFactor,blendSrcAlpha:T.OneFactor,blendDstAlpha:T.ZeroFactor}}));f0.frustumCulled=false;f0.renderOrder=2;g.add(f0);
  if(!o.puffs?.length){A.scene.add(g);all.push(g);return 'fall'}const p=[],c=[],l=[],ix=[];for(let i=0;i<o.puffs.length;i++){const [x,y,z,r,al]=o.puffs[i];for(const [a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]]){p.push(x,y,z);c.push(a,b,r);l.push(h1(i+5),al)}const k=i*4;ix.push(k,k+1,k+2,k,k+2,k+3)}
  const G=new T.BufferGeometry();G.setAttribute('position',new T.Float32BufferAttribute(p,3));G.setAttribute('aC',new T.Float32BufferAttribute(c,3));G.setAttribute('aL',new T.Float32BufferAttribute(l,2));G.setIndex(ix);
  const m=new T.Mesh(G,make('mist',MIST,{},{set:Object.assign({depthWrite:false},blend),vert:`#include <common>
#include <logdepthbuf_pars_vertex>
   attribute vec3 aC;attribute vec2 aL;varying vec3 vP,vN;varying vec2 vU,vL,vK;uniform float uTime;void main(){vec4 q=modelViewMatrix*vec4(position+vec3(.5*sin(uTime*.5+aL.x*20.),.35*sin(uTime*.7+aL.x*9.),0.),1.);q.xy+=aC.xy*aC.z*(1.+.04*sin(uTime*.6+aL.x*40.));vP=position;vN=vec3(0.,0.,1.);vU=aC.xy*.5+.5;vL=aL;vK=vec2(0.);gl_Position=projectionMatrix*q;
#include <logdepthbuf_vertex>
   }`}));m.frustumCulled=false;m.renderOrder=5;g.add(m);g.userData.eye=null;A.scene.add(g);all.push(g);return 'fall'};
 // before every picture; every island measures from its own middle, so the eye is set just before each mesh is drawn
 const at=s=>{U.uTime.value=s;U.cNoi.value=FILM.U.cNoi.value;U.kSun.value.copy(A.sunDir)};
 // the stone is laid down once as bare depth, so that every pixel of it is painted only once (half the time)
 const hook=()=>{for(const g of all)for(const e of [...g.children])if(e.userData.kind==='stone'&&!e.userData.first){e.userData.first=1;const m=new T.ShaderMaterial({name:'isle first',uniforms:{uTime:U.uTime},vertexShader:VERT,fragmentShader:'void main(){gl_FragColor=vec4(0.);}',colorWrite:false}),f=new T.Mesh(e.geometry,m);f.frustumCulled=false;f.renderOrder=-5;g.add(f)}
  for(const g of all)g.traverse(o=>{if(o.isMesh){const w=V();o.material.uniforms.kEye={value:w};o.onBeforeRender=(r,s,c)=>{w.setFromMatrixPosition(c.matrixWorld).sub(g.position)}}})};
 const hide=re=>{A.scene.traverse(o=>{if(o.isMesh&&re.test(o.name||'')&&!o.userData.isleOff){o.userData.isleOff=1;Object.defineProperty(o,'visible',{get:()=>false,set(){},configurable:true})}})};
 const cut=(re,y0)=>A.scene.traverse(o=>{if(!o.isMesh||o.userData.isleCut||!re.test(o.name||''))return;o.userData.isleCut=1;const p=o.geometry.attributes.position,a=p.array;for(let i=0;i+8<a.length;i+=9)if(a[i+1]<y0&&a[i+4]<y0&&a[i+7]<y0)a.fill(0,i,i+9);p.needsUpdate=true});
 // keep: the finished stone, plants and crystals as plain numbers; the key says for which wishes, which sun and which way of carving they were made
 const hash=t=>{let h=2166136261;for(let i=0;i<t.length;i++)h=Math.imul(h^t.charCodeAt(i),16777619);return (h>>>0).toString(36)},key=L=>hash(JSON.stringify(L)+A.sunDir.toArray().map(x=>x.toFixed(4))+[field,net,lightAt,isle,Pile,grad].map(String).join());
 let kept=null;const pack=L=>{const H=[],B=[];let at=0;for(const g of all){if(!g.userData.isle)continue;const I={...g.userData.isle,meshes:[]};for(const e of g.children){if(!e.userData.kind)continue;const M={kind:e.userData.kind,a:{}};for(const [k,v]of Object.entries({...e.geometry.attributes,index:e.geometry.index})){M.a[k]=[at,v.array.length,v.itemSize,k==='index'?1:0];B.push(k==='index'?new Uint32Array(v.array):v.array);at+=v.array.length*4}I.meshes.push(M)}H.push(I)}const h=new TextEncoder().encode(JSON.stringify({key:key(L),H}).padEnd(65536)),u=new Uint8Array(65536+at);u.set(h);let o=65536;for(const a of B){u.set(new Uint8Array(a.buffer,a.byteOffset,a.length*4),o);o+=a.length*4}kept=u;return u.length};
 const part=(i,n)=>{const u=kept.subarray(i,i+n);let s='';for(let k=0;k<u.length;k+=32768)s+=String.fromCharCode.apply(null,u.subarray(k,k+32768));return btoa(s)};
 const read=async(L,file)=>{let b;try{b=await(await fetch(file)).arrayBuffer()}catch(e){return null}if(b.byteLength<65536)return null;const J=JSON.parse(new TextDecoder().decode(new Uint8Array(b,0,65536)));if(J.key!==key(L))return null;const r=[];for(const I of J.H){const g=new T.Group();g.name='isle '+I.name;g.position.set(...I.pos);const Q={kQ:{value:I.q},gA:{value:I.gA.map(v=>V4(...v))}};for(const M of I.meshes){const G=new T.BufferGeometry();for(const [k,[at,n,s,x]]of Object.entries(M.a)){if(x)G.setIndex(new T.BufferAttribute(new Uint32Array(b,65536+at,n),1));else G.setAttribute(k,new T.BufferAttribute(new Float32Array(b,65536+at,n),s))}g.add(skin(G,M.kind,Q))}g.userData.isle=I;A.scene.add(g);all.push(g);r.push(I.name)}return r};
 return {cut,U,all,pack,part,key,async build(L,file){nd=FILM.U.cNoi.value.image.data;let r=file&&await read(L,file);if(r)r=['read '+r.join()];else r=L.map(isle);window.ISLES=L;hook();return r},fall(o){const r=fall(o);hook();return r},at,hide,field};
})();
