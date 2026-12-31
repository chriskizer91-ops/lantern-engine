"""cut the real galaxies out of their photographs: sky and foreground stars away, linear light, three filters → red green blue. data/web/sprites.npz"""
import numpy as np,cv2,os
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../data/web')
def clean(a):
    """a (3,128,128) g r z → rgb linear (128,128,3) or None"""
    n=128;yy,xx=np.mgrid[:n,:n]-63.5;R=np.hypot(xx,yy);o=[]
    for c in a:
        ring=c[(R>56)];s=np.percentile(ring,30);o.append(c-s)
    a=np.stack(o);sm=np.stack([cv2.GaussianBlur(c,(0,0),1.2) for c in a]);t=sm.sum(0)
    if min(sm[i][60:68,60:68].mean() for i in range(3))<=0:return None
    q=[sm[i][58:70,58:70].mean() for i in range(3)];
    if not(1.02<q[1]/q[0]<4.5 and .75<q[2]/q[1]<2.6):return None
    # a stripe or a hole near the middle?
    core=a[:,34:94,34:94]
    if (core==core[0,0,0]).mean()>.02:return None
    # shape from moments of the light in the middle, twice
    nz=1.48*np.median(np.abs(t[R>56]-np.median(t[R>56])))+1e-9;w=np.where(t>max(6*nz,.01*t[60:68,60:68].mean()),t,0);_,L=cv2.connectedComponents((w>0).astype(np.uint8));w=w*(L==L[63,63]);w=np.minimum(w,.25*t[60:68,60:68].max())
    for _ in range(3):
        S=w.sum();cx,cy=(w*xx).sum()/S,(w*yy).sum()/S;X,Y=xx-cx,yy-cy;Q=np.array([[(w*X*X).sum(),(w*X*Y).sum()],[(w*X*Y).sum(),(w*Y*Y).sum()]])/S;e,v=np.linalg.eigh(Q);e=np.maximum(e,1.5);ab=np.sqrt(e[1]/e[0]);u=(X*v[0,1]+Y*v[1,1]);k=(X*v[0,0]+Y*v[1,0])*ab;rr=np.hypot(u,k);w=w*(rr<3.2*np.sqrt(e[1]))
    if np.hypot(cx,cy)>9:return None
    a_=np.sqrt(e[1]);b=np.minimum((rr/1.5).astype(int),110);out=[];hot=np.zeros((n,n),bool);P=[]
    for c in a:
        med=np.array([np.median(c[b==i]) if (b==i).sum()>6 else 0 for i in range(111)]);med=np.minimum.accumulate(np.maximum(cv2.GaussianBlur(med[None].astype(np.float32),(0,0),1)[0],0));P.append(med[b]);nn=1.48*np.median(np.abs(c[R>50]-np.median(c[R>50])));hot|=(c>P[-1]*2.6+5*nn)&(rr>1.5*a_+2)
    hot=cv2.dilate(hot.astype(np.uint8),np.ones((3,3),np.uint8))>0
    if (hot&(rr<2.6*a_)).sum()>.12*(rr<2.6*a_).sum():return None
    f=1/(1+np.exp((rr-4.2*a_)/(.35*a_)))*np.clip((62-R)/10,0,1)
    for c,p in zip(a,P):c=np.where(hot,p,c);z=np.clip((rr/a_-2.2)/1.2,0,1);out.append((c*(1-z)+p*z)*f)        # far out only the smooth average: no noise
    g,r,z=[np.maximum(c,0) for c in out];return np.stack([.55*z+.45*r,.75*r+.25*g,1.0*g],-1).astype(np.float32),a_,1/ab
def main():
    z=np.load(D+'/sprites_raw.npz');A=z['A'];O=[];K=[];S=[]
    for i,a in enumerate(A):
        if np.isnan(a).any() or a.max()<=0:continue
        c=clean(a)
        if c is None:continue
        O.append(c[0]);K.append(i);S.append((c[1],c[2]))
    O=np.array(O);K=np.array(K);S=np.array(S);wb=np.median([o.sum((0,1))/o.sum((0,1))[1] for o in O],0);print(len(O),'of',len(A),'balance',wb)
    O*=np.array([1/1.33,1.,1/.68],np.float32);fl=O.sum((1,2,3));O/=fl[:,None,None,None];np.savez(D+'/sprites.npz',A=O.astype(np.float32),kpc=z['kpc'][K],T=z['T'][K],MK=z['MK'][K],size=S[:,0],ba=S[:,1],i=z['i'][K],name=z['name'][K]);I=[]
    for o in O[np.random.default_rng(0).permutation(len(O))[:180]]:
        q=o*np.array([1,1.,1.])/np.percentile(o,99.2);q=np.arcsinh(q*2.5)/np.arcsinh(16);I.append(np.clip(q*255,0,255).astype(np.uint8)[...,::-1])
    cv2.imwrite(D+'/ref/sprites2.jpg',np.vstack([np.hstack(I[i:i+18]) for i in range(0,len(I)//18*18,18)]))
main()
