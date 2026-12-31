"""python3 finish.py joined NAME OUT [exposure]   adds up the passes in data/flower/r/NAME, takes the last noise out, develops to out/OUT.png
   python3 finish.py NAME                              a quick look (scratch)"""
import sys,glob;sys.path[:0]=['/home/user/lantern-engine/one_drop']
from kit import *
SC='/tmp/claude-0/s/325160146313/scratchpad/flower'
def show(name,out,ex=0.,**k):return develop(exr(f'{HERE}/data/flower/r/{name}.exr'),out,exposure=ex,folder=SC,keep=False,**k)
def load(p):
    import OpenEXR
    c={}
    for q in OpenEXR.File(p,separate_channels=True).parts:c.update({k.split('ViewLayer.')[-1]:v.pixels for k,v in q.channels.items()})
    return lambda n,x='RGB':np.nan_to_num(np.stack([c[n+'.'+a] for a in x],-1).astype(np.float32),posinf=0,neginf=0)
def joined(name,clip=None):
    from pyoidn import denoise as dn
    dn=dn.denoise if hasattr(dn,'denoise') else dn;F=sorted(glob.glob(f'{HERE}/data/flower/r/{name}/[0-9]*.exr'));L=[];A=N=0
    for f in F:c=load(f);L.append(c('Combined'));A=A+c('Denoising Albedo');N=N+c('Denoising Normal','XYZ')
    L=np.stack(L);n=len(L);I=L.mean(0)
    if n>=4:                                                                                                            # a spark that only one pass saw is noise, one that all saw is real
        m=np.sort(L.mean(-1),0);hi=m[-1];rest=m[:-1].mean(0);bad=hi>6*rest+1.5;k=L.mean(-1).argmax(0);w=np.ones(L.shape[:3],np.float32);yy,xx=np.where(bad);w[k[yy,xx],yy,xx]=0;I=(L*w[...,None]).sum(0)/w.sum(0)[...,None];print('lone sparks',bad.sum())
    A=np.ascontiguousarray(A/n,np.float32);N=np.ascontiguousarray(N/n,np.float32);D=dn(color=np.ascontiguousarray(I,np.float32),albedo=A,normal=N,hdr=True)
    return I,np.asarray(D),n
if __name__=='__main__':
    if sys.argv[1]=='joined':
        # the plant is built as in a mirror and turned round here: so the sun stands on the left as in the woods, and the vine winds the way honeysuckles do
        raw=lambda I,D:D+np.clip((I-D)*.08,-.05*D-.002,.05*D+.002)
        I,D,n=joined(sys.argv[2]);J=raw(I,D)
        for b in [x[4:].split(':') for x in sys.argv if x.startswith('box=')]:                                          # a part drawn again, laid in with a soft edge
            I2,D2,n2=joined(b[0]);x0,x1,y0,y1=[float(v)*q for v,q in zip(b[1].split(','),(W,W,H,H))];X,Y=np.meshgrid(np.arange(W),np.arange(H));m=np.clip(np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y))/26-.25,0,1)[...,None].astype(np.float32);J=J*(1-m)+raw(I2,D2)*m;print('part',b[0],n2)
        gl=f'{HERE}/data/flower/r/'+('drop' if 'drop' in sys.argv[2] else 'flower')+'_glints.npy';J=J+np.load(gl) if os.path.exists(gl) and 'plain' not in sys.argv else J;J=J[:,::-1].copy();print('passes',n);np.save(f'{HERE}/data/flower/r/{sys.argv[2]}.npy',J.astype(np.float16));o=sys.argv[3];kw={k:float(v) for k,v in(x.split('=') for x in sys.argv[4:] if '=' in x and not x.startswith('box='))}
        develop(J,o,folder=None if o[:2] in('01','02') else SC,keep=o[:2] in('01','02'),**kw)
    else:show(sys.argv[1],sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else 0.)
