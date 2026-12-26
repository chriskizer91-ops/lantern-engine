"""act 4, wood B by the spring, blue evening and then moonlight. 63.95 to 79.95. everything has stopped. a fright. there you are! and a round stone in a still pool."""
from kit8 import *
from kit8 import _h
HOME=(1.52,1.80);HY=.42                        # the hole in the bank, where he comes up when everything has stopped, and which way it looks
LOW=(1.36,1.00);LY=-2.32                       # where it waits for him, right at the water
FIND=(1.62,2.14)                               # the needles where he looks for it, and steps back
ROCK=(.68,.66);RY=-.12                        # the hole in the big round stone
SIDE=(-1.22,.20)                              # there the three blades stand beside him: on the left in the picture, where nothing hides them
W0=lambda z:float(np.interp(z,[-.2,.3,.6,.9,1.25,1.7,2.1,2.9],[.050,.040,.030,.021,.013,.004,-.006,-.022]))      # how high the water stands
class Stony(Friend):
    """his friend, looking out of the big round stone: the same square, clean out of the rock, and the same three blades beside it"""
    def __init__(s,w):
        pit.holes([]);s.gx=np.arange(.20,1.35,.01);s.gz=np.arange(.20,1.10,.01);X,Z=np.meshgrid(s.gx,s.gz,indexing='ij');s.H=w.probe(np.stack([X.ravel(),0*X.ravel()+.55,Z.ravel()],1),(0,-1,0))[:,1].reshape(X.shape);super().__init__(s.top);s.wa,s.wb=pit._noise(31),pit._noise(32)
    def top(s,x,z):
        u=min(max((x-.20)/.01,0),len(s.gx)-1.001);v=min(max((z-.20)/.01,0),len(s.gz)-1.001);i,j=int(u),int(v);a,b=u-i,v-j;H=s.H;return float((H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b)
    def frame(s,x,z,yaw,half=.16,deep=.2,up=None,extra=0.):return pit.frame(A([x,s.top(x,z),z]),yaw,half,deep,(0,1,0))
    def pose(s,x,z,yaw,floor=-.2,half=.16,at=(1.22,-.55),cut=(),lip=0.,**k):
        h=s.frame(x,z,yaw,half,max(-floor,.02));h['top']=.09;k.pop('only',None);v,f,c=super().pose(x,z,yaw,floor=0.,half=half,at=at,lip=0.,only=True,**k);s.h=h
        if floor>-.004:pit.holes(list(cut));return v,f,c
        pit.holes([h]+list(cut));V,F=[v],[f];b=len(v);hx,hz=h['x']/half,h['z']/half;n,m=30,18
        for q,(nr,tn) in enumerate(((hz,hx),(hx,-hz),(-hz,-hx),(-hx,hz))):          # four walls. nr points out of the hole
            u=np.linspace(-1,1,n);t=np.linspace(0,1,m)**1.6;Q=h['c']+nr*(half+.0006)+tn*(u*(half+.0006))[:,None];ty=A([s.top(a,c_) for a,c_ in Q[:,[0,2]]]);bot=h['c'][1]+floor;P=np.repeat(Q[None],m,0);yy=ty[None]*(1-t[:,None])+bot*t[:,None];P[...,1]=yy;wob=((s.wa(u*2.1+q*7+9,0*u+3)[None]-.5)*.010+(s.wb((u*7+q*31+40)[None]+0*yy,yy*42+90)-.5)*.007)*np.minimum(1,(ty[None]-yy)/.02);P=(P+nr*wob[...,None]).reshape(-1,3);i=(np.arange(m-1)[:,None]*n+np.arange(n-1)[None]).ravel();g=np.concatenate([np.stack([i,i+n,i+1],1),np.stack([i+1,i+n,i+n+1],1)]);fn=np.cross(P[g[:,1]]-P[g[:,0]],P[g[:,2]]-P[g[:,0]]);N=np.zeros_like(P);[np.add.at(N,g[:,z_],fn) for z_ in range(3)];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;N*=np.sign((N@-nr).mean());dp=(ty[None]-yy).ravel();o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=A([.100,.104,.108])*(1.25-.55*np.clip(dp/.03,0,1)-.25*np.clip(dp/.4,0,1))[:,None];o[:,9]=(np.tile(u,m)*half+q*.37)/.55;o[:,10]=P[:,1]/.55;o[:,11]=103;V.append(o);F.append(g+b);b+=len(o)
        P=A([h['c']+h['x']*a*1.02+h['z']*c_*1.02+A([0,floor,0]) for a in(-1,1) for c_ in(-1,1)]);o=np.zeros((4,12),np.float32);o[:,:3]=P;o[:,4]=1;o[:,6:9]=A([.075,.078,.082]);o[:,9]=P[:,0]/.55;o[:,10]=P[:,2]/.55;o[:,11]=103;V.append(o);F.append(A([[0,1,2],[1,3,2]])+b);return np.concatenate(V),np.concatenate(F).astype(np.uint32),c
def hang(h,gy,d,deep=.150,near=.055,at=(-.104,.104),lift=(0,0),sway=0.,yaw=0.,out=.012):
    """he hangs in the hole h: his hands lie on the real front edge, wherever the ground is there. deep: how far his feet are under that edge (.150 eyes and quills show, .10 down to the mouth, .24 just the claws). at: where the hands are, to the side (None: that hand is down in the hole). lift: how far a hand is above the edge"""
    f,x=fwd(h),side(h);e=h['c']+f*h['half'];ey=gy(e[0],e[2]);q=dict(d);q['tilt']=q['tilt']+sway;y=math.atan2(f[0],f[2])+yaw;p=h['c']+f*near;p[1]=ey-deep;P=posed(q,p,y)
    for k in(0,1):
        if at[k] is None:continue
        g=h['c']+f*(h['half']+out)+x*at[k];g[1]=gy(g[0],g[2])+.026+lift[k];P.hands[k]=(g-P.at)@P.R/P.size**2
    return P
swing=lambda ph,high=.115:[A([s*.140,high+.028*math.cos(2*math.pi*(ph+k*.5)),.040+.075*math.sin(2*math.pi*(ph+k*.5))]) for k,s in((0,-1),(1,1))]      # his arms when he runs
weed=lambda x,z,r=.05:dict(c=(x,5.,z),x=(r,0,0),y=(0,1e-4,0),z=(0,0,r),top=0.)     # what stands here stays out of the picture
CLEAR=[weed(*q) for q in((1.27,.91),(1.38,1.11),(1.45,1.22),(1.24,.89),(1.21,.87),(1.48,.53))]      # the flowers and the bush that would stand before his face at the water
TUFTS=[weed(1.12,2.165,.045),weed(1.27,2.26)]                                 # grass that looks too much like his friend
def off(L,eye,face,wide=.11,near=.30):
    """flying blocks keep off the lens, and out of the line between the lens and his face: they get small there"""
    L=np.concatenate([l for l in L if len(l)]) if any(len(l) for l in L) else np.zeros((0,20),np.float32)
    if not len(L):return L
    L=L.copy();e=A(eye,float);d=A(face,float)-e;n=np.linalg.norm(d);d/=n;p=L[:,:3]-e;t=np.clip(p@d,0,n+.03);r=np.linalg.norm(p-t[:,None]*d,axis=1);s=np.linalg.norm(L[:,3:6],axis=1);k=ss_(wide*.7+s,wide*1.2+s*1.6,r)*ss_(near*.6,near,np.linalg.norm(p,axis=1));L[:,3:12]*=k[:,None];return L[k>.02]
def rock(at,size=(1.,1.,1.),seed=1,moss=.0,n=22):
    """a stone from the stream, to put where it is needed. at: the middle of its top"""
    r=np.random.default_rng(seed);j=r.normal(size=(5,3))*2.2;u,v=np.meshgrid(np.linspace(0,2*np.pi,2*n+1),np.linspace(0,np.pi,n+1));d=np.stack([np.sin(v)*np.cos(u),np.cos(v),np.sin(v)*np.sin(u)],-1).reshape(-1,3)
    flat=np.sign(d)*np.abs(d)**A([.92,.62,.92]);k=1+sum(.05/(i+1)**.5*np.sin(d@j[i]*(1+.5*i)+i) for i in range(5));P=flat*k[:,None]*A(size,float);P[:,1]-=P[:,1].max();P=P+A(at,float);w=2*n+1;i=np.arange(n*w).reshape(n,w)[:,:-1].ravel();f=np.concatenate([np.stack([i,i+1,i+w],1),np.stack([i+1,i+w+1,i+w],1)])
    fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);N=np.zeros_like(P);[np.add.at(N,f[:,q],fn) for q in range(3)];a=np.arange(n+1)*w;N[a]+=N[a+w-1];N[a+w-1]=N[a];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;N*=np.sign((N*d).sum(1).mean());o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;g=.8+.35*np.sin(d@j[0]*3)*np.sin(d@j[1]*2);o[:,6:9]=A([.060,.064,.062])*g[:,None];o[:,9]=(P[:,0]+P[:,1]*.6)/.55;o[:,10]=(P[:,2]+P[:,1]*.6)/.55;o[:,11]=103;V=[(o,f)]
    if moss:
        q=o.copy();h=ss_(.35,.80,N[:,1]+.16*np.sin(P[:,0]*47)*np.sin(P[:,2]*41));q[:,:3]+=N*(-.012+.026*h+.005*h*np.sin(P[:,0]*90)*np.sin(P[:,2]*80))[:,None];q[:,6:9]=A([.16,.20,.055])*(.7+.5*g[:,None]);q[:,9]=P[:,0]/.32;q[:,10]=P[:,2]/.32;q[:,11]=104;V.append((q,f))
    return join(V)
def leaf(at,yaw,lift,size=.30,n=26,m=15):
    """a big round leaf on the ground. lift: how far (radians) somebody has raised it, like the page of a book. it hangs on its stalk at `at`, and lies along +x when yaw is 0"""
    t=np.linspace(0,1,n);e=np.linspace(-1,1,m);T_,E=np.meshgrid(t,e,indexing='ij');w=np.sin(np.pi*np.clip(T_*.93+.05,0,1))**.62*(1.05-.25*T_)*.46*(1+.035*np.sin(T_*38)*np.abs(E));x=T_-.10*np.exp(-(T_/.10)**2)*np.abs(E)*1.2;z=E*w;y=.040+.09*np.abs(E)**1.5*w-.10*(T_-.45)**2+.012*np.cos(T_*30-np.abs(E)*5.)*np.abs(E)
    P=np.stack([x,y,z],-1).reshape(-1,3)*size;i=(np.arange(n-1)[:,None]*m+np.arange(m-1)[None]).ravel();f=np.concatenate([np.stack([i,i+1,i+m],1),np.stack([i+1,i+m+1,i+m],1)]);a=lift*np.clip(P[:,0]/size,0,1)**.35;c,s_=np.cos(a),np.sin(a);P=np.stack([P[:,0]*c-P[:,1]*s_,P[:,0]*s_+P[:,1]*c,P[:,2]],1);fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);N=np.zeros_like(P);[np.add.at(N,f[:,k],fn) for k in range(3)];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    vein=np.exp(-(E/.045)**2)+.55*np.exp(-(np.abs(np.sin(T_*15-np.abs(E)*2.6))/.16)**2)*(np.abs(E)<.93);o=np.zeros((len(P),12),np.float32);R=rot(yaw);o[:,:3]=P@R.T+A(at,float);o[:,3:6]=N@R.T;o[:,6:9]=A([.055,.165,.030])*(.85+.3*T_.ravel()[:,None])+A([.13,.17,.05])*np.clip(vein,0,1).ravel()[:,None];o[:,9]=.36;o[:,11]=1;return o,f.astype(np.uint32)
def pool(col=(.003,.004,.006),rough=.03,x=(-1.0,1.42),z=(-.05,2.95)):
    """the pool when nothing moves: a black mirror lying on the water"""
    a=np.linspace(*x,14);b=np.linspace(*z,40);X,Z=np.meshgrid(a,b,indexing='ij');P=np.stack([X,np.vectorize(W0)(Z)+.0045,Z],-1).reshape(-1,3);m=len(b);i=(np.arange(len(a)-1)[:,None]*m+np.arange(m-1)[None]).ravel();o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,4]=1;o[:,6:9]=col;o[:,9]=rough;o[:,11]=0;return o,np.concatenate([np.stack([i,i+1,i+m],1),np.stack([i+1,i+m+1,i+m],1)]).astype(np.uint32)
def rings(T,t0,x,z,much=1.,speed=.30,col=(.003,.004,.006)):
    """he touches the water: rings run out"""
    t=T-t0
    if t<0 or t>3.:return []
    o=[]
    for k,(dl,am) in enumerate(((0.,1.),(.13,.72),(.26,.48),(.39,.30))):
        u=t-dl
        if u<=0:continue
        r=.012+speed*u**.86;q=am*much*math.exp(-u/.95)*min(u/.05,1)
        if q<.03:continue
        v,f=ring((x,W0(z)+.0052,z),r,wide=min(.016+.012*u,r*.9),high=.0075,fade=q);v=v.copy();v[:,6:9]=col;v[:,9]=.13;v[:,11]=0;o.append((v,f))
    return o
class B4(Shot):
    wood,light='B','blue';ex=1.8
    def setup(s):
        w=s.w
        if not hasattr(w,'stony'):w.stony=Stony(w);w.earthy=Friend(w.y)        # the big round stone is called 'perch'. it must not vanish as a whole when a hole opens in it
        s.g=lambda x,z,up=0.:A([x,w.y(x,z)+up,z])
    def put(s,T,P=None,stone=False,eyes=.020,glow=.22,**k):
        """like show(), and says which of the two it is today: earth or stone"""
        w=s.w;w.fr=w.stony if stone else w.earthy;show(w,T,P,eyes=eyes,glow=glow,**k);w.fr=w.earthy          # the other acts find it as it was
# ---------------------------------------------------------------- nothing left
class still(B4):
    """blue evening. everything has stopped. an empty hole, water, nothing. then three claws, only one hand. then two eyes. the sun is gone"""
    name,a,b='still',63.95,65.94
    def draw(s,T):
        w=s.w;h=w.earthy.frame(*HOME,HY,deep=.9);dp=keys(T,(64.80,.34),(64.93,.226,'out'),(65.14,.228),(65.31,.150,'hit'),(65.42,.136,'out'),(65.94,.142));cl=tick(T,[99,99,99,64.94,65.03,65.10],.075)
        q=keys(T,(65.14,{**HANG,'gaze':(0,.0),'open':.9,'squash':.78,'spike':.6}),(65.30,{**HANG,'gaze':(0,.0),'open':.9,'squash':1.05}),(65.42,{**HANG,'gaze':(0,.05)}),(65.56,{**HANG,'gaze':(-.75,.75),'tilt':-.05}),(65.74,{**HANG,'gaze':(-.75,.75),'tilt':-.06}),(65.92,{**HANG,'gaze':(-.50,.25),'open':.62,'spike':.55,'smile':-1.,'tilt':-.04}),(65.94,{**HANG,'gaze':(-.5,.2),'open':.60,'spike':.55,'smile':-1.}));H=A(q['hands']).copy();H[0]=[-.085,.02,.07];q['hands']=H
        P=hang(h,w.y,alive(q,T,.6),dp,at=(None,.112),lift=(0,-.006-.10*(1-ss(64.78,64.92,T))),out=.034);s.put(T,P if T>64.6 else None,claws=cl,friend=dict(x=HOME[0],z=HOME[1],yaw=HY,floor=-.9,droop=[.45,.35,.5],wag=.05*math.sin(T*1.3)),key=(h['c']+A([-.35,.65,1.05]),1.9),more=[(h['c']+A([-.9,.9,.5]),.4,(.10,.14,.26),0.),(h['c']+fwd(h)*.42+side(h)*.05+A([0,.26,0]),.05,(.020,.022,.030),0.)],loose=[crumbs(T,64.94,h['c']+fwd(h)*.25+side(h)*.12,6,.008,.15,.35,.03,.35)])
        u=(T-63.95)/1.99;return cam(mix((1.94,.63,2.92),(1.86,.55,2.70),u),mix((1.30,.205,1.45),(1.40,.205,1.60),u),42,T)
class still2(B4):
    """small, on tiptoe, down three ledges to the stream. no cushion, no cap, no feather, no sun. by the water stand three blades of grass"""
    name,a,b='still2',65.94,67.95
    N=(65.94,66.65,67.65,67.95)
    def setup(s):
        super().setup();s.p=[A([1.72,.335,1.62]),A([1.62,.275,1.43]),A([1.52,.205,1.24]),s.g(*LOW,.03)];s.far=[rock(s.p[0]+A([.02,.0,.02]),(.155,.10,.125),3),rock(s.p[1]+A([.01,0,.01]),(.150,.07,.125),5),rock(s.p[2]+A([.01,0,.01]),(.150,.075,.120),8)]
    def draw(s,T):
        w=s.w;p,i,u,hit=bumps(T,s.N,s.p,.075,cat=.62 if T<67.65 else .0);yw=-2.42
        tip={**TIPTOE,'lift':.022,'hands':A(_h(.135,.085,.045)),'spike':.6,'smile':-.6,'squash':1.03};lo={**CROUCH,'squash':.86,'spike':.55,'smile':-.6,'gaze':(0,-.6),'open':.75}
        d=keys(T,(65.94,lo),(66.14,{**tip,'gaze':(-.3,-.3),'open':.75}),(66.37,{**tip,'gaze':(.0,-.7),'open':.8,'tilt':.06}),(66.52,{**tip,'gaze':(0,-.8),'hands':A(_h(.165,.170,.03))}),(66.65,lo,'hit'),(66.86,{**tip,'gaze':(.5,.55),'open':.72,'tilt':-.05}),(67.20,{**tip,'gaze':(.45,.5),'open':.65,'tilt':-.07}),(67.38,{**tip,'gaze':(0,-.7),'open':.8}),(67.52,{**tip,'gaze':(0,-.8),'hands':A(_h(.165,.170,.03))}),(67.65,lo,'hit'),(67.80,{**tip,'gaze':(.1,-.2),'hands':A(_h(.150,.120,.04))}),(67.95,{**TIPTOE,'gaze':(0,-.6),'smile':-.4}))
        P=posed(alive(d,T,.8,1.7),p,yw);s.put(T,P,friend=dict(x=LOW[0],z=LOW[1],yaw=LY,floor=0.,at=SIDE,cut=CLEAR,look=P.at+A([0,.15,0]),wag=.08*math.sin(T*2.2)+.25*ss(67.5,67.7,T)*math.sin(T*22)),far=s.far,key=1.9)
        return cam(mix((.24,.70,.14),(.36,.62,.26),(T-65.94)/2.),mix((1.54,.365,1.32),(1.46,.285,1.14),ss(66.3,67.95,T)),46,T)
class monster(B4):
    """it was waiting below. he lands so hard that all his quills stand up and buzz. for the blink of an eye he looks like a real monster"""
    name,a,b='monster',67.95,68.46;ex=1.55
    def draw(s,T):
        w=s.w;c=s.g(*LOW);z=math.sin(2*math.pi*41*T);z2=math.sin(2*math.pi*37*T+1);am=fall(T,67.95,.55);y=keys(T,(67.95,.0),(68.02,-.035,'out'),(68.20,-.02),(68.31,.015,'hit'),(68.46,-.02,'out'))
        M=P_(squash=1.05,hands=A([(-.185,.215,.075),(.185,.215,.075)]),feet=_h(.115,.0,.045),spike=1.75+.14*z*am,smile=-1.,lean=.10,tilt=.012*z2*am,gaze=(.02*z2,.02*z),open=1.);d=keys(T,(67.95,{**M,'squash':.80,'hands':A([(-.20,.10,.08),(.20,.10,.08)]),'spike':1.3}),(68.03,M,'out'),(68.24,{**M,'squash':1.0}),(68.33,{**M,'squash':1.12,'hands':A([(-.200,.265,.055),(.200,.265,.055)])},'out'),(68.46,M))
        P=posed(d,c+A([.0025*z2*am,y,.0025*z*am]),LY+.14);P.wild=.35*am;b=ss(68.27,68.33,T);E=[];eye=c+mix((-.385,.095,-.41),(-.405,.090,-.43),(T-67.95)/.5)
        if T>=68.27:E=[(c+A([.56,-.05,.52]),.30+.60*b,0.,5,.20),(c+A([.26,-.05,.25]),.20+.30*b,.21,4,.12)]
        s.put(T,P,friend=dict(x=LOW[0],z=LOW[1],yaw=LY,floor=min(y,-.005),shake=1.*am,wag=.5*math.sin(T*60)*am,droop=[-.12]*3,at=SIDE,cut=CLEAR),eyes=.085,glow=.9,crush=E,loose=[off([crumbs(T,67.95,c,60,.009,1.0,1.7,.2,1.1,seed=2),crumbs(T,68.31,c+A([.12,0,.12]),18,.075,1.4,2.3,.30,1.2,seed=5),crumbs(T,68.31,c+A([.30,0,.28]),9,.16,1.0,2.4,.45,1.2,seed=6)],eye,P.at+A([0,.18,0]),.16)],key=(c+A([-.50,-.02,-.30]),1.3),keyc=(1.15,.75,.75),more=[(c+A([.35,.55,.45]),.12,(.30,.38,.75),0.)])
        return cam(eye,c+mix((.0,.185,.0),(.0,.200,.0),(T-67.95)/.5),62,T,near=.03)
class search(B4):
    """both of them got a terrible fright. it lies down flat behind his back. he puts his claws away, one after another. oh no. where is it?"""
    name,a,b='search',68.46,69.94
    def draw(s,T):
        w=s.w;c=s.g(*LOW);q=ss(68.56,68.92,T);fx=mix((LOW[0],LOW[1]),(LOW[0]+.30,LOW[1]-.08),q);cl=[.75*(1-ss(t-.06,t,T)) for t in SIX(68.94)]
        up=A([(-.085,.112,.158),(.085,.112,.158)]);H={**STAND,'hands':up,'gaze':(0,-.75),'lean':.06,'smile':-1.};d=keys(T,(68.46,{**STAND,'spike':1.7,'smile':-1.,'hands':A(_h(.17,.20,.07)),'squash':1.05}),(68.62,{**H,'spike':1.35,'open':1.,'gaze':(0,-.4)}),(68.90,{**H,'spike':1.1,'gaze':(-.35,-.75)}),(69.12,{**H,'spike':1.0,'gaze':(.35,-.75)}),(69.32,{**H,'spike':.9,'gaze':(0,-.7),'open':.9}),(69.46,{**OHNO,'open':1.,'gaze':(0,.05)}),(69.62,{**OHNO,'gaze':(.9,.0),'yaw':.30}),(69.72,{**OHNO,'gaze':(.9,.0),'yaw':.32}),(69.88,{**OHNO,'gaze':(-.9,-.1),'yaw':-.18}),(69.94,{**OHNO,'gaze':(-.9,-.1),'yaw':-.20}))
        P=posed(alive(d,T,.6),c+A([0,.0,0]),LY+.06+d['yaw']);r=.95*(1-ss(68.46,68.74,T));E=[(c+A([.56,-.05,.52]),r*.95,.0,5,.2),(c+A([.26,-.05,.25]),r*.53,.21,4,.12)] if r>.1 else []
        u=(T-68.46)/1.48;eye=c+mix((-.92,.50,-.62),(-.80,.44,-.54),u);fl=keys(T,(68.46,-.02),(68.58,-.03),(68.68,0.));s.put(T,P,claws=cl if T>68.5 else None,friend=dict(x=fx[0],z=fx[1],yaw=LY,floor=fl,droop=[ss(68.48+.05*j,68.66+.05*j,T)*(.80-.06*j) for j in range(3)],wag=.10*math.sin(T*33)*(1-ss(69.2,69.9,T)),lip=.012,at=(mix(SIDE[0],-.35,q),mix(SIDE[1],.95,q)),cut=CLEAR),crush=E,loose=[off([crumbs(T,68.31,c+A([.12,0,.12]),18,.075,1.4,2.3,.30,1.2,seed=5),crumbs(T,68.31,c+A([.30,0,.28]),9,.16,1.0,2.4,.45,1.2,seed=6)],eye,P.at+A([0,.18,0]),.16)]+[crumbs(T,t,s.g(fx[0],fx[1]),4,.010,.3,.3,.16,.7,seed=int(t*50)) for t in(68.68,68.76,68.84,68.92)],key=1.9)
        return cam(eye,c+mix((.12,.140,-.02),(.16,.140,-.06),ss(68.6,69.1,T)),44,T)
class search2(B4):
    """behind a stone? no. under a leaf? no. it creeps along right behind his heels, just as worried, and always on the side where he is not looking"""
    name,a,b='search2',69.94,71.95
    def setup(s):
        super().setup();s.st=A([1.42,.17+.105,2.64]);s.far=[rock(s.st,(.120,.10,.095),21)];s.lf=A([2.22,s.w.y(2.22,2.40)+.006,2.40])
        s.at=[s.g(1.28,2.34),s.g(1.42,2.44),s.g(1.42,2.46),s.g(1.80,2.44),s.g(1.80,2.44),s.g(*FIND)]
    def it(s,T):
        """where his friend creeps: behind him, on the other side"""
        k=keys(T,(69.94,0.),(70.06,.0),(70.28,.22),(70.70,.22),(70.94,.80),(71.15,.86),(71.55,.90),(71.65,.90),(71.93,1.));return keys(k,(0.,A([1.92,2.02])),(.22,A([1.76,2.08])),(.80,A([1.42,2.12])),(.90,A([1.40,2.13])),(1.,A(FIND)),ease='line')
    def draw(s,T):
        w=s.w;n=(69.94,70.29,70.64,70.94,71.65,71.95);p,i,u,hit=bumps(T,n,s.at,.045);p[1]=max(p[1],w.y(p[0],p[2])+.001)
        if 70.64<T<=70.94:v=ss(70.66,70.94,T);p=mix(s.at[2],s.at[3],v);p[1]=w.y(p[0],p[2])+.065*math.sin(math.pi*v)
        if 71.65<T:v=ss(71.65,71.95,T);p=mix(s.at[4],s.at[5],v);p[1]=w.y(p[0],p[2])+.035*math.sin(math.pi*v)
        lift=keys(T,(70.98,0.),(71.10,.22),(71.30,.85,'out'),(71.62,.78),(71.90,.05,'hit'))
        PEEK={**CROUCH,'squash':.95,'lean':.40,'lift':.02,'hands':[(-.110,.115,.135),(.110,.115,.135)],'gaze':(0,-.60),'smile':-.6,'spike':.9};LIFT={**CROUCH,'squash':.97,'yaw':.35,'lean':.08,'gaze':(.75,-.65),'smile':-.6,'hands':[(-.12,.05,.09),(.12,.05,.12)]}
        d=keys(T,(69.94,{**STAND,'yaw':.45,'gaze':(.4,-.3),'smile':-.6}),(70.29,{**STAND,'yaw':.20,'gaze':(.1,-.6),'smile':-.6}),(70.58,{**PEEK,'yaw':-.05}),(70.66,{**PEEK,'yaw':-.05,'squash':.88}),(70.80,{**UP,'yaw':.5,'gaze':(.6,-.2),'smile':-.4,'spike':1.}),(70.94,{**LIFT,'squash':.76},'hit'),(71.28,LIFT),(71.44,{**LIFT,'gaze':(.8,-.7)}),(71.58,{**LIFT,'yaw':-.02,'gaze':(0,.05),'lean':.02,'smile':-1.}),(71.72,{**STAND,'gaze':(0,.1),'smile':-1.,'hands':A(_h(.150,.10,.07)),'yaw':0.}),(71.90,{**STAND,'gaze':(0,.05),'smile':-1.}),(71.95,{**STAND,'squash':.96}))
        P=posed(alive(d,T,.6,2.1),p,.24+d['yaw']);lv,lf_=leaf(s.lf,-2.36,lift,.29)
        if 70.94<T<71.72:ed=lv[[15*15,15*15+14],:3].astype(float);tip=ed[np.argmin(ed[:,0])];k=ss(70.94,71.05,T)*(1-ss(71.60,71.70,T));g=(tip+A([-.004,.010,.0])-P.at)@P.R;so=A([.10,.13,.05]);e=g-so;g=so+e*min(1,.20/np.linalg.norm(e));P.hands[1]=mix(P.hands[1],g,k)
        f=s.it(T);g=s.it(T+.03);v=np.linalg.norm(g-f)/.03;eye=mix((1.90,.60,3.62),(1.86,.56,3.50),(T-69.94)/2.)
        s.put(T,P,friend=dict(x=f[0],z=f[1],yaw=.15,floor=0.,at=(mix(-.1,1.22,ss(71.66,71.86,T)),mix(.30,-.80,ss(71.66,71.80,T))),cut=TUFTS+[weed(2.32,2.43)],fall=(-.6,0,.6),droop=[.10+.50*min(v,1)+.06*math.sin(T*5+j)+.05*j for j in range(3)],look=P.at+A([0,.2,0]),wag=.10*math.sin(T*9)+min(v,1.)*.30*math.sin(T*31)),far=s.far+[(lv,lf_)],loose=[crumbs(T,t,s.g(*s.it(t)),5,.010,.3,.35,.16,.8,seed=int(t*50)) for t in(70.05,70.15,70.72,70.77,70.82,70.87,70.92)],eyes=.017,key=1.9,more=[(A([1.2,1.0,2.9]),.4,(.12,.15,.26),0.),(A([1.98,.52,2.86]),.12,(.075,.085,.095),0.)])
        return cam(eye,mix((1.62,.300,2.35),(1.79,.245,2.35),ss(70.68,71.08,T)),46,T)
class race(B4):
    """he steps back and falls into it. there you are! the three blades spring up. and off they go, side by side"""
    name,a,b='race',71.95,72.64
    def draw(s,T):
        w=s.w;c=s.g(*FIND);y=keys(T,(71.95,.0),(72.05,-.115,'out'),(72.14,-.110),(72.25,.0,'hit'));go=max(T-72.24,0);run=A([-.75,0,-.10])*go*1.05+A([-1.0,0,-.2])*go*go*.8;fp=c+run*.96+A([.27,0,.05])*ss(72.22,72.46,T);fp[1]=w.y(fp[0],fp[2])
        d=keys(T,(71.95,{**STAND,'squash':.96,'hands':A(_h(.170,.190,.05)),'spike':1.2,'smile':-.6}),(72.03,{**STAND,'squash':.84,'hands':A(_h(.170,.235,.05)),'spike':1.35,'smile':-.2}),(72.12,{**STAND,'squash':1.02,'hands':A(_h(.165,.255,.05)),'spike':1.2,'gaze':(.85,.2),'smile':1.,'yaw':.20}),(72.24,{**UP,'gaze':(.6,.2),'yaw':-.10}))
        if T<72.24:P=posed(alive(d,T,.4),c+A([0,y,0]),.10+d['yaw'])
        else:
            at=c+run+A([-.04,0,-.02]);at[1]=w.y(at[0],at[2])+.010;P=walk(limp(T)+.25,at,-.78*ss(72.24,72.42,T),stride=.17,run=.8,spike=1.1);P.lift+=.03+.075*math.sin(math.pi*min((T-72.24)/.11,1))*(T<72.35);P.gaze=(.55,-.15);P.hands=swing(limp(T)+.25)
            if T<72.32:Q=posed(alive(keys(T,(72.23,d),(72.32,d)),T,.4),at,P.yaw);k=ss(72.24,72.32,T);P.hands=[mix(a,b,k) for a,b in zip(Q.hands,P.hands)];P.feet=[mix(a,b,k) for a,b in zip(Q.feet,P.feet)];P.lift=mix(Q.lift,P.lift,k)
        sp=ss(71.97,72.06,T);s.put(T,P,friend=dict(x=fp[0],z=fp[2],yaw=.15-1.0*ss(72.26,72.45,T),floor=min(y,-.004) if T<72.24 else -.13*ss(72.24,72.36,T)-.01,droop=[.75*(1-sp)-.16*settle(T,72.06,1.,5.,.14)]*3,wag=.30*math.sin(T*24)*sp,lean=.9*ss(72.25,72.35,T),at=(mix(1.22,.45,ss(72.22,72.46,T)),mix(-.80,.95,ss(72.22,72.46,T))),fall=(.8,0,.3),cut=TUFTS),loose=[crumbs(T,71.95,c,30,.012,.8,1.2,.18,1.),crumbs(T,72.25,c,14,.012,.6,.8,.16,.9),crumbs(T,72.40,fp,9,.012,.5,.6,.16,.9)],key=1.9)
        k=ss(72.16,72.52,T);m=mix(c,P.at,.80*k);m[1]=mix(c[1],P.at[1],.6*k);return cam(m+mix((.10,.46,1.12),(.0,.54,1.56),k),m+mix((-.02,.11,0),(.03,.13,.08),k),42,T)
class race2(B4):
    """nobody sees where the bank ends. it stops at the water. he runs on, over the black pool, on nothing. he looks down. the big round stone opens just in time"""
    name,a,b='race2',72.64,74.45
    def setup(s):super().setup();s.pool=pool();s.xz=lambda t:keys(t,(72.64,A([1.46,2.14])),(72.94,A([1.19,1.76]),'line'),(73.30,A([1.01,1.50]),'line'),(73.64,A([.925,1.36]),'out'),(74.05,A([.90,1.30])),(74.31,A([.74,.79])),(74.45,A(ROCK),'line'))
    def draw(s,T):
        w=s.w;xz=s.xz(T);x,z=xz;lv=.125;gy_=max(w.y(x,z),0)+.012;top=w.stony.top(*ROCK);y=keys(T,(72.64,gy_),(72.80,max(gy_,.20)),(72.94,lv+.045),(73.30,lv),(73.64,lv),(73.95,lv-.010),(74.08,lv-.02),(74.27,.33,'out'),(74.45,top+.004,'hit'));at=A([x,y,z]);yw=-2.40;run=1-ss(73.52,73.68,T)
        ph=limp(T);P=walk(ph,at,yw,stride=.16*run+.02,run=.8*run,spike=1.05+.1*run);P.gaze=(.35*math.sin(T*3),.0);P.hands=swing(ph);P.lift+=.02*bob(T)*run
        if T>73.50:
            d=keys(T,(73.50,{**STAND,'lean':.10,'lift':.02,'hands':A(_h(.150,.120,.06))}),(73.66,{**LOOKDOWN,'lean':.26,'gaze':(0,-1.),'hands':A(_h(.150,.110,.06)),'feet':_h(.075,-.012,.03)}),(73.84,{**LOOKDOWN,'lean':.24,'gaze':(0,-1.),'smile':-.6,'hands':A(_h(.155,.125,.06)),'feet':_h(.075,-.012,.03)}),(73.94,{**STAND,'gaze':(0,.05),'smile':-1.,'spike':1.5,'hands':A(_h(.165,.170,.05)),'feet':_h(.075,-.016,.03)},'out'),(74.05,{**STAND,'gaze':(0,.05),'smile':-1.,'spike':1.5,'hands':A(_h(.165,.170,.05)),'feet':_h(.075,-.016,.03)}),(74.28,{**UP,'smile':-1.,'spike':1.5,'gaze':(0,-.3)}),(74.45,{**FALL,'gaze':(0,-.4)}));Q=posed(alive(d,T,.5,1.5),at,yw)
            if T<73.66:k=ss(73.50,73.66,T);Q.feet=[mix(a,b,k) for a,b in zip(P.feet,Q.feet)];Q.hands=[mix(a,b,k) for a,b in zip(P.hands,Q.hands)];Q.lift=mix(P.lift,Q.lift,k)
            if T>73.94:a=(T-73.94)*2*math.pi*4.5;e=ss(73.94,74.0,T)*(1-ss(74.28,74.4,T));Q.feet=[Q.feet[j]+A([0,.030*math.sin(a+j*math.pi),.050*math.cos(a+j*math.pi)])*e for j in(0,1)]
            P=Q
        # it: brakes at the water, then dives, and comes up in the stone
        dive=ss(73.98,74.10,T);f=keys(T,(72.64,A([1.34,2.32])),(72.70,A([1.30,2.23]),'line'),(72.86,A([1.17,1.98]),'out'),(73.98,A([1.17,1.98])));st=T>=74.10
        if st:up=ss(74.10,74.22,T);fr=dict(x=ROCK[0],z=ROCK[1],yaw=RY,floor=-.20*ss(74.22,74.34,T),size=max(up,.05),wag=.4*settle(T,74.22,1.,5.),droop=[.5*(1-up)]*3)
        else:fr=dict(x=f[0],z=f[1],yaw=-2.35,at=(1.1,.3),cut=TUFTS,floor=-.12*(1-ss(72.66,72.72,T))-.002,size=max(1-dive,.05),lean=.9*(T<72.7),droop=[.55*settle(T,72.72,1.,3.4,.16)-.05*ss(73.,73.3,T)]*3,look=at+A([0,.1,0]) if T>73.1 else None,wag=.10*math.sin(T*24)*ss(73.2,73.5,T)*(1-dive))
        s.put(T,P,stone=st,friend=fr,far=[s.pool],loose=[crumbs(T,72.70,s.g(1.22,2.02),18,.013,.7,.7,.16,.9)],key=2.6)
        u=(T-72.64)/1.81;return cam(mix((-.04,.70,.02),(-.03,.69,.05),u),mix(mix((1.08,.24,1.58),(.92,.135,1.30),ss(72.7,73.5,T)),(.80,.36,.90),ss(73.85,74.28,T)),45+5*ss(73.9,74.3,T),T)
class stone(B4):
    """bump, and deeper: bump. two eyes look out of the big round stone, and beside them three blades of grass"""
    name,a,b='stone',74.45,75.94
    def draw(s,T):
        w=s.w;h=w.stony.frame(*ROCK,RY);e=h['c']+fwd(h)*h['half'];ey=w.stony.top(e[0],e[2]);top=h['c'][1];y=keys(T,(74.45,top),(74.53,ey-.055,'out'),(74.60,ey-.050),(74.64,ey-.052),(74.74,ey-.152,'out'),(75.94,ey-.146));S={**STAND,'feet':_h(.075,0,.03)};k=ss(74.72,74.90,T)
        d=keys(T,(74.45,{**S,'hands':A(_h(.150,.255,.05)),'spike':1.4,'smile':-1.,'squash':.92}),(74.52,{**S,'hands':A(_h(.150,.245,.05)),'squash':.82,'spike':1.4,'smile':-1.},'out'),(74.63,{**S,'hands':A(_h(.150,.240,.06)),'smile':-1.,'spike':1.3}),(74.71,{**S,'hands':A(_h(.145,.260,.06)),'squash':.82,'spike':1.35,'smile':-1.},'out'),(74.92,{**S,'spike':1.1}),(75.10,{**S,'gaze':(-.8,-.2)}),(75.28,{**S,'gaze':(-.8,-.2)}),(75.42,{**S,'gaze':(.95,.25),'tilt':.04}),(75.66,{**S,'gaze':(.95,.25),'open':.75,'tilt':.06}),(75.94,{**S,'gaze':(.1,.05),'open':.85,'tilt':.03}))
        Q=hang(h,w.stony.top,alive(d,T,.7,1.3),ey-y,near=.035);P=posed(alive(d,T,.7,1.3),Q.at,RY);P.hands=[mix(a,b,k) for a,b in zip(P.hands,Q.hands)];j=.010*settle(T,74.45)+.012*settle(T,74.64);eye=mix((.30,.52+j,2.02),(.34,.46+j,1.82),(T-74.45)/1.49)
        s.put(T,P,stone=True,friend=dict(x=ROCK[0],z=ROCK[1],yaw=RY,floor=min(y-top,-.01),wag=.45*settle(T,74.45)+.45*settle(T,74.64)+.12*math.sin(T*3),look=P.at+A([0,.15,0]) if T>75. else None,droop=[.10*math.sin(T*2+j) for j in range(3)]),loose=[off([crumbs(T,74.45,h['c'],26,.010,.8,1.3,.15,1.,col=(.10,.105,.11),ground=.03),crumbs(T,74.64,h['c'],16,.010,.6,1.0,.15,1.,seed=3,col=(.10,.105,.11),ground=.03)],eye,P.at+A([0,.19,.03]),.10)],key=1.8)
        return cam(eye,(.69,.185+j+.085*(1-ss(74.45,74.68,T)),.66),40,T)
# ---------------------------------------------------------------- the still pool
class M4(B4):
    light,ex='moon',1.
    def setup(s):
        super().setup();s.pool=pool();s.h=s.w.stony.frame(*ROCK,RY,deep=.9);s.touch=A([ROCK[0]-.085,W0(.95),.955]);s.back=(A([-.25,.75,-.25]),.10,(.32,.42,.75),0.)          # moonlight from behind, that runs along every ring
    def moon(s,on,eye,far=.95,r=.050,glow=9.):
        """a full moon hung so that the lens sees it in the water at `on` (x,z)"""
        p=A([on[0],W0(on[1])+.0045,on[1]]);d=p-A(eye,float);d[1]*=-1;d/=np.linalg.norm(d);return disc(p+d*far,p,r,(1.,.96,.88),glow)
    def reach(s,P,k,dip):
        """his right-hand paw (left in the picture) goes out over the edge: k 0..1, dip 1 the claw is in the water"""
        g=s.touch+A([.0,.062-.018*dip,-.022]);P.hands[0]=mix(P.hands[0],(g-P.at)@P.R,k)+A([-.045,.020,.060])*4*k*(1-k)*(k<1)
    def fr(s,T,P,**k):return {**dict(x=ROCK[0],z=ROCK[1],yaw=RY,floor=-.9,wag=.06*math.sin(T*1.5),droop=[.12]*3,look=P.at+A([0,.15,.1])),**k}
class moon(M4):
    """moonlight. a pool like a mirror. the floor in the stone is gone. he waits for the bad thing. it does not come. one claw touches the water: a ring"""
    name,a,b='moon',75.94,77.46
    def draw(s,T):
        w=s.w;h=s.h;u=(T-75.94)/1.52;eye=mix((.18,.25,2.04),(.24,.235,1.90),u);r=ss(76.16,76.42,T)*(1-ss(76.62,76.86,T));dp=keys(T,(75.94,.150),(76.02,.170,'out'),(76.14,.152),(76.40,.110),(76.66,.110),(76.93,.146),(77.46,.140))
        q=keys(T,(75.94,{**HANG,'spike':1.4,'smile':-1.,'gaze':(0,-.2)}),(76.03,{**HANG,'spike':1.4,'smile':-1.,'open':.5}),(76.13,{**HANG,'spike':1.3,'smile':-1.,'open':.5}),(76.24,{**HANG,'gaze':(-.2,-.5)}),(76.46,{**HANG,'gaze':(-.3,-.9),'lean':.22}),(76.66,{**HANG,'gaze':(-.3,-.8),'lean':.20}),(76.90,{**HANG,'gaze':(-.1,-.6)}),(77.20,{**HANG,'gaze':(0,-.3)}),(77.46,{**HANG,'gaze':(-.1,-.55)}))
        P=hang(h,w.stony.top,alive(q,T,.7),dp,at=(-.132,.114),near=.050+.040*r,sway=.03*math.sin(T*1.7));cl=[.6*ss(76.70,76.86,T)*(1-ss(t-.055,t,T)) for t in SIX(76.94)];s.reach(P,r,ss(76.34,76.46,T)*(1-ss(76.50,76.60,T)))
        s.put(T,P,stone=True,claws=cl,friend=s.fr(T,P),things=rings(T,76.46,s.touch[0],s.touch[2]),far=[s.pool],eyes=.016,glow=.22,key=1.3,more=[s.back])
        return cam(eye,mix((.60,.125,.80),(.61,.130,.80),u),42,T)
class moon2(M4):
    """another ring, all the way out to the moon in the water. nothing bad has happened. he looks at us"""
    name,a,b='moon2',77.46,78.81
    def draw(s,T):
        w=s.w;h=s.h;u=(T-77.46)/1.35;eye=mix((-.02,.50,2.36),(.02,.47,2.26),u);k=1-ss(77.60,77.95,T)
        q=keys(T,(77.46,{**HANG,'gaze':(-.3,-.8),'lean':.22}),(77.70,{**HANG,'gaze':(-.3,-.6),'lean':.14}),(78.05,{**HANG,'gaze':(-.4,-.2)}),(78.30,{**HANG,'gaze':(-.10,.25)}),(78.81,{**HANG,'gaze':(-.10,.25),'tilt':.06}))
        P=hang(h,w.stony.top,alive(q,T,.7,1.3),mix(.140,.110,k),near=.050+.040*k,sway=.03*math.sin(T*1.7));s.reach(P,k,1-ss(77.50,77.62,T));mo=s.moon((.10,1.21),eye,1.32,.105,5.)
        s.put(T,P,stone=True,friend=s.fr(T,P),things=rings(T,77.46,s.touch[0],s.touch[2],1.2,.42)+rings(T,76.46,s.touch[0],s.touch[2],1.,.42),far=[s.pool,mo],eyes=.016,glow=.22,key=1.3,more=[(A(mo[0][0,:3],float),.10,(.32,.42,.75),0.)])
        return cam(eye,mix((.42,.125,.93),(.44,.13,.90),u),41,T)
class please(M4):
    """he taps on the stone, seven times. well? he is asking for it"""
    name,a,b='please',78.81,79.95
    TAP=(78.81,78.96,79.15,79.31,79.46,79.65,79.81)
    def draw(s,T):
        w=s.w;h=s.h;hit=max(ss(t-.07,t,T)*(1-ss(t+.02,t+.075,T)) for t in s.TAP);u=(T-78.81)/1.14
        q=keys(T,(78.81,{**HANG,'gaze':(.55,-.45),'tilt':.03}),(79.05,{**HANG,'gaze':(.95,.15),'tilt':.06}),(79.38,{**HANG,'gaze':(.95,.15),'tilt':.09}),(79.55,{**HANG,'gaze':(-.05,.12),'tilt':.12}),(79.88,{**HANG,'gaze':(-.05,.15),'tilt':.14,'spike':1.15}),(79.95,{**HANG,'gaze':(.0,.15),'tilt':.12,'spike':1.2}))
        P=hang(h,w.stony.top,alive(q,T,.6,2.3),.126-.008*u,near=.055,at=(-.104,.112),lift=(0,.052*(1-hit)));P.lift+=.004*hit
        s.put(T,P,stone=True,claws=[0,0,0,.05,.30*(1-hit),.05],friend=s.fr(T,P,wag=.10*math.sin(T*3)+.12*max(fall(T,t,.07) for t in s.TAP)*(-1)**sum(t<=T for t in s.TAP),droop=[.10-.10*u]*3),far=[s.pool],eyes=.016,glow=.22,key=1.3)
        return cam(mix((.50,.41,1.60),(.54,.395,1.48),u),mix((.715,.215,.70),(.71,.220,.70),u),34,T)
ALL=[still,still2,monster,search,search2,race,race2,stone,moon,moon2,please]
BLOW=[(67.95,.07,9),(68.31,.08,11),(71.95,.04,6),(74.45,.05,7),(74.64,.05,8)]
