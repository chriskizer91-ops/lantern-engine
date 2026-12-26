/* the song as a country: mountains are piled up where the notes are, rain and time carve them, and then we fly over */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
#define TAU 6.2831853f
typedef float F;
void threads(int n){omp_set_num_threads(n);}
static inline F ss(F a,F b,F x){F t=CL((x-a)/(b-a),0.f,1.f);return t*t*(3-2*t);}
static inline F mix(F a,F b,F t){return a+(b-a)*t;}
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline uint32_t h2(int x,int y){return hsh((uint32_t)x*73856093u^(uint32_t)y*19349663u);}
/* smooth noise that depends only on the place, about -1..1 */
static inline F no(F x,F y){int i=(int)floorf(x),j=(int)floorf(y);F a=x-i,b=y-j,u=a*a*a*(a*(a*6-15)+10),v=b*b*b*(b*(b*6-15)+10);
#define GR(I,J,A,B) ({uint32_t h=h2(I,J);((h&1023)/512.f-1)*(A)+(((h>>10)&1023)/512.f-1)*(B);})
    return 1.7f*mix(mix(GR(i,j,a,b),GR(i+1,j,a-1,b),u),mix(GR(i,j+1,a,b-1),GR(i+1,j+1,a-1,b-1),u),v);}
static F fbm(F x,F y,int n,F g){F s=0,a=1,t=0;for(int k=0;k<n;k++){s+=a*no(x+k*31.7f,y-k*17.3f);t+=a;a*=g;F q=x*1.62f-y*1.21f;y=x*1.21f+y*1.62f;x=q;}return s/t;}
static F ridged(F x,F y,int n){F s=0,a=1,t=0,w=1;for(int k=0;k<n;k++){F v=1-fabsf(no(x+k*13.1f,y+k*7.7f))*1.5f;v=v<0?0:v;v*=v;s+=a*v*w;t+=a;w=CL(v*1.6f,0,1);a*=.5f;F q=x*1.6f-y*1.2f;y=x*1.2f+y*1.6f;x=q;}return s/t;}
/* ── the land before the rain.  N: n x (x0, z0, height, x1, z1, height, width): crests.  per row of z: M how high the land is, G its floor, V where the valley runs */
void raise_(F*h,int nx,int nz,F c,F x0,F z0,int n,const F*N,const F*M,const F*G,const F*V,F seed){
    F*s=calloc((size_t)nx*nz,4);const F p=5;
    for(int i=0;i<n;i++){const F*q=N+7*i;F r=q[6]*4.2f,ux=q[3]-q[0],uz=q[4]-q[1],l2=ux*ux+uz*uz+1e-6f;int a=CL((int)((fminf(q[0],q[3])-r-x0)/c),0,nx-1),b=CL((int)((fmaxf(q[0],q[3])+r-x0)/c)+1,0,nx-1),e=CL((int)((q[1]-r-z0)/c),0,nz-1),f=CL((int)((q[4]+r-z0)/c)+1,0,nz-1);
        for(int j=e;j<=f;j++)for(int k=a;k<=b;k++){F z=z0+j*c,x=x0+k*c;x+=.22f*q[6]*no(x*1.3f+seed,z*1.3f);z+=.22f*q[6]*no(x*1.3f,z*1.3f+seed);F u=CL(((x-q[0])*ux+(z-q[1])*uz)/l2,0,1),dx=x-q[0]-u*ux,dz=z-q[1]-u*uz,d=sqrtf(dx*dx+dz*dz)/q[6],v=mix(q[2],q[5],u)*(expf(-d)-.015f);if(v>0){v*=v;s[j*(size_t)nx+k]+=v*v*sqrtf(sqrtf(v));}}}
#pragma omp parallel for schedule(static)
    for(int j=0;j<nz;j++)for(int k=0;k<nx;k++){F x=x0+k*c,z=z0+j*c,d=fabsf(x-V[j]+.55f*fbm(x*.5f,z*.5f+seed,3,.6f));
        F wx=x+1.4f*fbm(x*.21f+seed,z*.21f,3,.5f),wz=z+1.4f*fbm(x*.21f+9,z*.21f+seed,3,.5f),R=ridged(wx*.13f+seed*.7f,wz*.13f,4),L=.5f+.5f*fbm(x*.09f-seed,z*.09f,2,.5f);
        F o=M[j]*(.12f+.97f*ss(1.6f,9.f,d))*(.35f+1.0f*R)*(.55f+.8f*L),nn=powf(s[j*(size_t)nx+k],1/(p-.5f));
        o=powf(powf(o,3)+powf(nn,3),1/3.f);F v=ss(0,1.1f+.5f*no(z*.31f,seed),d);
        F co=ss(45.f,38.f,fabsf(x)+2*no(x*.2f,z*.2f));o*=co;h[j*(size_t)nx+k]=G[j]-.2f*(1-co)+o*(.06f+.94f*v)+(.05f+.09f*o)*fbm(x*1.1f,z*1.1f+seed,6,.62f);}
    free(s);}
/* water fills every hollow until it finds a way out: afterwards every place has a way down to the sea (Barnes' flood) */
typedef struct{F h;int i;} Q;
static const int DX[8]={1,-1,0,0,1,1,-1,-1},DZ[8]={0,0,1,-1,1,-1,1,-1};
static void flood(F*h,int nx,int nz,F eps){
    size_t N=(size_t)nx*nz,m=0,cap=1<<16,qh=0,qt=0;Q*H=malloc(cap*sizeof(Q));uint8_t*in=calloc(N,1);int*q=malloc(N*sizeof(int));
#define PUSH(I,V) {if(m+1>=cap)H=realloc(H,(cap*=2)*sizeof(Q));size_t a=m++;while(a){size_t b=(a-1)/2;if(H[b].h<=(V))break;H[a]=H[b];a=b;}H[a]=(Q){V,I};}
    for(int j=0;j<nz;j++)for(int k=0;k<nx;k++)if(j==0||k==0||j==nz-1||k==nx-1||h[j*(size_t)nx+k]<=0){size_t i=j*(size_t)nx+k;in[i]=1;PUSH((int)i,h[i])}
    while(m||qh<qt){int i;if(qh<qt)i=q[qh++];else{i=H[0].i;Q e=H[--m];size_t a=0;for(;;){size_t b=2*a+1;if(b>=m)break;if(b+1<m&&H[b+1].h<H[b].h)b++;if(H[b].h>=e.h)break;H[a]=H[b];a=b;}H[a]=e;}
        int k=i%nx,j=i/nx;for(int d=0;d<8;d++){int a=k+DX[d],b=j+DZ[d];if(a<0||b<0||a>=nx||b>=nz)continue;size_t o=b*(size_t)nx+a;if(in[o])continue;in[o]=1;if(h[o]<=h[i]+eps){h[o]=h[i]+eps*(1+(h2(a,b)&7)*.1f);q[qt++]=(int)o;}else PUSH((int)o,h[o])}}
    free(H);free(in);free(q);}
/* rain: every cell drains to its lowest neighbour (hollows overflow), rivers dig by how much water they carry (Braun & Willett's way, stable for any step), slopes creep, and what is too steep slides down */
void erode(F*h,const F*up,int nx,int nz,F c,int steps,F K,F m,F creep,F steep){
    size_t N=(size_t)nx*nz;int*r=malloc(N*4),*st=malloc(N*4),*don=malloc(N*4),*at=malloc((N+1)*4);F*A=malloc(N*4),*g=malloc(N*4);uint8_t*dr=malloc(N);size_t n=0;
    for(int s=0;s<steps;s++){
        if(up)for(size_t i=0;i<N;i++)h[i]+=up[i]/steps;
        if(s%3==0){memcpy(g,h,N*4);flood(g,nx,nz,2e-5f);
            for(int j=0;j<nz;j++)for(int k=0;k<nx;k++){size_t i=j*(size_t)nx+k;r[i]=i;dr[i]=0;A[i]=c*c;if(j==0||k==0||j==nz-1||k==nx-1||h[i]<=0)continue;F b=0;for(int d=0;d<8;d++){size_t o=i+DX[d]+(long)DZ[d]*nx;F q=(g[i]-g[o])*(d<4?1.f:.70711f);if(q>b){b=q;r[i]=o;dr[i]=d>=4;}}}
            memset(at,0,(N+1)*4);for(size_t i=0;i<N;i++)if(r[i]!=i)at[r[i]+1]++;for(size_t i=0;i<N;i++)at[i+1]+=at[i];
            memcpy(st,at,N*4);for(size_t i=0;i<N;i++)if(r[i]!=i)don[st[r[i]]++]=i;
            n=0;for(size_t i=0;i<N;i++)if(r[i]==i)st[n++]=i;for(size_t a=0;a<n;a++){int i=st[a];for(int d=at[i];d<at[i+1];d++)st[n++]=don[d];}
            for(size_t a=n;a-->0;){int i=st[a];if(r[i]!=i)A[r[i]]+=A[i];}}
        for(size_t a=0;a<n;a++){int i=st[a];if(r[i]==i)continue;F d=dr[i]?c*1.41421f:c,b=h[r[i]];if(h[i]>b){F f=K/steps*powf(A[i],m)/d;h[i]=(h[i]+f*b)/(1+f);if(h[i]>b+steep*d)h[i]=mix(h[i],b+steep*d,.6f);}}
        memcpy(g,h,N*4);for(int j=1;j<nz-1;j++)for(int k=1;k<nx-1;k++){size_t i=j*(size_t)nx+k;h[i]=g[i]+creep*(g[i-1]+g[i+1]+g[i-nx]+g[i+nx]-4*g[i]);}
    }
    flood(h,nx,nz,1e-5f);free(r);free(st);free(don);free(at);free(A);free(g);free(dr);}
/* ── the land as a pile of maps, each twice as coarse as the one before: near ground is read from the finest, far ground from the coarsest, always a blend of two, so nothing pops */
typedef F v4 __attribute__((vector_size(16),aligned(4)));typedef union{struct{F h,gx,gz,o;};v4 v;} V4;                      /* height, how it slopes, and o: ridge (+) or hollow (-) */
typedef struct{int nx,lo,hi,mask;F c,x0,ic;V4*v;} Lv;     /* rows lo..hi exist; row j lies at z=j*c, kept at place j&mask */
#define PLACE F a=(x-L->x0)*L->ic,b=z*L->ic;a=a<0?0:a>L->nx-1.001f?L->nx-1.001f:a;b=b<L->lo?L->lo:b>L->hi-1.001f?L->hi-1.001f:b;int i=(int)a,j=(int)floorf(b),k0=L->mask<0?L->lo:0;F u=a-i,v=b-j;const V4*p=L->v+(size_t)((j-k0)&L->mask)*L->nx+i,*q=L->v+(size_t)((j+1-k0)&L->mask)*L->nx+i;
static inline v4 at_(const Lv*L,F x,F z){PLACE;return (p[0].v*(1-u)+p[1].v*u)*(1-v)+(q[0].v*(1-u)+q[1].v*u)*v;}
static inline V4 at(const Lv*L,F x,F z){V4 o;o.v=at_(L,x,z);return o;}
static inline F ath(const Lv*L,F x,F z){PLACE;return (p[0].h*(1-u)+p[1].h*u)*(1-v)+(q[0].h*(1-u)+q[1].h*u)*v;}
static inline V4 land(const Lv*L,int n,F x,F z,F lod){lod=CL(lod,0,n-1.001f);int a=(int)lod;F u=lod-a;V4 o;o.v=at_(L+a,x,z)*(1-u)+at_(L+a+1,x,z)*u;return o;}
/* heights -> slopes */
void slopes(const F*h,const F*o,int nx,int nz,F c,V4*v){
    for(int j=0;j<nz;j++)for(int k=0;k<nx;k++){size_t i=j*(size_t)nx+k;int a=k?k-1:0,b=k<nx-1?k+1:k,d=j?j-1:0,e=j<nz-1?j+1:j;v[i]=(V4){{h[i],(h[i-k+b]-h[i-k+a])/((b-a)*c),(h[e*(size_t)nx+k]-h[d*(size_t)nx+k])/((e-d)*c),o[i]}};}}
/* gullies: small water runs straight down the slope and leaves furrows across it, big ones first, small ones on their sides (after R. S. Johansen) */
static F gully(F x,F z,F gx,F gz,int oct,F*open){F sum=0,op=0,w=.36f;
    for(int k=0;k<oct;k++,w*=.5f){F s=sqrtf(gx*gx+gz*gz)+1e-5f,dx=-gz/s*TAU,dz=gx/s*TAU,px=(x+.5f*w*no(x/w*.31f,z/w*.31f))/w*.62f+k*5.3f,pz=(z+.5f*w*no(z/w*.31f,x/w*.31f+7))/w*.62f,C=0,S=0,W=1e-6f;int i=(int)floorf(px),j=(int)floorf(pz);px-=i;pz-=j;
        for(int b=-1;b<3;b++)for(int a=-1;a<3;a++){uint32_t q=h2(i+a+k*57,j+b);F vx=px-a-((q&1023)/1023.f)*.5f,vz=pz-b-(((q>>10)&1023)/1023.f)*.5f,d=vx*vx+vz*vz,e=expf(-d*2)-.0111f;if(e<=0)continue;F p=(vx*dx+vz*dz)*1.61f;C+=e*cosf(p);S+=e*sinf(p);W+=e;}
        C/=W;S/=W;F m=sqrtf(C*C+S*S);m=m<.8f?.8f:m;C/=m;S/=m;F st=ss(.10f,.75f,s),A=w*(k?.17f:.09f)*st*(.6f+.8f*no(x/w*.23f+9,z/w*.23f));sum+=A*(C-.35f);op+=st*C*(k==0?.5f:.33f);gx-=.45f*A*S*dx/w;gz-=.45f*A*S*dz/w;}
    *open=op;return sum;}
/* one tile of a fine map: rows j0..j0+n of cell size c, drawn from the coarse map B by a smooth curve, with gullies and rubble added */
void fine(const Lv*B,V4*out,int nx,F c,F x0,int j0,int n,int oct,F seed){
    int m=n+2,w=nx+2;F*h=malloc((size_t)m*w*4),*o=malloc((size_t)m*w*4);
#pragma omp parallel for schedule(dynamic,8)
    for(int j=0;j<m;j++){F z=(j0+j-1)*c,b=z/B->c;int q=(int)floorf(b);F v=b-q,wz[4]={((-.5f*v+1)*v-.5f)*v,(1.5f*v-2.5f)*v*v+1,((-1.5f*v+2)*v+.5f)*v,(.5f*v-.5f)*v*v};const V4*R[4];for(int e=0;e<4;e++){int r=CL(q+e-1,B->lo,B->hi-1);R[e]=B->v+(size_t)(r-B->lo)*B->nx;}
        for(int k=0;k<w;k++){F x=x0+(k-1)*c,a=CL((x-B->x0)/B->c,1.f,B->nx-3.f);int i=(int)a;F u=a-i,wx[4]={((-.5f*u+1)*u-.5f)*u,(1.5f*u-2.5f)*u*u+1,((-1.5f*u+2)*u+.5f)*u,(.5f*u-.5f)*u*u},H=0;for(int e=0;e<4;e++){const V4*p=R[e]+i-1;H+=wz[e]*(wx[0]*p[0].h+wx[1]*p[1].h+wx[2]*p[2].h+wx[3]*p[3].h);}
            V4 g=at(B,x,z);F op,s=sqrtf(g.gx*g.gx+g.gz*g.gz),y=H+(H>0?gully(x,z,g.gx,g.gz,oct,&op)*ss(0,.25f,H):(op=0));
            F r=.010f+.05f*ss(.2f,1.1f,s);y+=r*fbm(x*3.1f,z*3.1f+seed,oct+1,.52f)*ss(-.05f,.1f,H);h[j*w+k]=y;o[j*w+k]=g.o+op;}}
    for(int j=0;j<n;j++)for(int k=0;k<nx;k++){size_t i=(j+1)*(size_t)w+k+1;out[j*(size_t)nx+k]=(V4){{h[i],(h[i+1]-h[i-1])/(2*c),(h[i+w]-h[i-w])/(2*c),o[i]}};}
    free(h);free(o);}
/* how high the shadow stands over every place: walk away from the sun, carry the highest edge along and let it sink as steeply as the sun stands.
   s starts as the height of the land.  works for mist too: a point of air is in the shade if it is lower than s */
void shadow(F*s,int nx,int nz,F c,F sx,F sz,F tn){
    F ax=fabsf(sx),az=fabsf(sz),wz=ss(.42f,.58f,az/(ax+az+1e-6f));size_t N=(size_t)nx*nz;F*a=NULL;
    if(wz>0&&wz<1){a=malloc(N*4);memcpy(a,s,N*4);}
    if(wz>0){F*q=s;int st=sz>0?-1:1;F dx=sx/az,dn=c*sqrtf(1+dx*dx)*tn;for(int j=sz>0?nz-2:1;j>=0&&j<nz;j+=st){F*r=q+(size_t)j*nx,*u=q+(size_t)(j-st)*nx;for(int k=0;k<nx;k++){F p=CL(k+dx,0,nx-1.001f);int i=(int)p;F v=u[i]+(u[i+1]-u[i])*(p-i)-dn;if(v>r[k])r[k]=v;}}}
    if(wz<1){F*q=wz>0?a:s;int st=sx>0?-1:1;F dz=sz/ax,dn=c*sqrtf(1+dz*dz)*tn;for(int k=sx>0?nx-2:1;k>=0&&k<nx;k+=st)for(int j=0;j<nz;j++){F p=CL(j+dz,0,nz-1.001f);int i=(int)p;F A=q[(size_t)i*nx+k-st],B=q[(size_t)(i+1)*nx+k-st],v=A+(B-A)*(p-i)-dn;if(v>q[(size_t)j*nx+k])q[(size_t)j*nx+k]=v;}}
    if(a){for(size_t i=0;i<N;i++)s[i]=mix(a[i],s[i],wz);free(a);}}
/* light that comes from the notes: short pieces of line on the crests, n x (x0, y0, z0, x1, y1, z1, reach, core, r0, g0, b0, r1, g1, b1), and how it falls on the land around.  o: nx x nz x 4, the last one is light in the air */
void lamps(F*o,int nx,int nz,F c,F x0,int j0,const Lv*L,int n,const F*P){
    memset(o,0,(size_t)nx*nz*16);
    for(int i=0;i<n;i++){const F*p=P+14*i;F R=p[6]*4,vx=p[3]-p[0],vz=p[5]-p[2],l2=vx*vx+vz*vz+1e-7f;int a=CL((int)((fminf(p[0],p[3])-R-x0)/c),0,nx-1),b=CL((int)((fmaxf(p[0],p[3])+R-x0)/c)+1,0,nx-1),d=CL((int)((p[2]-R)/c)-j0,0,nz-1),e=CL((int)((p[5]+R)/c)+1-j0,0,nz-1);
        for(int j=d;j<=e;j++)for(int k=a;k<=b;k++){F x=x0+k*c,z=(j+j0)*c,u=((x-p[0])*vx+(z-p[2])*vz)/l2;if((u<0&&p[7]<0)||u>1){if(p[7]<0)continue;}u=CL(u,0,1);F dx=mix(p[0],p[3],u)-x,dz=mix(p[2],p[5],u)-z,r2=(dx*dx+dz*dz)/(R*R);if(r2>=1)continue;V4 g=at(L,x,z);F dy=mix(p[1],p[4],u)-(g.h>0?g.h:0),q=dx*dx+dy*dy+dz*dz,l=(dy-g.gx*dx-g.gz*dz)/sqrtf((q+1e-6f)*(1+g.gx*g.gx+g.gz*g.gz));l=l<0?0:l;
            F w=(1-r2)*(1-r2),s=p[6]*p[6],v=w*s/(q+s*.35f)*(.10f+l),core=fabsf(p[7])*expf(-(dx*dx+dz*dz)/(.0011f+.03f*s));F*t=o+4*(j*(size_t)nx+k);for(int m=0;m<3;m++)t[m]+=(v+core)*mix(p[8+m],p[11+m],u);t[3]+=w*s/(q+s);}}}
/* ── one picture */
typedef struct{F cx,cy,cz,yaw,roll,f,hor,far_,tan_,wind;            /* where we are, how we look, lens (pixels), how far above the middle the horizon stands (pixels), the sun's steepness, the wind's place */
    F sd[3],sun[3],zen[3],hz[3],hg[3],amb[3],beta[3];                /* towards the sun, its light, the sky: overhead, horizon away from the sun, horizon under it; light in the shade; how fast each colour is lost in the air */
    F mist,misth,snow,tree,cloud,lx0,lc,over,flat;                  /* mist, how high it reaches, snow line, tree line, clouds, stars, corner and grain of the lamp map, how much finer we draw than we show, across and down */
    int lnx,lnz,lj0,s1nx,s1nz,s1j0,s2nx,s2nz,s2j0;F s1x0,s1c,s2x0,s2c;int nl,nr;F ring[8][4];}Pic;
typedef struct{const Pic*p;const Lv*L;const F*lm,*s1,*s2;const F*tex[9];}Ctx;
enum{TN=256};
/* rubble: a small tile that repeats, with its own coarser copies.  4 numbers: slope x, slope z, blotches, grain */
void rubble(F*o,F seed){F*h=malloc(TN*TN*4),*g=malloc(TN*TN*4);
#pragma omp parallel for schedule(static)
    for(int j=0;j<TN;j++)for(int k=0;k<TN;k++){F s=0,b=0,a=1,A=0;for(int q=2;q<8;q++){int P_=1<<q;F x=k*(F)P_/TN,z=j*(F)P_/TN;int i=(int)x,l=(int)z;F u=x-i,v=z-l,uu=u*u*(3-2*u),vv=v*v*(3-2*v);
#define RN(I,J) ((h2(((I)&(P_-1))+q*911,((J)&(P_-1))+q*77)&65535)/32768.f-1)
            F n=mix(mix(RN(i,l),RN(i+1,l),uu),mix(RN(i,l+1),RN(i+1,l+1),uu),vv);if(q<5)b+=n*(5-q)*.4f;if(q>3){s+=a*((q&1)?n:.55f-fabsf(n)*1.7f);A+=a;a*=.80f;}}h[j*TN+k]=s/A*1.7f;g[j*TN+k]=b;}
    for(int j=0;j<TN;j++)for(int k=0;k<TN;k++){F*q=o+4*(j*TN+k);q[0]=(h[j*TN+((k+1)&(TN-1))]-h[j*TN+((k-1)&(TN-1))])*6;q[1]=(h[((j+1)&(TN-1))*TN+k]-h[((j-1)&(TN-1))*TN+k])*6;q[2]=g[j*TN+k];q[3]=h[j*TN+k];}
    F*a=o;for(int n=TN/2;n>=2;n/=2){F*b=a+(size_t)4*n*n*4;for(int j=0;j<n;j++)for(int k=0;k<n;k++)for(int c=0;c<4;c++)b[4*(j*n+k)+c]=.25f*(a[4*(2*j*2*n+2*k)+c]+a[4*(2*j*2*n+2*k+1)+c]+a[4*((2*j+1)*2*n+2*k)+c]+a[4*((2*j+1)*2*n+2*k+1)+c]);a=b;}
    free(h);free(g);}
static inline v4 tex1(const F*T,int n,F x,F z){x=x*n-.5f;z=z*n-.5f;int i=(int)floorf(x),j=(int)floorf(z);F u=x-i,v=z-j;int a=i&(n-1),b=(i+1)&(n-1),c=(j&(n-1))*n,d=((j+1)&(n-1))*n;const v4*q=(const v4*)T;return (q[c+a]*(1-u)+q[c+b]*u)*(1-v)+(q[d+a]*(1-u)+q[d+b]*u)*v;}
/* rubble at a place, seen so coarse that one pixel covers `foot` */
static inline F fl2(F x){union{F f;uint32_t i;}v={x};F y=v.i*1.1920929e-7f;v.i=(v.i&0x007fffff)|0x3f000000;return y-124.22551f-1.49803027f*v.f-1.72588f/(.35208873f+v.f);}
static inline void rub(const Ctx*C,F x,F z,F size,F foot,F*o){F l=fl2(foot/size*TN+1e-6f);if(l>6){o[0]=o[1]=o[2]=o[3]=0;return;}if(l<0)l=0;int a=(int)l;F u=l-a;x/=size;z/=size;v4 s=tex1(C->tex[a],TN>>a,x,z)*(1-u);if(a<6)s+=tex1(C->tex[a+1],TN>>(a+1),x,z)*u;*(v4*)o=s;}
static inline F bil(const F*S,int nx,int nz,F a,F b){a=CL(a,0,nx-1.001f);b=CL(b,0,nz-1.001f);int i=(int)a,j=(int)b;F u=a-i,v=b-j;const F*p=S+(size_t)j*nx+i;return (p[0]*(1-u)+p[1]*u)*(1-v)+(p[nx]*(1-u)+p[nx+1]*u)*v;}
/* how much sun reaches a point: 1 out of the shade, 0 inside */
static inline F lit(const Ctx*C,F x,F y,F z,F w){const Pic*p=C->p;F b=z/p->s1c-p->s1j0,a=(x-p->s1x0)/p->s1c,k=ss(p->s1nz-2.f,p->s1nz-60.f,b)*ss(1,20,a)*ss(p->s1nx-2.f,p->s1nx-21.f,a),s=0;
    if(k>0)s+=k*ss(-w,w,y-bil(C->s1,p->s1nx,p->s1nz,a,b)+w*.5f);if(k<1)s+=(1-k)*ss(-w-.1f,w+.1f,y-bil(C->s2,p->s2nx,p->s2nz,(x-p->s2x0)/p->s2c,z/p->s2c-p->s2j0)+w*.5f+.05f);return s;}
static inline void lamp(const Ctx*C,F x,F z,F*o){const Pic*p=C->p;F a=(x-p->lx0)/p->lc,b=z/p->lc-p->lj0;o[0]=o[1]=o[2]=o[3]=0;if(!p->nl||a<0||b<0||a>=p->lnx-1||b>=p->lnz-1)return;int i=(int)a,j=(int)b;F u=a-i,v=b-j;const F*q=C->lm+4*(j*(size_t)p->lnx+i),*r=q+4*p->lnx;for(int k=0;k<4;k++)o[k]=(q[k]*(1-u)+q[k+4]*u)*(1-v)+(r[k]*(1-u)+r[k+4]*u)*v;}
static void sky(const Pic*p,F dx,F dy,F dz,int clouds,F*o){F l=1/sqrtf(dx*dx+dy*dy+dz*dz);dx*=l;dy*=l;dz*=l;F e=dy<0?0:dy,hl=1/sqrtf(dx*dx+dz*dz+1e-9f),sl=1/sqrtf(p->sd[0]*p->sd[0]+p->sd[2]*p->sd[2]+1e-9f),ca=(dx*p->sd[0]+dz*p->sd[2])*hl*sl,m=.5f+.5f*ca;m*=m;m*=m*sqrtf(m);
    F k=expf(-e*3.4f),mu=dx*p->sd[0]+dy*p->sd[1]+dz*p->sd[2];mu=mu<0?0:mu;F m2=mu*mu,m8=m2*m2*m2*m2,m64=powf(mu,90),m9=powf(mu,900),hb=expf(-e*13)*m*.45f,low=clouds?.30f*expf(-e*14)*(.10f+.5f*m2*m2+1.2f*powf(mu,24)):0;
    F kg=m*expf(-e*6.f);for(int c=0;c<3;c++)o[c]=mix(mix(p->zen[c],p->hz[c],k),p->hg[c],kg)+hb*.5f*p->hg[c]+p->sun[c]*(low+.035f*m8+.12f*m64+.55f*m9);
    if(clouds&&dy>0){F q=1/(dy+.09f),x=dx*q*1.0f+p->cx*.004f+p->wind*.011f,z=dz*q*1.0f+p->cz*.012f;F a=x*.86f+z*.5f,b=-x*.5f+z*.86f,w=fbm(a*.5f,b*.5f,2,.5f);F n=fbm(a*.42f+w*.5f+3.1f,b*1.35f+w*.9f,6,.56f),n2=fbm(a*.21f-4,b*.33f,3,.5f);F d=ss(-.08f,.62f,n+.55f*n2+p->cloud-.35f)*ss(0,.10f,dy);
        F g=.35f+.9f*m*m+1.6f*m8+3*m64;for(int c=0;c<3;c++){F lc=mix(p->hz[c],p->hg[c],.35f+.5f*m)*.55f+p->sun[c]*g*.24f+p->hg[c]*.35f*m;o[c]=mix(o[c],lc,d*.62f);}}}
typedef struct{v4 r3,L,T,A;}Slow;                  /* blotches; (lamps,) sun; air lets through, steepness; air's own light, layers of the rock */
/* what the ground at (x,z) looks like, lit */
static inline void ground(const Ctx*C,F x,F z,F y,V4 v,F foot,const Slow*q,int quick,F*o){const Pic*p=C->p;F r1[4],r2[4]={0,0,0,0};rub(C,x+.13f*z,z,1.7f,foot,r1);if(!quick)rub(C,x*.8f-z*.6f,x*.6f+z*.8f,.41f,foot,r2);const F*r3=(const F*)&q->r3,*L=(const F*)&q->L;F lm[4];lamp(C,x,z,lm);
    F s=sqrtf(v.gx*v.gx+v.gz*v.gz),blot=r3[2]*.6f+r1[2]*.4f;
    F sb=q->T[3],bite=.9f*r2[3]+.7f*r1[3],sn=ss(-.12f,.12f,y-p->snow+.16f*r3[2]-.30f*v.o+.05f*bite)*ss(1.05f,.84f,.55f*sb+.45f*s+.30f*v.o+.09f*bite-.20f*(y-p->snow-.5f));
    F fo=ss(.16f,-.10f,y-p->tree+.20f*blot+.10f*v.o)*ss(1.05f,.75f,s)*(1-.85f*sn),me=ss(.18f,.05f,s+.1f*blot)*(1-sn);fo*=1-.75f*me*ss(.0f,.5f,r3[2]+.2f);
    /* snow is smooth, rock is rough, a forest is rougher still */
    F ro=mix(mix(.34f,.50f,fo),.055f,sn),nx=-v.gx-ro*(r1[0]+.8f*r2[0]),nz=-v.gz-ro*(r1[1]+.8f*r2[1]),nl=1/sqrtf(1+nx*nx+nz*nz);nx*=nl;nz*=nl;F ny=nl;
    F lay=q->A[3],t=.80f+.6f*r1[3]+.5f*r2[3]+.35f*r3[3],A[3];t=t<.25f?.25f:t;
    static const F R0[3]={.066f,.061f,.060f},R1[3]={.125f,.108f,.090f},FO[3]={.0105f,.0175f,.0115f},ME[3]={.060f,.054f,.024f},SN[3]={.80f,.845f,.90f};
    F gr=.55f+.5f*r2[3]+.35f*r1[3];gr=gr<.15f?.15f:gr;for(int c=0;c<3;c++){F a=mix(R0[c],R1[c],.35f+.3f*lay)*t;a=mix(a,ME[c]*t,me);a=mix(a,FO[c]*gr*1.5f,fo);A[c]=mix(a,SN[c]*(.93f+.05f*r1[3]),sn);}
    F ao=1+.60f*v.o;ao=CL(ao,.30f,1.2f)*mix(CL(.95f+.8f*r2[3]+.5f*r1[3],.25f,1.6f),1.f,sn*.85f);ao*=1-.25f*ss(.3f,1.2f,s);
    F d=nx*p->sd[0]+ny*p->sd[1]+nz*p->sd[2],wr=.12f*sn;d=(d+wr)/(1+wr);d=d<0?0:d;d*=L[3];
    /* the glow under the sun also lights the slopes that look towards it */
    F hl=1/sqrtf(p->sd[0]*p->sd[0]+p->sd[2]*p->sd[2]+1e-9f),g=.5f+.5f*(nx*p->sd[0]+nz*p->sd[2])*hl;g=g*g*ao*.55f;F up=(.45f+.35f*ny+.30f*(nz*.3f-nx*.95f*(p->sd[0]>0?1:-1)))*ao;
    for(int c=0;c<3;c++)o[c]=A[c]*(p->sun[c]*d+p->amb[c]*up+p->hg[c]*g)+(A[c]*1.15f+.025f)*lm[c];}
/* what changes slowly from place to place, so every fourth row is enough: the air between us and a point (T: how much light it lets through, A: its own light), wide blotches, lamps.
   mist lies low and is thickest in the hollows; where the shade of the mountains crosses our way the air stays dark, and beams stand between */
static void slow(const Ctx*C,F x,F y,F z,F t,F tx,const F*hzc,Slow*s){const Pic*p=C->p;F foot=t/p->f;rub(C,x*.6f+z*.8f,z*.6f-x*.8f,9.3f,foot,(F*)&s->r3);V4 vb=at(C->L+3,x,z);F LM[4];lamp(C,x,z,LM);s->L=*(v4*)LM;
    F dy=y-p->cy,L=t*sqrtf(1+tx*tx+(dy/t)*(dy/t)),H=1.1f,e0=expf(-p->cy/H),e1=expf(-(y>0?y:0)/H),dd=(p->cy-y)/H,hzq=fabsf(dd)>.02f?(e1-e0)/dd:.5f*(e0+e1),dep=L*(.45f+.75f*hzq);
    F vis=0,wt=0;if(p->sun[0]>1e-4f){static const F q[6]={.10f,.26f,.44f,.62f,.80f,.95f};for(int i=0;i<6;i++){F a=q[i],yy=p->cy+dy*a,w=expf(-(yy>0?yy:0)*.7f);vis+=w*lit(C,p->cx+(x-p->cx)*a,yy,p->cz+(z-p->cz)*a,.22f);wt+=w;}vis/=wt;}
    F sx=(x-p->cx)/L,sz=(z-p->cz)/L,mu=sx*p->sd[0]+dy/L*p->sd[1]+sz*p->sd[2];mu=mu<0?0:mu;F ph=.10f+.5f*mu*mu*mu*mu+1.2f*powf(mu,24);
    F fr=ss(3,45,t),sl_=.3f*p->sun[0]+.59f*p->sun[1]+.11f*p->sun[2];for(int c=0;c<3;c++){F T=expf(-dep*p->beta[c]);s->T[c]=T;s->A[c]=(1-T)*(mix(p->amb[c]*.8f,hzc[c],fr)+p->sun[c]*vis*ph*(.12f+.18f*fr));}
    if(p->mist>0){F Hm=p->misth,b=(p->cy-y),e=expf(-(y>0?y:0)/Hm)-expf(-p->cy/Hm);F in=CL((p->cy-3*Hm)/(b>.01f?b:.01f),0,1),far_=t*t/(p->cy*p->f)*4+.05f,ro=0,ww=1e-5f;
        for(int i=0;i<4;i++){static const F q[4]={.30f,.60f,.85f,1};F a=mix(in,1,q[i]),w=expf(-CL(p->cy+dy*a,0,9)/Hm*.8f),X=p->cx+(x-p->cx)*a,Z=p->cz+(z-p->cz)*a,r[4];if(i&1)rub(C,X*.7f+p->wind*.05f,Z,13.f,far_,r);else rub(C,X*.6f+Z*.8f+p->wind*.08f,Z*.6f-X*.8f,5.3f,far_,r);ro+=w*r[2]*1.1f;ww+=w;}
        ro=.62f+.85f*ro/ww;ro=ro<.03f?.03f:ro;F tau=p->mist*ro*Hm*e*L/(fabsf(b)+.03f)*(1-.75f*fr),T=expf(-tau),li=p->sun[0]>1e-4f?lit(C,x,y+Hm*.7f,z,.12f):0,wave=1;
        /* a deep drum: a ring of light runs outward through the mist */
        for(int i=0;i<p->nr;i++){const F*g=p->ring[i];F d=(sqrtf((x-g[0])*(x-g[0])+(z-g[1])*(z-g[1]))-g[2])/(.22f+.10f*g[2]);if(fabsf(d)<3)wave+=g[3]*expf(-d*d);}
        for(int c=0;c<3;c++){F m=mix(p->amb[c]*.95f,hzc[c],.12f+.4f*fr)+(.55f*p->sun[c]+.45f*sl_)*li*(.17f+ph*.6f)+LM[c]*.10f;s->A[c]+=s->T[c]*(1-T)*m*wave;s->T[c]*=T;}}
    F sb=sqrtf(vb.gx*vb.gx+vb.gz*vb.gz);s->T[3]=sb;s->L[3]=p->sun[0]>1e-4f?lit(C,x,y,z,.035f):0;
    F r4[4];rub(C,y*.45f+.05f*x+.03f*s->r3[2],x*.021f+z*.013f,.9f,foot*5,r4);s->A[3]=CL(.5f+.9f*r4[3],0,1);}
/* when it is played hard, the wind takes snow off the summits: n x (x, y, z of the crest, length, width, strength, age, where in the noise).  D: how far away the land is */
static void plumes(const Ctx*C,F*B,const F*D,int Wb,int Hb,F fb,F fy,F hb,int n,const F*P){const Pic*p=C->p;F cy=cosf(p->yaw),sy=sinf(p->yaw);
    for(int e=0;e<n;e++){const F*q=P+8*e;F a[2][3];for(int k=0;k<2;k++){F rx=q[0]+k*q[3]*.86f-p->cx,ry=q[1]+k*q[3]*.26f,rz=q[2]-k*q[3]*.10f-p->cz,t=rx*sy+rz*cy;if(t<1)t=1;a[k][0]=(rx*cy-rz*sy)/t*fb+Wb*.5f-.5f;a[k][1]=hb+fy*(p->cy-ry)/t-.5f;a[k][2]=t;}
        F vx=a[1][0]-a[0][0],vy=a[1][1]-a[0][1],l2=vx*vx+vy*vy+1,l=sqrtf(l2),R=q[4]*fb/a[0][2]*1.9f,sun=p->sun[0]>1e-4f?lit(C,q[0]+.1f,q[1]+.12f,q[2],.15f):0,dx=q[0]-p->cx,dy=q[1]-p->cy,dz=q[2]-p->cz,mu=(dx*p->sd[0]+dy*p->sd[1]+dz*p->sd[2])/sqrtf(dx*dx+dy*dy+dz*dz),c0[3];mu=mu<0?0:mu;for(int c=0;c<3;c++)c0[c]=p->amb[c]*1.25f+(.6f*p->sun[c]+.4f*(.3f*p->sun[0]+.59f*p->sun[1]+.11f*p->sun[2]))*sun*(.42f+.6f*mu*mu*mu);
        int x0=CL((int)(fminf(a[0][0],a[1][0])-R),0,Wb),x1=CL((int)(fmaxf(a[0][0],a[1][0])+R)+1,0,Wb),y0=CL((int)(fminf(a[0][1],a[1][1])-R),0,Hb),y1=CL((int)(fmaxf(a[0][1],a[1][1])+R)+1,0,Hb);F front=1.15f*(1-expf(-q[6]*1.9f));
        for(int i=x0;i<x1;i++)for(int r=y0;r<y1;r++){F X=i-a[0][0],Y=r-a[0][1],s=(X*vx+Y*vy)/l2;if(s<=0||s>=1)continue;F w=q[4]*(.10f+.9f*s)*fb/a[0][2],h=(X*vy-Y*vx)/l/w+.35f*s;if(fabsf(h)>1.7f)continue;F d=ss(-.12f,.10f,D[(size_t)i*Hb+r]-mix(a[0][2],a[1][2],s));if(d<=0)continue;
            F f=ss(0,.05f,s)*expf(-2.1f*s)*ss(1,.55f,s)*ss(front,front-.35f,s)*expf(-h*h*1.6f),g[4];rub(C,s*q[3]*.55f-q[6]*.42f+q[7],h*(.10f+.9f*s)*q[4]*1.3f+q[7]*.37f,1.5f,.004f,g);F m=.62f+.8f*g[2]+.9f*g[3];if(m<=0)continue;F al=1-expf(-q[5]*f*m*3.6f);al*=d;F*o=B+3*((size_t)i*Hb+r);for(int c=0;c<3;c++)o[c]=mix(o[c],c0[c],al);}}}
void fly(F*out,int W,int H,const Pic*p,const Lv*L,int nlv,const F*lm,const F*s1,const F*s2,const F*tx_,int npl,const F*pl){
    Ctx C={p,L,lm,s1,s2};{const F*t=tx_;for(int a=0,n=TN;a<9;a++,n/=2){C.tex[a]=t;t+=(size_t)4*n*n;}}
    F S=p->over,Sy=p->flat,cr=cosf(p->roll),sr=sinf(p->roll);int Wb=(int)((W*cr+H*fabsf(sr))*S)+8,Hb=(int)((H*cr+W*fabsf(sr))*Sy)+8;F fb=p->f*S,fy=p->f*Sy,hb=Hb*.5f-p->hor*Sy,cy=cosf(p->yaw),sy=sinf(p->yaw);
    F*B=malloc((size_t)Wb*Hb*12),*D=malloc((size_t)Wb*Hb*4);int sw=Wb/6+3,sh=Hb/6+3;F*K=malloc((size_t)sw*sh*12);F near_=.9f;int sk=p->f>900?5:3;const F K0=.0025f/.015f;
#pragma omp parallel for schedule(dynamic,4)
    for(int j=0;j<sh;j++)for(int i=0;i<sw;i++){F tx=((i*6+3)-Wb*.5f)/fb,dy=(hb-(j*6+3))/fy;sky(p,sy+tx*cy,dy,cy-tx*sy,1,K+3*(j*sw+i));}
#pragma omp parallel
    {F*Y=malloc(Hb*4+4096);
#pragma omp for schedule(dynamic,16)
    for(int i=0;i<Wb;i++){F tx=(i+.5f-Wb*.5f)/fb,dx=sy+tx*cy,dz=cy-tx*sy;F*o=B+(size_t)3*i*Hb,*T=D+(size_t)i*Hb;int top=Hb,ny=0,up=0;F yt=Hb;for(int r=0;r<Hb;r++)T[r]=0;
        /* walk away from us along one column; every place that stands higher in the picture than all before it can be seen */
        F t0=near_,h0=land(L,nlv,p->cx+dx*t0,p->cz+dz*t0,log2f(t0*K0)).h;h0=h0<0?0:h0;F ct=0;F t=t0;
        while(t<p->far_&&top>0){F st=t*.0026f;st=st<.011f?.011f:st;F t1=t+st;F lod=fl2(t1*K0);V4 dummy;F h1;{F lo=CL(lod,0,nlv-1.001f);int a=(int)lo;F u=lo-a,X=p->cx+dx*t1,Z=p->cz+dz*t1;h1=ath(L+a,X,Z);h1+=(ath(L+a+1,X,Z)-h1)*u;}h1=h1<0?0:h1;
            F y1=hb+fy*(p->cy-h1)/t1;int r1=(int)ceilf(y1-.5f);if(r1<0)r1=0;
            if(y1<yt){yt=y1;up=1;}else if(up){up=0;if(yt>1&&ny<Hb)Y[ny++]=yt;}
            if(r1<top){F dh=(h1-h0)/st;for(int r=top-1;r>=r1;r--){F sl=(r+.5f-hb)/fy,q=(p->cy-h0+dh*t)/(sl+dh);if(!(q>t))q=t;if(q>t1)q=t1;T[r]=q;}top=r1;}
            t=t1;h0=h1;}
        if(up&&yt>1&&ny<Hb)Y[ny++]=yt;
        for(int r=top-1;r>=0;r--){F sl=(r+.5f-hb)/fy;if(sl<=1e-5f)break;T[r]=p->cy/sl;}   /* beyond the last mountain: the open sea */
        int ks=0,ke=-1,fresh=-1;Slow Q0,Q1;F hc[3];sky(p,dx,.012f,dz,0,hc);
        for(int r=0;r<Hb;r++,o+=3){F sl=(r+.5f-hb)/fy;
            F a=(i-2.5f)/6,b=(r-2.5f)/6;a=CL(a,0,sw-1.01f);b=CL(b,0,sh-1.01f);
            if(T[r]<=0){int e=(int)a,g=(int)b;F u=a-e,v=b-g;const F*q=K+3*(g*sw+e),*w=q+3*sw;for(int c=0;c<3;c++)o[c]=(q[c]*(1-u)+q[c+3]*u)*(1-v)+(w[c]*(1-u)+w[c+3]*u)*v;
                F fw=p->sd[0]*sy+p->sd[2]*cy;if(p->sun[0]>1e-4f&&fw>.05f){F u=tx-(p->sd[0]*cy-p->sd[2]*sy)/fw,v=sl+p->sd[1]/fw,k=ss(.0170f,.0125f,sqrtf(u*u+v*v));/* round on the picture, wherever it stands */for(int c=0;c<3;c++)o[c]+=p->sun[c]*12*k;}continue;}
            F tt=T[r],x=p->cx+dx*tt,z=p->cz+dz*tt,y=p->cy-sl*tt,lod=fl2(tt*K0),foot=tt/p->f,gz=foot/(fabsf(sl)+.05f),d1=r?fabsf(T[r-1]-tt):1e9f,d2=r<Hb-1?fabsf(T[r+1]-tt):1e9f,gt=CL(fminf(d1,d2),foot,foot*16),ft=sqrtf(foot*gt),l2=fl2(ft*1.2f/.015f);V4 v=land(L,nlv,x,z,l2>lod?l2:lod);F hh=v.h;
            F wa=tt>p->far_?1:ss(.002f,-.006f,ath(L+(int)CL(lod,0,nlv-1.f),x,z));
            if(r>=ke){ks=r;ke=r;while((ke==r||ke%sk)&&ke<Hb-1&&fabsf(T[ke+1]-T[ke])<.05f*T[ke]&&(ke==r||fabsf(T[ke+1]-tt)<.09f*tt))ke++;
                if(!(fresh==r)){slow(&C,x,y,z,tt,tx,hc,&Q0);}else Q0=Q1;
                if(ke>r){F t2=T[ke],s2=(ke+.5f-hb)/fy;slow(&C,p->cx+dx*t2,p->cy-s2*t2,p->cz+dz*t2,t2,tx,hc,&Q1);fresh=ke;}else{Q1=Q0;fresh=-1;ke=r+1;}}
            Slow Q;{F u=ke>ks?(F)(r-ks)/(ke-ks):0,w=1-u;Q.r3=Q0.r3*w+Q1.r3*u;Q.L=Q0.L*w+Q1.L*u;Q.T=Q0.T*w+Q1.T*u;Q.A=Q0.A*w+Q1.A*u;}
            if(wa<1)ground(&C,x,z,y,v,ft,&Q,0,o);else o[0]=o[1]=o[2]=0;
            if(wa>0){ /* still water: the sky and the mountains again, upside down, a little broken by the wind */
                F q1[4],q2[4];rub(&C,x+p->wind*.02f,z+p->wind*.013f,1.1f,gz,q1);rub(&C,x*.8f-p->wind*.03f,z*.8f,3.7f,gz,q2);F rip=.018f,su=sl+rip*(q1[1]*1.1f+q2[1])+.004f;su=su<.004f?.004f:su;F ex=dx+rip*.6f*(q1[0]+q2[0]),R[3];
                F s0=.02f*tt+.02f,u=0,yy=0;int hit=0;F px=x,pz=z,ph=0;for(int k=0;k<44;k++){F un=u+s0;F X=x+ex*un,Z=z+dz*un,hq=land(L,nlv,X,Z,l2+1.2f).h;if(hq>un*su){hit=1;F g1=hq-un*su,g0=u*su-ph,w=g0/(g0+g1+1e-6f);if(!(w>0))w=0;u=u+(un-u)*w;break;}ph=hq;u=un;s0*=1.095f;if(un*su>4.5f)break;}
                if(hit){F X=x+ex*u,Z=z+dz*u;V4 vv=land(L,nlv,X,Z,l2+1.2f);Slow W_;slow(&C,X,vv.h,Z,tt+u,tx,hc,&W_);ground(&C,X,Z,vv.h,vv,ft*2.2f,&W_,1,R);for(int c=0;c<3;c++)R[c]=R[c]*W_.T[c]+W_.A[c];}
                else sky(p,ex,su,dz,1,R);
                F co=sl/sqrtf(1+tx*tx+sl*sl),fr=.03f+.97f*powf(1-CL(co,0,1),3.2f);for(int c=0;c<3;c++){static const F D[3]={.010f,.030f,.040f};R[c]=R[c]*fr+D[c]*p->amb[c]*.8f;o[c]=mix(o[c],R[c],wa);}}
            for(int c=0;c<3;c++)o[c]=o[c]*Q.T[c]+Q.A[c];
        }
        /* the edge of a mountain covers only part of its last pixel */
        o=B+(size_t)3*i*Hb;for(int e=0;e<ny;e++){int k=(int)Y[e];if(k<1||k>Hb-2)continue;F v=k+1-Y[e];for(int c=0;c<3;c++)o[3*k+c]=o[3*k+3+c]*v+o[3*k-3+c]*(1-v);}}
    free(Y);}
    if(npl){for(size_t i=0;i<(size_t)Wb*Hb;i++)if(D[i]<=0)D[i]=1e9f;plumes(&C,B,D,Wb,Hb,fb,fy,hb,npl,pl);}
    /* turn it level, or a little on its side, and share the fine picture out between the pixels */
#pragma omp parallel for schedule(static) collapse(2)
    for(int by=0;by<(H+31)/32;by++)for(int bx=0;bx<(W+31)/32;bx++)for(int y=by*32;y<H&&y<by*32+32;y++)for(int x=bx*32;x<W&&x<bx*32+32;x++){F a=x+.5f-W*.5f,b=y+.5f-H*.5f,u=(a*cr+b*sr)*S+Wb*.5f-.5f,v=(-a*sr+b*cr)*Sy+Hb*.5f-.5f;int i=(int)floorf(u),j=(int)floorf(v);u-=i;v-=j;i=CL(i,1,Wb-3);j=CL(j,1,Hb-3);
        F wx[4],wy[4];for(int k=0;k<4;k++){F d=fabsf(k-1-u),e=fabsf(k-1-v);
#define SOFT(d) ((d)<1?((7*(d)-12)*(d)*(d)+16/3.f)/6:(((-7/3.f*(d)+12)*(d)-20)*(d)+32/3.f)/6)
            wx[k]=SOFT(d);wy[k]=SOFT(e);}
        F s[3]={0,0,0};
        for(int k=0;k<4;k++){const F*q=B+3*((size_t)(i+k-1)*Hb+j-1);for(int c=0;c<3;c++)s[c]+=wx[k]*(wy[0]*q[c]+wy[1]*q[c+3]+wy[2]*q[c+6]+wy[3]*q[c+9]);}F*o=out+3*((size_t)y*W+x);for(int c=0;c<3;c++)o[c]=s[c]>0?s[c]:0;}
    free(B);free(D);free(K);}
