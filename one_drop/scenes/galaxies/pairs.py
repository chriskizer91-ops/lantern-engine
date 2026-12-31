"""the same real galaxies seen by Hubble (light) and Webb (glowing dust), laid flat, 10 pc per pixel → data/galaxies/pair_<name>.npy (h,w,6) float16: Hubble RGB, Webb RGB (linear), NaN = no picture"""
import sys;from hips import *
from concurrent.futures import ThreadPoolExecutor
DD='/home/user/lantern-engine/one_drop/data/galaxies/';P='/home/user/lantern-engine/one_drop/data/galaxies/work/';PX=.010
#        ra      dec    Mpc  incl  PA  half width kpc
G=dict(N628=(24.174,15.784,9.84,8.9,20.7,10),N1300=(49.921,-19.411,18.99,31.8,278,16),N1566=(65.002,-54.938,17.69,29.5,214.7,13),N1672=(71.427,-59.247,19.4,42.6,134.3,14),N4254=(184.707,14.416,13.1,34.4,68.1,12),N4535=(188.585,8.198,15.77,44.7,179.7,9),
 N4321=(185.729,15.822,15.21,38.5,156.2,10),N1433=(55.506,-47.222,18.63,28.6,199.7,11),N1512=(60.976,-43.349,18.83,42.5,261.9,11),N3351=(160.991,11.704,9.96,45.1,193.2,6),N2835=(139.47,-22.355,12.22,41.3,1,6),N1365=(53.402,-36.141,19.57,55.4,201.1,14),M51=(202.4696,47.1952,8.58,22,173,11.5),N3627=(170.063,12.991,11.32,57.3,173.1,9))
lin=lambda b:np.where(b<=.04045,b/12.92,((b+.055)/1.055)**2.4)
def one(s,n):
    ra,de,D,i,pa,R=G[n];pc=D*1e3/206264.806;R2=2*R/pc/3600
    for N in (3000,2400,2000,1800,1500):
        b=hips(s,ra,de,R2,N,N,fits=False)
        if b is not None and b.min(-1).mean()<254:break
    else:return None
    q=2*R/PX/N
    b=b.astype(np.float32)/255;w=(b.min(-1)>.98).astype(np.uint8);w=cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((25,25)));w=cv2.dilate(w,np.ones((15,15)))>0;b=lin(b).astype(np.float32);b[w]=np.nan
    n2=int(2*R/PX);t=(np.arange(n2)+.5-n2/2)*PX;X,Y=np.meshgrid(t,t);p=np.radians(pa);Yc=Y*np.cos(np.radians(i));E=X*np.sin(p)-Yc*np.cos(p);Nn=X*np.cos(p)+Yc*np.sin(p);k=N/(2*R)
    return cv2.remap(b,(-E*k+N/2-.5).astype(np.float32),(-Nn*k+N/2-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(np.nan,)*3)
def get(n):
    a=one('CDS/P/HST/EPO',n);b=one('CDS/P/JWST/EPO',n);o=np.concatenate([a if a is not None else np.full_like(b,np.nan),b],-1).astype(np.float16);np.save(DD+f'pair_{n}.npy',o);s=640/o.shape[0]
    g=lambda z:(np.clip(cv2.resize(np.nan_to_num(z.astype(np.float32)),(640,640),interpolation=cv2.INTER_AREA),0,1)**.45*255).astype(np.uint8);I=np.hstack([g(o[...,:3]),g(o[...,3:])]).copy();cv2.putText(I,n,(8,24),0,.8,(255,255,0),2);return I
if __name__=='__main__':
    L=sys.argv[1:] or list(G)
    with ThreadPoolExecutor(2) as e:I=list(e.map(get,L))
    if len(I)%2:I.append(I[0]*0)
    cv2.imwrite(P+'pairs.jpg',np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)])[...,::-1])
