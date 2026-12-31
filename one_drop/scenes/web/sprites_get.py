"""real galaxies' photographs (DESI Legacy Surveys DR10, linear light, three filters) for the nearest galaxies of the picture. python3 sprites_get.py 420"""
import sys,os,io,numpy as np,requests,time;from concurrent.futures import ThreadPoolExecutor;from astropy.io import fits
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../data/web');z=np.load(D+'/real.npz');n=int(sys.argv[1]);r=np.random.default_rng(3);S=requests.Session();S.headers['User-Agent']='film-stills-script'
d=np.linalg.norm(z['p'],axis=1);rs=z['r']/d/1e3*206265;ok=(np.abs(z['b'])>32)&(z['dec']<31)&(z['dec']>-60)&(rs>17)&(rs<75)&(d>12);T=z['T'];MK=z['MK'];pick=[]
for m,q in(((T<=-1)&(T>=-7)&(MK<-24.6),.16),((T<=-1)&(T>=-7)&(MK>-24.6),.14),((T>=0)&(T<=3)&(MK<-23.3),.24),((T>=4)&(T<=7)&(MK<-22.),.28),((T>=6)&(T<=20)&(MK>-22.8),.18)):
    i=np.where(ok&m)[0];print(len(i));pick+=list(r.choice(i,min(len(i),int(n*q)),False))
pick=np.array(pick);A=np.zeros((len(pick),3,128,128),np.float32);fov=np.clip(rs[pick]*6.5,110,460)/3600
def one(a):
    k,b=a;c='grz'[b]
    for t in range(4):
        try:
            q=S.get('https://alasky.cds.unistra.fr/hips-image-services/hips2fits',params=dict(hips=f'CDS/P/DESI-Legacy-Surveys/DR10/{c}',width=128,height=128,fov=float(fov[k]),ra=float(z['ra'][pick[k]]),dec=float(z['dec'][pick[k]]),projection='TAN',format='fits'),timeout=60);q.raise_for_status();A[k,b]=fits.getdata(io.BytesIO(q.content));return
        except Exception as e:time.sleep(1.5*(t+1))
    A[k,b]=np.nan
with ThreadPoolExecutor(5) as P:
    for j,_ in enumerate(P.map(one,[(k,b) for k in range(len(pick)) for b in range(3)])):
        if j%200==0:print(j,flush=True)
np.savez(D+'/sprites_raw.npz',A=A,i=pick,fov=fov,kpc=fov*np.pi/180*d[pick]*1e3,T=T[pick],MK=MK[pick],rs=rs[pick],name=z['name'][pick]);print('done',np.isnan(A).any((1,2,3)).sum(),'bad')
