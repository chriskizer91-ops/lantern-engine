// the moonlit camera: a village at night by its own lamps. One moon, up to 96 lamps, mist, wet stone, cloth, skin, hair, ghosts.
// rays through embree, grain removed by open image denoise (both free, Apache 2.0). Grown out of ../terror/engine/wood.cpp.
#include <embree4/rtcore.h>
#include <OpenImageDenoise/oidn.h>
#include <cmath>
#include <vector>
#include <cstring>
#include <algorithm>
#include <thread>
#include <atomic>
#include <cstdint>
#include <functional>
using std::min;using std::max;using std::vector;
struct V{float x,y,z;V(){}V(float a,float b,float c):x(a),y(b),z(c){}explicit V(float a):x(a),y(a),z(a){}explicit V(const float*p):x(p[0]),y(p[1]),z(p[2]){}};
#define OP(o) static inline V operator o(V a,V b){return V(a.x o b.x,a.y o b.y,a.z o b.z);} static inline V operator o(V a,float k){return V(a.x o k,a.y o k,a.z o k);}
OP(+)OP(-)OP(*)OP(/)
static inline V&operator+=(V&a,V b){a=a+b;return a;}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(V a){return sqrtf(dot(a,a));}
static inline V unit(V a){return a*(1.f/(len(a)+1e-20f));}
static inline V mix(V a,V b,float k){return a*(1-k)+b*k;}static inline float mix(float a,float b,float k){return a*(1-k)+b*k;}
static inline float cl(float x){return min(max(x,0.f),1.f);}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float mx(V a){return max(a.x,max(a.y,a.z));}static inline float lum(V a){return .25f*a.x+.6f*a.y+.15f*a.z;}
static inline uint32_t hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=0x7feb352du;return h^(h>>15);}
static inline float h01(int x,int y,int z){return (hs(x,y,z)&0xffff)*(1/65535.f);}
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
static inline float hg(float c,float g){float q=1+g*g-2*g*c;return (1-g*g)/(12.566f*q*sqrtf(q));}
static inline V refl(V d,V n){return d-n*(2*dot(d,n));}
static inline float fres(float c,float f0){return f0+(1-f0)*powf(1-cl(c),5);}

// ---------------------------------------------------------------- pictures on surfaces
static float LIN[256];
struct Tex{int w,h,n;bool wrap;vector<vector<uint8_t>>m;
    void make(int W,int H,const uint8_t*p,bool wr){w=W;h=H;wrap=wr;m.clear();m.emplace_back(p,p+(size_t)W*H*4);int a=W,b=H;while(a>4&&b>4){const vector<uint8_t>&s=m.back();int c=a/2,d=b/2;vector<uint8_t>o((size_t)c*d*4);for(int y=0;y<d;y++)for(int x=0;x<c;x++)for(int k=0;k<4;k++)o[((size_t)y*c+x)*4+k]=(s[((size_t)(2*y)*a+2*x)*4+k]+s[((size_t)(2*y)*a+2*x+1)*4+k]+s[((size_t)(2*y+1)*a+2*x)*4+k]+s[((size_t)(2*y+1)*a+2*x+1)*4+k]+2)/4;m.push_back(std::move(o));a=c;b=d;}n=m.size();}
    void one(int L,float u,float v,bool lin,float*o)const{int W=w,H=h;for(int i=0;i<L;i++){W/=2;H/=2;}if(wrap){u-=floorf(u);v-=floorf(v);}else{u=cl(u);v=cl(v);}u=u*W-.5f;v=v*H-.5f;int x=(int)floorf(u),y=(int)floorf(v);float a=u-x,b=v-y;int x0,x1,y0,y1;if(wrap){x0=(x+W)%W;x1=(x+1)%W;y0=(y+H)%H;y1=(y+1)%H;}else{x0=max(x,0);x1=min(x+1,W-1);y0=max(y,0);y1=min(y+1,H-1);}
        const uint8_t*d=m[L].data();const uint8_t*p=d+4*((size_t)y0*W+x0),*q=d+4*((size_t)y0*W+x1),*r=d+4*((size_t)y1*W+x0),*s=d+4*((size_t)y1*W+x1);float A=(1-a)*(1-b),B=a*(1-b),C=(1-a)*b,D=a*b;
        if(lin)for(int k=0;k<3;k++)o[k]=LIN[p[k]]*A+LIN[q[k]]*B+LIN[r[k]]*C+LIN[s[k]]*D;else for(int k=0;k<3;k++)o[k]=(p[k]*A+q[k]*B+r[k]*C+s[k]*D)*(1/255.f);o[3]=(p[3]*A+q[3]*B+r[3]*C+s[3]*D)*(1/255.f);}
    void at(float u,float v,float lod,bool lin,float*o)const{lod=min(max(lod,0.f),n-1.001f);int L=(int)lod;float f=lod-L;one(L,u,v,lin,o);if(f>.02f){float q[4];one(L+1,u,v,lin,q);for(int k=0;k<4;k++)o[k]+=(q[k]-o[k])*f;}}
    float alpha(float u,float v)const{if(wrap){u-=floorf(u);v-=floorf(v);}int x=min(max((int)(u*w),0),w-1),y=min(max((int)(v*h),0),h-1);return m[0][4*((size_t)y*w+x)+3]*(1/255.f);}};
enum{PLAIN,LEAF,METAL,IO,GHOST,GLASS,WATER,GLOW,SKIN,HAIR,CLOTH};
// nrm: a second picture with (tilt x, tilt y, roughness, glow). self: how much of the painted light in the colour picture stays on by itself
struct Mat{int kind,map,nrm,flags;float cut;float col[3];float em[3];float rough,spec,trans,bump,self,grain,gscale;};
struct Lamp{float p[3];float r;float c[3];float fog;};
struct Set{float sun[3];float sunr;float sunc[3];float time;float sky[3];float skyglow;float gnd[3];float g;float fogc[3];float sig;float fogh;float fogy;float mist;float clampv;float bounce;float lodk;float moonsize;float cloud;float stars;float far_;float gain;float emg;int nl;int pad;float wind[2];Lamp la[96];};
struct Mesh{RTCScene sc=0;RTCGeometry g=0;vector<float>P,N,U,C,A,R;vector<uint32_t>F;vector<uint16_t>fm;vector<float>fuv;bool cut=false;bool dyn=false;};   // C: colour+openness. A: four numbers for her paint. R: where it was before it was posed
struct Inst{int mesh;float X[12];float tint[4];RTCGeometry g;int on;};
struct World{RTCDevice dev;RTCScene top;vector<Mesh*>me;vector<Inst>in;vector<Tex>tx;vector<Mat>mt;Set s;int T;int more=1,lit=1,half=0;OIDNDevice od=0;float ramp[32][32][3];int face=-1,faceShut=-1;float shut=0;};
struct Hit{float t;V p,n,ng,col,R;float ao,u,v;int mat,inst,prim;V T,B;float uvd;float a[4];float cc[4];bool back;};
static thread_local int MODE=0;   // 1 while looking for shadows
static void filt(const RTCFilterFunctionNArguments*a){if(!a->valid[0])return;World*w=(World*)a->geometryUserPtr;const RTCHit*h=(const RTCHit*)a->hit;Inst&I=w->in[h->instID[0]];Mesh&M=*w->me[I.mesh];const Mat&m=w->mt[M.fm[h->primID]];
    if(MODE==1&&(m.kind==GLASS||m.kind==GHOST||m.kind==WATER||m.kind==GLOW)){a->valid[0]=0;return;}
    if(m.cut>0&&m.map>=0){const uint32_t*q=&M.F[(size_t)h->primID*3];float u=h->u,v=h->v,k=1-u-v;const float*A=&M.U[q[0]*2],*B=&M.U[q[1]*2],*C=&M.U[q[2]*2];if(w->tx[m.map].alpha(A[0]*k+B[0]*u+C[0]*v,A[1]*k+B[1]*u+C[1]*v)<m.cut)a->valid[0]=0;}}
extern "C"{
World*moon_new(int threads){for(int i=0;i<256;i++){float x=i/255.f;LIN[i]=x<=.04045f?x/12.92f:powf((x+.055f)/1.055f,2.4f);}World*w=new World;w->dev=rtcNewDevice("");w->top=rtcNewScene(w->dev);rtcSetSceneBuildQuality(w->top,RTC_BUILD_QUALITY_MEDIUM);w->T=threads>0?threads:max(1u,std::thread::hardware_concurrency());memset(&w->s,0,sizeof(Set));return w;}
int moon_setsize(){return sizeof(Set);}
void moon_set(World*w,const Set*s){w->s=*s;}
int moon_tex(World*w,int W,int H,const uint8_t*p,int wrap){w->tx.emplace_back();w->tx.back().make(W,H,p,wrap);return w->tx.size()-1;}
void moon_retex(World*w,int k,int W,int H,const uint8_t*p,int wrap){w->tx[k].make(W,H,p,wrap);}
void moon_mats(World*w,int n,const Mat*m){w->mt.assign(m,m+n);}
void moon_io(World*w,const float*ramp,int face,int shutface,float shut){if(ramp)memcpy(w->ramp,ramp,sizeof(w->ramp));w->face=face;w->faceShut=shutface;w->shut=shut;}
static void build(World*w,Mesh&M,bool dyn){size_t nv=M.P.size()/3,nf=M.F.size()/3;M.P.resize(nv*3+4);if(!M.sc){M.sc=rtcNewScene(w->dev);rtcSetSceneBuildQuality(M.sc,dyn?RTC_BUILD_QUALITY_MEDIUM:RTC_BUILD_QUALITY_HIGH);   // slower to build, quicker to search
        M.g=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_TRIANGLE);
        rtcSetSharedGeometryBuffer(M.g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,M.P.data(),0,12,nv);rtcSetSharedGeometryBuffer(M.g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,M.F.data(),0,12,nf);rtcSetGeometryUserData(M.g,w);
        bool need=false;for(uint16_t q:M.fm){const Mat&m=w->mt[q];if((m.cut>0&&m.map>=0)||m.kind==GLASS||m.kind==GHOST||m.kind==WATER||m.kind==GLOW){need=true;break;}}
        if(need){rtcSetGeometryIntersectFilterFunction(M.g,filt);rtcSetGeometryOccludedFilterFunction(M.g,filt);}rtcCommitGeometry(M.g);rtcAttachGeometry(M.sc,M.g);}
    else{rtcUpdateGeometryBuffer(M.g,RTC_BUFFER_TYPE_VERTEX,0);rtcCommitGeometry(M.g);}rtcCommitScene(M.sc);M.P.resize(nv*3);}
// a shape. P N 3, U 2, C 4, A 4 (or none), R 3 (or none)
int moon_mesh(World*w,int nv,const float*P,const float*N,const float*U,const float*C,const float*A,const float*R,int nf,const uint32_t*F,const uint16_t*fm,int dyn){Mesh*M=new Mesh;M->dyn=dyn;M->P.reserve((size_t)nv*3+8);M->P.assign(P,P+(size_t)nv*3);M->N.assign(N,N+(size_t)nv*3);M->U.assign(U,U+(size_t)nv*2);M->C.assign(C,C+(size_t)nv*4);if(A)M->A.assign(A,A+(size_t)nv*4);if(R)M->R.assign(R,R+(size_t)nv*3);M->F.assign(F,F+(size_t)nf*3);M->fm.assign(fm,fm+nf);M->fuv.resize(nf);
    for(int i=0;i<nf;i++){const uint32_t*f=F+3*(size_t)i;V a(P+3*(size_t)f[0]),b(P+3*(size_t)f[1]),c(P+3*(size_t)f[2]);const float*x=U+2*(size_t)f[0],*y=U+2*(size_t)f[1],*z=U+2*(size_t)f[2];float S=len(cross(b-a,c-a)),B=fabsf((y[0]-x[0])*(z[1]-x[1])-(y[1]-x[1])*(z[0]-x[0]));M->fuv[i]=sqrtf(B/(S+1e-14f));}
    build(w,*M,dyn);w->me.push_back(M);return w->me.size()-1;}
void moon_pose(World*w,int k,const float*P,const float*N){Mesh&M=*w->me[k];size_t n=M.N.size();memcpy(M.P.data(),P,n*4);memcpy(M.N.data(),N,n*4);build(w,M,true);for(Inst&I:w->in)if(I.mesh==k)rtcCommitGeometry(I.g);}
int moon_put(World*w,int mesh,const float*X,const float*tint){Inst I;I.mesh=mesh;memcpy(I.X,X,48);memcpy(I.tint,tint,16);I.on=1;I.g=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(I.g,w->me[mesh]->sc);rtcSetGeometryTimeStepCount(I.g,1);rtcSetGeometryTransform(I.g,0,RTC_FORMAT_FLOAT3X4_ROW_MAJOR,I.X);rtcCommitGeometry(I.g);int id=w->in.size();rtcAttachGeometryByID(w->top,I.g,id);w->in.push_back(I);return id;}
void moon_move(World*w,int k,const float*X,const float*tint,int on){Inst&I=w->in[k];if(X){memcpy(I.X,X,48);rtcSetGeometryTransform(I.g,0,RTC_FORMAT_FLOAT3X4_ROW_MAJOR,I.X);}if(tint)memcpy(I.tint,tint,16);if(on!=I.on){if(on)rtcEnableGeometry(I.g);else rtcDisableGeometry(I.g);I.on=on;}rtcCommitGeometry(I.g);}
void moon_more(World*w,int k,int lit,int half){w->more=k;w->lit=lit;w->half=half;}
void moon_commit(World*w){rtcCommitScene(w->top);}
}
static inline void bary(const float*A,int st,const uint32_t*f,float u,float v,int n,float*o){const float*a=A+(size_t)f[0]*st,*b=A+(size_t)f[1]*st,*c=A+(size_t)f[2]*st;float k=1-u-v;for(int i=0;i<n;i++)o[i]=a[i]*k+b[i]*u+c[i]*v;}
static inline V xv(const float*X,V d){return V(X[0]*d.x+X[1]*d.y+X[2]*d.z,X[4]*d.x+X[5]*d.y+X[6]*d.z,X[8]*d.x+X[9]*d.y+X[10]*d.z);}
static bool trace(const World*w,V o,V d,float tn,float tf,Hit&h,bool light=false){RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=tf;r.ray.mask=-1;r.ray.flags=0;r.ray.time=0;r.ray.id=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(w->top,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;
    h.t=r.ray.tfar;h.p=o+d*h.t;h.inst=r.hit.instID[0];h.prim=r.hit.primID;const Inst&I=w->in[h.inst];const Mesh&M=*w->me[I.mesh];const uint32_t*F=&M.F[(size_t)h.prim*3];float u=r.hit.u,v=r.hit.v,q[4];h.ng=unit(xv(I.X,V(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z)));bary(M.N.data(),3,F,u,v,3,q);h.n=unit(xv(I.X,V(q)));bary(M.C.data(),4,F,u,v,4,h.cc);h.col=V(h.cc)*V(I.tint);h.ao=h.cc[3];bary(M.U.data(),2,F,u,v,2,q);h.u=q[0];h.v=q[1];h.mat=M.fm[h.prim];h.uvd=M.fuv[h.prim];h.back=dot(h.ng,d)>0;
    if(M.A.size())bary(M.A.data(),4,F,u,v,4,h.a);if(M.R.size()){bary(M.R.data(),3,F,u,v,3,q);h.R=V(q);}else{bary(M.P.data(),3,F,u,v,3,q);h.R=I.mesh?V(q):h.p;}
    if(!light){V a(&M.P[(size_t)F[0]*3]),b(&M.P[(size_t)F[1]*3]),c(&M.P[(size_t)F[2]*3]);const float*x=&M.U[(size_t)F[0]*2],*y=&M.U[(size_t)F[1]*2],*z=&M.U[(size_t)F[2]*2];float a1=y[0]-x[0],b1=y[1]-x[1],a2=z[0]-x[0],b2=z[1]-x[1],D=a1*b2-a2*b1;V e1=b-a,e2=c-a;float k=fabsf(D)>1e-14f?1/D:0.f;h.T=unit(xv(I.X,(e1*b2-e2*b1)*k));h.B=unit(xv(I.X,(e2*a1-e1*a2)*k));}
    return true;}
static inline bool blocked(const World*w,V o,V d,float tn,float tf){int m=MODE;MODE=1;RTCRay r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=tn;r.tfar=tf;r.mask=-1;r.flags=0;r.time=0;r.id=0;rtcOccluded1(w->top,&r);MODE=m;return r.tfar<0;}
// ---------------------------------------------------------------- the night sky
static float craters(V p){float s=0;float f=3.2f,a=1;for(int o=0;o<4;o++){V q=p*f;int X=(int)floorf(q.x),Y=(int)floorf(q.y),Z=(int)floorf(q.z);for(int k=-1;k<2;k++)for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){uint32_t h=hs(X+i,Y+j+31*o,Z+k);if((h&7)>2)continue;V c(X+i+((h>>3)&255)/255.f,Y+j+((h>>11)&255)/255.f,Z+k+((h>>19)&255)/255.f);float r=.16f+.34f*((h>>5)&63)/63.f,d=len(q-c)/r;if(d<1.5f)s+=a*(ss(1.f,.72f,d)*-.55f+expf(-(d-1)*(d-1)*26)*.75f+((h>>27)>28?expf(-d*2.2f)*.8f:0.f));}f*=2.1f;a*=.62f;}return s;}
static V moonface(const Set&s,V d,float c){V L(s.sun);V X=unit(cross(V(0,1,0),L)),Y=cross(L,X);float R=s.moonsize;float x=dot(d,X)/R,y=dot(d,Y)/R,r2=x*x+y*y;if(r2>1){float q=1/sqrtf(r2);x*=q;y*=q;r2=.9999f;}V n(x,y,sqrtf(1-r2));float maria=ss(-.20f,.16f,fbm(n*V(1.35f,1.35f,1.35f)+V(3.1f,7.7f,1.3f),5)*1.6f+.45f*noise(n*1.1f+V(9.f)));float cr=craters(n+V(5.3f,2.1f,8.8f));float h=fbm(n*9.f,5);float v=.84f-.50f*maria+.13f*cr+.18f*h;float edge=powf(n.z,.30f);return V(1.f,.95f,.86f)*(max(v,.12f)*(.45f+.55f*edge));}
static V skyc(const World*w,V d,bool fine){const Set&s=w->s;V S(s.sun);float up=d.y;float mu=dot(d,S);V c=mix(V(s.gnd),V(s.sky),ss(-.10f,.05f,up));V zen=V(s.sky)*V(.30f,.34f,.52f);c=mix(c,zen,ss(.02f,.75f,up));float k=max(mu,0.f);
    c+=V(s.sunc)*(s.skyglow*(.020f*k*k*k+.10f*powf(k,14)+.22f*powf(k,90)));if(!fine)return c*s.gain;
    float a=acosf(min(max(mu,-1.f),1.f)),R=s.moonsize;bool disc=a<R*1.02f;float cov=0;V cc(0.f);
    if(s.cloud>0&&up>.004f){float q=1/(up+.13f);V p(d.x*q*1.35f+s.time*.010f,s.time*.010f,d.z*q*1.35f);float f=fbm(p*V(.55f,1,.55f)+V(4.f),3)*1.4f+fbm(p*1.7f,6)*.95f;cov=ss(.36f-s.cloud*.55f,.95f-s.cloud*.55f,f+.32f)*ss(.004f,.09f,up);float f2=fbm(p*1.7f+V(S.x,0,S.z)*.16f,5)*.95f;float lit=cl(.5f+(fbm(p*1.7f,5)*.95f-f2)*2.6f);float nearm=expf(-a*3.2f),rim=powf(1-cov,1.5f);cc=mix(V(.020f,.016f,.042f),V(.115f,.095f,.21f),lit*.8f)*.55f+V(s.sunc)*(.030f+.16f*lit)*(nearm*(.30f+1.9f*rim)+.035f);cc=cc+V(s.sky)*.15f;}
    if(s.stars>0&&!disc){V q=d*V(210.f);int X=(int)floorf(q.x),Y=(int)floorf(q.y),Z=(int)floorf(q.z);for(int o=0;o<1;o++){uint32_t h=hs(X,Y,Z);if((h&1023)<16){V c0(X+.3f+.4f*((h>>10)&63)/63.f,Y+.3f+.4f*((h>>16)&63)/63.f,Z+.3f+.4f*((h>>22)&63)/63.f);float e=len(q-c0);float b=powf(((h>>12)&255)/255.f,5.f)*2.6f+.10f;float tw=.8f+.2f*sinf(s.time*(2+((h>>8)&7))+(h&63));c+=mix(V(.75f,.82f,1.f),V(1.f,.86f,.70f),((h>>20)&15)/15.f)*(s.stars*b*tw*expf(-e*e*22.f)*ss(.02f,.25f,up));}}}
    if(disc){float e=ss(R*1.0f,R*.985f,a);c=mix(c,moonface(s,d,mu)*V(1.30f,1.12f,.92f)*(mx(V(s.sunc))*.92f),e);}
    float thin=disc?.72f:1.f;c=c*(1-cov*thin)+cc*cov;return c*s.gain;}
struct Surf{V alb,n,em;float rough,spec,trans;int kind;};
static inline V rampc(const World*w,int m,float t){t=cl(t)*31.f;V s(0.f);float W=0;for(int k=-3;k<=3;k++){float q=min(max(t+k*1.0f,0.f),31.f);int i=(int)q;float f=q-i;int j=min(i+1,31);float g=expf(-k*k*.16f);s+=(V(w->ramp[m][i])*(1-f)+V(w->ramp[m][j])*f)*g;W+=g;}return s*(1/W);}   // his colours, melted into each other
static void iopaint(const World*w,const Hit&h,V wo,Surf&S);
static Surf stuff(const World*w,const Hit&h,V wo){const Mat&m=w->mt[h.mat];Surf S;S.kind=m.kind;S.em=V(m.em);S.trans=m.trans;S.spec=m.spec;S.rough=m.rough;S.alb=h.col*V(m.col);S.n=h.n;V ng=h.ng;if(dot(ng,wo)<0)ng=ng*-1.f;if(dot(S.n,ng)<0)S.n=S.n*-1.f;
    float fp=h.t*w->s.lodk/max(fabsf(dot(ng,wo)),.22f);   // how wide one dot is, on the surface
    if(m.kind==IO){iopaint(w,h,wo,S);return S;}
    V nx(0.f);float pudd=0;
    if(m.map>=0){float q[4];const Tex&x=w->tx[m.map];float lod=log2f(max(fp*h.uvd*x.w,1e-6f));x.at(h.u,h.v,lod,true,q);V c(q);S.em=S.em*c+c*V(m.col)*(m.self*w->s.emg);S.alb=S.alb*c;}
    if(m.nrm>=0){float q[4];const Tex&x=w->tx[m.nrm];float lod=log2f(max(fp*h.uvd*x.w,1e-6f));x.at(h.u,h.v,lod,false,q);nx+=(h.T*(q[0]-.50196f)+h.B*(q[1]-.50196f))*(2*m.bump);S.rough=cl(q[2]*m.rough*2);if(m.flags&1){ // the street after rain: every joint is damp, and the low places hold a mirror
            float w=fbm(V(h.p.x*.42f+3.1f,.5f,h.p.z*.42f+8.2f),4)*1.7f+.10f,wet=ss(-.25f,.30f,w),lev=ss(.06f,.62f,w)*1.25f,pud=ss(q[3]-.10f,q[3]+.10f,lev);S.rough=mix(S.rough*(1-.30f*wet),.05f,pud);S.alb=S.alb*mix(1-.30f*wet,.42f,pud);S.spec=mix(m.spec,.03f,pud);nx=nx*(1-.94f*pud);S.n=unit(mix(S.n,V(0,1,0),pud*.95f));pudd=pud;}
        else if((m.flags&2)&&q[3]>0){float q2[4];w->tx[m.map].at(h.u,h.v,lod,true,q2);S.em+=V(q2)*V(1.f,.74f,.40f)*(q[3]*q[3]*w->s.emg*4.6f);}}
    if(m.grain>0){float g=m.gscale,fade=1-ss(.25f/g,1.1f/g,fp);if(fade>0){V p=h.R*g;float e=.35f;float a=noise(p)+.6f*noise(p*2.7f);V t=fabsf(S.n.y)<.8f?V(0,1,0):V(1,0,0);V X=unit(cross(t,S.n)),Y=cross(S.n,X);float ax=noise(p+X*e)+.6f*noise((p+X*e)*2.7f),ay=noise(p+Y*e)+.6f*noise((p+Y*e)*2.7f);nx+=(X*(a-ax)+Y*(a-ay))*(m.grain*fade*(1-pudd)/e);S.alb=S.alb*(1+a*m.grain*.55f*fade*(1-pudd));}}
    S.n=unit(S.n+nx);float c=dot(S.n,wo);if(c<.04f)S.n=unit(S.n+wo*(.05f-c));S.rough=min(max(S.rough,.05f),1.f);S.alb=V(cl(S.alb.x),cl(S.alb.y),cl(S.alb.z));return S;}
// ---------------------------------------------------------------- her paint: every number was sculpted (tone, hue, distance to the hem, place along the hem), so it never runs out of detail
static inline float weave(float a,float b){return .5f+.25f*sinf(a)*1.f+.25f*sinf(b);}
static void iopaint(const World*w,const Hit&h,V wo,Surf&S){int mt=(int)(h.cc[0]+.5f),gr=(int)(h.cc[1]+.5f);float t=h.a[0],hu=h.a[1],ed=h.a[2],s=h.a[3];V N=S.n;bool ff=!h.back;V r=h.R;float fp=h.t*w->s.lodk/max(fabsf(dot(N,wo)),.25f);S.kind=CLOTH;S.trans=0;S.spec=.03f;S.rough=.8f;S.em=V(0.f);V t0=fabsf(N.y)<.8f?V(0,1,0):V(1,0,0);V X=unit(cross(t0,N)),Y=cross(N,X);V nx(0.f);auto bump=[&](float sc,float k,V st){float f=1-ss(.25f/sc,1.2f/sc,fp);if(f<=0)return 0.f;V p=r*st*sc;float a=noise(p);nx+=(X*(a-noise(p+X*st*.35f))+Y*(a-noise(p+Y*st*.35f)))*(k*f/.35f);return a*f;};
    if(!ff&&(mt<3||mt==4||mt==6||mt==16||mt==17||mt==18)){S.alb=rampc(w,mt<3?16:mt==4?17:mt==6?18:mt,cl(.36f+(t-.5f)*.6f+.12f));S.rough=.9f;bump(420.f,.25f,V(1.f));S.n=unit(N+nx);return;}
    if(mt<3){ // the cloak: velvet with gold thread along the hem
        float q=t;if(ed>12.6f&&ed<15.5f)q-=.08f;if(ed<3.2f)q-=.06f;int row=0;V a=rampc(w,0,q*.96f+.06f),b=rampc(w,1,min(q,.90f)*.96f+.06f),c=rampc(w,2,q*.96f+.06f);S.alb=mix(mix(a,b,ss(.30f,.62f,hu)),c,ss(-.15f,-.42f,hu));float n=bump(900.f,.34f,V(1,1,1));bump(150.f,.10f,V(1,.6f,1));S.alb=S.alb*(1+.22f*n);S.rough=.62f;S.spec=.045f;
        // embroidery: a cord on the hem and a row of stitches above it
        float hem=ss(.95f,1.15f,ed)*ss(2.55f,2.25f,ed),row2=ss(13.5f,13.75f,ed)*ss(15.6f,15.3f,ed);float g=max(hem,row2);if(g>0){float ph=s/4.6f;float f=ph-floorf(ph);float b1=h01((int)floorf(ph),3,row2>hem?1:2);float st=ss(.02f,.12f,f)*ss(.80f,.68f,f);float mid=row2>hem?(ed-14.55f)/1.0f:(ed-1.75f)/.72f;float round_=sqrtf(max(0.f,1-mid*mid));float tw=sinf((s*5.2f+ed*4.5f));float far_=ss(.0012f,.006f,fp);float cov=g*mix(st,.62f,far_);V gold=rampc(w,3,cl(.50f+(b1-.5f)*.16f+.16f*round_+.07f*tw*(1-far_)))*V(1.f,.88f,.80f);S.alb=mix(S.alb,gold,cov);S.rough=mix(S.rough,.36f,cov);S.spec=mix(S.spec,.42f,cov);if(cov>.4f)S.kind=METAL;V gd=unit(cross(N,unit(V(0,1,0)-N*N.y)));nx+=gd*(.20f*tw*cov*(1-far_));}
        S.n=unit(N+nx);return;}
    if(mt==4||mt==17){ // hair: strands
        S.alb=rampc(w,4,t*.96f+.07f);S.kind=HAIR;S.rough=.38f;S.spec=.045f;float g=1-.65f*ss(.25f,.70f,fabsf(N.y)),n=g*(bump(420.f,.42f*g,V(1.f,.035f,1.f))+.5f*bump(1100.f,.22f*g,V(1.f,.03f,1.f)));S.alb=S.alb*(1+.55f*n);S.n=unit(N+nx);return;}
    if(mt==5||mt==21){S.kind=SKIN;S.rough=.42f;S.spec=.030f;S.alb=rampc(w,mt==21?21:5,mt==21?.80f:cl(t*.30f+.66f));S.alb=mix(S.alb,rampc(w,5,.88f),.45f);
        if(gr==4&&mt==5&&w->face>=0&&ff){float kf=10/(10-r.z);float px=188.f+142.f*r.x*kf,py=317.f-142.f*(.84f+(r.y-.84f)*kf);float fx=(px-168.f)/52.f,fy=(py-124.f)/52.f;if(fx>0&&fy>0&&fx<1&&fy<1){float q[4],q2[4];const Tex&T=w->tx[w->face];float lod=log2f(max(fp*2.73f*T.w,1e-6f));T.at(fx,fy,lod,true,q);if(w->shut>0){w->tx[w->faceShut].at(fx,fy,lod,true,q2);for(int k=0;k<4;k++)q[k]=mix(q[k],q2[k],w->shut);}float side=1.f;S.alb=mix(S.alb,V(q),q[3]*side);float dk=1-ss(.02f,.12f,lum(V(q)));S.rough=mix(S.rough,.50f,dk*q[3]*.8f);S.spec=mix(S.spec,.05f,dk);}}
        bump(700.f,.05f,V(1.f));S.n=unit(N+nx);return;}
    if(mt==6||mt==18||mt==10){float q=t;S.alb=rampc(w,mt==10?10:6,q*.96f+.10f);float n=bump(800.f,.30f,V(1.f));S.alb=S.alb*(1+.25f*n);S.rough=.7f;S.spec=.04f;
        if(mt==6&&h.cc[2]>.02f){float g=ss(.40f,.56f,h.cc[2]);S.alb=mix(S.alb,rampc(w,3,cl(.58f+.4f*(t-.5f))),g);S.rough=mix(S.rough,.26f,g);S.spec=mix(S.spec,.5f,g);if(g>.5f){S.kind=METAL;S.n=unit(N+nx*.2f);return;}}
        if(mt==6&&hu>.05f){ // beads sewn on the bodice
            float a=s*1.0f,b=r.y*142.f;float cx=floorf(a),cy=floorf(b);float rr=h01((int)cx,(int)cy,3);float dx=a-cx-.5f,dy=b-cy-.5f,d=sqrtf(dx*dx+dy*dy);if(fmodf(fabsf(cx+cy),2.f)<.5f&&rr<hu*.75f){float k=ss(.42f,.30f,d);S.alb=mix(S.alb,V(.55f,.42f,.40f),k*.8f);S.rough=mix(S.rough,.18f,k);S.spec=mix(S.spec,.35f,k);nx+=(X*dx+Y*dy)*(1.6f*k);}}
        S.n=unit(N+nx);return;}
    if(mt==7){S.alb=rampc(w,7,t*.96f+.08f);S.kind=PLAIN;S.rough=.38f;S.spec=.05f;float n=bump(260.f,.28f,V(1.f));bump(900.f,.12f,V(1.f));S.rough+=.15f*n;S.n=unit(N+nx);return;}
    if(mt==3||mt==9||mt==12||mt==14||mt==20){int k=mt;float q=t;if(mt==9&&s>2.f){float f=fmodf(s,2.6f)/2.6f;q+=.10f*sinf(f*6.283f)-.05f;}S.alb=rampc(w,k,q*.92f+.10f);S.kind=mt==14?PLAIN:METAL;S.rough=mt==12?.16f:mt==14?.5f:.28f;S.spec=.5f;bump(300.f,.10f,V(1.f));S.n=unit(N+nx);return;}
    if(mt==8){S.alb=rampc(w,8,t);S.kind=PLAIN;S.rough=.40f;S.spec=.05f;bump(240.f,.22f,V(1.f,.4f,1.f));S.n=unit(N+nx);return;}
    if(mt==15){S.alb=V(.012f,.008f,.010f);S.kind=PLAIN;S.rough=.28f;S.spec=.06f;return;}   // the frames of her glasses
    if(mt==19||mt==20){S.alb=rampc(w,mt,t);S.kind=PLAIN;S.rough=.08f;S.spec=.05f;return;}
    S.alb=rampc(w,mt,t*.96f+.06f);S.rough=.6f;bump(700.f,.2f,V(1.f));S.n=unit(N+nx);}
// ---------------------------------------------------------------- light
static inline float ggx(float nh,float al){float q=nh*nh*(al*al-1)+1;return al*al/(3.1416f*q*q);}
static V lobe(const Surf&S,V wo,V wi,float solid=0){float nl=dot(S.n,wi);V d(0.f);if(S.kind==SKIN){float w1=cl((nl+.25f)/1.25f),w2=cl((nl+.12f)/1.12f);d=S.alb*V(w1*w1*.92f+.08f*w1,w2*w2*.6f+.4f*max(nl,0.f),max(nl,0.f))*.3183f;}else if(S.kind==METAL)d=S.alb*(max(nl,0.f)*.10f);else d=S.alb*(max(nl,0.f)*.3183f);
    if(S.kind==CLOTH){float r=1-max(dot(S.n,wo),0.f);d=d+S.alb*(r*r*r*max(nl,0.f)*.45f);}
    if(nl>0){V H=unit(wi+wo);float nh=cl(dot(S.n,H)),vh=cl(dot(wo,H)),nv=max(dot(S.n,wo),.05f),al=min(S.rough*S.rough+solid*.5f,1.f),kk=(S.rough+1)*(S.rough+1)/8,G=1/((nv*(1-kk)+kk)*(nl*(1-kk)+kk)*4);float D=min(ggx(nh,al)*G,80.f)*nl;if(S.kind==METAL)d+=(S.alb*1.1f+V(.02f))*(D*(.6f+.4f*powf(1-vh,5)));else if(S.kind==CLOTH)d+=(S.alb*(.75f/(lum(S.alb)+.03f))+V(.25f))*(D*(S.spec+.16f*powf(1-vh,5)));   // velvet shines in its own colour
        else d+=V(D*(S.spec+(1-S.spec)*powf(1-vh,5)));}return d;}
static V lampsat(const World*w,const Surf&S,V p,V ng,V wo,Rng&R,int most){const Set&s=w->s;V out(0.f);float W[96];int id[96];int n=0;float tot=0;for(int i=0;i<s.nl;i++){const Lamp&q=s.la[i];V l=V(q.p)-p;float d2=dot(l,l);float L=lum(V(q.c));if(L<=0)continue;float reach=L/(d2+q.r*q.r);if(reach<2e-4f)continue;float nl=dot(S.n,l)/sqrtf(d2+1e-9f);float k=reach*(max(nl,0.f)+.03f+S.trans*.35f+(S.kind==SKIN?.08f:0.f));W[n]=k;id[n++]=i;tot+=k;}
    if(!n)return out;auto one=[&](int i,float pw){const Lamp&q=s.la[i];V j=unit(V(R.f()-.5f,R.f()-.5f,R.f()-.5f));V l=V(q.p)+j*(q.r*.6f)-p;float d=len(l);l=l/d;float g=dot(ng,l);if(g<=0&&S.trans<=0&&S.kind!=SKIN)return;if(blocked(w,p+ng*(g>0?6e-4f:-6e-4f),l,3e-4f,max(d-q.r*1.05f,1e-3f)))return;V c=V(q.c)*(pw/max(d*d,q.r*q.r*.6f));if(g>0||S.kind==SKIN)out+=c*lobe(S,wo,l,min(q.r/d,.5f)*.35f);if(S.trans>0&&g<=0)out+=c*S.alb*V(1.2f,1.25f,.8f)*(S.trans*fabsf(dot(S.n,l))*.45f);};
    // the strongest few are asked every time, the rest take turns
    float rest=tot;int used=0;while(used<most&&n){int b=0;for(int i=1;i<n;i++)if(W[i]>W[b])b=i;if(W[b]<tot*.07f)break;one(id[b],1.f);rest-=W[b];W[b]=W[n-1];id[b]=id[n-1];n--;used++;}
    if(n&&rest>tot*.01f){float u=R.f()*rest,c=0;int k=0;for(;k<n-1;k++){c+=W[k];if(c>u)break;}one(id[k],rest/max(W[k],1e-9f));}return out;}
static V direct(const World*w,const Surf&S,V p,V ng,V wo,Rng&R,float u1,float u2,int most){const Set&s=w->s;V out(0.f);if(dot(ng,wo)<0)ng=ng*-1.f;V L0(s.sun);if(s.sunc[0]>0){float a=6.2831853f*u1,r=sqrtf(u2)*s.sunr;V t=unit(cross(L0,V(.3f,.2f,1))),b=cross(L0,t);V L=unit(L0+t*(cosf(a)*r)+b*(sinf(a)*r));float g=dot(ng,L);bool back=g<0;if((!back||S.trans>0)&&!blocked(w,p+ng*(back?-6e-4f:6e-4f),L,3e-4f,s.far_)){V c=V(s.sunc)*s.gain;if(!back)out+=c*lobe(S,wo,L);else out+=c*S.alb*(S.trans*fabsf(dot(S.n,L))*.45f);}}
    return most<0?out:out+lampsat(w,S,p,ng,wo,R,most);}
static V far_look(const World*w,const Hit&h,V wo,Rng&R){const Set&s=w->s;const Mat&m=w->mt[h.mat];if(m.kind==GLOW)return V(m.em)*h.col*s.emg;Hit g=h;g.t=max(h.t,2.f)*6;g.T=V(1,0,0);g.B=V(0,1,0);Surf S=stuff(w,g,wo);if(S.kind==METAL)S.kind=PLAIN;S.n=h.n;if(dot(S.n,wo)<0)S.n=S.n*-1.f;S.rough=1;S.spec=0;V c=direct(w,S,h.p,h.ng,wo,R,R.f(),R.f(),0);V amb=mix(V(s.gnd),V(s.sky),.5f+.5f*S.n.y)*s.gain;return c+S.alb*amb*(.55f*h.ao)+S.em;}
static inline V hazec(const Set&s){return V(s.fogc)*s.gain;}
static V view(const World*w,V o,V d,float tn,Rng&R,bool fine=false){const Set&s=w->s;Hit h;if(!trace(w,o,d,tn,s.far_,h,true))return skyc(w,d,fine);V c=far_look(w,h,d*-1.f,R);float f=expf(-s.sig*h.t);return c*f+hazec(s)*(1-f);}
static inline V vlim(V c,float k){float m=mx(c);return m>k?c*(k/m):c;}
static V gather(const World*w,const Surf&S,V p,V ng,V wo,Rng&R,float u1,float u2){const Set&s=w->s;if(dot(ng,wo)<0)ng=ng*-1.f;V n=S.n,o=ng;if(S.trans>0){float a=S.trans*.45f;if(u1<a){u1/=a;n=n*-1.f;o=o*-1.f;}else u1=(u1-a)/(1-a);}V d=onb(n,u1,u2);if(dot(d,o)<=0)d=d-o*(2*dot(d,o));return vlim(view(w,p+o*6e-4f,d,3e-4f,R),s.clampv)*S.alb*s.bounce;}
// ---------------------------------------------------------------- mist
static inline float dens(const Set&s,V p,bool fine){float y=max(p.y-s.fogy,0.f);float d=expf(-y*s.fogh);if(s.mist>0){float n=fine?fbm(V(p.x*.22f+s.time*s.wind[0],p.y*.55f-s.time*.02f,p.z*.22f+s.time*s.wind[1]),3):0.f;d+=s.mist*expf(-y*2.1f)*cl(.55f+n*2.4f);}return d;}
static int MOST=2,STEPS=5;
static V path(const World*w,V o,V d,Rng&R,float*aux,float u1,float u2,float u3,float u4,float near_,bool lit,V*hz){*hz=V(0.f);const Set&s=w->s;V out(0.f),T(1.f);float tn=near_;V o0=o,d0=d;float t0=-1;bool first=true;
    bool ghost=false;for(int b=0;b<24;b++){Hit h;MODE=0;bool ok=trace(w,o,d,tn,s.far_,h);if(t0<0){if(ok&&(w->mt[h.mat].kind==GHOST||w->mt[h.mat].kind==GLASS)){}else{t0=ok?len(h.p-o0):s.far_;if(aux)aux[6]=ok?t0:1e4f;}}
        if(!ok){V k=skyc(w,d,true);out+=T*k;if(aux&&first){V a=k*.5f;a=a/(V(1.f)+a);aux[0]=a.x;aux[1]=a.y;aux[2]=a.z;}break;}
        V wo=d*-1.f;const Mat&m=w->mt[h.mat];
        if(m.kind==GHOST){ // pale, lit from inside, brighter at the edges, and you can see through
            Surf S=stuff(w,h,wo);float e=1-fabsf(dot(S.n,wo));float n=.5f+fbm(h.p*V(5.f,3.f,5.f)+V(0,-s.time*.25f,0),3);float fade=h.col.x>0?h.ao:1.f;V c=S.alb*V(.55f,.95f,1.15f)*(.55f+.8f*n)+V(.10f,.55f,.70f)*(powf(e,2.2f)*1.5f+.10f);float a=cl((.55f+.45f*powf(e,1.5f))*fade)*w->in[h.inst].tint[3];if(!h.back&&!ghost){ghost=true;out+=T*c*(a*1.15f*s.emg);if(aux&&first){aux[0]=cl(S.alb.x*a+.1f);aux[1]=cl(S.alb.y*a+.1f);aux[2]=cl(S.alb.z*a+.1f);aux[3]=S.n.x;aux[4]=S.n.y;aux[5]=S.n.z;aux[7]=1;}T=T*(1-a*.80f);first=false;}o=h.p+d*8e-4f;tn=3e-4f;continue;}
        if(m.kind==GLASS){V n=h.n;if(dot(n,wo)<0)n=n*-1.f;float F=fres(dot(n,wo),.045f);V L=view(w,h.p+n*6e-4f,refl(d,n),4e-4f,R,true);for(int i=0;i<s.nl;i++){V l=V(s.la[i].p)-h.p;float D=len(l);V H=unit(l/D+wo);L+=V(s.la[i].c)*(min(ggx(cl(dot(n,H)),.03f),120.f)*.02f/max(D*D,.02f));}out+=T*vlim(L,12.f)*F;out+=T*V(m.em)*s.emg;T=T*V(m.col)*(1-F);o=h.p+d*6e-4f;tn=3e-4f;continue;}
        if(m.kind==GLOW){out+=T*V(m.em)*h.col*s.emg;if(aux&&first){aux[0]=aux[1]=aux[2]=1;aux[3]=h.n.x;aux[4]=h.n.y;aux[5]=h.n.z;}break;}
        if(m.kind==WATER){V p=h.p;float t=s.time;V n=unit(V(.05f*noise(V(p.x*2.1f,t*.5f,p.z*3.2f-t*.5f))+.03f*noise(V(p.x*7,t,p.z*9-t)),1,.05f*noise(V(p.x*2.1f+9,t*.5f,p.z*3.2f-t*.5f))+.03f*noise(V(p.x*7+5,t,p.z*9-t))));float F=fres(dot(n,wo),.03f);V L=view(w,p+n*1e-3f,refl(d,n),1e-3f,R,true);out+=T*(L*(.12f+.88f*F)+V(.006f,.006f,.016f));if(aux&&first){aux[0]=.3f;aux[1]=.3f;aux[2]=.4f;aux[3]=n.x;aux[4]=n.y;aux[5]=n.z;}break;}
        Surf S=stuff(w,h,wo);if(aux&&first){aux[0]=cl(S.alb.x+min(S.em.x,.9f)*.5f);aux[1]=cl(S.alb.y+min(S.em.y,.9f)*.5f);aux[2]=cl(S.alb.z+min(S.em.z,.9f)*.5f);aux[3]=S.n.x;aux[4]=S.n.y;aux[5]=S.n.z;aux[7]=w->me[w->in[h.inst].mesh]->dyn?1:0;}
        if(!lit)break;
        if(h.t>42.f){ // the far hills: moonlight and sky are enough
            V up=mix(V(s.gnd),V(s.sky),.5f+.5f*S.n.y)*(s.gain*.6f*s.bounce);V c=direct(w,S,h.p,h.ng,wo,R,u1,u2,-1)+S.alb*up+S.em;out+=T*vlim(c,s.clampv*5);break;}
        V c=direct(w,S,h.p,h.ng,wo,R,u1,u2,MOST)+gather(w,S,h.p,h.ng,wo,R,u3,u4)*h.ao;V g=dot(h.ng,wo)<0?h.ng*-1.f:h.ng;
        if(S.kind==METAL||S.rough<.45f){float F=S.kind==METAL?1.f:fres(dot(S.n,wo),S.spec)*(1-S.rough*1.2f);if(F>.012f){V n2=unit(S.n+onb(S.n,u4,u3)*(S.rough*S.rough*.8f));V r=refl(d,n2);if(dot(r,g)<=0)r=r-g*(2*dot(r,g));V L=vlim(view(w,h.p+g*6e-4f,r,3e-4f,R),s.clampv);c+=S.kind==METAL?L*(S.alb*1.2f+V(.02f)):L*F;}}
        c+=S.em;c=T*vlim(c,s.clampv*5);out+=c;break;}
    // the haze between here and there: every lamp has its halo, the moon falls through the gaps
    if(!lit)return V(0.f);float tm=min(t0<0?s.far_:t0,s.far_);if(s.sig>0){float od=0;int n=STEPS;float lim=min(tm,60.f);for(int i=0;i<n;i++){float a=(i+u1)/n;float t=lim*a*a;od+=dens(s,o0+d0*t,true)*2*a;}od*=s.sig*lim/n;float bg=max(tm-60.f,0.f)*s.sig*.30f*expf(-max(o0.y+d0.y*60-s.fogy,0.f)*s.fogh*.35f);float Tr=expf(-od-bg);
        out=out*Tr;V Z=hazec(s)*(1-Tr);
        if(s.sunc[0]>0&&R.f()<.5f){float far2=min(tm,45.f),t=far2*R.f();V p=o0+d0*t;MODE=0;if(!blocked(w,p,V(s.sun),0.f,s.far_))Z+=V(s.sunc)*(2*s.gain*s.sig*far2*dens(s,p,true)*expf(-od*t/lim)*hg(dot(d0,V(s.sun)),s.g));}
        for(int i=0;i<s.nl;i++){const Lamp&q=s.la[i];if(q.fog<=0)continue;V r=o0-V(q.p);float tc=-dot(r,d0),D=sqrtf(max(dot(r+d0*tc,r+d0*tc),0.f)+q.r*q.r*.35f);float I=(atanf((tm-tc)/D)-atanf(-tc/D))/D;Z+=V(q.c)*(q.fog*I*s.sig*.17f);}*hz=Z;}
    return out;}
static inline V camray(const float*c,float x,float y,int W,int H){V X(c+3),Y(c+6),Z(c+9);float k=c[12];return unit(X*((2*x/W-1)*k*W/H)+Y*((1-2*y/H)*k)+Z);}
extern "C"{
void moon_tune(int most,int steps){MOST=most;STEPS=steps;}
// cam: eye 3, right 3, up 3, ahead 3, tan(half the height), near
void moon_render(World*w,const float*c,int W,int H,int spp,int seed,float*col,float*aux){w->s.lodk=2*c[12]/H*.75f;V o(c);std::atomic<int>next{0};int Q=16;int nx=(W+Q-1)/Q,ny=(H+Q-1)/Q;vector<std::thread>th;
    // col, 6 per dot: light falling on it, mist in front of it. A dot left out this time has -1
    for(int t=0;t<w->T;t++)th.emplace_back([&]{for(;;){int k=next++;if(k>=nx*ny)break;int X0=(k%nx)*Q,Y0=(k/nx)*Q;for(int y=Y0;y<min(Y0+Q,H);y++)for(int x=X0;x<min(X0+Q,W);x++){V s(0.f),z(0.f);float a[8]={0,0,0,0,0,0,0,0};float dmin=1e9f,dy=0;uint64_t base=mixs(((uint64_t)y<<32|x)*0x9E3779B97F4A7C15ull+seed);Rng R0{base};R0.n();float r1=R0.f(),r3=R0.f(),r5=R0.f(),r6=R0.f();
        // first the shape: spp looks at what is there. Then the light: w->lit of them, more on people. Every other dot is lit in this picture, the rest in the next (not on people, not far away)
        int LN=w->lit;bool skip=w->half&&((x+y+seed)&1);for(int i=0;i<spp||i<LN;i++){Rng R{mixs(base+i*7919ull)};R.n();auto q=[&](float r,float g){float v=r+g*(i+1);return v-floorf(v);};float jx=q(r5,.7548777f),jy=q(r6,.5698403f);V d=camray(c,x+jx,y+jy,W,H);float b[8]={0,0,0,0,0,0,1e4f,0};bool lit=i<LN;
            if(skip&&i==0){MODE=0;Hit h0;lit=!trace(w,o,d,c[13],w->s.far_,h0,true)||h0.t>42.f||w->me[w->in[h0.inst].mesh]->dyn||w->mt[h0.mat].kind==GHOST;if(lit)skip=false;}else if(skip)lit=false;
            V hz;V L=path(w,o,d,R,b,q(r1,.7548777f),(i%max(w->lit,1)+R.f())/max(w->lit,1),q(r3,.5698403f),R.f(),c[13],lit,&hz);
            if(i==0&&b[7]>0)LN=max(LN,min(w->lit*w->more,spp*4));else if(i==0&&lit&&b[6]>42.f)LN=max(LN,spp);if(lit){if(!(L.x==L.x&&L.y==L.y&&L.z==L.z))L=V(0.f);if(!(hz.x==hz.x))hz=V(0.f);L=vlim(L,60.f);s+=V(L.x/(b[0]+.04f),L.y/(b[1]+.04f),L.z/(b[2]+.04f));z+=vlim(hz,20.f);}
            for(int j=0;j<6;j++)a[j]+=b[j];dmin=min(dmin,b[6]);dy+=b[7];}
        int SN=max(spp,LN);size_t j=(size_t)y*W+x;float k2=1.f/SN,k3=1.f/LN;for(int i=0;i<6;i++)aux[j*8+i]=a[i]*k2;aux[j*8+6]=dmin;aux[j*8+7]=dy*k2;V u=s*k3,v=z*k3;if(skip)u.x=-1;memcpy(col+j*6,&u,12);memcpy(col+j*6+3,&v,12);}}});for(auto&t:th)t.join();}
// what was seen a moment ago is remembered, moved along with the camera. in: 6 per dot. out: the light, 3 per dot. was/now, 12 per dot: light 3, trust, mist 3, -, own colour 3, -
void moon_blend(World*w,int W,int H,const float*c,const float*c0,float*in,float*col,float*aux,const float*was,const float*wasaux,float*now,float most,int lot){std::atomic<int>next{0};vector<std::thread>th;
    auto run=[&](auto f){next=0;th.clear();for(int t=0;t<w->T;t++)th.emplace_back([&]{for(;;){int y=next++;if(y>=H)break;f(y);}});for(auto&t:th)t.join();};vector<uint8_t>hole((size_t)W*H,0);
    for(size_t j=0;j<(size_t)W*H;j++)hole[j]=in[j*6]<0;
    run([&](int y){for(int x=0;x<W;x++){size_t j=(size_t)y*W+x;if(!hole[j])continue;V s(0.f),z(0.f);float ws=0;Rng rh{mixs(j*7919ull+lot)};rh.n();const float*A=aux+j*8;for(int k=0;k<4;k++){int xx=x+(k==0)-(k==1),yy=y+(k==2)-(k==3);if(xx<0||yy<0||xx>=W||yy>=H)continue;size_t q=(size_t)yy*W+xx;if(hole[q])continue;const float*Q=aux+q*8;float g=1e-4f+expf(-fabsf(Q[6]-A[6])/(A[6]*.02f+.01f))*max(0.05f,Q[3]*A[3]+Q[4]*A[4]+Q[5]*A[5]);ws+=g;if(rh.f()*ws<=g){s=V(in+q*6);z=V(in+q*6+3);}}memcpy(in+j*6,&s,12);memcpy(in+j*6+3,&z,12);}});
    const float BACK=22.f;   // from here on everything is backdrop: treat it as one
    vector<float>al((size_t)W*H*3),hz((size_t)W*H*3);
    run([&](int y){for(int x=0;x<W;x++){size_t j=(size_t)y*W+x;const float*A=aux+j*8;V cur(in+j*6),cz(in+j*6+3),ca(A);float n=1,ox=0,oy=0;V out=cur,oz=cz,oa=ca;Rng rr{mixs(j*0x9E3779B97F4A7C15ull+(uint64_t)(c[0]*1e6f)+lot)};rr.n();
        if(c0&&was&&A[7]<=0){V d=camray(c,x+.5f,y+.5f,W,H);float dist=min(A[6],5000.f);V p=V(c)+d*dist-V(c0);float z=dot(p,V(c0+9));if(z>.01f){float k=c0[12],u=(dot(p,V(c0+3))/z/(k*W/H)+1)*.5f*W-.5f,v=(1-dot(p,V(c0+6))/z/k)*.5f*H-.5f;int X=(int)floorf(u),Y=(int)floorf(v);if(X>=-1&&Y>=-1&&X<W&&Y<H){float ws=0,cn=0,best=9,ex=0,ey=0;X=(int)floorf(u+.5f);Y=(int)floorf(v+.5f);V sm(0.f),sz(0.f),sa(0.f);float want=min(len(p),5000.f);bool back=want>BACK;for(int k2=0;k2<9;k2++){int xx=X+k2%3-1,yy=Y+k2/3-1;if(xx<0||yy<0||xx>=W||yy>=H)continue;size_t q=(size_t)yy*W+xx;float gx=xx+was[q*12+7]-u,gy=yy+was[q*12+11]-v,g2=gx*gx+gy*gy;if(g2>=best||g2>1.f)continue;const float*Bx=wasaux+q*8;if(Bx[7]>0)continue;if(back){if(Bx[6]<BACK*.9f)continue;}else{float dd=fabsf(min(Bx[6],5000.f)-want);if(dd>want*.03f+.02f)continue;float nn=Bx[3]*A[3]+Bx[4]*A[4]+Bx[5]*A[5],l1=Bx[3]*Bx[3]+Bx[4]*Bx[4]+Bx[5]*Bx[5],l2=A[3]*A[3]+A[4]*A[4]+A[5]*A[5];if(l1*l2>1e-4f&&nn<.55f*sqrtf(l1*l2))continue;}
                best=g2;ex=gx;ey=gy;ws=1;sm=V(was+q*12);cn=was[q*12+3];sz=V(was+q*12+4);sa=V(was+q*12+8);}   // one neighbour, never a mixture: the grain stays grain, and the cleaner can take it out. The one that truly looked nearest to here
            if(ws>.05f){V pr=sm,pz=sz; // light that changed (a flame, a shadow) pulls the memory along
                V m1(0.f),m2(0.f);int nb=0;for(int b=-3;b<=3;b++)for(int a=-3;a<=3;a++){int xx=x+a,yy=y+b;if(xx<0||yy<0||xx>=W||yy>=H)continue;size_t q=(size_t)yy*W+xx;if(hole[q])continue;V g=vlim(V(in+q*6),40.f);m1+=g;m2+=g*g;nb++;}if(nb>4){m1=m1/nb;m2=m2/nb;for(int k3=0;k3<3;k3++){float&g=(&pr.x)[k3];float m=(&m1.x)[k3],sd=sqrtf(max((&m2.x)[k3]-m*m,0.f));g=min(max(g,m-1.1f*sd-.002f),m+1.1f*sd+.002f);}}
                float cap=want>42.f?min(most,2.f):most;if(hole[j]){n=cn;out=pr;oz=pz;ox=ex;oy=ey;}else{n=min(cn+1,cap);ox=ex*(1-1/n);oy=ey*(1-1/n);out=mix(pr,cur,1/n);oz=mix(pz,cz,1/n);}float ka=ss(20.f,40.f,want)*(1-1/min(cn+1,cap));oa=mix(ca,sa,ka);}}}}
        float*N=now+j*12;memcpy(N,&out,12);N[3]=n;memcpy(N+4,&oz,12);N[7]=ox;memcpy(N+8,&oa,12);N[11]=oy;memcpy(&al[j*3],&oa,12);V f=V(out.x*(oa.x+.04f),out.y*(oa.y+.04f),out.z*(oa.z+.04f));memcpy(col+j*3,&f,12);memcpy(&hz[j*3],&oz,12);}});
    // mist is soft by nature: smooth it on its own, within one distance
    vector<float>h2((size_t)W*H*3);for(int st=1;st<=8;st*=2){run([&](int y){static const float K[3]={.375f,.25f,.0625f};for(int x=0;x<W;x++){size_t j=(size_t)y*W+x;float dz=aux[j*8+6];V s(0.f);float ws=0;for(int b=-2;b<=2;b++)for(int a=-2;a<=2;a++){int xx=x+a*st,yy=y+b*st;if(xx<0||yy<0||xx>=W||yy>=H)continue;size_t q=(size_t)yy*W+xx;float r=min(dz,60.f),r2=min(aux[q*8+6],60.f);float g=K[abs(a)]*K[abs(b)]*max(0.f,1-fabsf(r2-r)/(r*.18f+.05f));s+=V(&hz[q*3])*g;ws+=g;}s=s/ws;memcpy(&h2[j*3],&s,12);}});hz.swap(h2);}
    for(size_t j=0;j<(size_t)W*H*3;j++)col[j]+=hz[j];
    for(size_t j=0;j<(size_t)W*H;j++)memcpy(aux+j*8,&al[j*3],12);}
void moon_clean(World*w,int W,int H,float*col,const float*aux,int quality){if(!w->od){w->od=oidnNewDevice(OIDN_DEVICE_TYPE_CPU);oidnSetDeviceInt(w->od,"numThreads",w->T);oidnCommitDevice(w->od);}static OIDNFilter f=0;static OIDNBuffer bc,ba,bn;static int pw=0,ph=0;size_t n=(size_t)W*H;if(!f||pw!=W||ph!=H){if(f){oidnReleaseFilter(f);oidnReleaseBuffer(bc);oidnReleaseBuffer(ba);oidnReleaseBuffer(bn);}bc=oidnNewBuffer(w->od,n*12);ba=oidnNewBuffer(w->od,n*12);bn=oidnNewBuffer(w->od,n*12);f=oidnNewFilter(w->od,"RT");oidnSetFilterImage(f,"color",bc,OIDN_FORMAT_FLOAT3,W,H,0,0,0);oidnSetFilterImage(f,"albedo",ba,OIDN_FORMAT_FLOAT3,W,H,0,0,0);oidnSetFilterImage(f,"normal",bn,OIDN_FORMAT_FLOAT3,W,H,0,0,0);oidnSetFilterImage(f,"output",bc,OIDN_FORMAT_FLOAT3,W,H,0,0,0);oidnSetFilterBool(f,"hdr",true);oidnSetFilterInt(f,"quality",quality==2?OIDN_QUALITY_HIGH:quality==1?OIDN_QUALITY_BALANCED:OIDN_QUALITY_FAST);oidnCommitFilter(f);pw=W;ph=H;}
    float*A=(float*)oidnGetBufferData(ba),*N=(float*)oidnGetBufferData(bn),*C=(float*)oidnGetBufferData(bc);memcpy(C,col,n*12);for(size_t i=0;i<n;i++){float f=1-ss(20.f,60.f,aux[i*8+6])*.85f;for(int k=0;k<3;k++){A[i*3+k]=aux[i*8+k]*f+.4f*(1-f);N[i*3+k]=aux[i*8+3+k]*f;}}oidnExecuteFilter(f);memcpy(col,C,n*12);}
// is anything in the way?  q: from 3, to 3
void moon_sees(World*w,int n,const float*q,float*o){for(int i=0;i<n;i++){V a(q+i*6),b(q+i*6+3),d=b-a;float L=len(d);o[i]=blocked(w,a,d/L,1e-3f,L-2e-2f)?0.f:1.f;}}
// what a ray hits.  q: from 3, direction 3 -> distance, place 3, direction 3, material
void moon_probe(World*w,int n,const float*q,float*o){for(int i=0;i<n;i++){Hit h;MODE=0;bool ok=trace(w,V(q+i*6),unit(V(q+i*6+3)),1e-4f,1e4f,h,true);float*r=o+i*8;if(!ok){r[0]=-1;continue;}r[0]=h.t;r[1]=h.p.x;r[2]=h.p.y;r[3]=h.p.z;r[4]=h.n.x;r[5]=h.n.y;r[6]=h.n.z;r[7]=h.mat;}}
}
