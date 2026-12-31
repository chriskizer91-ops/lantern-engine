"""our own piece of universe: gravity on a mesh, from the true ripples of the young universe (Planck 2018) to today.
python3 pm.py run NAME L N NG [seed] [steps]    L box in Mpc (no h), N^3 particles, NG^3 mesh. result: data/web/NAME.npz-like folder (pos.npy in Mpc, float32, lattice order)"""
import sys,os,json,time,ctypes,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));D=os.path.abspath(HERE+'/../../data/web');TH=int(os.environ.get('HEAVY_CORES','2'))
os.environ['OMP_NUM_THREADS']=str(TH)
import pyfftw;pyfftw.config.NUM_THREADS=TH
if not os.path.exists(HERE+'/libpm.so') or os.path.getmtime(HERE+'/libpm.so')<os.path.getmtime(HERE+'/pm.c'):os.system(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC {HERE}/pm.c -o {HERE}/libpm.so -lm')
C=ctypes.CDLL(HERE+'/libpm.so');fp=np.ctypeslib.ndpointer(np.float32,flags='C');lp=np.ctypeslib.ndpointer(np.int64,flags='C');ll,i_,f_=ctypes.c_longlong,ctypes.c_int,ctypes.c_float
C.deposit.argtypes=[fp,ll,fp,i_];C.green.argtypes=[fp,i_,f_,f_];C.kick.argtypes=[fp,fp,ll,fp,i_,f_];C.drift.argtypes=[fp,fp,ll,f_,f_];C.sample.argtypes=[fp,ll,fp,i_,fp];C.fof.argtypes=[fp,ll,i_,f_,lp]
for n in('deposit','green','kick','drift','sample','fof'):getattr(C,n).restype=None
h,Om,Ob,ns,s8=.6736,.3153,.0493,.9649,.8111                    # Planck 2018
E=lambda a:np.sqrt(Om/a**3+1-Om)
_a=np.linspace(1e-4,1.0,20001);_I=np.concatenate([[0],np.cumsum(.5*((1/(_a*E(_a))**3)[1:]+(1/(_a*E(_a))**3)[:-1])*np.diff(_a))]);_D=E(_a)*_I;_D/=_D[-1]
Dg=lambda a:np.interp(a,_a,_D)                                  # growth of ripples, 1 today
def Fg(a):e=1e-4;return a**3*E(a)*(Dg(min(a+e,1.))-Dg(a-e))/((min(a+e,1.))-(a-e))
def power():
    """today's straight-line (linear) power spectrum, k in 1/Mpc, P in Mpc^3"""
    f=D+'/pk.npy'
    if not os.path.exists(f):
        sys.path.append(D+'/py');import camb
        p=camb.CAMBparams();p.set_cosmology(H0=100*h,ombh2=Ob*h*h,omch2=(Om-Ob)*h*h,mnu=0);p.InitPower.set_params(ns=ns);p.set_matter_power(redshifts=[0],kmax=60);r=camb.get_results(p);k,z,P=r.get_matter_power_spectrum(minkh=1e-4,maxkh=50,npoints=800);P=P[0]*(s8/r.get_sigma8()[0])**2;np.save(f,np.array([k*h,P/h**3]))
    return np.load(f)
def fftplan(ng):
    a=pyfftw.empty_aligned((ng,ng,ng+2),np.float32);c=a.view(np.complex64);return a,c,pyfftw.FFTW(a[:,:,:ng],c,axes=(0,1,2),threads=TH,flags=('FFTW_ESTIMATE',)),pyfftw.FFTW(c,a[:,:,:ng],axes=(0,1,2),direction='FFTW_BACKWARD',threads=TH,flags=('FFTW_ESTIMATE','FFTW_DESTROY_INPUT'))
def rf(a):return pyfftw.interfaces.numpy_fft.rfftn(a.astype(np.float32,copy=False),threads=TH).astype(np.complex64,copy=False)
def irf(a,n):return pyfftw.interfaces.numpy_fft.irfftn(a,s=(n,n,n),axes=(0,1,2),threads=TH).astype(np.float32,copy=False)
def noise(N,seed,base=384):
    """white noise in Fourier space. the coarse part is the same whatever N is, so a finer run gives the same universe"""
    a=rf(np.random.default_rng(seed).standard_normal((base,)*3,dtype=np.float32))/base**1.5
    if N==base:return a
    b=rf(np.random.default_rng(seed+1).standard_normal((N,)*3,dtype=np.float32))/N**1.5;m=min(base,N)//2;i=np.r_[0:m,-m+1:0];b[np.ix_(i,i,np.arange(m))]=a[np.ix_(i,i,np.arange(m))];return b
def kgrid(N,L):k=2*np.pi*np.fft.fftfreq(N,L/N).astype(np.float32);kz=2*np.pi*np.fft.rfftfreq(N,L/N).astype(np.float32);return k[:,None,None],k[None,:,None],kz[None,None,:]
def start(dk,N,L,a):
    """second-order (2LPT) start. dk: Fourier density today (linear), numpy norm. returns positions, momenta in Mpc"""
    kx,ky,kz=K=kgrid(N,L);k2=kx*kx+ky*ky+kz*kz;k2[0,0,0]=1;ph=dk/k2          # -phi
    q=(np.arange(N,dtype=np.float32)*(L/N));x=np.empty((N,N,N,3),np.float32);p=np.empty_like(x);D1=Dg(a);D2=-3/7*Om**(-1/143)*D1**2;F1=Fg(a);O=Om/a**3/E(a)**2;f2=2*O**(6/11.);F2=f2*D2*a*a*E(a)
    d=[irf(-K[i]*K[i]*ph,N) for i in range(3)];s=d[0]*d[1]+d[0]*d[2]+d[1]*d[2];del d
    for i,j in((0,1),(0,2),(1,2)):s-=irf(-K[i]*K[j]*ph,N)**2
    ph2=rf(s)/k2;ph2[0,0,0]=0;del s
    for i in range(3):
        p1=irf(1j*K[i]*ph,N);p2=irf(1j*K[i]*ph2,N);x[...,i]=D1*p1-D2*p2;p[...,i]=F1*p1-F2*p2      # p1 = -grad phi1, p2 = -grad phi2
        x[...,i]+=q.reshape([-1 if j==i else 1 for j in range(3)])
    return np.mod(x,L).reshape(-1,3),p.reshape(-1,3)
def evolve(x,p,N,L,ng,a0,steps,log=print,soft=0.,save=None):
    x*=ng/L;p*=ng/L;n=len(x);x[x>=ng]-=ng;A=np.linspace(a0,1,steps+1);g,c,fw,bw=fftplan(ng);mean=n/ng**3;t=time.time()
    def force(ar):
        C.deposit(x,n,g,ng);fw.execute();C.green(g,ng,1/(mean*ng**3),soft);bw.execute()
    # kick-drift-kick, factors that keep the slow growth of big waves exact (FastPM, Feng 2016)
    force(A[0]);ar=A[0]
    for i in range(steps):
        a,b=A[i],A[i+1];m=(a+b)/2;C.kick(x,p,n,g,ng,-(Fg(m)-Fg(a))/Dg(ar));C.drift(x,p,n,(Dg(b)-Dg(a))/Fg(m),ng);force(b);ar=b;C.kick(x,p,n,g,ng,-(Fg(b)-Fg(m))/Dg(ar))
        if log and (i%4==0 or i==steps-1):log(f'step {i+1}/{steps} a={b:.3f} {time.time()-t:.0f}s')
    x*=L/ng;return x,p
def linear(N,L,seed):
    k,P=power();K=kgrid(N,L);kk=np.sqrt(K[0]**2+K[1]**2+K[2]**2);kk[0,0,0]=1;d=noise(N,seed)*np.interp(kk,k,np.sqrt(P)).astype(np.float32)*np.float32(math.sqrt(N**3/L**3)*N**1.5);d[0,0,0]=0;return d
def spectrum(x,L,ng=256):
    g,c,fw,bw=fftplan(ng);y=(x*(ng/L)).astype(np.float32);C.deposit(y,len(y),g,ng);g/=len(y)/ng**3;fw.execute();K=kgrid(ng,L);kk=np.sqrt(K[0]**2+K[1]**2+K[2]**2);p=np.abs(c)**2/ng**6*L**3;W=1
    for i in range(3):W=W*np.sinc(K[i]*L/ng/2/np.pi)**4
    b=np.geomspace(2*np.pi/L,np.pi*ng/L*.7,18);j=np.digitize(kk.ravel(),b);w=np.ones_like(kk);w[...,1:-1]=2;n=np.bincount(j.ravel(),w.ravel(),19);return np.bincount(j.ravel(),(kk*w).ravel(),19)[1:18]/n[1:18],np.bincount(j.ravel(),(p/W*w).ravel(),19)[1:18]/n[1:18]
if __name__=='__main__' and sys.argv[1]=='run':
    name=sys.argv[2];L=float(sys.argv[3]);N,ng=int(sys.argv[4]),int(sys.argv[5]);seed=int((sys.argv+[0]*9)[6] or 7);steps=int((sys.argv+[0]*9)[7] or 32);a0=.04;t=time.time()
    d=linear(N,L,seed);x,p=start(d,N,L,a0);del d;print('start',time.time()-t,'rms shift',np.sqrt(((np.mod(x.reshape(N,N,N,3)[::8,::8,::8]-np.stack(np.meshgrid(*[np.arange(0,N,8)*L/N]*3,indexing='ij'),-1)+L/2,L)-L/2)**2).sum(-1).mean()),flush=True)
    k0,P0=spectrum(x,L);x,p=evolve(x,p,N,L,ng,a0,steps,lambda s:print(s,flush=True));np.save(f'{D}/{name}_pos.npy',x);json.dump(dict(L=L,N=N,ng=ng,seed=seed,steps=steps,a0=a0),open(f'{D}/{name}.json','w'))
    if '--vel' in sys.argv:np.save(f'{D}/{name}_mom.npy',(p*(L/ng)).astype(np.float16))
    k1,P1=spectrum(x,L);k,P=power()
    for a,b,q in zip(k0,P0,P1):T=np.interp(a,k,P);print(f'k {a:.3f}  linear {T:9.1f}  start/linear {b/T/Dg(a0)**2:.3f}  today/linear {q/T:.3f}')
    print('done',time.time()-t)
