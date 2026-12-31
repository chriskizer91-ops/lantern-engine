import ctypes as C,numpy as np,os,subprocess
from ground import *
so=HERE+'/land.so'
if not os.path.exists(so) or max(os.path.getmtime(HERE+'/'+f) for f in('land.c','air.h','trees.h','fog.h'))>os.path.getmtime(so):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',HERE+'/land.c','-o',so,'-lm'],check=True)
_l=C.CDLL(so);_keep={}
def P(a):return a.ctypes.data_as(C.c_void_p) if a is not None else None
d_=C.c_double;f_=C.c_float;i_=C.c_int;z_=C.c_size_t;p_=C.c_void_p
_l.set_level.argtypes=[i_,p_,p_,p_,p_,p_,i_,i_,d_,d_,d_];_l.set_shade.argtypes=[p_,i_,i_,d_,d_,d_];_l.sweep.argtypes=[p_,p_,i_,i_,f_,f_,p_];_l.sweep_vis.argtypes=[p_,p_,i_,i_,f_,f_,f_,f_,p_,p_];_l.hits.argtypes=[p_,p_,z_,d_,d_,d_,p_];_l.air_stack.argtypes=[p_,p_,z_,p_,i_,p_,p_,f_];_l.sun_at.argtypes=[f_,p_]
T0=[math.tan(math.radians(SAL+s)) for s in(.266,-.266)];T1=math.tan(math.radians(SAL))
def set_air(ray=(5.802e-6,13.558e-6,33.1e-6),oz=(.65e-6,1.881e-6,.085e-6),haze=.05e-3,blue=1.5,absorb=.05,Hh=1400.,mix=600.,g=(.72,-.25),w1=.85,ground=(.06,.07,.05),E0=(1.,.96,.92)):
    """haze = scattering per metre at sea level in green; blue = how much stronger in the blue (Angstrom exponent)"""
    lam=np.array([.68,.55,.44]);hs=haze*(lam/.55)**-blue;v=np.concatenate([ray,oz,hs,hs*absorb,[Hh,mix,g[0],g[1],w1,8000.,R],ground,SUN,E0]).astype(np.float32);_l.set_air(P(v))
def set_level(i,h,x0,y0,d,c=None,v=None,a=None,hc=None):
    _keep[i]=(h,c,v,a,hc);_l.set_level(i,P(h),P(c),P(v),P(a),P(hc),h.shape[1],h.shape[0],x0,y0,d)
def sweep(h,d,t=T1,start=None):
    S=np.empty_like(h);_l.sweep(P(h),P(S),h.shape[1],h.shape[0],d,t,P(start));return S
def sweep_vis(h,d,lift=0.,s0=None,s1=None):
    v=np.empty(h.shape,np.uint8);_l.sweep_vis(P(h),P(v),h.shape[1],h.shape[0],d,T0[0],T0[1],lift,P(s0),P(s1));return v
def set_shade(S,x0,y0,d):_keep['s']=S;_l.set_shade(P(S),S.shape[1],S.shape[0],x0,y0,d)
def hits(eye,rays,foot,zmax=2150.,tmax=4e5):
    r=rays.reshape(-1,3).astype(np.float32);o=np.empty(len(r),np.float32);e=np.asarray(eye,np.float64);_l.hits(P(e),P(r),len(r),foot,zmax,tmax,P(o));return o.reshape(rays.shape[:-1])
def air_stack(eye,rays,tk,amb=1.):
    r=rays.reshape(-1,3).astype(np.float32);tk=np.asarray(tk,np.float32);L=np.empty((len(r),len(tk),3),np.float32);T=np.empty_like(L);e=np.asarray(eye,np.float64);_l.air_stack(P(e),P(r),len(r),P(tk),len(tk),P(L),P(T),amb);s=rays.shape[:-1]+(len(tk),3);return L.reshape(s),T.reshape(s)
def sun_at(h):o=np.empty(3,np.float32);_l.sun_at(h,P(o));return o
