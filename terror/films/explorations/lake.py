"""the frozen lake: clear ice at y = 0 over black water, snow, pines, northern lights, and the harp whale asleep on the bottom (from "Harp and Grime").
   w=lake(); w.play(levels) lights her 47 strings (0 the lowest); w.glow(levels, extra) gives the lamps that go with it; w.rib[k] is where rib k's strings are"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../bitcrushed_terror']
from kit import *
PACK=os.path.realpath(HERE+'/../../places/packed/harp_whale.npz');SHIFT=np.array([4.0,-4.35,.6]);READY=os.path.realpath(HERE+'/../../places/ready')+'/lake'
NIGHTICE=dict(sun=(-3.2,4.6,-5.0),sunc=(1.05,1.35,2.05),sunr=.012,sky=(.030,.045,.105),gnd=(.035,.045,.075),fogc=(.020,.030,.062),sig=.0035,fogh=.05,g=.55,skyglow=.10)
GOLD=np.array([1.,.60,.24]);ROSE=np.array([1.,.115,.075]);DEEP=np.array([.16,.42,1.])
def norm(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
def smooth(V_,F_):
    n=np.cross(V_[F_[:,1]]-V_[F_[:,0]],V_[F_[:,2]]-V_[F_[:,0]]);o=np.zeros_like(V_)
    for k in range(3):np.add.at(o,F_[:,k],n)
    return norm(o)
def grid(X,Z,Y):
    n,m=X.shape;i=np.arange(n*m).reshape(n,m);a,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel();v=np.stack([X,Y,Z],-1).reshape(-1,3);return v,np.concatenate([np.stack([a,d,c],1),np.stack([a,c,b],1)])
def bumps(X,Z,f,seed,o=4):
    r=np.random.default_rng(seed);h=np.zeros_like(X)
    for k in range(o):
        for _ in range(5):a=r.uniform(0,2*np.pi);h+=np.sin((X*np.cos(a)+Z*np.sin(a))*f*2**k*r.uniform(.7,1.3)+r.uniform(0,6.28))*.5**k/2.2
    return h
def pine(r):
    """a small fir with snow on its branches"""
    V_,F_,C=[],[],[];b=0;H=1.;n=11
    for j in range(8):
        y0=.10+j*.11;R=.27*(1-j/8.6)*r.uniform(.9,1.1);a=np.linspace(0,2*np.pi,n,endpoint=False)+r.uniform(0,1);q=R*(1+.28*np.where(np.arange(n)%2,1,-1)*r.uniform(.6,1.2,n));v=np.concatenate([[[0,y0+.20,0]],np.stack([q*np.cos(a),y0-.05*(np.arange(n)%2)+r.uniform(-.01,.01,n),q*np.sin(a)],1)]);f=[[0,1+(k+1)%n,1+k] for k in range(n)]+[[1+k,1+(k+1)%n,0] for k in range(n)][:0];V_.append(v);F_.append(np.array(f)+b);c=np.full((n+1,3),1.)*[.030,.050,.042];sn=(r.random(n+1)<.62)[:,None];c=np.where(sn,[.62,.68,.78],c);c[0]=[.45,.50,.58];C.append(c);b+=n+1
    return np.concatenate(V_),np.concatenate(F_),np.concatenate(C)
def build():
    z=np.load(PACK);lo,hi=z['lo'],z['hi'];P,N,C,I,M=[],[],[],[],[];b=0
    def add(v,f,c,m,n=None):
        nonlocal b;v=np.asarray(v,float);c=np.broadcast_to(np.asarray(c,float),v.shape);P.append(f32(v));N.append(f32(smooth(v,f) if n is None else n));C.append(f32(c));I.append(np.asarray(f,np.uint32)+np.uint32(b));M.append(np.full(len(f),m,np.uint16));b+=len(v)
    s=90.;add([[-s,0,-s],[s,0,-s],[s,0,s],[-s,0,s]],np.array([[0,2,1],[0,3,2]]),(1,1,1),0,np.tile([0.,1,0],(4,1)))
    v=z['v']/65535.*(hi-lo)+lo+SHIFT;w=z['wear']/255.;c=np.array([.66,.60,.50])*(.42+.58*w[:,:1])*(1-.35*w[:,1:2]*[.6,.8,1.]);add(v,z['f'],c,2,norm(z['n'].astype(float)))
    g=np.linspace(-24,24,220);X,Z=np.meshgrid(g,g,indexing='ij');Y=-4.42+.16*bumps(X,Z,.5,1)+.05*bumps(X,Z,2.6,2);add(*grid(X,Z,Y),(.085,.090,.080),1)
    r=np.random.default_rng(3);a=np.linspace(0,2*np.pi,241);q=np.r_[26,28,30,33,37,42,48,55,64,75,88,104,120.];A_,Q=np.meshgrid(a,q,indexing='ij');X,Z=Q*np.cos(A_),Q*np.sin(A_);h=lambda X,Z:np.clip((np.hypot(X,Z)*(1+.10*np.sin(np.arctan2(Z,X)*3+1)+.06*np.sin(np.arctan2(Z,X)*7))-27)/70,0,1)**1.15*(24+9*bumps(X,Z,.035,5,3))+.25*bumps(X,Z,.3,6,2)*np.clip((np.hypot(X,Z)-27)/8,0,1)-.03+.35*np.clip((np.hypot(X,Z)-26)/6,0,1)
    v,f=grid(X,Z,h(X,Z));add(v,f[:,::-1],(.60,.66,.76),3)
    T=[pine(r) for _ in range(6)]
    for k in range(1500):
        d=30+74*r.random()**1.25;t=r.uniform(0,2*np.pi)
        if bumps(np.array([d*np.cos(t)]),np.array([d*np.sin(t)]),.06,9,2)[0]<-.25:continue
        x,zz=d*np.cos(t),d*np.sin(t);y=float(h(np.array([x]),np.array([zz]))[0]);
        if y<.15:continue
        v,f,c=T[k%6];s=r.uniform(2.6,6.2);y0=r.uniform(0,6.28);v=v*[s*.8,s,s*.8];v=np.stack([v[:,0]*np.cos(y0)+v[:,2]*np.sin(y0),v[:,1],v[:,2]*np.cos(y0)-v[:,0]*np.sin(y0)],1)+[x,y-.1,zz];add(v,f,c*r.uniform(.8,1.1),4)
    P,N,C,I,M=map(np.concatenate,(P,N,C,I,M));w=Wood(UNIT);D.wood_far(w.w,F(150.));K=[dict(kind=ICE),dict(kind=PLAIN,rough=.95,spec=.01),dict(kind=BONE,rough=.55,spec=.04),dict(kind=PLAIN,rough=.9,spec=.02),dict(kind=PLAIN,rough=.9,spec=.02)];L=(Mat*len(K))()
    for m,q in zip(L,K):
        for k,v in dict(dict(map=-1,nrm=-1,bump=-1,cut=0.,col=(1,1,1),em=(0,0,0),rough=.8,spec=.03,trans=0.,bk=0.,grp=-1,shade=1.),**q).items():
            if k in('col','em'):getattr(m,k)[:]=list(v)
            else:setattr(m,k,v)
    U=np.zeros((len(P),2),np.float32);D.wood_mats(w.w,len(K),L);D.wood_scene(w.w,len(P),p(P),p(N),p(C),p(U),len(I),p(np.ascontiguousarray(I,np.uint32)),p(np.ascontiguousarray(M)),len(I));w.commit();w.P=P;w.dir=READY;os.makedirs(READY,exist_ok=True)
    z0=z['strings'].astype(float)+SHIFT;w.S47=z0;w.which=[str(q) for q in z['which']];w.skull=z['skull'][0]+SHIFT;R=z['skullR'];Y_=lambda v:np.array([v[0],v[2],-v[1]]);w.eye=lambda s:w.skull+Y_(R@np.array([1.05,s*.98,.10]))
    w.rib=[np.mean([z0[i].mean(0) for i,q in enumerate(w.which) if q in(f'rib{j}L',f'rib{j}R')],0) for j in range(14)];return w
def tubes(S,rad,col):
    """glowing lines: S (n,2,3), one colour each"""
    n=len(S);a,b=S[:,0],S[:,1];d=norm(b-a);x=norm(np.cross(d,[.3,.2,.9]));y=np.cross(d,x);k=5;V_=np.zeros((n,2,k,12),np.float32)
    for j in range(k):
        t=2*np.pi*j/k;o=x*math.cos(t)+y*math.sin(t)
        for e,c in enumerate((a,b)):V_[:,e,j,:3]=c+o*np.reshape(rad,(-1,1));V_[:,e,j,3:6]=o
    V_[...,6:9]=np.asarray(col)[:,None,None];V_[...,9]=.8;V_[...,10]=1.;f=[]
    for j in range(k):q=(j+1)%k;f+=[[j,q,k+q],[j,k+q,k+j]]
    F_=(np.array(f)[None]+np.arange(n)[:,None,None]*2*k).reshape(-1,3);return V_.reshape(-1,12),F_.astype(np.uint32)
def stars(n=1700,R=138.,seed=4):
    r=np.random.default_rng(seed);d=norm(r.normal(size=(n,3)));d[:,1]=np.abs(d[:,1])*.96+.05;d=norm(d);x=norm(np.cross(d,[.2,.9,.1]));y=np.cross(d,x);s=(.045*(1-r.random(n))**-.42).clip(0,.30)[:,None];v=np.zeros((n,3,12),np.float32)
    for k in range(3):t=2.094*k;v[:,k,:3]=d*R+(x*math.cos(t)+y*math.sin(t))*s
    v[...,3:6]=-d[:,None];w=r.random((n,1,1));v[...,6:9]=np.array([.75,.85,1.])*(1-w)+np.array([1.,.86,.66])*w;v[...,9]=.8;v[...,10]=(1.2*(1-r.random(n))**-.55).clip(0,14)[:,None];return v.reshape(-1,12),np.arange(n*3,dtype=np.uint32).reshape(-1,3)
def lake():
    w=build();cold(w);light(w,'night',24,1);w.real=Tr.Real();w.star=stars()
    def play(lv,rad=.011):
        """light her strings. lv: 47 numbers, 0 dark"""
        lv=np.asarray(lv,float);k=lv>.004;col=np.array([ROSE if i%7==0 else DEEP if i%7==3 else GOLD for i in range(47)]);w.thing(1,*(tubes(w.S47[k],rad*(1+.5*np.minimum(lv[k],1.5)),(col[k]+.03)*(3.4*lv[k])[:,None]) if k.any() else (None,)))
    def glow(lv,power=1.):
        """the lamps that go with the strings: one for each pair of ribs, one for the mouth"""
        o=[];lv=np.asarray(lv,float);col=np.array([ROSE if i%7==0 else DEEP if i%7==3 else GOLD for i in range(47)])
        for j in range(14):
            i=[a for a,q in enumerate(w.which) if q in(f'rib{j}L',f'rib{j}R')];c=(col[i]*lv[i,None]).sum(0)
            if c.sum()>.01:o.append((tuple(w.rib[j]),.10,tuple(c*power*.9),0.))
        i=[a for a,q in enumerate(w.which) if q.startswith('mouth')];c=(col[i]*lv[i,None]).sum(0)
        if c.sum()>.01:o.append((tuple(w.S47[i].mean((0,1))),.12,tuple(c*power*.35),0.))
        return o
    w.play,w.glow=play,glow;w.blk={};w.reach={};return w
def cold(w,north=1.):
    w.mood('night',**NIGHTICE);S=w.S;S.spare[0]=0.;S.spare[3]=1.;S.spare[4]=north;S.vc[:]=[.2,0,.2];S.vr=9.5;S.void_=0.
if __name__=='__main__':
    w=lake();w.S.time=3.;I=[];lv=np.full(47,.5)
    for eye,to,fov,l in(([.15,.16,1.5],[0,.42,0],66,0),([0,12.5,3.5],[0,-1,-.1],62,1),([-7,1.6,2.5],[2,-1.2,-.4],60,1),([1.5,2.2,.4],[1.5,0,.1],50,.12)):
        cold(w);w.thing(3,*w.star);w.play(lv*l);P=Tr.Pose(at=(0,0,.3),yaw=.3,hands=[(-.12,.07,.08),(.12,.07,.08)]);w.thing(0,*w.real.pose(P,dew=0));w.lamps(w.glow(lv*l)+[((.1,.10,.5),.02,(.004,.13,.12),0.)]);w.commit();t=time.time();im=grade(w.shot(look(eye,to,fov),800,450,3,seed=1),2.,grain=0.);print(f'{time.time()-t:.1f}s');I.append(im)
    save('/home/claude/work/lake.jpg',np.vstack([np.hstack(I[:2]),np.hstack(I[2:])]),90)
