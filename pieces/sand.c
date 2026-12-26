/* the singing plate: sand that is shaken, and the light on it.  plate coordinates: -1..1 both ways, z up, a grain is R across its middle */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
void threads(int n){omp_set_num_threads(n);}
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline float f01(uint32_t h){return (h&0xffff)*(1/65536.f);}
static inline float sm(float a,float b,float x){float t=CL((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline float ex(float x){x=1+x*(1/64.f);if(x<0)return 0;x*=x;x*=x;x*=x;x*=x;x*=x;return x*x;}      /* quick e^x, good enough below 3 */
/* ── where the plate stands still.  W: how far each point swings.  F: 4 numbers a point: straight away from the still line (x, y), how hard it shakes there, how far the still line is (below 0 on its other side) */
void field(const float*W,int G,float*F,float*out){
    double sw=0,sg=0;float s=G*.25f;
    for(int y=0;y<G;y++)for(int x=0;x<G;x++){int i=y*G+x;float gx=(W[y*G+(x<G-1?x+1:x)]-W[y*G+(x>0?x-1:x)])*s,gy=(W[(y<G-1?y+1:y)*G+x]-W[(y>0?y-1:y)*G+x])*s;sw+=W[i]*W[i];sg+=gx*gx+gy*gy;F[4*i]=gx;F[4*i+1]=gy;}
    float rms=sqrtf(sw/(G*G))+1e-9f,k2=sg/(sw+1e-9),ir=1/rms;
    for(int i=0;i<G*G;i++){float w=W[i],gx=F[4*i],gy=F[4*i+1],q=1/sqrtf(gx*gx+gy*gy+.10f*k2*w*w+1e-9f*rms*rms);F[4*i]=gx*q;F[4*i+1]=gy*q;F[4*i+2]=CL(fabsf(w)*ir*.7f,0,1.4f);F[4*i+3]=w*q;}
    /* how wide the ridges must be so that all the sand finds room: count the places nearer than d */
    int h[256]={0};for(int y=1;y<G;y+=3)for(int x=1;x<G;x+=3){int i=y*G+x;float d=fabsf(F[4*i+3])*sqrtf(F[4*i]*F[4*i]+F[4*i+1]*F[4*i+1]);int b=(int)(d*1600);h[b>255?255:b]++;}
    float n=(float)((G+1)/3)*((G+1)/3),room=out[0],c=0,d=0;for(int b=0;b<256;b++){c+=h[b]/n;d=(b+1)/1600.f;if(c*4*d*.55f*.36f>room)break;}
    out[0]=d;out[1]=rms;out[2]=sqrtf(k2);
}
/* ── a grain thrown up by a drum: how high, how fast and where to, from the hit that caught it last (its number is remembered, nothing else).  hit: second, speed, how many grains it catches */
static inline int flight(uint32_t g,int j,const float*hit,float T,float grav,float*z,float*v3){
    if(!j)return 0;const float*h=hit+3*(j-1);uint32_t r=hsh(g*2654435761u^(uint32_t)j*40503u);float t=T-h[0]-.11f*f01(r>>5);   /* not all at once: the blow has to travel */
    float q=f01(r>>16),v=h[1]*(.12f+.50f*q+.70f*q*q*q*q),tf=2*v/grav;if(t<0)return -1;
    if(t>=tf){t-=tf;v*=.38f;tf*=.38f;if(t>=tf)return 0;}                     /* it comes down, hops once more, and lies */
    *z=t*(v-.5f*grav*t);float a=f01(hsh(r))*6.2832f;v3[0]=cosf(a)*v*.24f;v3[1]=sinf(a)*v*.24f;v3[2]=v-grav*t;return 1;
}
static float NT[2][8192];
static void noise_table(){if(NT[0][1])return;uint32_t s=77;for(int i=0;i<8192;i++){float a=f01(hsh(s++))*6.2832f,r=sqrtf(-2*logf(f01(hsh(s++))+1e-5f));NT[1][i]=sinf(a)*r;NT[0][i]=cosf(a)*r;}}
static inline void bil(const float*F,int G,float x,float y,float*o){x=CL(x*G-.5f,0,G-1.001f);y=CL(y*G-.5f,0,G-1.001f);int a=(int)x,b=(int)y;x-=a;y-=b;const float*p=F+4*(b*G+a),*q=p+4*G;for(int k=0;k<4;k++)o[k]=(p[k]*(1-x)+p[k+4]*x)*(1-y)+(q[k]*(1-x)+q[k+4]*x)*y;}
static inline float rest(float q){float a=q*(1/.95f),b=q-.95f;return q<.95f?a*(.667f+.333f*a*a):.9f+b*b*900;}        /* each grain has its own place across the ridge: most near the middle, a few astray */
/* sand that lies too high slides down.  the slope of the heap, on a coarse net, softly: 2 numbers a point */
static void blur3(float*a,int M,int times);
void slope(int N,const uint16_t*P,int M,float grain,float*D){
    float*H=calloc(M*M,4),k=M/65535.f;for(int i=0;i<N;i++){float x=CL(P[2*i]*k-.5f,0,M-1.001f),y=CL(P[2*i+1]*k-.5f,0,M-1.001f);int u=(int)x,v=(int)y;x-=u;y-=v;float*o=H+v*M+u;o[0]+=(1-x)*(1-y);o[1]+=x*(1-y);o[M]+=(1-x)*y;o[M+1]+=x*y;}
    blur3(H,M,6);float s=grain*M*.25f;for(int y=0;y<M;y++)for(int x=0;x<M;x++){int i=y*M+x;D[4*i]=(H[y*M+(x<M-1?x+1:x)]-H[y*M+(x>0?x-1:x)])*s;D[4*i+1]=(H[(y<M-1?y+1:y)*M+x]-H[(y>0?y-1:y)*M+x])*s;D[4*i+2]=H[i]*grain;D[4*i+3]=0;}free(H);
}
#define BK 256
#define EACH _Pragma("omp simd") for(int k=0;k<n;k++)
void step(int N,uint16_t*P,uint16_t*J,const float*F,const float*U,int G,const float*D,int GD,int now,uint32_t seed,const float*p,int h0,int h1,const float*hit,float T){
    noise_table();const float dt=p[0],act=p[1],wide=p[2],rate=p[3],jit=p[4],grav=p[5],vmax=p[6],round_=p[7],Dt=p[8],Dn=p[9],Dc=p[10],Dj=p[11];
#pragma omp parallel for schedule(static)
    for(int i0=0;i0<N;i0+=BK){int n=N-i0<BK?N-i0:BK;uint32_t h[BK],h2[BK];float x[BK],y[BK],vx[BK],vy[BK],f0[BK],f1[BK],f2[BK],f3[BK],f4[BK],g0[BK],g1[BK],g2[BK];uint16_t*Q=P+2*i0,*Jq=J+i0;
        EACH{h[k]=hsh((i0+k)*2246822519u+seed);h2[k]=hsh(h[k]+0x9e3779b9u);x[k]=Q[2*k]*(1/65535.f);y[k]=Q[2*k+1]*(1/65535.f);vx[k]=vy[k]=0;}
        if(act>0){
            EACH{float X=CL(x[k]*G-.5f,0,G-1.001f),Y=CL(y[k]*G-.5f,0,G-1.001f);int a=(int)X,b=(int)Y,i=4*(b*G+a),j=i+4*G;X-=a;Y-=b;float A=(1-X)*(1-Y),B=X*(1-Y),C=(1-X)*Y,E=X*Y;f0[k]=F[i]*A+F[i+4]*B+F[j]*C+F[j+4]*E;f1[k]=F[i+1]*A+F[i+5]*B+F[j+1]*C+F[j+5]*E;f2[k]=F[i+2]*A+F[i+6]*B+F[j+2]*C+F[j+6]*E;f3[k]=F[i+3]*A+F[i+7]*B+F[j+3]*C+F[j+7]*E;i>>=2;j>>=2;f4[k]=f3[k]-(U[i]*A+U[i+1]*B+U[j]*C+U[j+1]*E);}
            EACH{float X=CL(x[k]*GD-.5f,0,GD-1.001f),Y=CL(y[k]*GD-.5f,0,GD-1.001f);int a=(int)X,b=(int)Y,i=4*(b*GD+a),j=i+4*GD;X-=a;Y-=b;float A=(1-X)*(1-Y),B=X*(1-Y),C=(1-X)*Y,E=X*Y;g0[k]=D[i]*A+D[i+4]*B+D[j]*C+D[j+4]*E;g1[k]=D[i+1]*A+D[i+5]*B+D[j+1]*C+D[j+5]*E;g2[k]=D[i+2]*A+D[i+6]*B+D[j+2]*C+D[j+6]*E;}
            EACH{float l=sqrtf(f0[k]*f0[k]+f1[k]*f1[k])+1e-6f,si=f3[k]<0?-1.f:1.f,d=f3[k]*si*l,s=wide*rest(f01(h[k])),own=.45f+1.1f*f01(h2[k]),nx=f0[k]/l,ny=f1[k]/l;
                float v=(s-d)*rate*own*act;v=d<s?v*.35f:v;v=(v<-vmax?-vmax:v>vmax?vmax:v)*si;                                       /* home, the quicker the further away */
                float u_=f4[k]/dt,au=fabsf(u_);v-=CL(u_,-.16f,.16f)*(1-sm(.4f,1.2f,au))*(1-sm(wide,wide*3,d))*l;                       /* when the line itself wanders, the ridge goes with it, up to a pace: never by fits and starts */
                float gn=g0[k]*nx+g1[k]*ny,ox=-(g0[k]-gn*nx)*Dt-gn*nx*Dn,oy=-(g1[k]-gn*ny)*Dt-gn*ny*Dn,om=Dc/(Dc+sqrtf(ox*ox+oy*oy))*act*(.5f+own*.5f);   /* downhill, mostly along the ridge */
                float gs=sqrtf(g0[k]*g0[k]+g1[k]*g1[k]),crowd=act*Dj*(sm(.0042f,.0080f,g2[k])+sm(.095f,.17f,gs)),a=jit*act*f2[k]*fminf(f2[k]*1.5f,1.1f)*own+crowd;   /* thrown about where it shakes; and where too many lie in one place they jostle each other apart */
                int kn=now+(h2[k]>>16&3),q=kn>>2,A=(h[k]>>8)+q*3919&8191,B=A+3919&8191;float u=(kn&3)*.25f+.125f;
                vx[k]=nx*v+ox*om+(NT[0][A]*(1-u)+NT[0][B]*u)*a;vy[k]=ny*v+oy*om+(NT[1][A]*(1-u)+NT[1][B]*u)*a;}}
        for(int k=0;k<n;k++)if(Jq[k]||h1>h0){float z,v3[3];int fly=Jq[k]?flight(h[k],Jq[k],hit,T,grav,&z,v3):0;if(!fly){Jq[k]=0;for(int j=h0;j<h1;j++)if(f01(hsh(h[k]^(j+1)*7919u)>>7)<hit[3*j+2]){Jq[k]=j+1;fly=flight(h[k],j+1,hit,T,grav,&z,v3);break;}}
            if(fly>0){vx[k]=v3[0];vy[k]=v3[1];}}
        EACH{float a=x[k]+vx[k]*dt*.5f,b=y[k]+vy[k]*dt*.5f;a=a<.001f?.002f-a:a>.999f?1.998f-a:a;b=b<.001f?.002f-b:b>.999f?1.998f-b:b;float c=a*2-1,d=b*2-1,r=sqrtf(c*c+d*d),q=round_>0&&r>.997f?.997f/r:1;a=c*q*.5f+.5f;b=d*q*.5f+.5f;
            Q[2*k]=(uint16_t)(int)(CL(a,0,1)*65535+.5f);Q[2*k+1]=(uint16_t)(int)(CL(b,0,1)*65535+.5f);}}
}
/* ── how high the sand lies: M x M, in plate units.  grain: how much height one grain gives to one cell */
static void blur3(float*a,int M,int times){float*t=malloc(M*4*2);for(int q=0;q<times;q++){
        for(int y=0;y<M;y++){float*r=a+y*M,l=r[0];for(int x=0;x<M;x++){float c=r[x],n=x<M-1?r[x+1]:c;r[x]=.25f*l+.5f*c+.25f*n;l=c;}}
        float*l=t,*c=t+M;memcpy(l,a,M*4);for(int y=0;y<M;y++){float*r=a+y*M,*n=y<M-1?r+M:r;memcpy(c,r,M*4);for(int x=0;x<M;x++)r[x]=.25f*l[x]+.5f*c[x]+.25f*n[x];float*s=l;l=c;c=s;}}
    free(t);}
void heap(int N,const uint16_t*P,const uint16_t*J,uint32_t seed,int M,float grain,const float*hit,float T,float grav,int soft,float*H){
    memset(H,0,sizeof(float)*M*M);float k=M/65535.f;
    for(int i=0;i<N;i++){float z,v3[3];if(J[i]&&flight(hsh(i*2246822519u+seed),J[i],hit,T,grav,&z,v3)>0)continue;
        float x=P[2*i]*k-.5f,y=P[2*i+1]*k-.5f;x=CL(x,0,M-1.001f);y=CL(y,0,M-1.001f);int u=(int)x,v=(int)y;x-=u;y-=v;float*o=H+v*M+u;o[0]+=(1-x)*(1-y);o[1]+=x*(1-y);o[M]+=(1-x)*y;o[M+1]+=x*y;}
    blur3(H,M,soft);for(int i=0;i<M*M;i++){float h=H[i]*grain;H[i]=h/sqrtf(1+h*h*800);}
}
/* ── the camera: at C, looking along f, right r, up u, focal length in pixels */
typedef struct{float C[3],r[3],u[3],f[3],foc,cx,cy;}cam;
static inline float bi1(const float*H,int M,float x,float y){x=CL((x*.5f+.5f)*M-.5f,0,M-1.001f);y=CL((y*.5f+.5f)*M-.5f,0,M-1.001f);int a=(int)x,b=(int)y;x-=a;y-=b;const float*p=H+b*M+a;return (p[0]*(1-x)+p[1]*x)*(1-y)+(p[M]*(1-x)+p[M+1]*x)*y;}
/* ── every grain as a small stone.  B: 8 numbers a pixel: weight, tone, hue, normal x y, height, glint, how much still shows through.
   the higher of two stones hides the lower one, softly, so nothing jumps when they pass each other.  A: the ones high in the air: r g b and cover, already lit */
void stones(int N,const uint16_t*P,const uint16_t*J,uint32_t seed,const float*F,int G,const float*H,int M,const float*cm,int W,int Hh,float R,const float*p,const float*hit,float*B,float*Z,float*A,float*S){
    const cam*c=(const cam*)cm;float act=p[0],grav=p[1],tsec=p[2],coc=p[3],zf=p[4],lx=p[5],ly=p[6],tanl=p[7],shine=p[8],hopz=p[9],flash=p[10];const float*key=p+11,*fill=p+14;int far=0;
#pragma omp parallel for schedule(static)
    for(int i=0;i<W*Hh;i++){float*b=B+8*i;memset(b,0,28);b[7]=1;Z[i]=-1e9f;}
    memset(A,0,sizeof(float)*4*W*Hh);memset(S,0,sizeof(float)*W*Hh);
    for(int i=0;i<N;i++){float x=P[2*i]*(2/65535.f)-1,y=P[2*i+1]*(2/65535.f)-1;
        /* quickly: is it anywhere near the picture? */
        float dx=x-c->C[0],dy=y-c->C[1],dz=-c->C[2],zc=dx*c->f[0]+dy*c->f[1]+dz*c->f[2];if(zc<.01f)continue;float iz=c->foc/zc,sx=c->cx+(dx*c->r[0]+dy*c->r[1])*iz,sy=c->cy-(dx*c->u[0]+dy*c->u[1]+dz*c->u[2])*iz,m=.35f*iz+8;
        if(sx<-m||sy<-m||sx>W+m||sy>Hh+m)continue;
        uint32_t h=hsh(i*2246822519u+seed),h2=hsh(h+0x9e3779b9u),h3=hsh(h2+0x9e3779b9u);
        float z=0,v3[3]={0,0,0},rr=R*(.66f+.70f*f01(h2>>3)*f01(h2>>3)+.12f*f01(h)),pile=bi1(H,M,x,y);int fly=J[i]&&flight(h,J[i],hit,tsec,grav,&z,v3)>0;if(!fly)z=0;
        float rank=f01(h3),base=pile*rank,tone=.66f+.56f*f01(h3>>8),hue=f01(h3>>16);if((h2&31)==5)tone*=.42f;else if((h2&31)==9)tone*=1.35f;
        if(!fly){if(pile-base>5*R)continue;float f[4];bil(F,G,x*.5f+.5f,y*.5f+.5f,f);float ph=tsec*(4.5f+4*f01(h>>6))+f01(h>>12);ph-=floorf(ph);z=4*ph*(1-ph)*act*f[2]*f[2]*hopz*(.2f+f01(h2>>12));}
        z+=base+rr*.8f;
        dz=z-c->C[2];zc=dx*c->f[0]+dy*c->f[1]+dz*c->f[2];iz=c->foc/zc;sx=c->cx+(dx*c->r[0]+dy*c->r[1])*iz-.5f;sy=c->cy-(dx*c->u[0]+dy*c->u[1]+dz*c->u[2])*iz-.5f;float rp=rr*iz;
        float roll=(h>>3&1023)*.00614f+(x*(h2&1?1:-1)+y*(h2&2?1:-1))/(rr*2.6f);
        float up=z-base-rr*.8f,air=sm(1.2f*R,4.5f*R,up);
        if(air>0){  /* in the air: a lit speck, stretched the way it flies, soft if it is out of focus, and its shadow far away on the metal */
            float vx2=(v3[0]*c->r[0]+v3[1]*c->r[1])*iz,vy2=-(v3[0]*c->u[0]+v3[1]*c->u[1]+v3[2]*c->u[2])*iz,cr=coc*fabsf(zc-zf)/zc,ra=sqrtf(rp*rp+cr*cr);float gain=1;if(ra<.62f){gain=ra*ra/.3844f;ra=.62f;}
            float mx=vx2*.0042f,my=vy2*.0042f,len=sqrtf(mx*mx+my*my)*2,lim=.8f*ra+.4f;if(len>lim){float q=lim/len;mx*=q;my*=q;len=lim;}float al=air*gain*fminf(1,rp*rp/(rp*rp+cr*cr)*1.15f)*(1.571f*ra/(1.571f*ra+len)),lt=.5f+.5f*sinf(roll*2.1f),gl=.5f+.5f*sinf(roll*1.7f+hue*6.28f),iq=len>1e-4f?1/(mx*mx+my*my):0;
            lt+=(.62f-lt)*sm(2.f,9.f,ra);gl*=gl;gl*=gl;gl*=gl;gl*=gl*gl*flash*(1-.75f*sm(2.f,9.f,ra));float cl[3],hi=.30f+.70f*sm(2*R,45*R,up),rnd_=sm(1.5f,5.f,rp)*rp/ra*.8f;for(int k=0;k<3;k++){float a=(k==0?.85f-.04f*hue:k==1?.77f-.10f*hue:.64f-.24f*hue)*tone;cl[k]=a*(key[k]*(.12f+.55f*lt)*hi+key[k]*gl*4+fill[k]*.7f);}
            float slx=-(lx*c->r[0]+ly*c->r[1]),sly=(lx*c->u[0]+ly*c->u[1]);
            int x0=(int)ceilf(sx-fabsf(mx)-ra-.5f),x1=(int)floorf(sx+fabsf(mx)+ra+.5f),y0=(int)ceilf(sy-fabsf(my)-ra-.5f),y1=(int)floorf(sy+fabsf(my)+ra+.5f);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=Hh)y1=Hh-1;
            for(int b=y0;b<=y1;b++)for(int a=x0;a<=x1;a++){float X=a-sx,Y=b-sy,t=CL((X*mx+Y*my)*iq,-1,1);X-=t*mx;Y-=t*my;float d=sqrtf(X*X+Y*Y),v=CL(ra+.5f-d,0,1)*al;if(v<=0)continue;float*o=A+4*(b*W+a),m=1+rnd_*(X*slx+Y*sly)/ra;v*=1-o[3];o[0]+=cl[0]*v*m;o[1]+=cl[1]*v*m;o[2]+=cl[2]*v*m;o[3]+=v;}
            /* shadow */
            float L=up/tanl,X=x+lx*L,Y=y+ly*L;int few=rp<1.5f;if(fabsf(X)<1&&fabsf(Y)<1&&(!few||(h2>>20&3)==0)){float ex_=X-c->C[0],ey=Y-c->C[1],ez=-c->C[2],zz=ex_*c->f[0]+ey*c->f[1]+ez*c->f[2],jz=c->foc/zz,X2=c->cx+(ex_*c->r[0]+ey*c->r[1])*jz-.5f,Y2=c->cy-(ex_*c->u[0]+ey*c->u[1]+ez*c->u[2])*jz-.5f,r=rr*jz*1.5f+up*.05f*jz,g=air*(few?3.6f:.9f)*(rr*jz)*(rr*jz)/(r*r);if(r<.7f){g*=r*r/.49f;r=.7f;}
                int x0=(int)ceilf(X2-r-.5f),x1=(int)floorf(X2+r+.5f),y0=(int)ceilf(Y2-r-.5f),y1=(int)floorf(Y2+r+.5f);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=Hh)y1=Hh-1;for(int b=y0;b<=y1;b++)for(int a=x0;a<=x1;a++){float d=sqrtf((a-X2)*(a-X2)+(b-Y2)*(b-Y2));S[b*W+a]+=CL(r+.5f-d,0,1)*g;}}
            if(air>=1)continue;}
        /* the stone itself */
        float gain=(1-air)*(1-air);if(rp<.62f){gain*=rp*rp/.3844f;rp=.62f;}
        float ca=cosf(roll),sa=sinf(roll),sq=1+.24f*f01(h2>>9),ax=sq,ay=1/sq,det=sm(.9f,4.f,rp),irp=1/rp,k_=1.6f+4*det,kz=k_/rr;
        float ra=rp*sq+.6f;int x0=(int)ceilf(sx-ra),x1=(int)floorf(sx+ra),y0=(int)ceilf(sy-ra),y1=(int)floorf(sy+ra);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=Hh)y1=Hh-1;
        /* a few flat faces, as broken quartz has */
        float fx[5],fy[5],fz[5],fc[5];if(det>0)for(int j=0;j<5;j++){uint32_t g=hsh(h3+j*7u);float a=f01(g)*6.2832f+roll*(j-1)*.7f,t=.42f+.55f*f01(g>>16);fx[j]=cosf(a)*t;fy[j]=sinf(a)*t;fz[j]=sqrtf(1-t*t);fc[j]=.70f+.22f*f01(g>>8);}
        float tx=cosf(roll*1.3f+hue*6)*.55f,ty=sinf(roll*1.3f+hue*6)*.55f;         /* small ones only lean one way or another */
        float gs=sinf(roll*1.9f+hue*40);gs=gs>0?gs:0;gs*=gs;gs*=gs;gs*=gs;gs*=gs;gs*=gs;gs*=gs;gs*=shine*((h2>>5&7)==1);
        for(int b=y0;b<=y1;b++)for(int a=x0;a<=x1;a++){float X=(a-sx),Y=(sy-b),u=(X*ca+Y*sa)*irp*ay,v=(-X*sa+Y*ca)*irp*ax,d2=u*u+v*v,d=sqrtf(d2);float al=CL((1-d)*rp+.5f,0,1)*gain;if(al<=0)continue;
            float cap=sqrtf(CL(1-d2,0.f,1.f)),nx=tx,ny=ty,g=gs;
            if(det>0){float qx=X*irp,qy=Y*irp,qz=cap;float best=0;for(int j=0;j<5;j++){float t=qx*fx[j]+qy*fy[j]+qz*fz[j]-fc[j];if(t>0){float m=sm(0,.07f,t);qx+=(fx[j]-qx)*m;qy+=(fy[j]-qy)*m;}}
                nx+=(qx-nx)*det;ny+=(qy-ny)*det;g=gs*(1-det)+gs*det*sm(.5f,1.f,1-d);}
            int j=b*W+a;float*o=B+8*j,zz=z+cap*rr;float w;if(zz>Z[j]){float q=ex(-kz*fminf(zz-Z[j],1.f));for(int k=0;k<7;k++)o[k]*=q;Z[j]=zz;w=al;}else w=al*ex(kz*(zz-Z[j]));
            o[0]+=w;o[1]+=w*tone;o[2]+=w*hue;o[3]+=w*nx;o[4]+=w*ny;o[5]+=w*zz;o[6]+=w*g;o[7]*=1-al;}
    }
}
/* ── light.  the light rakes over the plate from one side; shadows are found by walking with it across the picture, carrying the height it has just cleared */
static void turn(const float*a,int W,int H,float*o){for(int y=0;y<H;y+=16)for(int x=0;x<W;x+=16)for(int j=y;j<y+16&&j<H;j++)for(int i=x;i<x+16&&i<W;i++)o[i*H+j]=a[j*W+i];}
static inline float tile(const float*T,float x,float y){x-=floorf(x);y-=floorf(y);x*=1024;y*=1024;int a=(int)x&1023,b=(int)y&1023,a2=(a+1)&1023,b2=(b+1)&1023;x-=(int)x;y-=(int)y;return (T[b*1024+a]*(1-x)+T[b*1024+a2]*x)*(1-y)+(T[b2*1024+a]*(1-x)+T[b2*1024+a2]*x)*y;}
void shade(int W,int Hh,const float*cm,const float*B,const float*S,const float*H,int M,const float*F,int G,const float*TX,const float*p,float*L){
    const cam*c=(const cam*)cm;float lx=p[0],ly=p[1],sn=p[2],cs=p[3],R=p[4],round_=p[5],glowk=p[6],shine=p[7];const float*key=p+8,*fill=p+11,*tint=p+14,*box=p+17,*steel=p+20;float wave=p[23],tilt=p[24];
    int n=W*Hh;float*z=malloc(4*n),*zt=malloc(4*n),*st=malloc(4*n),*sh=malloc(4*n),*hol=malloc(4*n),*row=malloc(4*Hh*2),*car=calloc(W*4,4);
    for(int i=0;i<n;i++){const float*b=B+8*i;z[i]=b[0]>1e-9f?b[5]/b[0]*(1-b[7]):0;}
    turn(z,W,Hh,zt);
    float rl=lx*c->r[0]+ly*c->r[1],ul=(lx*c->u[0]+ly*c->u[1])*cs-sn*c->u[2];rl*=cs;float dir=rl<0?-1:1;rl=fabsf(rl);if(rl<.3f)rl=.3f;float sl=-ul/rl;   /* rows down for every column onward */
    for(int y=0;y<Hh;y++){float v=(c->cy-y-.5f)/c->foc,dz=c->f[2]+v*c->u[2],t=dz<-1e-4f?-c->C[2]/dz:1e4f;row[y]=t/c->foc/rl*sn;row[Hh+y]=t;}
    int s0=(int)floorf(-sl);float fr=-sl-s0;
    for(int q=0;q<W;q++){int x=dir>0?q:W-1-q;float*o=st+x*Hh,*h=zt+x*Hh;if(!q){memcpy(o,h,4*Hh);continue;}float*l=st+(int)(x-dir)*Hh;
        for(int y=0;y<Hh;y++){int a=y+s0,b=a+1;a=a<0?0:a>=Hh?Hh-1:a;b=b<0?0:b>=Hh?Hh-1:b;float s=l[a]*(1-fr)+l[b]*fr-row[y];o[y]=s>h[y]?s:h[y];}}
    turn(st,Hh,W,sh);
    /* hollows are darker: height against the height around */
    {int w2=W/2,h2=Hh/2;float*a=malloc(4*w2*h2),*t=malloc(4*w2*h2);for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){int i=2*y*W+2*x;a[y*w2+x]=.25f*(z[i]+z[i+1]+z[i+W]+z[i+W+1]);}
        int r=(int)CL(4.5f*R*c->foc/row[Hh+Hh/2]*.5f,1,24);float k=1.f/(2*r+1);
        for(int q=0;q<2;q++){for(int y=0;y<h2;y++){float s=0,*i=a+y*w2,*o=t+y*w2;for(int x=-r;x<=r;x++)s+=i[CL(x,0,w2-1)];for(int x=0;x<w2;x++){o[x]=s*k;s+=i[x+r+1<w2?x+r+1:w2-1]-i[x-r>0?x-r:0];}}
            float*s=calloc(w2,4);for(int y=-r;y<=r;y++){float*i=t+CL(y,0,h2-1)*w2;for(int x=0;x<w2;x++)s[x]+=i[x];}for(int y=0;y<h2;y++){float*o=a+y*w2,*i=t+(y+r+1<h2?y+r+1:h2-1)*w2,*j=t+(y-r>0?y-r:0)*w2;for(int x=0;x<w2;x++){o[x]=s[x]*k;s[x]+=i[x]-j[x];}}free(s);}
        for(int y=0;y<Hh;y++)for(int x=0;x<W;x++){float u=CL((x-.5f)*.5f,0,w2-1.001f),v=CL((y-.5f)*.5f,0,h2-1.001f);int i=(int)u,j=(int)v;u-=i;v-=j;float*q=a+j*w2+i;hol[y*W+x]=(q[0]*(1-u)+q[1]*u)*(1-v)+(q[w2]*(1-u)+q[w2+1]*u)*v;}free(a);free(t);}
    float KL[3]={-lx*cs,-ly*cs,sn};
    for(int y=0;y<Hh;y++){float v=(c->cy-y-.5f)/c->foc,t=row[Hh+y],px=t/c->foc;                      /* px: one pixel, in plate units */
        float og[4];for(int k=0;k<4;k++){float f=(k==0?512:k==1?512*3.3f:k==2?512*11.f:512*37.f)*px;og[k]=sm(.42f,.9f,1/f)*(1-.85f*sm(5,20,1/f))*(k==0?.9f:1.05f);}float soft=.6f*R+.7f*px,mir=2*sqrtf(CL(1-c->f[2]*c->f[2],0,1));
        if(mir>.05f){float q[4]={car[0],car[1],car[2],car[3]};for(int x=0;x<W-1;x++)for(int k=0;k<4;k++){float c0=car[4*x+k];car[4*x+k]=.3f*q[k]+.4f*c0+.3f*car[4*x+4+k];q[k]=c0;}}
        for(int x=0;x<W;x++){int i=y*W+x;const float*b=B+8*i;float*o=L+3*i,u=(x+.5f-c->cx)/c->foc,d[3];for(int k=0;k<3;k++)d[k]=c->f[k]+u*c->r[k]+v*c->u[k];float X=c->C[0]+d[0]*t,Y=c->C[1]+d[1]*t,il=1/sqrtf(1+u*u+v*v);for(int k=0;k<3;k++)d[k]*=il;
            float cov=1-b[7],w=b[0]>1e-9f?1/b[0]:0,zz=b[5]*w,lit=1-CL((sh[i]-z[i])/soft,0,1);lit*=1-CL(S[i],0,.85f);float ho=CL((hol[i]-z[i])/(7*R),0,1);
            float beam=CL(1.02f-.24f*(X*lx+Y*ly),.4f,1.5f);float edge=round_>0?1-sqrtf(X*X+Y*Y):1-fmaxf(fabsf(X),fabsf(Y)),in=CL(edge/px+.5f,0,1);float met[3]={0,0,0};
            /* the metal */
            if(cov<.997f){if(in>0){float s1=tile(TX,X*.5f+.1f,Y*.5f+.3f),s=s1*og[0],f[4];bil(F,G,X*.5f+.5f,Y*.5f+.5f,f);
                if(og[1]>0)s+=og[1]*tile(TX,X*1.65f+.3f,Y*1.65f+.7f);if(og[2]>0)s+=og[2]*tile(TX,X*5.5f+.6f,Y*5.5f);if(og[3]>0)s+=og[3]*tile(TX,X*18.5f+.4f,Y*18.5f+.2f);float ny=s*.022f,nx=s*.003f;float al=wave*f[2];
                float dn=d[0]*nx+d[1]*ny+d[2],rx=d[0]-2*dn*nx,ry=d[1]-2*dn*ny,rz=d[2]-2*dn;float qr=1/(1.02f+rz),ax=rx*qr,ay=ry*qr;   /* where in the dark room this bit of metal looks */
                float bx=ax-box[0],by=ay-box[1],e=box[2]*(expf(-bx*bx*46.f-by*by*2.6f)+.16f*expf(-bx*bx*4.f-by*by*3.f));   /* one long soft window, overhead and behind */
                float hx=KL[0]-d[0],hy=KL[1]-d[1],hz=KL[2]-d[2],ih=1/hz;hx*=ih;hy=hy*ih-ny*2;float sp=expf(-(hx*hx*26+hy*hy*5))*(.35f+.65f*lit);
                float fr=.55f+.45f*powf(1+CL(d[2],-1,0),3),warm=sm(.14f,0.f,edge+.05f*s1)*.40f+.16f*sm(.2f,.9f,s1*og[0]+.4f*sinf(X*2.1f+1)*sinf(Y*1.7f+.6f)),g=1+.15f*s;
                for(int k=0;k<3;k++){float stl=steel[k]*(1-warm)+warm*(k==0?.30f:k==1?.20f:.16f);met[k]=stl*g*(fill[k]*.55f+key[k]*sn*.20f*lit*beam+e*(k==0?.80f:k==1?.95f:1.15f)+sp*key[k]*shine)*fr+tint[k]*al*g*(.22f+2.1f*e);}
                float rim=expf(-edge*edge/(.0000070f+px*px*.5f))*.35f;float gl=round_>0?CL(-(X*KL[0]+Y*KL[1])*-1,0,1):fabsf(X)>fabsf(Y)?CL(X*KL[0]*1.f,0,1):CL(Y*KL[1],0,1);for(int k=0;k<3;k++)met[k]+=rim*key[k]*(.03f+.30f*gl);
                float dk=1-.55f*ho;for(int k=0;k<3;k++)met[k]*=dk*in;}
              if(in<1){  /* past the edge: the side of the plate, or the table it stands on, in the plate's own shadow or out of it, with the sand that went over */
                float q=.055f/fmaxf(-d[2],.05f),X1=X+d[0]*q,Y1=Y+d[1]*q;
#define INSIDE(x,y) (round_>0?1-sqrtf((x)*(x)+(y)*(y)):1-fmaxf(fabsf(x),fabsf(y)))
                float e1=INSIDE(X1,Y1),side=CL(e1/px+.5f,0,1),ld=.055f*cs/sn,e2=INSIDE(X1-lx*ld,Y1-ly*ld),sun=1-sm(-.03f,.02f,e2),r2=X1*X1+Y1*Y1,pool=expf(-r2*.42f),tb[3],sf[3];
                float gx=fabsf(X1)>fabsf(Y1)?(X1>0?1:-1):0,gy=gx!=0?0:(Y1>0?1:-1);if(round_>0){float n=1/sqrtf(r2+1e-6f);gx=X1*n;gy=Y1*n;}float fl=CL(gx*KL[0]+gy*KL[1],0,1);
                float gr=tile(TX,Y1*.31f+.2f,X1*.9f),fg=1+.10f*gr;
                for(int k=0;k<3;k++){tb[k]=(k==0?.060f:k==1?.052f:.046f)*fg*(key[k]*sn*1.5f*sun*pool+fill[k]*.30f*(pool+.15f))*(1-.6f*expf(fminf(e1,0)*22));sf[k]=steel[k]*(fill[k]*.5f+key[k]*fl*.35f*pool);}
                float cw=.0115f,ux=X1/cw,uy=Y1/cw;if(px<cw*.5f)for(int m=0;m<2;m++){float ox=ux+m*.5f,oy=uy+m*.5f;int ix=(int)floorf(ox),iy=(int)floorf(oy);uint32_t h=hsh(ix*73856093u^iy*19349663u^m*83492791u);if(f01(h)>(.05f+.24f*(.5f+.5f*sinf(X1*5.1f+2*sinf(Y1*3.3f)))*(.5f+.5f*sinf(Y1*6.3f+X1*2)))*expf(fminf(e1,0)*4.f))continue;
                    float cx_=ix+.3f+.4f*f01(h>>8),cy_=iy+.3f+.4f*f01(h>>16),dd=sqrtf((ox-cx_)*(ox-cx_)+(oy-cy_)*(oy-cy_))*cw,rr=R*1.05f,gn=rr/fmaxf(rr,.62f*px);gn*=gn;float al_=CL((fmaxf(rr,.62f*px)-dd)/px+.5f,0,1)*gn;
                    for(int k=0;k<3;k++)tb[k]+=al_*((k==0?.80f:k==1?.70f:.54f)*(key[k]*.55f*sun*pool+fill[k]*.5f)-tb[k]);}
                for(int k=0;k<3;k++)met[k]+=(1-in)*(tb[k]*(1-side)+sf[k]*side);}}
            /* the sand mirrored in it: the colour of the last stone passed on the way down, for as long as it is high */
            float*r=car+4*x;if(cov<.98f&&r[3]>0&&in>0){float a=CL(r[3]/(2.5f*R),0,1)*(.07f+.20f*powf(1+CL(d[2],-1,0),2))*(1-cov);for(int k=0;k<3;k++)met[k]=met[k]*(1-a*1.4f)+r[k]*a;}
            r[3]-=px;
            float sd[3]={0,0,0};
            if(cov>.002f){float nx=b[3]*w,ny=b[4]*w,nz=sqrtf(CL(1-nx*nx-ny*ny,.02f,1)),N[3];for(int k=0;k<3;k++)N[k]=nx*c->r[k]+ny*c->u[k]-nz*c->f[k];
                float e=2.f/M*1.5f,hx=(bi1(H,M,X+e,Y)-bi1(H,M,X-e,Y))/(2*e),hy=(bi1(H,M,X,Y+e)-bi1(H,M,X,Y-e))/(2*e);N[0]-=hx*tilt;N[1]-=hy*tilt;float in_=1/sqrtf(N[0]*N[0]+N[1]*N[1]+N[2]*N[2]);
                float nl=(N[0]*KL[0]+N[1]*KL[1]+N[2]*KL[2])*in_,df=CL((nl+.16f)/1.16f,0,1),up=.5f+.5f*N[2]*in_,tone=b[1]*w,hue=b[2]*w,gl=b[6]*w;float hq[3]={KL[0]-d[0],KL[1]-d[1],KL[2]-d[2]},hl=(N[0]*hq[0]+N[1]*hq[1]+N[2]*hq[2])*in_/sqrtf(hq[0]*hq[0]+hq[1]*hq[1]+hq[2]*hq[2]);hl=CL(hl,0,1);hl*=hl;hl*=hl;hl*=hl;hl*=hl;hl*=hl;
                for(int k=0;k<3;k++){float a=(k==0?.85f-.04f*hue:k==1?.77f-.10f*hue:.64f-.24f*hue)*tone;sd[k]=a*(key[k]*beam*lit*(df*1.3f+.03f+gl*9+hl*hl*.5f*sm(3.f,9.f,R/px))+fill[k]*up*(1-.75f*ho)+tint[k]*.25f*(1-up));}
                float zt_=fminf(zz,bi1(H,M,X,Y)+2.5f*R)*mir;if(cov>.5f&&zt_>r[3]-R){r[3]=zt_;for(int k=0;k<3;k++)r[k]=r[k]*.6f+sd[k]*.18f;}}
            for(int k=0;k<3;k++){float q=met[k]*(1-cov)+sd[k]*cov;o[k]=q>0?q:0;}}}
    free(z);free(zt);free(st);free(sh);free(hol);free(row);free(car);
}
/* ── out of focus: the camera never leans sideways, so every row has one distance and one softness.  sig: softness of each row in pixels.  then the grains in the air are laid over */
void lens(int W,int H,const float*sig,const float*A,float*L){
    float*t=malloc(sizeof(float)*3*W*H);int any=0;
    for(int y=0;y<H;y++){float s=sig[y];float*i=L+3*W*y,*o=t+3*W*y;if(s<.35f){memcpy(o,i,12*W);continue;}any=1;int r=(int)ceilf(s*2.3f);r=r>90?90:r;float k[91],n=0;for(int q=0;q<=r;q++){k[q]=expf(-.5f*q*q/(s*s));n+=q?2*k[q]:k[q];}for(int q=0;q<=r;q++)k[q]/=n;
        for(int x=0;x<3*W;x++)o[x]=i[x]*k[0];for(int q=1;q<=r;q++){float w=k[q];int m=3*q;for(int x=m;x<3*W-m;x++)o[x]+=(i[x-m]+i[x+m])*w;for(int x=0;x<m&&x<3*W;x++)o[x]+=(i[x%3]+i[x+m<3*W?x+m:3*W-3+x%3])*w;for(int x=3*W-m>m?3*W-m:m;x<3*W;x++)o[x]+=(i[x-m]+i[3*W-3+x%3])*w;}}
    for(int y=0;y<H;y++){float s=sig[y];float*o=L+3*W*y;if(s<.35f){memcpy(o,t+3*W*y,12*W);continue;}int r=(int)ceilf(s*2.3f);r=r>90?90:r;float n=0;for(int q=-r;q<=r;q++)n+=expf(-.5f*q*q/(s*s));memset(o,0,12*W);for(int q=-r;q<=r;q++){int j=CL(y+q,0,H-1);float w=expf(-.5f*q*q/(s*s))/n,*i=t+3*W*j;for(int x=0;x<3*W;x++)o[x]+=i[x]*w;}}
    for(int i=0;i<W*H;i++){float a=1-A[4*i+3];for(int k=0;k<3;k++)L[3*i+k]=L[3*i+k]*a+A[4*i+k];}
    free(t);
}
/* ── the shutter is open for a moment while the camera moves: every point of the plate is smeared along its own way across the picture, from camera c0 to camera c1 */
static inline void sees(const cam*c,float X,float Y,float*x,float*y){float a=X-c->C[0],b=Y-c->C[1],z=-c->C[2],t=c->foc/fmaxf(a*c->f[0]+b*c->f[1]+z*c->f[2],.01f);*x=c->cx+(a*c->r[0]+b*c->r[1]+z*c->r[2])*t;*y=c->cy-(a*c->u[0]+b*c->u[1]+z*c->u[2])*t;}
void drag(int W,int H,const float*cm,const float*c0,const float*c1,float*L){
    const cam*c=(const cam*)cm;float far=0;for(int q=0;q<5;q++){float u=((q&1)*W-c->cx)*(q<4)/c->foc,v=(c->cy-(q>>1&1)*H)*(q<4)/c->foc,dz=c->f[2]+v*c->u[2],t=dz<-1e-3f?-c->C[2]/dz:1e3f,X=c->C[0]+(c->f[0]+u*c->r[0]+v*c->u[0])*t,Y=c->C[1]+(c->f[1]+u*c->r[1]+v*c->u[1])*t,x0,y0,x1,y1;sees((const cam*)c0,X,Y,&x0,&y0);sees((const cam*)c1,X,Y,&x1,&y1);far=fmaxf(far,fabsf(x1-x0)+fabsf(y1-y0));}
    if(far<.4f)return;float*I=malloc(sizeof(float)*3*W*H);memcpy(I,L,sizeof(float)*3*W*H);
    for(int y=0;y<H;y++){float v=(c->cy-y-.5f)/c->foc,dz=c->f[2]+v*c->u[2],t=dz<-1e-3f?-c->C[2]/dz:1e3f;
        for(int x=0;x<W;x++){float u=(x+.5f-c->cx)/c->foc,X=c->C[0]+(c->f[0]+u*c->r[0]+v*c->u[0])*t,Y=c->C[1]+(c->f[1]+u*c->r[1]+v*c->u[1])*t,x0,y0,x1,y1;sees((const cam*)c0,X,Y,&x0,&y0);sees((const cam*)c1,X,Y,&x1,&y1);float mx=x1-x0,my=y1-y0,m=sqrtf(mx*mx+my*my);if(m<.4f)continue;float lim=W*.03f;if(m>lim){mx*=lim/m;my*=lim/m;m=lim;}
            int n=(int)(m/1.6f)+2;n=n>11?11:n;float o[3]={0,0,0};for(int q=0;q<n;q++){float s=(q+.5f)/n-.5f,a=CL(x+mx*s,0,W-1.001f),b=CL(y+my*s,0,H-1.001f);int i=(int)a,j=(int)b;a-=i;b-=j;const float*p=I+3*(j*W+i),*r=p+3*W;for(int k=0;k<3;k++)o[k]+=(p[k]*(1-a)+p[k+3]*a)*(1-b)+(r[k]*(1-a)+r[k+3]*a)*b;}
            for(int k=0;k<3;k++)L[3*(y*W+x)+k]=o[k]/n;}}
    free(I);
}
