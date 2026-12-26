/* still water.  three jobs: the slope of the surface at every pixel (rings), what the sky looks like in any direction (seen as sharply or as blurred as the water allows), and the two put together.
   lengths on the water are counted in "arms": the eye is about one arm above it.  a direction in the sky is (U,V): how far to the side and how far up, for one step forward */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))
void threads(int n){omp_set_num_threads(n);}
static inline float sm(float a,float b,float x){float t=CL((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline float phi(float x){return 1/(1+expf(-1.702f*x));}                       /* a soft step */
/* ── noise for the clouds */
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static float DIR[256][3];
static void dirs(void){if(DIR[0][0]||DIR[0][1])return;for(int i=255;i>=0;i--){float t=hsh(i+1)*1.4629181e-9f,z=(hsh(i+777)>>8)/8388608.f-1,r=sqrtf(1-z*z*.8f)*1.25f;DIR[i][2]=z;DIR[i][1]=r*sinf(t);DIR[i][0]=r*cosf(t);}}
static inline float gr(int x,int y,int z,float a,float b,float c){uint32_t h=(uint32_t)x*73856093u^(uint32_t)y*19349663u^(uint32_t)z*83492791u;h^=h>>15;h*=0x7feb352dU;const float*d=DIR[(h>>20)&255];return a*d[0]+b*d[1]+c*d[2];}
static inline float fd(float t){return t*t*t*(t*(t*6-15)+10);}
#define LR(a,b,t) ((a)+((b)-(a))*(t))
static float noise(float x,float y,float z){int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);x-=i;y-=j;z-=k;float u=fd(x),v=fd(y),w=fd(z);
    return LR(LR(LR(gr(i,j,k,x,y,z),gr(i+1,j,k,x-1,y,z),u),LR(gr(i,j+1,k,x,y-1,z),gr(i+1,j+1,k,x-1,y-1,z),u),v),LR(LR(gr(i,j,k+1,x,y,z-1),gr(i+1,j,k+1,x-1,y,z-1),u),LR(gr(i,j+1,k+1,x,y-1,z-1),gr(i+1,j+1,k+1,x-1,y-1,z-1),u),v),w);}
/* ── everything the sky is made of */
typedef struct{
    int nu,nv,nl;const float*soft[8];float u0,du,dv;                 /* the soft part: nu x nv x 4 (light, and how much shines through), each sheet half as tall as the one before */
    int ns,nsl;const float*shore;float su0,sdu;const float*sc;       /* the far shore: two outlines, each level twice as coarse; colours */
    float mu,mv,mr;const float*mc;const float*chord;const float*mtex; /* the moon */
    int nw;const float*lamps;                                        /* warm lights on the shore: u v size r g b */
    int pw,ph,pl;const float*pic;const long*poff;float pf,pcx;                 /* or: another piece, as a picture that can be looked at blurred in one direction only */
}Sky;
/* the soft sky: dusk, the glow round the moon, thin cloud on a high flat sheet that runs away to the horizon */
void soft(float*o,int nu,int nv,float u0,float du,float dv,float mu,float mv,float mk,const float*c,float cloud,float cx,float cz){
    /* c: zenith, horizon, near glow, far glow, lit cloud (rgb each) */
    dirs();
#pragma omp parallel for schedule(static)
    for(int j=0;j<nv;j++)for(int i=0;i<nu;i++){float U=u0+(i+.5f)*du,V=(j+.5f)*dv,e=expf(-V/.058f)*(.62f+.38f*expf(-(U-mu)*(U-mu)/.30f))+.10f*expf(-V/.22f),d=sqrtf((U-mu)*(U-mu)+(V-mv)*(V-mv)),*p=o+4*(j*nu+i);
        float p_=1/(V+.085f),a=U*p_*.55f+cx,b=p_*.62f,n=0,g=1,s=0,f=1;for(int q=0;q<5;q++){n+=g*noise(a*f+q*7.1f,b*f*1.5f-q*3.3f,cz*(1+.5f*q)+q*5.7f);s+=g;g*=.52f;f*=2.03f;}n=n/s*1.9f;
        float far=.45f*sm(.0f,.022f,V)+.55f*sm(.02f,.13f,V),k=cloud*sm(-.28f,.75f,n)*far;float tr=1-.80f*k;
        float near=mk*(.50f/(1+d*d/(.040f*.040f))),wide=mk*expf(-d/.17f),low=mk*expf(-V/.045f)*expf(-(U-mu)*(U-mu)/(.42f*.42f));
        float lit=k*(.050f+mk*(1.0f*expf(-d/.075f)+.42f*expf(-d/.22f)));
        for(int q=0;q<3;q++)p[q]=(c[q]+(c[3+q]-c[q])*e)*(1-.55f*k)+c[6+q]*(near*(1-.5f*k)+low*.10f)+c[9+q]*wide*.55f+c[12+q]*lit;
        p[3]=tr;}
}
void halve(const float*a,int nu,int nv,int c,float*o){int m=nv/2;           /* half as tall */
    for(int j=0;j<m;j++)for(int i=0;i<nu*c;i++)o[j*nu*c+i]=.5f*(a[2*j*nu*c+i]+a[(2*j+1)*nu*c+i]);}
/* a picture kept in 5 x 5 sizes, halved sideways and halved upwards independently */
#define PL 6
long rip_size(int w,int h,long*off){long n=0;for(int b=0;b<PL;b++)for(int a=0;a<PL;a++){off[b*PL+a]=n;n+=3L*MAX(w>>a,1)*MAX(h>>b,1);}return n;}
void rip(const float*I,int w,int h,float*o,const long*off){
    memcpy(o,I,sizeof(float)*3L*w*h);
    for(int b=1;b<PL;b++){int H=h>>b;const float*p=o+off[(b-1)*PL];float*q=o+off[b*PL];for(int j=0;j<H;j++)for(int i=0;i<3*w;i++)q[3*w*j+i]=.5f*(p[3*w*2*j+i]+p[3*w*(2*j+1)+i]);}
    for(int b=0;b<PL;b++){int H=MAX(h>>b,1);for(int a=1;a<PL;a++){int W=w>>a,Q=w>>(a-1);const float*p=o+off[b*PL+a-1];float*q=o+off[b*PL+a];for(int j=0;j<H;j++)for(int i=0;i<W;i++)for(int k=0;k<3;k++)q[3*(W*j+i)+k]=.5f*(p[3*(Q*j+2*i)+k]+p[3*(Q*j+2*i+1)+k]);}}
}
static inline void bil(const float*p,int w,int h,int c,float x,float y,float k,float*o){x=CL(x-.5f,0,w-1.001f);y=CL(y-.5f,0,h-1.001f);int a=(int)x,b=(int)y;float u=x-a,v=y-b;int s=w>1?c:0,t=h>1?c*w:0;p+=c*(b*w+a);for(int q=0;q<c;q++)o[q]+=k*((p[q]*(1-u)+p[q+s]*u)*(1-v)+(p[q+t]*(1-u)+p[q+s+t]*u)*v);}
/* the light that comes from direction U,V, looked at with a soft eye: su wide, sv tall.  
   land: how solid the shore is (in steep ripples its thin dark line would look like a drawn outline).  face: how much of the moon's face is seen (in bent water it is only light) */
static inline void look_up(const Sky*S,float U,float V,float su,float sv,float land,float face,float*o){
    float dim=1;o[0]=o[1]=o[2]=0;
    if(S->pic){                                                       /* another piece stands on the horizon */
        float x=S->pcx+U*S->pf,y=fabsf(V)*S->pf,over=y/S->ph-1;if(over>0){y=S->ph*MAX(1-over,0);dim=expf(-over*2.5f);}float a=CL(log2f(MAX(su*S->pf*2.2f,1)),0,PL-1.001f),b=CL(log2f(MAX(sv*S->pf*2.2f,1)),0,PL-1.001f);int i=(int)a,j=(int)b;a-=i;b-=j;
        for(int q=0;q<4;q++){float k=(q&1?a:1-a)*(q&2?b:1-b);if(k<1e-3f)continue;int m=i+(q&1),n=j+(q>>1),w=MAX(S->pw>>m,1),h=MAX(S->ph>>n,1);float yy=S->ph-y;bil(S->pic+S->poff[n*PL+m],w,h,3,x/(1<<m),yy/(1<<n),k,o);}
        float e=0;if(x<0)e=-x;if(x>S->pw)e=MAX(e,x-S->pw);dim*=expf(-e/(.12f*S->pw));o[0]*=dim;o[1]*=dim;o[2]*=dim;return;}
    if(V<0)dim=1-.55f*sm(0,.25f,-V);float ro=.026f*(1-MAX(land,0));V=sqrtf(V*V+ro*ro);    /* looking down into the next wave, which shows the sky again */
    float q[4]={0,0,0,0},l=CL(log2f(MAX(sv*2.f/S->dv,1)),0,S->nl-1.001f);int j=(int)l;l-=j;float x=(U-S->u0)/S->du,y=V/S->dv;
    bil(S->soft[j],S->nu,S->nv>>j,4,x,y/(1<<j),1-l,q);if(l>1e-3f)bil(S->soft[j+1],S->nu,S->nv>>(j+1),4,x,y/(2<<j),l,q);
    o[0]=q[0];o[1]=q[1];o[2]=q[2];if(land<0)return;                  /* only the soft part is wanted (mist) */
    float a=(U-S->mu)/S->mr,b=(V-S->mv)/(S->mr*.965f),s=su/S->mr,t=MAX(sv/S->mr,.004f);
    if(fabsf(a)<1+3*s&&fabsf(b)<1+4*t){                               /* the moon: how much of an upright slice of it is inside the soft eye */
        float g=CL(sqrtf(s/6),0,1)*31,h=fabsf(a)/(1+3*s)*255;int i=MIN((int)g,30),k=MIN((int)h,254);g-=i;h-=k;const float*T=S->chord+256*i+k;float c=(T[0]*(1-h)+T[1]*h)*(1-g)+(T[256]*(1-h)+T[257]*h)*g;
        float w_=fabsf(a),e_=MAX(s,.004f),m=(phi((1-w_)/e_)-phi((-1-w_)/e_))*(phi((b+c)/t)-phi((b-c)/t));
        if(m>1e-4f){float z=CL(log2f(MAX(MAX(s,t)*64.f,1)),0,3.999f);int e=(int)z;z-=e;float tx=0;float xx=(CL(a,-1,1)*.5f+.5f)*128,yy=(CL(b,-1,1)*.5f+.5f)*128;
            {float r=0;bil(S->mtex+16384*e,128,128,1,xx,yy,1-z,&r);bil(S->mtex+16384*(e+1),128,128,1,xx,yy,z,&r);tx=r;}
            tx=.80f+(tx-.80f)*(.3f+.7f*face);m*=tx*q[3]*q[3];float w=CL(.5f+.5f*b,0,1);o[0]+=m*S->mc[0];o[1]+=m*S->mc[1]*(.93f+.07f*w);o[2]+=m*S->mc[2]*(.82f+.18f*w);}}
    float lv=CL(log2f(MAX(MAX(su,sv*.3f)*2/S->sdu,1)),0,S->nsl-1.001f);int e=(int)lv;float hv=MAX(sv,1e-5f);
    if(V<.11f+3*hv)for(int r=0;r<2;r++){                               /* the shore: far hills, then the dark line of trees, standing in mist */
        const float*h=S->shore+(r*S->nsl+e)*S->ns;float p=CL((U-S->su0)/S->sdu,0,S->ns-1.001f);int i=(int)p;p-=i;float H=h[i]*(1-p)+h[i+1]*p,c=phi((H-V)/hv)*land,mist=expf(-V/(r?.0075f:.016f));
        const float*C=S->sc+6*r;for(int k=0;k<3;k++)o[k]=o[k]*(1-c)+c*(C[k]+(C[3+k]*(q[k]*.8f+.002f)-C[k])*mist*.8f);}
    if(V<.03f+4*hv)for(int i=0;i<S->nw;i++){const float*p=S->lamps+6*i;float d=U-p[0],su2=su*su+p[2]*p[2];if(d*d>12*su2)continue;float sv2=sv*sv+p[2]*p[2],w=V-p[1];w=d*d/su2+w*w/sv2;if(w>16)continue;w=expf(-.5f*w)*p[2]*p[2]/sqrtf(su2*sv2);for(int k=0;k<3;k++)o[k]+=w*p[3+k];}
    if(dim<1)for(int k=0;k<3;k++)o[k]*=dim;
}
/* ── the water.  R = n x 8: x, z, age, strength, k0 (2 pi / ring width), w0 (how fast it beats), damping so far, kind (0 ring, 1 long swell)
   the picture of a ring is the exact far form of a drop's splash: at distance r after t seconds only one ripple length can have arrived there, so its phase is known without adding anything up.
   whatever is finer than a pixel (or quicker than a picture) is taken out of the slope and put into the blur, so the distance is soft and never sparkles */
void water(float*L,int W,int H,float f,float cx,float hy,float h,float cam,const float*R,int n,const Sky*S,float rough,float calm,const float*body,const float*mist,float zm,float shut,float*UV){
    int y0=CL((int)ceilf(hy-.5f),0,H),Hw=H-y0;size_t N=(size_t)W*(Hw>0?Hw:1);float*B=malloc(sizeof(float)*N*5);     /* U V fresnel su2 sv2 */
#pragma omp parallel
    {
    int st=MIN(W,H)>=900?2:1,V_=W/st+2;                             /* on a large picture the slope is worked out at every second pixel across: rings are never that fine sideways */
    float*a=malloc(sizeof(float)*V_*4);
#pragma omp for schedule(dynamic,8)
    for(int y=y0;y<H;y++){
        float*sx=a,*sz=a+V_,*vx=a+2*V_,*vz=a+3*V_;memset(a,0,sizeof(float)*4*V_);float D=MAX((y+.5f-hy)/f,1e-5f),z=h/D,fx=z/f,fz=z*z/(f*h);fx*=.62f;fz*=.62f;float iz=z/f,is=iz*st,c0=(.5f-cx)*iz;
        for(int i=0;i<n;i++){const float*r=R+8*i;float dz=z+cam-r[1],t=r[2],A=r[3],k0=r[4],w0=r[5],dm=r[6];if(A<1e-5f)continue;float dz2=dz*dz,fz2=dz2*fz*fz,fx2=fx*fx;
            if(r[7]<.5f){
                float s=w0*w0/(k0*k0*k0),c1=4/(9*s*t*t),ik=c1/k0,km=1;while(2*logf(km)+2-2*km-dm*(km*km-1)>-4.8f)km+=.15f;float R2=km/ik,im=1/km;if(dz2>=R2)continue;
                float w=sqrtf(R2-dz2),xa=(r[0]-w-c0)/is,xb=(r[0]+w-c0)/is;int x0=MAX((int)ceilf(xa),0),x1=MIN((int)floorf(xb),V_-1);float th=w0*w0*shut*shut/24,rx=r[0],g=c1*c1*.5f,c3=c1/3;
#pragma omp simd
                for(int x=x0;x<=x1;x++){float dx=x*is+c0-rx,r2=dx*dx+dz2+1e-7f,rr=sqrtf(r2),q=r2*ik,b=1-q*q*im*im,E=A*q*q*b*b*expf(2-2*q-dm*q*q),F=expf(-g*r2*(dx*dx*fx2+fz2)-th*q*q*q),v=E*E*.5f*(1-F*F),e=E*F*sinf(c3*r2*rr)/rr,i2=v/r2;sx[x]-=e*dx;sz[x]-=e*dz;vx[x]+=i2*dx*dx;vz[x]+=i2*dz2;}
            }else{
                float g=w0*w0/k0,c1=g*t*t*.25f,ik=c1/k0,R2=ik/.035f;if(dz2>=R2)continue;
                float w=sqrtf(R2-dz2),xa=(r[0]-w-c0)/is,xb=(r[0]+w-c0)/is;int x0=MAX((int)ceilf(xa),0),x1=MIN((int)floorf(xb),V_-1);float rx=r[0];
#pragma omp simd
                for(int x=x0;x<=x1;x++){float dx=x*is+c0-rx,r2=dx*dx+dz2+1e-4f,rr=sqrtf(r2),q=ik/r2,k=c1/r2,E=A*q*q*expf(2-2*q-dm*q*q-.5f*k*k*(dx*dx*fx2+fz2)/r2),e=E*sinf(c1/rr)/rr;sx[x]+=e*dx;sz[x]+=e*dz;}
            }}
        float*u=B+(size_t)(y-y0)*W*5;float r0=rough*(.25f+sm(5,60,z)*1.6f);r0*=r0;
        for(int x=0;x<W;x++){int i=x/st;float t=(x-i*st)*(st==2?.5f:0),X=(x+.5f-cx)/f,p=(sx[i]+(sx[i+1]-sx[i])*t)*calm,q=(sz[i]+(sz[i+1]-sz[i])*t)*calm,nn=1/(1+p*p+q*q),c=X*p+D+q;c=MAX(c,.012f);float d=2*c*nn,rz=MAX(1-d*q,.15f),co=c*sqrtf(nn/(1+X*X+D*D)),fr=1-co;fr=.02f+.98f*fr*fr*fr*fr*fr;
            float VX=(vx[i]+(vx[i+1]-vx[i])*t)*calm*calm+r0,VZ=(vz[i]+(vz[i+1]-vz[i])*t)*calm*calm+r0;float*o=u+5*x;o[0]=(X-d*p)/rz;o[1]=(d-D)/rz;o[2]=fr;o[3]=4*(D*D*VX+X*X*VZ);o[4]=4*VZ;}
    }
    free(a);
#pragma omp for schedule(dynamic,8)
    for(int y=0;y<H;y++){float px=.5f/f;
        if(y<y0){float V=(hy-y-.5f)/f;for(int x=0;x<W;x++)look_up(S,(x+.5f-cx)/f,MAX(V,1e-6f),px,px,1,1,L+3*(y*W+x));continue;}
        float D=MAX((y+.5f-hy)/f,1e-5f),z=h/D,m=1-expf(-powf(z/zm,1.3f));const float*b=B+(size_t)(y-y0)*W*5,*bu=y>y0?b-5*W:b,*bd=y<H-1?b+5*W:b;float ky=(y>y0&&y<H-1)?.25f:.5f,land=1-sm(.07f,.20f,D);
        float M[3*(W/16+3)];int fog=m>.002f;if(fog)for(int i=0;i<=W/16+1;i++){look_up(S,(i*16-cx)/f,.020f,.03f,.014f,-1,0,M+3*i);for(int k=0;k<3;k++)M[3*i+k]*=m*mist[k];}
        for(int x=0;x<W;x++){const float*c=b+5*x,*l=x>0?c-5:c,*r=x<W-1?c+5:c,*u=bu+5*x,*d=bd+5*x;float kx=(x>0&&x<W-1)?.25f:.5f;
            float ux=(r[0]-l[0])*kx,uy=(d[0]-u[0])*ky,wx=(r[1]-l[1])*kx,wy=(d[1]-u[1])*ky,su=sqrtf(ux*ux+uy*uy+c[3]),sv=sqrtf(wx*wx+wy*wy+c[4]),o[3],F=c[2];
            float a=logf((sv+1e-9f)/px),e2=logf((su+1e-9f)/px);look_up(S,c[0],c[1],su,sv,land,expf(-1.2f*(a*a+e2*e2)),o);const float*g=M+3*(x>>4);float e=((x&15)+.5f)/16;
            float*p=L+3*(y*W+x);for(int k=0;k<3;k++){float w=o[k]*F+body[k]*(1-F);p[k]=fog?w*(1-m)+g[k]*(1-e)+g[k+3]*e:w;}
            if(UV){float*q=UV+4*(y*W+x);q[0]=c[0];q[1]=c[1];q[2]=sv;q[3]=F*(1-m);}}}
    }
    free(B);
}
