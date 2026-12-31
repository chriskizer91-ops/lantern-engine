"""still 13. the scene as light: main cell, neighbours, the crowd.   import * and call"""
from crowd import *;from crowd import _tube;from try2 import view;import time
from inside import inside
MAIN=10206;q=swc(MAIN)[584,:3].astype(float);T0=time.time()
say=lambda *a:print(f'{time.time()-T0:5.1f}s',*a,flush=True)
def skins(b,s,smooth=6):
    p=f'{D}/skin/{b}_{s}.npz'
    if not os.path.exists(p):c=skin(b,s,smooth=smooth);np.savez(p,**c)
    z=np.load(p);return {k:z[k] for k in z}
def pack(L):return {k:np.concatenate([np.asarray(x[k]) for x in L]) for k in ('P','N','a','r','heat','emi')}
size=lambda r:np.clip(np.log(np.maximum(r,.08)/.1)/np.log(4/.1),0,1)      # 0 hair-thin … 1 trunk
def full(b,k=1.,heat=(.2,.6),jit=.064,seed=1,warm=None,box=90,skin_s=.07,mito=2.2,cyt=.05,shade=.55,rimk=1.):
    """a cell with its real inside. k brightness, heat (thin, thick)"""
    o=inside(b,q-box,q+box);rg=np.random.default_rng(seed);n=len(o['P']);d=np.clip((212-o['e'].astype(np.float32))/160,0,1);P=o['P']+(rg.random((n,3),dtype=np.float32)-.5)*jit
    S0=swc(b);_,j=cKDTree(S0[:,:3]).query(P,workers=2);h=size(S0[j,3]);W=1. if warm is None else warm(P).astype(np.float32)
    I0=dict(P=P,N=np.zeros((n,3),np.int8),a=(.064**3*o['w']/255.).astype(np.float32),r=np.full(n,shade,np.float32),heat=((heat[0]+heat[1]*h*W+.22*(d-.35)).clip(0,1)*255).astype(np.uint8),emi=(k*W*(cyt+mito*d**2.4)*(.25+h)).astype(np.float32))
    c=skins(b,skin_s);h=size(c['r']);W=1. if warm is None else warm(c['P']).astype(np.float32);thin=np.clip(1-(c['r']-.12)/.2,0,1);c['heat']=((heat[0]+heat[1]*.9*h*W).clip(0,1)*255).astype(np.uint8);c['emi']=(k*W*rimk*(.25+.4*h)).astype(np.float32);c['r']=np.minimum(c['r'],.25)*thin+.04*(1-thin);return [I0,c]
def shell(b,k=.2,heat=(0,.6),s=.14):
    """a neighbour, by its real surface"""
    c=skins(b,s);h=size(c['r']);c['heat']=((heat[0]+heat[1]*h).clip(0,1)*255).astype(np.uint8);c['emi']=(k*(.2+h)).astype(np.float32);return [c]
def sparks(X,cell,node_P,node_b,n,seed=3,size=(1.2,2.6)):
    """places where a signal is just passing: n points on lit fibres → 0…1 for every patch"""
    rg=np.random.default_rng(seed);i=rg.choice(len(node_P),n,replace=False);T=cKDTree(node_P[i]);w=np.zeros(len(X),np.float32);d,j=T.query(X,distance_upper_bound=size[1]*2.2,workers=2);ok=np.isfinite(d);sg=rg.uniform(*size,n)
    k=np.where(ok)[0];k=k[node_b[i][j[k]]==cell[k]];w[k]=np.exp(-(d[k]/sg[j[k]])**2);return w
def crowd(C,cam,zf,ap,ids_k,seed=1,back=520,heat=(0,.6),fine=.06,nspark=0,depth=None):
    """many cells as fine tubes. ids_k: {cell: brightness}"""
    a=C.see(cam,zf,ap,12,back);ids,inv=np.unique(a['b'],return_inverse=True);B=np.array([ids_k.get(int(i),0.) for i in ids]);s=np.where(B[inv]>0,np.clip(np.abs(a['blur'])/cam.f*a['z']/3,fine,1.2),0);X,N,A,J,R=_tube(a['P'].astype(np.float64),a['r'].astype(np.float64),a['par'],s.astype(np.float64),seed);h=size(R);b=a['b'][J];w=0.
    if nspark:k=(B[inv]>0)&(a['r']<.6);w=sparks(X,b,a['P'][k],a['b'][k],nspark,seed)
    e=B[inv[J]]*(.2+h)*(1+5*w)
    if depth:e=e*np.interp(a['z'][J]-zf,*depth)
    return [dict(P=X,N=N,a=A,r=R,heat=((heat[0]+heat[1]*h+.45*w).clip(0,1)*255).astype(np.uint8),emi=e.astype(np.float32))]
def shine(S,PAL,step=2.5,box=110,k=.02,soft=3.,reach=60.):
    """light that the glowing parts throw on each other"""
    X=S['P'];i=np.random.default_rng(0).choice(len(X),min(500000,len(X)));vol=(S['N'][i]==0).all(1);return lightgrid(X[i],PAL[S['heat'][i]]*(S['emi'][i]*S['a'][i]*np.where(vol,1,.3*np.minimum(1,S['r'][i])))[:,None]*len(X)/len(i)*k,q-box,q+box,step,soft,reach)
PAL=ramp([(0,(.05,.03,.20)),(.3,(.17,.085,.40)),(.5,(.55,.24,.30)),(.7,(1.05,.55,.20)),(1,(1.5,1.02,.42))])
