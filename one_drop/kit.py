"""What every scene of the film shares: the moment, the camera, the sky behind everything, and one film look.
   Pictures are linear light (float RGB, sRGB primaries) until develop(). Frame 1920 x 804."""
import os,json,math,numpy as np,cv2
from numba import njit,prange
HERE=os.path.dirname(os.path.abspath(__file__));DATA=HERE+'/data';OUT=HERE+'/out';os.makedirs(OUT,exist_ok=True)
W,H=1920,804
F=json.load(open(HERE+'/facts.json'));V={k:np.array(F[k]) for k in('up','north','east','m31','galactic_centre','galactic_north')};BODY={k:np.array(b['dir']) for k,b in F['bodies'].items()};AUPOS={k:np.array(b) for k,b in F['au'].items()};FIXED=np.array(F['earth_to_icrs'])
KM_AU=149597870.7;KM_LY=9.4607304725808e12;PC_LY=3.261563777;AU_PC=1/206264.80625;LY_M=9.4607304725808e15
unit=lambda a:np.asarray(a,float)/np.linalg.norm(a)
class Cam:
    """a pinhole camera. eye, to, up in any one unit; fov = across the width, degrees. R rows: right, up, ahead"""
    def __init__(s,eye,to,up,fov,w=W,h=H):
        s.eye=np.asarray(eye,float);z=unit(np.asarray(to,float)-s.eye);x=unit(np.cross(z,up));s.R=np.stack([x,np.cross(x,z),z]);s.w,s.h,s.fov=w,h,fov;s.f=w/2/math.tan(math.radians(fov)/2)
    def see(s,P,far=False):
        """world points (n,3) → x,y in pixels and depth. far=True: P are directions"""
        q=(np.asarray(P,float)-(0 if far else s.eye))@s.R.T;z=q[:,2];k=s.f/np.where(z>1e-30,z,np.nan);return s.w/2+q[:,0]*k,s.h/2-q[:,1]*k,z
    def rays(s,ss=1):
        """unit directions, (h*ss, w*ss, 3)"""
        x=((np.arange(s.w*ss)+.5)/ss-s.w/2)/s.f;y=(s.h/2-(np.arange(s.h*ss)+.5)/ss)/s.f;X,Y=np.meshgrid(x,y);d=X[...,None]*s.R[0]+Y[...,None]*s.R[1]+s.R[2];return d/np.linalg.norm(d,axis=-1,keepdims=True)
# ---------------------------------------------------------------- colour of hot things
def kelvin(T):
    """linear sRGB colour of a glowing body, brightest channel 1 (n,)→(n,3)"""
    T=np.clip(np.atleast_1d(np.asarray(T,float)),1000,40000);l=np.arange(380,781,10.)
    g=lambda m,a,b:np.exp(-.5*((l-m)/np.where(l<m,a,b))**2);X=1.056*g(599.8,37.9,31)+.362*g(442,16,26.7)-.065*g(501.1,20.4,26.2);Y=.821*g(568.8,46.9,40.5)+.286*g(530.9,16.3,31.1);Z=1.217*g(437,11.8,36)+.681*g(459,26,13.8)
    B=1/(l**5*(np.exp(1.4388e7/(l*T[:,None]))-1));c=np.stack([B@X,B@Y,B@Z],1);r=np.maximum(c@np.array([[3.2406,-1.5372,-.4986],[-.9689,1.8758,.0415],[.0557,-.2040,1.0570]]).T,0);return r/r.max(1,keepdims=True)
bv=lambda b:4600*(1/(.92*np.clip(b,-.4,2.)+1.7)+1/(.92*np.clip(b,-.4,2.)+.62))      # star colour index → kelvin
# ---------------------------------------------------------------- points of light
@njit(cache=True)
def _splat(I,x,y,c,s):
    h,w=I.shape[:2]
    for i in range(len(x)):
        r=max(1,int(3.2*s[i]+1.5));X=x[i]-.5;Y=y[i]-.5
        if not(X>-r and X<w+r and Y>-r and Y<h+r):continue
        a=int(np.floor(X));b=int(np.floor(Y));k=1/(2*s[i]*s[i]);t=0.
        for v in range(b-r,b+r+2):
            for u in range(a-r,a+r+2):t+=math.exp(-((u-X)**2+(v-Y)**2)*k)
        for v in range(max(0,b-r),min(h,b+r+2)):
            for u in range(max(0,a-r),min(w,a+r+2)):
                g=math.exp(-((u-X)**2+(v-Y)**2)*k)/t
                for j in range(3):I[v,u,j]+=c[i,j]*g
def splat(I,x,y,c,s=.62):
    """add points: c (n,3) light in total, s = softness in pixels (one number or n)"""
    x=np.asarray(x,float);y=np.asarray(y,float);ok=np.isfinite(x)&np.isfinite(y);s=np.broadcast_to(np.asarray(s,float),x.shape);_splat(I,x[ok],y[ok],np.asarray(c,float)[ok],s[ok].copy());return I
_S=None
def stars():
    """2.5 million real stars: p (n,3) parsecs from the Sun (ICRS), M absolute brightness, c (n,3) colour. The Sun is star 0"""
    global _S
    if _S is None:
        f=DATA+'/stars/stars.npz'
        if not os.path.exists(f):
            import pandas as pd;G=DATA+'/stars/athyg/data/athyg_v32-%d.csv.gz';C=list(pd.read_csv(G%1,nrows=0).columns);U=['dist','x0','y0','z0','mag','absmag','ci']
            d=pd.concat([pd.read_csv(G%i,header=None,names=C,skiprows=int(i==1),usecols=U,low_memory=False) for i in(1,2)]).apply(pd.to_numeric,errors='coerce');d['ci']=d.ci.fillna(.65);d=d[np.isfinite(d.dist)&np.isfinite(d.absmag)&np.isfinite(d.x0)&(d.dist<20000)]
            col=np.concatenate([kelvin(bv(q)) for q in np.array_split(d.ci.values,40)]);np.savez(f,p=d[['x0','y0','z0']].values.astype(np.float32),M=d.absmag.values.astype(np.float32),c=col.astype(np.float32))
        z=np.load(f);_S=(z['p'].astype(float),z['M'].astype(float),z['c'].astype(float))
    return _S
def starfield(I,cam,at_pc=(0,0,0),zero=6.,limit=13.,s=.62,sun=False,cap=None):
    """draw the real stars as seen from at_pc (parsecs from the Sun). a star of brightness `zero` gives 1 unit of light in all. from the Sun's neighbourhood stars beyond the catalogue are in milkyway()"""
    p,M,c=stars();q=p-np.asarray(at_pc,float);d=np.linalg.norm(q,axis=1);d[d<1e-9]=1e-9;m=M+5*np.log10(d/10);k=m<limit
    if not sun:k[0]=False
    x,y,z=cam.see(q[k],far=True);b=10**(-.4*(m[k]-zero))
    if cap:b=cap*(1-np.exp(-b/cap))
    ok=z>0;return splat(I,x[ok],y[ok],c[k][ok]*b[ok,None],s)
_M=None
def skymap(name='milkyway'):
    """NASA Deep Star Maps 2020, linear. milkyway = the glow without the bright stars, starmap = everything"""
    import OpenEXR;return OpenEXR.File(f'{DATA}/sky/{name}_8k.exr').channels()['RGB'].pixels.astype(np.float32)
def milkyway(rays,name='milkyway'):
    """the glow of the Milky Way in these directions (…,3) as seen from the Sun's neighbourhood"""
    global _M
    if _M is None or _M[0]!=name:_M=(name,skymap(name))
    m=_M[1];h,w=m.shape[:2];r=rays.reshape(-1,3);ra=np.arctan2(r[:,1],r[:,0]);de=np.arcsin(np.clip(r[:,2],-1,1));x=((.5-ra/(2*np.pi))%1*w-.5).astype(np.float32);y=((.5-de/np.pi)*h-.5).astype(np.float32);S=rays.shape[:-1]
    m2=np.concatenate([m,m[:,:2]],1);return cv2.remap(m2,(x%w).reshape(S),y.reshape(S),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# ---------------------------------------------------------------- the film look
def glow(I,amount=.06,sizes=(3,9,28,85),weights=(.45,.28,.17,.10),tint=((1,1,1),(1,1,1),(1,.97,.94),(1,.94,.88))):
    """light spreading in the lens. amount = share of all light that is spread"""
    h,w=I.shape[:2];o=np.zeros_like(I,np.float32);I=I.astype(np.float32)
    for s,k,t in zip(sizes,weights,tint):
        d=max(1,int(s/4));a=cv2.resize(I,(w//d,h//d),interpolation=cv2.INTER_AREA) if d>1 else I;a=cv2.GaussianBlur(a,(0,0),s/d,borderType=cv2.BORDER_REPLICATE);o+=k*np.array(t,np.float32)*(cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC) if d>1 else a)
    return np.maximum(I*(1-amount)+o*amount,0)
_A=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]],np.float32);_B=np.linalg.inv(_A).astype(np.float32)
def film(I,exposure=0.,contrast=1.12,colour=1.18):
    """linear light → what the screen shows, 0…1. exposure in stops. bright colours bleach softly the way film does"""
    x=np.maximum(I,0).astype(np.float32)*2**exposure@_A.T;x=np.clip((np.log2(np.maximum(x,1e-10))+12.47393)/16.5,0,1);x2=x*x;x4=x2*x2
    y=np.clip(15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232,0,1);y=np.clip(y@_B.T,0,1)
    y=y**contrast*(1.0+.0*contrast);l=(y@np.array([.2126,.7152,.0722],np.float32))[...,None];return np.clip(l+(y-l)*colour,0,1)
def develop(I,name=None,exposure=0.,contrast=1.12,colour=1.18,bloom=.06,vignette=.10,grain=.006,seed=1,keep=True,folder=None):
    """the last step of every still. saves out/<name>.png (and the light itself as .npy, half floats). returns 8-bit RGB"""
    I=np.nan_to_num(np.asarray(I,np.float32)[...,:3]);h,w=I.shape[:2];J=glow(I,bloom) if bloom else I
    if vignette:X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h)*h/w);J=J*(1-vignette*(X*X+Y*Y))[...,None].astype(np.float32)
    y=film(J,exposure,contrast,colour);r=np.random.default_rng(seed)
    if grain:n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),.6);y=y+(n*grain*1.9*(.35+1.3*np.sqrt(np.clip(y.mean(-1),0,1))*(1-y.mean(-1))))[...,None]
    o=np.clip(y*255+r.uniform(-.5,.5,(h,w,1)),0,255).round().astype(np.uint8)
    if name:
        d=folder or OUT;os.makedirs(d,exist_ok=True);cv2.imwrite(f'{d}/{name}.png',o[...,::-1])
        if keep:np.save(f'{d}/{name}.npy',I.astype(np.float16))
    return o
def exr(path):
    """read a picture Blender wrote (OpenEXR, linear)"""
    import OpenEXR
    c=OpenEXR.File(path).channels();k=next((n for n in('RGBA','RGB','Composite.Combined','ViewLayer.Combined') if n in c),None);return c[k].pixels[...,:3].astype(np.float32) if k else np.stack([c[n].pixels for n in'RGB'],-1).astype(np.float32)
