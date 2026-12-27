// Every blade of grass, every bird and every light is one soft stroke, laid down from far to near
#include <cmath>
#include <cstring>
#include <cstdint>
#include <vector>
#include <algorithm>
#include "state.h"
using namespace std;typedef float F;
#include "light_ispc.h"
#define TN 1024
static inline F sat(F x){return x<0?0:x>1?1:x;}
static inline F ss(F a,F b,F x){x=sat((x-a)/(b-a));return x*x*(3-2*x);}
static inline F mixf(F a,F b,F k){return a+(b-a)*k;}
struct V{F x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}static inline V operator*(V a,F k){return{a.x*k,a.y*k,a.z*k};}static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline V norm(V a){return a*(1/sqrtf(dot(a,a)+1e-20f));}static inline V mix(V a,V b,F k){return a+(b-a)*k;}static inline V U(const F*a){return{a[0],a[1],a[2]};}
static inline F tex(const F*T,F x,F y){x*=TN;y*=TN;F fx=floorf(x),fy=floorf(y),a=x-fx,b=y-fy;int i=(int)fx&(TN-1),j=(int)fy&(TN-1),i1=(i+1)&(TN-1),j1=(j+1)&(TN-1);a=a*a*(3-2*a);b=b*b*(3-2*b);F p=T[j*TN+i],q=T[j*TN+i1],r=T[j1*TN+i],s=T[j1*TN+i1];return(p+(q-p)*a)*(1-b)+(r+(s-r)*a)*b;}
static inline uint64_t hsh(int i,int j,int k){uint64_t h=(uint64_t)(uint32_t)i*0x9E3779B97F4A7C15ull^(uint64_t)(uint32_t)j*0xC2B2AE3D27D4EB4Full^(uint64_t)k*0x165667B19E3779F9ull;h^=h>>32;h*=0xD6E8FEB86659FD93ull;h^=h>>32;h*=0xD6E8FEB86659FD93ull;h^=h>>32;return h;}
static inline F bits(uint64_t h,int k){return ((h>>(k*10))&1023)*(1.f/1023);}

struct P2{F x,y,z,w,b;V c;F a;};  // on the picture: place, distance, half width, blur, colour, how solid
struct Canvas{F*im;int W,H;
  inline void put(F*q,F a,const F*c){q[0]+=(c[0]-q[0])*a;q[1]+=(c[1]-q[1])*a;q[2]+=(c[2]-q[2])*a;}
  void seg(const P2&A,const P2&B){F dx=B.x-A.x,dy=B.y-A.y;bool v=fabsf(dy)>=fabsf(dx);const P2*p=&A,*q=&B;F m0,m1,n0,n1;if(v){m0=A.y;m1=B.y;n0=A.x;n1=B.x;}else{m0=A.x;m1=B.x;n0=A.y;n1=B.y;}
    if(m0>m1){swap(m0,m1);swap(n0,n1);swap(p,q);}F dm=m1-m0;if(dm<1e-4f)return;F sl=(n1-n0)/dm,sec=sqrtf(1+sl*sl);int lim=v?H:W,oth=v?W:H;int a0=max(0,(int)ceilf(m0-.5f)),a1=min(lim-1,(int)ceilf(m1-.5f)-1);F inv=1/dm;
    for(int k=a0;k<=a1;k++){F t=(k+.5f-m0)*inv;F c=n0+(n1-n0)*t,hw=(p->w+(q->w-p->w)*t)*sec,bl=max(1.f,(p->b+(q->b-p->b)*t))*sec,al=p->a+(q->a-p->a)*t;F col[3]={p->c.x+(q->c.x-p->c.x)*t,p->c.y+(q->c.y-p->c.y)*t,p->c.z+(q->c.z-p->c.z)*t};
      F pk=min(1.f,2*hw/bl),R=hw+bl*.5f;int b0=max(0,(int)ceilf(c-R-.5f)),b1=min(oth-1,(int)floorf(c+R-.5f));if(b1<b0)continue;F ib=1/bl;
      if(v){F*r=im+(size_t)(k*W+b0)*3;for(int i=b0;i<=b1;i++,r+=3){F g=(R-fabsf(i+.5f-c))*ib;g=min(max(g,0.f),pk);if(bl>3)g=g/pk,g=pk*g*g*(3-2*g);put(r,g*al,col);}}
      else{F*r=im+(size_t)(b0*W+k)*3;for(int i=b0;i<=b1;i++,r+=3*W){F g=(R-fabsf(i+.5f-c))*ib;g=min(max(g,0.f),pk);if(bl>3)g=g/pk,g=pk*g*g*(3-2*g);put(r,g*al,col);}}}}
  vector<F>tmp;
  void big(const P2*p,int n){F x0=1e9f,y0=1e9f,x1=-1e9f,y1=-1e9f;for(int i=0;i<n;i++){F R=p[i].w+p[i].b*.5f+1;x0=min(x0,p[i].x-R);x1=max(x1,p[i].x+R);y0=min(y0,p[i].y-R);y1=max(y1,p[i].y+R);}
    int a0=max(0,(int)x0),a1=min(W-1,(int)x1),b0=max(0,(int)y0),b1=min(H-1,(int)y1);if(a1<a0||b1<b0)return;int w=a1-a0+1,h=b1-b0+1;tmp.assign((size_t)w*h*4,0.f);
    for(int s=0;s<n-1;s++){const P2&A=p[s],&B=p[s+1];F R=max(A.w+A.b*.5f,B.w+B.b*.5f)+1;int i0=max(a0,(int)(min(A.x,B.x)-R)),i1=min(a1,(int)(max(A.x,B.x)+R)),j0=max(b0,(int)(min(A.y,B.y)-R)),j1=min(b1,(int)(max(A.y,B.y)+R));F dx=B.x-A.x,dy=B.y-A.y,L2=dx*dx+dy*dy+1e-6f,iL=1/L2;
      for(int j=j0;j<=j1;j++){F*q=&tmp[((size_t)(j-b0)*w+(i0-a0))*4];for(int i=i0;i<=i1;i++,q+=4){F px=i+.5f-A.x,py=j+.5f-A.y;F t=sat((px*dx+py*dy)*iL);F ex=px-dx*t,ey=py-dy*t,d=sqrtf(ex*ex+ey*ey);F hw=A.w+(B.w-A.w)*t,bl=max(1.2f,A.b+(B.b-A.b)*t);F pk=min(1.f,2*hw/bl),g=(hw+bl*.5f-d)/bl;if(g<=0)continue;g=min(g,pk)/pk;g=pk*g*g*(3-2*g)*(A.a+(B.a-A.a)*t);if(g>q[3]){q[0]=A.c.x+(B.c.x-A.c.x)*t;q[1]=A.c.y+(B.c.y-A.c.y)*t;q[2]=A.c.z+(B.c.z-A.c.z)*t;q[3]=g;}}}}
    for(int j=b0;j<=b1;j++){F*q=&tmp[(size_t)(j-b0)*w*4],*r=im+((size_t)j*W+a0)*3;for(int i=0;i<w;i++,q+=4,r+=3){F a=q[3];if(a<=0)continue;r[0]+=(q[0]-r[0])*a;r[1]+=(q[1]-r[1])*a;r[2]+=(q[2]-r[2])*a;}}}
  void line(const P2*p,int n){bool b=false;for(int i=0;i<n;i++)if(p[i].w*2+p[i].b>5)b=true;if(b)big(p,n);else for(int i=0;i<n-1;i++)seg(p[i],p[i+1]);}
  // a round glow of a given energy
  void dot(F x,F y,F r,V c,F soft){F R=r*(1+soft)+1;int x0=max(0,(int)(x-R)),x1=min(W-1,(int)(x+R)),y0=max(0,(int)(y-R)),y1=min(H-1,(int)(y+R));if(x1<x0||y1<y0)return;F k=1/(3.1416f*max(r*r,.7f));
    for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){F dx=i+.5f-x,dy=j+.5f-y,d=sqrtf(dx*dx+dy*dy);F g;if(r<2.2f){g=expf(-d*d/(r*r+.25f))*1.f;}else g=ss(r+1,r*.45f-1,d);if(g<.002f)continue;g*=k;F*q=im+(size_t)(j*W+i)*3;q[0]+=c.x*g;q[1]+=c.y*g;q[2]+=c.z*g;}}
};
struct Cam{V o,r,u,d;F f,cx,cy;Cam(const State&S):o(U(S.o)),r(U(S.r)),u(U(S.u)),d(U(S.d)),f(S.f),cx(S.cx),cy(S.cy){}
  inline bool pr(V p,F&x,F&y,F&z)const{V q=p-o;z=dot(q,d);if(z<.015f)return false;F k=f/z;x=cx+dot(q,r)*k;y=cy-dot(q,u)*k;return true;}};
struct Tile{F x,z,s,dn;int L;};
struct Blade{F x,z,h,S;V lean;F th,fade,u1,u2,u3,g;int kind;uint64_t h2;F sh;};

extern "C" int grass(const State*Sp,const F*N1,const F*N2,const F*LM,int LMN,F*im,const F*lights,int nl,F s0,F cS,F maxd){
  const State&S=*Sp;Canvas C{im,(int)S.W,(int)S.H};Cam K(S);const F reach=S.height*2.5f;   // the tallest plume
  // which patches of ground can be seen, and how finely to draw them
  vector<Tile>T;F hx=max(S.cx,S.W-S.cx)/S.f,hy=max(S.cy,S.H-S.cy)/S.f;F lx=S.cx/S.f,rx=(S.W-S.cx)/S.f,ty=S.cy/S.f,by=(S.H-S.cy)/S.f;V pn[4]={norm(K.r+K.d*lx),norm(K.r*-1+K.d*rx),norm(K.u*-1+K.d*ty),norm(K.u+K.d*by)};
  struct St{F x,z,s;};vector<St>st;F big=512;for(F a=-2;a<2;a++)for(F b=-2;b<2;b++){F ox=floorf(K.o.x/big+.5f)*big,oz=floorf(K.o.z/big+.5f)*big;st.push_back({ox+a*big,oz+b*big,big});}
  while(st.size()){St q=st.back();st.pop_back();V c={q.x+q.s*.5f,reach*.4f,q.z+q.s*.5f};F R=q.s*.7072f+reach*.95f;V e=c-K.o;if(dot(e,K.d)<-R)continue;bool out=false;for(auto&p:pn)if(dot(e,p)<-R){out=true;break;}if(out)continue;
    F ex=max(0.f,fabsf(K.o.x-c.x)-q.s*.5f),ez=max(0.f,fabsf(K.o.z-c.z)-q.s*.5f),ey=max(0.f,K.o.y-S.height);F dn=sqrtf(ex*ex+ez*ez+ey*ey);if(dn>maxd)continue;
    F far=0;for(int k=0;k<4;k++){F X=q.x+(k&1)*q.s,Z=q.z+(k>>1)*q.s;far=max(far,X*X+Z*Z);}if(far<S.Rp*S.Rp*.86f)continue;
    if(q.s>max(.5f,dn*.22f)){F h=q.s*.5f;for(int k=0;k<4;k++)st.push_back({q.x+(k&1)*h,q.z+(k>>1)*h,h});continue;}
    F lo=max(s0,cS*dn);int L=max(0,(int)floorf(log2f(lo/s0)));T.push_back({q.x,q.z,q.s,sqrtf(dot(e,e)),L});}
  sort(T.begin(),T.end(),[](const Tile&a,const Tile&b){return a.dn>b.dn;});
  vector<int>lo(nl);vector<F>ld(nl);for(int i=0;i<nl;i++){lo[i]=i;V p=U(lights+i*4)-K.o;ld[i]=sqrtf(dot(p,p))-ss(22,60,K.o.y)*400;}sort(lo.begin(),lo.end(),[&](int a,int b){return ld[a]>ld[b];});int li=0;
  vector<F>lt(nl),lc(nl*3);if(nl){vector<F>x(nl),y(nl),z(nl);for(int i=0;i<nl;i++)x[i]=lights[i*4],y[i]=lights[i*4+1],z[i]=lights[i*4+2];ispc::fog_to(*(ispc::State*)&S,(float*)N1,(float*)N2,x.data(),y.data(),z.data(),lt.data(),lc.data(),nl);}
  auto light=[&](int i){const F*q=lights+i*4;F x,y,z;if(!K.pr(U(q),x,y,z))return;F b=q[3]*lt[i];if(b<=0)return;F coc=S.aperture*fabsf(1/z-1/S.focus);F r0=max(.8f*S.H/1080.f,.014f*S.f/z),r=sqrtf(r0*r0+coc*coc*.25f);r=min(r,90.f);if(x<-r*2||y<-r*2||x>S.W+r*2||y>S.H+r*2)return;C.dot(x,y,r,V{1.f,.70f,.33f}*(b*3.1416f*max(r0*r0,.7f)),.6f);};
  V wd={S.wind[0],0,S.wind[1]};V sunh=norm(V{S.sun[0],0,S.sun[2]});V amb=U(S.gAmb),bck=U(S.gBack),moo=U(S.gMoon),tint=U(S.gTint);
  vector<Blade>B;vector<F>X,Y,Z,TR,FC,CO;int total=0;
  for(auto&tl:T){while(li<nl&&ld[lo[li]]>tl.dn)light(lo[li++]);
    F st=s0*(1<<tl.L);long i0=(long)ceilf(tl.x/st),i1=(long)ceilf((tl.x+tl.s)/st),j0=(long)ceilf(tl.z/st),j1=(long)ceilf((tl.z+tl.s)/st);
    V c={tl.x+tl.s*.5f-K.o.x,0,tl.z+tl.s*.5f-K.o.z};bool zz=fabsf(c.z)>=fabsf(c.x);bool fi=c.x>0,fj=c.z>0;long ni=i1-i0,nj=j1-j0;B.clear();
    for(long a=0;a<(zz?nj:ni);a++)for(long b=0;b<(zz?ni:nj);b++){long ii=zz?b:a,jj=zz?a:b;ii=fi?i1-1-ii:i0+ii;jj=fj?j1-1-jj:j0+jj;long fi_=ii<<tl.L,fj_=jj<<tl.L;
      int L=fi_==0&&fj_==0?14:min(14,__builtin_ctzl((unsigned long)(fi_|fj_)|(1ul<<14)));F cell=s0*(1<<L);uint64_t h=hsh((int)fi_,(int)fj_,1);F u0=bits(h,0),ua=bits(h,1),ub=bits(h,2),uc=bits(h,3),ud=bits(h,4),ue=bits(h,5);
      F sb=cell*(1+u0);F jt=min(cell,s0*(1<<min(L,tl.L+2)));F x=fi_*s0+(ua-.5f)*jt*1.1f,z=fj_*s0+(ub-.5f)*jt*1.1f;F r=sqrtf(x*x+z*z)+1e-4f;
      F ea=atan2f(z,x);F pe=S.Rp*(1+.010f*sinf(ea*3+1)+.008f*sinf(ea*5+2.3f)+.006f*sinf(ea*9+.7f)+.004f*sinf(ea*17+3.f));if(r<pe+.05f)continue;F clr=1;if(S.spare[4]>1e-3f){F ax=x-S.spare[0],az=z-S.spare[1],bx=S.spare[2]-S.spare[0],bz=S.spare[3]-S.spare[1],t=sat((ax*bx+az*bz)/(bx*bx+bz*bz+1e-6f));ax-=bx*t;az-=bz*t;F dd=sqrtf(ax*ax+az*az)/(S.spare[4]*(.8f+.4f*uc));clr=ss(.70f,1.45f,dd);if(clr<=.01f)continue;}
      V e={x-K.o.x,.4f*S.height-K.o.y,z-K.o.z};F d=sqrtf(dot(e,e));F g=fabsf(e.y)/d;F gz=1-g;F Sd=max(s0,cS*d*(1+1.3f*gz*gz));if(sb<Sd)continue;F fade=sb>=s0*1.999f*(1<<L)?1:ss(1.f,1.35f,sb/Sd);if(Sd<=s0*1.0001f)fade=1;
      Blade q;q.x=x;q.z=z;q.S=Sd;q.fade=fade*clr;q.u1=uc;q.u2=ud;q.u3=ue;q.g=ss(.22f,.75f,g);q.h2=hsh((int)fi_,(int)fj_,2);
      F hn=tex(N1,x*.013f+.4f,z*.013f)*.7f+tex(N2,x*.05f,z*.05f)*.3f;q.h=S.height*(.55f+.75f*hn)*(.62f+.62f*uc);q.h*=.45f+.55f*ss(pe,pe+4,r);q.kind=bits(q.h2,0)<.13f?1:0;if(q.kind)q.h*=1.38f;
      // which way it leans: combed outwards from the pool, pushed by the wind, pushed by the song
      V rh={x/r,0,z/r};F an=(tex(N1,x*.006f,z*.006f)-.5f)*2.6f*(.35f+.65f*ss(.0f,1.5f,(r-S.Rp)/(S.Ri-S.Rp)));V cb={rh.x*cosf(an)-rh.z*sinf(an),0,rh.x*sinf(an)+rh.z*cosf(an)};F lip=1-ss(.1f,2.6f,r-pe);V l=cb*(S.comb*(1-1.55f*lip))-rh*(.32f*lip);
      F pa=x*wd.x+z*wd.z,pb=x*wd.z-z*wd.x;F g1=tex(N1,pa*.0105f-S.windT*.040f,pb*.0042f),g2=tex(N1,pa*.034f-S.windT*.105f+.3f,pb*.015f),g3=tex(N2,pa*.05f-S.windT*.16f,pb*.03f);F G=ss(.40f,.78f,g1*.62f+g2*.30f+g3*.08f);
      l=l+wd*(S.windAmp*.22f+S.gust*G);F rg=0;if(S.ringAmp>1e-4f){F s=(r-S.Rp)/S.ringC*64;if(s>=0&&s<254){int k=(int)s;F f=s-k;rg=S.ring[k]*(1-f)+S.ring[k+1]*f;rg*=S.ringAmp*(1-ss(200,254,s));l=l+rh*rg;}}
      F fl=sinf(S.t*(2.2f+3.5f*ud)+ue*6.28f)*(.03f+.10f*G+S.shake*.18f);l=l+V{(ud-.5f)*.55f+fl*wd.x,0,(ue-.5f)*.55f+fl*wd.z};
      q.th=min(1.45f,sqrtf(l.x*l.x+l.z*l.z));q.lean=norm(l);q.sh=ss(.25f,1.05f,S.gust*G+max(rg,0.f)*.9f+S.windAmp*.1f);B.push_back(q);}
    int n=B.size();if(!n)continue;total+=n;X.resize(n);Y.resize(n);Z.resize(n);TR.resize(n);FC.resize(n*3);CO.resize(n*3);for(int i=0;i<n;i++)X[i]=B[i].x,Y[i]=B[i].h*.55f,Z[i]=B[i].z;
    ispc::field_at(*(ispc::State*)&S,(float*)N1,(float*)N2,X.data(),Z.data(),CO.data(),n);ispc::fog_to(*(ispc::State*)&S,(float*)N1,(float*)N2,X.data(),Y.data(),Z.data(),TR.data(),FC.data(),n);
    for(int i=0;i<n;i++){Blade&q=B[i];F tr=TR[i];q.fade*=ss(.04f,.30f,tr);if(q.fade<.01f)continue;V ro={q.x,0,q.z};F d=0;{V e=ro-K.o;d=sqrtf(dot(e,e));}F lay=q.g;F h=mixf(q.h,max(q.h*.8f,q.S*6.5f),lay);F th=mixf(q.th,min(1.45f,.95f+.35f*q.th),lay);
      V tip=ro+q.lean*(h*sinf(th))+V{0,mixf(h*cosf(th),min(q.h*.7f,h*cosf(th)),lay),0};V mid=ro+q.lean*(h*(.26f+.22f*lay)*sinf(th))+V{0,mixf(h*(.62f-.10f*th),q.h*.55f,lay),0};
      if(q.kind){V hd=mid*.255f+tip*.7225f+ro*.0225f-K.o;q.fade*=ss(.55f,1.5f,sqrtf(dot(hd,hd)));if(q.fade<.01f)continue;}   // a plume swept past the lens by the wind would only be a blink
      F x0,y0,z0,x1,y1,z1;if(!K.pr(ro,x0,y0,z0)&&!K.pr(tip,x1,y1,z1))continue;bool k0=K.pr(ro,x0,y0,z0),k1=K.pr(tip,x1,y1,z1);F pxl=k0&&k1?hypotf(x1-x0,y1-y0):900;
      if(k0&&k1){F m=S.aperture>0?S.aperture*fabsf(1/min(z0,z1)-1/S.focus):0;m+=60*S.f/1600;if((x0<-m-pxl&&x1<-m-pxl)||(x0>S.W+m+pxl&&x1>S.W+m+pxl)||(y0<-m-pxl&&y1<-m-pxl)||(y0>S.H+m+pxl&&y1>S.H+m+pxl))continue;}
      F wm=max(.0052f*(.6f+.8f*q.u2),q.S*mixf(.16f,.30f,lay)*(.6f+.8f*q.u2));if(q.kind)wm*=.55f;
      V fc={CO[i*3],CO[i*3+1],CO[i*3+2]};F hu=bits(q.h2,1)-.5f;V vc=fc*V{1+hu*.5f,1+hu*.22f,1-hu*.4f}*(.72f+.6f*bits(q.h2,2))*tint;if(q.kind)vc=mix(vc,V{.30f,.235f,.15f},.55f*(1-lay));
      V vd=norm(ro+V{0,h*.5f,0}-K.o);F bk=max(0.f,vd.x*sunh.x+vd.z*sunh.z);{F q8=bk*bk;q8*=q8;q8*=q8;q8*=q8;q8*=q8;bk=bk*bk*bk*(1+S.spare[7]*q8);}V lm={0,0,0};F mu=q.x*S.mapScale+.5f,mv=q.z*S.mapScale+.5f;if(mu>.001f&&mu<.998f&&mv>.001f&&mv<.998f){F a=mu*(LMN-1),b=mv*(LMN-1);int ia=a,ib=b;a-=ia;b-=ib;F l=((LM[ib*LMN+ia]*(1-a)+LM[ib*LMN+ia+1]*a)*(1-b)+(LM[(ib+1)*LMN+ia]*(1-a)+LM[(ib+1)*LMN+ia+1]*a)*b)*S.mapGain;lm=V{1.f,.66f,.30f}*l;}
      F br=.56f+1.45f*q.sh;V fog={FC[i*3],FC[i*3+1],FC[i*3+2]};
      int np=pxl<5?2:pxl<14?3:pxl<60?5:pxl<300?8:14;P2 pp[15];int m=0;V pv={0,0,0};
      auto shade=[&](F t)->V{F ao=mixf(mixf(.10f,.45f,lay),1.f,powf(t,1.25f));V c=vc*(amb*(ao*br)+moo*(ao*br*(.55f+.6f*q.u3)))+vc*lm*(.35f+.9f*(1-fabsf(2*t-1.1f))*(1-lay)+.65f*lay)+(vc+V{.02f,.02f,.01f})*bck*(bk*t*t*(.55f+.6f*q.u3));return c*tr+fog;};
      auto pt=[&](V p,F w,V c,F al)->bool{P2&o=pp[m];if(!K.pr(p,o.x,o.y,o.z))return false;o.w=w*.5f*S.f/o.z;o.b=S.aperture*fabsf(1/o.z-1/S.focus);if(o.b>140)o.b=140;o.c=c;o.a=al*q.fade*ss(.05f,.42f,o.z)*(1-S.veil);m++;return true;};
      for(int k=0;k<np;k++){F t=k/(F)(np-1),a=(1-t)*(1-t),b=2*t*(1-t),c=t*t;V p=ro*a+mid*b+tip*c;F w=wm*(q.kind?1.02f-powf(t,3.f):(t<.25f?.75f+t:1.f)*(1-powf(t,2.6f)*.96f));if(!pt(p,w,shade(t),1)){if(m>=2)C.line(pp,m);m=0;continue;}}if(m>=2)C.line(pp,m);
      if(q.kind&&lay<.9f&&pxl>4){ // a plume of fine hairs that holds the light
        V pc=mix(vc,V{.46f,.38f,.29f},.75f);V tn=norm(tip-mid);V sd=norm(cross(tn,V{.3f,.1f,.95f})),sd2=cross(tn,sd);auto hair=[&](F t)->V{V c=pc*(amb*(1.05f*br)+moo*(.9f*br))+pc*lm*.9f+(pc+V{.04f,.035f,.03f})*bck*(bk*1.25f+.05f);return c*tr+fog;};V hc=hair(1);
        F cb=S.aperture*fabsf(1/max(.02f,k1?z1:.02f)-1/S.focus);F ws=ss(2.6f,7.f,cb),wh=ss(52.f,95.f,pxl);if(wh>0&&ws>0){m=0;P2 qq[5];int c5=0;for(int k=0;k<5;k++){F t=.68f+.40f*k/4.f,a=(1-t)*(1-t),b=2*t*(1-t),c=t*t;V p=ro*a+mid*b+tip*c;F w=k==0?.006f:k==1?.030f:k==2?.046f:k==3?.034f:.004f;m=0;if(!pt(p,w,hc,.34f*ws*wh))break;pp[0].b=max(pp[0].b,pp[0].w*2.6f);pp[0].a*=ss(.15f,.95f,pp[0].z);qq[c5++]=pp[0];}if(c5>=2)C.big(qq,c5);}
        if(wh<1){F t0=.70f;m=0;for(int k=0;k<4;k++){F t=t0+(1.06f-t0)*k/3.f,a=(1-t)*(1-t),b=2*t*(1-t),c=t*t;V p=ro*a+mid*b+tip*c;F w=max(.013f,wm*1.6f)*(k==0?.25f:k==1?1.f:k==2?.75f:.03f);if(!pt(p,w,hc,.55f*(1-lay)*(1-wh))){m=0;continue;}if(m>=2)C.seg(pp[m-2],pp[m-1]);}}
        if(wh>0&&ws<1){F hz=26+84*ss(150.f,700.f,pxl);int nh=(int)ceilf(hz);for(int k=0;k<nh;k++){uint64_t hh=hsh(k,(int)(q.h2&0xffffff),5);F hf=wh*(1-ws)*sat(hz-k),v=k*.6180340f+bits(hh,0)*.02f;v-=floorf(v);F t=.73f+.27f*v,a=(1-t)*(1-t),b=2*t*(1-t),c=t*t;V p=ro*a+mid*b+tip*c;F ang=bits(hh,1)*6.283f,sp=.22f+.40f*bits(hh,3)*(1-.5f*v),len=(.055f+.075f*sqrtf(sat(1.15f-v)))*(.65f+.7f*bits(hh,2));
          V rd=sd*cosf(ang)+sd2*sinf(ang);V dr=norm(tn+rd*sp);V e1=p+dr*(len*.4f),e2=e1+norm(dr+q.lean*(.16f+.22f*q.th)+rd*.03f)*(len*.35f),e3=e2+norm(dr+q.lean*(.28f+.36f*q.th)+V{0,-.12f,0})*(len*.35f);m=0;F w=.00085f*(.7f+.6f*bits(hh,4)),bb=.72f+.56f*bits(hh,5);V h2=hc*bb;
          if(pt(p,w*1.3f,h2,.5f*hf)&&pt(e1,w,h2,.55f*hf)&&pt(e2,w*.7f,h2,.45f*hf)&&pt(e3,w*.25f,h2,.25f*hf))for(int j=0;j<3;j++)C.seg(pp[j],pp[j+1]);}}}
    }}
  while(li<nl)light(lo[li++]);return total;}

// one stroke through given points: x y z width r g b alpha
extern "C" void ribbon(const State*Sp,F*im,const F*p,int n){const State&S=*Sp;Canvas C{im,(int)S.W,(int)S.H};Cam K(S);vector<P2>q;for(int i=0;i<n;i++){const F*a=p+i*8;P2 o;if(!K.pr(U(a),o.x,o.y,o.z)){if(q.size()>1)C.line(q.data(),q.size());q.clear();continue;}o.w=a[3]*.5f*S.f/o.z;o.b=min(140.f,S.aperture*fabsf(1/o.z-1/S.focus));o.c=U(a+4);o.a=a[7]*ss(.0155f,.021f,o.z);q.push_back(o);}if(q.size()>1)C.line(q.data(),q.size());}

// x y z  vx vy vz  flap(0..1)  size  shade
extern "C" void birds(const State*Sp,const F*N1,const F*N2,F*im,const F*bd,int n,F dark,const F*col){
  const State&S=*Sp;Canvas C{im,(int)S.W,(int)S.H};Cam K(S);vector<int>o(n);vector<F>dd(n),X(n),Y(n),Z(n),TR(n),FC(n*3);for(int i=0;i<n;i++){const F*b=bd+i*9;o[i]=i;V p=U(b)-K.o;dd[i]=dot(p,p);X[i]=b[0];Y[i]=b[1];Z[i]=b[2];}
  sort(o.begin(),o.end(),[&](int a,int b){return dd[a]>dd[b];});ispc::fog_to(*(ispc::State*)&S,(float*)N1,(float*)N2,X.data(),Y.data(),Z.data(),TR.data(),FC.data(),n);
  for(int k=0;k<n;k++){int i=o[k];const F*b=bd+i*9;V p=U(b),v=norm(U(b+3));F sz=b[7];F al=b[8];if(al<=.003f||sz<=0)continue;F x,y,z;if(!K.pr(p,x,y,z))continue;F span=sz*S.f/z;if(x<-span||y<-span||x>S.W+span||y>S.H+span)continue;
    V up={0,1,0};V rt=norm(cross(v,up));up=cross(rt,v);F ph=b[6]*6.2832f;F lift=sinf(ph)*.85f+.12f,lift2=sinf(ph-.7f)*.95f+.1f;V c=(V{col[0],col[1],col[2]})*TR[i]+V{FC[i*3],FC[i*3+1],FC[i*3+2]};F coc=S.aperture*fabsf(1/z-1/S.focus);
    P2 q[5];auto mk=[&](V w,F wd,int j){P2&a=q[j];if(!K.pr(w,a.x,a.y,a.z)){a.x=x;a.y=y;a.z=z;}a.w=wd*.5f*S.f/a.z;a.b=max(coc,1.f);a.c=c;a.a=al*dark;};
    if(span<2.2f){mk(p-v*(sz*.35f)-rt*(sz*.3f),sz*.34f,0);mk(p+v*(sz*.35f)+rt*(sz*.3f),sz*.34f,1);C.seg(q[0],q[1]);continue;}
    V e=rt*cosf(lift)+up*sinf(lift),e2=rt*cosf(lift2)+up*sinf(lift2);V g=rt*-cosf(lift)+up*sinf(lift),g2=rt*-cosf(lift2)+up*sinf(lift2);
    mk(p+g*(sz*.24f)+g2*(sz*.27f)-v*(sz*.13f),sz*.02f,0);mk(p+g*(sz*.24f)+v*(sz*.05f),sz*.13f,1);mk(p,sz*.17f,2);mk(p+e*(sz*.24f)+v*(sz*.05f),sz*.13f,3);mk(p+e*(sz*.24f)+e2*(sz*.27f)-v*(sz*.13f),sz*.02f,4);for(int j=0;j<4;j++)C.seg(q[j],q[j+1]);
    mk(p-v*(sz*.26f),sz*.05f,0);mk(p,sz*.12f,1);mk(p+v*(sz*.2f),sz*.03f,2);C.seg(q[0],q[1]);C.seg(q[1],q[2]);}}

// free lights in the air or among the stars: x y z brightness, r g b
extern "C" void sparks(const State*Sp,F*im,const F*p,int n,F size,F gain){const State&S=*Sp;Canvas C{im,(int)S.W,(int)S.H};Cam K(S);for(int i=0;i<n;i++){const F*q=p+i*7;if(q[3]<=0)continue;F x,y,z;if(!K.pr(U(q),x,y,z))continue;F coc=S.aperture*fabsf(1/z-1/S.focus);F r=max(.75f,size*S.f/z);F e=q[3]*gain*r*r*3.14f;r=min(80.f,sqrtf(r*r+coc*coc*.25f));if(x<-r*2||y<-r*2||x>S.W+r*2||y>S.H+r*2)continue;C.dot(x,y,r,V{q[4],q[5],q[6]}*e,.6f);}}

// the string: a line of light across the picture. y[W] its height, a[W] its brightness, w[W] how wide it swings
extern "C" void thread(F*im,int W,int H,const F*y,const F*a,const F*w,const F*c,F core,F halo,F haloGain){
  for(int x=0;x<W;x++){F R=max(halo*4,w[x]*1.4f+6);int y0=max(0,(int)(y[x]-R)),y1=min(H-1,(int)(y[x]+R));for(int j=y0;j<=y1;j++){F d=fabsf(j+.5f-y[x]);F e=sqrtf(core*core);F s=w[x];
      F g;if(s<.4f)g=expf(-d*d/(e*e));else{F q=d/(s+e);g=q<1?.28f*e/(s+e)*(.55f+1.5f*q*q*q*q*q*q)*1.8f:expf(-(d-s-e)*(d-s-e)/(e*e))*.28f*e/(s+e)*3.6f;g+=.10f*expf(-d*d/(e*e));}
      g+=haloGain*expf(-d/halo);g*=a[x];F*q=im+(size_t)(j*W+x)*3;q[0]+=c[0]*g;q[1]+=c[1]*g;q[2]+=c[2]*g;}}}
