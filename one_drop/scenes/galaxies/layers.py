"""take a real face-on galaxy apart: blue light with the dust taken off, and the dust. both relative to the galaxy's own smooth fall-off.
   data/galaxies/lay_<name>.npy (h,w,3) float16: blue light (1 = average at this radius), dust depth (blue), redness of the dedusted light"""
import sys,numpy as np,cv2
DD='/home/user/lantern-engine/one_drop/data/galaxies/';P='/home/user/lantern-engine/one_drop/data/galaxies/work/'
def smooth(a,w,s,k=8):
    h,ww=a.shape;q=lambda z:cv2.GaussianBlur(cv2.resize(z.astype(np.float32),(max(1,ww//k),max(1,h//k)),interpolation=cv2.INTER_AREA),(0,0),s/k);return cv2.resize(q(a*w)/np.maximum(q(w),1e-3),(ww,h),interpolation=cv2.INTER_LINEAR)
def envelope(l,ok):
    """the light as if the dark lanes were not there: at several sizes, fill narrow dips"""
    e=l.copy();s0=cv2.GaussianBlur(l,(0,0),1.5)
    for d in (9,17,33,61):
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d));m=cv2.medianBlur((np.clip((s0+3)/6,0,1)*255).astype(np.uint8),2*(d//4)+1).astype(np.float32)/255*6-3   # points do not count as light to fill from
        c=cv2.morphologyEx(np.minimum(s0,m+.15),cv2.MORPH_CLOSE,k);c=cv2.GaussianBlur(c,(0,0),d*.30);e=np.maximum(e,c)
    return e
def layers(n,sig=300,sky=None,wide=.35):
    o=np.load(DD+f'src_{n}.npy');h,w=o.shape[:2];ok=np.isfinite(o).all(-1);ok=cv2.erode(ok.astype(np.uint8),np.ones((9,9)))>0;yy,xx=np.mgrid[:h,:w];r=np.hypot(xx-w/2+.5,yy-h/2+.5);J=[]
    for j in (2,0):                       # blue, infrared
        a=np.where(ok,o[...,j],0).astype(np.float32);a=cv2.GaussianBlur(a,(0,0),.6)
        if sky is not None:a=a-sky[j]
        fl=np.percentile(a[ok],40)*.10;a=np.where(ok,np.maximum(a,fl*.3),fl);k=(r/12).astype(int);nb=k.max()+1;l=np.log(a);p=np.array([np.median(l[(k==i)&ok][::7]) if ((k==i)&ok).sum()>60 else np.nan for i in range(nb)]);g=np.isfinite(p);p=np.interp(np.arange(nb),np.arange(nb)[g],p[g]);p=np.convolve(np.pad(p,10,'edge'),np.ones(21)/21,'valid');l=l-np.interp(r/12-.5,np.arange(nb),p).astype(np.float32);l=np.where(ok,np.clip(l,-3,3),0);l-=(1-wide)*smooth(l,ok,sig);J.append(l)
    B,I=J;E=envelope(B,ok);T=np.maximum(E-B,0);T=np.maximum(T-.02,0);EI=envelope(I,ok);q=np.stack([np.exp(E),T,EI-E],-1);q[~ok]=np.nan;return q
if __name__=='__main__':
    for n in sys.argv[1:]:
        q=layers(n);np.save(DD+f'lay_{n}.npy',q.astype(np.float16));print(n,[np.nanpercentile(q[...,j],(5,25,50,75,95,99)).round(2) for j in(0,1,2)])
        s=900/q.shape[0];v=np.nan_to_num(q);a=np.clip(v[...,0]/6,0,1)**.5;b=np.clip(v[...,1]/1.2,0,1);rec=np.clip(.25*np.exp(-np.multiply.outer(v[...,1],[.45,.75,1.]))*(np.array([1,.8,.55])*.5+v[...,0:1]*np.array([.6,.75,.9])),0,1)**.5
        g=lambda z:cv2.resize((z*255).astype(np.uint8),None,fx=s,fy=s,interpolation=cv2.INTER_AREA);cv2.imwrite(P+f'lay_{n}.png',np.hstack([np.repeat(g(a)[...,None],3,2),np.repeat(g(b)[...,None],3,2),g(rec)[...,::-1]]))
