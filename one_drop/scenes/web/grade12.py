"""python3 grade12.py HALO VIEW ROLL NAME [out_name]   light the cube made by draw12.py: gold knots, violet threads, galaxies as grains, depth"""
import sys,time,numpy as np,cv2;from lib import *;from draw12 import camera,ZED,B0,DB,NB,NAME
from kit import splat,develop,kelvin,film,glow
import kit
GOLD=np.array([1.,.66,.30],np.float32);VIOL=np.array([.34,.21,.72],np.float32);ROSE=np.array([.80,.42,.55],np.float32)
def fog(z,far=.15,near=.17):
    """how much light arrives from depth z (1 = the knot). beyond the middle it dissolves, in front of it thins"""
    z=np.asarray(z,float);return np.exp(-np.maximum((z-1)/far,0)**1.5-np.maximum((1-z)/near,0)**1.6)
def gas(o,k=1.,alpha=.78,blur=True,ref=1920,far=.15,near=.17):
    nl,nb,h,w=o.shape;s=w/ref;I=np.zeros((h,w,3),np.float32);zm=.5*(ZED[1:]+ZED[:-1]);rb=np.exp(B0+DB*np.arange(nb))
    col=np.stack([VIOL*.8,VIOL*.8,VIOL*.9,VIOL,.55*VIOL+.45*ROSE,.35*ROSE+.65*GOLD,GOLD]);amp=np.minimum(rb,110)**alpha*np.array([.0,.02,.35,1,1,1,1])
    for l in range(nl):
        L_=np.zeros((h,w,3),np.float32)
        for b in range(1,nb):
            a=o[l,b].astype(np.float32);sg=[0,2.2,1.3,.7,.5,.4,.4][b]*s*(1/zm[l])**.7
            if sg>.35:a=cv2.GaussianBlur(a,(0,0),sg)
            L_+=a[...,None]*(amp[b]*col[b])
        d=max(0,(1-zm[l])-.12)*9*s                                     # nearer threads fall out of the focus of the lens
        if d>.4:L_=cv2.GaussianBlur(L_,(0,0),d)
        I+=L_*np.float32(fog(zm[l],far,near))
    return I*k
def grains(cam,k=1.,name=NAME,ref=1920,zmax=2.0,cut=0.,power=1.,far=.2,near=.25):
    z=np.load(f'{D}/{name}_gals.npz');Lb=json.load(open(f'{D}/{name}.json'))['L'];p,lu,red=z['p'].astype(float),z['L'].astype(float),z['red'].astype(float);I=np.zeros((cam.h,cam.w,3));s=cam.w/ref;n=0;c0=cam.eye+cam.R[2]*cam.d
    G=kelvin(np.array([3900,4300,4900,5800,7200,9500.]));T=np.linspace(1,0,6)
    lo,hi=cam.eye.copy(),cam.eye.copy()
    for cx in(-1,1):
        for cy in(-1,1):q=cam.eye+(cam.R[2]+cx*cam.w/2/cam.f*cam.R[0]+cy*cam.h/2/cam.f*cam.R[1])*cam.d*zmax;lo=np.minimum(lo,q);hi=np.maximum(hi,q)
    a=[range(int(np.floor(l/Lb)),int(np.floor(u/Lb))+1) for l,u in zip(lo,hi)]
    for i in a[0]:
        for j in a[1]:
            for m in a[2]:
                x,y,d=cam.see(p+np.array([i,j,m])*Lb);d=d/cam.d;ok=(d>.12)&(d<zmax)&(x>-3)&(x<cam.w+3)&(y>-3)&(y<cam.h+3);x,y,d,l,r=x[ok],y[ok],d[ok],lu[ok],red[ok]
                f=fog(d,far,near)*l**power/np.maximum(d,.25)**1.6;q=f>cut;x,y,d,f,r,l=x[q],y[q],d[q],f[q],r[q],l[q];c=np.stack([np.interp(r,T[::-1],G[::-1,q_]) for q_ in range(3)],1);c/=c@np.array([.2126,.7152,.0722])[:,None]
                sg=np.clip(.5*np.ones(len(x))+.10*np.log10(np.maximum(l,.1)/.1),.5,.8)*max(s,.8);nr=d<.8;sg[nr]+=(.8-d[nr])*2.4*s;splat(I,x,y,c*(f*k*s*s)[:,None],sg);n+=len(x)
    print('grains',n);return I.astype(np.float32)
if __name__=='__main__':
    a=sys.argv;o=np.load(f'{D}/{a[4]}_cube.npy',mmap_mode='r');w=o.shape[-1];cam=camera(int(a[1]),int(a[2]),float(a[3]),w);g=gas(o);print('gas percentiles',np.percentile(g[...,1],[5,25,50,75,90,99,99.9]));t=time.time();s=grains(cam);print('grain percentiles',np.percentile(s[...,1],[5,50,75,90,99,99.9]),time.time()-t)
    I=g*.0016+s*.05;develop(I,a[5] if len(a)>5 else a[4],folder=f'{D}/ref',keep=False)
