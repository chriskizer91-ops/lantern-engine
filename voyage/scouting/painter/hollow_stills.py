import sys,os,time,resource
T0=time.time();S='/tmp/claude-0/s/342291951561/scratchpad/painter';sys.path.insert(0,S+'/terror/films/bitcrushed_terror');os.environ['OUT']=S+'/terror/out'
from kit import *;import terror as Tr
cpu=lambda:sum(resource.getrusage(resource.RUSAGE_SELF)[:2]);mem=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6
def tick(n,f):
    a,b=time.time(),cpu();r=f();print(f'{n}: wall {time.time()-a:.1f}s cpu {cpu()-b:.1f}s mem {mem():.2f}GB load {os.getloadavg()[0]:.1f}',flush=True);return r
w=tick('load+light hollow (no blocks)',lambda:world(levels=[]));cast(w)
print('triangles',w.count)
def fur(cam=None):
    s=type('q',(Shot,),{})(w);s.quiet();P=Tr.sit(M0,.14,squash=.93,spike=.6,open=1.05,smile=1.,hands=[(-.095,.055,.105),(.095,.055,.105)])
    P.gaze=(.15,.1);w.lamps([(tuple(M0+[-.20,.45,.70]),.08,(.24,.21,.21),0.)]);v,f=tick('fur pose',lambda:w.real.pose(P,dew=46));w.thing(0,v,f);w.commit();return P
P=fur();C1=look(M0+[-.05,.26,.62],M0+[0,.150,.05],42,lens=.0028,focus=.60,near=.1)
for (W_,H_,lit,spp) in((1280,544,(640,272),3),(1920,816,(960,408),3),(1920,816,(960,408),6),(1920,816,None,4),(1920,1080,(960,540),3),(1920,1080,None,4)):
    x=tick(f'fur {W_}x{H_} lit={lit} spp={spp}',lambda:w.shot(C1,W_,H_,spp,lit=lit,verbose=True));save(f'{S}/pics/hollow_fur_{W_}x{H_}_{"lit" if lit else "full"}_{spp}.jpg',grade(x,.92,grain=0.))
