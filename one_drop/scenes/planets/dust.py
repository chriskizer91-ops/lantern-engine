"""The real dust clouds round the Sun, in three dimensions, from the all-sky map of Wang et al. 2025 (dustmaps3d, MIT licence; made from the colours of Gaia and LAMOST stars).
   its makers ask for both of these to be named: the paper, DOI 10.3847/1538-4365/adea39, and the package, DOI 10.12149/101619.
   needs data/planets/dust3d.fits: https://github.com/Grapeknight/dustmaps3d/releases/download/v3/data_v3.fits.gz, unpacked (1 GB, may be deleted afterwards).
   run once: python3 dust.py (about 1 minute, 1.4 GB)  →  data/planets/dustball8.npy: thickness per parsec on a ball of directions (galactic, NB x NL) and distances RB (parsecs), 0…255 = square root of E(B−V)/pc, 255 = .0384;  dustcum.npy: the same added up from the Sun outwards"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop')
from kit import *
D=DATA+'/planets';NL,NB=2880,1440;RB=np.geomspace(45,760,72)          # 1/8 degree; steps of 4 %
def build():
    from astropy.io import fits;import astropy_healpix as ah,astropy.units as u
    d=fits.open(D+'/dust3d.fits',memmap=True)[1].data;hp=ah.HEALPix(nside=1024,order='ring');s=2      # 2x2 looks for each cell
    l=(np.arange(NL*s)+.5)*360/(NL*s);b=-90+(np.arange(NB*s)+.5)*180/(NB*s);edges=np.sqrt(RB[1:]*RB[:-1]);edges=np.r_[RB[0]**2/edges[0],edges,RB[-1]**2/edges[-1]];nr=len(RB);wd=np.diff(edges)
    V_=np.zeros((NB,NL,nr),np.float16)
    for k0 in range(0,NB,20):
        L_,B_=np.meshgrid(l,b[k0*s:(k0+20)*s]);i=hp.lonlat_to_healpix(L_.ravel()*u.deg,B_.ravel()*u.deg);a0,a1=i.min(),i.max()+1;c_=np.array(d[a0:a1]);i=i-a0;C=lambda n:c_[n][i].astype(np.float32);o=np.zeros((i.size,nr),np.float32);bub=C('bubble')*1000
        for k in range(1,5):
            E=C(f'Cum_EBV_{k}');sp=C(f'span_{k}')*1000;c=bub+C(f'distance_{k}')*1000+2*sp;m=(E>.002)&(c<1100);w=np.maximum(np.minimum(sp,26+.05*c)/5*.75,2.)[m][:,None]      # clouds are thinner than the map can tell
            q=1/(1+np.exp(-np.clip((edges[None]-c[m][:,None])/w,-40,40)));o[m]+=E[m][:,None]*np.diff(q,axis=1)
        o=o.reshape(-1,s,NL,s,nr).mean((1,3));V_[k0:k0+len(o)]=o
    tot=np.concatenate([V_[i:i+60].astype(np.float32).sum(2) for i in range(0,NB,60)])
    # the map is empty in the very hearts of some thick clouds, because no star shines through there: fill small holes from their rims
    pad=lambda a:np.concatenate([a[:,-90:],a,a[:,:90]],1);blur=lambda a,sg:cv2.GaussianBlur(pad(a),(0,0),sg)[:,90:-90]
    t=cv2.medianBlur(tot,3);cl=cv2.morphologyEx(pad(t),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))[:,90:-90];hole=((t<.5*cl)&(cl>.38)).astype(np.float32);ok=1-cv2.dilate(hole,np.ones((3,3)));f=blur(t*ok,3.)/(blur(ok,3.)+1e-4);sf=np.clip(blur(1-ok,1.)*1.6,0,1);t=t*(1-sf)+f*1.2*sf
    thick=ss_(.75,1.1,blur(t,4.));t=t*(1-thick)+blur(t,3.5)*thick;print('holes filled: share of the sky',round(float((1-ok).mean()),4))
    # the map's distances jump from one direction to the next: share them between neighbours (about 1 degree); the thickness of every direction stays as measured
    w=blur(tot,9.);S=np.zeros((NB,NL),np.float32);fr=V_
    for j in range(nr):a=np.maximum(blur(V_[...,j].astype(np.float32),9.)/np.maximum(w,1e-6),0)**1.7;fr[...,j]=a;S+=a
    Q=np.zeros((NB,NL,nr),np.uint8);run=np.zeros((NB,NL),np.float32);cum=np.lib.format.open_memmap(D+'/dustcum.npy','w+',np.float16,Q.shape)
    for j in range(nr):a=t*fr[...,j].astype(np.float32)/np.maximum(S,1e-6);run+=a;cum[...,j]=run;Q[...,j]=np.round(255*np.sqrt(np.clip(a/wd[j],0,.0384)/.0384))
    cum.flush();np.save(D+'/dustball8.npy',Q);cv2.imwrite(D+'/dust_check.jpg',np.vstack([np.clip(tot[520:920]*255,0,255),np.clip(run[520:920]*255,0,255)]).astype(np.uint8)[:,::-1])
def ss_(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
if __name__=='__main__':build()
