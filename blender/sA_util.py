import numpy as np
def pd(x,y,P):
    d=np.full(np.shape(x),1e9)
    for a,b in zip(P[:-1],P[1:]):
        v=b-a;t=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/(v@v),0,1);d=np.minimum(d,np.hypot(x-a[0]-v[0]*t,y-a[1]-v[1]*t))
    return d
