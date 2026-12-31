import sys,cv2,numpy as np;from draw12 import *;from grade12 import *
o=[]
for a in sys.argv[2:]:
    h,v,r=a.split(',');cam=camera(int(h),int(v),float(r),640,nv=1500);c=cube(cam,smax=1,img=2);np.save(f'{D}/q_{h}_{v}.npy',c.astype(np.float16));g=gas(c,1,.6,far=.10,near=.11);g/=np.percentile(g[...,1],99);q=develop(g*1.0,None)[...,::-1].copy();cv2.putText(q,a,(8,18),0,.5,(0,255,120),1);o.append(q)
cv2.imwrite(f'{D}/ref/{sys.argv[1]}.png',np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]))
