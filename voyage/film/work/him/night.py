"""Honeysuckle Hollow at night, for the film: the place, the moon in shafts, him, the teal block, motes, movement blur.
   from night import *;  w=night();  h=Him(w);  h.put(P0,P,P1,...);  x=snap(w,cam,W,H,n,t);  save(file,develop(x))"""
import os,sys,math,time
HIM='/tmp/claude-0/s/342291951561/scratchpad/film/work/him';os.environ['HOLLOW']=HIM+'/hollow';sys.path[:0]=[HIM+'/kit',HIM+'/engine',HIM+'/creatures',HIM]
from place import *;import terror as Tr
D.wood_moon.argtypes=[F,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,F,F]
D.wood_smear.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p]
_ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(max((x-a)/(b-a),0.),1.))
ss=_ss
def mix(a,b,k):return np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
def unit3(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
# ------------------------------------------------------------------ the light of the night
MOON=unit3((.62,.95,-.66))
NIGHT=dict(sun=tuple(MOON),sunc=(2.3,3.1,4.6),sunr=.010,sky=(.060,.085,.190),gnd=(.018,.014,.034),fogc=(.022,.030,.075),sig=.055,fogh=.10,g=.62,skyglow=.04)
# x,y,z on the ground · radius · softness · brightness · how far up the light is free · how leafy · how fine the leaves · how much it shows in the haze
SHAFTS=[(-.42,.10,1.80,.31,.07,5.2,2.6,.50,4.0,4.0),      # the clearing: where he steps out, holds his block, and where she kneels
        (.72,.03,2.10,.36,.09,4.4,2.6,.55,3.2,4.0),        # the stream
        (-2.1,.30,2.55,.34,.12,2.2,2.2,.6,3.0,3.0),        # among the ferns
        (1.75,.10,-1.6,.36,.12,3.0,3.0,.5,2.4,4.0),(.2,.10,-3.2,.42,.14,3.0,3.0,.5,2.4,4.0),(-3.1,.1,-1.6,.45,.14,3.0,3.0,.5,2.4,4.0)]   # far ones
BASE=.16
TEAL=[(2.3,.6,-3.7,1.6),(-3.4,.4,3.95,1.3),(-12.,3.,-6.,3.2),(11.,2.5,3.5,2.6)]     # crystals that glow teal instead of violet: place, radius
def shafts(w,rows=None,base=None,veils=(),misty=.55,mistf=1.3):
    r=f32(SHAFTS if rows is None else rows).reshape(-1,10);v=f32(veils).reshape(-1,8) if len(veils) else np.zeros((0,8),np.float32);D.wood_moon(F(BASE if base is None else base),len(r),p(r),len(v),p(v),F(misty),F(mistf))
def puffs(rows=()):r=f32(rows).reshape(-1,6) if len(rows) else np.zeros((0,6),np.float32);D.wood_puffs(len(r),p(r))
def wave(at=None,way=(1,0,0),w=.5,before=1.,after=1.,amp=0.):
    """the glow of gills, crystals and veins, running through the wood: before the front, behind it, and on it"""
    D.wood_wave(None if at is None else p(f32([*at,*unit3(way),w,before,after,amp])))
def rings(rows=()):
    """rings on the water: x,y,z, seconds since it was touched, how strong (.3 a drop, 1 a foot), how wide one ring is"""
    r=f32(rows).reshape(-1,6) if len(rows) else np.zeros((0,6),np.float32);D.wood_rings(len(r),p(r))
def night(name='n1',rays=40,rounds=2,verbose=True,hide=()):
    t=time.time();w=hollow(DATA,unit=UNIT,skip=('Moon moth •','Nectar proboscis'),extra=[(range(5,11),second_vine())],verbose=False,hide=(HIM+'/../meeting/pieces.npy',hide) if len(hide) else None);w.unit=UNIT;w.mood('night',**NIGHT);q=f32(TEAL).reshape(-1,4) if len(TEAL) else np.zeros((0,4),np.float32);D.wood_teal(len(q),p(q));shafts(w);puffs();eyes();wave();rings();light(w,name,rays,rounds);w.gain(2,.55);w.commit()
    if verbose:print(f'the Hollow by night {time.time()-t:.0f}s',flush=True)
    return w
def eyes(rows=(),glints=(),crisp=0):
    r=f32(rows).reshape(-1,16) if len(rows) else np.zeros((0,16),np.float32);g=f32(glints).reshape(-1,10) if len(glints) else np.zeros((0,10),np.float32);D.wood_eyes(len(r),p(r),len(g),p(g),F(crisp))
# ------------------------------------------------------------------ him
class Him:
    def __init__(s,w):s.w=w;s.real=Tr.Real(hairs=int(os.environ.get('HAIRS','52000')),thin=.80);s.real.lids=1
    def put(s,P,before=None,after=None,k=0,dew=30,glow=.05,pupil=1.,eyeglow=.25,wet=1.,glints=(),lamp=.0,cube=None,lamps=(),crisp=0):
        """P now; before, after: the same at the opening and closing of the shutter (for the blur).  cube=(centre, turn matrix, half size, glow, lamp)"""
        w=s.w;v,f=s.real.pose(P,glow=glow,dew=dew);w.thing(k,v,f)
        if before is not None:a=s.real.pose(before,dew=dew)[0];b=s.real.pose(after,dew=dew)[0];D.wood_dynpos(w.w,k,len(a),p(f32(a[:,:3])),p(f32(b[:,:3])))
        rows=[]
        for E in Tr.EYE:M=(P.R/P.size)@P.B@Tr.rot(P.gaze[0]*.45,-P.gaze[1]*.40);rows.append([*P.out(P.body(E)),*M[:,0],*M[:,1],*M[:,2],Tr.ER*.985*P.size,pupil,eyeglow*min(P.open,1.),wet])
        L=[(tuple(e),.012,(1.10*lamp*P.open,.07*lamp*P.open,.035*lamp*P.open),-1.) for e in Tr.eyes(P)] if lamp else []
        gl=list(glints)
        if cube is not None:
            c,R,h,g,lm=cube;x=np.zeros((1,20),np.float32);x[0,:3]=c;x[0,3:6],x[0,6:9],x[0,9:12]=[R[:,i]*h for i in range(3)];x[0,12:15]=(.02,.75,.70);x[0,15:18]=np.array([.03,.80,.74])*g;x[0,18]=.12;x[0,19]=1.;w.loose(x)
            if lm:L.append((tuple(c),h*1.8,(.05*lm,.80*lm,.74*lm),0.))
            gl.append([*c,h*1.35,*(np.array([.05,.85,.80])*g*6),1,math.atan2(R[1,0],R[0,0]),0])
        else:w.loose(None)
        w.lamps(L+list(lamps));eyes(rows,gl,crisp);w.commit()
# ------------------------------------------------------------------ the picture
_rng=np.random.default_rng(12);_MO=_rng.random((2600,8))
def motes(t,box=((-1.6,.02,.6),(1.0,1.6,2.8)),n=900,size=(.0007,.0016),col=(.55,.75,1.),own=(.0,.0,.0),speed=1.):
    q=_MO[:n];lo,hi=map(np.asarray,box);a=q[:,3]*6.28;d=np.stack([np.sin(a)*.030+.012,np.cos(a*1.7)*.012-.008,np.cos(a)*.030],1)*speed;x=(q[:,:3]*(hi-lo)+d*t)%(hi-lo)+lo;x+=.010*np.stack([np.sin(t*1.1+a),np.sin(t*.9+a*2),np.cos(t*1.3+a*3)],1);tw=.55+.45*np.sin(t*(1.5+3*q[:,4])+a*5);r=np.zeros((n,10),np.float32);r[:,:3]=x;r[:,3]=size[0]+(size[1]-size[0])*q[:,5]**2;r[:,4:7]=np.array(col)*tw[:,None]*(.5+q[:,6:7]);r[:,7:10]=own;return r
_V=[None]
def honeysuckle(P,open=1.,face=None,**k):
    """a honeysuckle along any line of points; gives v,f for w.thing"""
    if _V[0] is None:from vine import Vine;_V[0]=Vine(DATA)
    return _V[0].grow(np.asarray(P,float),open=open,face=face,**k)
def snap(w,cam,W,H,n,cam0=None,cam1=None,mote=None,lit=True,looks=3,seed=1,samples=11):
    small=(W//2,H//2) if lit and W>1000 else None;x=w.shot(cam,W,H,n,lit=small,seed=seed,looks=looks)
    x=np.ascontiguousarray(x,np.float32)
    if mote is not None:r=f32(mote);D.wood_motes(w.w,p(f32(cam)),W,H,len(r),p(r),p(x))
    if cam0 is not None:
        mv=np.zeros((H,W,3),np.float32);D.wood_motion(w.w,p(f32(cam0)),p(f32(cam)),p(f32(cam1)),W,H,p(mv));o=np.zeros_like(x);D.wood_smear(w.w,W,H,p(x),p(mv),samples,max(8,W//48),p(o));x=o
    return x
def develop(x,ex=1.,sat=1.05,tint=(1,1,1),toe=0.):return grade(x,ex,bl=0.,sat=sat,vig=0.,grain=0.,tint=tint,toe=toe)
