"""his five shots: e1 e2 e3 e4 e7.   python3 shots/e1.py …  calls play('e1')"""
import sys;sys.path.insert(0,'/tmp/claude-0/s/342291951561/scratchpad/film/lib')
from night import *
from scipy.interpolate import PchipInterpolator
SHUT=1/72.;EX=1.6
_y=[None]
def gy(x,z):
    if _y[0] is None:_y[0]=heights()
    return _y[0](x,z)
def gd(x,z,u=0.):return np.array([x,gy(x,z)+u,z])
def key(T,K):
    """a value that glides through (time, value) points and never overshoots"""
    t=[k[0] for k in K];v=np.array([np.atleast_1d(k[1]) for k in K],float);T=min(max(T,t[0]),t[-1]);o=PchipInterpolator(t,v,axis=0)(T);return float(o[0]) if v.shape[1]==1 else o
def wob(T,f=1.,k=0.):
    """a slow wandering between -1 and 1"""
    return (math.sin(6.2832*f*T+k)+.6*math.sin(6.2832*f*1.618*T+k*2.3+1)+.35*math.sin(6.2832*f*2.63*T+k*3.1+2))/1.6
def blink(T,L,down=.07,hold=.03,up=.13):
    """1 open, 0 shut"""
    o=1.
    for b in L:
        q=b if isinstance(b,tuple) else (b,down,hold,up);t,d,h,u=q;o=min(o,1-(ss(t-d,t,T)*(1-ss(t+h,t+h+u,T))))
    return max(o,.015)
def gazeto(P,at,much=1.):
    d=(np.asarray(at,float)-P.out(P.body((0,.196,.06))))@P.R/P.size**2@P.B;d/=np.linalg.norm(d)+1e-9;return (float(np.clip(math.asin(np.clip(d[0],-1,1))/.55,-1.15,1.15)*much),float(np.clip(math.asin(np.clip(d[1],-1,1))/.50,-1.15,1.15)*much))
def breath(T,f=.62):return math.sin(6.2832*f*T)
class Way:
    """a path over the ground"""
    def __init__(s,pts,wet=False):
        from scipy.interpolate import CubicSpline
        P=np.array(pts,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];C=CubicSpline(t,P);u=np.linspace(0,t[-1],600);s.P=C(u);s.S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=0),axis=1))];s.L=s.S[-1];s.wet=wet
        q=np.linspace(-.4,s.L+.4,240);from scipy.ndimage import gaussian_filter1d as G
        h=np.array([max(gy(*s.xz(d)),.024 if wet else -1) for d in q]);s.q=q;s.h=G(h,6)
    def xz(s,d):
        d=float(d);x=np.array([np.interp(d,s.S,s.P[:,0]),np.interp(d,s.S,s.P[:,1])])
        if d<0:v=s.P[0]-s.P[4];x=s.P[0]+v/np.linalg.norm(v)*(-d)
        if d>s.L:v=s.P[-1]-s.P[-5];x=s.P[-1]+v/np.linalg.norm(v)*(d-s.L)
        return x
    def at(s,d):a=s.xz(d);f=s.xz(d+.06)-s.xz(d-.06);return np.array([a[0],float(np.interp(d,s.q,s.h)),a[1]]),math.atan2(f[0],f[1])
class Act:
    id='';hide=();mo=dict();dew=12;lit=True;samples=11;looks=3;extra=None
    def __init__(s,w,h):
        from paintcli import shot;s.w,s.h=w,h;s.a=shot(s.id)['a'];s.b=shot(s.id)['b'];s.setup()
    def setup(s):pass
    def light(s,T):s.w.S.sig=.055;shafts(s.w);s.w.gain(2,.55);s.w.gain(1,1.);s.w.gain(0,1.);wave();rings();puffs()
    def pose(s,T):raise NotImplementedError
    def cam(s,T):raise NotImplementedError
    def look(s,T,P):return {}
    def motes(s,T):return motes(T,**s.mo)
    def frame(s,sec,W,H,n,blur=True):
        T=s.a+sec;w=s.w;w.S.time=T;s.light(T);P=s.pose(T);a=s.pose(T-SHUT/2) if blur else None;b=s.pose(T+SHUT/2) if blur else None;big=W>1000 and s.lit
        w.thing(1);w.thing(2);w.thing(3)
        if P is not None:s.h.put(P,a,b,dew=s.dew,crisp=1 if big else 0,**s.look(T,P))
        if s.extra:s.extra(T);w.commit()
        x=snap(w,s.cam(T),W,H,n,s.cam(T-SHUT/2) if blur else None,s.cam(T+SHUT/2),mote=s.motes(T),lit=s.lit,looks=s.looks,samples=s.samples)
        return develop(x,EX)
class E1(Act):
    """black wood. two red eyes open and follow something passing above"""
    id='e1';P0=np.array([-.795,.075,1.60]);R=unit3((.73,0,-.68))
    mo=dict(box=((-1.4,.02,1.2),(.3,1.2,2.9)),n=420,size=(.0005,.0013))
    def front(s,T):return -2.4+5.2*max(T-94.56,0.)      # how far her light has come through the wood, left to right
    def above(s,T):x=min(s.front(T),2.6);return s.P0+s.R*x+np.array([.25,1.25,.35])
    def light(s,T):
        super().light(T);w=s.w;x=s.front(T);g=ss(93.5,94.6,T);a=s.P0+s.R*x;up=np.array([.62,.95,-.66])
        wave(s.P0+s.R*x,s.R,.55,.03+.05*g,.60,.55);shafts(w,base=.012+.022*ss(93.6,94.3,T)+.11*ss(94.6,95.6,T),rows=[(q[0],q[1],q[2],q[3],q[4],q[5]*(.025+.05*ss(93.6,94.3,T)+.925*ss(-.6,.5,x-(np.array([q[0]-s.P0[0],0,q[2]-s.P0[2]])@s.R))),*q[6:]) for q in NEAR(.30)],misty=.35);w.gain(1,.16+.36*g+.45*ss(94.6,95.6,T))
    def pose(s,T):
        o=ss(93.98,94.12,T)*(1.05+.12*math.exp(-max(T-94.12,0)/.12));o=max(min(o,blink(T,[(94.45,.05,.02,.10)])*1.2),.015);k=ss(94.62,95.62,T);up=ss(94.55,94.85,T);P=Tr.Pose(at=s.P0+[.02*k,0,-.0],yaw=mix(.42,.98,k)+.02*wob(T,.7),squash=.84+.08*up+.012*breath(T,.9),open=min(o,1.15),smile=.6,hands=[(-.09,.02,.10),(.09,.02+.05*up,.115)],tilt=mix(.06,-.10,k),lean=-.10*up)
        if T<94.6:P.gaze=(.25*wob(T,.8),.1)
        else:
            g0=(.25*wob(T,.8),.1);g1=gazeto(P,s.above(T));q=ss(94.58,94.72,T);P.gaze=tuple(mix(g0,g1,q))
        P.rise=.55+.75*up;P.ears=(1+.25*up,1+.25*up);return P
    def look(s,T,P):q=ss(94.0,94.15,T);return dict(eyeglow=.95-.45*ss(94.8,95.8,T),lamp=.045*q,pupil=1.25-.3*ss(94.6,94.9,T),glow=.02,glints=[[*(s.P0+[.35,.95,1.2]),.17,*(np.array([4.,5.6,8.8])*ss(94.7,95.4,T)),0,.7,0],[*s.above(T),.10,*(np.array([1.5,7.,6.5])*ss(94.5,94.75,T)*(1-ss(95.75,95.95,T))),0,0,0]])
    def cam(s,T):k=(T-s.a)/(s.b-s.a);e=mix([-.19,.335,2.36],[-.30,.265,2.08],k);return look(e+[.004*wob(T,.5),.003*wob(T,.6,2),0],s.P0+mix([.03,.20,.0],[.02,.195,0],k),56,lens=.0030,focus=float(np.linalg.norm(e-s.P0-[0,.17,.05])),near=.12)
def puffrows(P,T,L,vf=.10):
    """his breath in the cold: L = times he breathes out"""
    o=[];m=P.out(P.body((0,.137,.088)));f=(P.R/P.size)@np.array([0,0,1.])
    for i,t in enumerate(L):
        for j in range(4):
            a=T-t-j*.055
            if a<=0 or a>1.6:continue
            o.append([*(m+f*(.02+vf*a**.75)+np.array([.035+.24*a**.8,-.012+.05*a,0])),.014+.105*a**.8,.72*ss(0,.16,a)*math.exp(-a*1.7)*(1-ss(1.0,1.6,a)),i*3.7+j*1.3+a*.8])
    return o
def rim(at,k=1.):return (tuple(np.asarray(at)+[.30,.55,-.42]),.05,(.17*k,.22*k,.33*k),0.)
def fill(at,k=1.,amber=1.,rock=1.):
    """a dim sky from the front, a little light on the big rock, and the warm glow of the mushrooms from his right hand side"""
    return [(tuple(np.asarray(at)+[-.35,.5,1.2]),.12,tuple(np.array([.11,.13,.185])*k),0.),((.55,.75,2.75),.12,(.07*k*rock,.085*k*rock,.13*k*rock),0.),((-.86,.36,1.72),.06,(.070*amber,.030*amber,.007*amber),0.)]
class E2(Act):
    """he steps out into the moon"""
    id='e2';dew=0;P0=np.array([-.86,.075,1.66]);G=.12/.62
    def setup(s):s.way=Way([(-.90,1.64),(-.70,1.70),(-.52,1.77),(-.42,1.82)]);s.D=s.way.L
    def dist(s,T):return key(T,[(95.7,.0),(95.98,.10),(96.61,.25),(97.25,.40),(97.60,s.D),(99.5,s.D+.002)])
    def pose(s,T):
        d=s.dist(T);p,y=s.way.at(min(d,s.D-.01));p[0],p[2]=s.way.xz(d);ph=d/s.G;stop=ss(97.25,97.72,T);yaw=mix(y,.16,ss(97.0,97.85,T))+.02*wob(T,.6);up=ss(97.62,97.95,T)*(1-.75*ss(98.42,98.66,T));o=blink(T,[(97.36,.06,.03,.12)])*(1.04+.12*up)
        P=Tr.walk(ph,p,yaw,stride=.12,run=0.,open=o,smile=.8);st=Tr.Pose(hands=[(-.105,.045+.03*up,.10),(.105,.045+.03*up,.10)])
        P.hands=[mix(P.hands[i],st.hands[i],stop) for i in(0,1)];P.feet=[mix(P.feet[i],st.feet[i],stop) for i in(0,1)]
        lean=mix(P.lean+.05,-.16*up+.05*ss(98.42,98.66,T),stop);P=Tr.Pose(at=P.at,yaw=yaw,lean=lean,tilt=P.tilt*(1-stop)+.05*wob(T,.4)*stop,squash=P.squash*(1+.012*breath(T,.75))-.06*(1-ss(95.9,96.7,T))+.03*up,hands=P.hands,feet=P.feet,open=o,smile=.8,lift=P.lift)
        a=np.array([.35,1.9,3.0]);g=mix(gazeto(P,M0+[.45,.28,1.1]),gazeto(P,a),up);g=mix(g,(0,-.7),ss(98.40,98.60,T));P.gaze=tuple(g);P.rise=.80+.40*up;P.ears=(1+.30*up+.06*wob(T,1.3),1+.30*up+.06*wob(T,1.2,4));return P
    def look(s,T,P):return dict(eyeglow=.40-.15*ss(96.5,97.5,T),lamp=.020,pupil=1.15-.25*ss(96.7,97.2,T)+.25*ss(97.6,98.,T),lamps=fill(M0,1.3,1.,2.3)+[rim(P.at,.9)],glints=[[*(M0+[.35,.9,1.1]),.15,4.,5.6,8.8,0,.7,0]])
    def light(s,T):super().light(T);shafts(s.w,rows=NEAR(.42))
    def frame(s,sec,*a,**k):T=s.a+sec;s.PF=puffrows(s.pose(T),T,[96.95,97.98]);return super().frame(sec,*a,**k)
    def extra(s,T):puffs(s.PF)
    def cam(s,T):k=(T-s.a)/(s.b-s.a);e=mix([-.30,.262,2.68],[-.405,.218,2.47],ss(0,1,k)*.6+.4*k);return look(e+[.004*wob(T,.4),.003*wob(T,.5,2),0],mix([-.64,.250,1.70],[-.43,.252,1.80],ss(0,.75,k)),62,lens=.0035,focus=float(np.linalg.norm(e-s.pose(T).at-[0,.19,0])),near=.2)
def NEAR(k=.22,k1=1.):
    """the same shafts, but with thin air where the lens stands inside one"""
    q=[list(z) for z in SHAFTS];q[0][9]*=k;q[1][9]*=k1;return q
class E3(Act):
    """hush. the block turns by itself and glows on him; he looks from it up to the sky"""
    id='e3';dew=10
    mo=dict(box=((-.9,.05,1.5),(.2,.7,2.5)),n=260,size=(.0003,.0009))
    def up(s,T):return ss(99.72,100.05,T)
    def pose(s,T):
        up=s.up(T);b=breath(T,.55);P=Tr.sit(M0+[0,0,.02],.10+.10*up+.015*wob(T,.5),squash=.93+.012*b,open=blink(T,[(99.62,.07,.03,.14)])*(1.02+.13*up),smile=mix(.9,.5,up),hands=[(-.056,.094+.003*b,.138),(.056,.094+.003*b,.138)],tilt=.05-.09*up+.02*wob(T,.35),lean=.07-.17*up)
        c=s.cube(T,P)[0];P.gaze=tuple(mix(gazeto(P,c+[0,.0,-.0]),gazeto(P,M0+[.55,1.5,1.6]),up));P.rise=.70+.30*up;P.ears=(.95+.35*up+.05*wob(T,1.1),.95+.35*up+.05*wob(T,1.2,4));return P
    def glow(s,T):return .55+.75*ss(98.9,99.7,T)+.12*math.sin(6.2832*.8*T)
    def light(s,T):super().light(T);shafts(s.w,rows=NEAR())
    def cube(s,T,P):a=.4+1.15*(T-98.7)+.25*math.sin(1.7*T);return (P.out((0.,.108+.0035*math.sin(T*2.4),.166)),(P.R/P.size)@Tr.rot(a,.42,.12*math.sin(T*1.3)),.0135,.60*s.glow(T),.030*s.glow(T))
    def look(s,T,P):return dict(eyeglow=.20,lamp=.0,pupil=1.15+.18*s.up(T),wet=1.3,cube=s.cube(T,P),lamps=fill(M0,.8)+[rim(M0,.45)],glints=[[*(M0+[.35,.9,1.1]),.24,4.,5.6,8.8,0,.7,0]])
    def cam(s,T):k=(T-s.a)/(s.b-s.a);e=M0+mix([-.085,.165,.66],[-.035,.170,.59],k);return look(e+[.002*wob(T,.4),.002*wob(T,.5,2),0],M0+mix([.012,.135,.05],[.012,.146,.05],ss(.3,.8,k)),41,lens=.0030,focus=float(np.linalg.norm(e-(M0+[0,.18,.10]))),near=.1)
class E7(Act):
    """his face. wide wet eyes, one slow blink"""
    id='e7';dew=12
    def setup(s):
        a=[honeysuckle(M0+np.array(q),face=f,seed=i+3,size=z) for i,(q,f,z) in enumerate([([(.60,.52,-.30),(.46,.43,-.24),(.36,.33,-.19),(.305,.255,-.13)],(-.45,-.15,1.),1.),([(.66,.06,-.22),(.52,.13,-.20),(.43,.145,-.15),(.385,.14,-.10)],(-.6,.1,1.),.9),([(-.36,-.06,.22),(-.27,.04,.225),(-.20,.105,.222),(-.158,.128,.214)],(.75,.55,.45),.62)])]
        o=[];f=[];b=0
        for v,g,m in zip(*zip(*a),(.80,.85,.42)):v=v.copy();v[:,6:9]*=m;o.append(v);f.append(g+b);b+=len(v)
        s.HS=(np.concatenate(o),np.concatenate(f).astype(np.uint32))
    def extra(s,T):s.w.thing(2,*s.HS)
    mo=dict(box=((-.8,.10,1.6),(.0,.6,2.4)),n=160,size=(.0003,.0008))
    def pose(s,T):
        b=breath(T,.5);o=(1-ss(116.98,117.24,T)*(1-ss(117.40,117.78,T)))*(1.06+.08*ss(117.45,118.1,T));P=Tr.sit(M0,.06+.02*wob(T,.3),squash=.94+.010*b,open=max(o,.015),smile=.9,tilt=.05*ss(117.4,118.3,T)+.012*wob(T,.4),lean=.03+.01*b);P.gaze=tuple(mix(gazeto(P,M0+[.10,.34,.75]),gazeto(P,M0+[-.02,.30,.62]),ss(117.3,117.8,T)));P.rise=.85+.18*ss(117.4,118.2,T);P.ears=(1+.05*wob(T,1.1),1+.05*wob(T,1.3,3));return P
    def light(s,T):super().light(T);shafts(s.w,rows=NEAR())
    def look(s,T,P):q=.35+.65*ss(117.35,117.9,T);return dict(eyeglow=.20,lamp=0.,pupil=1.25+.15*ss(117.4,118.2,T),wet=1.5,glints=[[*(M0+[.30,.62,.75]),.17,5.,7.,11.,0,.7,0],[*(M0+[-.13,.05,.42]),.020,.4*q,7*q,6.5*q,1,.5+.8*(T-116),0]],lamps=fill(M0,.9,1.4)+[(tuple(M0+[-.34,.42,-.30]),.05,(.05,.07,.11),0.),(tuple(M0+[-.10,.03,.36]),.03,(.0008*q,.011*q,.010*q),0.),(tuple(M0+[.20,.42,.02]),.04,(.045,.030,.012),0.),(tuple(M0+[-.24,.26,.32]),.03,(.0075,.0055,.003),0.)])
    def cam(s,T):k=(T-s.a)/(s.b-s.a);e=M0+mix([-.08,.180,.49],[-.05,.185,.42],k);return look(e+[.0015*wob(T,.35),.0012*wob(T,.45,2),0],M0+[.0,.175,.05],40,lens=.0030,focus=float(np.linalg.norm(e-(M0+[0,.196,.09]))),near=.08)
# ------------------------------------------------------------------ e4: he runs after her
class Spray:
    """drops thrown up from water. L=[(time, place, how many, how hard, seed)]"""
    def __init__(s,L):
        o,f=Tr._ball(np.zeros(3),1.,(.9,.95,1.),.05,4,6);o[:,10]=.30;s.o,s.f=o,np.asarray(f,np.uint32);C=[]
        for t,at,n,v,sd in L:
            r=np.random.default_rng(sd);a=r.random(n)*6.283;e=.5+r.random(n)*.95;q=v*(.35+.75*r.random(n));C.append(np.c_[np.full(n,t)+r.random(n)*.05,np.repeat(np.asarray(at,float)[None],n,0)+np.c_[np.cos(a),0*a,np.sin(a)]*.03,np.cos(a)*np.cos(e)*q,np.sin(e)*q*1.25,np.sin(a)*np.cos(e)*q,.0008+.0026*r.random(n)**3])
        s.C=np.concatenate(C) if C else np.zeros((0,8))
    def at(s,T):
        c=s.C;u=np.maximum(T-c[:,0],0);x=c[:,1:4]+c[:,4:7]*u[:,None];x[:,1]-=4.9*u*u;on=(T>=c[:,0])&(x[:,1]>.028);rd=np.where(on,c[:,7],1e-5);x[~on,1]=-1.;return x,rd
    def rows(s,T):
        x,rd=s.at(T);n=len(x);m=len(s.o);v=np.tile(s.o,(n,1));v[:,:3]=v[:,:3]*np.repeat(rd,m)[:,None]+np.repeat(x,m,0);return v
    def put(s,w,T,k=1):
        if not len(s.C):return
        a,b,c=s.rows(T),s.rows(T-SHUT/2),s.rows(T+SHUT/2);m=len(s.o);n=len(s.C);x,_=s.at(T);on=np.nonzero(x[:,1]>.0)[0]
        if not len(on):w.thing(k);return
        f=(s.f[None]+(on[:,None,None]*m).astype(np.uint32)).reshape(-1,3);w.thing(k,a,f);D.wood_dynpos(w.w,k,len(a),p(f32(b[:,:3])),p(f32(c[:,:3])))
RUN=dict(stride=.20,run=.75);GAIT=Tr.gait(.20,.75);BEAT=.6308
def side(a,m,b,k):a,m,b=(np.asarray(z,float) for z in(a,m,b));return a*(1-k)**2+m*2*k*(1-k)+b*k*k
class E4(Act):
    """soft. he scampers after her: along the bank, then through the stream; he stumbles, looks up, goes on"""
    id='e4';CUT=103.56;dew=5;samples=23
    # nothing may pass between the lens and his eyes: four fern fronds (stem and leaflets), one flower, and single leaflets and grass blades. found by shooting rays from the lens to both eyes in every picture
    hide=(32736,38456,38655,38693,38734,38757,39055,41000,43625,44052,44200,46716,
          31805,28494,28625,28640,28689,29401,29684,30510,31593,32937,46947,47011,47482,
          30251,28193,29836,29946,30181,30557,30741,47120,47747,48059,48127,48230,
          32768,33889,33994,34209,34868,34941,36409,36570,36597,37230,37576,
          45196,45572,45907,45980,46005,46009,46148,46217,46280,
          28262,28396,28410,28942,29212,29701,31251,31325,31493,31555,32113,32846,33080)
    def setup(s):
        s.w1=Way([(-2.0,2.48),(-1.6,2.46),(-1.2,2.40),(-.8,2.42),(-.45,2.38),(.0,2.42)]);s.w2=Way([(-.30,2.16),(.05,2.30),(.40,2.38),(.75,2.43),(1.10,2.52),(1.60,2.70)],wet=True)
        s.K2=[(103.2,.23),(103.56,.50),(104.19,.50+GAIT),(104.52,.50+GAIT+.17),(105.30,.50+GAIT+.185),(105.77,.50+GAIT+.40),(106.09,.50+GAIT+.66),(106.4,.50+GAIT+.92)]
        L=[];F=[]
        for i,t in enumerate((103.56,103.875,104.19)):q=s.w2.xz(s.d2(t)+.05);L.append((t,(q[0],.03,q[1]),60,.85,20+i));F.append((t,q,.8))
        q=s.w2.xz(s.d2(104.50)+.13);L.append((104.50,(q[0],.03,q[1]),300,1.45,31));L.append((104.55,(q[0]+.05,.03,q[1]+.05),140,1.0,32));F.append((104.50,q,1.8))
        for i,t in enumerate((105.62,105.77,106.0)):q=s.w2.xz(s.d2(t)+.05);L.append((t,(q[0],.03,q[1]),56,.9,40+i));F.append((t,q,.8))
        s.spray=Spray(L);s.F=F
    def d2(s,T):return key(T,s.K2)
    def pose(s,T):
        up=0.
        if T<s.CUT:
            ph=(T-101.04)/BEAT;d=.03+GAIT*ph;p_,y=s.w1.at(d);j=[(101.72,102.30,.10)];h=0.
            P=Tr.walk(ph,p_,y-.42,**RUN)
            for a,b,hi in j:
                u=(T-a)/(b-a)
                if 0<u<1:h=4*u*(1-u);P.at=P.at+[0,hi*h,0];P.feet=[mix(P.feet[0],(-.070,.03,-.03),min(h*1.6,1)),mix(P.feet[1],(.070,.03,.06),min(h*1.6,1))]
                P.squash*=1-.16*math.exp(-((T-b-.05)/.06)**2)-.08*math.exp(-((T-a+.03)/.05)**2)
            v=.72;P.lean=.10+.05*math.sin(ph*12.566)-.12*h;st=0.;up=.75
        else:
            d=s.d2(T);p_,y=s.w2.at(d);ph=d/GAIT+.42;P=Tr.walk(ph,p_,y-.40,**RUN);v=(s.d2(T+.02)-s.d2(T-.02))/.04
            st=ss(104.19,104.46,T)*(1-ss(105.28,105.62,T));up=ss(104.74,104.95,T)*(1-ss(105.42,105.7,T))
            P.lean=mix(.10,mix(.62,.02,up),st);P.squash=mix(P.squash,mix(.86,.93,up)-.10*math.exp(-((T-104.53)/.07)**2),st);P.lift=mix(P.lift,-.030,st);P.feet=[mix(P.feet[0],(-.080,.0,-.045),st),mix(P.feet[1],(.080,.0,-.02),st)]
        b=breath(T,1.6);cat=(-.048+.004*b,.100,.128);free=mix(P.hands[1]+[.02,.03,0],(.150,.075,.03+.05*math.sin(ph*6.283)),.6)
        if T>=s.CUT:low=(-.088,.050,.118);cat=(side(side(cat,(-.27,.16,.03),(-.125,.275,.08),st),(-.29,.16,.05),low,up*st) if T<105.1 else mix(cat,low,st)) if st>0 else cat;free=mix(free,(.105,.006,.125),st)
        P.hands=[np.asarray(cat,float),np.asarray(free,float)];P.open=1.05+.12*up;P.open*=blink(T,[(102.36,.05,.03,.10),(104.47,.06,.07,.12)]);P.smile=.9
        P.at=P.at+[0,.0,0];t_=s.star(T);P.gaze=tuple(np.array(gazeto(P,t_))*(.55+.45*up)*(1-.8*st*(1-up)));P.rise=.85+.35*up;P.ears=(1.05+.25*up+.15*math.sin(ph*12.566),1.05+.25*up+.15*math.sin(ph*12.566+.8));P.tilt+=.03*wob(T,.7);P.drag=(0,-.0035*math.cos(ph*12.566),-.0075*min(v/.7,1.4));return P
    def star(s,T):
        if T<s.CUT:return s.w1.at(.03+GAIT*(T-101.04)/BEAT)[0]+[.9,1.3,.55]
        return np.array([.3+1.1*(T-104.6),1.5,2.55])
    def cube(s,T,P):a=2.0*T;return (P.out(P.hands[0]+[.012,.018,.004]),(P.R/P.size)@Tr.rot(a,.5),.0135,.75,.036)
    def look(s,T,P):return dict(eyeglow=.30,lamp=.030,pupil=1.1,cube=s.cube(T,P),lamps=fill(P.at,mix(1.8,3.2,ss(103.4,103.7,T)),1.,1.6/mix(1.,1.8,ss(103.4,103.7,T)))+[rim(P.at,mix(2.4,1.,ss(103.4,103.7,T)))],glints=[[*(P.at+[.35,.9,1.1]),.16,5.,7.,11.,0,.7,0]])
    def light(s,T):
        super().light(T);q=NEAR(.45,.42)
        if T>=s.CUT:q[1]=[.80,.03,2.40,.40,.10,6.2,2.6,.45,3.6,1.6];s.w.S.sig=.034;s.w.gain(2,.72)
        shafts(s.w,rows=q,misty=.3);rings([(q[0],.03,q[1],T-t,.55*a,.045) for t,q,a in s.F if 0<T-t<2.2])
        if T<s.CUT:x=-2.2+1.9*(T-101.04);wave((x,0,2.4),(1,0,0),.7,.8,1.15,.5)
        else:x=.1+1.6*(T-104.75);wave((x,0,2.1),(1,0,-.2),.6,.8,1.1,.6)
    def extra(s,T):
        if T>s.CUT:s.spray.put(s.w,T)
    def track(s,T,span=.34):
        """where he is, without the bounce"""
        o=[]
        for q in np.linspace(-span,span,9):
            t=T+q
            if (t<s.CUT)!=(T<s.CUT):t=2*s.CUT-t
            o.append(s.w1.at(.03+GAIT*(t-101.04)/BEAT)[0] if t<s.CUT else s.w2.at(s.d2(t))[0])
        return np.mean(o,0)
    def cam(s,T):
        x=s.track(T);u=s.pose(T).at
        if T<s.CUT:
            k=(T-101.04)/(s.CUT-101.04);e=np.array([mix(-1.55,-.12,k),mix(.60,.37,ss(.05,.8,k)),mix(3.24,3.00,k)]);to=np.array([x[0]+mix(.26,.02,k),mix(x[1],u[1],.3)+.165,2.42]);return look(e+[0,.006*wob(T,1.2),0],to,mix(74,66,k),lens=.0040,focus=float(np.linalg.norm(e-u-[0,.18,0])),near=.2,roll=1.2*wob(T,.5))
        k=(T-s.CUT)/(s.b-s.CUT);e=mix([1.10,.235,3.30],[1.20,.185,3.24],ss(0,1,k)*.5+.5*k);to=np.array([x[0]+mix(.10,.0,ss(0,1,k)),mix(x[1],u[1],.25)+.150+.055*ss(105.5,106.09,T),x[2]]);return look(e+[0,.004*wob(T,.8),0],to,52,lens=.0040,focus=float(np.linalg.norm(e-u-[0,.18,0])),near=.2,roll=-1.2*wob(T,.5))
ACTS=dict(e1=E1,e2=E2,e3=E3,e4=E4,e7=E7)
_S={}
def stage(rough=False,hide=()):
    if 'w' not in _S:_S['w']=night(*(('n1_draft',14,1) if rough else ('n1',)),hide=hide);_S['h']=Him(_S['w'])
    return _S['w'],_S['h']
def play(id):
    from paintcli import frames,save as keep,W,H,N
    A=None
    for f,s,q in frames(id):
        if A is None:A=ACTS[id](*stage(hide=ACTS[id].hide))
        t=time.time();x=A.frame(s,W,H,N);keep(q,x);print(f'{time.time()-t:.1f}s',flush=True)
