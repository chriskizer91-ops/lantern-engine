"""beads of dew, soft hairs with their own beads, pollen. python3 dew.py [coarse] → data/flower/dew.pkl"""
import sys,pickle,cv2,numpy as np,math;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H+'/scenes/flower'];D=H+'/data/flower'
import plant as p,grow as G
from plant import unit
from scipy.spatial import cKDTree
def tris(m,pick=None):
    f=m['f'] if pick is None else m['f'][pick];return np.concatenate([f[:,[0,1,2]],f[f[:,2]!=f[:,3]][:,[0,2,3]]])
def scatter(rng,v,T,n,w=None):
    """n points on the triangles, even by area (times w per triangle)"""
    a,b,c=v[T[:,0]],v[T[:,1]],v[T[:,2]];N=np.cross(b-a,c-a);A=np.linalg.norm(N,axis=1)/2;q=A*(1 if w is None else w);k=rng.choice(len(T),n,p=q/q.sum());r=np.sqrt(rng.random(n));s=rng.random(n);bar=np.stack([1-r,r*(1-s),r*s],1);return (a[k]*bar[:,:1]+b[k]*bar[:,1:2]+c[k]*bar[:,2:]),unit(N[k]),k,bar
def apart(P,R,gap=1.05):
    """keep the big ones, drop whatever would touch them"""
    o=np.argsort(-R);keep=[];t=cKDTree(P);dead=np.zeros(len(P),bool);Rm=R.max()
    for i in o:
        if dead[i]:continue
        keep.append(i);j=np.array(t.query_ball_point(P[i],(R[i]+Rm)*gap));d=np.linalg.norm(P[j]-P[i],axis=1);dead[j[(d<(R[i]+R[j])*gap)]]=True;dead[i]=True
    return np.array(keep)
_cap={};SPARK=[]
def cap(nu,nv,ang):
    """unit bead cut off where it meets the leaf (ang = angle between leaf and water, degrees), standing on z=0"""
    k=(nu,nv,ang)
    if k not in _cap:
        t=np.linspace(0,math.radians(ang),nv);a=np.linspace(0,2*np.pi,nu,endpoint=False);z=np.cos(t)-math.cos(math.radians(ang));r=np.sin(t);v=np.stack([r[:,None]*np.cos(a),r[:,None]*np.sin(a),np.repeat(z[:,None],nu,1)],-1);f=p.grid_faces(nv,nu,wrap=True,flip=True);_cap[k]=(v.reshape(-1,3),f)
    return _cap[k]
def beads(rng,P,N,R,ang=115,sag=.25,res=(28,14),sink=.03,along=None,stretch=None):
    """water beads at P on a skin with outward direction N"""
    V=[];F=[];n0=0;SPARK.append(np.concatenate([P-N*(math.cos(math.radians(ang))+sink)*R[:,None],R[:,None],N,np.full((len(P),1),math.cos(math.radians(ang)))],1))
    for i,(q,n,r) in enumerate(zip(P,N,R)):
        k=min(1.4,max(.36,(r/.22)**.5)) if res[0]>20 or r<.12 else 1.;c,f=cap(max(10,int(res[0]*k)),max(6,int(res[1]*k)),int(ang))
        t=unit(np.cross(n,[.3,.2,.9]))
        if along is not None and stretch[i]>1.01:t=unit(along[i]-n*(along[i]@n))
        b=np.cross(n,t);w=c.copy();el=1+rng.normal(0,.07)
        if along is not None and stretch[i]>1.01:el=stretch[i]**.5;w[:,1]+=.16*np.sin(w[:,0]*2.1+i)*(stretch[i]-1)
        w[:,0]*=el;w[:,1]/=el;w[:,2]*=1-.10*min(1,r/1.)+rng.normal(0,.03)
        v=w[:,:1]*t+w[:,1:2]*b+(w[:,2:]-sink)*n;g=np.array([0,0,-1.]);g=g-n*(g@n);v=v+g*(sag*min(1.4,r/.7))*(w[:,2:]**1.2);V.append(q+v*r);F.append(f+n0);n0+=len(c)
    return dict(v=np.concatenate(V),f=np.concatenate(F)) if V else None
def balls(P,R,sub=1,wet=True):
    if wet:SPARK.append(np.concatenate([P,R[:,None],np.zeros((len(P),3))+[0,0,1],np.full((len(P),1),-1.)],1))
    a=[(-1,0,G_:=1.618033988749895),(1,0,G_),(-1,0,-G_),(1,0,-G_),(0,G_,1),(0,G_,-1),(0,-G_,1),(0,-G_,-1),(G_,1,0),(-G_,1,0),(G_,-1,0),(-G_,-1,0)];v=unit(np.array(a,float));f=np.array([[1,4,0],[4,9,0],[4,5,9],[8,5,4],[1,8,4],[1,10,8],[10,3,8],[8,3,5],[3,2,5],[3,7,2],[3,10,7],[10,6,7],[6,11,7],[6,0,11],[6,1,0],[10,1,6],[11,0,9],[2,11,9],[5,2,9],[11,2,7]])
    for _ in range(sub):
        e={};V=v.tolist();g=[]
        def mid(i,j):
            k=(min(i,j),max(i,j))
            if k not in e:e[k]=len(V);V.append(unit((np.array(V[i])+V[j])/2).tolist())
            return e[k]
        for x,y,z in f:a_,b_,c_=mid(x,y),mid(y,z),mid(z,x);g+=[[x,a_,c_],[y,b_,a_],[z,c_,b_],[a_,b_,c_]]
        v=np.array(V);f=np.array(g)
    n=len(v);vv=(P[:,None]+R[:,None,None]*v[None]).reshape(-1,3);ff=(f[None]+np.arange(len(P))[:,None,None]*n).reshape(-1,3);return dict(v=vv,f=np.concatenate([ff,ff[:,2:]],1))
def hairs(rng,P,N,L,r=.009,seg=6,lean=.5):
    """soft curved hairs, four-sided"""
    n=len(P);t=np.linspace(0,1,seg);d=unit(N+rng.normal(0,.35,(n,3)));c=rng.normal(0,1,(n,3));c=unit(c-d*(c*d).sum(1,keepdims=True));C=P[:,None]+L[:,None,None]*(t[None,:,None]*d[:,None]+lean*(t[None,:,None]**2)*c[:,None]*.5);e1=c;e2=np.cross(d,c);rr=r*(1-.72*t)[None,:,None,None]*rng.uniform(.7,1.2,(n,1,1,1));a=np.arange(4)*np.pi/2;V=C[:,:,None]+rr*(np.cos(a)[None,None,:,None]*e1[:,None,None]+np.sin(a)[None,None,:,None]*e2[:,None,None]);F=[]
    b=p.grid_faces(seg,4,wrap=True);f=(b[None]+np.arange(n)[:,None,None]*seg*4).reshape(-1,4);return dict(v=V.reshape(-1,3),f=f),C[:,-1]
def main(coarse):
    P=pickle.load(open(D+('/plant_c.pkl' if coarse else '/plant.pkl'),'rb'));rng=np.random.default_rng(77);O={};w=[];tiny=[]
    # ---- the leaves: water does not like their wax, it stands up in beads
    for i,(name,m,r,rim,mids) in enumerate(P['leaf']):
        # very many tiny ones, few big ones; dry patches between; where a vein makes a furrow they have run together into long ones
        T=tris(m);n=11000 if i==0 else 3000;q,nn,k,b=scatter(rng,m['v'],T,n);up=G.A if i==0 else nn.mean(0);nn=nn*np.sign((nn@unit(up)))[:,None];uv=(m['uv'][T[k]]*b[...,None]).sum(1)
        R=(.055*(1-rng.random(n))**(-1/1.85)).clip(.05,1.3);f=(uv-.5)*100;patch=p.Waves(rng,15,42)(f[:,0],f[:,1]);fine_=p.Waves(rng,4,11)(f[:,0],f[:,1]);wet=patch+.45*fine_;keep=rng.random(n)<np.where(wet<-.48,.05,np.where(wet<-.20,.45,1.));R=np.where(wet<-.20,np.minimum(R,.16),R*np.clip(1+.5*wet,.8,1.6)).clip(.045,1.25)
        im=cv2.imread(f'{D}/maps/leaf{i}.png',-1)[::-1];V=cv2.GaussianBlur(im[...,2].astype(np.float32)/255,(0,0),3);gx,gy=cv2.Sobel(V,5,1,0),cv2.Sobel(V,5,0,1);J=[cv2.GaussianBlur(x,(0,0),9) for x in(gx*gx,gx*gy,gy*gy)];ij=np.clip((uv*im.shape[0]).astype(int),0,im.shape[0]-1);on=V[ij[:,1],ij[:,0]]>.42;th=.5*np.arctan2(2*J[1],J[0]-J[2])[ij[:,1],ij[:,0]]+np.pi/2
        e=(m['v'][T[k,1]]-m['v'][T[k,0]]);u1=m['uv'][T[k,1]]-m['uv'][T[k,0]];u2=m['uv'][T[k,2]]-m['uv'][T[k,0]];e2=(m['v'][T[k,2]]-m['v'][T[k,0]]);dt=u1[:,0]*u2[:,1]-u1[:,1]*u2[:,0];dt=np.where(np.abs(dt)<1e-12,1e-12,dt);du=(e*u2[:,1:]-e2*u1[:,1:])/dt[:,None];dv=(e2*u1[:,:1]-e*u2[:,:1])/dt[:,None];al=du*np.cos(th)[:,None]+dv*np.sin(th)[:,None]
        st=np.where(on&(wet>-.2),rng.uniform(1.8,3.4,n),1.);R=np.where(st>1,np.clip(R*1.5,.16,.42),R);q,nn,R,al,st=[x[keep] for x in(q,nn,R,al,st)];j=apart(q,R*np.where(st>1,st**.5*1.05,1.),1.08);w.append(beads(rng,q[j],nn[j],R[j],ang=118,sag=.32,along=al[j],stretch=st[j]));print(name,'beads',len(j),'big',(R[j]>.5).sum(),'long',(st[j]>1).sum())
        e=r['v'][::8];s=rng.choice(len(e),60 if i==0 else 24,replace=False);low=e[s];R=np.exp(rng.normal(np.log(.22),.5,len(s))).clip(.08,.7);w.append(balls(low+np.array([0,0,-.15])*R[:,None],R,3))       # along the rim
    # ---- petals: fine dew, denser near the tips
    for i,m in enumerate(P['corolla']):
        T=tris(m);S=m['s'][T].mean(1);dd=m['d'][T].mean(1);wt=np.clip((S-4)/14,.1,1);n=2600 if i<2 else 420;q,nn,k,b=scatter(rng,m['v'],T,n,wt)
        c=m['v'][T[:,0]]
        R=(np.exp(rng.normal(np.log(.055),.75,n)).clip(.014,.36) if i<2 else np.exp(rng.normal(np.log(.12),.5,n)).clip(.04,.42));sg=out_sign(m,T);nn=nn*sg;ok=np.linalg.norm(q-P['place'][0]['tip'],axis=1)>(2.7 if i==0 else 0);q,nn,R=q[ok],nn[ok],R[ok];j=apart(q,R,1.15);w.append(beads(rng,q[j],nn[j],R[j],ang=84,sag=.12,res=(20,9) if i<2 else (18,9)))
    # ---- buds, threads, vine
    for m in P['bud']:
        T=tris(m);q,nn,k,b=scatter(rng,m['v'],T,260);R=np.exp(rng.normal(np.log(.12),.5,len(q))).clip(.04,.4);j=apart(q,R,1.15);w.append(beads(rng,q[j],nn[j]*out_sign(m,T),R[j],ang=88,sag=.12,res=(18,9)))
    for i,m in enumerate(P['thread']):
        T=tris(m);q,nn,k,b=scatter(rng,m['v'],T,90);R=np.exp(rng.normal(np.log(.075),.45,len(q))).clip(.03,.21);j=apart(q,R,1.4);w.append(balls(q[j]-np.array([0,0,.25])*R[j][:,None],R[j],2))
    for nme,m in P['stem']:
        if nme in('vine','stalk'):T=tris(m);q,nn,k,b=scatter(rng,m['v'],T,900 if nme=='vine' else 60);R=np.exp(rng.normal(np.log(.12),.5,len(q))).clip(.04,.4);j=apart(q,R,1.2);w.append(beads(rng,q[j],nn[j]*out_sign(m,T),R[j],ang=100,sag=.25,res=(16,8)))
    # two threads of gossamer from the twig to the leaf, strung with the smallest beads
    dv=P['leaf'][0][2]['v'];hi=dv[dv[:,2].argmax()];lo=dv[dv[:,2].argmin()];tw=P['twig'];silk=[]
    for a_,b_,sagz in((tw[np.abs(tw[:,2]-58).argmin()]+[1.6,-1.5,0],hi,3.2),(tw[np.abs(tw[:,2]+44).argmin()]+[1.6,-1.5,0],lo,4.5),(tw[np.abs(tw[:,2]-30).argmin()]+[1.6,-1.5,0],dv[(dv@np.array([-1.,0,.35])).argmax()],1.5)):
        t=np.linspace(0,1,240);c=a_+(b_-a_)*t[:,None];c[:,2]-=sagz*4*t*(1-t);silk.append(p.tube_along(c,.006,4,False)[0]);L=np.linalg.norm(b_-a_);n=int(L/.42);u=np.sort(rng.random(n));q=np.stack([np.interp(u,t,c[:,i]) for i in range(3)],1);R=np.exp(rng.normal(np.log(.055),.42,n)).clip(.02,.15);j=apart(q,R,1.25);w.append(balls(q[j],R[j],2))
    O['silk']=p.merge(silk)
    O['water']=p.merge([dict(v=m['v'],f=m['f']) for m in w if m])
    # a few larger drops that have run together and hang from tips, threads and the lower rims
    big=[]
    for i,q in enumerate(P['place'][1:],1):
        if i!=1 and rng.random()<.7:big.append((q['tip']+[0,0,-.35],rng.uniform(.45,.85)))
    for a_ in P['anther']:
        if rng.random()<.22:k=a_['v'][a_['v'][:,2].argmin()];big.append((k+[0,0,-.10],rng.uniform(.22,.48)))
    for m in P['corolla'][2:]:
        k=np.where((m['d']<.05)&(m['s']>15))[0]
        for j in rng.choice(k,6,replace=False):big.append((m['v'][j]+[0,0,-.05],rng.uniform(.10,.34)))
    b_=[(q,r) for q,r in big if np.hypot(q[0]+.4,q[2]-.4)>5.5];w.append(balls(np.array([q for q,_ in b_]),np.array([r for _,r in b_]),3))
    # ---- hairs near the rims and on the outside of the two trumpets that are seen close
    h=[];tips=[]
    for i in(0,1):
        m=P['corolla'][i];T=tris(m);dd=m['d'][T].mean(1);S=m['s'][T].mean(1);wt=np.where(S>10,.18+3*np.exp(-dd/.12),.10);q,nn,k,b=scatter(rng,m['v'],T,5200,wt);nn=nn*out_sign(m,T);a,t=hairs(rng,q,nn,rng.uniform(.06,.24,len(q)),r=.0075);h.append(a);j=rng.random(len(t))<.16;tips.append((t[j],rng.uniform(.014,.040,j.sum())))
    for i,m in enumerate(P['thread'][:4]):
        T=tris(m);al=m['along'][T].mean(1);q,nn,k,b=scatter(rng,m['v'],T,900,np.clip(.85-al,.02,1));a,t=hairs(rng,q,nn*out_sign(m,T),rng.uniform(.10,.30,len(q)),r=.006);h.append(a)
    O['hair']=p.merge(h);O['hairdew']=balls(np.concatenate([t for t,_ in tips]),np.concatenate([r for _,r in tips]),2)
    # ---- pollen
    po=[]
    for i,m in enumerate(P['anther'][:25]):
        T=tris(m);q,nn,k,b=scatter(rng,m['v'],T,520 if i<10 else 300);R=rng.uniform(.026,.036,len(q));po.append(balls(q,R,1,False))
    for m in P['corolla'][:2]:
        T=tris(m);S=m['s'][T].mean(1);q,nn,k,b=scatter(rng,m['v'],T,60,np.clip((S-15)/8,0,1)+1e-6);po.append(balls(q+nn*out_sign(m,T)*.02,rng.uniform(.026,.036,len(q)),1,False))
    O['pollen']=p.merge(po);O['spark']=np.concatenate(SPARK);pickle.dump(O,open(D+('/dew_c.pkl' if coarse else '/dew.pkl'),'wb'),4);print({k:len(m['v']) if k!='spark' else len(m) for k,m in O.items()})
def out_sign(m,T):
    """are the triangles wound outwards? compare with the enclosed volume"""
    v=m['v'];c=v.mean(0);a,b,d=v[T[:,0]]-c,v[T[:,1]]-c,v[T[:,2]]-c;return np.sign((a*np.cross(b,d)).sum())
if __name__=='__main__':main('coarse' in sys.argv)
