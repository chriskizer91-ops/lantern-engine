"""the frames of P8 from the first lenses of the eye to the end, full size: out of the key pictures of full.py. light(T) → linear light, film.W wide.
   Every key knows for each of its points where it lies in the world; it is carried to where the lens of the moment sees that place, and up to four neighbours in time are laid over each other with weights that change smoothly.
   Behind everything lies its own picture of the far wood, so hair, feelers and petals have true soft edges at all times"""
import garden as GA,move as MV,glob,cv2,os,math,numpy as np,kit
from garden import *;from read8 import read
KD=os.environ.get('KEYS8',HERE+'/data/parts/P8/K1')+'/';BD=os.environ.get('BACK8',HERE+'/data/parts/P8/back')+'/'
GA.plantD=MV.plantD;GA.dropD=MV.dropD                                                                               # one and the same movement everywhere
EL=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,2*n+1))
class K8:
    """one key: light and cover, place of every point, thing"""
    def __init__(s,f,kind,n):
        d=f if isinstance(f,dict) else read(f);s.kind,s.n,s.T=kind,n,n/24;s.c=c=cam(s.T);X=d['X'];s.h_,s.w=X.shape;s.img=np.dstack([d['I'],d['A']]).astype(np.float32);z=d['Z'];moth=np.isin(X,(1,2,3,4,5,6,7,8))
        if (X>0).any():
            # where a thin thing covers a point only in part, or the lens has spread it, the pinhole saw nothing: such a point goes with its nearest neighbour
            dist,lab=cv2.distanceTransformWithLabels((X==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);on=np.flatnonzero(X.ravel()>0);src=np.zeros(lab.max()+1,np.int64);src[lab.ravel()[on]]=on;q=src[lab];X=np.where(X==0,X.ravel()[q],X);z=np.where(dist>0,z.ravel()[q],z);far=np.clip(dist/14.,0,1).astype(np.float32);zs=cv2.GaussianBlur(z,(0,0),7);z=z*(1-far)+zs*far
        k=max(1,round(s.w/960));zm=cv2.medianBlur(z.astype(np.float32),5);z=np.where(moth,zm,z).astype(np.float32);zn=cv2.erode(z,EL(k));grew=zn<z-.35;s.near=zn;X=_thing(X,z,zn,k) if grew.any() else X;z=zn                      # the nearer thing takes its soft rim with it
        s.X=X;s.dirty=1-.96*np.clip(cv2.GaussianBlur((cv2.erode(z,EL(k+1))<z-1.2).astype(np.float32),(0,0),.8)*1.5,0,1);r=rays(c,s.w,s.h_,PAD);zp=np.pad(z,PAD,'edge')+c['d'];s.zc=zp;s.P=c['eye']+r*zp[...,None];s.Xp=np.pad(X,PAD,'edge');s.m={}
        b=lambda m,sg:cv2.GaussianBlur(m.astype(np.float32),(0,0),sg)[...,None];x=s.Xp
        for nm,ids,sg in(('near',(2,),1.),('far',(8,),1.),('wool',(1,6),1.5),('wing',(3,),1.5),('step',(7,),1.),('plant',(10,11),1.5),('drop',(11,),.8),('moth',(1,2,3,4,5,6,8),1.)):
            m=np.isin(x,ids)
            if m.any():s.m[nm]=b(m,sg)
        u,v=(np.arange(s.w)+.5)/s.w,(np.arange(s.h_)+.5)/s.h_;f=lambda q,e:np.clip(np.minimum(q,1-q)/e,0,1);m=np.minimum(f(u,.09)[None],f(v,.18)[:,None]);s.edge=(m*m*(3-2*m)+1e-5).astype(np.float32)
    def moved(s,T):
        """how far every place has gone since the key was drawn (the key was drawn with moth, feelers and drop as they stood at its own moment)"""
        D=np.zeros_like(s.P);m=s.m;P=s.P;t=s.T
        if 'near' in m:D+=m['near']*(MV.feelerD(P,T,0)-MV.feelerD(P,t,0))
        if 'far' in m:D+=m['far']*(MV.feelerD(P,T,1)-MV.feelerD(P,t,1))
        if 'wool' in m:D+=m['wool']*MV.woolD(P,T)
        if 'wing' in m:D+=m['wing']*MV.wingD(P,T)
        if 'moth' in m:D+=m['moth']*(MV.breathD(T)-MV.breathD(t))
        if 'step' in m:D+=m['step']*(foot(h(T))-foot(h(t)))
        if 'plant' in m and T>TLIFT-.7:D+=m['plant']*MV.plantD(P,T)
        if 'drop' in m and max(T,t)>TLIFT:D+=m['drop']*(MV.dropD(P,T)-MV.dropD(P,t))
        return D
@njit(cache=True)
def _thing(X,z,zn,n):
    """a point that was given the nearer thing's distance is that thing now"""
    h,w=X.shape;o=X.copy()
    for i in range(h):
        for j in range(w):
            if zn[i,j]<z[i,j]-.35:
                best=1e9
                for a in range(max(0,i-n),min(h,i+n+1)):
                    for b in range(max(0,j-n),min(w,j+n+1)):
                        d=abs(z[a,b]-zn[i,j])
                        if d<best:best=d;o[i,j]=X[a,b]
    return o
@njit(cache=True)
def _net(x,y,z,k0,U,V,Zb,Q,w,h,sc):
    """a net over all points of the key, drawn into the new picture: which place of the key does every point show, and how well (1; little where the net was torn or stretched between a near and a far thing)"""
    n,m=x.shape
    for i in range(n-1):
        for j in range(m-1):
            if max(x[i,j],x[i,j+1],x[i+1,j],x[i+1,j+1])<0 or min(x[i,j],x[i,j+1],x[i+1,j],x[i+1,j+1])>w or max(y[i,j],y[i,j+1],y[i+1,j],y[i+1,j+1])<0 or min(y[i,j],y[i,j+1],y[i+1,j],y[i+1,j+1])>h:continue
            for t in range(2):
                if t==0:a=(i,j);b=(i,j+1);c=(i+1,j)
                else:a=(i+1,j+1);b=(i+1,j);c=(i,j+1)
                xa,ya,xb,yb,xc,yc=x[a],y[a],x[b],y[b],x[c],y[c];x0=max(0,int(np.ceil(min(xa,xb,xc)-.5)));x1=min(w-1,int(np.floor(max(xa,xb,xc)-.5)));y0=max(0,int(np.ceil(min(ya,yb,yc)-.5)));y1=min(h-1,int(np.floor(max(ya,yb,yc)-.5)))
                if x1<x0 or y1<y0:continue
                d=(xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
                if d<1e-9:continue
                za,zb,zc=z[a],z[b],z[c];long=math.sqrt(max((xa-xb)**2+(ya-yb)**2,(xa-xc)**2+(ya-yc)**2,(xb-xc)**2+(yb-yc)**2))/(1.415*sc);q_=1. if long<1.35 else max(.004,1/long**5);tear=long>1.9 and max(k0[a],k0[b],k0[c])-min(k0[a],k0[b],k0[c])>1.
                if tear:fa=a if za>=zb and za>=zc else(b if zb>=zc else c)
                for q in range(y0,y1+1):
                    for p in range(x0,x1+1):
                        X=p+.5;Y=q+.5;l1=((X-xa)*(yc-ya)-(xc-xa)*(Y-ya))/d;l2=((xb-xa)*(Y-ya)-(X-xa)*(yb-ya))/d;l0=1-l1-l2
                        if l0<-1e-6 or l1<-1e-6 or l2<-1e-6:continue
                        zz=z[fa]*1.0005 if tear else l0*za+l1*zb+l2*zc
                        if zz<Zb[q,p]:
                            Zb[q,p]=zz;Q[q,p]=q_
                            if tear:U[q,p]=fa[1];V[q,p]=fa[0]
                            else:U[q,p]=l0*a[1]+l1*b[1]+l2*c[1];V[q,p]=l0*a[0]+l1*b[0]+l2*c[0]
def bring(k,c,T,w=W,h_=H,still=False):
    """key k as the lens c sees it → light and cover (4), how good, how much it counts at this place"""
    P=k.P if still else k.P+k.moved(T);R=frame_of(c);q=(P-c['eye'])@R.T;f=w/2/math.tan(math.radians(c['fov'])/2);z=q[...,2];zi=np.where(z>.05,z,1.);x=w/2+q[...,0]*f/zi;y=h_/2-q[...,1]*f/zi
    U=np.full((h_,w),-1e3,np.float32);V=U.copy();Z=np.full((h_,w),1e9,np.float32);Q=np.zeros((h_,w),np.float32);sc=w/k.w*k.c['h']/c['h'];_net(x,y,z,k.zc,U,V,Z,Q,w,h_,sc);U-=PAD;V-=PAD;ok=Q>0;m=1/sc;I=k.img
    if m>1.03:I=cv2.GaussianBlur(I,(0,0),.42*math.sqrt(m*m-1))
    o=cv2.remap(I,U,V,cv2.INTER_CUBIC if m<1.4 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);g=lambda a:cv2.remap(a,U,V,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);e=g(k.edge)*((U>-.5)&(U<k.w-.5)&(V>-.5)&(V<k.h_-.5));Q=cv2.GaussianBlur(np.minimum(Q,g(k.dirty.astype(np.float32))),(0,0),.8);np.maximum(o,0,out=o);return o,np.where(ok,Q*e+1e-7*(e>0),0).astype(np.float32)
# ---------------------------------------------------------------- which keys there are
def _list(kinds):
    L=sorted((int(f[-9:-4]),kinds.index(os.path.basename(f)[:-10]),os.path.basename(f)[:-10]) for k in kinds for f in glob.glob(f'{KD}{k}_[0-9]*.exr'));return [(n,k) for n,_,k in L]
KEEP={};LISTS={}
def key8(kind,n):
    if (kind,n) not in KEEP:
        while len(KEEP)>=int(os.environ.get('KEEP8',6)):KEEP.pop(next(iter(KEEP)))
        KEEP[kind,n]=K8(f'{KD}{kind}_{n:05d}.exr',kind,n)
    k=KEEP.pop((kind,n));KEEP[kind,n]=k;return k
def near(T,L):
    """→ [(key, weight)]: a smooth bell over the neighbours in time (a B-spline), so that sharpness and grain stay the same from frame to frame"""
    t=np.array([n/24 for n,_ in L],float)
    if len(L)==1:return [(L[0],1.)]
    d=np.diff(t);pos=np.arange(len(L),dtype=float)
    for i in np.flatnonzero(d<1e-6):t[i+1:]=np.where(t[i+1:]<=t[i],t[i]+1e-4,t[i+1:])
    x=float(np.interp(T,t,pos));o=[]
    for i in range(max(0,int(x)-2),min(len(L),int(x)+4)):
        u=abs(x-i);g=0. if u>=2 else (2-u)**3/6 if u>=1 else 2/3-u*u+u**3/2
        if g>1e-3:o.append((L[i],g))
    s=sum(g for _,g in o);return [(k,g/s) for k,g in o]
def layer(T,kinds,c=None):
    """moth and flower with a clear background → (h,w,4)"""
    kinds=tuple(kinds);L=LISTS.setdefault(kinds,_list(list(kinds)));c=c or cam(T);O=0;S=0
    for (n,kd),g in near(T,L):o,q=bring(key8(kd,n),c,T);O=O+o*(q*g)[...,None];S=S+q*g
    O=O/np.maximum(S,1e-12)[...,None];O[...,3]=np.clip(O[...,3],0,1);return O.astype(np.float32)
def lacking(T):
    """the pictures this moment needs that are not there yet"""
    import keylist as KL;o=[];hv=lambda k,n:os.path.exists(f'{KD}{k}_{n:05d}.exr')
    if T<247.36:o+=[(k,n) for (n,k),_ in near(min(T,247.2),[(n,'eye') for n in KL.EYE]+[(n,'whole') for n in KL.CLOSE+KL.WHOLE]) if not hv(k,n)]
    if T>247.08:
        o+=[('flower',n) for (n,_),_ in near(T,[(n,'flower') for n in KL.FLOWER+KL.FCLOSE]) if not hv('flower',n)];f=round(T*24)
        if f in KL.FLY:o+=[(k,f) for k in(('fly','shade') if T<249.75 else ('fly',)) if not hv(k,f)]
        if KL.DROP[0]<=f<=KL.DROP[-1]:o+=[('drop',n) for n in {f-f%2,f+f%2} if n in KL.DROP and not hv('drop',n)]
    return o
# ---------------------------------------------------------------- the far wood
BK={}
def back(T,c=None):
    """the wood behind, far out of focus: small pictures, enlarged; between two of them the picture grows about the middle as far things do"""
    if 'L' not in BK:BK['L']=sorted(int(f[-9:-4]) for f in glob.glob(BD+'back_[0-9]*.exr'))
    L=BK['L'];c=c or cam(T);x=T*24;i=int(np.clip(np.searchsorted(L,x)-1,0,len(L)-2));t=float(np.clip((x-L[i])/(L[i+1]-L[i]),0,1));o=0
    for n,g in((L[i],1-t),(L[i+1],t)):
        if g<=0:continue
        if n not in BK:
            while len(BK)>4:BK.pop(next(k for k in BK if k!='L'))
            BK[n]=read(f'{BD}back_{n:05d}.exr')['I']
        I=BK[n];hh,ww=I.shape[:2];ck=cam(n/24);r=rays(c,480,201);q=r.reshape(-1,3)@frame_of(ck).T;f=ww/2/math.tan(math.radians(ck['fov'])/2);u=(ww/2+q[:,0]/q[:,2]*f-.5).reshape(201,480).astype(np.float32);v=(hh/2-q[:,1]/q[:,2]*f-.5).reshape(201,480).astype(np.float32);o=o+g*cv2.remap(I,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return np.maximum(cv2.resize(o.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),0)
# ---------------------------------------------------------------- the lens while the shutter is open
SHUTTER=.42
def smear(I,T):
    """the picture grows smaller or larger while the shutter is open: things near the edge draw a short way"""
    c=cam(T);X,Y=W/2,H/2;R=frame_of(c);A=[]
    for t in(T-SHUTTER/48,T+SHUTTER/48):
        q=cam(t) if legof(t)==legof(T) else None
        if q is None:return I
        s=c['h']/q['h'];d=R@(q['to']-c['to'])*H/q['h'];A.append((s,-d[0],d[1]))
    far=max(math.hypot(X*(s-1)+math.copysign(a,s-1),Y*(s-1)+math.copysign(b,s-1)) for s,a,b in A);n=min(14,int(math.ceil(far/1.3)))
    if far<.8:return I
    n=max(n,2);o=0
    for u in np.linspace(-1,1,2*n+1)[1::2]:
        s0,a,b=A[0] if u<0 else A[1];w=abs(u);s=1+(s0-1)*w;M=np.float32([[s,0,X*(1-s)+a*w-.5+.5*s],[0,s,Y*(1-s)+b*w-.5+.5*s]]);o=o+cv2.warpAffine(I,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)/n
    return o.astype(np.float32)
def beads():
    """which of the moth's beads hang on a feeler: read off the key pictures"""
    f=K_+'beads.npy'
    if os.path.exists(f):return np.load(f)
    w=np.full(len(Q),-1)
    for n,kd in _list(['eye','whole']):
        if not(5630<=n<=5760):continue
        k=key8(kd,n);c=k.c;P=Q+MV.breathD(k.T)
        for tr in(1,2,0):                                                                                            # its place depends a little on what it hangs on: try the feelers first
            X_=P+(MV.feelerD(Q,k.T,tr-1) if tr else 0);q=(X_-c['eye'])@frame_of(c).T;ff=k.w/2/math.tan(math.radians(c['fov'])/2);x=(k.w/2+q[:,0]/q[:,2]*ff).astype(int);y=(k.h_/2-q[:,1]/q[:,2]*ff).astype(int);ok=MO&(w<0)&(x>=0)&(x<k.w)&(y>=0)&(y<k.h_);i=np.flatnonzero(ok);t=k.X[y[i],x[i]];z=k.zc[y[i]+PAD,x[i]+PAD];nearby=np.abs(z-q[i,2])<.6
            if tr:w[i[(t=={1:2,2:8}[tr])&nearby]]=tr
            else:w[i]=0
    w[w<0]=0;np.save(f,w);return w
# ---------------------------------------------------------------- everything together
def overB(F,T,c):return F[...,:3]+back(T,c)*(1-F[...,3:])
def light(T):
    c=cam(T);x=ss(*SWAP,T)
    if x<1 and GA.WHAT is None:GA.WHAT=beads()
    if x<1:F=layer(min(T,247.2),('eye','whole'),c);far=1-F[...,3];I=finish(beam(overB(F,T,c),far,c,T),far,c,min(legof(T),1),T)
    if x>0:J=air_borne(T,c);I=J if x>=1 else I*(1-x)+J*x
    I=falling(I,c,T);I=tiny(I,c,T);I=sunspark(I,c,T);return smear(I,T)
def air_borne(T,c):
    F=layer(T,('flower',),c);F=water(F,T,c);n=round(T*24);f=f'{KD}shade_{n:05d}.exr'
    if os.path.exists(f):F[...,:3]*=cv2.resize(read(f)['I'],(W,H),interpolation=cv2.INTER_CUBIC)
    far=1-F[...,3];I=finish(overB(F,T,c),far,c,2,T,0.);f=f'{KD}fly_{n:05d}.exr';k=1-ss(251.15,251.68,T)
    if os.path.exists(f) and k>0:
        d=read(f);x0,y0,_,_=d['at'];hh,ww=d['A'].shape;d['A'],d['I']=(lambda m:(d['A']*m,d['I']*m[...,None]))((1-GA.sm_((np.arange(x0,x0+ww)-1000*ZO/2)/(60*ZO/2))*(1-ss(248.5,248.7,T)))[None].astype(np.float32));s=I[y0:y0+hh,x0:x0+ww];s[:]=s*(1-k*np.clip(d['A'],0,1))[...,None]+k*np.maximum(d['I'],0)                                    # (for one frame a scrap of the far wing would show through a gap in the blossom: left out)
    return I
WT={}
def water(F,T,c):
    """from 253 on: the drop from its own pictures, one for every second frame"""
    if 'L' not in WT:WT['L']=sorted(int(f[-9:-4]) for f in glob.glob(KD+'drop_[0-9]*.exr'))
    L=WT['L'];x=T*24
    if not L or x<L[0]-.01 or x>L[-1]+6:return F
    i=int(np.clip(np.searchsorted(L,x+1e-6)-1,0,max(len(L)-2,0)));t=float(np.clip((x-L[i])/max(L[min(i+1,len(L)-1)]-L[i],1),0,1));O=0;S=0
    for n,g in((L[i],1-t),(L[min(i+1,len(L)-1)],t)):
        if g<=1e-6:continue
        if n not in WT:
            while len(WT)>4:WT.pop(next(k for k in WT if k!='L'))
            WT[n]=Cut(f'{KD}drop_{n:05d}.exr',n)
        o,q=bring(WT[n],c,T);O=O+o*(q*g)[...,None];S=S+q*g
    j=ss(L[0]/24,L[0]/24+.25,T);O=O/np.maximum(S,1e-9)[...,None];a=(np.clip(S,0,1)*j)[...,None];F[:]=F*(1-a)+O*a;F[...,3]=np.clip(F[...,3],0,1);return F
class Cut(K8):
    """a cut-out round the drop, as a key: the rest of the picture is not there"""
    def __init__(s,f,n):
        d=read(f);x0,y0,w,hh=d['at'];a,b=d['A'].shape;X=np.zeros((hh,w),np.uint8);Z=np.zeros((hh,w),np.float32);I=np.zeros((hh,w,4),np.float32);X[y0:y0+a,x0:x0+b]=d['X'];Z[y0:y0+a,x0:x0+b]=d['Z'];I[y0:y0+a,x0:x0+b,:3]=d['I'];I[y0:y0+a,x0:x0+b,3]=d['A'];super().__init__(dict(I=I[...,:3],A=I[...,3],Z=Z,X=X),'drop',n)
        # a soft oval round the water
        c=s.c;R=frame_of(c);q=R@(V(0,0,-.1)-c['eye']);ff=w/2/math.tan(math.radians(c['fov'])/2);cx,cy=w/2+q[0]/q[2]*ff,hh/2-q[1]/q[2]*ff;k=hh/c['h'];yy,xx=np.mgrid[0:hh,0:w];r=np.hypot((xx+.5-cx)/(2.45*k),(yy+.5-cy)/(2.75*k));s.edge=(1-GA.sm_((r-.86)/.14)).astype(np.float32)
if __name__=='__main__':
    for t in sys.argv[2:]:T=float(t);J=film.look(light(T),**look(T));cv2.imwrite(f'{sys.argv[1]}/w_{T:.2f}.png',J[...,::-1])
