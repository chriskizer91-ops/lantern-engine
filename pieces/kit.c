/* the tools every piece shares.  pictures are light: floats, height x width x 3, any brightness; develop() turns light into a picture */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
void threads(int n){omp_set_num_threads(n);}
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline float rnd(uint32_t x){return (hsh(x)&0xffffff)/16777216.f;}
/* light -> picture.  the shoulder is bent on the brightest colour, so gold stays gold when it is very bright and only then goes white */
void develop(const float*L,const float*B,int W,int H,float ex,float bk,float sat,float toe,float grain,float vig,const float*fade,uint32_t seed,uint8_t*o){
    static float G[4097];if(G[4096]==0)for(int i=0;i<=4096;i++){float x=i/4096.f;G[i]=255.f*(x<=.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-.055f);}
#pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++){float vy=(y+.5f)/H*2-1;uint32_t s=hsh(seed*2654435761u+y);
        for(int x=0;x<W;x++){int i=(y*W+x)*3;float vx=(x+.5f)/W*2-1,v=1-vig*(vx*vx+vy*vy)*.5f;float c[3];
            for(int k=0;k<3;k++){c[k]=(L[i+k]+(B?bk*B[i+k]:0))*ex*v*fade[k];if(!(c[k]>0))c[k]=0;}
            float l=.2126f*c[0]+.7152f*c[1]+.0722f*c[2];if(sat!=1)for(int k=0;k<3;k++){c[k]=l+(c[k]-l)*sat;if(c[k]<0)c[k]=0;}
            float m=fmaxf(c[0],fmaxf(c[1],c[2]));if(m>1e-7f){
                float t=m*m/(m+toe);              /* the darks go down gently */
                float r=t<.55f?t:.55f+.45f*(1-expf(-(t-.55f)/.45f));  /* the lights bend over */
                float over=CL((m-1.f)/9.f,0,1);over=over*(2-over)*.85f;  /* far too bright: towards white */
                for(int k=0;k<3;k++){float q=c[k]/m;q=q+(1-q)*over;c[k]=q*r;}}
            s=s*1664525u+1013904223u;float n=((s>>8)&0xffff)/65536.f;s=s*1664525u+1013904223u;float n2=((s>>8)&0xffff)/65536.f;float g=(n+n2-1)*grain*255;
            for(int k=0;k<3;k++){float q=CL(c[k],0,1)*4096;int j=(int)q;if(j>4095)j=4095;float w=G[j]+(G[j+1]-G[j])*(q-j);w+=g*(.35f+.65f*w/(w+60))+n;int z=(int)w;o[i+k]=z<0?0:z>255?255:z;}}}
}
/* soft round lights: P = n x (x, y, radius, r, g, b) in pixels.  a light smaller than a pixel keeps its strength, so nothing twinkles when it moves */
void dots(float*L,int W,int H,int n,const float*P){
    for(int i=0;i<n;i++){const float*p=P+6*i;float x=p[0],y=p[1],r=p[2],g=1;if(r<.7f){g=r*r/.49f;r=.7f;}float R=r*2.6f;int x0=(int)ceilf(x-R),x1=(int)floorf(x+R),y0=(int)ceilf(y-R),y1=(int)floorf(y+R);if(x1<0||y1<0||x0>=W||y0>=H)continue;x0=x0<0?0:x0;y0=y0<0?0:y0;x1=x1>=W?W-1:x1;y1=y1>=H?H-1:y1;float q=1/(r*r);
        for(int b=y0;b<=y1;b++)for(int a=x0;a<=x1;a++){float d=((a-x)*(a-x)+(b-y)*(b-y))*q;if(d>6.7f)continue;float e=expf(-d)*g;float*o=L+3*(b*W+a);o[0]+=e*p[3];o[1]+=e*p[4];o[2]+=e*p[5];}}
}
/* millions of grains: each one is shared between the four nearest pixels.  P = n x (x, y), C = n x (r,g,b) or one colour */
void grains(float*L,int W,int H,int n,const float*P,const float*C,int one,float k){
    for(int i=0;i<n;i++){float x=P[2*i]-.5f,y=P[2*i+1]-.5f;int a=(int)floorf(x),b=(int)floorf(y);if(a<0||b<0||a>=W-1||b>=H-1)continue;float u=x-a,v=y-b;const float*c=one?C:C+3*i;float*o=L+3*(b*W+a);
        float w[4]={(1-u)*(1-v)*k,u*(1-v)*k,(1-u)*v*k,u*v*k};for(int q=0;q<3;q++){o[q]+=w[0]*c[q];o[q+3]+=w[1]*c[q];o[q+3*W]+=w[2]*c[q];o[q+3*W+3]+=w[3]*c[q];}}
}
/* smooth lines of light.  S = n x (x0,y0,x1,y1, width0,width1, r0,g0,b0, r1,g1,b1) in pixels.  joined pieces do not get bright spots at the joints */
void lines(float*L,int W,int H,int n,const float*S){
    for(int i=0;i<n;i++){const float*s=S+12*i;float ax=s[0],ay=s[1],bx=s[2]-ax,by=s[3]-ay,l2=bx*bx+by*by;if(l2<1e-6f)continue;float wm=fmaxf(s[4],s[5]);wm=wm<.6f?.6f:wm;float R=wm*2.6f+1;
        int y0=(int)ceilf(fminf(ay,ay+by)-R),y1=(int)floorf(fmaxf(ay,ay+by)+R);y0=y0<0?0:y0;y1=y1>=H?H-1:y1;float il=1/l2,len=sqrtf(l2);
        for(int y=y0;y<=y1;y++){float x0f=fminf(ax,ax+bx)-R,x1f=fmaxf(ax,ax+bx)+R;
            if(fabsf(by)>1e-3f){float e=R*len/fabsf(by);float xc=ax+bx*(y-ay)/by;x0f=fmaxf(x0f,xc-e);x1f=fminf(x1f,xc+e);}
            int xa=(int)ceilf(x0f),xb=(int)floorf(x1f);xa=xa<0?0:xa;xb=xb>=W?W-1:xb;
            for(int x=xa;x<=xb;x++){float px=x-ax,py=y-ay,t=(px*bx+py*by)*il;
                /* half open at the ends: exactly one of two joined pieces paints each pixel, with a soft pixel between them */
                float en=CL(t*len+.5f,0,1)*CL((1-t)*len+.5f,0,1);if(en<=0)continue;t=CL(t,0,1);
                float d=(px*by-py*bx)/len,w=s[4]+(s[5]-s[4])*t,g=1;if(w<.6f){g=w/.6f;w=.6f;}float q=d*d/(w*w);if(q>6.7f)continue;float e=expf(-q)*g*en;float*o=L+3*(y*W+x);
                for(int k=0;k<3;k++)o[k]+=e*(s[6+k]+(s[9+k]-s[6+k])*t);}}}
}
/* clouds of noise: o[y][x] = sum of octaves at (x*sx+ox, y*sy+oy, z).  smooth everywhere, about -1..1 */
static inline float fade_(float t){return t*t*t*(t*(t*6-15)+10);}
static inline float gr(int x,int y,int z,float a,float b,float c){uint32_t h=hsh((uint32_t)x*73856093u^(uint32_t)y*19349663u^(uint32_t)z*83492791u)&15;float u=h<8?a:b,v=h<4?b:(h==12||h==14)?a:c;return ((h&1)?-u:u)+((h&2)?-v:v);}
float noise3(float x,float y,float z){int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);x-=i;y-=j;z-=k;float u=fade_(x),v=fade_(y),w=fade_(z);
#define LR(a,b,t) ((a)+((b)-(a))*(t))
    return LR(LR(LR(gr(i,j,k,x,y,z),gr(i+1,j,k,x-1,y,z),u),LR(gr(i,j+1,k,x,y-1,z),gr(i+1,j+1,k,x-1,y-1,z),u),v),LR(LR(gr(i,j,k+1,x,y,z-1),gr(i+1,j,k+1,x-1,y,z-1),u),LR(gr(i,j+1,k+1,x,y-1,z-1),gr(i+1,j+1,k+1,x-1,y-1,z-1),u),v),w);}
void clouds(float*o,int W,int H,float sx,float sy,float ox,float oy,float z,int oct,float gain){
#pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){float a=1,s=0,n=0,f=1;for(int q=0;q<oct;q++){s+=a*noise3((x*sx+ox)*f+q*17.3f,(y*sy+oy)*f-q*9.1f,z*f+q*3.7f);n+=a;a*=gain;f*=2.02f;}o[y*W+x]=s/n*1.6f;}
}
/* bent looking: o(x,y) = I(mx,my), smooth between pixels, edges held.  c channels */
void look(const float*I,int w,int h,int c,const float*M,int n,float*o){
#pragma omp parallel for schedule(static)
    for(int i=0;i<n;i++){float x=CL(M[2*i],0,w-1.001f),y=CL(M[2*i+1],0,h-1.001f);int a=(int)x,b=(int)y;float u=x-a,v=y-b;const float*p=I+c*(b*w+a);for(int k=0;k<c;k++)o[c*i+k]=(p[k]*(1-u)+p[k+c]*u)*(1-v)+(p[k+c*w]*(1-u)+p[k+c*w+c]*u)*v;}
}
