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
    def moth(s,T):
        """the moth has its own movement: how far each of its points goes from one moment to the next, and where it is seen"""
        W,H,q=s.W,s.H,4;h,w=H//q,W//q;acc=np.zeros((h,w,3),np.float32)
        def at(t):
            a=s.S.moth_at(t)
            if not a:return None
            c=cam(s.way,min(t,s.way.b-.002),near=.015);e,X,Y,Z=[A(c[i:i+3],float) for i in(0,3,6,9)];tw=float(c[12]);p=a[0][:,:3]-e;z=p@Z;zz=np.maximum(z,.02);return np.stack([(p@X/zz/tw+1)*W/2,H/2-p@Y/zz/tw*W/2],1),z,a[1]
        for k in range(12):
            t=T+4*s.d*((k+.5)/12-.5);a,b=at(t-s.d/2),at(t+s.d/2)
            if a is None or b is None:continue
            m=(a[0]+b[0])/2;v=b[0]-a[0];f=a[2];c=np.concatenate([m[f].mean(1),m]);u=np.concatenate([v[f].mean(1),v]);z=np.concatenate([a[1][f].min(1),a[1]]);ok=(z>.02)&(c[:,0]>=0)&(c[:,0]<W)&(c[:,1]>=0)&(c[:,1]<H);c,u=c[ok],u[ok];i=(c[:,1]//q).astype(int)*w+(c[:,0]//q).astype(int);n=np.minimum(np.bincount(i,minlength=h*w),6)/np.maximum(np.bincount(i,minlength=h*w),1)
            for j in(0,1):acc[...,j]+=(np.bincount(i,u[:,j],h*w)*n).reshape(h,w)
            acc[...,2]+=(np.bincount(i,minlength=h*w)*n).reshape(h,w)
        if acc[...,2].sum()<30:return None
        big=cv2.dilate((acc[...,2]>0).astype(np.uint8),np.ones((9,9),np.uint8));k=cv2.GaussianBlur(big.astype(np.float32),(0,0),2.2);o=cv2.GaussianBlur(acc,(0,0),2.5)+1e-3*cv2.GaussianBlur(acc,(0,0),9);F=o[...,:2]/(o[...,2:]+1e-9);n=np.linalg.norm(F,axis=2,keepdims=True);F*=np.minimum(1,34/np.maximum(n,1e-6));return cv2.resize(F.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR),cv2.resize(k,(W,H),interpolation=cv2.INTER_LINEAR)[...,None],float(np.percentile(n[big>0],97))
    WEB=None
    def web(s,T):
        """the spider's web beside the crystal: threads too thin for the coarse look above. its points were found once, on picture 616, and go their own way"""
        W,H,q=s.W,s.H,4;h,w=H//q,W//q;pr=lambda c:(A(c[:3],float),A(c[3:6],float),A(c[6:9],float),A(c[9:12],float),float(c[12]))
        if s.WEB is None:
            e,X,Y,Z,tw=pr(cam(s.way,616/24,near=.015));x,y=np.meshgrid(np.arange(1540,2140,1.5),np.arange(400,1200,1.5));D_=(Z+((x/W*2-1)*tw)[...,None]*X+((1-y/H*2)*tw*H/W)[...,None]*Y).reshape(-1,3);L=np.linalg.norm(D_,axis=1);z=s.w.probe(np.broadcast_to(e,D_.shape),D_/L[:,None])[:,6]/L;k=(z>1.2)&(z<1.9);s.WEB=e+D_[k]*z[k][:,None]
        a=[]
        for t in(T-s.d/2,T+s.d/2):e,X,Y,Z,tw=pr(cam(s.way,t,near=.015));p=s.WEB-e;z=np.maximum(p@Z,.02);a.append((np.stack([(p@X/z/tw+1)*W/2,H/2-p@Y/z/tw*W/2],1),p@Z))
        m=(a[0][0]+a[1][0])/2;v=a[1][0]-a[0][0];ok=(a[0][1]>.05)&(m[:,0]>=0)&(m[:,0]<W)&(m[:,1]>=0)&(m[:,1]<H)
        if ok.sum()<40:return None
        i=(m[ok,1]//q).astype(int)*w+(m[ok,0]//q).astype(int);acc=np.stack([np.bincount(i,b,h*w) for b in(v[ok,0],v[ok,1],np.ones(ok.sum()))],1).reshape(h,w,3).astype(np.float32);k=cv2.GaussianBlur(cv2.dilate((acc[...,2]>0).astype(np.uint8),np.ones((7,7),np.uint8)).astype(np.float32),(0,0),1.6);o=cv2.GaussianBlur(acc,(0,0),3)+1e-3*cv2.GaussianBlur(acc,(0,0),12);F=o[...,:2]/(o[...,2:]+1e-9);j=float(ss(585,597,T*24)*(1-ss(628,640,T*24)))
        return cv2.resize(F.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR),cv2.resize(k,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*j,float(np.percentile(np.linalg.norm(v[ok],axis=1),95))
    def words(s,T):
        """where words stand: they are left alone"""
        g=np.zeros((s.H//2,s.W//2,3),np.uint8);q=put_words(g,cam(s.way,T,near=.015),T);return None if q is g else cv2.resize(cv2.GaussianBlur(np.clip(cv2.dilate(q.max(2),np.ones((9,9),np.uint8)).astype(np.float32)/90,0,1),(0,0),4),(s.W,s.H))[...,None]
    def close(s,g,T):
        F=s.field(T);m=float(np.percentile(np.linalg.norm(F[::12,::12],axis=2),97))
        if 585<T*24<640:
            q=s.web(T)
            if q:F=F*(1-q[1])+q[0]*q[1];m=max(m,q[2])
        q=s.moth(T)
        if q:F=F*(1-q[1])+q[0]*q[1];m=max(m,q[2])
        if m<1.1:return g,m
        n=int(np.clip(math.ceil(m/1.3),2,22));x=g.astype(np.float32);acc=np.zeros_like(x)
        for j in range(n):k=(j+.5)/n-.5;acc+=cv2.remap(x,s.X+F[...,0]*k,s.Y+F[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        acc/=n;w=s.words(T)
        if w is not None:acc=acc*(1-w)+x*w
        return np.clip(acc+.5,0,255).astype(np.uint8),m
