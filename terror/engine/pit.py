"""square holes in the ground that can move.   import pit BEFORE pine / hollow: it swaps the painter for the one that knows holes.
   import pit; from pine import *; w=pine('A'); pit.ready(w); h=pit.Hole(ground=y); h.put(w,[h.box(x,z,half,...)]) ; v,f=h.walls(...)"""
import sys,os,ctypes as ct;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import numpy as np,math,subprocess
from paths import BUILD
SO=BUILD+'/pit.so'
# a few lines of the painter are changed for this film, in a copy (wood8.cpp in the build folder). the painter's own file is not touched
PATCH=[('float wt=1-ss(.02f,.10f,h.p.y+.02f*noise(h.p*23.f));','float wt=1-ss(.02f,.10f,h.p.y+.02f*noise(h.p*23.f));if(h.geom>=2&&fabsf(h.n.y)<.7f)wt=0;'),      # it makes everything low down wet: walls of earth stay dry
       ('if(p.y<.02f)c=c*caustic(w,p)','if(p.y<.02f&&S.geo<2)c=c*caustic(w,p)'),('float rough,spec,trans;int kind;};','float rough,spec,trans;int kind;int geo=0;};'),('S.rough=min(max(S.rough,.06f),1.f);','S.rough=min(max(S.rough,.06f),1.f);if(h.geom>=2&&h.geom<7&&h.mat>=0)S.spec*=min(1.f,(h.col.x+h.col.y+h.col.z)*1.1f);'),      # earth painted dark does not shine either
       ('Surf S;S.em=V(0.f);S.trans=0;','Surf S;S.geo=h.geom;S.em=V(0.f);S.trans=0;')]                                                                                          # and it thinks everything lower than the brook is under water: a hole is not
if not os.path.exists(SO) or os.path.getmtime(SO)<max(os.path.getmtime(HERE+'/'+f) for f in('pit.cpp','wood.cpp')):
    _s=open(HERE+'/wood.cpp').read()
    for _a,_b in PATCH:assert _s.count(_a)==1,_a;_s=_s.replace(_a,_b)
    open(BUILD+'/wood8.cpp','w').write(_s)
    e=os.path.dirname(BUILD)+'/build';subprocess.run(['g++','-O3','-march=native','-ffast-math','-fno-finite-math-only','-shared','-fPIC','-pthread','-w',f'-I{BUILD}',f'-I{HERE}',f'-I{e}/embree/include',f'-I{e}/oidn/include','-o',SO+'.new',HERE+'/pit.cpp',f'-L{e}/embree/lib',f'-L{e}/oidn/lib','-lembree4','-lOpenImageDenoise','-Wl,-rpath,$ORIGIN/embree/lib:$ORIGIN/oidn/lib'],check=True);os.replace(SO+'.new',SO)
import wood
wood.D=D=ct.CDLL(SO);D.wood_new.restype=ct.c_void_p
class Pit(ct.Structure):_fields_=[('c',ct.c_float*3),('x',ct.c_float*3),('y',ct.c_float*3),('z',ct.c_float*3),('top',ct.c_float),('s',ct.c_float*2)]
A=np.array
class Beam(ct.Structure):_fields_=[('c',ct.c_float*3),('d',ct.c_float*3),('r',ct.c_float),('wob',ct.c_float),('near',ct.c_float),('seed',ct.c_float)]
def beams(L):
    """gaps in the leaves, so that a patch of sun falls just where you want it. [(the lit place, the sun's direction, how wide, how ragged 0..1, how near things still throw a shadow, seed)]"""
    q=(Beam*8)()
    for k,(c,d,r,*m) in enumerate(L):
        m=list(m)+[.35,.7,1.][len(m):];d=np.asarray(d,float);d=d/np.linalg.norm(d);q[k].c[:]=[float(a) for a in c];q[k].d[:]=list(d);q[k].r=r;q[k].wob,q[k].near,q[k].seed=m
    D.pit_beams(len(L),q)
def ready(w,ground=('ground',),rooted=lambda q:True):
    """tell the painter where every plant and stone stands, so that what stands on the hole goes with it. big things (the log, trees, boulders) are only cut inside the hole"""
    d=w.dir;big=('giant','pine','snag','boulder','brook','bridge','stump','mound','lean','poolstone','perch');r=np.full((len(w.pieces),2),1e9,np.float32)
    for i,q in enumerate(w.pieces):
        if 'x' not in q or q['piece'] in ground or any(b in q['piece'] for b in big) or not rooted(q):continue
        r[i]=q['x'],q['z']
    root=np.ascontiguousarray(r[w.facepiece],np.float32);D.pit_ready(w.w,len(root),root.ctypes.data_as(ct.c_void_p))
def holes(L):
    """[dict(c, x, y, z, top)]  c the middle of the mouth, x y z directions as long as half the size"""
    q=(Pit*8)()
    for k,h in enumerate(L):
        for n in 'cxyz':getattr(q[k],n)[:]=[float(a) for a in h[n]]
        q[k].top=h.get('top',.05);q[k].s[0]=h.get('cubetop',.6)
    D.pit_set(len(L),q)
def frame(at,yaw,half,deep,up=(0,1,0)):
    """a square hole: at the middle of its mouth, half its width, how deep"""
    up=A(up,float);up/=np.linalg.norm(up);f=A([math.sin(yaw),0,math.cos(yaw)]);f=f-up*(f@up);f/=np.linalg.norm(f);s=np.cross(up,f);return dict(c=A(at,float),x=s*half,y=up*deep*.5,z=f*half,deep=deep,half=half,up=up)
def _noise(seed,n=64):
    r=np.random.default_rng(seed);g=r.random((n,n));return lambda u,v:_bi(g,u,v,n)
def _bi(g,u,v,n):
    i=np.floor(u).astype(int);j=np.floor(v).astype(int);a=u-i;b=v-j;a=a*a*(3-2*a);b=b*b*(3-2*b);q=lambda x,y:g[x%n,y%n];return (q(i,j)*(1-a)+q(i+1,j)*a)*(1-b)+(q(i,j+1)*(1-a)+q(i+1,j+1)*a)*b
class Inside:
    """what you see when you look in: needle litter at the lip, then earth in soft bands, threads of root, small stones, a flat floor of trodden earth"""
    def __init__(s,seed=5,n=26,m=22,soil=100,stone=103):
        s.n,s.m=n,m;s.dark=.045;s.least=.05;s.a=_noise(seed);s.b=_noise(seed+1);s.r=np.random.default_rng(seed);s.soil,s.stone=soil,stone;r=s.r
        s.roots=[(r.random()*4,.02+.10*r.random(),.05+.10*r.random(),.0011+.0018*r.random(),r.normal(size=3)) for _ in range(34)];s.rocks=[(r.random()*4,.12+.8*r.random(),.008+.014*r.random(),r.normal(size=3)) for _ in range(20)]
    def __call__(s,h,ground=None,lip=.006,floor=None):
        """h from frame(). ground(x,z): the wood's own height, so the lip follows it"""
        n,m=s.n,s.m;c,X,Y,Z=h['c'],h['x'],h['up'],h['z'];deep=h['deep'];V,F=[],[];base=0
        def add(o,f):
            nonlocal base;V.append(np.asarray(o,np.float32));F.append(np.asarray(f)+base);base+=len(o)
        def edge(t):
            """once round the mouth, t 0..4, and which way is in"""
            k=np.floor(t).astype(int)%4;u=(t-np.floor(t))*2-1;a=np.where(k==0,u,np.where(k==1,1,np.where(k==2,-u,-1)));b=np.where(k==0,-1,np.where(k==1,u,np.where(k==2,1,-u)));inn=np.stack([np.where(k==1,-1,np.where(k==3,1,0)),np.where(k==0,1,np.where(k==2,-1,0))],1);return a,b,inn
        def place(a,b,y):return c+a[:,None]*X+b[:,None]*Z+y[:,None]*Y
        def lipy(a,b):
            if ground is None:return np.zeros(len(a))
            q=place(a,b,np.zeros(len(a)));return np.array([(ground(x,z)-y)*Y[1] for x,y,z in q])
        hx=X/np.linalg.norm(X);hz=Z/np.linalg.norm(Z);far=lambda q:s.least+(1-s.least)*np.exp(-np.maximum(q-.012,0)/s.dark)          # the deeper, the darker: a hole in full sun must look like a hole, not like a plank
        small=np.clip((deep-.05)/.08,0,1)          # stones and roots only show when it is really open: while the floor comes up they would lie on the flat ground
        for side in range(4):
            u=np.linspace(0,1,n);t=side+np.clip(u,0,.99999);a,b,inn=edge(t);top=lipy(a,b)+lip;w=np.linspace(0,1,m)**1.25;W=np.repeat(w[:,None],n,1);U=np.repeat(u[None],m,0);y=top[None]*(1-W)-deep*W
            wob=(s.a(U*9+side*11,W*8)-.5)*.018+(s.b(U*26+side*30,W*21)-.5)*.008;wob*=np.minimum(1,np.minimum(U,1-U)*9)*np.where(W<.02,.3,1.);P=c+a[None,:,None]*X+b[None,:,None]*Z+y[...,None]*Y+(inn[None,:,0:1]*hx+inn[None,:,1:2]*hz)*wob[...,None];P=P.reshape(-1,3)
            i=(np.arange(m-1)[:,None]*n+np.arange(n-1)[None]).ravel();f=np.concatenate([np.stack([i,i+1,i+n],1),np.stack([i+1,i+n+1,i+n],1)]);nr=inn[0,0]*hx+inn[0,1]*hz;fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);N=np.zeros_like(P);[np.add.at(N,f[:,k],fn) for k in range(3)];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;N*=np.sign((N@nr).mean())
            band=s.a(U*2.2+side*9+3,W*7+5).ravel();gr=s.b(U*30+side*33,W*28).ravel();hum=np.clip(1-(W.ravel()*deep)/.035,0,1);col=A([.62,.44,.30])*(.55+.8*band[:,None])*(.7+.6*gr[:,None]);col=col*(1-hum[:,None])+A([.55,.50,.40])*hum[:,None]*(.7+.6*gr[:,None]);col=col*far(W.ravel()*deep)[:,None]
            o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=col;o[:,9]=(U.ravel()+side)*np.linalg.norm(X)*2/.8;o[:,10]=W.ravel()*deep/.8;o[:,11]=s.soil;add(o,f)
        k=n;g=np.linspace(-1,1,k);AA,BB=np.meshgrid(g,g,indexing='ij');a,b=AA.ravel(),BB.ravel();fy=-deep+(s.a(a*5+7,b*5+9)-.5)*.014+(s.b(a*17,b*17)-.5)*.005
        P=place(a,b,fy);i=(np.arange(k-1)[:,None]*k+np.arange(k-1)[None]).ravel();f=np.concatenate([np.stack([i,i+1,i+k],1),np.stack([i+1,i+k+1,i+k],1)]);o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=Y;o[:,6:9]=A([.60,.45,.33])*(.6+.7*s.b(a*20+3,b*20+8)[:,None])*far(np.full(1,deep))[0];o[:,9]=a*np.linalg.norm(X)/.8;o[:,10]=b*np.linalg.norm(Z)/.8;o[:,11]=s.soil;add(o,f)
        for t,dp,L,rad,j in s.roots:
            if small<=0:break
            rad=rad*small;L=L*(.3+.7*small)
            a,b,inn=edge(A([t]));p=place(a,b,A([-(dp*min(1,deep/.2))]))[0];nr=inn[0,0]*hx+inn[0,1]*hz;q=np.linspace(0,1,9);sway=.25*h.get('sway',0.);line=p[None]+nr*(np.sin(q*1.9)*L*.42)[:,None]-Y*(q**1.7*L*.8*min(1,deep/.18))[:,None]+(j*.012)*(q*np.sin(q*6+j[0]*4))[:,None]+hx*(sway*q**2*L)[:,None];tg=np.gradient(line,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;e1=np.cross(tg,A([.3,.2,.9]));e1/=np.linalg.norm(e1,axis=1,keepdims=True);e2=np.cross(tg,e1);an=np.arange(5)/5*2*np.pi;rr=rad*(1-.8*q);o=np.zeros((45,12),np.float32);nn=np.cos(an)[None,:,None]*e1[:,None]+np.sin(an)[None,:,None]*e2[:,None];o[:,:3]=(line[:,None]+nn*rr[:,None,None]).reshape(-1,3);o[:,3:6]=nn.reshape(-1,3);o[:,6:9]=A([.36,.24,.15])*(.7+.5*abs(j[1])%1.)*far((c-line)@Y).repeat(5)[:,None];o[:,9]=.75;o[:,11]=0;i=np.arange(8)[:,None]*5+np.arange(5)[None];i2=np.arange(8)[:,None]*5+(np.arange(5)[None]+1)%5;add(o,np.concatenate([np.stack([i.ravel(),i2.ravel(),i.ravel()+5],1),np.stack([i2.ravel(),i2.ravel()+5,i.ravel()+5],1)]))
        from terror import _ball
        for t,dp,rad,j in s.rocks:
            rad=rad*min(max((deep-.15)/.08,0),1)*min(max((dp*deep-.010)/(rad*1.3),0),1)          # pale stones in a shallow hole look like teeth
            if rad<.001:continue
            a,b,inn=edge(A([t]));p=place(a,b,A([-dp*deep]))[0];o,f=_ball(p,rad,A([.20,.19,.18])*(.7+.5*abs(j[0])%1.)*far(np.full(1,dp*deep))[0],.6,0,8);o=np.array(o,np.float32);d=o[:,:3]-p;o[:,:3]=p+d*(1+.25*np.sin(d@(j*300)))[:,None];add(o,f)
        return np.concatenate(V),np.concatenate(F).astype(np.uint32)
