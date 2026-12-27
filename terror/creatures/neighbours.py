"""who else lives in the pine woods: the fox cub with her eyes open (or only her head), the brown water bird that bows, the snail. Everything stands at the origin and is put in its place with moved()."""
import sys,numpy as np
sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
import pine as PN
from cub import Cub,HEAD
from terror import _ball
from things8 import join,moved
A=np.array
def ss_(a,b,x):k=np.clip((x-a)/(b-a),0,1);return k*k*(3-2*k)
def rot(y,x=0.,z=0.):
    c,s=np.cos,np.sin;return A([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@A([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])@A([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])
def fox_eyes(gaze=(0,0),r=.0185,shine=.10):
    """amber, with a dark rim. gaze -1..1"""
    o=[]
    for e in(A([-.1150,.1330,.1190]),A([-.0465,.1310,.1115])):
        def col(p):
            q=np.linalg.norm(np.stack([p[:,0]-gaze[0]*.35,p[:,1]-gaze[1]*.3],1),axis=1);k=np.zeros((len(p),3));k[:]=(.50,.20,.022);k[q<.60]=(.62,.30,.04);k[q>.80]=(.030,.014,.008);k[q<.47]=(.004,.003,.003);k[p[:,2]<0]=(.03,.015,.01);k[np.linalg.norm(p-A([-.28,.42,.86]),axis=1)<.17]=(.95,.95,.9);return k
        v,f=_ball(e,r,col,shine,0,40);o.append((v.astype(np.float32),f))
    return join(o)
def fox(cub,at,yaw=0.,size=1.,awake=True,only=None,nod=0.,gaze=(0,0),breath=.3,ear=0.,shine=.10,**k):
    """the cub, curled up. awake: eyes open. only='head': just her head, for behind a fern or a tuft"""
    v,f=cub.pose(A([0.,0,0]),0.,breath=breath,nod=nod,ear=ear,**k);keep=np.ones(len(cub.L),bool)
    if awake:keep&=cub.L!=9
    if only=='head':keep&=np.isin(cub.L,(2,3,4,5,6,7,9,10))
    L=[(v,f[keep[f].all(1)])]
    if awake:
        e,g=fox_eyes(gaze,shine=shine);R=rot(0,nod);e=e.copy();e[:,:3]=(e[:,:3]-HEAD)@R.T+HEAD+A([0,.004*breath,0]);e[:,3:6]=e[:,3:6]@R.T;L.append((e,g))
    return moved(join(L),at,rot(yaw),size)
class Small:
    """things cut out of a wood, standing alone: Small('B').take('dipper')"""
    def __init__(s,wood='B'):s.d,s.J,s.P,s.N,s.C,s.U,s.R,s.I,s.p=PN.raw(wood)
    def take(s,name,k=0,bare=None):
        i,q=[(i,q) for i,q in enumerate(s.J['list']) if q['piece']==name][k];a,e=q['first'],q['first']+q['count'];o=np.zeros((e-a,12),np.float32);r=rot(-q['turn']);o[:,:3]=(s.P[a:e]-[q['x'],q['y'],q['z']])@r.T;o[:,3:6]=s.N[a:e]@r.T;o[:,6:9]=s.C[a:e];o[:,9]=.6;return o,(s.I[s.p==i]-a).astype(np.uint32)
def bow(vf,k,at,yaw=0.,size=1.):
    """the water bird bows: k 0..1, its feet stay where they are"""
    o=vf[0].copy();a=k*ss_(.035,.075,o[:,1]);r=o[:,:3]-A([.0,.045,0]);c,s=np.cos(a),np.sin(a);o[:,0]=r[:,0]*c-r[:,1]*s;o[:,1]=r[:,0]*s+r[:,1]*c+.045-.012*a;n=o[:,3:6].copy();o[:,3]=n[:,0]*c-n[:,1]*s;o[:,4]=n[:,0]*s+n[:,1]*c;return moved((o,vf[1]),at,rot(yaw),size)
