"""a whole galaxy as a volume, made ready once, drawn for a moving camera at any distance.  Disc('mw') our own, Disc('m31') Andromeda.
   the models are those of scenes/galaxies (milkyway.py, andromeda.py); the walk through the dust is march.py, as part 5 keeps it (parts/P5/galaxy.py)
   python3 disc.py mw|m31     makes data/parts/P6/<name>.npz   (through heavy.py: 4.2 GB)"""
import sys,os,math,copy;HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');sys.path[:0]=[p for p in(HERE,ONE,ONE+'/scenes/galaxies') if p not in sys.path];KEEP=ONE+'/data/parts/P6/'
import numpy as np,cv2
from numba import njit,prange
from march import march,dim,bil
LU=np.array([.2126,.7152,.0722]);DUST=float(os.environ.get('DUST',54.))
def make(name):
    if name=='mw':
        import milkyway as MW;from milkyway import S,noise;m=MW.mw(1)
    else:
        import milkyway as MW;from milkyway import S,noise;import andromeda as A,shutil;d=KEEP+f'src{os.getpid()}/';os.makedirs(d,exist_ok=True)      # the dust comes from dust31.py (WISE only), the young light and the clusters as before (GALEX)
        a=np.load(MW.DD+'m31_maps.npy',mmap_mode='r');q=np.empty(a.shape[:2]+(2,),np.float32);q[...,0]=a[...,0];q[...,1]=np.load(KEEP+'m31_dust.npy')*DUST;np.save(d+'m31_maps.npy',q);del a,q;shutil.copy(MW.DD+'m31_clusters.npy',d);A.DD=d;m=A.m31(1);shutil.rmtree(d)
    px=m['px'];n=m['T'].shape[0];Yl=m['Yl'];T=m['T'];q4=lambda a,k:cv2.resize(cv2.GaussianBlur(a,(0,0),k*.01/px),(n//4,n//4),interpolation=cv2.INTER_AREA);Ys=Yl*np.float32(m.get('share',S['share']));Yb=q4(Ys,14);Tb=q4(T,12)
    g=noise(n,.7*.01/px,40)*.65+noise(n,1.5*.01/px,41)*.55+noise(n,3.5*.01/px,42)*.5+noise(n,9*.01/px,43)*.35+noise(n,24*.01/px,44)*.30;Ys=(Ys*np.exp(S['mott']*g-.58*S['mott']**2)).astype(np.float32);rg=m.get('rough',S['rough'])
    h=sum(noise(n,s0*.01/px,30+i)*k for i,(s0,k) in enumerate(((.8,.5),(1.8,.6),(4,.6))));T=(T*np.exp(rg*h-.5*rg**2)).astype(np.float32);P,Q,C,Z=m['pts'];C=C/(C@LU)[:,None]
    q=np.array([S['hy'],S['hd'],S['hdt'],S['thick'],.12,.009,S['hyt'],m.get('ythick',S['ythick']),*m.get('ext',S['ext'])]);col=np.stack([np.array(m[k],float)/(np.array(m[k])@LU) for k in('cb','cd','cy')])
    w=KEEP+f'{name}_{os.getpid()}.npz';np.savez(w,Y=Ys,T=T,Yb=Yb,Tb=Tb,Z0=m['Z0'],W=m['W'],Ag=m['Ag'],p=m['p'],px=px,P=P.astype(np.float32),Q=Q.astype(np.float32),C=C.astype(np.float32),Z=Z.astype(np.float32),q=q,col=col);os.replace(w,KEEP+name+'.npz')
class Disc:
    def __init__(s,name):
        f=KEEP+name+'.npz' if name!='mw' else ONE+'/data/parts/P5/galaxy_1.npz'            # our own Galaxy: part 5 keeps it, made from the same milkyway.py
        if not os.path.exists(f):f=KEEP+name+'.npz';os.path.exists(f) or make(name)
        z=np.load(f)
        for k in z.files:setattr(s,k,z[k])
        if 'q' not in z.files:from milkyway import S;s.q=np.array([S['hy'],S['hd'],S['hdt'],S['thick'],.12,.009,S['hyt'],S['ythick'],*S['ext']]);s.col=np.stack([np.array(S[k],float)/(np.array(S[k])@LU) for k in('cb','cd','cy')])
        s.px=float(s.px);s.lod={1:s}
        for k in(2,4,8):
            o=copy.copy(s);d=lambda a:cv2.resize(a,(a.shape[1]//k,a.shape[0]//k),interpolation=cv2.INTER_AREA)
            for m in('Y','T','Yb','Tb','Z0','Ag','W'):setattr(o,m,d(getattr(s,m)))
            o.px=s.px*k;o.q=s.q.copy();o.q[5]=.009*[1,1.5,2.2,3][k.bit_length()-1];s.lod[k]=o
    def light(s,cam,ss=1,seed=1,win=None,k=1):
        """linear light and what comes through from behind. cam in the galaxy's own frame. win=(x0,y0,w,h) only that part of the picture. k: which size of map"""
        m=s.lod[k];d=cam.rays(ss);h,w=cam.h,cam.w
        if win:x0,y0,w,h=win;d=d[y0*ss:(y0+h)*ss,x0*ss:(x0+w)*ss]
        O,A=march(np.asarray(cam.eye,float),d.reshape(-1,3),m.Y,m.T,m.Yb,m.Tb,m.Z0,m.W,m.Ag,m.px,m.p,*m.col,m.q,seed);O=O.reshape(h*ss,w*ss,3);A=A.reshape(O.shape)
        return (O,A) if ss==1 else tuple(cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA) for a in(O,A))
    def veil(s,eye,k=2):m=s.lod[k];return dim(np.asarray(eye,float),s.P.astype(float),m.T,m.Tb,m.Z0,m.W,m.px,m.q).astype(np.float32)
if __name__=='__main__':
    import time,resource;t=time.time();[make(n) for n in sys.argv[1:]];print(time.time()-t,'s',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,'GB')
