"""the small map (3600 x 1800) for the far-away Earth: the big one averaged three by three (in light, not in code values)"""
import numpy as np;D='/home/user/lantern-engine/one_drop/data/earthscene/';t=np.load(D+'tex_10800.npy',mmap_mode='r');h,w,n=t.shape;O=np.lib.format.open_memmap(D+'tex_3600.npy','w+',np.uint16,(h//3,w//3,n))
for y in range(0,h,270):
    a=t[y:y+270].astype(np.float32);k=[0,1,2,4,5,6,7];a[...,k]**=2;a=a.reshape(90,3,w//3,3,n).mean((1,3));a[...,k]=np.sqrt(a[...,k]);O[y//3:y//3+90]=a.round()
O.flush()
