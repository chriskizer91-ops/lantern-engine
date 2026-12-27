"""captured people (F/cast/<name>/: meta.json static.bin path.txt 0000.bin …, 30 steps a second) inside the LIGHT PAINTER, in any of its places.
IMPORT THIS FIRST, before kit / tower / aether / wood: it switches the painter to lib/castbuild/wood.so, which can look through a veil.

  import sys; sys.path.insert(0,F+'/lib'); import castpaint as C       # first!
  from kit import *                      # the Hollow   (or: from tower import *, or: from aether import *)
  w=world(levels=[]); cast(w)            # any place
  kore=C.Cast(w,'kore_kneel')            # her materials and pictures join the place's own. also works after wear.Ship / C.ship
  w.thing(1,*kore.at(f,(x,y,z),yaw)); w.commit()            # f = step (30 a second), fractions blend two steps. slots 0..3
  w.thing(1,*C.join(kore.at(…),io.at(…),kore2.at(…)))       # several people in one slot
  brig=C.ship(w,S+'/painter/ship/brig-film.glb'); w.thing(2,*brig.at((x,y,z),yaw,pitch,roll,size))      # the ship, in any order with people

  kore.at(f,pos,yaw=0,pitch=0,roll=0,size=1,about='mid')
     about='mid'    pos is where the middle of her body is (path.txt, smoothed): good for flying, she stays where you put her while limbs and cloth move
     about='world'  pos is where the zero point of the capture is (for kore_kneel: the ground between her feet, facing +z): good for standing and kneeling
     about=(a,b,c)  that place of the capture lands on pos (for example a mark on the rail she leapt from); her own path is kept
     turning: yaw about y (0 = she faces +z, pi/2 = +x), then pitch (nose down), then roll, about the same point
  C.Cast(…, dark=.03)          her black cloth a little less black, for night shots close to her (skin=, veil= the same way)
  kore.place(p,pos,yaw,…)      where a point of the capture lands        kore.point(f,part,n)      a vertex, in the capture's own metres
  kore.middle(f,r=9)           the middle of her body, smoothed over ±r steps, in the capture's metres: aim cameras with it
  C.Cast(w,name,veil=1.,glow=0.,skip=())    veil: how thick the sheer cloth is (1 = as painted)   glow: how much of the painted-in glow stays"""
import sys,os,json,math,ctypes as ct
HERE=os.path.dirname(os.path.abspath(__file__));P_='/tmp/claude-0/s/342291951561/scratchpad/painter'
# another copy of the painter (a folder with engine/ creatures/ kit/, and its wood.cpp made into castbuild/<its name>/ by castbuild/make.sh): CAST_PAINTER=/…/film/work/him
_B=os.environ.get('CAST_PAINTER');_SO=HERE+'/castbuild'+('/'+os.path.basename(_B.rstrip('/')) if _B else '')
if 'wood' in sys.modules and 'castbuild' not in sys.modules['wood'].D._name:raise ImportError('import castpaint before kit, tower, aether or wood')
sys.path[:0]=[_B+'/engine',_B+'/creatures',_B+'/kit',_B] if _B else [P_+'/terror/engine',P_+'/terror/creatures',P_+'/terror/films/bitcrushed_terror'];sys.path.append(P_)
import paths;paths.BUILD=_SO
import numpy as np,cv2,wood
from wood import D,Mat,PLAIN,LEAF,METAL
SHEER,CLOTH=19,20
for _n in('wood_nmats','wood_ntex'):getattr(D,_n).argtypes=[ct.c_void_p]
D.wood_addmats.argtypes=[ct.c_void_p,ct.c_int,ct.c_void_p]
def nmats(w):return D.wood_nmats(w.w)
def ntex(w):return D.wood_ntex(w.w)
def addmats(w,L):
    """L: material dicts as in wood.kinds(). gives the number of the first; a vertex wears number m by 100+m in column 11, u,v in 9,10"""
    M=(Mat*len(L))()
    for m,q in zip(M,L):
        for k,v in q.items():
            if k in('col','em'):getattr(m,k)[:]=[float(x) for x in v]
            else:setattr(m,k,v)
    return D.wood_addmats(w.w,len(L),M)
def addtex(w,rgba,flip=0):
    a=np.ascontiguousarray(rgba,np.uint8);D.wood_tex(w.w,a.shape[1],a.shape[0],a.ctypes.data_as(ct.c_void_p),flip);return ntex(w)-1
BASE=dict(kind=PLAIN,map=-1,nrm=-1,bump=-1,cut=0.,col=(1,1,1),em=(0,0,0),rough=.8,spec=.04,trans=0.,bk=1.,grp=-1,shade=1.)
def rot(yaw=0.,pitch=0.,roll=0.):
    c,s=math.cos,math.sin;return np.array([[c(yaw),0,s(yaw)],[0,1,0],[-s(yaw),0,c(yaw)]])@np.array([[1,0,0],[0,c(pitch),-s(pitch)],[0,s(pitch),c(pitch)]])@np.array([[c(roll),-s(roll),0],[s(roll),c(roll),0],[0,0,1]])
def join(*L):
    """several (v,f) as one thing"""
    V=[];Fc=[];n=0
    for v,f in L:V.append(np.asarray(v,np.float32));Fc.append(np.asarray(f,np.uint32).reshape(-1,3)+np.uint32(n));n+=len(v)
    return np.concatenate(V),np.concatenate(Fc)
def ship(w,file=P_+'/ship/brig-film.glb',emit=1.5):
    """painter/wear.py's ship, but her materials are added behind what is there already"""
    import wear;wear.mats=lambda w_,K,more:addmats(w_,[{**BASE,'bk':0.,**q} for q in more]);return wear.Ship(w,[0]*nmats(w),file,ntex(w),emit)
class Cast:
    def __init__(s,w,name,veil=1.,glow=0.,skip=(),grp=4,skin=1.,dark=.010):
        d=name if os.path.isdir(name) else HERE+'/../cast/'+name;s.dir=os.path.realpath(d)+'/';s.name=name;M=json.load(open(s.dir+'meta.json'));S_=np.memmap(s.dir+'static.bin',np.uint8,'r');o=0;pics={};mats=[];V=[];Fc=[];n=0;s.w=w;s.parts=[];base=nmats(w)
        def rd(t,k):
            nonlocal o;a=np.frombuffer(S_[o:o+4*k].tobytes(),t);o+=4*k;return a
        def pic(m):
            key=(m['map'],m['alpha'])
            if key[0] is None:return -1
            if key not in pics:
                raw=cv2.imread(s.dir+key[0]+'.png',cv2.IMREAD_UNCHANGED);raw=raw if raw.ndim==3 else cv2.cvtColor(raw,cv2.COLOR_GRAY2BGR);A=raw[...,3] if raw.shape[2]==4 else np.full(raw.shape[:2],255,np.uint8)
                if key[1]:b=cv2.imread(s.dir+key[1]+'.png',cv2.IMREAD_UNCHANGED);b=b[...,1] if b.ndim==3 else b;A=cv2.resize(b,(raw.shape[1],raw.shape[0]),interpolation=cv2.INTER_AREA)
                pics[key]=addtex(w,np.dstack([cv2.cvtColor(raw[...,:3],cv2.COLOR_BGR2RGB),A]))
            return pics[key]
        for m in M:
            f=rd(np.uint32,m['i']) if m['i'] else None;uv=rd(np.float32,m['v']*2).reshape(-1,2).copy();vc=rd(np.float32,m['v']*3).reshape(-1,3) if m['vc'] else None
            if m['rep']:uv*=m['rep'][:2]
            if not m['rep'] or m['rep'][3]:uv[:,1]=1-uv[:,1]
            nm=m['name'];thin=m['transparent'];q=dict(BASE,map=pic(m),cut=0. if thin else m['alphaTest'],col=[min(1.4,x) for x in m['color']],rough=m['rough'])
            if thin:q.update(kind=SHEER,trans=.75,rough=.55,spec=.035,bk=float(veil))          # tulle and the face veil: looked through, thread by thread
            elif nm=='jester-cloth':q.update(kind=CLOTH,trans=.12,rough=.75)
            elif m['metal']>.5:q.update(kind=METAL,rough=.30,col=(.95,.62,.22) if nm in('gold','bells') else (.55,.50,.45) if nm=='eyelet' else [max(x,.05) for x in m['color']])
            elif nm in('boot','leather','sole'):q.update(spec=.06,rough=.34 if nm=='boot' else .45,col=[max(x,.012) for x in m['color']] if q['map']<0 else m['color'])
            elif nm in('nail','pearl','gem'):q.update(spec=.08,rough=.14,col=[max(x,.015) for x in m['color']])
            elif nm in('hand','face'):q.update(rough=.50,spec=.032,col=[x*1.45*skin for x in m['color']])          # half of her skin colour was painted-in glow in the page
            elif nm in('fur','velvet','cap','lace','ruffle','puff','wine','capknot','neckband','cloth'):q.update(spec=.02,rough=.85,col=[max(x,dark) for x in m['color']])
            elif nm=='hair':q.update(spec=.06,rough=.42)
            if glow and m['emap'] and m['ei']:q.update(em=[glow*m['ei']*3.14*x for x in m['em']],grp=grp)
            if nm=='gem':q.update(em=(.0,.10,.09),grp=grp)
            v=np.zeros((m['v'],12),np.float32);v[:,6:9]=1 if vc is None else vc;v[:,9:11]=uv;v[:,11]=100+base+len(mats);mats.append(q);V.append(v);s.parts.append((nm,n,m['v']))
            twin=thin and (m['side']==1 or '-in' in nm)                      # the page draws thin cloth twice, back and front: once is enough here
            if not twin and not m.get('hidden') and nm not in skip:
                f=np.arange(m['v'],dtype=np.uint32) if f is None else f
                if thin:                                                      # and the same sheet may be there more than once
                    pass
                Fc.append(f+np.uint32(n))
            n+=m['v']
        addmats(w,mats);s.v=np.concatenate(V);s.f=np.concatenate(Fc).astype(np.uint32).reshape(-1,3);s.n=n;s.path=np.loadtxt(s.dir+'path.txt',ndmin=2);s.steps=min(len(s.path),sum(1 for x in os.listdir(s.dir) if x.endswith('.bin') and x[0].isdigit()));s.keep={}
    def _step(s,i):
        i=int(min(max(i,0),s.steps-1))
        if i not in s.keep:
            d=np.fromfile(s.dir+'%04d.bin'%i,np.uint8);P=d[:s.n*6].view(np.int16).reshape(-1,3).astype(np.float32)*np.float32(6/32767)+s.path[i].astype(np.float32);N=d[s.n*6:s.n*10].view(np.int8).reshape(-1,4)[:,:3].astype(np.float32)/127.
            if len(s.keep)>5:s.keep.pop(next(iter(s.keep)))
            s.keep[i]=(P,N)
        return s.keep[i]
    def raw(s,f):
        """places and directions at step f, in the capture's own metres"""
        f=min(max(float(f),0.),s.steps-1.);i=int(f);k=f-i;a=s._step(i)
        if k<1e-4:return a
        b=s._step(i+1);return a[0]*(1-k)+b[0]*k,a[1]*(1-k)+b[1]*k
    def middle(s,f,r=9):
        j=np.arange(-r,r+1);g=np.exp(-j*j/max(r*r/2,1e-6));h=np.clip(f+j,0,s.steps-1);return np.array([(np.interp(h,np.arange(len(s.path)),s.path[:,k])*g).sum()/g.sum() for k in range(3)])
    def part(s,name,k=0):
        """first vertex and how many, of the k-th part with this name"""
        return [(a,n) for nm,a,n in s.parts if nm==name][k]
    def point(s,f,part,n,k=0):a,_=s.part(part,k);return s.raw(f)[0][a+n].astype(float)
    def _org(s,f,about):return s.middle(f) if about=='mid' else np.zeros(3) if about=='world' else np.asarray(about,float)
    def place(s,p,pos,yaw=0.,pitch=0.,roll=0.,size=1.,about='world',f=0):return (np.asarray(p,float)-s._org(f,about))*size@rot(yaw,pitch,roll).T+np.asarray(pos,float)
    def at(s,f,pos,yaw=0.,pitch=0.,roll=0.,size=1.,about='mid'):
        P,N=s.raw(f);R=(rot(yaw,pitch,roll)).astype(np.float32);v=s.v.copy();v[:,:3]=((P-s._org(f,about).astype(np.float32))*np.float32(size))@R.T+np.asarray(pos,np.float32);v[:,3:6]=N@R.T;return v,s.f
