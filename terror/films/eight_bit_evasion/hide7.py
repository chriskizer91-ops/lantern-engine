"""act 7 of "You Can't See Me": the best hiding place in the world is the top of the red hill, and the hill has ears. climb 103.95, ears 106.30. wood C, first light"""
from clearing import *
from kit8 import _h
from lights import sun
SUN=dict(climb=(71,6),ears=(70,14))          # the sun stands a little further to the right than in the light 'first': then the gold passes over the red hill and does not land on the ant hill behind it
def dawn(w,c,r,at,wide=4.2,**mist):
    """blue everywhere, and one patch of first gold, r wide, on the place c. gives the shade for far=[...] and the gap for gaps="""
    w.mood('morning',**{**w.q['sky'],'sun':sun(*SUN[at]),**mist});c=A(c,float);return roof(w,c,r,wob=.10,wide=wide),[((c[0],c[2]),c[1]-w.y(c[0],c[2]),r*1.3,.0,.4)]
def canopy(w,c,r,wide=4.2,far=7.,edge=.16,seed=4):
    """like roof(), but the rim of the gap is made of single leaves: the gold frays out over about `edge` metres and falls in flecks, no hard line"""
    d=A(list(w.S.sun));o=A(c,float)+d*far;u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);v=np.cross(u,d);n=144;R=np.r_[np.linspace(r-edge*.5,r+edge,13),wide];q=np.random.default_rng(seed);an=np.linspace(0,2*np.pi,n+1);V=[];F=[];k=0
    g=cv2.GaussianBlur(np.tile(q.random((13,n)),(1,3)).astype(np.float32),(0,0),1.1)[:,n:2*n];g=np.argsort(np.argsort(g.ravel())).reshape(g.shape)/g.size          # leaves two or three little squares big
    X=[o+(np.cos(an)*a)[:,None]*u+(np.sin(an)*a)[:,None]*v for a in R];P=np.concatenate(X);V=np.zeros((len(P),12),np.float32);V[:,:3]=P;V[:,3:6]=d;V[:,6:9]=[.05,.08,.02];V[:,9]=.9;m=n+1;i,j=np.meshgrid(np.arange(13),np.arange(n),indexing='ij')
    keep=(g<((i+.5)/12)**.9*1.04)|(i>=12);a=(i*m+j)[keep];return V,np.concatenate([np.stack([a,a+1,a+m],1),np.stack([a+1,a+m+1,a+m],1)]).astype(np.uint32)
class Paler:
    """stands in for him for one picture: his fur k times as bright (red, green, blue: in the blue shade it would be a black hole), the red rings of his eyes `iris` times (in full sun they would burn out to white), the whites `white` times. mouth: the red line so much thicker (metres), to be read from far away. dull 0..1: his hair does not shine"""
    def __init__(s,him,k,iris=1.,white=1.,mouth=0.,dull=0.):s.him,s.k,s.iris,s.white,s.mouth,s.dull=him,A(k,np.float32),iris,white,mouth,dull
    def pose(s,P,**q):
        v,f=s.him.pose(P,**q);v=v.copy();m=(v[:,11]==15)&(v[:,6:9].max(1)<.22);v[m,6:9]*=s.k;v[m,9]+=(1-v[m,9])*np.float32(s.dull);e=v[:,11]==16;red=e&(v[:,7]<.25*v[:,6]);white=e&~red&(v[:,6]>.05)          # what is left over is the pupil: it stays black
        v[red,6:9]*=s.iris;v[white,6:9]=np.minimum(v[white,6:9]*s.white,.97);line=(v[:,11]==15)&(v[:,6]>.4)&(v[:,7]<.03);v[line,:3]+=v[line,3:6]*np.float32(s.mouth);return v,f
class Fur:
    """how high her fur stands on every spot of the hill, breathed out (0) and breathed in (1): fur(x,z,b), and which way is out: fur.out(x,z,b)"""
    X0,Z0,h,NX,NZ=-1.3,1.0,.0125,184,96
    def __init__(s,w,make):
        g=A([[w.y(s.X0+a*s.h,s.Z0+b*s.h) for b in range(s.NZ)] for a in range(s.NX)]);s.H=[]
        for b in(0.,1.):v=make(b)[0];i=((v[:,0]-s.X0)/s.h).astype(int);j=((v[:,2]-s.Z0)/s.h).astype(int);k=(i>=0)&(i<s.NX)&(j>=0)&(j<s.NZ);H=np.full((s.NX,s.NZ),-9.);np.maximum.at(H,(i[k],j[k]),v[k,1]);s.H.append(cv2.GaussianBlur(np.maximum(H,g).astype(np.float32),(0,0),1.7))
    def __call__(s,x,z,b):
        u,v=np.clip((x-s.X0)/s.h,0,s.NX-1.01),np.clip((z-s.Z0)/s.h,0,s.NZ-1.01);i,j=int(u),int(v);e,f=u-i,v-j;H=s.H[0][i:i+2,j:j+2]*(1-b)+s.H[1][i:i+2,j:j+2]*b;return float((H[0,0]*(1-e)+H[1,0]*e)*(1-f)+(H[0,1]*(1-e)+H[1,1]*e)*f)
    def out(s,x,z,b,d=.03):n=A([s(x-d,z,b)-s(x+d,z,b),2*d,s(x,z-d,b)-s(x,z+d,b)]);return n/np.linalg.norm(n)
def press(v,L):
    """the fur gives way like a cushion. L: (place, which way is out, how wide, how deep). it swells up a little round the dent. changes v"""
    for c,n,r,d in L:
        if abs(d)<4e-4:continue
        i=np.nonzero(np.abs(v[:,:3]-c.astype(np.float32)).max(1)<r*2.6)[0];p=v[i,:3].astype(float)-c;h=p@n;q=((p-h[:,None]*n)**2).sum(1)/r**2;v[i,:3]-=(n*(d*(1.12*np.exp(-q)-.12*np.exp(-q*.36))*np.exp(-(h/(2.2*r))**2))[:,None]).astype(np.float32)
class Flap:
    """one of her ears, folded back flat into the fur on top of the hill like a dry leaf. it is cut from the mother herself. flap(lift): 0 lies, 1 stands up; the tip comes later than the root"""
    def __init__(s,w,fur,root,way,size=.85):
        """root: where it grows out of the fur (x,z), way: which way it lies"""
        k=FX.K_(**FX.STAND);a,f=w.mum.pose(A([0,0,0.]),0.,ground=0.,**{**k,'ears':(0.,0.)});b=w.mum.pose(A([0,0,0.]),0.,ground=0.,**{**k,'ears':(1.,1.)})[0];m=(np.linalg.norm(a[:,:3]-b[:,:3],axis=1)>.004)&(a[:,0]>0);n=np.cumsum(m)-1;s.f=n[f[m[f].all(1)]].astype(np.uint32);v=a[m].copy();X=v[:,:3].astype(float)
        lo=X[X[:,1]<np.percentile(X[:,1],8)].mean(0);hi=X[X[:,1]>np.percentile(X[:,1],99.5)].mean(0);L=hi-lo;s.long=np.linalg.norm(L)*size;L/=np.linalg.norm(L);N=A([.35,0,1.]);N-=L*(N@L);N/=np.linalg.norm(N);M=np.stack([L,np.cross(N,L),N],1);s.v,s.q,s.n=v,(X-lo)@M*size,v[:,3:6]@M
        s.fur,s.root,s.way=fur,A(root,float),A(way,float)/np.linalg.norm(way)
    def __call__(s,b,lift=0.,tip=0.):
        """b: her breath. the ear follows the curve of the hill where it lies, and swings up about its root"""
        u=np.linspace(-.15,1.15,40)*s.long;h=u[1]-u[0];y=A([s.fur(*(s.root+s.way*x),b) for x in u]);flat=np.arctan(np.gradient(y,h));a=flat+(lift*(1-ss_(.0,1.,u/s.long))+tip*ss_(.0,1.,u/s.long))*1.35;x=np.cumsum(np.cos(a))*h;z=np.cumsum(np.sin(a))*h;i=int(np.argmin(np.abs(u)));x-=x[i];z-=z[i]
        l=s.q[:,0];X,Z,B=(np.interp(l,u,q) for q in(x,z,a));c,e=np.cos(B),np.sin(B);o=A([s.root[0],y[i]-.012,s.root[1]]);W=A([s.way[0],0,s.way[1]]);S=np.cross(A([0,1.,0]),W);U=A([0,1.,0])
        turn=lambda p,q,r:(p*c-r*e)[:,None]*W+q[:,None]*S+(p*e+r*c)[:,None]*U
        v=s.v.copy();v[:,:3]=o+X[:,None]*W+Z[:,None]*U+turn(0*l,s.q[:,1],s.q[:,2]);v[:,3:6]=turn(s.n[:,0],s.n[:,1],s.n[:,2]);return v,s.f
STEP=[103.942,104.292,104.642,104.942,105.302,105.652,105.942]          # the steps of the song in this shot
class climb(Clearing):
    "first light on the very top of the red hill. he tiptoes up her tail and her side and lies down in the sun, a black ball to be seen from everywhere"
    name,a,b,light,ex='climb',103.95,106.30,'first',1.05
    LAY=[(-.05,1.60),(-.25,1.75),(-.52,1.86),(-.80,1.89),(-1.0,1.83)]          # where her tail lies: a soft curve on the ground, and a ramp up to her haunch
    WAY=[(-.64,1.95),(-.50,1.92),(-.35,1.87),(-.17,1.78),(.105,1.70),(.265,1.735),(.43,1.70)]          # along the tail, up her side, the top
    CUB=(1.0,1.53);EYE=(1.40,3.64);HOP=(.045,.058,.055,.075,.050,.060,0.);WAIT=(.62,.30,.30,.30,.27,.27,0.)          # how high he hops each time, and how long he stays down before
    HILL=dict(tailfull=1.)
    def red(s,T,**k):
        v,f=hill(s.w,T,taillay=s.LAY,**{**s.HILL,**k});v=v.copy();c=on(s.w,*DEN);v[:,:3]=c+(v[:,:3]-c)*A([1.03,1.09,1.03])          # (a little bigger here, and so the brown ant hill hides behind it)
        x,z=s.WAY[6];h=v[:,1]-v[:,1].max();red=np.exp(-((v[:,0]-x)**2+(v[:,2]-z)**2)/.55**2)*(v[:,6]>1.6*v[:,8]);up=ss_(-.26,-.06,h);mid=ss_(-.60,-.22,h)*(1-up)          # a step nearer to the orange it has in the next shot: the top less burnt, the side below it warmer
        v[:,6:9]*=(1+(red*up)[:,None]*(A(s.TOP)-1)+(red*mid)[:,None]*(A(s.MID)-1)).astype(np.float32);skin=v[:,9]>2;v[skin,6:9]*=(1-s.SKIN*(red*(up+mid))[skin])[:,None].astype(np.float32);return v,f          # between the hairs: the low sun must not make her skin glow
    TOP=(1.,.80,.32);MID=(1.45,1.22,.75);SKIN=.5;COAT=(.35,.26,.18)
    def setup(s):
        w=s.w;s.fur=Fur(w,lambda b:s.red(104.,breath=b));s.cub=on(w,*s.CUB,.12);s.flap=Flap(w,s.fur,(.65,1.59),(.32,-.95));x,z=s.WAY[6];s.top=A([x,s.fur(x,z,0.),z]);s.sway=Sway(w,(.4,1.9),2.4,clear=[(1.0,2.5,.62),(1.45,2.9,.75),(1.2,1.72,.42),(1.5,2.3,.5)]);k=[i for i,q in enumerate(w.pieces) if (q['piece']=='bramble' and 1.6<q['x']<2.2 and 1.4<q['z']<2.2) or (q['piece']=='berry' and 1.<q['x']<1.1 and 1.7<q['z']<1.9)];s.sway.gone=np.r_[s.sway.gone,np.flatnonzero(np.isin(w.facepiece,k))];s.sway.st.owner=None;s.sway.st.put(s.sway)          # nothing grows between him and the lens
    CUBYAW=.35
    def worry(s,T):
        """the cub: there he is! .. but not up THERE. one paw goes up, her ears go flat"""
        k=ss(104.85,105.05,T);p=ss(105.0,105.20,T)-.25*settle(T,105.24,.4,2.5,.3)*(T>105.2);ear=.45*ss(104.90,105.02,T)+.35*ss(105.60,105.72,T)+.55*ss(105.90,106.0,T);shy=ss(105.90,106.02,T)
        d=FX.K_(**{**FX.SIT,**FX.CURIOUS});W=FX.K_(**{**FX.SIT,**FX.CURIOUS,'smile':0.,'browtilt':1.,'browlift':.8,'brow':.8,'pupil':1.35,'wide':.5,'jaw':.12});d={n:mix(d[n],W[n],k) if np.ndim(d[n]) else d[n]*(1-k)+W[n]*k for n in d}
        up=ss(104.6,105.9,T);jump=fall(T,106.18,.10);d.update(neck=A([-.42,.14-.18*up+.12*shy]),head=A([-.42,-.12-.20*up+.08*shy+.10*jump,.12-.22*k]),gaze=A([-.75,.25+.40*up]),squash=1-.05*jump,ears=A([1.,1.])*ear,earturn=A([.3,.3])*(1-k),front=1.03-.06*shy,tailbend=1.7);w=.012*math.sin(2*math.pi*2.2*T)*p
        d['paws']=A(d['paws'])+A([(-.030,.075+w,.050),(0,0,0),(0,0,0),(0,0,0)])*p;d['free']=A([p,0,0,0]);return d
    def breath(s,T):return .55*ss(102.6,103.9,T)*(1-ss(104.05,104.9,T))+1.0*ss(105.25,106.35,T)          # she breathes out, holds, and fills up under him
    def spot(s,i,T):x,z=s.WAY[i];return A([x,s.fur(x,z,s.breath(T))-.012,z])
    def sink(s,T):
        """how deep the fur gives way under every place he has stepped on: down with him, up again behind him with a little swing"""
        o=[];b=s.breath(T)
        for i in range(7):
            t=STEP[i];go=t+s.WAIT[i]*(STEP[min(i+1,6)]-t);d=(1. if i==0 else ss(t-.012,t+.045,T))*((1-ss(go-.03,go+.10,T)-.30*settle(T,go+.12,1.,3.6,.14)*(T>go)) if i<6 else 1.)*((.016,.028,.028,.028,.026,.026,.040)[i])
            if i==6:d+=settle(T,t+.05,.012,3.6,.14)*(T>t)
            if T>t-.05 or i==0:o.append((s.spot(i,T),s.fur.out(*s.WAY[i],b),(.075,.075,.075,.075,.075,.075,.120)[i],d))
        return o
    def him(s,T):
        """where he is, which landing was the last one, and how far he is on the way to the next (0: still down)"""
        i=min(max(sum(t<=T+1e-4 for t in STEP)-1,0),6);j=min(i+1,6);a,b=s.spot(i,T),s.spot(j,T);u=min(max((T-STEP[i])/(STEP[j]-STEP[i])-s.WAIT[i],0.)/(1-s.WAIT[i]),1.) if j>i else 0.
        q=mix(a,b,u);q[1]+=4*s.HOP[i]*u*(1-u);L=s.sink(T)
        for c,n,r,d in L:q-=n*d*math.exp(-((q-c)**2).sum()/r**2)
        return q,i,u,L
    def draw(s,T):
        w=s.w;br=s.breath(T);at,i,u,L=s.him(T);v,f=s.red(T,breath=br);v=v.copy();press(v,L);t=STEP;c=s.top+A([0,.06,0]);side=lambda k:(-1)**k
        toe=lambda k:{**TIPTOE,'yaw':1.20-.05*k,'hands':A(_h(.160,.135,.030))+A([[0,.040*side(k),.02*side(k)],[0,-.040*side(k),-.02*side(k)]]),'tilt':.09*side(k),'lean':.04,'smile':1.,'spike':1.}
        what={**STAND,'yaw':1.06,'lean':.10,'squash':1.01,'gaze':A([.30,-.62]),'spike':.95,'hands':A(_h(.140,.060,.050)),'smile':1.,'tilt':.03};what2={**what,'lean':.19,'tilt':.15,'gaze':A([.32,-.72])};see={**STAND,'yaw':1.20,'lean':-.30,'squash':1.08,'gaze':A([.10,.95]),'spike':1.1,'hands':A(_h(.140,.095,.060)),'smile':1.}
        down={**BALL,'yaw':.62,'squash':.66,'lean':.02,'spike':.75,'hands':A(_h(.150,.030,.060)),'feet':A(_h(.105,.010,.080)),'smile':1.,'open':1.,'lift':-.02}
        tuck={**down,'squash':.74,'hands':A(_h(.085,.018,.040)),'feet':A(_h(.055,.012,.050)),'spike':.55,'open':.58,'gaze':A([.10,.38]),'lift':-.035}
        d=keys(T,(103.96,what),(104.08,what2),(104.13,see,'out'),(104.165,{**CROUCH,'yaw':1.18,'squash':.84,'gaze':A([.1,.6]),'hands':A(_h(.150,.045,-.01)),'smile':1.}),(104.292,toe(1),'out'),*[(t[k],toe(k)) for k in range(2,6)],(105.80,{**UP,'yaw':.85,'hands':A(_h(.165,.215,.030)),'smile':1.}),(105.942,down,'hit'),(106.03,down),(106.17,tuck),(106.30,{**tuck,'squash':.76}))
        d['squash']*=1-.17*sum(fall(T,k,.07) for k in t[1:6])+.05*math.sin(math.pi*u)*(0<i<6);d=alive(d,T,.6,6.);g=A([*s.EYE,0])
        at[1]-=s.deep(T);d['tilt']+=.07*math.sin(2*math.pi*(T-106.02)/.24)*ss(106.01,106.05,T)*(1-ss(106.20,106.25,T));P=posed(d,at,look=s.top+A([.25,.22,.45]) if 104.05<T<105.72 else None,much=.75*ss(104.07,104.14,T));s.feet(T,P,i,u)
        C=s.eye(T);cu=w.cub8.pose(s.cub,s.CUBYAW,seen=C[:3],**FX.living(s.worry(T),T,.8,seed=3,blink=False));w.mood('morning',**{**w.q['sky'],'sun':sun(*SUN['climb']),'sig':.062,'fogh':.20,'fogc':(.22,.25,.44)});g=[((c[0],c[2]),c[1]-w.y(c[0],c[2]),.36,.0,.4)]
        him=w.him;w.him=Paler(him,keys(T,(104.95,A([3.0,2.7,2.0])),(105.35,A([1.,.92,.75])),(105.60,A([1.,.92,.75])),(106.25,A(s.COAT))),dull=ss(105.60,106.25,T),iris=keys(T,(104.80,1.),(105.12,.20)),white=keys(T,(104.85,1.25),(105.20,.62)),mouth=keys(T,(105.35,.0014),(106.2,.0004)))
        try:s.show(T,P,far=[(v,f),s.flap(br,*s.twitch(T)),cu,canopy(w,c,.225),s.sway.mesh(T,wind=.2)],gaps=g,key=(at+A([.20,.55,1.00]),keys(T,(104.9,15.),(105.35,2.5),(105.70,2.5),(106.25,.8))),eyes=.006*ss(105.3,106.2,T),glow=keys(T,(104.95,.40),(105.35,.16)),keyc=(1.35,1.05,.80),things=[w.things.cushion(on(w,*s.CUB,-.02),.7,size=1.6)],more=[(P.out(P.body((0,.20,.27))),.05,A([.140,.121,.099])*(1-ss(104.85,105.2,T)),0.),(s.cub+A([-.10,.62,.60]),.14,A([1.,.86,.62])*2.4,0.),(at+A([-.42,.40,-.30]),.08,A([.60,.80,1.4])*.35,0.),(A([-.05,1.10,.70]),.40,A([.55,.66,1.])*.10,3.5)])
        finally:w.him=him
        return C
    def deep(s,T):return .064*ss(106.0,106.24,T)          # after the flop he digs himself in, up to his mouth: so the next shot finds him
    def twitch(s,T):          # the folded ear on the golden hill lifts once, half way up, and lies down again: 106.15. four pictures up, a moment, four down (the last one is the cut)
        k=lambda t:.42*(ss(106.030,106.160,t)-ss(106.185,106.305,t));return k(T),k(T-.025)
    def eye(s,T):
        """the lens goes along with him a little, from her tail to her top, and finds the cub on the way"""
        w=s.w;x,z=s.EYE;k=ss(103.8,105.75,T);return cam([x+.10*k,w.y(x,z)+.155,z],[-.07+.40*k,w.y(SX,3.)+.40+.05*k,1.60],40,T,hand=0,lens=.0028,focus=2.75-.45*k)
    def feet(s,T,P,i,u):
        """a foot stays where it has landed until he pushes off. the two take turns in landing first, the other one is there two pictures later"""
        if i>=6:return
        o=[];r=A([math.cos(P.yaw),0,-math.sin(P.yaw)]);f=A([math.sin(P.yaw),0,math.cos(P.yaw)]);L=s.sink(T);b=s.breath(T)
        come=lambda n,k:STEP[n]+(0. if n%2==k else .06);go=lambda n,k:STEP[n]+s.WAIT[n]*(STEP[n+1]-STEP[n])+(-.015 if (n+1)%2==k else .02)
        def place(n,k):
            q=s.spot(n,T)+r*(-1,1)[k]*(.028 if n==4 else .050)+f*(.012 if n%2==k else -.012);q[1]=s.fur(q[0],q[2],b)-.004
            for c,m,R,d in L:q=q-m*d*math.exp(-((q-c)**2).sum()/R**2)
            return q
        for k in(0,1):
            n=max(m for m in range(6) if m==0 or come(m,k)<=T+1e-4);t0,t1=go(n,k),come(n+1,k);e=min(max((T-t0)/(t1-t0),0.),1.);q=mix(place(n,k),place(n+1,k),e);q[1]+=.055*math.sin(math.pi*e);x=(q-P.at)@P.R/P.size**2;o.append(np.clip(x,[-.12,-.045,-.085],[.12,.08,.115]))
        k=ss(105.70,105.92,T);P.feet=[mix(a,b,k) for a,b in zip(o,P.feet)]
class ears(Clearing):
    "he lies on the top, very pleased. an ear rises on this side, an ear rises on that side, and then the hill gets up"
    name,a,b,light,ex='ears',106.30,107.95,'first',.92
    AT,BIGGER=(.45,1.52),4.4          # as big as she stands in the next shot, a little bigger than the hill was: each ear is taller than he is
    LOW=dict(hip=.45,front=.45,crouch=.3,neck=(0,.55),head=(0,.12,0),open=0.,tail=-.6)
    PUSH=(107.45,107.64,107.80)
    def rise(s,T):
        """how far he has come up in the picture: three pushes, each one bigger (20, 35, 60 lines of 270), and the last one does not stop"""
        a,b,c=s.PUSH;k=lambda t:ss(t-.050,t+.055,T)
        return .054*k(a)-.007*ss(a+.06,b-.06,T)+.088*k(b)-.008*ss(b+.06,c-.05,T)+.104*k(c)+.37*max(T-c-.045,0.)
    def lift(s,T):
        """how far the lens goes up with him: later and softer than he, so that the wood sinks away behind him, much further every time"""
        a,b,c=s.PUSH;return .10*ss(a-.05,a+.13,T)+.20*ss(b-.05,b+.13,T)+.42*ss(c-.05,c+.24,T)
    def draw(s,T):
        w=s.w;w.mum.size=s.BIGGER;flat=1.25;e1=keys(T,(106.21,flat),(106.42,-.10),(106.55,.05),(106.69,0.));e2=keys(T,(106.54,flat),(106.77,-.10),(106.90,.05),(107.04,0.));j=[fall(T,t,.10) for t in s.PUSH]
        tip=lambda t:-.5*math.sin(math.pi*min(max((T-t)/.30,0),1));flick=.38*ss(107.24,107.304,T)*(1-ss(107.31,107.40,T));lag=.07*j[0]+.10*j[1]+.13*ss(107.75,107.85,T)          # her ears bend back a little with every push
        k=FX.K_(**{**s.LOW,'ears':(e1+lag,e2+lag),'eartip':(tip(106.25)+1.2*lag,tip(106.58)+1.2*lag+flick),'earturn':(-.10,-.10),'head':(0,.12-.07*sum(j),.04*(j[0]-j[1])+.05*ss(107.75,107.86,T)),'breath':.9})
        at=on(w,*s.AT);o=s.base();up,go=s.rise(T),s.lift(T);pl,_=w.mum.crown(at,0.,fore=.45,**k);at=at+A([0,o[1]+up+go-pl[1],0]);m=w.mum.pose(at,0.,**k);pl,R=w.mum.crown(at,0.,fore=.45,**k)
        snug={**BALL,'yaw':.06,'squash':.86,'lean':0.,'spike':.55,'hands':A(_h(.115,.010,.020)),'feet':A(_h(.060,.0,.050)),'open':.54,'smile':1.,'gaze':A([.10,.35])}
        huh={**snug,'open':1.,'spike':.8,'smile':.7};one={**huh,'yaw':-.55,'gaze':A([-.75,.45]),'tilt':.06,'smile':.35};two={**huh,'yaw':.62,'gaze':A([.75,.45]),'tilt':-.06,'smile':.1};oh={**huh,'yaw':.05,'gaze':A([.10,.30]),'smile':-.4,'spike':1.05,'squash':.90}
        d=keys(T,(106.30,snug),(106.50,snug),(106.66,huh),(106.80,{**huh,'gaze':A([-.7,.35])}),(106.97,one),(107.075,one),(107.155,two),(107.30,{**two,'smile':-.1,'spike':.9}),(107.41,{**two,'yaw':.60,'smile':-.2,'spike':.95}),(107.50,{**oh,'gaze':A([.12,-.20]),'hands':A(_h(.125,.030,.030))}),(107.58,{**oh,'gaze':A([.12,-.45]),'hands':A(_h(.130,.040,.030))}),(107.68,{**oh,'gaze':A([.12,-.20]),'hands':A(_h(.150,.060,.030)),'spike':1.15}),(107.76,{**oh,'gaze':A([.10,.05]),'hands':A(_h(.160,.075,.025)),'spike':1.15}),(107.86,{**oh,'gaze':A([.10,.40]),'hands':A(_h(.185,.110,.010)),'spike':1.3}),(107.95,{**oh,'gaze':A([.10,.45]),'hands':A(_h(.190,.125,.010)),'spike':1.35}))
        d['squash']*=1-.16*sum(j)+.022*math.sin(2*math.pi*1.4*(T-106.3))*(1-ss(106.55,106.7,T));d['tilt']+=.05*fall(T,106.36,.16)-.05*fall(T,106.68,.16)          # a small wriggle of comfort, and each ear nudges him as it comes up
        P=FX.ride(posed(alive(d,T,.5,4.),A([0,0,0])),(pl+R[:,1]*.03,R));c=pl+A([0,.05,0]);roof_,g=dawn(w,c,.45,'ears',sig=.08,fogc=(.30,.32,.52))
        s.show(T,P,far=[m,roof_],gaps=g,key=.45,eyes=.004,glow=.16);w.mum.size=BIG
        return cam(o+A([.10,.17+.80*go,1.55]),o+A([0,.273+1.06*go,0]),35,T,hand=.4,lens=.0022)
    def base(s):
        if not hasattr(s,'b0'):w=s.w;z=w.mum.size;w.mum.size=s.BIGGER;s.b0=w.mum.crown(on(w,*s.AT),0.,fore=.45,**FX.K_(**s.LOW))[0];w.mum.size=z
        return s.b0
ALL=[climb,ears]
BLOW=[(105.942,.012,2),(107.45,.010,3),(107.64,.014,3),(107.80,.018,4)]
