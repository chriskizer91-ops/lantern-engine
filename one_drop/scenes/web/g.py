import sys,cv2,numpy as np;from draw12 import *;from grade12 import *
h,v,r=sys.argv[1].split(',');c=np.load(f'{D}/q_{h}.npy').astype(np.float32);cam=camera(int(h),int(v),float(r),c.shape[-1]);o=[]
for al,far,near in((.6,.15,.17),(.6,.08,.09),(.9,.08,.09),(.3,.08,.09)):
    g=gas(c,1,al,far=far,near=near);g/=np.percentile(g[...,1],99);print(np.percentile(g[...,1],[1,50,90,99.9]));o.append(develop(g*1.2,None)[...,::-1])
s=grains(cam,far=.12,near=.13);s/=np.percentile(s[...,1],99);o.append(develop(s*.8,None)[...,::-1]);o.append(develop(s*.4+g*.5,None)[...,::-1])
cv2.imwrite(f'{D}/ref/q.png',np.vstack([np.hstack(o[i:i+2]) for i in(0,2,4)]))
