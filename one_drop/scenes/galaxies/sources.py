"""real spiral galaxies, face-on, linear light at 10 pc per pixel: data/galaxies/src_<name>.npy (h,w,3) R G B, centre in the middle, NaN = no picture"""
import sys;from hips import *
from concurrent.futures import ThreadPoolExecutor
DD='/home/user/lantern-engine/one_drop/data/galaxies/'
#      ra       dec     Mpc  incl PA(line of nodes) half width kpc
G=dict(M101=(210.8023,54.3489,6.7,18,39,14.5),M51=(202.4696,47.1952,8.6,22,173,12.0),M83=(204.2538,-29.8654,4.7,24,225,8.6),N1300=(49.9208,-19.4111,19.0,35,106,20.0),M74=(24.1739,15.7836,9.8,9,21,13.))
PX=.010   # kpc per pixel, face-on
def get(n):
    ra,de,D,i,pa,R=G[n];pc=D*1e3/206264.806;a=PX/pc*.8;N=int(2*R/PX/.8);fov=N*a/3600        # sky picture, a little finer than the target
    if n in('M101','M83'):b=hips('CDS/P/HST/EPO',ra,de,fov,N,N,fits=False).astype(np.float32)/255;w=(b.min(-1)>.985);w=cv2.erode(w.astype(np.uint8),np.ones((9,9)));w=cv2.dilate(w,np.ones((21,21)))>0;b=np.where(b<=.04045,b/12.92,((b+.055)/1.055)**2.4)**(.85);b[w]=np.nan
    else:
        s=['CDS/P/HST/I','CDS/P/HST/V','CDS/P/HST/B'] if n!='M74' else ['CDS/P/PanSTARRS/DR1/i','CDS/P/PanSTARRS/DR1/r','CDS/P/PanSTARRS/DR1/g']
        with ThreadPoolExecutor(3) as e:c=list(e.map(lambda q:hips(q,ra,de,fov,N,N),s))
        b=np.stack([q[::-1] for q in c],-1).astype(np.float32);b[~np.isfinite(b)|(b==0)]=np.nan
    # deproject: target x along the line of nodes, y across it
    n2=int(2*R/PX);t=(np.arange(n2)+.5-n2/2)*PX;X,Y=np.meshgrid(t,t);p=np.radians(pa);c=np.cos(np.radians(i))
    u,v=X,Y*c                              # along nodes, across (on the sky, kpc)
    E=u*np.sin(p)-v*np.cos(p);Nn=u*np.cos(p)+v*np.sin(p);k=1/(PX*.8);x=(-E*k+N/2-.5).astype(np.float32);y=(-Nn*k+N/2-.5).astype(np.float32)
    o=cv2.remap(b,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(np.nan,)*3);np.save(DD+'src_%s.npy'%n,o.astype(np.float32));print(n,N,a,o.shape,[np.nanpercentile(o[...,j],(1,50,99)) for j in range(3)])
if __name__=='__main__':
    for n in sys.argv[1:] or G:get(n)
