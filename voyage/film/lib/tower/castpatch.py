"""makes wood.cpp here from the painter's own (S/painter/terror/engine/wood.cpp): sheer cloth that is really looked through, gold thread, materials and pictures that can be added later.  sh make.sh   ·   sh make.sh him /…/film/work/him/engine/wood.cpp  does the same to another copy of the painter, into castbuild/him"""
import os,sys
H=sys.argv[2] if len(sys.argv)>2 else os.path.dirname(os.path.abspath(__file__));s=open(sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/s/342291951561/scratchpad/painter/terror/engine/wood.cpp').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r("CUBE,FUR,EYE,METAL,BONE};","CUBE,FUR,EYE,METAL,BONE,SHEER,CLOTH};")
# sheer cloth: the looking ray stops at it (and goes on behind it, below), every other ray passes as often as the cloth has holes
r("const Mat&m=w->mt[(int)A[11]-100];if(m.cut>0&&m.map>=0){","const Mat&m=w->mt[(int)A[11]-100];if(m.kind==SHEER&&m.map>=0){const float*B=&D.v[(size_t)F[1]*12],*C=&D.v[(size_t)F[2]*12];float u=h->u,v=h->v,k=1-u-v;float al=w->tx[m.map].alpha(A[9]*k+B[9]*u+C[9]*v,A[10]*k+B[10]*u+C[10]*v)*m.bk;if(MODE==0){if(al<.02f)a->valid[0]=0;}else{int z[3];memcpy(z,&p,12);if(al*.8f<((hs(z[0],z[1],z[2])&1023)+.5f)/1024)a->valid[0]=0;}}\n        else if(m.cut>0&&m.map>=0){")
# light that a moving, picture-wearing thing gives back: sky, and the sun only where the sun reaches
r("if(light){h.E=(V(s.sky)*V(s.gain[1])*2.2f+V(s.sunc)*V(s.gain[0])*.30f);h.uvd=1;}","if(light){h.E=V(s.sky)*V(s.gain[1])*1.5f;float nl=dot(h.n,V(s.sun));if(nl*dot(h.n,d)>0)nl=0;nl=fabsf(nl);if(nl>.02f&&!blocked(w,h.p+h.ng*(dot(h.ng,V(s.sun))>0?6e-4f:-6e-4f),V(s.sun),3e-4f,w->far_))h.E+=V(s.sunc)*V(s.gain[0])*nl;h.uvd=1;}")
r("static bool trace(const World*w,V o,V d,float tn,float tf,Hit&h,bool light=false){","static inline bool blocked(const World*w,V o,V d,float tn,float tf);\nstatic bool trace(const World*w,V o,V d,float tn,float tf,Hit&h,bool light=false){")
r("    if(m.kind==METAL){S.spec=.5f;S.rough=min(S.rough,.38f);}","    if(m.kind==METAL){S.spec=.5f;S.rough=min(S.rough,.38f);}\n    if(m.kind==SHEER||m.kind==CLOTH){float y=min(S.alb.x,S.alb.y*1.6f),g=ss(.16f,.42f,y-S.alb.z*1.1f);S.spec=mix(m.spec,.55f,g);S.rough=mix(S.rough,.34f,g);S.trans*=1-.8f*g;if(m.nrm<0){float f=noise(h.p*V(900.f));nx+=(h.T*T1*f+h.B*B1*noise(h.p*V(900.f)+V(5.f)))*(.10f*(1-ss(.8f,3.f,near)));}}")
r("d+=V(min(ggx(nh,al)*F*G,60.f)*nl);}return d;}","V sp(min(ggx(nh,al)*F*G,60.f)*nl);if(S.kind>=SHEER&&S.spec>.1f)sp=sp*mix(V(1.f),S.alb*2.f,cl((S.spec-.1f)*2.5f));d+=sp;}return d;}")
# the looking ray goes through the veil
r("const Set&s=w->s;V out(0.f),T(1.f);float tn=clipn;V o0=o,d0=d;float t0=-1;","const Set&s=w->s;V out(0.f),T(1.f);float tn=clipn;V o0=o,d0=d;float t0=-1,Tv=1,tv=0;V vo(0.f),va(0.f);int nv=0;")
r("    for(int b=0;b<7;b++){Hit h;MODE=0;bool ok=trace(w,o,d,tn,w->far_*2,h);if(b==0){","""    for(int b=0;b<7;b++){Hit h;MODE=0;bool ok=trace(w,o,d,tn,w->far_*2,h);if(b==0&&ok)h.t+=tv;
        if(ok&&h.mat>=0&&w->mt[h.mat].kind==SHEER&&nv<14){nv++;V wo=d*-1.f;const Mat&m=w->mt[h.mat];Surf S=stuff(w,h,wo);float a=cl(w->tx[m.map].alpha(h.u,h.v)*m.bk);{float q[4];float l=log2f(max(h.t*LODK*h.uvd*w->tx[m.map].w,1e-6f));w->tx[m.map].at(h.u,h.v,l,true,q);a=cl(q[3]*m.bk);}a=1-powf(1-a,1/max(fabsf(dot(h.ng,wo)),.35f));   // thread seen edge on hides more
            V c=direct(w,S,h.p,h.ng,wo,R,u1,u2)+gather(w,S,h.p,h.ng,wo,R.f(),R.f());float m1=mx(c);if(m1>s.clampv*2)c=c*(s.clampv*2/m1);
            if(b==0){float Tr=expf(-s.sig*h.t);vo+=(c*Tr+V(s.fogc)*V(s.gain[1])*(1-Tr))*(Tv*a);va+=S.alb*(Tv*a);Tv*=1-a;tv=h.t;}else{out+=T*c*a;T=T*(1-a);}
            o=h.p;tn=3e-4f;b--;continue;}
        if(b==0){""")
# what is behind the veil, dimmed by it, and the veil itself in front
r("        for(int i=0;i<s.nl;i++){const Lamp&q=s.la[i];if(q.fog<=0)continue;V r=o0-V(q.p);","        if(nv){out=out*Tv+vo;if(aux){aux[0]=va.x+aux[0]*Tv;aux[1]=va.y+aux[1]*Tv;aux[2]=va.z+aux[2]*Tv;}nv=0;}\n        for(int i=0;i<s.nl;i++){const Lamp&q=s.la[i];if(q.fog<=0)continue;V r=o0-V(q.p);")
r("    if(s.void_>0){float t=t0;","    if(nv){out=out*Tv+vo;if(aux){aux[0]=va.x+aux[0]*Tv;aux[1]=va.y+aux[1]*Tv;aux[2]=va.z+aux[2]*Tv;}}\n    if(s.void_>0){float t=t0;")
# the same in the sharp second look
r("Hit h;MODE=0;bool ok=trace(w,o,d,c.clipn,w->far_*2,h);float z=ok?h.t:1e4f;V n(0.f),al(1.f);bool plain=ok;","""Hit h;MODE=0;bool ok=trace(w,o,d,c.clipn,w->far_*2,h);float Tv=1,tv=0,z1=0;V va(0.f);for(int e=0;e<14&&ok&&h.mat>=0&&w->mt[h.mat].kind==SHEER;e++){const Mat&m=w->mt[h.mat];h.t+=tv;Surf F=stuff(w,h,d*-1.f);float q4[4];w->tx[m.map].at(h.u,h.v,log2f(max(h.t*LODK*h.uvd*w->tx[m.map].w,1e-6f)),true,q4);float a=cl(q4[3]*m.bk);a=1-powf(1-a,1/max(fabsf(dot(h.ng,d)),.35f));va+=F.alb*(Tv*a);Tv*=1-a;tv=h.t;if(!z1)z1=h.t;ok=trace(w,h.p,d,3e-4f,w->far_*2,h);}if(ok)h.t+=tv;
            float z=ok?h.t:1e4f;V n(0.f),al(1.f);bool plain=ok;""")
r("            float vz=z*dot(d,Z),b=c.lens>0?","            if(Tv<1){al=va+al*Tv;plain=true;}\n            float vz=(Tv<.6f?z1:z)*dot(d,Z),b=c.lens>0?")
r("void wood_mats(World*w,int n,const Mat*m){w->mt.assign(m,m+n);}","void wood_mats(World*w,int n,const Mat*m){w->mt.assign(m,m+n);}\nint wood_nmats(World*w){return w->mt.size();}int wood_ntex(World*w){return w->tx.size();}\nint wood_addmats(World*w,int n,const Mat*m){int k=w->mt.size();w->mt.insert(w->mt.end(),m,m+n);return k;}")
open(H+'/wood.cpp','w').write(s)
