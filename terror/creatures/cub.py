"""the fox cub, asleep, curled up, 42 cm from nose to rump. the shape comes from his own pine wood (the piece called "kit"); here it gets fur, ears, eyelids, breath, and can be moved.
   c=Cub(); v,f=c.pose(at,yaw,breath=0..1,...)   for Wood.thing"""
import sys,os,json,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../engine']
import numpy as np
from terror import _cones,_ball,rot
A=np.array;FURK,EYEK,PLAINK=15,16,0
def _parts():
    from pine import raw
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    f=HERE+'/cub.npz'
    if os.path.exists(f):z=np.load(f);return z['V'].astype(np.float64),z['N'].astype(np.float64),z['C'].astype(np.float64),z['F'],z['L']
    d,J,P,N,C,U,R,I,pc=raw('A');i,q=[(i,q) for i,q in enumerate(J['list']) if q['piece']=='kit'][0];a,b=q['first'],q['first']+q['count'];V=(P[a:b]-[q['x'],q['y'],q['z']])@rot(-q['turn']).T/q['scale'];N=N[a:b]@rot(-q['turn']).T;C=C[a:b];F=(I[pc==i]-a).astype(np.int64)
    key=np.unique(np.round(V*5e4).astype(int),axis=0,return_inverse=True)[1].ravel();n=key.max()+1;G=key[F];g=coo_matrix((np.ones(len(G)*2),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),shape=(n,n));k,l=connected_components(g,directed=False);lab=l[key];n=np.bincount(lab);out=np.full(len(V),-1)
    nm={}
    for c in np.flatnonzero(n>20):
        m=lab==c;x=V[m];s=n[c];r=C[m].mean(0);ext=np.ptp(x,0)
        w='nose' if r.max()<.1 else 'brow' if s==52 else 'cheek' if s==172 else 'muzzle' if s==222 else 'bridge' if s==122 else 'tail' if s==182 else 'head' if x[:,1].max()>.18 and ext[0]<.2 and x[:,0].mean()<-.05 else 'body' if ext[0]>.3 else 'haunch';nm.setdefault(w,[]).append(c);out[m]=PART.index(w)
    k=out>=0;m=k[F].all(1);idx=np.cumsum(k)-1;np.savez_compressed(f,V=V[k].astype(np.float32),N=N[k].astype(np.float32),C=C[k].astype(np.float32),F=idx[F[m]].astype(np.int32),L=out[k].astype(np.int8));print({a:len(b) for a,b in nm.items()});return _parts()
PART=['body','haunch','head','cheek','muzzle','bridge','nose','brow','tail']
HEAD=A([-.086,.122,.062])      # the middle of the head
class Cub:
    def __init__(s,hairs=42000,seed=3):
        V,N,C,F,L=_parts();r=np.random.default_rng(seed);s.v0=[];s.f0=[];s.root=[];s.part=[];s.b=0
        N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9);FC=V[F].mean(1)
        o=np.zeros((len(V),12),np.float32);o[:,:3]=V-N*.0015;o[:,3:6]=N;o[:,6:9]=C*A([.55,.55,.6]);o[:,9]=.6;nose=L==6;o[nose,6:9]=[.012,.010,.012];o[nose,9]=.16;o[nose,:3]=V[nose];s._add(o,F,V,L)
        ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);ar=ar*np.where(np.isin(L[F[:,0]],(2,3,4,5,7)),2.2,1.)*(L[F[:,0]]!=6);k=r.choice(len(F),hairs,p=ar/ar.sum());b=r.dirichlet([1,1,1],hairs);p=(V[F[k]]*b[:,:,None]).sum(1);nm=(N[F[k]]*b[:,:,None]).sum(1);nm/=np.linalg.norm(nm,axis=1,keepdims=True)+1e-9;c=(C[F[k]]*b[:,:,None]).sum(1);l=L[F[k,0]]
        # hairs that would grow inside another part stay out
        keep=np.ones(hairs,bool);from scipy.spatial import cKDTree
        for q in range(9):
            m=L==q
            if q in(6,7):continue
            t=cKDTree(V[m]);nv=N[m];d,i=t.query(p+nm*.004);inn=((p+nm*.004-V[m][i])*nv[i]).sum(1)<-.003;keep&=~(inn&(l!=q)&(d<.05))
        eye=np.zeros(hairs,bool)
        for e in s.lids():eye|=np.min(np.linalg.norm(p[:,None]-e[None],axis=2),axis=1)<.0035
        keep&=~eye;p,nm,c,l=p[keep],nm[keep],c[keep],l[keep];n=len(p)
        long=A([.017,.019,.010,.013,.005,.0045,.0,.006,.024])[l]*(.7+.6*r.random(n));face=np.isin(l,(4,5));back=A([.55,.05,-.25]);d=nm.copy()
        comb=np.where((np.isin(l,(2,3,4,5,7)))[:,None],(p-A([-.09,.105,.175]))/.09,back)       # the face is combed away from the nose, the body toward the rump
        t=l==8
        if t.any():
            m=L==8;an=np.arctan2(p[t][:,0]*.8,p[t][:,2]);comb[t]=np.stack([-np.cos(an),np.zeros(t.sum()),np.sin(an)],1)*A([1,1,1])   # the tail's hair runs round to its tip
        comb=comb-nm*(comb*nm).sum(1,keepdims=True);comb/=np.linalg.norm(comb,axis=1,keepdims=True)+1e-6;d=nm*.55+comb*.85+r.normal(size=(n,3))*.16;d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,r.normal(size=(n,3)));sd/=np.linalg.norm(sd,axis=1,keepdims=True)
        w=r.random(n)[:,None];col=c*A([.60,.62,.7])*(.75+.5*w);tip=np.clip(c*A([1.25,1.55,1.7])+A([.05,.035,.02])*w,0,.92);dark=(l==0)|(l==1);tip=np.where((dark&(r.random(n)<.12))[:,None],c*.35,tip)
        g,ff=_cones(p,d,sd,long,.00055+.00035*r.random(n),nm*-.35+A([0,-.12,0])+r.normal(size=(n,3))*.12,col,tip,.42,FURK);s._add(g,ff,np.repeat(p,len(g)//n,0),np.repeat(l,len(g)//n))
        s.ears(r);s.eyes_(r);s.whisk(r)
        s.V=np.concatenate(s.v0);s.F=np.concatenate(s.f0).astype(np.uint32);s.R=np.concatenate(s.root).astype(np.float64);s.L=np.concatenate(s.part)
        # how much each root belongs to the head, softly, so the neck does not tear
        s.hw=1/(1+np.exp((np.linalg.norm((s.R-HEAD)/A([1.,1.,1.]),axis=1)-.098)/.006));s.hw=np.where(np.isin(s.L,(0,1,8)),0.,np.where(np.isin(s.L,(2,3,4,5,6,7,9,10)),1.,s.hw))
    def _add(s,o,f,root,l):s.v0.append(np.asarray(o,np.float32));s.f0.append(np.asarray(f)+s.b);s.root.append(root);s.part.append(np.broadcast_to(l,len(o)).copy());s.b+=len(o)
    def lids(s):
        """two sleeping eyes: arcs of lashes, one each side of the bridge"""
        o=[]
        for c,sg in((A([-.1165,.1335,.1335]),-1),(A([-.0455,.1315,.1255]),1)):
            u=np.linspace(-1,1,26);x=c+np.stack([u*.0185,-.0075*(1-u*u)+.001*sg*u,.004*(1-u*u)-.006*np.abs(u)**2],1);o.append(x)
        return o
    def eyes_(s,r):
        for e in s.lids():
            tg=np.gradient(e,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);out=A([0,.1,1.]);e=e+out*.0075
            k=np.repeat(np.arange(len(e)),7);p=e[k]+r.normal(size=(len(k),3))*.0006;d=A([0,-.55,.75])+tg[k]*(np.linspace(-1,1,len(e))[k][:,None])*.8+r.normal(size=(len(k),3))*.12;d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,r.normal(size=d.shape));sd/=np.linalg.norm(sd,axis=1,keepdims=True);n=len(p);g,f=_cones(p,d,sd,np.full(n,.0075),np.full(n,.00075),np.tile(A([0,.5,.1]),(n,1)),np.tile(A([.010,.007,.007]),(n,1)),np.tile(A([.02,.012,.01]),(n,1)),.3,FURK);s._add(g,f,np.repeat(p,len(g)//n,0),9)
            m=len(e);an=np.arange(6)/6*2*np.pi;pts=np.concatenate([e+(np.cos(q)*A([0,1,0])+np.sin(q)*A([0,0,1]))*.0017*np.clip(np.minimum(np.linspace(0,1,m),np.linspace(1,0,m))*8,.15,1)[:,None] for q in an]);nr=np.concatenate([np.tile(np.cos(q)*A([0,1,0])+np.sin(q)*A([0,0,1]),(m,1)) for q in an]);g=np.zeros((len(pts),12),np.float32);g[:,:3]=pts;g[:,3:6]=nr;g[:,6:9]=[.012,.008,.008];g[:,9]=.35;i=np.arange(m-1);f=np.concatenate([np.concatenate([np.stack([j*m+i,j*m+i+1,(j+1)%6*m+i],1),np.stack([j*m+i+1,(j+1)%6*m+i+1,(j+1)%6*m+i],1)]) for j in range(6)]);s._add(g,f,pts,9)
    def ears(s,r):
        for base,tip,sd_ in((A([-.139,.166,.050]),A([-.158,.246,.052]),-1),(A([-.052,.172,.036]),A([-.030,.250,.034]),1)):
            ax=tip-base;h=np.linalg.norm(ax);ax/=h;fw=A([-.12*sd_*0,.10,1.]);fw=fw-ax*(fw@ax);fw/=np.linalg.norm(fw);x=np.cross(ax,fw);nu,nv=15,13;u=np.linspace(-1,1,nu);v=np.linspace(0,1,nv);UU,VV=np.meshgrid(u,v);w=.034*(1-VV**1.7)*(1+.25*np.sin(VV*3.1));P=base+ax*(VV*h)[...,None]+x*(UU*w)[...,None]+fw*((UU**2*w*.62)-.012*np.sin(VV*3.14)-.004)[...,None];P=P.reshape(-1,3);i=np.arange((nv-1)*nu).reshape(nv-1,nu)[:,:-1].ravel();F=np.concatenate([np.stack([i,i+1,i+nu],1),np.stack([i+1,i+nu+1,i+nu],1)]);Nn=np.zeros_like(P)
            fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);[np.add.at(Nn,F[:,k],fn) for k in range(3)];Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-12;Nn*=np.sign((Nn@fw).mean())
            for side,cc in((1,A([.62,.36,.24])),(-1,A([.50,.11,.025]))):
                o=np.zeros((len(P),12),np.float32);o[:,:3]=P+Nn*side*.0012;o[:,3:6]=Nn*side;dk=np.clip((VV.ravel()-.62)/.3,0,1)[:,None];o[:,6:9]=cc*(1-dk*(.95 if side<0 else .55));o[:,9]=.7;s._add(o,F,P,10)
                n=2600 if side<0 else 1500;k=r.integers(0,len(F),n);b=r.dirichlet([1,1,1],n);p=(P[F[k]]*b[:,:,None]).sum(1);nn=(Nn[F[k]]*b[:,:,None]).sum(1)*side;vv=((p-base)@ax/h);uu=np.abs((p-base)@x)/(.034*(1-np.clip(vv,0,1)**1.7)+1e-4);d=nn*.45+ax*.75+(x*np.sign((p-base)@x)[:,None])*.25+r.normal(size=(n,3))*.18;d/=np.linalg.norm(d,axis=1,keepdims=True);q=np.cross(d,r.normal(size=(n,3)));q/=np.linalg.norm(q,axis=1,keepdims=True);dk=np.clip((vv-.55)/.3,0,1)[:,None]
                c=(A([.45,.09,.02]) if side<0 else A([.75,.62,.48]))*(1-dk*(.96 if side<0 else .35));L=(.008 if side<0 else .013*np.clip(1.1-vv,.25,1)+.003)*(.7+.6*r.random(n));g,f=_cones(p,d,q,L,np.full(n,.00055),nn*-.2,c,np.clip(c*1.5,0,.95),.45,FURK);s._add(g,f,np.repeat(p,len(g)//n,0),10)
    def whisk(s,r):
        n=16;sg=np.repeat([-1,1],n//2);p=A([-.083,.108,.158])+np.stack([sg*(.018+.008*r.random(n)),-.006+.012*r.random(n),-.004*np.ones(n)],1);d=np.stack([sg*.9,.05+.35*(r.random(n)-.5),.35*np.ones(n)],1);d/=np.linalg.norm(d,axis=1,keepdims=True);q=np.cross(d,A([0,1.,0]));q/=np.linalg.norm(q,axis=1,keepdims=True);g,f=_cones(p,d,q,.045+.02*r.random(n),np.full(n,.00034),np.tile(A([0,-.35,-.1]),(n,1)),np.tile(A([.55,.5,.45]),(n,1)),np.tile(A([.9,.88,.85]),(n,1)),.3,FURK,4,8);s._add(g,f,np.repeat(p,len(g)//n,0),4)
    def pose(s,at,yaw=0.,breath=0.,ear=0.,squash=1.,lean=0.,roll=0.,nod=0.,size=1.,tail=0.,ruffle=0.,R=None,pivot=(0,.09,0)):
        """breath 0 out, 1 in · ear: a twitch, -1..1 · squash: 1 normal, less = pressed flat · lean, roll: tips it over (radians) · nod: chin up or down · tail: sways · ruffle: how much the wind lifts the fur"""
        X=s.V[:,:3].astype(np.float64);N=s.V[:,3:6].astype(np.float64);Q=s.R.copy();k=breath
        c=A([.05,.0,-.02]);w=np.exp(-(((Q-A([.06,.10,-.03]))/A([.15,.11,.11]))**2).sum(1));grow=1+k*w[:,None]*A([.035,.085,.055]);D=(Q-c)*(grow-1);lift=.004*k
        H=s.hw[:,None];Rh=rot(0,nod,0);X=X+D;X=X*(1-H)+((X-HEAD)@Rh.T+HEAD+A([0,lift,0]))*H;N=N*(1-H)+(N@Rh.T)*H
        if ear:
            for side in(-1,1):
                m=(s.L==10)&((s.R[:,0]<-.095) if side<0 else (s.R[:,0]>=-.095));b=A([-.139,.166,.050]) if side<0 else A([-.052,.172,.036]);e=rot(0,0,ear*.35*(1 if side<0 else .35));X[m]=(X[m]-b)@e.T+b;N[m]=N[m]@e.T
        if tail:m=np.clip((-Q[:,0]-.02)/.15,0,1)*np.isin(s.L,(8,));X[:,1]+=m*tail
        if ruffle:X+=(X-Q)*ruffle*.35*np.clip(np.linalg.norm(X-Q,axis=1)/.01,0,1)[:,None]*A([.2,1.,.2])
        S=A([1+(1-squash)*.45,squash,1+(1-squash)*.45]);X=X*S;M=rot(yaw)@rot(0,lean,roll) if R is None else R;pv=A(pivot,float);o=s.V.copy();o[:,:3]=((X-pv)@M.T+pv)*size+A(at,float);N=N@M.T;o[:,3:6]=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9);return o,s.F
