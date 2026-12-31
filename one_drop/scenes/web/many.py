"""small tries of several knots side by side. python3 many.py h,v,roll h,v,roll …"""
import sys,cv2,numpy as np;from draw12 import *;from grade12 import *
o=[]
for a in sys.argv[1:]:
    h,v,r=a.split(',');cam=camera(int(h),int(v),float(r),960);c=cube(cam,smax=2);g=gas(c);s=grains(cam);print(a,np.percentile(g[...,1],[50,90,99,99.9]),np.percentile(s[...,1],[50,90,99,99.9]),flush=True);np.savez(f'{D}/try_{h}.npz',g=g.astype(np.float16),s=s.astype(np.float16));q=develop(g*.0016+s*.05,None);cv2.imwrite(f'{D}/ref/try_{h}.png',q[...,::-1])
