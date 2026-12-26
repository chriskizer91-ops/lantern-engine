import sys,os,time,resource
S='/tmp/claude-0/s/342291951561/scratchpad/painter';sys.path.insert(0,S+'/terror/films/bitcrushed_terror');os.environ['OUT']=S+'/terror/out'
from kit import *;from tower import *
cpu=lambda:sum(resource.getrusage(resource.RUSAGE_SELF)[:2]);mem=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6
def tick(n,f):
    a,b=time.time(),cpu();r=f();print(f'{n}: wall {time.time()-a:.1f}s cpu {cpu()-b:.1f}s mem {mem():.2f}GB load {os.getloadavg()[0]:.1f}',flush=True);return r
w=tick('load+light tower',lambda:tworld(levels=()));print('triangles',w.count);w.gain(2,.5);w.commit()
for n,cam in dict(tower_wide=look((-70,34,330),(0,112,0),62),tower_low=look((60,10,190),(0,92,0),70),tower_air=look((210,190,250),(0,105,0),50)).items():
    x=tick(n,lambda:w.shot(cam,1920,816,3,lit=(960,408)));save(f'{S}/pics/{n}.jpg',grade(x,.80,grain=0.))
