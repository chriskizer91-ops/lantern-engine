import sys,cv2,numpy as np;from draw12 import *;from grade12 import *
h,v,r=sys.argv[1].split(',');cam=camera(int(h),int(v),float(r),640);c=cube(cam,smax=1,img=2);np.save(f'{D}/q_{h}.npy',c.astype(np.float16));print('ok')
