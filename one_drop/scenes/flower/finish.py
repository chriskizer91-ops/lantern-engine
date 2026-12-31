"""python3 finish.py joined NAME OUT [exposure]   adds up the passes in data/flower/r/NAME, takes the last noise out, develops to out/OUT.png
   python3 finish.py NAME                              a quick look (scratch)"""
import sys,glob;sys.path[:0]=['/home/user/lantern-engine/one_drop']
from kit import *
SC='/tmp/claude-0/s/325160146313/scratchpad/flower'
SPARKFROM='drop7'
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
        gl=f'{HERE}/data/flower/r/'+('drop' if 'drop' in sys.argv[2] else 'flower')+'_glints.npy';J=J+np.load(gl) if os.path.exists(gl) and 'plain' not in sys.argv else J;J=J[:,::-1].copy()
        # the sun's spark on the drop is smaller than a pixel in the wide picture and most rays miss it: its light is measured in the close picture, carried over by the rule of distance, and lifted (spark = how many times)
        k=[float(x[6:]) for x in sys.argv if x.startswith('spark=')]
        if k:
            C=np.load(f'{HERE}/data/flower/r/{SPARKFROM}.npy').astype(np.float32);q=C.mean(-1).copy();q[:,:W//2]=0;q[:,W//2+190:]=0;q[:H//2-190]=0;q[H//2+190:]=0;y0,x0=np.unravel_index(q.argmax(),q.shape);b=C[y0-7:y0+8,x0-7:x0+8];ring=np.median(np.concatenate([b[0],b[-1],b[:,0],b[:,-1]]),0);E=np.maximum(b-ring,0).sum((0,1));mm=8.2/H;MM=150./H;X_,Y_=W/2+(x0+.5-W/2)*mm/MM,H/2+(y0+.5-H/2)*mm/MM;f=(160/600)**2*((mm/160)/(MM/600))**2;print('spark in 01 at',x0,y0,'light',E,'in 02 at',X_.round(1),Y_.round(1),'light',(E*f).round(3),'times',k[0]);splat(J,[X_],[Y_],[E*f*k[0]],.62)
        print('passes',n);np.save(f'{HERE}/data/flower/r/{sys.argv[2]}.npy',J.astype(np.float16));o=sys.argv[3];kw={k:float(v) for k,v in(x.split('=') for x in sys.argv[4:] if '=' in x and not x.startswith(('box=','spark=')))}
        develop(J,o,folder=None if o[:2] in('01','02') else SC,keep=o[:2] in('01','02'),**kw)
    else:show(sys.argv[1],sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else 0.)
