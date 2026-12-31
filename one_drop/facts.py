"""The one real moment the whole film happens in, worked out from the sky itself. Writes facts.json. All directions are unit vectors in ICRS (x to RA 0h, y to RA 6h, z to the north pole)."""
import json,os,warnings,numpy as np;warnings.filterwarnings('ignore')
from astropy.utils import iers;iers.conf.auto_download=False;iers.conf.iers_degraded_accuracy='warn'
from astropy.time import Time;from astropy.coordinates import EarthLocation,SkyCoord,AltAz,get_body,get_body_barycentric,ITRS,GCRS,CartesianRepresentation;import astropy.units as u
WHEN='2026-07-07T11:15:00';LAT,LON,HGT=35.685,-83.3985,705.      # on the slope just above Porters Creek. the ridge toward the sun stands 5.2 degrees high there, the sun 8.4: it is lit. (600 m south, at 35.680 -83.395, a ridge hides it)
t=Time(WHEN);P=EarthLocation(lat=LAT*u.deg,lon=LON*u.deg,height=HGT*u.m);A=AltAz(obstime=t,location=P)
v=lambda c:(lambda q:(q/np.linalg.norm(q)).round(9).tolist())(np.array(c.cartesian.xyz.value,float))
d=lambda alt,az:v(SkyCoord(alt=alt*u.deg,az=az*u.deg,frame=A).transform_to('icrs'))
def seen(b):
    q=get_body(b,t,P);a=q.transform_to(A);return dict(dir=v(q),km=float(q.distance.to(u.km).value),alt=round(float(a.alt.deg),2),az=round(float(a.az.deg),2))
F=dict(when_utc=WHEN,local='7:15 in the morning, Eastern Daylight Time',lat=LAT,lon=LON,height_m=HGT,up=d(90,0),north=d(0,0),east=d(0,90))
F['bodies']={b:seen(b) for b in('sun','moon','mercury','venus','mars','jupiter','saturn','uranus','neptune')}
F['au']={b:np.array(get_body_barycentric(b,t).xyz.to(u.AU).value).round(8).tolist() for b in('sun','earth','moon','mercury','venus','mars','jupiter','saturn','uranus','neptune')}      # barycentric positions, AU
F['m31']=v(SkyCoord(10.6847*u.deg,41.269*u.deg));F['galactic_centre']=v(SkyCoord(l=0*u.deg,b=0*u.deg,frame='galactic').icrs);F['galactic_north']=v(SkyCoord(l=0*u.deg,b=90*u.deg,frame='galactic').icrs)
# the turn from Earth-fixed axes (lon 0 = x, lon 90 E = y, north = z) to ICRS at this moment: icrs = M @ fixed
E=[SkyCoord(ITRS(CartesianRepresentation(*(np.eye(3)[i]*1e9*u.km)),obstime=t)).transform_to(GCRS(obstime=t)).cartesian.xyz.value for i in range(3)];M=np.array(E).T;M/=np.linalg.norm(M,axis=0);F['earth_to_icrs']=M.round(9).tolist()
json.dump(F,open(os.path.dirname(os.path.abspath(__file__))+'/facts.json','w'),indent=1)
if __name__=='__main__':
    D=lambda a,b:round(float(np.degrees(np.arccos(np.clip(np.dot(a,b),-1,1)))),1);print('up to Andromeda',D(F['up'],F['m31']));[print(k,b) for k,b in F['bodies'].items()];la,lo=np.radians([LAT,LON]);print('check up:',D(M@[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],F['up']))
