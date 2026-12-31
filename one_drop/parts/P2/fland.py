"""P2 final, the second half: the land of still 04 from way.at(T) at full size (aloft.py is the rough one). the painter is P3's improved one with leaves on the near crowns (fland.c).
   raw(T) → linear light, distance (both kept in data/parts/P2/land/ until the film is drawn)      steady(n) → the same, averaged over the frames around it, each moved to its place: no flicker of leaves
   shown(I,z) → what still 04's own look makes of it, 0…1        behind(D) → that picture as light in the units of still 03, so that mist can be put in front of it        python3 aloft.py w spp T …  tests"""
import sys,os,math,time,io,contextlib,ctypes as C,subprocess,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path[:0]=[HERE,ROOT,ROOT+'/scenes/land'];D=ROOT+'/data/parts/P2/f/land/';os.makedirs(D,exist_ok=True)
import way,film,kit
_so=HERE+'/fland_c.so'
if not os.path.exists(_so) or os.path.getmtime(HERE+'/fland.c')>os.path.getmtime(_so):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-I'+ROOT+'/scenes/land',HERE+'/fland.c','-o',_so,'-lm'],check=True)
_open=C.CDLL;C.CDLL=lambda p,*a,**k:_open(_so if str(p).endswith('scenes/land/land.so') else p,*a,**k)          # the land painter with P3's one repair
import render as RD,finish as FN
from lib import set_air
C.CDLL=_open
_up=False
def start():
    global _up
    if not _up:set_air(haze=.020e-3,ray=(7.13e-6,13.8e-6,32.9e-6),Hh=1100.,mix=500.,blue=1.5,absorb=.06,E0=(1.,.88,.82));RD.world();sk=RD.skylight(amb=1.);RD.skylight=lambda *a,**k:sk;_up=True
def camera(T,w,h):K=way.at(T);E=K['eye'];return kit.Cam(E,E+K['R'][2],(0,0,1),K['fov'],w,h),K
NEARK=1.
# ------------------------------------------------------------------ real trees on the near land (P2 final): one for every crown of the tree-height map, as tall as it is there
_tr=None
def plant():
    """where the crowns stand that come nearer than about four kilometres between 45 and 53.2 s → data/parts/P2/f/landtrees.npz"""
    f=ROOT+'/data/parts/P2/f/landtrees.npz'
    if os.path.exists(f):return np.load(f)['t']
    from scipy.ndimage import maximum_filter,minimum_filter,gaussian_filter;G=ROOT+'/data/land/';A=np.load(G+'A_h.npy',mmap_mode='r');B=np.load(G+'B_h.npy',mmap_mode='r');x0,x1,y0,y1=-4200.,4600.,-6900.,3200.;i0,i1,j0,j1=[int(q) for q in((x0+12000)/2,(x1+12000)/2,(y0+7000)/2,(y1+7000)/2)];h=np.array(A[j0:j1,i0:i1]);X=np.arange(i0,i1)*2.-12000;Y=np.arange(j0,j1)*2.-7000
    g=cv2.remap(np.asarray(B),((X+45000)/10).astype(np.float32)[None].repeat(len(Y),0),((Y+12000)/10).astype(np.float32)[:,None].repeat(len(X),1),cv2.INTER_LINEAR);c=h-g;q=gaussian_filter(h,.6)-gaussian_filter(h,6.);pr=h-minimum_filter(h,9);m=(q==maximum_filter(q,3))&((c>5)|(q>1.2));j,i=np.where(m);r=np.random.default_rng(91);x=X[i]+r.uniform(-1,1,len(i));y=Y[j]+r.uniform(-1,1,len(i));H=np.where(c[j,i]>9,c[j,i],np.maximum(c[j,i],np.clip(.8*pr[j,i],9,22)));H=np.clip(H,6,46);z=h[j,i]-H;ok=np.zeros(len(x),bool);P_=np.stack([x,y,z+H],1)
    for T in np.arange(45,53.3,.25):K=way.at(T);v=(P_-K['eye'])@K['R'].T;ok|=(v[:,2]>5)&(v[:,2]<2.05*K['f']*1920)&(np.abs(v[:,0])<.56/K['f']*v[:,2]+25)&(v[:,1]<.5*804/1920/K['f']*v[:,2]+40)&(-v[:,1]<.5*804/1920/K['f']*v[:,2]+45)
    x,y,z,H=x[ok],y[ok],z[ok],H[ok];t=np.stack([x,y,z,H,cv2.GaussianBlur(c.astype(np.float32),(0,0),6)[j[ok],i[ok]]],1).astype(np.float32);np.savez(f,t=t);print('trees on the land',len(t),'of',len(ok),'tall',np.percentile(H,[5,50,95]));return t
def trees_up():
    global _tr
    if _tr is not None:return
    import forest as Fo,flora,wood as Wd;L=Fo.L_;L.f_gbuf.argtypes=[C.c_void_p,C.c_void_p,C.c_float,C.c_int,C.c_int,C.c_float,C.c_float]+[C.c_void_p]*4+[C.c_float,C.c_int]+[C.c_void_p]*2;P=Wd.P;F32,F64=Wd.F32,Wd.F64;t=plant();z=np.load(ROOT+'/data/parts/P2/f/flora.npz');Fo.L_.set_noise(P(np.ascontiguousarray(np.load(ROOT+'/data/land/noise.npy'))),None);k=1700;Hm=[];_keep.append(z)
    for j in range(18):                                                                                # the broad-leaved and the hemlocks, three of each, as clumps
        q=flora.KIND[j//3];T_=z[f'T{j}'];H=float(z[f'SV{j}_0'][:,2].max());g=(.024,.050,.024) if q.get('fir') else flora.SPEC[q['leafs']]['green'];sk=[]
        for n in(520,130):
            V,A,F=flora.farmesh(T_,None,700+j,H,q['Rc'],q['base'] if 'base' in q else .14,g,flora.NEEDLE if q.get('fir') else flora.LEAF,n);V=V*np.array([1.45,1.45,1.],np.float32) if not q.get('fir') else V*np.array([1.15,1.15,1.],np.float32);m=(V.min(0)+V.max(0))/2;_keep.append((V,A,F));L.f_mesh(k,P(V),P(A),P(F),len(V),len(F),float(np.linalg.norm(V-m,axis=1).max()),*map(float,m));sk.append(k);k+=1
        s_=np.array([sk[0]]*4+[sk[1]],np.int32);_keep.append(s_);L.f_model(200+j,P(s_),None,0,float(np.linalg.norm(V-m,axis=1).max()),*map(float,m),0.);Hm.append(H)
    r=np.random.default_rng(92);o=np.zeros(len(t),Fo.TREE);o['p']=t[:,:3]-[0,0,.5];kind=r.choice(6,len(t),p=[.22,.26,.20,.24,.05,.03]);kind=np.where(t[:,3]<19,3,kind);kind=np.where((t[:,2]>1150)&(r.random(len(t))<.35),4,kind);mo=kind*3+r.integers(0,3,len(t));Hm=np.array(Hm);o['s']=t[:,3]*r.uniform(1.0,1.10,len(t))/Hm[mo];o['model']=200+mo;a=r.uniform(0,6.28,len(t));o['c'],o['n']=np.cos(a),np.sin(a);q=r.normal(0,1,(len(t),2));o['tint']=np.exp(.20*q[:,:1])*(1+np.array([.09,0,-.09])*q[:,1:]);o['ph']=r.random(len(t));_tr=o
    # the same trees seen from the sun
    S=way.SUN;mid=np.array([600.,-1600.,900.]);X,w,h=6200.,11264,2816;e=mid+S*6000;R=np.zeros((3,3));R[2]=-S;R[0]=np.cross(-S,[0,0,1.]);R[0]/=np.linalg.norm(R[0]);R[1]=np.cross(R[0],-S);q=F32([0]*6+[1e9]);L.f_gather(P(F64(e)),P(F64(R)),1.,w,h,P(o),len(o),P(q),.5,0.,0.,X,1e9);Z=np.empty((h,w),np.float32);L.f_see(P(F64(e)),P(F64(R)),1.,w,h,0,0,0,0,1.,X,0.,P(Z),None,None);sh=F64(np.concatenate([e,R.ravel()]));_keep.append((Z,sh));L.f_sun(3,P(Z),P(sh),X,h,w)
_keep=[];TREES=(45.,53.2);JIT=[(-.28,-.10),(.10,-.28),(.28,.10),(-.10,.28)]
def trees_for(c,K,w,h,spp,_l,n):
    """the trees seen from here, once for each of the spots within a point"""
    import forest as Fo,wood as Wd;trees_up();L=Fo.L_;P=Wd.P;F32,F64=Wd.F32,Wd.F64;e,R=F64(K['eye']),F64(K['R']);Z=np.empty((h,w),np.float32);I=np.empty((h,w),np.int32);Tr=np.empty((h,w),np.int32);out=[]
    for a in range(spp):
        jx,jy=JIT[a%4];jx+=.35*(((n*.7548777)%1)-.5);jy+=.35*(((n*.5698403)%1)-.5);L.f_gather(P(e),P(R),K['f']*w,w,h,P(_tr),len(_tr),P(F32([0]*6+[1000.])),(a+.5)/spp,0.,0.,0.,12000.);L.f_see(P(e),P(R),K['f']*w,w,h,jx,jy,0,0,1e9,0.,3.,P(Z),P(I),P(Tr));z=np.empty((h,w),np.float32);o=np.empty((h,w,8),np.uint8);L.f_gbuf(P(e),P(R),K['f']*w,w,h,jx,jy,P(Z),P(I),P(Tr),P(F64(way.SUN)),400.,a+n*4,P(z),P(o));out.append((z,o));_l.set_trees(a,P(z),P(o),jx,-jy,w)
    return out
GAIN=1.35
def draw(T,w=960,spp=4,seed=None,trees=True,box=None):
    start();h=round(w*402/960);c,K=camera(T,w,h);n=int(round(T*24));_l=__import__('lib')._l;_l.set_far.argtypes=[C.c_float,C.c_float];_l.set_near.argtypes=[C.c_float];_l.set_gain.argtypes=[C.c_float];_l.set_trees.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_float,C.c_float,C.c_int];_l.set_far(0.,1/c.f);on=trees and TREES[0]<=T<=TREES[1];_l.set_near(1. if on else 0.);_l.set_gain(GAIN);k=trees_for(c,K,w,h,spp,_l,n) if on else None
    with contextlib.redirect_stdout(io.StringIO()):I,z=RD.picture(c,spp,air=(160,68),seed=n*7+3 if seed is None else seed,box=box)
    _l.set_near(0.);del k;return I,z
A0,A1=round(45.2*24)-3,round(58.6*24)+4                                                                # the frames that are painted
def plan(n):
    """how fine frame n is painted: width, rays a point (1, 4, 9 or 16). every second frame only: steady() makes the ones between"""
    return (1920,4)
painted=lambda n:n%3==0
def raw(n):
    """frame n of the land: linear light, distance along the ray (m), painted once and kept"""
    f=f'{D}{n:05d}.npz'
    if not os.path.exists(f):I,z=draw(n/24,*plan(n));np.savez(f+'.tmp.npz',I=I.astype(np.float16),z=(z/100).astype(np.float16));os.replace(f+'.tmp.npz',f)
    if n not in _rc:
        if len(_rc)>14:_rc.pop(min(_rc))
        q=np.load(f);I,z=q['I'].astype(np.float32),q['z'].astype(np.float32)*100
        
        _rc[n]=(I,z)
    return _rc[n]
_rc={}
def flow(z,a,b,w,h):
    """where the points of frame a (camera way.at) lie in frame b. z = distance along the ray in a"""
    A,B=way.at(a),way.at(b);x=(np.arange(w)+.5-w/2)/(A['f']*w);y=(h/2-np.arange(h)-.5)/(A['f']*w);X,Y=np.meshgrid(x,y);d=X[...,None]*A['R'][0]+Y[...,None]*A['R'][1]+A['R'][2];d/=np.linalg.norm(d,axis=-1,keepdims=True);t=np.where(z>50,z,4e5);p=(A['eye']-B['eye'])+d*t[...,None];q=p@B['R'].T;g=B['f']*w;return (w/2+q[...,0]/q[...,2]*g-.5).astype(np.float32),(h/2-q[...,1]/q[...,2]*g-.5).astype(np.float32),np.linalg.norm(p,axis=-1).astype(np.float32)
def depth(n):
    """distance along each line of sight at frame n, from the nearest painted frame"""
    if painted(n):return cv2.medianBlur(raw(n)[1],3)
    m=n-1 if n%3==1 else n+1;zk=cv2.medianBlur(raw(m)[1],3);h,w=zk.shape;t=np.where(zk>50,zk,0).astype(np.float32);zk=t
    for _ in range(2):u,v,q=flow(t,n/24,m/24,w,h);z=cv2.remap(zk,u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE);t=np.where((z>50)&(t>50),np.maximum(t+z-q,51),z).astype(np.float32)
    return t
OWN=.047                                                                                    # a painted frame is softened this much where it is used unmoved, as the moved ones are softened by moving
def steady(n,k=None):
    """frame n as the mean of the painted frames around it, each moved to its place through the distances: no flicker of leaves"""
    k=6+4*film.ss(1318,1364,n) if k is None else k;z1=depth(n);h,w=z1.shape;s=np.zeros((h,w,3),np.float32);g=np.zeros((h,w),np.float32);near=None
    for m in sorted(range(max(A0,n-int(k)),min(A1,n+int(k))+1),key=lambda m:abs(m-n)):
        if not painted(m):continue
        J,zj=raw(m)
        if m==n:q=np.array([OWN,1-2*OWN,OWN],np.float32);J=cv2.sepFilter2D(J,-1,q,q);ok=np.ones((h,w),np.float32)
        else:u,v,t=flow(z1,n/24,m/24,w,h);J=np.maximum(cv2.remap(J,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0);zz=cv2.remap(zj,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);ok=((u>=0)&(v>=0)&(u<=w-1)&(v<=h-1)&((np.abs(zz-t)<.08*t+80)|(z1<50))).astype(np.float32)
        if near is None:near=J
        ok=ok*plan(m)[1]*(1-abs(m-n)/(k+1.5));s+=J*ok[...,None];g+=ok
    return np.where(g[...,None]>.05,s/np.maximum(g,1e-6)[...,None],near),z1
_ve=None
def veil(T):
    """the light of the darkest hundredth of the picture, as a smooth curve in time (finish.py measures it picture by picture, which would flicker)"""
    global _ve
    if _ve is None:
        f=ROOT+'/data/parts/P2/land/veil.npy'                                                              # the curve of the approved film: same tone
        if os.path.exists(f):_ve=np.load(f)
        else:return None
    return float(np.interp(T,_ve[0],_ve[1]))
def measure():
    N=[n for n in range(A0+(A0%2),A1+1,4)];v=[float(np.percentile(steady(n,2)[0][...,1],1)) for n in N];x=np.pad(np.log(v),6,'edge');g=np.exp(-.5*(np.arange(-6,7)/2.4)**2);g/=g.sum();np.save(D+'veil.npy',np.stack([np.array(N)/24,np.exp(np.convolve(x,g,'valid'))]));print(np.round(v,5))
def tone(I,z,T):
    v=veil(T) if T else None
    if v is None:return FN.tone(I,z,**FN.Q)
    p=np.percentile;np.percentile=lambda *a,**k:v
    try:return FN.tone(I,z,**FN.Q)
    finally:np.percentile=p
def shown(I,z,T=None):J=tone(I,z,T);h,w=J.shape[:2];k=w/1920;J=kit.glow(np.nan_to_num(J),.06,sizes=tuple(max(.6,s*k) for s in(3,9,28,85)));X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h)*h/w);return kit.film(J*(1-.10*(X*X+Y*Y))[...,None].astype(np.float32),FN.E['exposure'],FN.E['contrast'],FN.E['colour'])
_x=np.linspace(0,1,4097);_y=15.5*_x**6-40.14*_x**5+31.96*_x**4-6.868*_x**3+.4298*_x**2+.1191*_x-.00232;_j=np.argmax(_y>=_y.max()*.9999);_y=np.maximum.accumulate(_y[:_j+1]);_x=_x[:_j+1]
def behind(D,look):
    """undoes kit.film with the numbers of `look`: display 0…1 → linear light"""
    l=(D@np.array([.2126,.7152,.0722],np.float32))[...,None];y=np.clip(l+(D-l)/look['colour'],0,1)**(1/look['contrast']);y=np.clip(y@kit._A.T,1e-4,.9995);x=np.interp(y,_y,_x);x=2**(x*16.5-12.47393);return np.maximum((x@kit._B.T.astype(np.float64))*2**-look['exposure'],0).astype(np.float32)
if __name__=='__main__':
    S='/tmp/claude-0/s/325160146313/scratchpad/p2f';w,spp=int(sys.argv[1]),int(sys.argv[2]);t=time.time();start();print('open',round(time.time()-t,1))
    for T in map(float,sys.argv[3:]):t=time.time();c=time.process_time();I,z=draw(T,w,spp);print(T,f'{time.time()-t:.1f}s cpu {time.process_time()-c:.1f}',flush=True);q=shown(I,z);cv2.imwrite(f'{S}/l_{T:05.2f}.png',(q[...,::-1]*255).round().astype(np.uint8))
