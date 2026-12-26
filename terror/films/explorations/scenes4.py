"""the four explorations, shot by shot. times come from times.py, the same clock the music uses"""
from kit import *;from kit import _dice
from scenes import NIGHT,RED,tone
from times import *
from bit import bit,lamp,hop,TEAL
import bit as Bt
def him(w,P,dew=0,keep=None,k=0):w.thing(k,*w.real.pose(P,dew=dew,keep=keep))
FRONT=lambda k=1.:(tuple(M0+[-.12,.46,.60]),.08,(.46*k,.38*k,.30*k),0.)
NOSE=(0,.158,.083)
# ═══════════════════════════════════════════════ hiccups
class Hic(Shot):
    """he sits very still with a moth on his nose. then"""
    name='hic';a,b=0.,HIC[2]
    SIZE_=(.42,1.0)
    def world(s,T):
        """what the last hiccup did to the forest: out in a blink, back in a second"""
        w=s.w;i=[k for k,h in enumerate(HIC) if h<=T]
        if not i:w.crush([]);return 9.,-1,[]
        i=i[-1];u=T-HIC[i];r=s.SIZE_[min(i,1)]*(1-math.exp(-u/.07))*(1-ss(.45,1.35,u));L=1
        if r<.02:w.crush([]);return u,i,[]
        E=[[M0,r,0,L,UNIT*3,.0]];w.crush(E);X=[hopping(w,[[M0,9,0,L,UNIT*3,0]],M0,max(r-.10,.01),.10,.10,.10)] if u<.35 else [lifting(w,[[M0,s.SIZE_[min(i,1)],0,L,UNIT*3,0]],M0,0,.0,.1)][:0];return u,i,X
    def pose(s,T,u,i):
        a=(1,1.5,2,.35)[max(i,0)];j=.050*a*math.sin(math.pi*min(u/.20,1)) if i>=0 else 0.;h=math.exp(-u/.10) if i>=0 else 0.;g=ss(BREATH[0]-.25,BREATH[0]+.15,T);v=(min(max((T-BREATH[0])/(BREATH[1]-BREATH[0]),0),1))**1.5;bl=lambda t:ss(t,t+.06,T)*(1-ss(t+.09,t+.18,T));B=max(bl(1.15),bl(4.62),bl(6.55),bl(7.4))
        rest=[(-.095,.055,.105),(.095,.055,.105)];up=[(-.150,.13,.07),(.150,.13,.07)];hold=[(-.052,.108,.148),(.052,.108,.148)]
        H=[tuple(mix(mix(rest[k],up[k],math.exp(-u/.22)*(i>=0)),hold[k],g)) for k in(0,1)];sw=math.sin(T*2*math.pi/(4*q));look_=(0,-.25) if i<0 else (.55*math.sin((u-.35)*4.2)*ss(.35,.6,u)*(1-g),.15*h+.45*v)
        return Tr.sit(M0+[0,j,0],.03*sw,tilt=.05*sw*(1-g)+.030*v*math.sin(T*44),squash=.92+.015*math.sin(T*2.4)+.16*h*a**.5+.12*v,size=1+.20*v,open=(1.06+.22*h+.16*v)*(1-.98*B),spike=.6+.9*h+1.0*v,smile=mix(1.,-.4,max(ss(HIC[0],HIC[0]+.2,T)*.6,v)),hands=H,gaze=look_,lean=.02-.10*h)
    def moth(s,T,P):
        n=P.out(P.body(NOSE));h=HIC[0];f=ss(h,h+.5,T);m=n+np.array([.27*ss(h,h+.32,T),.23*ss(h+.12,h+.6,T)-.03*ss(h,h+.12,T)*(1-ss(h+.12,h+.4,T)),.06*ss(h,h+.15,T)*(1-ss(h+.3,h+.7,T))-.05*f]) if T>h else n;m=m+(f>.01)*.03*f*np.array([math.sin(T*5.3),math.sin(T*7.9),math.cos(T*4.4)]);s.w.thing(1,*s.w.moth.real(m,(0,1,-.10) if f<.02 else (-.6,.5,.4),(0,.10,1),.95+.38*math.sin(T*2.6) if f<.02 else flap(T),1.))
    def draw(s,T):
        w=s.w;s.quiet();u,i,X=s.world(T);P=s.pose(T,u,i);him(w,P,dew=0);s.moth(T,P);v=ss(BREATH[0],BREATH[1],T);h=math.exp(-u/.12) if i>=0 else 0;cam=look(M0+mix([.03,.235,.92],[.01,.225,.70],v)+[0,.006*h*math.sin(T*70),0],M0+[.01,.150+.02*v,.05],46,lens=.0018,near=.30,focus=mix(.85,.62,v));w.loose(clear(np.concatenate(X),cam,P.out(P.body((0,.18,.05))),.10,.35) if X and len(X[0]) else None);w.lamps([FRONT(1.9)]);w.commit();return cam
class Hic3(Hic):
    """the big one, from far away"""
    name='hic3';a,b=HIC[2],CALM;ex=.95
    def draw(s,T):
        w=s.w;s.quiet();u=T-HIC[2];L=3 if u<.10 else 4;r=.15+u*14;c=M0;E=layers(c,L);X=[]
        if r<5:X=[hopping(w,E,c,max(r-.7,.02),.7,.55,.05)];E=layers(c,L,max(r-.7,.03),gone=.7)
        w.crush(E);f=min(u/1.0,1);y=.62*4*f*(1-f);P=Tr.Pose(at=M0+[0,y,0],yaw=.1+u*1.4*(1-f),open=1.35,smile=-.6,jaw=.8*math.exp(-u/.5),spike=1.6,hands=[(-.19,.24,.05),(.19,.24,.05)],feet=[(-.10,-.02,.02),(.10,-.02,.02)] if f<1 else None,squash=1.08 if f<1 else 1-.2*math.exp(-(u-1.)/.08));B=Tr.blocks(P,UNIT*2,glow=.55);h=math.exp(-u/.16);cam=look(np.array([-.10,.88,3.72])+[.012*h*math.sin(T*90),.012*h*math.sin(T*77),0],np.array([-.46,.42,1.2]),62,near=.3);X=[x[np.linalg.norm(x[:,:3]-cam[:3],axis=1)>.7] for x in X if len(x)];w.loose(np.concatenate([B]+X));w.lamps(Tr.lamps(P,.35));w.commit();return cam
class Hic4(Hic):
    """he is himself again. he thinks it is over"""
    name='hic4';a,b=CALM,HIC_END;BUD=(-.025,.062,.250)
    def draw(s,T):
        w=s.w;s.quiet();t=T-CALM;r=.30+5.*t**1.4;b=.12+.12*r;E=layers(M0,3);u=T-HIC[3];X=[];O=[]
        if r<9:O=E+[healed(M0,r,.10)];X=[lifting(w,E,M0,r,b,.7,.06)]
        bp=M0+np.array(s.BUD)
        if u>0:O=O+[[bp,.055,0,1,UNIT*1.5,0.]];X=X+([hopping(w,[[bp,.055,0,1,UNIT*1.5,0]],bp,.012+u*.4,.03,.05,.3)] if u<.12 else [])
        w.crush(O);j=.018*math.sin(math.pi*min(max(u,0)/.18,1));h=math.exp(-u/.09) if u>0 else 0;bl=lambda t0:ss(t0,t0+.06,T)*(1-ss(t0+.10,t0+.22,T));B=max(bl(12.35),bl(12.8),bl(15.35));sig=ss(12.9,13.7,T)*(1-ss(13.7,14.1,T));P=Tr.sit(M0+[0,j,0],0,squash=.92+.05*sig+.10*h,open=(1.08+.2*h)*(1-.98*B),spike=mix(1.7,.55,ss(12.05,13.4,T))+.5*h,smile=mix(-.5,1.,ss(13.0,13.6,T)) if u<0 else mix(.1,-.2,ss(0,.5,u)),lean=-.04*sig);g=ss(.16,.45,u) if u>0 else 0;gg=ss(14.95,15.2,T);P.gaze=tuple(mix(mix((0,0),gazeto(P,bp),g),(0,.05),gg));him(w,P,dew=0)
        n=P.out(P.body(NOSE));m=n+mix([.27,.23,-.05],[.21,.10,.0],ss(12.5,15,T))+.03*np.array([math.sin(T*5.3),math.sin(T*7.9),math.cos(T*4.4)]);w.thing(1,*w.moth.real(m,(-.6,.5,.4),(0,.10,1),flap(T),1.));k=ss(CALM,HIC_END,T);cam=look(M0+mix([.03,.235,.98],[.0,.215,.84],k),M0+[.0,.135,.06],46,lens=.0018,near=.30,focus=mix(.90,.76,k));X=[clear(x,cam,P.out(P.body((0,.18,.05))),.10,.35) for x in X if len(x)];w.loose(np.concatenate(X) if X else None);w.lamps([FRONT(1.9)]);w.commit();return cam
# ═══════════════════════════════════════════════ places
class Place:
    """a small stage somewhere in the Hollow: p where he sits, f the way he looks, r to the side. .g(side,ahead) a spot on the ground, .v(side,up,ahead) a spot in the air"""
    def __init__(s,x,z,k):s.a=k*math.pi/8;s.f=np.array([math.sin(s.a),0,math.cos(s.a)]);s.r=np.array([s.f[2],0,-s.f[0]]);s.p=gd(x,z,.002)
    def g(s,x,z,up=.002):q=s.p+s.r*x+s.f*z;return np.array([q[0],gy(q[0],q[2])+up,q[2]])
    def v(s,x,y,z,o=None):return (s.p if o is None else o)+s.r*x+s.f*z+np.array([0,y,0])
# ═══════════════════════════════════════════════ the one block: on the moss under the violet crystals
K_=[None]
def nest():
    if K_[0] is None:K_[0]=Place(3.36,1.68,1)
    return K_[0]
def night(w,k=.72):tone(w,NIGHT,k);w.gain(2,.45);w.gain(3,.8)
class One(Shot):
    def setup(s):s.K=nest();s.S=s.K.g(.03,.285)
    def moon(s,k=1.):return [(tuple(s.K.v(-.34,.62,.50)),.10,(.62*k,.66*k,.88*k),0.),(tuple(s.K.v(.40,.45,-.32)),.08,(.50*k,.24*k,.70*k),0.)]
    def cam(s,e,to,fov,**k):return look(s.K.v(*e),s.K.v(*to),fov,**k)
class Wake(One):
    """night. it is only a block. then it looks at him"""
    name='wake';a,b=0.,4*Q1+.05
    def draw(s,T):
        w=s.w;s.quiet();night(w);w.crush([]);a=s.K.a;o=ss(EYES,EYES+.10,T)*(1-ss(2.72,2.77,T)*(1-ss(2.80,2.88,T)));st=.05*math.sin(T*34)*math.exp(-abs(T-2.05)/.10);turn=ss(2.55,2.85,T);bl=ss(1.30,1.36,T)*(1-ss(1.40,1.50,T))
        P=Tr.sit(s.K.p,a+.06,squash=.80,lean=.30,open=(1.04+.16*ss(2.42,2.55,T))*(1-.98*bl),smile=.8,spike=.55,hands=[(-.12,.03,.16),(.13,.03,.15)]);P.gaze=gazeto(P,s.S+[0,.02,0]);him(w,P)
        w.loose(bit(s.S,a+.35+2.2*turn,open=o,feet=ss(2.95,3.15,T),tilt=st,gaze=(-.2*(1-turn),.7*ss(2.9,3.05,T)),glow=.75+.25*math.sin(T*2)+.5*ss(EYES,EYES+.1,T)));w.lamps([lamp(s.S,1.+.4*ss(EYES,EYES+.15,T))]+s.moon(.8));w.commit();k=ss(0,3.4,T);S=s.S-s.K.p;q=lambda x,y,z:(s.K.r@S+x,S[1]+y,s.K.f@S+z)
        return s.cam(q(*mix([.085,.080,.34],[.066,.072,.255],k)),q(*mix([-.02,.066,-.12],[-.012,.052,-.06],k)),mix(46,50,k),lens=.0032,near=.05,focus=mix(.36,.27,k))
class Sing(One):
    """he sings his three notes. it tries"""
    name='sing';a,b=4*Q1+.05,TOUCH1-.02
    N=[4*Q1+.25,4*Q1+.25+2.25*Q1,4*Q1+.25+2.75*Q1];M=[8*Q1+.25,8*Q1+.25+2.25*Q1]
    def draw(s,T):
        w=s.w;s.quiet();night(w);w.crush([]);p0=s.S;p=p0.copy();sq=1.;t,u,n=last(T,s.N)
        if n and u<.36:p,sq=hop(u/.36,p0,p0,.030)
        m=kick(T,s.M,.16);bt=lambda t0:ss(t0,t0+.05,T)*(1-ss(t0+.08,t0+.15,T));P=Tr.sit(s.K.p,s.K.a+.10,squash=.86+.06*m,lean=.18-.10*m,tilt=.16*ss(5.75,6.05,T)*(1-ss(6.4,6.6,T))+.03*math.sin(T*2),open=1.05*(1-.98*bt(5.0)),smile=.9,spike=.55+.3*m,jaw=.35*m,hands=[(-.10,.05,.12),(.11,.05,.12)]);P.gaze=gazeto(P,p+[0,.02,0]);him(w,P)
        w.loose(bit(p,s.K.a+1.55,open=1-.95*bt(4.4),squash=sq,gaze=(0,.8),glow=1.1+.7*kick(T,s.N,.2),lean=-.10,tilt=.10*math.sin(T*9)*kick(T,s.N,.3)));w.lamps([lamp(p,1.5+1.*kick(T,s.N,.2))]+s.moon());w.commit();k=ss(3,9,T)
        return s.cam(mix([.32,.185,.82],[.26,.180,.74],k),[.020,.082,.14],41,lens=.0026,near=.12,focus=mix(.66,.58,k))
class Oops(One):
    """it touches something. it did not mean to"""
    name='oops';a,b=TOUCH1-.02,HAND
    def draw(s,T):
        w=s.w;s.quiet();night(w);K=s.K;u=max(T-TOUCH1,0);c=K.v(.085,.012,-.02,s.S);r=.13*(1-math.exp(-u/.05));E=[[c,r,0,1,UNIT*2,0.]];w.crush(E);X=hopping(w,[[c,9,0,1,UNIT*2,0]],c,max(r-.05,.004),.05,.08,.16) if u<.30 else np.zeros((0,20),np.float32);back=ss(.10,.38,u);h=math.exp(-u/.14);p,sq=hop(back,K.v(.03,0,0,s.S),s.home(),.035);sad=ss(.70,1.0,u)
        P=Tr.sit(K.p+[0,.012*math.sin(math.pi*min(u/.2,1)),0],K.a+.06,squash=.88+.14*h,lean=.16-.22*h,open=1.06+.25*h,smile=mix(-.4,.1,sad),spike=.55+1.*h,hands=[(-.12,.08+.07*h,.10),(.12,.08+.07*h,.10)],tilt=-.10*sad);P.gaze=gazeto(P,mix(c,p,ss(.45,.6,u))+[0,.02,0]);him(w,P)
        w.loose(np.concatenate([bit(p,K.a+mix(1.1,.30,ss(.5,.8,u)),open=1.05-.45*sad,squash=sq,gaze=(.4*(1-sad),-.6*sad),sad=sad,lean=.22*sad,glow=1.5*h+mix(1.,.45,sad)),X]));w.lamps([lamp(p,mix(1.6,.75,sad)+1.5*h)]+s.moon());w.commit();k=ss(8.7,10.2,T);return s.cam(mix([.12,.175,.88],[.09,.165,.80],k),[.015,.083,.16],40,lens=.0024,near=.10,focus=mix(.62,.55,k))
    def home(s):return s.K.g(-.045,.285)
class Hold(Oops):
    """he puts out his hand and waits, the way the vine waited for him"""
    name='hold';a,b=HAND,ONE_END
    N=[SING+k*Q1 for k in(0,2.25,2.75,4,6.25,6.75)]
    def draw(s,T):
        w=s.w;s.quiet();K=s.K;warm=ss(SING+2.2,SING+4.2,T);night(w,.72-.34*warm);c=K.v(.085,.012,-.02,s.S);E=[[c,.13,0,1,UNIT*2,0.]];rr=.17*ss(SING+2.4,SING+3.4,T);X=np.zeros((0,20),np.float32)
        if T<SING+3.6:w.crush(E+([healed(c,rr,.02)] if rr>.005 else []));X=lifting(w,E,c,rr,.05,.22,.35) if rr>.005 else X
        else:w.crush([])
        g=ss(HAND+.1,HAND+.75,T);rise=ss(SING+3.2,SING+4.6,T);palm=mix((.10,.050,.120),mix((.030,.022,.200),(.035,.075,.185),rise),g);P=Tr.sit(K.p,K.a+.04,squash=.84+.05*rise+.012*math.sin(T*2.2),lean=.24-.16*rise,open=1.04*(1-.98*max(ss(SING+4.9,SING+5.0,T)*(1-ss(SING+5.1,SING+5.25,T)),0)),smile=1.,spike=.5+.25*kick(T,s.N,.3),jaw=.30*kick(T,s.N,.28)*(T<SING+4.2),hands=[(-.10,.05,.11),tuple(palm)],tilt=.05*math.sin((T-SING)*math.pi/(2*Q1))*ss(SING-.2,SING+.8,T));top=P.out(np.array(palm)+[-.004,.012,.024]);j=(T-(SING-.42))/.42;p,sq=hop(j,s.home(),top,.05) if j<1 else (top,1.);t,u,n=last(T,s.N);b=kick(T,s.N,.22);p=p+[0,.012*b*(n>0),0];sad=1-ss(HAND+.55,HAND+.95,T);P.gaze=gazeto(P,p+[0,.02,0]);him(w,P)
        cam=s.cam(mix([.09,.165,.82],[.00,.190,.64],ss(HAND,ONE_END,T)),mix([.015,.084,.16],[.010,.128,.09],ss(HAND,ONE_END,T)),40,lens=.0024,near=.10,focus=mix(.55,.44,ss(HAND,ONE_END,T)))
        w.loose(np.concatenate([bit(p,K.a+(mix(.30,.10,g) if T<SING else mix(.10,-.25,ss(SING+3,SING+4.5,T))),open=1.05-.45*sad,gaze=(-.2*(1-sad),mix(-.6,.7,1-sad)),sad=sad,squash=sq,glow=mix(.45,1.2,1-sad)+.9*b,tilt=.12*math.sin(T*8)*b),clear(X,cam,K.v(0,.18,.05),.08,.2)]))
        w.lamps([lamp(p,1.+1.6*b+.8*warm)]+s.moon()+[(tuple(K.v(-.12,.46,.60)),.08,(.40*warm,.30*warm,.18*warm),0.)]);w.commit();return cam
# ═══════════════════════════════════════════════ the big one: at the edge of the stream, where there is room for it
G_=[None]
def field():
    if G_[0] is None:G_[0]=Place(2.2,3.4,9)
    return G_[0]
BIGS=9.0
class Big(Shot):
    def setup(s):s.K=field()
    def cam(s,e,to,fov,**k):return look(s.K.v(*e),s.K.v(*to),fov,**k)
    def front(s,k=1.,c=(.62,.28,.17)):return (tuple(s.K.v(.30,.75,-.55)),.08,tuple(np.array(c)*k),0.)
class Shake(Big):
    """something very heavy is coming"""
    name='shake';a,b=0.,WAKE
    def draw(s,T):
        w=s.w;s.quiet();K=s.K;tone(w,RED,.80);t,u,n=last(T,STEPS);h=math.exp(-u/.16) if n else 0;w.crush([]);j=.045*math.sin(math.pi*min(u/.24,1)) if n else 0;turn=ss(4.05,4.75,T)
        P=Tr.Pose(at=K.p+[0,j*(.6+.3*n),0],yaw=K.a+math.pi+mix(.20,2.6,turn),squash=.96-.14*h+.10*(j>.01),open=1.1+.2*h,smile=mix(.6,-.7,min(n/2,1)),spike=.6+.8*h+.2*n,hands=[(-.12,.07+.09*h,.08),(.12,.07+.09*h,.08)],tilt=.04*math.sin(T*3));P.gaze=((.6*math.sin(T*2.1)) if T<3.9 else .3,.35*ss(3.9,4.2,T));him(w,P);w.lamps([s.front(2.1)])
        r=_dice[2000:2090];v=T*.35+r[:,0]*2.;C=np.zeros((90,10),np.float32);C[:,:3]=[K.v((q[1]-.5)*1.4,1.0-(x%1.)*1.05,(q[2]-.35)*1.4) for q,x in zip(r,v)];C[:,3:6]=np.where(r[:,3:4]<.5,[[.45,.10,.05]],[[.30,.14,.05]]);C[:,9]=.5;c=tumble(C,np.full(90,.55),r,UNIT*.9,0.,0.)
        cam=s.cam([-.12+.010*h*math.sin(T*83),.235+.014*h*math.sin(T*71),-(.98-.10*ss(0,5,T))],[-.03,.170,.0],50,lens=.0014,near=.2,focus=.88,roll=1.2*h*math.sin(T*60));w.loose(clear(c,cam,K.v(0,.18,-.05),.08,.30));w.commit();return cam
class Eyes2(Big):
    """it is him. it is everything he ever broke"""
    name='eyes2';a,b=WAKE,SMALL
    def draw(s,T):
        w=s.w;s.quiet();K=s.K;tone(w,RED);u=T-WAKE;h=math.exp(-u/.22);op=ss(0,.12,u);lo=ss(LOW-.4,SMALL,T);g=K.p+K.f*(2.75-.30*lo);g[1]=-.62-.30*lo+.05*math.sin(T*1.1)
        P=Tr.Pose(at=g,yaw=K.a+math.pi+.05*math.sin(T*.9),size=BIGS,jaw=.55*h+.10+.22*kick(T,[LOW,LOW+2.25*LQ,LOW+2.75*LQ],.35),smile=-.8,spike=1.05+.25*h,seed=int(T*6),open=1.1*op,hands=[(-.20,.13+.02*math.sin(T),.10),(.20,.13+.02*math.sin(T+1),.10)],lean=.10+.12*lo,gaze=(.0,mix(.1,-.75,ss(6.0,6.9,T))))
        R=2.9*ss(-.02,.28,u);w.crush(([[g,R,0,2,UNIT*6,0.],[g,R*3,0,2,UNIT*6,0.]] if u<.3 else layers(g,2))+[healed(K.p,1.0,.12)]);q_=Tr.Pose(at=K.p+[0,.03*math.sin(math.pi*min(u/.25,1)),0],yaw=K.a+.12,squash=.94-.10*h-.06*lo,spike=.7+.8*h,hands=[(-.12,.06+.08*h,.07),(.12,.06+.08*h,.07)],lean=-.10-.08*lo);him(w,q_)
        w.loose(Tr.blocks(P,UNIT*12,glow=.34*op));w.lamps([(p,r*BIGS,np.array(c)*BIGS**2*.16*op,0.) for p,r,c,_ in Tr.lamps(P,.5)]+[s.front(1.9),(tuple(K.v(-.55,.55,.35)),.07,(1.1,.34,.20),0.)]);w.commit()
        return s.cam([-.20+.012*h*math.sin(T*80),.40-.03*lo,-1.05-.06*lo],[0,.56+.08*ss(0,2,u)-.14*lo,1.0],68,lens=.0008,near=.2,focus=1.1,roll=1.5*h*math.sin(T*50))
class Small(Big):
    """and he is so small"""
    name='small';a,b=SMALL,HUG
    def draw(s,T):
        w=s.w;s.quiet();K=s.K;tone(w,RED,.85);w.crush([]);k=ss(SMALL,HUG,T);bl=ss(11.15,11.21,T)*(1-ss(11.25,11.36,T));go_=ss(11.7,12.45,T);at=K.g(0,.02+.12*go_)
        P=Tr.walk((T-11.7)*2.2,at,K.a+.30*(1-go_)+.05,stride=.10,smile=mix(-.8,.35,ss(11.5,12.,T)),open=1.14*(1-.98*bl)) if T>11.7 else Tr.Pose(at=at,yaw=K.a+.30,squash=.94+.05*ss(11.3,11.6,T),smile=mix(-.8,.0,ss(11.3,11.7,T)),open=1.14*(1-.98*bl),spike=.8,hands=[(-.10,.07,.10),(.10,.07,.10)]);P.gaze=(0,.80);him(w,P);w.lamps([(tuple(K.v(.30,.75,.85)),.14,(5.6,3.0,2.0),0.),(tuple(K.v(-.4,.5,-.5)),.08,(.40,.12,.10),0.)]);w.commit()
        return s.cam(mix([.60,.70,.74],[.58,.66,.72],k),[.0,mix(.140,.150,k),mix(.04,.12,k)],mix(33,31,k),lens=.0022,near=.2,focus=mix(1.02,.86,k))
class Hug(Big):
    """so he hugs it"""
    def setup(s):s.K=field();s.K2=Place(.19,2.72,9)
    name='hug';a,b=HUG,BIG_END
    def draw(s,T):
        w=s.w;s.quiet();K=s.K2;u=T-HUG;g=ss(.0,4.2,u);tone(w,RED,.85*(1-g));z=7.0;ya=K.a+math.pi+.10;fw=np.array([math.sin(ya),0,math.cos(ya)]);c0=K.p-fw*.80;c0[1]=-.12
        G=Tr.sit(c0,ya,size=z,spike=mix(.75,.5,g),open=mix(1.05,.62,ss(1.6,3.0,u)),smile=mix(-.6,1.,ss(1.4,2.4,u)),lean=.20,tilt=.05*math.sin(T*1.1),squash=.88+.012*math.sin(T*1.8),hands=[(-.17,.045,.09),(.17,.045,.09)]);p0=K.p.copy();tch=c0+fw*.66;tch[1]=p0[1]+.17
        P=Tr.Pose(at=p0,yaw=K.a+.10,lean=.16,hands=[(-.13,.18,.11),(.13,.18,.11)],smile=1.,open=.8,spike=.5,squash=.98+.012*math.sin(T*2.2),tilt=.08*math.sin(T*1.6));r=.10+2.6*(u/5.)**1.5*z/6;nz=lambda x:.05*(np.sin(x@np.array([17.,13.,15.]))+np.sin(x@np.array([-9.,21.,12.])));KP=lambda x:np.linalg.norm(x-tch,axis=1)+nz(x)<r;G.gaze=gazeto(G,p0+[0,.2,0])
        w.thing(0,*w.real.pose(G,dew=0,keep=KP));w.thing(1,*w.real.pose(P,dew=0));B=Tr.blocks(G,UNIT*7,glow=.35*(1-.5*g));B=B[~KP(B[:,:3])];d=np.linalg.norm(B[:,:3]-tch,axis=1)-r;e=np.clip(1-d/.22,0,1);q_=_dice[np.arange(len(B))%200003];o=B[:,:3]-tch;o/=np.linalg.norm(o,axis=1,keepdims=True)+1e-6;B[:,:3]+=o*(e*.10*q_[:,0])[:,None];B[:,1]+=e*.10*q_[:,1];f=(q_[:,1]<.12)&(e>.05);B[f,15:18]=PAL[(q_[f,2]*3.99).astype(int)]*.8;w.loose(B)
        w.crush(layers(tch,2)+[healed(tch,max(r*1.7,.9),.12)]);w.lamps([(tuple(K.v(.55,1.25,-1.0)),.2,tuple(np.array([3.4,2.3,1.5])*(1.35+.05*g)),0.),(tuple(K.v(-.75,.55,-.30)),.08,tuple(np.array([2.2,.80,.45])*(1-g)),0.)]);w.commit();k=ss(.2,4.6,u)
        return look(mix(K.v(-.46,.30,-.70),K.v(-.34,.86,-1.72),k),mix(p0+[0,.20,0],c0+[0,.80,0],k),mix(44,60,k),lens=.0012,near=.2,focus=mix(.85,2.0,k))
FILMS=dict(hiccups=[Hic,Hic3,Hic4],oneblock=[Wake,Sing,Oops,Hold],bigone=[Shake,Eyes2,Small,Hug],ice=[])
try:from ice import ICE;FILMS['ice']=ICE
except ImportError:FILMS.pop('ice')
