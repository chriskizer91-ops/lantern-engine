"""the Milky Way in three dimensions, seen from any place outside it.   Galaxy frame: +X towards the Sun, +Z towards the south galactic pole, kpc"""
import sys,os,json;sys.path.insert(0,'/home/user/lantern-engine/one_drop')
from kit import *
from march import march,dim,old_light
from scipy.ndimage import gaussian_filter1d
DD='/home/user/lantern-engine/one_drop/data/galaxies/';SP='/tmp/claude-0/s/325160146313/scratchpad/';PX=.010;R0=8.15
_X=-V['galactic_centre'];_Z=-V['galactic_north'];_Y=np.cross(-_Z,-_X);GAL=np.stack([_X,_Y,_Z])           # rows: model axes in ICRS
SUN=np.array([R0,0,-.0208])
def to_gal(p_kpc):
    """ICRS vector from the Sun (kpc) → galaxy frame"""
    return np.asarray(p_kpc)@GAL.T+SUN
def lbd(l,b,d):l,b=np.radians(l),np.radians(b);return np.stack([R0-d*np.cos(b)*np.cos(l),d*np.cos(b)*np.sin(l),-d*np.sin(b)],-1)
def noise(n,s,seed):
    a=np.random.default_rng(seed).normal(0,1,(n,n)).astype(np.float32);a=cv2.GaussianBlur(a,(0,0),s);return a/a.std()
# ------------------------------------------------------------------ knobs
S=dict(bulge=3.0,bar=1.3,nuc=.30,disc=6.,young=8.,dust=1.5,dgam=.75,ygam=1.,hy=.022,hd=.017,hdt=.11,thick=.30,hyt=.11,ythick=.40,rough=.55,zr=.022,warp=1.,
  cb=(1.40,.95,.48),cd=(1.18,.985,.74),cy=(.66,.96,1.65),clusters=1.,hii=1.,gc=1.,inter=.12,base=.035,din=.30,hole=.75,holer=2.9,dh=3.0)
def warp(x,y):
    r=np.hypot(x,y);b=np.degrees(np.arctan2(y,x));return -S['warp']*.148*np.maximum(np.minimum(r,16)-9.26,0)*np.sin(np.radians(b-17.4))
def maps(step=1):
    """young light (per kpc²) and dust depth, face-on"""
    m=np.load(DD+'mw_maps.npy',mmap_mode='r')[...].astype(np.float32);px=PX
    if step>1:h=m.shape[0]//step;m=cv2.resize(m,(h,h),interpolation=cv2.INTER_AREA);px=PX*step
    n=m.shape[0];t=(np.arange(n,dtype=np.float32)+.5-n/2)*px;X,Y=np.meshgrid(t,t);R=np.hypot(X,Y);L,D,cw,arm=[m[...,j] for j in range(4)]
    # radial falls: gas has a ring at 4–6 kpc, little inside the bar, a dense knot at the very centre, and thins out slowly
    g=lambda c,s:np.exp(-.5*((R-c)/s)**2)
    TR=S['din']+.80*g(5.4,1.5)+.62*np.exp(-np.maximum(R-6,0)/5.2)*(1/(1+np.exp(-(R-5.6)/.5)));TR*=1/(1+np.exp((R-15.5)/.9));TR=TR*(1-.45*np.exp(-(R/2.6)**2))
    edge=1/(1+np.exp((R-15.2)/.8))
    T=S['dust']*TR*np.minimum(D,7)**S['dgam']*(1-.35*cv2.GaussianBlur(cw,(0,0),25*.01/px))
    cm=np.exp(-.5*((R-.16)/.10)**2);T=np.minimum(T,6.)*(1-cm)+cm*1.8*np.clip(D,.3,2)
    YR=(np.exp(-np.maximum(R-4.6,0)/3.9))/(1+np.exp(-(R-4.0)/.35))*edge+.03*np.exp(-R/3.)*edge
    l=np.minimum(L,14.)**S['ygam'];l=l*(S['inter']+(1-S['inter'])*arm)+S['base']
    Yl=l*YR;Yl*=S['young']/(Yl.sum()*px*px);return X,Y,R,Yl.astype(np.float32),T.astype(np.float32),D,arm,px
def params():
    """numbers for old_light, scaled so that each part has its luminosity (in 10⁹ Suns)"""
    a=np.radians(28.);p=np.zeros(30);p[0],p[1]=np.cos(a),np.sin(a);p[2]=1;p[3:6]=.90,.44,.33;p[6]=0;p[7:10]=5.0,.42,.17;p[15],p[16]=.11,.045;p[18:20]=S['dh'],.30;p[20]=.10;p[21],p[22]=S['hole'],S['holer'];p[23],p[24]=14.2,1.1
    g=np.linspace(-6,6,121);z=np.linspace(-3,3,121);G,U,Zz=np.meshgrid(g,g,z,indexing='ij');dv=(g[1]-g[0])**2*(z[1]-z[0]);u=G*p[0]+U*p[1];v=-G*p[1]+U*p[0]
    b=np.exp(-1.35*(((u/p[3])**2+(v/p[4])**2)**2+(Zz/p[5])**4)**.25);p[2]=S['bulge']/(b.sum()*dv)
    q=np.abs(u)/p[7];l=np.where(q<1.6,np.exp(-.9*q**6)*np.exp(-.5*(v/p[8])**2)/np.cosh(Zz/p[9])**2*(.35+.65*np.exp(-(u/2.2)**2)),0);p[6]=S['bar']/(l.sum()*dv)
    p[14]=S['nuc']/(2*np.pi*p[15]**2*2*p[16]);r=np.linspace(0,30,3000);sd=np.exp(-r/p[18])*(1-p[21]*np.exp(-(r/p[22])**2))/(1+np.exp((r-p[23])/p[24]));p[17]=S['disc']/(2*np.pi*(sd*r).sum()*(r[1]-r[0]));p[25]=.0010;return p
def powerlaw(rng,n,lo,hi,a):
    u=rng.random(n);return (lo**(1-a)+u*(hi**(1-a)-lo**(1-a)))**(1/(1-a))
def points(X,Y,R,Yl,T,D,arm,px,seed=5):
    """star clusters, single giant stars, glowing hydrogen, globular clusters: place, light (10⁹ Suns), colour, size (kpc)"""
    r=np.random.default_rng(seed);P=[];Q=[];C=[];Z=[];n=X.shape[0]
    def pick(w,k):
        c=np.cumsum(w.ravel(),dtype=np.float64);i=np.searchsorted(c,r.random(k)*c[-1]);j=np.minimum(i,n*n-1);return (j%n+r.random(k)-n/2)*px,(j//n+r.random(k)-n/2)*px,j
    hi=np.maximum(Yl-cv2.GaussianBlur(Yl,(0,0),25*.01/px),0)+.15*Yl
    # young clusters and stars: numbers from the counted brightness laws of clusters and hot stars
    def add(k,lo,hi_,a,w,col,h,size=0.):
        x,y,j=pick(w,k);z=r.laplace(0,h*.7,k)+warp(x,y);P.append(np.c_[x,y,z]);Q.append(powerlaw(r,k,lo,hi_,a));C.append(col(k));Z.append(np.full(k,size))
    blue=lambda k:kelvin(r.choice([9000,11000,14000,18000,24000],k)*r.uniform(.85,1.15,k));L=lambda M:10**(-.4*(M-4.83))/1e9
    mix=lambda k:np.where(r.random(k)[:,None]<.13,kelvin(r.uniform(3700,4600,k)),blue(k))
    add(int(1700*S['clusters']),L(-6.6),L(-10.6),2.0,hi**1.15,blue,.030,.004);add(int(30000*S['clusters']),L(-4.3),L(-8.3),2.25,hi**1.05,mix,.045)
    add(int(26000*S['clusters']),L(-4.0),L(-6.5),2.5,Yl*np.exp(-R/4)+.02*np.exp(-R/2.8),lambda k:kelvin(r.uniform(3500,5200,k)),.15)
    # glowing hydrogen: on the densest dust knots of the arms, like beads
    b=cv2.GaussianBlur(D,(0,0),3*.01/px);w=np.maximum(b-1.6,0)**1.5*np.minimum(hi,np.percentile(hi,99.5))*(R>3.6);k=int(5000*S['hii']);x,y,j=pick(w,k);z=r.laplace(0,.02,k)+warp(x,y);q=powerlaw(r,k,4e-6,1.2e-3,1.7);P.append(np.c_[x,y,z]);Q.append(q);c=np.array([1.75,.50,.95])[None]*(1+r.normal(0,.10,(k,3)));C.append(c);Z.append(.012+.05*(q/6e-4)**.33)
    # the real globular clusters
    f=DD+'gc_cat.txt'
    if S['gc']:
        import shlex;A=[]
        for l in open(f).read().splitlines()[1:]:
            v=shlex.split(l)
            try:A.append((float(v[4]),float(v[5]),float(v[6]),float(v[16])))
            except Exception:pass
        A=np.array(A);P.append(lbd(A[:,0],A[:,1],A[:,2]));Q.append(L(A[:,3])*S['gc']);C.append(np.tile([1.15,.98,.72],(len(A),1)));Z.append(np.full(len(A),.004))
    return np.concatenate(P),np.concatenate(Q),np.concatenate(C),np.concatenate(Z)
def light(cam,ss=2,step=1,seed=1,pts=True,block=400000,win=None):
    """linear picture (h,w,3) of the Galaxy, and what fraction of the light behind it comes through. cam in the galaxy frame, kpc"""
    X,Y,R,Yl,T,D,arm,px=maps(step);n=X.shape[0];Z0=((noise(n//2,3.5*.01/px,3)*.8+noise(n//2,9*.01/px,4)+noise(n//2,28*.01/px,6))*S['zr']*.8).astype(np.float32);t=(np.arange(n//8)+.5-(n//8)/2)*px*8;W=warp(*np.meshgrid(t,t)).astype(np.float32);p=params();q4=lambda a,s:cv2.resize(cv2.GaussianBlur(a,(0,0),s*.01/px),(n//4,n//4),interpolation=cv2.INTER_AREA)
    q=np.array([S['hy'],S['hd'],S['hdt'],S['thick'],.12,.009*(1.6 if step>2 else 1),S['hyt'],S['ythick']]);cb,cd,cy=[np.array(S[k],np.float64) for k in('cb','cd','cy')];cb,cd,cy=[c/(c@[.2126,.7152,.0722]) for c in(cb,cd,cy)]
    d=cam.rays(ss)
    if win:x0,y0,ww,hh=win;d=d[y0*ss:(y0+hh)*ss,x0*ss:(x0+ww)*ss]
    vh,vw=d.shape[0]//ss,d.shape[1]//ss;d=d.reshape(-1,3);O=np.zeros((len(d),3),np.float32);A=np.ones((len(d),3),np.float32);Ys=Yl*.80 if pts else Yl;Yb=q4(Ys,14);Tb=q4(T,12)
    if S['rough']:f=sum(noise(n,s0*.01/px,30+i)*k for i,(s0,k) in enumerate(((.8,.5),(1.8,.6),(4,.6))));T=T*np.exp(S['rough']*f-.5*(S['rough']*1.0)**2);T=T.astype(np.float32)
   
    for a in range(0,len(d),block):O[a:a+block],A[a:a+block]=march(np.asarray(cam.eye,float),d[a:a+block],Ys,T,Yb,Tb,Z0,W,px,p,cb,cd,cy,q,seed+a)
    I=O.reshape(vh*ss,vw*ss,3);A=A.reshape(I.shape)
    if ss>1:I=cv2.resize(I,(vw,vh),interpolation=cv2.INTER_AREA);A=cv2.resize(A,(vw,vh),interpolation=cv2.INTER_AREA)
    if pts:
        P,Q,C,Zs=points(X,Y,R,Yl,T,D,arm,px);x,y,z=cam.see(P)
        if win:x=x-x0;y=y-y0
        ok=(x>-20)&(x<vw+20)&(y>-20)&(y<vh+20)&(z>0);P,Q,C,Zs,x,y,z=[v[ok] for v in(P,Q,C,Zs,x,y,z)];ta=dim(np.asarray(cam.eye,float),P,T,Tb,Z0,W,px,q);C=C/(C@[.2126,.7152,.0722])[:,None]
        c=C*(Q*(cam.f/z)**2)[:,None]*np.exp(-np.outer(ta,[.72,1,1.30]));I=I.astype(np.float64);splat(I,x,y,c,np.hypot(.60,Zs/z*cam.f*.5))
    return I.astype(np.float32),A
def view(D=52.,aim=.45,fov=32.,w=W,h=H,off=(0,0,0)):
    """from the direction of Andromeda, D kpc from the Sun, looking at a point between the centre (0) and the Sun (1)"""
    return Cam(SUN+GAL@V['m31']*D+np.array(off),SUN*aim,[0,0,1],fov,w,h)
if __name__=='__main__':
    a=dict(k.split('=') for k in sys.argv[1:]);w=int(a.pop('w',640));o=a.pop('o','mw');ss=int(a.pop('ss',2 if w<1000 else 2));ev=float(a.pop('ev',3.4));con=float(a.pop('con',1.12));vw={k:float(a.pop(k)) for k in('D','aim','fov') if k in a};step=int(a.pop('step',2 if w<1000 else 1))
    win=eval(a.pop('win')) if 'win' in a else None
    for k,v in a.items():S[k]=eval(v)
    cam=view(w=w,h=round(w*H/W/2)*2,**vw);import time;t0=time.time();I,A=light(cam,ss,step,win=win);np.save(SP+o+'.npy',I);print(I.shape,'%.0fs'%(time.time()-t0),np.percentile(I[...,1],(50,90,99,99.9,100)));develop(I,o,exposure=ev,contrast=con,keep=False,folder=SP)
