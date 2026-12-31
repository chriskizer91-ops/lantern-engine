import forest,wood as Wd,way,time,sys,numpy as np,math
from forest import *
scene();T=float(sys.argv[1]);w=1920;h=804;K=way.at(T);e=way.towood(K['eye']);R=K['R']@way.M.T;fx=K['f']*w;Z=np.empty((h,w),np.float32);I=np.empty((h,w),np.int32);Tr=I.copy()
def tm(n,f):t=time.process_time();r=f();print(n,round(time.process_time()-t,2),r if r is not None else '')
for _ in range(2):
    tm('gather',lambda:L_.f_gather(P(F64(e)),P(F64(R)),fx,w,h,P(forest.ALL),len(forest.ALL),P(Q),.5,T,1.,0.,1100.));tm('see',lambda:L_.f_see(P(F64(e)),P(F64(R)),fx,w,h,0,0,0,0,K['L'],0.,.35,P(Z),P(I),P(Tr)))
