"""makes my wood.cpp out of the painter's own: adds strands (fur, moss, needles) as real round hairs, light that seeps through fur, and drifting haze"""
import sys
P='/tmp/claude-0/s/342291951561/scratchpad/painter/terror/engine/wood.cpp';s=open(P).read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]
    s=s.replace(a,b) if n==0 else s.replace(a,b,n)
r('const float*cube;int cid;V T,B;float rough,emi;};','const float*cube;int cid;V T,B;float rough,emi;bool hair=false;float plant=0,rad=0;};')
r('struct World{RTCDevice dev;','''// hairs: k points each. cv: x y z radius. at (16 a hair): colour at the root 3, colour at the tip 3, way out of the skin 3, roughness, plant 0..1, glow, light that lies there 3, _
struct Strand{vector<float>cv,at;vector<uint32_t>ib;int k=0;bool on=false;};
struct World{Strand st[8];RTCDevice dev;''')
r('static thread_local int MODE=0;','''static thread_local int MODE=0;
static thread_local int HM=0,HC=0,HMAX=14;   // HM 1: hairs do not stop this ray, they are only counted
static void hfilt(const RTCFilterFunctionNArguments*a){if(!a->valid[0]||!HM)return;if(++HC<HMAX)a->valid[0]=0;}''')
r('// blocks that fly\nvoid wood_loose','''// many hairs. id 40+slot
void wood_strands(World*w,int slot,int n,int k,const float*cv,const float*at){int id=40+slot;Strand&S=w->st[slot];if(S.on)rtcDetachGeometry(w->top,id);S.on=false;if(!n)return;S.k=k;S.cv.assign(cv,cv+(size_t)n*k*4);S.cv.resize((size_t)n*k*4+4);if(at)S.at.assign(at,at+(size_t)n*16);
    if(S.ib.size()!=(size_t)n*(k-1)){S.ib.resize((size_t)n*(k-1));for(size_t i=0;i<(size_t)n;i++)for(int j=0;j<k-1;j++)S.ib[i*(k-1)+j]=i*k+j;}
    RTCGeometry G=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_ROUND_LINEAR_CURVE);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT4,S.cv.data(),0,16,(size_t)n*k);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT,S.ib.data(),0,4,S.ib.size());rtcSetGeometryUserData(G,w);rtcSetGeometryIntersectFilterFunction(G,hfilt);rtcSetGeometryOccludedFilterFunction(G,hfilt);rtcSetGeometryBuildQuality(G,at?RTC_BUILD_QUALITY_MEDIUM:RTC_BUILD_QUALITY_LOW);rtcCommitGeometry(G);rtcAttachGeometryByID(w->top,G,id);rtcReleaseGeometry(G);S.on=true;}
// blocks that fly
void wood_loose''')
r('    else if(h.geom<7){const Dyn&D=','''    else if(h.geom>=40){const Strand&S=w->st[h.geom-40];int k=S.k,i=h.prim/(k-1),j=h.prim%(k-1);const float*A=&S.at[(size_t)i*16],*c=&S.cv[(size_t)(i*k+j)*4];V a(c),b(c+4),t0=j?b-V(c-4):b-a,t1=j<k-2?V(c+8)-a:b-a;h.T=unit(unit(t0)*(1-u)+unit(t1)*u);h.rad=mix(c[3],c[7],u);h.fu=(j+u)/(k-1);h.col=mix(V(A),V(A+3),h.fu);h.B=V(A+6);h.rough=A[9];h.plant=A[10];h.emi=A[11];h.E=V(A+12);h.hair=true;h.mat=-1-FUR;V n=h.ng-h.T*dot(h.ng,h.T);if(len(n)<1e-6f)n=d*-1.f;h.n=unit(n);h.ng=h.n;}
    else if(h.geom<7){const Dyn&D=''')
r('return r.tfar<0;}','''return r.tfar<0;}
// how much light comes from there, when hairs let some of it by: 0 = something solid is in the way.  n: how many hairs it went through
static inline V seep(const World*w,V o,V d,float tn,float tf,V tint,int&n,int most=14){int h0=HM;HM=1;HC=0;HMAX=most;bool b=blocked(w,o,d,tn,tf);n=HC;HM=h0;if(b)return V(0.f);if(!n)return V(1.f);return V(powf(tint.x,n),powf(tint.y,n),powf(tint.z,n));}''')
r('struct Surf{V alb,n,em;float rough,spec,trans;int kind;};','struct Surf{V alb,n,em;float rough,spec,trans;int kind;bool hair=false;V t,sn;float plant=0,rad=0;};')
r('if(h.mat<0){S.kind=-1-h.mat;if(S.kind==CUBE)','''if(h.hair){S.kind=FUR;S.hair=true;S.t=h.T;S.sn=h.B;S.plant=h.plant;S.rad=h.rad;S.em=S.alb*h.emi*V(s.gain[4]);V f=wo-h.T*dot(wo,h.T);f=len(f)>1e-4f?unit(f):h.n;S.n=unit(f*.55f+h.B*.45f+h.n*.25f);if(dot(S.n,wo)<.05f)S.n=unit(S.n+wo*(.06f-dot(S.n,wo)));return S;}
    if(h.mat<0){S.kind=-1-h.mat;if(S.kind==CUBE)''')
r('''const Set&s=w->s;if(h.mat<0){int k=-1-h.mat;if(k==CUBE)''','''const Set&s=w->s;if(h.hair){V E=h.E;if(E.x+E.y+E.z<=0){E=V(s.sky)*V(s.gain[1])*1.1f;int n;if(s.sunc[0]>0)E+=V(s.sunc)*V(s.gain[0])*.42f*seep(w,h.p+V(s.sun)*(3*h.rad),V(s.sun),2e-4f,w->far_,V(.55f,.45f,.38f),n,6);}return h.col*E*.3183f+h.col*h.emi*V(s.gain[4]);}
    if(h.mat<0){int k=-1-h.mat;if(k==CUBE)''')
r('static V direct(const World*w,const Surf&S,','''// how a hair shines (Marschner's three lobes, in the short form of Karis): off its skin, through it, and off its far side; plus light that has wandered through many
static inline float hg_(float B,float t){return expf(-.5f*t*t/(B*B))/(2.5066f*B);}
static inline float hf_(float c){const float F0=.0465f;return F0+(1-F0)*powf(1-cl(c),5);}
static V hairf(const Surf&S,V wo,V wi,V through,int n){V T=S.t,C=S.alb;float sl=dot(T,wi),sv=dot(T,wo),vl=dot(wo,wi),cd=cosf(.5f*fabsf(asinf(min(max(sv,-1.f),1.f))-asinf(min(max(sl,-1.f),1.f))));cd=max(cd,.1f);V lp=wi-T*sl,vp=wo-T*sv;float cp=dot(lp,vp)/sqrtf(dot(lp,lp)*dot(vp,vp)+1e-6f),ch=sqrtf(cl(.5f+.5f*cp));
    auto pw=[&](V c,float e){return V(powf(max(c.x,1e-3f),e),powf(max(c.y,1e-3f),e),powf(max(c.z,1e-3f),e));};float b=S.rough*S.rough,sh=.035f;V o(0.f);float hp=1-S.plant;
    if(hp>0){float sa=sinf(-2*sh),ca=cosf(-2*sh),s2=2*sa*(ca*ch*sqrtf(max(0.f,1-sv*sv))+sa*sv);o+=V(.62f*hg_(max(b*1.414f*ch,.05f),sl+sv-s2)*.25f*ch*hf_(sqrtf(cl(.5f+.5f*vl))));
        float np=1.19f/cd+.36f*cd,a=1/np,hh=ch*(1+a*(.6f-.8f*cp)),f=hf_(cd*sqrtf(cl(1-hh*hh)));o+=pw(C,.5f*sqrtf(max(0.f,1-hh*hh*a*a))/cd)*(hg_(b*.5f+.02f,sl+sv-sh)*(1-f)*(1-f)*expf(-3.65f*cp-3.98f));
        f=hf_(cd*.5f);o+=pw(C,.8f/cd)*(hg_(b*2,sl+sv-4*sh)*(1-f)*(1-f)*f*expf(17*cp-16.78f));o=o*hp;}
    float kd=1-fabsf(sl),nl=cl((dot(unit(S.n*.45f+S.sn*.55f),wi)+.55f)/(1.55f*1.55f)),df=.3183f*mix(nl,kd,.30f);V Q=pw(C,mix(.94f,.80f,S.plant));o+=Q*(df*mix(1.f,1.25f,S.plant));
    if(S.plant>0){float back=cl(-dot(S.sn,wi)*.6f-vl*.4f);o+=C*V(1.2f,1.3f,.6f)*(.3183f*.55f*back*S.plant);V H=unit(wi+wo);float nh=cl(dot(S.n,H));o+=V(.045f*ggx(nh,max(S.rough*S.rough,.05f))*.25f*S.plant*max(dot(S.n,wi),0.f));}
    return o*through;}
static V direct(const World*w,const Surf&S,''')
r('''const Set&s=w->s;V out(0.f);V L0(s.sun);if(dot(ng,wo)<0)ng=ng*-1.f;''','''const Set&s=w->s;V out(0.f);V L0(s.sun);if(dot(ng,wo)<0)ng=ng*-1.f;
    if(S.hair){V ti=S.plant>.5f?V(.62f,.66f,.40f):V(.34f+.60f*sqrtf(S.alb.x),.34f+.60f*sqrtf(S.alb.y),.34f+.60f*sqrtf(S.alb.z));int n;
        if(s.sunc[0]+s.sunc[1]+s.sunc[2]>0){float a=6.2831853f*u1,r=sqrtf(u2)*s.sunr;V t=unit(cross(L0,V(.3f,.2f,1))),b=cross(L0,t);V L=unit(L0+t*(cosf(a)*r)+b*(sinf(a)*r));V k=seep(w,p+L*(2.5f*S.rad+1e-4f),L,1e-4f,w->far_,ti,n,11);if(S.plant<.5f)k=k*(n==0?.58f:n==1?.80f:1.f);if(mx(k)>.003f){V q=V(s.sunc)*V(s.gain[0])*hairf(S,wo,L,k,n);if(S.plant<.5f)q=q*(1/(1+.26f*mx(q)));out+=q;}}
        if(s.nl){float cdf[16],tot=0;for(int i=0;i<s.nl;i++){V l=V(s.la[i].p)-p;tot+=lum(V(s.la[i].c))/(dot(l,l)+s.la[i].r*s.la[i].r);cdf[i]=tot;}if(tot>0){float u=R.f()*tot;int k=0;while(k<s.nl-1&&cdf[k]<u)k++;float pr=(cdf[k]-(k?cdf[k-1]:0))/tot;const Lamp&q=s.la[k];V j=unit(V(R.f()-.5f,R.f()-.5f,R.f()-.5f));V l=V(q.p)+j*q.r-p;float d=len(l);l=l/d;V z=seep(w,p+l*(2.5f*S.rad+1e-4f),l,1e-4f,d-q.r*1.05f,ti,n);if(mx(z)>.003f)out+=V(q.c)*(1/(pr*max(d*d,q.r*q.r)))*hairf(S,wo,l,z,n);}}
        return out;}''')
# the ground gets the soft shadow of fur
r('if(!blocked(w,p+ng*(back?-4e-4f:4e-4f),L,2e-4f,w->far_)){V c=V(s.sunc)*V(s.gain[0]);','int hn;V hk=seep(w,p+ng*(back?-4e-4f:4e-4f),L,2e-4f,w->far_,V(.60f,.55f,.48f),hn,8);if(mx(hk)>0){V c=V(s.sunc)*V(s.gain[0])*hk;')
r('''const Set&s=w->s;if(dot(ng,wo)<0)ng=ng*-1.f;V n=S.n;V o=ng;''','''const Set&s=w->s;
    if(S.hair){float z=1-2*u1,r=sqrtf(max(0.f,1-z*z)),a=6.2831853f*u2;V d(cosf(a)*r,z,sinf(a)*r);float side=dot(d,S.sn);if(side<0&&fmodf(u1*97.f+u2*61.f,1.f)<.65f)d=d-S.sn*(2*side);Hit h;MODE=4;int h0=HM;HM=1;HC=0;HMAX=7;V L;bool ok=trace(w,p+d*(2.5f*S.rad+1e-4f),d,1e-4f,w->far_,h,true);int n=HC;HM=h0;if(ok)L=second(w,h,d*-1.f);else L=skyc(s,d);MODE=0;V ti=S.plant>.5f?V(.60f,.64f,.42f):V(.38f+.56f*sqrtf(S.alb.x),.38f+.56f*sqrtf(S.alb.y),.38f+.56f*sqrtf(S.alb.z));if(n)L=L*V(powf(ti.x,n),powf(ti.y,n),powf(ti.z,n));float m=mx(L);if(m>s.clampv)L=L*(s.clampv/m);V C(powf(S.alb.x,.85f),powf(S.alb.y,.85f),powf(S.alb.z,.85f));float kd=1-fabsf(dot(d,S.t));return L*(C*(.55f+.75f*kd)+V(.05f*(1-S.plant)*kd))*s.bounce;}
    if(dot(ng,wo)<0)ng=ng*-1.f;V n=S.n;V o=ng;''')
# haze that drifts: spare[3] how uneven
r('''out+=V(s.sunc)*V(s.gain[0])*(nm*dens(p.y)*hg(dot(d0,V(s.sun)),s.g));}''','''{float un=1;if(s.spare[3]>0){V q(p.x*2.6f-s.time*.11f,p.y*4.2f+s.time*.035f,p.z*2.6f-s.time*.05f);un=max(0.f,1+s.spare[3]*2.6f*fbm(q,4));}out+=V(s.sunc)*V(s.gain[0])*(un*nm*dens(p.y)*hg(dot(d0,V(s.sun)),s.g));}}''')
# hairs are never the standing forest when light is baked or places are felt for
r('if(MODE!=2&&w->s.nev)','if(MODE!=2&&w->s.nev)')
s=s.replace('rtcIntersect1(w->top,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID){float gg','rtcIntersect1(w->top,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID||r.hit.instID[0]==RTC_INVALID_GEOMETRY_ID){float gg')
s=s.replace('RTC_FORMAT_UINT,S.ib','RTC_FORMAT_UINT,S.ib')
# no water here: the painter's tricks for places below the water line are off
r('if(p.y<.02f)c=c*caustic(w,p)*V(.62f,.85f,.80f);','')
r('if(b&&kind!=GEM&&h.p.y<.02f&&d0.y<0)','if(0)')
r('oidnSetFilterBool(f,"hdr",true);','oidnSetFilterBool(f,"hdr",true);oidnSetFilterBool(f,"cleanAux",quality>=4);quality&=3;')
# the grain remover first cleans the colour and the direction pictures by themselves, then trusts them: every hair stays, blur stays smooth
r('oidnSetFilterInt(f,"quality",quality==2','if(quality_>=4)for(int g=0;g<2;g++){const char*nm=g?"normal":"albedo";OIDNFilter z=oidnNewFilter(w->od,"RT");oidnSetFilterImage(z,nm,a,OIDN_FORMAT_FLOAT3,W,H,12*g,28,0);oidnSetFilterImage(z,"output",a,OIDN_FORMAT_FLOAT3,W,H,12*g,28,0);oidnSetFilterInt(z,"quality",OIDN_QUALITY_FAST);oidnCommitFilter(z);oidnExecuteFilter(z);oidnReleaseFilter(z);}oidnSetFilterInt(f,"quality",quality==2')
r('oidnSetFilterBool(f,"cleanAux",quality>=4);quality&=3;','int quality_=quality;oidnSetFilterBool(f,"cleanAux",quality>=4);quality&=3;')
r('min(ggx(cl(dot(n,H)),.05f)*.25f,40.f)','min(ggx(cl(dot(n,H)),.09f)*.25f,9.f)')
open('wood.cpp','w').write(s)
