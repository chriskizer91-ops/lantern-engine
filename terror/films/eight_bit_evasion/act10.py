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
def lens_of(s,T):
    """one camera for `last` and `home`: the first picture of the film, creeping closer, and it goes on creeping while the ground sinks. no cut to be seen"""
    c=s.c;v=(T-159.95)/2.36;e,t,f=c+mix((-.56,.48,1.92),(-.38,.43,1.52),v),c+A([.03,.125,-.05]),33.;k=ss(162.20,163.75,T);u=ss(162.31,163.95,T)
    return cam(mix(e,c+mix((-.20,.42,1.24),(-.12,.40,1.02),u),k),mix(t,c+mix((.02,.085,.0),(.03,.070,.0),u),k),33.+4.*k,T)
KEY=lambda T:.35+.10*ss(162.2,162.7,T)
class last(Home):
    """the first picture again. he looks left, he looks right. no hole. we see three blades of grass. he does his dance and sits. it holds"""
    name,a,b,ex='last',159.95,162.31,1.22
    def draw(s,T):
        w,c=s.w,s.c;at=c+A([0,.004,0])
        if T<160.40:P=posed(alive(keys(T,(159.95,{**STAND,'gaze':(0,-.2),'spike':1.05}),(160.06,{**STAND,'gaze':(-.95,-.1),'tilt':.05}),(160.19,{**STAND,'gaze':(-.95,-.1),'tilt':.05}),(160.27,{**STAND,'gaze':(.95,-.1),'tilt':-.05}),(160.36,{**STAND,'gaze':(.8,-.1),'tilt':-.03}),(160.44,{**CROUCH,'squash':.90})),T,.6),at,SY)
        else:P=dance(T,TUNE3,at,SY)
        if T>161.95:P.gaze=(0.,-.55*ss(161.95,162.12,T))
        fe=[on_head(w,P,T,fall=min((T-160.30)/1.62,1.))] if T>160.30 else [];q=1-ss(161.7,162.2,T)
        show(w,T,P,things=fe,more=[(w.feather_at+A([.05,.16,.22]),.05,A([.085,.070,.045])*q,0.)] if fe else [],friend=dict(**s.h,floor=0.,wag=.10*math.sin(T*2.1),look=P.at+A([0,.1,0]) if T>161.85 else None),key=KEY(T),**s.sunny);return lens_of(s,T)
BATH=P_(squash=.93,pitch=-.30,hands=[(-.215,.172,.045),(.215,.172,.045)],feet=[(-.070,.030,.135),(.108,.082,.205)],open=1.,spike=.7,gaze=(0,.1))
class home(Home):
    """the ground sinks a step, in the same picture. his eyes grow. one more step. the sun comes down into the hole with him. a place to sit. one toe taps, once"""
    name,a,b,ex='home',162.31,163.95,1.22
    def draw(s,T):
        w,c=s.w,s.c;fl=keys(T,(162.31,0.),(162.52,-.060,'out'),(162.65,-.060),(162.90,-.128,'out'),(163.95,-.132));B=dict(BATH);w.fr.inside.rocks,keep=[],w.fr.inside.rocks          # no pale stones in the wall: nothing else to look at than his face
        d=keys(T,(162.31,{**SIT,'gaze':(0,-.55)}),(162.50,{**SIT,'gaze':(0,.0),'squash':.96,'spike':1.0}),(162.65,{**SIT,'gaze':(0,.0),'squash':.94,'spike':.9}),(162.92,{**B,'gaze':(0,.0)},'out'),(163.25,{**B,'open':.60,'gaze':(.55,.15),'tilt':-.05}),(163.95,{**B,'open':.42,'gaze':(.50,.18),'tilt':-.07}));tap=.030*(ss(163.05,163.22,T)-ss(163.25,163.36,T));f=A(d['feet']).copy();f[1,1]+=tap;d['feet']=f
        P=posed(alive(d,T,.5),c+A([0,.004+fl,0])-fwd(w.fr.frame(*SEAT,SY))*.015*ss(162.65,162.9,T),SY);k=ss(162.75,163.2,T)
        show(w,T,P,things=[on_head(w,P,T)],friend=dict(**s.h,floor=min(fl,-.001),wag=.10*math.sin(T*2.1)+.25*settle(T,162.35)+.25*settle(T,162.69),look=P.at+A([0,.1+.06*ss(162.31,162.6,T),0]),droop=[.16*k,.20*k,.16*k]),loose=[crumbs(T,t,c,14,.007,.35,.5,.2,.7) for t in(162.32,162.66)]+[act1.carpet(w,*SEAT,SY,fl)],key=KEY(T),**s.sunny);w.fr.inside.rocks=keep;return lens_of(s,T)
def leaning(w,T,hole,sink,wag=0.,size=1.,dim=1.):
    """his friend's three blades, bending over the edge of its own hole, like three children looking into a well: one straight ahead, one to each side of it, so that three tips can be told apart. sink: 0 upright … 1 hanging over. dim: how bright they are"""
    h=w.fr.frame(*SEAT,SY);X,F=side(h),fwd(h);k=ss(0,1,sink);V,Q=[],[]
    for j,(a,d,x,z) in enumerate(((.0,.54,0.,.010),(.31,.56,.0,.018),(-.13,.54,-.065,-.022))):
        v,f,_=w.fr.pose(*SEAT,SY,floor=0.,only=True,at=act1.BLADES,look=hole,fall=-X*math.cos(a)+F*math.sin(a),wag=wag,droop=[mix(.12,d,k)+.025*math.sin(T*1.6+j*.9)]*3,size=size,T=T);n=len(v)//3;m=len(f)//3;v=v[j*n:(j+1)*n].copy();v[:,:3]+=X*x+F*z;V.append(v);Q.append(f[:m]+j*n)
    V=np.concatenate(V);V[:,6:9]*=dim;return V,np.concatenate(Q).astype(np.uint32)
DEEP=1.72                                       # how far down his bed is: there lie the moss and the red cap
class gone(Home):
    """the floor is gone and so is he, hands open, two red eyes going down and looking up at us, and one slow happy blink. in the last second they close, slowly: a line of light, then dark. far down, in the last warm light, lie his moss and his red cap: he is at home. his friend's three blades lean in over the edge and look after him, to the very end. the feather goes down beside him"""
    name,a,b,ex='gone',163.95,168.4,1.15
    def draw(s,T):
        w,c=s.w,s.c;t=T-163.95;h=w.fr.frame(*SEAT,SY,deep=DEEP+.1);up=h['up'];F=fwd(h);X=side(h);th=w.things;bed=c-up*(DEEP+.09);ln=ss(163.95,165.7,T)
        dp=.13+(DEEP-.13)*(lambda u:u*u*(3-2*u)*.55+.45*u)(min(t/2.35,1.));d={**FALL,'smile':1.,'hands':A(_h(.185,.215,.04)),'pitch':-1.32,'gaze':(0,.05),'spike':.85,'open':1.};d['tilt']=.10*math.sin(T*2.4)*(1-ss(165.6,166.3,T));d['roll']=.10*math.sin(T*1.7)*(1-ss(165.6,166.3,T));d['open']=1-.97*(ss(164.72,165.02,T)-ss(165.14,165.46,T))-.12*ss(166.4,166.9,T)
        z=ss(167.15,168.05,T);d['open']*=keys(T,(167.10,1.),(167.44,.50),(167.70,.24),(167.92,.18),(168.12,0.));d['spike']-=.40*z;d['squash']=d['squash']*(1-.05*z)          # good night: slowly, a line of light, then dark
        P=posed(d,down(h,dp)+F*mix(.05,.065,ln)-X*.02*ln,SY+.25*math.sin(T*.9)*(1-ss(165.6,166.3,T)));P.squash*=1-.10*fall(T,166.28,.12);v=ss(164.3,166.6,T)
        g=min(max((T-164.7)/2.6,0),1);g=g*g*(3-2*g);sw=1-.75*g;at=c+up*(.12-.04*math.sin(t*1.6)*sw-(DEEP+.02)*g)-F*.10+X*(.10*math.cos(t*1.9)*sw-.125*g);R=rot(SY+1.2+t*.55*(1-.5*g),.35*math.cos(t*1.9)*sw,.40*math.sin(t*1.9+.6)*sw)
        eye=c+up*mix(1.02,.62,v)+F*mix(.12,-.045,v);to=c-up*1.4+F*mix(-.10,-.060,v);dusk=ss(164.6,167.4,T);spot=c+A([0,.06+.06*dusk,0])+(X*.25-F*.09)*dusk          # the patch of sun wanders on, until only the three blades have it
        lamp=[(P.at+up*.33+X*.02-F*mix(.03,.12,ss(165.2,166.2,T)),.06,A([.38,.235,.100])*ss(164.9,166.0,T)*(1-.15*ss(165.7,166.6,T))*(1-.5*ss(167.7,168.2,T)),0.),          # the last warm light goes down with him
              (P.at+up*.45,.06,A([.055,.045,.035])*max(1-t*.4,0.),0.)]
        I=w.fr.inside;keep=I.rocks,I.roots;I.rocks,I.roots=[],[r for r in I.roots if not 1.45<r[0]<3.5];show(w,T,P,things=[th.feather(at,R=R,T=T,size=.70),th.cushion(bed-X*.085+F*.03+up*.05,R=rot(.6,.15,-.25)),th.cap(bed+X*.105-F*.115+up*.07,R=rot(.4,.35,-.40)),leaning(w,T,c-up*.3,ln,.06*math.sin(T*2),1.+.32*ln,1-.66*ss(165.8,166.7,T))],friend=dict(**s.h,floor=-DEEP-.1,blades=False),eyes=.030-.012*v,glow=(.6+1.3*ss(0,2.4,t))*(1+.9*ss(167.5,167.8,T))*(1-.86*ss(167.98,168.20,T)),more=lamp,gaps=[(SEAT,0.,.60)],far=[roof(w,spot,.23-.05*dusk)]);I.rocks,I.roots=keep          # no stones, and no roots where the name will stand
        s.ex=1.15*(1-.34*ss(165.2,167.6,T));return cam(eye,to,46,T,near=.03,focus=.9+dp*.6,up=-F)
ALL=[last,home,gone]
BLOW=[]
