/* ink in water: the moving (trace, carry, push), the pouring (pour), the looking (paint).
   the water is a sheet of cells, four numbers in each: speed across, speed down, weight, nothing.  the ink is a much finer sheet, one number for each of four inks */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
typedef float v4 __attribute__((vector_size(16),aligned(4)));
typedef float v8 __attribute__((vector_size(32),aligned(4)));
typedef _Float16 half;
#if defined(__AVX__) && defined(__F16C__)
#include <immintrin.h>
static inline v8 eight(const half*p){return (v8)_mm256_cvtph_ps(_mm_loadu_si128((const __m128i*)p));}
static inline void put4(half*o,v4 v){_mm_storel_epi64((__m128i*)o,_mm_cvtps_ph((__m128)v,0));}
#define MIN8(a,b) (v8)_mm256_min_ps((__m256)(a),(__m256)(b))
#define MAX8(a,b) (v8)_mm256_max_ps((__m256)(a),(__m256)(b))
#define MIN4(a,b) (v4)_mm_min_ps((__m128)(a),(__m128)(b))
#define MAX4(a,b) (v4)_mm_max_ps((__m128)(a),(__m128)(b))
#else      /* any other processor: the same, slower */
static inline v8 eight(const half*p){v8 r;for(int i=0;i<8;i++)r[i]=p[i];return r;}
static inline void put4(half*o,v4 v){for(int i=0;i<4;i++)o[i]=v[i];}
static inline v8 MIN8(v8 a,v8 b){for(int i=0;i<8;i++)a[i]=a[i]<b[i]?a[i]:b[i];return a;}
static inline v8 MAX8(v8 a,v8 b){for(int i=0;i<8;i++)a[i]=a[i]>b[i]?a[i]:b[i];return a;}
static inline v4 MIN4(v4 a,v4 b){for(int i=0;i<4;i++)a[i]=a[i]<b[i]?a[i]:b[i];return a;}
static inline v4 MAX4(v4 a,v4 b){for(int i=0;i<4;i++)a[i]=a[i]>b[i]?a[i]:b[i];return a;}
#endif
#define TAUF(x) ((x)*6.2831853f)
void threads(int n){omp_set_num_threads(n);}
static inline v4 cub(float t){float a=t*t,b=a*t;return (v4){-.5f*b+a-.5f*t,1.5f*b-2.5f*a+1,-1.5f*b+2*a+.5f*t,.5f*b-.5f*a};}
/* one look into a sheet: sixteen neighbours, sharp, and never more or less than any of them */
static inline v4 pick(const half*I,int W,int H,float x,float y){
    x=CL(x,1,W-2.001f);y=CL(y,1,H-2.001f);int a=(int)x,b=(int)y;v4 X=cub(x-a),Y=cub(y-b);const half*p=I+4*((size_t)(b-1)*W+a-1);size_t S=4*(size_t)W;
    v8 A=eight(p),B=eight(p+8),l=A*Y[0],r=B*Y[0],lo=MIN8(A,B),hi=MAX8(A,B);
#define ROW(k) A=eight(p+k*S);B=eight(p+k*S+8);l+=A*Y[k];r+=B*Y[k];lo=MIN8(lo,MIN8(A,B));hi=MAX8(hi,MAX8(A,B));
    ROW(1)ROW(2)ROW(3)
    l=l*__builtin_shufflevector(X,X,0,0,0,0,1,1,1,1)+r*__builtin_shufflevector(X,X,2,2,2,2,3,3,3,3);
#define LOW(v) __builtin_shufflevector(v,v,0,1,2,3)
#define UPP(v) __builtin_shufflevector(v,v,4,5,6,7)
    return MIN4(MAX4(LOW(l)+UPP(l),MIN4(LOW(lo),UPP(lo))),MAX4(LOW(hi),UPP(hi)));}
static inline v4 near_(const half*I,int W,int H,float x,float y){x=CL(x,0,W-1.001f);y=CL(y,0,H-1.001f);int a=(int)x,b=(int)y;float u=x-a,v=y-b;const half*p=I+4*((size_t)b*W+a);v8 r=eight(p)*(1-v)+eight(p+4*(size_t)W)*v;return LOW(r)*(1-u)+UPP(r)*u;}
/* where did the water in each cell come from?  o: how far (cells), and how much ink survives the way.  stretched ink thins to a veil, ink near the bottom is carried off */
void trace(const half*F,int W,int H,float dt,float sink,float fade,float thin,float floor_,float*o){
#pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++){float z=CL(((float)y/H-floor_)/(1-floor_),0,1);const half*c=F+4*(size_t)W*y,*up=y?c-4*W:c,*dn=y<H-1?c+4*W:c;
        for(int x=0;x<W;x++){const half*a=c+4*x;v4 m=near_(F,W,H,x-.5f*dt*a[0],y-.5f*dt*a[1]);float*q=o+4*((size_t)y*W+x);
            const half*l=c+4*(x?x-1:0),*r=c+4*(x<W-1?x+1:x),*u=up+4*x,*d=dn+4*x;float e=r[0]-l[0],f=d[1]-u[1],g=(float)r[1]-l[1]+d[0]-u[0],s=sqrtf(e*e+f*f+.5f*g*g);
            q[0]=dt*m[0];q[1]=dt*(m[1]+sink);q[2]=expf(-dt*(fade+thin*s+5*z*z));q[3]=0;}}
}
/* move a sheet along.  D is the answer of trace, s the number of fine cells in one cell of water.  where there is nothing far and wide, nothing is done */
void carry(const half*I,int W,int H,const float*D,int w,int h,int s,int fades,float less,half*o){
    v4 T[8];int F[8];for(int p=0;p<s;p++){float f=(p+.5f)/s-.5f;F[p]=f<0?-1:0;T[p]=cub(f<0?f+1:f);}
    int o2=w+4;uint8_t*is=0;if(fades){is=calloc((size_t)o2*(h+4),1);
#pragma omp parallel for schedule(static)
        for(int j=0;j<h;j++)for(int y=j*s;y<j*s+s;y++){const uint64_t*q=(const uint64_t*)(I+4*(size_t)W*y);uint8_t*k=is+(size_t)o2*(j+2)+2;for(int i=0;i<w;i++){uint64_t a=0;for(int e=0;e<s;e++)a|=q[i*s+e];k[i]|=a!=0;}}
        uint8_t*t=calloc((size_t)o2*(h+4),1);for(int j=1;j<h+3;j++)for(int i=1;i<w+3;i++){uint8_t*k=is+(size_t)o2*j+i;t[(size_t)o2*j+i]=k[-1]|k[0]|k[1]|k[-o2-1]|k[-o2]|k[-o2+1]|k[o2-1]|k[o2]|k[o2+1];}free(is);is=t;}
#pragma omp parallel
    {v4*L=malloc(sizeof(v4)*(w+8));
#pragma omp for schedule(static)
    for(int j=0;j<H;j++){int p=j%s,b=j/s+F[p];v4 t=T[p];const v4*r[4];for(int k=0;k<4;k++)r[k]=(const v4*)(D+4*(size_t)w*CL(b-1+k,0,h-1));
        for(int i=0;i<w;i++)L[i+3]=r[0][i]*t[0]+r[1][i]*t[1]+r[2][i]*t[2]+r[3][i]*t[3];for(int i=0;i<3;i++){L[i]=L[3];L[w+3+i]=L[w+2];}
        half*q=o+4*(size_t)W*j;v4 z={0};int e=0;const v4*l=L+3;
        for(int i=0;i<W;i++){
            if(is&&!e){int c=i/s;const float*d=D+4*((size_t)w*(j/s)+c);int a=(int)roundf(c-d[0]),b=(int)roundf(j/s-d[1]);a=CL(a,-1,w);b=CL(b,-1,h);const uint8_t*k=is+(size_t)o2*(b+2)+a+2;if(!(k[0]|k[-1]|k[1]|k[-o2]|k[o2])){memset(q+4*i,0,8*s);i+=s-1;l++;continue;}}
            const v4*m=l+F[e]-1;v4 u=T[e],d=m[0]*u[0]+m[1]*u[1]+m[2]*u[2]+m[3]*u[3];v4 v=pick(I,W,H,i-d[0]*s,j-d[1]*s);if(fades)v=MAX4(v*d[2]-less,z);put4(q+4*i,v);if(++e==s){e=0;l++;}}}
    free(L);}
    free(is);
}
/* what pushes the water: weight pulls down, fast water tires, and curls are helped to stay curls.  below the picture the water calms down, so what leaves does not come back wilder */
void push(half*F,int W,int H,float dt,float g,float curl,float drag,float floor_){
    int S=W+2;float*w=calloc((size_t)S*(H+2),4),*a=malloc((size_t)S*(H+2)*4);
#define Fq(x,y) (F+4*((size_t)CL(y,0,H-1)*W+CL(x,0,W-1)))
#pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++)w[(y+1)*S+x+1]=.5f*(Fq(x+1,y)[1]-Fq(x-1,y)[1]-Fq(x,y+1)[0]+Fq(x,y-1)[0]);
    for(size_t i=0;i<(size_t)S*(H+2);i++)a[i]=fabsf(w[i]);
#pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)(y+1)*S+x+1;half*q=F+4*((size_t)y*W+x);float z=CL(((float)y/H-floor_)/(1-floor_),0,1),slow=1/(1+dt*(drag*sqrtf(q[0]*q[0]+q[1]*q[1])+4*z*z));q[0]*=slow;q[1]=q[1]*slow+dt*g*q[2];q[2]*=1-2*dt*z;
        if(x>0&&y>0&&x<W-1&&y<H-1){float nx=a[i+1]-a[i-1],ny=a[i+S]-a[i-S],l=1/sqrtf(nx*nx+ny*ny+1e-3f);q[0]+=dt*curl*ny*l*w[i];q[1]-=dt*curl*nx*l*w[i];}}
    free(w);free(a);
}
/* pour: n rows of  x y  radius  length(1 round)  angle  hollow(0 full, 1 a skin only)  rough  seed  four amounts  veins(ink that is not well stirred) */
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline float ran(uint32_t s,int k){return (hsh(s*7919u+k*104729u)&0xffffff)/16777216.f;}
/* D: the way the water has gone since the last picture.  whatever pours is laid along that way, bit by bit, so a source in a strong current leaves a smooth trail and not a row of prints */
void pour(half*o,int W,int H,const float*D,int w,int s,int n,const float*P){float*m=malloc(sizeof(float)*3*(W+8)),*ex=m+W+8,*ey=ex+W+8;int h=H/s;
    for(int i=0;i<n;i++){const float*p=P+13*i;float x=p[0],y=p[1],r=1/p[2],k=1/p[3],ca=cosf(p[4]),sa=sinf(p[4]),ho=p[5],ro=p[6],ve=p[12];uint32_t sd=(uint32_t)p[7];
        float far=0;for(int q=0;q<49;q++){int a=CL((int)((x+(q%7-3)*.6f*p[2])/s),0,w-1),b=CL((int)((y+(q/7-3)*.6f*p[2])/s),0,h-1);const float*d=D+4*((size_t)w*b+a);far=fmaxf(far,sqrtf(d[0]*d[0]+d[1]*d[1])*s);}
        int N=CL((int)ceilf(far*r/(ve>.4f?.08f:.12f)),1,14);float Rx=p[2]*2*sqrtf(ca*ca+sa*sa*p[3]*p[3])+far,Ry=p[2]*2*sqrtf(sa*sa+ca*ca*p[3]*p[3])+far;v4 am={p[8],p[9],p[10],p[11]};am*=1.f/N;
        int x0=CL((int)(x-Rx),0,W),x1=CL((int)(x+Rx)+2,0,W),y0=CL((int)(y-Ry),0,H),y1=CL((int)(y+Ry)+2,0,H);float A=TAUF(ran(sd,1)),B=TAUF(ran(sd,2)),C=TAUF(ran(sd,3)),E=TAUF(ran(sd,4));
        for(int b=y0;b<y1;b++){memset(m,0,sizeof(float)*(x1-x0));
            float fy=CL((b+.5f)/s-.5f,0,h-1.001f);int j=(int)fy;fy-=j;const float*d0=D+4*(size_t)w*j,*d1=d0+4*w;
            for(int a=x0;a<x1;a++){float fx=CL((a+.5f)/s-.5f,0,w-1.001f);int c=(int)fx;fx-=c;const float*e=d0+4*c,*f=d1+4*c;ex[a-x0]=((e[0]*(1-fx)+e[4]*fx)*(1-fy)+(f[0]*(1-fx)+f[4]*fx)*fy)*s;ey[a-x0]=((e[1]*(1-fx)+e[5]*fx)*(1-fy)+(f[1]*(1-fx)+f[5]*fx)*fy)*s;}
            for(int z=0;z<N;z++){float t=(z+.5f)/N;if(N==1)t=0;
#pragma omp simd
            for(int a=x0;a<x1;a++){float dx=(a-x-ex[a-x0]*t)*r,dy=(b-y-ey[a-x0]*t)*r,u=dx*ca+dy*sa,v=(dy*ca-dx*sa)*k,q=u*u+v*v,in=CL((4-q)*.57f,0,1);
                float n=sinf(u*2.3f+A+1.3f*sinf(v*1.9f+B))*sinf(v*2.7f+C+1.2f*sinf(u*2.1f+E))+.6f*sinf(u*5.3f+B+v*2.f)*sinf(v*6.1f+A-u*1.7f);
                float g=1+ro*n*fminf(q*2,1);q*=g*g;float d=sqrtf(q)-.86f,full=expf(-q*q*.9f-q*.2f),skin=expf(-d*d*26.f);float w=.5f+.5f*sinf(n*4.2f+u*5.f+E+1.4f*sinf(v*3.1f+A));m[a-x0]+=in*in*(3-2*in)*(full*(1-ho)+ho*(skin+.16f*full))*(1-ve+ve*2.6f*w*w*w);}}
            for(int a=x0;a<x1;a++)if(m[a-x0]>1e-5f){half*c=o+4*((size_t)b*W+a);v4 z=am*m[a-x0];for(int j=0;j<4;j++)c[j]+=z[j];}}}
    free(m);
}
/* what one sees.  the paper behind is lit by a lamp; ink takes light away, each colour in its own way (d = how much ink stands between the paper and the eye)
   G: numbers of the scene, in the order they are read below */
static inline float ss(float a,float b,float x){x=CL((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline void soft(const float*I,int c,int W,int H,float x,float y,float*o){x=CL(x,0,W-1.001f);y=CL(y,0,H-1.001f);int a=(int)x,b=(int)y;float u=x-a,v=y-b;const float*p=I+c*((size_t)b*W+a),*q=p+(size_t)c*W;for(int k=0;k<c;k++)o[k]=(p[k]*(1-u)+p[k+c]*u)*(1-v)+(q[k]*(1-u)+q[k+c]*u)*v;}
void paint(float*L,int W,int H,const half*I,int WI,int HI,const float*B,int WB,int HB,const float*M,int w,int h,const float*paper,const float*eta,const float*A,const float*S,const float*G){
    float u=G[0],zoom=G[1],camx=G[2],camy=G[3],top=G[4],wide=G[5],deep=G[6],lx=G[7],ly=G[8],lr=G[9],ls=G[10],amb=G[11],bend=G[12],relief=G[13],toe=G[14],far=G[15],band=G[16],shade=G[17];
    float si=HI/deep,sb=HB/deep,sm=h/deep,pu=1/(u*zoom);float*D=malloc(sizeof(float)*5*(size_t)W*H);
#pragma omp parallel
    {
#pragma omp for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=camx+(x+.5f-W*.5f)*pu,z=top-camy+(y+.5f-H*.5f)*pu;float*d=D+5*((size_t)y*W+x);if(z<-.03f){for(int k=0;k<5;k++)d[k]=0;continue;}
        v4 v=pick(I,WI,HI,(X+wide)*si-.5f,z*si-.5f);float t=0;for(int k=0;k<4;k++){float q=v[k];q=q*q/(q+toe);d[k]=q;t+=q;}d[4]=t;}
#pragma omp for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=camx+(x+.5f-W*.5f)*pu,z=top-camy+(y+.5f-H*.5f)*pu;const float*d=D+5*((size_t)y*W+x);float*o=L+3*((size_t)y*W+x);float m[4],b[4]={0,0,0,0},sh[4];
        float fr=z-eta[x],bk=z+band+eta[x]*.5f,px=pu*.8f,in=ss(-px,px,fr),skin=ss(-px,px,bk)*(1-in);          /* in: under water.  skin: the water seen from just above, a narrow stripe */
        float zz=z<0?-z*5:z,fx=0,fy=0;if(x>0&&x<W-1)fx=(d[4+5]-d[4-5])/(2*pu);if(y>0&&y<H-1)fy=(d[4+5*W]-d[4-5*W])/(2*pu);
        soft(M,4,w,h,(X+wide)*sm-.5f,zz*sm-.5f,m);float bx=m[1]*bend,by=m[2]*bend,t=d[4];
        soft(B,4,WB,HB,((X+bx)*far+wide)*sb-.5f,((zz+by-.9f)*far+.9f)*sb-.5f,b);
        /* a sheet is thick in the middle and thin at the rim; a thread is thin everywhere */
        float all=t+b[0]+b[1]+b[2]+b[3]+.12f,thick=.42f+.62f*CL(m[0]/all,0,1.3f)+.75f*CL(m[3]/all,0,1.2f);
        /* the lamp and the paper */
        float qx=(X+bx*.6f-lx)/lr,qy=(top-z-by*.6f-ly)/lr,g=expf(-(qx*qx+qy*qy)),l=ls*(amb+(1-amb)*g)*(1+paper[(size_t)y*W+x]),w1=ss(0,1,(amb+(1-amb)*g)*1.02f);
        soft(M,4,w,h,(X+.05f+wide)*sm-.5f,(zz+.06f)*sm-.5f,sh);l*=1-shade*(1-expf(-sh[0]*.6f))*(in+.4f*skin);
        float P[3]={.80f+.20f*w1,.56f+.38f*w1,.33f+.49f*w1},rel=CL((fx*.6f+fy*.8f)*relief,-1,1),ro=CL((m[1]*.6f+m[2]*.8f)*.05f,-1,1),Q[3]={0,0,0};
        float body=(1-expf(-1.2f*t))/(t+.02f),mir=skin*.55f;
        float e=(fr-px)/(px+.0022f),f=(bk)/(px+.0016f),line=expf(-e*e)*.50f+expf(-f*f)*.22f,lit=.07f*expf(-(fr-.012f)*(fr-.012f)*1.6e4f)*in;
        for(int c=0;c<3;c++){float a=0;for(int k=0;k<4;k++){a+=A[3*k+c]*(d[k]*in*thick+b[k]*(in*.8f*thick+mir));Q[c]+=S[3*k+c]*(d[k]+b[k]*.5f);}
            float T=expf(-a),v=l*P[c]*T*(1+(.10f*rel+.10f*ro)*(1-expf(-t))*in)+ls*Q[c]*body*(.045f+.03f*rel+.02f*ro)*in;
            v*=1+skin*(eta[x+W]-.05f+.05f*(z/band))+lit;v*=1-line*(c==0?.80f:c==1?.88f:.95f);o[c]=v>0?v:0;}}
    }
    free(D);
}
/* small round things seen against the light: rows of  x y  radius  length  r g b (what they let through)  gleam */
void beads(float*L,int W,int H,int n,const float*P){
    for(int i=0;i<n;i++){const float*p=P+8*i;float x=p[0],y=p[1],r=p[2],k=p[3],R=r*k+2;int x0=CL((int)(x-r-2),0,W),x1=CL((int)(x+r+3),0,W),y0=CL((int)(y-R),0,H),y1=CL((int)(y+R+1),0,H);
        for(int b=y0;b<y1;b++)for(int a=x0;a<x1;a++){float u=(a+.5f-x)/r,v=(b+.5f-y)/(r*k),q=u*u+v*v,c=ss(1+1.6f/r,1-1.6f/r,q);if(c<=0)continue;float th=sqrtf(CL(1-q,.0f,1)),gl=p[7]*expf(-((u+.30f)*(u+.30f)+(v+.38f)*(v+.38f))*26.f)+.22f*expf(-((u-.18f)*(u-.18f)+(v-.42f)*(v-.42f))*7.f);float*o=L+3*((size_t)b*W+a);
            for(int j=0;j<3;j++){float t=powf(p[4+j],.35f+1.3f*th);t=t+(1-t)*gl;o[j]*=1-c+c*t;}}}
}
/* a fine glass tube from above, with ink in it, ending at x,y.  r: half its width */
void tube(float*L,int W,int H,float x,float y,float r,float cr,float cg,float cb){
    float t[3]={cr,cg,cb};int x0=CL((int)(x-r-2),0,W),x1=CL((int)(x+r+3),0,W),y1=CL((int)(y+3),0,H);
    for(int b=0;b<y1;b++){float e=y-(b+.5f),k=CL(e+.5f,0,1),q=e/(r*7),w=r*(q<1?.45f+.55f*ss(0,1,q):1);for(int a=x0;a<x1;a++){float u=(a+.5f-x)/w,c=CL((1-fabsf(u))*w+.5f,0,1)*k;if(c<=0)continue;float wall=ss(.45f,.95f,fabsf(u)),core=1-ss(.30f,.52f,fabsf(u)),gl=.25f*expf(-(u+.62f)*(u+.62f)*60);float*o=L+3*((size_t)b*W+a);
            for(int j=0;j<3;j++){float v=(1-.42f*wall)*(1-core+core*t[j])+gl;o[j]*=1-c+c*v;}}}
}
/* motes: rows of  x y  radius  amount (above 0 darker, below 0 lighter) */
void motes(float*L,int W,int H,int n,const float*P){
    for(int i=0;i<n;i++){const float*p=P+4*i;float x=p[0],y=p[1],r=p[2],g=p[3];if(r<.8f){g*=r*r/.64f;r=.8f;}float R=r*2.4f;int x0=CL((int)(x-R),0,W),x1=CL((int)(x+R+1),0,W),y0=CL((int)(y-R),0,H),y1=CL((int)(y+R+1),0,H);
        for(int b=y0;b<y1;b++)for(int a=x0;a<x1;a++){float d=((a+.5f-x)*(a+.5f-x)+(b+.5f-y)*(b+.5f-y))/(r*r),e=1-g*expf(-d*d*.6f-d*.4f);float*o=L+3*((size_t)b*W+a);o[0]*=e;o[1]*=e;o[2]*=e;}}
}
