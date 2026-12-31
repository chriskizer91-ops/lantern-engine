// gravity on a mesh. grid is a padded float cube [ng][ng][ng+2] (in-place real FFT). positions in mesh cells, 0..ng
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
typedef long long L;
static inline int wrapi(int a,int n){return a<0?a+n:a>=n?a-n:a;}
// cloud-in-cell. every thread owns a slab of planes and scans all the particles
void deposit(const float*x,L n,float*g,int ng){
  L np=ng+2;
  #pragma omp parallel
  {int t=omp_get_thread_num(),T=omp_get_num_threads();int a=(L)ng*t/T,b=(L)ng*(t+1)/T;
   memset(g+(L)a*ng*np,0,sizeof(float)*(size_t)(b-a)*ng*np);
   for(L i=0;i<n;i++){float X=x[3*i];int ix=(int)X;if(ix>=ng)ix=0,X-=ng;int i1=ix+1==ng?0:ix+1;int o0=ix>=a&&ix<b,o1=i1>=a&&i1<b;if(!o0&&!o1)continue;
     float fx=X-ix,Y=x[3*i+1],Z=x[3*i+2];int iy=(int)Y,iz=(int)Z;if(iy>=ng)iy=0,Y-=ng;if(iz>=ng)iz=0,Z-=ng;float fy=Y-iy,fz=Z-iz;int j1=iy+1==ng?0:iy+1,k1=iz+1==ng?0:iz+1;
     float a0=(1-fy)*(1-fz),a1=(1-fy)*fz,a2=fy*(1-fz),a3=fy*fz;
     if(o0){float*p=g+(L)ix*ng*np;float w=1-fx;p[iy*np+iz]+=w*a0;p[iy*np+k1]+=w*a1;p[j1*np+iz]+=w*a2;p[j1*np+k1]+=w*a3;}
     if(o1){float*p=g+(L)i1*ng*np;float w=fx;p[iy*np+iz]+=w*a0;p[iy*np+k1]+=w*a1;p[j1*np+iz]+=w*a2;p[j1*np+k1]+=w*a3;}}}
}
// grid holds the FFT of the density: times -1/k^2 (cells) and a constant. soft = gaussian smoothing in cells
void green(float*g,int ng,float c,float soft){
  L np=ng+2;float kf=2*M_PI/ng;
  #pragma omp parallel for schedule(static)
  for(int i=0;i<ng;i++){float kx=kf*(i<=ng/2?i:i-ng);for(int j=0;j<ng;j++){float ky=kf*(j<=ng/2?j:j-ng);float*r=g+((L)i*ng+j)*np;for(int k=0;k<=ng/2;k++){float kz=kf*k,k2=kx*kx+ky*ky+kz*kz;float m=k2>0?-c/k2*expf(-.5f*k2*soft*soft):0;r[2*k]*=m;r[2*k+1]*=m;}}}
}
// momentum += fac * grad(phi), 4-point differences, cloud-in-cell back to the particles
void kick(const float*x,float*p,L n,const float*g,int ng,float fac){
  L np=ng+2;
  #pragma omp parallel for schedule(static,1<<16)
  for(L i=0;i<n;i++){int c[3];float f[3];for(int d=0;d<3;d++){float X=x[3*i+d];int a=(int)X;if(a>=ng)a=0,X-=ng;c[d]=a;f[d]=X-a;}
    int I[3][6];for(int d=0;d<3;d++)for(int q=0;q<6;q++)I[d][q]=wrapi(c[d]+q-2,ng);
    float gx=0,gy=0,gz=0;
    #define G(a,b,e) g[((L)I[0][a]*ng+I[1][b])*np+I[2][e]]
    for(int a=2;a<4;a++)for(int b=2;b<4;b++)for(int e=2;e<4;e++){float w=(a==2?1-f[0]:f[0])*(b==2?1-f[1]:f[1])*(e==2?1-f[2]:f[2]);
      gx+=w*((G(a+1,b,e)-G(a-1,b,e))*(2.f/3)-(G(a+2,b,e)-G(a-2,b,e))*(1.f/12));gy+=w*((G(a,b+1,e)-G(a,b-1,e))*(2.f/3)-(G(a,b+2,e)-G(a,b-2,e))*(1.f/12));gz+=w*((G(a,b,e+1)-G(a,b,e-1))*(2.f/3)-(G(a,b,e+2)-G(a,b,e-2))*(1.f/12));}
    p[3*i]+=fac*gx;p[3*i+1]+=fac*gy;p[3*i+2]+=fac*gz;}
}
void drift(float*x,const float*p,L n,float fac,float ng){
  #pragma omp parallel for schedule(static)
  for(L i=0;i<3*n;i++){float a=x[i]+fac*p[i];if(a<0)a+=ng;if(a>=ng)a-=ng;x[i]=a;}
}
// value of the grid at the particles
void sample(const float*x,L n,const float*g,int ng,float*o){
  L np=ng+2;
  #pragma omp parallel for schedule(static)
  for(L i=0;i<n;i++){float X=x[3*i],Y=x[3*i+1],Z=x[3*i+2];int a=(int)X,b=(int)Y,c=(int)Z;if(a>=ng)a=0,X-=ng;if(b>=ng)b=0,Y-=ng;if(c>=ng)c=0,Z-=ng;float f=X-a,h=Y-b,k=Z-c;int a1=wrapi(a+1,ng),b1=wrapi(b+1,ng),c1=wrapi(c+1,ng);
    #define Q(a,b,e) g[((L)(a)*ng+(b))*np+(e)]
    o[i]=(1-f)*((1-h)*((1-k)*Q(a,b,c)+k*Q(a,b,c1))+h*((1-k)*Q(a,b1,c)+k*Q(a,b1,c1)))+f*((1-h)*((1-k)*Q(a1,b,c)+k*Q(a1,b,c1))+h*((1-k)*Q(a1,b1,c)+k*Q(a1,b1,c1)));}
}
// friends of friends: link shorter than b (cells). label[i] = smallest particle of its group. uses a chained grid
static L find(L*p,L a){while(p[a]!=a){p[a]=p[p[a]];a=p[a];}return a;}
void fof(const float*x,L n,int ng,float b,L*lab){
  int m=(int)(ng/b);float s=(float)m/ng;L M=(L)m*m*m;int*head=malloc(sizeof(int)*M),*next=malloc(sizeof(int)*n);memset(head,-1,sizeof(int)*M);
  for(L i=0;i<n;i++){lab[i]=i;int a=x[3*i]*s,c=x[3*i+1]*s,d=x[3*i+2]*s;if(a>=m)a=m-1;if(c>=m)c=m-1;if(d>=m)d=m-1;L q=((L)a*m+c)*m+d;next[i]=head[q];head[q]=i;}
  float b2=b*b,h=ng*.5f;
  for(int a=0;a<m;a++)for(int c=0;c<m;c++)for(int d=0;d<m;d++){L q=((L)a*m+c)*m+d;if(head[q]<0)continue;
    for(int t=0;t<14;t++){static const int O[14][3]={{0,0,0},{0,0,1},{0,1,-1},{0,1,0},{0,1,1},{1,-1,-1},{1,-1,0},{1,-1,1},{1,0,-1},{1,0,0},{1,0,1},{1,1,-1},{1,1,0},{1,1,1}};
      L r=((L)((a+O[t][0]+m)%m)*m+(c+O[t][1]+m)%m)*m+(d+O[t][2]+m)%m;
      for(int i=head[q];i>=0;i=next[i]){L ri=find(lab,i);for(int j=t?head[r]:next[i];j>=0;j=next[j]){float e=0;for(int k=0;k<3;k++){float u=x[3*(L)i+k]-x[3*(L)j+k];if(u>h)u-=ng;if(u<-h)u+=ng;e+=u*u;}if(e<b2){L rj=find(lab,j);if(ri!=rj){if(ri<rj)lab[rj]=ri;else{lab[ri]=rj;ri=rj;}}}}}}}
  for(L i=0;i<n;i++)lab[i]=find(lab,i);free(head);free(next);
}
