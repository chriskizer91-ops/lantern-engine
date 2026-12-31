"""NASA's Moon heights with the needless east-west crowding of the points near the poles smoothed to the same 474 m as everywhere else → data/earthscene/moon_h.npy"""
import numpy as np,tifffile,os
D='/home/user/lantern-engine/one_drop/data/';A=tifffile.memmap(D+'moon/ldem_64_uint.tif',mode='r');h,w=A.shape;p=D+'earthscene/moon_h.npy';O=np.lib.format.open_memmap(p+'.part','w+',np.uint16,(h,w));f=np.fft.rfftfreq(w)
for y in range(0,h,192):
    a=np.array(A[y:y+192],np.float32);la=90-(np.arange(y,y+192)+.5)*180/h;s=.62/np.maximum(np.cos(np.radians(la)),1e-3)
    if abs(la).min()>40:a=np.fft.irfft(np.fft.rfft(a,axis=1)*np.exp(-2*(np.pi*f[None]*np.minimum(s,3000)[:,None])**2),w,axis=1)
    O[y:y+192]=np.clip(a,0,65535).round()
O.flush();os.replace(p+'.part',p)
