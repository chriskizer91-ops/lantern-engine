"""four real neighbours, from pictures whose licence is clear, as light (no sky, no stars in front). python3 real6.py → data/parts/P6/real6.npz
   n205  NGC 205, companion of Andromeda: SDSS g r i
   m33   the Triangulum galaxy, laid flat in its own disc: GALEX near and far ultraviolet (young stars), unWISE 3.4 µm (old stars), WISE 12 µm (dust, drawn as shadow)
   cena  Centaurus A: unWISE 3.4 µm (stars), WISE 12 µm (its dust band, drawn as shadow), GALEX (young stars at the edge of the band)
   n4945 NGC 4945: the same two WISE pictures.   (the last two took the place of SkyMapper pictures)"""
import os,sys,math;HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');sys.path[:0]=[p for p in(HERE,ONE,ONE+'/scenes/galaxies') if p not in sys.path];KEEP=ONE+'/data/parts/P6/'
import numpy as np,cv2
from kit import unit;from lg import radec;import hips as _h
hips=lambda *a:_h.hips(*a)[::-1]          # north up
LU=np.array([.2126,.7152,.0722],np.float32);G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def rad(n):t=(np.arange(n)+.5-n/2)/(n/2);X,Y=np.meshgrid(t,t);return np.hypot(X,Y).astype(np.float32),X.astype(np.float32),Y.astype(np.float32)
def sky0(a,r,q=50):a=np.nan_to_num(a);return a-np.percentile(a[(r>.8)&(r<1)],q)
def nostars(a,big=11,k=4.,grow=5,keep=0.):
    """points brighter than their surroundings are filled with the light around them"""
    m=cv2.medianBlur(a.astype(np.float32),5)
    for _ in range(max(0,big//4)):m=cv2.medianBlur(m,5)
    d=a-m;n=G(np.abs(d),big*1.5)+1e-9;s=(d>k*n).astype(np.uint8);s=cv2.dilate(s,np.ones((grow,grow)));w=1-s.astype(np.float32);f=G(np.minimum(a,m+k*n)*w,2.5)/np.maximum(G(w,2.5),.05);return np.where(s>0,np.where(G(w,2.5)>.1,f,m),a).astype(np.float32)
def calm(a,X,Y,pa,q,top=1.3,core=.05,z=0.):
    """nothing brighter than `top` times the middle value of its own ring (an ellipse, long axis pa degrees from north through east, flattened q)"""
    p=math.radians(pa);u=-X*math.sin(p)-Y*math.cos(p);v=(-X*math.cos(p)+Y*math.sin(p))/q;e=np.hypot(u,v);k=np.minimum((e*60).astype(int),99);b=np.array([np.median(a[k==i]) if (k==i).sum()>8 else 0. for i in range(100)]);b=np.maximum(np.convolve(np.pad(b,1,'edge'),[.25,.5,.25],'valid'),0);o=np.interp(e*60-.5,np.arange(100),b);return np.where(e<core,a,np.minimum(a,top*o+z)).astype(np.float32),e
unitary=lambda I:(I/np.maximum((I@LU).sum(),1e-9)).astype(np.float32)
def n205(n=900,fov=.45):
    r,X,Y=rad(n);g,q,i=[sky0(hips(f'CDS/P/SDSS9/{b}',10.0918,41.6853,fov,n,n),r) for b in'gri'];S=[]
    # the sky of Andromeda and the edges of the survey's strips lie under it: a flat slope is taken away, and from two thirds of the way out it fades
    ell=np.hypot((X*math.cos(.24)-Y*math.sin(.24))/.55,(X*math.sin(.24)+Y*math.cos(.24)));out=1-np.clip((ell-.36)/.62,0,1)**2*(3-2*np.clip((ell-.36)/.62,0,1))
    for a in(g,q,i):
        a=nostars(a,17,3.5,7);a=nostars(a,9,3.5,5);k=(ell>.75)&(r<1);A=np.c_[X[k],Y[k],np.ones(k.sum())];c=np.linalg.lstsq(A,np.minimum(a[k],np.percentile(a[k],80)),rcond=None)[0];a=np.maximum(a-(c[0]*X+c[1]*Y+c[2]),0);f=np.clip((ell-.10)/.3,0,1)[...,None][...,0];a=a*(1-f)+G(a,7)*f;S.append(a*out)
    g,q,i=[calm(a,X,Y,-12.,.55,1.12,.03)[0] for a in S];l=.5*q/1.08+.5*g/.62;red=np.clip(G(i/1.42,2)/np.maximum(G(g/.62,2),1e-4),.8,1.5);k=np.clip(1-ell/.22,0,1);red=1.08+(red/np.median(red[ell<.12])-1)*.8*k      # its colour: old gold, a little paler in the middle where the youngest stars are, two small dust clouds beside the heart
    # its light is made of stars: towards the rim they stand one by one (invented grain, 7 to 30 parsecs, stronger outwards)
    q_=np.random.default_rng(8);w=[G(q_.normal(0,1,(n,n)).astype(np.float32),s_) for s_ in(1.1,2.0,4.5)];w=sum(a/a.std()*k_ for a,k_ in zip(w,(.6,.7,.35)));a_=np.clip(.05+.62*ell,0,.55);l=l*np.exp(a_*w-.5*a_*a_*.97);sp=G((q_.random((n,n))<.004).astype(np.float32)*np.minimum(q_.pareto(1.8,(n,n)),5).astype(np.float32),1.1);l=l+sp/np.percentile(sp,99.5)*G(l,6)*np.clip(ell*2.2,0,1.2)*.45
    I=l[...,None]*np.stack([1.25*red,np.ones_like(red),.66/red+.10*np.clip(1-ell/.12,0,1)],-1);return unitary(I),fov
def m33(n=640,half=10.):
    """laid flat: n points across 2*half kpc. axes: long (north-east end), and across, towards the north-west"""
    N=1000;fov=1.25;r,X,Y=rad(N);fu,nu,w1,w3=[sky0(hips(b,23.462,30.66,fov,N,N),r) for b in('CDS/P/GALEXGR6_7/FUV','CDS/P/GALEXGR6_7/NUV','CDS/P/unWISE/W1','CDS/P/allWISE/W3')]
    c=(r<.02);w1=np.where(c,w1,nostars(w1,13,4.,5));w1=calm(w1,X,Y,22.7,.59,2.2,.03)[0];st=((G(nu,1.)/np.maximum(G(fu,1.),2e-4)>25)&(G(nu,1.)>.02)).astype(np.uint8);st=cv2.dilate(st,np.ones((7,7)));nu=np.where(st>0,cv2.medianBlur(nu.astype(np.float32),5),nu);w3=np.maximum(nostars(w3-.0042*np.maximum(w1,0),9,6.,5),0)
    old=np.maximum(G(w1,1.2),0);y=np.maximum(.55*nu/.45+.45*fu/.10,0);yb=G(y,1.);d=np.clip(w3/45,0,4)
    I=old[...,None]/420*np.array([1.18,.95,.66],np.float32)+yb[...,None]*np.array([.60,.80,1.50],np.float32)*2.6+np.clip(y-G(y,5),0,1.5)[...,None]*np.array([1.05,.6,.95],np.float32)*.25;I*=np.exp(-d[...,None]*np.array([.38,.55,.75],np.float32))
    D=850.;m=radec(23.462,30.66);e=unit(np.cross([0,0,1],m));nn=np.cross(m,e);pa=math.radians(22.7);inc=math.radians(54.);A=nn*math.cos(pa)+e*math.sin(pa);B=nn*math.cos(pa-math.pi/2)+e*math.sin(pa-math.pi/2);C=B*math.cos(inc)-m*math.sin(inc)
    t=(np.arange(n)+.5-n/2)/(n/2)*half;U,Vv=np.meshgrid(t,t);P=m*D+U[...,None]*A+Vv[...,None]*C;z=P@m;x=N/2-(P@e)/z/math.tan(math.radians(fov/2))*N/2;y_=N/2-(P@nn)/z/math.tan(math.radians(fov/2))*N/2;F=cv2.remap(I.astype(np.float32),x.astype(np.float32)-.5,y_.astype(np.float32)-.5,cv2.INTER_LINEAR);R=np.hypot(U,Vv);F*=np.clip((half*.90-R)/3.2,0,1)[...,None];return unitary(np.maximum(F-.010*np.percentile(F,99.5,(0,1)),0)),A,C,half
def banded(ra,de,fov,n,k,nuv,pa,q,size):
    r,X,Y=rad(n);w1=sky0(hips('CDS/P/unWISE/W1',ra,de,fov,n,n),r);w3=sky0(hips('CDS/P/allWISE/W3',ra,de,fov,n,n),r,30);c=r<.05;w1=np.where(c,w1,nostars(nostars(w1,17,3.5,7),9,3.5,5));w1,ee=calm(w1,X,Y,pa,q,1.25 if nuv else 1.6,.04);cap=np.percentile(w1[ee<.05],50);w1=np.where(ee<.05,np.minimum(w1,cap*1.5),w1)*np.clip((size-ee)/(size*.6),0,1)**1.5;w3=np.maximum(nostars(w3-.0042*np.maximum(w1,0),9,8.,5),0);w1=np.maximum(G(w1,1.5),0)*np.clip((1-r)*2.5,0,1);t=k*np.clip(w3/np.percentile(w3,99.3),0,1.6)**.7
    I=w1[...,None]*np.array([1.18,.96,.70],np.float32)*(.10+.90*np.exp(-t[...,None]*np.array([.62,1.,1.45],np.float32)))
    if nuv:
        u=sky0(hips('CDS/P/GALEXGR6_7/NUV',ra,de,fov,n,n),r);u=nostars(u,9,5.,5)*(np.hypot(X*.6+Y*.8,(X*.8-Y*.6)*2)<.35);I=I+np.maximum(G(u,1.),0)[...,None]*np.array([.6,.8,1.5],np.float32)*np.percentile(w1,99)*.6
    return unitary(I),fov
if __name__=='__main__':
    import film;o={};o['n205'],o['n205f']=n205();o['m33'],o['m33A'],o['m33C'],o['m33h']=m33();o['cena'],o['cenaf']=banded(201.365,-43.019,.55,700,6.5,1,30.,.80,.62);o['n4945'],o['n4945f']=banded(196.364,-49.468,.45,600,2.2,0,43.,.2,.85);np.savez(KEEP+'real6.npz',**o);L=[]
    for k in('n205','m33','cena','n4945'):a=o[k];q=np.percentile(a@LU,99.5);L.append(film.look(cv2.resize(a,(600,600),interpolation=cv2.INTER_AREA)/q*1.2,vignette=0)[...,::-1]);L.append(film.look(np.repeat(np.repeat(cv2.resize(a,(50,50),interpolation=cv2.INTER_AREA),12,0),12,1)/q*1.2,vignette=0)[...,::-1])
    cv2.imwrite('/tmp/claude-0/s/325160146313/scratchpad/P6/real6.jpg',np.vstack([np.hstack(L[0::2]),np.hstack(L[1::2])]))
