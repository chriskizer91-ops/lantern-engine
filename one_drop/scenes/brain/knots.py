"""look through every skeleton for a real knot with five strong branches that leave, seen from some side, near 20 95 160 235 310 degrees"""
import sys,os,glob,numpy as np;from numba import njit;from multiprocessing import Pool
D='/home/user/lantern-engine/one_drop/data/brain';T=np.array([20,95,160,235,310.])
@njit(cache=True)
def prep(P,par):
    n=len(P);deg=np.zeros(n+1,np.int64);el=np.zeros(n)
    for i in range(n):
        if par[i]>=0:deg[i]+=1;deg[par[i]]+=1;el[i]=np.sqrt(((P[i]-P[par[i]])**2).sum())
    st=np.zeros(n+1,np.int64);st[1:]=np.cumsum(deg[:n]);nb=np.zeros(st[n],np.int64);k=st.copy()
    for i in range(n):
        j=par[i]
        if j>=0:nb[k[i]]=j;k[i]+=1;nb[k[j]]=i;k[j]+=1
    # topological order from the root(s)
    o=np.zeros(n,np.int64);m=0;q=np.zeros(n,np.bool_)
    for i in range(n):
        if par[i]<0:o[m]=i;m+=1;q[i]=True
    a=0
    while a<m:
        i=o[a];a+=1
        for u in range(st[i],st[i+1]):
            j=nb[u]
            if not q[j]:q[j]=True;o[m]=j;m+=1
    dn=np.zeros(n)
    for a in range(m-1,-1,-1):
        i=o[a]
        if par[i]>=0:dn[par[i]]+=dn[i]+el[i]
    return st,nb,el,dn,dn[o[0]]
@njit(cache=True)
def leave(P,rad,par,st,nb,el,dn,tot,c,R,minb):
    """branches that get out of a ball of radius R round node c: direction, thickness, length of cable beyond"""
    n=len(P);out=np.zeros((64,8));m=0;S=np.zeros(n,np.int64);F=np.zeros(n,np.int64);S[0]=c;F[0]=-1;k=1
    while k:
        k-=1;i=S[k];f=F[k];d=P[i]-P[c];r=np.sqrt((d**2).sum())
        if r>R:
            b=dn[i]+0. if par[i]==f else tot-dn[f]
            if b>minb and m<64:
                # thickest look along the last bit
                out[m,:3]=d/r;out[m,3]=rad[f];out[m,4]=b;out[m,5]=i;out[m,6]=f;m+=1
            continue
        for u in range(st[i],st[i+1]):
            j=nb[u]
            if j!=f:S[k]=j;F[k]=i;k+=1
    return out[:m]
def rots():
    n=700;i=np.arange(n)+.5;z=1-2*i/n;a=np.pi*(1+5**.5)*i;s=np.sqrt(1-z*z);Z=np.c_[s*np.cos(a),s*np.sin(a),z];h=np.where(np.abs(Z[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]);X=np.cross(h,Z);X/=np.linalg.norm(X,axis=1)[:,None];return X,np.cross(Z,X),Z
X,Y,Z=rots()
@njit(cache=True,fastmath=True)
def fit(u,w,X,Y,Z):
    """best view: returns score, view index, roll, which branch for every target"""
    nb=len(u);best=-9.;bv=0;br=0;bp=np.zeros(5,np.int64);p=np.zeros(5,np.int64);a=np.zeros(nb);fl=np.zeros(nb)
    for v in range(len(X)):
        for b in range(nb):
            a[b]=np.degrees(np.arctan2((Y[v]*u[b]).sum(),(X[v]*u[b]).sum()));z=(Z[v]*u[b]).sum();fl[b]=max(1-z*z,0)**.75*w[b]
        for ro in range(0,360,6):
            s=0.
            for t in range(5):
                m=0.;p[t]=-1
                for b in range(nb):
                    d=abs((a[b]+ro-T[t]+180)%360-180)
                    if d<30:
                        g=np.exp(-(d/17.)**2)*fl[b]
                        if g>m:m=g;p[t]=b
                s+=np.sqrt(m)
            if s>best:best=s;bv=v;br=ro;bp[:]=p
    return best,bv,br,bp
def one(f):
    b=int(os.path.basename(f)[:-4]);a=np.load(f);
    if len(a)<200:return []
    P=a[:,:3].astype(float);rad=a[:,3].astype(float);par=a[:,4].astype(np.int64);st,nb,el,dn,tot=prep(P,par);ch=np.zeros(len(P),int);big=dn>25;np.add.at(ch,par[(par>=0)&big],1);c=np.where(ch>=2)[0]
    if len(c)>40:c=c[np.argsort(-rad[c])[:40]]
    o=[];q=[]
    for k in c:
        L=leave(P,rad,par,st,nb,el,dn,tot,k,18.,45.)
        if len(L)<4:continue
        w=np.clip(L[:,3]/.9,0.05,1)**.7*np.clip(L[:,4]/300,0,1)**.3;q.append((np.sort(np.sqrt(w))[-5:].sum(),k,L,w))
    q.sort(key=lambda t:-t[0])
    for _,k,L,w in q[:4]:
        s=fit(L[:,:3].copy(),w,X,Y,Z);far=leave(P,rad,par,st,nb,el,dn,tot,k,40.,45.);o.append((s[0],b,k,s[1],s[2],rad[k],[round(float(L[j,3]),2) if j>=0 else 0 for j in s[3]],len(far),P[k].round(1).tolist()))
    o.sort(key=lambda t:-t[0]);return o[:2]
if __name__=='__main__':
    F=sorted(glob.glob(D+'/swc/*.npy'));one(F[0])
    with Pool(int(os.environ.get('HEAVY_CORES',3))) as p:A=sum(p.imap_unordered(one,F,chunksize=40),[])
    A.sort(key=lambda t:-t[0]);import pickle;pickle.dump(A,open(D+'/knots.pkl','wb'));import pandas as pd;t=pd.read_pickle(D+'/table.pkl').set_index('bodyId')
    for a in A[:60]:print(round(a[0],2),a[1],t.type.get(a[1]),t.superclass.get(a[1]),t.somaSide.get(a[1]),*a[2:])
