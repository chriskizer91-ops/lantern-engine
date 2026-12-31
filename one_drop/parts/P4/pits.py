"""invented ground below what the laser map can hold: craters of 160 to 600 m in the numbers found on the real Moon, hummocks, low ridges, blocky patches. everything is fixed to the ground and comes out the same every time (seeds).
   numbers: more than D km wide per square km = .0724 D^-1.83 (an old surface that is full: Trask, Hartmann); fresh ones a fifth as deep as wide, rim .036 D high; older ones shallower and softer; few on steep walls (the soil creeps down), fewer on smooth dark plains; those the map already holds (over about 350 m) fade out"""
import math,numpy as np,cv2
from numba import njit
def noise(shape,cell,seed,big=512):
    """soft noise, one bump every `cell` points, spread 1"""
    h,w=shape;r=np.random.default_rng(seed);a=r.normal(0,1,(int(h/cell)+4,int(w/cell)+4)).astype(np.float32);M=np.float32([[cell,0,-cell*r.uniform(.5,1.5)],[0,cell,-cell*r.uniform(.5,1.5)]]);return cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)*1.35
@njit(cache=True)
def stamp(h,a,x,y,R,dep,soft,fresh,q,far):
    """craters into the height sheet (km) and the brightness sheet. x,y,R in points; dep km; q size of a point, km"""
    H,W=h.shape
    for i in range(len(x)):
        r=R[i]*far;x0=max(0,int(x[i]-r));x1=min(W,int(x[i]+r)+2);y0=max(0,int(y[i]-r));y1=min(H,int(y[i]+r)+2);d=dep[i];s=soft[i];rim=.18*d*(1-.75*s);f=fresh[i]
        for v in range(y0,y1):
            for u in range(x0,x1):
                g=math.sqrt((u-x[i])**2+(v-y[i])**2)/R[i]
                if g>=far:continue
                w=1-g/far;w=w*w*(3-2*w) if g>1 else 1.
                b=(-d+(d+rim)*g*g if g<1 else rim*g**-3*w) if g<1.6 or g>=1 else 0.
                o=-.8*d*math.exp(-(g/.62)**2)+.7*rim*math.exp(-((g-1.05)/.35)**2)
                h[v,u]+=b*(1-s)+o*s
                if f>0:a[v,u]+=f*(1. if g<1.1 else math.exp(-(g-1.1)*1.6)*w)
def population(box,Dmin,Dmax,seed):
    """places (km), widths, ages of the craters in this box. bigger ones are drawn first, so that a smaller Dmin only adds"""
    A=(box[1]-box[0])*(box[3]-box[2]);r=np.random.default_rng(seed);n=int(A*.0724*(Dmin**-1.83-Dmax**-1.83));u=r.random(n);D=(Dmin**-1.83-u*(Dmin**-1.83-Dmax**-1.83))**(-1/1.83);return r.uniform(box[0],box[1],n),r.uniform(box[2],box[3],n),D,r.random(n),r.random(n)
