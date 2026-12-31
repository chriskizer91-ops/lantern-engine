"""the cloud of the hush, for any moment.   cloud(T,w) → light (display-linear, already multiplied by its cover), what gets through (h,w), distance km.   python3 cloud.py w T T …   test pictures"""
import os,ctypes as C,subprocess;from path import *;import cv2
_h=os.path.dirname(os.path.abspath(__file__));_so=_h+'/libcloud.so'
if not os.path.exists(_so) or os.path.getmtime(_h+'/cloud.c')>os.path.getmtime(_so):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',_h+'/cloud.c','-o',_so,'-lm'],check=True)
_c=C.CDLL(_so);_p=C.c_void_p;_c.cloud.argtypes=[_p,_p,C.c_double,C.c_int,C.c_int,_p,_p,C.c_uint,_p,_p,_p,_p,C.c_float,C.c_float,_p,_p];_c.set_noise.argtypes=[_p];_nz=np.load(film.HERE+'/data/land/noise.npy');_P=lambda a:a.ctypes.data_as(_p);_c.set_noise(_P(_nz))
TMP='/tmp/claude-0/s/325160146313/scratchpad/P3'
V3=lambda pts,s=.4:np.stack([smooth(PC([p[0] for p in pts],[p[1][k] for p in pts])(_t),s) for k in range(3)],1)
from path import _t
Q=dict(near=[(56,4.),(69.6,4.),(71.2,10.),(73,10.),(75,13.),(77.,13.5),(77.4,9.),(77.8,4.),(88,3.)],z0=[(56,33),(88,33)],z1=[(56,46),(68.0,46),(69.,52),(69.7,51),(70.3,46),(88,46)],wisp0=[(56,18),(88,18)],dens=[(56,0),(64.9,0),(66.4,.55),(67.8,.55),(68.7,.46),(70.2,.75),(71.5,.95),(73,.95),(74.8,1.),(77.7,1.),(78.4,.8),(88,0)],haze=[(56,0),(64.9,0),(66.6,.0065),(69,.010),(70,.010),(71.2,.007),(73.5,.009),(75,.014),(76.7,.014),(77.6,.01),(78.2,0),(88,0)],
 cut=[(56,.50),(66,.50),(69,.54),(70.5,.56),(72,.54),(73,.53),(74.8,.48),(76.8,.47),(77.3,.49),(77.8,.54),(88,.60)],skirt=[(56,0),(73,0),(74.8,1),(88,1)],nk=[(56,.45),(76.6,.45),(77.1,.6),(77.5,.6),(77.95,0),(88,0)],fine=[(56,1),(69.8,1),(71,.65),(76,.6),(88,.6)],size=[(56,11),(88,11)],deck=[(56,1),(70,1),(73,0),(88,0)],
 g=[(56,.62),(88,.62)],tmax=[(56,75),(68,75),(71,130),(74,90),(75.4,46),(76.8,38),(77.3,27),(78.1,20),(88,20)],step0=[(56,.22),(74,.22),(75.4,.15),(88,.15)],grow=[(56,.035),(74,.038),(75.4,.022),(88,.022)],soft=[(56,.30),(73,.33),(75,.30),(76.5,.28),(88,.28)],hsun=[(56,.8),(70,.8),(71.5,.6),(88,.6)])
Q={k:smooth(curve(v),.12 if k in('dens','haze') else .4) for k,v in Q.items()}
AMB=V3([(56,(.13,.115,.24)),(68,(.12,.115,.24)),(71,(.062,.080,.190)),(72.6,(.040,.068,.165)),(74,(.026,.056,.138)),(75.6,(.004,.012,.040)),(77,(.004,.010,.032)),(88,(.004,.010,.030))])
SUNC=V3([(56,(1.75,1.08,.50)),(68.5,(1.75,1.06,.52)),(70,(1.70,1.18,.78)),(71.2,(1.66,1.33,1.12)),(72.6,(1.10,1.08,1.15)),(74,(.44,.60,.88)),(75.6,(.19,.31,.56)),(76.8,(.20,.32,.53)),(77.2,(.15,.23,.385)),(77.5,(.066,.10,.168)),(77.72,(.028,.044,.078)),(77.95,(.016,.026,.047)),(88,(.014,.023,.042))],.25)
LOW=V3([(56,(.05,.03,.04)),(69,(.04,.03,.045)),(73,(.015,.025,.045)),(76.5,(.0,.008,.02)),(88,(.0,.008,.02))])
# where the camera is in the cloud's own space (km): as over the land until 68.6, then it slows down to a float
_e=np.stack([land_cam(T,96,40).eye/1e3 for T in _t[::20]]);_e=np.stack([np.interp(_t,_t[::20],_e[:,k]) for k in range(3)],1)
SP=smooth(curve([(56,9),(68.6,8.5),(70,6.),(71.5,3.),(73.5,2.),(74.6,1.5),(75.5,0),(76.5,-4.),(77.1,-9.),(77.6,-14.),(78.6,-15),(88,-15)]),.25)          # km a second backwards. From 75.6 on the cloud streams towards us and past the lens, and tears on the way
from path import _r
def _to(T,X,Y):
    d=_r(at(PSI,T),at(TH,T));v=X*d[0]+Y*d[1]+d[2];return v/np.linalg.norm(v)
AIM=lambda T:film.ss(74.5,76.,T)*np.array([.16,-.10])          # where in the picture the stream comes from: the day side of the globe (tangents)
_ax=np.stack([_to(T,*AIM(T)) for T in _t[::20]]);_ax=np.stack([np.interp(_t,_t[::20],_ax[:,k]) for k in range(3)],1)
_v=np.gradient(_e,.005,axis=0);_k=np.clip((_t-67.6)/2,0,1);_k=(_k*_k*(3-2*_k))[:,None];_v=np.stack([smooth(q,.15) for q in (_v*(1-_k)-_ax*SP[:,None]*_k).T],1);_i=int((66-56)/.005);POS=np.cumsum(_v*.005,0);POS+=_e[_i]-POS[_i];POS=np.where((_t<66)[:,None],_e,POS)
import cloud_was as WAS
def params(T):
    if T>=69:return _params(T)
    q={k:at(v,T) for k,v in WAS.Q.items()};v3=lambda A:[float(np.interp(T,_t,A[:,k])) for k in range(3)];n=_params(T);k=film.ss(68,69,T)
    o=np.array([q[k] for k in('z0','z1','wisp0','dens','haze','cut','fine','size','deck','near')]+v3(WAS.AMB)+v3(WAS.SUNC)+v3(WAS.LOW)+[q[k] for k in('g','tmax','step0','grow','soft','hsun')]+[0,0],np.float32);return (o*(1-k)+n*k).astype(np.float32)
def _params(T):
    q={k:at(v,T) for k,v in Q.items()};v3=lambda A:[float(np.interp(T,_t,A[:,k])) for k in range(3)]
    return np.array([q[k] for k in('z0','z1','wisp0','dens','haze','cut','fine','size','deck','near')]+v3(AMB)+v3(SUNC)+v3(LOW)+[q[k] for k in('g','tmax','step0','grow','soft','hsun','skirt','nk')],np.float32)
def globe(T,w,h):
    """for every point of the picture its place on the Earth's disc: s = distance from the middle (1 = the rim), x right, y up, in the same measure"""
    q=earth_cam(T);f=w/2/math.tan(math.radians(q['fov'])/2);t=math.radians(q['tilt']);m=np.array([0,-math.sin(t),math.cos(t)]);al=math.asin(6371/(6371+q['h']));X,Y=np.meshgrid((np.arange(w)+.5-w/2)/f,(h/2-np.arange(h)-.5)/f);d=np.stack([X,Y,np.ones_like(X)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True)
    th=np.arccos(np.clip(d@m,-1,1));u=np.array([0,m[2],-m[1]]);a,b=d[...,0],d@u;n=np.maximum(np.hypot(a,b),1e-9);s=th/al;return s,s*a/n,s*b/n
# the tear. first a thin gap along the rim at two o'clock, then (low note, 76.84) a front that runs over the globe; beside the globe it runs ahead
PH0=math.radians(57);SLIT=smooth(curve([(56,-.6),(75.2,-.1),(75.6,.35),(75.95,.85),(76.8,1.),(88,1.)]),.12);FRONT=smooth(curve([(56,-.5),(76.4,-.5),(76.78,.1),(77.0,.65),(77.25,1.1),(77.45,1.50),(77.7,2.0),(78.0,2.50),(78.15,3.4),(78.35,5.4),(88,5.6)]),.12)
SIZ=smooth(curve([(56,.5),(75.5,.5),(76.1,.68),(76.8,1.),(88,1.1)]),.12)
def rags(T,w,h):
    """slow noise (-1…1) on a sheet that lies in the cloud and comes past the lens with it: which patches tear first"""
    f=w/2/math.tan(math.radians(at(FOV,T))/2);R=_r(at(PSI,T),at(TH,T));X,Y=np.meshgrid((np.arange(w)+.5-w/2)/f,(h/2-np.arange(h)-.5)/f);n=_to(T,*AIM(T));e,g=[np.array([np.interp(t,_t,POS[:,k]) for k in range(3)]) for t in(T,77.7)];z=max(float((g+n*8.5-e)@n),.01);z=1.5*math.log1p(math.exp(min(z/1.5,60))) if z<30 else z
    d=np.stack([X,Y,np.ones_like(X)],-1)@R;p=e+d*(z/(d@n))[...,None];o=0
    for k,a in((.95,1.),(2.3,.5),(5.1,.22)):
        q=(p*k+31.7*a)%128;i=np.floor(q).astype(int);u=q-i;u=u*u*(3-2*u);v=0
        for c in range(8):b=[(c>>m)&1 for m in range(3)];v=v+np.prod([u[...,m] if b[m] else 1-u[...,m] for m in range(3)],0)*_nz[(i[...,2]+b[2])%128,(i[...,1]+b[1])%128,(i[...,0]+b[0])%128]
        o=o+a*(v/127.5-1)
    return o
RAG=curve([(56,0),(76.1,0),(76.8,1.),(88,1.)])
def wear(T,w,h):
    if T<75:return None
    s,x,y=globe(T,w,h);a=(np.arctan2(x,y)-PH0+.25*(s-1));b=s-.985;d=np.hypot(a/.36,b/.15)/at(SIZ,T);e1=np.clip(at(SLIT,T),0,1.)*np.exp(-.5*d*d)
    D=np.hypot(x-math.sin(PH0),y-math.cos(PH0));o=np.clip((s-.9)/.7,0,1);o=o*o*(3-2*o);D=D*(1-.50*o)-(RAGS*at(RAG,T)*rags(T,w,h) if at(RAG,T)>0 else 0);e2=np.clip((at(FRONT,T)-D)/2.1,0,1.3)
    U=lambda a,b,q:(lambda k:k*k*(3-2*k))(np.clip((q-a)/(b-a),0,1));top=2.2*film.ss(77.2,77.5,T)*U(.98,1.12,s)*U(.3,.7,y)*np.exp(-(x/.7)**2)          # nothing may hang in the black above the globe
    return np.ascontiguousarray((top+1-(1-np.minimum(e1,1))*(1-np.minimum(e2,1))+np.maximum(e2-1,0)).astype(np.float32))
NEAR_KM=5.;RAGS=.95
def cloud(T,w=480,seed=None,par=None,layers=False):
    """layers=True: also what is nearer than NEAR_KM, as a layer of its own: o,tr,d,o1,tr1"""
    h=round(w*402/960);R=np.ascontiguousarray(_r(at(PSI,T),at(TH,T)));f=w/2/math.tan(math.radians(at(FOV,T))/2);e=np.array([np.interp(T,_t,POS[:,k]) for k in range(3)]);p=params(T) if par is None else par;o=np.empty((h,w,3),np.float32);tr=np.empty((h,w),np.float32);d=np.empty((h,w),np.float32);s=np.asarray(G.SUN,np.float32);E=wear(T,w,h);o1,t1=(np.empty((h,w,3),np.float32),np.empty((h,w),np.float32)) if layers else (None,None)
    _c.cloud(_P(e),_P(R),f,w,h,_P(s),_P(p),int(T*24) if seed is None else seed,_P(o),_P(tr),_P(d),None if E is None else _P(E),at(LIT,T),NEAR_KM if layers else 0.,_P(o1) if layers else None,_P(t1) if layers else None);return (o,tr,d,o1,t1) if layers else (o,tr,d)
LIT=curve([(56,0),(75,0),(76.2,1.),(77.4,1.5),(88,1.5)])
def shown(x):return np.clip(1-np.exp(-np.maximum(x,0)),0,1)**(1/2.2)
if __name__=='__main__':
    import sys,time;w=int(sys.argv[1])
    for T in map(float,sys.argv[2:]):
        t=time.time();o,tr,d=cloud(T,w);bg=np.array([.10,.10,.16]);I=o+tr[...,None]*bg;I=cv2.GaussianBlur(I,(0,0),.7*w/480);cv2.imwrite(f'{TMP}/c_{T:05.2f}.png',(shown(I)[...,::-1]*255).astype(np.uint8));print(T,round(time.time()-t,2),'s','through',tr.mean().round(3),'min',tr.min().round(3),'max',tr.max().round(3),'light',I.mean((0,1)).round(3),'pos',[round(float(np.interp(T,_t,POS[:,k])),1) for k in range(3)])
