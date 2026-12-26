"""him, with three things added for "8-bit Evasion" (terror.py itself is not touched): single claws that can be lifted and slapped down one after another, eyelids with fur on them, and whole-body turns (lying, rolling, floating on his back).
   him=Real8(); v,f=him.pose(P,claws=[six angles]);  P=whole(P,pitch,roll)"""
from terror import *
from terror import _cones,_onto
import terror as _T
class Real8(_T.Real):
    def __init__(s,**k):
        super().__init__(**k);sk=(np.abs(s.V[:,6:9]-A([.024,.016,.022],np.float32)).max(1)<1e-4)&(s.V[:,11]==15);s.V[sk,9]=1.;s.V[sk,6:9]*=.55;s.V0=s.V.copy();n=len(s.V);s.cl=[]
        r0=limbs(s.P0);q=0
        for i,(p,_,w_,sd) in enumerate(r0):
            d=p[2]-p[1];d/=np.linalg.norm(d)+1e-9
            for j in range(3):
                a=n-1200+q*100;s.cl.append((w_,sd,j,slice(a,a+100),p[2].copy(),d.copy()));q+=1
        r=np.random.default_rng(12);m=420;s.lid=(r.random((2,m)),r.random((2,m)),r.normal(size=(2,m,3)))
    def pose(s,P,claws=None,long=1.,**k):
        """claws: how far each of the six hand claws is lifted, left hand then right hand (0 down, 1 straight up) · long: longer claws, to count them from far away"""
        s.V=s.V0
        if claws is not None or long!=1.:
            s.V=s.V0.copy();c=list(claws) if claws is not None else [0]*6;i=0
            for w_,sd,j,sl,o,d in s.cl:
                if w_!='arm':continue
                a=c[i]*1.35;i+=1;x=np.cross(d,[0,1,0]);x/=np.linalg.norm(x)+1e-9;K=A([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]);R=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*(K@K);v=s.V[sl];v[:,:3]=((v[:,:3]-o)*long)@R.T+o;v[:,3:6]=v[:,3:6]@R.T;s.V[sl]=v
        v,f=super().pose(P,**k);s.V=s.V0;op=k.get('lid');op=P.open if op is None else op
        if op<.97:
            V,F,b=[v],[f],len(v)
            for j,E in enumerate(EYE):
                for up,a in((1,1.37),(-1,.70)):
                    sh=(1-op)*a;lim=np.pi*.5-sh*np.pi*.5;u,w,rn=s.lid[0][j],s.lid[1][j],s.lid[2][j];th=lim+(np.pi*.60-lim)*u;an=-np.pi/2+np.pi*w;p=np.stack([np.sin(an),up*np.sin(th)*np.cos(an),np.cos(th)*np.cos(an)],-1);n=p@P.B.T;q=p@P.B.T*ER*1.04+P.body(E);d=n*.35+A([0,up*.9,.0])@P.B.T+rn*.16;d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,rn+.01);sd/=np.linalg.norm(sd,axis=1,keepdims=True);m=len(q);o,g=_cones(q,d,sd,.006+.004*w,np.full(m,.00055),np.tile(A([0,-.2*up,0]),(m,1)),np.tile(A([.020,.014,.020]),(m,1)),np.tile(A([.10,.065,.07]),(m,1)),.32,15);o=o.astype(np.float32);o[:,3:6]=o[:,3:6]@(P.R.T/P.size);o[:,:3]=P.out(o[:,:3]);V.append(o);F.append(g+b);b+=len(o)
            v,f=np.concatenate(V),np.concatenate(F).astype(np.uint32)
        return v,f
def whole(P,pitch=0.,roll=0.,pivot=(0,.13,0)):
    """turn all of him about his middle: pitch −1.57 lies on his back, +1.57 on his nose; roll tips him sideways"""
    if pitch or roll:
        R=rot(P.yaw,pitch,roll)*P.size;q=A(pivot,float);P.at=P.at+P.R@q-R@q;P.R=R
    return P
