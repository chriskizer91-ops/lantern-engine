"""P8: where the lens is at every moment. Film millimetres: x right, y away, z up, the drop at (0,0,0).
   h(T) = height of the frame at the thing that sets the scale (mm): the one number that must run smoothly from the brain (0.0899) to the whole moth (120) and home to the drop (8.2)"""
import sys,math,numpy as np;HERE='/home/user/lantern-engine/one_drop';sys.path[:0]=[p for p in(HERE,) if p not in sys.path]
import film;from film import ss
from scipy.interpolate import PchipInterpolator as P_
LOOKDN=math.radians(3.);T13,T14,T14b,T01=219.8,236.,246.,257.5
H13=.0899                                                                                                           # still 13 at the knot: 220 µm away, 214.6 x 89.9 µm
def _leg(knots,a,b,total):
    """rates (share per second) → log of the size, stretched so that the leg arrives exactly. ends stay as given"""
    t,r=np.array(knots,float).T;g=np.linspace(a,b,int((b-a)*240)+1);lo,hi=0.,8.;f=lambda k:np.concatenate([[0],np.cumsum((lambda q:.5*(q[1:]+q[:-1]))(P_(t,np.where((t<=t[0]+1e-9)|(t>=t[-1]-1e-9),r,r*k))(g)))/240.])
    for _ in range(60):m=(lo+hi)/2;lo,hi=(m,hi) if abs(f(m)[-1])<abs(total) else (lo,m)
    return g,f((lo+hi)/2),(lo+hi)/2
_L=[_leg(((219.8,.06),(221.5,.15),(223.6,.21),(226.,.21),(230.,.205),(231.5,.28),(232.8,.58),(233.8,.56),(235.,.21),(236.,.08)),219.8,236.,math.log(8./H13)),
    _leg(((236.,.08),(236.9,.11),(239.,.36),(242.,.40),(244.,.24),(245.3,.05),(246.,0.)),236.,246.,math.log(15.)),
    _leg(((246.,0.),(247.2,-.02),(249.3,-.22),(251.8,-.40),(254.,-.36),(256.,-.12),(257.5,0.)),246.,257.5,math.log(8.2/120.))]
def lh(T):
    if T<T13:return math.log(H13)+.06*(T-T13)
    if T<T14:g,f,_=_L[0];return math.log(H13)+float(np.interp(T,g,f))
    if T<T14b:g,f,_=_L[1];return math.log(8.)+float(np.interp(T,g,f))
    g,f,_=_L[2];return math.log(120.)+float(np.interp(T,g,f))
h=lambda T:math.exp(lh(T))
# the three stills in this world
V=lambda *a:np.array(a,float)
E=V(-6.9,-1.2,-.1);A14=E+V(1.6,0,1.05);A14b=V(2.1,-1.2,-10.1);A01=V(0,0,0)
EMB=V(-6.72,-2.60,-.28)                                                                                             # the skin of the eye in the middle of the ember
def direction(pan):p=math.radians(pan);return V(-math.sin(p)*math.cos(LOOKDN),math.cos(p)*math.cos(LOOKDN),-math.sin(LOOKDN))
def camh(leg,H):
    """leg 0 (out of the eye), 1 (back to the whole moth), 2 (home to the drop); H height of the frame in mm. → eye, to, look, h, d, ap (radius of the opening), foc (distance of the sharp plane), fov"""
    if leg==0:w=np.clip((H-.3)/(8-.3),0,1);to=EMB+(A14-EMB)*w;d=156*H/8.;ap=2.4*(H/8.);foc=d-1.05*w;pan=2.3
    elif leg==1:w=(H-8)/112.;to=A14+(A14b-A14)*w;d=156*(H/8.)**(math.log(600/156)/math.log(15.));ap=2.4+(9-2.4)*w;foc=d-1.05*(1-w);pan=2.3*(1-ss(math.log(8.2),math.log(95.),math.log(H)))
    else:w=(H-8.2)/(120-8.2);to=A01+(A14b-A01)*w;d=160*(H/8.2)**(math.log(600/160)/math.log(120/8.2));ap=2.2+(9-2.2)*w;foc=d-2.2*(1-w);pan=0.
    l=direction(pan);return dict(eye=to-l*d,to=to,look=l,h=H,d=d,ap=ap,foc=foc,fov=2*math.degrees(math.atan(H/2*1920/804/d)))
legof=lambda T:0 if T<=T14 else 1 if T<=T14b else 2
cam=lambda T:camh(legof(T),h(T))
def foot(H):return V(-.4,0,-2.6)*(1-ss(math.log(8.3),math.log(14.),math.log(H)))                                     # one leg stands outside the frame of still 14 and then reaches up to its petal
KEYS={0:[8*math.exp(-.22*k) for k in range(1,14)],1:[8*math.exp(math.log(15)/12*k) for k in range(1,12)],2:[120*math.exp(-math.log(120/8.2)/12*k) for k in range(0,12)]}
name=lambda leg,H:f'{leg}_{round(H*1000):06d}'
def Tof(H,leg):
    """the moment on leg 0, 1, 2 when the frame is H high"""
    g,f,_=_L[leg];f=f+math.log((H13,8.,120.)[leg]);return float(np.interp(math.log(H),f,g) if leg<2 else np.interp(-math.log(H),-f,g))
def look(T):
    """the film look at every moment: exposure, contrast, colour, bloom of the stills 13, 14, 14b, 01"""
    t=(219.8,225.5,229.,236.,246.,257.5);f=lambda *v:float(P_(t,v)(np.clip(T,t[0],t[-1])));return dict(exposure=f(.95,.95,.98,.98,.80,.98),contrast=f(1.45,1.45,1.48,1.48,1.42,1.48),colour=f(1.05,1.08,1.25,1.25,1.25,1.25),bloom=f(.08,.08,.06,.06,.06,.06))
if __name__=='__main__':
    print('stretch',[round(q[2],3) for q in _L])
    for T in [219.3,219.8,221,222,223,223.6,224,225,226,227,228,229,230,231,232,232.3,233,233.8,234.5,235,236,237,238,240,242,244,245,246,247,248,249,250,251,252,253,254,255,256,257,257.5,258.8]:
        c=cam(T);print(f"{T:6.1f} h {c['h']:.3f} mm rate {(lh(T+.02)-lh(T-.02))/.04:+.3f} d {c['d']:.1f} fov {c['fov']:.1f} eye",c['eye'].round(1))
