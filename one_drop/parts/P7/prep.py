"""everything part 7 needs from the big data, once.  python3 prep.py web | real   (through heavy.py)"""
import os,sys,time,ctypes as C,numpy as np,json
HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');sys.path[:0]=[HERE,ONE];TH=int(os.environ.get('HEAVY_CORES','4'));os.environ['OMP_NUM_THREADS']=str(TH)
CACHE=ONE+'/data/parts/P7';WD=ONE+'/data/web';os.makedirs(CACHE,exist_ok=True)
if not os.path.exists(HERE+'/libpts.so') or os.path.getmtime(HERE+'/libpts.so')<os.path.getmtime(HERE+'/pts.c'):os.system(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC {HERE}/pts.c -o {HERE}/libpts.so -lm')
_l=C.CDLL(HERE+'/libpts.so');_l.sheetpts.restype=C.c_longlong;_p=lambda a:None if a is None else a.ctypes.data_as(C.c_void_p);ll,i_,f_,d_=C.c_longlong,C.c_int,C.c_float,C.c_double
_l.sheetpts.argtypes=[C.c_void_p]*2+[i_,f_]+[C.c_void_p]*2+[d_]*9+[f_]*4+[i_,f_,i_]+[C.c_void_p]*2+[ll]
_l.gas.argtypes=[C.c_void_p]*2+[ll,d_,d_,i_,i_,f_,f_,f_,i_,C.c_void_p,i_,i_,f_,C.c_void_p];_l.dots.argtypes=[C.c_void_p]*2+[ll,i_,i_,C.c_void_p];_l.ovals.argtypes=_l.dots.argtypes
def sheet(name,c,R,D,mx,my,z0,z1,zi0,zi1,keep,b0,db,bmin,s0,img,ax=.4663,ay=.1953):
    I=json.load(open(f'{WD}/{name}.json'));x=np.load(f'{WD}/{name}_pos.npy');r=np.log(np.maximum(np.load(f'{WD}/{name}_rho.npy'),.02)).astype(np.float32);c=np.ascontiguousarray(c,np.float64);R=np.ascontiguousarray(R,np.float64);a=[_p(x),_p(r),I['N'],I['L'],_p(c),_p(R),D,ax,ay,mx,my,z0,z1,zi0,zi1,keep,b0,db,bmin,s0,(I['L']/I['N'])**3,img];t=time.time();n=_l.sheetpts(*a,None,None,0);print(name,'points',n/1e6,'million',round(time.time()-t,1),'s',flush=True);X=np.empty((n,4),np.float32);B=np.empty(n,np.uint8);m=_l.sheetpts(*a,_p(X),_p(B),n);assert m==n;return X,B
def web():
    argv=sys.argv;sys.argv=['x'];sys.path.insert(0,ONE+'/scenes/web');from draw12 import camera,B0,DB;M=json.load(open(ONE+'/scenes/web/match.json'))['view'];cam=camera(M['halo'],M['view'],M['roll'],1920,wide=M['wide_Mpc'],nv=M['nv']);np.savez(CACHE+'/cam12.npz',c=cam.c,R=cam.R,d=cam.d,f=cam.f)
    X,B=sheet('web384',cam.c,cam.R,620.,8.,8.,-120.,400.,-105.,100.,.12,B0,DB,float(os.environ.get('BMIN',.8)),2,2);q=int(os.environ.get('KEEP1OF','3'));X=np.ascontiguousarray(X[::q]);B=np.ascontiguousarray(B[::q]);X[:,3]*=q;np.save(CACHE+'/web_X.npy',X);np.save(CACHE+'/web_B.npy',B);print(np.bincount(B//32),X[:5])
def haze():
    """the threads between us and the slice of still 12 that is lit: only a faint haze"""
    from draw12 import B0,DB
    q=np.load(CACHE+'/cam12.npz');X,B=sheet('web384',q['c'],q['R'],620.,20.,20.,-300.,-150.,0.,0.,.16,B0,DB,2.5,1,2);np.save(CACHE+'/haze_X.npy',X);np.save(CACHE+'/haze_B.npy',B)
if __name__=='__main__':
    sys.path.insert(0,ONE+'/scenes/web')
    t=time.time();globals()[sys.argv[1]]();import resource;print('time',round(time.time()-t,1),'cpu',round(time.process_time(),1),'GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
