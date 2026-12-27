// THE AIR. What sunlight does on its way through a round planet's atmosphere, worked out for sixteen colours of light
// between violet and red, and only then turned into red, green and blue: that is what gives a dusk its real colours.
// Air molecules (Rayleigh) make the blue and the red, haze (Mie) the glow round the sun, ozone the teal of the twilight.
// Light that is scattered more than once is added the way Hillaire does it (2020): one table over height and sun angle.
// Lengths in kilometres. The planet's middle is straight under the eye; x to the picture's middle left.., y up.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define NS 16
#define PI 3.14159265358979f
typedef float S __attribute__((vector_size(64)));
#define EACH for(int i=0;i<NS;i++)
static inline S s1(float a){S r;EACH r[i]=a;return r;}
static inline S sexp(S x){float a[NS],b[NS];memcpy(a,&x,64);
#pragma omp simd
  EACH b[i]=expf(a[i]);
  memcpy(&x,b,64);return x;}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float mixf(float a,float b,float t){return a+(b-a)*t;}

/* measured: sunlight above the air (W/m2/nm), and how much ozone swallows (m2 a molecule), 360 to 830 nm in tens */
static const float SUN[48]={1.11776,1.14259,1.01249,1.14716,1.72765,1.73054,1.6887,1.61253,1.91198,2.03474,2.02042,2.02212,1.93377,1.95809,1.91686,1.8298,1.8685,1.8931,1.85149,1.8504,1.8341,1.8345,1.8147,1.78158,1.7533,1.6965,1.68194,1.64654,1.6048,1.52143,1.55622,1.5113,1.474,1.4482,1.41018,1.36775,1.34188,1.31429,1.28303,1.26758,1.2367,1.2082,1.18737,1.14683,1.12362,1.1058,1.07124,1.04992};
static const float OZ[48]={1.18e-27,2.182e-28,2.818e-28,6.636e-28,1.527e-27,2.763e-27,5.52e-27,8.451e-27,1.582e-26,2.316e-26,3.669e-26,4.924e-26,7.752e-26,9.016e-26,1.48e-25,1.602e-25,2.139e-25,2.755e-25,3.091e-25,3.5e-25,4.266e-25,4.672e-25,4.398e-25,4.701e-25,5.019e-25,4.305e-25,3.74e-25,3.215e-25,2.662e-25,2.238e-25,1.852e-25,1.473e-25,1.209e-25,9.423e-26,7.455e-26,6.566e-26,5.105e-26,4.15e-26,4.228e-26,3.237e-26,2.451e-26,2.801e-26,2.534e-26,1.624e-26,1.465e-26,2.078e-26,1.383e-26,7.105e-27};
static float gs(float l,float m,float a,float b){float t=(l-m)/(l<m?a:b);return expf(-.5f*t*t);}

/* the world of one sky */
static struct{float R0,Rg,Rt,H;          /* sea level, our ground (the salt lies 3.65 km up), the top of the air */
  S sun,ray,oz,mieS,mieX,str;            /* a kilometre at sea level: molecules, ozone, haze (scattered, taken away), high dust */
  float g1,g2,gw,hazeH,strH,strW,alb,sr; /* haze: how much forward, and its height; the ground's whiteness; the sun's half width */
  S toR,toG,toB;float s[3],mu;}A;
#define TW 512
#define TH 96
#define MW_ 96
#define MH 48
static S *Ttab,*Mtab;
static float *Etab;                       /* sunlight at a height under a sun angle, red green blue */
#define EW 2048
#define EH 128
static float *Clear;static int CW=361,CHh;       /* the clear sky: half way round, the rest is its mirror image */
static float *Per;static int PW=181,PH=192,PN=40;  /* air between the eye and a cloud: light added and light left, by distance */
static float perT[64];

static inline void rgb(S x,float*o){S a=x*A.toR,b=x*A.toG,c=x*A.toB;float r=0,g=0,l=0;EACH{r+=a[i];g+=b[i];l+=c[i];}o[0]=r;o[1]=g;o[2]=l;}
/* colours no screen can show are pulled just far enough toward grey */
static inline void gamut(float*c){float m=c[0]<c[1]?c[0]:c[1];m=m<c[2]?m:c[2];if(m<0){float l=.2126f*c[0]+.7152f*c[1]+.0722f*c[2];if(l<=0){c[0]=c[1]=c[2]=0;return;}float t=l/(l-m)*.985f;for(int k=0;k<3;k++)c[k]=l+(c[k]-l)*t;}}
static inline void dens(float h,float*r,float*m,float*o,float*t){*r=expf(-h/8.0f);*m=expf(-(h-(A.Rg-A.R0))/A.hazeH);*o=fmaxf(0,1-fabsf(h-24.f)/15.f);float q=(h-A.strH)/A.strW;*t=expf(-q*q);}
static inline S ext(float h,S*ray,S*mie){float r,m,o,t;dens(h,&r,&m,&o,&t);*ray=A.ray*r;*mie=A.mieS*m+A.str*t;return *ray+A.mieX*m+A.oz*o+A.str*t;}
static inline float top(float r,float mu){return -r*mu+sqrtf(fmaxf(0,r*r*(mu*mu-1)+A.Rt*A.Rt));}
static inline int hits(float r,float mu){return mu<0&&r*r*(mu*mu-1)+A.Rg*A.Rg>=0;}
static inline S lookT(float r,float mu){float rho=sqrtf(fmaxf(0,r*r-A.Rg*A.Rg)),d=top(r,mu),d0=A.Rt-r,d1=rho+A.H,x=cl((d-d0)/fmaxf(d1-d0,1e-4f),0,1)*(TW-1),y=cl(rho/A.H,0,1)*(TH-1);int i=x,j=y;if(i>TW-2)i=TW-2;if(j>TH-2)j=TH-2;float u=x-i,v=y-j;S*q=Ttab+j*TW+i;return (q[0]*(1-u)+q[1]*u)*(1-v)+(q[TW]*(1-u)+q[TW+1]*u)*v;}
/* sunlight that arrives at r: through the air, and past the edge of the planet (a sun half set gives half) */
static inline S sunAt(float r,float mu){float mh=-sqrtf(fmaxf(0,1-(A.Rg/r)*(A.Rg/r))),f=ss(-1,1,(asinf(cl(mu,-1,1))-asinf(mh))/A.sr);if(f<=0)return s1(0);return lookT(r,fmaxf(mu,mh+1e-4f))*f;}
static inline float hg(float c,float g){float q=1+g*g-2*g*c;return (1-g*g)/(4*PI*q*sqrtf(q));}
static inline float pRay(float c){return 3/(16*PI)*(1+c*c);}
static inline float pMie(float c){return hg(c,A.g1)*(1-A.gw)+hg(c,A.g2)*A.gw;}
static inline S lookM(float r,float mu){float x=cl(.5f+.5f*(mu<0?-1:1)*sqrtf(fabsf(mu)),0,1)*(MW_-1),y=cl(sqrtf(fmaxf(0,(r-A.Rg)/(A.Rt-A.Rg))),0,1)*(MH-1);int i=x,j=y;if(i>MW_-2)i=MW_-2;if(j>MH-2)j=MH-2;float u=x-i,v=y-j;S*q=Mtab+j*MW_+i;return (q[0]*(1-u)+q[1]*u)*(1-v)+(q[MW_]*(1-u)+q[MW_+1]*u)*v;}

/* p: sun's height (radians), haze (optical depth straight up at 550 nm), its height, forward g1 g2 and their mix, high dust (depth), ozone (x 300 Dobson), ground whiteness, air (x normal) */
void air_make(const float*p,int rows){
  A.R0=6360;A.Rg=6363.65f;A.Rt=6460;A.H=sqrtf(A.Rt*A.Rt-A.Rg*A.Rg);float el=p[0];A.s[0]=-cosf(el);A.s[1]=sinf(el);A.s[2]=0;A.mu=sinf(el);
  A.hazeH=p[2];A.g1=p[3];A.g2=p[4];A.gw=p[5];A.strH=19;A.strW=4;A.alb=p[8];A.sr=.0047f;
  float X=0,Y=0,Z=0;S cx,cy,cz;EACH{float l=400+20*i,q=l*1e-3f;int k=4+2*i;A.sun[i]=SUN[k];A.ray[i]=1.24062e-3f*powf(q,-4)*p[9];A.oz[i]=OZ[k]*2.687e20f*300*p[7]/15.f;
    float b=p[1]/p[2]*powf(l/550,-.9f);A.mieS[i]=b*.93f;A.mieX[i]=b;A.str[i]=p[6]/(4*1.7725f)*powf(l/550,-1.2f);
    cx[i]=1.056f*gs(l,599.8,37.9,31.0)+.362f*gs(l,442,16,26.7)-.065f*gs(l,501.1,20.4,26.2);cy[i]=.821f*gs(l,568.8,46.9,40.5)+.286f*gs(l,530.9,16.3,31.1);cz[i]=1.217f*gs(l,437,11.8,36)+.681f*gs(l,459,26,13.8);X+=cx[i]*SUN[k];Y+=cy[i]*SUN[k];Z+=cz[i]*SUN[k];}
  /* to a screen's red, green and blue; sunlight above the air is made (1,1,1)-ish by the daylight white of the screen */
  S r=3.2406f*cx-1.5372f*cy-.4986f*cz,g=-.9689f*cx+1.8758f*cy+.0415f*cz,b=.0557f*cx-.2040f*cy+1.0570f*cz;float nr=0,ng=0,nb=0;EACH{nr+=r[i]*SUN[4+2*i];ng+=g[i]*SUN[4+2*i];nb+=b[i]*SUN[4+2*i];}
  float w=p[10];A.toR=r/(ng*powf(nr/ng,w));A.toG=g/ng;A.toB=b/(ng*powf(nb/ng,w));
  /* the film's palette: orange leans to coral, blue to teal, and what is grey stays grey */
  {float k=p[11];S q=A.toG-A.toB;A.toG-=q*(.5f*k);A.toB+=q*(.38f*k);S l=.30f*A.toR+.59f*A.toG+.11f*A.toB;float c=p[12];A.toR=l+(A.toR-l)*c;A.toG=l+(A.toG-l)*c;A.toB=l+(A.toB-l)*c;}
  if(!Ttab){Ttab=aligned_alloc(64,sizeof(S)*TW*TH);Mtab=aligned_alloc(64,sizeof(S)*MW_*MH);Etab=malloc(EW*EH*12);}
#pragma omp parallel for schedule(dynamic,2)
  for(int j=0;j<TH;j++)for(int i=0;i<TW;i++){float rho=A.H*j/(TH-1),R=sqrtf(rho*rho+A.Rg*A.Rg),d0=A.Rt-R,d1=rho+A.H,d=d0+(d1-d0)*i/(TW-1),mu=d<=1e-4f?1:cl((A.H*A.H-rho*rho-d*d)/(2*R*d),-1,1);S o=s1(0),q,m;int N=160;float tp=0;for(int k=0;k<N;k++){float f=(k+.5f)/N,g=(k+1.f)/N,t=d*f*f,t1=d*g*g;float h=sqrtf(R*R+t*t+2*R*mu*t)-A.R0;o+=ext(h,&q,&m)*(t1-tp);tp=t1;}Ttab[j*TW+i]=sexp(-o);}
  /* light scattered again and again */
#pragma omp parallel for schedule(dynamic,1)
  for(int j=0;j<MH;j++)for(int i=0;i<MW_;i++){float x=2.f*i/(MW_-1)-1,mus=(x<0?-1:1)*x*x,y=(float)j/(MH-1),R=A.Rg+.002f+(A.Rt-A.Rg-.01f)*y*y;float sx=sqrtf(fmaxf(0,1-mus*mus));S L=s1(0),F=s1(0);int ND=96;
    for(int k=0;k<ND;k++){float c=1-2*(k+.5f)/ND,a=k*2.399963f,q=sqrtf(1-c*c),dx=q*cosf(a);int gnd=hits(R,c);float d=gnd?(-R*c-sqrtf(fmaxf(0,R*R*(c*c-1)+A.Rg*A.Rg))):top(R,c);S T=s1(1),l=s1(0),f=s1(0);int N=28;float tp=0;
      for(int n=0;n<N;n++){float u=(n+.5f)/N,v=(n+1.f)/N,t=d*u*u,t1=d*v*v,dt=t1-tp;tp=t1;float r=sqrtf(R*R+t*t+2*R*c*t),ms=(R*mus+t*(dx*sx+c*mus))/r;S ra,mi,e=ext(r-A.R0,&ra,&mi),st=sexp(-e*dt),sc=ra+mi,w=(1-st)/e*T;l+=w*sc*sunAt(r,ms)*(1/(4*PI));f+=w*sc;T*=st;}
      if(gnd){float ms=(R*mus+d*(dx*sx+c*mus))/A.Rg;if(ms>0)l+=T*sunAt(A.Rg+.001f,ms)*(ms*A.alb/PI);}
      L+=l;F+=f;}
    Mtab[j*MW_+i]=A.sun*(L/(float)ND)/(1-F/(float)ND);}
#pragma omp parallel for
  for(int j=0;j<EH;j++)for(int i=0;i<EW;i++){float h=14.f*j/(EH-1),u=i/(EW-1.f),mu=-.07f+1.07f*u*u;float*o=Etab+(j*EW+i)*3;rgb(A.sun*sunAt(A.Rg+h+.0005f,mu),o);gamut(o);}
  CHh=rows;Clear=realloc(Clear,(size_t)CW*CHh*12);Per=realloc(Per,(size_t)PW*PH*(PN+1)*24);for(int k=0;k<=PN;k++)perT[k]=1.2f*powf(500.f/1.2f,(float)k/PN);}
/* sunlight on a cloud: km above our ground, sine of the sun's height seen from there */
static inline void sunOn(float h,float mu,float*o){float y=cl(h/14,0,1)*(EH-1),x=sqrtf(cl((mu+.07f)/1.07f,0,1))*(EW-1);int i=x,j=y;if(i>EW-2)i=EW-2;if(j>EH-2)j=EH-2;x-=i;y-=j;const float*q=Etab+(j*EW+i)*3,*w=q+EW*3;for(int k=0;k<3;k++)o[k]=(q[k]*(1-x)+q[k+3]*x)*(1-y)+(w[k]*(1-x)+w[k+3]*x)*y;}

/* along one line of sight. shade(t,arg): how much of the sun gets past the clouds to that place; perO: light so far and light left at the nat distances at[] */
typedef float (*Shade)(float,void*);
static void ray(const float*d,float t1,int N,S*L,S*T,Shade sh,void*arg,float*perO,const float*at,int nat){
  float R=A.Rg+.002f,mu=d[1],tm=top(R,mu);if(t1<tm)tm=t1;float c=d[0]*A.s[0]+d[1]*A.s[1]+d[2]*A.s[2],pr=pRay(c),pm=pMie(c);*L=s1(0);*T=s1(1);float tp=0;int ks=0;S L0,T0;
  for(int n=0;n<N;n++){float u=(n+.5f)/N,v=(n+1.f)/N,t=tm*u*u*u*.8f+tm*u*.2f*u,te=tm*v*v*(v*.8f+.2f),dt=te-tp;float r=sqrtf(R*R+t*t+2*R*mu*t),ms=(R*A.mu+t*c)/r;S ra,mi,e=ext(r-A.R0,&ra,&mi),sn=A.sun*sunAt(r,ms);if(sh)sn*=sh(t,arg);S J=ra*(sn*pr)+mi*(sn*pm)+(ra+mi)*lookM(r,ms);
    if(perO){L0=*L;T0=*T;while(ks<nat&&at[ks]<=te){float q=at[ks]-tp;S st=sexp(-e*q);float*o=perO+ks*6;rgb(L0+T0*J*(1-st)/e,o);S w=T0*st*A.sun;float a[3],b[3];rgb(w,a);rgb(A.sun,b);for(int k=0;k<3;k++)o[3+k]=cl(a[k]/b[k],0,1);ks++;}}
    S st=sexp(-e*dt);*L+=*T*J*(1-st)/e;*T*=st;tp=te;}
  if(perO)for(;ks<nat;ks++)memcpy(perO+ks*6,perO+(ks?ks-1:0)*6,24);}
static inline void dirOf(float az,float el,float*d){d[0]=cosf(el)*cosf(az);d[1]=sinf(el);d[2]=cosf(el)*sinf(az);}
/* a = angle away from the sun going round, v = square root of the height */
void air_clear(void){
#pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<CHh;j++)for(int i=0;i<CW;i++){float v=(j+.5f)/CHh,d[3];dirOf(PI-PI*i/(CW-1),v*v*PI/2,d);S L,T;ray(d,1e9,120,&L,&T,0,0,0,0,0);rgb(L,Clear+(j*CW+i)*3);}
#pragma omp parallel for schedule(dynamic,2)
  for(int j=0;j<PH;j++)for(int i=0;i<PW;i++){float v=(float)j/(PH-1),d[3];dirOf(PI-PI*i/(PW-1),v*v*PI/2,d);S L,T;ray(d,520,160,&L,&T,0,0,Per+(size_t)(j*PW+i)*(PN+1)*6,perT,PN+1);}}
static inline void clearAt(float a,float v,float*o){a=fabsf(a)/PI*(CW-1);float y=cl(v*CHh-.5f,0,CHh-1);int i=a,j=y;if(i>CW-2)i=CW-2;if(j>CHh-2)j=CHh-2;a-=i;y-=j;const float*q=Clear+(j*CW+i)*3,*w=q+CW*3;for(int k=0;k<3;k++)o[k]=(q[k]*(1-a)+q[k+3]*a)*(1-y)+(w[k]*(1-a)+w[k+3]*a)*y;}
/* light added (o[0..2]) and light left (o[3..5]) between the eye and t kilometres */
static inline void perAt(float a,float v,float t,float*o){a=fabsf(a)/PI*(PW-1);float y=cl(v,0,1)*(PH-1),z=cl(logf(fmaxf(t,.01f)/1.2f)/logf(500.f/1.2f),0,1)*PN;int i=a,j=y,k=z;if(i>PW-2)i=PW-2;if(j>PH-2)j=PH-2;if(k>PN-1)k=PN-1;a-=i;y-=j;z-=k;const float*q=Per+(size_t)(j*PW+i)*(PN+1)*6+k*6,*w=q+(size_t)PW*(PN+1)*6;int n=(PN+1)*6;
  for(int c=0;c<6;c++){float p=(q[c]*(1-a)+q[c+n]*a)*(1-y)+(w[c]*(1-a)+w[c+n]*a)*y,r=(q[c+6]*(1-a)+q[c+n+6]*a)*(1-y)+(w[c+6]*(1-a)+w[c+n+6]*a)*y;o[c]=p+(r-p)*z;}
  if(t<1.2f){float f=t/1.2f;for(int c=0;c<3;c++){o[c]*=f;o[3+c]=1-(1-o[3+c])*f;}}}
void air_get(float*o){memcpy(o,Clear,(size_t)CW*CHh*12);}
void air_sun(float h,float*o){sunOn(h,A.mu,o);}
