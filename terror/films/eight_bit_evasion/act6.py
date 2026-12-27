"""act 6, wood C, moonlight, then the first sun. 95.95 to 111.95. the diving game: higher every time. then he sees the first bit of sun, much too far up, and the ground carries him to it."""
from kit8 import *
from kit8 import _h
from giant import Tower
import kit8 as K8
SHEAR=pit.frame(A([.74,9.,1.93]),0.,.13,.01);SHEAR['top']=SHEAR['cubetop']=0.   # garden shears: a 'hole' high in the air takes away the plants that are rooted under it (one big rosette, as green as the three blades) and leaves the ground whole
def show(w,T,him=None,friend=None,things=(),**k):K8.show(w,T,him,friend={'cut':[SHEAR],**friend},things=[*things,*([laugh(him)] if him is not None and him.jaw>.03 else [])],**k)
_skin=None
def laugh(P):
    """his mouth wide open: under the red zigzag that is always there a second one goes down, and between them it is dark red. how far: P.jaw 0..1 (the body itself does nothing with jaw)"""
    global _skin
    from terror import _flesh
    if _skin is None:
        P0=Pose(spike=.85);X=np.linspace(-.060,.060,41);Y=np.linspace(.070,.165,40);t=np.linspace(.02,.12,101);G=np.stack(np.meshgrid(X,Y,t,indexing='ij'),-1).reshape(-1,3);D_=np.concatenate([_flesh(P0,g)[0] for g in np.array_split(G,8)]).reshape(41,40,101);_skin=(X,Y,t[np.abs(D_).argmin(2)])
    from scipy.ndimage import map_coordinates
    X,Y,Z=_skin;z=lambda x,y:map_coordinates(Z,[(x+.060)/.120*40,(np.clip(y,.070,.165)-.070)/.095*39],order=1,mode='nearest');n=113;x=np.linspace(-.0555,.0555,n);zz=np.abs(((x+.056)/.0187)%2-1)*2-1;up=.132+zz*.0098-P.smile*(.0125 if P.smile>0 else .0085)*(np.cos(x*40)-.2);o=(1-(x/.0560)**2)**.6;lo=up-o*(.040*P.jaw)-zz*.0110*o*min(P.jaw*2,1);V,F,b=[],[],0
    m=9;v=np.linspace(0,1,m);y=(up[:,None]*(1-v)+lo[:,None]*v);xx=np.repeat(x[:,None],m,1);q=np.stack([xx,y,z(xx,y)+.0058],-1).reshape(-1,3);a=np.zeros((n*m,12),np.float32);a[:,:3]=P.out(P.body(q));a[:,3:6]=A([0,0,1.])@P.B.T@(P.R.T/P.size);a[:,6:9]=[.030,.002,.003];a[:,9]=.9;a[:,10]=.30;i=(np.arange(n-1)[:,None]*m+np.arange(m-1)[None]).ravel();V.append(a);F.append(np.concatenate([np.stack([i,i+1,i+m],1),np.stack([i+1,i+m+1,i+m],1)]));b=n*m
    for y in(up,lo):                                       # the two red seams
        c=np.stack([x,y,z(x,y)+.0070],1);tg=np.gradient(c,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);u=np.cross(tg,A([0,0,1.]));u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(tg,u);an=np.arange(8)/8*2*np.pi;rr=.0027*np.clip(np.minimum(x+.0575,.0575-x)*120,.2,1);a=np.zeros((n*8,12),np.float32);a[:,:3]=P.out(P.body(np.stack([c+u*(np.cos(k)*rr)[:,None]+w*(np.sin(k)*rr)[:,None] for k in an],1).reshape(-1,3)));a[:,3:6]=np.stack([u*np.cos(k)+w*np.sin(k) for k in an],1).reshape(-1,3)@P.B.T@(P.R.T/P.size);a[:,6:9]=[.42,.022,.020];a[:,9]=.16;a[:,10]=.35;a[:,11]=15;i=np.arange(n-1)[:,None]*8+np.arange(8)[None];j=np.arange(n-1)[:,None]*8+(np.arange(8)[None]+1)%8;V.append(a);F.append(np.concatenate([np.stack([i.ravel(),j.ravel(),i.ravel()+8],1),np.stack([j.ravel(),j.ravel()+8,i.ravel()+8],1)])+b);b+=n*8
    return np.concatenate(V),np.concatenate(F).astype(np.uint32)
D1=(.35,2.55);D2=(.12,1.70)                    # where his friend waits: in the open needles, then at the foot of the ant hill
H1=(.02,1.17);H2=(-.29,.36)                    # halfway up the ant hill, and its very top
AIR=(.55,2.60);AY=.25;AH=1.10                  # the place in the air where the highest dive stops: just over his friend. later the tower stands here
SUNNY=A([-1.10,3.45,-1.26])                    # the first bit of sun, high on the dead tree
TAP1=(99.15,99.30,99.46,99.65,99.80);TAP2=(103.15,103.30,103.46,103.65,103.80)
BALL6={**BALL,'hands':A(_h(.150,.062,.070)),'feet':A(_h(.110,.010,.080))}      # rolled up, but his pale claws, hands and feet, stay beside him: under his mouth they look like fangs
HY=lambda T:1.235-.165*min(max((T-104.10)/3.35,0),1)+.008*math.sin(T*4.4)*(1-ss(107.1,107.45,T))      # how high he hangs in the air: he sinks all the time, a very little, like slow motion. at 107.45 the ground is just there
RUN=((104.15,0.),(104.31,.10),(104.46,.30),(104.64,.22),(104.80,-.28),(104.96,-.37),(105.15,-.33),(105.46,.38),(105.65,.33),(105.96,.03),(106.16,0.))      # and the hole runs to and fro under him: is this the place? is this? (seen from above it stops on one side of his shadow, dashes past it, stops on the other side)
def under_him(T):
    """where his friend is while he hangs in the air (x, and how fast it runs). it comes sliding from the foot of the hill"""
    x=lambda t:(AIR[0]+keys(t,*RUN)-.80*(1-ss(103.80,104.15,t)),AIR[1]-.62*(1-ss(103.80,104.13,t))-.48*keys(t,*RUN)*ss(104.80,104.96,t)*(1-ss(105.92,106.14,t)));a,b=x(T-.03),x(T+.03);p=x(T);return p,(b[0]-a[0])/.06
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
JAW=1.                                       # how far his mouth is open when he laughs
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
            y=keys(T,(95.95,.03),(96.05,-.105,'out'),(96.15,-.09),(96.34,.015,'out'),(96.46,.02),(96.60,-.12,'hit'),(96.70,-.13));B={**BALL6,'pitch':.35,'spike':1.35}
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
        w=s.w;Y=.28;n=s.TP;up=taps(T,n,.075);k=max(fall(T,t,.07) for t in n);d=keys(T,(98.94,{**STAND,'squash':.84,'spike':1.25}),(99.06,{**STAND,'gaze':(.4,-.4),'lean':.08}),(99.40,{**STAND,'gaze':(.4,-.4),'lean':.10}),(99.52,{**STAND,'gaze':(.3,-.35),'lean':.02,'jaw':JAW,'spike':1.05}),(99.80,{**STAND,'gaze':(.3,-.40),'lean':.05,'jaw':JAW,'spike':1.05}),(99.85,{**CROUCH,'lean':.2,'jaw':JAW}),(99.95,{**UP,'pitch':.30,'gaze':(.2,-.4),'jaw':JAW},'hit'))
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
            y=keys(T,(99.95,.03),(100.05,-.10,'out'),(100.16,-.08),(100.36,.03,'out'),(100.48,.02),(100.62,-.14,'hit'),(100.70,-.15));P=posed(alive(keys(T,(99.95,{**BALL6,'pitch':.7,'squash':.74,'spike':1.35}),(100.06,{**BALL6,'pitch':-.2,'squash':.70,'spike':1.4}),(100.17,{**CROUCH,'pitch':-.35,'spike':1.3}),(100.36,{**UP,'pitch':-.35,'gaze':(0,.2)},'out'),(100.52,{**UP,'pitch':-.40,'gaze':(0,.7),'tilt':-.08}),(100.62,{**STAND,'pitch':-.4,'squash':.84,'gaze':(0,.8),'hands':A(_h(.165,.150,.07))}),(100.70,{**HANG,'spike':1.3,'pitch':-.28,'gaze':(0,.8),'hands':HANG['hands']-A([0,.010,0])})),T,.4,s.sd),h['c']+A([0,y,0]),Y)
        else:
            dp=keys(T,(100.70,.11),(100.86,.180,'out'),(101.24,.176),(101.36,.070),(101.40,.085,'out'),(101.55,.062),(101.74,.085),(101.95,.020,'hit'));cl=tick(T,[100.94,101.05,101.10,101.16,101.23,101.31]);q=keys(T,(100.7,{**HANG,'spike':1.3,'gaze':(0,.8),'pitch':-.28}),(101.24,{**HANG,'gaze':(0,.8),'pitch':-.30}),(101.32,{**HANG,'gaze':(0,.4),'pitch':-.18,'squash':.86}),(101.50,{**HANG,'gaze':(0,1.),'pitch':-.22}),(101.68,{**HANG,'gaze':(-.8,-.1),'pitch':-.20,'tilt':-.05}),(101.82,{**HANG,'gaze':(0,.2),'pitch':-.22}));P=hanging(h,alive(q,T,.5,s.sd),dp,sway=.05*math.sin(T*7)*fall(T,100.8,.5))
        R=P.R@P.B;sit=P.out(P.body((0,.222,-.012)));t=T-99.97;v=4.9*(hit-99.97)+(.222-.03)/(hit-99.97);things=[]
        if T<hit:                                            # the last bit it comes down slowly, so that we see it coming
            if t>0:p=c+A([.0,-.06,0])+(sit-c)*A([1,0,1])*min(t/(hit-99.97),1);p[1]+=v*t-4.9*t*t;p=mix(p,sit+A([.30,2.1,-.10])*(hit-T),ss(100.45,100.75,T));near_=ss(hit-.25,hit,T);R0=rot(t*2.5,t*7.*(1-near_),.3);things.append(w.things.cap(p,R=R0 if near_<.02 else R@rot(0,(1-near_)*.9,.3*(1-near_))))
        else:
            off=ss(101.84,101.95,T);things.append(w.things.cap(sit+A([0,.006*off,0]),R=R@rot(0,0,-.05*off)@np.diag([1+.10*fall(T,hit,.08),1-.25*fall(T,hit,.08),1+.10*fall(T,hit,.08)])))
        t2=min(T,101.65)-99.97
        if t2>0:m1=s.g((D2[0]-.36,D2[1]+.10));p=mix(c,m1,t2/1.68);p[1]=c[1]-.05+(m1[1]-c[1]+.05)*t2/1.68+4.9*1.68*t2-4.9*t2*t2;things.append(w.things.cushion(p,R=rot(.4,(1.68-t2)*5.,(1.68-t2)*2.),size=.72,squash=1-.45*fall(T,101.65,.10)*(T>=101.65)))
        f=lambda q:ss(q-.035,q+.01,T)*(1-ss(100.45,100.62,T));r=pulse(T,[(99.95,1.)],1.15,stay=.55);E=crushed(w,h['c'],r,4,wide=True)
        show(w,T,P,claws=cl,things=things,friend=dict(x=D2[0],z=D2[1],yaw=Y,floor=fl,wag=.12*math.sin(T*2.3)+.5*settle(T,100.62)+.5*settle(T,hit),droop=[.85*f(100.15),.85*f(100.21),.85*f(100.27)],cubes=.06),crush=E,loose=[burst(T,99.95,h['c'],56,.120,1.6,3.3,.0,wide=.33),burst(T,99.95,h['c'],70,.040,1.3,2.6,.0,seed=3),crumbs(T,100.72,h['c']+A([0,0,-.16]),14,.014,.3,.4,.15,.7),crumbs(T,101.65,s.g((D2[0]-.36,D2[1]+.10)),12,.010,.4,.5,.06,.6)],key=lit(P),more=rim(P,e),eyes=.010)
        k=.02*settle(T,99.95);q=ss(100.85,101.15,T)*(1-ss(101.36,101.75,T));return cam(e+A([0,k,.06*q]),c+A([-.02,.08+k+.115*q,0]),40+13*q,T)
class dive22(C6):
    """one more, and this time it sets him down very softly"""
    name,a,b='dive22',101.95,102.94
    def setup(s):s.lie=s.w.things.cushion(s.g((D2[0]-.36,D2[1]+.10)),.4,size=.72)
    def draw(s,T):
        w=s.w;c=s.g(D2);Y=-.22;h=w.fr.frame(*D2,.0,deep=.5);fl=keys(T,(101.95,-.55),(102.25,-.55),(102.43,-.06,'hit'),(102.45,-.06),(102.58,-.115,'out'),(102.64,-.112),(102.86,.060),(102.94,.058));y=hop(T,101.95,102.45,.22,.0,-.06) if T<102.45 else keys(T,(102.45,-.06),(102.58,-.110,'out'),(102.64,-.108),(102.86,.064),(102.94,.062))
        d=keys(T,(101.95,UP),(102.14,{**UP,'hands':A(_h(.21,.20,.03)),'tilt':.12}),(102.32,{**FALL,'smile':1.,'hands':A(_h(.20,.235,.03)),'feet':A(_h(.085,.03,.11)),'tilt':-.08,'gaze':(0,0)}),(102.45,{**SIT,'squash':.98,'spike':1.2,'hands':A(_h(.185,.21,.03))}),(102.56,{**SIT,'squash':.74,'spike':1.0,'hands':A(_h(.170,.09,.06))},'out'),(102.70,{**SIT,'open':.55,'spike':.8,'gaze':(.5,.1),'tilt':.06}),(102.94,{**SIT,'open':.75,'spike':.8,'gaze':(.7,.1),'tilt':.10,'hands':A(_h(.120,.035,.06))}));P=posed(alive(d,T,.5,s.sd),h['c']+A([0,y,0]),Y)
        u=min(max((T-102.0)/.42,0),1);m=ss(0,1,u)*.35+u*.65;Rh,Rl=P.R@P.B,rot(.3,.0,-.95);U_,_,V_=np.linalg.svd(Rh*(1-m)+Rl*m+rot(0,0,-1.3)*.8*m*(1-m));t=T-102.42;p=mix(P.out(P.body((0,.222,-.012))),s.g((D2[0]+.44,D2[1]+.12)),m)+A([0,.42*u*(1-u)+(max(0.,.45*t-4.9*t*t) if t>0 else 0.),0]);cap=w.things.cap(p,R=U_@V_)
        r=pulse(T,[(102.45,1.)],.75);E=crushed(w,h['c'],r,4,wide=True);e=c+mix((-.50,.40,1.50),(-.40,.36,1.26),T-101.95);to=math.atan2(-.7,1.4);k=.014*settle(T,102.45)
        show(w,T,P,things=[s.lie,cap],friend=dict(x=D2[0],z=D2[1],yaw=.0,floor=fl,at=(1.42,-.35),wag=.5*settle(T,102.45)+.10*math.sin(T*5),look=P.at if T>102.6 else None,cubes=.06),crush=E,loose=[burst(T,102.45,h['c'],36,.075,1.3,2.3,to),burst(T,102.45,h['c'],40,.030,1.1,2.0,to,seed=3)],key=lit(P),more=rim(P,e),eyes=.010)
        return cam(e+A([0,k,0]),c+A([.05,mix(.20,.145,ss(102.2,102.7,T))+k,0]),42,T)
class dive23(C6):
    """on the very top, tiny against the big moon, he taps: here!"""
    name,a,b='dive23',102.94,103.95
    def setup(s):s.way=Path(s.w,[(-.95,1.75),(-.78,1.45),(-.58,1.12)]);s.off=Path(s.w,[(-.58,1.12),(-.42,1.52),(-.05,1.95),(.40,2.40)]);s.e=A([-1.40,.66,3.40]);H=s.g(H2,.20);d=H-s.e;d=d/np.linalg.norm(d)+A([-.004,.040,0]);s.moon=moon(s.e+d/np.linalg.norm(d)*22.,s.e,2.55,.60)
    def draw(s,T):
        w=s.w;Y=-.20;n=TAP2;up=taps(T,n,.075);k=max(fall(T,t,.07) for t in n);d=keys(T,(102.94,{**STAND,'squash':.84,'spike':1.25}),(103.06,{**STAND,'gaze':(.1,-.5),'lean':.08}),(103.50,{**STAND,'gaze':(.1,-.5),'lean':.10}),(103.66,{**STAND,'gaze':(.45,-.6),'lean':.12,'tilt':-.06}),(103.80,{**STAND,'gaze':(.45,-.5),'lean':.10}),(103.86,{**CROUCH,'lean':.2}),(103.95,{**UP,'hands':A(_h(.21,.22,.03)),'gaze':(0,-.4)},'hit'));d=dict(d);d['squash']*=1-.13*k;go=ss(103.83,103.95,T)
        ft=A(d['feet']).copy();ft[1]=ft[1]+A([.025,up,.040])*(1-go);d['feet']=ft;hd=A(d['hands']).copy();q=ss(103.0,103.1,T)*(1-go);hd[1]=mix(hd[1],(.175,.075+up*1.4,.110),q);hd[0]=mix(hd[0],(-.175,.12,.02),q);d['hands']=hd;at=s.g(H2);P=posed(alive(d,T,.5,s.sd),at+A([.03,.42,.35])*go,Y);P=foot(w,P) if go<=0 else P
        e=s.e;x=s.way.at(keys(T,(102.94,.10),(103.13,s.way.L,'out')))[0];mv=1-ss(103.05,103.15,T);go2=ss(103.46,103.60,T);x=s.off.at(keys(T,(103.48,0.),(103.93,s.off.L)))[0] if go2>0 else x;show(w,T,P,far=[s.moon],friend=dict(x=x[0],z=x[2],yaw=-.30,floor=-.3,cubes=.03,look=P.at,top=.14,lean=.9*mv-.9*go2,size=1.15,droop=[.35*mv+.45*go2]*3,wag=.14*k+.3*settle(T,103.12)),loose=[crumbs(T,t,P.at+A([.1,0,.1]),4,.010,.3,.5,.03,.7,seed=j) for j,t in enumerate(n)]+[crumbs(T,t,s.off.at(keys(t,(103.48,0.),(103.93,s.off.L)))[0],6,.020,.45,.6,.17,.6,seed=int(t*50)) for t in np.arange(103.50,103.85,.06)],key=(P.at+A([-.45,.6,.95]),7.),more=rim(P,e,1.6),eyes=.010)
        return cam(e+A([.05,-.01,-.12])*(T-102.94),s.g(H2,.03),42,T)
def warm(k):return [(SUNNY,.12,A([9.,4.,1.3])*k,0.),(SUNNY+A([.05,.55,.0]),.12,A([5.,2.0,.6])*k,0.)]
AIRY={**STAND,'hands':A(_h(.225,.180,.020)),'feet':A(_h(.075,-.030,.005)),'spike':1.05}
def below(T,**k):
    """his friend on the ground under him, always on the run"""
    p,v=under_him(T);b=min(abs(v)/2.4,1.);return {**dict(x=p[0],z=p[1],yaw=AY,floor=-.6,cubes=.03,wag=-.22*max(-1,min(1,v/2.4))+.10*math.sin(T*3),droop=[.42*b,.36*b,.42*b],lip=.014+.016*b),**k}
def above(P,k=1.):
    """a soft cool light straight over him: it throws his shadow on the ground far below, and the shadow says how high he hangs"""
    return [(P.at+A([.08,3.0,.18]),.13,A([30.,43.,68.])*k,0.)]
def dusty(T,s):return [crumbs(T,t,s.g(under_him(t)[0]),5,.018,.45,.55,.17,.7,seed=int(t*60)) for t in np.arange(103.96,106.1,.07) if abs(under_him(t)[1])>.9]
class hangair(C6):
    """the highest dive stops in mid air. he hangs there on nothing, looks down once (nothing under him, and the hole runs to and fro), and then something far up catches his eye: the first gold on the dead tree"""
    name,a,b='hangair',103.95,104.94
    def setup(s):s.e=A([.62,1.16,4.42]);s.m=A([.115,.150,-1.]);s.moon=moon(s.e+s.m/np.linalg.norm(s.m)*26.,s.e,1.15,.42)
    def draw(s,T):
        w=s.w;o=A([AIR[0],HY(T),AIR[1]]);Y=-.12;dy=T-103.95;p=under_him(T)[0]
        at=o+keys(T,(103.95,A([-.17,.20,-.26])),(104.10,A([0,-.05,0]),'line'),(104.24,A([0,.018,0])),(104.40,A([0,0,0])));gx=float(np.clip((p[0]-AIR[0])*2.2,-.5,.5))
        d=keys(T,(103.95,{**FEATHER,'pitch':1.0,'gaze':(0,.4)}),(104.10,{**FEATHER,'pitch':.75,'spike':1.3},'line'),(104.22,{**AIRY,'pitch':-.10,'spike':1.35,'gaze':(0,-.2)},'out'),(104.36,{**AIRY,'gaze':(gx,-.85),'lean':.32}),(104.62,{**AIRY,'gaze':(gx,-.85),'lean':.30}),(104.76,{**AIRY,'gaze':(-.45,.50),'yaw':-.30,'tilt':-.08}),(104.94,{**AIRY,'gaze':(-.55,.62),'yaw':-.42,'tilt':-.10,'spike':1.2}))
        fd=.05*math.sin(T*16)*fall(T,104.10,.35);d=dict(d);d['feet']=A(d['feet'])+A([[0,0,fd],[0,0,-fd]]);P=posed(alive(d,T,.5,s.sd),at,Y+d['yaw']);e=s.e;g=ss(104.46,104.90,T);show(w,T,P,far=[moved(s.moon,(0,-.9*dy,0))],friend=below(T,size=1.2),loose=dusty(T,s),key=lit(P),more=rim(P,e)+above(P,.12)+warm(1.1*g)+[(P.at+A([-.75,.95,.45]),.10,A([1.6,.85,.32])*g,0.)],eyes=.010)
        return cam(e+A([.03,-.02,-.12])*dy,A([.62,.96+.09*(1-ss(103.95,104.35,T)),2.6]),72,T)
class hangair2(C6):
    """he stretches toward it, six claws, one after another. much too far. far below him lies his shadow, and the hole runs to and fro and tries to be under it"""
    name,a,b='hangair2',104.94,105.95
    def draw(s,T):
        w=s.w;o=A([AIR[0],HY(T),AIR[1]]);e=A([-.10,2.52,1.35]);Y=math.atan2(e[0]-o[0],e[2]-o[2]);k=ss(104.94,105.4,T);st=keys(T,(104.94,0.),(105.32,1.),(105.62,1.12),(105.80,.55),(105.95,.35));hd=[mix((-.200,.180,.050),(-.165,.300,.120),st),mix((.200,.180,.050),(.150,.325,.120),st)]
        d={**AIRY,'pitch':-.42-.10*st,'hands':A(hd),'gaze':(0,.35),'squash':1.+.09*st,'spike':1.05,'open':1.,'tilt':.06*math.sin(T*5),'smile':keys(T,(105.45,1.),(105.80,-.5))};cl=tick(T,[104.94,105.05,105.10,105.16,105.23,105.31]);P=posed(alive(d,T,.4,s.sd),o,Y);near_=o+(e-o)*.26+A([-.15,.10,.12]);show(w,T,P,claws=cl,long=1.25,friend=below(T),loose=dusty(T,s),key=(near_,4.2*float(mix(.35,1.,k))),keyc=(1.5,.92,.45),more=rim(P,e)+above(P),eyes=.006,gaps=[((-1.6,2.2),0.,.7)])
        return cam(e+A([-.10,.16,-.10])*ss(104.94,105.95,T),A([.545,.915,2.60]),mix(54,57,ss(104.94,105.95,T)),T)
class hangair3(C6):
    """below, the three blades look up at him, then at the light, then at him. then the ground takes a deep breath"""
    name,a,b='hangair3',105.95,107.45
    def setup(s):s.e=A([.65,.82,4.20]);m=A([.10,.115,-1.]);s.moon=moon(s.e+m/np.linalg.norm(m)*26.,s.e,1.15,.34)
    def draw(s,T):
        w=s.w;o=A([AIR[0],HY(T),AIR[1]]);e=s.e;Y=-.12;br=ss(107.02,107.45,T)**1.5
        d=keys(T,(105.95,{**AIRY,'yaw':-.55,'gaze':(-.55,.62)}),(106.55,{**AIRY,'yaw':-.55,'gaze':(-.55,.62),'hands':A([(-.215,.230,.06),(.20,.15,.02)])}),(106.95,{**AIRY,'yaw':-.40,'gaze':(-.4,.2),'hands':A(_h(.17,.10,.03)),'spike':.85}),(107.18,{**AIRY,'yaw':-.05,'gaze':(.05,-.75),'spike':.9}),(107.45,{**AIRY,'yaw':.0,'gaze':(.0,-.7),'spike':1.2,'hands':A(_h(.21,.20,.03))}));P=posed(alive(d,T,.6,s.sd),o,Y+d['yaw'])
        lk=mix(P.at+A([0,.1,0]),SUNNY,ss(106.25,106.45,T)*(1-ss(106.72,106.92,T)));p,v=under_him(T);show(w,T,P,far=[moved(s.moon,(0,-.5*(T-105.95),0))],loose=[crumbs(T,t,s.g(AIR),7,.016,.35,.5,.24,.6,seed=3) for t in(107.22,107.32,107.40)],friend=dict(x=p[0],z=p[1],yaw=AY,look=lk,at=(-1.30,.35),size=1.3,floor=-.6,cubes=.03,wag=.12*math.sin(T*3)+.3*settle(T,106.45)+.3*settle(T,106.92)-.10*v,droop=[.62*br,.55*br,.62*br],lip=.014+.032*br),key=(o+A([-.6,.4,1.1]),2.4),more=rim(P,e)+warm(1.)+[(P.at+A([-.50,.55,-.10]),.10,A([2.6,1.25,.42]),0.),(s.g((.15,3.25),.60),.08,(.50,.50,.42),0.)],eyes=.010)
        u=ss(105.95,107.45,T);return cam(e+A([.05,.0,-.12])*u,A([.44,.92,2.2])+A([.04,.02,0])*u,71,T)
def fringe(t,n=16000,seed=3,low=None,jit=.009):
    """thick moss and grass over the hanging edge of the top block, for close pictures"""
    v,f=t.block[0];k=(np.abs(v[:,9]-.85)<1e-4)&(v[:,11]==0);v=v[k];e=np.maximum(np.abs(v[:,0]),np.abs(v[:,2]))>.485;e&=True if low is None else v[:,1]<low;v=v[e];r=np.random.default_rng(seed);i=r.integers(len(v),size=n);N=v[i,3:6];B=v[i,:3]+r.normal(size=(n,3))*jit-N*.004;d=N*.75+r.normal(size=(n,3))*.34+A([0,.12,0]);d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,r.normal(size=(n,3)));sd/=np.linalg.norm(sd,axis=1,keepdims=True);L=r.uniform(.016,.042,n)*(1+1.6*(r.random(n)>.96));wd=r.uniform(.0016,.0036,n)[:,None];nm=np.cross(sd,d);nm*=np.sign((nm*N).sum(1))[:,None]+1e-9;o=np.zeros((n*3,12),np.float32);o[:,:3]=np.stack([B-sd*wd,B+sd*wd,B+d*L[:,None]+A([0,-.25,0])*(L**2*8)[:,None]],1).reshape(-1,3);q=nm*.5+N*.5+A([0,.2,0]);o[:,3:6]=np.repeat(q/np.linalg.norm(q,axis=1,keepdims=True),3,0);g=v[i,6:7]<v[i,7:8];o[:,6:9]=np.repeat(np.where(g,A([.085,.185,.020]),A([.17,.095,.032]))*r.uniform(.45,1.35,(n,1)),3,0);o[:,9]=.6;o[:,11]=1;return o,np.arange(n*3).reshape(-1,3).astype(np.uint32)
def trim(t):
    """the few very long blades of grass in the middle of the top are cut short: they stood in front of his face"""
    v,f=t.block[0];v=v.copy();k=np.nonzero((np.abs(v[:,9]-.6)<1e-4)&(v[:,11]==1))[0];q=v[k,:3].reshape(-1,3,3);b=(q[:,0]+q[:,1])/2;d=q[:,2]-b;l=np.linalg.norm(d,axis=1);m=(l>.045)&(np.abs(b[:,0])<.36)&(b[:,2]>-.25);q[m,2]=b[m]+d[m]*(.036/l[m])[:,None];v[k,:3]=q.reshape(-1,3);t.block[0]=(v,f);return t
def lawn(t,k,n,seed=5,short=1.):
    """more grass for block k of the tower: on its round shoulder and on the skirt that hangs down, where the cushion of moss bulged out bare between the blades and looked like cut paper. it grows from the faces of the cushion itself, so nothing stays bald"""
    v,f=t.block[k];M=(np.abs(v[:,9]-.85)<1e-4)&(v[:,11]==0);f=f[M[f].all(1)];hw=t.size*.5*t.wide[k];q=v[f][:,:,:3];c=q.mean(1);N0=v[f][:,:,3:6].mean(1);f=f[(np.maximum(np.abs(c[:,0]),np.abs(c[:,2]))>hw*.70)&(N0[:,2]>-.6)];q=v[f][:,:,:3];ar=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);r=np.random.default_rng(seed+k);i=r.choice(len(f),size=n,p=ar/ar.sum());a,b=r.random((2,n));a,b=np.where(a+b>1,1-a,a),np.where(a+b>1,1-b,b);W=np.stack([1-a-b,a,b],1)[:,:,None]
    B=(q[i]*W).sum(1);N=(v[f][i][:,:,3:6]*W).sum(1);N/=np.linalg.norm(N,axis=1,keepdims=True);d=N*.62+r.normal(size=(n,3))*.40+A([0,.10,0])+A([0,.55,0])*np.clip(N[:,1:2],0,1);d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,r.normal(size=(n,3)));sd/=np.linalg.norm(sd,axis=1,keepdims=True);L=r.uniform(.016,.040,n)*(1+1.2*(r.random(n)>.97))*short;wd=r.uniform(.0018,.0040,n)[:,None]
    nm=np.cross(sd,d);nm*=np.sign((nm*N).sum(1))[:,None]+1e-9;o=np.zeros((n*3,12),np.float32);o[:,:3]=np.stack([B-N*.004-sd*wd,B-N*.004+sd*wd,B+d*L[:,None]+A([0,-.25,0])*(L**2*8)[:,None]],1).reshape(-1,3);m=nm*.5+N*.5+A([0,.2,0]);o[:,3:6]=np.repeat(m/np.linalg.norm(m,axis=1,keepdims=True),3,0);br=noise3(B*A([7.,7.,7.])+k*5.1)[:,None]>.66;o[:,6:9]=np.repeat(np.where(br,A([.125,.080,.026]),A([.066,.150,.018]))*r.uniform(.40,1.35,(n,1)),3,0);o[:,9]=.6;o[:,11]=1;return o,np.arange(n*3).reshape(-1,3).astype(np.uint32)
def high(T):
    """how far the top of the tower stands above the ground: three shoves, and a landing"""
    return keys(T,(107.43,.28),(107.58,1.10,'out'),(107.63,1.04),(107.76,2.06,'out'),(107.80,2.02),(107.95,3.13,'out'),(108.00,3.16),(108.20,3.01),(108.45,3.06),(108.7,3.05))
HIGH=3.05
LOW=((107.95,1.),(108.64,-.8),(109.31,.75),(109.95,-.45),(110.31,-.30),(110.68,.65),(111.31,-.6))      # the low notes: the tower gives a little, and swings
def swing(T):
    """how far the top of the tower has swung to the side, about -1..1. it starts softly on a low note and goes over and back in time"""
    return sum(a*math.sin(2*math.pi*.74*(T-t))*math.exp(-(T-t)/1.1)*ss(0,.14,T-t) for t,a in LOW if T>t)*1.05
dip=lambda T:.030*max(fall(T,t,.16)*abs(a) for t,a in LOW)
_noise3=np.random.default_rng(5).random((32,32,32))
def noise3(x):
    from scipy.ndimage import map_coordinates
    return map_coordinates(_noise3,(x%31.).T,order=1,mode='wrap')
def dress(t):
    """the sides of the tower as dark, damp earth with moss growing on it, and all its hanging skirts green, so that the top and he himself are the brightest things"""
    B=[]
    for k,(v,f) in enumerate(t.block):
        v=v.copy();n=lambda x,m:noise3(x*A(m)+k*9.3);S=v[:,11]==100;x=v[S,:3];g=(ss_(.46,.60,n(x,[5.,3.2,5.]))*(.55+.45*ss_(-.9,-.1,x[:,1])))[:,None];gr=n(x,[31.,31.,31.])[:,None];v[S,6:9]=v[S,6:9]*A([.27,.25,.26])*(1-g)+A([.070,.125,.020])*(.4+1.3*gr)*g
        M=(np.abs(v[:,9]-.85)<1e-4)&(v[:,11]==0);x=v[M,:3];e=ss_(.36,.45,np.maximum(np.abs(x[:,0]),np.abs(x[:,2])))[:,None];gr=n(x,[23.,23.,23.])[:,None];v[M,6:9]=v[M,6:9]*(1-e)+A([.012,.021,.004])*(.3+1.5*gr)*e
        R=(np.abs(v[:,9]-.75)<1e-4)&(v[:,11]==0);v[R,6:9]*=.42;Z=(np.abs(v[:,9]-.80)<1e-4)&(v[:,11]==0);v[Z,6:9]*=.45;B.append((v,f))
    t.block=B;return t
def run(T,t0,t,hi,sw,face,n,size,seed=0,at=0.,wide=.8,far=0.,roll=.16,life=1.5,start=.34,low=0.):
    """earth and small cubes roll over the edge of the top block and run down its side. face: 0 the front, 1 the right, 3 the left side. at: where along the edge (-1..1), far: a wide throw outward. low: how far below the top they come from"""
    if T<t0 or T>t0+life+.5:return None
    r=np.random.default_rng(seed*911+int(t0*100));q=r.random((n,8));u=np.maximum(T-t0-q[:,0]*(.30 if not far else .04),0);c,a=t.frames(hi,0.)[0];a=a+face*math.pi/2;N=A([math.sin(a),0,math.cos(a)]);S=A([math.cos(a),0,-math.sin(a)]);k=np.minimum(u/roll,1);v=np.maximum(u-roll,0);out=start+(.545-start)*k+v*(.16+.35*q[:,1]+far*(.4+q[:,1]));y=.045*(1-k)+.030*np.abs(np.sin(k*7+q[:,2]*6))*(1-k)-.5*(7.5 if not far else 9.)*v*v+v*far*(.45+.9*q[:,3])
    x=c+N*out[:,None]+S*((at+(q[:,4]-.5)*wide)*.5+(q[:,5]-.5)*v*(.25+far))[:,None]+A([0,1.,0])*(y-low)[:,None];x[:,0]+=sw*(1-low/3);g=t.c[1]+.02;on=ss_(0,.05,u)*(1-ss_(life-.35,life,u))*(x[:,1]>g);sz=size*(.5+.9*q[:,6]**2)*on
    w=(q[:,1:4]-.5)*15*u[:,None];C=np.where((q[:,7]<.30)[:,None],MOSSY*1.5,np.where((q[:,7]<.65)[:,None],EARTH*1.7,NEEDLE*1.5))*(.8+.8*q[:,5:6]);return blocks(x,sz,w,C)
def blocks(x,s,w,C):
    """rows for show(loose=): cubes at x, s big, turned by w"""
    o=np.zeros((len(x),20),np.float32);c,z=np.cos(w),np.sin(w);X=np.stack([c[:,1]*c[:,2],c[:,1]*z[:,2],-z[:,1]],1);Z=np.stack([z[:,1],-z[:,0]*c[:,1],c[:,0]*c[:,1]],1);Y=np.cross(Z,X);Y/=np.linalg.norm(Y,axis=1,keepdims=True)+1e-9;X=np.cross(Y,Z);X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9;Z=np.cross(X,Y);h=(s*.5)[:,None];o[:,:3]=x;o[:,3:6]=X*h;o[:,6:9]=Y*h;o[:,9:12]=Z*h;o[:,12:15]=C;o[:,18]=.75;return o[s>1e-4]
class Top(C6):
    light='first'
    def setup(s):s.t=trim(dress(stones(Tower(s.w.y,*AIR,AY))));s.fr=join([fringe(s.t),fringe(s.t,34000,8,-.012,.022),lawn(s.t,0,52000)]);s.fr1=lawn(s.t,1,46000)
    def block(s,hi,wag=0.,sw=0.):
        (c,a),(c1,a1)=s.t.frames(hi,wag)[:2];L=[s.t.pose(hi,wag),moved(s.fr,c,rot(a))]
        if c1[1]>=s.t.c[1]-.05:L.append(moved(s.fr1,c1,rot(a1)))
        if sw:
            for v,_ in L:v[:,0]+=sw*np.clip((v[:,1]-s.t.c[1])/hi,0,1.1)**1.6
        return L
    def sun(s,k=1.,fog=1.):
        """the sun, a little stronger or weaker than this light has it (for one picture)"""
        q=s.w.q['sky'];s.w.mood('morning',**{**q,'sunc':tuple(A(q['sunc'])*k),'fogc':tuple(A(q['fogc'])*mix(1.,A([1.30,1.18,1.02]),fog))})
    def grass(s,T,top,sink=(0,0,0),size=1.25,at=(-.41,-.012,-.20),**k):
        """his friend's three blades on the tower: behind his back, on the left, always at the same place"""
        return rooted(s.w,T,top+A(at),.2,sink,size=size,**k)
GROUND=dict(x=AIR[0],z=AIR[1],yaw=AY,floor=0.,only=True,blades=False)       # the tower is his friend now: nothing on the ground
def rooted(w,T,at,yaw,sink,look=None,wag=0.,size=1.,droop=(0,0,0),shine=.55):
    """only the three blades, standing at a place (x,y,z). sink: for each one how far it has gone down into the moss (metres)"""
    w.fr.shine=shine
    v,f,_=w.fr.pose(at[0],at[2],yaw,floor=0.,only=True,extra=float(at[1]-w.fr.y(at[0],at[2])),at=(0.,0.),size=size,look=look,wag=wag,droop=droop,T=T);v=v.copy();n=len(v)//3
    for j in range(3):v[j*n:(j+1)*n,1]-=sink[j]
    return v,f
class shove(Top):
    """the ground comes up to him out of the dark, takes him on its back and carries him past the grass, past the foxgloves. one, two, three"""
    name,a,b='shove',107.45,107.95
    def draw(s,T):
        w=s.w;hi=high(T);G=s.g(AIR)[1];ride=lambda t:float(np.logaddexp((G+high(t)+.035)*30,HY(107.45)*30)/30);top=s.t.top(hi);k=[fall(T,t,.06) for t in(107.50,107.66,107.82)];sq=1-.28*max(k)
        d=keys(T,(107.45,{**SIT,'squash':1.0,'spike':1.3,'gaze':(0,-.7),'hands':A(_h(.21,.20,.03))}),(107.58,{**SIT,'spike':1.0,'hands':A(_h(.16,.05,.07)),'gaze':(0,-.3)},'out'),(107.70,{**SIT,'spike':.8,'hands':A(_h(.15,.03,.07)),'gaze':(0,.1)}),(107.95,{**SIT,'spike':.7,'hands':A(_h(.16,.03,.07)),'gaze':(.2,.4)}));d=dict(d);d['squash']*=sq;P=posed(d,A([top[0],ride(T),top[2]]),-.05)
        see=.25*ride(T-.033)+.5*ride(T)+.25*ride(T+.033);lag=keys(T,(107.45,1.02),(107.95,2.98,'line'));e=A([.12,.46+mix(see,G+lag,.30),4.16])
        show(w,T,P,friend=GROUND,far=s.block(hi)+[s.grass(T,top,wag=.4*settle(T,107.50)+.4*settle(T,107.66)+.4*settle(T,107.82))],loose=[run(T,107.46,s.t,hi,0.,f_,22,.10,seed=f_+1,far=1.1,roll=.02,start=.50,wide=2.,low=.10,life=.9) for f_ in(1,3)]+[crumbs(T,t,top+A([0,-.05,0]),22,.026,1.3,.5,.55,.8,seed=j,ground=float(top[1]-3)) for j,t in enumerate((107.64,107.80))],key=16.,eyes=.010,gaps=[(AIR,2.9,1.0)])
        return cam(e,A([.50,see+.115,2.6]),46,T)
class tower(Top):
    """the sun breaks through. from low down: a tower of three huge mossy blocks, blue shadow below, gold above, and on top, in the only sun in the wood, he sits. it swings softly on every low note"""
    name,a,b='tower',107.95,109.95;W=((107.95,108.3),(109.4,109.95))
    def draw(s,T):
        w=s.w;hi=high(T)-dip(T);sw=.085*swing(T);top=s.t.top(hi)+A([sw,0,0]);u=ss(108.40,110.1,T)
        d=keys(T,(107.95,{**SIT,'squash':.70,'spike':1.2,'hands':A(_h(.17,.12,.05))}),(108.12,{**SIT,'squash':1.02,'hands':A(_h(.19,.24,.03)),'spike':1.2,'jaw':JAW},'out'),(108.50,{**SIT,'squash':.96,'hands':A(_h(.185,.20,.03)),'jaw':JAW*.8}),(108.80,{**SIT,'open':.75,'hands':A(_h(.14,.03,.09))}),(109.31,{**SIT,'open':.55,'tilt':.06}),(109.9,{**SIT,'open':.5}))
        P=posed(alive(d,T,1.,s.sd),top+A([-.02,.035,.36]),.42);P.tilt+=-.55*sw/.085*.10;P.size=1.75;P.R=P.R*1.75;br=ss(107.90,108.03,T)*(1+1.1*math.exp(-max(T-108.08,0)/.30));s.sun(1.05+.35*br*.6,br*.25)
        e,to=mix((2.62,.98,6.22),(1.85,2.35,5.05),u),mix((.50,2.68,2.6),(.52,3.36,2.6),u);e=A(e);h=P.at+A([0,.30,0]);b=h-e;hal=(h+b/np.linalg.norm(b)*2.8,.7,A([9.,5.8,3.0])*(.03+.17*br),1.)
        show(w,T,P,far=s.block(hi,0.,sw)+[s.grass(T,top,size=1.8,at=(-.40,-.012,.12),wag=.12*math.sin(T*2)-.3*swing(T))],friend=GROUND,loose=[run(T,107.95,s.t,hi,sw,f,n,.15,seed=f,far=q,roll=.02,start=.50,wide=2.,life=1.6,low=1.12) for f,n,q in((0,26,.8),(1,40,1.7),(3,40,1.7))]+[run(T,t,s.t,hi,sw,f,14,.050,seed=3+j,at=q,wide=.45,life=1.3) for j,(t,f,q) in enumerate(((108.28,1,.2),(108.60,0,.72),(108.90,3,.3),(109.11,0,-.75),(109.27,0,.70),(109.45,1,.3)))],key=1.2,eyes=.012,gaps=[(AIR,2.9,1.2)],more=[hal])
        return cam(e,to,mix(72,59,u),T)
class beside(Top):
    """the best seat in the world. he looks beside him, to share it. nobody. and behind his back the three blades sink into the moss: two while he looks the other way. it has used itself up for him. he turns round, sees the tip of the last one, reaches out for it, and his claws close on nothing"""
    name,a,b='beside',109.95,111.95;W=((109.95,110.88),(111.18,111.95))
    AT=(-.368,-.012,.12)          # where the blades stand on the top of the tower
    def three(s,T,top,P):
        """his friend's three blades, tall and pale against the mist, and how far each has gone. gives them and the tip of the last one"""
        go=[keys(T,(110.34,0.),(110.68,1.)),keys(T,(110.66,0.),(111.02,1.)),keys(T,(110.96,0.),(111.12,.17),(111.30,.48,'line'),(111.46,.74,'line'),(111.61,1.,'line'))]
        q=dict(size=1.75,at=s.AT,shine=.50,wag=.10*math.sin(T*2)+.12*math.sin(T*31)*max(ss(t-.12,t,T)*(1-ss(t+.05,t+.2,T)) for t in(110.36,110.68,110.98,111.30)));v,f=s.grass(T,top,**q);v1,_=s.grass(T,top,look=P.at+A([0,.1,0]),**q);n=len(v)//3          # they lean toward him a little, and stand straight as they go
        for k in range(3):v[k*n:(k+1)*n]=mix(v[k*n:(k+1)*n],v1[k*n:(k+1)*n],.42*(1-ss(0.,.6,go[k])))
        up=v[n-2::n,1]-top[1]+.045
        for k in range(3):v[k*n:(k+1)*n,1]-=up[k]*go[k]
        t=np.tile(np.repeat(np.linspace(0,1,n//3),3),3)[:,None];v[:,6:9]=A([.035,.165,.045])*(1-t)+A([.095,.330,.100])*t;v[1::3,6:9]*=1.25;return (v,f),v[3*n-2,:3].astype(float)
    def draw(s,T):
        w=s.w;hi=HIGH-.5*dip(T);sw=.040*swing(T);top=s.t.top(hi)+A([sw,0,0]);seat=top+A([.05,0,.10]);R0=A([-.185,.105,.115])
        d=keys(T,(109.95,{**SIT,'open':.50,'yaw':.05,'gaze':(.2,.3)}),(110.14,{**SIT,'open':.45,'yaw':.05,'tilt':.06,'gaze':(.2,.3)}),(110.31,{**SIT,'gaze':(.75,.05),'yaw':.55,'tilt':.05},'hit'),(110.50,{**SIT,'gaze':(.80,.0),'yaw':.60,'tilt':.08,'squash':.92}),(110.68,{**SIT,'gaze':(.70,-.55),'yaw':.66,'tilt':.10,'lean':.14,'smile':.6},'hit'),(110.86,{**SIT,'gaze':(.70,-.55),'yaw':.66,'tilt':.10,'lean':.14,'smile':.3}),(111.02,{**SIT,'gaze':(.0,.05),'yaw':.0,'smile':.0}),
            (111.16,{**SIT,'gaze':(-.75,-.15),'yaw':-.50,'smile':-.1,'spike':.8},'out'),(111.26,{**SIT,'gaze':(-.78,-.25),'yaw':-.52,'smile':-.1,'spike':.95,'squash':.80,'hands':A([(-.120,.080,.105),SIT['hands'][1]])}),(111.44,{**SIT,'gaze':(-.75,-.50),'yaw':-.58,'smile':-.2,'spike':.95,'squash':.93,'lean':.20,'tilt':.07,'hands':A([R0,SIT['hands'][1]])},'out'),(111.58,{**SIT,'gaze':(-.72,-.55),'yaw':-.58,'smile':-.4,'spike':.75,'lean':.22,'tilt':.06,'hands':A([R0,SIT['hands'][1]])}),(111.72,{**SIT,'gaze':(-.70,-.58),'yaw':-.60,'smile':-.5,'spike':.55,'lean':.18,'hands':A([R0*A([.95,.80,1.]),SIT['hands'][1]])}),(111.95,{**SIT,'gaze':(-.62,-.65),'yaw':-.64,'lean':.18,'tilt':-.06,'smile':-.7,'spike':.40}))
        rc=ss(111.27,111.47,T)*(1-ss(111.71,111.92,T));P=posed(alive(d,T,1.,s.sd),seat-A([.065,0,-.005])*rc,.08+d['yaw']);P.tilt+=-.05*swing(T);s.sun(1.10,.35);bl,tip=s.three(T,top,P)          # rc: he leans over to where the tip is, and stays there a moment when it is gone
        if rc>0:                                      # he closes his claws on it, lifts them a little: empty
            reach(P,0,mix(P.out(P.hands[0]),A([tip[0]+.045,max(tip[1],top[1]+.035)+.014+.065*ss(111.57,111.71,T),tip[2]+.010]),rc))
        op=ss(111.26,111.40,T)*(1-ss(111.53,111.62,T));sh=ss(111.53,111.62,T)*(1-ss(111.74,111.92,T));cl=[.50*op-.75*sh]*3+[0.]*3
        show(w,T,P,claws=cl if op+sh>.001 else None,friend=GROUND,far=s.block(hi,0.,sw)+[bl],loose=[run(T,t,s.t,hi,sw,f,n,z,seed=7+j,at=q,wide=.45,life=1.0,start=.40,roll=.20) for j,(t,f,q,n,z) in enumerate(((110.58,0,-.55,24,.022),(111.18,0,-.35,38,.026)))],key=3.,eyes=.012,gaps=[(AIR,2.9,1.0)])
        return cam(top+mix((.36,.205,1.84),(.28,.185,1.64),(T-109.95)/2.)-A([sw*.6,0,0]),top+A([-.07,.092,0])-A([sw*.6,0,0]),41,T)
def reach(P,k,at):
    """hand k goes to a place in the world, as far as the arm is long"""
    q=(A(at,float)-P.at)@P.R/P.size**2;a=P.body([(-1,1)[k]*.070,.155,.018]);d=q-a;l=np.linalg.norm(d);P.hands[k]=a+d*min(1.,.162/l);return P
ALL=[dive1,dive12,dive13,dive2,dive22,dive23,hangair,hangair2,hangair3,shove,tower,beside]
BLOW=[(95.95,.05,7),(98.45,.05,7),(98.64,.07,10),(99.95,.06,9),(102.45,.04,5),(107.45,.04,6),(107.64,.05,8),(107.80,.06,10),(107.95,.05,10)]
