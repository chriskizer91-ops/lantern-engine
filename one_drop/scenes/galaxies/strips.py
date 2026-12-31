"""straighten the arms of real galaxies into strips: along the arm (→ outward), across it (up = outer side).
   strips.npz-like files data/galaxies/strip_<name>.npy (across, along, 4): blue light, dust, pink gas, picture weight. 10 pc per pixel"""
import sys,numpy as np,cv2
from scipy.interpolate import PchipInterpolator
from layers import smooth,envelope
DD='/home/user/lantern-engine/one_drop/data/galaxies/';P='/home/user/lantern-engine/one_drop/data/galaxies/work/';PX=.010
# ridge of the dust lane: (angle°, r kpc), inside → outside; angle from +x towards +y (down) in pair_<galaxy>
R={'N1566a':[(352,2.75),(330,2.95),(315,3.3),(300,3.95),(285,4.5),(270,4.95),(255,5.5),(240,6.3),(230,7.3),(220,8.3),(205,9.6),(192,10.6)],
   'N1566b':[(245,2.75),(210,2.85),(180,2.8),(165,2.8),(150,3.0),(135,3.25),(120,3.75),(110,4.3),(100,4.75),(90,5.1),(75,5.8),(60,6.6),(45,7.4),(25,8.3),(5,9.6)],
   'N1300a':[(362,6.3),(345,7.4),(330,7.7),(300,7.0),(270,6.9),(240,7.2),(215,8.4),(200,9.6),(180,11.)],
   'N1300b':[(182,6.2),(165,7.1),(150,7.0),(120,6.7),(95,7.0),(75,7.8),(55,8.9),(40,9.9),(15,11.)],
   'N1672a':[(-25,1.9),(0,2.6),(20,3.6),(35,5.0),(45,6.4),(55,8.0),(65,10.),(78,12.5)],
   'N1672b':[(120,4.6),(150,4.9),(175,5.3),(190,5.9),(205,7.),(220,8.2),(240,9.6),(258,11.5)],
   'N4254a':[(400,2.1),(370,2.25),(340,2.45),(310,2.75),(285,3.05),(262,3.5),(240,4.2),(215,4.7),(190,5.4),(170,6.4)],
   'N4254b':[(200,2.0),(170,2.35),(140,2.7),(110,3.1),(80,3.5),(60,3.9),(40,4.4),(20,5.0),(0,5.9),(-15,6.8)],
   'N628a':[(200,1.9),(170,2.0),(140,2.05),(110,2.1),(80,2.25),(55,2.6),(35,3.0),(15,3.4),(-5,3.9),(-20,4.6)],
   'N628b':[(430,1.6),(400,1.7),(370,1.75),(340,1.9),(310,2.05),(285,2.3),(260,2.6),(235,2.9),(210,3.3),(190,3.7),(170,4.5)],
   'N4535a':[(128,3.4),(150,3.5),(180,3.6),(200,4.2),(220,4.9),(240,5.8),(262,7.2)],
   'N4535b':[(305,3.2),(330,3.4),(355,3.7),(380,4.4),(400,5.0),(420,5.6),(445,6.6)],
   'M101a':[(100,2.0),(125,2.3),(150,2.75),(175,3.3),(200,3.75),(230,4.1),(260,4.3),(290,4.75),(315,5.4),(340,6.2),(360,7.0),(380,8.4),(400,9.8),(425,11.6)],
   'M101b':[(0,3.1),(30,3.7),(60,4.6),(90,5.3),(115,6.0),(140,6.9),(165,8.0),(190,9.4),(210,10.8)],
   'M101c':[(120,3.0),(150,3.9),(180,5.2),(200,6.2),(220,6.7),(240,7.6),(262,8.4),(285,9.1),(300,10.),(315,11.6)],
   'M101d':[(230,1.75),(260,2.05),(290,2.7),(320,3.2),(350,3.6),(380,3.9),(410,4.2),(435,4.7),(460,5.7),(480,6.7),(500,7.9)]}
def field(n):
    """whole galaxy in layers: blue light, dust, pink, valid light, valid dust"""
    import os;f=DD+f'field_{n}.npy'
    if os.path.exists(f):return np.load(f).astype(np.float32)
    if n=='M101':h=np.load(DD+'src_M101.npy');w=np.full_like(h,np.nan)
    else:o=np.load(DD+f'pair_{n}.npy').astype(np.float32);h,w=o[...,:3],o[...,3:]
    H=h.shape[0];yy,xx=np.mgrid[:H,:H];r=np.hypot(xx-H/2+.5,yy-H/2+.5);k=(r/12).astype(int);nb=k.max()+1
    def prof(l,ok,q=50):
        p=np.array([np.percentile(l[(k==i)&ok][::5],q) if ((k==i)&ok).sum()>200 else np.nan for i in range(nb)]);g=np.isfinite(p);p=np.interp(np.arange(nb),np.arange(nb)[g],p[g]);p=np.convolve(np.pad(p,15,'edge'),np.ones(31)/31,'valid');return np.interp(r/12-.5,np.arange(nb),p).astype(np.float32)
    ok=np.isfinite(h).all(-1);ok=cv2.erode(ok.astype(np.uint8),np.ones((13,13)))>0
    if ok.any():
        a=cv2.GaussianBlur(np.where(ok,h[...,2],0),(0,0),.6);fl=np.percentile(a[ok],50)*.15;l=np.log(np.maximum(np.where(ok,a,fl),0)+fl);l-=prof(l,ok);l=np.where(ok,np.clip(l,-3,4),0);l-=.75*smooth(l,ok,250);E=envelope(l,ok);To=np.maximum(E-l-.03,0)*ok
        pk=np.maximum(np.minimum(h[...,0],h[...,2])-h[...,1]*1.02,0);pk=np.where(ok,pk/(np.nanpercentile(h[...,1],50)+h[...,1]*.0),0);E=np.exp(E)
    else:E=np.ones((H,H),np.float32);To=pk=E*0
    okw=np.isfinite(w).all(-1);okw=cv2.erode(okw.astype(np.uint8),np.ones((21,21)))>0
    if n=='N628':okw&=~((r>420)&(yy-xx*0>H*.0)&False)
    if okw.any():
        d=np.where(okw,np.maximum(.45*w[...,0]+.75*w[...,1]-.8*w[...,2],0),0);p=prof(d,okw,70);p=np.maximum(p,np.percentile(p,20)*.5);D=d/(p+.02*p.max());s=smooth(D,okw,250);D=D/np.maximum(s,.15)**.6
    else:D=To/.35;okw=ok
    o=np.stack([E,D,pk,ok.astype(np.float32),okw.astype(np.float32),To],-1).astype(np.float16);np.save(f,o);return o.astype(np.float32)
def curve(pts,ds=.010,sm=1):
    """dense points along an arm: x, y, nx, ny every ds kpc. n = outward side"""
    a=np.array(pts,float);t=np.radians(a[:,0]);L=np.log(a[:,1]);u=np.arange(len(a));f=PchipInterpolator(np.sign(t[-1]-t[0])*t,L);T=np.linspace(t[0],t[-1],6000);l=f(np.sign(t[-1]-t[0])*T);from scipy.ndimage import gaussian_filter1d;l=gaussian_filter1d(l,150,mode='nearest');r=np.exp(l);x=r*np.cos(T);y=r*np.sin(T);s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))];S=np.arange(0,s[-1],ds);x=np.interp(S,s,x);y=np.interp(S,s,y);X=gaussian_filter1d(x,60,mode='nearest');Y=gaussian_filter1d(y,60,mode='nearest');tx=np.gradient(X);ty=np.gradient(Y);q=np.hypot(tx,ty);nx,ny=ty/q,-tx/q;g=np.sign(nx*x+ny*y);g=np.where(g==0,1,g);g=np.sign(np.median(g));return x,y,nx*g,ny*g,S
def strip(n,half=2.6):
    g=n[:-1];F=field(g);H=F.shape[0];x,y,nx,ny,S=curve(R[n]);d=np.arange(half,-half,-PX)[:,None];mx=((x+d*nx)/PX+H/2-.5).astype(np.float32);my=((y+d*ny)/PX+H/2-.5).astype(np.float32);o=np.stack([cv2.remap(F[...,j],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT) for j in range(6)],-1);return np.maximum(o,0)
if __name__=='__main__':
    I=[]
    for n in sys.argv[1:] or R:
        o=strip(n);np.save(DD+f'strip_{n}.npy',o.astype(np.float16));a=np.clip(o[...,0]/5,0,1)**.6;b=np.clip(o[...,1]/3,0,1);c=np.clip(o[...,2]*1.5,0,1);v=(np.stack([a,a*.8+.0*b,a],-1)*o[...,3:4]*255).astype(np.uint8);v[...,1]=np.clip(v[...,1]-c*120*0,0,255);v[...,0]=np.clip(v[...,0]+c*200,0,255);w=(np.repeat(b[...,None],3,2)*o[...,4:5]*255).astype(np.uint8)
        q=np.vstack([v,w]);q=cv2.resize(q,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA);z=np.zeros((q.shape[0],1300,3),np.uint8);m=min(1300,q.shape[1]);z[:,:m]=q[:,:m];cv2.putText(z,f'{n} {o.shape[1]*PX:.0f}kpc',(5,20),0,.6,(255,255,0),1);I.append(z);print(n,o.shape,flush=True)
    while len(I)%2:I.append(I[0]*0)
    cv2.imwrite(P+'strips.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)])[...,::-1])
