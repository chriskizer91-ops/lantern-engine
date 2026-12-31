"""the Milky Way in three dimensions, seen from any place outside it.   Galaxy frame: +X towards the Sun, +Z towards the south galactic pole, kpc"""
import sys,os,json;sys.path.insert(0,'/home/user/lantern-engine/one_drop')
from kit import *
from march import march,dim,old_light
from scipy.ndimage import gaussian_filter1d
DD='/home/user/lantern-engine/one_drop/data/galaxies/';SP='/home/user/lantern-engine/one_drop/data/galaxies/work/';PX=.010;R0=8.15
_X=-V['galactic_centre'];_Z=-V['galactic_north'];_Y=np.cross(-_Z,-_X);GAL=np.stack([_X,_Y,_Z])           # rows: model axes in ICRS
SUN=np.array([R0,0,-.0208])
def to_gal(p_kpc):
    """ICRS vector from the Sun (kpc) → galaxy frame"""
    return np.asarray(p_kpc)@GAL.T+SUN
def lbd(l,b,d):l,b=np.radians(l),np.radians(b);return np.stack([R0-d*np.cos(b)*np.cos(l),d*np.cos(b)*np.sin(l),-d*np.sin(b)],-1)
def noise(n,s,seed):
    a=np.random.default_rng(seed).normal(0,1,(n,n)).astype(np.float32);a=cv2.GaussianBlur(a,(0,0),s);return a/a.std()
# ------------------------------------------------------------------ knobs
S=dict(bulge=2.4,bar=1.4,nuc=.30,disc=5.0,young=15.5,dust=2.0,dgam=.75,ygam=1.5,hy=.022,hd=.017,hdt=.11,thick=.30,hyt=.11,ythick=.2,mott=.75,rough=.55,zr=.022,warp=1.,
  cb=(1.52,.90,.43),cd=(1.27,.955,.68),cy=(.65,.905,1.90),clusters=1.5,hii=1.5,gc=1.,inter=0.055,base=0.015,din=.30,hole=0.88,holer=3.2,dh=3.0,yh=2.6,
  arms=dict(sct=1.75,sgr=.52,per=1.65,out=.45,loc=.65),lane=5.,clear=.80,blob=.9,frac=.8,knots=1.1,grains=5.3,gmax=60.,gz=.030,share=.48,grey=.75,ext=(.70,1.32),feather=.5,holes=.8)
def warp(x,y):
    r=np.hypot(x,y);b=np.degrees(np.arctan2(y,x));return -S['warp']*.148*np.maximum(np.minimum(r,16)-9.26,0)*np.sin(np.radians(b-17.4))
def armwork(n,px):
    """from the distance to each arm: how strong the arm here is, and the thin dust lane on its inner edge (0…1)"""
    a=np.load(DD+'mw_arms.npy').astype(np.float32);k4=a.shape[1];N4=lambda s,i:noise(k4,s,i);g0=wt=0.;lane=np.zeros((k4,k4),np.float32);sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));j=N4(1.6,90)*.030+N4(4,91)*.045
    for i,k in enumerate(('sct','sgr','per','out','loc')):
        sd,u=a[i,...,0],a[i,...,1];g=np.exp(-(np.minimum(np.abs(sd-.2),9)/.7)**2);g0=g0+g;wt=wt+g*S['arms'][k];c=-.07+.07*N4(14,100+i)+j;w=.085*np.exp(.30*N4(18,110+i));q=np.exp(-.5*((np.clip(sd,-9,9)-c)/w)**2)*sm(u/.05)*sm((1-u)/.35)*np.clip(.72+.42*N4(11,120+i),.05,1.3)*(.5 if k=='loc' else 1.);lane=np.maximum(lane,q)
    up=lambda q:cv2.resize(q.astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC);return up((wt+.10)/(g0+.10)),np.clip(up(lane),0,1.3)
def fractal(n,px,seed=80):
    """clumps within clumps, 10 to 250 parsecs"""
    f=sum(noise(n,s*.01/px,seed+i)*k for i,(s,k) in enumerate(((1.2,.5),(2.6,.6),(5.5,.65),(11,.6),(22,.5))));return f/f.std()
def feathers(R,X,Y):
    """thin dust threads drawn out along the winding of the arms (0…1)"""
    k=.21;t=np.arctan2(Y,X);l=np.log(np.maximum(R,.3));o=0.
    for i,(a,b,w) in enumerate(((.10,.55,1.),(.045,.26,.7),(.20,1.1,.8))):      # across and along, as shares of the radius
        M=1024;q=np.random.default_rng(60+i).normal(0,1,(M,M)).astype(np.float32);q=cv2.GaussianBlur(np.pad(q,16,'wrap'),(0,0),2.2)[16:-16,16:-16];q/=q.std();n=0.
        for j in (0,1):                    # two cuts, so that no seam shows
            th=(t+np.pi*j+np.pi)%(2*np.pi)+j*20;c=np.abs(np.sin(t/2)) if j else np.abs(np.cos(t/2));u=((l-k*th)/a*5.2)%M;v=((th+k*l)/b*5.2)%M;n=n+c*cv2.remap(np.pad(q,((0,2),(0,2)),'wrap'),v.astype(np.float32),u.astype(np.float32),cv2.INTER_LINEAR)
        o=np.maximum(o,w*np.exp(-np.abs(n)/.16))
    return o.astype(np.float32)
def maps(step=1):
    """young light (per kpc²) and dust depth, face-on"""
    m=np.load(DD+'mw_maps.npy',mmap_mode='r')[...].astype(np.float32);px=PX
    if step>1:h=m.shape[0]//step;m=cv2.resize(m,(h,h),interpolation=cv2.INTER_AREA);px=PX*step
    n=m.shape[0];t=(np.arange(n,dtype=np.float32)+.5-n/2)*px;X,Y=np.meshgrid(t,t);R=np.hypot(X,Y);L,D,cw,arm=[m[...,j] for j in range(4)]
    if S['holes']:                        # the empty bubbles in the borrowed dust pictures let the light through as smooth pale ovals: fill them with thin torn dust
        f=noise(n,2.*.01/px,50)*.45+noise(n,5*.01/px,51)*.55+noise(n,12*.01/px,52)*.5;D=np.maximum(D,S['holes']*cv2.GaussianBlur(np.minimum(D,6),(0,0),40*.01/px)*np.exp(.75*f-.28)).astype(np.float32)
    # radial falls: gas has a ring at 4–6 kpc, little inside the bar, a dense knot at the very centre, and thins out slowly
    g=lambda c,s:np.exp(-.5*((R-c)/s)**2)
    TR=S['din']+.80*g(5.4,1.5)+.62*np.exp(-np.maximum(R-6,0)/5.2)*(1/(1+np.exp(-(R-5.6)/.5)));TR*=1/(1+np.exp((R-15.5)/.9));TR=TR*(1-.45*np.exp(-(R/2.6)**2))
    edge=1/(1+np.exp((R-15.2)/.8))
    T=S['dust']*TR*np.minimum(D,7)**S['dgam']*(1-.35*cv2.GaussianBlur(cw,(0,0),25*.01/px))
    cm=np.exp(-.5*((R-.16)/.10)**2);T=np.minimum(T,6.)*(1-cm)+cm*1.8*np.clip(D,.3,2)
    YR=(np.exp(-np.maximum(R-4.6,0)/S['yh']))/(1+np.exp(-(R-4.0)/.35))*edge/(1+np.exp((R-13.7)/1.1))+.03*np.exp(-R/3.)*edge
    l=np.minimum(L,14.)**S['ygam'];l=l*(S['inter']+(1-S['inter'])*arm)+S['base']
    wt,lane=armwork(n,px);lane*=1/(1+np.exp((R-14.5)/.8))*(1-cw);T=T+S['lane']*lane*(.30+.70*np.minimum(D,3.)/1.5)*np.exp(-np.maximum(R-7,0)/9.)
    Yl=l*YR*wt*(1-S['clear']*np.minimum(lane,1.))
    if S['feather']:T=T+S['feather']*feathers(R,X,Y)*np.exp(-np.maximum(R-6,0)/6.)/(1+np.exp((3.6-R)/.4))/(1+np.exp((R-14.5)/.8))*(1-cw)*(.6+.4*np.minimum(D,2.))
    if S['blob']:                         # broad soft patches: hold them back, and break what stays into clumps
        f=fractal(n,px);a=cv2.GaussianBlur(Yl,(0,0),14*.01/px);b=cv2.GaussianBlur(Yl,(0,0),130*.01/px);q=a/(b+.02*b.max());h=np.clip((q-1.5)/2.,0,1);k=S['frac']*(.6+.9*h);Yl=Yl*np.maximum(q/1.5,1)**-S['blob']*np.exp(k*f-.5*k*k)
    Yl*=S['young']/(Yl.sum()*px*px);return X,Y,R,Yl.astype(np.float32),T.astype(np.float32),D,arm,px
def params():
    """numbers for old_light, scaled so that each part has its luminosity (in 10⁹ Suns)"""
    a=np.radians(28.);p=np.zeros(31);p[30]=S['grey'];p[0],p[1]=np.cos(a),np.sin(a);p[2]=1;p[3:6]=.90,.44,.33;p[6]=0;p[7:10]=5.0,.42,.17;p[15],p[16]=.11,.045;p[18:20]=S['dh'],.30;p[20]=.10;p[21],p[22]=S['hole'],S['holer'];p[23],p[24]=14.2,1.1
    g=np.linspace(-6,6,121);z=np.linspace(-3,3,121);G,U,Zz=np.meshgrid(g,g,z,indexing='ij');dv=(g[1]-g[0])**2*(z[1]-z[0]);u=G*p[0]+U*p[1];v=-G*p[1]+U*p[0]
    b=np.exp(-1.35*(((u/p[3])**2+(v/p[4])**2)**2+(Zz/p[5])**4)**.25);p[2]=S['bulge']/(b.sum()*dv)
    q=np.abs(u)/p[7];l=np.where(q<1.6,np.exp(-.9*q**6)*np.exp(-.5*(v/p[8])**2)/np.cosh(Zz/p[9])**2*(.35+.65*np.exp(-(u/2.2)**2)),0);p[6]=S['bar']/(l.sum()*dv)
    p[14]=S['nuc']/(2*np.pi*p[15]**2*2*p[16]);r=np.linspace(0,30,3000);sd=np.exp(-r/p[18])*(1-p[21]*np.exp(-(r/p[22])**2))/(1+np.exp((r-p[23])/p[24]));p[17]=S['disc']/(2*np.pi*(sd*r).sum()*(r[1]-r[0]));p[25]=.0010;return p
def powerlaw(rng,n,lo,hi,a):
    u=rng.random(n);return (lo**(1-a)+u*(hi**(1-a)-lo**(1-a)))**(1/(1-a))
def points(X,Y,R,Yl,T,D,arm,px,seed=5,warp=warp,gc=True,k0=1.,hii=None):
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
    add(int(k0*1700*S['clusters']),L(-6.6),L(-10.6),2.0,hi**1.15,blue,.030,.004);add(int(k0*100000*S['clusters']),L(-3.4),L(-8.3),2.3,hi**1.25,mix,.035)
    add(int(k0*26000*S['clusters']),L(-4.0),L(-6.5),2.5,Yl*np.exp(-R/4)+.02*np.exp(-R/(2.8*k0)),lambda k:kelvin(r.uniform(3500,5200,k)),.15);add(int(k0*90000),L(-3.1),L(-4.6),2.4,np.exp(-R/(3.3*k0))*(R<15.5*k0**.75),lambda k:kelvin(r.uniform(3600,5600,k)),.16)
    if gc and S['grains']:                # the young stars one by one: a million, few bright and many faint, thickest where the clumps are
        k=1000000;x,y,j=pick(Yl,k);q=powerlaw(r,k,1.,S['gmax'],2.05);P.append(np.c_[x,y,r.laplace(0,S['gz'],k)+warp(x,y)]);Q.append(q/q.sum()*S['grains']);t=r.normal(0,1,(k,1));C.append(np.maximum(np.array(S['cy'])*(1+t*np.array([-.10,-.01,.10])),.05));Z.append(np.zeros(k))
    if gc and S['knots']:                 # young associations: a few to some dozens of stars, knots within knots
        k=9000;x,y,j=pick(hi**1.1,k);z=r.laplace(0,.022,k)+warp(x,y);q=powerlaw(r,k,1.,60.,1.9);m=np.clip((3+3*q**.8).astype(int),3,80);i=np.repeat(np.arange(k),m);g=len(i);s0=(.010+.016*q**.5)[i]*r.lognormal(0,.3,g);h=r.integers(0,1<<30,k)[i]+(r.random(g)**1.5*(1+m[i]//6)).astype(int);u,h=np.unique(h,return_inverse=True);c0=r.normal(0,1,(len(u),3))[h];o=(c0*.95+r.normal(0,.42,(g,3)))*s0[:,None]*[1.25,1.25,.7];f=np.minimum(r.pareto(1.05,g)+.05,40);f/=np.bincount(i,f)[i]
        P.append(np.c_[x[i],y[i],z[i]]+o);w=q[i]*f;Q.append(w/w.sum()*S['knots']);C.append(kelvin(r.choice([9500,12000,16000,22000,30000],g)));Z.append(np.full(g,.003))
    # glowing hydrogen: on the densest dust knots of the arms, like beads
    b=cv2.GaussianBlur(D,(0,0),3*.01/px);w=np.maximum(b-1.6,0)**1.5*np.minimum(hi,np.percentile(hi,99.5))*(R>3.6);k=int(k0*3000*(hii or S['hii']));x,y,j=pick(w,k);z=r.laplace(0,.02,k)+warp(x,y);q=powerlaw(r,k,1.2e-5,1.1e-3,1.75);m=np.clip((2+5*(q/1e-4)**.45*r.uniform(.6,1.5,k)).astype(int),2,16);i=np.repeat(np.arange(k),m);g=len(i);f=r.pareto(1.6,g)+.25;f/=np.bincount(i,f)[i];sp=(.012+.045*(q/1.1e-3)**.4)[i]
    P.append(np.c_[x[i]+r.normal(0,1,g)*sp,y[i]+r.normal(0,1,g)*sp,z[i]+r.normal(0,1,g)*sp*.6]);Q.append(q[i]*f);C.append(np.array([1.55,.55,1.02])[None]*(1+r.normal(0,.10,(g,3))));Z.append(.006+.03*(q[i]*f/3e-4)**.4)
    if gc:                                # what we know: the hot stars near the Sun (measured by Hipparcos and Gaia), and the great nebulae
        o=np.load(DD+'real_ob.npy');P.append(o[:,:3]);Q.append(o[:,3]);C.append(np.maximum(o[:,4:],.02));Z.append(np.full(len(o),.002))
        from nebulae import table;t=table();c0=lbd(t[:,0],t[:,1],t[:,2]);k=np.repeat(np.arange(len(t)),7);P.append(c0[k]+r.normal(0,1,(len(k),3))*(.010*np.sqrt(t[k,3]))[:,None]);Q.append((t[k,3]*1.5e-5)*r.uniform(.3,1.7,len(k)));C.append(np.array([1.55,.55,1.02])[None].repeat(len(k),0));Z.append(.010+.010*np.sqrt(t[k,3]));k=np.repeat(np.arange(len(t)),5);P.append(c0[k]+r.normal(0,1,(len(k),3))*.012);Q.append(t[k,3]*1.1e-5*r.pareto(1.5,len(k)));C.append(kelvin(np.full(len(k),17000.)));Z.append(np.full(len(k),.003))
    # the real globular clusters
    f=DD+'gc_cat.txt'
    if gc and S['gc']:
        import shlex;A=[]
        for l in open(f).read().splitlines()[1:]:
            v=shlex.split(l)
            try:A.append((float(v[4]),float(v[5]),float(v[6]),float(v[16])))
            except Exception:pass
        A=np.array(A);P.append(lbd(A[:,0],A[:,1],A[:,2]));Q.append(L(A[:,3])*S['gc']);C.append(np.tile([1.15,.98,.72],(len(A),1)));Z.append(np.full(len(A),.004))
    return np.concatenate(P),np.concatenate(Q),np.concatenate(C),np.concatenate(Z)
def mw(step=1):
    X,Y,R,Yl,T,D,arm,px=maps(step);n=X.shape[0];Z0=((noise(n//2,3.5*.01/px,3)*.8+noise(n//2,9*.01/px,4)+noise(n//2,28*.01/px,6))*S['zr']*.8).astype(np.float32);t=(np.arange(n//8)+.5-(n//8)/2)*px*8;W=warp(*np.meshgrid(t,t)).astype(np.float32)
    return dict(X=X,Y=Y,R=R,Yl=Yl,T=T,D=D,arm=arm,px=px,Z0=Z0,W=W,Ag=np.clip(noise(n//4,16*.01/px,71)*.45+noise(n//4,50*.01/px,72)*.45+.1,-1,1.3).astype(np.float32),p=params(),pts=points(X,Y,R,Yl,T,D,arm,px),cb=S['cb'],cd=S['cd'],cy=S['cy'])
def light(cam,m,ss=2,seed=1,block=400000,win=None):
    """linear picture (h,w,3) of a galaxy, and what fraction of the light behind it comes through. cam in the galaxy's own frame, kpc"""
    px,T,Yl,Z0,W,p=[m[k] for k in('px','T','Yl','Z0','W','p')];n=T.shape[0];q4=lambda a,s:cv2.resize(cv2.GaussianBlur(a,(0,0),s*.01/px),(n//4,n//4),interpolation=cv2.INTER_AREA)
    q=np.array([S['hy'],S['hd'],S['hdt'],S['thick'],.12,.009*(1.6 if px>.02 else 1),S['hyt'],m.get('ythick',S['ythick']),*m.get('ext',S['ext'])]);cb,cd,cy=[np.array(m[k],np.float64) for k in('cb','cd','cy')];cb,cd,cy=[c/(c@[.2126,.7152,.0722]) for c in(cb,cd,cy)]
    d=cam.rays(ss)
    if win:x0,y0,ww,hh=win;d=d[y0*ss:(y0+hh)*ss,x0*ss:(x0+ww)*ss]
    vh,vw=d.shape[0]//ss,d.shape[1]//ss;d=d.reshape(-1,3);O=np.zeros((len(d),3),np.float32);A=np.ones((len(d),3),np.float32);share=m.get('share',S['share']);Ys=Yl*np.float32(share if m['pts'] else 1);Yb=q4(Ys,14);Tb=q4(T,12)
    if S['mott']:g=noise(n,.7*.01/px,40)*.65+noise(n,1.5*.01/px,41)*.55+noise(n,3.5*.01/px,42)*.5;g=g+noise(n,9*.01/px,43)*.35+noise(n,24*.01/px,44)*.30;Ys=(Ys*np.exp(S['mott']*g-.58*S['mott']**2)).astype(np.float32)
    rg=m.get('rough',S['rough'])
    if rg:f=sum(noise(n,s0*.01/px,30+i)*k for i,(s0,k) in enumerate(((.8,.5),(1.8,.6),(4,.6))));T=(T*np.exp(rg*f-.5*rg**2)).astype(np.float32)
    for a in range(0,len(d),block):O[a:a+block],A[a:a+block]=march(np.asarray(cam.eye,float),d[a:a+block],Ys,T,Yb,Tb,Z0,W,m['Ag'],px,p,cb,cd,cy,q,seed+a)
    I=O.reshape(vh*ss,vw*ss,3);A=A.reshape(I.shape)
    if ss>1:I=cv2.resize(I,(vw,vh),interpolation=cv2.INTER_AREA);A=cv2.resize(A,(vw,vh),interpolation=cv2.INTER_AREA)
    if m['pts']:
        P,Q,C,Zs=m['pts'];x,y,z=cam.see(P)
        if win:x=x-x0;y=y-y0
        ok=(x>-20)&(x<vw+20)&(y>-20)&(y<vh+20)&(z>0);P,Q,C,Zs,x,y,z=[v[ok] for v in(P,Q,C,Zs,x,y,z)];ta=dim(np.asarray(cam.eye,float),P,T,Tb,Z0,W,px,q);C=C/(C@[.2126,.7152,.0722])[:,None]
        c=C*(Q*(cam.f/z)**2)[:,None]*np.exp(-np.outer(ta,[q[8],1,q[9]]));I=I.astype(np.float64);splat(I,x,y,c,np.hypot(.60,Zs/z*cam.f*.5))
    return I.astype(np.float32),A
def view(D=67.,at=(.485,.55),fov=34.,roll=19.,w=W,h=H):
    """on the line from the Sun to Andromeda, D kpc out, looking back. at: where in the picture the Galaxy's centre lies. roll: the tilt of still 08 (0 = north galactic pole up)"""
    eye=SUN+GAL@V['m31']*D;z=unit(-eye);x=unit(np.cross(z,[0,0,-1.]));y=np.cross(x,z);r=math.radians(roll);X=x*math.cos(r)+y*math.sin(r);Y=-x*math.sin(r)+y*math.cos(r);f=w/2/math.tan(math.radians(fov)/2)
    return Cam(eye,eye+unit(z-X*(at[0]-.5)*w/f+Y*(at[1]-.5)*h/f),Y,fov,w,h)
def icrs(c):
    k=Cam.__new__(Cam);k.eye=GAL.T@(c.eye-SUN);k.R=c.R@GAL;k.w,k.h,k.fov,k.f=c.w,c.h,c.fov,c.f;return k
def scene(cam,ss,step,win=None):
    """our Galaxy with the real sky far behind it"""
    I,A=light(cam,mw(step),ss,win=win)
    if win:return I
    from behind import far,photo,halo;c=icrs(cam);B=np.zeros((cam.h,cam.w,3));far(c,B,seed=8);photo(c,B,201.365,-43.019,3800,.55,30.,tint=(1.18,.96,.80));photo(c,B,196.364,-49.468,3700,.45,16.,tint=(1.08,.98,.84));I=B*A+I;halo(c,I,-GAL.T@SUN,3000);x,y,z=cam.see(np.array([SUN,[0,0,0]]));print('Sun at',x[0],y[0],'%.1f kpc'%z[0],'centre at',x[1],y[1],'%.1f kpc'%z[1],'kpc per pixel there %.4f'%(z[1]/cam.f));return I
if __name__=='__main__':
    a=dict(k.split('=') for k in sys.argv[1:]);w=int(a.pop('w',640));o=a.pop('o','mw');ss=int(a.pop('ss',2 if w<1000 else 2));ev=float(a.pop('ev',3.4));con=float(a.pop('con',1.22));vw={k:eval(a.pop(k)) for k in('D','at','fov','roll') if k in a};step=int(a.pop('step',2 if w<1000 else 1))
    win=eval(a.pop('win')) if 'win' in a else None
    fin=a.pop('final',None)
    for k,v in a.items():S[k]=eval(v)
    cam=view(w=w,h=round(w*H/W/2)*2,**vw);import time;t0=time.time();I=scene(cam,ss,step,win);np.save(SP+o+'.npy',I);print(I.shape,'%.0fs'%(time.time()-t0),np.percentile(I[...,1],(50,90,99,99.9,100)));develop(I,'09_milky_way' if fin else o,exposure=ev,contrast=con,keep=bool(fin),folder=None if fin else SP)
    import resource;print('most memory used %.1f GB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6))
