"""the deep-water studio, from python.  d=Deep(); m=d.mesh(mesh,mat); d.inst(m,xf); d.lights(...); img=d.shot(cam,...)"""
import ctypes as ct,numpy as np,math,cv2,time
from paths import BUILD
D=ct.CDLL(BUILD+'/deep.so');D.deep_new.restype=ct.c_void_p
p=lambda a:a.ctypes.data_as(ct.c_void_p);f32=lambda a:np.ascontiguousarray(a,np.float32)
BONE,BED,STONE,ICEM,BRASS,WOOD,PLAIN,HEART,EYE,FLOE=range(10)
def look(eye,to,fov=50,up=(0,0,1),lens=0.,focus=None,roll=0.,near=0.):
    eye=np.array(eye,float);to=np.array(to,float);z=to-eye;L=np.linalg.norm(z);z/=L;x=np.cross(z,up);x/=np.linalg.norm(x);y=np.cross(x,z);r=math.radians(roll);x,y=x*math.cos(r)+y*math.sin(r),y*math.cos(r)-x*math.sin(r);return f32([*eye,*x,*y,*z,math.tan(math.radians(fov)/2),lens,focus or L,near,0,0])
def wrap(mesh,O,Dn,off=.006):
    """lay threads on any shape: feel for its surface from O along Dn (m n 3 each).  gives places, directions, and where there was something to feel"""
    d=Deep();i=d.mesh(mesh,PLAIN);d.inst(i);d.commit();q=f32(np.concatenate([O,np.broadcast_to(Dn,O.shape)],-1)).reshape(-1,6);o=np.zeros((len(q),7),np.float32);D.deep_probe(d.w,len(q),p(q),p(o));o=o.reshape(*O.shape[:2],7).astype(float);return o[...,:3]+o[...,3:6]*off,o[...,3:6],o[...,6]>0
class Deep:
    SET=dict(sig=(.105,.060,.042),scat=.018,g=.45,up=(.05,.12,.16),amb=(.0008,.0022,.0032),zc=14.,zb=0.,time=0.,caus=1.,bounce=1.,sss=1.,bed=1.2,fog0=0.,clampv=6.,amb_dn=.25)
    def __init__(s):s.w=ct.c_void_p(D.deep_new());s.set_={**s.SET};s.L=np.zeros((0,12),np.float32)
    def set(s,**k):s.set_.update(k);q=s.set_;v=[*q['sig'],q['scat'],q['g'],*q['up'],*q['amb'],q['zc'],q['zb'],q['time'],q['caus'],q['bounce'],q['sss'],q['bed'],q['fog0'],q['clampv'],q['amb_dn']]+[0]*7;D.deep_set(s.w,p(f32(v)));return s
    def mesh(s,m,mat,seed=0.):v,f=f32(m.v),np.ascontiguousarray(m.f,np.uint32);return D.deep_mesh(s.w,len(v),p(v),len(f),p(f),mat,ct.c_float(seed))
    def bake(s,m,mat,seed=0.,R=np.eye(3),t=(0,0,0),tint=(1,1,1,0),world=True):
        """its colours and fine relief, worked out once; give the result to .baked"""
        s.set();i=s.mesh(m,mat,seed);o=np.zeros((len(m.v),12),np.float32);D.deep_bake(s.w,i,p(f32(np.c_[np.asarray(R,float),np.asarray(t,float)])),p(f32(tint)),int(world),p(o));D.deep_free(s.w,i);return o,(m.f if np.linalg.det(R)>0 else m.f[:,::-1])
    def baked(s,parts):
        """many baked things as one: the fastest way to look at something that stands still"""
        n=np.r_[0,np.cumsum([len(v) for v,_ in parts])];class_=type('M',(),{});m=class_();m.v=np.concatenate([v for v,_ in parts]);m.f=np.concatenate([f.astype(np.uint32)+np.uint32(k) for (v,f),k in zip(parts,n)]);i=s.mesh(m,PLAIN);return i
    def clear(s):D.deep_clear(s.w)
    BAKED=(1,1,1,-1)
    def inst(s,i,R=np.eye(3),t=(0,0,0),tint=(1,1,1,0)):return D.deep_inst(s.w,i,p(f32(np.c_[np.asarray(R,float),np.asarray(t,float)])),p(f32(tint)))
    def commit(s):D.deep_commit(s.w)
    def lights(s,L):s.L=f32(L).reshape(-1,12);D.deep_lights(s.w,len(s.L),p(s.L))
    def shot(s,cam,W,H,spp=16,bounces=1,threads=None,clean=2,seed=1,minpx=.75,raw=False,verbose=False,lit=None):
        """lit=(w,h): work the light out on a smaller picture; the threads are still painted at full size"""
        if lit:
            lc,la=s.shot(cam,*lit,spp,bounces,None,clean,seed,raw=True);soft=np.ascontiguousarray(np.maximum(cv2.resize(lc,(W,H),interpolation=cv2.INTER_CUBIC),0),np.float32);col=np.zeros((H,W,3),np.float32);aux=np.zeros((H,W,7),np.float32);lc,la=f32(lc),f32(la);D.deep_sharpen(s.w,p(cam),p(lc),p(la),lit[0],lit[1],p(soft),W,H,p(col),p(aux))
            if threads is not None and len(threads):T=f32(threads).reshape(-1,16);D.deep_threads(p(cam),W,H,len(T),p(T),p(f32(s.set_['sig'])),p(aux),p(col),ct.c_float(minpx))
            return (col,aux) if raw else col
        s.set();t=time.time();col=np.zeros((H,W,3),np.float32);aux=np.zeros((H,W,7),np.float32);D.deep_render(s.w,p(cam),W,H,0,H,spp,bounces,seed,p(col),p(aux));t1=time.time()
        if clean is not None:D.deep_clean(s.w,W,H,p(col),p(aux),clean)
        t2=time.time()
        if threads is not None and len(threads):T=f32(threads).reshape(-1,16);D.deep_threads(p(cam),W,H,len(T),p(T),p(f32(s.set_['sig'])),p(aux),p(col),ct.c_float(minpx))
        if verbose:print(f'light {t1-t:.1f}s  clean {t2-t1:.1f}s  threads {time.time()-t2:.1f}s')
        return (col,aux) if raw else col
def bloom(x,amt=.10,s0=.0025):
    """light spreads in the eye and in the lens"""
    H,W=x.shape[:2];q=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA);o=np.zeros_like(q);tot=0
    for k,w in((1,.42),(2.6,.27),(6.5,.18),(17,.13)):o+=w*cv2.GaussianBlur(q,(0,0),max(s0*k*W/4*2,.6));tot+=w
    return x*(1-amt)+cv2.resize(o/tot,(W,H),interpolation=cv2.INTER_LINEAR)*amt
def grade(x,ex=1.,bl=.12,sat=1.06,vig=.35,toe=.0,grain=.006,seed=0):
    x=bloom(np.maximum(x*ex,0),bl);H,W=x.shape[:2]
    if vig:yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r=((xx/W-.5)**2+((yy/H-.5)*H/W)**2)*4;x*=(1/(1+vig*r)**2)[...,None]
    # film curve: colours melt to white as they get very bright, blacks stay soft
    m=x.max(2,keepdims=True)+1e-9;l=(x*np.float32([.25,.62,.13])).sum(2,keepdims=True);k=np.clip((m-1.2)/14.,0,1)**.7*.72;x=x*(1-k)+l*1.12*k
    a,b,c,d,e=2.51,.03,2.43,.59,.14;y=x*.62;y=np.clip((y*(a*y+b))/(y*(c*y+d)+e),0,1);l=(y*np.float32([.25,.62,.13])).sum(2,keepdims=True);y=l+(y-l)*sat
    y=np.clip(y,0,1)**(1/2.2)
    if grain:y+=np.random.default_rng(seed).normal(size=(H,W,1)).astype(np.float32)*grain
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def save(f,im,q=94):cv2.imwrite(f,im[...,::-1],[1,q])
