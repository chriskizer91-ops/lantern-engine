"""act 8, wood C, fresh morning. 128.29 to 143.95. the feather was not falling, it was floating. he practises being a feather. then he flies the very same way over an opening with no bottom, and it comes to catch him."""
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
# ---------------------------------------------------------------- THE LINE. the feather goes this way from 128.05 on and he goes it again at 136.05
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
        s.g=ground;s.half=half;s.c=c=A([x,ground(x,z),z]);s.yaw=yaw;s.deep=deep;n=[pit._noise(seed+k) for k in range(6)];r=np.random.default_rng(seed);X=A([math.cos(yaw),0,-math.sin(yaw)]);Z=A([math.sin(yaw),0,math.cos(yaw)]);s.X,s.Z=X,Z;L=[];s.k=None;s.root=[];s.stone=[]
        nu,nv=80,130;q=np.linspace(-1,1,nu);dv=np.linspace(0,1,nv)**2.3*deep;W,U=np.meshgrid(dv,q,indexing='ij');sh=_sheet(nu,nv);s.parts=[]
        for sd in range(4):
            nr=(Z,X,-Z,-X)[sd];tn=(X,-Z,-X,Z)[sd];e=np.minimum(1,(1-np.abs(U))*8)*np.minimum(1,W/.10);led=np.floor(W*1.5+n[5](U*1.3+sd*3,0*W)*1.6);wob=((n[0](U*2.2+sd*5,W*1.0)-.5)*.62+(n[5](U*1.6+sd*7,led)-.5)*.22+(n[1](U*7+sd*9,W*4)-.5)*.16+(n[2](U*24+sd*7,W*17)-.5)*.035)*e*(.25+.75*np.minimum(W/1.6,1))/(1+np.maximum(W-1.2,0)*.45);w_=lambda u,v:wob[min(int((max(v,0)/deep)**(1/2.3)*(nv-1)+.5),nv-1),min(int((u+1)/2*(nu-1)+.5),nu-1)]
            P=(nr*(half+wob)[...,None]+tn*(U*half)[...,None]-A([0,1.,0])*W[...,None]).reshape(-1,3);N=_norm(P,sh);N*=-np.sign((N@nr).mean());band=n[3](U*1.4+sd*3,W*3.1+n[1](U*2,W)*1.2).ravel()[:,None];gr=n[4](U*30+sd*30,W*25).ravel()[:,None];v=W.ravel()[:,None];hum=np.clip(1-v/.25,0,1);dp=np.clip((v-.3)/3.2,0,1)**.8;sand=np.clip((band-.62)*4,0,1)*(1-dp)
            col=A([.66,.44,.27])*(1-dp)+A([.13,.17,.27])*dp;col=col*(1-hum)+A([.30,.20,.13])*hum;col=col*(1-sand*.5)+A([.90,.70,.46])*sand*.5;col=col*(.55+.6*band+.45*(gr-.3));o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=col;o[:,9]=(U.ravel()+sd*2)*half/.8;o[:,10]=W.ravel()/.8;o[:,11]=soil;L.append((o,sh))
            for _ in range(18):
                u,v,rr=r.uniform(-.9,.9),r.random()**2*5+.3,r.uniform(.03,.15);p=nr*(half+w_(u,v)+.42*rr)+tn*u*half-A([0,1.,0])*v;g,k=_ball(p,rr,A([.034,.031,.030])*r.uniform(.6,1.5)*(1-.6*min(v/3,1)),.7,0,11);g=np.array(g,np.float32);j=r.normal(size=3);g[:,:3]=p+(g[:,:3]-p)*(1+.18*np.sin((g[:,:3]-p)@(j/rr*1.4)))[:,None];s.stone.append((sum(len(a) for a,_ in L),sum(len(a) for a,_ in L)+len(g)));L.append((g,k))
            s.root+=[sum(len(a) for a,_ in L)+96*j for j in range(20)]          # where each root begins in the list of points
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
def dapple(w,pit_,spots,far=7.,wide=3.0,n=170,k=1.):
    """leaves far up toward the sun that shade the opening and nothing else, with a few gaps: only these spots [(place, how wide)] get sun, the ground all round lies in full light. goes into show(far=[...])"""
    d=A(list(w.S.sun));o=pit_.c+d*far;u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);v=np.cross(u,d);g=np.linspace(-wide,wide,n);a,b=np.meshgrid(g,g,indexing='ij');m=(g[1]-g[0])*.5;P=o+a.reshape(-1,1)*u+b.reshape(-1,1)*v;q=P-pit_.c;q=q-d*(q[:,1:2]/d[1]);h=pit_.half*k;keep=((np.abs(q@pit_.X)<h)&(np.abs(q@pit_.Z)<h)).reshape(n,n);C=(a+m,b+m)
    for c,r in spots:e=A(c,float)-pit_.c;x,y=e@u,e@v;t=np.arctan2(C[1]-y,C[0]-x);keep&=np.hypot(C[0]-x,C[1]-y)>r*(1+.12*np.sin(t*3+x*9)+.06*np.sin(t*7+y*5))
    V=np.zeros((n*n,12),np.float32);V[:,:3]=P;V[:,3:6]=d;V[:,6:9]=[.05,.08,.02];V[:,9]=.9;keep[-1]=False;keep[:,-1]=False;i=np.flatnonzero(keep.ravel());return V,np.concatenate([np.stack([i,i+1,i+n],1),np.stack([i+1,i+n+1,i+n],1)]).astype(np.uint32)
def noring(v,pit_,c,r,strong=20.):
    """the patch of sun that goes with him falls past him onto the wall below: a round brown ring with his shadow in it, like a burrow. so the earth there is darker by just as much as the sun makes it brighter (same edge as dapple(), soft as the sun is wide), and nothing is to be seen. a stone in its way draws back into the wall while the light is on it (stones shine, however dark)"""
    d=A(list(pit_.sun));u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);w_=np.cross(u,d);q=v[:,:3]-A(c,float);t=q@d;a,b=q@u,q@w_;o=A(c,float)-pit_.c;an=np.arctan2(b,a);e=r*(1+.12*np.sin(an*3+(o@u)*9)+.06*np.sin(an*7+(o@w_)*5));l=np.hypot(a,b)-e;below=ss_(.02,.14,-t)*ss_(.0,.10,pit_.c[1]-v[:,1]);I=(1-ss_(-.10,.10,l))*below;v=v.copy()
    for g in pit_.root:I[g:g+96]*=2.
    v[:,6:9]*=(1/(1+strong*I))[:,None].astype(np.float32)
    for g,m in pit_.stone:
        k=float((1-ss_(.02,.22,l[g:m].mean()))*below[g:m].mean())
        if k>0:p=v[g:m,:3].mean(0);v[g:m,:3]=p+(v[g:m,:3]-p)*(1-.97*k)
    return v
def _norm(P,F):
    N=np.zeros_like(P);fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for a in range(3):np.add.at(N,F[:,a],fn)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def _sheet(n,m):i=(np.arange(m-1)[:,None]*n+np.arange(n-1)[None]).ravel();return np.concatenate([np.stack([i,i+n,i+1],1),np.stack([i+1,i+n,i+n+1],1)])
SEED=dict(feather=2.7,practise=1.6,practise2=1.6,leap=1.6,float1=1.6,float2=1.6,float3=.9,grab=0.,grab2=2.7,grab3=.3)      # when he blinks. shots that flow into each other share one
class C8(Shot):
    wood,light='C','fresh'
    def setup(s):
        w=s.w;s.c=A([MID[0],w.y(*MID),MID[1]]);s.X=A([math.cos(YAW),0,-math.sin(YAW)]);s.Z=A([math.sin(YAW),0,math.cos(YAW)]);s.Y=A([0,1.,0])
    def go(s,p,k=(1,1,1)):return s.c+s.X*p[0]*k[0]+s.Y*p[1]*k[1]+s.Z*p[2]*k[2]
    def at(s,x,z,up=0.):q=s.c+s.X*x+s.Z*z;return A([q[0],s.w.y(q[0],q[2])+up,q[2]])
    def take(s,T):
        """ONE camera from the landing at 131.95 to the end of the feather's way at 139.65, without a jump: it goes along with him, comes closer, is thrown back by the leap, climbs while the ground opens, stands still for his step up and his step down"""
        c=s.c;m=mix(s.at(-.58,.12),c,ss(132.1,134.2,T));u=ss(134.4,135.9,T);e=m+mix((.05,.50,1.55),(.04,.46,1.30),u);t=m+mix((.0,.14,0),(.02,.17,0),u);f=mix(43,42,u)
        u=ss(135.90,136.38,T);e=mix(e,c+A([.02,.74,1.90]),u);t=mix(t,c+A([.0,.36,0]),u);f=mix(f,47,u)
        u=ss(136.28,136.80,T);e=mix(e,c+A([.06,1.56,1.80]),u);t=mix(t,c+A([.03,.47,-.18]),u);f=mix(f,50,u)
        u=ss(137.60,138.52,T);e=mix(e,c+A([-.36,1.48,1.52]),u);t=mix(t,c+A([-.56,.24,-.16]),u)
        u=ss(139.0,139.9,T);e=e+A([.10,-.05,-.08])*u;t=t+A([.12,-.03,0])*u
        return e,t,float(f)
class Dark(pit.Inside):
    """the inside of the hole for this one shot: no pale stones, and black a hand's breadth down (show() sets how dark for all shots; here it is darker)"""
    dark=property(lambda s:.012,lambda s,v:None)
class feather(C8):
    """the hole breathes out, and the feather comes up on the warm air. it hangs, steps up, slides down, steps down, slides away. it was not falling, it was floating"""
    name,a,b='feather',128.29,131.95
    def draw(s,T):
        w,c=s.w,s.c;air(w);v=VOICE[:4]+(140.,);p,ro,pi=line(T,v);far=min(max((T-131.60)/.40,0),1);far=far*far*(1.6-.6*far)          # the last step: away to the right, over the whole hole, at an even speed
        f=s.go(p,(.20,.21,.22))+A([.105,.02-.20*(1-ss(128.16,128.62,T)),.0])+s.X*(.34*far+.036*math.sin(4.2*(T-130.9))*ss(130.9,131.3,T))+A([0,.016*math.sin(8.4*(T-130.9))*ss(130.9,131.2,T)-.012*math.sin(math.pi*far),-.03*far])
        ro=ro+.26*math.sin(4.2*(T-131.0))*ss(130.95,131.3,T)*(1-far)-.42*far;R=rz(ro*1.3+.10*math.sin(T*2.6))@rx(.45+pi)@rot(1.25+.25*math.sin(T*.9));F=w.things.feather(f,R=R,size=.95,curl=.5,T=T);F[0][:,6:9]*=.62
        at=s.at(-.315,.03,.0);up=lambda x,y=.0:[(-.140-.3*x,.034+x+y,.075-.3*x),(.128+.4*x,.036+x-y,.085-.3*x)];d=keys(T,(128.05,{**SIT,'open':1.,'spike':.9,'smile':.2,'hands':up(0)}),(128.60,{**SIT,'lean':-.06,'spike':1.25,'hands':up(0)}),(128.95,{**SIT,'lean':-.08,'spike':1.05,'hands':up(0)}),(129.16,{**SIT,'lean':-.17,'squash':.97,'spike':1.15,'hands':up(.030)}),(129.65,{**SIT,'lean':-.13,'squash':.95,'hands':up(.020)}),(130.10,{**SIT,'lean':-.04,'squash':.93,'hands':up(.030,.02)}),(130.50,{**SIT,'lean':-.10,'squash':.92,'hands':up(.030,-.02),'spike':.95}),(130.74,{**SIT,'lean':-.03,'squash':.84,'hands':up(.010)}),(131.15,{**SIT,'lean':.02,'squash':.86,'hands':up(.005)}),(131.60,{**SIT,'lean':-.03,'squash':.92,'hands':up(.015),'spike':.95}),(131.95,{**SIT,'lean':-.02,'squash':1.03,'spike':1.15,'hands':up(.045)}));d['tilt']=d['tilt']+ro*.36*ss(129.2,129.9,T)
        P=posed(alive(d,T,.6,SEED[s.name]),at,YAW+.55,look=f);b=ss(128.0,128.25,T)*(1-.6*ss(131.7,131.95,T))
        old=w.fr.inside;w.fr.inside=I=Dark.__new__(Dark);I.__dict__.update({a:b for a,b in old.__dict__.items() if a!='dark'});I.rocks=[]          # no lamp in it either: it is a hole, and it is dark
        show(w,T,P,friend=dict(x=MID[0],z=MID[1],yaw=YAW,floor=-.34,wag=.15*math.sin(T*2.2),look=f,sway=math.sin(T*2)),things=[F],loose=[motes(T,c,k=b)],key=.35,gaps=[(MID,0.,.42)]);w.fr.inside=old
        u=ss(128.05,131.9,T);return cam(c+mix((.06,.77,1.29),(.02,.71,1.19),u),c+mix((-.03,.145,0),(-.03,.140,0),u),42,T)          # high enough to look down into it
class practise(C8):
    """he practises being a feather. a hop, flat on the kick. arms wide, on tiptoe, long, long, short. his friend comes after him, slips underneath, lifts him, and carries him off: tilt left, tilt right, bottom"""
    name,a,b='practise',131.95,134.30
    def setup(s):super().setup();s.way=Path(s.w,[(-.32,3.20),(-.04,3.24),(.26,3.15),MID])
    def draw(s,T):
        w=s.w;air(w);W=s.way;ON=133.12                            # from here on it carries him
        go_=lambda T:keys(T,(131.94,.02),(132.08,.02),(132.29,.15),(132.64,.33),(132.94,.46),(133.10,.50),(133.24,.50),(133.72,W.L),(134.30,W.L));g=go_(T);gs=keys(T,(131.95,-.52),(132.55,-.34),(132.70,-.28),(133.10,.50),(133.24,.50),(133.72,W.L),(134.30,W.L));at,_=W.at(g);fx,_=W.at(gs)
        fl=keys(T,(131.95,.0),(ON,.0),(133.30,.045),(133.90,.045),(134.10,.012),(134.30,.022));hop=max(0.,.046*(132.006-T)/.048)+.055*math.sin(math.pi*min(max((T-133.66)/.28,0),1));mv=ss(132.62,132.74,T)*(1-ss(133.60,133.80,T));t0=lambda x:A(_h(.225,.180+x,.030))
        d=keys(T,(131.95,{**STAND,'squash':.97,'spike':1.2,'hands':A(_h(.225,.190,.04)),'gaze':(0,.0)}),(132.05,{**CROUCH,'squash':.64,'lean':.04,'spike':1.35,'hands':A(_h(.225,.105,.05)),'gaze':(0,.1)}),(132.12,{**CROUCH,'squash':.72,'lean':.04,'spike':1.1,'hands':A(_h(.225,.110,.05)),'gaze':(0,.15)}),(132.29,{**TIPTOE,'hands':t0(.02),'tilt':.0}),(132.44,{**TIPTOE,'hands':t0(.02),'tilt':.03}),(132.64,{**TIPTOE,'hands':[(-.215,.265,.03),(.215,.095,.03)],'tilt':-.27},'hit'),(132.76,{**TIPTOE,'hands':[(-.215,.260,.03),(.215,.100,.03)],'tilt':-.25}),
          (132.98,{**TIPTOE,'hands':[(-.215,.085,.03),(.215,.275,.03)],'tilt':.36,'open':.85},'hit'),(133.16,{**TIPTOE,'hands':[(-.215,.090,.03),(.215,.270,.03)],'tilt':.33,'open':.8}),(133.33,{**TIPTOE,'hands':[(-.215,.275,.03),(.215,.085,.03)],'tilt':-.40,'open':.6},'hit'),(133.58,{**TIPTOE,'hands':[(-.215,.270,.03),(.215,.090,.03)],'tilt':-.44}),(133.76,{**FALL,'smile':.6,'tilt':-.15}),(133.94,{**SIT,'hands':A(_h(.150,.120,.04)),'spike':1.1}),(134.06,{**SIT,'squash':.82,'spike':1.0,'hands':A(_h(.140,.040,.06))}),(134.30,{**SIT,'gaze':(.7,-.3)}))
        # the feather came back on the same breath. it hangs beside him, goes along, and tips left, right, left. he looks up at it and does the same. then it floats on up and away
        r=keys(T,(131.95,.30),(132.28,.0),(132.40,.03),(132.60,-.46),(132.74,-.42),(132.95,.52),(133.14,.46),(133.30,-.50),(133.56,-.42),(133.95,.25),(134.30,.40));f=W.at(go_(T-.10))[0]+A([keys(T,(131.95,.84),(132.32,.49),(133.30,.49),(133.72,.51),(134.20,.74)),keys(T,(131.95,.29),(132.32,.365),(133.45,.370),(134.20,.86)),-.10])+A([-.09*r,.012*math.sin(T*5),0]);F=w.things.feather(f,R=rz(r)@rx(.50)@rot(1.30),size=.92,curl=.5,T=T);F[0][:,6:9]*=.62
        lk=ss(132.09,132.23,T)*(1-ss(133.12,133.26,T));d['lean']=d['lean']-.07*lk
        P=posed(alive(d,T,.5,SEED[s.name]),at+A([0,hop+fl+(.004 if fl>.004 else 0)+.012*bob(T)*ss(132.1,132.2,T)*(1-ss(132.9,133.0,T)),0]),YAW+.18+.20*lk,look=f,much=lk);k=ss(132.08,132.20,T)*(1-ss(132.86,133.0,T))
        if k>0:Q=walk(limp(T),at,0,stride=.09);P.feet=[A(mix(a,A([f[0]*.75,f[1]+.012,f[2]]),k)) for a,f in zip(P.feet,Q.feet)]
        show(w,T,P,friend=dict(x=fx[0],z=fx[2],yaw=YAW,floor=fl,wag=.12*math.sin(T*2.2)+.30*mv*math.sin(T*13)*(1-ss(133.1,133.2,T)),droop=[.45*mv*(1-.6*ss(133.1,133.25,T))+.3*fall(T,133.94,.2)]*3,look=P.at+A([0,.2,0])),things=[F],loose=[crumbs(T,131.95,W.at(.02)[0],34,.013,.75,.8,.12,.8)]+[crumbs(T,t,W.at(x)[0]+A([.12,0,.10]),5,.010,.35,.45,.16,.8,seed=int(t*10)) for t,x in((132.70,-.24),(132.78,-.12),(132.86,.08),(132.94,.28),(133.02,.42),(133.12,.50))],key=.28,gaps=[((.2,3.1),0.,.75)])
        e,t,f=s.take(T);j=.012*settle(T,131.95);up=.034*ss(132.02,132.40,T)*(1-ss(133.35,134.20,T));return cam(e+A([0,j,0]),t+A([0,j+up,0]),f,T)          # a little higher while the feather is there
class practise2(C8):
    """once more. and this time they do it together: down, down, and"""
    name,a,b='practise2',134.30,135.95
    def draw(s,T):
        w,c=s.w,s.c;air(w);t0=lambda x:A(_h(.225,.180+x,.030))
        fl=keys(T,(134.30,.022),(134.60,.012),(135.32,.035),(135.44,.035),(135.80,-.080),(135.95,.045,'hit'))
        d=keys(T,(134.30,{**SIT,'gaze':(.7,-.3)}),(134.62,{**CROUCH,'hands':A(_h(.150,.060,.06))}),(134.94,{**TIPTOE,'hands':[(-.215,.085,.03),(.215,.275,.03)],'tilt':.30},'hit'),(135.12,{**TIPTOE,'hands':[(-.215,.090,.03),(.215,.270,.03)],'tilt':.27}),(135.30,{**TIPTOE,'hands':[(-.215,.275,.03),(.215,.085,.03)],'tilt':-.30},'hit'),(135.42,{**TIPTOE,'hands':t0(.05),'tilt':-.05}),(135.80,{**CROUCH,'squash':.70,'hands':A(_h(.170,.035,-.05)),'spike':.6,'gaze':(0,.7),'lean':.05}),(135.95,{**UP,'hands':A(_h(.200,.230,.03)),'gaze':(0,.8)},'hit'))
        P=posed(alive(d,T,.5,SEED[s.name]),c+A([0,fl+.004,0]),YAW+.18*(1-ss(135.2,135.8,T)));ro=w.fr.inside.rocks;w.fr.inside.rocks=[];slip=.075*math.sin(2*math.pi*ss(134.62,135.02,T))
        show(w,T,P,friend=dict(x=MID[0]+slip,z=MID[1],yaw=YAW,floor=fl,wag=.12*math.sin(T*2.2)+.35*math.sin(T*13)*ss(134.62,134.72,T)*(1-ss(134.95,135.2,T)),droop=[.55*ss(135.40,135.80,T)*(1-ss(135.86,135.95,T))]*3,look=P.at+A([0,.2,0])),loose=[crumbs(T,t,c,6,.008,.35,.45,.2,.8,seed=int(t*10)) for t in (134.70,134.80,134.94,135.30)],key=.28,gaps=[((.2,3.1),0.,.75)]);w.fr.inside.rocks=ro
        e,t,f=s.take(T);return cam(e,t,f,T)
NIGHTBLUE=dict(fogc=(.028,.064,.175),sig=.070,g=.50)      # the haze over the opening: thin and blue, so that the deep turns blue black and the sunbeams show
SMALL=.18/1.65;G0=136.34;G1=136.66                          # the hole as he knows it, and when its edges run
wide=lambda T:SMALL+(1-SMALL)*ss(G0,G1,T)
class Fly(C8):
    K=(1.02,.44,.60);bare=None
    def where(s,T,base=.06):j=ss(135.95,136.16,T);return s.go(line(T,VOICE2)[0],s.K)+A([0,base*j+.049*(1-j),0])
    def body(s,T,d,yaw=None,look=None,tip=1.,much=.5,base=.06):
        p,ro,pi=line(T,VOICE2);at=s.where(T,base);d=dict(d);d['roll']=d['roll']+ro*tip;d['pitch']=d['pitch']+pi*tip;return posed(alive(d,T,much,SEED[s.name]),at,YAW if yaw is None else yaw,look)
    def deep(s):
        s.pit=s.w.abyss8=getattr(s.w,'abyss8',None) or Abyss(s.w.y,MID[0],MID[1],YAW)
    def setup(s):super().setup();s.deep()
    def flight(s,T):
        """his pose from the leap to the end of the feather's way, all in one: he jumps, is carried, looks down (it is deep!), looks up, slides, steps down, slides away"""
        D=lambda p,**k:{**DRIFT,'pitch':p,**k}
        return keys(T,(135.95,{**UP,'hands':A(_h(.200,.230,.03)),'gaze':(0,.8)}),(136.10,D(-.10,spike=1.35,hands=A(_h(.225,.235,.03)),gaze=(0,.4))),(136.36,D(-.15,spike=1.4,gaze=(0,.0))),(136.56,D(-.10,spike=1.35,gaze=(0,-.95),open=1.)),(136.84,D(-.20,spike=1.3,gaze=(0,-.95),open=1.)),(136.97,D(-.40,spike=1.35,gaze=(0,.25),open=1.)),(137.25,D(-.45,open=1.)),(137.65,D(-.42)),
          (138.2,D(-.40,open=.85)),(138.57,D(-.40,open=.95,hands=_h(.225,.170,.030))),(138.72,D(-.36,spike=1.45,open=1.,hands=_h(.190,.290,.030),feet=_h(.095,-.030,.030))),(139.02,D(-.45,open=.9,hands=_h(.228,.185,.030))),(139.65,D(-.42,open=.8)))
    def over(s,T,P,k=1.,fog=None,leaves=True,friend=None,**m):
        """him over the opening. a round patch of sun goes with him (a gap in the leaves far up), the rest of the opening lies in shade, the ground all round in full sun"""
        q0=s.w.q['sky'];g=(k-SMALL)/(1-SMALL);F=NIGHTBLUE if fog is None else fog
        if fog is None and g<1:F={a:(tuple(mix(q0[a],b,g)) if isinstance(b,tuple) else q0[a]*(1-g)+b*g) for a,b in F.items()}
        air(s.w,**{'void':(s.c+A([0,5.6,0]),9.2,.85*g),**F} if leaves else F);v,h=s.pit.pose(k);s.pit.sun=s.w.S.sun;v=(noring(v[0],s.pit,P.at+A([0,.13,0]),.27),v[1]) if leaves else v;v=(s.bare(v[0]),v[1]) if s.bare else v;at=mix((1.22,-.80),(.53,-1.05),g);z=1.+1.9*g
        q=dict(x=MID[0],z=MID[1],yaw=YAW,floor=0.,half=1.65*k,at=tuple(at),size=z,fall=mix(s.X*.75-s.Z*.35,s.Z,g),droop=[.20*g,.16*g,.18*g],look=P.at if P is not None else None,wag=.12*math.sin(T*2.1));q.update(friend or {});q['cut']=[h];far=[v]+list(m.pop('far',[]))
        if leaves:far.append(dapple(s.w,s.pit,[(P.at+A([0,.13,0]),.27)],k=k))
        show(s.w,T,P,friend=q,far=far,**{**dict(gaps=[s.sunny(T)] if leaves else [(MID,0.,1.2)],key=.6),**m})
    def sunny(s,T):return (MID,0.,1.1+2.5*ss(135.96,136.74,T),.2,2.0)          # while he rises the sun spreads over the whole clearing
    def dust(s,T,k=1.,eye=None):return motes(T,s.c,60,r=1.,high=1.,low=-1.5,s=.007,k=k,eye=eye)
class leap(Fly):
    """he jumps, arms wide. and the same breath takes him. and under him the edges of the hole run outward, as wide as the clearing: the biggest thing his friend ever does"""
    name,a,b='leap',135.95,136.65
    def draw(s,T):
        w,c=s.w,s.c;P=s.body(T,s.flight(T));b=ss(135.98,136.15,T);k=wide(T);g=(k-SMALL)/(1-SMALL);wag=.4*settle(T,135.95);cr=crumbs(T,135.95,c,26,.011,.8,1.3,.18,.9);M=motes(T,c,70,r=.16,high=1.1,k=b,s=.005);kf=.35+.5*ss(136.1,136.5,T);la=[(c-A([0,.12,0]),.10,A([.40,.27,.12])*b*(1-g),0.)];e,t,f=s.take(T)
        if T<G0:air(w);show(w,T,P,friend=dict(x=MID[0],z=MID[1],yaw=YAW,floor=keys(T,(135.95,.045),(136.10,-.45,'out')),look=P.at+A([0,.2,0]),wag=wag),loose=[M,cr],more=la,key=kf,gaps=[s.sunny(T)])
        else:s.over(T,P,k,friend=dict(wag=wag+.12*g*math.sin(T*2.1),floor=-.45,only=True),loose=[M,cr,s.dust(T,g,e)]+s.edge(T),more=la,key=kf)
        return cam(e,t,f,T)
    def edge(s,T):
        """bits of earth and needles that jump where the edge runs"""
        L=[]
        for j,t in enumerate((136.42,136.47,136.52,136.57)):
            h=1.65*wide(t)+.10
            for i,(x,z) in enumerate(((-1,-.5),(-1,.4),(1,-.5),(1,.4),(-.5,-1),(.5,-1),(0,-1))):L.append(crumbs(T,t,s.at(x*h,z*h,.01),5,.024,.5,1.5,.12*h+.06,.8,seed=i*7+j,ground=s.c[1]-3.))
        return L
class float1(Fly):
    """under him it is open, as wide as the clearing, and there is no bottom. on the bright edge stand the three blades and look in"""
    name,a,b='float1',136.65,137.65
    def draw(s,T):
        P=s.body(T,s.flight(T));e,t,f=s.take(T);s.over(T,P,wide(T),key=.85+.55*ss(136.65,137.2,T),loose=[s.dust(T,1.,e)]+leap.edge(s,T));return cam(e,t,f,T)
class float2(Fly):
    """he goes the feather's way, step for step"""
    name,a,b='float2',137.65,139.65
    def draw(s,T):
        P=s.body(T,s.flight(T));e,t,f=s.take(T);s.over(T,P,fog={**NIGHTBLUE,'sig':.070-.048*ss(137.75,138.45,T)},key=1.4,loose=[s.dust(T,1.,e)]);return cam(e,t,f,T)          # thinner haze where the lens stands in the sunbeam, so that the deep stays deep
class float3(Fly):
    """from below, inside the hole: a dark square edge round the bright sky, the three blades lean in, and he slides across the light like the feather"""
    name,a,b='float3',139.65,140.94;ex=.9
    def draw(s,T):
        d=keys(T,(139.65,{**FEATHER,'pitch':1.05,'hands':_h(.235,.190,.03),'gaze':(0,-.1),'open':1.}),(140.94,{**FEATHER,'pitch':1.0,'hands':_h(.235,.175,.03),'gaze':(0,-.1),'open':1.}));P=s.body(T,d);q=P.at-s.c;x=(q@s.X+.25)*.58;P.at=s.go((x,q[1]-1.45,q@s.Z));e=s.go((-.02,-2.35,.22));s.over(T,P,.62,leaves=False,fog=dict(fogc=(.10,.16,.28),sig=.03,g=.5),friend=dict(at=(.45,-1.03),size=3.,droop=[.5,.45,.5]),key=(mix(P.at,e,.62)+A([.10,0,.25]),130.),keyc=(1.25,1.02,.80),gaps=[((P.at[0],P.at[2]),P.at[1]-s.c[1],.3)],loose=[s.dust(T,1.,e)])
        return cam(e,s.go((-.02,.0,-.02)),80,T,lens=.002,focus=float(np.linalg.norm(P.at-e)))
# ---------------------------------------------------------------- the floor that comes to catch him
ISLE=(.47,.0);WIDE_=.50                                       # where he hangs in the end; half the width of the square floor
RISE=((141.12,-6.),(141.46,-4.4),(142.42,-3.6),(142.65,-3.0));RISE2=((142.58,-1.40),(142.70,-.98),(142.94,-.76),(143.30,-.53),(143.65,-.29),(143.95,.0))      # how high it stands: only ever nearer, a step on every note that climbs, and there at 143.95
BACK=.60                                                      # in grab2 the square lies this much nearer to us, so that it stays well below his feet in the picture (grab3 looks from another side: no one can tell)
def height(T):R=RISE if T<142.65 else RISE2;return keys(T,R[0],*[(a,b,'soft' if a==142.42 else 'out' if a==142.70 else 'hit') for a,b in R[1:]])
grown=lambda T:keys(T,(141.12,.0),(141.46,.38,'hit'),(142.36,.68))                        # how far the square has come together
def coming(s,T):
    """far below little cubes gather into a square, and climb: his friend's own floor, moss on top, earth at the sides. gives rows for loose, and its height now"""
    h=height(T);n=52 if T<142.65 else 26;u=2*s.pit.half/n;i,j=np.meshgrid(np.arange(n),np.arange(n),indexing='ij');i,j=i.ravel(),j.ravel();q=DICE[(i*41+j*1693+n*7)%4096];x=(i+.5)*u-s.pit.half;z=(j+.5)*u-s.pit.half;c0=[np.floor((v+s.pit.half)/u+.5)*u-s.pit.half for v in (ISLE[0],ISLE[1]+(BACK if T<142.65 else 0.))];r=np.maximum(np.abs(x-c0[0]),np.abs(z-c0[1]))
    k=np.where(r<WIDE_+.01,np.clip((grown(T)-r)/.16,0,1),np.clip((WIDE_+2.3*min(max((T-143.70)/.25,0),1)**1.5-r)/.5,0,1));k=k*k*(3-2*k);y=h+u*.10*(q[:,0]-.5)          # in the last moment it fills the whole opening
    col=np.where((q[:,2]<.62)[:,None],MOSSY*1.9,np.where((q[:,2]<.8)[:,None],NEEDLE*1.6,EARTH*1.9))*(.65+.8*q[:,1:2]);o=[];a=q[:,3]*6.283;out=.55+.5*q[:,4];X0=x+np.cos(a)*out;Z0=z+np.sin(a)*out;Y0=y-.8*q[:,5]-.2;t=k>.004
    for l in range(4 if n<40 else 3):
        g=t if l==0 else t&(k>.98)&(r<WIDE_+.01)
        if g.any():P=s.pit.c+s.pit.X*(X0+(x-X0)*k)[g,None]+s.pit.Z*(Z0+(z-Z0)*k)[g,None]+A([0,1.,0])*((Y0+(y-Y0)*k)[g]-(l+.5)*u)[:,None];C=col[g] if l==0 else EARTH*1.5*(.6+.9*q[g,1:2]);G_=grid(P,s.pit.X,A([0,1.,0]),s.pit.Z,u*(.25+.75*k[g]),C);G_[:,15:18]=C*.5;o.append(G_)
    return (np.concatenate(o) if o else None),h
class Grab(Fly):
    def mate(s,h,size=2.1,W=WIDE_,fall=None,back=0.,**k):
        """the three blades stand on its corner, as they always do"""
        q=s.go((ISLE[0],0,ISLE[1]+back));at=(.80,-.72);r=q+s.X*W*at[0]+s.Z*W*at[1];return dict(x=q[0],z=q[2],yaw=YAW,half=W,at=at,floor=0.,up=(0,1,0),extra=h+s.c[1]-s.w.y(r[0],r[2]),size=size,fall=s.X if fall is None else fall,**k)
    def lampon(s,h,k=1.):return [(s.go((.1,h+1.1,.45)),.20,A([3.4,2.6,1.5])*k,0.),(s.go((1.0,h+.75,.35)),.12,A([1.5,1.7,.7])*k,0.)]
class grab(Grab):
    """six claws remember, and grab the air. nothing there. he hangs on nothing at all, and it is all right"""
    name,a,b='grab',140.94,141.46
    def draw(s,T):
        w,c=s.w,s.c;G=A(_h(.115,.205,.135));r=.018*math.sin(T*46)*(140.94<T<141.33);d=keys(T,(140.90,{**DRIFT,'open':.8}),(141.00,{**DRIFT,'pitch':-.32,'hands':G,'spike':1.35,'gaze':(0,.1),'smile':.1},'out'),(141.31,{**DRIFT,'pitch':-.32,'hands':G,'spike':1.3,'smile':.1}),(141.40,{**DRIFT,'pitch':-.36,'hands':A(_h(.125,.170,.135)),'gaze':(0,-.7),'lean':.10,'smile':.3}),(141.46,{**DRIFT,'pitch':-.42,'hands':A(_h(.135,.155,.130)),'gaze':(0,-1.),'lean':.16,'smile':.3}));d['hands']=A(d['hands'])+A([[0,r,0],[0,-r,0]]);P=s.body(T,d);e=P.at+mix((-.08,.90,.80),(-.04,.93,.74),ss(140.94,141.46,T));s.over(T,P,claws=tick(T,SIX(140.94)),key=.4,loose=[motes(T,c,60,r=1.,high=1.,low=-1.5,s=.006,eye=e)])
        return cam(e,P.at+A([0,.132,.01]),43,T)
class grab2(Grab):
    """he looks down. far below little cubes gather into a square, three blades on it, and climb towards him"""
    name,a,b='grab2',141.46,142.65
    def draw(s,T):
        w,c=s.w,s.c;L,h=coming(s,T);f=_h(.085,-.005,.09);d=keys(T,(141.46,{**DRIFT,'pitch':-.50,'gaze':(0,-1.),'hands':A(_h(.215,.150,.05)),'feet':f}),(142.05,{**DRIFT,'pitch':-.50,'gaze':(.1,-1.),'spike':.95,'hands':A(_h(.215,.150,.05)),'feet':f}),(142.35,{**DRIFT,'pitch':-.62,'gaze':(0,.35),'hands':A(_h(.215,.170,.05)),'feet':f}),(142.65,{**DRIFT,'pitch':-.55,'gaze':(0,-.8),'hands':A(_h(.225,.190,.05)),'feet':f}));P=s.body(T,d,much=.8)
        s.over(T,P,friend=s.mate(h,size=3.2,W=float(np.clip(grown(T)-.08,.2,WIDE_)),fall=-s.Z,back=BACK,droop=[.42,.38,.42],look=P.at),key=.45,loose=[L,s.dust(T,1.,P.at+A([-.1,1.4,.5]))],more=s.lampon(h));u=ss(141.4,142.7,T)
        return cam(P.at+mix((-.10,1.46,.78),(-.14,1.58,.92),u),P.at+mix((-.08,-.36,.08),(-.08,-.40,.10),u),70,T)          # from so far above that there is always more than one of him between his feet and the floor: grab3 only goes on from there
class grab3(Grab):
    """it is coming to catch him, a step on every note. up go his arms"""
    name,a,b='grab3',142.65,143.95
    def bare(s,v):
        """two roots on the wall behind him began just at his two feet, like strings: they stay out here"""
        v=v.copy()
        for j in (41,46):a=s.pit.root[j];v[a:a+96,:3]=v[a,:3]-A([0,15.,0])
        return v
    def draw(s,T):
        w,c=s.w,s.c;L,h=coming(s,T);J=A(_h(.165,.275,.035));f=_h(.090,.0,.085);d=keys(T,(142.65,{**DRIFT,'pitch':-.10,'gaze':(0,-.9),'hands':A(_h(.215,.170,.05)),'feet':f}),(142.94,{**DRIFT,'pitch':-.10,'gaze':(0,-.8),'spike':1.15,'hands':A(_h(.200,.215,.05)),'feet':f}),(143.30,{**UP,'pitch':-.12,'hands':J,'feet':f,'gaze':(0,.1),'spike':1.3},'hit'),(143.48,{**UP,'pitch':-.10,'hands':J-A([0,.035,0]),'feet':f,'gaze':(0,.1),'tilt':.10}),(143.65,{**UP,'pitch':-.10,'hands':J,'feet':f,'tilt':-.10},'hit'),(143.95,{**UP,'pitch':-.05,'hands':J+A([0,.01,0]),'feet':_h(.085,.0,.105),'squash':1.06,'spike':1.4}));P=s.body(T,d,much=.8);P.at=P.at+A([0,.05*ss(142.7,143.3,T)-(P.at[1]+.05-c[1]-.004)*ss(143.66,143.97,T)**1.6,0])
        cr=[crumbs(T,t,s.go((ISLE[0],y,ISLE[1])),18,.03,1.1,1.0,WIDE_,.7,seed=k,ground=c[1]+y) for k,(t,y) in enumerate(RISE2[2:5])]
        s.over(T,P,friend=s.mate(h,look=P.at),key=.55,loose=[L,s.dust(T,1.,P.at+A([.4,.9,.9]))]+cr,more=s.lampon(min(h,-.6)));u=ss(142.65,143.95,T);q=s.go((ISLE[0],.13,ISLE[1]))
        return cam(q+mix((.16,.60,1.90),(.10,.50,1.55),u),q+mix((.03,-.20,0),(.03,-.02,0),u),mix(57,52,u),T)
ALL=[feather,practise,practise2,leap,float1,float2,float3,grab,grab2,grab3]
BLOW=[(131.95,.03,4),(135.95,.04,5),(142.65,.03,4)]
