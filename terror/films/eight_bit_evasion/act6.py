"""act 6, wood C, moonlight, then the first sun. 95.95 to 111.95. the diving game: higher every time. then he sees the first bit of sun, much too far up, and the ground carries him to it."""
from kit8 import *
from kit8 import _h
from giant import Tower
import kit8 as K8
SHEAR=pit.frame(A([.74,9.,1.93]),0.,.13,.01);SHEAR['top']=SHEAR['cubetop']=0.   # garden shears: a 'hole' high in the air takes away the plants that are rooted under it (one big rosette, as green as the three blades) and leaves the ground whole
def show(w,T,him=None,friend=None,**k):K8.show(w,T,him,friend={'cut':[SHEAR],**friend},**k)
D1=(.35,2.55);D2=(.12,1.70)                    # where his friend waits: in the open needles, then at the foot of the ant hill
H1=(.02,1.17);H2=(-.29,.36)                    # halfway up the ant hill, and its very top
AIR=(.55,2.60);AY=.25;AH=1.10                  # the place in the air where the highest dive stops: just over his friend. later the tower stands here
SUNNY=A([-1.10,3.45,-1.26])                    # the first bit of sun, high on the dead tree
TAP1=(99.15,99.30,99.46,99.65,99.80);TAP2=(103.15,103.30,103.46,103.65,103.80)
def awake(W):
    """a seed for alive() with no blink inside any of these spans: in a short shot a blink takes half the picture away"""
    t=lambda k,s:(k+.25+.6*np.random.default_rng(k+int(s*10)+400).random())*2.7-s
    for n in range(81):
        s=n/30
        if all(not(a-.10<t(k,s)<b+.10) for a,b in W for k in range(int((a+s)/2.7)-1,int((b+s)/2.7)+2)):return s
    return 0.
def stones(t,nb=None):
    """two pale stones side by side on a block of the tower look like a face, and his friend has none: one of each pair goes back into the earth"""
    from terror import _ball
    nb=len(_ball(A([0,0,0]),.05,A([1.,1.,1.]),.55,0,10)[0]);B=[]
    for v,f in t.block:
        v=v.copy()
        for sd in range(4):
            o=[sd*(46*46+9*nb+13*72)+46*46+i*nb for i in range(9)];c=[v[a:a+nb,:3].mean(0) for a in o];gone=set()
            for i in range(9):
                for j in range(i):
                    if j not in gone and i not in gone and np.linalg.norm(c[i]-c[j])<.24:gone.add(i);v[o[i]:o[i]+nb,:3]=c[i]*A([.8,1,.8])+(v[o[i]:o[i]+nb,:3]-c[i])*.05
        B.append((v,f))
    t.block=B;return t
def hop(T,a,b,h,y0=0.,y1=0.):
    """up and down again like a thrown ball: leaves y0 at a, comes down on y1 at b"""
    u=min(max((T-a)/(b-a),0),1);return y0+(y1-y0)*u+4*h*u*(1-u)
def taps(T,t,up=.050,first=.17):
    """how high the toe is: down on every tap, quick on the way down"""
    if T<t[0]:u=(T-t[0]+first)/first;return up*max(0,min(u*2.2,1))*(1-max(u,0)**4)
    for a,b in zip(t,t[1:]):
        if T<b:u=(T-a)/(b-a);return up*min(u*3.2,1)**.8*(1-u**4)
    return 0.
def foot(w,P):
    """both feet stand on the ground, however steep it is"""
    for k in(0,1):q=P.out(P.feet[k]);P.feet[k]=P.feet[k]+A([0,w.y(q[0],q[2])-q[1]+max(P.feet[k][1],0),0])
    return P
def burst(T,t0,at,n,size,speed,up,to=0.,wide=.18,open_=.85,life=1.3,seed=0,ground=None):
    """like crumbs(), but nothing flies toward the lens (to: the direction the camera stands in), so that his eyes stay free"""
    t=T-t0
    if t<0 or t>life+.6:return None
    r=np.random.default_rng(seed*977+int(t0*100));q=r.random((n,8));a=to+open_+q[:,0]*(6.283-2*open_);d=np.stack([np.sin(a),0*a,np.cos(a)],1);p0=A(at,float)+d*(wide*(.45+.55*q[:,3]))[:,None];g=(p0[:,1].mean()-.004) if ground is None else ground;v=d*(speed*(.35+q[:,1]))[:,None];v[:,1]=up*(.45+.75*q[:,2])
    fl=(v[:,1]+np.sqrt(np.maximum(v[:,1]**2+2*9.8*(p0[:,1]-g),0)))/9.8;u=np.minimum(t,fl);x=p0+v*u[:,None];x[:,1]-=4.9*u*u;s=size*(.5+.8*q[:,4]**2)*ss_(-.05,.05,t+.02)*(1-ss_(life*.75,life+.5,t-q[:,5]*.2));x[:,1]+=s*.45;w=(q[:,5:8]-.5)*13*u[:,None];o=np.zeros((n,20),np.float32)
    c,z=np.cos(w),np.sin(w);X=np.stack([c[:,1]*c[:,2],c[:,1]*z[:,2],-z[:,1]],1);Z=np.stack([z[:,1],-z[:,0]*c[:,1],c[:,0]*c[:,1]],1);Y=np.cross(Z,X);Y/=np.linalg.norm(Y,axis=1,keepdims=True)+1e-9;X=np.cross(Y,Z);X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9;Z=np.cross(X,Y);h=(s*.5)[:,None]
    o[:,:3]=x;o[:,3:6]=X*h;o[:,6:9]=Y*h;o[:,9:12]=Z*h;C=np.where((q[:,6]<.30)[:,None],MOSSY,np.where((q[:,6]<.6)[:,None],EARTH,NEEDLE));o[:,12:15]=C*(.60+.7*q[:,7:8])*A([1.3,1.,.78]);o[:,18]=.75;return o[s>1e-4]
def moon(at,to,r,glow=2.6,n=72,m=22):
    """the moon: a round light far away, with its grey seas"""
    at=A(at,float);d=A(to,float)-at;d/=np.linalg.norm(d);u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);v=np.cross(u,d);an=np.linspace(0,2*np.pi,n,endpoint=False);R=np.linspace(0,1,m);a,b=(R[:,None]*np.cos(an)).ravel(),(R[:,None]*np.sin(an)).ravel();sea=0*a
    for x,y,s,k in((-.30,.35,.28,.55),(.15,.40,.20,.45),(-.42,-.05,.30,.5),(.40,.10,.17,.4),(-.10,-.30,.20,.28),(.28,-.42,.13,.3),(.05,.08,.16,.3)):sea=np.maximum(sea,k*np.exp(-(((a-x)**2+(b-y)**2)/s**2)**1.5))
    o=np.zeros((n*m,12),np.float32);o[:,:3]=at+r*(a[:,None]*u+b[:,None]*v);o[:,3:6]=d;o[:,6:9]=A([1.,.95,.82])*(1-sea)[:,None];o[:,9]=.9;o[:,10]=glow;i=(np.arange(m-1)[:,None]*n+np.arange(n)[None]).ravel();j=(np.arange(m-1)[:,None]*n+(np.arange(n)[None]+1)%n).ravel();return o,np.concatenate([np.stack([i,i+n,j],1),np.stack([j,i+n,j+n],1)]).astype(np.uint32)
def rim(P,to,k=1.,col=(.30,.45,.95)):
    """a cool light from behind him, so that his fur has an edge at night. to: where the camera is"""
    c=P.out(P.body((0,.16,0)));d=c-A(to,float);d[1]=0;d/=np.linalg.norm(d);s=np.cross(d,[0,1,0]);return [(c+d*.55+s*.40+A([0,.45,0]),.10,A(col)*.10*k,0.)]
def lit(P,k=1.):
    """moonlight on his face: from high on the left, so that the ground in front of him stays night"""
    return (P.out(P.body((0,.17,0)))+A([-.62,.92,1.00]),k*5.)
class C6(Shot):
    wood,light='C','moon'
    W=()                                     # when he must not blink (default: never in this shot)
    def __init__(s,w):s.sd=awake(s.W or [(s.a,s.b)]);super().__init__(w)
    def g(s,p,up=0.):return A([p[0],s.w.y(*p)+up,p[1]])
class dive1(C6):
    """he dives in from the edge, on purpose, rolled up like a ball. six claws. again!"""
    name,a,b='dive1',95.95,97.94;W=((95.95,96.66),(97.32,97.94))
    def draw(s,T):
        w=s.w;c=s.g(D1);Y=.12;h=w.fr.frame(*D1,Y,deep=.5);fl=keys(T,(95.95,-.03),(96.06,-.125,'out'),(96.62,-.125),(96.78,-.62,'out'));cl=None
        if T<96.70:
            y=keys(T,(95.95,.03),(96.05,-.105,'out'),(96.15,-.09),(96.34,.015,'out'),(96.46,.02),(96.60,-.12,'hit'),(96.70,-.13));B={**BALL,'pitch':.35,'spike':1.35}
            P=posed(alive(keys(T,(95.95,{**B,'pitch':-.5,'squash':.74}),(96.06,{**B,'pitch':.0,'squash':.70}),(96.16,{**CROUCH,'spike':1.3,'open':1.}),(96.34,{**UP,'gaze':(0,.1)},'out'),(96.50,{**UP,'gaze':(.4,.05),'tilt':.10}),(96.62,{**STAND,'squash':.84,'gaze':(.3,-.1),'hands':A(_h(.165,.150,.07))}),(96.70,{**HANG,'spike':1.35,'gaze':(0,.3),'hands':HANG['hands']-A([0,.010,0])})),T,.4,s.sd),h['c']+A([0,y,0]),Y)
        else:
            dp=keys(T,(96.70,.11),(96.86,.235,'out'),(97.31,.215),(97.50,.075,'out'),(97.78,.070),(97.94,.115));cl=tick(T,[96.94,97.05,97.10,97.16,97.23,97.31]);q=keys(T,(96.7,{**HANG,'spike':1.35,'gaze':(0,.4)}),(97.31,{**HANG,'gaze':(0,.3)}),(97.52,{**HANG,'gaze':(.7,.15),'tilt':.06}),(97.72,{**HANG,'gaze':(.75,.15),'tilt':.08}),(97.86,{**HANG,'gaze':(0,.15),'spike':.8}));P=hanging(h,alive(q,T,.5,s.sd),dp,sway=.06*math.sin(T*7)*fall(T,96.8,.5))
        f=lambda t:ss(t-.035,t+.01,T)*(1-ss(96.45,96.62,T));r=pulse(T,[(95.95,1.)],.85,stay=.55,heal=.9);E=crushed(w,h['c'],r,3);e=c+mix((-.34,.76,1.52),(-.24,.50,1.28),ss(96.4,97.6,T))
        show(w,T,P,claws=cl,friend=dict(x=D1[0],z=D1[1],yaw=Y,floor=fl,wag=.12*math.sin(T*2.3)+.5*settle(T,96.62)+.25*math.sin(T*16)*ss(97.45,97.6,T),droop=[.85*f(96.15),.85*f(96.21),.85*f(96.27)],cubes=.06 if T<97.0 else .03),crush=E,loose=[burst(T,95.95,h['c'],64,.085,1.3,2.9,Y-.2),burst(T,95.95,h['c'],60,.030,1.1,2.2,Y-.2,seed=3),crumbs(T,96.72,h['c'],14,.014,.3,.4,.15,.7)],key=lit(P),more=rim(P,e),eyes=.010)
        k=.016*settle(T,95.95);return cam(e+A([0,k,0]),c+mix((.02,.12+k,0),(.03,.06,0),ss(96.5,97.5,T)),39,T)
class dive12(C6):
    """up out of the hole, and the two hardest bumps of all. he comes up beaming"""
    name,a,b='dive12',97.94,98.94
    def draw(s,T):
        w=s.w;c=s.g(D1);Y=.35;h=w.fr.frame(*D1,.12,deep=.5);fl=keys(T,(97.94,-.55),(98.25,-.55),(98.43,-.02,'hit'),(98.45,-.02),(98.52,-.055,'out'),(98.62,-.03),(98.64,-.03),(98.72,-.085,'out'),(98.90,-.01));y=hop(T,97.94,98.45,.30,-.04,-.01) if T<98.45 else keys(T,(98.45,-.01),(98.51,-.045,'out'),(98.565,.075,'out'),(98.64,-.02,'hit'),(98.71,-.075,'out'),(98.85,.02,'out'),(98.94,.0))
        d=keys(T,(97.94,{**UP,'gaze':(0,.2)}),(98.14,{**UP,'hands':A(_h(.200,.210,.03)),'tilt':-.12}),(98.30,{**FALL,'smile':1.,'hands':A(_h(.200,.235,.03)),'feet':A(_h(.085,.03,.11)),'tilt':.10,'gaze':(0,.0)}),(98.45,{**SIT,'squash':1.0,'spike':1.3,'hands':A(_h(.185,.22,.03))}),(98.51,{**SIT,'squash':.66,'spike':1.4,'hands':A(_h(.185,.10,.05))},'out'),(98.57,{**SIT,'squash':1.08,'hands':A(_h(.185,.20,.03)),'spike':1.2}),(98.64,{**SIT,'squash':1.0,'spike':1.35,'hands':A(_h(.185,.24,.03))}),(98.71,{**SIT,'squash':.58,'spike':1.5,'hands':A(_h(.190,.12,.05))},'out'),(98.86,{**UP,'squash':1.12,'spike':1.2},'out'),(98.94,{**UP}))
        P=posed(alive(d,T,.4,s.sd),h['c']+A([0,y,0]),Y);r=pulse(T,[(98.45,.75),(98.64,1.)],.88,stay=.5);E=crushed(w,h['c'],r,3);e=c+mix((.60,.80,1.48),(.50,.72,1.36),(T-97.94));to=math.atan2(.6,1.5);k=.014*settle(T,98.45)+.024*settle(T,98.64)
        show(w,T,P,friend=dict(x=D1[0],z=D1[1],yaw=.12,floor=fl,wag=.6*settle(T,98.45)+.9*settle(T,98.64),cubes=.06),crush=E,loose=[burst(T,98.45,h['c'],44,.075,1.5,2.7,to),burst(T,98.64,h['c'],46,.120,1.7,3.4,to,wide=.33,seed=2),burst(T,98.64,h['c'],60,.030,1.3,2.6,to,seed=3)],key=lit(P),more=rim(P,e),eyes=.010)
        return cam(e+A([0,k,0]),c+A([.0,.19+k,0]),46,T)
class dive13(C6):
    """halfway up the ant hill he taps his toe, five times: here! come here! it hisses into place below"""
    name,a,b='dive13',98.94,99.95
    P0,TP,HZ=H1,TAP1,.25
    def setup(s):s.way=Path(s.w,[(.90,2.55),(.55,2.15),D2])
    def draw(s,T):
        w=s.w;Y=.28;n=s.TP;up=taps(T,n,.075);k=max(fall(T,t,.07) for t in n);d=keys(T,(98.94,{**STAND,'squash':.84,'spike':1.25}),(99.06,{**STAND,'gaze':(.4,-.4),'lean':.08}),(99.80,{**STAND,'gaze':(.3,-.45),'lean':.12}),(99.85,{**CROUCH,'lean':.2}),(99.95,{**UP,'pitch':.30,'gaze':(.2,-.4)},'hit'))
        d=dict(d);d['squash']*=1-.13*k;d['tilt']=d['tilt']+.05*math.sin(T*9);ft=A(d['feet']).copy();go=ss(99.82,99.95,T);ft[1]=ft[1]+A([.030,up,.020])*(1-go);d['feet']=ft;hd=A(d['hands']).copy();hd[1]=mix(hd[1],(.165,.045+up*1.7,.130),ss(99.0,99.1,T)*(1-go));d['hands']=hd;at=s.g(H1);x=s.way.at(keys(T,(98.94,.18),(99.62,s.way.L,'out')))[0]
        if go<=0:P=foot(w,posed(alive(d,T,.5,s.sd),at,Y,look=s.g(D2)))
        else:P=posed(d,at+(A([D2[0],at[1]+.17,D2[1]])-at)*A([.55,1.,.55])*go,Y)
        mv=1-ss(99.40,99.62,T);e=A([.48,.98,3.45]);show(w,T,P,friend=dict(x=x[0],z=x[2],yaw=.15,floor=-.28,lean=.9*mv,cubes=.03,wag=.35*mv*math.sin(T*15)+.25*settle(T,99.62)+.10*k,droop=[.40*mv]*3,look=P.at if T>99.5 else None),loose=[crumbs(T,t,s.way.at(keys(t,(98.94,.18),(99.62,s.way.L,'out')))[0],6,.020,.45,.6,.17,.8,seed=int(t*50)) for t in np.arange(98.95,99.6,.07)]+[crumbs(T,t,P.at+A([.1,0,.1]),4,.008,.3,.5,.03,.6,seed=j) for j,t in enumerate(n)],key=(P.at+A([-.45,.75,1.0]),9.),more=rim(P,e),eyes=.010)
        return cam(e+A([-.08,-.06,-.16])*(T-98.94),A([.13,.555,1.50]),42,T)
class dive2(C6):
    """higher, and bigger cubes. a red cap and a tuft of moss fly up with them. the cap comes down on his head"""
    name,a,b='dive2',99.95,101.95;W=((99.95,100.68),(101.22,101.95))
    def draw(s,T):
        w=s.w;c=s.g(D2);Y=.0;h=w.fr.frame(*D2,Y,deep=.5);fl=keys(T,(99.95,-.03),(100.06,-.13,'out'),(100.62,-.14),(100.78,-.62,'out'));cl=None;e=c+mix((-.10,.98,1.35),(-.06,.76,1.12),ss(100.5,101.4,T));hit=101.30
        if T<100.70:
            y=keys(T,(99.95,.03),(100.05,-.10,'out'),(100.16,-.08),(100.36,.03,'out'),(100.48,.02),(100.62,-.14,'hit'),(100.70,-.15));P=posed(alive(keys(T,(99.95,{**BALL,'pitch':.7,'squash':.74,'spike':1.35}),(100.06,{**BALL,'pitch':-.2,'squash':.70,'spike':1.4}),(100.17,{**CROUCH,'pitch':-.35,'spike':1.3}),(100.36,{**UP,'pitch':-.35,'gaze':(0,.2)},'out'),(100.52,{**UP,'pitch':-.40,'gaze':(0,.7),'tilt':-.08}),(100.62,{**STAND,'pitch':-.4,'squash':.84,'gaze':(0,.8),'hands':A(_h(.165,.150,.07))}),(100.70,{**HANG,'spike':1.3,'pitch':-.28,'gaze':(0,.8),'hands':HANG['hands']-A([0,.010,0])})),T,.4,s.sd),h['c']+A([0,y,0]),Y)
        else:
            dp=keys(T,(100.70,.11),(100.86,.225,'out'),(101.24,.205),(101.36,.070),(101.40,.085,'out'),(101.55,.062),(101.74,.085),(101.95,.020,'hit'));cl=tick(T,[100.94,101.05,101.10,101.16,101.23,101.31]);q=keys(T,(100.7,{**HANG,'spike':1.3,'gaze':(0,.8),'pitch':-.28}),(101.24,{**HANG,'gaze':(0,.8),'pitch':-.30}),(101.32,{**HANG,'gaze':(0,.4),'pitch':-.18,'squash':.86}),(101.50,{**HANG,'gaze':(0,1.),'pitch':-.22}),(101.68,{**HANG,'gaze':(-.8,-.1),'pitch':-.20,'tilt':-.05}),(101.82,{**HANG,'gaze':(0,.2),'pitch':-.22}));P=hanging(h,alive(q,T,.5,s.sd),dp,sway=.05*math.sin(T*7)*fall(T,100.8,.5))
        R=P.R@P.B;sit=P.out(P.body((0,.222,-.012)));t=T-99.97;v=4.9*(hit-99.97)+(.222-.03)/(hit-99.97);things=[]
        if T<hit:
            if t>0:p=c+A([.0,-.06,0])+(sit-c)*A([1,0,1])*min(t/(hit-99.97),1);p[1]+=v*t-4.9*t*t;near_=ss(hit-.25,hit,T);R0=rot(t*2.5,t*7.*(1-near_),.3);things.append(w.things.cap(p,R=R0 if near_<.02 else R@rot(0,(1-near_)*.9,.3*(1-near_))))
        else:
            off=ss(101.84,101.95,T);things.append(w.things.cap(sit+A([.02*off,.05*off**2,0]),R=R@rot(0,0,-.22*off)@np.diag([1+.10*fall(T,hit,.08),1-.25*fall(T,hit,.08),1+.10*fall(T,hit,.08)])))
        t2=min(T,101.65)-99.97
        if t2>0:m1=s.g((D2[0]-.36,D2[1]+.10));p=mix(c,m1,t2/1.68);p[1]=c[1]-.05+(m1[1]-c[1]+.05)*t2/1.68+4.9*1.68*t2-4.9*t2*t2;things.append(w.things.cushion(p,R=rot(.4,(1.68-t2)*5.,(1.68-t2)*2.),size=.72,squash=1-.45*fall(T,101.65,.10)*(T>=101.65)))
        f=lambda q:ss(q-.035,q+.01,T)*(1-ss(100.45,100.62,T));r=pulse(T,[(99.95,1.)],1.15,stay=.55);E=crushed(w,h['c'],r,4,wide=True)
        show(w,T,P,claws=cl,things=things,friend=dict(x=D2[0],z=D2[1],yaw=Y,floor=fl,wag=.12*math.sin(T*2.3)+.5*settle(T,100.62)+.5*settle(T,hit),droop=[.85*f(100.15),.85*f(100.21),.85*f(100.27)],cubes=.06),crush=E,loose=[burst(T,99.95,h['c'],56,.120,1.6,3.3,.0,wide=.33),burst(T,99.95,h['c'],70,.040,1.3,2.6,.0,seed=3),crumbs(T,100.72,h['c'],14,.014,.3,.4,.15,.7),crumbs(T,101.65,s.g((D2[0]-.36,D2[1]+.10)),12,.010,.4,.5,.06,.6)],key=lit(P),more=rim(P,e),eyes=.010)
        k=.02*settle(T,99.95);return cam(e+A([0,k,0]),c+A([-.02,.08+k,0]),40,T)
class dive22(C6):
    """one more, and this time it sets him down very softly"""
    name,a,b='dive22',101.95,102.94
    def setup(s):s.lie=[s.w.things.cushion(s.g((D2[0]-.36,D2[1]+.10)),.4,size=.72),s.w.things.cap(s.g((D2[0]+.44,D2[1]+.12),.0),R=rot(.3,.0,-.95))]
    def draw(s,T):
        w=s.w;c=s.g(D2);Y=-.22;h=w.fr.frame(*D2,.0,deep=.5);fl=keys(T,(101.95,-.55),(102.25,-.55),(102.43,-.06,'hit'),(102.45,-.06),(102.58,-.115,'out'),(102.64,-.112),(102.86,.060),(102.94,.058));y=hop(T,101.95,102.45,.22,.0,-.06) if T<102.45 else keys(T,(102.45,-.06),(102.58,-.110,'out'),(102.64,-.108),(102.86,.064),(102.94,.062))
        d=keys(T,(101.95,UP),(102.14,{**UP,'hands':A(_h(.21,.20,.03)),'tilt':.12}),(102.32,{**FALL,'smile':1.,'hands':A(_h(.20,.235,.03)),'feet':A(_h(.085,.03,.11)),'tilt':-.08,'gaze':(0,0)}),(102.45,{**SIT,'squash':.98,'spike':1.2,'hands':A(_h(.185,.21,.03))}),(102.56,{**SIT,'squash':.74,'spike':1.0,'hands':A(_h(.170,.09,.06))},'out'),(102.70,{**SIT,'open':.55,'spike':.8,'gaze':(.5,.1),'tilt':.06}),(102.94,{**SIT,'open':.75,'spike':.8,'gaze':(.7,.1),'tilt':.10,'hands':A(_h(.120,.035,.06))}));P=posed(alive(d,T,.5,s.sd),h['c']+A([0,y,0]),Y)
        r=pulse(T,[(102.45,1.)],.75);E=crushed(w,h['c'],r,4,wide=True);e=c+mix((-.50,.40,1.50),(-.40,.36,1.26),T-101.95);to=math.atan2(-.7,1.4);k=.014*settle(T,102.45)
        show(w,T,P,things=s.lie,friend=dict(x=D2[0],z=D2[1],yaw=.0,floor=fl,at=(1.42,-.35),wag=.5*settle(T,102.45)+.10*math.sin(T*5),look=P.at if T>102.6 else None,cubes=.06),crush=E,loose=[burst(T,102.45,h['c'],36,.075,1.3,2.3,to),burst(T,102.45,h['c'],40,.030,1.1,2.0,to,seed=3)],key=lit(P),more=rim(P,e),eyes=.010)
        return cam(e+A([0,k,0]),c+A([.05,mix(.20,.145,ss(102.2,102.7,T))+k,0]),42,T)
class dive23(C6):
    """on the very top, tiny against the big moon, he taps: here!"""
    name,a,b='dive23',102.94,103.95
    def setup(s):s.way=Path(s.w,[(-.95,1.75),(-.78,1.45),(-.58,1.12)]);s.e=A([-1.40,.66,3.40]);H=s.g(H2,.20);d=H-s.e;d=d/np.linalg.norm(d)+A([-.004,.040,0]);s.moon=moon(s.e+d/np.linalg.norm(d)*22.,s.e,2.55,.60)
    def draw(s,T):
        w=s.w;Y=-.20;n=TAP2;up=taps(T,n,.075);k=max(fall(T,t,.07) for t in n);d=keys(T,(102.94,{**STAND,'squash':.84,'spike':1.25}),(103.06,{**STAND,'gaze':(.1,-.5),'lean':.08}),(103.80,{**STAND,'gaze':(.1,-.5),'lean':.10}),(103.86,{**CROUCH,'lean':.2}),(103.95,{**UP,'hands':A(_h(.21,.22,.03)),'gaze':(0,-.4)},'hit'));d=dict(d);d['squash']*=1-.13*k;go=ss(103.83,103.95,T)
        ft=A(d['feet']).copy();ft[1]=ft[1]+A([.025,up,.040])*(1-go);d['feet']=ft;hd=A(d['hands']).copy();q=ss(103.0,103.1,T)*(1-go);hd[1]=mix(hd[1],(.175,.075+up*1.4,.110),q);hd[0]=mix(hd[0],(-.175,.12,.02),q);d['hands']=hd;at=s.g(H2);P=posed(alive(d,T,.5,s.sd),at+A([.03,.42,.35])*go,Y);P=foot(w,P) if go<=0 else P
        e=s.e;x=s.way.at(keys(T,(102.94,.10),(103.13,s.way.L,'out')))[0];mv=1-ss(103.05,103.15,T);show(w,T,P,far=[s.moon],friend=dict(x=x[0],z=x[2],yaw=-.30,floor=-.3,cubes=.03,look=P.at,top=.14,lean=.9*mv,size=1.15,droop=[.35*mv]*3,wag=.14*k+.3*settle(T,103.12)),loose=[crumbs(T,t,P.at+A([.1,0,.1]),4,.010,.3,.5,.03,.7,seed=j) for j,t in enumerate(n)],key=(P.at+A([-.45,.6,.95]),7.),more=rim(P,e,1.6),eyes=.010)
        return cam(e+A([.05,-.01,-.12])*(T-102.94),s.g(H2,.03),42,T)
def warm(k):return [(SUNNY,.12,A([9.,4.,1.3])*k,0.),(SUNNY+A([.05,.55,.0]),.12,A([5.,2.0,.6])*k,0.)]
AIRY={**STAND,'hands':A(_h(.225,.180,.020)),'feet':A(_h(.075,-.030,.005)),'spike':1.05}
class hangair(C6):
    """the highest dive stops in mid air. he hangs there on nothing. then something far up catches his eye"""
    name,a,b='hangair',103.95,104.94
    def draw(s,T):
        w=s.w;o=A([AIR[0],AH,AIR[1]]);Y=-.12;at=keys(T,(103.95,o+A([-.22,.40,-.30])),(104.10,o+A([0,-.05,0]),'line'),(104.24,o+A([0,.018,0])),(104.40,o))+A([0,.010*math.sin(T*4.4),0]);d=keys(T,(103.95,{**FEATHER,'pitch':1.15,'gaze':(0,.4)}),(104.10,{**FEATHER,'pitch':.75,'spike':1.3},'line'),(104.22,{**AIRY,'pitch':-.10,'spike':1.35,'gaze':(0,-.2)},'out'),(104.42,{**AIRY,'gaze':(.05,-1.),'lean':.14}),(104.62,{**AIRY,'gaze':(0,-.9),'lean':.12}),(104.76,{**AIRY,'gaze':(-.7,.6),'yaw':-.35,'tilt':-.08}),(104.94,{**AIRY,'gaze':(-.9,.95),'yaw':-.75,'tilt':-.10,'spike':1.2}))
        fd=.05*math.sin(T*16)*fall(T,104.10,.35);d=dict(d);d['feet']=A(d['feet'])+A([[0,0,fd],[0,0,-fd]]);P=posed(alive(d,T,.5,s.sd),at,Y+d['yaw']);e=A([.62,1.00,4.30]);show(w,T,P,friend=dict(x=AIR[0],z=AIR[1],yaw=AY,floor=-.6,cubes=.03,look=P.at,wag=.15*math.sin(T*3)),key=lit(P),more=rim(P,e)+[(P.at+A([-.75,.95,.45]),.10,A([1.6,.85,.32])*ss(104.45,104.94,T),0.)],eyes=.010)
        return cam(e+A([.03,-.03,-.13])*(T-103.95),A([.68,.93,2.6]),68,T)
class hangair2(C6):
    """he stretches toward it, six claws, one after another. much too far"""
    name,a,b='hangair2',104.94,105.95
    def draw(s,T):
        w=s.w;o=A([AIR[0],AH+.010*math.sin(T*4.4),AIR[1]]);e=A([-.10,2.35,1.35]);Y=math.atan2(e[0]-o[0],e[2]-o[2]);k=ss(104.94,105.4,T);st=keys(T,(104.94,0.),(105.32,1.),(105.62,1.12),(105.80,.55),(105.95,.35));hd=[mix((-.200,.180,.050),(-.165,.300,.120),st),mix((.200,.180,.050),(.150,.325,.120),st)]
        d={**AIRY,'pitch':-.42-.10*st,'hands':A(hd),'gaze':(0,.35),'squash':1.+.09*st,'spike':1.05,'open':1.,'tilt':.06*math.sin(T*5),'smile':keys(T,(105.45,1.),(105.80,-.5))};cl=tick(T,[104.94,105.05,105.10,105.16,105.23,105.31]);P=posed(alive(d,T,.4,s.sd),o,Y);show(w,T,P,claws=cl,long=1.25,friend=dict(x=AIR[0],z=AIR[1],yaw=AY,floor=-.6,cubes=.03,look=P.at,wag=.12*math.sin(T*3)),key=(e+A([-.25,-.10,.25]),42.*float(mix(.35,1.,k))),keyc=(1.5,.92,.45),more=rim(P,e),eyes=.006)
        return cam(e+A([-.10,.16,-.10])*ss(104.94,105.95,T),A([.55,1.07,2.6]),mix(47,51,ss(104.94,105.95,T)),T)
class hangair3(C6):
    """below, the three blades look up at him, then at the light, then at him"""
    name,a,b='hangair3',105.95,107.45
    def setup(s):s.t=stones(Tower(s.w.y,*AIR,AY));s.fr=fringe(s.t)
    def draw(s,T):
        w=s.w;o=A([AIR[0],AH+.010*math.sin(T*4.4),AIR[1]]);e=A([-.25,.65,4.02]);Y=-.45;d=keys(T,(105.95,{**AIRY,'yaw':-.75,'gaze':(-.9,.9)}),(106.55,{**AIRY,'yaw':-.75,'gaze':(-.9,.9),'hands':A([(-.215,.230,.06),(.20,.15,.02)])}),(106.95,{**AIRY,'yaw':-.60,'gaze':(-.6,.4),'hands':A(_h(.17,.10,.03)),'spike':.85}),(107.20,{**AIRY,'yaw':-.10,'gaze':(.1,-.9),'spike':.9}),(107.45,{**AIRY,'yaw':-.05,'gaze':(.0,-1.),'spike':1.25,'hands':A(_h(.21,.22,.03))}));P=posed(alive(d,T,.6,s.sd),o,Y+d['yaw'])
        lk=mix(P.at+A([0,.1,0]),SUNNY,ss(106.25,106.45,T)*(1-ss(106.72,106.92,T)));wide=ss(107.02,107.22,T);hi=keys(T,(107.14,-.35),(107.45,.64,'hit'));up=hi>.0;hf=mix(.18,.55,wide);fr=dict(x=AIR[0],z=AIR[1],yaw=AY,look=lk,at=(-1.15*.18/hf,1.20*.18/hf) if not up else (.02,.80),half=float(hf),size=1.3,wag=.12*math.sin(T*3)+.3*settle(T,106.45)+.3*settle(T,106.92),droop=[.5*wide*(1-ss(107.2,107.3,T))+1.1*ss(107.28,107.40,T)]*3)
        fr.update(dict(floor=-.6,cubes=.03 if wide<.02 else .06) if not up else dict(floor=0.,extra=max(hi,0.)+.03,only=True,cubes=.03));pit.holes([SHEAR]);show(w,T,P,far=Top.block(s,hi) if hi>.03 else [],friend=fr,crush=crushed(w,s.g(AIR),.95*ss(107.05,107.2,T),4),loose=[burst(T,107.16,s.g(AIR),60,.11,1.2,2.6,-.5,wide=.6),burst(T,107.16,s.g(AIR),70,.04,1.2,2.2,-.5,wide=.6,seed=3)],key=(o+A([-.6,.4,1.1]),2.4),more=rim(P,e)+warm(1.)+[(s.g((.15,3.25),.60),.08,(.50,.50,.42),0.)],eyes=.010)
        u=ss(105.95,107.45,T);return cam(e+A([.05,.0,-.10])*u,A([.12,.93,2.2])+A([.05,.02,0])*u,67,T)
def fringe(t,n=16000,seed=3):
    """thick moss and grass over the hanging edge of the top block, for close pictures"""
    v,f=t.block[0];k=(np.abs(v[:,9]-.85)<1e-4)&(v[:,11]==0);v=v[k];e=np.maximum(np.abs(v[:,0]),np.abs(v[:,2]))>.485;v=v[e];r=np.random.default_rng(seed);i=r.integers(len(v),size=n);N=v[i,3:6];B=v[i,:3]+r.normal(size=(n,3))*.009-N*.004;d=N*.75+r.normal(size=(n,3))*.34+A([0,.12,0]);d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,r.normal(size=(n,3)));sd/=np.linalg.norm(sd,axis=1,keepdims=True);L=r.uniform(.016,.042,n)*(1+1.6*(r.random(n)>.96));wd=r.uniform(.0016,.0036,n)[:,None];nm=np.cross(sd,d);nm*=np.sign((nm*N).sum(1))[:,None]+1e-9;o=np.zeros((n*3,12),np.float32);o[:,:3]=np.stack([B-sd*wd,B+sd*wd,B+d*L[:,None]+A([0,-.25,0])*(L**2*8)[:,None]],1).reshape(-1,3);q=nm*.5+N*.5+A([0,.2,0]);o[:,3:6]=np.repeat(q/np.linalg.norm(q,axis=1,keepdims=True),3,0);g=v[i,6:7]<v[i,7:8];o[:,6:9]=np.repeat(np.where(g,A([.085,.185,.020]),A([.17,.095,.032]))*r.uniform(.45,1.35,(n,1)),3,0);o[:,9]=.6;o[:,11]=1;return o,np.arange(n*3).reshape(-1,3).astype(np.uint32)
def high(T):
    """how far the top of the tower stands above the ground: three shoves, and a landing"""
    return keys(T,(107.45,.66),(107.55,1.10,'out'),(107.60,1.05),(107.64,1.02),(107.75,2.06,'out'),(107.80,2.00),(107.94,3.13,'out'),(108.00,3.16),(108.20,3.01),(108.45,3.06),(108.7,3.05))
class Top(C6):
    light='first'
    def setup(s):s.t=stones(Tower(s.w.y,*AIR,AY));s.fr=fringe(s.t)
    def block(s,hi,wag=0.):
        c,a=s.t.frames(hi,wag)[0];return [s.t.pose(hi,wag),moved(s.fr,c,rot(a))]
    def blades(s,T,hi,**k):
        c=s.t.top(hi,k.get('wag',0.));return dict(x=AIR[0],z=AIR[1],yaw=AY,floor=0.,extra=float(hi+.02),at=(1.55,-1.0),**k)
class shove(Top):
    """the ground comes up to him, past the grass, past the foxgloves. one, two, three"""
    name,a,b='shove',107.45,107.95
    def draw(s,T):
        w=s.w;hi=high(T);top=s.t.top(hi);k=[fall(T,t,.06) for t in(107.45,107.64,107.80)];sq=1-.30*max(k);fly=.030*max(0,math.sin(math.pi*min(max((T-107.55)/.09,0),1)))+.030*max(0,math.sin(math.pi*min(max((T-107.74)/.06,0),1)));d=keys(T,(107.45,{**SIT,'spike':1.3,'gaze':(0,-.6),'hands':A(_h(.19,.20,.03))}),(107.56,{**SIT,'spike':1.0,'hands':A(_h(.16,.05,.07)),'gaze':(0,-.3)},'out'),(107.70,{**SIT,'spike':.8,'hands':A(_h(.15,.03,.07)),'gaze':(0,.1)}),(107.95,{**SIT,'spike':.7,'hands':A(_h(.16,.03,.07)),'gaze':(.2,.4)}));d=dict(d);d['squash']*=sq;P=posed(d,top+A([0,fly,0]),-.05)
        lag=keys(T,(107.45,.98),(107.95,2.95,'line'));G=s.g(AIR)[1];e=A([.12,G+.50+mix(hi,lag,.30),4.10]);show(w,T,P,far=s.block(hi),friend=s.blades(T,hi,wag=.5*settle(T,107.45)+.5*settle(T,107.64)+.5*settle(T,107.80)),loose=[crumbs(T,t,top+A([0,-.05,0]),26,.030,1.3,.5,.55,.8,seed=j,ground=float(top[1]-3)) for j,t in enumerate((107.45,107.64,107.80))],key=16.,eyes=.010,gaps=[(AIR,2.9,1.0)])
        return cam(e,A([.52,G+high(T-.010)+.15,2.6]),44,T)
class tower(Top):
    """a tower of three huge mossy blocks, blue shadow below, gold above, and on top, in the only sun in the wood, he sits"""
    name,a,b='tower',107.95,109.95;W=((107.95,108.3),(109.4,109.95))
    def draw(s,T):
        w=s.w;hi=high(T);wg=.8*settle(T,107.95,down=.35,f=2.2);top=s.t.top(hi,wg);d=keys(T,(107.95,{**SIT,'squash':.70,'spike':1.2}),(108.15,{**SIT,'squash':.95}),(108.4,{**SIT,'open':.8}),(108.94,{**SIT,'open':.7,'tilt':-.08}),(109.31,{**SIT,'open':.55,'tilt':.09}),(109.9,{**SIT,'open':.5,'tilt':.0}));P=posed(alive(d,T,1.,s.sd),top+A([-.02,.035,.30]),.08);P.size=1.4;P.R=P.R*1.4;u=ss(108.25,110.1,T);G=s.g(AIR)
        show(w,T,P,far=s.block(hi,wg),friend=s.blades(T,hi,wag=wg+.12*math.sin(T*2)),loose=[crumbs(T,107.95,G+A([0,2.6,.45]),60,.05,.9,.6,.6,1.6,ground=float(G[1])),crumbs(T,107.95,G,80,.06,1.6,1.4,.65,1.6,seed=2)]+[crumbs(T,t,G+A([.45,2.4-.3*j,.35]),12,.018,.25,.2,.12,1.4,seed=5+j,ground=float(G[1])) for j,t in enumerate((108.65,108.8,109.0,109.3))],key=5.,eyes=.012,gaps=[(AIR,2.9,1.0)])
        return cam(mix((1.05,1.85,6.85),(.45,2.95,6.05),u),mix((.50,2.36,2.6),(.50,2.92,2.6),u),mix(78,58,u),T)
class beside(Top):
    """the best seat in the world. he looks beside him, to share it. nobody. it is what he is sitting on"""
    name,a,b='beside',109.95,111.95;W=((109.95,110.88),(111.18,111.95))
    def draw(s,T):
        w=s.w;hi=3.05;top=s.t.top(hi);d=keys(T,(109.95,{**SIT,'open':.50,'yaw':.30,'gaze':(.2,.3)}),(110.31,{**SIT,'open':.42,'yaw':.32,'tilt':.08,'gaze':(.2,.3)}),(110.50,{**SIT,'open':.6,'yaw':.20,'gaze':(0,.1)}),(110.66,{**SIT,'gaze':(-.9,.0),'yaw':-.42,'tilt':-.04},'hit'),(110.90,{**SIT,'gaze':(-.9,-.05),'yaw':-.46,'tilt':-.06}),(111.08,{**SIT,'gaze':(.1,.0),'yaw':.1,'smile':.6}),(111.31,{**SIT,'gaze':(.9,.0),'yaw':.46,'tilt':.05,'smile':.4},'hit'),(111.50,{**SIT,'gaze':(.9,-.05),'yaw':.50,'tilt':.06,'smile':.2}),(111.67,{**SIT,'gaze':(.1,-1.),'yaw':.08,'lean':.18,'smile':-.1},'hit'),(111.95,{**SIT,'gaze':(0,-1.),'yaw':.05,'lean':.22,'smile':-.3}));Y=-.10;P=posed(alive(d,T,1.,s.sd),top,Y+d['yaw']);G=s.g(AIR)
        show(w,T,P,far=s.block(hi),friend=s.blades(T,hi,wag=.10*math.sin(T*2),droop=[.15+.55*ss(110.2,111.8,T),.10+.55*ss(110.4,111.9,T),.20+.55*ss(110.0,111.7,T)]),loose=[crumbs(T,t,top+A([.48*(-1)**j,-.10,.30]),14,.014,.25,.25,.10,1.0,seed=5+j,ground=float(G[1])) for j,t in enumerate((109.7,110.0,110.3,110.65,110.8,111.0,111.3,111.6))],key=3.,eyes=.012,gaps=[(AIR,2.9,1.0)])
        return cam(top+mix((-.36,.46,1.50),(-.24,.37,1.27),(T-109.95)/2.),top+A([.03,.135,0]),37,T)
ALL=[dive1,dive12,dive13,dive2,dive22,dive23,hangair,hangair2,hangair3,shove,tower,beside]
BLOW=[(95.95,.05,7),(98.45,.05,7),(98.64,.07,10),(99.95,.06,9),(102.45,.04,5),(107.45,.04,6),(107.64,.05,8),(107.80,.06,10),(107.95,.05,10)]
