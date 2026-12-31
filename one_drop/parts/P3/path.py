"""where the camera is at every moment of P3 (57.6 to 86.6 s). angles in degrees, metres.
   The camera is described from the flower: L = distance to it, psi = true azimuth of 'up the picture' (04: 152.5, 05: 0 = north), th = how far the lens looks down (90 = straight),
   px,py = where the flower sits in the picture (tangents), fov. At 04 and 05 (one second) exactly the stills', moved straight back.
   land_cam(T): camera in the metres of scenes/land.   earth_cam(T): height km, tilt, turn, fov for scenes/earth."""
import sys,math,numpy as np;sys.path[:0]=['/home/user/lantern-engine/one_drop','/home/user/lantern-engine/one_drop/scenes/land']
from scipy.interpolate import PchipInterpolator as PC;import film;from kit import Cam
import ground as G
T4,T5=58.1,86.1;_t=np.arange(56.,88.0001,.005)
def curve(pts):p=np.array(pts,float);return PC(p[:,0],p[:,1])(_t)
def smooth(a,s):
    """rounds the corners of a curve (s seconds)"""
    k=np.exp(-.5*(np.arange(-3*s,3*s+.001,.005)/s)**2);k/=k.sum();n=len(k)//2;return np.convolve(np.pad(a,n,'edge'),k,'valid')
def integ(r,T0,v0):c=np.concatenate([[0],np.cumsum((r[1:]+r[:-1])/2*.005)]);return c-np.interp(T0,_t,c)+v0
# ---- 04, as approved
def _r(psi,th):
    a,p=math.radians(psi),math.radians(th);h=np.array([math.sin(a),math.cos(a)]);q=np.array([math.cos(a),-math.sin(a)]);h=np.array([h@G.AX,h@G.AY,0.]);x=np.array([q@G.AX,q@G.AY,0.]);z=h*math.cos(p)+np.array([0,0,-math.sin(p)]);return np.stack([x,np.cross(x,z),z])
F=np.array([*G.FLOWER,704.6-G.drop(*G.FLOWER)]);E4=np.array([2300.,-16600.,6000.-G.drop(2300.,-16600.)]);R4=_r(152.5,12.9);_c=R4@(F-E4);PX,PY=_c[0]/_c[2],_c[1]/_c[2];L4=np.linalg.norm(F-E4)
# ---- the curves
RL=smooth(curve([(56,.10),(59.6,.10),(63,.090),(66.5,.100),(70,.16),(73,.20),(88,.20)]),.4);LL=integ(RL,T4,math.log(L4))
TH=smooth(curve([(56,12.9),(59.7,12.9),(61.5,17.5),(63.5,31),(65.5,49),(67.5,64.5),(69.5,74),(71.5,78.5),(73.5,79.5),(78,78),(80.5,81.6),(83,87.6),(84.95,90),(88,90)]),.45)
_w=smooth(curve([(56,0),(60.6,0),(63,3),(66,9),(69,13),(72.5,13),(75.5,8.),(78,3.6),(81,1.),(84,0),(88,0)]),.5);PSI=152.5*(1-integ(_w,56,0)/integ(_w,56,0)[-1])
FOV=smooth(curve([(56,50),(60,50),(64,53),(69,61),(74,72),(77,75),(88,75)]),.5)
KY=smooth(curve([(56,1),(60,1),(66,.75),(71,.55),(74,.5),(88,.5)]),.5);KX=smooth(curve([(56,1),(60,1),(70,0),(88,0)]),.5)
# Earth: share by which the height grows
_h5=22371.*.05/16000.;_near=lambda T:np.maximum(22371*np.exp(.05*(np.asarray(T)-T5))-6371,1.)
RH=smooth(curve([(56,.55),(73,.55),(75,.44),(77,.24),(78.4,.135),(80,.105),(82.5,.085),(85.1,.0712),(88,.0712)]),.35);LH=integ(RH,85.1,math.log(_near(85.1)));_k=np.clip((_t-84.4)/.9,0,1);_k=_k*_k*(3-2*_k);LH=LH*(1-_k)+np.log(_near(_t))*_k
at=lambda a,T:float(np.interp(T,_t,a))
def pose(T):return dict(L=math.exp(at(LL,T)),psi=at(PSI,T),th=at(TH,T),fov=at(FOV,T),px=PX*at(KX,T),py=PY*at(KY,T))
def land_cam(T,w=960,h=402):
    p=pose(T);R=_r(p['psi'],p['th']);d=np.array([p['px'],p['py'],1.]);d/=np.linalg.norm(d);e=F-p['L']*(d@R);return Cam(e,e+R[2],R[1] if p['th']>45 else (0,0,1),p['fov'],w,h)
def earth_cam(T):
    """height km; tilt = degrees the lens looks away from straight down, towards psi"""
    return dict(h=math.exp(at(LH,T)),tilt=90-at(TH,T),psi=at(PSI,T),fov=at(FOV,T))
if __name__=='__main__':
    print('flower in 04 at',960+PX*2058.8,402-PY*2058.8,'L',L4)
    for T in np.arange(57.6,86.7,1.):
        p=pose(T);e=earth_cam(T);c=land_cam(T);print(f"{T:5.1f} L {p['L']/1e3:7.1f} km rate {at(RL,T):.3f}  eye {c.eye[0]/1e3:6.1f} {c.eye[1]/1e3:6.1f} {c.eye[2]/1e3:6.1f}  psi {p['psi']:6.1f} ({(at(PSI,T+.05)-at(PSI,T-.05))*10:5.1f}/s) th {p['th']:5.1f} ({(at(TH,T+.05)-at(TH,T-.05))*10:4.1f}/s) fov {p['fov']:4.1f} | h {e['h']:8.0f} rate {(at(LH,T+.05)-at(LH,T-.05))*10:.3f} disc r {480/math.tan(math.radians(p['fov']/2))*math.tan(math.asin(6371/(6371+e['h']))) if e['h']>10 else 0:.0f}")
