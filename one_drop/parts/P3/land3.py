"""scenes/land from any camera of path.py.   light(T,w,spp) → linear light, distance (m).   python3 land3.py test w spp T T …"""
import sys,os,time,io,contextlib;from path import *;import path as Pth
import ctypes as _C,subprocess
_so=os.path.dirname(os.path.abspath(__file__))+'/land.so';_src=_so[:-2]+'c'      # the land painter with one repair (see land.c), taken instead of scenes/land/land.so
if not os.path.exists(_so) or os.path.getmtime(_src)>os.path.getmtime(_so):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-I'+G.HERE,_src,'-o',_so,'-lm'],check=True)
_open=_C.CDLL;_C.CDLL=lambda p,*a,**k:_open(_so if str(p).endswith('scenes/land/land.so') else p,*a,**k)
import render as RD,finish as FN,kit;from lib import set_air
TMP='/tmp/claude-0/s/325160146313/scratchpad/P3'
_up=False
def LB_():import lib;return lib
def world3():
    """the ground of 04 with more land to the north (ground3.py). where 04 looks nothing is different"""
    from build import G as B;import fogbuild as FB,lib as LB;L=lambda n:np.load(G.D+n+'.npy',mmap_mode='r');O=film.HERE+'/data/parts/P3/';M=lambda n:np.load(O+n+'.npy',mmap_mode='r');from ground3 import dN,dC
    x,y,d=B['A'][:3];LB.set_level(0,L('A_h'),x,y,d,L('A_c'),L('A_v'),L('A_a'));x,y,d=B['B'][:3];LB.set_level(1,L('B_h'),x,y,d,L('B_c'),L('B_v'),L('B_a'),L('B_hc'));LB.set_level(2,M('N_h'),*dN[:3],M('N_c'),M('N_v'),M('N_a'),M('N_hc'));LB.set_level(3,M('C_h'),*dC[:3],M('C_c'),M('C_v'),M('C_a'))
    t=[np.load(G.D+n+'.npy') for n in('T_h','T_t','T_w','T_a')];FB._kp.append(t);LB._l.set_tile(*map(LB.P,t));LB.set_shade(L('B_S'),-45000+15.,-12000+15.,40.);o=np.load
    FB.np=type('np_',(),{'__getattr__':lambda s,n:(lambda f,*a,**k:o(O+'F_s.npy' if f==G.D+'F_s.npy' else f,*a,**k)) if n=='load' else getattr(np,n)})()      # the thinned mist instead of the old one
    FB.use();FB.np=np
def open_():
    global _up
    if not _up:set_air(haze=.020e-3,ray=(7.13e-6,13.8e-6,32.9e-6),Hh=1100.,mix=500.,blue=1.5,absorb=.06,E0=(1.,.88,.82));world3() if os.path.exists(film.HERE+'/data/parts/P3/F_s.npy') else RD.world();_up=True
FARK=smooth(curve([(56,0),(59.,0),(63.5,1),(88,1)]),.3)      # final film: when the forest may be seen as stands instead of single crowns (land.c, FAR). 0 while the part before melts into this one
def light(T,w=960,spp=4,air=(160,68),seed=None):
    open_();h=round(w*402/960);K=land_cam(T,w,h);l=LB_()._l;l.set_far.argtypes=[_C.c_float,_C.c_float];l.set_far(at(FARK,T) if film.FINAL else 0.,1/K.f)
    with contextlib.redirect_stdout(io.StringIO()):I,z=RD.picture(K,spp,air=air,seed=int(T*24)*7+3 if seed is None else seed)
    return I,z
if __name__=='__main__':
    import cv2
    w,spp=int(sys.argv[2]),int(sys.argv[3]);open_()
    for T in map(float,sys.argv[4:]):
        t=time.time();c=time.process_time();I,z=light(T,w,spp);dt=time.time()-t;np.savez(f'{TMP}/l_{T:05.1f}.npz',I=I,z=z);J=FN.tone(I,z,**FN.Q);o=film.look(J,6.8,1.9,1.08);cv2.imwrite(f'{TMP}/l_{T:05.1f}.png',o[...,::-1]);print(T,round(dt,2),'s',round(time.process_time()-c,1),'cpu','p1',float(np.percentile(I[...,1],1)),flush=True)
