"""the real morning: GOES-19 visible picture of 7 July 2026, 11:10 UTC (five minutes before our moment), laid on our ground. → data/land/goes.npy 100 m cells, x -60..60 km, y -20..80 km, seen as if the cloud tops stood at 1200 m"""
import netCDF4;from ground import *
def lay(top=1200.,x0=-60000,y0=-20000,d=100,nx=1200,ny=1000):
    q=netCDF4.Dataset(ROOT+'/data/earth/g19_188_1110_C02.nc');v=q['Rad'];p=q['goes_imager_projection'];H=float(p.perspective_point_height+p.semi_major_axis);rq,rp=float(p.semi_major_axis),float(p.semi_minor_axis);l0=np.radians(float(p.longitude_of_projection_origin))
    X,Y=np.meshgrid(x0+np.arange(nx)*d,y0+np.arange(ny)*d);la,lo=map(np.radians,to_ll(X,Y));P=ecef(la,lo,top)        # where a cloud top at this height above each place appears
    a=l0;sx=H-(P[...,0]*np.cos(a)+P[...,1]*np.sin(a));sy=-(-P[...,0]*np.sin(a)+P[...,1]*np.cos(a));sz=P[...,2];ax=np.arcsin(-sy/np.sqrt(sx**2+sy**2+sz**2));ay=np.arctan(sz/sx)
    gx=np.asarray(q['x'][:],float);gy=np.asarray(q['y'][:],float);u=(ax-gx[0])/(gx[1]-gx[0]);w=(ay-gy[0])/(gy[1]-gy[0]);r0,r1,c0,c1=int(w.min())-3,int(w.max())+4,int(u.min())-3,int(u.max())+4
    return cv2.remap(np.asarray(v[r0:r1,c0:c1].filled(0)).astype(np.float32),(u-c0).astype(np.float32),(w-r0).astype(np.float32),cv2.INTER_CUBIC)
if __name__=='__main__':
    np.save(D+'goes.npy',lay())
