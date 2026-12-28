"""Does the whole picture hop?   python3 drive/nod.py out/high_country 2355 2530
Measures how far five regions of every drawn picture moved since the one before, to a hundredth of a dot, and names the pictures where
two or more of them jump together: the lens nodding on a drum, or a join that does not fit. In a close scene the truck itself may give a small entry."""
import sys,os
from PIL import Image
import numpy as np
B=[(40,40,680,360),(640,40,1280,360),(1240,40,1880,360),(40,440,680,824),(1240,440,1880,824)]
def waves(f):
    im=Image.open(f).convert('L');o=[]
    for b in B:
        a=np.asarray(im.crop(b)).astype(np.float32);a=a-a.mean();o.append(np.fft.rfft2(a*np.outer(np.hanning(a.shape[0]),np.hanning(a.shape[1]))))
    return o
def moved(A,C,hw):
    """sideways, up/down, how sure"""
    R=A*np.conj(C);R/=abs(R)+1e-6;r=np.fft.irfft2(R,s=hw);h,w=hw;y,x=np.unravel_index(r.argmax(),r.shape)
    s=lambda a,b,c:0 if a-2*b+c==0 else .5*(a-c)/(a-2*b+c)
    dy=y+s(r[(y-1)%h,x],r[y,x],r[(y+1)%h,x]);dx=x+s(r[y,(x-1)%w],r[y,x],r[y,(x+1)%w])
    return dx-(w if dx>w/2 else 0),dy-(h if dy>h/2 else 0),r.max()
if __name__=='__main__':
    d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);D={};p=None
    for i in range(a,b+1):
        f=f'{d}/pictures/{i:05d}.jpg'
        if not os.path.exists(f):p=None;continue
        n=waves(f)
        if p:D[i]=np.array([moved(x,y,(q[3]-q[1],q[2]-q[0])) for x,y,q in zip(n,p,B)])
        p=n
    bad=[]
    for i in D:                       # a hop: the step differs from the usual one of its neighbours by more than .6 of a dot
        nb=[D[j] for j in range(i-7,i+8) if j in D]
        if len(nb)<6:continue
        v=D[i]-np.median(np.array(nb),0);sure=D[i][:,2]>.12
        for ax,n in((0,'sideways'),(1,'up/down')):
            for s in(1,-1):
                c=[x for x in v[:,ax][sure]*s if .6<x<25]
                if len(c)>1:bad.append((i,n,s*float(np.median(c))))
    g=[]
    for q in bad:
        if g and q[0]-g[-1][-1][0]<=4:g[-1].append(q)
        else:g.append([q])
    for x in g:m=max(x,key=lambda q:abs(q[2]));print(f'{x[0][0]}-{x[-1][0]}: {m[2]:+.2f} dots {m[1]} at {m[0]}')
    print(f'{len(D)} steps looked at, {len(g)} places')
