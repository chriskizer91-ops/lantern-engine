"""for the crowd: which patches lie on a long branch and which on a short twig → set/crowd_trunk.npy (0…255)"""
from prep import *;from knots import prep as tree
@njit(cache=True)
def wide(x,par,it):
    """even out a number along the branches"""
    n=len(x);d=np.zeros(n)
    for i in range(n):
        if par[i]>=0:d[i]+=1;d[par[i]]+=1
    x=x.copy()
    for k in range(it):
        S=np.zeros(n)
        for i in range(n):
            if par[i]>=0:S[i]+=x[par[i]];S[par[i]]+=x[i]
        for i in range(n):
            if d[i]>0:x[i]=.5*x[i]+.5*S[i]/d[i]
    return x
z=np.load(OUTD+'/crowd.npz');P=z['P'];cell=z['cell'];ids=z['ids'];o=np.zeros(len(P),np.uint8);bt=o.copy();RR=np.load(D+'/lines_r.npy',mmap_mode='r');order=np.argsort(cell,kind='stable');st=np.searchsorted(cell[order],np.arange(len(ids)+1));Q=np.load(D+'/lines_b.npy',mmap_mode='r');A=np.load(D+'/lines_P.npy',mmap_mode='r');R=np.load(D+'/lines_par.npy',mmap_mode='r')
lo=np.searchsorted(Q,ids) if (np.diff(Q[::1000].astype(np.int64))>=0).all() else None;B=np.asarray(Q)
chg=np.flatnonzero(np.diff(B))+1;s0=np.r_[0,chg];e0=np.r_[chg,len(B)];pos={int(B[a]):(a,b) for a,b in zip(s0,e0)}
for i,b in enumerate(ids):
    k=order[st[i]:st[i+1]]
    if not len(k):continue
    a,e=pos[int(b)];p=np.asarray(A[a:e]).astype(float);r=np.asarray(R[a:e]).astype(np.int64);r=np.where(r>=0,r-a,-1);_,_,_,dn,_=tree(p,r);_,j=cKDTree(p).query(P[k]);w=np.clip((dn[j]-4)/26,0,1);o[k]=255*w*w*(3-2*w);q=np.log(np.asarray(RR[a:e]).astype(float));sm=wide(q,r,60);near_=wide(q,r,3);g=np.clip((near_-sm-.38)/.3,0,1)*np.clip((np.exp(near_)-.18)/.1,0,1)*np.clip((1.3-np.exp(near_))/.4,0,1);bt[k]=255*g[j]
np.save(OUTD+'/crowd_trunk.npy',o);np.save(OUTD+'/crowd_bouton.npy',bt);say('boutons',(bt>128).mean());say('trunk',(o>128).mean())
