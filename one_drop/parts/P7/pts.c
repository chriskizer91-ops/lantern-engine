/* points of light for a moving camera. everything is held in camera axes (right, up, ahead) around a middle; the camera stands D before it.
   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC pts.c -o libpts.so -lm */
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
typedef long long L;
static inline float un(float a,float h,float B){return a>h?a-B:a<-h?a+B:a;}
static inline unsigned rn(unsigned*s){unsigned x=*s;x^=x<<13;x^=x>>17;x^=x<<5;return*s=x;}
/* points from the folded sheet of matter (as scenes/web/web.c), kept inside a cone: |x|<ax*(z+D)+mx, |y|<ay*(z+D)+my, z0<z<z1. s0: points per edge of a cube where it is thin, s1 where dense; keep: share kept (weight made up) outside zi0..zi1.
   returns how many; call with X=0 to count. 4 floats each: x y z mass ; B: density bin*32 */
L sheetpts(const float*pos,const float*lr,int N,float Lb,const double*C,const double*R,double D,double ax,double ay,double mx,double my,double z0,double z1,double zi0,double zi1,float keep,float b0,float db,float bmin,int s0,float mpart,int img,float*X,unsigned char*B,L cap){
  L n=0;float h=Lb/2;
  #pragma omp parallel for schedule(dynamic,2) collapse(2)
  for(int i=0;i<N;i++)for(int jb=0;jb<N;jb+=16){unsigned sd=1234567u+i*7919u+jb*104729u;for(int k=0;k<8;k++)rn(&sd);enum{M=4096};float buf[M][4];unsigned char bb[M];int m=0;
   for(int j=jb;j<jb+16&&j<N;j++)for(int l=0;l<N;l++){int i1=(i+1)%N,j1=(j+1)%N,l1=(l+1)%N;L id[8]={((L)i*N+j)*N+l,((L)i*N+j)*N+l1,((L)i*N+j1)*N+l,((L)i*N+j1)*N+l1,((L)i1*N+j)*N+l,((L)i1*N+j)*N+l1,((L)i1*N+j1)*N+l,((L)i1*N+j1)*N+l1};
     float V[8][3],m0[3]={0,0,0};const float*c=pos+3*id[0];for(int e=0;e<8;e++)for(int d=0;d<3;d++){V[e][d]=c[d]+un(pos[3*id[e]+d]-c[d],h,Lb);m0[d]+=V[e][d]/8;}
     float bm=0;for(int e=0;e<8;e++)if(lr[id[e]]>bm||!e)bm=lr[id[e]];if((bm-b0)/db<bmin)continue;
     for(int ia=-img;ia<=img;ia++)for(int ib=-img;ib<=img;ib++)for(int ic=-img;ic<=img;ic++){double q[3],O[3]={m0[0]+ia*(double)Lb-C[0],m0[1]+ib*(double)Lb-C[1],m0[2]+ic*(double)Lb-C[2]};for(int e=0;e<3;e++)q[e]=R[3*e]*O[0]+R[3*e+1]*O[1]+R[3*e+2]*O[2];
       if(q[2]<z0-3||q[2]>z1+3||fabs(q[0])>ax*(q[2]+D)+mx+3||fabs(q[1])>ay*(q[2]+D)+my+3)continue;int in=q[2]>zi0&&q[2]<zi1;float U[8][3];for(int e=0;e<8;e++)for(int d=0;d<3;d++){double o=0;U[e][d]=q[d]+R[3*d]*(V[e][0]-m0[0])+R[3*d+1]*(V[e][1]-m0[1])+R[3*d+2]*(V[e][2]-m0[2]);}
       int s=in&&(bm-b0)/db>2.6f?s0:1;float kp=in?1:keep,ms=mpart/(s*s*s)/kp;
       for(int e=0;e<s*s*s;e++){if(kp<1&&(rn(&sd)&65535)/65536.f>kp)continue;float u=(e/(s*s)+(rn(&sd)&65535)/65536.f)/s,v=(e/s%s+(rn(&sd)&65535)/65536.f)/s,g=(e%s+(rn(&sd)&65535)/65536.f)/s;float W[8]={(1-u)*(1-v)*(1-g),(1-u)*(1-v)*g,(1-u)*v*(1-g),(1-u)*v*g,u*(1-v)*(1-g),u*(1-v)*g,u*v*(1-g),u*v*g};
         float x=0,y=0,z=0,b=0;for(int k=0;k<8;k++){x+=W[k]*U[k][0];y+=W[k]*U[k][1];z+=W[k]*U[k][2];b+=W[k]*lr[id[k]];}
         b=(b-b0)/db;if(b<bmin||z<z0||z>z1||fabs(x)>ax*(z+D)+mx||fabs(y)>ay*(z+D)+my)continue;if(b>6.99f)b=6.99f;buf[m][0]=x;buf[m][1]=y;buf[m][2]=z;buf[m][3]=ms;bb[m]=(unsigned char)(b*32);m++;
         if(m==M){L a;
           #pragma omp atomic capture
           {a=n;n+=m;}
           if(X&&a+m<=cap){memcpy(X+4*a,buf,sizeof buf);memcpy(B+a,bb,m);}m=0;}}}}
   if(m){L a;
     #pragma omp atomic capture
     {a=n;n+=m;}
     if(X&&a+m<=cap){memcpy(X+4*a,buf,sizeof(float)*4*m);memcpy(B+a,bb,m);}}}
  return n;}
/* displacement of the picture: G = gw x gh x 2 numbers (pixels), cells of gs pixels, first at 0,0 */
static inline void shift(const float*G,int gw,int gh,float gs,float*x,float*y){if(!G)return;float u=*x/gs,v=*y/gs;u=fminf(fmaxf(u,0),gw-1.001f);v=fminf(fmaxf(v,0),gh-1.001f);int i=u,j=v;u-=i;v-=j;const float*a=G+2*((L)j*gw+i),*b=a+2*gw;*x+=(1-v)*((1-u)*a[0]+u*a[2])+v*((1-u)*b[0]+u*b[2]);*y+=(1-v)*((1-u)*a[1]+u*a[3])+v*((1-u)*b[1]+u*b[3]);}
static inline float fog(float z,float far,float near,float fl,float sc){float f;if(z>=1){float t=(z-1)/far;f=t>6?0:expf(-t*sqrtf(t));f=f+(1-f)*fl*expf(-(z-1)/sc);}else{float t=(1-z)/near;f=t>6?0:expf(-powf(t,1.6f));}return f;}
float CX=0,CY=0; /* where the middle stands, pixels from the middle of the picture (for the slow turn towards the knot, melt.py) */
/* the gas: mass per piece of sky, split into nb density bins. far<0: no fog (the mass already carries its light) */
void gas(const float*X,const unsigned char*B,L n,double D,double f,int W,int H,float far,float near,float fl,int nb,const float*G,int gw,int gh,float gs,float*out){
  int T=omp_get_max_threads();size_t S=(size_t)W*H*nb;float*A=calloc(S*(T-1)+1,4);memset(out,0,S*4);
  #pragma omp parallel
  {int t=omp_get_thread_num();float*o=t?A+S*(t-1):out;
   #pragma omp for schedule(static)
   for(L i=0;i<n;i++){const float*p=X+4*i;float z=p[2]+D;if(z<=1)continue;float k=f/z,x=W*.5f+CX+p[0]*k,y=H*.5f+CY-p[1]*k;if(x<-60||y<-60||x>W+60||y>H+60)continue;float w=p[3]*k*k;if(far>0){float g=fog(z/D,far,near,fl,.35f);if(g<.002f)continue;w*=g;}shift(G,gw,gh,gs,&x,&y);x-=.5f;y-=.5f;int a=(int)floorf(x),b=(int)floorf(y);if(a<0||b<0||a>=W-1||b>=H-1)continue;x-=a;y-=b;float q=B[i]/32.f;if(q>nb-1.001f)q=nb-1.001f;int c=q;if(c>nb-2)c=nb-2;q-=c;float*u=o+((size_t)b*W+a)*nb+c;float e=w*(1-x)*(1-y),g=w*x*(1-y);u[0]+=e*(1-q);u[1]+=e*q;u[nb]+=g*(1-q);u[nb+1]+=g*q;u+=(size_t)W*nb;e=w*(1-x)*y;g=w*x*y;u[0]+=e*(1-q);u[1]+=e*q;u[nb]+=g*(1-q);u[nb+1]+=g*q;}
   #pragma omp for schedule(static)
   for(L i=0;i<(L)S;i++)for(int t=0;t<T-1;t++)out[i]+=A[S*t+i];}
  free(A);}
/* round points: x,y,sigma ; light 3. each keeps its whole light */
void dots(const float*Q,const float*c,L n,int W,int H,float*out){int T=omp_get_max_threads();
  #pragma omp parallel
  {int t=omp_get_thread_num(),A=(L)H*t/T,Z=(L)H*(t+1)/T;
   for(L i=0;i<n;i++){float s=Q[3*i+2],X=Q[3*i]-.5f,Y=Q[3*i+1]-.5f;int r=(int)(3.2f*s+1.5f);if(r<1)r=1;if(!(X>-r&&X<W+r&&Y>A-r-2&&Y<Z+r+2&&Y>-r&&Y<H+r))continue;if(r>60)r=60;int a=(int)floorf(X),b=(int)floorf(Y);float k=1/(2*s*s),gx[128],gy[128],sx=0,sy=0;int m=2*r+2;for(int e=0;e<m;e++){float u=a-r+e-X,v=b-r+e-Y;gx[e]=expf(-u*u*k);sx+=gx[e];gy[e]=expf(-v*v*k);sy+=gy[e];}float q=1/(sx*sy);
     for(int e=0;e<m;e++){int y=b-r+e;if(y<A||y>=Z)continue;float g=gy[e]*q;float*o=out+3*((L)y*W);for(int d=0;d<m;d++){int x=a-r+d;if(x<0||x>=W)continue;float w=g*gx[d];o[3*x]+=w*c[3*i];o[3*x+1]+=w*c[3*i+1];o[3*x+2]+=w*c[3*i+2];}}}}}
/* stretched soft spots: x,y,a,b,angle ; light 3 */
void ovals(const float*Q,const float*c,L n,int W,int H,float*out){int T=omp_get_max_threads();
  #pragma omp parallel
  {int t=omp_get_thread_num(),A=(L)H*t/T,Z=(L)H*(t+1)/T;
   for(L i=0;i<n;i++){float a=Q[5*i+2],b=Q[5*i+3],X=Q[5*i]-.5f,Y=Q[5*i+1]-.5f,m=a>b?a:b;int r=(int)(3.3f*m+2);if(!(X>-r&&X<W+r&&Y>A-r-1&&Y<Z+r+1))continue;float ca=cosf(Q[5*i+4]),sa=sinf(Q[5*i+4]);int x0=(int)floorf(X)-r,y0=(int)floorf(Y)-r;float nr;
     if((a<b?a:b)>.9f)nr=1/(2*(float)M_PI*a*b);else{float s=0;for(int y=y0;y<=y0+2*r+1;y++)for(int x=x0;x<=x0+2*r+1;x++){float u=x-X,v=y-Y,p=(u*ca+v*sa)/a,q=(-u*sa+v*ca)/b;s+=expf(-.5f*(p*p+q*q));}nr=1/(s+1e-9f);}
     for(int y=y0<A?A:y0;y<=y0+2*r+1&&y<Z;y++){float*o=out+3*((L)y*W);for(int x=x0<0?0:x0;x<=x0+2*r+1&&x<W;x++){float u=x-X,v=y-Y,p=(u*ca+v*sa)/a,q=(-u*sa+v*ca)/b,e=.5f*(p*p+q*q);if(e>9)continue;e=nr*expf(-e);o[3*x]+=e*c[3*i];o[3*x+1]+=e*c[3*i+1];o[3*x+2]+=e*c[3*i+2];}}}}}
