"""act 5, wood B by moonlight, then inside the earth of wood C. 79.95 to 95.95. he asks for a fall and gets one. a walk for two. the third tumble never lands: his friend has made his bed. he climbs out with an idea."""
from kit8 import *
from kit8 import _h
from terror8 import ER,CB,RB,_cones
from act4 import Stony,pool,ROCK,RY
STONE=ROCK;STY=RY                      # wood B: the hole in the big round stone, the same as at the end of act 4
SY5=.02                                        # which way the earth is cut open at the bed: straight to the camera
# ---------------------------------------------------------------- small things only this act needs
def lid(P,j,op):
    """one eyelid pair of his own for eye j (0 screen left, 1 right when he faces us), so that he can open just ONE eye. goes into things=[...]"""
    V,F,b=[],[],0;E=EYE[j]
    for up,a in((1,1.37),(-1,.70)):
        sh=(1-op)*a;ang=np.linspace(-np.pi/2,np.pi/2,26);lim=np.pi*.5-sh*np.pi*.5;th=lim+(np.pi*.62-lim)*np.linspace(0,1,12);X,Y=np.meshgrid(th,ang,indexing='ij');p=np.stack([np.sin(Y),up*np.sin(X)*np.cos(Y),np.cos(X)*np.cos(Y)],-1).reshape(-1,3);o=np.zeros((len(p),12),np.float32);o[:,:3]=P.out(p@P.B.T*ER*1.06+P.body(E));o[:,3:6]=p@P.B.T@P.R.T/P.size;o[:,6:9]=[.030,.019,.026];o[:,9]=.36;o[:,11]=15;i=np.arange(11*26).reshape(11,26)[:,:-1].ravel();V.append(o);F.append(np.concatenate([np.stack([i,i+1,i+26],1),np.stack([i+1,i+27,i+26],1)])+b);b+=len(o)
        r=np.random.default_rng(31+j+up);m=420;u,w=r.random(m),r.random(m);rn=r.normal(size=(m,3));th=lim+(np.pi*.60-lim)*u;an=-np.pi/2+np.pi*w;p=np.stack([np.sin(an),up*np.sin(th)*np.cos(an),np.cos(th)*np.cos(an)],-1);n=p@P.B.T;q=n*ER*1.055+P.body(E);d=n*.35+A([0,up*.9,.0])@P.B.T+rn*.16;d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,rn+.01);sd/=np.linalg.norm(sd,axis=1,keepdims=True);o,g=_cones(q,d,sd,.006+.004*w,np.full(m,.00055),np.tile(A([0,-.2*up,0]),(m,1)),np.tile(A([.020,.014,.020]),(m,1)),np.tile(A([.10,.065,.07]),(m,1)),.32,15);o=o.astype(np.float32);o[:,3:6]=o[:,3:6]@(P.R.T/P.size);o[:,:3]=P.out(o[:,:3]);V.append(o);F.append(g+b);b+=len(o)
    return np.concatenate(V),np.concatenate(F).astype(np.uint32)
def turned(P,M,c,d=(0,0,0)):
    """he is carried along when the thing he lies on turns by M about c and moves by d"""
    P.at=A(c)+M@(P.at-A(c))+A(d);P.R=M@P.R;return P
def planted(P,k,w,hand=False):
    """hand or foot k stays at the place w in the world"""
    q=(A(w,float)-P.at)@P.R/P.size**2;(P.hands if hand else P.feet)[k]=q;return P
def motes(T,at,wide,high,n=40,seed=3,col=(.4,.6,.95),size=.0026,rise=.03,puff=None):
    """dust that hangs in a moonbeam, drifting. gives rows for loose=[...]"""
    r=np.random.default_rng(seed);q=r.random((n,6));y=(q[:,1]+rise*T*(.4+q[:,3])/high)%1.;x=(q[:,0]-.5)*2*wide+.012*np.sin(T*(.5+q[:,2])+q[:,3]*9);z=(q[:,2]-.5)*2*wide+.012*np.cos(T*(.4+q[:,3])+q[:,0]*9);c=np.stack([at[0]+x,at[1]+y*high,at[2]+z],1);k=np.sin(np.pi*y)**.5*(.55+.45*np.sin(T*(1+2*q[:,4])+q[:,5]*6.3));an=T*(q[:,3]-.5)*2+q[:,4]*6;o=np.zeros((n,20),np.float32);h=size*(.35+.65*q[:,5])*.5;o[:,:3]=c;o[:,3]=np.cos(an)*h;o[:,5]=np.sin(an)*h;o[:,7]=h;o[:,9]=-np.sin(an)*h;o[:,11]=np.cos(an)*h;o[:,12:15]=.4;o[:,15:18]=A(col)*np.maximum(k,.05)[:,None];o[:,18]=.6;return o
def glints(eye,at,y,size,T,n=15,stir=1.,col=(1.0,1.15,1.35),glow=1.):
    """the moon in the pool, as the camera at eye sees it round the point at: a round light broken into slivers that slide about"""
    e=A(eye,float);c=A([at[0],y,at[1]]);d=c-e;f=A([d[0],0,d[2]]);L=np.linalg.norm(f);f/=L;s=A([-f[2],0,f[0]]);sl=(e[1]-y)/L;V,F=[],[];b=0
    for i in range(n):
        v=(i+.5)/n*2-1;w=math.sqrt(max(1-v*v,0));w*=1+.10*stir*math.sin(T*2.3+i*1.9);x0=.12*stir*size*math.sin(T*1.7+i*2.4)*(.3+abs(v));h=size/n*(1.12-stir*(.05+.42*(1-i/(n-1)))*(.6+.4*math.sin(T*2.9+i*3.1)));p=c+f*(v*size/sl);m=10;q=np.linspace(-1,1,m);hh=h/sl*np.sqrt(np.maximum(1-q*q,0));A_=p+s*(q*w*size+x0)[:,None]-f*hh[:,None];B_=p+s*(q*w*size+x0)[:,None]+f*hh[:,None];o=np.zeros((2*m,12),np.float32);o[:m,:3]=A_;o[m:,:3]=B_;o[:,4]=1;o[:,6:9]=A(col)/max(col);o[:,9]=.9;o[:,10]=glow;k=np.arange(m-1);V.append(o);F.append(np.concatenate([np.stack([k,k+1,k+m],1),np.stack([k+1,k+m+1,k+m],1)])+b);b+=2*m
    return np.concatenate(V),np.concatenate(F).astype(np.uint32)
def cry(T,t,up=.07,stay=.5,back=.6,deep=.6):
    """the three blades go down one, two, three on the sigh that starts at t"""
    return [deep*ss(t+i*.09-up,t+i*.09+.03,T)*(1-ss(t+stay+i*.09,t+stay+back+i*.09,T)) for i in range(3)]
# ================================================================ by the stream
W5=lambda z:float(np.interp(z,[-.2,.3,.6,.9,1.25,1.7,2.1,2.9],[.050,.040,.030,.021,.013,.004,-.006,-.022]))       # how high the water stands (as in act 4)
def mirror(x=(-1.0,1.42),z=(-.05,2.95)):
    """the pool when nothing moves: a black mirror lying on the water (as in act 4)"""
    a=np.linspace(*x,14);b=np.linspace(*z,40);X,Z=np.meshgrid(a,b,indexing='ij');P=np.stack([X,np.vectorize(W5)(Z)+.0045,Z],-1).reshape(-1,3);m=len(b);i=(np.arange(len(a)-1)[:,None]*m+np.arange(m-1)[None]).ravel();o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,4]=1;o[:,6:9]=(.085,.105,.135);o[:,9]=.03;o[:,11]=17;return o,np.concatenate([np.stack([i,i+1,i+m],1),np.stack([i+1,i+m+1,i+m],1)]).astype(np.uint32)
def moonin(on,eye,far,r,glow=9.):
    """a full moon hung so that the lens sees it in the water at `on` (x,z)"""
    p=A([on[0],W5(on[1])+.0045,on[1]]);d=p-A(eye,float);d[1]*=-1;d/=np.linalg.norm(d);return disc(p+d*far,p,r,(1.,.96,.88),glow)
def ripple(T,t0,x,z,r0,much=1.,speed=.34):
    """a ring that runs out over the pool"""
    t=T-t0
    if t<=0 or t>1.8:return None
    q=much*math.exp(-t/.8)*min(t/.05,1)
    if q<.03:return None
    v,f=ring((x,W5(z)+.0052,z),r0+speed*t**.86,wide=.014+.014*t,high=.0055,fade=q);v=v.copy();v[:,6:9]=(.10,.12,.155);v[:,9]=.03;v[:,11]=17;return v,f
class N5(Shot):
    wood,light='B','moon'
    def who(s,stone=False):
        """act 4 changes his friend from earth to stone and back: say which one it is now"""
        w=s.w
        if not hasattr(w,'five'):w.five=(Friend(w.y),getattr(w,'stony',None) or Stony(w))
        w.fr=w.five[1 if stone else 0]
class stroll(N5):
    """plop! the first fall he asked for. he comes up beaming, and the three blades bow and lean on him"""
    name,a,b='stroll',79.95,81.94
    def setup(s):s.who(True);s.g=A([STONE[0],s.w.fr.top(*STONE),STONE[1]]);s.y=STY;s.pool=pool()
    def draw(s,T):
        w=s.w;s.who(True);y=keys(T,(79.95,-.115),(80.08,-.31,'out'),(80.14,-.31),(80.33,-.02),(80.47,-.075),(80.64,-.085),(80.94,-.065),(81.30,-.085),(81.62,-.065),(81.94,-.075));h=w.fr.frame(*STONE,s.y)
        d=keys(T,(79.95,{**HANG,'spike':1.0}),(80.05,{**FALL,'smile':1.,'hands':_h(.120,.300,.03)}),(80.17,{**CROUCH,'hands':_h(.120,.200,.03),'spike':1.2}),(80.33,{**UP,'spike':1.3,'gaze':(0,.15),'hands':_h(.150,.275,.05)}),(80.47,{**STAND,'hands':A(_h(.150,.130,.110)),'spike':1.0}),(80.70,{**STAND,'hands':A(_h(.150,.110,.125)),'tilt':-.13,'open':.62,'gaze':(.5,.1),'spike':.7}),(81.00,{**STAND,'hands':A(_h(.150,.110,.125)),'tilt':-.20,'open':.40,'gaze':(.3,.0),'spike':.6}),(81.55,{**STAND,'hands':A(_h(.150,.110,.125)),'tilt':-.15,'open':.45,'gaze':(.2,.0),'spike':.6}),(81.80,{**STAND,'hands':A(_h(.150,.115,.125)),'tilt':-.04,'open':1.,'gaze':(.7,.1),'spike':.85}),(81.94,{**STAND,'gaze':(.7,.1)}));pt=ss(80.72,80.9,T)*(1-ss(81.66,81.8,T));kn=max(math.exp(-((T-t)/.055)**2) for t in(80.94,81.30,81.64));hd=A(d['hands']).copy();hd[1]=mix(hd[1],(.172-.020*kn,.150-.012*kn,.070),pt);d['hands']=hd;d['squash']*=1-.03*kn*pt
        P=posed(alive(d,T,.6),h['c']+A([0,y,0]),s.y+.1*ss(80.5,81.,T));k=ss(80.40,80.75,T)*(1-ss(81.62,81.9,T));dr=[max(a,.5*fall(T,79.95,.10)*(1-ss(80.1,80.3,T))) for a in cry(T,80.47,stay=1.05,back=.35,deep=.46)]
        show(w,T,P,friend=dict(x=STONE[0],z=STONE[1],yaw=s.y,floor=keys(T,(79.95,-.9),(80.0,-.33,'out'),(80.14,-.33),(80.33,-.06),(80.47,-.09),(81.94,-.09)),at=(1.42,-.30),size=1.22,droop=dr,fall=-side(h),wag=.10*math.sin(T*2.2)+.35*math.sin(T*13)*fall(T,80.31,.25)),far=[s.pool]+[ripple(T,t,STONE[0]+.05,STONE[1]+.02,.40,m) for t,m in((79.97,1.),(80.12,.7),(80.33,.8),(80.45,.5))],loose=[crumbs(T,79.95,h['c'],24,.009,.7,1.5,.15,.8,col=(.10,.105,.11),ground=.03)],key=1.5)
        u=ss(80.0,81.9,T);k=.008*settle(T,79.95);return cam(mix((.30,.50+k,2.02),(.36,.46+k,1.80),u),s.g+mix((.035,.055+k,0),(.045,.075+k,0),u),40,T)
class stroll2(N5):
    """a walk for two. he holds one foot out and waits, it slides under. he hops, it hops"""
    name,a,b='stroll2',81.94,84.47
    def setup(s):s.way=Path(s.w,[(1.60,1.10),(1.58,1.36),(1.54,1.60)]);s.q=(1.68,1.86);s.fw=Path(s.w,[(1.90,1.52),(1.94,1.74),(1.90,1.94),(1.78,1.92),s.q]);s.y=.10
    def draw(s,T):
        w=s.w;s.who();c=A([s.q[0],w.y(*s.q),s.q[1]]);L=s.way.L
        fl=keys(T,(81.94,-.16),(82.70,-.16),(82.94,.052,'line'),(83.95,.052),(84.03,.004,'out'),(84.15,.125,'out'),(84.29,.060,'hit'),(84.47,.052));sl=ss(82.66,82.86,T);fd=keys(T,(81.94,.12),(82.29,.27),(82.62,.38),(82.68,.38),(82.87,s.fw.L),(84.47,s.fw.L));q,_=s.fw.at(fd);top=c+A([0,fl,0])
        go=keys(T,(81.94,L-.30),(82.29,L-.13),(82.55,L),(84.47,L));at,_=s.way.at(go);yaw=.12
        if T<82.60:
            P=walk(limp(T),at,yaw,stride=.13*(1-ss(82.35,82.6,T))+.001);P.lift+=.012*bob(T);P.tilt=.09*math.sin(math.pi*limp(T)*2);P.gaze=(.55,-.05);P.spike=.85
            F=keys(T,(82.36,0.),(82.60,1.));P.feet[1]=mix(P.feet[1],(.125,.085,.150),F);P.hands=[mix(a,b_,F) for a,b_ in zip(P.hands,((-.170,.170,.030),(.165,.190,.050)))];P.tilt+=.16*F;P.B=rot(0,P.lean,P.tilt)
        else:
            on=keys(T,(82.94,0.),(83.28,1.,'hit'));a1=top+A([0,.0,0]);x=mix(at,a1,on);x[1]=mix(at[1],a1[1],ss(0,.8,on))+.022*math.sin(math.pi*on)
            j=(T-83.70)/.25;air=.150*4*j*(1-j) if 0<j<1 else 0.;j2=(T-84.13)/.16;
            if 0<j2<1:air=c[1]+.125+(.06-.125)*j2+.09*4*j2*(1-j2)-top[1]
            x=x+A([0,air,0]);wob=math.sin(T*9)
            H={**STAND,'hands':A([(-.170,.170,.030),(.165,.190,.050)]),'tilt':.16,'gaze':(.5,-.7),'spike':.9}
            d=keys(T,(82.60,H),(82.94,{**H,'gaze':(.45,-.8)}),(83.02,{**H,'squash':.95,'tilt':-.10,'gaze':(.2,-.5),'smile':1.}),(83.30,{**STAND,'squash':.94,'gaze':(0,.05)},'hit'),(83.45,{**STAND,'gaze':(0,.1)}),(83.64,{**CROUCH,'squash':.76}),(83.80,{**UP,'gaze':(0,.1)},'out'),(83.95,{**STAND,'hands':A(_h(.150,.200,.04))}),(84.03,{**CROUCH,'squash':.74,'spike':1.15},'out'),(84.18,{**UP,'gaze':(0,.0),'hands':A(_h(.160,.280,.04))}),(84.29,{**STAND,'hands':A(_h(.150,.200,.04))}),(84.36,{**STAND,'squash':.86},'out'),(84.47,STAND))
            P=posed(alive(d,T,.6,seed=.9),x,yaw);k=ss(82.94,83.28,T)
            if 83.28<=T<83.48:u=ss(83.32,83.46,T);planted(P,1,mix(c+A([-.03,fl,-.07]),x+P.R@A([.092,0,.050]),u)+A([0,.035*math.sin(math.pi*u),0]))
            if T<83.28:
                hold=x+P.R@A([.125,.085+.008*wob,.150]);F1=c+A([-.03,fl+.0,-.07]);planted(P,1,mix(hold,F1,ss(82.84,82.94,T)));F0=at+A([-.085,0,.05]);u=ss(82.98,83.28,T);planted(P,0,mix(F0,x+P.R@A([-.090,0,.045]),u)+A([0,.05*math.sin(math.pi*u),0]))
        wg=.10*math.sin(T*2.4)+.30*math.sin(T*14)*(fall(T,83.95,.3)+ss(82.7,82.75,T)*(1-ss(82.9,83.0,T)))
        show(w,T,P,friend=dict(x=q[0],z=q[2],yaw=.14,floor=fl if abs(fl)>.004 else .005,lean=.9*(1-sl),wag=wg,droop=[.15*bob(T)*(T<82.6)+.35*fall(T,84.0,.12)]*3,at=(1.10,-.85)),loose=[crumbs(T,83.95,c,22,.008,.6,.7,.2,.7),crumbs(T,82.94,c,10,.007,.4,.4,.2,.6)]+[crumbs(T,t,q,4,.007,.3,.35,.16,.7,seed=int(t*50)) for t in(82.70,82.76,82.82,82.88)],key=1.5)
        u=ss(81.94,83.4,T);k=.010*settle(T,83.95);return cam(mix((1.60,.92+k,3.16),(1.66,.80+k,3.34),u),mix((1.70,.36+k,1.55),(1.68,.455+k,1.82),u),38,T)
class bow(N5):
    """they bow again, and so do his eyelids. it has been a long day. a yawn, and the moon in the pool"""
    name,a,b='bow',84.47,87.15
    def setup(s):s.way=Path(s.w,[(1.30,1.62),(1.36,1.86),(1.46,2.10)]);s.r=A([.90,0,-.42]);s.pool=mirror();s.on=(.02,.52)
    def draw(s,T):
        w=s.w;s.who();go=keys(T,(84.47,.10),(84.64,.10),(84.94,.19),(85.02,.19),(85.30,.27),(86.44,.27),(86.64,.31),(87.15,.31));at,_=s.way.at(go);y=.38
        f=ss(86.55,86.85,T);q=mix(at+s.r*.335,at,f);q=A([q[0],w.y(q[0],q[2]),q[2]]);fl=keys(T,(84.47,-.16),(86.55,-.16),(86.80,-.02,'out'),(87.02,-.03),(87.15,-.14,'hit'))
        ya=ss(85.50,85.90,T)*(1-ss(86.25,86.50,T));e=keys(T,(84.47,.95),(84.72,.42),(84.94,.50),(85.30,.36),(85.48,.40),(85.75,.05),(86.28,.05),(86.52,.42),(86.64,.36),(86.98,.14),(87.06,.30),(87.15,1.,'hit'))
        d=keys(T,(84.47,{**STAND,'spike':.8}),(84.72,{**STAND,'spike':.55,'tilt':-.10,'lean':.10}),(85.30,{**STAND,'spike':.5,'tilt':-.06,'lean':.10}),(85.48,{**STAND,'spike':.5,'squash':.94}),(85.90,{**STAND,'squash':1.13,'lean':-.16,'spike':1.05,'hands':A(_h(.175,.265,.02))}),(86.22,{**STAND,'squash':1.12,'lean':-.14,'spike':1.0,'tilt':.07,'hands':A(_h(.180,.260,.02))}),(86.52,{**STAND,'squash':.92,'lean':.10,'spike':.5}),(86.95,{**STAND,'squash':.88,'lean':.13,'spike':.45,'tilt':-.10}),(87.06,{**STAND,'squash':.88,'lean':.08,'spike':.6}),(87.15,{**FALL,'smile':-.6},'hit'));d['open']=1.
        st=max(ss(84.64,84.78,T)*(1-ss(84.80,84.94,T)),0);st2=ss(85.02,85.14,T)*(1-ss(85.18,85.30,T));st3=ss(86.46,86.54,T)*(1-ss(86.56,86.64,T));ft=A(d['feet']).copy();ft[0]+=A([0,.032*(st+st3),.01]);ft[1]+=A([0,.032*st2,.01]);d['feet']=ft;d['tilt']+=.05*(st2-st);d=alive(d,T,.6);d['open']=e;P=posed(d,at+A([0,min(fl+.0,0)*f,0]),y,look=q+A([0,.15,0]) if False else None);P.gaze=(.35*(1-ya),-.25)
        th=[] if ya<.03 else [mouth(P,ya)]
        dr=[.04+.36*x for x in cry(T,84.47,stay=9,deep=1.)];eye=A([2.12,.66,3.20]);u=ss(84.5,87.1,T);eye=eye+A([-.10,-.03,-.22])*u
        show(w,T,P,friend=dict(x=q[0],z=q[2],yaw=y,floor=fl if fl<-.004 else 0.,lean=.6*(1-f),wag=.12*math.sin(T*1.5),droop=dr,fall=-s.r,at=(-.70,.80)),things=th,far=[s.pool,glints(eye,s.on,.043,.080,T,12)],key=1.4)
        return cam(eye,mix(at,(1.25,.3,1.7),.35)+s.r*.10+A([0,.115,0]),36,T)
def mouth(P,k):
    """a yawn: the zigzag opens, dark inside. it lies on his face like the line does"""
    n=60;x=np.linspace(-.050,.050,n);w=np.sqrt(np.maximum(1-(x/.050)**2,0));zz=np.abs(((x+.056)/.0187)%2-1)*2-1;top=.133+zz*.006*(.4+.6*w)+.017*k*w;bot=.127+zz*.005*(.4+.6*w)-.030*k*w;m=9;V=[]
    q=np.linspace(0,1,m)[:,None];Y=top*(1-q)+bot*q;X=np.broadcast_to(x,Y.shape);Z=A([.0,0,0])[0]+np.sqrt(np.maximum(1-((X)/(RB[0]*1.02))**2-((Y-CB[1])/(RB[1]*1.02))**2,.02))*RB[2]+.011
    p=np.stack([X,Y,Z],-1).reshape(-1,3);o=np.zeros((len(p),12),np.float32);o[:,:3]=P.out(P.body(p));o[:,3:6]=P.R@P.B@A([0,0,1.])/P.size;o[:,6:9]=[.050,.006,.008];o[:,9]=.5;i=(np.arange(m-1)[:,None]*n+np.arange(n-1)[None]).ravel();f=np.concatenate([np.stack([i,i+n,i+1],1),np.stack([i+1,i+n,i+n+1],1)]);L=[(o,f)]
    for y in(top,bot):
        z=np.sqrt(np.maximum(1-(x/(RB[0]*1.02))**2-((y-CB[1])/(RB[1]*1.02))**2,.02))*RB[2]+.013;c=np.stack([x,y,z],1);an=np.arange(8)/8*2*np.pi;tg=np.gradient(c,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);u=np.cross(tg,[0,0,1.]);u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9;v=np.cross(tg,u);N=(u[:,None]*np.cos(an)[None,:,None]+v[:,None]*np.sin(an)[None,:,None]);g=(c[:,None]+N*.0022).reshape(-1,3);o=np.zeros((n*8,12),np.float32);o[:,:3]=P.out(P.body(g));o[:,3:6]=N.reshape(-1,3)@P.B.T@P.R.T/P.size;o[:,6:9]=[.42,.022,.020];o[:,9]=.16;o[:,10]=.30;o[:,11]=15;i=(np.arange(n-1)[:,None]*8+np.arange(8)[None]).ravel();i2=(np.arange(n-1)[:,None]*8+(np.arange(8)[None]+1)%8).ravel();L.append((o,np.concatenate([np.stack([i,i2,i+8],1),np.stack([i2,i2+8,i+8],1)])))
    return join(L)
# ================================================================ inside the earth
def night(cut,k=1.,at=(-.9,-.15,1.15),fill=.45):
    """moonlight on the cut earth: cool, from the upper left in front, and a very weak one from the right"""
    return [(cut.at(*at),.16,A([.20,.29,.50])*k,0.),(cut.at(1.1,.8,1.3),.25,A([.10,.10,.20])*fill*k,0.)]
class falls3(Shot):
    """the three deepest stairs. we fall with him. he squeezes his eyes shut and waits for the bump"""
    name,a,b,wood,light='falls3',87.15,87.95,'C','moon';ex=1.25
    N=(87.15,87.44,87.64,87.95)
    def setup(s):
        w=s.w;s.cut=Cut(w.y,SEAT[0]-.12,SEAT[1]+.05,SY5,high=2.6,back=.42);s.R=[(-1.00,-.40,0,.32),(-.62,-.02,.0,.70),(-.24,.62,.34,1.10),(.24,.62,.5,2.5)];s.P=[(-.72,.32),(-.33,.70),(.04,1.10),(.43,1.92)];s.far=[s.cut.open(s.R)];s.pts=[s.cut.at(u,v+.004,-.20) for u,v in s.P]
    def draw(s,T):
        w,c=s.w,s.cut;p,i,u,h=bumps(T,s.N,s.pts,.10);q=ss(87.64,87.78,T);Z={**SIT,'hands':A([(-.055,.075,.120),(.055,.075,.120)]),'feet':_h(.055,.045,.100),'smile':-1.,'spike':1.45,'squash':.90,'lean':.25,'gaze':(0,-.3)}
        d=keys(T,(87.15,{**SIT,'hands':A(_h(.160,.215,.02)),'spike':1.3,'smile':-.6}),(87.30,{**SIT,'hands':A(_h(.165,.235,.02)),'spike':1.35,'smile':-.8,'gaze':(.5,-.6)}),(87.64,{**SIT,'hands':A(_h(.160,.215,.02)),'spike':1.35,'smile':-1.,'gaze':(.4,-.9)}),(87.80,Z),(87.95,Z));d['squash']*=1-.30*h;d['tilt']+=.24*(-1)**i*(1-u)*(i<3);d=alive(d,T,.4);d['open']=keys(T,(87.15,1.),(87.64,1.),(87.76,.03),(87.95,.03))
        P=posed(d,p,SY5+.42);pu0=float((P.at-c.o)@c.X);pv0=float(c.o[1]-P.at[1]);sh=1-min(d['open']*1.4,1);la=[(c.at(pu0-.45,pv0-1.05,.50),.30,A([.80,.88,1.10])*(1-.6*ss(87.65,87.80,T)),0.),(c.at(.43,.2,-.1),.10,(.35,.48,.75),0.),(P.at+A([-.22,.46,.80]),.18,A([.98,.95,1.02])*(1+.5*sh),0.)]
        show(w,T,P,far=s.far,cut=c,loose=[crumbs(T,t,s.pts[j],16,.013,.4,.7,.12,.8,seed=j,ground=float(s.pts[j][1])) for j,t in enumerate(s.N[:3])],more=la,gaps=[((.2,1.3),0.,1.0)])
        k=.014*h*math.sin(T*60);z=ss(87.62,87.93,T);m=np.mean([bumps(min(max(T+e,87.15),87.95),s.N,s.pts,.10)[0] for e in np.linspace(-.10,.10,9)],0);pu,pv=float((m-c.o)@c.X),float(c.o[1]-m[1]);return cam(c.at(pu*.80+.10,pv-.26+.02*z+k,1.14-.34*z),c.at(pu*.85+.08*(1-z)+.05*z,pv-.03-.09*z+k,-.15),50,T)
class Room(Shot):
    """the soft room at the bottom: a shaft straight up, moss, a red cap for a pillow, a feather for a blanket"""
    wood,light='C','moon';V=1.14
    def setup(s):
        w=s.w;c=s.cut=Cut(w.y,SEAT[0]-.12,SEAT[1]+.05,SY5,back=.52);V=s.V;s.R=[(-.18,.18,0,V-.3),(-.52,.29,V-.54,V),(-.30,.28,V-.1,V+.24)];s.far=[c.open(s.R)];s.E=np.stack([c.X,c.Y,c.Z],1)
        b=c.at(0,V-.02,-.25);s.c=b;h=pit.frame(b-A([0,.20,0]),SY5,.245,.2,(0,1,0));v,f=w.fr.column(h,.20);v=np.asarray(v,np.float32).copy();q=(v[:,:3]-b)@s.E;q[:,0]*=1.10;v[:,:3]=q@s.E.T+b
        L=[(v,f),w.things.cushion(c.at(.0,V-.015,-.22),SY5,size=2.05,squash=.62),w.things.cap(c.at(.0,V-.150,-.455),R=s.E@rot(0,1.12,0)@rot(.6),size=2.15)];s.bed=join(L);s.top=V-.10;s.o=c.at(0,V-.075,-.17);q=c.at(0,0,-.26);h=pit.frame(q,SY5,.18,1.2,(0,1,0));h['z']=h['z']*1.44;h['top']=.10;s.mouth=dict(x=q[0],z=q[2],yaw=SY5,floor=0.,cut=[h],up=(0,1,0),fall=-c.X,at=(1.22,.35),size=1.5)
    def tide(s,T):
        """how the bed is carried: (sideways, up, tilt)"""
        x=y=r=0.
        for t,k in((90.31,1.),(90.65,.8),(91.95,1.)):
            d=T-t
            if d>0:e=k*ss(0,.35,d)*math.exp(-d/1.3);x+=.020*e*math.sin(2*math.pi*d/1.9);y+=.026*e*math.sin(2*math.pi*d/1.5);r+=.085*e*math.sin(2*math.pi*d/1.9+.6)
        return x,y,r
    def lie(s,T,d,sink=0.,blanket=1.,off=(0,0,0),move=None,puff=0.):
        """him in his bed. gives the pose, the things in the bed. blanket 0 in the air .. 1 on him"""
        x,y,r=s.tide(T) if move is None else move;M=s.E@rot(0,0,r)@s.E.T;D=s.cut.X*x+A([0,y-sink,0]);P=posed(d,s.o+s.E@A(off,float),SY5+d['yaw']);n=P.R@A([0,0,1.]);n/=np.linalg.norm(n);P=turned(P,M,s.c,D);v,f=s.bed;v=v.copy();v[:,:3]=(v[:,:3]-s.c)@M.T+s.c+D;v[:,3:6]=v[:,3:6]@M.T
        B=turned(posed({**COSY,'squash':d['squash']},s.o+s.E@A(off,float),SY5),M,s.c,D);P0,P=P,B;n=P.R@A([0,.10,1.]);n/=np.linalg.norm(n);l=P.R@A([1.,.10,0]);l=l-n*(l@n);l/=np.linalg.norm(l);wd=np.cross(n,l);br=.004*math.sin(2*math.pi*.42*T)+puff;at=P.out(P.body((0.,.030,.112+br)))+s.E@A([-.62*(1-blanket),-.03*math.sin(math.pi*blanket),.13*math.sin(math.pi*min(blanket*.5+.5,1))]);Q=np.stack([wd,n,l],1)@rot(0,.25*(1-blanket)*math.sin(T*7),.20*(1-blanket)*math.cos(T*5));fe=w_feather(s.w,at,Q,T,-1.15+1.0*(1-blanket));return P0,[(v,f),fe]
    def light_(s,T,k=1.,beam=1.,face=1.,P=None,haze=1.):
        c=s.cut;L=[(c.at(.0,-.95,-.22),.08,A([.62,.80,1.15])*6.5*k*beam,0.),(c.at(-.75,.35,1.15),.16,A([.13,.165,.25])*k,0.),(c.at(1.0,.9,1.2),.25,A([.06,.055,.085])*k,0.)]
        if P is not None:L.append((P.at+A([-.12,.42,.55]),.12,A([.20,.20,.215])*face,0.))
        return L+[(c.at(0,.02+.125*i,-.24),.08,A([.0010,.0014,.0022])*beam,11.*haze*(1-.06*i)) for i in range(8)]
def w_feather(w,at,R,T,curl):return w.things.feather(at,R=R,size=1.65,curl=curl,T=T,soft=.12)
COSY=P_(pitch=-.92,squash=.92,hands=_h(.165,.115,.060),feet=_h(.085,-.045,.100),spike=.5,smile=1.)                                          # in bed, hands open beside him
TENSE=P_(pitch=-.92,squash=.84,hands=_h(.060,.105,.125),feet=_h(.050,.055,.115),spike=1.3,smile=-1.)                                       # waiting for the bump
class bed(Room):
    """it does not come. he opens one eye. moss, his red cap, his feather: it was making his bed. the floor sinks, and his claws lie open"""
    name,a,b='bed',87.95,90.31
    def draw(s,T):
        w,c=s.w,s.cut;sink=.15*ss(88.86,89.90,T)+.010*settle(T,87.95,f=1.6,down=.35);bl=keys(T,(87.95,.0),(88.47,1.,'out'),(90.31,1.))
        d=keys(T,(87.95,TENSE),(88.35,{**TENSE,'spike':1.15}),(88.60,{**TENSE,'spike':.9,'smile':-.4,'squash':.88}),(88.85,{**COSY,'hands':A(_h(.120,.110,.100)),'smile':.3,'gaze':(0,-.5)}),(89.25,{**COSY,'gaze':(0,-.1)}),(89.55,{**COSY,'gaze':(-.5,.35),'tilt':-.05}),(89.80,{**COSY,'tilt':.07,'squash':.88,'smile':1.}),(90.05,{**COSY,'tilt':-.06,'squash':.87}),(90.31,{**COSY,'squash':.90}));d=alive(d,T,.5);ft=A(d['feet']).copy();tw=.016*ss(89.4,89.55,T)*math.sin((T-89.4)*17);ft[0]+=A([0,tw,.0]);ft[1]-=A([0,tw,.0]);d['feet']=ft
        e0=keys(T,(87.95,.03),(88.52,.03),(88.62,.9,'out'),(88.80,.9),(89.3,.95),(89.85,.62),(90.31,.70));e1=keys(T,(87.95,.03),(88.80,.03),(88.92,.95,'out'),(89.3,.95),(89.85,.62),(90.31,.70));d['open']=max(e0,e1);d['gaze']=A(keys(T,(87.95,(0,0)),(88.62,(.1,-.7)),(88.95,(-.1,-.8)),(89.15,(.6,.1)),(89.45,(-.5,.4)),(89.8,(0,.5)),(90.31,(0,.35))))
        P,th=s.lie(T,d,sink,bl,move=(0,0,0));
        if e1<e0-.02:th.append(lid(P,1,e1))
        cl=[keys(T,(87.95,.0),(88.9,.0),(89.3,.55))]*6
        show(w,T,P,claws=cl,things=th,far=s.far,cut=c,more=s.light_(T,P=P,haze=.5,face=1.9),loose=[motes(T,c.at(0,s.V-.1,-.22),.16,1.1,60)],gaps=[])
        u=ss(88.0,90.2,T);return cam(c.at(mix(.12,.03,u),s.V-.52+sink*.72,mix(.72,.62,u)),c.at(0,s.V-.165+sink*.80,-.20),49,T)
class rock(Room):
    """the bed rocks him like a tide. a moonbeam falls down the shaft, and three blades look in over the edge"""
    name,a,b='rock',90.31,91.95
    def draw(s,T):
        w,c=s.w,s.cut;br=max([math.exp(-((T-t-.05)/.07)**2) for t in(90.95,91.03,91.15,91.46,91.65)]);d=alive({**COSY,'spike':.5+.9*br,'squash':.92+.05*br,'open':.55,'gaze':A([0.,.55])},T,.5);d['open']=.62;x,y,z=s.tide(T);P,th=s.lie(T,d,.15,move=(x*1.7,y*1.7,z*1.5),puff=.010*br);fr=dict(s.mouth,droop=[.30+.05*math.sin(T*1.4+i)+.05*i for i in range(3)],wag=.1*math.sin(T*1.5))
        show(w,T,P,claws=[.55]*6,things=th,far=s.far,cut=c,friend=fr,more=s.light_(T,1.2,P=P,face=1.3)+[(c.at(-.10,s.V-.42,.10),.10,A([.085,.050,.026])*br,.06)],loose=[motes(T,c.at(0,s.V-.1,-.22),.16,1.35,80)],gaps=[((.2,1.6),0.,1.2)])
        u=ss(90.15,92.05,T);return cam(c.at(mix(.16,.05,u),mix(.42,s.V-.34,u),mix(2.08,.78,u)),c.at(.0,mix(.47,s.V-.08,u),-.2),mix(62,54,u),T)
class rock2(Shot):
    """what he sees: a square of stars, and three blades of grass looking in"""
    name,a,b,wood,light='rock2',91.95,92.97,'C','moon'
    def setup(s):
        s.g=A([SEAT[0],s.w.y(*SEAT),SEAT[1]]);r=np.random.default_rng(12);u=s.g+A([0,2.2,0]);V=np.zeros((4,12),np.float32);k=1.1;V[:,:3]=u+A([(-k,0,-k),(k,0,-k),(k,0,k),(-k,0,k)]);V[:,4]=-1;V[:,6:9]=A([.10,.17,.42]);V[:,9]=.9;V[:,10]=.05;L=[(V,A([[0,1,2],[0,2,3]]))]
        for i in range(70):x=(r.random(2)-.5)*1.5;L.append(disc(u+A([x[0],-.03,x[1]]),s.g+A([0,-1.3,0]),.004+.012*r.random()**3,(.9,.95,1.),1.2+1.5*r.random(),8))
        L.append(disc(u+A([-.17,-.06,.10]),s.g+A([0,-1.3,0]),.085,(.86,.93,1.),1.6,48));s.sky=join(L)
    def draw(s,T):
        w=s.w;d=T-91.95;r=.05*math.sin(2*math.pi*d/1.9);fr=dict(x=SEAT[0],z=SEAT[1],yaw=0.,floor=-1.35,up=(0,1,0),droop=[.46+.05*math.sin(T*1.6+i*.9)+.12*ss(92.0+.1*i,92.5+.1*i,T) for i in range(3)],fall=(.12,0,1.),at=(-.12,-1.06),size=1.75,wag=.10*math.sin(T*2.))
        show(w,T,None,friend=fr,far=[s.sky],more=[(s.g+A([-.05,.9,.05]),.20,(.13,.19,.30),0.),(s.g+A([.0,-.95,.0]),.10,(.005,.003,.004),0.)]+[(s.g+A([0,-.9+.22*i,0]),.05,(.0010,.0015,.0025),1.) for i in range(5)],loose=[motes(T,s.g+A([0,-.8,0]),.13,.8,40,size=.0022,col=(.25,.4,.65))],gaps=[])
        e=s.g+A([.03*math.sin(2*math.pi*d/1.9),-1.18+.03*math.sin(2*math.pi*d/1.5),.05]);return look(e,s.g+A([.02,.4,.0]),33,up=(math.sin(r),0,-math.cos(r)),lens=.001,near=.05,focus=1.3)
class rock3(Room):
    """nothing under him for a moment, and he does not mind. he pats the wall, once. his lids sink to a thin red line"""
    name,a,b='rock3',92.97,94.65
    def draw(s,T):
        w,c=s.w,s.cut;up=.020*ss(92.97,93.12,T)*(1-ss(94.0,94.5,T));L=keys(T,(92.97,(0,0,0)),(93.0,(0,0,0)));pat=ss(93.16,93.25,T)*(1-ss(93.32,93.42,T));hd=A(COSY['hands']).copy();rch=ss(92.99,93.16,T)*(1-ss(93.55,93.9,T))
        Z={**COSY,'pitch':-.86,'tilt':-.10,'roll':.12,'squash':.90,'hands':A([(-.050,.088,.128),(.030,.080,.134)]),'open':.10,'spike':.35,'smile':.7,'gaze':(0,-.1)};W={**COSY,'tilt':.13,'gaze':(.85,-.1)}
        d=keys(T,(92.97,{**COSY,'open':.60,'gaze':(0,.4)}),(93.14,{**W,'open':.62}),(93.50,{**W,'open':.55}),(93.85,{**COSY,'open':.32,'gaze':(0,0)}),(94.25,Z),(94.65,Z));o=d['open'];d=alive(d,T,.5);d['open']=o;d['spike']+=.22*math.exp(-((T-93.62)/.13)**2);d['squash']*=1+.022*math.sin(2*math.pi*(T-93.9)/1.3)*ss(93.8,94.2,T)
        P,th=s.lie(T,d,.15,move=(0,0,0),off=(.025*rch,up,0),puff=.012*math.exp(-((T-93.62)/.13)**2))
        if rch>.02:wl=c.at(.283-.030*(1-pat),s.V-.150-up,-.175);h0=P.out(P.hands[1]);planted(P,1,mix(h0,wl,rch),True)
        show(w,T,P,claws=[.4,.4,.4]+[.4*(1-rch)]*3,things=th,far=s.far,cut=c,more=s.light_(T,P=P,haze=.4)+[(c.at(.16,s.V-.42,.10),.05,A([.10,.11,.14])*(.2+rch),0.)],loose=[motes(T,c.at(0,s.V-.1,-.22),.16,1.1,60),crumbs(T,93.25,c.at(.27,s.V-.15,-.17),7,.006,.10,.05,.03,.9)],gaps=[])
        u=ss(93.0,94.6,T);return cam(c.at(mix(.05,-.02,u),s.V-.44,mix(.70,.52,u)),c.at(mix(.045,.0,u),mix(s.V-.105,s.V-.125,u),-.20),44,T)
class climb(Room):
    """wide awake: he has an idea. up the shaft, a foot on every note, and out at the top"""
    name,a,b='climb',94.65,95.95
    N=(94.65,94.95,95.15,95.31,95.46,95.65,95.81)
    def draw(s,T):
        w,c=s.w,s.cut;n=s.N;lv=[s.V-.38-i*.126 for i in range(8)];K=[(n[0]-.1,lv[0]+.05)]+[(t,lv[i],'hit') for i,t in enumerate(n)]+[(95.95,lv[6]-.16,'out')];v=keys(T,*K);out=ss(95.80,95.95,T);at=c.at(.0,v,-.22);i=max(sum(t<=T+1e-6 for t in n)-1,0)
        sg=lambda j:(-1)**j;tl=keys(T,*[(t,.13*sg(j),'hit') for j,t in enumerate(n)],(95.95,0.));d={**STAND,'spike':1.05,'gaze':A([0.,.55]),'tilt':tl,'squash':1.02,'lean':-.05};d=alive(d,T,.3);d['open']=1.;P=posed(d,at,SY5)
        for k in(0,1):
            own=[(n[0]-.1,lv[0])]+[(t,lv[j]-.02,'hit') for j,t in enumerate(n) if j%2==k];vh=own[0][1] if len(own)<2 else None;vv=keys(T,*[(a_-.0,b_,*r_) for a_,b_,*r_ in own]);
            prev=[q for q in own if q[0]<=T];nx=[q for q in own if q[0]>T];x=(-1 if k==0 else 1)
            if nx and prev:u=min(max((T-(nx[0][0]-.13))/.13,0),1);vv=mix(prev[-1][1],nx[0][1],u*u);off=.045*math.sin(math.pi*u)
            else:vv=(prev or own)[-1][1];off=0.
            fv=mix(vv,v,.50);hw=c.at(x*(.172-off),mix(vv,v,.3)-.20,-.14);fw_=c.at(x*(.160-off),fv-.005,-.17);H=P.out(A([x*.15,.27,.04]));Fo=P.out(A([x*.08,-.01,.03]));planted(P,k,mix(hw,H,out),True);planted(P,k,mix(fw_,Fo,out))
        show(w,T,P,far=s.far,cut=c,things=[],friend=dict(s.mouth,size=1.2,droop=[.06+.05*ss(95.4,95.7,T)*(1-ss(95.76,95.88,T))]*3,wag=.12*math.sin(T*3)+.45*settle(T,95.81)),loose=[crumbs(T,t,c.at((-1)**(j+1)*.165,lv[j],-.16),7,.009,.25,.2,.03,.8,seed=j,ground=float(c.at(0,s.V,0)[1])) for j,t in enumerate(n)]+[motes(T,c.at(0,s.V-.1,-.22),.16,1.35,60)],more=s.light_(T,1.3,P=P,face=1.3),gaps=[((.2,1.6),0.,1.2)])
        cv=keys(T,(94.65,lv[0]),(95.95,lv[6]-.10,'line'));return cam(c.at(.10,cv-.18,1.05),c.at(.02,cv-.13,-.2),50,T)
ALL=[stroll,stroll2,bow,falls3,bed,rock,rock2,rock3,climb]
BLOW=[(79.95,.05,6),(83.95,.04,5),(87.15,.06,8),(87.44,.06,8),(87.64,.07,9)]
