import sys,os,time,resource
S='/tmp/claude-0/s/342291951561/scratchpad/painter';sys.path[:0]=[S+'/terror/films/bitcrushed_terror',S];os.environ['OUT']=S+'/terror/out'
from kit import *;from tower import *;from wear import *
cpu=lambda:sum(resource.getrusage(resource.RUSAGE_SELF)[:2]);mem=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6
def tick(n,f):
    a,b=time.time(),cpu();r=f();print(f'{n}: wall {time.time()-a:.1f}s cpu {cpu()-b:.1f}s mem {mem():.2f}GB load {os.getloadavg()[0]:.1f}',flush=True);return r
w=tick('load tower',lambda:tworld(levels=()));w.gain(2,.5);K=tkinds(json.load(open(TDATA+'/scene.json')));nt=len([f for f in os.listdir(TDATA) if re.match(r't\d+\.png',f)]) if (re:=__import__('re')) else 0
sh=Ship(w,K,S+'/ship/brig-film.glb',nt);print('ship',len(sh.v),len(sh.f),'textures before',nt)
def go(n,pos,yaw,cam,ex=.80,spp=3,**k):
    tick('put ship',lambda:(w.thing(0,*sh.at(pos,yaw,**k)),w.commit()));x=tick(n,lambda:w.shot(cam,1920,816,spp,lit=(960,408)));save(f'{S}/pics/{n}.jpg',grade(x,ex,grain=0.))
go('ship_tower_far',(-64,150,160),2.2,look((-104,158,226),(-30,140,60),52))
go('ship_tower_near',(-64,150,160),2.2,look((-84,153,181),(-62,150.5,158),46,lens=.02,focus=32.),roll=.06)
