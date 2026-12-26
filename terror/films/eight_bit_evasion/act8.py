"""act 8, wood C, fresh morning. 128.05 to 143.95. the feather was not falling, it was floating. he practises being a feather. then he flies the very same way over an opening with no bottom, and it comes to catch him."""
from kit8 import *
from kit8 import _h
from terror import _ball
MID=(.55,3.0);YAW=.12                                   # where the feather comes up, where he jumps, the middle of the opening
rz=lambda a:A([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]]);rx=lambda a:rot(0,a,0)
WIDE=_h(.225,.200,.030)                                 # arms wide, like a feather
DRIFT=P_(hands=WIDE,feet=_h(.075,-.020,-.020),pitch=.30,spike=1.0,gaze=(0,.25),open=.95)
def air(w,**k):
    """the haze of this shot (and the plain one again for every shot that does not say anything)"""
    w.mood('morning',**{**w.q['sky'],**{a:b for a,b in k.items() if a!='void'}});q=w.S;v=k.get('void');q.void_=v[2] if v else 0.
    if v:q.vc[:]=[float(a) for a in v[0]];q.vr=v[1]
# ---------------------------------------------------------------- THE LINE. the feather goes this way at 128.05 and he goes it again at 136.05
def _line(T,V):
    a,b,c,d,e=V;hold=ss(a-.02,a+.48,T);up=ss(b-.10,b+.22,T);u=min(max((T-c+.04)/.86,0),1);sl=u*u*(3-2*u);dn=ss(d-.10,d+.24,T);v=min(max((T-e+.04)/1.25,0),1);aw=v*v*(3-2*v)
    x=.10*up-1.05*sl+.06*dn+1.35*aw;y=1.*hold+.62*up-.80*sl-.20*math.sin(math.pi*u)-.42*dn-.30*aw-.16*math.sin(math.pi*v);z=.10*up+.30*sl-.05*dn-.35*aw
    k=hold*(1-.4*aw);return A([x+.055*k*math.sin(2.6*(T-a)),y+.050*k*math.sin(3.7*(T-a)+.4),z+.03*k*math.sin(1.9*(T-a))])
def line(T,V):
    """where the breath carries things: right, up, toward us (1 = one step of the song's voice), and how far they tip: sideways, forward. held · a step up · a long slide down to the left · a step down · a slide away to the right"""
    p=_line(T,V);v=(_line(T+.06,V)-_line(T-.06,V))/.12;return p,float(np.clip(-v[0]*.34,-.55,.55)),float(np.clip(-v[1]*.10,-.25,.35))
def motes(T,c,n=46,r=.13,high=.75,low=-.15,k=1.,seed=3,s=.0042,glow=1.,eye=None):
    """warm breath, made visible: specks of dust that rise and shine"""
    if k<=.01:return None
    q=np.random.default_rng(seed).random((n,6));u=(q[:,0]+T*(.35+.35*q[:,1])/max(high-low,.1))%1.;a=q[:,2]*6.283+T*(.8+q[:,3])*(1-2*(q[:,4]>.5));R=r*(.25+.75*q[:,5]**.5)*(.75+.7*u);P=A(c,float)+np.stack([np.cos(a)*R,low+(high-low)*u,np.sin(a)*R],1);z=s*(.5+q[:,3])*np.sin(np.pi*u)**.6*k;z=z if eye is None else z*np.clip((np.linalg.norm(P-A(eye),axis=1)-.35)/.5,0,1);o=grid(P,A([1,0,0.]),A([0,1.,0]),A([0,0,1.]),z,np.tile(A([.8,.62,.36]),(n,1)));o[:,15:18]=A([1.5,1.0,.45])*glow;return o[z>4e-4]
class Abyss:
    """the ground opens as wide as the clearing and there is no bottom (giant.Chasm, made to fall away into blue black): a crumbly lip, earth with roots and stones, then slate, then nothing. pose(k): how far it is open, 0..1"""
    def __init__(s,ground,x,z,yaw=0.,half=1.65,deep=22.,seed=9,soil=100):
        s.g=ground;s.half=half;s.c=c=A([x,ground(x,z),z]);s.yaw=yaw;s.deep=deep;n=[pit._noise(seed+k) for k in range(6)];r=np.random.default_rng(seed);X=A([math.cos(yaw),0,-math.sin(yaw)]);Z=A([math.sin(yaw),0,math.cos(yaw)]);s.X,s.Z=X,Z;L=[];s.k=None
        nu,nv=80,130;q=np.linspace(-1,1,nu);dv=np.linspace(0,1,nv)**2.3*deep;W,U=np.meshgrid(dv,q,indexing='ij');sh=_sheet(nu,nv);s.parts=[]
        for sd in range(4):
            nr=(Z,X,-Z,-X)[sd];tn=(X,-Z,-X,Z)[sd];e=np.minimum(1,(1-np.abs(U))*8)*np.minimum(1,W/.10);led=np.floor(W*1.5+n[5](U*1.3+sd*3,0*W)*1.6);wob=((n[0](U*2.2+sd*5,W*1.0)-.5)*.62+(n[5](U*1.6+sd*7,led)-.5)*.22+(n[1](U*7+sd*9,W*4)-.5)*.16+(n[2](U*24+sd*7,W*17)-.5)*.035)*e*(.25+.75*np.minimum(W/1.6,1))/(1+np.maximum(W-1.2,0)*.45);w_=lambda u,v:wob[min(int((max(v,0)/deep)**(1/2.3)*(nv-1)+.5),nv-1),min(int((u+1)/2*(nu-1)+.5),nu-1)]
            P=(nr*(half+wob)[...,None]+tn*(U*half)[...,None]-A([0,1.,0])*W[...,None]).reshape(-1,3);N=_norm(P,sh);N*=-np.sign((N@nr).mean());band=n[3](U*1.4+sd*3,W*3.1+n[1](U*2,W)*1.2).ravel()[:,None];gr=n[4](U*30+sd*30,W*25).ravel()[:,None];v=W.ravel()[:,None];hum=np.clip(1-v/.25,0,1);dp=np.clip((v-.3)/3.2,0,1)**.8;sand=np.clip((band-.62)*4,0,1)*(1-dp)
            col=A([.66,.44,.27])*(1-dp)+A([.13,.17,.27])*dp;col=col*(1-hum)+A([.30,.20,.13])*hum;col=col*(1-sand*.5)+A([.90,.70,.46])*sand*.5;col=col*(.55+.6*band+.45*(gr-.3));o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=col;o[:,9]=(U.ravel()+sd*2)*half/.8;o[:,10]=W.ravel()/.8;o[:,11]=soil;L.append((o,sh))
            for _ in range(18):
                u,v,rr=r.uniform(-.9,.9),r.random()**2*5+.3,r.uniform(.03,.15);p=nr*(half+w_(u,v)+.42*rr)+tn*u*half-A([0,1.,0])*v;g,k=_ball(p,rr,A([.034,.031,.030])*r.uniform(.6,1.5)*(1-.6*min(v/3,1)),.7,0,11);g=np.array(g,np.float32);j=r.normal(size=3);g[:,:3]=p+(g[:,:3]-p)*(1+.18*np.sin((g[:,:3]-p)@(j/rr*1.4)))[:,None];L.append((g,k))
            for _ in range(20):
                u=r.uniform(-.96,.96);l=r.uniform(.12,1.)**2*1.5;rad=r.uniform(.003,.012);t=np.linspace(0,1,16);v0=r.random()**2*.6;j=r.normal(size=3);line=nr*(half+A([w_(u,.04+v0+x*l) for x in t])*np.minimum(t*3,1)-.015-.10*np.sin(t*2.6)*l)[:,None]+tn*(u*half+.22*j[0]*t*l+.09*np.sin(t*(4+3*j[1])+u*9)*t)[:,None]-A([0,1.,0])*(.04+v0+t*l)[:,None];tg=np.gradient(line,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);e1=np.cross(tg,A([.3,.1,.9]));e1/=np.linalg.norm(e1,axis=1,keepdims=True);e2=np.cross(tg,e1);an=np.arange(6)/6*2*np.pi;nn=np.cos(an)[None,:,None]*e1[:,None]+np.sin(an)[None,:,None]*e2[:,None];o=np.zeros((96,12),np.float32);o[:,:3]=(line[:,None]+nn*(rad*(1-.9*t))[:,None,None]).reshape(-1,3);o[:,3:6]=nn.reshape(-1,3);o[:,6:9]=A([.30,.19,.115])*r.uniform(.6,1.2);o[:,9]=.75;i=(np.arange(15)[:,None]*6+np.arange(6)[None]).ravel();i2=(np.arange(15)[:,None]*6+(np.arange(6)[None]+1)%6).ravel();L.append((o,np.concatenate([np.stack([i,i2,i+6],1),np.stack([i2,i2+6,i+6],1)])))
        o=np.zeros((4,12),np.float32);h=half*1.3;o[:,:3]=[[-h,-deep,-h],[h,-deep,-h],[h,-deep,h],[-h,-deep,h]];o[:,4]=1;o[:,6:9]=[.02,.03,.05];o[:,9]=.9;L.append((o,A([[0,2,1],[0,3,2]])));s.v,s.f=join(L);s.d=np.maximum(-s.v[:,1],0);s.n=n;s.last=None
    def lip(s,k):
        """the crumbly edge that lies on the needles all round"""
        h=s.half*k;m=4*46;t=np.linspace(0,4,m+1);q=np.minimum(np.floor(t).astype(int),3);a=(t-q)*2-1;x=np.where(q==0,a,np.where(q==1,1,np.where(q==2,-a,-1)));z=np.where(q==0,-1,np.where(q==1,a,np.where(q==2,1,-a)));R=6;P=[];l2=np.hypot(x,z);rag=.6+.9*s.n[2](t*9,0*t+3)
        for j in range(R):
            w=j/(R-1);o=(h+(-.03+.17*w*rag)*min(k*3,1));p=s.c+s.X*(x*o)[:,None]+s.Z*(z*o)[:,None];y=A([s.g(a_,b_) for a_,b_ in p[:,[0,2]]]);up=A([-.05,.030,.034,.020,.008,-.006])[j]*(.5+.9*s.n[1](t*7+j,0*t+j))*min(k*3,1);p[:,1]=y+up;P.append(p)
        P=np.concatenate(P);n=m+1;i=(np.arange(R-1)[:,None]*n+np.arange(m)[None]).ravel();f=np.concatenate([np.stack([i,i+n,i+1],1),np.stack([i+1,i+n,i+n+1],1)]);N=_norm(P,f);N*=np.sign(N[:,1].mean());o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=A([.95,.80,.62])*(.45+.75*s.n[4](P[:,0]*23,P[:,2]*23)[:,None]);o[:,9]=P[:,0]/.9;o[:,10]=P[:,2]/.9;o[:,11]=100;return o,f
    def pose(s,k=1.):
        """gives (v,f), hole"""
        k=max(k,.02);h=pit.frame(s.c,s.yaw,s.half*k,s.deep,(0,1.,0));h['top']=.6;h['cubetop']=.8
        if s.last is not None and s.last[0]==round(k,4):return s.last[1],h
        v=s.v.copy();v[:,[0,2]]*=k;a=np.arctan2(v[:,0],v[:,2]);tb=np.linspace(-np.pi,np.pi,241);e=[]
        for b in tb:
            d=A([math.sin(b),math.cos(b)]);loc=A([d[0]*s.X[0]+d[1]*s.X[2],d[0]*s.Z[0]+d[1]*s.Z[2]]);d=d*s.half*k/np.abs(loc).max();e.append(s.g(s.c[0]+d[0],s.c[2]+d[1])-s.c[1])
        v[:,1]+=(np.interp(a,tb,e)*np.exp(-s.d/.35)).astype(np.float32);v[:,:3]+=s.c.astype(np.float32);m=join([(v,s.f),s.lip(k)]);s.last=(round(k,4),m);return m,h
def dapple(w,pit_,spots,far=7.,wide=3.0,n=170):
    """leaves far up toward the sun that shade the opening and nothing else, with a few gaps: only these spots [(place, how wide)] get sun, the ground all round lies in full light. goes into show(far=[...])"""
    d=A(list(w.S.sun));o=pit_.c+d*far;u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);v=np.cross(u,d);g=np.linspace(-wide,wide,n);a,b=np.meshgrid(g,g,indexing='ij');m=(g[1]-g[0])*.5;P=o+a.reshape(-1,1)*u+b.reshape(-1,1)*v;q=P-pit_.c;q=q-d*(q[:,1:2]/d[1]);h=pit_.half*1.0;keep=((np.abs(q@pit_.X)<h)&(np.abs(q@pit_.Z)<h)).reshape(n,n);C=(a+m,b+m)
    for c,r in spots:e=A(c,float)-pit_.c;x,y=e@u,e@v;t=np.arctan2(C[1]-y,C[0]-x);keep&=np.hypot(C[0]-x,C[1]-y)>r*(1+.12*np.sin(t*3+x*9)+.06*np.sin(t*7+y*5))
    V=np.zeros((n*n,12),np.float32);V[:,:3]=P;V[:,3:6]=d;V[:,6:9]=[.05,.08,.02];V[:,9]=.9;keep[-1]=False;keep[:,-1]=False;i=np.flatnonzero(keep.ravel());return V,np.concatenate([np.stack([i,i+1,i+n],1),np.stack([i+1,i+n+1,i+n],1)]).astype(np.uint32)
def _norm(P,F):
    N=np.zeros_like(P);fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for a in range(3):np.add.at(N,F[:,a],fn)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def _sheet(n,m):i=(np.arange(m-1)[:,None]*n+np.arange(n-1)[None]).ravel();return np.concatenate([np.stack([i,i+n,i+1],1),np.stack([i+1,i+n,i+n+1],1)])
SEED=dict(feather=2.7,practise=0.,practise2=.9,leap=.3,float1=0.,float2=1.5,float3=0.,grab=0.,grab2=2.7,grab3=.3)      # when he blinks
class C8(Shot):
    wood,light='C','fresh'
    def setup(s):
        w=s.w;s.c=A([MID[0],w.y(*MID),MID[1]]);s.X=A([math.cos(YAW),0,-math.sin(YAW)]);s.Z=A([math.sin(YAW),0,math.cos(YAW)]);s.Y=A([0,1.,0])
    def go(s,p,k):return s.c+s.X*p[0]*k[0]+s.Y*p[1]*k[1]+s.Z*p[2]*k[2]
    def at(s,x,z,up=0.):q=s.c+s.X*x+s.Z*z;return A([q[0],s.w.y(q[0],q[2])+up,q[2]])
class feather(C8):
    """the hole breathes out, and the feather comes up on the warm air. it hangs, steps up, slides down, steps down, slides away. it was not falling, it was floating"""
    name,a,b='feather',128.29,131.95
    def draw(s,T):
        w,c=s.w,s.c;air(w);p,ro,pi=line(T,VOICE);sink=ss(131.62,132.06,T);f=s.go(p,(.20,.21,.22))+A([.105,.02-.24*(1-ss(128.0,128.30,T))-.30*sink,.0]);f=f+s.X*(-.20)*sink
        R=rz(ro*1.3+.10*math.sin(T*2.6))@rx(.45+pi)@rot(1.25+.25*math.sin(T*.9));F=w.things.feather(f,R=R,size=.95,curl=.5,T=T);F[0][:,6:9]*=.62
        at=s.at(-.315,.03,.0);up=lambda x,y=.0:[(-.098-.4*x,.050+x+y,.100-.3*x),(.098+.4*x,.050+x-y,.100-.3*x)];d=keys(T,(128.05,{**SIT,'open':1.,'spike':.9,'smile':.2}),(128.55,{**SIT,'lean':-.06,'spike':1.25}),(128.95,{**SIT,'lean':-.08,'spike':1.05}),(129.16,{**SIT,'lean':-.17,'squash':.97,'spike':1.15,'hands':up(.035)}),(129.65,{**SIT,'lean':-.13,'squash':.95,'hands':up(.030)}),(130.10,{**SIT,'lean':-.04,'squash':.93,'hands':up(.055,.03)}),(130.50,{**SIT,'lean':-.10,'squash':.92,'hands':up(.050,-.03),'spike':.95}),(130.74,{**SIT,'lean':-.03,'squash':.84,'hands':up(.020)}),(131.15,{**SIT,'lean':.02,'squash':.86,'hands':up(.015)}),(131.65,{**SIT,'lean':.0,'squash':.90,'hands':up(.025),'spike':.95}),(131.95,{**SIT,'lean':.17,'squash':1.0,'spike':1.1,'hands':up(.030)}));d['tilt']=d['tilt']+ro*.42*ss(129.2,129.9,T)
        P=posed(alive(d,T,.6,SEED[s.name]),at,YAW+.55,look=f);b=ss(128.0,128.25,T)*(1-.6*ss(131.7,131.95,T))
        show(w,T,P,friend=dict(x=MID[0],z=MID[1],yaw=YAW,floor=-.34,wag=.15*math.sin(T*2.2),look=f,sway=math.sin(T*2)),things=[F],loose=[motes(T,c,k=b)],more=[(c-A([0,.10,0]),.10,(.30*b,.20*b,.09*b),.0)],key=.35,gaps=[(MID,0.,.42)])
        u=ss(128.05,131.9,T);return cam(c+mix((.06,.62,1.36),(-.02,.52,1.16),u),c+mix((-.03,.145,0),(-.08,.135,0),u),42,T)
class practise(C8):
    """he practises being a feather: arms wide, on tiptoe, long, long, short, tilt left, tilt right, bottom. his friend slides along underneath, just in case"""
    name,a,b='practise',131.95,134.30
    def setup(s):super().setup();s.way=Path(s.w,[(-.32,3.20),(-.04,3.24),(.26,3.15),MID])
    def draw(s,T):
        w,c=s.w,s.c;air(w);W=s.way;g=keys(T,(131.94,.02),(132.29,.18),(132.64,.36),(132.94,.47),(133.30,.58),(133.65,.70),(133.94,W.L));at,_=W.at(g);b=bob(T)
        t0=lambda x:A(_h(.225,.180+x,.030))
        d=keys(T,(131.95,{**TIPTOE,'hands':t0(0)}),(132.10,{**TIPTOE,'hands':t0(.05),'tilt':.12}),(132.45,{**TIPTOE,'hands':t0(-.02),'tilt':-.12}),(132.80,{**TIPTOE,'hands':t0(.05),'tilt':.0}),(132.98,{**TIPTOE,'hands':[(-.215,.085,.03),(.215,.275,.03)],'tilt':.36,'open':.6},'hit'),(133.16,{**TIPTOE,'hands':[(-.215,.090,.03),(.215,.270,.03)],'tilt':.33,'open':.6}),(133.33,{**TIPTOE,'hands':[(-.215,.275,.03),(.215,.085,.03)],'tilt':-.40,'open':.6},'hit'),(133.55,{**TIPTOE,'hands':[(-.215,.270,.03),(.215,.090,.03)],'tilt':-.46}),(133.74,{**FALL,'smile':-.4,'tilt':-.25}),(133.94,{**SIT,'hands':A(_h(.150,.170,.04)),'spike':1.2},'hit'),(134.04,{**SIT,'squash':.76,'spike':1.15,'hands':A(_h(.140,.040,.06))},'out'),(134.30,{**SIT,'gaze':(.7,-.3)}))
        gs=keys(T,(131.95,-.22),(132.60,-.10),(132.72,-.06),(133.15,.50,'line'),(133.75,W.L-.02,'out'),(134.,W.L));fx,_=W.at(gs);mv=ss(132.62,132.74,T)*(1-ss(133.5,133.75,T));fl=keys(T,(131.95,.0),(132.6,.0),(132.75,.040),(133.94,.040),(134.04,.008,'out'),(134.30,.022))
        lift=.0;
        if T>133.5:lift=.040*ss(133.45,133.6,T)+.07*math.sin(math.pi*min(max((T-133.60)/.34,0),1));lift=lift if T<133.94 else fl
        P=posed(alive(d,T,.5,SEED[s.name]),at+A([0,lift+.012*b*(T<133.5),0]),YAW+.18);ph=limp(T)
        if T<132.9:Q=walk(ph,at,0,stride=.09);P.feet=[A([f[0]*.75,f[1]+.012,f[2]]) for f in Q.feet]
        show(w,T,P,friend=dict(x=fx[0],z=fx[2],yaw=YAW,floor=fl,wag=.12*math.sin(T*2.2)+.45*mv*math.sin(T*13)+.4*settle(T,133.94),droop=[.45*mv+.5*fall(T,133.94,.2)]*3,look=P.at+A([0,.2,0])),loose=[crumbs(T,t,fx,5,.010,.35,.45,.18,.8,seed=int(t*10)) for t in A([132.70,132.80,132.92,133.05,133.18,133.32,133.5])]+[crumbs(T,133.94,c,16,.008,.5,.5,.18,.8)],key=.28,gaps=[((.2,3.1),0.,.75)])
        m=mix(s.at(-.58,.12),c,ss(132.1,134.0,T)*.94);return cam(m+A([.05,.50,1.55]),m+A([.0,.14,0]),43,T)
class practise2(C8):
    """once more. and this time they do it together: down, down, and"""
    name,a,b='practise2',134.30,135.95
    def draw(s,T):
        w,c=s.w,s.c;air(w);t0=lambda x:A(_h(.225,.180+x,.030));x=keys(T,(134.30,0.),(134.66,0.),(134.94,.0),(135.95,0.))
        fl=keys(T,(134.30,.022),(134.60,.012),(135.32,.035),(135.44,.035),(135.80,-.080),(135.95,.045,'hit'))
        d=keys(T,(134.30,{**SIT,'gaze':(.7,-.3)}),(134.62,{**CROUCH,'hands':A(_h(.150,.060,.06))}),(134.94,{**TIPTOE,'hands':[(-.215,.085,.03),(.215,.275,.03)],'tilt':.30},'hit'),(135.12,{**TIPTOE,'hands':[(-.215,.090,.03),(.215,.270,.03)],'tilt':.27}),(135.30,{**TIPTOE,'hands':[(-.215,.275,.03),(.215,.085,.03)],'tilt':-.30},'hit'),(135.42,{**TIPTOE,'hands':t0(.05),'tilt':-.05}),(135.80,{**CROUCH,'squash':.70,'hands':A(_h(.170,.035,-.05)),'spike':.6,'gaze':(0,.7),'lean':.05}),(135.95,{**UP,'hands':t0(.05),'gaze':(0,.8)},'hit'))
        P=posed(alive(d,T,.5,SEED[s.name]),c+A([0,fl+.004,0]),YAW+.30);ro=w.fr.inside.rocks;w.fr.inside.rocks=[];slip=.075*math.sin(2*math.pi*ss(134.62,135.02,T))
        show(w,T,P,friend=dict(x=MID[0]+slip,z=MID[1],yaw=YAW,floor=fl,wag=.12*math.sin(T*2.2)+.35*math.sin(T*13)*ss(134.62,134.72,T)*(1-ss(134.95,135.2,T)),droop=[.55*ss(135.40,135.80,T)*(1-ss(135.86,135.95,T))]*3,look=P.at+A([0,.2,0])),loose=[crumbs(T,t,c,6,.008,.35,.45,.2,.8,seed=int(t*10)) for t in (134.70,134.80,134.94,135.30)],key=.28,gaps=[((.2,3.1),0.,.75)]);w.fr.inside.rocks=ro
        u=ss(134.3,135.9,T);return cam(c+mix((.56,.34,1.16),(.40,.44,1.22),u),c+mix((.05,.160,0),(.04,.148,0),u),42,T)
NIGHTBLUE=dict(fogc=(.028,.064,.175),sig=.078,g=.50)      # the haze over the opening: thin and blue, so that the deep turns blue black and the sunbeams show
class Fly(C8):
    K=(1.02,.44,.60)
    def where(s,T,base=.06):j=ss(135.95,136.16,T);return s.go(line(T,VOICE2)[0],s.K)+A([0,base*j+.049*(1-j),0])
    def follow(s,T,k=1.):return mix(np.mean([s.where(T+x) for x in np.linspace(-.42,.42,13)],0),s.where(T),1-k)          # what the camera looks after: his way, but calmer
    def body(s,T,d,yaw=None,look=None,tip=1.,much=.5,base=.06):
        p,ro,pi=line(T,VOICE2);at=s.where(T,base);d=dict(d);d['roll']=d['roll']+ro*tip;d['pitch']=d['pitch']+pi*tip;return posed(alive(d,T,much,SEED[s.name]),at,YAW if yaw is None else yaw,look)
    def deep(s):
        s.pit=s.w.abyss8=getattr(s.w,'abyss8',None) or Abyss(s.w.y,MID[0],MID[1],YAW)
        s.spots=[(s.go(q,(1,1,1)),r) for q,r in(((.06,.66,.06),.26),((-.97,.33,.25),.25),((.47,.22,.0),.24),((-.55,-.2,-1.3),.13),((1.0,.0,-.9),.12))];s.leaves=dapple(s.w,s.pit,s.spots);s.beams=[(MID,0.,3.6,.2)]
    def over(s,T,P,k=1.,fog=None,leaves=True,friend=None,**m):
        """him over the opening"""
        fog=NIGHTBLUE if fog is None else fog;air(s.w,**{'void':(s.c+A([0,3.4,0]),7.6,.80),**fog} if leaves else fog);v,h=s.pit.pose(k);q=dict(x=MID[0],z=MID[1],yaw=YAW,floor=0.,half=1.65*k,at=(1.045,-.80+.86*k),size=1.+2.*k,fall=-s.X,droop=[.34*k,.28*k,.31*k],look=P.at if P is not None else None,wag=.12*math.sin(T*2.1));q.update(friend or {});q['cut']=[h];far=[v]+([s.leaves] if leaves else [])+list(m.pop('far',[]));show(s.w,T,P,friend=q,far=far,**{**dict(gaps=s.beams if leaves else [(MID,0.,1.2)],key=.6),**m})
class leap(Fly):
    """he jumps, arms wide. and the same breath takes him"""
    name,a,b='leap',135.95,136.65
    def draw(s,T):
        w,c=s.w,s.c;air(w);d=keys(T,(135.95,{**UP,'hands':A(_h(.200,.230,.03)),'gaze':(0,.8)}),(136.10,{**DRIFT,'pitch':-.10,'spike':1.35,'hands':A(_h(.225,.235,.03)),'gaze':(0,.4)}),(136.40,{**DRIFT,'pitch':-.15,'spike':1.4,'gaze':(0,-.5)}),(136.65,{**DRIFT,'pitch':-.15,'spike':1.25,'gaze':(0,.2)}));P=s.body(T,d)
        fl=keys(T,(135.95,.045),(136.10,-.45,'out'));b=ss(135.98,136.15,T);show(w,T,P,friend=dict(x=MID[0],z=MID[1],yaw=YAW,floor=fl,look=P.at+A([0,.2,0]),wag=.4*settle(T,135.95)),loose=[motes(T,c,70,r=.16,high=1.1,k=b,s=.005),crumbs(T,135.95,c,26,.011,.8,1.3,.18,.9)],more=[(c-A([0,.12,0]),.10,(.40*b,.27*b,.12*b),0.)],key=.35+.5*ss(136.1,136.5,T),gaps=[(MID,0.,1.1)])
        u=ss(135.90,136.40,T);return cam(c+mix((.04,.46,1.30),(.02,.74,1.90),u),c+mix((.02,.17,0),(.0,.395,0),u),mix(42,47,u),T)
class float1(Fly):
    """under him it opens, as wide as the clearing, and there is no bottom"""
    name,a,b='float1',136.65,137.65
    def setup(s):super().setup();s.deep()
    def draw(s,T):
        w,c=s.w,s.c;op=keys(T,(136.60,.11),(137.10,1.,'out'));d=keys(T,(136.65,{**DRIFT,'pitch':-.35}),(137.0,{**DRIFT,'pitch':-.65,'open':1.}),(137.65,{**DRIFT,'pitch':-.35}));P=s.body(T,d);u=ss(136.60,137.50,T)*.94+.06*(T-136.6)/1.05;e=mix(P.at+A([.0,.95,.80]),c+A([.28,2.75,1.06]),u);s.over(T,P,op,key=.45+15.*ss(137.25,137.56,T),loose=[motes(T,c,60,r=1.,high=1.,low=-1.5,s=.007,eye=e)])
        return cam(e,mix(P.at+A([0,.08,0]),c+A([.02,-.56,-.05]),u**1.8),mix(46,60,u),T)
class float2(Fly):
    """he goes the feather's way, step for step"""
    name,a,b='float2',137.65,139.65
    def setup(s):super().setup();s.deep()
    def draw(s,T):
        d=keys(T,(137.65,{**DRIFT,'pitch':-.45}),(138.2,{**DRIFT,'pitch':-.40,'open':.75}),(138.57,{**DRIFT,'pitch':-.40,'open':.9,'hands':_h(.225,.170,.030)}),(138.72,{**DRIFT,'pitch':-.38,'spike':1.45,'open':1.,'hands':_h(.190,.290,.030),'feet':_h(.095,-.030,.030)}),(139.02,{**DRIFT,'pitch':-.48,'open':.8,'hands':_h(.228,.185,.030)}),(139.65,{**DRIFT,'pitch':-.45,'open':.65}));P=s.body(T,d);m=s.follow(T);u=ss(137.65,139.65,T);e=m+mix((.10,1.62,.78),(-.42,.98,.66),u);s.over(T,P,key=.8+44.*(.35+.65*ss(137.70,137.86,T))*(1-ss(138.06,138.30,T)),loose=[motes(T,s.c,60,r=1.,high=1.,low=-1.5,s=.007,eye=e)])
        return cam(e,m+mix((.10,-.10,.02),(.10,.04,.0),u),47,T)
class float3(Fly):
    """from far below: he slides away across the light"""
    name,a,b='float3',139.65,140.94;ex=.86
    def setup(s):super().setup();s.deep()
    def draw(s,T):
        d=keys(T,(139.65,{**DRIFT,'pitch':.05,'gaze':(0,-.15),'open':.85}),(140.94,{**DRIFT,'pitch':.05,'gaze':(0,-.2),'open':.9}));P=s.body(T,d);u=ss(139.6,140.9,T);m=mix(s.follow(140.25),s.follow(T),.52);m[1]=s.follow(T)[1]+mix(.085,.05,ss(139.7,140.4,T));e=m+mix((-.16,-.62,.90),(-.06,-.70,.94),u);s.over(T,P,leaves=False,fog=dict(fogc=(.16,.24,.38),sig=.03,g=.5),key=(P.at+A([-.40,-.05,.75]),60.),gaps=[(MID,0.,1.5)],loose=[motes(T,s.c,60,r=1.,high=1.,low=-1.5,s=.006,eye=e)])
        return cam(e,m+A([0,.02,0]),62,T,lens=.004)
RISE=((141.10,-7.),(141.46,-3.7),(142.65,-2.35),(142.94,-1.80),(143.30,-1.25),(143.65,-.68),(143.94,-.075))      # how high the floor of cubes stands: two big steps, then one on every step of the shuffle
SIZES=((0.,.066),(142.65,.110),(143.30,.165),(143.65,.236))
def coming(s,T):
    """far below little cubes gather, and climb: the floor that comes to catch him. gives rows for loose, and its height now"""
    H=lambda t:keys(t,RISE[0],*[(a,b,'hit') for a,b in RISE[1:]]);u=[b for a,b in SIZES if T>=a][-1];n=int(round(2*s.pit.half/u));u=2*s.pit.half/n;i,j=np.meshgrid(np.arange(n),np.arange(n),indexing='ij');i,j=i.ravel(),j.ravel();q=DICE[(i*41+j*1693+n*7)%4096];x=(i+.5)*u-s.pit.half;z=(j+.5)*u-s.pit.half;r=np.hypot(x-.47,z);h0=H(T);h1=H(T-.07);wide=keys(T,(141.12,.0),(141.46,.40,'hit'),(142.35,1.7),(142.65,2.6))
    k=np.clip((wide-r)/.55,0,1);k=k*k*(3-2*k);y=(h0*np.clip(1-r*.7,0,1)+h1*np.clip(r*.7,0,1))-u*np.floor(r*1.1+q[:,0]*.9)*1.;col=np.where((q[:,2]<.62)[:,None],MOSSY*1.9,np.where((q[:,2]<.8)[:,None],NEEDLE*1.6,EARTH*1.9))*(.65+.8*q[:,1:2]);o=[]
    a=q[:,3]*6.283;m=np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a)));X0=np.cos(a)/m*s.pit.half*1.05;Z0=np.sin(a)/m*s.pit.half*1.05;Y0=y-.9+1.6*q[:,4];t=k>.004;bow=np.sin(np.pi*k)*.35
    for l in range(3):
        g=t if l==0 else t&(k>.98)
        if g.any():P=s.pit.c+s.pit.X*(X0+(x-X0)*k)[g,None]+s.pit.Z*(Z0+(z-Z0)*k)[g,None]+A([0,1.,0])*((Y0+(y-Y0)*k+bow)[g]-(l+.5)*u)[:,None];C=col[g] if l==0 else EARTH*1.5*(.6+.9*q[g,1:2]);G_=grid(P,s.pit.X,A([0,1.,0]),s.pit.Z,u*(.25+.75*k[g]),C);G_[:,15:18]=C*.5;o.append(G_)
    return (np.concatenate(o) if o else None),h0
class Grab(Fly):
    def setup(s):super().setup();s.deep()
    def mate(s,h,**k):q=s.go((.47,0,-.12),(1,1,1));return dict(x=q[0],z=q[2],yaw=YAW,half=.18,at=(1.45,-.45),floor=0.,extra=h+s.c[1]-s.w.y(q[0],q[2])+.004,cubes=k.pop('u',.06),size=1.7,**k)
    def lampon(s,h,k=1.):return [(s.go((.2,h+1.1,.35),(1,1,1)),.20,A([3.4,2.6,1.5])*k,0.)]
class grab(Grab):
    """six claws remember, and grab the air. nothing there. he hangs on nothing at all, and it is all right"""
    name,a,b='grab',140.94,141.46
    def draw(s,T):
        w,c=s.w,s.c;G=A(_h(.115,.205,.135));r=.018*math.sin(T*46)*(140.94<T<141.33);d=keys(T,(140.90,{**DRIFT,'open':.8}),(141.00,{**DRIFT,'pitch':-.32,'hands':G,'spike':1.35,'gaze':(0,.1),'smile':.1},'out'),(141.31,{**DRIFT,'pitch':-.32,'hands':G,'spike':1.3,'smile':.1}),(141.40,{**DRIFT,'pitch':-.36,'hands':A(_h(.125,.170,.135)),'gaze':(0,-.7),'lean':.10,'smile':.3}),(141.46,{**DRIFT,'pitch':-.42,'hands':A(_h(.135,.155,.130)),'gaze':(0,-1.),'lean':.16,'smile':.3}));d['hands']=A(d['hands'])+A([[0,r,0],[0,-r,0]]);P=s.body(T,d);e=P.at+mix((-.08,.90,.80),(-.04,.93,.74),ss(140.94,141.46,T));s.over(T,P,claws=tick(T,SIX(140.94)),key=.4,loose=[motes(T,c,60,r=1.,high=1.,low=-1.5,s=.006,eye=e)])
        return cam(e,P.at+A([0,.132,.01]),43,T)
class grab2(Grab):
    """he looks down. far below little cubes gather, and climb towards him in two big steps"""
    name,a,b='grab2',141.46,142.65
    def draw(s,T):
        w,c=s.w,s.c;L,h=coming(s,T);d=keys(T,(141.46,{**DRIFT,'pitch':-.50,'gaze':(0,-1.),'hands':A(_h(.215,.150,.05)),'feet':_h(.085,-.005,.09)}),(142.05,{**DRIFT,'pitch':-.50,'gaze':(.1,-1.),'spike':.95,'hands':A(_h(.215,.150,.05)),'feet':_h(.085,-.005,.09)}),(142.35,{**DRIFT,'pitch':-.62,'gaze':(0,.35),'hands':A(_h(.215,.170,.05)),'feet':_h(.085,-.005,.09)}),(142.65,{**DRIFT,'pitch':-.55,'gaze':(0,-.8),'hands':A(_h(.225,.190,.05)),'feet':_h(.085,-.005,.09)}));P=s.body(T,d,much=.8)
        s.over(T,P,friend=s.mate(h,blades=T>141.3,look=P.at),key=.35,loose=[L,motes(T,c,60,r=1.,high=1.,low=-1.5,s=.006,eye=P.at+A([-.1,1.4,.5]))],more=s.lampon(h));u=ss(141.4,142.7,T)
        return cam(P.at+mix((-.10,1.30,.50),(-.16,1.55,.60),u),P.at+mix((-.10,.0,.02),(-.12,.0,.02),u)*A([1,0,1])-A([0,.35,0]),62,T)
class grab3(Grab):
    """it is coming to catch him. up go his arms"""
    name,a,b='grab3',142.65,143.95
    def draw(s,T):
        w,c=s.w,s.c;L,h=coming(s,T);J=A(_h(.165,.275,.035));f=_h(.090,.0,.085);d=keys(T,(142.65,{**DRIFT,'pitch':-.20,'gaze':(0,-.9),'hands':A(_h(.215,.170,.05)),'feet':f}),(142.94,{**DRIFT,'pitch':-.15,'gaze':(0,-.6),'spike':1.15,'hands':A(_h(.200,.215,.05)),'feet':f}),(143.30,{**UP,'pitch':-.12,'hands':J,'feet':f,'gaze':(0,.1),'spike':1.3},'hit'),(143.48,{**UP,'pitch':-.10,'hands':J-A([0,.035,0]),'feet':f,'gaze':(0,.1),'tilt':.10}),(143.65,{**UP,'pitch':-.10,'hands':J,'feet':f,'tilt':-.10},'hit'),(143.95,{**UP,'pitch':-.05,'hands':J+A([0,.01,0]),'feet':_h(.085,.0,.105),'squash':1.06,'spike':1.4}));P=s.body(T,d,much=.8);P.at=P.at+A([0,.07*math.sin(math.pi*ss(143.25,143.62,T))+.05*ss(143.62,143.75,T)*(1-ss(143.78,143.95,T))-.10*ss(143.70,143.95,T),0])
        cr=[crumbs(T,t,s.go((.47,y,0),(1,1,1)),26,.03,1.3,1.7,.9,.7,seed=k,ground=c[1]+y) for k,(t,y) in enumerate(RISE[2:6])]
        s.over(T,P,friend=s.mate(h,look=P.at,u=.06 if T<143.30 else .12),key=.4,loose=[L,motes(T,c,40,r=1.,high=1.,low=-1.,s=.006,eye=P.at+A([.4,.9,.9]))]+cr,more=s.lampon(min(h,-.9)));u=ss(142.65,143.95,T)
        return cam(P.at+mix((.66,1.12,.62),(.10,.64,1.32),u),P.at+mix((-.06,-.17,-.02),(.03,-.01,0),u),54,T)
ALL=[feather,practise,practise2,leap,float1,float2,float3,grab,grab2,grab3]
BLOW=[(133.94,.03,4),(135.95,.04,5),(142.65,.03,4)]
