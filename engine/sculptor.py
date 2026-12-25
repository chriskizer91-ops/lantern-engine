"""clay: describe a thing with soft tubes, plates and lumps, and get a weathered, detailed mesh back.
   c=Clay(); c.tube([(x,y,z),...],a=[...],b=[...]); c.lump((x,y,z),(rx,ry,rz)); c.cut...; mesh=c.mesh(h=.008)"""
import ctypes as ct,numpy as np,math
from paths import BUILD
S=ct.CDLL(BUILD+'/sculpt.so');S.sculpt.restype=ct.c_void_p;S.sculpt_get.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_void_p]
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def spline(P,n,closed=False):
    """a smooth curve through the points (centripetal, so it never overshoots)"""
    P=np.asarray(P,float)
    if len(P)==2:t=np.linspace(0,1,n)[:,None];return P[0]*(1-t)+P[1]*t
    from scipy.interpolate import PchipInterpolator,CubicSpline
    k=np.r_[0,np.cumsum(np.maximum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1),1e-6)**.5)];k/=k[-1];q=np.linspace(0,1,n);xyz=CubicSpline(k,P[:,:3])(q)
    return np.c_[xyz,PchipInterpolator(k,P[:,3:])(q)] if P.shape[1]>3 else xyz
class Mesh:
    """v: n x 12 = place, direction, own shade, hollowness, along, across, across, end.   f: triangles"""
    def __init__(s,v,f):s.v=v;s.f=f
    def moved(s,R,t=(0,0,0)):v=s.v.copy();v[:,:3]=v[:,:3]@np.asarray(R).T+t;v[:,3:6]=unit(v[:,3:6]@np.linalg.inv(R));f=s.f if np.linalg.det(R)>0 else s.f[:,::-1];return Mesh(v.astype(np.float32),f.copy())
class Clay:
    WEAR=dict(lump=.010,lumpf=2.6,stri=.0022,strif=42.,stril=2.2,pit=.0065,pitf=26.,chip=.004,chipf=7.,crack=.006,crackf=9.)
    def __init__(s,sym=0.,seed=1.,**w):s.P=[];s.F=[];s.St=[];s.sym=sym;s.seed=seed;s.w={**s.WEAR,**w}
    def _add(s,t,op,st,k,skin,ends):s.P.append((t,op,len(s.St),len(st)));s.F.append((k,skin,ends,0.));s.St+=list(st);return s
    def tube(s,P,a,b=None,n=2.,up=(0,0,1),twist=0.,k=.05,op=0,skin=1.,ends=1.,m=None,cap=False):
        """P points; a half width (across), b half height (along `up`); lists are spread along the points; twist in degrees, number or list"""
        P=np.asarray(P,float);q=len(P);ex=lambda v:np.interp(np.linspace(0,1,q),np.linspace(0,1,len(v)),v) if np.ndim(v) and len(v)!=q else np.full(q,v,float) if not np.ndim(v) else np.asarray(v,float)
        a=ex(a);b=a if b is None else ex(b);m=m or max(min(int(4*q),64),14);C=spline(np.c_[P,a,b,ex(n),ex(twist)],m);X=C[:,:3];t=unit(np.gradient(X,axis=0));up=np.asarray(up,float);v=np.broadcast_to(up,t.shape) if up.ndim==1 else spline(up,m);v=unit(v-(v*t).sum(1,keepdims=True)*t);u=np.cross(v,t);tw=np.radians(C[:,6])[:,None];u,v=u*np.cos(tw)+v*np.sin(tw),v*np.cos(tw)-u*np.sin(tw);sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]
        if cap:   # round its ends
            z=np.minimum(sl,sl[-1]-sl);r=np.minimum(z/(cap+1e-9),1);r=np.sqrt(np.maximum(1-(1-r)**2,.02));C[:,3]*=r;C[:,4]*=r
        return s._add(0,op,np.c_[X,t,u,v,C[:,3],C[:,4],C[:,5],sl],k,skin,ends)
    def lump(s,c,r,k=.05,op=0,rot=None,skin=1.,ends=1.):
        """an ellipsoid: r=(across, height, along) in the axes given by rot (rows u,v,t)"""
        R=np.eye(3)[[1,2,0]] if rot is None else unit(rot);return s._add(1,op,[np.r_[c,R[2],R[0],R[1],r[0],r[1],r[2],0.]],k,skin,ends)
    def cut(s,*a,**k):return s.tube(*a,op=1,**k)
    def scoop(s,*a,**k):return s.lump(*a,op=1,**k)
    def mesh(s,h=.01,pad=.05,verbose=None):
        w=np.array([s.w[k] for k in('lump','lumpf','stri','strif','stril','pit','pitf','chip','chipf')]+[s.sym,s.w['crack'],s.w['crackf'],s.seed,0,0,0],np.float32);st=np.array(s.St,np.float32);pi=np.array(s.P,np.int32);pf=np.array(s.F,np.float32)
        add=np.concatenate([np.arange(i0,i0+n) for t,op,i0,n in s.P if op==0]);r=np.maximum(st[add,12],st[add,13]);r=np.where(np.isin(add,[p[2] for p in s.P if p[0]==1]),np.maximum(r,st[add,14]),r)[:,None];lo=(st[add,:3]-r).min(0)-pad;hi=(st[add,:3]+r).max(0)+pad
        if s.sym>0:m=max(abs(lo[1]),hi[1]);lo[1],hi[1]=-m,m
        lo,hi=lo.astype(np.float32),hi.astype(np.float32);o=np.zeros(2,np.int32);p=lambda x:x.ctypes.data_as(ct.c_void_p);H=S.sculpt(len(pi),p(pi),p(pf),len(st),p(st),p(w),p(lo),p(hi),ct.c_float(h),p(o));v=np.zeros((o[0],12),np.float32);f=np.zeros((o[1],3),np.uint32);S.sculpt_get(H,p(v),p(f))
        if verbose:print(f'{verbose}: {len(f):,} triangles')
        return Mesh(v,f)
