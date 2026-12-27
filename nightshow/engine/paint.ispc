// one colour per dot.  sky, still water over salt, paper lanterns, the truck's skin, the development of the picture
typedef float<2> f2; typedef float<3> f3; typedef float<4> f4;

static inline float dot(f3 a,f3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline float len(f3 a){return sqrt(dot(a,a));}
static inline f3 norm(f3 a){return a*rsqrt(dot(a,a)+1e-20f);}
static inline f3 v3(float x,float y,float z){f3 o={x,y,z};return o;}
static inline float sat(float x){return clamp(x,0.f,1.f);}
static inline float mix(float a,float b,float t){return a+(b-a)*t;}
static inline f3 mix3(f3 a,f3 b,float t){return a+(b-a)*t;}
static inline float frac_(float x){return x-floor(x);}
static inline float ss(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
static inline float ex(float x){return exp(x);}
struct Cam{float px,py,pz,rx,ry,rz,ux,uy,uz,fx,fy,fz,f,cx,cy;};
static inline f3 ray(const uniform Cam &c,float x,float y){float a=(x-c.cx)/c.f,b=(c.cy-y)/c.f;f3 d={c.fx+a*c.rx+b*c.ux,c.fy+a*c.ry+b*c.uy,c.fz+a*c.rz+b*c.uz};return norm(d);}
// ---------- the sky: picture all round, 4 half floats, x = atan2(z,x)/2pi + turn, y = sqrt(height/90)
struct Sky{const uniform float*uniform p;int w,h;float turn,gain;};
static inline f3 skyat(const uniform Sky &S,f3 d){
  float e=asin(clamp(d.y,0.f,1.f))*.63661977f;float u=atan2(d.z,d.x)*.1591549431f+S.turn;u-=floor(u);float x=u*S.w-.5f,y=sqrt(e)*S.h-.5f;y=clamp(y,0.f,(float)(S.h-1.001f));
  int xi=(int)floor(x),yi=(int)y;float fx=x-xi,fy=y-yi;int x0=xi<0?xi+S.w:xi,x1=xi+1>=S.w?xi+1-S.w:xi+1;
  #pragma ignore warning(perf)
  int a=(yi*S.w+x0)*3,b=(yi*S.w+x1)*3,c=a+S.w*3,e2=b+S.w*3;f3 o;
  #pragma ignore warning(perf)
  o.x=mix(mix(S.p[a],S.p[b],fx),mix(S.p[c],S.p[e2],fx),fy);
  #pragma ignore warning(perf)
  o.y=mix(mix(S.p[a+1],S.p[b+1],fx),mix(S.p[c+1],S.p[e2+1],fx),fy);
  #pragma ignore warning(perf)
  o.z=mix(mix(S.p[a+2],S.p[b+2],fx),mix(S.p[c+2],S.p[e2+2],fx),fy);
  return o*S.gain;}
export void sky_fill(uniform float out[],uniform int W,uniform int H,const uniform Cam &c,const uniform Sky &S,uniform int y0,uniform int y1,uniform int under){
  for(uniform int y=y0;y<y1;y++)foreach(x=0...W){f3 d=ray(c,x+.5f,y+.5f);bool use=under?d.y<.03f:d.y>-.01f;f3 o={0,0,0};cif(use){d.y=abs(d.y);o=skyat(S,d);}
    int i=(y*W+x)*3;
    #pragma ignore warning(perf)
    out[i]=o.x;
    #pragma ignore warning(perf)
    out[i+1]=o.y;
    #pragma ignore warning(perf)
    out[i+2]=o.z;}}
// ---------- a paper lantern.  its own space: y 0 (rim) to 1 (top), everything in heights of the lantern
struct Lan{float x,y,z;float m[9];     // place of the rim's middle; rows of m: its own axes in the world
  float size,fire,flick,seed;float tr,tg,tb;float dark;   // dark: how black the paper is when nothing burns
  float side;                         // +1: only what stands above the water, -1: only below, 0: all
  float ar,ag,ab,br,bg,bb;            // light from above, from below
  float wet,moonk,fade;};
static inline float prof(float y){float a=.265f+.095f*sin(1.5707963f*min(y/.60f,1.f));float t=sat((y-.60f)/.40f);float q=t*t;return a*sqrt(max(0.f,1-q*t*sqrt(t+1e-6f)*(1.f))) ;}
static inline float radius(float y,float c4){return prof(y)*(1.f+.030f*c4*ss(1.02f,.75f,y));}
static inline f4 tex4(const uniform float*uniform T,uniform int n,float u,float v){ // repeats
  u=(u-floor(u))*n;v=(v-floor(v))*n;int x=min((int)u,n-1),y=min((int)v,n-1);float a=u-x,b=v-y;int x1=x+1>=n?0:x+1,y1=y+1>=n?0:y+1;int i=(y*n+x)*4,j=(y*n+x1)*4,k=(y1*n+x)*4,l=(y1*n+x1)*4;f4 o;
  #pragma ignore warning(perf)
  o.x=mix(mix(T[i],T[j],a),mix(T[k],T[l],a),b);
  #pragma ignore warning(perf)
  o.y=mix(mix(T[i+1],T[j+1],a),mix(T[k+1],T[l+1],a),b);
  #pragma ignore warning(perf)
  o.z=mix(mix(T[i+2],T[j+2],a),mix(T[k+2],T[l+2],a),b);
  #pragma ignore warning(perf)
  o.w=mix(mix(T[i+3],T[j+3],a),mix(T[k+3],T[l+3],a),b);return o;}
static inline float dec(const uniform unsigned int8*uniform D,uniform int n,float u,float v){
  float x=clamp(u*n-.5f,0.f,n-1.01f),y=clamp(v*n-.5f,0.f,n-1.01f);int xi=(int)x,yi=(int)y;float a=x-xi,b=y-yi;int i=yi*n+xi;
  #pragma ignore warning(perf)
  float p=mix(mix((float)D[i],(float)D[i+1],a),mix((float)D[i+n],(float)D[i+n+1],a),b);return p*(1.f/127.5f);}
// rgba for a rectangle of dots; step = how many picture dots one of ours is
export void lantern(uniform float out[],uniform int w,uniform int h,uniform float X0,uniform float Y0,uniform float step,uniform int n,const uniform Cam &c,const uniform Lan &L,
    const uniform float*uniform paper,uniform int pn,const uniform unsigned int8*uniform D,uniform int dn){
  uniform float ox=c.px-L.x,oy=c.py-L.y,oz=c.pz-L.z,is=1.f/L.size;uniform f3 O={(L.m[0]*ox+L.m[1]*oy+L.m[2]*oz)*is,(L.m[3]*ox+L.m[4]*oy+L.m[5]*oz)*is,(L.m[6]*ox+L.m[7]*oy+L.m[8]*oz)*is};
  uniform float wn=1.f/(n*n);
  for(uniform int j=0;j<h;j++)foreach(i=0...w){f3 col={0,0,0};float al=0;
    for(uniform int s=0;s<n*n;s++){uniform float jx=((s%n)+.5f)/n,jy=((s/n)+.5f)/n;if(n>1){uniform float t=jx;jx=jx+(jy-.5f)*.45f/n;jy=jy-(t-.5f)*.45f/n;}
      f3 wd=ray(c,X0+(i+jx)*step,Y0+(j+jy)*step);f3 d={L.m[0]*wd.x+L.m[1]*wd.y+L.m[2]*wd.z,L.m[3]*wd.x+L.m[4]*wd.y+L.m[5]*wd.z,L.m[6]*wd.x+L.m[7]*wd.y+L.m[8]*wd.z};
      // cylinder and slab round it
      float A=d.x*d.x+d.z*d.z+1e-9f,B=O.x*d.x+O.z*d.z,C=O.x*O.x+O.z*O.z-.1521f;float q=B*B-A*C;if(q<=0)continue;q=sqrt(q);float t0=(-B-q)/A,t1=(-B+q)/A;float iy=1.f/(abs(d.y)<1e-6f?1e-6f:d.y);float ya=-O.y*iy,yb=(1.f-O.y)*iy;
      t0=max(t0,min(ya,yb));t1=min(t1,max(ya,yb));t0=max(t0,.02f);if(t1<=t0)continue;
      f3 p=O+d*t0;float r=sqrt(p.x*p.x+p.z*p.z);bool ins=(p.y<.004f)&&(r<.262f);float t=t0,sg=ins?-1.f:1.f;bool hit=false;
      for(uniform int k=0;k<22;k++){p=O+d*t;float r2=p.x*p.x+p.z*p.z+1e-9f;r=sqrt(r2);float cc=(p.x*p.x-p.z*p.z)/r2;float c4=2*cc*cc-1;float f=(r-radius(p.y,c4))*sg;if(f<.0011f){hit=true;break;}t+=max(f*.74f,.0008f);if(t>t1)break;}
      // the flame, wherever the look passes close to it
      f3 fl0={0,.045f,0};float fh=.115f*(.85f+.3f*L.flick);float yy=clamp(-(dot(O,d)-0.f),0.f,1e6f);
      // closest approach between the look and the wick's line
      float bb=d.y,oyy=O.y;float dn2=1.f-bb*bb;float od=dot(O,d);float sc=(dn2>1e-5f)?clamp((oyy-bb*od)/dn2,.03f,.05f+fh):.06f;float tc=bb*sc-od;f3 pc=O+d*tc;float dx=pc.x,dy=pc.y-sc,dz=pc.z;float fd=sqrt(dx*dx+dy*dy+dz*dz);
      if(!hit)continue;
      float wy=L.y+L.size*(L.m[1]*p.x+L.m[4]*p.y+L.m[7]*p.z);if(L.side>.5f&&wy<0)continue;if(L.side<-.5f&&wy>0)continue;
      // the skin
      float phi=atan2(p.z,p.x),rp=max(r,.02f);float c4=cos(4*phi);float e=.004f;float slope=(prof(min(p.y+e,.999f))-prof(p.y-e))/(2*e);slope=clamp(slope,-6.f,2.f);f3 N={p.x/rp,-slope,p.z/rp};N=norm(N);
      f4 P=tex4(paper,pn,phi*.1591549f*1.9f+L.seed,p.y*.85f+L.seed*3.7f);f4 P2=tex4(paper,pn,phi*.1591549f*6.f+L.seed*1.7f,p.y*2.7f);
      f3 T1={-p.z/rp,0,p.x/rp};float crump=.11f;f3 Nb=N+T1*(P.y*crump)+v3(0,1,0)*(P.z*crump);Nb=norm(Nb);
      float thin=max(.25f,P.x*.55f+P2.x*.45f);
      // seams, hoops
      float a4=phi*.63661977f;float se=abs(a4-floor(a4)-.5f)*2.f*rp*.785f;thin*=1-.42f*ss(.012f,.006f,se);thin*=1-.24f*ss(.0045f,.002f,abs(p.y-.60f));
      float rim=ss(.026f,.020f,p.y);
      // the painted moon, on two sides
      float pf=phi*.31830989f;pf=pf-floor(pf);float u=(.5f-pf)*PI*.352f/.56f+.5f,v=(.875f-p.y)/.56f;float ink=1;
      if(D!=NULL&&u>.002f&&u<.998f&&v>.002f&&v<.998f){ink=dec(D,dn,u,v);ink=mix(1.f,ink,L.moonk);}
      if(ins)ink=mix(1.f,ink,.5f);
      // light of the fire on the inside of the paper
      f3 lp={p.x,p.y-.085f,p.z};float d2=dot(lp,lp);f3 ld=lp*rsqrt(d2);float ct=abs(dot(ld,Nb));float near=(.25f+.75f*ct)/(d2+.030f);
      float body=near*.034f+.155f*ex(-p.y*2.0f)+.030f;
      // the fire itself, blurred by the paper
      float gl=ex(-fd*fd/(.0040f))*1.1f+ex(-fd/.060f)*.55f;
      float bright=(body*(1+1.05f*(dot(ld,Nb)-dot(ld,N))+.10f*P.y)+(ins?0.f:gl*.55f))*thin*L.fire*(.92f+.16f*L.flick)*.62f;
      // deeper paper is redder: hue follows how much gets through
      float k=sat(bright*1.25f);f3 deep={1.f,.170f,.014f},mid={1.f,.350f,.055f},hot={1.f,.66f,.27f};f3 hue=k<.5f?mix3(deep,mid,k*2):mix3(mid,hot,k*2-1);
      f3 tint={L.tr,L.tg,L.tb};float lit=max(ink-1.f,0.f);f3 white={1.f,.90f,.74f};hue=hue*tint;hue=mix3(hue,white,sat(lit*1.05f)*.62f);float shade=ink<1.f?pow(max(ink,.02f),1.25f):1.f+lit*1.75f;f3 o=hue*(bright*shade);
      if(ink<1.f){o.z+=bright*(1-ink)*.05f;o.y+=bright*(1-ink)*.012f;}
      if(ins)o=o*2.1f;
      // light from outside on the paper
      f3 Nw={L.m[0]*Nb.x+L.m[3]*Nb.y+L.m[6]*Nb.z,L.m[1]*Nb.x+L.m[4]*Nb.y+L.m[7]*Nb.z,L.m[2]*Nb.x+L.m[5]*Nb.y+L.m[8]*Nb.z};float hu=.5f+.5f*Nw.y;float ab=(.40f+.10f*P.w)*min(ink,1.15f)*(1-.35f*L.wet);
      f3 amb={mix(L.br,L.ar,hu),mix(L.bg,L.ag,hu),mix(L.bb,L.ab,hu)};o=o+amb*(ab*(ins?.5f:1.f));
      float ndv=abs(dot(N,d));if(!ins&&L.wet>0){float F=.04f+.5f*pow(1-ndv,4.f);o=o+amb*(F*L.wet*2.2f);}
      if(!ins)o=o*(1+.35f*pow(1-ndv,3.f)*0.f)*(.80f+.20f*sqrt(ndv));      // at a slant there is more paper to get through
      if(rim>0){f3 bam={.10f,.055f,.022f};f3 q2=amb*.4f+bam*(L.fire*(ins?1.6f:.5f));o=mix3(o,q2,rim);}
      // the open flame, seen through the mouth
      if(ins){float ty=sat((sc-.03f)/fh);float fr=.030f*(1-ty*ty*.9f)*(.6f+.8f*sqrt(ty+.05f));float core=ex(-min(pow(max(fd/max(fr,.004f),.001f),2.2f),40.f));f3 fc={1.f,.70f,.34f};o=o+fc*(core*7.f*L.fire)+v3(1.f,.45f,.12f)*(ex(-fd/.05f)*.9f*L.fire);
        float ty2=(.028f-O.y)*iy;f3 pw=O+d*ty2;float rw=sqrt(pw.x*pw.x+pw.z*pw.z);if(ty2>t0&&ty2<t){float wire=max(ss(.004f,.002f,abs(pw.x)),ss(.004f,.002f,abs(pw.z)));wire=max(wire,ss(.044f,.040f,rw));if(rw<.262f)o=o*(1-.85f*wire);}}
      col=col+o;al+=1;}
    f4 v={col.x*wn*L.fade,col.y*wn*L.fade,col.z*wn*L.fade,al*wn*L.fade};int q=(j*w+i)*4;
    #pragma ignore warning(perf)
    out[q]=v.x;
    #pragma ignore warning(perf)
    out[q+1]=v.y;
    #pragma ignore warning(perf)
    out[q+2]=v.z;
    #pragma ignore warning(perf)
    out[q+3]=v.w;}}
// ---------- light of all lanterns on points of the ground (flat list of points x,z): r g b and the direction it comes from
export void ground_light(const uniform float xs[],const uniform float zs[],uniform int n,uniform float out[],const uniform float L[],uniform int m){ // L: x y z r g b (power)
  foreach(i=0...n){float X=xs[i],Z=zs[i];f3 e={0,0,0};float lx=0,lz=0,lw=0;for(uniform int k=0;k<m;k++){uniform const float*uniform q=L+k*6;float dx=q[0]-X,dz=q[2]-Z;uniform float y=max(q[1],.05f)+.10f;float d2=dx*dx+dz*dz+y*y;float id=rsqrt(d2);float w=y*id*id*id;e.x+=q[3]*w;e.y+=q[4]*w;e.z+=q[5]*w;float u=w*q[4];lx+=dx*id*u;lz+=dz*id*u;lw+=u;}
    lw=1.f/(lw+1e-9f);out[i]=e.x;out[i+n]=e.y;out[i+2*n]=e.z;out[i+3*n]=lx*lw;out[i+4*n]=lz*lw;}}
// ---------- the water: two centimetres over salt
struct Wat{float x0,z0,size;int n;float amp;   // the moving patch: corner, side, dots; amp of the breath of wind
  float t,r0,floor,ax,ay,az;float caus,haze,hr,hg,hb;float tx,tz,tc,ts,shade,rough;};  // tx.. the truck, for the shadow under it
static inline f3 grid(const uniform float*uniform G,uniform int n,float u,float v){float x=clamp(u*n-.5f,0.f,n-1.01f),y=clamp(v*n-.5f,0.f,n-1.01f);int xi=(int)x,yi=(int)y;float a=x-xi,b=y-yi;int i=(yi*n+xi)*3,j=i+3,k=i+n*3,l=k+3;f3 o;
  #pragma ignore warning(perf)
  o.x=mix(mix(G[i],G[j],a),mix(G[k],G[l],a),b);
  #pragma ignore warning(perf)
  o.y=mix(mix(G[i+1],G[j+1],a),mix(G[k+1],G[l+1],a),b);
  #pragma ignore warning(perf)
  o.z=mix(mix(G[i+2],G[j+2],a),mix(G[k+2],G[l+2],a),b);return o;}
static inline f3 samp3(const uniform float*uniform U,uniform int W,uniform int H,float x,float y){x=clamp(x-.5f,0.f,W-1.01f);y=clamp(y-.5f,0.f,H-1.01f);int xi=(int)x,yi=(int)y;float a=x-xi,b=y-yi;int i=(yi*W+xi)*3,j=i+3,k=i+W*3,l=k+3;f3 o;
  #pragma ignore warning(perf)
  o.x=mix(mix(U[i],U[j],a),mix(U[k],U[l],a),b);
  #pragma ignore warning(perf)
  o.y=mix(mix(U[i+1],U[j+1],a),mix(U[k+1],U[l+1],a),b);
  #pragma ignore warning(perf)
  o.z=mix(mix(U[i+2],U[j+2],a),mix(U[k+2],U[l+2],a),b);return o;}
export void water(uniform float out[],uniform int W,uniform int H,uniform int y0,uniform int y1,const uniform Cam &c,const uniform Wat &w,
    const uniform float*uniform U,const uniform float*uniform UD,uniform int UW,uniform int UH,uniform int mx,uniform int my,    // the world below, with a margin
    const uniform float*uniform const uniform G[],uniform int levels,const uniform float*uniform const uniform salt[],uniform int sn,uniform int slev,
    const uniform float*uniform E,uniform int EW,uniform int EH,uniform float estep){
  for(uniform int y=y0;y<y1;y++)foreach(x=0...W){f3 d=ray(c,x+.5f,y+.5f);if(d.y>=-1e-4f)continue;float t=c.py/-d.y;f3 P={c.px+d.x*t,0,c.pz+d.z*t};float cs=-d.y;
    float fp=t/c.f,fl=fp/max(cs,1e-3f);float fm=sqrt(fp*fl);
    // slopes: the patch that moves, and a breath of wind everywhere
    float gx=0,gz=0,lap=0,lost=0;float u=(P.x-w.x0)/w.size,v=(P.z-w.z0)/w.size;float ins=ss(0.f,.06f,u)*ss(1.f,.94f,u)*ss(0.f,.06f,v)*ss(1.f,.94f,v);
    if(ins>0){float lv=clamp((1.442695f*log(max(fm*w.n/w.size,1e-4f)))+.2f,0.f,levels-1.01f);int li=(int)lv;f3 a={0,0,0},b={0,0,0};for(uniform int q=0;q<levels;q++){if(li==q)a=grid(G[q],w.n>>q,u,v);if(li+1==q)b=grid(G[q],w.n>>q,u,v);}a=mix3(a,b,lv-li);gx=a.x*ins;gz=a.y*ins;lap=a.z*ins;}
    if(w.amp>0){static const uniform float kx[8]={3.1,-2.2,5.3,1.4,-7.7,9.6,12.9,-16.4},kz[8]={1.7,4.1,-3.6,7.9,5.2,-8.8,11.3,9.1};uniform float ph=0;for(uniform int q=0;q<8;q++){uniform float k=sqrt(kx[q]*kx[q]+kz[q]*kz[q]);float at=ex(-k*k*fl*fl*1.15f);lost+=w.amp*w.amp/k*(1-at*at)*.5f;float s=cos(kx[q]*P.x+kz[q]*P.z-sqrt(9.8f*k*.25f)*w.t+q*1.9f+1.3f*sin(.21f*P.x*kz[q]*.3f+.17f*P.z+q))*w.amp*at/sqrt(k);gx+=s*kx[q]/k;gz+=s*kz[q]/k;}}
    f3 N={-gx,1,-gz};N=norm(N);float nd=dot(N,d);f3 r=d-N*(2*nd);r.y=max(r.y,.002f);r=norm(r);
    // look the same way into the world below
    f3 D;D.x=r.x;D.y=-r.y;D.z=r.z;float sx=x+.5f+mx,sy=y+.5f+my;int ui=((int)sy*UW+(int)sx);
    #pragma ignore warning(perf)
    float far=max(UD[ui]-t,.02f);
    for(uniform int it=0;it<2;it++){f3 Q=P+D*far;f3 e={Q.x-c.px,Q.y-c.py,Q.z-c.pz};float zz=max(e.x*c.fx+e.y*c.fy+e.z*c.fz,.01f);sx=c.cx+c.f*(e.x*c.rx+e.y*c.ry+e.z*c.rz)/zz+mx;sy=c.cy-c.f*(e.x*c.ux+e.y*c.uy+e.z*c.uz)/zz+my;
      if(it==0){int a=clamp((int)sx,0,UW-1),b=clamp((int)sy,0,UH-1);
        #pragma ignore warning(perf)
        float f2_=max(UD[b*UW+a]-t,.02f);far=min(far,f2_)*.5f+f2_*.5f;}}
    f3 M=samp3(U,UW,UH,sx,sy);if(w.rough>0){float sg=w.rough*sqrt(sat(fl*2.2f+.15f));sg=sqrt(sg*sg+lost*.55f);float jt=frac_((x+.5f)*.7548777f+(y+.5f)*.5698403f)*.36f-.18f;f3 a={0,0,0};float wt=0;for(uniform int k=0;k<21;k++){float o=((uniform float)k-10.f+jt)*.24f;float g=ex(-.5f*o*o);f3 E1=D;E1.y=min(D.y+sg*o,-.0005f);E1=norm(E1);f3 Q=P+E1*far;f3 e={Q.x-c.px,Q.y-c.py,Q.z-c.pz};float zz=max(e.x*c.fx+e.y*c.fy+e.z*c.fz,.01f);float ax=c.cx+c.f*(e.x*c.rx+e.y*c.ry+e.z*c.rz)/zz+mx;float ay=c.cy-c.f*(e.x*c.ux+e.y*c.uy+e.z*c.uz)/zz+my;a=a+samp3(U,UW,UH,ax,ay)*g;wt+=g;}M=a*(1.f/wt);}float F=w.r0+(1-w.r0)*pow(1-sat(-nd),3.2f);
    // the salt under it
    f3 o=M*F;float fr=(1-F)*w.floor;
    if(fr>.001f){float su=(P.x-gx*.15f)/20.f,sv=(P.z-gz*.15f)/20.f;float lv=clamp((1.442695f*log(max(fm*sn/20.f,1e-4f))),0.f,slev-1.01f);int li=(int)lv;f4 a={0,0,0,0},b={0,0,0,0};for(uniform int q=0;q<slev;q++){if(li==q)a=tex4(salt[q],sn>>q,su,sv);if(li+1==q)b=tex4(salt[q],sn>>q,su,sv);}float m=lv-li;a=a+(b-a)*m;
      float ex_=clamp((x+.5f)/estep-.5f,0.f,EW-1.01f),ey=clamp((y+.5f)/estep-.5f,0.f,EH-1.01f);int xi=(int)ex_,yi=(int)ey;float fa=ex_-xi,fb=ey-yi;uniform int n=EW*EH;int i=yi*EW+xi;float g[5];for(uniform int q=0;q<5;q++){
        #pragma ignore warning(perf)
        g[q]=mix(mix(E[i+q*n],E[i+1+q*n],fa),mix(E[i+EW+q*n],E[i+EW+1+q*n],fa),fb);}
      float rel=max(.12f,1-1.25f*(a.y*g[3]+a.z*g[4]));float cau=clamp(1-lap*w.caus,.35f,3.2f);
      float bx=(P.x-w.tx)*w.tc+(P.z-w.tz)*w.ts,bz=-(P.x-w.tx)*w.ts+(P.z-w.tz)*w.tc;float qx=max(abs(bx)-1.9f,0.f)/.8f,qz=max(abs(bz)-.75f,0.f)/.6f;float sh=1-w.shade*ex(-(qx*qx+qz*qz));
      o.x+=fr*a.x*(g[0]*rel*cau+w.ax)*sh;o.y+=fr*a.x*.94f*(g[1]*rel*cau+w.ay)*sh;o.z+=fr*a.x*.86f*(g[2]*rel*cau+w.az)*sh;}
    // a little breath over the water, far away
    float hz=(1-ex(-t*w.haze))*ex(-cs*30.f)*0.f;o.x=mix(o.x,w.hr,hz);o.y=mix(o.y,w.hg,hz);o.z=mix(o.z,w.hb,hz);
    int i=(y*W+x)*3;
    #pragma ignore warning(perf)
    out[i]=o.x;
    #pragma ignore warning(perf)
    out[i+1]=o.y;
    #pragma ignore warning(perf)
    out[i+2]=o.z;}}
// ---------- the truck's skin.  G: per dot N(3) P(3) albedo(3) ao, mat; props per material: metal rough clear clearR emr emg emb spec
export void skin(uniform float out[],const uniform float G[],uniform int n,const uniform int mat[],const uniform float props[],const uniform Cam &c,const uniform Sky &S,const uniform Sky &S2,const uniform Sky &S3,const uniform float L[],uniform int m,const uniform float sh[],uniform float under,uniform float mirror){
  foreach(i=0...n){int id=mat[i];if(id<0)continue;
    #pragma ignore warning(perf)
    f3 N={G[i*10],G[i*10+1],G[i*10+2]},P={G[i*10+3],G[i*10+4],G[i*10+5]},al={G[i*10+6],G[i*10+7],G[i*10+8]};
    #pragma ignore warning(perf)
    float ao=G[i*10+9];
    #pragma ignore warning(perf)
    float metal=props[id*8],rough=props[id*8+1],clr=props[id*8+2],cr=props[id*8+3],er=props[id*8+4],eg=props[id*8+5],eb=props[id*8+6],spec=props[id*8+7];
    // everything is lit in the world above; the copy under the water is only looked at from below
    f3 V={P.x-c.px,P.y-under*c.py,P.z-c.pz};V=norm(V);float nv=-dot(N,V);if(nv<0){N=N*-1.f;nv=-nv;}
    f3 r=V+N*(2*nv);float low=r.y<0?1.f:0.f;f3 R=r;R.y=abs(R.y);
    f3 dif={0,0,0},sp={0,0,0},cc={0,0,0};float k1=1.f/(rough*rough*rough*rough*.5f+.0025f),k2=1.f/(cr*cr*cr*cr*.5f+.0006f);
    for(uniform int q=0;q<m;q++){uniform const float*uniform l=L+q*6;f3 e={l[0]-P.x,l[1]+.35f-P.y,l[2]-P.z};float d2=dot(e,e)+.12f;float id2=1.f/d2;e=e*sqrt(id2);float nl=dot(N,e);float w=(max(nl,0.f)*.85f+.15f*max(nl*.5f+.5f,0.f))*id2;dif.x+=w*l[3];dif.y+=w*l[4];dif.z+=w*l[5];
      f3 e2={l[0]-P.x,(low>.5f?l[1]+.35f+P.y:l[1]+.35f-P.y),l[2]-P.z};float d3=dot(e2,e2)+.12f;float i3=1.f/d3;e2=e2*sqrt(i3);float cd=1-dot(R,e2);float ang=.10f*i3;float a1=1.f/(1.f/k1+ang),a2=1.f/(1.f/k2+ang);float x1=ex(-min(cd*a1,60.f))*a1*i3,x2=ex(-min(cd*a2,60.f))*a2*i3;sp.x+=x1*l[3];sp.y+=x1*l[4];sp.z+=x1*l[5];cc.x+=x2*l[3];cc.y+=x2*l[4];cc.z+=x2*l[5];}
    float lk=low>.5f?mirror:1.f;
    f3 ir={sh[0]+sh[3]*N.y+sh[6]*N.x+sh[9]*N.z,sh[1]+sh[4]*N.y+sh[7]*N.x+sh[10]*N.z,sh[2]+sh[5]*N.y+sh[8]*N.x+sh[11]*N.z};ir.x=max(ir.x,0.f);ir.y=max(ir.y,0.f);ir.z=max(ir.z,0.f);
    f3 s1=skyat(S,R),s2=skyat(S2,R),s3=skyat(S3,R);float q1=sat(rough*2.5f);f3 es=q1<.5f?mix3(s1,s2,q1*2):mix3(s2,s3,q1*2-1);
    float F0=.04f*spec;float fz=pow(1-sat(nv),5.f);f3 f0={mix(F0,al.x,metal),mix(F0,al.y,metal),mix(F0,al.z,metal)};f3 fr=f0+(1-f0)*(fz*(1-rough)*(1-rough));float so=sat(ao*1.3f);
    f3 o=al*(1-metal)*(dif*(.32f*ao)+ir*ao)+fr*(es+sp*.16f)*(lk*so);float cf=clr*(.04f+.96f*fz);o=o*(1-cf)+(s1+cc*.16f)*(cf*lk*so);
    o.x+=er;o.y+=eg;o.z+=eb;out[i*3]=o.x;out[i*3+1]=o.y;out[i*3+2]=o.z;}}
// ---------- developing: light to a picture
static inline float film(float x){x=max(x,0.f);return (x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);}
static inline unsigned int hash(unsigned int x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
export void develop(const uniform float src[],uniform int W,uniform int H,uniform int y0,uniform int y1,const uniform float*uniform B,uniform int BW,uniform int BH,uniform unsigned int8 out[],uniform float ex_,uniform float glow,uniform float vig,uniform float grain,uniform unsigned int seed,uniform float fade,uniform float satu,uniform float lift){
  uniform float sx=(uniform float)BW/W,sy=(uniform float)BH/H;
  for(uniform int y=y0;y<y1;y++)foreach(x=0...W){int i=(y*W+x)*3;f3 c;
    #pragma ignore warning(perf)
    c.x=src[i];
    #pragma ignore warning(perf)
    c.y=src[i+1];
    #pragma ignore warning(perf)
    c.z=src[i+2];
    f3 b=samp3(B,BW,BH,(x+.5f)*sx,(y+.5f)*sy);c=c*(1-glow*.35f)+b*glow;float u=(x+.5f)/W-.5f,v=((y+.5f)/H-.5f)*.72f;float r2=u*u+v*v;c=c*(ex_*(1-vig*ss(.02f,.40f,r2)));
    float l=dot(c,v3(.25f,.65f,.10f));c=mix3(v3(1,1,1)*l,c,satu);
    // bright colours go towards white the way film does it
    f3 o={film(c.x*.98f+.012f*c.y+l*.012f),film(c.y*.965f+.030f*c.x+l*.010f),film(c.z*.955f+.020f*c.x+.020f*c.y+l*.012f)};
    o.x=sat(o.x);o.y=sat(o.y);o.z=sat(o.z);float lu=.3f*o.x+.6f*o.y+.1f*o.z;
    unsigned int h1=hash((unsigned int)i+seed*7919u),h2=hash(h1),h3=hash(h2);float g1=((h1&0xffff)+(h1>>16))*(1.f/65535.f)-1.f,g2=((h2&0xffff)+(h2>>16))*(1.f/65535.f)-1.f,g3=((h3&0xffff)+(h3>>16))*(1.f/65535.f)-1.f;float ga=grain*(.35f+1.3f*sqrt(lu)*(1-lu*.8f));
    f3 p={pow(o.x+lift*(1-o.x),.45454545f),pow(o.y+lift*(1-o.y),.45454545f),pow(o.z+lift*(1-o.z),.45454545f)};p=p*fade;
    int R=clamp((int)(p.x*255.f+(g1*.8f+g2*.2f)*ga+g1*.5f+.5f),0,255),Gg=clamp((int)(p.y*255.f+(g1*.8f+g2*.2f)*ga+g2*.5f+.5f),0,255),Bb=clamp((int)(p.z*255.f+(g1*.8f+g3*.2f)*ga+g3*.5f+.5f),0,255);
    #pragma ignore warning(perf)
    out[i]=(unsigned int8)R;
    #pragma ignore warning(perf)
    out[i+1]=(unsigned int8)Gg;
    #pragma ignore warning(perf)
    out[i+2]=(unsigned int8)Bb;}}

// ---------- the whale: a wet animal with the night inside.  G per dot: N P along round kind
static inline float h1(int a,int b){unsigned int x=hash((unsigned int)a*73856093u^(unsigned int)b*19349663u);return (x&0xffffff)*(1.f/16777216.f);}
static inline float vn(float x,float y){float ix=floor(x),iy=floor(y);float a=x-ix;float b=y-iy;a=a*a*(3-2*a);b=b*b*(3-2*b);int i=(int)ix;int j=(int)iy;return mix(mix(h1(i,j),h1(i+1,j),a),mix(h1(i,j+1),h1(i+1,j+1),a),b);}
export void whaleskin(uniform float out[],const uniform float G[],uniform int n,const uniform int mat[],const uniform Cam &c,const uniform Sky &S,const uniform Sky &S2,const uniform float L[],uniform int m,const uniform float sh[],uniform float under,uniform float scale,uniform float glow,uniform float t,uniform float wave,uniform float lit,const uniform float hue[]){
  foreach(i=0...n){if(mat[i]<0)continue;
    #pragma ignore warning(perf)
    f3 N={G[i*9],G[i*9+1],G[i*9+2]};
    #pragma ignore warning(perf)
    f3 P={G[i*9+3],G[i*9+4],G[i*9+5]};
    #pragma ignore warning(perf)
    float s=G[i*9+6];
    #pragma ignore warning(perf)
    float th=G[i*9+7];
    #pragma ignore warning(perf)
    float kind=G[i*9+8];
    f3 V={P.x-c.px,P.y-under*c.py,P.z-c.pz};float dist=len(V);V=norm(V);float nv=-dot(N,V);if(nv<0){N=N*-1.f;nv=-nv;}
    f3 r=V+N*(2*nv);f3 R=r;R.y=abs(R.y);float low=r.y<0?.5f:1.f;
    bool body=kind<.5f;float belly=body?ss(1.75f,2.35f,abs(th)):(kind<1.5f?.75f*ss(.45f,.55f,th)+.15f:.25f);float px=dist/(c.f*scale);
    // the hide: slate on top, pale below, scars and grooves
    float g1=vn(s*2.1f+kind*17,th*3.1f);float g2=vn(s*9.f,th*13.f+kind*5);float pl=0;if(body){float w=cos(th*30.f);pl=belly*ss(7.5f,5.f,s)*ss(-4.7f,-3.9f,s)*w;}
    float alb=mix(.035f,.24f,belly)*(.72f+.40f*g1+.25f*g2)*(1+.35f*pl);f3 al={alb*.86f,alb*.95f,alb*1.12f};
    f3 dif={0,0,0};f3 sp={0,0,0};
    for(uniform int q=0;q<m;q++){uniform const float*uniform l=L+q*6;f3 e={l[0]-P.x,l[1]+.35f-P.y,l[2]-P.z};float d2=dot(e,e)+.3f;float id2=1.f/d2;e=e*sqrt(id2);float nl=dot(N,e);float w=max(nl*.8f+.2f,0.f)*id2;dif.x+=w*l[3];dif.y+=w*l[4];dif.z+=w*l[5];float cd=1-dot(R,e);float x1=ex(-min(cd*60.f,60.f))*60.f*id2;sp.x+=x1*l[3];sp.y+=x1*l[4];sp.z+=x1*l[5];}
    f3 ir={sh[0]+sh[3]*N.y,sh[1]+sh[4]*N.y,sh[2]+sh[5]*N.y};float fz=pow(max(1-sat(nv),.001f),4.f);f3 es=mix3(skyat(S2,R),skyat(S,R),.35f);
    f3 o=al*(dif*.32f*lit+ir*(1+1.2f*belly))+(es*low+sp*.05f*lit)*(.05f+.75f*fz);
    // the night inside: stars that sit in the hide, a milky way along the flank
    float u=s*1.25f;float v=(body?th*2.6f:th*3.4f)+kind*31;float dark=1-.55f*belly;f3 em={0,0,0};
    for(uniform int o_=0;o_<3;o_++){uniform float f_=o_==0?1.6f:o_==1?3.7f:8.2f;float x=u*f_+o_*7.3f;float y=v*f_+o_*3.1f;int a=(int)floor(x);int b=(int)floor(y);float k=h1(a+o_*131,b);float cx=a+.2f+.6f*h1(a,b+977);float cy=b+.2f+.6f*h1(a+313,b);float d2=((x-cx)*(x-cx)+(y-cy)*(y-cy))/(f_*f_);float rr=.010f+.017f*k*k*k*(o_==0?1.7f:1.f);float r2=rr*rr+px*px*.45f;float amp=ss(o_==0?.62f:.70f,1.f,k)*(o_==0?2.0f:o_==1?.85f:.45f)*rr*rr/r2;float tw=.65f+.35f*sin(t*(1.5f+3*k)+k*60);float e=amp*tw*ex(-d2/r2);float w=h1(a+71,b+5);em.x+=e*(.62f+.38f*w);em.y+=e*(.82f+.05f*w);em.z+=e*(1.05f-.35f*w);}
    float way=vn(u*.55f+3,v*.9f)*.55f+vn(u*1.6f,v*2.3f)*.30f+vn(u*4.1f,v*5.7f)*.15f;float bq=(abs(th)-1.25f)/.55f;float band=ex(-bq*bq);way=ss(.38f,.80f,way)*(body?band*.8f+.2f:.35f);em.x+=way*.085f*hue[0];em.y+=way*.085f*hue[1];em.z+=way*.085f*hue[2];
    // light that runs along her with the music, in the grooves and along the edges of the fins
    float rq=(s-wave)/1.1f;float run=ex(-min(rq*rq,60.f));float gr=body?belly*ss(7.5f,5.f,s)*ss(-4.8f,-3.6f,s)*pow(max(.5f-.5f*cos(th*30.f),.001f),6.f):ss(.80f,1.f,abs(th*2-1))*.8f;em.x+=gr*(.018f+.42f*run)*hue[3];em.y+=gr*(.018f+.42f*run)*hue[4];em.z+=gr*(.018f+.42f*run)*hue[5];
    float rim=pow(max(1-sat(nv),.001f),3.2f);em.x+=rim*(.13f+.4f*run)*hue[3];em.y+=rim*(.13f+.4f*run)*hue[4];em.z+=rim*(.13f+.4f*run)*hue[5];
    // her mouth is a harp: between the lips hang the strings his whale was built around
    float at=abs(th);if(body&&s<-1.32f&&at>1.5715f&&at<1.6177f){float v_=(at-1.5715f)/.0462f;float w=max(cos(s*(6.2831853f/.145f)),0.f);float st=pow(max(w,.001f),7.f);float sh_=.35f+.65f*ss(0.f,.25f,v_);float fl=.55f+.45f*sin(t*9+floor(s/.145f)*2.4f);float k_=st*(.20f+1.3f*run)*fl;o=o*(.10f+.25f*st);em.x=k_*1.f;em.y=k_*.70f;em.z=k_*.34f;o=o*sh_;dark=1;}
    // the eye
    if(body){float ds=(s+1.04f);float dt=abs(th)-1.356f;float e2=(ds*ds+dt*dt*2.2f);float ball=ss(.030f,.022f,e2);float gl_=ex(-((ds+.045f)*(ds+.045f)+(dt+.045f)*(dt+.045f)*2.2f)/.0005f);float iris=ex(-pow(max(abs(sqrt(e2)-.085f)/.030f,.001f),2.f));o=o*(1-.95f*ball);em=em*(1-ball*.97f);em.x+=gl_*1.5f+iris*.30f;em.y+=gl_*1.6f+iris*.19f;em.z+=gl_*1.8f+iris*.07f;}
    o=o+em*(glow*dark);out[i*3]=o.x;out[i*3+1]=o.y;out[i*3+2]=o.z;}}

// ---------- people: soft shapes grown together, in winter clothes.  R rows of 16: a(3) b(3) ra rb mat k zflat type . . . .   M rows of 8: rgb, cloth, sheen
static inline float wavy(float x){return sin(x);}
static inline float cloth(int kind,f3 p,float d){
  if(kind==1){float q=abs(sin(p.y*41.f+.35f*sin(p.x*9.f)));d-=.012f*sqrt(q+.001f)-.006f;d-=.0022f*sin(p.x*70.f+p.y*23.f)*sin(p.z*60.f);}                        // quilted
  else if(kind==2){float a=atan2(p.x,p.z);float lo=ss(1.25f,.80f,p.y);d-=.0065f*lo*sin(a*7.f+1.7f*sin(p.y*5.f));d-=.0030f*sin(p.y*38.f+p.x*21.f)*sin(p.x*30.f-p.y*9.f);}  // wool, falling in folds
  else if(kind==3){d-=.0045f*sin(p.x*150.f+2.f*sin(p.y*17.f))+.0040f*sin(p.x*61.f+3.f*sin(p.y*9.f+1.f));}                                                         // hair
  else if(kind==4){float a=atan2(p.x,p.z);d-=.0016f*abs(sin(a*24.f))+.0006f*sin(p.y*330.f);}                                                                   // knitted
  else if(kind==5){d-=.0022f*sin(p.y*39.f+2.6f*sin(p.x*23.f+p.y*4.f)+p.z*20.f)*(.4f+.6f*ss(.75f,.45f,p.y));}                                                                                         // trousers
  else if(kind==6){d-=.0070f*sin(p.x*190.f)*sin(p.y*170.f+1.f)*sin(p.z*180.f);}                                                                                 // pompom
  return d;}
static float body(f3 p,const uniform float R[],uniform int nr,const uniform float M[],int &id){
  float best=1e3f;id=0;float g=1e3f;uniform int cur=-1;
  for(uniform int i=0;i<=nr;i++){uniform int m=i<nr?(int)R[i*16+8]:-2;
    if(m!=cur){if(cur>=0){float d=g;uniform int kind=(int)M[cur*8+3];cif(d<.05f)d=cloth(kind,p,d);if(d<best){best=d;id=cur;}}cur=m;g=1e3f;}
    if(i==nr)break;uniform const float*uniform r=R+i*16;uniform int ty=(int)r[11];float d;
    if(ty==0){uniform float zs=r[10],iz=1.f/zs;f3 q={p.x-r[0],p.y-r[1],(p.z-r[2])*iz};uniform f3 e={r[3]-r[0],r[4]-r[1],(r[5]-r[2])*iz};uniform float il=1.f/(e.x*e.x+e.y*e.y+e.z*e.z+1e-9f);float t=sat((q.x*e.x+q.y*e.y+q.z*e.z)*il);f3 w=q-e*t;d=(len(w)-mix(r[6],r[7],t))*min(1.f,zs);}
    else if(ty==1){uniform float c=cos(r[6]),s=sin(r[6]);f3 q={p.x-r[0],p.y-r[1],p.z-r[2]};f3 w={q.x,c*q.y-s*q.z,s*q.y+c*q.z};f3 u={w.x/r[3],w.y/r[4],w.z/r[5]};f3 v={u.x/r[3],u.y/r[4],u.z/r[5]};float k0=len(u),k1=len(v)+1e-6f;d=k0*(k0-1)/k1;}
    else if(ty==2){d=0;g=max(g,(r[1]+r[7]*sin(atan2(p.x,p.z)*5.f)-p.y)*r[6]);continue;}       // cut: what lies under (ra 1) or over (ra -1) a height goes
    else d=1e3f;
    uniform float k=r[9];if(k>0){float h=max(k-abs(g-d),0.f)/k;g=min(g,d)-h*h*k*.25f;}else g=min(g,d);}
  return best;}
export void folk(uniform float out[],uniform int w,uniform int h,uniform float X0,uniform float Y0,uniform int n,const uniform Cam &c,uniform float under,const uniform float at[],const uniform float R[],uniform int nr,const uniform float M[],const uniform float L[]){ // at: x y z yaw size.  L: front light rgb, its dir, sky rgb, water rgb, back rgb
  uniform float cy=cos(at[3]),sy=sin(at[3]),is=1.f/at[4];uniform float ox=c.px-at[0],oy=c.py*under-at[1],oz=c.pz-at[2];uniform f3 O={(cy*ox+sy*oz)*is,oy*is,(-sy*ox+cy*oz)*is};uniform float wn=1.f/(n*n);
  uniform f3 F={cy*L[3]+sy*L[5],L[4],-sy*L[3]+cy*L[5]};
  for(uniform int j=0;j<h;j++)foreach(i=0...w){f3 col={0,0,0};float al=0;
    for(uniform int s=0;s<n*n;s++){uniform float jx=((s%n)+.5f)/n,jy=((s/n)+.5f)/n;if(n>1){uniform float t=jx;jx=jx+(jy-.5f)*.5f/n;jy=jy-(t-.5f)*.5f/n;}
      f3 wd=ray(c,X0+i+jx,Y0+j+jy);wd.y*=under;f3 d={cy*wd.x+sy*wd.z,wd.y,-sy*wd.x+cy*wd.z};
      float A=d.x*d.x+d.z*d.z+1e-9f,B=O.x*d.x+O.z*d.z,C=O.x*O.x+O.z*O.z-.42f;float q=B*B-A*C;if(q<=0)continue;q=sqrt(q);float t=max((-B-q)/A,.05f),t1=(-B+q)/A;bool hit=false;int id=0;f3 p;
      for(uniform int k=0;k<56;k++){p=O+d*t;if(p.y>2.3f||p.y<-.03f){if(p.y>2.3f&&d.y>=0||p.y<-.03f&&d.y<=0)break;}float f=body(p,R,nr,M,id);if(f<.0016f){hit=true;break;}t+=f*.78f;if(t>t1)break;}
      if(!hit||p.y<-.004f)continue;
      uniform float e=.0028f;int z;f3 N;{float a=body(p+v3(e,-e,-e),R,nr,M,z),b=body(p+v3(-e,-e,e),R,nr,M,z),g=body(p+v3(-e,e,-e),R,nr,M,z),l=body(p+v3(e,e,e),R,nr,M,z);N.x=a-b-g+l;N.y=-a-b+g+l;N.z=-a+b-g+l;N=norm(N);}
      float ao=sat(.35f+body(p+N*.09f,R,nr,M,z)*7.2f);
      #pragma ignore warning(perf)
      f3 alb={M[id*8],M[id*8+1],M[id*8+2]};
      #pragma ignore warning(perf)
      float sheen=M[id*8+4];
      float nf=dot(N,F),nv=sat(-dot(N,d));float wrap=max(nf*.75f+.25f,0.f);float hu=.5f+.5f*N.y;float rim=pow(max(1-nv,.001f),2.6f);float side=ss(-.55f,.35f,nf);
      f3 li={L[0]*wrap+L[6]*hu+L[9]*(1-hu)+L[12]*nv,L[1]*wrap+L[7]*hu+L[10]*(1-hu)+L[13]*nv,L[2]*wrap+L[8]*hu+L[11]*(1-hu)+L[14]*nv};float wet=ss(.16f,.0f,p.y);
      f3 o={alb.x*li.x*ao,alb.y*li.y*ao,alb.z*li.z*ao};float r2=rim*side*sheen;o.x+=L[0]*r2;o.y+=L[1]*r2;o.z+=L[2]*r2;o=o*(1-.35f*wet);
      col=col+o;al+=1;}
    f4 v={col.x*wn,col.y*wn,col.z*wn,al*wn};int q2=(j*w+i)*4;
    #pragma ignore warning(perf)
    out[q2]=v.x;
    #pragma ignore warning(perf)
    out[q2+1]=v.y;
    #pragma ignore warning(perf)
    out[q2+2]=v.z;
    #pragma ignore warning(perf)
    out[q2+3]=v.w;}}
