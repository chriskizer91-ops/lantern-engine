"""how the whale moves.  not a loop of poses: a body with weight, following a path through the water.
   - the spine bends the way a whale's does, up and down, in a wave that starts small behind the head and grows to the tail
   - no bone ever stretches: only the angles between them change
   - whatever is loose arrives late: fluke tips after the tail, flipper tips after the shoulder
   - it breathes, blinks, coasts between strokes, and leans into its turns"""
from whale_alive import *
def smooth_noise(t,seed,rate=.5):
    """slow wandering, -1..1"""
    r=np.random.default_rng(seed);p=r.uniform(0,TAU,4);f=rate*np.array([1.,.61,1.73,.37]);return float((np.sin(TAU*f*t+p)*[.45,.3,.15,.25]).sum())
class Path:
    """a line through the water, and how far along it the whale is"""
    def __init__(s,pts,n=1200):C=spline(np.array(pts,float),n);s.C=C;s.L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];s.T=unit(np.gradient(C,axis=0))
    def at(s,d):
        d=np.asarray(d,float);p=np.stack([np.interp(d,s.L,s.C[:,k]) for k in range(3)],-1);t=unit(np.stack([np.interp(d,s.L,s.T[:,k]) for k in range(3)],-1));lo=np.minimum(d,0)[...,None];hi=np.maximum(d-s.L[-1],0)[...,None];return p+lo*s.T[0]+hi*s.T[-1],t
K_=TAU/21.;TAIL=13.2
grow=lambda s:.075+.925*np.clip((s+5)/18.8,0,1)**2.3
def swim(path,d,ph,amp=1.,roll=0.,t=0.,breath=0.,gape=None,eye=1.,bend=0.,up=(0,0,1),seed=0,coast=0.,wings=1.,arms=None):
    """the pose when the back of its head is d metres along the path.  ph: phase of the stroke (one stroke = 2 pi).  bend: extra arch of the back, radians nose to tail.  coast 0..1: wings held out, tail quiet"""
    n=420;s=np.linspace(0,14.2,n);ds=s[1]-s[0];q=ph+.22*math.sin(ph-.6);A=1.62*amp*(1-.8*coast)
    b0,T=path.at(d-s);U=np.broadcast_to(np.asarray(up,float),T.shape);Y=unit(np.cross(U,T));U=np.cross(T,Y)
    # leaning into the turn, the tail a little later than the head
    r=np.radians(np.interp(s,[0,14],[roll,roll*.72] if np.ndim(roll)==0 else roll))[:,None];Y,U=Y*np.cos(r)+U*np.sin(r),U*np.cos(r)-Y*np.sin(r)
    g=grow(s)*A;wave=np.sin(q-K_*s);slope=np.gradient(g*wave,ds)+bend*np.interp(s,[0,3,8,14],[0,.1,.55,1.]);c,z=np.cos(slope)[:,None],np.sin(slope)[:,None];back=-T*c+U*z;C=np.zeros((n,3));C[1:]=np.cumsum((back[1:]+back[:-1])*.5*ds,0);i=int(3.2/ds);C+=path.at(d-3.2)[0]+U[i]*(g*wave)[i]*.5-C[i];f=-unit(np.gradient(C,axis=0));Y=unit(Y-f*(f*Y).sum(1,keepdims=True));F=np.stack([f,Y,np.cross(f,Y)],2)
    vt=math.cos(q-K_*TAIL);late=math.cos(q-K_*TAIL-.95);k=amp*(1-.75*coast)
    P=dict(curve=Curve.made(C,F),armbody=True,breath=breath,gape=(6.+1.6*smooth_noise(t,seed+3,.22)) if gape is None else gape,eye=eye,
        head=(math.degrees(slope[0])*-.55+2.2*smooth_noise(t,seed+1,.16)+2.,1.8*smooth_noise(t,seed+2,.13)-0.,1.6*smooth_noise(t,seed+5,.11)),pitch=-13.*vt*k-3,flex=.12-.52*late*min(k,1.),lift=.05-.20*math.cos(q-K_*TAIL-.45)*k)
    # flippers: they scull, steer and trail.  the shoulder leads, the tip is last
    P['arm']=[];P['armup']=[];u=np.linspace(0,5.2,14)
    for j,g_ in enumerate((1,-1)):
        a=dict(e=-.10,e1=.42,w=.34,w1=.62,flap=1.);a.update((arms or [{}, {}])[j]);qf=q-1.85-.28*j;x=u/5.2;fl=a['flap']*wings*(.55*k+.18)
        e=a['e']+a['e1']*x**1.4+fl*.34*np.sin(qf-.42*u)*(.30+.70*x)+.05*smooth_noise(t,seed+20+j,.21)-g_*math.radians(roll if np.ndim(roll)==0 else roll[0])*.22;w=a['w']+a['w1']*x**1.35+fl*.17*np.sin(qf-1.1-.42*u)+.05*smooth_noise(t,seed+30+j,.17)
        D=np.stack([-np.sin(w),np.cos(w)*np.cos(e),np.cos(w)*np.sin(e)],1);X=np.zeros((14,3));X[1:]=np.cumsum((D[1:]+D[:-1])*.5*(u[1]-u[0]),0);P['arm'].append(X);tw=.16+fl*.34*math.cos(qf-.5);P['armup'].append((math.sin(tw),0.,math.cos(tw)))
    return P
def breath_of(t,period,t0=0.):
    """in slowly, a pause, out faster"""
    u=((t-t0)/period)%1;return float(ss(0,.45,u)*(1-ss(.60,.98,u)))
def blink(t,times,d=.42):
    o=1.
    for b in times:
        u=(t-b)/d
        if 0<u<1:o=min(o,1-.96*math.sin(math.pi*u**.75)**1.2)
    return o
# ═════ the moving whale, ready to be filmed
from whale_set import *
class Moving(Awake):
    """bones that can be put somewhere new for every picture"""
    def __init__(s,P,fine=.6,ice=None,extra=None,m=1500):
        B=bones(fine);d=s.d=Deep();d.set(zb=-90.);names=list(B);s.id={}
        for n in names:s.id[n]=d.baked([d.bake(B[n],BONE,names.index(n)*.7,tint=(1.12,0,0,0),world=False)])
        s.em=d.mesh(eyeball(),EYE,4);s.still=[]
        if ice is not None:s.still.append((d.mesh(lb.ceiling(z=ice,size=80.),ICEM),(1,0,0,0)))
        for i,tint in (extra(d) if extra else []):s.still.append((i,tint))
        s.A=Alive(P,m=m);s.lev=np.full(47,.3);s.S=strings(s.A.J);s.hp,s.hR=s.A.heartat;s.ref();s.P=P;s.put()
    def ref(s):rb=[(k,a,b) for k,(a,b,w) in enumerate(s.S) if w[0]=='rib'];P=[(a+b)/2+(a-b)*q for k,a,b in rb for q in(-.25,.25)]+[s.hp];s.G=[None if k=='fluke' else reach(X,N,P) for X,N,k,al in s.A.L]
    def put(s):
        d=s.d;d.clear()
        for n,R,p in s.A.O:d.inst(s.id[n],R,p,d.BAKED)
        for q in(0,1):p,F=s.A.eyeframe(q);d.inst(s.em,F,p,(1,.62,0,0))
        for i,t in s.still:d.inst(i,tint=t)
        d.commit()
    def move(s,P):s.P=P;s.A.move(P);s.S=strings(s.A.J);s.hp,s.hR=s.A.heartat;s.put()
class Stirring(Rest):
    """asleep on the bottom, but able to move: every bone keeps its own silt and stains wherever it goes"""
    def __init__(s,P=REST,fine=1.,stones=150):
        B=bones(fine);d=s.d=Deep();s.O,s.J=place(P);T=np.concatenate([(B[n].v[::37,:3]@np.asarray(R).T+p) for n,R,p in s.O]);d.set(zb=0.);names=list(B);s.id=[d.baked([d.bake(B[n],BONE,names.index(n)*.7+(.31 if np.linalg.det(R)<0 else 0),R,p,(1,1,1,0),world=False)]) for n,R,p in s.O]
        parts=[];b=s.bed=lb.Bed(touch=T);parts.append(d.bake(b.mesh(),BED));r=np.random.default_rng(4);st=[lb.stone(k) for k in range(7)]
        for k in range(stones):
            a=r.uniform(0,TAU);q=r.uniform(3,17);x,y=-4.5+math.cos(a)*q*1.1,math.sin(a)*q*.9
            if min(np.hypot(T[::40,0]-x,T[::40,1]-y))<.5:continue
            z=min(.07*(1-r.random())**-.55,.75)*(1+.5*(q>11));R=rot('z',r.uniform(0,360))@rot('x',r.uniform(-25,25))*z;parts.append(d.bake(st[k%7],STONE,k,R,(x,y,b.height(x,y)+z*.18)))
        s.ground=d.baked(parts);s.pose(P)
    def pose(s,P):
        s.O,s.J=place(P);d=s.d;d.clear();d.inst(s.ground,tint=d.BAKED)
        for i,(n,R,p) in zip(s.id,s.O):d.inst(i,np.abs(np.linalg.det(R))*np.asarray(R),p,d.BAKED)
        d.commit();s.S=strings(s.J)
def shed(P):
    """the edges that leave threads behind in the water: fluke edges and flipper tips"""
    c=P['curve'];m=12;F=flukes(c,P['flex'],P['lift'],P['pitch'],n=14,m=m);o=[F[k*2*m+m-1,j] for k in(0,1) for j in(3,5,7,9,10,11,12,13)];p,R=c.at(AT[NC+2])
    for q,s in enumerate((1,-1)):
        sh=p+R@np.array([-.02,1.36*s,-1.30]);W=np.array(P['arm'][q])*[1,s,1]
        for j in(8,10,12,13):o.append(sh+R@(W[j]+[-.35*(j<13),0,0]))
    return np.array(o)
_SH={}
def wake(pose,f,fps=30,back=54,amt=1.,key='',colour=(.42,.72,1.)):
    """water keeps the shape of what passed through it: each edge leaves a thread that hangs there, curls, and fades"""
    Q=[]
    for k in range(back,-1,-1):
        g=f-k
        if (key,g) not in _SH:_SH[(key,g)]=shed(pose(g/fps))
        Q.append(_SH[(key,g)])
    X=np.array(Q).transpose(1,0,2);u=np.arange(back,-1,-1)/fps;r=np.random.default_rng(4);n=len(X);w=r.uniform(0,TAU,(n,3));z=X+(.05+.30*u[None,:,None]**1.4)*np.stack([np.sin(X[...,(k+1)%3]*1.3+w[:,k:k+1]+u*1.1) for k in range(3)],2)*.55;v=np.linalg.norm(np.gradient(X,axis=1),axis=2)*fps;a=np.clip(v/4.5,.15,1.3)*np.exp(-u*1.55)*np.clip(u/.10,0,1);C=a[...,None]*np.array(colour)*amt*r.uniform(.4,1.,(n,1,1));return lines(z,C,.0045)
