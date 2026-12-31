"""the thousands of other cells: which lie where the camera looks"""
from lens import *;from cells import *;from cells import _tube
@njit(cache=True,parallel=True)
def _see(P,R,eye,f,W,H,zf,ap):
    n=len(P);z=np.empty(n,np.float32);m=np.empty(n,np.float32);b=np.empty(n,np.float32)
    for i in prange(n):
        x=P[i,0]-eye[0];y=P[i,1]-eye[1];w=P[i,2]-eye[2];q=R[2,0]*x+R[2,1]*y+R[2,2]*w;z[i]=q
        if q<3:m[i]=1e9;b[i]=0;continue
        k=f/q;b[i]=ap*(1/zf-1/q);u=abs((R[0,0]*x+R[0,1]*y+R[0,2]*w)*k)-W/2;v=abs((R[1,0]*x+R[1,1]*y+R[1,2]*w)*k)-H/2;m[i]=max(u,v)-abs(b[i])
    return z,m,b
class Crowd:
    def __init__(s):s.P,s.r,s.par,s.b=[np.load(f'{D}/lines_{k}.npy',mmap_mode='r') for k in('P','r','par','b')];t=pd.read_pickle(D+'/table.pkl').set_index('bodyId');s.t=t
    def see(s,cam,zf,ap,front,back,margin=60):
        """keep only what the camera sees"""
        P=np.asarray(s.P);z,m,b=_see(P,cam.R.astype(np.float32),cam.eye.astype(np.float32),cam.f,cam.w,cam.h,zf,ap);k=(m<margin)&(z>front)&(z<back);i=np.where(k)[0];new=np.full(len(P),-1,np.int32);new[i]=np.arange(len(i),dtype=np.int32);par=s.par[i];par=np.where(par>=0,new[np.maximum(par,0)],-1)
        return dict(P=P[i],r=np.asarray(s.r[i]),par=par.astype(np.int64),b=np.asarray(s.b[i]),z=z[i],blur=b[i])
