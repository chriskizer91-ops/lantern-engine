"""python side of lens.c"""
import ctypes as C,numpy as np,os,sys
sys.path[:0]=['/home/user/lantern-engine/one_drop','/home/user/lantern-engine/one_drop/scenes/brain']
from kit import *
H_=os.path.dirname(os.path.abspath(__file__))
class _Cam(C.Structure):_fields_=[('R',C.c_float*9),('eye',C.c_float*3)]+[(k,C.c_float) for k in 'f W H zf ap z0 z1 mu rim body lit spec gloss fres veil deep occ bmax floor'.split()]+[('key',C.c_float*3),('kc',C.c_float*3)]+[(k,C.c_float) for k in('kspec','kgloss','kdif')]
class _Grid(C.Structure):_fields_=[(k,C.c_int) for k in('nx','ny','nz')]+[('o',C.c_float*3),('h',C.c_float),('g',C.c_void_p)]
_l=C.CDLL(H_+'/liblens.so');_l.render.restype=C.c_long;_p=lambda a:a.ctypes.data_as(C.c_void_p)
LOOK=dict(mu=1.1,rim=.10,body=1.,lit=.5,spec=.35,gloss=50,fres=.6,veil=0,deep=150,occ=1.4,bmax=130,floor=0,key=(-.55,.6,.35),kc=(.55,.5,.9),kspec=0.,kgloss=60,kdif=0.)
def look(cam,S,G,pal,focus,ap,near=4,far=700,scale=1,cuts=None,**k):
    """cam: kit.Cam in µm. S: dict P N a r heat emi. G: (grid nx,ny,nz,6), origin, step. ap = blur radius in px at full size of something at infinity relative to 1/focus (px·µm)"""
    w,h=int(cam.w*scale),int(cam.h*scale);q={**LOOK,**k};q['bmax']*=scale
    c=_Cam((C.c_float*9)(*cam.R.ravel()),(C.c_float*3)(*cam.eye),cam.f*scale,w,h,focus,ap*scale,near,far,*[q[a] for a in 'mu rim body lit spec gloss fres veil deep occ bmax floor'.split()],(C.c_float*3)(*((unit(q['key'])*np.array([1,1,-1]))@cam.R)),(C.c_float*3)(*q['kc']),q['kspec'],q['kgloss'],q['kdif'])
    g,o,st=G;g=np.ascontiguousarray(g,np.float32);gr=_Grid(*g.shape[:3],(C.c_float*3)(*o),st,g.ctypes.data)
    out=np.zeros((h,w,3),np.float32);al=np.zeros((h,w),np.float32);A=[np.ascontiguousarray(S['P'],np.float32),np.ascontiguousarray(S['N'],np.int8),np.ascontiguousarray(S['a'],np.float32),np.ascontiguousarray(S['r'],np.float32),np.ascontiguousarray(S['heat'],np.uint8),np.ascontiguousarray(S['emi'],np.float32),np.ascontiguousarray(pal,np.float32)]
    if cuts:      # far to near in slices: same picture, less memory
        E=[near,*sorted(cuts),far];tot=0
        for z0,z1 in list(zip(E[:-1],E[1:]))[::-1]:
            c.z0,c.z1=z0,z1;o=np.zeros_like(out);a=np.zeros_like(al);tot+=_l.render(C.byref(c),C.byref(gr),C.c_long(len(A[0])),*[_p(x) for x in A],_p(o),_p(a),None);out=out*a[...,None]+o
        return out,al,tot
    m=_l.render(C.byref(c),C.byref(gr),C.c_long(len(A[0])),*[_p(a) for a in A],_p(out),_p(al),None);return out,al,m
def lightgrid(P,col,lo,hi,step,soft=3.,reach=60.):
    """how light from glowing places spreads through the tissue: rgb and the direction it comes from. P (n,3), col (n,3) light"""
    from scipy.fft import rfftn,irfftn,next_fast_len as nf
    lo=np.asarray(lo,float);n=np.ceil((np.asarray(hi)-lo)/step).astype(int)+1;I=np.floor((P-lo)/step+.5).astype(int);ok=((I>=0)&(I<n)).all(1);I=I[ok];D=np.zeros((*n,3),np.float32);k=np.ravel_multi_index(I.T,n)
    for c in range(3):D[...,c]=np.bincount(k,col[ok,c],n.prod()).reshape(n)
    s=[nf(int(a*2)) for a in n];ax=[np.fft.fftfreq(m,1/m)*step for m in s];X,Y,Z=np.meshgrid(*ax,indexing='ij');r2=X*X+Y*Y+Z*Z;r=np.sqrt(r2)+1e-6;K=np.exp(-r/reach)/(r2+soft**2);out=np.zeros((*n,6),np.float32);F=[rfftn(D[...,c],s,workers=2) for c in range(3)];fk=rfftn(K.astype(np.float32),workers=2);cut=tuple(slice(0,m) for m in n)
    for c in range(3):out[...,c]=irfftn(F[c]*fk,s,workers=2)[cut]
    f=F[0]+F[1]+F[2]
    for c,q in enumerate((X,Y,Z)):out[...,3+c]=-irfftn(f*rfftn((K*q/r).astype(np.float32),workers=2),s,workers=2)[cut]
    return np.maximum(out,0) if 0 else np.concatenate([np.maximum(out[...,:3],0),out[...,3:]],-1),lo,step
def ramp(stops,n=256):
    """colour of 'heat' 0…1 : violet threads → gold knots. stops [(x,(r,g,b)),…] linear light"""
    x=np.linspace(0,1,n);return np.stack([np.interp(x,[s[0] for s in stops],[s[1][c] for s in stops]) for c in range(3)],1).astype(np.float32)
