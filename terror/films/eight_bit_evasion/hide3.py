"""9.68 to 16.31, wood C, golden afternoon: down the soft red hill to the snail (slide), and THE picture of the film, behind the one blade of grass (blade)."""
from clearing import *
from clearing import _h
def dent(v,c,n,r,deep):
    """the fur gives way like a cushion: round the place c it goes in along n (which way is out), deep metres, r wide, and swells up a little round it. changes v"""
    if abs(deep)<.001:return
    i=np.nonzero(np.abs(v[:,:3]-c.astype(np.float32)).max(1)<r*2.6)[0]
    if not len(i):return
    d=v[i,:3].astype(float)-c;h=d@n;q=((d-h[:,None]*n)**2).sum(1)/r**2;v[i,:3]-=(n*(deep*(1.12*np.exp(-q)-.12*np.exp(-q*.36))*np.exp(-(h/(2.2*r))**2))[:,None]).astype(np.float32)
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
# ---------------------------------------------------------------- down the red hill
STEP=(9.68,9.84,9.99,10.17,10.33)
RIDE=P_(squash=.90,lift=-.030,feet=_h(.105,-.005,.115),hands=_h(.168,.135,.035),lean=-.05,spike=.95,smile=.7,open=.95)          # sitting, feet first, hands off the ground
SEATED=P_(squash=.90,lift=-.026,feet=_h(.080,.010,.120),hands=_h(.115,.050,.105),lean=.02,spike=.75,smile=.5,open=.92)
NOSE=add(SEATED,dict(lean=.22,squash=.06,spike=.25));SUNK={**SEATED,'lean':-.24,'squash':.86,'feet':A(_h(.098,.008,.125)),'spike':.6,'smile':-.2}
CLOSER={**SEATED,'lean':.24,'tilt':-.16,'smile':-.1,'open':.86,'squash':.95,'hands':A(_h(.098,.040,.120))}
AHA={**SEATED,'lean':-.08,'squash':1.14,'open':1.,'spike':1.40,'smile':1.,'tilt':.04,'hands':A(_h(.165,.140,.060))}
BUN=P_(squash=.80,lift=-.045,feet=_h(.04,.03,.04),hands=_h(.055,.015,.035),lean=.22,spike=1.15,open=1.,smile=.8)          # a ball, like the shell beside him
class Slide(Clearing):
    "he slides down the soft red hill to the snail, sees it hide, and copies it: so THAT is how you say hello here"
    name,a,b='slide',9.68,11.97
    WAY=[(.30,0.),(.34,.10),(.385,.25),(.44,.43)];FOOT=(.50,2.05)          # x, and how far below the top of the hill he comes down each time
    SN=(.525,2.365);YAW=2.95;BACK=.22;SLOPE=.75
    def slope(s,T,**k):
        """the red hill for this shot: a step further back, and its steep side drawn out into a slope one can slide down (the skin under the hairs darker, as deep in the fur)"""
        w=s.w;v,f=hill(w,T,at=(DEN[0],DEN[1]-s.BACK),**k);v=v.copy();v[w.mum.runs[0][1],6:9]*=.3;v[:,2]+=s.SLOPE*np.maximum(s.crest-v[:,1],0);q=v[:,3:6];q[:,1]+=s.SLOPE*q[:,2];q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9;return v,f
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
    def seat(s,T):
        """where he sits: from step to step, more sliding than falling. and how hard the last one still squashes him"""
        i=int(np.clip(sum(t<=T for t in STEP)-1,0,3));u=float(np.clip((T-STEP[i])/(STEP[i+1]-STEP[i]),0,1));a,b=s.P5[i],s.P5[i+1];q=mix(a,b,u);q[1]=a[1]+(b[1]-a[1])*u**1.35+.062*u*(1-u);return q,max(fall(T,t,.075) for t in STEP)
    def him(s,T):
        w=s.w;at,hit=s.seat(T);d=keys(T,(9.68,{**RIDE,'smile':-.6,'open':1.}),(9.84,{**RIDE,'smile':-.4,'open':1.}),(9.99,RIDE),(10.20,RIDE),(10.27,{**mix2(RIDE,NOSE,.45),'hands':A(_h(.185,.080,.030))},'line'),(10.33,NOSE,'line'),(10.55,add(NOSE,dict(lean=.03))),(10.67,SUNK,'hit'),(10.90,add(SUNK,dict(lean=.06))),(11.10,CLOSER),(11.24,add(CLOSER,dict(lean=.03,tilt=-.03))),(11.33,AHA,'hit'),(11.55,add(AHA,dict(squash=.02))))
        if T<10.45:d=add(d,dict(squash=-.13*hit,lean=.05*hit,hands=A(_h(.0,.035,0.))*(1-2*hit)*ss(10.40,10.25,T)))          # every step: a soft plump, the arms bounce
        d['pitch']=keys(T,(9.68,-.16),(9.99,-.34),(10.17,-.30),(10.33,0.,'hit'),(10.55,0.),(10.67,-.16,'hit'),(10.95,-.14),(11.10,0.))
        for n,t in(('hands',11.67),('feet',11.72),('squash',11.77),('lean',11.83),('lift',11.77),('tilt',11.83),('smile',11.83),('spike',11.77)):          # zip: claws, arms, tummy, head
            if T>t-.16:d[n]=keys(T,(t-.16,d[n]),(t-.07,d[n]+(A(_h(.02,.02,.0)) if n=='hands' else .03 if n=='squash' else 0)),(t,BUN[n],'hit'))
        d=awake(d,T,.6,(11.02,));at=at-A([0,.014,.068])*keys(T,(10.55,0.),(10.67,1.,'hit'),(10.95,.9),(11.10,.25),(11.33,.4));yaw=keys(T,(9.68,-.42),(10.17,-.30),(10.33,-.10));return posed(d,at,yaw,look=s.eyeto(T),much=.85)
    def eyeto(s,T):
        a=on(s.w,*s.SN,.115);sh=on(s.w,s.SN[0]+.02,s.SN[1]+.03,.06);lens=A([-.05,0,2.62])+A([0,.60,0])
        return keys(T,(9.68,a),(10.70,a),(10.98,a-A([0,.02,0])),(11.08,sh),(11.30,sh),(11.45,mix(sh,lens,.35)),(11.83,mix(a,lens,.5)))
    def snail(s,T,P):
        k=ss(10.90,11.02,T);q=Q.mixed(Q.sfidget(T,2.,.6*(1-ss(10.5,10.65,T))),Q.sduck(T,10.67,late=.30,which=0),dict(lag=.60*k,tilt=-.52*k));m=(P.out(P.body(EYE[0]))+P.out(P.body(EYE[1])))/2;return s.w.snail.pose(on(s.w,*s.SN,.065),s.YAW,size=2.4,**{'hand':1,**q,'look':m,'much':.8})
    def draw(s,T):
        w=s.w;P=s.him(T);v,f=s.thicker(*s.slope(T))
        out=A([-.10,.62,.78]);out/=np.linalg.norm(out)
        for i,t in enumerate(STEP):          # every place he has sat on goes in under him and comes up again behind him, with a little swing
            if T>t-.03:u=1-ss(STEP[min(i+1,4)]-.02,STEP[min(i+1,4)]+.24,T) if i<4 else 1.;n=A([0,1.,.1]) if i==0 else out if i<4 else A([0,.25,.97]);dent(v,s.P5[i]+n*.02+(A([0,.10,-.09]) if i==4 else 0),n/np.linalg.norm(n),.085,.060*ss(t-.04,t+.03,T)*(u-.22*(1-u)*settle(T,STEP[min(i+1,4)]+.16,1.,3.4,.2)*(i<4))*(1. if i<4 else .5+.5*ss(10.55,10.67,T)))
        k=ss(9.58,10.49,T);look_=mix(s.P5[0],s.P5[4],ss(9.62,10.49,T))
        s.show(T,P,things=[s.snail(T,P),w.things.cushion(on(w,*s.SN,-.01),.4,size=.95)],far=[(v,f),s.sway.mesh(T,wind=.4)],gaps=[((SX-.05,SZ+.1),0,1.05),((.36,1.95),.35,.75)])
        return cam(mix(A([-.20,.80,2.72]),on(w,-.05,2.66,.125),k),look_+mix(A([.0,.13,0]),A([-.01,.138,.10]),k),42,T,hand=.25,near=.05,lens=.0025)
# ---------------------------------------------------------------- behind the blade
PROUD=P_(squash=.97,hands=_h(.150,.070,.065),feet=_h(.076,0,.045),spike=.85,smile=.3,gaze=(0,.12),lean=-.02)       # before the zip: proud, and as wide as he is
THIN={**HIDE,'squash':1.10,'smile':.5}
FLOP=P_(squash=.98,hands=_h(.170,.235,.040),feet=_h(.128,-.005,.080),spike=1.4,smile=-1.,open=1.)                   # over he goes, arms and legs in the air
class Blade(Clearing):
    "he hides behind one thin blade of grass; behind him everybody comes out to look: the hill, the bird, the little fox"
    name,a,b='blade',11.97,16.31
    BIRD=(SX-.335,SZ+.10);TURN=.84          # TURN: how far he turns round to her
    ZIP=(12.66,12.71,12.76,12.82)          # four quick taps: claws, arms, tummy, chin
    def setup(s):s.wind=dict(strength=.4,gusts=[(12.80,.7)])
    # ---- the hill that is a face
    def mother(s,T):
        """her face is already on its way when the shot begins; her chin comes down on her own back at 12.66, everything soft on her sinks after it, and she sighs"""
        w=s.w;u=min(max((T-11.97)/(12.66-11.97),0.),1.);L=dict(hillk(w,T,.30+.70*u**1.45));a=max(T-12.66,0.);sink=ss(12.61,12.70,T)*math.exp(-a/.16)*math.cos(2*math.pi*2.4*a)
        sigh=ss(12.64,12.74,T)*(1-ss(12.78,13.5,T));L['breath']=L['breath']*(1-sigh)+.95*sigh*(1-ss(12.72,13.3,T));L['squash']=L.get('squash',1.)*(1-.018*sink);L['neck']=A(L['neck'])+A([0,.05*sink]);L['eartip']=A([1,1])*(.45*sink+.25*(1-u)*ss(.1,.6,u))
        L['earturn']=A([.0,.55*(settle(T,16.02,1.,5.,.12)+.7*settle(T,13.50,1.,4.,.12))]);return w.mum.pose(on(w,*DEN),DENYAW,**L)          # one ear flicks: a fly? no, two tumbling children
    # ---- himself
    def him(s,T):
        w=s.w;d=dict(PROUD);d=add(d,dict(squash=.05*ss(12.30,12.60,T),hands=A(_h(.012,.012,0.))*ss(12.40,12.62,T)))          # he takes a deep breath
        for n,t in zip(('spike','hands','squash','lean'),s.ZIP):
            for m in dict(squash=('squash','feet'),lean=('lean','smile')).get(n,(n,)):d[m]=keys(T,(t-.075,d[m]),(t,THIN[m],'hit'))
        d=add(d,dict(squash=.035*settle(T,12.83,1.,4.,.12)))
        d['smile']=keys(T,(12.82,d['smile']),(13.0,.5),(13.6,1.),(15.05,1.),(15.31,.2),(15.80,-.2)) if T>12.82 else d['smile']
        d['spike']=d['spike']+keys(T,(14.50,0.),(14.64,.35,'hit'),(15.0,.15),(15.31,.55,'hit'),(15.80,.80));d['hands']=d['hands']+A(_h(.004*math.sin(9*T),0,0))*ss(12.9,13.4,T)          # holding his breath: he trembles a little with it
        d['gaze']=keys(T,(14.86,d['gaze']),(14.97,(.98,.02),'hit'),(15.18,(.98,.02)),(15.31,(.62,.0),'hit'))
        yaw=keys(T,(15.10,0.),(15.17,-.05),(15.31,s.TURN,'hit'));d['lean']=d['lean']+keys(T,(15.17,0.),(15.31,.10,'hit'),(15.70,.12),(15.83,-.08));d['squash']=d['squash']+keys(T,(15.72,0.),(15.83,.07),(15.94,-.10,'hit'),(16.06,0.))
        k=ss(15.80,15.92,T)
        if k>0:d=mix2(d,FLOP,k);d['hands']=d['hands']+A(_h(.075,-.02,-.03))*math.sin(math.pi*k)          # (the arms go up round the outside, not past his face)
        yaw=yaw-.45*ss(15.84,16.02,T);d['pitch']=keys(T,(15.80,0.),(15.95,-1.0,'hit'),(16.09,-1.38,'out'),(16.31,-.92));d['lift']=d['lift']+keys(T,(15.80,0.),(15.95,-.060,'hit'),(16.09,-.035),(16.31,-.060))
        d=awake(d,T,.6*(1-ss(15.6,15.8,T))+.1,(13.02,15.47));f=A([math.sin(yaw),0,math.cos(yaw)]);at=on(w,SX,SZ)-f*keys(T,(15.80,0.),(15.95,.135,'hit'),(16.31,.25,'out'));return posed(d,at,yaw)
    # ---- the little fox
    def cubk(s,T):
        """her knobs and her place: she comes up from behind him over his shoulder, looks at him from very near, and falls over backwards with him. we say where the tip of her nose is, the rest of her follows"""
        w=s.w;up=keys(T,(14.22,0.),(14.64,1.));he=on(w,SX+.05,SZ+.03,.195);yaw=keys(T,(14.22,-.05),(14.64,-.45),(15.05,-.50),(15.31,-.86,'hit'))
        d=FX.K_(**{**FX.SIT,'front':.30+.73*up,'hip':.16,'neck':(0,.10+.20*up),'tail':-.6+.7*up,'tailbend':.8*up,'tailside':0.,'brow':keys(T,(15.10,.45),(15.31,1.1,'hit')),'smile':keys(T,(15.10,.22),(15.31,0.,'hit'))});d['look']=he;d['much']=keys(T,(14.40,.3),(14.64,.55),(15.05,.55),(15.31,.72,'hit'))
        d['ears']=A([1.,1.])*keys(T,(14.22,.9),(14.50,.5),(14.66,-.08),(15.45,.0),(15.80,.55));d['earturn']=A([1.,1.])*keys(T,(14.64,0.),(15.0,.25));d['head']=A([0,0,keys(T,(14.74,0.),(15.02,.24),(15.20,.24),(15.31,0.,'hit'))])
        k=ss(15.80,15.92,T);nose=keys(T,(14.22,(SX-.02,SZ-.13)),(14.45,(SX+.10,SZ-.13)),(14.64,(SX+.165,SZ-.085)),(15.05,(SX+.160,SZ-.075)),(15.31,(SX+.140,SZ+.010),'hit'),(15.50,(SX+.140,SZ+.010)),(15.72,(SX+.130,SZ+.013)));at=on(w,nose[0]+.05,nose[1]-.10);dd={**d,'whiskers':1.}
        for _ in range(3):n=w.cub8.nose(at,yaw,**dd);at=on(w,at[0]+nose[0]-n[0],at[2]+nose[1]-n[2])
        if k>0:f=A([math.sin(yaw),0,math.cos(yaw)]);d['pitch']=keys(T,(15.80,0.),(15.95,-.74,'hit'),(16.09,-.93,'out'),(16.31,-.76));d['free']=A([k]*4);d['paws']=A(d['paws'])*(1-k)+k*A([(-.075,-.005,-.010),(.075,-.005,-.010),(-.040,.030,.050),(.040,.030,.050)]);d['much']=.72*(1-k);d['lift']=keys(T,(15.80,0.),(15.95,-.01,'hit'),(16.31,.0));at=at-f*keys(T,(15.80,0.),(15.95,.02,'hit'),(16.31,.03,'out'))
        d=FX.living(d,T,.6,seed=1.,blink=False);d['open']=d['open']*(1-.95*max(math.exp(-((T-t)/.05)**2) for t in(14.88,15.65)));return dict(at=at,yaw=yaw,**d)
    def cub(s,T):
        k=s.cubk(T);v,f=s.w.cub8.pose(seen=homeeye(s.w),**k);e=keys(T,(15.82,0.),(15.96,.32,'hit'),(16.10,.58,'out'),(16.31,.36))
        if e>0:          # her knobs only bend her so far: the rest of the tumble tips all of her over, about the place she sits on
            v=v.copy();g=A([math.sin(k['yaw']),0,math.cos(k['yaw'])]);c,s_=math.cos(e),math.sin(e);o=k['at']-g*.06;R=np.eye(3)+(c-1)*(np.outer(g,g)+np.outer([0,1.,0],[0,1.,0]))+s_*(np.outer([0,1.,0],g)-np.outer(g,[0,1.,0]));v[:,:3]=(v[:,:3]-o)@R.T+o;v[:,3:6]=v[:,3:6]@R.T.astype(np.float32)
        return v,f
    # ---- the bird
    def birdie(s,T):
        """three hops: in from the left, beside him, and one ear to the shoulder: what is he doing there? at the tumble it is off again"""
        w=s.w;a,b,c,d=on(w,SX-.86,SZ+.10),on(w,SX-.54,SZ+.12),on(w,*s.BIRD),on(w,SX-.64,SZ+.14)
        h=Q.hop(T,15.80,c,d,dur=.34,high=.09,yaw=(1.15,.4)) if T>15.4 else Q.hop(T,13.38,b,c,yaw=(1.57,1.15)) if T>13.30 else Q.hop(T,13.03,a,b,yaw=1.57)
        v=Q.quick(T,(-9e9,A([.0,0.,0.])),(13.94,A([.35,.05,.55])),(14.29,A([.55,-.05,-.50])),(14.66,A([.60,-.18,.05])),(15.00,A([.45,-.12,.40])),(15.33,A([.65,-.10,-.15])),d=.11)
        g=Q.fidget(T,2.,.35,look=.3,home=0.);k=ss(15.78,15.90,T);return w.bird.pose(ground=w.y,**Q.mixed(h,g,dict(turn=v[0],nod=v[1],tilt=v[2],stretch=.5*ss(14.55,14.66,T)*(1-k),wings=.9*k,flap=.5*k*math.sin(2*math.pi*9*(T-15.80)),fan=.6*k,wide=.6*ss(14.6,14.7,T))))
    def draw(s,T):
        w=s.w;P=s.him(T);nudge=[(12.67,(1.,0),.35),(15.95,(-1.,.2),1.3)];th=[theblade(w,T,of=s.sway,wind=s.wind,nudge=nudge),*props(w)]
        if T>12.95:th.append(s.birdie(T))
        far=[s.mother(T),s.sway.mesh(T,wind=s.wind,shakes=[shake(SX+.30,SZ-.35,.30,.5,14.27),shake(SX+.45,SZ-.25,.30,.9,15.93,ticks=(0,.12))])]
        if T>14.24:th.append(s.cub(T))
        warm=(on(w,SX+.42,SZ+.70,.42),.12,A([1.,.93,.80])*(.15*ss(15.1,15.33,T)),0.);g=w.y(SX,SZ);dust=[crumbs(T,15.95,on(w,SX-.14,SZ-.06),30,.0042,.5,1.0,.10,.8,seed=3,col=(.50,.27,.10),ground=g,square=False),crumbs(T,15.95,on(w,SX+.38,SZ-.16),30,.0042,.5,1.0,.10,.8,seed=4,col=(.50,.27,.10),ground=g,square=False)]
        s.show(T,P,things=th,far=far,loose=dust,key=.6,more=[warm]);return home(w,T)
ALL=[Slide,Blade]
BLOW=[(12.66,.010,2.),(15.94,.022,4.)]
