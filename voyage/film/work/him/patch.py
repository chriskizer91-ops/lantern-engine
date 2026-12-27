"""my additions to the light painter: moon shafts, puffs of mist and breath, real eyes, teal crystals, motes, movement for motion blur"""
import re
s=open('/tmp/claude-0/s/342291951561/scratchpad/painter/terror/engine/wood.cpp').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]
    if n:assert s.count(a)==n,(s.count(a),a[:80])
    s=s.replace(a,b)
rep("static inline float hg(float c,float g){","""// ---- moonlight that only comes in where I want it: round shafts along the direction of the moon, with leaf shadows in them. veils: something passing in front
struct Shaft{float c[3],r,soft,gain,len,dapple,freq,haze;};struct Ring{float c[3],age,amp,len;};struct Wave{float c[3],d[3],w,before,after,amp;};struct Veil{float a[3],b[3],r,amt;};struct Puff{float c[3],r,dens,t;};struct Eye{float c[3],R[9],rad,pupil,glow,wet;};struct Glint{float p[3],r,c[3],kind,rot,check;};struct Teal{float c[3],r;};
static vector<Shaft>SHF;static vector<Veil>VEI;static vector<Puff>PUF;static vector<Eye>EYS;static vector<Glint>GLI;static vector<Teal>TEA;static vector<Ring>RIN;static Wave WAV;static bool WON=false;static float MBASE=1,MISTY=0,MISTF=1.2f,CRISP=0;
// the glow of the wood (crystals, gills, veins) can run through it like a wave
static inline float glowk(V p){if(!WON)return 1;float x=dot(p-V(WAV.c),V(WAV.d));return WAV.before+(WAV.after-WAV.before)*ss(WAV.w,-WAV.w,x)+WAV.amp*expf(-x*x/(WAV.w*WAV.w)*2);}
// rings on the water, from drops and feet. adds to the slope
static inline void rings(V p,float&nx,float&nz){for(auto&q:RIN){float dx=p.x-q.c[0],dz=p.z-q.c[2],r=sqrtf(dx*dx+dz*dz)+1e-4f,v=.26f,f=v*q.age,e=(r-f)/(q.len*1.3f);if(fabsf(e)>3)continue;float a=q.amp*expf(-e*e)*expf(-q.age*1.6f)/(1+r*4)*sinf((r-f)*6.2831853f/q.len)*ss(0,.03f,r);nx+=a*dx/r;nz+=a*dz/r;}}
static inline V perp(V q,V L){return q-L*dot(q,L);}
static float veil(V p,V L){float k=1;for(auto&v:VEI){V a=perp(p-V(v.a),L),ab=perp(V(v.b)-V(v.a),L);float t=min(max(dot(a,ab)/(dot(ab,ab)+1e-9f),0.f),1.f);k*=1-v.amt*(1-ss(v.r*.35f,v.r,len(a-ab*t)));}return k;}
// how much of the moon could reach here: base everywhere, sh in the shafts
static void moon(V p,V L,float&base,float&sh,float&ln){base=MBASE;sh=0;ln=2;for(auto&q:SHF){V d=perp(p-V(q.c),L);float r=len(d);if(r>=q.r+q.soft)continue;float k=1-ss(q.r-q.soft,q.r+q.soft,r);if(q.dapple>0){V z=d*q.freq;float f=fbm(z+V(q.c),3);k*=1-q.dapple*(1-ss(-.10f,.16f,f));}if(k*q.gain>0){sh+=k*q.gain;ln=q.len;}}if(VEI.size()){float v=veil(p,L);base*=v;sh*=v;}}
static V tealed(V c,V p){for(auto&t:TEA)if(len(p-V(t.c))<t.r)return V(.07f,.80f,.78f)*mx(c);return c;}
static inline bool isteal(V p){for(auto&t:TEA)if(len(p-V(t.c))<t.r)return true;return false;}
static const Eye*eyeat(V p){const Eye*b=0;float m=1e9;for(auto&e:EYS){float d=fabsf(len(p-V(e.c))-e.rad);if(d<m){m=d;b=&e;}}return b;}
// a real eye: a clear dome, and the iris lying behind it. p on the ball, d the way we look. gives colour, glow, and the direction the coloured part faces
static void eyelook(V p,V d,V&alb,V&em,V&nd,V&ns){const Eye*e=eyeat(p);if(!e){alb=V(.4f,.03f,.02f);em=V(0.f);nd=ns=V(0,1,0);return;}V X(e->R),Y(e->R+3),Z(e->R+6);V q=unit(p-V(e->c));ns=q;V l(dot(q,X),dot(q,Y),dot(q,Z)),D(dot(d,X),dot(d,Y),dot(d,Z));
    float th=acosf(min(max(l.z,-1.f),1.f)),x=l.x,y=l.y;bool in=false;if(th<.83f){float c=-dot(D,l);if(c>.02f){float eta=.752f,k=1-eta*eta*(1-c*c);V r=unit(D*eta+l*(eta*c-sqrtf(max(k,0.f))));float zp=.697f-.03f;if(r.z<-1e-3f){float t=(zp-l.z)/r.z;if(t<0)t=0;x=l.x+r.x*t;y=l.y+r.y*t;}}float rr=sqrtf(x*x+y*y);in=true;th=rr<.7174f?asinf(rr):.80f+(rr-.7174f)*1.2f;}
    float an=atan2f(y,x),pk=min(max(e->pupil,.4f),1.9f),t2=th;if(th<.80f){float a=.36f*pk;t2=th<a?th/pk:.36f+(th-a)*(.44f)/(.80f-a);}
    float ca=cosf(an),sa=sinf(an);float fb=.5f+.5f*sinf(an*47+3*sinf(an*13))*sinf(an*29+1.7f);float fn=.5f+1.1f*noise(V(ca*19,sa*19,t2*2.2f))+.5f*noise(V(ca*46,sa*46,t2*3.f+4));fb=min(max(.45f*fb+.55f*fn,0.f),1.f);
    V c(.80f,.74f,.70f);{float ph=1.f-min(fabsf(noise(V(ca*5.5f,sa*5.5f,th*5.f))+.35f*noise(V(ca*13,sa*13,th*11.f)))*9.f,1.f);float v=ph*ph*cl((th-.82f)*3.f)*.75f;c=c*V(1-.12f*v,1-.62f*v,1-.62f*v);float pk2=ss(1.0f,1.6f,th);c=c*V(1-.10f*pk2,1-.42f*pk2,1-.40f*pk2);}
    float ir=cl((.80f-t2)/.03f);float or_=cl(1-fabsf(t2-.46f)/.07f),cr=ss(.80f,.62f,t2);V ci=V(.55f,.020f,.015f)*(.45f+1.0f*fb)*(.55f+.45f*cr)+V(.35f,.14f,.02f)*(or_*(.6f+.8f*fn));c=mix(c,ci,ir);float rim=cl(1-fabsf(t2-.80f)/.05f);c=c*(1-.75f*rim);float pu=cl((.36f-t2)/.025f);c=mix(c,V(.006f,.004f,.005f),pu);alb=c;em=ci*(ir*(1-pu)*(1-.6f*rim)*e->glow);
    if(in&&t2<.80f){V nl=unit(V(-x*.65f,-y*.65f,1));nd=X*nl.x+Y*nl.y+Z*nl.z;}else nd=q;}
struct World;static bool blocked_(const World*w,V o,V d,float tn,float tf);
// little lights mirrored in the wet of an eye: 0 round, 1 a square (the block), 2 a round hole between leaves (the moon)
static V glints(const World*w,V p,V d){V o(0.f);const Eye*e=eyeat(p);if(!e)return o;V n=unit(p-V(e->c));float c=-dot(d,n);if(c<=0)return o;V r=unit(d+n*(2*c));float F=(.045f+.955f*powf(1-cl(c),5))*e->wet;for(auto&g:GLI){V l=V(g.p)-p;float L=len(l);l=l/L;float a=dot(l,r);if(a<=0)continue;V t=unit(cross(l,V(0,1,.01f))),b=cross(l,t);float x=dot(r,t)/a*L/g.r,y=dot(r,b)/a*L/g.r,k;if(g.kind==1){float cs=cosf(g.rot),sn=sinf(g.rot);float X=fabsf(x*cs+y*sn),Y=fabsf(y*cs-x*sn);k=1-ss(.82f,1.12f,max(X,Y));}else{float q=sqrtf(x*x+y*y);k=1-ss(.80f,1.10f,q);if(g.kind==2){k*=.62f+.38f*ss(.95f,.2f,sqrtf((x+.25f)*(x+.25f)+(y-.25f)*(y-.25f)));}}if(k<=0)continue;if(g.check>0&&blocked_(w,p+n*6e-4f,l,2e-4f,min(L*.95f-g.r,g.check)))continue;o+=V(g.c)*(k*F);}return o;}
static inline float hg(float c,float g){""")
# the shadow function comes later
rep("static inline V refl(V d,V n){return d-n*(2*dot(d,n));}","static inline V refl(V d,V n){return d-n*(2*dot(d,n));}\nstatic bool blocked_(const World*w,V o,V d,float tn,float tf){return blocked(w,o,d,tn,tf);}")
# eyes in stuff and second
rep("else{S.em=S.alb*h.emi*V(s.gain[4]);if(S.kind==FUR)","else if(S.kind==EYE&&EYS.size()){V a,em,nd,ns;eyelook(h.p,wo*-1.f,a,em,nd,ns);S.alb=a;S.em=em*V(s.gain[4]);S.n=nd;S.spec=0;S.rough=1;}else{S.em=S.alb*h.emi*V(s.gain[4]);if(S.kind==FUR)")
rep("if(k==CUBE)return h.col*h.E*.3183f+h.T*V(s.gain[3]);","if(k==CUBE)return h.col*h.E*.3183f+h.T*V(s.gain[3]);if(k==EYE&&EYS.size()){V a,em,nd,ns;eyelook(h.p,wo*-1.f,a,em,nd,ns);return a*(V(s.sky)*V(s.gain[1])*.5f)+em*V(s.gain[4]);}")
rep("if(m.grp>=0){V e(m.em);o+=(m.kind==VEIN||m.kind==GEM?e:e*a)*V(s.gain[m.grp]);}return o;}","if(m.grp>=0){V e(m.em);if(m.kind==GEM)e=tealed(e,h.p);e=e*glowk(h.p);o+=(m.kind==VEIN||m.kind==GEM?e:e*a)*V(s.gain[m.grp]);}return o;}")
rep("if(m.kind==VEIN)S.em=e*V(s.gain[m.grp]);}","if(m.kind==VEIN)S.em=e*V(s.gain[m.grp]);S.em=S.em*glowk(h.p);}")
rep("n=unit(V(((q[0]-.5f)*.26f+(q2[0]-.5f)*.17f)*k,1,((q[1]-.5f)*.26f+(q2[1]-.5f)*.17f)*k));","{float rx=0,rz=0;if(RIN.size())rings(h.p,rx,rz);n=unit(V(((q[0]-.5f)*.26f+(q2[0]-.5f)*.17f)*k-rx,1,((q[1]-.5f)*.26f+(q2[1]-.5f)*.17f)*k-rz));}")
rep("h.E=V(q)*V(s.gain[0])+V(q+3)*V(s.gain[1])+V(q+6)*V(s.gain[2]);}","h.E=V(q)*V(s.gain[0])+V(q+3)*V(s.gain[1])+V(q+6)*V(s.gain[2])*glowk(h.p);}")
# his own eyes do not light themselves
rep("tot+=lum(V(s.la[i].c))/d2*(max(nl,0.f)+.05f+S.trans*.2f);","tot+=S.kind==EYE&&s.la[i].fog<0?1e-9f:lum(V(s.la[i].c))/max(d2,s.la[i].fog<0?.0020f:0.f)*(max(nl,0.f)+.05f+S.trans*.2f);")
rep("V c=V(q.c)*(1/(pr*max(d*d,q.r*q.r)));","V c=V(q.c)*(S.kind==EYE&&q.fog<0?0.f:1/(pr*max(d*d,q.fog<0?.0020f:q.r*q.r)));")
# hair shines more than skin; his block: small cells of light inside it, brighter at the edges
rep("if(S.kind==FUR)S.trans=.25f;","if(S.kind==FUR){S.trans=.25f;S.spec=.095f;}")
rep("else{Cubes*C=0;","else{Cubes*C=0;",0) if 0 else None
rep("h.E=V(k+15);h.rough=k[18];h.emi=1;}","h.E=V(k+15);h.rough=k[18];h.emi=k[19]>0?2:1;}")
rep("h.mat=-1-CUBE;h.cube=k;","h.mat=-1-CUBE;h.cube=k;h.B=V(a,b,e);")
rep("S.em=h.E*V(s.gain[3]);float e=ss(.90f,.99f,h.fu);","S.em=h.E*V(s.gain[3]);float e=ss(.90f,.99f,h.fu);if(h.emi>1.5f){V l=h.B;float t=s.time;auto cell=[&](float m,int sd){V q=(l*.995f+V(1.f))*(.5f*m);int x=(int)floorf(q.x),y=(int)floorf(q.y),z=(int)floorf(q.z);uint32_t u=hs(x+sd,y,z);float a=(u&255)/255.f,b=((u>>8)&255)/255.f;V f(q.x-floorf(q.x)-.5f,q.y-floorf(q.y)-.5f,q.z-floorf(q.z)-.5f);float gx=max(fabsf(f.x)*(fabsf(l.x)<.99f),max(fabsf(f.y)*(fabsf(l.y)<.99f),fabsf(f.z)*(fabsf(l.z)<.99f)));return (.35f+.65f*(.5f+.5f*sinf(t*(1.2f+2.2f*b)+6.28f*a)))*(1-.45f*ss(.40f,.49f,gx));};float c=cell(5,3)*.75f+cell(10,71)*.35f,r2=ss(.55f,1.f,h.fu);float k=.16f+.84f*c+.70f*r2*r2;S.em=S.em*k;S.alb=mix(S.alb*(.5f+.7f*c),V(.30f,.95f,.90f),.55f*r2*r2);}")
# sun in direct: base and shafts
a=s.index("    if(s.sunc[0]+s.sunc[1]+s.sunc[2]>0){float a=6.2831853f*u1");b=s.index("    if(s.nl){float cdf[16]")
s=s[:a]+"""    if(s.sunc[0]+s.sunc[1]+s.sunc[2]>0){float mb,ms,ml;moon(p,L0,mb,ms,ml);float a=6.2831853f*u1,r=sqrtf(u2)*s.sunr;V t=unit(cross(L0,V(.3f,.2f,1))),b=cross(L0,t);V L=unit(L0+t*(cosf(a)*r)+b*(sinf(a)*r));float g=dot(ng,L);bool back=g<0;
        if(!back||S.trans>0)for(int z=0;z<2;z++){float mk=z?ms:mb;if(mk<=1e-4f)continue;if(!blocked(w,p+ng*(back?-4e-4f:4e-4f),L,2e-4f,z?ml:w->far_)){V c=V(s.sunc)*V(s.gain[0])*mk;if(p.y<.02f)c=c*caustic(w,p)*V(.62f,.85f,.80f);if(!back)out+=c*lobe(S,wo,L);if(S.trans>0){float k=back?1.f:0.f;V tc=S.alb*V(1.25f,1.35f,.75f);out+=c*tc*(k*S.trans*fabsf(dot(S.n,L))*.3183f*1.6f);}}}}
"""+s[b:]
# mirrored moon on water, drops and stones: only where it falls
for q in("h.p+V(0,3e-3f,0),V(s.sun),1e-3f,w->far_))L+=V(s.sunc)*V(s.gain[0])*min(ggx(nh,.035f)*.25f,14.f)",):
    rep(q,q.replace("L+=V(s.sunc)","L+=V(s.sunc)*moonk(h.p,V(s.sun))"))
rep("L+=V(s.sunc)*V(s.gain[0])*min(ggx(cl(dot(n,H)),.05f)*.25f,40.f)","L+=V(s.sunc)*moonk(h.p,V(s.sun))*V(s.gain[0])*min(ggx(cl(dot(n,H)),.05f)*.25f,40.f)")
rep("if(lit)L+=V(s.sunc)*V(s.gain[0])*min(ggx(cl(dot(n,H)),.03f)*.25f,20.f)","if(lit)L+=V(s.sunc)*moonk(p,V(s.sun))*V(s.gain[0])*min(ggx(cl(dot(n,H)),.03f)*.25f,20.f)")
rep("V sl=V(s.sunc)*V(s.gain[0])*(lit?.10f:.035f)*bt;out+=T*glow*(am","V sl=V(s.sunc)*moonk(p,V(s.sun))*V(s.gain[0])*(lit?.10f:.035f)*bt;bool tl=isteal(p);if(tl)glow=V(.05f,.82f,.78f)*mx(glow);out+=T*glow*(am")
rep("V(m.em)*V(s.gain[2])*7.f)*1.5f;","(tl?V(.12f,.42f,.40f):V(m.em))*V(s.gain[2])*(7.f*glowk(p)))*1.5f;")
rep("T=T*V(expf(-1.6f*tm*3),expf(-4.6f*tm*3),expf(-1.1f*tm*3))*.8f;","T=T*(tl?V(expf(-4.6f*tm*3),expf(-1.2f*tm*3),expf(-1.3f*tm*3)):V(expf(-1.6f*tm*3),expf(-4.6f*tm*3),expf(-1.1f*tm*3)))*.8f;")
rep("static V tealed(","static inline float moonk(V p,V L){float a,b,c;moon(p,L,a,b,c);return a+b;}\nstatic V tealed(")
# the eye's mirror
rep("        c=T*c;float m=mx(c),lim=s.clampv*3;","        if(kind==EYE&&EYS.size()){const Eye*e=eyeat(h.p);V n=unit(h.p-V(e->c));float F=fres(dot(n,wo),.045f)*e->wet;c=c*(1-F*.8f)+vmin(view(w,h.p+n*6e-4f,refl(d,n),2e-4f,R),s.clampv)*F;if(CRISP<=0)c+=glints(w,h.p,d);}\n        c=T*c;float m=mx(c),lim=s.clampv*3;")
# haze: base as before, then the shafts, then puffs
a=s.index("        if(s.sunc[0]>0){float x=R.f();float nm=1-expf(-s.sig*tm)");b=s.index("        for(int i=0;i<s.nl;i++){const Lamp&q=s.la[i];if(q.fog<=0)continue;")
s=s[:a]+"""        V Lm(s.sun);float ph=hg(dot(d0,Lm),s.g);V sc=V(s.sunc)*V(s.gain[0]);
        if(s.sunc[0]>0&&MBASE>0){float x=R.f();float nm=1-expf(-s.sig*tm),t=-logf(1-x*nm)/s.sig;V p=o0+d0*t;MODE=0;if(!blocked(w,p,Lm,0.f,w->far_))out+=sc*(MBASE*(VEI.size()?veil(p,Lm):1.f)*nm*dens(p.y)*ph);}
        auto drift=[&](V p){return MISTY>0?max(0.f,1+MISTY*2.4f*fbm(p*MISTF+V(s.time*.06f,-s.time*.03f,s.time*.045f),3)):1.f;};
        for(auto&q:SHF){ // where does this look pass through the shaft?
            V u=perp(o0-V(q.c),Lm),v=perp(d0,Lm);float A=dot(v,v),B=dot(u,v),R2=q.r+q.soft,C=dot(u,u)-R2*R2;if(A<1e-6f)continue;float D=B*B-A*C;if(D<=0)continue;D=sqrtf(D);float ta=max((-B-D)/A,0.f),tb=min((-B+D)/A,tm);if(tb<=ta)continue;const int K=3;float x=R.f();for(int k=0;k<K;k++){float t=ta+(tb-ta)*(k+x)/K;V p=o0+d0*t;float mb,ms,ml;moon(p,Lm,mb,ms,ml);if(ms<=0)continue;MODE=0;if(blocked(w,p,Lm,0.f,q.len))continue;out+=sc*(ms*q.haze*ph*s.sig*dens(p.y)*drift(p)*expf(-s.sig*t)*(tb-ta)/K);}if(SHF.size()>1&&0)break;}
        for(auto&q:PUF){V u=o0-V(q.c);float B=dot(u,d0),C=dot(u,u)-q.r*q.r,D=B*B-C;if(D<=0)continue;D=sqrtf(D);float ta=max(-B-D,0.f),tb=min(-B+D,tm);if(tb<=ta)continue;const int K=3;float x=R.f();for(int k=0;k<K;k++){float t=ta+(tb-ta)*(k+x)/K;V p=o0+d0*t;V z=p-V(q.c);float r=len(z)/q.r,f=fbm(z*(2.2f/q.r)+V(q.t,-q.t*.6f,q.t*.3f),3);float dn=q.dens*max(0.f,ss(1.f,.25f,r+f*.9f))*(tb-ta)/K;if(dn<=0)continue;float mb,ms,ml;moon(p,Lm,mb,ms,ml);V li=L*.6f;MODE=0;if(ms+mb>0&&!blocked(w,p,Lm,0.f,ms>0?ml:w->far_))li+=sc*((ms+mb)*(ph*.8f+.03f));out=out*expf(-dn)+li*(1-expf(-dn));}}
"""+s[b:]
# baking
rep("V e=V(s.sunc)*(q*nl);memcpy(&D[i*3],&e,12);}MODE=0;});\n    for(int it=0;it<rounds;it++){w->Ed","V e=V(s.sunc)*(q*nl*(MBASE+.0f));memcpy(&D[i*3],&e,12);{float mb,ms,ml;moon(p,L,mb,ms,ml);if(ms>0){float q2=0;for(int k=0;k<4;k++){float a=6.2831853f*R.f(),r=sqrtf(R.f())*.02f;MODE=2;if(!blocked(w,o,unit(L+t*(cosf(a)*r)+b*(sinf(a)*r)),1e-3f,ml))q2+=.25f;}V e2=e+V(s.sunc)*(q2*nl*ms);memcpy(&D[i*3],&e2,12);}}}MODE=0;});\n    for(int it=0;it<rounds;it++){w->Ed")
rep("V E(m.em);G+=(m.kind==VEIN||m.kind==GEM?E:E*al)*3.1416f;","V E(m.em);if(m.kind==GEM)E=tealed(E,p+N2*1.5e-3f+d*r.ray.tfar);G+=(m.kind==VEIN||m.kind==GEM?E:E*al)*3.1416f;")
# crisp glints when the light was drawn small
rep("            sum+=C*(1-ks)+V(S0)*ks;}","            sum+=C*(1-ks)+V(S0)*ks;if(CRISP>0&&ok&&h.mat==-1-EYE&&EYS.size())sum+=glints(w,h.p,d);}")
# where everything was and will be
rep("struct Dyn{vector<float>v;vector<uint32_t>f;int id;};","struct Dyn{vector<float>v;vector<uint32_t>f;int id;vector<float>p0,p1;};")
s=s.rstrip();assert s.endswith('}');s=s[:-1]+"""
void wood_moon(float base,int n,const float*r,int nv,const float*v,float misty,float mistf){MBASE=base;MISTY=misty;MISTF=mistf;SHF.assign((const Shaft*)r,(const Shaft*)r+n);VEI.assign((const Veil*)v,(const Veil*)v+nv);}
void wood_puffs(int n,const float*r){PUF.assign((const Puff*)r,(const Puff*)r+n);}
void wood_eyes(int n,const float*r,int m,const float*g,float crisp){EYS.assign((const Eye*)r,(const Eye*)r+n);GLI.assign((const Glint*)g,(const Glint*)g+m);CRISP=crisp;}
void wood_wave(const float*r){WON=r!=0;if(r)memcpy(&WAV,r,sizeof WAV);}
void wood_rings(int n,const float*r){RIN.assign((const Ring*)r,(const Ring*)r+n);}
void wood_teal(int n,const float*r){TEA.assign((const Teal*)r,(const Teal*)r+n);}
void wood_dynpos(World*w,int k,int n,const float*a,const float*b){Dyn&d=w->dy[k];d.p0.assign(a,a+(size_t)n*3);d.p1.assign(b,b+(size_t)n*3);}
// how far every dot travels while the shutter is open. cams: at opening, in the middle, at closing. out: x, y (dots), depth
void wood_motion(World*w,const float*ca,const float*cm,const float*cb,int W,int H,float*out){
    const Cam&A=*(const Cam*)ca,&M=*(const Cam*)cm,&B=*(const Cam*)cb;V o(M.p),X(M.R),Y(M.R+3),Z(M.R+6);prep(w);auto proj=[&](const Cam&c,V p,float&x,float&y){V q=p-V(c.p);float z=max(dot(q,V(c.R+6)),.02f);x=((dot(q,V(c.R))/z-c.ox)/c.tw+1)*.5f*W;y=(1-(dot(q,V(c.R+3))/z-c.oy)/(c.tw*H/W))*.5f*H;};
    par(w,H,[&](int y){for(int x=0;x<W;x++){float px=(2*(x+.5f)/W-1)*M.tw+M.ox,py=(1-2*(y+.5f)/H)*M.tw*H/W+M.oy;V d=unit(Z+X*px+Y*py);Hit h;MODE=0;bool ok=trace(w,o,d,M.clipn,w->far_*2,h);float z=ok?h.t:w->far_;V p=o+d*z,p0=p,p1=p;if(ok&&h.geom>=2&&h.geom<6){const Dyn&D=w->dy[h.geom-2];if(D.p0.size()*4==D.v.size()-4){const uint32_t*F=&D.f[(size_t)h.prim*3];float q[3];bary(D.p0.data(),3,F,h.fu,h.fv,3,q);p0=V(q);bary(D.p1.data(),3,F,h.fu,h.fv,3,q);p1=V(q);}}float a,b,c,e;proj(A,p0,a,b);proj(B,p1,c,e);float*O=out+3*((size_t)y*W+x);O[0]=c-a;O[1]=e-b;O[2]=z*dot(d,Z);}});}
// motes in the air. rows: place(3) size(m) colour in moonlight(3) own light(3). added to a picture
void wood_motes(World*w,const float*cam,int W,int H,int n,const float*r,float*img){const Cam&c=*(const Cam*)cam;V o(c.p),X(c.R),Y(c.R+3),Z(c.R+6),Lm(w->s.sun);float fx=W*.5f/c.tw;prep(w);
    for(int i=0;i<n;i++){const float*q=r+10*(size_t)i;V p(q);V v=p-o;float z=dot(v,Z);if(z<.04f)continue;float x=(dot(v,X)/z-c.ox)*fx+W*.5f,y=H*.5f-(dot(v,Y)/z-c.oy)*fx;float sp=q[3]*fx/z,co=c.lens*fabsf(1/z-1/c.focus)*fx,R=sqrtf(sp*sp+co*co+.45f);if(x<-R||y<-R||x>W+R||y>H+R||R>90)continue;float vis=0;const int K=co>3?6:1;for(int k=0;k<K;k++){V e=o;if(K>1){float a=2.4f*k,s_=sqrtf((k+.5f)/K)*c.lens;e=o+X*(cosf(a)*s_)+Y*(sinf(a)*s_);}V u=p-e;float L=len(u);MODE=0;if(!blocked(w,e,u/L,c.clipn,L-q[3]))vis+=1.f/K;}if(vis<=0)continue;float mb,ms,ml;moon(p,Lm,mb,ms,ml);float li=0;MODE=0;if(ms+mb>.001f&&!blocked(w,p,Lm,1e-3f,ms>0?ml:w->far_))li=ms+mb;V d=unit(v);float ph=hg(dot(d,Lm),.55f)*4;V C=V(q+4)*(li*ph)+V(q+7);C=C*(vis*expf(-w->s.sig*z)*min(sp*sp,900.f)/(R*R));
        int x0=max(0,(int)(x-R-1)),x1=min(W-1,(int)(x+R+1)),y0=max(0,(int)(y-R-1)),y1=min(H-1,(int)(y+R+1));for(int b=y0;b<=y1;b++)for(int a=x0;a<=x1;a++){float dd=sqrtf((a+.5f-x)*(a+.5f-x)+(b+.5f-y)*(b+.5f-y));float k=cl(R+.5f-dd);if(R>3)k*=.75f+.35f*ss(R*.55f,R*.95f,dd);if(k<=0)continue;float*I=img+3*((size_t)b*W+a);I[0]+=C.x*k;I[1]+=C.y*k;I[2]+=C.z*k;}}}
// smear: every dot along its own way while the shutter is open. mv: x, y (dots), depth
void wood_smear(World*w,int W,int H,const float*in,const float*mv,int N,int K,float*out){
    int tw=(W+K-1)/K,th=(H+K-1)/K;vector<float>tm((size_t)tw*th*2,0),nm((size_t)tw*th*2,0);auto cap=[&](float&x,float&y){float l=sqrtf(x*x+y*y);if(l>2*K){x*=2*K/l;y*=2*K/l;}};
    vector<float>v((size_t)W*H*2);for(size_t i=0;i<(size_t)W*H;i++){float a=mv[i*3],b=mv[i*3+1];cap(a,b);v[i*2]=a;v[i*2+1]=b;}
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){float*t=&tm[((size_t)(y/K)*tw+x/K)*2];const float*q=&v[((size_t)y*W+x)*2];if(q[0]*q[0]+q[1]*q[1]>t[0]*t[0]+t[1]*t[1]){t[0]=q[0];t[1]=q[1];}}
    for(int y=0;y<th;y++)for(int x=0;x<tw;x++){float*n=&nm[((size_t)y*tw+x)*2];for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int X=x+a,Y=y+b;if(X<0||Y<0||X>=tw||Y>=th)continue;const float*q=&tm[((size_t)Y*tw+X)*2];if(q[0]*q[0]+q[1]*q[1]>n[0]*n[0]+n[1]*n[1]){n[0]=q[0];n[1]=q[1];}}}
    par(w,H,[&](int y){for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;uint32_t h=hs(x,y,7);h^=h>>15;h*=0x85ebca6bu;h^=h>>13;h*=0xc2b2ae35u;h^=h>>16;float j=((h&1023)+.5f)/1024-.5f;int tx=min(max((int)((x+.5f)/K+(((h>>10)&1023)/1023.f-.5f)*.7f),0),tw-1),ty=min(max((int)((y+.5f)/K+(((h>>20)&1023)/1023.f-.5f)*.7f),0),th-1);const float*n=&nm[((size_t)ty*tw+tx)*2];float ln=sqrtf(n[0]*n[0]+n[1]*n[1]);if(ln<1.f){memcpy(out+i*3,in+i*3,12);continue;}
        float vx=v[i*2],vy=v[i*2+1],lx=max(sqrtf(vx*vx+vy*vy)*.5f,.5f),zx=mv[i*3+2];float wt=1/lx;V s=V(in+i*3)*wt;
        for(int k=0;k<N;k++){float t=((k+.5f+j)/N*2-1)*.5f;float X=x+n[0]*t,Y=y+n[1]*t;int a=(int)floorf(X+.5f),b=(int)floorf(Y+.5f);if(a<0||b<0||a>=W||b>=H)continue;size_t q=(size_t)b*W+a;if(q==i)continue;float d=sqrtf((X-x)*(X-x)+(Y-y)*(Y-y)),ly=max(sqrtf(v[q*2]*v[q*2]+v[q*2+1]*v[q*2+1])*.5f,.5f),zy=mv[q*3+2],e=.015f*min(zx,zy)+.002f;float f=cl(1-(zy-zx)/e),g=cl(1-(zx-zy)/e);
            float A=f*cl(1-d/ly)+g*cl(1-d/lx)+(1-ss(.95f*ly,1.05f*ly,d))*(1-ss(.95f*lx,1.05f*lx,d))*2;s+=V(in+q*3)*A;wt+=A;}
        s=s*(1/wt);out[i*3]=s.x;out[i*3+1]=s.y;out[i*3+2]=s.z;}});}
}
"""
open('engine/wood.cpp','w').write(s)
