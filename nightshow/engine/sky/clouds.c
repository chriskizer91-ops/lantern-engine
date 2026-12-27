// THE CLOUDS, and the picture of the whole sky. Two kinds:
//  heaps  - cumulus and towers. Python hands over balls (big ones, smaller ones growing out of them, smaller ones out of
//           those); here they become a block of distances to the cloud's skin, the skin is carved with cell noise down to
//           the size of a dot, and light is followed through it: sunlight that the air has already reddened, its own
//           shadow, the shadows of its neighbours, and the light of the whole sky and the ground round about it.
//  sheets - cirrus and altocumulus: thin curved layers with a drawn pattern (also from Python), marched through.
// Then everything is put behind the air that lies in front of it.
#include "air.c"
#include <stdint.h>
typedef unsigned U;
static inline U h32(U x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;return x^(x>>16);}
static inline float rnd(U*s){*s=h32(*s+0x9e3779b9U);return (*s>>8)*(1.f/16777216.f);}
static inline float dot3(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
/* ---------- noise: a cube of 128 dots with 8 cells across, that fits on to itself ---------- */
#define NV 128
static float*Wn,*Gn;
void noise_make(void){if(Wn)return;Wn=malloc(NV*NV*NV*4);Gn=malloc(NV*NV*NV*4);static float P[8][8][8][3],Q[8][8][8][3];U s=77;for(int i=0;i<512;i++)for(int k=0;k<3;k++){P[i>>6][i>>3&7][i&7][k]=rnd(&s);}
  for(int i=0;i<512;i++){float c=2*rnd(&s)-1,a=6.2832f*rnd(&s),q=sqrtf(1-c*c);float*g=Q[i>>6][i>>3&7][i&7];g[0]=q*cosf(a);g[1]=c;g[2]=q*sinf(a);}double mw=0;
#pragma omp parallel for reduction(+:mw)
  for(int z=0;z<NV;z++)for(int y=0;y<NV;y++)for(int x=0;x<NV;x++){float p[3]={z/16.f,y/16.f,x/16.f};int c[3]={z/16,y/16,x/16};float b=9;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){int a=c[0]+i,e=c[1]+j,f=c[2]+k;float*o=P[a&7][e&7][f&7];float u=a+o[0]-p[0],v=e+o[1]-p[1],w=f+o[2]-p[2],d=u*u+v*v+w*w;if(d<b)b=d;}
    float W=1-fminf(b,1.2f);Wn[(z*NV+y)*NV+x]=W;mw+=W;
    float f[3],w[3],g=0;for(int k=0;k<3;k++){f[k]=p[k]-c[k];w[k]=f[k]*f[k]*f[k]*(f[k]*(6*f[k]-15)+10);}for(int i=0;i<2;i++)for(int j=0;j<2;j++)for(int k=0;k<2;k++){float*q=Q[(c[0]+i)&7][(c[1]+j)&7][(c[2]+k)&7];g+=(i?w[0]:1-w[0])*(j?w[1]:1-w[1])*(k?w[2]:1-w[2])*(q[0]*(f[0]-i)+q[1]*(f[1]-j)+q[2]*(f[2]-k));}Gn[(z*NV+y)*NV+x]=g*1.6f;}
  mw/=NV*NV*NV;for(int i=0;i<NV*NV*NV;i++)Wn[i]-=mw;}
static inline float vol(const float*V,float x,float y,float z){x*=16;y*=16;z*=16;float X=floorf(x),Y=floorf(y),Z=floorf(z);x-=X;y-=Y;z-=Z;int i=(int)X&127,j=(int)Y&127,k=(int)Z&127,i1=(i+1)&127,j1=((j+1)&127)*NV,k1=((k+1)&127)*NV*NV;j*=NV;k*=NV*NV;
  float a=V[k+j+i]+(V[k+j+i1]-V[k+j+i])*x,b=V[k+j1+i]+(V[k+j1+i1]-V[k+j1+i])*x,c=V[k1+j+i]+(V[k1+j+i1]-V[k1+j+i])*x,d=V[k1+j1+i]+(V[k1+j1+i1]-V[k1+j1+i])*x;a+=(b-a)*y;c+=(d-c)*y;return a+(c-a)*z;}

/* ---------- light in cloud droplets: how much goes on forward (a fit to true droplets, its needle blunted) ---------- */
static float P1T[1025];
static float Blunt=0;void phase_blunt(float b){Blunt=b;} /* 0 as it is; 1 the needle is gone: for a moon, whose glare would burn every edge near it white */
static void phase_make(void){double t=0;for(int i=0;i<=1024;i++){float x=i/1024.f,c=1-2*x*x;P1T[i]=.55f*(Blunt>0?mixf(hg(c,.93f),hg(c,.78f),Blunt):hg(c,.93f))+.33f*hg(c,.72f)+.12f*hg(c,-.25f);}}
static inline float ph1(float c){float x=sqrtf(cl((1-c)*.5f,0,1))*1024;int i=x;if(i>1023)i=1023;return P1T[i]+(P1T[i+1]-P1T[i])*(x-i);}
static inline float ph2(float c){return .7f*hg(c,.55f)+.3f*hg(c,-.12f);}
/* what a grain of cloud gives off, for each unit of sunlight, under t of cloud on the sun's side: straight on, a few bounces, many */
static inline float glow(float c,float t){return ph1(c)*expf(-t)+.62f*ph2(c)*expf(-.40f*t)+(1+.25f*c)*(2.35f/(4*PI))*expf(-.012f*t)/(1+.105f*t);}

/* ---------- a lamp in place of the sun (the last rose of a dusk, the moon) ---------- */
/* az, el: where it stands (radians); lo, hi: its light 0.5 km and 6 km up; m0, m1: where it has set and where it stands free (sine of its height, seen from the cloud) */
void lamp_set(float az,float el,const float*lo,const float*hi,float m0,float m1){A.s[0]=cosf(el)*cosf(az);A.s[1]=sinf(el);A.s[2]=cosf(el)*sinf(az);A.mu=sinf(el);
  for(int j=0;j<EH;j++)for(int i=0;i<EW;i++){float h=14.f*j/(EH-1),mu=mixf(-.07f,.12f,i/(EW-1.f)),t=ss(.5f,6.f,h),g=ss(m0,m1,mu);for(int k=0;k<3;k++)Etab[(j*EW+i)*3+k]=mixf(lo[k],hi[k],t)*g;}}
/* lightning inside the heaps: places in the world (km), light (three colours), how big the glowing middle is (km) */
static float Bolt[16][7];static int nBolt=0;void bolts_set(const float*p,int n){nBolt=n>16?16:n;memcpy(Bolt,p,nBolt*28);}

/* ---------- heaps ---------- */
typedef struct{float C[3],X[3],Y[3],Z[3],lo[3],hi[3],h;int n[3],m[3];float*sd,*tau,*amb;float feat,amp,sig,width,off[3],wisp,base,dist,s[3],mu,rad,az;int oct;}Heap;
static Heap He[512];static int nH=0;
void heaps_clear(void){for(int i=0;i<nH;i++){free(He[i].sd);free(He[i].tau);free(He[i].amb);}nH=0;}
static inline float grid(const float*V,const int*n,const float*lo,float ih,const float*q){float x=(q[0]-lo[0])*ih,y=(q[1]-lo[1])*ih,z=(q[2]-lo[2])*ih;x=cl(x,0,n[0]-1.001f);y=cl(y,0,n[1]-1.001f);z=cl(z,0,n[2]-1.001f);int i=x,j=y,k=z;x-=i;y-=j;z-=k;const float*p=V+(size_t)(k*n[1]+j)*n[0]+i;int a=n[0],b=n[0]*n[1];
  float c=p[0]+(p[1]-p[0])*x,d=p[a]+(p[a+1]-p[a])*x,e=p[b]+(p[b+1]-p[b])*x,f=p[a+b]+(p[a+b+1]-p[a+b])*x;c+=(d-c)*y;e+=(f-e)*y;return c+(e-c)*z;}
static inline float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;}
/* az, distance, balls (x away from us, y up, z across, r, squash), how fine the grid is; feat: size of the biggest carved bumps (km), amp how deep, sig: thickness (1/km), width of the soft skin */
void heap_add(float az,float dist,const float*B,int nb,float h,float feat,float amp,float sig,float width,float base,float wisp,U seed){
  if(nH>=512)return;Heap*H=He+nH++;memset(H,0,sizeof*H);float f=dist/A.Rg,ca=cosf(az),sa=sinf(az),sf=sinf(f),cf=cosf(f);
  float Y[3]={sf*ca,cf,sf*sa},X[3]={cf*ca,-sf,cf*sa},Z[3]={-sa,0,ca};for(int k=0;k<3;k++){H->Y[k]=Y[k];H->X[k]=X[k];H->Z[k]=Z[k];H->C[k]=Y[k]*A.Rg-(k==1?A.Rg:0);}
  H->s[0]=dot3(X,A.s);H->s[1]=dot3(Y,A.s);H->s[2]=dot3(Z,A.s);H->mu=H->s[1];H->dist=dist;H->az=az;H->feat=feat;H->amp=amp;H->sig=sig;H->width=width;H->base=base;H->wisp=wisp;H->h=h;U s=seed*7919+13;for(int k=0;k<3;k++)H->off[k]=8*rnd(&s);
  float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9},m=feat*amp*1.6f+2.5f*h;for(int i=0;i<nb;i++){const float*b=B+i*5;for(int k=0;k<3;k++){float r=b[3]*(k==1?b[4]:1);lo[k]=fminf(lo[k],b[k]-r);hi[k]=fmaxf(hi[k],b[k]+r);}}lo[1]=fmaxf(lo[1],base);
  size_t N=1;for(int k=0;k<3;k++){lo[k]-=m;hi[k]+=m;H->n[k]=(int)ceilf((hi[k]-lo[k])/h)+1;if(H->n[k]>420)H->n[k]=420;N*=H->n[k];H->lo[k]=lo[k];H->hi[k]=lo[k]+(H->n[k]-1)*h;}{float x=fmaxf(-lo[0],hi[0]),z=fmaxf(-lo[2],hi[2]);H->rad=sqrtf(x*x+z*z);}
  float*V=H->sd=malloc(N*4);float far=m+4*h;int*n=H->n;for(size_t i=0;i<N;i++)V[i]=far;
#pragma omp parallel for schedule(dynamic,2)
  for(int k=0;k<n[2];k++){float z=lo[2]+k*h;for(int i=0;i<nb;i++){const float*b=B+i*5;float R=b[3]+far,dz=z-b[2];if(fabsf(dz)>R)continue;int x0=cl((b[0]-R-lo[0])/h,0,n[0]),x1=cl((b[0]+R-lo[0])/h+1,0,n[0]),y0=cl((b[1]-R-lo[1])/h,0,n[1]),y1=cl((b[1]+R-lo[1])/h+1,0,n[1]);float sy=b[4],isy=1/sy,ks=.16f*b[3]+.02f,mn=fminf(1,sy);
      for(int j=y0;j<y1;j++){float dy=(lo[1]+j*h-b[1])*isy,q=dy*dy+dz*dz;float*v=V+(size_t)(k*n[1]+j)*n[0];for(int x=x0;x<x1;x++){float dx=lo[0]+x*h-b[0],d=(sqrtf(dx*dx+q)-b[3])*mn;v[x]=smin(v[x],d,ks);}}}
    /* the coarse lumps are carved here once, and the flat bottom cut */
    for(int j=0;j<n[1];j++)for(int x=0;x<n[0];x++){float*v=V+(size_t)(k*n[1]+j)*n[0]+x;if(*v>=far)continue;float p[3]={lo[0]+x*h,lo[1]+j*h,z},f=1/(feat*2.1f),e=vol(Wn,p[0]*f+H->off[0],p[1]*f+H->off[1],p[2]*f+H->off[2]);*v-=feat*2.1f*amp*.62f*e;
      float g=base+.10f*feat*vol(Gn,p[0]*f*2,3.3f,p[2]*f*2)-p[1];float a=*v,kk=.12f*feat+.02f,hh=fmaxf(kk-fabsf(a-g),0)/kk;*v=fmaxf(a,g)+hh*hh*kk*.25f;}}
}
/* distance to the carved skin from the block's distance; oct: how many sizes of bumps */
static inline float carve(const Heap*H,const float*q,float sd,int oct,float*ao){float f=1/H->feat,a=H->feat*H->amp,x=q[0]*f+H->off[1],y=q[1]*f+H->off[2],z=q[2]*f+H->off[0],e=0,w1=0;for(int o=0;o<oct;o++){float W=vol(Wn,x,y,z);if(o<2)w1+=W*(o?.6f:1);e+=a*W;a*=.54f;float t=x;x=y*2.03f+3.17f;y=z*2.03f+1.71f;z=t*2.03f+5.3f;}
  if(H->wisp>0){float g=vol(Gn,q[0]*f*1.3f+2,q[1]*f*1.9f,q[2]*f*1.3f)+.5f*vol(Gn,q[0]*f*3.1f,q[1]*f*4.3f+4,q[2]*f*3.1f);sd+=H->wisp*H->feat*g*ss(H->base+1.6f*H->feat,H->base,q[1]);}
  if(ao)*ao=cl(.80f+.62f*w1,.30f,1.12f);return sd-e;}
static inline float band(const Heap*H){return H->feat*H->amp*(1.0f+H->wisp)+.01f;}
static inline float soft(const Heap*H,float sd){return cl(.35f-sd/H->width*.6f,0,1)*H->sig;}
static inline int box(const Heap*H,const float*o,const float*d,float*t0,float*t1){float a=*t0,b=*t1;for(int k=0;k<3;k++){float i=1/(fabsf(d[k])<1e-7f?1e-7f:d[k]),u=(H->lo[k]-o[k])*i,v=(H->hi[k]-o[k])*i;if(u>v){float w=u;u=v;v=w;}a=fmaxf(a,u);b=fminf(b,v);}*t0=a;*t1=b;return a<b;}
/* cloud on the way from a place (in the world) toward the sun, through one heap */
static float through(const Heap*H,const float*p,int steps){float r[3]={p[0]-H->C[0],p[1]-H->C[1],p[2]-H->C[2]},o[3]={dot3(r,H->X),dot3(r,H->Y),dot3(r,H->Z)},t0=0,t1=1e4;if(!box(H,o,H->s,&t0,&t1))return 0;float dt=(t1-t0)/steps,t=0,ih=1/H->h;for(int i=0;i<steps;i++){float s=t0+(i+.5f)*dt,q[3]={o[0]+H->s[0]*s,o[1]+H->s[1]*s,o[2]+H->s[2]*s};t+=soft(H,grid(H->sd,H->n,H->lo,ih,q))*dt;}return t;}
static inline int near_(const Heap*H,const float*p,float*tt){/* does the way to the sun pass this heap at all? */float r[3]={H->C[0]-p[0],H->C[1]-p[1],H->C[2]-p[2]},t=dot3(r,A.s);if(t<-H->rad)return 0;float q=0;for(int k=0;k<3;k+=2){float e=r[k]-A.s[k]*t;q+=e*e;}*tt=t;return q<H->rad*H->rad;}
/* shadows and skylight, worked out once for every heap */
#define ND 22
void heaps_light(void){static float D[ND][3],W[ND];for(int k=0;k<ND;k++){float c=1-2*(k+.5f)/ND,a=k*2.399963f,q=sqrtf(1-c*c);D[k][0]=q*cosf(a);D[k][1]=c;D[k][2]=q*sinf(a);W[k]=1.f/ND;}
  /* how bright the ground is, seen from the air: sky and sun on it, and the sky it mirrors */
  float G[3]={0,0,0},su[3];for(int j=0;j<16;j++)for(int i=0;i<32;i++){float y=(j+.5f)/16,v=sqrtf(asinf(y)*2/PI),c[3];clearAt(PI*(i+.5f)/32,v,c);for(int k=0;k<3;k++)G[k]+=c[k]*y*2*PI/512;}sunOn(0,A.mu,su);for(int k=0;k<3;k++)G[k]=(G[k]+su[k]*fmaxf(A.mu,0))*A.alb/PI;
  for(int a=0;a<nH;a++){Heap*H=He+a;int*m=H->m;for(int k=0;k<3;k++)m[k]=(H->n[k]+1)/2+1;size_t N=(size_t)m[0]*m[1]*m[2];H->tau=malloc(N*4);H->amb=malloc(N*16);float h2=2*H->h,ih=1/H->h,diag=0;for(int k=0;k<3;k++)diag+=(H->hi[k]-H->lo[k])*(H->hi[k]-H->lo[k]);diag=sqrtf(diag);
    float Dc[ND][3];for(int k=0;k<ND;k++){/* the heap's own sky: its up is not our up, but near enough */if(D[k][1]>0){float w[3];for(int c=0;c<3;c++)w[c]=H->X[c]*D[k][0]+H->Y[c]*D[k][1]+H->Z[c]*D[k][2];float az=atan2f(w[2],w[0]),dl=az-PI;while(dl<-PI)dl+=2*PI;clearAt(dl,sqrtf(asinf(D[k][1])*2/PI),Dc[k]);}else for(int c=0;c<3;c++){float e[3];memcpy(e,G,12);Dc[k][c]=e[c];}}
    int nb=0,B[512];for(int b=0;b<nH;b++){float r[3]={He[b].C[0]-H->C[0],He[b].C[1]-H->C[1],He[b].C[2]-H->C[2]},t=r[0]*A.s[0]+r[2]*A.s[2],R=He[b].rad+H->rad;if(b!=a&&t>-R&&t<340&&r[0]*r[0]+r[2]*r[2]-t*t<R*R)B[nb++]=b;}
#pragma omp parallel for schedule(dynamic,1)
    for(int k=0;k<m[2];k++)for(int j=0;j<m[1];j++)for(int i=0;i<m[0];i++){size_t I=(size_t)(k*m[1]+j)*m[0]+i;float q[3]={H->lo[0]+i*h2,H->lo[1]+j*h2,H->lo[2]+k*h2},sd=grid(H->sd,H->n,H->lo,ih,q);float*am=H->amb+I*4;am[0]=am[1]=am[2]=0;am[3]=1;H->tau[I]=0;if(sd>band(H)+3.5f*H->h)continue;if(sd<-(.14f+5*H->h)){H->tau[I]=60;continue;}/* too deep to be seen */
      float t=0,o=.4f*H->h;for(;o<diag;){float p[3]={q[0]+H->s[0]*o,q[1]+H->s[1]*o,q[2]+H->s[2]*o};if(p[0]<H->lo[0]||p[1]<H->lo[1]||p[2]<H->lo[2]||p[0]>H->hi[0]||p[1]>H->hi[1]||p[2]>H->hi[2])break;float d=grid(H->sd,H->n,H->lo,ih,p),st=d>H->width?d*.8f:H->h*.8f;t+=soft(H,d)*(d>H->width?0:st);o+=st;if(t>400)break;}H->tau[I]=t;
      for(int c=0;c<ND;c++){float t=0,o=.8f*H->h,g=1.0f*H->h;while(o<diag){float p[3]={q[0]+D[c][0]*o,q[1]+D[c][1]*o,q[2]+D[c][2]*o};if(p[0]<H->lo[0]||p[1]<H->lo[1]||p[2]<H->lo[2]||p[0]>H->hi[0]||p[1]>H->hi[1]||p[2]>H->hi[2])break;t+=soft(H,grid(H->sd,H->n,H->lo,ih,p))*g;o+=g;g*=1.25f;if(t>90)break;}float w=W[c]*(.72f*expf(-.42f*t)+.28f/(1+.16f*t));for(int e=0;e<3;e++)am[e]+=Dc[c][e]*w;}
      if(nb){float p[3];for(int c=0;c<3;c++)p[c]=H->C[c]+H->X[c]*q[0]+H->Y[c]*q[1]+H->Z[c]*q[2];float x=0,tt;for(int b=0;b<nb&&x<30;b++)if(near_(He+B[b],p,&tt))x+=through(He+B[b],p,22);am[3]=expf(-.55f*x);}}}}
static inline void grid4(const Heap*H,const float*q,float*o){const int*n=H->m;float ih=.5f/H->h,x=cl((q[0]-H->lo[0])*ih,0,n[0]-1.001f),y=cl((q[1]-H->lo[1])*ih,0,n[1]-1.001f),z=cl((q[2]-H->lo[2])*ih,0,n[2]-1.001f);int i=x,j=y,k=z;x-=i;y-=j;z-=k;const float*p=H->amb+((size_t)(k*n[1]+j)*n[0]+i)*4;int a=n[0]*4,b=n[0]*n[1]*4;for(int c=0;c<4;c++,p++){float d=p[0]+(p[4]-p[0])*x,e=p[a]+(p[a+4]-p[a])*x,f=p[b]+(p[b+4]-p[b])*x,g=p[a+b]+(p[a+b+4]-p[a+b])*x;d+=(e-d)*y;f+=(g-f)*y;o[c]=d+(f-d)*z;}}
static void heap_ray(const Heap*H,const float*d,float c,float px,float jit,float*col,float*Tr,float*tm){
  float o[3]={-dot3(H->C,H->X),-dot3(H->C,H->Y),-dot3(H->C,H->Z)},e[3]={dot3(d,H->X),dot3(d,H->Y),dot3(d,H->Z)},t0=.05f,t1=1e4;if(!box(H,o,e,&t0,&t1))return;float ih=1/H->h,bd=band(H),w=0,T=1,foot=fmaxf(px*H->dist,.006f);int oct=2+(int)cl(log2f(H->feat/(2.2f*foot)),0,H->oct?H->oct:5);float mn=cl(.55f*foot,.35f*H->width,H->h),t=t0+mn*jit,in=mn;int empty=0;
  float BL[16][3];for(int b=0;b<nBolt;b++){float r[3]={Bolt[b][0]-H->C[0],Bolt[b][1]-H->C[1],Bolt[b][2]-H->C[2]};BL[b][0]=dot3(r,H->X);BL[b][1]=dot3(r,H->Y);BL[b][2]=dot3(r,H->Z);}
  while(t<t1&&T>.004f){float q[3]={o[0]+e[0]*t,o[1]+e[1]*t,o[2]+e[2]*t},sd=grid(H->sd,H->n,H->lo,ih,q);if(sd>bd+H->width){t+=fmaxf((sd-bd)*.85f,mn);in=mn;continue;}
    float ao,s=carve(H,q,sd,oct,&ao),sg=soft(H,s);if(sg<=.01f*H->sig){t+=cl(s*.5f,mn,H->h*2);in=mn;continue;}
    /* cloud: look toward the sun from here, finely at first, then what the block knows */
    float ts=0,l=0,dl=mn*1.3f;for(int k=0;k<5;k++){float g=l+dl*.5f,p[3]={q[0]+H->s[0]*g,q[1]+H->s[1]*g,q[2]+H->s[2]*g};ts+=soft(H,carve(H,p,grid(H->sd,H->n,H->lo,ih,p),oct>3&&k<3?oct-1:3,0))*dl;l+=dl;dl*=1.7f;}
    {float p[3]={q[0]+H->s[0]*l,q[1]+H->s[1]*l,q[2]+H->s[2]*l};int in_=1;for(int k=0;k<3;k++)if(p[k]<H->lo[k]||p[k]>H->hi[k])in_=0;if(in_)ts+=grid(H->tau,H->m,H->lo,.5f*ih,p);}
    float am[4],E[3];grid4(H,q,am);sunOn(q[1],H->mu,E);float g=glow(c,ts)*am[3],ds=in,x=expf(-sg*ds),k=T*(1-x);for(int i=0;i<3;i++)col[i]+=k*(E[i]*g+am[i]*2.15f*ao);w+=k*t;
    /* light from inside: it wanders out from lump to lump, and what lies in its way holds it back */
    for(int b=0;b<nBolt;b++){float v[3]={BL[b][0]-q[0],BL[b][1]-q[1],BL[b][2]-q[2]},r=sqrtf(dot3(v,v))+1e-4f,rc=Bolt[b][6];if(r>30)continue;float tb=0,l=0,dl=mn*1.5f,ir=1/r;for(int m=0;m<9&&l<r;m++){float g_=l+dl*.5f,p[3]={q[0]+v[0]*ir*g_,q[1]+v[1]*ir*g_,q[2]+v[2]*ir*g_},sd_=grid(H->sd,H->n,H->lo,ih,p);tb+=(m<4?soft(H,carve(H,p,sd_,3,0)):soft(H,sd_))*fminf(dl,r-l);l+=dl;dl*=1.7f;}
      float f=k*expf(-.034f*tb)/(1+.05f*tb)*expf(-r/3.2f)/(r*r+rc*rc)*(.55f+.45f*ao);for(int i=0;i<3;i++)col[i]+=f*Bolt[b][3+i]*expf(-r*(i==0?.045f:i==1?.028f:.0f));}T*=x;t+=ds;in=fminf(in*1.22f,H->h*1.2f);}
  *Tr=T;*tm=T<1?w/(1-T):t0;}

/* ---------- sheets ---------- */
typedef struct{int type;const float*tex;int n;float size,h,thick,sig,turn,gain,far;float s[3];float at[4];}Sheet;static Sheet Sh[8];static int nS=0;void sheets_clear(void){nS=0;}
/* type 0: thin streaks (cirrus), 1: lumps in rows (altocumulus). tex: n x n, how much cloud, repeats every size km; cirrus has a second n x n after it, fine threads, repeating three times as often */
void sheet_add(int type,const float*tex,int n,float size,float h,float thick,float sig,float turn,float far){Sheet*S=Sh+nS++;S->type=type;S->tex=tex;S->n=n;S->size=size;S->h=h;S->thick=thick;S->sig=sig;S->turn=turn;S->far=far;S->s[0]=S->s[1]=S->s[2]=1;S->at[3]=0;}
/* the last sheet only stands round one place: x z (km), whole within r0, gone at r1 */
void sheet_where(float x,float z,float r0,float r1){float*a=Sh[nS-1].at;a[0]=x;a[1]=z;a[2]=r0;a[3]=r1;}
/* the sunlight on the last sheet, reddened by hand: seen from below at sunset */
void sheet_tint(float r,float g,float b){float*s=Sh[nS-1].s;s[0]=r;s[1]=g;s[2]=b;}
static inline float tex2(const float*T,int n,float x,float y){x-=floorf(x);y-=floorf(y);x=x*n;y=y*n;int i=x,j=y;x-=i;y-=j;i%=n;j%=n;int i1=(i+1)%n,j1=(j+1)%n;const float*a=T+(size_t)j*n,*b=T+(size_t)j1*n;/* smooth, so that no dots show overhead */x=x*x*(3-2*x)*.5f+x*.5f;y=y*y*(3-2*y)*.5f+y*.5f;return (a[i]*(1-x)+a[i1]*x)*(1-y)+(b[i]*(1-x)+b[i1]*x)*y;}
static inline float sheetD(const Sheet*S,const float*p,float h,float foot){float ca=cosf(S->turn),sa=sinf(S->turn),x=(p[0]*ca+p[2]*sa)/S->size,y=(-p[0]*sa+p[2]*ca)/S->size,u=(h-S->h)/S->thick;/* u -1..1 */
  float in=1;if(S->at[3]>0){float dx=p[0]-S->at[0],dz=p[2]-S->at[1];in=ss(S->at[3],S->at[2],sqrtf(dx*dx+dz*dz)+.25f*S->at[3]*vol(Gn,p[0]*.021f,.4f,p[2]*.021f));if(in<=0)return 0;}
  if(S->type==0){float a=tex2(S->tex,S->n,x,y),f=1-ss(.02f,.3f,foot);if(f>0){float b=tex2(S->tex+(size_t)S->n*S->n,S->n,x*3.1f+.37f,y*3.1f+.11f);a*=mixf(1,.30f+.70f*b,f);f=1-ss(.006f,.09f,foot);if(f>0){b=tex2(S->tex+(size_t)S->n*S->n,S->n,x*9.7f+.71f,y*9.7f+.23f);a*=mixf(1,.55f+.45f*b,f);}}return a*fmaxf(0,1-u*u)*in;}
  float a=tex2(S->tex,S->n,x,y)*mixf(.15f,1,in)-.35f*(1-in);if(a<=0)return 0;float v=u<0?-u*1.7f:u,d=a*.95f-v;if(d<-.35f)return 0;float f=1-ss(.06f,.35f,foot);if(f>0){float q=1/(S->thick*1.5f);d+=f*.42f*(vol(Wn,p[0]*q,h*q,p[2]*q)+.5f*vol(Wn,p[0]*q*2.1f+3,h*q*2.1f,p[2]*q*2.1f));}return cl(d*2.2f,0,1);}
static void sheet_ray(const Sheet*S,const float*d,float c,float px,float jit,float*col,float*Tr,float*tm,const float*up,const float*dn){
  float R=A.Rg,mu=d[1],a=S->h-S->thick,b=S->h+S->thick,t0=-R*mu+sqrtf(R*R*(mu*mu-1)+(R+a)*(R+a)),t1=-R*mu+sqrtf(R*R*(mu*mu-1)+(R+b)*(R+b));if(t0>S->far)return;if(t1>S->far*1.2f)t1=S->far*1.2f;int N=S->type==0?10:34;float dt=(t1-t0)/N,T=1,w=0;*tm=t0;float fade=1-ss(S->far*.6f,S->far,t0);
  float am=0;for(int i=0;i<N&&T>.01f;i++){float t=t0+(i+jit)*dt,p[3]={d[0]*t,d[1]*t,d[2]*t},h=p[1]+(p[0]*p[0]+p[2]*p[2])/(2*(R+p[1])),foot=px*t/fmaxf(mu,.04f)*.5f,s=sheetD(S,p,h,foot);if(s<=.002f)continue;float sg=s*S->sig*fade;
    float r=1/(R+h),ms=(p[0]*A.s[0]+(p[1]+R)*A.s[1]+p[2]*A.s[2])*r,E[3];sunOn(h,ms,E);for(int c_=0;c_<3;c_++)E[c_]*=S->s[c_];float ts=0;
    if(S->type==0)ts=.30f*sg*S->thick/fmaxf(fabsf(ms),.16f);else{float l=0,dl=S->thick*.16f;for(int k=0;k<7;k++){float g=l+dl*.5f,q[3]={p[0]+A.s[0]*g,p[1]+A.s[1]*g,p[2]+A.s[2]*g},hh=q[1]+(q[0]*q[0]+q[2]*q[2])/(2*(R+q[1]));ts+=sheetD(S,q,hh,foot)*S->sig*dl;l+=dl;dl*=1.55f;}}
    float g=S->type==0?2.1f*((ph1(c)*.75f+.25f*ph2(c)+.055f)*expf(-ts)+.045f*expf(-.2f*ts)):glow(c,ts),u=(h-S->h)/S->thick*.5f+.5f,x=expf(-sg*dt),k=T*(1-x);for(int j=0;j<3;j++)col[j]+=k*(E[j]*g+(up[j]*mixf(.55f,1.f,u)+dn[j]*mixf(.45f,.1f,u))*(S->type==0?.7f:1.f));w+=k*t;T*=x;}
  *Tr=T;if(T<1)*tm=w/(1-T);}

/* ---------- shadows of the clouds in the hazy air: beams ---------- */
#define BK 9
static float*Beam;static int BW=1440,BH=160;static const float BT[BK]={5,12,24,42,68,105,155,230,330};
typedef struct{const float*d;const int*B;int nb;}BA;
static float beamShade(float t,void*v){BA*b=v;if(t>330)return 1;float p[3]={b->d[0]*t,b->d[1]*t,b->d[2]*t},x=0,tt;for(int i=0;i<b->nb&&x<12;i++){const Heap*H=He+b->B[i];if(near_(H,p,&tt))x+=through(H,p,9);}return .08f+.92f*expf(-.5f*x);}
/* what the shadows take away from the light in the air, up to nine distances */
void beams(int on){free(Beam);Beam=0;if(!on||!nH)return;Beam=calloc((size_t)BW*BH*BK*3,4);int B[512];for(int i=0;i<nH;i++)B[i]=i;
#pragma omp parallel for schedule(dynamic,1)
  for(int j=0;j<BH;j++)for(int i=0;i<BW;i++){float v=(float)j/(BH-1)*.75f,d[3],o[BK*6],o0[BK*6];dirOf(2*PI*(i+.5f)/BW,v*v*PI/2,d);BA b={d,B,nH};S L,T;ray(d,331,72,&L,&T,beamShade,&b,o,BT,BK);ray(d,331,72,&L,&T,0,0,o0,BT,BK);for(int k=0;k<BK;k++)for(int c=0;c<3;c++)Beam[((size_t)(j*BW+i)*BK+k)*3+c]=fminf(0,o[k*6+c]-o0[k*6+c]);}}
static inline void beamAt(float u,float v,float t,float*o){float z=0;int k=BK-2;if(t<BT[0]){k=0;z=-1;}else if(t<BT[BK-1]){k=0;while(t>BT[k+1])k++;z=(t-BT[k])/(BT[k+1]-BT[k]);}else z=1;float g=1;if(z<0){g=t/BT[0];z=0;}g*=1-ss(.6f,.75f,v);if(g<=0){o[0]=o[1]=o[2]=0;return;}
  float x=u*BW-.5f,y=cl(v/.75f*(BH-1),0,BH-1);if(x<0)x+=BW;int i=x,j=y;if(j>BH-2)j=BH-2;x-=i;y-=j;i%=BW;int i1=(i+1)%BW,m=BK*3;const float*a=Beam+(size_t)j*BW*m+k*3,*b=a+BW*m;for(int c=0;c<3;c++){float p=(a[i*m+c]*(1-x)+a[i1*m+c]*x)*(1-y)+(b[i*m+c]*(1-x)+b[i1*m+c]*x)*y,q=(a[i*m+c+3]*(1-x)+a[i1*m+c+3]*x)*(1-y)+(b[i*m+c+3]*(1-x)+b[i1*m+c+3]*x)*y;o[c]=g*(p+(q-p)*z);}}

/* threads drawn out along a wind: each place gathers what lies upwind of it (cirrus). in, vx, vy: n x n, repeating. 16 steps of
   vx,vy dots, then dbl doublings: what 16 steps gathered is gathered again from where they led, twice as far each time */
void streaks(float*out,const float*in,const float*vx,const float*vy,int n,int dbl,float fade){size_t N=(size_t)n*n;float*X=malloc(N*4),*Y=malloc(N*4),*X2=malloc(N*4),*Y2=malloc(N*4),*O2=malloc(N*4),W=0;for(int k=0;k<16;k++)W+=expf(-k/fade);
#pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<n;j++)for(int i=0;i<n;i++){float x=(i+.5f)/n,y=(j+.5f)/n,x0=x,y0=y,a=0;for(int k=0;k<16;k++){a+=tex2(in,n,x,y)*expf(-k/fade);float u=tex2(vx,n,x,y),v=tex2(vy,n,x,y);x-=u/n;y-=v/n;}size_t I=(size_t)j*n+i;out[I]=a;X[I]=x-x0;Y[I]=y-y0;}
  float m=16;for(int d=0;d<dbl;d++,m*=2){float e=expf(-m/fade);
#pragma omp parallel for schedule(dynamic,4)
    for(int j=0;j<n;j++)for(int i=0;i<n;i++){size_t I=(size_t)j*n+i;float x=(i+.5f)/n+X[I],y=(j+.5f)/n+Y[I];O2[I]=out[I]+e*tex2(out,n,x,y);X2[I]=X[I]+tex2(X,n,x,y);Y2[I]=Y[I]+tex2(Y,n,x,y);}
    memcpy(out,O2,N*4);float*t=X;X=X2;X2=t;t=Y;Y=Y2;Y2=t;W*=1+e;}
  for(size_t i=0;i<N;i++)out[i]/=W;free(X);free(Y);free(X2);free(Y2);free(O2);}

/* ---------- the picture ---------- */
/* W x H, red green blue and how much of what is behind shows; back: W x H x 3 light behind the air (the Milky Way) or 0; lim: nothing brighter than this */
void picture(float*out,int W,int H,int spp,const float*back,float lim){phase_make();float up[3],dn[3]={0,0,0};clearAt(PI/2,.85f,up);{float su[3];sunOn(0,A.mu,su);for(int k=0;k<3;k++)dn[k]=up[k]*A.alb+su[k]*fmaxf(A.mu,0)*A.alb/PI;}
#pragma omp parallel for schedule(dynamic,2)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){float O[4]={0,0,0,0};U s=h32(i*7349+j*1000003);float v0=(j+.5f)/H,px=fmaxf(2*PI/W,PI*v0/H);int n=nH||nS?spp:1;
    for(int m=0;m<n;m++){float u=(i+(n>1?(m+rnd(&s))/n:.5f))/W,v=(j+(n>1?rnd(&s):.5f))/H,az=2*PI*u,d[3],L[3]={0,0,0},T=1,da=az-PI,cs[3];dirOf(az,v*v*PI/2,d);float c=cl(dot3(d,A.s),-1,1);clearAt(da,v,cs);if(Beam&&v<.75f){float b[3];beamAt(u,v,1e3f,b);for(int k=0;k<3;k++)cs[k]=fmaxf(cs[k]*.10f,cs[k]+b[k]);}
      /* what this line of sight meets, nearest first */
      float D[80];int id[80],q=0;for(int k=0;k<nH&&q<70;k++){Heap*G=He+k;float r=d[0]*G->C[0]+d[2]*G->C[2],e=G->C[0]*G->C[0]+G->C[2]*G->C[2],hh=d[0]*d[0]+d[2]*d[2];float a=r/sqrtf(hh);if(a<-G->rad||e-a*a>G->rad*G->rad)continue;if(d[1]*G->dist>G->hi[1]+.5f+ (G->rad)*d[1]*1.2f)continue;D[q]=G->dist;id[q++]=k;}
      for(int k=0;k<nS;k++){float R=A.Rg,a=Sh[k].h;D[q]=-R*d[1]+sqrtf(R*R*(d[1]*d[1]-1)+(R+a)*(R+a));id[q++]=1000+k;}
      for(int a=1;a<q;a++){float x=D[a];int y=id[a],b=a-1;while(b>=0&&D[b]>x){D[b+1]=D[b];id[b+1]=id[b];b--;}D[b+1]=x;id[b+1]=y;}
      float jt=rnd(&s);for(int a=0;a<q&&T>.004f;a++){float C[3]={0,0,0},Tr=1,tm=0;if(id[a]>=1000)sheet_ray(Sh+id[a]-1000,d,c,px,jt,C,&Tr,&tm,up,dn);else heap_ray(He+id[a],d,c,px,jt,C,&Tr,&tm);if(Tr>.9995f)continue;float P[6];perAt(da,v,tm,P);if(Beam&&v<.75f){float b[3];beamAt(u,v,tm,b);for(int k=0;k<3;k++)P[k]=fmaxf(P[k]*.10f,P[k]+b[k]);}for(int k=0;k<3;k++)L[k]+=T*(P[k]*(1-Tr)+P[3+k]*C[k]);T*=Tr;}
      if(back)for(int k=0;k<3;k++)cs[k]+=back[((size_t)j*W+i)*3+k];
      for(int k=0;k<3;k++)O[k]+=fmaxf(L[k]+T*cs[k],0);O[3]+=T;}
    float*o=out+((size_t)j*W+i)*4;for(int k=0;k<4;k++)O[k]/=n;gamut(O);float m=fmaxf(O[0],fmaxf(O[1],O[2]));/* the light close to the sun is held back, so that it keeps its colour */if(m>lim*.5f){float x=m/(lim*.5f)-1,y=(1+x/(1+x))/(1+x);for(int k=0;k<3;k++)O[k]*=y;}memcpy(o,O,16);}}
int heaps(void){return nH;}
void set_threads(int n){omp_set_num_threads(n);}
#include "galaxy.c"
#include "milky.c"
#include "range.c"
