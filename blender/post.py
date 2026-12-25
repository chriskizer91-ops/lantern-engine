import sys,json,numpy as np,cv2,OpenEXR,pyoidn
from pyoidn import denoise as _dn
_dn=_dn.denoise if hasattr(_dn,'denoise') else _dn
def load(p):
    f=OpenEXR.File(p,separate_channels=True);D={}
    for q in f.parts:
        for k,v in q.channels.items():D[k.split('ViewLayer.')[-1]]=np.nan_to_num(v.pixels.astype(np.float32),posinf=0,neginf=0)
    return D
def ch(D,n,c='RGB'):return np.ascontiguousarray(np.stack([D[n+'.'+q] for q in c],-1))
def get(name,W):
    J=json.load(open(f'out/{name}.json'));D=load(f'out/{name}_{W}.exr');alb=np.clip(ch(D,'Denoising Albedo'),0,1);nrm=ch(D,'Denoising Normal','XYZ');a2=_dn(alb,quality='high');n2=np.clip(_dn(np.clip(nrm*.5+.5,0,1),quality='high')*2-1,-1,1)
    L={g:_dn(np.clip(ch(D,'Combined_'+g),0,400),a2,np.ascontiguousarray(n2.astype(np.float32)),hdr=True,clean_aux=True,quality='high') for g in J['groups'] if 'Combined_'+g+'.R' in D}
    return J,D,L,a2,n2
def aces(x):
    M1=np.array([[.59719,.35458,.04823],[.07600,.90834,.01566],[.02840,.13383,.83777]]);M2=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]]);v=x@M1.T;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081);return np.clip(v@M2.T,0,1)
def show(J,D,L,I,ex=1.,night=1.,bloom=True):
    al=D['Combined.A'][...,None];c=sum(L[g]*I.get(g,0) for g in L);H,W=al.shape[:2];y=np.linspace(1,0,H)[:,None,None];sky=(np.array([.010,.020,.060])*(1-y)+np.array([.030,.062,.125])*0+np.array([.0022,.0055,.020])*y*1.)*1.2;yy=np.linspace(0,1,H)[:,None,None];sky=np.array([.0035,.008,.028])*(1-yy*1.4).clip(0)+np.array([.018,.035,.075])*np.clip(yy*1.9,0,1);c=c+sky*(1-al)*night
    c=c*ex
    if bloom:
        b=np.zeros_like(c)
        for s,w in((4,.05),(14,.05),(45,.05)):b+=cv2.GaussianBlur(np.minimum(c,12).astype(np.float32),(0,0),s*W/1600)*w
        c=c+b
    c=aces(c);return (np.clip(np.where(c<=.0031308,c*12.92,1.055*np.power(np.maximum(c,1e-8),1/2.4)-.055),0,1)*255).astype(np.uint8)[...,::-1]
if __name__=='__main__':
    n,W=sys.argv[1],int(sys.argv[2]);J,D,L,a,nn=get(n,W);print({g:round(float(np.percentile(L[g].max(-1),95)),4) for g in L});ex=float(sys.argv[3]) if len(sys.argv)>3 else 6
    A=show(J,D,L,{'night':1,'aur':1},ex);Bt=show(J,D,L,{g:1 for g in L},ex);cv2.imwrite(f'shots/{n}_{W}.jpg',np.hstack([A,Bt]) if W<1000 else Bt,[1,92])
