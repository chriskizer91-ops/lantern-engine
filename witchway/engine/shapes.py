"""small tools for building things: leaves, petals, needles, tubes, turned shapes, boxes. Everything lands in a Heap"""
import numpy as np
unit=lambda v: v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def col4(c,n,ao=1.):
    c=np.asarray(c,np.float32); c=np.broadcast_to(c,(n,c.shape[-1])); return c.astype(np.float32) if c.shape[1]==4 else np.c_[c,np.full(n,ao)].astype(np.float32)
def frame(d,up=(0,1,0)):
    """a side and an up for every direction"""
    d=unit(np.asarray(d,float)); u=np.broadcast_to(np.asarray(up,float),d.shape); s=np.cross(d,u); bad=np.linalg.norm(s,axis=-1)<1e-4; s=np.where(bad[...,None],np.cross(d,np.broadcast_to([1.,.1,0],d.shape)),s); s=unit(s); return s,np.cross(s,d)
class Heap:
    def __init__(s): s.v=[]; s.n=0
    def add(s,P,N,F,mat,C=(1,1,1),U=None,ao=1.):
        n=len(P); s.v.append((np.asarray(P,np.float32),np.asarray(N,np.float32),np.zeros((n,2),np.float32) if U is None else np.asarray(U,np.float32),col4(C,n,ao),np.asarray(F,np.int64)+s.n,np.array([mat]*len(F),object))); s.n+=n; return s
    def out(s): return tuple(np.concatenate([a[i] for a in s.v]) for i in range(6))
    def put(s,o,X=None,tint=None):
        """another heap, moved by a 3x4 and tinted"""
        P,N,U,C,F,M=o if isinstance(o,tuple) else o.out()
        if X is not None: X=np.asarray(X,float); P=P@X[:,:3].T+X[:,3]; N=unit(N@np.linalg.inv(X[:,:3]))
        if tint is not None: C=C*np.r_[np.asarray(tint,float),1.].astype(np.float32)
        s.v.append((P.astype(np.float32),N.astype(np.float32),U,C.astype(np.float32),F+s.n,M)); s.n+=len(P); return s
def place(p,yaw=0.,scale=1.,tilt=(0,0)):
    c,s=np.cos(yaw),np.sin(yaw); R=np.array([[c,0,s],[0,1,0],[-s,0,c]]); a,b=tilt; Rx=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); Rz=np.array([[np.cos(b),-np.sin(b),0],[np.sin(b),np.cos(b),0],[0,0,1]]); return np.c_[(R@Rx@Rz)*np.asarray(scale,float),np.asarray(p,float)]
def leaves(h,mat,base,d,up,L,W,shape,curl=0.,fold=.25,color=(1,1,1),tipcol=None,wave=0.,seg=None,ao=1.):
    """many leaves or petals at once. shape: half widths along the length (0..1 of W). curl: how far it bends back, in radians. fold: a valley along the middle"""
    base=np.atleast_2d(np.asarray(base,float)); n=len(base); g=lambda a: np.broadcast_to(np.asarray(a,float),(n,)); d=unit(np.broadcast_to(np.asarray(d,float),(n,3))); s,u=frame(d,np.broadcast_to(np.asarray(up,float),(n,3))); L,W,curl,fold=g(L),g(W),g(curl),g(fold)
    w=np.asarray(shape,float); m=len(w); t=np.linspace(0,1,m); c=np.where(np.abs(curl)<1e-3,1e-3,curl)[:,None]*t[None]; k=np.where(np.abs(curl)<1e-3,1e-3,curl)[:,None]
    along=L[:,None]*np.sin(c)/k; lift=-L[:,None]*(1-np.cos(c))/k; mid=base[:,None]+d[:,None]*along[...,None]+u[:,None]*lift[...,None]; nn=u[:,None]*np.cos(c)[...,None]+d[:,None]*np.sin(c)[...,None]
    hw=W[:,None]*w[None]; wv=(np.sin(t*17)*wave)[None]*hw; up2=nn*(hw*fold[:,None]+wv)[...,None]; P=np.stack([mid-s[:,None]*hw[...,None]+up2,mid,mid+s[:,None]*hw[...,None]+nn*(hw*fold[:,None]-wv)[...,None]],2)
    sd=s[:,None]*fold[:,None,None]; N=np.stack([unit(nn+sd),nn,unit(nn-sd)],2); P=P.reshape(-1,3); N=N.reshape(-1,3)
    i=np.arange(m-1); q=np.concatenate([np.stack([a,a+1,a+3],-1) for a in(3*i,3*i+1)]+[np.stack([a+1,a+4,a+3],-1) for a in(3*i,3*i+1)]); F=(q[None]+(np.arange(n)*3*m)[:,None,None]).reshape(-1,3)
    c0=np.broadcast_to(np.asarray(color,float),(n,3)); c1=c0 if tipcol is None else np.broadcast_to(np.asarray(tipcol,float),(n,3)); C=(c0[:,None]*(1-t)[None,:,None]+c1[:,None]*t[None,:,None]); C=np.repeat(C[:,:,None],3,2); C[:,:,1]*=.86; aa=np.broadcast_to(np.asarray(ao,float),(n,)); C=np.concatenate([C,np.broadcast_to(aa[:,None,None,None],C.shape[:3]+(1,))],-1).reshape(-1,4); U=np.broadcast_to(np.stack(np.meshgrid([0,.5,1],t),-1)[None],(n,m,3,2)).reshape(-1,2)
    return h.add(P,N,F,mat,C,U)
def fans(h,mat,base,d,up,R,outline,color=(1,1,1),edge=None,cup=0.,ao=1.):
    """flat many-cornered things (ivy, faces of flowers). outline: k corners (side, along), base at 0,0"""
    base=np.atleast_2d(np.asarray(base,float)); n=len(base); d=np.broadcast_to(np.asarray(d,float),(n,3)); s,u=frame(d,np.broadcast_to(np.asarray(up,float),(n,3))); d=unit(d); R=np.broadcast_to(np.asarray(R,float),(n,)); o=np.asarray(outline,float); c=o.mean(0); k=len(o); q=np.r_[[c],o]; r=np.r_[0,np.linalg.norm(o-c,axis=1)]
    P=base[:,None]+(s[:,None]*q[None,:,:1]+d[:,None]*q[None,:,1:]+u[:,None]*(cup*r[None,:,None]))*R[:,None,None]; N=np.broadcast_to(u[:,None],P.shape); i=np.arange(k); f=np.stack([np.zeros(k,int),1+i,1+(i+1)%k],-1); F=(f[None]+(np.arange(n)*(k+1))[:,None,None]).reshape(-1,3)
    c0=np.broadcast_to(np.asarray(color,float),(n,3)); c1=c0*.8 if edge is None else np.broadcast_to(np.asarray(edge,float),(n,3)); C=np.repeat(c1[:,None],k+1,1).copy(); C[:,0]=c0; C=np.concatenate([C,np.broadcast_to(np.broadcast_to(np.asarray(ao,float),(n,))[:,None,None],(n,k+1,1))],-1); return h.add(P.reshape(-1,3),N.reshape(-1,3),F,mat,C.reshape(-1,4))
def needles(h,mat,base,d,L,W,color=(1,1,1),ao=1.):
    n=len(base); s,u=frame(d); a=np.random.default_rng(n).uniform(0,np.pi,n)[:,None]; s=s*np.cos(a)+u*np.sin(a); d=unit(d); W=np.broadcast_to(np.asarray(W,float),(n,))[:,None]; L=np.broadcast_to(np.asarray(L,float),(n,))[:,None]; P=np.stack([base-s*W,base+s*W,base+d*L],1).reshape(-1,3); N=np.repeat(unit(np.cross(s,d)+d*.3),3,0); C=np.repeat(col4(color,n) if np.asarray(color).ndim==1 else np.c_[color,np.broadcast_to(ao,(n,))],3,0); C=C.copy(); C[:,3]=np.repeat(np.broadcast_to(np.asarray(ao,float),(n,)),3); return h.add(P,N,np.arange(3*n).reshape(-1,3),mat,C)
def tube(h,mat,path,r,k=8,color=(1,1,1),cap=False,vscale=1.):
    path=np.asarray(path,float); m=len(path); r=np.broadcast_to(np.asarray(r,float),(m,)); t=unit(np.gradient(path,axis=0)); s=np.zeros((m,3)); s[0]=frame(t[:1])[0][0]
    for i in range(1,m): v=s[i-1]-t[i]*(s[i-1]@t[i]); s[i]=v/(np.linalg.norm(v)+1e-12)
    u=np.cross(s,t); a=np.arange(k+1)*2*np.pi/k; N=s[:,None]*np.cos(a)[None,:,None]+u[:,None]*np.sin(a)[None,:,None]; P=path[:,None]+N*r[:,None,None]; ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; U=np.stack(np.broadcast_arrays((a/(2*np.pi))[None],ln[:,None]*vscale),-1)
    i,j=np.meshgrid(np.arange(m-1),np.arange(k),indexing='ij'); q=(i*(k+1)+j).ravel(); F=np.r_[np.c_[q,q+1,q+k+1],np.c_[q+1,q+k+2,q+k+1]]; h.add(P.reshape(-1,3),N.reshape(-1,3),F,mat,color,U.reshape(-1,2))
    if cap:
        for e,sg in((0,-1),(m-1,1)): h.add(np.r_[path[e:e+1],P[e]],np.repeat(t[e:e+1]*sg,k+2,0),np.c_[np.zeros(k,int),1+np.arange(k),2+np.arange(k)],mat,color)
    return h
def lathe(h,mat,prof,k=24,color=(1,1,1),flat=False,c=(0,0,0),phase=0.):
    """turned on a wheel. prof: (radius, height) from bottom to top. flat: with corners, like an eight-sided post"""
    pr=np.asarray(prof,float); m=len(pr); a=phase+np.arange(k+1)*2*np.pi/k
    if not flat:
        d=np.gradient(pr,axis=0); nr=np.c_[d[:,1],-d[:,0]]; nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9; P=np.stack([pr[:,None,0]*np.cos(a),np.broadcast_to(pr[:,None,1],(m,k+1)),pr[:,None,0]*np.sin(a)],-1); N=np.stack([nr[:,None,0]*np.cos(a),np.broadcast_to(nr[:,None,1],(m,k+1)),nr[:,None,0]*np.sin(a)],-1); i,j=np.meshgrid(np.arange(m-1),np.arange(k),indexing='ij'); q=(i*(k+1)+j).ravel(); return h.add(P.reshape(-1,3)+c,N.reshape(-1,3),np.r_[np.c_[q,q+k+1,q+1],np.c_[q+1,q+k+1,q+k+2]],mat,color)
    V=np.stack([pr[:,None,0]*np.cos(a),np.broadcast_to(pr[:,None,1],(m,k+1)),pr[:,None,0]*np.sin(a)],-1)+c; Q=np.stack([V[:-1,:-1],V[1:,:-1],V[1:,1:],V[:-1,1:]],2).reshape(-1,4,3); return quads(h,mat,Q,color)
def quads(h,mat,Q,color=(1,1,1),U=None):
    Q=np.asarray(Q,float); n=len(Q); N=unit(np.cross(Q[:,1]-Q[:,0]+Q[:,2]-Q[:,3],Q[:,3]-Q[:,0]+Q[:,2]-Q[:,1])); i=np.arange(n)*4; c=np.asarray(color,float); c=np.repeat(c,4,0) if c.ndim==2 else c
    return h.add(Q.reshape(-1,3),np.repeat(N,4,0),np.r_[np.c_[i,i+1,i+2],np.c_[i,i+2,i+3]],mat,c,U)
def box(h,mat,c,s,X=None,color=(1,1,1),bevel=0.):
    """a box: middle, half sizes, with its edges taken off so they catch the light"""
    s=np.asarray(s,float); b=min(bevel,min(s)*.9); Q=[]
    for ax in range(3):
        o,p_=[(1,2),(2,0),(0,1)][ax]
        for sg in(-1,1):
            q=np.zeros((4,3)); q[:,ax]=sg*s[ax]; q[:,o]=np.array([-1,1,1,-1])*(s[o]-b); q[:,p_]=np.array([-1,-1,1,1])*(s[p_]-b); Q.append(q if sg>0 else q[::-1])
        if b>0:
            for a in(-1,1):
                for e in(-1,1): q=np.zeros((4,3)); q[:,ax]=np.array([-1,1,1,-1])*(s[ax]-b); q[:,o]=a*np.array([s[o]]*2+[s[o]-b]*2); q[:,p_]=e*np.array([s[p_]-b]*2+[s[p_]]*2); Q.append(q if a*e>0 else q[::-1])
    Q=np.array(Q)
    if b>0:
        T=np.array([[[x*s[0],y*(s[1]-b),z*(s[2]-b)],[x*(s[0]-b),y*s[1],z*(s[2]-b)],[x*(s[0]-b),y*(s[1]-b),z*s[2]],[x*(s[0]-b),y*(s[1]-b),z*s[2]]] for x in(-1,1) for y in(-1,1) for z in(-1,1)]); Q=np.r_[Q,T]
    Q=Q+np.asarray(c,float); N=unit(np.cross(Q[:,1]-Q[:,0]+Q[:,2]-Q[:,3],Q[:,3]-Q[:,0]+Q[:,2]-Q[:,1])); fl=(N*(Q.mean(1)-np.asarray(c,float))).sum(1)<0; Q[fl]=Q[fl][:,::-1]
    U=np.stack([Q[...,0]+Q[...,2],Q[...,1]],-1).reshape(-1,2)
    if X is not None: X=np.asarray(X,float); Q=Q@X[:,:3].T+X[:,3]
    return quads(h,mat,Q,color,U)
