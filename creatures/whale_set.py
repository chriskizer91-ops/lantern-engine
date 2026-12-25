"""the whale where she lies, and the whale awake: everything needed to take a picture of either"""
from whale_alive import *
from deep import *
import lakebed as lb
def rowboat(seed=5):
    """a small boat from the village above, gone down long ago.  1.9 long"""
    B=[];r=np.random.default_rng(seed);L=.95
    def hull(u,v):   # u -1..1 stern to bow, v 0..1 keel to rail
        w=.36*(1-np.clip((u+.25)/1.25,0,1)**2.2)*(1-.22*np.clip(-u,0,1)**2)+.004;return np.array([u*L+.10*v*max(u,0)**3,w*math.sin(v*math.pi/2)**.75,.27*(1-math.cos(v*math.pi/2))+(.20 if u>0 else .08)*abs(u)**2.2*(.25+.75*v)+.02])
    c=Clay(sym=0.,seed=seed,lump=.004,lumpf=5,stri=.0022,strif=60,pit=.002,chip=.010,chipf=9,crack=.004,crackf=14)
    for g in(1,-1):
        for k in range(6):
            if g<0 and k==3:continue     # one plank has gone
            v0=(k+.55)/6;P=[];up=[]
            for u in np.linspace(-1,1,13):a,b=hull(u,v0-.09),hull(u,min(v0+.09,1));P.append((a+b)/2*[1,g,1]+[0,g*.006*(k%2),0]);up.append(unit(b-a)*[1,g,1])
            c.tube(P,[.0085]*13,[np.linalg.norm(hull(u,v0-.105)-hull(u,min(v0+.105,1)))*.52 for u in np.linspace(-1,1,13)],up=up,n=4.,k=.004,m=40)
        c.tube([hull(u,1.)*[1,g,1]+[0,g*.008,.006] for u in np.linspace(-1,1,13)],.018,.013,n=3.,k=.004,m=40)
        for u in np.linspace(-.8,.7,7):c.tube([hull(u,v)*[1,g*.96,1]+[0,0,.012] for v in np.linspace(0,.96,8)],.016,.010,up=(1,0,0),n=3.,k=.008,m=22)
    c.tube([(-L,0,.10),(-.5,0,.015),(.5,0,.015),(L*.97,0,.10),(L*1.10,0,.30),(L*1.15,0,.56)],.016,.026,k=.02,n=3.);c.tube([(-L,0,.03+.1),(-L*1.01,0,.38)],[.012]*2,[.012]*2,k=.01)
    for v in np.linspace(.12,.98,6):a=hull(-1,v);c.tube([a*[1,-1,1],a],[.008]*2,[.03]*2,n=4.,k=.004,m=8)
    for u,z in((-.55,.20),(.02,.19),(.48,.205)):a=hull(u,.80);c.tube([(a[0],-a[1],z),(a[0],a[1],z)],[.075]*2,[.011]*2,n=4.,k=.004,m=10)
    return c.mesh(.0062)
class Rest:
    """asleep on the bottom"""
    def __init__(s,P=REST,fine=1.,boat=True,stones=150):
        B=bones(fine);d=s.d=Deep();s.O,s.J=place(P);T=np.concatenate([(B[n].v[::37,:3]@np.asarray(R).T+p) for n,R,p in s.O]);d.set(zb=0.)
        names=list(B);parts=[d.bake(B[n],BONE,names.index(n)*.7+(.31 if np.linalg.det(R)<0 else 0),R,p,(1,1,1,0)) for n,R,p in s.O];b=s.bed=lb.Bed(touch=T);parts.append(d.bake(b.mesh(),BED));r=np.random.default_rng(4);st=[lb.stone(k) for k in range(7)]
        for k in range(stones):
            a=r.uniform(0,TAU);q=r.uniform(3,17);x,y=-4.5+math.cos(a)*q*1.1,math.sin(a)*q*.9
            if min(np.hypot(T[::40,0]-x,T[::40,1]-y))<.5:continue
            z=min(.07*(1-r.random())**-.55,.75)*(1+.5*(q>11));R=rot('z',r.uniform(0,360))@rot('x',r.uniform(-25,25))*z;parts.append(d.bake(st[k%7],STONE,k,R,(x,y,b.height(x,y)+z*.18)))
        if boat:s.boat=np.array([.9,6.1]);x,y=s.boat;R=rot('z',196)@rot('x',13)@rot('y',-7);parts.append(d.bake(rowboat(),WOOD,3,R*1.12,(x,y,b.height(x,y)-.02),(3.4,0,0,0)))
        s.tris=sum(len(f) for _,f in parts);i=d.baked(parts);d.clear();d.inst(i,tint=d.BAKED);d.commit();s.S=strings(s.J);s.hp=(s.J['v'][NC+4][0]+s.J['v'][NC+4][1]@np.array([.05,0,-1.42]),s.J['v'][NC+4][1])
    def light(s,lv,power=1.,vis=26.,rad=.005,shake=None,extra=()):
        """lv: brightness of each string.  gives the painted lines; a plucked string is drawn as the blur it is"""
        L=[];Q=[]
        for k,(a,b,w) in enumerate(s.S):
            v=float(lv[k])
            if v<=.002:continue
            c=string_colour(k);L.append([*a,*b,*(c*power*v),rad,0,0]);h=(c+.10)*vis*v**.8;am=0 if shake is None else shake[k]
            if am<.002:Q.append(np.array([[*a,*b,*h,*h,rad,0,0,0]]));continue
            t=np.linspace(0,1,25);X=a+(b-a)*t[:,None];z=unit(b-a);side=unit(np.cross(z,[1,.2,0]));fr=[(-1,1.),(-.72,.55),(-.40,.40),(0,.35),(.40,.40),(.72,.55),(1,1.)]
            for f,g in fr:Y=(X+side*(np.sin(math.pi*t)*am*f)[:,None])[None];Q.append(lines_(Y,np.broadcast_to(h*g*.30,Y.shape),rad*.8).reshape(-1,16))
        L+=list(extra);s.d.lights(L);s.L=np.array(L);return np.concatenate(Q).astype(np.float32) if Q else np.zeros((0,16),np.float32)
def lit_points(L,X,r,size=.0045,amt=1.,sky=(.002,.006,.009),each=None):
    """small things in the water, seen only where there is light"""
    n=len(X);C=np.zeros((n,3))
    for l in L:a,b=l[:3],l[3:6];ab=b-a;k=np.clip(((X-a)@ab)/(ab@ab),0,1);D=np.linalg.norm(X-a-ab*k[:,None],axis=1);C+=l[6:9]*(np.linalg.norm(ab)*.5/(D*(D+.5)+.03)*np.exp(-D*.10))[:,None]
    C=(C**1.25+np.array(sky))*(np.exp(r.normal(size=n)*.9-.4)[:,None])*amt*(1. if each is None else each[:,None]);q=np.zeros((n,16),np.float32);q[:,:3]=q[:,3:6]=X;q[:,6:9]=q[:,9:12]=np.minimum(C,40)*5;q[:,12]=size*np.exp(r.normal(size=n)*.45);q[:,13]=1;return q[C.max(1)>.01]
def motes(L,box,n=7000,seed=8,t=0.,size=.0045,amt=1.,sky=(.002,.006,.009)):
    """what drifts in the water"""
    r=np.random.default_rng(seed);lo,hi=np.array(box,float);X=lo+(hi-lo)*((r.random((n,3))+np.array([.004,.002,-.006])*t)%1);X+=.10*np.sin(r.uniform(0,TAU,(n,3))+t*r.uniform(.2,.7,(n,3)));return lit_points(L,X,r,size,amt,sky)
SWIM=dict(spine=[(0,0,0),(-.9,.0,-.06),(-2.2,.02,-.20),(-4.0,.10,-.52),(-5.8,.28,-1.05),(-7.6,.62,-1.72),(-9.2,1.10,-2.22),(-10.8,1.75,-2.36),(-12.1,2.40,-2.02),(-12.95,2.86,-1.52)],head=(4.,-4.,-5.),gape=6.,fan=0.,flex=.45,lift=.35,pitch=-14.,roll=[0,0,2,6,14,26,38,46],
    arm=[[(0,0,0),(-.02,.72,-.10),(-.22,1.70,.02),(-.70,2.78,.42),(-1.40,3.72,1.02),(-2.25,4.42,1.72)],[(0,0,0),(-.05,.72,-.16),(-.30,1.68,-.14),(-.85,2.72,.16),(-1.62,3.62,.66),(-2.52,4.30,1.28)]])
class Awake:
    """alive: bone inside, light outside"""
    def __init__(s,P=SWIM,fine=1.,ice=None,seed=2,parts=True):
        B=bones(fine);d=s.d=Deep();A=s.A=Alive(P);d.set(zb=-90.);names=list(B);s.P=P
        if parts:pt=[d.bake(B[n],BONE,names.index(n)*.7+(.31 if np.linalg.det(R)<0 else 0),R,p,(1.12,0,0,0)) for n,R,p in A.O];i=d.baked(pt)
        em=d.mesh(eyeball(),EYE,4);d.clear();parts and d.inst(i,tint=d.BAKED)
        for q in(0,1):p,F=A.eyeframe(q);d.inst(em,F,p,(1,.62,0,0))
        if ice is not None:m=lb.ceiling(z=ice);d.inst(d.mesh(m,ICEM),tint=(1,0,0,0))
        d.commit();s.S=strings(A.J);r=np.random.default_rng(seed);s.lev=.22+.78*r.random(47)**2.2;s.hp,s.hR=A.heartat
    light=Rest.light
    def own(s,k=1.,beat=.35):
        """the light its own body gives: along the flippers and the tail, and from the heart"""
        L=[];c=np.array([.34,.66,1.])*k
        for cv,g in s.A.J['arm']:
            for a,b in((.35,1.7),(1.7,3.2),(3.2,4.7)):
                p,F=cv.at(a);q,G=cv.at(b)
                for e in(.17,-.17):L.append([*(p+F[:,2]*e),*(q+G[:,2]*e),*(c*.20),.01,0,0])
        for a,b in((5.2,7.2),(7.2,9.2),(9.2,11.),(11.,12.8)):
            p,F=s.A.c.at(a);q,G=s.A.c.at(b);e=np.interp(a,[5,12],[.62,.16])
            for g in(1,-1):L.append([*(p+F[:,1]*g*e+F[:,2]*e*.4),*(q+G[:,1]*g*e*.7+G[:,2]*e*.3),*(c*.24),.01,0,0])
        # and along the outside of its jaws, its brow and its shoulders
        Rj,pj=s.A.J['jaw'];RS,ps=s.A.J['skull'];J=jaw_curve(9)
        for g in(1,-1):
            M=np.diag([1.,g,1.])
            for a,b in((0,2),(2,4),(4,6),(6,8)):L.append([*(pj+Rj@M@(J[a]+[0,.34,.02])),*(pj+Rj@M@(J[b]+[0,.34,.02])),*(np.array([.62,.74,.95])*k*.42),.01,0,0])
            for a,b in(((.2,1.75,.0),(1.5,1.60,.30)),((1.5,1.25,.75),(3.0,.75,.95))):L.append([*(ps+RS@M@np.array(a)),*(ps+RS@M@np.array(b)),*(np.array([.62,.74,.95])*k*.34),.01,0,0])
        for cv,g in s.A.J['arm']:
            p,F=cv.at(-.35);q,G=cv.at(.75);p2,Rv=s.A.J['v'][NC+2];o=Rv[:,1]*g*.42;L.append([*(p+o),*(q+o),*(np.array([.62,.74,.95])*k*.42),.01,0,0])
        h=s.hp;L.append([*(h+s.hR@np.array([0,.1,.35])),*(h-s.hR@np.array([0,.05,.4])),*(np.array([1.6,.42,.16])*(.7+beat)),.01,0,0]);return L
    def body(s,cam,beat=.35,amt=1.,glow=1.,moon=1.,warmth=1.,far=.14,parts=('body','wing','fluke'),pulse=None,grown=None):
        """pulse: seconds since the heart last beat; a ring of light leaves it and runs out through the body"""
        rb=[(k,a,b) for k,(a,b,w) in enumerate(s.S) if w[0]=='rib'];col=np.array([string_colour(k)*s.lev[k]*.24 for k,a,b in rb for q in(-.25,.25)]+[np.array([1.,.28,.12])*1.6*(1+beat)],np.float32);o=[]
        if not hasattr(s,'G'):P=[(a+b)/2+(a-b)*q for k,a,b in rb for q in(-.25,.25)]+[s.hp];s.G=[None if k=='fluke' else reach(X,N,P) for X,N,k,al in s.A.L]
        for i,(X,N,k,al) in enumerate(s.A.L):
            if k not in parts:continue
            C=shade(X,N,cam,warm=None if k=='fluke' else np.tensordot(s.G[i],col,(0,0)),seed=i,k_moon=.95*moon,k_rim=1.05,k_warm=warmth,cool=(.60,.82,1.),rim=(.50,.80,1.),far=far);C+=np.array([.035,.06,.085])*np.exp(np.random.default_rng(i+9).normal(size=(X.shape[0],1,1))*.6)
            if grown is not None and grown<1:
                r=np.random.default_rng(i+40).random((X.shape[0],1));g=dict(body=grown*1.25,wing=(grown-.40)/.45,fluke=(grown-.62)/.38)[k];far_=np.abs(al-2.6)/np.where(al<2.6,7.6,11.3) if k=='body' else al/5.3 if k=='wing' else (al-13)/3.;q=np.clip(g*1.65-r*.65,0,1.0)*1.06;C=C*np.clip((q-far_)/.02,0,1)[...,None]+(np.exp(-((far_-q)/.010)**2)*(q<1.02)*(q>.005))[...,None]*np.array([1.9,1.75,1.4])
            t=np.linspace(0,1,X.shape[1])[None,:,None]
            if k=='fluke':
                e=np.ones((X.shape[0],1,1));z=X.shape[0]//4;e[[0,1,z-2,z-1]*1+[2*z,2*z+1,3*z-2,3*z-1]]=2.2;C=(C+np.array([.07,.11,.15]))*e*(.45+.65*np.clip(t*3,0,1))*(1-.6*np.clip((t-.9)/.1,0,1))
            if k=='wing':C*=np.clip(t/.10,0,1)
            o.append(lines(X,C*dict(body=.74,wing=1.0,fluke=1.0)[k]*amt))
        late=1. if grown is None else float(np.clip((grown-.55)/.25,0,1))
        for i in(0,1):
            X,e=s.A.lids(i);p,F=s.A.eyeframe(i);v=(cam[:3]-p)@F[:,0]
            if v>0 and late>0:t=np.linspace(-1,1,X.shape[1]);b=(np.exp(-e*2.6)*1.7+.12)[:,None,None]*(1-np.abs(t)**4)[None,:,None]*np.array([.80,.88,1.]);o.append(lines(X,b*1.3*amt*late,.0013))
        M=s.A.mouth();o.append(lines(M,np.ones(M.shape)*np.array([.85,.90,1.])*1.5*amt*late*np.clip(np.linspace(0,14,M.shape[1]),0,1)[None,:,None]*np.clip(np.linspace(6,0,M.shape[1]),0,1)[None,:,None],.0032))
        K=s.A.knobs();q=np.zeros((len(K),16),np.float32);q[:,:3]=q[:,3:6]=K;q[:,6:9]=q[:,9:12]=np.array([1.,.93,.80])*34*amt*late;q[:,12]=.011;q[:,13]=1;o.append(q)
        glow>0 and o.append(heart_lines(cam,s.hR*1.05,s.hp,beat,1.7*glow));return np.concatenate(o) if o else np.zeros((0,16),np.float32)
