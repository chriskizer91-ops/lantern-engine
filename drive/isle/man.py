"""The man at the steel pan:  python3 man.py -> data/isle/man.bin
He sits facing +x, y up, his right hand towards +z; nought is the place he sits on, metres. The body is clay (clay.py);
his open shirt and wide trousers are real cloth let fall on it (cloth.c). Every corner knows which two bones carry it."""
import os,sys,ctypes,subprocess,tempfile,numpy as np;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from clay import *;from pack import Pack
from scipy.sparse import coo_matrix
# ---- where his joints are ----
J=dict(hip=[.0,.105,0],waist=[-.045,.215,0],chest=[-.015,.40,0],neck=[.040,.570,0],skull=[.078,.668,0],
 shR=[.045,.535,.178],shL=[.045,.535,-.178],elR=[.145,.292,.300],elL=[.130,.290,-.292],wrR=[.375,.455,.205],wrL=[.362,.468,-.195],
 hR=[.015,.095,.092],hL=[.015,.095,-.092],knR=[.405,.115,.285],knL=[.395,.135,-.268],anR=[.455,-.312,.285],anL=[.300,-.292,-.225])
J={k:A(*v) for k,v in J.items()};SOLE=-.392
def frame(X,up):X=nrm(X);Z=nrm(np.cross(X,nrm(up)));return np.stack([X,np.cross(Z,X),Z])       # rows: ahead, up, right
def put(v,R,o,m=1):                                                                            # clay made in a limb's own frame, set in the world (m=-1: the mirror of it)
    out=[]
    for f,lo,hi in v:
        c=np.array([[x,y,z] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])],np.float32)*A(1,1,m)@R+o
        out.append((lambda p,f=f:f(((p-o)@R.T)*A(1,1,m)),c.min(0),c.max(0)))
    return out
# ---- head: x ahead, y up, from between the ears ----
HEAD=frame(nrm(A(.955,-.30,.03)),A(0,1,0));HC=J['skull']+A(.034,.062,0)
def head(F):
    P=lambda v:put(v if isinstance(v,list) else [v],HEAD,HC)
    F.add(P(ell((-.016,.034,0),(.096,.086,.074))),.01);F.add(P(ell((.030,.034,0),(.056,.058,.060))),.03);F.add(P(ell((.026,-.028,0),(.060,.074,.056))),.035)
    F.add(P([ell((.050,-.016,.044),(.021,.013,.017)),ell((.050,-.016,-.044),(.021,.013,.017))]),.022)                                  # cheekbones
    F.add(P([cap((-.010,-.048,.052),(.058,-.092,.013),.013,.016),cap((-.010,-.048,-.052),(.058,-.092,-.013),.013,.016),cap((-.012,-.010,.058),(-.010,-.050,.052),.012,.013),cap((-.012,-.010,-.058),(-.010,-.050,-.052),.012,.013)]),.03)   # jaw
    F.add(P(ell((.074,-.096,0),(.017,.014,.019))),.02);F.add(P(ell((.072,-.060,0),(.022,.026,.029))),.02)
    F.add(P([cap((.076,.027,.010),(.063,.030,.043),.0095,.0085),cap((.076,.027,-.010),(.063,.030,-.043),.0095,.0085)]),.018)            # brow
    F.add(P([ell((.092,.008,.031),(.017,.0115,.019)),ell((.092,.008,-.031),(.017,.0115,.019))]),.016,carve=True)
    F.add(P([ell((.0655,.008,.031),(.0145,.0105,.0145)),ell((.0655,.008,-.031),(.0145,.0105,.0145))]),.004)                            # eyes, lids down on the drum
    F.add(P(cap((.080,.022,0),(.105,-.024,0),.0078,.0112)),.012);F.add(P([ell((.094,-.029,.0125),(.0125,.0085,.0085)),ell((.094,-.029,-.0125),(.0125,.0085,.0085))]),.007)
    F.add(P([ell((.0885,-.0545,.009),(.0095,.0062,.0155)),ell((.0885,-.0545,-.009),(.0095,.0062,.0155))]),.006);F.add(P(ell((.0865,-.0695,0),(.0105,.0075,.0205))),.006);F.add(P(cap((.099,-.0618,-.02),(.099,-.0618,.02),.0028)),.004,carve=True)
    for s in (1,-1):
        R=frame(A(.95,.18,-.25*s),A(0,1,0));e=P(ell((-.014,-.004,.074*s),(.019,.031,.0065),R));F.add(e,.006);F.add(P(ell((-.008,-.002,.0815*s),(.010,.018,.005),R)),.004,carve=True)
# ---- a hand holding a stick: x from the wrist to the knuckles, y the back of the hand, z the thumb's side ----
STICK=(A(.022,-.0290,-.022),A(.312,-.052,.066))                                                 # its butt in the palm, its rubber tip
def hand():
    v=[(box((.046,-.002,.0),(.040,.0115,.036),None,.011),.012),(ell((.030,-.012,.026),(.034,.014,.016)),.014),(ell((.036,-.012,-.024),(.034,.012,.013)),.014),(cap((-.035,0,0),(.020,-.001,0),.0255,.0235),.018)]
    v[3]=(ell((-.004,0,0),(.040,.0185,.0265)),.02)
    fingers=[]
    for z,a,s in ((.030,.62,1.02),(.0105,.80,1.10),(-.0095,.92,1.03),(-.0275,1.02,.84)):          # first finger opens out along the stick, the others curl round it
        p=A(.084,-.001,z);q=[p];t=a
        for l,b in ((.040*s,0),(.026*s,1.22 if z<.02 else 1.02),(.020*s,.95 if z<.02 else .8)):t+=b;p=p+l*A(np.cos(t),-np.sin(t),(.10 if z<0 else -.05));q.append(p)
        fingers.append(chain(q,[.0098*s**.5,.0088*s**.5,.0080*s**.5,.0068*s**.5]))
    th=chain([A(.014,-.010,.030),A(.050,-.024,.049),A(.080,-.034,.044),A(.099,-.036,.031)],[.0145,.0115,.0102,.0080])
    return v,fingers,th
def make_hand(side,R,o,F):
    v,fi,th=hand()
    for q,k in v:F.add(put([q],R,o,side),k)
    for c in fi:F.add(put(c,R,o,side),.007)
    F.add(put(th,R,o,side),.010)
# ---- a bare foot: x to the toes, sole at y=0 ----
def foot(side,R,o,F):
    v=[(ell((-.050,.032,0),(.036,.032,.029)),.02),(cap((-.045,.030,0),(.075,.026,.006),.026,.021),.02),(cap((.010,.052,-.004),(.095,.026,.004),.026,.016),.03),(ell((.088,.021,-.018),(.034,.020,.024)),.02),(ell((.075,.018,.028),(.036,.016,.018)),.02),(cap((-.018,.075,0),(-.022,.155,0),.034,.031),.03),(ell((-.012,.082,-.031),(.014,.015,.009)),.012),(ell((-.020,.074,.032),(.014,.015,.009)),.012)]
    for q,k in v:F.add(put([q],R,o,side),k)
    for z,x,r,l in ((-.028,.118,.0125,.034),(-.008,.120,.0088,.036),(.007,.113,.0082,.032),(.021,.103,.0078,.027),(.034,.090,.0074,.022)):F.add(put(chain([A(x-.02,.017,z*.95),A(x+l*.55,.0175,z*1.04),A(x+l,.0105,z*1.06)],[r*1.05,r,r*.92]),R,o,side),.006)
    F.add(put([ell((.030,-.006,-.026),(.045,.017,.018))],R,o,side),.012,carve=True)
HANDS={}
def hands_at():
    for s,n,wr,el in ((1,'R',J['wrR'],J['elR']),(-1,'L',J['wrL'],J['elL'])):
        d=STICK[1]-STICK[0];d=nrm(d*A(1,1,s));want=nrm(A(.76,-.50,-.20*s))                       # which way the stick points at rest; the back of the hand up, tipped a little outwards
        up=nrm(A(0,1,.30*s));Rw=frame(want,up);Rl=frame(d,A(0,1,0));HANDS[n]=(Rl.T@Rw,wr)          # rows of (hand axes in the world)
hands_at()
FEET={'R':(frame(A(.985,0,.17),A(0,1,0)),A(J['anR'][0]+.018,SOLE,J['anR'][2])),'L':(frame(nrm(A(.93,-.13,-.33)),A(0,1,0)),A(J['anL'][0]+.02,SOLE+.018,J['anL'][2]))}
def limbs(F,under=False):
    """arms and legs. under: only what the cloth has to know about"""
    for s,n in ((1,'R'),(-1,'L')):
        S,E,W=J['sh'+n],J['el'+n],J['wr'+n];d=nrm(E-S);b=nrm(np.cross(np.cross(d,W-E),d));o=nrm(np.cross(d,b))*s
        F.add(cap(S,S+d*.09,.050,.044),.03);F.add(ell(S+A(-.004,.004,.012*s),(.052,.050,.044)),.03);F.add(cap(S+d*.07,E,.042,.036),.03);F.add(ell(S+d*.16+b*.016,(.030,.062,.030),frame(np.cross(d,A(0,0,1)),d)),.03);F.add(ell(S+d*.14-b*.018,(.030,.070,.032),frame(np.cross(d,A(0,0,1)),d)),.03)
        f=nrm(W-E);F.add(cap(E,E+f*.09,.0355,.0400),.02);F.add(cap(E+f*.08,W,.0395,.0245),.03);F.add(ell(E+f*.07+A(0,.012,.006*s),(.030,.066,.027),frame(np.cross(f,A(0,0,1)),f)),.03);F.add(ell(E-f*.012-d*(-.012),(.020,.020,.020)),.02)
        H,K,N=J['h'+n],J['kn'+n],J['an'+n];t=nrm(K-H);F.add(cap(H,K,.088,.056),.05);F.add(ell(H+t*.20+A(0,.018,0),(.062,.15,.060),frame(np.cross(t,A(0,0,1)),t)),.04);F.add(ell(K+A(.012,.004,0),(.050,.050,.047)),.03)
        c=nrm(N-K);F.add(cap(K,N,.050,.033),.03);F.add(ell(K+c*.13+A(-.028,0,0),(.045,.10,.046),frame(np.cross(c,A(0,0,1)),c)),.035)
def torso(F):
    F.add(ell((-.018,.085,0),(.115,.095,.158)),.04);F.add([ell((-.045,.055,.075),(.095,.075,.080)),ell((-.045,.055,-.075),(.095,.075,.080))],.04)
    F.add(chain([A(-.012,.10,0),J['waist']+A(.018,0,0),J['chest']],[.105,.103,.108]),.05)
    F.add(ell((-.012,.255,0),(.092,.12,.128)),.05);F.add(ell((-.004,.405,0),(.108,.150,.150),frame(A(.97,-.22,0),A(0,1,0))),.05);F.add(ell((.000,.475,0),(.090,.085,.160)),.04)
    F.add([ell((.078,.455,.066),(.032,.050,.064)),ell((.078,.455,-.066),(.032,.050,.064))],.03)                                             # chest
    F.add([ell((-.072,.46,.080),(.034,.085,.060)),ell((-.072,.46,-.080),(.034,.085,.060))],.04)                                              # shoulder blades
    N=J['neck'];K=J['skull'];F.add([cap(N+A(-.018,.030,.0),J['sh'+n]+A(-.012,.018,0),.040,.036) for n in 'RL'],.045);F.add(cap(N+A(-.010,-.03,0),K+A(-.022,.006,0),.055,.0515),.03)
    F.add([cap(N+A(.040,-.034,.016*s),J['sh'+n]+A(.012,.028,-.02*s),.0085,.0085) for s,n in ((1,'R'),(-1,'L'))],.014);F.add([cap(N+A(.036,-.030,.013*s),K+A(-.012,.0,.052*s),.0095,.0115) for s in (1,-1)],.014);F.add(ell(K+A(.026,-.046,0),(.012,.014,.012)),.014)
    F.add(cap((.092,.47,0),(.100,.30,0),.004),.02,carve=True)
def rockseat(p):
    x,y=p[...,0],p[...,1];return np.where(x<.17,y,np.minimum(np.hypot(x-.17,np.maximum(y,0)),np.maximum(y-SOLE,0)+0*x)) if False else np.minimum(np.maximum(y,x-.175),y-SOLE)
# ---- cloth ----
def lib():
    so=os.path.join(tempfile.gettempdir(),'isle_cloth.so');src=os.path.join(HERE,'cloth.c')
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(src):subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',so,src,'-lm'])
    return ctypes.CDLL(so)
def drape(P,Q,body,pin,grow,thick=.006,fric=.35,steps=420,iters=16,blow=None,bend=.16,seed=3):
    """P,Q the garment as cut, grow(mid,dir)->how much longer each thread is than that. -> P where it comes to rest"""
    a,b,c,d=Q.T;E=np.concatenate([np.stack(x,1) for x in ((a,b),(b,c),(c,d),(d,a))]);E=np.unique(np.sort(E,1),axis=0);X=np.concatenate([np.stack([a,c],1),np.stack([b,d],1)])
    # across two quads: what keeps cloth from folding too small
    n=len(P);M=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();M2=(M@M).tocoo();m=(M2.row<M2.col)&(M2.data<1.5);B=np.stack([M2.row[m],M2.col[m]],1)
    C=np.concatenate([E,X,B]);st=np.r_[np.full(len(E),.95),np.full(len(X),.35),np.full(len(B),bend)].astype(np.float32);v=P[C[:,1]]-P[C[:,0]];l=np.linalg.norm(v,axis=1);rest=l*grow((P[C[:,0]]+P[C[:,1]])/2,v/np.maximum(l,1e-9)[:,None])
    r=np.random.default_rng(seed);o=r.permutation(len(C));C,st,rest=C[o].astype(np.int32),st[o],rest[o].astype(np.float32)
    x=(P+.0015*r.normal(size=P.shape)).astype(np.float32).copy();w=np.where(pin,0,1).astype(np.float32);x[pin]=P[pin];bl=(np.zeros_like(x) if blow is None else blow(P).astype(np.float32)).copy()
    f=lambda q:q.ctypes.data_as(ctypes.c_void_p);nn=np.array(body.n,np.int32);lo=body.lo.copy();g=A(0,-9.8,0);G=np.ascontiguousarray(body.F)
    lib().fall(len(x),f(x),f(w),len(C),f(C),f(rest),f(st),f(G),f(nn),f(lo),ctypes.c_float(body.h),ctypes.c_float(thick),ctypes.c_float(fric),ctypes.c_float(1/120),steps,iters,ctypes.c_float(.985),f(g),f(bl),120);return x
def hem(P,Q,n=14):
    """the cut edges, smoothed along themselves, so a hem is a line and not a saw"""
    e=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]);k=np.sort(e,1);u,c=np.unique(k,axis=0,return_counts=True);b=u[c==1];n0=len(P);M=coo_matrix((np.ones(len(b)*2),(np.r_[b[:,0],b[:,1]],np.r_[b[:,1],b[:,0]])),shape=(n0,n0)).tocsr();g=np.asarray(M.sum(1)).ravel();on=g>0;P=P.copy()
    for _ in range(n):P[on]=.35*P[on]+.65*(M@P)[on]/g[on,None]
    d=np.where(on,0,9.);W=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n0,n0)).tocsr();W.data[:]=1
    for j in range(3):d=np.minimum(d,np.where((W@(d<=j).astype(float))>0,j+1,9))
    for _ in range(2):q=(W@P)/np.asarray(W.sum(1));m=(d>0)&(d<3);P[m]=.5*P[m]+.5*q[m]
    return P,on
def folds(P,Q):
    """how deep in a fold each point lies: 0 deep, 1 out in the open"""
    e=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]);n=len(P);W=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();W.data[:]=1;g=np.asarray(W.sum(1));N=normals(P,tris(Q,P));q=P.astype(float);
    for _ in range(9):q=(W@q)/g
    return np.clip(.72+((P-q)*N).sum(1)/.016,.18,1)
seg=lambda p,a,b:(lambda h:(h,np.linalg.norm(p-a-h[:,None]*(b-a),axis=1)))(((p-a)@(b-a))/float((b-a)@(b-a)))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def build():
    out={}
    # what the cloth falls on
    lo,hi=A(-.30,-.46,-.52),A(.62,.72,.52);B=Field(lo,hi,.0075);torso(B);limbs(B);skinF=B.F.copy();p=B.pts();B.F=np.minimum(B.F,rockseat(p)).astype(np.float32);body=B
    for s,n in ((1,'R'),(-1,'L')):R,o=FEET[n];foot(-s,R,o,B)
    H=.0115
    # trousers: wide linen, tied at the waist, ending above the ankle
    T=Field(lo,hi,H);T.add(ell((-.018,.105,0),(.150,.125,.182)),.03);T.add(chain([A(-.018,.12,0),A(-.035,.24,0)],[.135,.125]),.05)
    for s,n in ((1,'R'),(-1,'L')):
        h,k,a=J['h'+n],J['kn'+n],J['an'+n];T.add(cap(h,h+(k-h)*.55,.112,.100),.03);T.add(cap(h+(k-h)*.5,k+A(.004,-.004,0),.100,.088),.03);T.add(cap(k,a,.092,.104),.012)
    P,N,Q=T.skin(3);cut=np.ones(len(P),bool);cut&=(P[:,1]<.205-.10*(P[:,0]+.03))|(P[:,0]>.112)|(np.abs(P[:,2])>.185)
    for n in 'RL':h,d=seg(P,J['kn'+n],J['an'+n]);cut&=~((h>.70)&(d<.2)&(P[:,1]<.05))
    P,N,Q=keep(P,N,Q,cut);P,_=hem(P,Q);P[:,1]=np.where((P[:,0]<.19)&(P[:,1]<.004),.004,P[:,1]);pin=(P[:,1]>.188-.10*(P[:,0]+.03))&(P[:,0]<.10)&(np.abs(P[:,2])<.18)
    def grow(m,d):
        g=np.full(len(m),1.06)
        for n in 'RL':
            for a,b in ((J['h'+n],J['kn'+n]),(J['kn'+n],J['an'+n])):h,q=seg(m,a,b);u=nrm(b-a);near=(h>0)&(h<1.05)&(q<.16);round_=1-np.abs(d@u);g=np.where(near,1.05+.10*round_,g)
        return g
    x=drape(P,Q,body,pin,grow,fric=.45,bend=.20);out['trousers']=(x,Q,P)
    print('trousers',len(x))
    # shirt: open down the front, sleeves pushed up to the elbow
    U=Field(lo,hi,H);U.add(ell((-.012,.245,0),(.142,.17,.178)),.05);U.add(ell((-.008,.40,0),(.150,.175,.180),frame(A(.97,-.22,0),A(0,1,0))),.05);U.add(ell((-.018,.09,0),(.168,.14,.205)),.05)
    for s,n in ((1,'R'),(-1,'L')):
        S,E=J['sh'+n],J['el'+n];U.add(cap(J['neck']+A(-.018,.022,0),S+A(-.004,.012,0),.062,.060),.05);U.add(cap(S,E,.074,.080),.05);U.add(cap(E,E+(J['wr'+n]-E)*.5,.080,.080),.02)
    U.add(cap(J['neck']+A(-.008,-.02,0),J['skull']+A(-.03,.01,0),.074,.078),.03)
    P,N,Q=U.skin(3);nk=nrm(J['skull']-J['neck']);q=P-J['neck'];al=q@nk;ra=np.linalg.norm(q-al[:,None]*nk,axis=1);cut=~((al>.066-.25*(P[:,0]-.04))&(ra<.100))&(P[:,1]>.030)
    ax=P[:,0]-(-.012);w=.022+.115*ss(.56,.05,P[:,1]);cut&=~((P[:,0]>.035)&(np.abs(P[:,2]+.012)<w)&(P[:,1]<.60))
    for n in 'RL':h,d=seg(P,J['el'+n],J['wr'+n]);cut&=~((h>.22)&(d<.12)&(np.abs(P[:,2])>.13))
    P,N,Q=keep(P,N,Q,cut);P,_=hem(P,Q);P[:,1]=np.maximum(P[:,1],.006)
    def grow2(m,d):
        g=1.02+.07*(1-np.abs(d[:,1]))
        for n in 'RL':h,q=seg(m,J['sh'+n],J['el'+n]);u=nrm(J['el'+n]-J['sh'+n]);g=np.where((h>.15)&(q<.12)&(np.abs(m[:,2])>.17),1.04+.09*(1-np.abs(d@u)),g)
        return g
    both=Field(lo,hi,B.h);both.F=np.minimum(skinF,rockseat(p)).astype(np.float32);
    x=drape(P,Q,both,np.zeros(len(P),bool),grow2,thick=.011,fric=.5,bend=.24,blow=lambda P:np.stack([-1.6*ss(.45,.05,P[:,1]),0*P[:,1],0*P[:,1]],1));out['shirt']=(x,Q,P);print('shirt',len(x))
    # skin: what the clothes leave bare
    K=Field((-.16,.18,-.42),(.52,.90,.42),.0064);torso(K);limbs(K);head(K);P,N,Q=K.skin(3);m=(P[:,1]>.20)
    nk=nrm(J['skull']-J['neck']);q=P-J['neck'];front=(P[:,0]>.03)&(np.abs(P[:,2])<.125);up=(P[:,1]>.555)&((np.linalg.norm(q-(q@nk)[:,None]*nk,axis=1)<.125)|(P[:,1]>.66))
    for s,n in ((1,'R'),(-1,'L')):h,d=seg(P,J['el'+n],J['wr'+n]);fore=(h>.04)&(d<.075)&(np.abs(P[:,2])>.12);front=(front&~((d<.09)&(h>-.3)))|fore;m&=~((h>1.0)&(d<.08))
    P,N,Q=keep(P,N,Q,m&(front|up));out['skin']=(P,Q,N,K.shade(P,N,(.01,.03,.06,.12)));print('skin',len(P))
    for s,n in ((1,'R'),(-1,'L')):
        R,o=HANDS[n];F=Field(o+A(.06,-.03,0)-.13,o+A(.06,-.03,0)+.13,.0042);make_hand(s,R,o,F);f=nrm(J['wr'+n]-J['el'+n]);F.add(cap(o-f*.03,o+f*.004,.0265,.0225),.016);P,N,Q=F.skin(3);m=(P-o)@f>-.022;P,N,Q=keep(P,N,Q,m);out['hand'+n]=(P,Q,N,F.shade(P,N,(.006,.015,.03)));print('hand',len(P))
        R,o=FEET[n];F=Field(o-A(.14,.03,.14),o+A(.18,.24,.14),.0060);foot(-s,R,o,F);F.add(cap(J['kn'+n]*.35+J['an'+n]*.65,J['an'+n]+A(0,.0,0),.040,.031),.03);P,N,Q=F.skin(3);m=P[:,1]<SOLE+.225;P,N,Q=keep(P,N,Q,m);out['foot'+n]=(P,Q,N,F.shade(P,N,(.01,.025,.05)));print('foot',len(P))
    out['hair']=hair(K);return out
def hair(K):
    """short locks: each leaves the scalp where it grows, and gives in to its weight; none goes through the head"""
    r=np.random.default_rng(9);Pp,Nn,Qq,Hh=[],[],[],[];b=0;i=0;n=0
    while n<130:
        i+=1;y=1-(i+.5)/190*1.55;a=i*2.39996;c=np.sqrt(max(0,1-y*y));d=A(np.cos(a)*c,y,np.sin(a)*c)
        if i>400:break
        if d[1]<-.35 or d[1]<.50+.10*d[0] and d[0]>.30 or d[1]<.12 and d[0]>.0 or d[1]<-.12 and d[0]>-.45:continue      # no hair on the face or under the ears
        w=(d*A(.092,.086,.075)+A(-.016,.034,0))@HEAD+HC;o=nrm(d@HEAD+.25*r.normal(size=3));l=(.105+.075*r.random())*(1.12 if d[0]<-.2 else 1)*(.8+.35*(d[1]<.6));R=.0066+.0018*r.random();m=9;p=w-o*.004;sw=ss(.0,.5,d[0]);v=o*(.55+.3*d[1])+A(-.25,.12,0)-(HEAD[0]-.25*HEAD[1])*1.1*ss(-.1,.55,d[0]);q=[p]
        cu=r.normal(size=3)*.25
        for j in range(m-1):
            v=nrm(v+A(0,-.42-.10*j,0)*(.55+.1*j)*(1-.45*sw)-HEAD[0]*.35*sw+cu*.35*np.sin(j*1.7+i));p=p+v*l/(m-1)
            for _ in range(3):
                e=float(K.at(p[None])[0]);p=p+K.grad(p[None])[0]*max(0,R*.95-e)
            q.append(p)
        q=np.array(q);t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);s1=np.cross(t,A(.3,.2,.93));s1/=np.linalg.norm(s1,axis=1,keepdims=True);s2=np.cross(t,s1);g=6
        for j in range(m):
            rr=R*(1+.16*np.sin(j*2.3+i))*(.35 if j==m-1 else 1)
            for k in range(g):th=k/g*2*np.pi+j*.4;e=np.cos(th)*s1[j]+np.sin(th)*s2[j];Pp.append(q[j]+e*rr);Nn.append(e);Hh.append(j/(m-1))
        for j in range(m-1):
            for k in range(g):Qq.append([b+j*g+k,b+j*g+(k+1)%g,b+(j+1)*g+(k+1)%g,b+(j+1)*g+k])
        b+=m*g;n+=1
    P,N=np.array(Pp,np.float32),np.array(Nn,np.float32);h=np.array(Hh);Q=np.array(Qq);print('locks',n);return (P,Q,N,np.clip(.35+.65*h,0,1),h)
# ---- which bones carry each corner ----
B0=dict(pelvis=0,chest=1,neck=2,head=3,upR=4,foR=5,haR=6,upL=7,foL=8,haL=9,thR=10,shR=11,ftR=12)
def carry(P,kind):
    """-> first bone, second bone, how much of the second"""
    n=len(P);a=np.zeros(n,int);b=np.ones(n,int);w=ss(.10,.42,P[:,1]) if kind!='trousers' else np.zeros(n)
    if kind in('skin','shirt'):
        k=nrm(J['skull']-J['neck']);q=P-J['neck'];al=q@k;ra=np.linalg.norm(q-al[:,None]*k,axis=1);u=al>-.02;u&=(ra<.09)|(P[:,1]>J['skull'][1])
        if kind=='skin':L=.104;lo=u&(al<L*.5);hi=u&(al>=L*.5);a[lo]=1;b[lo]=2;w[lo]=ss(-.02,L*.5,al[lo]);a[hi]=2;b[hi]=3;w[hi]=ss(L*.5,L*1.15,al[hi])
        for s,m in ((1,'R'),(-1,'L')):
            S,E,W=J['sh'+m],J['el'+m],J['wr'+m];l=np.linalg.norm(E-S);h,d=seg(P,S,E);h2,d2=seg(P,E,W);side=P[:,2]*s>.10;near=ss(.135,.095,np.minimum(d,d2));past=(P-E)@nrm(nrm(E-S)+nrm(W-E))>-.07;past&=(h>.5)|(d2<d-.02);t=ss(-.05,.085,h*l)*ss(.10,.165,P[:,2]*s)*near
            m1=side&(t>0)&~past&~(u&(ra<.075));a[m1]=1;b[m1]=B0['up'+m];w[m1]=np.maximum(t[m1],ss(.35,.8,h[m1])*near[m1])
            m2=side&past&(near>.02);e=(P-E)@nrm(nrm(E-S)+nrm(W-E));a[m2]=B0['up'+m];b[m2]=B0['fo'+m];w[m2]=ss(-.055,.055,e[m2])
            m3=m2&(near<.98)&(d<d2+.03);                                                     # the side of the shirt, close under the arm: it goes with the chest
            a[m3]=1;b[m3]=B0['up'+m];w[m3]=near[m3]
    if kind=='trousers':
        H,K,N=J['hR'],J['knR'],J['anR'];l=np.linalg.norm(K-H);h,_=seg(P,H,K);r=P[:,2]>.02;b[:]=B0['thR'];w=np.where(r,ss(.10,.75,h)*ss(.02,.12,P[:,2]),0);e=(P-K)@nrm(nrm(K-H)+nrm(N-K));m=r&(e>-.08)&(h>.5);a[m]=B0['thR'];b[m]=B0['shR'];w[m]=ss(-.06,.06,e[m])
    return a,b,w
def tube(q,R,g=9):
    q=np.array(q,np.float32);t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);u=nrm(np.cross(t[0],A(.3,.2,.9)));P,N,Q=[],[],[]
    for j in range(len(q)):
        u=nrm(u-t[j]*(u@t[j]));v=np.cross(t[j],u)
        for k in range(g):e=np.cos(k/g*2*np.pi)*u+np.sin(k/g*2*np.pi)*v;P.append(q[j]+e*R[j]);N.append(e)
    for j in range(len(q)-1):
        for k in range(g):Q.append([j*g+k,j*g+(k+1)%g,(j+1)*g+(k+1)%g,(j+1)*g+k])
    return np.array(P,np.float32),np.array(N,np.float32),np.array(Q)
if __name__=='__main__':
    import pickle
    tmp=os.path.join(tempfile.gettempdir(),'isle_man.pkl');o=build();big=[[],[],[],[],[],[],[],[],[]];base=0
    def add(P,N,Q,a,b,w,mat,ao,hang,x=0):
        global base
        n=len(P);f=lambda v:np.full(n,v,float) if np.ndim(v)==0 else np.asarray(v,float);T=tris(Q,P)+base
        if np.ndim(w)<2:w0=f(w);w=np.zeros((n,13));np.add.at(w,(np.arange(n),f(a).astype(int)),1-w0);np.add.at(w,(np.arange(n),f(b).astype(int)),w0)
        o3=np.argsort(-w,1,kind='stable')[:,:3];w3=np.take_along_axis(w,o3,1);w3/=w3.sum(1,keepdims=True)
        for l,v in zip(big,(P,N,T,o3.astype(np.uint8),w3[:,1:],f(mat).astype(np.uint8),f(ao),f(hang),f(x))):l.append(v)
        base+=n
    P,Q,N,ao=o['skin'];a,b,w=carry(P,'skin');q=(P-HC)@HEAD.T;up=P[:,1]>.60                       # scalp, brows and a short beard are painted on
    scalp=up&(((q[:,0]/.092)**2+(q[:,1]-.034)**2/.086**2+(q[:,2]/.075)**2)>.8)&((q[:,1]>.072-.02*np.abs(q[:,2])/.05)|((q[:,0]<-.004)&(q[:,1]>-.012))|((q[:,0]<-.05)&(q[:,1]>-.045)))
    beard=up&(q[:,1]<-.040+.05*ss(.02,.055,np.abs(q[:,2]))*ss(.06,.0,q[:,0]))&(q[:,1]>-.125)&(q[:,0]>-.012)&~((np.abs(q[:,1]+.0615)<.0145)&(np.abs(q[:,2])<.024)&(q[:,0]>.07));brow=up&(np.abs(q[:,1]-.0285)<.005)&(q[:,0]>.05)&(np.abs(q[:,2])>.010)&(np.abs(q[:,2])<.046)
    add(P,N,Q,a,b,w,0,ao,0,np.where(scalp,1,np.where(beard|brow,.8,0)))
    for n in 'RL':
        P,Q,N,ao=o['hand'+n];f=nrm(J['wr'+n]-J['el'+n]);add(P,N,Q,B0['fo'+n],B0['ha'+n],ss(-.022,.016,(P-J['wr'+n])@f),0,ao,0)
        P,Q,N,ao=o['foot'+n];k=J['an'+n];add(P,N,Q,*( (B0['shR'],B0['ftR'],ss(.05,-.03,P[:,1]-k[1])) if n=='R' else (0,0,0)),0,ao,0)
        R,oo=HANDS[n];m=A(1,1,1 if n=='R' else -1);c=lambda v:(v*m)@R+oo;A0,A1=c(STICK[0]),c(STICK[1]);d=A1-A0
        P,N,Q=tube([A0,A0+d*.01,A0+d*.5,A1-d*.02],[.001,.0062,.0058,.0052]);add(P,N,Q,B0['ha'+n],B0['ha'+n],0,5,1,0)
        t=nrm(d);L=.030;P,N,Q=tube([A1-t*L*(1-x) for x in (0,.02,.2,.5,.8,.95,1)],[.005,.0108,.0126,.0130,.0126,.0092,.0008]);add(P,N,Q,B0['ha'+n],B0['ha'+n],0,6,1,0)
    P,Q,N,ao,h=o['hair'];add(P,N,Q,3,3,0,2,ao,h)
    # a band of cloth that keeps the locks off his brow
    ring=[];
    for i in range(41):t=i/40*2*np.pi;ring.append((A(-.016+.099*np.cos(t),.058+.018*np.cos(t)-.004,.0785*np.sin(t)))@HEAD+HC)
    P=[];N=[];Q=[]
    for i,c in enumerate(ring):
        out=nrm((c-HC-HEAD[1]*.05)-HEAD[1]*((c-HC-HEAD[1]*.05)@HEAD[1]))
        for j,(u,v) in enumerate(((-.018,.000),(-.014,.0045),(-.004,.0060),(.007,.0052),(.016,.0040),(.020,-.001))):P.append(c+HEAD[1]*u+out*(v+.0012*np.sin(i*2.1+j)));N.append(nrm(out+HEAD[1]*(u*28)))
    for i in range(40):
        for j in range(5):Q.append([i*6+j,i*6+j+1,i*6+j+7,i*6+j+6][::-1])
    P,N,Q=np.array(P,np.float32),np.array(N,np.float32),np.array(Q);add(P,N,Q,3,3,0,4,.9,0,.9)
    for k,m in (('trousers',4),('shirt',3)):
        P,Q,cut_=o[k];N=normals(P,tris(Q,P));a,b,w=carry(cut_,k);n=len(P);W=np.zeros((n,13));np.add.at(W,(np.arange(n),a),1-w);np.add.at(W,(np.arange(n),b),w);w2=W@np.arange(13)*0+W[:,[B0['upR'],B0['upL']]].sum(1);fa,fb=a.copy(),b.copy();e=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]);G=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();G.data[:]=1;g=np.asarray(G.sum(1))
        for _ in range(26 if k=='shirt' else 8):W=.4*W+.6*(G@W)/g
        a,b,w=0,0,W          # by where it was before it fell: a sleeve is a sleeve
        if k=='shirt':h=ss(.36,.03,P[:,1])*np.where(P[:,0]>.0,1,.55)*ss(.14,.02,np.abs(P[:,1]))+ss(.42,.05,P[:,1])*.35;sl=W[:,[4,5,7,8]].sum(1);h=h*(1-ss(.3,.8,sl))+.18*ss(.3,.8,sl)
        else:h=np.maximum(*[(lambda t:ss(.45,.8,t[0])*(t[1]<.25)*.5)(seg(P,J['kn'+n],J['an'+n])) for n in 'RL'])
        add(P,N,Q,a,b,w,m,folds(P,Q),h,.0)
    P,N,T,bo,w,mat,ao,hang,x=[np.concatenate(l) for l in big];K=Pack()
    K.add('man',P,N,T,bones=bo,w=w,mat=mat,ao=ao,hang=hang,tone=x)
    tip={n:((STICK[1]*A(1,1,1 if n=='R' else -1))@HANDS[n][0]+HANDS[n][1]).tolist() for n in 'RL'}
    want={n:nrm((STICK[1]-STICK[0])*A(1,1,1 if n=='R' else -1)@HANDS[n][0]).tolist() for n in 'RL'}
    K.head.update(J={k:v.tolist() for k,v in J.items()},sole=SOLE,tip=tip,stick=want,head=HC.tolist());print(tip,want)
    o={k:(v[:2] if k in('shirt','trousers') else v) for k,v in o.items()};pickle.dump(dict(o={**o,'all':(P,T,N,ao)},J=J),open(tmp,'wb'));K.save(os.path.join(HERE,'../../data/isle/man.bin'))
