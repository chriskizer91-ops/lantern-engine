"""the real summer colour: Sentinel-2 pictures of clear summer days (AWS open data) → data/land/s_KV.npy (3 June 2023, 10 m), s_LV.npy (30 August 2019, 20 m)"""
import requests,rasterio,numpy as np;from get import E,D
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/'
for t,p,k in(('KV','KV/2023/6/S2A_17SKV_20230603_0_L2A',1),('LV','LV/2019/8/S2A_17SLV_20190830_1_L2A',2)):
    j=requests.get(f'{B}{p}/{p.split("/")[-1]}.json',timeout=60).json()['properties'];print(t,j['datetime'],{a:b for a,b in j.items() if 'offset' in a or 'sun' in a or 'baseline' in a})
    o=np.lib.format.open_memmap(f'{D}/s_{t}.npy','w+',np.uint16,(4,10980//k,10980//k))
    for i,b in enumerate(('B04','B03','B02','B08')):
        with rasterio.Env(**E),rasterio.open(f'/vsicurl/{B}{p}/{b}.tif') as r:
            if i==0:print(r.crs,r.transform,r.scales,r.offsets,r.overviews(1))
            o[i]=r.read(1,out_shape=(10980//k,)*2);print(b,np.percentile(o[i][::7,::7],[1,50,99]),flush=True)
    o.flush()

# a cloud or its shadow is never in the same place on three days: take the middle one of three
P=['KV/2023/6/S2A_17SKV_20230603_0_L2A','KV/2024/6/S2A_17SKV_20240607_0_L2A','KV/2018/6/S2B_17SKV_20180604_1_L2A']
o=np.load(f'{D}/s_KV.npy',mmap_mode='r+')
for i,b in enumerate(('B04','B03','B02','B08')):
    a=[np.array(o[i])]
    for p in P[1:]:
        with rasterio.Env(**E),rasterio.open(f'/vsicurl/{B}{p}/{b}.tif') as r:a.append(r.read(1))
        m=(a[-1]>0)&(a[0]>0);m[::3]=False;print(p,b,np.median(a[0][m]),np.median(a[-1][m]),flush=True);k=np.median(a[0][m])/np.median(a[-1][m]);a[-1]=np.where(a[-1]>0,np.clip(a[-1]*k,1,65535),a[0]).astype(np.uint16)
    for r0 in range(0,10980,1000):o[i,r0:r0+1000]=np.median(np.stack([q[r0:r0+1000] for q in a]),axis=0)
o.flush()
