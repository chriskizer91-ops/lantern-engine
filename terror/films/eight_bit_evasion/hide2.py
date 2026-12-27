"""You Can't See Me, second part: up the brown hill with open arms, and a hug full of air. shots run (6.67) and miss (7.99)."""
from clearing import *
from kit8 import _h
import terror as TR
from scipy.interpolate import PchipInterpolator
N=RUNUP                                          # eight knocks: seven steps and the leap
LEG=(0,1,0,1,1,0,1)                              # which foot comes down on which knock. after the fourth one a step is missing: he hops on the same leg
GO=(.155,.232,.310,.425,.590,.705,.795,.835)       # how far up the way his body is at each knock (metres)
WAY=[(.55,1.03),(.27,.92),(-.03,.73),(-.27,.52)]  # up the right side of the ant hill, over the top
def even(w):
    """how high the needles of the ant hill really lie (w.y goes under them, up to 5 cm, and has false pits). felt out once from above"""
    if getattr(w,'even2',None) is None:
        from scipy.ndimage import median_filter,gaussian_filter,map_coordinates
        for k in range(4):w.thing(k)
        w.loose(None);w.commit();q=np.arange(-1.4,1.41,.035);n=len(q);X,Z=(v.ravel() for v in np.meshgrid(q,q,indexing='ij'));J=(np.random.default_rng(1).random((12,2))-.5)*.05;H=[]
        for a,b in J:o=w.probe(np.c_[X+a,[w.y(x,z)+.30 for x,z in zip(X,Z)],Z+b],(0,-1,0));H.append(np.where(o[:,6]>=0,o[:,1],np.nan))
        H=np.nanpercentile(A(H),60,axis=0).reshape(n,n);H=gaussian_filter(median_filter(H,5,mode='nearest'),.9,mode='nearest');w.even2=lambda x,z:float(map_coordinates(H,[[(x+1.4)/.035],[(z+1.4)/.035]],order=1,mode='nearest')[0])
    return w.even2
def needles(T,t0,at,back,n=16,seed=0,up=1.25,far=.60,life=.62,size=.042):
    """thin needles kicked up by a step: thrown back and up, turning, gone after half a second. rows for loose=[...]"""
    t=T-t0
    if t<0 or t>life:return None
    r=np.random.default_rng(seed*131+7);q=r.random((n,9));v=A(back,float)*far*(.35+.9*q[:,:1])+np.stack([(q[:,1]-.5)*.55,up*(.55+.75*q[:,2]),(q[:,3]-.5)*.55],1);x=A(at,float)+np.stack([(q[:,4]-.5)*.07,.006+0*q[:,0],(q[:,5]-.5)*.07],1)+v*t;x[:,1]-=4.9*t*t
    return sticks(x,q[:,6]*6.28+(q[:,7]-.5)*22*t,(q[:,8]-.5)*2.6+(q[:,1]-.5)*16*t,size*(.55+.8*q[:,3])*(1-ss_(life*.72,life,t)),q[:,2])
def sticks(x,a,b,L,q,dark=1.,flat=0.):
    """rows of thin brown needles at x: a, b two angles, L how long"""
    d=np.stack([np.cos(a)*np.cos(b),np.sin(b),np.sin(a)*np.cos(b)],1);u=np.cross(d,[.31,.88,.36]);u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9;v=np.cross(d,u);o=np.zeros((len(x),20),np.float32);h=(L*.5)[:,None];th=np.minimum(h*.07,.0009);o[:,:3]=x;o[:,3:6]=d*h;o[:,6:9]=u*(th if np.ndim(flat)==0 else np.where(A(flat)[:,None],h*.28,th*1.5));o[:,9:12]=v*th;q=q[:,None];o[:,12:15]=(A([.17,.115,.060])*(1-q)+A([.50,.40,.23])*q)*dark;o[:,18]=.55;return o[L>1e-4]
def reach_to(P,k,at):
    """puts foot k on a place in the world"""
    P.feet[k]=(A(at,float)-P.at)@P.R/P.size**2
def dull(w,k=1.,straw=(.40,.68,1.25),chips=(.45,.64,.95),earth=(.36,.66,.92)):
    """the ant hill as it is in the shade: dark earth and grey dry straw, nothing orange, so that nobody takes it for the red fur. the painter gets other colours for dry needles and bare wood for one picture, and his own back as soon as it is drawn"""
    def paints(c):
        M=(Mat*len(STUFF))()
        for m,q in zip(M,STUFF):
            for k,v in q.items():getattr(m,k).__setitem__(slice(None),list(v)) if k in('col','em') else setattr(m,k,v)
        for i,k in c.items():M[i].col[:]=[a*b for a,b in zip(STUFF[i]['col'],k)]
        D.wood_mats(w.w,len(STUFF),M)
    def once(*a,**k):
        w.__dict__.pop('shot',None)
        try:return w.shot(*a,**k)
        finally:paints({})
    paints({m:[a*k for a in c] for m,c in((NEE,straw),(WOD,chips),(BRK,earth))});w.shot=once
def thatch(w,y,at,wide,n=9000,seed=7):
    """more dry needles for the ant hill, laid flat on its slope round the place at: brown, grey and pale straw, all without any red in them. rows for loose=[...]"""
    if getattr(w,'thatch2',None) is None:w.thatch2={}
    if (n,seed,*at,wide) not in w.thatch2:
        r=np.random.default_rng(seed);q=r.random((n,8));a=q[:,0]*6.283;d=wide*q[:,1]**.6;x,z=at[0]+np.cos(a)*d,at[1]+np.sin(a)*d;e=.03;Y=lambda X,Z:A([y(i,j) for i,j in zip(X,Z)]);h=Y(x,z);N=np.stack([Y(x-e,z)-Y(x+e,z),0*x+2*e,Y(x,z-e)-Y(x,z+e)],1);N/=np.linalg.norm(N,axis=1,keepdims=True)
        t=np.stack([np.cos(q[:,2]*6.283),0*x,np.sin(q[:,2]*6.283)],1)+N*(q[:,3:4]-.35)*.35;t-=N*((t*N).sum(1,keepdims=True)-(q[:,3:4]-.4)*.35);t/=np.linalg.norm(t,axis=1,keepdims=True);u=np.cross(N,t);u/=np.linalg.norm(u,axis=1,keepdims=True);v=np.cross(t,u);L=.018+.030*q[:,4];o=np.zeros((n,20),np.float32)
        o[:,:3]=np.stack([x,h,z],1)+N*(.001+.006*q[:,5:6]);o[:,3:6]=t*(L*.5)[:,None];o[:,6:9]=u*.0011;o[:,9:12]=v*.0007;k=q[:,6:7];o[:,12:15]=np.where(k<.55,A([[.050,.034,.022]]),np.where(k<.85,A([[.105,.078,.050]]),A([[.200,.168,.110]])))*(.6+.8*q[:,7:8]);o[:,18]=.75;w.thatch2[(n,seed,*at,wide)]=o
    return w.thatch2[(n,seed,*at,wide)]
def furry(w,T,move,near_=None,dim=(1.,1.,1.),**k):
    """the sunny red hill (the sleeping fox), carried to where this camera can see it. near_: a function of places, True where every hair comes three times, because so close her fur is too thin. dim: how much of her red, green and blue is left (these two cameras look straight at her sunny side)"""
    v,f=hill(w,T,**{'tail':-1.2,'tailside':1.,'tailbend':2.6,'plump':1.5,**k});v=v.copy();v[:,:3]+=A(move,np.float32);v[:,6:9]*=A(dim,np.float32)
    if near_:
        m=near_(v[:,:3]);i=np.flatnonzero(m);n=np.zeros(len(v),np.int64);n[i]=np.arange(len(i));g=n[f[m[f].all(1)]];o=len(v);u=v[i];V,F_=[v],[f]
        for z in((.0065,.0045,-.003),(-.0070,.0020,.004)):x=u.copy();x[:,:3]+=A(z,np.float32);V.append(x);F_.append((g+o).astype(f.dtype));o+=len(u)
        v,f=np.concatenate(V),np.concatenate(F_)
    return v,f
def nest(w,y,at,R=.108,up=.030,n=2200,seed=3):
    """the hollow on top of the ant hill where the bird stands: a ring of woven straw round the place at, up metres high, open in the middle. gives (rows for loose=[...], a dark lining for things=[...], so that nothing shows through the straw)"""
    if getattr(w,'nest2',None) is None:w.nest2={}
    k_=(*np.round(at,4),R,up,n,seed)
    if k_ not in w.nest2:
        r=np.random.default_rng(seed);rim=lambda a:at[1]+up*(1+.11*np.sin(3*a+1)+.09*np.sin(7*a+.4));low=lambda a,d:A([y(at[0]+math.sin(i)*j,at[2]+math.cos(i)*j) for i,j in zip(a,d)])-.012
        q=r.random((n,8));a=q[:,0]*6.2832;h=q[:,1];d=R*(.90+.15*h)+(q[:,2]-.5)*.022;stray=q[:,3]>.93;h=np.where(stray,1.,h);lo=low(a,d);O=np.stack([np.sin(a),0*a,np.cos(a)],1);T_=np.stack([np.cos(a),0*a,-np.sin(a)],1)*np.where(q[:,4:5]<.5,1,-1);e=np.where(stray,.25+.75*q[:,5],(q[:,5]-.5)*.55);t=T_*np.cos(e)[:,None]+A([0,1.,0])*np.sin(e)[:,None]+O*((q[:,6]-.4)*np.where(stray,.9,.22))[:,None];t/=np.linalg.norm(t,axis=1,keepdims=True)
        x=A([at[0],0,at[2]])+O*d[:,None];x[:,1]=lo+(rim(a)-lo)*h;u=np.cross(t,O);u/=np.linalg.norm(u,axis=1,keepdims=True);v=np.cross(t,u);L=np.where(stray,.045+.035*q[:,7],.045+.055*q[:,7]);o=np.zeros((n,20),np.float32);c=r.random((n,1));o[:,:3]=x;o[:,3:6]=t*(L*.5)[:,None];o[:,6:9]=u*(.0009+.0007*c);o[:,9:12]=v*.0008;o[:,12:15]=(A([[.110,.066,.034]])*(1-c)+A([[.36,.245,.120]])*c)*(.40+.60*h[:,None]);o[:,18]=.7
        m=48;a=np.linspace(0,6.2832,m+1);V=[]
        for j in range(4):d=np.full(m+1,R*(.90+.05*j)-.004);l=low(a,d);O=np.stack([np.sin(a),0*a,np.cos(a)],1);X=A([at[0],0,at[2]])+O*d[:,None];X[:,1]=l+(rim(a)-.006-l)*j/3;q=np.zeros((m+1,12),np.float32);q[:,:3]=X;q[:,3:6]=O;q[:,6:9]=[.050,.034,.020];q[:,9]=.95;V.append(q)
        i=(np.arange(3)[:,None]*(m+1)+np.arange(m)).ravel();w.nest2[k_]=(o,(np.concatenate(V),np.concatenate([np.stack([i,i+1,i+m+1],1),np.stack([i+1,i+m+2,i+m+1],1)]).astype(np.uint32)))
    return w.nest2[k_]
REDDIM=(.85,.92,1.4);HILLDIM=(.52,.47,.52)                              # the red hill in the sun, down to the rust it has in `breath`
class run(Clearing):
    "he stamps up the brown hill to hug the bird, arms wide open, far too fast"
    name,a,b='run',6.67,7.99
    ROUND=.35                                     # the camera stands a little behind him, so that his feet are seen on the slope
    KEY=30.;RIM=26.;SEED=.5                               # SEED: chosen so that he does not blink in this shot
    SUN=[((.86,1.42),.30,.50),((.30,-1.30),.40,.70),((1.5,-1.6),.5,.9)]                    # the sun lies on the red fur only; the brown hill is all in the shade
    FUR=(.47,-.235,.12)
    TURN=1.34                                     # how much he turns his face from the way he runs toward us
    def setup(s):
        w=s.w;s.y=even(w);s.way=Path(w,WAY);s.way.y=s.y;s.go=PchipInterpolator((6.45,)+N+(8.15,),(-.05,)+GO+(.86,));s.ty=s.way.at(.45)[1];s.bird=A([-.52,s.y(-.52,.34)+.004,.34])
        # up and down: lowest just after each knock, highest between two; the hop goes three times as high. sway_: his shoulders turn against his legs
        k=[(6.61,.030,0)]
        for t,u in zip(N[:7],N[1:]):k+=[(t+.030,0.,1.),((t+u)/2+.030,.105 if u-t>.25 else .034,-.25 if u-t>.25 else 0.)]
        k=A(k[:-3]+[(7.765,.026,.1),(7.85,0.,1.),(7.90,0.,.6)])          # the last step is the shortest
        s.bounce=PchipInterpolator(k[:,0],k[:,1]);s.stamp=PchipInterpolator(k[:,0],k[:,2]);s.sway_=PchipInterpolator((6.5,)+N[:4]+(7.33,)+N[4:]+(8.2,),(-1,1,-1,1,-1,.2,-1,1,-1,0,0))
        # where each foot stands on its knock: a little in front of him, left foot left, right foot right of the way
        ax=lambda a:A([math.cos(a),0,-math.sin(a)]);s.plant=[]
        for k,(t,i) in enumerate(zip(N,LEG)):p,y=s.way.at(float(s.go(t))+.052);p=p+ax(y+.4)*(-.052 if i==0 else .052);s.plant.append((t,i,A([p[0],s.y(p[0],p[2])+.004,p[2]])))
        s.wind=Sway(w,(.55,1.15),1.0,clear=[(.42,1.25,.42)]);p,y=s.way.at(float(s.go(N[0]))+.048);p=p+ax(y+.4)*.066;s.plant.insert(0,(6.62,1,A([p[0],s.y(p[0],p[2])+.004,p[2]])));p,y=s.way.at(float(s.go(7.88))+.05);p=p+ax(y+.4)*-.055;s.plant.append((7.88,0,A([p[0],s.y(p[0],p[2])+.004,p[2]])))
    def foot(s,T,i):
        """where foot i is in the world: it stands still, lets go, swings high, and stands exactly on its next knock"""
        L=[q for q in s.plant if q[1]==i];a=[q for q in L if q[0]<=T];b=[q for q in L if q[0]>T]
        if not a:return b[0][2]+A([.06,.05,.02])
        if not b:return a[-1][2]
        t0,_,p=a[-1];t1,_,q=b[0];off=min(t0+.115,t0+(t1-t0)*.45);u=min(max((T-off)/(t1-off),0.),1.);x=mix(p,q,ss(0,1,u));x[1]+=(.055+.05*(t1-t0>.3))*math.sin(math.pi*u**.85);return x
    def him(s,T):
        at,_=s.way.at(float(s.go(T)));b,hit,sw=float(s.bounce(T)),float(s.stamp(T)),float(s.sway_(T))
        wide=[(-.185,.205+.035*sw,.110+.020*sw),(.205,.220-.035*sw,-.030-.020*sw)]          # the far arm reaches for the bird, the near one flies behind
        d=P_(hands=wide,smile=1.,spike=1.05+.30*hit,squash=1.04-.17*hit,gaze=(-.42,.10),lean=.08+.06*hit,tilt=.13+.05*sw)
        up=P_(hands=[(-.150,.275,.080),(.190,.265,-.020)],smile=1.,spike=1.2,squash=1.08,gaze=(-.42,.05),lean=.0,tilt=-.06)          # the hop: thrown off balance for a moment, arms rowing
        d=keys(T,(7.20,d),(7.36,up),(7.50,d)) if 7.2<T<7.5 else d
        if T>7.79:
            C={**CROUCH,'squash':.80,'lift':-.020,'hands':A([(-.165,.035,-.070),(.165,.035,-.070)]),'smile':1.,'spike':.75,'gaze':A([-.45,.35]),'lean':.20,'tilt':.02};J={**UP,'squash':1.13,'hands':A([(-.188,.215,.085),(.212,.230,-.020)]),'smile':1.,'spike':1.1,'gaze':A([-.45,.2]),'lean':-.04,'tilt':.12}
            d=keys(T,(7.79,d),(7.905,C),(7.960,J,'hit'))
        lift=b*(1-ss(7.80,7.86,T));P=posed(alive(d,T,.3,s.SEED),at+A([0,lift,0]),s.ty+s.TURN+.07*sw*(1-ss(7.8,7.9,T)))
        for k in(0,1):
            f=s.foot(T,k);hip=P.out(P.body([(-1)**(k+1)*.050,.072,-.005]));v=f-hip;l=np.linalg.norm(v);f=hip+v*min(1.,.128/l)          # a leg is only so long: the back foot lets go when he is past
            reach_to(P,k,f-A([0,.010,0]))
        return P
    def birdy(s,T):
        near_=ss(7.45,7.9,T);return s.w.bird.pose(s.bird,1.95-.35*near_,ground=s.y,**Q.mixed(Q.fidget(T,3.,1-.6*near_,home=.35),dict(stretch=.55*near_,thin=.4*near_,wide=.7*near_,lean=-.12*near_)))
    def draw(s,T):
        w=s.w;P=s.him(T);back=A([math.sin(s.ty),0,math.cos(s.ty)])*-1
        straw,lining=nest(w,s.y,s.bird)
        L=[needles(T,t,p,back,34 if t<7.8 else 14,seed=k,up=1.25 if t<7.8 else .8) for k,(t,i,p) in enumerate(s.plant) if k]+[thatch(w,s.y,(.0,.72),.75)*A([1.]*12+[.68]*3+[1.]*5,np.float32),straw*A([1.]*12+[.72]*3+[1.]*5,np.float32)]
        dull(w,.72);real=w.him;w.him=Sleeves(real,(0.,0.),coat=.72)
        try:s.show(T,P,things=[s.birdy(T),lining],far=[s.wind.mesh(T,wind=.5),furry(w,T,s.FUR,dim=HILLDIM) if T<7.3 else None],loose=L,gaps=s.SUN,key=(P.at+A([-.14,.46,.50]),s.KEY),keyc=(1.14,1.01,.88),more=[(P.at+A([.16,.50,-.34]),.08,A([1.,.80,.52])*s.RIM*.1*mix(.25,1.,ss(6.75,7.10,T)),0.),(s.bird+A([-.10,.30,.42]),.12,A([1.,.97,.92])*1.7,0.)])
        finally:w.him=real
        # the camera runs along beside him and comes closer all the time: at first the whole slope with the bird small on top, at the end only the two of them
        u=(T-6.67)/1.32;v=s.ty+math.pi/2+s.ROUND;q=A([math.sin(v),0,math.cos(v)]);r=A([q[2],0,-q[0]]);up=A([0,1,0]);g,_=s.way.at(mix(.12,.80,ss(-.2,1.15,u)-.02))
        g=g+up*.045*ss(6.95,7.33,T)*(1-ss(7.36,7.75,T))          # room for his head while he hops
        return cam(g+q*mix(1.50,1.02,ss(-.3,1.1,u))+up*mix(.38,.27,u),g-r*mix(.26,.115,u)+up*mix(.245,.165,u),44,T,near=.05)
BRIGHT=A([.628,0,-.778])                           # from the hilltop to the lens in `miss`: we look up and into the sun, at the gap between the trees
LEFT=A([.778,0,.628])                              # and that is left in the picture. the red hill lies that way
# ---------------------------------------------------------------- arms that go round him
_limbs=TR._limbs0=getattr(TR,'_limbs0',TR.limbs)
def limbs(P):
    """his arms and legs as always, but the elbows of a pose with P.elbows=[(place in his own space, how much 0..1) twice] are where we say"""
    o=_limbs(P)
    for k,(e,m) in enumerate(getattr(P,'elbows',())):o[2*k][0][1]=mix(o[2*k][0][1],e,m)
    return o
TR.limbs=limbs
def around(x,y,z):
    """the other way round: which (a,y,off) of round_him is this place"""
    k=math.sqrt(max(1-((y-.150)/.104)**2,.15));lo,hi=-.05,.4
    for _ in range(40):
        o=(lo+hi)/2;lo,hi=(o,hi) if (x/(.082*k+o))**2+(z/(.074*k+o))**2>1 else (lo,o)
    return [math.atan2(x/(.082*k+lo),z/(.074*k+lo)),y,lo]
def round_him(a,y,off):
    """a place round his body, in the body's space: a the angle (0 in front, + his left hand's side, which is right in the picture), y how high, off how far from the skin (his fur is 3 cm deep)"""
    k=np.sqrt(np.clip(1-((y-.150)/.104)**2,.15,1));return np.stack([(.082*k+off)*np.sin(a),y+0*a,(.074*k+off)*np.cos(a)],-1)
class Sleeves:
    """stands in for him for one picture. bend: how much the claws of each hand lie bent round his body (0..1), turn: which way round, light: how much paler the arms are than the belly behind them, coat: how much paler all of him is, happy: his eyes narrow from below, as when one smiles, not from above"""
    def __init__(s,him,bend,turn=(1,-1),light=0.,coat=0.,happy=False,apart=False):s.him,s.bend,s.turn,s.light,s.coat,s.happy,s.apart=him,bend,turn,light,coat,happy,apart
    def unglued(s):
        """standing, his elbows touch his knees, and a flap of skin hangs from one to the other when they part. here every hair belongs to the arm or to the leg, and the skin between is left out. (weights, faces to keep), worked out once"""
        H=s.him
        if not hasattr(H,'unglued2'):
            a=np.isin(H.bi,(1,2,5,6));l=np.isin(H.bi,(3,4,7,8));A_,L_=(H.bw*a).sum(1),(H.bw*l).sum(1);both=(A_>0)&(L_>0);w_=H.bw.copy();w_[both]*=np.where(A_[both]>=L_[both],1,0)[:,None]*a[both]+np.where(A_[both]<L_[both],1,0)[:,None]*l[both]+(~a&~l)[both];w_/=w_.sum(1,keepdims=True);A_,L_=(w_*a).sum(1)>.02,(w_*l).sum(1)>.02;H.unglued2=(w_.astype(np.float32),~(A_[H.F].any(1)&L_[H.F].any(1)))
        return H.unglued2
    def pose(s,P,**q):
        H=s.him;bw=H.bw
        if s.apart:H.bw=s.unglued()[0]
        try:v,f=H.pose(P,**q)
        finally:H.bw=bw
        if s.apart:k=s.unglued()[1];f=np.concatenate([f[:len(k)][k],f[len(k):]])
        v=v.copy();n=len(H.V0);S=A([1+(1-P.squash)*.5,P.squash,1+(1-P.squash)*.5]);L=_arms(P)
        if np.any(s.coat):v[:n,6:9]*=1+s.coat*A([1.05,.86,.48],np.float32)          # (a warm brown, as in the sun of the other shots. coat may be three numbers)
        if s.light:a_=(np.isin(H.bi,(1,2,5,6))*H.bw).sum(1)[:,None].astype(np.float32);v[:n-1200,6:9]*=1+s.light*a_[:-1200];v[n-1200:n,6:9]*=1+max(s.light,.6)*a_[-1200:]          # (the claws, last in the list, always stay pale)
        fold=max(s.bend)
        if fold>.01:          # an arm that reaches round him is longer, and between its hairs the skin would show like a bald patch: there it gets the colour of the fur and lies a little deeper
            m=np.flatnonzero(np.abs(v[:n,9]-.42)<.001);a_=(np.isin(H.bi[m],(1,2,5,6))*H.bw[m]).sum(1)[:,None]*fold;q=np.random.default_rng(3).random((len(m),1));v[m,6:9]=v[m,6:9]*(1-a_)+a_*A([.090,.050,.038])*(.35+1.3*q);v[m,9]=.42+.5*a_[:,0];v[m,:3]-=v[m,3:6]*(.0045*a_*P.size)
        under=getattr(P,'under',0.)
        if under>.01:          # his arms cast a soft shadow on the belly they lie on, so that brown arms on a brown belly are seen as arms
            m=n-1200;u=(v[:m,:3]-P.at)@P.R/P.size**2;q=limbs(P);near=np.zeros(m,np.float32)
            for k in(0,1):
                far_=np.linalg.norm(u-q[2*k][0][1],axis=1)
                for a,b,t0 in((q[2*k][0][0],q[2*k][0][1],.35),(q[2*k][0][1],q[2*k][0][2],-1.)):i=np.flatnonzero(far_<.22);t=np.clip(((u[i]-a)@(b-a))/((b-a)@(b-a)),0,1);near[i]=np.maximum(near[i],np.exp(-(np.maximum(np.linalg.norm(u[i]-a-t[:,None]*(b-a),axis=1)-.024,0)/.017)**2)*(ss_(t0,t0+.4,t) if t0>0 else 1.))
            v[:m,6:9]*=1-under*(near*(1-ss_(.02,.25,(np.isin(H.bi[:m],(1,2,5,6))*H.bw[:m]).sum(1))))[:,None]
        thin,bow=getattr(P,'thin',0.),getattr(P,'bow',0.);fan,proud,thick=getattr(P,'claw',(.0085,.060,0.))          # (how wide the claws of a bent hand are spread, how far from the skin they lie, how much thicker they are)
        if thin+bow>.001:          # the fur of his arms lies close to them, so that a gap between two arms stays a gap. bow: upper arm and forearm bend outward by so much, and the ring they make is round
            m=n-1200;x=(v[:m,:3]-P.at)@P.R/P.size**2;q=limbs(P);mid=P.body(A([-.03,.055,.08]))
            for k in(0,1):
                W=(np.isin(H.bi[:m],(1+4*k,2+4*k))*H.bw[:m]).sum(1);i=np.flatnonzero(W>.02);X=x[i];c,g=[],[]
                for a,b in zip(q[2*k][0],q[2*k][0][1:]):ab=b-a;t=np.clip(((X-a)@ab)/(ab@ab),0,1)[:,None];o=(a+b)/2-mid;o-=ab*(o@ab)/(ab@ab);c.append(a+t*ab);g.append(np.sin(np.pi*t)*o/np.linalg.norm(o))
                j=(np.linalg.norm(X-c[0],axis=1)<np.linalg.norm(X-c[1],axis=1))[:,None];c,g=np.where(j,c[0],c[1]),np.where(j,g[0],g[1]);v[i,:3]=(c+(X-c)*(1-thin*W[i])[:,None]+bow*W[i][:,None]*g)@P.R.T+P.at
        for w_,sd,j,sl,_,_ in H.cl:
            if w_!='arm':continue
            k=int(sd>0);X=((v[sl,:3]-P.at)@P.R/P.size**2).reshape(10,10,3);N=(v[sl,3:6]@P.R/P.size).reshape(10,10,3);e,h=L[k];l=np.linalg.norm(h-e);X=h+(X-h)*min(1.,.080/l)          # (an arm that reaches far gets longer, its claws do not)
            if s.bend[k]>.01:
                m=X.mean(1);b=((h-A([0,.07+P.lift,0]))@P.B)/S+A([0,.07,0]);y=b[1];g=math.sqrt(max(1-((y-.150)/.104)**2,.15));a=math.atan2(b[0],b[2]);off=math.hypot(b[0],b[2])-math.hypot(.082*g*math.sin(a),.074*g*math.cos(a));t=np.linspace(0,1,10)
                c=P.body(round_him(a+s.turn[k]*(.05+.44*t),y+(j-1)*fan*(.6+1.5*t)-.006*t,off+(proud-off)*t**.7));c=mix(m,c,s.bend[k]);d0,d1=np.gradient(m,axis=0),np.gradient(c,axis=0)
                for i in range(10):R=TR._onto(d0[i],d1[i]);X[i]=(X[i]-m[i])@R.T*(1+thick*s.bend[k])+c[i];N[i]=N[i]@R.T
            hook=getattr(P,'hook',None)
            if hook and hook[k][1]>.01:          # each claw bends round toward a direction, more and more to its tip
                d=X[-1].mean(0)-X[0].mean(0);ax=np.cross(d,hook[k][0]);ax/=np.linalg.norm(ax)+1e-9;K=A([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);m=X.mean(1);c=m.copy()
                for i in range(10):
                    b=hook[k][1]*i/9;R=np.eye(3)+math.sin(b)*K+(1-math.cos(b))*(K@K)
                    if i:c[i]=c[i-1]+R@(m[i]-m[i-1])
                    X[i]=(X[i]-m[i])@R.T+c[i];N[i]=N[i]@R.T
            v[sl,:3]=X.reshape(-1,3)@P.R.T+P.at;v[sl,3:6]=N.reshape(-1,3)@P.R.T/P.size
        if s.happy and P.open<.97:          # his lids and their fur, upside down: the big one comes from below
            up=P.R@P.B@A([0,1.,0])/P.size;m=len(v);step=129*65+72*14+624
            for j in(0,1):
                c=P.out(P.body(EYE[j]));a=n+(j+1)*step
                for i in(slice(a-624,a),slice(m-(2-j)*20160,m-(1-j)*20160)):X=v[i,:3]-c;v[i,:3]=v[i,:3]-2*(X@up)[:,None]*up;v[i,3:6]=v[i,3:6]-2*(v[i,3:6]@up)[:,None]*up;v[i,6:9]*=A([1.9,1.6,1.45],np.float32)          # (as brown as he is, not black like goggles)
        return v,f
def _arms(P):L=limbs(P);return [(L[2*k][0][1],L[2*k][0][2]) for k in(0,1)]
ELB=A([round_him(-1.12,.088,.034),round_him(1.12,.078,.032)])          # where his elbows are when an arm lies on his tummy
class miss(Clearing):
    "he leaps, the bird takes one step down, and he hugs air. he looks to make sure, and there is nobody, and no ground either"
    name,a,b,ex='miss',7.99,9.68,.55
    KEY,RIM=236.,30.                              # he hangs in front of the bright gap: his face needs a lot of light of its own
    SPIN=2.65                                     # turned so that from here, too, it is nothing but a round furry hill: no ear, no white belly
    RED=LEFT*-.32+BRIGHT*.20+A([0,.10,0])         # how far the red hill is carried toward him for this camera
    SUN=[((SX-.05,SZ+.1),0,1.05),((.36,1.10),.42,.42)]
    def setup(s):
        w=s.w;s.y=even(w);s.top=A([-.36,s.y(-.36,.24),.24]);s.face=math.atan2(BRIGHT[0],BRIGHT[2]);p=s.top+LEFT*.19-BRIGHT*.02;s.bird=A([p[0],s.y(p[0],p[2])+.004,p[2]])
        s.drop=PchipInterpolator((8.,8.31,8.345,8.385,8.42,8.45,8.50,8.56),(0.,0.,.006,.020,.006,-.045,-.165,-.24));s.pop=PchipInterpolator((9.2,9.25,9.30,9.345,9.40,9.8),(-.24,-.24,-.145,-.102,-.112,-.112))          # the bird, up and down in its nest: gone at 8.50, a head again at 9.33
        r=np.random.default_rng(11);q=r.random((72,8));a=np.arange(72)*2.39996;R=.19+.30*q[:,1];s.fl=(np.cos(a)*R*1.15,np.sin(a)*R*.62+.02,(q[:,2]-.70)*.40,q)
        s.far=PchipInterpolator((7.9,8.0,8.3,8.5,8.8,9.1,9.24,9.45,9.7,9.9),(-.03,-.015,.010,.08,.27,.45,.50,.545,.60,.63))          # how far to the left he has flown: over the hilltop and past it. he nearly stops while he hugs
    def near_(s,q):return ((q-s.top.astype(np.float32))@BRIGHT.astype(np.float32)>-.25)&(q[:,1]>s.top[1]-.50)
    def place(s,T):
        """up quickly, then slower and slower; quite still in the air from 9.24; and at the end he remembers how to fall"""
        t=T-7.96;y=.235*(1-math.exp(-max(t,0)/.14))+.015*ss(8.25,9.26,T)-.015*ss(9.44,9.58,T)-5.4*max(T-9.515,0)**2;return s.top+A([0,y,0])+LEFT*float(s.far(T))
    def him(s,T):
        arm=lambda a0,y0,o0,a1,y1,o1:A([[a0,y0,o0],[a1,y1,o1]])
        O={**UP,'arm':arm(-1.10,.172,.125,1.85,.178,.120),'bent':A([0.,0.]),'elb':ELB,'under':0.,'thin':0.,'hook':0.,'feet':A(_h(.070,-.055,-.030)),'smile':1.,'spike':1.0,'squash':1.12,'lean':.06,'gaze':A([-.3,-.3])};O.pop('hands')
        W={**O,'arm':arm(-1.15,.178,.125,1.75,.182,.125),'feet':A(_h(.088,-.030,-.050)),'squash':1.04,'lean':.20,'gaze':A([-.35,-.6]),'spike':.95}          # over the bird
        V={**W,'arm':arm(-1.48,.176,.130,1.48,.176,.130),'feet':A(_h(.080,-.020,-.020)),'gaze':A([-.12,-.10]),'lean':-.02,'squash':1.08,'open':.72,'spike':1.05}          # as wide as he can, he takes a breath
        # he cuddles himself: elbows out, both arms crossed tight just under his smile, the claws of each hand on the other arm. FOLD: where his elbows are then
        FEET=A([(-.050,-.045,.030),(.050,-.055,.020)]);FOLD=A([(-.114,.072,.074),(.114,.068,.070)]);at=lambda a,b:A([around(*a),around(*b)])
        M={**V,'arm':arm(-.70,.056,.155,.86,.058,.155),'bent':A([.20,.20]),'elb':FOLD,'feet':FEET*A([1.2,.7,.5]),'lean':.12,'squash':1.04,'open':.72,'spike':1.,'smile':1.2}          # they come round from the front
        X={**M,'arm':at((.058,.094,.120),(-.058,.106,.110)),'bent':A([1.,1.]),'under':.6,'thin':.3,'feet':FEET,'lean':.27,'squash':1.12,'open':.46,'spike':1.15,'smile':1.35,'gaze':A([-.14,.10])}          # shut, and a squeeze: he gets thinner
        H={**X,'squash':1.07,'open':.42,'spike':.9}
        Y={**H,'arm':at((.022,.082,.158),(-.026,.100,.150)),'bent':A([.45,.45]),'elb':FOLD+A([[-.004,-.004,.022],[.004,-.004,.022]]),'under':.35,'hook':1.,'lean':.36,'gaze':A([-.10,-1.]),'open':1.,'smile':.9,'squash':1.03}          # his arms let go a little and he looks in: nothing
        K={**Y,'arm':arm(-.82,.112,.118,.86,.112,.114),'bent':A([.0,.0]),'elb':A([(-.125,.070,.060),(.125,.070,.058)]),'under':0.,'thin':0.,'hook':.8,'lean':.32,'smile':.35,'spike':1.,'squash':1.}          # they open, empty
        Z={**K,'hook':0.,'arm':arm(-1.25,.205,.115,1.10,.190,.110),'elb':ELB,'gaze':A([-.05,-1.]),'lean':.18,'smile':-.1,'spike':1.35,'squash':1.10,'feet':A(_h(.092,-.020,.055))}          # down he goes, arms and quills stay behind
        d=keys(T,(7.99,O),(8.20,O),(8.46,W),(8.70,{**W,'arm':arm(-1.25,.180,.128,1.60,.184,.128),'open':.9,'gaze':A([-.3,-.35]),'lean':.12}),(8.98,V),(9.05,V),(9.145,M,'line'),(9.228,X,'line'),(9.34,H),(9.40,H),(9.485,Y),(9.505,Y),(9.585,K),(9.69,Z))
        d['feet']=d['feet']+A([[0,.006,.020],[0,-.006,-.020]])*math.sin(6.6*T)*ss(8.15,8.4,T)*(1-.7*ss(8.95,9.1,T))          # his legs dangle
        yw=s.face+keys(T,(7.99,-.75),(8.5,-.55),(8.95,-.30),(9.05,-.28),(9.235,-.14),(9.40,-.10),(9.62,.0),(9.68,.0));d['tilt']=d['tilt']+keys(T,(7.99,-.18),(8.6,-.10),(9.05,-.06),(9.235,.16),(9.33,.20),(9.42,.13),(9.52,-.02),(9.68,-.10))
        d['hands']=A(_h(.1,.1,.1));d=alive(d,T,.5,.25);P=posed(d,s.place(T),yw);P.hands=[P.body(round_him(*q)) for q in d['arm']];b=d['bent'];P.elbows=[(P.body(q),m) for q,m in zip(d['elb'],b)];P.bent=list(b);P.under,P.thin=d['under'],d['thin'];P.claw=(.0105,.066,.35);P.hook=[(A([q,-.15,1.]),1.35*d['hook']) for q in(-.3,.3)];return P          # (hook: his claws point to the front while he lets go, or their pale cross on his belly looks like something he holds)
    def birdy(s,T,P):
        """looks up at him, thinks nothing of it, bends its knees and drops into its nest, tail last. when he holds nobody in his arms its head comes up over the straw once more and looks at him"""
        a=s.bird.copy();up_=P.out(P.body((0,.17,0)))
        if T<8.53:
            dip=ss(8.19,8.30,T)*(1-ss(8.31,8.37,T));go=ss(8.36,8.47,T);a[1]+=float(s.drop(T));f=Q.fidget(T,3.,.25,home=.3,look=.5);return s.w.bird.pose(a,s.face+1.15,ground=lambda x,z:a[1],**Q.mixed(f,dict(stretch=.35*(1-dip)*(1-go),crouch=.75*dip+.5*go,squash=1-.06*dip,lean=.10*dip,flick=-.12*dip+.95*go,thin=.4*go,tilt=.12*ss(8.05,8.2,T)),look=up_,much=.8*(1-.6*go)))
        if T<9.23:return None
        a[1]+=float(s.pop(T));return s.w.bird.pose(a,s.face-1.25,ground=lambda x,z:a[1],**Q.mixed(Q.fidget(T,5.,.10,home=0.),dict(stretch=.55,thin=.25,wide=.7,tilt=.16*ss(9.33,9.45,T)),look=up_,much=.55))
    def draw(s,T):
        w=s.w;P=s.him(T);c0=s.top;t=T-7.99;x_=float(s.far(T))
        # needles that came up with him: they float beside him, turn slowly, and keep out of the way of his eyes
        gx,gy,gz,q=s.fl;k=1-math.exp(-t/.30);x=c0+LEFT*(x_*.85)+A([0,.05+.36*k-.5*ss(9.5,9.9,T)**2,0])+LEFT*(gx*(.25+.75*k)+.02*np.sin(T*1.1+q[:,3]*6))[:,None]+A([0,1,0])*(gy*(.3+.7*k)+.02*np.sin(T*1.4+q[:,4]*6)-.03*t*q[:,5])[:,None]+BRIGHT*gz[:,None]
        fl=sticks(x,q[:,6]*6.28+(q[:,3]-.5)*3.2*t+2.*k,(q[:,7]-.5)*2.6+(q[:,4]-.5)*2.4*t,(.030+.026*q[:,5])*np.where(q[:,0]>.8,.55,1.)*ss(0,.10,t+.03),q[:,2],.45,flat=q[:,0]>.80)
        end=min(max((T-9.15)/.52,0.),1.)          # evenly, from the hug on, he gets as brown as he is when he comes down in the next shot
        straw,lining=nest(w,s.y,s.bird);toss=needles(T,8.435,s.bird+A([0,.040,0]),A([0,0,0]),16,seed=9,up=1.75,life=.66,size=.090)          # a few straws fly up as it drops in
        if toss is not None:toss[:,:3:2]+=.6*(toss[:,:3:2]-s.bird[::2]);toss[:,6:12]*=1.9;toss[:,12:15]*=.30          # (dark, because behind them it is bright)
        real=w.him;w.him=Sleeves(real,P.bent,light=.55*ss(8.8,9.2,T)*(1-ss(9.42,9.66,T)),coat=mix([.45]*3,[.18,-.16,-1.05],end),happy=T>8.6,apart=True);dull(w);sky=w.q['sky'];w.mood('morning',**{**sky,'sig':sky['sig']*.31,'g':.38,'fogc':(.45,.49,.49)})          # (thin cool mist that does not glow toward the sun: thick and golden it lay over him like milk, and the painter smeared the leaves behind it like wet paint)
        try:s.show(T,P,things=[s.birdy(T,P),lining],far=[furry(w,T,s.RED,near_=s.near_,dim=REDDIM,ruffle=.3,yaw=DENYAW+s.face+s.SPIN) if T>9.2 else None],gaps=s.SUN,loose=[fl,straw,toss,thatch(w,s.y,(s.top[0]+.15,s.top[2]+.12),.80,seed=8),needles(T,7.96,s.place(7.96)-BRIGHT*.06+A([0,.01,0]),-BRIGHT*1.3,34,seed=5,up=1.7,life=.75)],key=(P.at+BRIGHT*.80+LEFT*.45+A([0,.40,0]),s.KEY*mix(.85,1.,ss(8.05,8.9,T))*(1-.18*end)),keyc=(1.24,1.0,.78),more=[(P.at-BRIGHT*.45+LEFT*x+A([0,.75,0]),.10,A([.95,.68,.38])*s.RIM,0.) for x in(-.35,.35)]+[(s.bird+BRIGHT*.40+LEFT*.25+A([0,.35,0]),.10,A([1.,.93,.80])*1.6*ss(8.9,9.25,T),0.)])          # (the last one is for the bird, when it looks out)
        finally:w.him=real
        # the camera flies along with him; when he looks down it draws back and sinks, and there is the red hill
        v=ss(8.45,9.30,T);o=ss(9.36,9.64,T);l=mix(0.,float(s.far(T-.05))-.02,ss(8.1,8.9,T));d=mix(mix(1.13,1.20,v),1.42,o);to=c0+LEFT*l+A([0,mix(.225,.264,v)+.035*ss(7.9,8.6,T)*(1-v)-.112*o+.014*ss(9.12,9.24,T),0]);e=c0+LEFT*(l*mix(1.,.95,v))+BRIGHT*d+A([0,mix(-.26,.0,v)+.10*o,0]);return cam(e,to,mix(50,56,o),T,near=.05,lens=.0009)          # (nearly everything sharp: the trees stay trees)
ALL=[run,miss]
BLOW=[(7.18,.010,2.0),(7.48,.010,2.0),(7.82,.012,2.2),(7.99,.018,2.6)]          # the heavy step before the hop, two landings, the leap
