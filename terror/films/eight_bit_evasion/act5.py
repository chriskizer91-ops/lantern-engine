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
def rib(w,T,fr,j=1):
    """where blade j (0..2) runs right now: 15 places from the root to the tip"""
    v=w.fr.pose(T=T,**fr)[0];v=v[:135] if isinstance(w.fr,Stony) else v[-135:];return A(v[45*j+1:45*j+45:3,:3],float)
def stalk(line,eye,size=1.2,shine=.36,wide=.0145):
    """one of his friend's three blades, bent along any line (four places: the root, two that pull, the tip), made exactly like the ones that stand at its edge. its broad side is turned to the eye"""
    a,b,c,d=(A(q,float) for q in line);u=np.linspace(0,1,60)[:,None];q=a*(1-u)**3+3*b*u*(1-u)**2+3*c*u*u*(1-u)+d*u**3;l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];n=24;t=np.linspace(0,1,n);path=np.stack([np.interp(t*l[-1],l,q[:,k]) for k in range(3)],1);tg=np.gradient(path,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    v=A(eye,float)-path;v/=np.linalg.norm(v,axis=1,keepdims=True);w0=np.cross(tg,v);w0/=np.linalg.norm(w0,axis=1,keepdims=True)+1e-9;nn=np.cross(w0,tg);hw=wide*size*(.62+.38*np.sin(np.pi*np.minimum(t*1.25+.12,1)))*np.clip((1.02-t)/.42,.02,1)**.9;o=np.zeros((3*n,12),np.float32)
    for z,(e,lift) in enumerate(((-1,0.),(0,-.30),(1,0.))):o[z::3,:3]=path+w0*(e*hw)[:,None]+nn*(lift*hw)[:,None];nv=nn-w0*(e*.45);o[z::3,3:6]=nv/np.linalg.norm(nv,axis=1,keepdims=True)
    col=A([.060,.185,.022])*(1-t[:,None])+A([.30,.50,.060])*t[:,None];o[:,6:9]=np.repeat(col,3,0);o[1::3,6:9]*=1.35;o[:,9]=.38;o[:,10]=shine*np.repeat(.35+.65*t,3);o[:,11]=1;i=np.arange(n-1)*3;return o,np.concatenate([np.stack([i,i+1,i+3],1),np.stack([i+1,i+4,i+3],1),np.stack([i+1,i+2,i+4],1),np.stack([i+2,i+5,i+4],1)]).astype(np.uint32)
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
        if not hasattr(w,'five'):w.five=(Friend(w.y),getattr(w,'stony',None) or Stony(w));w.five[0].inside.rocks=[];w.five[0].inside.roots=w.five[0].inside.roots[::2]          # clean earth, no pale stones: they read as eyes or teeth by moonlight
        w.fr=w.five[1 if stone else 0]
class stroll(N5):
    """plop! the first fall he asked for. he comes up beaming, and the three blades bow and lean on him"""
    name,a,b='stroll',79.95,81.94
    def setup(s):s.who(True);s.g=A([STONE[0],s.w.fr.top(*STONE),STONE[1]]);s.y=STY;s.pool=pool()
    def draw(s,T):
        w=s.w;s.who(True);y=keys(T,(79.95,-.115),(80.08,-.31,'out'),(80.14,-.31),(80.33,-.02),(80.47,-.075),(80.64,-.085),(80.94,-.065),(81.30,-.085),(81.62,-.065),(81.94,-.075));h=w.fr.frame(*STONE,s.y);SP=_h(.135,.045,.085)
        d=keys(T,(79.95,{**HANG,'spike':1.0}),(80.05,{**FALL,'smile':1.,'hands':_h(.120,.300,.03)}),(80.17,{**CROUCH,'hands':_h(.120,.200,.03),'spike':1.2}),(80.33,{**UP,'spike':1.3,'gaze':(0,.15),'hands':_h(.150,.275,.05)}),(80.47,{**STAND,'hands':A(_h(.150,.130,.110)),'spike':1.0}),(80.70,{**STAND,'hands':A(SP),'tilt':-.10,'open':.75,'gaze':(.75,.0),'spike':.7}),(81.00,{**STAND,'hands':A(SP),'tilt':-.15,'open':.52,'gaze':(.65,.0),'spike':.6}),(81.55,{**STAND,'hands':A(SP),'tilt':-.12,'open':.50,'gaze':(.55,.0),'spike':.6}),(81.80,{**STAND,'hands':A(SP),'tilt':-.04,'open':1.,'gaze':(.2,.1),'spike':.85}),(81.94,{**STAND,'gaze':(.0,.1)}));pt=ss(80.62,80.84,T)*(1-ss(81.70,81.88,T));kn=max(math.exp(-((T-t)/.06)**2) for t in(80.94,81.30,81.64));d['squash']*=1-.03*kn*pt
        P=posed(alive(d,T,.6),h['c']+A([-.012,y,0]),s.y+.1*ss(80.5,81.,T));dr=[max(a,.5*fall(T,79.95,.10)*(1-ss(80.1,80.3,T)))+.035*kn*pt for a in cry(T,80.47,stay=1.15,back=.35,deep=.27)]
        fr=dict(x=STONE[0],z=STONE[1],yaw=s.y,floor=keys(T,(79.95,-.9),(80.0,-.33,'out'),(80.14,-.33),(80.33,-.06),(80.47,-.09),(81.94,-.09)),at=(1.40,.06),size=1.22,droop=dr,fall=-side(h),wag=.10*math.sin(T*2.2)+.35*math.sin(T*13)*fall(T,80.31,.25))
        if pt>0:to=rib(w,T,fr)[6]+A([.006,.010+.024*(1-kn),.034]);planted(P,1,mix(P.out(P.hands[1]),to,pt)+A([0,.03*math.sin(math.pi*pt),0]),True)          # his hand lies on the three blades and pats them, three times
        show(w,T,P,friend=fr,far=[s.pool]+[ripple(T,t,STONE[0]+.05,STONE[1]+.02,.40,m) for t,m in((79.97,1.),(80.12,.7),(80.33,.8),(80.45,.5))],loose=[crumbs(T,79.95,h['c'],24,.009,.7,1.5,.15,.8,col=(.10,.105,.11),ground=.03)],key=1.5)
        u=ss(80.0,81.9,T);k=.008*settle(T,79.95);return cam(mix((.30,.50+k,2.02),(.38,.44+k,1.78),u),s.g+mix((.035,.055+k,0),(.065,.085+k,0),u),40,T)
class stroll2(N5):
    """a walk for two: five limping steps, his friend glides beside him and dips with every one. then he hops on to it, and it hops too"""
    name,a,b='stroll2',81.94,84.47;STEP=(81.94,82.29,82.64,82.94,83.30);LEN=.115
    def setup(s):s.way=Path(s.w,[(2.08,1.48),(1.92,1.63),(1.76,1.76),(1.60,1.87)]);s.weeds=[dict(c=(x,5.,z),x=(.06,0,0),y=(0,1e-4,0),z=(0,0,.06),top=0.) for x,z in((1.12,2.165),(1.27,2.26))]          # two tufts of grass that look too much like his friend stay out
    def beside(s,d):
        """where his friend is when he is d metres along"""
        return s.way.xz(d)+A([-.320,.285]),-.62
    def draw(s,T):
        w=s.w;s.who();n=lambda t:(limp(t)-limp(81.942))*2;stop=ss(83.34,83.52,T);d=.05+s.LEN*(n(min(T,83.40))+.35*ss(83.40,83.56,T))
        q,qy=s.beside(d);c=A([q[0],w.y(*q),q[1]]);dip=max(fall(T,t,.13) for t in s.STEP);sway=math.sin(math.pi*limp(min(T,83.45))*2)*(1-stop)
        fl=keys(T,(81.94,-.11),(83.58,-.11),(83.84,.052,'line'),(83.95,.052),(84.03,.004,'out'),(84.15,.125,'out'),(84.29,.060,'hit'),(84.47,.052))-.035*dip*(T<83.58);top=c+A([0,max(fl,0.),0])
        at,py=s.way.at(d);yaw=py*.62
        if T<83.52:
            P,_=limping(T,81.942,s.way,length=s.LEN,yaw=yaw,d0=.05) if T<83.40 else limping(83.40,81.942,s.way,length=s.LEN,yaw=yaw,d0=.05);P.at=at;P.hands[0]=A(P.hands[0],float)*A([1.,1.,.55])+A([.0,.060,.030]);look_=ss(82.35,82.6,T)*(1-ss(82.95,83.15,T))+ss(83.32,83.46,T);P.gaze=(.05-.85*look_,.02-.32*look_);P.spike=.9;P.smile=1.;P.open=1-.95*math.exp(-((T-82.24)/.05)**2);P.tilt+=.07*look_;P.B=rot(0,P.lean,P.tilt)
            P=meld(P,posed(alive({**STAND,'gaze':(-.80,-.30),'spike':.9,'tilt':.07},T,.6,seed=.9),at,yaw),stop)
        else:
            j=min(max((T-83.68)/.27,0),1);x=mix(at,top,j);x[1]=mix(at[1],c[1]+mix(.03,max(fl,0.),ss(.3,.9,j)),ss(0,1,j))+.150*4*j*(1-j);j2=(T-84.13)/.16
            if 0<j2<1:x[1]=c[1]+.125+(.06-.125)*j2+.09*4*j2*(1-j2)
            d_=keys(T,(83.52,{**STAND,'gaze':(-.80,-.30),'spike':.9,'tilt':.07}),(83.65,{**CROUCH,'squash':.76,'gaze':(-.7,-.3)}),(83.80,{**UP,'gaze':(-.3,-.2),'tilt':.12},'out'),(83.95,{**STAND,'hands':A(_h(.150,.200,.04))}),(84.03,{**CROUCH,'squash':.74,'spike':1.15},'out'),(84.18,{**UP,'gaze':(0,.0),'hands':A(_h(.160,.280,.04))}),(84.29,{**STAND,'hands':A(_h(.150,.200,.04))}),(84.36,{**STAND,'squash':.86},'out'),(84.47,STAND))
            P=posed(alive(d_,T,.6,seed=.9),x,mix(yaw,.0,ss(83.66,83.95,T)))
        up=ss(-.05,.0,fl);wg=.05*math.sin(T*2.4)-.30*sway+.30*math.sin(T*14)*fall(T,83.95,.3)
        show(w,T,P,friend=dict(x=q[0],z=q[1],cut=s.weeds,yaw=qy*(1-ss(83.5,83.85,T)),floor=fl if abs(fl)>.004 else .005,lean=.7*(1-stop),wag=wg,droop=[(.06+.30*dip)*(1-stop)+.35*fall(T,84.0,.12)]*3,at=(-1.17+.22*up if fl<=.004 else -1.19,-.35)),loose=[crumbs(T,83.95,c,22,.008,.6,.7,.2,.7)]+[crumbs(T,t,A([*s.beside(.05+s.LEN*n(t))[0],0])[[0,2,1]]*A([1,0,1])+A([0,w.y(*s.beside(.05+s.LEN*n(t))[0]),.16]),5,.007,.3,.40,.14,.6,seed=int(t*50)) for t in s.STEP[1:]],key=1.5,gaps=[((.7,.9),0.,1.7),((1.75,1.75),0.,1.1)])
        u=ss(81.94,83.75,T);v=ss(83.3,83.95,T);k=.010*settle(T,83.95);return cam(mix((1.76,.88+k,3.10),(1.49,.92+k,3.40),u),mix((1.77,.31+k,1.70),(1.48,.35+k,2.0),u)+A([-.05*v,.09*v,0]),40,T)
class bow(N5):
    """they bow again, and so do his eyelids. it has been a long day. a yawn, and the moon in the pool"""
    name,a,b='bow',84.47,87.15
    def setup(s):s.way=Path(s.w,[(1.30,1.62),(1.36,1.86),(1.46,2.10)]);s.r=A([.90,0,-.42]);s.pool=mirror();s.on=(.02,.52)
    def draw(s,T):
        w=s.w;s.who();go=keys(T,(84.47,.10),(84.64,.10),(84.94,.19),(85.02,.19),(85.30,.27),(86.44,.27),(86.64,.31),(87.15,.31));at,_=s.way.at(go);y=.38
        f=ss(86.55,86.85,T);q=mix(at+s.r*.335,at,f);q=A([q[0],w.y(q[0],q[2]),q[2]]);fl=keys(T,(84.47,-.16),(86.55,-.16),(86.80,-.02,'out'),(87.02,-.03),(87.15,-.14,'hit'))
        ya=ss(85.50,85.90,T)*(1-ss(86.25,86.50,T));e=keys(T,(84.47,.95),(84.72,.42),(84.94,.50),(85.30,.36),(85.48,.40),(85.75,.05),(86.28,.05),(86.52,.42),(86.64,.36),(86.98,.14),(87.06,.30),(87.15,1.,'hit'))
        d=keys(T,(84.47,{**STAND,'spike':.8}),(84.72,{**STAND,'spike':.55,'tilt':-.10,'lean':.10}),(85.30,{**STAND,'spike':.5,'tilt':-.06,'lean':.10}),(85.48,{**STAND,'spike':.5,'squash':.94}),(85.90,{**STAND,'squash':1.13,'lean':-.16,'spike':1.05,'hands':A(_h(.175,.265,.02))}),(86.22,{**STAND,'squash':1.12,'lean':-.14,'spike':1.0,'tilt':.07,'hands':A(_h(.180,.260,.02))}),(86.52,{**STAND,'squash':.92,'lean':.10,'spike':.5}),(86.95,{**STAND,'squash':.88,'lean':.13,'spike':.45,'tilt':-.10}),(87.01,{**STAND,'squash':.88,'lean':.10,'spike':.55,'tilt':-.06}),(87.17,{**FALL,'smile':-.6}));d['open']=1.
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
        w,c=s.w,s.cut;p,i,u,h=bumps(T,s.N,s.pts,.10)
        if i==2:p=p+(s.pts[3]-s.pts[2])*A([1.,0,1.])*(ss(0.,.55,u)-u)          # off the last stair he goes out first, then down: not through its corner
        q=ss(87.64,87.78,T);Z={**SIT,'hands':A(_h(.135,.030,.070)),'feet':_h(.080,.000,.085),'smile':-1.,'spike':1.45,'squash':.90,'lean':.12,'gaze':(0,-.1)}
        d=keys(T,(87.15,{**SIT,'hands':A(_h(.160,.215,.02)),'spike':1.3,'smile':-.6}),(87.30,{**SIT,'hands':A(_h(.165,.235,.02)),'spike':1.35,'smile':-.8,'gaze':(.5,-.6)}),(87.64,{**SIT,'hands':A(_h(.160,.215,.02)),'spike':1.35,'smile':-1.,'gaze':(.4,-.9)}),(87.80,Z),(87.95,Z));d['squash']*=1-.30*h;d['tilt']+=.24*(-1)**i*(1-u)*(i<3);d=alive(d,T,.4);d['open']=keys(T,(87.15,1.),(87.66,1.),(87.80,.085),(87.95,.085))
        P=posed(d,p,SY5+.42);pu0=float((P.at-c.o)@c.X);pv0=float(c.o[1]-P.at[1]);sh=1-min(d['open']*1.4,1);la=[(c.at(pu0-.45,pv0-1.05,.50),.30,A([.80,.88,1.10])*(1-.6*ss(87.65,87.80,T)),0.),(c.at(.43,.2,-.1),.10,(.35,.48,.75),0.),(P.at+A([-.22,.46,.80]),.18,A([.98,.95,1.02])*(1+1.3*sh),0.)]
        show(w,T,P,far=s.far,cut=c,loose=[crumbs(T,t,s.pts[j],16,.013,.4,.7,.12,.8,seed=j,ground=float(s.pts[j][1])) for j,t in enumerate(s.N[:3])],more=la,gaps=[((.2,1.3),0.,1.0)])
        k=.014*h*math.sin(T*60);z=ss(87.62,87.93,T);m=np.mean([bumps(min(max(T+e,87.15),87.95),s.N,s.pts,.10)[0] for e in np.linspace(-.10,.10,9)],0);pu,pv=float((m-c.o)@c.X),float(c.o[1]-m[1]);return cam(c.at(pu*.80+.10,pv-.26+.02*z+k,1.14-.34*z),c.at(pu*.85+.08*(1-z)+.05*z,pv-.03-.09*z+k,-.15),50,T)
class Room(Shot):
    """the soft room at the bottom: a shaft straight up, moss, a red cap for a pillow, a feather for a blanket"""
    wood,light='C','moon';V=1.14
    def setup(s):
        w=s.w;c=s.cut=Cut(w.y,SEAT[0]-.12,SEAT[1]+.05,SY5,back=.52);V=s.V;s.R=[(-.18,.18,0,V-.3),(-.52,.29,V-.54,V),(-.30,.28,V-.1,V+.24)];s.far=[c.open(s.R)];s.E=np.stack([c.X,c.Y,c.Z],1)
        b=c.at(0,V-.02,-.25);s.c=b;h=pit.frame(b-A([0,.20,0]),SY5,.245,.2,(0,1,0));v,f=w.fr.column(h,.20);v=np.asarray(v,np.float32).copy();q=(v[:,:3]-b)@s.E;q[:,0]*=1.10;v[:,:3]=q@s.E.T+b
        cv,cf=w.things.cap_;cv=cv.copy();cv[:,1]*=.60;cv[:,4]/=.60;cv[:,3:6]/=np.linalg.norm(cv[:,3:6],axis=1,keepdims=True)+1e-9          # his cap as a pillow: pressed a little flat, so that his own black fur stays round his eyes
        L=[(v,f),w.things.cushion(c.at(.0,V-.015,-.22),SY5,size=2.05,squash=.62),moved((cv,cf),c.at(.0,V-.170,-.500),s.E@rot(0,1.12,0)@rot(.6),2.15)];s.bed=join(L);s.top=V-.10;s.o=c.at(0,V-.075,-.17);q=c.at(0,0,-.26);h=pit.frame(q,SY5,.18,1.2,(0,1,0));h['z']=h['z']*1.44;h['top']=.10;s.mouth=dict(x=q[0],z=q[2],yaw=SY5,floor=0.,cut=[h],up=(0,1,0),fall=-c.X,at=(1.22,.35),size=1.5)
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
COSY=P_(pitch=-.86,squash=.92,hands=_h(.165,.115,.060),feet=_h(.085,-.045,.100),spike=.5,smile=1.)                                          # in bed, hands open beside him
TENSE=P_(pitch=-.86,squash=.86,hands=_h(.140,.045,.080),feet=_h(.080,-.030,.095),spike=1.2,smile=-1.)                                       # waiting for the bump
class bed(Room):
    """it does not come. he opens one eye. moss, his red cap, his feather: it was making his bed. three blades bow in from above: well? the floor sinks, and his claws lie open"""
    name,a,b='bed',87.95,90.31
    def tips(s,T):
        """the three blades lean into the picture from above on the falling cry, one, two, three, and peep at him"""
        c=s.cut;p=c.at(-.05,s.V-.49,-.50);w=s.w
        return dict(x=p[0],z=p[2],yaw=SY5,floor=0.,only=True,cut=s.mouth['cut'],extra=p[1]-w.y(p[0],p[2]),up=c.Z*.90+c.Y*.45,fall=-c.Y,at=(0.,0.),size=1.5,droop=[.02+(.62,.56,.62)[i]*ss(88.32+i*.09,88.53+i*.09,T)+.05*settle(T,88.53+i*.09,down=.3) for i in range(3)],wag=.10*math.sin(T*1.7))
    def draw(s,T):
        w,c=s.w,s.cut;sink=.15*ss(88.90,89.95,T)+.012*settle(T,87.98,f=1.6,down=.35);bl=keys(T,(87.95,.0),(88.47,1.,'out'),(90.31,1.))
        d=keys(T,(87.95,TENSE),(88.12,{**TENSE,'spike':1.1}),(88.30,{**TENSE,'spike':.9,'smile':-.4,'squash':.90}),(88.70,{**COSY,'hands':A(_h(.150,.100,.070)),'smile':.3}),(89.10,COSY),(89.55,{**COSY,'tilt':-.05}),(89.80,{**COSY,'tilt':.07,'squash':.88}),(90.05,{**COSY,'tilt':-.06,'squash':.87}),(90.31,{**COSY,'squash':.90}));d=alive(d,T,.5);ft=A(d['feet']).copy();tw=.016*ss(89.4,89.55,T)*math.sin((T-89.4)*17);ft[0]+=A([0,tw,.0]);ft[1]-=A([0,tw,.0]);d['feet']=ft
        e0=keys(T,(87.95,.11),(88.12,.11),(88.20,.95,'out'),(89.3,.95),(89.85,.62),(90.31,.70));e1=keys(T,(87.95,.11),(88.60,.11),(88.70,.95,'out'),(89.3,.95),(89.85,.62),(90.31,.70));d['open']=max(e0,e1);d['gaze']=A(keys(T,(87.95,(0,0)),(88.16,(0,0)),(88.30,(.1,-.6)),(88.48,(.1,-.6)),(88.60,(-.15,.85)),(88.84,(-.15,.85)),(88.97,(.1,-.7)),(89.14,(.1,-.7)),(89.30,(.7,.05)),(89.47,(.7,.05)),(89.62,(-.1,.45)),(90.31,(0,.35))))
        P,th=s.lie(T,d,sink,bl,move=(0,0,0))
        if e1<e0-.02:th.append(lid(P,1,e1))
        cl=[keys(T,(87.95,.0),(88.7,.0),(89.1,.55))]*6
        show(w,T,P,claws=cl,friend=s.tips(T),things=th,far=s.far,cut=c,more=s.light_(T,P=P,haze=.5,face=3.2-1.3*ss(88.15,88.8,T)),loose=[motes(T,c.at(0,s.V-.1,-.22),.16,1.1,60)],gaps=[])
        u=ss(88.0,90.2,T);return cam(c.at(mix(.10,.03,u),s.V-mix(.53,.52,u)+sink*.72,mix(.71,.60,u)),c.at(0,s.V-mix(.225,.195,u)+sink*.80,-.20),49,T)
class rock(Room):
    """the bed rocks him like a tide. a moonbeam falls down the shaft, and three blades look in over the edge"""
    name,a,b='rock',90.31,91.95
    def draw(s,T):
        w,c=s.w,s.cut;br=max([math.exp(-((T-t-.05)/.07)**2) for t in(90.95,91.03,91.15,91.46,91.65)]);d=alive({**COSY,'spike':.5+.9*br,'squash':.92+.05*br,'open':.55,'gaze':A([0.,.55])},T,.5);d['open']=.62;x,y,z=s.tide(T);P,th=s.lie(T,d,.15,move=(x*2.4,y*2.0,z*2.3),puff=.010*br);q=c.at(.0,-.10,-.43);fr=dict(x=q[0],z=q[2],yaw=SY5,floor=0.,only=True,cut=s.mouth['cut'],extra=q[1]-w.y(q[0],q[2]),up=-c.Y,fall=c.Z,at=(0.,0.),size=1.75,droop=[.05+.05*math.sin(T*1.4+i)+.05*i for i in range(3)],wag=.1*math.sin(T*1.5))
        show(w,T,P,claws=[.55]*6,things=th,far=s.far,cut=c,friend=fr,more=s.light_(T,1.2,P=P,face=1.3)+[(c.at(-.10,s.V-.42,.10),.10,A([.085,.050,.026])*br,.06)],loose=[motes(T,c.at(0,s.V-.1,-.22),.16,1.35,80)],gaps=[((.2,1.6),0.,1.2)])
        u=ss(90.15,92.05,T);return cam(c.at(mix(.13,.05,u),s.V-mix(.60,.34,u),mix(1.52,.88,u)),c.at(.0,s.V-mix(.39,.09,u),-.2),mix(64,54,u),T)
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
    """nothing under him for a moment, and he does not mind. he pats the wall, once. his lids sink to a thin red line. then one of the three blades that hang in from above comes down and tickles him under the chin: his eyes pop open. it wants to play!"""
    name,a,b='rock3',92.97,94.65;TICKLE=(94.17,94.31)
    def blades(s,T,P,eye):
        """three tips hang into the picture on the left. the one next to him dips, strokes his cheek, once, twice, and springs back when he wakes. it never crosses his eyes"""
        c=s.cut;V=s.V;k=keys(T,(93.84,0.),(94.17,1.),(94.42,1.),(94.64,.26));rub=math.sin(2*math.pi*(T-94.17)/.14-.5*math.pi)*ss(94.13,94.20,T)*(1-ss(94.42,94.48,T));tip=P.out(P.body((-.054,.121,.092)))+c.X*(-.008+.014*rub)+c.Y*(.004+.018*rub)+c.Z*.012;L=[]
        for i,(u,v,ph) in enumerate(((-.232,.295,.0),(-.186,.262,1.1),(-.139,.285,2.3))):
            w=.010*math.sin(T*1.9+ph)+.012*settle(T,94.46,1,3.4,.22)*(i<2);up=[c.at(u,V-.96,-.05),c.at(u+w*.3,V-.72,-.05),c.at(u+w,V-.48,-.05),c.at(u+.012+2*w,V-v,-.03)]
            if i==2:dn=[c.at(-.170,V-.66,-.05),c.at(-.200,V-.36,.03),tip-c.X*.095-c.Y*.012+c.Z*.045,tip];up=[mix(p,q,k) for p,q in zip(up,dn)];up[3]=up[3]-c.X*.050*math.sin(math.pi*k)
            L.append(stalk(up,eye))
        return L
    def draw(s,T):
        w,c=s.w,s.cut;up=.020*ss(92.97,93.12,T)*(1-ss(94.0,94.5,T));L=keys(T,(92.97,(0,0,0)),(93.0,(0,0,0)));pat=ss(93.16,93.25,T)*(1-ss(93.32,93.42,T));hd=A(COSY['hands']).copy();rch=ss(92.99,93.16,T)*(1-ss(93.55,93.9,T));tw=max(fall(T,t,.045) for t in s.TICKLE)*(1-ss(94.42,94.47,T))
        Z={**COSY,'pitch':-.86,'tilt':-.10,'roll':.12,'squash':.90,'hands':A([(-.125,.075,.135),(.125,.070,.135)]),'open':.10,'spike':.35,'smile':.7,'gaze':(0,-.1)};I={**Z,'pitch':-.80,'tilt':.0,'roll':.0,'squash':1.05,'open':1.,'spike':1.35,'smile':1.,'gaze':(-.35,.30),'hands':A(_h(.160,.150,.070))};W={**COSY,'tilt':.13,'gaze':(.85,-.1)}
        d=keys(T,(92.97,{**COSY,'open':.60,'gaze':(0,.4)}),(93.14,{**W,'open':.62}),(93.50,{**W,'open':.55}),(93.80,{**COSY,'open':.32,'gaze':(0,0)}),(94.12,Z),(94.36,Z),(94.43,{**Z,'squash':.86,'open':.06}),(94.50,{**I,'hands':A(_h(.135,.095,.115))},'out'),(94.65,I));o=d['open'];d=alive(d,T,.5);d['open']=o;d['spike']+=.22*math.exp(-((T-93.62)/.13)**2)+.35*tw;d['tilt']+=.045*tw;d['smile']=min(d['smile']+.3*tw,1.);d['squash']*=(1+.022*math.sin(2*math.pi*(T-93.9)/1.3)*ss(93.8,94.2,T)*(1-ss(94.3,94.4,T)))*(1-.035*tw)
        P,th=s.lie(T,d,.15,move=(0,0,0),off=(.025*rch,up,0),puff=.012*math.exp(-((T-93.62)/.13)**2)+.006*tw)
        if rch>.02:wl=c.at(.283-.030*(1-pat),s.V-.150-up,-.175);h0=P.out(P.hands[1]);planted(P,1,mix(h0,wl,rch),True)
        u=ss(93.0,94.6,T);eye=c.at(mix(.05,-.02,u),s.V-.44,mix(.70,.52,u))
        show(w,T,P,claws=[.4+.35*tw]*3+[.4*(1-rch)+.35*tw]*3,things=th+s.blades(T,P,eye),far=s.far,cut=c,more=s.light_(T,P=P,haze=.4)+[(c.at(.16,s.V-.42,.10),.05,A([.10,.11,.14])*(.2+rch),0.)],loose=[motes(T,c.at(0,s.V-.1,-.22),.16,1.1,60),crumbs(T,93.25,c.at(.27,s.V-.15,-.17),7,.006,.10,.05,.03,.9)],gaps=[])
        return cam(eye,c.at(mix(.045,.0,u),mix(s.V-.105,s.V-.125,u),-.20),44,T)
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
        t=T-94.65;v_,f_=s.bed;v_=v_.copy();v_[:,1]-=.15;bed=[(v_,f_),w_feather(w,c.at(-.20-.14*ss(0,.7,t),s.V-.16-.24*math.sin(math.pi*min(max(t,0)/.9,1)),-.16),s.E@rot(math.pi/2,0,0)@rot(0,.5*math.sin(t*7),.25+.4*math.sin(t*5)),T,-.5)] if T<95.35 else []          # he is out of bed: cap, moss, and the blanket he threw off
        show(w,T,P,far=s.far,cut=c,things=bed,friend=dict(s.mouth,size=1.2,droop=[.06+.05*ss(95.4,95.7,T)*(1-ss(95.76,95.88,T))]*3,wag=.12*math.sin(T*3)+.45*settle(T,95.81)),loose=[crumbs(T,t,c.at((-1)**(j+1)*.165,lv[j],-.16),7,.009,.25,.2,.03,.8,seed=j,ground=float(c.at(0,s.V,0)[1])) for j,t in enumerate(n)]+[motes(T,c.at(0,s.V-.1,-.22),.16,1.35,60)],more=s.light_(T,1.3,P=P,face=1.3),gaps=[((.2,1.6),0.,1.2)])
        cv=keys(T,(94.65,lv[0]),(95.95,lv[6]-.10,'line'));return cam(c.at(.10,cv-.18,1.05),c.at(.02,cv-.13,-.2),50,T)
ALL=[stroll,stroll2,bow,falls3,bed,rock,rock2,rock3,climb]
BLOW=[(79.95,.05,6),(83.95,.04,5),(87.15,.06,8),(87.44,.06,8),(87.64,.07,9)]
