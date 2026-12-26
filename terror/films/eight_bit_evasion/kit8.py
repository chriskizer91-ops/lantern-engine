"""what every shot of "8-bit Evasion" shares: the stage, the clock, keyed poses, his friend, blocks, crumbs, light on his face. read SHOTS.md first."""
import sys,os,math,json,time;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.realpath(HERE+'/../..')
sys.path[:0]=[ROOT+'/engine',ROOT+'/creatures',HERE]
import numpy as np,cv2
import pit                                  # first: it swaps the painter for the one that knows holes and gaps in the leaves
import woods as WO
from woods import *
from lights import LIGHT,sun
from clock import *
from terror8 import Real8,whole,Pose,rot,walk,gait,lamps,EYE
from friend import Friend,grid,DICE,NEEDLE,EARTH,MOSSY
from things8 import Things,join,moved,disc,ring
from earth import Cut,stairs
A=np.array;FPS=30;SIZE=tuple(int(v) for v in os.environ.get('FILM_SIZE','1920x1080').split('x'));LIT=(960,540);SPP=int(os.environ.get('SPP','3'));OUT=os.environ.get('OUT',ROOT+'/out/eight_bit');SONG=os.environ.get('SONG',ROOT+'/out/v2/song.wav');THREADS=int(os.environ.get('THREADS','1'))
mix=lambda a,b,k:np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
# ---------------------------------------------------------------- places: (x, z) on the ground
SEAT=(.75,2.95)                 # wood C: the needles where the patch of sun lies, first and last picture
HILL=(-.33,.29)                 # wood C: the middle of the ant hill (top about 1.27 high, foot about 1.1 m out)
# which plants stay out, so that there is room to play. (piece, its place in the list) -> True leaves it out
def roof(w,c,r,wob=.30,seed=1.,wide=4.2,far=7.):
    """leaves far up toward the sun with one gap in them: everything round c is in shade, and one patch of sun, r wide, lies on c. goes into show(far=[...]). the gap in the wood's own leaves must be there too: gaps=[...] a little wider"""
    d=A(list(w.S.sun));o=A(c,float)+d*far;u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);v=np.cross(u,d);n=96;an=np.linspace(0,2*np.pi,n+1);a=r*(1+wob*(np.sin(an*3+seed)*.5+np.sin(an*5+seed*2.3)*.3+np.sin(an*9+seed*5.1)*.2));P=np.concatenate([o+(np.cos(an)*a)[:,None]*u+(np.sin(an)*a)[:,None]*v,o+(np.cos(an)*wide)[:,None]*u+(np.sin(an)*wide)[:,None]*v]);V=np.zeros((len(P),12),np.float32);V[:,:3]=P;V[:,3:6]=d;V[:,6:9]=[.05,.08,.02];V[:,9]=.9;i=np.arange(n);m=n+1;return V,np.concatenate([np.stack([i,i+1,i+m],1),np.stack([i+1,i+m+1,i+m],1)]).astype(np.uint32)
def _bare(L):
    def out(q,i):
        x,z,n=q.get('x',99),q.get('z',99),q['piece']
        if n in('ground','needles') or q['far']:return False
        if L=='C':
            r=math.hypot(x-SEAT[0],z-SEAT[1])
            if r<.62:return True
            if z>2.2 and abs(x)<1.25 and n in('tuft','heather','grass','seedling','rush','cone','sorrel'):return True     # the open needles in front, where the two of them walk
            if n in('moss','velvet','cone','twig','barkflake') :return r<.8
            if z>3.0 and r<2.6 and n not in('violet','strawberry'):return True          # between the seat and the camera
            if math.hypot(x+.15,z-1.75)<.75 and n in('sapling','seedling','heather','rosette','grass','tuft','rush','foxglove','bramble'):return True     # the way up the hill
            return False
        if L=='A':return n=='kit' or (-1.05<x<1.45 and z>.62 and n in('tuft','fern','rush','grass','seedling','sprout','cone')) or (math.hypot(x-.05,z-1.75)<.75 and n not in('moss','velvet')) or (abs(x-.3)<1.5 and z>2.3 and z<5 and n in('seedling','tuft','grass','rush','sapling','bracken','fern','sprout','wintergreen'))
        if L=='B':return n=='dipper' or (math.hypot(x-1.75,z-1.85)<.62 and n not in('moss','velvet','poolstone','boulder')) or (x>.4 and x<2.6 and z>2.3 and z<5 and n in('seedling','tuft','grass','rush','sapling','bracken','fern','sprout','wintergreen','watercress'))
    return out
# the gaps in the leaves that belong to each light (they are there when its bounced light is worked out). a shot may set its own with w.gaps([...])
GAPS={('C','late'):[(SEAT,.0,.20)],('A','low'):[((.05,1.75),.0,.45),((.9,.6),.55,.6)],('B','moon'):[((.7,.9),0,1.7)],('C','moon'):[((.2,2.2),0,1.8)],('C','first'):[(SEAT,3.0,1.0)],('C','pale'):[(SEAT,0,.20)],('C','fresh'):[((.5,2.4),0,.9)],('C','day'):[((.4,2.2),0,2.4)]}
LEVELS={'late':(1,2),'low':(1,2,3,4,5,6),'blue':(3,4,5),'moonB':(1,2),'moon':(2,3,4,5,6),'fresh':(1,2,3),'day':(2,3,4,5,6)}
for (_l,_n),_q in LIGHT.items():MOODS8[_l,_n]=dict(sky=_q['sky'],rays=12)
def world(letter,name,blocks=True):
    """a wood, in one of its lights, with everybody ready"""
    w=pine(letter,unit=UNIT,leave=_bare(letter),verbose=False);D.wood_threads(w.w,THREADS);w.tag='';w.unit=UNIT;w.reach=dict(REACH);w.blk={};w.y=heights(w,name='floor8');pit.ready(w);w.him=Real8();w.fr=Friend(w.y);w.things=Things();w.on=blocks
    if letter=='A':
        from cub import Cub;w.cub=Cub()
    w.gaps=lambda L:pit.beams([(A([p[0],w.y(*p)+up,p[1]]),A(list(w.S.sun)),r,*m) for p,up,r,*m in L]);relight(w,name);return w
def relight(w,name):
    if getattr(w,'now',None)==name:return w
    q=LIGHT[w.letter,name];w.now=name;w.q=q
    for k in range(4):w.thing(k)
    w.loose(None);w.lamps([]);w.crush([]);pit.holes([]);w.commit();w.mood('morning',**q['sky']);w.gaps(GAPS.get((w.letter,name),[]));light(w,'f8_'+name,12,2)
    for L in list(w.blk):w.cubes(L,np.zeros((0,10),np.float32));del w.blk[L]
    for L in (LEVELS.get(name+w.letter,LEVELS.get(name,())) if w.on else ()):
        f=f'{w.dir}cut8_{L}.npy';g=f'{w.dir}cut8_{name}_{L}.npy'
        if os.path.exists(f):c=np.load(f)
        else:c=np.concatenate([w.voxels(L,*b) for b in BOX[L]]);np.save(f+'.part.npy',c);os.replace(f+'.part.npy',f)
        w.blk[L]=c;w.cubes(L,c)
        if os.path.exists(g):D.wood_putcE(w.w,L,p(f32(np.load(g))))
        else:t=time.time();w.bakecubes(L,12 if L<4 else 32,1);E=np.zeros((len(c),54),np.float32);D.wood_getcE(w.w,L,p(E));np.save(g+'.part.npy',E.astype(np.float16));os.replace(g+'.part.npy',g);print('light on blocks',w.letter,name,L,f'{time.time()-t:.0f}s',flush=True)
    w.commit();return w
# ---------------------------------------------------------------- moving between keys
def _num(a,b,k):
    if a is None or b is None or isinstance(a,(str,bool)):return a if k<.5 else b
    x=np.asarray(a,float)*(1-k)+np.asarray(b,float)*k;return float(x) if x.ndim==0 else x
def _avg(a,b,c):
    if b is None or a is None or c is None or isinstance(b,(str,bool)):return b
    x=np.asarray(a,float)*.25+np.asarray(b,float)*.5+np.asarray(c,float)*.25;return float(x) if x.ndim==0 else x
def keys(T,*K,ease='soft',h=1/30):
    """like _keys, but nothing gets anywhere in one single picture: every jump is spread over three, with the sound in the middle"""
    a,b,c=(_keys(t,*K,ease=ease) for t in(T-h,T,T+h))
    if isinstance(b,dict):return {n:_avg(a.get(n,v),v,c.get(n,v)) for n,v in b.items()}
    return _avg(a,b,c)
def _keys(T,*K,ease='soft'):
    """a number, a place or a whole pose (dict) that goes from key to key: keys(T,(1.0,a),(1.5,b),(2.0,c,'hit')).
       how it ARRIVES at a key is the third word: 'soft' (default) · 'hit' speeds up and is there exactly on time · 'out' jumps off quickly and settles · 'line' · 'hold' stays at the old one until then"""
    if T<=K[0][0]:return K[0][1]
    for a,b in zip(K,K[1:]):
        if T<b[0]:
            k=(T-a[0])/(b[0]-a[0]);e=b[2] if len(b)>2 else ease;k=dict(soft=k*k*(3-2*k),hit=k**2.6,out=1-(1-k)**2.6,line=k,hold=0.)[e];x,y=a[1],b[1]
            if isinstance(x,dict):return {n:(_num(x[n],y[n],k) if n in x and n in y else (x if n in x else y)[n]) for n in {**x,**y}}
            return _num(x,y,k)
    return K[-1][1]
fall=lambda T,t,down=.12:ss(t-.050,t+.045,T)*math.exp(-max(T-t-.045,0.)/down)        # rises INTO the hit over three pictures, then fades (a jump in one picture looks like a glitch)
swell=lambda T,t,up=.16:(max(0.,1+(T-t)/up)**2 if T<t else 0.)                  # grows before the hit, 1 when it comes
def settle(T,t,amp=1.,f=4.2,down=.16):
    """a wobble after a hit: starts at once, dies away"""
    u=max(T-t,0.);return amp*ss(t-.050,t+.030,T)*math.exp(-u/down)*math.cos(2*math.pi*f*u)
def last(T,L):
    k=[t for t in L if t<=T+1e-6];return (k[-1],T-k[-1]) if k else (None,99.)
def tick(T,times,quick=.055):
    """six claws, six ticks: how far each claw is still lifted (for him(claws=...)). fewer ticks: the other claws stay up"""
    o=[]
    for i in range(6):o.append(1-ss(times[i]-quick,times[i],T) if i<len(times) else 1.)
    return o
SIX=lambda t:[t+x for x in(.0,.075,.15,.22,.295,.37)]                              # the six-tick rattle that starts at t
# ---------------------------------------------------------------- his poses, as dicts. mix them with keys(), change anything with {**STAND,'open':.5}
_h=lambda x,y,z:[(-x,y,z),(x,y,z)]
BASE=dict(yaw=0.,lean=0.,tilt=0.,squash=1.,hands=A(_h(.125,.035,.085)),feet=A(_h(.092,.0,.050)),open=1.,gaze=A([0.,0.]),spike=.9,smile=1.,lift=0.,pitch=0.,roll=0.,jaw=0.)
def P_(**k):
    o={**BASE,**k}
    for n in('hands','feet','gaze'):o[n]=A(o[n],float)
    return o
STAND=P_()
TIPTOE=P_(squash=1.07,lift=.030,hands=_h(.165,.150,.030),feet=_h(.055,.012,.030),spike=1.1,lean=-.05)       # up on his toes, arms out like a dancer
SIT=P_(squash=.88,lift=-.024,feet=_h(.078,.006,.115),hands=_h(.098,.050,.100),lean=.02,spike=.65)
CROUCH=P_(squash=.72,lift=-.010,hands=_h(.140,.020,.090),lean=.14,spike=.7)
UP=P_(squash=1.08,hands=_h(.150,.270,.030),feet=_h(.080,-.010,.030),spike=1.25,lean=-.12)                  # arms thrown up, in the air
FALL=P_(squash=1.10,hands=_h(.175,.255,.035),feet=_h(.105,-.015,.075),spike=1.35,smile=-1.,gaze=(0,-.5))
HANG=P_(hands=_h(.104,.222,.160),feet=_h(.060,-.030,.020),spike=1.,gaze=(0,.15))                            # use hanging(): both hands on the edge, eyes above it
LIE=P_(pitch=-1.35,feet=_h(.085,.0,.105),hands=_h(.110,.120,.110),open=.9,spike=.45)                         # on his back
CURL=P_(pitch=-.55,roll=.85,squash=.90,feet=_h(.050,.030,.105),hands=[(-.050,.120,.115),(.075,.105,.115)],open=.12,spike=.35,lean=.25)
BALL=P_(squash=.80,feet=_h(.055,.055,.100),hands=_h(.075,.085,.115),lean=.45,spike=1.2,open=.7)
FEATHER=P_(hands=_h(.235,.185,.020),feet=_h(.070,-.035,-.045),pitch=.75,spike=.8,gaze=(0,.5),open=1.)      # arms wide, floating on his front
OHNO=P_(hands=_h(.060,.120,.120),smile=-1.,squash=.95,lean=.10,spike=.75)                                   # both hands at his mouth, below the eyes
LOOKDOWN=P_(lean=.32,gaze=(0,-.75),hands=_h(.110,.050,.110))
SHY=P_(hands=[(-.035,.085,.120),(.035,.085,.120)],squash=.95,tilt=.08,gaze=(-.2,-.35),spike=.6)
LISTEN=P_(pitch=1.05,roll=.75,squash=.92,hands=[(-.150,.10,.10),(.150,.05,.08)],feet=_h(.080,.02,-.02),open=.6,spike=.5,smile=-.4)
def alive(d,T,much=1.,seed=0.):
    """nobody stands still: breath, sway, tiny looks, a blink now and then"""
    d=dict(d);d['squash']=d['squash']*(1+.014*much*math.sin(2*math.pi*.42*T+seed));d['tilt']=d['tilt']+.022*much*math.sin(1.9*T+seed*2);d['lean']=d['lean']+.014*much*math.sin(1.3*T+1+seed);g=A(d['gaze'],float);d['gaze']=g+A([.05*math.sin(2.3*T+seed),.04*math.sin(3.1*T+2)])*much
    k=int((T+seed)/2.7);r=np.random.default_rng(k+int(seed*10)+400).random();t=(k+.25+.6*r)*2.7-seed;b=1-.95*math.exp(-((T-t)/.055)**2);d['open']=d['open']*b if d['open']>.5 else d['open'];return d
def meld(P,Q,k):
    """from one body to another (0..1): for the moment where he changes hands, say from standing to hanging on an edge. meld(P,Q,ss(t-.06,t+.06,T)) and nothing snaps"""
    if k<=0:return P
    if k>=1:return Q
    import copy
    O=copy.deepcopy(P);on=lambda M:(lambda u,_,v:u@v)(*np.linalg.svd(M))
    for n in('lean','tilt','squash','open','jaw','spike','wild','size','lift','smile'):setattr(O,n,getattr(P,n)*(1-k)+getattr(Q,n)*k)
    O.yaw=P.yaw+((Q.yaw-P.yaw+math.pi)%(2*math.pi)-math.pi)*k;O.gaze=tuple(mix(A(P.gaze,float),A(Q.gaze,float),k));O.at=mix(P.at,Q.at,k);O.R=on(P.R/P.size*(1-k)+Q.R/Q.size*k)*O.size;O.B=on(P.B*(1-k)+Q.B*k)
    for n in('hands','feet'):                              # hands and feet go the straight way through the world
        setattr(O,n,[(mix(P.out(a),Q.out(b),k)-O.at)@O.R/O.size**2 for a,b in zip(getattr(P,n),getattr(Q,n))])
    return O
def posed(d,at,yaw=None,look=None,much=1.):
    """a pose dict becomes a body at a place. look: a point in the world he looks at. claws and long go to show()"""
    P=Pose(at=at,yaw=d['yaw'] if yaw is None else yaw,lean=d['lean'],tilt=d['tilt'],squash=d['squash'],hands=list(d['hands']),feet=list(d['feet']),open=float(np.clip(d['open'],.0,1.)),gaze=tuple(d['gaze']),spike=d['spike'],smile=d['smile'],lift=d['lift'],jaw=d.get('jaw',0.));P=whole(P,d.get('pitch',0.),d.get('roll',0.))
    if look is not None:g=gazeto(P,look);P.gaze=(mix(d['gaze'][0],g[0],much),mix(d['gaze'][1],g[1],much))
    return P
def gazeto(P,at):
    d=(np.asarray(at,float)-P.out(P.body((0,.196,.06))))@P.R/P.size**2@P.B;d/=np.linalg.norm(d)+1e-9;return (float(np.clip(math.asin(np.clip(d[0],-1,1))/.55,-1,1)),float(np.clip(math.asin(np.clip(d[1],-1,1))/.50,-1,1)))
def dance(T,notes,at,yaw,look=None,sit=True):
    """his sitting-down dance: nine notes. up on tiptoe in three, a wiggle down in six, sit on the last. lands on every note"""
    n=notes;lead=.075;K=[(n[0]-.32,STAND),(n[0]-lead*1.6,{**CROUCH,'squash':.88})]
    for i in range(3):s=(-1)**i;K.append((n[i],{**P_(),**{k:_num(STAND[k],TIPTOE[k],(i+1)/3) for k in STAND},'tilt':.13*s}, 'out' if i else 'hit'))
    for j in range(6):
        s=(-1)**(j+1);k=(j+1)/6;q={m:_num(TIPTOE[m],SIT[m] if sit else CROUCH[m],k**.9) for m in TIPTOE};q['tilt']=.21*s*(1-.45*k);q['yaw']=0.;q['hands']=q['hands']+A([[-.0,.035*(s>0),0],[.0,.035*(s<0),0]])*(1-k);K.append((n[3+j],q,'hit'))
    K.append((n[8]+.10,{**(SIT if sit else CROUCH),'squash':.80,'spike':.8},'out'));K.append((n[8]+.32,SIT if sit else STAND));d=alive(keys(T,*K),T,.5);return posed(d,at,yaw,look)
def limping(T,t0,way,length=.105,v=1.,yaw=None,d0=0.,**k):
    """he walks along a Path in the song's limp: long, long, short. a foot comes down on every step of the shuffle. gives the pose; length: metres per step"""
    n=(limp(T)-limp(t0))*2;s=d0+n*length*v;at,y=way.at(s);P=walk(limp(T),at,y if yaw is None else yaw,stride=length*2*.62,**k);b=bob(T);P.lift+=.010*b;P.tilt=.10*math.sin(math.pi*limp(T)*2);return P,s
class Path:
    """a way over the ground through (x,z) points; at(metres) gives the place and where it points"""
    def __init__(s,w,pts,up=0.):
        from scipy.interpolate import CubicSpline
        P=A(pts,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];C=CubicSpline(t,P) if len(P)>2 else (lambda u:P[0]+(P[1]-P[0])*(A(u)/t[-1])[:,None]);u=np.linspace(0,t[-1],500);s.P=C(u);s.S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=0),axis=1))];s.L=s.S[-1];s.y=w.y;s.up=up
    def xz(s,d):
        x=A([np.interp(d,s.S,s.P[:,0]),np.interp(d,s.S,s.P[:,1])])
        if d<0:x=s.P[0]+(s.P[0]-s.P[5])/np.linalg.norm(s.P[0]-s.P[5])*(-d)
        if d>s.L:x=s.P[-1]+(s.P[-1]-s.P[-6])/np.linalg.norm(s.P[-1]-s.P[-6])*(d-s.L)
        return x
    def at(s,d):a=s.xz(d);f=s.xz(d+.05)-s.xz(d-.05);return A([a[0],s.y(*a)+s.up,a[1]]),math.atan2(f[0],f[1])
def fwd(h):return h['z']/h['half']
def side(h):return h['x']/h['half']
def down(h,m):return h['c']-h['up']*m
def hanging(h,d=None,deep=.112,yaw=None,look=None,sway=0.,near=.050,turn=0.):
    """he hangs in the hole h (from w.fr.frame or w.fr.h): both hands on the front edge, eyes above it. deep .112 = eyes and quills show; .06 = down to the mouth; .22 = just the claws. h faces the way its yaw says"""
    d=d or HANG;y=math.atan2(h['z'][0],h['z'][2])+turn;k=deep-.150;k=k+.030;q=dict(d);hd=A(q['hands']).copy();hd[:,1]+=k;q['hands']=hd;f=A([math.sin(y),0,math.cos(y)]);q['tilt']=q['tilt']+sway;return posed(q,h['c']+f*near-A([0,1,0])*(deep+.022),y if yaw is None else yaw,look)
def bumps(T,times,pts,up=.055,cat=.0):
    """from place to place, landing exactly on each time: a tumble down the stairs. pts: one more or as many as times (world places; the first is where he starts). gives place, which bump (index of the last landing), 0..1 on the way to the next, and how hard the last landing still squashes him"""
    n=len(times);i=sum(t<=T+1e-6 for t in times)-1;hit=max(fall(T,t,.075) for t in times)
    if i<0:return A(pts[0],float),-1,0.,hit
    if i>=n-1:return A(pts[-1],float),n-1,1.,hit
    u=(T-times[i])/(times[i+1]-times[i]);u=max(0,(u-cat)/(1-cat));q=mix(pts[i],pts[i+1],u);a,b=pts[i][1],pts[i+1][1];q[1]=a+(b-a)*u*u+up*4*u*(1-u)*.8;return q,i,u,hit
def under(w,cut,k=1.,key=(.55,.40,.26),fill=(.10,.11,.16),at=(-.9,.05,1.25)):
    """light for the cut earth: a warm one from the upper left in front, a cool weak one from the right. gives lamps for show(more=)"""
    return [(cut.at(*at),.16,A(key)*k,0.),(cut.at(1.1,.7,1.3),.25,A(fill)*k,0.)]
# ---------------------------------------------------------------- blocks and crumbs
def crushed(w,c,r,L,wide=None):
    """the wood is cut into blocks around c, out to r metres: size L (1 = 1.5 cm, 2 = 3, 3 = 6, 4 = 12, 5 = 24, 6 = 48). gives events for show(crush=)"""
    if r<=.02 or L not in w.blk:return []
    s=UNIT*2**L;o=[(c,r,0.,L,s*1.1,s*.3)]
    if wide and L-1 in w.blk:o=[(c,r*.62,0.,L,s*1.1,0.),(c,r,r*.62-s*1.2,L-1,s*.8,s*.2)]      # big ones in the middle, smaller toward the edge
    return o
def pulse(T,hits,r,up=.07,stay=.35,heal=.9):
    """how far the blocks reach: jumps out on every hit, then the real thing comes back. hits: [(time, how much)]"""
    k=0.
    for t,s in hits:
        if T>=t:k=max(k,s*min((T-t+.012)/up,1)**.6*(1-ss(stay,stay+heal,T-t)))
    return r*k
def crumbs(T,t0,at,n=60,size=.012,speed=1.1,up=1.5,wide=.18,life=1.1,seed=0,col=None,ground=None,square=True,spark=0.):
    """earth thrown up at t0: bits fly, turn, fall, lie, and shrink away. size in metres; big ones are cubes, small ones read as crumbs. gives rows for show(loose=[...])"""
    t=T-t0
    if t<0 or t>life+.6:return np.zeros((0,20),np.float32)
    r=np.random.default_rng(seed*977+int(t0*100));q=r.random((n,8));a=q[:,0]*6.283;v=np.stack([np.cos(a)*speed*(.3+q[:,1]),up*(.45+.75*q[:,2]),np.sin(a)*speed*(.3+q[:,1])],1);p0=A(at,float)+np.stack([np.cos(a)*wide*q[:,3]**.5,0*a,np.sin(a)*wide*q[:,3]**.5],1);g=ground if ground is not None else p0[:,1].mean()-.004
    fl=(v[:,1]+np.sqrt(np.maximum(v[:,1]**2+2*9.8*(p0[:,1]-g),0)))/9.8 if np.isscalar(g) else (v[:,1]*2/9.8);u=np.minimum(t,fl);x=p0+v*u[:,None];x[:,1]-=4.9*u*u;s=size*(.45+1.0*q[:,4]**2)*(1-ss_(life*.7,life+.5,t-q[:,5]*.25));x[:,1]+=s*.45;ang=(q[:,5:8]-.5)*16*np.minimum(t,fl)[:,None];c,sn=np.cos(ang),np.sin(ang)
    X=np.stack([c[:,1]*c[:,2],c[:,1]*sn[:,2],-sn[:,1]],1);Z=np.stack([sn[:,1],-sn[:,0]*c[:,1],c[:,0]*c[:,1]],1);Y=np.cross(Z,X);Y/=np.linalg.norm(Y,axis=1,keepdims=True)+1e-9;X=np.cross(Y,Z);X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9;Z=np.cross(X,Y);o=np.zeros((n,20),np.float32);h=(s*.5)[:,None];o[:,:3]=x;o[:,3:6]=X*h;o[:,6:9]=Y*h;o[:,9:12]=Z*h;C=A(col) if col is not None else np.where((q[:,6]<.22)[:,None],MOSSY,np.where((q[:,6]<.6)[:,None],EARTH,NEEDLE));o[:,12:15]=C*(.7+.8*q[:,7:8]);o[:,18]=.75;return o[s>1e-4]
ss_=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0.,1.))
def flying(w,E,c,r,band,hop):
    """the wood's own blocks, thrown up where the wave is passing right now"""
    K=_K();K.W[0]=w;return K.hopping(w,E,A(c),r,band,hop,0.)
def _K():
    global _kk
    try:return _kk
    except NameError:
        sys.path.insert(0,ROOT+'/films/bitcrushed_terror');import kit as k;sys.path.remove(ROOT+'/films/bitcrushed_terror');_kk=k;return k
# ---------------------------------------------------------------- the camera
def cam(eye,to,fov=40,T=0.,hand=1.,lens=.0022,near=.10,focus=None,roll=0.,**k):
    """a camera held by somebody who breathes. eye and to are places in the world. lens: how blurred things out of focus are; focus: how far away is sharp (default: what it looks at). near: things closer than this to the lens are not seen"""
    e=A(eye,float);t=A(to,float);d=np.linalg.norm(t-e);j=.0035*hand*d;e=e+A([math.sin(T*.9),.7*math.sin(T*1.23+1),0])*j;t=t+A([math.sin(T*.71+2),.6*math.sin(T*1.07),0])*j*.7;return look(e,t,fov,lens=lens,near=near,focus=focus,roll=roll,**k)
# ---------------------------------------------------------------- putting it in the picture
def show(w,T,him=None,claws=None,long=1.,eyes=None,friend=None,things=(),far=(),loose=(),crush=(),cut=None,key=None,keyc=(1,1.05,1.2),more=(),glow=None,gaps=None):
    """him: a Pose · claws: from tick() · friend: dict for Friend.pose (x,z,yaw,floor,...) or None · things: list of (v,f), near him · far: more (v,f) · loose: rows of blocks · crush: events · cut: a Cut (the earth sliced open; put its mesh in far=[cut.open(rooms)] and its lamps in more=under(w,cut)) · key: how strong the soft light on his face is, or (place, strength) · more: lamps [(place,size,colour,fog)] · gaps: own gaps in the leaves [((x,z),height above ground,radius,(raggedness, near))]"""
    q=w.q;name=w.now;night=dict(moon=1.,blue=1.,first=.8).get(name,0.);L=[l for l in loose if l is not None and len(l)]
    if gaps is not None:w.gaps(gaps)
    w.fr.inside.dark,w.fr.inside.least=dict(day=(.020,.02),fresh=(.020,.02),pale=(.026,.03)).get(name,(.045,.05))          # in full sun the walls go black sooner: a hole, not a plank
    w.fr.shine=dict(moon=.30,blue=.22,first=.12,pale=.06).get(name,.0)
    if friend is not None:v,f,c=w.fr.pose(T=T,**(friend if cut is None else {**friend,'cut':[*friend.get('cut',()),cut.hole]}));w.thing(1,v,f) if len(v) else w.thing(1);L+=[c] if len(c) else []
    else:pit.holes([] if cut is None else [cut.hole]);w.thing(1)
    for k,X in((2,things),(3,far)):
        X=[x for x in X if x is not None and len(x[0])]
        if X:w.thing(k,*join(X))
        else:w.thing(k)
    la=list(more);w.P=him
    if him is not None:
        g=glow if glow is not None else (.30 if night else .12);v,f=him_mesh(w,him,claws,long,g);w.thing(0,v,f);e=eyes if eyes is not None else (.016+.022*night);la+=[(a,b*him.size,A(c)*him.size**2,0.) for a,b,c,_ in lamps(him,e)]
    else:w.thing(0)
    if key is not None and (him is not None or isinstance(key,(tuple,list))):
        if isinstance(key,(tuple,list)):kp,ks=key
        else:c=him.out(him.body((0,.17,0)));kp,ks=c+A([-.55,.60,1.05])*max(him.size,1),key
        la.append((A(kp,float),.13,A(keyc)*(.10 if not night else .16)*ks,0.))
    w.lamps(la[:16]);w.loose(np.concatenate(L) if L else None);w.crush(list(crush)[:32]);w.commit()
def him_mesh(w,P,claws=None,long=1.,glow=.2):return w.him.pose(P,claws=claws,long=long,glow=glow,dew=0)
def seen(w,cam_):
    """how much of each eye the lens can see (0..1): nothing may ever cover them"""
    P=w.P
    if P is None:return (1.,1.)
    o=[]
    r=np.random.default_rng(1);an=np.sqrt((np.arange(40)+.5)/40)*1.0;tw=np.arange(40)*2.39996;R=np.stack([np.sin(an)*np.cos(tw),np.sin(an)*np.sin(tw),np.cos(an)],1)          # forty places all over the ball of the eye
    for E in EYE:
        q=P.out(P.body(E+R*.0415));m=P.out(P.body(E));n0=(q-m)/np.linalg.norm(q-m,axis=1,keepdims=True);d=q-cam_[:3];l=np.linalg.norm(d,axis=1,keepdims=True);d=d/l;fc=-(d*n0).sum(1);k=fc>.25
        if k.sum()<14:o.append(-1.);continue          # turned away
        o.append(float(np.mean(w.sees(cam_[:3]+d[k]*max(cam_[-3],.02),q[k]-d[k]*.006)>.98)))
    return tuple(o)
class Shot:
    """one shot: from a to b, in wood `wood` with light `light`. draw(T) puts everything in the picture with show() and returns the camera"""
    a=b=0.;wood='C';light='late';ex=1.;spp=None;name=''
    def __init__(s,w):s.w=w;s.setup()
    def setup(s):pass
    def draw(s,T):raise NotImplementedError
