"""downloads from the male fly nervous system map (CC BY 4.0) into data/brain.  python3 get.py swc   → skeletons listed in want.npy style selections"""
import os,sys,json,requests,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
D='/home/user/lantern-engine/one_drop/data/brain';B='https://storage.googleapis.com/flyem-male-cns/v0.9/segmentation/';S=requests.Session();S.headers['User-Agent']='film-stills-script'
ad=requests.adapters.HTTPAdapter(pool_connections=32,pool_maxsize=32,max_retries=5);S.mount('https://',ad)
def ann():return pd.read_feather(D+'/ann.feather')
def swc(b):
    """skeleton as float32 (n,5): x y z radius (micrometres), parent index (-1 = root)"""
    p=f'{D}/swc/{b}.npy'
    if not os.path.exists(p):
        r=S.get(f'{B}skeletons-malecns/skeletons-swc/{b}.swc',timeout=120)
        if r.status_code!=200:return None
        a=np.array([l.split() for l in r.text.splitlines() if l and l[0]!='#'],float);i={int(k):n for n,k in enumerate(a[:,0])};par=np.array([i.get(int(k),-1) for k in a[:,6]]);o=np.c_[a[:,2:6]*.008,par].astype(np.float32);np.save(p+'.tmp.npy',o);os.replace(p+'.tmp.npy',p)
    return np.load(p)
def mesh(b):
    """real surface: vertices (micrometres), triangles"""
    p=f'{D}/mesh/{b}.ngmesh'
    if not os.path.exists(p):
        r=S.get(f'{B}meshes-malecns/single-res-meshes/{b}.ngmesh',timeout=300)
        if r.status_code!=200:return None
        open(p+'.tmp','wb').write(r.content);os.replace(p+'.tmp',p)
    d=open(p,'rb').read();n=int(np.frombuffer(d,np.uint32,1)[0]);v=np.frombuffer(d,np.float32,n*3,4).reshape(-1,3)*.001;f=np.frombuffer(d,np.uint32,-1,4+12*n).reshape(-1,3);return v,f
def many(f,L,n=24):
    with ThreadPoolExecutor(n) as e:return list(e.map(f,L))
os.makedirs(D+'/swc',exist_ok=True);os.makedirs(D+'/mesh',exist_ok=True)
