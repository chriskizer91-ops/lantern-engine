"""python3 steady.py DIR     do neighbouring pictures flow, or does something jump?  Needs pictures drawn one after another (--every 1). Prints the change from each to the next; a jump stands out as a big number."""
import sys,glob,numpy as np
from PIL import Image
g=sorted(glob.glob(sys.argv[1]+'/*.jpg'));p=None;D=[]
for f in g:
    a=np.asarray(Image.open(f).convert('L').resize((480,204),Image.BOX),np.float32);k=int(f[-9:-4])
    if p is not None and k==p[0]+1:d=np.abs(a-p[1]);t=d[:200,:480].reshape(25,8,60,8).mean((1,3));D.append((k,d.mean(),t.max()))
    p=(k,a)
if D:
    M=np.array([d[1] for d in D]);X=np.array([d[2] for d in D]);print('mean change %.2f, middle %.2f, most %.2f'%(M.mean(),np.median(M),M.max()));L=np.pad(X,1,'edge');bad=[(D[i][0],round(D[i][1],1),round(D[i][2])) for i in range(len(D)) if X[i]>2.2*min(L[i],L[i+2])+4 or M[i]>1.8*np.median(M)+1];print('look at these:',bad or 'nothing jumps')
