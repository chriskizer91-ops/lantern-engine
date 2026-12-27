// the other half of the painter: puts lanterns, stars, truck and drops into the picture, blurs them like a lens, moves the water
#include <cmath>
#include <cstring>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <algorithm>
#include "paint_ispc.h"
using namespace std;using ispc::Cam;using ispc::Lan;using ispc::Sky;using ispc::Wat;
struct P3{float x,y,z;};
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static bool proj(const Cam&c,float x,float y,float z,float&sx,float&sy,float&d){float a=x-c.px,b=y-c.py,e=z-c.pz;d=a*c.fx+b*c.fy+e*c.fz;if(d<.05f)return false;sx=c.cx+c.f*(a*c.rx+b*c.ry+e*c.rz)/d;sy=c.cy-c.f*(a*c.ux+b*c.uy+e*c.uz)/d;return true;}
static vector<float> SP,SQ;extern "C"{const float*ZTEST=nullptr;void ztest(const float*z){ZTEST=z;}}
// a round lens opening, blades slightly visible, a little brighter at the edge
static void disc(const float*s,float*o,int w,int h,float r){int R=(int)ceilf(r+.5f);vector<float>k((2*R+1)*(2*R+1));float t=0;for(int j=-R;j<=R;j++)for(int i=-R;i<=R;i++){float d=sqrtf(i*i+j*j),a=atan2f(j,i),e=r*(1-.025f*(1+cosf(9*a)));float v=cl(e+.5f-d,0,1)*(1+.35f*powf(cl(d/fmaxf(r,.01f),0,1),4));k[(j+R)*(2*R+1)+i+R]=v;t+=v;}
  for(auto&v:k)v/=t;
  for(int y=0;y<h;y++){float*q=o+y*w*4;memset(q,0,w*16);for(int j=-R;j<=R;j++){int y2=y+j;if(y2<0||y2>=h)continue;for(int i=-R;i<=R;i++){float v=k[(j+R)*(2*R+1)+i+R];if(v<=0)continue;int a=max(0,-i),b=min(w,w-i);const float*p=s+(y2*w+a+i)*4;float*e=q+a*4;int n=(b-a)*4;for(int m=0;m<n;m++)e[m]+=p[m]*v;}}}}
// sprite over the picture.  x0 y0 where its corner lies, step its dot size
static void over(float*T,float*D,int W,int H,const float*s,int w,int h,float x0,float y0,float step,float dist,float gain){
  int a=max(0,(int)floorf(x0)),b=min(W,(int)ceilf(x0+w*step)),c=max(0,(int)floorf(y0)),d=min(H,(int)ceilf(y0+h*step));
  for(int y=c;y<d;y++)for(int x=a;x<b;x++){float v[4];
    if(step==1.f){int i=x-(int)x0,j=y-(int)y0;if(i<0||j<0||i>=w||j>=h)continue;const float*p=s+(j*w+i)*4;v[0]=p[0];v[1]=p[1];v[2]=p[2];v[3]=p[3];}
    else{float u=(x+.5f-x0)/step-.5f,q=(y+.5f-y0)/step-.5f;int i=(int)floorf(u),j=(int)floorf(q);float fu=u-i,fv=q-j;v[0]=v[1]=v[2]=v[3]=0;for(int e=0;e<4;e++){int ii=i+(e&1),jj=j+(e>>1);if(ii<0||jj<0||ii>=w||jj>=h)continue;float g=((e&1)?fu:1-fu)*((e>>1)?fv:1-fv);const float*p=s+(jj*w+ii)*4;for(int m=0;m<4;m++)v[m]+=p[m]*g;}}
    {uint32_t u[4];memcpy(u,v,16);bool bad=false;for(int m=0;m<4;m++)bad|=(u[m]&0x7f800000u)==0x7f800000u;if(bad)continue;}if(v[3]<=0&&v[0]<=0)continue;if(ZTEST&&ZTEST[y*W+x]<dist-.6f)continue;float*t=T+(y*W+x)*3;float k=1-cl(v[3],0,1);t[0]=t[0]*k+v[0]*gain;t[1]=t[1]*k+v[1]*gain;t[2]=t[2]*k+v[2]*gain;if(D&&v[3]>.35f)D[y*W+x]=dist;}}
struct Lens{float focus,K,maxc;};
static const float*ZT=nullptr;  // blur radius in dots = K*|1/z-1/focus|
extern "C"{
void lanterns(float*T,float*D,int W,int H,const Cam*c,const Lan*L,const int*dec,int n,const Lens*ln,const float*paper,int pn,const uint8_t*decals,int dn,int best){
  for(int i=0;i<n;i++){const Lan&l=L[i];if(l.fade<=0)continue;float hx=l.x+l.m[3]*l.size*.5f,hy=l.y+l.m[4]*l.size*.5f,hz=l.z+l.m[5]*l.size*.5f,sx,sy,z;if(!proj(*c,hx,hy,hz,sx,sy,z)||z<.55f*l.size+.05f)continue;
    float rad=c->f*.60f*l.size/z*(1+.30f*l.size/z);float co=fminf(ln->K*fabsf(1/z-1/ln->focus),ln->maxc);float R=rad*1.05f+co+2;if(sx+R<0||sx-R>W||sy+R<0||sy-R>H)continue;
    float step=co>3.2f?co/3.2f:1.f;float x0=sx-R,y0=sy-R;int w,h;
    if(step==1.f){int a=max(0,(int)floorf(x0)-4),b=max(0,(int)floorf(y0)-4),e=min(W,(int)ceilf(sx+R)+4),f=min(H,(int)ceilf(sy+R)+4);x0=a;y0=b;w=e-a;h=f-b;}else{w=(int)ceilf(2*R/step)+1;h=w;}
    if(w<=0||h<=0||(long)w*h>9000000)continue;SP.resize((size_t)w*h*4);int ns=step>1?2:(rad<14?4:rad<60?3:best);
    ispc::lantern(SP.data(),w,h,x0,y0,step,ns,*c,l,paper,pn,(dec[i]>=0&&rad>3)?decals+(size_t)dec[i]*dn*dn:nullptr,dn);
    {uint32_t*u=(uint32_t*)SP.data();for(size_t m=0,e=SP.size();m<e;m++)if((u[m]&0x7f800000u)==0x7f800000u)u[m]=0;}float dist=sqrtf((hx-c->px)*(hx-c->px)+(hy-c->py)*(hy-c->py)+(hz-c->pz)*(hz-c->pz));float r=co/step;const float*s=SP.data();if(r>.35f){SQ.resize(SP.size());disc(s,SQ.data(),w,h,r);s=SQ.data();}
    over(T,D,W,H,s,w,h,x0,y0,step,dist,1);}}
// S: direction x y z, r g b, spread in dots.  hit by haze near the horizon
void stars(float*T,int W,int H,const Cam*c,const float*S,int n,int under,float gain){
  for(int i=0;i<n;i++){const float*s=S+i*7;float y=under?-s[1]:s[1];float d=s[0]*c->fx+y*c->fy+s[2]*c->fz;if(d<.05f)continue;float sx=c->cx+c->f*(s[0]*c->rx+y*c->ry+s[2]*c->rz)/d,sy=c->cy-c->f*(s[0]*c->ux+y*c->uy+s[2]*c->uz)/d;float g=s[6];int R=(int)ceilf(g*3);if(sx<-R||sy<-R||sx>=W+R||sy>=H+R)continue;
    int a=(int)floorf(sx),b=(int)floorf(sy);float k=gain/(6.2832f*g*g),q=.5f/(g*g);for(int j=max(0,b-R);j<=min(H-1,b+R);j++)for(int m=max(0,a-R);m<=min(W-1,a+R);m++){float dx=m+.5f-sx,dy=j+.5f-sy,e=k*expf(-(dx*dx+dy*dy)*q);float*t=T+(j*W+m)*3;t[0]+=s[3]*e;t[1]+=s[4]*e;t[2]+=s[5]*e;}}}
// drops: from point to point (one picture's travel), radius in metres, light, how solid
void drops(float*T,int W,int H,const Cam*c,const float*P,int n,const Lens*ln,int side){
  for(int i=0;i<n;i++){const float*p=P+i*11;if(side>0?p[1]<0:p[1]>0)continue;float ax,ay,az,bx,by,bz;if(!proj(*c,p[0],p[1],p[2],ax,ay,az)||!proj(*c,p[3],p[4],p[5],bx,by,bz))continue;float r=c->f*p[6]/az,co=fminf(ln->K*fabsf(1/az-1/ln->focus),ln->maxc);float g=sqrtf(r*r+.35f+co*co*.4f);float k=r*r/(g*g);float dx=bx-ax,dy=by-ay,l2=dx*dx+dy*dy+1e-6f;float cov=k*sqrtf(g*g/(g*g+l2*.16f));int R=(int)ceilf(g*2.6f);int x0=max(0,(int)(fminf(ax,bx)-R)),x1=min(W-1,(int)(fmaxf(ax,bx)+R)),y0=max(0,(int)(fminf(ay,by)-R)),y1=min(H-1,(int)(fmaxf(ay,by)+R));if((x1-x0)>900||(y1-y0)>900)continue;float dz=ZTEST?sqrtf((p[0]-c->px)*(p[0]-c->px)+(p[1]-c->py)*(p[1]-c->py)+(p[2]-c->pz)*(p[2]-c->pz))-.4f:0;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float u=x+.5f-ax,v=y+.5f-ay,t=cl((u*dx+v*dy)/l2,0,1);u-=t*dx;v-=t*dy;float e=cov*expf(-(u*u+v*v)/(g*g*.9f));if(e<.002f)continue;if(ZTEST&&ZTEST[y*W+x]<dz)continue;float*q=T+(y*W+x)*3;float a=e*p[10];for(int m=0;m<3;m++)q[m]=q[m]*(1-a)+p[7+m]*e;}}}
// smoke: soft torn puffs.  p: x y z radius turn picture(0..7) r g b density, and which side the light is on (u v)
void smoke(float*T,int W,int H,const Cam*c,const float*tex,int tn,const float*P,int n,int under){
  for(int i=0;i<n;i++){const float*p=P+i*12;float sx,sy,z;if(!proj(*c,p[0],under?-p[1]:p[1],p[2],sx,sy,z))continue;float R=c->f*p[3]/z;if(R<2||R>4000||p[9]<.002f)continue;int x0=max(0,(int)(sx-R)),x1=min(W-1,(int)(sx+R)),y0=max(0,(int)(sy-R)),y1=min(H-1,(int)(sy+R));float ca=cosf(p[4])/R,sa=sinf(p[4])/R;const float*t=tex+(size_t)((int)p[5]%8)*tn*tn;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float a=x+.5f-sx,b=(y+.5f-sy)*(under?-1.f:1.f),u=(a*ca+b*sa)*.5f+.5f,v=(-a*sa+b*ca)*.5f+.5f;float fx=u*tn-.5f,fy=v*tn-.5f;int ix=(int)floorf(fx),iy=(int)floorf(fy);if(ix<0||iy<0||ix>=tn-1||iy>=tn-1)continue;fx-=ix;fy-=iy;const float*q=t+iy*tn+ix;float d=(q[0]*(1-fx)+q[1]*fx)*(1-fy)+(q[tn]*(1-fx)+q[tn+1]*fx)*fy;d*=p[9];if(d<.0015f)continue;d=d/(1+d*.6f);float l=cl(1+.9f*(a*p[10]-b*p[11])/R,.25f,1.9f);float*o=T+(y*W+x)*3;float k=1-d;o[0]=o[0]*k+p[6]*l*d;o[1]=o[1]*k+p[7]*l*d;o[2]=o[2]*k+p[8]*l*d;}}}
// ---------- the water moves: waves run at speed s, die slowly, and are swallowed at the edge
void waves(float*h,float*v,int n,float s,float damp,int steps,float visc){float k=s*s;static vector<float>e;if((int)e.size()!=n){e.resize(n);for(int i=0;i<n;i++){float d=min(i,n-1-i)/40.f;e[i]=d<1?1-.12f*(1-d)*(1-d):1;}}
  for(int q=0;q<steps;q++){for(int y=1;y<n-1;y++){float*a=h+y*n,*b=v+y*n;float ey=e[y];for(int x=1;x<n-1;x++){float l=.6666667f*(a[x-1]+a[x+1]+a[x-n]+a[x+n])+.1666667f*(a[x-1-n]+a[x+1-n]+a[x-1+n]+a[x+1+n])-3.3333333f*a[x];b[x]=(b[x]+k*l)*damp*ey*e[x];}}
    // thick water: short waves die first
    if(visc>0)for(int y=1;y<n-1;y++){float*b=v+y*n;for(int x=1;x<n-1;x++)b[x]+=visc*(.25f*(b[x-1]+b[x+1]+b[x-n]+b[x+n])-b[x]);}
    for(int i=0;i<n*n;i++)h[i]+=v[i];}}
void poke(float*h,int n,float x,float y,float r,float a){int R=(int)ceilf(r*3);for(int j=max(1,(int)y-R);j<=min(n-2,(int)y+R);j++)for(int i=max(1,(int)x-R);i<=min(n-2,(int)x+R);i++){float d2=((i-x)*(i-x)+(j-y)*(j-y))/(r*r);h[j*n+i]+=a*(1-d2)*expf(-d2);}}
void slopes(const float*h,int n,float cell,float**G,int levels){float k=.5f/cell,q=1/(cell*cell);float*g=G[0];memset(g,0,n*12);memset(g+(n-1)*n*3,0,n*12);for(int y=1;y<n-1;y++){float*o=g+y*n*3;const float*a=h+y*n;o[0]=o[1]=o[2]=0;for(int x=1;x<n-1;x++){o[x*3]=(a[x+1]-a[x-1])*k;o[x*3+1]=(a[x+n]-a[x-n])*k;o[x*3+2]=(a[x-1]+a[x+1]+a[x-n]+a[x+n]-4*a[x])*q;}o[n*3-3]=o[n*3-2]=o[n*3-1]=0;}
  for(int l=1;l<levels;l++){int m=n>>l;const float*s=G[l-1];float*o=G[l];int w=m*2;for(int y=0;y<m;y++)for(int x=0;x<m;x++)for(int c=0;c<3;c++)o[(y*m+x)*3+c]=.25f*(s[(2*y*w+2*x)*3+c]+s[(2*y*w+2*x+1)*3+c]+s[((2*y+1)*w+2*x)*3+c]+s[((2*y+1)*w+2*x+1)*3+c]);}}
// ---------- the truck.  parts are put into one list of triangles by the caller: v 12 floats (pos nrm rgb a mat ao), M 3x4 rows
struct Part{const float*v;const uint32_t*i;int nt;float M[12];};
static vector<float>ZB,GB,ZG,GG;static vector<int>MB,MG;static vector<float>AG;
void truck(float*T,float*D,int W,int H,const Cam*c0,const Part*P,int np,int under,int ssn,const float*props,const Sky*S1,const Sky*S2,const Sky*S3,const float*L,int m,const float*sh,float mirror,const Lens*ln,float cx,float cy,float cz,const float*mud){
  Cam c=*c0;float U=under?-1.f:1.f;float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;
  for(int q=0;q<np;q++){const float*M=P[q].M;float lo[3]={-2.75f,-.5f,-1.25f},hi[3]={2.8f,3.15f,1.25f};if(q>1){lo[0]=lo[1]=-.5f;lo[2]=-.3f;hi[0]=hi[1]=.5f;hi[2]=.3f;}for(int k=0;k<8;k++){float a=k&1?lo[0]:hi[0],b=k&2?lo[1]:hi[1],e=k&4?lo[2]:hi[2];float X=M[0]*a+M[1]*b+M[2]*e+M[3],Y=(M[4]*a+M[5]*b+M[6]*e+M[7])*U,Z=M[8]*a+M[9]*b+M[10]*e+M[11],sx,sy,d;if(!proj(c,X,Y,Z,sx,sy,d))continue;x0=min(x0,sx);x1=max(x1,sx);y0=min(y0,sy);y1=max(y1,sy);}}
  if(x1<0||y1<0||x0>W||y0>H||x1<x0)return;float zc=(cx-c.px)*c.fx+(cy*U-c.py)*c.fy+(cz-c.pz)*c.fz;float co=fminf(ln->K*fabsf(1/max(zc,.3f)-1/ln->focus),ln->maxc);int pad=(int)ceilf(co)+3;
  int ax=max(0,(int)x0-pad),ay=max(0,(int)y0-pad),bx=min(W,(int)x1+pad+1),by=min(H,(int)y1+pad+1);int w=bx-ax,h=by-ay;if(w<=0||h<=0)return;int w2=w*ssn,h2=h*ssn;size_t N=(size_t)w2*h2;
  ZB.assign(N,0);MB.assign(N,-1);GB.resize(N*10);ZG.assign(N,0);MG.assign(N,-1);GG.resize(N*10);AG.assign(N,0);
  c.f*=ssn;c.cx=(c.cx-ax)*ssn;c.cy=(c.cy-ay)*ssn;
  vector<float>vs;
  for(int q=0;q<np;q++){const float*M=P[q].M;const float*V=P[q].v;const uint32_t*I=P[q].i;int nv=0;for(int t=0;t<P[q].nt*3;t++)nv=max(nv,(int)I[t]+1);vs.resize((size_t)nv*9);
    for(int k=0;k<nv;k++){const float*a=V+k*12;float*o=&vs[k*9];float X=M[0]*a[0]+M[1]*a[1]+M[2]*a[2]+M[3],Y=M[4]*a[0]+M[5]*a[1]+M[6]*a[2]+M[7],Z=M[8]*a[0]+M[9]*a[1]+M[10]*a[2]+M[11];float sx=0,sy=0,d=-1;if(!proj(c,X,Y*U,Z,sx,sy,d))d=-1;o[0]=sx;o[1]=sy;o[2]=d>0?1/d:0;o[3]=X;o[4]=Y;o[5]=Z;o[6]=M[0]*a[3]+M[1]*a[4]+M[2]*a[5];o[7]=M[4]*a[3]+M[5]*a[4]+M[6]*a[5];o[8]=M[8]*a[3]+M[9]*a[4]+M[10]*a[5];}
    for(int t=0;t<P[q].nt;t++){int A=I[t*3],B=I[t*3+1],C=I[t*3+2];const float*a=&vs[A*9],*b=&vs[B*9],*e=&vs[C*9];if(a[2]<=0||b[2]<=0||e[2]<=0)continue;float ar=(b[0]-a[0])*(e[1]-a[1])-(b[1]-a[1])*(e[0]-a[0]);if(fabsf(ar)<1e-9f)continue;
      int X0=max(0,(int)ceilf(min(a[0],min(b[0],e[0]))-.5f)),X1=min(w2-1,(int)floorf(max(a[0],max(b[0],e[0]))-.5f)),Y0=max(0,(int)ceilf(min(a[1],min(b[1],e[1]))-.5f)),Y1=min(h2-1,(int)floorf(max(a[1],max(b[1],e[1]))-.5f));if(X0>X1||Y0>Y1)continue;
      const float*va=V+A*12,*vb=V+B*12,*ve=V+C*12;int mt=(int)va[10];bool gl=va[9]<0;float ia=1/ar;auto&Z=gl?ZG:ZB;auto&G=gl?GG:GB;auto&MM=gl?MG:MB;
      for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float px=x+.5f,py=y+.5f;float w1=((px-a[0])*(e[1]-a[1])-(py-a[1])*(e[0]-a[0]))*ia,wz=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))*ia,w0=1-w1-wz;if(w0<0||w1<0||wz<0)continue;float iz=w0*a[2]+w1*b[2]+wz*e[2];size_t k=(size_t)y*w2+x;if(iz<=Z[k])continue;
        float d=1/iz,p0=w0*a[2]*d,p1=w1*b[2]*d,p2=wz*e[2]*d;float Yw=p0*a[4]+p1*b[4]+p2*e[4];if(Yw<-.005f)continue;Z[k]=iz;MM[k]=mt;float*g=&G[k*10];float nx=p0*a[6]+p1*b[6]+p2*e[6],ny=p0*a[7]+p1*b[7]+p2*e[7],nz=p0*a[8]+p1*b[8]+p2*e[8],l=1/sqrtf(nx*nx+ny*ny+nz*nz+1e-12f);g[0]=nx*l;g[1]=ny*l;g[2]=nz*l;g[3]=p0*a[3]+p1*b[3]+p2*e[3];g[4]=Yw;g[5]=p0*a[5]+p1*b[5]+p2*e[5];for(int j=0;j<3;j++)g[6+j]=p0*va[6+j]+p1*vb[6+j]+p2*ve[6+j];g[9]=p0*va[11]+p1*vb[11]+p2*ve[11];if(gl)AG[k]=-va[9];}}}
  // colours the material brings itself
  auto fix=[&](vector<float>&G,vector<int>&M){for(size_t k=0;k<N;k++){int t=M[k];if(t<0)continue;const float*q=props+128*8+t*3;float*g=&G[k*10];if(q[0]>=0){g[6]=q[0];g[7]=q[1];g[8]=q[2];}else{g[6]*=-q[0];g[7]*=-q[1];g[8]*=-q[2];}
    float s=mud?mud[0]*cl(1.15f-g[4]*mud[1],0,1):0;if(s>0){float r=.5f+.5f*sinf(g[3]*31+sinf(g[5]*27)*2)*sinf(g[5]*37+g[4]*29);s=cl(s*(.55f+.9f*r),0,.85f);g[6]+=(.42f-g[6])*s;g[7]+=(.38f-g[7])*s;g[8]+=(.36f-g[8])*s;}}};
  fix(GB,MB);fix(GG,MG);
  static vector<float>co1,co2;co1.assign(N*3,0);co2.assign(N*3,0);ispc::skin(co1.data(),GB.data(),(int)N,MB.data(),props,*c0,*S1,*S2,*S3,L,m,sh,U,mirror);ispc::skin(co2.data(),GG.data(),(int)N,MG.data(),props,*c0,*S1,*S2,*S3,L,m,sh,U,mirror);
  SP.assign((size_t)w*h*4,0);float wn=1.f/(ssn*ssn);for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){size_t k=(size_t)y*w2+x;float r=0,g=0,b=0,a=0;if(MB[k]>=0){r=co1[k*3];g=co1[k*3+1];b=co1[k*3+2];a=1;}if(MG[k]>=0&&ZG[k]>ZB[k]){float t=1-AG[k];r=r*t+co2[k*3];g=g*t+co2[k*3+1];b=b*t+co2[k*3+2];a=a+(1-a)*AG[k];}float*o=&SP[((size_t)(y/ssn)*w+x/ssn)*4];o[0]+=min(r,6.f)*wn;o[1]+=min(g,6.f)*wn;o[2]+=min(b,6.f)*wn;o[3]+=a*wn;}
  const float*s=SP.data();if(co>.4f&&co<30){SQ.resize(SP.size());disc(s,SQ.data(),w,h,co);s=SQ.data();}
  over(T,D,W,H,s,w,h,ax,ay,1,sqrtf((cx-c0->px)*(cx-c0->px)+(cy*U-c0->py)*(cy*U-c0->py)+(cz-c0->pz)*(cz-c0->pz)),1);}
void fill(float*D,int n,float v){for(int i=0;i<n;i++)D[i]=v;}

// northern lights.  p: foot x y z, how high, how strong, hue shift; neighbours stand close together
void aurora(float*T,int W,int H,const Cam*c,const float*P,int n,int under){
  for(int i=0;i<n;i++){const float*p=P+i*6;if(p[4]<=.0005f)continue;float ax,ay,az,bx,by,bz,s=under?-1.f:1.f;if(!proj(*c,p[0],p[1]*s,p[2],ax,ay,az)||!proj(*c,p[0],(p[1]+p[3])*s,p[2],bx,by,bz))continue;float w=0;if(i+1<n){float qx,qy,qz;if(proj(*c,P[i*6+6],P[i*6+7]*s,P[i*6+8],qx,qy,qz))w=fabsf(qx-ax);}if(w<.01f&&i)continue;if(w>60)continue;float g=fmaxf(w*1.15f,1.6f),k=fminf(1.f,4.f/fmaxf(w,.6f))*w/g*.42f+0;k=p[4]*fminf(2.2f,.55f+1.1f/fmaxf(w,.35f))*w/(g*1.77f);int R=(int)ceilf(g*2.4f);
    int y0=(int)fminf(ay,by),y1=(int)fmaxf(ay,by);y0=max(0,y0);y1=min(H-1,y1);float iy=1.f/(by-ay+(by==ay?1e-3f:0));float hu=p[5];
    for(int y=y0;y<=y1;y++){float t=(y+.5f-ay)*iy;if(t<0||t>1)continue;float x=ax+(bx-ax)*t;if(x<-R||x>W+R)continue;float a=fminf(t/.05f,1.f);a=a*a*(3-2*a)*(expf(-t*3.1f)+.10f)*(1-t)*(1-t*t)*k;float m1=cl((t-.10f)/.42f,0,1),m2=cl((t-.40f)/.5f,0,1);float r=.10f+.42f*m1+.55f*m2+.35f*hu,g_=.95f-.62f*m1-.12f*m2-.30f*hu,b=.42f+.55f*m1-.15f*m2+.25f*hu;
      int x0=max(0,(int)(x-R)),x1=min(W-1,(int)(x+R));for(int q=x0;q<=x1;q++){float d=(q+.5f-x)/g,e=a*expf(-d*d);float*o=T+(y*W+q)*3;o[0]+=r*e;o[1]+=g_*e;o[2]+=b*e;}}}}
// any skin.  V: pos nrm along round kind, in the world.  mode 0 what stands above the water, 1 its reflection, 2 what is under the water
void whale(float*T,float*D,int W,int H,const Cam*c0,const float*V,int nv,const uint32_t*I,int nt,int mode,int ssn,const Sky*S1,const Sky*S2,const float*L,int m,const float*sh,const Lens*ln,float scale,float glow,float tm,float wave,float lit,const float*hue,float fade,const float*deep){
  Cam c=*c0;float U=mode==1?-1.f:1.f;static vector<float>vs;vs.resize((size_t)nv*3);float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9,zs=0;int nz=0;
  for(int k=0;k<nv;k++){const float*a=V+k*9;float sx,sy,d;if(!proj(c,a[0],a[1]*U,a[2],sx,sy,d)){vs[k*3+2]=0;continue;}vs[k*3]=sx;vs[k*3+1]=sy;vs[k*3+2]=1/d;x0=min(x0,sx);x1=max(x1,sx);y0=min(y0,sy);y1=max(y1,sy);zs+=d;nz++;}
  if(!nz||x1<0||y1<0||x0>W||y0>H)return;float zc=zs/nz,co=fminf(ln->K*fabsf(1/zc-1/ln->focus),ln->maxc);int pad=(int)ceilf(co)+3,ax=max(0,(int)max(x0,-1.f)-pad),ay=max(0,(int)max(y0,-1.f)-pad),bx=min(W,(int)min(x1,W+1.f)+pad+1),by=min(H,(int)min(y1,H+1.f)+pad+1),w=bx-ax,h=by-ay;if(w<=0||h<=0)return;int w2=w*ssn,h2=h*ssn;size_t N=(size_t)w2*h2;ZB.assign(N,0);MB.assign(N,-1);GB.resize(max(GB.size(),N*10));
  for(int t=0;t<nt;t++){int A=I[t*3],B=I[t*3+1],C=I[t*3+2];if(vs[A*3+2]<=0||vs[B*3+2]<=0||vs[C*3+2]<=0)continue;float a0=(vs[A*3]-ax)*ssn,a1=(vs[A*3+1]-ay)*ssn,b0=(vs[B*3]-ax)*ssn,b1=(vs[B*3+1]-ay)*ssn,e0=(vs[C*3]-ax)*ssn,e1=(vs[C*3+1]-ay)*ssn,az=vs[A*3+2],bz=vs[B*3+2],ez=vs[C*3+2];float ar=(b0-a0)*(e1-a1)-(b1-a1)*(e0-a0);if(fabsf(ar)<1e-9f)continue;
    int X0=max(0,(int)ceilf(min(a0,min(b0,e0))-.5f)),X1=min(w2-1,(int)floorf(max(a0,max(b0,e0))-.5f)),Y0=max(0,(int)ceilf(min(a1,min(b1,e1))-.5f)),Y1=min(h2-1,(int)floorf(max(a1,max(b1,e1))-.5f));if(X0>X1||Y0>Y1)continue;const float*va=V+A*9,*vb=V+B*9,*ve=V+C*9;bool seam=fabsf(va[7]-vb[7])>3||fabsf(va[7]-ve[7])>3;float ia=1/ar;
    for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float px=x+.5f,py=y+.5f,w1=((px-a0)*(e1-a1)-(py-a1)*(e0-a0))*ia,wz=((b0-a0)*(py-a1)-(b1-a1)*(px-a0))*ia,wo=1-w1-wz;if(wo<0||w1<0||wz<0)continue;float iz=wo*az+w1*bz+wz*ez;size_t k=(size_t)y*w2+x;if(iz<=ZB[k])continue;float d=1/iz,p0=wo*az*d,p1=w1*bz*d,p2=wz*ez*d;float Yw=p0*va[1]+p1*vb[1]+p2*ve[1];if(mode==2?Yw>.0f:Yw<0.f)continue;ZB[k]=iz;MB[k]=1;float*g=&GB[k*9];for(int j=0;j<9;j++){int q=j<3?j+3:j<6?j-3:j;g[j]=p0*va[q]+p1*vb[q]+p2*ve[q];}if(seam){float s=(va[7]>0?va[7]:va[7]+6.2831853f)*p0+(vb[7]>0?vb[7]:vb[7]+6.2831853f)*p1+(ve[7]>0?ve[7]:ve[7]+6.2831853f)*p2;g[7]=s>3.14159265f?s-6.2831853f:s;}float l=1/sqrtf(g[0]*g[0]+g[1]*g[1]+g[2]*g[2]+1e-12f);g[0]*=l;g[1]*=l;g[2]*=l;}}
  static vector<float>co1;co1.assign(N*3,0);ispc::whaleskin(co1.data(),GB.data(),(int)N,MB.data(),*c0,*S1,*S2,L,m,sh,U,scale,glow,tm,wave,lit,hue);
  SP.assign((size_t)w*h*4,0);float wn=1.f/(ssn*ssn);vector<float>zz((size_t)w*h,0.f);for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){size_t k=(size_t)y*w2+x;if(MB[k]<0)continue;float*q=&co1[k*3];{uint32_t u[3];memcpy(u,q,12);if((u[0]&0x7f800000u)==0x7f800000u||(u[1]&0x7f800000u)==0x7f800000u||(u[2]&0x7f800000u)==0x7f800000u)q[0]=q[1]=q[2]=0;}float a=fade,r=min(q[0],8.f),g=min(q[1],8.f),b=min(q[2],8.f);if(mode==2){float dp=-GB[k*9+4],e=expf(-dp*deep[3]);r=r*e;g=g*e;b=b*e;a*=cl(.25f+.75f*e,0,1);r+=deep[0]*(1-e);g+=deep[1]*(1-e);b+=deep[2]*(1-e);}size_t j=(size_t)(y/ssn)*w+x/ssn;float*o=&SP[j*4];o[0]+=r*a*wn;o[1]+=g*a*wn;o[2]+=b*a*wn;o[3]+=a*wn;zz[j]=max(zz[j],ZB[k]);}
  const float*s=SP.data();if(co>.4f&&co<30){SQ.resize(SP.size());disc(s,SQ.data(),w,h,co);s=SQ.data();}
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){const float*v=s+((size_t)y*w+x)*4;if(v[3]<=0)continue;float*t=T+((ay+y)*W+ax+x)*3;float k=1-cl(v[3],0,1);t[0]=t[0]*k+v[0];t[1]=t[1]*k+v[1];t[2]=t[2]*k+v[2];float z=zz[(size_t)y*w+x];if(D&&z>0&&v[3]>.4f){float d=1/z;float ux=(ax+x+.5f-c0->cx)/c0->f,uy=(ay+y+.5f-c0->cy)/c0->f;d*=sqrtf(1+ux*ux+uy*uy);if(d<D[(ay+y)*W+ax+x])D[(ay+y)*W+ax+x]=d;}}}
}
#include "birds.inc"
