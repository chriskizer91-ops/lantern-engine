"""shared by both pictures: the C parts, halos, galaxies in halos"""
import os,sys,ctypes,json,time,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.abspath(HERE+'/../..'));D=os.path.abspath(HERE+'/../../data/web');TH=int(os.environ.get('HEAVY_CORES','2'));os.environ['OMP_NUM_THREADS']=str(TH)
if not os.path.exists(HERE+'/libweb.so') or os.path.getmtime(HERE+'/libweb.so')<os.path.getmtime(HERE+'/web.c'):os.system(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC {HERE}/web.c -o {HERE}/libweb.so -lm')
W=ctypes.CDLL(HERE+'/libweb.so');fp=np.ctypeslib.ndpointer(np.float32,flags='C');dp=np.ctypeslib.ndpointer(np.float64,flags='C');ll,i_,f_=ctypes.c_longlong,ctypes.c_int,ctypes.c_float
W.sheetgrid.argtypes=[fp,i_,f_,i_,fp,i_];W.gridat.argtypes=[fp,ll,fp,i_,f_,fp];W.rings.argtypes=[fp,fp,ll,fp,i_,fp,i_,i_,fp];W.sheet.argtypes=[fp,fp,i_,f_,dp,i_,fp,i_,f_,f_,f_,i_,f_,fp,i_,ctypes.c_void_p]
W.fof.argtypes=[fp,ll,i_,f_,np.ctypeslib.ndpointer(np.int64,flags='C')]
for n in('fof','sheetgrid','gridat','rings','sheet'):getattr(W,n).restype=None
def density(name,ng,s=3):
    """density at every particle (mean 1), from the folded sheet. saves NAME_rho.npy"""
    I=json.load(open(f'{D}/{name}.json'));x=np.load(f'{D}/{name}_pos.npy');g=np.empty((ng,)*3,np.float32);t=time.time();W.sheetgrid(x,I['N'],I['L'],s,g,ng);print('sheet on grid',time.time()-t,'mean',g[::4].mean(),'max',g.max(),flush=True);r=np.empty(len(x),np.float32);W.gridat(x,len(x),g,ng,I['L'],r);np.save(f'{D}/{name}_rho.npy',r);print('density',np.percentile(r[::97],[1,10,50,90,99,99.9]),time.time()-t);return g
def halos(name,b=.2,nmin=10,cut=12.):
    """friends of friends → halo list (x,y,z Mpc, mass Msun, radius Mpc)"""
    import pm;I=json.load(open(f'{D}/{name}.json'));L=I['L'];x=np.load(f'{D}/{name}_pos.npy',mmap_mode='r');r=np.load(f'{D}/{name}_rho.npy',mmap_mode='r');k=np.where(np.asarray(r)>cut)[0];y=np.asarray(x[k]);n=len(y);print('dense particles',n,flush=True)
    m=min(900,int(L/(L/I['N']*b)));G=np.float32(1.);yy=(y*(m/L)).astype(np.float32);yy[yy>=m]-=m;lab=np.empty(n,np.int64);W.fof(yy,n,m,b/I['N']*m,lab);u,inv,c=np.unique(lab,return_inverse=True,return_counts=True);ok=c>=nmin;print('halos',ok.sum(),flush=True)
    ref=y[u][inv];d=y-ref;d-=L*np.round(d/L);cen=np.stack([np.bincount(inv,d[:,i]) for i in range(3)],1)/c[:,None];d-=cen[inv];rr=np.sqrt(np.bincount(inv,(d*d).sum(1))/c);P=np.mod(y[u]+cen,L);mp=2.775e11*pm.Om*pm.h**2*(L/I['N'])**3
    # the densest spot of each halo is a better middle than the average
    np.savez(f'{D}/{name}_halos.npz',p=P[ok].astype(np.float32),M=(c[ok]*mp).astype(np.float32),r=rr[ok].astype(np.float32),mp=mp);print('biggest',np.sort(c[ok]*mp)[-5:],'per Mpc3 >1.5e12',(c*mp>1.5e12).sum()/L**3)
if __name__=='__main__':
    a=sys.argv
    if a[1]=='prep':density(a[2],int(a[3]),int(a[4]));halos(a[2])
