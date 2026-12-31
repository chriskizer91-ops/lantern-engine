"""step 1: the weather satellites' measurements → plain 2 km pictures (float16) in data/earthscene. python3 goes.py"""
import netCDF4,numpy as np,cv2,sys
S='/home/user/lantern-engine/one_drop/data/earth/';D='/home/user/lantern-engine/one_drop/data/earthscene/'
def vis(b,f):
    d=netCDF4.Dataset(S+f'g19_188_1110_{b}.nc');v=d['Rad'];v.set_auto_maskandscale(False);q=d['DQF'];q.set_auto_maskandscale(False);k=float(d['kappa0'][:]);s,o=float(v.scale_factor),float(v.add_offset);fill=int(v._FillValue);n=v.shape[0];O=np.zeros((n//f,n//f),np.float32);B=f*226
    for y in range(0,n,B):
        a=v[y:y+B].view(np.uint16) if getattr(v,'_Unsigned','')=='true' else v[y:y+B];bad=(a==np.array(fill).astype(np.int16).view(np.uint16)) if a.dtype==np.uint16 else a==fill;x=(a.astype(np.float32)*s+o)*k;x[bad]=0;x[q[y:y+B]>2]=0;h=x.shape[0]//f;O[y//f:y//f+h]=x.reshape(h,f,n//f,f).mean((1,3))
    print(b,'scale',s*k,'range',O.min(),O.max(),'subpoint',d['goes_imager_projection'].longitude_of_projection_origin);return O
R=vis('C02',4);B=vis('C01',2);N=vis('C03',2);np.save(D+'g19_vis.npy',np.stack([R,B,N]).astype(np.float16));del R,B,N
for g in('g19','g18'):
    d=netCDF4.Dataset(S+g+'_188_1110_MC.nc');p=d['goes_imager_projection'];print(g,p.longitude_of_projection_origin,p.perspective_point_height,p.sweep_angle_axis);np.save(D+g+'_ir.npy',np.stack([np.ma.filled(d['CMI_'+c][:].astype(np.float32),0) for c in('C13','C07','C15','C10')]).astype(np.float16))
