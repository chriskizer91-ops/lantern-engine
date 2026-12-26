/* ten thousand birds, the sky they fly in and the lake that shows both again */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
#define LR(a,b,t) ((a)+((b)-(a))*(t))
#define SS(a,b,x) ({float t_=CL(((x)-(a))/((b)-(a)),0.f,1.f);t_*t_*(3-2*t_);})
void threads(int n){omp_set_num_threads(n);}
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline float fade_(float t){return t*t*t*(t*(t*6-15)+10);}
static inline float gr(uint32_t h,float a,float b,float c){h&=15;float u=h<8?a:b,v=h<4?b:(h==12||h==14)?a:c;return ((h&1)?-u:u)+((h&2)?-v:v);}
/* soft noise, about -1..1.  m: after how many steps it repeats (0 never) */
static inline float noise2(float x,float y,float z,int m,int my){int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);x-=i;y-=j;z-=k;float u=fade_(x),v=fade_(y),w=fade_(z);int i1=i+1,j1=j+1;if(m){i=((i%m)+m)%m;j=((j%my)+my)%my;i1=((i1%m)+m)%m;j1=((j1%my)+my)%my;}
#define H3(a,b,c) hsh((uint32_t)(a)*73856093u^(uint32_t)(b)*19349663u^(uint32_t)(c)*83492791u)
    return LR(LR(LR(gr(H3(i,j,k),x,y,z),gr(H3(i1,j,k),x-1,y,z),u),LR(gr(H3(i,j1,k),x,y-1,z),gr(H3(i1,j1,k),x-1,y-1,z),u),v),LR(LR(gr(H3(i,j,k+1),x,y,z-1),gr(H3(i1,j,k+1),x-1,y,z-1),u),LR(gr(H3(i,j1,k+1),x,y-1,z-1),gr(H3(i1,j1,k+1),x-1,y-1,z-1),u),v),w);}
static inline float noise(float x,float y,float z,int m){return noise2(x,y,z,m,m);}
static float fbm(float x,float y,float z,int m,int my,int oct,float gain){float a=1,s=0,n=0;for(int q=0;q<oct;q++){s+=a*noise2(x+q*.37f,y+q*.71f,z+q*7.7f,m,my);n+=a;a*=gain;x*=2;y*=2;m*=2;my*=2;}return s/n*1.6f;}
/* a cloth of cloud, N x N, that repeats without a seam: how thick.  kind 0 combed ice, 1 small lumps in rows, 2 long bars */
void cloth(float*o,int N,int kind,float z){
#pragma omp parallel for schedule(dynamic,16)
    for(int y=0;y<N;y++)for(int x=0;x<N;x++){float u=(float)x/N,v=(float)y/N,d;
        float wx=fbm(u*3,v*3,z+3,3,3,4,.5f),wy=fbm(u*3,v*3,z+9,3,3,4,.5f),big=fbm(u*2,v*2,z+20,2,2,4,.5f);
        if(kind==0){float a=u*4+wx*.35f,b=v*32+wy*1.7f+wx*1.0f,h=0,g=1,n=0;for(int q=0;q<5;q++){float t=noise2(a*(1<<q),b*(1<<q)*.5f,z+q*5,4<<q,16<<q);t=1-fabsf(t)*1.7f;h+=g*t;n+=g;g*=.62f;}
            h/=n;d=SS(.30f,.95f,h)*SS(-.35f,.55f,big+.35f*wy);d*=d*.6f+.4f;}
        else if(kind==1){float e=0,g=1,n=0;for(int q=0,m=14;q<4;q++,m*=2){float t=noise(u*m+wx*1.3f*(1<<q),v*m+wy*1.3f*(1<<q),z+q*3,m);t=.62f-fabsf(t)*1.25f;e+=g*t;n+=g;g*=.5f;}
            e/=n;d=SS(-.05f,.55f,e+.45f*big+.12f)*SS(-.30f,.35f,big);}
        else{float t=fbm(u*2+wx*.12f,v*12+wy*.7f,z,2,12,6,.55f);d=SS(-.02f,.60f,t+.30f*big);}
        o[y*N+x]=d;}
}
static inline float tap(const float*t,int n,float x,float y,int c,int ch){x-=.5f;y-=.5f;int i=(int)floorf(x),j=(int)floorf(y);float u=x-i,v=y-j;int m=n-1,i1=(i+1)&m,j1=(j+1)&m;i&=m;j&=m;return LR(LR(t[(j*n+i)*ch+c],t[(j*n+i1)*ch+c],u),LR(t[(j1*n+i)*ch+c],t[(j1*n+i1)*ch+c],u),v);}
/* the sky above the row hy.  ramps are colours by height (n rows, three numbers): near the sun and away from it.
   P: cx xs u f  height_of_ramps  sunwidth.   each layer: 12 numbers  scale across, scale away, shift x, shift z, thickness, turn, kind of view (0 a ceiling, 1 a wall), low, high ends, glow, 0, 0 */
void sky(float*L,int W,int H,const float*P,const float*R0,const float*R1,int nr,int nl,const float*Q,const float*const*MIP,int N,int levels,const float*C){
    float cx=P[0],xs=P[1],u=P[2],f=P[3],top=P[4],sw=P[5],hy=P[6];
#pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++){float yh=hy-(y+.5f);if(yh<0)yh=0;float e=yh/u,p=CL(e/top,0,1)*(nr-1.001f);int k=(int)p;float q=p-k;
        for(int x=0;x<W;x++){float*o=L+3*(y*W+x);float dx=(x+.5f-xs)/u,m=1/(1+(dx*dx)/(sw*sw)*(1+.0f*e));const float*a=R0+3*k,*b=R1+3*k;for(int c=0;c<3;c++)o[c]=LR(LR(b[c],b[c+3],q),LR(a[c],a[c+3],q),m);}
        for(int l=0;l<nl;l++){const float*s=Q+12*l;float in=SS(s[7],s[7]+.10f,e)*(1-SS(s[8]*.6f,s[8],e))*s[4];if(in<1e-4f)continue;float ca=cosf(s[5]),sa=sinf(s[5]),z,kx,lod;
            if(s[6]<.5f){float w=1/(yh/f+.045f);z=w*s[1];kx=w*s[0]/f;lod=.5f*log2f(fmaxf(kx*N,1e-6f)*fmaxf(w*w*s[1]/f*N,1e-6f));}else{z=e*s[1];kx=s[0]/u;lod=.5f*log2f(fmaxf(kx*N,1e-6f)*fmaxf(s[1]/u*N,1e-6f));}
            lod=CL(lod,0,levels-1.001f);int lv=(int)lod;float lu=lod-lv;const float*t0=MIP[(int)s[10]*levels+lv],*t1=MIP[(int)s[10]*levels+lv+1];int n0=N>>lv,n1=n0>>1;const float*G=C+l*nr*12+12*k;      /* lit near sun, lit away, shade near sun, shade away */
            for(int x=0;x<W;x++){float*o=L+3*(y*W+x);float X=(x+.5f-cx)*kx,U=X*ca-z*sa+s[2],V=X*sa+z*ca+s[3];U-=floorf(U);V-=floorf(V);
                float d=LR(tap(t0,n0,U*n0,V*n0,0,2),tap(t1,n1,U*n1,V*n1,0,2),lu),li=LR(tap(t0,n0,U*n0,V*n0,1,2),tap(t1,n1,U*n1,V*n1,1,2),lu);
                float al=1-expf(-d*in*3.f);if(al<.002f)continue;float dx=(x+.5f-xs)/u,m=1/(1+(dx*dx)/(sw*sw));li=CL(li*(.55f+.75f*m)*s[9],0,1);
                for(int c=0;c<3;c++){float A=LR(LR(G[3+c],G[12+3+c],q),LR(G[c],G[12+c],q),m),B=LR(LR(G[9+c],G[12+9+c],q),LR(G[6+c],G[12+6+c],q),m);o[c]+=(LR(B,A,li)-o[c])*al;}}}}
}
/* ── the birds.  M: each bird's own place in the flock: how far behind the leaders 0..1, across -1..1, through -1..1, character 0..1
   A0 and A1: the shape one picture ago and now, nt rows of 13: middle(3) wide-way(3) thin-way(3) warp, pour, spread, 0 */
static inline void row(const float*A,int nt,float l,float*o){float p=CL(l,0,1)*(nt-1.001f);int i=(int)p;float u=p-i;const float*a=A+13*i;for(int k=0;k<13;k++)o[k]=LR(a[k],a[k+13],u);}
/* the dark wave, as a bird feels it: d is how far behind the front it is, in widths.  it closes up and rolls over, then opens again */
static inline float wave(const float*q,const float*m,float*d){*d=(m[0]+q[3]*m[1]+.03f*(m[3]-.5f)-q[0])/q[1];return *d>-3.2f&&*d<2.2f?q[2]*(*d>0?expf(-*d**d*2.f):expf(-*d**d*.5f)):0;}
/* where on the bent sheet: a across, b through, n1 n2 n3 slow currents */
static inline void spot(const float*r,float a,float b,float n1,float n2,float n3,float*o){float k=r[9],w=1+.5f*n3*fminf(k/5,1),q=r[11],x=a*w,y=0;if(fabsf(q)>.05f){x=w*sinf(q*a)/q;y=w*(1-cosf(q*a))/q-.25f*q*w;}
    float la=sqrtf(r[3]*r[3]+r[4]*r[4]+r[5]*r[5]),lb=sqrtf(r[6]*r[6]+r[7]*r[7]+r[8]*r[8])+1e-5f;b+=y*la/lb;float n[3]={k*n1,k*.8f*n2,k*1.2f*n3};for(int j=0;j<3;j++)o[j]=r[j]+r[3+j]*x+r[6+j]*b+n[j];}
/* flights that break away: 12 numbers: behind, across, radius along, radius across, where to (3), how much now, share of the birds there */
static inline void place(const float*A,int nt,const float*m_,float T,int ne,const float*E,int nw,const float*Wv,uint32_t id,float*o,float*r){float m[3]={m_[0],m_[1],m_[2]};
    for(int w=0;w<nw;w++){float d,g=wave(Wv+4*w,m_,&d);m[0]-=g*d*Wv[4*w+1]*.42f*SS(0,.08f,m_[0])*SS(1,.92f,m_[0]);}
    row(A,nt,m[0],r);float a=m[1];
    float n1=noise(m[0]*2.6f+3,a*1.3f,T*.21f,0)+.40f*noise(m[0]*6+9,a*3,T*.33f,0),n2=noise(m[0]*2.6f+31,a*1.3f+7,T*.21f,0)+.40f*noise(m[0]*6+5,a*3+3,T*.33f,0),n3=noise(m[0]*2.2f+57,a*1.2f+m[2]*.3f,T*.18f,0);spot(r,a,m[2],n1,n2,n3,o);
    for(int e=0;e<ne;e++){const float*q=E+12*e;float g=q[7];if(g<=1e-4f)continue;float x=(m[0]-q[0])/q[2],y=(m[1]-q[1])/q[3],d=x*x+y*y;if(d>1||((hsh(id*31+7)&255)/255.f)>q[8])continue;float c[13],h[3];row(A,nt,q[0],c);spot(c,q[1],0,n1,n2,n3,h);for(int j=0;j<3;j++)o[j]+=(q[4+j]+(o[j]-h[j])*.34f-o[j])*g;break;}
}
/* one step.  p v up: n x 3.  see: how much of the bird is there.  J: when it joins (seconds from now, negative: long ago)
   S: where it comes from, how fast, its place in its own small flight, and where that flight joins (10).  aim: where it was heading one picture ago */
void step(int n,float*p,float*v,float*up,float*see,const float*M,const float*J,const float*S,float joins,float*aim,const float*A,int nt,int ne,const float*E,int nw,const float*Wv,float T,float dt,const float*K_,float ground){
    const float kp=K_[0],kd=K_[1],ks=K_[2],ka=K_[3],amax=K_[4],vmin=K_[5],vmax=K_[6],r0=K_[7],cell=K_[8];
    static float*op=0,*ov=0;static int*cs=0,*id=0,*ci=0,*w_=0;static int cap=0,gc=0;if(cap<n){op=realloc(op,12*n);ov=realloc(ov,12*n);id=realloc(id,4*n);ci=realloc(ci,4*n);cap=n;}
    float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9};int any=0;
    for(int i=0;i<n;i++)if(J[i]<=0&&see[i]>0){any=1;for(int k=0;k<3;k++){lo[k]=fminf(lo[k],p[3*i+k]);hi[k]=fmaxf(hi[k],p[3*i+k]);}}
    int g[3]={1,1,1};if(any)for(int k=0;k<3;k++)g[k]=CL((int)((hi[k]-lo[k])/cell)+1,1,150);int G=g[0]*g[1]*g[2];if(gc<G+1){cs=realloc(cs,4*(G+1));w_=realloc(w_,4*(G+1));gc=G+1;}memset(cs,0,4*(G+1));
    for(int i=0;i<n;i++){ci[i]=-1;if(J[i]<=0&&see[i]>0){int c[3];for(int k=0;k<3;k++)c[k]=CL((int)((p[3*i+k]-lo[k])/cell),0,g[k]-1);ci[i]=(c[2]*g[1]+c[1])*g[0]+c[0];cs[ci[i]+1]++;}}
    for(int i=0;i<G;i++)cs[i+1]+=cs[i];
    /* the birds as they were, laid out box by box, so that neighbours in the air are neighbours in memory */
    memcpy(w_,cs,4*(G+1));for(int i=0;i<n;i++)if(ci[i]>=0){int j=w_[ci[i]]++;id[i]=j;for(int k=0;k<3;k++){op[3*j+k]=p[3*i+k];ov[3*j+k]=v[3*i+k];}}
#pragma omp parallel for schedule(dynamic,512)
    for(int i=0;i<n;i++){const float*s=S+10*i;if(J[i]>0){for(int k=0;k<3;k++){p[3*i+k]=aim[3*i+k]=s[k];v[3*i+k]=s[3+k];}see[i]=0;continue;}
        const float*m=M+4*i;float ta[3],age=-J[i];if(age>dt*1.5f&&see[i]<=0)continue;
        float r_[13];place(A,nt,m,T,ne,E,nw,Wv,i,ta,r_);
        if(age<joins){float w=SS(0,joins*.92f,age),x=SS(joins*.62f,joins,age),r[13];row(A,nt,s[9],r);for(int k=0;k<3;k++)ta[k]=LR(LR(s[k]+s[3+k]*age,r[k]+s[6+k]*.8f,w),ta[k],x);}
        const float P[3]={p[3*i],p[3*i+1],p[3*i+2]},V[3]={v[3*i],v[3*i+1],v[3*i+2]};float ac[3],ch=.8f+.4f*m[3],*Am=aim+3*i;
        for(int k=0;k<3;k++){ac[k]=kp*ch*(ta[k]-P[k])+kd*((ta[k]-Am[k])/dt-V[k]);Am[k]=ta[k];}
        /* the seven nearest: keep off, and fly as they fly */
        float D[7];int I[7],c=0;for(int k=0;k<7;k++)D[k]=r0*r0*4;
        int cc=ci[i],me=cc>=0?id[i]:-1;if(cc>=0){int X=cc%g[0],Y=(cc/g[0])%g[1],Z=cc/(g[0]*g[1]),x0=X>0?-1:0,x1=X<g[0]-1?2:1;for(int z=Z-1;z<=Z+1;z++)if(z>=0&&z<g[2])for(int y=Y-1;y<=Y+1;y++)if(y>=0&&y<g[1]){int q=(z*g[1]+y)*g[0]+X,a=cs[q+x0],b=cs[q+x1];if(a==b)continue;int st=(b-a)>12?(b-a+11)/12:1;
            for(int e=a+(st>1?(int)(hsh(i)%st):0);e<b;e+=st){const float*O=op+3*e;float dx=O[0]-P[0],dy=O[1]-P[1],dz=O[2]-P[2],d=dx*dx+dy*dy+dz*dz;if(d>=D[6]||e==me)continue;int w=6;while(w>0&&D[w-1]>d){D[w]=D[w-1];I[w]=I[w-1];w--;}D[w]=d;I[w]=e;if(c<7)c++;}}}
        if(c){float mv[3]={0,0,0},ws=0;for(int k=0;k<c;k++){const float*O=op+3*I[k],*Ov=ov+3*I[k];float d=sqrtf(D[k])+1e-4f,w=1-d/(2*r0);if(w<0)w=0;ws+=w;for(int a=0;a<3;a++)mv[a]+=(Ov[a]-V[a])*w;if(d<r0){float h=ks*(1-d/r0)/d;for(int a=0;a<3;a++)ac[a]-=(O[a]-P[a])*h;}}if(ws>1e-4f)for(int a=0;a<3;a++)ac[a]+=ka*mv[a]/ws*fminf(ws,1);}
        /* its own small will */
        float t=T*(.8f+.5f*m[3])+m[3]*900;ac[0]+=.5f*sinf(t*1.7f)+.4f*sinf(t*2.9f+1);ac[1]+=.5f*sinf(t*1.3f+2)+.4f*sinf(t*3.1f);
        int down=r_[10]>.5f;if(P[1]<ground+2&&!down)ac[1]+=(ground+2-P[1])*6;
        float am=sqrtf(ac[0]*ac[0]+ac[1]*ac[1]+ac[2]*ac[2]),q=am>1e-6f?amax*tanhf(am/amax)/am:1;float*W=v+3*i;for(int k=0;k<3;k++){ac[k]*=q;W[k]=V[k]+ac[k]*dt;}
        float sp=sqrtf(W[0]*W[0]+W[1]*W[1]+W[2]*W[2])+1e-6f,s2=sp;if(sp>vmax)s2=vmax+(sp-vmax)*.6f;if(sp<vmin)s2=sp+(vmin-sp)*.15f;for(int k=0;k<3;k++){W[k]*=s2/sp;p[3*i+k]=P[k]+W[k]*dt;}
        /* which way is up for this bird: it leans into its turns */
        float ux=ac[0],uy=ac[1]+9.8f,uz=ac[2],h=.16f,*Up=up+3*i;float un=1/(sqrtf(ux*ux+uy*uy+uz*uz)+1e-3f);Up[0]+=(ux*un-Up[0])*h;Up[1]+=(uy*un-Up[1])*h;Up[2]+=(uz*un-Up[2])*h;
        /* down among the reeds it is gone */
        if(down&&p[3*i+1]<ground+.6f)see[i]-=dt*2.5f;else see[i]+=dt*1.6f;see[i]=CL(see[i],age<1?.004f:0.f,1);
    }
}
/* the birds as shadow: o is how much of the sky still comes through, H x W.
   each is two bent wings and a body, turned the way it flies and leans, smeared by its own speed.  V: view: cx hy f camera-height near far u  shutter;  waves: nw x (front, width, strength, tilt) */
void birds(float*o,int W,int H,int n,const float*p,const float*v,const float*up,const float*see,const float*M,float T,const float*V,int nw,const float*Wv,float span,float soft){
    float cx=V[0],hy=V[1],f=V[2],hc=V[3],u=V[6],sh=V[7];
    for(int i=0;i<n;i++){float al=see[i];if(al<=0)continue;const float*P=p+3*i,*Q=v+3*i,*m=M+4*i;float z=P[2];if(z<V[4])continue;float k=f/z,x=cx+P[0]*k,y=hy-(P[1]-hc)*k;if(x<-40-k||y<-40-k||x>W+40+k||y>H+40+k)continue;
        float vx=(Q[0]-P[0]*Q[2]/z)*k,vy=-(Q[1]-(P[1]-hc)*Q[2]/z)*k,sp=sqrtf(Q[0]*Q[0]+Q[1]*Q[1]+Q[2]*Q[2])+1e-4f,h[3]={Q[0]/sp,Q[1]/sp,Q[2]/sp};
        float N[3]={up[3*i],up[3*i+1],up[3*i+2]},wv=0;for(int w=0;w<nw;w++){float d;wv=fmaxf(wv,wave(Wv+4*w,m,&d));}wv=fminf(wv,.96f);
        /* the wave: every bird it reaches rolls over and shows the whole wing */
        {float e[3]={-P[0],hc-P[1],-z},l=1/sqrtf(e[0]*e[0]+e[1]*e[1]+e[2]*e[2]);for(int a=0;a<3;a++)e[a]*=l;float b=e[0]*h[0]+e[1]*h[1]+e[2]*h[2];for(int a=0;a<3;a++)e[a]-=b*h[a];l=1/(sqrtf(e[0]*e[0]+e[1]*e[1]+e[2]*e[2])+.05f);float dt=N[0]*e[0]+N[1]*e[1]+N[2]*e[2],sg=dt<0?-1.f:1.f;for(int a=0;a<3;a++)N[a]=N[a]*(1-wv)+sg*e[a]*l*wv*1.2f;}
        float d=N[0]*h[0]+N[1]*h[1]+N[2]*h[2];for(int a=0;a<3;a++)N[a]-=d*h[a];d=1/(sqrtf(N[0]*N[0]+N[1]*N[1]+N[2]*N[2])+1e-4f);for(int a=0;a<3;a++)N[a]*=d;
        float r[3]={h[1]*N[2]-h[2]*N[1],h[2]*N[0]-h[0]*N[2],h[0]*N[1]-h[1]*N[0]};
        float s=span*.5f*(.90f+.16f*m[3]+.22f*wv),ph=T*(4.0f+1.6f*m[3])*6.2832f+m[3]*400,burst=SS(-.25f,.25f,sinf(T*(1.1f+m[3])+m[3]*90)),fl=burst*(.12f+.50f*sinf(ph))+(1-burst)*.10f,cf=cosf(fl),sf=sinf(fl);
        /* a point of the bird on the picture: along the flight a, along the wing b, over the back c */
        #define PX(a,b,c) (k*(h[0]*(a)+r[0]*(b)+N[0]*(c)))
        #define PY(a,b,c) (-k*(h[1]*(a)+r[1]*(b)+N[1]*(c)))
        float seg[5][6];int ns=0;float thin=.028f*k*s/.2f;
        for(int w=-1;w<=1;w+=2){float wx=PX(.10f*s,w*s*.46f*cf,s*.46f*sf),wy=PY(.10f*s,w*s*.46f*cf,s*.46f*sf),tx=PX(-.22f*s,w*s*cf,s*sf*.75f),ty=PY(-.22f*s,w*s*cf,s*sf*.75f),bx=PX(0,w*s*.05f,0),by=PY(0,w*s*.05f,0);
            float chx=PX(.42f*s,0,0),chy=PY(.42f*s,0,0),l1=hypotf(wx-bx,wy-by)+.02f*k*s,l2=hypotf(tx-wx,ty-wy)+.02f*k*s,c1=fabsf((wx-bx)*chy-(wy-by)*chx)/l1,c2=fabsf((tx-wx)*chy-(ty-wy)*chx)/l2;
            float q0[6]={bx,by,wx,wy,c1*.55f+thin,c1*.5f+thin},q1[6]={wx,wy,tx,ty,c2*.5f+thin,c2*.10f+thin*.6f};memcpy(seg[ns++],q0,24);memcpy(seg[ns++],q1,24);}
        {float q[6]={PX(.52f*s,0,0),PY(.52f*s,0,0),PX(-.62f*s,0,0),PY(-.62f*s,0,0),.17f*s*k,.12f*s*k};memcpy(seg[ns++],q,24);}
        float mx=vx*sh,my=vy*sh,ml=hypotf(mx,my);int K=(int)CL(ceilf(ml/1.25f),1,12);
        float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9,wm=0;for(int q=0;q<ns;q++){x0=fminf(x0,fminf(seg[q][0],seg[q][2]));x1=fmaxf(x1,fmaxf(seg[q][0],seg[q][2]));y0=fminf(y0,fminf(seg[q][1],seg[q][3]));y1=fmaxf(y1,fmaxf(seg[q][1],seg[q][3]));wm=fmaxf(wm,fmaxf(seg[q][4],seg[q][5]));}
        float so=soft*k,mg=wm*.5f+1.f+so*1.2f;int xa=(int)floorf(x+x0-fabsf(mx)*.5f-mg),xb=(int)ceilf(x+x1+fabsf(mx)*.5f+mg),ya=(int)floorf(y+y0-fabsf(my)*.5f-mg),yb=(int)ceilf(y+y1+fabsf(my)*.5f+mg);if(xa<0)xa=0;if(ya<0)ya=0;if(xb>=W)xb=W-1;if(yb>=H)yb=H-1;if(xa>xb||ya>yb)continue;
        float st[5][8];for(int q=0;q<ns;q++){float*a=seg[q],bx=a[2]-a[0],by=a[3]-a[1];st[q][0]=a[0];st[q][1]=a[1];st[q][2]=bx;st[q][3]=by;st[q][4]=1/(bx*bx+by*by+1e-6f);st[q][5]=a[4]*.5f;st[q][6]=(a[5]-a[4])*.5f;}
        float iK=1.f/K,es=1/(1+so),haze=al*CL(1.15f-(z-60)/420,.35f,1);int wd=xb-xa+1;float buf[512],one[512];if(wd>512)wd=512;
        for(int b=ya;b<=yb;b++){for(int a=0;a<wd;a++)buf[a]=0;
            for(int j=0;j<K;j++){float t=(j+.5f)*iK-.5f,ox=x+mx*t,oy=y+my*t,py=b+.5f-oy;for(int a=0;a<wd;a++)one[a]=0;
                for(int q=0;q<ns;q++){float*s_=st[q],y_=py-s_[1];float r_=fmaxf(s_[5],s_[5]+s_[6])+.6f+so;if((y_<-r_&&y_<s_[3]-r_)||(y_>r_&&y_>s_[3]+r_))continue;
                    #pragma omp simd
                    for(int a=0;a<wd;a++){float px=xa+a+.5f-ox-s_[0],t_=(px*s_[2]+y_*s_[3])*s_[4];t_=t_<0?0:t_>1?1:t_;float ex=px-t_*s_[2],ey=y_-t_*s_[3],w=s_[5]+s_[6]*t_,g=w<.5f?w*2:1.f,ww=w<.5f?.5f:w,c=(ww+.5f*(1+so)-sqrtf(ex*ex+ey*ey))*es;c=c<0?0:c>1?1:c;c*=g;one[a]=one[a]>c?one[a]:c;}}
                for(int a=0;a<wd;a++)buf[a]+=one[a]*iK;}
            float*O=o+b*W+xa;for(int a=0;a<wd;a++)O[a]*=1-buf[a]*haze;}}
}
/* the lake.  L already holds sky from row 0 to hy (mirrored rows are taken from there); t is the birds' shadow, b a bank of reeds with its own waterline */
void lake(float*L,int W,int H,const float*t,const float*bank,const float*P,float T,const float*deep,const float*bird,const float*bcol){
    float hy=P[0],u=P[1],f=P[2],shift=P[3],by=P[4],wind=P[5],cx=P[6];int y0=(int)ceilf(hy);float*S=malloc(12*W*(size_t)y0);memcpy(S,L,12*W*(size_t)y0);
#pragma omp parallel for schedule(static)
    for(int y=y0;y<H;y++){float yw=y+.5f-hy,d=yw/u,lg=logf(d+.012f),q=yw+.03f*u;
        for(int x=0;x<W;x++){float X=(x+.5f-cx)/q,n1=noise(X*1.1f+4,lg*7.5f-T*.10f,T*.22f,0),n2=noise(X*3.1f+T*.05f,lg*19.f-T*.23f,T*.45f,0),pat=noise(X*.35f+T*.012f+9,lg*2.4f-T*.02f,T*.03f,0);pat=SS(-.05f,.5f,pat);
            float amp=wind*(.35f+1.1f*pat),sl=(n1*.7f+n2*.55f)*amp,dy=sl*yw*.16f,dx=(n1*.35f-n2*.4f)*amp*yw*.05f,sm=yw*(.018f+.05f*amp);float c[3]={0,0,0},cb=0;
            for(int j=0;j<5;j++){static const float w[5]={.12f,.23f,.30f,.23f,.12f};float o=(j-2)*sm*.8f+dy,my=hy-yw+o-pat*yw*.10f*wind,mx=x+dx*(1+.2f*(j-2)),ty=my+shift;
                #define PICK(I,ch,k,h_) ({float a_=CL(mx,0,W-1.001f),b_=CL((h_)-.5f,0,(I==S?y0:H)-1.001f);int i_=(int)a_,j_=(int)b_;float p_=a_-i_,q_=b_-j_;const float*z_=I+ch*(j_*(size_t)W+i_)+k;LR(LR(z_[0],z_[ch],p_),LR(z_[ch*W],z_[ch*W+ch],p_),q_);})
                float s=PICK(t,1,0,ty),k=PICK(bank,1,0,2*by-(y+.5f)+o);for(int a=0;a<3;a++){float z=PICK(S,3,a,my);z=z*s+bird[a]*(1-s);z=LR(z,bcol[a],k);c[a]+=w[j]*z;}}
            float fr=.20f+.78f*expf(-d*1.25f)-.10f*pat*amp;fr=CL(fr*(1+sl*.35f),0,1);float*o=L+3*(y*(size_t)W+x);for(int a=0;a<3;a++)o[a]=c[a]*fr+deep[a];}}
    free(S);
}
/* a sheet of reeds laid over the picture, bending in the wind: A = H0 rows x W x 2 (how solid, how much light it lets through), first row at y0 */
void reeds(float*L,int W,int H,const float*A,int H0,int y0,const float*P,float T,const float*dark,const float*lit){
    float amp=P[0],k=P[1],base=P[2],hi=P[3];
#pragma omp parallel for schedule(static)
    for(int y=0;y<H0;y++){int Y=y+y0;if(Y<0||Y>=H)continue;float h=CL((base-Y)/hi,0,1.2f);h=h*sqrtf(h);for(int x=0;x<W;x++){float s=amp*h*(.6f*sinf(T*.9f+x*k)+.4f*sinf(T*1.63f+x*k*2.3f+1)+.35f*sinf(T*2.9f+x*k*5.1f+h*2)),a=CL(x+s,0,W-1.001f);int i=(int)a;float u=a-i;const float*q=A+2*(y*(size_t)W+i);float al=LR(q[0],q[2],u);if(al<=.002f)continue;float g=LR(q[1],q[3],u);float*o=L+3*(Y*(size_t)W+x);for(int c=0;c<3;c++)o[c]=o[c]*(1-al)+dark[c]*al+g*lit[c]*(.08f+1.1f*o[c]);}}
}
