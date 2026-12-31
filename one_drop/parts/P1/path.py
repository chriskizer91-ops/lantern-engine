"""P1, the first 28 seconds: where the camera is at every moment.
   World = the woods (metres, x right, y away, z up; scenes/woods/place.py). DROP is the drop of dew. The camera backs away from it in one line that bends by a few degrees only.
   at(T) → dict(d distance to the drop, tan half the view across, eye, R rows right/up/ahead, ap lens radius (m), w width of the picture at the drop (m))"""
import sys,math,numpy as np
H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H,H+'/scenes/woods']
import place as P0
from scipy.interpolate import PchipInterpolator as PI
unit=lambda a:np.asarray(a,float)/np.linalg.norm(a)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
DROP=P0.FLOWER+np.array([.004,-.02,-.0185]);EYE3,R3=P0.EYE.copy(),P0.look();V3=EYE3-DROP;D3=float(np.linalg.norm(V3));V3=V3/D3
A=1920/804;T2,T3=14.1,28.1;TAN=(8.2/2*A/160,150/2*A/600,18/44.);D=(.160,.600,D3)
_t=np.arange(-1,30,.005)
def _through(t,r,a,b,total,free):
    """a rate through these points whose sum from a to b is `total`: the free points are lifted or lowered together"""
    k=1.
    for _ in range(60):q=PI(t,[v*(k if i in free else 1) for i,v in enumerate(r)])(_t);m=(_t>=a)&(_t<b);k*=(total/(q[m].sum()*.005))**1.2
    return q
W=[2*d*t for d,t in zip(D,TAN)];HOLD=2.55
_r1=_through([-1,HOLD,4.6,7.6,10.8,14.1,16,29],[0,0,.13,.33,.32,.19,.2,.2],0,T2,math.log(W[1]/W[0]),(2,3,4));_r2=_through([0,14.1,17.2,20.4,24,26.6,30],[.19,.19,.25,.27,.21,.12,.12],T2,T3,math.log(W[2]/W[1]),(2,3,4));_r=np.where(_t<T2,_r1,_r2);_lw=np.concatenate([[0],np.cumsum(_r)[:-1]])*.005;_lw=_lw-np.interp(T2,_t,_lw)+math.log(W[1])      # the picture grows by this share a second
_q=PI([-1,HOLD,14.1,26.9,30],[0,0,1,1.62,1.62])          # placeholder, replaced below
# the view opens from 7 to 33 to 44.5 degrees: its rate is a share of the rate above, falling smoothly to nothing
_s=np.interp(_t,[-1,3,9,14.1,20,26.6,30],[.60,.60,.60,.33,.12,0,0]);_s=np.convolve(np.pad(_s,300,'edge'),np.ones(601)/601,'valid');_s[_t>27.]=0
def _share():
    m1=(_t>=0)&(_t<T2);m2=(_t>=T2)&(_t<T3);x=ss(12.2,16.,_t);k1=math.log(TAN[1]/TAN[0])/(_s*_r*.005)[m1].sum();k2=math.log(TAN[2]/TAN[1])/(_s*_r*.005)[m2].sum()
    for _ in range(40):
        k=k1*(1-x)+k2*x;k1*=(math.log(TAN[1]/TAN[0])/(k*_s*_r*.005)[m1].sum());k=k1*(1-x)+k2*x;k2*=(math.log(TAN[2]/TAN[1])/(k*_s*_r*.005)[m2].sum())
    return _s*(k1*(1-x)+k2*x)
_g=_share()*_r;_lt=np.concatenate([[0],np.cumsum(_g)[:-1]])*.005;_lt=_lt-np.interp(T2,_t,_lt)+math.log(TAN[1])
PIT=math.radians(3.);U2=np.array([0,-math.cos(PIT),math.sin(PIT)])
def rot(z):z=unit(z);x=unit(np.cross(z,[0,0,1.]));return np.stack([x,np.cross(x,z),z])
def at(T):
    w=math.exp(np.interp(T,_t,_lw));tan=math.exp(np.interp(T,_t,_lt));d=w/2/tan;k=float(ss(math.log(.5),math.log(8.2),math.log(d)));u=unit(U2*(1-k)+V3*k);eye=DROP+u*d
    # the drop stands in the middle, and moves slowly to where still 03 has it
    q=(DROP-EYE3)@R3.T;o=(q[0]/q[2]*k,q[1]/q[2]*k);z=-u
    R=rot(z)
    for _ in range(4):v=R[2]+o[0]*R[0]+o[1]*R[1];R=rot(R[2]+(z-unit(v)))
    if k>=1:R=R3
    return dict(T=T,d=d,tan=tan,eye=eye,R=R,w=w,ap=float(np.interp(math.log(d),[math.log(.16),math.log(.6)],[.0022,.0110])),foc=d-.0022*float(ss(math.log(.6),math.log(.16),math.log(d))))
def rates(T,h=.02):a,b=at(T-h),at(T+h);return tuple(math.log(b[k]/a[k])/(2*h) for k in('w','d','tan'))
if __name__=='__main__':
    for T in np.arange(0,28.7,1.):
        c=at(T);r=rates(T);print(f"{T:5.1f} d {c['d']:.3f} m  view {math.degrees(2*math.atan(c['tan'])):5.2f}  width {c['w']*1000:8.1f} mm  grows {r[0]:.3f} d {r[1]:.3f} view {r[2]:.3f}  eye {c['eye'].round(3)} turn {math.degrees(math.atan2(c['R'][2,0],c['R'][2,1])):.2f} pitch {math.degrees(math.asin(c['R'][2,2])):.2f}")
    import film
    for T in(27.1,28.1,28.6):c=at(T);print(T,c['d']/D3,film.pull('03_woods',T,False),film.pull('03_woods',T),abs(c['R']-R3).max())
