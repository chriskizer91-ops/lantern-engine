"""the whole part, tiny: python3 small.py a b step width name → a sheet"""
import sys,time
from draw import *
a,b,st,w=map(float,sys.argv[1:5]);w=int(w);I=[];t=time.time()
for T in np.arange(a,b+1e-6,st):
    i=frame(T,w,.5)[...,::-1].copy();cv2.putText(i,f'{T:.2f}',(4,11),0,.36,(255,255,255),1);I.append(i)
cols=max(1,1920//w);I+=[np.zeros_like(I[0])]*((-len(I))%cols);cv2.imwrite(C+f'/{sys.argv[5]}.png',np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]));print(len(I),round(time.time()-t,1),'s')
