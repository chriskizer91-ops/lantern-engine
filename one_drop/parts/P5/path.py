"""how the camera of part P5 moves, Saturn → the nearby stars → our whole Galaxy.   at(T) → everything the painters need.
   places are ICRS vectors from the Sun in AU. K = scale distance (log)"""
import sys,os,math;HOME='/home/user/lantern-engine/one_drop';sys.path[:0]=[HOME,HOME+'/scenes/planets',HOME+'/scenes/galaxies']
from kit import *
import make07 as M7,make08 as M8,milkyway as MW
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Q
AUM=KM_AU*1e3;RS_AU=60268./KM_AU;PC=1/AU_PC                    # AU in metres, Saturn radius in AU, parsec in AU
SOL=AUPOS['sun'];SAT=AUPOS['saturn']-SOL;M31=V['m31']
C7=M7.camera(**M7.SHOT);C8=M8.camera(**M8.SHOT);C9g=MW.view();C9=MW.icrs(C9g)      # the three stills
T7,T8,T9=126.1,144.1,162.1;PO=M7.POLE
E9=C9.eye*1000*PC;KP=1000*PC;GC=-MW.GAL.T@MW.SUN*KP                              # the camera of still 09 and the centre of the Galaxy, AU
sm=lambda a,b,x:(lambda t:t*t*t*(t*(6*t-15)+10))(np.clip((x-a)/(b-a),0.,1.))
unit=lambda a:np.asarray(a,float)/np.linalg.norm(a)
def slerp(a,b,k):
    w=math.acos(np.clip(a@b,-1,1));return a if w<1e-9 else unit((math.sin((1-k)*w)*a+math.sin(k*w)*b)/math.sin(w))
def turnto(R,s):
    """the frame R (rows) turned the shortest way so that its last row is s"""
    z=R[2];ax=np.cross(z,s);sn=np.linalg.norm(ax)
    return R if sn<1e-12 else Q.from_rotvec(ax/sn*math.atan2(sn,z@s)).apply(R)
# ---------------------------------------------------------------- the pace: share of the distance gained per second
G1=[(125.,.08),(126.6,.08),(128.2,.33),(129.6,.72),(130.8,1.35),(131.8,2.35),(132.7,3.1),(133.6,1.95),(134.4,1.6),(135.2,1.75),(136.3,2.75),(137.1,2.75),(138.,2.05),(139.4,1.25),(141.2,.72),(142.8,.28),(143.7,.12),(144.1,.10)]
G2=[(144.1,.10),(145.,.14),(146.5,.36),(148.5,.50),(150.5,.50),(153.,.44),(155.5,.36),(158.,.23),(160.,.105),(161.1,.052),(161.6,.04),(163.,.04)]
def pace(K,a,b,total,free):
    """x(T) with these paces; the middle ones are scaled so that the way from a to b is `total`"""
    t=np.arange(K[0][0],K[-1][0]+1e-9,1/480.);T=np.array([k[0] for k in K]);g=np.array([k[1] for k in K]);w=np.array([float(free(k[0])) for k in K]);lo,hi=-3.,3.
    for _ in range(60):
        m=(lo+hi)/2;y=PchipInterpolator(T,g*np.exp(m*w))(t);x=np.concatenate([[0],np.cumsum((y[1:]+y[:-1])/2)])/480.;q=np.interp(b,t,x)-np.interp(a,t,x)
        if q<total:lo=m
        else:hi=m
    return t,x-np.interp(a,t,x),y,math.exp(m)
L7=4.6*RS_AU;L8=300*PC
t1,x1,y1,k1=pace(G1,T7,T8,math.log(L8/L7),lambda T:1. if 127<T<143.5 else 0.)
t2,x2,y2,k2=pace(G2,T8,T9,math.log(67./.3),lambda T:1. if 144.3<T<160.5 else 0.)
def far(T):
    """the distance that sets the pace: from Saturn's middle at first, from the Sun later, AU"""
    return L7*math.exp(np.interp(T,t1,x1)) if T<T8 else L8*math.exp(np.interp(T,t2,x2))
def rate(T):return float(np.interp(T,t1,y1) if T<T8 else np.interp(T,t2,y2))
# ---------------------------------------------------------------- directions
S7=M7.SUN;S8=-M31;F7=turnto(C7.R,S7);R8=C8.R;F8=turnto(R8,S8);_g=turnto(F7,S8);ROLL=math.atan2(F8[0]@_g[1],F8[0]@_g[0])
# leaving Saturn: straight back at first, then down towards the plane of the rings, until they are nearly a line
_a=unit(-S7-(-S7@PO)*PO);_b=np.cross(PO,_a);LINE=lambda lat,az:math.cos(math.radians(lat))*(math.cos(math.radians(az))*_a+math.sin(math.radians(az))*_b)+math.sin(math.radians(lat))*PO
LATAZ=lambda u:(math.degrees(math.asin(u@PO)),math.degrees(math.atan2(u@_b,u@_a)))
def glide(a,b,T,e=.28):
    """0…1 between a and b: speeds up during the first share e of the time, then goes evenly, then slows down"""
    x=min(max((T-a)/(b-a),0.),1.);S=lambda t:2.5*t**4-3*t**5+t**6;q=1-e      # S = integral of the soft step
    return (e*S(min(x/e,1.))+max(min(x,q)-e,0.)+(max(x-q,0.)-e*S(max(x-q,0.)/e)))/q
def leave(T,d):
    """the direction from Saturn: straight back along the line of sight at first, then sinking towards the plane of the rings until they are nearly a line. the Sun stays clear of globe and rings"""
    z=C7.R[2];e=C7.eye*RS_AU;b=e@z;s=b+math.sqrt(max(b*b-e@e+d*d,0.));la,az=LATAZ(unit(e-z*s));k=float(sm(126.9,130.9,T));j=float(sm(127.6,133.,T));return LINE(la+(3.-la)*k,az+(4.5-az)*j+5.5*float(sm(127.1,129.1,T)*(1-sm(129.4,132.2,T))))      # the last part: a small bow, so that the tip of the rings passes beside the Sun and not over it
def where(T):
    d=far(T)
    if T<T8:
        u=slerp(leave(T,d),M31,glide(132.,141.8,T));h=float(sm(135.5,139.5,T));return SAT*(1-h)+u*d
    P=M31*d
    if T>154.:
        z=C9.R[2];c=E9-GC;l=np.linalg.norm(c)*math.exp(.04*(T-T9)) if T>161.5 else None
        # on the line of sight of still 09, at the place level with P
        if l is None:s=(d-67*KP)*(M31@-z)
        else:b=c@z;s=b+math.sqrt(b*b-c@c+l*l)
        s0=(d-67*KP)*(M31@-z);k=float(sm(161.1,161.6,T)) if l is not None or T>161.1 else 0.
        s=s0*(1-k)+s*k if l is not None else s0
        w=float(sm(154.,161.3,T));P=P*(1-w)+(E9-z*s)*w
    return P
FOV=lambda T:64+6*float(sm(130.5,141.,T)) if T<T8 else 70-36*float(sm(148.5,161.3,T))
SUNAT=lambda T:np.array([30,165.])*(1-float(sm(127.2,137.5,T)))+np.array([0,75.])*float(sm(127.2,137.5,T))
def camera(T,w=960,h=402):
    E=where(T);fov=FOV(T);f=960/math.tan(math.radians(fov)/2)
    if T<=T8:
        s=unit(-E);F=turnto(F7,s);a=ROLL*glide(131.5,142.,T);c_,s_=math.cos(a),math.sin(a);F=np.stack([F[0]*c_+F[1]*s_,F[1]*c_-F[0]*s_,F[2]])
        # put the Sun where it belongs in the picture
        p=SUNAT(T);v=unit(np.array([p[0]/f,p[1]/f,1.]));B=turnto(np.eye(3),v);R=B.T@F          # B turns ahead onto v; rows of R in world axes
    else:
        k=float(sm(146.,161.1,T));R=R8@Q.from_rotvec(Q.from_matrix(R8.T@C9.R).as_rotvec()*k).as_matrix()
    c=Cam.__new__(Cam);c.eye=E;c.R=R;c.w,c.h,c.fov=w,h,fov;c.f=w/2/math.tan(math.radians(fov)/2);return c
if __name__=='__main__':
    print('scale of the middle paces',k1,k2,'roll',math.degrees(ROLL))
    c=camera(T7);print('07 place',np.linalg.norm(c.eye-SAT-C7.eye*RS_AU)/RS_AU,'turn',np.abs(c.R-C7.R).max());c=camera(T8);print('08 place',np.linalg.norm(c.eye/PC-C8.eye),'turn',np.abs(c.R-C8.R).max());c=camera(T9);print('09 place kpc',np.linalg.norm(c.eye-E9)/KP,'turn',np.abs(c.R-C9.R).max())
    p=None
    for T in np.arange(125.5,162.7,.5):
        c=camera(T);r=np.linalg.norm(c.eye);d=np.linalg.norm(c.eye-SAT);x,y,z=c.see(np.stack([np.zeros(3),SAT,GC]))
        sw=0 if p is None else math.degrees(math.acos(np.clip((np.trace(p.T@c.R)-1)/2,-1,1)))*2;p=c.R
        print(f'{T:6.1f} rate {rate(T):5.2f}  from Saturn {d/RS_AU:9.3g} RS  Sun {r:9.3g} AU {r/PC:9.3g} pc  Sun at {x[0]:6.1f} {y[0]:6.1f}  Saturn {x[1]:6.0f} {y[1]:6.0f} centre {x[2]:7.0f} {y[2]:7.0f} fov {c.fov:4.1f} turning {sw:5.2f} deg/s  clear of the Sun by {math.degrees(math.acos(np.clip(unit(-c.eye)@unit(SAT-c.eye),-1,1)))-math.degrees(math.asin(min(1,RS_AU/d))):5.1f} deg  ring lat {math.degrees(math.asin(np.clip(unit(c.eye-SAT)@PO,-1,1))):5.1f}')
