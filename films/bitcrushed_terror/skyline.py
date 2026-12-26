"""the shots of the Honeysuckle Tower. another place, 245 metres tall, so it is drawn by itself (python3 film.py go tower)"""
from kit import *;from kit import _dice
RED={0:(1.05,.28,.14),1:(.42,.22,.32)}
def tone(w,G,k=1.):
    for i,c in G.items():w.gain(i,tuple(mix((1,1,1),c,k)))
class T_(Shot):
    place='tower';ex=.80
    def quiet(s):
        w=s.w;W[0]=w;w.crush([]);w.loose(None);w.lamps([]);w.thing(0);[w.gain(i,1.) for i in range(8)];w.gain(2,.45);w.S.skyglow=.10
C0=np.array([0.,20.,0.])
class Kaiju(T_):
    """as big as the Tower"""
    name='kaiju';a,b=57.15,58.93;HITS=[57.15,57.43,58.11]
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);h=math.exp(-u/.18);tone(w,RED);w.crush(layers(C0,2+max(n-1,0)//2));w.S.skyglow=.35;P=Tr.Pose(at=(118.,-6,96.),yaw=-.55+.05*math.sin(T*3),size=560.,jaw=.35+.65*h,smile=-1,spike=1.05+.35*h,seed=int(T*6),hands=[(-.21,.20+.05*h,.02),(.18,.10,.12)],squash=1-.06*math.exp(-u/.07),lean=.05*h);o=Tr.blocks(P,4.,glow=.42);w.loose(o);w.lamps([(p,.03*560,np.array(c)*560**2*.22,.0) for p,r,c,_ in Tr.lamps(P,.5+.6*h)]);w.commit();k=ss(57,59,T);return look((-70+12*k,26,400-22*k),(34,112,0),70,roll=2.2*math.sin(T*11)*h)
class Slam(T_):
    """both fists"""
    name='slam';a,b=60.56,62.20;HIT=61.12
    def draw(s,T):
        w=s.w;s.quiet();u=T-s.HIT;tone(w,RED);w.S.skyglow=.35;g=ss(60.5,61.02,T);d=ss(61.05,61.12,T);P=Tr.Pose(at=(118.,-6,96.),yaw=-.50,size=560.,jaw=1.,smile=-1,spike=1.2+.5*d,seed=int(T*8),hands=[tuple(mix(mix((-.21,.20,.02),(-.15,.42,.06),g),(-.14,.02,.17),d)),tuple(mix(mix((.18,.10,.12),(.15,.42,.06),g),(.14,.02,.17),d))],lean=mix(-.12*g,.30,d),squash=mix(1+.08*g,.86,d),lift=0);c=np.array([95.,0,170.])
        if u<0:w.crush(layers(C0,3));X=[]
        else:
            lev=3+min(int(u/.16)+1,4);r=30+u*1150;E=layers(c,min(lev,6),r)+[[e[0],e[1],max(e[2],0.),*e[3:]] for e in layers(C0,3)];w.crush([e for e in layers(C0,3)]+[[c,r,0,5,8.,0.]]+([[c,max(r-260,1),0,6,16.,0.]] if r>280 else [])+([[c,max(r-560,1),0,7,32.,0.]] if r>600 else []));X=[hopping(w,[[c,1e4,0,5,8.,0]],c,r,46.,42*math.exp(-u/.5),.03)]
        w.loose(np.concatenate([Tr.blocks(P,4.,glow=.42)]+[x for x in X if len(x)]));w.lamps([(p,.03*560,np.array(q)*560**2*.22,.0) for p,r,q,_ in Tr.lamps(P,.7)]);w.commit();s.ex=.80*(1-ss(61.55,62.12,T));h=math.exp(-max(u,0)/.25) if u>0 else 0;return look((-52,24,372),(30,104,0),72,roll=3*math.sin(T*13)*h)
class Line(T_):
    """the same war, a thousand times bigger"""
    name='line';a,b=83.35,84.57;P0=[(83.2,40.),(83.35,-46.),(83.75,26.),(84.03,-14.),(84.4,8.)]
    def draw(s,T):
        w=s.w;s.quiet();t=[p[0] for p in s.P0];i=max(np.searchsorted(t,T,side='right')-1,0);u=T-t[i];x=float(mix(s.P0[max(i-1,0)][1],s.P0[i][1],1-math.exp(-u/.10)));E=layers(C0,3);R=3000.;w.crush(E+[healed((x-R,0,0),R,2.)]);o=lifting(w,E,np.array([x-R,0,0.]),R,9.,30*math.exp(-u/.2)+4,.05);w.loose(o if len(o) else None);w.commit();k=ss(83.2,84.8,T);return look((0,mix(60,75,k),mix(400,372,k)),(0,124,0),58)
class Climb(T_):
    """it reaches the Tower, and goes up it"""
    name='climb';a,b=103.67,106.40;HITS=[103.67,104.21,104.76,105.17,105.58];R=[40.,95.,130.,165.,205.,268.]
    def step(s,T):return min(T,106.06)
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);n=max(n,1);r=float(mix(s.R[n-1],s.R[n],1-math.exp(-u/.16)));c=np.array([0,-12.,60.]);E=layers(C0,2);w.crush(E+[healed(c,r,3.)]);o=lifting(w,E,c,r,16+.08*r,60.,.08);w.loose(o if len(o) else None);k=ss(103.4,106.6,T);w.gain(2,.45+.5*math.exp(-u/.15));w.commit();return look((mix(-60,-20,k),mix(10,46,k),mix(330,300,k)),(0,mix(80,150,k),0),mix(70,62,k))
class Skull(T_):
    """the last blocks leave the horns"""
    name='skull';a,b=106.40,108.57;HITS=[106.40,106.95,107.36,107.77,108.17];R=[52.,62.,74.,88.,104.,150.]
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);n=max(n,1);r=float(mix(s.R[n-1],s.R[n],1-math.exp(-u/.14)));c=np.array([0,150.,20.]);E=layers(C0,2);w.crush(E+[healed(c,r,2.)]);o=lifting(w,E,c,r,14.,46.,.10);w.loose(o if len(o) else None);w.gain(2,.5+1.1*math.exp(-u/.15));w.commit();k=ss(106.2,108.8,T);a=mix(-.35,.12,k);d=mix(165,140,k);return look((math.sin(a)*d,mix(178,206,k),math.cos(a)*d),(0,mix(186,198,k),0),66)
class Sunrise(T_):
    """morning. the last blocks go up past the horns like sparks"""
    name='sunrise';a,b=113.36,116.64
    def setup(s):r=np.random.default_rng(9);n=900;s.p=r.uniform([-190,0,-60],[190,280,330],(n,3));s.q=r.random((n,8)).astype(np.float32)
    def draw(s,T):
        w=s.w;s.quiet();k=ss(112.6,117.4,T);w.gain(0,(1.22,1.02,.84));n=len(s.p);C=np.zeros((n,10),np.float32);C[:,:3]=s.p;C[:,1]=(s.p[:,1]+(16+22*s.q[:,0])*(T-110))%290;C[:,0]+=5*np.sin(T*.8+s.q[:,1]*6);c=np.array([[1.,.55,.16],[1.,.78,.38],[.55,.20,.95],[.15,.85,.75]])[(s.q[:,3]*3.99).astype(int)];C[:,3:6]=c;C[:,9]=.4;x=tumble(C,np.full(n,.6),s.q,1.1,0.,0.);x[:,15:18]=c*1.6;cam=look((mix(74,8,k),mix(48,132,k),mix(410,345,k)),(0,mix(104,150,k),0),mix(62,58,k));w.loose(x[np.linalg.norm(x[:,:3]-cam[:3],axis=1)>45]);w.commit();return cam
TOWER=[Kaiju,Slam,Line,Climb,Skull,Sunrise]
