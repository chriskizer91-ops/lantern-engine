"""one flight through Honeysuckle Hollow.  from kit import *  opens the place (about 6 s) with the way cleared.
   PATH in path.py is the only list of where the camera is. seconds are film time (0 = song 0:33.4)"""
import sys,os,time,json,hashlib
FL_=os.path.dirname(os.path.abspath(__file__));TERROR=os.path.realpath(FL_+'/../../..');HH=os.environ.get('FLIGHT_SET',TERROR+'/build/flight');os.environ.setdefault('HOLLOW',TERROR+'/places/ready/hollow');os.environ.setdefault('OUT',FL_+'/out');os.makedirs(FL_+'/out',exist_ok=True);sys.path.insert(0,HH+'/films/bitcrushed_terror');sys.path.insert(0,HH+'/engine')      # HH is made by prepare.sh
import numpy as np,cv2,math
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import wood as WD
import seg5
A=np.array
# ---------------------------------------------------------------- the way
class Way:
    """keys: (t, eye, look at, lens angle[, up[, soft seconds]]) -> smooth in place, speed and turning. never stops, never snaps"""
    def __init__(s,keys,soft=.55,hz=120,bank=.55):
        t=A([k[0] for k in keys],float);E=A([k[1] for k in keys],float);L=A([k[2] for k in keys],float);f=A([k[3] for k in keys],float);U=A([k[4] if len(k)>4 and k[4] is not None else (0,1.,0) for k in keys],float)
        s.a,s.b,s.hz=t[0],t[-1],hz;n=int((t[-1]-t[0])*hz)+1;s.t=t[0]+np.arange(n)/hz;g=lambda V:gaussian_filter1d(PchipInterpolator(t,V)(s.t),soft*hz,axis=0,mode='nearest')
        so=PchipInterpolator(t,A([k[5] if len(k)>5 else 1. for k in keys],float))(s.t)[:,None]      # 1 as soft as usual, .3 a tighter turn there
        def g2(V):a=g(V);b=gaussian_filter1d(PchipInterpolator(t,V)(s.t),soft*.35*hz,axis=0,mode='nearest');k=so if V.ndim>1 else so[:,0];return a*k+b*(1-k)
        s.E,s.L,s.f,s.U=g2(E),g2(L),g2(f),g2(U);d=s.L-s.E;s.D=d/np.linalg.norm(d,axis=1,keepdims=True);s.D=gaussian_filter1d(s.D,.18*hz,axis=0,mode='nearest');s.D/=np.linalg.norm(s.D,axis=1,keepdims=True)
        v=np.gradient(s.E,1/hz,axis=0);h=s.D.copy();h[:,1]=0;hn=np.linalg.norm(h,axis=1,keepdims=True);r=np.cross(h/(hn+1e-6),[0,1.,0]);turn=np.gradient(np.unwrap(np.arctan2(s.D[:,0],-s.D[:,2])),1/hz)*np.clip(hn[:,0]*1.6-.3,0,1);s.R=gaussian_filter1d(np.clip(-turn*bank*12,-16,16),.6*hz,mode='nearest');s.v=np.linalg.norm(v,axis=1)
    def at(s,T):
        x=min(max((T-s.a)*s.hz,0),len(s.t)-1.001);i=int(x);k=x-i;m=lambda V:V[i]*(1-k)+V[i+1]*k;return m(s.E),m(s.D),float(m(s.f)),m(s.U),float(m(s.R)),float(m(s.v))
# ---------------------------------------------------------------- the place, with the way cleared
SOFT={2,3,5,6,7,8,9,10,19,20,21,22,23,35,37,43}      # materials that count as plants: leaves, stalks, flowers, dew on them. never rock, bark, soil, caps, gills, crystals, water
def corridor(way,k=.34,lo=.028,hi=.11,t0=18.):
    """how much room the lens needs: close to its subject little, in open flight more"""
    m=way.t>=t0;E,L=way.E[m][::3],way.L[m][::3];r=np.clip(np.linalg.norm(L-E,axis=1)*k,lo,hi);q=E[:,1]<16;return [(tuple(e),float(b)) for e,b in zip(E[q],r[q])]+seg5.GAP
def open_place(C=(),name='way'):
    """the Hollow, no blocks, fish free, plants gone where C = [(place, radius)] needs room"""
    import ctypes as ct;old_D=WD.D;key=name+'_'+hashlib.md5(np.round(A([[*c,q] for c,q in C],np.float32),3).tobytes()).hexdigest()[:12] if len(C) else 'none'
    def hand(w,nv,P,N,Co,U,nf,I,mt,ns):
        if len(C):
            f=f'{FL_}/out/cut_{key}.npy';I_=np.ctypeslib.as_array(ct.cast(I,ct.POINTER(ct.c_uint32)),(nf,3))
            if os.path.exists(f):bad=np.load(f)
            else:
                from scipy.spatial import cKDTree;from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
                P_=np.ctypeslib.as_array(ct.cast(P,ct.POINTER(ct.c_float)),(nv,3));m_=np.ctypeslib.as_array(ct.cast(mt,ct.POINTER(ct.c_uint16)),(nf,));soft=np.isin(m_,list(SOFT));near=np.zeros(nv,bool);T=cKDTree(P_)
                for c,b in C:near[T.query_ball_point(c,b)]=True
                g=I_[soft];cm=coo_matrix((np.ones(len(g)*2,np.int8),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),shape=(nv,nv));k,l=connected_components(cm,directed=False);hit=np.zeros(k,bool);hit[l[near]]=True;bad=np.zeros(nf,bool);bad[soft]=hit[l[g[:,0]]];np.save(f,bad);print('cleared',int(bad.sum()),'of',int(soft.sum()),'plant faces',flush=True)
            I_[bad]=I_[bad][:,:1]
        return old_D.wood_scene(w,nv,P,N,Co,U,nf,I,mt,ns)
    class Stand:
        def __getattr__(s,k):return hand if k=='wood_scene' else getattr(old_D,k)
    WD.D=Stand();G={'__name__':'place','HH':HH}
    try:exec(open(HH+'/base.py').read(),G)
    finally:WD.D=old_D
    return G
_dirs=np.stack([np.cos(a)*np.cos(e)*A([1,0,0])[0:1].repeat(1) if 0 else A([math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e)]) for e in(-1.2,-.6,0,.6,1.2) for a in np.linspace(0,2*np.pi,10,endpoint=False)])
def room(w,way,t0=18.7,step=.1):
    """how close the lens comes to anything solid, and whether it flies through something"""
    T=np.arange(t0,way.b,step);out=[];pe=None
    for t in T:
        e,d,*_=way.at(t);o=w.probe(np.broadcast_to(e,_dirs.shape),_dirs);k=o[:,6]>0;q=np.where(k,o[:,6],9.);j=int(q.argmin());c=1. if pe is None else float(w.sees([pe],[e])[0]);out.append((round(float(t),2),round(float(q[j]),3),int(o[j,7]),c>.98));pe=e
    return out
def cam(way,T,near=.02,lens=0.,focus=None):
    e,d,f,u,r,v=way.at(T);return WD.look(e,e+d,f,up=u,roll=r,near=near,lens=lens,focus=focus)
