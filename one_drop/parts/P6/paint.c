/* round points for a moving camera. gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC paint.c -o libpaint.so -lm
   Q: x, y, softness, and how far the point moves while the shutter is open (dx, dy) ; c: light, 3 numbers. every point keeps its whole light */
#include <math.h>
#include <omp.h>
typedef long long L;
void dots(const float*Q,const float*c,L n,int W,int H,float*out){int T=omp_get_max_threads();
  #pragma omp parallel num_threads(T)
  {int t=omp_get_thread_num(),A=(L)H*t/T,Z=(L)H*(t+1)/T;
   for(L i=0;i<n;i++){float s=Q[5*i+2],dx=Q[5*i+3],dy=Q[5*i+4];int r=(int)(3.2f*s+1.5f);if(r<1)r=1;if(r>60)r=60;float len=sqrtf(dx*dx+dy*dy);int m=(int)(len/(1.1f*s))+1;if(m>40)m=40;float w0=1.f/m;
     float mx=fabsf(dx)*.5f+r+1,my=fabsf(dy)*.5f+r+2;if(!(Q[5*i]>-mx&&Q[5*i]<W+mx&&Q[5*i+1]>A-my&&Q[5*i+1]<Z+my))continue;
     for(int j=0;j<m;j++){float o=(j+.5f)/m-.5f,X=Q[5*i]+dx*o-.5f,Y=Q[5*i+1]+dy*o-.5f;if(Y<A-r-2||Y>Z+r+2||X<-r||X>W+r)continue;int a=(int)floorf(X),b=(int)floorf(Y);float k=1/(2*s*s),gx[128],gy[128],sx=0,sy=0;int g=2*r+2;for(int e=0;e<g;e++){float u=a-r+e-X,v=b-r+e-Y;gx[e]=expf(-u*u*k);sx+=gx[e];gy[e]=expf(-v*v*k);sy+=gy[e];}float q=w0/(sx*sy);
       for(int e=0;e<g;e++){int y=b-r+e;if(y<A||y>=Z)continue;float f=gy[e]*q;float*p=out+3*((L)y*W);for(int d=0;d<g;d++){int x=a-r+d;if(x<0||x>=W)continue;float w=f*gx[d];p[3*x]+=w*c[3*i];p[3*x+1]+=w*c[3*i+1];p[3*x+2]+=w*c[3*i+2];}}}}}}

/* the violet gas for a turned camera. X: x y z mass (Mpc, axes of still 11, home = 0), B: density bin*32. E: place of the camera, R: its axes (rows right, up, ahead) in the same frame. things nearer than n0..n1 fade out. out: H W nb */
#include <stdlib.h>
#include <string.h>
void gas(const float*X,const unsigned char*B,L n,const double*Ed,const double*Rd,double fd,int W,int H,float n0,float n1,float m0,float m1,int nb,float*out){
  int T=omp_get_max_threads();size_t S=(size_t)W*H*nb;float*A=calloc(S*(T-1)+1,4);memset(out,0,S*4);float E[3],R[9],f=fd;for(int i=0;i<3;i++)E[i]=Ed[i];for(int i=0;i<9;i++)R[i]=Rd[i];
  #pragma omp parallel num_threads(T)
  {int t=omp_get_thread_num();float*o=t?A+S*(t-1):out;
   #pragma omp for schedule(static)
   for(L i=0;i<n;i++){const float*p=X+4*i;float a0=p[0]-E[0],a1=p[1]-E[1],a2=p[2]-E[2],z=R[6]*a0+R[7]*a1+R[8]*a2;if(z<=n0)continue;float k=f/z,x=W*.5f+(R[0]*a0+R[1]*a1+R[2]*a2)*k-.5f,y=H*.5f-(R[3]*a0+R[4]*a1+R[5]*a2)*k-.5f;if(x<0||y<0||x>=W-1||y>=H-1)continue;float w=p[3]*k*k;if(z<n1){float s=(z-n0)/(n1-n0);w*=s*s*(3-2*s);}if(z>m0){if(z>=m1)continue;float s=(m1-z)/(m1-m0);w*=s*s*(3-2*s);}
     int a=(int)x,b=(int)y;x-=a;y-=b;float q=B[i]/32.f;int c=q;if(c>nb-2)c=nb-2;q-=c;if(q>1)q=1;float*u=o+((size_t)b*W+a)*nb+c;float e=w*(1-x)*(1-y),g=w*x*(1-y);u[0]+=e*(1-q);u[1]+=e*q;u[nb]+=g*(1-q);u[nb+1]+=g*q;u+=(size_t)W*nb;e=w*(1-x)*y;g=w*x*y;u[0]+=e*(1-q);u[1]+=e*q;u[nb]+=g*(1-q);u[nb+1]+=g*q;}
   #pragma omp for schedule(static)
   for(L i=0;i<(L)S;i++)for(int t=0;t<T-1;t++)out[i]+=A[S*t+i];}
  free(A);}
/* places in the picture: P (n,3) float, camera E,R,f → x y z */
void project(const float*P,L n,const double*E,const double*R,double f,double cx,double cy,float*o){
  #pragma omp parallel for schedule(static)
  for(L i=0;i<n;i++){double a=P[3*i]-E[0],b=P[3*i+1]-E[1],c=P[3*i+2]-E[2],z=R[6]*a+R[7]*b+R[8]*c,k=z>1e-9?f/z:NAN;o[3*i]=cx+(R[0]*a+R[1]*b+R[2]*c)*k;o[3*i+1]=cy-(R[3]*a+R[4]*b+R[5]*c)*k;o[3*i+2]=z;}}
