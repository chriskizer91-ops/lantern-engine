"""The luna moth, grown from numbers (measured off photographs of living ones). Unit: millimetre.
   Moth axes: f forward (the way the face looks), l sideways (l>0 is the side the lens sees), d up over the back. The origin is the middle of the head, level with the eyes.
   python3 body.py  →  data/moth/parts/*.npz (skin, wool, eyes, feelers, legs), still in moth axes; scene.py puts them on the flower"""
import numpy as np,math,sys,os,time
from scipy.spatial import cKDTree
H='/home/user/lantern-engine/one_drop';D=H+'/data/moth/parts/'
unit=lambda a:np.asarray(a,float)/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
EYE=np.array([0.05,1.42,0.]);ER=np.array([1.36,1.27,1.45])                                 # near eye: middle, half axes
# ---------------------------------------------------------------- the solid body: soft union of egg shapes. each has a region
def rot(a):c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return np.array([[c,0,s],[0,1,0],[-s,0,c]])   # turn in the f-d plane, +a lifts the front… (f→d)
REG=['core','frons','vertex','ring','palp','cheek','collar','thorax','pleura','band']
EGGS=[# region, middle, half axes, turn, softness
 ('core',(.05,0,.05),(1.15,1.55,1.75),0),
 ('frons',(.66,0,.05),(.92,1.12,2.02),0),
 ('vertex',(-.10,0,1.95),(.75,.95,.50),0),
 ('ring',(-1.05,1.0,.30),(.78,1.16,1.95),0),('ring',(-1.05,-1.0,.30),(.78,1.16,1.95),0),
 ('palp',(.36,.40,-2.45),(.66,.36,.80),0),('palp',(.36,-.40,-2.45),(.66,.36,.80),0),
 ('cheek',(-.35,1.05,-2.20),(1.10,.95,.72),0),('cheek',(-.35,-1.05,-2.20),(1.10,.95,.72),0),
 ('collar',(-3.15,0,.80),(2.3,3.5,2.95),0),
 ('thorax',(-6.6,0,-1.2),(4.9,4.4,5.2),0),
 ('pleura',(-3.4,1.9,-4.7),(3.1,2.5,4.2),0),('pleura',(-4.3,-1.6,-5.4),(2.7,2.2,3.7),0)]
def egg(p,name,c,r):
    q=p-np.array(c)
    if name=='frons':                                                                    # leaning shield, narrower below
        n=unit([.96,0,.275]);a=unit([.275,0,-.96]);u=q@n;w=q@a;v=q[...,1];wide=np.interp(w,[-2.2,-1.2,0,1.2,2.2],[1.0,1.08,1.04,.84,.62]);k=np.sqrt((u/r[0])**2+(v/(r[1]*wide))**2+(w/r[2])**2+1e-9);return (k-1)*min(r)
    k=np.sqrt(((q/np.array(r))**2).sum(-1)+1e-9);return (k-1)*min(r)*(.6+.4*k if False else 1)
def field(p,soft=.28):
    """distance (about), and how much each region owns the place"""
    L=[(n,egg(p,n,c,r)) for n,c,r,_ in EGGS];d=np.stack([x for _,x in L],-1);w=np.exp(-d/soft*1.0);s=-soft*np.log(w.sum(-1));own=np.zeros(p.shape[:-1]+(len(REG),));ow=np.exp(-d/.12);ow/=ow.sum(-1,keepdims=True)
    for j,(n,_) in enumerate(L):own[...,REG.index(n)]+=ow[...,j]
    return s,own
class Waves:
    """smooth random hills in space, about -1…1, k values at once"""
    def __init__(s,seed,size,k=3,n=26):r=np.random.default_rng(seed);s.k=unit(r.normal(0,1,(k,n,3)))*(2*np.pi/(size*np.exp(r.uniform(-.5,.5,(k,n,1)))));s.p=r.uniform(0,2*np.pi,(k,n));s.a=np.sqrt(2/n)
    def __call__(s,p):return np.stack([(np.sin(p@a.T+b)).sum(-1)*s.a for a,b in zip(s.k,s.p)],-1)
LUMP=Waves(3,2.6,1);LUMP2=Waves(4,1.0,1)
def solid(p):
    s,o=field(p);wool=o[...,REG.index('collar')]+o[...,REG.index('thorax')]+o[...,REG.index('pleura')];s=s-(.10*LUMP(p)[...,0]+.035*LUMP2(p)[...,0])*(wool*.9+.1*0);return s,o
def skin(step=.11):
    from skimage.measure import marching_cubes
    lo=np.array([-12.,-7,-10]);hi=np.array([4.,7,5.2]);n=((hi-lo)/step).astype(int);ax=[lo[i]+np.arange(n[i])*step for i in range(3)];V=np.zeros(n,np.float32)
    for i,x in enumerate(ax[0]):
        Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij');V[i]=solid(np.stack([np.full_like(Y,x),Y,Z],-1))[0]
    v,f,_,_=marching_cubes(V,0.);v=v*step+lo;return v,f
def normal(p,e=.03):return unit(np.stack([solid(p+np.eye(3)[i]*e)[0]-solid(p-np.eye(3)[i]*e)[0] for i in range(3)],-1))
# ---------------------------------------------------------------- wool
CREAM=np.array([.945,.940,.925]);PLUM=np.array([.155,.058,.066]);DARK=np.array([.034,.011,.014])
#            length  spread  lift°  wide(µm) tuft  curl   per mm²
STYLE=dict(core=(.5,.25,30,14,.4,.02,300),frons=(.27,.42,6,8,.50,.012,10500),vertex=(.55,.38,34,9.5,.75,.03,2600),ring=(.42,.25,28,14,.55,.012,2400),palp=(.36,.38,22,8.5,.70,.030,4200),cheek=(.44,.38,24,9,.70,.035,3200),collar=(1.15,.32,25,9.5,.72,.05,1800),thorax=(1.35,.30,28,10,.70,.055,1300),pleura=(1.25,.32,34,10,.66,.06,1300),band=(.9,.3,30,14,.6,.03,1000))
def comb(p,n,o):
    """which way the wool lies"""
    R=lambda k:o[:,REG.index(k)][:,None];side=np.sign(p[:,1:2]);side[side==0]=1;q=p-EYE*np.concatenate([0*side,side,0*side],1)
    away=q*[.55,.25,.8]+np.array([-1.0,0,0])                                              # out of the eye and backwards
    t=R('core')*[-1,0,0]+R('frons')*np.concatenate([.27+0*side,.16*p[:,1:2],-.96+0*side],1)+R('vertex')*np.concatenate([.35+0*side,.3*p[:,1:2],.9+0*side],1)+R('ring')*unit(away)+R('palp')*np.array([.80,0,-.62])+R('cheek')*np.array([.25,0,-1.])
    down=ss(2.,-5.,p[:,2:3]);t=t+(R('collar'))*(unit(away)*(1-.5*down)+np.array([-.55,0,-.75])*down)+R('thorax')*(np.array([-1.,0,-.25])*(1-down)+np.array([-.55,0,-.85])*down)+R('pleura')*np.array([-.30,0,-.95])
    return t
W1=Waves(11,1.7,3);W2=Waves(12,.55,3);W3=Waves(13,3.,3)
def grow(rng,p,n,o,strays=.045):
    """hairs from roots p. returns points (N,K,3), half widths (N,K), and which are strays"""
    N=len(p);K=9;st=np.array([STYLE.get(k,STYLE['core']) for k in REG]);S=o@st;s=np.linspace(0,1,K)
    def lay(p,n,o,S,rng,loose):
        t=unit(comb(p,n,o));fr=1-.68*o[:,REG.index('frons')][:,None];t=t+fr*(W1(p)*.30+W2(p)*.22+rng.normal(0,1,p.shape)*(.10+.16*loose)[:,None]);t=t-n*(t*n).sum(1,keepdims=True);t=unit(t);b=np.cross(n,t)
        tuft=o[:,REG.index('frons')]*ss(-1.2,-2.0,p[:,2])*.4;L=S[:,0]*np.exp(rng.normal(0,1,len(p))*S[:,1])*(1+.25*W3(p)[:,0])*(1+.75*tuft);lift=np.radians(np.clip(S[:,2]*(1+.25*W2(p)[:,1])+rng.normal(0,7,len(p))*(.4+loose),4,80));turn=rng.normal(0,.35,len(p))*loose
        a=lift[:,None]*(1-.75*s[None]**.8);tw=turn[:,None]*s[None];dr=np.cos(a)[...,None]*(np.cos(tw)[...,None]*t[:,None]+np.sin(tw)[...,None]*b[:,None])+np.sin(a)[...,None]*n[:,None];x=np.concatenate([np.zeros((len(p),1,3)),np.cumsum((dr[:,1:]+dr[:,:-1])/2/(K-1),1)],1)*L[:,None,None];return p[:,None]+x,L,t,b
    X,L,t,b=lay(p,n,o,S,rng,np.ones(N))
    # tufts
    m=max(8,int(N/38));ci=rng.choice(N,m,replace=False);G,_,_,_=lay(p[ci],n[ci],o[ci],S[ci],rng,np.zeros(m));d,j=cKDTree(p[ci]).query(p);tight=S[:,4]*rng.uniform(.55,1.25,m)[j]*np.exp(-(d/.35)**2);k=np.clip(tight,0,.95)[:,None]*s[None]**1.3
    X=X*(1-k[...,None])+(G[j]+(p-p[ci][j])[:,None]*(1-.55*s[None,:,None]))*k[...,None]
    m2=max(6,int(N/210));c2=rng.choice(N,m2,replace=False);G2,_,_,_=lay(p[c2],n[c2],o[c2],S[c2],rng,np.zeros(m2));d2,j2=cKDTree(p[c2]).query(p);big=o[:,[REG.index(q) for q in('collar','thorax','pleura','palp','cheek')]].sum(1);k2=np.clip(rng.uniform(.15,.75,m2)[j2]*np.exp(-(d2/.62)**2)*big,0,.8)[:,None]*s[None]**1.7;X=X*(1-k2[...,None])+(G2[j2]+(p-p[c2][j2])[:,None]*(1-.40*s[None,:,None]))*k2[...,None]
    # curl and crimp
    ph=rng.uniform(0,2*np.pi,(N,2));fr=rng.uniform(.6,1.7,(N,2));am=(S[:,5]*rng.lognormal(0,.5,N))[:,None]*s[None]**1.2;X=X+(am*np.sin(2*np.pi*fr[:,:1]*s[None]+ph[:,:1]))[...,None]*b[:,None]+(am*np.cos(2*np.pi*fr[:,1:]*s[None]+ph[:,1:]))[...,None]*n[:,None]
    # the wild ones
    w=np.where(rng.random(N)<strays)[0];nn=len(w);dr=unit(t[w]+n[w]*rng.uniform(.3,1.5,(nn,1))+rng.normal(0,.5,(nn,3)));bend=unit(rng.normal(0,1,(nn,3)))*rng.uniform(0,.5,(nn,1));l=S[w,0]*rng.uniform(.6,1.25,nn);wild=np.zeros(N,bool);wild[w]=True
    X[w]=p[w][:,None]+(dr[:,None]*s[None,:,None]+bend[:,None]*(s[None,:,None]**2))*l[:,None,None]
    wd=S[:,3]*1e-3/2*rng.lognormal(0,.28,N);prof=np.interp(s,[0,.15,.55,.85,1],[.55,.85,1.,.72,.12]);return X,wd[:,None]*prof[None],wild
def off_eye(X):
    """no hair goes through an eye: it lies on it"""
    for e in(EYE,EYE*[1,-1,1]):
        q=(X-e)/(ER+.012);r=np.linalg.norm(q,axis=-1);k=(r<1);X[k]=e+(q[k]/np.maximum(r[k],1e-6)[:,None])*(ER+.012)
    return X
def colour(rng,p,o,X,wild):
    """each hair its own colour, root to tip"""
    N=len(p);R=lambda k:o[:,REG.index(k)][:,None];s=np.linspace(0,1,X.shape[1])[None,:,None];n1=W1(p)[:,:1];n3=W3(p)[:,1:2]
    warm=np.clip(.28+.35*n3+.2*n1+rng.normal(0,.20,(N,1)),0,1);cream=CREAM*(1-warm)+np.array([.925,.885,.79])*warm
    fr=np.clip(.42+.3*n1+rng.normal(0,.22,(N,1)),0,1);frons=np.array([.95,.94,.90])*(1-fr)+np.array([.94,.89,.76])*fr
    gold=(ss(-.9,-2.1,p[:,2:3]+rng.normal(0,.22,(N,1))));frons=frons*(1-gold*.35)+np.array([.80,.60,.34])*np.exp(rng.normal(0,.2,(N,1)))*gold*.35
    wool=R('collar')+R('thorax')+R('pleura')
    # brown-plum reaches a little way into the white round the eye and under it
    side=np.sign(p[:,1:2]);near=np.linalg.norm((p-EYE*np.concatenate([0*side,side,0*side],1))/ER,axis=1)[:,None];edge=ss(1.62,1.28,near+rng.normal(0,.07,(N,1)))*ss(1.6,.2,p[:,2:3]*.6)
    low=ss(-1.75,-2.45,p[:,2:3]+rng.normal(0,.2,(N,1)));plum=PLUM*np.exp(rng.normal(0,.30,(N,1)));dark=DARK*np.exp(rng.normal(0,.35,(N,1)));brown=np.array([.19,.092,.088])*np.exp(rng.normal(0,.30,(N,1)))
    cheek=brown*(1-.88*low)+cream*.88*low
    c=R('core')*dark+R('frons')*frons+R('vertex')*frons*1.02+R('ring')*(dark*.75+plum*.25)+R('palp')*(brown*.62+plum*.38)+R('cheek')*cheek+wool*cream
    c=c*(1-edge*wool*.8)+brown*edge*wool*.8
    bl=ss(-1.3,-.3,p[:,2:3]-1.7+.9*(p[:,:1]+7.6)/3*0);band=R('collar')*0
    tip=1+.0*s;C=c[:,None]*tip;pt=R('palp')+R('ring')+R('cheek');C=C*(1+pt[:,None]*1.3*s**2)+pt[:,None]*np.array([.05,.035,.03])*s**2*rng.random((N,1,1))                       # plum hairs are paler at the tip
    C=C*(.72+.28*np.minimum(1,s*2.2));odd=rng.random(N)<.012;C[odd]=C[odd]*.25+PLUM*.3;return np.clip(C,0,.93)
def wool(rng,v,f,dens=1.,keep=None):
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];A=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;m=(a+b+c)/3;_,o=solid(m);st=np.array([STYLE.get(k,STYLE['core'])[6] for k in REG]);w=A*(o@st)*dens
    if keep is not None:w=w*keep(m)
    N=int(w.sum());k=rng.choice(len(f),N,p=w/w.sum());r=np.sqrt(rng.random(N));u=rng.random(N);p=a[k]*(1-r)[:,None]+b[k]*(r*(1-u))[:,None]+c[k]*(r*u)[:,None]
    for e in(EYE,EYE*[1,-1,1]):ok=np.linalg.norm((p-e)/ER,axis=1)>1.0;p=p[ok]
    n=normal(p);_,o=solid(p);X,R,wild=grow(rng,p,n,o);X=off_eye(X);C=colour(rng,p,o,X,wild);return X.astype(np.float32),R.astype(np.float32),C.astype(np.float32)
# ---------------------------------------------------------------- the abdomen: seven soft rings, a row of rosy spots down each side
def abdomen(rng,n=110000,L=16.5):
    t=np.linspace(0,1,90);a=np.linspace(0,2*np.pi,48,endpoint=False);ax=unit([-.46,0,-.89]);A0=np.array([-7.6,0,-4.6]);u1=np.array([0,1.,0]);u2=np.cross(ax,u1);bend=np.array([-1.,0,.5])
    axis=lambda t:A0+ax*(t*L)[...,None]+bend*((t**2)*1.6)[...,None];rad=lambda t:(4.3*np.interp(t,[0,.15,.45,.75,.92,1],[.90,1.,.98,.74,.42,.10]))*(1+.035*np.cos((t*7.2-.5)*2*np.pi));P=axis(t)[:,None]+rad(t)[:,None,None]*(np.cos(a)[None,:,None]*u1+np.sin(a)[None,:,None]*u2);i=np.arange(90*48).reshape(90,48);j=np.roll(i,-1,1);f=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
    pt=np.interp(np.linspace(0,1,500),t,rad(t));c=np.cumsum(pt);c/=c[-1];q=np.interp(rng.random(n),c,np.linspace(0,1,500));g=rng.uniform(0,2*np.pi,n);out=np.cos(g)[:,None]*u1+np.sin(g)[:,None]*u2;p=axis(q)+rad(q)[:,None]*out;s=np.linspace(0,1,7);w1=W1(p);T=unit(ax+.13*w1+rng.normal(0,.12,(n,3)));l=(1.02+.10*W3(p)[:,0])*rng.lognormal(0,.25,n);li=np.radians(np.clip(24+4*w1[:,1]+rng.normal(0,9,n)+9*np.cos((q*7.2-.5)*2*np.pi),6,70));an=li[:,None]*(1-.75*s[None]);d=np.cos(an)[...,None]*T[:,None]+np.sin(an)[...,None]*out[:,None];X=np.concatenate([np.zeros((n,1,3)),np.cumsum((d[:,1:]+d[:,:-1])/2/6,1)],1)*l[:,None,None]+p[:,None]
    warm=np.clip(.4+.3*w1[:,:1]+rng.normal(0,.2,(n,1)),0,1);C=CREAM*(1-warm*.6)+np.array([.93,.89,.80])*warm*.6;ring=(q*7.2-.5)%1;sp=np.exp(-((ring-.5)/.20)**2-((np.abs(np.cos(g))-.93)/.10)**2)*(np.sin(g)<.5)*(q<.85);C=C*(1-sp[:,None]*.5)+np.array([.60,.28,.38])*sp[:,None]*.5;C=np.repeat(C[:,None],7,1)*(.75+.25*np.minimum(1,s*2.2))[None,:,None];R=np.repeat((6.5e-3*rng.lognormal(0,.25,n))[:,None],7,1)*np.interp(s,[0,.2,.7,1],[.6,1,.9,.15]);return P.reshape(-1,3),f,X,R,np.clip(C,0,.93)
# ---------------------------------------------------------------- the eye: every lens its own small dome
def eye(seed=5,n=38,sag=1.15e-3,groove=1.6e-3):
    from scipy.spatial import SphericalVoronoi
    rng=np.random.default_rng(seed);G_=(1+5**.5)/2;V0=unit(np.array([(-1,G_,0),(1,G_,0),(-1,-G_,0),(1,-G_,0),(0,-1,G_),(0,1,G_),(0,-1,-G_),(0,1,-G_),(G_,0,-1),(G_,0,1),(-G_,0,-1),(-G_,0,1)],float));F0=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    P=[]
    for a,b,c in V0[F0]:
        i,j=np.meshgrid(np.arange(n+1),np.arange(n+1),indexing='ij');k=i+j<=n;i,j=i[k]/n,j[k]/n;P.append(a*(1-i-j)[:,None]+b*i[:,None]+c*j[:,None])
    P=unit(np.concatenate(P));P=P[np.unique(np.round(P,6),axis=0,return_index=True)[1]];Q=np.linalg.qr(rng.normal(0,1,(3,3)))[0];P=P@Q
    sp=math.sqrt(4*np.pi/len(P)/.866);W=Waves(seed,.9,3);W_=Waves(seed+1,.22,3);P=unit(P+W_(P)*sp*.35+rng.normal(0,1,P.shape)*sp*.06)
    for _ in range(14):
        sv=SphericalVoronoi(P,1.,np.zeros(3),1e-9);sv.sort_vertices_of_regions();c=np.array([sv.vertices[r].mean(0) for r in sv.regions]);P=unit(P+(c-P)*1.5+rng.normal(0,1,P.shape)*sp*.010)
    sv=SphericalVoronoi(P,1.,np.zeros(3),1e-9);sv.sort_vertices_of_regions();V=[];F=[];AX=[];RD=[];RR=[];off=0;size=[]
    rings=(1.,.80,.50)
    for i,r in enumerate(sv.regions):
        if P[i,1]<-.42:continue
        q=sv.vertices[r]*ER;m=len(q);c=P[i]*ER;nn=unit(P[i]/ER);R=np.linalg.norm(q-c,axis=1).mean();size.append(R);h=sag*rng.uniform(.8,1.2)
        tilt=rng.normal(0,.012,3);nt=unit(nn+tilt)
        v=[c+(q-c)*k+nt*(h*(1-k*k)-(groove if k==1. else 0)) for k in rings]+[(c+nt*h)[None]];v=np.concatenate(v);j=np.arange(m);jn=(j+1)%m;f=[]
        for a in(0,1):f+=[np.stack([a*m+j,a*m+jn,(a+1)*m+jn],1),np.stack([a*m+j,(a+1)*m+jn,(a+1)*m+j],1)]
        f.append(np.stack([2*m+j,2*m+jn,np.full(m,3*m)],1));f=np.concatenate(f)
        if np.dot(np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]),nn)<0:f=f[:,::-1]
        V.append(v);F.append(f+off);off+=len(v);AX.append(np.repeat(nn[None],len(v),0));RD.append(np.full(len(v),rng.random()));RR.append(np.concatenate([np.repeat(rings,m),[0.]]))
    size=np.array(size)*3**.5*1000;print('lenses in one eye',len(size),'width across, µm: mean',size.mean().round(1),'5-95 %',np.percentile(size,[5,95]).round(1));return dict(v=np.concatenate(V),f=np.concatenate(F),ax=np.concatenate(AX),rnd=np.concatenate(RD),rr=np.concatenate(RR))
def loose(rng,n=17):
    """scales the moth has lost, lying on its eye, as on every real one"""
    X=[];R=[];C=[];s=np.linspace(0,1,9)
    for i in range(n):
        a=rng.uniform(0,2*np.pi);r=math.sqrt(rng.random())*.86;q=unit([r*math.cos(a),math.sqrt(1-r*r),r*math.sin(a)]);t=unit(np.cross(q,rng.normal(0,1,3)));b=np.cross(q,t);L=rng.uniform(.18,.55) if i%5 else rng.uniform(.6,1.1);c=rng.normal(0,.5);o=unit(q+(t*(s-.5)[:,None]*L+b*(c*(s-.5)**2*L)[:,None])/1.36);h=.010+rng.uniform(.0,.05)*s**2;X.append(EYE+o*(ER+h[:,None]));w=rng.uniform(.006,.012) if i%5 else .004;R.append(w*np.interp(s,[0,.2,.6,.9,1],[.4,.9,1.,.6,.15]));k=rng.random();C.append(np.repeat(((np.array([.86,.80,.72]) if k<.55 else np.array([.55,.27,.27]) if k<.8 else np.array([.22,.08,.08]))*rng.uniform(.7,1.))[None],9,0))
    return np.stack(X).astype(np.float32),np.stack(R).astype(np.float32),np.stack(C).astype(np.float32)
def beads(rng,X,yaw=43.,roll=18.):
    """dew: beads sitting on the outermost hairs on the side the lens sees, near the plane that is sharp, and a few small ones on the hairs against the sun. middle, radius"""
    a,b=math.radians(yaw),math.radians(roll);c,s=math.cos(b),math.sin(b);MR=np.array([[c,0,-s],[0,1,0],[s,0,c]])@np.stack([[math.cos(a),-math.sin(a),0],[-math.sin(a),-math.cos(a),0],[0,0,1.]],1);S=(X[:,3:8].reshape(-1,3)-EYE)@MR.T                                    # as the picture sees them, from the middle of the eye
    ix=np.round(S[:,0]/.045).astype(int);iz=np.round(S[:,2]/.045).astype(int);key=(ix+4000)*10000+iz+4000;o=np.lexsort((S[:,1],key));k=o[np.concatenate([[True],np.diff(key[o])!=0])];S=S[k]
    r=np.hypot(S[:,0]/1.45,S[:,2]/1.6);w=np.exp(-((S[:,1]+1.0)/.75)**2)*(r>1.0)*np.exp(-(r-1.2)**2/1.6)*(S[:,2]>-2.6)*(S[:,0]<.75);from scipy.ndimage import gaussian_filter
    x0,z0_=ix.min(),iz.min();G=np.zeros((ix.max()-x0+1,iz.max()-z0_+1));np.add.at(G,(ix,iz) if False else (ix-x0,iz-z0_),1.);cov=gaussian_filter((G>0).astype(float),3.2);dens=gaussian_filter(G,1.2);cf=cov[ix[k]-x0,iz[k]-z0_];edge=(cf>.12)&(cf<.62)&(S[:,2]>-1.6)&(S[:,0]>-7.5)&((S[:,0]<.8)|(S[:,2]>1.6));we=edge*np.exp(-((S[:,1]+.3)/1.3)**2)*(1+.4*(S[:,0]>.8)+1.*(S[:,0]<-1.5));qe=rng.choice(len(S),40,replace=False,p=we/we.sum());ws=(S[:,2]>1.0)&(S[:,0]<-.9)&(S[:,0]>-7.6)&(cf<.995);ws=ws*(1.2-cf)*np.exp(-((S[:,1]+.2)/1.8)**2);qs=rng.choice(len(S),110,replace=False,p=ws/ws.sum());q=np.concatenate([qe,qs,rng.choice(len(S),150,replace=False,p=w/w.sum())]);R=np.exp(rng.normal(math.log(.030),.62,len(q))).clip(.012,.125);R[:40]=np.exp(rng.normal(math.log(.048),.50,40)).clip(.018,.13);R[40:150]=np.exp(rng.normal(math.log(.026),.45,110)).clip(.010,.075);P=S[q]+np.array([0,-.45,-.25])*R[:,None]
    e=(P[:,2]>.6)&(P[:,0]<-1.2);R=np.where(e,R*1.15,R);o=np.argsort(-R);P,R=P[o],R[o];keep=[]
    for u in range(len(P)):
        if all(np.linalg.norm(P[u]-P[v])>(R[u]+R[v])*1.08 for v in keep):keep.append(u)
    P,R=P[keep],R[keep];P=P@MR+EYE;ok=np.linalg.norm((P-EYE)/ER,axis=1)>1.03;return P[ok],R[ok]
def save(k,**a):os.makedirs(D,exist_ok=True);np.savez(D+k,**{n:(x.astype(np.float32) if x.dtype==np.float64 else x) for n,x in a.items()})
if __name__=='__main__':
    what=sys.argv[1:] or['skin','wool','eye'];t=time.time();rng=np.random.default_rng(7)
    if 'skin' in what:v,f=skin();_,o=solid(v);dk=(o[:,[REG.index(k) for k in('ring','cheek','palp','core')]].sum(1))[:,None];save('skin',v=v,f=f,col=np.array([.42,.38,.31])*(1-dk)+np.array([.030,.011,.012])*dk);print('skin',len(v),round(time.time()-t,1),'s')
    if 'eye' in what:e=eye();save('eye',**e);print('eye',len(e['f']),round(time.time()-t,1),'s')
    if 'abdomen' in what:v,f,X,R,C=abdomen(np.random.default_rng(9));save('abdomen',v=v,f=f,X=X,R=R,C=C);print('abdomen',len(X),v.min(0),v.max(0))
    if 'dew' in what:q=dict(np.load(D+'small.npz'));P,Q=beads(np.random.default_rng(22),np.load(D+'wool.npz')['X'].astype(float));q.update(P=P,Q=Q);save('small',**q);print('dew',len(P),np.percentile(Q,[5,50,95,100]).round(3))
    if 'wool' in what:
        z=np.load(D+'skin.npz');v,f=z['v'].astype(float),z['f'];keep=lambda m:np.where(m[:,1]>-.6,1.,.45)*np.where((m[:,1]<0)&(m[:,0]<-1.5)&(m[:,2]<2.),.3,1.)
        X,R,C=wool(rng,v,f,1.,keep);x,r,c=loose(np.random.default_rng(21));P,Q=beads(np.random.default_rng(22),X);save('small',X=x,R=r,C=c,P=P,Q=Q);save('wool',X=X,R=R,C=C);print('wool',X.shape,round(time.time()-t,1),'s')
