"""where the camera is behind the Moon. everything in km from the Earth's middle, ICRS axes, true positions"""
import sys;sys.path[:0]=['/home/user/lantern-engine/one_drop','/home/user/lantern-engine/one_drop/scenes/earth']
from kit import *
MP=(AUPOS['moon']-AUPOS['earth'])*KM_AU;SP=(AUPOS['sun']-AUPOS['earth'])*KM_AU
def moonfixed():
    """Moon-fixed axes (rows x,y,z in ICRS): x to the Earth (mean), z north. from the IAU formulas for that day"""
    from astropy.time import Time
    d=Time('2026-07-07T11:15:00').tdb.jd-2451545.;T=d/36525;r=np.radians
    E=[125.045-.0529921*d,250.089-.1059842*d,260.008+13.0120009*d,176.625+13.3407154*d,357.529+.9856003*d,311.589+26.4057084*d,134.963+13.0649930*d,276.617+.3287146*d,34.226+1.7484877*d,15.134-.1589763*d,119.743+.0036096*d,239.961+.1643573*d,25.053+12.9590088*d];s=[np.sin(r(e)) for e in E];c=[np.cos(r(e)) for e in E]
    a=269.9949+.0031*T-3.8787*s[0]-.1204*s[1]+.0700*s[2]-.0172*s[3]+.0072*s[5]-.0052*s[9]+.0043*s[12]
    b=66.5392+.0130*T+1.5419*c[0]+.0239*c[1]-.0278*c[2]+.0068*c[3]-.0029*c[5]+.0009*c[6]+.0008*c[9]-.0009*c[12]
    W=38.3213+13.17635815*d-1.4e-12*d*d+3.5610*s[0]+.1208*s[1]-.0642*s[2]+.0158*s[3]+.0252*s[4]-.0066*s[5]-.0047*s[6]-.0046*s[7]+.0028*s[8]+.0052*s[9]+.0040*s[10]+.0019*s[11]-.0044*s[12]
    a,b,W=r(a),r(b),r(W);p=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]);n=np.array([-np.sin(a),np.cos(a),0]);m=np.cross(p,n);x=n*np.cos(W)+m*np.sin(W);return np.stack([x,np.cross(p,x),p])
MF=moonfixed()
def view(back,off,turn,fov,lift=(0,0),roll=0.,w=1920,h=804):
    """back: km behind the Moon's middle along the line from the Earth; off: km sideways; turn: which way (0 = away from the Sun side by 90 = celestial-north side of the line, in the plane square to the Sun…)
       lift: where the Earth sits in the frame (fractions of the width from the middle, + right, + up)"""
    d=unit(MP);s=unit(SP);r=unit(s-(s@d)*d);n=unit(np.cross(r,d));n=n if n[2]>0 else -n;t=math.radians(turn);C=MP+d*back+off*(n*math.cos(t)+r*math.sin(t))
    z=unit(-C);up=n*math.cos(math.radians(roll))+r*math.sin(math.radians(roll));f=w/2/math.tan(math.radians(fov)/2);x=unit(np.cross(z,up));u=np.cross(x,z);to=z-(lift[0]*w/f)*x-(lift[1]*w/f)*u;return Cam(C,C+to*1e5,up,fov,w,h)
def off_for(back,gap):
    """how far to the side so that `gap` degrees of black lie between the Earth's edge and the Moon's"""
    lo,hi=1700.,60000.
    for _ in range(60):
        m=(lo+hi)/2;g=math.degrees(math.atan2(m,back)-math.asin(1737.4/math.hypot(back,m)))-.95
        if g<gap:lo=m
        else:hi=m
    return lo
def numbers(c):
    dm=np.linalg.norm(c.eye-MP);de=np.linalg.norm(c.eye);sep=math.degrees(math.acos(unit(-c.eye)@unit(MP-c.eye)));am=2*math.degrees(math.asin(1737.4/dm));ae=2*math.degrees(math.asin(6371/de));return dict(moon_km=round(dm),earth_km=round(de),earth_deg=round(ae,3),moon_deg=round(am,2),apart_deg=round(sep,2),gap_deg=round(sep-am/2-ae/2,2),earth_px=round(2*c.f*math.tan(math.radians(ae/2))),km_px_moon=round((dm-1737)/c.f,3),sun_moon_view=round(math.degrees(math.acos(unit(SP)@unit(c.eye-MP))),1))
if __name__=='__main__':
    s=MF@unit(SP-MP);e=MF@unit(-MP);print('sun over Moon lat,lon',np.degrees(np.arcsin(s[2])),np.degrees(np.arctan2(s[1],s[0])),'Earth over',np.degrees(np.arcsin(e[2])),np.degrees(np.arctan2(e[1],e[0])));print(numbers(view(5000,2600,0,20)))
