"""act 1, wood C, late afternoon gold. 0 to 23.94. he finds a patch of sun. it sinks. he sits on thin air. something follows him."""
from kit8 import *
from kit8 import _h
import contextlib
SY=.12                                         # which way he and his friend face at the seat: nearly to the camera
BLADES=(1.72,-.55)                             # where his friend's three blades stand in the first and the last picture: beside him, not behind
WAY=[(.62,2.16),(.22,2.42),(-.16,2.74),(-.50,3.16)]              # over the open needles, toward the sun
TOP=(-.30,.60)                                 # on the ant hill, just below the top, on the side that leans toward us
EARTHY=(.15,.085,.042)                         # crumbs that fall out of a wall: only earth, nothing green
def even(w):
    """the ground of the ant hill without its false pits: the map of heights fell between the needles there, and the edge of the hole fell with it"""
    if getattr(w,'even1',None) is None:
        from scipy.ndimage import median_filter,gaussian_filter
        q=np.linspace(-1.6,3.2,121);H=A([[w.y(x,z) for z in q] for x in q]);m=median_filter(H,5,mode='nearest');H=gaussian_filter(np.where(H<m-.02,m,np.minimum(H,m+.03)),.9,mode='nearest')
        def g(x,z):
            u=min(max((x+1.6)/.04,0),119.999);v=min(max((z+1.6)/.04,0),119.999);i,j=int(u),int(v);a,b=u-i,v-j;return float((H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b)
        w.even1=g
    return w.even1
class C1(Shot):
    wood,light='C','late'
    def setup(s):
        w=s.w;s.c=A([SEAT[0],w.y(*SEAT),SEAT[1]]);s.t=A([TOP[0],w.y(*TOP),TOP[1]]);s.sunny=dict(gaps=[(SEAT,0.,.36)],far=[roof(w,s.c+A([0,.06,0]),.23)])
class patch(C1):
    """a patch of gold sun. up on tiptoe in three, a wiggle down in six, and he sits. bliss"""
    name,a,b,ex='patch',0.,2.35,1.22
    def draw(s,T):
        w,c=s.w,s.c;P=dance(T,TUNE,c+A([0,.004,0]),SY,sit=True) if T>.2 else posed(alive({**STAND,'open':.55,'gaze':(-.35,.55),'lean':-.06},T),c+A([0,.004,0]),SY)
        k=ss(1.85,2.2,T);P.open=min(P.open,1-.62*k);show(w,T,P,friend=dict(x=SEAT[0],z=SEAT[1],yaw=SY,at=BLADES,floor=0.,wag=.10*math.sin(T*2.1)),key=.35,**s.sunny)
        u=T/2.35;return cam(c+mix((-.56,.48,1.92),(-.38,.43,1.52),u),c+A([.03,.125,-.05]),33,T)
def carpet(w,x,z,yaw,floor,n=900,half=.18,seed=3):
    """the needles that lie on his floor and ride up and down with it: so the ground that comes up is the same ground, and nothing changes in one picture when it is level again. rows for loose=[...]"""
    if floor>-.0035 or floor<-.16:return None
    h=w.fr.frame(x,z,yaw,half,.2);r=np.random.default_rng(seed);q=r.random((n,7));hx,hz,Y=side(h),fwd(h),h['up'];a=(q[:,0]*2-1)*half*.95;b=(q[:,1]*2-1)*half*.95;an=q[:,2]*6.283;L=.007+.012*q[:,3];th=.00035+.00035*q[:,4];d=np.cos(an)[:,None]*hx+np.sin(an)[:,None]*hz+Y*((q[:,5]-.5)*.22)[:,None];d/=np.linalg.norm(d,axis=1,keepdims=True);e=np.cross(Y,d);e/=np.linalg.norm(e,axis=1,keepdims=True);u=np.cross(d,e);g=A([w.y(*p)-w.y(x,z) for p in (h['c']+a[:,None]*hx+b[:,None]*hz)[:,[0,2]]]);flat=a[:,None]*hx+b[:,None]*hz;k=ss(-.05,-.004,floor);top=flat+h['c'];top[:,1]=top[:,1]*(1-k)+(h['c'][1]+g)*k
    o=np.zeros((n,20),np.float32);o[:,:3]=top+Y*(floor+.0035+.004*q[:,4])[:,None];o[:,3:6]=d*L[:,None];o[:,6:9]=u*th[:,None];o[:,9:12]=e*(th*1.3)[:,None];o[:,12:15]=(A([.085,.045,.016])*(1-q[:,6:7])+A([.24,.145,.045])*q[:,6:7])*(.6+.7*q[:,5:6])*(.10+.90*math.exp(-max(-floor-.012,0)/.06));o[:,18]=.55;return o
def reach(T,t0,t1,wide=.150,z=.172,y=.220):
    """both hands come up from below the edge and hook over it beside his eyes. below at t0, over the edge just before t1, down on it at t1. for HANG"""
    m=t0+(t1-t0)*.62;return keys(T,(t0,A(_h(wide-.012,y-.135,.082))),(m,A(_h(wide,y+.020,.128))),(t1,A(_h(wide,y,z)),'hit'))
class sinks(C1):
    """the ground sinks one step, and another. his toes tap on. he has not noticed. then he has"""
    name,a,b,ex='sinks',2.35,6.67,1.22;LAMP=(1.7,1.42,1.18);LAMPAT=(.16,.30,.66)      # the light on him after he has climbed out into the shadow: low and well in front of him
    LID=.77                                    # he looks down and we look down on him: with his eyes wide open the bare white tops of the balls showed above their rims. this much lid lies exactly on them, and nothing of the eye itself is covered
    OUT=(-.27,-.21)                            # where he lands when he has climbed out: behind the left corner, so that the square lies open in front of him
    def greet(s,T):
        """the three blades duck away while he climbs out. as soon as the ground is whole they stand up, and bend over to him, one after the other: here we meet his friend"""
        a=mix(-.437,math.pi,ss(6.06,6.28,T));X=A([math.cos(SY),0,-math.sin(SY)]);Z=A([math.sin(SY),0,math.cos(SY)])          # which way they lean: away from him, round over the front, toward him
        return dict(fall=X*math.cos(a)+Z*math.sin(a),droop=[.55*x*ss(5.0,5.3,T)*(1-ss(5.98,6.18,T))+.27*ss(6.18+.04*j,6.42+.04*j,T) for j,x in enumerate((1,.8,.6))])
    def draw(s,T):
        w,c=s.w,s.c;fl=keys(T,(2.35,-.0),(2.56,-.055,'out'),(2.69,-.055),(2.92,-.112,'out'),(5.34,-.112),(5.50,-.165,'out'),(5.70,-.165),(6.03,0.));h=w.fr.frame(*SEAT,SY,deep=.2)          # the ground comes up again in a third of a second, slowly enough to be seen, and is level when he pats it
        d=keys(T,(2.35,{**SIT,'open':.38}),(2.52,{**SIT,'open':.38,'squash':.94,'spike':.9}),(2.75,{**SIT,'open':.4}),(2.98,{**SIT,'open':.4,'squash':.95,'spike':.85}),(3.55,{**SIT,'open':.36,'tilt':.06}),(3.80,{**SIT,'open':.95}),(4.05,{**SIT,'gaze':(-.85,.05),'yaw':0.,'tilt':.03}),(4.38,{**SIT,'gaze':(.85,.05),'tilt':-.03}),(4.62,{**SIT,'gaze':(.1,-.9),'lean':.06}),(4.84,{**SIT,'open':1.,'spike':1.25,'squash':1.0}))
        base=c+A([0,.004+max(fl,-.112),0]);claws=None;P=posed(alive(d,T,.6),base,SY)
        if T>4.68:P=meld(P,hanging(h,alive({**HANG,'hands':reach(T,4.72,4.92),'spike':1.2},T,.4),deep=.120-.02*ss(5.2,5.36,T)),ss(4.70,4.86,T));up=ss(4.66,4.76,T);claws=[.80*up*v for v in tick(T,[4.92,4.99,5.05,5.16,5.23,5.31])]
        if T>5.30:
            u=min(max(T-5.36,0.)/.34,1);a0=h['c']+fwd(h)*.05-A([0,.13,0]);a1=c+A([s.OUT[0],0,s.OUT[1]]);a1[1]=w.y(a1[0],a1[2]);at=mix(a0,a1,ss(0,1,u));at[1]=a0[1]+(a1[1]-a0[1])*u+.17*4*u*(1-u)*.8
            lift=.060*(1-max(math.exp(-((T-t)/(.040 if T<t else .055))**2) for t in(6.02,6.20,6.38)))
            q=keys(T,(5.36,UP),(5.70,{**CROUCH,'yaw':.62,'open':s.LID}),(5.86,{**CROUCH,'open':s.LID,'yaw':.70,'gaze':(.2,-.5),'smile':.0}),(6.45,{**CROUCH,'open':s.LID,'yaw':.66,'gaze':(.2,-.5),'smile':-.6}),(6.62,{**STAND,'yaw':.10,'gaze':(.1,.25),'tilt':.10,'smile':-.6,'spike':1.}));q['hands']=A([q['hands'][0],mix(q['hands'][1],(.105,.028+lift,.205),ss(5.72,5.9,T)*(1-ss(6.42,6.58,T)))]);P=meld(P,posed(alive(q,T,.6),at,SY+q['yaw']*ss(5.4,5.68,T),look=c if 5.7<T<6.5 else None),ss(5.30,5.42,T))
        out=ss(5.40,5.72,T);lk=ss(4.6,4.8,T)*(1-ss(5.34,5.5,T))         # a little light on the hand that lies in his own shadow
        show(w,T,P,claws=claws if T<5.42 else None,friend=dict(x=SEAT[0],z=SEAT[1],yaw=SY,at=BLADES,floor=fl,wag=.10*math.sin(T*2.1)+.22*settle(T,2.35)+.22*settle(T,2.69),**s.greet(T)),loose=[crumbs(T,t,c,14,.007,.35,.5,.2,.7) for t in(2.36,2.70,6.02,6.20,6.38)]+[carpet(w,*SEAT,SY,fl)],key=.35+.35*out,more=[(c+A([.34,.24,.44]),.05,A([.050,.043,.036])*lk,0.)]*(lk>0)+[(P.at+A(s.LAMPAT),.12,A(s.LAMP)*out,0.)]*(out>0),**s.sunny)
        # one breath with `patch`: its camera runs on while the ground goes down, then we come closer. up over him when he jumps out, so that the hole is seen as a square
        k=ss(2.66,3.40,T);v=T/2.35;e,t,f=c+mix((-.56,.48,1.92),(-.38,.43,1.52),v),c+A([.03,.125,-.05]),33.;e,t,f=mix(e,c+A([-.20,.40,1.26]),k),mix(t,c+A([.0,.055,.0]),k),mix(f,37.,k)
        r=ss(5.26,5.74,T);g=ss(5.7,6.67,T);return cam(mix(e,c+mix((-.03,.93,1.10),(-.08,.86,1.08),g),r),mix(t,c+mix((-.06,.09,-.07),(-.07,.08,-.07),g),r),float(mix(f,39.,r)),T)
class runup(C1):
    """the sun has moved to the top of the ant hill. eight heavy steps, one missing, a jump, bottom first"""
    name,a,b='runup',6.67,7.99;TURN=.32             # TURN: he turns his face to us a little more while he climbs over the hill's shoulder, so that both eyes stay seen
    N=(6.67,6.83,6.99,7.18,7.48,7.68,7.82,7.99)
    def draw(s,T):
        w=s.w;n=s.N;way=getattr(s,'way',None) or Path(w,[(.72,1.30),(.44,1.13),(.12,.93),(-.16,.76)]);s.way=way;i=sum(t<=T for t in n)-1;t0=n[max(i,0)];t1=n[min(i+1,7)];u=min(max((T-t0)/max(t1-t0,.01),0),1);k=min((i+u)/6.,1.)
        at,y=way.at(k*(way.L-.02));y+=.55+s.TURN*ss(7.30,7.47,T)*(1-ss(7.58,7.76,T));trip=ss(7.24,7.33,T)*(1-ss(7.38,7.53,T));P=walk((i+u-.25*math.sin(2*math.pi*u)/(2*math.pi))*.5,at,y,stride=.15,run=.75,spike=1.15);P.lift+=.024*math.sin(math.pi*u);P.lean+=.45*trip;P.B=rot(0,P.lean,P.tilt)
        if trip>.1:P.hands=[mix(h,(sx*.16,.02,.17),trip) for h,sx in zip(P.hands,(-1,1))]
        if T>7.82:
            j=(T-7.82)/.17;a0=way.at(way.L-.05)[0];h=w.fr.frame(*TOP,.12,deep=.5);a1=s.t+A([0,.13,0]);at=mix(a0,a1,ss(0,1,j));at[1]+=.16*math.sin(math.pi*j*.75);P=posed(keys(T,(7.82,{**CROUCH,'yaw':3.0}),(7.90,{**UP,'yaw':1.8}),(7.99,{**SIT,'yaw':0.,'hands':A(_h(.150,.200,.02))})),at,None);P=posed(keys(T,(7.82,CROUCH),(7.90,UP),(7.99,{**SIT,'hands':A(_h(.150,.200,.02))})),at,mix(y,.12+0*math.pi,ss(0,1,j)) if False else y+(.12+2*math.pi-y if y>math.pi/2 else .12-y)*ss(0,1,j))
        show(w,T,P,friend=dict(x=TOP[0],z=TOP[1],yaw=.12,floor=0.,blades=False),loose=[crumbs(T,t,way.at(min(j/6.,1)*(way.L-.02))[0],12,.006,.5,.8,.06,.6,seed=j) for j,t in enumerate(n)],key=((-.75,1.35,1.75),2.2),gaps=[((.62,1.22),0.,.34),((.18,.98),0.,.30),((-.28,.55),.0,.30)])
        e=A([-.80,1.36,1.95]);return cam(mix(e,e+A([.10,.16,-.10]),(T-6.67)/1.3),mix(P.at+A([0,.12,0]),(.0,1.0,.95),.30),42,T,near=.05)
class thinair(C1):
    """no landing. he sits on nothing, very pleased with his new seat. it lifts him a little. at the very top he looks down"""
    name,a,b='thinair',7.99,9.68
    YAW,HALF=.12,.19
    def draw(s,T):
        w=s.w;old=w.fr.y;w.fr.y=even(w)                      # for this picture his friend stands on the even ground: a clean square mouth
        try:return s.ride(T)
        finally:w.fr.y=old
    def ride(s,T):
        w=s.w;h=w.fr.frame(*TOP,s.YAW,half=s.HALF,deep=.9);up=keys(T,(7.99,.13),(8.12,.085,'out'),(8.45,.12),(9.05,.165),(9.24,.190,'out'),(9.44,.190),(9.68,-.02,'hit'));k=ss(8.0,8.5,T);at=s.t+A([0,up+.012*math.sin(T*5.),.09*k])
        d=keys(T,(7.99,{**SIT,'hands':A(_h(.150,.200,.02)),'spike':1.1}),(8.18,{**SIT,'squash':.80,'spike':1.0,'pitch':-.15}),(8.42,{**SIT,'open':.42,'tilt':.09,'pitch':-.25}),(8.68,{**SIT,'open':.42,'tilt':-.09,'pitch':-.25,'hands':A(_h(.125,.030,.040))}),(8.95,{**SIT,'open':.45,'tilt':.05,'pitch':-.25,'spike':1.0}),(9.20,{**SIT,'open':.9,'pitch':-.15}),(9.27,{**SIT,'gaze':(0,-1.),'lean':.12,'open':1.}),(9.42,{**SIT,'gaze':(0,-1.),'lean':.12,'spike':1.45,'smile':-1.}),(9.55,{**FALL,'gaze':(0,.1),'pitch':-.2}),(9.68,{**FALL,'pitch':-.2}))
        P=posed(alive(d,T,.4),at,.12);show(w,T,P,friend=dict(x=TOP[0],z=TOP[1],yaw=s.YAW,half=s.HALF,floor=-.9,top=.14,lip=.012,at=(1.42,-.42),wag=.25*math.sin(T*6)*(T<9.2)),key=.5,gaps=[((-.28,.55),.0,.30)])
        r=ss(8.1,9.1,T);return cam(s.t+mix((-.34,.62,1.42),(-.14,1.0,1.16),r),s.t+mix((.02,.13,.02),(.02,.16,.02),r),36,T)
class Down(C1):
    """the earth cut open: five steps and a little room at the bottom"""
    K1=(11.67,11.83);K2=(12.66,12.82)            # he knocks: twice (the two loud ones of the four). the wall knocks: twice
    def setup(s):
        super().setup();w=s.w;s.cut=Cut(w.y,SEAT[0]-.12,SEAT[1]+.05,SY);s.R,s.P=stairs(5,-.62,step=(.185,.145),wide=.36,room=(.60,.44),tall=.40);s.far=[s.cut.open(s.R)];s.pts=[s.cut.at(u,v+.004,-.20) for u,v in s.P];s.low=s.pts[-1]
        c=s.cut;V=s.far[0][0][:,:3]-c.o;u,v,d=V@c.X,-V@c.Y,V@c.Z;k=(np.abs(v-.665)<.035)&(np.abs(d+.12)<.05)&(np.abs(u-.725)<.05);s.wall=float(u[k].mean());s.spot=c.at(s.wall,.665,-.12)          # the place on the wall where the two of them knock
    def knocker(s,T):
        """from 11.28 on: he sits up, knocks twice, takes his hand away, listens, shrugs. and the wall answers"""
        c=s.cut;Q={**SIT,'pitch':-.30,'gaze':(.9,.1),'hands':A(_h(.125,.045,.085))}
        d=keys(T,(11.28,Q),(11.66,{**Q,'tilt':-.03}),(11.90,{**Q,'tilt':-.03}),(12.14,{**Q,'tilt':-.17,'gaze':(1.,.0)}),(12.34,{**Q,'tilt':-.17,'gaze':(1.,.0)}),(12.47,{**Q,'gaze':(0,.05),'open':.72,'pitch':-.38}),(12.64,{**Q,'gaze':(0,.05),'open':.72,'pitch':-.38}),(12.74,{**Q,'gaze':(1.,.1),'spike':1.45,'pitch':-.22,'tilt':.10,'smile':-.6},'out'),(12.82,{**Q,'gaze':(1.,.1),'spike':1.3,'pitch':-.22,'tilt':.10,'smile':-1.}),(12.90,{**Q,'gaze':(1.,.1),'spike':1.5,'pitch':-.12,'tilt':.17,'smile':-1.},'out'),(13.02,{**STAND,'gaze':(0,.05),'spike':1.4,'smile':-1.}),(13.12,{**CROUCH,'spike':1.3,'gaze':(-.4,.5)}),(13.30,{**UP,'gaze':(-.5,.6)},'hit'))
        at=s.low+c.X*keys(T,(11.28,.0),(11.62,.062),(12.64,.062),(12.76,.020,'out'),(12.84,.020),(12.94,-.010,'out'))+A([0,keys(T,(13.12,0.),(13.30,.24,'line')),0])-c.X*keys(T,(13.12,0.),(13.30,.16,'line'));P=posed(alive(d,T,.5),at,SY+keys(T,(11.28,.20),(11.6,.34),(12.34,.34),(12.5,.16),(12.64,.16),(12.76,.30),(12.95,.30),(13.1,.1)))
        r=ss(11.36,11.60,T)*(1-ss(11.93,12.14,T))
        if r>0:
            touch=max(math.exp(-((T-t)/(.036 if T<t else .040))**2) for t in s.K1);far=s.spot-c.X*(.040+.060*(1-touch))+c.Z*.055*(1-touch)-A([0,.012*(1-touch),0]);P.hands=[P.hands[0],mix(P.hands[1],(far-P.at)@P.R/P.size**2,r)]
        return P
    def answer(s,T):
        """a small square of the wall comes out to him, twice, and goes back"""
        w,c=s.w,s.cut;out=max(k*ss(t-.055,t+.012,T)*(math.exp(-max(T-t-.012,0)/.085)) for t,k in zip(s.K2,(.062,.085)))+.010*ss(12.7,12.82,T)*(1-ss(12.95,13.2,T))
        if out<.002:return []
        n=-c.X;x=c.Z*.060;z=np.cross(x/.060,n)*.060;h=dict(c=s.spot+c.X*.012,x=x,z=z,up=n,half=.060,deep=.1,y=n*.05);v,f=w.fr.column(h,out+.012);q=v[:,:3]-h['c'];top=(v[:,3:6]@n)>.9;b=v[:,6:9].mean(1,keepdims=True)*np.where(top,.95,1.)[:,None];v[:,6:9]=b*A([1.25,.88,.58]);v[top,9]=q[top]@c.Z/.8+.3;v[top,10]=q[top,1]/.8;return [(v,f)]
    def dust(s,T):
        g=float(s.low[1]);return [crumbs(T,t,s.spot-s.cut.X*.02,7,.008,.22,.22,.03,.6,seed=j+31,ground=g,col=EARTHY) for j,t in enumerate(s.K1)]+[crumbs(T,t,s.spot-s.cut.X*.05-A([0,.03,0]),12,.011,.34,.35,.05,.7,seed=j,ground=g,col=EARTHY) for j,t in enumerate(s.K2)]+[crumbs(T,t,s.cut.at(.52,.47,-.1),5,.008,.15,.0,.10,.8,seed=j+9,ground=g,col=EARTHY) for j,t in enumerate(s.K2)]
class down(Down):
    """down the earth stairs on his bottom, five bumps, and he lies at the bottom"""
    name,a,b='down',9.68,11.67
    N=(9.68,9.84,9.99,10.17,10.33,10.67);V0=-.22                       # V0: the camera starts a little above the ground, so that his eyes are seen when he goes in
    def draw(s,T):
        w,c=s.w,s.cut;p,i,u,h=bumps(T,s.N,s.pts,.05);b=SY+.55;F={**SIT,'feet':A(_h(.112,-.062,.088))}          # lying down with his legs wide apart, so that no claw stands before his mouth
        d=keys(T,(9.68,{**SIT,'hands':A(_h(.150,.200,.02)),'spike':1.3,'smile':-.6}),(10.36,{**SIT,'hands':A(_h(.150,.220,.02)),'spike':1.35,'smile':-.6}),(10.67,{**F,'pitch':-.72,'spike':1.,'squash':.80,'hands':A(_h(.170,.140,.02))},'hit'),(10.9,{**F,'pitch':-.66,'spike':.6,'hands':A(_h(.160,.050,.05)),'open':.75}),(11.30,{**F,'pitch':-.62,'spike':.6,'hands':A(_h(.160,.050,.05)),'open':.85,'gaze':(.3,.3)}),(11.55,{**F,'pitch':-.60,'hands':A(_h(.150,.060,.06)),'gaze':(.9,.1)}));d['squash']*=1-.20*h;d['tilt']+=.16*(-1)**i*(1-u)*(i<5)
        P=meld(posed(alive(d,T,.5),p,b-.35*ss(10.4,10.67,T)),s.knocker(T),ss(11.30,11.62,T));u=ss(9.68,10.67,T)
        show(w,T,P,far=s.far,cut=c,loose=[crumbs(T,t,s.pts[j],12,.010,.35,.55,.10,.7,seed=j) for j,t in enumerate(s.N)]+s.dust(T),key=None,more=s.lamps(P,u),gaps=[(SEAT,0.,.6)])
        return cam(c.at(*mix((-.50,s.V0),(.14,.50),u),mix(1.38,1.02,u)),c.at(*mix((-.32,.20),(.30,.70),u),-.1),46,T)
    def lamps(s,P,u=1.):return under(s.w,s.cut,1.15)+[(P.at+A([-.05,.30,.55]),.12,A([.13,.105,.085])*(1-.5*u),0)]
class knock(Down):
    """he knocks on the wall, politely, twice. he takes his hand away and waits. one second later the wall knocks back"""
    name,a,b='knock',11.67,13.30
    def draw(s,T):
        w,c=s.w,s.cut;P=s.knocker(T);bk=max(fall(T,t,.09) for t in s.K2)
        show(w,T,P,far=([moved(s.far[0],c.X*.005*bk*math.sin(T*170))] if bk>.05 else s.far)+s.answer(T),cut=c,loose=[crumbs(T,10.67,s.pts[5],12,.010,.35,.55,.10,.7,seed=5)]+s.dust(T),key=None,more=down.lamps(s,P),gaps=[(SEAT,0.,.6)])
        k=.004*bk*math.sin(T*150);u=ss(11.72,12.55,T);return cam(c.at(*mix((.14,.50+k),(-.02,.56+k),u),mix(1.02,.84,u)),c.at(*mix((.30,.70),(.45,.725+k),u),mix(-.1,-.15,u)),mix(46.,44.,u),T)          # no cut at 11.67: it is the same camera, coming closer
class tiptoe(C1):
    """he tiptoes away, long, long, short. behind him the piece of ground comes along with the same limp. we see it. he does not"""
    name,a,b='tiptoe',13.30,15.94
    def setup(s):super().setup();s.way=Path(s.w,WAY);s.d0=.52
    def draw(s,T):
        w=s.w;P,d=limping(T,13.30,s.way,length=.066,d0=s.d0,hands=_h(.150,.120,.035),spike=1.05);P.lift+=.018;P.gaze=(.15+.25*math.sin(T*1.7),.05);T2=T-.17;_,d2=limping(T2,13.30-.17,s.way,length=.066,d0=s.d0-.52);x,y=s.way.at(d2);b=bob(T2);nod=.22*b
        cu=.0+.015*ss(14.0,15.9,T);show(w,T,P,friend=dict(x=x[0],z=x[2],yaw=y,floor=-.20,lean=.9,droop=[.18*b]*3,wag=.2*math.sin(math.pi*limp(T2)*2),cubes=.015 if T>14. else 0.),loose=[crumbs(T,t,x+A([0,.01,0]),5,.012,.35,.45,.18,.9,seed=int(t*10)) for t in STEPS if 14.2<t<=T and T-t<1.4],key=.4,gaps=[((-.05,2.7),0.,.75)])
        m=mix(P.at,x,.42);return cam(m+A([-.34,.50,1.50]),m+A([.02,.05,0]),40,T)
@contextlib.contextmanager
def drawn_in(w,g):
    """for one picture each of the six hand claws is only g long (0 hidden in the fur, 1 all of it), like a cat's. left hand, then right hand"""
    V=w.him.V0;old=[];i=0
    for kind,_,_,sl,o,_ in w.him.cl:
        if kind!='arm':continue
        old.append((sl,V[sl,:3].copy()));V[sl,:3]=o+(V[sl,:3]-o)*max(g[i],.02);i+=1
    try:yield
    finally:
        for sl,v in old:V[sl,:3]=v
class first(C1):
    """the first real fall: it is under him. down to the chin. a foot slaps too early, the floor drops away, and six claws catch the edge, one by one"""
    name,a,b='first',15.94,18.64
    LEN,HOOK=.85,(.80,.60)                           # how long a claw is when it slaps down; how far it bends down over the edge (his arms still come up steeply from below, so a straight claw would stand up like a needle)
    PAWAT,PAW=(-.14,.16,.42),(.15,.128,.105)     # a little light on the left paw, which lies in its own shadow
    TICKS=(16.94,17.05,17.10,17.16,17.23,17.31)        # left, right, left, right, left, right
    def setup(s):super().setup();s.p=(.42,2.80);s.y=.25;s.g=A([s.p[0],s.w.y(*s.p),s.p[1]])
    def catch(s,T):
        """where his two hands are, how far each claw is lifted and how far it is out. a dark paw comes up over the edge, then claw after claw shoots out and slaps down toward us, each on its tick"""
        L=reach(T,16.72,16.94,.146,.176,.222)[0];R_=reach(T,16.83,17.05,.138,.176,.222)[1];lift=[0.]*6;out=[1.]*6
        for k,t in enumerate(s.TICKS):i=(0,3,1,4,2,5)[k];dn=ss(t-.050,t+.008,T);lift[i]=ss(16.52,16.66,T)*(1-dn)-s.HOOK[i//3]*dn*(1-ss(17.26,17.46,T));out[i]=.55*ss(t-.105,t-.035,T)+(s.LEN-.55)*ss(t-.040,t+.020,T)+(1-s.LEN)*ss(17.30,17.46,T)          # short while it is up, longer when it slaps down
        return A([L,R_]),lift,out
    def draw(s,T):
        w=s.w;h=w.fr.frame(*s.p,s.y,deep=.5);fl=keys(T,(15.94,-.0),(16.06,-.13,'out'),(16.48,-.13),(16.62,-.62,'out'));cl=None;grown=[1.]*6
        if T<16.64:
            y=keys(T,(15.94,.0),(16.06,-.125,'out'),(16.48,-.125),(16.62,-.30,'hit'));d=keys(T,(15.94,{**STAND,'spike':1.1}),(16.04,{**STAND,'spike':1.35,'squash':1.05,'hands':A(_h(.160,.215,.05))}),(16.22,{**STAND,'hands':A(_h(.165,.150,.07)),'squash':.92}),(16.42,{**STAND,'hands':A(_h(.165,.150,.07)),'gaze':(.2,-.6)}),(16.62,{**STAND,'hands':A(_h(.150,.135,.085)),'gaze':(0,.1),'spike':1.3}));P=posed(alive(d,T,.4),h['c']+A([0,y,0]),s.y)
        if T>16.48:
            dp=keys(T,(16.60,.30),(17.02,.235),(17.24,.215),(17.46,.112,'out'),(18.45,.108),(18.64,.07));hd,cl,grown=s.catch(T);H={**HANG,'hands':hd};q=keys(T,(16.5,{**H,'spike':1.35}),(17.4,H),(17.75,{**H,'gaze':(-.8,.1)}),(18.1,{**H,'gaze':(.8,.1)}),(18.3,{**H,'gaze':(0,.2)}));H_=hanging(h,alive(q,T,.6),dp,sway=.05*math.sin(T*6)*fall(T,16.6,.5)*ss(16.6,16.9,T));P=meld(P,H_,ss(16.50,16.64,T)) if T<16.64 else H_
        r=pulse(T,[(15.94,1.)],.62);E=crushed(w,h['c'],r,1);grown=[max(x,1-ss(16.50,16.58,T)) for x in grown]
        with drawn_in(w,grown):show(w,T,P,claws=cl,friend=dict(x=s.p[0],z=s.p[1],yaw=s.y,floor=min(fl,-.005),wag=.5*settle(T,15.94),cubes=.015),crush=E,loose=[crumbs(T,15.94,h['c'],70,.017,1.0,1.7,.2,1.0),crumbs(T,16.52,h['c'],16,.012,.3,.4,.13,.7,ground=h['c'][1]-.6)],key=.6,more=[(s.g+A([-.22,.30,.62]),.08,A([.062,.053,.044])*ss(16.7,16.9,T),0.),(s.g+A(s.PAWAT),.05,A(s.PAW)*ss(16.72,16.90,T)*(1-ss(17.4,17.8,T)),0.)]*(T>16.7),gaps=[(s.p,0.,.42)])
        k=.012*settle(T,15.94);u=ss(16.4,17.3,T);v=ss(16.45,16.80,T)*(1-ss(17.15,17.70,T));return cam(s.g+mix((-.10,.42+k,1.35),(-.06,.36,1.02),u)+A([0,.17*v,.02*v]),s.g+mix((.0,.10+k,0),(.0,.035,.03),u)-A([0,.02*v,-.02*v]),38,T)
class innocent(C1):
    """plop, flat beside the hole. slap: he looks round. it is level and plays innocent, three blades of grass on plain ground. he tiptoes on, and it opens and slides after him"""
    name,a,b='innocent',18.64,20.94
    PHI,HIGH,KEY=.66,.52,13.                                            # seen from the other side: the camera stands to the right in front
    def setup(s):super().setup();s.way=Path(s.w,[(-.10,2.60),(.21,2.73),(.54,2.90),(.90,3.12)])
    def draw(s,T):
        w=s.w;d1=.34;L=.070;q=A([math.sin(s.PHI),0,math.cos(s.PHI)]);r=A([q[2],0,-q[0]])
        W,go=limping(T,19.66,s.way,length=L,d0=d1,hands=_h(.150,.120,.035),spike=1.05) if T>19.66 else (walk(limp(19.66),s.way.at(d1)[0],s.way.at(d1)[1],stride=L*1.24,hands=_h(.150,.120,.035),spike=1.05),d1);W.lift+=.018*ss(19.5,19.8,T);W.gaze=(.15+.25*math.sin(T*1.7),.05)
        go2=d1 if T<19.80 else limping(T-.14,19.66,s.way,length=L,d0=d1)[1];go2=mix(d1,go2,ss(19.70,20.0,T))
        a=s.way.at(d1)[0];off=keys(T,(19.70,A([-.05,.335])),(20.50,A([-.205,.262])));s.x0=a+A([-.05,0,.335]);x=s.way.xz(float(go2))+off;x=A([x[0],w.y(*x),x[1]]);to=math.atan2(x[0]-a[0],x[2]-a[2])
        yw=keys(T,(18.64,.95),(18.84,.95),(19.04,to+.14),(19.40,to+.14),(19.64,s.way.at(d1)[1]))
        d=keys(T,(18.64,{**SIT,'squash':.70,'hands':A(_h(.165,.030,.075)),'spike':1.3,'open':.45}),(18.70,{**SIT,'squash':.64,'hands':A(_h(.170,.020,.075)),'spike':1.3,'open':.35},'out'),(18.86,{**SIT,'squash':.96,'open':.9}),(19.04,{**SIT,'gaze':(0,-.4),'spike':1.2}),(19.20,{**SIT,'gaze':(0,-.4),'lean':.16,'tilt':.0}),(19.38,{**SIT,'gaze':(0,-.4),'lean':.16,'tilt':.13}),(19.60,{**STAND,'spike':1.05,'hands':A(_h(.150,.120,.035))}))
        P=posed(alive(d,T,.5),a+A([0,.004+.04*max(1-(T-18.62)/.05,0),0]),yw,look=x+A([0,.05,0]) if 18.9<T<19.5 else None,much=ss(18.90,19.04,T)*(1-ss(19.36,19.48,T)));P=meld(P,W,ss(19.50,19.72,T)) if T<19.72 else W
        fl=keys(T,(18.64,-.20),(18.74,-.20),(18.94,0.,'hit'),(19.46,0.),(19.72,-.20),(20.52,-.20),(20.76,0.,'hit'));up=ss(18.90,19.00,T)*(1-ss(19.50,19.66,T))+ss(20.74,20.84,T);mv=ss(19.66,19.85,T)*(1-ss(20.45,20.7,T))
        show(w,T,P,friend=dict(x=x[0],z=x[2],yaw=.25,floor=fl,at=(-1.16,-.35),lean=.9*mv,cubes=.015 if fl<-.02 else 0.,wag=.12*math.sin(T*2)*(1-mv)+.30*mv*math.sin(T*13)+.30*settle(T,18.97),droop=[(1-up)*k for k in(.44,.36,.28)]),loose=[crumbs(T,18.64,a,22,.010,.6,.7,.13,.7)]+[crumbs(T,t,x,4,.010,.3,.35,.16,.8,seed=int(t*20)) for t in A([18.80,18.88,18.94,19.70,19.80,19.90,20.0,20.1,20.2,20.3])]+[carpet(w,x[0],x[2],.25,fl)],key=(P.at+q*.60+r*.16+A([0,.44,0]),s.KEY),keyc=(1.2,1.0,.85),gaps=[((.45,2.95),0.,.75)])
        ds=keys(T,(19.60,0.),(21.0,L*4.,'line'));m=mix(a,s.x0,.50)+(s.way.at(d1+.3)[0]-a)/.3*ds;return cam(m+q*mix(1.34,1.24,ss(18.64,20.9,T))+A([0,s.HIGH,0]),m+A([0,mix(.085,.120,ss(19.45,19.85,T)),0]),40,T)
def shade(w,h,k=1.,far=2.2):
    """a leaf up toward the sun whose shadow lies exactly on the mouth h of his friend: the hole stays a dark square, and everything round it stays in the sun. k: how much of the mouth. goes into show(far=[...])"""
    if k<.02:return None
    d=A(list(w.S.sun));o=h['c']+d*far;P=A([o+h['x']*a*k+h['z']*b*k for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]);V=np.zeros((4,12),np.float32);V[:,:3]=P;V[:,3:6]=d;V[:,6:9]=[.05,.08,.02];V[:,9]=.9;return V,A([[0,1,2],[0,2,3]]).astype(np.uint32)
class airwalk(C1):
    """he spins again, and now it is nowhere. it is under him. he walks a whole second on thin air, looking for it, and never finds out"""
    name,a,b='airwalk',20.94,23.94
    def setup(s):super().setup();s.p=(.60,2.86);s.g=A([s.p[0],s.w.y(*s.p),s.p[1]]);s.y=.35
    def draw(s,T):
        w=s.w;air=ss(20.95,21.12,T)*(1-ss(21.80,21.95,T));fl=keys(T,(20.92,-.04),(21.12,-.60,'line'),(21.76,-.60),(21.94,.0,'hit'));wide=_h(.195,.165,.015)
        q=keys(T,(20.94,{**STAND,'yaw':0.}),(21.08,{**STAND,'yaw':-.70,'gaze':(-.7,-.05),'hands':A(wide),'spike':1.1}),(21.34,{**STAND,'yaw':-.75,'gaze':(-.9,-.05),'hands':A(wide),'spike':1.1}),(21.54,{**STAND,'yaw':.30,'gaze':(.8,-.05),'hands':A(wide),'spike':1.1}),(21.80,{**STAND,'yaw':.35,'gaze':(.8,-.1),'hands':A(wide),'spike':1.1}),(21.94,{**STAND,'yaw':.30,'gaze':(.7,-.2),'squash':.90},'hit'),(22.35,{**STAND,'yaw':.1,'gaze':(0,.1),'tilt':.12}),(22.75,{**STAND,'yaw':.0,'tilt':.12,'hands':[(-.125,.035,.085),(.070,.235,.120)]}),(23.35,{**STAND,'tilt':-.05}),(23.60,{**STAND,'tilt':-.03,'gaze':(-.35,.75)}),(23.80,{**CROUCH,'squash':.84,'gaze':(-.35,.75)}),(23.94,{**STAND,'gaze':(-.35,.75)}))
        P=posed(alive(q,T),s.g+A([0,.006+(.088+.010*math.sin(T*9))*air,0]),s.y+q['yaw'])
        if air>0:
            f=T*2.6*2*math.pi;P.feet=[mix(b,A([sd*.070,-.012+.034*max(math.cos(f+o),-.2),.030+.070*math.sin(f+o)]),air) for b,sd,o in zip(P.feet,(-1,1),(0.,math.pi))];P.hands=[h+A([0,.018*math.sin(f+o),.022*math.cos(f+o)])*air for h,o in zip(P.hands,(math.pi,0.))]
        show(w,T,P,friend=dict(x=s.p[0],z=s.p[1],yaw=.12,half=.24,at=(1.16,-.05),floor=fl,cubes=.015 if fl<-.02 else 0.,look=P.at+A([0,.16,0]) if T>22.3 else None,wag=.12*math.sin(T*2.4)+.35*ss(22.0,22.2,T)*(1-ss(22.5,23.2,T))*math.sin(T*13)),loose=[crumbs(T,20.95,s.g,20,.014,.3,.7,.2,.8,ground=s.g[1]-.6),crumbs(T,21.94,s.g,14,.009,.4,.4,.15,.6),carpet(w,*s.p,.12,fl,half=.24)],crush=[],far=[shade(w,w.fr.frame(*s.p,.12,.24,.5),.98*(1-ss(21.86,21.98,T)))],key=.6,gaps=[(s.p,0.,.42)])
        v=ss(21.80,22.40,T);return cam(s.g+mix((-.12,.98,1.26),(-.04,.44,1.22),v),s.g+mix((.02,.125,.02),(.05,.09,.0),v),mix(40.,38.,v),T)
ALL=[patch,sinks,runup,thinair,down,knock,tiptoe,first,innocent,airwalk]
