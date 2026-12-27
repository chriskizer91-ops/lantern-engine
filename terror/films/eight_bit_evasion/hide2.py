"""You Can't See Me, second part: up the brown hill with open arms, and a hug full of air. shots run (6.67) and miss (7.99)."""
from clearing import *
from kit8 import _h
from scipy.interpolate import PchipInterpolator
N=RUNUP                                          # eight knocks: seven steps and the leap
LEG=(0,1,0,1,1,0,1)                              # which foot comes down on which knock. after the fourth one a step is missing: he hops on the same leg
GO=(.10,.205,.310,.425,.590,.705,.795,.835)       # how far up the way his body is at each knock (metres)
WAY=[(.55,1.03),(.27,.92),(-.03,.73),(-.27,.52)]  # up the right side of the ant hill, over the top
def even(w):
    """how high the needles of the ant hill really lie (w.y goes under them, up to 5 cm, and has false pits). felt out once from above"""
    if getattr(w,'even2',None) is None:
        from scipy.ndimage import median_filter,gaussian_filter,map_coordinates
        for k in range(4):w.thing(k)
        w.loose(None);w.commit();q=np.arange(-1.4,1.41,.035);n=len(q);X,Z=(v.ravel() for v in np.meshgrid(q,q,indexing='ij'));J=(np.random.default_rng(1).random((12,2))-.5)*.05;H=[]
        for a,b in J:o=w.probe(np.c_[X+a,[w.y(x,z)+.30 for x,z in zip(X,Z)],Z+b],(0,-1,0));H.append(np.where(o[:,6]>=0,o[:,1],np.nan))
        H=np.nanpercentile(A(H),60,axis=0).reshape(n,n);H=gaussian_filter(median_filter(H,5,mode='nearest'),.9,mode='nearest');w.even2=lambda x,z:float(map_coordinates(H,[[(x+1.4)/.035],[(z+1.4)/.035]],order=1,mode='nearest')[0])
    return w.even2
def needles(T,t0,at,back,n=16,seed=0,up=1.25,far=.60,life=.62,size=.042):
    """thin needles kicked up by a step: thrown back and up, turning, gone after half a second. rows for loose=[...]"""
    t=T-t0
    if t<0 or t>life:return None
    r=np.random.default_rng(seed*131+7);q=r.random((n,9));v=A(back,float)*far*(.35+.9*q[:,:1])+np.stack([(q[:,1]-.5)*.55,up*(.55+.75*q[:,2]),(q[:,3]-.5)*.55],1);x=A(at,float)+np.stack([(q[:,4]-.5)*.07,.006+0*q[:,0],(q[:,5]-.5)*.07],1)+v*t;x[:,1]-=4.9*t*t
    return sticks(x,q[:,6]*6.28+(q[:,7]-.5)*22*t,(q[:,8]-.5)*2.6+(q[:,1]-.5)*16*t,size*(.55+.8*q[:,3])*(1-ss_(life*.72,life,t)),q[:,2])
def sticks(x,a,b,L,q,dark=1.,flat=0.):
    """rows of thin brown needles at x: a, b two angles, L how long"""
    d=np.stack([np.cos(a)*np.cos(b),np.sin(b),np.sin(a)*np.cos(b)],1);u=np.cross(d,[.31,.88,.36]);u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9;v=np.cross(d,u);o=np.zeros((len(x),20),np.float32);h=(L*.5)[:,None];th=np.minimum(h*.07,.0009);o[:,:3]=x;o[:,3:6]=d*h;o[:,6:9]=u*(th if np.ndim(flat)==0 else np.where(A(flat)[:,None],h*.28,th*1.5));o[:,9:12]=v*th;q=q[:,None];o[:,12:15]=(A([.22,.11,.035])*(1-q)+A([.55,.33,.12])*q)*dark;o[:,18]=.55;return o[L>1e-4]
def reach_to(P,k,at):
    """puts foot k on a place in the world"""
    P.feet[k]=(A(at,float)-P.at)@P.R/P.size**2
class run(Clearing):
    "he stamps up the brown hill to hug the bird, arms wide open, far too fast"
    name,a,b='run',6.67,7.99
    ROUND=.35                                     # the camera stands a little behind him, so that his feet are seen on the slope
    KEY=24.;SEED=.5                               # SEED: chosen so that he does not blink in this shot
    SUN=[GAPS8['late'][0],((.45,.98),.12,.24),((-.24,.51),.13,.24)]          # two small patches of sun, the rest of the brown hill stays in the shade
    TURN=1.34                                     # how much he turns his face from the way he runs toward us
    def setup(s):
        w=s.w;s.y=even(w);s.way=Path(w,WAY);s.way.y=s.y;s.go=PchipInterpolator((6.45,)+N+(8.15,),(-.05,)+GO+(.86,));s.ty=s.way.at(.45)[1];s.bird=A([-.52,s.y(-.52,.34)+.004,.34])
        # up and down: lowest just after each knock, highest between two; the hop goes three times as high. sway_: his shoulders turn against his legs
        k=[(6.61,.030,0)]
        for t,u in zip(N[:7],N[1:]):k+=[(t+.030,0.,1.),((t+u)/2+.030,.105 if u-t>.25 else .034,-.25 if u-t>.25 else 0.)]
        k=A(k[:-3]+[(7.765,.026,.1),(7.85,0.,1.),(7.90,0.,.6)])          # the last step is the shortest
        s.bounce=PchipInterpolator(k[:,0],k[:,1]);s.stamp=PchipInterpolator(k[:,0],k[:,2]);s.sway_=PchipInterpolator((6.5,)+N[:4]+(7.33,)+N[4:]+(8.2,),(-1,1,-1,1,-1,.2,-1,1,-1,0,0))
        # where each foot stands on its knock: a little in front of him, left foot left, right foot right of the way
        ax=lambda a:A([math.cos(a),0,-math.sin(a)]);s.plant=[]
        for k,(t,i) in enumerate(zip(N,LEG)):p,y=s.way.at(float(s.go(t))+.052);p=p+ax(y+.4)*(-.052 if i==0 else .052);s.plant.append((t,i,A([p[0],s.y(p[0],p[2])+.004,p[2]])))
        s.wind=Sway(w,(.55,1.15),1.0,clear=[(.42,1.25,.42)]);p,y=s.way.at(float(s.go(N[0]))-.09);s.plant.insert(0,(6.50,1,A([p[0],s.y(p[0],p[2]),p[2]])));p,y=s.way.at(float(s.go(7.88))+.05);p=p+ax(y+.4)*-.055;s.plant.append((7.88,0,A([p[0],s.y(p[0],p[2])+.004,p[2]])))
    def foot(s,T,i):
        """where foot i is in the world: it stands still, lets go, swings high, and stands exactly on its next knock"""
        L=[q for q in s.plant if q[1]==i];a=[q for q in L if q[0]<=T];b=[q for q in L if q[0]>T]
        if not a:return b[0][2]+A([.06,.05,.02])
        if not b:return a[-1][2]
        t0,_,p=a[-1];t1,_,q=b[0];off=min(t0+.115,t0+(t1-t0)*.45);u=min(max((T-off)/(t1-off),0.),1.);x=mix(p,q,ss(0,1,u));x[1]+=(.055+.05*(t1-t0>.3))*math.sin(math.pi*u**.85);return x
    def him(s,T):
        at,_=s.way.at(float(s.go(T)));b,hit,sw=float(s.bounce(T)),float(s.stamp(T)),float(s.sway_(T))
        wide=[(-.185,.205+.035*sw,.110+.020*sw),(.205,.220-.035*sw,-.030-.020*sw)]          # the far arm reaches for the bird, the near one flies behind
        d=P_(hands=wide,smile=1.,spike=1.05+.30*hit,squash=1.04-.17*hit,gaze=(-.42,.10),lean=.08+.06*hit,tilt=.13+.05*sw)
        up=P_(hands=[(-.150,.275,.080),(.190,.265,-.020)],smile=1.,spike=1.2,squash=1.08,gaze=(-.42,.05),lean=.0,tilt=-.06)          # the hop: thrown off balance for a moment, arms rowing
        d=keys(T,(7.20,d),(7.36,up),(7.50,d)) if 7.2<T<7.5 else d
        if T>7.79:
            C={**CROUCH,'squash':.80,'lift':-.020,'hands':A([(-.165,.035,-.070),(.165,.035,-.070)]),'smile':1.,'spike':.75,'gaze':A([-.45,.35]),'lean':.20,'tilt':.02};J={**UP,'squash':1.13,'hands':A([(-.175,.255,.090),(.200,.265,-.030)]),'smile':1.,'spike':1.1,'gaze':A([-.45,.2]),'lean':-.04,'tilt':.12}
            d=keys(T,(7.79,d),(7.905,C),(7.960,J,'hit'))
        lift=b*(1-ss(7.80,7.86,T));P=posed(alive(d,T,.3,s.SEED),at+A([0,lift,0]),s.ty+s.TURN+.07*sw*(1-ss(7.8,7.9,T)))
        for k in(0,1):
            f=s.foot(T,k);hip=P.out(P.body([(-1)**(k+1)*.050,.072,-.005]));v=f-hip;l=np.linalg.norm(v);f=hip+v*min(1.,.128/l)          # a leg is only so long: the back foot lets go when he is past
            reach_to(P,k,f-A([0,.010,0]))
        return P
    def birdy(s,T):
        near_=ss(7.45,7.9,T);return s.w.bird.pose(s.bird,1.95-.35*near_,ground=s.y,**Q.mixed(Q.fidget(T,3.,1-.6*near_,home=.35),dict(stretch=.55*near_,thin=.4*near_,wide=.7*near_,lean=-.12*near_)))
    def draw(s,T):
        w=s.w;P=s.him(T);back=A([math.sin(s.ty),0,math.cos(s.ty)])*-1
        L=[needles(T,t,p,back,34 if t<7.8 else 14,seed=k,up=1.25 if t<7.8 else .8) for k,(t,i,p) in enumerate(s.plant)]
        s.show(T,P,things=[s.birdy(T)],far=[s.wind.mesh(T,wind=.5)],loose=L,gaps=s.SUN,key=(P.at+A([-.22,.52,.52]),s.KEY),keyc=(1.12,1.03,.95),more=[(s.bird+A([-.15,.35,.42]),.12,A([.95,.88,.78]),0.)])
        # the camera runs along beside him and comes closer all the time: at first the whole slope with the bird small on top, at the end only the two of them
        u=(T-6.67)/1.32;v=s.ty+math.pi/2+s.ROUND;q=A([math.sin(v),0,math.cos(v)]);r=A([q[2],0,-q[0]]);up=A([0,1,0]);g,_=s.way.at(mix(.12,.80,ss(-.2,1.15,u)-.02))
        g=g+up*.045*ss(6.95,7.33,T)*(1-ss(7.36,7.75,T))          # room for his head while he hops
        return cam(g+q*mix(1.50,1.02,ss(-.3,1.1,u))+up*mix(.38,.27,u),g-r*mix(.26,.115,u)+up*mix(.245,.165,u),44,T,near=.05)
BRIGHT=A([.628,0,-.778])                           # from the hilltop to the lens in `miss`: we look up and into the sun, at the gap between the trees
LEFT=A([.778,0,.628])                              # and that is left in the picture
class miss(Clearing):
    "he leaps, the bird takes one step down, and he hugs air. he looks to make sure"
    name,a,b,ex='miss',7.99,9.68,.50
    KEY,RIM=190.,25.                              # he hangs in front of the bright gap: his face needs a lot of light of its own
    def setup(s):
        w=s.w;s.y=even(w);s.top=A([-.36,s.y(-.36,.24),.24]);s.face=math.atan2(BRIGHT[0],BRIGHT[2]);p=s.top+LEFT*.17-BRIGHT*.02;s.bird=A([p[0],s.y(p[0],p[2])+.004,p[2]])
        r=np.random.default_rng(11);q=r.random((72,8));a=np.arange(72)*2.39996;R=.19+.30*q[:,1];s.fl=(np.cos(a)*R*1.15,np.sin(a)*R*.62+.02,(q[:,2]-.70)*.40,q)
    def place(s,T):
        """up quickly, then slower and slower; quite still at the top from 9.24; and at the very end he remembers how to fall"""
        t=T-7.96;y=.225*(1-math.exp(-max(t,0)/.15))+.185*ss(8.25,9.26,T)-.050*ss(9.52,9.74,T)**2;return s.top+A([0,y,0])+LEFT*(.08*ss(7.9,9.3,T)-.02)
    def him(s,T):
        O={**UP,'hands':A([(-.178,.236,.088),(.200,.245,.005)]),'feet':A(_h(.070,-.055,-.030)),'smile':1.,'spike':1.0,'squash':1.12,'lean':.06,'gaze':A([-.3,-.2])}
        W={**O,'hands':A([(-.178,.224,.088),(.210,.212,.035)]),'feet':A(_h(.088,-.030,-.050)),'squash':1.04,'lean':.20,'gaze':A([-.4,-.7]),'spike':.95}        # over the bird, as wide as he can
        G={**W,'hands':A([(-.212,.085,.115),(.212,.085,.115)]),'feet':A(_h(.070,-.020,.010)),'gaze':A([-.1,-.5]),'lean':.22}                                  # the arms come round
        H={**W,'hands':A([(.078,.038,.108),(-.078,.054,.088)]),'feet':A(_h(.052,.006,.045)),'squash':.97,'lean':.10,'gaze':A([-.28,.42]),'open':.80,'spike':.70}
        X={**H,'squash':.87,'open':.42,'spike':1.25,'hands':A([(.094,.044,.100),(-.094,.058,.080)]),'lean':.14}                                               # and a squeeze, as tight as he can
        K={**H,'hands':A([(-.150,.085,.140),(-.078,.046,.090)]),'gaze':A([-.16,-1.]),'lean':.25,'open':1.,'smile':.3,'spike':.8,'squash':1.}                  # one arm opens like a little door
        L=lambda q,a,b:{**q,'hands':A([a,b])};wider=L(W,(-.202,.232,.050),(.218,.224,.005));low=L(G,(-.085,.030,.168),(.090,.040,.158));out=L(K,(.000,.022,.168),(-.078,.048,.088))          # low, out: the claws pass under his chin, never in front of the mouth
        d=keys(T,(7.99,O),(8.20,O),(8.46,W),(8.68,wider),(8.89,G),(9.01,low,'line'),(9.12,H),(9.245,X,'hit'),(9.345,H),(9.41,{**out,'gaze':A([-.2,-.4]),'lean':.16},'line'),(9.49,K,'out'),(9.58,K),(9.70,{**K,'smile':-.6,'gaze':A([.05,-.9])}))
        d['feet']=d['feet']+A([[0,.006,.020],[0,-.006,-.020]])*math.sin(6.6*T)*ss(8.15,8.4,T)*(1-.7*ss(8.95,9.1,T))          # his legs dangle
        yw=s.face+keys(T,(7.99,-.75),(8.5,-.55),(9.3,.12),(9.68,.25));d['tilt']=d['tilt']+keys(T,(7.99,-.18),(8.6,-.10),(9.3,.12),(9.68,.08));return posed(alive(d,T,.5,.25),s.place(T),yw)
    def birdy(s,T):
        """looks up at him, thinks nothing of it, and takes one step down behind the top"""
        if T>8.56:return None
        a=s.bird;b=a-BRIGHT*.27+LEFT*.05;b[1]=s.y(b[0],b[2]);q=Q.hop(T,8.32,a,b,dur=.18,high=.012,yaw=s.face+1.15,ready=.12);f=Q.fidget(T,3.,.25,home=.3,look=.5);return s.w.bird.pose(ground=s.y,**Q.mixed(f,q,dict(stretch=.35,tilt=.12*ss(8.05,8.2,T)),look=s.him(min(T,8.3)).out((0,.18,0)),much=.8,wings=0.))
    def draw(s,T):
        w=s.w;P=s.him(T);c0=s.top;t=T-7.99
        # needles that came up with him: they float beside him, turn slowly, and keep out of the way of his eyes
        gx,gy,gz,q=s.fl;k=1-math.exp(-t/.30);x=c0+A([0,.05+.49*k,0])+LEFT*(gx*(.25+.75*k)+.02*np.sin(T*1.1+q[:,3]*6))[:,None]+A([0,1,0])*(gy*(.3+.7*k)+.02*np.sin(T*1.4+q[:,4]*6)-.03*t*q[:,5])[:,None]+BRIGHT*gz[:,None]
        fl=sticks(x,q[:,6]*6.28+(q[:,3]-.5)*3.2*t+2.*k,(q[:,7]-.5)*2.6+(q[:,4]-.5)*2.4*t,(.030+.026*q[:,5])*np.where(q[:,0]>.8,.55,1.)*ss(0,.10,t+.03),q[:,2],.45,flat=q[:,0]>.80)
        s.show(T,P,things=[s.birdy(T)],loose=[fl,needles(T,7.96,s.place(7.96)-BRIGHT*.06+A([0,.01,0]),-BRIGHT*1.3,34,seed=5,up=1.7,life=.75)],key=(P.at+BRIGHT*.80+LEFT*.45+A([0,.40,0]),s.KEY*mix(.55,1.,ss(8.05,8.9,T))),keyc=(1.15,1.02,.90),more=[(P.at-BRIGHT*.45+LEFT*x+A([0,.75,0]),.10,A([.95,.68,.38])*s.RIM,0.) for x in(-.35,.35)])
        v=ss(8.45,9.45,T);e=s.top+BRIGHT*mix(1.13,.80,v)+A([0,mix(-.28,.13,v)+.02*ss(7.9,8.6,T),0]);to=c0+LEFT*mix(.0,.05,v)+A([0,mix(.225,.545,v)+.035*ss(7.9,8.6,T),0]);return cam(e,to,50,T,near=.05)
ALL=[run,miss]
BLOW=[(7.18,.010,2.0),(7.48,.010,2.0),(7.82,.012,2.2),(7.99,.018,2.6)]          # the heavy step before the hop, two landings, the leap
