"""a honeysuckle that grows, made of the Hollow's own leaves and flowers.  V=Vine(folder); v,f=V.grow(points,open,face)"""
import numpy as np,json,math
def comps(n,f):
    """which corners hang together"""
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    a=np.r_[f[:,0],f[:,1]];b=np.r_[f[:,1],f[:,2]];return cc(coo_matrix((np.ones(len(a)),(a,b)),(n,n)),directed=False)[1]
def onto(a,b):
    """the turn that brings direction a onto b"""
    a=np.asarray(a,float)/np.linalg.norm(a);b=np.asarray(b,float)/np.linalg.norm(b);v=np.cross(a,b);c=a@b
    if c<-.9999:return -np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
class Vine:
    def __init__(s,d):
        rd=lambda i,e,k:np.fromfile(f'{d}/m{i}.{e}',np.float32).reshape(-1,k);L=lambda i:(rd(i,'3p',3),rd(i,'3n',3),rd(i,'3c',3),rd(i,'2u',2),np.fromfile(f'{d}/m{i}.i',np.uint32).reshape(-1,3))
        # leaves: the finely made ones have 17 rows of 11
        v,n,c,u,f=L(8);k=comps(len(v),f);cnt=np.bincount(k);s.leaf=[]
        for j in np.nonzero(cnt==187)[0]:
            i=np.nonzero(k==j)[0];p=v[i].reshape(17,11,3);base=p[0].mean(0);tip=p[-1].mean(0);y=tip-base;l=np.linalg.norm(y);y/=l;x=p[8,10]-p[8,0];x-=y*(x@y);x/=np.linalg.norm(x);R=np.stack([x,y,np.cross(x,y)],1);mp=np.full(len(v),-1);mp[i]=np.arange(187);g=mp[f[k[f[:,0]]==j]];s.leaf.append((((v[i]-base)@R/l).astype(np.float32),n[i]@R,c[i],u[i],g))
        # the flower head
        o=np.array([-.125,1.192,.335]);ax=np.array([.035,1,.52]);ax/=np.linalg.norm(ax);s.head=[];R=onto(ax,(0,1,0))
        for i,m in((7,5),(9,7),(10,8)):
            v,n,c,u,f=L(i);k=comps(len(v),f);q=(v-o);far=np.zeros(k.max()+1);np.maximum.at(far,k,np.linalg.norm(q-ax*.05,axis=1));keep=far[k]<(.055 if i==7 else .19);low=np.zeros(k.max()+1)+9;np.minimum.at(low,k,q@ax);keep&=low[k]>-.03;mp=np.cumsum(keep)-1;g=f[keep[f].all(1)];s.head.append(((q[keep]@R.T).astype(np.float32),n[keep]@R.T,c[keep],u[keep],mp[g],m))
    def grow(s,P,open=1.,face=None,r=.0060,leaf=.085,gap=.062,seed=1,full=None,size=1.,first=.05):
        """P: the way the stem goes, root to tip (n,3). open: 0 a bud .. 1 a flower. face: which way the flower looks. full: 0..1 how grown each place is at least"""
        P=np.asarray(P,float);d=np.linalg.norm(np.diff(P,axis=0),axis=1);S=np.r_[0,np.cumsum(d)];T=S[-1]
        if T<.004:return None,None
        n=max(int(T/.0045),4);t=np.linspace(0,T,n+1);C=np.stack([np.interp(t,S,P[:,j]) for j in range(3)],1);tg=np.gradient(C,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;V,F,b=[],[],0;rng=np.random.default_rng(seed)
        def add(o,f):
            nonlocal b;V.append(o);F.append(f+b);b+=len(o)
        ref=np.array([.3,.1,1.]);X=np.zeros_like(C);x=np.cross(tg[0],ref);x/=np.linalg.norm(x)
        for i in range(len(C)):x=x-tg[i]*(x@tg[i]);x/=np.linalg.norm(x)+1e-9;X[i]=x
        Y=np.cross(tg,X);age=np.clip((T-t)/.55,0,1)
        for w in range(3):   # three strands wound round each other
            a=t*42+w*2.094;off=r*.62*(1-.35*(1-age))*np.clip((T-t)/.03,0,1)**.6;c=C+(X*np.cos(a)[:,None]+Y*np.sin(a)[:,None])*off[:,None];rr=(r*(.62 if w==0 else .46)*(.40+.60*age))*np.clip((T-t)/.02+.12,0,1);k=7;an=np.arange(k)/k*2*np.pi;o=np.zeros((len(C)*k,12),np.float32);nr=np.cos(an)[None,:,None]*X[:,None]+np.sin(an)[None,:,None]*Y[:,None];o[:,:3]=(c[:,None]+nr*rr[:,None,None]).reshape(-1,3);o[:,3:6]=nr.reshape(-1,3);col=np.array([.17,.055,.028])*age[:,None]+np.array([.16,.30,.040])*(1-age[:,None]);o[:,6:9]=np.repeat(col*(1+.25*np.sin(t*300+w))[:,None],k,0);o[:,11]=105
            i=np.arange(len(C)-1)[:,None]*k+np.arange(k)[None];j=np.arange(len(C)-1)[:,None]*k+(np.arange(k)[None]+1)%k;add(o,np.concatenate([np.stack([i,j,i+k],-1).reshape(-1,3),np.stack([j,j+k,i+k],-1).reshape(-1,3)]))
        q=first;m=0
        while q<T-.012:
            i=min(int(q/T*n),n);g=min((T-q)/.20,1.);g=g*g*(3-2*g);az=m*1.85+.4
            for sd in(0,math.pi):
                a=az+sd+rng.uniform(-.25,.25);out=X[i]*math.cos(a)+Y[i]*math.sin(a);y=out*(.45+.55*g)+tg[i]*(1.15-.75*g)+np.array([0,-.10*g,0]);y/=np.linalg.norm(y);up=tg[i]-y*(tg[i]@y);up/=np.linalg.norm(up)+1e-9;up=up*.6+np.array([0,.7,0]);up-=y*(up@y);up/=np.linalg.norm(up)+1e-9;R=np.stack([np.cross(y,up),y,up],1);v,nn,c,u,f=s.leaf[rng.integers(len(s.leaf))];l=leaf*size*(.75+.5*rng.random())*max(g,.03);o=np.zeros((len(v),12),np.float32);o[:,:3]=(v*l)@R.T+C[i]+out*r;o[:,3:6]=nn@R.T;o[:,6:9]=c*(.85+.35*(1-g));o[:,9:11]=u;o[:,11]=106;add(o,f)
            q+=gap*(.8+.4*rng.random());m+=1
        if open>0:
            fc=tg[-1] if face is None else np.asarray(face,float);R=onto((0,1,0),fc);sq=.16+.84*min(max((open-.25)/.75,0),1)**.8;ln=.25+.75*min(open/.6,1)
            for v,nn,c,u,f,mm in s.head:o=np.zeros((len(v),12),np.float32);w=v*np.array([sq,1,sq])*ln*size;o[:,:3]=w@R.T+C[-1];nq=nn/np.array([sq,1,sq]);nq/=np.linalg.norm(nq,axis=1,keepdims=True)+1e-9;o[:,3:6]=nq@R.T;o[:,6:9]=c;o[:,9:11]=u;o[:,11]=100+mm;add(o,f)
        return np.concatenate(V).astype(np.float32),np.concatenate(F).astype(np.uint32)
