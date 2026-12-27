"""the clearing of "You Can't See Me": where everybody stands, the home camera, the red hill that is a fox, the one blade of grass. every shot in wood C builds on this.
   from clearing import *        (kit8 comes along; fox is FX, smallones is Q)"""
from kit8 import *
from kit8 import _h
import fox as FX,smallones as Q
from sway import Sway,clump,shake,runs,peep,body,view,behind,breathing,blade,pinch,grip
SX,SZ=SEAT                      # the blade of grass stands here
# ---------------------------------------------------------------- where everybody is, (x,z)
BLADE=(SX,SZ);HIM=(SX+.18,SZ+.02)                     # he stands one step to the right of the blade when he says hello
PERCH=(SX-.335,SZ+.45)          # the bird's cushion of moss, big at the left edge of the home picture
TOAD=(SX+.270,SZ+.35)           # the snail's red toadstool cap, bottom right
DEN=(SX-.42,1.25);DENYAW=-2.5;BIG=3.3            # the red hill: the mother asleep with her back to us
FERN=(SX+.62,SZ-.42)            # the big fern the cub likes
LIT8=dict(late=.80,first=.92,pale=.80,fresh=.78,moon=1.,day=.8)               # Shot.ex for each light
GAPS8=dict(late=[((SX-.05,SZ+.1),0,1.05),((.52,1.50),.24,.62)],first=[((SX,SZ-.1),0,.35),((SX-.5,1.2),.75,1.0)],pale=[((SX,SZ-.1),0,.8),((SX-.5,1.4),.3,1.3)],fresh=[((SX,SZ-.1),0,.8),((SX-.5,1.4),.3,1.1)],moon=[((.2,2.2),0,1.8)],day=[((.4,2.2),0,2.4)])
def on(w,x,z,up=0.):return A([x,w.y(x,z)+up,z])
# ---------------------------------------------------------------- the home camera: the same picture five times (0:00, 0:12, 1:52, 1:57, 2:40)
def homeeye(w):return A([SX-.06,w.y(SX,SZ)+.25,SZ+1.42])
def home(w,T=0.,focus=1.40):return cam(homeeye(w),A([SX-.05,w.y(SX,SZ)+.226,SZ-.1]),38.5,T,hand=0,lens=.0030,focus=focus)
# ---------------------------------------------------------------- the actors, made once for each wood
def cast(w):
    if not hasattr(w,'mum'):w.cub8=FX.Fox('cub',w.y);w.mum=FX.Fox('mother',w.y);w.mum.size=BIG;w.bird=Q.Bird();w.snail=Q.Snail()
    return w
HILLK=dict(tail=-1.,tailside=-.6,tailbend=-.6,ears=1.)          # only a hill: the tail lies out of sight, the ears are folded away
FACE=[(0.,dict(neck=(-.25,.69),head=(.85,.12,0),ears=1.)),(.28,dict(neck=(.45,-.10),head=(.95,.75,0),ears=1.1)),(.55,dict(neck=(1.1,-.2),head=(1.1,.90,0),ears=.8)),(.78,dict(neck=(1.45,-.02),head=(1.2,.55,0),ears=.35)),(1.,dict(neck=(1.45,.36),head=(1.32,-.03,0),ears=0.))]
def hill(w,T,face=0.,at=DEN,yaw=DENYAW,much=1.,breath=None,**k):
    """the red hill, asleep. face 0: nothing but a hill. .28-.55: something with two ears comes up behind the top. 1: her sleeping face lies on her own back and looks our way (chin down at 1). breath: 0..1 or leave it to her. gives (v,f) for far=[...]; hillk() gives the knobs"""
    cast(w);a=on(w,*at);return w.mum.pose(a,yaw,**hillk(w,T,face,at,yaw,much,breath,**k))
def hillk(w,T,face=0.,at=DEN,yaw=DENYAW,much=1.,breath=None,**k):
    cast(w);key=(at,yaw,w.now,w.mum.size)
    if getattr(w,'laid8',(None,))[0]!=key:w.laid8=(key,w.mum.laid(on(w,*at),yaw,FX.CURLED))
    L=dict(w.laid8[1]);L.update(FX._fix(HILLK))
    if face>0:
        n0=L['neck'];K=[(u,FX._fix({**q,'neck':tuple(n0)} if u==0 else q)) for u,q in FACE];u=min(face,1.);i=max(j for j,q in enumerate(K) if q[0]<=u);j=min(i+1,len(K)-1);t=0. if i==j else (u-K[i][0])/(K[j][0]-K[i][0])
        def tan(m,n):          # a smooth way through all five places, no stop between them
            a,b=max(m-1,0),min(m+1,len(K)-1);return (A(K[b][1][n],float)-A(K[a][1][n],float))/(K[b][0]-K[a][0]) if 0<m<len(K)-1 else 0*A(K[m][1][n],float)
        for n in('neck','head','ears'):d=K[j][0]-K[i][0];L[n]=A(K[i][1][n],float) if i==j else (2*t**3-3*t*t+1)*A(K[i][1][n],float)+(t**3-2*t*t+t)*tan(i,n)*d+(-2*t**3+3*t*t)*A(K[j][1][n],float)+(t**3-t*t)*tan(j,n)*d
    L['breath']=(FX.breathing(T) if breath is None else breath)*much;L.update(FX._fix(k));return L
# ---------------------------------------------------------------- him behind his blade of grass
HIDE=P_(squash=1.06,hands=_h(.088,.072,.055),feet=_h(.038,0,.035),spike=.55,smile=-.35,gaze=(0,.12),lean=-.02)          # thin and proud, looking a hand's breadth over the lens
def bladeline(w):
    """the line of the one blade between his eyes, for the home picture (75 cm high)"""
    if not hasattr(w,'line8'):w.line8=behind(posed(HIDE,on(w,SX,SZ),0.),homeeye(w),high=.48,ground=w.y)
    return w.line8
def theblade(w,T,of=None,wind=None,**k):return blade(bladeline(w),homeeye(w),T,of=of,wind=wind,size=k.pop('size',.58),**k)
def props(w,cushion=True,cap=True):
    """the empty places at the bottom corners of the home picture: moss on the left, red cap on the right"""
    o=[]
    if cushion:o.append(w.things.cushion(on(w,*PERCH,-.006),.4,size=.80))
    if cap:o.append(w.things.cap(on(w,*TOAD,.03),.3,size=1.))
    return o
PERCHUP,TOADUP=.065,.075        # how high the feet of the bird stand on the cushion, and the snail on the red cap
def birdhome(w,**k):cast(w);return w.bird.pose(on(w,*PERCH,PERCHUP),**{'yaw':2.8,**k})
def snailhome(w,**k):cast(w);return w.snail.pose(on(w,*TOAD,TOADUP),**{'yaw':-1.1,'hand':1,'size':1.5,**k})
def homesway(w):
    """the wind for the whole clearing, made once: the same fern stands at the right edge in every shot"""
    if not hasattr(w,'sway8'):w.sway8=Sway(w,(SX-.1,SZ-.75),2.4,clumps=[clump('fern',FERN,n=3,seed=5,wide=.12,size=.62,curls=False)])
    return w.sway8
NARROW=.30          # how far his lids may close, at most: a red line always stays
class Clearing(Shot):
    """a shot in the clearing: s.show(T,him,things=,far=) with the right light and the hill's gap in the leaves already set"""
    wood,light='C','late'
    def __init__(s,w):cast(w);w.mum.size=BIG;s.ex=LIT8[s.light] if type(s).ex==1. else s.ex;s.sway=homesway(w);super().__init__(w)
    def show(s,T,him=None,**k):
        if him is not None:him.open=max(him.open,NARROW)          # shut all the way, his eyes are two black goggles
        k.setdefault('gaps',GAPS8[s.light]);k.setdefault('key',.5 if him is not None else None);show(s.w,T,him,**k)
