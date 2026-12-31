"""P2: where the camera is at every moment, in one world, from the woods (03) to the land (04).
   World = the land scene's metres (ground.py: +x away from the Sun, +y azimuth 158.24, z = height above sea less the Earth's drop). wood(p) turns the woods scene's metres into it.
   at(T) → dict(eye, R (rows right, up, ahead), fov, L). The first and last second are film.pull exactly, along the line flower → camera, so the flower keeps its place in the picture."""
import os,sys,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path.insert(0,ROOT)
import film
from film import ss
from scipy.interpolate import PchipInterpolator
TA,TB=28.1,58.1;LA,LB=film.stop('03_woods')['L'],film.stop('04_land')['L'];KA,KB=film.stop('03_woods')['rate'],film.stop('04_land')['rate']
R6=6371000*7/6;drop=lambda x,y:(x*x+y*y)/(2*R6)
_a=math.radians(68.24+180);AX=np.array([math.sin(_a),math.cos(_a)]);AY=np.array([-AX[1],AX[0]])          # (east,north) of the world's +x, +y
FL=np.array([88.9,-633.0,704.0]);                                                                        # the flower (set exactly below)
def en(az):t=math.radians(az);return np.array([math.sin(t),math.cos(t)])
def axy(az):e=en(az);return np.array([e@AX,e@AY])
WY=axy(68.24+34.);WX=axy(68.24+34.+90.);M=np.array([[WX[0],WX[1],0],[WY[0],WY[1],0],[0,0,1.]])          # rows: woods x, y, z in world axes
def _flower():
    sys.path.insert(0,ROOT+'/scenes/land')
    try:
        import ground;x,y=ground.FLOWER;return np.array([x,y,704.-drop(x,y)])
    finally:sys.path.pop(0)
FL=_flower();WF=np.array([0,0,1.5]);wood=lambda p:FL+(np.asarray(p,float)-WF)@M;towood=lambda p:WF+(np.asarray(p,float)-FL)@M.T
unit=lambda a:a/np.linalg.norm(a)
# the two approved cameras: direction flower → camera (azimuth, elevation), the flower's place in the picture, width of view
_e=wood([.30,-8.7,2.30])-FL;_n=np.linalg.norm(_e)
def _azel(v):v=unit(v);e=v[0]*AX+v[1]*AY;return math.degrees(math.atan2(e[0],e[1]))%360,math.degrees(math.asin(v[2]))
A0=_azel(_e);LEN0=2*math.degrees(math.atan(18/44));C0=(.478,.515)
_t=en(152.5);_p=math.radians(12.9);_D=np.array([_t@AX*math.cos(_p),_t@AY*math.cos(_p),-math.sin(_p)]);_E=np.array([2300.,-16600.,6000.-drop(2300.,-16600.)])
A1=_azel(_E-FL);LEN1=50.;LB_=float(np.linalg.norm(_E-FL))
def basis(z):x=unit(np.cross(z,[0,0,1.]));return np.stack([x,np.cross(x,z),z])
def _where(E,R,f):q=R@(FL-E);return .5+q[0]/q[2]*f,.5-q[1]/q[2]*f*1920/804                                # f = focal length / width
foc=lambda fov:.5/math.tan(math.radians(fov)/2)
C1=_where(_E,basis(unit(_D)),foc(LEN1))
# how fast: share of the distance per second
_k=np.array([(29.1,KA,0),(32.,.165,1),(36.,.235,1),(41.,.29,1),(46.,.325,1),(50.,.335,1),(52.4,.30,1),(55.2,.175,1),(57.1,KB,0)])
_TT=np.linspace(27,59.2,8001)
def _rate(g):r=np.where(_k[:,2]>0,_k[:,1]*g,_k[:,1]);p=PchipInterpolator(_k[:,0],r);return np.where(_TT<=29.1,KA,np.where(_TT>=57.1,KB,p(np.clip(_TT,29.1,57.1))))
def _build():
    lo,hi=.3,3.;w=math.log(LB_/LA)
    for _ in range(60):
        g=(lo+hi)/2;r=_rate(g);c=np.concatenate([[0],np.cumsum((r[1:]+r[:-1])/2*np.diff(_TT))]);v=np.interp(TB,_TT,c)-np.interp(TA,_TT,c)
        if v>w:hi=g
        else:lo=g
    return g,c-np.interp(TA,_TT,c)+math.log(LA),r
GAIN,_LL,_RR=_build()
dist=lambda T:math.exp(np.interp(T,_TT,_LL))
rate=lambda T:float(np.interp(T,_TT,_RR))
def ease(a,b,T,e=.35):
    """0…1 with a long even middle and soft ends"""
    x=min(max((T-a)/(b-a),0.),1.);f=lambda x:(x*x/(2*e) if x<e else x-e/2 if x<1-e else (1-e)-(1-x)**2/(2*e));return f(x)/(1-e)
RISE=(29.4,48.5);TURN=(31.,55.5);TILT=(33.,55.5)
def at(T):
    L=dist(T);r=ease(*RISE,T);t=ease(*TURN,T,.45);c=ease(*TILT,T,.45);d=(A1[0]-A0[0]+180)%360-180;az=A0[0]+d*t;el=math.radians(A0[1]+(A1[1]-A0[1])*r);h=axy(az);u=np.array([h[0]*math.cos(el),h[1]*math.cos(el),math.sin(el)]);E=FL+u*L;fov=LEN0+(LEN1-LEN0)*c;f=foc(fov);C=(C0[0]+(C1[0]-C0[0])*c,C0[1]+(C1[1]-C0[1])*c);z=-u
    for _ in range(6):
        R=basis(z);q=unit(np.array([(C[0]-.5)/f,(.5-C[1])*804/1920/f,1.]));z=unit(z+(-u-(q@R)))
    return dict(eye=E,R=basis(z),fov=fov,L=L,f=f,T=T)
def see(K,P,w=960,h=402):q=(np.asarray(P,float)-K['eye'])@K['R'].T;z=q[...,2];g=K['f']*w;return w/2+q[...,0]/z*g,h/2-q[...,1]/z*g,z
SUN=np.array([-math.cos(math.radians(8.44)),0,math.sin(math.radians(8.44))])
if __name__=='__main__':
    print('gain',GAIN,'LB',LB,LB_,'dir',A0,A1,'flower in 04',C1)
    a=at(TA);import importlib;sys.path.insert(0,ROOT+'/scenes/woods');import place as P0;print('woods eye',towood(a['eye']),P0.EYE);print('R differs',np.abs((a['R']@M.T)-P0.look()).max())
    b=at(TB);print('land eye',b['eye'],_E);print('R differs',np.abs(b['R']-basis(unit(_D))).max())
    sys.path.insert(0,ROOT+'/scenes/land');G=np.load(ROOT+'/data/land/B_h.npy',mmap_mode='r');gr=lambda x,y:float(G[int(round((y+12000)/10)),int(round((x+45000)/10))]) if -12000<y else float('nan')
    for T in np.arange(28.1,58.7,1.):
        k=at(T);s=k['R']@SUN;az,_=_azel(k['R'][2]);print(f"{T:5.1f} L {k['L']:8.1f} rate {rate(T):.3f} el {math.degrees(math.asin((k['eye']-FL)[2]/k['L'])):5.2f} look az {az:6.1f} pitch {-math.degrees(math.asin(k['R'][2][2])):5.2f} fov {k['fov']:.1f} up {k['eye'][2]-FL[2]:7.1f} above ground {k['eye'][2]-gr(*k['eye'][:2]):7.1f} sun left {math.degrees(math.atan2(-s[0],s[2])):.0f}")
