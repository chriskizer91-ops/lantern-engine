"""second half of the preparation, after brain13.py prep: the middle lines of the seven surface cells, evened out so that no crack opens where branches meet. python3 fixmid.py [thin]   → changes data/parts/P7/brain.npz"""
import sys,os,numpy as np,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../../scenes/brain']
from brain13 import FILE;from cells import line,swc;from scipy.spatial import cKDTree;import zipfile,io
def even(Q,A,r,h=.5,sg=1.4):
    """where a thick branch meets another, neighbouring patches of skin belong to different middle lines and a crack opens while the branch swells. so in thick places the middle line is evened out over the neighbourhood"""
    from scipy.ndimage import gaussian_filter as G,map_coordinates as M;big=r>.6;lo=Q[big].min(0)-6;n=np.ceil((Q[big].max(0)+6-lo)/h).astype(int);i=np.floor((Q-lo)/h).astype(int);ok=((i>=0)&(i<n)).all(1)&(r>.45);k=np.ravel_multi_index(i[ok].T,n);w=G(np.bincount(k,minlength=n.prod()).reshape(n).astype(np.float32),sg/h);u=(Q[big]-lo)/h-.5;W=np.maximum(M(w,u.T,order=1),1e-6);B=np.stack([M(G(np.bincount(k,A[ok,c]-lo[c],n.prod()).reshape(n).astype(np.float32),sg/h),u.T,order=1)/W+lo[c] for c in range(3)],1);m=np.clip((r[big]-.6)/.8,0,1)[:,None];o=A.copy();o[big]=A[big]*(1-m)+B*m;return o.astype(np.float32)
TH=int((sys.argv+['2'])[1]) if len(sys.argv)>1 else 2          # the same share as in brain13.py prep
t=time.time();z=np.load(FILE);P=z['P'];o=z['o'].astype(np.float32);k0=0;OUT=HERE+'/../../data/brain/set/'
for b in(10206,11134,11009,13842,35663,46077,24867):
    f=np.load(OUT+f'{b}.npz');n=f['r'].shape[0];m=int((np.random.default_rng(int(n)).random(n)<1/TH).sum());i=slice(k0,k0+m);k0+=m;Q=P[i]+o[i];S=swc(b);X=line(b)[0].astype(np.float32);par=S[:,4].astype(int);N=len(X);j=cKDTree(X).query(Q,workers=2)[1];best=X[j].copy();bd=((Q-best)**2).sum(1);ch=np.full(N,-1);ch[par[par>=0]]=np.where(par>=0)[0];tg=(X[np.where(par>=0,par,ch)]-X)[j].copy()
    for q in(par[j],ch[j]):k=q>=0;a=X[j[k]];d=X[q[k]]-a;u_=np.clip(((Q[k]-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1);y=a+u_[:,None]*d;e=((Q[k]-y)**2).sum(1);u=e<bd[k];w=np.where(k)[0][u];best[w]=y[u];bd[w]=e[u];tg[w]=d[u]
    best=even(Q,best,f['r'][np.random.default_rng(int(n)).random(n)<1/TH])
    tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9;best+=tg*(np.random.default_rng(b).uniform(-.6,.6,len(Q))*np.minimum(np.sqrt(bd),3.))[:,None].astype(np.float32);P[i]=best;o[i]=Q-best;print(b,m,np.sqrt(bd).max().round(1),round(time.time()-t,1),flush=True)
g=z['grp'];assert (g[:k0]<3).all() and g[k0]==3
np.save(FILE+'.P.npy',P);np.save(FILE+'.o.npy',o.astype(np.float16))
with zipfile.ZipFile(FILE) as a,zipfile.ZipFile(FILE+'.new','w',zipfile.ZIP_STORED) as c:
    for i in a.infolist():
        if i.filename in('P.npy','o.npy'):c.write(FILE+'.'+i.filename,i.filename)
        else:
            with a.open(i) as r,c.open(i.filename,'w',force_zip64=True) as w:
                while True:
                    q=r.read(1<<24)
                    if not q:break
                    w.write(q)
os.replace(FILE+'.new',FILE);os.remove(FILE+'.P.npy');os.remove(FILE+'.o.npy');print('done',time.time()-t)
