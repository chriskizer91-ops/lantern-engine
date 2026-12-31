"""the air of the Earth, physically: thin gas (Rayleigh), haze (Mie), ozone, light scattered once by marching, more than once by a table
   (Hillaire 2020). any set of wavelengths. radiance is in units where a white sheet facing the Sun in space is 1 (pi L / E0)"""
import numpy as np,math
from numba import njit,prange
R=6371.;TOP=6471.;HR=8.;HM=1.6
def rayleigh(l):l=l/1000.;return .008569*l**-4*(1+.0113*l**-2+.00013*l**-4)/HR           # per km at sea level
_OZ=np.array([[400,.0],[440,.13],[480,.70],[520,1.85],[560,3.9],[600,5.1],[640,2.9],[680,1.35],[740,.45],[865,.02]])
def ozone(l):return np.interp(l,_OZ[:,0],_OZ[:,1])*1e-21*8.07e18/15.                      # per km at the peak of the tent (300 DU)
def cie(l):
    g=lambda m,a,b:np.exp(-.5*((l-m)/np.where(l<m,a,b))**2);return np.stack([1.056*g(599.8,37.9,31)+.362*g(442,16,26.7)-.065*g(501.1,20.4,26.2),.821*g(568.8,46.9,40.5)+.286*g(530.9,16.3,31.1),1.217*g(437,11.8,36)+.681*g(459,26,13.8)])
def to_rgb(lam):
    """matrix (n,3): light at these wavelengths (white sheet in sunlight = 1 each) → linear sRGB (white sheet = 1,1,1)"""
    f=np.arange(380,781,2.);S=1/(f**5*(np.exp(1.4388e7/(f*5778))-1));C=cie(f)*S;W=np.stack([np.interp(f,lam,np.eye(len(lam))[i]) for i in range(len(lam))])
    X=C@W.T;M=np.array([[3.2406,-1.5372,-.4986],[-.9689,1.8758,.0415],[.0557,-.2040,1.0570]]);w=X.sum(1);bf=np.array([[.8951,.2664,-.1614],[-.7502,1.7135,.0367],[.0389,-.0685,1.0296]]);D65=np.array([.95047,1.,1.08883]);w=w/w[1];ca=np.linalg.inv(bf)@np.diag((bf@D65)/(bf@w))@bf
    A=M@ca@X;return (A/A.sum(1,keepdims=True)).T
@njit(cache=True)
def dens(h):
    return math.exp(-h/HR),math.exp(-h/HM),max(0.,1-abs(h-25.)/15.)
@njit(cache=True)
def tmap(r,mu):
    H=math.sqrt(TOP*TOP-R*R);rho=math.sqrt(max(r*r-R*R,0.));d=max(0.,-r*mu+math.sqrt(max(r*r*(mu*mu-1)+TOP*TOP,0.)));a=TOP-r;b=rho+H;return (d-a)/(b-a),rho/H
@njit(parallel=True,cache=True)
def _trans(bR,bM,bO,nr,nm):
    n=len(bR);T=np.zeros((nr,nm,n));H=math.sqrt(TOP*TOP-R*R)
    for i in prange(nr):
        rho=H*(i/(nr-1));r=math.sqrt(rho*rho+R*R)
        for j in range(nm):
            a=TOP-r;b=rho+H;d=a+(b-a)*(j/(nm-1));mu=1. if d<1e-6 else min(1.,max(-1.,(H*H-rho*rho-d*d)/(2*r*d)));N=400;s=0.;m=0.;o=0.;dt=d/N
            for k in range(N):
                t=(k+.5)*dt;h=math.sqrt(r*r+t*t+2*r*mu*t)-R;x,y,z=dens(max(h,0.));s+=x*dt;m+=y*dt;o+=z*dt
            for l in range(n):T[i,j,l]=math.exp(-(bR[l]*s+bM[l]*1.0*m+bO[l]*o))
    return T
@njit(cache=True)
def sunT(T,r,mu,out):
    """light of the Sun that arrives at height r under angle mu (cos to straight up), with the Sun's disc sinking behind the edge"""
    n=T.shape[2];nr,nm=T.shape[:2];r=min(max(r,R+.001),TOP-.001);mh=-math.sqrt(max(0.,1-(R/r)**2));q=(mu-mh)/.0093+.5
    if q<=0:
        for l in range(n):out[l]=0.
        return
    q=min(q,1.);q=q*q*(3-2*q);x,y=tmap(r,max(mu,mh+1e-4));x=min(max(x,0.),1.)*(nm-1);y=min(max(y,0.),1.)*(nr-1);a=min(int(x),nm-2);b=min(int(y),nr-2);u=x-a;v=y-b
    for l in range(n):out[l]=q*((T[b,a,l]*(1-u)+T[b,a+1,l]*u)*(1-v)+(T[b+1,a,l]*(1-u)+T[b+1,a+1,l]*u)*v)
@njit(cache=True)
def msL(M,r,mu,out):
    nr,nm,n=M.shape;x=min(max((mu+.4)/1.4,0.),1.)*(nm-1);y=math.sqrt(min(max((r-R)/(TOP-R),0.),1.))*(nr-1);a=min(int(x),nm-2);b=min(int(y),nr-2);u=x-a;v=y-b
    for l in range(n):out[l]=(M[b,a,l]*(1-u)+M[b,a+1,l]*u)*(1-v)+(M[b+1,a,l]*(1-u)+M[b+1,a+1,l]*u)*v
@njit(cache=True)
def hits(ox,oy,oz,dx,dy,dz,rad):
    b=ox*dx+oy*dy+oz*dz;c=ox*ox+oy*oy+oz*oz-rad*rad;q=b*b-c
    if q<0:return 1e30,-1e30
    q=math.sqrt(q);return -b-q,-b+q
@njit(cache=True)
def pm(c,g):return (1-g*g)/(4*math.pi*(1+g*g-2*g*c)**1.5)
@njit(cache=True)
def march(o,d,s,rb,air,L,Tr,N):
    """light added by the air between the eye and the sphere of radius rb (or out the other side), and what gets through.
       air=(T,M,bR,bM,bO). L,Tr are filled. returns distance to the ground, or -1"""
    T,M,bR,bM,bO=air;n=len(bR)
    for l in range(n):L[l]=0.;Tr[l]=1.
    a,b=hits(o[0],o[1],o[2],d[0],d[1],d[2],TOP)
    if b<=0 or a>b:return -1.
    a=max(a,0.);g0,g1=hits(o[0],o[1],o[2],d[0],d[1],d[2],rb);hit=g0>0 and g0<1e29;tm=-(o[0]*d[0]+o[1]*d[1]+o[2]*d[2])
    if hit:b=g0
    c=d[0]*s[0]+d[1]*s[1]+d[2]*s[2];pR=3/(16*math.pi)*(1+c*c);pM=.92*pm(c,.76)+.08*pm(c,-.3);St=np.empty(n);Ms=np.empty(n);lo=a
    for k in range(N):
        # finer steps low down: near the ground, or round the lowest point of a ray that misses it
        if hit:u=(k+1)/N;hi=b-(b-a)*(1-u)**2
        else:
            u=2*(k+1)/N-1;w=abs(u)**1.7;hi=tm+(b-tm)*w if u>=0 else tm-(tm-a)*w
        dt=hi-lo;t=.5*(lo+hi);lo=hi;x=o[0]+d[0]*t;y=o[1]+d[1]*t;z=o[2]+d[2]*t;r=math.sqrt(x*x+y*y+z*z);h=max(r-R,0.);A,B,C=dens(h);mu=(x*s[0]+y*s[1]+z*s[2])/r;sunT(T,r,mu,St);msL(M,r,mu,Ms)
        for l in range(n):
            sr=bR[l]*A;sm=bM[l]*B;e=sr+sm+bO[l]*C;q=math.exp(-e*dt);S=(sr*pR+.95*sm*pM)*St[l]*math.pi+(sr+.95*sm)*Ms[l]
            L[l]+=Tr[l]*(S*(1-q)/e if e>1e-12 else 0.);Tr[l]*=q
    return b if hit else -1.
@njit(parallel=True,cache=True)
def _ms(T,bR,bM,bO,nr,nm,alb):
    n=len(bR);M=np.zeros((nr,nm,n));air0=(T,M,bR,bM,bO);K=8
    for i in prange(nr):
        r=R+max(.01,(TOP-R-.05)*(i/(nr-1))**2)
        for j in range(nm):
            mus=-.4+1.4*j/(nm-1);s=np.array([math.sqrt(max(0,1-mus*mus)),0.,mus]);L2=np.zeros(n);F=np.zeros(n);St=np.empty(n);o=np.array([0.,0.,r])
            for a in range(K):
                ct=1-2*(a+.5)/K;st=math.sqrt(1-ct*ct)
                for b in range(K):
                    ph=2*math.pi*(b+.5)/K;d=np.array([st*math.cos(ph),st*math.sin(ph),ct]);g0,g1=hits(0.,0.,r,d[0],d[1],d[2],R);t0,t1=hits(0.,0.,r,d[0],d[1],d[2],TOP);hit=g0>0 and g0<1e29;e1=g0 if hit else t1;N=24;Tr=np.ones(n);lo=0.
                    for k in range(N):
                        hi=e1*((k+1)/N)**1.5;dt=hi-lo;t=.5*(lo+hi);lo=hi;x=d[0]*t;y=d[1]*t;z=r+d[2]*t;q=math.sqrt(x*x+y*y+z*z);A,B,C=dens(max(q-R,0.));mu=(x*s[0]+z*s[2])/q;sunT(T,q,mu,St)
                        for l in range(n):
                            sc=bR[l]*A+.95*bM[l]*B;e=bR[l]*A+bM[l]*B+bO[l]*C;w=math.exp(-e*dt);I=(1-w)/e if e>1e-12 else 0.
                            L2[l]+=Tr[l]*sc*I*St[l]/(4*math.pi)*math.pi/(K*K);F[l]+=Tr[l]*sc*I/(K*K);Tr[l]*=w
                    if hit:
                        x=d[0]*e1;y=d[1]*e1;z=r+d[2]*e1;mu=(x*s[0]+z*s[2])/R;sunT(T,R+.01,mu,St)
                        for l in range(n):L2[l]+=Tr[l]*max(mu,0.)*St[l]*alb/(K*K)
            for l in range(n):M[i,j,l]=L2[l]/(1-F[l])
    return M
def build(lam,haze=.09,alb=.3):
    """everything the air needs for these wavelengths (nm)"""
    lam=np.asarray(lam,float);bR=rayleigh(lam);bM=haze*(lam/550.)**-1.2/HM;bO=ozone(lam);T=_trans(bR,bM,bO,96,384);M=_ms(T,bR,bM,bO,32,72,alb);return (T,M,bR,bM,bO)
@njit(parallel=True,cache=True)
def many(o,d,s,rb,air,N):
    n=len(air[2]);m=len(d);L=np.zeros((m,n));Tr=np.zeros((m,n));t=np.zeros(m)
    for i in prange(m):
        l=np.empty(n);q=np.empty(n);t[i]=march(o,d[i],s,rb[i],air,l,q,N);L[i]=l;Tr[i]=q
    return L,Tr,t
@njit(parallel=True,cache=True)
def groundlight(h,mu,air):
    """sunlight + skylight on a level surface at height h (white sheet facing the Sun in space = 1). rough skylight: twice pi times the table's scattered light"""
    n=len(air[2]);m=len(h);E=np.zeros((m,n))
    for i in prange(m):
        a=np.empty(n);b=np.empty(n);sunT(air[0],R+max(h[i],.01),mu[i],a);msL(air[1],R+h[i],mu[i],b)
        for l in range(n):E[i,l]=max(mu[i],0.)*a[l]
    return E
if __name__=='__main__':
    import time;t=time.time();lam=[440,480,520,560,600,640,680];A=build(lam);print('tables',time.time()-t,'s');print('to rgb',to_rgb(np.array(lam,float)).round(3))
    # straight down over black ground, Sun overhead-ish: reflectance of the clean air
    for sza in(0,45,70,85,90,95):
        s=np.array([math.sin(math.radians(sza)),0,math.cos(math.radians(sza))]);L,Tr,_=many(np.array([0,0,20000.]),np.array([[0,0,-1.]]),s,np.array([R]),A,40);print(sza,'air light',L[0].round(4),'rgb',(L[0]@to_rgb(np.array(lam,float))).round(4))
    print('through',Tr[0].round(3))
