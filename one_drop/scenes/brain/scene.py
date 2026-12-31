"""still 13: helpers shared by cam.py, choose.py, prep.py, shot.py"""
from crowd import *;from cells import _tube;import knots as K;import time
def view(node,v,ro,dist,fov):
    """camera looking at node from side v (one of 700), turned by ro degrees"""
    r=np.radians(ro);x=np.cos(r)*K.X[v]-np.sin(r)*K.Y[v];y=np.sin(r)*K.X[v]+np.cos(r)*K.Y[v];return Cam(node+K.Z[v]*dist,node,y,fov)
from inside import inside
MAIN=10206;q=swc(MAIN)[584,:3].astype(float);T0=time.time()
say=lambda *a:print(f'{time.time()-T0:5.1f}s',*a,flush=True)
def skins(b,s,smooth=6):
    p=f'{D}/skin/{b}_{s}.npz'
    if not os.path.exists(p):c=skin(b,s,smooth=smooth);np.savez(p,**c)
    z=np.load(p);return {k:z[k] for k in z}
def pack(L):return {k:np.concatenate([np.asarray(x[k]) for x in L]) for k in ('P','N','a','r','heat','emi')}
size=lambda r:np.clip(np.log(np.maximum(r,.08)/.1)/np.log(4/.1),0,1)      # 0 hair-thin … 1 trunk
def sparks(X,cell,node_P,node_b,n,seed=3,size=(1.2,2.6)):
    """places where a signal is just passing: n points on lit fibres → 0…1 for every patch"""
    rg=np.random.default_rng(seed);i=rg.choice(len(node_P),n,replace=False);T=cKDTree(node_P[i]);w=np.zeros(len(X),np.float32);d,j=T.query(X,distance_upper_bound=size[1]*2.2,workers=2);ok=np.isfinite(d);sg=rg.uniform(*size,n)
    k=np.where(ok)[0];k=k[node_b[i][j[k]]==cell[k]];w[k]=np.exp(-(d[k]/sg[j[k]])**2);return w
def shine(S,PAL,step=2.5,box=110,k=.02,soft=3.,reach=60.):
    """light that the glowing parts throw on each other"""
    X=S['P'];i=np.random.default_rng(0).choice(len(X),min(500000,len(X)));vol=(S['N'][i]==0).all(1);return lightgrid(X[i],PAL[S['heat'][i]]*(S['emi'][i]*S['a'][i]*np.where(vol,1,.3*np.minimum(1,S['r'][i])))[:,None]*len(X)/len(i)*k,q-box,q+box,step,soft,reach)
