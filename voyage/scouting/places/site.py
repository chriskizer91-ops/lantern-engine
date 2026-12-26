import numpy as np
from PIL import Image
from scipy import ndimage as nd
D='/home/user/Thariea-system-maps/lands/aethermoor/'
a=np.asarray(Image.open(D+'engine-height.png')).astype(float);H=a[...,0]*256+a[...,1]-1000+a[...,2]/256
K=np.asarray(Image.open(D+'engine-kinds.png'))[...,0]
mx=nd.maximum_filter(H,5);mn=nd.minimum_filter(H,5) # 200 m window
flat=mx-mn
n4=nd.uniform_filter((K==4).astype(float),25) # 1 km share leafy
wet=nd.maximum_filter(((K<=2)).astype(float),9)
P=[(1348,1838),(1352,1948),(1446,1806),(1530,2160),(1752,2512),(1800,2385),(820,1530),(1000,1420),(1185,1250),(1325,1098),(1338,985),(1150,612),(1390,655),(1680,735),(1960,820),(2097,599),(2760,1105),(3180,1125),(3270,980),(3500,735),(3522,645)]
yy,xx=np.mgrid[:768,:1152];X=xx*40+20;Z=yy*40+20
dist=np.min([np.hypot(X-x*10,Z-z*10) for x,z in P],0)
prom=H-nd.uniform_filter(H,51)
score=n4*2-flat/20-wet*3-(dist<700)*3+np.clip(prom/150,-.5,1)-np.hypot(X-14420,Z-9940)/12000
score[K!=4]=-9
S=score.copy();out=[]
for _ in range(10):
    i=np.argmax(S);r,c=divmod(i,1152);out.append((X[r,c],Z[r,c]));print('x',X[r,c],'z',Z[r,c],'h',H[r,c].round(1),'range200m',flat[r,c].round(1),'leafy1km',n4[r,c].round(2),'prom',prom[r,c].round(0),'nearestPlace',dist[r,c].round(0),'score',S[r,c].round(2));S[max(0,r-25):r+25,max(0,c-25):c+25]=-9
r,c=9940//40,14420//40;print('wood spot',H[r,c],flat[r,c],n4[r,c],dist[r,c])
