"""big pieces of bark that never repeat, sewn together from scans of real bark (cut along the best seam, like a quilt).
   python3 barks.py            → data/woods/bark_<name>.npz: h height (0…1 around .5), c colour (linear), 1.5 mm a point"""
import cv2,numpy as np,os,sys
from numba import njit,prange
T='/home/user/lantern-engine/one_drop/data/woods/tex/';O='/home/user/lantern-engine/one_drop/data/woods/';MM=1.5
KN={};id_=lambda n,s:(n,s)
lin=lambda b:np.where(b<=.04045,b/12.92,((b+.055)/1.055)**2.4)
def source(n,scale,hp=.05):
    """scan n made scale times bigger, at MM millimetres a point: (h,w,5) height, r,g,b, light"""
    a=cv2.imread(T+n+'/Diffuse.jpg')[...,::-1].astype(np.float32)/255;d=cv2.imread(T+n+'/Displacement.jpg',0).astype(np.float32)/255;s=int(round(1000*scale/MM));s*=1
    W={'bark_willow_02':2.15}.get(n,1.);s=int(round(1000*scale*W/MM));a=cv2.resize(lin(a).astype(np.float32),(s,s),interpolation=cv2.INTER_AREA);d=cv2.resize(d,(s,s),interpolation=cv2.INTER_AREA)
    k=hp*1000/MM;pad=int(3*k);blur=lambda x,q:cv2.GaussianBlur(cv2.copyMakeBorder(x,pad,pad,pad,pad,cv2.BORDER_WRAP),(0,0),q)[pad:-pad,pad:-pad]
    h=d-blur(d,k);v=np.sqrt(blur(h*h,2*k));h=h/(v+.25*v.mean())*.16                                            # the same relief everywhere
    m=blur(a,.8*k);c=a/(m+1e-3);l=c.mean(-1,keepdims=True);c=np.clip(l+(c-l)*.55,.1,3.5);v2=np.sqrt(blur(((l-1)**2)[...,0],2*k))[...,None];c=1+(c-1)/(v2+.3*v2.mean())*.40;c=np.maximum(c,.12)          # the same contrast everywhere, no patches of colour
    kn=blur(np.maximum(cv2.GaussianBlur(d,(0,0),6)-cv2.GaussianBlur(d,(0,0),45)-.10,0),25);kn=np.clip(kn/(np.percentile(kn,99)+1e-6),0,1);KN[id_(n,scale)]=kn;h=h*(1-.8*np.clip(blur((h>.25).astype(np.float32),14)*2.2+kn*1.3,0,1))
    return np.dstack([h,c,c.mean(-1)]).astype(np.float32)
@njit(parallel=True,cache=True,fastmath=True)
def _cost(S,ys,xs,fl,Q,M,use):
    n=len(ys);o=np.zeros(n);H,W=M.shape;h,w=S.shape[:2]
    for i in prange(n):
        e=0.
        for y in range(0,H,3):
            for x in range(0,W,3):
                if M[y,x]>0:
                    sx=(xs[i]+(W-1-x if fl[i] else x))%w;sy=(ys[i]+y)%h
                    a=S[sy,sx,0]-Q[y,x,0];b=S[sy,sx,4]-Q[y,x,4];e+=a*a*9+b*b*4
        o[i]=e+use[i]
    return o
def seam(e,ax):
    """cheapest cut through the difference e; ax=0: from top to bottom. True on the new side"""
    e=e if ax==0 else e.T;h,w=e.shape;c=e.copy();b=np.zeros((h,w),int)
    for y in range(1,h):
        p=np.pad(c[y-1],1,constant_values=1e9);q=np.stack([p[:-2],p[1:-1],p[2:]]);j=q.argmin(0);b[y]=j-1;c[y]+=q[j,np.arange(w)]
    x=int(c[-1].argmin());m=np.zeros((h,w),bool)
    for y in range(h-1,-1,-1):m[y,x:]=True;x+=b[y,x] if y else 0
    return m if ax==0 else m.T
def quilt(src,wm,hm,seed,B=(330,180),V=(120,70),tries=1300,kn=None):
    r=np.random.default_rng(seed);W=int(wm*1000/MM);H=int(hm*1000/MM);bh,bw=B;ov,ow=V;ny=int(np.ceil((H-ov)/(bh-ov)))+2;nx=int(np.ceil((W-ow)/(bw-ow)));Q=np.zeros((ny*(bh-ov)+ov+bh,nx*(bw-ow)+ow,5),np.float32);used=[]
    for j in range(nx):                                                                       # strip after strip, each one shifted, so that no seam runs around the tree
        o=int(r.integers(0,bh-ov))
        for i in range(ny):
            y=i*(bh-ov)+o;x=j*(bw-ow);q=Q[y:y+bh,x:x+bw];M=np.zeros((bh,bw),np.float32)
            if i:M[:ov]=1
            if j:M[:,:ow]=1
            k=r.integers(len(src));S=src[k];ys=r.integers(0,S.shape[0],tries);xs=r.integers(0,S.shape[1],tries);fl=r.random(tries)<.5;use=np.zeros(tries)
            for(kk,a,b) in used[-14:]+used[-ny-5:-ny+5]:
                if kk==k:
                    dy=np.abs((ys-a+S.shape[0]//2)%S.shape[0]-S.shape[0]//2);dx=np.abs((xs-b+S.shape[1]//2)%S.shape[1]-S.shape[1]//2);use+=np.exp(-(dy/160)**2-(dx/110)**2)
            use=use*.5+5*kn[k][(ys+bh//2)%S.shape[0],(xs+bw//2)%S.shape[1]];e=_cost(S,ys,xs,fl,q,M,np.zeros(tries));e=e/(np.median(e)+1e-9)+use;c=np.argsort(e)[r.integers(2)];used.append((k,ys[c],xs[c]))
            iy=(ys[c]+np.arange(bh))%S.shape[0];ix=(xs[c]+(np.arange(bw)[::-1] if fl[c] else np.arange(bw)))%S.shape[1];P=S[iy][:,ix];m=np.ones((bh,bw),bool);d=9*(P[...,0]-q[...,0])**2+4*(P[...,4]-q[...,4])**2
            if j:m[:,:ow]&=seam(d[:,:ow],0)
            if i:m[:ov]&=seam(d[:ov],1)
            f=cv2.GaussianBlur(m.astype(np.float32),(0,0),3.)[...,None]
            if not i and not j:f[:]=1
            f=np.where(M[...,None]>0,f,1);q[:]=q*(1-f)+P*f
    Q=Q[bh:]
    return Q[:H,:W]
SETS=dict(tulip=([('bark_brown_02',1.5)],6.4,4.4,3),hemlock=([('bark_willow_02',1.0)],4.6,4.4,8),old=([('bark_brown_01',1.5)],5.2,4.4,21))
if __name__=='__main__':
    for n in(sys.argv[1:] or SETS):
        S,w,h,sd=SETS[n];src=[source(*s) for s in S];kb=[cv2.blur(KN[id_(*s)],(180,330),borderType=cv2.BORDER_REFLECT) for s in S];kb=[k/k.max() for k in kb];m=np.array([.105,.088,.070],np.float32)   # weathered grey brown
        if n=='hemlock':m=np.array([.115,.080,.062],np.float32)
        for s in src:g=s[...,1:4].mean((0,1));s[...,1:4]*=m/g*(.0+1);s[...,4]=s[...,1:4].mean(-1)/m.mean()
        Q=quilt(src,w,h,sd,kn=kb);np.savez(O+f'bark_{n}.npz',h=(Q[...,0]+.5).astype(np.float16),c=Q[...,1:4].astype(np.float16));print(n,Q.shape,Q[...,0].std())
        g=np.clip(Q[...,1:4]*4,0,1)**(1/2.2);d=np.clip(Q[...,0]+.5,0,1);cv2.imwrite(f'/tmp/claude-0/s/325160146313/scratchpad/v/q_{n}.jpg',cv2.resize(np.hstack([(g[...,::-1]*255),(d[...,None].repeat(3,2)*255)]).astype(np.uint8),None,fx=.23,fy=.23,interpolation=cv2.INTER_AREA))
