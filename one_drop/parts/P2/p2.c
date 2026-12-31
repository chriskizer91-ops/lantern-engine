// P2: mist, treetops and moved photographs. see wood.py.   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC p2.c -o p2.so -lm
// everything in the metres of the woods scene (x right, y away, z up), the flower at (0,0,1.5)
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static const unsigned char*NB;static const float*TB;void set_noise(const unsigned char*n,const float*t){NB=n;TB=t;}
static inline float n3(float x,float y,float z){float fx=floorf(x),fy=floorf(y),fz=floorf(z);int i=(int)fx&127,j=(int)fy&127,k=(int)fz&127;x-=fx;y-=fy;z-=fz;int i1=(i+1)&127,j1=(j+1)&127,k1=(k+1)&127;
#define N(a,b,c) NB[((c)*128+(b))*128+(a)]
 float p=((N(i,j,k)*(1-x)+N(i1,j,k)*x)*(1-y)+(N(i,j1,k)*(1-x)+N(i1,j1,k)*x)*y)*(1-z)+((N(i,j,k1)*(1-x)+N(i1,j,k1)*x)*(1-y)+(N(i,j1,k1)*(1-x)+N(i1,j1,k1)*x)*y)*z;return p*(1/127.5f)-1;}
// the noise of scenes/woods/mist.py, the same table
static inline float nw(float x,float y,float z){float fx=floorf(x),fy=floorf(y),fz=floorf(z);int i=(int)fx,j=(int)fy,k=(int)fz;x-=fx;y-=fy;z-=fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);float o=0;for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++)o+=TB[(((i+a)&63)*64+((j+b)&63))*64+((k+c)&63)]*(a?x:1-x)*(b?y:1-y)*(c?z:1-z);return o-.5f;}
typedef struct{float kap,cover,soft,r0,r1,top,topw,amp,warp,dx,dy,dz,far,big,sheet,pad,haze,calm;} Bank;    // kap: how thick (light lost over a distance r at r) · cover: how closed · r0 r1: begins between these distances from the flower · top topw amp: upper side, how soft, how uneven (metres; shares of r when negative) · big: size of the largest shapes, share of r · haze: thin even mist that also fills the gaps (share of kap) · calm: 0…1, shadows inside the mist measured in more and even steps, not in few and thrown ones (less grain)
static int FINE=3;void set_fine(int k){FINE=k;}                                                            // how many halvings below the largest shape the mist's grain goes (final film: 5)
// mist whose shapes grow with the distance r from the flower: at every step of the way back they look the same size, and every shape stays where it is
static inline float bankq(const Bank*B,float x,float y,float z,int fine){z-=1.5f;float r=sqrtf(x*x+y*y+z*z)+1e-3f;float e=ss(B->r0,B->r1,r);if(e<=0)return 0;if(B->far>0)e*=1-ss(B->far,B->far*2.2f,r);if(e<=0)return 0;
 float k0=log2f(r*B->big);int K=(int)floorf(k0);x+=B->dx*r;y+=B->dy*r;z+=B->dz*r;
 if(fine){float L=exp2f(K+1)*1.f,q=11/L,f=k0-K;float a=n3(x*q+3,y*q+50,z*q*1.4f+9),b=n3(x*q+77,y*q+20,z*q*1.4f+31);float q2=q*.5f,a2=n3(x*q2+13,y*q2+5,z*q2*1.4f+19),b2=n3(x*q2+57,y*q2+80,z*q2*1.4f+3);a=a*(1-f)+a2*f;b=b*(1-f)+b2*f;x+=B->warp*r*a;y+=B->warp*r*b;z+=B->warp*r*.35f*(a-b);}
 float o=0,t=0;for(int k=K+1;k>=(fine?K-FINE:K-1);k--){float u=k0-k;float w=ss(-1.f,0.f,u)*(1-ss((float)FINE,(float)FINE+1,u));w*=exp2f(-.62f*(u>0?u:0));float q=14/exp2f(k),c=cosf(k*2.4f),s=sinf(k*2.4f);o+=w*n3((x*c-y*s)*q+k*17.3f,(x*s+y*c)*q+k*7.7f,z*q*1.7f+k*29.1f);t+=w*w;}
 o*=1.9f/sqrtf(t);
 float g=o+B->cover;if(B->top!=0){float tp=B->top>0?B->top:-B->top*r,tw=B->topw>0?B->topw:-B->topw*r;g-=2.2f*ss(-1.f,1.f,(z-tp-B->amp*r*o)/tw);}
 float hz=B->kap/r*e*B->haze;if(g<=0)return hz;g=g/B->soft;g=g/(1+g);return hz+B->kap/r*e*g*(1+B->sheet*o);}
static inline float bank(const Bank*B,float x,float y,float z){return bankq(B,x,y,z,1);}
void bank_many(const Bank*B,const float*p,float*o,int n){
#pragma omp parallel for
 for(int i=0;i<n;i++)o[i]=bank(B,p[3*i],p[3*i+1],p[3*i+2]);}
// shadows: the ten sun pictures of the wood (still 03), and the one of my treetops
static struct{const float*d;const double*e;float X;int n,h,w;} SW={0};void set_sun_wood(const float*d,const double*e,float X,int n,int h,int w){SW.d=d;SW.e=e;SW.X=X;SW.n=n;SW.h=h;SW.w=w;}
static struct{const float*d;double e[12];float X;int h,w;} SF={0};void set_sun_forest(const float*d,const double*e,float X,int h,int w){SF.d=d;for(int i=0;i<12;i++)SF.e[i]=e[i];SF.X=X;SF.h=h;SF.w=w;}
static inline float vis_f(float x,float y,float z,float bias){if(!SF.d)return 1;const double*E=SF.e;float a=x-E[0],b=y-E[1],c=z-E[2];float u=a*E[3]+b*E[4]+c*E[5],v=a*E[6]+b*E[7]+c*E[8],d=a*E[9]+b*E[10]+c*E[11];int px=(int)floorf(SF.w*.5f+u/SF.X*SF.w),py=(int)floorf(SF.h*.5f-v/SF.X*SF.w);if(px<0||py<0||px>=SF.w||py>=SF.h)return 1;return d<SF.d[(size_t)py*SF.w+px]+bias?1.f:0.f;}
static inline float vis_w(int m,float x,float y,float z,float bias){const double*E=SW.e+12*m;float a=x-E[0],b=y-E[1],c=z-E[2];float u=a*E[3]+b*E[4]+c*E[5],v=a*E[6]+b*E[7]+c*E[8],d=a*E[9]+b*E[10]+c*E[11];int px=(int)(SW.w*.5f+u/SW.X*SW.w),py=(int)(SW.h*.5f-v/SW.X*SW.w);if(px<0||py<0||px>=SW.w||py>=SW.h)return -1;return d<SW.d[((size_t)m*SW.h+py)*SW.w+px]+bias?1.f:0.f;}
typedef struct{float thick,wisp,near,wk,forest,shaft,sw,ring,rw,gap,gx0,gx1,att,ksh,fk,pad;double sun[3],seye[3],sR[9],sf;} Wd;  // the mist of still 03. wk: how much of it is there now; seye sR sf: the still's own camera; ksh: how strongly the bank shades itself; fk: how much the treetops' shadows count
static inline unsigned hs(unsigned a){a^=a>>16;a*=0x7feb352du;a^=a>>15;a*=0x846ca68bu;a^=a>>16;return a;}
static inline float rn(unsigned*s){*s=hs(*s+0x9e3779b9u);return (*s>>8)*(1.f/16777216.f);}
void march(const double*eye,const double*R,double f,double asp,int gx,int gy,int nz,const float*zn,const Wd*W,const Bank*B,int nm,float*Sw,float*Vw,float*Sb,float*Vb){
#pragma omp parallel for schedule(dynamic,1)
 for(int j=0;j<gy;j++)for(int i=0;i<gx;i++)for(int q=0;q<nz;q++){size_t id=((size_t)j*gx+i)*nz+q;float z0=zn[q],z1=zn[q+1];float vs=0,sw=0,sb=0,vf=0;unsigned s=(unsigned)(i*7919+j*104729+q*1299709);s=hs(s);float X=0,Y=0,Z=0;
   for(int m=0;m<nm;m++){float a=(i+rn(&s))/gx-.5f,b=(.5f-(j+rn(&s))/gy)*asp,z=z0+(z1-z0)*((m+rn(&s))/nm);float xx=a/f,yy=b/f;float x=eye[0]+z*(xx*R[0]+yy*R[3]+R[6]),y=eye[1]+z*(xx*R[1]+yy*R[4]+R[7]),h=eye[2]+z*(xx*R[2]+yy*R[5]+R[8]);
     if(W->wk>0){{float v=y<-6.5f-3.f*rn(&s)?-1:vis_w(((m*10)/nm+(i+j+q)%2)%10,x,y,h,.04f);vs+=v<0?vis_f(x,y,h,.3f):v;}float n=nw(x*.22f,y*.16f,h*.55f)+.5f*nw(x*.55f+3,y*.4f,h*1.3f)+.25f*nw(x*1.3f,y*.9f+7,h*3.1f);float t=ss(4,17,z);sw+=W->thick*expf(W->wisp*1.6f*n)*(W->near+(1-W->near)*t);}
     if(B->kap>0&&(m&1)==0)sb+=bank(B,x,y,h);
     vf+=vis_f(x,y,h,.3f);X+=x;Y+=y;Z+=h;}
   float in=1.f/nm;X*=in;Y*=in;Z*=in;vs*=in;sw*=in;sb*=2*in*(nm/2*2==nm?1.f:(float)nm/(nm+1));vf*=in;if(B->pad>0){float ex=eye[0],ey=eye[1],ez=eye[2]-1.5,Lc=sqrtf(ex*ex+ey*ey+ez*ez);sb*=1-B->pad*(1-ss(.10f*Lc,.75f*Lc,.5f*(z0+z1)));}
   if(W->wk>0){float px=X,py=Y,pz=Z-1.5f;float al=px*W->sun[0]+py*W->sun[1]+pz*W->sun[2],rho=sqrtf(fmaxf(px*px+py*py+pz*pz-al*al,0));   // the shaft on the flower, the shade around it, the treetops over the gap: as in mist.py
     float sh=1-W->ring*ss(W->sw*1.1f,W->sw*2.6f,rho)*(1-ss(W->rw*.55f,W->rw*1.6f,rho))*(1-ss(5,9,al));float b=expf(-(rho/W->sw)*(rho/W->sw)),tp=ss(-2.6f,-.3f,al)*(1-ss(4,9,al));vs*=sh;vs=fmaxf(vs,b*tp);sw+=W->shaft*b*tp;
     float ex=X-W->seye[0],ey=Y-W->seye[1],ez=Z-W->seye[2],qx=ex*W->sR[0]+ey*W->sR[1]+ez*W->sR[2],qz=ex*W->sR[6]+ey*W->sR[7]+ez*W->sR[8];if(qz>20){float u=960+qx/qz*W->sf;vs*=1-ss(W->gx0,W->gx0+70,u)*(1-ss(W->gx1-60,W->gx1,u))*ss(20,40,qz)*W->gap;}
     vs*=1-W->fk*(1-vf);vs*=expf(-W->att*.045f*cl(40-al,0,60));}
   float vb=1;if(sb>0&&W->ksh>0){float r=sqrtf(X*X+Y*Y+(Z-1.5f)*(Z-1.5f)),t=0,p=0;static const float st[4]={.05f,.14f,.32f,.70f};float jt=.75f+.5f*rn(&s);for(int g=0;g<4;g++){float d=st[g]*r*jt;t+=(d-p)*bankq(B,X+W->sun[0]*d,Y+W->sun[1]*d,Z+W->sun[2]*d,0);p=d;}if(B->calm>0){static const float s2[8]={.02f,.055f,.10f,.16f,.24f,.35f,.50f,.70f};float t2=0;p=0;for(int g=0;g<8;g++){float d=s2[g]*r*(.95f+.1f*rn(&s));t2+=(d-p)*bankq(B,X+W->sun[0]*(d+p)*.5f,Y+W->sun[1]*(d+p)*.5f,Z+W->sun[2]*(d+p)*.5f,0);p=d;}t+=(t2-t)*B->calm;}vb=expf(-W->ksh*t);}
   Sw[id]=sw*W->wk;Vw[id]=vs;Sb[id]=sb;Vb[id]=vb*(1-W->forest*(1-vf));}}
// adds the light up along each line of sight. c: 6 colours: wood sun, wood shade, bank sun, bank sun many times scattered, bank shade below, bank shade above
void cumul(const double*eye,const double*R,double f,double asp,int gx,int gy,int nz,const float*zn,const double*sun,const float*Sw,const float*Vw,const float*Soft,const float*Sb,const float*Vb,const float*c,float g,float bg,float scat,float*F,float*T){
#pragma omp parallel for schedule(static)
 for(int j=0;j<gy;j++)for(int i=0;i<gx;i++){float x=((i+.5f)/gx-.5f)/f,y=(.5f-(j+.5f)/gy)*asp/f,l=sqrtf(1+x*x+y*y);double d[3];for(int k=0;k<3;k++)d[k]=(x*R[k]+y*R[3+k]+R[6+k])/l;float cs=d[0]*sun[0]+d[1]*sun[1]+d[2]*sun[2];cs=cs>.86f?.86f+.08f*(1-expf(-(cs-.86f)/.08f)):cs;
#define HG(g) ((1-(g)*(g))/(12.56637f*powf(1+(g)*(g)-2*(g)*cs,1.5f)))
   float ph=.62f*HG(g)+.38f*HG(.2f),pb=.62f*HG(bg)+.38f*HG(-.05f);float tau=0,a[3]={0,0,0};size_t id=((size_t)j*gx+i)*nz;for(int q=0;q<nz;q++){float dz=(zn[q+1]-zn[q])*l,ew=Sw[id+q]*dz,eb=Sb[id+q]*dz,ex=ew+eb,tm=expf(-(tau+.5f*ex)),w=ex>1e-9f?tm*(1-expf(-ex))/ex:0;float zm=.5f*(zn[q]+zn[q+1])*l,hz=eye[2]+zm*d[2];float hg=cl(hz/6,0,1);tau+=ex;float up=.5f+.5f*cl(Vb[id+q],0,1);
     for(int k=0;k<3;k++){a[k]+=w*(ew*(c[k]*(ph*Vw[id+q]+scat*.08f*Soft[id+q])+c[3+k]*(.75f+.5f*hg))+eb*(c[6+k]*pb*Vb[id+q]+c[9+k]*(.35f+.65f*sqrtf(Vb[id+q]))+c[12+k]*(1-.5f*Vb[id+q])));F[(id+q)*3+k]=a[k];}T[id+q]=expf(-tau);(void)up;}}}
static inline void at_depth(const float*F,const float*T,int gx,int gy,int nz,float lz0,float idl,float z1,float u,float v,float d,float*o){u=cl(u*gx-.5f,0,gx-1.001f);v=cl(v*gy-.5f,0,gy-1.001f);int i=(int)u,j=(int)v;u-=i;v-=j;int m,q;float c;if(d<z1){m=-1;q=0;c=d/z1;}else{float s=d<1e8f?(logf(d)-lz0)*idl:1e9f;if(s>nz-1.0001f)s=nz-1.0001f;m=(int)s;c=s-m;q=m+1;}o[0]=o[1]=o[2]=o[3]=0;
 for(int a=0;a<4;a++){int ii=i+(a&1),jj=j+(a>>1);float w=((a&1)?u:1-u)*((a>>1)?v:1-v);size_t b=((size_t)jj*gx+ii)*nz;for(int k=0;k<3;k++)o[k]+=w*((m<0?0:F[(b+m)*3+k])*(1-c)+F[(b+q)*3+k]*c);o[3]+=w*((m<0?1:T[b+m])*(1-c)+T[b+q]*c);}}
void lay(const float*z,int w,int h,const float*F,const float*T,int gx,int gy,int nz,float lz0,float dl,float z1,float*o){
#pragma omp parallel for
 for(int y=0;y<h;y++)for(int x=0;x<w;x++)at_depth(F,T,gx,gy,nz,lz0,1/dl,z1,(x+.5f)/w,(y+.5f)/h,z[(size_t)y*w+x],o+((size_t)y*w+x)*4);}
// ------------------------------------------------------------------ triangles
typedef struct{uint8_t c[3],ao;int8_t n[3];uint8_t kind;} At;                       // colour, open sky, direction, what it is (0 solid, 1 leaf, 2 blossom)
typedef struct{const float*V;const At*A;const int*F;int nv,nf;float r;float mid[3];} Mesh;static Mesh Me[256];
void set_mesh(int i,const float*V,const At*A,const int*F,int nv,int nf,float r,float mx,float my,float mz){Me[i]=(Mesh){V,A,F,nv,nf,r,{mx,my,mz}};}
typedef struct{float M[12];float tint[3];int mesh;} In;                              // 3x4 rows: turn+size, place
#define NL 3
static float*ZB[16];static At*AB[16];static int BW=0,BH=0;
static void bufs(int w,int h,int nt){if(BW!=w||BH!=h){for(int i=0;i<16;i++){free(ZB[i]);free(AB[i]);ZB[i]=0;AB[i]=0;}BW=w;BH=h;}for(int i=0;i<nt;i++)if(!ZB[i]){ZB[i]=malloc((size_t)w*h*NL*4);AB[i]=malloc((size_t)w*h*NL*sizeof(At));}}
// all copies of all things, seen from eye. fragments nearer than zs[0] go to the layer 1, nearer than zs[1] to the layer 2 (they are blurred later). ortho>0: seen from the sun, that many metres across
void draw(const double*eye,const double*R,double f,int w,int h,const In*I,int n,const float*zs,float ortho,float znear,float*Z,At*A){int nt=omp_get_max_threads();if(nt>16)nt=16;bufs(w,h,nt);size_t N=(size_t)w*h*NL;int used=0;float fx=f*w,hw=w*.5f,hh=h*.5f;
#pragma omp parallel num_threads(nt)
 {int me=omp_get_thread_num();float*zb=ZB[me];At*ab=AB[me];
#pragma omp atomic
  used++;
  for(size_t i=0;i<N;i++)zb[i]=1e9f;float*P=0;At*Q=0;int cap=0;
#pragma omp for schedule(dynamic,4)
  for(int k=0;k<n;k++){const In*q=I+k;const Mesh*M=Me+q->mesh;const float*m=q->M;float c[3],v[3];for(int a=0;a<3;a++)c[a]=m[a*4]*M->mid[0]+m[a*4+1]*M->mid[1]+m[a*4+2]*M->mid[2]+m[a*4+3]-(float)eye[a];for(int a=0;a<3;a++)v[a]=c[0]*R[a*3]+c[1]*R[a*3+1]+c[2]*R[a*3+2];float sc=sqrtf(m[0]*m[0]+m[4]*m[4]+m[8]*m[8]),rr=M->r*sc*1.3f;
    if(ortho>0){float s=w/ortho;if(fabsf(v[0])-rr>hw/s||fabsf(v[1])-rr>hh/s)continue;}
    else{if(v[2]<-rr)continue;float zz=v[2]>0?v[2]:0;float ex=.5f/f,ey=ex*h/w;if(fabsf(v[0])>zz*ex+rr*sqrtf(1+ex*ex)||fabsf(v[1])>zz*ey+rr*sqrtf(1+ey*ey))continue;}
    if(M->nv>cap){cap=M->nv*5/4;P=realloc(P,cap*12);Q=realloc(Q,cap*sizeof(At));}
    // turn into the camera: B = R * M
    float B[12];for(int a=0;a<3;a++){for(int b=0;b<3;b++)B[a*4+b]=R[a*3]*m[b]+R[a*3+1]*m[4+b]+R[a*3+2]*m[8+b];B[a*4+3]=R[a*3]*(m[3]-eye[0])+R[a*3+1]*(m[7]-eye[1])+R[a*3+2]*(m[11]-eye[2]);}
    for(int a=0;a<M->nv;a++){const float*p=M->V+3*a;float x=B[0]*p[0]+B[1]*p[1]+B[2]*p[2]+B[3],y=B[4]*p[0]+B[5]*p[1]+B[6]*p[2]+B[7],z=B[8]*p[0]+B[9]*p[1]+B[10]*p[2]+B[11];float*o=P+3*a;if(ortho>0){float s=w/ortho;o[0]=hw+x*s;o[1]=hh-y*s;o[2]=z;}else if(z>znear){float i_=fx/z;o[0]=hw+x*i_;o[1]=hh-y*i_;o[2]=z;}else o[2]=-1;}
    float is=1/sc;
    for(int t=0;t<M->nf;t++){const int*F=M->F+3*t;const float*a=P+3*F[0],*b=P+3*F[1],*d=P+3*F[2];if(ortho<=0&&(a[2]<0||b[2]<0||d[2]<0))continue;
      float x0=fminf(a[0],fminf(b[0],d[0])),x1=fmaxf(a[0],fmaxf(b[0],d[0])),y0=fminf(a[1],fminf(b[1],d[1])),y1=fmaxf(a[1],fmaxf(b[1],d[1]));if(x1<0||y1<0||x0>=w||y0>=h)continue;int i0=(int)ceilf(x0-.5f),i1=(int)floorf(x1-.5f),j0=(int)ceilf(y0-.5f),j1=(int)floorf(y1-.5f);if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=w)i1=w-1;if(j1>=h)j1=h-1;if(i0>i1||j0>j1)continue;
      float ar=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]);if(fabsf(ar)<1e-9f)continue;float ia=1/ar;const At*A0=M->A+F[0],*A1=M->A+F[1],*A2=M->A+F[2];float iz0=ortho>0?a[2]:1/a[2],iz1=ortho>0?b[2]:1/b[2],iz2=ortho>0?d[2]:1/d[2];
      for(int j=j0;j<=j1;j++){float py=j+.5f;for(int i=i0;i<=i1;i++){float px=i+.5f;float w1=((px-a[0])*(d[1]-a[1])-(py-a[1])*(d[0]-a[0]))*ia,w2=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))*ia,w0=1-w1-w2;if(w0<0||w1<0||w2<0)continue;float iz=w0*iz0+w1*iz1+w2*iz2,z=ortho>0?iz:1/iz;int L=ortho>0?0:z<zs[0]?1:z<zs[1]?2:0;size_t id=((size_t)j*w+i)+(size_t)L*w*h;if(z>=zb[id])continue;zb[id]=z;
         if(A){At*o=ab+id;for(int e=0;e<3;e++){float cc=(w0*A0->c[e]+w1*A1->c[e]+w2*A2->c[e])*fabsf(q->tint[e]);o->c[e]=cc>255?255:(uint8_t)cc;}o->ao=(uint8_t)(w0*A0->ao+w1*A1->ao+w2*A2->ao);float n0=w0*A0->n[0]+w1*A1->n[0]+w2*A2->n[0],n1=w0*A0->n[1]+w1*A1->n[1]+w2*A2->n[1],n2=w0*A0->n[2]+w1*A1->n[2]+w2*A2->n[2];for(int e=0;e<3;e++){float nn=(m[e*4]*n0+m[e*4+1]*n1+m[e*4+2]*n2)*is;o->n[e]=(int8_t)cl(nn,-127,127);}o->kind=A0->kind|(q->tint[0]<0?16:0);}}}}}
  free(P);free(Q);}
 size_t N2=ortho>0?(size_t)w*h:N;
#pragma omp parallel for schedule(static)
 for(size_t i=0;i<N2;i++){int b=0;float z=ZB[0][i];for(int t=1;t<used;t++)if(ZB[t][i]<z){z=ZB[t][i];b=t;}Z[i]=z;if(A)A[i]=AB[b][i];}}
// light on what draw() saw → linear light (rgb) and how much is covered (a), the mist not yet in front
typedef struct{float sun[3],sky[3],leaf[3],bias,ao0,sk;} Li;
void shade(const double*eye,const double*R,double f,int w,int h,const float*Z,const At*A,const double*sun,const Li*L,float*O){
#pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){size_t id=(size_t)j*w+i;float*o=O+4*id;float z=Z[id];if(z>1e8f){o[0]=o[1]=o[2]=o[3]=0;continue;}const At*a=A+id;float x=((i+.5f)/w-.5f)/f,y=(.5f*h-j-.5f)/w/f;float p[3];for(int k=0;k<3;k++)p[k]=eye[k]+z*(x*R[k]+y*R[3+k]+R[6+k]);float n[3]={a->n[0]/127.f,a->n[1]/127.f,a->n[2]/127.f};float vd=0;for(int k=0;k<3;k++)vd-=n[k]*(x*R[k]+y*R[3+k]+R[6+k]);if(vd<0)for(int k=0;k<3;k++)n[k]=-n[k];
   float nl=n[0]*sun[0]+n[1]*sun[1]+n[2]*sun[2],v=0;static const float q[5][2]={{0,0},{.35f,.15f},{-.2f,.3f},{-.3f,-.25f},{.2f,-.35f}};for(int k=0;k<5;k++)v+=vis_f(p[0]+q[k][0]*sun[1]+sun[0]*L->bias,p[1]-q[k][0]*sun[0]+sun[1]*L->bias,p[2]+q[k][1]+sun[2]*L->bias,.05f);v*=.2f;
   float ao=a->ao/255.f;ao=L->ao0+(1-L->ao0)*ao;float up=.62f+.38f*n[2];for(int k=0;k<3;k++){float al=a->c[k]/255.f;al*=al;float e;if(a->kind&15){float fr=nl>0?nl:0,bk=nl<0?-nl:0;e=v*L->sun[k]*(al*.35f*fr+al*((a->kind&15)==2?.30f*(k==0?.8f:1.f):L->leaf[k])*(.75f*bk+.18f));}else e=v*L->sun[k]*al*(nl>0?nl:0)*.35f;o[k]=e+al*L->sky[k]*up*ao;}o[3]=1;}}
// a photograph with distances, seen from another place. C: 4 numbers a point (what is carried along). Triangles over an edge (much nearer beside much further) are pulled to the far side and counted for less. out: C, distance, weight
void carry(const double*ke,const double*kR,double kf,int kw,int kh,const float*D,const float*C,const double*e,const double*R,double f,int w,int h,float edge,float*O,float*Z,float*G){size_t N=(size_t)w*h;
#pragma omp parallel for
 for(size_t i=0;i<N;i++){Z[i]=1e9f;G[i]=0;}
 float*P=malloc((size_t)kw*kh*12);
#pragma omp parallel for
 for(int j=0;j<kh;j++)for(int i=0;i<kw;i++){size_t q=(size_t)j*kw+i;float d=D[q],ii=i==0?-.6f:i==kw-1?kw+.6f:i+.5f,jj=j==0?-.6f:j==kh-1?kh+.6f:j+.5f,x=(ii/kw-.5f)/kf*d,y=(.5f*kh-jj)/kw/kf*d;double p[3];for(int k=0;k<3;k++)p[k]=ke[k]-e[k]+x*kR[k]+y*kR[3+k]+d*kR[6+k];float X=p[0]*R[0]+p[1]*R[1]+p[2]*R[2],Y=p[0]*R[3]+p[1]*R[4]+p[2]*R[5],z=p[0]*R[6]+p[1]*R[7]+p[2]*R[8];float*o=P+3*q;if(z>.2f){o[0]=w*.5f+X/z*f*w;o[1]=h*.5f-Y/z*f*w;o[2]=z;}else o[2]=-1;}
 int nt=omp_get_max_threads();
#pragma omp parallel num_threads(nt)
 {int me=omp_get_thread_num(),nn=omp_get_num_threads();int Y0=h*(long)me/nn,Y1=h*(long)(me+1)/nn;
  for(int j=0;j<kh-1;j++)for(int i=0;i<kw-1;i++){size_t q=(size_t)j*kw+i;size_t id[4]={q,q+1,q+kw,q+kw+1};float lo=1e9f,hi=0,y0=1e9f,y1=-1e9f;int bad=0;for(int k=0;k<4;k++){const float*p=P+3*id[k];if(p[2]<0){bad=1;break;}lo=fminf(lo,p[2]);hi=fmaxf(hi,p[2]);y0=fminf(y0,p[1]);y1=fmaxf(y1,p[1]);}if(bad||y1<Y0||y0>=Y1)continue;float g=lo/hi<edge?.02f:1.f;
   for(int t=0;t<2;t++){size_t a_=t?id[3]:id[0],b_=t?id[2]:id[1],d_=t?id[1]:id[2];const float*a=P+3*a_,*b=P+3*b_,*d=P+3*d_;float x0=fminf(a[0],fminf(b[0],d[0])),x1=fmaxf(a[0],fmaxf(b[0],d[0])),yy0=fminf(a[1],fminf(b[1],d[1])),yy1=fmaxf(a[1],fmaxf(b[1],d[1]));int i0=(int)ceilf(x0-.5f),i1=(int)floorf(x1-.5f),j0=(int)ceilf(yy0-.5f),j1=(int)floorf(yy1-.5f);if(i0<0)i0=0;if(j0<Y0)j0=Y0;if(i1>=w)i1=w-1;if(j1>=Y1)j1=Y1-1;if(i0>i1||j0>j1)continue;float ar=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]);if(fabsf(ar)<1e-12f)continue;float ia=1/ar;const float*Ca=C+4*a_,*Cb=C+4*b_,*Cd=C+4*d_;
     for(int y=j0;y<=j1;y++)for(int x=i0;x<=i1;x++){float px=x+.5f,py=y+.5f;float w1=((px-a[0])*(d[1]-a[1])-(py-a[1])*(d[0]-a[0]))*ia,w2=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))*ia,w0=1-w1-w2;if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;float z=g<1?hi*1.02f:w0*a[2]+w1*b[2]+w2*d[2];size_t o=(size_t)y*w+x;if(z>=Z[o])continue;Z[o]=z;G[o]=g;for(int k=0;k<4;k++)O[4*o+k]=w0*Ca[k]+w1*Cb[k]+w2*Cd[k];}}}}
 free(P);}
