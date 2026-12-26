"""Harp and Grime, the whole film.  every cut is on a bar of the song.
   python3 film.py list                        the shots, with their times
   python3 film.py sketch [names]              four quick line drawings of each shot, on one sheet
   python3 film.py still name:second ...       the real picture, at the size of ROUGH or FULL
   python3 film.py go [names]                  draw shots (as many of these at once as there are processors)
   python3 film.py join out.mp4                put them together with the song
   ROUGH=1 draws small and quick, for looking at the story."""
import sys,os,time,math,subprocess
HERE=os.path.dirname(os.path.abspath(__file__));ROUGH=int(os.environ.get('ROUGH','0'));SIZE=(960,540) if ROUGH else tuple(int(v) for v in os.environ.get('FILM_SIZE','1280x720').split('x'));os.environ['LANTERN_SIZE']='%dx%d'%SIZE;sys.path.insert(0,HERE)
import shots as Z;Z.W_,Z.H_=SIZE
from shots import *
from whale_motion import lie,become,Sea,swim
from flow import Flow,Riding,Shift,ramp
import stagehand as SH
W_,H_=SIZE;LIT=(480,270) if ROUGH else (800,450);SPP=1 if ROUGH else 2;THREADS=620 if ROUGH else 1000;OUTD=ROOT+('/out/whale/rough' if ROUGH else '/out/whale/film')
_dr=[None]
def dr():
    if _dr[0] is None:_dr[0]=Drive(SONG,HEARD)
    return _dr[0]
_fl=[None]
def fl():
    if _fl[0] is None:_fl[0]=Flow(dr())
    return _fl[0]
def ride(path,t,t0,d0,speed,amp=1.,up=.9,side=.35,sweep=.42,wings=1.,extra=0.,**k):
    """swim the way the song goes: strokes on the bass, a surge and a glide, the melody in the back.  starts at d0 when it is t0"""
    f=fl();d=d0+speed*(f.D(t)-f.D(t0))+extra;g=min(f.push(t),1.3);k.setdefault('arms',[dict(e=-.10-.10*g,w=.30+sweep*g,w1=.55+.30*g,flap=.85)]*2);k.setdefault('breath',breath_of(t,6.76,16.9));return swim(Riding(path,f,t,d,speed,up,side),d,f.phase(t)+STROKE,amp=amp*f.amp(t),t=t,wings=wings,**k)
def bursts(t,a,b):
    """0..1 between a and b, but in jumps: it moves when the harp and the bass do"""
    if t<=a:return 0.
    if t>=b:return 1.
    B=lambda x:.10*(x-a)+sum(q*(1-math.exp(-max(x-c,0)/.10)) for c,q in [(c,.45*q) for c,_,q in dr().notes if a-.5<c<b]+[(c,1.4*q) for c,q in dr().lows if a-.5<c<b]);return (B(t)-B(a))/(B(b)-B(a))
_sea=[None]
def sea(P):
    if _sea[0] is None:_sea[0]=Sea(lie(),dirty=True,floor=('bed','print'),m=THREADS)
    return _sea[0]
def path_at(p_,d):q,t=p_.at(np.array([float(d)]));return q[0],t[0]
def still(t,a,k=.32):
    """the body's own clock when the drums go: it runs on for a breath, and stops"""
    return a+k*(1-math.exp(-(t-a)/k)) if t>a else t
def hit(t,k=5.):return math.exp(-dr().since_low(t)*k)
def hardness(t):
    """how broken the light is: it shatters with each harp note and melts together again"""
    v=0.
    for a,k,q in dr().notes:
        u=t-a
        if 0<=u<1.4:v=max(v,min(q,1.)*min(u/.07,1)*math.exp(-u*2.6))
    return min(v*1.25,1.)
def shatter(A,h,seed=3,knots=11):
    """the threads of the body, broken into straight hard facets.  h 0..1"""
    if h<=.01:return
    r=np.random.default_rng(seed)
    for i,(X,N,k,al) in enumerate(A.L):
        n=X.shape[1];q=np.unique(np.round(np.linspace(0,n-1,knots if k=='body' else 8)+np.r_[0,r.uniform(-.35,.35,(knots if k=='body' else 8)-2),0]*n/knots).astype(int));g=np.arange(n);j=np.clip(np.searchsorted(q,g,'right')-1,0,len(q)-2);w=((g-q[j])/(q[j+1]-q[j]))[None,:,None]
        sec=(np.floor((A.th[:,n//2]+math.pi)/TAU*11).astype(int)%11) if k=='body' else np.zeros(X.shape[0],int);off=r.uniform(-.30,1.,(11,len(q)))*(.52 if k=='body' else .12);K=X[:,q]+N[:,q]*off[sec][...,None]
        if k=='body':near=np.exp(-((A.sv[q]-EYE_S)/1.1)**2)[None,:,None];K=K*(1-near)+X[:,q]*near
        A.L[i]=(X*(1-h)+(K[:,j]*(1-w)+K[:,j+1]*w)*h,N,k,al)
def run_off(L,P0,t,seed=3,n=1500,spread=3.,amt=.42,g=.42):
    """silt that runs off whatever it lay on.  P0(i): where grain i lets go (n,3), t: seconds since it began"""
    r=np.random.default_rng(seed);n=len(P0);t0=r.uniform(0,spread,n);w=t-t0;m=(w>0)&(w<3.4);X=P0[m]+np.stack([.08*np.sin(np.arange(n)[m]+w[m]*2),.08*np.cos(np.arange(n)[m]*2+w[m]*1.7),-.03-g*(w[m]-(1-np.exp(-w[m]*3))/3)],1);return lit_points(L,X,r,.0034,amt,each=np.sin(math.pi*np.clip(w[m]/3.4,0,1))**.5)
def cloud(L,X,t,seed=4,amt=.3,rise=.5,sky=(.002,.006,.009),size=.0034):
    """a cloud of silt lifted off the bed at places X (n,2), t seconds ago"""
    if t<=0:return np.zeros((0,16),np.float32)
    r=np.random.default_rng(seed);n=len(X);v=np.abs(r.normal(size=n))*rise+.06;k=r.uniform(.7,1.7,n);up=v*1.9/k*(1-np.exp(-k*t))-.03*t*r.uniform(.3,1.6,n);a=r.uniform(0,TAU,n);w=.45*(1-np.exp(-t*.9))+.05*t;Y=np.stack([X[:,0]+w*np.cos(a+up*2.2)-.06*t,X[:,1]+w*np.sin(a+up*1.9),.05+np.maximum(up,0)],1);return lit_points(L,Y[up>0],r,size,amt*min(t/.06,1)*(.3+.7*math.exp(-t*.20)),each=(r.uniform(.05,1.,n)**2*1.7)[up>0],sky=sky)
def shafts(x,cam,depth,B,sig,t):
    """beams of light in the water, like the lamps over a stage.  B: rows of (from, to, how wide at the end, colour, strength).  x: the picture before it is developed"""
    if not B:return x
    H,W=x.shape[:2];h,w=H//4,W//4;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);vx=(2*(xx+.5)/w-1)*cam[12]+cam[16];vy=(1-2*(yy+.5)/h)*cam[12]*H/W+cam[17];D_=vx[...,None]*cam[3:6]+vy[...,None]*cam[6:9]+cam[9:12];D_/=np.linalg.norm(D_,axis=2,keepdims=True);z=cv2.resize(depth,(w,h),interpolation=cv2.INTER_AREA);E=cam[:3];o=np.zeros((h,w,3),np.float32)
    for A,T,r1,c,k in B:
        if k<=.002:continue
        A=np.asarray(A,np.float32);T=np.asarray(T,np.float32);L=float(np.linalg.norm(T-A));a=(T-A)/L;b=(D_@a);m=E-A;d=D_@m;e=float(a@m);q=np.maximum(1-b*b,.0025);s_=np.maximum((b*e-d)/q,0.);u=np.clip((e-b*d)/q,0,L*1.25);s_=np.maximum(((A+u[...,None]*a-E)*D_).sum(2),0.);P=E+D_*s_[...,None]-(A+u[...,None]*a);r=.16+(r1-.16)*u/L;g=np.linalg.norm(P,axis=2)/r;side=(P@unit(np.cross(a,cam[9:12]+[0,.001,.002])).astype(np.float32))/r;st=1+.30*np.sin(side*6.3+t*.7)+.22*np.sin(side*14.1-t*1.1+1)
        i=np.exp(-g**2*1.5)*np.minimum(r/np.sqrt(q),r*4.)/r**1.25*st*np.exp(-s_*sig)*(1-.55*u/L)*np.clip((L*1.2-u)/(L*.35),0,1)*np.clip((z-s_+r)/(2*r),0,1);o+=i[...,None]*(np.asarray(c,np.float32)*k)
    return x+np.maximum(cv2.resize(cv2.GaussianBlur(o,(0,0),1.),(W,H),interpolation=cv2.INTER_CUBIC),0)
def dust(B,t,n=900,seed=21,amt=1.):
    """what drifts through a beam shines in it"""
    Q=[]
    for j,(A,T,r1,c,k) in enumerate(B):
        if k<=.02:continue
        r=np.random.default_rng(seed+j);A=np.asarray(A,float);T=np.asarray(T,float);a=unit(T-A);x=unit(np.cross(a,[.3,1,.2]));y=np.cross(a,x);u=(r.random(n)+.012*t)%1;p_=r.uniform(0,TAU,n)+t*.05;R=(.16+(r1-.16)*u)*np.sqrt(r.random(n))*1.05;X=A+(T-A)*u[:,None]+x*(R*np.cos(p_))[:,None]+y*(R*np.sin(p_))[:,None]+.08*np.sin(t*.5+np.arange(n))[:,None];q=np.zeros((n,16),np.float32);q[:,:3]=q[:,3:6]=X;q[:,6:9]=q[:,9:12]=np.asarray(c)*(np.exp(r.normal(size=n)*.8-.3)*k*7.*amt)[:,None];q[:,12]=.0045*np.exp(r.normal(size=n)*.4);q[:,13]=1;Q.append(q)
    return np.concatenate(Q) if Q else np.zeros((0,16),np.float32)
ICY=(.42,.86,1.25);GOLD=(1.25,.86,.42)
def rig(t,where_,n=5,spread=9.,up=11.,seed=1,k=.5,r1=1.5,z=0.):
    """a row of lamps in the ice that swing to a new place with every bass note, like at a concert"""
    f=fl();i=int(np.searchsorted(f.hits[:,0],t,'right'))-1;u=ss(-.02,.42,t-f.hits[max(i,0),0]);c=np.asarray(where_,float);o=[]
    for j in range(n):
        a=[np.random.default_rng(seed*1000+j*31+q).uniform(-1,1,2) for q in(i-1,i)];w=a[0]*(1-u)+a[1]*u;x=(j-(n-1)/2)/max((n-1)/2,1);A=c+np.array([x*spread,1.5*math.cos(j*2.4),up]);T=c+np.array([x*spread*.35+w[0]*spread*.55,w[1]*3.,z-6.]);o.append((A,T,r1,ICY if j%2==0 else GOLD,k*(.42+.75*hit(t,2.6))))
    return o
NONE=np.zeros((0,16),np.float32)
def hump_(u,a,b):return 0. if u<0 else (1-math.exp(-u/a))*math.exp(-u/b)
# ═════ the body lying down: one long movement, whatever the camera does
def tail_lift(q):
    """up, slowly; then down on the bed with the bass at 0:33; then up again while nobody looks"""
    if q<34:x=float(np.clip((q-32.16)/.92,0,1));return .86*ss(30.45,32.3,q)*(1-.97*x*x*(3-2*x))
    return .03+.97*ss(34.2,36.9,q)
def resting(t,tau=None):
    q=t if tau is None else tau;u=q-13.50;air=(ss(.35,2.35,u)-ss(2.75,4.6,u)*.8);late=.42-.42*math.cos(max(q-18.6,0)*TAU/6.76);air=max(air,0)+late*ss(18.,20.,q);shake=math.exp(-max(u,0)*4.2)*math.sin(max(u,0)*27.)*ss(0,.14,u)
    return lie(air=min(air,1.),shake=shake,tail=tail_lift(q),tail_t=q,fingers=(ss(17.4,20.8,q),ss(18.6,22.5,q)),t=q,eye=resting_eye(q))
def resting_eye(q):return float(np.clip(.30*ss(34.12,34.40,q)*(1-ss(34.62,34.82,q))+(.035+.03*math.sin(q*37)*ss(35.6,36.1,q))*ss(35.5,35.7,q)*(1-ss(36.2,36.25,q))+ss(36.22,36.38,q),0,1))
PEEL=Path([(-40,0,4.6),(-3,0,5.2),(40,0,7)]);SP=np.linspace(0,14.2,420)
def peeling(t):
    """it shudders, heaves its chest out of the silt with the bass at 0:43, and kicks off the bottom at 0:46"""
    u=t-40.57;tau=37.51+u;L=max(u-5.52,0);go_=11.5*(L-.42*(1-math.exp(-L/.42)));B=swim(Riding(PEEL,fl(),t,37.4,3.,.45*ss(3,5,u),.0),37.4+.22*u+go_,fl().phase(t)+STROKE,amp=.10+.42*ss(2.4,4.6,u)+.62*ss(5.0,5.9,u),t=t,breath=.4+.5*ss(2.4,3.2,u));sh=sum(math.exp(-max(u-a,0)*5.)*math.sin(max(u-a,0)*24)*b for a,b in((0,.9),(.33,.7),(.64,1.)))
    q=resting(tau,tau);Q=lie(air=.45+.5*ss(1.6,2.7,u),shake=sh,tail=1.,tail_t=tau,fingers=(1.,1.),t=tau,eye=1.);strain=.17*ss(.2,2.3,u)*(1+.10*math.sin(u*9)*ss(1.,2.3,u));k=np.array([max(strain*max(1-w/6,0),ss(2.46+w*.10,4.15+w*.135,u)) for w in SP]);return become(Q,B,k)
# ═════ one kind of shot for everything under the ice
class Deep_:
    ice=None;floor=None;water={};expo=1.3;fov=60;mbox=((-14,-14,-6),(14,14,9));mn=2600;mamt=.7;body=1.;parts=('body','wing','fluke');glow=4.5;vis=20;power=2.3;rest=.13;hard=0.;wk=.9;shadow=1.;wind=.25
    def __init__(s,name,a,b):s.name=name;s.a=a;s.b=b;s.setup()
    def setup(s):pass
    def grown(s,t):return None
    def clock(s,t):return t
    def lev(s,t):return dr().strings(t,rest=s.rest)
    def extra(s,t,W,cam):return NONE
    def own_k(s,t):g=s.grown(t);return (1+.4*dr().sub(t))*(1 if g is None else g*.8)
    def eye_look(s,t,W,cam):return np.eye(3),(.62,0.)
    def lamps(s,t):return []
    def beams(s,t):return []
    def after(s,x,t):return x
    moon=1.
    def frame(s,t):
        W=sea(None);W.floor=s.floor;W.ice=s.ice;T=s.clock(t);P=s.pose(T);W.A.move(P);W.P=P;W.S=strings(W.A.J);W.hp,W.hR=W.A.heartat;cam=s.cam(t,W.A);cam[13]*=.5;s.now=cam;W.gaze,W.iris=s.eye_look(t,W,cam);W.put();h=s.hard*hardness(T);shatter(W.A,h);d=dr();lv,sh=s.lev(t);sub=d.sub(t);W.lev=np.minimum(lv,1.4);u=d.since_low(t);beat=min(.35*sub+math.exp(-u*5.)*.9,1.2);g=s.grown(t)
        w=dict(SEA,zc=s.ice if s.ice is not None else 30.,zb=0. if s.floor else -90.,time=t*.55);w.update(s.water(t) if callable(s.water) else s.water);W.d.set(**w);k=s.own_k(t);Q=W.light(lv,power=s.power*(1+.35*sub),vis=s.vis,shake=sh,extra=[*(W.own(k=k,beat=beat) if k>.02 else ()),*s.lamps(t)])
        lo,hi=np.array(s.mbox,float);c=cam[:3] if s.mbox is Deep_.mbox else 0.;L=[Q,sparks_on(motes(W.L,[lo+c,hi+c],n=s.mn,amt=s.mamt,t=T*s.wind),d,t),s.extra(t,W,cam)]
        if g is None or g>.003:L.append(W.body(cam,beat=beat,glow=(s.glow(t) if callable(s.glow) else s.glow)*(1 if g is None else float(np.clip((g-.75)/.2,0,1))),amt=(s.body(t) if callable(s.body) else s.body)*(1.25 if ROUGH else .85),pulse=u if u<2 else None,grown=g,parts=s.parts,moon=s.moon))
        BM=s.beams(t)
        if BM:L.append(dust(BM,t))
        if s.wk>0:L.append(wake(s.pose,T*FPS,key=s.name,amt=s.wk+.5*sub))
        x=W.d.shot(cam,W_,H_,SPP,1,threads=np.concatenate(L).astype(np.float32),minpx=.55,seed=int(t*30)+1,lit=None if LIT[0]>=W_ else LIT,raw=True);x=s.after(shafts(x[0],cam,x[1][...,6],BM,w['sig'][1],t),t);e=s.expo(t) if callable(s.expo) else s.expo;return grade(x,e,bl=.12,seed=int(t*30))
class Lying(Deep_):
    floor='bed';wk=0;water=dict(sig=(.085,.052,.036),scat=.013,up=(.40,1.05,1.55),amb_dn=.12,bed=1.6,zc=10.);mbox=((-15,-7,.05),(8,8,5.5));mamt=.45;ice=None
    def pose(s,t):return resting(t)
    def grown(s,t):
        T=[16.9,20.28,23.66,27.04,30.42,32.9,36.9];V=[.0,.05,.26,.54,.74,.97,1.0]
        for a,b,x,y in zip(T,T[1:],V,V[1:]):
            if t<b:return x+(y-x)*bursts(t,a,b)
        return 1.
class Dark(Lying):
    """one note, one string, one glimpse of bone"""
    power=3.6;water=dict(sig=(.040,.025,.018),scat=.012,up=(.26,.70,1.05),amb=(.0005,.0019,.0036),amb_dn=.12,bed=1.0,zc=10.)
    def setup(s):s.q=[(t,(k-18)/19.,q) for t,k,q in dr().notes]
    def expo(s,t):return mix(2.7,1.6,ss(6.,10.8,t))
    def grown(s,t):return 0.
    def own_k(s,t):return 0.
    def lev(s,t):
        S=sea(None).S;lv=np.zeros(47);sh=np.zeros(47);rib=[i for i,(_,_,w) in enumerate(S) if w[0]=='rib'];rib.sort(key=lambda i:-S[i][2][1]);mo=[i for i in range(47) if i not in rib]
        for j,(a,x,q) in enumerate(s.q):
            u=t-a
            if -.01<=u<3.:
                L=mo if (j%4==2) else rib;i=L[int(np.clip(x,0,1)*(len(L)-1))];v=q*min(max(u+.012,0)/.02,1)*math.exp(-u*1.5);lv[i]=max(lv[i],1.5*v);sh[i]=max(sh[i],.08*v)
        return lv,sh
    def cam(s,t,A):
        # straight down through the hole, and then lower and lower round to its tail
        K=lambda *v:ease(t,list(zip((3.2,4.6,6.6,8.8,11.1),v)));e=np.array([K(-3.0,-3.3,-4.9,-9.0,-11.3),K(-1.1,-1.7,-4.6,-6.4,-5.1),K(15.2,13.2,8.6,4.0,1.6)]);return look(e,(K(-3.0,-3.1,-3.6,-4.6,-4.6),K(.3,.3,.2,.1,0),K(.2,.3,.6,1.0,1.15)),K(66,64,60,60,62),roll=K(-7,-5,0,3,2),lens=.010,focus=K(14.,12.5,9.,6.5,6.5))
class Inside(Lying):
    """0:13.  everything goes dark; the bass lands; time almost stops while the silt hangs; then the breath comes in all at once"""
    W=staticmethod(ramp([(11,11),(13.4,13.4),(13.58,13.63),(14.5,13.98),(15.25,14.80),(16.0,15.95),(16.92,17.05)]))
    def setup(s):
        s.D=D_=Z.Drop.__new__(Z.Drop);D_.lit=(560,315) if ROUGH else (960,540);D_.spp=2;D_.dr=dr();D_.W=None;D_.setup();C=Z.Drop;w=s.W
        D_.pose=lambda t:C.pose(D_,w(t));D_.silt=lambda t:C.silt(D_,w(t));D_.weave=lambda t:C.weave(D_,w(t));D_.cam=lambda t,A=None:C.cam(D_,w(t))
    def pose(s,t):return s.D.pose(t)
    def cam(s,t,A):return s.D.cam(t)
    def frame(s,t):s.D.t0=0.;return s.D.frame(t*FPS)
class Hand(Lying):
    """threads find the finger bones, and the hand answers"""
    fov=44;expo=1.5;mamt=.35;mbox=((-15,-7,.05),(8,8,1.7));parts=('wing',);body=.50
    def grown(s,t):return .40+.47*bursts(t,17.0,20.9)
    def own_k(s,t):return .5*ss(17.5,20.5,t)
    def lamps(s,t):return [[-7.4,-4.6,.9,-3.6,-4.3,1.0,*(np.array([.42,.80,1.15])*(1.1+1.3*hit(t,3.))),.01,0,0],[-1.9,-1.9,1.5,-3.6,-1.9,1.7,*(np.array([1.6,1.0,.45])*(1.2+hit(t,3.))),.01,0,0]]
    def cam(s,t,A):k=ss(16.6,20.6,t);return look(np.array([mix(-6.6,-5.9,k),mix(-6.1,-5.6,k),mix(3.5,2.9,k)]),np.array([mix(-3.9,-4.0,k),mix(-2.75,-2.85,k),.15]),mix(50,46,k),roll=mix(9,2,k),lens=.012,focus=4.6)
    def extra(s,t,W,cam):cv,_=W.A.J['arm'][1];r=np.random.default_rng(8);C=cv.C[r.integers(0,len(cv.C),1500)]+r.normal(size=(1500,3))*[.25,.25,.05];return np.concatenate([run_off(W.L,C,t-17.3,amt=.45),cloud(W.L,C[:,:2],t-17.4,amt=.28,rise=.16)])
class Weave(Lying):
    """two bars: the body is strung up, from the ribs outwards"""
    expo=1.35
    def cam(s,t,A):k=(t-20.28)/6.76;k=.5*k+.5*ss(0,1,k);return look((mix(-9.6,3.4,k),mix(-8.0,-9.4,k),mix(1.3,2.7,k)),(mix(-5.6,-1.4,k),0,1.25),mix(58,64,k),roll=mix(2,-2,k),lens=.010,focus=8.5)
class Mouth(Lying):
    """the harp in its mouth"""
    rest=.20;expo=1.4;power=2.6;body=.62
    def cam(s,t,A):k=ss(26.6,30.8,t);return look((mix(6.9,5.3,k),mix(-3.6,-2.5,k),mix(.75,.95,k)),(mix(2.6,2.2,k),-.1,.75),mix(56,60,k),roll=-2,lens=.014,focus=4.)
class Tail(Lying):
    """the tail remembers how"""
    expo=1.35
    def grown(s,t):return .78+.21*bursts(t,30.5,32.6)
    def cam(s,t,A):k=ss(30.2,32.5,t);k2=ss(32.5,33.05,t);j=.10*hump_(t-33.03,.02,.22);return look((mix(-18.6,-18.9,k),mix(-7.6,-8.2,k),mix(1.0,.75,k)),(mix(-11.5,-11.2,k),-1.5+j*math.sin(t*70),mix(.8,3.35,k)-2.0*k2+j*math.cos(t*61)),mix(60,80,k)-13*k2,roll=mix(3,-2,k),lens=.008,focus=8.)
    def extra(s,t,W,cam):
        A=W.A;r=np.random.default_rng(6);F=[X for X,_,k,_ in A.L if k=='fluke'][0];B=A.L[0][0];q=r.integers(0,2600,2600);P0=np.concatenate([F.reshape(-1,3)[r.integers(0,F.shape[0]*F.shape[1],1700)],B[r.integers(0,len(B),900),-r.integers(1,60,900)]]);C=np.stack([r.normal(size=2600)*2.0-12.3,r.normal(size=2600)*1.9-2.2],1);return np.concatenate([run_off(W.L,P0,t-31.1,amt=1.,g=.8),cloud(W.L,C,t-31.2,amt=.45,rise=.35),cloud(W.L,np.concatenate([C*[1,1.5]+[0,1.1]]*3)+r.normal(size=(7800,2))*.7,(t-33.03)*1.5,amt=2.6,rise=1.5,seed=9,sky=(.05,.10,.13),size=.009)])
class Eye(Lying):
    """it looks at us"""
    rest=.24;expo=1.45;glow=4.5
    def eye_look(s,t,W,cam):
        k=ss(36.24,36.40,t);a=mix(-.30,.05,k)+.02*math.sin(t*1.3);b=mix(-.18,.02,k);return rot('z',math.degrees(a))@rot('y',math.degrees(b)),(mix(.66,.30,ss(36.26,36.60,t)),0.)
    def cam(s,t,A):
        p_,F=A.eyeframe(1);k=ss(33.6,36.4,t);s.p0=getattr(s,'p0',p_);q=.75*s.p0+.25*p_;e=q+np.array([mix(.62,.34,k),mix(-1.55,-1.16,k),mix(.30,.21,k)]);a=q+np.array([mix(.10,.02,k),0,.02]);fov=38.
        # once it is open: closer, closer, and through
        if t>=36.42-1e-4:a=p_+F[:,0]*.085+np.array([0,0,.002]);fov=23. if t<36.67-1e-4 else 11.5 if t<36.97 else 11.5*math.exp(-(t-36.97)*11.)
        return look(e,a,fov,roll=-3,lens=.012 if t<36.42 else .004,focus=np.linalg.norm(p_+F[:,0]*.085-e))
class Pov(Lying):
    """what it sees when it looks out for the first time: its own hand, and a boat"""
    expo=2.5;parts=('wing',);wk=0;mamt=.3;off=34.14-160.
    def clock(s,t):return t+s.off
    def lev(s,t):return dr().strings(t+s.off,rest=.35)
    def grown(s,t):return 1.
    def own_k(s,t):return .5
    def lamps(s,t):return [[1.2,2.6,2.4,.0,3.0,2.6,.30,.60,.85,.01,0,0],[-1.4,4.4,1.5,-.2,4.1,1.7,.9,.62,.30,.01,0,0],[-.4,7.4,1.8,1.8,7.6,1.8,.20,.44,.62,.01,0,0]]
    def cam(s,t,A):u=t-160;return look((1.55+.02*math.sin(t*9),2.35,.80+.015*math.sin(t*13)),(mix(.1,.7,ss(0,.6,u)),6.1,mix(.35,.55,ss(0,.6,u))),76,roll=mix(-9,-4,ss(0,.6,u)),lens=mix(.09,.018,ss(.05,.5,u)),focus=mix(1.2,4.,ss(.05,.5,u)))
class Other(Eye):
    """the last picture: not this whale's eye"""
    expo=1.15;rest=.30;glow=3.
    def clock(s,t):return 36.
    def lev(s,t):return np.full(47,.5),np.zeros(47)
    def pose(s,t):return lie(air=.5,tail=.03,t=36.)
    def grown(s,t):return 1.
    def own_k(s,t):return .8
    def eye_look(s,t,W,cam):u=t-170;W.A.open=ss(.02,.30,u);return rot('z',mix(-14,3,ss(.12,.34,u))),(mix(.7,.26,ss(.2,.5,u)),0.)
    def cam(s,t,A):p_,F=A.eyeframe(1);u=t-170;return look(p_+np.array([.42,-1.30,.24]),p_+np.array([.02,0,.01]),mix(33,29,u/.6),roll=2,lens=.012,focus=1.36)
class Still(Deep_):
    """the drums are gone and everything hangs.  each time we are further away"""
    wk=1.1;wind=0.
    def clock(s,t):return still(t,s.a)
class Still1(Lying):
    expo=1.35;water=dict(Lying.water,sig=(.045,.028,.020),scat=.010)
    def clock(s,t):return still(t,s.a)
    def pose(s,t):return resting(t)
    def grown(s,t):return 1.
    def cam(s,t,A):k=(t-s.a)/3.38;return look((mix(1.9,2.1,k),mix(8.55,8.9,k),mix(1.02,1.0,k)+.012*math.sin(t*1.7)),(mix(-2.9,-2.7,k),0.,mix(1.75,1.8,k)),84,roll=1.5,lens=.012,focus=9.)
    def lamps(s,t):return [[-6.,1.8,5.2,0.,1.6,4.6,.9,1.5,2.0,.01,0,0]]
    def beams(s,t):return [((-2.5,-1.,13.),(-4.2,0.,-.5),3.4,ICY,.62*ss(37.3,38.3,t))]
    def extra(s,t,W,cam):r=np.random.default_rng(6);C=np.stack([r.normal(size=3000)*2.6-11.5,r.normal(size=3000)*2.0-1.8],1);return cloud(W.L,C,5.6+.25*(s.clock(t)-s.a),amt=.6,rise=.75)
class Rise(Lying):
    """two bars: it peels itself off the bottom, head first"""
    wk=.5;expo=1.3;water=dict(Lying.water,sig=(.055,.034,.024),scat=.011)
    def pose(s,t):return peeling(t)
    def grown(s,t):return 1.
    def cam(s,t,A):k=ss(40.4,46.4,t);k2=ss(46.2,47.2,t);q=on_body(A,1.5);j=.05*(hump_(t-43.13,.03,.25)+1.6*hump_(t-46.27,.03,.30));return look((mix(6.0,9.6,k),mix(-9.2,-7.4,k),mix(1.1,.7,k)),np.array([mix(-2.6,-1.0,k),0,mix(1.6,3.6,k)])*(1-k2)+q*k2+np.array([0,j*math.sin(t*66),j*math.cos(t*59)]),mix(62,70,k)+8*k2,roll=mix(3,-4,k)-8*k2,lens=.007,focus=10.)
    def extra(s,t,W,cam):
        u=t-41.2;r=np.random.default_rng(12);B=W.A.L[0][0];n=3400;i=r.integers(0,len(B),n);j=r.integers(0,B.shape[1],n);X=B[i,j];C=np.stack([r.uniform(-12,4.5,n),r.normal(size=n)*1.3],1);return np.concatenate([run_off(W.L,X,u,spread=5.,amt=.9,g=.85),cloud(W.L,C,u,amt=.45,rise=.40),cloud(W.L,C*[.7,1.3]+[1.,0],t-43.13,amt=1.8,rise=1.0,seed=5,sky=(.05,.10,.13),size=.009),cloud(W.L,np.concatenate([C,C*[1,1.7]])*[.8,1]+[-3.,0],(t-46.27)*1.3,amt=3.0,rise=1.7,seed=6,sky=(.05,.10,.13),size=.009)])
class Print(Deep_):
    """what it leaves behind: the place where it lay, and the boat it lay beside"""
    floor='print';expo=1.45;water=dict(Lying.water,bed=2.2,up=(.55,1.4,2.0));mbox=((-15,-9,.05),(12,12,8));rest=.2
    def setup(s):s.path=Path([(-30,-1.2,5.6),(-6,-.6,5.7),(8,.8,6.6),(34,5,10)])
    def pose(s,t):return ride(s.path,t,47.32,26.5,3.9,amp=1.1,up=.5,extra=4.2*(1-math.exp(-(t-47.32)/.7)),roll=4,seed=2)
    def cam(s,t,A):k=ss(48.5,50.9,t);return look((mix(5.2,4.6,k),mix(10.4,9.9,k),mix(3.3,2.1,k)),(mix(-2.6,4.2,k),mix(1.4,.4,k),mix(-.2,3.9,k)),64,roll=2,lens=.006,focus=8.)
    def extra(s,t,W,cam):r=np.random.default_rng(12);C=np.stack([r.uniform(-12,4.5,3400),r.normal(size=3400)*1.5],1);return cloud(W.L,C,6.+t-47.32,amt=.55,rise=.45)
    def lamps(s,t):
        # the shape it leaves in the silt still remembers the light
        k=math.exp(-(t-47.32)*.42)*(.8+.5*hit(t,3.));S=np.array(REST['spine'],float);o=[]
        for a,b in zip(S[:-1:2],S[2::2]):o.append([a[0],a[1],.30,b[0],b[1],.30,*(np.array([.30,.66,1.])*1.9*k),.01,0,0])
        for q,g in((0,1),(1,-1)):A=np.array(REST['arm'][q],float)*[1,g,1]+[-1.5,1.36*g,.4];o.append([*A[1][:2],.30,*A[-1][:2],.22,*(np.array([.30,.66,1.])*1.3*k),.01,0,0])
        return o+[[3.4,.2,.35,.4,0,.35,*(np.array([1.,.55,.22])*1.5*k),.01,0,0],[2.6,8.2,2.6,.4,8.4,2.6,.16,.32,.42,.01,0,0]]
class Beneath(Deep_):
    """under it as it goes over, looking up through the strings"""
    ice=11.;expo=1.5;rest=.22;water=dict(SEA,up=(.7,1.8,2.5));power=2.8
    def setup(s):s.path=Path([(-40,-2,-1.4),(0,0,0),(40,3,3)])
    def pose(s,t):return ride(s.path,t,50.7,33.4,4.1,amp=1.0,up=.7,roll=14*math.sin((t-50.7)*1.1),seed=3)
    def cam(s,t,A):k=(t-50.7)/3.38;q=on_body(A,mix(1.0,4.2,k));return look((mix(3.6,4.6,k),mix(-3.4,-3.0,k),mix(-7.0,-6.6,k)),q,mix(66,72,k),roll=mix(-8,6,k),lens=.008,focus=6.)
class Ride(Deep_):
    """beside its shoulder, looking back along it"""
    ice=9.;expo=1.3
    def setup(s):s.path=Path([(-50,-6,-4),(-20,-3,-2.6),(5,0,-1),(30,1,1.2),(60,-6,2)])
    def d(s,t):return 46+3.9*(t-54.08)
    def pose(s,t):return ride(s.path,t,54.08,45.6,4.1,amp=1.05,up=.7,roll=12*math.sin((t-54)*1.0+.4),eye=blink(t,(55.3,)),seed=4)
    def cam(s,t,A):k=(t-54.08)/3.38;p_,T=path_at(s.path,s.d(t));Y=unit(np.cross([0,0,1.],T));e=p_+T*mix(4.4,2.2,k)-Y*mix(4.6,5.0,k)+np.array([0,0,mix(1.5,2.2,k)+.10*math.sin(t*1.1)]);return look(e,p_-T*mix(3.2,7.0,k)+Y*.3+np.array([0,0,-.2]),70,roll=4*math.sin(t*.7),lens=.010,focus=5.)
class Flukes(Deep_):
    """the tail goes by, and leaves its shape in the water"""
    ice=9.;expo=1.3;wk=.38
    def setup(s):s.path=Path([(-50,0,-2),(0,0,0),(18,1.5,1.2),(50,9,5)])
    def pose(s,t):return ride(s.path,t,57.46,58.3,4.5,amp=1.2,roll=-12*ss(58,60.8,t),seed=5)
    def cam(s,t,A):k=(t-57.46)/3.38;q=on_body(A,12.6);p_,T=path_at(s.path,58.5+4.1*(t-57.46)-12.6);aim=.35*q+.65*p_+T*3.;e=np.array([mix(-9.2,-3.0,k),mix(-3.2,-2.2,k),mix(1.9,1.5,k)]);return look(e,aim,mix(66,58,k),roll=mix(5,-3,k),lens=.004,focus=np.linalg.norm(aim-e))
def helix(R,z0,z1,turns,a0=0.,n=26,sg=1):a=np.linspace(0,1,n);return Path([(R*math.cos(a0+sg*q*turns*TAU),R*math.sin(a0+sg*q*turns*TAU),mix(z0,z1,q)) for q in a])
class Spiral(Deep_):
    """up, round and round, toward the ice"""
    ice=16.;expo=1.6;water=dict(SEA,sig=(.040,.026,.019),scat=.0085,up=(.8,2.0,2.8));mbox=((-14,-14,-12),(14,14,15))
    def setup(s):s.path=helix(7.5,-9,13,1.45,a0=2.2)
    def pose(s,t):return ride(s.path,t,60.83,28.6,5.6,amp=1.0,up=.3,roll=28,seed=6)
    def cam(s,t,A):k=(t-60.83)/3.38;q=on_body(A,3.);return look((mix(2.2,-1.2,k),mix(-1.5,-3.0,k),mix(-13.5,-12.5,k)),np.array([0,0,2.])*.35+q*.65,mix(64,70,k),roll=mix(-10,14,k),lens=.006,focus=16.)
class Still2(Still):
    def beams(s,t):q=getattr(s,'q',np.zeros(3));return [((q[0]+2.5,q[1]+1.5,s.ice-.1),(q[0]-.5,q[1],q[2]-7.),5.2,ICY,1.15*ss(s.a+.02,s.a+.35,t))]
    ice=16.;expo=1.9;moon=1.5;water=dict(SEA,sig=(.024,.016,.012),scat=.0065,up=(.20,.55,.80));mbox=((-16,-26,-12),(16,14,15));mn=3600
    def setup(s):s.path=helix(7.5,-9,13,1.45,a0=2.2)
    def pose(s,t):return ride(s.path,t,60.83,28.6,5.6,amp=1.0,up=.3,roll=28,seed=6)
    def cam(s,t,A):k=(t-s.a)/3.38;s.q=getattr(s,'q',on_body(A,4.5));return look(s.q+np.array([mix(4,5.5,k),mix(-24,-27,k),mix(-9,-10.5,k)]),s.q+np.array([0,0,1.]),56,roll=2,lens=.004,focus=26.)
class Heart(Deep_):
    """1:07.  dark.  then the first beat, and the light of it runs out through the whole body"""
    ice=10.;expo=1.2;rest=.24;wk=0;water=dict(SEA,sig=(.10,.06,.042),scat=.014)
    def setup(s):s.path=Path([(-40,-4,-3),(0,0,0),(40,3,2)])
    def body(s,t):return .95*ss(.02,1.1,t-67.60)
    def glow(s,t):return 3.6+4.2*hump_(t-67.60,.03,.42)+3.5*hump_(t-67.93,.02,.30)+4.*hump_(t-69.92,.02,.42)+3.*hump_(t-70.24,.02,.30)
    def own_k(s,t):return (1+.4*dr().sub(t))*ss(.1,1.3,t-67.6)
    def lamps(s,t):
        k=2.8*hump_(t-67.60,.03,.36)+2.*hump_(t-67.93,.02,.26)+2.6*hump_(t-69.92,.02,.38);h,R=s.hp;return [[*(h+R@np.array([.1,0,.5])),*(h-R@np.array([0,0,.5])),*(np.array([1.7,.62,.24])*k),.01,0,0]] if k>.01 else []
    def lev(s,t):
        lv,sh=dr().strings(t,rest=s.rest);S=sea(None).S;h=s.hp[0];d=np.array([np.linalg.norm((a+b)/2-h) for a,b,_ in S]);u=t-67.60;w=u-d/9.;return lv*np.clip(w/.12,0,1)+1.3*np.exp(-np.maximum(w,0)*3.2)*(w>0),sh+.09*np.exp(-np.maximum(w,0)*3)*(w>0)
    def pose(s,t):
        P=ride(s.path,t,67.6,41,3.6,amp=1.,up=.4,roll=4,seed=7);p_,R=P['curve'].at(AT[NC+4]);s.hp=(p_+R@np.array([.05,0,-1.42]),R);return P
    def cam(s,t,A):
        h,R=A.heartat;a=1-math.exp(-max(t-67.62,0)*2.6);b=1-math.exp(-max(t-69.93,0)*3.4);D_=1.55+.95*a+5.6*b;v=unit(np.array([mix(.93,.50,b),mix(-.34,-.86,b),mix(.10,-.02,b)]));j=.035*(hit(t,7.)>.02)*hit(t,7.);s.hp=(h,R);return look(h+R@(v*D_)+R@np.array([0,0,.10+.35*b]),h+R@np.array([mix(-.1,-.7,b),0,mix(.02,.35,b)])+np.array([0,j*math.cos(t*47),j*math.sin(t*60)]),mix(56,62,b),roll=mix(6,-3,ss(67.6,71,t)),lens=.014,focus=D_,near=D_*mix(.62,.52,b))
class Swim_(Deep_):
    """past us, close, and with weight: it surges on every bass note"""
    off=3.39
    def setup(s):
        s.D=D_=Z.Swim.__new__(Z.Swim);D_.lit=(480,270) if ROUGH else LIT;D_.spp=2;D_.dr=Shift(dr(),s.off);D_.W=None;D_.setup();path=D_.path
        D_.pose=lambda t:ride(path,t+s.off,70.99,33.2,3.95,amp=1.15,up=.75,roll=math.degrees(.16*math.sin(.42*(t-67.6)+.3))+7*(-.5+1.1*ss(66,74,t)),eye=blink(t,(69.55,)),seed=2)
    def pose(s,t):return s.D.pose(t-s.off)
    def cam(s,t,A):return s.D.cam(t-s.off,A)
    def frame(s,t):s.D.t0=0.;return s.D.frame((t-s.off)*FPS)
class Still3(Still):
    moon=1.6
    def beams(s,t):q=getattr(s,'q',np.zeros(3));return [((q[0]+-1.5,q[1]+.5,s.ice-.1),(q[0]-.5,q[1],q[2]-7.),5.6,ICY,1.1*ss(s.a+.02,s.a+.35,t))]
    ice=12.;expo=2.0;water=dict(SEA,sig=(.019,.012,.0092),scat=.0052,up=(.12,.34,.50));mbox=((-20,-24,-26),(20,24,11));mn=4200
    def setup(s):s.path=Path([(-40,-6,-2),(0,0,1.5),(40,9,3)])
    def pose(s,t):return ride(s.path,t,77.74,46,4.,amp=1.3,roll=16,seed=8)
    def cam(s,t,A):k=(t-s.a)/3.38;s.q=getattr(s,'q',on_body(A,4.5));return look(s.q+np.array([mix(10,11,k),mix(-20,-22,k),mix(-29,-33,k)]),s.q+np.array([0,0,1.]),56,roll=-6,lens=.004,focus=38.)
class Roll(Deep_):
    """it rolls right over under the ice, and the harp breaks its light into pieces"""
    def beams(s,t):p_,_=path_at(s.path,s.d(t));return rig(t,p_+[-3,6.,0],n=5,spread=12.,up=5.3,seed=3,k=.40,r1=1.8)
    ice=5.2;expo=1.3;hard=1.;body=1.15;water=dict(SEA,up=(.7,1.8,2.5))
    def setup(s):s.path=Path([(-50,4,-1.5),(-10,1,0),(12,0,.6),(50,-6,0)])
    def d(s,t):return 49+4.4*(t-81.12)
    def pose(s,t):x=(t-81.12)/3.38;a=lambda c:ss(c-.10,c+1.30,t);return ride(s.path,t,81.12,48.6,4.7,amp=1.,up=.5,roll=180*a(81.13)+180*a(83.03),breath=.5,seed=9,arms=[dict(e=.05+.28*math.sin(x*TAU)**2,e1=.30,w=.15+.25*fl().push(t),w1=.35,flap=.7)]*2)
    def cam(s,t,A):k=(t-81.12)/3.38;p_,T=path_at(s.path,s.d(t));return look(p_+np.array([mix(5.5,-1.0,k),mix(-11.,-12.5,k),mix(-3.0,-1.6,k)]),p_+np.array([mix(-1.,-5.0,k),0,.2]),62,roll=mix(-5,5,k),lens=.007,focus=12.)
class Eye2(Deep_):
    """close: the pieces go by in its eye"""
    ice=8.;expo=1.35;hard=1.;rest=.26;wk=0;body=1.1
    def setup(s):s.path=Path([(-50,2,-1),(0,0,0),(50,-2,1.5)])
    def pose(s,t):return ride(s.path,t,84.5,50,3.6,amp=.7,up=.6,roll=5,eye=blink(t,(85.35,)),seed=10)
    def eye_look(s,t,W,cam):k=ss(86.45,86.8,t);return rot('z',mix(16,-3,k)+1.5*math.sin(t*1.7))@rot('y',mix(4,-2,k)),(mix(.60,.34,hit(t,2.2)),0.)
    def cam(s,t,A):p_,F=A.eyeframe(1);k=(t-84.5)/3.38;f=A.eyeR;e=p_+f@np.array([mix(.75,.25,k),mix(-1.7,-1.25,k),mix(.35,.12,k)]);return look(e,p_+f@np.array([.05,.05,.02]),42,roll=mix(5,-3,k),lens=.012,focus=np.linalg.norm(e-p_))
class Still4(Still):
    moon=1.8
    def beams(s,t):q=getattr(s,'q',np.zeros(3));return [((q[0]+3.,q[1]+.5,s.ice-.1),(q[0]-.5,q[1],q[2]-7.),6.4,ICY,1.5*ss(s.a+.02,s.a+.35,t))]
    ice=14.;expo=2.7;water=dict(SEA,sig=(.0150,.0095,.0072),scat=.0040,up=(.10,.28,.40));mbox=((-34,-60,-30),(34,10,13));mn=6000;mamt=1.1
    def setup(s):s.path=Path([(-40,-6,-6),(0,0,-3),(30,2,2),(60,4,9)])
    def pose(s,t):return ride(s.path,t,91.26,50,4.,amp=1.3,roll=-10,seed=11)
    def cam(s,t,A):k=(t-s.a)/3.38;s.q=getattr(s,'q',on_body(A,4.5));return look(s.q+np.array([mix(-16,-18,k),mix(-60,-67,k),mix(-16,-19,k)]),s.q+np.array([2.,0,3.]),50,roll=1.5,lens=.002,focus=62.)
class Dive(Deep_):
    """out of the dark, straight at us, with the harp in its mouth"""
    ice=9.;hard=.6;rest=.30;power=3.;water=dict(SEA,sig=(.05,.031,.022),scat=.010)
    def expo(s,t):return 1.35-.62*ss(97.15,97.75,t)
    def setup(s):s.path=Path([(-60,-7,-9),(-28,-3,-6),(-6,-.4,-1.6),(8,.3,.8),(34,-1,2)])
    def pose(s,t):u=t-94.64;return ride(s.path,t,94.64,40.4,8.3,amp=1.0,up=.4,roll=mix(-34,4,ss(0,2.4,u)),breath=.7*ss(.5,2.6,u),gape=mix(3.,27.,ss(.6,2.1,u)),eye=1.,seed=12)
    def cam(s,t,A):
        k=(t-94.64)/3.38;m=ss(.45,.80,k);h=on_body(A,-2.6);e=np.array([9.5,mix(-2.9,.0,ss(.1,.75,k))*(1-m)+m*h[1],mix(-2.0,.0,ss(.1,.75,k))*(1-m)+m*(h[2]-.55)]);a=np.array([mix(-10,-3,k),mix(-.6,0,k),mix(-1.9,.2,k)]);b=e+np.array([-6,.15*math.sin(t*3),.25]);return look(e,a*(1-m)+b*m,mix(50,92,ss(.25,.85,k)),roll=mix(-8,10,k),lens=.004,focus=5.)
class Loop(Deep_):
    """over backwards, a whole circle in a bar and a half"""
    def beams(s,t):return rig(t,(0,5.,4.),n=6,spread=17.,up=13.,seed=2,k=.62,r1=2.3,z=-9.)
    ice=17.;expo=1.5;hard=1.;body=1.1;wk=1.6;water=dict(SEA,sig=(.030,.019,.014),scat=.007,up=(.35,.9,1.3));mbox=((-16,-20,-12),(16,12,15))
    def setup(s):a=np.linspace(-.55,1.35,40)*TAU;s.path=Path([(7.2*math.sin(q),0+1.2*q/TAU,-7.2*math.cos(q)+1.) for q in a])
    def pose(s,t):
        d=16.2+8.6*(fl().D(t)-fl().D(98.02));g=np.linspace(0,14.2,420);_,T=s.path.at(d-g);return swim(s.path,d,fl().phase(t)+STROKE,amp=.85*fl().amp(t),roll=0,t=t,breath=.5,seed=13,up=np.cross(T,np.array([0,1.,0])),bend=.10)
    def cam(s,t,A):k=(t-98.02)/3.38;q=on_body(A,3.5);return look((mix(6,-5,k),mix(-25.,-23,k),mix(-5,2.5,k)),np.array([0,0,1.2])*.50+q*.50,64,roll=mix(-8,8,k),lens=.005,focus=19.)
class Circle(Deep_):
    """two bars: it swims all the way round us, playing"""
    def beams(s,t):
        p_,_=path_at(s.path,s.d(t)-2);a=math.atan2(p_[1],p_[0]);return rig(t,(17*math.cos(a),17*math.sin(a),0.),n=5,spread=9.,up=8.5,seed=4,k=.42,r1=1.8)
    ice=9.;expo=1.3;hard=1.;rest=.22;body=1.05;wk=1.2
    def setup(s):s.path=helix(9.2,-1.6,1.8,1.6,a0=-2.6,n=44)
    def d(s,t):return 24+5.0*(t-101.39)
    def pose(s,t):return ride(s.path,t,101.39,23.6,5.5,amp=1.05,up=.7,roll=30+10*math.sin(t*1.1),eye=blink(t,(103.0,105.9)),gape=8+3*math.sin(t*.9),seed=14)
    def cam(s,t,A):p_,T=path_at(s.path,s.d(t)-mix(-1.5,5.5,ss(101.6,107.9,t)));e=np.array([.5*math.sin(t*.5),.5*math.cos(t*.6),-1.3+.15*math.sin(t*.9)]);return look(e,p_+np.array([0,0,.2]),mix(70,76,ss(103,107,t)),roll=5*math.sin(t*.6),lens=.008,focus=9.)
class Down(Deep_):
    """it turns its back on the ice and goes down to take a run at it"""
    ice=2.6;expo=1.7;wk=1.8;water=dict(SEA,sig=(.040,.026,.019),scat=.0085,up=(.7,1.8,2.5));mbox=((-10,-10,-30),(10,10,2.3))
    def setup(s):s.path=Path([(-22,3,-2),(-9,1.6,-1.2),(-1,.6,-2.6),(3.6,0,-9),(4.2,-.4,-20),(3.4,-.6,-48)])
    def pose(s,t):
        d=12.2+5.6*(fl().D(t)-fl().D(114.91))+1.0*max(t-115.9,0)**2;g=np.linspace(0,14.2,420);_,T=s.path.at(d-g);return swim(s.path,d,fl().phase(t)+STROKE,amp=1.2*fl().amp(t),roll=0,t=t,breath=.6,seed=15,up=unit(np.cross(T,np.array([.1,1.,.05]))))
    def cam(s,t,A):k=(t-114.91)/3.38;q=on_body(A,mix(2,5.5,k));return look((mix(-3.0,-3.4,k),mix(-12.4,-9.6,k),mix(.2,1.3,k)),q,mix(64,62,k),roll=mix(4,-10,k),lens=.007,focus=np.linalg.norm(q-np.array([-3,-8.5,.8])))
class Under_(Deep_):
    """1:58.  still, for the fifth time; then it goes"""
    def setup(s):
        s.D=Z.Under.__new__(Z.Under);s.D.lit=(480,270) if ROUGH else LIT;s.D.spp=2;s.D.dr=dr();s.D.W=None;s.D.setup();s.D.cam=s.wide
    def wide(s,t,A=None):c=Z.Under.cam(s.D,t);c[12]*=1.27;return c      # further back, so the whole tail fits between the bars
    def pose(s,t):return s.D.pose(t)
    def cam(s,t,A):return s.D.cam(t)
    def frame(s,t):s.D.t0=0.;return s.D.frame(round(t*FPS))
# ═════ above the ice: the whale inside the places from the other films
class Above:
    place='K';S=1.25;O=np.array([0.,41.,-1.2]);name='';k=1.;tint=(.62,.92,1.16);mirror=False;gain=.150;snow=None;wk=1.;deepk=.95
    def __init__(s,name,a,b):s.name=name;s.a=a;s.b=b;s.setup();s.F=None
    def setup(s):pass
    def clock(s,t):return t
    def pose(s,t):return None
    def beams(s,t):return []
    def light(s,f,sc,t):pass
    def view(s,t):return (0,0,.96)
    def grown(s,t):return None
    def threads(s,t,W,cam):return NONE
    def glow(s,t):
        """light under the ice: (x, y, how wide, how strong, colour) in the metres of the place"""
        return []
    def film(s):
        if s.F is None:
            F=s.F=SH.Film([dict(t=900.,w='sky',kind='pip',u=0,v=.5,c='gold',c2='gold',r=.1)],1000.,looks=s.looks if hasattr(s,'looks') else None);V=[(0,(0,0,.96)),(1,(0,0,.96))];ex=lambda f,sc,t_,T:s.scene(f,sc,T)
            {'K':F.lake,'H':F.square,'E':F.valley}[s.place](0,1000,V,extra=ex) if s.place!='G' else F.faces(0,1000,V,extra=ex)
        return s.F
    def scene(s,f,sc,T):
        f.aur=.7;f.star=1.2;f.lean=(0,0);f.people=[];f.view=s.view(T);s.light(f,sc,T);f.deep=[s.hook(T)]
        if s.pose(T) is not None:pass
    def world(s,X):return np.asarray(X)*s.S+s.O
    def camera(s,sc,v):
        cam=np.zeros(18,np.float32);cam[:3]=(np.array(sc.cam)-s.O)/s.S;R=np.array(sc.R);cam[3:6]=R[0];cam[6:9]=R[1];cam[9:12]=-R[2];cam[12]=float(v[2])*sc.tw;cam[14]=30.;cam[16]=float(v[0])*sc.tw;cam[17]=float(v[1])*sc.th;return cam
    def under(s,sc,cam,out,ice,t):
        """light that comes up through the ice"""
        G=s.glow(t)
        if not G or ice is None:return
        OW,OH=W_,H_;yy,xx=np.mgrid[0:OH:2,0:OW:2].astype(np.float32);vx=(2*(xx+1)/OW-1)*cam[12]+cam[16];vy=(1-2*(yy+1)/OH)*cam[12]*OH/OW+cam[17];D_=vx[...,None]*cam[3:6]+vy[...,None]*cam[6:9]+cam[9:12];E=np.asarray(sc.cam,np.float32);z=D_[...,2];q=np.where(z<-1e-3,-E[2]/np.minimum(z,-1e-3),1e4);X=E[0]+D_[...,0]*q;Y=E[1]+D_[...,1]*q;b=np.zeros(xx.shape+(3,),np.float32)
        for q_ in G:
            if len(q_)==5:x,y,w,k,c=q_;r2=((X-x)**2+(Y-y)**2)/(w*w)
            else:x,y,x1,y1,w,k,c=q_;dx,dy=x1-x,y1-y;h=np.clip(((X-x)*dx+(Y-y)*dy)/(dx*dx+dy*dy),0,1);r2=((X-x-dx*h)**2+(Y-y-dy*h)**2)/(w*w)
            b+=(k*(np.exp(-r2*2.2)*.75+.25/(1+r2*2.6)**2))[...,None]*np.array(c,np.float32)**1.7
        if not hasattr(s,'grain'):r=np.random.default_rng(3);s.grain=None
        tex=.72+.28*np.sin(X*1.7+np.sin(Y*.9)*1.4)*np.sin(Y*1.1+np.sin(X*.7)*1.7);b*=(tex*(q<900))[...,None];b=cv2.resize(b,(OW,OH),interpolation=cv2.INTER_LINEAR);m=np.clip(ice/.05,0,1);out[...,:3]+=b*(s.deepk*m*(1-.5*np.clip(ice,0,1)))[...,None]
    def hook(s,t):
        def go(sc,v,t2,out,zo,ice):
            cam=s.camera(sc,v);s.under(sc,cam,out,ice,t);OW,OH=W_,H_;W=s.W;G_=s.gain;yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32);vx=(2*(xx+.5)/OW-1)*cam[12]+cam[16];vy=(1-2*(yy+.5)/OH)*cam[12]*OH/OW+cam[17];ln=np.sqrt(1+vx*vx+vy*vy);A2=np.zeros((OH,OW,7),np.float32);A2[...,6]=np.minimum(zo/s.S*ln,1e4)
            if W is not None:
                W.d.set(sig=(.0004,)*3,scat=0.,up=(0,0,0),amb=tuple(np.array([.012,.045,.060])*1.1),amb_dn=.55,bed=0.,zc=1e3,zb=-1e3);C_,A_=W.d.shot(cam,OW,OH,2 if ROUGH else 3,1,raw=True,seed=int(t*30)+1);cov=np.clip(np.linalg.norm(A_[...,3:6],axis=2),0,1);zk=A_[...,6]/ln*s.S;near=(zk<zo+.4);al=(cov*near)[...,None]
                k_=8;mk=np.zeros((OH//k_,OW//k_),np.float32);B=np.stack([cam[3:6],cam[6:9],cam[9:12]],1)
                for X,_,kd,_ in W.A.L:
                    Y=X[::3,::2].reshape(-1,3);Y=Y[Y[:,2]*s.S+s.O[2]>0]
                    if not len(Y):continue
                    q=(Y-cam[:3])@B;q=q[q[:,2]>.5];px=(((q[:,0]/q[:,2]-cam[16])/cam[12]*.5+.5)*mk.shape[1]).astype(int);py=((.5-(q[:,1]/q[:,2]-cam[17])/(cam[12]*OH/OW)*.5)*mk.shape[0]).astype(int);g=(px>=0)&(py>=0)&(px<mk.shape[1])&(py<mk.shape[0]);mk[py[g],px[g]]=np.maximum(mk[py[g],px[g]],1. if kd=='body' else .6)
                mk=cv2.GaussianBlur(cv2.morphologyEx(mk,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),(0,0),.9);mk=cv2.resize(mk,(OW,OH),interpolation=cv2.INTER_CUBIC);p0=np.linalg.norm(on_body(W.A,4)-cam[:3])*s.S;mk*=(zo>p0*.92);out[...,:3]*=1-.62*np.clip(mk,0,1)[...,None]*(1-al);out[...,:3]=out[...,:3]*(1-al)+C_*G_*al;zo[near&(cov>.5)]=zk[near&(cov>.5)]
            BM=s.beams(t)
            if BM:out[...,:3]=shafts(out[...,:3].copy(),cam,A2[...,6],BM,.002,t)
            T_=s.T
            if not len(T_):return None
            b=np.zeros((OH,OW,3),np.float32);D.deep_threads(p(cam),OW,OH,len(T_),p(T_),p(f32((0,0,0))),p(A2),p(b),ct.c_float(.55));out[...,:3]+=b*G_
            if not s.mirror:return None
            M=T_.copy();z0=-s.O[2]/s.S;M[:,2]=2*z0-M[:,2];M[:,5]=2*z0-M[:,5];keep=(T_[:,2]>z0)&(T_[:,5]>z0);M=np.ascontiguousarray(M[keep]);M[:,6:12]*=np.where(M[:,13:14]>0,.035,1.);M[:,12]*=1.6
            def refl(bf):
                h,w=bf.shape[:2];A3=np.zeros((h,w,7),np.float32);A3[...,6]=1e4;e=np.zeros((h,w,3),np.float32)
                if len(M):D.deep_threads(p(cam),w,h,len(M),p(M),p(f32((0,0,0))),p(A3),p(e),ct.c_float(.6));bf+=e*G_*1.15
            return refl
        return go
    def frame(s,t):
        F=s.film();T=s.clock(t);P=s.pose(T);sc=SH.scene(s.place);cam=s.camera(sc,s.view(t));d=dr()
        if P is None:s.W=None;s.T=np.ascontiguousarray(s.threads(t,None,cam),np.float32);return F.picture(t)
        W=s.W=sea(None);W.floor=None;W.ice=None;W.gaze=np.eye(3);W.iris=(.62,0.);W.A.move(P);W.P=P;W.S=strings(W.A.J);W.hp,W.hR=W.A.heartat;W.put();lv,sh=d.strings(t,rest=.16);sub=d.sub(t);W.lev=lv;beat=min(.5*sub+hit(t,4.)*.7,1.2);Q=W.light(lv,power=2.5*(1+.3*sub),vis=21,shake=sh,extra=W.own(k=1.7+.5*sub,beat=beat));u=d.since_low(t);h=hardness(T)*getattr(s,'hard',0.);shatter(W.A,h);B_=W.body(cam,beat=beat,glow=4.2,amt=s.k*(1.25 if ROUGH else .88),pulse=u if u<2 else None,grown=s.grown(t));cold=B_[:,6]<B_[:,8]*1.02;B_[cold,6:12]*=np.array(s.tint*2,np.float32);L=[Q,B_,s.threads(t,W,cam)]
        if s.wk>0:L.append(wake(s.pose,T*FPS,key=s.name,amt=s.wk,colour=(.45,.8,1.)))
        s.on=on_body(W.A,2.6);s.T=np.ascontiguousarray(np.concatenate(L),np.float32);return F.picture(t)
class Lake0(Above):
    """a frozen lake at night, nobody there.  a hole in the ice, and somebody playing underneath.  we go and look"""
    HOLE=(0.,41.,1.25)
    def view(s,t):
        k=max(t,0)/3.40;k=k**2.1;y=getattr(s,'hy',-.30);z=mix(.96,.20,k);return (0,mix(.02,y,min(k*1.15,1)**.8),z)
    def light(s,f,sc,t):s.hy=float(sc.pic(0.,41.,0.)[1]);f.view=s.view(t);f.aur=.30;f.star=1.;f.I['village']=np.array([.30]*3);f.I['tree']=.05;f.I['lamps']=.16;f.I['fire']=0.;f.I['night']=.34;f.I['aur']=.42;f.people=[];f.gone=lambda x_,y_:True;f.spr=[];f.snow=260;f.ex*=ss(-.25,.9,t)
    def notes(s,t):return min(sum(q*min((t-a+.012)/.03,1)*math.exp(-(t-a)*1.9) for a,k,q in dr().notes if -.01<t-a<2.5),1.6)
    def glow(s,t):
        x,y,r=s.HOLE;v=s.notes(t);return [(x,y,4.6,.16*v,(1.,.62,.26))]
    def under(s,sc,cam,out,ice,t):
        Above.under(s,sc,cam,out,ice,t);x,y,r=s.HOLE;OW,OH=W_,H_;yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32);vx=(2*(xx+.5)/OW-1)*cam[12]+cam[16];vy=(1-2*(yy+.5)/OH)*cam[12]*OH/OW+cam[17];D_=vx[...,None]*cam[3:6]+vy[...,None]*cam[6:9]+cam[9:12];E=np.asarray(sc.cam,np.float32);z=D_[...,2];q=np.where(z<-1e-3,-E[2]/np.minimum(z,-1e-3),1e4);X=E[0]+D_[...,0]*q-x;Y=E[1]+D_[...,1]*q-y;a=np.arctan2(Y,X);R=r*(1+.05*np.sin(a*3+1)+.035*np.sin(a*7+2)+.02*np.sin(a*17));d=np.hypot(X,Y)/R;px=max(cam[12]*38/OW*2/r*2.2,.02);m=np.clip((1-d)/px,0,1);v=s.notes(t);wall=np.clip((d-.80)/.2,0,1)*np.clip((Y+.35*r)/r,0,1);C=(np.array([.0010,.0022,.0034])+v*(np.array([.150,.085,.032])*(np.exp(-(d*1.2)**2)*.8+.2)[...,None]+wall[...,None]*np.array([.20,.12,.05])))+wall[...,None]*np.array([.010,.020,.028]);out[...,:3]=out[...,:3]*(1-m[...,None])+C*m[...,None];rim=np.exp(-((d-1.04)/(.05+px))**2);out[...,:3]+=rim[...,None]*(np.array([.018,.028,.036])+v*np.array([.16,.10,.045]));ice*=1-np.clip(m*1.2,0,1)
class Window(Deep_):
    """we lie on the ice and look down through it.  somebody has wiped the frost away"""
    expo=1.9;hard=1.;rest=.24;body=1.15;power=3.;wk=1.;mbox=((-9,-7,-9),(9,7,-1.));mamt=.5;water=dict(SEA,sig=(.055,.033,.023),scat=.009,up=(.10,.26,.36))
    def setup(s):s.path=Path([(-40,-3,-8),(-12,-.6,-6.6),(0,.3,-6.2),(12,1.4,-6.6),(40,6,-9)])
    def pose(s,t):return ride(s.path,t,87.88,34.6,5.6,amp=1.,up=.4,roll=10*math.sin((t-87.9)*1.3)-6,seed=21)
    def cam(s,t,A):k=(t-87.88)/3.38;return look((mix(-.5,.5,k)+.03*math.sin(t*1.9),-2.0+.03*math.sin(t*1.3),2.3),(mix(-.9,.9,k),.35,-6.),72,roll=mix(-7,5,k),lens=.006,focus=8.6)
    def after(s,x,t):
        """the ice between us: it bends what is below, and its cracks and bubbles light up when the light passes under them"""
        H,W=x.shape[:2]
        if not hasattr(s,'pane'):
            r=np.random.default_rng(12);n=lambda c,q:sum(cv2.resize(r.normal(size=(int(c*2**j*.6)+3,int(c*2**j)+3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*.5**j for j in range(q));b=n(5,3);gx,gy=np.gradient(cv2.GaussianBlur(b,(0,0),W/160),axis=1),np.gradient(cv2.GaussianBlur(b,(0,0),W/160),axis=0);xx,yy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));k=W/1280*W/1280*120;s.mx=xx+gx*k;s.my=yy+gy*k;T=np.zeros((H,W),np.float32)
            for j in range(9):      # sheets of old cracks, bright on the edge and fading to one side
                p_=np.array([r.uniform(0,W),r.uniform(0,H)]);a=r.uniform(0,TAU);Q=[p_]
                for _ in range(26):a+=r.normal()*.23;p_=p_+np.array([math.cos(a),math.sin(a)])*W*.030;Q.append(p_)
                Q=np.array(Q);w=np.array([math.sin(a),-math.cos(a)])*W*r.uniform(.012,.045);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.round(np.r_[Q,(Q+w*r.uniform(.3,1.3,(len(Q),1)))[::-1]]*16).astype(np.int32)],70,cv2.LINE_AA,4);cv2.polylines(m,[np.round(Q*16).astype(np.int32)],False,255,max(int(W/900),1),cv2.LINE_AA,4);T+=m.astype(np.float32)/255*r.uniform(.4,1.)
            for j in range(420):    # frozen bubbles, in strings
                if j%14==0:c0=np.array([r.uniform(0,W),r.uniform(0,H)])
                c=c0+r.normal(size=2)*W*.018;R=abs(r.normal())*W*.0035+W*.0012;cv2.ellipse(T,(int(c[0]*16),int(c[1]*16)),(int(R*16),int(R*11)),r.uniform(0,180),0,360,float(r.uniform(.3,.9)),max(int(W/1280),1),cv2.LINE_AA,4)
            s.tex=T*(.75+.5*np.clip(b,-.6,.6));fr=n(150,3)*.8+n(26,3)*.45;d=np.hypot((xx/W-.5)*1.02,(yy/H-.5)*H/W*1.9);an=np.arctan2(yy/H-.5,xx/W-.5);edge=.44+.035*np.sin(an*3+1)+.02*np.sin(an*9)+.05*b;fe=cv2.GaussianBlur(fr,(0,0),W/900);s.frost=np.clip((d-edge+.05*fe)/.17,0,1)**1.2*.93;s.fr=np.clip(.62+.26*fr,.05,1.6);s.pane=True
        x=cv2.remap(x,s.mx,s.my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101);q=cv2.resize(np.minimum(x,3.),(W//8,H//8),interpolation=cv2.INTER_AREA);soft=cv2.resize(cv2.GaussianBlur(q,(0,0),W/8*.030),(W,H),interpolation=cv2.INTER_CUBIC);wide=cv2.resize(cv2.GaussianBlur(q,(0,0),W/8*.075),(W,H),interpolation=cv2.INTER_CUBIC);x=x+s.tex[...,None]*(wide*1.5+np.array([.010,.020,.028]));f=s.frost[...,None];return x*(1-f)+(soft*.55+wide*.75+np.array([.010,.018,.024]))*s.fr[...,None]*f
class Solo(Deep_):
    """centre stage.  it faces us, opens its arms, and plays"""
    ice=9.;expo=1.45;rest=.30;power=3.2;glow=5.;body=1.1;wk=0;moon=1.3;water=dict(SEA,sig=(.040,.025,.018),scat=.009,up=(.12,.34,.48));mbox=((-12,-12,-8),(12,12,8))
    def setup(s):s.path=Path([(-60,0,0),(0,0,0),(60,0,0)])
    def pose(s,t):
        u=t-108.16;f=fl();o=ease(u,[(-.2,.0),(.5,.55),(1.3,.72),(2.0,1.),(2.75,.80),(3.5,1.05)]);A=[dict(e=-.46+1.12*o+.05*math.sin(t*1.3+g),e1=.10+.42*o,w=.42-.34*o,w1=.60-.45*o,flap=.35) for g in(0,.4)];return swim(s.path,61.5+1.15*u+.5*(f.D(t)-f.D(108.16)),f.phase(t)+STROKE,amp=.42*f.amp(t)+.10,roll=0,t=t,breath=.3+.7*o*.8,gape=mix(8.,21.,ss(.2,2.2,u)),eye=1.,seed=22,arms=A)
    def cam(s,t,A):k=(t-108.16)/3.38;return look((mix(18.6,16.6,ss(-.1,1.1,k)),0.,mix(-2.6,-1.5,k)),(0.,0.,mix(.45,.15,k)),58,roll=0,lens=.008,focus=mix(12.,8.5,k))
    def beams(s,t):
        f=fl();i=int(np.searchsorted(f.hits[:,0],t,'right'))-1;u=ss(-.02,.55,t-f.hits[i,0]);w=lambda q:(.30,.95,.55,1.15)[q%4];g=w(i-1)*(1-u)+w(i)*u;k=.55+.8*hit(t,2.4);o=[((-3.,0,8.9),(-1.,0,-7.),3.4,ICY,1.0*ss(108.1,108.5,t))]
        for j in(1,2,3):o+=[((-5.,m*(2.2*j),8.9),(-4.,m*(2.2*j+g*3.4*(1.6 if j%2 else -.9)),-7.),1.35,GOLD if j%2 else ICY,.46*k) for m in(1,-1)]
        return o
class Ring(Deep_):
    """from the floor of the theatre, straight up: it goes round and round, and the roof begins to give"""
    ice=6.;expo=1.7;rest=.26;power=3.;body=1.1;wk=1.7;water=dict(SEA,sig=(.030,.019,.014),scat=.007,up=(.22,.62,.90));mbox=((-12,-12,-11),(12,12,5.5));mn=3200
    def setup(s):s.path=helix(5.7,-.6,1.0,2.0,a0=.4,n=54)
    def pose(s,t):return ride(s.path,t,111.54,23.,6.6,amp=.62,up=.2,side=0.,roll=34,seed=23)
    def cam(s,t,A):k=(t-111.54)/3.38;j=.012*hump_(t-113.87,.02,.25);return look((.02+j*math.sin(t*61),-.35+j*math.cos(t*53),mix(-15.5,-12.8,k)),(0.,0.,0.),78,roll=mix(0,58,k),lens=.004,focus=14.)
    def beams(s,t):
        k=.95*hump_(t-113.87,.05,3.2);o=[((0,0,5.9),(0,0,-9.),2.2,ICY,k*.55)] if k>0 else []
        if k>0:o+=[((2.0*math.cos(a)*q,2.0*math.sin(a)*q,5.9),(5.*math.cos(a)*q,5.*math.sin(a)*q,-9.),.7,GOLD if j%3==0 else ICY,k*.60) for j,(a,q) in enumerate((x*TAU/9+.3*math.sin(x*5),1.+.8*(x%2)) for x in range(9))]
        return o
    def extra(s,t,W,cam):u=t-113.87;return crack_lines(min(.6+12*(1-math.exp(-max(u,0)*4.)),12),3.4*(.45+.55*math.exp(-max(u,0)*.8)),math.exp(-max(u,0)*4),5.75,.028) if u>0 else NONE
class Breach_(Above):
    """2:02.  out of the ice in a blink; time holds its breath; then away"""
    W=staticmethod(ramp([(0,0),(.20,.30),(1.20,.80),(2.25,1.95),(3.38,3.38),(6.9,6.9)]))
    def setup(s):s.D=Z.Breach.__new__(Z.Breach);s.D.W=None;s.D.dr=dr();s.D.setup()
    def pose(s,t):return s.D.pose(HIT+s.W(max(t-HIT,0)))
    def frame(s,t):w=HIT+s.W(max(t-HIT,1e-4));s.D.t0=0.;s.D.dr=Shift(dr(),t-w);return s.D.frame(w*FPS)
class Valley(Above):
    """over the village"""
    place='E';S=2.9;O=np.array([0.,150.,43.]);hard=.35;k=1.1;mirror=False
    def setup(s):s.path=Path([(-46,-14,-14),(-26,-9,-4.5),(-8,-6,1.5),(10,-3,2.5),(30,6,1),(48,16,2)])
    def pose(s,t):return ride(s.path,t,128.44,30.6,5.2,amp=1.1,up=.8,roll=mix(-34,4,ss(128.4,131.8,t)),seed=16)
    def view(s,t):k=ss(127.8,132.2,t);return (mix(-.12,.03,k),mix(.05,.20,k),mix(.72,.80,k))
    def light(s,f,sc,t):g=np.array([.30,.60,1.])*(.6+.5*dr().sub(t)+.6*hit(t,3.));f.flash=np.stack([g*.6,g,g*.6]);f.aur=1.15;f.star=1.3;f.I['aur']=np.array([.5,.9,1.05])
class Still6(Above):
    """silent, over the roofs.  nobody breathes"""
    place='H';S=1.7;O=np.array([-2.,66.,41.]);k=1.05
    def setup(s):s.path=Path([(-46,8,-4),(-16,2,-1.4),(4,0,0),(30,-3,2.4),(60,-8,6)])
    def clock(s,t):return still(t,131.82)
    def beams(s,t):p_,_=path_at(s.path,48.5);return [((p_[0]+7.,p_[1]+10.,p_[2]+34.),(p_[0]-4.6,p_[1],p_[2]-15.),6.2,(.50,.80,1.05),.20*ss(131.9,132.6,t))]
    def pose(s,t):return swim(s.path,48.5+3.6*(t-131.82),TAU*dr().barphase(t)+STROKE+.4,amp=.95,roll=-22,t=t,breath=.6,seed=17)
    def view(s,t):k=ss(131.4,135.6,t);return (mix(-.02,-.05,k),mix(.33,.30,k),mix(.60,.66,k))
    def light(s,f,sc,t):f.flash=np.array([[.18,.36,.6]]*3)*1.3;f.aur=1.;f.star=1.25;f.snow=0
class Fall(Above):
    """it turns over, high above them, and lets go"""
    place='E';S=2.7;O=np.array([10.,150.,37.]);k=1.1;hard=.5
    def setup(s):s.path=Path([(44,8,-6),(26,4,1.),(10,1,6.5),(-3,-1,8.4),(-12,-2,5.0),(-15.5,-3,-3),(-16.5,-4,-16),(-17,-5,-40)])
    def pose(s,t):
        u=t-135.2;d=44.+7.5*u+3.*max(u-.5,0)**2;g=np.linspace(0,14.2,420);_,T=s.path.at(d-g);y=np.array([.12,-1.,.1]);return swim(s.path,d,fl().phase(t)+STROKE,amp=mix(1.2,.5,ss(136,137,t)),roll=0,t=t,breath=.6,seed=18,up=unit(np.cross(T,y)),arms=[dict(e=-.1,e1=.3,w=mix(.25,1.0,ss(135.9,136.9,t)),w1=.6,flap=.8)]*2)
    def view(s,t):k=ss(134.9,137.2,t);return (mix(.02,-.10,k),mix(.30,.12,k),mix(.68,.80,k))
    def light(s,f,sc,t):g=np.array([.30,.60,1.])*(.7+.7*hit(t,2.5));f.flash=np.stack([g,g,g*.6]);f.aur=1.25;f.star=1.3;f.I['aur']=np.array([.5,.9,1.05])
LAND=138.59
class Land(Above):
    """2:19, the heaviest bass in the song: it comes down"""
    mirror=True;deepk=.42;looks=[(130.,(0,60)),(138.7,(0,41))]
    def setup(s):s.path=Path([(-13,3,46),(-8,1.8,28),(-3.5,.6,13),(-.6,0,4),(0,0,0),(.4,-.1,-8),(.6,-.3,-26),(.8,-.5,-50)]);k=int(np.argmax(s.path.C[:,2]<0));s.L0=float(s.path.L[k])
    def pose(s,t):
        u=t-LAND
        if u>1.15:return None
        d=s.L0-4.86+(11.5*u if u<0 else 11.5*(1-math.exp(-u/.9))*.9+3.*u);g=np.linspace(0,14.2,420);_,T=s.path.at(d-g);return swim(s.path,d,2.9*u+.5,amp=.5,roll=0,t=t,breath=.4,gape=3.,seed=19,up=unit(np.cross(T,np.array([.25,-1.,0]))),arms=[dict(e=-.1,e1=.35,w=1.15,w1=.35,flap=.4)]*2)
    def view(s,t):u=t-LAND;j=math.exp(-max(u,0)*2.2)*(u>0);cy=ease(u,[(-2,.52),(-1.2,.44),(-.35,.12),(.1,-.10),(1.,-.06),(4,-.02)]);z=ease(u,[(-2,.62),(-.3,.70),(.15,.74),(1.2,.92),(4,.965)]);return (.016*j*math.sin(u*57),cy+.022*j*math.cos(u*49),z)
    def light(s,f,sc,t):
        u=t-LAND;q=math.exp(-max(u,0)*1.0)*(u>0);g=np.array([.32,.62,1.])*(.55*ss(-1.6,0,u)+3.6*q+.7*dr().sub(t));f.flash=np.stack([g*.8,g,g*.8]);v=1-.975*ss(.10,.62,u);f.I['village']=np.asarray(f.I['village'])*v*np.ones(3);f.I['tree']=np.asarray(f.I['tree'])*v;f.I['lamps']=np.asarray(f.I['lamps'])*v;f.I['fire']=np.asarray(f.I['fire'])*v;f.aur=mix(1.,.35,ss(-.1,.5,u))+.25*ss(1.,3.3,u);f.hop=lambda i,t2:0*max(0,math.sin(math.pi*min(max(u-.16-.02*(i%5),0)/.55,1)))*(.4+.6*((i*7)%5)/4);f.gone=lambda x_,y_:u>0 and math.hypot(x_,(y_-41))<8.4+90*u
        if u>0:
            r=np.random.default_rng(9);D_=[]
            for i in range(90):
                a=r.uniform(0,TAU);k=r.uniform(.6,1.3);e=(1-math.exp(-k*u))/k;w=r.uniform(3,10.)*(.5+r.random());z=r.uniform(1.,7.5)*math.exp(-w*.07);al=.36*min(u/.09,1)*math.exp(-u*r.uniform(.45,.85))
                if al>.004:D_.append([math.cos(a)*(1.4+w*e*1.5)+.35*u,41+math.sin(a)*(1.4+w*e*1.2),-.6+z*e*1.15,1.2+3.*e*r.uniform(.6,1.3),.052,.070,.092,al,3,1,r.uniform(0,6)+u*.12,r.random()*9])
            f.spr=[q_ for q_ in f.spr]+D_
    W2=staticmethod(ramp([(-3,-3),(0,0),(.14,.18),(1.35,.74),(2.5,1.85),(3.45,3.2)]))
    def frame(s,t):return Above.frame(s,LAND+s.W2(t-LAND))
    def glow(s,t):
        u=t-LAND
        if u<0:return [(0,41,5.,.02*ss(-1.,0,u),(.3,.6,1.))]
        o=[(0,41,5.5,.55*math.exp(-u*1.1)+.10*dr().sub(t),(.55,.80,1.))];R=17*(1-math.exp(-u*1.15))      # the wave of light runs out over the lake
        return o+[(R*1.35*math.cos(a),41+R*math.sin(a)*.9,2.4+1.4*u,.42*math.exp(-u*.95),(.30,.66,1.)) for a in np.linspace(0,TAU,22,endpoint=False)]
    def threads(s,t,W,cam):
        u=t-LAND;z=1.2/1.25
        if u<=0:return NONE
        r=np.random.default_rng(77);n=4200 if ROUGH else 9000;a=r.uniform(0,TAU,n);q=np.abs(r.normal(size=n));v=r.uniform(3.,17.,n)*np.exp(-q*.36);h=(1.6+3.6*q)*r.uniform(.5,1.4,n);k=r.uniform(.5,1.6,n);e=(1-np.exp(-k*u))/k;Z_=v*e-4.0*(u-e)/k;X=np.stack([np.cos(a)*(1.3+h*e),np.sin(a)*(1.3+h*e),Z_+z],1);m=Z_>0;C=np.zeros((int(m.sum()),16),np.float32);C[:,:3]=C[:,3:6]=X[m];C[:,6:9]=C[:,9:12]=np.array([.55,.85,1.])*(r.uniform(.2,1.6,n)[m]*(5.*math.exp(-u*.9)))[:,None];C[:,12]=.018;C[:,13]=1
        return np.concatenate([C,crack_lines(4+26*(1-math.exp(-u*3.)),5.5*math.exp(-u*.6)+.6,math.exp(-u*3),z+.02,.026,hole=1.6)])
# the whale as a drawing in the sky: where each string ends up.  x to the right, y up, in fractions of the picture
STAR=[(.94,.02),(.80,.12),(.62,.19),(.42,.23),(.20,.24),(-.02,.20),(-.22,.13),(-.42,.05),(-.60,.02),(-.76,.08),(-.97,.24),(-.86,.06),(-.99,-.07),(-.74,-.01),(-.54,-.07),(-.34,-.14),(-.12,-.20),(.10,-.23),(.32,-.22),(.52,-.17),(.72,-.11),(.88,-.05),(.70,.02),(.56,.03),(.30,-.10),(.14,-.28),(-.04,-.44),(-.22,-.56),(-.10,-.36),(.06,-.24),(.24,.02),(.16,-.04)]
LINK=[(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9),(9,10),(10,11),(11,12),(12,13),(13,14),(14,15),(15,16),(16,17),(17,18),(18,19),(19,20),(20,21),(21,0),(0,22),(22,23),(24,25),(25,26),(26,27),(27,28),(28,29),(4,30),(30,31),(31,17)]
class Stars(Above):
    """the harp alone.  the strings let go, drift up, and find their places"""
    mirror=True;looks=[(141.,(0,41)),(142.6,(0,70))];n=len(STAR);SKY=(-1.5,150.,59.);R=33.
    def view(s,t):
        k=ss(142.4,145.4,t);b=ss(147.35,149.1,t);return (0,mix(mix(-.12,.485,k),-.16,b),mix(mix(.84,.47,k),.78,b))
    def light(s,f,sc,t):
        v=ss(149.36,149.6,t)*math.exp(-max(t-149.6,0)*1.3);g=np.array([.34,.60,1.])*(.10+1.3*v);f.flash=np.stack([g*.6,g,g*.6]);f.aur=mix(.42,.26,ss(147.3,149.,t));q=.025;f.I['village']=np.array([.8]*3)*q;f.I['tree']=.24*q;f.I['lamps']=.6*q;f.I['fire']=0.;f.gone=lambda x_,y_:True;f.star=1.0;f.ex*=1-ss(150.2,150.78,t);f.snow=260
    def glow(s,t):
        # something answers.  it is bigger, and further down
        o=[(0,41,5.,.09*math.exp(-(t-141.9)*.7),(.35,.65,1.))];u=t-149.41
        if u>0:     # twenty-eight ribs, a spine and a jaw, far too big, lighting up one after another from the tail
            on=lambda w,f=1.3:min(max(w,0)/.05,1)*(math.exp(-max(w,0)*f)*.7+.3);o.append((-2,41,17.,.15*min(u/.1,1)*math.exp(-u*.6),(.30,.62,1.)));o+=[(-31+4.6*j,41,-26.4+4.6*j,41,.55,.62*on(u-.034*j),(.95,.86,.62)) for j in range(10)]
            for i in range(14):
                x=-19+2.35*i;h=.6+6.6*math.sin((i+1.2)/15.2*math.pi)**1.15;c=(1.,.30,.26) if i%7==0 else (.36,.60,1.) if i%7==3 else (1.,.80,.48);k=.85*on(u-.10-.026*i)
                for g in(1,-1):o+=[(x,41+g*.3,x-.5,41+g*h*.55,.46,k,c),(x-.5,41+g*h*.55,x-1.9,41+g*h,.46,k*.85,c)]
            J=[(15,2.6),(19,3.9),(23,3.7),(27,2.3),(30.5,.2)];o+=[(J[q][0],41+g*J[q][1],J[q+1][0],41+g*J[q+1][1],.55,.72*on(u-.46-.02*q),(.90,.88,.80)) for q in range(4) for g in(1,-1)];T=[(-31,.2),(-34,2.2),(-37.5,5.)];o+=[(T[q][0],41+g*T[q][1],T[q+1][0],41+g*T[q+1][1],.6,.5*on(u),(.36,.66,1.)) for q in range(2) for g in(1,-1)]
            o=[q if len(q)==5 else (.79*q[0]+1.,q[1],.79*q[2]+1.,q[3],*q[4:]) for q in o]
        return o
    def at(s,i,t):
        """where string i is: up out of the hole in the ice, wandering, then at rest"""
        r=np.random.default_rng(100+i);t0=141.95+.034*i+r.uniform(0,.4);x=(t-t0)/(2.8+r.uniform(-.3,.35));k=ss(0,1,x);a=np.array([r.normal()*1.2,41+r.normal()*1.0,.1]);b=np.array([s.SKY[0]+STAR[i][0]*s.R,s.SKY[1],s.SKY[2]+STAR[i][1]*s.R*1.02]);m=np.array([r.normal()*7,58+r.normal()*5,20+r.normal()*4]);p_=a*(1-k)**2+2*m*k*(1-k)+b*k*k;p_=p_+np.array([math.sin(t*.9+i),0,math.cos(t*.7+i*2)])*1.1*math.sin(math.pi*min(max(k,0),1));return p_,k,x,r.uniform(0,math.pi)
    def threads(s,t,W,cam):
        Q=[];pos=[];w=lambda X:(np.asarray(X)-s.O)/s.S;lv=np.zeros(s.n)
        for j,(a,k,q) in enumerate(dr().notes):
            u=t-a
            if 0<=u<2.4:
                for m in range(3):i=(k*7+m*11)%s.n;lv[i]=max(lv[i],q*min(u/.04,1)*math.exp(-u*1.6))
        for i in range(s.n):
            p_,k,x,an=s.at(i,t);pos.append((p_,k))
            if x<=0:continue
            L=mix(1.9,.0,ss(.35,1.,x))*min(x/.08,1);c=string_colour(int(i*46/s.n));c=np.asarray(c)*(1-k)+np.array([.80,.92,1.])*k;d=unit(np.array([math.sin(an+t*.5)*.6,0,1.]))*L/2;b=2.4*(1-.45*k)
            if L>.05:X=np.linspace(-1,1,9)[:,None]*d+p_;Q.append(lines(w(X)[None],np.broadcast_to(c*b*3,X.shape)[None],.05))
            z=np.zeros((1,16),np.float32);z[0,:3]=z[0,3:6]=w(p_);z[0,6:9]=z[0,9:12]=(c*.4+.6)*(5+26*k)*(.55+1.5*lv[i]);z[0,12]=mix(.05,.20+.12*lv[i],k);z[0,13]=1;Q.append(z)
        for a,b in LINK:
            k=min(pos[a][1],pos[b][1]);k=ss(.90,1.,k)
            if k>0:X=np.linspace(.06,.94,12)[:,None]*(pos[b][0]-pos[a][0])+pos[a][0];Q.append(lines(w(X)[None],np.broadcast_to(np.array([.40,.72,1.])*(.45+1.4*(lv[a]+lv[b]))*k,X.shape)[None],.045))
        return np.concatenate(Q).astype(np.float32) if Q else NONE
# ═════ the film
CUT=[(Lake0,0.),(Dark,3.39),(Inside,11.),(Hand,16.9),(Weave,20.28),(Mouth,27.04),(Tail,30.42),(Eye,33.8),(Still1,37.19),(Rise,40.57),(Print,47.32),(Beneath,50.7),(Ride,54.08),(Flukes,57.46),(Spiral,60.83),(Still2,64.22),(Heart,67.6),(Swim_,70.99),(Still3,77.74),(Roll,81.12),(Eye2,84.5),(Window,87.88),(Still4,91.26),(Dive,94.64),(Loop,98.02),(Circle,101.39),(Solo,108.16),(Ring,111.54),(Down,114.91),(Under_,118.3),(Breach_,HIT),(Valley,128.44),(Still6,131.82),(Fall,135.2),(Land,136.89),(Stars,141.95)];END=150.8
EXTRA=[(Pov,160.,160.70),(Other,170.,170.60)]        # pictures the edit cuts in from somewhere else
def cuts():
    E=[a for _,a in CUT]+[END];return [(f'{i+1:02d} {c.__name__.strip("_").lower()}',c,round(E[i]*FPS),round(E[i+1]*FPS)) for i,(c,_) in enumerate(CUT)]
def extras():return [(f'x{i+1} {c.__name__.lower()}',c,round(a*FPS),round(b*FPS)) for i,(c,a,b) in enumerate(EXTRA)]
def make(q):n,c,a,b=q;return c(n,a/FPS,b/FPS)
def pick(names):return [q for q in cuts()+extras() if not names or any(x==q[0] or x==q[0][3:] or x==q[0][:2] for x in names)]
def sketch(names):
    import previz as pv
    I=[];A=None;w,h=448,252
    for q in pick(names):
        s=make(q);R=[]
        for k in(0.,.33,.67,.985):
            t=s.a+(s.b-s.a)*k;im=np.zeros((h,w,3),np.uint8)
            if isinstance(s,Deep_):
                P=s.pose(s.clock(t));
                if A is None:A=Alive(P,n=90,m=200,wm=40,fm=40)
                A.move(P);im=pv.sketch(A,s.cam(t,A),w,h).copy()
            cv2.putText(im,f'{q[0]} {t:.1f}',(8,h-10),0,.5,(255,255,255),1,16);R.append(im)
        I.append(np.hstack(R));print(q[0],flush=True)
    os.makedirs(OUTD,exist_ok=True);save(OUTD+'/sketch.jpg',np.vstack(I),88)
def label(im,name,t):
    h,w=im.shape[:2];s=f'{name.split()[0]}   {int(t//60)}:{t%60:04.1f}';im=im.copy();cv2.putText(im,s,(12,h-12),0,.42,(0,0,0),3,16);cv2.putText(im,s,(12,h-12),0,.42,(205,215,225),1,16);return im
def go(names,step=60):
    os.makedirs(OUTD,exist_ok=True)
    for q in pick(names):
        n,c,a,b=q;s=None
        if n in BORROW:continue
        for i in range(a,b,step):
            f_=f'{OUTD}/{n} {i:05d}.mp4';lock=f_[:-4]+'.lock'
            if os.path.exists(f_):continue
            try:os.close(os.open(lock,os.O_CREAT|os.O_EXCL))
            except FileExistsError:continue
            s=s or make(q);t0=time.time();tmp=f_[:-4]+'.tmp.mp4';e=min(i+step,b);z=['-vf','scale=1280:720:flags=lanczos'] if ROUGH else [];p_=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W_}x{H_}','-r',str(FPS),'-i','-',*z,'-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
            for f in range(i,e):im=s.frame(f/FPS);p_.stdin.write(np.ascontiguousarray(im).tobytes())
            p_.stdin.close();p_.wait()==0 and os.replace(tmp,f_);os.remove(lock);print(n,i,round((time.time()-t0)/(e-i),2),'s each',flush=True)
BORROW={'30 under':('under',118.3)} if ROUGH else {}
def borrow():
    """the finished shots, cut to the film's own pictures"""
    for n,c,a,b in cuts():
        if n not in BORROW:continue
        d,t0=BORROW[n];o=f'{CLIPS}/{d}';L=sorted(q for q in os.listdir(o) if q[:5].isdigit() and q.endswith('.mp4') and 'tmp' not in q);S=[]
        for q in L:
            v=cv2.VideoCapture(f'{o}/{q}')
            while True:
                g,im=v.read()
                if not g:break
                S.append(cv2.imencode('.jpg',im,[1,97])[1])
        print(n,'has',len(S),'needs',b-a)
        for i in range(a,b,60):
            e=min(i+60,b);p_=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',f'{OUTD}/{n} {i:05d}.mp4'],stdin=subprocess.PIPE)
            for f in range(i,e):
                im=cv2.imdecode(S[int(np.clip(round(f-t0*FPS),0,len(S)-1))],1)[...,::-1];
                p_.stdin.write(np.ascontiguousarray(im).tobytes())
            p_.stdin.close();p_.wait()
def join(out):
    L=[]
    for n,c,a,b in cuts():L+=[f'{OUTD}/{n} {i:05d}.mp4' for i in range(a,b,60)]
    miss=[q for q in L if not os.path.exists(q)]
    if miss:print('missing',len(miss),miss[:4])
    open(OUTD+'/list.txt','w').write(''.join(f"file '{q}'\n" for q in L if os.path.exists(q)));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',OUTD+'/list.txt','-i',SONG,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True)
if __name__=='__main__':
    m=sys.argv[1];r=sys.argv[2:]
    if m=='list':
        for n,c,a,b in cuts():print(f'{a/FPS:7.2f} {(b-a)/FPS:5.2f}s  {n:14s} {(c.__doc__ or Still.__doc__).strip()}')
    elif m=='sketch':sketch(r)
    elif m=='still':
        I=[];
        for x in r:n,t=x.split(':');q=pick([n])[0];s=make(q);t0=time.time();im=s.frame(float(t));I.append(label(im,q[0],float(t)));print(q[0],t,round(time.time()-t0,2),'s',flush=True)
        c=2 if len(I)<7 else 3;I+=[np.zeros_like(I[0])]*(-len(I)%c);save(OUTD+'/stills.jpg',np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),90)
    elif m=='go':go(r)
    elif m=='borrow':borrow()
    elif m=='join':join(r[0])
