// solid things that were never in the photograph: jaws of ice, the giant, cracks and lightning
#include "sky.c"
static float *TZ=0,*TC=0;static int tw_=0,th_=0;
// V: x y z r g b per corner. mirror: upside down in the ice (into a half size picture with 3 channels)
void tris(const Scene*s,const float*v,int OW,int OH,int nv,const float*V,int nt,const uint32_t*I,float*out,float*zo,int mirror,float zice,int ch,float k){
  int W=OW*2,H=OH*2;if(tw_<W||th_<H){free(TZ);free(TC);TZ=malloc(4*(size_t)W*H);TC=malloc(12*(size_t)W*H);for(size_t i=0;i<(size_t)W*H;i++)TZ[i]=1e9f;tw_=W;th_=H;}
  float*S=malloc(12*(size_t)nv);int bx0=W,by0=H,bx1=0,by1=0;
  for(int i=0;i<nv;i++){float u[4],*q=S+3*i;const float*p=V+6*i;if(!proj(s,v,W,H,p[0],p[1],mirror?2*zice-p[2]:p[2],u)){q[2]=-1;continue;}q[0]=u[0];q[1]=u[1];q[2]=u[2];bx0=MINF(bx0,(int)MAXF(q[0],-9.f)-2);bx1=MAXF(bx1,(int)MINF(q[0],W+9.f)+3);by0=MINF(by0,(int)MAXF(q[1],-9.f)-2);by1=MAXF(by1,(int)MINF(q[1],H+9.f)+3);}
  bx0=MAXF(bx0,0)&~1;by0=MAXF(by0,0)&~1;bx1=MINF(bx1,W);by1=MINF(by1,H);if(bx0>=bx1||by0>=by1){free(S);return;}
  for(int t=0;t<nt;t++){int a=I[3*t],b=I[3*t+1],c=I[3*t+2];const float*p=S+3*a,*q=S+3*b,*r=S+3*c;if(p[2]<0||q[2]<0||r[2]<0)continue;float ar=(q[0]-p[0])*(r[1]-p[1])-(r[0]-p[0])*(q[1]-p[1]);if(fabsf(ar)<1e-6f)continue;float ia=1.f/ar;
    int xa=MAXF((int)ceilf(MINF(p[0],MINF(q[0],r[0]))-.5f),bx0),xb=MINF((int)floorf(MAXF(p[0],MAXF(q[0],r[0]))-.5f),bx1-1),ya=MAXF((int)ceilf(MINF(p[1],MINF(q[1],r[1]))-.5f),by0),yb=MINF((int)floorf(MAXF(p[1],MAXF(q[1],r[1]))-.5f),by1-1);const float*A=V+6*a+3,*B=V+6*b+3,*D=V+6*c+3;
    for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){float fx=x+.5f,fy=y+.5f,w0=((q[0]-fx)*(r[1]-fy)-(r[0]-fx)*(q[1]-fy))*ia,w1=((r[0]-fx)*(p[1]-fy)-(p[0]-fx)*(r[1]-fy))*ia,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;float z=w0*p[2]+w1*q[2]+w2*r[2];size_t j=(size_t)y*W+x;if(z>=TZ[j])continue;if(!mirror&&zo[(size_t)(y>>1)*OW+(x>>1)]<z)continue;TZ[j]=z;float*C=TC+3*j;for(int h=0;h<3;h++)C[h]=w0*A[h]+w1*B[h]+w2*D[h];}}
  for(int y=by0/2;y<(by1+1)/2&&y<OH;y++)for(int x=bx0/2;x<(bx1+1)/2&&x<OW;x++){float c[3]={0,0,0},zz=1e9f;int n=0;for(int j=0;j<2;j++)for(int i=0;i<2;i++){size_t q=(size_t)(2*y+j)*W+2*x+i;if(TZ[q]<1e8f){n++;zz=MINF(zz,TZ[q]);for(int h=0;h<3;h++)c[h]+=TC[3*q+h];TZ[q]=1e9f;}}if(!n)continue;size_t j=(size_t)y*OW+x;float*o=out+ch*j;
    if(mirror)for(int h=0;h<3;h++)o[h]+=c[h]*.25f*k;else{float a=1.f-n*.25f;for(int h=0;h<3;h++)o[h]=o[h]*a+c[h]*.25f*k;if(n>1)zo[j]=zz;}}
  free(S);}
// glowing lines with a real thickness: x0 y0 z0 x1 y1 z1  r g b  w0 w1 (metres)  bias
void segs(const Scene*s,const float*v,int OW,int OH,int n,const float*S,float*out,const float*zo,int mirror,float zice,int ch,float k,float minw){
  for(int i=0;i<n;i++){const float*q=S+12*i;float a[4],b[4];if(!proj(s,v,OW,OH,q[0],q[1],mirror?2*zice-q[2]:q[2],a)||!proj(s,v,OW,OH,q[3],q[4],mirror?2*zice-q[5]:q[5],b))continue;float wa=q[9]*a[3],wb=q[10]*b[3],fa=1,fb=1;if(wa<minw){fa=wa/minw;wa=minw;}if(wb<minw){fb=wb/minw;wb=minw;}
    float R=MAXF(wa,wb)*2.3f+1,dx=b[0]-a[0],dy=b[1]-a[1],l2=dx*dx+dy*dy+1e-5f;if(l2>4e7f)continue;int xa=MAXF((int)(MINF(a[0],b[0])-R),0),xb=MINF((int)(MAXF(a[0],b[0])+R)+1,OW),ya=MAXF((int)(MINF(a[1],b[1])-R),0),yb=MINF((int)(MAXF(a[1],b[1])+R)+1,OH);
    for(int y=ya;y<yb;y++)for(int x=xa;x<xb;x++){float ex=x+.5f-a[0],ey=y+.5f-a[1],t=(ex*dx+ey*dy)/l2;t=CL01(t);float gx=ex-dx*t,gy=ey-dy*t,w=wa+(wb-wa)*t,d=(gx*gx+gy*gy)/(w*w);if(d>4.6f)continue;size_t j=(size_t)y*OW+x;if(zo&&zo[j]<a[2]+(b[2]-a[2])*t-q[11])continue;float g=(expf(-d*1.7f)-.0004f)*(fa+(fb-fa)*t)*k;float*o=out+ch*j;for(int h=0;h<3;h++)o[h]=MAXF(o[h],o[h]*.6f+q[6+h]*g);}}}
