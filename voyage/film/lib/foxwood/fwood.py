"""the light painter with hair: Wood of its own, places built from arrays"""
import sys,os;_h=os.path.dirname(os.path.abspath(__file__))
if _h not in sys.path:sys.path.insert(0,_h)
import numpy as np,math,ctypes as ct,cv2
from wood import *
from wood import D,p,f32,Mat,F
D.wood_far.argtypes=[ct.c_void_p,ct.c_float]
BASE=dict(kind=0,map=-1,nrm=-1,bump=-1,cut=0.,col=(1,1,1),em=(0,0,0),rough=.8,spec=.03,trans=0.,bk=0.,grp=-1,shade=1.)
class FW(Wood):
    def __init__(s,far=120.,unit=.05):Wood.__init__(s,unit);D.wood_far(s.w,F(far));s.Q=[];s.M=[];s.nt=0
    def tex(s,a,flip=0):
        """a picture (h,w,3 or 4, uint8, sRGB) -> its number"""
        if a.shape[2]==3:a=np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
        a=np.ascontiguousarray(a);D.wood_tex(s.w,a.shape[1],a.shape[0],p(a),flip);s.nt+=1;return s.nt-1
    def mat(s,**k):s.M.append({**BASE,**k});return len(s.M)-1
    def mesh(s,P,f,m,N=None,C=None,U=None):
        P=np.asarray(P,np.float32);f=np.asarray(f,np.uint32)
        if N is None:N=normals(P,f)
        C=np.ones_like(P) if C is None else np.broadcast_to(np.asarray(C,np.float32),P.shape);U=np.zeros((len(P),2),np.float32) if U is None else np.asarray(U,np.float32);s.Q.append((P,np.asarray(N,np.float32),C,U,f,np.full(len(f),m,np.uint16) if np.isscalar(m) else np.asarray(m,np.uint16)))
    def build(s,verbose=True):
        b=0;I=[]
        for q in s.Q:I.append(q[4]+np.uint32(b));b+=len(q[0])
        P,N,C,U=[f32(np.concatenate([q[j] for q in s.Q])) for j in range(4)];I=np.concatenate(I);fm=np.concatenate([q[5] for q in s.Q]);cut=A_([m['cut']>0 for m in s.M]);o=np.argsort(cut[fm],kind='stable');I=np.ascontiguousarray(I[o],np.uint32);fm=np.ascontiguousarray(fm[o],np.uint16);ns=int((~cut[fm]).sum());M=(Mat*len(s.M))()
        for m,z in zip(M,s.M):
            for a,v in z.items():
                if a in('col','em'):getattr(m,a)[:]=list(v)
                else:setattr(m,a,v)
        D.wood_mats(s.w,len(s.M),M);D.wood_scene(s.w,len(P),p(P),p(N),p(C),p(U),len(I),p(I),p(fm),ns);s.P=P;s.N=N;s.count=len(I);s.Q=[];s.commit()
        if verbose:print(f'{len(I):,} triangles',flush=True)
    def bake(s,rays=12,rounds=2):
        s.put();D.wood_bake(s.w,rays,rounds);E=np.zeros((len(s.P),9),np.float32);D.wood_getE(s.w,p(E));return E
    def strands(s,slot,cv,at=None):
        """cv (n,k,4), at (n,16); at None: same hairs as before, only moved"""
        cv=f32(cv);n,k=cv.shape[:2];D.wood_strands(s.w,slot,n,k,p(cv),p(f32(at)) if at is not None else None)
A_=np.array
def normals(P,f):
    a=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]).astype(np.float64);n=np.stack([sum(np.bincount(f[:,j],a[:,k],len(P)) for j in range(3)) for k in range(3)],1);return (n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-20)).astype(np.float32)
def grid(nu,nv,wrap=False):
    """faces of a sheet of nv rows and nu columns"""
    i=np.arange((nv-1)*nu).reshape(nv-1,nu)[:,:nu-1].ravel();return np.concatenate([np.stack([i,i+1,i+nu],1),np.stack([i+1,i+nu+1,i+nu],1)]).astype(np.uint32)
