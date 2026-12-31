"""grows the whole plant and saves it: data/flower/plant.pkl.   python3 grow.py [coarse]
   World, millimetres: the camera looks along +y, x is right, z is up. The drop of the film hangs at (0,0,0)."""
import sys,os,pickle,math,numpy as np
H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H+'/scenes/flower'];D=H+'/data/flower'
import plant as p
from plant import unit,basis,ss
from scipy.optimize import minimize
COARSE='coarse' in sys.argv;K=1.18                    # K: this plant is a vigorous one, all of it 18 % larger
UP=np.array([0,0,1.]);A=unit([.83,-.50,.24]);LONG=np.array([-.05,.45,1.]);E1=unit(LONG-A*(LONG@A));E2=np.cross(A,E1)
SUN=(lambda az,al:np.array([math.sin(az)*math.cos(al),math.cos(az)*math.cos(al),math.sin(al)]))(math.radians(52),math.radians(8.44))
HERO=dict(a=(66,40),twist=-118,tp=1.05,k=.16,w=.88,tip=.25,round=1.25,**{'from':.30})      # the lip that carries the drop: narrows to a small tip and turns its edge to the sun, so that light comes through it
def flower(i,rng,W,dirn,back,age,Lt,fine,**k):
    m,pl=p.corolla(rng,age=age,Lt=Lt,fine=fine,**k);R=basis(dirn,back);m=p.moved(m,R,W);pl={a:(R@b+W if a in('throat','tip') else R@b if a in('T','N','tipdir','tipn') else b@R.T+W if a in('strap','C','lipP') else b@R.T if a=='lipN' else b) for a,b in pl.items()};pl.update(R=R,W=np.array(W),age=age);n=len(m['v']);m.update(age=np.full(n,age),who=np.full(n,float(i)));return m,pl
def stamens(rng,pl,age,fine=1.,reach=1.,lift=0.):
    """five threads with pollen sacks and the style with its green knob"""
    T,N,o,rt=pl['T'],pl['N'],pl['throat'],pl['rt'];X=np.cross(N,T);th=[];an=[];kn=[]
    for i in range(6):
        style=i==5;f=math.radians([200,250,290,330,30,110][i]+rng.normal(0,10));rad=np.array(X*math.cos(f)+N*math.sin(f));L=(15.5 if not style else 18.5)*rng.uniform(.88,1.1)*reach;sp=rng.uniform(.9,1.5)*(1.2 if not style else .5)*(1+.5*age)
        q=[o-T*5+rad*rt*.62,o-T*0+rad*rt*.60,o+T*L*.33+rad*(1.1+.8*sp)-N*.4,o+T*L*.70+rad*(1.6+2.0*sp)-N*(1.5+.8*age)-UP*(.5-lift*.4),o+T*L*1.0+rad*(1.4+2.6*sp)-N*(1.2+2*age)+rng.normal(0,.5,3)-UP*(.4+1.2*age-lift)];C=p.bez(q,int(44*max(1,fine**.5)));r=np.interp(np.linspace(0,1,len(C)),[0,.6,1],[.21,.165,.10] if not style else [.20,.18,.19]);m,(tt,nn,bb,LL)=p.tube_along(C,r,int(12*max(1,fine**.5)));m['along']=m['uv'][:,1]/LL[-1];m['age']=np.full(len(m['v']),age);th.append(m)
        if style:
            a=np.linspace(0,np.pi,14);s=np.stack([0*a,0*a,-np.cos(a)*.42],1);k,_=p.tube_along(s,np.sin(a)*.62*(1+.0*a)+.01,18,False,up=(1,0,0));k=p.moved(k,basis(tt[-1],nn[-1]),C[-1]+tt[-1]*.25);k['age']=np.full(len(k['v']),age);kn.append(k)
        else:
            z=unit(tt[-1]*rng.uniform(-.1,.7)+rng.normal(0,1,3)*.55+N*.3);a=p.anther(rng,L=rng.uniform(3.0,3.8)*(1-.18*age),w=.40*(1-.25*age),bend=rng.uniform(.1,.35)+.4*age,rows=int(44*fine**.5),sides=int(28*fine**.5));R=basis(z,-tt[-1]);a=p.moved(a,R,C[-1]+tt[-1]*.18);a['age']=np.full(len(a['v']),age);an.append(a)
    return p.merge(th),an,p.merge(kn)
def ovary(rng,W,dirn):
    """the small green urn under a trumpet"""
    s=np.linspace(0,1,14);r=1.15*np.sin(np.pi*np.clip(s*.86+.10,0,1))**.7*.95;C=np.stack([0*s,0*s,s*2.6-2.2],1);m,_=p.tube_along(C,r,18,up=(1,0,0));R=basis(dirn,(0.1,.2,1));return p.moved(m,R,W)
def grow(fine=1.,hero=3.):
    P=dict(corolla=[],bud=[],thread=[],anther=[],knob=[],ovary=[],place=[],stem=[],leaf=[])
    rr=np.random.default_rng
    around=lambda ps,be:unit(A*math.cos(be)+(E1*math.cos(ps)+E2*math.sin(ps))*math.sin(be))
    # ---- the first trumpet, the one with the drop: grown first, then everything is moved so that its lip ends at the drop
    HB=np.array([.0,-.55,0.]);hero_dir=unit([.80,-.52,.10]);hk=dict(low=dict(HERO,L=13.2),upp=dict(L=11.8,a=(40,40),curl=(55,28,34,60)),bend=.22);m,pl=flower(0,rr(11),np.zeros(3),hero_dir,UP+HB,.12,16.5,hero,**hk);W=-pl['tip'];W=W+np.array([.10,0,1.30/K]);m,pl=flower(0,rr(11),W,hero_dir,UP+HB,.12,16.5,hero,**hk);W1=W-hero_dir*.0
    P['corolla'].append(m);P['place'].append(pl);P['W']=W
    # ---- the neighbour whose strap hangs down-sun of the drop and catches its light
    want=(np.array([-SUN[0],-SUN[1],-SUN[2]])*4.15-np.array([.42,.6,-.60]))/K;wn=unit(SUN*.8+np.array([0,-1,0])*.75)
    def nb(x,f):return flower(1,rr(23),W+A*-1.2,unit([x[0],x[1],x[2]]),UP+A*.1+np.array([x[4],0,0]),.52,x[3],f,low=dict(L=13.5,a=(70,34),twist=x[5],k=.10,w=1.08),upp=dict(L=11.,a=(50,60),curl=(50,40,30,70)),bend=.3,crumple=.12)
    def cost(x):
        _,q=nb(x,.45);n=len(q['strap']);j=int(n*.80);S=q['strap'];t=unit(S[j]-S[j-3]);sX=np.cross(q['N'],q['T']);nn=np.abs(q['lipN'][j-len(S),q['lipN'].shape[1]//2]@SUN) if q['lipN'].shape[0]==n else np.abs(q['lipN'][int(q['lipN'].shape[0]*.86),q['lipN'].shape[1]//2]@SUN);return ((S[j]-want)**2).sum()+5*(1-nn)+.0012*(x[5]-30)**2+.02*(x[3]-16)**2+3*(1+t[2])+6*max(0,unit(x[:3])[0]-.12)**2+3*max(0,unit(x[:3])[2]+.05)**2
    x=minimize(cost,[.25,-.85,-.25,15.5,0,20],method='Nelder-Mead',options=dict(maxiter=260)).x;x[5]=np.clip(x[5],-60,60);print('neighbour',x.round(2),cost(x).round(2));m,q=nb(x,hero*.8);P['corolla'].append(m);P['place'].append(q)
    # ---- the rest: lower whorl old, upper whorl young, buds in the middle
    rows=[# angle, tilt, age, tube, crumple, lift along A
        (-100,72,.70,14.5,.4,-3),(-40,66,.72,15.5,.4,-3),(18,68,.92,14.,.8,-3),(75,70,.40,15.5,.15,-3),(128,62,.56,15.,.3,-3),
        (-62,40,.24,16.5,.05,3),(-5,44,.38,16,.08,3),(55,42,.16,17.,.03,3),(108,40,.30,16.5,.05,3)]
    for i,(ps,be,ag,Lt,cr,up) in enumerate(rows):
        r=rr(100+i);d=around(math.radians(ps+r.normal(0,7)),math.radians(be+r.normal(0,5)));back=unit(UP*.85+A*.55+r.normal(0,.12,3));m,q=flower(i+2,r,W+A*up,d,back,ag,Lt,fine,crumple=cr,low=dict(L=r.uniform(11.5,13.5),a=(r.uniform(55,75),r.uniform(30,95)+40*(ag>.9)),twist=r.normal(0,14),k=r.uniform(.05,.25)),upp=dict(L=r.uniform(10.2,12.2),a=(r.uniform(32,52),r.uniform(30,70)),curl=tuple(r.uniform(15,75,4))),bend=r.uniform(.15,.4));P['corolla'].append(m);P['place'].append(q)
    for i,q in enumerate(P['place']):
        for li in((7.,) if i==0 else (11.,) if i==1 else (0,-3,-6,-9,4,8)):                                      # threads must not cross the view of the drop
            r=rr(300+i);t,a,k=stamens(r,q,q['age'],2. if i<2 else fine,lift=li);z=np.concatenate([t['v']]+[x['v'] for x in a])*K;near=np.hypot(z[:,0]+.2,z[:,2]).min()
            if i<2 or near>4.6:break
        P['thread'].append(t);P['anther']+=a;P['knob'].append(k);P['ovary'].append(ovary(r,q['W']-q['R'][:,2]*.1,q['R'][:,2]))
    for i,(ps,be,L,r1,ag) in enumerate([(20,14,17,2.05,.10),(150,22,15.5,1.95,.05),(250,20,18.5,2.15,.2),(310,28,16,1.9,.12),(80,30,13.5,1.75,0.)]):
        r=rr(500+i);d=around(math.radians(ps),math.radians(be));m=p.moved(p.bud(r,L=L,r1=r1,bend=r.uniform(.15,.5)),basis(d,UP+r.normal(0,.3,3)),W+A*5.5);m['age']=np.full(len(m['v']),ag);m['who']=np.full(len(m['v']),20.+i);P['bud'].append(m);P['ovary'].append(ovary(r,W+A*5.5,d))
    # ---- the stalk, the joined leaf, the vine
    base=W-A*14.;P['base']=base;stalk=p.bez([base-A*2,W-A*8,W-A*2.,W+A*5.8],30);P['stem'].append(('stalk',p.tube_along(stalk,np.interp(np.arange(30),[0,15,29],[1.0,.95,.8]),16)[0]))
    vine(P,W,fine);scale(P,K);return P
def scale(P,k):
    for q in('corolla','bud','thread','anther','knob','ovary'):
        for m in P[q]:m['v']=m['v']*k
    for q in('stem',):
        for m in P[q]:m[1]['v']=m[1]['v']*k
    for q in P['leaf']:q[1]['v']=q[1]['v']*k;q[2]['v']=q[2]['v']*k
    for m in P['place']:
        for a in('throat','tip','strap','C','lipP','W'):m[a]=m[a]*k
        m['liph']=m['liph']*k;m['rt']*=k
    P['W']=P['W']*k;P['base']=P['base']*k;P['vine']=P['vine']*k;P['twig']=P['twig']*k
def leafpair(P,rng,at,T,side,L,W,name,k=2.):
    for sg in(1,-1):
        d=unit(side*sg+T*.35+rng.normal(0,.08,3));N=unit(T-d*(T@d));f,z,rim,mids=p.leaf_one(rng,L=L*rng.uniform(.9,1.08),W=W*rng.uniform(.92,1.06),fold=rng.uniform(.2,.5),droop=rng.uniform(.008,.03));m,r=p.leaf_skin(f-[0,0],z,(d,np.cross(N,d),N),at+d*3.2,rim);P['leaf'].append((name,m,r,rim,mids));c=p.bez([at,at+d*1.6-N*.3,at+d*3.6],8);P['stem'].append(('petiole',p.tube_along(c,[.8,.8,.75,.7,.65,.6,.55,.5],10)[0]))
def vine(P,W,fine):
    b=P['base'];f,z,rim,mids=p.leaf_disc(np.random.default_rng(4),cup=.24);m,r=p.leaf_skin(f,z,(E1,E2,A),b,rim);P['leaf'].append(('disc',m,r,rim,mids))
    # a thin dead twig, and the vine that has climbed round it
    tw=p.bez([[-112,48,-120],[-104,40,-60],[-99,36,0],[-90,34,60],[-86,40,130]],160);R=1.9;t=np.linspace(0,1,160);r=np.interp(t,[0,1],[2.3,1.5])*(1+.08*np.sin(t*70)+.06*np.sin(t*131+1));tube,(T,N,B,LL)=p.tube_along(tw,r,28);P['stem'].append(('twig',tube));P['twig']=tw
    a=np.linspace(0,1,70);j=np.interp(a,[0,1],[0,95]).astype(int);ph=a*2*np.pi*2.35+2.2;c=np.stack([np.interp(np.linspace(0,95,70),np.arange(160),tw[:,i]) for i in range(3)],1);rr_=np.interp(np.linspace(0,95,70),np.arange(160),r)+1.35;coil=c+rr_[:,None]*(np.cos(ph)[:,None]*N[j]+np.sin(ph)[:,None]*B[j]);end=coil[-1];te=unit(coil[-1]-coil[-3])
    lead=p.bez([coil[-10],coil[-5],coil[-1],end+te*9+np.array([5,-2,0]),(end*.45+b*.55)+np.array([-6,3,-9]),b-A*16+np.array([0,0,-1.5]),b-A*2],110);line=np.vstack([coil[:-10],lead]);ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]);line=np.stack([np.interp(np.linspace(0,ln[-1],320),ln,line[:,i]) for i in range(3)],1);u=np.linspace(0,1,320)
    node=.44;at=line[int((1-node*.5)*319)];rad=np.interp(u,[0,.5,1],[1.45,1.2,1.0])+.45*np.exp(-((u-(1-node*.5))/.008)**2);P['stem'].append(('vine',p.tube_along(line,rad,24)[0]));P['vine']=line;i=int((1-node*.5)*319);T=unit(line[i+3]-line[i-3]);S=unit(np.cross(T,[.2,-1,.25]));leafpair(P,np.random.default_rng(8),at,T,S,46,15.5,'pair')
if __name__=='__main__':
    P=grow(.5 if COARSE else 1.2,1. if COARSE else 3.4);pickle.dump(P,open(D+('/plant_c.pkl' if COARSE else '/plant.pkl'),'wb'),4);print('W',P['W'],'base',P['base'],'verts',sum(len(m['v']) for k in('corolla','bud','thread','anther') for m in P[k]))
