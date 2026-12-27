"""The painter's hands: one moment in, one picture out. The C side is light.ispc (sky, ground, water, fog) and strokes.cpp (grass, birds, lights)."""
import numpy as np,ctypes as C,re,os,cv2
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));cv2.setNumThreads(1)
_t=re.sub(r'//.*','',open(HERE+'/engine/state.h').read());_d={k:int(v) for k,v in re.findall(r'#define (\w+) (\d+)',_t)};_b=_t[_t.index('{')+1:_t.rindex('}')]
_f=[]
for st in _b.split(';'):
    st=st.strip()
    if not st:continue
    for n in st[len('float'):].split(','):
        m=re.match(r'(\w+)(?:\[(\w+)\])?$',n.strip());k=m[2];_f.append((m[1],C.c_float*int(_d.get(k,k)) if k else C.c_float))
class State(C.Structure):
    _fields_=_f
    def set(s,**k):
        for a,v in k.items():
            if np.ndim(v):getattr(s,a)[:]=[float(q) for q in np.ravel(v)]
            else:setattr(s,a,float(v))
        return s
L=C.CDLL(HERE+'/build/painter.so');P=lambda a:a.ctypes.data_as(C.c_void_p);fl=C.c_float
def noise():
    f=HERE+'/build/noise.npz'
    if os.path.exists(f):
        try:z=np.load(f);return z['a'],z['b']
        except Exception:pass
    def mk(seed,be,lo):
        g=np.random.default_rng(seed);n=1024;k=np.hypot(np.fft.fftfreq(n)[:,None]*n,np.fft.rfftfreq(n)[None]*n);a=np.where(k>=lo,np.maximum(k,1)**-be,0);F=np.fft.rfft2(g.normal(size=(n,n)))*a;x=np.fft.irfft2(F);r=np.empty(n*n,'f4');r[np.argsort(x.ravel())]=np.linspace(0,1,n*n);return np.ascontiguousarray(r.reshape(n,n).astype('f4'))
    a,b=mk(1,1.75,2),mk(2,1.15,3);t=f+f'.{os.getpid()}.npz';np.savez(t,a=a,b=b);os.replace(t,f);return a,b
N1,N2=noise();LMN=512
lin=lambda c:-np.log(np.maximum(1-(np.asarray(c,float)/255.)**2.2,1e-4))          # a colour on the screen → light in the scene
def unit(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
class Eye:
    """a camera: at, and either to (a point) or yaw/pitch in degrees; fov is the height of the picture in degrees"""
    def __init__(s,at,to=None,yaw=0,pitch=0,roll=0,fov=40,shift=(0,0)):
        s.at=np.array(at,float)
        if to is not None:d=unit(np.array(to,float)-s.at)
        else:y,p=np.radians([yaw,pitch]);d=np.array([np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)])
        r=np.array([np.cos(y),0,-np.sin(y)]) if to is None else unit(np.cross([0,1.,0],d));u=np.cross(d,r);c,q=np.cos(np.radians(roll)),np.sin(np.radians(roll));s.d,s.r,s.u=d,r*c+u*q,u*c-r*q;s.fov=fov;s.shift=shift
    def into(s,S,W,H):
        S.set(W=W,H=H,f=H/2/np.tan(np.radians(s.fov)/2),cx=W/2+s.shift[0]*H,cy=H/2+s.shift[1]*H,o=s.at,r=s.r,u=s.u,d=s.d)
def scene(S,LM=None,lights=None,s0=.028,cs=3.0,far=520.,grass=True,under=None):
    """sky, ground, water, fog, then every blade; gives back light, not yet a picture"""
    W,H=int(S.W),int(S.H);im=np.zeros((H,W,3),'f4');LM=np.zeros((LMN,LMN),'f4') if LM is None else LM;L.paint(C.byref(S),P(N1),P(N2),P(LM),LMN,P(im),0,H);n=0
    if under is not None:under(im)
    if S.mirror<.5:
        lights=np.zeros((0,4),'f4') if lights is None else np.ascontiguousarray(lights,'f4')
        if grass:n=L.grass(C.byref(S),P(N1),P(N2),P(LM),LMN,P(im),P(lights),len(lights),fl(s0),fl(cs/S.f),fl(far))
    return im,n
def birds(S,im,b,dark=1.,col=(.004,.005,.008)):b=np.ascontiguousarray(b,'f4');c=np.array(col,'f4');L.birds(C.byref(S),P(N1),P(N2),P(im),P(b),len(b),fl(dark),P(c))
def sparks(S,im,p,size=.02,gain=1.):p=np.ascontiguousarray(p,'f4');L.sparks(C.byref(S),P(im),P(p),len(p),fl(size),fl(gain))
def ribbon(S,im,p):p=np.ascontiguousarray(p,'f4');L.ribbon(C.byref(S),P(im),P(p),len(p))
def thread(im,y,a,w,c,core=1.1,halo=9.,glow=.05):y,a,w,c=[np.ascontiguousarray(q,'f4') for q in(y,a,w,c)];L.thread(P(im),im.shape[1],im.shape[0],P(y),P(a),P(w),P(c),fl(core),fl(halo),fl(glow))
def glow(im,wide=1.):
    """light spilling over in the lens: four sizes of softness"""
    H,W=im.shape[:2];k=H/1080;a=cv2.resize(np.minimum(im,6.),(W//2,H//2),interpolation=cv2.INTER_AREA);out=0;q=a
    for s,w in((3*k,.34),(9*k,.28),(26*k,.22),(70*k*wide,.16)):
        d=1
        while s/2/d>5:d*=2
        z=cv2.resize(q,(max(8,W//2//d),max(8,H//2//d)),interpolation=cv2.INTER_AREA) if d>1 else q;z=cv2.GaussianBlur(z,(0,0),max(.5,s/2/d));out=out+cv2.resize(z,(W//2,H//2),interpolation=cv2.INTER_CUBIC)*w
    return cv2.resize(out,(W,H),interpolation=cv2.INTER_LINEAR)
def develop(im,seed=0,expo=1.,bloom=.12,vig=.35,grain=.022,lift=(0,0,0),sat=1.,fade=1.,wide=1.):
    H,W=im.shape[:2];b=np.ascontiguousarray(glow(im,wide));out=np.zeros((H,W,3),'u1');l=np.array(lift,'f4');L.develop(P(im),P(b),W,H,P(out),fl(expo),fl(bloom),fl(vig),fl(grain),int(seed),P(l),fl(sat),fl(fade),0,H);return out
