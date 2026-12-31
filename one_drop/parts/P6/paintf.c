/* as paint.c, but the shutter opens and closes softly: a streak swells and fades instead of ending bluntly. gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC paint.c -o libpaintf.so -lm
   Q: x, y, softness, and how far the point moves while the shutter is open (dx, dy) ; c: light, 3 numbers. every point keeps its whole light */
#include <math.h>
#include <omp.h>
typedef long long L;
void dots(const float*Q,const float*c,L n,int W,int H,float*out){int T=omp_get_max_threads();
  #pragma omp parallel num_threads(T)
  {int t=omp_get_thread_num(),A=(L)H*t/T,Z=(L)H*(t+1)/T;
   for(L i=0;i<n;i++){float s=Q[5*i+2],dx=Q[5*i+3],dy=Q[5*i+4];int r=(int)(3.2f*s+1.5f);if(r<1)r=1;if(r>60)r=60;float len=sqrtf(dx*dx+dy*dy);len*=1.36f;int m=(int)(len/(.9f*s))+1;if(m>64)m=64;float ws=0;for(int j=0;j<m;j++){float o=(j+.5f)/m-.5f;ws+=m>1?cosf(3.14159265f*o)*cosf(3.14159265f*o):1.f;}
     float mx=fabsf(dx)*.68f+r+1,my=fabsf(dy)*.68f+r+2;if(!(Q[5*i]>-mx&&Q[5*i]<W+mx&&Q[5*i+1]>A-my&&Q[5*i+1]<Z+my))continue;
     for(int j=0;j<m;j++){float o=(j+.5f)/m-.5f,w0=(m>1?cosf(3.14159265f*o)*cosf(3.14159265f*o):1.f)/ws;o*=1.36f;float X=Q[5*i]+dx*o-.5f,Y=Q[5*i+1]+dy*o-.5f;if(Y<A-r-2||Y>Z+r+2||X<-r||X>W+r)continue;int a=(int)floorf(X),b=(int)floorf(Y);float k=1/(2*s*s),gx[128],gy[128],sx=0,sy=0;int g=2*r+2;for(int e=0;e<g;e++){float u=a-r+e-X,v=b-r+e-Y;gx[e]=expf(-u*u*k);sx+=gx[e];gy[e]=expf(-v*v*k);sy+=gy[e];}float q=w0/(sx*sy);
       for(int e=0;e<g;e++){int y=b-r+e;if(y<A||y>=Z)continue;float f=gy[e]*q;float*p=out+3*((L)y*W);for(int d=0;d<g;d++){int x=a-r+d;if(x<0||x>=W)continue;float w=f*gx[d];p[3*x]+=w*c[3*i];p[3*x+1]+=w*c[3*i+1];p[3*x+2]+=w*c[3*i+2];}}}}}}

