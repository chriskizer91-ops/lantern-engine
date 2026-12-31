"""Andromeda laid flat from its real pictures: hot young stars (GALEX ultraviolet), warm dust (WISE 12 µm), old stars (WISE 3.4 µm).
   → data/galaxies/m31_maps.npy (n,n,3), 12 pc per pixel, axes long (north-east), near side, seen from beyond"""
import sys,glob;from lg import *;from hips import hips,D as HD;import hashlib
from astropy.io import fits;from astropy.wcs import WCS
DD='/home/user/lantern-engine/one_drop/data/galaxies/';SP='/tmp/claude-0/s/325160146313/scratchpad/';PX=.012;N=4000
def sky(s,fov=3.9,w=4680,h=1900):
    """picture and its place on the sky"""
    import requests
    p=dict(hips=s,ra=10.6847,dec=41.2687,fov=fov,width=w,height=h,projection='TAN',coordsys='icrs',rotation_angle=52,format='fits');f=f"{HD}/m31_{s.replace('/','_')}_{w}.fits"
    a=hips(s,10.6847,41.2687,fov,w,h,rot=52);q=sorted(p.items());f=f"{HD}/{hashlib.md5(repr(q).encode()).hexdigest()[:16]}.fits"
    with fits.open(f) as z:return np.asarray(z[0].data,np.float32),WCS(z[0].header)
def flat(a,w,zoff=0.):
    t=(np.arange(N)+.5-N/2)*PX;n4=N//8;t4=(np.arange(n4+1))*8*PX-N/2*PX;U,Vv=np.meshgrid(t4,t4);P=P31+U[...,None]*A_+Vv[...,None]*C_+zoff*NN;d=P/np.linalg.norm(P,axis=-1,keepdims=True);ra=np.degrees(np.arctan2(d[...,1],d[...,0]))%360;de=np.degrees(np.arcsin(d[...,2]));x,y=w.all_world2pix(ra.ravel(),de.ravel(),0)
    g=(np.arange(N)+.5)/8;gx,gy=np.meshgrid(g.astype(np.float32),g.astype(np.float32));f=lambda q:cv2.remap(q.reshape(U.shape).astype(np.float32),gx,gy,cv2.INTER_LINEAR);return cv2.remap(a,f(x),f(y),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=np.nan)
def stars_out(a,s=9,k=6,big=None):
    """take the Milky Way's own stars out: points that stand far above everything round them"""
    a=np.nan_to_num(a);m=cv2.medianBlur(a.astype(np.float32),5);b=a
    for it in range(3):bg=cv2.GaussianBlur(cv2.medianBlur(b.astype(np.float32),5),(0,0),s)
    return b
if __name__=='__main__':
    I=[]
    for s in ('CDS/P/GALEXGR6_7/NUV','CDS/P/GALEXGR6_7/FUV','CDS/P/allWISE/W3','CDS/P/unWISE/W1','ESAVO/P/HERSCHEL/SPIRE250norm'):
        a,w=sky(s);print(s,a.shape,np.nanpercentile(a,(1,50,99,99.9)),w.wcs.crval,w.wcs.get_pc()[0],flush=True);v=np.nan_to_num(a);lo,hi=np.percentile(v,(10,99.7));q=(np.clip(np.arcsinh((v-lo)/(hi-lo)*8)/np.arcsinh(8),0,1)*255).astype(np.uint8);I.append(cv2.resize(q,(1400,568),interpolation=cv2.INTER_AREA))
    cv2.imwrite(SP+'m31sky.jpg',np.vstack(I))
