// the animal made of light
#include "fw.c"
static float *QZ=0,*QC=0,*QV=0;static int qw=0,qh=0;
// P,N world space; A natural coords xyz + rack flag + reveal(0..1)
void spirit(const Scene*s,const float*v,int OW,int OH,float T,int nv,const float*P,const float*N,const float*A,int nt,const uint32_t*I,const float*col /*body lo, body hi, rack: 9*/,float gain,float veil,float*out,const float*zo,int mirror,float zice,int ch){
  int W=OW*2,H=OH*2;if(qw!=W||qh!=H){free(QZ);free(QC);free(QV);QV=calloc((size_t)W*H,4);QZ=malloc(4*(size_t)W*H);QC=malloc(16*(size_t)W*H);for(size_t i=0;i<(size_t)W*H;i++)QZ[i]=1e9f;memset(QC,0,16*(size_t)W*H);qw=W;qh=H;}
  float*S=malloc(sizeof(float)*nv*5);int bx0=W,by0=H,bx1=0,by1=0;
  for(int i=0;i<nv;i++){float u[4],z=mirror?2*zice-P[3*i+2]:P[3*i+2];float*q=S+5*i;if(!proj(s,v,W,H,P[3*i],P[3*i+1],z,u)){q[2]=-1;continue;}q[0]=u[0];q[1]=u[1];q[2]=u[2];float dx=s->cam[0]-P[3*i],dy=s->cam[1]-P[3*i+1],dz=(mirror?2*zice-s->cam[2]:s->cam[2])-P[3*i+2],l=1.f/sqrtf(dx*dx+dy*dy+dz*dz);q[3]=(N[3*i]*dx+N[3*i+1]*dy+N[3*i+2]*dz)*l;
    if(q[0]>-W&&q[0]<2*W){bx0=MINF(bx0,(int)q[0]-2);bx1=MAXF(bx1,(int)q[0]+3);by0=MINF(by0,(int)q[1]-2);by1=MAXF(by1,(int)q[1]+3);}}
  bx0=MAXF(bx0,0);by0=MAXF(by0,0);bx1=MINF(bx1,W);by1=MINF(by1,H);if(bx0>=bx1||by0>=by1){free(S);return;}
  for(int t=0;t<nt;t++){int a=I[3*t],b=I[3*t+1],c=I[3*t+2];const float*p=S+5*a,*q=S+5*b,*r=S+5*c;if(p[2]<0||q[2]<0||r[2]<0)continue;float ar=(q[0]-p[0])*(r[1]-p[1])-(r[0]-p[0])*(q[1]-p[1]);if(fabsf(ar)<1e-7f)continue;float ia=1.f/ar;
    int xa=MAXF((int)ceilf(MINF(p[0],MINF(q[0],r[0]))-.5f),bx0),xb=MINF((int)floorf(MAXF(p[0],MAXF(q[0],r[0]))-.5f),bx1-1),ya=MAXF((int)ceilf(MINF(p[1],MINF(q[1],r[1]))-.5f),by0),yb=MINF((int)floorf(MAXF(p[1],MAXF(q[1],r[1]))-.5f),by1-1);
    for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){float fx=x+.5f,fy=y+.5f,w0=((q[0]-fx)*(r[1]-fy)-(r[0]-fx)*(q[1]-fy))*ia,w1=((r[0]-fx)*(p[1]-fy)-(p[0]-fx)*(r[1]-fy))*ia,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;float z=w0*p[2]+w1*q[2]+w2*r[2];size_t j=(size_t)y*W+x;if(!mirror&&zo[(size_t)(y>>1)*OW+(x>>1)]<z)continue;
      float f=1.f-fabsf(w0*p[3]+w1*q[3]+w2*r[3]);f=CL01(f);float rim=f*f*f;float*C=QC+4*j;const float*A0=A+5*a,*A1=A+5*b,*A2=A+5*c;float nx=w0*A0[0]+w1*A1[0]+w2*A2[0],ny=w0*A0[1]+w1*A1[1]+w2*A2[1],nz=w0*A0[2]+w1*A1[2]+w2*A2[2],rk=w0*A0[3]+w1*A1[3]+w2*A2[3],rv=w0*A0[4]+w1*A1[4]+w2*A2[4];
      if(rv<=0)continue;
      C[3]+=rim*.16f*rv; // edges behind show through, like glass
      if(z<QZ[j]){QZ[j]=z;QV[j]=rv;float nb=fbm(nz*1.5f-T*.09f,ny*1.9f+nx+T*.05f),wp=nb*4.4f;
        float st=vn(nz*2.1f+ny*.7f-T*.42f+wp,(ny-nz*.10f)*19.f+nx*11.f+wp*2.f),s2=vn(nz*4.3f-T*.75f+wp,(ny-nz*.12f)*41.f+nx*23.f);st=st*st*st*.9f+s2*s2*s2*1.5f; // light combed along the coat
        float cloud=sst(.34f,.80f,nb),hgt=sst(-.1f,2.3f,ny),core=1.f-f;float g=(.050f+.30f*cloud*cloud)*(.45f+.55f*hgt)+.34f*st*(.18f+.82f*cloud)*(.35f+.65f*hgt)+(.95f*rim+.26f*f*f)*(.55f+.50f*hgt);g*=1.f-.18f*core;
        float u=CL01(.15f+1.15f*(nb-.30f)+.22f*(ny-1.2f));if(rk>.5f){g=.42f+.35f*st+1.05f*rim;for(int h=0;h<3;h++)C[h]=col[6+h]*g*rv;}else{float w=CL01(st*.55f+rim*.35f);for(int h=0;h<3;h++){float c0=col[h]+(col[3+h]-col[h])*u;C[h]=(c0+(1.f-c0)*w*.45f)*g*rv;}}}}}
  for(int y=by0/2;y<(by1+1)/2&&y<OH;y++)for(int x=bx0/2;x<(bx1+1)/2&&x<OW;x++){float r=0,g=0,b=0,e=0,vv=0;int n=0;for(int j=0;j<2;j++)for(int i=0;i<2;i++){size_t q=(size_t)(2*y+j)*W+2*x+i;if(QZ[q]<1e8f){n++;vv+=QV[q];r+=QC[4*q];g+=QC[4*q+1];b+=QC[4*q+2];e+=QC[4*q+3];QZ[q]=1e9f;QC[4*q]=QC[4*q+1]=QC[4*q+2]=0;}QC[4*q+3]=0;}if(!n)continue;float a=vv*.25f*veil,k=.25f*gain;float*o=out+ch*((size_t)y*OW+x);e*=k;o[0]=o[0]*(1-a)+r*k+e*col[3];o[1]=o[1]*(1-a)+g*k+e*col[4];o[2]=o[2]*(1-a)+b*k+e*col[5];}
  free(S);}
// single stars: x y z  r g b  size  phase
void dots(const Scene*s,const float*v,int OW,int OH,float T,int n,const float*D,float*out,const float*zo,int mirror,float zice,int ch,float k){
  for(int i=0;i<n;i++){const float*q=D+8*i;float u[4];if(!proj(s,v,OW,OH,q[0],q[1],mirror?2*zice-q[2]:q[2],u))continue;float x=u[0],y=u[1],r=q[6];if(x<3||y<3||x>OW-4||y>OH-4)continue;if(zo&&zo[(size_t)(int)y*OW+(int)x]<u[2])continue;float tw=.62f+.38f*sinf(T*(2.f+4.f*q[7])+q[7]*50.f);tw*=k;int R=(int)(r*2.2f+1.5f);
    for(int yy=(int)y-R;yy<=(int)y+R;yy++)for(int xx=(int)x-R;xx<=(int)x+R;xx++){if(xx<0||yy<0||xx>=OW||yy>=OH)continue;float a=xx+.5f-x,b=yy+.5f-y,d=(a*a+b*b)/(r*r);float g=expf(-d*1.6f)*tw;float*o=out+ch*((size_t)yy*OW+xx);o[0]+=q[3]*g;o[1]+=q[4]*g;o[2]+=q[5]*g;}}}
// hanging light: rays that rise from a line, thick near the bottom, thin above.  x y z height  r g b  r2 g2 b2
void rays(const Scene*s,const float*v,int OW,int OH,int n,const float*D,float*out,const float*zo,int mirror,float zice,int ch,float w){
  for(int i=0;i<n;i++){const float*q=D+10*i;float a[4],b[4];if(!proj(s,v,OW,OH,q[0],q[1],mirror?2*zice-q[2]:q[2],a)||!proj(s,v,OW,OH,q[0],q[1],mirror?2*zice-q[2]-q[3]:q[2]+q[3],b))continue;float x0=a[0],y0=a[1],y1=b[1];int up=y1<y0;int ya=MAXF((int)(up?y1:y0),0),yb=MINF((int)(up?y0:y1)+1,OH),xa=MAXF((int)(x0-w*2.2f),0),xb=MINF((int)(x0+w*2.2f)+1,OW);float iL=1.f/(y1-y0+1e-3f),iw=1.f/(w*w);
    for(int y=ya;y<yb;y++){float t=(y+.5f-y0)*iL;if(t<0||t>1)continue;float g=sst(0.f,.07f,t)*powf(1.f-t,1.7f),m=sst(.12f,.85f,t);const float*Z=zo?zo+(size_t)y*OW:0;for(int x=xa;x<xb;x++){if(Z&&Z[x]<a[2])continue;float d=(x+.5f-x0);float e=expf(-d*d*iw)*g;float*o=out+ch*((size_t)y*OW+x);for(int h=0;h<3;h++)o[h]+=(q[4+h]+(q[7+h]-q[4+h])*m)*e;}}}}
// direction of every picture point, turned upside down in the ice, looked up in the sky picture
void icesky(const Scene*s,const float*v,int W,int H,const float*sky,int SW,int SH,float*o){
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float px=v[0]+v[2]*((x+.5f)/W*2-1),py=v[1]+v[3]*(1-(y+.5f)/H*2);float cx=px*s->tw,cy=py*s->th;const float*R=s->R;float d[3];for(int c=0;c<3;c++)d[c]=R[c]*cx+R[3+c]*cy-R[6+c];float*q=o+3*((size_t)y*W+x);if(d[2]>0){q[0]=q[1]=q[2]=0;continue;}d[2]=-d[2]+.04f;float X=R[0]*d[0]+R[1]*d[1]+R[2]*d[2],Y=R[3]*d[0]+R[4]*d[1]+R[5]*d[2],Z=-(R[6]*d[0]+R[7]*d[1]+R[8]*d[2]);float u=(X/(Z*s->tw)*.5f+.5f)*SW-.5f,w=(.5f-Y/(Z*s->th)*.5f)*SH-.5f;u=MINF(MAXF(u,0.f),SW-1.01f);w=MINF(MAXF(w,0.f),SH-1.01f);int i=(int)u,j=(int)w;u-=i;w-=j;for(int h=0;h<3;h++){const float*a=sky+3*((size_t)j*SW+i)+h;float p=a[0]+(a[3]-a[0])*u,r=a[3*SW]+(a[3*SW+3]-a[3*SW])*u;q[h]=p+(r-p)*w;}}}
