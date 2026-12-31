"""the electron microscope pictures themselves, only the small cubes we need"""
import os;os.environ.setdefault('TENSORSTORE_CA_BUNDLE','/root/.ccr/ca-bundle.crt')
import tensorstore as ts,numpy as np
def vol(path='em/em-clahe-jpeg',scale=2,b='flyem-male-cns'):
    return ts.open(dict(driver='neuroglancer_precomputed',kvstore=dict(driver='http',base_url=f'https://storage.googleapis.com/{b}/',headers=['User-Agent: film-stills-script'],path=path),scale_index=scale,context=dict(cache_pool=dict(total_bytes_limit=200_000_000),http_request_concurrency=dict(limit=24)))).result()
if __name__=='__main__':
    v=vol();print(v.domain,v.schema.dimension_units,v.chunk_layout.read_chunk.shape)
    import time;t=time.time();p=(np.array([205.0,221.7,286.3])/.032).astype(int);a=v[p[0]-200:p[0]+200,p[1]-200:p[1]+200,p[2]:p[2]+1,0].read().result();print(a.shape,a.mean(),a.std(),time.time()-t);import cv2;cv2.imwrite('/home/user/lantern-engine/one_drop/data/brain/try/em.png',cv2.resize(a[:,:,0].T,None,fx=2,fy=2))
