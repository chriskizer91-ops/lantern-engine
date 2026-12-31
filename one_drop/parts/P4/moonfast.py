"""A quicker copy of scenes/earth/moon.py for moving pictures: same ground, same light, cheaper arithmetic (angles from a short polynomial, longer steps high above the ground, height limits by region).
   the Moon from NASA's measured heights (474 m) and colours: every pixel is a ray walked down to the real ground, then a second walk towards the Sun for the shadow.
   dust that scatters like the real Moon (lunar-Lambert after McEwen: dark, no shine). units: km from the Moon's middle, Moon-fixed axes"""
import numpy as np,math,os,cv2
from numba import njit,prange
R0=1737.4;TOPH=10.9
@njit(cache=True,fastmath=True,inline='always')
def at01(x):
    """arctangent for 0..1, right to 2e-8"""
    k=0.
    if x>.4142135623730951:x=(x-1)/(x+1);k=.7853981633974483
    y=x*x;return k+x*(1+y*(-.3333333333+y*(.1999999983+y*(-.142857066+y*(.1111084+y*(-.0908562+y*(.0763+y*(-.0586+y*.0295))))))))
@njit(cache=True,fastmath=True,inline='always')
def at2(y,x):
    a=abs(x);b=abs(y)
    if b<=a:r=at01(b/a) if a>0 else 0.
    else:r=1.5707963267948966-at01(a/b)
    if x<0:r=3.141592653589793-r
    return r if y>=0 else -r
@njit(cache=True,fastmath=True,inline='always')
def asn(z,r):return at2(z,math.sqrt(max(r*r-z*z,0.)))
@njit(cache=True,fastmath=True)
def hgt(H,x,y,z):
    """ground height in km (above R0) under a point, smooth (Catmull-Rom would ring; plain bilinear on a grid finer than the picture)"""
    r=math.sqrt(x*x+y*y+z*z);h,w=H.shape;v=(.5-asn(z,r)/math.pi)*h-.5;u=(at2(y,x)/(2*math.pi)+.5)*w-.5;v=min(max(v,0.),h-1.001);a=int(v);b=int(math.floor(u));p=v-a;q=u-b;b0=b%w;b1=(b+1)%w
    return ((H[a,b0]*(1-q)+H[a,b1]*q)*(1-p)+(H[a+1,b0]*(1-q)+H[a+1,b1]*q)*p)*.0005-10.
@njit(cache=True,fastmath=True)
def bspl(H,x,y,z):
    """the same, with a soft cubic (no facets), for slopes"""
    r=math.sqrt(x*x+y*y+z*z);h,w=H.shape;v=(.5-asn(z,r)/math.pi)*h-.5;u=(at2(y,x)/(2*math.pi)+.5)*w-.5;a=int(math.floor(v));b=int(math.floor(u));p=v-a;q=u-b;s=0.
    P=((1-p)**3/6,(3*p**3-6*p*p+4)/6,(-3*p**3+3*p*p+3*p+1)/6,p**3/6);Q=((1-q)**3/6,(3*q**3-6*q*q+4)/6,(-3*q**3+3*q*q+3*q+1)/6,q**3/6)
    for i in range(4):
        k=a-1+i;sh=0
        if k<0:k=-1-k;sh=w//2
        if k>=h:k=2*h-1-k;sh=w//2
        for j in range(4):s+=P[i]*Q[j]*H[k,(b-1+j+sh)%w]
    return s*.0005-10.
@njit(cache=True,fastmath=True)
def tex(C,x,y,z,o,k):
    r=math.sqrt(x*x+y*y+z*z);h,w=C.shape[:2];v=(.5-asn(z,r)/math.pi)*h-.5;u=(at2(y,x)/(2*math.pi)+.5)*w-.5;v=min(max(v,0.),h-1.001);a=int(v);b=int(math.floor(u));p=v-a;q=u-b;b0=b%w;b1=(b+1)%w
    for c in range(3):t=((C[a,b0,c]*(1-q)+C[a,b1,c]*q)*(1-p)+(C[a+1,b0,c]*(1-q)+C[a+1,b1,c]*q)*p)*k;o[c]=t/12.92 if t<.04045 else ((t+.055)/1.055)**2.4
@njit(cache=True,fastmath=True)
def top(M,x,y,z,r):
    """nothing within one block (16 points of the map, 7.5 km) of here reaches higher than this"""
    h,w=M.shape;a=min(max(int((.5-asn(z,r)/math.pi)*h),0),h-1);b=int((at2(y,x)/(2*math.pi)+.5)*w)%w;return M[a,b]
def limits(H):
    """highest ground by region, km above R0. H the finest map"""
    h,w=H.shape;q=w//1440;a=np.zeros((h//q,w//q),np.float32)
    for y in range(h//q):a[y]=np.asarray(H[y*q:y*q+q]).reshape(q,w//q,q).max((0,2))*.0005-10.
    a+=.02;b=np.maximum(a,np.maximum(np.roll(a,1,0),np.roll(a,-1,0)));b[0]=np.maximum(b[0],a[0].max());b[-1]=np.maximum(b[-1],a[-1].max());o=b.copy()
    for y in range(len(b)):
        c=max(math.cos(math.radians(90-(min(y+.5,len(b)-.5)-1)*180/len(b))) if y<len(b)//2 else math.cos(math.radians(90-(len(b)-y-1.5)*180/len(b))),1e-3);n=min(int(math.ceil(1.02/c)),w//q//2)
        if n>200:o[y]=b[y].max();continue
        o[y]=cv2.dilate(np.concatenate([b[y,-n:],b[y],b[y,:n]])[None],np.ones((1,2*n+1),np.uint8))[0,n:-n]
    return o
@njit(cache=True,fastmath=True)
def walk(H,o,d,cell,M):
    """distance to the ground along a ray, or -1"""
    b=o[0]*d[0]+o[1]*d[1]+o[2]*d[2];c=o[0]**2+o[1]**2+o[2]**2-(R0+TOPH)**2;q=b*b-c
    if q<=0:return -1.
    q=math.sqrt(q);t=max(-b-q,0.);e=-b+q;pt=t;g0=1.
    if e<=0:return -1.
    while t<e:
        x=o[0]+d[0]*t;y=o[1]+d[1]*t;z=o[2]+d[2]*t;q=math.sqrt(x*x+y*y+z*z);e_=q-R0-top(M,x,y,z,q)
        if e_>.2:
            v=-(x*d[0]+y*d[1]+z*d[2])/q;pt=t;t+=min(7.4,e_/v) if v>1e-6 else 7.4;continue
        g=q-R0-hgt(H,x,y,z)
        if g<0:
            lo,hi=pt,t
            for _ in range(12):
                m=.5*(lo+hi);x=o[0]+d[0]*m;y=o[1]+d[1]*m;z=o[2]+d[2]*m
                if math.sqrt(x*x+y*y+z*z)-R0-hgt(H,x,y,z)<0:hi=m
                else:lo=m
            return .5*(lo+hi)
        v=-(x*d[0]+y*d[1]+z*d[2])/q;pt=t;t+=max(cell*.5,.95*g/(max(v,0.)+.66*math.sqrt(max(1-v*v,0.))))
    return -1.
@njit(cache=True,fastmath=True)
def sunlit(H,x,y,z,s,cell,pen,M):
    """how much of the Sun's disc is above the ground around (0..1)"""
    r=math.sqrt(x*x+y*y+z*z);t=cell*.8;mn=1e9;px,py,pz=x,y,z
    for _ in range(4000):
        a=x+s[0]*t;b=y+s[1]*t;c=z+s[2]*t;q=math.sqrt(a*a+b*b+c*c)
        if q>R0+TOPH and (a*s[0]+b*s[1]+c*s[2])>0:break
        e_=q-R0-top(M,a,b,c,q)-pen*1.05*t
        if e_>.2:
            v=-(a*s[0]+b*s[1]+c*s[2])/q+pen*1.05;t+=min(7.4,e_/v) if v>1e-6 else 7.4
            if t>1500:break
            continue
        g=q-R0-hgt(H,a,b,c);mn=min(mn,g/t)
        if mn<-pen:return 0.
        t+=max(cell*.6,abs(g)*1.1)
        if t>1500:break
    f=(mn/pen+1)*.5;f=min(max(f,0.),1.);return f*f*(3-2*f)
@njit(parallel=True,cache=True,fastmath=True)
def render(H,C,eye,D,sun,earth,shine,gain,cell,ck,M):
    """D (n,3) rays → (n,3) light (I/F with the Sun = 1), t"""
    n=len(D);O=np.zeros((n,3),np.float32);T=np.full(n,-1.,np.float32);S=np.zeros(n,np.float32)
    for i in prange(n):
        d=D[i];t=walk(H,eye,d,cell,M)
        if t<0:continue
        T[i]=t;x=eye[0]+d[0]*t;y=eye[1]+d[1]*t;z=eye[2]+d[2]*t;r=math.sqrt(x*x+y*y+z*z);ux,uy,uz=x/r,y/r,z/r
        # slope: two directions along the ground, about one cell apart
        ax,ay,az=-uy,ux,0.;k=math.sqrt(ax*ax+ay*ay)
        if k<1e-6:ax,ay,k=1.,0.,1.
        ax/=k;ay/=k;bx=uy*az-uz*ay;by=uz*ax-ux*az;bz=ux*ay-uy*ax;e=cell*.5
        ha=(bspl(H,x+ax*e,y+ay*e,z)-bspl(H,x-ax*e,y-ay*e,z))/(2*e);hb=(bspl(H,x+bx*e,y+by*e,z+bz*e)-bspl(H,x-bx*e,y-by*e,z-bz*e))/(2*e)
        nx=ux-ax*ha-bx*hb;ny=uy-ay*ha-by*hb;nz=uz-bz*hb;k=math.sqrt(nx*nx+ny*ny+nz*nz);nx/=k;ny/=k;nz/=k
        m0=nx*sun[0]+ny*sun[1]+nz*sun[2];mv=max(-(nx*d[0]+ny*d[1]+nz*d[2]),.02);q=np.empty(3);tex(C,x,y,z,q,ck);ca=-(d[0]*sun[0]+d[1]*sun[1]+d[2]*sun[2]);al=math.degrees(math.acos(min(max(ca,-1.),1.)));l=min(max(1-.019*al+2.42e-4*al*al-1.46e-6*al**3,0.),1.);ph=math.exp(-al/62.)*.92+.35*math.exp(-al/4.)*.2;v=0.
        if m0>0:
            v=sunlit(H,x+nx*.02,y+ny*.02,z+nz*.02,sun,cell,.00465,M);v*=ph*(2*l*m0/(m0+mv)+(1-l)*m0)
        S[i]=v;me=nx*earth[0]+ny*earth[1]+nz*earth[2];w=0.
        if me>0 and ux*earth[0]+uy*earth[1]+uz*earth[2]>-.03:w=shine*(2*.5*me/(me+mv)+.5*me)
        for c in range(3):O[i,c]=gain*q[c]*(v+w*(.85 if c==0 else 1. if c==1 else 1.25))
    return O,T,S
