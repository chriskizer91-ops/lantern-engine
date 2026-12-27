"""9.68 to 16.31, wood C, golden afternoon: down the soft red hill to the snail (slide), and THE picture of the film, behind the one blade of grass (blade)."""
from clearing import *
from clearing import _h
import terror as TR
def dent(v,c,n,r,deep,k=None):
    """the fur gives way like a cushion: round the place c it goes in along n (which way is out), deep metres, r wide, and swells up a little round it. k: how much of it each corner of v feels. changes v"""
    if abs(deep)<.001:return
    i=np.nonzero(np.abs(v[:,:3]-c.astype(np.float32)).max(1)<r*2.6)[0]
    if not len(i):return
    d=v[i,:3].astype(float)-c;h=d@n;q=((d-h[:,None]*n)**2).sum(1)/r**2;d=deep*(1.12*np.exp(-q)-.12*np.exp(-q*.36))*np.exp(-(h/(2.2*r))**2);v[i,:3]-=(n*(d if k is None else d*k[i])[:,None]).astype(np.float32)
def add(*D):
    """several small changes on top of a pose: add(pose, dict(lean=.1), dict(hands=...))"""
    o=dict(D[0])
    for d in D[1:]:
        for n,x in d.items():o[n]=np.asarray(o[n],float)+np.asarray(x,float) if np.ndim(x) or np.ndim(o[n]) else o[n]+x
    return o
def mix2(a,b,k):return {n:mix(a[n],b[n],k) if np.ndim(b[n]) else a[n]*(1-k)+b[n]*k for n in b}
def awake(d,T,much=1.,blinks=()):
    """alive(), but he blinks only when we say so"""
    o=alive({**d,'open':.4},T,much,seed=.9);o['open']=d['open']*(1-.84*max([math.exp(-((T-t)/.050)**2) for t in blinks] or [0.]));return o
PAINT0=getattr(TR._paint,'plain',TR._paint)
def pupils(k):
    """his pupils k times as wide (1: as always). set it before the picture and back to 1 behind it"""
    def make(j):
        old=PAINT0(j)
        def paint(u):
            r=np.hypot(u[:,0],u[:,1]);t=np.interp(np.arctan2(r,u[:,2]),[0,.36*k,.80,3.2],[0,.36,.80,3.2]);q=np.sin(t)/np.maximum(r,1e-9);return old(np.stack([u[:,0]*q,u[:,1]*q,np.cos(t)],1))
        return paint
    make.plain=PAINT0;TR._paint=make if abs(k-1)>.004 else PAINT0
# ---------------------------------------------------------------- down the red hill
STEP=(9.76,9.84,9.99,10.17,10.33)          # he touches the fur, is deepest in it on the second soft step, and is down on the fifth
AIRY=P_(squash=1.07,feet=_h(.090,-.030,.050),hands=_h(.180,.245,.035),lean=.08,spike=1.35,smile=.2)          # falling, as the shot before leaves him
SUNKEN=P_(squash=.72,lift=-.030,feet=_h(.060,-.010,.030),hands=_h(.192,.175,.030),lean=-.02,spike=.85,smile=1.6)          # deep in the fur, the feet under him
RIDE=P_(squash=.96,lift=-.020,feet=_h(.088,-.030,.128),hands=_h(.192,.232,.030),lean=-.02,spike=1.05,smile=1.7)          # sitting, feet first and low, hands high and wide: again!
SEATED=P_(squash=.90,lift=-.026,feet=_h(.080,.010,.120),hands=_h(.115,.050,.105),lean=.02,spike=.75,smile=.8,open=.95)
NOSE=add(SEATED,dict(lean=.22,squash=.06,spike=.25,smile=.4));SUNK={**SEATED,'lean':-.24,'squash':.86,'feet':A(_h(.098,.008,.125)),'spike':.6,'smile':-.2,'open':1.}
CLOSER={**SEATED,'lean':.24,'tilt':-.16,'smile':-.1,'open':.92,'squash':.95,'hands':A(_h(.098,.040,.120))}
AHA={**SEATED,'lean':-.08,'squash':1.14,'open':1.,'spike':1.40,'smile':1.5,'tilt':.04,'hands':A(_h(.165,.140,.060))}
BUN=P_(squash=.80,lift=-.045,feet=_h(.04,.03,.04),hands=_h(.055,.015,.035),lean=.22,spike=1.15,open=1.,smile=.8)          # a ball, like the shell beside him
class Slide(Clearing):
    "he falls into the soft red hill, slides down it to the snail, sees it hide, and copies it: so THAT is how you say hello here"
    name,a,b='slide',9.68,11.97
    WAY=[(.30,0.),(.315,.03),(.385,.25),(.44,.43)];FOOT=(.50,2.05)          # x, and how far below the top of the hill he comes down each time
    SN=(.525,2.365);YAW=2.95;BACK=.22;SLOPE=.75
    def slope(s,T,**k):
        """the red hill for this shot: a step further back, and its steep side drawn out into a slope one can slide down"""
        w=s.w;v,f=hill(w,T,at=(DEN[0],DEN[1]-s.BACK),**k);v=v.copy();v[:,2]+=s.SLOPE*np.maximum(s.crest-v[:,1],0);q=v[:,3:6];q[:,1]+=s.SLOPE*q[:,2];q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9;return v,f
    def thicker(s,v,f):
        """so near, her fur is too thin: the side we see gets every hair three times, a hair's breadth beside each other"""
        if s.near_ is None:q=v[:,:3];m=(q[:,0]>-.25)&(q[:,2]>1.45)&(q[:,1]>.25);k=m[f].all(1);i=np.nonzero(m)[0];n=np.zeros(len(v),np.int64);n[i]=np.arange(len(i));s.near_=(i,n[f[k]])
        i,g=s.near_;u=v[i];n=len(v);z=np.zeros((1,12),np.float32);z[0,:3]=[.0065,.0045,-.003];x=np.zeros((1,12),np.float32);x[0,:3]=[-.0070,.0020,.004];return np.concatenate([v,u+z,u+x]),np.concatenate([f,(g+n).astype(f.dtype),(g+n+len(u)).astype(f.dtype)])
    def setup(s):
        w=s.w;s.crest=w.y(*DEN)+.56;v,f=s.slope(9.68,breath=.5);s.near_=None;s.thicker(v,f);n=90;s.x0,s.z0,s.h=0.,1.1,.0125          # how high the fur stands: the highest hair in every square, made soft
        i=((v[:,0]-s.x0)/s.h).astype(int);j=((v[:,2]-s.z0)/s.h).astype(int);k=(i>=0)&(i<n)&(j>=0)&(j<n);H=np.full((n,n),-9.);np.maximum.at(H,(i[k],j[k]),v[k,1]);g=A([[w.y(s.x0+a*s.h,s.z0+b*s.h) for b in range(n)] for a in range(n)]);s.H=cv2.GaussianBlur(np.maximum(H,g).astype(np.float32),(0,0),1.6)
        s.P5=[]
        for x,d in s.WAY:
            Z=np.arange(1.42,2.15,.005);h=A([s.top(x,z) for z in Z]);z=Z[0] if d==0 else Z[np.argmax((h<h[0]-d)&(Z>s.P5[-1][2]))];s.P5.append(A([x,s.top(x,z)-.035,z]))
        s.P5.append(on(w,*s.FOOT))
    def top(s,x,z):return float(s.H[int(round((x-s.x0)/s.h)),int(round((z-s.z0)/s.h))])
    DEEP=.060          # how far the first landing presses him into her
    def seat(s,T,air=True):
        """where he sits: out of the air into the fur, and then from step to step: up over the bulge, and down. and how hard the last one still squashes him. air=False: only the way, for the camera"""
        i=int(np.clip(sum(t<=T for t in STEP)-1,0,3));u=float(np.clip((T-STEP[i])/(STEP[i+1]-STEP[i]),0,1));a,b=s.P5[i],s.P5[i+1];q=mix(a,b,u)
        if i:q[1]=a[1]+(b[1]-a[1])*u**1.7+(.11,.15,.13)[i-1]*u*(1-u)
        if air:q[1]+=float(np.interp(T*30,[290,291,292,293,294,295],[.180,.062,.004,-.028,-.049,-s.DEEP]))*(1-ss(9.85,9.93,T))          # picture by picture: his toes brush the fur in the first one, he is in it in the second, deepest on 9.833
        return q,max(fall(T,t,.070) for t in STEP[1:])
    def lens(s,T):
        """the camera goes down in ONE long even curve, never more than 26 dots of 480 in a picture; the bobbing is his alone. (his way, averaged over a third of a second: all four hops are gone from it)"""
        x=np.linspace(-.35,.45,41);w=np.exp(-(x/.09)**2/2);c=sum(k*s.seat(max(T-q,9.68),False)[0] for k,q in zip(w,x))/w.sum();high=.60*(1-ss(9.72,10.02,T))
        eye=mix(A([-.20,.80,2.72]),on(s.w,-.05,2.66,.125),ss(9.78,10.60,T));return eye,c+mix(A([.0,.105,0]),A([.004,.138,.10]),ss(9.80,10.55,T))+A([0,.140*high,0])
    def him(s,T):
        w=s.w;at,hit=s.seat(T);d=keys(T,(9.675,AIRY),(9.735,{**AIRY,'feet':A(_h(.080,-.012,.040)),'smile':.6},'line'),(9.835,SUNKEN,'out'),(9.92,RIDE),(10.20,RIDE),(10.27,{**mix2(RIDE,NOSE,.45),'hands':A(_h(.185,.080,.030))},'line'),(10.33,NOSE,'line'),(10.55,add(NOSE,dict(lean=.03))),(10.67,SUNK,'hit'),(10.80,add(SUNK,dict(lean=.03))),(11.08,CLOSER),(11.24,add(CLOSER,dict(lean=.03,tilt=-.03))),(11.33,AHA,'hit'),(11.55,add(AHA,dict(squash=.02))))
        if 9.86<T<10.45:air=max(math.sin(math.pi*np.clip((T-a)/(b-a),0,1)) for a,b in zip(STEP[1:],STEP[2:]));d=add(d,dict(squash=-.21*hit+.07*air*(T<10.17),lean=.07*hit,hands=A([[-.012,-.075,.02],[.012,-.075,.02]])*(hit*1.5-.5*air)*ss(10.36,10.26,T)))          # every step: a soft plump, the arms fly up in between and flop down
        d['pitch']=keys(T,(9.67,.06),(9.735,-.08,'line'),(9.84,-.14),(9.99,-.34),(10.17,-.30),(10.33,0.,'hit'),(10.55,0.),(10.67,-.16,'hit'),(10.90,-.14),(11.10,0.))
        for n,t in(('hands',11.67),('feet',11.72),('squash',11.77),('lean',11.83),('lift',11.77),('tilt',11.83),('smile',11.83),('spike',11.77)):          # zip: claws, arms, tummy, head
            if T>t-.16:d[n]=keys(T,(t-.16,d[n]),(t-.07,d[n]+(A(_h(.02,.02,.0)) if n=='hands' else .03 if n=='squash' else 0)),(t,BUN[n],'hit'))
        d=awake(d,T,.6);at=at-A([0,.014,.068])*keys(T,(10.55,0.),(10.67,1.,'hit'),(10.90,.9),(11.10,.25),(11.33,.4));yaw=keys(T,(9.68,-.30),(10.17,-.26),(10.33,-.10));return posed(d,at,yaw,look=s.eyeto(T),much=.85)
    def eyeto(s,T):
        a=on(s.w,*s.SN,.115);sh=on(s.w,s.SN[0]+.02,s.SN[1]+.03,.06);lens=A([-.05,0,2.62])+A([0,.60,0]);below=s.P5[0]+A([.0,-.05,.60])
        return keys(T,(9.72,below),(9.86,below+A([0,.25,.3])),(10.06,a),(10.78,a),(11.05,sh),(11.30,sh),(11.45,mix(sh,lens,.35)),(11.83,mix(a,lens,.5)))
    def snail(s,T,P):
        """the first eye goes in on 10.67. the second stays, looks, and slides in slowly along the held note. then the shell tips over and rocks a little"""
        u=T-10.67;q=lambda a,b:ss(a,b,u);pre=q(-.36,-.22)*(1-q(-.14,-.05));slow=min(max((T-10.79)/.27,0),1);slow=slow*slow*(1.6-.6*slow);v=max(u-.01,0);r1=q(-.03,.05)*math.exp(-v/.20);v2=max(T-11.12,0);r2=ss(11.05,11.13,T)*math.exp(-v2/.13);k=ss(10.98,11.13,T)
        duck=dict(pull=.74*q(-.125,.04)+.26*k,stalks=((1+.06*pre)*(1-.10*q(-.06,.08)*(1-q(.10,.25)))*(1-slow),(1+.06*pre)*(1-q(-.13,-.005))),eyes=(1-ss(10.99,11.06,T),1-q(-.08,-.02)),feelers=1-q(-.13,-.01),mouth=1-q(-.13,-.04),rise=.5*pre,lag=.60*k,tilt=-.52*k+.17*r1*math.sin(2*math.pi*3.4*v)+.14*r2*math.sin(2*math.pi*3.6*v2),pitch=.10*r1*math.cos(2*math.pi*3.1*v)+.05*r2*math.cos(2*math.pi*3.2*v2)-.05*pre)
        m=(P.out(P.body(EYE[0]))+P.out(P.body(EYE[1])))/2;return s.w.snail.pose(on(s.w,*s.SN,.065),s.YAW,size=2.4,**{'hand':1,**Q.mixed(Q.sfidget(T,2.,.6*(1-ss(10.5,10.65,T))),duck),'look':m,'much':.8})
    AIR=9.
    def air(s,T,P):
        """a warm light from above in front, only for the first pictures: his forehead is as bright as at the end of the shot before"""
        return P.out(P.body((0,.17,0)))+A([-.35,.75,.75]),.13,A([1.25,1.,.78])*s.AIR*mix(1.,0.,ss(9.69,9.78,T)),0.
    def draw(s,T):
        w=s.w;P=s.him(T);v,f=s.thicker(*s.slope(T))
        out=A([-.10,.62,.78]);out/=np.linalg.norm(out)
        c=s.P5[0]+A([0,.02,0]);z=ss(9.695,9.83,T)*(1-ss(9.86,10.10,T))+.18*math.exp(-max(T-9.95,0)/.10)*math.cos(2*math.pi*3.0*(T-9.95))*ss(9.95,10.05,T);up=A([0,1.,.1])/math.hypot(1,.1)          # the first landing: he goes in deep, and all round him the fur bulges up
        dent(v,c,up,.24,-.050*z);dent(v,c,up,.115,.135*z)
        for i,t in list(enumerate(STEP))[2:]:          # every place he has sat on goes in under him and comes up again behind him, with a little swing
            if T>t-.03:u=1-ss(STEP[min(i+1,4)]-.02,STEP[min(i+1,4)]+.24,T) if i<4 else 1.;n=out if i<4 else A([0,.25,.97]);dent(v,s.P5[i]+n*.02+(A([0,.10,-.09]) if i==4 else 0),n/np.linalg.norm(n),.085,.060*ss(t-.04,t+.03,T)*(u-.22*(1-u)*settle(T,STEP[min(i+1,4)]+.16,1.,3.4,.2)*(i<4))*(1. if i<4 else .5+.5*ss(10.55,10.67,T)))
        s.ex=LIT8[s.light]*(1-.13*ss(9.76,9.90,T)*(1-ss(10.33,10.57,T)))          # while the camera travels the lens closes a hair: with that the flash test needs only a tenth of the mixing (SOFT)
        eye,to=s.lens(T)          # the third gap in the leaves: up there in the air he falls through the same sun that lies on the hill
        pupils(1+.42*ss(11.445,11.512,T)*(1-ss(11.74,11.87,T)))          # 11.50: the idea arrives
        try:s.show(T,P,things=[s.snail(T,P),w.things.cushion(on(w,*s.SN,-.01),.4,size=.95)],far=[(v,f),s.sway.mesh(T,wind=.4)],gaps=[((SX-.05,SZ+.1),0,1.05),((.36,1.95),.35,.75),((.30,1.42),.95,.50)],key=mix(12.,.6,ss(9.71,9.87,T)),more=[s.air(T,P)])
        finally:pupils(1)
        return cam(eye,to,42,T,hand=.25,near=.05,lens=.0025)
# ---------------------------------------------------------------- a fox whose head goes exactly where we want it
RIG=getattr(FX._rig,'plain',FX._rig);HEADB=[FX.BI[n] for n in('head','earl','earr','jaw')]
def puppet(m,at,yaw,L,H,face,tell=None,own=0.):
    """a fox in the pose L, but the middle of her head is at the place H (world) and her face looks as said: (which way in the world, nod, tilt). the neck points there without wringing itself, and what it cannot reach it stretches. tell: a list, gets how far that was. own 0..1: she carries her head herself again, the way the pose L says"""
    if own>=.999:return m.pose(at,yaw,**L)
    R0=rot(face[0]-yaw,face[1],face[2]);J=m.R.J;both=lambda a,b:(lambda u,_,v:u@v)(*np.linalg.svd(a*(1-own)+b*own))
    def rig(s,*a,**q):
        o=RIG(s,*a,**q)
        if s is not m or not hasattr(o,'M'):return o
        hp=np.linalg.inv(o.S)@(rot(yaw).T@(A(H,float)-at)/m.size)-R0@(m.R.H-J['head']);hp=hp*(1-own)+o.hp*own;Rh=both(R0,o.Rh);T_=Rh@o.Rh.T;Rc=o.Rb[3];nb=o.p[3]+Rc@(J['neck']-J['chest']);v=J['head']-J['neck'];t=Rc.T@(hp-nb);x,y=v/np.linalg.norm(v),t/np.linalg.norm(t);k=np.cross(x,y);sn=np.linalg.norm(k);Rn=Rc@(FX.axis(k/sn,math.atan2(sn,x@y)) if sn>1e-6 else np.eye(3))
        q0=FX.quat(Rn.T@Rh);w=2*math.atan2(q0[1:]@x,q0[0]);w=(w+math.pi)%(2*math.pi)-math.pi;Rn=Rn@FX.axis(x,w*.5);d=hp-nb-Rn@v          # half of the turn of the head is already in the neck
        for i in HEADB:o.M[i]=T_@o.M[i];o.O[i]=hp+T_@(o.O[i]-o.hp)
        i=FX.BI['neck'];o.M[i]=both(Rn,o.M[i]);o.O[i]=nb+d*.45;o.Rh,o.hp=Rh,hp;toH=m.R.H-J['head'];o.H=hp+Rh@toH;o.hw=lambda x:hp+(np.asarray(x)*m.R.hs+toH)@Rh.T
        if tell is not None:tell.append((float(np.linalg.norm(d))*m.size,w))
        return o
    rig.plain=RIG;FX._rig=rig
    try:return m.pose(at,yaw,**L)
    finally:FX._rig=RIG
def headshare(m,n):
    """how much each corner of her mesh belongs to the head (0..1)"""
    if not hasattr(m,'share8'):
        k=(m.w*np.isin(m.b,HEADB)).sum(1);m.share8=np.ones(len(m.V0),np.float32)
        for a,b,per,*_ in m.runs:m.share8[b]=np.repeat(k[a],per)
    q=np.ones(n,np.float32);q[:len(m.share8)]=m.share8;return q
# ---------------------------------------------------------------- behind the blade
PROUD=P_(squash=.95,hands=_h(.150,.070,.065),feet=_h(.076,0,.045),spike=.80,smile=.3,gaze=(0,.12),lean=.01)       # before the zip: proud, and as wide as he is
BREATH={**PROUD,'squash':1.03,'lean':-.06,'hands':A(_h(.160,.084,.060)),'spike':.85,'smile':.7}          # a deep proud breath
HELD={**BREATH,'squash':1.05,'lean':-.07,'hands':A(_h(.160,.092,.058)),'spike':1.95,'smile':.9}          # and now he holds it: every quill up
THIN={**HIDE,'squash':1.10,'smile':.5,'spike':.42,'lean':.035}
class Slim:
    """stands in for him for one picture: his tummy k narrower (.15) or rounder (-.05), eyes, head and feet stay as they are. fur: so many times lighter, for when he turns his face away from the sun"""
    def __init__(s,him,k,fur=1.):s.him,s.k,s.fur=him,k,fur
    def pose(s,P,**q):
        v,f=s.him.pose(P,**q);v=v.copy()
        if s.fur!=1:v[(v[:,11]==15)&(v[:,6:9].max(1)<.30),6:9]*=(1+(s.fur-1)*A([1.05,.95,.72])).astype(np.float32)
        if abs(s.k)<.002:return v,f
        R=P.R/P.size;L=(v[:,:3]-P.at)@R/P.size;e=P.body(EYE[0])[1]-.035;b=ss_(.004,.050,L[:,1])*(1-ss_(e-.055,e,L[:,1]));m=P.body(A([0,.13,0]));L[:,0]=m[0]+(L[:,0]-m[0])*(1-s.k*b);L[:,2]=m[2]+(L[:,2]-m[2])*(1-.5*s.k*b);v[:,:3]=(L*P.size@R.T+P.at).astype(np.float32);return v,f
STARE={**HIDE,'squash':1.08,'smile':-.2,'spike':1.2,'hands':A(_h(.100,.075,.060)),'gaze':A([.55,.05])}             # nose to nose
JOLT={**STARE,'squash':1.09,'lean':-.04,'spike':1.75,'smile':-.6,'hands':A(_h(.150,.095,.020))}          # boo: every quill up, he swells and leans back
AIR=P_(squash=1.15,hands=[(-.150,.235,.035),(.165,.245,.030)],feet=_h(.078,-.004,.085),spike=1.7,smile=-1.,gaze=(.55,.0),lean=-.06)      # the arms fly up, the feet leave the ground
OVER=P_(squash=1.02,hands=[(-.142,.150,.040),(.170,.230,.030)],feet=[(-.118,.030,.110),(.095,.030,.120)],spike=1.6,smile=-1.,gaze=(.55,.0),lean=-.02)          # tipping over backwards, the bottom goes first
SMACK=P_(squash=.72,lift=-.050,hands=[(-.196,.095,.045),(.108,.060,-.030)],feet=[(-.150,.020,.100),(.085,.016,.120)],spike=1.2,smile=-1.,gaze=(.55,0),lean=.08)          # bottom down
LEGS=P_(squash=.93,lift=-.044,hands=[(-.198,.070,.030),(.108,.050,-.045)],feet=[(-.158,.045,.100),(.088,.055,.120)],spike=1.45,smile=-.3,gaze=(.6,0),lean=-.02)          # and the legs flip up
GLAD=P_(squash=.875,lift=-.044,hands=[(-.180,.050,.060),(.112,.040,-.010)],feet=[(-.128,.006,.112),(.078,.006,.115)],spike=.95,smile=1.8,gaze=(.75,.05),lean=.0,tilt=-.08)
def puff(w,T,t0,at,n=40,seed=1,out=.75,up=1.1,size=.030):
    """dry needles that jump out from under somebody who sits down hard: flat and outward, turning, gone after half a second. rows for loose=[...]"""
    t=T-t0
    if not 0<=t<.75:return None
    q=np.random.default_rng(seed).random((n,9));a=6.28*q[:,0];v=out*(.35+.9*q[:,1]);k=.16*(1-math.exp(-t/.16));X=A(at,float)+np.stack([np.cos(a)*(.05+.05*q[:,2]+v*k),.008+up*(.4+.8*q[:,3])*t-4.9*t*t,np.sin(a)*(.05+.05*q[:,2]+v*k)*.8],1);X[:,1]=np.maximum(X[:,1],at[1]+.004)
    b=q[:,4]*6.28+(q[:,5]-.5)*24*min(t,.35);e=(q[:,6]-.5)*2.4+(q[:,7]-.5)*16*min(t,.35);L=size*(.5+.8*q[:,8])*(1-ss_(.42,.72,t+.12*q[:,2]))*.5;d=np.stack([np.cos(b)*np.cos(e),np.sin(e),np.sin(b)*np.cos(e)],1);u=np.cross(d,[.31,.88,.36]);u/=np.linalg.norm(u,axis=1,keepdims=True);c=np.cross(d,u);o=np.zeros((n,20),np.float32)
    o[:,:3]=X;o[:,3:6]=d*L[:,None];o[:,6:9]=u*(L*.09)[:,None];o[:,9:12]=c*(L*.09)[:,None];o[:,12:15]=(A([.34,.17,.05])*(1-q[:,2:3])+A([.72,.48,.18])*q[:,2:3]);o[:,18]=.6;return o[L>2e-4]
class Blade(Clearing):
    "he hides behind one thin blade of grass; behind him everybody comes out to look: the hill, the bird, the little fox"
    name,a,b='blade',11.97,16.31
    BIRD=(SX-.385,SZ+.12);TURN=.70;THUD=13.17;LANDS=(-.124,.060);HIGH=.045;FRONT=(.55,.38,.95,2.6)
    RUST=np.float32(FX.RUST/FX.CREAM)
    ZIP=(12.667,12.700,12.767,12.833)          # four quick taps, each with a stop behind it: claws, arms, tummy, quills and chin
    def setup(s):s.wind=dict(strength=.4,gusts=[(12.95,.5)])
    # ---- the hill that is a face
    def mother(s,T):
        """at first only a hill. one ear flips up behind it, then the other, the giant head rises, tips over toward us, and the chin comes down on her own back at THUD, with weight. she sleeps on, and breathes"""
        w=s.w;m=w.mum;at=on(w,*DEN);t=s.THUD;g=w.y(*DEN)
        up=ss(12.735,13.00,T);over=ss(12.78,13.13,T);dn=min(max((T-12.95)/(t-12.95),0.),1.)**2.2;u=max(T-t,0.);hit=ss(t-.035,t+.030,T)*math.exp(-u/.13);rock=hit*math.cos(2*math.pi*2.6*u)
        b=.42+.10*math.sin(2*math.pi*(T-11.9)/2.)*(1-up)+.20*up-.62*ss(13.02,13.42,T)+.075*(1-math.cos(2*math.pi*(T-13.55)/2.))*ss(13.4,13.9,T)          # her breath: in as she comes up, a long sigh out, then slowly on
        H=A([.375-.115*over,g+.215+.100*ss(12.38,12.52,T)+.197*up-.127*dn+.126*(b-.60*up)*ss(12.74,13.0,T)-.024*rock,1.27+.37*over]);face=(.05+.07*over,.50-.62*ss(12.76,13.0,T)+.14*ss(13.0,t,T)+.05*rock,.02-.17*ss(12.36,12.46,T)*(1-ss(12.74,12.95,T))+.12*over)
        L=hillk(w,T,0.,breath=-.3+2.*b,plump=1.35+.3*b,tail=-1.2,tailside=1.,tailbend=2.6);e=[1-1.14*ss(12.42,12.55,T)+.14*ss(12.56,12.68,T),1.15-1.29*ss(12.55,12.67,T)+.14*ss(12.68,12.80,T)]
        L['ears']=A(e)+.10*ss(13.1,13.4,T)+.16*hit+.42*ss(12.80,12.94,T)*(1-ss(13.06,13.17,T));L['eartip']=A([.55*fall(T,12.50,.10),.55*fall(T,12.61,.10)])+.35*ss(12.95,13.14,T)*(1-ss(t-.02,t+.06,T))-.40*rock
        L['earturn']=A([.60*ss(14.62,14.76,T)*(1-ss(14.86,15.06,T)),0.])          # one ear turns: was that somebody?
        L['cheeks']=.85*hit+.22*ss(t,t+.3,T)+.10*math.sin(2*math.pi*(T-13.75)/2.)*ss(13.6,14.,T);L['ruffle']=.55*hit+.06;v,f=puppet(m,at,DENYAW,L,H,face);v=v.copy();k=headshare(m,len(v));v[:,:3]+=((v[:,:3]-at)*(A([.98+.055*b,.90+.21*b,.98+.055*b])-1)*(1-k)[:,None]).astype(np.float32)
        c=H+A([.015,-.185,.10]);dent(v,c,A([.05,.80,.60]),.17,(.045*ss(t-.06,t+.02,T)+.030*rock)*1.,1-k)          # her back gives way under the chin
        q=np.clip((v[:,8]/(v[:,6]+1e-4)-.15)/.15,0,1)*ss_(.05,.45,1-k)*(v[:,1]>g+.30);v[:,6:9]=v[:,6:9]*(1-q[:,None])+v[:,6:9]*(q[:,None]*s.RUST)          # her white throat, turned up behind the ear, would look like snow: there she is red
        if hit>.01:p=(H+A([0,-.17,.06])).astype(np.float32);v[:,:3]+=(v[:,:3]-p)*A([.07,-.10,.05],np.float32)*(hit*k)[:,None]          # and the head goes flat on it for a moment
        return v,f
    # ---- himself
    def tap(s,t,T):return ss(t-.045,t+.002,T)          # from one picture to the next, and there it stops
    def him(s,T):
        w=s.w;c,ar,tu,ch=(s.tap(t,T) for t in s.ZIP);d=keys(T,(12.03,PROUD),(12.10,add(PROUD,dict(squash=-.012,lean=.012))),(12.167,BREATH,'hit'),(12.27,BREATH),(12.333,HELD,'hit'),(12.60,add(HELD,dict(squash=.008))))          # the two chords: he breathes in; he holds it
        d['hands']=mix(d['hands']+A(_h(-.014,.016,-.010))*c,THIN['hands'],ar)
        for m,k in dict(squash=tu,feet=tu,lean=ch,smile=ch,spike=ch,gaze=ch).items():d[m]=mix(d[m],THIN[m],k) if np.ndim(d[m]) else d[m]*(1-k)+THIN[m]*k
        s.slim=mix(-.05*ss(12.10,12.175,T)-.02*ss(12.28,12.34,T),.16,tu)*(1-ss(15.10,15.31,T));s.long=1-.62*c*(1-ss(13.6,14.5,T))          # the tummy goes in; the claws too, and come out again when nobody looks
        d=add(d,dict(squash=.035*settle(T,12.83,1.,4.,.12)+.022*settle(T,s.THUD,1.,5.,.12)))          # the ground shakes a little
        d['smile']=keys(T,(12.87,d['smile']),(13.0,.5),(13.6,1.),(15.05,1.),(15.25,.3)) if T>12.87 else d['smile']
        d['spike']=d['spike']+.30*settle(T,s.THUD+.02,1.,7.5,.20)+keys(T,(14.50,0.),(14.64,.35,'hit'),(15.0,.15));d['hands']=d['hands']+A(_h(.004*math.sin(9*T),0,0))*ss(12.9,13.4,T)          # holding his breath: he trembles a little with it
        d['gaze']=keys(T,(13.22,d['gaze']),(13.28,(-.62,.22),'hit'),(13.40,(-.62,.22)),(13.47,d['gaze']),(14.86,d['gaze']),(14.97,(.98,.02),'hit'))
        # he turns to her: past the blade in one go
        x=.012*ss(15.0,15.2,T);yaw=0.;z=0.;y=0.;pitch=0.
        if T>15.10:q={**STARE,'lean':.10,'tilt':-.05};d=keys(T,(15.10,d),(15.20,{**d,'squash':d['squash']-.03}),(15.31,q,'hit'),(15.62,q),(15.672,{**q,'lean':.125},'hit'),(15.775,{**q,'lean':.12}),(15.81,JOLT,'line'),(15.845,add(JOLT,dict(squash=.07,lean=-.04,spike=.1,hands=A(_h(.008,.070,.000)))),'line'));x=keys(T,(15.10,x),(15.31,.036,'hit'));yaw=keys(T,(15.18,0.),(15.31,s.TURN,'hit'))
        x+=.004*ss(15.62,15.672,T)
        if T>15.78:
            X,Z=s.LANDS;q=d;d=keys(T,(15.845,q),(15.875,AIR,'line'),(15.910,OVER,'line'),(15.950,{**SMACK,'squash':.86},'line'),(15.980,SMACK,'line'),(16.060,LEGS),(16.140,{**mix2(LEGS,GLAD,.6),'squash':.86,'smile':.8}),(16.22,GLAD),(16.31,add(GLAD,dict(squash=.03))));u=min(max((T-15.85)/.10,0),1)
            x=float(np.interp(T*30,[473.4,474,475,476,477,478,479,480],[x,x+.004,.052,-.021,-.097,X+.004,X+.001,X]));          # picture by picture: the blade is beside his eyes, then exactly between them, then beside them
            y=s.HIGH*4*u*(1-u)+.018*math.sin(math.pi*min(max((T-16.00)/.11,0),1));z=Z*u;yaw=keys(T,(15.80,s.TURN),(15.95,.46,'line'),(16.31,.42));pitch=keys(T,(15.785,0.),(15.845,-.16,'line'),(15.910,-.42,'line'),(15.950,-.36,'line'),(16.050,-.52,'out'),(16.17,-.24),(16.31,-.20))
        d['pitch']=pitch;d=awake(d,T,.6,(14.06,));return posed(d,on(w,SX+x,SZ+z)+A([0,y,0]),yaw)
    # ---- the little fox
    def cub(s,T):
        """first two ears over his shoulder. then the face comes up and leans out beside his, big with wonder; the paws stay where they are. nose to nose. and she is the first who sits down with fright"""
        w=s.w;m=w.cub8;W=lambda x,y,z:A([SX+x,g+y,SZ+z]);g=w.y(SX+.2,SZ-.15);cur={**FX.SIT,**FX.CURIOUS,'shift':(.040,.050),'pitch':.12,'tail':-.3,'tailside':.1,'tailbend':.0};low={**cur,'front':.42,'hip':.14,'pitch':0.,'shift':(0,0),'ears':.85};wow={**cur,**FX.STARTLED,'ears':.12,'wide':.75,'pupil':.75,'ruffle':.4,'cheeks':.3}
        K=FX.K_;eek={**FX.STARTLED,'ruffle':.35,'pupil':.74,'cheeks':.45,'ears':.16,'gaze':(-.6,.0)};sit={**FX.SIT,**eek,'tailside':.9,'tail':.6}
        up_=K(**{**sit,'hip':.40,'lift':.02,'pitch':-.10,'free':(1,1,.7,.7),'paws':[(-.014,.055,.040),(.014,.055,.040),(-.010,.01,.05),(.010,.01,.05)],'neck':(0,.20),'head':(0,-.06,.05),'ears':.30})          # in the air
        hit=K(**{**sit,'squash':.90,'pitch':-.10,'front':.92,'free':(1,1,1,1),'paws':[(-.026,.050,.045),(.026,.050,.045),(-.038,.020,.088),(.038,.020,.088)],'neck':(0,.20),'head':(0,.02,.06),'ears':.34})          # down on her bottom
        legs=K(**{**sit,'pitch':-.17,'free':(1,1,1,1),'paws':[(-.030,.052,.045),(.030,.052,.045),(-.044,.034,.092),(.044,.034,.092)],'neck':(0,.30),'head':(0,-.02,.09),'tail':.9})          # the hind paws fly up
        sits=K(**{**sit,'pitch':-.08,'front':.95,'free':(1,1,0,0),'paws':[(-.022,.036,.045),(.022,.036,.045),(-.034,0,.092),(.034,0,.092)],'neck':(-.06,.24),'head':(-.08,.0,.10)})
        glad=K(**{**FX.SIT,**FX.CURIOUS,'pitch':-.03,'front':.97,'free':(.6,.6,0,0),'paws':[(-.012,.010,.030),(.012,.010,.030),(-.028,0,.088),(.028,0,.088)],'neck':(-.10,.26),'head':(-.20,.02,.17),'gaze':(-.62,.0),'smile':.5,'tailside':.9,'tail':.6})
        L=keys(T,(14.26,K(**low)),(14.38,K(**{**low,'ears':-.15}),'out'),(14.49,K(**{**low,'ears':-.15})),(14.64,K(**cur)),(15.24,K(**cur)),(15.32,K(**wow),'hit'),(15.72,K(**wow)),(15.775,K(**{**wow,'front':.94,'ears':.45})),(15.84,up_,'line'),(15.865,up_,'line'),(15.905,hit,'line'),(15.925,hit),(15.985,legs),(16.07,sits),(16.13,add(sits,dict(tail=-.06))),(16.235,glad),(16.40,add(glad,dict(tail=-.12))))
        u=min(max((T-15.79)/.10,0),1);at=mix(mix(W(.060,0,-.29),W(.165,0,-.190),ss(14.12,14.34,T)),W(.196,0,-.080),u);at[1]=w.y(at[0],at[2]);sit=A(at);at=at+A([.030*4*u*(1-u),.034*4*u*(1-u)+.012*math.sin(math.pi*min(max((T-15.92)/.10,0),1)),0]);yaw=.10-.28*u;own=ss(15.80,15.895,T)
        H=keys(T,(14.10,W(.040,.070,-.36)),(14.26,W(.095,.100,-.29)),(14.38,W(.122,.158,-.27),'out'),(14.49,W(.124,.156,-.27)),(14.55,W(.190,.185,-.200)),(14.645,W(.250,.208,-.050)),(14.90,W(.246,.204,-.038)),(15.05,W(.240,.200,-.025)),(15.22,W(.240,.200,-.025)),(15.315,W(.268,.206,.0),'hit'),(15.61,W(.273,.205,.0)),(15.672,W(.267,.204,.002),'hit'),(15.77,W(.267,.202,.002)),(15.835,W(.270,.252,-.050),'line'),(15.87,W(.240,.255,-.080),'line'))
        face=keys(T,(14.26,(-.10,.50,0.)),(14.49,(-.10,.20,0.)),(14.64,(-.62,.02,-.03)),(14.76,(-.62,.02,-.03)),(14.98,(-.66,.04,-.20)),(15.22,(-.66,.04,-.20)),(15.315,(-.80,-.05,.0),'hit'),(15.75,(-.80,-.04,.0)),(15.87,(-.50,-.06,.10),'line'),(15.98,(-.42,-.16,.13)),(16.12,(-.52,-.03,.12)),(16.30,(-.66,.02,.17)))
        H=A(H);H[1]+=.0025*settle(T,14.82,1.,5.,.1)+.0025*settle(T,14.97,1.,5.,.1);L['gaze']=keys(T,(14.49,(-.2,.5)),(14.64,(-.75,.05)),(15.31,(-.60,.05)),(15.80,(-.60,.05)))*(1-own)+L['gaze']*own
        L=FX.living(L,T,.5,seed=1.,blink=False);L['open']=L['open']*(1-.93*math.exp(-((T-14.88)/.045)**2)-float(np.interp(T*30,[461,462,463,464,465,466,467],[0,.18,.66,.94,.64,.18,0])))          # the second blink: half shut, shut, half shut
        return puppet(m,at,yaw,L,H,face,s.tell,own)
    tell=None
    # ---- the bird
    def birdie(s,T):
        """three hops: in from the left, beside him, and one ear to the shoulder: what is he doing there? it dips in the limp of the song. at the fright it is off at once, up and away to the left"""
        w=s.w;a,b,c,d=on(w,SX-.86,SZ+.10),on(w,SX-.58,SZ+.12),on(w,*s.BIRD),on(w,SX-1.0,SZ+.12)
        h=Q.hop(T,15.876,c,d,dur=.24,high=.30,yaw=(1.15,-1.0),ready=.04) if T>15.6 else Q.hop(T,13.38,b,c,yaw=(1.57,1.15)) if T>13.30 else Q.hop(T,13.03,a,b,yaw=1.57)
        v=Q.quick(T,(-9e9,A([.0,0.,0.])),(13.850,A([.35,.05,.72])),(14.44,A([.55,-.05,-.40])),(14.70,A([.62,-.18,.05])),(15.02,A([.45,-.12,.40])),(15.35,A([.65,-.10,-.15])),d=.11 if T>14. else .060);j=max(ss(t-.070,t,T)*(1-ss(t+.015,t+.095,T)) for t in(13.97,14.16,14.32));dip=dict(crouch=.72*j,lean=.10*j,flick=.35*j,nod=-.10*j);fr=ss(15.825,15.872,T);k=ss(15.862,15.915,T)
        g=Q.fidget(T,2.,.35,look=.3,home=0.);return w.bird.pose(ground=w.y,**Q.mixed(h,g,dip,dict(turn=v[0],nod=v[1],tilt=v[2],crouch=.26*ss(14.32,14.48,T)*(1-fr),lean=.10*ss(14.50,14.66,T)*(1-fr),stretch=.9*fr*(1-k),thin=.7*fr*(1-k),wings=.25*fr+.65*k,flap=.5*k*math.sin(2*math.pi*9*(T-15.93)),fan=.6*k,wide=.6*ss(14.6,14.7,T))))
    def corners(s,T):
        """the moss and the red cap feel the thud too"""
        w=s.w;r=settle(T,s.THUD+.01,1.,5.5,.13);return [w.things.cushion(on(w,*PERCH,-.006),.4,size=.80,squash=1-.07*r),w.things.cap(on(w,*TOAD,.03),R=rot(.3,.045*r,.03*r),size=1.)]
    def nearer(s,b,far):
        """the upper half of the blade stands so much nearer to the lens, on the same lines of sight: in the picture nothing changes, but its shadow no longer runs over the little fox's face"""
        v,f=b;v=v.copy();q=homeeye(s.w)-v[:,:3];q/=np.linalg.norm(q,axis=1,keepdims=True);v[:,:3]+=(q*(far*ss_(.06,.33,v[:,1]-s.w.y(SX,SZ)))[:,None]).astype(np.float32);return v,f
    def deeper(s,b,k):
        """so much deeper in colour: what stands in the extra light on his face must not get pale from it"""
        v,f=b;v=v.copy();v[:,6:9]*=1-k;return v,f
    def draw(s,T):
        w=s.w;P=s.him(T);t=s.THUD;nudge=[(12.18,(1.,0),.30),(12.95,(1.,0),.24),(t-.02,(-1.,.3),.55),(13.29,(1.,0),.22),(15.95,(1.,.2),.7)];li=ss(15.10,15.32,T);moss,cap=s.corners(T);th=[s.deeper(s.nearer(theblade(w,T,of=s.sway,wind=s.wind,nudge=nudge),.115*ss(13.95,14.45,T)),.18*li),moss,s.deeper(cap,.14*li)]
        if T>12.95:th.append(s.birdie(T))
        far=[s.mother(T),s.sway.mesh(T,wind=s.wind,shakes=[shake(SX+.05,SZ-.95,1.0,.40,t,ticks=(0,.10)),shake(SX+.30,SZ-.35,.30,.4,14.30,ticks=(0,.15)),shake(SX+.45,SZ-.25,.30,.7,15.86,ticks=(0,.12)),shake(SX-.12,SZ-.10,.24,.8,15.95,ticks=(0,.12))])]
        if T>14.10:th.append(s.cub(T))
        tap=lambda t:.85*ss(t-.13,t-.045,T)*(1-ss(t-.035,t+.005,T));claws=[0,tap(14.82)+tap(14.97),0,0,0,0]          # one single claw taps on the ground
        x,h,z,k=s.FRONT;q=ss(15.86,15.97,T);warm=(on(w,SX+x-.30*q,SZ+z,h),.12,A([1.,.90,.76])*(k*li),0.)          # he turns away from the sun: a soft light from in front on the right, so that his mouth can still be read
        old=w.him;w.him=Slim(old,s.slim,1+li*mix(.95,.55,ss(15.86,15.97,T)));pupils(1-.36*ss(15.625,15.67,T)-.16*ss(15.785,15.82,T)+.60*ss(16.10,16.24,T))
        try:s.show(T,P,things=th,far=far,claws=claws,loose=[puff(w,T,15.94,on(w,SX+s.LANDS[0],SZ+s.LANDS[1]),44,3),puff(w,T,15.86,on(w,SX+.195,SZ-.08),26,4,size=.026)],key=.8,more=[warm],long=s.long)
        finally:w.him=old;pupils(1)
        return home(w,T)
ALL=[Slide,Blade]
BLOW=[(13.17,.012,2.5),(15.94,.022,4.)]
SOFT=[(9.85,9.87,.10),(9.92,10.29,.10),(10.36,10.45,.10),(15.86,15.94,.10)]          # not where his eyes jump further than they are wide (9.90, 10.30, 10.33): there one would see a second pair
