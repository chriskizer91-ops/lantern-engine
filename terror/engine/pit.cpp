// the painter with one thing added: square holes in the ground that can move. the painter itself (wood.cpp) is not touched.
#include <embree4/rtcore.h>
static void attach8(RTCScene s,RTCGeometry G,unsigned id);          // blocks are cut by the holes too, so they ask us before they go in
#define rtcAttachGeometryByID(s,G,id) attach8(s,G,id)
#include "wood8.cpp"        // wood.cpp with one line changed, written by pit.py
#undef rtcAttachGeometryByID
struct Pit{float c[3];float x[3];float y[3];float z[3];float top;float s[2];};      // a box: middle of its mouth, three directions (each as long as half its size), how far above the mouth small things are cut
static Pit PIT[8];static int NPIT=0;static vector<float>ROOT;                       // ROOT: where each face's plant or stone stands (x z), 1e9 for the ground itself
struct Beam{float c[3];float d[3];float r;float wob;float near_;float seed;};static Beam BEAM[8];static int NBEAM=0;   // a gap in the leaves: along d from c, r wide, everything further off than near_ lets the sun through
static inline bool inside(const Pit&q,V p,float top){V d=p-V(q.c),X(q.x),Y(q.y),Z(q.z);float a=dot(d,X)/dot(X,X),c=dot(d,Z)/dot(Z,Z);if(fabsf(a)>1||fabsf(c)>1)return false;float b=dot(d,Y)/len(Y);return b<top&&b>-2*len(Y);}
static void filt8(const RTCFilterFunctionNArguments*a){filt(a);if(!a->valid[0]||MODE==2||(!NPIT&&!(NBEAM&&MODE==1)))return;World*w=(World*)a->geometryUserPtr;const RTCRay*r=(const RTCRay*)a->ray;const RTCHit*h=(const RTCHit*)a->hit;V p(r->org_x+r->dir_x*r->tfar,r->org_y+r->dir_y*r->tfar,r->org_z+r->dir_z*r->tfar);size_t f=(h->geomID?w->nsolid:0)+h->primID;
    if(MODE==1)for(int i=0;i<NBEAM;i++){const Beam&b=BEAM[i];V D(b.d);if(r->dir_x*D.x+r->dir_y*D.y+r->dir_z*D.z<.985f)continue;V q=p-V(b.c);float t=dot(q,D);if(t<b.near_)continue;V e=q-D*t;float l=len(e);if(l>b.r*1.6f)continue;V u=unit(cross(D,V(0,1,.01f))),v=cross(u,D);float an=atan2f(dot(e,v),dot(e,u));float k=b.r*(1+b.wob*(sinf(an*3+b.seed)*.5f+sinf(an*5+b.seed*2.3f)*.3f+sinf(an*9+b.seed*5.1f)*.2f));if(l<k){a->valid[0]=0;return;}}
    for(int i=0;i<NPIT;i++){const Pit&q=PIT[i];if(inside(q,p,q.top)){a->valid[0]=0;return;}if(f*2<ROOT.size()&&ROOT[f*2]<1e8f){V o(ROOT[f*2],q.c[1],ROOT[f*2+1]);V d=o-V(q.c),X(q.x),Z(q.z);X.y=Z.y=0;float m=1.f;if(fabsf(dot(d,X)/dot(X,X))<m&&fabsf(dot(d,Z)/dot(Z,Z))<m){a->valid[0]=0;return;}}}}
static void filtc(const RTCFilterFunctionNArguments*a){if(!a->valid[0]||!NPIT)return;const RTCRay*r=(const RTCRay*)a->ray;V p(r->org_x+r->dir_x*r->tfar,r->org_y+r->dir_y*r->tfar,r->org_z+r->dir_z*r->tfar);for(int i=0;i<NPIT;i++)if(inside(PIT[i],p,PIT[i].s[0])){a->valid[0]=0;return;}}
static void attach8(RTCScene s,RTCGeometry G,unsigned id){if(id>=8&&id<20){rtcSetGeometryIntersectFilterFunction(G,filtc);rtcSetGeometryOccludedFilterFunction(G,filtc);rtcCommitGeometry(G);}rtcAttachGeometryByID(s,G,id);}
extern "C"{
void pit_ready(World*w,int nf,const float*root){ROOT.assign(root,root+(size_t)nf*2);for(int g=0;g<2;g++){RTCGeometry G=rtcGetGeometry(w->stat,g);rtcSetGeometryIntersectFilterFunction(G,filt8);rtcSetGeometryOccludedFilterFunction(G,filt8);rtcCommitGeometry(G);}rtcCommitScene(w->stat);}
void pit_beams(int n,const Beam*q){NBEAM=n;for(int i=0;i<n&&i<8;i++)BEAM[i]=q[i];}
void pit_set(int n,const Pit*q){NPIT=n;for(int i=0;i<n&&i<8;i++)PIT[i]=q[i];}
}
