// THE MOUNTAINS AT THE EDGE OF THE WORLD: a real piece of land 20 to 150 km off, worked out height by height and looked at from the plain, so that one ridge
// stands behind the other, the near ones dark and the far ones drowned in air, and the curve of the earth takes away their feet. Kilometres.
/* one massif: az (radians, 0 the picture's left edge), distance, half width along the horizon, half depth, height above the plain, kind (0 a chain, 1 a volcano), roughness, number */
#define MAS 8
static inline float ridged(float x,float y,float s,int oct){float a=0,k=.5f,w=1;for(int o=0;o<oct;o++){float n=1-fminf(fabsf(vol(Gn,x,y,s+o*.37f))*2.6f,1);n*=n;n*=w;w=cl(n*2.f,0,1);a+=k*n;k*=.52f;float t=x;x=.8f*x*2.03f-.6f*y*2.03f+1.3f;y=.6f*t*2.03f+.8f*y*2.03f+.7f;}return a;}
static float land(const float*M,int n,float x,float z,float fine,float*snow){float h=0;*snow=0;for(int k=0;k<n;k++){const float*m=M+k*MAS;float ca=cosf(m[0]),sa=sinf(m[0]),u=(-x*sa+z*ca)/m[2],d=(x*ca+z*sa-m[1])/m[3];float r2=u*u+d*d;if(r2>1.7f)continue;float q=0,s=m[7]*1.7f;
    if(m[5]>.5f){/* a volcano: a hollow-sided cone, cut by gullies that run down it, its top broken open */
      float X=u*m[2],Z=d*m[3],a=atan2f(Z,X),R=sqrtf(r2),w=.05f*vol(Gn,X*.35f,Z*.35f,s)+.02f*vol(Gn,X*1.1f,Z*1.1f,s);R=R*(1+w*1.2f);float c=R<1?powf(1-R,2.25f)*1.06f:0;c=fminf(c,.955f+.02f*vol(Gn,X*2.f,Z*2.f,s));
      float g=.5f*vol(Gn,cosf(a)*2.3f+s,sinf(a)*2.3f,R*1.1f+s)+.35f*vol(Gn,cosf(a)*5.6f+s,sinf(a)*5.6f,R*2.4f)+.22f*vol(Gn,cosf(a)*13.f,sinf(a)*13.f+s,R*4.f);
      q=c*(1+g*.42f*ss(.04f,.30f,R))+.045f*c*(ridged(X*.9f,Z*.9f,s,6)-.5f);float cr=ss(.045f,.015f,R+.01f*vol(Gn,X*3,Z*3,s));q-=cr*.035f*(1+.5f*cosf(a-2.1f+s));*snow=fmaxf(*snow,ss(.58f,.80f,q+.10f*vol(Gn,X*1.7f,Z*1.7f,s+2)));}
    else{float e=r2<1?(1-r2)*(1-r2)*(1+r2*.6f):0;float X=x*m[6],Z=z*m[6];float big=.5f+.9f*vol(Gn,X*.10f+s,Z*.10f,s)+.35f*vol(Gn,X*.23f+s,Z*.23f,s+3);q=e*(.10f+1.25f*cl(big,.05f,1.2f)*(.22f+ridged(X*.16f+s,Z*.16f,s,fine>.4f?9:7)));}
    h=fmaxf(h,q*m[4]);if(m[5]<.5f)*snow=0;}
  return h;}
/* o: W x rows x 5 (how much of the dot is land, its distance, moonlight on it 0..1, how much sky it sees, snow); lit: where the light stands (unit vector) */
void range_make(float*o,int W,int H,int rows,const float*M,int n,const float*lit){const float Re=2*6371/.87f;
#pragma omp parallel for schedule(dynamic,8)
  for(int i=0;i<W;i++){float*acc=calloc(rows*5,4);const int SS=3;for(int sb=0;sb<SS;sb++){float az=2*PI*(i+(sb+.5f)/SS)/W,ca=cosf(az),sa=sinf(az);int any=0;for(int k=0;k<n;k++){const float*m=M+k*MAS;float d=az-m[0];while(d>PI)d-=2*PI;while(d<-PI)d+=2*PI;if(fabsf(d)<atan2f(m[2]*1.3f,m[1]-m[3])+.02f)any=1;}if(!any)continue;
      float top=0;float t=16;while(t<170){float dt=t*.0011f,sn,h=land(M,n,ca*t,sa*t,0,&sn);if(h<=0){t+=dt*4;continue;}float y=h-t*t/Re,el=atan2f(y,t);if(el>top){/* which rows does it newly cover? */
          float e=.045f,s_,hx=land(M,n,ca*(t+e),sa*(t+e),0,&s_),hz=land(M,n,ca*t-sa*e,sa*t+ca*e,0,&s_),gr=(hx-h)/e,gl_=(hz-h)/e,N[3]={-(gr*ca-gl_*sa),1,-(gr*sa+gl_*ca)},l=1/sqrtf(1+gr*gr+gl_*gl_);float nl=fmaxf(0,(N[0]*lit[0]+N[1]*lit[1]+N[2]*lit[2])*l),upk=.5f+.5f*l;
          float v0=sqrtf(top*2/PI)*H,v1=sqrtf(el*2/PI)*H;for(int j=(int)v0;j<=(int)v1&&j<rows;j++){float c=fminf(v1,j+1)-fmaxf(v0,j);if(c<=0)continue;c/=SS;float*q=acc+j*5;q[0]+=c;q[1]+=c*t;q[2]+=c*nl;q[3]+=c*upk;q[4]+=c*sn;}top=el;}
        t+=dt;}}
    for(int j=0;j<rows;j++){float*q=acc+j*5,*z=o+((size_t)j*W+i)*5,k=q[0]>1e-6f?1/q[0]:0;z[0]=fminf(q[0],1);for(int c=1;c<5;c++)z[c]=q[c]*k;}free(acc);}}
