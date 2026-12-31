"""the cloud of the hush, for any moment.   cloud(T,w) → light (display-linear, already multiplied by its cover), what gets through (h,w), distance km.   python3 cloud.py w T T …   test pictures"""
import os,ctypes as C,subprocess;from path import *;import cv2
_h=os.path.dirname(os.path.abspath(__file__));_so=_h+'/libcloud.so'
if not os.path.exists(_so) or os.path.getmtime(_h+'/cloud.c')>os.path.getmtime(_so):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',_h+'/cloud.c','-o',_so,'-lm'],check=True)
_c=C.CDLL(_so);_p=C.c_void_p;_c.cloud.argtypes=[_p,_p,C.c_double,C.c_int,C.c_int,_p,_p,C.c_uint,_p,_p,_p];_c.set_noise.argtypes=[_p];_nz=np.load(film.HERE+'/data/land/noise.npy');_P=lambda a:a.ctypes.data_as(_p);_c.set_noise(_P(_nz))
TMP='/tmp/claude-0/s/325160146313/scratchpad/P3'
V3=lambda pts,s=.4:np.stack([smooth(PC([p[0] for p in pts],[p[1][k] for p in pts])(_t),s) for k in range(3)],1)
from path import _t
Q=dict(near=[(56,4.),(66,4.),(68.5,4.),(88,4.)],z0=[(56,33),(88,33)],z1=[(56,46),(88,46)],wisp0=[(56,18),(88,18)],dens=[(56,0),(64.9,0),(66.4,.55),(67.8,.55),(68.7,.46),(70.2,.7),(73,.75),(75.3,.7),(76.6,.60),(77.15,.42),(77.55,.25),(77.85,.10),(78.05,.028),(78.2,.005),(78.35,0),(88,0)],haze=[(56,0),(64.9,0),(66.6,.0065),(69,.010),(72,.012),(75,.012),(76.9,.009),(77.8,.002),(78.2,0),(88,0)],
 cut=[(56,.50),(66,.50),(69,.54),(70.5,.57),(73,.58),(75.5,.575),(77,.60),(88,.61)],fine=[(56,1),(88,1)],size=[(56,11),(88,11)],deck=[(56,1),(70,1),(73,0),(88,0)],
 g=[(56,.62),(88,.62)],tmax=[(56,75),(68,75),(71,130),(74,130),(75.7,90),(76.9,55),(77.6,45),(88,45)],step0=[(56,.22),(88,.22)],grow=[(56,.035),(88,.04)],soft=[(56,.30),(75,.34),(77,.38),(88,.38)],hsun=[(56,.8),(88,.8)])
Q={k:smooth(curve(v),.12 if k in('dens','haze') else .4) for k,v in Q.items()}
AMB=V3([(56,(.13,.115,.24)),(68,(.12,.115,.24)),(71,(.08,.105,.22)),(74,(.045,.085,.19)),(76.5,(.007,.022,.070)),(88,(.007,.022,.070))])
SUNC=V3([(56,(1.75,1.08,.50)),(68.5,(1.75,1.06,.52)),(71,(1.24,1.03,.88)),(74,(.36,.50,.72)),(76.5,(.035,.085,.17)),(88,(.035,.085,.17))])
LOW=V3([(56,(.05,.03,.04)),(69,(.04,.03,.045)),(73,(.015,.025,.045)),(76.5,(.0,.008,.02)),(88,(.0,.008,.02))])
# where the camera is in the cloud's own space (km): as over the land until 68.6, then it slows down to a float
_e=np.stack([land_cam(T,96,40).eye/1e3 for T in _t[::20]]);_e=np.stack([np.interp(_t,_t[::20],_e[:,k]) for k in range(3)],1)
SP=smooth(curve([(56,9),(68.6,8.5),(70,6.),(71.5,3.),(73.5,1.8),(75.5,1.7),(77,2.6),(78.3,3.6),(88,3.6)]),.4);_ax=np.stack([_r(at(PSI,T),at(TH,T))[2] for T in _t[::20]]) if False else None
from path import _r
_ax=np.stack([_r(at(PSI,T),at(TH,T))[2] for T in _t[::20]]);_ax=np.stack([np.interp(_t,_t[::20],_ax[:,k]) for k in range(3)],1)
_v=np.gradient(_e,.005,axis=0);_k=np.clip((_t-67.6)/2,0,1);_k=(_k*_k*(3-2*_k))[:,None];_v=np.stack([smooth(q,.15) for q in (_v*(1-_k)-_ax*SP[:,None]*_k).T],1);_i=int((66-56)/.005);POS=np.cumsum(_v*.005,0);POS+=_e[_i]-POS[_i];POS=np.where((_t<66)[:,None],_e,POS)
def params(T):
    q={k:at(v,T) for k,v in Q.items()};v3=lambda A:[float(np.interp(T,_t,A[:,k])) for k in range(3)]
    return np.array([q[k] for k in('z0','z1','wisp0','dens','haze','cut','fine','size','deck','near')]+v3(AMB)+v3(SUNC)+v3(LOW)+[q[k] for k in('g','tmax','step0','grow','soft','hsun')],np.float32)
def cloud(T,w=480,seed=None,par=None):
    h=round(w*402/960);R=np.ascontiguousarray(_r(at(PSI,T),at(TH,T)));f=w/2/math.tan(math.radians(at(FOV,T))/2);e=np.array([np.interp(T,_t,POS[:,k]) for k in range(3)]);p=params(T) if par is None else par;o=np.empty((h,w,3),np.float32);tr=np.empty((h,w),np.float32);d=np.empty((h,w),np.float32);s=np.asarray(G.SUN,np.float32)
    _c.cloud(_P(e),_P(R),f,w,h,_P(s),_P(p),int(T*24) if seed is None else seed,_P(o),_P(tr),_P(d));return o,tr,d
def shown(x):return np.clip(1-np.exp(-np.maximum(x,0)),0,1)**(1/2.2)
if __name__=='__main__':
    import sys,time;w=int(sys.argv[1])
    for T in map(float,sys.argv[2:]):
        t=time.time();o,tr,d=cloud(T,w);bg=np.array([.10,.10,.16]);I=o+tr[...,None]*bg;I=cv2.GaussianBlur(I,(0,0),.7*w/480);cv2.imwrite(f'{TMP}/c_{T:05.2f}.png',(shown(I)[...,::-1]*255).astype(np.uint8));print(T,round(time.time()-t,2),'s','through',tr.mean().round(3),'min',tr.min().round(3),'max',tr.max().round(3),'light',I.mean((0,1)).round(3),'pos',[round(float(np.interp(T,_t,POS[:,k])),1) for k in range(3)])
