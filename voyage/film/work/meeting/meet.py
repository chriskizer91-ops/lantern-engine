"""e5 (she kneels, he peeks) and e6 (the touch).  python3 shots/e5.py …  calls play('e5')"""
from base import *
EX=1.6
KA=(.10,2.50,-.93)                       # where Kore kneels, which way she faces
K0=None                                  # her ground point, filled in by setup
HE=np.array([-.655,3.90])                 # behind the near mushroom
STEM=np.array([-.725,4.03])
CAM5=np.array([-.38,.375,4.62])
def gkore():return gd(KA[0],KA[1])
def kraw(i):
    d=F_+'/cast/kore_kneel/';a=np.loadtxt(d+'path.txt',ndmin=2)[i];return np.fromfile(d+'%04d.bin'%i,np.uint8)[:422099*6].view(np.int16).reshape(-1,3)*(6/32767)+a
def dress(s):
    """set dressing for both shots: three mushrooms brought near, plants under her and in front of the faces taken away"""
    bring(s,16982,STEM,.165,.335);bring(s,86919,(-1.05,3.62),.12,.20,1.);bring(s,9821,(.25,3.55),.10,.16,2.)
    sz=s.hi-s.lo;s.drop(np.nonzero((s.mat==20)&(sz[:,1]>.075)&(np.hypot(s.mid[:,0]+.55,s.mid[:,2]-2.95)<.62))[0])          # stiff bent stalks round the meeting place
    for q,to in((35520,(-1.30,2.35)),(38469,(-1.16,2.62))):bring(s,q,to,.17,.30)          # the two small mushrooms behind her hand: aside, so that the hand stands against the dark
    k=12127;c=(s.lo[k]+s.hi[k])/2;g=gy(*ROCK);s.move([k],(c[0],s.lo[k,1],c[2]),(ROCK[0],g-.06,ROCK[1]),(.72,.160/(s.hi[k,1]-s.lo[k,1]),.62),.4)
    clear_under(s,[kraw(170)[::3]@C.rot(KA[2]).T+gkore()]);he=gd(*HE)
    clear_view(s,CAM5,[(he+[0,.19,0],.11),(he+[0,.10,0],.06),((-.56,.42,2.87),.14),((-.1,.85,2.78),.30),((.05,.5,2.6),.25)])
    for k in STAGE_CLEAR:clear_view(s,*k)
    c=look(CAM5,(-.36,.635,2.8),61);pl=np.isin(s.mat,PLANTS);v=np.nonzero(pl[s.c])[0];q=s.P[v]-c[:3];z=q@c[9:12];y=(q@c[6:9])/np.maximum(z,.02)/c[12]/.425;x=(q@c[3:6])/np.maximum(z,.02)/c[12];s.drop(np.unique(s.c[v[(z>.04)&(abs(x)<1.3)&(((z<.80)&(y>-.62))|((z<1.10)&(y>-.30)))]]))      # nothing green right at the lens, except along the lower edge
    pl=np.isin(s.mat,PLANTS);s.drop(np.nonzero(pl&(np.hypot(s.mid[:,0]-CAM5[0],s.mid[:,2]-CAM5[2])<.30))[0])
ROCK=np.array([-.725,2.985])          # the flat stone he climbs to reach her hand
TIP=np.array([-.555,.403,2.861]);U6=unit3((-.80,0,.60));SIDE6=unit3((.60,0,.80))
CAM6=TIP+U6*-.02+SIDE6*.86
STAGE_CLEAR=[(CAM6,[(np.array([ROCK[0]-.02,z,ROCK[1]+.02]),.14) for z in(.27,.36,.48)]+[(np.array([-.83,z,3.26]),.13) for z in(.22,.34)]+[(TIP,.09),(TIP-U6*.12,.09),(TIP-U6*.25,.10),((-1.0,.24,3.05),.13),((-.85,.22,3.02),.12)]),(CAM5,[((STEM[0],.35,STEM[1]),.10),((STEM[0],.25,STEM[1]),.09)])]
_SG={}
def solid(w):
    """the real ground after dressing, stones too, leaves not. gives y(x,z)"""
    f=ME+'/solid.npy';x=np.arange(-1.6,.2,.01);z=np.arange(2.5,4.2,.01)
    if 'h' not in _SG:
        X,Z=np.meshgrid(x,z,indexing='ij');n=X.size;H=np.zeros(n)-.2;top=np.full(n,.95);todo=np.arange(n);xz=np.stack([X.ravel(),Z.ravel()],1)
        for _ in range(60):
            o=w.probe(np.c_[xz[todo,0],top[todo],xz[todo,1]],(0,-1,0));hit=o[:,6]>=0;so=np.isin(o[:,7],(0,18,33))&hit;H[todo[so]]=o[so,1];go=hit&~so;top[todo[go]]=o[go,1]-.002;todo=todo[go]
            if not len(todo):break
        _SG['h']=cv2.GaussianBlur(H.reshape(X.shape).astype(np.float32),(0,0),1.6)
    H=_SG['h']
    def y(a,b):u=np.clip((a+1.6)/.01,0,H.shape[0]-1.001);v=np.clip((b-2.5)/.01,0,H.shape[1]-1.001);i,j=int(u),int(v);p,q=u-i,v-j;return float((H[i,j]*(1-p)+H[i+1,j]*p)*(1-q)+(H[i,j+1]*(1-p)+H[i+1,j+1]*p)*q)
    return y
if dress not in D.dress:D.dress.append(dress)
def snap(w,cam,W,H,n,cam0=None,cam1=None,mote=None,lit=True,looks=3,seed=1,samples=11):
    """night.snap, but with the movement worked out at full size: no dashes along edges"""
    small=(W//2,H//2) if lit and W>1000 else None;x=np.ascontiguousarray(w.shot(cam,W,H,n,lit=small,seed=seed,looks=looks),np.float32)
    if cam0 is not None:
        mv=np.zeros((H,W,3),np.float32);D.wood_motion(w.w,p(f32(cam0)),p(f32(cam)),p(f32(cam1)),W,H,p(mv));o=np.zeros_like(x);D.wood_smear(w.w,W,H,p(x),p(mv),samples,max(8,W//48),p(o));x=o
    if mote is not None:r=f32(mote);D.wood_motes(w.w,p(f32(cam)),W,H,len(r),p(r),p(x))
    return AFTER[0](x,cam) if AFTER[0] else x
AFTER=[None]
acts.snap=snap
class Meet(Act):
    kore=None
    def __init__(s,w,h):
        if Meet.kore is None:Meet.kore=C.Cast(w,'kore_kneel',dark=.028)
        super().__init__(w,h)
    def step(s,T):raise NotImplementedError
    def tip(s,T,finger=1):
        """the pad of a finger of her open hand, in the world. 1 = pointing finger"""
        k=s.kore;f=s.step(T);p=k.raw(f)[0];a,n=k.part('nail');q=p[a:a+n]
        if not hasattr(k,'nails'):
            P,_=k.raw(217);z=P[a:a+n];r=np.nonzero(z[:,2]>.55)[0];g=connected_components(coo_matrix((np.ones(1),([0],[0])),shape=(1,1)))[0];t=z[r];lab=np.zeros(len(r),int)-1;c=0
            for i in range(len(r)):
                if lab[i]>=0:continue
                st=[i];lab[i]=c
                while st:
                    j=st.pop();m=np.nonzero((lab<0)&(np.linalg.norm(t-t[j],axis=1)<.006))[0];lab[m]=c;st+=list(m)
                c+=1
            cl=[r[lab==i] for i in range(c)];k.nails=sorted(cl,key=lambda q:z[q].mean(0)[0]);k.nailinfo=[(len(q),z[q].mean(0).round(3),z[q].max(0).round(3)) for q in k.nails]
        v=q[k.nails[finger]].mean(0).astype(float);return v@C.rot(KA[2]).T+gkore()
    def extra(s,T):
        s.w.thing(1,*s.kore.at(s.step(T),gkore(),KA[2],about='world'))
def lam(at,r,c,k=1.,fog=0.):return (tuple(map(float,at)),r,tuple(np.array(c,float)*k),fog)
AMB,TEA,VIO,COOL,SKIN=(.62,.22,.045),(.03,.62,.56),(.34,.10,.62),(.20,.27,.42),(.36,.27,.26)      # her robe is wine red with plum veils: only a breath of violet on her, the front light nearly white
class E5(Meet):
    """she kneels in the moon, hand held out; he peeks from behind the mushroom: one eye, then both. then the focus goes to her"""
    id='e5';dew=30;looks=4;V={}
    mo=dict(box=((-1.3,.05,1.6),(.6,1.4,4.3)),n=520,size=(.0004,.0013))
    def step(s,T):return 82.5+26.7*(T-s.a)      # from where the turning sleeve has swallowed its gold lining (that snaps at step 81) to where e6 begins
    def light(s,T):
        super().light(T);v=s.V;shafts(s.w,rows=[(-.25,.16,2.80,.50,.16,v.get('moon',8.),2.6,.40,3.0,v.get('haze',.3)),(HE[0]+.02,.20,HE[1]-.02,.15,.10,2.2,2.6,.35,3.0,.8),(-1.2,.10,1.3,.40,.16,2.4,2.6,.6,2.6,v.get('far',1.6)),*SHAFTS[3:]],misty=v.get('misty',.35))
    def slide(s,T):t=T-s.a;return key(t,[(-.5,-.235),(0,-.186),(.46,-.128),(1.15,-.118),(1.80,-.004),(3.0,.0),(5.3,.006)])
    def pose(s,T):
        t=T-s.a;x=s.slide(T);v=(s.slide(T+.05)-s.slide(T-.05))/.1;turn=ss(2.55,3.45,t);p=gd(HE[0]+x,HE[1]-.03*turn)+[0,.045,0];yaw=mix(1.02-.10*(1-ss(1.1,1.8,t)),1.22,turn)+.015*wob(T,.5);o=blink(t,[(.92,.06,.03,.12),(2.30,.07,.04,.14),(4.62,.07,.05,.16)])*(1.03+.10*ss(1.5,1.9,t))
        P=Tr.Pose(at=p+[0,.0045*(1-math.cos((x+.120)*6.2832*2/.116))*ss(1.15,1.3,t)*(1-ss(1.72,1.85,t)),0],yaw=yaw,squash=.93+.014*breath(T,.8)+.03*turn,open=o,tilt=-.10*(1-ss(1.1,1.8,t))+.05*ss(1.4,2.0,t)+.07*turn+.012*wob(T,.6),lean=.05+.02*math.sin(t*1.3),smile=.7,hands=[(-.13,.13,.07),(.055,.088,.128)],feet=[(-.085,0,.05),(.085,0,.05)])
        a=gkore()+C.rot(KA[2])@np.array([0,.55,.5]);P.gaze=tuple(np.clip(np.array(gazeto(P,a))*[1,.6],-1.05,1.05));P.rise=.12+.10*turn+.03*wob(T,.9);P.ears=(.10+.25*turn,.25+.75*ss(1.6,2.0,t)*(1-.35*turn)+.06*wob(T,1.2));return P
    def look(s,T,P):
        t=T-s.a;c=P.out((.035,.098,.150));a=.7*T;q=ss(2.5,3.4,t);return dict(eyeglow=.40+.35*q,lamp=.032,pupil=1.15+.12*ss(1.6,2.,t),wet=1.3,cube=(c,(P.R/P.size)@Tr.rot(a,.4,.2),.0115,.42,.010),
            lamps=[lam((-.74,.62,3.86),.05,AMB,.030),lam((-1.10,.42,2.45),.10,AMB,.12),lam((-.50,.95,3.35),.12,AMB,s.V.get('key',.80)),lam((-.10,1.05,4.35),.22,SKIN,s.V.get('front',2.0)),lam((.72,.80,2.25),.14,VIO,s.V.get('vio',.8)),lam((.55,.45,3.55),.14,VIO,s.V.get('vio2',.35)),lam((HE[0]+.16,.80,HE[1]-.34),.05,COOL,.30),lam((-.62,.68,3.08),.05,COOL,s.V.get('hand',1.3))],glints=[[-.05,1.2,4.7,.16,5.,7.,11.,2,.7,0],[-.55,.62,4.0,.05,9.,3.6,.8,1,0,0]])
    def cam(s,T):
        k=(T-s.a)/(s.b-s.a);e=CAM5+mix([-.030,-.012,.05],[.055,.020,-.13],k);to=np.array([-.36,.635,2.8])+mix([-.03,-.02,0],[.05,.02,0],ss(0,1,k));e=e+[.0035*wob(T,.35),.0025*wob(T,.45,2),0]
        he=s.pose(T);d0=float((he.out((0,.196,.08))-e)@unit3(to-e));d1=float((gkore()+C.rot(KA[2])@np.array([0,.45,.52])-e)@unit3(to-e));q=ss(2.60,3.45,T-s.a);return look(e,to,61,lens=.0125,focus=1/mix(1/d0,1/d1,q),near=.12)
class E6(Meet):
    """close: he comes in small steps, stops, sniffs, lifts one claw and touches her fingertip on the bar line"""
    id='e6';dew=0;looks=4;TOUCH=113.67
    mo=dict(box=((-1.4,.05,1.8),(.4,.9,3.6)),n=320,size=(.0003,.0009))
    U=unit3((-.80,0,.60));SIDE=unit3((.60,0,.80))
    def step(s,T):return 30*(7.25+T-s.a)
    def setup(s):
        s.F=s.tip(s.TOUCH);f=s.F;st=f+s.U*.188+s.SIDE*.010;y=solid(s.w);old=acts.gy;acts.gy=y;s.way=Way([(-.88,3.42),(-.825,3.24),(-.765,3.07),tuple(st[[0,2]])]);acts.gy=old;s.D=s.way.L;s.G=.105/.62;s.fix=np.zeros(3)
        T=s.TOUCH+.02;r=s.h.real;b=sum(r.quill)+700
        def miss(fix):s.fix=np.asarray(fix,float);P=s.pose(T);v,_=r.pose(P);return (v[b+90:b+100,:3].mean(0)-s.tip(T)-[0,.002,0])@P.R/P.size**2      # how far the drawn claw ends from her fingertip
        x=np.array([0,-.004,-.030]);best=None
        for _ in range(8):
            m=miss(x);g=float(np.linalg.norm(m))
            if best is None or g<best[0]:best=(g,x)
            if g<.0008:break
            J=np.stack([(miss(x+e)-m)/.004 for e in np.eye(3)*.004],1);d=np.linalg.lstsq(J,-m,rcond=1e-2)[0];x=x+d*min(1,.02/(np.linalg.norm(d)+1e-9))
        s.gap,s.fix=best
    def dist(s,T):t=T-s.a;return key(t,[(-.4,s.D-.42),(0,s.D-.30),(.42,s.D-.17),(.90,s.D-.05),(1.20,s.D-.042),(1.72,s.D),(6,s.D)])
    def pose(s,T,solve=True):
        t=T-s.a;d=s.dist(T);p,y=s.way.at(min(d,s.D-.005));p[0],p[2]=s.way.xz(d);v=(s.dist(T+.03)-s.dist(T-.03))/.06;go=min(abs(v)/.16,1.);k=ss(1.86,2.53,t);W=Tr.walk(d/s.G,p,y,stride=.105,run=0.,open=1.,smile=.8);face=math.atan2(-s.U[0],-s.U[2]);yaw=face-.56+.05*(1-ss(.8,1.2,t))+.012*wob(T,.5)
        sn=[(1.22,.07),(1.42,.07),(1.60,.06)];nod=sum(math.exp(-((t-a)/b)**2) for a,b in sn);wide=ss(2.55,2.80,t);tip=ss(1.95,2.5,t)
        rest=[np.array([-.052,.074,.130]),np.array([.105,.060,.115])];P=Tr.Pose(at=p,yaw=yaw,lean=mix(W.lean,.10,1-go)+.055*nod+.04*tip-.05*wide*math.exp(-max(t-2.55,0)/.5),tilt=W.tilt*go+.06*ss(2.7,3.6,t)+.012*wob(T,.5),squash=mix(W.squash,.97,1-go)*(1+.012*breath(T,.85))-.02*nod+.05*tip,hands=rest,feet=[mix(W.feet[i],((-1)**(i+1)*.085,.0,.045),1-go) for i in(0,1)],open=blink(t,[(.70,.06,.03,.12),(2.02,.06,.03,.13),(4.05,.08,.05,.18)])*(1.02+.20*wide-.08*ss(3.3,4.2,t)),smile=.8+.2*wide,lift=W.lift*go)
        P.hands[1]=mix(mix(P.hands[1],W.hands[1],go*.28),P.hands[1],k)
        f=s.tip(T);h=s.reach(P,f)+s.fix*ss(2.0,2.4,t);lift=np.array([.10,.150,.115]);u=ss(1.86,2.18,t);P.hands[1]=mix(mix(P.hands[1],lift,u),h,ss(2.08,2.53,t));P.gaze=tuple(np.clip(np.array(gazeto(P,mix(f,f+[.35,.55,-.2],.75*ss(3.35,3.75,t)))),-1.05,1.05));P.rise=.14+.10*nod+.95*wide-.30*ss(3.2,4.6,t);P.ears=(.35+.25*nod+.85*wide+.05*wob(T,1.1),.35+.25*nod+.85*wide+.05*wob(T,1.3,3));return P
    def reach(s,P,at):
        """where the hand must be so that the middle claw ends there"""
        q=(np.asarray(at)-P.at)@P.R/P.size**2;h=q-[0,0,.035];keep=P.hands[1]
        for _ in range(12):P.hands[1]=h;tip=[c for c in Tr.claws(P)][7][2];h=h+(q-tip)*.9
        P.hands[1]=keep;return h
    def look(s,T,P):
        t=T-s.a;q=ss(2.50,2.62,t)*(.45+.55*math.exp(-max(t-2.6,0)/.7))+.10*ss(1.0,2.5,t);c=P.out(P.hands[0]+[.012,.014,.004]);a=.9*T;f=s.F
        return dict(eyeglow=.34+.12*ss(2.55,2.8,t),lamp=.035,pupil=1.12+.30*ss(2.55,2.9,t),wet=1.4,cube=(c,(P.R/P.size)@Tr.rot(a,.4,.2),.0115,.34+.30*q,.011+.012*q),
            lamps=[lam(f+[0,.035,0],.012,TEA,.050*q,.22),lam(f+[.02,.05,.01],.010,(.9,.42,.10),.030*q,0.),lam(f+s.U*.45+[0,.40,-.25],.10,AMB,.055),lam(f+s.SIDE*.55+[0,.35,0],.12,COOL,.055),lam(f+[.55,.45,.25],.14,SKIN,.10),lam(f+[.10,.55,-.75],.12,VIO,.18),lam(f+[.42,.10,.50],.12,SKIN,.42),lam(f+[.30,.50,.45],.12,COOL,.22),lam(f+[-.06,.32,.16],.05,COOL,.085)],glints=[[*(f+s.SIDE*.6+[0,.7,0]),.14,5.,7.,11.,2,.7,0],[*(f+[0,.03,0]),.012,.5*q,8*q,7.4*q,1,.5,0]])
    def light(s,T):
        super().light(T);f=s.F;shafts(s.w,rows=[(f[0]-.05,.16,f[2]+.05,.42,.16,3.2,2.6,.35,3.0,2.6),(-.10,.16,2.2,.45,.16,2.6,2.6,.5,3.0,3.0),*SHAFTS[2:]],base=.11)
    def sparks(s,T):
        t=T-s.TOUCH;r=np.random.default_rng(6);n=64;b=np.r_[r.random(26)*.10,r.random(38)*2.2+.08];q=r.random((n,6));a=t-b;f=s.F;o=[]
        for i in range(n):
            if a[i]<=0 or a[i]>1.9:continue
            u=a[i];L=1.0+.9*q[i,0];g=ss(0,.06,u)*(1-ss(.45*L,L,u));an=q[i,1]*6.283;sp=.012+.050*q[i,2];rr=sp*(1-math.exp(-u*3.2));w=.012*math.sin(u*(3+3*q[i,3])+an);x=f+[math.cos(an)*rr+w,.004+.055*(1-math.exp(-u*4))*q[i,4]+.075*u*(.6+.8*q[i,5]),math.sin(an)*rr+w*.6];c=np.array([.04,1.,.90] if i%5 else [1.,.55,.12])*(g*(.65+.35*math.sin(u*23+an)));o.append([*x,.0006+.0009*q[i,3]**2,*c])
        return o
    def frame(s,sec,W,H,n,blur=True):
        AFTER[0]=lambda x,c:s.after(x,s.a+sec,c)
        try:return super().frame(sec,W,H,n,blur)
        finally:AFTER[0]=None
    def after(s,x,T,cam):
        """the sparks, each a soft round light, drawn onto the finished light picture"""
        c=np.asarray(cam,float);H,W=x.shape[:2];f=W*.5/c[12]
        for a in s.sparks(T):
            q=np.array(a[:3])-c[:3];z=q@c[9:12];L=np.linalg.norm(q);u=W*.5+q@c[3:6]/z*f;v=H*.5-q@c[6:9]/z*f;r=max(a[3]*f/z,.55);o=c[:3]+q/L*c[15];see=float(s.w.sees([o],[c[:3]+q*(1-.004/L)])[0])
            if see<.02:continue
            R=int(r*16)+2;i0,i1,j0,j1=max(int(v)-R,0),min(int(v)+R+1,H),max(int(u)-R,0),min(int(u)+R+1,W)
            if i0>=i1 or j0>=j1:continue
            yy,xx=np.mgrid[i0:i1,j0:j1];d=np.hypot(xx+.5-u,yy+.5-v)/r;g=2.6*np.exp(-np.maximum(d-.55,0)**2*2.2)+.20*np.exp(-d*d/9)+.040*np.exp(-d*d/45);x[i0:i1,j0:j1]+=(see*g)[...,None].astype(np.float32)*np.float32(a[4:7])
        return x
    def cam(s,T):
        k=(T-s.a)/(s.b-s.a);f=s.F;m=f+s.U*.095;e=m+s.SIDE*mix(.90,.70,ss(-.1,1.1,k))+s.U*mix(-.12,-.24,k)+[0,mix(-.01,.025,k),0];to=m+[0,mix(-.020,.000,k),0]+s.U*mix(.11,.0,ss(0,.55,k));e=e+[.0022*wob(T,.4),.0018*wob(T,.5,2),0]
        P=s.pose(T);d=float((P.out((0,.19,.10))-e)@unit3(to-e));return look(e,to,46,lens=.0052,focus=d,near=.10)
ACT=dict(e5=E5,e6=E6)
def play(id):
    from paintcli import frames,save as keep,W,H,N
    A=None
    for f,s,q in frames(id):
        if A is None:A=ACT[id](*stage())
        t=time.time();x=A.frame(s,W,H,N);keep(q,x);print(f'{time.time()-t:.1f}s',flush=True)
