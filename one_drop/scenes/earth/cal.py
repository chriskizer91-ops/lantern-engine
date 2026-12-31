import sys;sys.argv=['x']
from maps import *
from polar import st
g=np.load(mp('map_g19')).astype(np.float32);w=np.load(mp('map_g19w')).astype(np.float32);la,lo=grid(0,H);vz=vza(la,lo,-75.);mu=ll(la,lo)@SUN
v=np.asarray(netCDF4.Dataset(gm('VIS'))['data'][0]).astype(np.float32);m=merc(v,la,lo);S=sample(np.load(D+'g19_vis.npy')[0].astype(np.float32),la,lo,0*la,-75.)[0]
k=(lo>-70)&(lo<-35)&(np.abs(la)<60)&(m>0)&(mu>.1);print('GOES sector: value → measured rho')
for a in range(10,250,20):
    q=k&(np.abs(m-a)<2)
    if q.sum()>200:print(a,np.median(S[q]).round(4),(np.median(S[q])/(a/255)**2).round(3))
P,T=tables(0.,[640.]);big=lambda x:cv2.resize(x[:,:,0,0],(W,H));p,t=big(P),big(T);k=(lo>-26)&(lo<-12)&(la>-35)&(la<58)&(m>0)&(w>.6);print('Meteosat sector: value → light at the ground (GOES), after air')
for a in range(10,250,20):
    q=k&(np.abs(m-a)<3)
    if q.sum()>60:
        x=np.median((g[0]*t+p)[q]);print(a,q.sum(),x.round(4),(x/(a/255)**2).round(3))
for s in('n20','n21'):
    a=np.load(D+f'polar_{s}.npz')['a'];n=np.maximum(a[0],1e-9);r,pp,tt=a[1]/n,a[2]/n,a[3]/n;X,Y=st(la,lo);sm=lambda c:cv2.remap(c.astype(np.float32),X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR);R=sm(r);PP=sm(pp);TT=sm(tt);C=sm((a[0]>0).astype(np.float32));k=(C>.99)&(w>.9)&(mu>.25)&(la>55);q=np.median(R[k&(g[0]>.2)]/(g[0]*TT+PP)[k&(g[0]>.2)]);print(s,k.sum(),'1/E0:',q)
    for lo_,hi_ in((0,.05),(.05,.1),(.1,.2),(.2,.4),(.4,.8)):
        z=k&(g[0]>lo_)&(g[0]<=hi_);print(lo_,np.median(((R/q-PP)/TT)[z]).round(3) if z.sum()>50 else '')
