"""act 7 of "You Can't See Me": the best hiding place in the world is the top of the red hill, and the hill has ears. climb 103.95, ears 106.30. wood C, first light"""
from clearing import *
from kit8 import _h
from lights import sun
SUN=dict(climb=(71,6),ears=(70,14))          # the sun stands a little further to the right than in the light 'first': then the gold passes over the red hill and does not land on the ant hill behind it
def dawn(w,c,r,at,wide=4.2,**mist):
    """blue everywhere, and one patch of first gold, r wide, on the place c. gives the shade for far=[...] and the gap for gaps="""
    w.mood('morning',**{**w.q['sky'],'sun':sun(*SUN[at]),**mist});c=A(c,float);return roof(w,c,r,wob=.10,wide=wide),[((c[0],c[2]),c[1]-w.y(c[0],c[2]),r*1.3,.0,.4)]
def furtop(v,x,z,r=.03):
    """how high the fur stands at (x,z)"""
    k=(np.abs(v[:,0]-x)<r)&(np.abs(v[:,2]-z)<r);return float(np.percentile(v[k,1],94))-.010
def press(v,L):
    """the fur gives way like a cushion under him. L: (x, z, how wide, how deep). changes v"""
    for x,z,r,d in L:
        if d<1e-4:continue
        k=np.flatnonzero((np.abs(v[:,0]-x)<r*2.4)&(np.abs(v[:,2]-z)<r*2.4)&(v[:,1]>.55));q=((v[k,0]-x)**2+(v[k,2]-z)**2)/r**2;v[k,1]-=(d*np.exp(-q)).astype(np.float32)
STEP=[103.942,104.292,104.642,104.942,105.302,105.652,105.942]          # the steps of the song in this shot
class climb(Clearing):
    "first light on the very top of the red hill. he tiptoes up and lies down in the sun, a black ball to be seen from everywhere"
    name,a,b,light,ex='climb',103.95,106.30,'first',1.05
    WAY=[(-.73,1.44),(-.52,1.40),(-.29,1.39),(-.04,1.49),(.16,1.55),(.33,1.57),(.40,1.57)]          # along her tail, up her side, the top
    CUB=(.97,1.95)
    def setup(s):
        w=s.w;s.at=on(w,*DEN);H=[]
        for b in(0.,1.):          # how high every footstep lies, breathed out and breathed in
            v,_=hill(w,104.,breath=b);H.append([furtop(v,*p) for p in s.WAY])
        s.H=A(H);s.cub=on(w,*s.CUB);s.top=A([.42,s.H[0][-1],1.665])
    def breath(s,T):return .55*ss(102.6,103.9,T)*(1-ss(104.05,104.9,T))+1.0*ss(105.25,106.35,T)          # she breathes out, holds, and fills up under him
    def spot(s,i,T):h=s.H[0][i]+(s.H[1][i]-s.H[0][i])*s.breath(T);return A([s.WAY[i][0],h,s.WAY[i][1]])
    def sink(s,T):          # how deep he stands in the fur at every place: (x,z,r,d)
        o=[]
        for i in range(1,6):
            if STEP[i]-.05<T<STEP[i]+.9:o.append((*s.WAY[i],.075,.026*fall(T,STEP[i],.16)))
        t=STEP[6];o.append((*s.WAY[6],.125,.030*ss(t-.03,t+.05,T)+settle(T,t+.05,.012,3.6,.14)*(T>t)));return o
    def him(s,T):
        i=min(max(sum(t<=T for t in STEP)-1,0),6);j=min(i+1,6);a,b=s.spot(i,T),s.spot(j,T);t0,t1=STEP[i],STEP[j] if j>i else STEP[i]+1
        hop=(.055,.05,.045,.040,.030,.055,0.)[i];wait=(.62,.22,.22,.22,.22,.20,0)[i]          # he stands on his toes for a moment, then up and over
        u=min(max((T-t0)/(t1-t0)-wait,0.)/(1-wait),1.)**1.3 if j>i else 0.;q=mix(a,b,u);q[1]=a[1]+(b[1]-a[1])*(1-(1-u)**1.6)+4*hop*u*(1-u)
        for x,z,r,d in s.sink(T):q[1]-=d*math.exp(-((q[0]-x)**2+(q[2]-z)**2)/r**2)
        return q,i,u
    def draw(s,T):
        w=s.w;br=s.breath(T);v,f=hill(w,T,breath=br);press(v,s.sink(T));at,i,u=s.him(T);t=STEP;c=s.top+A([0,.06,0])
        toe=lambda k:{**TIPTOE,'yaw':1.0-.08*k,'hands':A(_h(.150,.135,.040))+A([[0,.035*(-1)**k,.02*(-1)**k],[0,-.035*(-1)**k,-.02*(-1)**k]]),'tilt':.07*(-1)**k,'lean':.06,'smile':1.,'spike':1.}
        see={**STAND,'yaw':1.05,'lean':-.16,'spike':1.05,'hands':A(_h(.120,.075,.080)),'smile':1.}
        down={**BALL,'yaw':.10,'squash':.66,'lean':.02,'spike':.75,'hands':A(_h(.150,.030,.060)),'feet':A(_h(.105,.010,.080)),'smile':1.,'open':1.,'lift':-.02}
        tuck={**down,'squash':.74,'hands':A(_h(.085,.018,.040)),'feet':A(_h(.055,.012,.050)),'spike':.55,'open':.72,'gaze':A([.10,.40]),'lift':-.035}
        d=keys(T,(103.95,see),(104.10,{**see,'lean':-.20,'squash':1.05}),(104.17,{**CROUCH,'yaw':1.0,'squash':.86,'hands':A(_h(.150,.045,.01)),'smile':1.}),(104.292,toe(1),'out'),*[(t[k],toe(k)) for k in range(2,6)],(105.80,{**UP,'yaw':.45,'hands':A(_h(.165,.215,.030)),'smile':1.}),(105.942,down,'hit'),(106.03,down),(106.17,tuck),(106.30,{**tuck,'squash':.76}))
        d['squash']*=1-.17*sum(fall(T,k,.07) for k in t[1:6]);d=alive(d,T,.6,6.);face=on(w,.55,3.6,.95)
        P=posed(d,at,look=s.top+A([.05,.16,.55]) if T<105.72 else None);s.feet(T,P,i,u)
        fl=1.*ss(104.75,106.15,T);ck={**FX.SIT,'neck':(0,.30-.18*fl),'head':(0,0,.05*math.sin(T*1.7)),'ears':(max(fl,.0),max(fl*.96,.0)),'open':1.,'look':P.out(P.body((0,.15,0))),'much':.72,'front':1.03-.16*fl,'tailbend':1.7}
        C=s.eye(T);cu=w.cub8.pose(s.cub,-1.15,seen=C[:3],**FX.living(ck,T,seed=3));roof_,g=dawn(w,c,.235,'climb',sig=.062,fogh=.20,fogc=(.22,.25,.44))
        s.show(T,P,far=[(v,f),cu,roof_,s.sway.mesh(T,wind=.2)],gaps=g,key=keys(T,(103.95,1.4),(104.40,1.5),(104.75,2.0),(105.05,.35)),eyes=.012,glow=.14,more=[(s.cub+A([-.30,.70,.75]),.16,A([.65,.85,1.25])*.65,0.),(s.cub+A([.45,.75,-.45]),.12,A([.7,.9,1.3])*.60,0.),(at+A([-.22,.42,-.20]),.08,A([.75,.95,1.4])*.10*(1-ss(104.85,105.05,T)),0.)])
        return C
    def eye(s,T):g0=s.w.y(SX,3.);return cam([-.07,g0+.20,4.18],[.17,g0+.38,1.30],46,T,hand=0,lens=.0028,focus=2.85)
    def feet(s,T,P,i,u):
        """every foot stays where it has landed until he pushes off, then swings to the place after the next"""
        if i>=6:return
        o=[]
        for k in(0,1):          # k 1 lands first, at 104.30, then in turns
            L=[n for n in range(1,6) if n%2==k];n=max([m for m in L if STEP[m]<=T],default=0);q0=s.spot(n,T);nx=min([m for m in L if m>n],default=6);q1=s.spot(nx,T);t0=STEP[n]+(.11 if n else (.25,.20)[k]);t1=STEP[nx]
            e=ss(t0,t1,T);q=mix(q0,q1,e);q[1]+=.05*math.sin(math.pi*e);sd=(-1,1)[k];r=A([math.cos(P.yaw),0,-math.sin(P.yaw)]);x=(q+r*sd*.048-P.at)@P.R/P.size**2
            x[0]=np.clip(x[0],-.12,.12);x[2]=np.clip(x[2],-.080,.12);x[1]=np.clip(x[1],-.038,.09);o.append(x)
        k=ss(105.70,105.92,T);P.feet=[mix(a,b,k) for a,b in zip(o,P.feet)]
SHOVES=[(107.45,.13),(107.64,.17),(107.80,.22)]
class ears(Clearing):
    "he lies on the top, very pleased. an ear rises on this side, an ear rises on that side, and then the hill gets up"
    name,a,b,light,ex='ears',106.30,107.95,'first',.92
    AT,BIGGER=(.45,1.52),4.4          # as big as she stands in the next shot, a little bigger than the hill was: each ear is taller than he is
    LOW=dict(hip=.45,front=.45,crouch=.3,neck=(0,.55),head=(0,.12,0),open=0.,tail=-.6)
    def rise(s,T,a=-.07,b=.10,over=.12):return sum(h*(ss(t+a,t+b,T)*(1+over)-over*ss(t+b,t+b+.10,T)) for t,h in SHOVES)
    def draw(s,T):
        w=s.w;w.mum.size=s.BIGGER;flat=1.25
        e1=keys(T,(106.22,flat),(106.44,-.10),(106.58,.05),(106.72,0.));e2=keys(T,(106.54,flat),(106.77,-.10),(106.90,.05),(107.04,0.));j=[fall(T,t,.10) for t,_ in SHOVES]
        tip=lambda t:-.5*math.sin(math.pi*min(max((T-t)/.30,0),1))
        k=FX.K_(**{**s.LOW,'ears':(e1,e2),'eartip':(tip(106.26),tip(106.58)),'earturn':(-.10,-.10),'head':(0,.12-.07*sum(j),.05*(j[0]-j[1]+j[2])),'breath':.9})
        at=on(w,*s.AT)+A([0,s.rise(T),0]);m=w.mum.pose(at,0.,**k);pl,R=w.mum.crown(at,0.,fore=.45,**k)
        snug={**BALL,'yaw':.06,'squash':.86,'lean':0.,'spike':.55,'hands':A(_h(.115,.010,.020)),'feet':A(_h(.060,.0,.050)),'open':.54,'smile':1.,'gaze':A([.10,.35])}
        huh={**snug,'open':1.,'spike':.8,'smile':.7};one={**huh,'yaw':-.55,'gaze':A([-.75,.45]),'tilt':.06,'smile':.35};two={**huh,'yaw':.62,'gaze':A([.75,.45]),'tilt':-.06,'smile':.1};oh={**huh,'yaw':.05,'gaze':A([.10,.30]),'smile':-.4,'spike':1.05,'squash':.90}
        d=keys(T,(106.30,snug),(106.50,snug),(106.66,huh),(106.80,{**huh,'gaze':A([-.7,.35])}),(106.97,one),(107.08,one),(107.27,two),(107.34,two),(107.42,oh),(107.52,{**oh,'gaze':A([.12,-.45]),'hands':A(_h(.130,.040,.030))}),(107.62,{**oh,'gaze':A([.12,-.35]),'hands':A(_h(.140,.050,.030))}),(107.72,{**oh,'gaze':A([.10,.30]),'hands':A(_h(.175,.095,.020)),'spike':1.2}),(107.95,{**oh,'gaze':A([.10,.45]),'hands':A(_h(.190,.125,.010)),'spike':1.3}))
        d['squash']*=1-.16*sum(j)+.022*math.sin(2*math.pi*1.4*(T-106.3))*(1-ss(106.55,106.7,T));d['tilt']+=.05*fall(T,106.37,.16)-.05*fall(T,106.68,.16)          # a small wriggle of comfort, and each ear nudges him as it comes up
        P=FX.ride(posed(alive(d,T,.5,4.),A([0,0,0])),(pl+R[:,1]*.03,R));c=pl+A([0,.05,0]);roof_,g=dawn(w,c,.45,'ears',sig=.08,fogc=(.30,.32,.52))
        s.show(T,P,far=[m,roof_],gaps=g,key=.45,eyes=.012,glow=.16);w.mum.size=BIG
        up=sum(h*ss(t-.05,t+.24,T) for t,h in SHOVES);o=s.base();return cam(o+A([.10,.17+up,1.55]),o+A([0,.255+up,0]),35,T,hand=.4,lens=.0022)
    def base(s):
        if not hasattr(s,'b0'):w=s.w;z=w.mum.size;w.mum.size=s.BIGGER;s.b0=w.mum.crown(on(w,*s.AT),0.,fore=.45,**FX.K_(**s.LOW))[0];w.mum.size=z
        return s.b0
ALL=[climb,ears]
BLOW=[(105.942,.012,2),(107.45,.010,3),(107.64,.014,3),(107.80,.018,4)]
