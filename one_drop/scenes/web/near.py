import cv2,numpy as np;from look12 import *
o=np.load(f'{D}/full12_cube.npy',mmap_mode='r');zm=.5*(ZED[1:]+ZED[:-1]);out=[]
for l in(0,1,2,4):
    a=o[l,3].astype(np.float32)+2.2*o[l,4]+3*o[l,5].astype(np.float32)+3*o[l,6].astype(np.float32);a=cv2.GaussianBlur(a,(0,0),2+(1-zm[l])*10);a/=np.percentile(a,99.5);print(zm[l]);out.append(develop(a[...,None]*V2[None,None]*1.5 if 0 else a[...,None]*np.array([.34,.16,.85],np.float32)*1.2,None)[::2,::2,::-1])
cv2.imwrite(D+'/ref/q.png',np.vstack([np.hstack(out[:2]),np.hstack(out[2:])]))
