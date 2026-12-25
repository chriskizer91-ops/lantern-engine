// light and shadow: a lamp, things in front of it, haze that shows every beam.
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
typedef float f;
static inline f cl(f x,f a,f b){return x<a?a:x>b?b:x;}
static inline f mixf(f a,f b,f k){return a+(b-a)*k;}
static inline f samp(const f*b,int W,int H,f x,f y,f out){if(!(x>=0&&y>=0&&x<W-1&&y<H-1))return out;int i=(int)x,j=(int)y;f u=x-i,v=y-j;const f*p=b+(long)j*W+i;return (p[0]*(1-u)+p[1]*u)*(1-v)+(p[W]*(1-u)+p[W+1]*u)*v;}
// straight threads, soft edged, added up. s: x0 y0 x1 y1 half-width then one value a channel (stride 5+nc); flat ends so they join
void lines(f*b,int W,int H,int nc,int n,const f*s,f soft){
  for(int k=0;k<n;k++,s+=5+nc){f x0=s[0],y0=s[1],x1=s[2],y1=s[3],hw=s[4],dx=x1-x0,dy=y1-y0,L=sqrtf(dx*dx+dy*dy);if(L<1e-4f)continue;f R=hw+2.6f*soft+1;f mn=fminf(y0,y1)-R,mx=fmaxf(y0,y1)+R;int j0=(int)fmaxf(mn,0),j1=(int)fminf(mx,H-1);f ux=dx/L,uy=dy/L,is=1/(soft*1.3f);
    f any=0;for(int c=0;c<nc;c++)any+=fabsf(s[5+c]);if(any<1e-6f)continue;
    // thin threads keep their total weight
    f g=hw<soft?hw/soft:1;
    for(int j=j0;j<=j1;j++){f yy=j-y0;int i0,i1;f lo=fminf(x0,x1)-R,hi=fmaxf(x0,x1)+R;if(fabsf(uy)>.02f){f xc=x0+yy*ux/uy,w=R/fabsf(uy);lo=fmaxf(lo,xc-w);hi=fminf(hi,xc+w);}
      if(hi<0||lo>W-1)continue;i0=(int)fmaxf(lo,0);i1=(int)fminf(hi+1,W-1);f*q=b+((long)j*W+i0)*nc;
      for(int i=i0;i<=i1;i++,q+=nc){f xx=i-x0,t=xx*ux+yy*uy,e=cl(t+.5f,0,1)*cl(L-t+.5f,0,1);if(e<=0)continue;f d=fabsf(xx*uy-yy*ux);f z=(d-hw)*is;f a=z<=-1?1:z>=2?0:expf(-(z+1)*(z+1)*.7f);a*=e*g;for(int c=0;c<nc;c++)q[c]+=a*s[5+c];}}}}
// cloth between threads: triangles, each adds its own thickness; edge-on folds are darker
void tri(f*b,int W,int H,const f*A,const f*B,const f*C,f v){
  f x0=fminf(A[0],fminf(B[0],C[0])),x1=fmaxf(A[0],fmaxf(B[0],C[0])),y0=fminf(A[1],fminf(B[1],C[1])),y1=fmaxf(A[1],fmaxf(B[1],C[1]));int j0=(int)ceilf(fmaxf(y0,0)),j1=(int)floorf(fminf(y1,H-1));
  const f*P[3]={A,B,C};
  for(int j=j0;j<=j1;j++){f lo=1e9,hi=-1e9;for(int k=0;k<3;k++){const f*p=P[k],*q=P[(k+1)%3];f a=p[1],c=q[1];if((a<=j&&c>j)||(c<=j&&a>j)){f x=p[0]+(j-a)/(c-a)*(q[0]-p[0]);if(x<lo)lo=x;if(x>hi)hi=x;}}
    if(hi<0||lo>W-1||hi<lo)continue;f*r=b+(long)j*W;f a=cl(lo,0,W-1),c=cl(hi,0,W-1);int i0=(int)a,i1=(int)c;if(i0==i1)r[i0]+=v*(c-a);else{r[i0]+=v*(i0+1-a);for(int i=i0+1;i<i1;i++)r[i]+=v;r[i1]+=v*(c-i1);}}}
void cloth(f*b,int W,int H,int n,const f*A,const f*B,const f*v){for(int i=0;i<n-1;i++){tri(b,W,H,A+2*i,B+2*i,A+2*i+2,v[i]);tri(b,W,H,B+2*i,A+2*i+2,B+2*i+2,v[i]);}}
void fillp(f*b,int W,int H,int n,const f*p,f v){for(int i=1;i<n-1;i++)tri(b,W,H,p,p+2*i,p+2*i+2,v);}
// look out from the lamp along every direction: g = lamp basis: a(3) e1(3) e2(3)
void polar(int nc,const f**G,int W,int H,f R,const f*g,int NF,int M,const f*beta,const f*shift,f out,f**P){
  const f*a=g,*e1=g+3,*e2=g+6;f sx=(W-1)/(2*R),sy=(H-1)/(2*R);
  for(int i=0;i<NF;i++){f ph=i*6.28318530718f/NF,c=cosf(ph),s=sinf(ph);f e[3]={c*e1[0]+s*e2[0],c*e1[1]+s*e2[1],c*e1[2]+s*e2[2]};
    for(int m=0;m<M;m++){f cb=cosf(beta[m]),sb=sinf(beta[m]);f wx=-cb*a[0]+sb*e[0],wy=-cb*a[1]+sb*e[1],wz=-cb*a[2]+sb*e[2];
      if(wz>-.12f){for(int k=0;k<nc;k++)P[k][(long)i*M+m]=0;continue;}
      f u=wx/-wz+shift[0],v=wy/-wz+shift[1],x=(u+R)*sx,y=(R-v)*sy;for(int k=0;k<nc;k++)P[k][(long)i*M+m]=samp(G[k],W,H,x,y,k==0?out:0);}}}
// put what every lamp does to the haze on the picture. cam: pos(3) right(3) up(3) fwd(3) f cx cy. T: NF x A x nc
void unpolar(f*restrict o,int W,int H,int y0,int y1,const f*cam,const f*g,int NF,int A,f amax,f pw,int nc,const f*restrict T,int flip){
  f F=cam[12],cx=cam[13],cy=cam[14],sg=flip?-1:1,ia=1/amax;f*bx=malloc(sizeof(f)*W*2),*by=bx+W;
  f r0=cam[3]/F,r1=sg*cam[4]/F,r2=cam[5]/F;f k0=r0*g[0]+r1*g[1]+r2*g[2],k1=r0*g[3]+r1*g[4]+r2*g[5],k2=r0*g[6]+r1*g[7]+r2*g[8];
  for(int j=y0;j<y1;j++){f yy=(cy-j)/F;f d0=cam[9]+yy*cam[6]-cx*r0,d1=sg*(cam[10]+yy*cam[7])-cx*r1,d2=cam[11]+yy*cam[8]-cx*r2;f c0=d0*g[0]+d1*g[1]+d2*g[2],c1=d0*g[3]+d1*g[4]+d2*g[5],c2=d0*g[6]+d1*g[7]+d2*g[8];
    #pragma omp simd
    for(int i=0;i<W;i++){f ca=c0+i*k0,p=c1+i*k1,q=c2+i*k2;f al=atan2f(sqrtf(p*p+q*q),ca),ph=atan2f(q,p)*.15915494309f;ph=ph<0?ph+1:ph;f x=expf(pw*logf(al*ia+1e-9f))*(A-1);bx[i]=x>A-1.001f?A-1.001f:x;by[i]=ph*NF;}
    f*restrict z=o+(long)j*W*3;for(int i=0;i<W;i++,z+=3){int xi=(int)bx[i],yi=(int)by[i];f u=bx[i]-xi,v=by[i]-yi;if(yi>=NF)yi=NF-1;int yn=yi+1>=NF?0:yi+1;const f*r=T+((long)yi*A+xi)*3,*s=T+((long)yn*A+xi)*3;f a=(1-u)*(1-v),b=u*(1-v),c=(1-u)*v,d=u*v;for(int k=0;k<3;k++)z[k]+=r[k]*a+r[k+3]*b+s[k]*c+s[k+3]*d;}}
  free(bx);}
// where the eye meets the plane that holds the strings: how much light gets through towards us
void through(f*o,int W,int H,const f*cam,const f*L,f dg,const f*T,int GW,f R,f out){
  f F=cam[12],cx=cam[13],cy=cam[14],sx=(GW-1)/(2*R);for(int j=0;j<H;j++){f yy=(cy-j)/F;for(int i=0;i<W;i++){f xx=(i-cx)/F;f d[3];for(int k=0;k<3;k++)d[k]=cam[9+k]+xx*cam[3+k]+yy*cam[6+k];f t=(L[2]-dg-cam[2])/d[2];f u=(cam[0]+t*d[0]-L[0])/dg,v=(cam[1]+t*d[1]-L[1])/dg;o[(long)j*W+i]=samp(T,GW,GW,(u+R)*sx,(R-v)*sx,out);}}}
// the floor. tex: height-x, height-z, colour, wet, crack, crack-arrival (TW x TW x 6, tiles every TS metres, several sizes)
typedef struct{f L[3];f col[3];f sh[2];}Lamp;
void floor_(f*o,int W,int H,int y0,const f*cam,int nl,const f*lamps,const f**GT,const f*S,const f*TB,int GW,f R,const f*hist,int nh,f dh,const f**tex,const int*TW,int nt,f TS,const f*refl,int RW,int RH,f grow,const f*ember,f gain,f sgain,f*depth){
  f F=cam[12],cx=cam[13],cy=cam[14],sx=(GW-1)/(2*R);
  for(int j=y0;j<H;j++){f yy=(cy-j)/F;for(int i=0;i<W;i++){f xx=(i-cx)/F;f d[3];for(int k=0;k<3;k++)d[k]=cam[9+k]+xx*cam[3+k]+yy*cam[6+k];if(d[1]>-1e-4f)continue;f t=-cam[1]/d[1];f X=cam[0]+t*d[0],Z=cam[2]+t*d[2];f dl=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);f dist=t*dl;if(dist>60)continue;
      f px=dist/F/(TS/TW[0])*sqrtf(fmaxf(-dl/d[1],1))*.7f;int l=0;while(l<nt-1&&px>1.4f){px*=.5f;l++;}
      const f*tx=tex[l];int tw=TW[l];f a=X/TS,b=Z/TS;a=(a-floorf(a))*tw;b=(b-floorf(b))*tw;int ia=(int)a%tw,ib=(int)b%tw,ja=(ia+1)%tw,jb=(ib+1)%tw;f u=a-(int)a,v=b-(int)b;f q[6];for(int k=0;k<6;k++)q[k]=(tx[((long)ib*tw+ia)*6+k]*(1-u)+tx[((long)ib*tw+ja)*6+k]*u)*(1-v)+(tx[((long)jb*tw+ia)*6+k]*(1-u)+tx[((long)jb*tw+ja)*6+k]*u)*v;
      f open=cl((grow-q[5])*9,0,1)*q[4];f wet=q[3];f bump=1-.75f*wet;f n[3]={-q[0]*bump,1,-q[1]*bump};f nl_=1/sqrtf(n[0]*n[0]+1+n[2]*n[2]);for(int k=0;k<3;k++)n[k]*=nl_;f V[3]={-d[0]/dl,-d[1]/dl,-d[2]/dl};f c[3]={0,0,0};
      f fog=1-cl((dist+cam[2]*.70f)*.16f,0,1);fog*=fog*cl((lamps[2]-.15f-Z)*.55f,0,1);wet=.35f+.65f*wet;
      for(int k=0;k<nl;k++){const f*P=lamps+8*k;f lx=P[0]-X,ly=P[1],lz=P[2]-Z;if(lz<.05f)continue;f r2=lx*lx+ly*ly+lz*lz,r=sqrtf(r2),ir=1/r;f gu=-lx/lz+P[6],gv=-ly/lz+P[7],gx=(gu+R)*sx,gy=(R-gv)*sx;f li=0,sl[3]={0,0,0};
        f h=r*dh;int hi=(int)h;if(hi<nh-1){f w=h-hi;f e=hist[hi]*(1-w)+hist[hi+1]*w;if(e>1e-5f)li=e*samp(GT[k],GW,GW,gx,gy,0);}
        if((k==0||sgain<0)&&sgain!=0){f tb=samp(TB,GW,GW,gx,gy,1);int gi=(int)gx,gj=(int)gy;if(gi>=0&&gj>=0&&gi<GW-1&&gj<GW-1){f uu=gx-gi,vv=gy-gj;const f*p=S+((long)gj*GW+gi)*3;for(int z=0;z<3;z++)sl[z]=(sgain<0?P[3+z]:1.f)*((p[z]*(1-uu)+p[z+3]*uu)*(1-vv)+(p[z+3*GW]*(1-uu)+p[z+3*GW+3]*uu)*vv)*tb*fabsf(sgain);}}
        if(li<1e-5f&&sl[0]+sl[1]+sl[2]<1e-5f)continue;
        f D[3]={lx*ir,ly*ir,lz*ir};f nd=fmaxf(n[0]*D[0]+n[1]*D[1]+n[2]*D[2],0);f hx=D[0]+V[0],hy=D[1]+V[1],hz=D[2]+V[2],hl=1/sqrtf(hx*hx+hy*hy+hz*hz);f nh_=fmaxf((n[0]*hx+n[1]*hy+n[2]*hz)*hl,0);f fr=.04f+.96f*powf(1-cl((V[0]*hx+V[1]*hy+V[2]*hz)*hl,0,1),5);
        f sp=(powf(nh_,40+500*wet)*(1.2f+14*wet)+powf(nh_,9)*.35f)*(fr*3.f+.10f)*fminf(nd*6,1);f w=(q[2]*nd*(1-.55f*wet)+sp)/(r2+.6f)*(1-.92f*open);
        for(int z=0;z<3;z++)c[z]+=w*(li*P[3+z]+sl[z]);}
      f fv=.03f+.97f*powf(1-cl(V[1],0,1),5);f ri=(fv*(.45f+.55f*wet)*.8f)*(1-open);f rx=(i+.5f)*RW/W-.5f+n[0]*RW*.10f,ry=(j+.5f)*RH/H-.5f+n[2]*RH*.10f;rx=cl(rx,0,RW-1.01f);ry=cl(ry,0,RH-1.01f);int gi=(int)rx,gj=(int)ry;f uu=rx-gi,vv=ry-gj;const f*p=refl+((long)gj*RW+gi)*3;
      f*z=o+((long)j*W+i)*3;for(int k=0;k<3;k++){f m=(p[k]*(1-uu)+p[k+3]*uu)*(1-vv)+(p[k+3*RW]*(1-uu)+p[k+3*RW+3]*uu)*vv;z[k]=z[k]*mixf(1,cl(dist*.05f-.05f,0,.4f),fog)+(c[k]*gain+m*ri*2.2f+ember[k]*open*(.55f+.45f*q[2]*4))*fog;}
      if(depth)depth[(long)j*W+i]=dist;}}}
// dust: x y z size seed, lit only where the light gets through
void motes(f*o,int W,int H,const f*cam,int n,const f*m,int nl,const f*lamps,const f**GT,const f*S,const f*TB,int GW,f R,f dg,const f*hist,int nh,f dh,f focus,f blur,f gain,f sgain){
  f F=cam[12],cx=cam[13],cy=cam[14],sx=(GW-1)/(2*R);
  for(int k=0;k<n;k++,m+=5){f p[3]={m[0]-cam[0],m[1]-cam[1],m[2]-cam[2]};f z=p[0]*cam[9]+p[1]*cam[10]+p[2]*cam[11];if(z<.35f)continue;f x=cx+F*(p[0]*cam[3]+p[1]*cam[4]+p[2]*cam[5])/z,y=cy-F*(p[0]*cam[6]+p[1]*cam[7]+p[2]*cam[8])/z;f rr=m[3]*F/z,cf=fabsf(1/z-1/focus)*blur*F;f r=sqrtf(rr*rr+cf*cf+.55f);if(r>W*.03f)r=W*.03f;if(x<-r||y<-r||x>W+r||y>H+r)continue;f c[3]={0,0,0};
    for(int l=0;l<nl;l++){const f*P=lamps+8*l;f lx=P[0]-m[0],ly=P[1]-m[1],lz=P[2]-m[2];if(lz<dg)continue;f r2=lx*lx+ly*ly+lz*lz,rd=sqrtf(r2);f gx=(-lx/lz+P[6]+R)*sx,gy=(R+ly/lz-P[7])*sx;f li=0,h=rd*dh;int hi=(int)h;if(hi<nh-1)li=(hist[hi]*(1-h+hi)+hist[hi+1]*(h-hi))*samp(GT[l],GW,GW,gx,gy,0);f w=1/(r2+1);for(int q=0;q<3;q++)c[q]+=li*P[3+q]*w;
      if((l==0||sgain<0)&&sgain!=0){f tb=samp(TB,GW,GW,gx,gy,1);int gi=(int)gx,gj=(int)gy;if(gi>=0&&gj>=0&&gi<GW-1&&gj<GW-1)for(int q=0;q<3;q++)c[q]+=(sgain<0?P[3+q]:1.f)*S[((long)gj*GW+gi)*3+q]*tb*w*fabsf(sgain);}}
    f e=c[0]+c[1]+c[2];if(e<1e-5f)continue;f am=gain*rr*rr/(r*r);int i0=(int)fmaxf(x-r-1,0),i1=(int)fminf(x+r+2,W-1),j0=(int)fmaxf(y-r-1,0),j1=(int)fminf(y+r+2,H-1);
    for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){f dd=sqrtf((i-x)*(i-x)+(j-y)*(j-y));f a=cl(r-dd+.5f,0,1)*(.75f+.25f*dd/r);if(a<=0)continue;f*q=o+((long)j*W+i)*3;for(int h=0;h<3;h++)q[h]+=c[h]*am*a;}}}
// eye and film: soft shoulder, deep blacks, fine grain so dark skies stay smooth
static f DEV[4097];static int devok=0;
void develop(const f*restrict o,uint8_t*restrict d,int W,int H,f ex,const f*tint,f vig,f grain,f toe,uint32_t seed){
  if(!devok){for(int i=0;i<=4096;i++)DEV[i]=powf(i/4096.f,1/2.2f);devok=1;}
  f*restrict L=malloc(sizeof(f)*W*3);f*restrict N=malloc(sizeof(f)*W*2);
  for(int j=0;j<H;j++){f dy=(j-H*.5f)/(H*.5f);const f*restrict p=o+(long)j*W*3;uint8_t*restrict q=d+(long)j*W*3;
    #pragma omp simd
    for(int i=0;i<W;i++){f dx=(i-W*.5f)/(W*.5f),w=dx*dx+.6f*dy*dy,v=ex/(1+vig*w*w);f a=p[3*i]*v*tint[0],b=p[3*i+1]*v*tint[1],c=p[3*i+2]*v*tint[2];a=a>0?a:0;b=b>0?b:0;c=c>0?c:0;f m=a>b?a:b;m=m>c?m:c;f lum=.25f*a+.6f*b+.15f*c,ds=(m-1.2f)*.10f;ds=ds<0?0:ds>.55f?.55f:ds;f t=toe*.12f;
      a+=(lum-a)*ds;b+=(lum-b)*ds;c+=(lum-c)*ds;a*=a/(a+t)*(1+t);b*=b/(b+t)*(1+t);c*=c/(c+t)*(1+t);
      a=a*(2.51f*a+.03f)/(a*(2.43f*a+.59f)+.14f);b=b*(2.51f*b+.03f)/(b*(2.43f*b+.59f)+.14f);c=c*(2.51f*c+.03f)/(c*(2.43f*c+.59f)+.14f);L[3*i]=a>1?1:a;L[3*i+1]=b>1?1:b;L[3*i+2]=c>1?1:c;
      uint32_t s=((uint32_t)i+(uint32_t)j*1973u*31u+seed*2654435761u)*747796405u+2891336453u;s=((s>>((s>>28)+4))^s)*277803737u;s^=s>>22;N[2*i]=(s&0xffff)*(1/65535.f);N[2*i+1]=(s>>16)*(1/65535.f);}
    for(int i=0;i<W;i++){f n2=N[2*i+1],nz=(N[2*i]+n2-1)*grain;n2=(n2-.5f)*.9f+.5f;for(int k=0;k<3;k++){f y=L[3*i+k]*4096;int h=(int)y;f x=h>=4096?1:DEV[h]+(DEV[h+1]-DEV[h])*(y-h);f x8=x*8;x+=nz*(1-.65f*x)*(.35f+(x8<.65f?x8:.65f));x=x*255+n2;q[3*i+k]=(uint8_t)(x<0?0:x>255?255:x);}}}
  free(L);free(N);}
// how much gets through: of the figures alone, and of everything inside the lamp's opening
void gates(const f*restrict tau,const f*restrict ts,int n,f R,f open,int edge,f*restrict TF,f*restrict TB,f*restrict TA){
  f k=2*R/(n-1),io=1/open;for(int j=0;j<n;j++){f v=R-j*k;const f*a=tau+(long)j*n,*b=ts?ts+(long)j*n:0;f*p=TF+(long)j*n,*r=TB+(long)j*n,*q=TA+(long)j*n;
    #pragma omp simd
    for(int i=0;i<n;i++){f u=-R+i*k,h=(u*u+v*v)*io*io,e=h*h*h;e=edge>6?e*h:e;p[i]=expf(-a[i]);q[i]=e;}
    if(b)
      #pragma omp simd
      for(int i=0;i<n;i++)r[i]=p[i]*expf(-b[i]);
    else memcpy(r,p,sizeof(f)*n);
    #pragma omp simd
    for(int i=0;i<n;i++)q[i]=r[i]*expf(-q[i]);}}
// a veil hanging in the haze: shadows land on it, large and clear. seen from behind, brightest towards the lamp
void veil(f*restrict o,int W,int H,const f*cam,int nl,const f*lamps,const f**GT,int GW,f R,const f*hist,int nh,f dh,f zs,f gain,const f*S,const f*TB,f sgain,const f*wv){
  f F=cam[12],cx=cam[13],cy=cam[14],sx=(GW-1)/(2*R);f*restrict B=malloc(sizeof(f)*W*6);f*bx=B,*by=B+W,*bw=B+2*W,*bh=B+3*W,*XX=B+4*W,*YY=B+5*W;
  for(int j=0;j<H;j++){f yy=(cy-j)/F;f a0=cam[9]+yy*cam[6],a1=cam[10]+yy*cam[7],a2=cam[11]+yy*cam[8];
    #pragma omp simd
    for(int i=0;i<W;i++){f xx=(i-cx)/F,d2=a2+xx*cam[5],t=(zs-cam[2])/d2;XX[i]=cam[0]+t*(a0+xx*cam[3]);YY[i]=cam[1]+t*(a1+xx*cam[4]);}
    for(int k=0;k<nl;k++){const f*P=lamps+8*k;f lz=P[2]-zs;
      #pragma omp simd
      for(int i=0;i<W;i++){f xx=(i-cx)/F,d0=a0+xx*cam[3],d1=a1+xx*cam[4],d2=a2+xx*cam[5],X=XX[i],Y=YY[i];f lx=X-P[0],ly=Y-P[1],r2=lx*lx+ly*ly+lz*lz,r=sqrtf(r2);f co=(lz*d2-lx*d0-ly*d1)/(r*sqrtf(d0*d0+d1*d1+d2*d2));co=co<0?0:co>1?1:co;f c3=co*co*co;f fold=1+wv[0]*sinf(X*wv[1]+wv[2]+sinf(Y*.9f+wv[2]*.7f)*.8f)*sinf(X*wv[1]*.37f-wv[2]*.6f);f fy=Y*2.2f+.15f;fy=fy<0?0:fy>1?1:fy;bw[i]=gain*fold*fy*(.22f+.78f*c3*c3*co)/r2;bh[i]=r*dh;bx[i]=(lx/lz+P[6]+R)*sx;by[i]=(R-ly/lz-P[7])*sx;}
      const f*G=GT[k];f*restrict z=o+(long)j*W*3;
      for(int i=0;i<W;i++,z+=3){f gx=bx[i],gy=by[i];if(!(gx>=0&&gy>=0&&gx<GW-1&&gy<GW-1))continue;int gi=(int)gx,gj=(int)gy,hi=(int)bh[i];f u=gx-gi,v=gy-gj,q0=(1-u)*(1-v),q1=u*(1-v),q2=(1-u)*v,q3=u*v;const f*g=G+(long)gj*GW+gi;f li=0;if(hi<nh-1)li=(hist[hi]*(1-bh[i]+hi)+hist[hi+1]*(bh[i]-hi))*(g[0]*q0+g[1]*q1+g[GW]*q2+g[GW+1]*q3)*bw[i];z[0]+=li*P[3];z[1]+=li*P[4];z[2]+=li*P[5];
        if((k==0||sgain<0)&&sgain!=0){const f*p=S+((long)gj*GW+gi)*3,*t=TB+(long)gj*GW+gi;f w=(t[0]*q0+t[1]*q1+t[GW]*q2+t[GW+1]*q3)*bw[i]*fabsf(sgain);for(int q=0;q<3;q++)z[q]+=(sgain<0?P[3+q]:1.f)*(p[q]*q0+p[q+3]*q1+p[q+3*GW]*q2+p[q+3*GW+3]*q3)*w;}}}}
  free(B);}
// a searchlight: starts narrow, opens, fades. screen points with their own half-widths, n of them: x0 y0 w0 x1 y1 w1 near-bright far-bright r g b
void beams(f*restrict o,int W,int H,int n,const f*b){
  for(int k=0;k<n;k++,b+=11){f x0=b[0],y0=b[1],w0=b[2],x1=b[3],y1=b[4],w1=b[5],dx=x1-x0,dy=y1-y0,L=sqrtf(dx*dx+dy*dy);if(L<1)continue;f ux=dx/L,uy=dy/L,wm=(w0>w1?w0:w1)*2.1f+2,iL=1/L;
    f my=fminf(y0,y1)-wm,My=fmaxf(y0,y1)+wm,lx=fminf(x0,x1)-wm,Lx=fmaxf(x0,x1)+wm;int j0=(int)cl(my,0,H),j1=(int)cl(My+1,0,H);
    for(int j=j0;j<j1;j++){f yy=j-y0,lo=lx,hi=Lx;if(fabsf(uy)>.03f){f xc=x0+yy*ux/uy,w=wm/fabsf(uy);lo=fmaxf(lo,xc-w);hi=fminf(hi,xc+w);}int i0=(int)cl(lo,0,W),i1=(int)cl(hi+1,0,W);f*restrict q=o+(long)j*W*3;
      #pragma omp simd
      for(int i=i0;i<i1;i++){f xx=i-x0,t=(xx*ux+yy*uy)*iL,c=xx*uy-yy*ux;f tt=t<0?0:t>1?1:t,w=w0+(w1-w0)*tt,z=c/w;f e=t<0?-t*L/w0:0;f a=expf(-1.5f*z*z-1.5f*e*e)*(b[6]+(b[7]-b[6])*tt);a*=t>1?0:1;f g=(1-tt)*6;a*=g<1?g:1;q[3*i]+=a*b[8];q[3*i+1]+=a*b[9];q[3*i+2]+=a*b[10];}}}}
// the turning wheel in front of the lamp: uneven slots, a black disc in the middle, rings of light. a[4]: where the slots stand; rings: radius half-width strength
void wheel(f*restrict tau,int n,f R,f cx,f cy,int slots,const f*a,f thr,f hole,int nr,const f*rg,f least){
  f k=2*R/(n-1);f*restrict M=malloc(sizeof(f)*n);f*restrict D=malloc(sizeof(f)*n);
  for(int j=0;j<n;j++){f v=R-j*k-cy;f*t=tau+(long)j*n;
    #pragma omp simd
    for(int i=0;i<n;i++){f u=-R+i*k-cx;D[i]=sqrtf(u*u+v*v);M[i]=0;}
    if(slots)
      #pragma omp simd
      for(int i=0;i<n;i++){f an=atan2f(v,-R+i*k-cx),x=(cosf(an*7+a[0])+cosf(an*11+a[1])+cosf(an*17+a[2])+.6f*cosf(an*29+a[3]))*(1/3.6f),d=D[i]<1?D[i]:1,m=(x-thr)*d*70+.5f;m=m<0?0:m>1?1:m;f h=(D[i]-hole)*250+.5f;h=h<0?0:h>1?1:h;M[i]=hole>0?m*h:m;}
    for(int q=0;q<nr;q++){f r=rg[3*q],w=rg[3*q+1],e=rg[3*q+2];if(e<.02f)continue;
      #pragma omp simd
      for(int i=0;i<n;i++){f z=(w-fabsf(D[i]-r))*430+.5f;z=z<0?0:z>1?1:z;z*=e;M[i]=M[i]>z?M[i]:z;}}
    #pragma omp simd
    for(int i=0;i<n;i++){f m=M[i]>least?M[i]:least;t[i]-=logf(m);}}
  free(M);free(D);}
// four rings of blades turning against each other. each: from to count angle twist open
void blades(f*restrict tau,int n,f R,int nb,const f*b,f out){
  f k=2*R/(n-1);
  for(int j=0;j<n;j++){f v=R-j*k;f*t=tau+(long)j*n;
    #pragma omp simd
    for(int i=0;i<n;i++){f u=-R+i*k,d=sqrtf(u*u+v*v),an=atan2f(v,u),o=d>=out?1:0;
      for(int q=0;q<nb;q++){const f*z=b+6*q;f x=(an*z[2]+z[3]+d*z[4])*.15915494309f;x=x-floorf(x);x=fabsf(x*2-1);f m=(x-z[5])*d*780/z[2];m=m<0?0:m>1?1:m;o=(d>=z[0]&&d<z[1]&&d<out)?m:o;}
      t[i]+=7*o;}}}
