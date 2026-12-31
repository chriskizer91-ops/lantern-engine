"""P2: neighbouring frames compared after following the movement, to find pops.   python3 pops.py w n0 n1"""
import sys,numpy as np,cv2,wood
w=int(sys.argv[1]);p=None
for n in range(int(sys.argv[2]),int(sys.argv[3])+1):
    i=cv2.cvtColor(wood.picture(n/24,w,test=True)[...,::-1],cv2.COLOR_BGR2GRAY)
    if p is not None:
        f=cv2.calcOpticalFlowFarneback(p,i,None,.5,3,21,3,5,1.1,0);h=i.shape[0];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));q=cv2.remap(i,X+f[...,0],Y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);d=np.abs(q.astype(float)-p);print(n,round(n/24,2),'left over',round(d.mean(),2),'worst 1%',round(np.percentile(d,99),1),'light',round(i.mean()-p.mean(),2),'flow',round(float(np.median(np.hypot(f[...,0],f[...,1]))),2),flush=True)
    p=i
