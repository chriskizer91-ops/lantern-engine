"""Andromeda laid flat from its real pictures: hot young stars (GALEX ultraviolet), warm dust (WISE 12 µm), old stars (WISE 3.4 µm).
   → data/galaxies/m31_maps.npy (n,n,3), 12 pc per pixel, axes long (north-east), near side, seen from beyond"""
import sys,glob;from lg import *;from hips import hips,D as HD;import hashlib
from astropy.io import fits;from astropy.wcs import WCS
DD='/home/user/lantern-engine/one_drop/data/galaxies/';SP='/home/user/lantern-engine/one_drop/data/galaxies/work/';PX=.012;N=4000
def sky(s,fov=3.9,w=4680,h=1900):
    """picture and its place on the sky"""
    import requests
    p=dict(hips=s,ra=10.6847,dec=41.2687,fov=fov,width=w,height=h,projection='TAN',coordsys='icrs',rotation_angle=52,format='fits');f=f"{HD}/m31_{s.replace('/','_')}_{w}.fits"
    a=hips(s,10.6847,41.2687,fov,w,h,rot=52);q=sorted(p.items());f=f"{HD}/{hashlib.md5(repr(q).encode()).hexdigest()[:16]}.fits"
    with fits.open(f) as z:return np.asarray(z[0].data,np.float32),WCS(z[0].header)
def flat(a,w,zoff=0.):
    t=(np.arange(N)+.5-N/2)*PX;n4=N//8;t4=(np.arange(n4+1))*8*PX-N/2*PX;U,Vv=np.meshgrid(t4,t4);P=P31+U[...,None]*A_+Vv[...,None]*C_+zoff*NN;d=P/np.linalg.norm(P,axis=-1,keepdims=True);ra=np.degrees(np.arctan2(d[...,1],d[...,0]))%360;de=np.degrees(np.arcsin(d[...,2]));x,y=w.all_world2pix(ra.ravel(),de.ravel(),0)
    g=(np.arange(N)+.5)/8;gx,gy=np.meshgrid(g.astype(np.float32),g.astype(np.float32));f=lambda q:cv2.remap(q.reshape(U.shape).astype(np.float32),gx,gy,cv2.INTER_LINEAR);return cv2.remap(a,f(x),f(y),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=np.nan)
def build():
    """young light, dust depth shape → m31_maps.npy"""
    fu,wf=sky('CDS/P/GALEXGR6_7/FUV');nu,_=sky('CDS/P/GALEXGR6_7/NUV');w3,_=sky('CDS/P/allWISE/W3');w1,_=sky('CDS/P/unWISE/W1');sp,_=sky('ESAVO/P/HERSCHEL/SPIRE250norm')
    h,w=fu.shape;yy,xx=np.mgrid[:h,:w].astype(np.float32);x0,y0=[float(q) for q in wf.all_world2pix(10.6847,41.2687,0)];pc=3.9*3600/4680*3.7815e-3   # kpc per picture point
    # on the sky, long axis level: ellipses of the disc
    import math
    ang=math.radians(0);u=(xx-x0)*pc;v=(yy-y0)*pc;R=np.hypot(u,v/np.cos(np.radians(INC)));rs=np.hypot(u,v)
    def prof(a,r,ok,st=.15,Q=25):
        k=(r/st).astype(int);n=int(26/st);p=np.array([np.percentile(a[(k==i)&ok][::3],Q) if ((k==i)&ok).sum()>50 else np.nan for i in range(n)]);g=np.isfinite(p);p=np.interp(np.arange(n),np.arange(n)[g],p[g]);return np.interp(r/st-.5,np.arange(n),p).astype(np.float32)
    # Milky Way stars in front: bright in the near ultraviolet or 3.4 µm, but not in the far ultraviolet
    fu=np.nan_to_num(fu);fu=np.maximum(fu-np.percentile(fu[(R>23)&(rs>8)],50),0)
    def spots(a,s,k):
        m=cv2.medianBlur(a.astype(np.float32),5);m=cv2.GaussianBlur(m,(0,0),s);n=np.maximum(cv2.GaussianBlur(np.abs(a-m),(0,0),s),1e-9);q=((a-m)>k*n).astype(np.uint8);return cv2.dilate(q,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    n2=np.nan_to_num(nu);col=cv2.GaussianBlur(n2,(0,0),1.2)/np.maximum(cv2.GaussianBlur(fu,(0,0),1.2),2e-4);st=((col>28)&(cv2.GaussianBlur(n2,(0,0),1.)>.02)).astype(np.uint8);st=cv2.dilate(st,np.ones((7,7)));st[(rs<1.6)]=0
    def hole(rd,dd,r):x,y=wf.all_world2pix(rd,dd,0);cv2.circle(st,(int(x),int(y)),int(r/pc),1,-1)
    hole(10.6743,40.8652,.75);hole(9.89,40.70*1.0,.0);hole(10.092,41.685,2.5)
    # the bright star nu Andromedae's neighbour far out on the south-west side
    m=cv2.GaussianBlur(fu,(0,0),12);q=(m>.012)&(R>17);st|=cv2.dilate(q.astype(np.uint8),np.ones((61,61)))
    fu=cv2.inpaint((np.clip(fu/.05,0,1)*65535).astype(np.uint16),st,7,cv2.INPAINT_TELEA).astype(np.float32)/65535*.05
    b=prof(fu,rs,np.ones_like(R,bool));bulge=np.where(rs<2.4,b,b*0)-prof(fu,rs,np.ones_like(R,bool))[np.argmin(np.abs(rs-2.0))//w,np.argmin(np.abs(rs-2.0))%w]*.8;bulge=np.maximum(cv2.GaussianBlur(bulge,(0,0),6),0);yo=np.maximum(fu-bulge*1.05,0);yo=np.where(rs<.9,np.minimum(yo,np.median(yo[(rs<2)&(rs>1)])),yo)
    # real star clusters: single points in the ultraviolet picture, taken out here and hung back as round points at their places
    g1=cv2.GaussianBlur(yo,(0,0),1.0);g3=cv2.GaussianBlur(yo,(0,0),3.6);D=g1-g3;loc=cv2.GaussianBlur(np.abs(D),(0,0),14);pk=(D==cv2.dilate(D,np.ones((3,3))))&(D>.00035)&(D>2.0*loc)&(R<21.5)&(rs>1.2)&(st==0);y,x=np.nonzero(pk);fl=D[y,x]*2*np.pi*1.45/(1-1.45/(1.45+12))*.85;G=np.zeros_like(yo,np.float64);splat(G[...,None].repeat(3,-1)[:0],[],[],np.zeros((0,3)));Q=np.zeros(yo.shape+(3,));splat(Q,x+.5,y+.5,np.repeat(fl[:,None],3,1),.85);tot=yo.sum();yo=np.maximum(yo-Q[...,0].astype(np.float32),0)
    ra,de=wf.all_pix2world(x.astype(float),y.astype(float),0);d=radec(ra,de);t=(P31@NN)/(d@NN);p=(d*t[:,None]-P31)@AND.T;ok=np.hypot(p[:,0],p[:,1])<22;np.save(DD+'m31_clusters.npy',np.c_[p[ok,:2],fl[ok]/(fl[ok].sum()+yo[R<22].sum()*1.0)]);print('real clusters',ok.sum(),'share of the light %.2f'%(fl.sum()/tot))
    w3=np.nan_to_num(w3);bg=np.percentile(w3[(R>23)&(R<30)],40);w3=np.maximum(w3-bg,0);w1=np.maximum(np.nan_to_num(w1)-8,0);s3=spots(w3,10,7.)*(R>2.);s3|=cv2.dilate(((w1>2500)&(R>6)).astype(np.uint8),np.ones((9,9)));s3|=(st*(R>14)).astype(np.uint8);w3=np.maximum(w3-.0042*w1,0);w3=cv2.inpaint((np.clip(w3/160,0,1)*65535).astype(np.uint16),s3,5,cv2.INPAINT_TELEA).astype(np.float32)/65535*160
    S=10**np.nan_to_num(sp);S=np.maximum(S-np.percentile(S[(R>22)&(R<28)],50),0);lo=cv2.GaussianBlur(w3,(0,0),9);fine=np.clip((w3+.25)/(lo+.25),.15,5);T=cv2.GaussianBlur(S,(0,0),2)*fine
    F=[flat(q.astype(np.float32),wf) for q in(yo,T,w3)];o=np.nan_to_num(np.stack(F,-1));t=(np.arange(N)+.5-N/2)*PX;X,Y=np.meshgrid(t,t);k=np.clip(1-np.hypot((X+18.1)/2.6,(Y-13)/9.),0,1);o[...,0]*=1-np.clip(k*4,0,1);np.save(DD+'m31_maps.npy',o.astype(np.float32));print([np.percentile(o[...,j],(50,90,99,99.9)).round(4) for j in range(3)])
    g=lambda a,p:(np.clip(cv2.resize(a,(1000,1000),interpolation=cv2.INTER_AREA)/np.percentile(a,p),0,1)**.6*255).astype(np.uint8);cv2.imwrite(SP+'m31maps.png',np.hstack([g(o[...,0],99.6),g(o[...,1],99.6)]))
if __name__=='__main__':build()
