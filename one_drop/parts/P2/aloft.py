"""P2, the second half: the land of still 04 from way.at(T), and how it is laid behind the mist.
   raw(T) → linear light, distance (both kept in data/parts/P2/land/ until the film is drawn)      steady(n) → the same, averaged over the frames around it, each moved to its place: no flicker of leaves
   shown(I,z) → what still 04's own look makes of it, 0…1        behind(D) → that picture as light in the units of still 03, so that mist can be put in front of it        python3 aloft.py w spp T …  tests"""
import sys,os,math,time,io,contextlib,ctypes as C,subprocess,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path[:0]=[HERE,ROOT,ROOT+'/scenes/land'];D=ROOT+'/data/parts/P2/land/';os.makedirs(D,exist_ok=True)
import way,film,kit
_so=HERE+'/land.so'
if not os.path.exists(_so) or os.path.getmtime(HERE+'/land.c')>os.path.getmtime(_so):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-I'+ROOT+'/scenes/land',HERE+'/land.c','-o',_so,'-lm'],check=True)
_open=C.CDLL;C.CDLL=lambda p,*a,**k:_open(_so if str(p).endswith('scenes/land/land.so') else p,*a,**k)          # the land painter with P3's one repair
import render as RD,finish as FN
from lib import set_air
C.CDLL=_open
_up=False
def start():
    global _up
    if not _up:set_air(haze=.020e-3,ray=(7.13e-6,13.8e-6,32.9e-6),Hh=1100.,mix=500.,blue=1.5,absorb=.06,E0=(1.,.88,.82));RD.world();sk=RD.skylight(amb=1.);RD.skylight=lambda *a,**k:sk;_up=True
def camera(T,w,h):K=way.at(T);E=K['eye'];return kit.Cam(E,E+K['R'][2],(0,0,1),K['fov'],w,h),K
def draw(T,w=960,spp=4,seed=None):
    start();h=round(w*402/960);c,K=camera(T,w,h)
    with contextlib.redirect_stdout(io.StringIO()):I,z=RD.picture(c,spp,air=(120,50),seed=int(round(T*24))*7+3 if seed is None else seed)
    return I,z
A0,A1=round(45.2*24)-3,round(58.6*24)+4                                                                # the frames that are painted
def plan(n):
    """how fine frame n is painted: width, rays a point (1, 4, 9 or 16)"""
    return (640,1) if n<1188 else (960,4 if n>=1364 and n%2==0 else 1)
def raw(n):
    """frame n of the land: linear light, distance along the ray (m), painted once and kept"""
    f=f'{D}{n:05d}.npz'
    if not os.path.exists(f):I,z=draw(n/24,*plan(n));np.savez(f+'.tmp.npz',I=I.astype(np.float16),z=(z/100).astype(np.float16));os.replace(f+'.tmp.npz',f)
    if n not in _rc:
        if len(_rc)>12:_rc.pop(min(_rc))
        q=np.load(f);I,z=q['I'].astype(np.float32),q['z'].astype(np.float32)*100
        if I.shape[1]!=960:I=cv2.resize(I,(960,402),interpolation=cv2.INTER_CUBIC);z=cv2.resize(z,(960,402),interpolation=cv2.INTER_NEAREST)
        _rc[n]=(I,z)
    return _rc[n]
_rc={}
def flow(z,a,b,w,h):
    """where the points of frame a (camera way.at) lie in frame b. z = distance along the ray in a"""
    A,B=way.at(a),way.at(b);x=(np.arange(w)+.5-w/2)/(A['f']*w);y=(h/2-np.arange(h)-.5)/(A['f']*w);X,Y=np.meshgrid(x,y);d=X[...,None]*A['R'][0]+Y[...,None]*A['R'][1]+A['R'][2];d/=np.linalg.norm(d,axis=-1,keepdims=True);t=np.where(z>50,z,4e5);p=(A['eye']-B['eye'])+d*t[...,None];q=p@B['R'].T;g=B['f']*w;return (w/2+q[...,0]/q[...,2]*g-.5).astype(np.float32),(h/2-q[...,1]/q[...,2]*g-.5).astype(np.float32),np.linalg.norm(p,axis=-1).astype(np.float32)
def steady(n,k=3):
    """frame n averaged with the ones around it, each moved to its place through the distances"""
    I,z=raw(n);h,w=I.shape[:2];z1=cv2.medianBlur(z,3);g0=plan(n)[1];s=I*g0;g=np.full((h,w),g0,np.float32)
    for m in range(max(A0,n-k),min(A1,n+k)+1):
        if m==n:continue
        J,zj=raw(m);u,v,t=flow(z1,n/24,m/24,w,h);J=np.maximum(cv2.remap(J,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0);zz=cv2.remap(zj,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);ok=((u>=0)&(v>=0)&(u<=w-1)&(v<=h-1)&((np.abs(zz-t)<.08*t+80)|(z1<50))).astype(np.float32)*plan(m)[1];s+=J*ok[...,None];g+=ok
    return s/g[...,None],z1
_ve=None
def veil(T):
    """the light of the darkest hundredth of the picture, as a smooth curve in time (finish.py measures it picture by picture, which would flicker)"""
    global _ve
    if _ve is None:
        f=D+'veil.npy'
        if os.path.exists(f):_ve=np.load(f)
        else:return None
    return float(np.interp(T,_ve[0],_ve[1]))
def measure():
    N=[n for n in range(A0,A1+1,4)];v=[float(np.percentile(cv2.resize(steady(n,1)[0],(960,402))[...,1],1)) for n in N];x=np.pad(np.log(v),6,'edge');g=np.exp(-.5*(np.arange(-6,7)/2.4)**2);g/=g.sum();np.save(D+'veil.npy',np.stack([np.array(N)/24,np.exp(np.convolve(x,g,'valid'))]));print(np.round(v,5))
def tone(I,z,T):
    v=veil(T) if T else None
    if v is None:return FN.tone(I,z,**FN.Q)
    p=np.percentile;np.percentile=lambda *a,**k:v
    try:return FN.tone(I,z,**FN.Q)
    finally:np.percentile=p
def shown(I,z,T=None):J=tone(I,z,T);h,w=J.shape[:2];k=w/1920;J=kit.glow(np.nan_to_num(J),.06,sizes=tuple(max(.6,s*k) for s in(3,9,28,85)));X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h)*h/w);return kit.film(J*(1-.10*(X*X+Y*Y))[...,None].astype(np.float32),FN.E['exposure'],FN.E['contrast'],FN.E['colour'])
_x=np.linspace(0,1,4097);_y=15.5*_x**6-40.14*_x**5+31.96*_x**4-6.868*_x**3+.4298*_x**2+.1191*_x-.00232;_j=np.argmax(_y>=_y.max()*.9999);_y=np.maximum.accumulate(_y[:_j+1]);_x=_x[:_j+1]
def behind(D,look):
    """undoes kit.film with the numbers of `look`: display 0…1 → linear light"""
    l=(D@np.array([.2126,.7152,.0722],np.float32))[...,None];y=np.clip(l+(D-l)/look['colour'],0,1)**(1/look['contrast']);y=np.clip(y@kit._A.T,1e-4,.9995);x=np.interp(y,_y,_x);x=2**(x*16.5-12.47393);return np.maximum((x@kit._B.T.astype(np.float64))*2**-look['exposure'],0).astype(np.float32)
if __name__=='__main__':
    S='/tmp/claude-0/s/325160146313/scratchpad/p2';w,spp=int(sys.argv[1]),int(sys.argv[2]);t=time.time();start();print('open',round(time.time()-t,1))
    for T in map(float,sys.argv[3:]):t=time.time();c=time.process_time();I,z=draw(T,w,spp);print(T,f'{time.time()-t:.1f}s cpu {time.process_time()-c:.1f}',flush=True);q=shown(I,z);cv2.imwrite(f'{S}/l_{T:05.2f}.png',(q[...,::-1]*255).round().astype(np.uint8))
