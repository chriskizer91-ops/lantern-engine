"""Clay: shapes made of soft volumes, and their skins.
A Field is a block of numbers, each the distance to the surface (minus inside). Volumes are pressed together with smooth
joins, carved, roughened; skin() lays a net of small quads over the place where the distance is nought."""
import numpy as np
A=lambda *v:np.array(v,np.float32)
nrm=lambda v:np.asarray(v,np.float32)/max(np.linalg.norm(v),1e-9)
smin=lambda a,b,k:np.minimum(a,b) if k<=0 else (lambda h:np.minimum(a,b)-h*h*k*.25)(np.maximum(k-np.abs(a-b),0)/k)
smax=lambda a,b,k:-smin(-a,-b,k)
# ---- volumes: (distance function of points (...,3), its box) ----
def cap(a,b,ra,rb=None):                       # a limb: thick ra at a, rb at b
    a,b=A(*a),A(*b);rb=ra if rb is None else rb;ba=b-a;l=float(ba@ba)+1e-12;r=max(ra,rb)
    def f(p):
        q=p-a;h=np.clip(q@ba/l,0,1);return np.sqrt(((q-h[...,None]*ba)**2).sum(-1))-(ra+(rb-ra)*h)
    return f,np.minimum(a,b)-r,np.maximum(a,b)+r
def ell(c,r,R=None):                           # an egg: three radii, turned by R (rows are its own axes)
    c,r=A(*c),A(*r);m=float(r.max())
    def f(p):
        q=p-c
        if R is not None:q=q@np.asarray(R,np.float32).T
        k0=np.sqrt(((q/r)**2).sum(-1));k1=np.sqrt(((q/(r*r))**2).sum(-1));return np.where(k0<1e-4,-r.min(),k0*(k0-1)/np.maximum(k1,1e-6))
    return f,c-m,c+m
def box(c,h,R=None,rd=.005):
    c,h=A(*c),A(*h);m=float(np.linalg.norm(h))+rd
    def f(p):
        q=p-c
        if R is not None:q=q@np.asarray(R,np.float32).T
        q=np.abs(q)-(h-rd);return np.sqrt((np.maximum(q,0)**2).sum(-1))+np.minimum(q.max(-1),0)-rd
    return f,c-m,c+m
def chain(P,R,**k):return [cap(P[i],P[i+1],R[i],R[i+1]) for i in range(len(P)-1)]
class Field:
    def __init__(s,lo,hi,h):
        s.lo=A(*lo);s.h=h;s.n=np.ceil((A(*hi)-s.lo)/h).astype(int)+1;s.F=np.full(s.n,.12,np.float32)
    def pts(s,a=None,b=None):
        a=[0,0,0] if a is None else a;b=s.n if b is None else b
        g=np.meshgrid(*[np.arange(a[i],b[i],dtype=np.float32)*s.h+s.lo[i] for i in range(3)],indexing='ij');return np.stack(g,-1)
    def _blk(s,lo,hi,m):
        a=np.clip(np.floor((lo-m-s.lo)/s.h).astype(int),0,s.n);b=np.clip(np.ceil((hi+m-s.lo)/s.h).astype(int)+1,0,s.n);return a,b
    def add(s,v,k=.01,carve=False,far=.05):
        for f,lo,hi in (v if isinstance(v,list) else [v]):
            a,b=s._blk(lo,hi,max(k,far))
            if (b<=a).any():continue
            S=tuple(slice(a[i],b[i]) for i in range(3));d=f(s.pts(a,b)).astype(np.float32);s.F[S]=smax(s.F[S],-d,k) if carve else smin(s.F[S],d,k)
        return s
    def at(s,p,F=None):                         # the distance at any points (n,3)
        F=s.F if F is None else F;q=np.clip((np.asarray(p,np.float32)-s.lo)/s.h,0,s.n-1.001);i=q.astype(np.int32);f=q-i;x,y,z=i.T;u,v,w=f.T
        return ((F[x,y,z]*(1-u)+F[x+1,y,z]*u)*(1-v)+(F[x,y+1,z]*(1-u)+F[x+1,y+1,z]*u)*v)*(1-w)+((F[x,y,z+1]*(1-u)+F[x+1,y,z+1]*u)*(1-v)+(F[x,y+1,z+1]*(1-u)+F[x+1,y+1,z+1]*u)*v)*w
    def grad(s,p,e=None):
        e=e or s.h*.75;g=np.stack([s.at(p+e*A(*(np.eye(3)[i])))-s.at(p-e*A(*(np.eye(3)[i]))) for i in range(3)],-1);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
    def skin(s,pull=3):
        """a net: one point in every cell the surface passes through, a quad across every grid line it crosses. -> points, normals, quads"""
        F=s.F;I=F<0;n=s.n;c=np.zeros(n-1,np.int8)
        for dx in (0,1):
            for dy in (0,1):
                for dz in (0,1):c+=I[dx:n[0]-1+dx,dy:n[1]-1+dy,dz:n[2]-1+dz]
        cell=np.argwhere((c>0)&(c<8));ix=np.full(n-1,-1,np.int32);ix[tuple(cell.T)]=np.arange(len(cell));S=np.zeros((len(cell),3),np.float32);W=np.zeros(len(cell),np.float32)
        for ax in range(3):
            o=[k for k in range(3) if k!=ax]
            for u in (0,1):
                for v in (0,1):
                    a=cell.copy();a[:,o[0]]+=u;a[:,o[1]]+=v;b=a.copy();b[:,ax]+=1;fa,fb=F[tuple(a.T)],F[tuple(b.T)];m=(fa<0)!=(fb<0);t=np.where(m,fa/np.where(m,fa-fb,1),0)
                    q=a.astype(np.float32);q[:,ax]+=t;S+=q*m[:,None];W+=m
        P=S/W[:,None]*s.h+s.lo;Q=[]
        for ax in range(3):
            o=[k for k in range(3) if k!=ax];sl=[slice(1,-1)]*3;sl[ax]=slice(0,-1);A0=I[tuple(sl)];sl2=list(sl);sl2[ax]=slice(1,None);B0=I[tuple(sl2)] if True else None
            m=min(A0.shape[ax],B0.shape[ax]);cut=[slice(None)]*3;cut[ax]=slice(0,m);A0,B0=A0[tuple(cut)],B0[tuple(cut)]
            for way in (0,1):
                e=np.argwhere((A0&~B0) if way==0 else (~A0&B0))
                if not len(e):continue
                for k in o:e[:,k]+=1
                def c4(du,dv):
                    g=e.copy();g[:,o[0]]-=du;g[:,o[1]]-=dv;return ix[tuple(g.T)]
                q=np.stack([c4(1,1),c4(0,1),c4(0,0),c4(1,0)],1);flip=(way==1)!=(ax==1);Q.append(q[:,::-1] if flip else q)
        Q=np.concatenate(Q);Q=Q[(Q>=0).all(1)]
        for _ in range(pull):P=P-s.grad(P)*np.clip(s.at(P),-s.h*.5,s.h*.5)[:,None]
        return P,s.grad(P),Q
    def shade(s,P,N,reach=(.02,.05,.1,.18),seed=1):   # how open each point is to the sky all round it: 0 in a crack, 1 free
        r=np.random.default_rng(seed);D=r.normal(size=(28,3)).astype(np.float32);D/=np.linalg.norm(D,axis=1,keepdims=True);o=np.zeros(len(P));w=0
        for d in D:
            q=np.where((N@d)[:,None]<0,-d,d);k=np.abs(N@d);v=np.ones(len(P))
            for t in reach:v=np.minimum(v,np.clip(s.at(P+N*s.h*.5+q*t)/(t*.55)+.25,0,1))
            o+=v*k;w=w+k
        return o/w
def keep(P,N,Q,m,*more):                       # only the quads whose four corners are wanted
    Q=Q[m[Q].all(1)];u=np.unique(Q);ix=np.full(len(P),-1);ix[u]=np.arange(len(u));return (P[u],N[u],ix[Q],*[x[u] for x in more])
def tris(Q,P):                                 # quads to triangles along the shorter diagonal
    a,b,c,d=Q.T;s=np.linalg.norm(P[a]-P[c],axis=1)<np.linalg.norm(P[b]-P[d],axis=1);return np.where(s[:,None,None],np.stack([np.stack([a,b,c],1),np.stack([a,c,d],1)],1),np.stack([np.stack([a,b,d],1),np.stack([b,c,d],1)],1)).reshape(-1,3)
def normals(P,T):
    n=np.zeros_like(P);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for k in range(3):np.add.at(n,T[:,k],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
# ---- noise in space ----
_L={}
def noise(p,seed=0):                            # -1..1
    if seed not in _L:_L[seed]=np.random.default_rng(seed+77).uniform(-1,1,(32,32,32)).astype(np.float32)
    L=_L[seed];i=np.floor(p).astype(np.int32);f=(p-i).astype(np.float32);f=f*f*f*(f*(f*6-15)+10);x,y,z=[i[...,k]&31 for k in range(3)];X,Y,Z=(x+1)&31,(y+1)&31,(z+1)&31;u,v,w=[f[...,k] for k in range(3)]
    return ((L[x,y,z]*(1-u)+L[X,y,z]*u)*(1-v)+(L[x,Y,z]*(1-u)+L[X,Y,z]*u)*v)*(1-w)+((L[x,y,Z]*(1-u)+L[X,y,Z]*u)*(1-v)+(L[x,Y,Z]*(1-u)+L[X,Y,Z]*u)*v)*w
def fbm(p,o=4,seed=0,g=.5):
    a,s=1.,0;t=0
    for i in range(o):s=s+a*noise(p*2.03**i+i*5.3,seed+i);t+=a;a*=g
    return s/t
