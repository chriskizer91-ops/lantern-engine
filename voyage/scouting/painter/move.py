import sys;sys.argv=['x','/tmp/claude-0/s/342291951561/scratchpad/painter/cap/town','town']
from aether_shots import *
from aether import *
import wear
d=S+'/cap/town';w=load(d,kind);L=dict(sun=SUN['low'],sunc=(26.,16.5,8.5),sunr=.012,sky=(.85,1.0,1.55),gnd=(.5,.48,.46),fogc=(.80,.72,.86),sig=.0011,fogh=.010,g=.65,skyglow=.12);w.mood(L);w.S.spare[0]=.5;w.S.spare[1]=.5;light(w,'town_4',16,2)
c0=pagecam(w);e=np.array(c0[:3]);f=np.array(c0[9:12]);f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r)
sh=wear.Ship(w,w.K,S+'/ship/brig-film.glb',11+w.J['pages'])
def go(n,eye,to,fov=50,ship=None):
    if ship is not None:w.thing(0,*sh.at(tuple(ship[0]),ship[1],roll=.05));w.commit()
    x=tick(n,lambda:w.shot(look(eye,to,fov),1920,816,4,lit=(960,408)));save(f'{S}/pics/{n}.jpg',grade(x,.8,grain=0.));return x
sq=e+f*48
go('town_move_near',e+f*22+[0,-9,0],sq+[0,2,0],50,(sq+[-6,24,-8],2.3))
g,_=w.ground(sq[0]+6,sq[2]+6,e[1]);go('town_move_ground',np.array(g)+[0,1.7,0],np.array(g)+[-8,8,-14],62,(np.array(g)+[-7,21,-14],1.9))
go('town_move_side',e+r*35+[0,-6,0],sq+[0,2,0],50)
# shimmer: the same shot moved by 4 cm a picture, three pictures; how much changes that should not
a=[]
for i in range(3):a.append(grade(w.shot(look(e+f*22+[0,-9,0]+r*.04*i,sq+[0,2,0]+r*.04*i,50),1280,544,3,lit=(640,272)),.8,grain=0.).astype(np.float32))
a=[x*255 if x.max()<=1.01 else x for x in a]
print('shimmer: mean step 1-2 %.2f, 2-3 %.2f, second difference %.2f of 255'%(np.abs(a[1]-a[0]).mean(),np.abs(a[2]-a[1]).mean(),np.abs(a[2]-2*a[1]+a[0]).mean()))
