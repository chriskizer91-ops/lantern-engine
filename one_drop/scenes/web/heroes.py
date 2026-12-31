"""cut the large galaxies out of their photographs: sky and foreground stars away, linear light → data/web/heroes.npz and a sheet to choose from (data/web/ref/heroes.png)"""
import numpy as np,cv2,os;from scipy.ndimage import median_filter,label,find_objects
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../data/web');n=512;yy,xx=np.mgrid[:n,:n]-255.5;R=np.hypot(xx,yy)
def shape(t,nz):
    w=np.where(t>max(5*nz,.006*t[246:266,246:266].mean()),t,0).astype(np.float32);_,L=cv2.connectedComponents((w>0).astype(np.uint8));w=w*(L==L[255,255]);w=np.minimum(w,np.percentile(t[R<30],60));cx=cy=0;v=np.eye(2);e=np.ones(2)
    for _ in range(4):
        S=w.sum();X,Y=xx,yy;Q=np.array([[(w*X*X).sum(),(w*X*Y).sum()],[(w*X*Y).sum(),(w*Y*Y).sum()]])/S;e,v=np.linalg.eigh(Q);e=np.maximum(e,4.);u=X*v[0,1]+Y*v[1,1];k=(X*v[0,0]+Y*v[1,0])*np.sqrt(e[1]/e[0]);rr=np.hypot(u,k);w=w*(rr<3.*np.sqrt(e[1]))
    return rr,np.sqrt(e[1]),np.sqrt(e[0]/e[1])
def clean(a):
    a=np.stack([c-np.percentile(c[R>235],35) for c in a]).astype(np.float32);t=a.sum(0);nz=1.48*np.median(np.abs(t[R>235]-np.median(t[R>235])))+1e-9;rr,A,ba=shape(cv2.GaussianBlur(t,(0,0),3),nz/6)
    m=np.stack([median_filter(cv2.GaussianBlur(c,(0,0),.7),size=17) for c in a]);mt=np.maximum(m.sum(0),0);e=cv2.GaussianBlur(t,(0,0),.7)-mt
    red=(cv2.GaussianBlur(a[2],(0,0),1)+1e-9)/(cv2.GaussianBlur(np.maximum(a[0],0),(0,0),1)+nz*.3+1e-9);mr=(m[2]+1e-9)/(np.maximum(m[0],0)+nz*.3+1e-9)
    k=np.where(red>mr*.85,.55,1.6);hot=(e>k*mt+5*nz)&(R>14);out=rr>2.6*A;hot|=(e>.3*mt+4*nz)&out;hot=hot.astype(np.uint8);L,N=label(hot);g=np.zeros((n,n),np.uint8)
    for i,s in enumerate(find_objects(L),1):
        q=L[s]==i;pk=(e[s]*q).max()/(6*nz);cv2.circle(g,(int((s[1].start+s[1].stop)/2),int((s[0].start+s[0].stop)/2)),int(np.clip(2+1.6*np.log(max(pk,1)),2,14)+max(q.shape)/2),1,-1) if q.sum()<900 else g.__setitem__(s,g[s]|q.astype(np.uint8))
    hot=(g>0)&(R>10);w=(~hot).astype(np.float32);f=1/(1+np.exp((rr-3.6*A)/(.3*A)))*np.clip((250-R)/45,0,1);o=[]
    for c,md in zip(a,m):
        x=c.copy();fill=np.zeros_like(c);W=np.zeros_like(c)
        for s in(3,7,16):b=cv2.GaussianBlur(w,(0,0),s);v=cv2.GaussianBlur(np.minimum(c,md*1.6+3*nz)*w,(0,0),s)/np.maximum(b,1e-4);u=(W<.5)&(b>.18);fill[u]=v[u];W[u]=1
        x=np.where(hot,fill,x);far=np.clip((rr/A-1.7)/1.3,0,1);x=x*(1-far)+cv2.GaussianBlur(x,(0,0),9)*far;o.append(np.maximum(x,0)*f)      # far out only the smooth light: no noise
    g_,r_,z_=o;return np.stack([.55*z_+.45*r_,.75*r_+.25*g_,1.*g_],-1).astype(np.float32),A,ba,float(hot[rr<2*A].mean())
def show(o,s=256):q=cv2.resize(o,(s,s),interpolation=cv2.INTER_AREA);q=np.arcsinh(q/np.percentile(q,99.)*3)/np.arcsinh(12);return np.clip(q*255,0,255).astype(np.uint8)[...,::-1].copy()
if __name__=='__main__':
    z=np.load(D+'/heroes_raw.npz');O=[];K=[];I=[];S=[]
    for i,a in enumerate(z['A']):
        if not np.isfinite(a).all() or a.max()<=0:print('no photograph',z['name'][i]);continue
        try:o,A,ba,h=clean(a)
        except Exception as e:print(z['name'][i],e);continue
        o*=np.array([1/1.33,1.,1/.68],np.float32);o*=3/o.sum();O.append(o);K.append(i);S.append((A,ba));q=show(o);cv2.putText(q,f"{len(O)-1} {z['name'][i]} {z['kpc'][i]:.0f}kpc {h*100:.0f}%",(4,14),0,.42,(90,220,90),1);I.append(q)
    K=np.array(K);S=np.array(S);np.savez(D+'/heroes.npz',A=np.array(O,np.float32),kpc=z['kpc'][K],MK=z['MK'][K],T=z['T'][K],name=z['name'][K],size=S[:,0],ba=S[:,1])
    while len(I)%8:I.append(np.zeros((256,256,3),np.uint8))
    cv2.imwrite(D+'/ref/heroes.png',np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)]))
