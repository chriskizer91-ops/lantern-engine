"""real sky photographs from CDS (hips2fits). hips(name, ra, dec, fov°, w, h, survey, rot, fits=True)"""
import os,io,sys,hashlib,numpy as np,requests,time,cv2
D='/home/user/lantern-engine/one_drop/data/galaxies/hips';os.makedirs(D,exist_ok=True);S=requests.Session();S.headers['User-Agent']='film-stills-script'
def hips(survey,ra,dec,fov,w,h,rot=0,fits=True,extra=None,proj='TAN',quiet=False):
    p=dict(hips=survey,ra=ra,dec=dec,fov=fov,width=w,height=h,projection=proj,coordsys='icrs',rotation_angle=rot,format='fits' if fits else 'jpg');p.update(extra or {})
    f=f"{D}/{hashlib.md5(repr(sorted(p.items())).encode()).hexdigest()[:16]}.{'fits' if fits else 'jpg'}"
    if not os.path.exists(f):
        for k in range(4):
            try:
                r=S.get('https://alasky.cds.unistra.fr/hips-image-services/hips2fits',params=p,timeout=400)
                if r.status_code==200 and len(r.content)>2000:break
                if not quiet:print(survey,r.status_code,r.text[:200])
                if r.status_code in(400,404):return None
            except Exception as e:print(e)
            time.sleep(3)
        else:return None
        open(f,'wb').write(r.content)
    if fits:
        from astropy.io import fits as F
        with F.open(f) as q:return np.asarray(q[0].data,np.float32)
    return cv2.imread(f)[...,::-1]
