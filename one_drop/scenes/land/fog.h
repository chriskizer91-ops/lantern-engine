// fog. one sheet per place: bottom B and top F over a 40 m grid (heights without the Earth's drop), thickness s (per metre). light solved on layers that follow the top
typedef struct{const float*F,*B,*s;const unsigned short*sun,*sky,*beam;int nx,ny,nz;double x0,y0;float d,z0,dz;const unsigned char*n3;float top,amp,wis;const float*M,*G;} Fog;static Fog Fo={0};
void set_fogmax(const float*M){Fo.M=M;}void set_fogshadow(const float*G){Fo.G=G;}   // highest fog within 480 m of every place, so that rays can hurry through clear air
void set_fog(const float*F,const float*B,const float*s,const unsigned short*sun,const unsigned short*sky,const unsigned short*beam,int nx,int ny,int nz,double x0,double y0,float d,float z0,float dz,const unsigned char*n3,float top,float amp,float wis){Fo=(Fog){F,B,s,sun,sky,beam,nx,ny,nz,x0,y0,d,z0,dz,n3,top,amp,wis,0,0};}
#define NN 128
static inline float n3(const unsigned char*n,float x,float y,float z){float fx=floorf(x),fy=floorf(y),fz=floorf(z);int i=(int)fx&127,j=(int)fy&127,k=(int)fz&127;x-=fx;y-=fy;z-=fz;int i1=(i+1)&127,j1=(j+1)&127,k1=(k+1)&127;
#define N(a,b,c) n[((c)*NN+(b))*NN+(a)]
 float p=((N(i,j,k)*(1-x)+N(i1,j,k)*x)*(1-y)+(N(i,j1,k)*(1-x)+N(i1,j1,k)*x)*y)*(1-z)+((N(i,j,k1)*(1-x)+N(i1,j,k1)*x)*(1-y)+(N(i,j1,k1)*(1-x)+N(i1,j1,k1)*x)*y)*z;return p*(1/127.5f)-1;}
// noise: 3 sizes. output about -1..1
static inline float bill(const unsigned char*n,double x,double y,float z,float L){float a=(float)(x/L*16),b=(float)(y/L*16),c=z/L*24;return .62f*n3(n,a,b,c)+.38f*n3(n,a*2.17f+31,b*2.17f+7,c*2.17f+3);}
// thickness of the fog at a point; z = true height
static inline float ss(float a,float b,float x){x=clampf((x-a)/(b-a),0,1);return x*x*(3-2*x);}
// a torn veil of cloud lying on a slope. c = how much cloud 0..1, up = 0 at its foot, 1 at its top, w = slow wandering. long along the slope (x), short up it, five sizes down to 15 m
static float VEIL=.013f,VCUT=.42f;void set_veil(float d,float c){VEIL=d;VCUT=c;}
static float veil(double x,double y,float z,float c,float up,float w){if(up<=0||up>=1||c<=0)return 0;const unsigned char*n=Fo.n3;double a=x+260*w,b=y-170*w;float e=.44f*n3(n,(float)(a*.0135),(float)(b*.034),z*.030f);e+=.26f*n3(n,(float)(a*.031+9),(float)(b*.080+e*3),z*.075f);
 float sh=ss(0,.30f,up)*(1-ss(.30f,1.f,up)),q=e*1.6f+1.15f*c-VCUT-.62f*(1-sh);if(q<-.45f)return 0;
 e=.17f*n3(n,(float)(x*.078+e*4),(float)(y*.17),z*.16f)+.10f*n3(n,(float)(x*.19),(float)(y*.36+e*3),z*.34f)+.06f*n3(n,(float)(x*.44),(float)(y*.75),z*.7f);q+=e*1.7f;if(q<=0)return 0;return VEIL*ss(0,1.05f,q)*(.55f+.9f*fminf(q,1));}
static inline float dens_fog(double x,double y,float z,float*Fz){float u=(float)((x-Fo.x0)/Fo.d),v=(float)((y-Fo.y0)/Fo.d);if(u<0||v<0||u>=Fo.nx-1.01f||v>=Fo.ny-1.01f){*Fz=-1e9f;return 0;}
 float s=bil(Fo.s,Fo.nx,Fo.ny,u,v);if(s<1e-5f){*Fz=-1e9f;return 0;}float F=bil(Fo.F,Fo.nx,Fo.ny,u,v);*Fz=F;if(z>F+Fo.amp*1.6f+20)return 0;float B=bil(Fo.B,Fo.nx,Fo.ny,u,v);if(z<B-60)return 0;
 // big slow waves on the top, then small torn ones
 float w=n3(Fo.n3,(float)(x*.0016),(float)(y*.0016),5.5f);double xx=x+150*w,yy=y-120*w;
 float t=bill(Fo.n3,xx,yy,z*.6f,900)*.55f+bill(Fo.n3,xx+900,yy*.8,z,330)*.30f+bill(Fo.n3,x,y,z*1.3f,120)*.15f;
 if(B>-500)return veil(x,y,z,s*20,(z-B)/(F-B),w);
 float top=F+Fo.amp*1.7f*t,g=(top-z)/(22.f);float k=ss(-.15f,1.f,g);
 if(k<=0)return 0;
 // tears: where the sheet is thin the small noise eats it
 float e=.5f+.5f*(bill(Fo.n3,x+333,y,z*1.5f,210)*.6f+bill(Fo.n3,x,y+99,z*2,70)*.4f)*1.3f;float thick=clampf(g/3.f,0,1);k*=1-Fo.wis*(1-thick)*ss(.35f,.75f,e);if(s<.0445f){float c=s/.045f,q=.50f*n3(Fo.n3,(float)(xx*.0150),(float)(yy*.0150),z*.035f)+.27f*n3(Fo.n3,(float)(x*.036),(float)(y*.036),z*.09f)+.15f*n3(Fo.n3,(float)(x*.085),(float)(y*.085),z*.18f)+.08f*n3(Fo.n3,(float)(x*.19),(float)(y*.19),z*.35f);k*=ss(0.f,.55f,q*1.5f+2.1f*c-.72f);}   // where the sheet ends in open air it breaks up
 return s>0?.045f*k*fminf(1.f,2.5f*s/.045f):0;}
// light: beam from the Sun through the fog, then diffusion (P1), column by column. vis = sunlight at each cell (0..255) before the fog
// sg = scattering per m as light feels it after many turns (1-g)*s. out: phi for unit beam and for unit sky
void fog_dens(float*sg,const float*ground,int nx,int ny,int nz,double x0,double y0,float d,float z0,float dz){
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t q=(size_t)j*nx+i;float F=Fo.F[q],f;for(int k=0;k<nz;k++){float z=F+z0+(k+.5f)*dz;sg[q*nz+k]=z<ground[q]-dz*.3f?-1.f:dens_fog(x0+i*(double)d,y0+j*(double)d,z,&f);}}}
void dens_many(const double*x,const double*y,const float*z,float*o,int n){float f;for(int i=0;i<n;i++)o[i]=dens_fog(x[i],y[i],z[i],&f);}
void fog_beam(const float*sg,const float*F,const float*S,float*beam,int nx,int ny,int nz,float d,float z0,float dz,float tanv,float g1){float up=d*tanv,len=d*sqrtf(1+tanv*tanv);
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<ny;j++){float*ta=calloc(nz,4),*tb=malloc(nz*4);for(int i=0;i<nx;i++){size_t q=(size_t)j*nx+i;for(int k=0;k<nz;k++){float s=sg[q*nz+k];if(s<0)s=0;float z=F[q]+z0+(k+.5f)*dz;float t=0;
    if(i){float u=(z+up-F[q-1]-z0)/dz-.5f;if(u<0)u=0;if(u<nz-1){int a=(int)u;u-=a;t=ta[a]*(1-u)+ta[a+1]*u;float s1=sg[(q-1)*nz+a],s2=sg[(q-1)*nz+a+1];if(s1<0)s1=0;if(s2<0)s2=0;t+=.5f*len*g1*(s+s1*(1-u)+s2*u);}else t=.25f*len*g1*s;}
    tb[k]=t;float v=clampf((z-S[q])/60.f+.5f,0,1);beam[q*nz+k]=v*expf(-t);}
   float*w=ta;ta=tb;tb=w;}free(ta);free(tb);}}
// how much sunlight gets through all the fog to the leaves of every place (h = ground + 16 m). the first 80 m are left out: there the light inside the fog itself is used
void fog_shadow(const float*sg,const float*F,const float*g,float*o,int nx,int ny,int nz,float d,float z0,float dz,float tanv,float g1,float reach){float up=d*tanv,len=d*sqrtf(1+tanv*tanv);int N=(int)(reach/d);
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t q=(size_t)j*nx+i;float t=0;for(int n=2;n<N&&n<=i;n++){size_t p=q-n;float u=(g[q]+16+n*up-F[p]-z0)/dz-.5f;if(u<0||u>=nz-1)continue;int a=(int)u;u-=a;float s1=sg[p*nz+a],s2=sg[p*nz+a+1];t+=(s1>0?s1*(1-u):0)+(s2>0?s2*u:0);}o[q]=expf(-t*len*g1);}}
void fog_light(const float*sg,const float*beam,float*phi,int nx,int ny,int nz,float d,float dz,float g1,float sky,float sun,float alb,float smin,int iters){
 float loss=.5f*(1-alb)/(1+alb),absr=1e-6f;
 for(int it=0;it<iters;it++)for(int col=0;col<2;col++)
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<ny;j++){float a[64],b[64],c[64],r[64];for(int i=(j+col)&1;i<nx;i+=2){size_t q=(size_t)j*nx+i;const float*s=sg+q*nz;int k0=0;while(k0<nz&&s[k0]<0)k0++;if(k0==nz)continue;float*p=phi+q*nz;
   size_t nb[4]={i?q-1:q,i<nx-1?q+1:q,j?q-nx:q,j<ny-1?q+nx:q};
   for(int k=k0;k<nz;k++){float st=s[k]*g1;float D=1/(3*fmaxf(st,smin));float dg=absr+0,rh=sun*beam[q*nz+k]*st;a[k]=c[k]=0;
     if(k>k0){float D2=1/(3*fmaxf(s[k-1]*g1,smin));float m=2*D*D2/(D+D2)/(dz*dz);a[k]=-m;dg+=m;}else dg+=loss/dz;
     if(k<nz-1){float D2=1/(3*fmaxf(s[k+1]*g1,smin));float m=2*D*D2/(D+D2)/(dz*dz);c[k]=-m;dg+=m;}else{dg+=.5f/dz;rh+=2*sky/dz;}
     for(int e=0;e<4;e++){if(nb[e]==q)continue;float s2=sg[nb[e]*nz+k];if(s2<0){dg+=loss/d;continue;}float D2=1/(3*fmaxf(s2*g1,smin));float m=2*D*D2/(D+D2)/(d*d);dg+=m;rh+=m*phi[nb[e]*nz+k];}
     b[k]=dg;r[k]=rh;}
   for(int k=k0+1;k<nz;k++){float m=a[k]/b[k-1];b[k]-=m*c[k-1];r[k]-=m*r[k-1];}
   p[nz-1]=r[nz-1]/b[nz-1];for(int k=nz-2;k>=k0;k--)p[k]=(r[k]-c[k]*p[k+1])/b[k];
   for(int k=0;k<k0;k++)p[k]=p[k0];}}}
static inline float fg(const unsigned short*a,float u,float v,float w){int i=(int)u,j=(int)v,k=(int)w;u-=i;v-=j;w-=k;size_t q=((size_t)j*Fo.nx+i)*Fo.nz+k,n=(size_t)Fo.nx*Fo.nz;
#define G(o) (a[o]*(1-w)+a[(o)+1]*w)
 return ((G(q)*(1-u)+G(q+Fo.nz)*u)*(1-v)+(G(q+n)*(1-u)+G(q+n+Fo.nz)*u)*v)*(4.f/65535.f);}
static inline void fog_at(double x,double y,float z,float F,float*sun,float*sky,float*beam){float u=clampf((float)((x-Fo.x0)/Fo.d),0,Fo.nx-1.01f),v=clampf((float)((y-Fo.y0)/Fo.d),0,Fo.ny-1.01f),w=clampf((z-F-Fo.z0)/Fo.dz-.5f,0,Fo.nz-1.01f);*sun=fg(Fo.sun,u,v,w);*sky=fg(Fo.sky,u,v,w);*beam=fg(Fo.beam,u,v,w);}
