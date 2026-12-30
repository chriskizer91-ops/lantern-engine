"""closes the gaps between the four moments of a finished picture where the camera is fast. no picture has to be drawn again: we know for every point how far it moves between two moments, and smear it by just that much"""
from fly import *
class Flow:
    def __init__(s,W=1920,H=1080,moments=4,shutter=.5/24):
        s.W,s.H,s.d=W,H,shutter/moments;s.way=way();s.S=Stage(corridor(s.way));s.w=s.S.w;s.w.thing(3,*s.S.stair);s.w.commit();s.gw,s.gh=192,108;s.X,s.Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
    def field(s,T):
        """pixels that every point moves from one moment to the next"""
        a,b=cam(s.way,T-s.d/2,near=.015),cam(s.way,min(T+s.d/2,s.way.b-.002),near=.015);u,v=np.meshgrid((np.arange(s.gw)+.5)/s.gw*2-1,1-(np.arange(s.gh)+.5)/s.gh*2)
        e,X,Y,Z=[A(a[i:i+3],float) for i in(0,3,6,9)];tw=float(a[12]);D_=(Z+(u*tw)[...,None]*X+(v*tw*s.H/s.W)[...,None]*Y).reshape(-1,3);L=np.linalg.norm(D_,axis=1);z=s.w.probe(np.broadcast_to(e,D_.shape),D_/L[:,None])[:,6];z=np.where(z>0,z,40.);P=e+D_/L[:,None]*z[:,None]
        e,X,Y,Z=[A(b[i:i+3],float) for i in(0,3,6,9)];tw=float(b[12]);q=P-e;w=np.maximum(q@Z,.01);x=(q@X/w/tw+1)*s.W/2;y=s.H/2-q@Y/w/tw*s.W/2;x0=(u.ravel()+1)*s.W/2;y0=(1-v.ravel())*s.H/2;F=np.stack([x-x0,y-y0],1).reshape(s.gh,s.gw,2).astype(np.float32);n=np.linalg.norm(F,axis=2,keepdims=True);F*=np.minimum(1,26/np.maximum(n,1e-6));F=cv2.GaussianBlur(cv2.medianBlur(F,3),(0,0),.9);return cv2.resize(F,(s.W,s.H),interpolation=cv2.INTER_LINEAR)
    def words(s,T):
        """where words stand: they are left alone"""
        g=np.zeros((s.H//2,s.W//2,3),np.uint8);q=put_words(g,cam(s.way,T,near=.015),T);return None if q is g else cv2.resize(cv2.GaussianBlur(np.clip(cv2.dilate(q.max(2),np.ones((9,9),np.uint8)).astype(np.float32)/90,0,1),(0,0),4),(s.W,s.H))[...,None]
    def close(s,g,T):
        F=s.field(T);m=float(np.percentile(np.linalg.norm(F[::12,::12],axis=2),97))
        if m<1.1:return g,m
        n=int(np.clip(math.ceil(m/1.3),2,14));x=g.astype(np.float32);acc=np.zeros_like(x)
        for j in range(n):k=(j+.5)/n-.5;acc+=cv2.remap(x,s.X+F[...,0]*k,s.Y+F[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        acc/=n;w=s.words(T)
        if w is not None:acc=acc*(1-w)+x*w
        return np.clip(acc+.5,0,255).astype(np.uint8),m
