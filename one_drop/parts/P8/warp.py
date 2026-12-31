"""frames between the key pictures: every pixel of a key knows its place in the world; it is carried to where the lens of the moment sees that place. Things may move a little on the way (feelers, wool, the flower after the moth has gone)."""
from path import *;import cv2,os,kit
from numba import njit
from keysread import key,K_
W,H=film.W,film.H;OUTD=HERE+'/out/'
def frame_of(c):z=c['look'];x=np.cross(z,[0,0,1.]);x/=np.linalg.norm(x);return np.stack([x,np.cross(x,z),z])
PAD=16                                                                                                              # the net goes on a little beyond the edge of the key
def rays(c,w,h,p=0):
    f=w/2/math.tan(math.radians(c['fov'])/2);R=frame_of(c);X,Y=np.meshgrid(np.arange(-p,w+p)+.5-w/2,h/2-np.arange(-p,h+p)-.5);return (X[...,None]*R[0]+Y[...,None]*R[1])/f+R[2]                                      # length 1 along the line of sight
def _nearest(X,z,z1,n):
    """the thing whose edge was pushed outwards by z1 goes with it"""
    o=X.copy();moved=z1<z*.999
    if moved.any():
        i,j=np.where(moved);best=np.full(len(i),1e9,np.float32);h,w=X.shape
        for a in range(-n,n+1):
            for b in range(-n,n+1):q,r=np.clip(i+a,0,h-1),np.clip(j+b,0,w-1);d=np.abs(z[q,r]-z1[i,j]);k=d<best;best[k]=d[k];o[i[k],j[k]]=X[q[k],r[k]]
    return o
class Key:
    """light, place, thing. img may be finer than the maps of place"""
    def __init__(s,leg,Hh,P,X,img,wide=.22,rank=0.,grow=3):
        s.leg,s.h,s.l=leg,Hh,math.log(Hh);thread=(X==10)&(cv2.blur((X>0).astype(np.float32),(9,9))<.135);X=np.where(thread,0,X);              # spider silk is too thin to be carried: it stays with the wood behind
        c=camh(leg,Hh);s.c=c;h,w=X.shape;r=rays(c,w,h);R=frame_of(c);z=((P-c['eye'])@R[2]).astype(np.float32);far=(X==0)|(z<1);z[far]=0;zz=z.copy()
        # one ray per pixel gives a ragged edge: even it out, nearest thing first
        z[far]=1e7;z=np.where((X>0)&(X<8),cv2.medianBlur(z,5),z).astype(np.float32);EL=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,2*n+1));more=int(round(np.interp(math.log(Hh),[math.log(14.),math.log(60.)],[4,1])));grow=2 if Hh>50 else grow;z1=np.where(X==0,cv2.erode(z,EL(grow+more)),cv2.erode(z,EL(grow)));
        if np.isin(X,(1,2,3,6)).any():                                                                                  # an outline of hair is ragged in the map: even it out
            q=z1.astype(np.float32)
            for _ in range(5):q=cv2.medianBlur(q,5)
            z1=np.where(cv2.dilate(np.isin(X,(10,11,4)).astype(np.uint8),np.ones((17,17),np.uint8))>0,z1,q)
        X2=_nearest(X,z,z1,grow+more);z=z1;near=cv2.erode(z,EL(4));dirty=cv2.GaussianBlur(np.where(near<.985*z1,1.,0.).astype(np.float32),(0,0),1.)      # what lies close behind an edge still has some of the near thing in it: count it little
        z=np.pad(z,PAD,'edge');s.P=(c['eye']+rays(c,w,h,PAD)*z[...,None]).astype(np.float64);s.X=np.pad(X2,PAD,'edge');s.w,s.h_=w,h;s.img=np.ascontiguousarray(img.astype(np.float32));s.wide=wide;s.rank=rank
        u,v=(np.arange(w)+.5)/w,(np.arange(h)+.5)/h;e=.30;f=lambda q,e:np.clip(np.minimum(q,1-q)/e,0,1);m=np.minimum(f(u,e*.6)[None],f(v,e*1.2)[:,None]);s.edge=(m*m*(3-2*m)).astype(np.float32)+1e-5;s.clean=(1-.985*dirty).astype(np.float32);s.z0=z
@njit(cache=True)
def _raster(x,y,z,z0,U,V,Zb,Q,w,h,sc):
    """a net over all pixels of the key, drawn into the new picture: which place of the key does every pixel show"""
    n,m=x.shape
    for i in range(n-1):
        for j in range(m-1):
            for t in range(2):
                if t==0:a=(i,j);b=(i,j+1);c=(i+1,j)
                else:a=(i+1,j+1);b=(i+1,j);c=(i,j+1)
                za,zb,zc=z[a],z[b],z[c]
                if za<=0 or zb<=0 or zc<=0:continue
                xa,ya,xb,yb,xc,yc=x[a],y[a],x[b],y[b],x[c],y[c];x0=max(0,int(np.ceil(min(xa,xb,xc)-.5)));x1=min(w-1,int(np.floor(max(xa,xb,xc)-.5)));y0=max(0,int(np.ceil(min(ya,yb,yc)-.5)));y1=min(h-1,int(np.floor(max(ya,yb,yc)-.5)))
                if x1<x0 or y1<y0:continue
                d=(xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
                if abs(d)<1e-9 or d<0:continue
                k0,k1,k2=z0[a],z0[b],z0[c];cut=min(k0,k1,k2)<.985*max(k0,k1,k2) and max((xa-xb)**2+(ya-yb)**2,(xa-xc)**2+(ya-yc)**2,(xb-xc)**2+(yb-yc)**2)>(2.3*sc)**2;fa=a if k0>=k1 and k0>=k2 else(b if k1>=k2 else c)       # between a near and a far thing: the far one goes on behind, and counts for little
                for q in range(y0,y1+1):
                    for p in range(x0,x1+1):
                        X=p+.5;Y=q+.5;l1=((X-xa)*(yc-ya)-(xc-xa)*(Y-ya))/d;l2=((xb-xa)*(Y-ya)-(X-xa)*(yb-ya))/d;l0=1-l1-l2
                        if l0<-1e-6 or l1<-1e-6 or l2<-1e-6:continue
                        zz=l0*za+l1*zb+l2*zc
                        if cut:
                            zz=z[fa]*1.001
                            if zz<Zb[q,p]:Zb[q,p]=zz;U[q,p]=fa[1];V[q,p]=fa[0];Q[q,p]=.0005
                        elif zz<Zb[q,p]:Zb[q,p]=zz;U[q,p]=l0*a[1]+l1*b[1]+l2*c[1];V[q,p]=l0*a[0]+l1*b[0]+l2*c[0];Q[q,p]=1.
def carry(k,c,D=None,w=W,h=H):
    """key k as the camera c sees it. D: how far every place of the key has moved (mm). → light, cover 0…1, distance"""
    P=k.P if D is None else k.P+D;R=frame_of(c);q=(P-c['eye'])@R.T;f=w/2/math.tan(math.radians(c['fov'])/2);z=q[...,2];zi=np.where(z>.05,z,1.);x=w/2+q[...,0]*f/zi;y=h/2-q[...,1]*f/zi;z=np.where(z>.05,z,-1.)
    U=np.full((h,w),-1e3,np.float32);V=U.copy();Z=np.full((h,w),1e9,np.float32);Q=np.zeros((h,w),np.float32);_raster(x,y,z,k.z0.astype(np.float64),U,V,Z,Q,w,h,w/k.w*k.h/c['h']);ok=U>-1;U-=PAD;V-=PAD;s=k.img.shape[1]/k.w;I=k.img
    gx=.5*(np.abs(np.diff(U[:,::1],axis=1))[ok[:,1:]&ok[:,:-1]]);m=float(np.median(gx))*2*s if len(gx) else 1.                                             # how many pixels of the key fall on one of the frame
    if m>1.05:I=cv2.GaussianBlur(I,(0,0),.42*math.sqrt(m*m-1));
    o=cv2.remap(I,(U+.5)*s-.5,(V+.5)*s-.5,cv2.INTER_CUBIC if m<1.4 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);np.maximum(o,0,out=o);e=cv2.remap(k.edge,U,V,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);cl=cv2.remap(k.clean,U,V,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);Q=np.minimum(cv2.GaussianBlur(cv2.erode(Q,np.ones((3,3),np.uint8)),(0,0),1.6),1)*cl;return o,np.where(ok,e,0),np.where(ok,np.maximum(Q,.0005),0),Z,((U+.5)/k.w,(V+.5)/k.h_)
