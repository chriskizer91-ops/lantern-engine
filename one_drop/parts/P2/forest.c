// P2 final: the forest at full size. see forest.py.   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC forest.c -o forest.so -lm
// one call of see() finds out which triangle every point shows, light() works out its light. a frame is the mean of many such pictures, each through its own spot of the lens and at its own moment of the open shutter
#include "p2.c"
typedef struct{int8_t n[3];uint8_t kind;uint8_t c[3],ao;float u,v;} Af;                                    // direction, what it is, colour (root), open sky, place in the bark
typedef struct{const float*V;const Af*A;const int*F;int nv,nf;float r,mid[3];} MeshF;static MeshF Mf[2048];
void f_mesh(int i,const float*V,const Af*A,const int*F,int nv,int nf,float r,float mx,float my,float mz){Mf[i]=(MeshF){V,A,F,nv,nf,r,{mx,my,mz}};}
typedef struct{float kind,mesh,p[3],x[3],z[3],s,sky;} Tw;                                                  // 13 numbers: a twig on a tree
typedef struct{int sk[5];const Tw*t;int nt;float r,mid[3],bark;} Model;static Model Mo[256];
void f_model(int i,const int*sk,const Tw*t,int nt,float r,float mx,float my,float mz,float bark){Model m={{0},t,nt,r,{mx,my,mz},bark};for(int k=0;k<5;k++)m.sk[k]=sk[k];Mo[i]=m;}
typedef struct{float x,y,z,s,c,n;float tint[3];int model;int flag;float ph;} Tree;                          // place, size, turn (cos, sin), colour, which model, flag 1: stands in the photographs too, 2: throws no shadow
typedef struct{float M[12];float tint[3],sky;int mesh,flag,bark;float ph;} Inst;static Inst*Q_=0;static size_t nQ=0,cQ=0;
static inline float hf(unsigned a){return (hs(a*2654435761u+17u)>>8)*(1.f/16777216.f);}
// how strongly and how things move in the air: slow gusts that travel through the wood, and a quicker tremble
static inline void wind(float x,float y,float z,float ph,float t,float*a,float*b){float g=.55f+.45f*sinf(.11f*x+.07f*y-.55f*t);*a=g*(sinf(1.35f*t+.35f*x+.21f*y+.9f*z+ph)*.6f+sinf(2.9f*t+ph*5.1f)*.28f+sinf(5.3f*t+ph*11.f)*.10f);*b=g*(sinf(1.13f*t+.27f*x-.31f*y+ph*2.3f)*.6f+sinf(3.4f*t+ph*7.7f)*.28f+sinf(6.1f*t+ph*3.f)*.10f);}
// which things are to be drawn from here, and how finely. q[4]: distance (as metres per 2350 points of picture width per unit) at which a twig loses a step of fineness, q[4], q[5]: where the tree itself becomes simple. dith: 0…1, a different one for every picture of the frame, so that a change of fineness is a slow melt
size_t f_gather(const double*eye,const double*R,float fx,int w,int h,const Tree*T,int n,const float*q,float dith,float t,float sway,float ortho,float far_){nQ=0;float hw=w*.5f,hh=h*.5f;
 // two rounds: room first (the list may move while it grows), then the list itself, in a fixed order
 static int*lv=0;static size_t*of=0;static int cn=0;if(n>cn){cn=n;lv=realloc(lv,n*4);of=realloc(of,(n+1)*sizeof(size_t));}
 size_t tot=0;for(int i=0;i<n;i++){const Tree*e=T+i;const Model*m=Mo+e->model;float C=e->c*e->s,S=e->n*e->s;float cx=C*m->mid[0]-S*m->mid[1]+e->x-(float)eye[0],cy=S*m->mid[0]+C*m->mid[1]+e->y-(float)eye[1],cz=e->s*m->mid[2]+e->z-(float)eye[2],rr=m->r*e->s;float v[3];for(int a=0;a<3;a++)v[a]=cx*R[a*3]+cy*R[a*3+1]+cz*R[a*3+2];lv[i]=-1;of[i]=tot;
   if(ortho>0){float s=w/ortho;if(fabsf(v[0])-rr>hw/s||fabsf(v[1])-rr>hh/s)continue;}
   else{if(v[2]<-rr)continue;float zz=v[2]>0?v[2]:0,ex=hw/fx,ey=hh/fx;if(fabsf(v[0])>zz*ex+rr*sqrtf(1+ex*ex)||fabsf(v[1])>zz*ey+rr*sqrtf(1+ey*ey))continue;}
   float d=ortho>0?2350*ortho/w:sqrtf(cx*cx+cy*cy+cz*cz)*2350/fx/e->s;if(d>far_)continue;float u=fmodf(hf(i*7+1)+dith,1.f);int lev=0;for(int k=0;k<4;k++){float x=(d/q[3+k]-.88f)/.24f;if(x>u)lev=k+1;}lv[i]=lev;tot+=lev>=3?1:1+m->nt;}
 if(tot>cQ){cQ=tot*5/4;Q_=realloc(Q_,cQ*sizeof(Inst));}nQ=tot;
#pragma omp parallel for schedule(dynamic,8)
 for(int i=0;i<n;i++){if(lv[i]<0)continue;const Tree*e=T+i;const Model*m=Mo+e->model;Inst*o=Q_+of[i];float C=e->c*e->s,S=e->n*e->s;Inst b={{C,-S,0,e->x,S,C,0,e->y,0,0,e->s,e->z},{e->tint[0],e->tint[1],e->tint[2]},1,m->sk[lv[i]],e->flag,(int)m->bark,e->ph};*o++=b;if(lv[i]>=3)continue;
   for(int k=0;k<m->nt;k++,o++){const Tw*t_=m->t+k;float p[3]={C*t_->p[0]-S*t_->p[1]+e->x,S*t_->p[0]+C*t_->p[1]+e->y,e->s*t_->p[2]+e->z};float dx=p[0]-(float)eye[0],dy=p[1]-(float)eye[1],dz=p[2]-(float)eye[2];float z=dx*R[6]+dy*R[7]+dz*R[8];o->mesh=-1;float ex=.75f*e->s*t_->s;
     if(ortho<=0){if(z<-.3f)continue;float x_=dx*R[0]+dy*R[1]+dz*R[2],y_=dx*R[3]+dy*R[4]+dz*R[5];if(fabsf(x_)>z*hw/fx+ex*1.3f||fabsf(y_)>z*hh/fx+ex*1.2f)continue;}
     float dd=ortho>0?2350*ortho/w:sqrtf(dx*dx+dy*dy+dz*dz)*2350/fx/(e->s*t_->s),uu=fmodf(hf(i*911+k*13+5)+dith,1.f);int l=0;for(int a=0;a<3;a++)if((dd/q[a]-.86f)/.28f>uu)l=a+1;
     float X[3]={(e->c*t_->x[0]-e->n*t_->x[1]),(e->n*t_->x[0]+e->c*t_->x[1]),t_->x[2]},Z[3]={(e->c*t_->z[0]-e->n*t_->z[1]),(e->n*t_->z[0]+e->c*t_->z[1]),t_->z[2]};
     if(sway>0&&dd<260){float a,c_;wind(p[0],p[1],p[2],hf(k*31+i*3)*6.28f,t,&a,&c_);float am=sway*(t_->kind==1?.075f:t_->kind==3?.03f:t_->kind==4?.05f:.060f);float Y0[3]={Z[1]*X[2]-Z[2]*X[1],Z[2]*X[0]-Z[0]*X[2],Z[0]*X[1]-Z[1]*X[0]};if(t_->kind==1){for(int g=0;g<3;g++){float z0=Z[g];Z[g]+=am*(a*X[g]+c_*Y0[g]);X[g]-=am*a*z0;}}else for(int g=0;g<3;g++){float x0=X[g];X[g]+=am*(a*Z[g]+.6f*c_*Y0[g]);Z[g]-=am*a*x0;}}
     float l0=1/sqrtf(X[0]*X[0]+X[1]*X[1]+X[2]*X[2]);for(int g=0;g<3;g++)X[g]*=l0;float dt=X[0]*Z[0]+X[1]*Z[1]+X[2]*Z[2];for(int g=0;g<3;g++)Z[g]-=dt*X[g];l0=1/sqrtf(Z[0]*Z[0]+Z[1]*Z[1]+Z[2]*Z[2]+1e-12f);for(int g=0;g<3;g++)Z[g]*=l0;float Y[3]={Z[1]*X[2]-Z[2]*X[1],Z[2]*X[0]-Z[0]*X[2],Z[0]*X[1]-Z[1]*X[0]},s=e->s*t_->s;
     for(int g=0;g<3;g++){o->M[g*4]=X[g]*s;o->M[g*4+1]=Y[g]*s;o->M[g*4+2]=Z[g]*s;o->M[g*4+3]=p[g];o->tint[g]=t_->kind==1?1.f:e->tint[g];}o->sky=t_->sky;o->mesh=(int)t_->mesh+l;o->flag=e->flag;o->bark=(int)m->bark;}}
 // take out the empty ones
 size_t c=0;for(size_t i=0;i<nQ;i++){if(Q_[i].mesh<0)continue;if(c!=i)Q_[c]=Q_[i];c++;}nQ=c;return c;}
// one more thing (the ground)
void f_add(const float*M,int mesh,int flag,int bark){if(nQ+1>cQ){cQ=nQ+1000;Q_=realloc(Q_,cQ*sizeof(Inst));}Inst*o=Q_+nQ++;memcpy(o->M,M,48);o->tint[0]=o->tint[1]=o->tint[2]=1;o->sky=1;o->mesh=mesh;o->flag=flag;o->bark=bark;o->ph=0;}
typedef struct{float z;int i,t;} Vb;static Vb*Vt[16];static int vw=0,vh=0;
// what every point shows: distance, which copy, which triangle. sx sy: this picture's own spot within the points; lx ly: its spot of the lens (metres), foc: what is sharp
void f_see(const double*eye,const double*R,float fx,int w,int h,float sx,float sy,float lx,float ly,float foc,float ortho,float znear,float*Z,int*I,int*Tr){int nt=omp_get_max_threads();if(nt>16)nt=16;size_t N=(size_t)w*h;if(vw!=w||vh!=h){for(int i=0;i<16;i++){free(Vt[i]);Vt[i]=0;}vw=w;vh=h;}for(int i=0;i<nt;i++)if(!Vt[i])Vt[i]=malloc(N*sizeof(Vb));
 double E[3];for(int a=0;a<3;a++)E[a]=eye[a]+lx*R[a]+ly*R[3+a];float hw=w*.5f-sx+(ortho>0?0:lx*fx/foc),hh=h*.5f-sy-(ortho>0?0:ly*fx/foc);int used=0;
#pragma omp parallel num_threads(nt)
 {int me=omp_get_thread_num();Vb*B_=Vt[me];
#pragma omp atomic
  used++;
  for(size_t i=0;i<N;i++){B_[i].z=1e9f;B_[i].i=-1;}float*P=0;int cap=0;
#pragma omp for schedule(dynamic,64)
  for(size_t k=0;k<nQ;k++){const Inst*q=Q_+k;const MeshF*M=Mf+q->mesh;const float*m=q->M;if(M->nv>cap){cap=M->nv*5/4;P=realloc(P,cap*12);}
    float B[12];for(int a=0;a<3;a++){for(int b=0;b<3;b++)B[a*4+b]=R[a*3]*m[b]+R[a*3+1]*m[4+b]+R[a*3+2]*m[8+b];B[a*4+3]=R[a*3]*(m[3]-E[0])+R[a*3+1]*(m[7]-E[1])+R[a*3+2]*(m[11]-E[2]);}
    if(ortho>0){float s=w/ortho;for(int a=0;a<M->nv;a++){const float*p=M->V+3*a;P[3*a]=hw+s*(B[0]*p[0]+B[1]*p[1]+B[2]*p[2]+B[3]);P[3*a+1]=hh-s*(B[4]*p[0]+B[5]*p[1]+B[6]*p[2]+B[7]);P[3*a+2]=B[8]*p[0]+B[9]*p[1]+B[10]*p[2]+B[11];}}
    else for(int a=0;a<M->nv;a++){const float*p=M->V+3*a;float x=B[0]*p[0]+B[1]*p[1]+B[2]*p[2]+B[3],y=B[4]*p[0]+B[5]*p[1]+B[6]*p[2]+B[7],z=B[8]*p[0]+B[9]*p[1]+B[10]*p[2]+B[11];float i_=z>znear?1/z:0;P[3*a]=hw+x*i_*fx;P[3*a+1]=hh-y*i_*fx;P[3*a+2]=z>znear?i_:-1;}      // for the lens: 1/z
    for(int t=0;t<M->nf;t++){const int*F=M->F+3*t;const float*a=P+3*F[0],*b=P+3*F[1],*d=P+3*F[2];if(ortho<=0&&(a[2]<0||b[2]<0||d[2]<0))continue;
      float x0=fminf(a[0],fminf(b[0],d[0])),x1=fmaxf(a[0],fmaxf(b[0],d[0])),y0=fminf(a[1],fminf(b[1],d[1])),y1=fmaxf(a[1],fmaxf(b[1],d[1]));if(!(x1>=0&&y1>=0&&x0<w&&y0<h))continue;int i0=(int)ceilf(x0-.5f),i1=(int)floorf(x1-.5f),j0=(int)ceilf(y0-.5f),j1=(int)floorf(y1-.5f);if(i0>i1||j0>j1)continue;if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=w)i1=w-1;if(j1>=h)j1=h-1;if(i0>i1||j0>j1)continue;
      float ar=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]);if(fabsf(ar)<1e-12f)continue;float ia=1/ar;float ax=(d[1]-a[1])*ia,ay=-(d[0]-a[0])*ia,bx=-(b[1]-a[1])*ia,by=(b[0]-a[0])*ia;
      for(int j=j0;j<=j1;j++){float py=j+.5f-a[1];Vb*o=B_+(size_t)j*w;for(int i=i0;i<=i1;i++){float px=i+.5f-a[0];float w1=px*ax+py*ay,w2=px*bx+py*by;if(w1<0||w2<0||w1+w2>1)continue;float iz=a[2]+w1*(b[2]-a[2])+w2*(d[2]-a[2]),z=ortho>0?iz:1/iz;if(z>=o[i].z)continue;o[i].z=z;o[i].i=(int)k;o[i].t=t;}}}}
  free(P);}
#pragma omp parallel for schedule(static)
 for(size_t i=0;i<N;i++){int b=0;float z=Vt[0][i].z;for(int t=1;t<used;t++)if(Vt[t][i].z<z){z=Vt[t][i].z;b=t;}Z[i]=z;if(I){I[i]=Vt[b][i].i;Tr[i]=Vt[b][i].t;}}}
// ------------------------------------------------------------------ light
typedef struct{const uint8_t*p[12];int w[12],h[12],n;float mm;} Tex;static Tex Tx[16];static float LIN[256];      // four bytes a point: linear colour as root, height
void f_tex(int i,int lev,const uint8_t*p,int w,int h,float mm){Tx[i].p[lev]=p;Tx[i].w[lev]=w;Tx[i].h[lev]=h;if(lev+1>Tx[i].n)Tx[i].n=lev+1;Tx[i].mm=mm;for(int k=0;k<256;k++)LIN[k]=(k/255.f)*(k/255.f);}
static inline void tap(const Tex*t,float u,float v,float foot,float*o){float l=log2f(fmaxf(foot/t->mm,1.f));int L=(int)(l+.35f);if(L>=t->n)L=t->n-1;float s=1/(t->mm*(1<<L));u*=s;v*=s;int w=t->w[L],h=t->h[L];u-=.5f;v-=.5f;float fu=floorf(u),fv=floorf(v);int i=(int)fu,j=(int)fv;u-=fu;v-=fv;i=((i%w)+w)%w;j=((j%h)+h)%h;int i1=i+1==w?0:i+1,j1=j+1==h?0:j+1;const uint8_t*a=t->p[L]+4*((size_t)j*w+i),*b=t->p[L]+4*((size_t)j*w+i1),*c=t->p[L]+4*((size_t)j1*w+i),*d=t->p[L]+4*((size_t)j1*w+i1);for(int k=0;k<3;k++)o[k]=(LIN[a[k]]*(1-u)+LIN[b[k]]*u)*(1-v)+(LIN[c[k]]*(1-u)+LIN[d[k]]*u)*v;o[3]=((a[3]*(1-u)+b[3]*u)*(1-v)+(c[3]*(1-u)+d[3]*u)*v)*(1/255.f);}
static struct{const float*d;double e[12];float X;int h,w;} Sc[4];static int nSc=0;
void f_sun(int i,const float*d,const double*e,float X,int h,int w){Sc[i].d=d;for(int k=0;k<12;k++)Sc[i].e[k]=e[k];Sc[i].X=X;Sc[i].h=h;Sc[i].w=w;if(i+1>nSc)nSc=i+1;}
void f_nosun(void){nSc=0;}
// does the sun see this place? the finest of the maps that knows it answers. a, b: a small push aside (metres), so that many pictures together give the soft edge of a sun that is a disc
static inline float sees1(const float*p,float ra,float rb,int g0,int g1,float reach){for(int g=g0;g<g1;g++){const double*E=Sc[g].e;float a=p[0]-E[0],b=p[1]-E[1],c=p[2]-E[2];float s=Sc[g].w/Sc[g].X,px=Sc[g].w*.5f+(a*E[3]+b*E[4]+c*E[5]+ra)*s,py=Sc[g].h*.5f-(a*E[6]+b*E[7]+c*E[8]+rb)*s,d=a*E[9]+b*E[10]+c*E[11];if(px<2||py<2||px>=Sc[g].w-2||py>=Sc[g].h-2)continue;float D=Sc[g].d[(size_t)(int)py*Sc[g].w+(int)px];return d<D+.7f/s||d>D+reach?1.f:0.f;}return 1.f;}
// map 0 and 1: what throws shadows far (six trees in ten) · map 2: every tree, but only for its own leaves (12 m)
static inline float sees(const float*p,const float*n,float ra,float rb,float bias){return nSc<3?sees1(p,ra,rb,0,nSc,1e9f):sees1(p,ra,rb,2,3,12.f)*sees1(p,ra,rb,0,2,1e9f);}
typedef struct{float sun[3],sky[3],thru[3],glow[3];float ao0,t,wet,moss,pad;} Lf;
static inline float sm(float a,float b,float x){return ss(a,b,x);}
// light on what f_see() saw, the mist in front of it laid over: linear light, and flags (1: stands in the photographs too)
void f_light(const double*eye,const double*R,float fx,int w,int h,float sx,float sy,float lx,float ly,float foc,const float*Z,const int*I,const int*Tr,const double*sun,const Lf*L,unsigned seed,int seq,const float*F,const float*T,int gx,int gy,int nz,float lz0,float dl,float z1,float*O,uint8_t*G){
 double E[3];for(int a=0;a<3;a++)E[a]=eye[a]+lx*R[a]+ly*R[3+a];float hw=w*.5f-sx+lx*fx/foc,hh=h*.5f-sy-ly*fx/foc;float S[3]={(float)sun[0],(float)sun[1],(float)sun[2]};
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){size_t id=(size_t)j*w+i;float*o=O+3*id;float z=Z[id];G[id]=0;float m[4];float zc=z>1e8f?1e8f:z;at_depth(F,T,gx,gy,nz,lz0,1/dl,z1,(i+.5f+sx*0)/w,(j+.5f+sy*0)/h,zc,m);if(z>1e8f){for(int k=0;k<3;k++)o[k]=m[k];G[id]=2;continue;}
   const Inst*q=Q_+I[id];const MeshF*M=Mf+q->mesh;const int*Fc=M->F+3*Tr[id];const float*mm=q->M;G[id]=q->flag&1;unsigned rs=hs((unsigned)(id*31u)+seed*7919u);
   float P[3][3];for(int a=0;a<3;a++){const float*v=M->V+3*Fc[a];for(int k=0;k<3;k++)P[a][k]=mm[k*4]*v[0]+mm[k*4+1]*v[1]+mm[k*4+2]*v[2]+mm[k*4+3]-(float)E[k];}
   float X=(i+.5f-hw)/fx,Y=(hh-j-.5f)/fx,d[3];for(int k=0;k<3;k++)d[k]=X*R[k]+Y*R[3+k]+R[6+k];
   float e1[3],e2[3],pv[3],qv[3];for(int k=0;k<3;k++){e1[k]=P[1][k]-P[0][k];e2[k]=P[2][k]-P[0][k];}
   pv[0]=d[1]*e2[2]-d[2]*e2[1];pv[1]=d[2]*e2[0]-d[0]*e2[2];pv[2]=d[0]*e2[1]-d[1]*e2[0];float dt=e1[0]*pv[0]+e1[1]*pv[1]+e1[2]*pv[2];float id_=fabsf(dt)>1e-20f?1/dt:0;float b1=-(P[0][0]*pv[0]+P[0][1]*pv[1]+P[0][2]*pv[2])*id_;qv[0]=-(P[0][1]*e1[2]-P[0][2]*e1[1]);qv[1]=-(P[0][2]*e1[0]-P[0][0]*e1[2]);qv[2]=-(P[0][0]*e1[1]-P[0][1]*e1[0]);float b2=(d[0]*qv[0]+d[1]*qv[1]+d[2]*qv[2])*id_;b1=cl(b1,0,1);b2=cl(b2,0,1-b1);float b0=1-b1-b2;
   const Af*A0=M->A+Fc[0],*A1=M->A+Fc[1],*A2=M->A+Fc[2];float p[3],n[3],nl_[3],al[3];for(int k=0;k<3;k++){p[k]=(float)E[k]+z*d[k];nl_[k]=b0*A0->n[k]+b1*A1->n[k]+b2*A2->n[k];float c=(b0*A0->c[k]+b1*A1->c[k]+b2*A2->c[k])*(1/255.f);al[k]=c*c*q->tint[k];}
   for(int k=0;k<3;k++)n[k]=mm[k*4]*nl_[0]+mm[k*4+1]*nl_[1]+mm[k*4+2]*nl_[2];float ln=1/sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]+1e-12f);for(int k=0;k<3;k++)n[k]*=ln;
   float dl_=1/sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);float vd=-(n[0]*d[0]+n[1]*d[1]+n[2]*d[2])*dl_;int kind=A0->kind;float ao=(b0*A0->ao+b1*A1->ao+b2*A2->ao)*(1/255.f)*q->sky;float foot=z/fx;float rough=1,cav=1;
   if(kind==0||kind==3){if(vd<0){vd=-vd;for(int k=0;k<3;k++)n[k]=-n[k];}}else if(vd<0){vd=-vd;for(int k=0;k<3;k++)n[k]=-n[k];}
   if(kind==0){float u=b0*A0->u+b1*A1->u+b2*A2->u,v=b0*A0->v+b1*A1->v+b2*A2->v;const Tex*t=Tx+q->bark;float c[4],cu[4],cv[4];float mg=1.f;u=u*mg+q->ph*7.3f;v=v*mg+q->ph*3.1f;tap(t,u,-v,foot,c);float e=fmaxf(foot,.004f);tap(t,u+e,-v,foot,cu);tap(t,u,-(v+e),foot,cv);
     // tangents from the triangle itself
     float du1=A1->u-A0->u,dv1=A1->v-A0->v,du2=A2->u-A0->u,dv2=A2->v-A0->v,D=du1*dv2-du2*dv1;if(fabsf(D)>1e-12f){D=1/D;float tu[3],tv[3];for(int k=0;k<3;k++){tu[k]=(e1[k]*dv2-e2[k]*dv1)*D;tv[k]=(e2[k]*du1-e1[k]*du2)*D;}float a=1/sqrtf(tu[0]*tu[0]+tu[1]*tu[1]+tu[2]*tu[2]+1e-9f),b=1/sqrtf(tv[0]*tv[0]+tv[1]*tv[1]+tv[2]*tv[2]+1e-9f);float bh=.030f*(1-sm(.010f,.05f,foot)*.6f)/e;float gu=(cu[3]-c[3])*bh,gv=(cv[3]-c[3])*bh;gu=cl(gu,-1.6f,1.6f);gv=cl(gv,-1.6f,1.6f);for(int k=0;k<3;k++)n[k]-=gu*tu[k]*a+gv*tv[k]*b;float l=1/sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]);for(int k=0;k<3;k++)n[k]*=l;}
     cav=.45f+1.1f*c[3];float g=n3(p[0]*1.3f,p[1]*1.3f,p[2]*.7f),g2=n3(p[0]*5.f+9,p[1]*5.f,p[2]*4.f);float hz=mm[10]>0?b0*A0->v+b1*A1->v+b2*A2->v:9;float ms=L->moss*cl(.55f*expf(-hz/1.2f)+.30f*(-.35f*n[0]-.8f*n[1])+.35f*g+.25f*g2+.35f*n[2]-.10f,0,1);for(int k=0;k<3;k++){static const float mo[3]={.050f,.070f,.012f};al[k]=c[k]*(al[k]*4.f)*(.85f+.35f*g)*(1-ms)+mo[k]*ms*(.6f+.8f*c[3]);}rough=.8f;}
   else if(kind==3){float c[4],c2[4];tap(Tx+8,p[0],p[1],foot,c);tap(Tx+9,p[0]*.94f+3,p[1]*.94f+1,foot,c2);float g=sm(-.25f,.25f,n3(p[0]*.9f,p[1]*.9f,4.f)),mo=sm(.05f,.55f,n3(p[0]*.33f,p[1]*.33f,9.f)+.5f*n3(p[0]*1.7f,p[1]*1.7f,2.f)+.12f);float g3=n3(p[0]*7.f,p[1]*7.f,1.f);for(int k=0;k<3;k++){static const float a[3]={.50f,.42f,.40f},b[3]={.17f,.15f,.16f},m_[3]={.036f,.050f,.010f};al[k]=(c[k]*a[k]*(1-g)+c2[k]*b[k]*g)*(1-mo)+m_[k]*mo*(1+.5f*g3);}float fk=sm(.02f,.10f,foot);static const float und[3]={.014f,.020f,.009f};for(int k=0;k<3;k++)al[k]+=(und[k]*(1+.6f*g)-al[k])*fk*.85f;ao=.8f-.35f*fk;}
   float nl=n[0]*S[0]+n[1]*S[1]+n[2]*S[2];float r0=rn(&rs)+seq*.7548777f,r1=rn(&rs)+seq*.5698403f;r0-=floorf(r0)+.5f;r1-=floorf(r1)+.5f;float spread=kind==0||kind==3?.22f:.13f;float pp[3];float bias=kind==1||kind==4||kind==2?.05f:.03f;for(int k=0;k<3;k++)pp[k]=p[k]+n[k]*(kind==0?.03f:0)+S[k]*bias;float v=0;if(!((kind==0||kind==3)&&nl<=0)){static const float of[4][2]={{-.25f,-.10f},{.10f,-.25f},{.25f,.10f},{-.10f,.25f}};for(int g=0;g<4;g++)v+=sees(pp,n,(r0*.5f+of[g][0])*spread*2,(r1*.5f+of[g][1])*spread*2,.0f);v*=.25f;}
   ao=L->ao0+(1-L->ao0)*cl(ao,0,1);float up=.60f+.40f*n[2],side=.5f+.5f*(n[0]*S[0]+n[1]*S[1]);side*=side;float hz[3]={-d[0]*dl_+S[0],-d[1]*dl_+S[1],-d[2]*dl_+S[2]};float hl=1/sqrtf(hz[0]*hz[0]+hz[1]*hz[1]+hz[2]*hz[2]+1e-9f),nh=(n[0]*hz[0]+n[1]*hz[1]+n[2]*hz[2])*hl;if(nh<0)nh=0;float fr=.04f+.5f*powf(1-cl(vd,0,1),5.f);
   for(int k=0;k<3;k++){float a=al[k],e;
     if(kind==1||kind==2||kind==4){float f=nl>0?nl:0,b=nl<0?-nl:0;float th=kind==2?.42f*(k==0?.9f:1.f):kind==4?L->thru[k]*.35f:L->thru[k];e=v*L->sun[k]*(a*.42f*f+a*th*(.80f*b+.14f))*(kind==2?(k==2?.80f:k==1?.50f:.52f):1.f);e+=a*(L->sky[k]*up+L->glow[k]*(side+.25f))*ao*(kind==2?1.45f:1.f);if(kind!=2){float nh8=nh*nh;nh8*=nh8;nh8*=nh8;e+=(v*nh8*nh8*L->sun[k]*.05f*(nl>0)+L->sky[k]*.35f*ao*up)*fr*L->wet*(kind==4?.4f:1.f);}}
     else{e=v*L->sun[k]*a*(nl>0?nl:0)*(kind==0?.55f:.40f)+a*(L->sky[k]*up+L->glow[k]*side*1.6f)*ao*cav;if(kind==0){float s4=nh*nh;s4*=s4;e+=(v*s4*s4*L->sun[k]*.02f+L->sky[k]*.10f*cav)*fr;}}
     o[k]=e*m[3]+m[k];}(void)rough;}}
// adds a picture into the sum. J Zp ok: the photographs of this moment and how sure each point is · wp near and far: how much of them is still there. mine wins where it stands in front and is not in the photographs itself
void f_sum(int w,int h,const float*O,const float*Z,const uint8_t*G,const float*J,const float*Zp,const float*ok,const float*wp,float gain,float*A){
#pragma omp parallel for
 for(size_t i=0;i<(size_t)w*h;i++){float k=0;if(J){k=ok[i]*wp[i];if(k>0&&Z[i]<1e8f&&!(G[i]&1)&&Z[i]<Zp[i]*.97f-1.2f)k=0;}for(int c=0;c<3;c++)A[3*i+c]+=gain*(k>0?O[3*i+c]*(1-k)+J[3*i+c]*k:O[3*i+c]);}}

// the photographs, moved to another place, their leaves and hanging flowers moving in the air (S: 0…200 how much, 255 water), the brook's mirror picture running. see carry() in p2.c. t: seconds, am: how much of all this
void carry2(const double*ke,const double*kR,double kf,int kw,int kh,const float*D,const float*C,const uint8_t*S,float t,float am,const double*e,const double*R,double f,int w,int h,float edge,float*O,float*Z,float*G){size_t N=(size_t)w*h;
#pragma omp parallel for
 for(size_t i=0;i<N;i++){Z[i]=1e9f;G[i]=0;}
 float*P=malloc((size_t)kw*kh*12),*Cw=0;
 if(S&&am>0){Cw=malloc((size_t)kw*kh*16);memcpy(Cw,C,(size_t)kw*kh*16);}
#pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<kh;j++)for(int i=0;i<kw;i++){size_t q=(size_t)j*kw+i;float d=D[q],ii=i==0?-.6f:i==kw-1?kw+.6f:i+.5f,jj=j==0?-.6f:j==kh-1?kh+.6f:j+.5f,x=(ii/kw-.5f)/kf*d,y=(.5f*kh-jj)/kw/kf*d;double W[3];for(int k=0;k<3;k++)W[k]=ke[k]+x*kR[k]+y*kR[3+k]+d*kR[6+k];
   if(S&&am>0&&S[q]){if(S[q]==255){float X=(float)W[0],Y=(float)W[1];float a=n3(X*7.f+3,Y*4.5f-t*1.1f,t*.55f)+.6f*n3(X*17.f,Y*11.f-t*2.1f,t*.9f+7),b=n3(X*6.f+40,Y*4.f-t*1.f,t*.5f+20);float s=am*.0042f*(float)kf*kw;float u=i+b*s*.45f,v=j+a*s;int i0=(int)floorf(u),j0=(int)floorf(v);if(i0>=0&&j0>=0&&i0<kw-1&&j0<kh-1){float fu=u-i0,fv=v-j0;size_t b0=(size_t)j0*kw+i0;if(S[b0]==255&&S[b0+1]==255&&S[b0+kw]==255&&S[b0+kw+1]==255)for(int k=0;k<4;k++)Cw[4*q+k]=(C[4*b0+k]*(1-fu)+C[4*b0+4+k]*fu)*(1-fv)+(C[4*(b0+kw)+k]*(1-fu)+C[4*(b0+kw)+4+k]*fu)*fv;}}
     else{float a,b;wind((float)W[0],(float)W[1],(float)W[2],.7f*sinf((float)W[0]*2.1f+(float)W[1]*1.7f+(float)W[2]*1.3f),t,&a,&b);float s=am*S[q]*(1/200.f)*.030f;for(int k=0;k<3;k++)W[k]+=s*(a*kR[k]+.45f*b*kR[3+k]);}}
   double p[3]={W[0]-e[0],W[1]-e[1],W[2]-e[2]};float X=p[0]*R[0]+p[1]*R[1]+p[2]*R[2],Y=p[0]*R[3]+p[1]*R[4]+p[2]*R[5],z=p[0]*R[6]+p[1]*R[7]+p[2]*R[8];float*o=P+3*q;if(z>.2f){o[0]=w*.5f+X/z*f*w;o[1]=h*.5f-Y/z*f*w;o[2]=z;}else o[2]=-1;}
 const float*CC=Cw?Cw:C;int nt=omp_get_max_threads()*4;
#pragma omp parallel for schedule(dynamic,1)
 for(int me=0;me<nt;me++){int Y0=h*(long)me/nt,Y1=h*(long)(me+1)/nt;
  for(int j=0;j<kh-1;j++)for(int i=0;i<kw-1;i++){size_t q=(size_t)j*kw+i;const float*p0=P+3*q,*p1=p0+3,*p2=P+3*(q+kw),*p3=p2+3;float y0=fminf(fminf(p0[1],p1[1]),fminf(p2[1],p3[1])),y1=fmaxf(fmaxf(p0[1],p1[1]),fmaxf(p2[1],p3[1]));if(y1<Y0||y0>=Y1)continue;if(p0[2]<0||p1[2]<0||p2[2]<0||p3[2]<0)continue;float lo=fminf(fminf(p0[2],p1[2]),fminf(p2[2],p3[2])),hi=fmaxf(fmaxf(p0[2],p1[2]),fmaxf(p2[2],p3[2]));size_t id[4]={q,q+1,q+kw,q+kw+1};float ext=fmaxf(fmaxf(fabsf(p1[0]-p0[0]),fabsf(p3[0]-p2[0])),fmaxf(fabsf(p2[1]-p0[1]),fabsf(p3[1]-p1[1])))*kw/(float)w,g=lo/hi<edge||(ext>2.2f&&lo/hi<.94f)?.02f:1.f,fl=cl((ext-1.5f)/.9f,0,1);float far[4]={0,0,0,0};
   if(g<1){float hd=0,n=0;for(int v=0;v<4;v++)hd=fmaxf(hd,D[id[v]]);hd*=.8f;for(int v=-8;v<=8;v+=2)for(int u=-8;u<=8;u+=2){int y=j+v,x=i+u;if(x<0||y<0||x>=kw||y>=kh)continue;size_t m=(size_t)y*kw+x;if(D[m]<hd)continue;float k_=1.f/(6+u*u+v*v);n+=k_;for(int k=0;k<4;k++)far[k]+=k_*CC[4*m+k];}
     if(n>0)for(int k=0;k<4;k++)far[k]/=n;else for(int k=0;k<4;k++)far[k]=CC[4*id[0]+k];}      // over an edge: the calm of what lies behind goes on, the edge itself (where near and far are mixed in one point) is not drawn out
   for(int t_=0;t_<2;t_++){size_t a_=t_?id[3]:id[0],b_=t_?id[2]:id[1],d_=t_?id[1]:id[2];const float*a=P+3*a_,*b=P+3*b_,*d=P+3*d_;float x0=fminf(a[0],fminf(b[0],d[0])),x1=fmaxf(a[0],fmaxf(b[0],d[0])),yy0=fminf(a[1],fminf(b[1],d[1])),yy1=fmaxf(a[1],fmaxf(b[1],d[1]));int i0=(int)ceilf(x0-.5f),i1=(int)floorf(x1-.5f),j0=(int)ceilf(yy0-.5f),j1=(int)floorf(yy1-.5f);if(i0<0)i0=0;if(j0<Y0)j0=Y0;if(i1>=w)i1=w-1;if(j1>=Y1)j1=Y1-1;if(i0>i1||j0>j1)continue;float ar=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]);if(fabsf(ar)<1e-12f)continue;float ia=1/ar;const float*Ca=CC+4*a_,*Cb=CC+4*b_,*Cd=CC+4*d_;
     for(int y=j0;y<=j1;y++)for(int x=i0;x<=i1;x++){float px=x+.5f,py=y+.5f;float w1=((px-a[0])*(d[1]-a[1])-(py-a[1])*(d[0]-a[0]))*ia,w2=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))*ia,w0=1-w1-w2;if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;float z=g<1?hi*1.02f:w0*a[2]+w1*b[2]+w2*d[2];size_t o=(size_t)y*w+x;if(z>=Z[o])continue;Z[o]=z;G[o]=g;float F_=g<1?fl:0;for(int k=0;k<4;k++)O[4*o+k]=F_*far[k]+(1-F_)*(w0*Ca[k]+w1*Cb[k]+w2*Cd[k]);}}}}
 free(P);free(Cw);}

// what the land painter needs to know of a tree it meets: distance, direction, colour (as a factor, 128 = 1), how much sun, how much sky. see fland.py
void f_gbuf(const double*eye,const double*R,float fx,int w,int h,float sx,float sy,const float*Z,const int*I,const int*Tr,const double*sun,float reach,int seq,float*z_,uint8_t*O){float hw=w*.5f-sx,hh=h*.5f-sy;
#pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){size_t id=(size_t)j*w+i;float z=Z[id];uint8_t*o=O+8*id;if(z>1e8f){z_[id]=0;continue;}const Inst*q=Q_+I[id];const MeshF*M=Mf+q->mesh;const int*Fc=M->F+3*Tr[id];const float*mm=q->M;float P[3][3];for(int a=0;a<3;a++){const float*v=M->V+3*Fc[a];for(int k=0;k<3;k++)P[a][k]=mm[k*4]*v[0]+mm[k*4+1]*v[1]+mm[k*4+2]*v[2]+mm[k*4+3]-(float)eye[k];}
  float X=(i+.5f-hw)/fx,Y=(hh-j-.5f)/fx,d[3];for(int k=0;k<3;k++)d[k]=X*R[k]+Y*R[3+k]+R[6+k];float dl=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);
  const Af*A0=M->A+Fc[0],*A1=M->A+Fc[1],*A2=M->A+Fc[2];float n[3],nl[3],p[3];for(int k=0;k<3;k++){nl[k]=(A0->n[k]+A1->n[k]+A2->n[k]);p[k]=(float)eye[k]+z*d[k];}for(int k=0;k<3;k++)n[k]=mm[k*4]*nl[0]+mm[k*4+1]*nl[1]+mm[k*4+2]*nl[2];float ln=1/sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]+1e-12f);for(int k=0;k<3;k++)n[k]*=ln;
  float cx=p[0]-mm[3],cy=p[1]-mm[7];(void)cx;(void)cy;float S[3]={(float)sun[0],(float)sun[1],(float)sun[2]};if(n[0]*d[0]+n[1]*d[1]+n[2]*d[2]>0&&A0->kind==0)for(int k=0;k<3;k++)n[k]=-n[k];
  float v=0;unsigned rs=hs((unsigned)(id*31u)+7919u);float r0=rn(&rs)+seq*.7548777f,r1=rn(&rs)+seq*.5698403f;r0-=floorf(r0)+.5f;r1-=floorf(r1)+.5f;float pp[3];for(int k=0;k<3;k++)pp[k]=p[k]+S[k]*.5f;static const float of[4][2]={{-.25f,-.10f},{.10f,-.25f},{.25f,.10f},{-.10f,.25f}};for(int g=0;g<4;g++)v+=sees1(pp,(r0*.5f+of[g][0])*.7f,(r1*.5f+of[g][1])*.7f,3,4,reach);
  float lum=0;for(int k=0;k<3;k++){float c=(A0->c[k]+A1->c[k]+A2->c[k])*(1/765.f);lum+=c*c*(k==1?.6f:.2f);}float a=(A0->ao+A1->ao+A2->ao)*(1/765.f)*q->sky;z_[id]=z*dl;for(int k=0;k<3;k++)o[k]=(uint8_t)(int8_t)cl(n[k]*127,-127,127);o[3]=(uint8_t)(v*.25f*255);o[4]=(uint8_t)(cl(a,0,1)*255);o[5]=A0->kind;o[6]=(uint8_t)cl(128*q->tint[0]*(A0->kind==0?.7f:lum/.062f),0,255);o[7]=(uint8_t)cl(128*(q->tint[0]/q->tint[2]),0,255);}}
