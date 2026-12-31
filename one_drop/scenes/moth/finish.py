"""python3 finish.py NAME OUT [exposure=…] [keepnoise=.1] …   adds up the passes in data/moth/r/NAME, takes the last noise out, develops. OUT starting with 14 goes to out/, anything else to scratch"""
import sys,glob;sys.path[:0]=['/home/user/lantern-engine/one_drop','/home/user/lantern-engine/one_drop/scenes/moth'];from kit import *
SC='/tmp/claude-0/s/325160146313/scratchpad/moth'
def load(p):
    import OpenEXR
    c={}
    for q in OpenEXR.File(p,separate_channels=True).parts:c.update({k.split('ViewLayer.')[-1]:v.pixels for k,v in q.channels.items()})
    return lambda n,x='RGB':np.nan_to_num(np.stack([c[n+'.'+a] for a in x],-1).astype(np.float32),posinf=0,neginf=0)
def joined(name):
    from pyoidn import denoise as dn
    dn=dn.denoise if hasattr(dn,'denoise') else dn;L=[];A=N=0
    for f in sorted(glob.glob(f'{DATA}/moth/r/{name}/[0-9]*.exr')):c=load(f);L.append(c('Combined'));A=A+c('Denoising Albedo');N=N+c('Denoising Normal','XYZ')
    L=np.stack(L);n=len(L);I=L.mean(0)
    if n>=4:                                                                                                            # a spark that only one pass saw is noise, one that all saw is real
        m=np.sort(L.mean(-1),0);hi=m[-1];rest=m[:-1].mean(0);bad=hi>5*rest+.8;k=L.mean(-1).argmax(0);w=np.ones(L.shape[:3],np.float32);yy,xx=np.where(bad);w[k[yy,xx],yy,xx]=0;I=(L*w[...,None]).sum(0)/w.sum(0)[...,None];print('lone sparks',bad.sum())
    D=np.asarray(dn(color=np.ascontiguousarray(I,np.float32),albedo=np.ascontiguousarray(A/n,np.float32),normal=np.ascontiguousarray(N/n,np.float32),hdr=True));return I,D,n
if __name__=='__main__':
    k={x.split('=')[0]:float(x.split('=')[1]) for x in sys.argv[3:]};kn=k.pop('keepnoise',.12);I,D,n=joined(sys.argv[1]);print('passes',n);J=D*(1-kn)+I*kn;fl=f'{DATA}/moth/r/{sys.argv[1]}_flash.npz'
    if os.path.exists(fl) and k.pop('sparks',1.):from flash import add;J=add(J.copy(),fl)
    if 1:pass
    J=J;np.save(f'{DATA}/moth/r/{sys.argv[1]}.npy',J.astype(np.float16));o=sys.argv[2];final=o.startswith('14');develop(J,o,folder=None if final else SC,keep=final,**k)
