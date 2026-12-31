"""what lies behind: the real galaxies (2MASS Redshift Survey), fainter ones by the right numbers, real photographs of the near ones, halo stars.
   all light in the same units as march(): 10⁹ Suns per kpc², points = L·(f/d)²"""
from lg import *;from hips import hips
from numba import njit;import csv
WEB='/home/user/lantern-engine/one_drop/data/web/gh/2mass2dome-master/2mass_catalogue/'
unitL=lambda m:10**(-.4*(np.asarray(m,float)-14.83))/1e9        # apparent brightness m → light per kpc² of distance
@njit(cache=True)
def _gal(I,x,y,c,re,ba,pa,kind):
    h,w=I.shape[:2]
    for i in range(len(x)):
        r=max(re[i],.05);R=int(min((5.5 if kind[i]==0 else 16.)*r+3,220));a=int(np.floor(x[i]));b=int(np.floor(y[i]));ca=math.cos(pa[i]);sa=math.sin(pa[i]);q=ba[i];S=4 if r<4 else 2;n=0.;s2=.50
        if a<-R or b<-R or a>=w+R or b>=h+R:continue
        T=np.zeros((2*R+1,2*R+1))
        for v in range(2*R+1):
            for u in range(2*R+1):
                t=0.
                for sv in range(S):
                    for su in range(S):
                        dx=a-R+u+(su+.5)/S-x[i];dy=b-R+v+(sv+.5)/S-y[i];p=dx*ca+dy*sa;k=(-dx*sa+dy*ca)/q;rr=math.sqrt(p*p+k*k+s2*(.55 if r<3 else .1))/r
                        t+=math.exp(-1.678*rr) if kind[i]==0 else math.exp(-5.0*(rr**.36))
                e=math.hypot(u-R,v-R)/R;t*=max(0.,1-e*e)**.7;T[v,u]=t;n+=t
        for v in range(2*R+1):
            for u in range(2*R+1):
                X=a-R+u;Y=b-R+v
                if 0<=X<w and 0<=Y<h:
                    for j in range(3):I[Y,X,j]+=c[i,j]*T[v,u]/n
def lumcol(c):return c/(c@np.array([.2126,.7152,.0722]))[...,None]
def survey():
    from astropy.io import fits
    a=fits.getdata(WEB+'catalog/2mrs_1175_done.fits');g=lambda k:np.asarray(a[k]).astype(float);t=np.array([int(x) if x.strip().lstrip('-').isdigit() else 20 for x in (str(q)[:2] for q in a['TYPE'])])
    return dict(ra=g('RA'),de=g('DEC'),K=g('MKC'),r=10**g('RISO'),ba=g('BA'),v=g('V'),t=t)
def far(c,I,seed=3,faint=18.3,dens=1.):
    """draw them all. c: camera in ICRS, kpc from the Sun"""
    r=np.random.default_rng(seed);d=np.load(CACHE) if __import__('os').path.exists(CACHE) else None
    if d is None:
        s=survey();np.savez(CACHE,**{k:v for k,v in s.items()});d=np.load(CACHE)
    n=len(d['ra']);V=np.maximum(d['v'],50);D=V/72*1000.
    t=d['t']
    early=(t<=0);m=d['K']+np.where(early,3.2,2.75);D=np.where(D<9000,np.maximum(D*.75,3500),D);ok=(d['v']>200)&(np.min([np.hypot((d['ra']-a)*np.cos(np.radians(b)),d['de']-b) for a,b in((201.365,-43.019),(196.364,-49.468),(80.9,-69.4),(13.2,-72.8),(9.742,48.337),(8.3,48.509),(10.68,41.27),(23.46,30.66),(5.07,59.3))],0)>.12);P=radec(d['ra'],d['de'],D);rng=np.random.default_rng(1)
    G=[(P[ok],m[ok],d['r'][ok]*1.05,np.clip(d['ba'][ok],.12,1),rng.uniform(0,np.pi,ok.sum()),early[ok])]
    # fainter than the survey: right numbers, invented places, gathered in groups
    half=math.degrees(math.atan(math.hypot(c.w,c.h)/2/c.f));area=2*np.pi*(1-math.cos(math.radians(half)))*3282.8;k=int(area*.42*10**(.58*(faint-14.))*dens*.55);print('faint galaxies',k,'field %.0f sq deg'%area)
    mm=faint+np.log10(r.random(k))/.58;ct=r.random(k)*(1-math.cos(math.radians(half)))+math.cos(math.radians(half));ph=r.uniform(0,2*np.pi,k);st=np.sqrt(1-ct*ct);q=st[:,None]*(np.cos(ph)[:,None]*c.R[0]+np.sin(ph)[:,None]*c.R[1])+ct[:,None]*c.R[2]
    g=r.integers(0,k,k);near=r.random(k)<.45;hub=q[g//60*60%k];q=np.where(near[:,None],hub+r.normal(0,.012,(k,3))*r.gamma(1.,1.,(k,1)),q);keep=mm>13.6;G.append((c.eye+q[keep]*1e5,mm[keep],8*10**(-.17*(mm[keep]-15))*np.exp(r.normal(0,.35,keep.sum())),r.uniform(.25,1,keep.sum()),r.uniform(0,np.pi,keep.sum()),r.random(keep.sum())<.35))
    for P,m,rs,ba,pa,e in G:
        x,y,z=c.see(P);ok=(z>0)&(x>-60)&(x<c.w+60)&(y>-60)&(y<c.h+60);x,y,m,rs,ba,pa,e,P=[a[ok] for a in(x,y,m,rs,ba,pa,e,P)]
        T=np.where(e,r.normal(4550,150,len(m)),r.normal(5900,600,len(m)));col=lumcol(kelvin(T));fl=unitL(m)*c.f**2;_gal(I,x.astype(float),y.astype(float),(col*fl[:,None]).astype(float),(rs/206264.8*c.f).astype(float),ba.astype(float),pa.astype(float),e.astype(np.int64));print(len(m),'drawn')
    return I
CACHE='/home/user/lantern-engine/one_drop/data/galaxies/2mrs.npz'
def halo(c,I,centre,n,seed=4,rmax=90.,core=6.):
    """lone giant stars in a galaxy's halo"""
    r=np.random.default_rng(seed);u=r.random(n);R=core*(np.exp(u*np.log(1+rmax/core))-1);v=r.normal(0,1,(n,3));v/=np.linalg.norm(v,axis=1,keepdims=True);P=centre+v*R[:,None];M=-2.9+r.exponential(.9,n);x,y,z=c.see(P);L=10**(-.4*(M-4.83))/1e9;d=np.maximum(z,1.);ok=(z>2.);return splat(I,x[ok],y[ok],(lumcol(kelvin(r.uniform(3700,5200,n)))*(L*(c.f/d)**2)[:,None])[ok],.60)
def photo(c,I,ra,de,dist,fov,Lsun,survey='CDS/P/Skymapper/DR4/color',ss=4,med=0,N=900,mirror=False,cut=.08,soft=0.,boost=1.,tint=None,holes=(),thr=1.5):
    """a real photograph hung in space at its true place and size. Lsun: total light in 10⁹ Suns"""
    if survey=='nasa':                    # NASA's own map of the sky, linear light
        k0=math.tan(math.radians(fov/2))*2/N;gx,gy=np.meshgrid((np.arange(N)+.5-N/2)*k0,(np.arange(N)+.5-N/2)*k0);m=radec(ra,de);e=unit(np.cross([0,0,1],m));n=np.cross(m,e);d=m-gx[...,None]*e-gy[...,None]*n;b=milkyway(d/np.linalg.norm(d,axis=-1,keepdims=True));b=np.clip(b/np.percentile(b,99.7),0,1)
    else:
        a=hips(survey,ra,de,fov,N,N,fits=False)
        if a is None:return I
        b=(a.astype(np.float32)/255)**2.2
    for hr,hd,rad in holes:                # things that only happen to stand in front
        q=N/fov;hx=N/2-(hr-ra)*math.cos(math.radians(hd))*q;hy=N/2-(hd-de)*q;yy,xx=np.mgrid[:N,:N];k=np.clip(2-np.hypot(xx-hx,yy-hy)/(rad*q),0,1)[...,None];b=b*(1-k)+np.percentile(b[np.abs(np.hypot(xx-hx,yy-hy)-rad*q*1.6)<4],10,axis=0)*k;b=b.astype(np.float32)
    b=np.stack([cv2.medianBlur((np.sqrt(b[...,j])*255).astype(np.uint8),15) for j in range(3)],-1).astype(np.float32)/255;b=b*b
    t=np.linspace(-1,1,N);X,Y=np.meshgrid(t,t);rr=np.hypot(X,Y);ring=(rr>.8)&(rr<1);bg=np.median(b[ring],0);sd=b[ring].std(0);b=np.maximum(b-bg-thr*sd,0)*np.clip((1-rr)*4,0,1)[...,None];b=cv2.GaussianBlur(b,(0,0),3 if survey!='nasa' else 5)
    P0=radec(ra,de,dist);m=P0/dist;e=unit(np.cross([0,0,1],m));n=np.cross(m,e)
    x,y,z=c.see(P0[None]);R=int(dist*math.tan(math.radians(fov/2))/z[0]*c.f*1.05)+2;x0,y0=int(x[0])-R,int(y[0])-R;w=2*R
    gx,gy=np.meshgrid(x0+(np.arange(w*ss)+.5)/ss,y0+(np.arange(w*ss)+.5)/ss);d=((gx-c.w/2)/c.f)[...,None]*c.R[0]+((c.h/2-gy)/c.f)[...,None]*c.R[1]+c.R[2]
    nn=m if abs(m@c.R[2])>.45 else unit(m*.45+c.R[2]*np.sign(m@c.R[2]));T=((P0-c.eye)@nn)/(d@nn);p=c.eye+T[...,None]*d-P0;s=N/2/(dist*math.tan(math.radians(fov/2)));u=N/2-(p@e)*s;v=N/2-(p@n)*s
    if mirror:pass
    k=max(1,int(N/(w*ss)));b2=cv2.GaussianBlur(b,(0,0),k*.5) if k>1 else b;q=cv2.remap(b2,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);q=cv2.resize(q,(w,w),interpolation=cv2.INTER_AREA)
    if tint is not None:l=q@np.array([.2126,.7152,.0722],np.float32);k=.4 if survey=='nasa' else 1.;q=q*(1-k)+l[...,None]*np.array(tint)*k
    tot=(q@np.array([.2126,.7152,.0722])).sum();q=q*(Lsun*(c.f/z[0])**2/max(tot,1e-12))*boost
    X0,Y0=max(0,x0),max(0,y0);X1,Y1=min(c.w,x0+w),min(c.h,y0+w)
    if X1>X0 and Y1>Y0:I[Y0:Y1,X0:X1]+=q[Y0-y0:Y1-y0,X0-x0:X1-x0]
    print('photo at',int(x[0]),int(y[0]),'half size',R,'px');return I
