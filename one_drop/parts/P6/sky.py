"""what stands behind and beside the two big galaxies, for a moving camera: the real galaxies of the survey, the faint ones, the Magellanic Clouds, the dwarfs, M32 and NGC 205.
   light in the units of scenes/galaxies (10⁹ Suns per kpc²; a point: Suns·(f/z)²). places ICRS, kpc from the Sun. pictures 1920 wide"""
import os,sys,math,ctypes,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');sys.path[:0]=[p for p in(HERE,ONE,ONE+'/scenes/galaxies') if p not in sys.path];KEEP=ONE+'/data/parts/P6/'
from kit import *;from lg import radec,P31,AND,to_and;import behind as BH;from behind import _gal,unitL,lumcol;from film import ss;HERE=os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(HERE+'/libpaint.so') or os.path.getmtime(HERE+'/libpaint.so')<os.path.getmtime(HERE+'/paint.c'):os.system(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC {HERE}/paint.c -o {HERE}/libpaint.so -lm')
_l=ctypes.CDLL(HERE+'/libpaint.so');_l.dots.argtypes=[ctypes.c_void_p]*2+[ctypes.c_longlong,ctypes.c_int,ctypes.c_int,ctypes.c_void_p];_l.dots.restype=None;_l.project.restype=None;_l.gas.restype=None;_P=lambda a:a.ctypes.data_as(ctypes.c_void_p);_l.project.argtypes=[ctypes.c_void_p,ctypes.c_longlong,ctypes.c_void_p,ctypes.c_void_p]+[ctypes.c_double]*3+[ctypes.c_void_p];_l.gas.argtypes=[ctypes.c_void_p]*2+[ctypes.c_longlong]+[ctypes.c_void_p]*2+[ctypes.c_double,ctypes.c_int,ctypes.c_int,ctypes.c_float,ctypes.c_float,ctypes.c_float,ctypes.c_float,ctypes.c_int,ctypes.c_void_p]
def dots(I,x,y,s,c,mv=None):
    """I float32 (h,w,3). mv: movement while the shutter is open, pixels (n,2)"""
    n=len(x);Q=np.zeros((n,5),np.float32);Q[:,0]=x;Q[:,1]=y;Q[:,2]=s
    if mv is not None:Q[:,3:]=mv
    c=np.ascontiguousarray(c,np.float32);assert I.dtype==np.float32 and I.flags['C_CONTIGUOUS'];_l.dots(Q.ctypes.data,c.ctypes.data,n,I.shape[1],I.shape[0],I.ctypes.data);return I
def gas(X,B,E,R,f,w,h,n0,n1,m0=1e9,m1=2e9,nb=7):
    o=np.empty((h,w,nb),np.float32);E,R=[np.ascontiguousarray(a,np.float64) for a in(E,R)];_l.gas(_P(X),_P(B),len(X),_P(E),_P(R),f,w,h,n0,n1,m0,m1,nb,_P(o));return o
def see3(c,P):
    """see() for many points kept as 32-bit numbers"""
    P=np.ascontiguousarray(P,np.float32);o=np.empty((len(P),3),np.float32);E,R=[np.ascontiguousarray(a,np.float64) for a in(c.eye,c.R)];_l.project(_P(P),len(P),_P(E),_P(R),c.f,c.w/2,c.h/2,_P(o));return o[:,0],o[:,1],o[:,2]
def see(c,P):q=(P-c.eye)@c.R.T;z=q[:,2];k=c.f/np.where(z>1e-9,z,np.nan);return c.w/2+q[:,0]*k,c.h/2-q[:,1]*k,z
# ---------------------------------------------------------------- the survey, and fainter ones by the right numbers
def faint(eye,R,f,w,h,seed,n_real_in):
    """exactly the faint galaxies of behind.far() for one still"""
    r=np.random.default_rng(seed);half=math.degrees(math.atan(math.hypot(w,h)/2/f));area=2*np.pi*(1-math.cos(math.radians(half)))*3282.8;k=int(area*.42*10**(.58*(18.3-14.))*.55)
    mm=18.3+np.log10(r.random(k))/.58;ct=r.random(k)*(1-math.cos(math.radians(half)))+math.cos(math.radians(half));ph=r.uniform(0,2*np.pi,k);st=np.sqrt(1-ct*ct);q=st[:,None]*(np.cos(ph)[:,None]*R[0]+np.sin(ph)[:,None]*R[1])+ct[:,None]*R[2]
    g=r.integers(0,k,k);near=r.random(k)<.45;hub=q[g//60*60%k];q=np.where(near[:,None],hub+r.normal(0,.012,(k,3))*r.gamma(1.,1.,(k,1)),q);keep=mm>13.6;P=eye+q[keep]*1e5;m=mm[keep];n=keep.sum();rs=8*10**(-.17*(m-15))*np.exp(r.normal(0,.35,n));ba=r.uniform(.25,1,n);pa=r.uniform(0,np.pi,n);e=r.random(n)<.35;return P,m,rs,ba,pa,e,r
def catalogue():
    p=KEEP+'far.npz'
    if not os.path.exists(p):
        import path;from scipy.spatial import cKDTree;d=np.load(BH.CACHE);V_=np.maximum(d['v'],50);D=V_/72*1000.;t=d['t'];early=t<=0;m=d['K']+np.where(early,3.2,2.75);D=np.where(D<9000,np.maximum(D*.75,3500),D);ok=(d['v']>200)&(np.min([np.hypot((d['ra']-a)*np.cos(np.radians(b)),d['de']-b) for a,b in((201.365,-43.019),(196.364,-49.468),(80.9,-69.4),(13.2,-72.8),(9.742,48.337),(8.3,48.509),(10.68,41.27),(23.46,30.66),(5.07,59.3))],0)>.12);n0=len(D);pa=np.random.default_rng(1).uniform(0,np.pi,ok.sum())
        u=radec(d['ra'],d['de']);z=np.load(ONE+'/data/web/real.npz');pw=z['p'].astype(float)*1000;dw=np.linalg.norm(pw,axis=1);e,j=cKDTree(pw/dw[:,None]).query(u);D2=np.where(e<2e-4,dw[j],D);print('found in the web list',(e[ok]<2e-4).mean())      # the same galaxy, with the distance the superclusters picture uses
        o=dict(u=u[ok],D1=D[ok],D2=D2[ok],m=m[ok],rs=d['r'][ok]*1.05,ba=np.clip(d['ba'][ok],.12,1),pa=pa,e=early[ok]);r0=np.random.default_rng(77);o['T']=np.where(o['e'],r0.normal(4550,150,ok.sum()),r0.normal(5900,600,ok.sum()))
        for nm,T,seed in(('9',162.1,8),('10',180.,3)):
            c=path.cam(T);x,y,zz=see(c,o['u']*o['D1'][:,None]);inn=(zz>0)&(x>-60)&(x<1980)&(y>-60)&(y<864);P,mm,rs,ba,pa,ee,r=faint(c.eye,c.R,c.f,1920,804,seed,0);r.normal(size=0);a=r.normal(4550,150,inn.sum());b=r.normal(5900,600,inn.sum())
            if nm=='10':o['T'][inn]=np.where(o['e'][inn],a,b)
            x,y,zz=see(c,P);i2=(zz>0)&(x>-60)&(x<1980)&(y>-60)&(y<864);P,mm,rs,ba,pa,ee=[q[i2] for q in(P,mm,rs,ba,pa,ee)];a=r.normal(4550,150,len(mm));b=r.normal(5900,600,len(mm));o|={k+nm:v for k,v in dict(P=P,m=mm,rs=rs,ba=ba,pa=pa,e=ee,T=np.where(ee,a,b)).items()};print('faint',nm,len(mm))
        # the lens opens after still 10: more of the same outside its frame
        c=path.cam(180.);R=c.R;f=960/math.tan(math.radians(31));P,mm,rs,ba,pa,ee,r=faint(c.eye,R,f,1920,900,21,0);x,y,zz=see(c,P);i=~((x>-60)&(x<1980)&(y>-60)&(y<864))&(mm<17.6);o|={k+'x':v[i] for k,v in dict(P=P,m=mm,rs=rs,ba=ba,pa=pa,e=ee,T=np.where(ee,r.normal(4550,150,len(mm)),r.normal(5900,600,len(mm)))).items()};print('faint outside',i.sum());np.savez(p,**o)
    z=np.load(p);o={k:z[k] for k in z.files}
    for k in('','9','10','x'):o['c'+k]=lumcol(kelvin(o['T'+k]))
    return o
LIFT=lambda T:1+3.4*float(ss(182.5,187.5,T))                                # in the emptiest stretch the exposure of the far galaxies rises: the eye gets used to the dark
class Sky:
    def __init__(s):s.o=catalogue();s.tex={}
    def ovals(s,I,c,P,flux,rs_px,ba,pa,e,col):
        x,y,z=see(c,P);ok=(z>0)&(x>-60)&(x<c.w+60)&(y>-60)&(y<c.h+60)&(flux>0);J=np.zeros_like(I,np.float64);_gal(J,x[ok],y[ok],(col*flux[:,None])[ok],rs_px[ok].astype(float),ba[ok].astype(float),pa[ok].astype(float),e[ok].astype(np.int64));I+=J.astype(np.float32);return ok.sum()
    def far(s,I,c,T,real=1.,made=1.,lod=None):
        """all distant galaxies. real, made: how much of the light of the survey's galaxies and of the invented faint ones"""
        o=s.o;sum_=I;I=np.zeros_like(I);k=float(ss(165.,178.,T));b=float(ss(180.5,184.5,T));D=np.exp(np.log(o['D1'])*(1-k)+np.log(o['D2'])*k);P=o['u']*D[:,None];f2=c.f**2;q=1.
        if real>0:
            if b>0:q=(D/np.maximum(np.linalg.norm(P-c.eye,axis=1),200.))**b
            w=real*LIFT(T);s.ovals(I,c,P,unitL(o['m'])*f2*q*q*w,o['rs']/206264.8*c.f*q,o['ba'],o['pa'],o['e'],o['c'])
        for nm,w in(('9',1-float(ss(166,176,T))),('10',float(ss(166,176,T))),('x',float(ss(180.2,182.5,T)))):
            w*=made*(1+.3*(LIFT(T)-1))                                       # the invented ones less: they must not look like a field of stars
            if w>0:s.ovals(I,c,o['P'+nm],unitL(o['m'+nm])*f2*w,o['rs'+nm]/206264.8*c.f,o['ba'+nm],o['pa'+nm],o['e'+nm],o['c'+nm])
        k=float(ss(163.2,166.5,T))                                          # a point that wanders from pixel to pixel twinkles: a little softer, a little more light, and it is quiet. (at still 09 exactly as there)
        if k>0:I=cv2.GaussianBlur(I,(0,0),.85*k*c.w/1920+.01)*np.float32(1+.35*k)
        sum_+=I;return sum_
    # ---------------------------------------------------------------- real photographs hung in space
    def texture(s,key,ra,de,fov,survey='CDS/P/Skymapper/DR4/color',N=900,tint=None,holes=(),thr=1.5):
        """the cleaning of behind.photo(), once"""
        p=KEEP+f'photo_{key}.npy'
        if not os.path.exists(p):
            if survey=='nasa':
                k0=math.tan(math.radians(fov/2))*2/N;gx,gy=np.meshgrid((np.arange(N)+.5-N/2)*k0,(np.arange(N)+.5-N/2)*k0);m=radec(ra,de);e=unit(np.cross([0,0,1],m));n=np.cross(m,e);d=m-gx[...,None]*e-gy[...,None]*n;b=milkyway(d/np.linalg.norm(d,axis=-1,keepdims=True));b=np.clip(b/np.percentile(b,99.7),0,1)
            else:b=(BH.hips(survey,ra,de,fov,N,N,fits=False).astype(np.float32)/255)**2.2
            for hr,hd,rad in holes:q=N/fov;hx=N/2-(hr-ra)*math.cos(math.radians(hd))*q;hy=N/2-(hd-de)*q;yy,xx=np.mgrid[:N,:N];k=np.clip(2-np.hypot(xx-hx,yy-hy)/(rad*q),0,1)[...,None];b=b*(1-k)+np.percentile(b[np.abs(np.hypot(xx-hx,yy-hy)-rad*q*1.6)<4],10,axis=0)*k;b=b.astype(np.float32)
            b=np.stack([cv2.medianBlur((np.sqrt(b[...,j])*255).astype(np.uint8),15) for j in range(3)],-1).astype(np.float32)/255;b=b*b;t=np.linspace(-1,1,N);X,Y=np.meshgrid(t,t);rr=np.hypot(X,Y);ring=(rr>.8)&(rr<1);bg=np.median(b[ring],0);sd=b[ring].std(0);b=np.maximum(b-bg-thr*sd,0)*np.clip((1-rr)*4,0,1)[...,None];b=cv2.GaussianBlur(b,(0,0),3 if survey!='nasa' else 5).astype(np.float32)
            if tint is not None:l=b@LU32;k=.4 if survey=='nasa' else 1.;b=b*(1-k)+l[...,None]*np.array(tint,np.float32)*k
            np.save(p,b.astype(np.float32))
        b=np.load(p);L=[b]
        while L[-1].shape[0]>16:L.append(cv2.resize(L[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        return L
    def photo(s,I,c,key,ra,de,dist,fov,Lsun,w=1.,**k):
        if key not in s.tex:s.tex[key]=s.texture(key,ra,de,fov,**k)
        P0=radec(ra,de,dist);m=P0/dist;e=unit(np.cross([0,0,1],m));n=np.cross(m,e);x,y,z=see(c,P0[None]);h=dist*math.tan(math.radians(fov/2))
        if not z[0]>h*1.2 or w<=0:return
        R=h/z[0]*c.f
        if not(-R<x[0]<c.w+R and -R<y[0]<c.h+R):return
        # the flat photograph stands across the old line of sight; seen from the side it leans towards us, as in behind.photo()
        a=m@c.R[2];nn=m if abs(a)>.45 else unit(m*.45+c.R[2]*np.sign(a));W=[]
        for u,v in((1,1),(-1,1),(-1,-1),(1,-1)):q=u*h*e+v*h*n;W.append(P0+q-m*((q@nn)/(m@nn)))
        X,Y,Z=see(c,np.array(W));L=s.tex[key];N=L[0].shape[0];src=np.array([[0,0],[N,0],[N,N],[0,N]],float);l=0
        while l<len(L)-1 and L[l+1].shape[0]>=1.5*R*2:l+=1
        T=L[l];g=T.shape[0]/N;x0,y0=int(x[0]-R*1.2)-3,int(y[0]-R*1.2)-3;ww=int(2.4*R)+6;H=cv2.getPerspectiveTransform((src*g-.5).astype(np.float32),np.stack([X-x0-.5,Y-y0-.5],1).astype(np.float32));q=cv2.warpPerspective(T,H,(ww,ww),flags=cv2.INTER_AREA);tot=float((q@LU32).sum());q=q*(Lsun*(c.f/z[0])**2/max(tot,1e-12))*w;paste(I,q,x0,y0)
    def clouds(s,I,c,T,far=1.):
        s.photo(I,c,'cena',201.365,-43.019,3800,.55,30.,far,tint=(1.18,.96,.80));s.photo(I,c,'n4945',196.364,-49.468,3700,.45,16.,far,tint=(1.08,.98,.84))
        w=float(ss(163.,170.,T))*(.72+.28*float(ss(171.5,178.,T)))      # they come into the frame only later; still 09 does not have them
        s.photo(I,c,'lmc',80.894,-69.4,49.6,12,1.8,w,survey='nasa',tint=(.92,.98,1.25),thr=.1);s.photo(I,c,'smc',13.187,-72.829,62.4,7,.45,w,survey='nasa',tint=(.86,.99,1.35),holes=((6.02,-72.08,.42),(15.81,-70.85,.18)),thr=.1)
        for ra,de,d,M,re,ba,pa in DW:
            x,y,z=see(c,radec(ra,de,d)[None])
            if z[0]>20 and -50<x[0]<c.w+50 and -50<y[0]<c.h+50:J=np.zeros(I.shape);_gal(J,x,y,lumcol(kelvin(4900))*(10**(-.4*(M-4.83))/1e9*(c.f/z[0])**2)*w,np.array([re/z[0]*c.f]),np.array([ba]),np.array([pa]),np.array([0]));I+=J.astype(np.float32)
DW=[(15.039,-33.709,86,-11.1,.28,.7,1.),(39.997,-34.449,147,-13.4,.71,.7,.7),(260.05,57.915,76,-8.8,.22,.7,1.5),(227.285,67.22,76,-8.8,.18,.5,.9),(100.4,-50.97,105,-9.1,.25,.67,1.1),(153.26,-1.615,86,-9.3,.7,.65,1.),(152.117,12.306,254,-12.0,.25,.8,1.3),(168.37,22.152,233,-9.8,.18,.87,.2),(296.236,-14.789,459,-15.2,.55,.7,0.),(16.199,2.118,755,-15.2,1.5,.9,.8),(9.742,48.337,617,-14.8,.46,.85,.6),(8.3,48.509,712,-14.6,.62,.6,.4),(10.0*1.1415,38.038,745,-12.,.6,.78,.4),(8.89,36.498,748,-10.,.48,.5,.7),(13.22,43.196,766,-8.1,.56,.9,.1)]
LU32=np.array([.2126,.7152,.0722],np.float32)
def paste(I,q,x0,y0,A=None):
    h,w=q.shape[:2];X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(I.shape[1],x0+w),min(I.shape[0],y0+h)
    if X1<=X0 or Y1<=Y0:return
    v=np.s_[Y0:Y1,X0:X1];u=np.s_[Y0-y0:Y1-y0,X0-x0:X1-x0]
    if A is not None:I[v]*=A[u]
    I[v]+=q[u]
def halo_points(centre,n,seed=4,rmax=90.,core=6.):
    r=np.random.default_rng(seed);u=r.random(n);R=core*(np.exp(u*np.log(1+rmax/core))-1);v=r.normal(0,1,(n,3));v/=np.linalg.norm(v,axis=1,keepdims=True);P=centre+v*R[:,None];M=-2.9+r.exponential(.9,n);return P,(lumcol(kelvin(r.uniform(3700,5200,n)))*(10**(-.4*(M-4.83))/1e9)[:,None]).astype(np.float32)
def companion_points():
    """M32 and NGC 205 as in andromeda.companions: smooth light and single stars"""
    o=[]
    for ra,de,d,L,re,ba,pa,k,T in [(10.0918,41.6853,824.,.33,.55,.52,170.,0,5000),(10.6743,40.8652,785.,.32,.11,.86,170.,1,4500)]:
        L=L if k else L*.55;P=radec(ra,de,d);m=P/d;e=unit(np.cross([0,0,1],m));n=np.cross(m,e);ax=n*math.cos(math.radians(pa))+e*math.sin(math.radians(pa));r=np.random.default_rng(int(ra));j=5000;g=r.gamma(2,re/1.678,j);t=r.uniform(0,2*np.pi,j);X=ax*(g*np.cos(t))[:,None]+np.cross(m,ax)*(g*np.sin(t)*ba)[:,None]+m*(r.normal(0,1,j)*g*.4)[:,None]+P;M=-2.6+r.exponential(.5,j);o.append(dict(P=P,L=L,re=re,ba=ba,ax=ax,k=k,T=T,X=X,c=(lumcol(kelvin(r.uniform(3600,4900,j)))*(10**(-.4*(M-4.83))/1e9)[:,None]).astype(np.float32)))
    return o
