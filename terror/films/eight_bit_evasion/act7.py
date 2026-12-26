"""act 7, wood C, a pale clean morning, then fresh sun. 111.95 to 128.05. the tower falls to crumbs, his friend is gone, the ground holds. he knocks with his bottom, he listens, he runs. and this time he falls in."""
from kit8 import *
from kit8 import _h
from giant import Tower
SY=.12;TOP=(-.30,.60);HI=3.05                   # the same seat, the same place on the ant hill as in act 1
own=lambda P,x:(A(x,float)-P.at)@P.R/P.size**2        # a place in the world, said in his own space: for hands and feet that must be on the ground
def part(L,eye,P,R=.13):
    """flying blocks go round his face, never in front of it: those between the lens and his eyes are moved aside, softly"""
    L=[l for l in L if l is not None and len(l)]
    if not L:return []
    L=np.concatenate(L).copy();e=A(eye,float);f=P.out(P.body((0,.185,.06)));d=f-e;n=np.linalg.norm(d);d/=n;q=L[:,:3]-e;t=q@d;o=q-t[:,None]*d;r=np.linalg.norm(o,axis=1)+1e-6;k=np.clip((n+.03-t)/.10,0,1)*np.clip(t/.10,0,1);W=R*np.clip(t/n,.25,1);L[:,:3]+=o*((np.sqrt(r*r+(W*k)**2)/r)-1)[:,None];return [L]
import contextlib
@contextlib.contextmanager
def matt(w):
    """the bare skin round his mouth shines white when he lies on his back in the sun. for one picture it is made dull, then put back"""
    V=w.him.V0;k=(np.abs(V[:,6:9]-A([.024,.016,.022],np.float32)).max(1)<1e-4);old=V[k,9].copy();V[k,9]=1.;V[k,6:9]*=.55
    try:yield
    finally:V[k,9]=old;V[k,6:9]=A([.024,.016,.022],np.float32)
@contextlib.contextmanager
def ground(w,g):
    """for one picture his friend stands on another ground: g(x,z)"""
    old=w.fr.y;w.fr.y=g
    try:yield
    finally:w.fr.y=old
def smooth(w,lo=(-1.3,-.1),hi=(1.3,2.9),st=.04):
    """the ground without the little holes that the map of heights has on the ant hill: they made the hole jump while it slides"""
    from scipy.ndimage import median_filter,gaussian_filter
    X=np.arange(lo[0],hi[0],st);Z=np.arange(lo[1],hi[1],st);H=gaussian_filter(median_filter(A([[w.y(x,z) for z in Z] for x in X]),7,mode='nearest'),1.0,mode='nearest')
    def g(x,z):
        u=min(max((x-lo[0])/st,0),len(X)-1.001);v=min(max((z-lo[1])/st,0),len(Z)-1.001);i,j=int(u),int(v);a,b=u-i,v-j;return float((H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b)
    return g
_show=show
def show(w,T,him=None,*a,**k):
    with matt(w):_show(w,T,him,*a,**k)
class P7(Shot):
    """the seat, in the pale light: everything in shade but one patch of sun"""
    wood,light='C','pale'
    def setup(s):
        w=s.w;s.c=A([SEAT[0],w.y(*SEAT),SEAT[1]]);s.t=A([TOP[0],w.y(*TOP),TOP[1]]);s.sunny=dict(gaps=[(SEAT,.06,.42)],far=[roof(w,s.c+A([0,.11,0]),.265)])
    def on(s,x,z,up=0.):x,z=s.c[0]+x,s.c[2]+z;return A([x,s.w.y(x,z)+up,z])
    def things(s,T,thump=None):
        """moss, cap and feather lie about on the needles. a thump makes them hop, and the feather takes its time coming down"""
        a=b=0.;f=0.;r=0.
        if thump is not None and T>=thump:
            t=T-thump;a=max(0.,.62*t-4.9*t*t);b=max(0.,.78*t-4.9*t*t);u=min(t/1.35,1.);f=.115*math.sin(math.pi*min(t/.36,1)*.5) if t<.18 else .115*(1-ss(.18,1.35,t))*1.;r=math.sin(t*6.2)*(1-u)*ss(0,.15,t)
        w=s.w;q=s.on(-.36+.04*r,.10,.075+f);lie=A([[.30,.10,.95],[0,0,0],[0,0,0]]);z=A([.80,.42,-.10]);z/=np.linalg.norm(z);y=A([-.10,.45,.90]);y-=z*(z@y);y/=np.linalg.norm(y);R=rot(.22*r,.10*r,.30*r)@np.stack([np.cross(y,z),y,z],1)
        return [w.things.cushion(s.on(-.47,-.03,-.004+a),.6),w.things.cap(s.on(.46,.0,.038+b),.4,R=rot(.5,.25,-1.05-b*2)),w.things.feather(q,R=R,curl=.35,T=T)]
    def first(s,T):
        """the camera of the very first picture (act1.patch), and it goes on creeping in"""
        u=(T-111.94)/2.35;u=u if u<1 else 1+.45*(1-math.exp(-(u-1)/.45));return s.c+mix((-.62,.50,2.05),(-.42,.44,1.70),u),s.c+A([.02,.13,-.05])
class crumble(P7):
    """the tower goes to crumbs under him, and he comes down with it"""
    name,a,b='crumble',111.95,112.40
    def setup(s):super().setup();s.tw=Tower(s.w.y,*SEAT,.25)
    def draw(s,T):
        w,c=s.w,s.c;k=min((T-s.a)/(s.b-s.a),1.);h=HI*(1-k**1.7);t=T-s.a;up=A([0,h,0]);at=c+up+A([0,.02,0])
        P=posed(alive(keys(T,(111.95,{**SIT,'open':1.,'spike':1.}),(112.06,{**FALL,'smile':-.6,'gaze':(0,-.6)},'out'),(112.28,{**FALL,'smile':-.6,'gaze':(0,-.5)}),(112.40,{**CROUCH,'squash':.70,'hands':A(_h(.17,.13,.05)),'spike':1.2},'hit')),T,.4),at,SY)
        L=s.tw.cubes(h,.10,fly=.25+.75*ss(0,.7,k),t=t*1.15,keep=1-.93*ss(.35,1.,k))
        show(w,T,P,loose=[L,crumbs(T,111.95,c+up*.98,60,.030,1.2,1.4,.45,.8,ground=float(c[1]))],key=.5,gaps=[(SEAT,h*.98,.45)],far=[roof(w,c+up*.98+A([0,.06,0]),.30)] if h<1.5 else [])
        e,to=s.first(T);return cam(e+up*.90+A([0,.10,.25])*(1-k),to+up*(1.-.03),33+9*(1-k),T)
class patch2(P7):
    """the first picture again: one patch of sun, his dance, and he sits. the ground holds. he waits. he looks down. he moves over and pats the free place beside him"""
    name,a,b,ex='patch2',112.40,115.95,1.08
    def draw(s,T):
        w,c=s.w,s.c;jy=0.;o=A([0,.004,0]);lf=s.on(-.155,.0,.004)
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
        w,c=s.w,s.c;Z={**SIT,'hands':A(_h(.140,.030,.070))}
        d=keys(T,(115.95,{**Z,'squash':.58,'open':.12,'spike':1.5}),(116.08,{**Z,'squash':.98,'open':.12,'spike':1.0},'out'),(116.20,{**Z,'open':.12}),(116.34,{**Z,'open':.12}),(116.45,{**Z,'open':1.,'gaze':(0,-.7),'smile':.2}),(116.64,{**Z,'gaze':(0,-.8),'smile':.0,'lean':.10}),(116.78,{**Z,'gaze':(-.15,.10),'smile':-.4}),(116.95,{**Z,'gaze':(-.15,.10),'smile':-.6,'squash':.84}))
        show(w,T,posed(alive(d,T,.5),c+A([0,.004,0]),SY-.08),things=s.things(T,115.95),loose=[crumbs(T,115.95,c,110,.013,1.15,.85,.17,.8,col=(.30,.17,.075)),crumbs(T,115.95,c,40,.017,.8,1.0,.17,.7)],key=2.6,more=[(c+A([.65,.75,.90]),.10,(.62,.47,.28),0.)],**s.sunny)
        u=(T-115.95);return cam(c+mix((-.58,.62,2.20),(-.53,.57,2.02),u),c+A([.10,.20,-.10]),37,T)
class drop2(P7):
    """he lays his ear on the ground and listens. he scratches at it very softly, as at a closed door"""
    name,a,b,ex='drop2',116.95,118.65,1.10
    def draw(s,T):
        w,c=s.w,s.c;S=(117.30,117.64,117.95);k=sum(ss(t,t+.13,T)*(1-ss(t+.15,t+.27,T)) for t in S);up=sum(ss(t+.13,t+.20,T)*(1-ss(t+.22,t+.34,T)) for t in S)+(1-ss(117.12,117.30,T))
        L=P_(pitch=.22,roll=-1.18,squash=.92,open=.62,spike=.55,smile=-.1,gaze=(.35,-.15));M={**LOOKDOWN,'pitch':.25,'roll':-.55,'gaze':(.4,-.6)}
        d=keys(T,(116.95,M),(117.14,L,'hit'),(117.30,L),(117.64,{**L,'open':.70,'gaze':(.55,-.1)}),(118.05,{**L,'open':.70,'gaze':(.55,-.1),'smile':-.4}),(118.22,{**L,'open':.40,'gaze':(.1,-.3),'smile':-1.}),(118.36,{**L,'open':.42,'smile':-1.}),(118.50,{**STAND,'open':1.,'gaze':(-.5,.6),'smile':-.2,'spike':1.}),(118.65,{**CROUCH,'yaw':-.5,'gaze':(-.7,.6),'smile':.4}))
        lie=ss(116.95,117.12,T)*(1-ss(118.34,118.48,T));P=posed(alive(d,T,.6),c+A([-.10,.004-.030*lie,0]),SY+d['yaw']);g=lambda x,z,u=0.:s.on(x,z,.016+u)
        P.hands=[mix(P.hands[0],own(P,g(-.145,.11)),lie),mix(P.hands[1],own(P,g(.115-.055*k,.150,.030*up)),lie)];P.feet=[mix(P.feet[0],own(P,g(-.27,.07,-.01)),lie),mix(P.feet[1],own(P,g(-.25,-.03,-.01)),lie)]
        show(w,T,P,things=s.things(T),loose=[crumbs(T,t+.05,g(.05,.17),5,.006,.18,.25,.02,.7,seed=j) for j,t in enumerate(S)],key=.6,**s.sunny)
        q=ss(118.30,118.56,T);return cam(c+mix((.10,.21,1.12),(.08,.20,1.02),(T-s.a)/1.7)+A([-.06,.10,.26])*q,c+A([.05,.095,0])+A([-.07,.055,0])*q,34,T)
class F7(P7):
    """fresh morning"""
    light='fresh'
class runup2(F7):
    """the same run up the ant hill, the same stumble, the same jump, bottom first. this time he hopes for a hole"""
    name,a,b,ex='runup2',118.65,119.95,1.15
    def setup(s):super().setup();s.way=Path(s.w,[(.64,1.86),(.47,1.60),(.17,1.18),(-.16,.76)])
    def draw(s,T):
        w=s.w;n=RUNUP2;way=s.way;i=max(sum(t<=T for t in n)-1,0);t0=n[i];t1=n[min(i+1,7)];u=min(max((T-t0)/max(t1-t0,.01),0),1);k=min((i+u)/6.,1.);at,y=way.at(k*(way.L-.02));y+=.55;trip=ss(119.22,119.31,T)*(1-ss(119.40,119.45,T))
        P=walk((i+u-.25*math.sin(2*math.pi*u)/(2*math.pi))*.5,at,y,stride=.15,run=.75,spike=1.15);P.lift+=.03*math.sin(math.pi*u);P.lean+=.45*trip;P.B=rot(0,P.lean,P.tilt);P.gaze=(-.15,.25*(1-trip))
        if trip>.1:P.hands=[mix(h,(sx*.16,.02,.17),trip) for h,sx in zip(P.hands,(-1,1))]
        if T>119.80:
            j=(T-119.80)/.15;W=P;a0=way.at(way.L-.02)[0];a1=s.t+A([0,.07,0]);at=mix(a0,a1,ss(0,1,j));at[1]+=.20*math.sin(math.pi*min(j,1)**1.1);yy=y+(.12+2*math.pi-y if y>math.pi/2 else .12-y)*ss(0,1.,j)
            P=posed(keys(T,(119.80,CROUCH),(119.87,{**UP,'smile':1.}),(119.95,{**SIT,'hands':A(_h(.150,.215,.02)),'spike':1.4})),at,yy);q=ss(0,.55,j);P.hands=[mix(m,n_,q) for m,n_ in zip(W.hands,P.hands)];P.feet=[mix(m,n_,q) for m,n_ in zip(W.feet,P.feet)]
        e=A([-.92,1.40,2.05]);e=mix(e,e+A([.10,.16,-.10]),(T-s.a)/1.3)
        show(w,T,P,loose=[crumbs(T,t,way.at(min(j/6.,1)*(way.L-.02))[0],12,.006,.5,.8,.06,.6,seed=j) for j,t in enumerate(n) if t<=T],key=(P.at+(e-P.at)/np.linalg.norm(e-P.at)*.75+A([-.10,.25,.10]),1.5),gaps=[((-.28,.55),.0,.30),((.58,1.58),.10,.42)])
        return cam(e,mix(P.at+A([0,.12,0]),(.0,1.0,.95),.30),42,T,near=.05)
REST={**SIT,'pitch':-.68,'squash':.96,'lean':0.,'feet':A([(.030,-.030,.100),(-.022,.004,.108)]),'hands':A(_h(.052,.222,-.072)),'open':.62,'spike':.75,'smile':1.,'gaze':A([.0,-.25])}
class in_(F7):
    """and he falls in! three blades spring up. when the floor goes he does not pedal any more: he lies back on thin air, feet crossed. somebody has him"""
    name,a,b='in',119.95,122.45
    def eye(s,T):return mix((-.62,1.62,2.05),(-.48,1.60,1.84),(T-s.a)/2.5)
    def draw(s,T):
        w,c=s.w,s.t;fl=keys(T,(119.95,-.10),(120.04,-.155,'out'),(120.60,-.155),(120.74,-1.0,'out'));y=keys(T,(119.95,.06),(120.03,-.145,'hit'),(120.30,-.140),(120.46,-.152),(120.66,.135,'out'),(121.0,.105),(121.5,.125),(122.0,.105),(122.30,.130),(122.45,-.10,'hit'))
        J={**STAND,'hands':A(_h(.165,.235,.03)),'spike':1.2};R=dict(REST);f=A(R['feet']).copy();k=[ss(t-.05,t,T)*(1-ss(t,t+.08,T)) for t in(120.94,121.04,121.10,121.15,121.22,121.30)];f[1,1]+=.030*bob(T)+.022*max(k[0::2]);f[0,1]+=.022*max(k[1::2]);R['feet']=f;sw=math.sin(math.pi*(T-120.94))*ss(120.85,121.3,T)*(1-ss(122.1,122.4,T));R['roll']=.10*sw;R['tilt']=.10*sw
        d=keys(T,(119.95,{**SIT,'hands':A(_h(.150,.215,.02)),'spike':1.4}),(120.03,{**STAND,'squash':.72,'hands':A(_h(.170,.200,.02)),'spike':1.45},'hit'),(120.16,{**J,'squash':1.05}),(120.32,{**J,'gaze':(.95,.05),'tilt':-.10,'squash':.98}),(120.46,{**J,'gaze':(.3,.0),'squash':.78,'hands':A(_h(.150,.120,.06))}),(120.62,{**UP}),(120.88,{**R,'yaw':.62}),(121.30,{**R,'yaw':.52,'open':.42}),(121.80,{**R,'yaw':.54,'open':.42}),(121.95,{**R,'yaw':.58,'open':.9,'gaze':(-.3,-.35)}),(122.30,{**R,'yaw':.58,'open':.9}),(122.45,{**FALL,'smile':1.,'yaw':0.},'hit'))
        P=posed(alive(d,T,.4),c+A([.022*sw,y+.012*abs(sw),0]),.12+d['yaw']);z=keys(T,(119.95,.15),(120.10,1.18,'out'),(120.24,.94),(120.36,1.));r=pulse(T,[(119.95,1.)],.80)
        show(w,T,P,friend=dict(x=TOP[0],z=TOP[1],yaw=.12,floor=fl,top=.14,lip=.02,size=z,look=P.at+A([0,.10,0]) if T>120.3 else None,wag=.5*settle(T,120.05,down=.3)+.30*math.sin(T*9)*ss(120.3,120.6,T)*(1-ss(120.8,121.1,T))+.35*sw,cubes=.015 if T<120.62 else 0.),crush=crushed(w,c,r,2,wide=True),loose=part([crumbs(T,119.96,c,80,.022,1.0,1.9,.2,1.),crumbs(T,120.62,c,14,.012,.3,.4,.15,.7)],s.eye(T),P),key=.45,gaps=[((-.28,.55),.0,.34)])
        up=max(y,0);u=ss(120.5,121.0,T);return cam(s.eye(T),c+A([.02,.10+.62*up+.04*u,0]),34+2*u,T)
class catch2(F7):
    """bump, bump, it has caught him. and off they go: down the ant hill, he in it like in a sledge"""
    name,a,b='catch2',122.45,123.95
    def setup(s):super().setup();s.g=smooth(s.w);s.way=Path(type('G',(),dict(y=staticmethod(s.g))),[TOP,(-.30,1.05),(-.26,1.55),(-.16,2.05)])
    def draw(s,T):
        with ground(s.w,s.g):return s.ride(T)
    def ride(s,T):
        w=s.w;u=max(T-122.95,0);go=s.way.L*(.30*u+.70*u*u);x,yw=s.way.at(go);yw=.12+(yw-.12)*ss(0,.4,u);h=w.fr.frame(x[0],x[2],yw,deep=.2);v=ss(0,.5,u)
        fl=keys(T,(122.45,-.12),(122.54,-.12),(122.64,-.215,'hit'),(122.80,-.215),(122.95,-.150));y=keys(T,(122.45,-.115),(122.55,-.02,'out'),(122.64,-.205,'hit'),(122.78,-.19),(122.95,-.135,'out'),(123.4,-.125),(123.95,-.140))
        J={**STAND,'hands':A(_h(.170,.235,.03)),'spike':1.2}
        d=keys(T,(122.45,{**J,'squash':.72,'spike':1.45}),(122.55,{**J,'squash':1.06},'out'),(122.64,{**J,'squash':.70,'open':.35,'spike':1.45},'hit'),(122.80,{**J,'squash':.98,'gaze':(0,.1)}),(122.95,{**J,'squash':.90,'hands':A(_h(.150,.170,.12)),'gaze':(0,-.3)}),(123.15,{**J,'lean':-.18,'gaze':(0,.05),'spike':1.35}),(123.55,{**J,'lean':-.20,'tilt':.14,'spike':1.45}),(123.95,{**J,'lean':-.10,'tilt':-.08,'spike':1.4}))
        P=posed(alive(d,T,.4),h['c']+h['up']*y,yw);r=max(pulse(T,[(122.45,.7),(122.64,1.)],.62),.42*v);E=crushed(w,x,r,1)
        L=[crumbs(T,t,x,46,.016,.9,1.3,.2,.9) for t in(122.45,122.64)]+[crumbs(T,t,s.way.at(s.way.L*(.30*(t-122.95)+.70*(t-122.95)**2))[0],9,.013,.8,.8,.20,.6,seed=int(t*31)) for t in np.arange(123.0,123.95,.06) if t<=T]
        q=ss(0,.6,u);e=x+mix((-.30,.42,1.22),(-.32,.46,1.36),q);L=part(L,e,P)
        show(w,T,P,friend=dict(x=x[0],z=x[2],yaw=yw,floor=fl,top=.14,lip=.022,lean=.9*v,droop=[.30*v]*3,wag=.4*settle(T,122.45)+.5*settle(T,122.64)+.25*v*math.sin(T*17)),crush=E,loose=L,key=.45,gaps=[((x[0],x[2]),.05,.55)])
        return cam(e,x+mix((.0,.045,.03),(.02,.07,.05),q),38,T)
class catch22(F7):
    """whee, and out. no floor again: he swims on his back through the air, long, long, short. underneath it comes along"""
    name,a,b='catch22',123.95,125.95
    def setup(s):super().setup();s.way=Path(s.w,[(.05,2.30),(.38,2.62),(.60,2.82),SEAT])
    def draw(s,T):
        w=s.w;go=s.way.L*keys(T,(123.95,.0),(124.55,.46,'out'),(125.95,1.));x,_=s.way.at(go);yw=SY;h=w.fr.frame(x[0],x[2],yw,deep=.2);air=ss(124.62,124.80,T)*(1-ss(125.78,125.90,T))
        fl=keys(T,(123.95,-.15),(124.60,-.15),(124.76,-1.0,'out'),(125.80,-1.),(125.93,-.14,'hit'));y=keys(T,(123.95,-.085),(124.00,-.110,'hit'),(124.20,-.075,'out'),(124.42,-.110),(124.66,.140,'out'),(125.0,.105),(125.45,.125),(125.70,.145),(125.95,-.06,'hit'))
        def arm(sd,t0):f=(T-t0)/.70*2*math.pi;return A([sd*(.150+.045*max(math.sin(f),0)),.150+.120*math.cos(f),.030-.120*math.sin(f)*(1 if math.sin(f)<0 else .35)])
        B={**SIT,'pitch':-.92,'squash':1.0,'lean':0.,'spike':.9,'open':.95,'smile':1.,'yaw':-.72,'roll':.0,'gaze':A([-.2,-.35]),'hands':A([arm(-1,124.64),arm(1,124.98)])}
        kick=[124.64,124.94,125.04,125.10,125.15,125.22,125.30,125.48,125.65,125.80];i=sum(t<=T for t in kick);e=(-1)**i;j=(T-kick[i-1])/.055 if i else 1.;m=e*(2*min(j,1.)-1);B['feet']=A([(-.055,-.035,.085+.034*m),(.055,-.035,.085-.034*m)])
        J={**STAND,'hands':A(_h(.165,.225,.03)),'spike':1.3}
        d=keys(T,(123.95,{**J}),(124.00,{**J,'squash':.70,'open':.5},'hit'),(124.18,{**J,'squash':1.05}),(124.42,{**J,'squash':.76,'hands':A(_h(.140,.110,.08))}),(124.62,{**UP}),(124.80,B),(125.72,B),(125.84,{**FALL,'smile':1.,'yaw':-.2}),(125.95,{**FALL,'smile':1.,'yaw':0.}))
        P=posed(alive(d,T,.3),h['c']+A([0,y,0]),yw+d['yaw']);r=pulse(T,[(123.95,1.)],.60)
        q=ss(124.34,124.64,T);e=x+mix((-.16,.50,1.50),(-.10,.56,1.34),q)
        show(w,T,P,friend=dict(x=x[0],z=x[2],yaw=yw,floor=fl,cubes=.015 if fl>-.3 else 0.,look=P.at+A([0,.08,0]),wag=.5*settle(T,123.95)+.22*math.sin(T*8)*air,droop=[.12]*3),crush=crushed(w,x,r,1),loose=part([crumbs(T,123.95,x,60,.016,1.,1.5,.2,1.),crumbs(T,124.62,x,12,.012,.3,.4,.15,.7)],e,P),key=.5,gaps=[((x[0],x[2]),.05,.55)])
        return cam(e,x+mix((.0,.06,0),(.0,.175,0),q),40,T)
class catch23(F7):
    """plop, back in. and now he holds on to it: three blades of grass, both arms round them"""
    name,a,b='catch23',125.95,127.15
    def draw(s,T):
        w=s.w;h=w.fr.frame(*SEAT,SY,deep=.2);fl=keys(T,(125.95,-.115),(126.28,-.115),(126.62,-.065),(127.04,-.065),(127.15,-.20,'hit'));hug=ss(126.34,126.64,T)
        y=keys(T,(125.95,-.035),(126.0,-.105,'hit'),(126.16,-.075,'out'),(126.30,-.105),(126.62,-.055),(127.04,-.055),(127.15,-.16,'hit'))
        J={**STAND,'hands':A(_h(.165,.200,.04)),'spike':1.2};H={**STAND,'yaw':.16,'tilt':-.24,'open':.36,'spike':.6,'squash':.97,'smile':1.,'gaze':(.3,-.1),'hands':A([(.120,.085,.115),(.205,.130,-.015)])}
        d=keys(T,(125.95,J),(126.0,{**J,'squash':.74,'open':.4},'hit'),(126.16,{**J,'squash':1.05}),(126.34,{**J,'yaw':.25,'gaze':(1.,.0),'hands':A([(.02,.100,.150),(.230,.170,.020)])}),(126.64,H),(127.0,{**H,'open':.26}),(127.15,{**H,'open':1.,'tilt':-.05,'hands':A(_h(.15,.17,.05))}))
        P=posed(alive(d,T,.5),h['c']+h['up']*y+side(h)*.040*hug,SY+d['yaw']);r=pulse(T,[(125.95,1.)],.55);u=(T-s.a)/1.2;e=s.c+mix((-.16,.46,1.28),(-.02,.38,.96),ss(0,1,u))
        show(w,T,P,friend=dict(x=SEAT[0],z=SEAT[1],yaw=SY,floor=fl,at=(1.20,.10),look=P.at+A([0,.20,0]) if T>126.5 else None,wag=.5*settle(T,125.95)+.10*math.sin(T*16)*ss(126.65,126.85,T)),crush=crushed(w,h['c'],r,2),loose=part([crumbs(T,125.95,h['c'],60,.016,1.,1.5,.2,1.)],e,P),key=.55,gaps=[(SEAT,.05,.50)])
        return cam(e,s.c+mix((.02,.07,.0),(.05,.10,0),u),37,T)
class stairs4(F7):
    """down the earth stairs on his bottom, like a child. and this time the last thump is there: arms up"""
    name,a,b='stairs4',127.15,128.05
    N=(127.15,127.45,127.64,127.95)
    def setup(s):
        super().setup();w=s.w;s.cut=Cut(w.y,SEAT[0]-.05,SEAT[1]+.05,SY);s.R,s.P=stairs(3,-.36,step=(.20,.150),wide=.40,room=(.70,.48),tall=.44,down0=.19);s.far=[s.cut.open(s.R)];s.pts=[s.cut.at(u,v+.004,-.20) for u,v in s.P];q=s.cut.at(-.30,0,-.21);s.sky=w.fr.frame(q[0],q[2],SY,.17,.30)
    def draw(s,T):
        w,c=s.w,s.cut;p,i,u,h=bumps(T,s.N,s.pts,.07);X={**SIT,'hands':A(_h(.160,.215,.03)),'spike':1.2}
        d=keys(T,(127.15,X),(127.86,{**X,'spike':1.3}),(127.95,{**X,'squash':.80,'hands':A(_h(.150,.09,.08))},'hit'),(128.02,{**SIT,'squash':1.02,'hands':A(_h(.165,.275,.03)),'spike':1.45,'lean':-.08},'out'));d['squash']*=1-.22*h;d['tilt']+=.15*(-1)**i*(1-u)*(i<3)
        P=posed(alive(d,T,.4),p,SY+.30);q=ss(127.15,127.95,T)
        show(w,T,P,friend=dict(x=s.sky['c'][0],z=s.sky['c'][2],yaw=SY,floor=0.,wag=.3*math.sin(T*9),look=P.at,cut=[s.sky]),far=s.far,cut=c,loose=[crumbs(T,t,s.pts[j],16,.013,.5,.8,.12,.7,seed=j,ground=float(s.pts[-1][1])) for j,t in enumerate(s.N)],key=None,more=[(c.at(-.62,.12,.80),.14,(1.05,.80,.56),0.),(c.at(1.1,.7,1.3),.25,(.17,.19,.27),0.)],gaps=[((SEAT[0]+.10,SEAT[1]+.10),0.,.95)])
        return cam(c.at(*mix((-.20,.16),(.14,.50),q),mix(1.22,1.02,q)),c.at(*mix((-.18,.20),(.17,.60),q),-.1),44,T)
ALL=[crumble,patch2,drop,drop2,runup2,in_,catch2,catch22,catch23,stairs4]
BLOW=[(115.95,.03,5),(119.95,.06,8),(122.64,.04,6),(123.95,.04,6),(125.95,.04,6),(127.95,.05,7)]
