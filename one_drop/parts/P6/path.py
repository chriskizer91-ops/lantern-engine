"""P6: where the camera is, 162.1 to 193.9 s.   cam(T) → camera in ICRS axes, kiloparsecs from the Sun
   one road: straight back from still 09, past the heart of Andromeda (still 10 at 180.0), on along the same line to still 11
   its speed is the smoothest one (least change of the change of log speed) that is at every still at the right time and lingers where it should
   python3 path.py   prints it"""
import os,sys,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');sys.path[:0]=[ONE,ONE+'/scenes/galaxies'];KEEP=ONE+'/data/parts/P6/';os.makedirs(KEEP,exist_ok=True)
from kit import Cam,V,unit
from film import ss
T9,T10,T11=162.1,180.,193.9;D11=223000.
_X=-V['galactic_centre'];_Z=-V['galactic_north'];_Y=np.cross(-_Z,-_X);GAL=np.stack([_X,_Y,_Z]);SUN=np.array([8.15,0,-.0208]);HOME0=-GAL.T@SUN      # the middle of our Galaxy, seen from the Sun
E9=V['m31']*67.;E10=np.array([637.12,103.75,559.47])
def e10():
    global E10
    from lg import P31,AND;E10=P31+np.array([-14.,-70.,26.])@AND;return P31
P31=e10();E11=V['m31']*D11
R10A=np.linalg.norm(E10-P31);R9,R10,R11=[np.linalg.norm(e-HOME0) for e in(E9,E10,E11)]
# ---------------------------------------------------------------- how far (kpc from the middle of our Galaxy) at which second
DT=.02;TT=np.arange(161.,195.01,DT);i9,i0=[int(round((t-161)/DT)) for t in(T9,T10)]
u9,u10,u11=[unit(e-HOME0) for e in(E9,E10,E11)]
G10=.135                                                                   # how fast Andromeda goes at still 10 (share per second)
IN=(174.5,783.)                                                            # the second at which we are beside the heart of Andromeda
def pace(T,top):
    """after still 10: share of the distance to Andromeda per second. swells over four seconds, holds while the galaxies stream, and comes to rest at still 11"""
    return G10+(top-G10)*ss(179.6,184.6,T)+(.09-top)*ss(188.6,193.55,T)
_f=KEEP+'road.npy'
def road(new=False):
    if new or not os.path.exists(_f):
        from scipy.interpolate import CubicSpline;from scipy.optimize import root;dA=lambda q:np.linalg.norm(HOME0+u10*q-P31);T1=TT[:i0+1];v9=.04*R9;v10=G10*R10A
        def first(k):
            u=CubicSpline([162.1,164.6,167.,168.7,170.8,172.7,174.5,177.2,180.],[math.log(v9),math.log(v9)+.12,math.log(v9)+.62,math.log(v9)+1.8,k[0],k[0]-.45,k[1],k[2],math.log(v10)],bc_type=((1,.04),(1,.02)))(T1);u=np.where(T1<162.1,math.log(v9)+.04*(T1-162.1),u);v=np.exp(u);r=np.concatenate([[0],np.cumsum(.5*(v[1:]+v[:-1])*DT)]);return u,r+R9-r[i9]
        def miss(k):u,r=first(k);return [math.log(max(np.interp(IN[0],T1,r),1)/IN[1]),(r[-1]-np.interp(IN[0],T1,r))/75-(R10-IN[1])/75,k[1]-k[2]-.36]
        z=root(miss,[5.2,3.,2.4]);u,r=first(z.x);print(z.message,np.exp(z.x).round(1),miss(z.x));lo,hi=.3,1.5
        for _ in range(40):
            top=(lo+hi)/2;R=[r[-1]]
            for T in TT[i0:-1]:q=R[-1];k=pace(T,top)*dA(q);k2=pace(T+DT/2,top)*dA(q+k*DT/2);R.append(q+k2*DT)
            lo,hi=(top,hi) if np.interp(T11,TT[i0:],np.log(R))<math.log(R11) else (lo,top)
        r=np.r_[r[:-1],R];print('fastest: ',round(top,3),'of the distance a second');np.save(_f,np.stack([np.log(np.gradient(r,DT)),r]))
    return np.load(_f)
U_,R_=road('new' in sys.argv)
def far(T):return float(np.exp(np.interp(T,TT,np.log(R_))))          # kpc from the middle of our Galaxy
def speed(T):return float(np.exp(np.interp(T,TT,U_)))
# ---------------------------------------------------------------- the road itself and where the lens looks
_c10=np.array([-.1854,.9827,0.])                                            # right in the pictures 11 (and nearly in 10)
SIDE=-unit(_c10-_c10@u10*u10);BEND=math.radians(7.)
def eye(r):
    """after Andromeda the road leans a few degrees to the left, or our own Galaxy would stand hidden behind Andromeda; it comes back to the straight line while the others stream past"""
    a=ss(math.log(78),math.log(430),math.log(r));b=ss(math.log(3000),math.log(45000),math.log(r));u=unit(u9*(1-a)+(u10*(1-b)+u11*b)*a)
    if r>R10:u=unit(u+SIDE*math.tan(BEND)*(1-R10/r)**2*(1-ss(math.log(6000),math.log(60000),math.log(r))))
    return HOME0+u*r
def aim(T):
    """home in the picture (share of width, of height), width of view, tilt (galactic north, degrees right of up)"""
    a=ss(166.5,178.5,T);b=ss(181.5,192.6,T);c=ss(181.,193.3,T);m=lambda p,q,s:p+(q-p)*a+(s-q)*b;return m(.4847,.415,.5),m(.5497,.3666,.5),34-2*a+13*b,18.91+(18.14-18.91)*a-20.22*c
def cam(T,w=1920,h=804):
    e=eye(far(T));x,y,fov,ro=aim(T);f=w/2/math.tan(math.radians(fov)/2);z=unit(HOME0-e)
    for _ in range(3):
        g=unit(V['galactic_north']-V['galactic_north']@z*z);s=np.cross(z,g);t=math.radians(ro);up=g*math.cos(t)-s*math.sin(t);X=np.cross(z,up);q=unit(HOME0-e);z=unit(q-X*(x-.5)*w/f-up*(.5-y)*h/f) if _<2 else z
    k=Cam(e,e+z,up,fov,w,h);return k
if __name__=='__main__':
    import milkyway as mk,andromeda as an
    for T,c in((T9,mk.icrs(mk.view())),(T10,an.camera())):
        k=cam(T);print(T,'eye off by',np.linalg.norm(k.eye-c.eye).round(3),'kpc, axes off by',[round(math.degrees(math.acos(min(1,a@b))),4) for a,b in zip(k.R,c.R)],'f',k.f,c.f)
    k=cam(T11);print('11: axes',k.R.round(4).tolist())
    for T in np.arange(161.6,194.5,.5):
        r=far(T);v=speed(T);k=cam(T);a=np.linalg.norm(k.eye-P31);x,y,z=k.see(np.array([HOME0,P31]));print(f'{T:6.1f} r {r:9.1f} kpc  speed {v:9.1f}  share of r {v/r:.3f}  Andromeda {a:9.1f} share {v/a:.3f}  home at {x[0]:.0f} {y[0]:.0f} size {28/r*k.f/2:.0f}px  A at {x[1]:.0f} {y[1]:.0f} {"seen" if z[1]>0 else "behind"} size {41/max(z[1],1)*k.f/2:.0f}px')
