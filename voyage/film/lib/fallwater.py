"""lib/fallwater.cpp from python: Fall(…).draw(P,x,z,cam0,cam1,T,…) lays falling water and wet air over a painted picture"""
import os,ctypes as ct,numpy as np,cv2,subprocess
_H=os.path.dirname(os.path.abspath(__file__));_S,_O=_H+'/fallwater.cpp',_H+'/castbuild/libfallwater.so'
if not os.path.exists(_O) or os.path.getmtime(_O)<os.path.getmtime(_S):
    subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-shared','-fPIC','-pthread','-o',_O+'.new%d'%os.getpid(),_S]);os.replace(_O+'.new%d'%os.getpid(),_O)
L=ct.CDLL(_O);F=ct.c_float;I=ct.c_int
class Par(ct.Structure):_fields_=[(k,F) for k in('T','slow','shut','lip','x0','x1','dens')]+[(k,F*3) for k in('S','sunc','amb','deep')]+[(k,F) for k in('gx0','gy0','gz0','gh')]+[('gn',I*3)]+[(k,F) for k in('kx0','ky0','kh')]+[('kn',I*2),('kz',F),('th0',F),('dth',F),('nh',I),('vh',F),('threads',I)]+[(k,F) for k in('lod','spray','edge','seed')]
class Mist(ct.Structure):_fields_=[(k,F) for k in('base','hb','veil','air','wake','bow')]+[('sun',F*3),('amb',F*3),('T',F),('K',I),('w',I),('h',I)]
assert L.fall_par()==ct.sizeof(Par) and L.fall_mistsize()==ct.sizeof(Mist)
p=lambda a:a.ctypes.data_as(ct.c_void_p);f32=lambda a:np.ascontiguousarray(a,np.float32)
class Fall:
    def __init__(s,**k):
        s.p=Par();q=s.p;q.slow=.6;q.shut=1/60;q.lip=15.;q.x0=-15.;q.x1=58.;q.dens=1.;q.gx0=-16.;q.gy0=-.6;q.gz0=-1.9;q.gh=.095;q.gn[:]=[800,116,52];q.lod=1.;q.spray=1.;q.edge=1.05;q.seed=1.;q.kz=.3;q.kh=.1;q.kn[:]=[90,110];q.threads=min(4,os.cpu_count());s.set(**k)
    def set(s,**k):
        for a,v in k.items():
            if hasattr(v,'__len__'):getattr(s.p,a)[:]=list(v)
            else:setattr(s.p,a,v)
    def hand(s,T,xyzw):s.h=f32(xyzw);s.p.th0=T[0];s.p.dth=T[1]-T[0];s.p.nh=len(T)
    def shadow(s,w,at):
        """what stands between the sun and the water, near `at`"""
        q=s.p;q.kx0=round(at[0]/q.kh)*q.kh-3.;q.ky0=0.;n,m=q.kn;x,y=np.meshgrid(q.kx0+np.arange(n)*q.kh,q.ky0+np.arange(m)*q.kh);A=np.stack([x,y,np.full_like(x,q.kz)],-1).reshape(-1,3);S=np.array(q.S[:]);v=(w.sees(A,A+S*60)>.999).reshape(m,n).astype(np.float32);v[0]=v[-1]=1;v[:,0]=v[:,-1]=1;s.sh=f32(cv2.GaussianBlur(v,(0,0),.8))
    def draw(s,P,x,z,c0,c1,T,M,her=None,K=30,far=70.):
        """x,z the place without her (picture, distances). her=(picture, distances (0 where she is not), how much of each dot she covers)"""
        q=s.p;q.T=T;H,W=z.shape;c0=f32(c0);c1=f32(c1);z=f32(z);n=int(np.prod(q.gn[:]));tau=np.zeros(n,np.float32);ta=np.zeros(n,np.float32);E=lambda:[np.zeros((H,W,3),np.float32),np.zeros((H,W),np.float32),np.zeros((H,W),np.float32)];rgb,al,zw=E();r2,a2,z2=E();hz=f32(her[1]) if her else np.zeros((H,W),np.float32)
        s.count=L.fall_render(W,H,p(c0),p(c1),ct.byref(q),p(s.h),p(z),p(hz),p(s.sh),p(rgb),p(al),p(zw),p(r2),p(a2),p(z2),p(tau),p(ta));bg=np.ones((H,W,3),np.float32);L.fall_behind(W,H,p(c0),ct.byref(q),p(tau),p(ta),p(z),p(bg))
        m=Mist();[setattr(m,k,v) if not hasattr(v,'__len__') else getattr(m,k).__setitem__(slice(None),list(v)) for k,v in M.items()];m.T=T;m.K=K;m.w=200;m.h=round(200*H/W);e=(far*(np.arange(K+1)/K)**2.2).astype(np.float32);d=P.rays(c0,m.w,m.h);iy,ix=np.indices((m.h,m.w));j=(52.9829189*((ix*.06711056+iy*.00583715)%1))%1;tm=f32(e[:-1][:,None,None]+(e[1:]-e[:-1])[:,None,None]*(.2+.6*j));A=c0[:3]+d[None]*tm[...,None];B=A+np.float32(q.S[:])*90
        v=(P.w.sees(A.reshape(-1,3),B.reshape(-1,3))>.999).astype(np.float32).reshape(tm.shape);v=f32(np.stack([cv2.GaussianBlur(a,(0,0),.9) for a in v]));x=f32(x).copy()
        go=lambda x,z,rgb,al,zw,bg:L.fall_mist(W,H,p(c0),ct.byref(q),ct.byref(m),p(s.h),p(e),p(tm),p(v),p(tau),p(z),p(rgb),p(al),p(zw),bg,p(x))
        go(x,z,rgb,al,zw,p(bg));s.al=al
        if her:
            y=f32(her[0]).copy();hz=np.where(hz>0,hz,1e3).astype(np.float32);go(y,hz,r2,a2,z2,None);k=her[2][...,None];x=x*(1-k)+y*k
        return x
