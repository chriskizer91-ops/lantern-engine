import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, zoom
rng=np.random.default_rng(7);N=2048;PX=20000/N
# --- 3d noise, repeats
n=128;g=(np.arange(n)+.5)/n;G=np.stack(np.meshgrid(g,g,g,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
def wor(c,seed):
    r=np.random.default_rng(seed);k=(np.stack(np.meshgrid(*[np.arange(c)]*3,indexing='ij'),-1).reshape(-1,3)+r.random((c**3,3)))/c
    d,_=cKDTree(k%1.,boxsize=1.0).query(G%1.,workers=2);return np.clip(1-d*c/1.05,0,1).reshape(n,n,n)
def per(c,seed):
    f=np.fft.fftn(np.random.default_rng(seed).standard_normal((n,)*3));q=np.fft.fftfreq(n)*n;K=np.sqrt(q[:,None,None]**2+q[None,:,None]**2+q[None,None,:]**2)
    x=np.fft.ifftn(f*np.exp(-((K-c)/(c*.45))**2)).real;return x/x.std()
W={c:wor(c,c) for c in (4,7,8,13,16,26,32)}
def mix(l):
    x=sum(w*(a-a.mean())/a.std() for w,a in l);x/=x.std();return np.clip(.5+x*.17,0,1)
R=mix([(1,W[4]),(.55,W[8]),(.5,per(5,1))]);Gg=mix([(1,W[8]),(.5,W[16]),(.4,per(11,2))]);B=mix([(1,W[16]),(.5,W[32]),(.3,per(22,3))]);A=mix([(1,W[7]),(.6,W[13]),(.4,W[26])])
V=np.stack([R,Gg,B,A],-1);(V*255+.5).astype(np.uint8).tofile('lib/cloud-noise.rgba')
# --- heaps: single fair-weather clouds of many sizes, with open lanes between them
def fbm(b,seed,lo=1,hi=60):
    f=np.fft.fft2(np.random.default_rng(seed).standard_normal((N,N)));q=np.fft.fftfreq(N)*N;K=np.hypot(q[:,None],q[None]);K[0,0]=1e9
    x=np.fft.ifft2(f*K**-b*(K>=lo)*(K<hi)).real;return (x-x.mean())/x.std()
M=fbm(1.5,23,2,30)*.8+fbm(1.2,29,7,60)*.6;M/=M.std();H=np.zeros((N,N),np.float32)
def dome(x,z,r,base,h):
    k=int(r/PX)+1;a=np.arange(-k,k+1);d2=(a[:,None]**2+a[None]**2)*(PX/r)**2;D=np.where(d2<1,base+h*np.sqrt(np.maximum(0,1-d2)),0).astype(np.float32)
    ix=(int(x)+a)%N;iz=(int(z)+a)%N;s=np.ix_(iz,ix);H[s]=np.maximum(H[s],D)
for r0,cnt,up in ((700,420,.8),(420,1100,.85),(300,1500,.8),(240,5000,.9),(130,16000,.9),(75,42000,.9)):
    X=rng.random((cnt,2))*N;Hs=H.copy()
    for x,z in X:
        m=M[int(z)%N,int(x)%N];h0=Hs[int(z)%N,int(x)%N]
        if r0>200 and m<.42: continue
        if r0<200 and h0<40: continue
        f=np.clip((m-.42)/1.6,0,1);r=r0*(.35+1.3*rng.random()**1.5)*(.75+.6*f)
        dome(x,z,r,(f*900 if r0>200 else max(0,h0-r*.35)),r*up)
from scipy.ndimage import map_coordinates
gz,gx=np.mgrid[0:N,0:N].astype(np.float32)
H=map_coordinates(H,[gz+fbm(1.6,41,6,70)*9+fbm(1.0,43,40,200)*2.2,gx+fbm(1.6,47,6,70)*9+fbm(1.0,53,40,200)*2.2],order=1,mode='grid-wrap').astype(np.float32)   # no perfect circles
print('H',H.min(),H.mean(),H.max(),(H>50).mean());H=np.minimum(H,2200)
B2=gaussian_filter(H,500/PX,mode='wrap')
np.concatenate([H.ravel(),B2.ravel()]).astype(np.float32).tofile('lib/cloud-height.f32')
from PIL import Image;Image.fromarray((H/H.max()*255).astype(np.uint8)).resize((700,700)).save('pic/height.png')
