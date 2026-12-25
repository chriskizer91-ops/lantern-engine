"""nine portraits of the whale.  python3 creatures/portraits.py --test     small and quick, or name some by number: 3 6"""
import sys,time,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE+'/../engine',HERE]
from whale_set import *
OUT=HERE+'/../out/whale';os.makedirs(OUT,exist_ok=True)
test='--test' in sys.argv;only=[a for a in sys.argv[1:] if not a.startswith('--')];W_,H_,SP=(800,450,8) if test else (1920,1080,36)
got=[]
def take(name,d,c,T,ex=1.25,bl=.12,b=2,spp=None,**g):
    if only and not any(o in name for o in only):return
    t=time.time();im=grade(d.shot(c,W_,H_,spp or SP,1 if test else b,threads=T(c) if callable(T) else T,minpx=.55 if test else .62),ex,bl=bl,**g);save(f'{OUT}/{name}{" test" if test else ""}.jpg',im,95);got.append(im);print(name,round(time.time()-t),'s',flush=True)
def rest():
    W=Rest();d=W.d;print('triangles',f'{W.tris:,}',flush=True);r=np.random.default_rng(12);lev=np.clip(.12+.5*r.random(47)**1.6,0,1);lev[r.choice(47,9,False)]=1.;sh=np.where(lev==1,.05,0)
    def go(name,c,power=2.0,vis=20,moon=1.,ex=1.25,scat=.017,n=2600,lv=lev,**k):
        d.set(sig=(.100,.060,.040),scat=scat,up=tuple(np.array([.50,1.35,2.0])*moon),amb=(.0010,.0036,.0066),amb_dn=.12,bed=.9,zc=10.,time=2.);Q=W.light(lv,power=power,vis=vis,shake=sh);M=motes(W.L,[(-14,-6,.05),(7,9,5)],n=n,amt=.55);take(name,d,c,np.concatenate([Q,M]),ex,**k)
    go('1 asleep under the ice',look((5.0,10.6,1.25),(-2.0,-.1,1.40),62,lens=.010,focus=10.),moon=1.25)
    go('2 inside the ribs',look((-7.9,.42,.95),(-2.,.18,1.25),74,lens=.006,focus=3.,near=2.3),power=1.35)
    go('3 the harp in its mouth',look((8.5,4.5,.95),(1.7,.15,.95),46,lens=.014,focus=6.),moon=1.2)
    go('4 looking up through the strings',look((-2.6,-1.05,.42),(-4.2,.75,2.0),86,lens=.004,focus=2.2),power=1.1,vis=16,n=1500)
    go('5 along the back',look((-9.6,-2.2,3.8),(-3.0,.6,1.55),58,lens=.008,focus=5),moon=1.5)
def awake():
    W=Awake(ice=6.5);d=W.d;d.set(sig=(.075,.046,.032),scat=.011,up=(.42,1.10,1.55),amb=(.0008,.0030,.0055),amb_dn=.10,bed=0.,zc=6.5,time=3.);Q=W.light(W.lev,power=2.2,vis=20,shake=np.where(W.lev>.8,.05,0),extra=W.own(beat=.5));M=motes(W.L,[(-14,-7,-6),(7,8,5)],n=2400,amt=.6);T=lambda **k:(lambda c:np.concatenate([Q,M,W.body(c,beat=.5,glow=5.,**k)]))
    p,F=W.A.eyeframe(0)
    take('6 awake',d,look((10.6,9.4,-5.2),(-3.0,.9,-.75),57),T(),b=1)
    take('7 its eye',d,look(p+F@np.array([1.75,-.62,.30]),p+F@np.array([0,-.16,-.02]),44,lens=.010),T(),b=1)
    take('8 from the tail',d,look((-24.4,.4,4.4),(-8.6,2.2,-2.15),57),T(),b=1)
def heartpic():
    d=Deep();d.clear();d.commit();d.set(zb=-9,bed=0,scat=.035,sig=(.03,.05,.05),up=(0,0,0),amb=(.0005,.0012,.0020));d.lights([[0,.12,.25,0,.05,-.35,.9,.21,.07,.01,0,0],[0,-.15,.2,0,-.05,-.3,.9,.27,.09,.01,0,0]])
    r=np.random.default_rng(4);take('9 its heart',d,look((4.9,-1.6,.95),(0,0,.40),37),lambda c:np.concatenate([heart_lines(c,beat=.45,glow=1.5),motes(d.L,[(-3,-3,-2),(3,3,2)],n=900,size=.002,amt=.5)]),ex=1.2,bl=.14,b=0,spp=SP//2)
{'rest':rest,'awake':awake,'heart':heartpic}
if not only or any(o[0] in '12345' for o in only):rest()
if not only or any(o[0] in '678' for o in only):awake()
if not only or any(o[0]=='9' for o in only):heartpic()
if test:
    got+=[np.zeros_like(got[0])]*(-len(got)%2);save(OUT+'/all.jpg',np.vstack([np.hstack(got[k:k+2]) for k in range(0,len(got),2)]))
