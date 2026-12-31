"""more real photographs for the galaxies that pass us: DESI Legacy Surveys DR10, filters g r z, 512 points.  python3 more_get.py → data/parts/P6/more_raw.npz (made smaller and cleaned by more.py, then deleted)"""
import os,io,time,numpy as np,requests;from concurrent.futures import ThreadPoolExecutor;from astropy.io import fits
HERE=os.path.dirname(os.path.abspath(__file__));KEEP=os.path.abspath(HERE+'/../../data/parts/P6')+'/';S=requests.Session();S.headers['User-Agent']='film-stills-script'
L=[('n1097',41.579,-30.275,9.3),('n1398',54.717,-26.337,7.1),('n1300',49.921,-19.411,6.2),('n1566',65.0017,-54.938,8.0),('n1672',71.427,-59.247,6.4),('n1433',55.506,-47.222,6.5),('n1512',60.976,-43.349,7.5),('n1792',76.310,-37.981,5.2),('n1808',76.926,-37.513,6.3),('n2997',146.411,-31.191,8.6),
 ('n4030',180.099,-1.100,4.2),('n4254',184.707,14.417,5.6),('n4303',185.479,4.474,6.5),('n4321',185.729,15.822,7.4),('n4501',187.997,14.420,6.9),('n4535',188.585,8.198,7.0),('n4548',188.860,14.496,5.6),('n4569',189.207,13.163,9.3),('n4579',189.431,11.818,5.9),('n4594',189.998,-11.623,8.7),('n4651',190.928,16.393,4.0),
 ('n7424',344.327,-41.071,8.8),('n7552',349.045,-42.585,3.6),('n7582',349.598,-42.370,5.0),('n7793',359.458,-32.591,9.0),('n628',24.174,15.784,10.0),('n772',29.831,19.007,7.0),('n864',33.865,6.002,4.6),('n895',35.4,-5.521,3.7),('n908',35.769,-21.234,6.0),('n986',38.392,-39.045,4.0),('n1084',41.499,-7.578,3.2),('n1087',41.605,-0.499,3.7),('n1309',50.527,-15.400,2.4),
 ('n134',7.5917,-33.244,8.2),('n157',8.695,-8.396,4.2),('n613',23.575,-29.418,5.5),('n3351',160.990,11.704,7.2),('n3368',161.691,11.820,7.4),('n3627',170.0626,12.9915,9.0),('n3810',175.245,11.471,4.2),('n4565',189.0866,25.9877,14.),('n5921',230.485,5.071,4.9),('n7479',346.236,12.323,4.1),('n5236',204.254,-29.866,12.5),('n1365',53.4015,-36.1404,11.),('n2442',114.099,-69.531,5.6),('n6902',306.117,-43.654,5.4),('n6907',306.278,-24.809,3.2),('n1055',40.438,0.443,7.),('n3521',166.452,-0.036,10.5),('n7723',354.737,-12.961,3.4),('n3223',155.396,-34.267,4.1),('n1532',63.018,-32.874,9.5),('n4666',191.286,-0.462,4.5),('n5084',200.070,-21.827,7.),('n4699',192.259,-8.665,3.9),('n1407',55.049,-18.580,4.6),('n1316',50.674,-37.208,10.5),('n5746',221.2333,1.9547,7.4)]
n=512;A=np.zeros((len(L),3,n,n),np.float32)
def one(a):
    i,b=a
    for t in range(4):
        try:q=S.get('https://alasky.cds.unistra.fr/hips-image-services/hips2fits',params=dict(hips=f'CDS/P/DESI-Legacy-Surveys/DR10/{"grz"[b]}',width=n,height=n,fov=L[i][3]*1.75/60,ra=L[i][1],dec=L[i][2],projection='TAN',format='fits'),timeout=90);q.raise_for_status();A[i,b]=np.nan_to_num(fits.getdata(io.BytesIO(q.content)));return
        except Exception as e:err=e;time.sleep(2*(t+1))
    print(L[i][0],b,str(err)[:60],flush=True)
if __name__=='__main__':
    t=time.time()
    with ThreadPoolExecutor(4) as P:list(P.map(one,[(i,b) for i in range(len(L)) for b in range(3)]))
    np.savez(KEEP+'more_raw.npz',A=A.astype(np.float32),name=[q[0] for q in L],d25=[q[3] for q in L]);print('done',round(time.time()-t))
