"""step 1b: the far north, which the weather satellites cannot see: real pictures from the polar satellites NOAA-20 and NOAA-21 (day/night band, 750 m), taken 15 minutes
   before to 35 minutes after our moment. each piece is downloaded, cleared of air, laid on a 4 km polar grid, and deleted.  python3 polar.py n20:1057,1059 n21:1146"""
import sys,os,json,re,h5py,cv2
from geo import *
import get,air
N=2000;K=4.0                                                     # grid: N x N, K km, pole in the middle (stereographic, true at the pole), 0 deg east downward
def st(lat,lon):r=2*6371*np.tan(np.radians(90-lat)/2)/K;o=np.radians(lon);return N/2-.5+r*np.sin(o),N/2-.5+r*np.cos(o)
def back(x,y):x,y=x-N/2+.5,y-N/2+.5;r=np.hypot(x,y)*K;return 90-np.degrees(2*np.arctan(r/2/6371)),np.degrees(np.arctan2(x,y))
E0=1.0
def piece(r,A):
    b=f"https://{r['b']}.s3.amazonaws.com/";sat,d,t,e,orb=re.search(r'GDNBO_(\w+)_(d\d+)_(t\d+)_(e\d+)_(b\d+)',r['key']).groups();k=[x for x,_ in get.ls(r['b'],f"VIIRS-DNB-SDR/2026/07/07/SVDNB_{sat}_{d}_{t}") if x.endswith('.h5')][0];g=get.get(b+r['key']);s=get.get(b+k)
    G=h5py.File(g)['All_Data/VIIRS-DNB-GEO_All'];q=lambda n:G[n][:];la,lo,vz,az,sz=q('Latitude_TC'),q('Longitude_TC'),q('SatelliteZenithAngle'),q('SatelliteAzimuthAngle'),q('SolarZenithAngle');L=h5py.File(s)['All_Data/VIIRS-DNB-SDR_All/Radiance'][:]*1.0
    ok=(la>-90)&(L>-1)&(vz>=0);f=8;i=np.s_[f//2::f,f//2::f];n=ll(la[i],lo[i]);up=n;east=np.stack([-np.sin(np.radians(lo[i])),np.cos(np.radians(lo[i])),0*lo[i]],-1);north=np.cross(up,east);z,a=np.radians(np.clip(vz[i],0,75)),np.radians(az[i]);v=np.cos(z)[...,None]*up+np.sin(z)[...,None]*(np.cos(a)[...,None]*north+np.sin(a)[...,None]*east)
    o=(6371*n+v*3000).reshape(-1,3);P=np.zeros((len(o),1));T=np.ones((len(o),1))
    air_each(o,-v.reshape(-1,3),SUN,A,P,T);S=la[i].shape;big=lambda x:cv2.resize(x.reshape(S).astype(np.float32),(la.shape[1],la.shape[0]),interpolation=cv2.INTER_LINEAR);P,T=big(P),big(T)
    x,y=st(la,lo);X,Y=np.round(x),np.round(y);ok&=(X>=0)&(X<N)&(Y>=0)&(Y<N);j=(Y[ok]*N+X[ok]).astype(int);w=(np.cos(np.radians(vz[ok]))**2)
    os.remove(g);os.remove(s);return [np.bincount(j,w*c,N*N).reshape(N,N) for c in(np.ones(len(j)),L[ok],P[ok],T[ok],vz[ok],sz[ok])]
from numba import njit,prange
@njit(parallel=True,cache=True)
def air_each(o,d,s,A,P,T):
    for i in prange(len(o)):
        l=np.empty(1);q=np.empty(1);air.march(o[i],d[i],s,6371.,A,l,q,32);P[i]=l;T[i]=q
if __name__=='__main__':
    R=[r for r in json.load(open(D+'viirs_geo.json')) if 'err' not in r];A=air.build([690.],haze=.04,alb=.1)
    for a in sys.argv[1:]:
        sat,ts=a.split(':');out=D+f'polar_{sat}.npz';acc=list(np.load(out)['a']) if os.path.exists(out) else [np.zeros((N,N)) for _ in range(6)];done=set(np.load(out)['t'].tolist()) if os.path.exists(out) else set()
        for t in ts.split(','):
            if t in done:continue
            r=next(r for r in R if f'-{sat.rstrip("ab")}-' in r['b'] and r['t'][:4]==t);p=piece(r,A);acc=[u+v for u,v in zip(acc,p)];done.add(t);np.savez(out,a=np.array(acc,np.float32),t=np.array(sorted(done)));print(sat,t,'pixels',int((p[0]>0).sum()),flush=True)
