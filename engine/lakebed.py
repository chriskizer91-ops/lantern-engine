"""the bottom of a lake: silt with ripples, drifts against whatever lies in it, stones, and the ice far above"""
import numpy as np,math,cv2
from sculptor import Clay,Mesh,unit
def _noise(n,cells,seed,oct=5,gain=.5):
    r=np.random.default_rng(seed);o=np.zeros((n,n),np.float32);a=1.
    for k in range(oct):
        c=int(cells*2**k)+3
        if c>n:break
        o+=a*cv2.resize(r.normal(size=(c,c)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC);a*=gain
    return o
def grid(X,Y,Z):
    """a mesh from a height map"""
    ny,nx=Z.shape;P=np.stack([X,Y,Z],2).astype(np.float32);du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0);n=unit(np.cross(du,dv)).astype(np.float32);q=np.zeros((ny*nx,12),np.float32);q[:,:3]=P.reshape(-1,3);q[:,3:6]=n.reshape(-1,3);b=cv2.GaussianBlur(Z.astype(np.float32),(0,0),6);q[:,6]=np.clip(1-(b-Z)*3,.35,1).reshape(-1);q[:,7]=.5
    i=np.arange(ny*nx).reshape(ny,nx);a,b,c,d=(i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]);return Mesh(q,np.concatenate([np.stack([a,b,c],2).reshape(-1,3),np.stack([a,c,d],2).reshape(-1,3)]).astype(np.uint32))
class Bed:
    def __init__(s,size=22.,n=1500,centre=(-4.5,0),seed=3,touch=None):
        """touch: points (x,y,z) of things lying here; silt gathers against them"""
        s.size,s.n,s.c=size,n,np.array(centre,float);t=np.linspace(-1,1,n);w=size*(t*.62+.38*t**3)*1.;X,Y=np.meshgrid(w+s.c[0],w+s.c[1]);s.w=w
        big=_noise(n,5,seed,3);mid=_noise(n,36,seed+1,4);Z=big*.10+mid*.020
        # ripples, bending
        a=.55+big*.35;ph=(X*np.cos(a)+Y*np.sin(a))*9.+mid*2.2+big*5;Z+=(np.abs(np.sin(ph*.5))**1.4)*.022*np.clip(.6+_noise(n,9,seed+5,3)*.8,0,1.4);Z+=_noise(n,300,seed+2,2)*.0035
        if touch is not None:
            u=np.interp(touch[:,0]-s.c[0],w,np.arange(n));v=np.interp(touch[:,1]-s.c[1],w,np.arange(n));m=np.zeros((n,n),np.float32);near=touch[:,2]<.55;m[v[near].astype(int),u[near].astype(int)]=np.clip(1.25-touch[near,2]*2.0,0,1);m=cv2.dilate(m,np.ones((5,5),np.uint8));k=n/(2*size)
            d1=np.clip(cv2.GaussianBlur(m,(0,0),k*.10)*2.2,0,1);d2=np.clip(cv2.GaussianBlur(m,(0,0),k*.42)*2.0,0,1);Z+=d1*.045+d2*.105*(1+mid*.35)
        far=np.hypot(X-s.c[0],Y-s.c[1]);Z+=np.clip(far-9,0,None)**1.5*.018*(1+big*.35)
        s.X,s.Y,s.Z=X,Y,Z.astype(np.float32)
    def mesh(s):return grid(s.X,s.Y,s.Z)
    def height(s,x,y):return float(s.Z[int(np.clip(np.interp(y-s.c[1],s.w,np.arange(s.n)),0,s.n-1)),int(np.clip(np.interp(x-s.c[0],s.w,np.arange(s.n)),0,s.n-1))])
def stone(seed,h=.02):
    r=np.random.default_rng(seed);c=Clay(seed=seed*3.1,lump=.10,lumpf=1.6,stri=0.,pit=.004,pitf=12,chip=.05,chipf=2.2,crack=.02,crackf=2.)
    for k in range(4):c.lump(r.normal(size=3)*[.22,.22,.12],r.uniform(.28,.52,3)*[1,.62,1],k=.14)
    for k in range(5):q=unit(r.normal(size=3)+[0,0,.3]);c.scoop(q*1.38,(.95,.95,.95),k=.05)     # flat broken faces
    return c.mesh(h)
def ceiling(size=60.,n=700,z=14.,centre=(-4.5,0),seed=9,hole=None):
    """the underside of the ice"""
    w=np.linspace(-1,1,n)*size;X,Y=np.meshgrid(w+centre[0],w+centre[1]);big=_noise(n,14,seed,4);Z=z+big*.12+np.abs(_noise(n,40,seed+4,3))*.10;return grid(X[:,::-1],Y,Z)
