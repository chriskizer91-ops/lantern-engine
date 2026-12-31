"""still 10: just past Andromeda, looking back at the Milky Way"""
import milkyway as mk;from milkyway import *;from lg import *
MM=json.loads('{}') or dict(bulge=8.,disc=9.,young=8.5,ring=3.4,rough=.42,step=1,grey=.5,edge=(14.8,1.5),outer=.22,ext=(.72,1.30),share=.68,strong=3.)      # strong: the dust is drawn about this many times stronger than measured, so that its lanes read
EDGE={}
def m31(step=1):
    m=np.load(DD+'m31_maps.npy',mmap_mode='r');px=.012*step;m=np.asarray(m[...,:2]);n=m.shape[0]//step
    if step>1:m=cv2.resize(m,(n,n),interpolation=cv2.INTER_AREA)
    t=(np.arange(n,dtype=np.float32)+.5-n/2)*px;X,Y=np.meshgrid(t,t);R=np.hypot(X,Y);u,d=m[...,0].copy(),m[...,1].copy();bg=np.median(u[(R>21.5)&(R<23.5)&(X>-10)]);u=np.maximum(u-bg,0);d=np.maximum(d-np.median(d[(R>21.5)&(R<23.5)]),0)
    cut=1/(1+np.exp((R-19.4)/1.0));u=np.minimum(u,.03)*(1+.02*np.minimum(d,60))*cut+.00022*np.exp(-R/6.)*cut;d=d*cut;Yl=(u*MM['young']/(u.sum()*px*px)).astype(np.float32);T=MM['ring']*(d/34.)**.95;T=np.minimum(T,5.).astype(np.float32);D=T/MM['ring']*2.6
    Z0=((noise(n//2,3.5*.01/px,13)*.15+noise(n//2,9*.01/px,14)+noise(n//2,28*.01/px,16))*S['zr']*.9).astype(np.float32);W=np.zeros((n//8,n//8),np.float32)
    p=np.zeros(31);p[30]=MM['grey'];p[0]=1;p[11:14]=.05,1.05,.72;p[26:30]=4.07,1/2.2,.60,8.5;p[15],p[16]=.1,.05;p[18:20]=5.0,.30;p[20]=.05;p[21],p[22]=.30,3.;p[23],p[24]=18.,1.9
    g=np.linspace(-14,14,281);G,U,Q=np.meshgrid(g,g,g,indexing='ij');b=(np.sqrt(G*G+U*U+(Q/p[13])**2)+p[11])/p[12];p[10]=MM['bulge']/(np.exp(-p[26]*(b**p[27]-1))*b**-p[28]*np.exp(-(b*p[12]/p[29])**2)).sum()/.1**3
    r=np.linspace(0,40,4000);sd=np.exp(-r/p[18])*(1-p[21]*np.exp(-(r/p[22])**2))/(1+np.exp((r-p[23])/p[24]));p[17]=MM['disc']/(2*np.pi*(sd*r).sum()*(r[1]-r[0]));p[25]=.0010
    # towards the edge the even glow gives way to single stars: a photograph would show them one by one there
    s2=sd*(1+np.exp((r-p[23])/p[24]))/(1+np.exp((r-MM['edge'][0])/MM['edge'][1]));p[23],p[24]=MM['edge'];lost=np.maximum(sd-s2,0)/(1+np.exp((r-18.6)/.7));EDGE.update(r=r,w=lost*r,L=p[17]*2*np.pi*(lost*r).sum()*(r[1]-r[0])*MM['outer'])
    flatw=lambda x,y:np.zeros_like(x);return dict(X=X,Y=Y,R=R,Yl=Yl,T=T,D=D,arm=D,px=px,Z0=Z0,W=W,ext=MM['ext'],share=MM['share'],ythick=.28,rough=MM['rough'],Ag=np.clip(noise(n//4,16*.01/px,73)*.45+noise(n//4,50*.01/px,74)*.45,-1,1.3).astype(np.float32),p=p,pts=real_clusters(X,Y,R,Yl,T,D,D,px,seed=9,warp=flatw,gc=False,k0=1.5,hii=1.),cb=S['cb'],cd=S['cd'],cy=(.74,.93,1.68))
def real_clusters(*a,**k):
    P,Q,C,Z=points(*a,**k);c=np.load(DD+'m31_clusters.npy');r=np.random.default_rng(3);n=np.clip((c[:,2]/np.median(c[:,2])*4).astype(int)+2,2,40);i=np.repeat(np.arange(len(c)),n);w=r.pareto(1.3,len(i))+.3;s=np.bincount(i,w);k=len(i);sz=.016*np.sqrt(n)[i]/1.6;p=np.c_[c[i,0]+r.normal(0,1,k)*sz,c[i,1]+r.normal(0,1,k)*sz,r.normal(0,.025,k)];q=c[i,2]*w/s[i]*MM['young'];
    n=45000;e=np.cumsum(EDGE['w']);R=np.interp(r.random(n),e/e[-1],EDGE['r']);t=r.uniform(0,2*np.pi,n);g=powerlaw(r,n,1.,40.,2.2);young=r.random(n)<.35
    return np.r_[P,p,np.c_[R*np.cos(t),R*np.sin(t),r.laplace(0,.13,n)]],np.r_[Q,q,g/g.sum()*EDGE['L']],np.r_[C,kelvin(r.choice([9000,12000,16000,22000],k)),np.where(young[:,None],kelvin(r.uniform(8000,16000,n)),kelvin(r.uniform(3500,5400,n)))],np.r_[Z,np.full(k,.004),np.zeros(n)]
def camera(at=(-14.,-70.,26.),mwx=.43,mwy=.37,fov=32.,roll=30.,w=W,h=H):
    """at: place in Andromeda's frame. the Milky Way is put at mwx,mwy of the picture. roll: degrees. returns the camera in ICRS kpc from the Sun"""
    eye=P31+np.asarray(at,float)@AND;f=w/2/math.tan(math.radians(fov)/2);z=unit(-eye);up=NN-NN@z*z;up=unit(up);x=np.cross(z,up);r=math.radians(roll);up=up*math.cos(r)+x*math.sin(r);x=np.cross(z,up)
    a=(mwx-.5)*w/f;b=(.5-mwy)*h/f;d=unit(z-a*x-b*up);c=Cam(eye,eye+d,up,fov,w,h);return c
def inframe(c,R_,O):
    """the same camera in another frame: rows of R_ are the new axes, O the new frame's origin (ICRS kpc)"""
    k=Cam.__new__(Cam);k.eye=R_@(c.eye-O);k.R=c.R@R_.T;k.w,k.h,k.fov,k.f=c.w,c.h,c.fov,c.f;return k
def behind10(c,I):
    """everything except the two big spirals, far things first"""
    from behind import far,photo,halo,_gal,unitL,lumcol
    far(c,I);photo(c,I,201.365,-43.019,3800,.55,30.,tint=(1.18,.96,.80));photo(c,I,196.364,-49.468,3700,.45,16.,tint=(1.08,.98,.84))
    photo(c,I,80.894,-69.4,49.6,12,1.8,survey='nasa',tint=(.92,.98,1.25),thr=.1);photo(c,I,13.187,-72.829,62.4,7,.45,tint=(.86,.99,1.35),holes=((6.02,-72.08,.42),(15.81,-70.85,.18)),survey='nasa',thr=.1)
    for ra,de,d,M,re,ba,pa in [(15.039,-33.709,86,-11.1,.28,.7,1.),(39.997,-34.449,147,-13.4,.71,.7,.7),(260.05,57.915,76,-8.8,.22,.7,1.5),(227.285,67.22,76,-8.8,.18,.5,.9),(100.4,-50.97,105,-9.1,.25,.67,1.1),(153.26,-1.615,86,-9.3,.7,.65,1.),(152.117,12.306,254,-12.0,.25,.8,1.3),(168.37,22.152,233,-9.8,.18,.87,.2),(296.236,-14.789,459,-15.2,.55,.7,0.),(16.199,2.118,755,-15.2,1.5,.9,.8),(9.742,48.337,617,-14.8,.46,.85,.6),(8.3,48.509,712,-14.6,.62,.6,.4),(10.0*1.1415,38.038,745,-12.,.6,.78,.4),(8.89,36.498,748,-10.,.48,.5,.7),(13.22,43.196,766,-8.1,.56,.9,.1)]:
        x,y,z=c.see(radec(ra,de,d)[None])
        if z[0]>0:_gal(I,x,y,lumcol(kelvin(4900))*(10**(-.4*(M-4.83))/1e9*(c.f/z[0])**2),np.array([re/z[0]*c.f]),np.array([ba]),np.array([pa]),np.array([0]))
    return I
def companions(c,I,A,m32=785.,n205=824.):
    """M32 and NGC 205. what lies behind Andromeda's disc shines through its dust: A is the share of light the disc lets through.
    (called with the third root of the picture's own A: M32 is dimmed by the measured amount of dust, not by the strengthened one)"""
    from behind import _gal,lumcol;sky=I
    for ra,de,d,L,re,ba,pa,k,T in [(10.0918,41.6853,n205,.33,.55,.52,170.,0,5000),(10.6743,40.8652,m32,.32,.11,.86,170.,1,4500)]:
        P=radec(ra,de,d);x,y,z=c.see(P[None]);m=P/d;I=np.zeros_like(sky);e=unit(np.cross([0,0,1],m));n=np.cross(m,e);ax=n*math.cos(math.radians(pa))+e*math.sin(math.radians(pa));q=c.R@ax;ang=math.atan2(-q[1],q[0]);print('companion',x[0],y[0],'%.0f kpc'%z[0],'re px %.0f'%(re/z[0]*c.f))
        _gal(I,x,y,lumcol(kelvin(T))*(L*(c.f/z[0])**2),np.array([re/z[0]*c.f]),np.array([ba]),np.array([ang]),np.array([k]))
        r=np.random.default_rng(int(ra));k=int(5200*L/.33);g=r.gamma(2,re/1.678,k);t=r.uniform(0,2*np.pi,k);X=ax*(g*np.cos(t))[:,None]+np.cross(m,ax)*(g*np.sin(t)*ba)[:,None]+m*(r.normal(0,1,k)*g*.4)[:,None]+P;M=-2.6+r.exponential(.5,k);u,v,w=c.see(X);ok=w>1;splat(I,u[ok],v[ok],(lumcol(kelvin(r.uniform(3600,4900,k)))*(10**(-.4*(M-4.83))/1e9*(c.f/np.maximum(w,1))**2)[:,None])[ok],.6)
        e,q=to_and(c.eye),to_and(P);t=e[2]/(e[2]-q[2]);f=e+(q-e)*t;hid=0<t<1 and math.hypot(f[0],f[1])<24.;u,v=int(np.clip(x[0],0,c.w-1)),int(np.clip(y[0],0,c.h-1));print('  %.1f kpc from the disc,'%q[2],'behind it: seen through the disc %.1f kpc from its centre, which lets through'%math.hypot(f[0],f[1]) if hid else 'in front of it or beside it',A[v,u].round(2) if hid else '');sky+=I*A if hid else I
    return sky
def home(c,I,ss=5,half=(150,110)):
    """our own Galaxy, small, at its true distance, the same model as in still 09"""
    g=inframe(c,GAL,-GAL.T@SUN);x,y,z=g.see(np.zeros((1,3)));a=[max(0,int(x[0])-half[0]),max(0,int(y[0])-half[1])];w=(a[0],a[1],min(c.w-a[0],2*half[0]),min(c.h-a[1],2*half[1]));J,A=light(g,mw(4 if c.w<1000 else 2),ss,win=w);print('home at',x[0],y[0],'%.0f kpc'%z[0]);J,A=[cv2.GaussianBlur(q,(0,0),.75*c.w/1920) for q in(J,A)];v=np.s_[w[1]:w[1]+w[3],w[0]:w[0]+w[2]];I[v]=I[v]*A+J;return I
if __name__=='__main__':
    import resource
    a=dict(k.split('=') for k in sys.argv[1:]);w=int(a.pop('w',960));o=a.pop('o','an');ss=int(a.pop('ss',1));ev=float(a.pop('ev',3.2));con=float(a.pop('con',1.22));step=int(a.pop('step',2 if w<1000 else 1));ck={k:eval(a.pop(k)) for k in('at','mwx','mwy','fov','roll') if k in a};nd=eval(a.pop('n205','824.'))
    fin=a.pop('final',None)
    for k,v in a.items():(MM if k in MM else S)[k]=eval(v)
    c=camera(w=w,h=round(w*H/W/2)*2,**ck);import time;t0=time.time();I=np.zeros((c.h,c.w,3));behind10(c,I);home(c,I,half=(int(150*w/1920),int(110*w/1920)));print('%.0fs'%(time.time()-t0));from behind import halo;halo(c,I,P31,9000,rmax=100.);J,A=light(inframe(c,AND,P31),m31(step),ss);I=I*A+J;companions(c,I,A**(1/MM['strong']),n205=nd);np.save(SP+o+'.npy',I.astype(np.float32));print(I.shape,'%.0fs'%(time.time()-t0),np.percentile(I[...,1],(50,90,99,99.9,100)))
    x,y,z=c.see(np.array([[0,0,0],P31]));print('Milky Way at',x[0],y[0],'%.0f kpc'%z[0],'Andromeda at',x[1],y[1],'%.0f kpc'%z[1]);develop(I,'10_local_group' if fin else o,exposure=ev,contrast=con,keep=bool(fin),folder=None if fin else SP)
    print('most memory used %.1f GB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6))
