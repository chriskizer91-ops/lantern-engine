/* the metal of the clock.  every part is a plate cut from an exact distance formula, lying at its own depth.  for each pixel the ray goes through the plates from the front to the back:
   the top face (bevel, engraving, brushed shine, shadows of whatever hangs above), the cut walls (lit from behind), and what is left of the ray reaches the light behind the work.
   edges, grooves and letters are all measured against the width one pixel (or the lens blur) covers there, so nothing crawls at any distance. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <omp.h>
#define TAU 6.2831853f
#define MINF(a,b) ((a)<(b)?(a):(b))
#define MAXF(a,b) ((a)>(b)?(a):(b))
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
typedef struct{float kind,x,y,z,h,a, r0,r1,n1,n0, rh,ns,sw,sb, pk,pn,pa,pb,pw, mat,sty,tx, bl,q0,q1,bev,gain,rmin,rmax,ca,sa,fog;}Pl;   /* one plate, 32 numbers.  see clock.py: plate() */
typedef struct{const float*d;const float*c;int w,h;float hb;}Tx;                                     /* lettering: distances, and coverage in smaller and smaller copies */
void threads(int n){omp_set_num_threads(n);}
static inline float sst(float a,float b,float x){float t=CL((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline float smin(float a,float b,float k){float h=k-fabsf(a-b);if(h<=0)return MINF(a,b);h/=k;return MINF(a,b)-h*h*k*.25f;}
static inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
static inline float at2(float y,float x){float ax=fabsf(x),ay=fabsf(y),mx=MAXF(ax,ay),mn=MINF(ax,ay),a=mn/(mx+1e-12f),s=a*a,r=((((((-.0040540580f*s+.0218612288f)*s-.0559098861f)*s+.0964200441f)*s-.1390853351f)*s+.1994653599f)*s-.3332985605f)*s*a+a;if(ay>ax)r=1.57079637f-r;if(x<0)r=3.14159274f-r;return y<0?-r:r;}
static inline float fsin(float x){float s=x*x;return x*(1-s*(.16666667f-s*(.0083333f-s*(.000198412f-s*.0000027557f))));}
static inline float fcos(float x){float s=x*x;return 1-s*(.5f-s*(.0416666f-s*(.00138888f-s*(.0000248015f-s*.00000027557f))));}
static inline float fexp(float x){if(x<-30)return 0;x*=1.44269504f;float f=floorf(x);x-=f;union{int32_t i;float f;}u;u.i=((int)f+127)<<23;return u.f*(1+x*(.69314718f+x*(.24015f+x*(.0558f+x*.00895f))));}
static inline float flog2(float x){union{float f;int32_t i;}u;u.f=x;float e=(float)((u.i>>23)-127);u.i=(u.i&0x7fffff)|0x3f800000;float m=u.f-1;return e+m*(1.4249f-m*(.5850f-m*.1601f));}
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline float fold(float a,float n){float f=a*n*(1/TAU);return f-floorf(f+.5f);}
/* ── the tarnish: one square of noise with smaller copies, looked up at the fineness that fits */
static const float*NZ;static int NL;static int NO[12];
void noise_is(const float*t){NZ=t;NL=0;int o=0;for(int n=512;n>=4;n/=2){NO[NL++]=o;o+=n*n;}}
static inline float nz1(int l,float u,float v){int n=512>>l,m=n-1;u*=n;v*=n;float fu=floorf(u),fv=floorf(v);int a=(int)fu,b=(int)fv;u-=fu;v-=fv;const float*p=NZ+NO[l],*q=p+((b+1)&m)*n;p+=(b&m)*n;b=(a+1)&m;a&=m;float x=p[a]+(p[b]-p[a])*u,y=q[a]+(q[b]-q[a])*u;return x+(y-x)*v;}
static inline float nz(float u,float v,float fw){float l=fw>0?flog2(fw*512+1e-9f):0;if(l<=0)return nz1(0,u,v);if(l>=NL-1)return 0;int i=(int)l;l-=i;return nz1(i,u,v)*(1-l)+(i+1<NL?nz1(i+1,u,v)*l:0);}
/* ── shapes.  below zero: metal; above: air */
static inline float teeth(float r,float th,float rp,float N,int in){float m=2*rp/N,x=fabsf(fold(th,N))*TAU*r/N,y=in?rp-r:r-rp,w=.755f*m-.34f*y-.09f*y*y/m;return smin(smax((x-w)*.94f,y-.92f*m,.22f*m),y+1.12f*m,.42f*m);}
static float hole(const Pl*p,float r,float th){                                                       /* the openwork: below zero in the openings */
    int k=(int)p->pk;float y=r-p->pa,band=fabsf(y)-p->pb;if(band>p->pb*.6f+.1f)return band;
    if(k==1){float s=TAU*r/p->pn,x=fabsf(fold(th,p->pn))*s,hw=.5f*s*p->pw,rr=MINF(hw,p->pb)*.999f,qx=x-hw+rr,qy=fabsf(y)-p->pb+rr;return sqrtf(MAXF(qx,0)*MAXF(qx,0)+MAXF(qy,0)*MAXF(qy,0))+MINF(MAXF(qx,qy),0)-rr;}
    if(k==2){float D=TAU/p->pn,f=fold(th,p->pn)*D,px=r*fcos(f),py=fabsf(r*fsin(f)),d=1e9f;for(int j=-1;j<3;j++){float c=j<0?p->q0:j==0?1:j==1?p->q0:2*p->q0*p->q0-1,s=j<0?-p->q1:j==0?0:j==1?p->q1:2*p->q0*p->q1;float dx=px-p->pa*c,dy=py-p->pa*s,e=fabsf(sqrtf(dx*dx+dy*dy)-p->pb)-p->pw;d=MINF(d,e);}return smax(band,-d,.02f*p->pb);}
    if(k==3){float s=TAU*r/p->pn,g=fold(th,p->pn),x=fabsf(g)*s,hw=.5f*s*p->pw,ys=.12f*p->pb,R=1.7f*hw,d;if(y>ys){float a=x+R-hw,b=y-ys;d=sqrtf(a*a+b*b)-R;}else d=MAXF(x-hw,-p->pb-y);
        float x2=(.5f-fabsf(g))*s,ro=.17f*s;float a=p->pb*.70f,e=1e9f;float yy=y-a;e=sqrtf(x2*x2+(yy-ro*.62f)*(yy-ro*.62f))-ro*.66f;float e2=sqrtf((x2-ro*.6f)*(x2-ro*.6f)+(yy+ro*.42f)*(yy+ro*.42f))-ro*.66f;e=smin(e,e2,ro*.12f);return MINF(d,e);}
    if(k==4){float f=fold(th,p->pn)*TAU/p->pn,a=r*fcos(f)-p->pa,b=r*fsin(f);return sqrtf(a*a+b*b)-p->pb;}
    return 1e9f;
}
#define TH (got?th:(got=1,th=at2(y,x)-p->a-da))      /* the direction is dear, so it is only worked out where it matters */
static float wheel(const Pl*p,float r,float x,float y,float da){
    int got=0;float th=0;float o=p->n1>0?(r>p->r1*(1+2.6f/p->n1)?r-p->r1*(1+1.84f/p->n1):r<p->r1*(1-6/p->n1)?r-p->r1*(1-2.24f/p->n1):teeth(r,TH,p->r1,p->n1,0)):r-p->r1;
    float i=p->n0>0?(r<p->r0*(1-2.6f/p->n0)?p->r0*(1-1.84f/p->n0)-r:r>p->r0*(1+6/p->n0)?p->r0*(1+2.24f/p->n0)-r:teeth(r,TH,p->r0,p->n0,1)):p->r0-r;
    float d=MAXF(o,i);if(p->pk>0&&fabsf(r-p->pa)<p->pb*1.6f+.1f)d=smax(d,-hole(p,r,TH),.004f*p->pa+.002f);
    if(p->ns>0&&r<p->r0*1.03f+p->sw){float u=r/p->r0,g=fabsf(fold(TH-p->sb*u,p->ns))*TAU/p->ns,w=p->sw*(1.25f-.45f*u*(2-u)),s=(g<1.57f?r*fsin(g):r)-w;s/=sqrtf(1+p->sb*p->sb*u*u);s=MAXF(s,r-p->r0-.02f*p->r0);d=smin(d,s,p->sw*2.2f);d=smin(d,r-p->rh,p->sw*1.8f);}
    else if(p->rh>0)d=MINF(d,r-p->rh);
    if(p->q0>0&&p->pk!=2)d=MAXF(d,p->q0-r);                                                           /* a hole for the arbor */
    return d;
}
static float hand(const Pl*p,float s,float w){                                                        /* s along, w across.  r1 long, r0 tail, sw half width */
    float L=p->r1,aw=fabsf(w),W=p->sw,wide=p->q1+2*p->pw+.02f,slim=MAXF(p->rh,W*3.f)+.02f,off=fabsf(s-p->q0)-wide;if(aw>slim+.5f&&(off>.5f||aw>wide+.5f))return .5f;int k=(int)p->sty;float d;
    if(k==2){d=MAXF(aw-W,MAXF(s-L,-p->r0-s));float e=sqrtf((s+p->r0)*(s+p->r0)+w*w);d=smin(d,fabsf(e-W*5)-W*1.6f,W*2);return smin(d,sqrtf(s*s+w*w)-p->rh,W*4);}
    float u=CL(s/L,0,1),prof=W*(k?1-.45f*u:1-.80f*u);d=(aw-prof)*.995f;d=MAXF(d,MAXF(s-L,-p->r0-s));                                        /* q0,q1: where the ring stands and how wide it is */
    float e=sqrtf((s-p->q0)*(s-p->q0)+w*w);d=smax(d,-(e-p->q1),.01f);d=smin(d,fabsf(e-p->q1-p->pw)-p->pw,W*1.2f);d=smin(d,sqrtf((s+p->r0)*(s+p->r0)+w*w)-W*1.15f,W*2);
    return smin(d,sqrtf(s*s+w*w)-p->rh,W*3.f);
}
static float star12(const Pl*p,float r,float th){                                                      /* the ticking wheel: n1 slots for the pin, hollows for the lock.  r1 tip, r0 slot bottom, sw slot half width, q0 distance of the driver, q1 radius of the hollow */
    float D=TAU/p->n1,f=fabsf(fold(th,p->n1))*D,x=r*fcos(f),y=r*fsin(f),d=r-p->r1;float sl=x>p->r0?y-p->sw:sqrtf((x-p->r0)*(x-p->r0)+y*y)-p->sw;
    float c=p->ca,s=p->sa,dx=x-p->q0*c,dy=y-p->q0*s,h=sqrtf(dx*dx+dy*dy)-p->q1;d=smax(d,-sl,.012f);d=smax(d,-h,.012f);
    if(p->pk>0)d=smax(d,-hole(p,r,th),.004f);return MAXF(d,p->rh-r);
}
static float cam(const Pl*p,float s,float w){                                                         /* the driver: a lock with a bite out of it (r1), an arm and the pin (at r0) */
    float r=sqrtf(s*s+w*w),d=r-p->r1,b=sqrtf((s-p->q0)*(s-p->q0)+w*w)-p->q1;d=smax(d,-b,.01f);return d;
}
static float wires(const Pl*p,float x,float y,float r){                                               /* the lines of an astrolabe: equal height above the horizon and equal direction, seen from latitude q0.  circles stay circles in this projection */
    float R=p->q1,o=r/R,k=1/(1+o*o),X=2*x/R*k,Y=2*y/R*k,Z=(1-o*o)*k,cl=p->ca,sl=p->sa,h=Y*cl+Z*sl,g=2*k/R,al=asinf(CL(h,-1,1)),d=1e9f;const float st=.17453293f;
    if(al>-.05f){float f=al/st;f=fabsf(f-floorf(f+.5f))*st/g;d=f-p->sw;float ca=sqrtf(MAXF(1-h*h,1e-4f)),nn=Y*sl-Z*cl,az=at2(X,-nn),q=az/(st*1.5f);q=fabsf(q-floorf(q+.5f))*st*1.5f*ca/g;if(al<1.39f)d=MINF(d,q-p->sw*.8f);}
    float hz=fabsf(al)/g-p->sw*2.4f;d=MINF(d,hz);if(al<-.02f)d=MAXF(d,-(al+.02f)/g);
    d=MINF(d,fabsf(r-R)-p->sw*1.8f);return MAXF(d,MAXF(r-p->r1,p->r0-r));
}
static inline float sdf(const Pl*p,float x,float y,float da){                                          /* x,y from the middle of the plate */
    int k=(int)p->kind;float r=sqrtf(x*x+y*y);
    if(k==1)return wheel(p,r,x,y,da);
    if(k==2){float f=fold(at2(y,x)-p->a,p->n1)*TAU/p->n1,a=r*(p->n1<3?cosf(f):fcos(f))-p->r0,b=r*(p->n1<3?sinf(f):fsin(f));return sqrtf(a*a+b*b)-p->r1;}
    if(k==4)return star12(p,r,at2(y,x)-p->a-da);
    if(k==6)return wires(p,x,y,r);
    float c=p->ca,s=p->sa;if(da!=0){float C=cosf(p->a+da);s=sinf(p->a+da);c=C;}
    float u=x*c+y*s,w=-x*s+y*c;return k==3?hand(p,u,w):cam(p,u,w);
}
/* ── engraving */
static inline float box(float d,float hw,float fw){float a=CL(d+fw*.5f,-hw,hw)-CL(d-fw*.5f,-hw,hw);return a/fw;}             /* how much of the pixel lies on a line of half width hw */
static inline float vee(float d,float hw,float fw){float k=hw/fw*3.2f-.45f;if(k<=0)return 0;k=MINF(k,1);float a=1-MINF(fabsf(d+fw*.5f)/hw,1),b=1-MINF(fabsf(d-fw*.5f)/hw,1);return (b-a)*hw/fw*k;}   /* slope of a V-shaped groove, averaged over the pixel; one too fine to show its two sides is only a dark line */
typedef struct{float gr,gt,ink,gold,rough;}En;                                                        /* slopes outward and around, dark filling, gold inlay */
static inline void ringline(En*e,float d,float hw,float fw,float ink){if(fabsf(d)<hw+fw){e->gr+=vee(d,hw,fw);e->ink=MAXF(e->ink,box(d,hw,fw)*ink);}}
static inline void ticks(En*e,float th,float r,float n,float hw,float fw,float ink){float s=TAU*r/n,d=fold(th,n)*s,f=CL(2.2f-fw/(s*.58f),0,1);if(f<=0){e->ink=MAXF(e->ink,2*hw/s*ink);return;}if(fabsf(d)<hw+fw){e->gt+=vee(d,hw,fw)*f;e->ink=MAXF(e->ink,box(d,hw,fw)*ink*f);}if(f<1)e->ink=MAXF(e->ink,2*hw/s*ink*(1-f));}
static inline float txc(const Tx*t,int l,float u,float v){const float*p=t->c;int w=t->w,h=t->h;for(int i=0;i<l;i++){p+=w*h;w>>=1;h>>=1;}u=u*w-.5f;v=v*h-.5f;float fu=floorf(u),fv=floorf(v);int a=(int)fu,b=(int)fv;u-=fu;v-=fv;a=((a%w)+w)%w;int a1=a+1<w?a+1:0;if(b<0||b>=h-1)return 0;return (p[b*w+a]*(1-u)+p[b*w+a1]*u)*(1-v)+(p[b*w+w+a]*(1-u)+p[b*w+w+a1]*u)*v;}
static inline float txd(const Tx*t,float u,float v){int w=t->w,h=t->h;u=u*w-.5f;v=v*h-.5f;float fu=floorf(u),fv=floorf(v);int a=(int)fu,b=(int)fv;u-=fu;v-=fv;a=((a%w)+w)%w;int a1=a+1<w?a+1:0;if(b<0||b>=h-1)return 1;const float*p=t->d;return (p[b*w+a]*(1-u)+p[b*w+a1]*u)*(1-v)+(p[b*w+w+a]*(1-u)+p[b*w+w+a1]*u)*v;}
/* letters along a ring: th measured from the plate's own zero, tops outward.  gives how much of the pixel is letter, and the slopes of the chisel */
static float letters(const Tx*t,float r,float th,float rm,float hb,float fw,float*gr,float*gt){float v=.5f-(r-rm)/hb;if(v<0||v>1)return 0;float u=.25f-th*(1/TAU);u-=floorf(u);float tex=hb/t->h,l=fw/tex;
    if(l<1.6f){float d=txd(t,u,v)*hb,e=tex*1.2f,du=e/(TAU*rm),dv=e/hb;if(d<fw&&d>-hb){float a=(txd(t,u,v-dv)-txd(t,u,v+dv))*hb/(2*e),b=(txd(t,u-du,v)-txd(t,u+du,v))*hb/(2*e);float in=CL(.5f-d/fw,0,1);*gr=a*in;*gt=b*in;return in;}return 0;}
    *gr=*gt=0;l=flog2(l);int i=(int)l;l-=i;if(i>4){i=4;l=0;}return txc(t,i,u,v)*(1-l)+(i<4?txc(t,i+1,u,v):txc(t,i,u,v))*l;}
static float gems(const Pl*p,float x,float y,float fw,float*gx,float*gy,float*big){float SC=1/p->pw;x*=SC;y*=SC;fw*=SC;                    /* gold stars let into the enamel */
    const float c=.17f;float best=0;int ix=(int)floorf(x/c),iy=(int)floorf(y/c);
    for(int j=iy-1;j<=iy+1;j++)for(int i=ix-1;i<=ix+1;i++){uint32_t h=hsh((uint32_t)(i*73856093)^(uint32_t)(j*19349663)^77);if((h&15)>6)continue;float a=(h>>4&255)/255.f,b=(h>>12&255)/255.f,m=(h>>20&255)/255.f;m=m*m*m*m;float R=.0055f+.050f*m,dx=x-(i+.15f+.7f*a)*c,dy=y-(j+.15f+.7f*b)*c,q=fabsf(dx)+fabsf(dy);if(q>R*1.5f+fw)continue;
        float ax=fabsf(dx),ay=fabsf(dy),d1=(MINF(ax,ay)*3.1f+MAXF(ax,ay)-R)*.30f,sx=(ax+ay)*.7071f,sy=fabsf(ax-ay)*.7071f,d2=(MINF(sx,sy)*2.5f+MAXF(sx,sy)-R*.36f)*.37f,d=MINF(d1,d2),k=CL(.5f-d/fw,0,1)*MINF(1,R*1.1f/fw);
        if(k>best){best=k;float e=MAXF(ax,ay)>1e-6f?1:0;*gx=(ax<ay?(dx>0?1:-1):0)*.6f*e;*gy=(ax<ay?0:(dy>0?1:-1))*.6f*e;*big=m;}}
    return best;}
/* ── the scene */
typedef struct{int W,H,np,nt,nb,nr;const Pl*P;const Tx*T;const float*beam;const float*wave;const float*tone;float g[80];}Sc;
#define G(i) (s->g[i])
/* light behind the work at a place: a warm floor, the twelve rays, and the rings that travel outward */
static inline void behind(const Sc*s,float x,float y,float*c){float r=sqrtf(x*x+y*y),a=(.25f-at2(y,x)*(1/TAU));a-=floorf(a);a*=s->nb;int i=(int)a;if(i>=s->nb)i=0;float u=a-i;int j=i+1<s->nb?i+1:0;const float*b=s->beam;float q=r*G(40);int k=(int)q;float w=0;if(k<s->nr-1){q-=k;w=s->wave[k]*(1-q)+s->wave[k+1]*q;}
    float near=r*G(41),f=near/(.12f+near)*1.12f,k1=(r*G(43))*(r*G(43)),core=G(42)/(1+k1+.10f*k1*k1)+G(44)/(1+.25f*near*near*near);float q1=sqrtf(core),hot[3]={core/(.35f+.65f*q1),core,core*q1*1.1f};float fa=f/(1+near*near*.22f);for(int m=0;m<3;m++)c[m]=G(45+m)*hot[m]+(b[3*i+m]*(1-u)+b[3*j+m]*u)*fa+G(48+m)*w;}
static float dark(const Sc*s,const uint8_t*up,float x,float y,float z,float fw,float*ao){                /* how much moonlight gets past the plates above.  up: which of them can matter here, how many first */
    float v=1,o=1;for(int n=up[0],i=1;i<=n;i++){if(up[i]&128){v*=.06f;o*=.577f;if(v<.02f)break;continue;}const Pl*p=s->P+up[i];float g=p->z-p->h*.5f-z;if(p->kind==6&&fw>.03f)continue;float X=x+G(12)*g-p->x,Y=y+G(13)*g-p->y,r2=X*X+Y*Y,so=.20f*g+fw*.7f+.004f,hi=p->rmax+so,lo=p->rmin-so;if(r2>hi*hi||lo>0&&r2<lo*lo)continue;
        float d=sdf(p,X,Y,0),k=.94f*(1-sst(-so,so,d));v*=1-k;o*=1-.45f*k;if(v<.02f)break;}
    float X=(x-G(51))*G(53),Y=(y-G(52))*G(53),q=X*X+Y*Y,pool=G(54)+(1-G(54))*fexp(-q)*CL(.86f+.42f*nz1(3,x*.18f*G(53)+G(63)*.5f+.2f,y*.18f*G(53)),.2f,1.3f);*ao=o*(.35f+.65f*pool);return v*pool;}
static const float F0[8][3]={{1.f,.66f,.29f},{.80f,.78f,.73f},{.050f,.086f,.205f},{.05f,.05f,.05f},{.98f,.68f,.34f},{.06f,.05f,.05f},{.9f,.9f,.92f},{.60f,.60f,.62f}};
static const float RO[8][4]={{.070f,.34f,.9f,.035f},{.16f,.34f,.55f,.10f},{.05f,.20f,2.2f,.012f},{.04f,.04f,1.f,0},{.07f,.34f,.9f,.05f},{.05f,.05f,1.f,0},{.3f,.3f,.3f,.4f},{.04f,.16f,1.2f,.03f}};      /* shine along the brush, across it, polish, chalkiness */
/* what the metal mirrors: a tall cold window up on one side, a fainter one low on the other, a warm floor of light far below, and the dark */
static inline void room(const Sc*s,float x,float y,float z,float*c){float a=x*G(15)+y*G(16)+z*G(17),b=x*G(18)+y*G(19)+z*G(20);a=a>0?a*a:0;a=a*a;float a2=a*a;b=b>0?b*b*b:0;b*=b;float w=z<.2f?(.2f-z)*(.2f-z):0;for(int m=0;m<3;m++)c[m]=G(21+m)*(.16f*a+1.25f*a2*a2)+G(24+m)*b+.03f*G(21+m)*(.6f+.4f*y)+G(45+m)*G(42)*w*.25f;}
static void shine(const Sc*s,int mat,const float*n,const float*t,const float*v,float shade,float ao,float rough,const float*tint,float*c){
    float bx=n[1]*t[2]-n[2]*t[1],by=n[2]*t[0]-n[0]*t[2],bz=n[0]*t[1]-n[1]*t[0];const float*ro=RO[mat];float at=ro[0]+rough,ab=ro[1]+rough*.5f,sum[3]={0,0,0};
    for(int q=0;q<2;q++){const float*l=&s->g[q?18:15];const float*I=&s->g[q?24:21];float nl=n[0]*l[0]+n[1]*l[1]+n[2]*l[2];if(nl<=0)continue;float hx=l[0]+v[0],hy=l[1]+v[1],hz=l[2]+v[2],hn=hx*n[0]+hy*n[1]+hz*n[2],ht=hx*t[0]+hy*t[1]+hz*t[2],hb=hx*bx+hy*by+hz*bz;if(hn<1e-3f)continue;hn=1/(hn*hn);
        float e=fexp(-(ht*ht/(at*at)+hb*hb/(ab*ab))*hn)+.30f*fexp(-(ht*ht/(at*at*9)+hb*hb/(ab*ab*2.2f))*hn),k=(e*(q?.8f:1.f)*sqrtf(nl)+ro[3]*nl)*(q?.35f+.65f*ao:shade);for(int m=0;m<3;m++)sum[m]+=I[m]*k;}
    float nv=n[0]*v[0]+n[1]*v[1]+n[2]*v[2],E[3];room(s,2*nv*n[0]-v[0],2*nv*n[1]-v[1],2*nv*n[2]-v[2],E);float fr=1-CL(nv,0,1);fr*=fr;fr=fr*fr;
    for(int m=0;m<3;m++){float f=tint[m]+(1-tint[m])*fr*.6f;c[m]=f*(sum[m]+E[m]*ro[2]*(.25f+.75f*shade)*ao);}
}
/* the moon: a ball, half silver and half blued, turned by its phase.  dx,dy,dz: the spot on the ball */
static void ball(const Sc*s,int me,const uint8_t*up,float dx,float dy,float dz,float fw,const float*v,float*c){
    const Pl*p=s->P+me;float t[3]={1,0,0},n[3]={dx,dy,dz},ao,shade=dark(s,up,p->x,p->y,p->z,fw,&ao),tint[3]={F0[6][0],F0[6][1],F0[6][2]};
    float ph=p->q0,ca=cosf(ph),sa=sinf(ph),ux=dx*p->ca+dy*p->sa,uy=-dx*p->sa+dy*p->ca,lx=ux*ca+dz*sa,lz=-ux*sa+dz*ca,edge=CL(.5f+lz*p->r1/(fw*1.5f+.012f*p->r1),0,1);
    float f=fw/p->r1,m1=nz(lx*.21f+.3f,uy*.21f+.1f,f*.21f),m2=nz(lx*.8f,uy*.8f+.4f,f*.8f),sea=sst(-.05f,.55f,m1+.25f*m2),wrap=CL(.35f+.65f*(dx*G(15)+dy*G(16)+dz*G(17)),0,1),A[3],B[3],st[3]={.10f,.16f,.36f};shine(s,2,n,t,v,shade,ao,.08f,st,B);shine(s,6,n,t,v,shade,ao,.15f,tint,A);
    float rim=.55f+.45f*CL(dx*v[0]+dy*v[1]+dz*v[2],0,1);for(int m=0;m<3;m++){float al=(1-.50f*sea)*(1+.16f*m2),si=(G(30+m)*wrap*(.3f+.7f*shade)*rim+G(33)*G(30+m)*rim)*al+.25f*A[m];c[m]=B[m]*(1-edge)+si*edge;}
}
static void face(const Sc*s,int me,const uint8_t*up,float x,float y,float d,float fw,const float*v,float*c){               /* the top of plate `me` at x,y (from its middle) */
    const Pl*p=s->P+me;int mat=(int)p->mat,sty=(int)p->sty,kind=(int)p->kind;float r=sqrtf(x*x+y*y)+1e-6f,ex=x/r,ey=y/r,th=0,X=x+p->x,Y=y+p->y;En e={0,0,0,0,0};float tint[3]={F0[mat][0],F0[mat][1],F0[mat][2]};
    float n[3]={0,0,1},t[3]={-ey,ex,0},ao,shade=dark(s,up,X,Y,p->z,fw,&ao);float px=ex,py=ey;                /* px,py: "outward" for the slopes */
    if(kind==1||kind==4)th=at2(y,x)-p->a;
    float bev=p->bev,back[3];behind(s,X,Y,back);
    if(kind==2){                                                                                      /* domes: stones, screw heads, the moon */
        float N=p->n1,D=TAU/N,q=at2(y,x)-p->a,i=floorf(q/D+.5f),a=p->a+i*D,cx=p->r0*cosf(a),cy=p->r0*sinf(a),dx=(x-cx)/p->r1,dy=(y-cy)/p->r1,q2=dx*dx+dy*dy;if(q2>.985f){float k=sqrtf(.985f/q2);dx*=k;dy*=k;q2=.985f;}float dz=sqrtf(1-q2);
        if(mat==5){                                                                                   /* a cabochon: dark until its note sounds */
            float u=.25f-(a+0)*(1/TAU);u-=floorf(u);int k=(int)(u*12+.5f)%12;const float*w=s->tone+3*k;n[0]=dx*.75f;n[1]=dy*.75f;n[2]=sqrtf(1-.5625f*q2);t[0]=1;t[1]=0;t[2]=0;shine(s,5,n,t,v,shade,ao,.04f,tint,c);float bot=CL(.55f-.5f*(dx*G(15)+dy*G(16)),0,1.2f),core=(.35f+.65f*dz*dz)*(.4f+.9f*bot);
            for(int m=0;m<3;m++)c[m]=c[m]*1.2f+w[m]*core+(m==0?.020f:m==1?.004f:.0015f)*(.3f+core)+back[m]*.05f*core;return;}
        n[0]=dx*.8f;n[1]=dy*.8f;n[2]=sqrtf(1-.64f*q2);t[0]=-dy;t[1]=dx;t[2]=0;float a2=sqrtf(q2)+1e-6f;t[0]/=a2;t[1]/=a2;
        if(sty==1){float w=(-dx*p->ca+dy*p->sa);float sl=box(w*p->r1,.13f*p->r1,fw);tint[0]*=1-.93f*sl;tint[1]*=1-.93f*sl;tint[2]*=1-.93f*sl;}
        shine(s,mat,n,t,v,shade,ao,0,tint,c);for(int m=0;m<3;m++)c[m]*=p->gain;return;}
    if(kind==3){                                                                                      /* hands: two long facets that meet in a ridge */
        float w=-x*p->sa+y*p->ca;px=-p->sa;py=p->ca;float k=CL(w/(fw*.7f+.002f),-1,1);e.gr=-.42f*k;t[0]=p->ca;t[1]=p->sa;ex=px;ey=py;e.rough=.02f;}
    else if(kind==6){t[0]=0;t[1]=1;}
    else if(kind==5){ringline(&e,r-p->r1*.86f,.0028f,fw,.6f);ringline(&e,r-p->r1*.52f,.0028f,fw,.6f);}
    /* the engraving: looked at a little wider than one pixel, or thin slanting lines turn into dots */
    float fine=fw;fw*=1.45f;
    float w0=.012f*(p->r1-p->r0>1?1.6f:1);
    if(sty==1&&kind==1){                                                                              /* the hours: silvered, numerals filled with black, the track of minutes */
        float a=p->r0,b=p->r1,B=b-a,gr=0,gt=0;ringline(&e,r-(a+.045f*B),w0,fw,.75f);ringline(&e,r-(b-.045f*B),w0,fw,.75f);ringline(&e,r-(b-.17f*B),w0*.8f,fw,.75f);ringline(&e,r-(a+.13f*B),w0*.8f,fw,.75f);
        if(r>b-.17f*B&&r<b-.045f*B){ticks(&e,th,r,60,.016f,fw,.95f);float z=fold(th,12)*TAU/12*r;if(fabsf(z)<.07f+fw){float q=box(z,.055f,fw);e.ink=MAXF(e.ink,q);}}
        if(r>a+.045f*B&&r<a+.13f*B)ticks(&e,th,r,240,.007f,fw,.8f);
        float k=letters(s->T+(int)p->tx,r,th,a+.475f*B,.62f*B,fw,&gr,&gt);if(k>0){e.ink=MAXF(e.ink,k);e.gr+=gr*.5f*(1-k*.6f);e.gt+=gt*.5f*(1-k*.6f);}
        float ro=fold(th+TAU/24,12)*TAU/12*r,rr=r-(a+.475f*B),dm=fabsf(ro)*1.0f+fabsf(rr)*.42f-.055f;if(dm<fw)e.ink=MAXF(e.ink,CL(.5f-dm/fw,0,1)*.9f);}
    else if((sty==2||sty==3||sty==7)&&kind==1){                                                       /* a ring with names on it */
        float a=p->r0,b=p->r1,B=b-a,gr=0,gt=0,nn=sty==2?365:sty==3?360:720;float hw=.0105f*B;float bl=sty==2?0:.55f;
        if(sty!=7){ringline(&e,r-(b-.05f*B),hw,fw,bl);ringline(&e,r-(b-.22f*B),hw,fw,bl);ringline(&e,r-(a+.05f*B),hw,fw,bl);if(r>b-.22f*B&&r<b-.05f*B){ticks(&e,th,r,nn,TAU*r/nn*.12f,fw,bl);{float z=fold(th,sty==2?73:72)*TAU/(sty==2?73:72)*r;if(fabsf(z)<TAU*r/nn*.22f+fw)e.ink=MAXF(e.ink,box(z,TAU*r/nn*.22f,fw)*bl);}}
            if(r<b-.22f*B&&r>a+.05f*B)ticks(&e,th+TAU/24,r,12,hw*1.3f,fw,bl);}
        else{ringline(&e,r-(b-.07f*B),hw*1.2f,fw,bl);ringline(&e,r-(b-.12f*B),hw*.6f,fw,bl);ringline(&e,r-(a+.07f*B),hw*1.2f,fw,bl);ringline(&e,r-(a+.12f*B),hw*.6f,fw,bl);}
        float k=letters(s->T+(int)p->tx,r,th,sty==7?a+.5f*B:a+.415f*B,sty==7?.66f*B:.62f*B,fw,&gr,&gt);
        if(sty==2){float g=MAXF(k,0);e.gold=g;if(k>0){e.gr+=-gr*.35f*(1-k*.5f);e.gt+=-gt*.35f*(1-k*.5f);}float q=fabsf(r-(b-.05f*B))<fabsf(r-(b-.22f*B))?r-(b-.05f*B):r-(b-.22f*B);e.gold=MAXF(e.gold,box(q,hw,fw));if(r>b-.22f*B&&r<b-.05f*B){float S=TAU*r/nn,z=fold(th,nn)*S;e.gold=MAXF(e.gold,fw<S*.5f?box(z,S*.13f,fw):.26f);}}
        else if(k>0){e.ink=MAXF(e.ink,k*.80f);e.gr+=gr*.75f;e.gt+=gt*.75f;}}
    if(kind==1&&sty==4&&r<p->rh){ringline(&e,r-p->rh*.42f,.0022f,fw,.6f);ringline(&e,r-p->rh*.56f,.0022f,fw,.6f);ringline(&e,r-p->rh*.60f,.0013f,fw,.6f);if(r>p->rh*.42f&&r<p->rh*.56f)ticks(&e,th,r,60,.0013f,fw,.7f);if(r>p->rh*.42f&&r<p->rh*.56f){float z=fold(th,12)*TAU/12*r;e.ink=MAXF(e.ink,box(z,.0042f,fw)*.85f);}}
    if(sty==4){                                                                                  /* engine turning: many fine waves cut round and round */
        float a=p->r0,b=p->r1,B=b-a,m=r-(a+b)*.5f,in=.36f*B;ringline(&e,r-(b-.08f*B),.010f*B+.003f,fw,.5f);ringline(&e,r-(a+.08f*B),.010f*B+.003f,fw,.5f);
        if(fabsf(m)<in){float P=p->pw>0&&p->pk==0?p->pw:.05f,A=P*1.7f,N=p->q1>0?p->q1:96,q=r/P+A/P*fsin(fold(th,N)*TAU),f=q-floorf(q+.5f),cw=A*N/r*.8f,k=CL(1.7f-fine*sqrtf(1+cw*cw)/(P*.15f),0,1);if(k>0){float sl=CL(f*6,-1,1)*(1-fabsf(f)*1.2f);e.gr+=.55f*sl*k;e.gt+=.55f*sl*k*A*N/r*fcos(fold(th,N)*TAU)*.35f;e.ink=MAXF(e.ink,.35f*k*(1-MINF(fabsf(f)*7,1)));}}}
    else if(sty==5){                                                                                  /* pearling: overlapping spots, each brushed round its own middle */
        float g=.13f,q=x/g,w=y/(g*.866f),bx=0,by=0;int b=(int)floorf(w);float bestk=-1;for(int j=b+2;j>=b-1&&bestk<0;j--){float o=(j&1)*.5f;int a=(int)floorf(q-o+.5f);for(int i=a+1;i>=a-1;i--){float dx=x-(i+o)*g,dy=y-j*g*.866f;if(dx*dx+dy*dy<g*g*.42f){bx=dx;by=dy;bestk=1;break;}}}
        float R=sqrtf(bx*bx+by*by)+1e-6f,k=CL(1.6f-fw/(.03f),0,1);t[0]=t[0]*(1-k)-by/R*k;t[1]=t[1]*(1-k)+bx/R*k;float l=sqrtf(t[0]*t[0]+t[1]*t[1])+1e-6f;t[0]/=l;t[1]/=l;px=bx/R;py=by/R;ex=px;ey=py;e.gr+=.10f*k*sst(.5f*g,.648f*g,R);e.rough=.06f*(1-k);}
    else if(sty==6){                                                                                  /* lapis */
        float c0=p->ca,s0=p->sa,u=x*c0+y*s0,w=-x*s0+y*c0,gx=0,gy=0,big=0,k=gems(p,u,w,fw,&gx,&gy,&big),b1=nz(u*.11f,w*.11f,fw*.11f),b2=nz(u*.9f+.37f,w*.9f,fw*.9f),fl=nz(u*3.1f,w*3.1f,fw*3.1f);float deep=CL(.55f+.42f*b1+.10f*b2,.15f,1.3f);float A[3];n[0]=.012f*b2;n[1]=.012f*fl;t[0]=1;t[1]=0;shine(s,3,n,t,v,shade,ao,.02f,tint,A);
        float nl=G(17)*shade*.8f+.10f*ao,dif[3]={.010f,.034f,.135f};float py2=CL((fl-.62f)*5,0,1)*.35f;for(int m=0;m<3;m++)c[m]=A[m]+dif[m]*deep*deep*nl*G(21+m)*1.05f+py2*F0[0][m]*(.10f*shade+.02f);
        if(k>0){float gl=.55f+.45f*G(36)*(((int)(big*977))&1?1:.6f),N2[3]={(gx*c0-gy*s0)*.5f,(gx*s0+gy*c0)*.5f,.86f},S[3];float l=1/sqrtf(N2[0]*N2[0]+N2[1]*N2[1]+N2[2]*N2[2]);for(int m=0;m<3;m++)N2[m]*=l;shine(s,0,N2,t,v,shade,ao,.30f,F0[0],S);for(int m=0;m<3;m++)c[m]=c[m]*(1-k)+(S[m]*1.3f+F0[0][m]*G(21+m)*(.20f*gl)*(.2f+.8f*shade)+F0[0][m]*G(36)*(.2f+big))*k;}
        float E=p->r1-r,E2=r-p->r0;float rim=MINF(E,E2);if(rim<.05f){float k2=1-sst(.03f-fw,.03f+fw,rim);float S[3],N3[3]={0,0,1},t3[3]={-ey,ex,0};shine(s,0,N3,t3,v,shade,ao,0,F0[0],S);for(int m=0;m<3;m++)c[m]=c[m]*(1-k2)+S[m]*k2;}return;}
    else if(kind==1&&p->r1>p->r0){                                                                      /* plain wheels: a line inside each edge, and a turned step */
        float B=p->r1-p->r0,hw=MAXF(.010f*B,.0025f);if(p->n1>0)ringline(&e,r-p->r1*(1-5.2f/p->n1),hw*2,fw,.55f);else ringline(&e,r-(p->r1-.07f*B),hw*1.4f,fw,.5f);if(p->n0>0)ringline(&e,r-p->r0*(1+5.2f/p->n0),hw*2,fw,.55f);else if(p->ns==0)ringline(&e,r-(p->r0+.07f*B),hw*1.4f,fw,.5f);
        if(p->ns>0){ringline(&e,r-p->rh*.86f,hw*1.5f,fw,.5f);ringline(&e,r-(p->r0+.12f*B),hw*1.2f,fw,.4f);}}
    else if(kind==4){ringline(&e,r-p->r0*.80f,.006f,fw,.55f);ringline(&e,r-p->r0*.76f,.003f,fw,.5f);ringline(&e,r-p->rh*1.7f,.005f,fw,.5f);ticks(&e,th+TAU/p->n1*.5f,r,p->n1,.0035f,fw,.5f*(r>p->r0*.80f));}
    fw=fine;
    /* the brush: very fine rounds, never quite even, and tarnish */
    float u0=x*p->ca+y*p->sa,w0_=-x*p->sa+y*p->ca;if(kind==6||kind==2){u0=x;w0_=y;}
    float f1=fw*1.f,br=nz(r*2.3f+p->z,th*(1/TAU)+.31f,f1*2.3f)+(f1<.0055f?.6f*nz(r*9.1f,th*(2/TAU)+p->z,f1*9.1f)*CL(3-f1*545,0,1):0),ta=nz(u0*.043f+p->z*3,w0_*.043f+.2f,fw*.043f),ta2=nz(u0*.31f,w0_*.31f+p->z,fw*.31f);
    if(kind!=1&&kind!=4)br*=.3f;
    e.gr+=.055f*br;e.gt+=.03f*ta2;e.rough+=.05f*CL(.5f+ta+.5f*ta2,0,1.6f);
    /* the bevel: the edge is turned over towards the opening, and is what catches the moon */
    float gx=0,gy=0,bv=0,off=p->ns>0?p->sw*.36f:0,ow=.0020f+.02f*p->sw,cut=0,f2=fw*1.45f;if(off>0&&fabsf(d+off)<ow+f2){cut=vee(d+off,ow,f2);e.ink=MAXF(e.ink,box(d+off,ow,f2)*.7f);}
    if(d>-bev*1.5f-fw||cut!=0){float h=MAXF(fw*.5f,.0015f),d1=sdf(p,x+h,y,0),d2=sdf(p,x,y+h,0),d3=sdf(p,x-h*.5f,y-h*.5f,0);gx=(d1-d3)/h;gy=(d2-d3)/h;{float a=gx,b=gy;gx=(a*1.5f-b*.5f)*.5f;gy=(b*1.5f-a*.5f)*.5f;}float l=sqrtf(gx*gx+gy*gy);if(l>1){gx/=l;gy/=l;}bv=(CL((d+fw*.5f+bev)/bev,0,1)+CL((d-fw*.5f+bev)/bev,0,1))*.5f*MINF(1,bev*1.6f/fw+.12f);}
    if(cut!=0){e.gr+=cut*(gx*px+gy*py);e.gt+=cut*(gy*px-gx*py);}e.gr=CL(e.gr,-1.2f,1.2f);e.gt=CL(e.gt,-1.2f,1.2f);n[0]=-(e.gr*px-e.gt*py);n[1]=-(e.gr*py+e.gt*px);n[0]=n[0]*(1-bv)+gx*bv*1.05f;n[1]=n[1]*(1-bv)+gy*bv*1.05f;
    float l=1/sqrtf(n[0]*n[0]+n[1]*n[1]+1);n[0]*=l;n[1]*=l;n[2]=l;float tn=t[0]*n[0]+t[1]*n[1];t[0]-=tn*n[0];t[1]-=tn*n[1];t[2]=-tn*n[2];l=1/sqrtf(t[0]*t[0]+t[1]*t[1]+t[2]*t[2]);t[0]*=l;t[1]*=l;t[2]*=l;
    if(e.gold>0)for(int m=0;m<3;m++)tint[m]=tint[m]*(1-e.gold)+F0[0][m]*e.gold;
    float pat=1-.30f*CL(ta*1.1f+.6f*ta2+.1f,0,1);for(int m=0;m<3;m++)tint[m]*=pat*(1-.93f*e.ink);tint[1]*=1-.05f*CL(ta2,0,1);
    if(e.gold>.3f&&mat==2)mat=0;
    shine(s,mat,n,t,v,shade,ao,e.rough,tint,c);
    /* light from below creeps round the edges, and a travelling ring lights the metal it is under */
    float wr=d>-.10f?fexp((d<0?d:0)/(.016f+fw))*.16f:0; float R=sqrtf(X*X+Y*Y)*G(40);int k=(int)R;float w=0;if(k<s->nr-1){R-=k;w=s->wave[k]*(1-R)+s->wave[k+1]*R;}
    float wl=.15f+.9f*fabsf(n[0]*X+n[1]*Y)/(sqrtf(X*X+Y*Y)+1e-3f)+.10f*br;wl=MAXF(wl,.05f);
    for(int m=0;m<3;m++)c[m]=(c[m]+tint[m]*back[m]*wr+(tint[m]*wl+.70f*e.ink*F0[0][m])*w*G(48+m)*G(56))*p->gain;
}
/* L: light on the work and through it.  S: only what comes straight through, for the shafts */
void draw(float*L,float*S,int W,int H,const float*g,int np,const Pl*P,int nt,const void*tp,const int*tw,const int*th_,const float*beam,int nb,const float*wave,int nr,const float*tone){
    Tx T[8];const float*const*pp=(const float*const*)tp;for(int i=0;i<nt;i++){T[i].d=pp[2*i];T[i].c=pp[2*i+1];T[i].w=tw[i];T[i].h=th_[i];}
    Sc sc={W,H,np,nt,nb,nr,P,T,beam,wave,tone};memcpy(sc.g,g,sizeof(float)*80);const Sc*s=&sc;
    const int TS=16;
#pragma omp parallel for schedule(dynamic,1)
    for(int tj=0;tj<(H+TS-1)/TS;tj++)for(int ti=0;ti<(W+TS-1)/TS;ti++){
        /* first, for this small square of the picture: which plates can be seen here at all, and which can throw a shadow on each of them */
        int x0=ti*TS,y0=tj*TS,x1=MINF(x0+TS,W),y1=MINF(y0+TS,H),n=0;uint8_t see[64],all[64],up[64][64];float cd[5][3];int flat=1;
        for(int k=0;k<5;k++){float sx=((k==4?(x0+x1)*.5f:k&1?x1:x0)-G(60))*G(62),sy=-((k==4?(y0+y1)*.5f:k&2?y1:y0)-G(61))*G(62);for(int m=0;m<3;m++)cd[k][m]=G(9+m)+G(3+m)*sx+G(6+m)*sy;if(cd[k][2]>-.02f)flat=0;}
        for(int q=0;q<np&&n<63;q++){const Pl*p=P+q;float X=0,Y=0,R=1e9f,ma=1e9f;all[n]=0;if(flat){float t=(p->z-G(2))/cd[4][2];if(p->z>=G(2))continue;X=G(0)+cd[4][0]*t-p->x;Y=G(1)+cd[4][1]*t-p->y;R=0;ma=0;for(int k=0;k<4;k++){float u=(p->z-G(2))/cd[k][2],a=G(0)+cd[k][0]*u-p->x-X,b=G(1)+cd[k][1]*u-p->y-Y,iz=-1/cd[k][2];R=MAXF(R,sqrtf(a*a+b*b));ma=MAXF(ma,2*(u*G(62)+G(34)*fabsf(u-G(35))/G(35))+p->h*iz*sqrtf(cd[k][0]*cd[k][0]+cd[k][1]*cd[k][1]));}
                float rr=sqrtf(X*X+Y*Y),m=R+ma;if(rr-m>p->rmax||rr+m<p->rmin)continue;if(p->kind==3){float w=fabsf(-X*p->sa+Y*p->ca);if(w-m>MAXF(p->q1+2*p->pw,p->rh+p->sw*3))continue;}
                if(p->kind<6&&p->mat!=6){float f=sdf(p,X,Y,0),k=1.4f*m+.03f+fabsf(p->bl)*(rr+m);if(f>k)continue;all[n]=f<-k-.1f;}}       /* the whole square looks through an opening, or lies on whole metal */
            if(p->kind==2&&p->mat==6){X=Y=R=0;ma=.05f;}                                                /* the ball asks for its shadow once, at its middle, wherever we look at it from: the same plates for every square */
            int c=0;for(int j=0;j<q&&c<62;j++){int whole=0;const Pl*o=P+j;float g=o->z-o->h*.5f-p->z+p->h;if(o->z-o->h*.5f-p->z<.01f&&p->h==0||g<.01f)continue;if(flat){float a=X+p->x+G(12)*g-o->x,b=Y+p->y+G(13)*g-o->y,rr=sqrtf(a*a+b*b),m=R+ma+.2f*g+.02f+p->h;if(rr-m>o->rmax||rr+m<o->rmin)continue;if(o->kind==3){float w=fabsf(-a*o->sa+b*o->ca);if(w-m>MAXF(o->q1+2*o->pw,o->rh+o->sw*3))continue;}
                if(o->kind<6){float f=sdf(o,a,b,0),k=1.4f*m+.03f;if(f>k)continue;whole=f<-k;}}up[n][++c]=j|whole<<7;}
            up[n][0]=c;see[n++]=q;}
      for(int j=y0;j<y1;j++)for(int i=x0;i<x1;i++){
        float sx=(i+.5f-G(60))*G(62),sy=-(j+.5f-G(61))*G(62),dx=G(9)+G(3)*sx+G(6)*sy,dy=G(10)+G(4)*sx+G(7)*sy,dz=G(11)+G(5)*sx+G(8)*sy,dl=1/sqrtf(dx*dx+dy*dy+dz*dz);float v[3]={-dx*dl,-dy*dl,-dz*dl},c[3]={0,0,0},rest=1;float*o=L+3*(j*W+i);
        if(dz>-1e-3f){o[0]=o[1]=o[2]=0;S[3*(j*W+i)]=S[3*(j*W+i)+1]=S[3*(j*W+i)+2]=0;continue;}float iz=1/dz;
        for(int e=0;e<n&&rest>.006f;e++){int q=see[e];const Pl*p=P+q;float t=(p->z-G(2))*iz;if(t<G(37))continue;float x=G(0)+dx*t-p->x,y=G(1)+dy*t-p->y,fw=t*G(62)+G(34)*fabsf(t-G(35))/G(35),r2=x*x+y*y,lx=-dx*iz*p->h,ly=-dy*iz*p->h,sh=sqrtf(lx*lx+ly*ly),hi=p->rmax+fw+sh,lo=p->rmin-fw-sh;if(r2>hi*hi||lo>0&&r2<lo*lo)continue;
            fw/=.55f+.45f*fabsf(dz*dl);
            if(p->kind==2&&p->mat==6){                                                                /* the ball */
                float ox=p->x-G(0),oy=p->y-G(1),oz=p->z-G(2),k=(ox*dx+oy*dy+oz*dz)*dl*dl,ex=dx*k-ox,ey=dy*k-oy,ez=dz*k-oz,q2=(ex*ex+ey*ey+ez*ez)/(p->r1*p->r1),a=CL(.5f-(sqrtf(q2)-1)*p->r1/fw,0,1);if(a<.004f)continue;float w=sqrtf(MAXF(1-q2,.0004f)),R=1/p->r1,nx=ex*R+v[0]*w,ny=ey*R+v[1]*w,nz_=ez*R+v[2]*w,l=1/sqrtf(nx*nx+ny*ny+nz_*nz_),cc[3];
                ball(s,q,up[e],nx*l,ny*l,nz_*l,fw,v,cc);for(int m=0;m<3;m++)c[m]+=rest*a*cc[m];rest*=1-a;continue;}
            float d,a;if(all[e]){d=-1;a=1;}else if(p->bl!=0){a=0;d=0;for(int k=0;k<5;k++){float f=sdf(p,x,y,p->bl*(k-2)*.25f);a+=CL(.5f-f/fw,0,1);if(k==2)d=f;}a*=.2f;}else{d=sdf(p,x,y,0);a=CL(.5f-d/(p->kind==3?fw*1.4f:fw),0,1);}
            if(fw>.02f)a=a*a*(3-2*a);if(p->kind==6)a=MINF(1.3f*box(MAXF(d,-p->sw)+p->sw,p->sw,fw*1.6f),1);
            float near=sst(G(37),G(37)*2.2f,t);a*=near;float cc[3];
            if(a>.004f){face(s,q,up[e],x,y,MINF(d,0),fw,v,cc);float fo=p->fog;if(fo>0){float b[3];behind(s,x+p->x,y+p->y,b);for(int m=0;m<3;m++)cc[m]=cc[m]*(1-fo)+b[m]*fo*G(55);}for(int m=0;m<3;m++)c[m]+=rest*a*cc[m];}
            float left=1-a;
            if(left>.01f&&p->h>0&&sh>fw*.25f&&d>-fw&&d<sh+fw){                                                 /* the ray missed the face: does it meet the wall of the cut? */
                float u=0,dm=d,um=0,D=MAXF(d,0),u0=0,D0=D;for(int k=0;k<20&&D<(1-u)*sh+fw;k++){u0=u;D0=D;u+=MAXF(D*.95f,MAXF(fw*.5f,sh*.012f))/sh;if(k>13)u+=(1-u)/(20-k);if(u>.999f)u=1;D=sdf(p,x+lx*u,y+ly*u,0);if(D<dm){dm=D;um=u;}if(D<0||u>=1)break;}
                if(D<0){for(int k=0;k<3&&D0>0;k++){float w=u0+(u-u0)*CL(D0/(D0-D),.08f,.92f),e=sdf(p,x+lx*w,y+ly*w,0);if(e<0){u=w;D=e;}else{u0=w;D0=e;}}um=u;     /* where exactly it goes in, */
                    float u2=MINF(u+fw*.8f/sh,1),e=sdf(p,x+lx*u2,y+ly*u2,0);dm=MINF(dm,e);if(u2<1){u2=(u2+1)*.5f;e=sdf(p,x+lx*u2,y+ly*u2,0);dm=MINF(dm,e);}}     /* and that it really is inside */
                float b=CL(.5f-dm/fw,0,1);b=MAXF(b*near-a,0);if(b>.004f){float h=MAXF(fw*.4f,.002f),X=x+lx*um,Y=y+ly*um,g0=sdf(p,X-h*.5f,Y-h*.5f,0),ga=sdf(p,X+h,Y,0)-g0,gb=sdf(p,X,Y+h,0)-g0,gx=ga*1.5f-gb*.5f,gy=gb*1.5f-ga*.5f,l=1/(sqrtf(gx*gx+gy*gy)+1e-9f);gx*=l;gy*=l;float bk[3];behind(s,X+p->x+gx*.05f,Y+p->y+gy*.05f,bk);
                    float ao,sd=dark(s,up[e],X+p->x,Y+p->y,p->z-p->h*um,fw,&ao),nl=MAXF(gx*G(15)+gy*G(16),0)*sd*(1-.6f*um),nl2=MAXF(gx*G(18)+gy*G(19),0)*ao,st=.75f+.25f*nz((X*gy-Y*gx)*1.3f,um*p->h*.4f,fw*1.3f);const float*f=F0[(int)p->mat==3?0:(int)p->mat];float fc=(gx*v[0]+gy*v[1]);fc=1-CL(fc,0,1);fc=fc*fc*.35f;
                    for(int m=0;m<3;m++)cc[m]=(f[m]+(1-f[m])*fc)*st*(G(21+m)*nl*.55f+G(24+m)*nl2*.5f+bk[m]*(.05f+.34f*um*um)+G(21+m)*.012f)*p->gain;
                    float fo=p->fog;if(fo>0)for(int m=0;m<3;m++)cc[m]=cc[m]*(1-fo)+bk[m]*fo*G(55);
                    for(int m=0;m<3;m++)c[m]+=rest*b*cc[m];left-=b;}}
            rest*=MAXF(left,0);}
        float*S1=S+3*(j*W+i);S1[0]=S1[1]=S1[2]=0;
        if(rest>.004f){float t=(G(38)-G(2))*iz,x=G(0)+dx*t,y=G(1)+dy*t,b[3];behind(s,x,y,b);float r=sqrtf(x*x+y*y),a=at2(y,x)*(1/TAU),cl=(.90f+.30f*nz1(2,x*.0045f+G(63)*.3f,y*.0045f))*(1+(.46f*nz1(2,a*2,G(63)*.8f)+.12f*nz1(1,a*5+.3f,.5f+G(63)*1.7f))*CL(r*G(41)*6-.25f,0,1));cl=MAXF(cl,.12f);for(int m=0;m<3;m++){float k=rest*b[m]*cl;c[m]+=k;S1[m]=k;}}
        for(int m=0;m<3;m++)o[m]=c[m]>0?c[m]:0;}}
}
/* shafts: light that came through the work goes on through the dusty air, away from the point x,y.  the picture is folded along itself three times, each time further */
void shafts(float*A,float*B,int W,int H,float x0,float y0,float len,float keep){
    float st=len/64;for(int pass=0;pass<3;pass++){
#pragma omp parallel for schedule(static)
        for(int j=0;j<H;j++)for(int i=0;i<W;i++){float c[3]={0,0,0},ws=0,w=1;float vx=(x0-i)*st,vy=(y0-j)*st;for(int k=0;k<4;k++){float x=i+vx*k,y=j+vy*k;x=CL(x,0,W-1.001f);y=CL(y,0,H-1.001f);int a=(int)x,b=(int)y;float u=x-a,q=y-b;const float*p=A+3*(b*W+a);for(int m=0;m<3;m++)c[m]+=w*((p[m]*(1-u)+p[m+3]*u)*(1-q)+(p[m+3*W]*(1-u)+p[m+3*W+3]*u)*q);ws+=w;w*=keep;}
            for(int m=0;m<3;m++)B[3*(j*W+i)+m]=c[m]/ws;}
        memcpy(A,B,sizeof(float)*3*W*H);st*=4;keep=powf(keep,4);if(keep<.3f)keep=.3f;}
}
