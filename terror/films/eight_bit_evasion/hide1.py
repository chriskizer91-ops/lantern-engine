"""You Can't See Me, the first two shots: hello (he throws his arms open and everybody hides) and breath (was that hill breathing?). 0.00 to 6.67"""
from clearing import *
from kit8 import _h
from terror8 import _T
SNAIL=dict(yaw=-.70,hand=1,size=1.75);SHUT=.026                  # SHUT: how much higher the shell lies when it is shut, so that it rests on the round red cap and not in it
SHADE=[((SX-.05,SZ+.1),0,1.05),((.52,1.50),.24,.62)]            # the sun on the clearing and on the red hill only: the brown ant hill stays in the shade
# ---------------------------------------------------------------- the red hill breathes
def lungs(T):
    """how full the sleeping hill is, 0..1: it fills up while he waves, breathes out in two steps on 2.35 and 2.69, rests, and slowly fills again"""
    return .30+.70*ss(-.2,2.0,T)+.12*ss(1.95,2.24,T)-.50*ss(2.26,2.45,T)-.62*ss(2.60,2.79,T)+.80*ss(3.3,7.2,T)+.05*settle(T,2.42,f=3.2,down=.12)+.05*settle(T,2.76,f=3.2,down=.2)
puffs=lambda T:max(fall(T,2.36,.10)*.8,fall(T,2.70,.24))          # how hard its breath blows
TAIL=dict(tail=-1.2,tailside=1.,tailbend=2.6)                     # laid closer, so that no tail lies beside the hill
def redhill(w,T,**k):
    b=lungs(T);v,f=hill(w,T,**TAIL,breath=-.3+2.*b,plump=1.35+.3*b,ruffle=.40*puffs(T),**k);v=v.copy();c=on(w,*DEN)
    v[:,:3]=c+(v[:,:3]-c)*A([.98+.055*b,.90+.21*b,.98+.055*b]);return v,f          # the whole hill swells, and sinks
BREATH=(.33,.12,.94)                                               # which way its breath blows: from the hill over him toward us
def chaff(w,T,n=34):
    """dry needles and bits of moss that her breath carries past him, over the ground toward us, one puff on each step. rows for loose=[...]"""
    o=[]
    for j,t0 in enumerate((2.33,2.66)):
        t=T-t0
        if not 0<t<2.4:continue
        q=np.random.default_rng(40+j).random((n,9));go=(.55+.75*q[:,2])*(1-np.exp(-t/(.40+.25*q[:,3])))*(1+.35*j);x=-.05+1.05*q[:,0]+BREATH[0]*go;z=1.95+.35*q[:,1]+BREATH[2]*go;up=(.03+.20*q[:,4])*np.clip(t/.18,0,1)*np.exp(-t/.55)*(1+.3*np.sin(9*t+q[:,5]*6.3));y=A([w.y(a,b) for a,b in zip(x,z)])+.004+up
        a=q[:,6]*6.28+(q[:,7]-.5)*22*(1-np.exp(-t/.5));e=(q[:,8]-.5)*np.minimum(up/.03,1);L=(.007+.007*q[:,3])*(1-ss_(1.7,2.3,t+.3*q[:,5]));d=np.stack([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)],1);u=np.stack([-np.sin(a),0*a,np.cos(a)],1);h=np.cross(d,u);r=np.zeros((n,20),np.float32);r[:,:3]=np.stack([x,y,z],1);r[:,3:6]=d*L[:,None];r[:,6:9]=h*(L*.10)[:,None];r[:,9:12]=u*(L*.16)[:,None];r[:,12:15]=np.where(q[:,5:6]<.3,A([[.20,.26,.05]]),A([[.34,.19,.06]]))*(.7+.6*q[:,7:8]);r[:,18]=.6;o.append(r[L>2e-4])
    return np.concatenate(o) if o else None
def feather(w,T,moss):
    """all that is left of the bird: one small feather. it swings down onto the empty moss, and the second breath blows it away"""
    t=T-.98
    if t<0 or T>3.7:return None
    k=1-ss(1.0,1.3,t);y=max(.135+.075*(1-math.exp(-t/.10))-.125*t,.066);g=max(T-2.68,0);go=.95*(1-math.exp(-g/.42))*ss(0,.10,g);at=on(w,*moss)+A([.045*math.sin(4.4*t)*k+.02,y,.03+.02*math.cos(3.1*t)*k])+A(BREATH)*A([1,0,1])*go;at[1]+=.16*math.sin(math.pi*min(g/.8,1))*math.exp(-g);at[1]=max(at[1],w.y(at[0],at[2])+.012)
    v,f=w.things.feather(at,R=rot(1.35+.3*math.sin(2.2*t)+3*go,.40*math.cos(4.4*t)*k-6*go,.15+(.60+.30*math.sin(4.4*t+.6))*k),size=.23,T=T,curl=.5);v=v.copy();v[:,6:9]*=.8;return v,f
# ---------------------------------------------------------------- wind in his quills, and pupils that grow
class Windy:
    """stands in for him for one picture: every hair and quill leans over with the wind (k 0..1), big: how large his pupils are (1 as always)"""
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
        X=v[i:i+n*c,:3].reshape(n,c,3).astype(np.float32);r=X[:,:ring].mean(1);d=X[:,-ring:].mean(1)-r;L=np.linalg.norm(d,axis=1)+1e-9;d/=L[:,None];w=s.to.astype(np.float32);x=np.cross(d,w);l=np.linalg.norm(x,axis=1)+1e-6;x/=l[:,None];h=np.random.default_rng(3).random(n)
        a=(np.arctan2(l,d@w)*s.k*(.55+.45*h)).astype(np.float32)[:,None];q=X-r[:,None];t=np.clip((q*d[:,None]).sum(2)/L[:,None],0,1);a=a*(.25+.75*t);x=np.broadcast_to(x[:,None],q.shape);S,C=np.sin(a)[...,None],np.cos(a)[...,None]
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
OPEN=P_(hands=_h(.198,.212,.028),feet=STAND['feet'],squash=1.03,spike=1.,smile=1.,lean=-.04)          # arms wide open: come here!
# ================================================================ hello
class hello(Clearing):
    "he throws his arms open to the bird and the snail, and both are gone"
    name,a,b='hello',0.,1.85
    LAMP=(SX-.40,SZ+.86,.42)                        # a small warm lamp for the bird's dark back
    def bird(s,T):
        """stands on its moss with its back to us, grows tall with fright, and drops out of the picture at 1.02"""
        if T>1.45:return None
        w=s.w;t0,t1=.895,1.03;u=min(max((T-t0)/(t1-t0),0),1);off=max(T-1.06,0)*1.3;a=on(w,*PERCH,PERCHUP);b=on(w,SX-.40-off,SZ+.68)
        at=mix(a,b,u);at[1]=a[1]+(b[1]-a[1])*u*u+.045*4*u*(1-u)*(1-u);fr=ss(.56,.72,T)*(1-ss(.78,.86,T));dip=ss(.77,.86,T)*(1-ss(.88,.93,T));fly=ss(.89,.94,T);low=ss(.96,1.05,T)
        return w.bird.pose(at,**Q.mixed(Q.fidget(T,2.,home=-.50),dict(yaw=2.55+.35*u,stretch=.75*fr,thin=.6*fr,wide=fr,crouch=.75*dip,flat=low,lean=.25*dip+.30*fly*(1-low),wings=.18*fr+.70*fly*(1-low),flap=.4*math.sin(T*60)*fly*(1-low),flick=.3*fr-.2*dip,fan=.6*fly,nod=.2*fly,tuck=fly*(1-low))))
    def gone(s,T):
        """what he looks at when the bird has gone: the feather"""
        f=feather(s.w,max(T,1.),PERCH);return f[0][:,:3].mean(0).astype(float)
    def snail(s,T):
        """one eye slides in on 1.51, the other on 1.71, and then the shell drops down and rocks"""
        a,b=ss(1.42,1.525,T),ss(1.615,1.725,T);p=.10*a+.90*ss(1.66,1.83,T);u=max(T-1.80,0);rock=ss(1.75,1.84,T)*math.exp(-u/.22)
        return s.w.snail.pose(on(s.w,*TOAD,TOADUP+SHUT*p),**Q.mixed(Q.sfidget(T,2.,lean=(.40,.42)),SNAIL,dict(stalks=(1-b,1-a),eyes=(1-ss(1.64,1.71,T),1-ss(1.45,1.51,T)),pull=p,feelers=1-ss(1.60,1.72,T),mouth=1-ss(1.60,1.70,T),tilt=.16*rock*math.sin(2*math.pi*3.4*u),pitch=.09*rock*math.cos(2*math.pi*3.1*u))))
    def draw(s,T):
        w=s.w;at=on(w,*HIM);perch=on(w,*PERCH,.17);toad=on(w,*TOAD,.13)
        look1={**STAND,'yaw':-.30,'tilt':.05,'smile':.9,'hands':A(_h(.118,.050,.090))};look2={**look1,'yaw':.06,'tilt':-.06,'squash':1.02}
        dip={**CROUCH,'squash':.82,'lean':.08,'yaw':-.05,'hands':A(_h(.120,.045,.095)),'spike':.65,'smile':.9};top={**TIPTOE,'squash':1.11,'lift':.036,'yaw':-.05,'hands':A(_h(.172,.290,.015)),'smile':1.,'spike':1.25,'lean':-.10};up={**top,'squash':1.07,'lift':.030,'hands':A(_h(.186,.268,.018)),'spike':1.1}
        d=keys(T,(0.,look1),(.12,look1),(.30,look2),(.38,look2),(.50,dip),(.71,top,'out'),(.86,{**up,'tilt':.05}),(1.00,{**up,'tilt':-.03}),(1.12,{**up,'tilt':.02,'spike':1.2}),(1.34,{**OPEN,'yaw':-.16,'tilt':.06,'lift':.012}),(1.50,{**OPEN,'yaw':.0,'tilt':-.02}),(1.85,{**OPEN,'yaw':.04,'tilt':-.05,'smile':.9}))
        P=posed(lively(d,T,.7),at);eyesgo(T,P,(0,perch),(.24,toad),(.52,(-.10,.30)),(1.16,s.gone(T)),(1.46,toad),(1.82,(.12,.20)))
        s.show(T,P,things=[theblade(w,T,of=s.sway,wind=.4),*props(w),s.bird(T),s.snail(T),feather(w,T,PERCH)],far=[redhill(w,T),s.sway.mesh(T,wind=.4)],gaps=SHADE,more=[(on(w,*s.LAMP),.08,A([1.,.78,.50])*2.4,0.),Q.glim(on(w,*TOAD,TOADUP),homeeye(w),1.3)]);return home(w,T)
# ================================================================ breath
class breath(Clearing):
    "the red hill breathes out and he does not notice. he looks for them, and then a head pops up on the brown hill"
    name,a,b='breath',1.85,6.67
    TOP=(-.34,.12)                                  # where the bird looks over the brown hill
    HIM=(SX+.265,SZ+.10);MOSS=(SX-.35,SZ+.25);CAP=(SX+.535,SZ+.14)         # for this camera everything stands a hand further apart: the blade never crosses his face, the red cap does not hide his feet, the empty moss is in the picture
    GLOW=(-.90,-1.90,.8)                            # a glow in the mist behind the brown hill: the bird stands dark against it
    def setup(s):
        w=s.w;s.sway=Sway(w,(SX-.1,SZ-.75),2.4,clumps=[clump('fern',FERN,n=3,seed=5,wide=.12,size=.62,curls=False),clump('heather',(-.30,1.78),n=4,seed=3,wide=.14,size=.9)])
        g=w.y(SX,SZ);e=A([.22,g+.58,4.55]);th,up=math.radians(13.),math.radians(-8.);s.eye=e;s.to=e+1.75*A([math.sin(th)*math.cos(up),math.sin(up),-math.cos(th)*math.cos(up)])
    def feet(s,T,d):
        """his feet stay where they are while he looks round, and step over one after the other when he turns to the hill"""
        o=[]
        for i,t in((0,5.60),(1,5.80)):
            y=-.18-.90*ss(t-.09,t+.09,T);a=y-d['yaw'];x=A(d['feet'][i],float);c,n=math.cos(a),math.sin(a);o.append(A([x[0]*c+x[2]*n,x[1]+.035*math.sin(math.pi*min(max((T-t+.09)/.18,0),1)),-x[0]*n+x[2]*c]))
        return {**d,'feet':A(o)}
    def bird(s,T):
        if T<4.86:return None
        w=s.w;u=ss(4.89,5.02,T);return w.bird.pose(on(w,*s.TOP,-.030-.18*(1-u)),**Q.mixed(Q.fidget(T,5.,home=.42,every=.62),dict(yaw=.55,size=2.2,stretch=.35*u+.4*fall(T,5.0,.12),wide=.4)))
    def draw(s,T):
        w=s.w;at=on(w,*s.HIM);k=puffs(T);air=dict(strength=1.,breath=.4,dir=(BREATH[0],BREATH[2]),speed=5.);blow={**air,'gusts':[(2.35,1.8,.10),(2.69,2.8,.30)]};perch=on(w,*s.MOSS,.05);toad=on(w,*s.CAP,.10)
        O={**OPEN,'yaw':-.18};L={**O,'yaw':-.62,'tilt':.10,'smile':.55,'hands':A([(-.190,.150,.045),(.150,.115,-.030)]),'spike':.9};R={**O,'yaw':.16,'tilt':-.08,'smile':.1,'hands':A(_h(.170,.100,.060)),'spike':.8};SAD={**STAND,'yaw':-.05,'squash':.94,'lean':.08,'smile':-.6,'spike':.55,'hands':A(_h(.125,.030,.075)),'tilt':.0}
        TURN={**SAD,'yaw':-.95,'squash':.99,'lean':.0,'smile':.0,'spike':.8};SEE={**STAND,'yaw':-1.0,'squash':1.12,'lift':.012,'smile':1.,'spike':1.3,'lean':-.12,'hands':A([(-.180,.195,.030),(.145,.180,.075)])};LOW={**CROUCH,'yaw':-1.05,'squash':.80,'lean':.16,'smile':1.,'spike':1.05,'open':.84,'hands':A([(-.135,.060,.085),(.130,.060,.060)])}
        RUN={**CROUCH,'yaw':-1.12,'squash':.96,'lean':.35,'lift':.0,'smile':1.,'spike':1.,'open':.84,'hands':A([(-.115,.050,.150),(.125,.145,-.060)]),'feet':A([(-.070,0,.095),(.078,0,-.055)])}          # ready to run: one foot and one hand in front, the other arm drawn back
        d=keys(T,(1.85,{**O,'yaw':-.10}),(2.28,O),(2.42,{**O,'lean':.03}),(2.60,{**O,'lean':.0}),(2.78,{**O,'lean':.13,'hands':A(_h(.195,.185,.065))}),(3.30,{**O,'lean':-.03}),(3.80,{**O,'smile':.85}),(3.99,L,'hit'),(4.18,L),(4.34,R,'hit'),(4.50,R),(4.82,SAD),(5.02,SAD),(5.10,{**SAD,'spike':1.,'squash':1.}),(5.48,{**SAD,'spike':.9,'squash':1.,'smile':-.2,'yaw':-.35}),(5.84,TURN),(5.90,{**TURN,'squash':.95}),(5.99,SEE,'hit'),(6.06,SEE),(6.21,LOW),(6.23,LOW),(6.33,RUN,'hit'),(6.54,RUN),(6.68,{**RUN,'squash':.86,'lean':.40}))
        wig=ss(6.06,6.14,T)*(1-.55*ss(6.26,6.34,T))*(1-ss(6.54,6.62,T));d['tilt']=d['tilt']+.13*wig*math.sin(2*math.pi*5.4*(T-6.06));d=s.feet(T,lively(d,T,.7,(3.46,3.70,4.64,5.36)))
        P=posed(d,at);eyesgo(T,P,(1.85,(.12,.20)),(3.93,perch),(4.28,toad),(4.80,(.05,-.55)),(5.22,(-.75,.10)),(5.50,(-.5,.5)),(5.84,(-.62,.50)))
        real=w.him;w.him=Windy(real,BREATH,.85*k,1+.60*ss(5.95,6.10,T))
        try:s.show(T,P,things=[theblade(w,T,of=s.sway,wind={**air,'gusts':[(2.35,.25,.10),(2.69,.42,.25)]}),w.things.cushion(on(w,*s.MOSS,-.006),.4,size=.80),w.things.cap(on(w,*s.CAP,.03),.3,size=1.),w.snail.pose(on(w,*s.CAP,TOADUP+SHUT),**SNAIL,pull=1.,stalks=0.,eyes=0.,feelers=0.,mouth=0.,**Q._salive(T,2.)),s.bird(T),feather(w,T,s.MOSS)],far=[redhill(w,T),s.sway.mesh(T,wind=blow)],loose=[chaff(w,T)],gaps=[*SHADE,((-.9,-1.2),1.0,.9)],more=[(on(w,*s.GLOW),.25,A([1.,.80,.50])*5.,1.)])
        finally:w.him=real
        return cam(s.eye,s.to,52,T,hand=0,lens=.0018,focus=1.70)
ALL=[hello,breath]
BLOW=[]
