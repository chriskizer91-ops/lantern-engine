"""P2, the first half: the wood of still 03 from further and further back, then up through the treetops into the mist.
   linear(T,w) → the light of the picture at time T (h,w,3), in the units of still 03 (develop it with LOOK03)      python3 wood.py w T T …   test pictures
   Three things are put together by distance: the approved still and a few photographs of the same wood from further back (keys.py), moved to where the camera is; my own trees, ground and leaves (trees.py, drawn fresh); and the mist (p2.c), worked out fresh for every frame."""
import sys,os,math,time,glob,ctypes as C,subprocess,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path[:0]=[HERE,ROOT,ROOT+'/scenes/woods'];D=ROOT+'/data/parts/P2/';DW=ROOT+'/data/woods/'
import way,film,trees;from film import ss
import place as P0;import mist as MI;from ground2 import ground
so=HERE+'/p2.so'
if not os.path.exists(so) or os.path.getmtime(HERE+'/p2.c')>os.path.getmtime(so):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',HERE+'/p2.c','-o',so,'-lm'],check=True)
_l=C.CDLL(so);f_,d_,i_,p_=C.c_float,C.c_double,C.c_int,C.c_void_p;P=lambda a:a.ctypes.data_as(p_) if a is not None else None;F32=lambda a:np.ascontiguousarray(a,np.float32);F64=lambda a:np.ascontiguousarray(a,np.float64)
class Bank(C.Structure):_fields_=[(k,f_) for k in 'kap cover soft r0 r1 top topw amp warp dx dy dz far big sheet pad haze calm'.split()]
class Wd(C.Structure):_fields_=[(k,f_) for k in 'thick wisp near wk forest shaft sw ring rw gap gx0 gx1 att ksh fk pad'.split()]+[('sun',d_*3),('seye',d_*3),('sR',d_*9),('sf',d_)]
class Li(C.Structure):_fields_=[('sun',f_*3),('sky',f_*3),('leaf',f_*3),('bias',f_),('ao0',f_),('sk',f_)]
_l.march.argtypes=[p_,p_,d_,d_,i_,i_,i_,p_,p_,p_,i_]+[p_]*4;_l.cumul.argtypes=[p_,p_,d_,d_,i_,i_,i_,p_,p_]+[p_]*5+[p_,f_,f_,f_,p_,p_];_l.lay.argtypes=[p_,i_,i_,p_,p_,i_,i_,i_,f_,f_,f_,p_];_l.set_sun_wood.argtypes=[p_,p_,f_,i_,i_,i_];_l.set_sun_forest.argtypes=[p_,p_,f_,i_,i_];_l.set_noise.argtypes=[p_,p_];_l.set_mesh.argtypes=[i_,p_,p_,p_,i_,i_,f_,f_,f_,f_];_l.draw.argtypes=[p_,p_,d_,i_,i_,p_,i_,p_,f_,f_,p_,p_];_l.shade.argtypes=[p_,p_,d_,i_,i_,p_,p_,p_,p_,p_];_l.carry.argtypes=[p_,p_,d_,i_,i_,p_,p_,p_,p_,d_,i_,i_,f_,p_,p_,p_]
K3=dict(MI.K);SUN=P0.SUN;SUNC=np.array([K3['sunr'],K3['sung'],K3['sunb']])*K3['sun'];SKYC=np.array([K3['sr'],K3['sg'],K3['sb']])*K3['sky'];LOOK03=dict(exposure=K3['ev'],contrast=K3['contrast'],colour=K3['colour'],bloom=K3['bloom'],vignette=K3['vig'])
STILL=(P0.EYE.copy(),P0.look(),P0.FPX/P0.W);IN=np.dtype([('M','f4',12),('tint','f4',3),('mesh','i4')])
lerp=lambda T,*q:float(np.interp(T,[a for a,_ in q],[b for _,b in q]))
def curve(T,*q):
    from scipy.interpolate import PchipInterpolator as PI
    a=np.array(q,float);return float(PI(a[:,0],a[:,1])(min(max(T,a[0,0]),a[-1,0])))
# ------------------------------------------------------------------ what stands where
_up=False;_keep=[]
def height(x,y):
    """the woods' ground, and further out the real hillside"""
    x,y=np.asarray(x,float),np.asarray(y,float);r=np.hypot(x,y);k=np.clip((r-45)/115,0,1);k=k*k*(3-2*k);near=ground(np.clip(x,-70,70),np.clip(y,-70,100),False);k2=np.clip((-7-y)/9,0,1);k2=k2*k2*(3-2*k2);near=near*(1-k2)+k2*(ground(-5.+0*x,np.clip(y,-70,100),False)+1.1*P0.fbm(x*.07,y*.07,44,4)+.015*np.abs(x));G=np.load(ROOT+'/data/land/B_h.npy',mmap_mode='r');w=way.wood(np.stack([x,y,0*x],-1));u=(w[...,0]+45000)/10;v=(w[...,1]+12000)/10;i,j=np.floor(u).astype(int),np.floor(v).astype(int);a,b=u-i,v-j;g=lambda q,p:G[np.clip(p,0,G.shape[0]-1),np.clip(q,0,G.shape[1]-1)];h=(g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b-way.FL[2]+1.;return near*(1-k)+h*k
def _place():
    """my trees: the wood's own trunks get crowns; new ones stand outside the view of still 03 and beside the way of the camera"""
    f=D+'place.npz'
    if os.path.exists(f):z=np.load(f);return z['t'],z['g']
    r=np.random.default_rng(12);T=[]                                                                    # x y kind size turn old
    z=np.load(D+'far_trunks.npz')
    for x,y,k,s in((-1.55,.2,2,1.0),(4.55,4.6,0,.95),(-4.7,5.8,4,.95),(-.12,9.2,1,.95)):T.append((x,y,k,s,r.uniform(0,6.28),1))
    for (x,y,_),s in zip(z['p'],z['s'][:,0]):T.append((x,y,[0,1,2,4,5][r.integers(5)],np.clip(.55+.42*s,.7,1.15),r.uniform(0,6.28),1))
    E=np.array([way.towood(way.at(t)['eye']) for t in np.arange(27.6,45.5,.04)]);LL=np.array([way.dist(t) for t in np.arange(27.6,45.5,.04)]);hg=E[:,2]-height(E[:,0],E[:,1])
    def clear(x,y,rad):d=np.hypot(E[:,0]-x,E[:,1]-y)-rad;return np.all(d>np.where(hg<34,1.6+.13*LL,-1))
    def seen(x,y,m=1.):q=(np.array([x,y,1.5])-STILL[0])@STILL[1].T;return q[2]>-m and abs(q[0])<.42*max(q[2],0)+m and q[2]<98
    # beside the way, chosen by hand: (distance back, how far to the side as a share of it, kind, size)
    for s,a,k,z_ in((13.6,-.40,7,.80),(18,.42,2,.9),(25,-.36,1,.95),(31,.40,7,1.0),(40,-.33,0,.95),(47,.30,8,1.0),(60,-.27,8,1.0),(66,.33,4,1.),(82,-.33,1,1.05),(90,.27,7,1.1),(112,-.24,4,1.05),(122,.30,8,1.1),(150,-.27,0,1.)):
        i=int(np.argmin(abs(LL-s)));e=E[i];b=E[max(i-5,0)]-E[min(i+5,len(E)-1)];b=b[:2]/np.linalg.norm(b[:2]);q=e[:2]+np.array([b[1],-b[0]])*a*s
        if not seen(*q,3.):T.append((q[0],q[1],k,z_,r.uniform(0,6.28),0))
    P_=[(t[0],t[1]) for t in T];mid=E[-1,:2]*.35
    for (n,rm,gap) in((2600,150,5.6),(9000,620,9.)):
        for _ in range(n):
            a=r.uniform(0,6.28);q=math.sqrt(r.random())*rm;x,y=mid[0]*(rm>200)+q*math.cos(a),mid[1]*(rm>200)+q*math.sin(a)
            if rm>200 and math.hypot(x,y)<140:continue
            if seen(x,y,5.5) or not clear(x,y,2.):continue
            A=np.array(P_);d=np.hypot(A[:,0]-x,A[:,1]-y).min()
            if d<gap*r.uniform(.75,1.25):continue
            P_.append((x,y));T.append((x,y,r.choice([0,1,2,3,4,5,8],p=[.17,.22,.14,.17,.14,.13,.03]),r.uniform(.72,1.12),r.uniform(0,6.28),0))
    G=[]
    for _ in range(9000):
        a=r.uniform(0,6.28);q=math.sqrt(r.random())*110;x,y=q*math.cos(a),q*math.sin(a)-25
        if not clear(x,y,1.):continue
        G.append((x,y,6,r.uniform(.35,1.1),r.uniform(0,6.28),1 if seen(x,y,2.4) else 0))
    T=np.array(T);G=np.array(G);np.savez(f,t=T,g=G);print('trees',len(T),'shrubs',len(G));return T,G
def _more():
    """more trees further out, for the slope at the lower right between 45.5 and 48 s: they throw no shadows into the mist, and stand where the earlier moments do not look"""
    f=D+'more.npz'
    if os.path.exists(f):return np.load(f)['t']
    from scipy.spatial import cKDTree as KD
    r=np.random.default_rng(77);n=30000;a,q=r.uniform(0,6.28,n),np.sqrt(r.uniform(330**2,1150**2,n));P_=np.stack([q*np.cos(a),q*np.sin(a)],1);ok=np.zeros(n,bool);z=height(P_[:,0],P_[:,1])+8
    for t in np.arange(45.,48.3,.25):K=way.at(t);x=(np.concatenate([P_,z[:,None]],1)-way.towood(K['eye']))@(K['R']@way.M.T).T;ok|=(x[:,2]>.12*K['L'])&(x[:,2]<900)&(x[:,2]<1.6*K['L'])&(np.abs(x[:,0])<.55*x[:,2]+15)&(x[:,1]<.25*x[:,2])
    P_=P_[ok];E=np.array([way.towood(way.at(t)['eye']) for t in np.arange(43,49,.05)]);g=E[:,2]-height(E[:,0],E[:,1]);P_=P_[(np.hypot(P_[:,:1]-E[:,0],P_[:,1:]-E[:,1])>np.where(g<45,40,0)).all(1)];keep=[];old=KD(TR[:,:2]);P_=P_[old.query(P_)[0]>5.5];grid={}
    for x,y in P_:
        k=(int(x//6),int(y//6));d=min((math.hypot(x-u,y-v) for i in(-1,0,1) for j in(-1,0,1) for u,v in grid.get((k[0]+i,k[1]+j),())),default=99)
        if d>5.8:grid.setdefault(k,[]).append((x,y));keep.append((x,y,r.choice([0,1,2,3,4,5],p=[.2,.26,.14,.16,.12,.12]),r.uniform(.72,1.12),r.uniform(0,6.28),0))
    t=np.array(keep);np.savez(f,t=t);print('more trees',len(t));return t
def _soil():
    """my own ground: a net that gets wider with the distance"""
    n,m=220,300;r=np.concatenate([[0],np.geomspace(.5,900,n-1)]);a=np.linspace(0,2*np.pi,m,endpoint=False);X=r[:,None]*np.cos(a);Y=r[:,None]*np.sin(a)-14;Z=height(X,Y);V=np.stack([X,Y,Z],-1).reshape(-1,3);i=np.arange(n*m).reshape(n,m);j=np.roll(i,-1,1);F=np.concatenate([np.stack([i[:-1],i[1:],j[1:]],-1).reshape(-1,3),np.stack([i[:-1],j[1:],j[:-1]],-1).reshape(-1,3)])
    e=.6+.02*np.hypot(X,Y+14);gx=(height(X+e,Y)-height(X-e,Y))/(2*e);gy=(height(X,Y+e)-height(X,Y-e))/(2*e);N=trees.U(np.stack([-gx,-gy,np.ones_like(gx)],-1)).reshape(-1,3);rn=np.random.default_rng(3);c=np.array([.082,.050,.040])*np.exp(P0.fbm(X*.7,Y*.7,5,4)*2.2+rn.normal(0,.25,X.shape))[...,None];g=np.clip(P0.fbm(X*.35,Y*.35,8,4)*3+.45,0,1)[...,None];c=c*(1-g)+np.array([.045,.066,.022])*g;B=trees.Bag();B.add(V,F,c.reshape(-1,3),.9,N,0);return B.out()
def _set(i,V,A,F):V=F32(V);F=np.ascontiguousarray(F,np.int32);m=(V.min(0)+V.max(0))/2;R=float(np.linalg.norm(V-m,axis=1).max());_keep.append((V,A,F));_l.set_mesh(i,P(V),P(A),P(F),len(V),len(F),R,*map(float,m))
def start():
    global _up,TR,SH,TZ,SZ,MO,MZ
    if _up:return
    nb=np.load(ROOT+'/data/land/noise.npy');nb=np.ascontiguousarray(nb);tb=F32(np.random.default_rng(4).random((64,64,64)).astype(np.float32));_keep.append((nb,tb));_l.set_noise(P(nb),P(tb))
    s=np.load(DW+'sun_y.npz');d,e=F32(s['d']),F64(s['e']);_keep.append((d,e));_l.set_sun_wood(P(d),P(e),float(s['X']),*d.shape)
    for k,q in enumerate(trees.meshes()):
        for l,(V,A,F) in enumerate(q):_set(k*3+l,V,A,F)
    _set(100,*_soil());TR,SH=_place();TZ=height(TR[:,0],TR[:,1])-.1;SZ=height(SH[:,0],SH[:,1])-.05-.15*SH[:,3]
    MO=_more();MZ=height(MO[:,0],MO[:,1])-.1
    # the treetops seen from the sun
    a=np.cross(SUN,[0,0,1.]);a/=np.linalg.norm(a);b=np.cross(a,SUN);X=560.;w,h=5120,1280;mid=np.array([-20.,-60.,25.]);e=mid+SUN*700;R=np.stack([a*-1*-1,b,-SUN]);R[0]=np.cross(-SUN,[0,0,1.]);R[0]/=np.linalg.norm(R[0]);R[1]=np.cross(R[0],-SUN);I=copies(None);I=I[(np.random.default_rng(8).random(len(I))<.60)&(I['mesh']!=100)].copy();Z=np.empty(w*h,np.float32);_l.draw(P(F64(e)),P(F64(R)),1.,w,h,P(I),len(I),P(F32([0,0])),X,0.,P(Z),None);sh=np.concatenate([e,R.ravel()]);Z=Z.reshape(h,w);_keep.append((Z,sh));_l.set_sun_forest(P(Z),P(F64(sh)),X,h,w);_up=True
def copies(eye,far=700.,more=False):
    """which trees to draw, how fine"""
    o=[]
    for T,Z in((TR,TZ),(SH,SZ))+(((MO,MZ),) if more else ()):
        d=np.zeros(len(T))+20 if eye is None else np.sqrt((T[:,0]-eye[0])**2+(T[:,1]-eye[1])**2+(np.maximum(eye[2]-Z-30,0))**2);q=np.where((T[:,2]==4)|(T[:,2]==5),2.3,1.);l=np.where(d<46*q,0,np.where(d<150*q,1,2));k=d<far;I=np.zeros(k.sum(),IN);c,s=np.cos(T[k,4]),np.sin(T[k,4]);z=T[k,3];I['M']=np.stack([c*z,-s*z,0*z,T[k,0],s*z,c*z,0*z,T[k,1],0*z,0*z,z,Z[k]],1);r=np.random.default_rng(5).normal(0,1,(len(T),2))[k];I['tint']=np.exp(.14*r[:,:1])*(1+np.array([.045,0,-.03])*r[:,1:]);I['mesh']=T[k,2].astype(int)*3+(l[k] if eye is not None else np.minimum(l[k]+1,2));I['tint'][T[k,5]>0]*=-1;o.append(I)
    g=np.zeros(1,IN);g['M']=[1,0,0,0,0,1,0,0,0,0,1,0];g['tint']=-1;g['mesh']=100;return np.concatenate(o+[g])
# ------------------------------------------------------------------ the mist
def zgrid(L,nz=80):return np.concatenate([[0],np.geomspace(max(1.6,.035*L),max(95.,9.*L),nz)]).astype(np.float32)
def cond(T):
    """how the air is at every moment: the wood's own mist gives way to the mist we rise through"""
    L=way.dist(T);b=Bank();b.kap=curve(T,(28.6,0),(31,.10),(34,.42),(37.5,.95),(41,1.2),(44,1.75),(46.4,2.6),(47.6,2.5),(49,1.9),(51.4,1.5),(53,.65),(54.6,.12),(56.2,0));b.cover=curve(T,(28,.35),(36,.45),(42,.50),(45.6,.62),(47.2,.62),(48.7,.28),(49.2,.20),(50.6,-.05),(51.6,-.50),(52.7,-1.15),(54.5,-1.9),(56.4,-2.4));b.soft=.55;b.r0=curve(T,(47,3),(50,120),(52.5,900),(56,1500));b.r1=curve(T,(47,16),(50,700),(52.5,3200),(56,5000));b.top=720;b.topw=200;b.amp=.05;b.warp=.20;b.big=curve(T,(28,.42),(42,.42),(47,.75),(56,.75));b.sheet=.35;b.dx,b.dy,b.dz=.006*(T-28),.003*(T-28),0;b.far=0 if T<44 else math.exp(curve(T,(44,math.log(2e4)),(50,math.log(3200)),(56,math.log(3200))))
    w=Wd();w.thick,w.wisp,w.near=K3['thick'],K3['wisp'],K3['near'];w.wk=(1-film.ss(40,46,T))/(1+(max(L-13,0)/26)**1.3);w.forest=.92;b.pad=.85*(1-film.ss(40.5,46,T));w.fk=.72*film.ss(33.5,38,T);sw=max(K3['sw'],.0085*L);fa=1-film.ss(28.8,33.,T);w.shaft,w.sw,w.ring,w.rw=K3['shaft']*K3['sw']/sw*fa,sw,K3['ring']*(1-film.ss(31,36,T)),max(K3['rw'],3.*sw);w.gap,w.gx0,w.gx1=K3['gap'],K3['gx0'],K3['gx1'];w.att=K3['att'];w.ksh=1.9
    w.sun[:]=list(SUN);w.seye[:]=list(STILL[0]);w.sR[:]=list(STILL[1].ravel());w.sf=P0.FPX
    warm=np.array([1.,.63,.265]);vio=np.array([.50,.43,1.06]);g=curve(T,(28,1.),(34,1.3),(37,2.0),(41,2.7),(46,3.9),(52,4.6));a=curve(T,(28,.20),(36,.19),(42,.46),(47,.80),(52,.78))
    col=np.concatenate([SUNC,np.array([K3['ar'],K3['ag'],K3['ab']])*K3['amb'],warm*g*9.,warm*np.array([1,.96,1.15])*g*curve(T,(28,.26),(41,.24),(46,.15),(56,.15)),vio*a]);billows(T,b,w,col);return b,w,col
BILLOW=(43.2,44.9,48.6,50.8,51.,52.)                                                      # the mist takes shape, stays so, lets go; its large shapes go last. Nothing changes before the first and after the last of these
def billows(T,b,w,col):
    """the stretch deep in the mist (about 44 to 50 s): thicker clouds with gaps between them, gold where the sun meets them, violet behind; no plain veil. On the way out (50 to 52) large torn pieces instead of small patches"""
    a0,a1,z0,z1,e0,e1=BILLOW;mix=lambda a,b,m:a+(b-a)*m;m=ss(a0,a1,T)*(1-ss(z0,z1,T));g=ss(a0,a1,T)*(1-ss(e0,e1,T));t=ss(z0,50.4,T)
    if g<=0:return
    b.cover=mix(b.cover,-.22,m)+.16*ss(49.4,50.4,T)*(1-ss(50.9,51.9,T));b.soft=mix(b.soft,.17,m);b.kap*=mix(1,2.6,m);b.pad=max(b.pad,.85*m);b.haze=.022*m;b.calm=g;b.big=mix(b.big,mix(1.4,2.,t),g);w.ksh=mix(w.ksh,3.,m)
    col[6:9]*=mix(1,1.9,m);col[9:12]*=mix(1,mix(.7,.85,t),g);col[12:15]*=mix(1,mix(.85,1.4,t),g)
def mist(K,b,w,col,gx=192,gy=80,nz=80,nm=4,bg=.70):
    e=way.towood(K['eye']);R=K['R']@way.M.T;zn=zgrid(K['L'],nz);A=[np.empty((gy,gx,nz),np.float32) for _ in range(4)];asp=402/960;_l.march(P(F64(e)),P(F64(R)),K['f'],asp,gx,gy,nz,P(zn),C.addressof(w),C.addressof(b),nm,*map(P,A));bl=lambda a,s:cv2.GaussianBlur(a.reshape(gy,-1),(0,0),sigmaX=.01,sigmaY=s).reshape(gy,gx,nz)
    def blur(a,s):
        o=np.empty_like(a)
        for q in range(0,nz,4):o[...,q:q+4]=cv2.GaussianBlur(a[...,q:q+4].copy(),(0,0),s)
        return o
    A=[blur(a,.8 if i in(1,3) else .6) for i,a in enumerate(A)];soft=blur(A[1],6.) if w.wk>.02 else A[1];Fo=np.empty((gy,gx,nz,3),np.float32);To=np.empty((gy,gx,nz),np.float32);_l.cumul(P(F64(e)),P(F64(R)),K['f'],asp,gx,gy,nz,P(zn),P(F64(SUN)),P(A[0]),P(A[1]),P(soft),P(A[2]),P(A[3]),P(F32(col)),K3['g'],bg,K3['scatter'],P(Fo),P(To));return Fo,To,zn
def lay(z,M):
    Fo,To,zn=M;gy,gx,nz=To.shape;o=np.empty(z.shape+(4,),np.float32);_l.lay(P(z),z.shape[1],z.shape[0],P(Fo),P(To),gx,gy,nz,math.log(zn[1]),math.log(zn[2]/zn[1]),float(zn[1]),P(o));return o
# ------------------------------------------------------------------ the photographs
def _patch(K):P0.EYE=way.towood(K['eye']);P0.look=lambda R=K['R']@way.M.T:R;P0.FPX=K['f']*P0.W
def _unpatch():P0.EYE=STILL[0].copy();P0.look=lambda:STILL[1];P0.FPX=STILL[2]*P0.W
def key(T):
    """a photograph of keys.py without any mist: light, distance → (h,w,3),(h,w)     the steps of mist.run, word for word where they still hold"""
    f=D+f'key_{round(T*10)}.npz'
    if os.path.exists(f):z=np.load(f);return z['I'].astype(np.float32),z['z'].astype(np.float32),z['zf'].astype(np.float32)
    k=K3;K=way.at(T);_patch(K);R=P0.look();e=P0.EYE.astype(np.float32);o=a=n=0;D3=[];fs=sorted(glob.glob(D+f'k_{round(T*10)}/*.npz'));sm=MI.sm_;sc=SUNC;dim=math.exp(-k['att']*.045*30)
    Zs=[(lambda z:(z['m'].astype(np.float32),np.minimum(z['z'].astype(np.float32),1e3)))(np.load(q)) for q in fs];q1=np.stack([m_/np.maximum(z_,.1) for m_,z_ in Zs]);q2=np.stack([z_ for _,z_ in Zs]);whole=(np.median(q1,0)>.93)|((np.percentile(q1,75,axis=0)>.93)&(q2.max(0)<1.18*q2.min(0)))          # some rays of the mist pass are lost: where the plain distance is sure, take that
    for q in fs:
        z=np.load(q);dep=np.where(whole|(z['m']<.4),np.minimum(z['z'],100),np.minimum(z['m'],z['z'])).astype(np.float32);h,w=dep.shape;D9=np.minimum(dep,95)[...,None];XY=np.stack(np.meshgrid((np.arange(w)+.5)/w-.5,.5*h/w-(np.arange(h)+.5)/w),-1).astype(np.float32)/K['f'];X=e+D9*(XY[...,:1]*R[0].astype(np.float32)+XY[...,1:]*R[1].astype(np.float32)+R[2].astype(np.float32));al,rho=MI.off_axis(X);s3=(X-STILL[0])@STILL[1].T;zz=np.maximum(s3[...,2],.5);cx,cy=s3[...,0]/zz*STILL[2],s3[...,1]/zz*STILL[2]
        su=z['sun']*sc*dim*MI.shade(k,al,rho)[...,None]*(1-k['corner']*(1-sm(-.5+60/1920,-.5+230/1920,cx))*(1-sm(-.12,-.05,cy))*sm(.5,2.,s3[...,2]))[...,None];hero=(np.linalg.norm(X-P0.FLOWER,axis=-1)<.09)[...,None];cap=np.where(hero,12.,k['soft']);su=np.where(hero,su*k['hero']*np.array([1.25,k['hg'],k['hb']]),su);lu=su.max(-1,keepdims=True);kn=cap*.5;su=su*(np.where(lu<kn,lu,kn+kn*(1-np.exp(-(lu-kn)/kn)))/np.maximum(lu,1e-6))
        q_=su+z['sky']*SKYC+z['air']*(k['afar']+(k['air']-k['afar'])*(1-sm(13,30,dep-(K['L']-8.7))))[...,None]+z['fill']*np.array([k['fr'],k['fg'],k['fb']])*k['fill']+z['rim']*sc*dim*k['rim'];o=o+q_;a=a+z['alb']/255.;n=n+z['nor']/127.;D3=D3+[np.minimum(dep,100)]
    m=len(fs);_unpatch();I=MI.denoise(o/m,a/m,n/m);D3=np.stack(D3);z=calm(np.median(D3,0).astype(np.float32));zf=(-45*np.log(np.clip(np.exp(-D3/45).mean(0),1e-3,1))).astype(np.float32);zm=cv2.medianBlur(zf,3);zf=np.where(zf<.86*zm,zm,zf);np.savez(f,I=I.astype(np.float16),z=z.astype(np.float16),zf=zf.astype(np.float16));return I,z,zf
def calm(z):return cv2.medianBlur(cv2.medianBlur(z.astype(np.float32),5),5)
KEYS=[28.1,30.1,31.7,33.2,34.6,36.0];_kc={}
def photo(T):
    """photograph number T as four numbers a point (light of the things, share of the mist that was already in front) with its distances. the first is the approved still"""
    if T not in _kc:
        K=way.at(T)
        if T==28.1:
            I=np.load(ROOT+'/out/03_woods.npy').astype(np.float32);I=I/1.;z=_still_z();b,w,col=cond(28.1);b.kap=0;M=mist(K,b,w,col,480,201,130,8);m=lay(z,M);C4=np.concatenate([I-m[...,:3],m[...,3:]],-1)
        else:I,z,zf=key(T);C4=np.concatenate([I,(zf-z)[...,None]],-1)
        _kc[T]=(K,F32(C4),F32(z))
        for q in list(_kc):
            if q<T-8:del _kc[q]
    return _kc[T]
def _still_z():
    f=D+'still_z.npy'
    if not os.path.exists(f):
        o=[]
        for q in sorted(glob.glob(DW+'pass_y/*.npz'))[::4]:z=np.load(q);o.append(np.minimum(np.minimum(z['m'],z['z']).astype(np.float32),100))
        np.save(f,calm(np.median(np.stack(o),0)).astype(np.float16))
    return np.load(f).astype(np.float32)
def carry(T,K,w,h):
    k,C4,z=photo(T);O=np.zeros((h,w,4),np.float32);Z=np.empty((h,w),np.float32);G=np.empty((h,w),np.float32);_l.carry(P(F64(way.towood(k['eye']))),P(F64(k['R']@way.M.T)),k['f'],z.shape[1],z.shape[0],P(z),P(C4),P(F64(way.towood(K['eye']))),P(F64(K['R']@way.M.T)),K['f'],w,h,.72,P(O),P(Z),P(G));return O,Z,G
def edge(G,s):
    """1 well inside the photograph, 0 at its rim"""
    m=(G>0).astype(np.uint8);m=cv2.morphologyEx(cv2.copyMakeBorder(m,2,2,2,2,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));d=cv2.distanceTransform(m,cv2.DIST_L2,3)[2:-2,2:-2];
    if m.all():return np.ones(G.shape,np.float32)
    x=np.clip(d/s,0,1);return (x*x*(3-2*x)).astype(np.float32)
def shot(k,K,M,w,h):
    """photograph k seen from K with the mist of this moment: light, distance, how whole each point is"""
    O,Z,G=carry(k,K,w,h)
    if k==KEYS[0]:m=lay(Z,M);J=O[...,:3]*(m[...,3]/np.maximum(O[...,3],m[...,3]*.9))[...,None]+m[...,:3]
    else:m=lay(F32(np.where(G>0,np.maximum(Z+O[...,3],.5),1e8)),M);J=O[...,:3]*m[...,3:]+m[...,:3]
    return J,Z,G
def photos(T,K,M,w,h):
    """the photographs on both sides of this distance, melted: light, distance, how sure"""
    if T<=KEYS[0]:J,Z,G=shot(KEYS[0],K,M,w,h);return J,Z,np.ones_like(Z)*(G>0)
    i=min(int(np.searchsorted(KEYS,T)),len(KEYS)-1);a,b=KEYS[i-1],KEYS[i]
    if T>=b:J,Z,G=shot(b,K,M,w,h);return J,Z,edge(G,2+w*.07*film.ss(b,b+.8,T))
    A,B=shot(a,K,M,w,h),shot(b,K,M,w,h);t=film.ss(a+.45*(b-a),b,T);ea=edge(A[2],2+w*.035*film.ss(a,a+.7,T));wa=(1-t)*ea*np.where(A[2]>.5,1,.03);wb=(t+(1-t)*(1-ea)+1e-3)*np.where(B[2]>.5,1,.03)*(B[2]>0);s=wa+wb+1e-9;wa=(wa/s).astype(np.float32);wb=(wb/s).astype(np.float32)
    return A[0]*wa[...,None]+B[0]*wb[...,None],np.where(wa>wb,A[1],B[1]),np.maximum(ea*(A[2]>0),edge(B[2],w*.05)*(B[2]>0))
# ------------------------------------------------------------------ the picture
AT=trees.AT
LAND=(45.2,46.8)                                                                          # my treetops give way to the land of still 04 between these moments, deep in the mist
CLEAR=56.6                                                                                # from here on it is still 04's own picture and nothing else
def look_of(T):
    """still 03's look; its glow and dark corners fade while the land, which brings its own, comes through"""
    u=film.ss(46.,53.,T);return dict(LOOK03,bloom=LOOK03['bloom']*(1-u),vignette=LOOK03['vignette']*(1-u))
def smear(J,K,s,W,H):
    """what passes close to the lens is drawn out along its way, as by a shutter that is open half the time"""
    if J[...,3].max()<.004:return J
    x,y,_=way.see(K,way.FL,W,H);n=int(np.clip(s*W*.5/5,2,11));o=np.zeros_like(J)
    for i in range(n):f=1+s*((i+.5)/n-.5);o+=cv2.warpAffine(J,np.array([[f,0,x*(1-f)],[0,f,y*(1-f)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o/n
def forest(T,K,M,w,h,sup):
    e=way.towood(K['eye']);R=K['R']@way.M.T;L=K['L'];W,H=w*sup,h*sup
    I=copies(e,900.,T>44);Z=np.empty((3,H,W),np.float32);A=np.empty((3,H,W),AT);zs=F32([.42*min(L,60),.17*min(L,60)]);_l.draw(P(F64(e)),P(F64(R)),K['f'],W,H,P(I),len(I),P(zs),0.,.35,P(Z),P(A))
    li=Li();kl=film.ss(40.1,41.5,T);li.sun[:]=list(SUNC*np.array([.36,.33,.28])*(1-.42*kl));li.sky[:]=list(SKYC*np.array([.81,.81,.9]));li.leaf[:]=[.58-.04*kl,.47-.05*kl,.62+.45*kl];li.bias=.25;li.ao0=.10;wp=1-film.ss(35.4,38.6,T);out=None
    for l in(0,1,2):
        O=np.empty((H,W,4),np.float32);z=Z[l].copy();_l.shade(P(F64(e)),P(F64(R)),K['f'],W,H,P(z),P(A[l]),P(F64(SUN)),C.addressof(li),P(O));old=(A[l]['k']>=16)&(z<1e8)
        if l==0:
            m=lay(np.minimum(z,1e8),M);J=O[...,:3]*m[...,3:]+m[...,:3]
            if wp>0:
                Jp,Zp,ok=photos(T,K,M,W,H);hit=(z<1e8)&~old&(z<Zp-1.2-.03*Zp);k=(ok*wp*np.where(hit,0,1)).astype(np.float32)[...,None];J=J*(1-k)+Jp*k
            sl=film.ss(33,36.5,T)*.5/24*way.rate(T)/.75;out=smear(np.concatenate([J,np.ones_like(J[...,:1])],-1).astype(np.float32),K,sl,W,H)[...,:3] if sl>1e-4 else J
        else:
            if wp>0:O[old]*=1-wp
            m=lay(np.minimum(z,1e8),M);a=O[...,3:];J=O[...,:3]*m[...,3:]+m[...,:3]*a;zz=.30*min(L,60) if l==1 else .11*min(L,60);s=.022/2*(1/max(zz,1.)-1/L)*K['f']*W*.62*(1.7 if l==2 else 1.);J=np.concatenate([J,a],-1);J=cv2.GaussianBlur(J,(0,0),max(s,.6)) if s>.5 else J;J=smear(J,K,.5/24*way.rate(T)*L/max(zz*1.15,.6),W,H);out=out*(1-J[...,3:])+J[...,:3]
    x,y,_=way.see(K,way.wood(P0.FLOWER),W,H);r=int(10*W/1920);x,y=int(x),int(y);n=Z.min(0)[max(y-r,0):y+r+1,max(x-r,0):x+r+1];o=A['k'][0][max(y-r,0):y+r+1,max(x-r,0):x+r+1];global SEEN,FARZ;FARZ=cv2.resize(Z.min(0),(w,h),interpolation=cv2.INTER_NEAREST) if T>LAND[0] else None;SEEN=float(((n>.8*L)|((o>=16)&(wp>.3))).mean())                             # how much of the flower's light finds a way between my trees
    return cv2.resize(out,(w,h),interpolation=cv2.INTER_AREA) if sup>1 else out
SEEN=1.
def veil(T,J,z,m):
    """a breath of mist right in front of the land's nearest trees, which are plain round bumps, until they are far enough away"""
    v=curve(T,*VEIL)*(1-np.clip((z-1.2*way.dist(T))/(1.6*way.dist(T)),0,1))*(z>50)
    if v.max()<=0:return J*m[...,3:]+m[...,:3]
    s=J.shape[1]/960;b=cv2.GaussianBlur(np.concatenate([m[...,:3],1-m[...,3:]],-1),(0,0),40*s);c=b[...,:3]/np.maximum(b[...,3:],.05);v=v[...,None];return (J*(1-v)+c*v)*m[...,3:]+m[...,:3]
VEIL=((45.,.45),(46.6,.40),(47.4,.25),(48.2,.08),(49,0))
NEAR=(46.7,48.1)                                                                          # near the lens my trees stay longer than LAND says: the land's own are plain bumps from so close
def share(T,L,z):
    """how much of each point belongs to the land"""
    a,b=film.ss(*LAND,T),film.ss(*NEAR,T)
    if a==b:return a
    q=lambda z:(1-np.clip((z/L-1.25)/.5,0,1))*(z>50);n=np.maximum(q(z),q(FARZ)) if FARZ is not None else q(z);n=cv2.GaussianBlur(F32(n),(0,0),7*z.shape[1]/960);return (a+(b-a)*n)[...,None]
FARZ=None
def linear(T,w=960,sup=2,spp=4,test=False,**q):
    start();h=round(w*402/960);K=way.at(T);b,wd,col=cond(T)
    for k,v in q.items():setattr(b,k,v)
    M=mist(K,b,wd,col,nm=8 if b.calm>0 else 4);o=0
    if T<NEAR[1]:o=forest(T,K,M,w,h,sup)
    if T>LAND[0]:
        import aloft;I,z=aloft.draw(T,w,spp) if test else aloft.steady(int(round(T*24)));x=(np.arange(w)+.5-w/2)/(K['f']*w);y=(h/2-np.arange(h)-.5)/(K['f']*w);za=np.where(z>50,z,1e8)/np.sqrt(1+x[None]**2+y[:,None]**2);m=lay(F32(za),M);g=share(T,K['L'],z);o=o*(1-g)+g*veil(T,aloft.behind(aloft.shown(I,z,None if test else T),LOOK03),z,m)
    # the flower: one gold light, and the drop's spark
    if T<46:
        x,y,_=way.see(K,way.wood(P0.FLOWER+np.array([0,0,.012])),w,h);gx,gy,_=way.see(K,way.wood(P0.FLOWER+np.array([.004,-.02,-.0185])),w,h);import kit;o=np.ascontiguousarray(o.astype(np.float64));s=w/1920;g=glow(T);g=(g[0]*SEEN,g[1]*SEEN,g[2])
        if g[0]>0:kit.splat(o,[gx],[gy],np.array([[1.,.86,.62]])*K3['glint']*s*s*g[0],.75*max(s,.5))
        for (sg,c) in((5.,(30.,15.,2.2)),(13.,(56.,28.,5.)),(38.,(92.,50.,16.))):kit.splat(o,[x],[y],np.array([c])*K3['halo']*s*s*g[1]*(1.6 if sg==5. else 1.),max(sg*s*g[2],.6))
    return o.astype(np.float32)
def picture(T,w=960,**k):
    """the finished frame, 8-bit RGB"""
    if T>=CLEAR:import aloft;I,z=aloft.draw(T,w,k.get('spp',4)) if k.get('test') else aloft.steady(int(round(T*24)));return np.clip(aloft.shown(I,z,None if k.get('test') else T)*255+np.random.default_rng(int(T*24)).uniform(-.5,.5,I.shape[:2]+(1,)),0,255).round().astype(np.uint8)
    return quieten(T,film.look(linear(T,w,**k),frame=int(round(T*24)),**look_of(T)))
def quieten(T,I):
    """30 to 35.5 s: the gaps between the trunks at the far left are almost white and pull the eye. Their light is held back softly, nothing darker is touched"""
    t=ss(29.6,31.2,T)*(1-ss(34.8,35.8,T))
    if t<=0:return I
    h,w=I.shape[:2];sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1));x,y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h);m=t*(1-sm(.24,.40,x))*(1-sm(.45,.68,y));Y=I.astype(np.float32)@np.array([.2126,.7152,.0722],np.float32);k,M=155.,196.;Z=np.where(Y>k,k+(M-k)*(1-np.exp(-(Y-k)/(M-k))),Y);return np.clip(I*(1+m*(Z/np.maximum(Y,1)-1))[...,None],0,255).round().astype(np.uint8)
def glow(T):
    """spark of the drop, light of the flower, its size. In the first second the still brings its own, so only what is missing is added"""
    a=film.ss(28.6,31.,T);return max(a*curve(T,(28,1),(33,.9),(37,.35),(40,0)),0),a*curve(T,(28,1.),(31.5,1.25),(34,2.6),(37,4.2),(40,4.6),(42.5,2.6),(44.6,.7),(46,0)),curve(T,(28,1),(33,.85),(38,.80),(42,1.),(45,1.7))
if __name__=='__main__':
    S='/tmp/claude-0/s/325160146313/scratchpad/p2';w=int(sys.argv[1]);start()
    for T in map(float,sys.argv[2:]):t=time.time();c=time.process_time();I=picture(T,w,spp=1,test=True);print(T,f'{time.time()-t:.1f}s cpu {time.process_time()-c:.1f}',flush=True);cv2.imwrite(f'{S}/w_{T:05.2f}.png',I[...,::-1])
