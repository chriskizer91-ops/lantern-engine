"""large photographs (512 px, three filters, linear light) of the few galaxies that stand near the camera in 11: DESI Legacy Surveys DR10. python3 heroes_get.py → data/web/heroes_raw.npz"""
import os,io,time,numpy as np,requests;from concurrent.futures import ThreadPoolExecutor;from astropy.io import fits
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../data/web');S=requests.Session();S.headers['User-Agent']='film-stills-script';Z=np.load(D+'/real.npz');sp=np.load(D+'/sprites.npz');ok=np.where(sp['ok'])[0]
# from the sheet of small cut-outs (row, column), and some larger ones by rough place on the sky (degrees), long diameter in arc minutes
SHEET=[(5,2),(5,6),(5,12),(5,16),(6,9),(6,10),(6,11),(7,2),(7,4),(7,8),(7,9),(7,17),(8,3),(8,8),(8,15),(8,16),(9,9),(9,12),(10,1),(10,6),(10,16),(11,8),(11,10),(12,15),(12,17),(13,0),(11,16)]
SKY=[('n5364',209.050,5.0145,6.8),('n1255',48.3835,-25.7252,4.2),('n5247',204.5127,-17.884,5.6),('n5248',204.3836,8.8851,6.2),('n1232',47.4396,-20.5793,7.4),('n1187',45.6568,-22.8681,5.5),('n1425',55.5479,-29.8934,5.8),('n1350',52.784,-33.6288,5.2),('n289',13.1765,-31.2058,5.1),('n3338',160.5314,13.747,5.9),('n578',22.6208,-22.6667,4.9),('n5746',221.2333,1.9547,7.4),('n5170',202.4535,-17.9665,8.3)]
d=np.linalg.norm(Z['p'],axis=1);T=[]
for r,c in SHEET+[k for k in(172,193,175,131)]*0:k=ok[r*18+c];i=sp['i'][k];T.append((f's{k}',float(Z['ra'][i]),float(Z['dec'][i]),float(sp['kpc'][k]/1e3/d[i]*180/np.pi),float(sp['kpc'][k]),float(sp['MK'][k]),int(sp['T'][k])))
for k in(172,193,175,131):i=sp['i'][k];T.append((f's{k}',float(Z['ra'][i]),float(Z['dec'][i]),float(sp['kpc'][k]/1e3/d[i]*180/np.pi),float(sp['kpc'][k]),float(sp['MK'][k]),int(sp['T'][k])))
for n_,ra,de,D25 in SKY:
    a=np.hypot((Z['ra']-ra)*np.cos(np.radians(de)),Z['dec']-de);a[~Z['main']]=9;i=int(np.argmin(a));f=D25*1.7/60;T.append((n_,float(Z['ra'][i]),float(Z['dec'][i]),f,f*np.pi/180*d[i]*1e3,float(Z['MK'][i]),int(Z['T'][i])));print(n_,Z['name'][i],'off by',round(a[i]*3600,1),'arcsec, distance',round(float(d[i]),1),'Mpc')
n=512;A=np.zeros((len(T),3,n,n),np.float32)
def one(a):
    i,b=a
    for t in range(4):
        try:q=S.get('https://alasky.cds.unistra.fr/hips-image-services/hips2fits',params=dict(hips=f'CDS/P/DESI-Legacy-Surveys/DR10/{"grz"[b]}',width=n,height=n,fov=T[i][3],ra=T[i][1],dec=T[i][2],projection='TAN',format='fits'),timeout=90);q.raise_for_status();A[i,b]=fits.getdata(io.BytesIO(q.content));return
        except Exception as e:err=e;time.sleep(2*(t+1))
    print(T[i][0],b,str(err)[:60]);A[i,b]=np.nan
if __name__=='__main__':
    t=time.time()
    with ThreadPoolExecutor(5) as P:
        for j,_ in enumerate(P.map(one,[(i,b) for i in range(len(T)) for b in range(3)])):
            if j%20==0:print(j,round(time.time()-t),flush=True)
    np.savez(D+'/heroes_raw.npz',A=A,name=[t[0] for t in T],kpc=[t[4] for t in T],MK=[t[5] for t in T],T=[t[6] for t in T],ra=[t[1] for t in T],dec=[t[2] for t in T]);print('bad',[t[0] for t,a in zip(T,A) if np.isnan(a).any() or a.max()<=0])
