// the sculptor: carves a solid out of soft tubes and lumps, weathers its surface, and gives back a mesh.
// a "tube" is a row of stations: centre, direction, two cross directions, half width, half height, squareness. everything organic can be built from them.
#include <cmath>
#include <vector>
#include <cstring>
#include <algorithm>
#include <thread>
#include <atomic>
#include <cstdint>
using std::min; using std::max; using std::vector;
struct V{float x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,float k){return{a.x*k,a.y*k,a.z*k};}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline float len(V a){return sqrtf(dot(a,a));}
static inline V unit(V a){return a*(1.f/(len(a)+1e-12f));}
static inline uint32_t hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline float gr(uint32_t h,float x,float y,float z){h&=15;float u=h<8?x:y,v=h<4?y:(h==12||h==14)?x:z;return((h&1)?-u:u)+((h&2)?-v:v);}
static float noise(float x,float y,float z){
    int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z);x-=X;y-=Y;z-=Z;float u=x*x*x*(x*(x*6-15)+10),v=y*y*y*(y*(y*6-15)+10),w=z*z*z*(z*(z*6-15)+10);
    #define G(i,j,k) gr(hs(X+i,Y+j,Z+k),x-i,y-j,z-k)
    float a=G(0,0,0)+(G(1,0,0)-G(0,0,0))*u,b=G(0,1,0)+(G(1,1,0)-G(0,1,0))*u,c=G(0,0,1)+(G(1,0,1)-G(0,0,1))*u,d=G(0,1,1)+(G(1,1,1)-G(0,1,1))*u;
    #undef G
    a+=(b-a)*v;c+=(d-c)*v;return a+(c-a)*w;}
static float fbm(V p,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*noise(p.x,p.y,p.z);p=p*2.03f+V{17.1f,3.7f,9.2f};a*=.5f;}return s;}
static float cell(V p){int X=(int)floorf(p.x),Y=(int)floorf(p.y),Z=(int)floorf(p.z);float b=9;for(int k=-1;k<2;k++)for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){uint32_t h=hs(X+i,Y+j,Z+k);V q={X+i+(h&1023)/1023.f-p.x,Y+j+((h>>10)&1023)/1023.f-p.y,Z+k+((h>>20)&1023)/1023.f-p.z};b=min(b,dot(q,q));}return sqrtf(b);}
struct St{V c,t,u,v;float a,b,n,s;};                    // 16 floats
struct Pr{int type,op,i0,n;float k,skin,ends,pad;V lo,hi;};       // type 0 tube, 1 lump.  op 0 add, 1 cut.  skin: how weathered.  ends: how spongy its ends are
struct Hit{float d;float s,du,dv,e;int p;};
static inline float cross_d(float x,float y,float a,float b,float n){
    float X=fabsf(x)/a,Y=fabsf(y)/b,r,gx,gy;
    if(n<2.05f){r=sqrtf(X*X+Y*Y)+1e-6f;gx=X/(r*a);gy=Y/(r*b);}
    else{float xn=powf(X+1e-6f,n-1),yn=powf(Y+1e-6f,n-1);r=powf(xn*X+yn*Y+1e-12f,1/n);float q=powf(r+1e-6f,1-n);gx=q*xn/a;gy=q*yn/b;}
    float g=sqrtf(gx*gx+gy*gy);g=max(g,.5f/max(a,b));return (r-1)/g;}
static Hit tube(const Pr&P,const St*S,V p){
    Hit o;o.d=1e9;o.p=0;o.s=o.du=o.dv=o.e=0;const St*q=S+P.i0;
    if(P.type==1){const St&s=q[0];V r=p-s.c;float x=dot(r,s.u)/s.a,y=dot(r,s.v)/s.b,z=dot(r,s.t)/s.n;float k0=sqrtf(x*x+y*y+z*z)+1e-6f,gx=x/s.a,gy=y/s.b,gz=z/s.n,k1=sqrtf(gx*gx+gy*gy+gz*gz)+1e-6f;float mn=min(s.a,min(s.b,s.n));o.d=k0<.3f?-mn*(1-k0):(k0-1)*k0/k1;o.d=max(o.d,-mn);o.s=dot(r,s.t);o.du=dot(r,s.u);o.dv=dot(r,s.v);o.e=1;return o;}
    for(int j=0;j<P.n-1;j++){const St&A=q[j],&B=q[j+1];V d=B.c-A.c;float dd=dot(d,d)+1e-12f,h=dot(p-A.c,d)/dd;
        // the joint planes follow the station directions, so bends stay clean
        float ha=dot(p-A.c,A.t),hb=dot(p-B.c,B.t);if(j>0&&ha<0&&j<P.n-1)continue;if(j<P.n-2&&hb>0)continue;
        float hh=(ha-hb)>1e-6f?ha/(ha-hb):h;hh=min(max(hh,0.f),1.f);V c=A.c+d*hh,u=A.u+(B.u-A.u)*hh,v=A.v+(B.v-A.v)*hh,r=p-c;float iu=1.f/(len(u)+1e-9f),iv=1.f/(len(v)+1e-9f),x=dot(r,u)*iu,y=dot(r,v)*iv,a=A.a+(B.a-A.a)*hh,b=A.b+(B.b-A.b)*hh,n=A.n+(B.n-A.n)*hh,e=cross_d(x,y,a,b,n);
        if(j==0&&ha<0)e=e>0?sqrtf(e*e+ha*ha):-ha;else if(j==P.n-2&&hb>0)e=e>0?sqrtf(e*e+hb*hb):hb;
        if(e<o.d){o.d=e;o.s=A.s+(B.s-A.s)*hh;o.du=x;o.dv=y;float f=(j+hh)/(P.n-1);o.e=max(0.f,1-min(f,1-f)*5.f);}}
    if(o.d>1e8)o.d=len(p-q[P.n/2].c);
    return o;}
struct Weather{float lump,lumpf,stri,strif,stril,pit,pitf,chip,chipf,sym,crack,crackf,seed,p0,p1,p2;};
struct Model{const Pr*P;int np;const St*S;Weather w;};
static inline float smin(float a,float b,float k,float&m){if(k<=1e-5f){m=b<a?1:0;return min(a,b);}float h=max(k-fabsf(a-b),0.f)/k;m=b<a?1-h*h*.5f:h*h*.5f;return min(a,b)-h*h*k*.25f;}
static float base(const Model&M,V p,const int*L,int nl,Hit*best){
    float y=p.y;if(M.w.sym>0)p.y=sqrtf(y*y+M.w.sym*M.w.sym);
    float d=1e9;Hit b;b.d=1e9;b.s=b.du=b.dv=b.e=0;b.p=0;float bd=1e9;
    for(int i=0;i<nl;i++){const Pr&q=M.P[L[i]];Hit h=tube(q,M.S,p);float m;if(q.op==0){d=smin(d,h.d,q.k,m);if(h.d<bd){bd=h.d;b=h;b.p=L[i];}}else{float dn=-smin(-d,h.d,q.k,m);d=dn;}}
    if(best){*best=b;}
    return d;}
static float full(const Model&M,V p,const int*L,int nl,float*att){
    Hit b;float d=base(M,p,L,nl,&b);if(att){att[0]=b.s;att[1]=b.du;att[2]=b.dv;att[3]=b.e;}
    const Weather&w=M.w;if(fabsf(d)>.12f)return d;const Pr&q=M.P[b.p];float sk=q.skin,e=b.e*q.ends;V s=p+V{w.seed,w.seed*.37f,-w.seed*.61f};
    float x=0;x+=w.lump*fbm(s*w.lumpf,3)*2.f;
    V f={b.s*w.stril+b.p*3.1f+w.seed,b.du*w.strif,b.dv*w.strif};float st=fbm(f,3);x+=w.stri*(fabsf(st)*2.2f-.5f)*(1-.8f*e);
    if(w.pit>0){float den=.5f+.5f*noise(s.x*3,s.y*3,s.z*3)*2;den=min(max(den*.6f+e*.9f,0.f),1.2f);float c=cell(s*w.pitf);x+=w.pit*max(0.f,1-c*2.3f)*den;c=cell(s*(w.pitf*2.1f));x+=w.pit*.45f*max(0.f,1-c*2.f)*den;}
    if(w.chip>0){float c=fbm(s*w.chipf,4);x+=w.chip*max(0.f,c-.10f)*6.f;}
    if(w.crack>0){V g={b.s*w.crackf*.22f+b.p*7.7f,b.du*w.crackf,b.dv*w.crackf};float c=fabsf(noise(g.x,g.y,g.z)+.35f*noise(g.x*3.1f,g.y*3.1f,g.z*3.1f));float mk=max(0.f,noise(s.x*2.1f+5,s.y*2.1f,s.z*2.1f)+.12f);x+=w.crack*max(0.f,1-c*30.f)*min(mk*4,1.f);V g2={b.s*w.crackf*.5f+b.p*3.3f,b.du*w.crackf*2.7f,b.dv*w.crackf*2.7f};c=fabsf(noise(g2.x+9,g2.y,g2.z)+.4f*noise(g2.x*2.7f,g2.y*2.7f,g2.z*2.7f));x+=w.crack*.40f*max(0.f,1-c*22.f)*min(max(0.f,noise(s.x*3.7f,s.y*3.7f+2,s.z*3.7f)+.02f)*5,1.f);}
    return d+x*sk;}
template<class F>static void par(int n,F f){int T=max(1u,std::thread::hardware_concurrency());std::atomic<int>c{0};vector<std::thread>t;for(int i=0;i<T;i++)t.emplace_back([&]{for(int k;(k=c++)<n;)f(k);});for(auto&x:t)x.join();}
struct Out{vector<float>v;vector<uint32_t>f;};
extern "C"{
// returns a handle; sizes in o[0..1]
void*sculpt(int np,const int*pi,const float*pf,int ns,const float*st,const float*wea,const float*lo,const float*hi,float h,int*o){
    vector<Pr>P(np);for(int i=0;i<np;i++){P[i].type=pi[4*i];P[i].op=pi[4*i+1];P[i].i0=pi[4*i+2];P[i].n=pi[4*i+3];P[i].k=pf[4*i];P[i].skin=pf[4*i+1];P[i].ends=pf[4*i+2];}
    Model M;M.P=P.data();M.np=np;M.S=(const St*)st;memcpy(&M.w,wea,sizeof(Weather));V L={lo[0],lo[1],lo[2]};int nx=(int)((hi[0]-lo[0])/h)+2,ny=(int)((hi[1]-lo[1])/h)+2,nz=(int)((hi[2]-lo[2])/h)+2;const int B=8;int bx=nx/B+1,by=ny/B+1,bz=nz/B+1;nx=bx*B;ny=by*B;nz=bz*B;
    vector<float>D((size_t)nx*ny*nz,1e3f);vector<vector<int>>LL((size_t)bx*by*bz);float hd=h*B*.5f*1.7321f;
    par(bz*by,[&](int q){int k=q/by,j=q%by;vector<int>all(np);for(int i=0;i<np;i++)all[i]=i;
        for(int i=0;i<bx;i++){V c=L+V{(i+.5f)*B*h,(j+.5f)*B*h,(k+.5f)*B*h};V cs=c;if(M.w.sym>0)cs.y=sqrtf(c.y*c.y+M.w.sym*M.w.sym);float d=1e9;vector<float>dd(np);for(int a=0;a<np;a++){dd[a]=tube(P[a],M.S,cs).d;if(P[a].op==0)d=min(d,dd[a]);}
            float df=base(M,c,all.data(),np,0);float mar=hd*1.5f+.05f;if(df>mar)continue;if(df<-mar)  {for(int z=0;z<B;z++)for(int y=0;y<B;y++)for(int x=0;x<B;x++)D[(size_t)(k*B+z)*ny*nx+(size_t)(j*B+y)*nx+i*B+x]=-1;continue;}
            auto&l=LL[(size_t)k*by*bx+j*bx+i];for(int a=0;a<np;a++)if(P[a].op==1?dd[a]<mar*1.6f+P[a].k:dd[a]<max(d,0.f)+mar*1.8f+P[a].k)l.push_back(a);
            for(int z=0;z<B;z++)for(int y=0;y<B;y++)for(int x=0;x<B;x++)D[(size_t)(k*B+z)*ny*nx+(size_t)(j*B+y)*nx+i*B+x]=full(M,L+V{(i*B+x)*h,(j*B+y)*h,(k*B+z)*h},l.data(),l.size(),0);}});
    // one point in every cell the surface passes through, one square across every edge it cuts
    vector<int>id((size_t)nx*ny*nz,-1);vector<V>pos;vector<int>blk;
    auto at=[&](int x,int y,int z)->float{return D[(size_t)z*ny*nx+(size_t)y*nx+x];};
    for(int z=0;z<nz-1;z++)for(int y=0;y<ny-1;y++)for(int x=0;x<nx-1;x++){float c[8];int m=0;for(int i=0;i<8;i++){c[i]=at(x+(i&1),y+((i>>1)&1),z+(i>>2));m|=(c[i]<0)<<i;}if(m==0||m==255)continue;V s={0,0,0};int n=0;
        static const int E[12][2]={{0,1},{2,3},{4,5},{6,7},{0,2},{1,3},{4,6},{5,7},{0,4},{1,5},{2,6},{3,7}};
        for(auto&e:E){float a=c[e[0]],b=c[e[1]];if((a<0)==(b<0))continue;float t=a/(a-b);V p={(float)(e[0]&1),(float)((e[0]>>1)&1),(float)(e[0]>>2)},q={(float)(e[1]&1),(float)((e[1]>>1)&1),(float)(e[1]>>2)};s=s+p+(q-p)*t;n++;}
        s=s*(1.f/n);id[(size_t)z*ny*nx+(size_t)y*nx+x]=pos.size();pos.push_back(L+V{x+s.x,y+s.y,z+s.z}*h);blk.push_back((z/B)*by*bx+(y/B)*bx+x/B);}
    Out*O=new Out;auto&F=O->f;auto ID=[&](int x,int y,int z){return id[(size_t)z*ny*nx+(size_t)y*nx+x];};
    for(int z=1;z<nz-1;z++)for(int y=1;y<ny-1;y++)for(int x=1;x<nx-1;x++){bool a=at(x,y,z)<0;
        auto quad=[&](int p,int q,int r,int s,bool fl){if(p<0||q<0||r<0||s<0)return;if(fl)std::swap(q,s);uint32_t t[6]={(uint32_t)p,(uint32_t)q,(uint32_t)r,(uint32_t)p,(uint32_t)r,(uint32_t)s};F.insert(F.end(),t,t+6);};
        if(a!=(at(x+1,y,z)<0))quad(ID(x,y-1,z-1),ID(x,y,z-1),ID(x,y,z),ID(x,y-1,z),!a);
        if(a!=(at(x,y+1,z)<0))quad(ID(x-1,y,z-1),ID(x-1,y,z),ID(x,y,z),ID(x,y,z-1),!a);
        if(a!=(at(x,y,z+1)<0))quad(ID(x-1,y-1,z),ID(x,y-1,z),ID(x,y,z),ID(x-1,y,z),!a);}
    int nv=pos.size();O->v.resize((size_t)nv*12);vector<int>all(np);for(int i=0;i<np;i++)all[i]=i;
    par(nv/512+1,[&](int b){for(int i=b*512;i<min(nv,(b+1)*512);i++){V p=pos[i];auto&l0=LL[blk[i]];const int*l=l0.size()?l0.data():all.data();int nl=l0.size()?l0.size():np;float at[4];float e=h*.6f;
        for(int r=0;r<2;r++){V g={full(M,p+V{e,0,0},l,nl,0)-full(M,p-V{e,0,0},l,nl,0),full(M,p+V{0,e,0},l,nl,0)-full(M,p-V{0,e,0},l,nl,0),full(M,p+V{0,0,e},l,nl,0)-full(M,p-V{0,0,e},l,nl,0)};float G=len(g)/(2*e)+1e-6f;float d=full(M,p,l,nl,at);V n=unit(g);if(r==0){p=p-n*min(max(d/max(G,.5f),-.5f*h),.5f*h);}else{
            float ao=0,sc=1,dl=.012f;for(int q=1;q<=5;q++){float t=dl*q*q*.5f+h;ao+=max(0.f,t-full(M,p+n*t,l,nl,0))/t*sc;sc*=.75f;}
            float cv=(full(M,p+n*(2*h),l,nl,0)-2*h)-(full(M,p-n*(2*h),l,nl,0)+2*h);float*v=&O->v[(size_t)i*12];v[0]=p.x;v[1]=p.y;v[2]=p.z;v[3]=n.x;v[4]=n.y;v[5]=n.z;v[6]=min(max(1-ao*.42f,0.f),1.f);v[7]=min(max(.5f+cv*18.f,0.f),1.f);v[8]=at[0];v[9]=at[1];v[10]=at[2];v[11]=at[3];}}}});
    o[0]=nv;o[1]=F.size()/3;return O;}
void sculpt_get(void*h,float*v,uint32_t*f){Out*O=(Out*)h;memcpy(v,O->v.data(),O->v.size()*4);memcpy(f,O->f.data(),O->f.size()*4);delete O;}
}
