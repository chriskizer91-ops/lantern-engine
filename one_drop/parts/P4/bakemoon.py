"""the ground of the Moon's far north for 98 to 109 s, as fine as the picture needs it, with its light baked in (the Sun does not move, so shadows stay where they are).
   real heights every 118 m (getlola.py) laid on a flat sheet over the ground we pass, 79 m a point near by (A) and 158 m further out (B); below that invented small craters, hummocks and blocks with the Moon's own statistics (small.py)
   python3 bakemoon.py heights|craters|light|all   → data/parts/P4/A_*.npy, B_*.npy   (h: uint16, .3052 m a step from -10 km; s: slopes along x,y, int16 / 8192; v: how much of the Sun is up, 0..255; a: brightness of the soil against the colour map, 128 = same)"""
import os,sys,math,time,numpy as np
HERE='/home/user/lantern-engine/one_drop';C=HERE+'/data/parts/P4';sys.path[:0]=[HERE,HERE+'/scenes/earth']
os.environ.setdefault('NUMBA_CACHE_DIR',C+'/nb')
from numba import njit,prange
RM=1737.4
EZ=np.array([-0.0395613,-0.0895136,0.9951996])                                             # placeholder, replaced below: middle of the sheet (84.38 N, 113.83 W), x across the picture at 101 s, y ahead
_a,_o=np.radians([84.38259342747679,-113.82721885686736]);EZ=np.array([math.cos(_a)*math.cos(_o),math.cos(_a)*math.sin(_o),math.sin(_a)])
BOX=dict(A=(-258.,352.,-382.,300.),B=(-330.,900.,-890.,300.));PX=dict(A=.079,B=.158)
def axes_():
    import json;f=C+'/sheet.json'
    if not os.path.exists(f):
        os.environ.setdefault('FILM','final');import draw as D;p=D.pose(D.early(101.));r=D.MV.MF@p['R'][0];ex=r-(r@EZ)*EZ;ex/=np.linalg.norm(ex);s=D.MV.MF@D.unit(D.SP-D.MP);json.dump(dict(ex=list(ex),sun=list(s)),open(f,'w'))
    z=json.load(open(f));ex=np.array(z['ex']);return ex,np.cross(EZ,ex),np.array(z['sun'])
def size(n):b=BOX[n];q=PX[n];return round((b[3]-b[2])/q/2)*2,round((b[1]-b[0])/q/2)*2
def xy(n,r0,r1):
    """places of the points of rows r0..r1: directions (…,3)"""
    ex,ey,_=axes_();h,w=size(n);b=BOX[n];q=PX[n];X,Y=np.meshgrid(b[0]+(np.arange(w)+.5)*q,b[2]+(np.arange(r0,r1)+.5)*q);k=(X*X+Y*Y)/(4*RM*RM);d=(X/RM)[...,None]*ex+(Y/RM)[...,None]*ey+(1-k)[...,None]*EZ;return d/(1+k)[...,None]
@njit(parallel=True,cache=True,fastmath=True)
def cubic(H,D,w0):
    """real heights (km) at these directions, soft cubic between the points"""
    n,m=D.shape[:2];o=np.zeros((n,m),np.float32);h,w=H.shape;R=46080
    for i in prange(n):
        P=np.empty(4);Q=np.empty(4)
        for j in range(m):
            x,y,z=D[i,j];v=(math.acos(min(max(z,-1.),1.))/math.pi)*R-.5 if z<.9 else (math.atan2(math.sqrt(x*x+y*y),z)/math.pi)*R-.5;u=(math.atan2(y,x)/(2*math.pi)+.5)*w-.5;a=int(math.floor(v));b=int(math.floor(u));p=v-a;q=u-b
            for A_,t in((P,p),(Q,q)):A_[0]=((-.5*t+1)*t-.5)*t;A_[1]=(1.5*t-2.5)*t*t+1;A_[2]=((-1.5*t+2)*t+.5)*t;A_[3]=(.5*t-.5)*t*t      # Catmull-Rom: keeps what was measured
            s=0.
            for k in range(4):
                r=a-1+k;sh=0
                if r<0:r=-1-r;sh=w//2
                if r>=h:r=h-1
                for l in range(4):s+=P[k]*Q[l]*H[r,(b-1+l+sh)%w]
            o[i,j]=s*.0005
    return o
def enc(h):return np.clip((h+10.)/.0003052+.5,0,65535).astype(np.uint16)
def heights(n):
    H=np.load(C+'/lola.npy',mmap_mode='r');h,w=size(n);O=np.lib.format.open_memmap(C+f'/{n}_h.npy','w+',np.uint16,(h,w))
    for r in range(0,h,512):O[r:r+512]=enc(cubic(H,xy(n,r,min(h,r+512)),0))
    O.flush();print(n,O.shape,'heights',O.min()*.0003052-10,O.max()*.0003052-10)
if __name__=='__main__':
    t=time.time()
    for q in sys.argv[1:]:
        if q=='heights':[heights(n) for n in 'AB']
    print(round(time.time()-t),'s')
