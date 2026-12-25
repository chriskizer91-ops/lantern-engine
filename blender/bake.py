"""turn a finished Blender render (out/K_2560.exr + out/K.json) into a ready place: one clean picture per light, plus colour, shape, distance
   python3 bake.py K          then   python3 ../engine/places.py pack K"""
import sys,os;H_=os.path.dirname(os.path.abspath(__file__));os.chdir(H_);READY=os.environ.get('LANTERN_PLACES',os.path.join(H_,'..','places','ready'))+'/'
from post import *
from post import _dn as _dn0
def _dn(c,*aux,**k):
    """in overlapping strips, to keep memory small"""
    H=c.shape[0];n=5;o=64;e=[round(H*q/n/16)*16 for q in range(n)]+[H];out=np.zeros_like(c);wt=np.zeros((H,1,1),np.float32)
    for a,b in zip(e[:-1],e[1:]):
        a0=max(a-o,0);b0=min(b+o,H);r=_dn0(np.ascontiguousarray(c[a0:b0]),*[np.ascontiguousarray(q[a0:b0]) for q in aux],**k);w=np.ones((b0-a0,1,1),np.float32)
        if a0>0:w[:2*o,0,0]=np.linspace(0,1,2*o+2)[1:-1]
        if b0<H:w[-2*o:,0,0]=np.linspace(1,0,2*o+2)[1:-1]
        out[a0:b0]+=r*w;wt[a0:b0]+=w
    return out/wt
from scipy.ndimage import distance_transform_edt
def bake(n,W=2560,dst=READY):
    import OpenImageIO as oi,gc
    J=json.load(open(f'out/{n}.json'));f=oi.ImageInput.open(f'out/{n}_{W}.exr');idx={};k=0
    while f.seek_subimage(k,0):idx[f.spec(k,0).getattribute('oiio:subimagename').split('.')[-1]]=k;k+=1
    def rd(name,c0,c1):return np.ascontiguousarray(np.nan_to_num(np.asarray(f.read_image(idx[name],0,c0,c1,oi.FLOAT),np.float32),posinf=0,neginf=0))
    al=np.clip(rd('Combined',3,4)[...,0],0,1);Z=rd('Depth',0,1)[...,0];Z=np.where(Z>9e3,1e5,Z);a2=np.ascontiguousarray(_dn(np.clip(rd('Denoising Albedo',0,3),0,1),quality='high').astype(np.float32));n2=np.ascontiguousarray(np.clip(_dn(np.clip(rd('Denoising Normal',0,3)*.5+.5,0,1),quality='high')*2-1,-1,1).astype(np.float32));H=a2.shape[0]
    G=[g for g in J['groups'] if 'Combined_'+g in idx and g!='garl'];Z=np.where(al<.35,1e5,np.maximum(Z,.2)).astype(np.float32)
    Rm=np.array(J['M'])[:3,:3];nw=(n2@(Rm@np.diag([1,1,-1.])).T).astype(np.float32);nw/=np.linalg.norm(nw,axis=-1,keepdims=True)+1e-6
    np.save(dst+n+'_alb.npy',a2.astype(np.float16).transpose(2,0,1));np.save(dst+n+'_nrm.npy',nw.astype(np.float16).transpose(2,0,1));np.save(dst+n+'_z.npy',Z);np.save(dst+n+'_al.npy',al.astype(np.float16));del nw;gc.collect()
    lay=np.lib.format.open_memmap(dst+n+'_lay.npy','w+',np.float16,(len(G),3,H,W));sm=cv2.resize(a2,(W//4,H//4),interpolation=cv2.INTER_AREA);EE={};P98={}
    for i,g in enumerate(G):
        c=np.clip(rd('Combined_'+g,0,3),0,400)
        if g=='tree' and 'Combined_garl' in idx:c+=np.clip(rd('Combined_garl',0,3),0,400)*.46
        L=_dn(c,a2,n2,hdr=True,clean_aux=True,quality='high' if g in('night','dawn','sun','day','blue') else 'balanced');del c;lay[i]=np.minimum(L,60).astype(np.float16).transpose(2,0,1);lay.flush();EE[g]=cv2.resize(L,(W//4,H//4),interpolation=cv2.INTER_AREA)/np.maximum(sm,.08);P98[g]=round(float(np.percentile(L[::4,::4].max(-1),98)),3);del L;gc.collect()
    # how much of every light reaches the ground where people stand
    hg=J['height'];N=hg['n'];hz=np.array(hg['z'],float).reshape(N,N);X,Y=np.meshgrid(hg['x0']+np.arange(N)*hg['step'],hg['y0']+np.arange(N)*hg['step'],indexing='ij');Mx=np.array(J['M']);t=Mx[:3,3];c=(np.stack([X,Y,hz],-1)-t)@Rm;d=-c[...,2];f=H/2/np.tan(np.radians(J['fov'])/2);px=W/2+c[...,0]/np.maximum(d,.1)*f;py=H/2-c[...,1]/np.maximum(d,.1)*f
    vis=(d>1.5)&(px>4)&(px<W-5)&(py>4)&(py<H-5);ix=np.clip(px,0,W-1).astype(int);iy=np.clip(py,0,H-1).astype(int);vis&=np.abs(Z[iy,ix]-d)<.09*d+.12;lum=np.array([.25,.6,.15]);sg=3*W/2560;gr=[];cl=[]
    ii=distance_transform_edt(~vis,return_distances=False,return_indices=True)
    for g in G:
        E=cv2.GaussianBlur(EE[g].astype(np.float32),(0,0),1.);C=E[np.minimum(iy//4,H//4-1),np.minimum(ix//4,W//4-1)];w=(C@lum)[ii[0],ii[1]];w=cv2.GaussianBlur(w.astype(np.float32),(0,0),.7);mx=np.percentile(w,99.8)+1e-6;m=vis&(w>mx*.05);q=C[m].mean(0) if m.sum()>3 else np.ones(3);cl.append((q/(q@lum+1e-9)).tolist());gr.append(np.maximum(w,0))
    np.savez(dst+n+'_grid.npz',grid=np.array(gr,np.float32),hz=hz.astype(np.float32));J.pop('height');json.dump(dict(J,W=W,H=H,groups=G,gc=cl,hg={k:v for k,v in hg.items() if k!='z'}),open(dst+n+'.json','w'));print(n,G,'cells',int(vis.sum()),P98)
if __name__=='__main__':
    for a in sys.argv[1:]:bake(*( [a.split(':')[0],int(a.split(':')[1])] if ':' in a else [a]))
