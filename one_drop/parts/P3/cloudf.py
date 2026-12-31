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
X=dict(st0=c1([(56,.06),(88,.06)]),gr=c1([(56,.012),(88,.012)]),crisp=c1([(56,.8),(70,.8),(74.5,.75),(75.6,.55),(88,.5)]),thr=c1([(56,0),(75.,0),(75.6,.30),(88,.30)]),thf=c1([(56,2.2),(88,2.2)]),beam=c1([(56,0),(88,0)]),bd=c1([(56,0),(88,0)]),bw=c1([(56,3.),(88,3.)]),local=c1([(56,.25),(88,.25)]),form=c1([(56,.25),(88,.25)]))
B0=np.zeros(3);AX_=CL._to(77.,*CL.AIM(77.))
def cloud(T,w=1920,seed=None,ex={},par=None):
    h=round(w*402/960);R=np.ascontiguousarray(_r(at(PSI,T),at(TH,T)));f=w/2/math.tan(math.radians(at(FOV,T))/2);e=np.array([np.interp(T,_t,CL.POS[:,k]) for k in range(3)]);p=CL.params(T).copy();q={k:at(v,T) for k,v in X.items()};q.update(ex)
    if par:
        N=['z0','z1','wisp0','dens','haze','cut','fine','size','deck','near','a0','a1','a2','s0','s1','s2','l0','l1','l2','g','tmax','step0','grow','soft','hsun','skirt','nk']
        for k,v in par.items():p[N.index(k)]=v
    E=np.array([q['st0'],q['gr'],q['crisp'],q['thr'],q['thf'],q['beam'],q['bd'],*(B0 if 'b0' not in q else q['b0']),q['bw'],1/f,q['local'],*AX_,q['form']],np.float32)
    o,o1=np.empty((h,w,3),np.float32),np.empty((h,w,3),np.float32);tr,t1=np.empty((h,w),np.float32),np.empty((h,w),np.float32);s=np.asarray(G.SUN,np.float32);W0=CL.wear(T,480,201);gw,gh=w//8+1,h//8+1;WF=WG=None
    if W0 is not None:
        WF=np.ascontiguousarray(cv2.resize(W0,(w,h),interpolation=cv2.INTER_CUBIC));gx,gy=np.meshgrid(np.arange(gw)*480/(gw-1)-.5,np.arange(gh)*201/(gh-1)-.5);WG=np.ascontiguousarray(cv2.remap(W0,gx.astype(np.float32),gy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
    _c.cloud(_P(e),_P(R),f,w,h,_P(s),_P(p),_P(E),int(round(T*24)) if seed is None else seed,_P(o),_P(tr),_P(WF),_P(WG),gw,gh,72,at(CL.LIT,T),CL.NEAR_KM,_P(o1),_P(t1));return o,tr,o1,t1
def whole(T,w,**k):o,tr,o1,t1=cloud(T,w,**k);return o1+t1[...,None]*o,t1*tr
if __name__=='__main__':
    import sys,time;w=int(sys.argv[1])
    for T in map(float,sys.argv[2:]):
        c=time.process_time();o,tr=whole(T,w);c=time.process_time()-c;a,b,_=CL.cloud(T,480);print(T,round(c,1),'cpu','through',tr.mean().round(4),b.mean().round(4),'light',o.mean((0,1)).round(4),a.mean((0,1)).round(4))
        bg=np.array([.10,.10,.16]);sh=lambda o,tr:(CL.shown(o+tr[...,None]*bg)[...,::-1]*255).astype(np.uint8);cv2.imwrite(f'{TMP}/cf_{T:05.2f}.png',np.vstack([sh(o,tr),cv2.resize(sh(cv2.GaussianBlur(a,(0,0),.7),cv2.GaussianBlur(b,(0,0),.7)),(w,round(w*402/960)),interpolation=cv2.INTER_CUBIC)]))
