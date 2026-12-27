"""You Can't See Me, the first two shots: hello (he throws his arms open and everybody hides) and breath (was that hill breathing?). 0.00 to 6.67"""
from clearing import *
from kit8 import _h
from terror8 import _T
SNAIL=dict(yaw=-1.15,hand=1,size=2.35);SHUT=.030                  # SHUT: how much higher the shell lies when it is shut, so that it rests on the round red cap and not in it
SHADE=[((SX-.05,SZ+.1),0,1.05),((.52,1.50),.24,.62)]            # the sun on the clearing and on the red hill only: the brown ant hill stays in the shade
def shell(w,at,T,**k):
    """the snail on its red cap (at: the ground under it). it goes in from 1.60 on, the shell tips over in five pictures and rocks a little"""
    p=.12*ss(1.42,1.525,T)+.48*ss(1.60,1.73,T)+.40*ss(1.69,1.87,T);u=max(T-1.84,0);r=ss(1.76,1.85,T)*math.exp(-u/.20)
    return w.snail.pose(at+A([0,TOADUP+SHUT*ss(.45,1.,p),0]),**{**Q.mixed(Q.sfidget(T,2.,lean=(.40,.42)),SNAIL,dict(pull=p,tilt=.13*r*math.sin(2*math.pi*3.0*u),pitch=.08*r*math.cos(2*math.pi*2.8*u))),**k})
# ---------------------------------------------------------------- the red hill breathes
def lungs(T):
    """how full the sleeping hill is, 0..1. always the same slow breath: in while he waves, out in two steps on 2.35 and 2.69, in again, out again"""
    return .22+.78*ss(-.5,2.20,T)-.50*ss(2.27,2.47,T)-.50*ss(2.61,2.84,T)+1.*ss(3.00,4.75,T)-1.*ss(4.95,6.30,T)+.30*ss(6.35,7.6,T)
def puffs(T):
    """how hard its breath blows: two gusts, the second one stronger and longer"""
    g=lambda a,hold,out:ss(a-.07,a+.045,T)*(1-ss(a+hold,a+hold+out,T));return max(.80*g(2.35,.10,.24),1.*g(2.69,.16,.75))
TAIL=dict(tail=-1.2,tailside=1.,tailbend=2.6)                     # laid closer, so that no tail lies beside the hill
def redhill(w,T,**k):
    b=lungs(T);v,f=hill(w,T,**TAIL,breath=-.3+2.*b,plump=1.35+.3*b,ruffle=.40*puffs(T),**k);v=v.copy();c=on(w,*DEN)
    v[:,:3]=c+(v[:,:3]-c)*A([.98+.055*b,.90+.21*b,.98+.055*b]);return v,f          # the whole hill swells, and sinks
BREATH=(.33,.12,.94)                                               # which way its breath blows: from the hill over him toward us
def chaff(w,T,n=46):
    """dry needles and bits of moss that her breath carries past him, over the ground toward us, one puff on each step. rows for loose=[...]"""
    o=[]
    for j,t0 in enumerate((2.33,2.66)):
        t=T-t0
        if not 0<t<2.4:continue
        q=np.random.default_rng(40+j).random((n,9));go=(.55+.75*q[:,2])*(1-np.exp(-t/(.40+.25*q[:,3])))*(1+.35*j);x=-.05+1.05*q[:,0]+BREATH[0]*go;z=1.95+.35*q[:,1]+BREATH[2]*go;up=(.04+.26*q[:,4]**1.5)*np.clip(t/.18,0,1)*np.exp(-t/.55)*(1+.3*np.sin(9*t+q[:,5]*6.3));y=A([w.y(a,b) for a,b in zip(x,z)])+.004+up
        a=q[:,6]*6.28+(q[:,7]-.5)*22*(1-np.exp(-t/.5));e=(q[:,8]-.5)*np.minimum(up/.03,1);L=(.006+.009*q[:,3])*(1-ss_(1.7,2.3,t+.3*q[:,5]));d=np.stack([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)],1);u=np.stack([-np.sin(a),0*a,np.cos(a)],1);h=np.cross(d,u);r=np.zeros((n,20),np.float32);r[:,:3]=np.stack([x,y,z],1);r[:,3:6]=d*L[:,None];r[:,6:9]=h*(L*.07)[:,None];r[:,9:12]=u*(L*.11)[:,None];r[:,12:15]=np.where(q[:,5:6]<.25,A([[.30,.40,.07]]),np.where(q[:,5:6]<.6,A([[.42,.24,.07]]),A([[.60,.42,.18]])))*(.7+.6*q[:,7:8]);r[:,18]=.6;o.append(r[L>2e-4])
    return np.concatenate(o) if o else None
def feather(w,T,moss):
    """all that is left of the bird: one small feather. it swings down onto the empty moss, and the second breath blows it away"""
    t=T-.98
    if t<0 or T>3.7:return None
    k=1-ss(1.0,1.3,t);y=max(.135+.075*(1-math.exp(-t/.10))-.125*t,.066);g=max(T-2.68,0);go=.95*(1-math.exp(-g/.42))*ss(0,.10,g);at=on(w,*moss)+A([.045*math.sin(4.4*t)*k+.02,y,.03+.02*math.cos(3.1*t)*k])+A(BREATH)*A([1,0,1])*go;at[1]+=.16*math.sin(math.pi*min(g/.8,1))*math.exp(-g);at[1]=max(at[1],w.y(at[0],at[2])+.012)
    v,f=w.things.feather(at,R=rot(1.35+.3*math.sin(2.2*t)+3*go,.40*math.cos(4.4*t)*k-6*go,.15+(.60+.30*math.sin(4.4*t+.6))*k),size=.23,T=T,curl=.5);v=v.copy();v[:,6:9]*=.8;return v,f
def winged(b,k,fl,*a,**q):
    """the bird with its wings really stretched out to the sides (k 0..1: from folded to open), beating (fl: how high, radians). its own wings can only lift a little"""
    own=b._wings
    def out(lift,spread,flap,sag):
        v,f=own((0,0),spread,(0,0),sag);v=v.copy();n=len(v)//2;R=rot(0,0,fl*k)@rot(-1.30*k)@rot(0,0,1.45*k)
        for side,h in((-1,v[:n]),(1,v[n:])):          # a folded wing is bent round the body: open, it is laid flat (a smooth curve is fitted and taken away), then turned out
            M=A([side,1,1]);x=h[:,:3].astype(float)*M-Q.SHO;y,z=x[:,1],x[:,2];C=np.stack([y,z,y*y,y*z,z*z,z**3],1);x[:,0]-=.8*k*C@np.linalg.lstsq(C,x[:,0],rcond=None)[0]
            h[:,:3]=(x*(1+.25*k)@R.T+Q.SHO)*M;h[:,3:6]=h[:,3:6]*M@R.T*M
        return v,f
    b._wings=out
    try:return b.pose(*a,**q)
    finally:del b._wings
# ---------------------------------------------------------------- wind in his quills, and pupils that grow
class Windy:
    """stands in for him for one picture: every hair and quill leans over with the wind (k 0..1), big: how large his pupils are (1 as always)"""
    T=None;ground=None          # T: the second, then the wind runs through his fur in waves; ground: then the fur low on his legs keeps its shape
    def __init__(s,him,to,k,big=1.):
        s.him,s.to,s.k,s.big=him,A(to)/np.linalg.norm(to),k,big
    def pose(s,P,**q):
        v,f=s.him.pose(P,**q);H=s.him;n=len(H.V0)
        if s.k>.004:
            v=v.copy();a=int(np.argmax(np.abs(H.V0[:,:3]-H.root).max(1)>1e-7));b,m=H.quill
            for i,j,ring,c in((a,b,4,24),(b,b+m,8,80)):s.lean(v,i,(j-i)//c,ring,c)
        if abs(s.big-1)>.01:
            v=v.copy();U,W=np.meshgrid(np.linspace(0,2*np.pi,129),np.linspace(0,np.pi,65));th=W.ravel();an=U.ravel();g=.36*s.big;th=np.where(th<g,th*.36/g,np.where(th<.80,.36+(th-g)*(.44/(.80-g)),th));u=np.stack([np.sin(th)*np.cos(an),np.sin(th)*np.sin(an),np.cos(th)],1);step=len(u)+72*14+(2*12*26 if P.open<.97 else 0)
            for j in(0,1):v[n+j*step:n+j*step+len(u),6:9]=_T._paint(j)(u)
        return v,f
    def lean(s,v,i,n,ring,c):
        X=v[i:i+n*c,:3].reshape(n,c,3).astype(np.float32);r=X[:,:ring].mean(1);d=X[:,-ring:].mean(1)-r;L=np.linalg.norm(d,axis=1)+1e-9;d/=L[:,None];w=s.to.astype(np.float32);x=np.cross(d,w);l=np.linalg.norm(x,axis=1)+1e-6;x/=l[:,None];h=np.random.default_rng(3).random(n);g=.55+.45*h
        if s.T is not None:g=(.18+.82*h**.7)*(1+.30*np.sin(2*np.pi*(6.5*s.T-(r@w)/.13)+2*h))
        if s.ground is not None:g=g*(.30+.70*ss_(.05,.17,r[:,1]-s.ground))
        a=(np.arctan2(l,d@w)*s.k*g).astype(np.float32)[:,None];q=X-r[:,None];t=np.clip((q*d[:,None]).sum(2)/L[:,None],0,1);a=a*(.25+.75*t);x=np.broadcast_to(x[:,None],q.shape);S,C=np.sin(a)[...,None],np.cos(a)[...,None]
        q=q*C+np.cross(x,q)*S+x*(x*q).sum(2,keepdims=True)*(1-C);v[i:i+n*c,:3]=(q+r[:,None]).reshape(-1,3)
def eyesgo(T,P,*K,d=.10):
    """his eyes dart from one thing to the next: eyesgo(T,P,(0,place),(1.2,place),...). they arrive at the time given. a place in the world, or a gaze (x,y)"""
    g=lambda q:A(gazeto(P,q) if len(q)==3 else q,float);o=g(K[0][1])
    for t,q in K[1:]:
        if T>t-d:o=mix(o,g(q),ss(t-d,t+.02,T))
    P.gaze=tuple(o+A([.03*math.sin(2.3*T),.025*math.sin(3.1*T+2)]))
def lively(d,T,much=1.,blinks=()):
    """alive(), but he blinks only when we say so, and never quite shuts his eyes"""
    o=alive({**d,'open':0.},T,much);o['open']=d['open']*(1-.62*max([math.exp(-((T-t)/.050)**2) for t in blinks],default=0.));return o
# ---------------------------------------------------------------- his body
class Body(Windy):
    """Windy, and two things more. palm (0..1): his claws spread like the fingers of an open hand, so that both hands read from the front; wag: metres his bottom swings to his left, while head and feet stay"""
    def __init__(s,him,to=(0,0,1),k=0.,big=1.,palm=0.,wag=0.):super().__init__(him,to,k,big);s.palm,s.wag=palm,wag
    def pose(s,P,**q):
        H=s.him;keep=H.V0
        if s.palm>.01:
            H.V0=keep.copy()
            for w_,sd,j,sl,o,d in H.cl:
                if w_!='arm':continue
                a=s.palm*FAN[sd];K=A([[0,-d[2],d[1]],[d[2],0,-d[0]],[-d[1],d[0],0]]);M=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*(K@K);v=H.V0[sl];x=v[:,:3]-o;l=(x@d)[:,None]*d;v[:,:3]=(l+(x-l)*(1+.35*s.palm))@M.T+o;v[:,3:6]=v[:,3:6]@M.T;H.V0[sl]=v
        try:v,f=super().pose(P,**q)
        finally:H.V0=keep
        if P.squash<.98:          # a flat head lets the balls of his eyes look through the brow: what lies behind the rim gets the colour of his skin
            v=v.copy();n=len(keep);U,W=np.meshgrid(np.linspace(0,2*np.pi,129),np.linspace(0,np.pi,65));u=np.stack([np.sin(W)*np.cos(U),np.sin(W)*np.sin(U),np.cos(W)],-1).reshape(-1,3);g=P.gaze;m=(u@rot(g[0]*.45,-g[1]*.40).T)[:,2]<.40;step=len(u)+72*14+(2*12*26 if P.open<.97 else 0)
            for j in(0,1):x=v[n+j*step:n+j*step+len(u)];x[m,6:9]=[.030,.020,.024];x[m,9]=.5
        if abs(s.wag)>.0004:
            v=v.copy();x=(v[:,:3]-P.at)@P.R/P.size**2;y=x[:,1];w=ss_(.012,.055,y)*(1-ss_(-.065,.085,x[:,2]))*(1-.5*ss_(.17,.30,y));v[:,:3]+=(w*s.wag)[:,None]*P.R[:,0]
        return v,f
def _fan(d):
    """how far each hand must turn round its own arm, in the pose d, until the claws stand like a fan toward us"""
    from terror import limbs,_onto,Pose as P0_;from terror8 import _T
    o={};a=limbs(P0_(spike=.85));b=limbs(posed(d,A([0,0,0.]),0.))
    for (p,_,k,sd),(q,_,_,_) in zip(a,b):
        if k!='arm':continue
        un=lambda x:x/np.linalg.norm(x);u,v=un(p[2]-p[1]),un(q[2]-q[1]);x=_onto(u,v)@un(np.cross(u,[0,1.,0]));y=un(A([0,1.,0])-v*v[1]);t=math.atan2(np.cross(x,y)@v,x@y);o[sd]=(t+math.pi/2)%math.pi-math.pi/2
    return o
def moved_(m,by):v=m[0].copy();v[:,:3]+=A(by,np.float32);return v,m[1]          # a mesh, a little further along
def shifted(d,z,x=0.):
    """his body goes z metres forward and x to his left, his feet stay where they are. gives the pose and how far `at` moves in his own space"""
    return {**d,'feet':A(d['feet'],float)-A([x,0,z])},A([x,0,z])
ARMS=A([(-.226,.214,.058),(.181,.258,.064)])      # arms wide open, as high as his shoulders, a little toward us: come here, I want a hug. he leans to the bird, so the other arm is higher
OPEN=P_(hands=ARMS,feet=_h(.088,.0,.048),lift=.036,squash=1.05,spike=1.,smile=1.7,lean=.02,tilt=.13)          # lift: he stands on his legs, with light between them
FAN=_fan(OPEN)
# ================================================================ hello
class hello(Clearing):
    "he throws his arms open to the bird and the snail, and both are gone"
    name,a,b='hello',0.,1.85
    LAMP=(SX-.40,SZ+.86,.42)                        # a small warm lamp for the bird's dark back
    HILLAMP=(1.18,1.95,.62)                         # and one for the dark right side of the red hill: his arm stands in front of it
    def bird(s,T):
        """stands on its moss with its back to us, grows tall with fright, ducks, and drops out of the picture at 1.02"""
        if T>1.45:return None
        w=s.w;t0,t1=.900,1.03;u=min(max((T-t0)/(t1-t0),0),1);off=max(T-1.06,0)*1.3;a=on(w,*PERCH,PERCHUP);b=on(w,SX-.40-off,SZ+.68)
        at=mix(a,b,u);at[1]=a[1]+(b[1]-a[1])*u*u+.045*4*u*(1-u)*(1-u);fr=ss(.56,.72,T)*(1-ss(.765,.895,T));dip=ss(.765,.895,T)*(1-ss(.90,.95,T));fly=ss(.90,.95,T);low=ss(.96,1.05,T)
        return w.bird.pose(at,**Q.mixed(Q.fidget(T,2.,home=-.50),dict(yaw=2.55+.35*u,stretch=.75*fr,thin=.6*fr,wide=fr,crouch=.75*dip,flat=low,lean=.25*dip+.30*fly*(1-low),wings=.18*fr+.70*fly*(1-low),flap=.4*math.sin(T*60)*fly*(1-low),flick=.3*fr-.2*dip,fan=.6*fly,nod=.2*fly,tuck=fly*(1-low))))
    def gone(s,T):
        """what he looks at when the bird has gone: the feather"""
        f=feather(s.w,max(T,1.),PERCH);return f[0][:,:3].mean(0).astype(float)
    def snail(s,T):
        """one eye slides in on 1.51, the other on 1.71, and then the shell tips over"""
        a,b=ss(1.42,1.525,T),ss(1.615,1.725,T);return shell(s.w,on(s.w,TOAD[0]+.017,TOAD[1]),T,stalks=(.90*(1-b),.90*(1-a)),eyes=(1-ss(1.64,1.71,T),1-ss(1.45,1.51,T)),feelers=1-ss(1.60,1.72,T),mouth=1-ss(1.60,1.70,T),look=on(s.w,SX-.10,SZ+.80,.20),much=.85)          # both eyes a little toward us, so that both are seen
    def him(s,T):
        look1={**STAND,'lift':.026,'yaw':-.26,'tilt':.17,'lean':.05,'smile':1.6,'hands':A([(-.128,.088,.112),(.120,.135,.095)]),'feet':OPEN['feet']};look2={**look1,'yaw':.02,'tilt':.07}          # he leans over to the bird, head on one side; a glance at the snail
        dip={**look1,'squash':.80,'lift':-.012,'lean':.10,'yaw':-.10,'tilt':.08,'hands':A([(-.128,.060,.115),(.122,.100,.100)]),'spike':.65,'smile':1.4}
        half={**OPEN,'yaw':-.12,'hands':A([(-.196,.115,.120),(.182,.160,.110)]),'tilt':.10,'squash':1.02,'lift':.026};top={**OPEN,'yaw':-.10,'tilt':.17,'squash':1.12,'lift':.052,'feet':A(_h(.076,.012,.036)),'hands':ARMS+A([[-.008,.014,0],[.0,.022,0]]),'spike':1.2,'smile':1.8,'lean':.0}
        d=keys(T,(0.,look1),(.18,look1),(.30,look2),(.38,look2),(.50,dip),(.60,half,'line'),(.72,top,'out'),(.90,{**top,'hands':ARMS+A([[-.004,.008,0],[.0,.013,0]]),'squash':1.09,'tilt':.13}),(1.06,{**top,'squash':1.08,'lift':.046,'tilt':.17,'hands':ARMS+A([0,.006,0])}),(1.34,{**OPEN,'yaw':-.16,'tilt':.16,'squash':1.06}),(1.50,{**OPEN,'yaw':-.02,'tilt':.08}),(1.85,{**OPEN,'yaw':-.04}))
        return lively(d,T,.7)
    def draw(s,T):
        w=s.w;at=on(w,HIM[0]-.015,HIM[1]);perch=on(w,*PERCH,.17);toad=on(w,*TOAD,.13);P=posed(s.him(T),at)
        eyesgo(T,P,(0,perch),(.24,toad),(.52,(-.34,.14)),(1.16,s.gone(T)),(1.46,toad),(1.82,(-.05,.20)))
        real=w.him;w.him=Body(real,palm=ss(.50,.70,T))
        try:s.show(T,P,things=[theblade(w,T,of=s.sway,wind=.4),*props(w),s.bird(T),s.snail(T),feather(w,T,PERCH)],far=[redhill(w,T),s.sway.mesh(T,wind=.4)],gaps=SHADE,key=.8,more=[(on(w,*s.LAMP),.08,A([1.,.78,.50])*2.4,0.),(on(w,*s.HILLAMP),.15,A([1.,.72,.42])*s.HILLK,0.),Q.glim(on(w,*TOAD,TOADUP),homeeye(w),1.8)])
        finally:w.him=real
        return home(w,T)
    HILLK=.9
# ================================================================ breath
class breath(Clearing):
    "the red hill breathes out and he does not notice. he looks for them, and then a head pops up on the brown hill"
    name,a,b='breath',1.85,6.67
    TOP=(.045,.46)                                 # where the bird lands: on the near shoulder of the brown hill, all of it in front of the pale mist
    FAR=A([.985,0,.170])                            # "to the right" for this lens, as a direction in the wood
    HIM=(SX+.215,SZ+.10);MOSS=(SX-.31,SZ+.10);CAP=(SX+.54,SZ+.045)         # for this camera everything stands a little further apart: the blade never crosses his face, the red cap does not hide his feet, the empty moss is in the picture
    GLOW=(-1.10,-2.90,1.0)                            # a glow in the mist behind the brown hill: the bird stands dark against it
    EYE=[A([.24,.555,4.55]),A([.40,.44,4.34])];AIM=[(11.,-6.1),(8.4,-3.4)]          # the lens, first and last: it creeps toward him while he looks for them. AIM: degrees to the right, and up
    WIND=(.80,.08,.62)                              # how his quills lie down in her breath: toward us, and enough to the side to be seen
    def setup(s):
        w=s.w;s.sway=Sway(w,(SX-.1,SZ-.75),2.4,clumps=[clump('fern',FERN,n=3,seed=5,wide=.12,size=.62,curls=False),clump('heather',(-.30,1.78),n=4,seed=3,wide=.14,size=.9)])
    def lens(s,T):
        k=ss(3.3,6.9,T);e=mix(*s.EYE,k)+A([0,s.w.y(SX,SZ),0]);th,up=(math.radians(v) for v in mix(*s.AIM,k));return cam(e,e+1.6*A([math.sin(th)*math.cos(up),math.sin(up),-math.cos(th)*math.cos(up)]),50,T,hand=0,lens=.0018,focus=mix(1.68,1.45,k))
    def feet(s,T,d):
        """his feet stay where they are while he looks round, and step over one after the other when he turns to the hill"""
        o=[]
        for i,t in((0,5.82),(1,5.89)):
            y=-.24-.80*ss(t-.07,t+.07,T);a=y-d['yaw'];x=A(d['feet'][i],float);c,n=math.cos(a),math.sin(a);o.append(A([x[0]*c+x[2]*n,x[1]+.030*math.sin(math.pi*min(max((T-t+.07)/.14,0),1)),-x[0]*n+x[2]*c]))
        return {**d,'feet':A(o)}
    def bird(s,T):
        """flutters in from the left over the hilltop from 4.70 on, brakes, lands on 5.00 with a bounce; stretches on 5.18, dips on 5.49, turns its head to him on 5.68"""
        if T<4.69:return None
        w=s.w;n=lambda *v:float(np.interp(T,s.WHEN,v));fly=1-ss(4.99,5.03,T)
        off=n(-.93,-.76,-.61,-.475,-.36,-.265,-.185,-.115,-.05,0.);h=n(.040,.045,.055,.045,.060,.050,.065,.060,.040,0.);near_=n(.35,.30,.25,.20,.155,.115,.075,.04,.012,0.)          # how far to the left, how high, how much nearer to us
        hop_=.035*max(1-((T-5.088)/.052)**2,0.);h+=hop_;air=min(h,.07);at=on(w,*s.TOP)+s.FAR*off+A([-.17,0,.98])*near_;at[1]=w.y(*s.TOP)+h-air if h>.001 else at[1]
        beat=math.cos(2*math.pi*7.5*(T-5.)-.35);out=1-ss(5.02,5.15,T);hit=ss(4.975,5.005,T)*(1-ss(5.03,5.075,T))+.5*ss(5.11,5.14,T)*(1-ss(5.15,5.20,T));brake=ss(4.86,4.96,T)*fly
        return winged(w.bird,out,.10+.85*beat,at,ground=w.y,**Q.mixed(Q.fidget(T,5.,.25,home=.10,every=1.9),dict(yaw=1.35-.30*ss(4.90,5.03,T),size=3.2,air=air,tuck=1-.75*ss(4.90,4.98,T),spread=.9*out,fan=.75*brake+.3*hit,lean=.12*fly-.45*brake+.16*hit,crouch=.75*hit+1.0*fall(T,5.49,.13),stretch=.05+.6*fall(T,5.18,.17),thin=.4*fall(T,5.18,.17),bow=.75*fall(T,5.49,.13),flick=.35*fall(T,5.18,.12)-.2*fall(T,5.49,.12)+.25*hop_/.035,turn=.35*ss(5.06,5.17,T)-.62*ss(5.60,5.71,T),nod=.10*ss(5.60,5.71,T),tilt=.12*ss(5.60,5.71,T),wide=.5)))
    WHEN=[4.70+k/30 for k in range(10)]               # nine pictures in the air, the tenth on the ground
    def him(s,T):
        O={**OPEN,'yaw':-.32};S=lambda q,**k:{**q,**{a:A(v,float) if np.ndim(v) else v for a,v in k.items()}}          # the same arms as in the last picture of hello
        one=S(O,hands=[(-.222,.170,.066),(.184,.212,.062)],smile=1.15,squash=1.035,lift=.034,tilt=.10);two=S(O,hands=[(-.208,.126,.070),(.174,.166,.064)],smile=.6,squash=1.015,lift=.031,tilt=.07,spike=.9);three=S(O,hands=[(-.186,.082,.074),(.156,.118,.064)],smile=.2,squash=.99,lift=.028,tilt=.03,spike=.8)
        L=S(three,yaw=-.72,tilt=.14,hands=[(-.205,.132,.075),(.146,.096,.040)],smile=.2,squash=1.03,lift=.032);R=S(three,yaw=.30,tilt=-.10,hands=[(-.165,.088,.050),(.162,.134,.088)],smile=-.15,squash=1.02,lift=.032)
        SAD=S(O,yaw=-.10,squash=.99,lift=.036,lean=.12,smile=-.75,spike=.5,tilt=.06,hands=[(-.056,.116,.122),(.064,.112,.118)],feet=_h(.080,0,.045));SIGH=S(SAD,squash=.94,lift=.030,yaw=-.22,lean=.15);HEAR=S(SAD,squash=1.05,lift=.040,yaw=-.40,lean=.02,smile=-.1,spike=.8,tilt=-.05)
        SEE=S(O,yaw=-.95,squash=1.13,lift=.056,lean=-.06,tilt=.02,smile=1.8,spike=1.3,hands=[(-.206,.232,.085),(.210,.240,.010)],feet=_h(.076,.012,.036));UPP=S(SAD,squash=1.055,lift=.043,lean=.03,yaw=0.,smile=-.45,hands=[(-.092,.158,.104),(.098,.156,.100)]);LOOK=S(HEAR,squash=1.09,lift=.046,yaw=-.74,lean=-.09,smile=.35,spike=1.,tilt=.02,hands=[(-.060,.128,.118),(.066,.124,.114)]);RUN=S(CROUCH,yaw=-.98,squash=.94,lift=.004,lean=.40,tilt=0.,smile=1.7,spike=.85,hands=[(-.176,.236,-.058),(.182,.205,-.078)],feet=[(-.074,0,.085),(.080,0,-.045)])
        d=keys(T,(1.85,O),(1.95,O),(2.09,S(O,hands=ARMS+A([0,.016,.010]),squash=1.075,tilt=.16)),(2.26,O),(2.95,O),(3.14,S(O,tilt=-.03,yaw=-.40)),(3.36,S(O,tilt=.04,smile=1.6)),(3.51,one,'hit'),(3.60,one),(3.69,two,'hit'),(3.76,two),(3.85,three,'hit'),(3.90,three),(3.99,L,'hit'),(4.20,L),(4.34,R,'hit'),(4.54,R),(4.75,UPP),(4.797,UPP),(4.845,S(SAD,squash=.925,lift=.027,lean=.17,yaw=-.08,hands=[(-.050,.092,.124),(.058,.088,.120)]),'hit'),(5.06,SAD),(5.10,SAD),(5.34,SIGH),(5.56,SIGH),(5.72,HEAR),(5.77,HEAR),(5.90,LOOK),(5.98,LOOK),(6.025,S(SEE,squash=1.15,hands=A(SEE['hands'])+A([0,.012,0])),'hit'),(6.05,S(SEE,squash=1.15,hands=A(SEE['hands'])+A([0,.012,0]))),(6.115,S(SEE,squash=1.085,lift=.048)),(6.165,S(SEE,squash=1.12,hands=A(SEE['hands'])+A([0,.012,0]))),(6.205,S(SEE,squash=1.08,lift=.048)),(6.27,S(SEE,squash=1.12)),(6.335,RUN,'hit'),(6.52,RUN),(6.60,S(RUN,squash=.82,lift=.0,lean=.20)),(6.67,S(RUN,squash=1.06,lift=.024,lean=.56),'hit'))
        k=puffs(T-.035);z=.030*k-.006*settle(T,3.45,f=1.6,down=.2)+keys(T,(6.52,0.),(6.60,-.034),(6.67,.050,'hit'));d['lean']=d['lean']+.12*k;d['lift']=d['lift']+.006*k
        d['tilt']=d['tilt']+.17*s.wag(T)/.085;d['yaw']=d['yaw']-.12*s.wag(T)/.085;d,off=shifted(lively(d,T,.7,(4.64,5.36)),z);d=s.feet(T,d);return posed(d,on(s.w,*s.HIM)+rot(d['yaw'])@off+A([0,.019*max(1-((T-6.160)/.040)**2,0.),0]))          # one little hop on his toes, down again on 6.20
    def wag(s,T):return keys(T,(6.33,0.),(6.40,.085),(6.49,-.085),(6.58,0.))          # his bottom: one side on 6.40, the other on 6.49
    def draw(s,T):
        w=s.w;k=puffs(T);air=dict(strength=1.,breath=.4,dir=(BREATH[0],BREATH[2]),speed=5.);blow={**air,'gusts':[(2.35,1.8,.10),(2.69,2.8,.30)]};perch=on(w,*s.MOSS,.05);cap_=on(w,*s.CAP);P=s.him(T)
        eyesgo(T,P,(1.85,(-.05,.20)),(2.05,cap_+A([0,.12,0])),(2.52,(-.05,.20)),(3.10,perch),(3.42,(.05,.12)),(3.80,(.0,-.20)),(3.96,perch),(4.31,cap_+A([0,.10,0])),(4.80,(.05,-.60)),(5.30,(-.35,-.45)),(5.81,(-.70,.55)),(5.93,(-.78,.72)),(6.10,(-.66,.62)),d=.11)
        real=w.him;w.him=B_=Body(real,s.WIND,1.05*k,1+.60*ss(5.93,6.04,T),palm=1-ss(4.55,4.8,T)+ss(5.96,6.03,T),wag=s.wag(T));B_.T,B_.ground=T,P.at[1]
        front=on(w,-.225,.10)+A([.45,.55,1.05]);lit=ss(4.40,5.0,T);bib=on(w,*s.TOP)+A([.45,.42,.75])          # lit: with the bird comes a small light on its white bib and a ray of sun on its breast
        try:s.show(T,P,things=[moved_(theblade(w,T,of=s.sway,wind={**air,'gusts':[(2.35,.25,.10),(2.69,.42,.25)]}),(-.105,-.004,-.11)),w.things.cushion(on(w,*s.MOSS,-.006),.4,size=.80),w.things.cap(cap_+A([0,.03,0]),.3,size=1.),shell(w,cap_,T,stalks=0.,eyes=0.,feelers=0.,mouth=0.),s.bird(T),feather(w,T,s.MOSS)],far=[redhill(w,T),s.sway.mesh(T,wind=blow)],loose=[chaff(w,T)],gaps=[*SHADE,((-.9,-1.2),1.0,.9),*([((.17,.53),.36,.10*lit)] if lit>.02 else [])],key=.8,more=[(on(w,*s.GLOW),.25,A([1.,.80,.50])*5.,1.),(front,.12,A([1.,.90,.75])*1.6,0.),*([(bib,.08,A([1.,.94,.84])*2.*lit,0.)] if lit>.02 else [])])
        finally:w.him=real
        return s.lens(T)
ALL=[hello,breath]
BLOW=[]
