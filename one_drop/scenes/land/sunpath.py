"""is the flower in the sun? measures all fog between it and the Sun.   python3 sunpath.py"""
from render import *
from lib import _l;import fogbuild as fb
fb.use(False)
def tau(x,y,z,dirv,reach=6000.,st=5.):
    n=int(reach/st);o=np.empty(n,np.float32);t=(np.arange(n)+.5)*st;X=x+dirv[0]*t+0.;Y=y+dirv[1]*t+0.;Zz=z+dirv[2]*t;_l.dens_many(P(X),P(Y),P(Zz.astype(np.float32)),P(o),n);return float(o.sum()*st)
if __name__=='__main__':
    g=np.load(D+fb.PRE+'g.npy');x,y=FLOWER;gz=705.;print('flower',round(x),round(y),'mist top there',round(float(np.load(D+fb.PRE+'F.npy')[int(round((y-fb.Y0)/fb.DD)),int(round((x-fb.X0)/fb.DD))])))
    for h in(1.5,10,30):
        q=[tau(x+a,y+b,gz+h,SUN) for a in(-60,0,60) for b in(-60,0,60)];up=[tau(x+a,y+b,gz+h,(0,0,1.),400.) for a in(-60,0,60) for b in(-60,0,60)]
        print(f'{h} m up: thickness of fog towards the Sun: at the flower {q[4]:.2f}, round it {min(q):.2f} to {max(q):.2f} -> direct sunlight that gets through {100*math.exp(-q[4]):.0f} %; straight up {up[4]:.2f}')
