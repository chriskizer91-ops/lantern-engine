// Sky, clouds, stars, ground, water and fog: one colour per pixel, before any grass is drawn
#include "state.h"
#define TN 1024
export void _keep(uniform State &s){}
static inline float sat(float x){return clamp(x,0.f,1.f);}
static inline float ss(float a,float b,float x){x=sat((x-a)/(b-a));return x*x*(3-2*x);}
static inline float mixf(float a,float b,float k){return a+(b-a)*k;}
struct V{float x,y,z;};
static inline V mk(float x,float y,float z){V v;v.x=x;v.y=y;v.z=z;return v;}
static inline V operator+(V a,V b){return mk(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V operator*(V a,float k){return mk(a.x*k,a.y*k,a.z*k);}
static inline V operator*(V a,V b){return mk(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V norm(V a){return a*rsqrt(dot(a,a)+1e-20f);}
static inline V mix(V a,V b,float k){return a*(1-k)+b*k;}
static inline V U(const uniform float a[3]){return mk(a[0],a[1],a[2]);}
// tiling noise, 0..1, smooth between the samples
static inline float tex(const uniform float T[],float x,float y){
  x*=TN;y*=TN;float fx=floor(x),fy=floor(y);float a=x-fx,b=y-fy;int i=(int)fx&(TN-1);int j=(int)fy&(TN-1);int i1=(i+1)&(TN-1);int j1=(j+1)&(TN-1);
  a=a*a*(3-2*a);b=b*b*(3-2*b);
  #pragma ignore warning(perf)
  float p=T[j*TN+i],q=T[j*TN+i1],r=T[j1*TN+i],s=T[j1*TN+i1];return (p+(q-p)*a)*(1-b)+(r+(s-r)*a)*b;}
static inline float hsh(int a,int b,int c){unsigned int h=(unsigned int)a*374761393+(unsigned int)b*668265263+(unsigned int)c*2246822519;h=(h^(h>>13))*1274126177;h^=h>>16;return (h&0xffffff)*(1.f/16777216.f);}

static inline V pal(const uniform float p[36],float el){ // rows at sin(elevation) = (k/11)^2
  float x=sqrt(sat(el))*(NPAL-1);int k=min((int)x,NPAL-2);float a=x-k;
  #pragma ignore warning(perf)
  V c0=mk(p[k*3],p[k*3+1],p[k*3+2]);
  #pragma ignore warning(perf)
  V c1=mk(p[k*3+3],p[k*3+4],p[k*3+5]);a=a*a*(3-2*a)*.5f+a*.5f;return mix(c0,c1,a);}

static float star(V d,uniform float N,uniform float px,uniform float t,uniform int seed,uniform float thr){
  float ax=abs(d.x),ay=abs(d.y),az=abs(d.z),m,u,v;int face;
  if(ax>ay&&ax>az){m=ax;face=d.x>0?0:1;u=d.y;v=d.z;}else if(ay>az){m=ay;face=d.y>0?2:3;u=d.x;v=d.z;}else{m=az;face=d.z>0?4:5;u=d.x;v=d.y;}
  u/=m;v/=m;float gu=(u+1)*N,gv=(v+1)*N;int i=(int)gu,j=(int)gv;float h=hsh(i+face*4096,j,seed);
  if(h<thr)return 0;
  float su=.25f+.5f*hsh(i+face*4096,j,seed+1),sv=.25f+.5f*hsh(i+face*4096,j,seed+2);
  float du=(gu-i-su)/N,dv=(gv-j-sv)/N;float r2=(du*du+dv*dv)/(m*m)*0+ (du*du+dv*dv)*m*m;
  float q=(h-thr)/(1-thr);float q2=q*q;float q4=q2*q2;float b=.07f+.18f*q2+1.1f*q4*q4*q2;
  b*=1+.25f*sin(t*(2+5*hsh(i,j,seed+3))+40*h);
  float s=px*(.60f+.55f*q4*q4);return b*exp(-r2/(s*s));}

// colour of the sky in a direction
static V sky(uniform const State &S,const uniform float N1[],const uniform float N2[],V d,uniform float px,float sg){
  V sd=U(S.sun);float el=d.y;
  float hl=rsqrt(d.x*d.x+d.z*d.z+1e-9f);uniform float sl=rsqrt(S.sun[0]*S.sun[0]+S.sun[2]*S.sun[2]+1e-9f);
  float az=(d.x*S.sun[0]+d.z*S.sun[2])*hl*sl;float w=ss(-.35f,1.05f,az);
  V c=mix(pal(S.palA,max(el,0.f)),pal(S.palB,max(el,0.f)),w);
  float cs=dot(d,sd);float g=max(cs,0.f);
  // the glow round the sun, flattened along the horizon
  float ga=acos(clamp(az,-1.f,1.f)),ge=el-S.sun[1];float gg=exp(-(ga*ga*2.2f+ge*ge*(ge>0?26.f:60.f)));
  c=c+U(S.sunCol)*(S.sunGlow*(gg*.55f+.6f*pow(g,60)));
  if(S.stars>.001f||S.milky>.001f){
    float ext=ss(-.01f,.22f,el);
    float st=0;if(S.stars*sg>.001f)st=sg*(star(d,130,px,S.t,11,.66f)*.30f+star(d,48,px*1.1f,S.t,23,.74f)*.95f+star(d,16,px*1.45f,S.t,37,.84f)*2.2f);
    float tint=hsh((int)(d.x*60+99),(int)(d.y*60+99),(int)(d.z*60+99));V sc=mk(1.05f-.35f*tint,.98f,.78f+.4f*tint);
    c=c+sc*(st*S.stars*ext);
    if(S.milky>.001f){V n=U(S.milkyN),a=U(S.milkyA);float la=dot(d,n);float lo=dot(d,a);V b=mk(n.y*a.z-n.z*a.y,n.z*a.x-n.x*a.z,n.x*a.y-n.y*a.x);float lo2=dot(d,b);float ph=atan2(lo,lo2);
      float wd=S.milkyWide;float q=la/wd;ph*=.15915494f;float wob=(tex(N1,ph*2+.2f,la*.3f+.5f)-.5f);q+=wob*1.0f;
      float body=exp(-q*q*1.6f),core=exp(-q*q*7);float cl=tex(N1,ph*2,la*.5f/wd*.35f)*.65f+tex(N2,ph*4,la*.9f/wd*.35f)*.35f;
      float dust=ss(.44f,.66f,tex(N1,ph*3+.37f,la*.42f/wd*.35f+.11f)*.7f+tex(N2,ph*6+.1f,la*.8f)*.3f)*exp(-(q-.12f)*(q-.12f)*5);
      float m=(body*.42f*cl+core*.55f*cl*cl*1.6f)*(1-.86f*dust);float fine=tex(N2,ph*31,la*5.3f);m*=.72f+.56f*fine;
      V mc=mix(mk(.62f,.74f,1.05f),mk(1.12f,.86f,.72f),sat(core*cl*1.3f));c=c+mc*(m*S.milky*ext);}
  }
  if(S.moonGain>.001f){V m=U(S.moon);float cm=dot(d,m);float a2=max(0.f,2*(1-cm));uniform float R=.0085f;float disc=1-ss(R-px*.9f,R+px*.9f,sqrt(a2));
    float tx=.82f+.3f*tex(N1,d.x*7,d.z*7);c=c+mk(1,.97f,.9f)*(S.moonGain*(disc*5.5f*tx+.22f*exp(-a2*1500)+.030f*exp(-sqrt(a2)*14)));}
  if(S.cloud>.001f&&el>.004f){
    float k=1/(el+.055f);float x=d.x*k,z=d.z*k;uniform float t=S.cloudT;float fade=ss(.004f,.10f,el);
    // thin streaks high up, combed by the wind, and a few softer banks lower down
    float wx=tex(N1,x*.012f+t*.0009f,z*.012f)-.5f,wz=tex(N1,x*.012f+.5f,z*.012f+.31f+t*.0006f)-.5f;
    float X=x*.015f+wx*.16f+t*.0012f,Z=z*.058f+wz*.20f;uniform float ox=S.sun[0]*.010f,oz=S.sun[2]*.030f;
    float den=tex(N1,X,Z)*.70f+tex(N1,X*2.3f+.3f,Z*1.9f)*.22f+tex(N1,X*5.1f,Z*4.0f+.6f)*.08f;float den2=tex(N1,X+ox,Z+oz)*.70f+tex(N1,(X+ox)*2.3f+.3f,(Z+oz)*1.9f)*.22f+tex(N1,(X+ox)*5.1f,(Z+oz)*4.0f+.6f)*.08f;
    uniform float th=.80f-.36f*S.cloud;float a=ss(th,th+.30f,den);float li=sat(.55f+(den-den2)*5.f)*(1-.45f*ss(th+.12f,th+.42f,den));
    V cc=mix(U(S.cloudDark),U(S.cloudLit),sat(li*(.35f+.75f*w)));
    c=mix(c,mix(c,cc,.86f),a*fade*.92f);
  }
  if(S.sunDisc>.0001f){float a2=max(0.f,2*(1-cs));uniform float R=.0185f;float disc=1-ss(R-px*1.5f,R+px*1.5f,sqrt(a2));float low=ss(-.0012f,.0012f,el);c=c+U(S.sunCol)*(S.sunDisc*low*(disc*22+1.5f*exp(-a2*260)+.50f*exp(-sqrt(a2)*7)));}
  return c;}

static float bank(uniform const State &S,const uniform float N1[],const uniform float N2[],float x,float y,float z){float r=sqrt(x*x+z*z);float n=tex(N1,x*.0016f+S.fogT*.0011f,z*.0016f-S.fogT*.0007f)*.55f+tex(N1,x*.0061f-S.fogT*.0016f,z*.0061f+.3f)*.3f+tex(N2,x*.013f+S.fogT*.0021f,z*.013f)*.15f;
  float e=ss(S.bankR,S.bankR+S.bankW,r+(n-.5f)*S.bankW*1.1f);float top=S.bankH*(.40f+1.2f*n);return S.bankD*e*(1-ss(top*.35f,top*1.25f,y))*(.75f+.8f*n);}
// how much fog lies between the camera and a point s metres along d
static float mist(uniform const State &S,const uniform float N1[],const uniform float N2[],V o,V d,float s){
  float tau=0;uniform float iH=1/S.fogH;
  if(S.fogD>1e-6f){float y0=max(o.y,0.f),y1=max(o.y+d.y*s,0.f);float e0=exp(-y0*iH),e1=exp(-y1*iH);float dy=y1-y0;float m=abs(dy)>.02f*S.fogH?S.fogH*(e0-e1)/dy:.5f*(e0+e1);
    float n=0;for(uniform int i=0;i<5;i++){float q=(i+.5f)*.2f;float e=e0+(e1-e0)*q;float k=abs(dy)>.02f*S.fogH?(-log(max(e,1e-30f))*S.fogH-y0)/dy:q;k=sat(k);k=k*k*(.35f+.65f*k)*.6f+k*.4f;float x=o.x+d.x*s*k,z=o.z+d.z*s*k;
      n+=tex(N1,x*.0075f+S.fogT*.0022f,z*.0105f+S.fogT*.0009f)*.7f+tex(N1,x*.031f-S.fogT*.004f,z*.043f)*.3f;}
    n*=.2f;n=.25f+1.5f*ss(.25f,.8f,n);tau+=S.fogD*m*s*n;}
  if(S.bankD>1e-6f){ // the bank outside the clearing: thick, with a soft top that drifts. From above it is cut in layers, from the ground it is walked through
    uniform float bh=S.bankH;float steep=ss(.10f,.24f,abs(d.y));float ta=0,tb=0;
    if(steep>0)for(uniform int i=0;i<6;i++){float yy=((i+.5f)/6.f)*bh*1.5f;float k=(yy-o.y)/d.y,dn=bh*1.5f/6.f/abs(d.y);if(k>0&&k<s)ta+=dn*bank(S,N1,N2,o.x+d.x*k,yy,o.z+d.z*k);}
    if(steep<1){float r0=sqrt(o.x*o.x+o.z*o.z);float k0=max(0.f,S.bankR*.70f-r0);uniform float hi=bh*1.8f;if(d.y<-.0005f&&o.y>hi)k0=max(k0,(o.y-hi)/-d.y);float k1=s;if(d.y>.0005f)k1=o.y<hi?min(k1,(hi-o.y)/d.y):0;k1=min(k1,k0+420);
      if(k1>k0){float dn=(k1-k0)/14.f;for(uniform int i=0;i<14;i++){float k=k0+dn*(i+.5f);tb+=dn*bank(S,N1,N2,o.x+d.x*k,max(0.f,o.y+d.y*k),o.z+d.z*k);}}}
    tau+=ta*steep+tb*(1-steep)*.5f;}
  return tau;}

static V fogcol(uniform const State &S,V d){float cs=max(0.f,dot(norm(mk(d.x,0,d.z)),norm(mk(S.sun[0],0,S.sun[2]))));return U(S.fogCol)+U(S.fogSun)*(pow(cs,6)*.8f+.2f*cs);}

// the colours of the field, seen from anywhere: an iris made of grass
static V field(uniform const State &S,const uniform float N1[],const uniform float N2[],float x,float z){
  float r=sqrt(x*x+z*z)+1e-4f,th=atan2(z,x)*.15915494f;float q=(r-S.Rp)/(S.Ri-S.Rp);
  V base=mk(.085f,.105f,.045f);float n=tex(N1,x*.0043f,z*.0043f),m=tex(N2,x*.03f,z*.03f);V c=mix(mk(.075f,.10f,.04f),mk(.15f,.13f,.055f),ss(.35f,.75f,n))*(.6f+.8f*m);
  if(S.iris>.001f&&q<1.6f){float wv=(tex(N1,th*3,q*.35f)-.5f)*.035f;float fi=tex(N2,(th+wv)*9,q*.16f+.2f)*.6f+tex(N2,(th+wv*.6f)*23,q*.22f+.7f)*.4f;float cr=tex(N1,(th+wv)*5.f,q*.75f+.4f);
    float col=.33f+.05f*(tex(N1,th*4,.13f)-.5f)*2+.055f*(tex(N2,th*11+wv*3,.53f+q*.05f)-.5f)*2;float inn=1-ss(col-.05f,col+.10f,q);
    V gold=mk(.34f,.17f,.035f),green=mk(.05f,.16f,.095f),blue=mk(.018f,.075f,.10f);V k=mix(mix(green,blue,ss(.45f,.95f,q)),gold,inn*.9f);
    float ridge=exp(-(q-col)*(q-col)*900);k=k+mk(.16f,.12f,.05f)*(ridge*(.4f+fi));
    k=k*(.25f+1.9f*fi*fi*1.5f);k=k*(1-.75f*ss(.60f,.74f,cr)*ss(col,col+.12f,q)*(1-ss(.8f,.95f,q)));k=k*(1-.88f*ss(.80f,1.0f,q));k=k*(1-.7f*exp(-max(q,0.f)*46));
    c=mix(c,k,S.iris*(1-ss(1.15f,1.6f,q)));}
  return c;}
export void field_at(uniform const State &S,const uniform float N1[],const uniform float N2[],uniform const float x[],uniform const float z[],uniform float out[],uniform int n){
  foreach(i=0...n){V c=field(S,N1,N2,x[i],z[i]);out[i*3]=c.x;out[i*3+1]=c.y;out[i*3+2]=c.z;}}

// the same fog, asked for many points at once (for the grass, the birds and the lights)
export void fog_to(uniform const State &S,const uniform float N1[],const uniform float N2[],uniform const float x[],uniform const float y[],uniform const float z[],uniform float tr[],uniform float col[],uniform int n){
  V o=U(S.o);foreach(i=0...n){V p=mk(x[i]-o.x,y[i]-o.y,z[i]-o.z);float s=sqrt(dot(p,p))+1e-6f;V d=p*(1/s);float tau=mist(S,N1,N2,o,d,s);V fc=fogcol(S,d);
    if(S.bankD>1e-6f){float r=sqrt(x[i]*x[i]+z[i]*z[i]);V bc=U(S.bankCol)*(.74f+.52f*tex(N1,x[i]*.0061f-S.fogT*.0016f,z[i]*.0061f+.3f));fc=mix(fc,bc,ss(S.bankR*.6f,S.bankR+S.bankW*.4f,r));}
    float t=exp(-tau);fc=fc*(1-t);if(S.veil>.0001f){t*=1-S.veil;fc=fc*(1-S.veil)+U(S.veilCol)*S.veil;}
    tr[i]=t;col[i*3]=fc.x;col[i*3+1]=fc.y;col[i*3+2]=fc.z;}}

export void paint(uniform const State &S,const uniform float N1[],const uniform float N2[],const uniform float LM[],uniform int LMN,uniform float img[],uniform int y0,uniform int y1){
  uniform int W=(int)S.W;uniform float px=1/S.f;V o=U(S.o),R=U(S.r),Up=U(S.u),D=U(S.d);
  foreach(y=y0...y1,x=0...W){
    float a=(x+.5f-S.cx)/S.f,b=(S.cy-y-.5f)/S.f;V d=norm(D+R*a+Up*b);V c;
    if(S.mirror>.5f){V e=d;e.y=abs(e.y);c=sky(S,N1,N2,e,px,1.f);c=mix(c,U(S.veilCol),S.veil);}
    else{
    float s=1e5f;bool ground=d.y<-1e-5f;if(ground)s=min(-o.y/d.y,1e5f);
    float hx=o.x+d.x*s,hz=o.z+d.z*s;float r=sqrt(hx*hx+hz*hz);
    if(!ground)c=sky(S,N1,N2,d,px,1.f);
    else{
      float ea=atan2(hz,hx);float edge=S.Rp*(.010f*sin(ea*3+1)+.008f*sin(ea*5+2.3f)+.006f*sin(ea*9+.7f)+.004f*sin(ea*17+3.f));float e=S.Rp+edge-r;float aa=max(.02f,s*px*max(1.f,.5f/max(-d.y,.02f)));float water=ss(-aa*.7f,aa*.7f,e);
      V gc=field(S,N1,N2,hx,hz);V L=U(S.gAmb)*.55f+U(S.gMoon)*.6f;
      float mu=hx*S.mapScale+.5f,mv=hz*S.mapScale+.5f;V lm=mk(0,0,0);if(mu>0&&mu<1&&mv>0&&mv<1){float q=mu*(LMN-1),p=mv*(LMN-1);int i=(int)q,j=(int)p;float fu=q-i,fv=p-j;
        #pragma ignore warning(perf)
        float l00=LM[j*LMN+i],l10=LM[j*LMN+min(i+1,LMN-1)],l01=LM[min(j+1,LMN-1)*LMN+i],l11=LM[min(j+1,LMN-1)*LMN+min(i+1,LMN-1)];
        lm=mk(1.0f,.62f,.24f)*(((l00*(1-fu)+l10*fu)*(1-fv)+(l01*(1-fu)+l11*fu)*fv)*S.mapGain);}
      c=gc*(L+lm)*U(S.gTint)*mixf(.42f,.9f,ss(60,700,s));
      if(water>.001f){ // the pool
        float th=atan2(hz,hx);V n=mk(0,1,0);float rr=r+.3f*tex(N1,hx*.05f,hz*.05f);float wv=sin(rr*S.ripF-S.ripT)*S.rip/(1+rr*.22f)*(1-ss(S.spare[8]-3.f,S.spare[8],rr));float w2=(tex(N1,hx*.021f+S.t*.004f,hz*.021f)-.5f)*.03f+(tex(N1,hx*.09f,hz*.09f+S.t*.006f)-.5f)*.012f;float lod=1/(1+s*px*S.ripF*2.5f);
        w2*=S.spare[6];n=norm(mk(hx/max(r,.01f)*wv*lod+w2*.25f,1,hz/max(r,.01f)*wv*lod+w2*.25f));float dn=dot(d,n);V rf=norm(d+n*(-2*dn));rf.y=abs(rf.y);
        float fr=mixf(S.spare[5],1.f,pow(1-sat(-dn),4));float sg=(1-.93f*ss(.0015f,.012f,S.rip))*(1-ss(.3f,.7f,S.spare[6]));V rc=sky(S,N1,N2,rf,px,sg)*fr;
        // the far bank stands in the water
        V bed=mk(.004f,.008f,.010f);float t2=1e9f;V wc=rc+(bed*.4f+lm*.012f)*(1-S.spare[5]);
        c=mix(c,wc,water);}
    }
    V fc=fogcol(S,d);
    float tau=mist(S,N1,N2,o,d,ground?s:min(4000.f,1e5f));float tr=exp(-tau);
    if(S.bankD>1e-6f){float q=1-exp(-tau);V bc=U(S.bankCol)*(.74f+.52f*tex(N1,hx*.0061f-S.fogT*.0016f,hz*.0061f+.3f));fc=mix(fc,bc,ground?ss(S.bankR*.6f,S.bankR+S.bankW*.4f,r):0.f);if(ground){V hz0=mix(pal(S.palA,.004f),pal(S.palB,.004f),.5f)*1.25f;hz0=mix(fogcol(S,d),hz0,ss(10,55,S.o[1]));fc=mix(fc,hz0,1-exp(-max(0.f,s-130)*(1.f/260)));}}
    c=c*tr+fc*(1-tr);
    if(S.veil>.0001f){c=mix(c,U(S.veilCol)*(.92f+.34f*(tex(N1,a*.16f+S.fogT*.0030f,b*.30f+.1f)-.5f)+.24f*(tex(N1,a*.42f-S.fogT*.0052f,b*.8f+S.fogT*.0010f)-.5f)+.10f*b),S.veil);}
    }
    #pragma ignore warning(perf)
    img[(y*W+x)*3]=c.x;
    #pragma ignore warning(perf)
    img[(y*W+x)*3+1]=c.y;
    #pragma ignore warning(perf)
    img[(y*W+x)*3+2]=c.z;
  }}

// scene light to picture: soft shoulder, grain, a breath of vignette, 8 bits without banding
export void develop(const uniform float img[],const uniform float bl[],uniform int W,uniform int H,uniform unsigned int8 out[],uniform float expo,uniform float bloom,uniform float vig,uniform float grain,uniform int seed,uniform float lift[3],uniform float satu,uniform float fade,uniform int y0,uniform int y1){
  foreach(y=y0...y1,x=0...W){float dx=(x-W*.5f)/(W*.5f),dy=(y-H*.5f)/(W*.5f);float v=1-vig*ss(.25f,1.35f,sqrt(dx*dx+dy*dy*1.5f));
    #pragma ignore warning(perf)
    V c=mk(img[(y*W+x)*3],img[(y*W+x)*3+1],img[(y*W+x)*3+2]);
    #pragma ignore warning(perf)
    V b=mk(bl[(y*W+x)*3],bl[(y*W+x)*3+1],bl[(y*W+x)*3+2]);
    c=c*(1-bloom*.55f)+b*bloom;c=c*(expo*v);c=c+U(lift);float l=c.x*.25f+c.y*.6f+c.z*.15f;c=mk(l,l,l)*(1-satu)+c*satu;
    float g1=hsh(x,y,seed)+hsh(x,y,seed+7)-1,g2=hsh(x>>1,y>>1,seed+3)-.5f;
    float q[3];q[0]=c.x;q[1]=c.y;q[2]=c.z;for(uniform int k=0;k<3;k++){float t=1-exp(-max(q[k],0.f));t=t<.0031308f?t*12.92f:1.055f*pow(t,1/2.4f)-.055f;t=t+(g1*.75f+g2*.5f)*grain*(.35f+1.3f*sqrt(max(t,0.f))*(1-.6f*t));t=t*fade;
      float dith=hsh(x,y,seed+20+k);
      #pragma ignore warning(perf)
      out[(y*W+x)*3+k]=(unsigned int8)clamp(t*255+dith,0.f,255.f);}
  }}
