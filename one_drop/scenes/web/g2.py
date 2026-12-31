import sys,cv2,numpy as np;from draw12 import *;import grade12 as G;from grade12 import *
a='196304,182,220';h,v,r=a.split(',');c=np.load(f'{D}/q_{h}.npy').astype(np.float32);cam=camera(int(h),int(v),float(r),640,wide=550.);o=[]
g=gas(c,1,.6,far=.07,near=.08);g/=np.percentile(g[...,1],99.5);s=grains(cam,far=.09,near=.10);s/=np.percentile(s[...,1],99.5)
for kg,ks,p in((.6,.0,1),(1.,.0,1.5),(.35,.6,1),(.35,.8,1.4)):
    q=g*np.maximum(g.mean(-1,keepdims=True),1e-6)**(p-1)*kg+s*ks;o.append(develop(q,None)[...,::-1])
cv2.imwrite(f'{D}/ref/q.png',np.vstack([np.hstack(o[i:i+2]) for i in(0,2)]))
