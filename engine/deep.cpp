// the deep-water camera: follows real light. glowing strings light the bones, the bones shadow the water, silt catches the light.
// geometry through embree, grain removed by open image denoise. one processor or many.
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
static inline V vexp(V a){return V(expf(a.x),expf(a.y),expf(a.z));}
static inline float mx(V a){return max(a.x,max(a.y,a.z));}static inline float lum(V a){return .25f*a.x+.6f*a.y+.15f*a.z;}
static inline uint32_t hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline float gr(uint32_t h,float x,float y,float z){h&=15;float u=h<8?x:y,v=h<4?y:(h==12||h==14)?x:z;return((h&1)?-u:u)+((h&2)?-v:v);}
static float noise(V p){int X=(int)floorf(p.x),Y=(int)floorf(p.y),Z=(int)floorf(p.z);float x=p.x-X,y=p.y-Y,z=p.z-Z,u=x*x*x*(x*(x*6-15)+10),v=y*y*y*(y*(y*6-15)+10),w=z*z*z*(z*(z*6-15)+10);
    #define G(i,j,k) gr(hs(X+i,Y+j,Z+k),x-i,y-j,z-k)
    float a=G(0,0,0)+(G(1,0,0)-G(0,0,0))*u,b=G(0,1,0)+(G(1,1,0)-G(0,1,0))*u,c=G(0,0,1)+(G(1,0,1)-G(0,0,1))*u,d=G(0,1,1)+(G(1,1,1)-G(0,1,1))*u;
    #undef G
    a+=(b-a)*v;c+=(d-c)*v;return a+(c-a)*w;}
static float fbm(V p,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*noise(p);p=p*2.03f+V(17.1f,3.7f,9.2f);a*=.5f;}return s;}
static float cell(V p,float*id=0){int X=(int)floorf(p.x),Y=(int)floorf(p.y),Z=(int)floorf(p.z);float b=9;for(int k=-1;k<2;k++)for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){uint32_t h=hs(X+i,Y+j,Z+k);V q(X+i+(h&1023)/1023.f-p.x,Y+j+((h>>10)&1023)/1023.f-p.y,Z+k+((h>>20)&1023)/1023.f-p.z);float d=dot(q,q);if(d<b){b=d;if(id)*id=(h>>7&255)/255.f;}}return sqrtf(b);}
struct Rng{uint64_t s;uint32_t n(){s=s*6364136223846793005ull+1442695040888963407ull;uint32_t x=((s>>18)^s)>>27,r=s>>59;return(x>>r)|(x<<((-r)&31));}float f(){return (n()>>8)*(1.f/16777216.f);}};
struct Mesh{vector<float>v;vector<uint32_t>f;int mat;RTCScene sc;float seed;};
struct Inst{int mesh;float m[12];float im[9];bool flip;float tint[4];};
struct Set{ // everything about the water and the light from above
    float sig[3];float scat;float g;float up[3];float amb[3];float zc,zb;float time;float caus;float bounce;float sss;float bed;float fog0;float clampv;float amb_dn;float spare[7];};
struct Soa{alignas(64) float ax[128],ay[128],az[128],ex[128],ey[128],ez[128],q[128],l[128];};
struct Ceil{int n=0;float x0,y0,st;vector<float>v;};static thread_local const Ceil*CT=0;
struct World{Ceil ct;Soa so;RTCDevice dev;RTCScene top;vector<Mesh*>ms;vector<Inst>in;vector<float>li;int nl=0;Set s;OIDNDevice od=0;int T;};
extern "C"{
World*deep_new(){World*w=new World;w->dev=rtcNewDevice("threads=2");w->top=rtcNewScene(w->dev);w->T=max(1u,std::thread::hardware_concurrency());return w;}
int deep_mesh(World*w,int nv,const float*v,int nf,const uint32_t*f,int mat,float seed){Mesh*m=new Mesh;m->v.assign(v,v+(size_t)nv*12);m->v.resize((size_t)nv*12+4);m->f.assign(f,f+(size_t)nf*3);m->mat=mat;m->seed=seed;m->sc=rtcNewScene(w->dev);rtcSetSceneFlags(m->sc,RTC_SCENE_FLAG_COMPACT);rtcSetSceneBuildQuality(m->sc,RTC_BUILD_QUALITY_MEDIUM);RTCGeometry g=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,m->v.data(),0,48,nv);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,m->f.data(),0,12,nf);rtcCommitGeometry(g);rtcAttachGeometry(m->sc,g);rtcReleaseGeometry(g);rtcCommitScene(m->sc);w->ms.push_back(m);return w->ms.size()-1;}
void deep_free(World*w,int i){Mesh*m=w->ms[i];rtcReleaseScene(m->sc);m->sc=0;vector<float>().swap(m->v);vector<uint32_t>().swap(m->f);if(i==(int)w->ms.size()-1){delete m;w->ms.pop_back();}}
void deep_clear(World*w){rtcReleaseScene(w->top);w->top=rtcNewScene(w->dev);w->in.clear();}
int deep_inst(World*w,int mesh,const float*m,const float*tint){Inst I;I.mesh=mesh;memcpy(I.m,m,48);memcpy(I.tint,tint,16);float a=m[0],b=m[1],c=m[2],d=m[4],e=m[5],f=m[6],g=m[8],h=m[9],i=m[10],D=a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g),k=1/D;I.flip=D<0;float q[9]={(e*i-f*h)*k,(c*h-b*i)*k,(b*f-c*e)*k,(f*g-d*i)*k,(a*i-c*g)*k,(c*d-a*f)*k,(d*h-e*g)*k,(b*g-a*h)*k,(a*e-b*d)*k};memcpy(I.im,q,36);
    RTCGeometry G=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(G,w->ms[mesh]->sc);rtcSetGeometryTimeStepCount(G,1);rtcSetGeometryTransform(G,0,RTC_FORMAT_FLOAT3X4_ROW_MAJOR,m);rtcSetGeometryMask(G,(w->ms[mesh]->mat==7||w->ms[mesh]->mat==8)?2:1);rtcCommitGeometry(G);rtcAttachGeometryByID(w->top,G,w->in.size());rtcReleaseGeometry(G);w->in.push_back(I);return w->in.size()-1;}
void deep_commit(World*w){rtcCommitScene(w->top);}
void deep_lights(World*w,int n,const float*l){w->nl=n;w->li.assign(l,l+n*12);for(int i=0;i<min(n,128);i++){const float*p=l+12*i;V a(p),b(p+3),e=unit(b-a);w->so.ax[i]=a.x;w->so.ay[i]=a.y;w->so.az[i]=a.z;w->so.ex[i]=e.x;w->so.ey[i]=e.y;w->so.ez[i]=e.z;w->so.q[i]=len(b-a);w->so.l[i]=.25f*p[6]+.6f*p[7]+.15f*p[8];}}      // p0 p1 colour(per metre) radius _ _
void deep_set(World*w,const float*s){memcpy(&w->s,s,sizeof(Set));}
}
struct Hit{float t;int inst;int mat;V p,n,ng,o;float ao,cav,s,du,dv,e;const Inst*I;float seed;};
static bool trace(const World*w,V o,V d,float tn,float tf,Hit&h){
    RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=tf;r.ray.mask=-1;r.ray.flags=0;r.ray.time=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(w->top,&r);
    if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;h.t=r.ray.tfar;h.inst=r.hit.instID[0];const Inst&I=w->in[h.inst];const Mesh&m=*w->ms[I.mesh];const uint32_t*f=&m.f[r.hit.primID*3];float u=r.hit.u,v=r.hit.v,q=1-u-v;const float*a=&m.v[f[0]*12],*b=&m.v[f[1]*12],*c=&m.v[f[2]*12];float x[12];for(int i=0;i<12;i++)x[i]=a[i]*q+b[i]*u+c[i]*v;
    h.o=V(x);h.p=o+d*h.t;const float*M=I.im;V n(x+3);n=unit(V(M[0]*n.x+M[3]*n.y+M[6]*n.z,M[1]*n.x+M[4]*n.y+M[7]*n.z,M[2]*n.x+M[5]*n.y+M[8]*n.z));V g(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z);g=unit(V(M[0]*g.x+M[3]*g.y+M[6]*g.z,M[1]*g.x+M[4]*g.y+M[7]*g.z,M[2]*g.x+M[5]*g.y+M[8]*g.z));if(dot(g,d)>0)g=g*-1.f;if(dot(n,g)<0)n=n*-1.f;h.n=n;h.ng=g;h.ao=x[6];h.cav=x[7];h.s=x[8];h.du=x[9];h.dv=x[10];h.e=x[11];h.mat=m.mat;h.I=&I;h.seed=m.seed;return true;}
static inline bool blocked(const World*w,V o,V d,float tn,float tf){RTCRay r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=tn;r.tfar=tf;r.mask=1;r.flags=0;r.time=0;rtcOccluded1(w->top,&r);return r.tfar<0;}
struct Surf{V alb;V n;float rough,spec,trans;V emit;};
static float ceiling(const Set&s,float x,float y);
#include "stuff.h"
static Surf stuff_(const World*w,const Hit&h,V wo,float dist){
    if(h.mat!=6||h.I->tint[3]>-.5f)return stuff(w,h,wo,dist);Surf S;S.emit=V(0.f);S.alb=V(h.s,h.du,h.dv);S.n=h.n;S.rough=h.cav;S.spec=.045f;S.trans=h.e;if(dot(S.n,wo)<.02f)S.n=unit(S.n+wo*(.03f-dot(S.n,wo)));return S;}
static inline V onb(V n,float r1,float r2){float a=6.2831853f*r1,r=sqrtf(r2);V t=fabsf(n.x)>.5f?V(0,1,0):V(1,0,0);V u=unit(cross(t,n)),v=cross(n,u);return unit(u*(cosf(a)*r)+v*(sinf(a)*r)+n*sqrtf(max(0.f,1-r2)));}
static inline float hg(float c,float g){float q=1+g*g-2*g*c;return (1-g*g)/(12.566f*q*sqrtf(q));}
// light falling through the ice: how bright is the ceiling at this spot
static float ceiling_(const Set&s,float x,float y){V p(x*.16f,y*.16f,s.time*.03f);float a=fbm(p,3)*2;V q(x*.75f+a,y*.75f-a,s.time*.10f);float c=1-fabsf(noise(q))*2.6f;c=max(c,0.f);float c2=max(1-fabsf(noise(q*2.1f+V(3,1,0)))*2.8f,0.f);float pa=ss(-.30f,.45f,fbm(V(x*.055f+4,y*.055f,1),3)*2);return pa*(.35f+s.caus*(c*c*c*1.7f+c2*c2*c2*.8f));}
static float ceiling(const Set&s,float x,float y){if(CT&&CT->n){float u=(x-CT->x0)/CT->st,v=(y-CT->y0)/CT->st;int n=CT->n;if(u>=0&&v>=0&&u<n-1&&v<n-1){int i=(int)u,j=(int)v;u-=i;v-=j;const float*q=&CT->v[(size_t)j*n+i];return (q[0]*(1-u)+q[1]*u)*(1-v)+(q[n]*(1-u)+q[n+1]*u)*v;}}return ceiling_(s,x,y);}
static inline V air(const Set&s,V d){float k=cl(d.z*.5f+.5f);return V(s.amb)*(s.amb_dn+(1-s.amb_dn)*k*k*k);}
static inline float dens(const Set&s,V p){float b=expf(-max(p.z-s.zb,0.f)*.9f)*s.bed;return s.scat*(1+b)*max(.15f,1+1.7f*fbm(p*.45f+V(s.time*.05f,0,0),2)*1.6f);}
struct Pick{int i;float pdf;};
static V direct(const World*w,const Surf&S,const Hit&h,V wo,Rng&R,bool first){ // light from one string, chosen by how much it matters here
    int N=min(w->nl,128);if(!N)return V(0.f);const float*L=w->li.data();V o=h.p+h.ng*2e-3f;alignas(64) float cdf[128];const Soa&A=w->so;const int K=N;float tot=0,pk=1,sg=w->s.sig[1],px=h.p.x,py=h.p.y,pz=h.p.z,nx=S.n.x,ny=S.n.y,nz=S.n.z,lo=S.trans>0?.25f:0.f,ad=S.trans>0?0.f:.06f;
    #pragma GCC ivdep
    for(int k=0;k<K;k++){float rx=px-A.ax[k],ry=py-A.ay[k],rz=pz-A.az[k],q=A.q[k],t=rx*A.ex[k]+ry*A.ey[k]+rz*A.ez[k];t=t<0?0:t>q?q:t;float cx=A.ex[k]*t-rx,cy=A.ey[k]*t-ry,cz=A.ez[k]*t-rz,D=sqrtf(cx*cx+cy*cy+cz*cz+.01f),mx_=A.ex[k]*q*.5f-rx,my_=A.ey[k]*q*.5f-ry,mz_=A.ez[k]*q*.5f-rz,ml=sqrtf(mx_*mx_+my_*my_+mz_*mz_+1e-6f),f1=(mx_*nx+my_*ny+mz_*nz)/ml,f2=(cx*nx+cy*ny+cz*nz)/D,f=f1>f2?f1:f2;f=(f>lo?f:lo)+ad;float x=D*sg;cdf[k]=A.l[k]*f*q/(D*(D+q*.5f)*(1+x+.5f*x*x));}
    for(int k=0;k<K;k++){tot+=cdf[k];cdf[k]=tot;}
    if(tot<=0)return V(0.f);float u=R.f()*tot;int k=0;while(k<K-1&&cdf[k]<u)k++;float p=(cdf[k]-(k?cdf[k-1]:0))/tot;const float*l=L+12*k;V a(l),b(l+3),ab=b-a;float q=len(ab);V e=ab/q;float t0=dot(h.p-a,e);V c=a+e*t0-h.p;float D=max(len(c),.02f);float ta=atanf(-t0/D),tb=atanf((q-t0)/D),th=mix(ta,tb,R.f());float t=D*tanf(th);V x=c+e*t;float r=len(x);V wi=x/r;float D2=D*D+t*t;float pdf=D/((tb-ta)*D2)*p/pk;float sina=D/sqrtf(D2);V E=V(l+6)*(sina/(max(r*r,.0009f)*pdf))*vexp(V(w->s.sig)*-r);
    float nl=dot(S.n,wi),gl=dot(h.ng,wi);V out(0.f);
    if(gl>0){if(nl>-.2f){if(blocked(w,o,wi,1e-3f,r-.012f))return out;float wr=.12f;V d=S.alb*(cl((nl+wr)/(1+wr))/(3.1416f*(1+wr*.5f)));if(nl>0){V H=unit(wi+wo);float nh=cl(dot(S.n,H)),vh=cl(dot(wo,H)),nv=max(dot(S.n,wo),.05f),al=S.rough*S.rough,q2=nh*nh*(al*al-1)+1,Dg=al*al/(3.1416f*q2*q2),F=S.spec+(1-S.spec)*powf(1-vh,5),kk=(S.rough+1)*(S.rough+1)/8,G=1/((nv*(1-kk)+kk)*(nl*(1-kk)+kk)*4);d+=V(min(Dg*F*G,40.f)*nl);}out=E*d;}}
    else if(S.trans>0&&first){Hit x2;V in=h.p-h.ng*3e-3f;if(trace(w,in,wi,1e-3f,r-.01f,x2)){if(x2.inst!=h.inst)return out;if(x2.t<r-.02f&&blocked(w,x2.p+wi*2e-3f,wi,1e-3f,r-x2.t-.012f))return out;float th2=x2.t;V T=vexp(V(-14.f,-26.f,-52.f)*(th2/S.trans));out=E*S.alb*T*(.55f/3.1416f);}}
    return out;}
static V skylight(const World*w,const Surf&S,const Hit&h,Rng&R){const Set&s=w->s;V u=V(s.up);if(mx(u)<=0)return V(0.f);float a=6.2831853f*R.f(),r=sqrtf(R.f())*.34f;V d=unit(V(cosf(a)*r+.10f,sinf(a)*r,1));float nl=dot(d,S.n);if(nl<=0||dot(d,h.ng)<=0)return V(0.f);float H=max(s.zc-h.p.z,.01f)/d.z;if(blocked(w,h.p+h.ng*2e-3f,d,1e-3f,H*.98f))return V(0.f);V q=h.p+d*H;return u*S.alb*(nl/3.1416f*ceiling(s,q.x,q.y))*vexp(V(s.sig)*-H*.6f);}
static V water(const World*w,V o,V d,float tm,Rng&R){ // silt catching light between here and there
    const Set&s=w->s;V out(0.f);int N=w->nl;const float*L=w->li.data();
    if(N&&s.scat>0){N=min(N,128);alignas(64) float cdf[128];const Soa&A=w->so;const int K=N;float tot=0,pk=1,sg=s.sig[1],ox=o.x,oy=o.y,oz=o.z,dx=d.x,dy=d.y,dz=d.z;
        #pragma GCC ivdep
        for(int k=0;k<K;k++){float q=A.q[k],ex=A.ex[k],ey=A.ey[k],ez=A.ez[k],rx=ox-A.ax[k],ry=oy-A.ay[k],rz=oz-A.az[k],b=dx*ex+dy*ey+dz*ez,dd=dx*rx+dy*ry+dz*rz,ee=ex*rx+ey*ry+ez*rz,den=1-b*b+1e-5f,t=(b*ee-dd)/den;t=t<0?0:t>tm?tm:t;float u=ee+b*t;u=u<0?0:u>q?q:u;t=b*u-dd;t=t<0?0:t>tm?tm:t;float cx=rx+dx*t-ex*u,cy=ry+dy*t-ey*u,cz=rz+dz*t-ez*u,D=sqrtf(cx*cx+cy*cy+cz*cz)+.05f,x=(t+D)*sg;cdf[k]=A.l[k]*q/(D*(1+D)*(1+x+.5f*x*x+.16f*x*x*x));}
        for(int k=0;k<K;k++){tot+=cdf[k];cdf[k]=tot;}
        if(tot>0){float u=R.f()*tot;int k=0;while(k<K-1&&cdf[k]<u)k++;float p=(cdf[k]-(k?cdf[k-1]:0))/tot/pk;const float*l=L+12*k;V a(l),ab=V(l+3)-a;float q=len(ab);V e=ab/q,r=o-a;float b=dot(d,e),dd=dot(d,r),ee=dot(e,r),den=1-b*b;float t=den>1e-4f?(b*ee-dd)/den:0;t=min(max(t,0.f),tm);float c=min(max(dot(o+d*t-a,e),0.f),q);float D=len(o+d*t-a-e*c),wd=max(D,.04f);
            float t0=atanf(-c/wd),t1=atanf((q-c)/wd),x=c+wd*tanf(mix(t0,t1,R.f()));float pl=wd/((t1-t0)*(wd*wd+(x-c)*(x-c)));V Q=a+e*x;float tc=dot(Q-o,d);float Dq=max(len(o+d*tc-Q),.015f);float a0=atanf(-tc/Dq),a1=atanf((tm-tc)/Dq);float tt=tc+Dq*tanf(mix(a0,a1,R.f()));tt=min(max(tt,0.f),tm);float pt=Dq/((a1-a0)*(Dq*Dq+(tt-tc)*(tt-tc)));V P=o+d*tt,to=Q-P;float rr=len(to);V wi=to/max(rr,1e-5f);
            if(!blocked(w,P,wi,0.f,rr-.012f)){float sn=sqrtf(max(0.f,1-dot(wi,e)*dot(wi,e)));V T=vexp(V(s.sig)*-(tt+rr));out+=V(l+6)*T*(sn/max(rr*rr,2e-4f)*dens(s,P)*hg(dot(d,wi),s.g)/(p*pl*pt));}}}
    if(s.up[1]>0){float tf=min(tm,40.f);float x=R.f();float k=s.sig[1]*1.2f,nm=1-expf(-k*tf),t=-logf(1-x*nm)/k,pdf=k*expf(-k*t)/nm;V P=o+d*t;if(P.z<s.zc){V u=unit(V(.10f,0,1));float H=(s.zc-P.z)/u.z;if(!blocked(w,P,u,0.f,H*.98f)){V q=P+u*H;out+=V(s.up)*vexp(V(s.sig)*-(t+H*.6f))*(ceiling(s,q.x,q.y)*dens(s,P)*(.07f+.6f*hg(dot(d,u),.55f))/pdf);}}}
    return out;}
struct Cam{float p[3],R[9];float tw;float lens,focus;float clipn;float ox,oy;};
static V path(const World*w,V o,V d,Rng&R,float*aux,int bounces,float clipn){
    const Set&s=w->s;V out(0.f),T(1.f);float tn=clipn;
    for(int b=0;b<=bounces;b++){Hit h;bool ok=trace(w,o,d,tn,1e4f,h);float tm=ok?h.t:80.f;if(!ok&&s.zc>o.z&&d.z>1e-3f)tm=min(tm,(s.zc-o.z)/d.z);if(!ok&&d.z<-1e-3f&&s.zb<o.z)tm=min(tm,(o.z-s.zb+3)/-d.z);
        if(b==0){V f=water(w,o,d,tm,R);float m=mx(f);if(m>s.clampv)f=f*(s.clampv/m);out+=f;if(aux)aux[6]=ok?h.t:1e4f;}
        V Tr=vexp(V(s.sig)*-tm);out+=T*air(s,d)*(V(1.f)-Tr);if(!ok)break;
        T=T*Tr;Surf S=stuff_(w,h,d*-1.f,h.t);if(b==0&&aux){aux[0]=S.alb.x;aux[1]=S.alb.y;aux[2]=S.alb.z;aux[3]=S.n.x;aux[4]=S.n.y;aux[5]=S.n.z;}
        V c=direct(w,S,h,d*-1.f,R,b==0)+skylight(w,S,h,R)+S.emit;c=T*c;float m=mx(c),lim=b?s.clampv*.4f:s.clampv*8;if(m>lim)c=c*(lim/m);out+=c;
        if(b==bounces){out+=T*S.alb*air(s,S.n)*h.ao*.6f;break;}
        T=T*S.alb*s.bounce;d=onb(S.n,R.f(),R.f());if(dot(d,h.ng)<=0)d=d-h.ng*(2*dot(d,h.ng));o=h.p+h.ng*2e-3f;tn=0;}
    return out;}
extern "C"{
// col: h*w*3, aux: h*w*7 (colour, direction, distance)
void deep_render(World*w,const float*cam,int W,int H,int y0,int y1,int spp,int bounces,uint32_t seed,float*col,float*aux){
    const Cam&c=*(const Cam*)cam;V o(c.p),X(c.R),Y(c.R+3),Z(c.R+6);std::atomic<int>row{y0};vector<std::thread>th;
    if(w->s.up[1]>0){Ceil&q=w->ct;const int n=960;q.st=.10f;q.x0=o.x+Z.x*18-n*q.st*.5f;q.y0=o.y+Z.y*18-n*q.st*.5f;q.v.resize((size_t)n*n);q.n=0;std::atomic<int>r{0};vector<std::thread>t2;for(int t=0;t<w->T;t++)t2.emplace_back([&]{for(int j;(j=r++)<n;)for(int i=0;i<n;i++)q.v[(size_t)j*n+i]=ceiling_(w->s,q.x0+i*q.st,q.y0+j*q.st);});for(auto&t:t2)t.join();q.n=n;}else w->ct.n=0;
    for(int t=0;t<w->T;t++)th.emplace_back([&]{_mm_setcsr(_mm_getcsr()|0x8040);CT=&w->ct;for(int y;(y=row++)<y1;)for(int x=0;x<W;x++){Rng R;R.s=(uint64_t)(y*W+x)*0x9E3779B97F4A7C15ull+seed*0xD1B54A32D192ED03ull;R.n();R.n();V s(0.f);float A[7]={0,0,0,0,0,0,0},dm=1e9;
        for(int k=0;k<spp;k++){float px=(2*(x+R.f())/W-1)*c.tw+c.ox,py=(1-2*(y+R.f())/H)*c.tw*H/W+c.oy;V d=Z+X*px+Y*py;V oo=o;if(c.lens>0){float a=6.2831853f*R.f(),r=sqrtf(R.f())*c.lens;V f=o+d*c.focus;oo=o+X*(cosf(a)*r)+Y*(sinf(a)*r);d=f-oo;}d=unit(d);float q[7]={0,0,0,0,0,0,1e4f};V g=path(w,oo,d,R,q,bounces,c.clipn);if(g.x==g.x)s+=g;for(int i=0;i<6;i++)A[i]+=q[i];dm=min(dm,q[6]);}
        float*C=col+3*((size_t)y*W+x),*B=aux+7*((size_t)y*W+x);float k=1.f/spp;C[0]=s.x*k;C[1]=s.y*k;C[2]=s.z*k;for(int i=0;i<6;i++)B[i]=A[i]*k;B[6]=dm;}});
    for(auto&t:th)t.join();}
// light worked out on a small picture, put onto a big one without smearing it over the edges: every big dot looks through the scene once, and takes its light only from small dots that saw the same surface
void deep_sharpen(World*w,const float*cam,const float*lc,const float*la,int lw,int lh,const float*soft,int W,int H,float*col,float*aux){
    const Cam&c=*(const Cam*)cam;V o(c.p),X(c.R),Y(c.R+3),Z(c.R+6);std::atomic<int>row{0};vector<std::thread>th;float fx=W*.5f/c.tw;
    for(int t=0;t<w->T;t++)th.emplace_back([&]{_mm_setcsr(_mm_getcsr()|0x8040);for(int y;(y=row++)<H;)for(int x=0;x<W;x++){float px=(2*(x+.5f)/W-1)*c.tw+c.ox,py=(1-2*(y+.5f)/H)*c.tw*H/W+c.oy;V d=unit(Z+X*px+Y*py);Hit h;float z=1e4f;V n(0.f);if(trace(w,o,d,c.clipn>0?c.clipn:0.f,1e4f,h)){z=h.t;n=h.n;if(dot(n,d)>0)n=n*-1.f;}
        size_t i=(size_t)y*W+x;aux[7*i+6]=z;float vz=z*dot(d,Z),b=c.lens>0?c.lens*fabsf(1/vz-1/c.focus)*fx:0.f,ks=ss(.8f,2.6f,b);const float*S=soft+3*i;float u=(x+.5f)*lw/W-.5f,v=(y+.5f)*lh/H-.5f;int x0=(int)floorf(u),y0=(int)floorf(v);float s0=0,s1=0,s2=0,W_=0,best=1e9;const float*B=0;
        if(ks<1)for(int q=-1;q<3;q++)for(int p=-1;p<3;p++){int a=x0+p,e=y0+q;if(a<0||e<0||a>=lw||e>=lh)continue;size_t j=(size_t)e*lw+a;const float*A=la+7*j,*C=lc+3*j;float dz=fabsf(A[6]-z)/(.012f*z+.02f);if(z>9e3f&&A[6]>9e3f)dz=0;float f=(u-a)*(u-a)+(v-e)*(v-e),nn=z>9e3f?1.f:max(0.f,A[3]*n.x+A[4]*n.y+A[5]*n.z);float g=expf(-f*1.15f-min(dz*dz,40.f))*(.04f+nn*nn*nn*nn);s0+=g*C[0];s1+=g*C[1];s2+=g*C[2];W_+=g;float m=dz+f*.1f;if(m<best){best=m;B=C;}}
        float*O=col+3*i;if(ks>=1||!B){O[0]=S[0];O[1]=S[1];O[2]=S[2];}else{if(W_<1e-5f){s0=B[0];s1=B[1];s2=B[2];W_=1;}O[0]=mix(s0/W_,S[0],ks);O[1]=mix(s1/W_,S[1],ks);O[2]=mix(s2/W_,S[2],ks);}}});
    for(auto&t:th)t.join();}
// feel for the surface: from o along d.  out: place, direction, distance (or -1)
void deep_probe(World*w,int n,const float*q,float*out){for(int i=0;i<n;i++){Hit h;const float*r=q+6*i;float*o=out+7*i;if(trace(w,V(r),unit(V(r+3)),0,1e4f,h)){o[0]=h.p.x;o[1]=h.p.y;o[2]=h.p.z;o[3]=h.n.x;o[4]=h.n.y;o[5]=h.n.z;o[6]=h.t;}else o[6]=-1;}}
// work out what every point of a mesh is made of, once.  world: also move it to its place.  out: place, direction (with its fine relief), shade, roughness, colour, glow-through
void deep_bake(World*w,int mesh,const float*m,const float*tint,int world,float*out){
    const Mesh&M=*w->ms[mesh];int n=(M.v.size()-4)/12;Inst I;I.mesh=mesh;memcpy(I.m,m,48);memcpy(I.tint,tint,16);{float a=m[0],b=m[1],c=m[2],d=m[4],e=m[5],f=m[6],g=m[8],h=m[9],i=m[10],D=a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g),k=1/D;float q[9]={(e*i-f*h)*k,(c*h-b*i)*k,(b*f-c*e)*k,(f*g-d*i)*k,(a*i-c*g)*k,(c*d-a*f)*k,(d*h-e*g)*k,(b*g-a*h)*k,(a*e-b*d)*k};memcpy(I.im,q,36);}
    std::atomic<int>c{0};vector<std::thread>th;for(int t=0;t<w->T;t++)th.emplace_back([&]{for(int b;(b=c++)<n/4096+1;)for(int i=b*4096;i<min(n,(b+1)*4096);i++){const float*x=&M.v[(size_t)i*12];Hit h;h.t=0;h.inst=0;h.mat=M.mat;h.o=V(x);h.p=V(m[0]*x[0]+m[1]*x[1]+m[2]*x[2]+m[3],m[4]*x[0]+m[5]*x[1]+m[6]*x[2]+m[7],m[8]*x[0]+m[9]*x[1]+m[10]*x[2]+m[11]);const float*q=I.im;h.n=unit(V(q[0]*x[3]+q[3]*x[4]+q[6]*x[5],q[1]*x[3]+q[4]*x[4]+q[7]*x[5],q[2]*x[3]+q[5]*x[4]+q[8]*x[5]));h.ng=h.n;h.ao=x[6];h.cav=x[7];h.s=x[8];h.du=x[9];h.dv=x[10];h.e=x[11];h.I=&I;h.seed=M.seed;Surf S=stuff(w,h,h.n,0);V N=S.n,P=h.p;if(!world){P=h.o;N=unit(V(m[0]*N.x+m[4]*N.y+m[8]*N.z,m[1]*N.x+m[5]*N.y+m[9]*N.z,m[2]*N.x+m[6]*N.y+m[10]*N.z));}float*o=out+(size_t)i*12;o[0]=P.x;o[1]=P.y;o[2]=P.z;o[3]=N.x;o[4]=N.y;o[5]=N.z;o[6]=h.ao;o[7]=S.rough;o[8]=S.alb.x;o[9]=S.alb.y;o[10]=S.alb.z;o[11]=S.trans;}});for(auto&t:th)t.join();}
void deep_clean(World*w,int W,int H,float*col,float*aux,int quality){
    if(!w->od){w->od=oidnNewDevice(OIDN_DEVICE_TYPE_CPU);oidnSetDeviceInt(w->od,"numThreads",w->T);oidnSetDeviceBool(w->od,"setAffinity",false);oidnCommitDevice(w->od);}
    OIDNFilter f=oidnNewFilter(w->od,"RT");size_t n=(size_t)W*H;OIDNBuffer c=oidnNewBuffer(w->od,n*12),a=oidnNewBuffer(w->od,n*28);memcpy(oidnGetBufferData(c),col,n*12);memcpy(oidnGetBufferData(a),aux,n*28);oidnSetFilterImage(f,"color",c,OIDN_FORMAT_FLOAT3,W,H,0,0,0);oidnSetFilterImage(f,"albedo",a,OIDN_FORMAT_FLOAT3,W,H,0,28,0);oidnSetFilterImage(f,"normal",a,OIDN_FORMAT_FLOAT3,W,H,12,28,0);oidnSetFilterImage(f,"output",c,OIDN_FORMAT_FLOAT3,W,H,0,0,0);oidnSetFilterBool(f,"hdr",true);oidnSetFilterInt(f,"quality",quality==2?OIDN_QUALITY_HIGH:quality==1?OIDN_QUALITY_BALANCED:OIDN_QUALITY_FAST);oidnCommitFilter(f);oidnExecuteFilter(f);const char*e;if(oidnGetDeviceError(w->od,&e)!=OIDN_ERROR_NONE)fprintf(stderr,"cleaner: %s\n",e);memcpy(col,oidnGetBufferData(c),n*12);oidnReleaseBuffer(c);oidnReleaseBuffer(a);oidnReleaseFilter(f);}
// glowing threads, painted over the picture with the right thickness, softness and depth.  l: p0 p1 colour0 colour1 radius fade _ _ (16)
void deep_threads(const float*cam,int W,int H,int n,const float*l,const float*sig,const float*aux,float*out,float minpx){
    const Cam&c=*(const Cam*)cam;V o(c.p),X(c.R),Y(c.R+3),Z(c.R+6);float fx=W*.5f/c.tw;int T=max(1u,std::thread::hardware_concurrency());vector<std::thread>th;
    for(int t=0;t<T;t++)th.emplace_back([&,t]{int ya=H*t/T,yb=H*(t+1)/T;for(int i=0;i<n;i++){const float*q=l+16*i;V a=V(q)-o,b=V(q+3)-o;V A(dot(a,X),dot(a,Y),dot(a,Z)),B(dot(b,X),dot(b,Y),dot(b,Z));V ca(q+6),cb(q+9);float r=q[12],near=.03f;if(A.z<near&&B.z<near)continue;if(A.z<near){float k=(near-A.z)/(B.z-A.z);A=mix(A,B,k);ca=mix(ca,cb,k);}else if(B.z<near){float k=(near-B.z)/(A.z-B.z);B=mix(B,A,k);cb=mix(cb,ca,k);}
        float ax=W*.5f+fx*(A.x/A.z-c.ox),ay=H*.5f-fx*(A.y/A.z-c.oy),bx=W*.5f+fx*(B.x/B.z-c.ox),by=H*.5f-fx*(B.y/B.z-c.oy);float wa=r*fx/A.z,wb=r*fx/B.z;auto coc=[&](float z){return c.lens>0?c.lens*fabsf(1/z-1/c.focus)*fx:0.f;};float ga=coc(A.z),gb=coc(B.z);float Wa=max(sqrtf(wa*wa+ga*ga*.8f),minpx),Wb=max(sqrtf(wb*wb+gb*gb*.8f),minpx);float m=max(Wa,Wb)*2.2f+1;int y0=max(ya,(int)floorf(min(ay,by)-m)),y1=min(yb-1,(int)ceilf(max(ay,by)+m));if(y0>y1)continue;int x0=max(0,(int)floorf(min(ax,bx)-m)),x1=min(W-1,(int)ceilf(max(ax,bx)+m));if(x0>x1)continue;
        float dx=bx-ax,dy=by-ay,dd=dx*dx+dy*dy+1e-9f,L=sqrtf(dd);if(q[13]>0){ /* a mote: round, and soft when it is out of focus */ for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f-ax,py=y+.5f-ay,d2=px*px+py*py;if(d2>m*m)continue;const float*B7=aux+7*((size_t)y*W+x);if(A.z>B7[6])continue;float rr=sqrtf(d2)/Wa;float g=ga>1.2f*wa&&Wa>2?ss(1.15f,.85f,rr)*(.75f+.45f*rr*rr):expf(-rr*rr*1.4f);V Tt=vexp(V(sig)*-A.z);V col=ca*Tt*(g*(wa*wa)/(Wa*Wa));float*O=out+3*((size_t)y*W+x);O[0]+=col.x;O[1]+=col.y;O[2]+=col.z;}continue;}float iz0=1/A.z,iz1=1/B.z;
        for(int y=y0;y<=y1;y++){float xa=x0,xb=x1;if(fabsf(dy)>1e-3f){float s=m*L/fabsf(dy),xc=ax+dx*(y+.5f-ay)/dy;xa=max(xa,floorf(xc-s-1));xb=min(xb,ceilf(xc+s+1));}
            for(int x=(int)xa;x<=(int)xb;x++){float px=x+.5f-ax,py=y+.5f-ay,k=(px*dx+py*dy)/dd;if(k<-0.5f/L||k>1+.5f/L)continue;float kc=cl(k);float ds=fabsf(px*dy-py*dx)/L;float iz=mix(iz0,iz1,kc),z=1/iz;float kw=kc*iz1/iz;float w=mix(Wa,Wb,kc);if(ds>w*2.2f+.5f)continue;const float*B7=aux+7*((size_t)y*W+x);float fz=B7[6];{float vx=(2*(x+.5f)/W-1)*c.tw+c.ox,vy=(1-2*(y+.5f)/H)*c.tw*H/W+c.oy;fz/=sqrtf(1+vx*vx+vy*vy);}
                if(z>fz+.015f)continue;float g=expf(-ds*ds/(w*w)*1.4f);float cov=g*(mix(wa,wb,kc)+.0f)/w;float e=cl(k*L+.5f)*cl((1-k)*L+.5f);V col=mix(ca,cb,kw)*(cov*cl(e));V Tt=vexp(V(sig)*-z);col=col*Tt;float*O=out+3*((size_t)y*W+x);O[0]+=col.x;O[1]+=col.y;O[2]+=col.z;}}}});
    for(auto&t:th)t.join();}
}
