// THE MILKY WAY AS A CAMERA SEES IT (the skies 'stars', 'moon', 'storm'). galaxy.c works one out from nothing; this one follows the real one, seen from the
// high south of America in June: the bright middle in the Archer, the great dark rift, the Pipe, the rivers of dust round Antares, the Coal Sack beside the Cross,
// the star clouds and the pink gas where they really are. Everything is laid out in the galaxy's own degrees (l along the band, b across it); between
// those known places the dust and the star clouds are random, with the roughness real dust has. Light is added up in three layers, each behind its own dust.
#define RAD (PI/180)
static float mfM[4],mfS[4];
/* soft noise added up from coarse to fine; keep: how strong each finer size still is */
static inline float mf0(const float*p,float f,int oct,float keep){float a=0,k=1,x=p[0]*f+11.3f,y=p[1]*f+4.7f,z=p[2]*f+8.1f;for(int o=0;o<oct;o++){a+=k*vol(Gn,x,y,z);float t=x;x=y*2.03f+1.7f;y=z*2.03f+3.1f;z=t*2.03f+.9f;k*=keep;}return a;}
static const float MK[4]={.58f,.66f,.74f,.80f};
static inline float mf(const float*p,float f,int oct,int k){return (mf0(p,f,oct,MK[k])-mfM[k])/mfS[k];}
/* torn threads: 1 on the thread, 0 away from it */
static inline float strands(const float*p,float f,int oct){float a=0,k=1,x=p[0]*f,y=p[1]*f,z=p[2]*f,w=1,s=0;for(int o=0;o<oct;o++){float n=1-fminf(fabsf(vol(Gn,x,y,z))*3.4f,1);n*=n;a+=k*n*w;s+=k;w=cl(n*1.7f,.1f,1);float t=x;x=y*2.11f+4.7f;y=z*2.11f+1.1f;z=t*2.11f+2.9f;k*=.62f;}return a/s;}
static inline float dl(float a,float b){float d=a-b;while(d>180)d-=360;while(d<-180)d+=360;return d;}
/* star clouds: l b, half width along and across, how strong, how warm */
static const float CLOUDS[][6]={{1.8f,-3.9f,3.6f,2.1f,.62f,.9f},{-2.5f,-3.2f,3.0f,1.6f,.38f,.95f},{5.5f,-3.8f,2.6f,1.3f,.40f,.8f},{12.8f,-1.6f,1.5f,.75f,.62f,.45f},{27.f,-2.7f,2.9f,1.9f,.62f,.6f},{20.f,-3.f,4.f,2.f,.22f,.6f},{-9.f,-3.6f,3.4f,1.7f,.30f,.8f},{-28.f,-1.6f,4.2f,1.6f,.36f,.5f},{-19.f,-3.0f,4.f,1.8f,.26f,.6f},{-41.f,-2.2f,4.f,1.6f,.22f,.4f},{-72.f,-1.2f,5.5f,1.9f,.34f,.15f},{-60.f,1.8f,3.f,1.3f,.16f,.2f},{44.f,-4.f,6.f,2.2f,.22f,.4f},{75.f,1.5f,8.f,2.8f,.36f,.2f},{-95.f,-3.f,7.f,3.f,.16f,.1f},{-3.f,5.2f,3.f,1.2f,.22f,1.f},{8.f,4.6f,4.f,1.2f,.18f,.9f},
  {17.f,8.4f,6.f,1.7f,.26f,.7f},{31.f,9.0f,7.f,2.0f,.24f,.45f},{46.f,7.4f,6.f,2.0f,.24f,.3f},{4.f,9.0f,4.f,1.6f,.16f,.9f},{36.f,-3.2f,3.5f,1.6f,.40f,.3f},{52.f,-2.4f,5.f,1.7f,.30f,.25f},{62.f,3.f,4.f,1.8f,.28f,.2f}};
/* gas that glows: l b, radius, how strong, kind (0 pink, 1 blue dust round hot stars, 2 amber round Antares) */
static const float GAS[][5]={{6.0f,-1.2f,.62f,2.6f,0},{7.0f,-.3f,.26f,1.5f,0},{15.1f,-.7f,.42f,1.8f,0},{17.0f,.8f,.42f,1.3f,0},{-8.8f,.7f,.50f,1.2f,0},{-6.9f,.8f,.55f,1.3f,0},{-15.f,1.5f,.8f,.55f,0},{-17.f,1.1f,.4f,.45f,0},{-24.f,.2f,.5f,.4f,0},{-32.f,-.5f,.5f,.35f,0},{-72.4f,-.7f,1.05f,2.6f,0},{-65.2f,-1.7f,.7f,.8f,0},{-69.f,-.4f,.4f,.5f,0},{-54.f,-1.f,.4f,.3f,0},{18.5f,1.9f,1.3f,.26f,0},{25.4f,.0f,.4f,.4f,0},{85.f,-1.f,1.4f,.7f,0},{78.f,2.f,2.6f,.22f,0},{6.3f,23.6f,4.6f,.045f,0},{-100.f,-4.f,9.f,.03f,0},{-7.f,16.9f,1.0f,.30f,1},{-6.8f,17.9f,.7f,.22f,1},{-8.4f,15.6f,1.5f,.17f,2},{-9.f,22.7f,.8f,.10f,1},{7.2f,-.1f,.22f,1.2f,1}};
/* clouds of dust that have names: l b, half width along and across, lean, how thick */
static const float DARK[][6]={{-57.f,-.4f,2.7f,1.9f,20,3.2f},{0.f,4.6f,4.4f,.75f,-24,1.7f},{2.6f,6.4f,1.5f,1.5f,0,2.0f},{-3.5f,3.6f,3.2f,.8f,-8,1.5f},{-6.5f,16.6f,2.2f,1.1f,0,1.1f},{-1.5f,12.5f,6.f,.55f,-38,1.0f},{-4.5f,10.2f,5.5f,.5f,-46,.9f},{-15.f,9.f,6.f,1.6f,-20,.8f},{22.f,8.f,7.f,2.4f,15,.9f},{33.f,3.4f,6.f,2.f,8,1.3f},{-25.f,3.5f,6.f,1.4f,-10,.9f},{-44.f,2.4f,5.f,1.2f,10,.8f},{88.f,1.f,3.5f,2.f,0,1.4f},{12.5f,-.1f,1.8f,.5f,30,1.2f}};
/* the frame: par az, height (radians) of the middle, lean (radians): how steeply the band climbs to the right; F: middle, along (l grows), across (north) */
static void mframe(const float*par,float F[3][3]){float az=par[0],e=par[1],t=par[2],r[3]={-sinf(az),0,cosf(az)},up[3]={-sinf(e)*cosf(az),cosf(e),-sinf(e)*sinf(az)};dirOf(az,e,F[0]);for(int k=0;k<3;k++){F[1][k]=-r[k]*cosf(t)-up[k]*sinf(t);F[2][k]=-r[k]*sinf(t)+up[k]*cosf(t);}}
void milky_axes(const float*par,float*o){float F[3][3];mframe(par,F);memcpy(o,F,36);}
/* o: W x H x 3, light; s: W x H, how many stars stand there (after the dust) */
void milky(float*o,float*sd,int W,int H,const float*par){float F[3][3];mframe(par,F);
  for(int k=0;k<4;k++){double m=0,q=0;U s=7+k;for(int i=0;i<20000;i++){float p[3]={rnd(&s)*9,rnd(&s)*9,rnd(&s)*9},v=mf0(p,1,9,MK[k]);m+=v;q+=v*v;}m/=20000;mfM[k]=m;mfS[k]=sqrtf(q/20000-m*m);}
#pragma omp parallel for schedule(dynamic,2)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){float v=(j+.5f)/H,d[3];dirOf(2*PI*(i+.5f)/W,v*v*PI/2,d);float p[3]={dot3(d,F[0]),dot3(d,F[1]),dot3(d,F[2])},l=atan2f(p[1],p[0])/RAD,b=asinf(cl(p[2],-1,1))/RAD;float*q=o+((size_t)j*W+i)*3;
    /* slow bends, so that nothing follows a ruler */
    float w1=mf(p,2.2f,4,0),pw[3]={p[1]+3,p[2]+7,p[0]},w2=mf(pw,2.4f,4,0),L=l+2.2f*w1,B=b+.9f*w2,al=fabsf(l);
    /* the dust's own roughness: lumps drawn out along the band, and threads that leave it at a slant */
    float s1[3]={p[0]+.012f*w2,p[1]*.78f+.012f*w1,p[2]*1.35f},g1=mf(s1,3.1f,10,2),s2[3]={p[0]+.02f*w1+4,p[1]*.72f+p[2]*.30f,p[2]*1.25f+.012f*w2+1},g2=mf(s2,6.5f,9,3);
    float s3[3]={p[0]*1.2f,p[1]*.55f+p[2]*.62f,p[2]*1.0f-p[1]*.34f},th=strands(s3,5.2f,7),s4[3]={p[0]+2,p[1]*.9f,p[2]*.9f+5},th2=strands(s4,13.f,6);
    /* 1. where the dust lies. The rift: from the Swan down past the Eagle, over the bright side of the middle, and thinner on */
    float br=l>0?mixf(2.0f,3.3f,ss(0,24,l))-2.9f*ss(35,80,l):mixf(2.2f,.6f,ss(0,-26,l))-.5f*ss(-26,-60,l),wr=l>0?mixf(2.7f,2.9f,ss(0,22,l))-.9f*ss(45,85,l):mixf(2.9f,1.5f,ss(0,-30,l)),ar=(l>0?mixf(1.15f,1.5f,ss(0,16,l))*(1-.35f*ss(50,100,l)):mixf(1.15f,.75f,ss(0,-22,l)))*(1-.65f*ss(75,140,al));
    float x=(B-br)/wr,rift=ar*expf(-powf(fabsf(x),x>0?1.5f:2.2f)),lane=1.35f*expf(-powf(fabsf(B+.05f)/(.75f+.9f*ss(60,140,al)),1.4f))*(1-.45f*ss(40,130,al));
    float high=.16f*expf(-fabsf(b)/11.f)*(.6f+.8f*ss(60,0,al)),named=0;
    for(int k=0;k<sizeof DARK/sizeof*DARK;k++){const float*D=DARK[k];float x_=dl(L,D[0]),y_=B-D[1];if(fabsf(x_)>16||fabsf(y_)>12)continue;float c=cosf(D[4]*RAD),s=sinf(D[4]*RAD),u=(x_*c+y_*s)/D[2],w=(-x_*s+y_*c)/D[3],r=u*u+w*w;if(r<9)named+=D[5]*expf(-powf(r,.8f)*.9f)*(.35f+1.1f*th);}
    float ln1=expf(1.10f*g1-.60f),ln2=expf(.95f*g2-.45f);
    float t1=(rift*(.35f+1.6f*th)+high)*ln1*(.45f+.55f*ln2)*2.15f+named*(.55f+.45f*ln1)*(.6f+.4f*ln2)*1.15f;   /* near dust */
    float t2=lane*(.30f+1.5f*th2)*ln2*1.15f+rift*.35f*ln2;                                            /* far dust, close to the plane */
    /* 2. the stars. The disc, which thickens and brightens toward the middle; the swollen middle itself; the star clouds */
    float in=expf(-powf(al/46.f,1.25f)),disc=(.10f+.36f*in+.05f*expf(-powf(dl(l,-72)/26,2)))*expf(-powf(fabsf(b+.6f)/(4.2f+2.2f*in),1.12f)),wide=(.050f+.075f*in)*expf(-fabsf(b)/(10+4*in))+.012f;
    float rb=sqrtf(l*l/(12.5f*12.5f)+(b+1.f)*(b+1.f)/(7.4f*7.4f)),bul=1.75f*expf(-1.60f*powf(rb,1.12f)),rough=expf(.24f*g2-.03f),E1[3]={0,0,0},E2[3]={0,0,0};
    static const float WARM[3]={1.18f,.90f,.62f},COOL[3]={.80f,.93f,1.16f};float sc=0,scw=0;
    for(int k=0;k<sizeof CLOUDS/sizeof*CLOUDS;k++){const float*D=CLOUDS[k];float x_=dl(L,D[0])/D[2],y_=(B-D[1])/D[3],r=x_*x_+y_*y_;if(r<10){float e=D[4]*expf(-powf(r,.85f)*.8f)*expf(.42f*g1);sc+=e;scw+=e*D[5];}}
    for(int k=0;k<3;k++){float mid=mixf(COOL[k],WARM[k],.30f+.45f*in);E1[k]=(wide*mixf(COOL[k],WARM[k],.35f)*.9f+disc*mid*.42f*rough);E2[k]=disc*mid*.75f*rough+bul*WARM[k]*rough+(sc-scw)*COOL[k]*.95f+scw*WARM[k]*.95f;}
    /* 3. gas: soft clouds with torn insides */
    float N[3]={0,0,0};for(int k=0;k<sizeof GAS/sizeof*GAS;k++){const float*D=GAS[k];float x_=dl(l+.10f*D[2]*w1,D[0]),y_=b-D[1];float r=sqrtf(x_*x_+y_*y_)/D[2];if(r>4)continue;float s5[3]={p[0]*1.f+k,p[1],p[2]},f=mf(s5,30.f/sqrtf(D[2]),7,1),e=D[3]*(expf(-1.9f*r*r)*expf(.75f*f)+.20f*expf(-1.6f*r));int c=D[4];static const float C[3][3]={{1.f,.30f,.44f},{.34f,.56f,1.05f},{1.f,.62f,.26f}};for(int m=0;m<3;m++)N[m]+=e*C[c][m];}
    /* faint red veils of gas all along the band */
    {float f=fmaxf(mf(s4,9.f,7,1)-.55f,0)*expf(-powf(fabsf(b)/6.5f,1.5f))*(.35f+.65f*ss(120,40,al));N[0]+=.120f*f;N[1]+=.018f*f;N[2]+=.055f*f;}
    static const float K[3]={.74f,1.f,1.34f};float air=d[1],lum=0;
    for(int k=0;k<3;k++){float T1=expf(-K[k]*t1),T2=expf(-K[k]*t2),c=E1[k]*(.45f+.55f*T1)+T1*(T2*E2[k]+.10f*E2[k]*expf(-K[k]*t2*.3f)+N[k]*.62f);
      /* light that the nearest dust itself gives back: never quite black, a little brown */
      c+=(1-T1)*.020f*(k==0?1.15f:k==1?.95f:.85f)*(.4f+in);lum+=c*(k==1?.6f:.2f);q[k]=c;}
    /* two small neighbours, the Clouds of Magellan */
    static const float LM[2][4]={{-80.f,-33.f,2.6f,.085f},{-57.f,-44.f,1.4f,.055f}};for(int m=0;m<2;m++){float B_=LM[m][1]*RAD,L_=LM[m][0]*RAD,t[3]={cosf(B_)*cosf(L_),cosf(B_)*sinf(L_),sinf(B_)},a=acosf(cl(dot3(p,t),-1,1))/RAD/LM[m][2];if(a<4){float g=LM[m][3]*expf(-1.2f*a*(1+.3f*w1))*expf(.45f*g2);q[0]+=.85f*g;q[1]+=.93f*g;q[2]+=1.08f*g;lum+=g;}}
    if(sd)sd[(size_t)j*W+i]=lum;}
}
/* stars too many and too faint to be drawn one by one: n of them, more where dens is high, put into the picture as small soft dots. wide: their size (radians) */
void grain(float*o,int W,int H,const float*dens,double n,float wide,float even,float pw,float top,U seed){
  /* how many fall in each row */
  double*row=malloc((H+1)*8);row[0]=0;for(int j=0;j<H;j++){float v=(j+.5f)/H,el=v*v*PI/2,a=cosf(el)*v;double s=0;for(int i=0;i<W;i++)s+=even+dens[(size_t)j*W+i];row[j+1]=row[j]+s*a;}double tot=row[H];
    for(int part=0;part<3;part++)
#pragma omp parallel for schedule(dynamic,1)
  for(int blk=part;blk<H/16+1;blk+=3){/* strips of 16 rows, every third one at a time, so that two workers never touch the same dots */
    double*cum=malloc((W+1)*8);for(int j=blk*16;j<(blk+1)*16&&j<H;j++){U s=h32(seed*977+j*131071+5);cum[0]=0;for(int i=0;i<W;i++)cum[i+1]=cum[i]+even+dens[(size_t)j*W+i];double m=n*(row[j+1]-row[j])/tot;int c=(int)m+(rnd(&s)<m-(int)m);float v=(j+.5f)/H,el=v*v*PI/2,rowh=PI*v/H,air=expf(-.12f/(sinf(el)+.035f));
      float w=fmaxf(wide,.62f*rowh),sx=fmaxf(w/cosf(el)/(2*PI/W),.55f),sy=fmaxf(w/rowh,.55f);if(sy>7)sy=7;int rx=ceilf(2.4f*sx),ry=ceilf(2.4f*sy);if(ry>14)ry=14;if(rx>40)continue;float peak=wide*wide/(w*w);
      for(int k=0;k<c;k++){double t=rnd(&s)*cum[W];int a=0,b=W;while(b-a>1){int q=(a+b)/2;if(cum[q]<=t)a=q;else b=q;}float x=a+rnd(&s),y=j+rnd(&s),f=fminf(powf(rnd(&s)+1e-5f,-pw),top)*peak*air,h=rnd(&s),C[3]={mixf(.74f,1.22f,h)*f,.92f*f,mixf(1.20f,.66f,h)*f};
        for(int q=-ry;q<=ry;q++){int J=(int)floorf(y)+q;if(J<0||J>=H||J<(blk-1)*16||J>=(blk+2)*16)continue;float dy=(J+.5f-y)/sy;for(int r=-rx;r<=rx;r++){int I=(int)floorf(x)+r;float dx=(I+.5f-x)/sx,g=expf(-.5f*(dx*dx+dy*dy));I=(I%W+W)%W;float*z=o+((size_t)J*W+I)*3;z[0]+=C[0]*g;z[1]+=C[1]*g;z[2]+=C[2]*g;}}}}
    free(cum);}
  free(row);}
