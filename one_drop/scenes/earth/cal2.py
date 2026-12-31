import sys;sys.argv=['x']
from maps import *
g=np.load(mp('map_g19')).astype(np.float32);w=np.load(mp('map_g19w')).astype(np.float32);la,lo=grid(0,H);h=np.load(mp('map_h')).astype(np.float32);mu=ll(la,lo)@SUN;vz=vza(la,lo,-75.)
lam=[470.,550.,640.];A=air.build(lam,haze=.04,alb=.1)
for z0,z1 in((0,2),(2,5),(5,9),(9,15)):
    for m0,m1 in((0,.03),(.03,.07),(.07,.15),(.15,.3),(.3,.5),(.5,.75),(.75,1)):
        k=(w>.95)&(h>=z0)&(h<z1)&(mu>=m0)&(mu<m1)&(g[0]>.45*np.maximum(mu,.02))&(vz<72)
        if k.sum()<300:continue
        mm=float(mu[k].mean());z=(z0+z1)/2;E=air.groundlight(np.array([z*1.]),np.array([mm]),A)[0];o=np.empty(3);air.msL(A[1],6371.+z,mm,o);print(z,m0,k.sum(),'blue/red measured',np.median(g[1][k]/g[0][k]).round(3),'direct light blue/red',(E[0]/E[2]).round(3),'+sky x1.6',((E+1.6*o)[0]/(E+1.6*o)[2]).round(3),'+sky x3.14',((E+3.14*o)[0]/(E+3.14*o)[2]).round(3), 'red',np.median(g[0][k]).round(3),'E',(E+1.6*o)[2].round(3))
