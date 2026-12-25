// what things are made of
static V bump(V p,V n,float f,float amt,float(*fn)(V)){float e=.35f/f;V q=p*f;float h0=fn(q);V g((fn(q+V(e*f,0,0))-h0),(fn(q+V(0,e*f,0))-h0),(fn(q+V(0,0,e*f))-h0));g=g*(amt/(e*f));g=g-n*dot(g,n);return g;}
static float n3(V p){return fbm(p,3);}
static Surf stuff(const World*w,const Hit&h,V wo,float dist){
    Surf S;S.emit=V(0.f);S.trans=0;S.n=h.n;S.rough=.6f;S.spec=.04f;const Set&s=w->s;const float*tn=h.I->tint;V sd=h.o+V(h.seed*3.7f,h.seed*1.3f,-h.seed*2.9f);
    if(h.mat==0){ // old bone, long under water
        float a=fbm(sd*1.7f,4),b=fbm(sd*7.f,4),c=fbm(sd*31.f,3);V fib(h.s*5.f+h.seed*9,h.du*52.f,h.dv*52.f);float st=fbm(fib,3);V alb(.60f,.505f,.370f);
        alb=mix(alb,V(.74f,.665f,.53f),ss(-.05f,.35f,a+b*.5f));float cv=cl((.5f-h.cav)*2.4f),rd=cl((h.cav-.5f)*3.f),oc=1-h.ao;
        alb=mix(alb,V(.36f,.235f,.125f),cl(oc*1.05f+cv*.55f+st*.9f+b*.6f-.12f)*.85f);alb=mix(alb,V(.135f,.080f,.045f),ss(.45f,1.05f,oc+cv*.6f+b*.5f));
        alb=mix(alb,V(.86f,.80f,.68f),rd*.55f*cl(.6f+b*2));
        float ru=ss(.12f,.34f,fbm(sd*2.3f+V(9,2,4),4)+oc*.10f);alb=mix(alb,V(.33f,.15f,.055f),ru*.42f);
        float hz=h.p.z-s.zb;float al=ss(.0f,.30f,fbm(sd*3.1f+V(1,7,3),4)+.16f*cl(1-hz/1.6f)-.04f)*cl(1.15f-hz*.22f)*tn[1];alb=mix(alb,V(.085f,.125f,.070f)*(1+c),al*.72f);
        float du=ss(.45f,.92f,h.n.z+b*.55f+a*.3f)*tn[2];alb=mix(alb,V(.215f,.185f,.140f)*(1+.5f*c),du*.80f);
        alb=alb*(1+.35f*c+.25f*st);S.alb=V(max(alb.x,.01f),max(alb.y,.01f),max(alb.z,.01f))*tn[0];
        float lod=cl(1.2f-dist*.10f);if(lod>0){V g=bump(sd,h.n,38.f,.16f*(1-du*.6f),n3);float e=h.e;float cc=cell(sd*70.f);float po=max(0.f,1-cc*2.0f);V gs(0.f);{float ee=.12f;V f2=fib*2.3f;float h0=noise(f2);V t=unit(cross(h.n,fabsf(h.n.z)<.9f?V(0,0,1):V(1,0,0)));(void)h0;(void)t;(void)ee;}
            S.n=unit(h.n-(g+gs)*lod);S.alb=S.alb*(1-po*lod*(.25f+.5f*e));}
        S.rough=mix(.42f,.85f,cl(du+al*.5f+.3f*b+.25f));S.spec=.045f;S.trans=.55f*(1-du*.7f);S.alb=S.alb*mix(1.f,h.ao,.35f);}
    else if(h.mat==1){ // lake bed: silt
        V p=h.p;float a=fbm(p*.5f,4),b=fbm(p*3.5f,4),c=fbm(p*22.f,3);V alb=mix(V(.150f,.122f,.085f),V(.260f,.215f,.155f),cl(.5f+a*1.2f+b*.6f));alb=mix(alb,V(.050f,.045f,.032f),ss(.10f,.42f,b+c*.6f-.02f)*.75f);float gr=cell(p*26.f);alb=alb*(1+.45f*c)*(gr<.22f?mix(1.6f,1.f,gr/.22f):1.f);S.alb=alb*tn[0];float lod=cl(1.3f-dist*.07f);S.n=unit(h.n-(bump(p,h.n,9.f,.22f,n3)+bump(p,h.n,46.f,.16f,n3))*lod);S.rough=.9f;S.spec=.03f;}
    else if(h.mat==2){ // stones
        float a=fbm(sd*2.f,4),b=fbm(sd*11.f,4);float id;float c=cell(sd*3.f,&id);(void)c;V alb=mix(V(.085f,.088f,.092f),V(.20f,.185f,.165f),cl(.5f+a*1.6f));alb=alb*(1+.9f*b);float du=ss(.35f,.85f,h.n.z+b*.5f);alb=mix(alb,V(.20f,.17f,.125f),du*.75f);alb=mix(alb,V(.055f,.085f,.045f),ss(.05f,.35f,fbm(sd*4.f+V(4,4,4),3))*.5f);S.alb=alb*tn[0];S.n=unit(h.n-bump(sd,h.n,14.f,.35f,n3));S.rough=.7f;S.spec=.04f;}
    else if(h.mat==3){ // ice, from below
        float a=fbm(h.p*.35f,4),b=fbm(h.p*2.6f,4);V alb=mix(V(.20f,.42f,.52f),V(.55f,.72f,.80f),cl(.45f+a*1.3f+b*.7f));S.alb=alb*tn[0];S.n=unit(h.n-bump(h.p,h.n,5.f,.35f,n3));S.rough=.22f;S.spec=.06f;float c=ceiling(s,h.p.x,h.p.y);S.emit=V(s.up)*alb*(c*.20f);}
    else if(h.mat==4){ // brass and iron, drowned
        float a=fbm(sd*6.f,4),b=fbm(sd*30.f,3);V alb=mix(V(.30f,.17f,.06f),V(.05f,.16f,.13f),ss(-.05f,.25f,a+(1-h.ao)*.4f));alb=mix(alb,V(.10f,.045f,.02f),ss(.0f,.3f,b+a*.4f));S.alb=alb*tn[0];S.n=unit(h.n-bump(sd,h.n,40.f,.25f,n3));S.rough=.45f;S.spec=.30f;}
    else if(h.mat==5){ // old wood
        V f(sd.x*1.5f,sd.y*28.f,sd.z*28.f);float a=fbm(f,4),b=fbm(sd*5.f,3);V alb=mix(V(.060f,.038f,.022f),V(.17f,.115f,.070f),cl(.5f+a*1.5f+b*.5f));float du=ss(.5f,.95f,h.n.z+b*.6f);alb=mix(alb,V(.19f,.165f,.12f),du*.8f);S.alb=alb*tn[0];S.n=unit(h.n-bump(f,h.n,1.f,.2f,n3));S.rough=.75f;}
    else if(h.mat==7){ // living muscle, lit from inside.  tint: size, glow, _, _
        float a=fbm(sd*5.f,4),b=fbm(V(h.s*4.f,h.du*40.f,h.dv*40.f),3);float ves=cl((h.cav-.52f)*3.f),deepn=1-h.ao;V alb=mix(V(.30f,.030f,.022f),V(.46f,.11f,.055f),cl(.45f+a+b));alb=mix(alb,V(.10f,.010f,.012f),cl(deepn*1.1f));S.alb=alb*tn[0];S.n=unit(h.n-bump(sd,h.n,30.f,.12f,n3));S.rough=.30f;S.spec=.05f;S.trans=.9f;float f=cl(dot(h.n,wo));S.emit=mix(V(.95f,.055f,.020f),V(1.f,.30f,.09f),cl(f*f*.8f+a*.8f))*(tn[1]*(.10f+.9f*f*f*f)*(1-.75f*deepn)*(1+1.2f*b)*(1-.5f*ves));}
    else if(h.mat==9){ // broken lake ice: milky inside, clear and wet on its faces, snow still lying on top
        float a=fbm(sd*1.4f,4),b=fbm(sd*7.f,3);float sn=ss(.62f,.85f,h.ao)*0.f;(void)sn;float top=h.e;V alb=mix(V(.20f,.42f,.52f),V(.62f,.78f,.86f),cl(.42f+a*1.5f+b*.8f));alb=mix(alb,V(.80f,.86f,.92f),top*ss(-.25f,.15f,a+b*.6f));S.alb=alb*tn[0];S.n=unit(h.n-bump(sd,h.n,9.f,.16f,n3));S.rough=mix(.16f,.7f,top);S.spec=.06f;S.trans=7.f;float upn=S.n.z*.5f+.5f;S.emit=alb*(V(.16f,.27f,.32f)*(.25f+1.5f*upn*upn)+V(.10f,.17f,.20f)*powf(1-fabsf(dot(S.n,wo)),2.5f)*2.f);}
    else if(h.mat==8){ // an eye.  it looks along x.  pupil wide and low, the way a whale's is
        V e=unit(h.o);float a=acosf(cl(e.x)),y=e.y,z=e.z;float an=atan2f(z,y);float wd=1+tn[2];float py=y/(.40f*wd),pz=(z-.03f-.10f*(y*y)/.16f*.5f)/(.17f*wd);float pu=sqrtf(py*py+pz*pz);float fi=fbm(V(an*9.f,a*2.5f,h.seed),4),f2=fbm(V(an*26.f,a*4.f,3.f),3);V iris=mix(V(.055f,.022f,.007f),V(.62f,.27f,.050f),cl(.45f+fi*1.6f+f2*.8f));iris=mix(iris,V(.85f,.50f,.14f),ss(1.5f,1.02f,pu)*.65f);V alb=mix(iris,V(.012f,.007f,.005f),ss(.66f,.80f,a)+0.f);alb=mix(alb,V(.004f,.004f,.005f),ss(1.06f,.94f,pu));S.alb=alb*tn[0];S.n=h.n;S.rough=.09f;S.spec=.05f;S.emit=iris*(tn[1]*ss(.95f,1.15f,pu)*ss(.78f,.62f,a));}
    else {S.alb=V(tn[0],tn[1],tn[2]);S.rough=.35f;S.spec=.05f;S.trans=tn[3];}
    if(dot(S.n,wo)<.02f)S.n=unit(S.n+wo*(.03f-dot(S.n,wo)));
    return S;}
