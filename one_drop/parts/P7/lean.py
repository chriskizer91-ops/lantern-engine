"""third and last step of the preparation: throws away the patches of skin that never face the lens or never stand in the picture between 207 and 220.3 s. nothing that can be seen changes. python3 lean.py"""
import os,zipfile,numpy as np,time,clock as K
from brain13 import FILE;from numpy.lib import format as F
t=time.time();z=np.load(FILE);P=z['P'];o=z['o'];N=z['N'];emi=z['emi'];n=len(P);keep=np.zeros(n,bool);R=z['R'].astype(np.float32);AIM=z['AIM'].astype(np.float32);f=float(z['f']);LL=[K.Lb(T) for T in(207.,212.,216.,218.5,220.35)];print(n/1e6,'million',np.round(LL,1))
for i in range(0,n,2000000):
    s=slice(i,i+2000000);p=P[s];q=p+o[s].astype(np.float32);m=N[s].astype(np.float32);inn=~m.any(1);k=np.zeros(len(p),bool)
    for L in LL:
        e=AIM-R[2]*np.float32(L)
        for a in(p,q):
            d=a-e;zz=d@R[2];ok=zz>3.;g=f/np.where(ok,zz,1);x=(d@R[0])*g;y=(d@R[1])*g;ok&=(np.abs(x)<960+260)&(np.abs(y)<402+260);c=-(m*d).sum(1)/(np.linalg.norm(m,axis=1)*np.linalg.norm(d,axis=1)+1e-9);k|=ok&(inn|(c>0.))
    keep[s]=k&(emi[s]>1e-5)
print('kept',keep.mean(),keep.sum()/1e6);names=[k for k in z.files];del P,o,N,emi
with zipfile.ZipFile(FILE+'.new','w',zipfile.ZIP_STORED) as c:
    for k in names:
        a=z[k];a=a[keep] if a.ndim and len(a)==n else a
        with c.open(k+'.npy','w',force_zip64=True) as w:F.write_array(w,np.ascontiguousarray(a) if a.ndim else a)
        del a
os.replace(FILE+'.new',FILE);import resource;print('done',round(time.time()-t),'s GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,os.path.getsize(FILE)/1e6,'MB')
