// Falling water from a few metres away, drop by drop. Nothing is stored between pictures: every drop is worked out from its number and the clock, so any picture can be drawn alone.
// The fall leaves a lip in hundreds of small jets. Each jet pulses; heavy water falls freely in threads and ropes, small drops are held back by the air, so every pulse becomes a falling head with a torn tail.
// Light: how much water the sun has to pass on its way to each drop is counted on a grid (white where it is lit, blue-green where it is deep). Everything is painted from far to near.
// g++ -O3 -march=native -ffast-math -shared -fPIC -pthread fallwater.cpp -o fallwater.so
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <cstring>
#include <cstdint>
#include <algorithm>
#include <functional>
using std::max;using std::min;using std::vector;
struct Cam{float o[3],X[3],Y[3],Z[3],tw,lens,focus,near_,ox,oy;};
struct Par{
 float T,slow,shut;            // water clock now; how much slower it runs than hers; seconds the shutter is open (her clock)
 float lip,x0,x1,dens;         // height of the lip, left and right end of the fall, how much water
 float S[3],sunc[3],amb[3],deep[3];   // towards the sun, its colour, light from the sky, the colour deep inside
 float gx0,gy0,gz0,gh;int gn[3];      // the light grid
 float kx0,ky0,kh;int kn[2];float kz; // map of her shadow on the plane z=kz
 float th0,dth;int nh;                // hand table: water time of the first entry, step, how many
 float vh;                            // hand speed in metres a water second
 int threads;float lod,spray,edge,seed;};
static inline uint32_t hu(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline uint32_t h3(int a,int b,int c){return hu((uint32_t)a*374761393U+hu((uint32_t)b*668265263U+hu((uint32_t)c*2246822519U+77U)));}
struct Rng{uint32_t s;float f(){s=s*747796405U+2891336453U;uint32_t w=((s>>((s>>28)+4))^s)*277803737U;w=(w>>22)^w;return (w>>8)*(1.f/16777216.f);}float g(){float a=f()+f()+f()+f()-2.f;return a*1.73f;}};
static inline float ff(uint32_t h){return (h>>8)*(1.f/16777216.f);}
static inline float cl(float x){return min(max(x,0.f),1.f);}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float n1(float x,int k){float i=floorf(x),f=x-i;int a=(int)i;f=f*f*(3-2*f);float p=ff(h3(a,k,901)),q=ff(h3(a+1,k,901));return (p+(q-p)*f)*2-1;}
static inline float n3(float x,float y,float z){float X=floorf(x),Y=floorf(y),Z=floorf(z),u=x-X,v=y-Y,w=z-Z;int a=(int)X,b=(int)Y,c=(int)Z;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);
 auto G=[&](int i,int j,int k){return ff(h3(a+i,b+j,c+k));};
 float p=G(0,0,0)+(G(1,0,0)-G(0,0,0))*u,q=G(0,1,0)+(G(1,1,0)-G(0,1,0))*u,r=G(0,0,1)+(G(1,0,1)-G(0,0,1))*u,s=G(0,1,1)+(G(1,1,1)-G(0,1,1))*u;p+=(q-p)*v;r+=(s-r)*v;return (p+(r-p)*w)*2-1;}
static inline float fb3(float x,float y,float z,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*n3(x,y,z);x=x*2.03f+11.3f;y=y*2.03f+5.7f;z=z*2.03f+3.1f;a*=.5f;}return s;}
static void par_(int T,int n,const std::function<void(int,int)>&f){std::atomic<int>k{0};vector<std::thread>v;for(int t=0;t<T;t++)v.emplace_back([&,t]{int i;while((i=k++)<n)f(i,t);});for(auto&a:v)a.join();}
struct Drop{float x,y,z,vx,vy,vz,r,a,lum;uint8_t type;};       // type 0 streak, 1 soft
struct Item{float x0,y0,x1,y1,w,a,c[3],d;float soft;};
// how far something falls in time a, held back by the air. vt = its top speed
static inline void fall(float a,float vt,float v0,float&Y,float&v){const float g=9.81f;float a0=v0/g,p=g*(a+a0)/vt,q=g*a0/vt;auto lc=[](float x){return x+log1pf(expf(-2*x))-.6931472f;};Y=vt*vt/g*(lc(p)-lc(q));v=vt*tanhf(p);}
static inline float flow(float x){float b=.50f+.60f*n1(x*.36f+7.3f,1)+.34f*n1(x*1.07f+31.f,2);return ss(.10f,.80f,b);}
static float bil(const float*m,int w,int h,float x,float y){x=min(max(x,0.f),w-1.001f);y=min(max(y,0.f),h-1.001f);int i=(int)x,j=(int)y;float a=x-i,b=y-j;const float*q=m+(size_t)j*w+i;return (q[0]*(1-a)+q[1]*a)*(1-b)+(q[w]*(1-a)+q[w+1]*a)*b;}
struct Hand{const Par&P;const float*t;                    // rows: x y z wet
 bool when(float x,float&T)const{int lo=0,hi=P.nh-1;if(x<=t[0]||x>=t[(size_t)hi*4])return false;while(hi-lo>1){int m=(lo+hi)/2;if(t[m*4]<=x)lo=m;else hi=m;}float k=(x-t[lo*4])/max(t[hi*4]-t[lo*4],1e-6f);T=P.th0+(lo+k)*P.dth;return true;}
 void at(float T,float*o)const{float q=min(max((T-P.th0)/P.dth,0.f),P.nh-1.001f);int i=(int)q;q-=i;for(int k=0;k<4;k++)o[k]=t[i*4+k]*(1-q)+t[i*4+4+k]*q;}};
// all drops there are at this moment
static void rain(const Par&P,const Cam&c,const Hand&H,vector<vector<Drop>>&out){
 const float DX=.105f,DT=.03f;int j0=(int)floorf(P.x0/DX),j1=(int)ceilf(P.x1/DX),T=P.threads;out.assign(T,{});float hb[4]={0,-99,99,0};if(P.nh>1)H.at(P.T,hb);float ylo=P.gy0-.6f,yhi=P.gy0+P.gn[1]*P.gh+.3f,gxa=P.gx0,gxb=P.gx0+P.gn[0]*P.gh;
 par_(T,j1-j0,[&](int jj,int th){int j=j0+jj;vector<Drop>&O=out[th];uint32_t hj=h3(j,17,(int)P.seed);float xj=(j+.5f+.9f*(ff(hj)-.5f))*DX;if(xj<gxa-.4f||xj>gxb+.4f)return;
  float ed=min(ss(P.x0-.1f,P.x0+2.2f,xj),1-ss(P.x1-3.4f,P.x1+.1f,xj)),fl=flow(xj)*(.15f+.85f*ed),h1=ff(h3(j,18,3)),h2=ff(h3(j,19,3)),h4=ff(h3(j,20,3)),h5=ff(h3(j,23,3));float aj=fl*(.16f+2.7f*h1*h1*h1)+(h2>.72f?.16f*(.4f+.6f*ed):0.f)*(1-fl*.7f);if(aj<.02f)return;
  float layer=h4;float zj=-1.35f+.40f*layer,uz=.70f+.75f*layer+.30f*h5,lip=P.lip+.5f*n1(xj*.5f,5)+.12f*n1(xj*2.7f,6);
  float dx=xj-c.o[0],dy=min(max(c.o[1],1.f),8.f)-c.o[1],dz=.2f-c.o[2],dist=sqrtf(dx*dx+dy*dy+dz*dz);float lod=min(1.f,powf(5.2f/max(dist,1.f),1.7f))*P.lod;lod=max(lod,.03f);float big=powf(lod/P.lod,-.42f)*powf(P.lod,-.5f);
  float ca,cb,v_;(void)v_;
  // classes: 0 threads, 1 drops, 2 fine drops, 3 soft body, 4 strays far out in front
  static const float NC[5]={210,170,260,34,1.3f},VT0[5]={26,9,3.6f,18,16},VT1[5]={44,19,8.f,30,30};
  for(int cl_=0;cl_<5;cl_++){ // which births can be on the picture
   float y,v;ca=0;cb=6;{float lo=0,hi=6;for(int i=0;i<18;i++){float m=(lo+hi)/2;fall(m,VT1[cl_],1.3f,y,v);(lip+.7f-y>yhi?lo:hi)=m;}ca=lo;lo=0;hi=9;for(int i=0;i<18;i++){float m=(lo+hi)/2;fall(m,VT0[cl_],1.3f,y,v);(lip-.7f-y>ylo?lo:hi)=m;}cb=hi;}
   int k0=(int)floorf((P.T-cb)/DT),k1=(int)floorf((P.T-ca)/DT);
   for(int k=k0;k<=k1;k++){float tk=k*DT,pulse=expf(1.0f*n1(tk*8.5f+j*7.7f,11)+.75f*n1(tk*21.f+j*3.3f,12)+1.7f*n3(xj*1.7f+.3f*n1(tk*3.f,14),tk*6.5f,3.3f)+.9f*n3(xj*4.6f,tk*13.f,8.1f)-.55f);float p=aj*pulse*P.dens,bul=.50f*n3(xj*1.7f+.3f*n1(tk*3.f,14),tk*6.5f,3.3f)+.22f*n3(xj*4.6f,tk*13.f,8.1f);uint32_t hk=h3(j,k,cl_+40);Rng R{hk};
    float want=p*NC[cl_]*(cl_==3?max(lod,.25f):lod);if(cl_==4)want=(.25f+aj)*NC[4]*min(1.f,pulse)*lod;int n=(int)(want+R.f());if(n>40000)n=40000;
    for(int i=0;i<n;i++){float tb=(k+R.f())*DT,a=P.T-tb;float q0=R.f(),vt=VT0[cl_]+(VT1[cl_]-VT0[cl_])*q0*(cl_==2?q0:1.f);float r1=R.g(),r2=R.g(),r3=R.f(),r4=R.f(),r5=R.f(),r6=R.f();if(a<=0)continue;fall(a,vt,1.0f+.5f*h1,y,v);y=lip-y;if(y<ylo||y>yhi)continue;
     int l=(int)(r3*6.999f);uint32_t hl=h3(j,l,71);float age=min(a,2.2f),gx=(ff(hl)-.5f)*2,gz=(ff(hu(hl))-.5f)*2;
     // the thread this drop belongs to wanders as it leaves the lip; further down it wanders further
     float mx=n1(tb*5.5f+l*13.7f+j*3.1f,31)*.050f*age+n1(tb*14.f+l*3.7f+j*5.1f,32)*.018f*age+n1(tb*1.9f+j*2.3f,33)*.075f*age,mz=n1(tb*5.f+l*11.7f+j*2.1f,34)*.055f*age+n1(tb*2.1f+j*4.3f,35)*.09f*age;
     float sp,sl;if(cl_==0){sp=.004f+.004f*age;sl=.050f+.055f*age;}else if(cl_==1){sp=.012f+.030f*age;sl=.050f+.060f*age;}else if(cl_==2){sp=.045f+.085f*age;sl=.050f+.05f*age;}else if(cl_==3){sp=.012f+.018f*age;sl=.050f+.045f*age;}else{sp=.12f;sl=.1f;}
     Drop d;d.x=xj+gx*sl+mx+r1*sp;float kz=.55f;float zz=(1-expf(-kz*a))/kz;d.z=zj+(uz+bul+(cl_==4?.25f+1.5f*r4*r4*r4:0.f)+.10f*r2*(cl_==2?2.f:1.f))*zz+gz*sl*.8f+mz+r2*sp*.8f;d.y=y;d.vx=0;d.vy=-v;d.vz=uz*expf(-kz*a);d.type=0;
     d.lum=expf(.65f*(r5*2-1)+.40f*r2-.10f);if(r6>.985f)d.lum*=3.f;
     if(cl_==0){d.r=(.0010f+.0050f*r4*r4*r4)*big;d.a=.30f+.42f*r6*r6;d.type=3;d.vz=0;}
     else if(cl_==1){d.r=(.0006f+.0022f*r4*r4*r4*r4)*big;d.a=.40f+.35f*r5;}
     else if(cl_==2){d.r=(.0005f+.0007f*r4)*big;d.a=.45f;}
     else if(cl_==3){d.r=.005f+.020f*r4*r4;d.a=.16f+.22f*r5;d.type=1;d.lum=1;}
     else{d.r=(.0010f+.0026f*r4*r4)*sqrtf(big);d.a=.9f;d.lum*=1.3f;}
     // threads are longer than the shutter alone would make them: the water hangs together. they get shorter on the way down
     float ln=cl_==0?(.18f+.75f*r5*r5)*(1.25f-.30f*age):cl_==3?(.35f+.75f*r6):0.f;d.vx=ln;   // vx carries the extra length for the moment
     // her hand went through here
     float Th;if(H.when(d.x,Th)&&Th<P.T&&a-(P.T-Th)>0){float as=a-(P.T-Th),ys,vs,h[4];fall(as,vt,1.0f+.5f*h1,ys,vs);ys=lip-ys;H.at(Th,h);float zs=d.z-(uz)*(zz-(1-expf(-kz*as))/kz),e=(ys-h[1]),D_=P.T-Th;
       if(fabsf(e)<1.2f&&h[3]>.02f){float dep=ss(h[2]-.42f,h[2]-.12f,zs)*h[3],in=expf(-(e*e)/(.17f*.17f))*dep,rim=expf(-(fabsf(e)-.30f)*(fabsf(e)-.30f)/(.13f*.13f))*dep;
        if(in>.04f){if((cl_==0||cl_==3)&&r6<in*1.5f)continue;if(cl_!=0&&r4<in*.80f)continue;float k_=2.2f,m=(1-expf(-k_*D_))/k_;d.z+=in*(.7f+2.6f*r5*r5)*m;d.x+=in*(1.f+6.f*r3*r3)*m;d.y+=in*(.5f+4.5f*r1*r1*.5f)*m;d.vy*=1-.45f*in;d.lum*=1+.5f*in;}
        // the lips of the wound: water pushed up and down out of the way stands out as a white welt
        if(rim>.05f){float m=(1-expf(-3.f*D_))/3.f;d.y+=(e>0?.55f:-.35f)*rim*m;d.z+=.85f*rim*m*(.4f+r5);d.lum*=1+.45f*rim;}}}
     // her body keeps off the water that would fall in front of it
     if(P.nh>1&&d.z>hb[2]-.05f&&d.x>hb[0]-1.9f&&d.x<hb[0]+.55f&&d.y<hb[1]+1.3f){float e=min(ss(-1.9f,-1.3f,d.x-hb[0]),1-ss(.2f,.55f,d.x-hb[0]))*(1-ss(.8f,1.3f,d.y-hb[1]))*ss(-.05f,.08f,d.z-hb[2]);if(ff(hu(h3(k,i,j)))<e*(cl_==0||cl_==3?1.12f:.972f))continue;}
     O.push_back(d);}}}});
 // what her fingers throw: filaments that turn slowly, breaking into drops
 if(P.nh>1&&P.spray>0){const float DE=.006f;int k0=(int)floorf((P.T-1.0f)/DE),k1=(int)floorf(P.T/DE);par_(T,k1-k0+1,[&](int kk,int th){int k=k0+kk;Rng R{h3(k,5,555)};int n=(int)(2300*P.spray*P.lod);for(int i=0;i<n;i++){float te=(k+R.f())*DE,a=P.T-te;float r0=R.f(),r1=R.f(),r2=R.f(),r3=R.f(),r4=R.f(),g1=R.g(),g2=R.g(),g3=R.g();if(a<0||te<P.th0)continue;float h[4];H.at(te,h);if(r0>h[3])continue;
    int fi=(int)(r1*4.999f),q=(int)(r2*20.99f);bool fine=r3<.72f;float u=ff(h3(fi,q,61)),w=ff(h3(fi,q,62)),e=ff(h3(fi,q,63));float w1=n1(te*7.f+q*7.1f+fi*31.f,64),w2=n1(te*8.f+q*5.1f+fi*17.f,65),w3=n1(te*9.f+q*3.1f+fi*11.f,66);float j=fine?.75f:.16f;
    float vx=(1.5f+9.5f*u*u+1.6f*w1)+g1*j*1.6f,vy=(-1.5f+6.2f*w*w+1.5f*w2)+g2*j,vz=(.7f+3.9f*e+1.3f*w3)+g3*j,kd=fine?5.5f:1.9f;if(a>(fine?.55f:.95f)*(.4f+.6f*r4))continue;float m=(1-expf(-kd*a))/kd,ex=expf(-kd*a);Drop d;d.x=h[0]-.02f+vx*m;d.y=h[1]+(fi-2)*.022f+vy*m;d.z=h[2]+.05f+vz*m;float Y,v;fall(a,fine?4.f:13.f,0.f,Y,v);d.y-=Y;d.vx=0;d.vy=vy*ex-v;d.vz=0;float fade=cl(a*40)*cl(((fine?.55f:.95f)*(.4f+.6f*r4)-a)*8);
    d.r=(fine?.0004f+.0006f*r4:.0006f+.0030f*r4*r4*r4*r4)*powf(P.lod,-.35f)*(.6f+.4f*fade);d.a=(fine?.42f:.85f)*fade;d.lum=1.30f*expf(.45f*g3+.25f*g1);if(r4>.0f&&(i%17)==0){d.type=1;d.r=(.012f+.05f*r2)*(.35f+3.f*a);d.a=.075f*fade/(1+6*a);d.lum=1.25f;d.vx=.02f;out[th].push_back(d);continue;}d.type=2;d.vx=0;
    d.vz=vz*ex;/* its way across the picture */ Drop z=d;z.vx=vx*ex;z.type=2;out[th].push_back(z);}});}
}
extern "C" int fall_par(){return sizeof(Par);}
// tau: gn[0]*gn[1]*gn[2] optical depth towards the sun, amb: the same towards the open air.   returns how many drops were painted
extern "C" int fall_render(int W,int H,const Cam*c0,const Cam*c1,const Par*pp,const float*hand,const float*zb,const float*zb2,const float*shade,float*rgb,float*al,float*zw,float*rgb2,float*al2,float*zw2,float*tau,float*tamb){
 const Par&P=*pp;Hand hd{P,hand};vector<vector<Drop>>B;rain(P,*c0,hd,B);int nx=P.gn[0],ny=P.gn[1],nz=P.gn[2],T=P.threads;size_t N=(size_t)nx*ny*nz;vector<float>D(N,0.f);float ih=1/P.gh;
 // water on the grid
 {vector<vector<float>>pt(T);par_(T,T,[&](int t,int){pt[t].assign(N,0.f);for(const Drop&d:B[t]){float L=d.type==1?d.vx+.1f:(d.type==0||d.type==3)?d.vx*.6f+.03f:.03f;float area=2*d.r*L*d.a*(d.type==1?1.0f:1.f);float x=(d.x-P.gx0)*ih-.5f,y=(d.y-P.gy0)*ih-.5f,z=(d.z-P.gz0)*ih-.5f;int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);if(i<0||j<0||k<0||i>=nx-1||j>=ny-1||k>=nz-1)continue;float u=x-i,v=y-j,w=z-k;float*q=&pt[t][((size_t)i*ny+j)*nz+k];size_t dj=nz,di=(size_t)ny*nz;
    q[0]+=area*(1-u)*(1-v)*(1-w);q[1]+=area*(1-u)*(1-v)*w;q[dj]+=area*(1-u)*v*(1-w);q[dj+1]+=area*(1-u)*v*w;q[di]+=area*u*(1-v)*(1-w);q[di+1]+=area*u*(1-v)*w;q[di+dj]+=area*u*v*(1-w);q[di+dj+1]+=area*u*v*w;}});
  float k=ih*ih*ih;par_(T,nx,[&](int i,int){size_t a=(size_t)i*ny*nz;for(size_t e=a;e<a+(size_t)ny*nz;e++){float s=0;for(int t=0;t<T;t++)s+=pt[t][e];D[e]=s*k*P.edge;}});}
 // towards the sun, one sheet of the grid after another (the sun stands on the side of +x)
 {float sy=P.S[1]/P.S[0],sz=P.S[2]/P.S[0],st=P.gh/P.S[0];size_t A=(size_t)ny*nz;for(int i=nx-1;i>=0;i--){float*q=tau+i*A;const float*d=&D[i*A];if(i==nx-1){for(size_t e=0;e<A;e++)q[e]=d[e]*st*.5f;continue;}const float*pr=tau+(i+1)*A;const float*dp=&D[(i+1)*A];par_(1,1,[&](int,int){for(int j=0;j<ny;j++)for(int k=0;k<nz;k++){float y=j+sy,z=k+sz;float o=0,od=0;if(y<ny-1&&z<nz-1){o=bil(pr,nz,ny,z,y);od=bil(dp,nz,ny,z,y);}else if(z<nz-1){o=bil(pr,nz,ny,z,(float)ny-1.01f);}q[(size_t)j*nz+k]=o+(d[(size_t)j*nz+k]*.5f+od*.5f)*st;}});}}
 // towards the open air in front, a little upward
 par_(T,nx,[&](int i,int){size_t A=(size_t)i*ny*nz;float*q=tamb+A;const float*d=&D[A];for(int k=nz-1;k>=0;k--)for(int j=0;j<ny;j++){float o=0;if(k<nz-1){float y=min(j+.45f,ny-1.001f);int y0=(int)y;float f=y-y0;o=q[(size_t)y0*nz+k+1]*(1-f)+q[(size_t)(y0+1)*nz+k+1]*f;}q[(size_t)j*nz+k]=o+d[(size_t)j*nz+k]*P.gh*1.1f;}});
 auto look=[&](const float*g,float x,float y,float z){x=min(max((x-P.gx0)*ih-.5f,0.f),nx-1.001f);y=min(max((y-P.gy0)*ih-.5f,0.f),ny-1.001f);z=min(max((z-P.gz0)*ih-.5f,0.f),nz-1.001f);int i=(int)x,j=(int)y,k=(int)z;float u=x-i,v=y-j,w=z-k;const float*q=g+((size_t)i*ny+j)*nz+k;size_t dj=nz,di=(size_t)ny*nz;auto L=[&](const float*a){return a[0]*(1-w)+a[1]*w;};return (L(q)*(1-v)+L(q+dj)*v)*(1-u)+(L(q+di)*(1-v)+L(q+di+dj)*v)*u;};
 // drops -> marks on the picture
 float F=W*.5f/c0->tw,F1=W*.5f/c1->tw;vector<vector<Item>>I(T);par_(T,T,[&](int t,int){vector<Item>&O=I[t];O.reserve(B[t].size());for(const Drop&d:B[t]){float qx=d.x-c0->o[0],qy=d.y-c0->o[1],qz=d.z-c0->o[2];float zc=qx*c0->Z[0]+qy*c0->Z[1]+qz*c0->Z[2];if(zc<.35f)continue;float xc=qx*c0->X[0]+qy*c0->X[1]+qz*c0->X[2],yc=qx*c0->Y[0]+qy*c0->Y[1]+qz*c0->Y[2];float X=W*.5f+(xc/zc-c0->ox)*F,Y=H*.5f-(yc/zc-c0->oy)*F;float m=F*.6f/zc+40;if(X<-m||Y<-m||X>W+m||Y>H+m)continue;
    // where it is when the shutter closes; the camera's own movement counts only a third, so that threads stay upright and sharp
    float tw_=P.shut*P.slow,vx=d.type==2?d.vx:0,L=d.type==2?0:d.vx;float ex=d.x+vx*tw_,ey=d.y+d.vy*tw_,ez=d.z+d.vz*tw_;float ax=ex-c1->o[0],ay=ey-c1->o[1],az=ez-c1->o[2],z1=ax*c1->Z[0]+ay*c1->Z[1]+az*c1->Z[2];if(z1<.3f)continue;float X1=W*.5f+((ax*c1->X[0]+ay*c1->X[1]+az*c1->X[2])/z1-c1->ox)*F1,Y1=H*.5f-((ay*c1->Y[1]+ax*c1->Y[0]+az*c1->Y[2])/z1-c1->oy)*F1;
    // without the camera's move
    float bx=ex-c0->o[0],by=ey-c0->o[1],bz=ez-c0->o[2],z2=bx*c0->Z[0]+by*c0->Z[1]+bz*c0->Z[2],X2=W*.5f+((bx*c0->X[0]+by*c0->X[1]+bz*c0->X[2])/z2-c0->ox)*F,Y2=H*.5f-((bx*c0->Y[0]+by*c0->Y[1]+bz*c0->Y[2])/z2-c0->oy)*F;float sid=fabsf(X1-X2);/* a long thread is not tilted by the camera's move but drawn out sideways */ float cs=d.type==2?.25f:d.type==0?.12f:.02f;X1=X2+(X1-X2)*cs;Y1=Y2+(Y1-Y2)*cs;
    Item q;q.x0=X;q.y0=Y;q.x1=X1;q.y1=Y1;float px=F/zc;if(L>0){float ux=c0->X[1]*px,uy=-c0->Y[1]*px;/* a metre of height on the picture */ q.x0+=ux*L;q.y0+=uy*L;}
    q.d=sqrtf(qx*qx+qy*qy+qz*qz);float co=c0->lens>0?c0->lens*fabsf(1/zc-1/c0->focus)*F:0;float w=d.r*px,a=d.a;if(d.type==0||d.type==2)w=min(w,W*(d.type==2?.00062f:.00080f));if(d.type==1||d.type==3)co=hypotf(co,sid*.06f);float w2=max(sqrtf(w*w+co*co),.50f);a*=min(1.f,w/w2);if(d.type==2){float l=hypotf(q.x1-q.x0,q.y1-q.y0);a*=(l+2*w2>0)?1.f:1.f;}a*=.10f+.90f*ss(1.3f,3.5f,zc);q.w=w2;q.a=a;q.soft=d.type==1?1:d.type==3?2:0;if(a<.003f)continue;
    float ts=look(tau,d.x,d.y,d.z),ta=look(tamb,d.x,d.y,d.z);float sh=1;if(shade){float s_=(P.kz-d.z)/P.S[2];float hx=d.x+P.S[0]*s_,hy=d.y+P.S[1]*s_;(void)hx;(void)hy;sh=bil(shade,P.kn[0],P.kn[1],(hx-P.kx0)/P.kh,(hy-P.ky0)/P.kh);}
    float mu=(qx*P.S[0]+qy*P.S[1]+qz*P.S[2])/q.d;float ph=.62f+2.3f*powf(max(mu,0.f),7.f)+.30f*powf(max(-mu,0.f),3.f);
    static const float ks[3]={1.05f,.72f,.68f},kd[3]={.62f,.16f,.13f},ka[3]={1.0f,.56f,.50f};
    for(int e=0;e<3;e++){float s=P.sunc[e]*sh*(.80f*expf(-ts*ks[e])*ph+.16f*expf(-ts*kd[e]));float am=P.amb[e]*(.85f*expf(-ta*ka[e])+.15f);q.c[e]=(s*.3183f+am*.62f)*d.lum+P.deep[e]*(1-expf(-ta*.5f));}
    O.push_back(q);}});
 size_t n=0;for(auto&v:I)n+=v.size();vector<const Item*>all(n);{size_t k=0;for(auto&v:I)for(auto&q:v)all[k++]=&q;}
 // far to near
 vector<uint32_t>cnt(65537,0),ord(n);vector<uint16_t>key(n);float dmin=1e9,dmax=0;for(auto q:all){dmin=min(dmin,q->d);dmax=max(dmax,q->d);}float kk=65535.f/max(1/dmin-1/dmax,1e-9f);for(size_t i=0;i<n;i++){key[i]=(uint16_t)min(65535.f,max(0.f,(1/all[i]->d-1/dmax)*kk));cnt[key[i]+1]++;}for(int i=0;i<65536;i++)cnt[i+1]+=cnt[i];for(size_t i=0;i<n;i++)ord[cnt[key[i]]++]=i;
 int NB=max(8,H/12);vector<vector<uint32_t>>bl(NB);auto bnd=[&](int b){return (int)((int64_t)H*b/NB);};{vector<int>row(H+1);for(int b=0;b<NB;b++)for(int y=bnd(b);y<bnd(b+1);y++)row[y]=b;for(uint32_t o:ord){const Item&q=*all[o];float e=q.w*(q.soft==1?2.2f:1.f)+1.5f;int a=(int)floorf(min(q.y0,q.y1)-e),b=(int)ceilf(max(q.y0,q.y1)+e);if(b<0||a>=H)continue;a=max(a,0);b=min(b,H-1);for(int k=row[a];k<=row[b];k++)bl[k].push_back(o);}}
 par_(T,NB,[&](int b,int){int ya=bnd(b),yb=bnd(b+1);for(uint32_t o:bl[b]){const Item&q=*all[o];float dx=q.x1-q.x0,dy=q.y1-q.y0,l2=dx*dx+dy*dy,il=l2>1e-6f?1/l2:0;float w=q.w,rr=q.soft==1?w*2.2f:w+.5f;float ylo=min(q.y0,q.y1)-rr,yhi=max(q.y0,q.y1)+rr;int a=max(ya,(int)ceilf(ylo-.5f)),e=min(yb-1,(int)floorf(yhi-.5f));
    float len=sqrtf(l2),nxl=len>1e-3f?fabsf(dy)/len:0.f;bool up=fabsf(dy)>.35f*len&&len>2.f;
    for(int y=a;y<=e;y++){float py=y+.5f;float xa,xb;if(up){float s=(py-q.y0)/dy;float s0=min(max(s,0.f),1.f);float xc=q.x0+dx*s0;float h=rr/max(nxl,.2f)+((s<0||s>1)?0.f:0.f);xa=xc-h;xb=xc+h;}else{xa=min(q.x0,q.x1)-rr;xb=max(q.x0,q.x1)+rr;}
     int i=max(0,(int)ceilf(xa-.5f)),k=min(W-1,(int)floorf(xb-.5f));size_t R=(size_t)y*W;for(int x=i;x<=k;x++){float bn=q.soft==1?.40f:q.soft==2?.16f:0.f;bool on1=zb[R+x]+bn*.5f>=q.d,on2=zb2&&zb2[R+x]>0&&zb2[R+x]+bn*.5f>=q.d;if(!on1&&!on2)continue;float ux=x+.5f-q.x0,uy=py-q.y0,s=min(max((ux*dx+uy*dy)*il,0.f),1.f);float ex=ux-dx*s,ey=uy-dy*s,d2=ex*ex+ey*ey;float cv;if(q.soft==1){float g=d2/(w*w);if(g>4.8f)continue;cv=max(0.f,1-g*.2083f);cv*=cv;cv*=.35f+.65f*(4*s*(1-s));}else{float d=sqrtf(d2);cv=cl(w+.5f-d);if(cv<=0)continue;cv*=q.soft==2?.10f+3.6f*s*(1-s):.42f+.58f*ss(0.f,.45f,s);}
       float A0=q.a*cv;auto lay=[&](float*rg,float*a_,float*z_,float dd){float A=bn>0?A0*cl((dd-q.d)/bn+.5f):A0,j=1-A;float*c=rg+3*(R+x);c[0]=c[0]*j+q.c[0]*A;c[1]=c[1]*j+q.c[1]*A;c[2]=c[2]*j+q.c[2]*A;a_[R+x]=a_[R+x]*j+A;z_[R+x]=z_[R+x]*j+q.d*A;};if(on1)lay(rgb,al,zw,zb[R+x]);if(on2)lay(rgb2,al2,zw2,zb2[R+x]);}}}});
 return (int)n;}
// the picture behind the water, seen through it, and then the wet air in front of everything
// mist: K slices of a small picture w x h; vis says which of its points the sun reaches (0..1); dist = where the slices end (K+1)
struct Mist{float base,hb,veil,air,wake,bow;float sun[3],amb[3];float T;int K,w,h;};
extern "C" int fall_mistsize(){return sizeof(Mist);}
extern "C" void fall_mist(int W,int H,const Cam*c,const Par*pp,const Mist*mm,const float*hand,const float*dist,const float*tm,const float*vis,const float*tau,const float*zb,const float*rgb,const float*al,const float*zw,const float*bgT,float*x){
 const Par&P=*pp;const Mist&M=*mm;Hand hd{P,hand};int nx=P.gn[0],ny=P.gn[1],nz=P.gn[2],K=M.K,w=M.w,h=M.h,T=P.threads;float ih=1/P.gh;vector<float>A((size_t)(K+1)*w*h*4,0.f);
 par_(T,h,[&](int y,int){for(int x_=0;x_<w;x_++){float sx=(2*(x_+.5f)/w-1)*c->tw+c->ox,sy=(1-2*(y+.5f)/h)*c->tw*H/W+c->oy;float d[3];for(int e=0;e<3;e++)d[e]=c->Z[e]+sx*c->X[e]+sy*c->Y[e];float l=1/sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);for(int e=0;e<3;e++)d[e]*=l;float mu=d[0]*P.S[0]+d[1]*P.S[1]+d[2]*P.S[2];float ph=.26f+.95f*powf(max(mu,0.f),4.f)+2.4f*powf(max(mu,0.f),16.f);
   float th=acosf(min(max(-mu,-1.f),1.f))*57.2958f;auto G=[&](float a,float s){float q=(th-a)/s;return expf(-q*q);};float bow[3]={G(42.6f,.85f),G(41.5f,.85f),G(40.5f,.95f)};float inner=.10f*ss(43.f,39.f,th);
   float acc[3]={0,0,0},Tr=1;for(int k=0;k<=K;k++){float*q=&A[((size_t)k*h+y)*w*4+x_*4];q[0]=acc[0];q[1]=acc[1];q[2]=acc[2];q[3]=Tr;if(k==K)break;size_t id=((size_t)k*h+y)*w+x_;float s=tm[id],px=c->o[0]+d[0]*s,py=c->o[1]+d[1]*s,pz=c->o[2]+d[2]*s;float den=M.air;
     float ex=ss(P.x0-7,P.x0-1.f,px)*(1-ss(P.x1-1.f,P.x1+6,px)),ex2=ss(P.x0-7,P.x0-1.f,px)*(1-ss(P.x1+20.f,P.x1+46,px));
     if(py<9&&pz<16&&pz>-14){float t=M.T;float b=fb3(px*.55f+t*.10f,py*.55f-t*.62f,pz*.55f-t*.9f,4)*1.9f+.5f,b2=fb3(px*1.3f,py*.7f+t*2.2f,pz*1.3f-t*.8f,3)*1.9f+.5f;
      float ba=M.base*ex2*expf(-max(py,0.f)/M.hb)*expf(-max(pz-1.f-.35f*max(px-P.x1+4,0.f),0.f)/3.6f)*(.12f+1.9f*ss(.30f,.95f,b));float ve=M.veil*ex*expf(-powf((pz-.75f)/.75f,2.f))*(.10f+1.5f*ss(.35f,.95f,b2))*(.35f+.65f*flow(px));den+=ba+ve;
      float Th;if(M.wake>0&&hd.when(px,Th)&&Th<P.T){float D=P.T-Th,g[4];hd.at(Th,g);if(D<1.4f){float r=.10f+1.15f*(1-expf(-1.7f*D)),cy=g[1]+.35f*D-1.6f*D*D,cz=g[2]+.15f+1.5f*(1-expf(-1.5f*D));float e2=((py-cy)*(py-cy)*.8f+(pz-cz)*(pz-cz))/(r*r);if(e2<6)den+=M.wake*g[3]*expf(-e2)*(.05f/(r*r+.02f))*(1-ss(.7f,1.4f,D))*(.35f+1.3f*ss(.3f,.9f,b2));}}}
     float gt=1;{float gx=(px-P.gx0)*ih-.5f,gy=(py-P.gy0)*ih-.5f,gz=(pz-P.gz0)*ih-.5f;if(gx>=0&&gy>=0&&gz>=0&&gx<nx-1&&gy<ny-1&&gz<nz-1){int i=(int)gx,j=(int)gy,k2=(int)gz;float u=gx-i,v=gy-j,q2=gz-k2;const float*g=tau+((size_t)i*ny+j)*nz+k2;size_t dj=nz,di=(size_t)ny*nz;auto L=[&](const float*a){return a[0]*(1-q2)+a[1]*q2;};gt=expf(-.55f*((L(g)*(1-v)+L(g+dj)*v)*(1-u)+(L(g+di)*(1-v)+L(g+di+dj)*v)*u));}}
     float f=1-expf(-den*(dist[k+1]-dist[k])),lit=vis[id]*gt;for(int e=0;e<3;e++)acc[e]+=Tr*f*(M.sun[e]*lit*(ph+M.bow*bow[e]+inner)+M.amb[e]);Tr*=1-f;}}});
 // the slices are small and their rays start at odd places: smooth them, or a net shows
 par_(T,K+1,[&](int k,int){float*q=&A[(size_t)k*h*w*4];vector<float>t((size_t)w*h*4);static const float g[5]={.0625f,.25f,.375f,.25f,.0625f};for(int y=0;y<h;y++)for(int i=0;i<w;i++)for(int e=0;e<4;e++){float s=0;for(int m=-2;m<=2;m++)s+=g[m+2]*q[(y*w+min(max(i+m,0),w-1))*4+e];t[(y*w+i)*4+e]=s;}for(int y=0;y<h;y++)for(int i=0;i<w;i++)for(int e=0;e<4;e++){float s=0;for(int m=-2;m<=2;m++)s+=g[m+2]*t[(min(max(y+m,0),h-1)*w+i)*4+e];q[(y*w+i)*4+e]=s;}});
 par_(T,H,[&](int y,int){float v=(y+.5f)*h/H-.5f;int j=(int)floorf(v);float b=v-j;int j0=min(max(j,0),h-1),j1=min(max(j+1,0),h-1);for(int i=0;i<W;i++){size_t o=(size_t)y*W+i;float u=(i+.5f)*w/W-.5f;int a=(int)floorf(u);float f=u-a;int a0=min(max(a,0),w-1),a1=min(max(a+1,0),w-1);
   auto at=[&](float z,float*q){int k=0;while(k<K-1&&z>dist[k+1])k++;float g=cl((z-dist[k])/(dist[k+1]-dist[k]));for(int e=0;e<4;e++){float s=0;for(int m=0;m<2;m++){const float*r=&A[(size_t)(k+m)*h*w*4];float p=(r[(j0*w+a0)*4+e]*(1-f)+r[(j0*w+a1)*4+e]*f)*(1-b)+(r[(j1*w+a0)*4+e]*(1-f)+r[(j1*w+a1)*4+e]*f)*b;s+=p*(m?g:1-g);}q[e]=s;}};
   float m0[4],m1[4],al_=al[o];at(min(zb[o],dist[K]),m0);float zq=al_>1e-3f?zw[o]/al_:zb[o];at(min(zq,dist[K]),m1);
   for(int e=0;e<3;e++){float back=x[o*3+e]*(bgT?bgT[o*3+e]:1.f);back=back*m0[3]+m0[e];float wat=rgb[o*3+e]*m1[3]+m1[e]*al_;x[o*3+e]=back*(1-al_)+wat;}}});}
// how the rock behind the water gets its light: through the water
extern "C" void fall_behind(int W,int H,const Cam*c,const Par*pp,const float*tau,const float*tamb,const float*zb,float*o){const Par&P=*pp;int nx=P.gn[0],ny=P.gn[1],nz=P.gn[2];float ih=1/P.gh;par_(P.threads,H,[&](int y,int){for(int x=0;x<W;x++){float*q=o+3*((size_t)y*W+x);q[0]=q[1]=q[2]=1;float t=zb[(size_t)y*W+x];if(t>60)continue;float sx=(2*(x+.5f)/W-1)*c->tw+c->ox,sy=(1-2*(y+.5f)/H)*c->tw*H/W+c->oy;float d[3];for(int e=0;e<3;e++)d[e]=c->Z[e]+sx*c->X[e]+sy*c->Y[e];float l=t/sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);float px=c->o[0]+d[0]*l,py=c->o[1]+d[1]*l,pz=c->o[2]+d[2]*l;if(px<P.x0-3||px>P.x1+2||pz>.2f)continue;
   float zz=max(pz,P.gz0+P.gh);float gx=px+(zz-pz)*P.S[0]/P.S[2],gy=py+(zz-pz)*P.S[1]/P.S[2];int i=(int)((gx-P.gx0)*ih),j=(int)((gy-P.gy0)*ih),k=(int)((zz-P.gz0)*ih);if(i<0||i>=nx||k<0||k>=nz)continue;j=min(max(j,0),ny-1);float ts=tau[((size_t)i*ny+j)*nz+k];int i2=min(max((int)((px-P.gx0)*ih),0),nx-1),j2=min(max((int)((py-P.gy0)*ih),0),ny-1);float ta=tamb[((size_t)i2*ny+j2)*nz+k];float s=ss(.2f,-.8f,pz);
   static const float kk[3]={.95f,.62f,.58f};for(int e=0;e<3;e++)q[e]=1-s+s*(.62f*expf(-ts*kk[e])+.38f*expf(-ta*kk[e]*.6f));}});}
