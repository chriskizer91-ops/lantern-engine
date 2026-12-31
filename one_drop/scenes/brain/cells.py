"""real nerve cells → little patches of skin: place (µm), outward direction, area (µm²), how thick the cell is there (µm), how far along"""
import sys,os;sys.path.insert(0,'/home/user/lantern-engine/one_drop/scenes/brain')
from get import *
from numba import njit,prange
from scipy.spatial import cKDTree
os.makedirs(D+'/skin',exist_ok=True)
@njit(cache=True)
def _vn(V,F):
    N=np.zeros_like(V);A=np.zeros(len(F),np.float32)
    for i in range(len(F)):
        a,b,c=F[i];x=V[b]-V[a];y=V[c]-V[a];n=np.array([x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]],np.float32);A[i]=.5*np.sqrt((n**2).sum())
        for j in F[i]:N[j]+=n
    for i in range(len(N)):N[i]/=np.sqrt((N[i]**2).sum())+1e-12
    return N,A
@njit(cache=True)
def _smooth(V,F,it,lam,mu):
    n=len(V);c=np.zeros(n,np.float32)
    for f in F:
        for a in range(3):c[f[a]]+=2
    for k in range(it*2):
        S=np.zeros_like(V)
        for f in F:
            for a in range(3):S[f[a]]+=V[f[(a+1)%3]]+V[f[(a+2)%3]]
        g=lam if k%2==0 else mu
        for i in range(n):
            if c[i]>0:V[i]+=g*(S[i]/c[i]-V[i])
    return V
@njit(cache=True)
def _sample(V,N,F,A,s,seed):
    np.random.seed(seed);k=np.zeros(len(F)+1,np.int64);s2=s*s;m=np.random.random()
    for i in range(len(F)):m+=A[i]/s2;k[i+1]=int(m)
    n=k[-1];P=np.zeros((n,3),np.float32);Q=np.zeros((n,3),np.int8);T=np.zeros(n,np.int32)
    for i in range(len(F)):
        a,b,c=F[i];u0=np.random.random();v0=np.random.random()
        for j in range(k[i],k[i+1]):
            t=j-k[i]+1;u=(u0+t*.7548776662)%1;v=(v0+t*.5698402910)%1
            if u+v>1:u=1-u;v=1-v
            P[j]=V[a]+u*(V[b]-V[a])+v*(V[c]-V[a]);q=N[a]*(1-u-v)+u*N[b]+v*N[c];q/=np.sqrt((q**2).sum())+1e-9;Q[j]=(q*127).astype(np.int8);T[j]=i
    return P,Q,T
@njit(cache=True)
def _even(x,F,it):
    n=len(x);c=np.zeros(n,np.float32)
    for f in F:
        for a in range(3):c[f[a]]+=2
    for k in range(it):
        S=np.zeros(n,np.float32)
        for f in F:
            for a in range(3):S[f[a]]+=x[f[(a+1)%3]]+x[f[(a+2)%3]]
        for i in range(n):
            if c[i]>0:x[i]=.35*x[i]+.65*S[i]/c[i]
    return x
def thick(v,f,S,it=60):
    """how thick the cell is at every point of its skin: the skeleton point whose own thickness fits best, evened out along the skin"""
    d,j=cKDTree(S[:,:3]).query(v,k=min(12,len(S)),workers=2);r=S[j,3];e=np.abs(d-r)/(r+.15)+.25*d/(d[:,:1]+.3);k=e.argmin(1);i=np.arange(len(v));j0=j[i,k];rr=np.minimum(np.maximum(S[j0,3],.6*d[:,0]),np.maximum(d[:,0]*1.6,.12));return np.exp(_even(np.log(rr).astype(np.float32),f,it)),j0
def skin(b,s=.1,box=None,smooth=6):
    """surface patches about s µm apart; box=(lo,hi) keeps only that part"""
    v,f=mesh(b);v=v.astype(np.float32);
    if box is not None:
        ok=((v>box[0])&(v<box[1])).all(1);f=f[ok[f].all(1)]
        if len(f)<10:return None
    q=np.round(v*4000).astype(np.int64);_,i,inv=np.unique(q[:,0]*(1<<42)+q[:,1]*(1<<21)+q[:,2],return_index=True,return_inverse=True);v=v[i].copy();f=inv[f].astype(np.int64);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    if smooth:v=_smooth(v,f,smooth,.5,-.52)
    n,a=_vn(v,f);S=swc(b)
    c=v[f].mean(1);  # which way is out? normals should point away from the middle line
    rv,jv=thick(v,f,S);out=np.sign(((v-S[jv,:3])*n).sum(1).mean());n=n*np.float32(out)
    P,N,t=_sample(v,n,f,a,s,int(b)%100000);c=f[t,0];return dict(P=P,N=N,a=np.full(len(P),a.sum()/max(len(P),1),np.float32),r=rv[f[t]].mean(1).astype(np.float32),j=jv[c].astype(np.int32),b=int(b))
@njit(cache=True)
def _line(P,r,par,it):
    """take the staircase out of a skeleton: every point drifts towards its neighbours, ends stay"""
    n=len(P);deg=np.zeros(n,np.int32)
    for i in range(n):
        if par[i]>=0:deg[i]+=1;deg[par[i]]+=1
    for k in range(it):
        S=np.zeros_like(P);R=np.zeros_like(r)
        for i in range(n):
            j=par[i]
            if j>=0:S[i]+=P[j];S[j]+=P[i];R[i]+=r[j];R[j]+=r[i]
        for i in range(n):
            if deg[i]>1:P[i]=.45*P[i]+.55*S[i]/deg[i];r[i]=.45*r[i]+.55*R[i]/deg[i]
    return P,r
@njit(cache=True)
def _tube(P,r,par,s,seed):
    np.random.seed(seed);n=len(P);m=0;cnt=np.zeros(n,np.int64)
    for i in range(n):
        j=par[i]
        if j<0 or s[i]<=0:continue
        l=np.sqrt(((P[i]-P[j])**2).sum());a=2*np.pi*.5*(r[i]+r[j])*l;q=a/(s[i]*s[i]);k=int(q);cnt[i]=k+(np.random.random()<q-k);m+=cnt[i]
    X=np.zeros((m,3),np.float32);N=np.zeros((m,3),np.int8);A=np.zeros(m,np.float32);J=np.zeros(m,np.int32);R=np.zeros(m,np.float32);w=0
    for i in range(n):
        if cnt[i]==0:continue
        j=par[i];d=P[j]-P[i];l=np.sqrt((d**2).sum())+1e-9;d=d/l;h=np.array([0.,0,1]) if abs(d[2])<.8 else np.array([1.,0,0]);u=np.array([d[1]*h[2]-d[2]*h[1],d[2]*h[0]-d[0]*h[2],d[0]*h[1]-d[1]*h[0]]);u/=np.sqrt((u**2).sum());v=np.array([d[1]*u[2]-d[2]*u[1],d[2]*u[0]-d[0]*u[2],d[0]*u[1]-d[1]*u[0]])
        for q in range(cnt[i]):
            t=(q+np.random.random())/cnt[i];f=((w*.6180339887498949)%1+.1*np.random.random())*2*np.pi;c=np.cos(f)*u+np.sin(f)*v;rr=r[i]*(1-t)+r[j]*t
            for a in range(3):X[w,a]=P[i,a]+t*l*d[a]+rr*c[a];N[w,a]=int(127*c[a])
            A[w]=s[i]*s[i];J[w]=i;R[w]=rr;w+=1
    return X,N,A,J,R
_L={}
def line(b):
    """smoothed skeleton: points, thickness, parent"""
    if b not in _L:a=swc(b);p=a[:,4].astype(np.int64);P,r=_line(a[:,:3].astype(np.float64),np.where(a[:,3]<.3,np.minimum(a[:,3],.12),a[:,3]).astype(np.float64),p,4);_L[b]=(P,r,p)
    return _L[b]
tube=_tube
