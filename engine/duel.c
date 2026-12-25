// eyes that look back, and something moving under the ice
#include "storm.c"
static inline float h1(float x){x=sinf(x*127.1f)*43758.5453f;return x-floorf(x);}
// one eye: centre(3) right(3) up(3) open gx gy  iris rgb  glow round seed   = 18 numbers
void eyes(const Scene*s,const float*v,int OW,int OH,int n,const float*E,float*out,const float*zo,int mirror,float zice,int ch,float k,float bias){
  for(int i=0;i<n;i++){const float*q=E+18*i;float a[4],b[4],c[4];
    #define PZ(Z) (mirror?2*zice-(Z):(Z))
    if(!proj(s,v,OW,OH,q[0],q[1],PZ(q[2]),a)||!proj(s,v,OW,OH,q[0]+q[3],q[1]+q[4],PZ(q[2]+q[5]),b)||!proj(s,v,OW,OH,q[0]+q[6],q[1]+q[7],PZ(q[2]+q[8]),c))continue;
    float ax=b[0]-a[0],ay=b[1]-a[1],bx=c[0]-a[0],by=c[1]-a[1],det=ax*by-bx*ay,la=hypotf(ax,ay),lb=hypotf(bx,by);if(la<.7f||lb<.5f||fabsf(det)<.22f*la*lb)continue;float id=1.f/det,rx=(fabsf(ax)+fabsf(bx))*1.2f+2,ry=(fabsf(ay)+fabsf(by))*1.2f+2;
    int xa=MAXF((int)(a[0]-rx),0),xb=MINF((int)(a[0]+rx)+1,OW),ya=MAXF((int)(a[1]-ry),0),yb=MINF((int)(a[1]+ry)+1,OH);float open=q[9],rnd=q[16],asp=sqrtf((q[6]*q[6]+q[7]*q[7]+q[8]*q[8])/(q[3]*q[3]+q[4]*q[4]+q[5]*q[5]+1e-9f)),px=1.f/lb,pu=1.f/la,sd=q[17];
    for(int y=ya;y<yb;y++)for(int x=xa;x<xb;x++){size_t j=(size_t)y*OW+x;if(zo&&zo[j]<a[2]-bias)continue;float dx=x+.5f-a[0],dy=y+.5f-a[1],U=(dx*by-dy*bx)*id,V=(ax*dy-ay*dx)*id;float w=1.f-U*U;if(w<-.35f)continue;float lw=w>0?powf(w,.85f-.35f*rnd):0,up=lw*(.04f+.96f*open),lo=lw*(.03f+.80f*open+.17f*open*rnd),lid=V>0?up:lo;float d=fabsf(V)-lid;if(w<0)d=MAXF(d,(-w)*.6f);
      float in=CL01(.5f-d/px),rim=CL01(1.f-fabsf(d-.05f)/(.085f+px*.7f))*CL01((1.16f-fabsf(U))/.16f);if(in<=0&&rim<=0)continue;float col[3]={0,0,0};
      if(in>0){float Y=V*asp,gx=q[10]*.42f,gy=q[11]*.34f*asp,X=U-gx,Z=Y-gy,r=hypotf(X,Z),R=.47f*(asp<.75f?asp*1.45f:1.f),th=atan2f(Z,X);float sh=1.f-.55f*(U*U+V*V*.8f);sh*=.55f+.45f*sst(0.f,.42f,up-V);float vein=sst(.80f,1.f,sinf(U*9.f+sinf(V*7.f+sd*9.f)*2.f+sd*30.f)*.5f+.5f)*sst(.35f,1.f,fabsf(U));
        col[0]=.105f*sh*(1.f+.25f*vein);col[1]=.098f*sh*(1.f-.45f*vein);col[2]=.092f*sh*(1.f-.45f*vein);
        float e=sst(R+pu*1.4f,R-pu*1.4f,r);if(e>0){float t=r/R,f=.5f+.5f*sinf(th*23.f+sinf(th*7.f+sd*11.f)*1.7f+t*3.f),f2=.5f+.5f*sinf(th*41.f-t*6.f+sd*5.f),br=(.30f+.70f*f*f2+.35f*sst(.75f,.40f,t))*(1.f-.82f*sst(.80f,1.f,t))*(.7f+.6f*sst(.1f,-.4f,Z/R));float pr=.40f*(.58f+.42f*powf(fabsf(cosf(3.f*th+1.5708f)),3.f)),p=sst(pr+.05f+pu/R,pr-pu/R,t);for(int h=0;h<3;h++){float ic=q[12+h]*br*(1.f+.8f*sst(.62f,.36f,t));ic*=1.f-p;col[h]+=(ic-col[h])*e;}}
        float hx=U+.24f,hy=Y-.26f*asp,hl=expf(-(hx*hx+hy*hy)*150.f);for(int h=0;h<3;h++)col[h]=col[h]*q[15]+hl*.30f*open;}
      float o_[3];float g=rim*(1-in);for(int h=0;h<3;h++){static const float gold[3]={.20f,.115f,.042f};o_[h]=col[h]*in+gold[h]*g*(.6f+.5f*q[15]);}
      float A=CL01(in+g);float*o=out+ch*j;if(mirror)for(int h=0;h<3;h++)o[h]+=o_[h]*k;else for(int h=0;h<3;h++)o[h]=o[h]*(1-A)+o_[h]*k;}}}
// the shadow under the ice, at quarter size: L = darkness, r, g, b.   spine: x y z radius along
void under(const Scene*s,const float*v,int W,int H,int n,const float*S,float*L,const float*hot,float seam){
  for(int y=0;y<H;y++){float py=v[1]+v[3]*(1-(y+.5f)/H*2);for(int x=0;x<W;x++){float*o=L+4*((size_t)y*W+x);o[0]=o[1]=o[2]=o[3]=0;float px=v[0]+v[2]*((x+.5f)/W*2-1);const float*R=s->R;float cz=40;float gx=0,gy=0;int ok=1;
      for(int it=0;it<2;it++){float X=(px+v[4]/s->tw*(1.f/cz-v[6]))*s->tw,Y=(py+v[5]/s->th*(1.f/cz-v[6]))*s->th,dz=R[2]*X+R[5]*Y-R[8];if(dz>-.015f){ok=0;break;}cz=-s->cam[2]/dz;gx=s->cam[0]+(R[0]*X+R[3]*Y-R[6])*cz;gy=s->cam[1]+(R[1]*X+R[4]*Y-R[7])*cz;}
      if(!ok||gy>95)continue;float bd=0,gl=0;
      for(int i=0;i<n-1;i++){const float*a=S+5*i,*b=a+5;float dx=b[0]-a[0],dy=b[1]-a[1],ex=gx-a[0],ey=gy-a[1],t=CL01((ex*dx+ey*dy)/(dx*dx+dy*dy+1e-6f)),z=a[2]+(b[2]-a[2])*t,r=a[3]+(b[3]-a[3])*t;ex-=dx*t;ey-=dy*t;float dep=MAXF(-z-r,0.f),soft=1.f+dep*.22f,d=sqrtf(ex*ex+ey*ey)/(r*soft),vis=expf(-dep*.20f)*(z>r?0.f:1.f);if(d>1.6f)continue;float k=vis*sst(1.45f,.55f,d);if(k>bd)bd=k;float l=a[4]+(b[4]-a[4])*t,sm=.5f+.5f*cosf(l*seam);sm*=sm;sm*=sm;float g=vis*vis*sm*expf(-d*d*2.2f);if(g>gl)gl=g;}
      o[0]=bd;o[1]=gl*hot[0];o[2]=gl*hot[1];o[3]=gl*hot[2];}}}

static inline float n2(float x,float y){float ix=floorf(x),iy=floorf(y),fx=x-ix,fy=y-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
  #define HH(a,b) h1((a)*.731f+(b)*1.917f+.37f)
  float a=HH(ix,iy),b=HH(ix+1,iy),c=HH(ix,iy+1),d=HH(ix+1,iy+1);return a+(b-a)*fx+(c-a)*fy+(a-b-c+d)*fx*fy;}
static float *BZ=0,*BC=0;static int bw_=0,bh_=0;
// blades with a pattern drawn on them. corner = x y z  u v  r g b  heat id   (u along, v across -1..1).  kind 0 light, 1 black ice
void blades(const Scene*s,const float*v,int OW,int OH,int nv,const float*V,int nt,const uint32_t*I,float*out,float*zo,int kind,int mirror,float zice,int ch,float k,const float*hot){
  int W=OW*2,H=OH*2;if(bw_<W||bh_<H){free(BZ);free(BC);BZ=malloc(4*(size_t)W*H);BC=malloc(12*(size_t)W*H);for(size_t i=0;i<(size_t)W*H;i++)BZ[i]=1e9f;bw_=W;bh_=H;}
  float*S=malloc(12*(size_t)nv);int bx0=W,by0=H,bx1=0,by1=0;
  for(int i=0;i<nv;i++){float u[4],*q=S+3*i;const float*p=V+10*i;if(!proj(s,v,W,H,p[0],p[1],mirror?2*zice-p[2]:p[2],u)||u[2]<1.f){q[2]=-1;continue;}q[0]=u[0];q[1]=u[1];q[2]=1.f/u[2];if(q[0]<-W||q[0]>2*W||q[1]<-H*2||q[1]>3*H){}
    bx0=MINF(bx0,(int)MAXF(q[0],-9.f)-2);bx1=MAXF(bx1,(int)MINF(q[0],W+9.f)+3);by0=MINF(by0,(int)MAXF(q[1],-9.f)-2);by1=MAXF(by1,(int)MINF(q[1],H+9.f)+3);}
  bx0=MAXF(bx0,0)&~1;by0=MAXF(by0,0)&~1;bx1=MINF(bx1,W);by1=MINF(by1,H);if(bx0>=bx1||by0>=by1){free(S);return;}
  for(int t=0;t<nt;t++){int a=I[3*t],b=I[3*t+1],c=I[3*t+2];const float*p=S+3*a,*q=S+3*b,*r=S+3*c;if(p[2]<0||q[2]<0||r[2]<0)continue;float ar=(q[0]-p[0])*(r[1]-p[1])-(r[0]-p[0])*(q[1]-p[1]);if(fabsf(ar)<1e-5f)continue;float ia=1.f/ar;
    int xa=MAXF((int)ceilf(MINF(p[0],MINF(q[0],r[0]))-.5f),bx0),xb=MINF((int)floorf(MAXF(p[0],MAXF(q[0],r[0]))-.5f),bx1-1),ya=MAXF((int)ceilf(MINF(p[1],MINF(q[1],r[1]))-.5f),by0),yb=MINF((int)floorf(MAXF(p[1],MAXF(q[1],r[1]))-.5f),by1-1);if(xa>xb||ya>yb)continue;const float*A=V+10*a,*B=V+10*b,*D=V+10*c;float id=A[9];
    for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){float fx=x+.5f,fy=y+.5f,w0=((q[0]-fx)*(r[1]-fy)-(r[0]-fx)*(q[1]-fy))*ia,w1=((r[0]-fx)*(p[1]-fy)-(p[0]-fx)*(r[1]-fy))*ia,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;float iz=w0*p[2]+w1*q[2]+w2*r[2],z=1.f/iz;size_t j=(size_t)y*W+x;if(z>=BZ[j])continue;if(!mirror&&zo&&zo[(size_t)(y>>1)*OW+(x>>1)]<z)continue;BZ[j]=z;w0*=p[2]*z;w1*=q[2]*z;w2*=r[2]*z;
      #define AT(h) (w0*A[h]+w1*B[h]+w2*D[h])
      float U=AT(3),VV=AT(4),c0=AT(5),c1=AT(6),c2=AT(7),ht=AT(8),av=fabsf(VV);float*C=BC+3*j;
      if(kind==0){float quill=expf(-av*av*260.f),edge=sst(.80f,1.f,av),vn=.5f+.5f*cosf((U*46.f-av*7.f)*(1.f+.3f*id));vn=vn*vn*vn;float dot=.5f+.5f*cosf(U*60.f);dot=dot*dot*dot*dot*expf(-av*av*60.f);float ring=.5f+.5f*cosf(U*13.f+id*6.f);ring=powf(ring,14.f);float g=.34f+.30f*vn*(1.f-av*.5f)+.9f*quill+.95f*edge+.9f*dot+.55f*ring;g*=.62f+.55f*U;C[0]=c0*g;C[1]=c1*g;C[2]=c2*g;float e=ht*(quill*.8f+edge*.5f+ring*.7f+dot*.6f);C[0]+=hot[0]*e;C[1]+=hot[1]*e;C[2]+=hot[2]*e;}
      else{float n=n2(U*9.f+id*31.f,VV*2.3f+id*17.f),m=n2(U*26.f+id*11.f,VV*6.f-id*7.f),cr=1.f-fabsf(n*2.f-1.f);cr=powf(cr,9.f);float cr2=1.f-fabsf(m*2.f-1.f);cr2=powf(cr2,12.f);float fac=.62f+.76f*h1(floorf(U*6.f+VV*1.3f+id*5.f)+id*13.f);float edge=sst(.72f,1.f,av),tip=sst(.72f,1.f,U),frost=n2(U*60.f,VV*22.f+id*9.f);float g=.55f*fac+.65f*edge*(.5f+.8f*frost)+.8f*tip+.35f*cr2;C[0]=c0*g;C[1]=c1*g;C[2]=c2*g;float e=ht*(cr*1.0f+.28f*cr2+.10f*(1.f-U));C[0]+=hot[0]*e;C[1]+=hot[1]*e;C[2]+=hot[2]*e;}}}
  for(int y=by0/2;y<(by1+1)/2&&y<OH;y++)for(int x=bx0/2;x<(bx1+1)/2&&x<OW;x++){float c[3]={0,0,0},zz=1e9f;int n=0;for(int j=0;j<2;j++)for(int i=0;i<2;i++){size_t q=(size_t)(2*y+j)*W+2*x+i;if(BZ[q]<1e8f){n++;zz=MINF(zz,BZ[q]);for(int h=0;h<3;h++)c[h]+=BC[3*q+h];BZ[q]=1e9f;}}if(!n)continue;size_t j=(size_t)y*OW+x;float*o=out+ch*j;
    if(mirror)for(int h=0;h<3;h++)o[h]+=c[h]*.25f*k;else{float a=1.f-n*.25f;for(int h=0;h<3;h++)o[h]=o[h]*a+c[h]*.25f*k;if(n>1&&zo)zo[j]=zz;}}
  free(S);}
// an eye that is an eclipse: a hole with a burning edge.  centre(3) right(3) up(3) open gx gy  rgb  k round seed
void voids(const Scene*s,const float*v,int OW,int OH,float T,int n,const float*E,float*out,const float*zo,int mirror,float zice,int ch,float k,float bias){
  for(int i=0;i<n;i++){const float*q=E+18*i;float a[4],b[4],c[4];if(!proj(s,v,OW,OH,q[0],q[1],PZ(q[2]),a)||!proj(s,v,OW,OH,q[0]+q[3],q[1]+q[4],PZ(q[2]+q[5]),b)||!proj(s,v,OW,OH,q[0]+q[6],q[1]+q[7],PZ(q[2]+q[8]),c))continue;
    float ax=b[0]-a[0],ay=b[1]-a[1],bx=c[0]-a[0],by=c[1]-a[1],det=ax*by-bx*ay,la=hypotf(ax,ay),lb=hypotf(bx,by);if(la<.8f||fabsf(det)<.10f*la*lb)continue;float id=1.f/det,rx=(fabsf(ax)+fabsf(bx))*1.9f+2,ry=(fabsf(ay)+fabsf(by))*1.9f+2,op=q[9],rnd=q[16],px=1.f/MAXF(lb,.5f),sd=q[17],asp=hypotf(hypotf(q[6],q[7]),q[8])/(hypotf(hypotf(q[3],q[4]),q[5])+1e-6f);
    int xa=MAXF((int)(a[0]-rx),0),xb=MINF((int)(a[0]+rx)+1,OW),ya=MAXF((int)(a[1]-ry),0),yb=MINF((int)(a[1]+ry)+1,OH);
    for(int y=ya;y<yb;y++)for(int x=xa;x<xb;x++){size_t j=(size_t)y*OW+x;if(zo&&zo[j]<a[2]-bias)continue;float dx=x+.5f-a[0],dy=y+.5f-a[1],U=(dx*by-dy*bx)*id,VV=(ax*dy-ay*dx)*id,w=1.f-U*U,lid=(w>0?powf(w,1.15f-.65f*rnd):0.f)*(.03f+.97f*op),d=fabsf(VV)-lid;if(w<0)d=hypotf(fabsf(U)-1.f,VV);float in=CL01(.5f-d/px),Y=VV*asp,r=hypotf(U,Y),th=atan2f(Y,U);
      float halo=expf(-MAXF(d,0)*7.f)*(.35f+.65f*(.5f+.5f*sinf(th*18.f+sinf(th*5.f+T*.7f+sd*9.f)*2.f)))+.35f*expf(-MAXF(d,0)*2.4f),rim=expf(-d*d*(d>0?160.f:420.f));float g=(rim*2.2f+halo*.42f)*q[15]*sst(1.9f,1.2f,MAXF(fabsf(U),fabsf(VV)));
      float X=U-q[10]*.4f,Z=Y-q[11]*.3f*asp,rr=hypotf(X,Z),R=.42f*(asp<.75f?asp*1.5f:1.f),t2=atan2f(Z,X),fil=.5f+.5f*sinf(t2*30.f+sinf(t2*9.f+sd*7.f)*1.5f);float ir=in*(expf(-powf((rr/R-1.f)*7.f,2.f))*1.5f+.55f*fil*sst(1.f,.75f,rr/R)*sst(.38f,.62f,rr/R)*(.6f+.4f*op))*q[15];
      float*o=out+ch*j;if(mirror)for(int h=0;h<3;h++)o[h]+=q[12+h]*(g+ir)*k;else for(int h=0;h<3;h++)o[h]=o[h]*(1.f-in*.97f)+q[12+h]*(g*(1-in)+ir)*k;}}}
// the thing that is the whole lake: rings of teeth turning against each other, seen through the ice
void abyss(const Scene*s,const float*v,int W,int H,const float*c,const float*rg,int nr,float T,float vis,const float*hot,const float*cold,float open_,float*L){
  // rg per ring: radius, width, count, turn, brightness, lean
  for(int y=0;y<H;y++){float py=v[1]+v[3]*(1-(y+.5f)/H*2);for(int x=0;x<W;x++){float*o=L+4*((size_t)y*W+x);o[0]=o[1]=o[2]=o[3]=0;float px=v[0]+v[2]*((x+.5f)/W*2-1);const float*R=s->R;float cz=40,gx=0,gy=0;int ok=1;
      for(int it=0;it<2;it++){float X=(px+v[4]/s->tw*(1.f/cz-v[6]))*s->tw,Y=(py+v[5]/s->th*(1.f/cz-v[6]))*s->th,dz=R[2]*X+R[5]*Y-R[8];if(dz>-.012f){ok=0;break;}cz=-s->cam[2]/dz;gx=s->cam[0]+(R[0]*X+R[3]*Y-R[6])*cz;gy=s->cam[1]+(R[1]*X+R[4]*Y-R[7])*cz;}
      if(!ok||gy>92)continue;float ex=(gx-c[0])/c[2],ey=(gy-c[1])/c[3],r=hypotf(ex,ey),th=atan2f(ey,ex);float dark=0,gl=0,ed=0,soft=.6f+cz*.012f;
      for(int i=0;i<nr;i++){const float*q=rg+6*i;float a=(th+q[3])*q[2]/6.2831853f,fr=a-floorf(a)-.5f,id=floorf(a);float t=(r-(q[0]-q[1]))/(2*q[1]);if(t<-.15f||t>1.2f)continue;float w=.46f*(1.f-CL01(t))*(.75f+.25f*h1(id+i*7.f))+.02f,d=(fabsf(fr)-w)*6.2831853f/q[2]*r;float pix=.010f*soft;float in=sst(pix,-pix,d)*sst(-.05f,.03f,t)*sst(1.05f,.97f,t);dark=MAXF(dark,in*.85f);float e=expf(-d*d/(pix*pix*3.f))*sst(-.05f,.03f,t)*sst(1.05f,.9f,t);ed+=e*q[4]*.6f;gl+=(1.f-in)*q[4]*.045f*sst(-.1f,.2f,t)*sst(1.15f,.8f,t);float rc=(r-(q[0]-q[1]*.96f))/(pix*1.3f);ed+=expf(-rc*rc)*q[4]*.9f;}
      float core=expf(-r*r*26.f);gl+=core*.5f;float f=vis*sst(1.25f,.95f,r);o[0]=f*(.45f*sst(1.1f,.7f,r)+.55f*dark);for(int h=0;h<3;h++)o[1+h]=f*((ed+gl)*hot[h]+ed*cold[h]);}}}
