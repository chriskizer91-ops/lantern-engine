// fireworks: every star is followed along its real path, with its trail, and again upside down in the ice
#include "paint.c"
#define NP 34
static inline float hs(uint32_t a,uint32_t b){return (uh(a*2654435769u^(b*0x9E3779B1u+0x7F4A7C15u))>>8)/16777216.f;}
static inline void path(const float*p,const float*q,float u,float*P){ // where a star is u seconds after it was thrown
  float e=1.f-expf(-p[4]*u),r=p[3]*q[3]*e,w=MAXF(u-p[6],0.f),kf=.9f,fall=p[5]/kf*(w-(1.f-expf(-kf*w))/kf);P[0]=p[0]+q[4]+q[0]*r+p[31]*u*u*.12f;P[1]=p[1]+q[5]+q[1]*r;P[2]=p[2]+q[6]+q[2]*r-fall;}
static void lineseg(float*o,int st,int OW,int OH,const float*a,const float*b,float w,const float*c,const float*zo,float z){
  float R=w*2.f+1.f,x0=a[0],y0=a[1],dx=b[0]-x0,dy=b[1]-y0,l2=dx*dx+dy*dy+1e-4f;float mnx=MINF(x0,b[0])-R,mxx=MAXF(x0,b[0])+R+1,mny=MINF(y0,b[1])-R,mxy=MAXF(y0,b[1])+R+1;if(mxx<0||mxy<0||mnx>OW||mny>OH)return;
  int xa=MAXF((int)mnx,0),xb=MINF((int)mxx,OW),ya=MAXF((int)mny,0),yb=MINF((int)mxy,OH);if((xb-xa)>700||(yb-ya)>700)return;float iw=1.2f/(w*w),il=1.f/l2;
  for(int y=ya;y<yb;y++){float ey=y+.5f-y0;const float*Z=zo?zo+(size_t)y*OW:0;float*L=o+(size_t)y*OW*st;
    for(int x=xa;x<xb;x++){float ex=x+.5f-x0,t=(ex*dx+ey*dy)*il;t=CL01(t);float gx=ex-dx*t,gy=ey-dy*t,d=(gx*gx+gy*gy)*iw;if(d>4.5f)continue;if(Z&&Z[x]<z)continue;float g=1.f/(1.f+d*(1.f+d*(.5f+d*.35f)))-.012f;if(g<0)continue;float*q=L+x*st;q[0]+=c[0]*g;q[1]+=c[1]*g;q[2]+=c[2]*g;}}}
// refl: half-size picture of what the ice sees
void shells(const Scene*s,const float*v,int OW,int OH,float T,int n,const float*S,const float*stars,float*out,const float*zo,float*refl,float zice,float pxs){
  float v2[7];memcpy(v2,v,28);int RW=OW/2,RH=OH/2;
  for(int k=0;k<n;k++){const float*p=S+NP*k;int a=(int)p[28],m=(int)p[29],ns=(int)p[10];float U=p[7],life=p[8],tau=p[9],dt=tau/ns;uint32_t sd=(uint32_t)p[30];int loop=p[27]>0;
    for(int i=0;i<m;i++){const float*q=stars+10*(a+i);float L=life*(.86f+.28f*q[9]),u=U-q[7];uint32_t id=sd*4099u+i;if(u<=0)continue;
      if(loop){float born=floorf(u/L)*L+q[7];if(born>p[27])continue;u=fmodf(u,L);id+=(uint32_t)(born*37.f)*131u;}
      if(u>L+tau*.6f)continue;
      float age=u/L,f=age<1?powf(1.f-age,p[20]):0.f;f*=MINF(u/.035f,1.f);
      float fl=1.f;if(p[21]<1.f&&age>p[21]){float h=hs(id,(uint32_t)(T*22.f+q[8]*7.f));fl=1.f+(((h>.72f)?2.6f:.12f)-1.f)*p[22];}
      float P1[3],P0[3],A[4],B[4],Am[4],Bm[4];path(p,q,u,P1);int okA=proj(s,v,OW,OH,P1[0],P1[1],P1[2],A);int rf=refl&&p[26]>0;float dw=1.f;int okM=0;if(rf)okM=proj(s,v2,RW,RH,P1[0],P1[1],2*zice-P1[2],Am);
      if(rf&&p[25]>0){float O[4];if(proj(s,v,OW,OH,P1[0],P1[1],P1[2]-p[25],O)){int ox=(int)O[0],oy=(int)O[1];if(ox>=0&&oy>=0&&ox<OW&&oy<OH&&zo[(size_t)oy*OW+ox]<O[2])okM=0;}}
      for(int j=0;j<ns;j++){float u1=u-(j+1)*dt;if(u1<0)u1=0;float um=u-(j+.5f)*dt;if(um<0)break;path(p,q,u1,P0);int okB=proj(s,v,OW,OH,P0[0],P0[1],P0[2],B);int okN=rf&&proj(s,v2,RW,RH,P0[0],P0[1],2*zice-P0[2],Bm);
        float x=(float)j/ns,g=(1.f-x);g=g*sqrtf(g);float fj=f;if(age>=1.f){fj=0;}else if(j)fj=.35f*f+.65f*powf(MAXF(1.f-um/L,0.f),p[20]);if(age>=1.f&&j)fj=.5f*powf(MAXF(1.f-um/L,0.f),p[20]);
        if(p[23]>0&&j){float h=hs(id*7u+(uint32_t)(um*46.f),(uint32_t)(T*20.f)+j*0u);g*=1.f+p[23]*((h>.80f?3.4f:.25f)-1.f);}
        float cm=sst(p[19]-.12f,p[19]+.12f,um),wh=p[24]*expf(-um*5.f)+(j==0?p[24]*.25f:0.f),c[3];float coo=x*p[32];for(int h=0;h<3;h++)c[h]=p[13+h]+(p[16+h]-p[13+h])*cm;c[1]*=1.f-.45f*coo;c[2]*=1.f-.75f*coo;float mx=MAXF(c[0],MAXF(c[1],c[2]));for(int h=0;h<3;h++)c[h]=(c[h]+(mx*(h==2?.72f:h==1?.9f:1.f)-c[h])*MINF(wh,.95f))*p[12]*fj*g*fl;
        float w=p[11]*pxs*(1.f-.45f*x);
        if(okA&&okB&&c[0]+c[1]+c[2]>.004f)lineseg(out,4,OW,OH,A,B,w,c,zo,A[2]);
        if(okM&&okN){float e[3]={c[0]*p[26],c[1]*p[26],c[2]*p[26]};if(e[0]+e[1]+e[2]>.004f)lineseg(refl,3,RW,RH,Am,Bm,w*.75f,e,0,0);}
        memcpy(A,B,16);memcpy(Am,Bm,16);okA=okB;okM=okM&&okN;if(u1<=0)break;}}}}
// big soft things at quarter size: smoke that takes the colour of the fire near it, and glows. L: rgb + how much still shows through
void soft(const Scene*s,const float*v,int W,int H,float t,int n,const float*S /*x y z r  R G B a  kind mirror rot seed*/,float*L,const float*zo,float zice){
  for(int k=0;k<n;k++){const float*q=S+12*k;float u[4],z=q[9]>.5f?2*zice-q[2]:q[2];if(!proj(s,v,W,H,q[0],q[1],z,u))continue;float r=q[3]*u[3];if(r<.5f)r=.5f;int xa=MAXF((int)(u[0]-r),0),xb=MINF((int)(u[0]+r+1),W),ya=MAXF((int)(u[1]-r),0),yb=MINF((int)(u[1]+r+1),H);float c=cosf(q[10]),sn=sinf(q[10]);
    for(int y=ya;y<yb;y++)for(int x=xa;x<xb;x++){float a=(x+.5f-u[0])/r,b=(y+.5f-u[1])/r,d2=a*a+b*b;if(d2>=1)continue;size_t j=(size_t)y*W+x;if(zo&&zo[j]<u[2])continue;float*o=L+4*j;
      if(q[8]<.5f){float g=expf(-d2*4.6f)-.01005f;o[0]+=q[4]*g;o[1]+=q[5]*g;o[2]+=q[6]*g;}
      else{float X=a*c+b*sn,Y=-a*sn+b*c;float n1=fbm(X*1.5f+q[11]*7.f+t*.03f,Y*1.5f+q[11]*3.f-t*.05f),e=1.f-d2;float d=e*e*sst(.30f,.74f,n1+e*.18f)*q[7];if(d<=0)continue;for(int h=0;h<3;h++)o[h]=o[h]*(1.f-d)+q[4+h]*d;o[3]*=1.f-d;}}}}
// the ice gives back what it sees, brighter at a glance
void addice(int W,int H,float*out,const float*m,const float*R /*H*W*3*/,float k){for(size_t i=0;i<(size_t)W*H;i++)if(m[i]>.002f){float a=m[i]*k;out[4*i]+=R[3*i]*a;out[4*i+1]+=R[3*i+1]*a;out[4*i+2]+=R[3*i+2]*a;}}
void over(int W,int H,float*out,const float*L){for(size_t i=0;i<(size_t)W*H;i++){float a=L[4*i+3];out[4*i]=out[4*i]*a+L[4*i];out[4*i+1]=out[4*i+1]*a+L[4*i+1];out[4*i+2]=out[4*i+2]*a+L[4*i+2];}}
