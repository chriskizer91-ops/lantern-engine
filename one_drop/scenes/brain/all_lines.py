"""every downloaded skeleton in one file, smoothed and thinned, so that thousands of cells can be sorted by where they are"""
from cells import *;from cells import _line;import glob
F=sorted(glob.glob(D+'/swc/*.npy'));o=[];r=[];p=[];b=[];n0=0
for f in F:
    k=int(os.path.basename(f)[:-4]);a=np.load(f);q=a[:,4].astype(np.int64);P,rr=_line(a[:,:3].astype(np.float64),np.where(a[:,3]<.3,np.minimum(a[:,3],.12),a[:,3]).astype(np.float64),q,4);o.append(P.astype(np.float32));r.append(rr.astype(np.float32));p.append(np.where(q>=0,q+n0,-1).astype(np.int32));b.append(np.full(len(P),k,np.int32));n0+=len(P)
np.savez(D+'/lines.npz',P=np.concatenate(o),r=np.concatenate(r),par=np.concatenate(p),b=np.concatenate(b));print(len(F),n0)
