"""the rest of the film, shot by shot.
   he sneaks through the forest and everything he steps on turns to blocks. he is born, he breaks the flower. a moth cheers him up, and he breaks that too.
   he grows as big as the Tower. then, in the quiet, something green comes out of the blocks, and it is not afraid of him."""
from kit import *;from kit import _dice
from part1 import *
NIGHT={0:(.055,.085,.20),1:(.16,.21,.44)};RED={0:(1.05,.30,.16),1:(.50,.26,.36)}
def tone(w,G,k=1.):
    for i,c in G.items():w.gain(i,tuple(mix((1,1,1),c,k)))
def half(xb,R=100.):return healed((xb-R,0,0),R,.12)      # everything left of x=xb is real
SKY=(0,0,0)
# ---------------------------------------------------------------- 1. something is in the forest
class Tracks(Shot):
    """small feet, very low. every step leaves blocks, and they heal behind him"""
    name='tracks';a,b=8.77,10.51;V=.78
    def setup(s):s.way=Way([(-.30,3.05),(-.40,2.55),(-.46,2.10),(-.50,1.72),(-.62,1.38),(-.95,1.10)])
    def draw(s,T):
        w=s.w;s.quiet();d=s.V*(T-8.55);p,y=s.way.at(d);P=Tr.walk(d/Tr.gait(.13,.3),p,y,run=.3);E=tell(s.way,s.V,T,8.55);w.crush(E);cam=look(gd(-.12,2.92,.10),gd(-.50,1.75,.09),40,lens=.003,focus=max(np.linalg.norm(p-gd(-.12,2.92,.10)),.35));show(w,P,glow=.4,lamp=.15);w.commit();return cam
class Print(Shot):
    """a foot comes down on the moss"""
    name='print';a,b=10.51,12.14;HITS=[10.65,10.92,11.33,11.73]
    def draw(s,T):
        w=s.w;s.quiet();q=gd(-.46,1.80);at=q+[.02,0,-.13];t,u,n=last(T,s.HITS);U=(T-10.38)/.27;P=Tr.hop(.60+.40*min(U,1),at,.15,high=.30) if U<1 else Tr.Pose(at=at,yaw=.15,squash=1-.12*math.exp(-u/.10));up=ss(11.78,12.0,T);P.at=P.at+np.array([0,.5*up*up,0])
        if n:r=[.10,.17,.24,.32][n-1];p=[0,.10,.17,.24][n-1];x=1-(1-min(u/.12,1))**2;r=mix(p,r,x)*(1-ss(11.80,12.12,T));b=.05*math.exp(-u/.13)+.002;E=[[q,max(r-b,.01),0,0,.012,b]];w.crush(E);H_=hopping(w,[[q,9,0,0,.012,0]],q,max(r-b,.01),b,.05,.10) if r>.02 else []
        else:H_=[]
        k=ss(10.4,12.2,T);cam=look(q+mix([.20,.13,.40],[.10,.11,.36],k),q+[0,.0,-.02],42,lens=.0035,focus=.40);show(w,P,[H_] if len(H_) else [],glow=.3,lamp=.12);w.commit();return cam
class Cap(Shot):
    """a black hand on a small mushroom"""
    name='cap';a,b=12.14,13.78;TOUCH=12.56;HITS=[12.56,12.83,13.10,13.52]
    def setup(s):
        J=[o for o in s.w.J['objs'] if o['mat']==27][0]['id'];from vine import comps;v=np.fromfile(f'{DATA}/m{J}.3p',np.float32).reshape(-1,3);f=np.fromfile(f'{DATA}/m{J}.i',np.uint32).reshape(-1,3);k=comps(len(v),f);n=np.bincount(k);c=np.stack([np.bincount(k,v[:,j]) for j in range(3)],1)/n[:,None];top=np.full(k.max()+1,-9.);np.maximum.at(top,k,v[:,1]);i=np.argmin(np.hypot(c[:,0]+.72,c[:,2]-1.93)+9*(top>.32)+9*(n<60));s.c=np.array([c[i,0],top[i],c[i,2]])
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);g=ss(12.2,12.56,T);at=gd(s.c[0]+.06,s.c[2]-.20);yaw=-.25;tip=(s.c+[0,.012,.0]-at)@Tr.rot(yaw);P=Tr.Pose(at=at,yaw=yaw,hands=[tuple(mix((-.12,.24,.10),tip,g)),(.12,.05,.08)],lean=.10*g,gaze=(-.3,-.7),squash=1-.05*math.exp(-u/.1) if n else 1.)
        E=[];H_=[]
        if n:r=[.05,.10,.17,.26][n-1];p=[0,.05,.10,.17][n-1];r=mix(p,r,1-(1-min(u/.12,1))**2);b=.05*math.exp(-u/.14)+.002;E=[[s.c,max(r-b,.01),0,0,.012,b]];H_=hopping(w,[[s.c,9,0,0,.012,0]],s.c,max(r-b,.01),b,.05,.10)
        w.crush(E);k=ss(12,13.9,T);cam=look(s.c+mix([.20,.10,.36],[.12,.09,.32],k),s.c+[0,-.015,0],46,lens=.003,focus=.37);show(w,P,[H_] if len(H_) else [],glow=.35,lamp=.12);w.commit();return cam
class Stream(Shot):
    """he crosses the water. it turns to stepping stones under him"""
    name='stream';a,b=13.78,15.42;V=.95
    def setup(s):s.way=Way([(.05,.95),(.45,1.22),(.95,1.42),(1.45,1.58),(1.95,1.62),(2.5,1.4)],wet=True)
    def draw(s,T):
        w=s.w;s.quiet();d=s.V*(T-13.78)+.12;p,y=s.way.at(d);P=Tr.walk(d/Tr.gait(.15,.4),p,y,stride=.15,run=.4);w.crush(tell(s.way,s.V,T,13.78-.12/s.V,every=.125,r=.13,life=1.3,L=1));k=ss(13.6,15.6,T);cam=look(mix((.30,.62,2.62),(.75,.56,2.75),k),mix((.75,.05,1.30),(1.35,.08,1.45),k),52);show(w,P,glow=.45,lamp=.2);w.commit();return cam
class Crystal(Shot):
    """he touches the big crystal, and it steps down, size by size"""
    name='crystal';a,b=15.42,17.20;HITS=[15.69,16.10,16.51,16.86]
    def draw(s,T):
        w=s.w;s.quiet();G=np.array(w.J['gem']);t,u,n=last(T,s.HITS);at=gd(2.18,1.12);yaw=2.30;g=ss(15.45,15.69,T);P=Tr.Pose(at=at,yaw=yaw,hands=[(-.12,.05,.08),tuple(mix((.12,.10,.10),(.06,.29,.17),g))],lean=.06,squash=1-.06*math.exp(-u/.1) if n else 1.);c=G+[-.12,.30,.18];E=[];H_=[]
        if n:r=[.22,.42,.80,1.5][n-1];p=[0,.22,.42,.80][n-1];r=mix(p,r,1-(1-min(u/.14,1))**2);b=.14*math.exp(-u/.15)+.003;L=[2,2,3,4][n-1];E=[[c,max(r-b,.02),0,L,UNIT*2**L,b]];H_=hopping(w,[[c,9,0,L,UNIT*2**L,0]],c,max(r-b,.02),b,.10,.08)
        w.crush(E);k=ss(15.3,17.3,T);cam=look(mix((1.72,.42,2.05),(1.82,.50,1.86),k),G+mix([-.18,.42,.1],[-.10,.45,.1],k),62);show(w,P,[H_] if len(H_) else [],glow=.45,lamp=.15);w.gain(2,.55+.9*math.exp(-u/.14) if n else .55);w.commit();return cam
class Dark(Shot):
    """silence. two eyes"""
    name='dark';a,b=17.20,17.46
    def step(s,T):return 17.3
    def draw(s,T):w=s.w;s.quiet();w.mood(VOID);w.gain(0,.0);w.gain(1,.05);w.crush(GONE);P=Tr.Pose(at=ONE-[0,.12,0],yaw=0,size=1.);show(w,P,glow=.5,lamp=0);w.commit();return look(ONE+[0,.05,1.5],ONE+[0,.02,0],50)
class Run(Shot):
    """we are right behind him, up the stream, flat out"""
    name='run';a,b=17.46,20.33;V=1.75
    def setup(s):riv=lambda z:.63+.63*math.sin(z*.81-.9)+.5*math.sin(z*.43+2.3);s.way=Way([(riv(z),z) for z in np.arange(4.2,-4.6,-.4)],wet=True)
    def draw(s,T):
        w=s.w;s.quiet();d=.55+s.V*(T-17.46);p,y=s.way.at(d);h=kick(T,strong(17,21,.7),.12);P=Tr.walk(d/Tr.gait(.24,1.),p,y,stride=.24,run=1.,tilt=.08*math.sin(d*9),spike=1.1+.4*h);c=p+[0,.05,0];r=.36+.16*h;b=.16;L=1 if -.15<p[2]<3.0 else 2;q,_=s.way.at(d-.55);L2=1 if -.15<q[2]<3.0 else 2;E=[[c,r,0,L,UNIT*3,b],[q,.42,0,L2,UNIT*4,.0]];w.crush(E);H_=hopping(w,[[c,9,0,L,UNIT*3,0]],c,r,b,.16,.08);e=s.way.xz(d-.92);a=s.way.xz(d+.8);cam=look((e[0]+.05*math.sin(T*3),.40+.03*math.sin(T*8),e[1]),(a[0],.16,a[1]),70,roll=4*math.sin(T*2.1));show(w,P,[H_],glow=.4,lamp=.2,cam=cam,near=.40,wide=.05);w.commit();return cam
TOP=lambda c,h,f=62,roll=0:look((c[0],h,c[1]),(c[0],0,c[1]-.001),f,up=(math.sin(roll),0,-math.cos(roll)))
class Above(Shot):
    """from the treetops: a small black thing drawing a line of blocks through the green"""
    name='above';a,b=20.33,21.86;V=1.9;ex=1.25
    def setup(s):s.way=Way([(1.7,1.0),(1.15,1.15),(.6,.95),(.05,1.05),(-.30,1.40),(-.42,1.85),(-.30,2.45),(-.62,2.85),(-1.2,2.75)])
    def draw(s,T):
        w=s.w;s.quiet();d=s.V*(T-20.25);p,y=s.way.at(d);P=Tr.walk(d/Tr.gait(.24,1.),p,y,stride=.24,run=1.);E=tell(s.way,s.V,T,20.25,every=.17,side=.03,r=.25,life=1.5,L=2,most=16);w.crush(E);k=ss(20.2,22,T);cam=TOP(mix((.05,1.75),(-.25,1.95),k),mix(2.95,2.60,k),68,-.10+.22*k);show(w,P,glow=.5,lamp=.2);w.commit();return cam
class Zone(Shot):
    """the whole Hollow, with a hole in it that walks"""
    name='zone';a,b=21.86,23.95
    def draw(s,T):
        w=s.w;s.quiet();H_=strong(21.8,24,.6);h=kick(T,H_,.13);k=ss(21.7,23.45,T);c=np.array([mix(1.9,-.45,k),.10,mix(-1.6,1.75,k**.8)]);r=(.95+.55*h)*(1-ss(23.60,23.88,T));b=.26*(r>.1)+.01;E=layers(c,2,max(r-b,.02),gone=b);w.crush(E);P=Tr.walk(k*3.6/Tr.gait(.24,1.),gd(c[0],c[2]),math.atan2(-1.2,2.),stride=.24,run=1.-ss(.9,1,k));cam=WIDE(.10+.25*ss(21.8,24,T));show(w,P,[hopping(w,E,c,max(r-b,.02),b,.18,.05)],glow=.5,lamp=.3);w.commit();return cam
# ---------------------------------------------------------------- 2. the moth
BROKEN=lambda:[[M0,.24,0,1,UNIT*3,0.],[FL+[0,0,.02],.30,0,0,UNIT*2,0.]]
class Hello(Shot):
    """a moth. his eyes go up, and then the corners of his mouth"""
    name='hello';a,b=34.92,36.57
    def draw(s,T):
        w=s.w;s.quiet();g=ss(34.6,35.9,T);m=flutter(T,M0+mix([-.42,.62,.10],[.165,.285,.20],g),.022);sm=ss(35.33,36.1,T);P=Tr.Pose(at=M0,yaw=.22,squash=mix(.88,1.02,sm),spike=mix(.45,.85,sm),hands=[(-.115,.05,.085),(.09,.07,.12)],open=mix(.65,1.08,ss(34.95,35.4,T)),lean=mix(.14,.0,sm),smile=-1+2*sm,seed=1);P.gaze=gazeto(P,m,ss(34.95,35.35,T))
        w.crush(BROKEN());dr=flutter(T+.05,M0+mix([-.42,.62,.10],[.165,.285,.20],ss(34.6,35.9,T+.05)),.022)-m;w.thing(1,*w.moth.real(m,dr+[0,.004,.0],(-.2,1,.3),flap(T),1.15));show(w,P,glow=.55,lamp=.22);w.commit();k=ss(34.8,36.7,T);return look(M0+mix([-.05,.25,.92],[-.02,.26,.84],k),M0+[.01,.205,.03],42,lens=.0028,focus=.76)
class Follow(Shot):
    """over his shoulder: what he sees"""
    name='follow';a,b=36.57,38.19
    def draw(s,T):
        w=s.w;s.quiet();k=ss(36.4,38.3,T);m=flutter(T,M0+mix([-.02,.46,.10],[-.12,.44,.42],k),.03);P=Tr.Pose(at=M0,yaw=-.10-.15*k,spike=.9,tilt=.08*math.sin(T*5),squash=1+.03*math.sin(T*9));w.crush(BROKEN());dr=np.array([-.2,.1,.8]);w.thing(1,*w.moth.real(m,(.25*math.sin(T*3)-.2,.75,.5),(0,.4,-1),flap(T),1.7));cam=look(M0+mix([.14,.50,-.52],[.06,.54,-.48],k),M0+[-.06,.30,.60],56,lens=.0025,focus=mix(.66,.95,k));show(w,P,glow=.5,lamp=.2);w.commit();return cam
class Hops(Shot):
    """he goes after it, and lands on every drum"""
    name='hops';a,b=38.19,41.33;L=[38.19,38.73,39.28,39.69,40.10,40.65,41.20,41.62]
    def setup(s):s.way=Way([(-.40,1.50),(-.46,1.85),(-.50,2.2),(-.42,2.6),(-.36,3.0)])
    def where(s,T):t,u,n=last(T,s.L);n=max(n,1);d=s.L[n]-s.L[n-1];return n-1,min(u/d,1)
    def draw(s,T):
        w=s.w;s.quiet();i,u=s.where(T);st=.155;p,y=s.way.at(i*st);q,_=s.way.at((i+1)*st);v=min(max((u-.12)/.80,0),1);P=Tr.hop(u,p,y,high=.17,far=0,open=1.1,jaw=.25,smile=1.);P.at=P.at+(q-p)*np.clip((u-.22)/.56,0,1);m=flutter(T,s.way.at((i+u)*st+.30)[0]+[.05*math.sin(T*2),.44,0],.04);P.gaze=gazeto(P,m)
        E=[];X=[]
        for j in range(max(i-2,0),i+1):
            g=s.way.at(j*st)[0];z=T-s.L[j]
            if z<1.1 and j>0:r=.20*(1-(1-min(z/.10,1))**2)*(1-ss(.55,1.05,z));E.append([g,r,0,1 if j%2 else 0,UNIT*2,.0]);
            if z<.35 and j>0:X.append(hopping(w,[[g,9,0,1,UNIT*3,0]],g,.10+z*.7,.10,.10*(1-z/.35)+.01,.15))
        w.crush(E);dr=flutter(T+.05,s.way.at((i+u)*st+.36)[0]+[.05*math.sin(T*2+.1),.44,0],.04)-m;w.thing(1,*w.moth.real(m,dr,(0,1,.2),flap(T),1.2));e=s.way.at((T-38.19)*.27+1.02)[0];cam=look((e[0]+.06,e[1]+.27,e[2]),P.at*[1,0,1]+[.0,.27,0],56,roll=2*math.sin(T*2.3));show(w,P,X,glow=.55,lamp=.22,cam=cam,near=.30);w.commit();return cam
class Circles(Shot):
    """round and round, from above"""
    name='circles';a,b=41.33,42.90
    def draw(s,T):
        w=s.w;s.quiet();a=(T-41.33)*4.6+.5;c=np.array([-.46,1.86]);R=.27;pos=lambda q:np.array([c[0]+R*math.cos(q),c[1]+R*math.sin(q)]);x=pos(a);P=Tr.walk((T-41.33)*4.,gd(*x),math.atan2(-math.sin(a),math.cos(a)),stride=.2,run=1.);E=[]
        for j in range(1,13):q=pos(a-j*.36);E.append([gd(*q),.13*(1-ss(6,13,j)),0,1 if j<5 else 0,UNIT*2,0.])
        w.crush(E);q=pos(a+.95);m=gd(q[0],q[1],.45)+.03*np.array([math.sin(T*7),0,math.cos(T*8)]);w.thing(1,*w.moth.real(m,(-math.sin(a+.95),0,math.cos(a+.95)),(0,1,0),flap(T),1.35));k=ss(41.2,43,T);cam=TOP(mix((-.40,1.92),(-.45,1.88),k),1.95,58,-.3+.6*k);show(w,P,glow=.5,lamp=.2);w.commit();return cam
class Leap(Shot):
    """the big jump. time gets stuck, like a scratched disc"""
    name='leap';a,b=42.90,44.46;HITS=[43.10,43.24,43.38,43.52,43.65]
    def step(s,T):t,u,n=last(T,s.HITS);return T if not n or T>43.80 else t+.02
    def draw(s,T):
        w=s.w;s.quiet();u=ss(42.80,43.12,T)*.40+ss(43.10,43.9,T)*.14+ss(43.85,44.42,T)*.46;P=Tr.hop(min(u,1),M0,.12,high=.46,open=1.15,jaw=.5,smile=1.,hands=[(-.10,.33,.05),(.10,.33,.05)] if .22<u<.8 else [(-.125,.035,.085),(.125,.035,.085)]);n=last(T,s.HITS)[2];m=M0+[.03+.06*(T-43),.86+.10*ss(43.4,44.2,T),.10];P.gaze=gazeto(P,m);r=.10+.10*n;E=[[M0,.20+.09*n,0,min(n//2,2),UNIT*3,0.]] if n else [];w.crush(E);w.thing(1,*w.moth.real(m,(.6,.5,.4),(-.3,.8,.2),flap(T,5),1.3));cam=look(M0+[-.10,.13,.80],M0+[.0,mix(.20,.60,ss(42.9,43.3,T)*(1-ss(43.9,44.4,T))),0],64);show(w,P,glow=.55,lamp=.22);w.commit();return cam
class Boulder(Shot):
    """it lands on the boulder to rest. two eyes come up behind the edge"""
    name='boulder';a,b=44.46,47.60;B=(0.,2.84);TH=1.74
    def draw(s,T):
        w=s.w;s.quiet();B=gd(*s.B,.006);d=np.array([math.sin(s.TH),0,math.cos(s.TH)]);q=np.array([d[2],0,-d[0]]);g=ss(44.4,45.0,T);m=B+mix([.10,.22,.06],[0,.012,0],g);fl=.75+.55*math.sin((T-45)*2.6) if g>.97 else flap(T);up=ss(45.3,46.2,T);bl=1-ss(46.92,46.97,T)*(1-ss(47.0,47.08,T));at=B-d*.42-q*.10;at[1]=B[1]+mix(-.44,-.095,up)+.012*math.sin(T*6)
        P=Tr.Pose(at=at,yaw=s.TH+.08*math.sin(T*2),tilt=.10*math.sin(T*3.1)*up,open=max(1.05*bl,.02),spike=.75,smile=.8,hands=[(-.09,.105,.13),(.09,.105,.13)]);P.gaze=gazeto(P,m);w.crush([[at+[0,.10,0],.20*up,0,0,UNIT*2,0.]]);w.thing(1,*w.moth.real(m,q*.9+d*.35,mix((0,1,0),d*.8+[0,.6,0],.45),fl,1.5));k=ss(44.3,47.8,T);cam=look(B+d*mix(.50,.40,k)+q*mix(.10,.03,k)+[0,mix(.13,.10,k),0],B+[0,.062,0]-q*.035,48,lens=mix(.0035,.0018,up),focus=mix(.50,.55,up));show(w,P,glow=.6,lamp=.18);w.commit();return cam
class Nose(Shot):
    """it chooses him. he does not dare to breathe"""
    name='nose';a,b=47.60,50.20
    def pose(s,T):
        P=Tr.Pose(at=M0,yaw=.10,squash=1.+.006*math.sin(T*3),spike=mix(.85,.45,ss(48.3,48.6,T)),hands=[(-.115,.05,.095),(.115,.05,.095)],open=1.12 if T<49.2 else 1.05,smile=mix(.2,1.,ss(49.0,49.6,T)),seed=1);return P
    def spot(s,P):return P.out(P.body((0,.158,.083)))
    def draw(s,T):
        w=s.w;s.quiet();P=s.pose(T);n=s.spot(P);g=ss(47.5,48.42,T);m=n+mix([.26,.24,.16],[0,0,0],g)+(1-g)*.02*np.array([math.sin(T*9),math.cos(T*11),0]);P.gaze=gazeto(P,n+[0,.02,.02],.95);w.crush(BROKEN());w.thing(1,*w.moth.real(m,(0,1,-.10),(0,.10,1),flap(T) if g<.99 else .95+.40*math.sin((T-48.4)*3.1),1.0));k=ss(47.5,52.4,T);cam=look(M0+mix([-.10,.22,.86],[-.03,.205,.62],k),M0+[.0,.175,.03],40,lens=.0026,focus=mix(.80,.57,k));show(w,P,glow=.5,lamp=.13);w.commit();return cam
class Turn(Nose):
    """and it turns to blocks too, one wing at a time"""
    name='turn';a,b=50.20,52.38;HITS=[50.20,50.60,51.01,51.43,51.83]
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);sad=ss(50.7,51.9,T);P=s.pose(T);P.smile=1-2*sad;P.open=1.05+.12*sad;P.hands=[np.array(mix((-.115,.05,.095),(-.085,.10,.15),ss(51.5,52,T))),np.array(mix((.115,.05,.095),(.085,.10,.15),ss(51.5,52,T)))];q=s.spot(P);P.gaze=gazeto(P,q+[0,.02-.12*ss(52.12,52.35,T),.02],.95);w.crush(BROKEN());fl=.95+.40*math.sin((min(T,51.9)-48.4)*3.1);order=['hl','hr','fl','fr','body'];gone=set(order[:n]);V,F,b=[],[],0;M=w.moth;fw,up=(0,1,-.10),(0,.10,1)
        import moth as mo;R=mo.frame(fw,up)
        for role,v,nn,c,uu,f,m in M.part:
            if role in gone:continue
            A=R@M._turn(role,fl);o=np.zeros((len(v),12),np.float32);o[:,:3]=v@A.T+q;o[:,3:6]=nn@A.T;o[:,6:9]=c;o[:,9:11]=uu;o[:,11]=100+m;V.append(o);F.append(f+b);b+=len(v)
        if V:w.thing(1,np.concatenate(V),np.concatenate(F).astype(np.uint32))
        keep=M.dots;M.dots=[d for d in keep if d[0] in gone]
        X=[]
        if M.dots:
            z=M.blocks(q,fw,up,fl,1.0,u=.0055);z[:,15:18]=z[:,12:15]*(.8*math.exp(-u/.10))
            if T>52.05:v=T-52.05;r=_dice[np.arange(len(z))%200003];z[:,1]-=1.6*v*v*(.6+.8*r[:,0]);z[:,0]+=(r[:,1]-.5)*.12*v;z[:,2]+=r[:,2]*.10*v
            X=[z]
        M.dots=keep;k=ss(47.5,52.4,T);cam=look(M0+mix([-.10,.22,.86],[-.03,.205,.62],k),M0+[.0,.175,.03],40,lens=.0026,focus=mix(.80,.57,k));show(w,P,X,glow=.5,lamp=.13);w.commit();return cam
# ---------------------------------------------------------------- 3. as big as his sorrow
class Grow(Shot):
    """every hit makes him bigger, and coarser"""
    name='grow';a,b=52.38,55.24;HITS=[52.38,52.79,53.06,53.75,54.20,54.70];S=[1.,1.55,2.3,3.3,4.7,6.4,8.4]
    def step(s,T):return 53.40 if 53.40<T<53.75 else T
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);z=mix(s.S[n-1],s.S[n],1-math.exp(-u/.06)) if n else 1.;h=math.exp(-u/.14);k=ss(52.3,53.6,T);tone(w,RED,.35+.65*k);c=M0;P=Tr.Pose(at=M0-[0,.02*z,.10*z],yaw=.10+.06*math.sin(T*7)*h,size=z,jaw=.35+.65*h,smile=-1,spike=1.2+.5*h,wild=.3+.5*h,seed=int(T*12),hands=[(-.20,.25+.06*h,.05),(.20,.26+.06*h,.05)],lean=-.10-.08*h,squash=1.04-.12*math.exp(-u/.05));r=.3+.42*z+.8*u;b=.24+.05*z;L=min(1+n//2,3);E=layers(c,L,max(r-b,.05),gone=b);w.crush(E);cam=look(M0+[.10+1.5*ss(1,6,z),.16+.10*min(z,2)+.8*ss(1.5,8,z),1.05+.62*min(z,1.6)+1.5*ss(1.6,8.4,z)],M0+[0,.17*z+.03,0],64,roll=3*math.sin(T*5)*h);show(w,P,[hopping(w,E,c,max(r-b,.05),b,.14+.05*z,.05)],glow=.75,lamp=.5+.5*h,u=UNIT*2**min(max(round(math.log2(z)),0),3),cam=cam,near=.7,wide=.16*z);w.commit();return cam
class Giant(Shot):
    """from where we stood at the beginning. he does not fit any more"""
    name='giant';a,b=55.24,57.15;HITS=[55.24,56.07,56.75]
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);h=math.exp(-u/.16);tone(w,RED);P=Tr.Pose(at=np.array([.20,-.25,.15]),yaw=-.10+.12*math.sin(T*2),size=11.,jaw=.3+.7*h,smile=-1,spike=1.1+.4*h,seed=int(T*8),hands=[(-.19,.10+.18*(n%2)*(1-h),.10),(.19,.10+.18*((n+1)%2)*(1-h),.10)],lean=.10*h,squash=1-.10*math.exp(-u/.06));c=np.array([.0,.1,.9]);k=[1,2,3][max(n-1,0)];E=layers(c,k);r=.2+u*6;b=.6;w.crush([[e[0],e[1],max(e[2],r+b) if r<4 else e[2],*e[3:]] for e in E]+(layers(c,k,r) if r<4 else []));X=[hopping(w,E,c,r,b,.25,.04)] if r<4 else [];cam=look((.13+.05*h,1.05,4.41),(-.15,.95,-.4),78,roll=2.5*math.sin(T*9)*h);show(w,P,X,glow=.8,lamp=.35,u=UNIT*16,cam=cam,near=.8,wide=0.);w.commit();return cam
class Memory(Shot):
    """in the gaps: what he had"""
    name='memory';a,b=58.93,60.56;CUTS=[58.93,59.34,59.88,60.15]
    def draw(s,T):
        w=s.w;s.quiet();n=last(T,s.CUTS)[2]
        if n<=1:A=np.array([-.736,-.527,-.345]);o=[o for o in w.J['objs'] if o['id']==13][0];w.thing(1,*w.moth.real(np.array([-1.719,1.302,.985]),A,np.array(o['mw']).reshape(4,4).T[:3,2],.5+.4*math.sin(T*9)));w.crush([]);w.loose(None);w.commit();return look(BLOOM+[.0,.12,.36],BLOOM+[.012,.006,0],60,lens=.0035,focus=.36)
        if n==2:q=Nose.__new__(Nose);q.w=w;return Nose.draw(q,49.6+(T-59.34))
        if n==3:q=Reach.__new__(Reach);q.w=w;return Reach.draw(q,32.60+(T-59.88))
        P=Tr.sit(M0,.15,smile=-1,open=.7,gaze=(0,-.9));w.crush(layers(M0,1));u=.006;z=w.moth.blocks(M0+[.02,.012,.27],(.6,0,.5),(0,1,0),.05,1.1,u=u);show(w,P,[z],glow=.45,lamp=.15);w.commit();return look(M0+[-.06,.20,.70],M0+[.01,.05,.20],46,lens=.003,focus=.50)
class Ash(Shot):
    """it is quiet. it snows small blocks"""
    name='ash';a,b=62.20,65.49
    def setup(s):r=np.random.default_rng(12);n=900;s.p=r.uniform([-3.2,0,-2.5],[2.6,2.6,3.9],(n,3));s.q=r.random((n,8)).astype(np.float32);s.c=np.array([[.30,.26,.34],[.46,.30,.12],[.16,.26,.08],[.40,.10,.08],[.22,.55,.52]])[r.choice(5,n,p=[.55,.14,.14,.12,.05])]
    def snow(s,T,near=None):
        n=len(s.p);C=np.zeros((n,10),np.float32);v=.16+.16*s.q[:,0];C[:,:3]=s.p;C[:,1]=(s.p[:,1]-v*(T-62))%2.6;C[:,0]+=.05*np.sin(T*.9+s.q[:,1]*6);C[:,3:6]=s.c;C[:,9]=.4;x=tumble(C,np.full(n,.5),s.q,UNIT*1.6,0.,0.);a=T*.8*(s.q[:,2]-.5)*3;return x
    def draw(s,T):
        w=s.w;s.quiet();tone(w,NIGHT);w.gain(2,.35);w.gain(3,.55);k=ss(61.8,66.2,T);E=layers(M0,2);w.crush(E);P=Tr.sit(M0+[.0,.03,.05],.12,smile=-1,open=.55,gaze=(0,-.8),spike=.4,lean=.22);cam=look(mix((.10,1.55,4.0),(-.30,.62,3.15),k),mix((-.35,.45,.6),(-.42,.18,1.9),k),mix(66,44,k));show(w,P,[s.snow(T)],glow=.45,lamp=.30,cam=cam,near=.5,wide=0.);w.commit();return cam
class Hands(Ash):
    """what is left of the moth"""
    name='hands';a,b=65.49,67.12;ex=1.35
    def draw(s,T):
        w=s.w;s.quiet();tone(w,NIGHT);w.gain(3,.6);w.crush(layers(M0,1,fine=.6));P=Tr.sit(M0+[0,.02,0],.10,smile=-1,open=.62-.55*ss(66.25,66.32,T)*(1-ss(66.4,66.5,T)),gaze=(0,-.95),spike=.4,lean=.20,hands=[(-.045,.080,.155),(.045,.080,.155)]);c=P.out((0,.105,.165));z=w.moth.blocks(c,(.8,.25,-.2),(-.1,.62,.78),.16+.05*math.sin(T*2),1.25,u=.0055,glow=.55*(1-ss(66.0,66.9,T))+.04*math.sin(T*31)*(T<66.6));show(w,P,[z,s.snow(T)],glow=.45,lamp=.16,wide=0.);w.commit();k=ss(65.3,67.3,T);cam=look(M0+mix([-.10,.27,.70],[-.05,.27,.60],k),M0+[.0,.145,.08],42,lens=.003,focus=mix(.60,.50,k));return cam
# ---------------------------------------------------------------- 4. the green thing
def sprout(T,base,h=.22,t0=67.12,t1=69.6):
    g=ss(t0,t1,T);t=np.linspace(0,max(g,.01),60);return np.stack([base[0]+.030*np.sin(t*6.5)*t-.03*t*t,base[1]-.015+h*t,base[2]+.022*np.cos(t*6)*t],1),g
class Sprout(Ash):
    """something grows between the blocks. it is not made of blocks"""
    name='sprout';a,b=67.12,69.84
    def draw(s,T):
        w=s.w;s.quiet();d=ss(67.1,70.,T);tone(w,NIGHT,1-.45*d);w.gain(3,.6);b=gd(-.30,2.06);C,g=sprout(T,b);E=layers(M0,1,fine=1.15)+[healed(b,.035+.10*g,.03)];w.crush(E);v,f=w.vine.grow(C,ss(68.75,69.8,T)*.32,face=(-.35,.75,.55),leaf=.060,gap=.052,r=.0050,seed=3)
        if v is not None:w.thing(2,v,f)
        tip=C[-1];nt=ss(68.0,68.5,T);P=Tr.sit(M0+[-.04,.02,-.06],mix(.10,.42,nt),smile=mix(-1,-.2,ss(68.6,69.3,T)),open=mix(.55,1.1,nt),spike=.45,lean=mix(.20,.05,nt),hands=[(-.045,.105,.150),(.045,.105,.150)]);P.gaze=gazeto(P,tip,nt) if nt>.05 else (0,-.9);k=ss(67,70,T);cam=look(b+mix([-.16,.09,.46],[-.20,.17,.56],k),b+mix([.0,.05,0],[-.03,.14,-.04],k),46,lens=mix(.0040,.0022,ss(68,69,T)),focus=mix(.47,.62,ss(68,68.8,T)),near=.24);X=[lifting(w,E,b,.035+.10*g,.05,.10,.0)] if g>.02 else [];show(w,P,[s.snow(T)]+X,glow=.5,lamp=.20,cam=cam,near=.25,wide=0.,more=[(b+[.03,.16,.13],.03,(.30*g,.24*g,.10*g),0.)]);w.commit();return cam
class Vineway:
    """a vine that follows a path over the ground: its tip is at distance d, everything behind it stays"""
    def __init__(s,pts,h=.13,wet=False,amp=.035):s.w=Way(pts,wet);s.h,s.amp=h,amp
    def tip(s,d):
        p,y=s.w.at(d,.12);sd=s.amp*math.sin(d*15);return p+np.array([math.cos(y)*sd,s.h*(1-math.exp(-max(d,0)*14))+.028*math.sin(d*21)-.02*(d<.01),-math.sin(y)*sd])
    def line(s,d,back=1.6):return np.stack([s.tip(q) for q in np.linspace(max(d-back,0),d,int(min(back,d)/.012)+4)])
    def heal(s,d,r=.17,every=.16,most=20):
        o=[];i=0
        while d-i*every>0 and i<most:q=s.w.at(d-i*every)[0];o.append(healed(q+[0,.05,0],r*min((i*every+.10)/.22,1.)*1.,.05));i+=1
        return o
DAY=lambda T:ss(69.8,76.,T)
class Scoot(Shot):
    """he backs away from it. he knows what he does to things"""
    name='scoot';a,b=69.84,72.02
    def setup(s):s.v=Vineway([(-.30,2.06),(-.42,1.98),(-.56,1.86),(-.66,1.66),(-.74,1.42)]);s.w2=Way([(-.52,1.80),(-.62,1.60),(-.70,1.38),(-.78,1.15)])
    def draw(s,T):
        w=s.w;s.quiet();tone(w,NIGHT,.55*(1-ss(69.8,72.5,T)));w.gain(3,.7);H_=strong(69.8,72.1,.9,.35);n=last(T,H_)[2];u=last(T,H_)[1];adv=(max(n-1,0)+ (1-math.exp(-u/.10)) if n else 0)*.085;d=.10+adv;p,y=s.w2.at(max(adv-.06,0));P=Tr.Pose(at=p,yaw=.62,squash=.90+.10*math.exp(-u/.08),spike=.9+.5*math.exp(-u/.1),smile=-1,open=1.15,hands=[(-.12,.16,.12),(.12,.16,.12)],feet=[(-.09,.02*math.exp(-u/.1),.03),(.09,.0,.08)],lean=-.16);tip=s.v.tip(d);P.gaze=gazeto(P,tip);E=layers(M0,1,fine=.7)+s.v.heal(d);w.crush(E);v,f=w.vine.grow(s.v.line(d),.34,face=tuple(P.out(P.body((0,.19,.05)))-tip+[0,.05,0]),leaf=.065,gap=.055,seed=3);w.thing(2,v,f);c=s.v.w.at(d)[0];X=[lifting(w,layers(M0,1,fine=.7),c,.10+.10*(1-math.exp(-u/.12)),.07,.16,.05)] if u<.5 else [];cam=look(gd(.02,2.62,.26),gd(-.55,1.72,.15),46,lens=.002,focus=1.05);show(w,P,X,glow=.55,lamp=.15,cam=cam,near=.25,more=[(tip+[.05,.07,.10],.03,(.26,.20,.08),0.)]);w.commit();return cam
class Trail(Shot):
    """from above: he runs, and it draws the green back in behind him"""
    name='trail';a,b=72.02,73.65;V=1.0
    def setup(s):pts=[(-.74,1.42),(-.35,1.30),(-.18,1.60),(-.42,1.95),(-.25,2.40),(-.60,2.72),(-1.05,2.72),(-1.55,2.95)];s.v=Vineway(pts,h=.10,amp=.045);s.m=Way(pts)
    def draw(s,T):
        w=s.w;s.quiet();d=.55+s.V*(T-72.02);p,y=s.m.at(d+.42);P=Tr.walk(d/Tr.gait(.2,1.),p,y,stride=.2,run=1.,smile=-1);E=layers(M0,1,fine=1.)+s.v.heal(d,r=.27,every=.17,most=18);w.crush(E);v,f=w.vine.grow(s.v.line(d,2.4),.8,face=(math.sin(y)*.5,1.,math.cos(y)*.5),leaf=.13,gap=.085,r=.010,seed=5,size=1.4);w.thing(2,v,f);c=s.v.w.at(d)[0];k=ss(71.9,73.8,T);cam=TOP(mix((-.48,1.75),(-.95,2.55),k),mix(1.75,1.95,k),62,.10-.2*k);show(w,P,[lifting(w,layers(M0,1),c,.23,.10,.35,.10)],glow=.55,lamp=.3,more=[(s.v.tip(d)+[0,.22,0],.05,(.55,.43,.16),0.)]);w.commit();return cam
class Chase(Shot):
    """he runs from a flower as fast as he can"""
    name='chase';a,b=73.65,75.84;V=1.25;ex=1.25
    def setup(s):riv=lambda z:.63+.63*math.sin(z*.81-.9)+.5*math.sin(z*.43+2.3);pts=[(riv(z),z) for z in np.arange(-3.6,4.0,.4)];s.m=Way(pts,wet=True);s.v=Vineway(pts,h=.47,wet=True,amp=.10)
    def draw(s,T):
        w=s.w;s.quiet();d=1.6+s.V*(T-73.65);p,y=s.m.at(d);h=kick(T,strong(73,76,.9),.12);P=Tr.walk(d/Tr.gait(.22,1.),p,y,stride=.22,run=1.,smile=-1,open=1.2,jaw=.3+.3*h,spike=1.2+.4*h);x=d-.36+.05*h;tip=s.v.tip(x);P.gaze=(.55*math.sin(T*6),.1);E=layers(np.array([p[0],0,p[2]]),2)+s.v.heal(x,r=.46,every=.30,most=12);w.crush(E);v,f=w.vine.grow(s.v.line(x,2.2),.85,face=(p-tip)*[1,0,1]+[0,.02,0],leaf=.11,gap=.085,r=.0085,seed=7,size=1.35);w.thing(2,v,f);e=s.m.xz(d+.98);cam=look((e[0]+.05,.33,e[1]),(p[0],p[1]+.19,p[2]),62,roll=3*math.sin(T*7));c=s.v.w.at(x)[0];show(w,P,[lifting(w,layers(np.array([p[0],0,p[2]]),2),c,.34,.14,.35,.08)],glow=.6,lamp=.3,cam=cam,near=.35,more=[(tip+(cam[:3]-tip)*.12+[0,.10,0],.04,(.55,.43,.17),0.)]);w.commit();return cam
class Hide(Shot):
    """behind the mushroom he will be safe"""
    name='hide';a,b=75.84,77.62
    def draw(s,T):
        w=s.w;s.quiet();P0=np.array([-.86,.075,1.66]);pk=ss(75.9,76.2,T);lk=ss(76.55,76.75,T)-2*ss(77.0,77.2,T);q=Tr.Pose(at=P0+[.03*pk,0,-.02],yaw=.62,squash=.86,open=1.05,spike=.7,gaze=(lk*.8,0),smile=-.6,hands=[(-.09,.02,.10),(.09,.02,.10)],lean=.05,tilt=-.10*pk);g=ss(76.1,77.5,T);A=[(-.10,2.10),(-.20,1.80),(-.36,1.55),(-.58,1.46),(-.72,1.50)]
        if not hasattr(s,'v'):s.v=Vineway(A,h=.19,amp=.02)
        d=.04+g*(s.v.w.L-.06);tip=s.v.tip(d);E=layers(P0,1,fine=.8)+s.v.heal(d,r=.20,every=.14)+[healed(P0+[.35,.05,.5],.34+.2*g,.1)];w.crush(E);v,f=w.vine.grow(s.v.line(d),.40,face=(P0+[0,.2,0])-tip,leaf=.07,gap=.06,seed=9);w.thing(2,v,f);k=ss(75.5,78,T);cam=look(P0+mix([.62,.12,.66],[.55,.12,.58],k),P0+[.06,.17,0],54,lens=.0028,focus=mix(.86,.76,k));show(w,q,glow=.55,lamp=.16,more=[(tip+[.03,.05,.12],.03,(.26*g,.20*g,.08*g),0.)]);w.commit();return cam
class Face(Shot):
    """it found him. slowly, he turns round"""
    name='face';a,b=77.62,79.80;JUMP=78.57
    def draw(s,T):
        w=s.w;s.quiet();j=T-s.JUMP;t=ss(77.7,78.35,T);J=(1-math.exp(-max(j,0)/.04))*math.exp(-max(j,0)/.22) if j>0 else 0;at=M0+[-.10-.05*(j>0)*(1-math.exp(-max(j,0)/.05)),.055*J,0];P=Tr.Pose(at=at,yaw=mix(-.35,.70,t),squash=1+.12*J-.05*(j<0)*t,spike=.7+1.2*J,open=1.05+.2*J,jaw=.7*J,smile=mix(-.5,.1,ss(79.0,79.6,T)),hands=[(-.12,.06+.2*J,.09),(.12,.06+.2*J,.09)],lean=.05-.15*J);op=.34+.66*ss(78.95,79.7,T);b=gd(.06,1.98);E0=np.array([M0[0]+.155,M0[1]+.205,M0[2]+.085]);q=np.linspace(0,1,50);C=np.stack([mix(b[0],E0[0],q[i]**.8) for i in range(50)]);C=np.stack([C,b[1]+(E0[1]-b[1])*np.sin(q*1.45)/math.sin(1.45)+.012*np.sin(q*9),mix(b[2],E0[2],0)*0+b[2]+(E0[2]-b[2])*q],1);C[:,1]+=.006*math.sin(T*3)*q;v,f=w.vine.grow(C,op,face=(-.72,.22,.40),leaf=.075,gap=.06,seed=11,size=.92);w.thing(2,v,f);P.gaze=gazeto(P,C[-1],t);w.crush(layers(M0,1,fine=.8)+[healed(b+[-.05,0,.05],.52,.10)]+[[at,.17,0,1,UNIT*2,0.]][:0]);k=ss(77.5,80,T);cam=look(M0+mix([.03,.235,.88],[.045,.235,.74],k),M0+[.045,.185,.03],42,lens=.0024,focus=mix(.82,.68,k));show(w,P,glow=.55,lamp=.13);w.commit();return cam
class Show(Shot):
    """look, he says, this is what happens. and it does. and then the vine does it better"""
    name='show';a,b=79.80,81.84;BR=[79.80,80.75,81.31];OK=[80.21,81.17,81.56]
    def draw(s,T):
        w=s.w;s.quiet();tb,ub,_=last(T,s.BR);th,uh,_=last(T,s.OK);bad=tb is not None and (th is None or tb>th);r=(.30*(1-math.exp(-ub/.05)) if bad else .30*math.exp(-uh/.07));P=Tr.Pose(at=M0+[-.12,0,0],yaw=.70,squash=1-.05*math.exp(-min(ub,uh)/.1),spike=.8+.5*math.exp(-ub/.1),smile=-.7 if bad else -.1,open=1.1,hands=[(-.12,.06,.09),tuple(mix((.10,.15,.10),(.105,.205,.17),math.exp(-ub/.10) if bad else 0))],lean=.05);b=gd(.06,1.98);E0=np.array([M0[0]+.155,M0[1]+.205,M0[2]+.085]);q=np.linspace(0,1,50);C=np.stack([b[0]+(E0[0]-b[0])*q**.8,b[1]+(E0[1]-b[1])*np.sin(q*1.45)/math.sin(1.45)+.012*np.sin(q*9),b[2]+(E0[2]-b[2])*q],1);v,f=w.vine.grow(C,1.,face=(-.72,.22,.40),leaf=.075,gap=.06,seed=11,size=.92);keep=lambda x:np.linalg.norm(x-E0,axis=1)+.02*np.sin(x@[210,170,190])>r;w.thing(2,v,cutf(v,f,keep));z=dice_up(v,keep,.0060);z[:,15:18]=z[:,12:15]*(.6*math.exp(-ub/.1) if bad else 0);P.gaze=gazeto(P,C[-1]);w.crush(layers(M0,1,fine=.8)+[healed(b+[-.05,0,.05],.52+.10*math.sin(T*2),.10)]);k=ss(79.7,82,T);cam=look(M0+mix([.06,.235,.72],[.09,.23,.64],k),M0+[.06,.19,.04],44,lens=.0026,focus=mix(.66,.58,k));show(w,P,[z],glow=.55,lamp=.12);w.commit();return cam
class War(Shot):
    """half the forest is his, half is hers. every drum moves the line"""
    name='war';a,b=81.84,83.35;P0=[(81.7,.9),(81.84,.1),(82.39,-.8),(82.66,.35),(83.07,-.35),(83.6,-1.2)]
    def xb(s,T):
        t=[p[0] for p in s.P0];i=max(np.searchsorted(t,T,side='right')-1,0);j=min(i+1,len(t)-1);return mix(s.P0[max(i-1,0)][1],s.P0[i][1],1-math.exp(-(T-t[i])/.10))
    def draw(s,T):
        w=s.w;s.quiet();x=float(s.xb(T));c=np.array([-.6,.3,1.6]);E=layers(c,2)+[half(x)];w.crush(E);u=T-[p[0] for p in s.P0 if p[0]<=T][-1];C=np.array([x-100,0,0.]);X=[lifting(w,layers(c,2),C,100.,.35,.30*math.exp(-u/.2)+.05,.05)];cam=WIDE(.10+.2*ss(81.8,83.5,T));w.lamps([]);w.loose(np.concatenate(X));w.commit();return cam
class Curl(Shot):
    """he makes himself small, all spines. it goes round him and does not touch"""
    name='curl';a,b=84.57,87.30;ex=1.25
    def draw(s,T):
        w=s.w;s.quiet();H_=strong(84.5,87.4,.9,.35);h=kick(T,H_,.10);P=Tr.sit(M0+[0,.0,0],.15+.02*math.sin(T*40)*h,squash=.76,spike=1.25+.35*h,open=max(.02,.35*(1-ss(84.7,85.0,T))),smile=-1,lean=.34,gaze=(0,-.8),hands=[(-.075,.13,.10),(.075,.13,.10)]);n=len([t for t in H_ if t<=T]);g=min((T-84.57)/2.35,1.);t=np.linspace(0,max(g,.02),140);a=1.1+t*2*math.pi*1.75;R=.245-.012*t;C=np.stack([M0[0]+R*np.sin(a),M0[1]+.03+.17*t+.016*np.sin(t*40),M0[2]+.03+R*np.cos(a)],1);tg=C[-1]-C[-3];v,f=w.vine.grow(C,.85,face=(-math.sin(a[-1])*.8+tg[0]*8,.5,-math.cos(a[-1])*.8+tg[2]*8),leaf=.070,gap=.060,seed=13,size=.85);w.thing(2,v,f);r=.30+.30*g+.06*h;E=layers(M0,1,fine=.8)+[healed(M0,r,.10)];w.crush(E+[]);k=ss(84.4,87.5,T);an=mix(-.35,.25,k);cam=look(M0+[math.sin(an)*.92,.56,math.cos(an)*.92],M0+[0,.10,.0],50,lens=.0016,focus=1.05);show(w,P,[lifting(w,layers(M0,1,fine=.8),M0,r,.10,.18*h+.03,.08)],glow=.5,lamp=.08,cam=cam,near=.3,wide=0.);w.commit();return cam
RINGV=lambda w,open_=.9,tip=None,face=None,op=1.:ring_vine(w,open_,tip,face,op)
CHEEK=(.060,.165,.051);NEXT=np.array([.058,.026,.050])       # where it touches him, and where the flower is then
def ring_vine(w,tip,face,op,seed=13,size=.74):
    """the ring round him, and its head reaching in to his face"""
    t=np.linspace(0,1,140);a=1.1+t*2*math.pi*2.08;R=.250-.02*np.array([ss(.9,1,x) for x in t]);C=np.stack([M0[0]+R*np.sin(a),M0[1]+.02+.035*t+.012*np.sin(t*40)+.11*np.array([ss(.88,1.02,x) for x in t]),M0[2]+.03+R*np.cos(a)],1);e=C[-1];d=C[-1]-C[-6];d/=np.linalg.norm(d);q=np.linspace(0,1,40)[1:,None];L=np.linalg.norm(tip-e);h0,h1=e+(d*[.2,1,.2]+[.25,.6,0])*L*.6,tip-np.asarray(face)/np.linalg.norm(face)*L*.40;B=e*(1-q)**3+3*h0*q*(1-q)**2+3*h1*q*q*(1-q)+tip*q**3;return w.vine.grow(np.concatenate([C,B]),op,face=face,leaf=.062,gap=.060,seed=seed,size=size)
class Peek(Shot):
    """one eye opens. it is still there"""
    name='peek';a,b=87.30,89.75
    def pose(s,T):up=ss(87.9,89.2,T);return Tr.sit(M0,.12,squash=mix(.78,.90,up),spike=mix(1.1,.5,up),open=mix(.02,1.05,ss(87.95,88.35,T)),smile=mix(-1,-.1,up),lean=mix(.32,.06,up),hands=[(-.085,mix(.13,.06,up),.10),(.085,mix(.13,.06,up),.10)])
    def tip(s,T):return M0+mix([.29,.31,.13],[.185,.235,.185],ss(87.3,89.6,T))+[0,.004*math.sin(T*2.4),0]
    def draw(s,T):
        w=s.w;s.quiet();P=s.pose(T);tp=s.tip(T);P.gaze=gazeto(P,tp,ss(88,88.4,T));v,f=ring_vine(w,tp,P.out(P.body((0,.19,.05)))-tp,1.);w.thing(2,v,f);E=layers(M0,1,fine=.8)+[healed(M0,.85,.10)];w.crush(E);k=ss(87.2,91.7,T);cam=look(M0+mix([-.22,.25,.90],[-.24,.225,.66],k),M0+mix([.05,.16,.05],[.045,.170,.06],k),44,lens=.0022,focus=mix(.80,.60,k),near=.42);show(w,P,glow=.5,lamp=.10);w.commit();return cam
class Touch(Peek):
    """he shuts his eyes. it leans in"""
    name='touch';a,b=89.75,91.66
    def draw(s,T):
        w=s.w;s.quiet();P=s.pose(T);c=ss(90.2,90.6,T);P.open=max(1.05*(1-c),.02);P.smile=-.1;P.squash=.90-.03*c;hd=P.out(P.body(CHEEK));q=ss(90.5,91.64,T);tp=mix(s.tip(T),hd+NEXT,q*q);P.gaze=gazeto(P,tp);v,f=ring_vine(w,tp,hd-tp+[0,-.01,0],1.);w.thing(2,v,f);w.crush(layers(M0,1,fine=.8)+[healed(M0,.85,.10)]);k=ss(87.2,91.7,T);cam=look(M0+mix([-.22,.25,.90],[-.24,.225,.66],k),M0+mix([.05,.16,.05],[.045,.170,.06],k),44,lens=.0022,focus=mix(.80,.60,k),near=.42);show(w,P,glow=.5,lamp=.10*(1-c));w.commit();return cam
# ---------------------------------------------------------------- 5. real
class Change(Peek):
    """where it touched him, he is not blocks any more"""
    name='change';a,b=91.66,96.02;HITS=[91.66,92.08,92.49,92.90,93.18,93.60,94.00,94.54,94.93,95.30,95.48];R=[.045,.060,.085,.095,.110,.120,.130,.142,.152,.160,.168]
    def step(s,T):return 95.66 if T>95.66 else T
    def parts(s,T):
        t,u,n=last(T,s.HITS);n=max(n,1);p=s.R[n-2] if n>1 else 0.;return p+(s.R[n-1]-p)*(1-math.exp(-u/.05)),u,n
    def draw(s,T):
        w=s.w;s.quiet();r,u,n=s.parts(T);h=math.exp(-u/.10);P=s.pose(91.);P.open=.02;P.smile=-.1;P.squash=.89+.03*h;P.tilt=.04*math.sin(T*23)*h;P.spike=.5+.5*h;hd=P.out(P.body(CHEEK));P.gaze=(0,0);nz=lambda x:.016*(np.sin(x@np.array([170.,130.,150.]))+np.sin(x@np.array([-90.,210.,120.])));keep=lambda x:np.linalg.norm(x-hd,axis=1)+nz(x)<r;w.thing(0,*w.real.pose(P,glow=.05,dew=0,keep=keep));B=Tr.blocks(P,UNIT,glow=.45);k=np.linalg.norm(B[:,:3]-hd,axis=1)+nz(B[:,:3])<r;Z=B[~k];d=np.linalg.norm(Z[:,:3]-hd,axis=1)-r;e=np.clip(1-d/.030,0,1);q=_dice[np.arange(len(Z))%200003];o=(Z[:,:3]-hd);o/=np.linalg.norm(o,axis=1,keepdims=True)+1e-6;Z[:,:3]+=o*(e*(.012+.05*h)*(.3+q[:,0]))[:,None];g=(q[:,1]<.10)&(e>.1);Z[g,15:18]=PAL[(q[g,2]*3.99).astype(int)]*(1.2*h+.15)
        tp=hd+NEXT*(1+.7*h);v,f=ring_vine(w,tp,hd-tp,1.);w.thing(2,v,f);w.loose(Z);w.lamps([(tuple(M0+[-.02,.30,.30]),.04,(.20+.32*h,.16+.23*h,.09+.11*h),0.),(tuple(hd+[.02,.01,.035]),.012,(.02+.05*h,.012+.03*h,.004+.01*h),0.)]);w.crush(layers(M0,1,fine=.8)+[healed(M0,.85+.03*n,.10)]);w.commit();k=ss(91.6,96,T);a=mix(-.36,-.02,k);z=mix(.66,.56,k);return look(M0+[math.sin(a)*z,.225,.05+math.cos(a)*z],M0+[.030,.165,.05],44,near=.2,lens=.0018,focus=z-.05,roll=2*math.sin(T*17)*h*(T<95.5))
class Burst(Peek):
    """and then none of him is"""
    name='burst';a,b=96.02,97.81;ex=1.10;HITS=[96.02,96.44]
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);n=max(n,1);op=ss(96.72,96.95,T);up=ss(96.95,97.4,T);P=Tr.sit(M0,.08,squash=.92+.06*math.exp(-u/.1)*(n>1),spike=.8,open=max(1.08*op,.02),smile=mix(-.1,1.,ss(97.3,97.6,T)),lean=.02,hands=[tuple(mix((-.085,.06,.10),(-.060,.108,.165),up)),tuple(mix((.085,.06,.10),(.060,.108,.165),up))]);P.gaze=(0,-.75*up*(1-ss(97.45,97.6,T)));hd=P.out(P.body(CHEEK));r=mix(.168,.235,1-math.exp(-u/.05)) if n==1 else 9.;nz=lambda x:.016*(np.sin(x@np.array([170.,130.,150.]))+np.sin(x@np.array([-90.,210.,120.])));keep=(lambda x:np.linalg.norm(x-hd,axis=1)+nz(x)<r) if n==1 else None;w.thing(0,*w.real.pose(P,glow=.05,dew=0 if n==1 else 40,keep=keep));Q=s.pose(91.);Q.open=.02;B=Tr.blocks(Q,UNIT,glow=.4);d=np.linalg.norm(B[:,:3]-hd,axis=1);B=B[d>(r if n==1 else .16)]
        if n>1:   # what is left of the blocks flies off him
            q=_dice[np.arange(len(B))%200003];o=B[:,:3]-(M0+[0,.12,0]);o/=np.linalg.norm(o,axis=1,keepdims=True)+1e-6;v_=u*(.9+1.6*q[:,:1])*np.exp(-u*1.1);B[:,:3]+=o*v_+np.stack([(q[:,1]-.5)*u*.3,.55*u-.5*u*u+q[:,2]*.2*u,(q[:,3]-.5)*u*.3],1);sc=np.clip(1-u/1.15,0,1)[None]*np.ones((len(B),1)) if np.isscalar(u) else 1;B[:,3:12]*=max(1-u/1.15,0);g=q[:,4]<.14;B[g,12:15]=PAL[(q[g,5]*3.99).astype(int)];B[g,15:18]=B[g,12:15]*1.4;B=B[:0] if u>1.1 else B
        tp=hd+mix(NEXT,[.155,.10,.06],ss(96.0,96.7,T));v,f=ring_vine(w,tp,hd-tp,1.);w.thing(2,v,f);cam=look(M0+[.03*math.sin(T),.24,mix(.62,.86,ss(96,96.8,T))],M0+[.02,.155,.05],46,lens=.0018,near=.2,focus=mix(.55,.78,ss(96,96.8,T)));w.loose(clear(B,cam,hd,0.,.25) if len(B) else None);fl_=(1.6*math.exp(-u/.35)+.35) if n>1 else 0.;w.lamps([(tuple(M0+[-.10,.42,.42]),.08,(.42+.62*fl_,.35+.50*fl_,.27+.36*fl_),0.)]);w.crush(layers(M0,1,fine=.8)+[healed(M0,1.0+.5*u*(n>1),.12)]);w.commit();return cam
class Heal(Shot):
    """it goes out from him over the whole Hollow, and the blocks let go and rise"""
    name='heal';a,b=97.81,101.08;ex=1.14;HITS=[97.81,98.62,99.17,99.85,100.40,100.80];R=[1.0,1.7,2.4,3.3,4.6,7.5,16.]
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);n=max(n,1);r=mix(s.R[n-1],s.R[n],1-math.exp(-u/.16));c=M0;E=layers(np.array([-.6,.3,1.6]),2);w.crush(E+[healed(c,r,.2)]);X=lifting(w,E,c,r,.40+.10*r,1.3,.07);P=Tr.hop(min(u/.42,1),M0,.05,high=.10,open=1.1,smile=1.) if u<.42 else Tr.Pose(at=M0,yaw=.05,smile=1.,open=1.05);w.thing(0,*w.real.pose(P,dew=0));cam=WIDE(1.05-.35*ss(97.6,101.3,T));w.loose(X[np.linalg.norm(X[:,:3]-cam[:3],axis=1)>.7] if len(X) else None);w.lamps([]);w.commit();return cam
class Green(Shot):
    """from above, the last of the blocks run off the edges"""
    name='green';a,b=101.08,102.49;ex=1.2;HITS=[101.08,101.76,102.03];R=[.5,1.0,1.9,3.4]
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);n=max(n,1);r=mix(s.R[n-1],s.R[n],1-math.exp(-u/.18));c=np.array([-.42,0,1.80]);E=layers(c,1);w.crush(E+[healed(c,r,.12)]);X=lifting(w,E,c,r,.22+.10*r,.9,.10);a=(T-101)*5;P=Tr.walk((T-101)*3.6,gd(-.42+.12*math.sin(a),1.85+.12*math.cos(a)),a+1.57,stride=.16,run=.8,smile=1);w.thing(0,*w.real.pose(P,dew=0));k=ss(101,102.6,T);cam=TOP((-.35,1.88),mix(2.1,2.9,k),64,.4-.7*k);w.loose(X[np.linalg.norm(X[:,:3]-cam[:3],axis=1)>.5] if len(X) else None);w.lamps([]);w.commit();return cam
class Mend(Shot):
    """the moth. this time his hands make it whole"""
    name='mend';a,b=102.49,103.67;ON=[102.62,102.76,102.89,103.03,103.17];UP=103.26
    def draw(s,T):
        w=s.w;s.quiet();n=last(T,s.ON)[2];P=Tr.sit(M0,.06,squash=.92,open=1.1,smile=mix(.0,1.,ss(103.1,103.4,T)),hands=[(-.066,.088,.150),(.066,.088,.150)],spike=.55);c=P.out((0,.125,.172));v_=max(T-s.UP,0);c=c+[.05*v_,.55*v_*v_+.10*v_,.02*v_];P.gaze=gazeto(P,c);w.thing(0,*w.real.pose(P,dew=40));g_=ss(103.17,103.5,T);fw,up=mix((.55,.55,-.25),(.1,.9,-.3),g_),(-.05,.45,.85);fl=.16+.1*math.sin(T*3) if T<103.17 else flap(T);order=['body','fl','fr','hl','hr'];ok=set(order[:n]);M=w.moth;import moth as mo;R=mo.frame(fw,up);V,F,b=[],[],0
        for role,v,nn,cc,uu,f,m in M.part:
            if role not in ok:continue
            A=R@M._turn(role,fl);o=np.zeros((len(v),12),np.float32);o[:,:3]=v@A.T*1.5+c;o[:,3:6]=nn@A.T;o[:,6:9]=cc;o[:,9:11]=uu;o[:,11]=100+m;V.append(o);F.append(f+b);b+=len(v)
        if V:w.thing(1,np.concatenate(V),np.concatenate(F).astype(np.uint32))
        keep=M.dots;M.dots=[d for d in keep if d[0] not in ok];w.loose(M.blocks(c,fw,up,fl,1.5,u=.0062,glow=.12) if M.dots else None);M.dots=keep;w.crush([]);w.lamps([(tuple(M0+[-.16,.42,.46]),.08,(.30,.26,.22),0.)]);w.commit();k=ss(102.3,103.8,T);return look(M0+mix([-.08,.26,.66],[-.04,.25,.72],k),M0+[.0,mix(.150,.20,ss(103.2,103.7,T)),.08],42,lens=.0028,focus=.52)
class Dance(Hops):
    """he jumps, and nothing breaks"""
    name='dance';a,b=108.57,110.50;ex=1.12;L=[108.57,109.0,109.53,109.94,110.50,111.0]
    def draw(s,T):
        w=s.w;s.quiet();i,u=s.where(T);st=.14;p,y=s.way.at(i*st);q,_=s.way.at((i+1)*st);P=Tr.hop(u,p,y+.35*math.sin(i*2.),high=.20,open=1.1,smile=1.);P.at=P.at+(q-p)*np.clip((u-.22)/.56,0,1);m=flutter(T,P.at+[.16,.36,.10],.035);P.gaze=gazeto(P,m);w.thing(0,*w.real.pose(P,dew=0));dr=flutter(T+.05,P.at+[.16,.36,.10],.035)-m;w.thing(1,*w.moth.real(m,dr+[.01,0,.01],(0,1,.2),flap(T),1.2));w.crush([]);e=s.way.at((T-108.57)*.26+1.0)[0];w.loose(None);cam=look((e[0]+.06,e[1]+.27,e[2]),P.at*[1,0,1]+[0,.26,0],56,roll=2*math.sin(T*2.3));w.lamps([(tuple(P.at+[-.35,.55,.75]),.12,(1.05,.90,.78),0.)]);w.commit();return cam
def garden(w,g=1.):
    """honeysuckle everywhere"""
    V,F,b=[],[],0
    for i,(x,z,h,dx,dz) in enumerate([(-.98,1.98,.55,.10,.10),(-.18,1.30,.62,-.05,.12),(.30,2.30,.50,-.12,.10),(-.72,2.42,.40,.06,.12),(-1.25,1.05,.75,.05,.15),(.95,.55,.70,-.12,.10),(1.75,1.15,.80,.05,.12),(.45,.35,.60,.06,.10)]):
        c=gd(x,z,-.02);t=np.linspace(0,g,70);a=i*1.7;C=np.stack([c[0]+dx*t*t+.045*np.sin(t*8+a),c[1]+h*t,c[2]+dz*t*t+.04*np.cos(t*7+a)],1);v,f=w.vine.grow(C,ss(.75,1,g),face=(dx*3,.45,.9),leaf=.095,gap=.075,r=.007,seed=20+i);V.append(v);F.append(f+b);b+=len(v)
    return np.concatenate(V),np.concatenate(F).astype(np.uint32)
class Crane(Shot):
    """everything is in flower. the last blocks go up like sparks"""
    name='crane';a,b=110.50,113.36
    def setup(s):r=np.random.default_rng(5);n=700;s.p=r.uniform([-3,0,-2.5],[2.6,2.4,3.6],(n,3));s.q=r.random((n,8)).astype(np.float32)
    def sparks(s,T,g=1.):n=len(s.p);C=np.zeros((n,10),np.float32);C[:,:3]=s.p;C[:,1]=(s.p[:,1]+(.25+.45*s.q[:,0])*(T-110))%2.4;C[:,0]+=.08*np.sin(T+s.q[:,1]*6);c=np.array([[1.,.55,.16],[1.,.75,.35],[.55,.20,.95],[.15,.85,.75]])[(s.q[:,3]*3.99).astype(int)];C[:,3:6]=c;C[:,9]=.4;x=tumble(C,np.full(n,.6),s.q,UNIT*.9,0.,0.);x[:,15:18]=c*2.2;x[:,3:12]*=np.clip(1.3-C[:,1:2]/2.0,0,1);return x
    def draw(s,T):
        w=s.w;s.quiet();w.crush([]);g=ss(110.4,112.4,T);v,f=garden(w,max(g,.03));w.thing(2,v,f);u=(T*1.9)%1;P=Tr.hop(u,M0,.1*math.sin(T*2),high=.12,open=1.1,smile=1.);w.thing(0,*w.real.pose(P,dew=0));w.thing(1,*w.moth.real(flutter(T,M0+[.10,.55,.15],.06),(math.cos(T*2),.1,math.sin(T*2)),(0,1,0),flap(T),1.3));w.loose(s.sparks(T));w.lamps([(tuple(M0+[-.05,.75,.75]),.12,(.95,.82,.66),0.)]);w.commit();k=ss(110.2,113.8,T);return look(mix((-.38,.42,3.05),(.13,1.45,4.45),k),mix((-.42,.28,1.7),(-.48,.60,-.40),k),mix(56,74,k))
class Portrait(Crane):
    """he holds the flower. it stays a flower"""
    name='portrait';a,b=116.64,121.48
    def draw(s,T):
        w=s.w;s.quiet();w.crush([]);l=ss(118.0,118.9,T);bl=lambda t:ss(t,t+.07,T)*(1-ss(t+.10,t+.20,T));B=max(bl(117.5),bl(119.9),bl(120.25));F_=M0+[.155,.215,.150];P=Tr.sit(M0+[0,0,0],.14,squash=.92+.008*math.sin(T*2.2),spike=.6,open=1.05*(1-.98*B),smile=1.,hands=[(-.095,.055,.105),(.10,.165,.170)],tilt=.05*ss(118.8,119.6,T));n=P.out(P.body((0,.158,.083)));m=n+mix([.30,.26,.10],[0,0,0],l)+(1-l)*.02*np.array([math.sin(T*9),math.cos(T*11),0]);P.gaze=tuple(mix(gazeto(P,F_,.9),gazeto(P,n+[0,.02,.03],.95),ss(118.6,118.9,T)));w.thing(0,*w.real.pose(P,dew=46));w.thing(1,*w.moth.real(m,(0,1,-.10),(0,.10,1),flap(T) if l<.99 else .95+.38*math.sin((T-118.9)*2.6),1.));C=np.stack([mix(M0[0]+.17,F_[0],q)+.05*math.sin(q*3.1) for q in np.linspace(0,1,50)]);q=np.linspace(0,1,50);C=np.stack([C,M0[1]-.01+(F_[1]-M0[1]+.01)*np.sin(q*1.5)/math.sin(1.5),M0[2]-.10+(F_[2]-M0[2]+.10)*q],1);v,f=w.vine.grow(C,1.,face=(-.35,.45,.80),leaf=.070,gap=.06,seed=31,size=.95);w.thing(2,v,f);x=s.sparks(T);cam=look(M0+mix([-.10,.24,.98],[-.03,.225,.80],ss(116,122,T)),M0+mix([.05,.165,.02],[.03,.165,.03],ss(116,122,T)),44,lens=.0022,focus=mix(.90,.72,ss(116,122,T)),near=.36);x=x[np.linalg.norm(x[:,:3]-cam[:3],axis=1)>.45];w.loose(x[:int(len(x)*(1-ss(116,120,T)))+1]);w.lamps([(tuple(M0+[-.33,.55,.95]),.10,(.62,.55,.56),0.)]);w.commit();return cam
class Last(Crane):
    """he kept one"""
    name='last';a,b=121.48,124.64
    def draw(s,T):
        w=s.w;s.quiet();w.crush([]);P=Tr.sit(M0,.10,squash=.92,spike=.55,open=1.05*(1-.98*ss(123.0,123.08,T)*(1-ss(123.12,123.25,T))),smile=1.,hands=[(-.062,.112,.150),(.062,.112,.150)]);c=P.out((0,.138,.172));P.gaze=gazeto(P,c);w.thing(0,*w.real.pose(P,dew=46));a=(T-121)*.9;C=np.zeros((1,10),np.float32);C[0,:3]=c+[0,.004*math.sin(T*2.5),0];q=np.zeros((1,8),np.float32)+.5;x=np.zeros((1,20),np.float32);R=Tr.rot(a,.35);h=.0085;x[0,:3]=C[0,:3];x[0,3:6]=R[:,0]*h;x[0,6:9]=R[:,1]*h;x[0,9:12]=R[:,2]*h;x[0,12:15]=PAL[0];x[0,15:18]=PAL[0]*(1.1+.3*math.sin(T*4));x[0,18]=.15;w.loose(x);w.lamps([(tuple(M0+[-.20,.45,.70]),.08,(.24,.21,.21),0.),(tuple(c+[0,.022,.0]),.012,(.0006,.012,.011),0.)]);w.commit();k=ss(121.2,124.8,T);s.ex=.95*(1-ss(123.3,124.4,T));return look(M0+mix([-.07,.29,.60],[-.03,.25,.44],k),M0+mix([0,.160,.09],[0,.150,.12],k),42,lens=.0028,focus=mix(.44,.30,k))
ALL=[Bloom,Wide,Eyes,Bite,Tracks,Print,Cap,Stream,Crystal,Dark,Run,Above,Zone,Stutter,Fall,Born,Roar,Reach,Sad,Hello,Follow,Hops,Circles,Leap,Boulder,Nose,Turn,Grow,Giant,Memory,Ash,Hands,Sprout,Scoot,Trail,Chase,Hide,Face,Show,War,Curl,Peek,Touch,Change,Burst,Heal,Green,Mend,Dance,Crane,Portrait,Last]
from skyline import TOWER
ALL=sorted(ALL+TOWER,key=lambda S:S.a)
