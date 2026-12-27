// the forest camera: sunlight, sky light bounced off everything, haze, wet things, glass drops, crystals, and a world that can be crushed into blocks.
// geometry through embree, grain removed by open image denoise. built for "Bitcrushed Terror".
#include <embree4/rtcore.h>
#include <OpenImageDenoise/oidn.h>
#include <cmath>
#include <immintrin.h>
#include <vector>
#include <cstring>
#include <algorithm>
#include <thread>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <unordered_map>
using std::min;using std::max;using std::vector;
struct V{float x,y,z;V(){}V(float a,float b,float c):x(a),y(b),z(c){}explicit V(float a):x(a),y(a),z(a){}explicit V(const float*p):x(p[0]),y(p[1]),z(p[2]){}};
#define OP(o) static inline V operator o(V a,V b){return V(a.x o b.x,a.y o b.y,a.z o b.z);} static inline V operator o(V a,float k){return V(a.x o k,a.y o k,a.z o k);}
OP(+)OP(-)OP(*)OP(/)
static inline V&operator+=(V&a,V b){a=a+b;return a;}
static inline V&operator*=(V&a,V b){a=a*b;return a;}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(V a){return sqrtf(dot(a,a));}
static inline V unit(V a){return a*(1.f/(len(a)+1e-20f));}
static inline V mix(V a,V b,float k){return a*(1-k)+b*k;}static inline float mix(float a,float b,float k){return a*(1-k)+b*k;}
static inline float cl(float x){return min(max(x,0.f),1.f);}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline V vexp(V a){return V(expf(a.x),expf(a.y),expf(a.z));}
static inline float mx(V a){return max(a.x,max(a.y,a.z));}static inline float lum(V a){return .25f*a.x+.6f*a.y+.15f*a.z;}
static inline V vmin(V a,float b){return V(min(a.x,b),min(a.y,b),min(a.z,b));}
static inline uint32_t hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=0x7feb352du;return h^(h>>15);}
static inline float gr(uint32_t h,float x,float y,float z){h&=15;float u=h<8?x:y,v=h<4?y:(h==12||h==14)?x:z;return((h&1)?-u:u)+((h&2)?-v:v);}
static float noise(V p){int X=(int)floorf(p.x),Y=(int)floorf(p.y),Z=(int)floorf(p.z);float x=p.x-X,y=p.y-Y,z=p.z-Z,u=x*x*x*(x*(x*6-15)+10),v=y*y*y*(y*(y*6-15)+10),w=z*z*z*(z*(z*6-15)+10);
    #define G(i,j,k) gr(hs(X+i,Y+j,Z+k),x-i,y-j,z-k)
    float a=G(0,0,0)+(G(1,0,0)-G(0,0,0))*u,b=G(0,1,0)+(G(1,1,0)-G(0,1,0))*u,c=G(0,0,1)+(G(1,0,1)-G(0,0,1))*u,d=G(0,1,1)+(G(1,1,1)-G(0,1,1))*u;
    #undef G
    a+=(b-a)*v;c+=(d-c)*v;return a+(c-a)*w;}
static float fbm(V p,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*noise(p);p=p*2.03f+V(17.1f,3.7f,9.2f);a*=.5f;}return s;}
static inline uint64_t mixs(uint64_t z){z=(z^(z>>30))*0xBF58476D1CE4E5B9ull;z=(z^(z>>27))*0x94D049BB133111EBull;return z^(z>>31);}
struct Rng{uint64_t s;uint32_t n(){s=s*6364136223846793005ull+1442695040888963407ull;uint32_t x=((s>>18)^s)>>27,r=s>>59;return(x>>r)|(x<<((-r)&31));}float f(){return (n()>>8)*(1.f/16777216.f);}};
static inline V onb(V n,float r1,float r2){float a=6.2831853f*r1,r=sqrtf(r2);V t=fabsf(n.x)>.5f?V(0,1,0):V(1,0,0);V u=unit(cross(t,n)),v=cross(n,u);return unit(u*(cosf(a)*r)+v*(sinf(a)*r)+n*sqrtf(max(0.f,1-r2)));}
struct Eye{float c[3],R[9],rad,pupil,glow,wet;};struct Glint{float p[3],r,c[3],kind,rot,check;};static vector<Eye>EYS;static vector<Glint>GLI;static float CRISP=0;
static const Eye*eyeat(V p){const Eye*b=0;float m=1e9;for(auto&e:EYS){float d=fabsf(len(p-V(e.c))-e.rad);if(d<m){m=d;b=&e;}}return b;}
// a real eye: a clear dome, and the iris lying behind it. p on the ball, d the way we look. gives colour, glow, and the direction the coloured part faces
static void eyelook(V p,V d,V&alb,V&em,V&nd,V&ns){const Eye*e=eyeat(p);if(!e){alb=V(.4f,.03f,.02f);em=V(0.f);nd=ns=V(0,1,0);return;}V X(e->R),Y(e->R+3),Z(e->R+6);V q=unit(p-V(e->c));ns=q;V l(dot(q,X),dot(q,Y),dot(q,Z)),D(dot(d,X),dot(d,Y),dot(d,Z));
    float th=acosf(min(max(l.z,-1.f),1.f)),x=l.x,y=l.y;bool in=false;if(th<.83f){float c=-dot(D,l);if(c>.02f){float eta=.752f,k=1-eta*eta*(1-c*c);V r=unit(D*eta+l*(eta*c-sqrtf(max(k,0.f))));float zp=.697f-.03f;if(r.z<-1e-3f){float t=(zp-l.z)/r.z;if(t<0)t=0;x=l.x+r.x*t;y=l.y+r.y*t;}}float rr=sqrtf(x*x+y*y);in=true;th=rr<.7174f?asinf(rr):.80f+(rr-.7174f)*1.2f;}
    float an=atan2f(y,x),pk=min(max(e->pupil,.4f),1.9f),t2=th;if(th<.80f){float a=.36f*pk;t2=th<a?th/pk:.36f+(th-a)*(.44f)/(.80f-a);}
    float ca=cosf(an),sa=sinf(an);float fb=.5f+.5f*sinf(an*47+3*sinf(an*13))*sinf(an*29+1.7f);float fn=.5f+1.1f*noise(V(ca*19,sa*19,t2*2.2f))+.5f*noise(V(ca*46,sa*46,t2*3.f+4));fb=min(max(.45f*fb+.55f*fn,0.f),1.f);
    V c(.80f,.74f,.70f);{float ph=1.f-min(fabsf(noise(V(ca*5.5f,sa*5.5f,th*5.f))+.35f*noise(V(ca*13,sa*13,th*11.f)))*9.f,1.f);float v=ph*ph*cl((th-.82f)*3.f)*.75f;c=c*V(1-.12f*v,1-.62f*v,1-.62f*v);float pk2=ss(1.0f,1.6f,th);c=c*V(1-.10f*pk2,1-.42f*pk2,1-.40f*pk2);}
    float ir=cl((.80f-t2)/.03f);float or_=cl(1-fabsf(t2-.46f)/.07f),cr=ss(.80f,.62f,t2);V ci=V(.55f,.020f,.015f)*(.45f+1.0f*fb)*(.55f+.45f*cr)+V(.35f,.14f,.02f)*(or_*(.6f+.8f*fn));c=mix(c,ci,ir);float rim=cl(1-fabsf(t2-.80f)/.05f);c=c*(1-.75f*rim);float pu=cl((.36f-t2)/.025f);c=mix(c,V(.006f,.004f,.005f),pu);alb=c;em=ci*(ir*(1-pu)*(1-.6f*rim)*e->glow);
    if(in&&t2<.80f){V nl=unit(V(-x*.65f,-y*.65f,1));nd=X*nl.x+Y*nl.y+Z*nl.z;}else nd=q;}
struct World;static bool blocked_(const World*w,V o,V d,float tn,float tf);
// little lights mirrored in the wet of an eye: 0 round, 1 a square (the block), 2 a round hole between leaves (the moon)
static V glints(const World*w,V p,V d){V o(0.f);const Eye*e=eyeat(p);if(!e)return o;V n=unit(p-V(e->c));float c=-dot(d,n);if(c<=0)return o;V r=unit(d+n*(2*c));float F=(.045f+.955f*powf(1-cl(c),5))*e->wet;for(auto&g:GLI){V l=V(g.p)-p;float L=len(l);l=l/L;float a=dot(l,r);if(a<=0)continue;V t=unit(cross(l,V(0,1,.01f))),b=cross(l,t);float x=dot(r,t)/a*L/g.r,y=dot(r,b)/a*L/g.r,k;if(g.kind==1){float cs=cosf(g.rot),sn=sinf(g.rot);float X=fabsf(x*cs+y*sn),Y=fabsf(y*cs-x*sn);k=1-ss(.82f,1.12f,max(X,Y));}else{float q=sqrtf(x*x+y*y);k=1-ss(.80f,1.10f,q);if(g.kind==2){k*=.35f+.65f*ss(-.12f,.10f,fbm(V(x*1.6f+g.rot,y*1.6f,3.f),3)+.12f);}}if(k<=0)continue;if(g.check>0&&blocked_(w,p+n*6e-4f,l,2e-4f,min(L*.95f-g.r,g.check)))continue;o+=V(g.c)*(k*F);}return o;}
static inline float hg(float c,float g){float q=1+g*g-2*g*c;return (1-g*g)/(12.566f*q*sqrtf(q));}

// ---------------------------------------------------------------- pictures on surfaces
static float LIN[256];
struct Tex{int w,h,n;bool flip;vector<vector<uint8_t>>m;
    void make(int W,int H,const uint8_t*p){w=W;h=H;m.clear();m.emplace_back(p,p+(size_t)W*H*4);int a=W,b=H;while(a>4&&b>4){const vector<uint8_t>&s=m.back();int c=a/2,d=b/2;vector<uint8_t>o((size_t)c*d*4);for(int y=0;y<d;y++)for(int x=0;x<c;x++)for(int k=0;k<4;k++)o[(size_t)(y*c+x)*4+k]=(s[((size_t)(2*y)*a+2*x)*4+k]+s[((size_t)(2*y)*a+2*x+1)*4+k]+s[((size_t)(2*y+1)*a+2*x)*4+k]+s[((size_t)(2*y+1)*a+2*x+1)*4+k]+2)/4;m.push_back(std::move(o));a=c;b=d;}n=m.size();}
    // linear light if lin, else plain numbers 0..1
    void at(float u,float v,float lod,bool lin,float*o)const{int L=min(max((int)(lod+.5f),0),n-1);int W=w>>L,H=h>>L;if(flip)v=1-v;u=(u-floorf(u))*W-.5f;v=(v-floorf(v))*H-.5f;int x=(int)floorf(u),y=(int)floorf(v);float a=u-x,b=v-y;int x0=(x+W)%W,x1=(x+1)%W,y0=(y+H)%H,y1=(y+1)%H;const uint8_t*d=m[L].data();const uint8_t*p=d+4*((size_t)y0*W+x0),*q=d+4*((size_t)y0*W+x1),*r=d+4*((size_t)y1*W+x0),*s=d+4*((size_t)y1*W+x1);float A=(1-a)*(1-b),B=a*(1-b),C=(1-a)*b,D=a*b;if(lin)for(int k=0;k<3;k++)o[k]=LIN[p[k]]*A+LIN[q[k]]*B+LIN[r[k]]*C+LIN[s[k]]*D;else for(int k=0;k<3;k++)o[k]=(p[k]*A+q[k]*B+r[k]*C+s[k]*D)*(1/255.f);o[3]=(p[3]*A+q[3]*B+r[3]*C+s[3]*D)*(1/255.f);}
    float alpha(float u,float v)const{if(flip)v=1-v;int x=(int)((u-floorf(u))*w),y=(int)((v-floorf(v))*h);x=min(x,w-1);y=min(y,h-1);return m[0][4*((size_t)y*w+x)+3]*(1/255.f);}};
enum{PLAIN,LEAF,WATER,GEM,DROP,SOIL,BARK,ROCK,CAP,FLESH,SILK,GILL,VEIN,WING,CUBE,FUR,EYE,METAL,BONE,SHEER,CLOTH,CRYS};
struct Mat{int kind,map,nrm,bump;float cut;float col[3];float em[3];float rough,spec,trans,bk;int grp;float shade;};   // shade: how many of its faces stop the light (leaves high up let most of it through)
struct Ev{float c[3];float r,r0;int level;float rag;float spare;};
struct Lamp{float p[3];float r;float c[3];float fog;};
struct Set{float sun[3];float sunc[3];float sunr;float sky[3];float gnd[3];float fogc[3];float sig;float fogh;float g;float gain[8][3];float time;float clampv;float bounce;int nev;int nl;int gather;float cube_gloss;float skyglow;float wet;float void_;float vc[3];float vr;float spare[5];Ev ev[32];Lamp la[16];};
struct Hit{float t;V p,n,ng;V col;float u,v,uvd;int mat;int geom;int prim;V E;float fu,fv;const float*cube;int cid;V T,B;float rough,emi;};
struct Cubes{vector<uint32_t>face;vector<int>nb;uint64_t sig=0;bool on=false;float s;int n;vector<float>c;vector<float>E;vector<float>vb;vector<uint32_t>ib;RTCGeometry g;int id;};   // c: x y z r g b er eg eb rough (10)
struct Dyn{vector<float>v;vector<uint32_t>f;int id;};                                                                 // v: p n colour rough emission kind (12)
struct Loose{vector<float>c;vector<float>vb;vector<uint32_t>ib;int id=-1;};                                            // c: centre(3) half axis x(3) y(3) z(3) colour(3) emission(3) rough _ (20)
struct World{RTCDevice dev;RTCScene top,stat;vector<float>P,N,C,U,Ed,Ei;vector<uint32_t>F;vector<uint16_t>fm;vector<uint8_t>fm8;vector<float>fuv;size_t nv=0,nf=0,nsolid=0;vector<Tex>tx;vector<Mat>mt;vector<Cubes*>cu;Dyn dy[4];Loose lo;Set s;int T;OIDNDevice od=0;float s0=.015f;vector<float>tb;vector<uint8_t>tc;bool real=true;float far_=60.f;};
static World*WW=0;
struct Env{int w=0,h=0;vector<float>c;float e0=-.3f,e1=1.57f,k=1,kr=1;} ENV,PLATE;
struct Front{int on=0;float y=0,w=30,dark=0,light=1;} GF;           // glowing things below height y are lit, above it still dark
struct Mist{float sig=0,y=0,h=20,n=0,s=60,t=0,wob=0;V c=V(0.f);float hn=0,hs=120;} MI;   // a second, lying mist: how thick, up to where, how softly it ends, how torn, size of the tears, clock
static thread_local float PX=0,PY=0;static float OBJ[5][12];static bool OBJon[5]={0,0,0,0,0};   // where a moving thing is, backwards: from the world into its own space
static inline V own(int g,V p){if(g<2||g>6||!OBJon[g-2])return p;const float*M=OBJ[g-2];return V(M[0]*p.x+M[1]*p.y+M[2]*p.z+M[3],M[4]*p.x+M[5]*p.y+M[6]*p.z+M[7],M[8]*p.x+M[9]*p.y+M[10]*p.z+M[11]);}
static inline V ownd(int g,V p){if(g<2||g>6||!OBJon[g-2])return p;const float*M=OBJ[g-2];return V(M[0]*p.x+M[1]*p.y+M[2]*p.z,M[4]*p.x+M[5]*p.y+M[6]*p.z,M[8]*p.x+M[9]*p.y+M[10]*p.z);}
static inline V outd(int g,V p){if(g<2||g>6||!OBJon[g-2])return p;const float*M=OBJ[g-2];float k=1/(M[0]*M[0]+M[1]*M[1]+M[2]*M[2]+1e-20f);return V(M[0]*p.x+M[4]*p.y+M[8]*p.z,M[1]*p.x+M[5]*p.y+M[9]*p.z,M[2]*p.x+M[6]*p.y+M[10]*p.z)*sqrtf(k);}
static float*ZOUT=0;
static struct{int on=0;float d[3],c[3],cs=1,halo=0;}SG;
static struct{int w=0,h=0;float a0,a1,e0,e1;vector<float>c;}EN2;   // a sharper piece of the same sky, where the lens looks
static float env2(V d,V&o){if(!EN2.w)return 0;float a=atan2f(d.x,-d.z);if(a<EN2.a0)a+=6.2831853f;if(a<EN2.a0||a>EN2.a1)return 0;float e=asinf(min(max(d.y,-1.f),1.f));if(e<EN2.e0||e>EN2.e1)return 0;float m=.026f,k=min(min(a-EN2.a0,EN2.a1-a),min(e-EN2.e0,EN2.e1-e))/m;k=min(max(k,0.f),1.f);k=k*k*(3-2*k);
    float u=(a-EN2.a0)/(EN2.a1-EN2.a0)*EN2.w-.5f,v=(EN2.e1-e)/(EN2.e1-EN2.e0)*EN2.h-.5f;int x=(int)floorf(u),y=(int)floorf(v);float fu=u-x,fv=v-y;auto at=[&](int X,int Y){X=min(max(X,0),EN2.w-1);Y=min(max(Y,0),EN2.h-1);return V(&EN2.c[3*((size_t)Y*EN2.w+X)]);};o=mix(mix(at(x,y),at(x+1,y),fu),mix(at(x,y+1),at(x+1,y+1),fu),fv);return k;}
// air in front of the painted sky ends where the ground would be, so holes in the far ground are not lit like the horizon
static float airend(V o,V d,float far_){float t=far_*.75f;return d.y<-.01f&&o.y>14?min(t,(o.y-10)/-d.y):t;}
static V envat(V d,bool cam){V add(0.f);if(SG.on){float k=dot(d,V(SG.d));add=V(SG.c)*((cam?ss(SG.cs-(1-SG.cs)*.35f,SG.cs+(1-SG.cs)*.35f,k):0.f)+SG.halo*(.55f*powf(max(k,0.f),2600)+.16f*powf(max(k,0.f),260)+.035f*powf(max(k,0.f),30)));}float a=atan2f(d.x,-d.z)*.15915494f;a-=floorf(a);float e=asinf(min(max(d.y,-1.f),1.f)),v=min(max((ENV.e1-e)/(ENV.e1-ENV.e0),0.f),.9999f)*(ENV.h-1),u=a*ENV.w-.5f;int x=(int)floorf(u),y=(int)v;float fu=u-x,fv=v-y;int x0=((x%ENV.w)+ENV.w)%ENV.w,x1=(x0+1)%ENV.w,y1=min(y+1,ENV.h-1);const float*p=ENV.c.data();V A(p+3*((size_t)y*ENV.w+x0)),B(p+3*((size_t)y*ENV.w+x1)),C(p+3*((size_t)y1*ENV.w+x0)),D(p+3*((size_t)y1*ENV.w+x1));V o=mix(mix(A,B,fu),mix(C,D,fu),fv);if(cam){V q;float k=env2(d,q);if(k>0)o=mix(o,q,k);}return o*(cam?ENV.k:ENV.kr)+add;}
static V plateat(float px,float py){float u=px*PLATE.w-.5f,v=py*PLATE.h-.5f;int x=(int)floorf(u),y=(int)floorf(v);float fu=u-x,fv=v-y;auto g=[&](int a,int b){a=min(max(a,0),PLATE.w-1);b=min(max(b,0),PLATE.h-1);return V(PLATE.c.data()+3*((size_t)b*PLATE.w+a));};return mix(mix(g(x,y),g(x+1,y),fu),mix(g(x,y+1),g(x+1,y+1),fu),fv)*PLATE.k;}
static inline float glowk(float y){return GF.on?mix(GF.light,GF.dark,ss(GF.y-GF.w,GF.y+GF.w,y)):1.f;}
static inline float mdens(const Set&s,V p){float d=s.sig*expf(-max(p.y,0.f)*s.fogh);if(MI.hn>0)d*=max(0.f,1+MI.hn*2.6f*fbm(V(p.x/MI.hs+MI.t*.05f,p.y/MI.hs*1.7f,p.z/MI.hs+MI.t*.021f),3));if(MI.sig>0){float top=MI.y+MI.wob*noise(V(p.x/140.f+MI.t*.03f,3.3f,p.z/140.f));float q=MI.sig*expf(-max(p.y-top,0.f)/MI.h);if(q>MI.sig*.004f){if(MI.n>0)q*=max(0.f,1+MI.n*2.8f*fbm(V(p.x/MI.s+MI.t*.06f,p.y/MI.s*2.2f-MI.t*.02f,p.z/MI.s),3));d+=q;}}return d;}
static inline float mdepth(const Set&s,V o,V d,float t,int n,float j){float od=0,a=0;for(int i=0;i<n;i++){float b=t*(i+1.f)/n;b=b*b/t;od+=mdens(s,o+d*(a+(b-a)*j))*(b-a);a=b;}return od;}
struct Ctx{RTCRayQueryContext c;int mode;};   // mode 0 look, 1 shadow (sees through water, drops and silk), 2 the real world only, 3 blocks of one size only
static thread_local int MODE=0;

// is this place crushed?  level: which block size owns it (-1 none).  p in world
static inline bool claims(const Set&s,int L,int x,int y,int z,float h,bool real=false){V c((x+.5f)*h,(y+.5f)*h,(z+.5f)*h);float j=-1;bool heal=false;for(int i=0;i<s.nev;i++)if(s.ev[i].level==-2){const Ev&e=s.ev[i];if(j<0)j=(hs(x+77*L,y,z)&1023)*(1/1023.f);if(len(c-V(e.c))+(j-.5f)*e.rag<e.r)return false;}(void)heal;   // a healed place: nothing here is crushed any more
    for(int i=0;i<s.nev;i++){const Ev&e=s.ev[i];if(e.level!=L)continue;if(j<0)j=(hs(x+77*L,y,z)&1023)*(1/1023.f);float d=len(c-V(e.c))+j*e.rag;if(d<e.r+(real?e.spare:0.f)&&d>=e.r0)return true;}return false;}
static inline int owner(const World*w,V p,int above){const Set&s=w->s;if(!s.nev)return -1;int seen=0;for(int i=0;i<s.nev;i++)if(s.ev[i].level>=0)seen|=1<<s.ev[i].level;for(int L=11;L>above;L--)if(seen>>L&1){float h=w->s0*(1<<L);if(claims(s,L,(int)floorf(p.x/h),(int)floorf(p.y/h),(int)floorf(p.z/h),h,above<0))return L;}return -1;}
static void filt(const RTCFilterFunctionNArguments*a){if(!a->valid[0])return;World*w=(World*)a->geometryUserPtr;const RTCRay*r=(const RTCRay*)a->ray;const RTCHit*h=(const RTCHit*)a->hit;unsigned g=h->geomID,pr=h->primID;V p(r->org_x+r->dir_x*r->tfar,r->org_y+r->dir_y*r->tfar,r->org_z+r->dir_z*r->tfar);
    if(g<2){size_t f=(g?w->nsolid:0)+pr;const Mat&m=w->mt[w->fm[f]];
        if(MODE&&m.shade<1&&((hs(pr/2,7,3)&1023)>=m.shade*1024)){a->valid[0]=0;return;}
        if(MODE==1&&(m.kind==WATER||m.kind==DROP||m.kind==SILK)){a->valid[0]=0;return;}
        if(g==1&&m.cut>0&&m.map>=0){const uint32_t*q=&w->F[f*3];float u=h->u,v=h->v,k=1-u-v;const float*A=&w->U[q[0]*2],*B=&w->U[q[1]*2],*C=&w->U[q[2]*2];float al=w->tx[m.map].alpha(A[0]*k+B[0]*u+C[0]*v,A[1]*k+B[1]*u+C[1]*v),ct=m.cut;if(ct>1){int z[3];memcpy(z,&p,12);ct=((hs(z[0],z[1],z[2])&1023)+.5f)/1024;}/* cut 2: half see-through things (spray, thin water) let that share of the light by */if(al<ct){a->valid[0]=0;return;}}
        if(MODE!=2&&w->s.nev){int k=w->tc[f];if(k==1||(k==2&&owner(w,p,-1)>=0))a->valid[0]=0;}return;}
    // a moving thing that wears a picture with holes in it (lace, feathers, rigging nets, hair)
    if(g<7&&w->dy[g-2].v.size()){const Dyn&D=w->dy[g-2];const uint32_t*F=&D.f[(size_t)pr*3];const float*A=&D.v[(size_t)F[0]*12];if(A[11]>=100){const Mat&m=w->mt[(int)A[11]-100];if(m.kind==SHEER&&m.map>=0){const float*B=&D.v[(size_t)F[1]*12],*C=&D.v[(size_t)F[2]*12];float u=h->u,v=h->v,k=1-u-v;float al=w->tx[m.map].alpha(A[9]*k+B[9]*u+C[9]*v,A[10]*k+B[10]*u+C[10]*v)*m.bk;if(MODE==0){if(al<.02f)a->valid[0]=0;}else{int z[3];memcpy(z,&p,12);if(al*.8f<((hs(z[0],z[1],z[2])&1023)+.5f)/1024)a->valid[0]=0;}}
        else if(m.cut>0&&m.map>=0){const float*B=&D.v[(size_t)F[1]*12],*C=&D.v[(size_t)F[2]*12];float u=h->u,v=h->v,k=1-u-v;if(w->tx[m.map].alpha(A[9]*k+B[9]*u+C[9]*v,A[10]*k+B[10]*u+C[10]*v)<m.cut)a->valid[0]=0;}}}
}
extern "C"{
World*wood_new(){for(int i=0;i<256;i++){float x=i/255.f;LIN[i]=x<=.04045f?x/12.92f:powf((x+.055f)/1.055f,2.4f);}World*w=new World;w->dev=rtcNewDevice("threads=2");w->top=rtcNewScene(w->dev);rtcSetSceneFlags(w->top,RTC_SCENE_FLAG_FILTER_FUNCTION_IN_ARGUMENTS);rtcSetSceneFlags(w->top,RTC_SCENE_FLAG_DYNAMIC);w->T=max(1u,std::thread::hardware_concurrency());memset(&w->s,0,sizeof(Set));WW=w;return w;}
void wood_threads(World*w,int t){w->T=t;}
void wood_unit(World*w,float s0){w->s0=s0;}
void wood_far(World*w,float f){w->far_=f;}
void wood_tex(World*w,int W,int H,const uint8_t*p,int flip){w->tx.emplace_back();w->tx.back().flip=flip;w->tx.back().make(W,H,p);}
// a picture made of little cells, one for each triangle: no smaller copies (cells would run into each other). uv: 6 numbers a triangle, in dots
void wood_tex_cells(World*w,int W,int H,uint8_t*p,int n,const float*uv,const uint16_t*pg,int page){
    for(int i=0;i<n;i++)if(pg[i]==page){const float*q=uv+6*(size_t)i;float dx=q[2]-q[0];int sg=dx<0?-1:1,L=(int)(fabsf(dx)+.5f),x0=(int)floorf(q[0]),y0=(int)floorf(q[1]);
        auto at=[&](int x,int y){return p+4*((size_t)(y0+sg*y)*W+(x0+sg*x));};int e=1;
        for(int y=-1;y<=L+1;y++)for(int x=-1;x<=L+1-max(y,0)+1;x++){bool in=x>=0&&y>=0&&x+y<=L;if(in)continue;if(x+y>L+2)continue;int X=x0+sg*x,Y=y0+sg*y;if(X<0||Y<0||X>=W||Y>=H)continue;int a=max(x,0),b=max(y,0);int o=a+b-L;if(o>0){int h=(o+1)/2;a-=h;b-=o-h;if(a<0){b+=a;a=0;}if(b<0){a+=b;b=0;}}
            // stay inside this triangle's own half of its cell
            int s=L+3;if(x<0&&(sg>0?(x0%s==0):((x0+1)%s==0)))continue;if(y<0&&(sg>0?(y0%s==0):((y0+1)%s==0)))continue;memcpy(at(x,y),at(a,b),4);}(void)e;}
    w->tx.emplace_back();Tex&t=w->tx.back();t.flip=false;t.w=W;t.h=H;t.m.clear();t.m.emplace_back(p,p+(size_t)W*H*4);t.n=1;}
void wood_mats(World*w,int n,const Mat*m){w->mt.assign(m,m+n);}
int wood_nmats(World*w){return w->mt.size();}int wood_ntex(World*w){return w->tx.size();}
int wood_addmats(World*w,int n,const Mat*m){int k=w->mt.size();w->mt.insert(w->mt.end(),m,m+n);return k;}
// the standing forest. faces 0..nsolid are solid, the rest have holes cut by their picture
void wood_scene(World*w,int nv,const float*P,const float*N,const float*C,const float*U,int nf,const uint32_t*F,const uint16_t*fm,int nsolid){
    w->nv=nv;w->nf=nf;w->nsolid=nsolid;w->P.assign(P,P+(size_t)nv*3);w->P.resize((size_t)nv*3+4);w->N.assign(N,N+(size_t)nv*3);w->C.assign(C,C+(size_t)nv*3);w->U.assign(U,U+(size_t)nv*2);w->F.assign(F,F+(size_t)nf*3);w->fm.assign(fm,fm+nf);
    w->stat=rtcNewScene(w->dev);rtcSetSceneBuildQuality(w->stat,RTC_BUILD_QUALITY_HIGH);for(int g=0;g<2;g++){size_t a=g?nsolid:0,b=g?nf:nsolid;RTCGeometry G=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,w->P.data(),0,12,nv);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,w->F.data(),a*12,12,b-a);rtcSetGeometryUserData(G,w);rtcSetGeometryIntersectFilterFunction(G,filt);rtcSetGeometryOccludedFilterFunction(G,filt);rtcSetGeometryBuildQuality(G,RTC_BUILD_QUALITY_MEDIUM);rtcCommitGeometry(G);rtcAttachGeometryByID(w->stat,G,g);rtcReleaseGeometry(G);}
    rtcCommitScene(w->stat);{RTCGeometry G=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(G,w->stat);rtcSetGeometryTimeStepCount(G,1);float I[12]={1,0,0,0,0,1,0,0,0,0,1,0};rtcSetGeometryTransform(G,0,RTC_FORMAT_FLOAT3X4_ROW_MAJOR,I);rtcCommitGeometry(G);rtcAttachGeometryByID(w->top,G,0);rtcReleaseGeometry(G);}
    // how big the picture is on each face, so far things use a small copy of it
    w->fuv.resize(nf);for(int i=0;i<nf;i++){const uint32_t*f=F+3*(size_t)i;V a(P+3*(size_t)f[0]),b(P+3*(size_t)f[1]),c(P+3*(size_t)f[2]);const float*x=U+2*(size_t)f[0],*y=U+2*(size_t)f[1],*z=U+2*(size_t)f[2];float A=len(cross(b-a,c-a)),B=fabsf((y[0]-x[0])*(z[1]-x[1])-(y[1]-x[1])*(z[0]-x[0]));w->fuv[i]=sqrtf(B/(A+1e-14f));V m=(a+b+c)*(1/3.f);float q=max(len(a-m),max(len(b-m),len(c-m)));w->tb.push_back(m.x);w->tb.push_back(m.y);w->tb.push_back(m.z);w->tb.push_back(q);}w->tc.assign(nf,0);
    w->Ed.assign((size_t)nv*9,0);}
// one size of blocks. c: n x (x y z r g b er eg eb rough)
void wood_cubes(World*w,int level,int n,const float*c){
    int id=8+level;for(size_t i=0;i<w->cu.size();i++)if(w->cu[i]->id==id){if(w->cu[i]->on)rtcDetachGeometry(w->top,id);delete w->cu[i];w->cu.erase(w->cu.begin()+i);break;}if(!n)return;
    Cubes*q=new Cubes;q->id=id;q->n=n;q->s=w->s0*(1<<level);q->c.assign(c,c+(size_t)n*10);q->E.assign((size_t)n*54,0);q->vb.resize((size_t)n*24+4);float h=q->s*.4985f;
    for(int i=0;i<n;i++)for(int k=0;k<8;k++){float*v=&q->vb[(size_t)i*24+k*3];v[0]=c[i*10]+((k&1)?h:-h);v[1]=c[i*10+1]+((k&2)?h:-h);v[2]=c[i*10+2]+((k&4)?h:-h);}
    std::unordered_map<uint64_t,int>M;M.reserve(n*2);auto key=[](int x,int y,int z){return ((uint64_t)(x+100000)<<42)^((uint64_t)(y+100000)<<21)^(uint64_t)(z+100000);};for(int i=0;i<n;i++)M[key((int)floorf(c[i*10]/q->s),(int)floorf(c[i*10+1]/q->s),(int)floorf(c[i*10+2]/q->s))]=i;
    static const int N6[6][3]={{-1,0,0},{1,0,0},{0,-1,0},{0,1,0},{0,0,-1},{0,0,1}};q->nb.resize((size_t)n*6);for(int i=0;i<n;i++)for(int f=0;f<6;f++){auto it=M.find(key((int)floorf(c[i*10]/q->s)+N6[f][0],(int)floorf(c[i*10+1]/q->s)+N6[f][1],(int)floorf(c[i*10+2]/q->s)+N6[f][2]));q->nb[(size_t)i*6+f]=it==M.end()?-1:it->second;}
    w->cu.push_back(q);}
// something that moves. v: place direction colour roughness emission kind (12)
void wood_dyn(World*w,int k,int nv,const float*v,int nf,const uint32_t*f){int id=2+k;Dyn&d=w->dy[k];if(d.v.size())rtcDetachGeometry(w->top,id);d.v.clear();if(!nf)return;d.v.assign(v,v+(size_t)nv*12);d.v.resize((size_t)nv*12+4);d.f.assign(f,f+(size_t)nf*3);RTCGeometry G=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,d.v.data(),0,48,nv);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,d.f.data(),0,12,nf);rtcSetGeometryBuildQuality(G,RTC_BUILD_QUALITY_LOW);rtcSetGeometryUserData(G,w);rtcSetGeometryIntersectFilterFunction(G,filt);rtcSetGeometryOccludedFilterFunction(G,filt);rtcCommitGeometry(G);rtcAttachGeometryByID(w->top,G,id);rtcReleaseGeometry(G);}
// blocks that fly
void wood_loose(World*w,int n,const float*c){Loose&q=w->lo;if(q.id>=0)rtcDetachGeometry(w->top,7);q.id=-1;if(!n)return;q.c.assign(c,c+(size_t)n*20);q.vb.resize((size_t)n*24+4);q.ib.resize((size_t)n*24);static const int Q[6][4]={{0,4,6,2},{1,3,7,5},{0,1,5,4},{2,6,7,3},{0,2,3,1},{4,5,7,6}};
    for(int i=0;i<n;i++){const float*k=c+(size_t)i*20;for(int j=0;j<8;j++){V p=V(k)+V(k+3)*((j&1)?1.f:-1.f)+V(k+6)*((j&2)?1.f:-1.f)+V(k+9)*((j&4)?1.f:-1.f);float*v=&q.vb[(size_t)i*24+j*3];v[0]=p.x;v[1]=p.y;v[2]=p.z;}for(int f=0;f<6;f++)for(int j=0;j<4;j++)q.ib[(size_t)i*24+f*4+j]=i*8+Q[f][j];}
    RTCGeometry G=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_QUAD);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,q.vb.data(),0,12,(size_t)n*8);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT4,q.ib.data(),0,16,(size_t)n*6);rtcSetGeometryBuildQuality(G,RTC_BUILD_QUALITY_LOW);rtcSetGeometryUserData(G,w);rtcCommitGeometry(G);rtcAttachGeometryByID(w->top,G,7);rtcReleaseGeometry(G);q.id=7;}
void wood_commit(World*w){rtcCommitScene(w->top);}
void wood_set(World*w,const Set*s){w->s=*s;}
int wood_setsize(){return sizeof(Set);}
}
// before a picture: which blocks are there now, and which parts of the real forest are gone
static void prep(World*w){const Set&s=w->s;static const int Q[6][4]={{0,4,6,2},{1,3,7,5},{0,1,5,4},{2,6,7,3},{0,2,3,1},{4,5,7,6}};auto par=[&](size_t n,std::function<void(size_t,size_t)>f){vector<std::thread>th;for(int t=0;t<w->T;t++)th.emplace_back([&,t]{f(n*t/w->T,n*(t+1)/w->T);});for(auto&t:th)t.join();};
    std::atomic<bool>any{s.nev==0};if(s.nev)par(w->nf,[&](size_t a,size_t b){bool z=false;for(size_t i=a;i<b;i++){const float*q=&w->tb[i*4];int k=0;for(int e=0;e<s.nev;e++){const Ev&E=s.ev[e];if(E.level<0)continue;float g=w->s0*(1<<E.level)*.87f+q[3],d=len(V(q)-V(E.c)),rr=E.r+E.spare;if(d+g+E.rag<rr&&d-g>=E.r0){k=1;break;}if(d-g<rr&&d+g+E.rag>=E.r0)k=2;}if(k)for(int e=0;e<s.nev;e++){const Ev&E=s.ev[e];if(E.level==-2){float d=len(V(q)-V(E.c));if(d-q[3]-w->s0*128*.87f-E.rag<E.r){if(d+q[3]+w->s0*128*.87f+E.rag<E.r){k=0;break;}k=2;}}}w->tc[i]=k;if(!k)z=true;}if(z)any=true;});
    bool full=false,heal=false;for(int e=0;e<s.nev;e++){if(s.ev[e].r>=(w->far_>100?2000.f:80.f))full=true;if(s.ev[e].level==-2)heal=true;}bool real=s.nev==0||any||!full||heal;if(real!=w->real){{RTCGeometry G=rtcGetGeometry(w->top,0);if(real)rtcEnableGeometry(G);else rtcDisableGeometry(G);rtcCommitGeometry(G);}w->real=real;}
    for(Cubes*c:w->cu){int L=c->id-8;bool use=false;for(int e=0;e<s.nev;e++)if(s.ev[e].level==L)use=true;if(!use){if(c->on){rtcDetachGeometry(w->top,c->id);c->on=false;c->sig=0;}continue;}
        vector<uint8_t>v(c->n);par(c->n,[&](size_t a,size_t b){for(size_t i=a;i<b;i++){V m(&c->c[i*10]);float h=c->s;v[i]=claims(s,L,(int)floorf(m.x/h),(int)floorf(m.y/h),(int)floorf(m.z/h),h)&&owner(w,m,L)<0;}});
        uint64_t sig=1469598103934665603ull;for(int i=0;i<c->n;i++)if(v[i])sig=(sig^i)*1099511628211ull;if(sig==c->sig&&c->on)continue;c->sig=sig;if(c->on)rtcDetachGeometry(w->top,c->id);c->on=false;
        c->face.clear();c->ib.clear();for(int i=0;i<c->n;i++)if(v[i])for(int f=0;f<6;f++){int o=c->nb[(size_t)i*6+f];if(o>=0&&v[o])continue;c->face.push_back(i*6+f);for(int k=0;k<4;k++)c->ib.push_back(i*8+Q[f][k]);}
        if(c->face.empty())continue;RTCGeometry G=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_QUAD);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,c->vb.data(),0,12,(size_t)c->n*8);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT4,c->ib.data(),0,16,c->face.size());rtcSetGeometryBuildQuality(G,RTC_BUILD_QUALITY_MEDIUM);rtcCommitGeometry(G);rtcAttachGeometryByID(w->top,G,c->id);rtcReleaseGeometry(G);c->on=true;}
    rtcCommitScene(w->top);}
static inline void ray(RTCRayHit&r,V o,V d,float tn,float tf){r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=tf;r.ray.mask=-1;r.ray.flags=0;r.ray.time=0;r.ray.id=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;}
static inline void bary(const float*A,int st,const uint32_t*f,float u,float v,int n,float*o){const float*a=A+(size_t)f[0]*st,*b=A+(size_t)f[1]*st,*c=A+(size_t)f[2]*st;float k=1-u-v;for(int i=0;i<n;i++)o[i]=a[i]*k+b[i]*u+c[i]*v;}
static inline bool blocked(const World*w,V o,V d,float tn,float tf);
static bool trace(const World*w,V o,V d,float tn,float tf,Hit&h,bool light=false){
    RTCRayHit r;ray(r,o,d,tn,tf);rtcIntersect1(w->top,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;
    h.t=r.ray.tfar;h.p=o+d*h.t;h.geom=r.hit.geomID;if(r.hit.instID[0]!=RTC_INVALID_GEOMETRY_ID)h.geom=r.hit.geomID&1;h.prim=r.hit.primID;h.ng=unit(V(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z));h.E=V(0.f);h.cube=0;h.emi=0;float u=r.hit.u,v=r.hit.v;h.fu=u;h.fv=v;const Set&s=w->s;
    if(h.geom<2){size_t f=(h.geom?w->nsolid:0)+h.prim;const uint32_t*F=&w->F[f*3];float q[9];bary(w->N.data(),3,F,u,v,3,q);h.n=unit(V(q));bary(w->C.data(),3,F,u,v,3,q);h.col=V(q);bary(w->U.data(),2,F,u,v,2,q);h.u=q[0];h.v=q[1];h.mat=w->fm[f];h.uvd=w->fuv[f];h.rough=w->mt[h.mat].rough;
        if(light){bary(w->Ed.data(),9,F,u,v,9,q);h.E=V(q)*V(s.gain[0])+V(q+3)*V(s.gain[1])+V(q+6)*V(s.gain[2])*glowk(h.p.y);}
        else{V a(&w->P[(size_t)F[0]*3]),b(&w->P[(size_t)F[1]*3]),c(&w->P[(size_t)F[2]*3]);const float*x=&w->U[(size_t)F[0]*2],*y=&w->U[(size_t)F[1]*2],*z=&w->U[(size_t)F[2]*2];float a1=y[0]-x[0],b1=y[1]-x[1],a2=z[0]-x[0],b2=z[1]-x[1],D=a1*b2-a2*b1;V e1=b-a,e2=c-a;float k=fabsf(D)>1e-14f?1/D:0.f;h.T=(e1*b2-e2*b1)*k;h.B=(e2*a1-e1*a2)*k;}}
    else if(h.geom<7){const Dyn&D=w->dy[h.geom-2];float q[12];bary(D.v.data(),12,&D.f[(size_t)h.prim*3],u,v,12,q);h.n=unit(V(q+3));h.col=V(q+6);h.rough=q[9];h.emi=q[10];const float*z=&D.v[(size_t)D.f[(size_t)h.prim*3]*12];h.mat=-1-(int)z[11];
        if(z[11]>=100){ // it wears one of the forest's own pictures
            h.mat=(int)z[11]-100;h.u=q[9];h.v=q[10];h.emi=0;h.rough=w->mt[h.mat].rough;if(light){h.E=V(s.sky)*V(s.gain[1])*1.5f;float nl=dot(h.n,V(s.sun));if(nl*dot(h.n,d)>0)nl=0;nl=fabsf(nl);if(nl>.02f&&!blocked(w,h.p+h.ng*(dot(h.ng,V(s.sun))>0?6e-4f:-6e-4f),V(s.sun),3e-4f,w->far_))h.E+=V(s.sunc)*V(s.gain[0])*nl;h.uvd=1;}else{const uint32_t*F=&D.f[(size_t)h.prim*3];const float*A=&D.v[(size_t)F[0]*12],*B=&D.v[(size_t)F[1]*12],*C=&D.v[(size_t)F[2]*12];V e1=V(B)-V(A),e2=V(C)-V(A);float a1=B[9]-A[9],b1=B[10]-A[10],a2=C[9]-A[9],b2=C[10]-A[10],dt=a1*b2-a2*b1;float k=fabsf(dt)>1e-14f?1/dt:0.f;h.T=(e1*b2-e2*b1)*k;h.B=(e2*a1-e1*a2)*k;h.uvd=sqrtf(fabsf(dt)/(len(cross(e1,e2))+1e-14f));}}}
    else{ // a block: soft bright edges like a real object
        V c,X,Y,Z;const float*k;if(h.geom==7){k=&w->lo.c[(size_t)(h.prim/6)*20];c=V(k);X=V(k+3);Y=V(k+6);Z=V(k+9);h.col=V(k+12);h.E=V(k+15);h.rough=k[18];h.emi=1;}else{const Cubes*C=0;for(const Cubes*q:w->cu)if(q->id==h.geom)C=q;h.prim=C->face[h.prim];k=&C->c[(size_t)(h.prim/6)*10];c=V(k);float hh=C->s*.4985f;X=V(hh,0,0);Y=V(0,hh,0);Z=V(0,0,hh);h.col=V(k+3);h.E=V(k+6);h.rough=k[9];h.emi=1;}
        h.cid=h.prim/6;V q=h.p-c;float Lx=dot(X,X),Ly=dot(Y,Y),Lz=dot(Z,Z);float a=dot(q,X)/Lx,b=dot(q,Y)/Ly,e=dot(q,Z)/Lz;int fc=h.prim%6;V fn=fc<2?X:fc<4?Y:Z;if(!(fc&1))fn=fn*-1.f;fn=unit(fn);h.ng=fn;float ed=.86f,bA=0,bB=0,bC=0;auto e_=[&](float t){float m=fabsf(t);return m>ed?(t>0?1:-1)*(m-ed)/(1-ed)*.95f:0.f;};if(fc>1)bA=e_(a);if(fc<2||fc>3)bB=e_(b);if(fc<4)bC=e_(e);h.n=unit(fn+unit(X)*bA+unit(Y)*bB+unit(Z)*bC);h.fu=max(fc>1?fabsf(a):0.f,max((fc<2||fc>3)?fabsf(b):0.f,fc<4?fabsf(e):0.f));h.mat=-1-CUBE;h.cube=k;
        if(light){V em=h.E;h.E=V(0.f);if(h.geom!=7){const Cubes*C=0;for(const Cubes*q2:w->cu)if(q2->id==h.geom)C=q2;const float*z=&C->E[(size_t)h.cid*54+fc*9];h.E=V(z)*V(s.gain[0])+V(z+3)*V(s.gain[1])+V(z+6)*V(s.gain[2]);}else h.E=V(s.sky)*2.f*V(s.gain[1]);h.col=h.col;h.T=em;}}
    return true;}
static inline bool blocked(const World*w,V o,V d,float tn,float tf){int m=MODE;if(m==0)MODE=1;RTCRay r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=tn;r.tfar=tf;r.mask=-1;r.flags=0;r.time=0;r.id=0;rtcOccluded1(w->top,&r);MODE=m;return r.tfar<0;}
// ---------------------------------------------------------------- light from the sky and the air
static struct{int on=0;float p[3],d[3],r,soft,base;}SP;
static float spot(V p){if(!SP.on)return 1;V D(SP.d),q=p-V(SP.p);float a=dot(q,D);V e=q-D*a;float l=len(e);l*=1+.16f*noise(e*.016f)+.05f*noise(e*.055f+V(4.f));return SP.base+(1-SP.base)*(1-ss(SP.r,SP.r+SP.soft,l));}
static V skyc(const Set&s,V d){V S(s.sun);float up=d.y;V c=mix(V(s.gnd),V(s.sky),ss(-.25f,.55f,up));float k=max(dot(d,S),0.f);c+=V(s.sunc)*(s.skyglow*(.10f*k*k*k*k+.35f*powf(k,24)));return c*V(s.gain[1]);}
// clouds, for places where you can see the sky. spare[0] how many, spare[1] how wide they are
static V clouds(const Set&s,V d,V c){if(s.spare[0]<=0||d.y<.015f)return c;V S(s.sun);float k=1/(d.y+.10f);V q(d.x*k*s.spare[1]+s.time*.004f+s.spare[2],s.time*.006f,d.z*k*s.spare[1]);float f=fbm(q*V(1.f,1.f,1.6f),5)*1.9f+.5f,dn=ss(1.02f-s.spare[0],1.35f-s.spare[0]*.8f,f);if(dn<=0)return c;float th=fbm(q*V(1.f,1.f,1.6f)+V(S.x,0,S.z)*.22f,4)*1.9f+.5f,lit=cl(.62f+(f-th)*1.5f),g=max(dot(d,S),0.f);V L=mix(V(s.sky)*V(s.gain[1])*.55f+V(s.gnd)*V(s.gain[1])*.3f,V(s.sunc)*V(s.gain[0])*(.055f+.20f*powf(g,6))+V(s.sky)*V(s.gain[1])*.5f,lit);float far_=ss(.015f,.16f,d.y);return mix(c,L,dn*.92f*far_);}
struct Surf{V alb,n,em;float rough,spec,trans;int kind;};
static float LODK=0;   // how wide one dot is, per metre
// grain, joints, scratches: things too fine for the model, worked out from the place itself. pix: how wide one dot is there
static inline float oc(V p,float f,float pix){float k=cl(1.6f-3.2f*pix*f);return k>0?k*noise(p*f):0.f;}
static float hbark(V p,float pix){V q(p.x,p.y*.34f,p.z);V wv(noise(p*V(.8f)),noise(p*V(.7f)+V(4.f)),noise(p*V(.9f)+V(8.f)));q=q+wv*.35f;float a=1-2.2f*fabsf(oc(q,1.5f,pix)),b=1-2.2f*fabsf(oc(q+V(5.f),3.7f,pix)),c=oc(q,9.f,pix),d=oc(p,26.f,pix),e=oc(p,70.f,pix);return a*.34f+b*.17f+c*.10f+d*.045f+e*.018f;}
static float hstone(V p,float pix,float&jt,float&id,float J=1.f){float R=26,u=atan2f(p.x,p.z)*R,cw=2.6f,ch=1.35f;float row=floorf(p.y/ch),v=p.y/ch-row;float sh=(hs((int)row,3,1)&255)/255.f;float uu=u/cw+sh,col=floorf(uu),x=uu-col;id=(hs((int)row,(int)col,9)&1023)/1023.f;float dj=min(min(v,1-v)*ch,min(x,1-x)*cw);float w=.035f+pix;jt=J*(1-ss(w*.4f,w*1.6f,dj))*cl(1.7f-4.f*pix);id=.5f+(id-.5f)*J;return -jt*.05f+oc(p,1.1f,pix)*.07f+oc(p,4.f,pix)*.035f+oc(p,13.f,pix)*.018f+oc(p,41.f,pix)*.008f+(id-.5f)*.02f;}
static float hmetal(V p,float pix){return oc(p,3.1f,pix)*.030f+oc(p,11.f,pix)*.014f+oc(V(p.x*3,p.y*.4f,p.z*3),17.f,pix*3)*.004f+oc(p,60.f,pix)*.002f;}
static float hmoss(V p,float pix){return oc(p,.5f,pix)*.25f+oc(p,2.f,pix)*.12f+oc(p,7.f,pix)*.07f+oc(p,23.f,pix)*.035f+oc(p,67.f,pix)*.016f;}
static float hbone(V p,float pix){V q(p.x,p.y*.5f,p.z);return -.05f*ss(.86f,1.f,1-fabsf(oc(q,.6f,pix))*3)+oc(p,2.5f,pix)*.020f+oc(p,9.f,pix)*.012f+oc(p,31.f,pix)*.006f+oc(p,90.f,pix)*.0025f;}
struct Surf;static void detail(Surf&S,int kind,V p,V n,float pix,V&nx);
static Surf stuff(const World*w,const Hit&h,V wo){
    const Set&s=w->s;Surf S;S.em=V(0.f);S.trans=0;S.spec=.04f;S.alb=h.col;S.n=h.n;S.rough=h.rough;V ng=h.ng;if(dot(ng,wo)<0)ng=ng*-1.f;if(dot(S.n,ng)<0)S.n=S.n*-1.f;
    if(h.mat<0){S.kind=-1-h.mat;if(S.kind==CUBE){S.em=h.E*V(s.gain[3]);float e=ss(.90f,.99f,h.fu);S.alb=S.alb*(1-.35f*ss(.975f,1.f,h.fu))+V(.05f)*e;S.spec=.05f;S.rough=h.rough;}else if(S.kind==EYE&&EYS.size()){V a,em,nd,ns;eyelook(h.p,wo*-1.f,a,em,nd,ns);S.alb=a;S.em=em*V(s.gain[4]);S.n=nd;S.spec=0;S.rough=1;}else{S.em=S.alb*h.emi*V(s.gain[4]);if(S.kind==FUR)S.trans=.25f;if(S.kind==LEAF||S.kind==WING)S.trans=.5f;}return S;}
    const Mat&m=w->mt[h.mat];S.kind=m.kind;S.alb=S.alb*V(m.col);S.spec=m.spec;S.trans=m.trans;float lod=0,near=h.t;if(m.map>=0||m.nrm>=0){int k=m.map>=0?m.map:m.nrm;lod=log2f(max(h.t*LODK*h.uvd*w->tx[k].w,1e-6f)/max(fabsf(dot(ng,wo)),.25f));}
    float q[4]={1,1,1,1},r[4],b[4];if(m.map>=0){w->tx[m.map].at(h.u,h.v,lod,true,q);S.alb=S.alb*V(q);}
    V nx(0.f);float T1=1/(len(h.T)+1e-9f),B1=1/(len(h.B)+1e-9f);
    if(m.nrm>=0){w->tx[m.nrm].at(h.u,h.v,lod,false,b);nx+=h.T*(T1*(b[0]-.5f)*2.2f)+h.B*(B1*(b[1]-.5f)*2.2f);}
    if(m.kind==SOIL||m.kind==BARK||m.kind==ROCK){ // finer grain from the same pictures, laid again smaller
        float k=m.kind==BARK?5.f:4.3f,nr=1-ss(.5f,3.5f,near);if(nr>0){w->tx[m.map].at(h.u*k+.31f,h.v*k,lod+log2f(k),true,r);w->tx[m.nrm].at(h.u*k+.31f,h.v*k,lod+log2f(k),false,b);float f=lum(V(r))/.11f;if(m.kind==ROCK)f=lum(V(r))/.16f;S.alb=S.alb*mix(1.f,min(max(.45f+.55f*f,.35f),1.8f),nr);nx+=(h.T*(T1*(b[0]-.5f))+h.B*(B1*(b[1]-.5f)))*(1.6f*nr);}
        float green=cl((q[1]-q[0])/(q[0]+.02f)*2.2f);if(m.kind==ROCK)green*=.8f;S.rough=mix(.80f,.95f,green);S.spec=mix(.035f,.015f,green);
        float wt=1-ss(.02f,.10f,h.p.y+.02f*noise(h.p*23.f));if(m.kind!=BARK){S.alb=S.alb*(1-.45f*wt);S.rough=mix(S.rough,.22f,wt*.9f);}
        S.rough=mix(S.rough,.35f,s.wet*(1-green)*ss(-.1f,.25f,noise(h.p*9.f)));S.alb=S.alb*(1-.25f*s.wet);
        if(green>.1f){float f=noise(h.p*620.f);nx+=(h.T*T1*f+h.B*B1*noise(h.p*620.f+V(9.f)))*(1.3f*green*nr);S.alb=S.alb*(1+.5f*f*green*nr);S.trans=0;}}
    else if(m.bump>=0){float e=1.5f/w->tx[m.bump].w*powf(2,max(lod,0.f));w->tx[m.bump].at(h.u+e,h.v,lod,true,r);w->tx[m.bump].at(h.u,h.v+e,lod,true,b);float a0=q[1];nx+=(h.T*(T1*(a0-r[1]))+h.B*(B1*(a0-b[1])))*m.bk;}
    if(m.bump<0&&m.bk>100){V d_(0.f);detail(S,(int)m.bk,own(h.geom,h.p),unit(ownd(h.geom,h.n)),max(h.t*LODK,.0003f),d_);nx+=outd(h.geom,d_);}
    if(m.kind==CAP){float rad=sqrtf(h.u*h.u+h.v*h.v),ph=atan2f(h.u,h.v);float c=noise(h.p*V(38.f))+.5f*noise(h.p*V(90.f));float pl=powf(.5f+.5f*cosf(ph*183+4*sinf(ph*15+2*rad)),3)*ss(.58f,.99f,rad)*(1-ss(.6f,2.6f,near));S.alb=S.alb*(1+.22f*c-.25f*pl);S.rough=.20f+.12f*c+.2f*pl;S.spec=.045f;nx+=(h.T*T1*noise(h.p*260.f)+h.B*B1*noise(h.p*260.f+V(5.f)))*.12f;}
    if(m.kind==METAL){S.spec=.5f;S.rough=min(S.rough,.38f);}
    if(m.kind==SHEER||m.kind==CLOTH){float y=min(S.alb.x,S.alb.y*1.6f),g=ss(.16f,.42f,y-S.alb.z*1.1f);S.spec=mix(m.spec,.55f,g);S.rough=mix(S.rough,.34f,g);S.trans*=1-.8f*g;if(m.nrm<0){float f=noise(h.p*V(900.f));nx+=(h.T*T1*f+h.B*B1*noise(h.p*V(900.f)+V(5.f)))*(.10f*(1-ss(.8f,3.f,near)));}}
    if(m.kind==FLESH){float c=noise(h.p*V(60.f,12.f,60.f))+.5f*noise(h.p*V(220.f,30.f,220.f));S.alb=S.alb*(1+.3f*c);nx+=h.T*T1*(.35f*c);}
    if(m.grp>=0){V e(m.em);e=e*glowk(h.p.y);if(m.kind==GILL)e=e*(.43f+h.u*.87f);if(m.grp==2&&w->far_>100)e=e*(.42f+1.2f*ss(-.45f,.5f,noise(h.p*.8f+V(3.f))+.45f*noise(h.p*2.9f)));S.em=e*S.alb*V(s.gain[m.grp]);if(m.kind==VEIN)S.em=e*V(s.gain[m.grp]);}
    S.n=unit(S.n+nx);float c=dot(S.n,wo);if(c<.04f)S.n=unit(S.n+wo*(.05f-c));S.rough=min(max(S.rough,.06f),1.f);S.alb=V(cl(S.alb.x),cl(S.alb.y),cl(S.alb.z));return S;}
static void detail(Surf&S,int kind,V p,V n,float pix,V&nx){
    V t=fabsf(n.y)>.9f?V(1,0,0):unit(cross(V(0,1,0),n)),b=cross(n,t);float e=max(pix*.8f,.004f),h0,h1,h2,k=1;
    if(kind==101){h0=hbark(p,pix);h1=hbark(p+t*e,pix);h2=hbark(p+b*e,pix);float c=ss(-.1f,.45f,h0);S.alb=S.alb*mix(.42f,1.55f,c)*(1+.35f*oc(p,.35f,pix));float g=ss(.05f,.35f,noise(p*.22f)+n.y*.35f-.12f)*ss(-.1f,.4f,n.y);S.alb=mix(S.alb,V(.045f,.062f,.018f)*(.6f+c),g*.75f);S.rough=min(1.f,S.rough+.05f);k=1.f;}
    else if(kind==102||kind==110){/* 110: rough stone that grew, no masonry joints (the horns) */float j0,j1,i0,i1,J=kind==102?1.f:0.f;h0=hstone(p,pix,j0,i0,J);h1=hstone(p+t*e,pix,j1,i1,J);h2=hstone(p+b*e,pix,j1,i1,J);S.alb=S.alb*(1-.6f*j0)*(.72f+.6f*i0)*(1+.55f*oc(p,1.7f,pix)+.35f*oc(p,7.f,pix));float g=ss(.12f,.42f,noise(p*.3f)+.25f*noise(p*1.9f))*.5f;S.alb=mix(S.alb,V(.040f,.055f,.022f),g*ss(-.6f,.5f,n.y));S.rough=min(1.f,max(.35f,S.rough-.25f*i0+.2f*oc(p,3.f,pix)));k=1.f;}
    else if(kind==103){h0=hmetal(p,pix);h1=hmetal(p+t*e,pix);h2=hmetal(p+b*e,pix);float d=ss(-.05f,.4f,noise(p*1.3f)+.5f*noise(p*4.7f));S.alb=S.alb*mix(1.12f,.42f,d*.8f)*(1+.25f*oc(p,9.f,pix));S.rough=min(.6f,S.rough*(.75f+.7f*d));k=1.f;}
    else if(kind==104){h0=hmoss(p,pix);h1=hmoss(p+t*e,pix);h2=hmoss(p+b*e,pix);float c=ss(-.12f,.16f,h0),d=ss(.0f,.35f,noise(p*.09f)+.4f*noise(p*.31f));/* far hills: single cushions of moss melt into woods and meadows, no sandpaper */float fa=ss(.045f,.17f,pix);if(fa>0){float g=noise(p*.013f)+.55f*noise(p*.034f+V(5.f))+.30f*oc(p,.085f,pix)+.12f*oc(p,.21f,pix);c=mix(c,ss(-.42f,.46f,g),fa);d=mix(d,ss(-.05f,.6f,noise(p*.009f+V(2.f))+.4f*noise(p*.027f)),fa);}S.alb=mix(V(.018f,.024f,.010f),V(.085f,.105f,.030f),c)*mix(1.f,.7f,d);S.alb=mix(S.alb,V(.085f,.052f,.038f)*(.5f+c),d*.55f);S.rough=.95f;S.spec=.015f;k=1.2f*(1-.93f*fa);}
    else if(kind==105){h0=hbone(p,pix);h1=hbone(p+t*e,pix);h2=hbone(p+b*e,pix);S.alb=S.alb*(.86f+2.2f*min(h0+.02f,.05f)+.22f*oc(p,1.2f,pix));S.alb=S.alb*mix(V(1.f),V(.62f,.46f,.34f),ss(.1f,.5f,noise(p*.4f)+.5f*noise(p*1.6f)+.3f*noise(p*6.f))*.55f);k=1.f;}
    else if(kind==107){ // ship's planks: grain runs from bow to stern
        auto f=[&](V q){V g(q.x,q.y,q.z*.09f);return oc(g,9.f,pix)*.0035f+oc(g,27.f,pix)*.0022f+oc(g,80.f,pix)*.0009f;};e=max(pix*.8f,.0012f);h0=f(p);h1=f(p+t*e);h2=f(p+b*e);V g(p.x,p.y,p.z*.09f);S.alb=S.alb*(1+.55f*oc(g,9.f,pix)+.5f*oc(g,31.f,pix)+.35f*oc(g,85.f,pix)+.25f*oc(p,1.1f,pix));S.rough=min(1.f,max(.3f,S.rough+.4f*oc(p,2.3f,pix)));}
    else if(kind==108){ // ship's brass and gold: worn, scratched
        auto f=[&](V q){return oc(q,14.f,pix)*.0012f+oc(q,55.f,pix)*.0005f;};e=max(pix*.8f,.0012f);h0=f(p);h1=f(p+t*e);h2=f(p+b*e);float d=ss(.0f,.45f,noise(p*3.1f)+.5f*noise(p*11.f));S.alb=S.alb*mix(1.08f,.55f,d*.7f);S.rough=min(.55f,S.rough*(.8f+.7f*d)+.05f*oc(p,30.f,pix));}
    else if(kind==109){ // canvas: weave and creases
        auto f=[&](V q){return oc(V(q.x,q.y,q.z*.6f),1.4f,pix)*.03f+oc(q,5.f,pix)*.006f;};e=max(pix*.8f,.004f);h0=f(p);h1=f(p+t*e);h2=f(p+b*e);S.alb=S.alb*(1+.20f*oc(p,2.2f,pix)+.14f*oc(p,9.f,pix)+.10f*oc(p,45.f,pix));}
    else if(kind==106){float v=oc(p,14.f,pix)*.4f+oc(V(p.x,p.y*.3f,p.z),40.f,pix)*.4f;S.alb=S.alb*(1+.45f*v);return;}
    else return;
    nx+=t*(-(h1-h0)/e*k)+b*(-(h2-h0)/e*k);}
// what a second look sees: colour times the light already worked out there
static V second(const World*w,const Hit&h,V wo){
    const Set&s=w->s;if(h.mat<0){int k=-1-h.mat;if(k==CUBE)return h.col*h.E*.3183f+h.T*V(s.gain[3]);if(k==EYE&&EYS.size()){V a,em,nd,ns;eyelook(h.p,wo*-1.f,a,em,nd,ns);return a*(V(s.sky)*V(s.gain[1])*.5f)+em*V(s.gain[4]);}return h.col*(V(s.sky)*V(s.gain[1])*.5f)+h.col*h.emi*V(s.gain[4]);}
    const Mat&m=w->mt[h.mat];V a=h.col*V(m.col);if(m.map>=0){float q[4];w->tx[m.map].at(h.u,h.v,3,true,q);a=a*V(q);}if(m.kind==WATER)return V(.05f,.10f,.10f)*V(s.gain[1])*V(s.sky)*2.f+h.E*V(.02f,.04f,.035f);if(m.kind==DROP||m.kind==SILK)return h.E*.2f;V o=a*h.E*.3183f;if(m.grp>=0){V e(m.em);e=e*glowk(h.p.y);o+=(m.kind==VEIN||m.kind==GEM?e:e*a)*V(s.gain[m.grp]);}return o;}
static inline float ggx(float nh,float al){float q=nh*nh*(al*al-1)+1;return al*al/(3.1416f*q*q);}
static V lobe(const Surf&S,V wo,V wi){float nl=dot(S.n,wi);V d=S.alb*(max(nl,0.f)*.3183f);if(nl>0){V H=unit(wi+wo);float nh=cl(dot(S.n,H)),vh=cl(dot(wo,H)),nv=max(dot(S.n,wo),.05f),al=S.rough*S.rough,F=S.spec+(1-S.spec)*powf(1-vh,5),kk=(S.rough+1)*(S.rough+1)/8,G=1/((nv*(1-kk)+kk)*(nl*(1-kk)+kk)*4);V sp(min(ggx(nh,al)*F*G,60.f)*nl);if(S.kind>=SHEER&&S.spec>.1f)sp=sp*mix(V(1.f),S.alb*2.f,cl((S.spec-.1f)*2.5f));d+=sp;}return d;}
static float caustic(const World*w,V p){float t=w->s.time;float q[4];const Tex&x=w->tx[1];x.at(p.x*1.1f+.03f*t,p.z*1.1f-.09f*t,2,false,q);float a=q[0]-.5f;x.at(p.x*2.3f-.06f*t,p.z*2.3f-.13f*t,2,false,q);float b=q[1]-.5f;float c=1-fabsf(a+b)*5.5f;return .55f+1.9f*max(c,0.f)*max(c,0.f);}
static V direct(const World*w,const Surf&S,V p,V ng,V wo,Rng&R,float u1,float u2){
    const Set&s=w->s;V out(0.f);V L0(s.sun);if(dot(ng,wo)<0)ng=ng*-1.f;
    if(s.sunc[0]+s.sunc[1]+s.sunc[2]>0){float a=6.2831853f*u1,r=sqrtf(u2)*s.sunr;V t=unit(cross(L0,V(.3f,.2f,1))),b=cross(L0,t);V L=unit(L0+t*(cosf(a)*r)+b*(sinf(a)*r));float g=dot(ng,L);bool back=g<0;
        if(!back||S.trans>0){if(!blocked(w,p+ng*(back?-4e-4f:4e-4f),L,2e-4f,w->far_)){V c=V(s.sunc)*(V(s.gain[0])*spot(p));if(p.y<.02f&&w->far_<100)c=c*caustic(w,p)*V(.62f,.85f,.80f);if(!back)out+=c*lobe(S,wo,L);if(S.trans>0){float k=back?1.f:0.f;V tc=S.alb*(S.alb.z>S.alb.y?V(1.30f,1.0f,1.45f):V(1.25f,1.35f,.75f));out+=c*tc*(k*S.trans*fabsf(dot(S.n,L))*.3183f*1.6f);}}}}
    if(s.nl){float cdf[16],tot=0;for(int i=0;i<s.nl;i++){V l=V(s.la[i].p)-p;float d2=dot(l,l)+s.la[i].r*s.la[i].r;float nl=dot(S.n,l)/sqrtf(d2);tot+=lum(V(s.la[i].c))/d2*(max(nl,0.f)+.05f+S.trans*.2f);cdf[i]=tot;}if(tot>0){float u=R.f()*tot;int k=0;while(k<s.nl-1&&cdf[k]<u)k++;float pr=(cdf[k]-(k?cdf[k-1]:0))/tot;const Lamp&q=s.la[k];V j=unit(V(R.f()-.5f,R.f()-.5f,R.f()-.5f));V l=V(q.p)+j*q.r-p;float d=len(l);l=l/d;float g=dot(ng,l);if(g>0||S.trans>0)if(!blocked(w,p+ng*(g>0?4e-4f:-4e-4f),l,2e-4f,d-q.r*1.05f)){V c=V(q.c)*(1/(pr*max(d*d,q.r*q.r)));out+=g>0?c*lobe(S,wo,l):c*S.alb*(S.trans*fabsf(dot(S.n,l))*.4f);}}}
    return out;}
static V gather(const World*w,const Surf&S,V p,V ng,V wo,float u1,float u2){
    const Set&s=w->s;if(dot(ng,wo)<0)ng=ng*-1.f;V n=S.n;V o=ng;float pick=1;if(S.trans>0){float a=S.trans*.45f;if(u1<a){u1/=a;n=n*-1.f;o=o*-1.f;}else u1=(u1-a)/(1-a);}V d=onb(n,u1,u2);if(dot(d,o)<=0)d=d-o*(2*dot(d,o));Hit h;MODE=4;V L;bool ok=trace(w,p+o*4e-4f,d,2e-4f,w->far_,h,true);MODE=0;if(ok){L=second(w,h,d*-1.f);float f=expf(-s.sig*h.t);L=L*f+V(s.fogc)*V(s.gain[1])*(1-f);}else L=skyc(s,d);float m=mx(L);if(m>s.clampv)L=L*(s.clampv/m);return L*S.alb*(pick*s.bounce);}
static inline V refl(V d,V n){return d-n*(2*dot(d,n));}
static bool blocked_(const World*w,V o,V d,float tn,float tf){return blocked(w,o,d,tn,tf);}
static bool refr(V d,V n,float eta,V&o){float c=-dot(d,n),k=1-eta*eta*(1-c*c);if(k<0)return false;o=unit(d*eta+n*(eta*c-sqrtf(k)));return true;}
static inline float fres(float c,float f0){return f0+(1-f0)*powf(1-cl(c),5);}
// what is over there, for mirrors and glass
static V view(const World*w,V o,V d,float tn,Rng&R){const Set&s=w->s;Hit h;if(!trace(w,o,d,tn,w->far_,h,true))return ENV.w?envat(d,false):skyc(s,d);V c=second(w,h,d*-1.f);float f=expf(-s.sig*h.t);return c*f+V(s.fogc)*V(s.gain[1])*(1-f);}
static V path(const World*w,V o,V d,Rng&R,float*aux,float u1,float u2,float u3,float u4,float clipn){
    const Set&s=w->s;V out(0.f),T(1.f);float tn=clipn;V o0=o,d0=d;float t0=-1,Tv=1,tv=0;V vo(0.f),va(0.f);int nv=0;
    for(int b=0;b<7;b++){Hit h;MODE=0;bool ok=trace(w,o,d,tn,w->far_*2,h);if(b==0&&ok)h.t+=tv;
        if(ok&&h.mat>=0&&w->mt[h.mat].kind==SHEER&&nv<14){nv++;V wo=d*-1.f;const Mat&m=w->mt[h.mat];Surf S=stuff(w,h,wo);float a=cl(w->tx[m.map].alpha(h.u,h.v)*m.bk);{float q[4];float l=log2f(max(h.t*LODK*h.uvd*w->tx[m.map].w,1e-6f));w->tx[m.map].at(h.u,h.v,l,true,q);a=cl(q[3]*m.bk);}a=1-powf(1-a,1/max(fabsf(dot(h.ng,wo)),.35f));   // thread seen edge on hides more
            V c=direct(w,S,h.p,h.ng,wo,R,u1,u2)+gather(w,S,h.p,h.ng,wo,R.f(),R.f());float m1=mx(c);if(m1>s.clampv*2)c=c*(s.clampv*2/m1);
            if(b==0){float Tr=expf(-s.sig*h.t);vo+=(c*Tr+V(s.fogc)*V(s.gain[1])*(1-Tr))*(Tv*a);va+=S.alb*(Tv*a);Tv*=1-a;tv=h.t;}else{out+=T*c*a;T=T*(1-a);}
            o=h.p;tn=3e-4f;b--;continue;}
        if(b==0){t0=ok?h.t:w->far_;if(aux)aux[6]=ok?h.t:1e4f;}
        bool wide=w->far_>100;   // a place so big that you see its horizon: far hills in the haze, not a black hole
        if(!ok&&b==0&&PLATE.w){out+=plateat(PX,PY);if(aux)aux[0]=aux[1]=aux[2]=1;t0=0;break;}if(!ok&&ENV.w){out+=T*envat(d,true);if(b==0&&aux){aux[0]=aux[1]=aux[2]=1;}if(b==0)t0=ENV.e0<-10?0:airend(o,d,w->far_);break;}if(!ok){V k=skyc(s,d);if(wide&&d.y<.02f)k=mix(V(s.fogc)*V(s.gain[1])*.95f,k,ss(-.02f,.02f,d.y));out+=T*clouds(s,d,k)*(!wide&&b==0&&d.y<0?max(0.f,1+d.y*30.f)*.9f+.02f:1.f);if(!wide&&b==0&&d.y<-.03f)t0=1.5f;if(b==0&&aux){aux[0]=aux[1]=aux[2]=1;}break;}
        V wo=d*-1.f;int kind=h.mat<0?-1-h.mat:w->mt[h.mat].kind;
        if(kind==WATER){V n;float q[4],q2[4];float t=s.time;const Tex&x=w->tx[1];float fx=h.p.x-.46f*sinf(h.p.z*.8f-.9f);x.at(fx*.53f,h.p.z*.76f+.081f*t,1,false,q);x.at(fx*1.4f-.074f*t,h.p.z*2.9f+.137f*t,1,false,q2);float k=1/(1+h.t*.10f);n=unit(V(((q[0]-.5f)*.26f+(q2[0]-.5f)*.17f)*k,1,((q[1]-.5f)*.26f+(q2[1]-.5f)*.17f)*k));if(dot(n,wo)<0)n=n*-1.f;if(dot(n,wo)<.03f)n=unit(n+wo*.05f);float F=fres(dot(n,wo),.021f);
            if(b==0&&aux){aux[0]=.5f;aux[1]=.6f;aux[2]=.6f;aux[3]=n.x;aux[4]=n.y;aux[5]=n.z;}
            V r=refl(d,n);if(r.y<.01f)r.y=.01f;V L=view(w,h.p+V(0,3e-3f,0),unit(r),1e-3f,R);{V H=unit(V(s.sun)+wo);float nh=cl(dot(n,H));if(s.sunc[0]>0&&!blocked(w,h.p+V(0,3e-3f,0),V(s.sun),1e-3f,w->far_))L+=V(s.sunc)*V(s.gain[0])*min(ggx(nh,.035f)*.25f,14.f);}out+=T*L*F;T=T*(1-F);if(h.mat>=0&&w->mt[h.mat].trans>0){/* wide water: its own colour and foam, lit, over the bed */const Mat&m=w->mt[h.mat];V al=V(m.col);if(m.map>=0){float q[4];w->tx[m.map].at(h.u,h.v,3,true,q);al=al*V(q);}V li=V(s.sky)*V(s.gain[1]);if(!blocked(w,h.p+V(0,3e-3f,0),V(s.sun),1e-3f,w->far_))li+=V(s.sunc)*V(s.gain[0])*(cl(s.sun[1])*.3183f);out+=T*al*li*m.trans;T=T*(1-m.trans);}V e;if(!refr(d,n,.752f,e))break;d=e;o=h.p-V(0,2e-3f,0);tn=1e-3f;Hit g;continue;}
        if(kind==DROP){V n=h.n;bool in=dot(h.ng,d)>0;if(in)n=n*-1.f;if(dot(n,wo)<.02f)n=unit(n+wo*(.03f-dot(n,wo)));float F=fres(dot(n,wo),.022f);if(b==0&&aux){aux[0]=aux[1]=aux[2]=.8f;aux[3]=n.x;aux[4]=n.y;aux[5]=n.z;}
            if(!in){V L=view(w,h.p+n*3e-4f,refl(d,n),2e-4f,R);V H=unit(V(s.sun)+wo);if(!blocked(w,h.p+n*3e-4f,V(s.sun),2e-4f,w->far_))L+=V(s.sunc)*V(s.gain[0])*min(ggx(cl(dot(n,H)),.05f)*.25f,40.f);out+=T*L*F;for(int i=0;i<s.nl;i++){V l=V(s.la[i].p)-h.p;float D=len(l);V H2=unit(l/D+wo);out+=T*V(s.la[i].c)*(min(ggx(cl(dot(n,H2)),.06f),w->far_)*.02f/max(D*D,1e-4f));}T=T*(1-F);}V e;if(!refr(d,n,in?1.33f:.752f,e))e=refl(d,n);d=e;o=h.p+d*2e-4f;tn=1e-4f;continue;}
        if(kind==SILK){out+=T*(h.col*V(.8f)*(V(s.sky)*V(s.gain[1])+V(s.sunc)*V(s.gain[0])*.25f)*.25f);T=T*.72f;o=h.p+d*4e-4f;tn=2e-4f;if(b==0&&aux){aux[0]=aux[1]=aux[2]=.6f;aux[3]=h.n.x;aux[4]=h.n.y;aux[5]=h.n.z;}continue;}
        if(kind==GEM){ // a coloured stone: a skin that mirrors, clouds and cracks inside, and whatever is behind it, bent
            const Mat&m=w->mt[h.mat];V n=h.ng;bool in=dot(n,d)>0;if(in)n=n*-1.f;V p=h.p;float q[4];w->tx[10].at(p.x*1.7f+p.y*.7f,p.z*1.7f+p.y*.55f,2,false,q);n=unit(n+V(q[0]-.5f,(q[1]-.5f)*.5f,q[1]-.5f)*.10f);if(dot(n,wo)<.02f)n=unit(n+wo*(.03f-dot(n,wo)));if(b==0&&aux){aux[0]=.6f;aux[1]=.35f;aux[2]=.8f;aux[3]=n.x;aux[4]=n.y;aux[5]=n.z;}
            float F=fres(dot(n,wo),.055f);V L=view(w,p+n*1e-3f,refl(d,n),5e-4f,R);V H=unit(V(s.sun)+wo);bool lit=dot(n,V(s.sun))>0&&!blocked(w,p+n*1e-3f,V(s.sun),5e-4f,w->far_);if(lit)L+=V(s.sunc)*V(s.gain[0])*min(ggx(cl(dot(n,H)),.03f)*.25f,20.f);out+=T*L*F;T=T*(1-F);
            V e;if(!refr(d,n,.65f,e))e=d;Hit g;float tm=.12f;bool x=trace(w,p-n*1e-3f,e,5e-4f,1.2f,g);if(x)tm=g.t;V glow(0.f);float ab=0;for(int k=0;k<4;k++){float tt=tm*(k+u1)/4;V z=p+e*tt;float c1=fbm(z*V(14.f,5.f,14.f),3),pl=1-min(fabsf(noise(z*V(9.f,17.f,9.f)+V(c1))*7.f),1.f);float sun=ss(-.2f,.5f,c1);glow+=(mix(V(.07f,.012f,.17f),V(.62f,.22f,.80f),sun)*(.55f+1.6f*pl*pl*pl))*expf(-3.f*tt);}glow=glow*.25f;
            V am=skyc(s,V(0,1,0))*.55f+h.E;float bt=.35f+.65f*cl(.5f+.5f*dot(e,V(s.sun)));V sl=V(s.sunc)*V(s.gain[0])*(lit?.10f:.035f)*bt;out+=T*glow*(am+sl+V(m.em)*V(s.gain[2])*7.f)*1.5f;
            T=T*V(expf(-1.6f*tm*3),expf(-4.6f*tm*3),expf(-1.1f*tm*3))*.8f;if(x&&g.mat>=0&&w->mt[g.mat].kind==GEM){o=g.p+e*1e-3f;d=e;tn=5e-4f;b+=1;continue;}o=p-n*1e-3f;d=e;tn=5e-4f;continue;}
        if(kind==CRYS){ // a big crystal: mirrors, clouds and planes inside, and sunlight that finds its way through the thin parts
            const Mat&m=w->mt[h.mat];V n=h.ng;if(dot(n,wo)<0)n=n*-1.f;V p=h.p;float fs=m.bk>0?m.bk:1.f;V po=own(h.geom,p)*fs;V cr(.02f+noise(po*V(1.9f,.6f,1.9f))*.05f,noise(po*V(2.3f,.7f,2.1f)+V(7.f))*.04f,noise(po*V(1.7f,.5f,2.2f)+V(3.f))*.05f);{float gl=noise(V(po.x*.35f,po.y*7.f,po.z*.35f))+.6f*noise(V(po.x*.6f,po.y*19.f,po.z*.6f));cr=cr+V(0,gl*.05f*ss(140.f,20.f,h.t),0);}n=unit(n+cr);if(dot(n,wo)<.02f)n=unit(n+wo*(.03f-dot(n,wo)));
            float F=fres(dot(n,wo),.06f);V L=view(w,p+n*2e-3f,refl(d,n),1e-3f,R);V H=unit(V(s.sun)+wo);if(dot(n,V(s.sun))>0&&!blocked(w,p+n*2e-3f,V(s.sun),1e-3f,w->far_))L+=V(s.sunc)*(V(s.gain[0])*spot(p))*min(ggx(cl(dot(n,H)),.13f)*.16f,1.1f);
            V hue=h.col*V(m.col);float mxh=mx(hue)+1e-4f;hue=hue*(1/mxh);if(m.grp==2){float q=noise(p*.045f)*1.3f+noise(p*.17f+V(2.f))*.7f;hue=mix(V(.34f,.09f,.96f),V(.86f,.22f,.86f),ss(-.35f,.55f,q));}else hue=hue*hue;V ab=(V(1.02f)-vmin(hue,1.f))*(.34f*fs)+V(.03f*fs);V e;if(!refr(d,n,.65f,e))e=d;Hit g;float tm=7;MODE=0;if(trace(w,p-n*4e-3f,e,2e-3f,7.f,g))tm=g.t;
            V in(0.f);for(int k=0;k<3;k++){float tt=tm*(k+(k?u1:u2))/3;V z=p+e*tt;V zo=own(h.geom,z)*fs;float c1=fbm(zo*V(.55f,.22f,.55f),4),pl=1-min(fabsf(noise(zo*V(.5f,1.1f,.5f)+V(c1*2))*5.f),1.f);float q=.35f+.65f*ss(-.25f,.35f,c1)+2.2f*pl*pl*pl;
                // toward the sun from in here
                Hit g2;float ts=7;V le(0.f);if(trace(w,z,V(s.sun),2e-3f,7.f,g2))ts=g2.t;if(ts<6.9f){V zz=z+V(s.sun)*(ts+.01f);if(!blocked(w,zz,V(s.sun),4e-3f,w->far_))le=V(s.sunc)*(V(s.gain[0])*spot(z))*vexp(ab*(-ts))*.13f;}
                V am=(skyc(s,V(0,1,0))*.35f+h.E*.22f)*.9f;in+=(le+am)*vexp(ab*(-tt))*(q*.33f)*hue;}
            V c=in*.75f*(1-F)+L*F+V(m.em)*V(s.gain[max(m.grp,0)])*(glowk(p.y)*.35f)*hue*(.6f+.8f*ss(-.2f,.4f,fbm(po*V(.4f,.16f,.4f),3)));if(aux&&b==0){aux[0]=hue.x*.5f;aux[1]=hue.y*.5f;aux[2]=hue.z*.5f;aux[3]=n.x;aux[4]=n.y;aux[5]=n.z;}out+=T*c;break;}
        if(h.mat==-1-EYE&&0){}
        Surf S=stuff(w,h,wo);if(aux&&(b==0||aux[0]==.5f||aux[0]==.8f)){if(b){aux[0]=S.alb.x;aux[1]=S.alb.y;aux[2]=S.alb.z;}else{aux[0]=S.alb.x;aux[1]=S.alb.y;aux[2]=S.alb.z;aux[3]=S.n.x;aux[4]=S.n.y;aux[5]=S.n.z;}}
        if(b&&kind!=GEM&&h.p.y<.02f&&d0.y<0&&w->far_<100){float th=h.t;T=T*vexp(V(-1.9f,-.55f,-.62f)*min(th,1.5f));}
        V c=direct(w,S,h.p,h.ng,wo,R,u1,u2)+gather(w,S,h.p,h.ng,wo,u3,u4)+S.em;
        // shine from everything around, for smooth things
        if(kind==METAL){V n2=unit(S.n+onb(S.n,u4,u3)*(S.rough*S.rough*.9f));V rr=refl(d,n2);V g=dot(h.ng,wo)<0?h.ng*-1.f:h.ng;if(dot(rr,g)<=0)rr=rr-g*(2*dot(rr,g));V mc=S.alb*2.1f+V(.02f);c=c*.45f+vmin(view(w,h.p+g*4e-4f,rr,2e-4f,R),s.clampv)*mc;}
        else if(S.rough<(kind==CUBE?.32f:.42f)){float F=fres(dot(S.n,wo),S.spec)*(1-S.rough*1.3f);if(F>.01f){V n2=unit(S.n+onb(S.n,u4,u3)*(S.rough*S.rough*.8f));V r=refl(d,n2);V g=dot(h.ng,wo)<0?h.ng*-1.f:h.ng;if(dot(r,g)<=0)r=r-g*(2*dot(r,g));c+=vmin(view(w,h.p+g*4e-4f,r,2e-4f,R),s.clampv)*F;}}
        if(kind==EYE&&EYS.size()){const Eye*e=eyeat(h.p);V n=unit(h.p-V(e->c));float F=fres(dot(n,wo),.045f)*e->wet;c=c*(1-F*.8f)+vmin(view(w,h.p+n*6e-4f,refl(d,n),2e-4f,R),s.clampv)*F;if(CRISP<=0)c+=glints(w,h.p,d);}
        c=T*c;float m=mx(c),lim=s.clampv*3;if(m>lim)c=c*(lim/m);out+=c;break;}
    // the haze between here and there, with the sun falling through the gaps
    if(s.sig>0||MI.sig>0){float tm=min(t0,w->far_*.75f);if(tm>0){const int N=(MI.sig>0||MI.hn>0)?14:7;float j=R.f(),ds[16],as[16],bs[16],od=0,a=0,tot=0;for(int i=0;i<N;i++){float b=(i+1.f)/N;b=tm*b*b;ds[i]=mdens(s,o0+d0*(a+(b-a)*j))*(b-a);as[i]=a;bs[i]=b;a=b;}
        float Tr=1;float wt[16];for(int i=0;i<N;i++){float q=expf(-ds[i]);wt[i]=Tr*(1-q);tot+=wt[i];Tr*=q;}(void)od;V L=V(s.fogc)*V(s.gain[1]);out=out*Tr+L*(1-Tr);if(aux&&w->far_>100){for(int k=0;k<3;k++)aux[k]=aux[k]*Tr+.3f*(1-Tr);for(int k=3;k<6;k++)aux[k]*=Tr;}
        if(s.sunc[0]>0&&tot>1e-6f)for(int z=0;z<2;z++){float x=(z+R.f())*.5f*tot;int i=0;while(i<N-1&&x>wt[i]){x-=wt[i];i++;}float t=as[i]+(bs[i]-as[i])*R.f();V p=o0+d0*t;MODE=0;if(!blocked(w,p,s.sunr>.015f?unit(V(s.sun)+(onb(V(s.sun),R.f(),R.f())-V(s.sun)*.6f)*(s.sunr*1.4f)):V(s.sun),0.f,w->far_))out+=V(s.sunc)*(V(s.gain[0])*spot(p))*(.5f*tot*hg(dot(d0,V(s.sun)),s.g));}}
        if(nv){out=out*Tv+vo;if(aux){aux[0]=va.x+aux[0]*Tv;aux[1]=va.y+aux[1]*Tv;aux[2]=va.z+aux[2]*Tv;}nv=0;}
        for(int i=0;i<s.nl;i++){const Lamp&q=s.la[i];if(q.fog<=0)continue;V r=o0-V(q.p);float tc=-dot(r,d0),D=max(len(r+d0*tc),q.r);float a0=atanf(-tc/D),a1=atanf((tm-tc)/D);float I=(a1-a0)/D;out+=V(q.c)*(q.fog*I*.08f);}}
    if(nv){out=out*Tv+vo;if(aux){aux[0]=va.x+aux[0]*Tv;aux[1]=va.y+aux[1]*Tv;aux[2]=va.z+aux[2]*Tv;}}
    if(s.void_>0){float t=t0;V p=o0+d0*t;float k=ss(s.vr,s.vr*1.6f,len(p-V(s.vc)));out=out*(1-k*s.void_);}
    return out;}
struct Cam{float p[3],R[9];float tw;float lens,focus;float clipn;float ox,oy;};
static void par(World*w,int n,std::function<void(int)>f){std::atomic<int>c{0};vector<std::thread>th;for(int t=0;t<w->T;t++)th.emplace_back([&]{_mm_setcsr(_mm_getcsr()|0x8040);for(int i;(i=c++)<n;)f(i);});for(auto&t:th)t.join();}
extern "C"{
// work out how much light reaches every corner of the forest: sun, sky, and glowing things, after bouncing around
void wood_bake(World*w,int rays,int rounds){
    Set&s=w->s;int nev=s.nev;s.nev=0;prep(w);int nl=s.nl;s.nl=0;size_t n=w->nv;vector<uint8_t>two(n,0);vector<uint8_t>em(n,255);for(size_t f=0;f<w->nf;f++){const Mat&m=w->mt[w->fm[f]];for(int k=0;k<3;k++)if(m.trans>0||m.cut>0)two[w->F[f*3+k]]=1;}
    float gs[8][3];memcpy(gs,s.gain,sizeof gs);vector<float>D(n*3,0),A(n*9,0),B(n*9,0);V L(s.sun);V t=unit(cross(L,V(.3f,.2f,1))),b=cross(L,t);
    par(w,n/2048+1,[&](int c){MODE=1;for(size_t i=(size_t)c*2048;i<min(n,(size_t)(c+1)*2048);i++){V p(&w->P[i*3]),N(&w->N[i*3]);float q=0;Rng R;R.s=mixs(i*0x9E3779B97F4A7C15ull);R.n();float nl=dot(N,L);if(two[i])nl=fabsf(nl)*.8f+.1f;if(nl<=0)continue;V o=p+(dot(N,L)>0?N:N*-1.f)*1.5e-3f;for(int k=0;k<4;k++){float a=6.2831853f*R.f(),r=sqrtf(R.f())*.02f;MODE=2;if(!blocked(w,o,unit(L+t*(cosf(a)*r)+b*(sinf(a)*r)),1e-3f,w->far_))q+=.25f;}V e=V(s.sunc)*(q*nl*spot(p));memcpy(&D[i*3],&e,12);}MODE=0;});
    for(int it=0;it<rounds;it++){w->Ed.assign(n*9,0);for(size_t i=0;i<n;i++)for(int k=0;k<9;k++)w->Ed[i*9+k]=A[i*9+k]+(k<3?D[i*3+k]:0);
        par(w,n/1024+1,[&](int c){MODE=2;for(size_t i=(size_t)c*1024;i<min(n,(size_t)(c+1)*1024);i++){V p(&w->P[i*3]),N(&w->N[i*3]);Rng R;R.s=mixs((i+it*n)*0x9E3779B97F4A7C15ull+5);R.n();float j=R.f(),j2=R.f();V S(0.f),K(0.f),G(0.f);
            for(int k=0;k<rays;k++){float a=j+k*.754877f,b2=j2+k*.569840f;a-=floorf(a);b2-=floorf(b2);V N2=N;if(two[i]&&(k&1))N2=N*-1.f;V d=onb(N2,a,b2);Hit h;MODE=2;RTCRayHit r;ray(r,p+N2*1.5e-3f,d,1e-3f,w->far_);rtcIntersect1(w->top,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID){float gg[3]={s.gain[1][0],s.gain[1][1],s.gain[1][2]};V z=skyc(s,d);K+=V(z.x/max(gg[0],1e-6f),z.y/max(gg[1],1e-6f),z.z/max(gg[2],1e-6f));continue;}
                size_t f=(r.hit.geomID?w->nsolid:0)+r.hit.primID;const uint32_t*F=&w->F[f*3];const Mat&m=w->mt[w->fm[f]];float e[9],cc[3],uu[2];bary(w->Ed.data(),9,F,r.hit.u,r.hit.v,9,e);bary(w->C.data(),3,F,r.hit.u,r.hit.v,3,cc);bary(w->U.data(),2,F,r.hit.u,r.hit.v,2,uu);V al=V(cc)*V(m.col);if(m.map>=0){float q[4];w->tx[m.map].at(uu[0],uu[1],3,true,q);al=al*V(q);}if(m.kind==WATER||m.kind==DROP)al=V(.05f,.08f,.08f);S+=al*V(e);K+=al*V(e+3)*1.f;G+=al*V(e+6);if(m.grp>=0){V E(m.em);G+=(m.kind==VEIN||m.kind==GEM?E:E*al)*3.1416f;}}
            float q=1.f/rays;float*o=&B[i*9];V x=S*q,y=K*q,z=G*q;(void)0;memcpy(o,&x,12);y=y;memcpy(o+3,&y,12);memcpy(o+6,&z,12);}MODE=0;});
        // S and G are already irradiance (albedo x E / pi x pi); the sky part needs its pi
        for(size_t i=0;i<n*9;i++)A[i]=B[i];}
    for(size_t i=0;i<n;i++)for(int k=0;k<9;k++){w->Ed[i*9+k]=A[i*9+k]+(k<3?D[i*3+k]:0);}
    s.nev=nev;s.nl=nl;memcpy(s.gain,gs,sizeof gs);}
void wood_getE(World*w,float*o){memcpy(o,w->Ed.data(),w->Ed.size()*4);}void wood_putE(World*w,const float*o){memcpy(w->Ed.data(),o,w->Ed.size()*4);}
// the same for one size of blocks, in a world made only of them
void wood_bakecubes(World*w,int level,int rays,int rounds){
    Cubes*C=0;for(Cubes*q:w->cu)if(q->id==8+level)C=q;if(!C)return;Set&s=w->s;Set keep=s;int nl=s.nl;s.nl=0;s.nev=1;s.ev[0]=Ev{{0,0,0},1e6f,0,level,0,0};prep(w);size_t n=C->n;vector<float>D(n*18,0),A(n*54,0),B(n*54,0);V L(s.sun);V t=unit(cross(L,V(.3f,.2f,1))),b=cross(L,t);static const V NN[6]={V(-1,0,0),V(1,0,0),V(0,-1,0),V(0,1,0),V(0,0,-1),V(0,0,1)};float h=C->s*.5f;
    par(w,n/512+1,[&](int c){MODE=0;for(size_t i=(size_t)c*512;i<min(n,(size_t)(c+1)*512);i++)for(int f=0;f<6;f++){V N=NN[f];float nl=dot(N,L);if(nl<=0)continue;V p=V(&C->c[i*10])+N*(h*1.004f);V u=fabsf(N.y)>.5f?V(1,0,0):V(0,1,0),v=cross(N,u);Rng R;R.s=mixs((i*6+f)*0x9E3779B97F4A7C15ull);R.n();float q=0;for(int k=0;k<4;k++){V o=p+u*((k&1?.5f:-.5f)*h)+v*((k&2?.5f:-.5f)*h);MODE=0;if(!blocked(w,o,L,1e-4f,w->far_))q+=.25f;}V e=V(s.sunc)*(q*nl);memcpy(&D[i*18+f*3],&e,12);}MODE=0;});
    for(int it=0;it<rounds;it++){for(size_t i=0;i<n*6;i++)for(int k=0;k<9;k++)C->E[i*9+k]=A[i*9+k]+(k<3?D[i*3+k]:0);
        par(w,n/256+1,[&](int c){MODE=0;for(size_t i=(size_t)c*256;i<min(n,(size_t)(c+1)*256);i++)for(int f=0;f<6;f++){V N=NN[f];V u=fabsf(N.y)>.5f?V(1,0,0):V(0,1,0),v=cross(N,u);Rng R;R.s=mixs((i*6+f+it*n*6)*0x9E3779B97F4A7C15ull+7);R.n();V S(0.f),K(0.f),G(0.f);float j=R.f(),j2=R.f();for(int k=0;k<rays;k++){float a=j+k*.754877f,b2=j2+k*.569840f;a-=floorf(a);b2-=floorf(b2);V o=V(&C->c[i*10])+N*(h*1.004f)+u*((R.f()*2-1)*h*.95f)+v*((R.f()*2-1)*h*.95f);V d=onb(N,a,b2);MODE=0;RTCRayHit r;ray(r,o,d,1e-4f,w->far_);rtcIntersect1(w->top,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID){float g0[3]={max(s.gain[1][0],1e-6f),max(s.gain[1][1],1e-6f),max(s.gain[1][2],1e-6f)};V z=skyc(s,d);K+=z/V(g0);continue;}if(r.hit.geomID<8){continue;}size_t q=C->face[r.hit.primID]/6;int g=C->face[r.hit.primID]%6;const float*e=&C->E[q*54+g*9];V al(&C->c[q*10+3]);S+=al*V(e);K+=al*V(e+3);G+=al*V(e+6)+V(&C->c[q*10+6])*3.1416f;}
            float q=1.f/rays;float*o=&B[i*54+f*9];S=S*q;K=K*q;G=G*q;memcpy(o,&S,12);memcpy(o+3,&K,12);memcpy(o+6,&G,12);}MODE=0;});A=B;}
    for(size_t i=0;i<n*6;i++)for(int k=0;k<9;k++)C->E[i*9+k]=A[i*9+k]+(k<3?D[i*3+k]:0);s=keep;}
void wood_getcE(World*w,int L,float*o){for(Cubes*q:w->cu)if(q->id==8+L)memcpy(o,q->E.data(),q->E.size()*4);}void wood_putcE(World*w,int L,const float*o){for(Cubes*q:w->cu)if(q->id==8+L)memcpy(q->E.data(),o,q->E.size()*4);}
// col: h*w*3, aux: h*w*7 (colour, direction, distance)
void wood_render(World*w,const float*cam,int W,int H,int spp,uint32_t seed,float*col,float*aux){
    const Cam&c=*(const Cam*)cam;V o(c.p),X(c.R),Y(c.R+3),Z(c.R+6);LODK=2*c.tw/W;prep(w);
    par(w,H,[&](int y){for(int x=0;x<W;x++){Rng R;R.s=mixs((uint64_t)(y*W+x)*0x9E3779B97F4A7C15ull+seed*0xD1B54A32D192ED03ull);R.n();R.n();V s(0.f);float A[7]={0,0,0,0,0,0,0},dm=1e9;float b[8];for(float&q:b)q=R.f();
        for(int k=0;k<spp;k++){auto j=[&](int i,float a){float v=b[i]+k*a;return v-floorf(v);};float px=(2*(x+j(0,.754877f))/W-1)*c.tw+c.ox,py=(1-2*(y+j(1,.569840f))/H)*c.tw*H/W+c.oy;V d=Z+X*px+Y*py;V oo=o;if(c.lens>0){float a=6.2831853f*j(2,.618034f),r=sqrtf(j(3,.414214f))*c.lens;V f=o+d*c.focus;oo=o+X*(cosf(a)*r)+Y*(sinf(a)*r);d=f-oo;}d=unit(d);float q[7]={0,0,0,0,0,0,1e4f};PX=(x+j(0,.754877f))/W;PY=(y+j(1,.569840f))/H;V g=path(w,oo,d,R,q,j(4,.754877f),j(5,.569840f),j(6,.754877f),j(7,.569840f),c.clipn);if(g.x==g.x&&g.y==g.y&&g.z==g.z)s+=g;for(int i=0;i<6;i++)A[i]+=q[i];dm=min(dm,q[6]);}
        float*C=col+3*((size_t)y*W+x),*B=aux+7*((size_t)y*W+x);float k=1.f/spp;C[0]=s.x*k;C[1]=s.y*k;C[2]=s.z*k;for(int i=0;i<6;i++)B[i]=A[i]*k;B[6]=dm;}});}
// light worked out on a small picture, put onto a big one: every big dot looks into the forest twice for its own colour and edge, and takes its light from small dots that saw the same thing
void wood_sharpen(World*w,const float*cam,const float*lc,const float*la,int lw,int lh,const float*soft,int W,int H,int look,float*out){
    const Cam&c=*(const Cam*)cam;V o(c.p),X(c.R),Y(c.R+3),Z(c.R+6);LODK=2*c.tw/W;const Set&s=w->s;float fx=W*.5f/c.tw;V fogL=V(s.fogc)*V(s.gain[1]);
    par(w,H,[&](int y){for(int x=0;x<W;x++){const float*S0=soft+3*((size_t)y*W+x);V sum(0.f);for(int q=0;q<look;q++){float jx=look==1?.5f:(q&1?.75f:.25f),jy=look==1?.5f:look==2?(q?.25f:.75f):((q+.5f)/look);float px=(2*(x+jx)/W-1)*c.tw+c.ox,py=(1-2*(y+jy)/H)*c.tw*H/W+c.oy;V d=unit(Z+X*px+Y*py);Hit h;MODE=0;bool ok=trace(w,o,d,c.clipn,w->far_*2,h);float Tv=1,tv=0,z1=0;V va(0.f);for(int e=0;e<14&&ok&&h.mat>=0&&w->mt[h.mat].kind==SHEER;e++){const Mat&m=w->mt[h.mat];h.t+=tv;Surf F=stuff(w,h,d*-1.f);float q4[4];w->tx[m.map].at(h.u,h.v,log2f(max(h.t*LODK*h.uvd*w->tx[m.map].w,1e-6f)),true,q4);float a=cl(q4[3]*m.bk);a=1-powf(1-a,1/max(fabsf(dot(h.ng,d)),.35f));va+=F.alb*(Tv*a);Tv*=1-a;tv=h.t;if(!z1)z1=h.t;ok=trace(w,h.p,d,3e-4f,w->far_*2,h);}if(ok)h.t+=tv;
            float z=ok?h.t:1e4f;V n(0.f),al(1.f);bool plain=ok;if(ZOUT){float*zo=ZOUT+3*((size_t)y*W+x);if(q==0){zo[0]=z;zo[1]=0;zo[2]=0;}else zo[0]=min(zo[0],z);if(ok)zo[1]+=1.f/look;if(ok&&h.geom>=2&&h.geom<7)zo[2]=h.geom-1;}if(!ok&&(PLATE.w||ENV.w)){V bg=PLATE.w?plateat((x+jx)/W,(y+jy)/H):envat(d,true);float tm=PLATE.w?0.f:airend(o,d,w->far_);if(tm>0){float od=mdepth(s,o,d,tm,14,.5f);float Tr=expf(-od);float u=(x+jx)*lw/W-.5f,v=(y+jy)*lh/H-.5f;int x0=(int)floorf(u+.5f),y0=(int)floorf(v+.5f);V C(0.f);float wt=0;for(int k=-1;k<2;k++)for(int j=-1;j<2;j++){int a=x0+j,e=y0+k;if(a<0||e<0||a>=lw||e>=lh)continue;size_t i=(size_t)e*lw+a;if(la[7*i+6]<9e3f)continue;V dd=unit(Z+X*((2*(a+.5f)/lw-1)*c.tw+c.ox)+Y*((1-2*(e+.5f)/lh)*c.tw*H/W+c.oy));float f=(u-a)*(u-a)+(v-e)*(v-e),g=expf(-f*1.05f);C+=(V(lc+3*i)-envat(dd,true)*Tr)*g;wt+=g;}/* sky shut in by twigs: no small dot beside it saw the sky, so look further out for the light in the mist; none there either: the soft picture */if(wt<=1e-3f){C=V(0.f);wt=0;for(int k=-4;k<=4;k++)for(int j=-4;j<=4;j++){int a=x0+j,e=y0+k;if(a<0||e<0||a>=lw||e>=lh)continue;size_t i=(size_t)e*lw+a;if(la[7*i+6]<9e3f)continue;V dd=unit(Z+X*((2*(a+.5f)/lw-1)*c.tw+c.ox)+Y*((1-2*(e+.5f)/lh)*c.tw*H/W+c.oy));float f=(u-a)*(u-a)+(v-e)*(v-e),g=expf(-f*.25f);C+=(V(lc+3*i)-envat(dd,true)*Tr)*g;wt+=g;}}if(wt>1e-3f)bg=bg*Tr+C*(1/wt);else bg=bg*Tr+V(S0)*(1-Tr);bg=V(max(bg.x,0.f),max(bg.y,0.f),max(bg.z,0.f));}float bb=c.lens>0?c.lens/c.focus*fx:0.f,kb=PLATE.w?0.f:ss(1.0f,3.2f,bb);sum+=bg*(1-kb)+V(S0)*kb;continue;}
            if(ok){int kind=h.mat<0?-1-h.mat:w->mt[h.mat].kind;if(kind==WATER||kind==DROP||kind==GEM||kind==SILK||kind==CRYS){plain=false;n=kind==CRYS?h.ng:h.n;if(dot(n,d)>0)n=n*-1.f;}else{Surf F=stuff(w,h,d*-1.f);al=F.alb;n=F.n;}}
            float TrS=1;if(plain&&w->far_>100){TrS=(MI.sig>0||MI.hn>0)?expf(-mdepth(s,o,d,z,5,.5f)):expf(-s.sig*z);al=al*TrS+V(.3f*(1-TrS));}
            if(Tv<1){al=va+al*Tv;plain=true;}
            float vz=(Tv<.6f?z1:z)*dot(d,Z),b=c.lens>0?c.lens*fabsf(1/vz-1/c.focus)*fx:0.f,ks=ss(1.0f,3.2f,b);if(ks>=1){sum+=V(S0);if(CRISP>0&&ok&&h.mat==-1-EYE&&EYS.size())sum+=glints(w,h.p,d);continue;}
            float u=(x+jx)*lw/W-.5f,v=(y+jy)*lh/H-.5f;int x0=(int)floorf(u),y0=(int)floorf(v);V C(0.f),Aa(0.f);float wt=0,best=1e9;const float*B=0,*BA=0;
            for(int k=-1;k<3;k++)for(int j=-1;j<3;j++){int a=x0+j,e=y0+k;if(a<0||e<0||a>=lw||e>=lh)continue;size_t i=(size_t)e*lw+a;const float*A=la+7*i,*L=lc+3*i;float dz=fabsf(A[6]-z)/(.010f*z+.004f);if(z>9e3f&&A[6]>9e3f)dz=0;float f=(u-a)*(u-a)+(v-e)*(v-e),nl=sqrtf(A[3]*A[3]+A[4]*A[4]+A[5]*A[5])+1e-6f,nn=ok?max(0.f,(A[3]*n.x+A[4]*n.y+A[5]*n.z)/nl):1.f,da=plain?fabsf(A[0]-al.x)+fabsf(A[1]-al.y)+fabsf(A[2]-al.z):0.f;float g=expf(-f*1.05f-min(dz*dz,30.f)-da*2.5f)*(.06f+nn*nn*nn);C+=V(L)*g;Aa+=V(A)*g;wt+=g;float m=dz+f*.12f+da;if(m<best){best=m;B=L;BA=A;}}
            if(wt<2e-4f){if(!B){sum+=V(S0);continue;}C=V(B);Aa=V(BA);wt=1;}C=C*(1/wt);Aa=Aa*(1/wt);
            if(plain){auto r1=[&](float a,float b2){return min(max((a+.03f)/(b2+.03f),.45f),2.2f);};C=C*V(r1(al.x,Aa.x),r1(al.y,Aa.y),r1(al.z,Aa.z));}
            sum+=C*(1-ks)+V(S0)*ks;if(CRISP>0&&ok&&h.mat==-1-EYE&&EYS.size())sum+=glints(w,h.p,d);}
        float*O=out+3*((size_t)y*W+x);O[0]=sum.x/look;O[1]=sum.y/look;O[2]=sum.z/look;}});}
void wood_env(int W,int H,const float*c,float e0,float e1,float k,float kr){ENV.w=c?W:0;ENV.h=H;ENV.e0=e0;ENV.e1=e1;ENV.k=k;ENV.kr=kr;if(c)ENV.c.assign(c,c+(size_t)W*H*3);}
void wood_env2(int W,int H,const float*c,float a0,float a1,float e0,float e1){EN2.w=c?W:0;EN2.h=H;EN2.a0=a0;EN2.a1=a1;EN2.e0=e0;EN2.e1=e1;if(c)EN2.c.assign(c,c+(size_t)W*H*3);else EN2.c.clear();}
void wood_envk(float k,float kr){ENV.k=k;ENV.kr=kr;}
void wood_spot(int on,const float*p,const float*d,float r,float soft,float base){SP.on=on;if(on){memcpy(SP.p,p,12);memcpy(SP.d,d,12);}SP.r=r;SP.soft=soft;SP.base=base;}
void wood_sunface(int on,const float*d,const float*c,float cs,float halo){SG.on=on;if(on){memcpy(SG.d,d,12);memcpy(SG.c,c,12);}SG.cs=cs;SG.halo=halo;}
void wood_plate(int W,int H,const float*c,float k){PLATE.w=c?W:0;PLATE.h=H;PLATE.k=k;if(c)PLATE.c.assign(c,c+(size_t)W*H*3);}
void wood_front(int on,float y,float w,float dark,float light){GF.on=on;GF.y=y;GF.w=w;GF.dark=dark;GF.light=light;}
void wood_mist(float sig,float y,float h,float n,float s,float t,float wob,float hn,float hs_){MI.sig=sig;MI.y=y;MI.h=h;MI.n=n;MI.s=s;MI.t=t;MI.wob=wob;MI.hn=hn;MI.hs=hs_;}
void wood_own(int k,const float*M){OBJon[k]=M!=0;if(M)memcpy(OBJ[k],M,48);}
void wood_zout(float*z){ZOUT=z;}
// how much of the sun a place sees. q: place; out 0..1 (n places, k rays)
void wood_sunsees(World*w,int n,const float*q,const float*dir,float*out){MODE=1;V L(dir);par(w,n/256+1,[&](int c){for(int i=c*256;i<min(n,(c+1)*256);i++)out[i]=blocked(w,V(q+3*i),L,.05f,w->far_)?0.f:1.f;});MODE=0;}
// movement smear: every dot is spread along the way it moved while the shutter was open. col,z(3): full picture; ca, cb: camera when the shutter opens and shuts; mv: 5 things x 12 numbers (how each moving thing itself moved: 3x4, world after = M * world before), n taps
void wood_smear(int W,int H,const float*col,const float*z3,const float*ca,const float*cb,const float*mv,int taps,float*out,int T){
    const Cam&A=*(const Cam*)ca,&B=*(const Cam*)cb;vector<float>vel((size_t)W*H*2);V Ax(A.R),Ay(A.R+3),Az(A.R+6),Bx(B.R),By(B.R+3),Bz(B.R+6);float f=W*.5f/B.tw;
    std::atomic<int>c1{0};vector<std::thread>th;for(int t=0;t<T;t++)th.emplace_back([&]{for(int y;(y=c1++)<H;)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;float px=(2*(x+.5f)/W-1)*A.tw+A.ox,py=(1-2*(y+.5f)/H)*A.tw*H/W+A.oy;V d=unit(Az+Ax*px+Ay*py);float z=min(z3[3*i],1e4f);V p=V(A.p)+d*z;int id=(int)(z3[3*i+2]+.5f);if(id>0&&id<6&&mv){const float*M=mv+12*(id-1);p=V(M[0]*p.x+M[1]*p.y+M[2]*p.z+M[3],M[4]*p.x+M[5]*p.y+M[6]*p.z+M[7],M[8]*p.x+M[9]*p.y+M[10]*p.z+M[11]);}V q=p-V(B.p);float qz=dot(q,Bz);float vx=0,vy=0;if(qz>.05f){float X_=(dot(q,Bx)/qz-B.ox)/B.tw,Y_=(dot(q,By)/qz-B.oy)/B.tw*W/H;vx=(X_+1)*.5f*W-(x+.5f);vy=(1-Y_)*.5f*H-(y+.5f);}float l=sqrtf(vx*vx+vy*vy),mxl=W*.09f;if(l>mxl){vx*=mxl/l;vy*=mxl/l;}vel[2*i]=vx;vel[2*i+1]=vy;}});for(auto&t:th)t.join();th.clear();
    const int K=max(8,W/96);int tw=(W+K-1)/K,thh=(H+K-1)/K;vector<float>tm((size_t)tw*thh*2,0),tn((size_t)tw*thh*2,0);for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x,j=(size_t)(y/K)*tw+x/K;float a=vel[2*i]*vel[2*i]+vel[2*i+1]*vel[2*i+1],b=tm[2*j]*tm[2*j]+tm[2*j+1]*tm[2*j+1];if(a>b){tm[2*j]=vel[2*i];tm[2*j+1]=vel[2*i+1];}}
    for(int y=0;y<thh;y++)for(int x=0;x<tw;x++){float best=-1;size_t j=(size_t)y*tw+x;for(int k=-6;k<=6;k++)for(int l=-6;l<=6;l++){int a=x+l,b=y+k;if(a<0||b<0||a>=tw||b>=thh)continue;size_t i=(size_t)b*tw+a;float v=tm[2*i]*tm[2*i]+tm[2*i+1]*tm[2*i+1];float s_=sqrtf(v);if((max(abs(l),abs(k))-1)*K>s_*.55f)continue;if(v>best){best=v;tn[2*j]=tm[2*i];tn[2*j+1]=tm[2*i+1];}}}
    c1=0;for(int t=0;t<T;t++)th.emplace_back([&]{for(int y;(y=c1++)<H;)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;uint32_t hh=hs(x,y,5);float jx=((hh&255)/255.f-.5f)*K*.9f,jy=((hh>>8&255)/255.f-.5f)*K*.9f;int tx=min(max((int)((x+jx)/K),0),tw-1),ty=min(max((int)((y+jy)/K),0),thh-1);size_t j=(size_t)ty*tw+tx;float nx=tn[2*j],ny=tn[2*j+1],nl=sqrtf(nx*nx+ny*ny);if(nl<.75f){memcpy(out+3*i,col+3*i,12);continue;}
        float zp=z3[3*i],vp=sqrtf(vel[2*i]*vel[2*i]+vel[2*i+1]*vel[2*i+1]);float j0=((hh>>16&1023)/1023.f);float w0=1/max(vp,.6f);V S=V(col+3*i)*w0;float wt=w0;
        for(int k=0;k<taps;k++){float t=(k+j0)/taps-.5f;bool own=(k&1);float ux=own?vel[2*i]:nx,uy=own?vel[2*i+1]:ny;float dx=ux*t,dy=uy*t;int a=(int)floorf(x+dx+.5f),b=(int)floorf(y+dy+.5f);if(a<0||b<0||a>=W||b>=H)continue;size_t q=(size_t)b*W+a;float ds=sqrtf(dx*dx+dy*dy),zq=z3[3*q],vq=sqrtf(vel[2*q]*vel[2*q]+vel[2*q+1]*vel[2*q+1]);float fr=cl(1-(zq-zp)/(.03f*zp+.02f)),bk=cl(1-(zp-zq)/(.03f*zp+.02f));/* fr: the other is in front or level */
            auto cone=[](float d,float v){return cl(1-d/max(v*.5f,.5f));};auto cyl=[](float d,float v){return 1-ss(.95f*v*.5f,1.05f*v*.5f+.5f,d);};float g=fr*cone(ds,vq)+bk*cone(ds,vp)+cyl(ds,vq)*cyl(ds,vp)*2;g/=max(max(nl,vp),1.f);S+=V(col+3*q)*g;wt+=g;}
        V o=S*(1/wt);memcpy(out+3*i,&o,12);}});for(auto&t:th)t.join();}
void wood_clean(World*w,int W,int H,float*col,float*aux,int quality){
    if(!w->od){w->od=oidnNewDevice(OIDN_DEVICE_TYPE_CPU);oidnSetDeviceInt(w->od,"numThreads",w->T);oidnSetDeviceBool(w->od,"setAffinity",false);oidnCommitDevice(w->od);}
    OIDNFilter f=oidnNewFilter(w->od,"RT");size_t n=(size_t)W*H;OIDNBuffer c=oidnNewBuffer(w->od,n*12),a=oidnNewBuffer(w->od,n*28);memcpy(oidnGetBufferData(c),col,n*12);memcpy(oidnGetBufferData(a),aux,n*28);oidnSetFilterImage(f,"color",c,OIDN_FORMAT_FLOAT3,W,H,0,0,0);oidnSetFilterImage(f,"albedo",a,OIDN_FORMAT_FLOAT3,W,H,0,28,0);oidnSetFilterImage(f,"normal",a,OIDN_FORMAT_FLOAT3,W,H,12,28,0);oidnSetFilterImage(f,"output",c,OIDN_FORMAT_FLOAT3,W,H,0,0,0);oidnSetFilterBool(f,"hdr",true);oidnSetFilterInt(f,"quality",quality==2?OIDN_QUALITY_HIGH:quality==1?OIDN_QUALITY_BALANCED:OIDN_QUALITY_FAST);oidnCommitFilter(f);oidnExecuteFilter(f);const char*e;if(oidnGetDeviceError(w->od,&e)!=OIDN_ERROR_NONE)fprintf(stderr,"cleaner: %s\n",e);memcpy(col,oidnGetBufferData(c),n*12);oidnReleaseBuffer(c);oidnReleaseBuffer(a);oidnReleaseFilter(f);}
// can these two points see each other in the world as it is crushed now?  q: from, to.  out: how far the look gets, 0..1
void wood_sees(World*w,int n,const float*q,float*out){prep(w);for(int i=0;i<n;i++){V a(q+6*i),b(q+6*i+3);float L=len(b-a);Hit h;MODE=0;out[i]=trace(w,a,(b-a)/L,0,L*.985f,h)?h.t/L:1.f;}}
// feel for the surface: from o along d.  out: place, direction, distance (or -1), material
void wood_probe(World*w,int n,const float*q,float*out){int k=w->s.nev;w->s.nev=0;if(!w->real)prep(w);MODE=2;for(int i=0;i<n;i++){Hit h;const float*r=q+6*i;float*o=out+8*i;MODE=2;if(trace(w,V(r),unit(V(r+3)),0,1e3f,h)){o[0]=h.p.x;o[1]=h.p.y;o[2]=h.p.z;V m=h.n;if(dot(m,V(r+3))>0)m=m*-1.f;o[3]=m.x;o[4]=m.y;o[5]=m.z;o[6]=h.t;o[7]=h.mat;}else o[6]=-1;}MODE=0;w->s.nev=k;}
// cut the forest into blocks of size h inside a box. returns how many; ask again with out!=0 to get them (x y z r g b er eg eb rough)
int wood_voxels(World*w,float h,const float*lo,const float*hi,float keep,float*out,int cap){
    struct Cell{float a,r,g,b,e[3],ro;};int nx=(int)ceilf((hi[0]-lo[0])/h)+1,ny=(int)ceilf((hi[1]-lo[1])/h)+1,nz=(int)ceilf((hi[2]-lo[2])/h)+1;int ox=(int)floorf(lo[0]/h),oy=(int)floorf(lo[1]/h),oz=(int)floorf(lo[2]/h);vector<int>ix((size_t)nx*ny*nz,-1);vector<Cell>ce;Rng R;R.s=99;R.n();
    for(size_t f=0;f<w->nf;f++){const uint32_t*F=&w->F[f*3];const Mat&m=w->mt[w->fm[f]];if(m.kind==DROP||m.kind==SILK)continue;V a(&w->P[(size_t)F[0]*3]),b(&w->P[(size_t)F[1]*3]),c(&w->P[(size_t)F[2]*3]);if(max(a.x,max(b.x,c.x))<lo[0]||min(a.x,min(b.x,c.x))>hi[0]||max(a.z,max(b.z,c.z))<lo[2]||min(a.z,min(b.z,c.z))>hi[2]||min(a.y,min(b.y,c.y))>hi[1]||max(a.y,max(b.y,c.y))<lo[1])continue;float A=.5f*len(cross(b-a,c-a));int n=min(max(1,(int)(A/(h*h)*7+R.f())),60000);
        for(int k=0;k<n;k++){float u=R.f(),v=R.f();if(u+v>1){u=1-u;v=1-v;}V p=a*(1-u-v)+b*u+c*v;int i=(int)floorf(p.x/h)-ox,j=(int)floorf(p.y/h)-oy,l=(int)floorf(p.z/h)-oz;if(i<0||j<0||l<0||i>=nx||j>=ny||l>=nz)continue;float uv[2],cc[3];bary(w->U.data(),2,F,u,v,2,uv);bary(w->C.data(),3,F,u,v,3,cc);V al=V(cc)*V(m.col);if(m.map>=0){if(m.cut>0&&w->tx[m.map].alpha(uv[0],uv[1])<m.cut)continue;float q[4];w->tx[m.map].at(uv[0],uv[1],2,true,q);al=al*V(q);}V e(0.f);float ro=.55f;if(m.kind==GEM){al=V(.42f,.17f,.62f)*(.7f+.6f*cc[0]);e=V(m.em)*1.1f;ro=.12f;}if(m.kind==WATER){al=V(.05f,.20f,.22f);ro=.10f;}if(m.kind==VEIN)e=V(m.em)*.7f;if(m.kind==GILL)e=V(m.em)*al*.5f;if(m.kind==CAP)ro=.2f;
            size_t q=((size_t)j*nz+l)*nx+i;if(ix[q]<0){ix[q]=ce.size();ce.push_back({0,0,0,0,{0,0,0},0});}Cell&C=ce[ix[q]];float ar=A/n*(m.kind==VEIN||m.kind==CAP?3.f:m.kind==GILL?.35f:1.f);if(m.kind==WATER)ar*=4;C.a+=ar;C.r+=al.x*ar;C.g+=al.y*ar;C.b+=al.z*ar;C.e[0]+=e.x*ar;C.e[1]+=e.y*ar;C.e[2]+=e.z*ar;C.ro+=ro*ar;}}
    int n=0;for(int j=0;j<ny;j++)for(int l=0;l<nz;l++)for(int i=0;i<nx;i++){int q=ix[((size_t)j*nz+l)*nx+i];if(q<0)continue;const Cell&C=ce[q];if(C.a<keep*h*h)continue;if(out&&n<cap){float*o=out+(size_t)n*10,k=1/C.a;o[0]=(i+ox+.5f)*h;o[1]=(j+oy+.5f)*h;o[2]=(l+oz+.5f)*h;o[3]=C.r*k;o[4]=C.g*k;o[5]=C.b*k;o[6]=C.e[0]*k;o[7]=C.e[1]*k;o[8]=C.e[2]*k;o[9]=C.ro*k;}n++;}
    return n;}
void wood_eyes(int n,const float*r,int m,const float*g,float crisp){EYS.assign((const Eye*)r,(const Eye*)r+n);GLI.assign((const Glint*)g,(const Glint*)g+m);CRISP=crisp;}
}
