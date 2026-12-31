// the land from the air. see land.py.   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC land.c -o land.so -lm
#include "air.h"
void sun_at(float h,float*o);
typedef struct{const float*h;const unsigned char*c;const unsigned char*vis;const unsigned char*amb;const unsigned char*hc;int nx,ny;double x0,y0,d;} Lev;
typedef struct{const float*S;int nx,ny;double x0,y0,d;} Shade;     // height of the edge of shadow over the ground
static Lev L_[4];static int nL=0;static Shade Sh;
void set_air(const float*p){memcpy(&A_,p,sizeof(Air));transLUT();msLUT();}
void set_level(int i,const float*h,const unsigned char*c,const unsigned char*v,const unsigned char*a,const unsigned char*hc,int nx,int ny,double x0,double y0,double d){L_[i]=(Lev){h,c,v,a,hc,nx,ny,x0,y0,d};if(i+1>nL)nL=i+1;}
void set_levels(int n){nL=n;}
void set_shade(const float*S,int nx,int ny,double x0,double y0,double d){Sh=(Shade){S,nx,ny,x0,y0,d};}
// S[i] = height that a point must exceed to see the Sun, along +x. t = tan(altitude). start: nx=first column or NULL
void sweep(const float*h,float*S,int nx,int ny,float d,float t,const float*start){float k=d*t;
#pragma omp parallel for
 for(int j=0;j<ny;j++){float s=start?start[j]:-1e9f;const float*a=h+(size_t)j*nx;float*o=S+(size_t)j*nx;for(int i=0;i<nx;i++){o[i]=s;s=(s>a[i]?s:a[i])-k;}}}
// share of the Sun's disc seen at height h+lift, directly to bytes. two edges: lower and upper rim of the Sun
void sweep_vis(const float*h,unsigned char*v,int nx,int ny,float d,float t0,float t1,float lift,const float*s0,const float*s1){float k0=d*t0,k1=d*t1;
#pragma omp parallel for
 for(int j=0;j<ny;j++){float a=s0?s0[j]:-1e9f,b=s1?s1[j]:-1e9f;const float*p=h+(size_t)j*nx;unsigned char*o=v+(size_t)j*nx;for(int i=0;i<nx;i++){float z=p[i]+lift;float w=a-b;if(w<.3f)w=.3f;float q=(z-b)/w;o[i]=(unsigned char)(255*clampf(q,0,1)+.5f);a=(a>p[i]?a:p[i])-k0;b=(b>p[i]?b:p[i])-k1;}}}
static inline float bil(const float*h,int nx,int ny,float u,float v){int i=(int)u,j=(int)v;u-=i;v-=j;const float*p=h+(size_t)j*nx+i;return (p[0]*(1-u)+p[1]*u)*(1-v)+(p[nx]*(1-u)+p[nx+1]*u)*v;}
static inline float bilb(const unsigned char*h,int nx,float u,float v){int i=(int)u,j=(int)v;u-=i;v-=j;const unsigned char*p=h+(size_t)j*nx+i;return ((p[0]*(1-u)+p[1]*u)*(1-v)+(p[nx]*(1-u)+p[nx+1]*u)*v)*(1/255.f);}
static inline int lev(double x,double y,double foot){for(int i=0;i<nL;i++){const Lev*l=L_+i;double u=(x-l->x0)/l->d,v=(y-l->y0)/l->d;if(u>=1&&v>=1&&u<l->nx-2&&v<l->ny-2)return i;}return -1;}
// a tile of tree crowns for the ground that has no trees of its own: heights for an 18 m forest, brightness, colour, open sky
#define TN 1024
static struct{const float*h;const unsigned char*tint,*warm,*ao;} Ti={0};
void set_tile(const float*h,const unsigned char*t,const unsigned char*w,const unsigned char*a){Ti.h=h;Ti.tint=t;Ti.warm=w;Ti.ao=a;}
static inline float tileh(double x,double y){float u=(float)(x*.5-floor(x*.5/TN)*TN),v=(float)(y*.5-floor(y*.5/TN)*TN);int i=(int)u,j=(int)v;u-=i;v-=j;i&=TN-1;j&=TN-1;int i1=(i+1)&(TN-1),j1=(j+1)&(TN-1);return (Ti.h[j*TN+i]*(1-u)+Ti.h[j*TN+i1]*u)*(1-v)+(Ti.h[j1*TN+i]*(1-u)+Ti.h[j1*TN+i1]*u)*v;}
static inline float height(double x,double y,int*lv){int i=lev(x,y,0);*lv=i;if(i<0)return -1e9f;const Lev*l=L_+i;float u=(x-l->x0)/l->d,v=(y-l->y0)/l->d,h=bil(l->h,l->nx,l->ny,u,v);if(l->hc)h+=tileh(x,y)*l->hc[(size_t)(int)(v+.5f)*l->nx+(int)(u+.5f)]*(1.f/72);return h;}
#include "trees.h"
#include "fog.h"
// P2, final film: close by (a point of the picture is less than two metres) real trees stand on the land (fland.py, forest.c: f_gbuf); the bumps that mean crowns further away sink there and are the dark wood between them. NR 0…1
static float NR=0,TG=1.f;void set_gain(float a){TG=a;}static const float*TZ_[16];static const unsigned char*TA_[16];static float TJ[16][2];static int TW=0;void set_near(float a){NR=a;TW=0;}
void set_trees(int i,const float*z,const unsigned char*a,float jx,float jy,int w){TZ_[i]=z;TA_[i]=a;TJ[i][0]=jx;TJ[i][1]=jy;TW=w;}
static inline float nearw(float foot){return NR*(1-ss(1.05f,1.95f,foot));}
static inline float heightn(double x,double y,float foot,int*lv){float h=height(x,y,lv);if(*lv!=0||nL<2)return h;float k=nearw(foot);if(k<=0)return h;const Lev*B=L_+1;float u=(float)((x-B->x0)/B->d),v=(float)((y-B->y0)/B->d);if(u<1||v<1||u>=B->nx-2||v>=B->ny-2)return h;float g=bil(B->h,B->nx,B->ny,u,v),c=h-g;return c>1.5f?g+1.5f+(c-1.5f)*(1-.62f*k):h;}
// first ground on the ray, or -1. foot = size of a pixel per metre of distance
static double trace(const double*e,const double*r,double t,double tmax,double zmax,double foot,int*lv){
 if(e[2]>zmax){if(r[2]>=0)return -1;double q=(zmax-e[2])/r[2];if(q>t)t=q;}
 double last=t;for(int n=0;n<20000&&t<tmax;n++){double x=e[0]+r[0]*t,y=e[1]+r[1]*t,z=e[2]+r[2]*t;if(z>zmax+50&&r[2]>0)return -1;int l;float h=heightn(x,y,foot*t,&l);
  if(l<0){last=t;t+=200;continue;}
  double g=z-h;if(g<=0){double a=last,b=t;for(int k=0;k<8;k++){double m=.5*(a+b);int q;float hh=heightn(e[0]+r[0]*m,e[1]+r[1]*m,foot*t,&q);if(e[2]+r[2]*m-hh<=0)b=m;else a=m;}{int q;height(e[0]+r[0]*b,e[1]+r[1]*b,&q);*lv=q>=0?q:l;}return b;}   // P3: the exact point may lie in the neighbouring map (the step before was in another one): without this it read outside the map and crashed when looking steeply down
  last=t;double s=.6*L_[l].d,f=.35*foot*t;if(f>s)s=f;double k=.7*(g-28);t+=k>s?k:s;}
 return -1;}
void hits(const double*e,const float*rays,size_t n,double foot,double zmax,double tmax,float*out){
#pragma omp parallel for schedule(dynamic,256)
 for(size_t i=0;i<n;i++){double r[3]={rays[3*i],rays[3*i+1],rays[3*i+2]};int l;out[i]=trace(e,r,1,tmax,zmax,foot,&l);}}
// the air in front of the camera as a stack: at pixel columns (rays) and distances tk → light scattered in so far, and what gets through
static inline float sunlit(double x,double y,float z){if(!Sh.S)return 1;double u=(x-Sh.x0)/Sh.d,v=(y-Sh.y0)/Sh.d;if(u<0||v<0||u>=Sh.nx-1.01||v>=Sh.ny-1.01)return 1;float s=bil(Sh.S,Sh.nx,Sh.ny,u,v);return clampf((z-s)/70.f+.5f,0,1);}
void air_stack(const double*e,const float*rays,size_t n,const float*tk,int K,float*L,float*T,float amb){
#pragma omp parallel for schedule(dynamic,64)
 for(size_t i=0;i<n;i++){const float*r=rays+3*i;float l[3]={0,0,0},t[3]={1,1,1};float*o=L+i*K*3,*q=T+i*K*3;for(int w=0;w<3;w++){o[w]=0;q[w]=1;}
  float c=r[0]*A_.sun[0]+r[1]*A_.sun[1]+r[2]*A_.sun[2],pr=phR(c),pm=phM(c);
  for(int k=1;k<K;k++){float D=tk[k]-tk[k-1];int m=D>300?3:2;if(D>4000)m=2;float ds=D/m;for(int a=0;a<m;a++){double s=tk[k-1]+(a+.5)*ds;double x=e[0]+r[0]*s,y=e[1]+r[1]*s,z=e[2]+r[2]*s;double rr=sqrt(x*x+y*y+(z+A_.R)*(z+A_.R));float h=rr-A_.R;if(h>TOP||h<-500)continue;
     float mu=(x*A_.sun[0]+y*A_.sun[1]+(z+A_.R)*A_.sun[2])/rr,ro,mi,oz,sT[3],ms[3];dens(h,&ro,&mi,&oz);sunT(h,mu,sT);multi(h,mu,ms);float v=sunlit(x,y,z);
     for(int w=0;w<3;w++){float sR=ro*A_.ray[w],sM=mi*A_.hs[w],E=sR+sM+mi*A_.ha[w]+oz*A_.oz[w],tr=expf(-E*ds),in=E>1e-12f?(1-tr)/E:ds;l[w]+=t[w]*in*A_.E0[w]*(v*sT[w]*(sR*pr+sM*pm)+amb*ms[w]*(sR+sM));t[w]*=tr;}}
   for(int w=0;w<3;w++){o[3*k+w]=l[w];q[3*k+w]=t[w];}}}}
void sun_at(float h,float*o);
void sun_at(float h,float*o){sunT(h,A_.sun[2],o);for(int w=0;w<3;w++)o[w]*=A_.E0[w];}

// ---------------------------------------------------------------- the picture
typedef struct{float sh[27],Esky[3],kleaf,thru,far,fogsky,fogsun,phase1,sat,vary;} Look;
static inline void shirr(const float*c,const float*n,float*o){float x=n[0],y=n[1],z=n[2],b[9]={.282095f*3.141593f,.488603f*2.094395f*y,.488603f*2.094395f*z,.488603f*2.094395f*x,1.092548f*.785398f*x*y,1.092548f*.785398f*y*z,.315392f*.785398f*(3*z*z-1),1.092548f*.785398f*x*z,.546274f*.785398f*(x*x-y*y)};for(int w=0;w<3;w++){float s=0;for(int i=0;i<9;i++)s+=c[i*3+w]*b[i];o[w]=s>0?s:0;}}
// P3, final film: from high above a point of the picture holds several trees. then single crowns must not sparkle all alike (it looked like felt): FAR (0..1, set by the clock) lets them melt into the mean of the forest,
// with whole stands of lighter, darker, warmer and cooler trees instead, and slopes shaded by the shape of the land. 0 = as in still 04
static float FAR=0,PXM=1/2058.f;void set_far(float a,float pxm){FAR=a;PXM=pxm;}
static inline float soft1(float x){return x/sqrtf(1+x*x);}
static void shade(const Look*K,const double*e,const double*r,double t,int l,const unsigned char*tr,float*o){double x=e[0]+r[0]*t,y=e[1]+r[1]*t,z=e[2]+r[2]*t;const Lev*L=L_+l;float u=(x-L->x0)/L->d,v=(y-L->y0)/L->d;int i=(int)(u+.5f),j=(int)(v+.5f);size_t q=(size_t)j*L->nx+i;
 float drop=(x*x+y*y)/(2*A_.R),h=z+drop,al[3],n[3],vis,amb,micro=1,fw=FAR>0?FAR*ss(5.f,17.f,(float)t*PXM):0;for(int w=0;w<3;w++){float c=0;if(L->hc||l==nL-1){int a=(int)u,b=(int)v;float fu=u-a,fv=v-b;const unsigned char*p=L->c+((size_t)b*L->nx+a)*3+w;c=(p[0]*(1-fu)+p[3]*fu)*(1-fv)+(p[L->nx*3]*(1-fu)+p[L->nx*3+3]*fu)*fv;}else c=L->c[q*3+w];c/=255.f;al[w]=c*c*.5f;}
 {float R=.70f*al[0]+.30f*al[1],B=1.25f*al[2]-.25f*al[1];al[0]=R;al[2]=fmaxf(B,.12f*al[1]);}   // the satellite's three narrow bands → the wide red, green and blue of a film
 // no two stands of trees and no two crowns are quite the same green: old oak, tulip poplar, dying hemlock (made up; the satellite's own colour stays the middle)
 if(Fo.n3&&K->vary>0){float a=n3(Fo.n3,(float)(x*.105),(float)(y*.105),3.5f),b=n3(Fo.n3,(float)(x*.027),(float)(y*.027),60.5f),c=l==nL-1?0:n3(Fo.n3,(float)(x*1.05),(float)(y*1.05),90.5f),k=n3(Fo.n3,(float)(x*.83+40),(float)(y*.83),20.5f);
  if(fw>0){a*=1-.65f*fw;c*=1-fw;k*=1-.5f*fw;}
  float g=K->vary,m=expf(g*(.20f*a+.13f*b+.30f*c)),wm=g*(.07f*b+.07f*a+.10f*k);
  if(fw>0){float p1=soft1(2.4f*n3(Fo.n3,(float)(x*.0095+b*.5f),(float)(y*.0095+a*.5f),33.5f)),p2=soft1(2.f*n3(Fo.n3,(float)(x*.0031+7+p1*.12f),(float)(y*.0031),71.5f)),p3=soft1(2.f*n3(Fo.n3,(float)(x*.0098+70),(float)(y*.0098+20),15.5f)),p4=n3(Fo.n3,(float)(x*.00082+3),(float)(y*.00082+50),47.5f);
   m*=expf(fw*(.15f*p1+.14f*p2+.14f*p4));wm+=fw*(.085f*p3+.055f*p2-.03f*p1);}
  al[0]*=m*(1+wm);al[1]*=m*(1-.10f*wm);al[2]*=m*(1-.5f*wm);}
 {float Y=.25f*al[0]+.67f*al[1]+.08f*al[2];for(int w=0;w<3;w++)al[w]=Y+(al[w]-Y)*K->sat;}
 vis=bilb(L->vis,L->nx,u,v);amb=bilb(L->amb,L->nx,u,v);
 float gx,gy;if(L->hc){int k;float D=2.f;gx=(height(x+D,y,&k)-height(x-D,y,&k))/(2*D);gy=(height(x,y+D,&k)-height(x,y-D,&k))/(2*D);
   int a=((int)floor(x*.5+.5))&(TN-1),b=((int)floor(y*.5+.5))&(TN-1);size_t m=(size_t)b*TN+a;float H=L->hc[q]*(1.f/72);if(H>.1f){float tt=Ti.tint[m]/128.f,ww=(Ti.warm[m]-128)/100.f;if(fw>0){tt=1+(tt-1)*(1-.6f*fw);ww*=1-.6f*fw;}al[0]*=tt*(1+.30f*ww);al[1]*=tt;al[2]*=tt*(1-.15f*ww);amb*=Ti.ao[m]/255.f;
     float tn=A_.sun[2]/-A_.sun[0],s=2.5f,zz=height(x,y,&k);if(zz<z)zz=z;for(int g=0;g<16&&s<150;g++){float hh=height(x-s,y,&k);float df=hh-(zz+s*tn);if(df>0){micro=0;break;}s*=1.32f;}
     if(fw>0){float d=L->d,gX=(bil(L->h,L->nx,L->ny,fmaxf(u-1,0),v)-bil(L->h,L->nx,L->ny,fminf(u+1,L->nx-2.01f),v))/(2*d),gY=(bil(L->h,L->nx,L->ny,u,fmaxf(v-1,0))-bil(L->h,L->nx,L->ny,u,fminf(v+1,L->ny-2.01f)))/(2*d),q_=1/sqrtf(1+gX*gX+gY*gY),mu=(gX*A_.sun[0]+gY*A_.sun[1]+A_.sun[2])*q_;   // the slope without trees: how much of the crowns there stands in the Sun
       float mm=clampf(.30f+.95f*mu,.0f,.96f),cr=.62f*fw;micro+=(mm-micro)*cr;gx+=(-gX*1.15f-gx)*.55f*fw;gy+=(-gY*1.15f-gy)*.55f*fw;}}}
 else{int d=1;gx=(L->h[q+d]-L->h[q-d])/(2*d*L->d);gy=(L->h[q+(size_t)d*L->nx]-L->h[q-(size_t)d*L->nx])/(2*d*L->d);
   if(fw>0&&l==0&&i>20&&j>20&&i<L->nx-21&&j<L->ny-21){int D=12;float GX=(L->h[q+D]-L->h[q-D])/(2*D*L->d),GY=(L->h[q+(size_t)D*L->nx]-L->h[q-(size_t)D*L->nx])/(2*D*L->d);unsigned r=hsh(i,j,911);float s=0;      // the fine map has its trees in it: take the light of several places round about
     for(int g=0;g<10;g++){int a=(int)((rn(r,2*g+1)-.5f)*22),b=(int)((rn(r,2*g+2)-.5f)*22);s+=L->vis[(size_t)(j+b)*L->nx+i+a];}
     vis+=(s*(1/2550.f)-vis)*.66f*fw;gx+=(GX*1.15f-gx)*.6f*fw;gy+=(GY*1.15f-gy)*.6f*fw;}}
 float m=1/sqrtf(1+gx*gx+gy*gy);n[0]=-gx*m;n[1]=-gy*m;n[2]=m;float bk=0,nk=nearw((float)t*PXM);if(tr){for(int k=0;k<3;k++)n[k]=((const signed char*)tr)[k]*(1/127.f);micro=tr[3]*(1/255.f);float ao=tr[4]*(1/255.f),q_=tr[6]*(1/128.f),wm=tr[7]*(1/128.f)-1;amb=amb*.35f+.65f*ao;if(vis<.5f)vis*=.8f;for(int w=0;w<3;w++)al[w]*=TG*q_;al[0]*=1+.5f*wm;al[2]*=1-.5f*wm;if(tr[5]==0){float Y=(al[0]+al[1])*.5f;al[0]=Y*.62f;al[1]=Y*.50f;al[2]=Y*.44f;}}else if(nk>0){float d_=1-.55f*nk;for(int w=0;w<3;w++)al[w]*=d_;amb*=1-.55f*nk;micro*=1-.6f*nk;}
 float nl=n[0]*A_.sun[0]+n[1]*A_.sun[1]+n[2]*A_.sun[2];if(tr&&nl<0&&tr[5]!=0)bk=-nl*.42f;if(nl<0)nl=0;
 float lit=vis*micro,fs=0,fk=0,fb=1;if(Fo.F){float a=(float)((x-Fo.x0)/Fo.d),b=(float)((y-Fo.y0)/Fo.d);if(a>=0&&b>=0&&a<Fo.nx-1.01f&&b<Fo.ny-1.01f){float F=bil(Fo.F,Fo.nx,Fo.ny,a,b);fog_at(x,y,h,F,&fs,&fk,&fb);float w=1-ss(F+20,F+60,h);fs*=w;fk*=w;fb=1-w*(1-fb);if(Fo.G){float G=bil(Fo.G,Fo.nx,Fo.ny,a,b);fb=fb<G?fb:G;}}}
 float E[3],S[3];shirr(K->sh,n,S);sun_at(h,E);float g=l==nL-1?K->far*(.55f*nl+.12f):(1-K->thru)*nl+K->thru*(tr?.7f:1.f)+bk;
 for(int w=0;w<3;w++)o[w]=al[w]*K->kleaf/PI*(E[w]*(lit*fb*g+.25f*fs)+S[w]*amb);}
static inline float van(unsigned*s){*s=*s*1664525u+1013904223u;return ((*s>>8)&0xFFFFFF)*(1.f/16777216.f);}
void picture(const double*e,const double*R3,double f,int w,int h,int r0,int r1,int q0,int q1,int spp,int fspp,const float*tk,int K,const float*aL,const float*aT,int aw,int ah,const Look*lk,double zmax,double tmax,float*out,float*depth,unsigned seed){
 float csun0=0;(void)csun0;
#pragma omp parallel for schedule(dynamic,2)
 for(int j=r0;j<r1;j++)for(int i=q0;i<q1;i++){unsigned s=hsh(i,j,seed)|1;van(&s);double acc[3]={0,0,0};float dsum=0;
  float ax=clampf((i+.5f)*aw/w-.5f,0,aw-1.001f),ay=clampf((j+.5f)*ah/h-.5f,0,ah-1.001f);int ia=(int)ax,ja=(int)ay;ax-=ia;ay-=ja;size_t c0=((size_t)ja*aw+ia)*K*3,c1=c0+K*3,c2=c0+(size_t)aw*K*3,c3=c2+K*3;float LL[256*3],TT[256*3];
  for(int k=0;k<K*3;k++){LL[k]=(aL[c0+k]*(1-ax)+aL[c1+k]*ax)*(1-ay)+(aL[c2+k]*(1-ax)+aL[c3+k]*ax)*ay;TT[k]=(aT[c0+k]*(1-ax)+aT[c1+k]*ax)*(1-ay)+(aT[c2+k]*(1-ax)+aT[c3+k]*ax)*ay;}
  int side=(int)(sqrtf(spp)+.5f);float jr=van(&s);
  for(int a=0;a<spp;a++){float ux=((a%side)+van(&s))/side,uy=((a/side)+van(&s))/side;   // tent filter, 1.3 pixels wide
   ux=ux<.5f?sqrtf(2*ux)-1:1-sqrtf(2-2*ux);uy=uy<.5f?sqrtf(2*uy)-1:1-sqrtf(2-2*uy);if(TW==w){ux=TJ[a&15][0]/.8f;uy=TJ[a&15][1]/.8f;}double X=(i+.5+ux*.8-w*.5)/f,Y=(h*.5-j-.5-uy*.8)/f,r[3],m=0;for(int k=0;k<3;k++){r[k]=X*R3[k]+Y*R3[3+k]+R3[6+k];m+=r[k]*r[k];}m=1/sqrt(m);for(int k=0;k<3;k++)r[k]*=m;
   int l=-1;double t=trace(e,r,1,tmax,zmax,1/f,&l);const unsigned char*tr=0;if(TW==w){size_t q=(size_t)j*w+i;float zt=TZ_[a][q];if(zt>0&&(t<0||zt<t+4)){float wt=nearw(zt/f);if(van(&s)<wt||wt>=1){int l2;height(e[0]+r[0]*zt,e[1]+r[1]*zt,&l2);if(l2>=0){t=zt;l=l2;tr=TA_[a]+8*q;}}}}float L[3]={0,0,0},Tf=1;double tend=t>0?t:tk[K-1];
   float k_=0;int kk=0;
#define AT(tt) {float q=(tt);while(kk<K-2&&tk[kk+1]<q)kk++;while(kk>0&&tk[kk]>q)kk--;k_=clampf((q-tk[kk])/(tk[kk+1]-tk[kk]),0,1);}
#define VL(w_) (LL[kk*3+w_]*(1-k_)+LL[kk*3+3+w_]*k_)
#define VT(w_) (TT[kk*3+w_]*(1-k_)+TT[kk*3+3+w_]*k_)
   float prev[3]={0,0,0};
   if(Fo.F&&t>0){double tt=1;double zf=Fo.top;if(e[2]>zf)tt=(zf-e[2])/r[2];if(tt>0){float cs=r[0]*A_.sun[0]+r[1]*A_.sun[1]+r[2]*A_.sun[2];float ph=lk->phase1*(.6f*hg(cs,.75f)+.4f*hg(cs,-.1f));
      float step0=fmaxf(9.f,1.1f*tt/f);tt+=step0*fmodf(jr+a*.618034f,1.f);int n=0;while(tt<tend&&n++<1200&&Tf>.004f){double x=e[0]+r[0]*tt,y=e[1]+r[1]*tt;float z=(float)(e[2]+r[2]*tt+(x*x+y*y)/(2*A_.R)),F;float st=fmaxf(9.f,1.1f*tt/f);
        if(x>Fo.x0+Fo.d*Fo.nx||x<Fo.x0-60000||y>Fo.y0+Fo.d*Fo.ny)break;
        float u_=(float)((x-Fo.x0)/Fo.d+.5),v_=(float)((y-Fo.y0)/Fo.d+.5);if(u_<0||v_<0||u_>=Fo.nx||v_>=Fo.ny){tt+=200;continue;}
        float cl=z-Fo.M[(size_t)(int)v_*Fo.nx+(int)u_]-Fo.amp*1.6f-24;if(cl>0){double q=cl/(-r[2]+.02);if(q>440)q=440;tt+=q>st?q:st;continue;}
        float k=dens_fog(x,y,z,&F);
        if(k>0){double ds=st;if(tt+ds>tend)ds=tend-tt+.01;float tr=expf(-k*ds),fs,fk,fb,E[3];fog_at(x,y,z,F,&fs,&fk,&fb);float v=sunlit(x,y,z-(x*x+y*y)/(2*A_.R));sun_at(z,E);AT(tt);
          for(int w_=0;w_<3;w_++){float al_=VL(w_);L[w_]+=Tf*(al_-prev[w_]);prev[w_]=al_;L[w_]+=Tf*(1-tr)*VT(w_)*(E[w_]*(lk->fogsun*fs*.0795775f+v*fb*ph)+lk->Esky[w_]*lk->fogsky*fk*.0795775f);}Tf*=tr;}
        tt+=st;}}}
   AT(tend);for(int w_=0;w_<3;w_++){L[w_]+=Tf*(VL(w_)-prev[w_]);}
   if(t>0){float o[3];shade(lk,e,r,t,l,tr,o);for(int w_=0;w_<3;w_++)L[w_]+=Tf*VT(w_)*o[w_];}
   for(int w_=0;w_<3;w_++)acc[w_]+=L[w_];dsum+=t>0?t:0;}
  size_t q=(size_t)(j-r0)*(q1-q0)+i-q0;for(int w_=0;w_<3;w_++)out[q*3+w_]=acc[w_]/spp;if(depth)depth[q]=dsum/spp;}}
