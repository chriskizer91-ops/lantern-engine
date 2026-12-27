"""act 3, wood A, low orange sun. 47.95 to 63.95. the seat game: one joke, three times, growing. a cushion, a stool, a feather. then his friend goes wild with joy."""
from kit8 import *
from kit8 import _h
from terror import _ball
S1=(.10,1.15);Y1=.10                           # round one: the cushion. the fox cub sleeps behind him, all the way through
S2=(.80,1.38);Y2=.12                           # round two: the stool
CAPAT=(-.31,1.03);FEAT=(-.43,.90)                # what still lies there, waiting to be sat on
S3=(1.10,2.50);Y3=-.10                         # round three: the feather
UPR=A([[-1.,0,0],[0,0,1.],[0,1.,0]]).T         # a feather standing up in the ground
class C3(Shot):
    wood,light='A','low';EAR=()                # EAR: when the sleeping cub's ear twitches
    def ground(s,x,z,up=0.):return A([x,s.w.y(x,z)+up,z])
    def cub(s,T):
        """the fox cub sleeps through all of it. worked out breathed in and breathed out once, then only mixed (0.03 s, not 1.7)"""
        w=s.w
        if not hasattr(w,'cub3'):a,f=w.cub.pose((.67,.4055,.173),.055,breath=0.);b,_=w.cub.pose((.67,.4055,.173),.055,breath=1.);w.cub3=(a,(b-a)[:,:6],f)
        a,d,f=w.cub3;v=a.copy();v[:,:6]+=d*np.float32(.5+.5*math.sin(T*1.5));k=sum(settle(T,t+.05,1.,5.,.16) for t in s.EAR)
        if s.EAR and not hasattr(w,'cub3e'):e,_=w.cub.pose((.67,.4055,.173),.055,breath=0.,ear=1.);w.cub3e=(e-a)[:,:6]
        if abs(k)>.01:v[:,:6]+=w.cub3e*np.float32(k)
        return v,f
    def haze(s,k=1.):s.w.S.sig=s.w.q['sky']['sig']*k       # how thick the evening haze is. every shot here sets it again
    def gaps(s,p,r=.55):s.haze();return [(p,0.,r),((.9,.6),.55,.6)]
def hold(h,d,deep=.112,near=.050,to=0.):
    """hanging(), but as a pose with its place in it, so that keys() can go in and out of it. to: how far to the side"""
    k=deep-.120;d=dict(d);q=A(d['hands'],float).copy();q[:,1]+=k;d['hands']=q;y=math.atan2(h['z'][0],h['z'][2]);d['at']=h['c']+A([math.sin(y),0,math.cos(y)])*near+side(h)*to-A([0,1,0])*(deep+.022);d['yaw']=y+d.pop('turn',0.);return d
def on(d,at,yaw,turn=0.,**k):return {**d,'at':A(at,float),'yaw':yaw+turn,**k}
def grip(P,i,p):P.hands[i]=((A(p,float)-P.at)@P.R)/P.size**2          # his hand i goes to a place in the world
def body(d,T,much=.6,look=None,seed=0.):return posed(alive(d,T,much,seed),d['at'],d['yaw'],look)
def taps(T,L,up=.14):
    """a toe that comes down on every time in L: 0 down, 1 up in between"""
    if T<L[0]-up*1.6 or T>=L[-1]:return 0.
    if T<L[0]:return math.sin(math.pi*min((T-L[0]+up*1.6)/(up*1.6),1)**1.6)
    i=sum(t<=T for t in L)-1;return math.sin(math.pi*((T-L[i])/(L[i+1]-L[i]))**1.25)
def arc(T,a,b,p,q,high):
    """a jump from p at a to q at b"""
    u=min(max((T-a)/(b-a),0),1);x=mix(p,q,u);x[1]+=4*high*u*(1-u);return x
def clean(L,e,at,wide=.13,near=.42):
    """no flying bit between the lens and his face, and none on the lens"""
    o=[];v=A(at,float)-e;n=np.linalg.norm(v);v=v/n
    for c in L:
        if c is None or not len(c):continue
        d=c[:,:3]-e;a=d@v;r=np.linalg.norm(d-a[:,None]*v,axis=1);q=np.where(a<n+.02,np.clip((r-wide*np.clip(a/n,.3,1))/.05,0,1),1.)*np.clip((np.linalg.norm(d,axis=1)-near)/.12,0,1);c=c.copy();c[:,3:12]*=q[:,None];o.append(c[q>.05])
    return o
def plume(w,at,R=None,size=1.,T=0.,curl=.35,k=.50):
    """his feather, a little darker: it stands in the full evening sun"""
    v,f=w.things.feather(at,R=R,size=size,T=T,curl=curl);v=v.copy();v[:,6:9]*=k;return v,f
def gilled(w,at,yaw=0.,R=None,size=1.,n=54):
    """his red stool, with thin gills under the cap, for when we look at it from below"""
    an=np.arange(n)/n*2*np.pi+.02*np.sin(np.arange(n)*7);rr=np.linspace(0,1,7);lo=A([.026,.074]);R0=lo[0]+(lo[1]-lo[0])*rr;y1=np.interp(R0,[.018,.045,.075],[.050,.048,.0445]);y0=y1-.0075*np.sin(np.pi*np.clip(rr*.92+.06,0,1))**.5;V=np.zeros((n*14,12),np.float32);F=[]
    c,sn=np.cos(an),np.sin(an);X=np.stack([c[:,None]*R0,sn[:,None]*R0],-1)
    for k,y in enumerate((y1,y0)):o=V[k*7*n:(k+1)*7*n];o[:,0]=X[...,0].ravel();o[:,1]=np.tile(y,n);o[:,2]=X[...,1].ravel();o[:,3]=np.repeat(-sn,7);o[:,4]=-.35;o[:,5]=np.repeat(c,7);o[:,6:9]=A([.70,.55,.38]) if k else A([.34,.20,.12]);o[:,9]=.7
    i=(np.arange(n)[:,None]*7+np.arange(6)[None]).ravel();m=7*n;F=np.concatenate([np.stack([i,i+1,i+m],1),np.stack([i+1,i+m+1,i+m],1)]).astype(np.uint32);
    # the lip: the red skin curls over the edge a little, with white warts on it, and the light of the sky shines through. so one sees from below, too, whose hat this is
    n2,m2=72,6;a2=np.linspace(0,2*np.pi,n2+1)[:,None];b2=np.linspace(0,1,m2)[None];Rl=(.0735+.0150*b2)*(1+.018*np.sin(a2*4+.5));Y=.0425-.0022*np.sin(np.pi*b2)+.0060*b2**2+0*a2;L=np.zeros(((n2+1)*m2,12),np.float32);L[:,0]=(np.cos(a2)*Rl).ravel();L[:,1]=Y.ravel();L[:,2]=(np.sin(a2)*Rl).ravel();L[:,3]=(np.cos(a2)*(.2+.5*b2)).ravel();L[:,4]=-1.;L[:,5]=(np.sin(a2)*(.2+.5*b2)).ravel();L[:,3:6]/=np.linalg.norm(L[:,3:6],axis=1,keepdims=True);L[:,6:9]=A([.78,.040,.018]);L[:,9]=.45;L[:,10]=np.broadcast_to(LIP*(.45+.55*b2),(n2+1,m2)).ravel();j=(np.arange(n2)[:,None]*m2+np.arange(m2-1)[None]).ravel();lip=(L,np.concatenate([np.stack([j,j+1,j+m2],1),np.stack([j+1,j+m2+1,j+m2],1)]).astype(np.uint32));W=[]
    for k in range(11):
        q=k/11*2*np.pi+.35*math.sin(k*2.3);x=A([math.cos(q)*.0845,.0438,math.sin(q)*.0845])*A([1+.018*math.sin(q*4+.5),1,1+.018*math.sin(q*4+.5)]);g,h=_ball(x,.0040+.0022*abs(math.sin(k*1.7)),A([.88,.82,.70]),.75,0.,7);g=np.array(g,np.float32);g[:,10]=.24;W.append((g,h))
    C0=w.things.cap_[0].copy();sm=(np.hypot(C0[:,0],C0[:,2])<.036)&(C0[:,1]<.0465);C0[sm,10]=.10+.16*ss_(.0,.03,C0[sm,1]);V[:7*n,10]=.02;V[7*n:14*n,10]=.13                 # and a pale stem under warm gills
    return moved(join([(C0,w.things.cap_[1]),(V,F),lip,*W]),at,rot(yaw) if R is None else R,size)
LIP=.55
def topcube(w,L,x,z):
    """how high the top of the uppermost block of size L is at a place"""
    C=w.blk[L];s=UNIT*2**L;g=w.y(x,z);m=(np.abs(C[:,0]-x)<=s*.5)&(np.abs(C[:,2]-z)<=s*.5)&(np.abs(C[:,1]-g)<s*1.1+.03);return float(C[m,1].max()+s*.5) if m.any() else g
# ---------------------------------------------------------------- round one: the cushion, from the front
class moss1(C3):
    """he has an idea: a big moss cushion, clap, ON the hole. sit. at last, a soft seat! for a quarter of a second. the cushion slips past him into the dark"""
    name,a,b='moss1',47.95,50.45
    EAR=(47.95,48.30)
    def setup(s):
        w=s.w;s.c=s.ground(*S1);s.h=w.fr.frame(*S1,Y1,deep=.5);s.cap=w.things.cap(s.ground(*CAPAT),.4,size=1.25);s.fe=s.ground(*FEAT,.13);q=s.c-fwd(s.h)*.31;s.back=s.ground(q[0],q[2])
    def draw(s,T):
        w,h=s.w,s.h;c,X,U,Z=h['c'],side(h),h['up'],fwd(h);SZ=1.45
        # the hole is open and dark. at 48.30 the cushion claps on it, and its floor comes up to hold it. at 48.65 the low note goes, and the floor too
        fl=keys(T,(47.95,-.40),(48.22,-.40),(48.33,-.045),(48.46,-.045),(48.50,-.058,'out'),(48.58,-.045),(48.66,-.045),(48.80,-.75,'out'),(49.24,-.75),(49.38,-.150),(50.06,-.150),(50.20,-.75))
        sq=keys(T,(48.26,1.),(48.33,.80,'out'),(48.41,1.),(48.45,1.),(48.50,.72,'out'),(48.58,.94),(48.66,.90),(48.72,.93));high=lambda q:c+U*(-.012+.066*SZ*q)
        H1=lambda dp,**k:hold(h,{**HANG,'hands':A([(-.128,.222,.155),(.112,.222,.160)]),**k},dp,to=.035);seat=lambda d,up=0.,**k:on(d,high(sq if T<48.72 else .93)+U*up,Y1,**k);bk=lambda d,up=0.,**k:on(d,s.back+U*up,Y1,**k)
        d=keys(T,(47.95,bk(CROUCH,squash=.82,lean=.0,spike=1.45,smile=.2,gaze=(0,-.6))),(48.06,bk(STAND,squash=.98,spike=1.15,gaze=(0,-.75),smile=.6),'out'),(48.14,bk(STAND,squash=1.,gaze=(0,-.75),smile=1.)),(48.22,bk(STAND,squash=1.10,lean=-.07,spike=1.3,gaze=(0,-.6),smile=1.)),(48.30,bk(CROUCH,squash=.78,lean=.30,spike=1.35,smile=1.,gaze=(0,-.35)),'hit'),(48.335,bk(CROUCH,squash=.76,lean=.24,spike=1.2,smile=1.,gaze=(0,-.2))),
            (48.47,seat(SIT,.0,squash=.82,open=.9,spike=1.2,smile=1.,hands=A(_h(.150,.130,.06))),'line'),(48.55,seat(SIT,open=.24,squash=.98,hands=A(_h(.150,.052,.070)),spike=.75,smile=1.),'out'),(48.60,seat(SIT,open=.18,squash=.96,hands=A(_h(.150,.085,.070)),spike=.7,smile=1.)),(48.65,seat(SIT,open=.18,squash=.94,hands=A(_h(.150,.050,.070)),spike=.7,smile=1.)),(48.71,seat(SIT,open=.30,squash=.94,hands=A(_h(.150,.060,.070)),spike=.8,smile=.6)),
            (48.78,seat(SIT,.02,open=1.,spike=1.5,hands=A(_h(.170,.230,.05)),gaze=(0,-.7),smile=-1.)),(48.92,H1(.245,spike=1.5,smile=-1.,gaze=(0,.2)),'hit'),(48.98,H1(.235,spike=1.4,smile=-1.,gaze=(0,.2))),(49.11,H1(.108,spike=1.2,gaze=(-.8,.1)),'out'),(49.18,H1(.112,gaze=(-.9,-.1))),(49.29,H1(.118,gaze=(-.75,-.8),tilt=.07)),(49.35,H1(.098,gaze=(-.55,-.95),tilt=.09),'out'),(49.60,H1(.106,gaze=(-.45,-.95),tilt=.07)),
            (49.68,H1(.100,gaze=(-1.,.15),tilt=.03,spike=1.1),'out'),(49.76,H1(.094,gaze=(-1.,.12),tilt=.05,spike=1.1,smile=.6)),(49.86,H1(.086,gaze=(-1.,.12),tilt=.12,spike=1.15,smile=1.,hands=A([(-.215,.250,.085),(.104,.222,.160)])),'out'),(49.96,H1(.084,gaze=(-1.,.12),tilt=.13,smile=1.,hands=A([(-.205,.262,.085),(.104,.222,.160)]))),(50.04,H1(.082,gaze=(-1.,.12),tilt=.16,smile=1.,hands=A([(-.235,.250,.085),(.104,.222,.160)])),'out'),(50.12,H1(.084,gaze=(-1.,.12),tilt=.16,smile=1.,hands=A([(-.232,.250,.085),(.104,.222,.160)]))),(50.20,H1(.125,gaze=(0,.1),spike=1.35,smile=-1.),'out'),(50.30,H1(.122,gaze=(0,.05),open=.75)),(50.36,H1(.128,gaze=(0,.1),spike=1.35,open=1.)),(50.45,H1(.30,gaze=(0,.4),spike=1.5),'hit'))
        if 48.335<T<48.47:d['at']=d['at']+U*.055*math.sin(math.pi*(T-48.335)/.135)
        cl=None
        if T>=48.84:cl=tick(T,SIX(48.94)) if T<49.75 else [.5+.5*math.sin((T-49.76)*21)*(T<50.1)]*3+[0.]*3 if T<50.14 else [.5*(1-ss(50.14,50.2,T))]*3+[0.]*3 if T<50.2 else [ss(50.28,50.34,T),ss(50.30,50.36,T),ss(50.32,50.38,T)]+[ss(50.36,50.42,T)]*3
        P=body(d,T,.5,seed=2.)
        # the cushion: in his arms, clap, on the hole. under him. hops onto the edge, wobbles there, slips in past him
        lay=c-U*.012;hd=lambda z,y:mix(s.back,c,.5)*A([1,0,1])+A([0,s.back[1]+y,0])+Z*z
        k=ss(48.72,48.92,T);cp=mix(lay,c-X*.175+U*.012,k)+U*(.05*math.sin(math.pi*k));ro=.30*k-.05*k*math.sin(T*22)*math.exp(-(T-48.9)*2 if T>48.9 else 0);pt=0.
        if T<48.34:cp=keys(T,(47.95,hd(.05,.010)),(48.06,hd(.05,.040),'out'),(48.14,hd(.05,.040)),(48.22,hd(.07,.085)),(48.30,lay,'hit'));pt=keys(T,(47.95,-.10),(48.22,-.30),(48.30,0.,'hit'))
        if T>49.08:cp=keys(T,(49.08,c-X*.175+U*.012),(49.20,c-X*.120-U*.030),(49.40,c-X*.085-U*.33),(49.55,c-X*.05-U*.70),ease='line');ro=keys(T,(49.08,.30),(49.20,-.95),(49.40,-1.50))
        cu=w.things.cushion(cp,R=rot(Y1,pt,ro),size=SZ-.10*ss(48.72,48.9,T),squash=sq if T<48.72 else 1.) if T<49.55 else None
        g=1-ss(48.32,48.38,T)
        if g>0:
            for i,q in enumerate((-1,1)):x=P.out(P.hands[i]);grip(P,i,mix(x,cp+X*q*.128+U*.050+Z*.02,g))
        dr=[max(ss(t-.02,t+.045,T)-.80*ss(49.45+.1*j,49.75+.1*j,T),0.)*.95 for j,t in enumerate((48.15,48.19,48.23))]
        E=crushed(w,c,pulse(T,[(47.95,1.),(50.42,.0)],.95,heal=.7),3)
        k=.012*settle(T,47.95)+.006*settle(T,48.30);u0=ss(48.32,48.72,T);u=ss(48.85,49.5,T);e=c+mix(mix((.08,.74+k,1.44),(.10,.56+k,1.52),u0),(.06,.50,1.30),u);s.e=e;C=cam(e,c+mix(mix((.02,.095+k,-.05),(.02,.13+k,0),u0),(-.02,.07,0),u),38,T);F=P.at+A([0,.17,0])
        show(w,T,P,claws=cl,friend=dict(x=S1[0],z=S1[1],yaw=Y1,floor=fl,cubes=.03,at=(1.28,.05),droop=dr,wag=.10*math.sin(T*2.2)+.3*settle(T,47.95),look=c+A([-.3,0,0]) if T>49.5 else None,shake=.6*fall(T,47.95,.12)+.4*fall(T,48.30,.08)),things=[cu,s.cap,plume(w,s.fe,R=rot(-.25,.10,-.22)@UPR,size=1.35,T=T)],far=[s.cub(T)],
            crush=E,loose=clean([crumbs(T,47.95,s.back-Z*.06,34,.034,1.25,1.9,.34,.9),crumbs(T,47.95,s.back,50,.012,1.0,1.6,.30,1.0,seed=3),crumbs(T,48.30,c+Z*.02,26,.011,.9,.7,.20,.6,seed=5),crumbs(T,48.74,c,14,.014,.3,.4,.16,.7)],C[:3],F),key=mix(.55,.3,u0),gaps=s.gaps(S1,.62))
        return C
class moss2(C3):
    """bump, bump, and out. he tests the ground with one toe, five times. firm. behind his shoulder: three blades of grass"""
    name,a,b='moss2',50.45,51.95
    N=(51.16,51.30,51.46,51.65,51.81);EAR=(50.64,)
    def setup(s):
        w=s.w;s.c=s.ground(*S1);s.h=w.fr.frame(*S1,Y1,deep=.5);s.p=s.ground(.47,1.27);s.cap=w.things.cap(s.ground(*CAPAT),.4,size=1.25);s.fe=s.ground(*FEAT,.13)
    def draw(s,T):
        w,h=s.w,s.h;c,X,U,Z=h['c'],side(h),h['up'],fwd(h);y=.22
        fl=keys(T,(50.45,-.135),(50.50,-.155,'out'),(50.62,-.135),(50.66,-.215,'out'),(50.86,-.19),(51.02,0.));N=s.N
        inn=lambda d,v,**k:on(d,c+U*v+Z*.02,Y1,**k)
        l=taps(T,N);n=sum(t<=T for t in N);tx=(.095,.115,.085,.120,.100,.100)[n];pk=max(fall(T,t,.05) for t in N)
        ST=lambda **k:on(STAND,s.p,y,**k);toe=lambda **k:ST(hands=A(_h(.160,.120,.045)),lean=-.03,tilt=.09,smile=.2,**k)
        d=keys(T,(50.45,inn(SIT,-.135,squash=.68,spike=1.45,hands=A(_h(.170,.230,.03)),smile=-1.)),(50.55,inn(FALL,-.045,gaze=(0,.1)),'out'),(50.64,inn(SIT,-.18,squash=.58,spike=1.6,hands=A(_h(.180,.200,.03)),smile=-1.),'hit'),(50.72,inn(UP,-.02,smile=-.5),'out'),(50.94,ST(squash=.74,hands=A(_h(.150,.030,.090)),spike=1.2,lean=.12,smile=.0),'hit'),(51.05,toe(gaze=(.35,-.7)),'out'),
            (51.40,toe(gaze=(.35,-.8))),(51.52,toe(gaze=(.1,.05),open=.95)),(51.62,toe(gaze=(.35,-.75))),(51.81,toe(gaze=(.3,-.7))),(51.875,ST(smile=1.,gaze=(0,.05),lean=-.05,spike=1.)),(51.92,ST(smile=1.,gaze=(0,.05),lean=.20,open=.45,spike=.9)),(51.95,ST(smile=1.,lean=.16,open=.45,spike=.9)))
        if 50.72<T<50.94:d['at']=arc(T,50.72,50.94,c-U*.02+Z*.02,s.p,.075)
        if T>50.98:
            k=ss(50.98,51.08,T)*(1-ss(51.82,51.88,T));f=A(d['feet'],float).copy();f[1]=mix(f[1],(tx,.004+.080*l,.150),k);d['feet']=f;d['lean']=d['lean']+.05*pk*(n>0);d['tilt']=d['tilt']+.03*l
        P=body(d,T,.5,seed=1.5)
        sl=ss(51.02,51.45,T);fx=mix(c,s.p+A([-.43,0,-.13]),sl)
        E=crushed(w,c,pulse(T,[(50.45,.55),(50.64,1.)],.80,heal=.45,stay=.12),3)
        k=.012*settle(T,50.64);u=ss(50.70,51.12,T);C=cam(mix(c+A([.52,.60+k,1.42]),s.p+A([.24,.40,1.06]),u),mix(c+A([.06,.09+k,0]),s.p+A([-.06,.105,-.03]),u)+A([0,.05*math.sin(math.pi*min(max((T-50.66)/.36,0),1)),0]),38,T);F=P.at+A([0,.17,0])
        show(w,T,P,friend=dict(x=fx[0],z=fx[2],yaw=Y1,floor=fl,cubes=.03 if fl<-.02 else 0.,at=(1.2,.05),wag=.10*math.sin(T*2.2)+.30*settle(T,50.45)+.35*sl*(1-sl)*4*math.sin(T*30)+.12*ss(51.8,51.9,T)*math.sin(T*40),look=s.p+A([0,.2,.3]) if T>51.2 else None,shake=.8*fall(T,50.64,.12)),things=[s.cap,plume(w,s.fe,R=rot(-.25,.10,-.22)@UPR,size=1.35,T=T)],far=[s.cub(T)],
            crush=E,loose=clean([crumbs(T,50.45,c,20,.030,.9,1.4,.2,.7),crumbs(T,50.64,c,44,.040,1.3,2.1,.22,.8),crumbs(T,50.64,c,40,.012,1.0,1.6,.20,.9,seed=3)]+[crumbs(T,t,s.p+A([.12,.0,.17]),5,.008,.25,.35,.02,.5,seed=j) for j,t in enumerate(N)],C[:3],F),key=.25,gaps=s.gaps(s.p[[0,2]],.62))
        return C
# ---------------------------------------------------------------- round two: the stool, from inside the hole
class cap1(C3):
    """round two, a better seat. we are down in the hole. a square of sky, his bottom, his red stool goes past us, and two eyes look after it"""
    name,a,b='cap1',51.95,54.45
    def setup(s):s.c=s.ground(*S2);s.h=s.w.fr.frame(*S2,0.,deep=1.2)
    def draw(s,T):
        w,h=s.w,s.h;c,X,U,Z=h['c'],side(h),h['up'],fwd(h);SZ=1.16;TP=.088*SZ
        sag=keys(T,(51.95,-.075),(52.04,-.045,'out'),(52.15,-.052),(52.21,-.030,'out'),(52.40,-.050),(52.63,-.050),(52.74,-.115,'out'),(53.10,-.105));off=-X*.004-Z*.068      # the stool stands toward the back, so that there is sky in front of it to look down through
        cat=c+U*(sag-.03)+off;tl=.10+.10*settle(T,51.95)+.12*settle(T,52.15)+.10*ss(52.65,52.8,T)*math.sin(T*17)+.34*ss(52.75,53.15,T)**2;ca=gilled(w,cat,.3,R=rot(.3,tl,-.12-.6*(tl-.10)),size=SZ) if T<53.15 else None
        if T>=53.15:t=T-53.15;q=cat-U*(4.9*t*t+.25*t)+X*(-.30*t)+Z*(.10*t);ca=gilled(w,q,R=rot(.3,.36-5.*t,-.28+3.2*t),size=SZ) if t<.8 else None
        sit=lambda d,up=0.,fw=0.,**k:on(d,c+off+U*(sag+TP-.03+up)+Z*fw,0.,**k);peek=lambda **k:sit({**SIT,'pitch':1.22},.0,.062,spike=.9,smile=-.3,hands=A(_h(.150,.10,.10)),**k)
        arms=A(_h(.185,.075,.030));over=lambda z,v=0.,**k:on(P_(pitch=1.28,hands=A(_h(.128,.084+(-.16-z),.090)),feet=A(_h(.07,-.02,-.02)),spike=1.),c+Z*z+U*(-.03+v),0.,**k);hid=A(_h(.10,.02,.06))
        # sits · yelp · bends over the front of his stool: who was that? · the floor goes · the stool goes · out he climbs · empty sky · two eyes look after it
        d=keys(T,(51.95,sit(SIT,squash=.64,spike=1.3)),(52.05,sit(SIT,squash=.94,spike=.8),'out'),(52.13,sit(SIT,squash=.86)),(52.19,sit(SIT,.045,squash=1.05,spike=1.6,hands=A(_h(.18,.20,.02)),feet=A(_h(.11,.01,.12))),'out'),(52.24,sit(SIT,.02,squash=1.,spike=1.3,hands=A(_h(.16,.14,.06)))),
            (52.36,peek(gaze=(0,-.1)),'out'),(52.48,peek(gaze=(-.05,.0),tilt=.05)),(52.63,peek(gaze=(.05,.05),tilt=.02)),(52.75,sit(SIT,.0,squash=1.,spike=1.5,hands=arms+A([0,.10,0]),feet=A(_h(.150,.060,.120))),'out'),(52.94,sit(SIT,.0,hands=arms+A([0,.05,0]),feet=A(_h(.165,.060,.120)),spike=1.4)),(53.14,sit(SIT,.0,hands=arms+A([0,.05,0]),feet=A(_h(.165,.060,.120)),spike=1.4)),
            (53.22,on(SIT,c-U*.055-Z*.03,0.,hands=arms,feet=A(_h(.165,.040,.110)),spike=1.5)),(53.30,on(SIT,c-U*.045-Z*.05,0.,hands=arms,feet=A(_h(.150,.040,.110)),spike=1.3)),(53.45,on(CROUCH,c-Z*.13+U*.035,0.,squash=.85,hands=A(_h(.16,.10,-.03)),feet=A(_h(.10,.02,.09)))),(53.62,on(CROUCH,c-Z*.50+U*.0,0.,hands=hid,feet=hid)),
            (53.74,over(-.47,-.02,open=1.)),(53.90,over(-.150,.0,open=1.,gaze=(-.2,-.05)),'out'),(53.98,over(-.160,.0,open=1.,gaze=(-.25,-.1))),(54.08,over(-.155,.0,gaze=(.2,-.1),tilt=.08)),(54.19,over(-.130,.0,gaze=(0,.05),tilt=-.04,smile=-.5)),(54.29,over(-.105,-.005,gaze=(0,.05),smile=-.5)),(54.35,over(-.085,-.01,gaze=(0,0),smile=-1.,spike=1.5)),(54.45,over(-.02,-.27,gaze=(0,0),smile=-1.,spike=1.6,pitch=1.5),'hit'))
        cl=tick(T,SIX(52.94)) if 52.72<T<53.5 else None;kk=.035*ss(52.66,52.76,T)*(1-ss(53.5,53.6,T))+.012*(T<52.24);d['feet']=A(d['feet'])+A([[0,kk*math.sin(T*30),kk*math.cos(T*30)],[0,-kk*math.sin(T*30),-kk*math.cos(T*30)]]);P=body(d,T,.5)
        g=ss(52.25,52.36,T)*(1-ss(52.63,52.72,T))
        if g>0:
            for i,q in enumerate((-1,1)):grip(P,i,mix(P.out(P.hands[i]),c+X*q*.150+Z*.150+U*.012,g))               # both hands on the front edge, left and right of his face
        dr=[max(.62*ss(t-.02,t+.045,T)*(1-ss(52.62,52.8,T)),.30*ss(53.86+.13*j,53.98+.13*j,T)) for j,t in enumerate((52.15,52.19,52.23))]
        k=.010*settle(T,51.95);v=ss(53.0,53.8,T);C=cam(c+mix((.02,-.70+k,.07),(.02,-.66+k,.05),v),c+mix((.0,0,.02),(.0,0,-.02),v),mix(52,46,ss(53.4,54.3,T)),T,hand=.6);F=P.at+A([0,.17,0])
        show(w,T,P,claws=cl,friend=dict(x=S2[0],z=S2[1],yaw=math.pi/2,floor=-1.30,cubes=.06,at=(.50*(1-ss(53.3,53.8,T))-.05,1.10),fall=-X+Z*.10,droop=dr,wag=.10*math.sin(T*2.4)+.25*settle(T,52.2)),things=[ca],
            loose=clean([crumbs(T,t,c+A([0,-.02,0]),n,z,.22,.1,.20,1.0,seed=j,ground=float(c[1]-1.25)) for j,(t,n,z) in enumerate(((51.95,26,.012),(52.72,14,.012),(53.18,12,.010),(53.84,8,.009),(54.30,8,.010)))],C[:3],F),key=None,
            more=[(c+A([.10,-.50,.16]),.07,A([.050,.042,.034])*(1+.6*max(ss(53.6,53.85,T),ss(52.2,52.34,T)*(1-ss(52.65,52.8,T)))),0.),(c+A([-.16,-.30,-.05]),.05,(.010,.009,.012),0.)],gaps=s.gaps(S2,.55))
        return C
class cap2(C3):
    """no bump at all. something sets him down very gently. he looks at his own bottom. one toe: firm. again: straight through. he looks at us"""
    name,a,b='cap2',54.45,55.95
    EAR=(54.45,)
    def setup(s):s.c=s.ground(*S2);s.h=s.w.fr.frame(*S2,Y2,deep=.5);s.fe=A([.31,.12,.0])
    def draw(s,T):
        w,h=s.w,s.h;c,X,U,Z=h['c'],side(h),h['up'],fwd(h)
        fl=keys(T,(54.45,-.090),(54.49,-.105,'out'),(54.63,.070),(54.68,.074),(55.02,.0),(55.255,.0),(55.36,-.60,'out'))
        ft=keys(T,(54.45,-.090),(54.48,-.090),(54.575,.100,'out'),(54.66,.072,'soft'),(54.68,.074),(55.02,.0));st=lambda d=STAND,yaw=0.,**k:on(d,c+U*ft,Y2+yaw,**k)
        l=taps(T,(55.16,55.30));thru=ss(55.27,55.33,T)
        d=keys(T,(54.45,st(CROUCH,squash=.64,open=.0,spike=1.6,smile=-1.,hands=A(_h(.170,.200,.05)))),(54.585,st(open=.0,spike=1.5,smile=-1.,hands=A(_h(.175,.235,.05)),squash=1.05,feet=A(_h(.095,.03,.07))),'out'),(54.66,st(open=.0,spike=1.2,smile=-1.,hands=A(_h(.150,.200,.06)),squash=.90)),(54.72,st(open=.0,spike=1.2,smile=-1.,hands=A(_h(.145,.190,.07)),squash=.92)),(54.80,st(open=.55,spike=1.1,smile=-.6,hands=A(_h(.145,.170,.07)))),(54.92,st(yaw=.0,open=1.,gaze=(0,.05),smile=-.2,hands=A(_h(.150,.120,.06)))),
            (55.02,st(yaw=.80,open=1.,gaze=(.9,-.8),tilt=-.12,lean=.05,smile=-.2,hands=A(_h(.150,.120,.0))),'out'),(55.08,st(yaw=.80,open=1.,gaze=(.9,-.8),tilt=-.12,lean=.05,smile=-.2,hands=A(_h(.150,.120,.0)))),(55.16,st(yaw=.0,gaze=(.3,-.75),hands=A(_h(.160,.120,.045)),lean=-.03,tilt=.08,smile=.1)),(55.27,st(yaw=.0,gaze=(.3,-.75),hands=A(_h(.160,.120,.045)),lean=-.03,tilt=.10,smile=.2)),(55.35,st(yaw=.0,gaze=(.3,-.85),hands=A(_h(.170,.150,.045)),tilt=-.16,smile=-.4,spike=1.3),'out'),(55.44,st(yaw=.0,gaze=(.2,-.75),hands=A(_h(.170,.140,.045)),tilt=-.14,smile=-.4)),
            (55.50,st(yaw=.0,gaze=(0.,.05),hands=A(_h(.165,.130,.045)),tilt=-.13,smile=-.7),'out'),(55.66,st(yaw=.0,gaze=(0.,.05),hands=A(_h(.165,.130,.045)),tilt=-.13,smile=-.7)),(55.80,st(yaw=.10,gaze=(1.,.0),hands=A([(-.155,.120,.045),(.200,.130,.050)]),tilt=-.10,smile=.4)),(55.95,st(yaw=.0,gaze=(.6,.1),hands=A([(-.155,.120,.045),(.170,.165,.080)]),tilt=-.05,smile=1.)))
        if T<54.8:d['open']=.55*ss(54.72,54.80,T)
        if T>55.05:f=A(d['feet'],float).copy();k=ss(55.05,55.12,T);f[1]=mix(f[1],(.095,.004+.062*l-.105*thru,.135-.03*thru),k);d['feet']=f
        P=body(d,T,.4 if T<54.85 else .6,seed=.5);gr=ss(55.74,55.80,T);fp=mix(c+s.fe,P.out(P.hands[1])+A([.01,.10,.02]),gr*ss(55.78,55.92,T))
        E=crushed(w,c,pulse(T,[(54.45,.8)],.75,heal=.5,stay=.1),3)
        k=.010*settle(T,54.45);u=ss(54.8,55.15,T);C=cam(c+mix((.42,.48+k,1.30),(.46,.44,1.10),u),c+mix((.05,.155+k,.02),(.060,.095,.02),u),38,T);F=P.at+A([0,.17,0])
        show(w,T,P,friend=dict(x=S2[0],z=S2[1],yaw=Y2,floor=fl,cubes=.03 if abs(fl)>.02 else 0.,at=(-1.25,-.35),wag=.12*math.sin(T*2.4)+.3*settle(T,54.45),look=c+A([0,.2,.2]) if T>54.7 else None,droop=[.12]*3),things=[plume(w,fp,R=rot(-.25,.10,-.22+.12*gr*math.sin(T*9))@UPR,size=1.25,T=T)],far=[s.cub(T)],
            crush=E,loose=clean([crumbs(T,54.45,c,40,.036,1.2,1.8,.22,.7),crumbs(T,55.30,c+Z*.1,12,.010,.3,.4,.12,.6)]+[crumbs(T,55.16,c+Z*.14+X*.1,5,.008,.25,.35,.02,.5)],C[:3],F),key=.5,gaps=s.gaps(S2,.60))
        return C
# ---------------------------------------------------------------- round three: the feather, close
class feather1(C3):
    """round three, the last thing he has: one soft feather. so carefully! and there it goes. who keeps doing this?"""
    name,a,b='feather1',55.95,58.45
    def setup(s):s.c=s.ground(*S3);s.h=s.w.fr.frame(*S3,Y3,deep=.5)
    def draw(s,T):
        w,h=s.w,s.h;c,X,U,Z=h['c'],side(h),h['up'],fwd(h)
        fl=keys(T,(55.95,-.025),(56.02,-.045,'out'),(56.14,-.030),(56.62,-.030),(56.76,-.75,'out'),(57.36,-.75),(57.50,-.150),(58.08,-.150),(58.22,-.75))
        H1=lambda dp,**k:hold(h,{**HANG,'hands':A([(-.150,.222,.150),(.120,.222,.160)]),**k},dp,to=.050);seat=lambda up=0.,**k:on(SIT,c+U*((fl if T<56.6 else -.03)+.022+up),Y3,**k)
        d=keys(T,(55.95,seat(0.,squash=.80,open=.10,spike=.9,hands=A(_h(.150,.150,.05)))),(56.06,seat(0.,squash=.92,open=.12,spike=.6,hands=A(_h(.130,.080,.08))),'out'),(56.14,seat(0.,squash=.90,open=.16,spike=.55,hands=A(_h(.115,.060,.09)))),(56.20,seat(.050,squash=1.08,open=1.,spike=1.6,hands=A(_h(.170,.190,.04)),smile=-.8,gaze=(0,.1)),'out'),(56.32,seat(.0,squash=.92,spike=1.3,hands=A(_h(.150,.090,.07)),smile=-.6,gaze=(.2,.1))),
            (56.44,seat(.0,spike=1.1,turn=-.75,gaze=(-1.,.05),smile=-.5,hands=A(_h(.140,.070,.07))),'out'),(56.60,seat(.0,spike=1.1,turn=-.75,gaze=(-1.,.05),smile=-.5,hands=A(_h(.140,.070,.07)))),(56.70,seat(.02,spike=1.5,turn=-.2,gaze=(0,-.6),smile=-1.,hands=A(_h(.170,.230,.05)))),(56.88,H1(.245,spike=1.5,smile=-1.,gaze=(0,.2)),'hit'),(56.96,H1(.235,spike=1.4,smile=-1.,gaze=(-.3,.4))),(57.08,H1(.104,spike=1.15,gaze=(-.75,.50)),'out'),(57.17,H1(.106,gaze=(-.95,.15))),(57.32,H1(.108,gaze=(-.85,-.60),tilt=.05)),(57.46,H1(.098,gaze=(-.60,-.95),tilt=.09)),(57.60,H1(.100,gaze=(-.50,-.95),tilt=.07,smile=-.8)),
            (57.68,H1(.090,gaze=(0,.05),smile=-.8),'out'),(57.78,H1(.090,gaze=(0,.05),smile=-.8)),(57.86,H1(.084,gaze=(-1.,.1),turn=-.32,smile=-.5),'out'),(57.95,H1(.084,gaze=(-1.,.1),turn=-.32,smile=-.5)),(58.06,H1(.084,gaze=(1.,.1),turn=.32,smile=-.5),'out'),(58.16,H1(.090,gaze=(1.,.1),turn=.32,smile=-.5)),(58.28,H1(.112,gaze=(0,.05),spike=1.2,smile=-.6)),(58.36,H1(.116,gaze=(0,.05),spike=1.35,smile=-1.)),(58.45,H1(.30,gaze=(0,.4),spike=1.5,smile=-1.),'hit'))
        cl=None
        if T>=56.80:cl=tick(T,SIX(56.94)) if T<58.2 else [ss(58.28,58.34,T),ss(58.30,58.36,T),ss(58.32,58.38,T)]+[ss(58.36,58.42,T)]*3
        P=body(d,T,.5)
        # the feather: under him, thrown up a little, rocks down through the air, slides in
        if T<56.66:fp=c+U*(.030)+Z*.045;R=rot(Y3+1.50,0,.18)
        else:
            fp=c+keys(T,(56.66,U*.030+Z*.045),(56.86,-X*.215+U*.175+Z*.02),(57.02,-X*.250+U*.150),(57.15,-X*.160+U*.150),(57.30,-X*.120+U*.005),(57.48,-X*.115-U*.38),(57.62,-X*.11-U*.75),ease='line');R=rot(Y3+1.50,keys(T,(56.66,0.),(56.86,-.35),(57.02,.20),(57.15,-1.05),(57.26,-1.45)),keys(T,(56.66,.18),(56.86,.95),(57.2,1.25)))
        fe=plume(w,fp,R=R,size=keys(T,(56.66,1.75),(57.1,1.45)),T=T,curl=.62,k=.62) if T<57.64 else None
        bx=keys(T,(55.95,-1.1),(56.34,-1.1),(56.48,1.1),(57.97,1.1),(58.11,-1.15));dr=[.75*ss(t-.02,t+.045,T)*(1-ss(56.36+.04*j,56.52+.04*j,T)) for j,t in enumerate((56.15,56.19,56.23))]
        E=[(c,q[1],.27,*q[3:]) for q in crushed(w,c,pulse(T,[(55.95,1.)],.85,heal=.7),3)]
        k=.010*settle(T,55.95);u=ss(56.8,57.3,T);C=cam(c+mix((-.30,.40+k,1.12),(-.26,.40,.92),u),c+mix((.03,.13+k,0),(.05,.085,0),u),36,T);F=P.at+A([0,.17,0])
        show(w,T,P,claws=cl,friend=dict(x=S3[0],z=S3[1],yaw=Y3,floor=fl,cubes=.03,at=(bx,-1.0),size=1.15,droop=dr,look=P.at+A([0,.2,.2]) if T>56.5 else None,wag=.10*math.sin(T*2.3)+.3*settle(T,56.2)+.30*math.sin(T*26)*(ss(57.96,58.0,T)*(1-ss(58.08,58.2,T)))),things=[fe],
            crush=E,loose=clean([crumbs(T,55.95,c,40,.036,1.2,1.8,.24,.8),crumbs(T,55.95,c,50,.012,1.0,1.6,.20,1.0,seed=3),crumbs(T,56.72,c,14,.014,.3,.4,.16,.7)],C[:3],F),key=.5,gaps=s.gaps(S3,.60))
        return C
class feather2(C3):
    """five pokes, eyes wide open, seen from low down on the other side. a look over one shoulder, a look over the other. firm. it is always behind his back"""
    name,a,b='feather2',58.45,59.95
    N=(59.16,59.30,59.46,59.65,59.81)
    def setup(s):s.c=s.ground(*S3);s.h=s.w.fr.frame(*S3,Y3,deep=.5);s.p=s.ground(S3[0]-.02,S3[1]+.36)
    def draw(s,T):
        w,h=s.w,s.h;c,X,U,Z=h['c'],side(h),h['up'],fwd(h);N=s.N
        fl=keys(T,(58.45,-.135),(58.50,-.155,'out'),(58.62,-.135),(58.66,-.215,'out'),(58.86,-.19),(59.00,0.));inn=lambda d,v,**k:on(d,c+U*v+Z*.02,Y3,**k);ST=lambda **k:on(STAND,s.p,0.,**k)
        W=dict(open=1.,hands=A(_h(.160,.125,.045)),spike=1.15,smile=-.2);yw=keys(T,(59.17,-.10),(59.29,-.98),(59.38,-.95),(59.51,.27),(59.60,.25),(59.73,-.25))
        d=keys(T,(58.45,inn(SIT,-.135,squash=.68,spike=1.45,hands=A(_h(.170,.230,.03)),smile=-1.)),(58.55,inn(FALL,-.035,gaze=(0,.1)),'out'),(58.64,inn(SIT,-.18,squash=.58,spike=1.6,hands=A(_h(.180,.200,.03)),smile=-1.),'hit'),(58.72,inn(UP,-.02,smile=-.5),'out'),(58.94,ST(squash=.74,hands=A(_h(.150,.030,.090)),spike=1.2,lean=.12,smile=.0),'hit'),(59.05,ST(**W,gaze=(.0,.0)),'out'),
            (59.16,ST(**W,gaze=(.10,-.45))),(59.27,ST(**W,gaze=(-.55,.05))),(59.38,ST(**W,gaze=(-.55,.0))),(59.49,ST(**W,gaze=(.55,.05))),(59.60,ST(**W,gaze=(.55,.0))),(59.72,ST(**W,gaze=(-.10,.0))),(59.80,ST(**W,gaze=(-.10,.02))),(59.88,ST(**{**W,'smile':.7},gaze=(-.10,.05))),(59.95,ST(**{**W,'smile':.8,'spike':1.3},gaze=(-.10,.05),lean=.04)))
        if 58.72<T<58.94:d['at']=arc(T,58.72,58.94,c-U*.02+Z*.02,s.p,.075)
        l=taps(T,N);n=sum(t<=T for t in N)
        if T>58.98:d['yaw']=yw;k=ss(58.98,59.06,T)*(1-ss(59.82,59.88,T));f=A(d['feet'],float).copy();f[1]=mix(f[1],(.105,.004+.060*l,.145),k);d['feet']=f;d['tilt']=d['tilt']+.07*k
        P=body(d,T,.5)
        # the three blades: they follow him out of the hole, and keep to the side he is not looking at, ducking behind him on the way
        so=keys(T,(58.92,-.17),(59.12,-.265),(59.19,-.265),(59.31,.350),(59.40,.350),(59.53,-.265),(59.95,-.270));go=ss(58.92,59.12,T);du=max(1-abs(so)/.265,0.)*ss(59.10,59.15,T)
        q=mix(c-X*.19-Z*.22,s.p+A([so,0,-.20+.03*abs(so)/.265+.05*max(so,0)/.35]),go) if T>58.92 else c-X*.19-Z*.22;rs=ss(59.70,59.88,T)
        E=crushed(w,c,pulse(T,[(58.45,.55),(58.64,1.)],.85,heal=.45,stay=.12),3)
        k=.012*settle(T,58.64);u=ss(58.70,59.12,T);C=cam(mix(c+A([-.46,.44+k,1.40]),s.p+A([-.46,.135,.98]),u),mix(c+A([-.02,.10+k,0]),s.p+A([-.01,.145,-.03]),u)+A([0,.06*math.sin(math.pi*min(max((T-58.66)/.40,0),1)),0]),38,T);F=P.at+A([0,.17,0])
        show(w,T,P,friend=dict(x=c[0],z=c[2],yaw=Y3,floor=fl,cubes=.03 if T<59.245 else 0.,only=fl>=-.004,at=((q-c)@X/.18,(q-c)@Z/.18),wag=.10*math.sin(T*2.3)+.30*settle(T,58.45)+.16*math.sin(T*30)*ss(59.80,59.88,T),droop=[.55*du]*3,look=s.p+A([0,.2,.0]) if T>59.0 else None,shake=.8*fall(T,58.64,.12),size=1.30+.20*rs),
            crush=E,loose=clean([crumbs(T,58.45,c,20,.030,.9,1.4,.2,.7),crumbs(T,58.64,c-Z*.05,40,.040,1.4,2.2,.22,.8),crumbs(T,58.64,c,40,.012,1.0,1.6,.20,.9,seed=3)]+[crumbs(T,t,P.out(A([.1,0,.17])),5,.009,.3,.4,.02,.5,seed=j) for j,t in enumerate(N)]*(T>59.1),C[:3],F,.15,.55),key=.55,gaps=s.gaps(s.p[[0,2]],.62))
        return C
# ---------------------------------------------------------------- and then it goes wild
WI=(.98,2.72);RI=.48
class Wild(C3):
    def setup(s):s.c=s.ground(*WI);s.y=topcube(s.w,3,*WI)
    def ring(s,T):
        """where his friend is on its race round him, which way it runs, how fast (0..1)"""
        t=T-59.95;v=2*math.pi/.80;ph=-math.pi/2+(v*t*t/.5 if t<.25 else v*(t-.125));n=A([math.cos(ph),0,math.sin(ph)]);g=A([-math.sin(ph),0,math.cos(ph)]);p=s.c+n*mix(.24,RI,ss(0,.30,t));p[1]=s.w.y(p[0],p[2]);return p,g,n,min(t/.25,1.)
class wild1(Wild):
    """it is so happy with this game that it goes wild, round and round him like a puppy, and the wood jumps up in cubes"""
    name,a,b='wild1',59.95,61.30
    N=(59.95,60.30,60.47,60.65,60.82,60.94,61.15,61.30);FUR,SPOT=1.55,.62        # he is brighter than the ground: his fur takes in more light here, and the patch of sun is narrower, so that the ground round it is darker (a lamp only lights up the ground)
    def draw(s,T):
        s.haze(.8);w,c=s.w,s.c;p,g,n,v=s.ring(T);y=math.atan2(g[0],g[2]);th=math.atan2(n[0],n[2]);i=max(sum(t<=T for t in s.N)-1,0);u=(T-s.N[i])/(s.N[i+1]-s.N[i]) if i<7 else 1.;h=4*u*(1-u)*(.05+.05*(i in(1,5)));sq=1-.24*max(fall(T,t,.05) for t in s.N)
        at=A([c[0],s.y+h,c[2]]);yaw=-.15+.72*math.sin(th-.35)*ss(59.95,60.2,T);d=on(STAND,at,yaw,squash=sq*(1+.4*h),open=1.,spike=1.25+.5*h,smile=keys(T,(59.95,-.6),(60.5,-.3),(60.95,1.)),hands=A(_h(.165,.150+.9*h,.05)),feet=A(_h(.085,-.15*h,.04)),tilt=.10*(-1)**i*math.cos(math.pi*u),lean=.05);P=body(d,T,.4,look=p+A([0,.12,0]))
        E=[*crushed(w,c,keys(T,(59.95,.40),(60.12,1.35,'out')),3)]
        for k in range(6):q=s.ring(max(T-.055*k,59.95))[0];E+=[(q,(.40-.045*k)*v,0.,4,.05,.04)]
        z=pulse(T,[(60.30,.75),(60.94,1.)],1.15,up=.09,stay=.14,heal=.46)
        if z>.1:E+=[(c+A([.15,0,-1.62]),z,0.,5,.10,.05)]
        bh=ss_(.12,-.20,(p-c)[2])*(.22+.45*ss(.70,.92,float(n@A([.61,0,-.79]))))          # behind him it runs through the shade: there its three blades give a little light of their own, as they do by night. they stay as bright as in front
        def pose(*a_,**k_):w.fr.shine=bh;return type(w.fr).pose(w.fr,*a_,**k_)
        def furry(*a_,**k_):v_,f_=type(w.him).pose(w.him,*a_,**k_);v_=v_.copy();m_=v_[:,11]==15;v_[m_,6:9]=np.minimum(v_[m_,6:9]*s.FUR,.8);return v_,f_
        k=.02*settle(T,59.95)+.012*settle(T,60.30)+.015*settle(T,60.94);C=cam(c+mix((-.50,1.02+k,1.52),(-.25,1.26,1.62),ss(59.95,60.5,T)),c+A([.0,.05+k,-.02]),42,T);F=P.at+A([0,.17,0]);L=[]
        for j in range(26):
            t=60.02+.05*j
            if t<=T<t+1.3:
                q,g2,n2,v2=s.ring(t);o=[crumbs(T,t,q-g2*.10,k,.052 if j%3 else .085,.7,2.0,.14,.8,seed=j) for k in(4,7)];n3=len(o[0]);L.append(o[0]);x=o[1][n3:].copy();x[:,3:12]*=1-ss(60.52+.004*j,60.74+.004*j,T)
                if t<60.62:L.append(x)                                    # after that only four where there were seven: one has to find his friend again
        L=[x for x in L if len(x)]
        for x in L:d_=np.hypot((x[:,0]-c[0])/.42,(x[:,2]-c[2]+.10)/.42);x[:,3:12]*=(1-ss(60.45,60.70,T)*(1-ss_(.65,1.25,d_)))[:,None]              # none round him and just behind him
        raw=type(w.fr).cubes
        def lit(h,fl_,u):       # its walls: the first two rows lie in the evening sun, further down it gets dark
            L_=raw(w.fr,h,fl_,u);n=4*max(int(round(.36/u)),2)*max(int(math.ceil(abs(fl_)/u)),1);W_=L_[-n:];rel=W_[:,:3]-h['c'];a=rel@h['x']/h['half'];b=rel@h['z']/h['half'];sd=np.abs(a)>np.abs(b);W_[:,:3]-=np.where(sd,np.sign(a),0)[:,None]*(h['x']/h['half']*.016)+np.where(sd,0,np.sign(b))[:,None]*(h['z']/h['half']*.016)       # a little further in than the round earth behind them
            dp=np.maximum(-rel@h['up'],0);k_=np.exp(-(dp/.095)**2)[:,None];W_[:,12:15]=W_[:,12:15]*(1+2.4*k_);W_[:,15:18]=A([.30,.130,.045])*k_*(.55+.9*DICE[:n,1:2]);fr_=L_[:-n];lo=(fr_[:,:3]-h['c'])@h['up']<fl_*.6;fr_[lo,:3]+=h['up']*.016;return L_
        w.fr.cubes=lit;w.fr.pose=pose;w.him.pose=furry
        show(w,T,P,friend=dict(x=p[0],z=p[2],yaw=y,floor=-.21,cubes=.06,at=(-.35,-.95),size=1.45,fall=-g-n*.55,droop=[.30*v]*3,wag=.18*math.sin(T*31)),crush=E,loose=clean(clean(L,C[:3],F),F+A(list(w.S.sun))*1.3,F,.17),key=.5,gaps=[(WI,0.,s.SPOT,.35,.25),((.9,.6),.55,.6)])
        del w.fr.cubes,w.fr.pose,w.him.pose;return C
class wild2(Wild):
    """he is left on one thin pillar in a ring of nothing. bounce, bounce, bounce, bounce! he did it. arms up, and two more for joy. crack, says the pillar"""
    name,a,b='wild2',61.30,63.15
    N=(61.30,61.46,61.65,61.81,61.957,62.31,62.65);HOP=(.13,.10,.13,.11,.0,.095);H=.54;PW=.15
    def draw(s,T):
        s.haze(.40);w,c=s.w,s.c;N=s.N;i=min(sum(t<=T for t in N)-1,6);u=(T-N[i])/(N[i+1]-N[i]) if i<6 else 0.
        if i==4:u=min(max((T-62.12)/.19,0),1)                      # first he enjoys it. then he hops
        hop=4*u*(1-u)*(.13,.10,.13,.11,.075,.095,0.)[i];hit=max(fall(T,t,.05) for t in N)
        top=keys(T,(61.30,.06),(62.63,.06),(62.69,.015,'out'),(62.89,.015),(63.00,-.030),(63.07,-.030),(63.15,-.15,'hit'));w0=.035*math.exp(-max(T-61.957,0)/.35)+.010+.030*ss(62.62,62.70,T);off=lambda k:(math.sin(T*13-k*.75)*w0*(1+.05*k)+.012*(DICE[k*7+3,0]-.5),math.cos(T*11-k*.6)*w0*.6+.012*(DICE[k*7+3,1]-.5))
        PW=s.PW;K=[];Q=[]
        for k in range(12):a_,b_=off(k);K.append([c[0]+a_,c[1]+top-PW*(k+.5),c[2]+b_]);Q.append((MOSSY*1.9 if k==0 else EARTH*(2.6+1.6*DICE[k*7+3,2]))*(1. if DICE[k*7+3,3]>.2 or k==0 else 1.7))
        K=A(K);pil=grid(K,A([1.,0,0]),A([0,1.,0]),A([0,0,1.]),PW,A(Q)*(.16+.84*np.exp(-np.maximum(c[1]+top-K[:,1]-PW*.5,0)/.45))[:,None]);pil[1:,15:18]=pil[1:,12:15]*A([.85,.42,.24]);a_,b_=off(0)
        at=A([c[0]+a_,c[1]+top+hop+keys(T,(63.02,0.),(63.15,.035)),c[2]+b_]);sg=(-1)**i;FE=_h(.045,.0,.030);wo=math.sin(T*27)*ss(62.64,62.72,T)*(1-ss(62.9,63.0,T))
        al=dict(squash=1.,tilt=sg*(.10*math.cos(math.pi*u)+.22*math.sin(math.pi*u)),hands=A([(-.185,.13+.10*sg*math.sin(math.pi*u),.02),(.185,.13-.10*sg*math.sin(math.pi*u),.02)]),spike=1.35,open=1.,gaze=A([-.3*sg*math.cos(math.pi*u),-.45]),smile=-.8,lean=.04) if T<61.957 else dict(squash=1.,tilt=.10,hands=A(_h(.185,.13,.02)),spike=1.35,open=1.,gaze=A([-.3,-.45]),smile=-.8,lean=.04)
        jo=P_(hands=_h(.165,.265,.03),spike=1.2,smile=1.,gaze=(0,.25),open=1.);q=keys(T,(61.93,P_(**al)),(62.06,jo,'out'),(62.60,jo),(62.70,P_(hands=_h(.200,.170,.02),spike=1.45,smile=-.5,gaze=(0,-.55))),(62.80,P_(hands=_h(.200,.170,.02),spike=1.3,smile=-.5,gaze=(0,-.55))),(62.88,P_(hands=_h(.190,.150,.03),spike=1.2,smile=-.4,gaze=(0,.30))),(62.98,P_(hands=_h(.190,.150,.03),spike=1.2,smile=-.6,gaze=(0,.30))),(63.06,P_(hands=_h(.175,.20,.035),spike=1.4,smile=-1.,gaze=(0,.35))),(63.15,P_(hands=_h(.170,.265,.035),spike=1.5,smile=-1.,gaze=(0,.4),squash=1.06)))
        d=P_(**al) if T<61.90 else q;f=A(FE)+A([[0,-.12*hop,0]]*2)
        if i<4:f=f+A([[0,.06*max(sg,0)*math.sin(math.pi*u),0],[0,.06*max(-sg,0)*math.sin(math.pi*u),0]])
        hs=A(d['hands'],float).copy();hs[0,1]+=.04*wo;hs[1,1]-=.04*wo;d.update(feet=f,hands=hs,squash=d['squash']*(1-.28*hit)*(1+.5*hop),tilt=d['tilt']+.10*wo,at=at,yaw=-.15);P=body(d,T,.4,seed=2.)
        ed=keys(T,(61.30,3.40),(61.94,4.27,'out'))%4.;sd=int(ed);f=(ed-sd)*2-1;at_=((f,-1.09),(1.09,f),(-f,1.09),(-1.09,-f))[sd]
        E=[(c,1.45,0.,4,.13,.04)];z=pulse(T,[(61.30,1.),(61.957,1.1)],2.1,up=.08,stay=.05,heal=.40);E+=[(c,max(z,1.62),.98,5,.25,.05)]
        k=sum(.018*settle(T,t) for t in N);m=ss(61.85,62.95,T);C=cam(c+mix((-.46,1.16+k,1.50),(-.30,.86+k,1.16),m),c+mix((.02,.05+k,-.02),(.0,.10+k-.05*ss(63.03,63.15,T),-.03),m),mix(44,42,m),T);F=P.at+A([0,.17,0])
        wl=getattr(s,'wl',None);hh=w.fr.frame(*WI,0.,s.H,1.45,(0,1,0))
        if wl is None:wl=w.fr.cubes(hh,-1.45,.12);wl[:,12:15]*=(.10+.90*np.exp(-np.maximum(c[1]-wl[:,1],0)/.26))[:,None];s.wl=wl       # its walls, darker and darker going down
        L=[crumbs(T,t,c+A([0,-.3,0]),16,.10,.75,3.1,.50,1.1,seed=(0,1,2,3,4,5,89,195)[j],ground=float(c[1]-1.3)) for j,t in enumerate((*N,62.81))]        # the last two throws are chosen so that no cube flies through his hands or past his face
        L+=[crumbs(T,t,A([c[0],c[1]+.05,c[2]]),10,.03,.5,1.0,.06,.8,seed=j+20,ground=float(c[1]-1.3)) for j,t in enumerate(N)]
        w.fr.cubes=lambda *a_:wl
        show(w,T,P,friend=dict(x=WI[0],z=WI[1],yaw=0.,half=s.H,floor=-1.45,up=(0,1,0),cubes=.12,at=at_,size=1.6,wag=.35*math.sin(T*24)*(1-ss(61.9,62.0,T))+.10*math.sin(T*2.4)+.25*settle(T,62.31),look=P.at+A([0,.15,0]) if T>61.9 else None,droop=[.12]*3,shake=0.),crush=E,loose=[pil]+clean(clean(L,C[:3],F,.15,.62),F+A(list(w.S.sun))*1.3,F,.17),key=(P.at+mix((-.55,.77,1.05),(-.42,.42,.86),ss(61.9,62.2,T)),mix(.5,.80,ss(61.9,62.2,T))),gaps=[(WI,0.,1.1,.35,.25),((.9,.6),.55,.6)])
        del w.fr.cubes;return C
class stairs3(C3):
    """the earth cut open, all in cubes now, like an old game. three stairs"""
    name,a,b='stairs3',63.15,63.95
    N=(63.15,63.45,63.64,63.95);EAR=(63.15,)
    def setup(s):
        w=s.w;s.cut=Cut(w.y,.42,1.02,.0);s.R,s.P=stairs(3,-.54,step=(.24,.24),wide=.36,room=(.60,.48),tall=.48);s.cb=s.cut.cubes(s.R,.12,2.3,(0.,.6));s.pts=[s.cut.at(u,v+.004,-.19) for u,v in s.P];h=w.fr.frame(.42,1.02,0.,.42,.3,(0,1,0));h['c']=s.cut.at(-.30,-.02,-.20);h['z']=s.cut.Z*.205;h['top']=.5;s.lid=h
        # a hill behind the lens: the evening sun only reaches the first stair, further down it is shade (and nothing sunlit lies under y .02, where the painter thinks it is under water)
        x=np.linspace(-3.6,2.4,121);y=.055+.293*2.10+.05*np.sin(x*5.3)*np.sin(x*2.1+1)+.02*np.sin(x*31)*np.sin(x*13);n=len(x);z=s.cut.o[2]+1.70
        v=np.zeros((2*n,12),np.float32);v[:,0]=np.tile(x,2);v[:n,1]=y;v[n:,1]=-4.;v[:,2]=z;v[:,3:6]=(0,0,-1.);v[:,6:9]=(.10,.07,.045);v[:,9]=.95;k=np.arange(n-1);s.hill=(v,np.concatenate([np.stack([k,k+n,k+1],1),np.stack([k+1,k+n,k+n+1],1)]).astype(np.uint32))
    def draw(s,T):
        w,c=s.w,s.cut;p,i,u,h=bumps(T,s.N,s.pts,.09);i=max(i,0)
        ro=-2*math.pi*ss(0,1,u) if i==0 else 0.;d=on(SIT,p,.12,hands=A(_h(.160,.215,.03)),spike=1.35,smile=-.7,open=1.,gaze=(.3,-.2),roll=ro,squash=.90*(1-.24*h),tilt=.18*(-1)**i*(1-u)*(i>0),pitch=-.35*u*(i==2));P=body(d,T,.4,seed=2.)
        k=sum(.020*settle(T,t) for t in s.N[:3]);q=ss(63.15,63.95,T);C=cam(c.at(*mix((-.32,-.04),(.02,.50),q),mix(1.42,1.22,q))+A([0,k,0]),c.at(*mix((-.26,.20),(.10,.60),q),-.1)+A([0,k,0]),46,T);F=P.at+A([0,.15,0])
        show(w,T,P,far=[s.cub(T),s.hill],cut=c,loose=[s.cb]+clean([crumbs(T,t,s.pts[j],16,.045,.7,1.5,.12,.6,seed=j,ground=float(s.pts[j][1])) for j,t in enumerate(s.N[:3])],C[:3],P.at+A([0,.12,0]),.24),more=under(w,c,11.)+[(P.at+A([.05,.32,.45]),.10,A([.055,.050,.045])*(1+6.*ss(63.40,63.75,T)),0)],gaps=s.gaps((.42,1.0),.9))
        pit.holes([c.hole,s.lid]);return C
ALL=[moss1,moss2,cap1,cap2,feather1,feather2,wild1,wild2,stairs3]
BLOW=[(47.95,.06,8),(50.64,.04,6),(54.45,.04,6),(58.64,.05,7),(59.95,.05,7),(61.30,.04,5),(63.15,.04,7),(63.45,.04,7),(63.64,.05,8)]
