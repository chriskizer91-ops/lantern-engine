"""act 10, wood C, late afternoon gold again, one day later. 159.95 to the end. the first picture once more, and home."""
from kit8 import *
from kit8 import _h
import act1
from scipy.spatial.transform import Rotation,Slerp
SY=act1.SY
def on_head(w,P,T=0.,size=.66,lean=.62,at=(.060,.250,-.035),fall=1.):
    """the feather between his quills: it goes wherever he goes. fall 0..1: it is still on its way down (it has been in the air since the game of catch)"""
    o=P.out(P.body(at));q=lambda d:(lambda v:v/np.linalg.norm(v))(P.out(P.body(A(at)+A(d)*.01))-o);X,Y,Z=q((1,0,0)),q((0,1,0)),q((0,0,1));up=Y*math.cos(lean)+X*math.sin(lean)-Z*.12+X*.05*math.sin(T*2.3);up/=np.linalg.norm(up);f=Z-up*(Z@up);f/=np.linalg.norm(f);s=np.cross(f,up);p,R=o+up*.092*size,np.stack([s,f,up],1)
    if fall<1:
        g=1-fall;a=2.6*fall*2*math.pi*.5;sw=min(g*2.2,1.);p=p+A([.44*g+.08*math.sin(a+.5)*sw,.17*g**1.3+.030*math.cos(2*a+1)*sw-.03*sw,.02*sw]);k=ss(.72,1.,fall);R=Slerp([0,1],Rotation.from_matrix([rot(.9+.8*fall,.22*math.cos(a),.42*math.cos(a+.5)),R]))(k).as_matrix()
    w.feather_at=p;return w.things.feather(p,R=R,size=size,T=T)
class Home(act1.C1):
    def setup(s):super().setup();s.h=dict(x=SEAT[0],z=SEAT[1],yaw=SY,at=act1.BLADES)
class last(Home):
    """the first picture again. he looks left, he looks right. no hole. we see three blades of grass. he does his dance and sits. it holds"""
    name,a,b,ex='last',159.95,162.31,1.22
    def draw(s,T):
        w,c=s.w,s.c;at=c+A([0,.004,0])
        if T<160.40:P=posed(alive(keys(T,(159.95,{**STAND,'gaze':(0,-.2),'spike':1.05}),(160.06,{**STAND,'gaze':(-.95,-.1),'tilt':.05}),(160.19,{**STAND,'gaze':(-.95,-.1),'tilt':.05}),(160.27,{**STAND,'gaze':(.95,-.1),'tilt':-.05}),(160.36,{**STAND,'gaze':(.8,-.1),'tilt':-.03}),(160.44,{**CROUCH,'squash':.90})),T,.6),at,SY)
        else:P=dance(T,TUNE3,at,SY)
        if T>161.95:P.gaze=(0.,-.55*ss(161.95,162.12,T))
        fe=[on_head(w,P,T,fall=min((T-160.30)/1.62,1.))] if T>160.30 else [];q=1-ss(161.7,162.2,T)
        show(w,T,P,things=fe,more=[(w.feather_at+A([.05,.16,.22]),.05,A([.085,.070,.045])*q,0.)] if fe else [],friend=dict(**s.h,floor=0.,wag=.10*math.sin(T*2.1),look=P.at+A([0,.1,0]) if T>161.85 else None),key=.35,**s.sunny);u=(T-159.95)/2.36;return cam(c+mix((-.56,.48,1.92),(-.38,.43,1.52),u),c+A([.03,.125,-.05]),33,T)
BATH=P_(squash=.93,pitch=-.30,hands=[(-.215,.172,.045),(.215,.172,.045)],feet=[(-.070,.030,.135),(.108,.082,.205)],open=1.,spike=.7,gaze=(0,.1))
class home(Home):
    """the ground sinks a step. his eyes grow. one more step. the sun comes down into the hole with him. a place to sit. one toe taps, once"""
    name,a,b,ex='home',162.31,163.95,1.22
    def draw(s,T):
        w,c=s.w,s.c;fl=keys(T,(162.31,0.),(162.52,-.060,'out'),(162.65,-.060),(162.90,-.128,'out'),(163.95,-.132));B=dict(BATH)
        d=keys(T,(162.31,{**SIT,'gaze':(0,-.55)}),(162.50,{**SIT,'gaze':(0,.0),'squash':.96,'spike':1.0}),(162.65,{**SIT,'gaze':(0,.0),'squash':.94,'spike':.9}),(162.92,{**B,'gaze':(0,.0)},'out'),(163.25,{**B,'open':.60,'gaze':(.55,.15),'tilt':-.05}),(163.95,{**B,'open':.42,'gaze':(.50,.18),'tilt':-.07}));tap=.030*(ss(163.05,163.22,T)-ss(163.27,163.31,T));f=A(d['feet']).copy();f[1,1]+=tap;d['feet']=f
        P=posed(alive(d,T,.5),c+A([0,fl,0])-fwd(w.fr.frame(*SEAT,SY))*.015*ss(162.65,162.9,T),SY);k=ss(162.75,163.2,T)
        show(w,T,P,things=[on_head(w,P,T)],friend=dict(**s.h,floor=min(fl,-.001),wag=.10*math.sin(T*2.1)+.25*settle(T,162.35)+.25*settle(T,162.69),look=P.at+A([0,.16,0]),droop=[.16*k,.20*k,.16*k]),loose=[crumbs(T,t,c,14,.007,.35,.5,.2,.7) for t in(162.32,162.66)],key=.45,**s.sunny);u=ss(162.31,163.95,T);return cam(c+mix((-.20,.42,1.24),(-.12,.40,1.02),u),c+mix((.02,.085,.0),(.03,.070,.0),u),37,T)
class gone(Home):
    """the floor is gone and so is he, hands open, two red eyes going down and looking up at us. the feather stays in the sunbeam for a moment, and goes after him"""
    name,a,b,ex='gone',163.95,168.4,1.15
    def draw(s,T):
        w,c=s.w,s.c;t=T-163.95;h=w.fr.frame(*SEAT,SY,deep=9.);up=h['up'];F=fwd(h);dp=.13+.36*t+.46*t*t;d={**FALL,'smile':1.,'hands':A(_h(.185,.215,.04)),'pitch':-1.32,'gaze':(0,.05),'spike':.85,'open':1.};d['tilt']=.10*math.sin(T*2.4);d['roll']=.10*math.sin(T*1.7);P=posed(alive(d,T,.4),down(h,min(dp,7.5)+.09)+F*.05,SY+.25*math.sin(T*.9))
        g=ss(164.9,167.9,T);at=c+up*(.12-.04*math.sin(t*1.6)-2.6*g**1.6)-F*(.10-.07*g)+side(h)*(.10*math.cos(t*1.9)*(1-.45*g));R=rot(SY+1.2+t*.55,.35*math.cos(t*1.9)+.25*g,.40*math.sin(t*1.9+.6))
        v=ss(164.4,167.6,T);f=.10*(1-v)+.02;eye=c+up*mix(1.02,.05,v)+F*f;to=c-up*1.4-F*.10*(1-v)
        show(w,T,P,things=[w.things.feather(at,R=R,T=T,size=.70)],friend=dict(**s.h,floor=-9.,look=c-up,wag=.08*math.sin(T*2),droop=[.22,.28,.22]),eyes=.030-.012*v,glow=.6+1.3*ss(0,2.4,t),more=[(P.at+up*.45,.06,A([.055,.045,.035])*max(1-t*.4,0.),0.)],**s.sunny)
        s.ex=1.15*(1-.62*ss(164.9,167.2,T));return cam(eye,to,46,T,near=.03,focus=.9+dp*.6,up=-F)
ALL=[last,home,gone]
BLOW=[]
