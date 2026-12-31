// the cloud of cloud.c for the final film: the same shapes and the same light, but drawn at full size with fine steps, 16 points at a time (AVX-512).
// the light inside the cloud (how much cloud lies towards the Sun, above, below, and where a sunbeam falls) is worked out first on a coarse grid that follows the view; fine shapes shade themselves on top.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC cloudf.c -o libcloudf.so -lm
#include <immintrin.h>
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
typedef __m512 F;typedef __m512i I;typedef __mmask16 M;
#define S(a) _mm512_set1_ps(a)
#define MX _mm512_max_ps
#define MN _mm512_min_ps
static uint32_t*NT=0;
void set_noise(const unsigned char*n){if(!NT)NT=aligned_alloc(64,(size_t)128*128*128*4);for(int k=0;k<128;k++)for(int j=0;j<128;j++)for(int i=0;i<128;i++){int i1=(i+1)&127,j1=(j+1)&127;
#define N(a,b) ((uint32_t)n[((k)*128+(b))*128+(a)])
 NT[(k*128+j)*128+i]=N(i,j)|N(i1,j)<<8|N(i,j1)<<16|N(i1,j1)<<24;}}
static inline F n3(F x,F y,F z){F fx=_mm512_roundscale_ps(x,9),fy=_mm512_roundscale_ps(y,9),fz=_mm512_roundscale_ps(z,9);I m=_mm512_set1_epi32(127),i=_mm512_and_si512(_mm512_cvttps_epi32(fx),m),j=_mm512_and_si512(_mm512_cvttps_epi32(fy),m),k=_mm512_cvttps_epi32(fz),k1=_mm512_and_si512(_mm512_add_epi32(k,_mm512_set1_epi32(1)),m);k=_mm512_and_si512(k,m);
 x-=fx;y-=fy;z-=fz;x=x*x*(S(3)-S(2)*x);y=y*y*(S(3)-S(2)*y);z=z*z*(S(3)-S(2)*z);I b=_mm512_or_si512(_mm512_slli_epi32(j,7),i),p=_mm512_i32gather_epi32(_mm512_or_si512(_mm512_slli_epi32(k,14),b),NT,4),q=_mm512_i32gather_epi32(_mm512_or_si512(_mm512_slli_epi32(k1,14),b),NT,4),o=_mm512_set1_epi32(255);
#define B(v,s) _mm512_cvtepi32_ps(_mm512_and_si512(_mm512_srli_epi32(v,s),o))
 F a0=B(p,0),a1=B(p,8),a2=B(p,16),a3=_mm512_cvtepi32_ps(_mm512_srli_epi32(p,24)),c0=B(q,0),c1=B(q,8),c2=B(q,16),c3=_mm512_cvtepi32_ps(_mm512_srli_epi32(q,24));a0+=(a1-a0)*x;a2+=(a3-a2)*x;c0+=(c1-c0)*x;c2+=(c3-c2)*x;a0+=(a2-a0)*y;c0+=(c2-c0)*y;return (a0+(c0-a0)*z)*S(1/127.5f)-S(1);}
static inline F cl(F x,float a,float b){return MN(MX(x,S(a)),S(b));}
static inline F ss(float a,float b,F x){x=cl((x-S(a))*S(1/(b-a)),0,1);return x*x*(S(3)-S(2)*x);}
static inline F ex(F x){x=MX(x,S(-80))*S(1.44269504f);F n=_mm512_roundscale_ps(x,8);x-=n;F p=S(1.8775767e-3f);p=p*x+S(8.9893397e-3f);p=p*x+S(5.5826318e-2f);p=p*x+S(2.4015361e-1f);p=p*x+S(6.9315308e-1f);p=p*x+S(9.9999994e-1f);return _mm512_scalef_ps(p,n);}
static inline F ab(F x){return _mm512_abs_ps(x);}
static inline F lg(F x){F e=_mm512_getexp_ps(x),m=_mm512_getmant_ps(x,_MM_MANT_NORM_1_2,_MM_MANT_SIGN_zero)-S(1);F p=S(.0440f);p=p*m+S(-.1925f);p=p*m+S(.4165f);p=p*m+S(-.7105f);p=p*m+S(1.4422f);return (e+p*m)*S(.693147f);}      // good to about .0005
typedef struct{float z0,z1,wisp0,dens,haze,cut,fine,size,deck,ext,amb[3],sun[3],low[3],g,tmax,step0,grow,soft,hsun,skirt,nk;} Cl;
// st0,gr: steps (km) · crisp: 1 = edges as soft as before, smaller = sharper · thr: how strong the threads are at the torn edges, thf: how many a km · beam: strength of the sunbeam, bd: darkness beside it, the beam's place b0[3] (a point on its axis) and half width bw (km)
typedef struct{float st0,gr,crisp,thr,thf,beam,bd,b0[3],bw,px,local,axis[3],form,bh,cleft,edge;} Ex;
static inline F cover(const Cl*c,F z){if(c->deck<=0)return S(1);F a=ss(c->z0,c->z1,z),b=S(.34f)*ss(c->wisp0,c->z0,z),v=_mm512_mask_blend_ps(_mm512_cmp_ps_mask(a,S(0),_CMP_GT_OQ),b,b+(S(1)-b)*a);return S(1)+S(c->deck)*(v-S(1));}
static inline F big(const Cl*c,F x,F y,F z,F*X,F*Y){float k=14.2f/c->size;F w=n3(x*S(k*.23f)+S(11),y*S(k*.23f)+S(5),z*S(k*.23f)+S(70));F xx=x+S(1.6f)*w,yy=y+S(1.3f)*w;*X=xx;*Y=yy;return S(.56f)*n3(xx*S(k),yy*S(k),z*S(k*1.25f))+S(.30f)*n3(xx*S(k*2.31f)+S(17),yy*S(k*2.31f)+S(3),z*S(k*2.9f)+S(9));}
static inline F lo_(const Cl*c,F cv,F er){return S(-.75f)+S(1.55f)*(S(c->cut)+(S(1)-cv)*S(1-c->cut))+er;}
static inline F ramp(const Cl*c,F q,F cv){q=cl(q,0,1);return S(c->dens)*q*q*(S(3)-S(2)*q)*(S(.35f)+S(.65f)*cv);}
// the small shapes are turned against the big ones, so that no two sizes line up on the same grid
#define TURN(x,y,z) F x##_=S(.80f)*x+S(.48f)*y+S(.36f)*z,y##_=S(-.60f)*x+S(.64f)*y+S(.48f)*z,z##_=S(-.60f)*y+S(.80f)*z;
// thickness with one more size of shapes, for the coarse light
static inline F dlow(const Cl*c,F x,F y,F z,int oct,F er){F X,Y,cv=cover(c,z),e=big(c,x,y,z,&X,&Y);float k=14.2f/c->size;if(oct>2){TURN(X,Y,z)F d=n3(X_*S(k*5.7f)+e*S(1.5f),Y_*S(k*5.7f)+S(40),z_*S(k*6.9f)+S(3));e+=S(c->fine*.16f)*(S(1)-S(2)*ab(d));}return _mm512_maskz_mov_ps(_mm512_cmp_ps_mask(cv,S(.001f),_CMP_GT_OQ),ramp(c,(e-lo_(c,cv,er))*S(1/c->soft),cv));}
static inline F small(const Cl*c,const Ex*E,F e,F X,F Y,F x,F y,F z,F t){float k=14.2f/c->size;F r=t*S(E->px);      // r = km a point of the picture covers. shapes smaller than about two points are left out, softly
#define KEEP(cell) (S(1)-ss(.30f,.80f,r*S(k*(cell))))
 TURN(X,Y,z)F d=n3(X_*S(k*5.7f)+e*S(1.5f),Y_*S(k*5.7f)+S(40),z_*S(k*6.9f)+S(3));F f=S(.16f)*(S(1)-S(2)*ab(d));F u=S(.36f)*x+S(.48f)*y-S(.80f)*z,v=S(-.80f)*x+S(.60f)*y,w=S(.48f)*x+S(.64f)*y+S(.60f)*z;
 d=n3(u*S(k*13)+f*S(18),v*S(k*13)+S(8)+e*S(2),w*S(k*15));f+=S(.085f)*(S(1)-S(2)*ab(d))*KEEP(13.f);
 F u2=S(.6f)*u+S(.8f)*v,v2=S(-.8f)*u+S(.6f)*v;d=n3(u2*S(k*30)+S(7),v2*S(k*30)+f*S(20),w*S(k*33));f+=S(.055f)*(S(1)-S(2)*ab(d))*KEEP(30.f);
 d=n3(u*S(k*67)+S(3)+f*S(25),w*S(k*67),v*S(k*71)+S(50));f+=S(.036f)*d*KEEP(67.f);return S(c->fine)*f;}
// threads: where two curled sheets cross there is a line. long along the axis the cloud streams, thin across
static inline F thread(const Ex*E,F x,F y,F z,F e){F a=x*S(E->axis[0])+y*S(E->axis[1])+z*S(E->axis[2]);float f=E->thf;F X=(x-a*S(.62f*E->axis[0]))*S(f),Y=(y-a*S(.62f*E->axis[1]))*S(f),Z=(z-a*S(.62f*E->axis[2]))*S(f);
 F w1=n3(X*S(.31f)+S(3),Y*S(.31f),Z*S(.31f)+S(22)),w2=n3(X*S(.31f)+S(60),Y*S(.31f)+S(9),Z*S(.31f));X+=S(1.5f)*w1;Y+=S(1.5f)*w2;Z+=S(1.1f)*(w1-w2);
 F p=ab(n3(X,Y,Z)),q=ab(n3(X*S(.83f)+S(41),Y*S(.83f)+S(13),Z*S(.83f)+S(77))),l=MX(S(1)-p*S(4.2f),S(0));F s=ab(n3(X*S(2.3f)+S(5),Y*S(2.3f)+w1*S(2),Z*S(2.3f)));F v=l*(S(.35f)+S(.65f)*MX(S(1)-q*S(2.6f),S(0)));return v+S(.55f)*MX(S(1)-s*S(4),S(0))*MX(S(1)-q*S(1.7f),S(0));}
// the shaft lies in a cleft of the cloud, open towards the camera (cd): how far the cloud is worn away here
static inline F clef(const Ex*E,const float*sun,const float*cd,F x,F y,F z,F*core){F px=x-S(E->b0[0]),py=y-S(E->b0[1]),pz=z-S(E->b0[2]),al=px*S(sun[0])+py*S(sun[1])+pz*S(sun[2]);px-=al*S(sun[0]);py-=al*S(sun[1]);pz-=al*S(sun[2]);
 F a=px*S(cd[0])+py*S(cd[1])+pz*S(cd[2]),k=_mm512_mask_blend_ps(_mm512_cmp_ps_mask(a,S(0),_CMP_GT_OQ),S(0),a*S(.72f));px-=k*S(cd[0]);py-=k*S(cd[1]);pz-=k*S(cd[2]);F d=_mm512_sqrt_ps(px*px+py*py+pz*pz)*S(1/E->bw);F n=n3(px*S(.50f)+S(9),py*S(.50f)+S(31),pz*S(.50f)+S(4)),m=n3(px*S(1.35f)+S(2),py*S(1.35f)+S(3),pz*S(1.35f)+S(55)),dd=d+k*S(2.2f/E->bw);      // a bundle of unequal rays, brightest above, lost below
 *core=ex(-dd*dd*S(1.1f))*(S(.18f)+S(.82f)*ss(-.42f,.55f,S(.8f)*n+S(.45f)*m))*ss(-10.f,4.f,al)*ex(-al*al*S(1/(20.f*20.f)));return S(E->cleft)*(S(1)-ss(.3f,2.1f,d))*ex(-al*al*S(1/(14.f*14.f)));}
static inline float sf(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static inline F hg(F c,float g){F d=S(1+g*g)-S(2*g)*c;return S(1-g*g)/(d*_mm512_sqrt_ps(d));}
#define GC 6
void cloud(const double*e,const double*R3,double f,int w,int h,const float*sun,const Cl*c,const Ex*E,int frame,float*out,float*tr,const float*ero,const float*eroG,int gw,int gh,int gd,float lit,float tn,float*out1,float*tr1){
 static const float LS[6]={.35f,.9f,1.9f,3.8f,7.4f,14.f};
 float cd[3]={0,0,1};if(E->cleft>0){float q=0;for(int b=0;b<3;b++){cd[b]=e[b]-E->b0[b];}for(int b=0;b<3;b++)q+=cd[b]*sun[b];for(int b=0;b<3;b++)cd[b]-=q*sun[b];q=sqrtf(cd[0]*cd[0]+cd[1]*cd[1]+cd[2]*cd[2])+1e-6f;for(int b=0;b<3;b++)cd[b]/=q;}
 // ---- the coarse light. slice k lies at t = T0*(exp(k*dk)-1)
 const float T0=3.f,dk=logf(1+c->tmax/T0)/(gd-1);float*G=aligned_alloc(64,((size_t)gw*gh*gd*GC*4+63)/64*64+256);const float cw=(float)w/(gw-1),ch=(float)h/(gh-1);
#pragma omp parallel for schedule(dynamic,2) collapse(2)
 for(int k=0;k<gd;k++)for(int j=0;j<gh;j++){float t=T0*(expf(k*dk)-1);for(int i=0;i<gw;i+=16){float a[3][16],eb[16];for(int l=0;l<16;l++){int q=i+l<gw?i+l:gw-1;double X=(q*cw-w*.5)/f,Y=(h*.5-j*ch)/f,r[3],m=0;for(int b=0;b<3;b++){r[b]=X*R3[b]+Y*R3[3+b]+R3[6+b];m+=r[b]*r[b];}m=t/sqrt(m);for(int b=0;b<3;b++)a[b][l]=e[b]+r[b]*m;eb[l]=eroG?eroG[j*gw+q]:0;}
   F x=_mm512_loadu_ps(a[0]),y=_mm512_loadu_ps(a[1]),z=_mm512_loadu_ps(a[2]),E0=_mm512_loadu_ps(eb),er=E0*S(1-c->nk*(1-sf(2,10,t)));if(E->cleft>0){F co;er+=clef(E,sun,cd,x,y,z,&co);}F ts=S(0),t0=S(0);float pv=0;
   for(int b=0;b<6;b++){float s=LS[b]*c->size*.12f;F q=dlow(c,x+S(sun[0]*s),y+S(sun[1]*s),z+S(sun[2]*s),b<3?3:2,er)+S(c->haze)*cover(c,z);if(b)ts+=q*S(s-pv);else t0=q*S(s);pv=s;}
   F up=dlow(c,x,y,z+S(.22f*c->size),2,er),dn=dlow(c,x,y,z-S(.22f*c->size),2,er),here=dlow(c,x,y,z,3,er),B=S(1);
   if(E->beam>0||E->bd>0){F px=x-S(E->b0[0]),py=y-S(E->b0[1]),pz=z-S(E->b0[2]),al=px*S(sun[0])+py*S(sun[1])+pz*S(sun[2]);px-=al*S(sun[0]);py-=al*S(sun[1]);pz-=al*S(sun[2]);
     // a shaft: a soft round core with a ragged side, and a weaker second one beside it. what is outside lies in the shade of cloud we do not see
     F n=n3(px*S(.42f)+S(9),py*S(.42f)+S(31),pz*S(.42f)+S(4)),n2=n3(px*S(1.3f)+S(2),py*S(1.3f)+S(3),pz*S(1.3f)+S(55));F d=_mm512_sqrt_ps(px*px+py*py+pz*pz)*S(1/E->bw)*(S(1)+S(.45f)*n+S(.18f)*n2);F s=S(1)-ss(.35f,1.25f,d),s2=ss(.15f,.62f,n*S(.8f)+n2*S(.35f))*ex(-d*d*S(.05f));s=s+(S(1)-s)*S(.45f)*s2;B=S(1-E->bd)+S(E->beam+E->bd)*s;F op=S(1)-S(.85f*sf(0,1,E->beam))*s;ts*=op;t0*=op;}      // in the shaft there is a hole in the cloud towards the Sun
   float o[GC][16];_mm512_storeu_ps(o[0],ts);_mm512_storeu_ps(o[1],t0);_mm512_storeu_ps(o[2],ex(S(-.225f*c->size)*up));_mm512_storeu_ps(o[3],ex(S(-.225f*c->size)*dn));_mm512_storeu_ps(o[4],B);_mm512_storeu_ps(o[5],here);
   for(int l=0;l<16&&i+l<gw;l++){float*g=G+((size_t)k*gh*gw+(size_t)j*gw+i+l)*GC;for(int b=0;b<GC;b++)g[b]=o[b][l];}}}
 // ---- the picture
 const float kk=14.2f/c->size;(void)kk;static const float tint[3]={.22f,.05f,-.22f};const F SX=S(sun[0]),SY=S(sun[1]),SZ=S(sun[2]);const float dmax=c->fine*(.16f+.085f+.055f+.036f);
#pragma omp parallel for schedule(dynamic,2)
 for(int j=0;j<h;j++)for(int i=0;i<w;i+=16){float a[3][16],eb[16],jt[16];for(int l=0;l<16;l++){int q=i+l<w?i+l:w-1;double X=(q+.5-w*.5)/f,Y=(h*.5-j-.5)/f,r[3],m=0;for(int b=0;b<3;b++){r[b]=X*R3[b]+Y*R3[3+b]+R3[6+b];m+=r[b]*r[b];}m=1/sqrt(m);for(int b=0;b<3;b++)a[b][l]=r[b]*m;eb[l]=ero?ero[(size_t)j*w+q]:0;
   double u=q+5.588238*(frame&63),v=j+5.588238*(frame&63),g=.06711056*u+.00583715*v;g=52.9829189*(g-floor(g));jt[l]=(float)(g-floor(g));}
  F rx=_mm512_loadu_ps(a[0]),ry=_mm512_loadu_ps(a[1]),rz=_mm512_loadu_ps(a[2]),E0=_mm512_loadu_ps(eb),J0=_mm512_loadu_ps(jt),ox=S((float)e[0]),oy=S((float)e[1]),oz=S((float)e[2]);
  F cs=rx*SX+ry*SY+rz*SZ,p1=S(.72f)*hg(cs,c->g)+S(.28f)*hg(cs,-.18f),p2=S(.72f)*hg(cs,c->g*.55f)+S(.28f)*hg(cs,-.1f);
  float gi[16];for(int l=0;l<16;l++)gi[l]=(float)((i+l<w?i+l:w-1)+.5f)/cw;F GX=_mm512_loadu_ps(gi);float gy=(j+.5f)/ch;int jy=(int)gy;if(jy>gh-2)jy=gh-2;float fy=gy-jy;F gxf=MN(_mm512_roundscale_ps(GX,9),S(gw-2)),wx=GX-gxf;I ig=_mm512_add_epi32(_mm512_cvttps_epi32(gxf),_mm512_set1_epi32(jy*gw));
  F L[3]={S(0),S(0),S(0)},L1[3]={S(0),S(0),S(0)},T=S(1),T1=S(1),t=S(.02f)+S(E->st0)*J0;M act=0xffff,nr=tn>0?0xffff:0;int n=0;F li=S(1)+S(lit)*cl(E0*S(2.2f),0,1);
  while(act&&n++<900){F st=S(E->st0)+S(E->gr)*t,x=ox+rx*t,y=oy+ry*t,z=oz+rz*t;
   if(c->deck>=1)act&=~(_mm512_cmp_ps_mask(z,S(c->wisp0),_CMP_LT_OQ)&_mm512_cmp_ps_mask(rz,S(0),_CMP_LT_OQ));
   if(nr){M q=nr&_mm512_cmp_ps_mask(t,S(tn),_CMP_GE_OQ);if(q){for(int b=0;b<3;b++){L1[b]=_mm512_mask_mov_ps(L1[b],q,L[b]);L[b]=_mm512_mask_mov_ps(L[b],q,S(0));}T1=_mm512_mask_mov_ps(T1,q,T);T=_mm512_mask_mov_ps(T,q,S(1));nr&=~q;}}
   if(!act)break;
   F cv=cover(c,z);if(c->deck>=1){M e0=_mm512_cmp_ps_mask(cv,S(.001f),_CMP_LE_OQ);if((act&~e0)==0){t=t+st*S(3);act&=_mm512_cmp_ps_mask(t,S(c->tmax),_CMP_LT_OQ);continue;}}
   F X,Y,e2=big(c,x,y,z,&X,&Y),er=E0*(S(1)-S(c->nk)*(S(1)-ss(2,10,t)));F co=S(0);if(E->cleft>0)er+=clef(E,sun,cd,x,y,z,&co);F lo=lo_(c,cv,er);
   // edges: the same place of half thickness, a steeper rise
   F sfw=S(c->soft*E->crisp);lo+=S(c->soft*(1-E->crisp)*.5f);float th=E->thr;
   M cm=act&_mm512_cmp_ps_mask(e2+S(dmax+th*1.2f),lo,_CMP_GT_OQ)&_mm512_cmp_ps_mask(cv,S(.001f),_CMP_GT_OQ);F d=S(0),hz=S(c->haze);
   if(c->skirt>0)hz=hz*(S(1-c->skirt)+S(c->skirt)*ss(0,.45f,e2+S(.75f)-S(2.4f)*er));
   hz=hz*(S(1)+S(E->bh)*co);      // the shaft is seen in the thin mist
   F fa=(S(1)-ss(.45f,1.f,t*S(1/c->tmax)))*ss(0,c->ext,t);F e3=e2,T_=S(0);
   if(cm){e3=e2+small(c,E,e2,X,Y,x,y,z,t);
     if(th>0){F q=(e3-lo)/sfw;F nearE=ss(-1.f*th/ (c->soft*E->crisp)-.4f,0,q)*(S(1)-ss(.35f,1.f,q))*cl(E0*S(3),0,1)*ss(5.2f,8.f,t);M tm=cm&_mm512_cmp_ps_mask(nearE,S(.01f),_CMP_GT_OQ);if(tm){T_=thread(E,x,y,z,e2)*nearE*(S(1)-ss(.4f,1.1f,t*S(E->px*E->thf*3.f)));e3=_mm512_mask_add_ps(e3,tm,e3,S(th)*T_);}}
     d=_mm512_maskz_mov_ps(cm,ramp(c,(e3-lo)/sfw,cv));}
   F al=(d+hz*cv)*fa;al=_mm512_maskz_mov_ps(act,al);
   M on=_mm512_cmp_ps_mask(al,S(1e-4f),_CMP_GT_OQ);
   M dm=_mm512_cmp_ps_mask(d,S(0),_CMP_GT_OQ);{F m_=(e2+S(dmax+th*1.2f)-lo);F sm=S(E->edge)+S(1.8f-E->edge)*cl(-m_*S(2.2f),0,1);      // small steps where there may be cloud or threads, longer ones the further from them
    F full=S(1)-S(1-E->edge)*ss(.02f,.35f,T);st=st*_mm512_mask_mov_ps(sm,dm,S(E->edge)+(full-S(E->edge))*cl((e3-lo)/sfw-S(.6f),0,1));}
   if(on){F u=lg(S(1)+t*S(1/T0))*S(1/dk),kf=MN(_mm512_roundscale_ps(u,9),S(gd-2)),wz=cl(u-kf,0,1);I id=_mm512_mullo_epi32(_mm512_add_epi32(ig,_mm512_mullo_epi32(_mm512_cvttps_epi32(kf),_mm512_set1_epi32(gw*gh))),_mm512_set1_epi32(GC));F V[5];
     for(int b=0;b<5;b++){if(b==4&&E->beam<=0&&E->bd<=0){V[4]=S(1);continue;}const float*g=G+b;
#define GT(o) _mm512_i32gather_ps(id,g+(size_t)(o)*GC,4)
       size_t dz=(size_t)gw*gh;F q0=GT(0),q1=GT(1),q2=GT(gw),q3=GT(gw+1),q4=GT(dz),q5=GT(dz+1),q6=GT(dz+gw),q7=GT(dz+gw+1);q0+=(q1-q0)*wx;q2+=(q3-q2)*wx;q4+=(q5-q4)*wx;q6+=(q7-q6)*wx;q0+=(q2-q0)*S(fy);q4+=(q6-q4)*S(fy);V[b]=q0+(q4-q0)*wz;}
     F t0=V[1];if(dm&&E->local>0){float kz=14.2f/c->size;F wx_=X-x,wy_=Y-y;      // fine shapes shade themselves: once more, 130 m towards the Sun, without the smallest sizes (the slow wandering is the same as here)
       F ax=x+S(sun[0]*.13f),ay=y+S(sun[1]*.13f),az=z+S(sun[2]*.13f),X2=ax+wx_,Y2=ay+wy_,e4=S(.56f)*n3(X2*S(kz),Y2*S(kz),az*S(kz*1.25f))+S(.30f)*n3(X2*S(kz*2.31f)+S(17),Y2*S(kz*2.31f)+S(3),az*S(kz*2.9f)+S(9));TURN(X2,Y2,az)
       F q=n3(X2_*S(kz*5.7f)+e4*S(1.5f),Y2_*S(kz*5.7f)+S(40),az_*S(kz*6.9f)+S(3)),f4=S(.16f)*(S(1)-S(2)*ab(q)),u=S(.36f)*ax+S(.48f)*ay-S(.80f)*az,v=S(-.80f)*ax+S(.60f)*ay,w_=S(.48f)*ax+S(.64f)*ay+S(.60f)*az;q=n3(u*S(kz*13)+f4*S(18),v*S(kz*13)+S(8)+e4*S(2),w_*S(kz*15));f4+=S(.085f)*(S(1)-S(2)*ab(q))+S(.02f);
       F s1=ramp(c,(e4+S(c->fine)*f4-lo)/sfw,cv)*S(.46f);t0=_mm512_mask_mov_ps(t0,dm,t0+(s1*S(1+E->local)-t0)*cl(d*S(6/c->dens),0,1));}
     F ts=(V[0]+t0)*S(c->hsun),ab_=ex(-al*st),S0=S(.95f)*ex(-ts)*p1+S(.34f)*ex(S(-.42f)*ts)*p2+S(.09f)*ex(S(-.12f)*ts),g=_mm512_maskz_mov_ps(on,T*(S(1)-ab_));
     // form: hollows between small shapes are darker, their tops brighter
     F fo=S(1)+S(E->form)*cl((e3-lo)/sfw-S(.55f),-.55f,.8f);fo=_mm512_mask_mov_ps(S(1),dm,fo);
     for(int b=0;b<3;b++)L[b]+=g*(S(c->sun[b])*(S(1)+S(tint[b])*co)*li*V[4]*S0*fo+S(c->amb[b])*(S(.42f)+S(.58f)*V[2])*fo+S(c->low[b])*V[3]);
     T=_mm512_mask_mul_ps(T,on,T,ab_);}
   t=t+st;act&=_mm512_cmp_ps_mask(t,S(c->tmax),_CMP_LT_OQ)&_mm512_cmp_ps_mask(T,S(.006f),_CMP_GT_OQ);}
  if(nr){for(int b=0;b<3;b++){L1[b]=_mm512_mask_mov_ps(L1[b],nr,L[b]);L[b]=_mm512_mask_mov_ps(L[b],nr,S(0));}T1=_mm512_mask_mov_ps(T1,nr,T);T=_mm512_mask_mov_ps(T,nr,S(1));}
  // what is left when a ray stops early is taken as nothing, without a step
  T=MX(T-S(.006f),S(0))*S(1/.994f);T1=MX(T1-S(.006f),S(0))*S(1/.994f);
  float o[3][16],q1[3][16],a1[16],a2[16];for(int b=0;b<3;b++){_mm512_storeu_ps(o[b],L[b]);_mm512_storeu_ps(q1[b],L1[b]);}_mm512_storeu_ps(a1,T);_mm512_storeu_ps(a2,T1);
  for(int l=0;l<16&&i+l<w;l++){size_t q=(size_t)j*w+i+l;for(int b=0;b<3;b++){out[q*3+b]=o[b][l];if(tn>0)out1[q*3+b]=q1[b][l];}tr[q]=a1[l];if(tn>0)tr1[q]=a2[l];}}
 free(G);}
