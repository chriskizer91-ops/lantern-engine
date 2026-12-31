"""P6 at full size (FILM=final). the road, the galaxies and the order of things are those of picture.py; here is what full size asks for:
   - the soft light of the two great galaxies is walked with four rays for every point of the picture, for key pictures 4 to 12 frames apart; between two keys it is slid through the plane of the disc and the two are blended (they fit to a fraction of a point)
   - the single stars are drawn fresh for every frame, a touch rounder than in the stills while they creep, so that they do not twinkle
   - real pictures of NGC 205, M33, Centaurus A and NGC 4945 (real6.py) ; 36 more photographs among the passing galaxies (more.py) ; Andromeda's dust from WISE only (dust31.py)
   python3 final.py full NAME T T …      full-size pictures to look at      python3 final.py run T N name     N neighbouring frames
   python3 final.py go i minutes=9       draws what is missing in final/P6. several may run side by side (i = 0, 1, 2 …: where to begin). the same command carries on"""
import os,sys,math,time;os.environ.setdefault('FILM','final')
from picture import *;import picture as PI;HERE=os.path.dirname(os.path.abspath(__file__));KEEP=ONE+'/data/parts/P6/'
from lg import radec;from kit import unit;from behind import _gal
cv2.setNumThreads(int(os.environ.get('HEAVY_CORES','1')));LOOKAT='/tmp/claude-0/s/325160146313/scratchpad/P6/'
SH0=SH
SOFT=lambda T:.60+.10*float(ss(163.,164.5,T))-.08*float(ss(168.5,170.,T))                       # roundness of single stars, points of the picture
FAR=lambda T:.50*float(ss(163.2,166.5,T))                                   # the same for the distant galaxies
# the frames at which the soft light is walked
KEY={'mw':list(range(3876,4045,12))+list(range(4050,4152,6)),'m31':list(range(4168,4248,4))+list(range(4248,4440,6))};MELT=(4134,4146),(4418,4430)          # last: from these frames to these the small ready picture takes over
def reaches(k,rays,R,h=.55):
    """does this ray go through the disc?"""
    o=np.zeros(rays.shape[:-1],bool);e=k.eye
    for z in(-h,-h/2,0,h/2,h):t=(z-e[2])/np.where(np.abs(rays[...,2])<1e-6,1e-6,rays[...,2]);o|=(t>0)&(np.hypot(e[0]+t*rays[...,0],e[1]+t*rays[...,1])<R)
    return o
if not os.path.exists(HERE+'/libpaintf.so') or os.path.getmtime(HERE+'/libpaintf.so')<os.path.getmtime(HERE+'/paintf.c'):os.system(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC {HERE}/paintf.c -o {HERE}/libpaintf.so -lm')
import ctypes,sky as SK;_f=ctypes.CDLL(HERE+'/libpaintf.so');_f.dots.argtypes=[ctypes.c_void_p]*2+[ctypes.c_longlong,ctypes.c_int,ctypes.c_int,ctypes.c_void_p];_f.dots.restype=None
def dots(I,x,y,s,c,mv=None):
    """round points that move while the shutter opens and closes softly"""
    n=len(x);Q=np.zeros((n,5),np.float32);Q[:,0]=x;Q[:,1]=y;Q[:,2]=s
    if mv is not None:Q[:,3:]=mv
    c=np.ascontiguousarray(c,np.float32);assert I.dtype==np.float32 and I.flags['C_CONTIGUOUS'];_f.dots(Q.ctypes.data,c.ctypes.data,n,I.shape[1],I.shape[0],I.ctypes.data);return I
def shutter(n):
    """n moments while it is open (share of SH, weight)"""
    o=(np.arange(n)+.5)/n-.5;w=np.cos(np.pi*o)**2 if n>1 else np.ones(1);return list(zip(o*(1.36 if n>1 else 1),(w/w.sum()).astype(np.float32)))
def put(I,a,x,y,w,ang,mir,gain,dx=0.,dy=0.):
    """as stream.put, with the soft shutter"""
    n=a.shape[0];k=w/n;a=a[:,::-1] if mir else a;a=cv2.GaussianBlur(a,(0,0),max(.01,.30/k)) if k<1 else a;t=np.radians(ang);m=int(np.ceil(w*1.05+1.36*(abs(dx)+abs(dy))))+8;c,q=k*np.cos(t),k*np.sin(t);X0,Y0=int(np.floor(x-m/2)),int(np.floor(y-m/2));xa,ya,xb,yb=max(X0,0),max(Y0,0),min(X0+m,I.shape[1]),min(Y0+m,I.shape[0])
    if xb<=xa or yb<=ya:return
    cc=(n-1)/2;M=np.array([[c,-q,0],[q,c,0]])
    for o,g in shutter(min(int(max(abs(dx),abs(dy))/1.2)+1,40)):M[:,2]=[x+dx*o-xa-.5-(c-q)*cc,y+dy*o-ya-.5-(q+c)*cc];I[ya:yb,xa:xb]+=cv2.warpAffine(a,M,(xb-xa,yb-ya),flags=cv2.INTER_LINEAR)*np.float32(gain*g)
ST.put=put
class BigF(Big):
    def __init__(s,name,A,O,radius,turn):s.A,s.O,s.rad,s.name=A,O,radius,name;s.veils={};s.turn=turn;s.ready=None;s.keys={};s.soft=.60
    def __getattr__(s,k):
        """the maps are read only when they are needed, and let go when not"""
        if k not in('d','C'):raise AttributeError(k)
        s.d=Disc(s.name);s.C=s.d.C*s.d.Q[:,None]
        if s.name=='m31':k_=(s.d.P[:,0]<-20.2)&(s.d.P[:,1]<-4);s.C[k_]*=.3            # one lone star cloud off the far end, outside the frame of still 10: it looked like a crumb
        return s.__dict__[k]
    def rest(s):
        for k in('d','C'):s.__dict__.pop(k,None)
        s.keys={};s.veils={}
    def walk(s,n):
        """the soft light at frame n, twice as wide and high as the picture"""
        if n in s.keys:return s.keys[n]
        for m in sorted(s.keys):
            if len(s.keys)>1:del s.keys[m]
        k=inframe(cam(n/24),s.A,s.O,3840);z=np.linalg.norm(k.eye);px=z/k.f;lod=1
        while lod<8 and s.d.px*lod*2<px*.75:lod*=2
        q=inframe(cam(n/24),s.A,s.O,960);O,A=s.d.light(q,1,seed=1,k=lod);r=q.rays();m=cv2.dilate(reaches(q,r,21.8 if s.name=='m31' else 17.5).astype(np.uint8),np.ones((5,5)));O,A=[cv2.resize(a,(3840,1608),interpolation=cv2.INTER_CUBIC) for a in(O,A)];M=s.d.lod[lod];X=(np.arange(3840)+.5-1920)/k.f;Y=(804-(np.arange(1608)+.5))/k.f
        for a in range(0,1608,48):
            g=np.repeat(np.repeat(m[a//4:a//4+12],4,0),4,1)>0
            if not g.any():continue
            y,x=np.nonzero(g);d=X[x][:,None]*k.R[0]+Y[a+y][:,None]*k.R[1]+k.R[2];d/=np.linalg.norm(d,axis=1,keepdims=True);o,t=PI_march(np.asarray(k.eye,float),d,M.Y,M.T,M.Yb,M.Tb,M.Z0,M.W,M.Ag,M.px,M.p,*M.col,M.q,1+a);O[a+y,x]=o;A[a+y,x]=t
        s.keys[n]=(O.astype(np.float32),np.clip(A,0,1).astype(np.float32),plane(inframe(cam(n/24),s.A,s.O),2.));return s.keys[n]
    def soft_light(s,c,T):
        """its light and what it lets through, at the size of the picture, as the open shutter sees it"""
        K=KEY[s.name];n=T*24;i=int(np.clip(np.searchsorted(K,n,side='right')-1,0,len(K)-2));a,b=K[i],K[i+1];u=float(np.clip((n-a)/(b-a),0,1));P=[(s.walk(k),w) for k,w in((a,1-u),(b,u)) if w>1e-6];M=lambda t:plane(inframe(cam(t),s.A,s.O),2.)
        r=np.array([[0,0,1],[s.rad*.6,0,1],[0,s.rad*.6,1],[-s.rad*.6,0,1],[0,-s.rad*.6,1]],float).T;p=lambda m:(lambda q:np.where((q[2]>.5)&(np.abs(q[0]/q[2]-1920)<2400)&(np.abs(q[1]/q[2]-804)<1200),q[:2]/q[2],np.nan))(m@r);v=np.nan_to_num(np.nanmax(np.abs(p(M(T+SH/2))-p(M(T-SH/2)))) if np.isfinite(p(M(T-SH/2))+p(M(T+SH/2))).any() else 40.);N=int(np.clip(math.ceil(v/4.5),1,12))
        O=np.zeros((1608,3840,3),np.float32);A=np.zeros_like(O);W=np.zeros((1608,3840),np.float32)
        for o_,g_ in shutter(N):
            m=np.linalg.inv(M(T+SH*o_))
            for (o,q,mk),w in P:
                w=w*g_
                h=mk@m;f=dict(flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
                if len(P)>1:g=cv2.warpPerspective(s.edge(),h,(3840,1608),borderMode=cv2.BORDER_CONSTANT,**f)*w+1e-5*w;W+=g;g=g[...,None]
                else:g=w;W+=w
                O+=cv2.warpPerspective(o,h,(3840,1608),borderMode=cv2.BORDER_REPLICATE,**f)*g;A+=cv2.warpPerspective(q,h,(3840,1608),borderMode=cv2.BORDER_REPLICATE,**f)*g
        W=1/W[...,None];return [cv2.resize(a*W,(1920,804),interpolation=cv2.INTER_AREA) for a in(O,A)]
    def edge(s):
        """what an earlier key does not show yet comes from the later one alone: soft border"""
        if not hasattr(s,'_e'):y,x=np.mgrid[:1608,:3840].astype(np.float32);s._e=np.clip(np.minimum(np.minimum(x,3839-x),np.minimum(y,1607-y))/120,0,1);s._e=s._e*s._e*(3-2*s._e)
        return s._e
    def fresh(s,I,c,T,w=1.):
        O,A=s.soft_light(c,T);s.A3=A;J=s.stars(I*A+np.maximum(O,0),c,T);return J
    def stars(s,I,c,T,q=1.):
        k=inframe(c,s.A,s.O);x,y,z=see3(k,s.d.P);ok=np.where((z>.3)&(x>-60)&(x<c.w+60)&(y>-60)&(y<c.h+60))[0]
        if not len(ok):return I
        col=s.C[ok]*s.dust(T)[ok]*(q*(c.f/z[ok])**2)[:,None].astype(np.float32);a,b=[inframe(cam(t,c.w,c.h),s.A,s.O) for t in(T-SH/2,T+SH/2)];xa,ya,_=see3(a,s.d.P[ok]);xb,yb,_=see3(b,s.d.P[ok]);mv=np.nan_to_num(np.stack([xb-xa,yb-ya],1)).clip(-160,160);return dots(I,x[ok],y[ok],np.hypot(s.soft,s.d.Z[ok]/z[ok]*c.f*.5),col,mv)
from march import march as PI_march
class SkyF(Sky):
    """as sky.py, with a finer softening of the distant galaxies, and real6 in place of the two SkyMapper pictures"""
    def __init__(s):super().__init__();z=np.load(KEEP+'real6.npz');s.r=z={k:z[k] for k in z.files};s.pyr={}
    def far(s,I,c,T,real=1.,made=1.):
        import sky;J=np.zeros_like(I);b=cv2.GaussianBlur;cv2.GaussianBlur=lambda a,*k,**q:a           # the softening of sky.far is done here instead, at its own strength; the light it adds stays
        try:super().far(J,c,T,real,made)
        finally:cv2.GaussianBlur=b
        k=FAR(T);I+=cv2.GaussianBlur(J,(0,0),k+.01) if k>.05 else J;return I
    def hang(s,I,c,T,key,P0,e,n,h,L,w=1.,dim=None):
        """a flat picture in space: middle P0, half sides e and n (unit vectors), h kpc. L: light in 10⁹ Suns"""
        if key not in s.pyr:
            a=s.r[key]
            s.pyr[key]=[a]
            while s.pyr[key][-1].shape[0]>24:s.pyr[key].append(cv2.resize(s.pyr[key][-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)*4)
        Q=P0+np.array([[1,1],[-1,1],[-1,-1],[1,-1]])@np.stack([e,n])*h;X,Y,Z=see(c,Q)
        if not(Z>h*.05).all() or w<=0:return
        ca,cb=cam(T-SH/2),cam(T+SH/2);xa,ya,_=see(ca,Q);xb,yb,_=see(cb,Q);v=max(np.abs(xb-xa).max(),np.abs(yb-ya).max());V=int(np.clip(math.ceil(v/1.5),1,14));p=int(min(v,60))+5;x0,y0,x1,y1=int(X.min())-p,int(Y.min())-p,int(X.max())+p,int(Y.max())+p
        if x1<0 or y1<0 or x0>=c.w or y0>=c.h or x1-x0>4000:return
        lv=s.pyr[key];l=0;g=max(np.hypot(X[1]-X[0],Y[1]-Y[0]),np.hypot(X[2]-X[1],Y[2]-Y[1]))
        while l<len(lv)-1 and lv[l+1].shape[0]>=1.6*g:l+=1
        t=lv[l];N=t.shape[0];z=3 if g<500 else 2;q=0
        for o,g_ in shutter(V):H=cv2.getPerspectiveTransform(np.array([[0,0],[N,0],[N,N],[0,N]],np.float32)-.5,(np.stack([X+(xb-xa)*o-x0,Y+(yb-ya)*o-y0],1)*z-.5).astype(np.float32));q=q+cv2.warpPerspective(t,H,((x1-x0)*z,(y1-y0)*z),flags=cv2.INTER_LINEAR)*g_
        q=cv2.resize(q,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)*np.float32(L*w*(N/(2*h))**2)
        if dim is None:PI.paste(I,q,x0,y0)
        else:s.through(I,q,x0,y0,dim)
    def through(s,I,q,x0,y0,dim):J=np.zeros_like(I);PI.paste(J,q,x0,y0);I+=J*dim
    def clouds(s,I,c,T,far=1.):
        w=far*float(ss(163.2,166.,T))
        for key,ra,de,d,L in(('cena',201.365,-43.019,3800.,30.),('n4945',196.364,-49.468,3700.,16.)):P=radec(ra,de,d);m=P/d;e=unit(np.cross([0,0,1],m));n=np.cross(m,e);s.hang(I,c,T,key,P,e,n,d*math.tan(math.radians(float(s.r[key+'f'])/2)),L,w)
        p=s.photo;s.photo=lambda I,c,key,*a,**k:None if key in('cena','n4945') else p(I,c,key,*a,**k)
        try:super().clouds(I,c,T,far)
        finally:s.photo=p
    def m33(s,I,c,T,w):s.hang(I,c,T,'m33',radec(23.462,30.66,850.),s.r['m33A'],s.r['m33C'],float(s.r['m33h']),1.7,w)
class StreamF(ST.Stream):
    """the same galaxies at the same places as in the rough film, but the 90 small ones now show 50 different photographs instead of 22, none of them twice within two seconds"""
    def __init__(s):
        super().__init__();import pics;t=pics.table();z=np.load(KEEP+'more.npz');n1=len(s.pyr);n0=n1-len(t['A']);s.pyr+=[ST.pyramid(a.astype(np.float32)) for a in z['A']];size={n0+i:v for i,v in enumerate(t['size'])}|{n1+i:v for i,v in enumerate(z['size'])}
        i=np.where(s.kind==1)[0];first=i[:len(ST.SHOW)];rest=i[len(ST.SHOW):];used=set(int(k) for k in s.k[first]);cand=[k for k in list(range(n1,n1+len(z['A'])))+[n0+j for j in(0,1,3,4,5,6,7,8,9,10,11,13,14,16,17,18,19,20,21,22,23,25)] if k not in used];r=np.random.default_rng(3);r.shuffle(cand);w0=s.w.copy()
        for a,j in enumerate(rest):k=cand[a%len(cand)];s.w[j]=w0[j]*size[int(s.k[j])]/size[k];s.k[j]=k
        m=s.kind!=2                                                          # M33 is drawn from its own picture
        for q in('P','w','k','a','m','g','kind'):setattr(s,q,getattr(s,q)[m])
class FilmF(Film6):
    def __init__(s):
        s.sky=SkyF();s.mw=BigF('mw',GAL,HOME0,16.,GMW);s.an=BigF('m31',AND,P31,21.5,GAN);s.h9=halo_points(HOME0,3000);s.h10=halo_points(P31,9000,rmax=100.);s.co=companion_points();s.t=None;s.g205=grain205()
    def great(s,I,c,T,b,melt,ready,rad):
        """one great galaxy: fresh, or the ready picture, or for half a second a little of both"""
        b.soft=SOFT(T);k=float(np.clip((T*24-melt[0])/(melt[1]-melt[0]),0,1));k=k*k*(3-2*k);J=None
        if k>0:
            if b.ready is None:b.get_ready(ready,900)
            J=b.small(I.copy(),c)
        if k<1:
            F=b.fresh(I,c,T);J=F if J is None else F*(1-k)+J*k
        else:b.A3=None;b.rest()
        return J
    def two(s,T,n=0,half=1,w=1920):
        c=cam(T);I=np.zeros((c.h,c.w,3),np.float32);s.sky.far(I,c,T,1-float(ss(189.3,192.,T)),1-float(ss(186.5,190.3,T)))
        if T>192.5:return I
        s.sky.clouds(I,c,T,1-float(ss(186.,188.,T)));s.lone(I,c,*s.h9,1-float(ss(168,176,T)));I=s.great(I,c,T,s.mw,MELT[0],174.,16.)
        if T>173.4:
            s.lone(I,c,*s.h10,float(ss(174.,176.,T)));I=s.great(I,c,T,s.an,MELT[1],185.,21.5);s.companions(I,c,T);s.sky.m33(I,c,T,1-float(ss(188.,190.,T)))
        return I
    def companions(s,I,c,T):
        e=to_and(c.eye);A=s.an.A3;k=float(ss(183.6,184.1,T))
        for o,nm in zip(s.co,('n205','m32')):
            q=to_and(o['P']);t=e[2]/(e[2]-q[2]);f=e+(q-e)*t;hid=0<t<1 and math.hypot(f[0],f[1])<24.;x,y,z=see(c,o['P'][None])
            if z[0]<3 or not(-500<x[0]<c.w+500 and -500<y[0]<c.h+500):continue
            even=np.array([.33,.21,.13],np.float32);w=np.ones(3,np.float32) if not hid else (even if A is None or k>=1 else np.cbrt(np.maximum(A,1e-6))*(1-k)+even*k)          # M32 shines through Andromeda's dust: point by point, by the measured share of it, as in still 10
            J=np.zeros_like(I)
            if nm=='m32':
                a=c.R@o['ax'];ang=math.atan2(-a[1],a[0]);B=np.zeros(I.shape);_gal(B,x,y,lumcol(kelvin(o['T']))*(o['L']*(c.f/z[0])**2),np.array([o['re']/z[0]*c.f]),np.array([o['ba']]),np.array([ang]),np.array([o['k']]));J+=B.astype(np.float32);s.lone(J,c,o['X'],o['c'],near=1.)
            else:
                m=o['P']/np.linalg.norm(o['P']);u=unit(np.cross([0,0,1],m));v=np.cross(m,u);h=np.linalg.norm(o['P'])*math.tan(math.radians(float(s.sky.r['n205f'])/2));s.sky.hang(J,c,T,'n205',o['P'],u,v,h,.150);P,C=s.g205;xx,yy,zz=see(c,P);ok=(zz>1)&(xx>-5)&(xx<c.w+5)&(yy>-5)&(yy<c.h+5)
                if ok.any():a,b=cam(T-SH/2),cam(T+SH/2);xa,ya,_=see(a,P[ok]);xb,yb,_=see(b,P[ok]);dots(J,xx[ok],yy[ok],.62,C[ok]*((c.f/zz[ok])**2)[:,None].astype(np.float32),np.nan_to_num(np.stack([xb-xa,yb-ya],1)))
            I+=J*w
    def light(s,T,n=0,half=1,w=1920):
        global SH;SH=ST.SH=SH0*(1-.999*float(ss(192.2,193.4,T)))                 # part 7 draws the river without a shutter: mine closes softly before we meet
        ev=3.4-.2*float(ss(165.,178.,T));I=s.two(T)*np.float32(2**ev)
        if T>183.5:
            if s.t is None:s.t=(StreamF(),RiverF())
            S,R=s.t;v=float(ss(188.,193.2,T))
            if T>187.:I+=ST.toe(R.light(T,float(ss(187.,190.4,T)),float(ss(188.6,191.4,T))))*(1-v+v*R.dim)
            I=ST.over(I,S.light(T),float(ss(191.5,193.3,T)))
        return I
    def finish(s,I,T):u=float(ss(183.,190.,T));return FM.look(I,contrast=1.22+(1.16-1.22)*u,colour=1.18+.02*u,bloom=.06+.01*u,frame=int(round(T*24)))
def grain205(n=16000,seed=5):
    """the brightest single giants of NGC 205, thinning out into its halo: they follow its own light, along its true tilt on the sky"""
    r=np.random.default_rng(seed);d=824.;P=radec(10.0918,41.6853,d);m=P/d;e=unit(np.cross([0,0,1],m));q=np.cross(m,e);pa=math.radians(168.);ax=q*math.cos(pa)+e*math.sin(pa);g=r.gamma(2.,.62/1.678,n);t=r.uniform(0,2*np.pi,n);X=ax*(g*np.cos(t))[:,None]+np.cross(m,ax)*(g*np.sin(t)*.52)[:,None]+m*(r.normal(0,1,n)*g*.4)[:,None]+P;M=-1.9-r.exponential(.55,n);return X,(lumcol(kelvin(r.uniform(3700,5000,n)))*(10**(-.4*(np.maximum(M,-4.2)-4.83))/1e9)[:,None]).astype(np.float32)
class RiverF(ST.River):
    """the river of still 11 at full size. where it comes in close to the lens (190.4 to 191.6 s) its violet is no even smoke any more: more than half of it is drawn as single grains, each a small far galaxy group with its own strength, moving with the river"""
    def __init__(s):
        super().__init__();n=len(s.t['GX']);r=np.random.default_rng(17);s.G=4;s.g=np.minimum(r.pareto(1.5,(s.G,n))+.15,9.).astype(np.float32);s.g/=s.g.mean()*s.G;s.gs=np.clip(.56+.20*np.log1p(s.g*s.G),.6,1.1).astype(np.float32);s.j=(r.normal(0,.55,(s.G,65536,3))).astype(np.float32)
    def light(s,T,wA=1.,wB=1.):
        c=cam(T);t=s.t;LU=LU32;R=ST.R11;e=R@c.eye/1000.;M=c.R@R.T;ca,cb=cam(T-SH/2),cam(T+SH/2);new=lambda:np.zeros((804,1920,3),np.float32)
        def at(P,c=c):q=(P-(R@c.eye/1000.))@(c.R@R.T).T;z=q[:,2];f=c.f/np.where(z>1.,z,np.nan);return 960+q[:,0]*f,402-q[:,1]*f,z
        def mov(P):xa,ya,_=at(P,ca);xb,yb,_=at(P,cb);return np.nan_to_num(np.stack([xb-xa,yb-ya],1))
        inn=lambda x,y,mx=1000,my=440:np.isfinite(x)&(np.abs(x-960)<mx)&(np.abs(y-402)<my)
        x,y,z=at(t['AP']);m=inn(x,y);I=dots(new(),x[m],y[m],np.maximum(t['As'][m],.55),t['Ac'][m],mov(t['AP'][m]))*np.float32(.22/s.n['A']*wA)
        if wB<=0:return I
        N=lambda a:(np.array(a)/(np.array(a)@LU)).astype(np.float32);x,y,z=at(t['BP']);m=inn(x,y);B=new()
        for h,sg in((s.half,1.2),(~s.half,3.5)):k=m&h;B+=cv2.GaussianBlur(dots(new(),x[k],y[k],.55,t['Bc'][k]),(0,0),max(sg**2-.3,.05)**.5)
        B/=np.float32(s.n['B']);B=B*np.maximum(B@LU,0)[...,None]**.5;x,y,z=at(t['SP']);m=inn(x,y);S=cv2.GaussianBlur(dots(new(),x[m],y[m],.55,t['Sc'][m]),(0,0),4.)/np.float32(s.n['S']);S=.68*S+.32*cv2.GaussianBlur(S,(0,0),12);S=S*np.maximum(S@LU,1e-9)[...,None]**np.float32(-.18)
        x,y,z=at(t['CP']);m=inn(x,y,1100,540);C=new();r=t['CR'][m]*c.f/z[m]
        for sg,wt in((.035,.07),(.13,.38),(.42,.55)):dots(C,x[m],y[m],np.clip(sg*r,.6,60),t['Cc'][m]*np.float32(wt))
        V=(np.array([.17,.10,.95]),np.array([.34,.16,.85]),np.array([.80,.34,.52]),np.array([1.,.56,.17]));K=np.array([[0,0,0],V[0]*.05,V[0]*.7,V[1],(.6*V[1]+.4*V[2])*.6,(.5*V[2]+.5*V[3])*.15,[0,0,0]])*(.3*np.exp(1.1*np.arange(7)))[:,None]**.4;G=new();sg=[0,4.5,2.8,1.7,1.2,1.0]
        q=gas(t['GX'],t['GB'],e,M,c.f,1920,804,62.,105.)
        for b in range(1,6):G+=cv2.GaussianBlur(q[...,b],(0,0),max(sg[b]*1.33,.3))[...,None]*K[b].astype(np.float32)
        for zone,more in(((30.,62.,62.,105.),2.6),((9.,30.,30.,62.),6.)):
            q=gas(t['GX'],t['GB'],e,M,c.f/2,960,402,*zone);H=np.zeros((402,960,3),np.float32)
            for b in range(1,6):H+=cv2.GaussianBlur(q[...,b],(0,0),max(math.hypot(sg[b]*1.33*.5,more),.3))[...,None]*K[b].astype(np.float32)
            G+=cv2.resize(H,(1920,804),interpolation=cv2.INTER_CUBIC)*np.float32(.6*.42)
        zz=(t['GX'][:,:3]-e.astype(np.float32))@M[2].astype(np.float32);k=np.where((zz>16)&(zz<105))[0]
        fd=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1))
        for l in range(s.G if len(k) else 0):
            P=t['GX'][k,:3]+s.j[l][k%65536];x,y,z=at(P);m=inn(x,y)
            if not m.any():continue
            h,P,x,y,z=k[m],P[m],x[m],y[m],z[m];bb=np.clip(t['GB'][h]/32.,0,5.99);w=fd(16,34,z)*(1-fd(62,105,z))*fd(1.6,3.2,bb);i=bb.astype(int);u=(bb-i)[:,None];col=K[i]*(1-u)+K[i+1]*u;col=.62*col+.38*(col@LU)[:,None]*np.array([1.32,.93,.72]);G+=dots(new(),x,y,s.gs[l][h],col*(t['GX'][h,3]*s.g[l][h]*w*(c.f/z)**2*.6*.85)[:,None],mov(P))
        return I+np.float32(wB)*(B*N([1.,.86,.62])*np.float32(.12)+S*N([1.,.78,.46])*np.float32(.155)+np.maximum(G,0)/np.float32(s.n['T'])*np.float32(.0345)+C/np.float32(s.n['C'])*np.float32(.06))
def segments():
    """runs of frames that share the same two keys"""
    F=list(FM.span('P6'));b=sorted({k for K in KEY.values() for k in K if F[0]<k<=F[-1]}|{k for k in range(F[0],F[-1]+1,12) if not any(K[0]<k<K[-1] for K in KEY.values())}|{F[0]});return [[n for n in F if a<=n<z] for a,z in zip(b,b[1:]+[F[-1]+1])]
def free(j):
    """nobody else is at work on this piece"""
    import fcntl;d=KEEP+'claims/';os.makedirs(d,exist_ok=True);f=open(d+str(j),'a+')
    try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);return f
    except OSError:f.close();return None
if __name__=='__main__':
    a=[q for q in sys.argv[1:] if '=' not in q];kw=dict(q.split('=') for q in sys.argv[1:] if '=' in q);t0=time.time();c0=time.process_time()
    if a[0]=='full':
        F=FilmF()
        for v in a[2:]:t=time.process_time();o=F.picture(float(v));cv2.imwrite(LOOKAT+f'{a[1]}_{v}.png',o[...,::-1]);print(v,'cpu',round(time.process_time()-t,1),flush=True)
    if a[0]=='run':
        F=FilmF();n0=round(float(a[1])*24)
        for n in range(n0,n0+int(a[2])):cv2.imwrite(LOOKAT+f'{a[3]}_{n:05d}.png',F.picture(n/24)[...,::-1])
        print('cpu',round(time.process_time()-c0,1))
    if a[0]=='ready':F=FilmF();F.an.get_ready(185.,900);os.path.exists(KEEP+'ready_mw.npz') or F.mw.get_ready(174.,900)
    if a[0]=='go' and not all(os.path.exists(KEEP+q) for q in('m31.npz','ready_m31.npz','ready_mw.npz')):print('drew 0 left ? (the model of Andromeda is not made yet)');sys.exit()
    if a[0]=='go':
        S=segments();lo,hi=float(kw.get('a',0)),float(kw.get('b',999));S=[(j,q) for j,q in enumerate(S)];i=int(a[1]) if len(a)>1 else 0;m=float(kw.get('minutes',9));new=float(kw.get('newer',0));F=None;d=0;todo=lambda q:[n for n in q if lo<=n/24<=hi and not(FM.have('P6',n) and os.path.getmtime(FM.path('P6',n))>new)];k=len(S)*i//4;stop=False
        for j,q in S[k:]+S[:k]:
            if stop:break
            if not todo(q):continue
            f=free(j)
            if f is None:continue
            for n in todo(q):
                if time.time()-t0>m*60:stop=True;break
                if F is None:F=FilmF()
                FM.save('P6',n,F.picture(n/24));d+=1
            f.close()
        left=sum(len(todo(q)) for j,q in S);print('drew',d,'left',left,'cpu',round(time.process_time()-c0),'wall',round(time.time()-t0),flush=True)
    import resource;print('GB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2))
