"""checks true scale: where the camera is, how far things are, where they fall in the picture"""
from render import *
K=cam(**CAM);la,lo=to_ll(K.eye[0],K.eye[1]);print(f'camera {float(la):.4f} N {-float(lo):.4f} W, {K.eye[2]+drop(*K.eye[:2]):.0f} m above sea level; f {K.f:.0f} px; field {K.fov} x {2*math.degrees(math.atan(402/K.f)):.1f} deg')
import rasterio;r=rasterio.open(ROOT+'/data/smokies/height_n36w084.tif')
for n,a,b,h in(('the flower (facts.json)',F['lat'],F['lon'],None),('zero point of the maps (the old flower spot)',LAT,LON,None),('Mount Le Conte',35.6540,-83.4371,None),('Charlies Bunion',35.6373,-83.3767,None),('Clingmans Dome',35.5629,-83.4985,None),('Mount Guyot',35.7050,-83.2573,None),('Greenbrier',35.708,-83.380,None)):
    x,y=map(float,to_xy(a,b));z=float(next(r.sample([(b,a)]))[0]);p=np.array([[x,y,z-drop(x,y)]]);u,v,d=K.see(p);D_=np.linalg.norm(p[0]-K.eye);print(f'{n}: ground {z:.0f} m, {D_/1000:.2f} km away, pixel {u[0]:.0f},{v[0]:.0f}; 1 px = {D_/K.f:.1f} m, frame {1920*d[0]/K.f/1000:.1f} km wide there')
print('a 10 m crown at 12 km:',10/12000*K.f,'px; relief 700→2010 m at Le Conte distance',1310/19000*K.f,'px')
R0=6371e3;print('dip of horizon',math.degrees(math.acos(R/(R+6000))),'deg; horizon',math.sqrt(2*R*6000)/1000,'km')
L=cam(ex=1.38,ey=-9.96,ez=3.94,pitch=13.5,az=152.,fov=50.);x,y=FLOWER;u,v,d=L.see(np.array([[x,y,704-drop(x,y)]]));print(f'04_land_low: camera {L.eye[2]+drop(*L.eye[:2]):.0f} m up, the flower {np.linalg.norm(np.array([x,y,704-drop(x,y)])-L.eye)/1000:.2f} km away, pixel {u[0]:.0f},{v[0]:.0f}')
s=K.R@SUN;print('Sun is',math.degrees(math.atan2(-s[0],s[2])),'deg left of straight ahead,',SAL,'up')
