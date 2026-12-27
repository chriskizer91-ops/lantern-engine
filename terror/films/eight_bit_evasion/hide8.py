"""the giant stands up with him on her head, and he hugs her much too fast (107.95 - 112.46). first gold light above, blue mist below"""
from clearing import *
from kit8 import _h
import terror as TR
_paint0,_eb0,_limbs0=TR._paint,FX._EB[0].copy(),TR.limbs
TALL=4.4                        # how big the mother is in these two pictures (she is 1.7 m to the tips of her ears)
# ---------------------------------------------------------------- small tools
def his_pupils(k):
    """his pupils k times as wide (1: as always)"""
    def make(j):
        old=_paint0(j)
        def paint(u):
            r=np.hypot(u[:,0],u[:,1]);th=np.arctan2(r,u[:,2]);t=np.interp(th,[0,.36*k,.80,3.2],[0,.36,.80,3.2]);q=np.sin(t)/np.maximum(r,1e-9);return old(np.stack([u[:,0]*q,u[:,1]*q,np.cos(t)],1))
        return paint
    TR._paint=make if k!=1 else _paint0
def _limbs(P):
    """his arms and legs as always, but a pose may say where an elbow is: P.elbow={1:(place in his own space, how much 0..1)}"""
    o=_limbs0(P)
    for i,(e,k) in getattr(P,'elbow',{}).items():j=2*i;p,*q=o[j];o[j]=([p[0],mix(p[1],e,k),p[2]],*q)
    return o
def happylids(P,k,low=.33,arch=.34,up=1.30):
    """his eyes when he is happy all through: the furry cheeks push the lower lids up into two arcs, no higher than the lower third of the eye, so that iris and pupil stay free. low: how far under the middle the edge stands (1: the bottom of the eye), arch: how much lower it is at the corners. k 0..1. goes with P.open=1 (then the ordinary lids are gone). gives (v,f) for things=[]"""
    if k<=.02:return np.zeros((0,12),np.float32),np.zeros((0,3),np.uint32)
    from terror import _cones,EYE,ER
    V,F,b=[],[],0;r=np.random.default_rng(12);h=math.pi/2;y0=1.05+(low-1.05)*k;edge=lambda B:np.arcsin(np.clip((y0+arch*np.sin(B)**2)/np.maximum(np.cos(B),.05),-1,.999));top=lambda B:0*B+h+(up-h)*k
    for E in EYE:
        for sg,lid in((1,top),(-1,edge)):
            g=np.linspace(-h,h,40);lim=lid(g);T_=np.linspace(0,1,14)[:,None];A_=lim+(h*1.24-lim)*T_;B_=np.broadcast_to(g,A_.shape);p=np.stack([np.sin(B_),sg*np.sin(A_)*np.cos(B_),np.cos(A_)*np.cos(B_)],-1).reshape(-1,3);thick=1.07-.035*np.repeat((1-T_[:,0])**5,40)[:,None];o=np.zeros((len(p),12),np.float32);o[:,:3]=P.out(p*thick@P.B.T*ER+P.body(E));o[:,3:6]=p@P.B.T@(P.R.T/P.size);o[:,6:9]=[.026,.018,.022];o[:,9]=.9;o[:,11]=15
            i=np.arange(13*40).reshape(13,40)[:,:-1].ravel();V.append(o);F.append(np.concatenate([np.stack([i,i+1,i+40],1),np.stack([i+1,i+41,i+40],1)])+b);b+=len(o)
            m=900;u,w,rn=r.random(m)**1.6,r.random(m),r.normal(size=(m,3));an=np.arcsin(np.clip(2*w-1,-.99,.99));l0=lid(an);th=l0+(h*1.22-l0)*u;p=np.stack([np.sin(an),sg*np.sin(th)*np.cos(an),np.cos(th)*np.cos(an)],-1);q=p@P.B.T*ER*1.05+P.body(E);d=(p*.34+A([0,sg*.85,0])+rn*.20)@P.B.T;d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,rn+.01);sd/=np.linalg.norm(sd,axis=1,keepdims=True);c=np.where(r.random(m)[:,None]<.55,A([.060,.045,.070]),A([.20,.105,.085]))          # the same hair as his coat; at the edge it stands a little over the eye, so the edge is soft
            o,f=_cones(q,d,sd,.007+.006*w,np.full(m,.00060),np.zeros((m,3)),np.tile(A([.020,.014,.020]),(m,1)),c,.32,15);o=o.astype(np.float32);o[:,3:6]=o[:,3:6]@(P.R.T/P.size);o[:,:3]=P.out(o[:,:3]);V.append(o);F.append(np.asarray(f)+b);b+=len(o)
    return np.concatenate(V),np.concatenate(F).astype(np.uint32)
def her_pupils(k):
    """her pupils k times as wide: big when she is curious, small when she is startled"""
    e=FX._EB[0];p=_eb0[:,:3].astype(float);r=np.hypot(p[:,0],p[:,1]);th=np.arctan2(r,p[:,2]);t=np.interp(th,[0,.49*k,.91,3.2],[0,.49,.91,3.2]);q=np.sin(t)/np.maximum(r,1e-9);e[:,6:9]=FX._iris(np.stack([p[:,0]*q,p[:,1]*q,np.cos(t)],1)) if k!=1 else _eb0[:,6:9]
def along(t,K):
    """a soft curve through (second, value), never beyond its points"""
    from scipy.interpolate import PchipInterpolator
    a,b=zip(*K);return float(PchipInterpolator(a,b)(min(max(t,a[0]),a[-1])))
def crown(m,at,yaw,fore,d,**k):return m.crown(at,yaw,fore=fore,**{a:b for a,b in d.items() if a!='level'},**k)
def bits(X,ang,L,W,H,col):
    """needles and leaves as thin little boards. X places, ang three turns, L W H half as long, wide and thick as they are"""
    n=len(X);c,s=np.cos(ang),np.sin(ang);o=np.zeros((n,20),np.float32);x=np.stack([c[:,1]*c[:,2],s[:,2],-s[:,1]*c[:,2]],1);z=np.stack([s[:,1]*c[:,0],s[:,0],c[:,1]*c[:,0]],1);z-=x*(x*z).sum(1,keepdims=True);z/=np.linalg.norm(z,axis=1,keepdims=True)+1e-9;y=np.cross(z,x);o[:,:3]=X;o[:,3:6]=x*L[:,None];o[:,6:9]=y*H[:,None];o[:,9:12]=z*W[:,None];o[:,12:15]=col;o[:,18]=.7;return o[L>2e-4]
BROWN,STRAW,LEAF,RED=A([.20,.085,.030]),A([.42,.24,.085]),A([.15,.26,.035]),A([.42,.12,.025])
def leaves(X,ang,L,col,bend=.35):
    """small pointed leaves, a little curled. X places, ang three turns, L half as long as they are. gives (v,f) for things=[]"""
    k=L>3e-4;X,ang,L,col=X[k],ang[k],L[k],col[k];n=len(X)
    if not n:return np.zeros((0,12),np.float32),np.zeros((0,3),np.uint32)
    u=np.linspace(-1,1,7);h=.42*np.sqrt(np.clip(1-u*u,0,1))*(1-.25*u);P=np.concatenate([np.stack([u,bend*u*u,0*u],1),np.stack([u,bend*u*u+.10*(h>0),h],1),np.stack([u,bend*u*u+.10*(h>0),-h],1)]);R=np.stack([rot(*q) for q in ang])
    V=np.zeros((n,21,12),np.float32);V[:,:,:3]=np.einsum('nij,kj->nki',R,P)*L[:,None,None]+X[:,None];V[:,:,3:6]=(R@A([0,1.,0]))[:,None];V[:,:,6:9]=(col[:,None]*np.where(np.arange(21)<7,.7,1.)[None,:,None]);V[:,:,9]=.6
    i=np.arange(6);f=np.concatenate([np.stack([i,i+1,i+7],1),np.stack([i+1,i+8,i+7],1),np.stack([i+1,i,i+14],1),np.stack([i+1,i+14,i+15],1)]);return V.reshape(-1,12),(f[None]+(np.arange(n)*21)[:,None,None]).reshape(-1,3).astype(np.uint32)
def falling(T,t0,P0,seed=0,late=.8,speed=.85,size=1.,out=None):
    """needles that trickle out of her fur: they start at the places P0 one after the other from t0 on, sink, sway and turn. out: the middle they are shaken away from"""
    n=len(P0);r=np.random.default_rng(seed);q=r.random((n,9));t=T-t0-late*q[:,0]**1.3;u=np.maximum(t,0);v=speed*(.7+.6*q[:,1]);y=v*(u-.13*(1-np.exp(-u/.13)));X=P0-np.stack([0*y,y,0*y],1)
    if out is not None:o=(P0-out)*A([1,0,1]);X=X+o/np.linalg.norm(o,axis=1,keepdims=True)*((.10+.55*q[:,8]**2)*(1-np.exp(-5*u)))[:,None]
    X[:,0]+=.02*np.sin(7*u*(.6+q[:,3])+6*q[:,4])*np.minimum(u*3,1);X[:,2]+=.02*np.cos(6*u*(.6+q[:,3])+6*q[:,5])*np.minimum(u*3,1)
    return bits(X,6.28*q[:,4:7]+(q[:,6:9]-.5)*A([9,14,9])*u[:,None],.026*(.6+.7*q[:,7])*size*(t>0),.0018*size+0*u,.0015*size+0*u,np.where((q[:,8]<.35)[:,None],BROWN,STRAW))
def sinking(T,t0,P0,seed=0,late=.8,speed=.5,size=1.):
    """the same for leaves, slower and swinging from side to side"""
    n=len(P0);r=np.random.default_rng(seed);q=r.random((n,9));t=T-t0-late*q[:,0]**1.3;u=np.maximum(t,0);y=speed*(.7+.6*q[:,1])*(u-.13*(1-np.exp(-u/.13)));p=4.5*u*(.7+.6*q[:,2])+6.28*q[:,3];k=np.minimum(u*3,1);X=P0-np.stack([0*y,y-.02*np.abs(np.sin(p))*k,0*y],1);X[:,0]+=.06*np.sin(p)*k;X[:,2]+=.04*np.cos(p*.8)*k
    return leaves(X,np.stack([6.28*q[:,4]+1.5*u,.7*np.cos(p),.9*np.cos(p+.6)],1),.026*(.7+.7*q[:,7])*size*(t>0),np.where((q[:,8]<.5)[:,None],LEAF,RED))
def aside(mesh,face,lens,r=.12):
    """leaves that would fly between the lens and his face give way a little and pass beside it. mesh: what leaves() gave (21 corners each), r: how much round his face stays free"""
    v,f=mesh;n=len(v)//21
    if not n:return mesh
    v=v.copy();q=v[:,:3].reshape(n,21,3).mean(1)-face;d=A(lens[:3])-face;d/=np.linalg.norm(d);t=q@d;o=q-t[:,None]*d;l=np.linalg.norm(o,axis=1);k=np.clip((t+.06)/.10,0,1);k=k*k*(3-2*k);v[:,:3]+=np.repeat((o/np.maximum(l,1e-6)[:,None]*(r*np.exp(-(l/r)**2)*k)[:,None]).astype(np.float32),21,0);return v,f
def aside_bits(o,face,lens,r=.10):
    """the same for needles (rows from bits())"""
    if not len(o):return o
    o=o.copy();q=o[:,:3]-face;d=A(lens[:3])-face;d/=np.linalg.norm(d);t=q@d;x=q-t[:,None]*d;l=np.linalg.norm(x,axis=1);k=np.clip((t+.06)/.10,0,1);o[:,:3]+=x/np.maximum(l,1e-6)[:,None]*(r*np.exp(-(l/r)**2)*k*k*(3-2*k))[:,None];return o
def branches(w):
    """the numbers of the faces of all branches of the dead tree behind (its trunk stays)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    st=w._stage;i=[i for i,q in enumerate(w.pieces) if q['piece']=='snag'][0];q=w.pieces[i];f=np.flatnonzero(w.facepiece==i);u,g=np.unique(st.F[f],return_inverse=True);X=st.P[u].astype(float);_,m=np.unique(np.round(X,4),axis=0,return_inverse=True);g=m.ravel()[g.reshape(-1,3)];n=g.max()+1;L=connected_components(coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),shape=(n,n)))[1]
    P=np.zeros((n,3));P[m.ravel()]=X;far=np.hypot(P[:,0]-q['x'],P[:,2]-q['z']);o=[]
    for k in np.unique(L):
        a=L==k;c=int((L[g[:,0]]==k).sum())
        if (P[a,1].min()>1.2 and far[a].max()>.70 and c<1000) or (c in(20,84) and P[a,1].max()>1.8):o.append(k)
    return f[np.isin(L[g[:,0]],o)]
def shade(w,at,far,r):
    """a round leaf that nobody sees: far metres from `at` toward the sun, r wide, so that no sun falls there"""
    d=A(list(w.S.sun));u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);v=np.cross(u,d);a=np.linspace(0,2*math.pi,25)[:-1];o=np.zeros((25,12),np.float32);o[0,:3]=at+d*far;o[1:,:3]=at+d*far+(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)*r;o[:,3:6]=d;o[:,6:9]=.02;o[:,9]=.9;i=np.arange(24);return o,np.stack([0*i,i+1,(i+1)%24+1],1).astype(np.uint32)
class Bare(Sway):
    """the moving plants, and the dead tree behind without its branches: one of them ended just at her mouth like a stick, others stood behind the heads like antlers"""
    def _riders(s,here,mark):super()._riders(here,mark);s.gone=np.r_[s.gone,branches(s.w)]
class Open(Sway):
    """the moving plants, and no dead tree at all: seen from low down its broken top stood behind his head like a crown"""
    def _riders(s,here,mark):super()._riders(here,mark);s.gone=np.r_[s.gone,np.flatnonzero(np.isin(s.w.facepiece,[i for i,q in enumerate(s.w.pieces) if q['piece']=='snag']))]
class Morning(Clearing):
    """first light, and the mother as tall as she is in these two pictures"""
    light,ex='first',LIT8['first']*.88
    def draw(s,T):
        m=s.w.mum;m.size=TALL;TR.limbs=_limbs
        try:return s.play(T)
        finally:m.size=BIG;TR.limbs=_limbs0;his_pupils(1);her_pupils(1)
    def mist(s,sig,fogh,col,sun=1.):q=s.w.q['sky'];s.w.mood('morning',**{**q,'sig':sig,'fogh':fogh,'fogc':col,'sunc':A(q['sunc'])*sun})
# ---------------------------------------------------------------- giant
GLOW=.45                        # how bright the mist shines behind him, so that he stands out dark
def shed(T,t0,P0,mid,side,seed=0,late=.10,out=1.1,up=.7,sink=(2.7,1.5),size=1.):
    """needles thrown off her fur: they start at the places P0 (nearly) together at t0, fly off to both sides of mid along `side` and a little away from us, never across her face, are slowed down by the air, sink and turn. sink: how fast on the left and on the right (on the left they would hang in the air just beside her head)"""
    n=len(P0);q=np.random.default_rng(seed).random((n,10));u=np.maximum(T-t0-late*q[:,0]**2,0);o=np.sign((P0-mid)@side)[:,None]*side-A([side[2],0,-side[0]])*-.12*(q[:,4:5]-.3);e=(1-np.exp(-5.*u))/5.
    v=o*(out*(.35+1.1*q[:,1]))[:,None]+A([0,1.,0])*(up*(.2+1.1*q[:,2]))[:,None]+(q[:,7:10]-.5)*A([.5,.3,.5])*out;X=P0+v*e[:,None];X[:,1]-=np.where(o[:,0]<0,*sink)*(.7+.6*q[:,3])*(u-.6*e);k=np.minimum(u*3,1)*.022;X[:,0]+=k*np.sin(7*u+6*q[:,4]);X[:,2]+=k*np.cos(6*u+6*q[:,5])
    return bits(X,6.28*q[:,4:7]+(q[:,7:10]-.5)*A([11,17,11])*(3*e+1.0*u)[:,None],.026*(.55+.75*q[:,6])*size*(u>0),.0019*size+0*u,.0017*size+0*u,np.where((q[:,8]<.25)[:,None],BROWN,STRAW)*2.1)
def swings(t,K):
    """to and fro without stopping: K = (second, how far) at every turning point"""
    if t<=K[0][0]:return K[0][1]
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b:return x+(y-x)*(.5-.5*math.cos(math.pi*(t-a)/(b-a)))
    return K[-1][1]
SHAKE=[(108.50,0.),(108.60,-.30),(108.70,.62),(108.81,-.72),(108.955,1.12),(109.07,-.62),(109.17,.26),(109.27,0.)]          # her head, from side to side: the first turn on 108.65, the big one on 108.94
def softer(mesh,k):
    """an animal whose pale fur (not the orange and not the black) throws back only k of the light, so that the sun does not burn it out"""
    v,f=mesh;v=v.copy();c=v[:,6:9];pale=np.clip((c[:,2]/np.maximum(c[:,0],1e-6)-.30)/.25,0,1)*np.clip(c[:,0]/.25,0,1);v[:,6:9]=c*(1-(1-k)*pale)[:,None];return v,f
class giant(Morning):
    "the red hill stands up and up: a giant fox in blue mist, and he sits between her ears in the first sun"
    name,a,b='giant',107.95,109.65
    PLANTS=[('foxglove',(.70,2.42),3,.17,.56),('foxglove',(1.26,2.16),4,.15,.60),('foxglove',(.08,2.15),3,.14,.60),('foxglove',(1.72,1.80),2,.12,.60)]          # tall flowers that reach no higher than her chest: (kind, place, how many, how far apart, size)
    def setup(s):
        w=s.w;m=w.mum;m.size=TALL;s.at=on(w,.72,1.55);s.yaw=.12;s.ex=LIT8['first']*.99;s.sway=Open(w,(.9,2.0),2.2,clumps=[clump(k,q,n=n,seed=i+3,wide=wd,size=z,curls=False) for i,(k,q,n,wd,z) in enumerate(s.PLANTS)],clear=[(1.69,2.47,.30)])
        v,_=m.pose(s.at,s.yaw,**s.her(108.42));x=v[:,:3]-s.at;r=np.random.default_rng(8);pick=lambda k,n:v[r.choice(np.flatnonzero(k),n,False),:3].astype(float);side=np.abs(x[:,0])
        s.back=pick((x[:,1]>.90)&(x[:,1]<1.30)&(side>.20)&(x[:,2]>-.35)&(x[:,2]<.15),260);s.all=pick((x[:,1]>.72)&(x[:,1]<1.62)&(side>.24)&(x[:,2]>-.15)&(x[:,2]<.42),560);s.leaf=pick((x[:,1]>.8)&(side>.40),30);s.all[:,1]-=.40*((s.all-s.at)@A([1,0,0])<0)          # on her right side they come from the shoulder, not from the head: the air beside her cheek stays clear
        z,_=m.pose(s.at,s.yaw,**s.her(108.65));z=z[:,:3];q=z-s.at;k=np.flatnonzero((q[:,1]>.78)&(q[:,1]<1.25)&((q[:,0]>.34)|(q[:,0]<-.22))&(q[:,2]>.30));s.head=z[r.choice(k,230,False)].astype(float)          # her cheeks at the first turn of the shake
        s.mid=s.at;s.side=A([.98,0,-.18]);s.sunny=crown(m,s.at,s.yaw,1.,s.her(109.))[0]-A([0,.10,0]);m.size=BIG          # where the sun comes through: his seat and her brow
    def her(s,t):
        """how she comes up: still rising fast at the cut, highest at 108.04, then only a breath lower, and from there taller and taller, very slowly"""
        low=min(max(108.04-t,0)/.11,1.)**2;soft=ss(108.045,108.20,t)-.45*ss(108.20,108.45,t);grow=(t-108.2)/1.4 if t>108.2 else 0.
        sh=lambda d:swings(t-d,SHAKE);v=(sh(-.02)-sh(.02))/.04*.05;e=ss(108.52,108.66,t)*(1-ss(109.02,109.26,t));look_=ss(109.24,109.32,t)
        op=float(np.interp(t,*zip((108.268,0),(108.300,.62),(108.332,1.04),(108.434,1.),(108.602,1.),(108.632,0)))) if t<108.9 else keys(t,(109.075,.0),(109.175,.95),(109.24,.84),(109.31,1.05,'hit'));sleepy=ss(108.22,108.29,t)*(1-ss(108.62,108.70,t))+ss(109.0,109.10,t)*(1-ss(109.17,109.28,t))          # one sleepy opening, then shut for the shake: picture by picture, never half shut for longer than one
        fk=float(np.interp(t,(109.40,109.465,109.50,109.535,109.58,109.62),(0,1,.40,-.20,.07,0)))          # one flick of the ear on our right, on 109.45
        return {**FX.STAND,'front':1.04-1.12*low-.035*soft+.030*grow-.05*fall(t,108.27,.07),'hip':1.02-1.05*low-.03*soft+.030*grow,'height':1+.035*grow,'neck':A([.16*sh(.03),-.10+.60*low+.05*soft-.05*grow]),'head':A([-.10+.40*sh(0),.20+.55*low+.05*soft+.05*fall(t,108.27,.08)+.10*e+.10*look_,.30*sh(.02)+.08*look_]),
            'twist':.22*sh(.05),'roll':.07*sh(.07),'ruffle':.10+.45*e+.15*fall(t,108.30,.12),'open':A([op,op]),'gaze':A([keys(t,(108.3,.10),(109.14,-.10),(109.31,.05)),keys(t,(108.23,.4),(108.32,.55),(108.45,.1),(109.14,.0),(109.31,1.10,'hit'))]),'brow':keys(t,(108.23,.1),(108.32,.7),(108.6,.1),(109.12,.10),(109.33,.5,'hit')),'browlift':keys(t,(108.23,0.),(108.30,.7),(108.6,.5),(109.2,.1),(109.33,.6,'hit')),'browtilt':-.45*look_+.75*sleepy,'soft':1.-ss(109.,109.1,t),'pupil':1+.25*look_,'wide':.55*look_+.25*fall(t,108.315,.10),
            'smile':keys(t,(108.1,.35),(108.3,.05),(109.2,.10),(109.45,.30)),'cheeks':.25*e,'ears':A([1,1.])*keys(t,(107.9,.35),(108.05,.10,'hit'),(108.20,-.12),(109.1,-.08),(109.32,-.12))+.40*A([max(v,0),max(-v,0)])+A([0,.75])*fk,'earturn':A([keys(t,(109.14,0.),(109.32,.40)),keys(t,(109.10,0.),(109.28,.40))+.8*fk]),'whiskers':1.,'plump':.45}
    def him(s,T):
        O=P_(squash=.99,hands=[(-.210,.215,.030),(.210,.215,.030)],feet=_h(.075,.0,.060),spike=1.05,lean=.02,smile=1.);O_=lambda **k:{**O,**{a:A(v,float) if np.ndim(v) else v for a,v in k.items()}}
        press=O_(squash=.80,hands=[(-.195,.070,.055),(.195,.070,.055)],smile=.2,spike=.8);air=O_(squash=1.12,hands=[(-.175,.285,.015),(.180,.275,.015)],feet=_h(.085,-.030,.050),smile=.2,spike=1.35,gaze=(0,-.3));plump=O_(squash=.76,hands=[(-.200,.090,.050),(.200,.090,.050)],gaze=(0,-.2));tada=O_(squash=1.04,hands=[(-.200,.265,.025),(.200,.265,.025)],smile=1.)
        hold=O_(squash=.80,hands=[(-.150,.030,.085),(.150,.030,.085)],feet=_h(.095,.0,.060),smile=-.5,spike=1.15,gaze=(.05,-.3),lean=.10)
        a_=O_(squash=.96,tilt=-.44,hands=[(-.200,.265,.020),(.195,.045,.055)],smile=-.3,gaze=(.55,-.35),spike=1.15);b_=O_(tilt=.12,gaze=(.1,-.6),smile=.3,hands=[(-.200,.130,.040),(.200,.150,.040)]);c_=O_(tilt=.38,lean=.22,hands=[(-.195,.045,.070),(.200,.265,.0)],gaze=(-.05,-.9),smile=.2,spike=1.1);d_=O_(tilt=.02,lean=.30,hands=[(-.150,.075,.105),(.150,.075,.105)],gaze=(.1,-1.),smile=.9,spike=.95)
        d=keys(T,(107.97,press),(108.10,air,'out'),(108.20,air),(108.275,plump,'line'),(108.37,tada,'out'),(108.47,O_(gaze=(.65,-.15))),(108.56,O_(gaze=(.5,-.1),squash=.95)),(108.64,hold,'out'),(109.02,hold),(109.15,a_,'hit'),(109.29,b_),(109.38,b_),(109.46,c_,'hit'),(109.60,d_),(109.65,d_))
        sh=lambda x:swings(T-x,SHAKE);v=(sh(.0)-sh(.05))/.05*.05;d['tilt']=d['tilt']-.42*v+settle(T,109.16,.07,3.2,.10)+settle(T,109.47,.06,3.2,.10);h=A(d['hands']).copy();h[:,1]+=.055*np.abs(v)+A([1,-1])*.05*v;d['hands']=h
        return alive(d,T,.6,1.7)
    def play(s,T):
        w=s.w;m=w.mum;fn=s.her;d=FX.living(FX.lag(fn,T),T,.6,seed=2,blink=False);P=FX.ride(posed(s.him(T),A([0,0,0]),0.),crown(m,s.at,s.yaw,1.,d,deep=0.));u=(T-108.15)/(.135 if T<108.15 else .125);P.at=P.at+P.R@A([0,.035,.02])+A([0,.085*max(1-u*u,0),0])          # thrown up when she stops, highest on 108.15, and down again between her ears before she opens her eyes
        s.mist(s.FOG[0],s.FOG[1],(.23,.265,.47),keys(T,(108.2,1.7),(108.75,1.40)));g=s.sunny.copy();r=keys(T,(107.95,.36),(108.10,.58),(108.55,.60),(109.1,.80));g[1]=min(g[1],crown(m,s.at,s.yaw,1.,fn(T))[0][1]-.10)          # the sun is on her head from the first picture on
        N=[shed(T,108.262,s.back,s.mid,s.side,3,.02,5.0,4.6,size=1.35),shed(T,108.612,s.head,s.mid,s.side,4,.07,3.8,2.4,size=1.05),shed(T,108.90,s.all,s.mid,s.side,5,.13,2.7,2.4,size=1.0)]
        s.show(T,P,far=[softer(m.pose(s.at,s.yaw,**d),s.CREAM),s.sway.mesh(T,wind=.25)],things=[sinking(T,108.62,s.leaf,5,size=1.05)],loose=N,key=.22,keyc=(1.1,1.,.95),more=[(P.at+A([.1,.25,-1.5]),.4,A([1.,.84,.70])*GLOW,1.),(s.at+A([-.80,1.45,.95]),.12,A([1.2,.85,.5])*.20,0.)],gaps=[((g[0]+.9*max(r-.58,0),g[2]),g[1]-w.y(g[0],g[2])+.5*max(r-.58,0),r,.25),s.PINK])
        return s.eye(T)
    CREAM=.62          # how much of its brightness her pale fur keeps in the full sun
    PINK=((1.42,2.02),.55,.40,.3)          # a second small patch of sun, on the flowers at her chest
    FOG=(.13,.8);E=((1.30,3.64,.04),(.85,1.555,1.5),57)
    def eye(s,T):
        """from low between the flowers, looking up along her, and slowly coming up and nearer. he is half as wide again as from far away"""
        w=s.w;u=(T-s.a)/(s.b-s.a);e,t,f=s.E;return cam(on(w,e[0],e[1]-.10*u,e[2]+.05*u),A([t[0],w.y(SX,SZ)+t[1]+.06*u,t[2]]),f,T,hand=.25,lens=.0016)
# ---------------------------------------------------------------- love
def onhead(o,P,q):
    """he belongs to her head: P was posed at the origin, q is his place seen from the middle of her head (x to her left, y up, z to her nose, in the cub's metres)"""
    F=o.Y@o.Rh;P.at=o.out(o.hw(A(q,float)))+F@P.at;P.R=F@P.R;return P
def whirl(T,t0,P0,go,seed=0,fast=3.4,sink=.6,size=1.,leaf=False):
    """what she tears along with her: starts at P0, flies after her (go: which way she went), is slowed down by the air, turns in a ring and sinks"""
    n=len(P0);r=np.random.default_rng(seed);q=r.random((n,10));u=np.maximum(T-t0-.13*q[:,0],0);e=(1-np.exp(-4.2*u))/4.2;v=go*(fast*(.15+q[:,1]))[:,None]+r.normal(size=(n,3))*A([.45,.6,.45])+A([0,1.1,0])*q[:,2:3];X=P0+v*e[:,None];X[:,1]-=sink*(.6+.8*q[:,3])*(u-e)
    p=(5+5*q[:,4])*u+6.28*q[:,5];k=np.minimum(u*4,1)*(.05+.10*q[:,6]);X[:,0]+=k*(np.sin(p)-np.sin(6.28*q[:,5]));X[:,2]+=k*(np.cos(p)-np.cos(6.28*q[:,5]));X[:,1]+=.4*k*np.sin(p*.7)
    a=6.28*q[:,4:7]+(q[:,7:10]-.5)*A([10,16,10])*(e*3+u*.35)[:,None];on_=(u>0)
    if leaf:return leaves(X,a,.027*(.7+.7*q[:,7])*size*on_,np.where((q[:,8]<.45)[:,None],LEAF,RED))
    return bits(X,a,.024*(.6+.7*q[:,7])*size*on_,.0017*size+0*u,.0014*size+0*u,np.where((q[:,8]<.35)[:,None],BROWN,STRAW))
def calmer(T,n,seed):
    """after 112.47 (only in the sample) four of five leaves get smaller, one after the other, until the air round him is quiet"""
    q=np.random.default_rng(seed).random((n,2));k=np.clip((T-112.47-.42*q[:,1])/.30,0,1);return 1-(q[:,0]<.8)*k*k*(3-2*k)
AWAY=111.795                     # from here on her head is out of his arms
LEAVES=111.868                   # and from here on what she tears along flies after her
NOW=FX.K_(**{**FX.CURIOUS,'wide':.60,'browtilt':-1.0,'browlift':.8});EEK=FX.K_(**{**FX.STARTLED,'pupil':.75,'wide':.80,'browlift':1.,'browtilt':1.,'brow':.8,'ears':.80,'ruffle':.75,'cheeks':.10,'jaw':.33,'smile':0.})          # her two faces: what is he doing there? and: somebody hugs me! (startled and shy, not horrified: the pupil 57 of 100 of what it was, the inner ends of the brows up, a small open mouth)
def squinting(m,o,c,oh=0.):
    """her eyes turn toward each other by c (radians), to look at something on her own nose. oh 0..1: her mouth gets small and round, its corners no longer go up"""
    w,hw=o.wide,o.hw;o.wide=(w[0]-c,w[1]-c)
    def small(p):
        p=np.array(p,float);x,y,z=p[...,0],p[...,1],p[...,2];k=oh*np.clip((-.0265-y)/.005,0,1)*np.clip((z-.02)/.02,0,1);on=lambda x,y:np.maximum(FX._snout(x,y),FX._skull(x,y));X=x*(1-OH[0]*k);Y=y-OH[1]*k*np.clip(np.abs(x)/.031,0,1)**2
        return hw(np.stack([X,Y,z+on(X,Y)-on(x,y)],-1))
    if oh>0:o.hw=small
    try:return FX._face(m,o)
    finally:o.hw=hw
OH=(.46,.004)          # how much narrower, and how much lower at the corners
class love(Morning):
    "he looks into the giant's eye, hugs her with everything he has, she jumps with fright and he hugs nothing"
    name,a,b='love',109.65,113.35 if os.environ.get('SAMPLE') else 112.46          # SAMPLE: the piece we show ends a little later, on his face
    AZ,FAR,FOV=.32,1.75,48
    NEST=(.46,2.22)          # here he lands: (x,z), with heather behind him and lower heather in front
    PLANTS=[('heather',(.22,1.30),4,.11,1.),('heather',(.66,1.04),4,.11,1.),('heather',(-.45,1.27),4,.11,1.),('fern',(-.12,1.33),4,.11,.55),('fern',(.90,.84),4,.11,.55),
            ('heather',(NEST[0]-.06,NEST[1]-.20),6,.20,.95),('heather',(NEST[0]+.34,NEST[1]-.10),5,.16,.85),('heather',(NEST[0]-.40,NEST[1]-.06),5,.16,.85),('heather',(NEST[0]+.02,NEST[1]+.13),6,.20,.85)]          # (kind, place, how many, how far apart, size)
    HUG=dict(q=(-.042,-.039,.104),yaw=.75,pitch=.15,roll=.12,squash=.95,feet=_h(.062,-.005,.030),spike=1.,open=1.,smile=1.6,gaze=(.10,.10))          # beside her nose, small and further out than her cheek: air behind his back, and her other eye looks out over his quills
    HOLD=((-.026,-.030,.076),(.013,.020,.127))          # where his two hands lie on her muzzle (in her head: x to her left, y up, z to her nose): one round the far side, one on top of the bridge of her nose, where its pale claws lie on the orange fur
    ELBOW=(-.004,.033,.106)          # the elbow of that near arm stands over the bridge
    LIFT,LONG=.16,.05          # the claws lie on her fur, not in it, and are a little longer while he hugs
    EDGE,EDGEC=(-.004,.056,.146),A([.9,1.,1.15])*.36          # a small light over that arm (place in her head): a thin bright edge along it
    def setup(s):
        w=s.w;m=w.mum;m.size=TALL;s.at=on(w,.72,1.55);s.yaw=-.24;az=s.AZ;s.sway=Bare(w,(-.1,.9),2.4,clumps=[clump(k,q,n=n,seed=i+3,wide=wd,size=z,curls=False) for i,(k,q,n,wd,z) in enumerate(s.PLANTS)]);s.d=A([math.sin(az),0,math.cos(az)]);s.right=A([math.cos(az),0,-math.sin(az)]);s.go=s.right
        k=s.her(110.2);a,y=k.pop('at'),k.pop('yaw');o=m._rig(a,y,**k);s.c0=o.out(o.hw(A([0,.030,.065])));s.lens=s.c0+s.d*s.FAR-A([0,.20,0]);v,_=m.pose(a,y,**k);m.size=BIG
        x=v[:,:3]-s.c0;j=np.flatnonzero((x@s.d<.35)&(x@s.d>-.8)&(x[:,1]>-.75));r=np.random.default_rng(4);q=v[r.choice(j,260,False),:3].astype(float);s.src,s.src2=q[:190],q[190:]
        r=np.random.default_rng(6);n=26;s.low=s.c0+s.right*r.uniform(-.7,.7,16)[:,None]-s.d*r.uniform(-.25,.45,16)[:,None]+A([0,1,0])*r.uniform(-.25,.30,16)[:,None];s.top=s.c0+s.right*r.uniform(-.75,.75,n)[:,None]-s.d*r.uniform(-.15,.8,n)[:,None]+A([0,1,0])*r.uniform(.40,.62,n)[:,None]
    HEAD=[(111.667,-.06),(111.70,.06),(111.7333,.36),(111.7667,.92),(111.80,1.52),(111.8333,2.10),(111.8667,2.45),(111.90,2.62),(111.96,2.70)]          # which way her nose points (in the world; the lens stands at .32, exactly from the side is 1.89): further round in every picture, seen from the side on 111.767, then away
    BODY=[(111.7333,0.),(111.7667,.05),(111.80,.18),(111.8333,.50),(111.8667,1.0),(111.90,1.42),(111.9333,1.70),(111.9667,1.86),(112.02,1.95)]          # how far her body is round: two pictures after the head
    JUMP=[(111.7333,0.),(111.7667,-.06),(111.80,-.15),(111.8333,-.06),(111.8667,.42),(111.90,1.20),(111.9333,2.10),(111.9667,3.10),(112.0,4.3),(112.03,5.6)]          # how far she has jumped, metres: the tail is out of the picture on 111.967, with the big sound
    BACK=[(111.70,0.),(111.7333,.05),(111.7667,.20),(111.80,.42),(111.8333,.60),(111.8667,.68)]          # and before that she starts back from him, metres
    def away(s,t):return along(t,s.JUMP),along(t,s.BODY)          # one jump: she whirls round on the spot and is off to the right, the tail last
    def her(s,t,turned=True):
        """turned=False: the same without the turn of her head, for him who hangs on it: her nose slips out of his arms"""
        fr=ss(111.245,111.365,t);dn=keys(t,(111.665,0.),(111.775,1.,'soft'),(111.84,0.));x,rd=s.away(t);up=ss(111.785,111.87,t);hug=fall(t,110.95,.13);tr=fr*math.sin(2*math.pi*11*t)*(1-ss(111.67,111.72,t));lk=ss(109.84,109.955,t);on_=ss(110.93,111.01,t);go=ss(111.675,111.725,t)          # lk: her eyes on his. on_: he hangs on her nose. go: ears and eye lead the way out
        op=keys(t,(109.65,1.),(109.72,1.),(109.77,.0),(109.82,.0),(109.90,1.),(110.92,1.),(110.965,.90,'hit'),(111.05,1.))*(1-ss(111.803,111.830,t));face={n:NOW[n]*(1-fr)+EEK[n]*fr for n in('wide','pupil','brow','browlift','browtilt','smile','cheeks','ears','earturn','ruffle','jaw')}
        turn=ss(110.095,110.165,t)          # her near ear turns to him on the push at 110.148
        face['ears']=face['ears']+A([0,.24])*turn*(1-on_)*(1-fr);face['earturn']=face['earturn']+A([.05*turn,-.62*turn-.18*settle(t,110.16,1.,5.,.10)])*(1-fr);face['ruffle']+=.05;face['browtilt']+=.75*on_*(1-fr);face['ears']=face['ears']-.13*fr+A([.10,.35])*go;face['wide']=max(face['wide'],.66*on_)
        yaw=s.yaw+rd;lead=along(t,s.HEAD)-along(0,s.HEAD)-rd if turned else 0.
        return dict(at=s.at+s.go*x-s.d*(along(t,s.BACK) if turned else 0.)+A([0,.30*math.sin(math.pi*min(max(x,0.)/3.,1.)),0]),yaw=yaw,**{**FX.STAND,**face,'plump':.40,'front':1-.05*hug-.24*dn+.05*fr*(1-up),'hip':1-.36*dn,'shift':A([0,-.026*dn]),'pitch':-.12*up,'stretch':1+.12*up,'free':A([1,1,1,1.])*up,'paws':A([(-.01,.03,.08),(.01,.03,.08),(0,.02,-.03),(0,.02,-.03)])*up,
            'neck':A([.02*fr+.15*lead,.05-.16*fr*(1-up)+.15*dn-.05*up]),
            'head':A([keys(t,(110.0,.04),(110.4,.08),(110.95,.08),(111.05,.12),(111.24,.12),(111.33,.16))+.012*tr+.85*lead,.14+keys(t,(109.65,.02),(109.95,-.05),(110.80,-.04),(110.88,-.07),(110.965,.12,'hit'),(111.14,.03),(111.24,.03),(111.34,-.02))-.10*up,keys(t,(109.95,0.),(110.35,.12),(110.86,.11),(110.97,-.04,'hit'),(111.2,.03),(111.33,.0))]),
            'open':A([op,op]),'gaze':A([mix(mix(mix(mix(.05,.25,lk),-.30,on_),1.1,go),-.45,ss(111.725,111.765,t)),mix(mix(mix(.55,1.02,lk),-.15,on_),.05,go)]),'tail':-.7+.65*up,'tailcurl':1.5-1.3*up,'tailfull':.7,'whiskers':1.})
    def him(s,T):
        B=P_(squash=.98,hands=[(-.115,.080,.105),(.115,.080,.105)],feet=_h(.080,0,.020),smile=.9,spike=.9,open=1.);Q=lambda q,**k:{**B,'q':A(q,float),**{a:A(v,float) if np.ndim(v) else v for a,v in k.items()}}
        top=Q((.012,.070,.044),yaw=.40,pitch=.22,gaze=(.0,-.5));bow=Q((.015,.049,.068),yaw=.78,pitch=.80,roll=.10,gaze=(.12,-.24),hands=[(-.120,.095,.085),(.120,.095,.085)]);bow2={**bow,'roll':.17};near_=Q((.016,.046,.072),yaw=.80,pitch=.88,roll=-.20,gaze=(.12,-.16),hands=[(-.125,.110,.070),(.125,.110,.070)])
        wide_=Q((.013,.058,.061),yaw=.78,pitch=.50,squash=1.06,hands=[(-.205,.205,.055),(.205,.205,.055)],spike=1.1,smile=1.,gaze=(.05,-.85));back_=Q((.010,.062,.050),yaw=.76,pitch=.10,squash=.84,hands=[(-.215,.245,-.010),(.215,.245,-.010)],spike=1.2,smile=1.,gaze=(.05,-.9))
        fly=Q((.000,.044,.086),yaw=.88,pitch=1.05,roll=.10,squash=1.12,hands=[(-.085,.200,.165),(.105,.200,.165)],feet=_h(.060,-.030,-.020),spike=1.25,smile=1.,gaze=(.05,-.2));H=Q(**{**s.HUG,'hands':[(-.06,.05,.13),(.10,.09,.13)]});snug={**H,'roll':H['roll']+.10}
        return keys(T,(109.72,top),(109.944,bow,'hit'),(110.245,bow2),(110.325,near_),(110.47,near_),(110.62,wide_,'out'),(110.72,wide_),(110.79,back_),(110.875,fly,'line'),(110.95,{**H,'squash':.78},'line'),(111.05,H,'out'),(111.18,snug),(111.34,H),(111.52,snug),(111.70,H))
    def holding(s,P,o,k):
        """his hands lie on her muzzle, as far as his arms reach"""
        if k<=0:return
        own=lambda x:(o.out(o.hw(A(x)))-P.at)@P.R/P.size**2
        for i,x in enumerate(s.HOLD):h=own(x);a=P.body([(-1,1)[i]*.070,.155,.018]);v=h-a;l=np.linalg.norm(v);P.hands[i]=mix(P.hands[i],a+v*min(1.,.225/l),k)
        P.elbow={1:(own(s.ELBOW),k)}
    def play(s,T):
        w=s.w;m=w.mum;fn=s.her;far=[];his_pupils(1-.14*ss(109.98,110.22,T)+.62*ss(110.265,110.335,T)-.20*ss(110.80,110.95,T)-.56*ss(111.90,111.97,T)+.38*ss(112.79,112.92,T))          # on 110.30 they jump from a little small to nearly half as wide again
        if s.away(T)[0]<4.7:
            d=FX.living(FX.lag(fn,T,1.-.6*ss(111.74,111.80,T)),T,.4 if T<111.25 else 0.,seed=5,blink=False);at,yaw=d.pop('at'),d.pop('yaw');c=.21*ss(110.96,111.04,T);oh=ss(111.245,111.365,T);m._face=lambda o:squinting(m,o,c,oh)
            try:far=[m.pose(at,yaw,**d)]
            finally:del m._face
        k=fn(min(T,AWAY),turned=False);a,y=k.pop('at'),k.pop('yaw');o=m._rig(a,y,**k);h=alive({**(p:=s.him(T)),'open':.4},T,.5,1.6);h['open']=p['open'];q=h['q']
        if T>AWAY:e=ss(111.90,111.97,T);h['open']=mix(h['open'],1.,e);h['smile']=mix(1.,-.8,e);h['spike']=1.+.35*e;h['roll']=h['roll']*(1-.45*e);h['gaze']=mix(mix(h['gaze'],(.70,.10),e),(.25,-.75),ss(111.985,112.03,T));h['squash']=h['squash']-.05*fall(T,111.87,.06);h['feet']=mix(h['feet'],_h(.095,-.02,.06),e)          # arms round nothing. then he finds out, then he drops
        P=onhead(o,posed(h,A([0,0,0]),h['yaw']),q);hk=ss(110.89,110.95,T)*(1-ss(111.695,111.750,T));s.holding(P,o,hk)
        if T>AWAY:u=ss(111.995,112.09,T);P.hands=[mix(x,y,u)+A([g*.32*u*(1-u),0,0]) for x,y,g in zip(P.hands,_h(.17,.26,.04),(-1,1))]          # up they go, round the outside, not past his mouth
        joy=ss(110.925,111.0,T)*(1-ss(111.90,111.965,T))*(1+.12*ss(111.08,111.18,T)*(1-ss(111.27,111.34,T)))
        f=min(max(T-111.95,0.)/.222,1.)**2.6;P.at=P.at+s.go*.07*ss(AWAY,111.90,T);P.at[[0,2]]=mix(P.at[[0,2]],s.NEST,ss(111.98,112.14,T));P.at[1]=mix(P.at[1],w.y(*s.NEST)+s.UP-.42,f)          # he hangs there with his arms round nothing until 112.03, and is down behind the heather on 112.15
        if T>112.16:P=s.peeking(T)
        face=np.mean([P.out(P.body(E)) for E in TR.EYE],0)-A([0,.03,0]);s.mist(.10,.5,(.25,.275,.47));c=s.c0;sun_=.62*(1-ss(111.80,112.10,T));R=[shake(s.at[0],s.at[2],r=.3,strength=.5,at=112.22,ticks=(0,)),shake(*s.NEST,r=.34,strength=2.2,at=112.14,ticks=(0,.06))]
        N=whirl(T,LEAVES,s.src,s.go,2,size=calmer(T,len(s.src),31))
        s.show(T,P,claws=[s.LIFT*hk]*6 if hk>0 else None,long=1+s.LONG*hk,far=[*far,shade(w,A(s.HILLTOP),s.SHADE[0],max(s.SHADE[1]*ss(111.80,111.93,T),1e-4)),s.sway.mesh(T,wind=.25,shakes=R,push=s.room,soft=.022)],things=[happylids(P,joy),*[aside(x,face,s.eye(T)) for x in(whirl(T,LEAVES,s.src2,s.go,11,leaf=True,size=calmer(T,len(s.src2),32)),sinking(T,111.90,s.top,7,late=.25,speed=1.0,size=1.1*calmer(T,len(s.top),33)),sinking(T,111.93,s.low,8,late=.12,speed=.75,size=calmer(T,len(s.low),34)))]],loose=[N if T<112.16 else aside_bits(N,face,s.eye(T))],gaps=[((c[0],c[2]),c[1]-w.y(c[0],c[2])+.1,max(sun_,.01),.25)],key=.20,keyc=(1.1,1.,.95),more=[*s.sunalong(T),(c-s.right*.62+s.d*1.05+A([0,.30,0]),.14,A([1.25,.95,.72])*s.WARM*ss(110.6,110.95,T)*(1-ss(111.80,112.05,T)),0.),*s.hugged(T,P,o),*s.sunon(T,P)])
        return s.eye(T)
    def sunalong(s,T):
        """the patch of sun is small: this keeps the same gold on her until she is out of the picture"""
        x,_=s.away(T);k=ss(111.80,111.86,T)*(1-ss(111.93,112.00,T))*s.GOLD;b=s.at+s.right*x+A([0,1.0,0])
        return [(b+s.d*1.15+s.right*(.25-dx)+A([0,.75,0]),.25,A([1.35,1.,.62])*k,0.) for dx in(0.,.9)] if k>0 else []
    def room(s,t):
        """the heather in front leaves his eyes free"""
        return [view(P_e,s.eye(t),r=.085) for P_e in [np.mean([s.peeking(t).out(s.peeking(t).body(E)) for E in TR.EYE],0)]] if t>112.24 else []
    def peeking(s,T):
        """up out of the heather: quills and two round eyes, looking after her. from out of sight at 112.275 to a little too high at 112.304, then he settles. after 112.46 (only in the sample) his eyes play the little tune: after her, the other way, at us, a small sigh in his quills, one slow blink on 113.14"""
        d=P_(squash=1.04,hands=_h(.13,.06,.06),feet=_h(.08,0,.04),spike=1.5,smile=-.6,gaze=(.75,.12),yaw=.62,tilt=-.06);u=ss(112.262,112.318,T);d['squash']+=.10*fall(T,112.31,.05)
        if T>112.42:
            d['spike']=1.5+.25*fall(T,112.46,.10)-.38*ss(112.80,112.90,T)-.32*ss(112.95,113.10,T);d['squash']-=.05*ss(112.80,112.95,T)+.03*ss(112.95,113.15,T);d['yaw']=keys(T,(112.44,.62),(112.50,.74,'out'),(112.62,.74),(112.70,.20,'out'),(112.79,.20),(112.87,s.TOUS,'out'));d['tilt']=keys(T,(112.44,-.06),(112.52,-.10),(112.70,.07,'out'),(112.80,.07),(112.90,-.03,'out'),(113.3,-.06));d['smile']=-.6-.2*ss(112.80,112.95,T)
        d=alive({**d,'open':.4},T,.5,1.6);d['open']=1.-.70*ss(113.07,113.145,T)*(1-ss(113.185,113.29,T))-.04*ss(112.95,113.10,T)
        P=posed(d,on(s.w,*s.NEST,s.UP-.42*(1-u)+.035*settle(T,112.325,1.,4.,.06)),d['yaw'])
        if T>112.42:g=A(P.gaze,float);us=A(gazeto(P,s.eye(T)[:3]+A([0,.10,0])),float);k=lambda a,b:ss(a,b,T);P.gaze=tuple(mix(mix(mix(g,A([1.05,.16]),k(112.43,112.48)),A([-.95,.10]),k(112.615,112.665)),us,k(112.775,112.825)))
        return P
    TOUS=.38          # so far he turns his face to us at the end
    UP=.20
    def sunon(s,T,P):
        """the gap in the leaves closes when she is gone, so that the brown hill behind stays in its shade. this keeps the first sun on him"""
        k=ss(111.82,111.98,T)*(1+.9*(1-ss(112.16,112.27,T)));m=P.out(P.body((0,.13,0)));return [(m+s.d*.75+s.right*.42+A([0,.28,0]),.10,A([1.35,1.05,.72])*s.HIS*k,0.),(m-s.d*.42+s.right*.10+A([0,.36,0]),.08,A([1.3,1.05,.80])*s.HIS*.12*ss(111.92,112.05,T),0.)] if k>0 else []
    HIS=8.
    HILLTOP,SHADE=(-.12,1.10,.60),(2.7,.46)          # the brown hill behind stays dull: a leaf far outside the picture stands between it and the sun
    def hugged(s,T,P,o):
        """two small lights for the hug: one from the front, low, so that her fur between his mouth and her nose stays orange where his arm would throw a shadow on it, and one behind his back, a rim round the small dark one"""
        k=ss(110.86,110.97,T)*(1-ss(111.72,111.90,T));n=o.out(o.hw(A([.002,-.004,.100])));m=P.out(P.body((0,.15,0)))
        return [(n+s.d*s.FRONT[0]-s.right*s.FRONT[1]+A([0,s.FRONT[2],0]),.10,A(s.FRONTC)*k,0.),(m-s.right*s.RIM[0]-s.d*s.RIM[1]+A([0,s.RIM[2],0]),.07,A(s.RIMC)*k,0.),(o.out(o.hw(A(s.EDGE))),.05,s.EDGEC*k*(1-ss(111.69,111.74,T)),0.)] if k>0 else []
    FRONT,FRONTC,RIM,RIMC=(.50,.12,-.10),A([.95,1.05,.55])*.6,(.24,.26,.03),A([.95,1.0,1.2])*1.4
    GOLD=9.;WARM=.8          # (WARM: a little light of his own on his face while he hugs, so that the dark ball stands out from the blue wood)
    def eye(s,T):
        c=s.c0;z=keys(T,(109.9,1.),(111.2,.90),(111.75,.87));t=keys(T,(110.10,.075),(110.72,.085),(111.00,-.02,'hit'),(111.975,-.02),(112.165,-.55),(112.46,-.58),(113.4,-.585));return cam(c+(s.lens-c)*z,c+A([0,t,0]),s.FOV,T,hand=.15,lens=.0024,focus=1.55*z)
ALL=[giant,love]
BLOW=[(107.95,.02,3),(110.95,.015,2),(111.78,.012,3)]
SOFT=[(111.70,111.75,.15),(111.755,111.815,.10),(111.82,111.95,.2)]           # her turn and leap: a little of the picture before stays in each picture, like motion blur (very little where her face goes by: her pupils would show twice)
