// a cloud that the camera floats through, marched. axes: those of the land (x away from the Sun, z up), km.   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC cloud.c -o libcloud.so -lm
#include <math.h>
#include <stdlib.h>
#define NN 128
static const unsigned char*nz;void set_noise(const unsigned char*n){nz=n;}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float n3(float x,float y,float z){float fx=floorf(x),fy=floorf(y),fz=floorf(z);int i=(int)fx&127,j=(int)fy&127,k=(int)fz&127;x-=fx;y-=fy;z-=fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);int i1=(i+1)&127,j1=(j+1)&127,k1=(k+1)&127;
#define N(a,b,c) nz[((c)*NN+(b))*NN+(a)]
 float p=((N(i,j,k)*(1-x)+N(i1,j,k)*x)*(1-y)+(N(i,j1,k)*(1-x)+N(i1,j1,k)*x)*y)*(1-z)+((N(i,j,k1)*(1-x)+N(i1,j,k1)*x)*(1-y)+(N(i,j1,k1)*(1-x)+N(i1,j1,k1)*x)*y)*z;return p*(1/127.5f)-1;}
// what the cloud is like: z0,z1 = foot of the deck and where it is full; wisp0 = where the first scraps hang; dens = per km; haze = even mist per km; cut = how much is empty (0 full … 1 nothing); fine = strength of small shapes; size = km of the big shapes; deck = 1: has a foot, 0: everywhere
typedef struct{float z0,z1,wisp0,dens,haze,cut,fine,size,deck,ext,amb[3],sun[3],low[3],g,tmax,step0,grow,soft,hsun,skirt,nk;} Cl;
static inline float cover(const Cl*c,float z){if(c->deck<=0)return 1;float a=ss(c->z0,c->z1,z),b=.34f*ss(c->wisp0,c->z0,z);float v=a>b?a:b;if(a>0)v=b+(1-b)*a;return 1+c->deck*(v-1);}
// er: how far the cloud is worn away here (0 whole … about 1 nothing left): it lifts the value from which on there is cloud, so holes get the cloud's own torn shapes
static inline float dens(const Cl*c,float x,float y,float z,int oct,float er){float cv=cover(c,z);if(cv<=.001f)return 0;float k=14.2f/c->size;
 float w=n3(x*k*.23f+11,y*k*.23f+5,z*k*.23f+70);float xx=x+1.6f*w,yy=y+1.3f*w;
 float e=.56f*n3(xx*k,yy*k,z*k*1.25f)+.30f*n3(xx*k*2.31f+17,yy*k*2.31f+3,z*k*2.9f+9);
 if(oct>2){float d=n3(xx*k*5.7f+e*1.5f,yy*k*5.7f+40,z*k*6.9f+3);e+=c->fine*.16f*(1-2*fabsf(d));if(oct>3){d=n3(x*k*13.f+e*3,y*k*13.f+8,z*k*15.f);e+=c->fine*.085f*(1-2*fabsf(d));}if(oct>4)e+=c->fine*.045f*n3(x*k*30.f+7,y*k*30.f,z*k*33.f);}
 // e about -.8….8. cut and cover say from which value on there is cloud
 float lo=-.75f+1.55f*(c->cut+(1-cv)*(1-c->cut))+er;float q=(e-lo)/c->soft;if(q<=0)return 0;q=q>1?1:q;return c->dens*q*q*(3-2*q)*(.35f+.65f*cv);}
// the mist round it. skirt 0: even everywhere. 1: it hangs round the clouds and is worn away with them
static inline float mist(const Cl*c,float x,float y,float z,float er,float t){if(c->skirt<=0)return c->haze;float k=14.2f/c->size,w=n3(x*k*.23f+11,y*k*.23f+5,z*k*.23f+70),xx=x+1.6f*w,yy=y+1.3f*w;
 float e=.56f*n3(xx*k,yy*k,z*k*1.25f)+.30f*n3(xx*k*2.31f+17,yy*k*2.31f+3,z*k*2.9f+9),q=ss(0,.45f,e+.75f-2.4f*er);return c->haze*(1-c->skirt+c->skirt*q);}
static inline float hg(float c,float g){float d=1+g*g-2*g*c;return (1-g*g)/(d*sqrtf(d));}
static inline float rnd(unsigned i,unsigned j,unsigned s){unsigned h=i*374761393u+j*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xFFFFFF)*(1.f/16777216.f);}
void cloud(const double*e,const double*R3,double f,int w,int h,const float*sun,const Cl*c,unsigned seed,float*out,float*tr,float*dist,const float*ero,float lit,float tn,float*out1,float*tr1){
 // ero (h,w): wear in each direction, or 0. lit: how much brighter the Sun gets where the cloud is worn. tn, out1, tr1: what is nearer than tn km goes into a layer of its own, or 0
 static const float LS[6]={.35f,.9f,1.9f,3.8f,7.4f,14.f};
#pragma omp parallel for schedule(dynamic,2)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){double X=(i+.5-w*.5)/f,Y=(h*.5-j-.5)/f,r[3],m=0;for(int k=0;k<3;k++){r[k]=X*R3[k]+Y*R3[3+k]+R3[6+k];m+=r[k]*r[k];}m=1/sqrt(m);for(int k=0;k<3;k++)r[k]*=m;
  float cs=r[0]*sun[0]+r[1]*sun[1]+r[2]*sun[2],L[3]={0,0,0},T=1,D=0,W=0;
  float p1=.72f*hg(cs,c->g)+.28f*hg(cs,-.18f),p2=.72f*hg(cs,c->g*.55f)+.28f*hg(cs,-.1f),p3=1;
  float E0=ero?ero[(size_t)j*w+i]:0;if(tn>0){for(int k=0;k<3;k++)out1[((size_t)j*w+i)*3+k]=0;tr1[(size_t)j*w+i]=1;}int nr=tn>0;
  float j0=rnd(i,j,seed),t=.02f+c->step0*j0;int n=0;
  while(t<c->tmax&&T>.008f&&n++<400){float st=c->step0+c->grow*t;float x=e[0]+r[0]*t,y=e[1]+r[1]*t,z=e[2]+r[2]*t;
   if(c->deck>=1&&z<c->wisp0&&r[2]<0)break;
   if(nr&&t>=tn){size_t q=(size_t)j*w+i;for(int k=0;k<3;k++){out1[q*3+k]=L[k];L[k]=0;}tr1[q]=T;T=1;nr=0;}
   float er=E0*(1-c->nk*(1-ss(2.f,10.f,t))),hz=mist(c,x,y,z,er,t),li=1+lit*cl(E0*2.2f,0,1);
   float cv=cover(c,z),d=dens(c,x,y,z,t<5?5:t<26?4:3,er),fa=(1-ss(.45f,1.f,t/c->tmax))*ss(0,c->ext,t);      // nothing is born right at the lens: it would flash
   float a=(d+hz*cv)*fa;
   if(a>1e-4f){float ts=0,pv=0;for(int k=d>0?0:1;k<6;k+=d>0?1:2){float s=LS[k]*c->size*.12f;float q=dens(c,x+sun[0]*s,y+sun[1]*s,z+sun[2]*s,k<3?3:2,er)+hz*cv;ts+=q*(s-pv);pv=s;}
     ts*=c->hsun;float up=dens(c,x,y,z+.22f*c->size,2,er),dn=dens(c,x,y,z-.22f*c->size,2,er);float ao=expf(-.5f*up*c->size*.45f),al=expf(-.5f*dn*c->size*.45f);
     float ex=expf(-a*st),S0=.95f*expf(-ts)*p1+.34f*expf(-.42f*ts)*p2+.09f*expf(-.12f*ts)*p3;float g=T*(1-ex);
     for(int q=0;q<3;q++)L[q]+=g*(c->sun[q]*li*S0+c->amb[q]*(.42f+.58f*ao)+c->low[q]*al);D+=g*t;W+=g;T*=ex;}
   t+=st;}
  if(nr){size_t q=(size_t)j*w+i;for(int k=0;k<3;k++){out1[q*3+k]=L[k];L[k]=0;}tr1[q]=T;T=1;}
  size_t q=(size_t)j*w+i;for(int k=0;k<3;k++)out[q*3+k]=L[k];tr[q]=T<.008f?0:T;if(dist)dist[q]=W>0?D/W:0;}}
