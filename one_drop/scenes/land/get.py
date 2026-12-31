"""fetch the land round the Smokies: heights (USGS 3DEP, one third arc second) and colour (ESA WorldCover Sentinel-2 2021),
   whole one-degree squares at a chosen coarseness → data/land/<kind>_<square>_<k>.npy      python3 get.py"""
import os,sys,numpy as np,rasterio
D=os.path.dirname(os.path.abspath(__file__))+'/../../data/land';os.makedirs(D,exist_ok=True)
E=dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_USERAGENT='film-stills-script',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='2',VSI_CACHE='TRUE',GDAL_HTTP_MULTIRANGE='YES',CPL_VSIL_CURL_CHUNK_SIZE='1048576')
def height(n,w,k):
    """square whose north edge is n and west edge -w. k = coarseness (1 = 10 m)"""
    p=f'{D}/h_n{n}w{w:03d}_{k}.npy'
    if not os.path.exists(p):
        u=f'/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n{n}w{w:03d}/USGS_13_n{n}w{w:03d}.tif'
        if (n,w)==(36,84):u=D+'/../smokies/height_n36w084.tif'
        with rasterio.Env(**E),rasterio.open(u) as r:a=r.read(1,out_shape=(10812//k,10812//k));a[a<-1000]=0;np.save(p,a.astype(np.float32));print(p,a.shape,a.min(),a.max(),flush=True)
    return p
def colour(s,w,k):
    """square whose south edge is s"""
    p=f'{D}/c_N{s}W{w:03d}_{k}.npy'
    if not os.path.exists(p):
        u=f'/vsicurl/https://esa-worldcover-s2.s3.amazonaws.com/rgbnir/2021/N{s}/ESA_WorldCover_10m_2021_v200_N{s}W{w:03d}_S2RGBNIR.tif'
        if (s,w)==(35,84):u=D+'/../smokies/photo_N35W084.tif'
        with rasterio.Env(**E),rasterio.open(u) as r:a=r.read(out_shape=(4,12000//k,12000//k));np.save(p,a);print(p,a.shape,np.percentile(a,50,axis=(1,2)),flush=True)
    return p
def trees():
    """tree heights, 1 m, the square that holds the Smokies (Meta and World Resources Institute): 0.9 GB"""
    p=D+'/chm.tif'
    if not os.path.exists(p):
        import requests
        with requests.get('https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/032003003.tif',stream=True,headers={'User-Agent':'film-stills-script'},timeout=300) as r,open(p+'.part','wb') as f:
            r.raise_for_status();[f.write(b) for b in r.iter_content(1<<22)]
        os.replace(p+'.part',p)
if __name__=='__main__':
    trees()
    height(36,84,1)
    for n,w in((36,83),(35,84),(35,83)):height(n,w,4)
    for n in(34,35,36,37):
        for w in(82,83,84,85,86):height(n,w,8)
    for n in(34,35,36,37):
        for w in(82,83,84,85):colour(n-1,w,8)
