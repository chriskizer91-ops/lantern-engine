/* Cloth that falls on a body: points joined by threads, pulled down by their weight, kept outside a block of distances. */
#include <math.h>
#include <stdlib.h>
#define F(x,y,z) f[((x)*n[1]+(y))*n[2]+(z)]
static float at(const float*f,const int*n,const float*lo,float h,const float*p){float q[3];int i[3];for(int k=0;k<3;k++){q[k]=(p[k]-lo[k])/h;if(q[k]<0)q[k]=0;if(q[k]>n[k]-1.001f)q[k]=n[k]-1.001f;i[k]=(int)q[k];q[k]-=i[k];}
  float a=0;for(int c=0;c<8;c++){int x=c&1,y=c>>1&1,z=c>>2;a+=(x?q[0]:1-q[0])*(y?q[1]:1-q[1])*(z?q[2]:1-q[2])*F(i[0]+x,i[1]+y,i[2]+z);}return a;}
/* e: pairs, rest: their length, st: how stiff (0..1), slack: how much shorter than its length a thread may be before it pushes back */
void fall(int nv,float*x,const float*w,int ne,const int*e,const float*rest,const float*st,const float*f,const int*n,const float*lo,float h,float thick,float fric,float dt,int steps,int iters,float damp,const float*g,const float*blow,int calm){
  float*v=calloc(nv*3,4),*p=malloc(nv*12);
  for(int s=0;s<steps;s++){float late=s>steps-calm?.90f:damp;
    for(int i=0;i<nv;i++)for(int k=0;k<3;k++){v[i*3+k]=v[i*3+k]*late+(w[i]>0?(g[k]+blow[i*3+k])*dt:0);p[i*3+k]=x[i*3+k]+v[i*3+k]*dt;}
    for(int it=0;it<iters;it++){
      for(int c0=0;c0<ne;c0++){int c=(it&1)?ne-1-c0:c0;int a=e[c*2],b=e[c*2+1];float wa=w[a],wb=w[b],W=wa+wb;if(W<=0)continue;float*A=p+a*3,*B=p+b*3,d[3]={B[0]-A[0],B[1]-A[1],B[2]-A[2]},l=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+1e-9f,q=(l-rest[c])/l*st[c]/W;for(int k=0;k<3;k++){A[k]+=d[k]*q*wa;B[k]-=d[k]*q*wb;}}
      if(it%3==2||it==iters-1)for(int i=0;i<nv;i++){if(w[i]<=0)continue;float*P=p+i*3,d=at(f,n,lo,h,P);if(d<thick){float G[3],m=0,o=h*.8f;for(int k=0;k<3;k++){float u[3]={P[0],P[1],P[2]},t[3]={P[0],P[1],P[2]};u[k]+=o;t[k]-=o;G[k]=at(f,n,lo,h,u)-at(f,n,lo,h,t);m+=G[k]*G[k];}m=sqrtf(m)+1e-9f;
          float push=thick-d;for(int k=0;k<3;k++){G[k]/=m;P[k]+=G[k]*push;}float r[3],dn=0;for(int k=0;k<3;k++){r[k]=P[k]-x[i*3+k];dn+=r[k]*G[k];}for(int k=0;k<3;k++)P[k]-=(r[k]-dn*G[k])*fric;}}}
    for(int i=0;i<nv*3;i++){v[i]=(p[i]-x[i])/dt;if(v[i]>4)v[i]=4;if(v[i]<-4)v[i]=-4;x[i]=p[i];}}
  free(v);free(p);}
