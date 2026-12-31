// tree crowns on the ground, and the soft open-sky factor
static inline unsigned hsh(int x,int y,int s){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)s*2246822519u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static inline float rn(unsigned h,int k){h=(h^(k*0x9E3779B9u))*0x85EBCA6Bu;h^=h>>13;h*=0xC2B2AE35u;h^=h>>16;return (h&0xFFFFFF)*(1.f/16777216.f);}
// h: ground in, top of the leaves out. hc: canopy height in quarter metres. fir: 0..255 how much spruce and fir. tint: brightness of each crown (128 = 1), warm: colour of each crown (128 = none)
// wrap>0: the pattern repeats every wrap metres (both lattices must divide it)
void crowns(float*h,const unsigned char*hc,const unsigned char*fir,unsigned char*tint,unsigned char*warm,int nx,int ny,float d,double x0,double y0,float a1,float a2,int wrap){
#pragma omp parallel for schedule(dynamic,16)
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t q=(size_t)j*nx+i;float H0=hc[q]*.25f;if(H0<2.f){tint[q]=128;warm[q]=128;continue;}
  double X=x0+i*(double)d,Y=y0+j*(double)d;float best=.30f*H0,bt=.62f,bw=0;float jit=.7f*(rn(hsh(i,j,77),1)-.5f);
  for(int L=0;L<2;L++){float a=L?a2:a1;int n=wrap?(int)(wrap/a+.5f):0;int cx=(int)floor(X/a),cy=(int)floor(Y/a);
   for(int v=cy-1;v<=cy+1;v++)for(int u=cx-1;u<=cx+1;u++){int uu=n?((u%n)+n)%n:u,vv=n?((v%n)+n)%n:v;unsigned k=hsh(uu,vv,L);if(L&&rn(k,9)>.42f)continue;
     float px=(float)((u+.5+.86*(rn(k,1)-.5))*a-X),py=(float)((v+.5+.86*(rn(k,2)-.5))*a-Y);float r2=px*px+py*py;if(r2>a*a*1.1f)continue;
     int ci=i+(int)lrintf(px/d),cj=j+(int)lrintf(py/d);if(ci<0)ci=0;if(cj<0)cj=0;if(ci>=nx)ci=nx-1;if(cj>=ny)cj=ny-1;size_t c=(size_t)cj*nx+ci;float H=hc[c]*.25f;if(H<2.f)continue;
     int con=rn(k,7)*255<fir[c];if(L&&con)continue;float s=rn(k,3),f,r,z;float R=sqrtf(r2);
     if(con){r=a*(.34f+.2f*s);f=.82f+.45f*rn(k,4);z=H*f-R*2.4f;if(R>r*1.25f)continue;}
     else{r=a*(L?(.44f+.16f*s):(.5f+.28f*s));f=(L?1.08f:.80f)+.30f*rn(k,4);float lob=1+.22f*sinf(3*atan2f(py,px)+6.28f*rn(k,5))+.12f*sinf(5*atan2f(py,px)+6.28f*rn(k,6));float w=R/(r*lob);if(w>1.25f)continue;z=H*f-r*.62f*w*w*(1+.5f*w*w)+jit;}
     if(z>best){best=z;bt=(con?.80f:.86f)+.34f*rn(k,8);bw=con?-.25f:(rn(k,10)-.45f)*1.f;}}}
  h[q]+=best;tint[q]=(unsigned char)clampf(bt*128,0,255);warm[q]=(unsigned char)clampf(128+bw*100,0,255);}}
// open sky over every point of the ground, bent by slope: mean over azimuths. a coarse grid is enough
void openness(const float*h,float*o,int nx,int ny,float d,int naz,float reach){
#pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){float z=h[(size_t)j*nx+i],s=0;for(int a=0;a<naz;a++){float c=cosf(6.2831853f*(a+.5f)/naz),n=sinf(6.2831853f*(a+.5f)/naz),m=0;for(float r=1;r*d<reach;r*=1.35f){float u=i+c*r,v=j+n*r;if(u<0||v<0||u>=nx-1||v>=ny-1)break;float t=(bil(h,nx,ny,u,v)-z)/(r*d);if(t>m)m=t;}s+=1/(1+m*m);}o[(size_t)j*nx+i]=s/naz;}}
