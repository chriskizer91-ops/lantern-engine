"""a finished place = every light in it as its own picture, plus colour, shape and distance.
pack: squeeze a ready place into small files for GitHub.   unpack: open them again.
   python3 engine/places.py unpack [K H …]      python3 engine/places.py pack K"""
import sys,os,json,time,shutil,numpy as np
from paths import READY,PACKED
def _w(p,a,names,c,half=True):
    import OpenImageIO as oi
    H,W,n=a.shape;s=oi.ImageSpec(W,H,n,oi.HALF);s.channelnames=names;s.attribute('compression',c);o=oi.ImageOutput.create(p)
    if not o.open(p,s) or not o.write_image(np.ascontiguousarray(a)):raise IOError(o.geterror())
    o.close()
def _r(p,names):
    import OpenImageIO as oi
    f=oi.ImageInput.open(p);s=f.spec();a=np.asarray(f.read_image(0,0,0,s.nchannels,oi.HALF),np.float16);k=list(s.channelnames);f.close();return a[...,[k.index(n) for n in names]]
def pack(n):
    q=READY+f'/{n}';o=PACKED+f'/{n}';os.makedirs(PACKED,exist_ok=True);L=np.load(q+'_lay.npy',mmap_mode='r');G=L.shape[0];names=[f'g{g:02d}.{c}' for g in range(G) for c in 'RGB']
    _w(o+'_lights.exr',np.asarray(L).reshape(G*3,*L.shape[2:]).transpose(1,2,0),names,'dwab:45')
    a=np.concatenate([np.load(q+'_alb.npy'),np.load(q+'_nrm.npy')]).transpose(1,2,0);_w(o+'_shape.exr',a,[f's{i}.{c}' for i in(0,1) for c in 'RGB'],'dwab:30')
    z=1./np.load(q+'_z.npy');al=np.load(q+'_al.npy');_w(o+'_depth.exr',np.stack([z.astype(np.float16),al],-1),['iz','al'],'zip')
    shutil.copy(q+'.json',o+'.json');shutil.copy(q+'_grid.npz',o+'_grid.npz');print(n,'packed:',round(sum(os.path.getsize(PACKED+'/'+f) for f in os.listdir(PACKED) if f.startswith(n+'_') or f==n+'.json')/1e6,1),'MB')
def unpack(n):
    q=READY+f'/{n}';o=PACKED+f'/{n}';os.makedirs(READY,exist_ok=True);G=len(json.load(open(o+'.json'))['groups']);t=time.time()
    a=_r(o+'_lights.exr',[f'g{g:02d}.{c}' for g in range(G) for c in 'RGB']);H,W=a.shape[:2];m=np.lib.format.open_memmap(q+'_lay.npy','w+',np.float16,(G,3,H,W))
    for g in range(G):m[g]=np.maximum(a[...,3*g:3*g+3],0).transpose(2,0,1)
    m.flush();del a,m;a=_r(o+'_shape.exr',[f's{i}.{c}' for i in(0,1) for c in 'RGB']).transpose(2,0,1);np.save(q+'_alb.npy',np.clip(a[:3],0,1));np.save(q+'_nrm.npy',a[3:]);a=_r(o+'_depth.exr',['iz','al']);iz=a[...,0].astype(np.float32);np.save(q+'_z.npy',np.where(iz<2e-5,1e5,1./np.maximum(iz,1e-6)).astype(np.float32));np.save(q+'_al.npy',a[...,1])
    shutil.copy(o+'_grid.npz',q+'_grid.npz');shutil.copy(o+'.json',q+'.json');print('place',n,'ready',round(time.time()-t,1),'s',flush=True)
if __name__=='__main__':
    A=sys.argv[2:] or sorted(f[:-5] for f in os.listdir(PACKED if sys.argv[1]=='unpack' else READY) if f.endswith('.json'))
    for n in A:
        if sys.argv[1]=='unpack' and os.path.exists(READY+f'/{n}.json') and os.path.exists(READY+f'/{n}_al.npy'):print('place',n,'already open');continue
        (pack if sys.argv[1]=='pack' else unpack)(n)
