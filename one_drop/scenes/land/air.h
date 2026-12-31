// the air: Rayleigh + ozone + haze, single scattering exact, the rest after Hillaire 2020 (infinite bounces, isotropic)
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define TOP 90000.f
#define PI 3.14159265f
typedef struct{float ray[3],oz[3],hs[3],ha[3];float Hh,mix,g1,g2,w1;float Hr;float R;float ground[3];float sun[3];float E0[3];} Air;   // hs/ha = haze scattering / absorption at sea level per m; mix = depth of the stirred layer (constant haze) under the exponential
static Air A_;
#define TH 96
#define TM 256
static float TR[TH][TM][3];
#define MH 48
#define MM 64
static float MS[MH][MM][3];
static inline float sq(float x){return x*x;}
static inline float clampf(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline void dens(float h,float*r,float*m,float*o){if(h<0)h=0;*r=expf(-h/A_.Hr);*m=h<A_.mix?1.f:expf(-(h-A_.mix)/A_.Hh);*o=h<10000||h>40000?0:h<25000?(h-10000)/15000:(40000-h)/15000;}
static inline float phR(float c){return .0596831f*(1+c*c);}
static inline float hg(float c,float g){float d=1+g*g-2*g*c;return .0795775f*(1-g*g)/(d*sqrtf(d));}
static inline float phM(float c){return A_.w1*hg(c,A_.g1)+(1-A_.w1)*hg(c,A_.g2);}
static float toTop(float r,float mu){float T=A_.R+TOP,b=r*mu,c=r*r-T*T,D=b*b-c;return D<0?0:-b+sqrtf(D);}
static float toGround(float r,float mu){float G=A_.R,b=r*mu,c=r*r-G*G,D=b*b-c;if(D<0||mu>=0)return -1;return -b-sqrtf(D);}
static inline float hOf(int i,int n){float u=(float)i/(n-1);return u*u*TOP;}
static inline float iOf(float h,int n){return sqrtf(clampf(h/TOP,0,1))*(n-1);}
// mu index: finer round the horizon
static inline float muOf(int j,int n){float v=2.f*j/(n-1)-1;return v<0?-v*v:v*v;}
static inline float jOf(float mu,int n){float v=mu<0?-sqrtf(-mu):sqrtf(mu);return (v+1)*.5f*(n-1);}
static void transLUT(void){
#pragma omp parallel for
 for(int i=0;i<TH;i++)for(int j=0;j<TM;j++){float r=A_.R+hOf(i,TH)+1,mu=muOf(j,TM);double t[3]={0,0,0};if(toGround(r,mu)>0){TR[i][j][0]=TR[i][j][1]=TR[i][j][2]=0;continue;}
  float L=toTop(r,mu);int N=400;float p=0;for(int k=0;k<N;k++){float q=L*sq((k+1.f)/N),s=.5f*(p+q),ds=q-p;p=q;float h=sqrtf(r*r+s*s+2*r*s*mu)-A_.R,a,b,c;dens(h,&a,&b,&c);for(int w=0;w<3;w++)t[w]+=ds*(a*A_.ray[w]+b*(A_.hs[w]+A_.ha[w])+c*A_.oz[w]);}
  for(int w=0;w<3;w++)TR[i][j][w]=exp(-t[w]);}
}
static inline void lut(const float*T,int nh,int nm,float h,float mu,float*o){float a=iOf(h,nh),b=jOf(mu,nm);int i=(int)a,j=(int)b;if(i>nh-2)i=nh-2;if(j>nm-2)j=nm-2;if(j<0)j=0;a-=i;b-=j;const float*p=T+(i*nm+j)*3,*q=p+nm*3;for(int w=0;w<3;w++)o[w]=(p[w]*(1-b)+p[w+3]*b)*(1-a)+(q[w]*(1-b)+q[w+3]*b)*a;}
static inline void sunT(float h,float mu,float*o){lut(&TR[0][0][0],TH,TM,h,mu,o);}
static inline void multi(float h,float mu,float*o){lut(&MS[0][0][0],MH,MM,h,mu,o);}
static void msLUT(void){
#pragma omp parallel for collapse(2) schedule(dynamic)
 for(int i=0;i<MH;i++)for(int j=0;j<MM;j++){float r=A_.R+hOf(i,MH)+1,ms=muOf(j,MM);double L2[3]={0},F[3]={0};int K=16;
  for(int a=0;a<K;a++)for(int b=0;b<2*K;b++){float ct=1-2*(a+.5f)/K,st=sqrtf(1-ct*ct),ph=PI*(b+.5f)/K;float cs=ct*ms+st*cosf(ph)*sqrtf(1-ms*ms);float g=toGround(r,ct),L=g>0?g:toTop(r,ct);float T[3]={1,1,1};int N=40;float p=0;
   for(int k=0;k<N;k++){float q=L*sq((k+1.f)/N),s=.5f*(p+q),ds=q-p;p=q;float rr=sqrtf(r*r+s*s+2*r*s*ct),h=rr-A_.R,ro,mi,oz;dens(h,&ro,&mi,&oz);float mus=(r*ms+s*cs)/rr,sT[3];sunT(h,mus,sT);
    for(int w=0;w<3;w++){float sR=ro*A_.ray[w],sM=mi*A_.hs[w],e=sR+sM+mi*A_.ha[w]+oz*A_.oz[w],tr=expf(-e*ds),in=e>1e-12f?(1-tr)/e:ds;L2[w]+=T[w]*(sR+sM)*in*sT[w]*.0795775f;F[w]+=T[w]*(sR+sM)*in;T[w]*=tr;}}
   if(g>0){float sT[3],rr=A_.R,mus=(r*ms+L*cs)/rr;sunT(0,mus,sT);for(int w=0;w<3;w++)L2[w]+=T[w]*sT[w]*fmaxf(mus,0)*A_.ground[w]/PI;}}
  int n=2*K*K;for(int w=0;w<3;w++)MS[i][j][w]=(L2[w]/n)/(1-fminf(F[w]/n,.98f));}
}
