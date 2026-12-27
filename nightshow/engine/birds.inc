// ---------- birds: a body, two wings with real feathers, a tail.  P: x y z | dir (its length = how much of it is there) | size | r g b | flap
struct BV{float f,r,u,a,b,k;};            // forward right up, two numbers of its own (along, across), kind: 0 feather 1 cover 2 body 3 tail
static vector<float>BT,BZ,BA;
static inline BV mk(float f,float r,float u,float a,float b,float k){BV v={f,r,u,a,b,k};return v;}
struct BMesh{vector<BV>v;vector<int>t;};
static void quadstrip(BMesh&m,const BV*l,const BV*r,int n){int o=m.v.size();for(int i=0;i<n;i++){m.v.push_back(l[i]);m.v.push_back(r[i]);}for(int i=0;i<n-1;i++){int a=o+i*2;int q[6]={a,a+1,a+2,a+1,a+3,a+2};m.t.insert(m.t.end(),q,q+6);}}
static void feather(BMesh&m,const float*B,const float*D,const float*N,float len,float w,float kind,int lod){ // base, direction, side
  static const float T0[6]={0,.18,.55,.82,.94,1.f},W0[6]={.55f,.85f,1.f,.86f,.56f,.10f};static const float T1[3]={0,.6f,1.f},W1[3]={.8f,1.f,.25f};int n=lod?3:6;const float*T=lod?T1:T0,*W=lod?W1:W0;BV l[6],r[6];for(int i=0;i<n;i++){float t=T[i]*len,q=W[i]*w;l[i]=mk(B[0]+D[0]*t-N[0]*q,B[1]+D[1]*t-N[1]*q,B[2]+D[2]*t-N[2]*q,T[i],-1,kind);r[i]=mk(B[0]+D[0]*t+N[0]*q,B[1]+D[1]*t+N[1]*q,B[2]+D[2]*t+N[2]*q,T[i],1,kind);}quadstrip(m,l,r,n);}
static void nrm(float*a){float l=1/sqrtf(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]+1e-12f);a[0]*=l;a[1]*=l;a[2]*=l;}
// the pose of one moment.  forward x, right y, up z
static void birdmesh(BMesh&m,float ph,int lod){
  m.v.clear();m.t.clear();float s=sinf(ph);float a=s*.66f+.16f,b=sinf(ph-.75f)*.80f+.02f,d=sinf(ph-1.30f)*.95f-.10f,fold=.5f-.5f*sinf(ph-.35f+1.5708f);   // fold: on the way up the hand is drawn in
  for(int sd=-1;sd<=1;sd+=2){float S[3]={.10f,sd*.055f,.015f},e[3]={.16f,sd*cosf(a),sinf(a)},w[3]={-.06f-.14f*fold,sd*cosf(b),sinf(b)},h[3]={-.42f-.30f*fold,sd*cosf(d),sinf(d)};nrm(e);nrm(w);nrm(h);float E[3],W[3],T[3];for(int k=0;k<3;k++){E[k]=S[k]+e[k]*.30f;W[k]=E[k]+w[k]*.32f;T[k]=W[k]+h[k]*.30f;}
    // the hand's feathers: from straight back to straight out
    int np=lod>1?0:lod?4:10,ns=lod>1?0:lod?4:10,nt=lod>1?0:lod?2:5;
    for(int i=0;i<np;i++){float t=np>1?i/(float)(np-1):0;float B[3],D[3],N[3];for(int k=0;k<3;k++)B[k]=W[k]+(T[k]-W[k])*t*.95f;float o=.10f+.90f*powf(t,.85f);D[0]=-1.f*(1-o)+h[0]*o-.12f;D[1]=h[1]*o+sd*.14f*(1-o);D[2]=h[2]*o+w[2]*.14f*(1-o);nrm(D);float len=.265f+.20f*sinf(t*2.2f+.25f)-.02f*t,wd=lod?.085f:.030f;
      // side vector lies in the wing's own plane
      float up[3]={0,-sd*h[2],sd*h[1]*sd};up[1]=-h[2]*sd*sd;up[2]=fabsf(h[1]);float pl[3]={up[1]*D[2]-up[2]*D[1],up[2]*D[0]-up[0]*D[2],up[0]*D[1]-up[1]*D[0]};nrm(pl);for(int k=0;k<3;k++)N[k]=pl[k];B[2]-=.0025f*i;feather(m,B,D,N,len,wd,0,lod);}
    for(int i=0;i<ns;i++){float t=(i+.3f)/ns;float B[3],D[3],N[3];for(int k=0;k<3;k++)B[k]=E[k]+(W[k]-E[k])*t;D[0]=-1;D[1]=sd*(.02f+.14f*t);D[2]=w[2]*.06f;nrm(D);N[0]=0;N[1]=w[1];N[2]=w[2];nrm(N);B[2]-=.0015f*i+.004f;feather(m,B,D,N,.235f+.035f*t,lod?.055f:.0245f,0,lod);}
    for(int i=0;i<nt;i++){float t=(i+.4f)/nt;float B[3],D[3],N[3];for(int k=0;k<3;k++)B[k]=S[k]+(E[k]-S[k])*t;D[0]=-1;D[1]=0;D[2]=0;N[0]=0;N[1]=e[1];N[2]=e[2];nrm(N);B[2]-=.006f;feather(m,B,D,N,.24f,lod?.09f:.038f,0,lod);}
    // the small feathers over the bones: a smooth curved skin with a thick front edge
    const float*J[4]={S,E,W,T};float fr[4]={.030f,.040f,.034f,.004f},bk[4]={.13f,.125f,.115f,.045f},th[4]={.018f,.016f,.012f,.003f};if(lod>1){bk[0]=.25f;bk[1]=.26f;bk[2]=.30f;bk[3]=.20f;}
    BV A[7],Bq[7],Cq[7],Dq[7];int n=0;for(int g=0;g<3;g++)for(int q=0;q<(g==2?3:2);q++){float t=q*.5f;float P0[3];for(int k=0;k<3;k++)P0[k]=J[g][k]+(J[g+1][k]-J[g][k])*t;float f1=fr[g]+(fr[g+1]-fr[g])*t,b1=bk[g]+(bk[g+1]-bk[g])*t,h1=th[g]+(th[g+1]-th[g])*t;float al=(g+t)/3;
      A[n]=mk(P0[0]+f1,P0[1],P0[2]-h1*.2f,al,1,1);Bq[n]=mk(P0[0]+f1*.2f,P0[1],P0[2]+h1,al,.4f,1);Cq[n]=mk(P0[0]-b1*.45f,P0[1],P0[2]+h1*.7f,al,-.2f,1);Dq[n]=mk(P0[0]-b1,P0[1],P0[2]+.002f,al,-1,1);n++;}
    quadstrip(m,A,Bq,n);quadstrip(m,Bq,Cq,n);quadstrip(m,Cq,Dq,n);if(lod>1){BV X[2]={mk(T[0],T[1],T[2],1,1,0),mk(T[0]-.20f,T[1],T[2],1,-1,0)},Y[2]={mk(T[0]+h[0]*.26f,T[1]+h[1]*.26f,T[2]+h[2]*.26f,1,1,0),mk(T[0]+h[0]*.24f-.05f,T[1]+h[1]*.24f,T[2]+h[2]*.24f,1,-1,0)};quadstrip(m,X,Y,2);}}
  // the body breathes against the wings: down goes the wing, up goes the bird
  static const float X[11]={.420f,.375f,.330f,.290f,.235f,.170f,.080f,-.040f,-.160f,-.270f,-.350f},R[11]={.002f,.010f,.018f,.046f,.056f,.055f,.074f,.080f,.064f,.040f,.020f},Zc[11]={.012f,.014f,.018f,.026f,.028f,.018f,.002f,-.006f,.000f,.010f,.016f};
  int sg=lod>1?4:lod?6:12;int o=m.v.size();for(int i=0;i<11;i++)for(int j=0;j<=sg;j++){float q=j*6.2831853f/sg;m.v.push_back(mk(X[i],R[i]*sinf(q),Zc[i]+R[i]*.92f*cosf(q),X[i],q,2));}for(int i=0;i<10;i++)for(int j=0;j<sg;j++){int A=o+i*(sg+1)+j;int q[6]={A,A+1,A+sg+1,A+1,A+sg+2,A+sg+1};m.t.insert(m.t.end(),q,q+6);}
  int nf=lod?3:8;float sp=.30f+.10f*s;for(int i=0;i<nf;i++){float t=i/(nf-1.f)*2-1;float B[3]={-.27f,t*.016f,.014f-.002f*fabsf(t)},D[3]={-1,t*sp,.03f+.02f*s},N[3]={t*sp,1,0};nrm(D);nrm(N);feather(m,B,D,N,.215f+.085f*fabsf(t),lod?.045f:.021f,3,lod);}
}
extern "C" void birds(float*T,int W,int H,const Cam*c,const float*P,int n,const Lens*ln,int under,const float*key){ // key: where the great light stands (dir), its share, tint
  static BMesh M;vector<pair<float,int>>o;for(int i=0;i<n;i++){const float*p=P+i*11;if(p[1]<.02f)continue;float z=(p[0]-c->px)*c->fx+((under?-p[1]:p[1])-c->py)*c->fy+(p[2]-c->pz)*c->fz;if(z>.3f)o.push_back(make_pair(-z,i));}sort(o.begin(),o.end());
  vector<float>S;for(size_t q_=0;q_<o.size();q_++){const float*p=P+o[q_].second*11;float U=under?-1.f:1.f,z=-o[q_].first,sx,sy,zz;if(!proj(*c,p[0],p[1]*U,p[2],sx,sy,zz))continue;float sz=p[6];if(!(sz>0))continue;float px=c->f*sz/z,co=fminf(ln->K*fabsf(1/z-1/ln->focus),ln->maxc),R=px*1.18f+co+2;if(sx+R<0||sx-R>W||sy+R<0||sy-R>H||px<.4f)continue;
    float F[3]={p[3],p[4],p[5]};float there=sqrtf(F[0]*F[0]+F[1]*F[1]+F[2]*F[2]);if(!(there>.004f))continue;F[0]/=there;F[1]/=there;F[2]/=there;there=fminf(there,1.f);float ph=p[10];
    // up: away from the ground, leaning a little into every turn
    float rr[3]={-F[2],0,F[0]};nrm(rr);float bk=.38f*sinf(ph*.23f+o[q_].second*1.7f),uu[3]={rr[1]*F[2]-rr[2]*F[1],rr[2]*F[0]-rr[0]*F[2],rr[0]*F[1]-rr[1]*F[0]};float cb=cosf(bk),sb=sinf(bk);float Rr[3],Uu[3];for(int k=0;k<3;k++){Rr[k]=rr[k]*cb+uu[k]*sb;Uu[k]=uu[k]*cb-rr[k]*sb;}
    int lod=px<8?2:px<17?1:0;float step=co>3.2f?co/3.2f:1.f;int ss=step>1?2:px<44?4:px<220?3:2;float x0=floorf(sx-R),y0=floorf(sy-R);if(step==1.f){x0=max(x0,-4.f);y0=max(y0,-4.f);}int w=(int)ceilf(((step==1.f?fminf(sx+R,W+4.f):sx+R)-x0)/step)+1,h=(int)ceilf(((step==1.f?fminf(sy+R,H+4.f):sy+R)-y0)/step)+1;if(w<2||h<2||(long)w*h>6000000)continue;
    int w2=w*ss,h2=h*ss;S.assign((size_t)w*h*4,0.f);int nt=px<44?2:3;float wn=1.f/(ss*ss*nt);float K=ss/step;
    for(int q=0;q<nt;q++){birdmesh(M,ph-(q/(float)nt)*.24f,lod);int nv=M.v.size();static vector<float>vs;vs.resize((size_t)nv*6);BZ.assign((size_t)w2*h2,0.f);
      for(int k=0;k<nv;k++){const BV&v=M.v[k];float X=p[0]+sz*(F[0]*v.f+Rr[0]*v.r+Uu[0]*v.u),Y=p[1]+sz*(F[1]*v.f+Rr[1]*v.r+Uu[1]*v.u),Z=p[2]+sz*(F[2]*v.f+Rr[2]*v.r+Uu[2]*v.u);float ax,ay,az;if(!proj(*c,X,Y*U,Z,ax,ay,az)){az=-1;ax=ay=0;}float*e=&vs[k*6];e[0]=(ax-x0)*K;e[1]=(ay-y0)*K;e[2]=az>0?1/az:0;e[3]=X;e[4]=Y;e[5]=Z;}
      static vector<float>CB;CB.assign((size_t)w2*h2*3,0.f);
      for(size_t t=0;t<M.t.size();t+=3){const float*a=&vs[M.t[t]*6],*b=&vs[M.t[t+1]*6],*e=&vs[M.t[t+2]*6];if(a[2]<=0||b[2]<=0||e[2]<=0)continue;float ar=(b[0]-a[0])*(e[1]-a[1])-(b[1]-a[1])*(e[0]-a[0]);if(fabsf(ar)<1e-7f)continue;int X0=max(0,(int)ceilf(min(a[0],min(b[0],e[0]))-.5f)),X1=min(w2-1,(int)floorf(max(a[0],max(b[0],e[0]))-.5f)),Y0=max(0,(int)ceilf(min(a[1],min(b[1],e[1]))-.5f)),Y1=min(h2-1,(int)floorf(max(a[1],max(b[1],e[1]))-.5f));if(X0>X1||Y0>Y1)continue;
        float n1[3]={(b[4]-a[4])*(e[5]-a[5])-(b[5]-a[5])*(e[4]-a[4]),(b[5]-a[5])*(e[3]-a[3])-(b[3]-a[3])*(e[5]-a[5]),(b[3]-a[3])*(e[4]-a[4])-(b[4]-a[4])*(e[3]-a[3])};nrm(n1);const BV&va=M.v[M.t[t]],&vb=M.v[M.t[t+1]],&ve=M.v[M.t[t+2]];float kd=va.k;float dl=fabsf(n1[0]*key[0]+n1[1]*key[1]+n1[2]*key[2]);float up=n1[1];if(up<0)up=-up;float base=kd==2?0:(.20f+.86f*dl*dl+.22f*up);float ia=1/ar;
        for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float gx=x+.5f,gy=y+.5f,w1=((gx-a[0])*(e[1]-a[1])-(gy-a[1])*(e[0]-a[0]))*ia,wz=((b[0]-a[0])*(gy-a[1])-(b[1]-a[1])*(gx-a[0]))*ia,wo=1-w1-wz;if(wo<0||w1<0||wz<0)continue;float iz=wo*a[2]+w1*b[2]+wz*e[2];size_t k=(size_t)y*w2+x;if(iz<=BZ[k])continue;BZ[k]=iz;float A=wo*va.a+w1*vb.a+wz*ve.a,B=wo*va.b+w1*vb.b+wz*ve.b;float l,wm=0;
          if(kd==0||kd==3){float sh=1-fminf(fabsf(B)*7.f,1.f);l=base*(.62f+.42f*A)*(1.05f-.42f*B*B+.38f*sh)*(1-.30f*fmaxf(A-.80f,0)*5);wm=.18f*A;}   // feathers: a light quill, thin bright ends, dark at the seams
          else if(kd==1)l=base*(1.12f+.20f*B)*(.94f+.10f*sinf(A*70+B*5)*cosf(B*9));
          else{float cs=cosf(B),sn=sinf(B);float N[3];for(int m=0;m<3;m++)N[m]=Uu[m]*cs+Rr[m]*sn;float d=N[0]*key[0]+N[1]*key[1]+N[2]*key[2];l=.17f+.80f*fmaxf(d*.7f+.3f,0)+.24f*fmaxf(N[1],0);if(A>.315f){l*=.55f;wm=.6f;}float ey=(A-.268f)*(A-.268f)+(fabsf(sn)>.2f?powf((fabsf(B>3.14159f?6.2831853f-B:B)-1.15f)*.055f,2):1);if(ey<.00016f)l*=.08f;}
          float*o3=&CB[k*3];o3[0]=p[7]*l*(1+wm*.25f);o3[1]=p[8]*l;o3[2]=p[9]*l*(1-wm*.25f);}}
      for(int y=0;y<h2;y++){const float*zr=&BZ[(size_t)y*w2];float*d0=&S[(size_t)(y/ss)*w*4];for(int x=0;x<w2;x++)if(zr[x]>0){float*d=d0+(x/ss)*4;const float*o3=&CB[((size_t)y*w2+x)*3];d[0]+=o3[0]*wn;d[1]+=o3[1]*wn;d[2]+=o3[2]*wn;d[3]+=wn;}}}
    if(there<1)for(float&v:S)v*=there;float dist=sqrtf((p[0]-c->px)*(p[0]-c->px)+(p[1]*U-c->py)*(p[1]*U-c->py)+(p[2]-c->pz)*(p[2]-c->pz));float r=co/step;const float*s=S.data();if(r>.35f){SQ.resize(S.size());disc(s,SQ.data(),w,h,r);s=SQ.data();}over(T,nullptr,W,H,s,w,h,x0,y0,step,dist,1);}}
