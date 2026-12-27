// THE MILKY WAY, seen from inside: a flat disc of stars round a warm swollen middle, blue young stars and pink gas in it, and in front of all that the
// dust, hung in nine curtains one behind the other from 500 to 20 000 light years off, each torn into lumps and threads down to the finest dot. The
// light is added up from far to near, and every curtain takes its share of it, more of the blue than of the red. Lengths in kiloparsecs; we sit 8.2 from the middle.
#define NCUR 9
static float fbM,fbS;
static inline float fb0(const float*p,float f,int oct,float keep){float a=0,k=1,x=p[0]*f,y=p[1]*f,z=p[2]*f;for(int o=0;o<oct;o++){a+=k*vol(Gn,x,y,z);float t=x;x=y*2.07f+1.7f;y=z*2.07f+3.1f;z=t*2.07f+.9f;k*=keep;}return a;}
static inline float fb(const float*p,float f,int oct){return (fb0(p,f,oct,.66f)-fbM)/fbS;}
/* threads: where soft noise crosses its middle, twice as fine each time */
static inline float threads(const float*p,float f,int oct){float a=0,k=1,x=p[0]*f,y=p[1]*f,z=p[2]*f,w=1;for(int o=0;o<oct;o++){float n=1-fminf(fabsf(vol(Gn,x,y,z))*3.6f,1);n*=n;a+=k*n*w;w=cl(n*1.6f,.15f,1);float t=x;x=y*2.13f+4.7f;y=z*2.13f+1.1f;z=t*2.13f+2.9f;k*=.62f;}return a;}
/* o: W x H x 3; par: az, height, tilt: where the middle stands and how the band leans */
void galaxy(float*o,int W,int H,const float*par){float az=par[0],e=par[1],tilt=par[2];float gc[3],r[3]={-sinf(az),0,cosf(az)},up[3],L[3],N[3];dirOf(az,e,gc);up[0]=-sinf(e)*cosf(az);up[1]=cosf(e);up[2]=-sinf(e)*sinf(az);for(int k=0;k<3;k++){L[k]=r[k]*cosf(tilt)+up[k]*sinf(tilt);N[k]=-r[k]*sinf(tilt)+up[k]*cosf(tilt);}
  {double m=0,q=0;U s=7;for(int i=0;i<20000;i++){float p[3]={rnd(&s)*9,rnd(&s)*9,rnd(&s)*9},v=fb0(p,1,9,.66f);m+=v;q+=v*v;}m/=20000;fbM=m;fbS=sqrtf(q/20000-m*m);}
  static const float D[NCUR]={.16f,.32f,.55f,.85f,1.3f,2.0f,3.0f,4.4f,6.2f},TK[NCUR]={.05f,.20f,.42f,.40f,.40f,.50f,.60f,.70f,.60f},F[NCUR]={.30f,.42f,.55f,.7f,.9f,1.2f,1.6f,2.1f,2.8f};
#pragma omp parallel for schedule(dynamic,2)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){float v=(j+.5f)/H,d[3];dirOf(2*PI*(i+.5f)/W,v*v*PI/2,d);float cx=dot3(d,gc),cy=dot3(d,L),cz=dot3(d,N);float*q=o+((size_t)j*W+i)*3;q[0]=q[1]=q[2]=0;
    float T[3]={1,1,1},C[3]={0,0,0},s0=0,lon=atan2f(cy,cx),p[3]={cx,cy,cz*1.7f},w[3];for(int c=0;c<3;c++){float t[3]={p[c]+c*3.1f,p[(c+1)%3]+5,p[(c+2)%3]};w[c]=fb(t,.8f,5);}
    for(int k=0;k<=NCUR;k++){float s1=k<NCUR?D[k]:22,dk=0;
      /* the stars between the last curtain and this one */
      float E[3]={0,0,0};int n=k<3?2:k<NCUR?4:26;for(int m=0;m<n;m++){float s=s0+(s1-s0)*(m+.5f)/n,ds=(s1-s0)/n,x=-8.2f+s*cx,y=s*cy,z=.018f+s*cz,a=fabsf(z);if(a>3.5f)break;float R=sqrtf(x*x+y*y),ca=.89f,sa=.45f,bx=(x*ca+y*sa)/1.35f,by=(-x*sa+y*ca)/.62f,bz=z/.60f;
        float bu=5.6f*expf(-1.55f*sqrtf(bx*bx+by*by+bz*bz)),di=expf(-(R-8.2f)/3.1f)*(expf(-a/.27f)+.04f*expf(-a/.8f)),yo=expf(-(R-8.2f)/4.2f)*expf(-a/.075f)*.9f;
        E[0]+=ds*(bu*1.20f+di*1.02f+yo*.74f);E[1]+=ds*(bu*.94f+di*.92f+yo*.92f);E[2]+=ds*(bu*.62f+di*.80f+yo*1.28f);}
      float b_=fabsf(cz);if(k<NCUR&&b_<.8f){float q2[3]={p[0]+.10f*w[0]+k*2.3f,p[1]+.10f*w[1]+k*5.1f,p[2]+.10f*w[2]+k*1.9f};float n1=fb(q2,F[k]*1.5f,10-(k>4)),hz=(.105f/D[k])*(1+.50f*w[k%3]);hz=cl(hz,.014f,.24f);float env=expf(-powf(b_/hz,1.25f));if(k<2)env*=.55f;
        /* the great rift: more of the near dust on the side the band rises to */
        float rift=k>=1&&k<=4?.45f+1.5f*expf(-(lon-.42f)*(lon-.42f)/.30f):1;float th=threads(q2,F[k]*2.6f,7-(k>5));
        dk=TK[k]*rift*env*expf(1.15f*n1-.55f)*(.30f+1.30f*th)*1.35f;
        /* star clouds, and gas that glows pink where they are young */
        float g=expf((.46f*fb(q2,F[k]*2.3f+3,8)-.1f)*expf(-b_*b_/.022f));float hii=ss(1.75f,3.1f,fb(q2,F[k]*2.1f+7,7))*env*(k>2)*1.1f*(s1-s0);E[0]=E[0]*g+hii*1.3f;E[1]=E[1]*g+hii*.22f;E[2]=E[2]*g+hii*.50f;}
      static const float K[3]={.76f,1.f,1.30f};for(int c=0;c<3;c++){C[c]+=T[c]*E[c];T[c]*=expf(-K[c]*dk);}s0=s1;}
    /* two small neighbours */
    static const float LM[2][4]={{-1.38f,-.57f,.050f,1.0f},{-1.02f,-.77f,.024f,.6f}};for(int m=0;m<2;m++){float b=LM[m][1],l=LM[m][0],t[3]={cosf(b)*cosf(l),cosf(b)*sinf(l),sinf(b)},a=acosf(cl(cx*t[0]+cy*t[1]+cz*t[2],-1,1))/LM[m][2];if(a<4.5f){float g=LM[m][3]*expf(-1.25f*a*(1+.35f*w[0]))*expf(.5f*fb(p,9,7));C[0]+=.8f*g;C[1]+=.92f*g;C[2]+=1.1f*g;}}
    float ex=expf(-.075f/(d[1]+.045f));for(int c=0;c<3;c++)q[c]=C[c]*ex*(c==0?1:c==1?expf(-.022f/(d[1]+.05f)):expf(-.055f/(d[1]+.05f)));}}
/* a sky that is given, not worked out: clear, red green blue, CHh rows of CW from the sun's side round to the other; the air before clouds takes its colour */
void air_night(const float*c){memcpy(Clear,c,(size_t)CW*CHh*12);
  for(int j=0;j<PH;j++)for(int i=0;i<PW;i++){float o[3];clearAt(PI*i/(PW-1),(float)j/(PH-1),o);float*p=Per+(size_t)(j*PW+i)*(PN+1)*6;for(int k=0;k<=PN;k++)for(int q=0;q<3;q++)p[k*6+q]=o[q]*(1-p[k*6+3+q])*.9f;}}
