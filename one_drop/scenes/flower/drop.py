"""the shape of the drop, from its weight and its skin: the water settles on the real tip of the petal until nothing moves.
   (a soft-edged surface on a grid that shrinks its area against gravity with the amount of water held fixed). python3 drop.py [microlitres]
   → data/flower/drop.npz: v, f (mm), n"""
import sys,pickle,numpy as np,math,time;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H+'/scenes/flower']
from numba import njit,prange
from scipy.spatial import cKDTree
from scipy.ndimage import zoom,gaussian_filter
from skimage.measure import marching_cubes
import os;D=H+'/data/flower';VOL=float(sys.argv[1]) if len(sys.argv)>1 else 24.;KV=dict(x.split('=') for x in sys.argv if '=' in x);WALL=float(KV.get('wall',.65))     # .65: the petal meets the water at about 64 degrees (.75: 47, .5: 90)
B=9810e-6/.072*1.                                                                              # weight against skin, 1/mm² (72 mN/m)
P=pickle.load(open(D+('/plant.pkl' if os.path.exists(D+'/plant.pkl') and 'coarse' not in sys.argv else '/plant_c.pkl'),'rb'));pl=P['place'][0]
G=pl['lipP'];hh=pl['liph'];k=np.linalg.norm(G-pl['tip'],axis=-1)<8;r0,c0=np.where(k.any(1))[0][[0,-1]],np.where(k.any(0))[0][[0,-1]];G=G[r0[0]:r0[1]+1,c0[0]:c0[1]+1];hh=hh[r0[0]:r0[1]+1,c0[0]:c0[1]+1]
def finer(a,m):
    from scipy.interpolate import RectBivariateSpline as R
    y,x=np.arange(a.shape[0]),np.arange(a.shape[1]);yy,xx=np.linspace(0,y[-1],len(y)*m),np.linspace(0,x[-1],len(x)*m);f=lambda q:R(y,x,q,kx=1,ky=1)(yy,xx);return np.stack([f(a[...,i]) for i in range(3)],-1) if a.ndim==3 else f(a)
L=np.linalg.norm(np.diff(G,axis=0),axis=-1).max(),np.linalg.norm(np.diff(G,axis=1),axis=-1).max();m=max(1,int(max(L)/.03)+1);G=finer(G,m).reshape(-1,3);hh=finer(hh,m).reshape(-1)
lo=np.array([-3.1,-3.1,-2.7]);hi=np.array([3.1,3.1,3.4])
def solid(h):
    n=np.round((hi-lo)/h).astype(int);x=[lo[i]+(np.arange(n[i])+.5)*h for i in range(3)];X=np.stack(np.meshgrid(*x,indexing='ij'),-1);d,i=cKDTree(G).query(X.reshape(-1,3),distance_upper_bound=.6,workers=2);i=np.minimum(i,len(G)-1);return x,(np.where(np.isfinite(d),d,9)-np.maximum(hh[i],.02)).reshape(X.shape[:3])
@njit(parallel=True,fastmath=True,cache=True)
def step(f,o,S,z,h,eps,dt,V0,wall,B,iters):
    nx,ny,nz=f.shape;lam=0.
    for it in range(iters):
        a=0.;b=0.;vol=0.
        for i in prange(1,nx-1):
            for j in range(1,ny-1):
                for k in range(1,nz-1):
                    if S[i,j,k]:continue
                    p=f[i,j,k];l=(f[i-1,j,k]+f[i+1,j,k]+f[i,j-1,k]+f[i,j+1,k]+f[i,j,k-1]+f[i,j,k+1]-6*p)/(h*h);g=p*(1-p);r=eps*l-36*g*(1-2*p)/eps-B*z[k]*6*g;o[i,j,k]=r;a+=r;b+=6*g;vol+=p
        lam=(-a+(V0/h**3-vol)*2.)/b
        for i in prange(1,nx-1):
            for j in range(1,ny-1):
                for k in range(1,nz-1):
                    if S[i,j,k]:continue
                    p=f[i,j,k];q=p+dt*(o[i,j,k]+lam*6*p*(1-p));f[i,j,k]=min(max(q,1e-9),1-1e-9)
    return lam
f=None
for h,n in ((.12,60000),(.062,9000)) if 'quick' in sys.argv else ((.12,int(KV.get('n',3000))),) if 'rough' in sys.argv else ((.12,5000),(.075,6000),(.05,9000)):
    x,sd=solid(h);S=sd<0;X,Y,Z=np.meshgrid(*x,indexing='ij');eps=4.2*h
    if f is None:R=(3*VOL/4/np.pi)**(1/3);f=1/(1+np.exp(6*(np.sqrt(X**2+Y**2+(Z-1.1)**2)-R)/eps))
    else:
        psi=np.log(f/(1-f))*eo/6;psi[So]=-9;w=[(x[i]-xo[i][0])/ho for i in range(3)];from scipy.ndimage import map_coordinates
        # fill the petal's inside from its surroundings before moving to the finer grid
        k=~So;num=gaussian_filter(np.where(k,psi,0),1.2);den=gaussian_filter(k.astype(float),1.2);psi=np.where(k,psi,num/np.maximum(den,1e-6));f=1/(1+np.exp(-6*np.clip(map_coordinates(psi,np.stack(np.meshgrid(*w,indexing='ij')),order=1,mode='nearest'),-3,3)/eps))
    f[S]=WALL;o=np.zeros_like(f);t=time.time();lam=0
    for q in range(5):lam=step(f,o,S,x[2],h,eps,.8*h*h/(6*eps),VOL,WALL,B,n//5);zc=(f*(~S)*Z).sum()/(f*(~S)).sum();print(f'h {h} {q} centre {zc:.3f} volume {(f*(~S)).sum()*h**3:.2f} low {x[2][np.where((f>.5).any((0,1)))[0][0]]:.2f} wide {(f[:,:,:]>.5).any((1,2)).sum()*h:.2f} pressure {lam:.3f} {time.time()-t:.0f}s',flush=True)
    So,eo,xo,ho=S,eps,x,h
psi=np.log(f/(1-f))*eps/6
# carry the water surface smoothly through the petal, so that both meet in one clean line
near=sd<1.1*eps*.5;psi=np.clip(psi,-3*h*4,3*h*4);w=~near;u=np.where(w,psi,0)
for s in(1.2,2.,3.5,6.,10.):
    num=gaussian_filter(np.where(w,psi,0),s);den=gaussian_filter(w.astype(float),s);fill=(den>.05)&~w;psi=np.where(fill,num/np.maximum(den,1e-9),psi);w=w|fill
for _ in range(120):
    l=gaussian_filter(psi,1.);psi=np.where(near,l,psi)
T_=KV.get('tag','');np.savez(D+f'/drop_field{T_}.npz',psi=psi.astype(np.float32),sd=sd.astype(np.float32),x0=[x[i][0] for i in range(3)],h=h)
v,fa,nn,_=marching_cubes(gaussian_filter(psi,.7),0.);v=v*h+np.array([x[i][0] for i in range(3)])
np.savez(D+f'/drop_raw{T_}.npz',v=v,f=fa);
# the round belly of the drop is the middle of the film: the whole plant is moved so that it lies at (0,0,0)
z_=np.arange(v[:,2].min()+.3,v[:,2].max()-.3,.05);wd=[np.ptp(v[np.abs(v[:,2]-q)<h][:,:2],0).mean() for q in z_];zb=z_[int(np.argmax(wd))];b=v[np.abs(v[:,2]-zb)<h];off=[-float((b[:,0].min()+b[:,0].max())/2),-float((b[:,1].min()+b[:,1].max())/2),-float(zb)];import json;json.dump(off,open(D+f'/off{T_}.json','w'));print('off',np.round(off,3),'widest',max(wd).round(2),'tall',np.ptp(v[:,2]).round(2));print('mesh',len(v),v.min(0),v.max(0))
