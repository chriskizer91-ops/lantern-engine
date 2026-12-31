"""frames of 87.8 to 108.1 s in the newer timing (draw.early), made from frames drawn in the older timing: each point of the picture is carried from the two nearest old frames to its exact place (ground on the Moon, surface of the Earth, sky), then the two are mixed.
   python3 retime.py from to old_folder new_folder [test]     test: compares with frames that are really drawn, writes nothing"""
import sys;FROM,TO,OLD,NEW=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3],sys.argv[4];test='test' in sys.argv;sys.argv=['x']
from draw import *
_m={};W,H=960,402;cv2.setNumThreads(1)
def hit(o,d,r):
    """distance along d to the ball of radius r round 0, nan if missed"""
    q=d@o;D=q*q-(o@o)+r*r;t=-q-np.sqrt(np.where(D>0,D,np.nan));return np.where(t>0,t,np.nan)
def carry(t,n):
    """old frame n as seen at path time t"""
    c=camera(pose(t),W,H);q=camera(pose(n/24),W,H);d=c.rays();S=d.shape;d=d.reshape(-1,3);f=np.linalg.norm(d,axis=1,keepdims=True);d=d/f;tm=hit(c.eye-MP,d,RM);te=hit(c.eye,d,RE+30)
    # beside a ball: the nearest point of the ray, so that nothing breaks at its edge
    nm=-(d@(c.eye-MP));am=np.linalg.norm(c.eye-MP+d*nm[:,None],axis=1);ne=-(d@c.eye);ae=np.linalg.norm(c.eye+d*ne[:,None],axis=1);te=np.where(np.isfinite(te),te,np.where((ne>0)&(ae<RE*1.4),ne,np.nan));tm=np.where(np.isfinite(tm),tm,np.where((nm>0)&(am<RM*1.012),nm,np.nan))
    X=np.where(np.isfinite(tm)[:,None],c.eye+d*np.nan_to_num(tm)[:,None]-q.eye,np.where(np.isfinite(te)[:,None],c.eye+d*np.nan_to_num(te)[:,None]-q.eye,d));v=X@q.R.T;x=W/2+v[:,0]/v[:,2]*q.f-.5;y=H/2-v[:,1]/v[:,2]*q.f-.5
    return cv2.remap(IMG(n),x.reshape(S[:2]).astype(np.float32),y.reshape(S[:2]).astype(np.float32),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
def IMG(n):
    k=('img',n)
    if k not in _m:
        for q in [q for q in _m if q[0]=='img' and abs(q[1]-n)>3]:del _m[q]
        _m[k]=cv2.imread(f'{OLD}/{n:05d}.jpg').astype(np.float32)
    return _m[k]
fine_=lambda i:float(np.abs(cv2.Laplacian(cv2.cvtColor(i.astype(np.float32),cv2.COLOR_BGR2GRAY),cv2.CV_32F)).mean())
def make(n):
    t=early(n/24);i=math.floor(t*24+1e-6);w=t*24-i
    if w<1e-3:return IMG(i).copy()
    o=carry(t,i)*(1-w)+carry(t,i+1)*w;hp=o-cv2.GaussianBlur(o,(0,0),.7);goal=fine_(IMG(i))*(1-w)+fine_(IMG(i+1))*w;s0,s1=fine_(o),fine_(np.clip(o+.5*hp,0,255));return np.clip(o+hp*min(max(.5*(goal-s0)/max(s1-s0,1e-6),0),1.),0,255)      # mixing softens a little: given back, so that every frame is equally sharp
if __name__=='__main__':
    t0=time.time()
    for n in range(math.ceil(FROM*24),math.floor(TO*24)+1):
        p=f'{NEW}/{n:05d}.jpg'
        if test:
            if not os.path.exists(p):continue
            i=make(n);j=cv2.imread(p).astype(np.float32);t=early(n/24);near=IMG(round(t*24));print(n,round(n/24,2),'path',round(t,3),'mix',round(t*24%1,2),'diff',np.abs(i-j).mean().round(2),'p99.9',np.percentile(np.abs(i-j),99.9).round(1),'(old nearest',np.abs(near-j).mean().round(2),') sharp',round(fine_(i),2),round(fine_(j),2),flush=True)
            if n in(2224,2440,2520):cv2.imwrite(C+f'/rt{n}.png',np.vstack([i,j]).round().astype(np.uint8))
        elif not os.path.exists(p):o=np.clip(make(n)+np.random.default_rng(n).uniform(-.5,.5,(H,W,1)),0,255).round().astype(np.uint8);cv2.imwrite(p+'.tmp.jpg',o,[1,95]);os.replace(p+'.tmp.jpg',p)
    print(round(time.time()-t0,1),'s')
