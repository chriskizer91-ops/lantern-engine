// light from the folded sheet of matter: every little cube of the young universe is followed to today, filled with many points and drawn
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
typedef long long L;
static inline float un(float a,float h,float L_){return a>h?a-L_:a<-h?a+L_:a;}
static inline unsigned rn(unsigned*s){unsigned x=*s;x^=x<<13;x^=x>>17;x^=x<<5;return*s=x;}
// density grid (mean 1) from the sheet, s^3 points per cube. slab ownership
void sheetgrid(const float*pos,int N,float Lb,int s,float*g,int ng){
  float k=ng/Lb,h=Lb/2,w0=(float)((double)ng*ng*ng/((double)N*N*N*s*s*s));
  #pragma omp parallel
  {int t=omp_get_thread_num(),T=omp_get_num_threads();int A=(L)ng*t/T,B=(L)ng*(t+1)/T;memset(g+(L)A*ng*ng,0,sizeof(float)*(size_t)(B-A)*ng*ng);
   for(int i=0;i<N;i++){int i1=(i+1)%N;for(int j=0;j<N;j++){int j1=(j+1)%N;for(int l=0;l<N;l++){int l1=(l+1)%N;
     const float*c[8]={pos+3*(((L)i*N+j)*N+l),pos+3*(((L)i*N+j)*N+l1),pos+3*(((L)i*N+j1)*N+l),pos+3*(((L)i*N+j1)*N+l1),pos+3*(((L)i1*N+j)*N+l),pos+3*(((L)i1*N+j)*N+l1),pos+3*(((L)i1*N+j1)*N+l),pos+3*(((L)i1*N+j1)*N+l1)};
     float X[8],lo=1e9,hi=-1e9;for(int q=0;q<8;q++){X[q]=c[0][0]+un(c[q][0]-c[0][0],h,Lb);if(X[q]<lo)lo=X[q];if(X[q]>hi)hi=X[q];}
     int a=(int)floorf(lo*k),b=(int)floorf(hi*k)+1,hit=0;for(int u=a;u<=b&&!hit;u++){int v=((u%ng)+ng)%ng;hit=v>=A&&v<B;}if(!hit)continue;
     float Y[8],Z[8];for(int q=0;q<8;q++){Y[q]=c[0][1]+un(c[q][1]-c[0][1],h,Lb);Z[q]=c[0][2]+un(c[q][2]-c[0][2],h,Lb);}
     for(int e=0;e<s*s*s;e++){float u=(e/(s*s)+.5f)/s,v=(e/s%s+.5f)/s,w=(e%s+.5f)/s;float W[8]={(1-u)*(1-v)*(1-w),(1-u)*(1-v)*w,(1-u)*v*(1-w),(1-u)*v*w,u*(1-v)*(1-w),u*(1-v)*w,u*v*(1-w),u*v*w};float x=0,y=0,z=0;for(int q=0;q<8;q++){x+=W[q]*X[q];y+=W[q]*Y[q];z+=W[q]*Z[q];}
       x*=k;y*=k;z*=k;int ix=(int)floorf(x),iy=(int)floorf(y),iz=(int)floorf(z);float fx=x-ix,fy=y-iy,fz=z-iz;ix=((ix%ng)+ng)%ng;int ix1=ix+1==ng?0:ix+1;int o0=ix>=A&&ix<B,o1=ix1>=A&&ix1<B;if(!o0&&!o1)continue;iy=((iy%ng)+ng)%ng;iz=((iz%ng)+ng)%ng;int iy1=iy+1==ng?0:iy+1,iz1=iz+1==ng?0:iz+1;
       #define DP(I,F) {float*p=g+(L)(I)*ng*ng;float f=(F)*w0;p[iy*ng+iz]+=f*(1-fy)*(1-fz);p[iy*ng+iz1]+=f*(1-fy)*fz;p[iy1*ng+iz]+=f*fy*(1-fz);p[iy1*ng+iz1]+=f*fy*fz;}
       if(o0)DP(ix,1-fx) if(o1)DP(ix1,fx)}}}}}
}
void gridat(const float*x,L n,const float*g,int ng,float Lb,float*o){
  float k=ng/Lb;
  #pragma omp parallel for schedule(static)
  for(L i=0;i<n;i++){float X=x[3*i]*k,Y=x[3*i+1]*k,Z=x[3*i+2]*k;int a=(int)X,b=(int)Y,c=(int)Z;float f=X-a,h=Y-b,m=Z-c;a%=ng;b%=ng;c%=ng;int a1=(a+1)%ng,b1=(b+1)%ng,c1=(c+1)%ng;
    #define Q(a,b,e) g[((L)(a)*ng+(b))*ng+(e)]
    o[i]=(1-f)*((1-h)*((1-m)*Q(a,b,c)+m*Q(a,b,c1))+h*((1-m)*Q(a,b1,c)+m*Q(a,b1,c1)))+f*((1-h)*((1-m)*Q(a1,b,c)+m*Q(a1,b,c1))+h*((1-m)*Q(a1,b1,c)+m*Q(a1,b1,c1)));}
}
// draw. cam: eye3, R9 (right,up,ahead), f, w, h (pixels). out[nl][nb][h][w] = matter per square Mpc of sky, split by depth and by density. zed: nl+1 depth edges
// px: wanted spacing of the points in pixels, smax: most points along one edge of a cube. lr = ln(density) per particle, bins at b0 + i*db
void sheet(const float*pos,const float*lr,int N,float Lb,const double*cam,int nl,const float*zed,int nb,float b0,float db,float px,int smax,float mpart,float*out,int img,const float*clip){
  const int BL=8;float h=Lb/2;const double*E=cam,*R=cam+3;double f=cam[12];int w=cam[13],H=cam[14];L pl=(L)w*H;double zn=zed[0],zf=zed[nl];double tx=w/2/f,ty=H/2/f,nx=1/sqrt(1+tx*tx),ny=1/sqrt(1+ty*ty);
  #pragma omp parallel for schedule(dynamic,4) collapse(2)
  for(int bi=0;bi<N;bi+=BL)for(int bj=0;bj<N;bj+=BL){unsigned sd=1234567u+bi*7919u+bj*104729u;for(int k=0;k<8;k++)rn(&sd);
   for(int bl=0;bl<N;bl+=BL){int n1=BL+1;static __thread float P[9*9*9][3],D[9*9*9];const float*c0=pos+3*(((L)bi*N+bj)*N+bl);float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9};
    for(int a=0;a<n1;a++)for(int b=0;b<n1;b++)for(int c=0;c<n1;c++){L q=(((L)((bi+a)%N))*N+(bj+b)%N)*N+(bl+c)%N;int o=(a*n1+b)*n1+c;for(int d=0;d<3;d++){float v=c0[d]+un(pos[3*q+d]-c0[d],h,Lb);P[o][d]=v;if(v<lo[d])lo[d]=v;if(v>hi[d])hi[d]=v;}D[o]=lr[q];}
    double C[3],r=0;for(int d=0;d<3;d++){C[d]=(lo[d]+hi[d])/2;r+=(hi[d]-lo[d])*(hi[d]-lo[d])/4;}r=sqrt(r);
    for(int ia=-img;ia<=img;ia++)for(int ib=-img;ib<=img;ib++)for(int ic=-img;ic<=img;ic++){double O[3]={ia*(double)Lb,ib*(double)Lb,ic*(double)Lb};
      if(clip){double e=0;for(int d=0;d<3;d++){double u=C[d]+O[d]-clip[d];e+=u*u;}if(sqrt(e)>clip[3]+r)continue;}
      double q[3];for(int e=0;e<3;e++){q[e]=0;for(int d=0;d<3;d++)q[e]+=R[3*e+d]*(C[d]+O[d]-E[d]);}
      if(q[2]<zn-r||q[2]>zf+r)continue;if((fabs(q[0])-q[2]*tx)*nx>r||(fabs(q[1])-q[2]*ty)*ny>r)continue;
      for(int a=0;a<BL;a++)for(int b=0;b<BL;b++)for(int c=0;c<BL;c++){int o=(a*n1+b)*n1+c;int id[8]={o,o+1,o+n1,o+n1+1,o+n1*n1,o+n1*n1+1,o+n1*n1+n1,o+n1*n1+n1+1};float V[8][3],B[8];float m[3]={0,0,0};
        for(int e=0;e<8;e++){for(int d=0;d<3;d++){V[e][d]=R[3*d]*(P[id[e]][0]+O[0]-E[0])+R[3*d+1]*(P[id[e]][1]+O[1]-E[1])+R[3*d+2]*(P[id[e]][2]+O[2]-E[2]);m[d]+=V[e][d]/8;}B[e]=D[id[e]];}
        float s2=0;for(int e=0;e<8;e++){float t=0;for(int d=0;d<3;d++)t+=(V[e][d]-m[d])*(V[e][d]-m[d]);if(t>s2)s2=t;}float rr=sqrtf(s2);
        if(m[2]+rr<zn||m[2]-rr>zf)continue;if((fabsf(m[0])-m[2]*tx)*nx>rr||(fabsf(m[1])-m[2]*ty)*ny>rr)continue;
        float zz=m[2]>zn?m[2]:zn;int s=(int)ceilf(rr*1.15f*f/zz/px);if(s<1)s=1;if(s>smax)s=smax;float ms=mpart/(s*s*s);
        for(int e=0;e<s*s*s;e++){float u=(e/(s*s)+(rn(&sd)&65535)/65536.f)/s,v=(e/s%s+(rn(&sd)&65535)/65536.f)/s,g=(e%s+(rn(&sd)&65535)/65536.f)/s;float W[8]={(1-u)*(1-v)*(1-g),(1-u)*(1-v)*g,(1-u)*v*(1-g),(1-u)*v*g,u*(1-v)*(1-g),u*(1-v)*g,u*v*(1-g),u*v*g};
          float x=0,y=0,z=0,b_=0;for(int k=0;k<8;k++){x+=W[k]*V[k][0];y+=W[k]*V[k][1];z+=W[k]*V[k][2];b_+=W[k]*B[k];}
          if(z<=zn||z>=zf)continue;float iz=f/z,X=w*.5f+x*iz-.5f,Y=H*.5f-y*iz-.5f;int ix=(int)floorf(X),iy=(int)floorf(Y);if(ix<0||iy<0||ix>=w-1||iy>=H-1)continue;
          int l=0;while(l<nl-1&&z>zed[l+1])l++;float t=(b_-b0)/db;if(t<0)t=0;if(t>nb-1.001f)t=nb-1.001f;int bn=(int)t;t-=bn;float fx=X-ix,fy=Y-iy,M=ms*iz*iz;
          float*o0=out+((L)l*nb+bn)*pl+(L)iy*w+ix;
          for(int k=0;k<2;k++){float mk=M*(k?t:1-t);float*p=o0+k*pl;
            #pragma omp atomic
            p[0]+=mk*(1-fx)*(1-fy);
            #pragma omp atomic
            p[1]+=mk*fx*(1-fy);
            #pragma omp atomic
            p[w]+=mk*(1-fx)*fy;
            #pragma omp atomic
            p[w+1]+=mk*fx*fy;}}}}}}
}
// how well do the threads around a knot match wanted directions? x: bright matter (n,3) relative to the knot, w its light. for every view (right, up) fills a ring histogram
void rings(const float*x,const float*w,L n,const float*RU,int nv,const float*re,int nr,int na,float*out){
  #pragma omp parallel for schedule(dynamic,2)
  for(int v=0;v<nv;v++){const float*r=RU+6*v;float*o=out+(L)v*nr*na;memset(o,0,sizeof(float)*nr*na);for(L i=0;i<n;i++){float a=x[3*i]*r[0]+x[3*i+1]*r[1]+x[3*i+2]*r[2],b=x[3*i]*r[3]+x[3*i+1]*r[4]+x[3*i+2]*r[5];float R=sqrtf(a*a+b*b);if(R<re[0]||R>=re[nr])continue;int q=0;while(R>=re[q+1])q++;int t=(int)((atan2f(b,a)+(float)M_PI)*na/(2*(float)M_PI));if(t>=na)t=na-1;o[q*na+t]+=w[i];}}
}
// friends of friends: link shorter than b (cells). label[i] = smallest particle of its group. uses a chained grid
static L find(L*p,L a){while(p[a]!=a){p[a]=p[p[a]];a=p[a];}return a;}
void fof(const float*x,L n,int ng,float b,L*lab){
  int m=(int)(ng/b);if(m>600)m=600;float s=(float)m/ng;L M=(L)m*m*m;int*head=malloc(sizeof(int)*M),*next=malloc(sizeof(int)*n);memset(head,-1,sizeof(int)*M);
  for(L i=0;i<n;i++){lab[i]=i;int a=x[3*i]*s,c=x[3*i+1]*s,d=x[3*i+2]*s;if(a>=m)a=m-1;if(c>=m)c=m-1;if(d>=m)d=m-1;L q=((L)a*m+c)*m+d;next[i]=head[q];head[q]=i;}
  float b2=b*b,h=ng*.5f;
  for(int a=0;a<m;a++)for(int c=0;c<m;c++)for(int d=0;d<m;d++){L q=((L)a*m+c)*m+d;if(head[q]<0)continue;
    for(int t=0;t<14;t++){static const int O[14][3]={{0,0,0},{0,0,1},{0,1,-1},{0,1,0},{0,1,1},{1,-1,-1},{1,-1,0},{1,-1,1},{1,0,-1},{1,0,0},{1,0,1},{1,1,-1},{1,1,0},{1,1,1}};
      L r=((L)((a+O[t][0]+m)%m)*m+(c+O[t][1]+m)%m)*m+(d+O[t][2]+m)%m;
      for(int i=head[q];i>=0;i=next[i]){L ri=find(lab,i);for(int j=t?head[r]:next[i];j>=0;j=next[j]){float e=0;for(int k=0;k<3;k++){float u=x[3*(L)i+k]-x[3*(L)j+k];if(u>h)u-=ng;if(u<-h)u+=ng;e+=u*u;}if(e<b2){L rj=find(lab,j);if(ri!=rj){if(ri<rj)lab[rj]=ri;else{lab[ri]=rj;ri=rj;}}}}}}}
  for(L i=0;i<n;i++)lab[i]=find(lab,i);free(head);free(next);
}
