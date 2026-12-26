/* the rose window, pixel by pixel.  the glass and stone are drawn once (window.py, bake) on a sheet that is
   regular in angle and in the logarithm of the distance from the middle, so near and far are equally sharp */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
typedef float v4 __attribute__((vector_size(16)));
#define V(a) ((v4){(a),(a),(a),(a)})
static inline float ss(float a,float b,float x){float t=CL((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline float rnd(uint32_t x){return (hsh(x)&0xffffff)/16777216.f;}
static inline float dot3(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline float qexp(float x){union{float f;int32_t i;}u;if(x<-60)return 0;x*=1.4426950409f;float k=floorf(x),f=x-k;u.i=((int)k+127)<<23;return u.f*(1.f+f*(.6951786f+f*(.2261697f+f*.0790219f)));}
static inline float at2(float y,float x){float a=fabsf(x),b=fabsf(y),m=fmaxf(a,b)+1e-20f,q=fminf(a,b)/m,z=q*q,t=q*(.9998660f+z*(-.3302995f+z*(.1801410f+z*(-.0851330f+z*.0208351f))));if(b>a)t=1.57079633f-t;if(x<0)t=3.14159265f-t;return y<0?-t:t;}
void threads(int n){omp_set_num_threads(n);}
/* ── sheets: 0 glass (thickness, bubbles, scratches, grime)  1 stone (slope x, slope y, tone, pits), each with smaller and smaller copies */
static v4*TX[2][11];static int TN[2];
void sheet(int k,const float*a,int n){int l=0;TN[k]=n;free(TX[k][0]);v4*p=aligned_alloc(64,(size_t)n*n*16*2);TX[k][0]=p;memcpy(p,a,(size_t)n*n*16);
    for(int m=n;m>1&&l<10;m/=2,l++){v4*q=p+(size_t)m*m;TX[k][l+1]=q;for(int y=0;y<m/2;y++)for(int x=0;x<m/2;x++)q[y*(m/2)+x]=(p[2*y*m+2*x]+p[2*y*m+2*x+1]+p[(2*y+1)*m+2*x]+p[(2*y+1)*m+2*x+1])*V(.25f);p=q;}}
static inline v4 tap(int k,int l,float x,float y){int n=TN[k]>>l,m=n-1;x=x*n-.5f;y=y*n-.5f;float a=floorf(x),b=floorf(y),u=x-a,v=y-b;int i=(int)a&m,j=(int)b&m,I=(i+1)&m,J=(j+1)&m;const v4*p=TX[k][l];return (p[j*n+i]*V(1-u)+p[j*n+I]*V(u))*V(1-v)+(p[J*n+i]*V(1-u)+p[J*n+I]*V(u))*V(v);}
static inline v4 tex(int k,float x,float y,float fp){float l=CL(log2f(fp*TN[k]+1e-9f),0,8.99f);int a=(int)l;float u=l-a;v4 r=tap(k,a,x,y);return u>.02f?r*V(1-u)+tap(k,a+1,x,y)*V(u):r;}
/* old stone all the way through: a cube of slopes and tones, so walls and edges have the same grain as faces */
#define RN 64
static v4*RK;
void rock(const float*a){free(RK);RK=aligned_alloc(64,RN*RN*RN*16);memcpy(RK,a,RN*RN*RN*16);}
static inline v4 rk(float x,float y,float z){float a=floorf(x),b=floorf(y),c=floorf(z),u=x-a,v=y-b,w=z-c;int m=RN-1,i=(int)a&m,j=(int)b&m,k=(int)c&m,I=(i+1)&m,J=(j+1)&m,K=(k+1)&m;
#define R_(i,j,k) RK[((k)*RN+(j))*RN+(i)]
    return ((R_(i,j,k)*V(1-u)+R_(I,j,k)*V(u))*V(1-v)+(R_(i,J,k)*V(1-u)+R_(I,J,k)*V(u))*V(v))*V(1-w)+((R_(i,j,K)*V(1-u)+R_(I,j,K)*V(u))*V(1-v)+(R_(i,J,K)*V(1-u)+R_(I,J,K)*V(u))*V(v))*V(w);}
/* four sizes of grain; those too fine to be seen fade out */
static inline v4 rocky(float x,float y,float z,float fp){v4 s=V(0);float f=620,a=.60f;for(int i=0;i<3;i++){float w=1-ss(.35f,1.2f,fp*f);if(w<=0)break;s+=rk(x*f+i*17.3f,y*f+i*5.1f,z*f)*V(a*w);f*=3.1f;a*=.80f;}return s;}
/* ── the drawing of the window */
typedef int16_t s4 __attribute__((vector_size(8)));
#define DLV 5
#define DQ 4
static float*DS;static s4*DF[DLV];static uint32_t*DI[DLV];static int NR,NP;static float L0,ST;   /* DS: distance to stone, a quarter as fine (it is smooth); DF: lead, paint, paint seen from afar, and ever smaller copies; DI: which piece */
void drawing(const float*ds,const float*f,const uint32_t*id,int nr,int np,float l0,float st){NR=nr;NP=np;L0=l0;ST=st;int h=nr/DQ,w=np/DQ;free(DS);DS=aligned_alloc(64,((size_t)h*w*4+127)&~63);for(int y=0;y<h;y++)for(int x=0;x<w;x++){float a=0;for(int j=0;j<DQ;j++)for(int i=0;i<DQ;i++)a+=ds[((size_t)y*DQ+j)*np+x*DQ+i];DS[(size_t)y*w+x]=a/(DQ*DQ);}
    for(int l=0;l<DLV;l++){int k=1<<l;h=nr/k,w=np/k;free(DF[l]);free(DI[l]);DF[l]=aligned_alloc(64,((size_t)h*w*8+127)&~63);DI[l]=aligned_alloc(64,((size_t)h*w*4+127)&~63);
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){float a[3]={0,0,0};for(int j=0;j<k;j++)for(int i=0;i<k;i++){const float*p=f+3*((size_t)(y*k+j)*np+x*k+i);a[0]+=fminf(p[0],.09f);a[1]+=p[1];a[2]+=p[2];}float q=1.f/(k*k);DF[l][(size_t)y*w+x]=(s4){a[0]*q*320000,a[1]*q*32000,a[2]*q*32000,0};DI[l][(size_t)y*w+x]=id[(size_t)(y*k+k/2)*np+x*k+k/2];}}}
#define SEC .5235987756f
static inline float fold(float p,int*pt,int*sd){float k=p/SEC+.5f,b=floorf(k);float a=p-b*SEC;*pt=((int)b%12+12)%12;*sd=a<0;return fabsf(a);}
static inline float foldq(float p){float k=p/SEC+.5f;return fabsf(p-floorf(k)*SEC);}
static inline float dq(float y,float x){int w=NP/DQ;x=fabsf(x);if(x>w)x=2*w-x;x-=.5f;x=x<0?0:x>w-1.01f?w-1.01f:x;float t=NR/DQ-1.01f;y=y<0?0:y>t?t:y;int i=(int)x,j=(int)y;float u=x-i,v=y-j;const float*p=DS+(size_t)j*w+i;return (p[0]*(1-u)+p[1]*u)*(1-v)+(p[w]*(1-u)+p[w+1]*u)*v;}
static inline float dsat(float lr,float ph){return dq((lr-L0)/(DQ*ST)-.5f,foldq(ph)/(DQ*ST));}
#define F4(a) __builtin_convertvector(a,v4)
static inline v4 dfat(int l,float lr,float pf){float s=1/(ST*(1<<l));int w=NP>>l;float y=CL((lr-L0)*s-.5f,0,(NR>>l)-1.01f),x=CL(pf*s-.5f,0,w-1.01f);int i=(int)x,j=(int)y;float u=x-i,v=y-j;const s4*p=DF[l]+(size_t)j*w+i;return ((F4(p[0])*V(1-u)+F4(p[1])*V(u))*V(1-v)+(F4(p[w])*V(1-u)+F4(p[w+1])*V(u))*V(v))*(v4){1/320000.f,1/32000.f,1/32000.f,0};}
static inline uint32_t diat(int l,float lr,float pf){float s=1/(ST*(1<<l));int w=NP>>l,y=(int)CL((lr-L0)*s,0,(NR>>l)-1),x=(int)CL(pf*s,0,w-1);return DI[l][(size_t)y*w+x];}
/* ── what the sun sends through: a small picture of the whole window, and smaller copies of it for soft light far away */
#define MN 768
#define MR 1.14f
static v4*EM[8];static uint8_t*MK;static float*MT;
void mapof(const uint8_t*key,const float*tint){free(MK);free(MT);MK=malloc(MN*MN);MT=malloc(MN*MN*12);memcpy(MK,key,MN*MN);memcpy(MT,tint,MN*MN*12);if(!EM[0])for(int l=0;l<8;l++)EM[l]=aligned_alloc(64,((size_t)(MN>>l)*(MN>>l)*16+63)&~63);}
void through(const float*lev,const float*sun){
#pragma omp parallel for schedule(static)
    for(int i=0;i<MN*MN;i++){float k=lev[MK[i]];EM[0][i]=(v4){MT[3*i]*k*sun[0],MT[3*i+1]*k*sun[1],MT[3*i+2]*k*sun[2],0};}
    for(int l=1;l<8;l++){int n=MN>>l,m=n*2;const v4*p=EM[l-1];for(int y=0;y<n;y++)for(int x=0;x<n;x++)EM[l][y*n+x]=(p[2*y*m+2*x]+p[2*y*m+2*x+1]+p[(2*y+1)*m+2*x]+p[(2*y+1)*m+2*x+1])*V(.25f);}}
static inline v4 emt(int l,float X,float Y){int n=MN>>l;float x=(X/MR+1)*.5f*n-.5f,y=(1-Y/MR)*.5f*n-.5f;if(x<=-1||y<=-1||x>=n||y>=n)return V(0);float a=floorf(x),b=floorf(y),u=x-a,v=y-b;int i=(int)a,j=(int)b;const v4*p=EM[l];v4 z=V(0);
#define G(i,j) (((i)<0||(j)<0||(i)>=n||(j)>=n)?z:p[(j)*n+(i)])
    return (G(i,j)*V(1-u)+G(i+1,j)*V(u))*V(1-v)+(G(i,j+1)*V(1-u)+G(i+1,j+1)*V(u))*V(v);}
/* light arriving after a soft edge of width w (world units) */
static inline v4 em(float X,float Y,float w){float l=CL(log2f(w*MN/(2*MR)+1e-6f),0,5.99f);int a=(int)l;float u=l-a;return emt(a,X,Y)*V(1-u)+emt(a+1,X,Y)*V(u);}
/* ── shafts.  sunlight is parallel, so everything a look into the haze can meet lies on one line of the window that starts where the sun seems to stand.
   P[angle][distance] adds the light up along those lines */
#define PA 1536
#define PR 420
static v4*PM;static float Ex,Ey,A0,AS,DR;
void shafts(float ex,float ey,float soft){if(!PM)PM=aligned_alloc(64,(size_t)PA*PR*16);Ex=ex;Ey=ey;float q=sqrtf(ex*ex+ey*ey),h=q>MR*1.002f?asinf(MR/q)+.10f:3.14159265f;if(h>3.14159265f)h=3.14159265f;float mid=q>1e-4f?atan2f(-ey,-ex):0;A0=mid-h;AS=PA/(2*h);DR=(q+MR)/(PR-1);
    static v4*Q;if(!Q)Q=aligned_alloc(64,(size_t)PA*PR*16);
#pragma omp parallel for schedule(static)
    for(int a=0;a<PA;a++){float t=A0+(a+.5f)/AS,c=cosf(t),s=sinf(t);v4 S=V(0);Q[(size_t)a*PR]=S;for(int r=1;r<PR;r++){float d=(r-.5f)*DR;S+=em(ex+c*d,ey+s*d,.004f+soft*d)*V(DR);Q[(size_t)a*PR+r]=S;}}
    int w=(int)(soft*.8f*AS);if(w<1){memcpy(PM,Q,(size_t)PA*PR*16);return;}int full=h>3.14f;if(w>40)w=40;
    /* the sun is not a point */
    v4*S=malloc(16*PR);memset(S,0,16*PR);int n=2*w+1;
#define AT(a) (full?(((a)%PA+PA)%PA):CL(a,0,PA-1))
    for(int a=-w;a<=w;a++)for(int r=0;r<PR;r++)S[r]+=Q[(size_t)AT(a)*PR+r];
    for(int a=0;a<PA;a++){const v4*in=Q+(size_t)AT(a+w+1)*PR,*ou=Q+(size_t)AT(a-w)*PR;v4*o=PM+(size_t)a*PR;v4 k=V(1.f/n);for(int r=0;r<PR;r++){o[r]=S[r]*k;S[r]+=in[r]-ou[r];}}free(S);}
/* mean light on the line from the sun's place to (X,Y) */
static inline v4 along(float X,float Y){float x=X-Ex,y=Y-Ey,d=sqrtf(x*x+y*y)+1e-5f,t=(at2(y,x)-A0)*(1/6.2831853f);t-=floorf(t);float a=t*6.2831853f*AS-.5f,r=d/DR;int full=AS*6.2831853f<PA+1;if(!full&&(a<0||a>PA-1.01f))return V(0);
    if(r>PR-1.01f)r=PR-1.01f;int i=(int)floorf(a),j=(int)r;float u=a-i,v=r-j;int i1=i+1;if(full){i=(i+PA)%PA;i1%=PA;}else{i=CL(i,0,PA-1);i1=CL(i1,0,PA-1);}const v4*p=PM+(size_t)i*PR+j,*q=PM+(size_t)i1*PR+j;return ((p[0]*V(1-v)+p[1]*V(v))*V(1-u)+(q[0]*V(1-v)+q[1]*V(v))*V(u))*V(fminf(powf(d*2.2f,.38f),2.2f)/d);}
/* ── the piers of the nave: they stand upright, so what a look meets depends only on its direction seen from above */
#define PZ 8192
typedef struct{float d,nx,nz;int id;}Hit;static Hit HT[PZ];
static void piers(const float*C,int n,const float*c){
    for(int i=0;i<PZ;i++){float a=(i+.5f)/PZ*6.2831853f-3.14159265f,x=sinf(a),z=-cosf(a);Hit h={1e9f,0,0,0};for(int k=0;k<n;k++){float ox=C[0]-c[3*k],oz=C[2]-c[3*k+1],R=c[3*k+2],b=ox*x+oz*z,q=ox*ox+oz*oz-R*R,D=b*b-q;if(D<=0)continue;float t=-b-sqrtf(D);if(t>.02f&&t<h.d){h.d=t;h.nx=(ox+x*t)/R;h.nz=(oz+z*t)/R;h.id=k+1;}}HT[i]=h;}}
/* the outline of the stone: how far it reaches over the opening at height z (0 at the glass, 1 at the front), and how steep it is there */
static inline float prof(float z){float a=ss(.40f,.98f,z);float b=CL((z-.40f)/.22f,0,1);b=16*b*b*(1-b)*(1-b);return .0012f+.0035f*z+.0125f*a*a+.0022f*b;}
/* everything that changes from picture to picture, in the order window.py sends it */
typedef struct{float C[3],R[9],f,u,cx,cy;float sun[3];float slope[2];float haze,hazeblue[3];float floor,depth;float night[3];float spot,T;float mean[3];float all;float dust;float glint;}Cam;
/* one surface point -> light, in rgb */
void paint(float*O,int W,int H,const Cam*c,const float*lev,const float*col,const float*lc,int np,const float*pc,const float*smoke,int sw,int sh){
    const float*C=c->C,*R=c->R;piers(C,np,pc);float iu=1/(c->u*c->f);v4 sun={c->sun[0],c->sun[1],c->sun[2],0},night={c->night[0],c->night[1],c->night[2],0},mean={c->mean[0],c->mean[1],c->mean[2],0};
    float dn=1/sqrtf(1+c->slope[0]*c->slope[0]+c->slope[1]*c->slope[1]);float D[3]={c->slope[0]*dn,c->slope[1]*dn,dn};   /* where the sunlight travels */
    v4 gl_=em(Ex,Ey,.045f);float gw=.3f*gl_[0]+.55f*gl_[1]+.15f*gl_[2];gl_=gl_*V(.45f)+sun*V(.55f*gw);    /* the sun itself, seen through whatever pane it stands behind */
#pragma omp parallel for schedule(dynamic,8)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        float a=(x+.5f-c->cx)*iu,b=-(y+.5f-c->cy)*iu,d[3];for(int k=0;k<3;k++)d[k]=R[k]*a+R[3+k]*b+R[6+k];float il=1/sqrtf(dot3(d,d));d[0]*=il;d[1]*=il;d[2]*=il;
        float tw=d[2]<-1e-4f?C[2]/-d[2]:1e6f,tf=d[1]<-1e-5f?(C[1]-c->floor)/-d[1]:1e6f,hl=sqrtf(d[0]*d[0]+d[2]*d[2]);const Hit*h=HT+(int)CL((at2(d[0],-d[2])/6.2831853f+.5f)*PZ,0,PZ-1);float tp=h->id?h->d/hl:1e6f;
        float t=fminf(tw,fminf(tf,tp));if(t>30)t=30;float P[3]={C[0]+d[0]*t,C[1]+d[1]*t,C[2]+d[2]*t},fp=t*iu;v4 L=V(0);
        float cs=-(d[0]*D[0]+d[1]*D[1]+d[2]*D[2]);                  /* 1 when we look straight at the sun */
        float QX=P[0]-c->slope[0]*P[2],QY=P[1]-c->slope[1]*P[2];     /* the place in the window this point gets its sun from */
        if(t==tw){float r2=P[0]*P[0]+P[1]*P[1],r=sqrtf(r2)+1e-6f;
            if(r<1.285f){ /* ── the window */
                float lr=logf(r),ph=at2(P[0],P[1]),ir=1/r;       /* angle from the top, clockwise, as on a clock */
                float nf=fp*ir/fmaxf(-d[2],.25f),sx=d[0]/-d[2],sy=d[1]/-d[2],ex=P[0]*ir,ey=P[1]*ir;   /* e: outwards */
                float dl=(sx*ex+sy*ey),dp=(sx*ey-sy*ex);               /* how the look slides over the sheet for each step towards us */
                float dep=c->depth,g0=dsat(lr,ph),reach=dep*(fabsf(dl)+fabsf(dp));float cov=0,hz=0,best=-9;float hl_=lr,hp=ph;
                if(r>1.10f){cov=1;hz=1;}
                else if(g0>-reach-nf*2){float pm=-9,qm=-9,pz=1,z=1,sl_=dep*sqrtf(dl*dl+dp*dp),slide=1/(sl_+.062f),low=1/(sl_+.0045f),mn=CL(nf*slide*4,.045f,.45f);int hit=0;
float k_=1/(DQ*ST),y0_=(lr-L0)*k_-.5f,x0_=(ph-floorf(ph/SEC+.5f)*SEC)*k_,dy_=dl*dep*k_,dx_=dp*dep*k_;
#define ST_(z) (dq(y0_-dy_*(z),x0_-dx_*(z))-prof(z))
                    for(int i=0;i<34;i++){float m=ST_(z);
                        if(pm>qm&&pm>=m&&pm>-mn*1.5f/slide){float bz=pz,bm=pm;for(float e=mn*.6f;e>mn*.03f;e*=.5f)for(int k=-1;k<2;k+=2){float q=CL(bz+k*e,0,1),mq=ST_(q);if(mq>bm){bm=mq;bz=q;break;}}if(bm>best){best=bm;if(!hit)hz=bz;}if(bm>0)hit=1;}   /* a look that only just touches an edge */
                        if(!hit){if(m>best)hz=z;if(m>0){hit=1;if(i){float a_=pz,ma=pm,b_=z,mb=m;for(int e=0;e<2;e++){float q=a_+(b_-a_)*CL(ma/(ma-mb),.1f,.9f),mq=ST_(q);if(mq>0){b_=q;mb=mq;}else{a_=q;ma=mq;}}hz=a_+(b_-a_)*CL(ma/(ma-mb),0,1);}}}
                        if(m>best)best=m;if(best>nf*.5f||z<=0)break;qm=pm;pm=m;pz=z;z-=m<0?fmaxf(-m*(z<=.40f?low:slide)*.95f,mn):mn;if(z<0)z=0;}
                    cov=CL(.5f+best/nf,0,1);hl_=lr-dl*dep*hz;hp=ph-dp*dep*hz;}
                v4 G_=V(0),S_=V(0);int pt,sd,lv=(int)CL(log2f(nf/ST+1e-6f)+.3f,0,DLV-1);
                if(cov<1){ /* glass */
                    float pf=fold(ph,&pt,&sd);v4 F=dfat(lv,lr,pf);uint32_t id=diat(lv,lr,pf);int cl=id&15,ring=(id>>4)&15,key=ring*12+pt;if(ring==15){key=108;pt=0;}uint32_t hs=hsh((id>>8)*2654435761u+key*977+sd*31);float h1=(hs&1023)/1023.f,h2=((hs>>10)&1023)/1023.f,h3=((hs>>20)&1023)/1023.f;
                    float sc=1.f/(.16f*sqrtf(r)+.02f)*.42f,ca=cosf(h1*6.2831853f),sa=sinf(h1*6.2831853f),ux=(P[0]*ca+P[1]*sa)*sc+h2,uy=(P[1]*ca-P[0]*sa)*sc+h3;v4 X=tex(0,ux,uy,fp*sc);
                    float th=X[0],bub=X[1],scr=X[2],gri=X[3];
                    /* the sun finds the pane: light runs over it from the sun's side while the note rises, and leaves the same way */
                    float v=lev[key],cd=lc[2*key]-P[0],ce=lc[2*key+1]-P[1],sz=.13f*r+.01f,gx=lc[2*key]-Ex,gy=lc[2*key+1]-Ey,gl=1/sqrtf(gx*gx+gy*gy+1e-5f);float side=CL((cd*gx+ce*gy)*gl/sz*.5f+.5f+.10f*th,0,1);   /* 1 near the sun */
                    float lit=v*ss(0,.55f,v*2.2f-1.15f*(1-side)+.0f);lit=v*(.25f+.75f*lit/fmaxf(v,1e-4f));
                    /* stone outside throws its shadow on the glass */
                    float shx=-(c->slope[0]),shy=-(c->slope[1]);float sdl=(shx*ex+shy*ey)*.040f,sdp=(shx*ey-shy*ex)*.040f;float sh=dsat(lr+sdl,ph+sdp);float shade=1-.72f*ss(-.004f,.006f,sh);
                    float hot=.66f+c->spot*qexp(-(1-cs)*22)+.55f*qexp(-(1-cs)*3.0f);
                    const float*lg=col+(key*5+(cl>4?4:cl))*3;float k=(.95f+.75f*(h2-.4f)*(h2>.2f))*(1+.34f*th);
                    float li=lit*hot*shade*(1+.22f*th)*(.72f+.56f*h3);
                    float edge=ss(0,.016f,F[0]),paintd=F[1]*ss(.016f,.004f,nf)+F[2]*(1-ss(.016f,.004f,nf));
                    float keep=(1-.90f*paintd)*(.42f+.58f*edge)*(1-.45f*gri)*(1+bub);
                    v4 tr={qexp(lg[0]*k+.30f*(h1-.5f)),qexp(lg[1]*k-.22f*(h1-.5f)),qexp(lg[2]*k+.4f*(h3-.5f)),0};float tl=.25f*tr[0]+.55f*tr[1]+.2f*tr[2];v4 dim=tr*V(.42f)+V(.58f*tl+.012f);
                    G_=(tr*sun*V(li)+dim*night*V(1.6f*(1+.4f*th)))*V(keep);
                    G_+=(sun*V(li*.10f+c->glint*qexp(-(1-cs)*14)*.30f)+night*V(.8f))*V(scr*scr*(.5f+paintd));
                    /* lead: a soft dark rounded strip that borrows a little colour from the glass beside it */
                    float lw=.0031f+.0008f*h3,le=CL((F[0]+lw)/nf+.5f,0,1)-CL((F[0]-lw)/nf+.5f,0,1);le=CL(le,0,1);
                    if(le>0){float q=CL(F[0]/lw,0,1);v4 ld=night*V(.16f+.30f*(1-q)*(1-q))+(v4){tr[0],tr[1],tr[2],0}*sun*V(li*.05f*q*q);G_=G_*V(1-le)+ld*V(le);}
                }
                if(cov>0){ /* stone */
                    float pf=fold(hp,&pt,&sd);uint32_t id=diat(lv,hl_,pf);int ring=(id>>4)&15,key=ring==15?108:ring*12+pt;float e=.0020f,g=dsat(hl_,hp),gl=(dsat(hl_+e,hp)-g)/e,gp=(dsat(hl_,hp+e)-g)/e;
                    float pr=(prof(fminf(hz+.03f,1))-prof(hz-.03f))/(hz>.97f?.045f:.06f);float top=ss(.0f,.004f,g-prof(1));if(hz<.985f)top=0;
                    float n[3]={-(gl*ex+gp*ey),-(gl*ey-gp*ex),pr/dep+top*30+.05f};float q=1/sqrtf(dot3(n,n)+1e-9f);n[0]*=q;n[1]*=q;n[2]*=q;
                    float X_=P[0]-sx*dep*hz*r,Y_=P[1]-sy*dep*hz*r;v4 Q=rocky(X_,Y_,hz*dep*r,fp);for(int k=0;k<3;k++)n[k]+=Q[k]*.42f;q=1/sqrtf(dot3(n,n));n[0]*=q;n[1]*=q;n[2]*=q;
                    float jw=0;if(r>1.10f){float k=(r-1.10f)/.0475f,b_=floorf(k),u_=(k-b_)*2-1,w_=b_==1?.45f:1,tl_=u_*.95f*w_;float bl=ss(.4f,.08f,fp/.0475f);n[0]=ex*tl_*bl+Q[0]*.2f;n[1]=ey*tl_*bl+Q[1]*.2f;n[2]=.75f;q=1/sqrtf(dot3(n,n));n[0]*=q;n[1]*=q;n[2]*=q;jw=ss(.80f,1.f,fabsf(u_))*bl*.75f;hz=.55f;key=84+pt;}
                    v4 F=dfat(lv,hl_,pf);float jo=CL((F[0]+.0010f)/nf+.5f,0,1)-CL((F[0]-.0010f)/nf+.5f,0,1);
                    float al=.34f*(1+.50f*CL(Q[3],-1.4f,1.4f))*(1-.6f*CL(jo,0,1))*(1-jw);float up=ss(.15f,.8f,n[1]);al*=1+.45f*up;     /* dust lies on everything that looks up */
                    v4 alb={al,al*.93f,al*.83f,0};const float*kc=lc+218+3*key;float kl=.3f*kc[0]+.55f*kc[1]+.15f*kc[2];v4 pane={kc[0]*.72f+kl*.28f,kc[1]*.72f+kl*.27f,kc[2]*.72f+kl*.24f,0};
                    float side=ss(1.0f,.15f,n[2]),fall=qexp(-hz*1.5f),dir=fmaxf(-(n[0]*D[0]+n[1]*D[1]+n[2]*D[2]*.2f),0);
                    v4 sp=pane*V(side*fall*.36f+dir*fall*1.0f+.012f);if(r>1.10f)sp=pane*V(.16f*fmaxf(-(n[0]*ex+n[1]*ey)+.12f,0)*qexp(-(r-1.10f)*7));
                    v4 am=night*V(.55f+.45f*n[1]+.30f*n[2])+mean*V(.055f*(n[2]*.6f+.4f-.4f*n[1]));
                    S_=alb*(sp+am*V(.45f+.55f*ss(0,.8f,hz)));}
                L=G_*V(1-cov)+S_*V(cov);
                if(r>1.24f){float w=ss(1.24f,1.285f,r);L=L*V(1-w)+V(0)*V(w);}   /* handed over to the wall below */
            }
            if(r>1.24f){ /* ── the wall around it, in big blocks; far below the window a gallery of small arches, to show how large it all is */
                float w=ss(1.24f,1.285f,r),ir_=1/r;float X_=P[0],Y_=P[1];float cy=.046f,rw=floorf(Y_/cy),off=rnd((int)rw*131+7),cw=.092f+.035f*rnd((int)rw*17+3),bx=X_/cw+off,ib=floorf(bx);uint32_t hb=hsh((int)rw*7919+(int)ib*104729);float ed=fminf(fminf(Y_-rw*cy,(rw+1)*cy-Y_),fminf(bx-ib,1-(bx-ib))*cw),j=1-ss(.0f,.0014f+fp,ed-.0003f);
                v4 Q=tex(1,X_*.8f+(hb&7)*.012f,Y_*.8f,fp*.8f);float n[3]={Q[0]*.4f,Q[1]*.4f+.12f*((hb>>12&15)/15.f-.5f),1};
                float al=.27f*(1+.38f*Q[2]+.16f*((hb>>16&255)/255.f-.5f))*(1-.5f*Q[3]);float ga=0;
                {float y0=c->floor+.075f,y1=c->floor+.205f,pw=.052f;float k=X_/pw,q=fabsf(k-floorf(k)-.5f)*pw;float yy=Y_;float dd=yy<y1-.028f?fmaxf(q-.0175f,y0-yy):hypotf(q+.010f,yy-(y1-.028f))-.0275f;ga=CL(.5f-dd/fp,0,1);float rim=qexp(-CL(dd,0,1)*460);n[1]+=rim*.8f*(yy>y1-.03f?1:0);al*=1-.35f*qexp(-fabsf(dd-.007f)*900);}
                v4 alb={al,al*.93f,al*.84f,0};float up=.5f-.5f*n[1]*.6f;float gd=qexp(-fmaxf(P[1]-c->floor,0)*.9f);float ne=qexp(-(r-1.28f)*2.2f);v4 am=night*V((.30f+.20f*n[1])*(.35f+.65f*ne))+mean*V(up*.42f*gd+.16f*ne*(1-.8f*n[1]*P[1]*ir_));v4 M=alb*am*V(1-.17f*j)*V(1-.93f*ga);L+=M*V(w);}
        }else if(t==tf){ /* ── the floor: worn, polished flagstones laid cornerwise */
            float X_=P[0]*.7071f+P[2]*.7071f,Z_=P[2]*.7071f-P[0]*.7071f,cw=.115f,u=X_/cw,v=Z_/cw,iu_=floorf(u),iv=floorf(v);uint32_t hb=hsh((int)iu_*7919+(int)iv*104729+11);float fl=fp/fmaxf(-d[1],.02f),fm=sqrtf(fp*fl);float ed=fminf(fminf(u-iu_,1-(u-iu_)),fminf(v-iv,1-(v-iv)))*cw;float w=.0013f,j=CL((ed+w)/fm+.5f,0,1)-CL((ed-w)/fm+.5f,0,1);
            v4 Q=tex(1,P[0]*.9f+(hb&15)*.07f,P[2]*.9f+((hb>>4)&15)*.05f,fm*.9f);float dk=((int)iu_+(int)iv)&1?.80f:1.12f;float fade=ss(.3f,.05f,fm/cw);dk=dk*fade+.96f*(1-fade);float al=.22f*dk*(1+.30f*Q[2]+.35f*((hb>>8&255)/255.f-.5f)*fade)*(1-.22f*Q[3])*(1-.7f*j);
            v4 alb={al,al*.94f,al*.86f,0};float w_=.006f+.016f*P[2];v4 di=em(QX,QY,w_)*V(fmaxf(-D[1],0)*5.5f);v4 am=night*V(.30f)+mean*V(.13f/(1+P[2]*P[2]*.5f));L=alb*(di+am);
            /* the window stands upside down in the polish; every stone lies a little differently, so it breaks at the joints */
            float tx=((hb>>16&255)/255.f-.5f)*.030f*fade+Q[0]*.030f,tz=((hb>>24&255)/255.f-.5f)*.030f*fade+Q[1]*.030f;float rx=d[0]+2*tx*-d[1],ry=-d[1],rz=d[2]+2*tz*-d[1];if(rz<-1e-3f){float tt=P[2]/-rz,wx=P[0]+rx*tt,wy=P[1]+ry*tt;float co=-d[1],fr=.05f+.75f*powf(1-co,5);L+=(em(wx,wy,.02f+.035f*tt)*V(.75f)+night*V(.05f*ss(1.2f,1.0f,wx*wx+wy*wy)))*V(fr*(1-.8f*j)*(1-.35f*Q[3]));}
        }else if(t==tp){ /* ── a pier */
            float n[3]={h->nx,0,h->nz};v4 Q=tex(1,atan2f(n[0],n[2])*.12f+h->id*.17f,P[1]*.8f,fp*1.0f);n[0]+=Q[0]*.25f;n[1]=Q[1]*.25f;float q=1/sqrtf(dot3(n,n));n[0]*=q;n[1]*=q;n[2]*=q;float al=.27f*(1+.35f*Q[2])*(1-.4f*Q[3]);float cy=.135f,rw=P[1]/cy;rw-=floorf(rw);al*=1-.45f*ss(.006f+fp/cy,.0f,fminf(rw,1-rw));v4 alb={al,al*.93f,al*.84f,0};
            float nl=fmaxf(-dot3(n,D),0);v4 di=em(QX,QY,.006f+.016f*P[2])*V(nl*2.6f);float to[3]={-P[0],-P[1],-P[2]+.0f},tl=1/sqrtf(dot3(to,to)+.05f);float fc=fmaxf(dot3(n,to)*tl,0)*CL(P[2]*tl*1.5f+.15f,0,1);float gd=qexp(-fmaxf(P[1]-c->floor,0)*.9f);
            L=alb*(di+mean*V(fc*.9f*tl*tl)+mean*V(.10f*gd)+night*V(.18f+.12f*n[2]));}
        /* ── the air in front of it */
        float g=.62f,ph=(1-g*g)/((1+g*g-2*g*cs)*sqrtf(1+g*g-2*g*cs))*.30f+.30f;float gx=(x+.5f)/W*sw-.5f,gy=(y+.5f)/H*sh-.5f;gx=CL(gx,0,sw-1.01f);gy=CL(gy,0,sh-1.01f);int i=(int)gx,j=(int)gy;float u=gx-i,v=gy-j;const float*s=smoke+j*sw+i;float sm=(s[0]*(1-u)+s[1]*u)*(1-v)+(s[sw]*(1-u)+s[sw+1]*u)*v;
        float len=t/(1+.55f*t);v4 A=along(QX,QY)*V(c->haze*len*ph*sm);float al_=.25f*A[0]+.6f*A[1]+.15f*A[2];A=(A*V(.74f)+(v4){al_*1.15f,al_,al_*.82f,0}*V(.26f))*V((al_+.010f)/(al_+.055f)*1.25f/(1+.45f*al_));v4 hb={c->hazeblue[0],c->hazeblue[1],c->hazeblue[2],0};L=L*V(1-CL(c->haze*.05f*len,0,.6f))+A+hb*V(len*sm)+gl_*V((1.1f*qexp(-(1-cs)*1500)+.34f*qexp(-(1-cs)*170)+.085f*qexp(-(1-cs)*17))*c->all*(.6f+.4f*sm));
        float*o=O+3*(y*W+x);o[0]=L[0];o[1]=L[1];o[2]=L[2];}
}
/* dust: each speck hangs in the air, is lit by whatever pane the sun reaches it through, and is seen only where there is light.
   there are layers of specks for every nearness, so there is always some close by.  S = n x (x,y,z,size,speed,phase) in 0..1 */
void motes(float*O,int W,int H,const Cam*c,int n,const float*S,float b0,int layers){
    const float*C=c->C,*R=c->R;float dn=1/sqrtf(1+c->slope[0]*c->slope[0]+c->slope[1]*c->slope[1]);
    for(int l=0;l<layers;l++){float B=b0*powf(2,l),near=ss(.07f,.24f,B*c->f/C[2]);if(near<=0)continue;for(int i=0;i<n;i++){const float*s=S+6*(l*n+i);float p[3];
            for(int k=0;k<3;k++){float dr=(k==1?.010f:.016f)*sinf(c->T*(.10f+.22f*s[4])+6.28f*(s[5]+k*.31f))*1.6f+(k==1?-.012f:.006f)*c->T*(.4f+s[4]);float q=s[k]+dr-C[k]/B;p[k]=C[k]+B*(q-floorf(q)-.5f);}
            float e[3]={p[0]-C[0],p[1]-C[1],p[2]-C[2]},z=dot3(e,R+6);if(z<.04f*B||p[2]<.03f||p[1]<c->floor)continue;float r=sqrtf(dot3(e,e));float w=ss(.06f,.16f,r/B)*ss(.49f,.34f,r/B);if(w<=0)continue;
            float x=c->cx+dot3(e,R)/z*c->f*c->u,y=c->cy-dot3(e,R+3)/z*c->f*c->u;if(x<-20||y<-20||x>W+20||y>H+20)continue;
            v4 q=em(p[0]-c->slope[0]*p[2],p[1]-c->slope[1]*p[2],.006f+.016f*p[2]);float lu=q[0]+q[1]+q[2];if(lu<1e-4f)continue;float cs=-(e[0]*c->slope[0]+e[1]*c->slope[1]+e[2])*dn/r;
            float rad=(.0011f+.0016f*s[3]*s[3])*B/z*c->f*c->u*.62f,g=1;float mn=.75f*c->u/540;if(mn<.7f)mn=.7f;if(rad<mn){g=rad*rad/(mn*mn);rad=mn;}float tw=.55f+.45f*sinf(c->T*(1.1f+2.6f*s[5])+s[3]*40);float k=w*near*g*c->dust*(.35f+1.6f*qexp(-(1-cs)*3))*tw/(1+.05f*rad*rad);
            float rr=rad*2.6f;int x0=CL((int)ceilf(x-rr),0,W),x1=CL((int)floorf(x+rr),-1,W-1),y0=CL((int)ceilf(y-rr),0,H),y1=CL((int)floorf(y+rr),-1,H-1);float iq=1/(rad*rad);for(int yy=y0;yy<=y1;yy++)for(int xx=x0;xx<=x1;xx++){float dd=((xx+.5f-x)*(xx+.5f-x)+(yy+.5f-y)*(yy+.5f-y))*iq;if(dd>6.7f)continue;float a=qexp(-dd)*k;float*o=O+3*(yy*W+xx);o[0]+=a*q[0];o[1]+=a*q[1];o[2]+=a*q[2];}}}
}
