"""act 7, wood C, a pale clean morning, then fresh sun. 111.95 to 128.05. the tower falls to crumbs, his friend is gone, the ground holds. he knocks with his bottom, he listens, he runs. and this time he falls in."""
from kit8 import *
from kit8 import _h
from giant import Tower
from act6 import laugh                          # his open laughing mouth
SY=.12;TOP=(-.30,.60);HI=3.05                   # the same seat, the same place on the ant hill as in act 1
own=lambda P,x:(A(x,float)-P.at)@P.R/P.size**2        # a place in the world, said in his own space: for hands and feet that must be on the ground
def part(L,eye,P,R=.13):
    """flying blocks go round his face, never in front of it: those between the lens and his eyes are moved aside, softly"""
    L=[l for l in L if l is not None and len(l)]
    if not L:return []
    L=np.concatenate(L).copy();e=A(eye,float);f=P.out(P.body((0,.185,.06)));d=f-e;n=np.linalg.norm(d);d/=n;q=L[:,:3]-e;t=q@d;o=q-t[:,None]*d;r=np.linalg.norm(o,axis=1)+1e-6;k=np.clip((n+.03-t)/.10,0,1)*np.clip(t/.10,0,1);W=R*np.clip(t/n,.25,1);L[:,:3]+=o*((np.sqrt(r*r+(W*k)**2)/r)-1)[:,None];return [L]
import contextlib
@contextlib.contextmanager
def ground(w,g):
    """for one picture his friend stands on another ground: g(x,z)"""
    old=w.fr.y;w.fr.y=g
    try:yield
    finally:w.fr.y=old
def even(w):
    """the ground of the ant hill without its false pits: the map of heights fell between the needles there, 20 to 30 cm deep, and the edge of his friend's hole fell with it"""
    if getattr(w,'even7',None) is None:
        from scipy.ndimage import median_filter,gaussian_filter
        q=np.linspace(-1.6,3.2,121);H=A([[w.y(x,z) for z in q] for x in q]);m=median_filter(H,5,mode='nearest');H=gaussian_filter(np.where(H<m-.02,m,np.minimum(H,m+.03)),.9,mode='nearest')
        def g(x,z):
            if not(-1.6<x<3.2 and -1.6<z<3.2):return w.y(x,z)
            u=min((x+1.6)/.04,119.999);v=min((z+1.6)/.04,119.999);i,j=int(u),int(v);a,b=u-i,v-j;return float((H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b)
        w.even7=g
    return w.even7
def on_even(w):return type('G',(),dict(y=staticmethod(even(w))))
def hour(w,a,b=None,k=0.):
    """the light of the hour a, k of the way to the hour b: sun, sky, haze and the bounced light. only for shots that are `pale`"""
    E=lambda n:np.load(f'{w.dir}/light_f8_{n}.npy',mmap_mode='r')
    if b is None or k<=0:
        if getattr(w,'hour7',False):D.wood_putE(w.w,p(f32(E(a))));w.hour7=False
        return
    x,y=LIGHT[w.letter,a]['sky'],LIGHT[w.letter,b]['sky'];w.mood('morning',**{n:tuple(mix(x[n],y[n],k)) if isinstance(x[n],tuple) else float(mix(x[n],y[n],k)) for n in x});D.wood_putE(w.w,p(f32(E(a)*np.float32(1-k)+E(b)*np.float32(k))));w.hour7=True
def lying(d,at,head,face):
    """a pose that lies in the air: head = where the top of his head points, face = where his face looks (places in the world). at: the middle of his belly"""
    y=A(head,float);y/=np.linalg.norm(y);z=A(face,float);z=z-y*(z@y);z/=np.linalg.norm(z);P=posed({**d,'pitch':0.,'roll':0.},at,0.);P.R=np.stack([np.cross(y,z),y,z],1)*P.size;P.at=A(at,float)-P.R@A([0,.13,0]);return P
def breath(T,c,k,n=40,r=.10,high=.40,low=-.30,s=.0042):
    """its warm breath, made visible: specks of dust that fly up and shine"""
    if k<=.01:return None
    q=np.random.default_rng(3).random((n,6));u=(q[:,0]+T*(1.6+1.2*q[:,1]))%1.;a=q[:,2]*6.283+T*(.8+q[:,3])*(1-2*(q[:,4]>.5));R=r*(.25+.75*q[:,5]**.5);o=grid(A(c,float)+np.stack([np.cos(a)*R,low+(high-low)*u,np.sin(a)*R],1),A([1,0,0.]),A([0,1.,0]),A([0,0,1.]),s*(.5+q[:,3])*np.sin(np.pi*u)**.6*k,np.tile(A([.8,.62,.36]),(n,1)));o[:,15:18]=A([1.5,1.0,.45]);return o
@contextlib.contextmanager
def blown(w,T,k):
    """a warm breath from below: for one picture all his fur bends upward, the tips most, and flutters. k: 0 not at all, 1 well blown"""
    him=w.him;old=him.pose
    if k<=.01:yield;return
    def pose(P,**q):
        v,f=old(P,**q);n=len(him.V0)-1200                       # the last 1200 points are his claws: they do not bend
        if len(v)>n:
            if getattr(him,'long7',None) is None:him.long7=np.linalg.norm(him.V0[:n,:3]-him.root[:n],axis=1);him.long7[him.quill[0]:him.quill[0]+him.quill[1]]*=.28;him.own7=him.root[:n]@A([37.,0,23.])       # the long quills are stiff
            v=v.copy();L=him.long7*P.size;v[:n,1]+=(L*k*(.85+.30*np.sin(T*30.-him.root[:n,1]*34.+np.sin(him.own7)*1.2))).astype(v.dtype)
        return v,f
    him.pose=pose
    try:yield
    finally:del him.pose
class P7(Shot):
    """the seat, in the pale light: everything in shade but one patch of sun"""
    wood,light='C','pale'
    def setup(s):
        w=s.w;w.mood('morning',**w.q['sky'])                       # its own sun first: the shot before may have left another one, and the roof cuts its gap toward the sun
        s.c=A([SEAT[0],w.y(*SEAT),SEAT[1]]);s.t=A([TOP[0],w.y(*TOP),TOP[1]]);s.sunny=dict(gaps=[(SEAT,.06,.42)],far=[roof(w,s.c+A([0,.11,0]),.265)])
    def on(s,x,z,up=0.):x,z=s.c[0]+x,s.c[2]+z;return A([x,s.w.y(x,z)+up,z])
    def things(s,T,thump=None):
        """moss, cap and feather lie about on the needles. a thump makes them hop, and the feather takes its time coming down"""
        a=b=0.;f=0.;r=0.
        if thump is not None and T>=thump:
            t=T-thump;a=max(0.,.62*t-4.9*t*t);b=max(0.,.78*t-4.9*t*t);u=min(t/1.35,1.);f=.115*math.sin(math.pi*min(t/.36,1)*.5) if t<.18 else .115*(1-ss(.18,1.35,t))*1.;r=math.sin(t*6.2)*(1-u)*ss(0,.15,t)
        w=s.w;q=s.on(-.415+.04*r,.10,.066+f);z=A([.88,.20,-.10]);z/=np.linalg.norm(z);y=A([-.10,.45,.90]);y-=z*(z@y);y/=np.linalg.norm(y);R=rot(.22*r,.10*r,.30*r)@np.stack([np.cross(y,z),y,z],1)
        return [w.things.cushion(s.on(-.47,-.03,-.004+a),.6),w.things.cap(s.on(.46,.0,.038+b),.4,R=rot(.5,.25,-1.05-b*2)),w.things.feather(q,R=R,curl=.35,T=T)]
    def first(s,T):
        """the camera of the very first picture (act1.patch), and it goes on creeping in"""
        u=(T-111.94)/2.35;u=u if u<1 else 1+.45*(1-math.exp(-(u-1)/.45));return s.c+mix((-.62,.50,2.05),(-.42,.44,1.70),u),s.c+A([.02,.13,-.05])
class crumble(P7):
    """the tower goes to crumbs under him, and he comes down with it. the gold goes out with it"""
    name,a,b='crumble',111.95,112.40
    def setup(s):
        """it starts from the very picture act 6 ends with: his body, the top of the tower and the camera are asked from there"""
        super().setup();import act6;q={};old=act6.show,act6.cam;s.last=B=act6.beside(s.w)
        act6.show=lambda w,T,him=None,**k:q.update(him=him,**k);act6.cam=lambda e,to,fov=40,T=0.,**k:q.update(eye=A(e,float),to=A(to,float),fov=fov)
        try:B.draw(s.a-1/60)
        finally:act6.show,act6.cam=old
        s.q=q;s.tw=B.t;s.top0=B.t.top(HI);s.gate=q.get('gaps') or [];s.kp=q.get('key')
    def draw(s,T):
        w,c,Q=s.w,s.c,s.q;t=T-s.a;k=min(t/(s.b-s.a),1.);h=HI*(1-k**1.7);dim=ss(.04,.36,t);hour(w,'pale','first',1-dim);s.ex=float(mix(1.65*s.last.ex/1.20,1.,dim))
        go=ss(.02,.42,t);foot=mix(s.top0-A([0,HI,0]),c,go);off=foot-(s.top0-A([0,HI,0]));up=A([0,h,0]);at=foot+up+A([0,.02*k,0])
        d=keys(T,(111.95,{**SIT,'open':1.,'spike':1.}),(112.07,{**FALL,'smile':-.6,'gaze':(0,-.6)},'out'),(112.28,{**FALL,'smile':-.6,'gaze':(0,-.5)}),(112.40,{**CROUCH,'squash':.70,'hands':A(_h(.17,.13,.05)),'spike':1.2},'hit'))
        P=meld(Q['him'],posed(alive(d,T,.4),at,SY),ss(.0,.10,t));P.at=mix(Q['him'].at+off+up-A([0,HI,0]),at,ss(.0,.10,t))
        L=s.tw.cubes(h,.10,fly=.75*ss(.05,.32,t),t=max(t-.05,0)*1.15,keep=(.80+.22*ss(.0,.07,t))*(1-.93*ss(.35,1.,k)));L[:,:3]+=off
        far=[moved(m,off-A([0,.10*ss(.03,.09,t),0])) for m in s.last.block(h)] if t<.088 else [];far+=[roof(w,foot+up*.98+A([0,.06,0]),float(mix(1.6,.30,dim)))] if h<1.9 else []
        ks=s.kp if isinstance(s.kp,(int,float)) else 3.;show(w,T,P,far=far,loose=[L,crumbs(T,111.97,foot+up*.98,60,.030,1.2,1.4,.45,.8,ground=float(c[1]))],key=float(mix(ks*.625,.5,dim)),glow=float(mix(.30,.12,dim)),eyes=.012+.004*dim,gaps=[((foot[0],foot[2]),h*.98,float(mix(1.0,.45,dim)))])
        e,to=s.first(T);q=ss(.03,.40,t);b0=s.top0+off+up-A([0,HI,0]);lag=A([0,.16*math.sin(math.pi*min(k*1.1,1)),0]);return cam(mix(b0+Q['eye']-s.top0,e+up*.97,q)+lag,mix(b0+Q['to']-s.top0,to+up*.97,q),mix(Q['fov'],33,q)+7*math.sin(math.pi*k),T)
class patch2(P7):
    """the first picture again: one patch of sun, his dance, and he sits. the ground holds. he waits. he looks down. he moves over and pats the free place beside him"""
    name,a,b,ex='patch2',112.40,115.95,1.08
    def draw(s,T):
        w,c=s.w,s.c;hour(w,'pale');jy=0.;o=A([0,.004,0]);lf=s.on(-.155,.0,.004)
        if T<113.90:
            P=dance(T,TUNE2,c+o,SY,sit=True);P.open=min(P.open,1-.62*ss(113.80,113.90,T))
        else:
            pat=max(ss(t-.07,t,T)*(1-ss(t+.02,t+.09,T)) for t in(115.14,115.30,115.45));B={**SIT,'open':.38};ph=A([SIT['hands'][0],(.225,.110-.085*pat,.085)])
            D={**SIT,'gaze':(.85,-.75),'tilt':-.06,'lean':.08,'smile':1.,'hands':ph}
            d=keys(T,(113.90,{**B,'squash':.82}),(114.15,B),(114.28,{**SIT,'open':.42,'squash':.90}),(114.40,{**SIT,'squash':.94,'gaze':(-.8,.05),'smile':.4}),(114.58,{**SIT,'gaze':(.8,.05),'smile':.3}),(114.72,{**SIT,'gaze':(0,-.95),'lean':.26,'smile':-.2}),(114.82,{**SIT,'gaze':(0,-.95),'lean':.26,'smile':-.3,'squash':.80}),(114.89,{**SIT,'squash':1.02,'lean':.0,'gaze':(.4,-.3),'hands':A(_h(.150,.070,.06))}),(114.95,{**SIT,'squash':.80,'gaze':(.6,-.5)},'hit'),(115.06,D),(115.46,D),(115.58,{**CROUCH,'squash':.66,'gaze':(0,.2),'smile':.4}),(115.66,{**UP,'smile':.5}),(115.82,{**UP,'feet':A(_h(.08,.0,.10)),'smile':.5}),(115.95,{**SIT,'hands':A(_h(.165,.220,.02)),'spike':1.2,'open':.6},'hit'))
            j=ss(114.82,114.95,T);at=mix(c+o,lf,j);at[1]+=.05*4*j*(1-j)
            if T>115.62:u=(T-115.62)/.33;at=mix(lf,c+o,ss(0,1,u));jy=.205*4*u*(1-u);at[1]+=jy
            P=posed(alive(d,T,.5),at,SY)
        show(w,T,P,things=s.things(T),loose=[crumbs(T,111.98,c+A([0,.6,0]),46,.018,.8,.2,.4,1.5,ground=float(c[1])),crumbs(T,112.41,c,26,.010,.5,.5,.25,.9)],key=(c+A([-.60,.74,1.05]),.55+2.*jy),more=[(c+A([.55,.85,.90]),.10,A([1.5,1.15,.70])*jy/.2,0.)] if jy>0 else (),**s.sunny)
        e,to=s.first(T);z=e-to;return cam(e+A([0,.30*jy,0])+z*(.10*ss(115.45,115.72,T)),to+A([0,.62*jy,0]),33,T)
class drop(P7):
    """thump. as hard as he can. a little dust. nothing. he waits, and the wood is very big and very still"""
    name,a,b,ex='drop',115.95,116.95,1.38
    def draw(s,T):
        w,c=s.w,s.c;hour(w,'pale');Z={**SIT,'hands':A(_h(.140,.030,.070))}
        d=keys(T,(115.95,{**Z,'squash':.58,'open':.12,'spike':1.5}),(116.08,{**Z,'squash':.98,'open':.12,'spike':1.0},'out'),(116.20,{**Z,'open':.12}),(116.34,{**Z,'open':.12}),(116.45,{**Z,'open':1.,'gaze':(0,-.7),'smile':.2}),(116.64,{**Z,'gaze':(0,-.8),'smile':.0,'lean':.10}),(116.78,{**Z,'gaze':(-.15,.10),'smile':-.4}),(116.95,{**Z,'gaze':(-.15,.10),'smile':-.6,'squash':.84}))
        show(w,T,posed(alive(d,T,.5),c+A([0,.004,0]),SY-.08),things=s.things(T,115.95),loose=[crumbs(T,115.95,c,110,.013,1.15,.85,.17,.8,col=(.30,.17,.075)),crumbs(T,115.95,c,40,.017,.8,1.0,.17,.7)],key=2.6,more=[(c+A([.65,.75,.90]),.10,(.62,.47,.28),0.)],**s.sunny)
        u=(T-115.95);return cam(c+mix((-.58,.62,2.20),(-.53,.57,2.02),u),c+A([.10,.20,-.10]),37,T)
class drop2(P7):
    """he lays his ear on the ground and listens. he scratches at it very softly, as at a closed door. he lifts his head, and the sun comes up on his face"""
    name,a,b,ex='drop2',116.95,118.65,1.10
    def draw(s,T):
        w,c=s.w,s.c;S=(117.30,117.64,117.95);k=sum(ss(t,t+.13,T)*(1-ss(t+.15,t+.27,T)) for t in S);up=sum(ss(t+.13,t+.20,T)*(1-ss(t+.22,t+.34,T)) for t in S)+(1-ss(117.12,117.30,T))
        sun=ss(118.18,118.60,T);hour(w,'pale','fresh',sun);s.ex=1.10-.055*sun;sunny=dict(gaps=[(SEAT,.06,.42+.95*sun)],far=[roof(w,s.c+A([0,.11,0]),.265+.85*sun)])
        L=P_(pitch=.22,roll=-1.18,squash=.92,open=.62,spike=.55,smile=-.1,gaze=(.35,-.15));M={**LOOKDOWN,'pitch':.25,'roll':-.55,'gaze':(.4,-.6)}
        d=keys(T,(116.95,M),(117.14,L,'hit'),(117.30,L),(117.64,{**L,'open':.70,'gaze':(.55,-.1)}),(118.05,{**L,'open':.70,'gaze':(.55,-.1),'smile':-.4}),(118.22,{**L,'open':.40,'gaze':(.1,-.3),'smile':-1.}),(118.36,{**L,'open':.42,'smile':-1.}),(118.50,{**STAND,'open':1.,'gaze':(-.5,.6),'smile':-.2,'spike':1.}),(118.65,{**CROUCH,'yaw':-.5,'gaze':(-.7,.6),'smile':.4}))
        lie=ss(116.95,117.12,T)*(1-ss(118.32,118.50,T));P=posed(alive(d,T,.6),c+A([-.10,.004-.030*lie,0]),SY+d['yaw']);g=lambda x,z,u=0.:s.on(x,z,.016+u)
        P.hands=[mix(P.hands[0],own(P,g(-.145,.11)),lie),mix(P.hands[1],own(P,g(.115-.055*k,.150,.030*up)),lie)];P.feet=[mix(P.feet[0],own(P,g(-.27,.07,-.01)),lie),mix(P.feet[1],own(P,g(-.25,-.03,-.01)),lie)]
        show(w,T,P,things=s.things(T),loose=[crumbs(T,t+.05,g(.05,.17),5,.006,.18,.25,.02,.7,seed=j) for j,t in enumerate(S)],key=.6+.5*sun,keyc=mix((1,1.05,1.2),(1.35,1.12,.80),sun),**sunny)
        q=ss(118.30,118.56,T);return cam(c+mix((.10,.21,1.12),(.08,.20,1.02),(T-s.a)/1.7)+A([-.06,.10,.26])*q,c+A([.05,.095,0])+A([-.07,.055,0])*q,34,T)
class F7(P7):
    """fresh morning"""
    light='fresh'
class runup2(F7):
    """the same run up the ant hill, the same stumble, the same jump, bottom first. this time he hopes for a hole"""
    name,a,b,ex='runup2',118.65,119.95,1.15
    def setup(s):super().setup();s.way=Path(on_even(s.w),[(.72,1.30),(.44,1.13),(.12,.93),(-.16,.76)])
    def draw(s,T):
        w=s.w;n=RUNUP2;way=s.way;i=max(sum(t<=T for t in n)-1,0);t0=n[i];t1=n[min(i+1,7)];u=min(max((T-t0)/max(t1-t0,.01),0),1);k=min((i+u)/6.,1.);at,y=way.at(k*(way.L-.02));y+=.60+.30*k;trip=ss(119.20,119.31,T)*(1-ss(119.36,119.47,T))
        P=walk((i+u-.25*math.sin(2*math.pi*u)/(2*math.pi))*.5,at,y,stride=.15,run=.75,spike=1.15);P.lift+=.03*math.sin(math.pi*u);P.lean+=.42*trip-.10;P.B=rot(0,P.lean,P.tilt);P.gaze=(.10,.30*(1-trip))
        if trip>0:P.hands=[mix(h,(sx*.16,.02,.17),trip) for h,sx in zip(P.hands,(-1,1))]
        if T>119.78:
            j=min((T-119.78)/.17,1);W=P;a0=way.at(way.L-.02)[0];a1=A([TOP[0],even(w)(*TOP)+.07,TOP[1]]);at=mix(a0,a1,ss(0,1,j));at[1]+=.20*math.sin(math.pi*j**1.1);yy=y+(.12+2*math.pi-y if y>math.pi/2 else .12-y)*ss(0,1.,j)
            P=posed(keys(T,(119.78,CROUCH),(119.87,{**UP,'smile':1.}),(119.95,{**SIT,'hands':A(_h(.150,.215,.02)),'spike':1.4})),at,yy);q=ss(0,.60,j);P.hands=[mix(m,n_,q) for m,n_ in zip(W.hands,P.hands)];P.feet=[mix(m,n_,q) for m,n_ in zip(W.feet,P.feet)]
        e=A([-.86,1.40,2.00]);e=mix(e,e+A([.10,.16,-.10]),(T-s.a)/1.3)
        show(w,T,P,loose=[crumbs(T,t,way.at(min(j/6.,1)*(way.L-.02))[0],12,.006,.5,.8,.06,.6,seed=j) for j,t in enumerate(n) if t<=T],key=(P.at+A([0,.14,0])+(e-P.at)/np.linalg.norm(e-P.at)*.60+A([.12,.10,.0]),17.),keyc=(1.25,1.08,.85),gaps=[((-.28,.55),.0,.40),((.42,1.15),.0,.50)])
        return cam(e,mix(P.at+A([0,.12,0]),(.0,1.0,.95),.30)+A([0,.13*math.sin(math.pi*ss(119.74,120.02,T)),0]),42,T,near=.05)
SOFA={**SIT,'squash':1.10,'lean':0.,'lift':0.,'feet':A([(.020,-.084,.030),(-.018,-.066,.082)]),'hands':A(_h(.115,.216,-.052)),'open':.62,'spike':.75,'smile':1.,'gaze':A([.0,.05])}       # flat on his back: legs long and crossed, hands behind his head, elbows out
class Hill(F7):
    """one long picture on the ant hill, 119.95 to 123.95: plop, up, he lies back on thin air, bump, bump, and off they slide"""
    name,a,b='in',119.95,122.45
    TICKS=(120.94,121.04,121.10,121.15,121.22,121.30);LIE=(120.86,121.14)                    # LIE: when he lies back. before that he stands in the air and beams
    def setup(s):super().setup();s.g=even(s.w);s.t=A([TOP[0],s.g(*TOP),TOP[1]]);s.way=Path(on_even(s.w),[TOP,(-.30,1.05),(-.26,1.55),(-.16,2.05)])
    def draw(s,T):
        with ground(s.w,s.g):return s.ride(T)
    def air(s,T):return ss(*s.LIE,T)*(1-ss(122.23,122.44,T))
    def eye(s,T):
        """where the camera is and what it looks at, measured from the hole"""
        e=keys(T,(119.95,(-.32,.54,1.40)),(120.45,(-.30,.60,1.34)),(120.80,(-.25,.72,1.34)),(121.16,(-.18,1.00,1.20)),(122.20,(-.08,.98,1.12)),(122.64,(-.24,.60,1.26)),(122.95,(-.30,.44,1.28)),(123.55,(-.32,.46,1.36)))
        q=keys(T,(119.95,(.02,.05,0)),(120.45,(.02,.05,0)),(120.66,(.02,.18,0)),(120.84,(.02,.18,0)),(121.16,(.02,.05,0)),(122.20,(.02,.05,0)),(122.55,(.0,.075,.02)),(122.95,(.0,.045,.03)),(123.55,(.02,.07,.05)));return e,q
    def ride(s,T):
        w=s.w;u=max(T-122.95,0);far=lambda u:s.way.L*(.30*u+.70*u*u);x,yw=s.way.at(far(u));yw=.12+(yw-.12)*ss(0,.4,u);h=w.fr.frame(x[0],x[2],yw,deep=.2);v=ss(0,.5,u);e,to=s.eye(T);air=s.air(T);open_=ss(120.60,120.78,T)*(1-ss(122.24,122.45,T));wide=.18+.09*open_
        fl=keys(T,(119.95,-.10),(120.04,-.155,'out'),(120.54,-.155),(120.80,-1.0),(122.20,-1.0),(122.46,-.125),(122.54,-.12),(122.64,-.215,'hit'),(122.80,-.215),(122.95,-.150))
        y=keys(T,(119.95,.06),(120.04,-.145,'hit'),(120.30,-.140),(120.46,-.152),(120.66,.135,'out'),(120.78,.120),(120.90,.128),(121.10,.10),(122.28,.10),(122.45,-.115,'hit'),(122.55,-.02,'out'),(122.64,-.205,'hit'),(122.78,-.19),(122.95,-.135,'out'),(123.4,-.125),(123.95,-.140))
        J={**STAND,'hands':A(_h(.165,.235,.03)),'spike':1.2}
        d=keys(T,(119.95,{**SIT,'hands':A(_h(.150,.215,.02)),'spike':1.4}),(120.04,{**STAND,'squash':.72,'hands':A(_h(.170,.200,.02)),'spike':1.45},'hit'),(120.16,{**J,'squash':1.05,'jaw':.75}),(120.32,{**J,'gaze':(.95,.05),'tilt':-.10,'squash':.98,'jaw':.65}),(120.46,{**J,'gaze':(.3,.0),'squash':.78,'hands':A(_h(.150,.120,.06)),'jaw':.35}),(120.62,{**UP,'jaw':1.}),(120.86,{**UP,'squash':1.04,'jaw':.9}),(121.04,UP),(122.24,UP),(122.45,{**J,'squash':.72,'spike':1.45},'hit'),(122.55,{**J,'squash':1.06},'out'),(122.64,{**J,'squash':.70,'open':.35,'spike':1.45},'hit'),(122.80,{**J,'squash':.98,'gaze':(0,.1)}),(122.95,{**J,'squash':.90,'hands':A(_h(.150,.170,.12)),'gaze':(0,-.3)}),(123.15,{**J,'lean':-.18,'gaze':(0,.05),'spike':1.35}),(123.55,{**J,'lean':-.20,'tilt':.14,'spike':1.45}),(123.95,{**J,'lean':-.10,'tilt':-.08,'spike':1.4}))
        P=posed(alive(d,T,.4,2.),h['c']+(h['up'] if u>0 else mix(h['up'],(0,1,0),ss(120.46,120.62,T)*(1-ss(122.3,122.45,T))))*y,yw);sw=0.
        if air>0:
            k=[ss(t-.05,t,T)*(1-ss(t+.01,t+.09,T)) for t in s.TICKS];sw=math.sin(math.pi*1.25*(T-120.94))*ss(120.85,121.3,T)*(1-ss(122.0,122.3,T));f=A(SOFA['feet']).copy();b=bob(T)*ss(121.3,121.5,T);f[1]+=A([-.010,.0,.034])*max(max(k[0::2]),.6*b);f[0]+=A([.012,.0,.030])*max(k[1::2])
            q=keys(T,(120.60,{**SOFA,'open':1.}),(121.14,{**SOFA,'open':.80}),(121.45,{**SOFA,'open':.42}),(121.74,{**SOFA,'open':.42}),(121.90,{**SOFA,'open':.95,'gaze':(-.1,.95)}),(122.14,{**SOFA,'open':.95,'gaze':(-.1,.95)}),(122.30,{**SOFA,'open':1.}));q['feet']=f
            z=A(e)-A(to);z/=np.linalg.norm(z);r=np.cross([0,1.,0],z);r/=np.linalg.norm(r);fz=A([z[0],0,z[2]]);fz/=np.linalg.norm(fz);a=.56+.10*sw
            O=P;P=meld(P,lying(alive(q,T,.4,2.),s.t+A([0,.150+.014*abs(sw)+.010*math.sin(T*2.6),0])+r*(.016*sw+.045)+fz*.06,r*math.cos(a)+A([0,math.sin(a),0]),A([0,math.cos(.72),0])+fz*math.sin(.72)-r*.25),air);L_=q['hands'];P.hands=[mix(a_,b_,air)+A([m*.05,0,-.05])*4*air*(1-air) for a_,b_,m in zip(O.hands,L_,(-1,1))];P.feet=[mix(a_,b_,air) for a_,b_ in zip(O.feet,q['feet'])]
        z=keys(T,(119.95,.15),(120.10,1.25,'out'),(120.24,.94),(120.36,1.),(120.60,1.),(120.74,1.42,'out'),(120.92,1.15),(121.10,1.22),(122.00,1.22),(122.42,1.));r=max(pulse(T,[(119.95,1.)],.80),pulse(T,[(122.45,.7),(122.64,1.)],.62),.42*v)
        L=[crumbs(T,119.96,s.t,80,.022,1.0,1.9,.2,1.),crumbs(T,120.62,s.t,14,.012,.3,.4,.15,.7)]+[crumbs(T,t,x,46,.016,.9,1.3,.2,.9) for t in(122.45,122.64)]+[crumbs(T,t,s.way.at(far(t-122.95))[0],9,.013,.8,.8,.20,.6,seed=int(t*31)) for t in np.arange(123.0,123.95,.06) if t<=T]
        show(w,T,P,things=[laugh(P)] if P.jaw>.03 else [],friend=dict(x=x[0],z=x[2],yaw=yw,floor=fl,half=wide,top=.14,lip=.02,size=z,lean=.9*v,droop=[.30*v]*3,at=(1.22+.20*open_,-.80+.28*open_),look=P.out(P.body((0,.17,0))) if 120.3<T<122.6 else None,wag=.5*settle(T,120.05,down=.3)+.30*math.sin(T*9)*ss(120.3,120.6,T)*(1-ss(120.8,121.1,T))+.30*sw+.4*settle(T,122.45)+.5*settle(T,122.64)+.25*v*math.sin(T*17)),crush=crushed(w,x,r,2,wide=True) if T<122 else crushed(w,x,r,1),loose=part(L,x+e,P),key=.45,gaps=[((x[0],x[2]),.05,.55)])
        return cam(x+e,x+to,mix(36,39,ss(120.4,120.9,T)),T)
class in_(Hill):
    """and he falls in! three blades spring up. when the floor goes he does not pedal any more: he stands in the air and beams, wide-eyed, and the blades shoot up. then he lies back on it, feet crossed over the black. somebody has him"""
    name,a,b='in',119.95,122.45
class catch2(Hill):
    """bump, bump, it has caught him. and off they go: down the ant hill, he in it like in a sledge"""
    name,a,b='catch2',122.45,123.95
class catch22(F7):
    """whee, and out. no floor again: seen from above he swims on his back through the air, head to the left this time, long, long, short. underneath it comes along"""
    name,a,b='catch22',123.95,125.95
    def setup(s):super().setup();s.way=Path(on_even(s.w),[(.02,2.52),(.28,2.72),(.54,2.86),SEAT])
    def draw(s,T):
        w=s.w;run=lambda t:s.way.L*keys(t,(123.95,.0),(124.55,.40,'out'),(125.95,1.));x,_=s.way.at(run(T));bx,_=s.way.at(run(T-.10*ss(124.6,124.9,T)*(1-ss(125.6,125.9,T))));yw=SY+math.pi/2;h=w.fr.frame(bx[0],bx[2],yw,deep=.2);air=ss(124.60,124.86,T)*(1-ss(125.74,125.90,T))
        W=A([-.955,0,.296]);r=A([.296,0,.955]);go=A([.733,0,.680])                                                # W: where the camera stands (to the west). r: right in the picture. go: his way over the ground
        fl=keys(T,(123.95,-.15),(124.52,-.15),(124.78,-1.0),(125.68,-1.),(125.95,-.14));y=keys(T,(123.95,-.085),(124.02,-.115,'hit'),(124.20,-.075,'out'),(124.42,-.110),(124.66,.140,'out'),(125.0,.105),(125.45,.125),(125.70,.145),(125.95,-.06,'hit'))
        J={**STAND,'hands':A(_h(.165,.225,.03)),'spike':1.3,'lean':-.30,'gaze':(0,.45)}
        d=keys(T,(123.95,{**J,'squash':.84}),(124.02,{**J,'squash':.70,'open':.5},'hit'),(124.18,{**J,'squash':1.05}),(124.42,{**J,'squash':.76,'hands':A(_h(.150,.110,.05))}),(124.62,{**UP,'gaze':(0,.45)}),(125.74,{**UP,'gaze':(0,.3)}),(125.95,{**FALL,'smile':1.,'lean':-.25,'gaze':(0,.4)}))
        P=posed(alive(d,T,.3,2.),bx+A([0,y,0]),math.atan2(W[0],W[2]))
        if air>0:
            def arm(sd,t0):f=-(T-t0)/.70*2*math.pi;return A([sd*(.165+.045*max(math.sin(f),0)),.150+.125*math.cos(f),.035-.075*math.sin(f)*(1 if math.sin(f)<0 else .5)])
            kick=[124.64,124.94,125.04,125.10,125.15,125.22,125.30,125.48,125.65,125.80];i=sum(t<=T for t in kick);e=(-1)**i;j=min((T-kick[i-1])/.07,1.) if i else 1.;m=e*(2*j-1)
            q=alive({**SOFA,'squash':1.06,'spike':.9,'open':.95,'gaze':A([0.,.0]),'hands':A([arm(-1,124.99),arm(1,124.64)]),'feet':A([(-.052,-.058,.045+.036*m),(.052,-.058,.045-.036*m)])},T,.3,2.)
            O=P;hd=A([0,.08,0])-W*.20-r*.95;P=meld(P,lying(q,x+A([0,y+.075,0])-r*.05,hd,A([0,.88,0])+W*.42-r*.10*math.sin(math.pi*(T-124.64)/.70)),air);P.hands=[mix(a_,b_,air)+A([n*.05,0,0])*4*air*(1-air) for a_,b_,n in zip(O.hands,q['hands'],(-1,1))];P.feet=[mix(a_,b_,air) for a_,b_ in zip(O.feet,q['feet'])]
        up=ss(123.98,124.70,T);e=x+W*mix(1.00,.74,up)+A([0,mix(.92,1.28,up),0]);L=[crumbs(T,123.95,x,60,.016,1.,1.5,.2,1.),crumbs(T,124.62,x,12,.012,.3,.4,.15,.7)]
        show(w,T,P,friend=dict(x=bx[0],z=bx[2],yaw=yw,floor=fl,half=.18+.07*ss(124.58,124.76,T)*(1-ss(125.70,125.93,T)),look=P.out(P.body((0,.17,0))),at=(-1.24,.30),wag=.5*settle(T,123.95)+.22*math.sin(T*8)*air,droop=[.12]*3),crush=crushed(w,x,pulse(T,[(123.95,1.)],.60),1),loose=part(L,e,P),key=(P.out(P.body((0,.13,0)))+W*.50+A([0,.62,0])+r*(.30-.60*air),30.),keyc=(1.15,1.05,.95),gaps=[((x[0]+.10,x[2]+.16),.05,.58)])
        return cam(e,x+A([0,mix(.02,.10,up),0])+r*.03,40,T)
class catch23(F7):
    """plop, back in. and now he holds on to it: three blades of grass, his arm round them, his cheek against them"""
    name,a,b='catch23',125.95,127.15
    def draw(s,T):
        w=s.w;h=w.fr.frame(*SEAT,SY,deep=.2);fl=keys(T,(125.95,-.115),(126.28,-.115),(126.62,-.065),(126.96,-.065),(127.15,-.20,'hit'));hug=ss(126.32,126.62,T)
        y=keys(T,(125.95,-.080),(126.03,-.107),(126.18,-.075),(126.32,-.100),(126.62,-.055),(126.94,-.055),(127.15,-.15))
        J={**STAND,'hands':A(_h(.165,.190,.03)),'spike':1.2};H={**STAND,'yaw':.10,'tilt':-.24,'open':.38,'spike':.6,'squash':.97,'smile':1.,'gaze':(.25,-.1),'hands':A([(-.150,.085,.070),(.208,.120,-.020)])}
        d=keys(T,(125.95,{**J,'squash':.86,'open':.8}),(126.03,{**J,'squash':.76,'open':.55}),(126.18,{**J,'squash':1.04}),(126.34,{**J,'yaw':.20,'gaze':(1.,.0),'hands':A([(-.155,.130,.060),(.225,.200,.000)])}),(126.62,H),(126.90,{**H,'open':.28}),(127.13,{**H,'open':1.,'tilt':-.05,'spike':1.1,'gaze':(0,.05),'hands':A([(-.165,.170,.050),(.190,.190,.010)])}))
        P=posed(alive(d,T,.5,1.1),h['c']+h['up']*y+side(h)*.040*hug,SY+d['yaw']);u=ss(0,1.1,T-s.a);e=s.c+mix((-.40,.27,.92),(-.33,.24,.76),u)
        show(w,T,P,friend=dict(x=SEAT[0],z=SEAT[1],yaw=SY,floor=fl,at=(1.20,.10),look=P.at+A([0,.20,0]) if T>126.5 else None,wag=.5*settle(T,125.95)+.10*math.sin(T*16)*ss(126.65,126.85,T)),crush=crushed(w,h['c'],pulse(T,[(125.95,1.)],.55),1),loose=part([crumbs(T,125.95,h['c'],46,.013,1.,1.4,.2,1.)],e,P),key=.55,gaps=[(SEAT,.05,.60)])
        return cam(e,s.c+mix((.03,.085,.0),(.055,.105,0),u),35,T)
class stairs4(F7):
    """down the earth stairs on his bottom, like a child. and this time the last thump is there: arms up! then the warm breath comes, and brings his feather"""
    name,a,b='stairs4',127.15,128.29
    N=(127.15,127.45,127.64,127.95)
    def setup(s):
        super().setup();w=s.w;s.cut=Cut(w.y,SEAT[0]-.05,SEAT[1]+.05,SY);s.R,s.P=stairs(3,-.36,step=(.20,.150),wide=.40,room=(.62,.48),tall=.44,down0=.19);u,v=s.P[-1];s.end=(u-.07,v);s.P[-1]=s.end;s.far=[s.cut.open(s.R+[(u+.13,u+.40,v-.52,v+1.0)])];s.pts=[s.cut.at(u,v+.004,-.20) for u,v in s.P];q=s.cut.at(-.30,0,-.21);s.sky=w.fr.frame(q[0],q[2],SY,.17,.30)
    def draw(s,T):
        w,c=s.w,s.cut;pl,i,u,hit=bumps(T,s.N,s.pts,.07);b=ss(128.0,128.14,T);X={**SIT,'hands':A(_h(.128,.030,.066)),'spike':.95};V={**SIT,'squash':1.0,'hands':A(_h(.150,.275,.03)),'spike':1.35,'lean':-.06}
        d=keys(T,(127.15,X),(127.82,X),(127.95,{**V,'squash':.80},'hit'),(128.06,{**V,'squash':1.04},'out'),(128.29,{**V,'spike':1.55,'hands':A(_h(.170,.225,.03))}));d['squash']*=1-.22*hit*(i<3);d['tilt']+=.15*(-1)**i*(1-u)*(i<3)
        if i<3:d['hands']=A(d['hands'])+A([0,.045,0])*4*u*(1-u)
        k=min(max((T-127.96)/.33,0),1.2);f=c.at(s.end[0]+.265-.02*math.sin(k*3),s.end[1]+.165-.36*k,-.10);F=w.things.feather(f,R=rot(0,0,.10+.26*math.sin(k*4.5))@rot(0,.95,0)@rot(1.30+.5*k),size=.92,curl=.5,T=T) if T>127.96 else None
        if F is not None:F[0][:,6:9]*=.62
        P=posed(alive(d,T,.4,1.9),pl,SY+.30+.10*b,look=f if T>128.0 else None,much=b);q=ss(127.15,127.95,T)
        with blown(w,T,b):show(w,T,P,friend=dict(x=s.sky['c'][0],z=s.sky['c'][2],yaw=SY,floor=0.,wag=.3*math.sin(T*9),look=P.at,cut=[s.sky]),things=[F],far=s.far,cut=c,loose=[crumbs(T,t,s.pts[j],16 if j<3 else 60,.013,.5 if j<3 else .8,.8,.12,.7,seed=j,ground=float(s.pts[j][1])) for j,t in enumerate(s.N)]+[breath(T,c.at(s.end[0]+.265,s.end[1]-.10,-.14),b)],key=None,more=[(c.at(-.62,.12,.80),.14,(1.05,.80,.56),0.),(c.at(1.1,.7,1.3),.25,(.17,.19,.27),0.),(c.at(s.end[0]+.26,s.end[1]+.16,-.12),.08,A([.50,.36,.18])*b,0.)],gaps=[((SEAT[0]+.10,SEAT[1]+.10),0.,.95)])
        return cam(c.at(*mix((-.20,.16),(.20,.46),q),mix(1.22,1.04,q)),c.at(*mix((-.18,.20),(.25,.585),q),-.1),44,T)
ALL=[crumble,patch2,drop,drop2,runup2,in_,catch2,catch22,catch23,stairs4]
BLOW=[(115.95,.03,5),(119.95,.06,8),(122.64,.04,6),(123.95,.04,6),(125.95,.04,6),(127.95,.05,7)]
