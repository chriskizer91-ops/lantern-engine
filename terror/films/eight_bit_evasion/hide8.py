"""the giant stands up with him on her head, and he hugs her much too fast (107.95 - 112.46). first gold light above, blue mist below"""
from clearing import *
from kit8 import _h
import terror as TR
_paint0,_eb0=TR._paint,FX._EB[0].copy()
TALL=4.4                        # how big the mother is in these two pictures (she is 1.7 m to the tips of her ears)
# ---------------------------------------------------------------- small tools
def his_pupils(k):
    """his pupils k times as wide (1: as always)"""
    def make(j):
        old=_paint0(j)
        def paint(u):
            r=np.hypot(u[:,0],u[:,1]);th=np.arctan2(r,u[:,2]);t=np.interp(th,[0,.36*k,.80,3.2],[0,.36,.80,3.2]);q=np.sin(t)/np.maximum(r,1e-9);return old(np.stack([u[:,0]*q,u[:,1]*q,np.cos(t)],1))
        return paint
    TR._paint=make if k!=1 else _paint0
def her_pupils(k):
    """her pupils k times as wide: big when she is curious, small when she is startled"""
    e=FX._EB[0];p=_eb0[:,:3].astype(float);r=np.hypot(p[:,0],p[:,1]);th=np.arctan2(r,p[:,2]);t=np.interp(th,[0,.49*k,.91,3.2],[0,.49,.91,3.2]);q=np.sin(t)/np.maximum(r,1e-9);e[:,6:9]=FX._iris(np.stack([p[:,0]*q,p[:,1]*q,np.cos(t)],1)) if k!=1 else _eb0[:,6:9]
def crown(m,at,yaw,fore,d,**k):return m.crown(at,yaw,fore=fore,**{a:b for a,b in d.items() if a!='level'},**k)
def bits(X,ang,L,W,H,col):
    """needles and leaves as thin little boards. X places, ang three turns, L W H half as long, wide and thick as they are"""
    n=len(X);c,s=np.cos(ang),np.sin(ang);o=np.zeros((n,20),np.float32);x=np.stack([c[:,1]*c[:,2],s[:,2],-s[:,1]*c[:,2]],1);z=np.stack([s[:,1]*c[:,0],s[:,0],c[:,1]*c[:,0]],1);z-=x*(x*z).sum(1,keepdims=True);z/=np.linalg.norm(z,axis=1,keepdims=True)+1e-9;y=np.cross(z,x);o[:,:3]=X;o[:,3:6]=x*L[:,None];o[:,6:9]=y*H[:,None];o[:,9:12]=z*W[:,None];o[:,12:15]=col;o[:,18]=.7;return o[L>2e-4]
BROWN,STRAW,LEAF,RED=A([.20,.085,.030]),A([.42,.24,.085]),A([.15,.26,.035]),A([.42,.12,.025])
def leaves(X,ang,L,col,bend=.35):
    """small pointed leaves, a little curled. X places, ang three turns, L half as long as they are. gives (v,f) for things=[]"""
    k=L>3e-4;X,ang,L,col=X[k],ang[k],L[k],col[k];n=len(X)
    if not n:return np.zeros((0,12),np.float32),np.zeros((0,3),np.uint32)
    u=np.linspace(-1,1,7);h=.42*np.sqrt(np.clip(1-u*u,0,1))*(1-.25*u);P=np.concatenate([np.stack([u,bend*u*u,0*u],1),np.stack([u,bend*u*u+.10*(h>0),h],1),np.stack([u,bend*u*u+.10*(h>0),-h],1)]);R=np.stack([rot(*q) for q in ang])
    V=np.zeros((n,21,12),np.float32);V[:,:,:3]=np.einsum('nij,kj->nki',R,P)*L[:,None,None]+X[:,None];V[:,:,3:6]=(R@A([0,1.,0]))[:,None];V[:,:,6:9]=(col[:,None]*np.where(np.arange(21)<7,.7,1.)[None,:,None]);V[:,:,9]=.6
    i=np.arange(6);f=np.concatenate([np.stack([i,i+1,i+7],1),np.stack([i+1,i+8,i+7],1),np.stack([i+1,i,i+14],1),np.stack([i+1,i+14,i+15],1)]);return V.reshape(-1,12),(f[None]+(np.arange(n)*21)[:,None,None]).reshape(-1,3).astype(np.uint32)
def falling(T,t0,P0,seed=0,late=.8,speed=.85,size=1.,out=None):
    """needles that trickle out of her fur: they start at the places P0 one after the other from t0 on, sink, sway and turn. out: the middle they are shaken away from"""
    n=len(P0);r=np.random.default_rng(seed);q=r.random((n,9));t=T-t0-late*q[:,0]**1.3;u=np.maximum(t,0);v=speed*(.7+.6*q[:,1]);y=v*(u-.13*(1-np.exp(-u/.13)));X=P0-np.stack([0*y,y,0*y],1)
    if out is not None:o=(P0-out)*A([1,0,1]);X=X+o/np.linalg.norm(o,axis=1,keepdims=True)*((.10+.55*q[:,8]**2)*(1-np.exp(-5*u)))[:,None]
    X[:,0]+=.02*np.sin(7*u*(.6+q[:,3])+6*q[:,4])*np.minimum(u*3,1);X[:,2]+=.02*np.cos(6*u*(.6+q[:,3])+6*q[:,5])*np.minimum(u*3,1)
    return bits(X,6.28*q[:,4:7]+(q[:,6:9]-.5)*A([9,14,9])*u[:,None],.026*(.6+.7*q[:,7])*size*(t>0),.0018*size+0*u,.0015*size+0*u,np.where((q[:,8]<.35)[:,None],BROWN,STRAW))
def sinking(T,t0,P0,seed=0,late=.8,speed=.5,size=1.):
    """the same for leaves, slower and swinging from side to side"""
    n=len(P0);r=np.random.default_rng(seed);q=r.random((n,9));t=T-t0-late*q[:,0]**1.3;u=np.maximum(t,0);y=speed*(.7+.6*q[:,1])*(u-.13*(1-np.exp(-u/.13)));p=4.5*u*(.7+.6*q[:,2])+6.28*q[:,3];k=np.minimum(u*3,1);X=P0-np.stack([0*y,y-.02*np.abs(np.sin(p))*k,0*y],1);X[:,0]+=.06*np.sin(p)*k;X[:,2]+=.04*np.cos(p*.8)*k
    return leaves(X,np.stack([6.28*q[:,4]+1.5*u,.7*np.cos(p),.9*np.cos(p+.6)],1),.026*(.7+.7*q[:,7])*size*(t>0),np.where((q[:,8]<.5)[:,None],LEAF,RED))
class Morning(Clearing):
    """first light, and the mother as tall as she is in these two pictures"""
    light,ex='first',LIT8['first']*.88
    def draw(s,T):
        m=s.w.mum;m.size=TALL
        try:return s.play(T)
        finally:m.size=BIG;his_pupils(1);her_pupils(1)
    def mist(s,sig,fogh,col,sun=1.):q=s.w.q['sky'];s.w.mood('morning',**{**q,'sig':sig,'fogh':fogh,'fogc':col,'sunc':A(q['sunc'])*sun})
# ---------------------------------------------------------------- giant
GLOW=.26                        # how bright the mist shines behind him, so that he stands out dark
class giant(Morning):
    "the red hill is standing: a giant fox, chest deep in blue mist, and he sits on her head in the first sun"
    name,a,b='giant',107.95,109.65
    def setup(s):
        w=s.w;m=w.mum;m.size=TALL;s.at=on(w,.72,1.55);s.yaw=.10;s.ex=LIT8['first']*.99
        v,_=m.pose(s.at,s.yaw,**s.her(108.6));m.size=BIG;x=v[:,:3]-s.at;k=np.flatnonzero((v[:,4]>.35)&(x[:,1]>.75)&(x[:,1]<1.75)&(np.abs(x[:,0])<.55)&(x[:,2]>-.25)&((x[:,1]<1.02)|(np.abs(x[:,0])>.24)));r=np.random.default_rng(8);q=v[r.choice(k,330,False),:3].astype(float);s.src,s.src2=q[:300],q[300:];d=s.her(109.);m.size=TALL;s.sunny=crown(m,s.at,s.yaw,1.,d)[0]-A([0,.10,0]);m.size=BIG          # where the sun comes through: his seat and her brow
    def her(s,t):
        up=keys(t,(107.62,.70),(107.79,.84,'out'),(107.96,1.050,'hit'),(108.17,.980),(108.38,1.004),(108.55,1.));hp=keys(t,(107.66,.72),(107.82,.86,'out'),(108.00,1.035,'hit'),(108.22,.985),(108.45,1.))
        e=ss(108.50,108.64,t)*(1-ss(108.74,109.00,t));w=lambda d:math.sin(2*math.pi*4.2*(t-108.56)-d)*e*.75
        nod=keys(t,(107.80,.50),(107.97,.12,'hit'),(108.24,.32),(108.50,.26),(109.12,.28),(109.33,.17,'hit'),(109.65,.15));tilt=keys(t,(109.05,0.),(109.36,.07),(109.65,.09))
        op=keys(t,(108.06,.0),(108.24,.86),(108.36,.90),(108.43,.05),(108.52,.90),(109.12,.90),(109.20,.70),(109.31,1.04,'hit'));gy=keys(t,(107.9,0.),(109.14,-.10),(109.31,1.12,'hit'))
        return {**FX.STAND,'front':up,'hip':hp,'neck':A([0,-.06+.4*(1-up)]),'head':A([-.16+.02*w(.4),nod,tilt+.10*w(0)]),'twist':.10*w(1.),'roll':.05*w(1.3),'ruffle':.10+.45*e,'open':A([op,op]),'gaze':A([.12,gy]),'brow':keys(t,(108.4,.15),(109.12,.10),(109.33,.85,'hit')),'smile':keys(t,(108.1,.35),(108.4,.10),(109.2,.10),(109.5,.22)),
            'ears':A([1,1.])*keys(t,(107.6,-.05),(107.96,.16),(108.2,-.12),(109.1,-.08),(109.32,-.02)),'earturn':A([keys(t,(108.80,0.),(108.98,.45),(109.3,.40)),keys(t,(109.02,0.),(109.18,.45),(109.4,.40))]),'whiskers':1.,'plump':.45}
    def him(s,T):
        O=P_(squash=.99,hands=[(-.205,.165,.035),(.205,.165,.035)],feet=_h(.075,.0,.060),spike=1.05,lean=.02,smile=1.)
        up={**O,'squash':1.10,'hands':A([(-.200,.245,.020),(.205,.235,.020)]),'lift':.012};lo={**O,'squash':.84,'hands':A([(-.200,.075,.050),(.200,.075,.050)])}
        d=keys(T,(107.80,lo),(107.98,up,'hit'),(108.20,{**O,'squash':.92,'gaze':A([.2,-.1])}),(108.42,{**O,'gaze':A([-.75,.05])}),(108.60,{**O,'gaze':A([-.7,.05])}),(108.86,{**O,'gaze':A([.70,.10]),'hands':A([(-.200,.185,.035),(.200,.150,.035)])}),(109.08,{**O,'gaze':A([.6,.0])}),(109.34,{**O,'gaze':A([.0,-.85]),'lean':.16,'hands':A([(-.170,.125,.075),(.170,.125,.075)])}),(109.65,{**O,'gaze':A([.1,-1.]),'lean':.30,'hands':A([(-.150,.085,.105),(.150,.085,.105)])}))
        d['tilt']=d['tilt']+settle(T,107.98,.20,2.6,.30)+settle(T,108.67,.13,4.2,.20);h=A(d['hands']).copy();h[:,1]+=A([1,-1])*(settle(T,107.98,.060,2.6,.32)+settle(T,108.67,.045,4.2,.22));d['hands']=h;return alive(d,T,.8,1.7)
    def play(s,T):
        w=s.w;m=w.mum;fn=s.her;d=FX.living(FX.lag(fn,T),T,.6,seed=2,blink=False);P=FX.ride(posed(s.him(T),A([0,0,0]),0.),crown(m,s.at,s.yaw,1.,d,deep=0.));P.at=P.at+P.R@A([0,.035,.02])
        return s.finish(T,P,d)
    def finish(s,T,P,d):
        w=s.w;m=w.mum;c=w.cub8;sit={**FX.SIT,'ears':A([1,1.])*keys(T,(107.95,.30),(108.4,.0),(109.2,-.08)),'smile':0.,'tail':.3}
        ca=on(w,1.24,2.52);cub=c.pose(ca,-1.80,look=P.at,**FX.living(sit,T,1.,seed=4,blink=False))
        s.mist(.25,1.0,(.23,.265,.47),1.7);g=s.sunny;r=keys(T,(107.90,.30),(108.10,.50,'out'),(109.65,.53))
        s.show(T,P,far=[m.pose(s.at,s.yaw,**d),s.sway.mesh(T,wind=.25)],things=[cub,sinking(T,108.62,s.src2,5,size=1.5)],loose=[falling(T,108.60,s.src,3,late=.6,size=1.6,out=s.at+A([0,0,.15]))],key=.22,keyc=(1.1,1.,.95),more=[(P.at+A([.1,.25,-1.5]),.4,A([1.,.84,.70])*GLOW,1.),(ca+A([-.30,.42,.50]),.10,A([.85,.92,1.1])*.14,0.)],gaps=[((g[0],g[2]),g[1]-w.y(g[0],g[2]),r,.25)])
        u=(T-s.a)/(s.b-s.a);return cam(on(w,.60,4.95,.17+.07*u),A([.72,w.y(SX,SZ)+.865+.03*u,1.5]),61.5,T,hand=.25,lens=.0016)
# ---------------------------------------------------------------- love
def onhead(o,P,q):
    """he belongs to her head: P was posed at the origin, q is his place seen from the middle of her head (x to her left, y up, z to her nose, in the cub's metres)"""
    F=o.Y@o.Rh;P.at=o.out(o.hw(A(q,float)))+F@P.at;P.R=F@P.R;return P
def whirl(T,t0,P0,go,seed=0,fast=3.4,sink=.6,size=1.,leaf=False):
    """what she tears along with her: starts at P0, flies after her (go: which way she went), is slowed down by the air, turns in a ring and sinks"""
    n=len(P0);r=np.random.default_rng(seed);q=r.random((n,10));u=np.maximum(T-t0-.13*q[:,0],0);e=(1-np.exp(-4.2*u))/4.2;v=go*(fast*(.15+q[:,1]))[:,None]+r.normal(size=(n,3))*A([.9,.7,.9])+A([0,1.1,0])*q[:,2:3];X=P0+v*e[:,None];X[:,1]-=sink*(.6+.8*q[:,3])*(u-e)
    p=(5+5*q[:,4])*u+6.28*q[:,5];k=np.minimum(u*4,1)*(.05+.10*q[:,6]);X[:,0]+=k*(np.sin(p)-np.sin(6.28*q[:,5]));X[:,2]+=k*(np.cos(p)-np.cos(6.28*q[:,5]));X[:,1]+=.4*k*np.sin(p*.7)
    a=6.28*q[:,4:7]+(q[:,7:10]-.5)*A([10,16,10])*(e*3+u*.35)[:,None];on_=(u>0)
    if leaf:return leaves(X,a,.027*(.7+.7*q[:,7])*size*on_,np.where((q[:,8]<.45)[:,None],LEAF,RED))
    return bits(X,a,.024*(.6+.7*q[:,7])*size*on_,.0017*size+0*u,.0014*size+0*u,np.where((q[:,8]<.35)[:,None],BROWN,STRAW))
AWAY=111.755                     # from here on her head is out of his arms
class love(Morning):
    "he looks into the giant's eye, hugs her with everything he has, she jumps with fright and he hugs nothing"
    name,a,b='love',109.65,112.46
    def setup(s):
        w=s.w;m=w.mum;m.size=TALL;s.at=on(w,.72,1.55);s.yaw=-.24;az=.40;s.sway=Sway(w,(-.1,.9),2.2);s.d=A([math.sin(az),0,math.cos(az)]);s.right=A([math.cos(az),0,-math.sin(az)]);s.go=s.right*.86-s.d*.50;s.lens=None
        k=s.her(110.2);a,y=k.pop('at'),k.pop('yaw');o=m._rig(a,y,**k);s.c0=o.out(o.hw(A([0,.030,.065])));s.lens=s.c0+s.d*1.75-A([0,.20,0]);v,_=m.pose(a,y,**k);m.size=BIG
        x=v[:,:3]-s.c0;j=np.flatnonzero((x@s.d<.35)&(x@s.d>-.8)&(x[:,1]>-.75));r=np.random.default_rng(4);q=v[r.choice(j,260,False),:3].astype(float);s.src,s.src2=q[:190],q[190:]
        r=np.random.default_rng(6);n=26;s.top=s.c0+s.right*r.uniform(-.75,.75,n)[:,None]-s.d*r.uniform(-.45,.8,n)[:,None]+A([0,1,0])*r.uniform(.40,.62,n)[:,None]
    def leap(s,t):          # one start, back and to the side, out of the picture
        u=max(t-111.74,0.);return 2.1*min(u/.22,1.)**1.6
    def her(s,t):
        fr=keys(t,(111.24,0.),(111.31,1.,'hit'));dn=keys(t,(111.50,0.),(111.73,1.),(111.80,0.));up=ss(111.74,111.84,t);x=s.leap(t);hug=fall(t,110.95,.16);tr=fr*math.sin(2*math.pi*11*t)
        op=keys(t,(109.65,1.02),(109.73,1.02),(109.80,.0),(109.90,1.07),(110.90,1.07),(111.01,.55,'hit'),(111.10,.80),(111.22,.72),(111.31,1.08,'hit'))
        k=dict(at=s.at+s.go*x+A([0,.34*math.sin(math.pi*min(x/3.,1.)),0]),yaw=s.yaw+.30*ss(111.76,111.98,t),**{**FX.STAND,'plump':.40,'front':1-.05*hug-.17*dn+.05*fr,'hip':1-.24*dn,'pitch':-.20*up,'stretch':1+.10*up,'free':A([1,1,1,1.])*up,'paws':A([(-.01,.03,.05),(.01,.03,.05),(0,.02,.03),(0,.02,.03)])*up,
            'neck':A([.02*fr,.05-.17*fr+.17*dn-.10*up]),
            'head':A([keys(t,(110.0,.04),(110.4,.10),(110.95,.06),(111.05,.10),(111.24,.12),(111.32,.26,'hit'))+.012*tr,.14+keys(t,(109.65,.02),(109.95,-.05),(110.8,-.03),(110.90,-.06),(110.97,.10,'hit'),(111.2,.03),(111.33,-.08,'hit')),keys(t,(109.95,0.),(110.35,.11),(110.86,.10),(110.97,-.05,'hit'),(111.2,0.))]),
            'open':A([op,op]),'gaze':A([keys(t,(109.65,.0),(109.82,.05),(109.94,.25,'hit'),(110.90,.22),(111.02,-.30,'hit'),(111.24,-.35),(111.31,.05,'hit')),keys(t,(109.65,.55),(109.82,.60),(109.94,1.02,'hit'),(110.90,1.),(111.02,.35,'hit'),(111.31,.20,'hit'))]),
            'brow':keys(t,(109.9,.3),(110.3,.75),(110.96,.5),(111.31,1.,'hit')),'smile':keys(t,(109.8,.06),(110.4,.16),(110.95,.10),(111.22,.12),(111.30,0.)),'ears':A([1,1.])*keys(t,(109.65,0.),(110.2,-.12),(110.94,-.10),(111.02,.18,'hit'),(111.22,.12),(111.33,1.,'hit')),'earturn':A([1,1.])*keys(t,(109.8,.0),(110.2,.25),(110.95,.2),(111.3,0.)),'ruffle':.05+.95*fr,'tail':-.7,'whiskers':1.})
        if s.lens is not None:k['seen']=s.lens
        return k
    def him(s,T):
        B=P_(squash=.98,hands=[(-.115,.080,.105),(.115,.080,.105)],feet=_h(.080,0,.020),smile=.9,spike=.9,open=1.);Q=lambda q,**k:{**B,'q':A(q,float),**{a:A(v,float) if np.ndim(v) else v for a,v in k.items()}}
        top=Q((.012,.070,.044),yaw=.45,pitch=.22,gaze=(.0,-.5));bow=Q((.015,.049,.068),yaw=.84,pitch=.80,roll=.10,gaze=(.12,-.24),hands=[(-.120,.095,.085),(.120,.095,.085)]);near_=Q((.016,.046,.072),yaw=.86,pitch=.88,roll=.18,gaze=(.12,-.16),hands=[(-.125,.110,.070),(.125,.110,.070)])
        wide_=Q((.013,.058,.061),yaw=.84,pitch=.46,squash=1.05,hands=[(-.205,.205,.055),(.205,.205,.055)],spike=1.1,smile=1.,gaze=(.10,-.50));back_=Q((.010,.064,.052),yaw=.80,pitch=.16,squash=.90,hands=[(-.225,.225,.000),(.225,.225,.000)],spike=1.2,gaze=(.1,-.55))
        HUG=Q((-.006,.002,.096),yaw=.92,pitch=-.08,roll=.40,squash=.95,hands=[(-.030,.030,.140),(.178,.175,.025)],feet=_h(.062,-.005,.030),spike=1.,open=.60,smile=1.,gaze=(.15,.45));tight={**HUG,'squash':.89,'roll':.52,'q':A([-.008,.000,.092]),'open':.47,'gaze':A([.18,.78])}
        return keys(T,(109.60,top),(109.95,bow,'out'),(110.35,near_),(110.70,wide_),(110.84,back_),(110.955,HUG,'hit'),(111.10,tight,'out'),(111.35,{**tight,'roll':.44,'squash':.92}),(111.70,{**tight,'roll':.53}))
    def play(s,T):
        w=s.w;m=w.mum;fn=s.her;his_pupils(keys(T,(109.95,1.),(110.70,1.6),(111.80,1.6),(111.95,.75)));her_pupils(keys(T,(109.95,1.),(110.7,1.2),(111.22,1.15),(111.31,.62,'hit')));far=[]
        if s.leap(T)<2.05:d=FX.living(FX.lag(fn,T),T,.4 if T<111.25 else 0.,seed=5,blink=False);at,yaw=d.pop('at'),d.pop('yaw');far=[m.pose(at,yaw,**d)]
        k=fn(min(T,AWAY));a,y=k.pop('at'),k.pop('yaw');o=m._rig(a,y,**k);h=alive(s.him(T),T,.5,1.6);q=h['q']
        if T>AWAY:e=ss(111.87,111.96,T);h['open']=mix(h['open'],1.,e);h['smile']=mix(1.,-.8,e);h['spike']=1.+.35*e;h['roll']=h['roll']*(1-.45*e);h['gaze']=mix(h['gaze'],(.55,-.60),e);u=ss(111.98,112.10,T);h['hands']=mix(mix(h['hands'],_h(.052,.072,.150),ss(AWAY+.03,111.86,T)),_h(.17,.26,.04),u);h['squash']=h['squash']-.05*fall(T,111.87,.06);h['feet']=mix(h['feet'],_h(.095,-.02,.06),e)          # arms round nothing. then he finds out, then he drops
        P=onhead(o,posed(h,A([0,0,0]),h['yaw']),q);f=max(T-111.985,0.);P.at=P.at+s.go*.07*ss(AWAY,111.88,T)-A([0,11.*f*f,0])
        s.mist(.10,.5,(.25,.275,.47));c=s.c0;R=[runs([(t0+i*.17,*q) for i,q in enumerate(W)],radius=.24,strength=1.1,after=.12) for t0,W in((111.80,((.2,1.7),(-.88,1.58),(-1.25,1.13),(-1.56,.66),(-1.74,.3))),(111.90,((-.2,1.9),(-1.20,1.69),(-1.81,1.07),(-2.0,.7))),(111.78,((.62,1.6),(.94,1.17),(1.12,.80),(.99,.44),(1.06,-.12))),(111.86,((.42,1.67),(.75,1.28),(1.13,1.05),(1.22,.45),(1.14,-.4))))]
        s.show(T,P if T<112.33 else None,far=[*far,s.sway.mesh(T,wind=.25,shakes=R)],things=[whirl(T,111.76,s.src2,s.go,3,leaf=True),sinking(T,111.80,s.top,7,late=.25,speed=1.0,size=1.1)],loose=[whirl(T,111.76,s.src,s.go,2)],gaps=[((c[0],c[2]),c[1]-w.y(c[0],c[2])+.1,.62,.25)],key=.20,keyc=(1.1,1.,.95))
        z=keys(T,(109.9,1.),(111.2,.86),(111.75,.84));t=keys(T,(110.10,.075),(110.72,.085),(111.00,.0,'hit'),(112.00,0.),(112.42,-.33));return cam(c+(s.lens-c)*z,c+A([0,t,0]),48,T,hand=.15,lens=.0024,focus=1.55*z)
ALL=[giant,love]
BLOW=[(107.95,.02,3),(110.95,.015,2),(111.78,.012,3)]
