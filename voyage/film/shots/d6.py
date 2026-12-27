"""d6, hush: a fox asleep against the cut end of a fallen giant, one warm beam through the leaves. Light painter with real fur, moss and needles (lib/foxwood).
He breathes once, dust drifts in the beam, one leaf comes down, the camera leans in slowly."""
import sys,os;H_=os.environ.get('FILM') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[H_+'/lib',H_+'/lib/foxwood']
import math,time,numpy as np
from foxset import *;from fox import Fox;from wpaint import grade2
SUN=(.90,.37,-.16)
MOOD=dict(sun=SUN,sunc=(22.,9.6,3.6),sunr=.02,sky=(.60,.74,1.28),gnd=(.12,.11,.19),fogc=(.036,.049,.117),sig=.092,fogh=.05,g=.30,skyglow=.10)
GRADE=dict(ex=1.40)
LAMPS=[((-.55,.12,.36),.05,(.16,.052,.014),.0)]
def mixv(a,b,k):return tuple(np.asarray(a,float)*(1-k)+np.asarray(b,float)*k)
def cam(s,lens=.006):
    u=s/2.52;k=u+.04*math.sin(2*math.pi*u)/math.pi;e=mixv((-.24,.285,1.96),(-.11,.252,1.59),k);t=mixv((.045,.185,0),(.015,.158,0),k);return look(e,t,40-1.5*k,lens=lens,focus=float(np.linalg.norm(np.array(e)-[.0,.10,.10])),near=.1)
class Set:
    def __init__(s,q=1.,hairs=430000):
        s.P=P=Place(q=q,sun=SUN);s.w=w=P.w;w.strands(1,P.cv,P.at);s.F=Fox(hairs=hairs);s.v,s.f,s.c=leaf(np.random.default_rng(8),.060,.017,(.46,.24,.045),(.62,.40,.10),.5,9,17);s.t0=None;w.lamps(LAMPS)
    def put(s,t):
        """everything that moves, at second t of the shot"""
        w=s.w;S={**MOOD,'sun':tuple(un(A(SUN)+A([.0,.0035,.0070])*math.sin(t*1.1-.6)))};w.mood(S);w.S.spare[3]=.8;w.S.time=t
        b=-math.cos(2*math.pi*(t+.12)/2.9)*.95
        v,f=s.F.things(b);w.thing(0,v,f);cv,at=s.F.fur(b);w.strands(0,cv,at if s.t0 is None else None)
        w.strands(2,*s.P.motes(t));s.t0=t
        # the leaf that comes down through the light, further back
        a=1.25*t+.4;p=A([.43+.045*math.sin(a*1.25)-.022*t,.385-.105*t-.014*math.sin(a*2.5),-.02+.03*math.cos(a)]);tl=.75*math.sin(a*1.25+1.2);n=un(A([math.sin(tl),math.cos(tl),.35]));P=place(s.v,p,n,yaw=.6+.55*t);N=normals(P,s.f);o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=s.c;o[:,9]=.55;o[:,10]=.55;w.thing(1,o,s.f);w.commit()
    def draw(s,t,W,H,n,q=6,c=None,**k):
        s.put(t);return grade2(s.w.shot(cam(t) if c is None else c,W,H,n,q,1),**{**GRADE,**k})
if __name__=='__main__':
    from paintcli import *
    S=None
    for k,t,file in frames('d6'):
        S=S or Set();t0=time.time();save(file,S.draw(t,W,H,N));print(k,'%.1f s'%(time.time()-t0),flush=True)
