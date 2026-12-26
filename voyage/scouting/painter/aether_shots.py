import sys,os,time,resource
S='/tmp/claude-0/s/342291951561/scratchpad/painter';sys.path.insert(0,S)
from aether import *;import wood as W_
cpu=lambda:sum(resource.getrusage(resource.RUSAGE_SELF)[:2]);mem=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6
def tick(n,f):
    a,b=time.time(),cpu();r=f();print(f'{n}: wall {time.time()-a:.1f}s cpu {cpu()-b:.1f}s mem {mem():.2f}GB load {os.getloadavg()[0]:.1f}',flush=True);return r
SKIP=re.compile(r'Daylight|Woodlight|smoke|hill lights|^Sea$|Hollow light',re.I)
SOLID=re.compile(r'^Ground|Scree|Falls|Exposed|Nurse|Outcrop|Vestig|Deadfall|Bracket|Lantern beds|Margin roots',re.I)
WATER=re.compile(r'^Water|Fen pools|Town inlet',re.I)
def kind(o):
    n=o['name'].split(' < ')[0]
    if SKIP.search(n) or not o['painted'] or (n=='?' and o['transparent']):return None
    if re.search(r'free water|spindrift',n):return dict(kind=LEAF,cut=2.,trans=.5,rough=.4,col=(1.3,1.3,1.3))
    if WATER.search(n):return dict(kind=WATER_,trans=.55,cut=.02)
    if n.startswith('Ground'):return dict(kind=PLAIN,rough=.92,spec=.02)
    if SOLID.search(n):return dict(kind=PLAIN,cut=.5,rough=.75)
    if 'silhouettes' in n:return dict(kind=PLAIN,cut=.5,rough=.8)
    if n.startswith('Grove') or n.startswith('Tree boughs'):return dict(kind=LEAF,cut=.5,trans=.35,rough=.7,shade=.75)
    return dict(kind=LEAF,cut=.5,trans=.45,rough=.6)
WATER_=2
SUN=dict(page=(-.58,.74,-.34),low=(-.80,.42,-.42))
if __name__=='__main__':
    d,tag=sys.argv[1:3];w=tick('load',lambda:load(d,kind))
    import collections;c=collections.Counter()
    for (n,_),k in zip(w.mats,np.bincount(w.fm,minlength=len(w.mats))):c[n]+=int(k)
    print(c.most_common(60))
    L=dict(wood=dict(sun=SUN['page'],sunc=(30.,23.,14.5),sunr=.012,sky=(1.9,2.1,2.9),gnd=(.9,.95,.85),fogc=(1.15,1.05,1.55),sig=.0085,fogh=.03,g=.68,skyglow=.10),
           town=dict(sun=SUN['low'],sunc=(26.,16.5,8.5),sunr=.012,sky=(.85,1.0,1.55),gnd=(.5,.48,.46),fogc=(.80,.72,.86),sig=.0011,fogh=.010,g=.65,skyglow=.12))
    w.mood(L.get(tag) or L['town']);w.S.spare[0]=.50;w.S.spare[1]=.5
    tick('bounced light',lambda:light(w,tag+'_'+os.environ.get('V','2'),16,2))
    cam=pagecam(w);ex=float(os.environ.get('EX','.8'))
    x=tick('1920x816',lambda:w.shot(cam,1920,816,4,lit=(960,408)));np.save(f'{S}/cap/{tag}_raw.npy',x.astype(np.float16));save(f'{S}/pics/aether_{tag}.jpg',grade(x,ex,grain=0.))
    if tag=='wood':       # his own monster, sitting in Aethermoor
        sys.path.insert(0,S+'/terror/creatures');import terror as Tr;real=Tr.Real();e=cam[:3];f=cam[9:12]*[1,0,1];f/=np.linalg.norm(f);r=np.cross(f,[0,1,0])
        for i,(ah,sd,size) in enumerate(((3.2,-.55,2.6),(2.6,.35,2.2))):
            at=e+f*ah+r*sd;g,_=w.ground(at[0],at[2],e[1]+.3);yaw=math.atan2(-f[0],-f[2]);P=Tr.sit(g+[0,.01,0],yaw+.15,squash=.93,spike=.6,open=1.05,smile=1.,size=size);w.thing(0,*real.pose(P,dew=46));h=P.out((0,.15,0));w.lamps([(tuple(h+np.array([0,.9,0])-f*1.6-r*.7),.2,(1.6,1.35,1.1),0.)]);w.commit();c2=look(h-f*2.0+r*.5+[0,.35,0],h+[0,.05,0],52,lens=.004,focus=2.05,near=.25)
            save(f'{S}/pics/aether_wood_creature{i}.jpg',grade(tick('creature',lambda:w.shot(c2,1920,816,4,lit=(960,408))),ex,grain=0.))
    if tag in('town','falls'):   # the ship from ships/out, wearing its own pictures, over his land
        import wear;sh=wear.Ship(w,w.K,S+'/ship/brig-film.glb',11+w.J['pages']);e=np.array(cam[:3]);f=np.array(cam[9:12]);f=f/np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r)
        at=e+f*(40 if tag=='town' else 62)+r*(-9 if tag=='town' else 13)+np.array([0,15 if tag=='town' else 9,0]);w.thing(0,*sh.at(tuple(at),2.3 if tag=='town' else .5,roll=.05));w.commit()
        save(f'{S}/pics/aether_{tag}_ship.jpg',grade(tick('with ship',lambda:w.shot(cam,1920,816,4,lit=(960,408))),ex,grain=0.))
