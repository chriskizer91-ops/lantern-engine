"""P2: trees with branches and leaves, made from numbers, for the moment we rise through the treetops.   python3 trees.py → data/parts/P2/trees.npz
   Each kind in two finenesses. Attributes per point: colour (root of the light share, bytes), open sky, direction, kind (0 bark, 1 leaf, 2 blossom)."""
import numpy as np,math,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));D=ROOT+'/data/parts/P2/'
AT=np.dtype([('c','u1',3),('ao','u1'),('n','i1',3),('k','u1')]);U=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
class Bag:
    def __init__(s):s.V=[];s.A=[];s.F=[];s.n=0
    def add(s,V,F,c,ao,n,k):
        V=np.asarray(V,np.float32);a=np.zeros(len(V),AT);a['c']=np.clip(np.sqrt(np.broadcast_to(c,(len(V),3)))*255,0,255);a['ao']=np.clip(np.broadcast_to(ao,len(V))*255,0,255);a['n']=np.clip(U(np.asarray(n))*127,-127,127);a['k']=k;s.V.append(V);s.A.append(a);s.F.append(np.asarray(F,np.int32)+s.n);s.n+=len(V)
    def out(s):return np.concatenate(s.V),np.concatenate(s.A),np.concatenate(s.F)
def tube(B,P,r,m,c,ao,rough=0.,rng=None):
    P=np.asarray(P,float);T=U(np.gradient(P,axis=0));a=np.array([1.,.13,.07]);x=U(np.cross(T,a));y=np.cross(T,x);t=np.linspace(0,2*np.pi,m,endpoint=False);d=np.cos(t)[None,:,None]*x[:,None]+np.sin(t)[None,:,None]*y[:,None];rr=np.broadcast_to(r,len(P))[:,None]*np.ones(m)
    if rough:rr=rr*(1+rough*rng.normal(0,1,rr.shape))
    V=P[:,None]+d*rr[...,None];n=len(P);i=np.arange(n*m).reshape(n,m);j=np.roll(i,-1,1);F=np.concatenate([np.stack([i[:-1],i[1:],j[1:]],-1).reshape(-1,3),np.stack([i[:-1],j[1:],j[:-1]],-1).reshape(-1,3)]);cc=np.asarray(c)
    if cc.ndim==1:cc=cc*(np.ones((n*m,1)) if rng is None else np.exp(rng.normal(0,.28,(n*m,1))))
    B.add(V.reshape(-1,3),F,cc,np.repeat(np.broadcast_to(ao,n),m),d.reshape(-1,3),0)
def leaves(B,P,N,s,c,ao,k,rng,asp=.55):
    """folded leaves: two triangles each. P place, N direction of the face, s length"""
    n=len(P);a=U(np.cross(N,U(rng.normal(size=(n,3)))));b=np.cross(U(N),a);s=np.broadcast_to(s,n)[:,None];f=U(N)*s*.10;V=np.stack([P-a*s*.5,P+b*s*asp*.5+f,P+a*s*.5,P-b*s*asp*.5+f],1);i=np.arange(n)[:,None]*4;F=np.concatenate([i+[0,1,2],i+[0,2,3]]);n1=U(U(N)[:,None]+np.stack([0*b,-b*.35,0*b,b*.35],1));B.add(V.reshape(-1,3),F,np.repeat(c,4,0),np.repeat(ao,4),n1.reshape(-1,3),k)
def curve(p0,d,l,n,rng,up=.25,wob=.12):
    P=[np.asarray(p0,float)];d=U(np.asarray(d,float))
    for i in range(n):d=U(d+np.array([0,0,up/n])+rng.normal(0,wob,3)/math.sqrt(n));P.append(P[-1]+d*l/n)
    return np.array(P)
BARK=np.array([.050,.036,.030]);GREEN=np.array([.050,.088,.020])
def hard(seed,H,R,r0,lod,base=.42,trunk=True,dens=1.,green=GREEN,leafs=.23,wist=0):
    """a broad-leaved tree: a long bare trunk, limbs in a rounded crown"""
    r=np.random.default_rng(seed);B=Bag();z=np.linspace(-.6,H*.93,26);P=np.stack([np.cumsum(r.normal(0,.05,26))*.55,np.cumsum(r.normal(0,.05,26))*.55,z],1);P[:,:2]-=P[1,:2];rad=r0*(1-.80*np.clip(z/H,0,1)**.9)*(1+.55*np.exp(-np.maximum(z,0)/.8))
    if trunk:tube(B,P,rad,14 if lod==0 else 6,BARK,.6*np.ones(26),.03,r)
    Q=[];n=int((30 if lod<2 else 22)*dens);cl=[]
    for i in range(n):
        f=(i+.5)/n;h=base+(.97-base)*f**.85;p=np.array([np.interp(h*H,z,P[:,j]) for j in range(3)]);a=i*2.39996+r.normal(0,.3);prof=math.sin(math.pi*(.20+.78*((h-base)/(1-base))))**.75;l=R*max(prof,.22)*r.uniform(.8,1.15);el=math.radians(14+58*((h-base)/(1-base))**1.3+r.normal(0,7));C=curve(p,[math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)],l,7,r,.30,.22)
        if lod<2:tube(B,C,np.linspace(.13,.02,8)*(l/R)*(r0/.45)**.5,5 if lod==0 else 3,BARK*1.1,.5,0,r)
        for j in range(6):
            t=.32+.68*(j+.6)/6.4;q=np.array([np.interp(t*7,np.arange(8),C[:,e]) for e in range(3)]);b=a+(1 if j%2 else -1)*r.uniform(.5,1.2);e2=el*.6+r.normal(0,.3);S=curve(q,[math.cos(b)*math.cos(e2),math.sin(b)*math.cos(e2),math.sin(e2)+.1],l*r.uniform(.22,.42)*(1.2-.5*t),4,r,.15,.3)
            if lod==0:tube(B,S,np.linspace(.035,.008,5),3,BARK*1.2,.5,0,r)
            cl+=[S[2],S[3],S[4]]
        cl+=[C[-1],C[-2]]
    cl=np.array(cl);m=np.array([0,0,H*(base+.30)]);k=int((58 if lod==0 else 13 if lod==1 else 4)*dens);X=np.repeat(cl,k,0);w=np.repeat(r.uniform(.36,.72,len(cl)),k)[:,None]*(R/6)**.5;X=X+r.normal(0,1,X.shape)*w*np.array([1,1,.62]);out=U((X-m)*np.array([1,1,.9]));dep=np.clip(np.linalg.norm((X-m)/np.array([R,R,H*(1-base)*.62]),axis=1),0,1.2);N=U(out*.7+np.array([0,0,.55])+r.normal(0,.55,X.shape));ao=np.clip(.12+.88*(dep/1.0)**2.2,0,1)*np.clip(.55+.5*out[:,2],.25,1);c=green*np.exp(np.repeat(r.normal(0,.16,len(cl)),k)[:,None]+r.normal(0,.22,(len(X),1)))*(1+np.array([.13,.03,-.06])*np.repeat(r.normal(0,.5,len(cl)),k)[:,None])
    leaves(B,X,N,leafs*r.uniform(.7,1.3,len(X))*(1 if lod==0 else 2.0 if lod==1 else 3.6),np.maximum(c,.002),ao,1,r)
    if wist:                                                                                          # wisteria over the lower limbs: hanging bunches, violet, paler at the top
        q=cl[(cl[:,2]<H*(base+.33))&(np.hypot(cl[:,0],cl[:,1])>R*.35)];q=q[r.integers(0,len(q),wist)]+r.normal(0,.45,(wist,3));L=r.uniform(.45,1.25,wist);m=46 if lod==0 else 12;t=r.random((wist,m))**.8;w=(.105*(1-t)+.012);a=r.uniform(0,6.28,(wist,m));X=np.stack([q[:,None,0]+np.cos(a)*w,q[:,None,1]+np.sin(a)*w,q[:,None,2]-t*L[:,None]],-1).reshape(-1,3);N=np.stack([np.cos(a),np.sin(a),.2+0*a],-1).reshape(-1,3);t=t.reshape(-1,1);c=(np.array([.40,.28,.50])*(1-t)+np.array([.23,.11,.32])*t)*np.exp(r.normal(0,.2,(len(X),1)));leaves(B,X,N+r.normal(0,.4,N.shape),(.085 if lod==0 else .17)*r.uniform(.8,1.3,len(X)),c,np.full(len(X),.8),2,r,.8)
    return B.out()
def fir(seed,H,R,lod,base=.16):
    """hemlock or spruce: a cone of drooping sprays"""
    r=np.random.default_rng(seed);B=Bag();z=np.linspace(-.5,H,14);tube(B,np.stack([0*z,0*z,z],1),.011*H*(1-np.clip(z/H,0,1)*.96),8 if lod==0 else 4,BARK*.8,.4,0,r);W=[46,30,17][lod];green=np.array([.020,.040,.020])
    P=[];Nn=[];S=[];ao=[];C=[]
    for i in range(W):
        f=(i+.5)/W;h=H*(base+(1-base)*f**.92);l=R*(1-f)**.78*1.0+.12;nb=[8,7,6][lod]
        for b in range(nb):
            a=i*1.7+b*2*math.pi/nb+r.normal(0,.2);ll=l*r.uniform(.72,1.15);m=int([40,9,4][lod]*max(.35,(1-f)**.5));t=np.clip(np.linspace(.14,1,m)+(r.normal(0,.012,m) if lod==0 else 0),0,1);d=np.array([math.cos(a),math.sin(a)]);dr=(.10+.35*(1-f))*ll;x=d[None]*(t*ll)[:,None];zz=h+.10*ll*t-dr*t**2.1;side=np.array([-d[1],d[0]])
            for s in(-1,1):
                ln=ll*.42*(1-t*.62)*(r.uniform(.35,1.25,m)*(r.random(m)<.90) if lod==0 else r.uniform(.7,1.2,m))+.07;tip=np.stack([x[:,0]+s*side[0]*ln+d[0]*ln*.55,x[:,1]+s*side[1]*ln+d[1]*ln*.55,zz-.28*ln],1);ro=np.stack([x[:,0],x[:,1],zz],1);wd=ll/m*[1.25,.75,1.0][lod]+.02;dz=.30*ln*(r.uniform(.3,1.9,m) if lod==0 else 1);tip[:,2]+=.28*ln-dz;P.append(np.stack([ro-np.c_[d[None]*wd*.5*np.ones((m,1)),np.zeros(m)],ro+np.c_[d[None]*wd*.5*np.ones((m,1)),np.zeros(m)-.0],tip],1));Nn.append(np.repeat(U(np.array([d[0]*.5,d[1]*.5,.75])[None]+r.normal(0,.12,(m,3))),3,0));ao.append(np.repeat(np.clip(.12+.88*t**1.4,0,1),3)*(.55+.45*f));C.append(np.repeat(green*np.exp(r.normal(0,.25,(m,1)))*(1+.5*t[:,None]),3,0))
    V=np.concatenate(P).reshape(-1,3);B.add(V,np.arange(len(V)).reshape(-1,3),np.concatenate(C),np.concatenate(ao),np.concatenate(Nn),1);return B.out()
def shrub(seed,lod):
    r=np.random.default_rng(seed);B=Bag();n=[2600,700,220][lod];d=U(r.normal(size=(n,3)));d[:,2]=np.abs(d[:,2])*1.25-.28;X=d*np.array([1.5,1.5,1.7])*r.uniform(.55,1.05,(n,1))*(1+.25*np.sin(5*d[:,:1]+seed)*np.sin(4*d[:,1:2]));leaves(B,X,U(d+r.normal(0,.5,d.shape)+[0,0,.4]),[.17,.32,.6][lod]*r.uniform(.7,1.3,n),np.array([.030,.055,.016])*np.exp(r.normal(0,.3,(n,1))),np.clip(np.linalg.norm(X/1.7,axis=1),.15,1)**2,1,r);return B.out()
KIND=[('hard',dict(seed=1,H=33.,R=6.2,r0=.62)),('hard',dict(seed=2,H=29.,R=6.8,r0=.50,base=.36)),('hard',dict(seed=3,H=36.,R=5.8,r0=.70,base=.50)),('hard',dict(seed=4,H=25.,R=5.4,r0=.36,base=.34,green=np.array([.054,.090,.019]))),('fir',dict(seed=5,H=34.,R=4.3)),('fir',dict(seed=6,H=27.,R=3.7)),('shrub',dict(seed=7)),('hard',dict(seed=8,H=24.,R=6.6,r0=.45,base=.30,wist=520)),('hard',dict(seed=9,H=30.,R=6.6,r0=.55,base=.34,wist=620))]
def meshes():
    """[kind][fineness] → points, attributes, triangles"""
    f=D+'trees.npz'
    if not os.path.exists(f):
        o={}
        for i,(k,a) in enumerate(KIND):
            for l in range(3):V,A,F=globals()[k](lod=l,**a);o[f'V{i}_{l}'],o[f'A{i}_{l}'],o[f'F{i}_{l}']=V,A,F
        os.makedirs(D,exist_ok=True);np.savez(f,**o)
    z=np.load(f);return [[(z[f'V{i}_{l}'],z[f'A{i}_{l}'],z[f'F{i}_{l}']) for l in range(3)] for i in range(len(KIND))]
if __name__=='__main__':
    if os.path.exists(D+'trees.npz'):os.remove(D+'trees.npz')
    for (k,a),m in zip(KIND,meshes()):print(k,a.get('H'),[len(q[2]) for q in m])
