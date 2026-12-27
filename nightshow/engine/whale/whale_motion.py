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
# ═════ from lying down to swimming
def lie(air=0.,shake=0.,tail=0.,tail_t=0.,fingers=(0.,0.),t=0.,gape=4.,eye=0.,breath=None):
    """asleep on the bottom, in the same terms as swim(), so that one can become the other.  tail 0..1: how far it has lifted out of the silt, root first.  fingers: how far each hand has stirred"""
    S=np.array(REST['spine'],float);k=np.arange(len(S));S[:,2]+=np.interp(k,[0,1,3,5,7,10],[.02,.07,.15,.14,.05,0.])*air+.018*shake*np.sin(k*1.7)
    c=Curve([tuple(p) for p in S]);n=420;s=np.linspace(0,14.2,n);C=np.stack([np.interp(s,c.L,c.C[:,q]) for q in range(3)],1)-np.clip(s-c.L[-1],0,None)[:,None]*c.F[-1][:,0];F=np.stack([[np.interp(s,c.L,c.F[:,i,j]) for j in range(3)] for i in range(3)]).transpose(2,0,1)
    if tail>0:       # the tail rises like something remembering how: root first, tip last, then a slow sway
        ds=s[1]-s[0];q=np.clip(tail*1.9-np.clip((s-5.5)/8.,0,1)*.9,0,1);q=q*q*(3-2*q);up=q*np.clip((s-5.5)/3.,0,1)*.62+.10*np.sin(tail_t*1.55-s*.42)*q*np.clip((s-6)/7,0,1);side=.12*np.sin(tail_t*.9-s*.3)*q*np.clip((s-6)/7,0,1);b=-F[:,:,0];z=np.array([0,0,1.]);b=unit(b*np.cos(up)[:,None]+z*np.sin(up)[:,None]+F[:,:,1]*side[:,None]);D_=np.zeros((n,3));D_[1:]=np.cumsum((b[1:]+b[:-1])*.5*ds,0);C=C[0]+D_
    f=-unit(np.gradient(C,axis=0));Y=unit(F[:,:,1]-f*(F[:,:,1]*f).sum(1,keepdims=True));F=np.stack([f,Y,np.cross(f,Y)],2);cv=Curve.made(C,F);P=dict(curve=cv,armbody=True,breath=(1.55*air+.16*shake) if breath is None else breath,gape=gape+1.6*air,eye=eye,head=(25.-2.2*air,-4.,3.),pitch=0.,flex=-.12,lift=-.08,arm=[],armup=[])
    p,R=cv.at(AT[NC+2])
    for q,g in enumerate((1,-1)):
        M=np.array([1.,g,1.]);sh=p+R@np.array([-.02,1.36*g,-1.30]);W=spline(np.array(REST['arm'][q],float)*M,14)+sh;u=np.linspace(0,1,14);W[:,2]=np.maximum(W[:,2],.11+.04*np.exp(-u*3));h=fingers[q];W[:,2]+=h*(.62*u**1.7+.16*np.sin(t*1.3-u*3.2)*u);W[:,0]+=.22*h*u**2;W[:,1]-=g*.20*h*u**2;P['arm'].append(((W-sh)@R)*M);P['armup'].append(tuple(R.T@np.array([0,0,1.])))
    return P
def become(A,B,k,k_arm=None,k_head=None):
    """a pose between two others, without stretching anything.  k: 0..1, or one number for each of 420 places down the back"""
    k=np.broadcast_to(np.asarray(k,float),(420,));a,b=A['curve'],B['curve'];K=k[:,None];d=unit(-a.F[:,:,0]*(1-K)-b.F[:,:,0]*K);ds=14.2/419;i=int(3.2/ds);C=np.zeros((420,3));C[1:]=np.cumsum((d[1:]+d[:-1])*.5*ds,0);C+=a.C[i]*(1-k[i])+b.C[i]*k[i]-C[i];f=-unit(np.gradient(C,axis=0));Y=a.F[:,:,1]*(1-K)+b.F[:,:,1]*K;Y=unit(Y-f*(f*Y).sum(1,keepdims=True));ka=k[80] if k_arm is None else k_arm;kh=k[0] if k_head is None else k_head;mix_=lambda x,y,q:np.asarray(x,float)*(1-q)+np.asarray(y,float)*q
    return dict(curve=Curve.made(C,np.stack([f,Y,np.cross(f,Y)],2)),armbody=True,breath=float(mix_(A['breath'],B['breath'],kh)),gape=float(mix_(A['gape'],B['gape'],kh)),eye=float(mix_(A['eye'],B['eye'],kh)),head=tuple(mix_(A['head'],B['head'],kh)),pitch=float(mix_(A['pitch'],B['pitch'],k[-1])),flex=float(mix_(A['flex'],B['flex'],k[-1])),lift=float(mix_(A['lift'],B['lift'],k[-1])),arm=[mix_(x,y,ka) for x,y in zip(A['arm'],B['arm'])],armup=[tuple(unit(mix_(x,y,ka))) for x,y in zip(A['armup'],B['armup'])])
class Sea(Moving):
    """one whale for a whole film.  dirty: her bones keep the silt of the lake bed.  .ice: how high the ceiling hangs, or None.  .floor: None, 'bed' (she lies here) or 'print' (she lay here)"""
    def __init__(s,P,fine=.6,dirty=False,floor=(),m=1500):
        B=bones(fine);d=s.d=Deep();d.set(zb=-90. if not dirty else 0.);names=list(B);s.dirty=dirty;s.em=d.mesh(eyeball(),EYE,4);s.ice=None;s.floor=None;s.gaze=np.eye(3);s.iris=(.62,0.);s.more=[];s.grounds={}
        O,J=place(REST)
        if dirty:s.id=[d.baked([d.bake(B[n],BONE,names.index(n)*.7+(.31 if np.linalg.det(R)<0 else 0),R,p,(1,1,1,0),world=False)]) for n,R,p in O]
        else:s.id={n:d.baked([d.bake(B[n],BONE,names.index(n)*.7,tint=(1.12,0,0,0),world=False)]) for n in names}
        if floor:
            T=np.concatenate([(B[n].v[::37,:3]@np.asarray(R).T+p) for n,R,p in O]);st=[lb.stone(k,.03) for k in range(7)]
            for kind in floor:
                d.set(zb=0.);b=lb.Bed(touch=T,n=1200,imprint=.20 if kind=='print' else 0.);s.bed=b;parts=[d.bake(b.mesh(),BED)];r=np.random.default_rng(4)
                for k in range(150):
                    a=r.uniform(0,TAU);q=r.uniform(3,17);x,y=-4.5+math.cos(a)*q*1.1,math.sin(a)*q*.9
                    if min(np.hypot(T[::40,0]-x,T[::40,1]-y))<.5:continue
                    z=min(.07*(1-r.random())**-.55,.75)*(1+.5*(q>11));R=rot('z',r.uniform(0,360))@rot('x',r.uniform(-25,25))*z;parts.append(d.bake(st[k%7],STONE,k,R,(x,y,b.height(x,y)+z*.18)))
                s.boat=np.array([.9,6.1]);x,y=s.boat;parts.append(d.bake(rowboat(),WOOD,3,rot('z',196)@rot('x',13)@rot('y',-7)*1.12,(x,y,b.height(x,y)-.02),(3.4,0,0,0)));s.grounds[kind]=d.baked(parts)
        s.roof=d.mesh(lb.ceiling(z=0.,size=80.),ICEM);s.A=Alive(P,m=m);s.lev=np.full(47,.3);s.S=strings(s.A.J);s.hp,s.hR=s.A.heartat;s.ref();s.P=P;s.put()
    def put(s):
        d=s.d;d.clear()
        for i,(n,R,p) in enumerate(s.A.O):d.inst(s.id[i] if s.dirty else s.id[n],R,p,d.BAKED)
        o=s.A.open*getattr(s,'awake',1.)          # behind closed lids there is no eye to see; it comes forward as they open
        for q in(0,1):
            if o>.02:p,F=s.A.eyeframe(q);G=s.gaze if q==0 else np.diag([1.,-1,1])@s.gaze@np.diag([1.,-1,1]);k=.40+.60*ss(0,.55,o);d.inst(s.em,F@G*k,p-F[:,0]*.05*(1-k),(1,s.iris[0],s.iris[1],0))
        if s.ice is not None:d.inst(s.roof,t=(0,0,s.ice),tint=(1,0,0,0))
        if s.floor:d.inst(s.grounds[s.floor],tint=d.BAKED)
        for i,R,p,t in s.more:d.inst(i,R,p,t)
        d.commit()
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
