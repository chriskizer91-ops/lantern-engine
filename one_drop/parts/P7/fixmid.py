"""middle lines of the seven surface cells, once more, on the smoothed skeleton and spread along the branch (brain13.prep does the same now; this only repairs data/parts/P7/brain.npz without painting everything again)"""
import sys,os,numpy as np,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../../scenes/brain']
from brain13 import FILE;from cells import line,swc;from scipy.spatial import cKDTree;import zipfile,io
t=time.time();z=np.load(FILE);P=z['P'];o=z['o'].astype(np.float32);k0=0;OUT=HERE+'/../../data/brain/set/'
for b in(10206,11134,11009,13842,35663,46077,24867):
    f=np.load(OUT+f'{b}.npz');n=f['r'].shape[0];m=int((np.random.default_rng(int(n)).random(n)<1/2).sum());i=slice(k0,k0+m);k0+=m;Q=P[i]+o[i];S=swc(b);X=line(b)[0].astype(np.float32);par=S[:,4].astype(int);N=len(X);j=cKDTree(X).query(Q,workers=2)[1];best=X[j].copy();bd=((Q-best)**2).sum(1);ch=np.full(N,-1);ch[par[par>=0]]=np.where(par>=0)[0];tg=(X[np.where(par>=0,par,ch)]-X)[j].copy()
    for q in(par[j],ch[j]):k=q>=0;a=X[j[k]];d=X[q[k]]-a;u_=np.clip(((Q[k]-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1);y=a+u_[:,None]*d;e=((Q[k]-y)**2).sum(1);u=e<bd[k];w=np.where(k)[0][u];best[w]=y[u];bd[w]=e[u];tg[w]=d[u]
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
