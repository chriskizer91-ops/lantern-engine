"""the cloud for the final film: cloud.py says where, when and how much, cloudf.c draws it at full size.
   cloud(T,w) → o,tr,o1,tr1: light and what gets through, for what is far and for what is close to the lens (the same meaning as cloud.cloud(..., layers=True))
   python3 cloudf.py w T T …   test pictures"""
import os,ctypes as C,subprocess,math;from path import *;from path import _t,_r;import cv2;import cloud as CL
_h=os.path.dirname(os.path.abspath(__file__));_so=_h+'/libcloudf.so'
if not os.path.exists(_so) or os.path.getmtime(_h+'/cloudf.c')>os.path.getmtime(_so):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',_h+'/cloudf.c','-o',_so+f'.{os.getpid()}','-lm'],check=True);os.replace(_so+f'.{os.getpid()}',_so)
_c=C.CDLL(_so);_p=C.c_void_p;_i=C.c_int;_f=C.c_float;_c.cloud.argtypes=[_p,_p,C.c_double,_i,_i,_p,_p,_p,_i,_p,_p,_p,_p,_i,_i,_i,_f,_f,_p,_p];_c.set_noise.argtypes=[_p];_P=lambda a:None if a is None else a.ctypes.data_as(_p);_c.set_noise(_P(CL._nz))
c1=lambda pts,s=.3:smooth(curve(pts),s)
TMP='/tmp/claude-0/s/325160146313/scratchpad/P3f'
# steps, sharpness of the edges, threads, the sunbeam
X=dict(st0=c1([(56,.06),(88,.06)]),gr=c1([(56,.012),(88,.012)]),crisp=c1([(56,.8),(69.8,.8),(71,.58),(73.5,.60),(74.8,.62),(75.6,.46),(76.2,.42),(88,.42)]),thr=c1([(56,0),(75.,0),(75.6,.6),(88,.62)]),thf=c1([(56,5.),(88,5.)]),beam=c1([(56,0),(69.8,0),(70.7,1.25),(72.2,1.25),(73.8,0),(88,0)]),bd=c1([(56,0),(69.8,0),(70.8,.36),(72.6,.36),(74.4,0),(88,0)]),bw=c1([(56,2.9),(88,2.9)]),bh=c1([(56,0),(69.8,0),(70.8,13),(72.2,12),(73.9,0),(88,0)]),cleft=c1([(56,0),(69.85,0),(71.,.46),(73.2,.46),(75.,0),(88,0)]),edge=c1([(56,.7),(74.8,.7),(75.4,.33),(78.2,.33),(88,.33)]),local=c1([(56,.25),(88,.25)]),form=c1([(56,.25),(88,.25)]))
AMBK=c1([(56,1),(69.8,1),(71,.72),(73,.74),(74.6,1),(88,1)]);HSK=c1([(56,1),(69.8,1),(71,1.36),(73,1.36),(74.6,1),(88,1)])      # 70 to 74 s: deeper shade, so that the billows have form
FINEK=c1([(56,1),(69.8,1),(71,1.45),(73.5,1.45),(75.2,1),(88,1)]);NEARK=c1([(56,1),(65.,1),(66.4,2.05),(68.1,2.05),(69.2,1),(88,1)])      # 67.4 s: scraps that come from behind the lens grow visible over a longer way, so the picture no longer brightens within a quarter of a second
TOP=c1([(56,0),(77.15,0),(77.45,1),(88,1)],.05)
def _place(T,x,y,d):
    R=_r(at(PSI,T),at(TH,T));e=np.array([np.interp(T,_t,CL.POS[:,k]) for k in range(3)]);return e+np.array([x*d,y*d,d])@R
B0=_place(71.5,.05,0.,16.)          # the sunbeam: it runs towards the Sun through this place, 16 km under the lens at 71.5 s, just beside the middle
AX_=CL._to(77.,*CL.AIM(77.))
def cloud(T,w=1920,seed=None,ex={},par=None):
    h=round(w*402/960);R=np.ascontiguousarray(_r(at(PSI,T),at(TH,T)));f=w/2/math.tan(math.radians(at(FOV,T))/2);e=np.array([np.interp(T,_t,CL.POS[:,k]) for k in range(3)]);p=CL.params(T).copy();p[10:13]*=at(AMBK,T);p[24]*=at(HSK,T);p[9]*=at(NEARK,T);p[6]*=at(FINEK,T);q={k:at(v,T) for k,v in X.items()};q.update(ex)
    if par:
        N=['z0','z1','wisp0','dens','haze','cut','fine','size','deck','near','a0','a1','a2','s0','s1','s2','l0','l1','l2','g','tmax','step0','grow','soft','hsun','skirt','nk']
        for k,v in par.items():p[N.index(k)]=v
    E=np.array([q['st0'],q['gr'],q['crisp'],q['thr'],q['thf'],q['beam'],q['bd'],*(B0 if 'b0' not in q else q['b0']),q['bw'],1/f,q['local'],*AX_,q['form'],q.get('bh',0),q.get('cleft',0),q.get('edge',1)],np.float32)
    o,o1=np.empty((h,w,3),np.float32),np.empty((h,w,3),np.float32);tr,t1=np.empty((h,w),np.float32),np.empty((h,w),np.float32);s=np.asarray(G.SUN,np.float32);W0=CL.wear(T,480,201);gw,gh=w//5+1,h//5+1;WF=WG=None
    if W0 is not None:
        if at(TOP,T)>.01:s_,x_,y_=CL.globe(T,480,201);U=lambda a,b,q:(lambda k:k*k*(3-2*k))(np.clip((q-a)/(b-a),0,1));W0=W0+(1.6*at(TOP,T)*U(.86,1.04,s_)*U(.25,.65,y_)*np.exp(-(x_/.8)**2)).astype(np.float32)      # nothing hangs on the rim above the pole
        WF=np.ascontiguousarray(cv2.resize(W0,(w,h),interpolation=cv2.INTER_CUBIC));gx,gy=np.meshgrid(np.arange(gw)*480/(gw-1)-.5,np.arange(gh)*201/(gh-1)-.5);WG=np.ascontiguousarray(cv2.remap(W0,gx.astype(np.float32),gy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
    _c.cloud(_P(e),_P(R),f,w,h,_P(s),_P(p),_P(E),int(round(T*24)) if seed is None else seed,_P(o),_P(tr),_P(WF),_P(WG),gw,gh,88,at(CL.LIT,T),CL.NEAR_KM,_P(o1),_P(t1));return o,tr,o1,t1
def whole(T,w,**k):o,tr,o1,t1=cloud(T,w,**k);return o1+t1[...,None]*o,t1*tr
if __name__=='__main__':
    import sys,time;w=int(sys.argv[1])
    for T in map(float,sys.argv[2:]):
        c=time.process_time();o,tr=whole(T,w);c=time.process_time()-c;a,b,_=CL.cloud(T,480);print(T,round(c,1),'cpu','through',tr.mean().round(4),b.mean().round(4),'light',o.mean((0,1)).round(4),a.mean((0,1)).round(4))
        bg=np.array([.10,.10,.16]);sh=lambda o,tr:(CL.shown(o+tr[...,None]*bg)[...,::-1]*255).astype(np.uint8);cv2.imwrite(f'{TMP}/cf_{T:05.2f}.png',np.vstack([sh(o,tr),cv2.resize(sh(cv2.GaussianBlur(a,(0,0),.7),cv2.GaussianBlur(b,(0,0),.7)),(w,round(w*402/960)),interpolation=cv2.INTER_CUBIC)]))
