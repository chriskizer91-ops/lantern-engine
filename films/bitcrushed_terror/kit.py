"""what every shot of Bitcrushed Terror needs: the clock, the crushing, flying blocks."""
import sys,os,json,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from place import *
import terror as Tr,subprocess
FPS=30;SIZE=tuple(int(v) for v in os.environ.get('FILM_SIZE','1920x1080').split('x'));LIT=(960,540);SPP=int(os.environ.get('SPP','3'));ROOT=os.path.realpath(HERE+'/../..');OUT=os.environ.get('OUT',ROOT+'/out/bitcrushed_terror');SONG=os.environ.get('SONG',ROOT+'/out/Bitcrushed Terror/song.wav')   # python3 lantern.py listen "Bitcrushed Terror.mp3" --style shadows first
H=json.load(open(ROOT+'/out/Bitcrushed Terror/song.json'));NOTES=[(float(t),float(s),int(n)) for t,s,n in H['ears']['plucks']]
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(max((x-a)/(b-a),0.),1.));mix=lambda a,b,k:np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
def last(T,L):
    """the newest of the times in L that has passed, and how long ago"""
    k=[t for t in L if t<=T+1e-6];return (k[-1],T-k[-1],len(k)) if k else (None,9.,0)
def kick(T,L,down=.12):
    """1 on each hit, then falls away"""
    return math.exp(-last(T,L)[1]/down) if last(T,L)[0] is not None else 0.
# ---------------------------------------------------------------- crushing
W=[None]      # the place we are in
def layers(c,k,r=None,fine=1.,gone=0.,inner=0.):
    """the world crushed out to r: blocks of size k in the middle, bigger ones further off, so they look alike to the eye"""
    U=W[0].unit;RC=W[0].reach;far=90. if U<.1 else 3000.;r=far if r is None or(r>=90. and U<.1) else r;o=[];a=0.
    for L in range(k,8):
        R=RC.get(L,far)*fine if L<max(5,k) else far;b=min(R,r)
        if (b>a or L==k) and b>inner:o.append([c,b,max(a-U*2**L*1.8,inner) if a else inner,L,U*2**L*(1.6 if b==r and r<far*.9 or inner else .8),gone if b>=r-1e-6 else 0.])
        a=b
        if R>=min(r,far):break
    return o
_dice=np.random.default_rng(8).random((200003,8)).astype(np.float32)
def hopping(w,E,c,r,band,hop,spark=.05):
    """blocks where the wave is passing right now: thrown up, turning, falling into place. gives rows for .loose"""
    o=[]
    for (e,R,r0,L,rag,*_) in E:
        if L not in w.blk:continue
        C=w.blk[L];s=w.unit*2**L;m=np.abs(C[:,0]-c[0])<r+band+rag;m&=np.abs(C[:,2]-c[2])<r+band+rag;C=C[m];I=np.floor(C[:,:3]/s).astype(int);d=np.linalg.norm(C[:,:3]-np.asarray(c),axis=1)+jit(I,L)*rag;lim=w.reach.get(L,1e4) if L<5 else 1e4
        k=(d>=r)&(d<r+band)&(d>=r0)&(d<lim);C,d,I=C[k],d[k],I[k]
        if not len(C):continue
        u=np.clip((r+band-d)/band,0,1);q=_dice[(I[:,0]*7919+I[:,1]*104729+I[:,2]*1299709)%200003];o.append(tumble(C,u,q,s,hop,spark))
    return np.concatenate(o) if o else np.zeros((0,20),np.float32)
def clear(c,cam,at,wide=.10,near=.34):
    """keep flying blocks off the lens, and out of the line between the lens and his face"""
    if not len(c):return c
    e=cam[:3];v=np.asarray(at)-e;L=np.linalg.norm(v);v=v/L;d=c[:,:3]-e;a=d@v;o=np.linalg.norm(d-a[:,None]*v,axis=1);return c[(np.linalg.norm(d,axis=1)>near)&~((a<L-.06)&(o<wide*(.35+.65*np.clip(a/L,0,1))+.02))]
PAL=np.array([[.02,.75,.70],[1.,.80,.05],[.45,.08,.85],[.95,.05,.05]])     # the crayons on the cover: teal, yellow, purple, red
def tumble(C,u,q,s,hop,spark):
    n=len(C);o=np.zeros((n,20),np.float32);k=1-u;up=np.sin(np.pi*np.clip(u,0,1)**.8)*hop*(.35+q[:,0]);o[:,:3]=C[:,:3]+(q[:,1:4]-.5)*(k*hop*.7)[:,None];o[:,1]+=up;a=k*(q[:,4]-.5)*5.;v=q[:,5:8]-.5;v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-6;K=np.zeros((n,3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-v[:,2],v[:,1],v[:,2],-v[:,0],-v[:,1],v[:,0]
    R=np.eye(3)+np.sin(a)[:,None,None]*K+(1-np.cos(a))[:,None,None]*(K@K);h=s*.4975*(.55+.45*np.clip(u*1.6,0,1));R=R*h[:,None,None];o[:,3:6]=R[:,:,0];o[:,6:9]=R[:,:,1];o[:,9:12]=R[:,:,2];o[:,12:15]=C[:,3:6];o[:,15:18]=C[:,6:9]*.55;o[:,18]=C[:,9]
    g=q[:,0]<spark;c=PAL[(q[g,1]*3.999).astype(int)];o[g,12:15]=c;o[g,15:18]=c*(1.6*k[g])[:,None];return o
# ---------------------------------------------------------------- the shots
WIDE=lambda k:look(mix((.13,1.38,4.41),(-.10,1.02,3.62),k),mix((-.48,.554,-.57),(-.60,.42,0.),k),mix(75,70,k))
class Shot:
    a=b=0.;spp=None;fps=FPS;ex=.92;name=''
    def __init__(s,w):s.w=w;s.setup()
    def setup(s):pass
    def quiet(s):w=s.w;W[0]=w;w.thing(0);w.thing(1);w.thing(2);w.crush([]);w.loose(None);w.lamps([]);w.mood('morning',**MORN);[w.gain(i,1.) for i in range(8)];w.gain(2,.55)
    def step(s,T):return T
    def draw(s,T):raise NotImplementedError
HEAL=-2       # a crush event with this size number heals instead
def healed(c,r,rag=.10):return [c,r,0.,HEAL,rag]
def lifting(w,E,c,r,band,high,spark=.06,most=26000):
    """the opposite of hopping: blocks let go of the ground where the healing passes, and fly up"""
    o=[]
    for (e,R,r0,L,rag,*_) in E:
        if L<0 or L not in w.blk:continue
        C=w.blk[L];s=w.unit*2**L;m=np.abs(C[:,0]-c[0])<r+band;m&=np.abs(C[:,2]-c[2])<r+band;C=C[m];I=np.floor(C[:,:3]/s).astype(int);j=jit(I,L);d=np.linalg.norm(C[:,:3]-np.asarray(c),axis=1)+(j-.5)*s;de=np.linalg.norm(C[:,:3]-np.asarray(e),axis=1)+j*rag;lim=w.reach.get(L,1e4) if L<5 else 1e4;k=(d>=r)&(d<r+band)&(de>=r0)&(de<lim)&(de<R);C,d,I=C[k],d[k],I[k]
        if not len(C):continue
        u=np.clip((r+band-d)/band,0,1);q=_dice[(I[:,0]*7919+I[:,1]*104729+I[:,2]*1299709)%200003];x=tumble(C,1-u*.9,q,s,0.,spark);x[:,1]+=(u**1.7*high*(.35+q[:,0]));x[:,0]+=(q[:,1]-.5)*u*high*.4;x[:,2]+=(q[:,2]-.5)*u*high*.4;x[:,3:12]*=(np.clip(1-u,0,1)**.55)[:,None];o.append(x)
    o=np.concatenate(o) if o else np.zeros((0,20),np.float32);return o if len(o)<=most else o[np.random.default_rng(1).choice(len(o),most,False)]
_S=sorted([(t,s) for k in('low','snap') for t,s,*_ in H['hits'][k]]);STRONG=[]
for _t,_s in _S:
    if STRONG and _t-STRONG[-1][0]<.09:STRONG[-1]=(STRONG[-1][0],STRONG[-1][1]+_s*.5)
    else:STRONG.append((_t,_s))
def strong(a,b,s=.7,gap=.2):
    o=[]
    for t,q in STRONG:
        if a<=t<b and q>=s and (not o or t-o[-1]>=gap):o.append(t)
    return o
_Y=[None]
def gy(x,z):
    if _Y[0] is None:_Y[0]=heights()
    return _Y[0](x,z)
def gd(x,z,up=0.):return np.array([x,gy(x,z)+up,z])
class Way:
    """a path over the ground: at(distance) gives the place and which way it goes"""
    def __init__(s,pts,wet=False):
        from scipy.interpolate import CubicSpline
        P=np.array(pts,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];C=CubicSpline(t,P);u=np.linspace(0,t[-1],600);s.P=C(u);s.S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=0),axis=1))];s.L=s.S[-1];s.wet=wet
    def xz(s,d):
        d=float(d);x=np.array([np.interp(d,s.S,s.P[:,0]),np.interp(d,s.S,s.P[:,1])])
        if d<0:x=s.P[0]+(s.P[0]-s.P[4])/np.linalg.norm(s.P[0]-s.P[4])*(-d)
        if d>s.L:x=s.P[-1]+(s.P[-1]-s.P[-5])/np.linalg.norm(s.P[-1]-s.P[-5])*(d-s.L)
        return x
    def at(s,d,soft=.10):
        a=s.xz(d);f=s.xz(d+.06)-s.xz(d-.06);y=np.mean([max(gy(*s.xz(d+q)),.026 if s.wet else -1) for q in(-soft,-soft/2,0,soft/2,soft)]);return np.array([a[0],y,a[1]]),math.atan2(f[0],f[1])
def tell(way,v,T,t0,every=.105,side=.075,r=.10,life=1.1,L=1,most=9):
    """footprints: blocks where he stepped, healing after a while. he runs along way at v metres a second from t0"""
    o=[];d=v*(T-t0);k=int(d/every)
    for i in range(k,max(k-60,-1),-1):
        u=(d-i*every)/v
        if u>life or u<0:break
        p,y=way.at(i*every);sd=side*(1 if i%2 else -1);c=p+np.array([math.cos(y)*sd,0,-math.sin(y)*sd]);q=min(u/.07,1)*(1-ss(life*.5,life,u));o.append([c,r*q,0.,L,w_rag(L),0.])
        if len(o)>=most:break
    return o
def w_rag(L):return UNIT*2**L*1.6
def gazeto(P,at,much=1.):
    """which way his eyes must turn to look at a place"""
    d=(np.asarray(at,float)-P.out(P.body((0,.196,.06))))@P.R/P.size**2@P.B;d/=np.linalg.norm(d)+1e-9;return (float(np.clip(math.asin(np.clip(d[0],-1,1))/.55,-1,1)*much),float(np.clip(math.asin(np.clip(d[1],-1,1))/.50,-1,1)*much))
def flutter(T,at,a=.03):return np.asarray(at,float)+a*np.array([math.sin(T*5.3)+.4*math.sin(T*11.7),math.sin(T*7.9+1)+.5*math.sin(T*15.1),math.cos(T*4.4)+.4*math.sin(T*9.3)])
def flap(T,f=6.5):return .42+.85*math.sin(2*math.pi*f*T)
_TEX={105:(1,1,1),106:(.52,.60,.33),107:(.93,.82,.75),108:(1,1,1)}
def dice_up(v,keep,u,hop=0.):
    """turn part of a moving thing (a vine) into blocks. keep(points) -> True where it stays real"""
    k=~keep(v[:,:3]);x=v[k]
    if not len(x):return np.zeros((0,20),np.float32)
    t=np.ones((len(x),3));m=x[:,11].astype(int)
    for a,c in _TEX.items():t[m==a]=c
    I=np.floor(x[:,:3]/u).astype(int);q,inv,n=np.unique(I,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel();o=np.zeros((len(q),20),np.float32);o[:,:3]=(q+.5)*u;o[:,3]=o[:,7]=o[:,11]=u*.4975;c=x[:,6:9]*t
    for j in range(3):o[:,12+j]=np.bincount(inv,c[:,j],len(q))/n
    o[:,18]=.4;return o
def cutf(v,f,keep):k=keep(v[:,:3]);return f[k[f].all(1)]
def cast(w):
    """the players"""
    if not hasattr(w,'moth'):from moth import Moth;from vine import Vine;w.moth=Moth(DATA);w.vine=Vine(DATA);w.real=Tr.Real()
    return w
def show(w,P=None,extra=(),glow=.55,lamp=.25,u=None,cam=None,near=.30,wide=.10,fog=0.,more=()):
    """put the block monster and any flying blocks in the picture"""
    o=[np.asarray(e,np.float32).reshape(-1,20) for e in extra]
    if cam is not None:o=[clear(e,cam,P.out(P.body((0,.185,.05))) if P is not None else cam[:3]+cam[9:12],wide if P is not None else 0.,near) for e in o]
    if P is not None:o.append(Tr.blocks(P,u or UNIT*P.size,glow=glow));w.lamps(([(p,r*P.size,np.array(c)*P.size**2,fog) for p,r,c,_ in Tr.lamps(P,lamp)] if lamp else [])+list(more))
    w.loose(np.concatenate(o) if o else None)
