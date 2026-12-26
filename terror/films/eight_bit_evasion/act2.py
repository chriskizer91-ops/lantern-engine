"""act 2, wood A, low orange evening sun. 23.94 to 47.95. the fallen log. he thinks a hole cannot climb. the two of them really look at each other. the bottomless dark, and the fox cub."""
from kit8 import *
from kit8 import _h,show as _show,bumps as _bumps
import copy
from terror import claws as clawtips
# ---------------------------------------------------------------- shelf mushrooms: broad half discs that grow out of the log and give when he lands on them
_no=pit._noise(91);_n2=pit._noise(92)
def shelf(wide=.30,deep=.23,seed=0.,nr=46,na=84):
    """one shelf. its hinge is the origin (inside the bark), it grows toward +z, its top is y=0 where he sits"""
    th=np.linspace(-np.pi/2-.12,np.pi/2+.12,na);r=np.linspace(0,1,nr);T_,R_=np.meshgrid(th,r,indexing='ij');wob=1+.050*np.sin(T_*4+seed)+.030*np.sin(T_*9+seed*2.7)+.012*np.sin(T_*23+seed*5);e=1+(wob-1)*R_**2;x=np.sin(T_)*wide/2*R_*e;z=np.cos(T_)*deep*R_*e
    wave=.0075*np.sin(T_*5+seed*1.7)*R_**3;top=.030*(1-R_)**2.2+wave+.0016*np.sin(R_*34+1.2*np.sin(T_*3+seed))*R_-.010*np.clip((R_-.93)/.07,0,1)**2;bot=wave-.012-.050*(1-R_)**1.15+.006*np.clip((R_-.93)/.07,0,1)**2;V,F=[],[];b=0
    for y,up in((top,1),(bot,-1)):
        P=np.stack([x,y,z],-1);du=np.gradient(P,axis=0)+1e-7;dv=np.gradient(P,axis=1);N=np.cross(du,dv);N[:,0]=[0,up,0];N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9;N*=np.sign(N[...,1:2]+1e-6)*up;N[:,-1]=N[:,-1]*.35+np.stack([np.sin(th),0*th,np.cos(th)],1)*.9;N/=np.linalg.norm(N,axis=-1,keepdims=True)
        q=R_+.035*(_no(T_*1.3+seed*3+9,R_*5+4)-.5)+.02*np.sin(T_*7+seed);g=_n2(x*160+40,z*160+40)[...,None]
        if up>0:
            st=[0,.22,.38,.46,.60,.68,.80,.875,.93,1.1];cl=A([(.09,.034,.013),(.15,.055,.018),(.25,.090,.024),(.17,.060,.017),(.33,.13,.031),(.23,.082,.020),(.39,.165,.040),(.42,.21,.062),(.56,.43,.26),(.60,.49,.33)])
        else:st=[0,.4,.9,1.1];cl=A([(.30,.16,.07),(.48,.31,.15),(.62,.45,.26),(.66,.54,.36)])
        col=np.stack([np.interp(q,st,cl[:,k]) for k in range(3)],-1)*(.78+.44*g);o=np.zeros((na*nr,12),np.float32);o[:,:3]=P.reshape(-1,3);o[:,3:6]=N.reshape(-1,3);o[:,6:9]=col.reshape(-1,3);o[:,9]=.62 if up>0 else .8;i=(np.arange(na-1)[:,None]*nr+np.arange(nr-1)[None]).ravel();V.append(o);F.append(np.concatenate([np.stack([i,i+1,i+nr],1),np.stack([i+1,i+nr+1,i+nr],1)])+b);b+=len(o)
    i=(np.arange(na-1)*nr+nr-1);j=i+na*nr;F.append(np.concatenate([np.stack([i,j,i+nr],1),np.stack([j,j+nr,i+nr],1)]));return np.concatenate(V),np.concatenate(F).astype(np.uint32)
class Shelf:
    def __init__(s,w,x,y,wide=.30,deep=.23,seed=0.,yaw=0.,inn=.045,tip=0.):
        X=np.linspace(x-wide*.3,x+wide*.3,7);o=w.probe([(a,y+b,2.2) for a in X for b in(-.03,0.,.03)],(0,0,-1));z=o[:,2][(o[:,2]>.05)&(o[:,2]<.75)];s.z=float(np.median(z)) if len(z) else .5;s.o=A([x,y,s.z-inn]);s.m=shelf(wide,deep+inn,seed);s.deep=deep+inn;s.wide=wide;s.yaw=yaw;s.tip=tip
    def R(s,dip=0.):return rot(s.yaw,s.tip+dip,0)
    def at(s,dip=0.,d=None,u=0.):
        """a place on its top. d: how far from the hinge, u: to the side"""
        d=s.deep-.105 if d is None else d;return s.o+s.R(dip)@A([u,.0035,d])
    def rim(s,dip=0.,u=0.):
        """the very edge of its top, u metres to the side"""
        v=s.m[0][:84*46,:3].reshape(84,46,3)[8:-8,-1];k=np.argsort(v[:,0]);return s.o+A([0,0,.055*ss(.35,.95,dip)])+s.R(dip)@A([u,np.interp(u,v[k,0],v[k,1]),np.interp(u,v[k,0],v[k,2])])
    def mesh(s,dip=0.):return moved(s.m,s.o+A([0,0,.055*ss(.35,.95,dip)]),s.R(dip))
def gong(T,t,amp=.20,f=3.6,down=.22):
    """a shelf that has been struck: starts from rest, swings, dies away"""
    d=T-t;return amp*math.exp(-d/down)*math.sin(2*math.pi*f*d) if d>0 else 0.
def flap(T,t,far=1.05):
    """a shelf that gives way: falls open like a trapdoor and dangles"""
    d=T-t
    if d<=0:return 0.
    k=min(d/.17,1);b=ss(.20,.55,d);return far*(k**1.8*(1-.72*b)+(.26*math.exp(-(d-.20)/.40)*math.sin(2*math.pi*2.3*(d-.20)) if d>.20 else 0))
SHELVES=dict(S0=(-.34,1.20,.28,.21,1.),A=(-.05,1.36,.27,.21,2.),B=(.22,1.53,.29,.21,3.),C=(.42,1.47,.27,.21,4.),D=(.63,1.39,.40,.25,5.),E=(.94,1.23,.36,.23,6.),F=(.61,1.065,.34,.23,7.),
             G=(.12,.82,.26,.20,8.),H=(-.19,1.01,.26,.20,9.),I=(-.50,1.21,.27,.20,10.),J=(-.82,1.42,.36,.24,11.))
def blade(w,fr,j):
    """where the points of one of the three blades of his friend are (the same sums as friend.py)"""
    q=dict(droop=(0,0,0),wag=0.,at=(1.22,-.80),fall=None,T=0.,half=.18,yaw=0.);q.update(fr);h=w.fr.frame(q['x'],q['z'],q['yaw'],q['half'],.05);hx=h['x']/q['half'];hz=h['z']/q['half'];Y=h['up'];root=h['c']+h['x']*q['at'][0]+h['z']*q['at'][1];root=A([root[0],w.y(root[0],root[2]),root[2]]);fl=A(q['fall'],float) if q['fall'] is not None else hx*(.75 if q['at'][0]>=0 else -.75)-hz*.35*(1 if q['at'][1]<0 else -1);fl=fl-Y*(fl@Y);fl/=np.linalg.norm(fl);sd=np.cross(Y,fl);dx,ln,wd,az=((-1.,.165,.0125,-.25),(.0,.205,.0145,.05),(1.,.175,.0130,.30))[j];p=root+hx*dx*.044-Y*.012+hz*.012*(j%2);d=float(q['droop'][j]);wg=q['wag']*(.8+.2*dx)+.045*math.sin(q['T']*1.7+j*1.3);o=[p]
    for k in range(1,15):u=k/14;v=Y*math.cos((.10+.05*j)*u+d*(.35+2.35*u**.75))+fl*math.sin((.10+.05*j)*u+d*(.35+2.35*u**.75))+sd*math.sin(wg*(.25+u))*.9+hx*math.sin(az*u)*.35;o.append(o[-1]+v/np.linalg.norm(v)*ln/14)
    return A(o)
def grip(d,yaw,place,hand=1,both=False,T=0.):
    """he hangs in the air from his own hand: the wrist stays at the place, everything else hangs below it"""
    P=posed(d,(0,0,0),yaw);h=(A(d['hands'][0])+A(d['hands'][1]))/2 if both else A(d['hands'][hand]);P.at=P.at+A(place,float)-P.out(h);return P
def clear(rows,cam_,P,r=.050):
    """flying bits shrink away where they would pass in front of his eyes"""
    if not len(rows):return rows
    e=A(cam_[:3],float);k=np.ones(len(rows))
    for E in EYE:q=P.out(P.body(E));L=np.linalg.norm(q-e);d=(q-e)/L;v=rows[:,:3]-e;t=np.clip(v@d,0,L);m=np.linalg.norm(v-t[:,None]*d,axis=1)/(.25+.75*t/L);k=np.minimum(k,ss_(r*.8,r*1.8,m))
    o=rows.copy();o[:,3:12]*=k[:,None];return o[k>.02]
def weed(x,z,a,b):
    """plants and stones that stand in this square of ground stay out of the picture (a hole far below the ground: only its shadow on the map counts). a, b: half its size"""
    return dict(c=(x,-9.,z),x=(a,0,0),y=(0,.01,0),z=(0,0,b),top=.001,cubetop=.001)
def fall(T,t,down=.12):
    """1 on the hit, then fades, like the kit's. but it swells over the pictures around the hit: he never changes shape from one picture to the next"""
    return float(ss(t-.050,t+.045,T)*math.exp(-max(T-t-.045,0)/down))
def bumps(T,times,pts,up=.055,cat=.0):
    p,i,u,h=_bumps(T,times,pts,up,cat);return p,i,u,max(fall(T,t,.075) for t in times)
def between(P,Q,u):
    """a pose on the way from P to Q"""
    if u<=0:return P
    if u>=1:return Q
    o=copy.deepcopy(P)
    for k in('at','yaw','lean','tilt','squash','open','jaw','spike','lift','smile'):setattr(o,k,mix(getattr(P,k),getattr(Q,k),u))
    o.gaze=tuple(mix(A(P.gaze,float),A(Q.gaze,float),u));o.hands=[mix(a,b,u) for a,b in zip(P.hands,Q.hands)];o.feet=[mix(a,b,u) for a,b in zip(P.feet,Q.feet)];o.R=rot(o.yaw)*o.size;o.B=rot(0,o.lean,o.tilt);return o
def live(d,T,much=1.,blinks=()):
    """alive(), but he blinks when we say so, never in the middle of a look that matters"""
    q=alive({**d,'open':.4},T,much);q['open']=d['open']*(1-.95*max([math.exp(-((T-t)/.050)**2) for t in blinks],default=0.));return q
def dry(v,f,y=.155):
    """deep earth as plain dry clay: the painter makes earth lower than 10 cm wet and shiny, which is meant for the brook"""
    v=np.array(v,np.float32);f=np.asarray(f).astype(np.int64);low=v[:,1]<y+.03*(_no(v[:,0]*7+v[:,2]*3,v[:,2]*8+4)-.5);soil=v[:,11]>=99.5;m=low&soil
    if not m.any():return v,f.astype(np.uint32)
    q=m[f];mix_=q.any(1)&~q.all(1);u,k=np.unique(f[mix_],return_inverse=True);c=v[u].copy();n=len(v);g=f.copy();g[mix_]=k.reshape(-1,3)+n;v=np.concatenate([v,c]);m=np.concatenate([m,np.ones(len(c),bool)])      # where dry meets normal the corners are doubled, or the edge would glow
    v[m,6:9]*=[.105,.080,.066];v[m,9]=.85;v[m,10]=0;v[m,11]=0;return v,g.astype(np.uint32)
class Dry(Friend):
    def pose(s,*a,black=0.,**k):
        """black: the earth gets darker with depth, down to nothing (metres until it is a third)"""
        v,f,c=super().pose(*a,**k);v,f=dry(v,f) if len(v) else (v,f)
        if black:q=np.maximum(s.h['c'][1]-v[:,1]-.03,0);v[:,6:9]*=np.exp(-q/black)[:,None]
        return v,f,c
def show(w,*a,**k):
    """the kit's show, with dry earth in the hole. only while this act draws: the other acts share the same wood and keep their own"""
    o=w.fr
    if not isinstance(o,Dry):
        if not hasattr(w,'fr_dry'):w.fr_dry=Dry(w.y)
        w.fr=w.fr_dry
    try:return _show(w,*a,**k)
    finally:w.fr=o
class A2(Shot):
    wood,light='A','low'
    LIT=[((.05,1.75),.0,.45),((.9,.6),.55,.6),((.55,.95),.0,.36)]
    def setup(s):
        w=s.w
        if not hasattr(w,'act2'):w.act2={k:Shelf(w,*v) for k,v in SHELVES.items()}
        s.S=w.act2
    def far(s,**dip):return [join([q.mesh(dip.get(k,0.)) for k,q in s.S.items()])]
    def g(s,x,z):return A([x,s.w.y(x,z),z])
    def sun(s,x,y,z,r):return ((x,z),y-s.w.y(x,z),r)
DANGLE=P_(squash=.88,lift=-.024,feet=_h(.066,-.028,.128),hands=_h(.128,.012,.062),lean=.02,spike=.65)       # sits on a rim, feet hanging over
def hopping(T,times,pts,up=.06):
    p,i,u,h=bumps(T,times,pts,up);k=math.sin(math.pi*min(max(u,0),1)) if 0<=i<len(times)-1 else 0.;d={n:_mixn(STAND[n],UP[n],k*.85) for n in STAND};d['squash']=d['squash']*(1-.24*h);d['smile']=1.;return p,i,u,h,d
def _mixn(a,b,k):o=A(a,float)*(1-k)+A(b,float)*k;return float(o) if o.ndim==0 else o
HOLE2=(.60,.88)                                    # his friend, right below the shelves D E F
# ---------------------------------------------------------------- the shots
class shelves(A2):
    """a hole cannot climb, he thinks. two shelf mushrooms up, two down, and every one swings like a gong key"""
    name,a,b='shelves',23.94,24.94
    N=(23.94,24.15,24.32,24.47,24.65);K='S0 A B C D'.split()
    def dips(s,T):
        o={}
        for k,t,e in zip(s.K,s.N,(*s.N[1:],99)):o[k]=gong(T,t,.24)+.07*ss(t,t+.05,T)*(1-ss(e-.05,e,T))+(.10*gong(T,e-.03,-1.,3.6,.18) if e<90 else 0)
        return o
    def draw(s,T):
        w=s.w;D=s.dips(T);pts=[s.S[k].at(D[k]) for k in s.K];p,i,u,h,d=hopping(T,s.N,pts,.075)
        if i<4:y=.55
        else:q=keys(T,(24.65,{**d}),(24.80,{**DANGLE,'squash':.76,'spike':.9},'out'),(24.94,DANGLE));d=q;y=keys(T,(24.65,.55),(24.85,.0))
        p=p+A([0,0,.07*math.sin(math.pi*u)*(i<4)]);P=posed(alive(d,T,.4),p,y);show(w,T,P,friend=dict(x=HOLE2[0],z=HOLE2[1],yaw=0,floor=-.25,look=P.at),far=s.far(**D),loose=[crumbs(T,t,pts[j],8,.006,.3,.4,.08,.6,seed=j,ground=float(pts[j][1])-.8) for j,t in enumerate(s.N)],key=.45,gaps=s.LIT)
        x=keys(T,(23.94,-.18),(24.75,.48));y=keys(T,(23.94,1.44),(24.30,1.62),(24.80,1.50));return cam((x-.18,y+.17,2.16),(x+.02,y-.02,.6),40,T)
class shelves2(A2):
    """a broad shelf in the sun. he wiggles in, eyes half shut. far below, three blades of grass look up"""
    name,a,b='shelves2',24.94,26.45
    def draw(s,T):
        w=s.w;dip=.07+.010*math.sin(T*3);p=s.S['D'].at(dip);wig=.13*math.sin((T-24.94)*2*math.pi*2.85)*(1-ss(25.4,25.75,T))
        d=keys(T,(24.94,DANGLE),(25.10,{**DANGLE,'gaze':(.1,-1.),'lean':.20}),(25.36,{**DANGLE,'gaze':(.1,-1.),'lean':.20}),(25.62,{**DANGLE,'open':.42,'lean':-.06,'squash':.82}),(26.45,{**DANGLE,'open':.36,'lean':-.10,'squash':.84}));d['tilt']+=wig
        P=posed(alive(d,T,.6),p,-.25);show(w,T,P,friend=dict(x=HOLE2[0],z=HOLE2[1],yaw=0,floor=-.25,look=P.at,wag=.12*math.sin(T*4)),far=s.far(D=dip),key=.5,gaps=s.LIT)
        k=ss(25.30,26.05,T);return cam(mix((.27,1.73,1.80),(.14,2.0,2.02),k),mix((.62,1.52,.70),(.62,1.095,.80),k)+A([0,-.012*ss(26.0,26.45,T),0]),float(mix(33,71,k)),T)
class gives(A2):
    """the shelf gives way. so does the next. the third one holds. does it?"""
    name,a,b='gives',26.45,27.95
    N=(26.45,26.64,26.94)
    def dips(s,T):return dict(D=.07+flap(T,26.45),E=flap(T,26.64,1.0),F=gong(T,26.94,.22)+.10*ss(26.94,27.0,T)+.10*ss(27.30,27.36,T)+.32*ss(27.62,27.95,T)**1.5)
    def draw(s,T):
        w=s.w;D=s.dips(T);a0=s.S['D'].at(.07);a1=s.S['E'].at(0.);a2=s.S['F'].at(D['F'],d=s.S['F'].deep-.105+.085*ss(27.62,27.95,T));p,i,u,h=bumps(T,s.N,[a0,a1,a2],.0 if T<26.64 else .035);p=p+A([0,0,(.07 if i==0 else .20 if i==1 else 0.)*math.sin(math.pi*u)])
        F_={**DANGLE,'open':1.,'spike':1.35,'hands':A(_h(.165,.215,.040)),'smile':-1.,'squash':1.02};HOLD={**DANGLE,'hands':A(_h(.120,-.004,.050)),'smile':-.5,'spike':1.1}
        d=keys(T,(26.45,{**DANGLE,'open':.36,'lean':-.10}),(26.52,{**F_,'gaze':(0,-.4)},'out'),(26.90,F_),(27.02,{**HOLD,'squash':.90},'out'),(27.12,HOLD),(27.28,{**HOLD,'gaze':(.05,1.),'lean':-.18}),(27.44,{**HOLD,'gaze':(.05,1.),'lean':-.18}),(27.58,{**HOLD,'gaze':(0,.05),'open':.62,'smile':1.,'spike':.8}),(27.70,{**HOLD,'gaze':(0,-.6),'spike':1.2}),(27.95,{**F_,'gaze':(0,.1),'lean':-.25},'hit'));d['squash']*=1-.16*h
        P=posed(alive(d,T,.5),p,-.10);show(w,T,P,friend=dict(x=HOLE2[0],z=HOLE2[1],yaw=0,floor=-.4,look=P.at,wag=.25*math.sin(T*9)),far=s.far(**D),loose=[crumbs(T,t,s.S[k].o+A([0,0,.06]),14,.009,.4,.5,.14,.9,seed=j,ground=.5) for j,(t,k) in enumerate(zip(s.N,'DEF'))],key=.5,gaps=s.LIT)
        y=keys(T,(26.45,1.41),(27.05,1.09));x=keys(T,(26.45,.66),(26.66,.80),(27.05,.68));return cam((x-.34,y+.24,2.06),(x,y,.65),keys(T,(26.45,40.),(27.2,45.)),T)
class gives2(A2):
    """he hangs from the last one. then only by one claw. ting. below him the dark square is waiting"""
    name,a,b='gives2',27.95,29.95
    def draw(s,T):
        w=s.w;f=s.S['F'];dip=.47+gong(T,27.95,.22,2.6,.4)+gong(T,28.94,-.12,2.6,.3)-.10*ss(28.94,29.1,T);rim=f.rim(dip,.05);tg=.012*ss(29.15,29.19,T)+.035*ss(29.86,29.95,T)**2
        one=ss(28.90,28.96,T);sw=.16*math.sin(2*math.pi*.95*(T-27.95))*math.exp(-(T-27.95)/1.6)+.05*math.sin(T*2.6)
        TWO={**BASE,'hands':A(_h(.080,.300,.030)),'feet':A(_h(.062,-.030,.040)),'spike':1.2,'squash':1.08,'gaze':A([0,.1]),'smile':-.6};ONE={**TWO,'hands':A([(-.170,.205,.060),(.128,.296,.052)]),'feet':A([(-.070,-.040,.035),(.050,-.018,.060)])}
        d=keys(T,(27.95,{**TWO,'spike':1.5}),(28.25,TWO),(28.55,{**TWO,'gaze':(0,.9)}),(28.90,{**TWO,'gaze':(.3,.9)}),(28.99,{**ONE,'spike':1.5,'smile':-1.},'out'),(29.14,{**ONE,'gaze':(.7,.9)}),(29.22,{**ONE,'gaze':(.7,1.),'spike':1.4},'out'),(29.38,{**ONE,'gaze':(.6,.9)}),(29.56,{**ONE,'gaze':(0,-1.),'lean':.18}),(29.76,{**ONE,'gaze':(0,-1.),'lean':.18}),(29.88,{**ONE,'gaze':(0,.1),'smile':-1.,'spike':1.3}));d['roll']=sw+.40*one;d=alive(d,T,.4)
        c=[one,one,one,0.,.95*one,1.*one];P=grip(d,-.10,mix(rim-A([.05,0,0]),rim+A([0,-.012-tg,.024]),one),hand=1,both=False) if one>0 else grip(d,-.10,rim-A([.05,0,0]),both=True)
        if 0<one<1:P2=grip(d,-.10,rim-A([.05,0,0]),both=True);P.at=mix(P2.at,P.at,one)
        show(w,T,P,claws=c,long=1.+.30*one,friend=dict(x=HOLE2[0],z=HOLE2[1],yaw=0,floor=-.8,look=P.at,wag=.15*math.sin(T*5)),far=s.far(D=.30,E=.28,F=dip),loose=[crumbs(T,28.94,rim,7,.007,.15,.1,.08,.9,seed=3,ground=.5),crumbs(T,29.15,rim,5,.006,.1,.1,.03,.9,seed=4,ground=.5)],key=.6,gaps=s.LIT)
        return cam(mix((.26,1.26,1.98),(.32,1.23,1.88),(T-27.95)/2),(.62,.750,.80),44,T)
class stairs2(A2):
    """a small bump. is that all? no. three more stairs, and a thump that throws up earth in cubes as big as his foot"""
    name,a,b='stairs2',29.95,32.47
    N=(30.31,31.15,31.46,31.64,31.95)
    def setup(s):
        super().setup();w=s.w;s.cut=Cut(w.y,.40,2.42,0.);s.R,s.P=stairs(4,-.52,step=(.215,.155),wide=.36,room=(.62,.46),tall=.46);s.open=[dry(*s.cut.open(s.R))];s.pts=[s.cut.at(u,v+.004,-.20) for u,v in s.P]
    def draw(s,T):
        w,c=s.w,s.cut;N=s.N;i=sum(t<=T for t in N)-1
        if i<0:u=(T-29.95)/.36;p=mix(s.pts[0]+A([0,.40,0]),s.pts[0],u*u*.8+u*.2);h=0.;air=1.
        elif i==4:p=s.pts[4].copy();h=fall(T,31.95,.13);air=0.;p[1]+=.05*math.exp(-(T-31.95)/.16)*abs(math.sin((T-31.95)*2*math.pi*2.4))*(T<32.4)
        else:
            t1=N[i+1];hop=min(t1-N[i],.27);v=max(0.,(T-(t1-hop))/hop);p=mix(s.pts[i],s.pts[i+1],v);p[1]=s.pts[i][1]+(s.pts[i+1][1]-s.pts[i][1])*v*v+.055*4*v*(1-v)*.8;h=fall(T,N[i],.08);air=math.sin(math.pi*v)
        FL={**SIT,'hands':A(_h(.160,.225,.030)),'spike':1.35,'smile':-1.,'squash':1.03};PH={**SIT,'hands':A(_h(.118,.030,.085)),'spike':.8}
        d=keys(T,(29.95,{**FL,'gaze':(.1,-.5)}),(30.31,FL,'hit'),(30.46,{**PH,'squash':.90,'open':.8,'smile':-.4},'out'),(30.58,{**PH,'gaze':(.25,-.7),'smile':.2}),(30.76,{**PH,'gaze':(0,.1),'open':.55,'smile':1.,'tilt':.08}),(30.90,{**PH,'gaze':(0,.1),'open':.50,'smile':1.,'tilt':.08}),(31.00,{**FL,'gaze':(.4,-.6)}),(31.15,FL),(31.64,FL),(31.95,{**FL,'hands':A(_h(.180,.170,.03)),'squash':1.05},'hit'),(32.10,{**PH,'squash':.74,'spike':1.3,'smile':-.6},'out'),(32.47,{**PH,'gaze':(.1,.9),'spike':1.,'smile':-.3}));d['squash']*=1-.20*h
        if 0<=i<4 and T>30.95:d['tilt']+=.15*(-1)**i*air
        P=posed(alive(d,T,.5),p,-.18+.30*ss(29.95,31.9,T));r=.62*min(max(T-31.95,0)/.10,1)**.6*(1-ss(32.25,32.60,T)) if T>=31.95 else 0.
        u=ss(30.9,31.95,T);k=.014*settle(T,31.95);K=cam(c.at(*mix((-.42,.02),(.22,.50),u),mix(1.22,1.20,u))+A([0,k,0]),c.at(*mix((-.40,.03),(.24,.55),u),-.1)+A([0,k+.17*(1-ss(29.98,30.33,T)),0]),50,T)
        fl=s.pts[4];C=[c.cubes(s.R,.06,max(r,.07),(s.P[4][0],s.P[4][1]+.02))] if r>.08 else []
        show(w,T,P,far=s.open,cut=c,loose=C+[crumbs(T,t,s.pts[j],14,.010,.4,.55,.10,.7,seed=j,ground=float(s.pts[j][1])) for j,t in enumerate(N[:4])]+[clear(np.concatenate([crumbs(T,31.95,fl+c.X*q+A([0,.02,-.03]),18,.052,.55,2.3,.12,1.2,seed=8+j,ground=float(fl[1])) for j,q in enumerate((-.21,.21))]+[crumbs(T,31.95,fl+A([0,.02,.02]),60,.016,1.1,2.2,.22,1.1,seed=9,ground=float(fl[1]))]),K,P)],key=22.,more=under(w,c,26.),gaps=[((.9,.6),.55,.6)]);pit.holes([c.hole,weed(.45,2.22,.55,.30),weed(.30,1.82,.34,.26)])
        return K
# ---------------------------------------------------------------- they look at each other for the first time
class Ears(A2):
    H0=(.00,2.34);M0=(.52,2.14)                     # where his friend is, where he is
    def setup(s):super().setup();s.G=[((.28,2.18),.0,.64),((.9,.6),.55,.6)]
    def fr(s,x,**k):return dict(cut=[weed(.35,2.60,.12,.12)],x=s.H0[0]+x,z=s.H0[1],yaw=0.,half=.18,at=(-1.18,-.62),fall=(-1.,0,.30),**k)
class ears(Ears):
    """behind him the three blades droop, one, two, three, like ears. he turns and really looks at it for the first time. he steps, it steps"""
    name,a,b='ears',32.47,34.65
    def draw(s,T):
        w=s.w;mx=keys(T,(32.47,-.10),(32.65,.0,'line'),(33.14,.0),(33.30,.13,'hit'),(33.80,.13),(33.95,.0,'hit'));fx=keys(T,(33.42,.0),(33.60,.13,'hit'),(34.12,.13),(34.29,.0,'hit'));x=s.M0[0]+mx+.0;at=s.g(x,s.M0[1]);H=s.g(s.H0[0]+fx,s.H0[1])
        L={**STAND,'hands':A(_h(.128,.045,.070))};d=keys(T,(32.47,{**L,'yaw':1.05,'gaze':(.3,.1)}),(32.68,{**L,'yaw':1.05,'gaze':(.3,.1)}),(32.80,{**L,'yaw':.80,'gaze':(-.9,.1),'spike':1.05}),(33.00,{**L,'yaw':-.62,'spike':1.2,'gaze':(-.6,-.2)}),(33.20,{**L,'yaw':-.66,'tilt':.0}),(33.30,{**L,'yaw':-.60,'tilt':-.10,'squash':.94}),(33.55,{**L,'yaw':-.64,'tilt':-.10}),(33.80,{**L,'yaw':-.62,'tilt':.02}),(33.95,{**L,'yaw':-.66,'tilt':.12,'squash':.94}),(34.25,{**L,'yaw':-.64,'tilt':.12}),(34.50,{**L,'yaw':-.64,'tilt':.0,'lean':.12}),(34.65,{**L,'yaw':-.66,'lean':.20}))
        st=lambda t:math.sin(math.pi*min(max((T-t+.16)/.16,0),1));ft=A(d['feet']).copy();ft[0,1]+=.035*(st(33.95)+st(32.65));ft[1,1]+=.035*(st(33.30)+st(32.47+.10));d['feet']=ft;d['lift']+=.012*(st(33.30)+st(33.95));k=ss(32.72,32.92,T)
        P=posed(live(d,T,.8,(32.90,34.05)),at,d['yaw'],look=H+A([0,.06,0]) if k>0 else None,much=k*.95)
        up=1-ss(32.98,33.16,T);dr=[(.95*ss(t-.05,t+.09,T)+settle(T,t+.09,.10,3.,.2)*0)*up for t in(32.47,32.56,32.65)];mv=max(ss(33.42,33.46,T)*(1-ss(33.60,33.72,T)),ss(34.12,34.16,T)*(1-ss(34.29,34.4,T)));sg=1 if T<33.9 else -1
        show(w,T,P,friend=s.fr(fx,floor=-.20,droop=dr,look=P.at+A([0,.15,0]) if T>32.98 else None,lean=0.,lip=.014+.012*mv,wag=-.45*sg*mv+settle(T,33.60,.30)+settle(T,34.29,-.30)+.10*math.sin(T*2.3)),loose=[crumbs(T,t,H+A([.19*q,0,0]),8,.009,.3,.4,.12,.7,seed=int(t*50)) for t,q in((33.46,1),(33.54,1),(33.60,1),(34.16,-1),(34.24,-1),(34.29,-1))]+[crumbs(T,t,at,6,.006,.3,.3,.10,.6,seed=int(t*50)) for t in(33.30,33.95)],key=.55,gaps=s.G)
        u=(T-32.47)/2.18;return cam(mix((.10,.95,3.70),(.14,.91,3.55),u),(.22,.545,2.22),43,T)
class ears2(Ears):
    """he bends over it. a warm breath blows all his fur straight up. he likes that. it lifts him onto his toes"""
    name,a,b='ears2',34.65,35.95
    def draw(s,T):
        w=s.w;hx=keys(T,(34.65,s.M0[0]),(35.0,s.M0[0]-.06),(35.60,s.M0[0]-.13),(35.95,s.M0[0]-.22));hz=keys(T,(34.65,s.M0[1]),(35.95,s.M0[1]+.10));at=s.g(hx,hz);at[1]=s.w.y(*s.M0);H=s.g(*s.H0);br=ss(34.96,35.12,T)*(1-.35*ss(35.45,35.60,T)+.35*ss(35.60,35.68,T))
        bl=lambda n:.018*br*math.sin(T*23+n)
        d=keys(T,(34.65,{**STAND,'lean':.18,'squash':.86,'gaze':(-.2,-.7)}),(34.80,{**STAND,'lean':.30,'hands':A(_h(.110,.055,.095))}),(34.97,{**STAND,'lean':.36,'hands':A(_h(.105,.060,.100)),'open':1.}),(35.10,{**STAND,'lean':-.04,'hands':A(_h(.175,.165,.040)),'spike':1.6,'open':1.,'squash':1.05},'out'),(35.28,{**STAND,'lean':.10,'hands':A(_h(.190,.190,.045)),'spike':1.6,'open':.55,'squash':1.04}),(35.54,{**STAND,'lean':.26,'hands':A(_h(.195,.180,.050)),'spike':1.5,'open':.42,'squash':1.02}),(35.72,{**TIPTOE,'lean':.16,'hands':A(_h(.200,.235,.030)),'spike':1.7,'open':.9,'squash':1.10,'lift':.055}),(35.95,{**TIPTOE,'lean':.10,'hands':A(_h(.205,.250,.030)),'spike':1.7,'open':1.,'squash':1.12,'lift':.085}));d['hands']=A(d['hands'])+A([[0,bl(0),0],[0,bl(2),0]]);d['spike']*=1+.05*br*math.sin(T*31)
        P=posed(live(d,T,.5,(35.52,)),at,-.62,look=H+A([0,.02,0]),much=.9*(1-ss(35.54,35.78,T)));r=np.random.default_rng(6);bits=[]
        if T>34.98:
            n=46;q=r.random((n,6));t=(T-34.98)-q[:,0]*.85;m=t>0;t=np.maximum(t,0);y=t*(.62+.5*q[:,1]);X=H+A([.04,.0,-.04])+np.stack([(q[:,2]-.5)*.22+.03*np.sin(t*9+q[:,3]*6)+t*.10*(q[:,2]-.3),y-.05,(q[:,4]-.5)*.22+.03*np.cos(t*8+q[:,3]*6)],1);from friend import grid as G_
            sz=(.004+.006*q[:,5])*(y<.75);e=t*7+q[:,3]*6;bx=np.stack([np.cos(e),.4*np.sin(e),np.sin(e)],1);bx/=np.linalg.norm(bx,axis=1,keepdims=True);by=np.cross(bx,[.3,.2,1.]);by/=np.linalg.norm(by,axis=1,keepdims=True);o=np.zeros((n,20),np.float32);o[:,:3]=X;h=(sz*.5)[:,None];o[:,3:6]=bx*h*2.2;o[:,6:9]=by*h*.5;o[:,9:12]=np.cross(bx,by)*h;o[:,12:15]=A([.50,.36,.12]);o[:,18]=.7;bits=[o[m&(y<.75)]]
        show(w,T,P,friend=s.fr(0.,floor=-.24,look=P.at+A([0,.1,0]),wag=.10*math.sin(T*2.3)+.30*br*math.sin(T*17),sway=br*math.sin(T*9)),loose=bits+[crumbs(T,34.65,at+A([-.05,0,.08]),10,.008,.35,.45,.08,.7,seed=5)],key=.6,gaps=s.G)
        u=(T-34.65)/1.3;return cam(mix((.08,.90,3.36),(.06,.84,3.24),u),mix((.21,.555,2.2),(.19,.59,2.22),u),43,T)
class sunlog(Ears):
    """dropped in up to the eyes. he looks up, and his eyes grow: the last sun, high on the bare wood"""
    name,a,b='sunlog',35.95,36.94
    def draw(s,T):
        w=s.w;f=s.fr(0.,floor=-.5);h=w.fr.frame(f['x'],f['z'],0.,.18,.5);dp=keys(T,(35.95,.07),(36.05,.155,'out'),(36.28,.112),(36.60,.104),(36.94,.092));H={**HANG,'hands':A(_h(.112,.222,.160))}
        d=keys(T,(35.95,{**H,'spike':1.5,'gaze':(0,.1)}),(36.14,{**H,'spike':1.3,'gaze':(0,.05),'squash':.95}),(36.30,{**H,'gaze':(0,.05),'open':.75}),(36.48,{**H,'gaze':(-.75,.95),'open':1.,'tilt':-.05}),(36.94,{**H,'gaze':(-.78,1.),'open':1.,'tilt':-.08,'spike':1.1}))
        P=hanging(h,live(d,T,.6,(36.33,)),dp,turn=-.10*ss(36.3,36.5,T));gl=ss(36.35,36.6,T)
        u=(T-35.95);K=cam(h['c']+mix((-.10,.46,1.22),(-.06,.42,1.10),u),h['c']+A([-.03,.060,.03]),36,T)
        show(w,T,P,friend={**f,'wag':.4*settle(T,35.95)+.1*math.sin(T*3),'look':P.at+A([0,.2,0]) if T>36.2 else None},loose=[clear(crumbs(T,35.95,h['c'],50,.013,.9,1.2,.2,.8),K,P)],key=(P.at+A([-.75,.75,.95]),.6+.5*gl),keyc=(1.25,.95,.65),gaps=s.G)
        return K
class Last(A2):
    """the sun has climbed: only one patch is left, high on the bare wood"""
    def setup(s):super().setup();s.G=[s.sun(-.80,1.56,.38,.27)]
class sunlog2(Last):
    """he sneaks to the log on the shuffle and looks back. nobody follows. well"""
    name,a,b='sunlog2',36.94,38.94
    def setup(s):super().setup();s.way=Path(s.w,[(1.02,1.12),(.72,1.04),(.48,.98),(.24,.93)]);s.w2=Path(s.w,[(1.62,1.34),(1.25,1.22),(.92,1.12),(.60,1.02)])
    def draw(s,T):
        w=s.w;tr=ss(37.78,38.02,T)*(1-ss(38.32,38.56,T));q=keys(T,(36.94,.0),(37.94,.42,'line'),(38.40,.42),(38.94,.60,'line'));ph=limp(T);at,y=s.way.at(q+.10)
        P=between(walk(ph,at,y+.62,stride=.11*(1-tr)+.001,hands=_h(.140,.125,.060),spike=1.0),posed(alive({**TIPTOE,'hands':A(_h(.140,.125,.060)),'gaze':(.9,-.1),'lean':.05,'spike':1.2},T),at,y+.62+1.55),tr)
        P.lift+=.014+.012*bob(T)*(1-tr);P.gaze=(mix(-.55,.55,tr),mix(.75,-.10,tr))
        q2=keys(T,(36.94,.12),(37.30,.28),(37.86,.55),(38.94,.55),(39.,.55));sl=ss(36.94,37.05,T)*(1-ss(37.80,37.90,T));x,y2=s.w2.at(q2+.02);lv=ss(37.86,37.96,T)*(1-ss(38.52,38.66,T))
        show(w,T,P,friend=dict(x=x[0],z=x[2],yaw=0.,at=(-1.18,-.62),fall=(-1,0,.30),cut=[weed(.95,.80,.32,.24)],floor=-.22*(1-lv),look=P.at+A([0,.2,0]),lip=.014+.010*sl,wag=.35*sl*math.sin(T*13)+.10*math.sin(T*2.2),droop=[.25*sl]*3),far=s.far(D=.30,E=.28,F=.42),loose=[crumbs(T,t,x+A([-.12,0,0]),4,.009,.3,.35,.14,.7,seed=int(t*20)) for t in(37.1,37.25,37.4,37.55,37.7)],key=(P.at+A([-.35,.50,.80]),62.),keyc=(1.2,.95,.75),gaps=s.G)
        return s.cam(T)
    def cam(s,T):u=ss(37.0,38.9,T);return cam(mix((.46,.58,2.30),(.34,.58,2.22),u),mix((.30,.86,.7),(.19,.86,.7),u),66,T)
class sunlog3(Last):
    """four toes, four shelves up. for the blink of an eye he sits in the last sun"""
    name,a,b='sunlog3',38.94,39.95
    N=(39.30,39.46,39.65,39.80);K='G H I J'.split()
    def draw(s,T):
        w=s.w;D=dict(D=.30,E=.28,F=.42)
        for k,t,e in zip(s.K,s.N,(*s.N[1:],99)):D[k]=gong(T,t,.24)+.07*ss(t,t+.05,T)*(1-ss(e-.05,e,T))
        D['J']+=.9*ss(39.90,40.1,T);g=s.g(.42,.92);pts=[g]+[s.S[k].at(D[k]) for k in s.K];N=(39.06,*s.N);p,i,u,h,d=hopping(T,N,pts,.07) if T>39.06 else (g,0,0,0,None)
        if T<=39.06:d=keys(T,(38.94,{**STAND,'gaze':(-.5,.9)}),(39.06,{**CROUCH,'gaze':(-.5,.9)}))
        y=-.45
        if i>=4:d=keys(T,(39.80,{**d}),(39.89,{**DANGLE,'open':.30,'squash':.80,'lean':-.12,'hands':A(_h(.120,.060,.070))},'out'),(39.95,{**DANGLE,'open':.30,'squash':.84,'lean':-.16,'hands':A(_h(.120,.060,.070))}));y=keys(T,(39.80,-.45),(39.90,-.05))
        else:
            d={**d,'gaze':A([-.35,.65])}
            if i>0:p=p+A([0,.05,.26 if i==2 else .16])*math.sin(math.pi*u)
        P=posed(live(d,T,.3),p,y);show(w,T,P,friend=dict(x=.82,z=1.02,yaw=0.,floor=-.22,look=P.at),far=s.far(**D),loose=[crumbs(T,t,pts[j+1],8,.006,.3,.4,.08,.6,seed=j,ground=float(pts[j+1][1])-.6) for j,t in enumerate(s.N)],key=(P.at+A([-.45,.55,1.1]),55.-48.*ss(39.6,39.85,T)),keyc=(1.2,.95,.75),gaps=s.G)
        u=ss(39.0,39.75,T);return cam(mix((.32,.80,2.22),(-.52,1.62,2.02),u),mix((.24,.70,.6),(-.74,1.50,.6),u),44,T)
class sorry(A2):
    """down. he has landed on the three blades. he is so sorry. with one claw he straightens them, one after the other"""
    name,a,b='sorry',39.95,42.64
    R0=(.02,.96);UPS=(41.30,41.70,42.10)
    def draw(s,T):
        w=s.w;r=s.R0;U=s.UPS;root=s.g(*r);dr=[]
        for j,(t,c) in enumerate(zip(U,(40.47,40.56,40.65))):
            k=keys(T,(39.95,1.0),(40.18,.98),(40.42,.66),(c-.02,.66),(c+.12,1.0),(41.0,.96)) if T<41. else keys(T,(41.,.96),(t-.26,.96),(t-.02,.34),(t+.06,-.06,'out'),(t+.20,.02),(t+.5,.0));dr.append(k+settle(T,t+.06,.0))
        f=dict(x=r[0]-.2196,z=r[1]+.144,yaw=0.,floor=0.,cut=[weed(.12,1.02,.30,.34)],fall=(-.95,0,.42),droop=dr,wag=sum(settle(T,t+.05,.16,4.5,.16)*(T>t+.05) for t in U)*.5+.05*math.sin(T*2.1),look=(root+A([.4,.1,.1])) if T>42.0 else None);bl=[blade(w,{**f,'T':T},j) for j in range(3)]
        sit=root+A([.03,0,.02]);std=s.g(r[0]+.215,r[1]+.03);u=ss(40.05,40.39,T);at=mix(sit,std,u);at[1]+=.05*math.sin(math.pi*u);y=keys(T,(39.95,.10),(40.12,.10),(40.36,-.50),(42.64,-.55))
        S0={**SIT,'spike':1.2};O={**OHNO,'lean':.22,'gaze':(-.6,-.6)}
        d=keys(T,(39.95,{**S0,'squash':.80,'spike':1.4,'smile':-.3}),(40.10,{**S0,'gaze':(-.7,-.8),'lean':.10}),(40.28,{**UP,'spike':1.3,'smile':-1.,'hands':A(_h(.150,.200,.05))}),(40.42,{**O,'squash':.90}),(40.90,{**O,'tilt':.08}),(41.10,{**STAND,'lean':.26,'smile':-.7,'tilt':.06}),(42.15,{**STAND,'lean':.20,'smile':-.2,'tilt':.02}),(42.40,{**STAND,'lean':.10,'smile':1.,'tilt':-.08,'open':.72}),(42.64,{**STAND,'lean':.10,'smile':1.,'tilt':-.08,'open':.80}))
        # the claw goes to the tip of the next blade and lifts it
        tgt=[b[9] for b in bl];rest=at+rot(y)@A([-.115,.10,.12]);K=[(40.90,rest)]
        hv=lambda j:tgt[j]+A([.012,-.004,.016])
        w0=[ss(41.0,41.08,T)*(1-ss(41.33,41.46,T)),ss(41.40,41.48,T)*(1-ss(41.73,41.86,T)),ss(41.80,41.88,T)*(1-ss(42.13,42.28,T))];tot=sum(w0)
        if tot>0:
            q=sum(k*hv(j) for j,k in enumerate(w0))/tot;loc=(q-at)@rot(y);sh=A([-.070,.150,.03]);v=loc-sh;L=np.linalg.norm(v);loc=sh+v*min(1,.172/L);H=A(d['hands']).copy();H[0]=mix(H[0],loc,min(tot,1));d['hands']=H
        lk=sum(k*b[8] for k,b in zip((1,1,1),bl))/3 if T<41. else bl[0 if T<41.38 else 1 if T<41.78 else 2][11];mu=ss(39.98,40.1,T)*(1-ss(42.45,42.6,T)*.4)
        P=posed(live(d,T,1.15,(40.30,41.52,42.24)),at,y,look=lk,much=.95*mu);c=ss(40.95,41.05,T)*(1-ss(42.2,42.35,T))
        show(w,T,P,claws=[.9*c,0,.9*c,0,0,0],friend=f,far=s.far(D=.30,E=.28,F=.42),loose=[crumbs(T,39.95,root,30,.009,.6,.7,.12,.8)],key=.75,keyc=(1.2,1.02,.85),gaps=[((.05,1.0),.0,.40),((.9,.6),.55,.6)])
        u=ss(40.6,41.4,T);m=root+A([.09,0,0]);return cam(m+mix((-.10,.34,1.18),(-.09,.28,1.06),u),m+mix((.02,.120,0),(.02,.140,0),u),42.5,T)
class dark(A2):
    """he falls in and hangs. he looks down. the red light of his eyes goes down, and down, and finds no bottom. a cold breath comes up"""
    name,a,b='dark',42.64,43.95
    P0=(.10,1.04)
    def draw(s,T):
        w=s.w;hf=.24;h=w.fr.frame(*s.P0,0.,hf,4.2);dp=keys(T,(42.64,.04),(42.76,.19,'out'),(42.95,.135),(43.95,.120));f=hf-.135
        H={**HANG,'hands':A(_h(.112,.222,.160))};d=keys(T,(42.64,{**H,'spike':1.5,'gaze':(0,.7),'lean':-.45}),(42.76,{**H,'spike':1.4,'gaze':(0,.7),'lean':-.45,'smile':-1.}),(42.90,{**H,'gaze':(.1,-1.),'lean':.10}),(43.06,{**H,'gaze':(.1,-1.),'lean':.12,'spike':1.}),(43.34,{**H,'gaze':(.1,-1.),'lean':.12,'spike':1.7,'smile':-.6}),(43.52,{**H,'gaze':(.0,.75),'lean':-.55,'spike':1.7,'smile':-1.},'out'),(43.95,{**H,'gaze':(.1,.70),'lean':-.50,'spike':1.35,'smile':-1.}))
        P=hanging(h,live(d,T,.5,(43.76,)),dp,near=f);P.at=P.at-side(h)*.075;z=.10+3.6*ss(42.70,43.70,T)**1.1;k=ss(42.72,42.84,T)*math.exp(-max(z-1.2,0)/1.1);cold=ss(42.98,43.18,T)*(1-ss(43.55,43.95,T));L=h['c']-h['z']*.25+h['x']*.35-h['up']*z;K=cam(h['c']+A([.05,1.16-.10*ss(42.64,43.6,T),.52]),h['c']+A([0,-.02,-.005]),36,T)
        show(w,T,P,friend=dict(x=s.P0[0],z=s.P0[1],yaw=0.,half=hf,floor=-4.2,black=.42,cut=[weed(.12,1.02,.30,.34)],wag=.4*settle(T,42.64)+.35*cold*math.sin(T*15),droop=[.35*cold]*3,sway=cold*math.sin(T*8)),loose=[clear(crumbs(T,42.64,h['c']+h['z']*.8,30,.011,.7,.8,.2,.8),K,P)],key=.55,more=[(L,.022,A([.60,.050,.022])*k,.10),(h['c']-h['z']*.3-h['up']*.7,.10,A([.10,.20,.42])*.35*cold,.06)],gaps=[((.05,1.45),.0,.22)])
        return K
class Cubs(A2):
    AT=(.67,.4055,.173);HC=(.33,.60)
    def setup(s):
        super().setup();s.G=[((.45,.75),.05,.42),((.9,.6),.55,.6)];w=s.w
        if not hasattr(w,'fr_low'):w.y_low=heights(w,name='act2_underlog',top=.70);w.fr_low=Dry(w.y_low)
    def put(s,*a,**k):
        w=s.w;o=w.fr;w.fr=w.fr_low
        try:show(w,*a,**k)
        finally:w.fr=o
    def she(s,T,ear=0.):return s.w.cub.pose(s.AT,.055,breath=.5-.5*math.cos(2*math.pi*(T-43.95)/2.9),ear=ear)
class cub(Cubs):
    """he feels his way along the edge, six careful claws. at the corner there is a sleeping face"""
    name,a,b='cub',43.95,45.30
    N=(43.96,44.15,44.33,44.46,44.65,44.82)
    def draw(s,T):
        w=s.w;hf=.21;h=w.fr_low.frame(*s.HC,0.,hf,1.2);x=keys(T,(43.95,-.085),(43.96,-.085),*[(t,-.085+.030*(j+1),'hit') for j,t in enumerate(s.N) if j]);H={**HANG,'hands':A(_h(.108,.222,.160))};cl=[.75*max(ss(t-.15,t-.06,T)*(1-ss(t-.045,t,T)),0) for t in s.N];cl=[cl[0],cl[2],cl[4],cl[1],cl[3],cl[5]]
        d=keys(T,(43.95,{**H,'gaze':(.3,-.35),'smile':-.6}),(44.33,{**H,'gaze':(-.5,-.35),'smile':-.5}),(44.60,{**H,'gaze':(.4,-.3),'smile':-.4}),(44.84,{**H,'gaze':(.6,-.1)}),(44.98,{**H,'gaze':(1.,.25),'spike':1.25,'smile':0.},'out'),(45.30,{**H,'gaze':(1.,.2),'smile':.4,'tilt':-.06}))
        P=hanging(h,live(d,T,.5,(44.24,45.10)),.096-.008*ss(44.8,45.0,T),near=hf-.13,turn=.42*ss(44.80,45.0,T));P.at=P.at+side(h)*x
        s.put(T,P,claws=cl,friend=dict(x=s.HC[0],z=s.HC[1],yaw=0.,half=hf,floor=-1.2,at=(-1.18,-.62),look=P.at+A([0,.2,0]),wag=.08*math.sin(T*2)),things=[s.she(T)],far=s.far(D=.30,E=.28,F=.42),key=.9,keyc=(1.15,1.0,.95),gaps=s.G)
        u=ss(44.35,45.0,T);return cam(h['c']+mix((.02,.38,1.08),(.34,.38,1.10),u),h['c']+mix((.01,.07,.08),(.145,.090,.02),u),38,T)
class cub2(Cubs):
    """he looks at her bed. he looks at the dark under his feet. he would like one too"""
    name,a,b='cub2',45.30,47.15
    def draw(s,T):
        w=s.w;hf=.21;h=w.fr_low.frame(*s.HC,0.,hf,1.2);H={**HANG,'hands':A(_h(.108,.222,.160)),'smile':.4}
        d=keys(T,(45.30,{**H,'gaze':(1.,.0)}),(45.62,{**H,'gaze':(1.,-.35)}),(45.88,{**H,'gaze':(1.,-.35),'open':.85}),(46.02,{**H,'gaze':(0,-1.),'lean':.10,'smile':-.6}),(46.36,{**H,'gaze':(-.1,-1.),'lean':.10,'smile':-.6}),(46.54,{**H,'gaze':(.95,.05),'open':.9,'smile':.5}),(46.80,{**H,'gaze':(1.,.05),'open':.58,'tilt':-.16,'smile':1.,'squash':.94,'spike':.7}),(47.15,{**H,'gaze':(1.,.05),'open':.50,'tilt':-.18,'smile':1.,'squash':.93,'spike':.7}))
        P=hanging(h,live(d,T,.5,(45.40,46.47)),.082-.010*ss(45.98,46.10,T)*(1-ss(46.4,46.6,T))-.004*ss(46.6,46.9,T),near=hf-.13,turn=.42);P.at=P.at+side(h)*.095
        s.put(T,P,friend=dict(x=s.HC[0],z=s.HC[1],yaw=0.,half=hf,floor=-1.2,at=(-1.18,-.62),look=P.at+A([0,.2,0]),wag=.08*math.sin(T*2)),things=[s.she(T)],far=s.far(D=.30,E=.28,F=.42),key=.9,keyc=(1.15,1.0,.95),gaps=s.G)
        u=(T-45.3)/1.85;return cam(h['c']+mix((.40,.33,.96),(.42,.31,.88),u),h['c']+mix((.165,.085,.0),(.170,.08,.0),u),36,T)
class cork(Cubs):
    """the whole edge rattles. four shoves from below, and he flies out like a cork. the cub sleeps on"""
    name,a,b='cork',47.15,47.95
    N=(47.30,47.45,47.64,47.81)
    def draw(s,T):
        w=s.w;hf=.21;h=w.fr_low.frame(*s.HC,0.,hf,1.2);r=ss(47.15,47.17,T)*(1-ss(47.80,47.9,T));sh=r*(1.-.5*ss(47.3,47.4,T));fl=keys(T,(47.15,-.60),(47.30,-.118,'hit'),(47.33,-.118),(47.45,-.080,'hit'),(47.49,-.080),(47.64,-.035,'hit'),(47.68,-.035),(47.81,.10,'hit'),(47.95,.04));sq=max(fall(T,t,.05) for t in s.N)
        if T<47.30:
            d={**HANG,'hands':A(_h(.108,.222,.160)),'spike':1.4,'smile':-.6,'gaze':A([0.,-.2]),'tilt':.05*r*math.sin(T*110)};P=hanging(h,d,keys(T,(47.15,.085),(47.30,.080,'hit')),near=hf-.13,turn=.42*(1-ss(47.16,47.28,T)));P.at=P.at+side(h)*.095*(1-ss(47.2,47.45,T))
            P.at=P.at+A([.003*r*math.sin(T*131),.004*r*math.sin(T*149),0])
        else:
            d=keys(T,(47.30,{**HANG,'spike':1.4,'smile':-.6,'hands':A(_h(.150,.170,.09))}),(47.45,{**STAND,'hands':A(_h(.150,.150,.09)),'spike':1.3,'gaze':(.2,-.2)}),(47.64,{**STAND,'hands':A(_h(.160,.120,.09)),'spike':1.3,'gaze':(0,.3)}),(47.75,{**STAND,'hands':A(_h(.160,.100,.09)),'spike':1.35,'gaze':(0,.4)}),(47.81,{**CROUCH,'squash':.90,'hands':A(_h(.160,.090,.09)),'spike':1.4,'gaze':(0,.3)}),(47.87,{**UP,'squash':1.14,'spike':1.5,'gaze':(0,.6)},'out'),(47.95,{**UP,'squash':1.10,'spike':1.5}));d['squash']*=1-.14*sq
            a=h['c']+side(h)*.095*(1-ss(47.2,47.45,T))+fwd(h)*(hf-.13)*(1-ss(47.30,47.6,T));y=fl+keys(T,(47.30,.02),(47.45,0.));v=max(T-47.81,0.);P=posed(alive(d,T,.2),a+A([0,(y if v<=0 else .10+2.5*v-4.9*v*v),0]),.42*(1-ss(47.16,47.28,T))+6.*v*(v>0)*0)
        u=ss(47.5,47.9,T);K=cam(h['c']+mix((.30,.36,1.22),(.30,.36,1.34),u),h['c']+mix((.13,.10,.0),(.10,.27,.0),u),float(mix(44,58,u)),T)
        s.put(T,P,friend=dict(x=s.HC[0],z=s.HC[1],yaw=0.,half=hf,floor=fl if abs(fl)>.006 else -.006,at=(-1.18,-.62),shake=sh,wag=.5*r*math.sin(T*60)*.5,look=P.at+A([0,.2,0])),things=[s.she(T,ear=settle(T,47.45,.6,5.,.15))],far=s.far(D=.30,E=.28,F=.42),loose=[clear(crumbs(T,t,h['c'],16+10*j,.010+.004*j,.6,.8+.35*j,.22,.9,seed=j),K,P) for j,t in enumerate((47.16,*s.N))],key=.9,keyc=(1.15,1.0,.95),gaps=s.G)
        return K
ALL=[shelves,shelves2,gives,gives2,stairs2,ears,ears2,sunlog,sunlog2,sunlog3,sorry,dark,cub,cub2,cork]
BLOW=[(23.95,.04,5),(26.64,.03,5),(31.95,.06,9),(35.95,.04,5),(39.95,.05,7),(42.64,.04,5),(47.81,.05,6)]
