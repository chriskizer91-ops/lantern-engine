"""what is really inside a cell: the electron microscope pictures, cut out along the cell's own outline.
   → points every `s` µm inside the cell, each with how dense the matter is there (0…1): tiny power stations (mitochondria) and the thin rails (microtubules) that run along every branch"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop/scenes/brain')
from cells import *;import em,tensorstore as ts,time
from concurrent.futures import ThreadPoolExecutor
def inside(b,lo,hi,s=.064,rmin=.12,name=None,keep=None):
    """box lo…hi in µm. keeps cube corners aligned to the 64³ blocks of the files"""
    p=f"{D}/inside/{name or b}.npz";os.makedirs(D+'/inside',exist_ok=True)
    if os.path.exists(p):z=np.load(p);return {k:z[k] for k in z}
    E=em.vol(scale=2);G=em.vol('v0.9/segmentation',scale=2);u=.032*64;S=swc(b);n=S[(S[:,:3]>lo).all(1)&(S[:,:3]<hi).all(1)&(S[:,3]>rmin)]
    # blocks near the skeleton
    V,_=mesh(b);V=V[((V>lo)&(V<hi)).all(1)];d,j=cKDTree(n[:,:3]).query(V,distance_upper_bound=8,workers=2);V=V[np.isfinite(d)&(d>.7*rmin)];K=set(map(tuple,np.unique(np.floor(V/u).astype(int),axis=0)))
    for q in n:
        r=int(np.ceil(q[3]/u));c=np.floor(q[:3]/u).astype(int)
        for a in np.ndindex(*(2*r+1,)*3):
            k=c+np.array(a)-r
            if np.linalg.norm((k+.5)*u-q[:3])<q[3]+u:K.add(tuple(k))
    K=[k for k in sorted(K) if all(lo[a]-u<k[a]*u<hi[a] for a in range(3))];K=[k for k in K if keep is None or keep((np.array(k)+.5)*u)];print(b,'blocks',len(K),flush=True)
    def one(k):
        for t in range(4):
            try:
                a=[slice(64*c,64*c+64) for c in k];g=np.asarray(G[a[0],a[1],a[2],0].read().result())==b
                if not g.any():return None
                e=np.asarray(E[a[0],a[1],a[2],0].read().result()).astype(np.float32);r=lambda x:x.reshape(32,2,32,2,32,2).mean((1,3,5))
                w=r(g.astype(np.float32));m=r(e);i=np.argwhere(w>.4);return (np.array(k)*u+(i+.5)*.064).astype(np.float32),m[w>.4].astype(np.uint8),(w[w>.4]*255).astype(np.uint8)
            except Exception as x:err=x;time.sleep(1)
        print('missing',k,err);return None
    with ThreadPoolExecutor(16) as ex:R=[r for r in ex.map(one,K) if r] or [(np.zeros((0,3),np.float32),np.zeros(0,np.uint8),np.zeros(0,np.uint8))]
    o=dict(P=np.concatenate([r[0] for r in R]),e=np.concatenate([r[1] for r in R]),w=np.concatenate([r[2] for r in R]));np.savez(p,**o);return o
if __name__=='__main__':
    t=time.time();q=swc(10439)[19007,:3].astype(float);o=inside(10439,q-12,q+12,name='test');print(time.time()-t,len(o['P']),np.percentile(o['e'],[1,10,50,90,99]))
