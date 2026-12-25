// film renderer: relights traced pictures one light at a time, adds people, shadows, lanterns, snow, fire and fireworks
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef _Float16 h16;
#define SIMD _Pragma("omp simd")
#define MINF(a,b) ((a)<(b)?(a):(b))
#define MAXF(a,b) ((a)>(b)?(a):(b))
#define CL01(x) MINF(MAXF(x,0.f),1.f)
static inline float sst(float a,float b,float x){float t=(x-a)/(b-a);t=CL01(t);return t*t*(3.f-2.f*t);}
#define BK 32
typedef struct{int W,H,nl;float tw,th,cam[3],R[9];const float*z;float*iz;const h16*al,*alb,*nr;const h16*lay[20];float*bb;int bw,hh;}Scene;
static inline void rowray(const Scene*s,float py,float*b,float*dx){ // P = cam + (b + dx*px)*z
  for(int c=0;c<3;c++){b[c]=s->R[3+c]*py*s->th-s->R[6+c];dx[c]=s->R[c]*s->tw;}}
Scene*scene_new(int W,int H,float tw,float th,const float*cam,const float*R,const float*z,const h16*al,const h16*alb,const h16*nr,int nl,const h16*lay){
  Scene*s=calloc(1,sizeof*s);s->W=W;s->H=H;s->tw=tw;s->th=th;memcpy(s->cam,cam,12);memcpy(s->R,R,36);s->z=z;s->al=al;s->alb=alb;s->nr=nr;s->nl=nl;size_t N=(size_t)W*H;for(int i=0;i<nl;i++)s->lay[i]=lay+N*3*i;
  s->iz=aligned_alloc(64,((N*4+63)/64)*64);for(size_t i=0;i<N;i++)s->iz[i]=1.f/z[i];
  s->bw=(W/2+BK-1)/BK;s->hh=H/2;s->bb=malloc(sizeof(float)*4*s->bw*s->hh);
  for(int y=0;y<s->hh;y++){float b[3],d[3];rowray(s,1.f-(2*y+1.f)/H*2.f,b,d);for(int k=0;k<s->bw;k++){float m[4]={1e9,-1e9,1e9,-1e9};for(int x=k*BK;x<(k+1)*BK&&x<W/2;x++){float px=(2*x+1.f)/W*2-1,zz=z[(size_t)(2*y)*W+2*x];if(zz>200)zz=200;float X=cam[0]+(b[0]+d[0]*px)*zz,Y=cam[1]+(b[1]+d[1]*px)*zz;m[0]=MINF(m[0],X);m[1]=MAXF(m[1],X);m[2]=MINF(m[2],Y);m[3]=MAXF(m[3],Y);}memcpy(s->bb+4*(y*s->bw+k),m,16);}}
  return s;}
void scene_free(Scene*s){free(s->iz);free(s->bb);free(s);}
static inline float boxd2(const float*m,float x,float y){float dx=MAXF(MAXF(m[0]-x,x-m[1]),0.f),dy=MAXF(MAXF(m[2]-y,y-m[3]),0.f);return dx*dx+dy*dy;}
// soft shadow of an upright rounded post
static inline float cap(float wx,float wy,float wz,float Dx,float Dy,float Dz,float len,float h,float soft){ // w = P-A, axis u=(0,0,1.18h)
  float uz=1.18f*h,b=Dz*uz,cc=uz*uz,d=Dx*wx+Dy*wy+Dz*wz,e=uz*wz,den=MAXF(cc-b*b,1e-4f);float t=(e-b*d)/den;t=CL01(t);float s=b*t-d;s=MINF(MAXF(s,0.f),len);t=(e+b*s)/cc;t=CL01(t);s=b*t-d;s=MINF(MAXF(s,0.f),len);
  float r=(.27f-.14f*t)*h,qx=wx+Dx*s,qy=wy+Dy*s,qz=wz+Dz*s-uz*t,dist=sqrtf(qx*qx+qy*qy+qz*qz),pen=.035f+soft*s;float a=sst(r-pen,r+pen,dist),k=sst(.02f,.16f,s);return 1.f+(a-1.f)*k;}
static inline float air(float bx,float by,float bz,float rx,float ry,float rz,float t){float b=bx*rx+by*ry+bz*rz,h2=bx*bx+by*by+bz*bz-b*b;float h=sqrtf(MAXF(h2,0.f)+.05f);return (atanf((t-b)/h)+atanf(b/h))/h;}
// rows of half-size helper values: 0..2 lamp shadows, 3 moon/sun shadow, 4 contact, 5 glow in the air, 6.. lantern shadows
#define NAUX 22
static void auxrow(const Scene*s,int y,int xa,int xb,float*A,int st,int nlamp,const float*lp,const float*li,int nlan,const float*lan,int nc,const float*C,const float*moon,float msoft,float fog,float shR){
  float b[3],d[3];rowray(s,1.f-(2*y+1.f)/s->H*2.f,b,d);const float*zr=s->z+(size_t)(2*y)*s->W;const float*cam=s->cam;int n=xb-xa,na=6+nlan;for(int k=0;k<na;k++){float*q=A+k*st;float v=k==5?0.f:1.f;for(int i=0;i<n;i++)q[i]=v;}
  for(int bk=xa/BK;bk*BK<xb;bk++){int a0=MAXF(bk*BK,xa),a1=MINF((bk+1)*BK,xb),m=a1-a0;if(m<=0)continue;const float*bb=s->bb+4*(y*s->bw+bk);float X[BK],Y[BK],Z[BK],zz[BK],rl[BK],rx[BK],ry[BK],rz[BK];
    SIMD for(int i=0;i<m;i++){float px=(2*(a0+i)+1.f)/s->W*2.f-1.f,z=MINF(zr[2*(a0+i)],3000.f);float vx=b[0]+d[0]*px,vy=b[1]+d[1]*px,vz=b[2]+d[2]*px;zz[i]=z;rl[i]=sqrtf(vx*vx+vy*vy+vz*vz);rx[i]=vx/rl[i];ry[i]=vy/rl[i];rz[i]=vz/rl[i];X[i]=cam[0]+vx*z;Y[i]=cam[1]+vy*z;Z[i]=cam[2]+vz*z;}
    float*A0=A+(a0-xa);
    if(fog>0){float*g=A0+5*st;for(int l=0;l<nlamp;l++)if(li[l]>0){float bx=lp[3*l]-cam[0],by=lp[3*l+1]-cam[1],bz=lp[3*l+2]-cam[2],w=li[l]*fog;SIMD for(int i=0;i<m;i++)g[i]+=w*air(bx,by,bz,rx[i],ry[i],rz[i],zz[i]*rl[i]);}
      for(int l=0;l<nlan;l++){float bx=lan[6*l]-cam[0],by=lan[6*l+1]-cam[1],bz=lan[6*l+2]-cam[2],w=lan[6*l+3]*fog*.75f;if(w<1e-6f)continue;SIMD for(int i=0;i<m;i++)g[i]+=w*air(bx,by,bz,rx[i],ry[i],rz[i],zz[i]*rl[i]);}}
    if(bb[0]>1e8)continue;
    for(int c=0;c<nc;c++){const float*q=C+4*c;float h=q[3],cx=q[0],cy=q[1],cz=q[2]+.22f*h,d2=boxd2(bb,cx,cy);if(d2>shR*shR)continue;
      if(d2<2.f){float*g=A0+4*st;float k=1.f/(.085f*h*h);SIMD for(int i=0;i<m;i++){float ex=X[i]-cx,ey=Y[i]-cy,hz=MAXF(Z[i]-q[2],0.f);g[i]*=1.f-.62f*expf(-(ex*ex+ey*ey)*k-hz*3.5f);}}
      {float*g=A0+3*st;SIMD for(int i=0;i<m;i++)g[i]*=cap(X[i]-cx,Y[i]-cy,Z[i]-cz,moon[0],moon[1],moon[2],30.f,h,msoft);}
      for(int l=0;l<nlamp;l++)if(li[l]>0){float*g=A0+l*st,ax=lp[3*l],ay=lp[3*l+1],az=lp[3*l+2];SIMD for(int i=0;i<m;i++){float Dx=ax-X[i],Dy=ay-Y[i],Dz=az-Z[i],L=sqrtf(Dx*Dx+Dy*Dy+Dz*Dz)+1e-4f;g[i]*=cap(X[i]-cx,Y[i]-cy,Z[i]-cz,Dx/L,Dy/L,Dz/L,L,h,.045f);}}
      for(int l=0;l<nlan;l++){const float*q2=lan+6*l;float ex=q2[0]-cx,ey=q2[1]-cy;if(ex*ex+ey*ey>9.f||boxd2(bb,q2[0],q2[1])>64.f||q2[3]<=0)continue;float*g=A0+(6+l)*st,ax=q2[0],ay=q2[1],az=q2[2];SIMD for(int i=0;i<m;i++){float Dx=ax-X[i],Dy=ay-Y[i],Dz=az-Z[i],L=sqrtf(Dx*Dx+Dy*Dy+Dz*Dz)+1e-4f;g[i]*=cap(X[i]-cx,Y[i]-cy,Z[i]-cz,Dx/L,Dy/L,Dz/L,MAXF(L-.12f,0.f),h,.05f);}}
    }}}
#include <time.h>
float TM[8];static inline double tk(void){struct timespec q;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&q);return q.tv_sec+q.tv_nsec*1e-9;}
void shade(const Scene*s,int x0,int y0,int x1,int y1,const float*I,const int*mode,int nlamp,const float*lp,const float*li,int nlan,const float*lan,int nc,const float*C,const float*moon,float msoft,float fog,const float*airc,const float*foot,const float*sky,int SW,int SH,const float*hz /*rgb,dist,amount, sun xyz, sunrgb*/,float lanR,float firek,float*out){
  int W=s->W,n=x1-x0;size_t N=(size_t)W*s->H;int xa=x0/2,xb=MINF((x1+1)/2+1,W/2),st=((xb-xa)+15)/16*16+16;int na=6+nlan;float*A=aligned_alloc(64,sizeof(float)*st*na*2);float*Q=aligned_alloc(64,sizeof(float)*(size_t)((n+31)/16*16)*(na+12));int qs=(n+31)/16*16;int have[2]={-1,-1};
  float*cr=Q+na*qs,*cg=cr+qs,*cb=cg+qs,*wx=cb+qs,*wy=wx+qs,*wz=wy+qs,*rr=wz+qs,*dep=rr+qs,*tx=dep+qs,*ty=tx+qs;
  for(int y=y0;y<y1;y++){double t0=tk(),t1;float fy=(y-.5f)/2.f;int k0=(int)floorf(fy);float ft=fy-k0;int ky[2]={k0<0?0:k0,k0+1>s->hh-1?s->hh-1:k0+1};if(ky[0]>s->hh-1)ky[0]=s->hh-1;float*Ar[2];
    for(int j=0;j<2;j++){int slot=ky[j]&1;if(have[slot]!=ky[j]){auxrow(s,ky[j],xa,xb,A+slot*st*na,st,nlamp,lp,li,nlan,lan,nc,C,moon,msoft,fog,11.f);have[slot]=ky[j];}Ar[j]=A+slot*st*na;}
    t1=tk();TM[0]+=t1-t0;t0=t1;
    {int m2=xb-xa,h0=x0/2-xa;float T2[2048+32];for(int a=0;a<na;a++){const float*p=Ar[0]+a*st,*q=Ar[1]+a*st;float*o=Q+a*qs;float*T=T2+16;SIMD for(int i=0;i<m2;i++)T[i]=p[i]+(q[i]-p[i])*ft;T[-1]=T[0];for(int i=m2;i<m2+4;i++)T[i]=T[m2-1];int hn=(n+1)/2;const float*U=T+h0;SIMD for(int i=0;i<hn;i++){o[2*i]=U[i-1]*.25f+U[i]*.75f;o[2*i+1]=U[i]*.75f+U[i+1]*.25f;}}}
    t1=tk();TM[1]+=t1-t0;t0=t1;
    float b[3],d[3];rowray(s,1.f-(y+.5f)/s->H*2.f,b,d);size_t r0=(size_t)y*W+x0;const float*zr=s->z+r0;const h16*al=s->al+r0;
    SIMD for(int i=0;i<n;i++){float px=(x0+i+.5f)/W*2.f-1.f,z=MINF(zr[i],3000.f);wx[i]=s->cam[0]+(b[0]+d[0]*px)*z;wy[i]=s->cam[1]+(b[1]+d[1]*px)*z;wz[i]=s->cam[2]+(b[2]+d[2]*px)*z;cr[i]=cg[i]=cb[i]=0.f;}
    if(foot){const float*f=foot+3*r0;SIMD for(int i=0;i<n;i++){dep[i]=f[3*i];tx[i]=f[3*i+1];ty[i]=f[3*i+2];}}else memset(dep,0,sizeof(float)*qs*3);
    const float*ao=Q+4*qs,*ms=Q+3*qs;
    t1=tk();TM[2]+=t1-t0;t0=t1;
    for(int l=0;l<s->nl;l++){float ir=I[3*l],ig=I[3*l+1],ib=I[3*l+2];if(ir+ig+ib<=1e-5f)continue;const h16*L=s->lay[l]+r0,*Lg=L+N,*Lb=Lg+N;int m=mode[l];
      if(m>=1&&m<=3){const float*sh=Q+(m-1)*qs;float ax=lp[3*(m-1)],ay=lp[3*(m-1)+1];SIMD for(int i=0;i<n;i++){float Dx=ax-wx[i],Dy=ay-wy[i],q=1.f/sqrtf(Dx*Dx+Dy*Dy+.01f);float k=1.f-dep[i]*.48f+(tx[i]*Dx+ty[i]*Dy)*q*1.15f;k=MAXF(k,.12f)*sh[i]*ao[i];rr[i]=k;}}
      else if(m==4){SIMD for(int i=0;i<n;i++)rr[i]=(1.f+(ms[i]*(ao[i]*.9f+.1f)-1.f)*.68f)*(1.f-dep[i]*.42f+(tx[i]*moon[0]+ty[i]*moon[1])*.75f);}
      else SIMD for(int i=0;i<n;i++)rr[i]=(1.f-dep[i]*.45f)*(.42f+.58f*ao[i]*(.5f+.5f*ms[i]));
      if(m==5||m==3&&0){}
      if(firek>0&&mode[l]>=1&&mode[l]<=3&&li[mode[l]-1]<0){}
      SIMD for(int i=0;i<n;i++){float R=(float)L[i]*ir,G=(float)Lg[i]*ig,B=(float)Lb[i]*ib;float k=rr[i];cr[i]+=R*k;cg[i]+=G*k;cb[i]+=B*k;}}
    t1=tk();TM[3]+=t1-t0;t0=t1;
    if(nlan){float*fa=cb+0;(void)fa;static __thread float FB[7*2592+64];float*f0=FB,*f1=FB+2592,*f2=FB+2*2592,*g0=FB+3*2592,*g1=FB+4*2592,*g2=FB+5*2592,*g3=FB+6*2592;
      {const h16*a0=s->alb+r0,*n0=s->nr+r0;SIMD for(int i=0;i<n;i++)f0[i]=(float)a0[i]*(float)al[i];SIMD for(int i=0;i<n;i++)f1[i]=(float)a0[i+N]*(float)al[i];SIMD for(int i=0;i<n;i++)f2[i]=(float)a0[i+2*N]*(float)al[i];SIMD for(int i=0;i<n;i++)g0[i]=(float)n0[i]+tx[i]*1.1f;SIMD for(int i=0;i<n;i++)g1[i]=(float)n0[i+N]+ty[i]*1.1f;SIMD for(int i=0;i<n;i++)g2[i]=(float)n0[i+2*N];SIMD for(int i=0;i<n;i++)g3[i]=1.f-dep[i]*.4f;}
      const float*bbr=s->bb+4*(MINF(y/2,s->hh-1)*s->bw);float R2=lanR*lanR,iR2=1.f/R2;
      for(int l=0;l<nlan;l++){const float*q=lan+6*l;if(q[3]<=0)continue;const float*sh=Q+(6+l)*qs;
        for(int bk=x0/(2*BK);bk*2*BK<x1;bk++){if(boxd2(bbr+4*bk,q[0],q[1])>R2)continue;int a=MAXF(bk*2*BK-x0,0),e=MINF((bk+1)*2*BK-x0,n);
          SIMD for(int i=a;i<e;i++){float Dx=q[0]-wx[i],Dy=q[1]-wy[i],Dz=q[2]-wz[i],d2=Dx*Dx+Dy*Dy+Dz*Dz,iv=1.f/sqrtf(d2+1e-5f);float nl=(g0[i]*Dx+g1[i]*Dy+g2[i]*Dz)*iv*.88f+.12f;nl=CL01(nl);float k=MAXF(1.f-d2*iR2,0.f);float ee=nl/(d2+.22f)*(sh[i]*.96f+.04f)*g3[i]*k;cr[i]+=f0[i]*q[3]*ee;cg[i]+=f1[i]*q[4]*ee;cb[i]+=f2[i]*q[5]*ee;}}}}
    t1=tk();TM[4]+=t1-t0;t0=t1;
    // haze, sky, glow
    float sv=(y+.5f)/s->H*SH-.5f;int sy=(int)floorf(sv);float sf=sv-sy;int sy0=sy<0?0:sy>SH-1?SH-1:sy,sy1=sy+1<0?0:sy+1>SH-1?SH-1:sy+1;const float*S0=sky+(size_t)sy0*SW*3,*S1=sky+(size_t)sy1*SW*3;const float*gl=Q+5*qs;float*o=out+(size_t)(y-y0)*n*4;
    SIMD for(int i=0;i<n;i++){float a=(float)al[i],z=MINF(zr[i],9000.f);float f=(1.f-expf(-MAXF(z-60.f,0.f)/hz[3]))*hz[4]*a;float px=(x0+i+.5f)/W*2.f-1.f,vx=b[0]+d[0]*px,vy=b[1]+d[1]*px,vz=b[2]+d[2]*px,iv=1.f/sqrtf(vx*vx+vy*vy+vz*vz);float sd=(vx*hz[5]+vy*hz[6]+vz*hz[7])*iv;sd=MAXF(sd,0.f);float s2=sd*sd,s4=s2*s2,s8=s4*s4,s16=s8*s8,s32=s16*s16;float sg=s8*sd+.75f*s32*s16*s8;
      float hr=hz[0]+hz[8]*sg,hg=hz[1]+hz[9]*sg,hb=hz[2]+hz[10]*sg;
      float su=(x0+i+.5f)/W*SW-.5f;su=MAXF(su,0.f);int ix=(int)su;ix=ix>SW-2?SW-2:ix;float sx=su-ix;float w=1.f-a;
      float k0r=S0[3*ix]+(S0[3*ix+3]-S0[3*ix])*sx,k1r=S1[3*ix]+(S1[3*ix+3]-S1[3*ix])*sx,k0g=S0[3*ix+1]+(S0[3*ix+4]-S0[3*ix+1])*sx,k1g=S1[3*ix+1]+(S1[3*ix+4]-S1[3*ix+1])*sx,k0b=S0[3*ix+2]+(S0[3*ix+5]-S0[3*ix+2])*sx,k1b=S1[3*ix+2]+(S1[3*ix+5]-S1[3*ix+2])*sx;
      o[4*i]=cr[i]+(hr*a-cr[i])*f+(k0r+(k1r-k0r)*sf)*w+gl[i]*airc[0];o[4*i+1]=cg[i]+(hg*a-cg[i])*f+(k0g+(k1g-k0g)*sf)*w+gl[i]*airc[1];o[4*i+2]=cb[i]+(hb*a-cb[i])*f+(k0b+(k1b-k0b)*sf)*w+gl[i]*airc[2];o[4*i+3]=a;}
    t1=tk();TM[5]+=t1-t0;
  }
  free(A);free(Q);}
// lean the camera a little: every pixel slides by its own distance, then smooth resampling
#include <immintrin.h>
static inline void mitch(float t,float*w){float a=1+t,b=t,c=1-t,d=2-t;const float B=.25f,C=.40f;
  #define M1(x) (((12-9*B-6*C)*(x)*(x)*(x)+(-18+12*B+6*C)*(x)*(x)+(6-2*B))/6.f)
  #define M2(x) (((-B-6*C)*(x)*(x)*(x)+(6*B+30*C)*(x)*(x)+(-12*B-48*C)*(x)+(8*B+24*C))/6.f)
  w[0]=M2(a);w[1]=M1(b);w[2]=M1(c);w[3]=M2(d);}
void warp(const Scene*s,const float*src,int x0,int y0,int x1,int y1,const float*v /*cx cy hx hy shx shy iz0*/,int OW,int OH,float*out,float*zo){
  int n=x1-x0,m=y1-y0,W=s->W,H=s->H;float*ux=aligned_alloc(64,4*(OW+32)),*uy=aligned_alloc(64,4*(OW+32));float sx=v[4]/s->tw,sy=v[5]/s->th;int par=fabsf(v[4])+fabsf(v[5])>1e-5f;
  for(int y=0;y<OH;y++){float qy=v[1]+v[3]*(1.f-(y+.5f)/OH*2.f);SIMD for(int x=0;x<OW;x++){float qx=v[0]+v[2]*((x+.5f)/OW*2.f-1.f),p=qx,r=qy;
      if(par)for(int k=0;k<3;k++){float fx=(p*.5f+.5f)*W-.5f,fy=(.5f-r*.5f)*H-.5f;fx=MINF(MAXF(fx,0.f),W-1.001f);fy=MINF(MAXF(fy,0.f),H-1.001f);int ix=(int)fx,iy=(int)fy;fx-=ix;fy-=iy;int j=iy*W+ix;float a=s->iz[j],b=s->iz[j+1],c=s->iz[j+W],d=s->iz[j+W+1];float z=a+(b-a)*fx;float z2=c+(d-c)*fx;z+=(z2-z)*fy;p=qx+sx*(z-v[6]);r=qy+sy*(z-v[6]);}
      ux[x]=(p*.5f+.5f)*W-.5f;uy[x]=(.5f-r*.5f)*H-.5f;}
    float*o=out+(size_t)y*OW*4;float*zz=zo+(size_t)y*OW;
    for(int x=0;x<OW;x++){float fx=ux[x]-x0,fy=uy[x]-y0;int ix=(int)floorf(fx),iy=(int)floorf(fy);float wx[4],wy[4];mitch(fx-ix,wx);mitch(fy-iy,wy);int nx=(int)(ux[x]+.5f),ny=(int)(uy[x]+.5f);nx=nx<0?0:nx>W-1?W-1:nx;ny=ny<0?0:ny>H-1?H-1:ny;zz[x]=s->z[(size_t)ny*W+nx];
      __m128 acc=_mm_setzero_ps();for(int j=0;j<4;j++){int yy=iy-1+j;yy=yy<0?0:yy>m-1?m-1:yy;const float*R=src+(size_t)yy*n*4;__m128 a;if(ix>=1&&ix<n-2){const float*q=R+4*(ix-1);a=_mm_mul_ps(_mm_loadu_ps(q),_mm_set1_ps(wx[0]));a=_mm_fmadd_ps(_mm_loadu_ps(q+4),_mm_set1_ps(wx[1]),a);a=_mm_fmadd_ps(_mm_loadu_ps(q+8),_mm_set1_ps(wx[2]),a);a=_mm_fmadd_ps(_mm_loadu_ps(q+12),_mm_set1_ps(wx[3]),a);}
        else{a=_mm_setzero_ps();for(int i=0;i<4;i++){int xx=ix-1+i;xx=xx<0?0:xx>n-1?n-1:xx;a=_mm_fmadd_ps(_mm_loadu_ps(R+4*xx),_mm_set1_ps(wx[i]),a);}}acc=_mm_fmadd_ps(a,_mm_set1_ps(wy[j]),acc);}
      _mm_storeu_ps(o+4*x,_mm_max_ps(acc,_mm_setzero_ps()));}}
  free(ux);free(uy);}
// ── noise
static inline float hh(float x,float y){float a=x*123.34f,b=y*456.21f;a-=floorf(a);b-=floorf(b);float d=a*(a+45.32f)+b*(b+45.32f);a+=d;b+=d;float r=a*b;return r-floorf(r);}
static inline float vn(float x,float y){float ix=floorf(x),iy=floorf(y),fx=x-ix,fy=y-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);float a=hh(ix,iy),b=hh(ix+1,iy),c=hh(ix,iy+1),d=hh(ix+1,iy+1);float u=a+(b-a)*fx,v=c+(d-c)*fx;return u+(v-u)*fy;}
static inline float fbm(float x,float y){float a=.5f,s=0;for(int i=0;i<4;i++){s+=a*vn(x,y);x=x*2.03f+17.1f;y=y*2.03f+9.2f;a*=.5f;}return s;}
static inline float p13(float r){float a=r*r,b=a*a,c=b*b;return c*b*r;}
void sky(const Scene*s,int SW,int SH,float t,float aur,const float*zen,const float*hor,const float*glow /*sunxyz, rgb, k, disc*/,float cloud,const float*cc,int steps,float*o){
  int WW=(SW+15)/16*16;float*b=aligned_alloc(64,4*WW*8);float*dx=b,*dy=b+WW,*dz=b+2*WW,*cr=b+3*WW,*cg=b+4*WW,*cb=b+5*WW,*jt=b+6*WW;
  for(int y=0;y<SH;y++){float py=1.f-(y+.5f)/SH*2.f;float rb[3],rd[3];rowray(s,py,rb,rd);
    SIMD for(int x=0;x<SW;x++){float px=(x+.5f)/SW*2-1,X=rb[0]+rd[0]*px,Y=rb[1]+rd[1]*px,Z=rb[2]+rd[2]*px,q=1.f/sqrtf(X*X+Y*Y+Z*Z);dx[x]=X*q;dy[x]=Y*q;dz[x]=Z*q;cr[x]=cg[x]=cb[x]=0;jt[x]=hh(x*.717f+3.1f,y*.531f+1.7f);}
    if(aur>1e-4f)for(int i=0;i<steps;i++){SIMD for(int x=0;x<SW;x++){float z=MAXF(dz[x],.004f);float S=(i+jt[x])/steps,alt=(1.f+S*1.35f)*.62f/(z+.11f);float Px=dx[x]*alt+.9f,Py=dy[x]*alt+.4f;
        float wx=Px+.55f*vn(Px*.9f+t*.021f,Py*.9f+3.f)+.10f*vn(Px*4.f+t*.06f,Py*4.f+t*.06f),wy=Py+.55f*vn(Px*1.1f+8.f,Py*1.1f-t*.017f)+.10f*vn(Px*4.3f-t*.05f,Py*4.3f-t*.05f);
        float r=1.f-fabsf(2.f*vn(wx*.62f,wy*1.5f+t*.008f)-1.f),r2=1.f-fabsf(2.f*vn(wx*1.3f+5.f,wy*.75f-t*.011f)-1.f);float c=p13(r)+.55f*p13(r2)*r2*r2*r2*r2;float q=vn(wx*17.f+wy*5.f,t*.23f);float st=.45f+.85f*q*sqrtf(q);
        float fall=sst(0.f,.05f,S)*expf(-S*3.1f);float m1=sst(.05f,.4f,S),m2=sst(.32f,.85f,S);float gr=.10f-.04f*m1,gg=1.f-.28f*m1,gb=.42f+.36f*m1;gr+=(.62f-gr)*m2;gg+=(.16f-gg)*m2;gb+=(.95f-gb)*m2;float k=c*st*fall;cr[x]+=k*gr;cg[x]+=k*gg;cb[x]+=k*gb;}}
    float*O=o+(size_t)y*SW*3;
    SIMD for(int x=0;x<SW;x++){float e=MAXF(dz[x],0.f),u=MINF(e*1.6f,1.f);u=powf(u,.55f);float k=aur*.62f/steps*sst(.015f,.16f,dz[x]);float h=expf(-e*7.f);float R=hor[0]+(zen[0]-hor[0])*u,G=hor[1]+(zen[1]-hor[1])*u,B=hor[2]+(zen[2]-hor[2])*u;
      float sd=MAXF(dx[x]*glow[0]+dy[x]*glow[1]+dz[x]*glow[2],0.f);float hl=sqrtf(dx[x]*dx[x]+dy[x]*dy[x])+1e-4f,gl=sqrtf(glow[0]*glow[0]+glow[1]*glow[1])+1e-4f;float az=MAXF((dx[x]*glow[0]+dy[x]*glow[1])/(hl*gl),0.f);float a6=az*az*az;a6*=a6;float lg=sst(.02f,.14f,e);
      if(cloud>0){float cx=dx[x]/(dz[x]+.09f),cy=dy[x]/(dz[x]+.09f);float cl=fbm(cx*1.3f+t*.006f,cy*2.3f+2.f);cl=sst(.50f,.82f,cl)*lg*cloud;float w=sst(0.f,.5f,e);R+=(cc[0]+(cc[3]-cc[0])*w-R)*cl;G+=(cc[1]+(cc[4]-cc[1])*w-G)*cl;B+=(cc[2]+(cc[5]-cc[2])*w-B)*cl;}
      float g=h*(.25f+.75f*a6)*.8f+powf(sd,26.f)*.42f*1.4f+powf(sd,420.f)*2.2f;R+=glow[3]*g*glow[6];G+=glow[4]*g*glow[6];B+=glow[5]*g*glow[6];float dc=sst(.99972f,.99985f,sd)*glow[7];
      O[3*x]=R+cr[x]*k+dc*30.f;O[3*x+1]=G+cg[x]*k+dc*17.f;O[3*x+2]=B+cb[x]*k+dc*7.f;}}
  free(b);}
// ── footprints pressed into the snow, straight onto the measured ground
void footprint(const Scene*s,float*F,const float*P /*x y z heading scale*/,int n){
  for(int k=0;k<n;k++){const float*p=P+5*k;float dx=p[0]-s->cam[0],dy=p[1]-s->cam[1],dz=p[2]-s->cam[2];const float*R=s->R;float cx=R[0]*dx+R[1]*dy+R[2]*dz,cy=R[3]*dx+R[4]*dy+R[5]*dz,cz=-(R[6]*dx+R[7]*dy+R[8]*dz);if(cz<.8f)continue;float u=(cx/(cz*s->tw)*.5f+.5f)*s->W,v=(.5f-cy/(cz*s->th)*.5f)*s->H,rad=.27f*p[4]/(cz*s->th)*.5f*s->H+2;
    float S=sinf(p[3]),C=cosf(p[3]);int xa=MAXF((int)(u-rad),0),xb=MINF((int)(u+rad)+1,s->W),ya=MAXF((int)(v-rad),0),yb=MINF((int)(v+rad)+1,s->H);
    for(int y=ya;y<yb;y++){float b[3],d[3];rowray(s,1.f-(y+.5f)/s->H*2.f,b,d);for(int x=xa;x<xb;x++){size_t j=(size_t)y*s->W+x;float z=s->z[j];if(z>cz*1.2f||z<cz*.8f)continue;float px=(x+.5f)/s->W*2-1,X=s->cam[0]+(b[0]+d[0]*px)*z-p[0],Y=s->cam[1]+(b[1]+d[1]*px)*z-p[1],Z=s->cam[2]+(b[2]+d[2]*px)*z-p[2];if(fabsf(Z)>.35f)continue;
        float a=(X*C-Y*S)/(.082f*p[4]),q=(X*S+Y*C)/(.165f*p[4]);float s1=hypotf(a*1.55f/1.3f,(q-.22f)*1.35f),h1=hypotf(a*1.9f/1.3f,(q+.52f)*2.3f)+.02f,D=MINF(s1,h1);if(D>1.3f)continue;float m=1.f-sst(.60f,1.f,D),rim=(1.f-sst(.98f,1.25f,D))*sst(.62f,.98f,D);float gl=hypotf(a,q)+1e-4f,gx=a/gl*rim,gy=q/gl*rim;float w=MAXF(m,rim*.8f)*.9f;float tx=-(gx*C+gy*S),ty=-(-gx*S+gy*C);float*f=F+3*j;f[0]+=(m-f[0])*w;f[1]+=(tx*w-f[1])*w;f[2]+=(ty*w-f[2])*w;}}}}
// ── people
static float*ZB=0;static int ZW=0,ZH=0;
typedef struct{const float*pos,*nor;/* nf*nv*3 , nf*nv*4 (nx ny nz cavity)*/const float*col;const uint8_t*mat;const uint16_t*idx;int nv,nt;}Man;
Man*man_new(const float*pos,const float*nor,const float*col,const uint8_t*mat,const uint16_t*idx,int nv,int nt){Man*m=malloc(sizeof*m);m->pos=pos;m->nor=nor;m->col=col;m->mat=mat;m->idx=idx;m->nv=nv;m->nt=nt;return m;}
// p: 0-2 xyz,3 scale,4 sin a,5 cos a,6 kind,7 blend,8 fa,9 fb,10 ff,11 ga,12 gb,13 gf,14-16 tint,17-19 sky,20-22 snow,23 flick,24 frost, 25 nd, 26.. nd*(dx dy dz r g b) , then 4 points *(x y z r g b)
#define PSZ 100
void people(const Scene*s,const Man*M,int np,const float*PP,const float*v,int OW,int OH,float*out,float*zo){
  int SW=OW*2,SH=OH*2;if(ZW!=SW||ZH!=SH){free(ZB);ZB=malloc(sizeof(float)*(size_t)SW*SH);ZW=SW;ZH=SH;for(size_t i=0;i<(size_t)SW*SH;i++)ZB[i]=1e9f;}
  int nv=M->nv;float*b=malloc(sizeof(float)*nv*16);float*sx=b,*sy=b+nv,*sz=b+2*nv,*fr=b+3*nv,*br=b+6*nv,*ob=b+9*nv;
  static float*AC=0;static size_t acn=0;if(acn!=(size_t)SW*SH*3){free(AC);acn=(size_t)SW*SH*3;AC=malloc(sizeof(float)*acn);}
  int BX0=SW,BY0=SH,BX1=0,BY1=0;
  for(int k=0;k<np;k++){const float*p=PP+PSZ*k;float S=p[4],C=p[5],sc=p[3];const float*pa=M->pos+(size_t)(int)p[8]*nv*3,*pb=M->pos+(size_t)(int)p[9]*nv*3,*pc=M->pos+(size_t)(int)p[11]*nv*3,*pd=M->pos+(size_t)(int)p[12]*nv*3,*na=M->nor+(size_t)(int)p[8]*nv*4,*nb=M->nor+(size_t)(int)p[9]*nv*4,*nc=M->nor+(size_t)(int)p[11]*nv*4,*nd=M->nor+(size_t)(int)p[12]*nv*4;float bl=p[7],f1=p[10],f2=p[13];int nD=(int)p[25];const float*DL=p+26,*PL=p+26+6*nD;
    float mnx=1e9,mxx=-1e9,mny=1e9,mxy=-1e9;
    for(int i=0;i<nv;i++){float x[3],n[4];for(int c=0;c<3;c++){float a=pa[3*i+c]+(pb[3*i+c]-pa[3*i+c])*f1,q=pc[3*i+c]+(pd[3*i+c]-pc[3*i+c])*f2;x[c]=q+(a-q)*bl;}for(int c=0;c<4;c++){float a=na[4*i+c]+(nb[4*i+c]-na[4*i+c])*f1,q=nc[4*i+c]+(nd[4*i+c]-nc[4*i+c])*f2;n[c]=q+(a-q)*bl;}
      ob[3*i]=x[0];ob[3*i+1]=x[1];ob[3*i+2]=x[2];float X=x[0]*sc,Y=x[1]*sc,Zz=x[2]*sc-.035f;float wx=p[0]+C*X+S*Y,wy=p[1]-S*X+C*Y,wz=p[2]+Zz;float Nx=C*n[0]+S*n[1],Ny=-S*n[0]+C*n[1],Nz=n[2],nl=1.f/(sqrtf(Nx*Nx+Ny*Ny+Nz*Nz)+1e-6f);Nx*=nl;Ny*=nl;Nz*=nl;
      float dx=wx-s->cam[0],dy=wy-s->cam[1],dz=wz-s->cam[2];const float*R=s->R;float cx=R[0]*dx+R[1]*dy+R[2]*dz,cy=R[3]*dx+R[4]*dy+R[5]*dz,cz=-(R[6]*dx+R[7]*dy+R[8]*dz);cz=MAXF(cz,.05f);float px=cx/(cz*s->tw)-v[4]/s->tw*(1.f/cz-v[6]),py=cy/(cz*s->th)-v[5]/s->th*(1.f/cz-v[6]);
      sx[i]=((px-v[0])/v[2]*.5f+.5f)*SW;sy[i]=(.5f-(py-v[1])/v[3]*.5f)*SH;sz[i]=cz;int m=M->mat[i];int hide=(m>=6&&m<=7&&p[6]>.5f)||(m>=8&&p[6]<.5f);if(hide){sz[i]=-1;continue;}
      mnx=MINF(mnx,sx[i]);mxx=MAXF(mxx,sx[i]);mny=MINF(mny,sy[i]);mxy=MAXF(mxy,sy[i]);
      int cloth=m==0;float vx=-dx,vy=-dy,vz=-dz,vl=1.f/sqrtf(vx*vx+vy*vy+vz*vz);vx*=vl;vy*=vl;vz*=vl;
      for(int side=0;side<2;side++){float*o=(side?br:fr)+3*i;if(side&&!cloth){o[0]=fr[3*i];o[1]=fr[3*i+1];o[2]=fr[3*i+2];continue;}float sg=side?-1.f:1.f,ax=Nx*sg,ay=Ny*sg,az=Nz*sg;float al[3];const float*c0=M->col+3*i;if(m==7||m==9){o[0]=4.2f*p[23];o[1]=2.1f*p[23];o[2]=.61f*p[23];continue;}
        if(cloth){float q=c0[0]*2.f;al[0]=p[14]*q;al[1]=p[15]*q;al[2]=p[16]*q;}else{al[0]=c0[0];al[1]=c0[1];al[2]=c0[2];if(m==3){al[0]*=p[90];al[1]*=p[91];al[2]*=p[92];}else if(m==4){al[0]=p[93];al[1]=p[94];al[2]=p[95];}}
        float ao=1.f;if(cloth){float kv=(n[3]*2.f-1.f)*sg;ao=1.f-MAXF(kv,0.f)*1.5f;ao=MINF(MAXF(ao,.25f),1.f);float q=1.f+MAXF(-kv,0.f)*.5f;al[0]*=q;al[1]*=q;al[2]*=q;if(side)ao*=.30f+.25f*(1.f-sst(.2f,1.f,x[2]));}else{if(x[2]<1.3f)ao*=.62f;if(x[2]>1.33f&&x[1]>.02f&&m==2){ao*=1.15f;al[0]*=1.25f;al[1]*=1.08f;}}ao*=.72f+.28f*sst(0.f,.55f,x[2]);
        float fz=side?0.f:sst(.55f,.95f,az)*sst(.42f,.66f,vn(x[0]*34.f+x[2]*9.f,x[1]*34.f+x[2]*9.f))*p[24]*.85f;al[0]+=(.82f-al[0])*fz;al[1]+=(.86f-al[1])*fz;al[2]+=(.92f-al[2])*fz;
        float up=az*.5f+.5f,r[3];for(int c=0;c<3;c++)r[c]=al[c]*(p[17+c]*up+p[20+c]*(1.f-up)*.85f)*ao;float NV=ax*vx+ay*vy+az*vz;NV=CL01(NV);float rim=1.f-NV;rim=rim*rim*rim;float a15=.85f*ao+.15f;
        for(int l=0;l<nD;l++){const float*D=DL+6*l;float d=ax*D[0]+ay*D[1]+az*D[2],w=(d+.20f)/1.20f;w=CL01(w);w=w*sqrtf(sqrtf(w));float tr=MAXF(-d,0.f)*.34f,rr=.9f*rim*CL01(d+.45f),r2=.9f*rim*rim*CL01(d)*.16f;static const float TT[3]={1.f,.74f,.62f};for(int c=0;c<3;c++){float E=D[3+c];r[c]+=al[c]*E*w*a15;if(cloth)r[c]+=al[c]*TT[c]*E*tr+E*al[c]*rr;r[c]+=E*r2;}}
        for(int l=0;l<4;l++){const float*D=PL+6*l;if(D[3]<=0)continue;float ex=D[0]-wx,ey=D[1]-wy,ez=D[2]-wz,d2=ex*ex+ey*ey+ez*ez,iv=1.f/sqrtf(d2+1e-6f);float d=(ax*ex+ay*ey+az*ez)*iv,w=(d+.16f)/1.16f;w=CL01(w);w=w*sqrtf(sqrtf(w));float q=1.f/(d2+.09f),tr=MAXF(-d,0.f)*.42f,rr=rim*CL01(d+.4f);static const float TT[3]={1.f,.70f,.56f};for(int c=0;c<3;c++){float E=D[3+c]*q;r[c]+=al[c]*E*w*(.8f*ao+.2f);if(cloth)r[c]+=al[c]*TT[c]*E*tr+E*al[c]*rr;}}
        float mx=MAXF(r[0],MAXF(r[1],r[2])),kn=1.f/(1.f+1.1f*mx);o[0]=r[0]*kn;o[1]=r[1]*kn;o[2]=r[2]*kn;}}
    if(mxx<0||mnx>SW||mxy<0||mny>SH)continue;
    BX0=MINF(BX0,MAXF((int)mnx-1,0));BY0=MINF(BY0,MAXF((int)mny-1,0));BX1=MAXF(BX1,MINF((int)mxx+2,SW));BY1=MAXF(BY1,MINF((int)mxy+2,SH));
    for(int t=0;t<M->nt;t++){int i0=M->idx[3*t],i1=M->idx[3*t+1],i2=M->idx[3*t+2];if(sz[i0]<.2f||sz[i1]<.2f||sz[i2]<.2f)continue;float x0=sx[i0],y0=sy[i0],x1=sx[i1],y1=sy[i1],x2=sx[i2],y2=sy[i2],ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(ar)<1e-6f)continue;
      int xa=MAXF((int)ceilf(MINF(x0,MINF(x1,x2))-.5f),0),xb=MINF((int)floorf(MAXF(x0,MAXF(x1,x2))-.5f),SW-1),ya=MAXF((int)ceilf(MINF(y0,MINF(y1,y2))-.5f),0),yb=MINF((int)floorf(MAXF(y0,MAXF(y1,y2))-.5f),SH-1);if(xa>xb||ya>yb)continue;
      // screen y points down, so a front face (counter-clockwise in the world) has negative area here
      const float*cs=(ar>0&&M->mat[i0]==0)?br:fr;float ia=1.f/ar;int cl=M->mat[i0]==0,kn=M->mat[i0]==3;
      for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){float fx=x+.5f,fy=y+.5f;float w0=((x1-fx)*(y2-fy)-(x2-fx)*(y1-fy))*ia,w1=((x2-fx)*(y0-fy)-(x0-fx)*(y2-fy))*ia,w2=1.f-w0-w1;if(w0<0||w1<0||w2<0)continue;float z=w0*sz[i0]+w1*sz[i1]+w2*sz[i2];size_t j=(size_t)y*SW+x;if(z>=ZB[j])continue;float zs=zo[(size_t)(y>>1)*OW+(x>>1)];if(zs<z-.14f-.012f*z)continue;ZB[j]=z;float k=1.f;if(cl){float ox=w0*ob[3*i0]+w1*ob[3*i1]+w2*ob[3*i2],oy=w0*ob[3*i0+1]+w1*ob[3*i1+1]+w2*ob[3*i2+1],oz=w0*ob[3*i0+2]+w1*ob[3*i1+2]+w2*ob[3*i2+2];k=.80f+.20f*(vn(ox*90.f+oy*40.f,oz*90.f)+vn(oy*140.f,oz*140.f));}
        else if(kn){float ox=w0*ob[3*i0]+w1*ob[3*i1]+w2*ob[3*i2],oy=w0*ob[3*i0+1]+w1*ob[3*i1+1]+w2*ob[3*i2+1],oz=w0*ob[3*i0+2]+w1*ob[3*i1+2]+w2*ob[3*i2+2];float a=sinf(ox*150.f+oy*60.f),b=sinf(oz*150.f),q=oz>1.02f&&oz<1.10f?1.f:oz>.55f&&oz<.62f?1.f:0.f;k=.86f+.12f*a*b+.08f*vn(ox*60.f,oz*60.f);if(q>0)k*=1.f+.55f*(sinf(ox*70.f+sinf(oz*160.f)*1.2f)>0.f);}
        for(int c=0;c<3;c++)AC[3*j+c]=(w0*cs[3*i0+c]+w1*cs[3*i1+c]+w2*cs[3*i2+c])*k;}}}
  if(BX1>BX0){BX0&=~1;BY0&=~1;for(int y=BY0/2;y<(BY1+1)/2&&y<OH;y++)for(int x=BX0/2;x<(BX1+1)/2&&x<OW;x++){float r=0,g=0,bb=0,zm=0;int n=0;for(int j=0;j<2;j++)for(int i=0;i<2;i++){size_t q=(size_t)(2*y+j)*SW+2*x+i;if(ZB[q]<1e8f){r+=AC[3*q];g+=AC[3*q+1];bb+=AC[3*q+2];zm+=ZB[q];n++;ZB[q]=1e9f;}}if(n){float a=n*.25f;float*o=out+4*((size_t)y*OW+x);o[0]=o[0]*(1-a)+r*.25f;o[1]=o[1]*(1-a)+g*.25f;o[2]=o[2]*(1-a)+bb*.25f;o[3]=o[3]+(1-o[3])*a;if(n>=2)zo[(size_t)y*OW+x]=zm/n;}}}
  free(b);}
// ── light sprites, flames and smoke
static int proj(const Scene*s,const float*v,int OW,int OH,float x,float y,float z,float*u){float dx=x-s->cam[0],dy=y-s->cam[1],dz=z-s->cam[2];const float*R=s->R;float cx=R[0]*dx+R[1]*dy+R[2]*dz,cy=R[3]*dx+R[4]*dy+R[5]*dz,cz=-(R[6]*dx+R[7]*dy+R[8]*dz);if(cz<.15f)return 0;float px=cx/(cz*s->tw)-v[4]/s->tw*(1.f/cz-v[6]),py=cy/(cz*s->th)-v[5]/s->th*(1.f/cz-v[6]);u[0]=((px-v[0])/v[2]*.5f+.5f)*OW;u[1]=(.5f-(py-v[1])/v[3]*.5f)*OH;u[2]=cz;u[3]=OH/(2.f*cz*s->th*v[3]);return 1;}
void project(const Scene*s,const float*v,int OW,int OH,int n,const float*P,float*u){for(int i=0;i<n;i++)if(!proj(s,v,OW,OH,P[3*i],P[3*i+1],P[3*i+2],u+4*i))u[4*i+2]=-1;}
void sprites(const Scene*s,const float*v,int OW,int OH,float t,int n,const float*S,float*out,const float*zo,float soft){
  for(int k=0;k<n;k++){const float*q=S+12*k;float u[4];if(!proj(s,v,OW,OH,q[0],q[1],q[2],u))continue;float ry=q[3]*u[3],rx=ry*q[9];if(ry<.3f)ry=.3f;if(rx<.3f)rx=.3f;float R=q[10]!=0?hypotf(rx,ry):MAXF(rx,ry);float ex=q[10]!=0?R:rx,ey=q[10]!=0?R:ry;int xa=MAXF((int)(u[0]-ex-1),0),xb=MINF((int)(u[0]+ex+2),OW),ya=MAXF((int)(u[1]-ey-1),0),yb=MINF((int)(u[1]+ey+2),OH);float c=cosf(q[10]),sn=sinf(q[10]);int kd=(int)(q[8]+.5f);
    for(int y=ya;y<yb;y++)for(int x=xa;x<xb;x++){float a=x+.5f-u[0],b=-(y+.5f-u[1]);float X=(a*c+b*sn)/rx,Y=(-a*sn+b*c)/ry;if(fabsf(X)>1||fabsf(Y)>1)continue;size_t j=(size_t)y*OW+x;float zf=sst(-soft,.02f,zo[j]-u[2]);if(zf<=0)continue;float*o=out+4*j;float r=sqrtf(X*X+Y*Y);
      if(kd==0){float g=expf(-r*r*5.f)-.0067f;if(g<=0)continue;g*=zf;o[0]+=q[4]*g;o[1]+=q[5]*g;o[2]+=q[6]*g;}
      else if(kd==1){float yy=Y*.5f+.5f,T=t*1.5f+q[11]*9.f,n1=fbm(X*1.7f+q[11]*5.f,yy*1.9f-T*1.35f),n2=fbm(X*3.7f-q[11]*3.f,yy*3.6f-T*2.3f);float xx=X+(n1-.47f)*1.9f*yy+(n2-.47f)*.95f*yy,w=(.66f-.65f*powf(yy,.70f))*(.55f+.95f*n2);float bb=(1.f-sst(w*.12f,w,fabsf(xx)))*sst(0.f,.10f,yy)*(1.f-sst(.42f,1.f,yy+(n2-.45f)*.75f));float core=(1.f-sst(0.f,w*.75f,fabsf(xx)))*(1.f-sst(.08f,.72f,yy));float m=sst(0.f,.7f,bb);float R1=.75f+.75f*m,G1=.055f+.245f*m,B1=.003f+.015f*m,cc=core*bb*bb;R1+=(3.6f-R1)*cc;G1+=(1.55f-G1)*cc;B1+=(.30f-B1)*cc;float al=bb*zf*.86f;for(int h=0;h<3;h++)o[h]*=1.f-al;o[0]+=R1*bb*q[4]*zf;o[1]+=G1*bb*q[5]*zf;o[2]+=B1*bb*q[6]*zf;}
      else if(kd==2){float g=(expf(-r*r*18.f)+.5f*expf(-fabsf(X)*26.f)*expf(-fabsf(Y)*4.5f)+.5f*expf(-fabsf(Y)*26.f)*expf(-fabsf(X)*4.5f))*(1.f-sst(.7f,1.f,r))*zf;o[0]+=q[4]*g;o[1]+=q[5]*g;o[2]+=q[6]*g;}
      else if(kd==3){float n1=fbm(X*1.6f+q[11]*7.f,Y*1.6f-t*.12f+q[11]*3.f);float d=(1.f-sst(.15f,1.f,r+(n1-.5f)*.9f))*zf*q[7];if(d<=0)continue;for(int h=0;h<3;h++)o[h]=o[h]*(1.f-d)+q[4+h]*d;}
      else{ // candle flame
        float yy=Y*.5f+.5f,w=.62f*powf(MAXF(yy,0.f),.45f)*powf(MAXF(1.f-yy,0.f),.75f)*1.9f;float bb=1.f-sst(w*.25f,w,fabsf(X));bb*=sst(0.f,.08f,yy);float m=sst(.0f,.55f,yy);o[0]+=q[4]*bb*(.35f+.9f*m)*zf;o[1]+=q[5]*bb*(.25f+.8f*m)*zf;o[2]+=q[6]*bb*(1.4f-1.1f*m)*zf;}
    }}}
static inline uint32_t uh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline float rh(int i,int k){return (uh((uint32_t)(i*7+k)*2654435769U)>>8)/16777216.f;}
static void disc(float*out,const float*zo,int OW,int OH,float cx,float cy,float z,float r,const float*c,float zb){int xa=MAXF((int)(cx-r-1),0),xb=MINF((int)(cx+r+2),OW),ya=MAXF((int)(cy-r-1),0),yb=MINF((int)(cy+r+2),OH);for(int y=ya;y<yb;y++)for(int x=xa;x<xb;x++){float a=x+.5f-cx,b=y+.5f-cy,d=(a*a+b*b)/(r*r);if(d>=1)continue;size_t j=(size_t)y*OW+x;if(zo[j]<z-zb)continue;float g=(1-d)*(1-d);float*o=out+4*j;o[0]+=c[0]*g;o[1]+=c[1]*g;o[2]+=c[2]*g;}}
void snow(const Scene*s,const float*v,int OW,int OH,float t,int n,const float*amb,const float*wind,int nl,const float*L /*xyzrgb*/,float focus,float scale,float*out,const float*zo){
  // flakes live in a wedge ahead of the lens and wrap round as they fall
  float fx=-s->R[6],fy=-s->R[7],fl=hypotf(fx,fy);fx/=fl;fy/=fl;float rx=fy,ry=-fx;float slope=-s->R[8]/fl;
  for(int i=0;i<n;i++){float r0=rh(i,1),r1=rh(i,2),r2=rh(i,3),r3=rh(i,4);float y=(1.1f+27.f*r1*r1)*scale,W=y*1.02f+2.f*scale,Hh=y*1.5f+scale,sp=(.55f+.5f*r3)*scale;float a=r0+wind[0]*t/(2*W)*sp;a-=floorf(a);float X=(a-.5f)*2*W,q=r2-t*sp*.62f/Hh;q-=floorf(q);float z=s->cam[2]+y*slope-y*.62f+q*Hh;X+=scale*(.22f*sinf(t*(.7f+r0)+i)+wind[1]*sinf(t*.31f+z));float yy=y+scale*.2f*cosf(t*(.6f+r2)+i*1.3f);
    float x=s->cam[0]+rx*X+fx*yy,w=s->cam[1]+ry*X+fy*yy,u[4];if(!proj(s,v,OW,OH,x,w,z,u))continue;if(u[0]<-60||u[0]>OW+60||u[1]<-60||u[1]>OH+60)continue;
    float px=(.013f+.012f*r0)*scale*u[3],blur=.0030f*scale*fabsf(1.f/u[2]-1.f/focus)*OH/v[3]*.8f*2.f;float rad=px+blur;float al=px*px*1.6f/(rad*rad);al=MINF(al,1.f);if(rad<.9f){al*=rad*rad/.81f;rad=.9f;}rad=MINF(rad,46.f);float c[3]={amb[0],amb[1],amb[2]};for(int k=0;k<nl;k++){const float*l=L+6*k;float dx=l[0]-x,dy=l[1]-w,dz=l[2]-z,e=1.15f/(dx*dx+dy*dy+dz*dz+.35f);c[0]+=l[3]*e;c[1]+=l[4]*e;c[2]+=l[5]*e;}float f=al*sst(1.f*scale,1.7f*scale,u[2]);for(int h=0;h<3;h++)c[h]=MINF(c[h],3.f)*f;disc(out,zo,OW,OH,u[0],u[1],u[2],rad,c,.05f*scale);}}
void stars(const float*v,int OW,int OH,int n,const float*S /*px py b r g bl phase*/,float t,float k,float*out){for(int i=0;i<n;i++){const float*q=S+7*i;float x=((q[0]-v[0])/v[2]*.5f+.5f)*OW,y=(.5f-(q[1]-v[1])/v[3]*.5f)*OH;if(x<2||y<2||x>OW-3||y>OH-3)continue;float tw=.74f+.26f*sinf(t*(1.5f+3.f*q[6])+q[6]*40.f),b=q[2]*tw*k,r=1.35f+MINF(q[2]*1.4f,1.5f);int xa=(int)(x-r-1),xb=(int)(x+r+2),ya=(int)(y-r-1),yb=(int)(y+r+2);for(int yy=ya;yy<yb;yy++)for(int xx=xa;xx<xb;xx++){if(xx<0||yy<0||xx>=OW||yy>=OH)continue;float a=xx+.5f-x,c=yy+.5f-y,d=(a*a+c*c)/(r*r)*2.6f;float g=expf(-d)*b;float*o=out+4*((size_t)yy*OW+xx);g*=MAXF(1.f-o[3],0.f);o[0]+=q[3]*g;o[1]+=q[4]*g;o[2]+=q[5]*g;}}}
// fireworks: glowing threads
void streaks(const Scene*s,const float*v,int OW,int OH,int n,const float*S /*x0y0z0 x1y1z1 r g b w*/,float*out,const float*zo){for(int i=0;i<n;i++){const float*q=S+10*i;float a[4],b[4];if(!proj(s,v,OW,OH,q[0],q[1],q[2],a)||!proj(s,v,OW,OH,q[3],q[4],q[5],b))continue;float w=q[9],R=w*2.2f+1;float x0=a[0],y0=a[1],dx=b[0]-x0,dy=b[1]-y0,l2=dx*dx+dy*dy+1e-4f;int xa=MAXF((int)(MINF(x0,b[0])-R),0),xb=MINF((int)(MAXF(x0,b[0])+R+1),OW),ya=MAXF((int)(MINF(y0,b[1])-R),0),yb=MINF((int)(MAXF(y0,b[1])+R+1),OH);if((xb-xa)>900||(yb-ya)>900)continue;
    for(int y=ya;y<yb;y++)for(int x=xa;x<xb;x++){size_t j=(size_t)y*OW+x;if(zo[j]<a[2])continue;float ex=x+.5f-x0,ey=y+.5f-y0,t=(ex*dx+ey*dy)/l2;t=CL01(t);float gx=ex-dx*t,gy=ey-dy*t,d=(gx*gx+gy*gy)/(w*w);if(d>5)continue;float g=expf(-d*1.4f)*(.35f+.65f*t);float*o=out+4*j;o[0]+=q[6]*g;o[1]+=q[7]*g;o[2]+=q[8]*g;}}}
void glints(const Scene*s,const float*v,int OW,int OH,int n,const float*G /*px py z phase size*/,float t,float k,float*out,const float*zo){for(int i=0;i<n;i++){const float*q=G+5*i;float px=q[0]-v[4]/s->tw*(1.f/q[2]-v[6]),py=q[1]-v[5]/s->th*(1.f/q[2]-v[6]);float x=((px-v[0])/v[2]*.5f+.5f)*OW,y=(.5f-(py-v[1])/v[3]*.5f)*OH;if(x<2||y<2||x>OW-3||y>OH-3)continue;float ph=q[3]*7.f+v[0]*3.1f+v[4]*60.f+t*.05f*(.5f+q[4]);ph-=floorf(ph);float a=MAXF(0.f,1.f-fabsf(ph-.5f)*2.f);a=a*a*a;a*=a;if(a<.02f)continue;int X=(int)x,Y=(int)y;size_t j=(size_t)Y*OW+X;if(fabsf(zo[j]-q[2])>.12f*q[2])continue;float*o=out+4*j;float r=(o[0]*22+.003f)*a*k,g=(o[1]*22+.003f)*a*k,b=(o[2]*22+.003f)*a*k;for(int m=0;m<5;m++){int xx=X+(m==1)-(m==2),yy=Y+(m==3)-(m==4);float w=m?.28f:1.f;float*c=out+4*((size_t)yy*OW+xx);c[0]+=r*w;c[1]+=g*w;c[2]+=b*w;}}}
// ── finishing
void finish(const float*in,const float*bl,int OW,int OH,float ex,float bk,const float*fade,uint32_t seed,float grain,float sat,uint8_t*o){
  float*b=aligned_alloc(64,4*(size_t)((OW+15)/16*16)*4);int st=(OW+15)/16*16;float*r=b,*g=b+st,*l=b+2*st,*gr=b+3*st;
  for(int y=0;y<OH;y++){const float*I=in+(size_t)y*OW*4,*B=bl+(size_t)y*OW*3;float qy=((y+.5f)/OH*2-1)*.62f;uint32_t rs=uh(seed*7919u+y);for(int x=0;x<OW;x++){rs=rs*1664525u+1013904223u;uint32_t a=rs>>16;rs=rs*1664525u+1013904223u;gr[x]=((float)a+(float)(rs>>16))/65536.f-1.f;}
    SIMD for(int x=0;x<OW;x++){float qx=((x+.5f)/OW*2-1)*.62f*1.4f,v=qx*qx+qy*qy;float k=(1.f-.55f+.55f/(1.f+v*.9f))*ex;float R=(I[4*x]+B[3*x]*bk)*k,G=(I[4*x+1]+B[3*x+1]*bk)*k,L=(I[4*x+2]+B[3*x+2]*bk)*k;R*=fade[0];G*=fade[1];L*=fade[2];
      float a=.59719f*R+.35458f*G+.04823f*L,c=.076f*R+.90834f*G+.01566f*L,d=.0284f*R+.13383f*G+.83777f*L;a=(a*(a+.0245786f)-.000090537f)/(a*(.983729f*a+.4329510f)+.238081f);c=(c*(c+.0245786f)-.000090537f)/(c*(.983729f*c+.4329510f)+.238081f);d=(d*(d+.0245786f)-.000090537f)/(d*(.983729f*d+.4329510f)+.238081f);
      R=1.60475f*a-.53108f*c-.07367f*d;G=-.10208f*a+1.10813f*c-.00605f*d;L=-.00327f*a-.07276f*c+1.07602f*d;R=CL01(R);G=CL01(G);L=CL01(L);
      float R1=R*12.92f,G1=G*12.92f,L1=L*12.92f,R2=1.055f*powf(R+1e-7f,.4166667f)-.055f,G2=1.055f*powf(G+1e-7f,.4166667f)-.055f,L2=1.055f*powf(L+1e-7f,.4166667f)-.055f;R=R<.0031308f?R1:R2;G=G<.0031308f?G1:G2;L=L<.0031308f?L1:L2;
      float Y=.3f*R+.6f*G+.1f*L;R=Y+(R-Y)*sat;G=Y+(G-Y)*sat;L=Y+(L-Y)*sat;R=CL01(R);G=CL01(G);L=CL01(L);R+=(R*R*(3-2*R)-R)*.10f;G+=(G*G*(3-2*G)-G)*.10f;L+=(L*L*(3-2*L)-L)*.10f;float n=gr[x]*grain;
      r[x]=R+n;g[x]=G+n;l[x]=L+n;}
    uint8_t*O=o+(size_t)y*OW*3;SIMD for(int x=0;x<OW;x++){float R=r[x]*255.f+.5f,G=g[x]*255.f+.5f,L=l[x]*255.f+.5f;R=MINF(MAXF(R,0.f),255.f);G=MINF(MAXF(G,0.f),255.f);L=MINF(MAXF(L,0.f),255.f);O[3*x]=(uint8_t)R;O[3*x+1]=(uint8_t)G;O[3*x+2]=(uint8_t)L;}}
  free(b);}
