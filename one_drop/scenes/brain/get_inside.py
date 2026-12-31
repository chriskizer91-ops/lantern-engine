from inside import *
import sys
q=swc(10206)[584,:3].astype(float)
for b in [int(x) for x in sys.argv[1].split(',')]:
    t=time.time();o=inside(b,q-90,q+90,rmin=float(sys.argv[2]));print(b,len(o['P']),time.time()-t,flush=True)
