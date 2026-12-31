"""looks at the whole joined film, not at its parts: python3 seamcheck.py  → jumps, stutters and sudden light with their times, and rough/joins.jpg (eight frames across each place where two parts meet)"""
import film,cv2,numpy as np,sys
from concurrent.futures import ThreadPoolExecutor
g=lambda n:cv2.resize(film.frame(n),(320,134),interpolation=cv2.INTER_AREA)
with ThreadPoolExecutor(3) as e:F=list(e.map(g,range(film.N)))
Y=[cv2.cvtColor(i,cv2.COLOR_BGR2GRAY) for i in F];X0,Y0=np.meshgrid(np.arange(320,dtype=np.float32),np.arange(134,dtype=np.float32))
def pair(i):
    a,b=Y[i],Y[i+1];f=cv2.calcOpticalFlowFarneback(a,b,None,.5,3,21,3,5,1.1,0);w=cv2.remap(b,X0+f[...,0],Y0+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);return float(np.abs(w.astype(float)-a).mean()),float(np.median(np.hypot(f[...,0],f[...,1])))
with ThreadPoolExecutor(3) as e:D=np.array(list(e.map(pair,range(film.N-1))))
d,s=D.T;med=lambda v,k:np.array([np.median(v[max(0,i-k):i+k+1]) for i in range(len(v))]);m=med(d,12);v=med(s,6);l=np.array([i.mean() for i in Y]);T=lambda i:f'{int(film.at(i)//60)}:{film.at(i)%60:05.2f}'
print('jumps',[(T(i+1),round(d[i],1),round(m[i],1)) for i in range(len(d)) if d[i]>2.2*m[i]+1.2][:40]);print('stutter',[(T(i+1),round(s[i],1),round(v[i],1)) for i in range(len(s)) if abs(s[i]-v[i])>.6*v[i]+.7][:40]);dl=np.diff(l);print('sudden light',[(T(i+1),round(dl[i],1)) for i in range(len(dl)) if abs(dl[i])>5][:40])
R=[]
for p,(a,b) in list(film.PARTS.items())[1:]:R.append(np.hstack([cv2.putText(F[round((a+q)*24)].copy(),f'{a+q:.2f}',(5,15),0,.45,(255,255,255),1) for q in(-.7,-.5,-.3,-.1,.1,.3,.5,.7)]))
cv2.imwrite('rough/joins.jpg',np.vstack(R));np.savez('rough/seamcheck.npz',d=d,s=s,l=l)
