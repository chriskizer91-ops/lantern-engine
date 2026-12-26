/* frost: how ice ferns grow, stop where they meet, and what they do to the light behind them.
   lengths are measured in half the shorter side of the pane; y runs down */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
#define CELL (1.f/540)
void threads(int n){omp_set_num_threads(n);}
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static uint32_t R_=1;static inline float U(void){R_=R_*1664525u+1013904223u;return (hsh(R_)&0xffffff)/16777216.f;}
static inline float V(void){return U()*2-1;}
/* ── growing.  a frond has a stem (a path worked out beforehand) and a clock: how far along it has been pushed by now.
   side branches leave the stem at the crystal's angle, their own barbs leave them, and everything stops short of what is already there */
typedef struct{float t,amt,dur;int kind;}Push;
typedef struct{int p0,np,dead,npush,nb;float L,wide,fine,side,bend,last,G;Push q[24];}Frond;
typedef struct{float x,y,a,s,c0,r,max,k,next,w;int f,id,par,lev,sg;}Tip;
typedef struct{float x0,y0,x1,y1,t0,t1,w,g;int f,lev;float r;int id;float s;}Seg;
static int *O=0,gw,gh,nF,nT,nS,cF,cT,cS,nP,cP,ids;static float ax,ay,now_;static Frond*F=0;static Tip*Q=0;static Seg*S=0;static float*PX=0;   /* PX: x y arc */
void fr_new(float ax_,float ay_,float t,uint32_t seed){ax=ax_;ay=ay_;gw=(int)(2*ax/CELL)+2;gh=(int)(2*ay/CELL)+2;O=realloc(O,sizeof(int)*gw*gh);memset(O,0,sizeof(int)*gw*gh);nF=nT=nS=nP=0;ids=1;now_=t;R_=hsh(seed+77)|1;}
static inline int at(float x,float y){int i=(int)((x+ax)/CELL),j=(int)((y+ay)/CELL);return i<0||j<0||i>=gw||j>=gh?-1:O[j*gw+i];}
static inline void put(float x,float y,int id,int r){int i=(int)((x+ax)/CELL),j=(int)((y+ay)/CELL);for(int b=j-r;b<=j+r;b++)for(int a=i-r;a<=i+r;a++)if(a>=0&&b>=0&&a<gw&&b<gh&&!O[b*gw+a])O[b*gw+a]=id;}
static int*OF=0,cO;static float*LN=0;   /* which frond a branch belongs to, and how long it became */
static int newid(int f){if(ids>=cO){cO=cO?cO*2:4096;OF=realloc(OF,sizeof(int)*cO);LN=realloc(LN,sizeof(float)*cO);}OF[ids]=f;LN[ids]=0;return ids++;}
int fr_add(const float*P,int n,float wide,float fine,float side,float bend){
    if(nF>=cF){cF=cF?cF*2:256;F=realloc(F,sizeof(Frond)*cF);}if(nP+n>=cP){cP=(cP+n)*2;PX=realloc(PX,sizeof(float)*3*cP);}
    Frond*f=F+nF;memset(f,0,sizeof*f);f->p0=nP;f->np=n;f->wide=wide;f->fine=fine;f->side=side;f->bend=bend;float s=0;
    for(int i=0;i<n;i++){if(i)s+=hypotf(P[2*i]-P[2*i-2],P[2*i+1]-P[2*i-1]);PX[3*(nP+i)]=P[2*i];PX[3*(nP+i)+1]=P[2*i+1];PX[3*(nP+i)+2]=s;}
    nP+=n;f->L=s;
    if(nT>=cT){cT=cT?cT*2:4096;Q=realloc(Q,sizeof(Tip)*cT);}
    Tip*q=Q+nT++;memset(q,0,sizeof*q);q->x=P[0];q->y=P[1];q->a=atan2f(P[3]-P[1],P[2]-P[0]);q->r=1;q->max=s;q->f=nF;q->id=newid(nF);q->next=.004f;q->w=1;q->sg=1;return nF++;}
void fr_push(int f,float t,float amt,float dur,int kind){Frond*o=F+f;if(o->npush>=24){memmove(o->q,o->q+1,sizeof(Push)*23);o->npush=23;}o->q[o->npush++]=(Push){t,amt,dur,kind};if(t+dur>o->last)o->last=t+dur;}
static float clock_(const Frond*f,float t){float g=f->G;for(int i=0;i<f->npush;i++){float u=(t-f->q[i].t)/f->q[i].dur;if(u<=0)continue;u=u>1?1:u;g+=f->q[i].amt*(f->q[i].kind?u*u*(3-2*u):1-(1-u)*(1-u)*(1-u));}return g;}
static void branch(const Tip*p,int lev,float a,float mx,float r,float k,float c0,int sg){
    if(nT>=cT){cT*=2;Q=realloc(Q,sizeof(Tip)*cT);}Tip*q=Q+nT++;memset(q,0,sizeof*q);q->x=p->x;q->y=p->y;q->a=a;q->max=mx;q->r=r;q->k=k;q->c0=c0;q->f=p->f;q->par=p->id;q->id=newid(p->f);q->lev=lev;q->sg=sg;q->w=1;q->next=.006f;}
/* is the way clear?  another frond is felt from further off than a sister branch, so a thin dark seam stays between ferns */
static int blocked(const Tip*q,float x,float y,float a){float c=cosf(a),s=sinf(a);int young=q->s<6*CELL;
    static const float D[7][2]={{1.6f,0},{2.6f,0},{4.f,0},{5.5f,0},{7.f,0},{5.f,2.6f},{5.f,-2.6f}};
    for(int i=0;i<7;i++){float dx=D[i][0]*CELL,dy=D[i][1]*CELL;int o=at(x+c*dx-s*dy,y+s*dx+c*dy);if(o==-1){if(i<1)return 1;continue;}if(!o||o==q->id)continue;if(OF[o]==q->f){if(i<2&&!(young&&o==q->par))return 1;}else return 1;}
    return 0;}
static void grow(float t0,float t1){
    static float*G0=0,*G1=0;static int cg=0;if(cg<nF){cg=nF+256;G0=realloc(G0,4*cg);G1=realloc(G1,4*cg);}
    for(int f=0;f<nF;f++){G0[f]=clock_(F+f,t0);G1[f]=clock_(F+f,t1);}
    for(int i=0;i<nT;i++){int fi=Q[i].f;float a=G0[fi],b=G1[fi];if(b<=a)continue;const float ds=1.6f*CELL;
        while(1){Tip q=Q[i];float want=q.r*(b-q.c0);if(want>q.max)want=q.max;if(q.s+ds>want){if(q.s+1e-5f>=q.max-ds)goto dead;break;}
            float x,y,an=q.a;const Frond*f=F+fi;
            if(q.lev==0){const float*p=PX+3*f->p0;int lo=q.sg;float s=q.s+ds;while(lo<f->np-1&&p[3*lo+2]<s)lo++;float u=CL((s-p[3*lo-1])/(p[3*lo+2]-p[3*lo-1]+1e-9f),0,1);x=p[3*lo-3]+(p[3*lo]-p[3*lo-3])*u;y=p[3*lo-2]+(p[3*lo+1]-p[3*lo-2])*u;an=atan2f(y-q.y,x-q.x);Q[i].sg=lo;}
            else{an+=q.k*ds;x=q.x+cosf(an)*ds;y=q.y+sinf(an)*ds;}
            if(blocked(&q,q.x,q.y,an)){if(q.lev==0)F[fi].dead=1;goto dead;}
            float c1=(q.s+ds)/q.r+q.c0,c=q.s/q.r+q.c0,ta=t0+(t1-t0)*CL((c-a)/(b-a),0,1),tb=t0+(t1-t0)*CL((c1-a)/(b-a),0,1);
            if(nS>=cS){cS=cS?cS*2:65536;S=realloc(S,sizeof(Seg)*cS);}
            S[nS++]=(Seg){q.x,q.y,x,y,ta,tb,1,c1,fi,q.lev,(hsh(q.id*31+7)&1023)/1023.f,q.id,q.s};LN[q.id]=q.s+ds;
            Q[i].x=x;Q[i].y=y;Q[i].a=an;Q[i].s=q.s+ds;put(x,y,q.id,q.lev<2);
            if(Q[i].s>=q.next){Tip p=Q[i];float fn=f->fine;
                if(q.lev==0){int n=++F[fi].nb;float u=p.s/f->L,sh=powf(CL(u*5,0,1),.7f)*powf(1-CL(u,0,1),.45f);
                    if(n%3==0){for(int g=-1;g<=1;g+=2){float m=f->wide*sh*(.8f+.4f*U())*(g*f->side>0?1:1-.45f*fabsf(f->side));Tip z=p;if(m>.012f)branch(&z,1,an+g*(.86f+.12f*V()),m,.82f+.10f*V(),-g*f->bend*(.7f+.6f*U()),c1,g);}}
                    else for(int g=-1;g<=1;g+=2)branch(&p,2,an+g*(1.0f+.05f*V()),.030f*fn*(.4f+.6f*sh),.62f,-g*2.f,c1,g);
                    Q[i].next=p.s+.0118f*fn*(.85f+.3f*U());}
                else if(q.lev==1){float u=p.s/q.max;for(int g=-1;g<=1;g+=2)branch(&p,2,an+g*(1.02f+.06f*V()),.044f*fn*(.16f+.84f*powf(1-u,.8f))*(.7f+.5f*U()),.60f,-g*2.5f,c1,g);Q[i].next=p.s+.0112f*fn*(.85f+.3f*U());}
                else Q[i].next=1e9;}
            continue;
            dead:Q[i]=Q[--nT];if(i<nT){i--;}break;}}
}
void fr_run(float t){const float dt=1/90.f;while(now_<t-1e-6f){float b=now_+dt;if(b>t)b=t;grow(now_,b);now_=b;}}
/* the nearest place to x,y with room round it.  returns 1 if there is one within r */
int fr_free(float x,float y,float r,float room,float*o){int m=(int)(room/CELL);
    for(float d=0;d<=r;d+=.02f){int n=d>0?(int)(6.283f*d/.03f)+1:1;float p=U()*6.283f;for(int i=0;i<n;i++){float a=p+6.283f*i/n,X=x+cosf(a)*d,Y=y+sinf(a)*d;if(fabsf(X)>ax-.03f||fabsf(Y)>ay-.03f)continue;int ok=1;for(int j=-2;j<=2&&ok;j++)for(int k=-2;k<=2&&ok;k++){int q=at(X+j*room*.5f,Y+k*room*.5f);if(q>0)ok=0;}
        if(ok){o[0]=X;o[1]=Y;return 1;}}}
    return 0;}
/* whose ice is nearest to x,y?  -1 if none within r */
int fr_who(float x,float y,float r){for(float d=0;d<=r;d+=.006f){int n=d>0?(int)(6.283f*d/.008f)+1:1;for(int i=0;i<n;i++){float a=6.283f*i/n;int q=at(x+cosf(a)*d,y+sinf(a)*d);if(q>0)return OF[q];}}return -1;}
int fr_dead(int f){return F[f].dead;}
float fr_full(void){long n=0;const int st=7;long m=0;for(int j=3;j<gh;j+=st)for(int i=3;i<gw;i+=st){m++;for(int b=j-3;b<=j+3;b++)for(int a=i-3;a<=i+3;a++)if(a<gw&&b<gh&&O[b*gw+a]){n++;goto nx;}nx:;}return (float)n/m;}
int fr_count(void){return nS;}
/* every branch is thick where it is old and runs out to a point, wherever it had to end; short ones are thin altogether */
void fr_get(Seg*o){static const float FULL[3]={.40f,.12f,.022f};for(int i=0;i<nS;i++){o[i]=S[i];float l=LN[S[i].id],u=CL(1-S[i].s/l,0,1);o[i].w=(.20f+.80f*powf(u,.6f))*(.45f+.55f*sqrtf(CL(l/FULL[S[i].lev],0,1)));if(S[i].lev==0)o[i].w*=.45f+.55f*CL(S[i].s/.05f,0,1);}}
/* ── from lines to a map.  every point learns: when it freezes, how high the ice stands, whose it is, how far from the root, and which way its crystal happens to lie */
void fr_map(const Seg*L,int n,float*T,float*Hh,int32_t*I,float*Gm,float*Fc,int W,int H,float u,float cx,float cy,float reach,float film){
    static const float WD[3]={.0062f,.0040f,.0025f},HT[3]={1.f,.72f,.42f};
    for(int i=0;i<n;i++){const Seg*s=L+i;float x0=s->x0*u+cx-.5f,y0=s->y0*u+cy-.5f,x1=s->x1*u+cx-.5f,y1=s->y1*u+cy-.5f,w=WD[s->lev]*s->w*u,ht=HT[s->lev]*(.35f+.65f*s->w),R=reach*u*(s->lev==2?.45f+.55f*s->w:1.f);
        int xa=(int)ceilf(fminf(x0,x1)-R),xb=(int)floorf(fmaxf(x0,x1)+R),ya=(int)ceilf(fminf(y0,y1)-R),yb=(int)floorf(fmaxf(y0,y1)+R);xa=xa<0?0:xa;xb=xb>=W?W-1:xb;ya=ya<0?0:ya;yb=yb>=H?H-1:yb;float bx=x1-x0,by=y1-y0,il=1/(bx*bx+by*by+1e-9f);
        for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){float px=x-x0,py=y-y0,t=CL((px*bx+py*by)*il,0,1);px-=bx*t;py-=by*t;float d2=px*px+py*py;if(d2>R*R)continue;float d=sqrtf(d2),e=(d>w?d-w:0)/u,k=s->t0+(s->t1-s->t0)*t+e/film;int j=y*W+x;
            float h=ht*expf(-d2/(w*w)*.7f)+.24f*(1-d/R);if(h>Hh[j]){Hh[j]=h;Fc[j]=s->r;}if(k<T[j]){T[j]=k;I[j]=s->f;Gm[j]=s->g+e;}}}
}
/* ── light.  one picture of the ice: colour (already weakened by how much ice there is) and cover, 0 clear glass .. 1
   Tm: when each point freezes, Mt: when it melts, Hh: height, Nx Ny: slope, I: frond, Gm: way from the root, Fc: how the crystal lies
   Bs: what is behind, as the eye is focused; Bw: the same, very wide; bw,bh their sizes.  Pu: for every frond four lights running through it (how far, how strong) */
static inline void see(const float*B,int w,int h,float x,float y,float*o){x=CL(x*w-.5f,0,w-1.001f);y=CL(y*h-.5f,0,h-1.001f);int a=(int)x,b=(int)y;float u=x-a,v=y-b;const float*p=B+3*(b*w+a);for(int k=0;k<3;k++)o[k]=(p[k]*(1-u)+p[k+3]*u)*(1-v)+(p[k+3*w]*(1-u)+p[k+3+3*w]*u)*v;}
typedef struct{float now,u,bend,bendw,op,moon,lamp,amb,spec,fresh,fall,glint,gphi,lx,ly,lz,mr,mg,mb,film,R,rim,fog,ox,oy;}How;
void fr_light(const float*Tm,const float*D,const float*Hh,const float*Nx,const float*Ny,const int32_t*I,const float*Gm,const float*Fc,int W,int H,const float*Bs,int sw,int sh,const float*Bw,int bw,int bh,const float*Pu,const How*q,float*C){
    const float u_=q->u;float hx=q->lx,hy=q->ly,hz=q->lz+1,hn=1/sqrtf(hx*hx+hy*hy+hz*hz);hx*=hn;hy*=hn;hz*=hn;const float ox=q->ox*u_/W,oy=q->oy*u_/H,u=u_,cell=120.f/u;const float mo[3]={q->mr,q->mg,q->mb};
#pragma omp parallel for schedule(dynamic,16)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){int j=y*W+x;float*o=C+4*j;o[0]=o[1]=o[2]=o[3]=0;float age=q->now-Tm[j],water=0,wx=0,wy=0,fog=0,z=9;
        if(D){z=(D[j]-q->R)/q->rim;if(q->fog>0){float f=D[j]*2.1f;fog=q->fog*expf(-f*f);}
            /* round the hole stands the water that was ice: a low wall, bent like a lens */
            float v=(z+.02f)/.17f;if(v>-3&&v<3&&x>0&&y>0&&x<W-1&&y<H-1){water=expf(-v*v);float gx=D[j+1]-D[j-1],gy=D[j+W]-D[j-W],g=1/sqrtf(gx*gx+gy*gy+1e-12f);wx=-gx*g*v*water*1.5f;wy=-gy*g*v*water*1.5f;}}
        if(age<=0||z<=0){if(water>.02f){float wl=1/sqrtf(1+wx*wx+wy*wy),R[3];see(Bs,sw,sh,(x+.5f)/W-wx*.30f*u/W+ox,(y+.5f)/H-wy*.30f*u/H+oy,R);float sp=(-wx*hx-wy*hy)*wl+wl*hz;sp=sp<0?0:sp;sp*=sp;sp*=sp;sp*=sp;sp*=sp;for(int k=0;k<3;k++)o[k]=water*(R[k]*.92f+q->spec*1.3f*sp*mo[k]);o[3]=water;}continue;}
        
        float a=CL(age*(I[j]<0?2.f:9.f),0,1)*CL(Hh[j]*16,0,1),thin=1;if(z<1){thin=z*z*(3-2*z);a*=CL(z*6,0,1);a=a>water?a:water;}
        float b=1-expf(-age*1.1f),h=Hh[j]*(.35f+.65f*b)*thin,m=(.35f+.65f*b)*thin,nx=Nx[j]*m-wx,ny=Ny[j]*m-wy,fc=Fc[j]-.5f;
        float l=nx*nx+ny*ny,il=1/sqrtf(1+l),sx=nx*il,sy=ny*il;
        float op=1-expf(-q->op*h),fx=(x+.5f)/W+ox,fy=(y+.5f)/H+oy,R[3],S[3];
        see(Bs,sw,sh,fx+sx*q->bend*u/W+fc*.02f,fy+sy*q->bend*u/H,R);see(Bw,bw,bh,fx+sx*q->bendw*u/W,fy+sy*q->bendw*u/H,S);
        float d=(-sx*q->lx-sy*q->ly+il*q->lz);d=d<0?0:d;float sp=-sx*hx-sy*hy+il*hz;sp=sp<0?0:sp;sp*=sp;sp*=sp;sp*=sp;sp*=sp;sp*=sp;   /* ^32 */
        float md=q->moon*(q->amb+d*d)*(1+.7f*fc)+q->spec*sp*(1+1.6f*fc);
        /* light that has just arrived: the young ice, and lights running out from the root */
        float e=q->fresh*expf(-age*q->fall);const float*pu=Pu+8*I[j];if(I[j]>=0)for(int k=0;k<4;k++)if(pu[2*k+1]>0){float z=pu[2*k]-Gm[j];if(z>0)e+=pu[2*k+1]*expf(-z*3.2f);else{z*=22;e+=pu[2*k+1]*expf(-z*z);}}
        /* sparks: some crystals lie just so that they send the moon to the eye, a moment later others */
        float gl=0;if(q->glint>0){float cx=x*cell,cy=y*cell;int ci=(int)cx,cj=(int)cy;uint32_t z=hsh(ci*73856093u^cj*19349663u);if((z&63)==0&&I[j]>=0){float w=((z>>8)&4095)/4096.f*6.2832f-q->gphi;w-=6.2832f*floorf(w/6.2832f+.5f);float gx=cx-ci-.5f,gy=cy-cj-.5f;gl=q->glint*expf(-w*w*50-(gx*gx+gy*gy)*16)*(.3f+((z>>20)&255)/255.f)*b*thin*CL(h*2.5f,0,1);}}
        /* the first skin of ice is as thin as light is long */
        float fl[3]={0,0,0};if(q->film>0){float k=h/.20f;k=q->film*expf(-k*k)*(.4f+d)*(I[j]<0?.25f:1.f);float nm=(.10f+1.7f*h+.35f*fc)*6.2832f*2.62f;fl[0]=k*(1-cosf(nm/.63f));fl[1]=k*(1-cosf(nm/.53f));fl[2]=k*(1-cosf(nm/.45f));}
        float lit=(.06f+1.2f*h*(1-.25f*h))*(.7f+.3f*b);
        for(int k=0;k<3;k++){float c=R[k]*(1-op)*(k==0?.93f:k==1?.97f:1.f)+op*(S[k]*q->lamp*lit+md*(.08f+1.1f*h)*mo[k])+e*(.018f+1.1f*Hh[j]*Hh[j]*thin)*(k==0?.80f:k==1?.92f:1.f)*(.35f+1.1f*d)+(gl+fl[k])*mo[k];c+=(S[k]*.55f+.03f*mo[k]-c)*fog;o[k]=c*a;}
        o[3]=a;}
}
/* the ice laid over what is behind the pane */
void fr_over(const float*C,int W,int H,const float*B,int w,int h,float ox,float oy,float*L){
#pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){int j=y*W+x;const float*c=C+4*j;float*o=L+3*j,b[3];if(c[3]<.999f){if(w==W&&h==H&&ox==0&&oy==0){b[0]=B[3*j];b[1]=B[3*j+1];b[2]=B[3*j+2];}else see(B,w,h,(x+.5f)/W+ox,(y+.5f)/H+oy,b);}else b[0]=b[1]=b[2]=0;for(int k=0;k<3;k++)o[k]=c[k]+(1-c[3])*b[k];}
}
