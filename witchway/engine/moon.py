"""the moonlit camera, from python.   m=Moon(); m.tex(...); m.mat(...); m.mesh(...); m.put(...); img=m.shot(look(eye,to,40),1920,816,spp=8)"""
import ctypes as ct,numpy as np,math,cv2,time,os
from paths import B
D=ct.CDLL(B+'/moon.so'); D.moon_new.restype=ct.c_void_p
p=lambda a: None if a is None else a.ctypes.data_as(ct.c_void_p); f32=lambda a: np.ascontiguousarray(a,np.float32); F=ct.c_float
PLAIN,LEAF,METAL,IO,GHOST,GLASS,WATER,GLOW,SKIN,HAIR,CLOTH=range(11)
class Lamp(ct.Structure): _fields_=[('p',F*3),('r',F),('c',F*3),('fog',F)]
class Set(ct.Structure): _fields_=[('sun',F*3),('sunr',F),('sunc',F*3),('time',F),('sky',F*3),('skyglow',F),('gnd',F*3),('g',F),('fogc',F*3),('sig',F)]+[(k,F) for k in 'fogh fogy mist clampv bounce lodk moonsize cloud stars far gain emg'.split()]+[('nl',ct.c_int),('pad',ct.c_int),('wind',F*2),('la',Lamp*96)]
class Mat(ct.Structure): _fields_=[('kind',ct.c_int),('map',ct.c_int),('nrm',ct.c_int),('flags',ct.c_int),('cut',F),('col',F*3),('em',F*3)]+[(k,F) for k in 'rough spec trans bump self grain gscale'.split()]
assert D.moon_setsize()==ct.sizeof(Set)
unit=lambda v: np.asarray(v,float)/np.linalg.norm(v)
def look(eye,to,fov=40,roll=0.,near=.02,ox=0.,oy=0.):
    """fov: top to bottom, in degrees"""
    eye=np.array(eye,float); z=unit(np.array(to,float)-eye); x=unit(np.cross(z,(0,1,0))); y=np.cross(x,z); r=math.radians(roll); x,y=x*math.cos(r)+y*math.sin(r),y*math.cos(r)-x*math.sin(r)
    return f32([*eye,*x,*y,*z,math.tan(math.radians(fov)/2),near])
NIGHT=dict(sun=(-.32317,.5862,-.7430),sunr=.011,sunc=(.40,.52,.95),sky=(.030,.028,.080),skyglow=.9,gnd=(.010,.008,.020),fogc=(.018,.017,.048),g=.62,sig=.0072,fogh=.16,fogy=0.,mist=1.2,clampv=6.,bounce=2.3,moonsize=.062,cloud=.55,stars=1.,far=400.,gain=1.,emg=1.,wind=(.05,.03))
class Moon:
    def __init__(s,threads=0): s.w=ct.c_void_p(D.moon_new(threads)); s.S=Set(); s.mats=[]; s.mid={}; s.tid={}; s.n=0; s.mood()
    def mood(s,**k):
        for a,v in {**NIGHT,**k}.items():
            if a=='sun': v=unit(v)
            if a in('sun','sunc','sky','gnd','fogc','wind'): getattr(s.S,a)[:]=[float(x) for x in v]
            else: setattr(s.S,a,v)
    def lamps(s,L):
        """[(place, size, colour, how much it lights the mist)]"""
        L=L[:96]; s.S.nl=len(L)
        for k,(c,r,col,fog) in enumerate(L): q=s.S.la[k]; q.p[:]=[float(x) for x in c]; q.r=r; q.c[:]=[float(x) for x in col]; q.fog=fog
    def tex(s,name,a,wrap=True):
        if a.shape[2]==3: a=np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
        a=np.ascontiguousarray(a,np.uint8); s.tid[name]=D.moon_tex(s.w,a.shape[1],a.shape[0],p(a),int(wrap)); return s.tid[name]
    def retex(s,name,a): a=np.ascontiguousarray(a,np.uint8); D.moon_retex(s.w,s.tid[name],a.shape[1],a.shape[0],p(a),0)
    def mat(s,name,kind=PLAIN,map=None,nrm=None,cut=0.,col=(1,1,1),em=(0,0,0),rough=.8,spec=.04,trans=0.,bump=1.,self=0.,grain=0.,gscale=60.):
        m=Mat(kind,s.tid[map] if map else -1,s.tid[nrm] if nrm else -1,0,cut,(F*3)(*col),(F*3)(*em),rough,spec,trans,bump,self,grain,gscale)
        if name in s.mid: s.mats[s.mid[name]]=m
        else: s.mid[name]=len(s.mats); s.mats.append(m)
        return s.mid[name]
    def setmats(s): a=(Mat*len(s.mats))(*s.mats); D.moon_mats(s.w,len(s.mats),a)
    def mesh(s,P,N,U,C,Fc,mat,A=None,R=None,dyn=False):
        s.setmats(); n=len(P); P,N=f32(P),f32(N); U=f32(U if U is not None else np.zeros((n,2))); C=np.broadcast_to(f32(C if C is not None else (1,1,1,1)),(n,4)); C=f32(C); Fc=np.ascontiguousarray(Fc,np.uint32)
        m=np.ascontiguousarray(np.broadcast_to(np.asarray(s.mid[mat] if isinstance(mat,str) else mat,np.uint16),(len(Fc),)),np.uint16); A=None if A is None else f32(A); R=None if R is None else f32(R)
        assert Fc.max()<n and len(N)==len(U)==n
        return D.moon_mesh(s.w,n,p(P),p(N),p(U),p(C),p(A),p(R),len(Fc),p(Fc),p(m),int(dyn))
    def pose(s,k,P,N): D.moon_pose(s.w,k,p(f32(P)),p(f32(N)))
    def put(s,mesh,X=None,tint=(1,1,1,1)): X=np.eye(4)[:3] if X is None else X; return D.moon_put(s.w,mesh,p(f32(X)),p(f32(tint)))
    def move(s,k,X=None,tint=None,on=1): D.moon_move(s.w,k,p(None if X is None else f32(X)),p(None if tint is None else f32(tint)),int(on))
    def commit(s): D.moon_commit(s.w)
    def probe(s,O,Dn): q=f32(np.concatenate([O,np.broadcast_to(Dn,np.shape(O))],-1)).reshape(-1,6); o=np.zeros((len(q),8),np.float32); D.moon_probe(s.w,len(q),p(q),p(o)); return o
    def sees(s,A,Bb): q=f32(np.concatenate(np.broadcast_arrays(A,Bb),-1)).reshape(-1,6); o=np.zeros(len(q),np.float32); D.moon_sees(s.w,len(q),p(q),p(o)); return o
    def fresh(s): s.mem=None
    def shot(s,cam,W,H,spp=4,clean=2,seed=1,t=0.,verbose=False,keep=0,more=1,lit=0,half=0):
        """-> light (H W 3), and beside it: own colour 3, direction 3, distance, moving things. keep: how many pictures the light is remembered. more: extra rays on people. lit: how many of the spp looks also carry light (0: all)"""
        s.S.time=t; D.moon_more(s.w,more,lit or spp,int(half and keep>0)); D.moon_set(s.w,ct.byref(s.S)); a=time.time(); raw=np.zeros((H,W,6),np.float32); col=np.zeros((H,W,3),np.float32); aux=np.zeros((H,W,8),np.float32); D.moon_render(s.w,p(cam),W,H,spp,seed,p(raw),p(aux)); b=time.time()
        c0,was,wa=(getattr(s,'mem',None) if keep else None) or (None,None,None); now=np.zeros((H,W,12),np.float32); D.moon_blend(s.w,W,H,p(cam),p(c0),p(raw),p(col),p(aux),p(was),p(wa),p(now),F(max(keep,1)),int(seed)); s.mem=(cam.copy(),now,aux.copy()) if keep else None
        if clean is not None: D.moon_clean(s.w,W,H,p(col),p(aux),clean)
        if verbose: print(f'light {b-a:.1f}s  clean {time.time()-b:.1f}s',flush=True)
        return col,aux
def tone(x,k=1.):
    """light to a picture (soft shoulder), 0..1"""
    x=np.maximum(x*k,0); a,b,c,d,e=2.51,.03,2.43,.59,.14; y=np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1); return np.where(y<=.0031308,y*12.92,1.055*np.power(np.maximum(y,1e-9),1/2.4)-.055)
def save(f,x,k=1.,q=92): cv2.imwrite(f,(tone(x,k)[:,:,::-1]*255+.5).astype(np.uint8),[1,q])
