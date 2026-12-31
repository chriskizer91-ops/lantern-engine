/* light from many millions of little patches of cell skin, through a real lens.
   every patch goes into one of ~150 layers by how far it is out of focus; each layer is blurred by its own disc
   and laid over the ones behind it, so near fibres dim what lies behind them.   gcc -O3 -march=native -ffast-math -fopenmp */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <omp.h>
typedef struct{float R[9],eye[3],f,W,H,zf,ap,z0,z1;          /* camera; ap: blur radius in px = ap*|1/z-1/zf| */
 float mu,rim,body,lit,spec,gloss,fres,veil,deep,occ,bmax,floor,key[3],kc[3],kspec,kgloss,kdif;}Cam;
typedef struct{int nx,ny,nz;float o[3],h;const float*g;}Grid;      /* g: rgb light, xyz direction */
static inline void grid(const Grid*G,const float*p,float*o){
 float x=(p[0]-G->o[0])/G->h,y=(p[1]-G->o[1])/G->h,z=(p[2]-G->o[2])/G->h;
 x=fminf(fmaxf(x,0),G->nx-1.001f);y=fminf(fmaxf(y,0),G->ny-1.001f);z=fminf(fmaxf(z,0),G->nz-1.001f);int i=x,j=y,k=z;x-=i;y-=j;z-=k;
 for(int c=0;c<6;c++)o[c]=0;
 for(int q=0;q<8;q++){float w=(q&1?x:1-x)*(q&2?y:1-y)*(q&4?z:1-z);const float*g=G->g+6*(((size_t)(i+(q&1))*G->ny+(j+((q>>1)&1)))*G->nz+(k+(q>>2)));for(int c=0;c<6;c++)o[c]+=w*g[c];}}
/* P7: slow bending of the picture during the change. WG: gw x gh x 2 displacements in pixels of this picture, cells of WS pixels */
static const float*WG=0;static int WW=0,WH=0;static float WS=16;void bend(const float*g,int w,int h,float s){WG=g;WW=w;WH=h;WS=s;}
static inline void shift(float*x,float*y){if(!WG)return;float u=*x/WS,v=*y/WS;u=fminf(fmaxf(u,0),WW-1.001f);v=fminf(fmaxf(v,0),WH-1.001f);int i=u,j=v;u-=i;v-=j;const float*a=WG+2*((size_t)j*WW+i),*b=a+2*WW;*x+=(1-v)*((1-u)*a[0]+u*a[2])+v*((1-u)*b[0]+u*b[2]);*y+=(1-v)*((1-u)*a[1]+u*a[3])+v*((1-u)*b[1]+u*b[3]);}
/* P7: how solid every patch already is (NULL: all of them fully). a body that is only beginning lets the light behind it through and reflects nothing yet */
static const float*GH=0;void ghost(const float*g){GH=g;}
static float *SB;static int NS;                                   /* blur of every layer, far to near, signed: + = behind focus */
static int layers(float bfar,float bnear){static float b[2000];int n=0;float x=bfar;
 while(x>.55f&&n<900){b[n++]=x;x/=1.075f;}
 for(x=.5f;x>-.51f;x-=.25f)b[n++]=x;
 x=-.55f;while(-x<bnear&&n<1990){b[n++]=x;x*=1.075f;}b[n++]=x;SB=b;NS=n;return n;}
static inline float where(float b){ /* continuous place in SB */
 int lo=0,hi=NS-1;if(b>=SB[0])return 0;if(b<=SB[hi])return hi;while(hi-lo>1){int m=(lo+hi)/2;if(SB[m]>b)lo=m;else hi=m;}return lo+(SB[lo]-b)/(SB[lo]-SB[hi]);}
static inline int level(float b){b=fabsf(b);int d=1;while(b/d>6.5f&&d<32)d*=2;return d;}
/* xyz µm, nrm int8*3, area µm2, rad µm, heat colour index 0..1 → pal (256*3), emi brightness */
long render(const Cam*C,const Grid*G,long n,const float*P,const signed char*N,const float*area,const float*rad,const unsigned char*heat,const float*emi,const float*pal,float*out,float*alpha,float*depthlight){
 int W=C->W,H=C->H;float bf=0,bn=0;
 float bcap=C->bmax;layers(bcap,bcap);
 /* first only: which patches are in the picture at all */
 unsigned char*fl_=malloc(n);long M=0;
 #pragma omp parallel for schedule(static,65536) reduction(+:M)
 for(long i=0;i<n;i++){const float*p=P+3*i,*R=C->R;float d[3]={p[0]-C->eye[0],p[1]-C->eye[1],p[2]-C->eye[2]};float z=R[6]*d[0]+R[7]*d[1]+R[8]*d[2];fl_[i]=0;if(z<C->z0||z>=C->z1)continue;
  float k=C->f/z,x=W*.5f+(R[0]*d[0]+R[1]*d[1]+R[2]*d[2])*k,y=H*.5f-(R[3]*d[0]+R[4]*d[1]+R[5]*d[2])*k,b=C->ap*(1/C->zf-1/z),m=fminf(fabsf(b),bcap)+3;if(emi[i]<=1e-5f)continue;shift(&x,&y);if(x<-m||y<-m||x>W+m||y>H+m)continue;
  if(N[3*i]||N[3*i+1]||N[3*i+2]){float c=-(N[3*i]*d[0]+N[3*i+1]*d[1]+N[3*i+2]*d[2]);if(c<=0)continue;}fl_[i]=1;M++;}
 unsigned*ix=malloc((M+1)*sizeof(unsigned));{long j=0;for(long i=0;i<n;i++)if(fl_[i])ix[j++]=i;}free(fl_);
 float*X=malloc((M+1)*3*sizeof(float)),*Q=malloc((M+1)*4*sizeof(float));float*sl=malloc((M+1)*sizeof(float));   /* x,y,cover ; rgb,a */
 #pragma omp parallel for schedule(static,65536)
 for(long J=0;J<M;J++){long i=ix[J];
  const float*p=P+3*i;float d[3]={p[0]-C->eye[0],p[1]-C->eye[1],p[2]-C->eye[2]};const float*R=C->R;
  float z=R[6]*d[0]+R[7]*d[1]+R[8]*d[2];sl[J]=-1;if(z<C->z0||z>C->z1)continue;
  float k=C->f/z,x=W*.5f+(R[0]*d[0]+R[1]*d[1]+R[2]*d[2])*k,y=H*.5f-(R[3]*d[0]+R[4]*d[1]+R[5]*d[2])*k;
  float b=C->ap*(1/C->zf-1/z);float m=fminf(fabsf(b),bcap)+3;shift(&x,&y);if(x<-m||y<-m||x>W+m||y>H+m)continue;
  float l=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);float v[3]={-d[0]/l,-d[1]/l,-d[2]/l};float nn[3]={N[3*i]/127.f,N[3*i+1]/127.f,N[3*i+2]/127.f};float ln=sqrtf(nn[0]*nn[0]+nn[1]*nn[1]+nn[2]*nn[2])+1e-6f;for(int a=0;a<3;a++)nn[a]/=ln;
  if(!N[3*i]&&!N[3*i+1]&&!N[3*i+2]){   /* a point inside a cell: light and a little shade, no skin. area = volume, rad = shade per µm */
   const float*h=pal+3*heat[i];float g[6],dk=C->floor+(1-C->floor)/(1+powf(fabsf(z-C->zf)/C->deep,2.f)),*q=Q+4*J;grid(G,p,g);for(int a=0;a<3;a++)q[a]=(h[a]*emi[i]+C->veil*g[a]*rad[i])*dk;q[3]=rad[i];X[3*J]=x;X[3*J+1]=y;X[3*J+2]=area[i]*k*k;sl[J]=where(b);continue;}
  float c=nn[0]*v[0]+nn[1]*v[1]+nn[2]*v[2];if(c<=.02f)continue;
  float cov=area[i]*c*k*k;float g[6];grid(G,p,g);
  float gh=GH?GH[i]:1,r=rad[i],T=1-expf(-2*r*c*C->mu);if(gh<1){float rg=r*fmaxf(gh,.02f);T=(1-expf(-2*rg*c*C->mu))*(1-expf(-2*r*C->mu))/(1-expf(-2*rg*C->mu))*1.3f;}   /* a faint body is a soft ball of light, brightest in the middle */
                        /* how much of its own light a body of this thickness shows here */
  const float*h=pal+3*heat[i];float e=emi[i]*(C->body*T+C->rim*gh*gh*fminf(1/c-1,3.5f)*fminf(1,r*4+.25f));
  float fl=sqrtf(g[3]*g[3]+g[4]*g[4]+g[5]*g[5])+1e-9f,L[3]={g[3]/fl,g[4]/fl,g[5]/fl};   /* where most light comes from */
  float nl=nn[0]*L[0]+nn[1]*L[1]+nn[2]*L[2],wr=fmaxf(0,(nl+.35f)/1.35f);float hv[3]={L[0]+v[0],L[1]+v[1],L[2]+v[2]};float lh=sqrtf(hv[0]*hv[0]+hv[1]*hv[1]+hv[2]*hv[2])+1e-6f;float nh=fmaxf(0,(nn[0]*hv[0]+nn[1]*hv[1]+nn[2]*hv[2])/lh);
  float gl=g[0]+g[1]+g[2]+1e-9f,dirp=fminf(1,fl/gl*1.6f);float fr=.03f+.97f*powf(1-c,5);
  float sp=C->spec*powf(nh,C->gloss)*(C->gloss*.04f)*dirp*(nl>0)+C->fres*fr;float df=C->lit*(dirp*wr+(1-dirp)*.5f)*(1-.6f*T*0);
  float kn=nn[0]*C->key[0]+nn[1]*C->key[1]+nn[2]*C->key[2];float kh[3]={C->key[0]+v[0],C->key[1]+v[1],C->key[2]+v[2]};float kl=sqrtf(kh[0]*kh[0]+kh[1]*kh[1]+kh[2]*kh[2])+1e-6f;float ks=C->kspec*powf(fmaxf(0,(nn[0]*kh[0]+nn[1]*kh[1]+nn[2]*kh[2])/kl),C->kgloss)*(kn>0)*fminf(1,r*r*(emi[i]>0)*4)+C->kdif*fmaxf(0,kn)*(.3f+.7f*(1-c));   /* one lamp beside the lens, for the wet shine */
  float dk=C->floor+(1-C->floor)/(1+powf(fabsf(z-C->zf)/C->deep,2.f));
  float o=fminf(.97f,(1-expf(-2*r*c*C->occ))+.22f*(1-c)*(1-c)*fminf(1,5*r));
  float*q=Q+4*J;for(int a=0;a<3;a++)q[a]=(h[a]*e+gh*(g[a]*(df+sp)+C->kc[a]*ks))*dk;q[3]=o*gh;
  X[3*J]=x;X[3*J+1]=y;X[3*J+2]=cov;sl[J]=where(b);}
 free(ix);n=M;
 /* sort into layers */
 long*cnt=calloc(NS+1,sizeof(long));for(long i=0;i<n;i++)if(sl[i]>=0)cnt[(int)sl[i]+1]++;for(int s=0;s<NS;s++)cnt[s+1]+=cnt[s];
 long m=cnt[NS];unsigned*id=malloc((m+1)*sizeof(unsigned));long*w=malloc((NS+1)*sizeof(long));memcpy(w,cnt,(NS+1)*sizeof(long));for(long i=0;i<n;i++)if(sl[i]>=0)id[w[(int)sl[i]]++]=i;free(w);
 float**LB=calloc(NS,sizeof(float*));int*LD=calloc(NS,sizeof(int)),*done=calloc(NS,sizeof(int));memset(out,0,(size_t)W*H*3*4);if(alpha)for(long i=0;i<(long)W*H;i++)alpha[i]=1;
 int next=0;
 #pragma omp parallel for schedule(dynamic,1) ordered
 for(int s=0;s<NS;s++){
  long a0=s?cnt[s-1]:cnt[s],a1=cnt[s+1<=NS?s+1:NS];float b=fabsf(SB[s]);int d=level(b);int pad=(int)ceilf(b/d)+2,w=(W+d-1)/d+2*pad,h=(H+d-1)/d+2*pad;float*O=0;
  if(a1>a0){
   float*A=calloc((size_t)w*h*4,4);float id2=1.f/(d*d);
   for(long j=a0;j<a1;j++){unsigned i=id[j];float fr=sl[i]-(int)sl[i],wt=((int)sl[i]==s)?1-fr:fr;if(wt<=0)continue;const float*x=X+3*(size_t)i,*q=Q+4*(size_t)i;
    float u=x[0]/d-.5f+pad,v=x[1]/d-.5f+pad;float cv=x[2]*id2*wt;float ex=sqrtf(x[2])/d;           /* footprint */
    int R=ex>1.3f?(int)(ex*1.1f+1):1;
    if(R==1){ /* small soft dab, 3x3 */
     int iu=(int)floorf(u+.5f),iv=(int)floorf(v+.5f);if(iu<1||iv<1||iu>w-2||iv>h-2)continue;float fu=u-iu,fv=v-iv;float gu[3]={.5f*(.5f-fu)*(.5f-fu),.75f-fu*fu,.5f*(.5f+fu)*(.5f+fu)},gv[3]={.5f*(.5f-fv)*(.5f-fv),.75f-fv*fv,.5f*(.5f+fv)*(.5f+fv)};
     for(int y=0;y<3;y++)for(int xx=0;xx<3;xx++){float g=gu[xx]*gv[y]*cv;float*t=A+4*((size_t)(iv+y-1)*w+iu+xx-1);t[0]+=g*q[0];t[1]+=g*q[1];t[2]+=g*q[2];t[3]+=g*q[3];}
    }else{if(R>40)R=40;float sg=ex*.55f,k=1/(2*sg*sg),tot=0;int iu=(int)floorf(u+.5f),iv=(int)floorf(v+.5f);
     float gx[90],gy[90],sx=0,sy=0;for(int t=-R;t<=R;t++){gx[t+R]=expf(-(iu+t-u)*(iu+t-u)*k);sx+=gx[t+R];gy[t+R]=expf(-(iv+t-v)*(iv+t-v)*k);sy+=gy[t+R];}tot=cv/(sx*sy);
     for(int y=-R;y<=R;y++){if(iv+y<0||iv+y>=h)continue;for(int xx=-R;xx<=R;xx++){if(iu+xx<0||iu+xx>=w)continue;float g=gx[xx+R]*gy[y+R]*tot;float*t=A+4*((size_t)(iv+y)*w+iu+xx);t[0]+=g*q[0];t[1]+=g*q[1];t[2]+=g*q[2];t[3]+=g*q[3];}}}
   }
   /* blur by the disc of this layer */
   float br=b/d;
   if(br>.35f){O=calloc((size_t)w*h*4,4);int R=(int)ceilf(br+.5f);
    /* disc rows with soft edge */
    float K[40][40];float tot=0;for(int y=0;y<=2*R;y++)for(int x=0;x<=2*R;x++){float c=0;for(int a=0;a<4;a++)for(int e=0;e<4;e++){float dx=x-R+(a-1.5f)/4,dy=y-R+(e-1.5f)/4,rr=sqrtf(dx*dx+dy*dy);c+=rr<br?(.86f+.28f*(rr/br)*(rr/br)):0;}K[y][x]=c;tot+=c;}
    for(int y=0;y<h;y++){float*o=O+4*(size_t)y*w;
     for(int ky=0;ky<=2*R;ky++){int yy=y+ky-R;if(yy<0||yy>=h)continue;const float*in=A+4*(size_t)yy*w;
      for(int kx=0;kx<=2*R;kx++){float g=K[ky][kx]/tot;if(g<=0)continue;int o0=kx-R;int xa=o0<0?-o0:0,xb=o0>0?w-o0:w;const float*src=in+4*(size_t)(xa+o0);float*ds=o+4*(size_t)xa;int cnt4=4*(xb-xa);for(int t=0;t<cnt4;t++)ds[t]+=g*src[t];}}}
    free(A);}else O=A;}
  #pragma omp ordered
  {if(O){
    for(int y=0;y<H;y++){float v=(y+.5f)/d-.5f+pad;int iv=(int)v;float fv=v-iv;float*o=out+3*(size_t)y*W;
     for(int x=0;x<W;x++){float t[4];
      if(d==1){float*q=O+4*((size_t)(y+pad)*w+x+pad);t[0]=q[0];t[1]=q[1];t[2]=q[2];t[3]=q[3];}
      else{float u=(x+.5f)/d-.5f+pad;int iu=(int)u;float fu=u-iu;float*q=O+4*((size_t)iv*w+iu),*r=q+4*w;for(int a=0;a<4;a++)t[a]=(q[a]*(1-fu)+q[a+4]*fu)*(1-fv)+(r[a]*(1-fu)+r[a+4]*fu)*fv;}
      float k=1-fminf(t[3],.97f);o[3*x]=o[3*x]*k+t[0];o[3*x+1]=o[3*x+1]*k+t[1];o[3*x+2]=o[3*x+2]*k+t[2];if(alpha)alpha[(size_t)y*W+x]*=k;}}
    free(O);}}
 }
 free(LB);free(LD);free(done);free(X);free(Q);free(sl);free(cnt);free(id);return m;}
