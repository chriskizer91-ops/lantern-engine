"""The honeysuckle (Lonicera flava), grown from numbers. Unit: millimetre. Every part is a dict(v, f, uv, attributes…) in numpy.
   A trumpet is one skin: a tube of five grown-together petals that splits into a fan of four lobes (upper lip) and one strap (lower lip)."""
import numpy as np,cv2,math
from scipy.spatial import cKDTree
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
unit=lambda a:np.asarray(a,float)/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
class Waves:
    """smooth random hills over (x,y), about -1…1"""
    def __init__(s,rng,lo,hi,n=28,aniso=(1,1)):
        w=np.exp(rng.uniform(np.log(lo),np.log(hi),n));a=rng.uniform(0,2*np.pi,n);s.k=2*np.pi/w[:,None]*np.stack([np.cos(a)/aniso[0],np.sin(a)/aniso[1]],1);s.p=rng.uniform(0,2*np.pi,n);s.a=(w/hi)**.7;s.a/=np.sqrt((s.a**2).sum()/2)*1.6
    def __call__(s,x,y):
        x=np.asarray(x,float);o=np.zeros(np.broadcast(x,y).shape)
        for (a,b),p,m in zip(s.k,s.p,s.a):o+=m*np.sin(a*x+b*y+p)
        return o
def grid_faces(r,c,off=0,flip=False,wrap=False):
    i=np.arange(r*c).reshape(r,c);i=np.concatenate([i,i[:,:1]],1) if wrap else i;f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)+off;return f[:,::-1] if flip else f
def grid_normals(P):
    a=np.gradient(P,axis=0);b=np.gradient(P,axis=1);return unit(np.cross(b,a))
def merge(L):
    """join parts into one"""
    o={};n=0;F=[]
    for m in L:F.append(m['f']+n);n+=len(m['v'])
    o['f']=np.concatenate(F)
    for k in L[0]:
        if k!='f':o[k]=np.concatenate([m[k] for m in L])
    return o
def moved(m,R,t):
    m=dict(m);m['v']=m['v']@np.asarray(R).T+np.asarray(t);
    if 'n' in m:m['n']=m['n']@np.asarray(R).T
    return m
def tube_along(C,r,sides=10,cap=True,up=(0,0,1),twist=None,ribs=None):
    """a stalk along the points C with radius r"""
    C=np.asarray(C,float);n=len(C);T=unit(np.gradient(C,axis=0));N=np.zeros_like(C);u=np.array(up,float);u=u-T[0]*(u@T[0])
    if np.linalg.norm(u)<1e-3:u=np.cross(T[0],[1,0,0.3])
    N[0]=unit(u)
    for i in range(1,n):
        q=N[i-1]-T[i]*(N[i-1]@T[i]);N[i]=q/np.linalg.norm(q)
    B=np.cross(T,N);a=np.linspace(0,2*np.pi,sides,endpoint=False);r=np.broadcast_to(np.asarray(r,float),(n,))[:,None]*np.ones((1,sides))
    if ribs is not None:r=r*(1+ribs(a[None,:],np.arange(n)[:,None]/n))
    P=C[:,None]+r[...,None]*(np.cos(a)[None,:,None]*N[:,None]+np.sin(a)[None,:,None]*B[:,None]);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))])
    v=P.reshape(-1,3);f=grid_faces(n,sides,wrap=True);uv=np.stack([np.broadcast_to(a/(2*np.pi),(n,sides)),np.broadcast_to(L[:,None],(n,sides))],-1).reshape(-1,2);F=[f]
    if cap:
        for row,e in((0,-1),(n-1,1)):
            k=len(v);v=np.vstack([v,C[row]+T[row]*e*r[row].mean()*.5]);uv=np.vstack([uv,[0,L[row]]]);i=row*sides+np.arange(sides);j=np.roll(i,-1);g=np.stack([i,j,np.full(sides,k),np.full(sides,k)],1);F.append(g if e>0 else g[:,[1,0,2,3]])
    return dict(v=v,f=np.concatenate(F),uv=uv),(T,N,B,L)
# ---------------------------------------------------------------- the trumpet
def corolla(rng,Lt=16.,r0=.8,rt=2.2,age=.2,fine=1.,bend=.25,low=None,upp=None,thick=.2,crumple=0.):
    """tube along +z, its back (upper lip side) towards +y. returns the mesh and where things are"""
    phl=math.radians(rng.uniform(37,43));low=dict(dict(L=12.5,w=1.03,a=(60,75),k=.16,twist=rng.normal(0,6),tip=1.,round=.95,tp=1.5,**{'from':.5}),**(low or {}));upp=dict(dict(L=11.5,slit=(5.6,7.9,5.6),a=(38,48),k=.05,curl=(35,20,20,35),roll=(.8,.2,-.2,-.8)),**(upp or {}))
    nt=int(46*fine);nl=int(44*fine);nll=int(76*fine);nu=int(150*fine)
    # tube
    st=np.linspace(0,Lt,nt+1);bd=lambda s:bend*(s/Lt)**1.6;da=bd(st);Cy=np.concatenate([[0],np.cumsum(np.sin((da[1:]+da[:-1])/2)*np.diff(st))]);Cz=np.concatenate([[0],np.cumsum(np.cos((da[1:]+da[:-1])/2)*np.diff(st))])
    wob=Waves(rng,8,30);Cx=wob(st,0)*.25*(st/Lt)**1.;Cx-=Cx[0]
    Tt=np.stack([0*da,np.sin(da),np.cos(da)],1);Nt=np.stack([0*da,np.cos(da),-np.sin(da)],1);C=np.stack([Cx,Cy,Cz],1);X=np.array([1.,0,0])
    prof=lambda s:r0+(rt-r0)*(.30*ss(0,.55*Lt,s)+.70*ss(.45*Lt,1.06*Lt,s)/ss(.45,1.06,1.))
    slope=(prof(Lt)-prof(Lt-.4))/.4;a0=math.atan(slope)
    def ring(ph):
        r=prof(st)[:,None]*np.ones((1,len(ph)));r=r+.42*np.exp(-((st[:,None]-2.6)/1.5)**2)*np.maximum(np.cos(ph)[None],0)**1.5;r=r*(1+.035*np.cos(5*ph+np.pi)[None]*(ss(0,.5*Lt,st)*ss(Lt,.75*Lt,st))[:,None])
        return C[:,None]+r[...,None]*(np.sin(ph)[None,:,None]*X-np.cos(ph)[None,:,None]*Nt[:,None])
    def clus(n,edges):
        """numbers -1…1, closer together near the given edges"""
        o=[];E=sorted(edges)
        for a,b in zip(E[:-1],E[1:]):
            k=max(6,int(round(n*(b-a)/2)));t=np.linspace(0,1,k+1)[:-1];t=t-.92*np.sin(2*np.pi*t)/(2*np.pi);o.append(a+(b-a)*t)
        return np.concatenate(o+[[E[-1]]])
    def lip(kind):
        if kind=='low':
            v=clus(nl,(-1,1));ph=v*phl;Lmax=low['L'];hw=rt*phl;L=Lmax-hw*low['round']*(1-np.sqrt(np.clip(1-np.abs(v)**2.3,0,1)));lobe=np.zeros(len(v),int);q=v.copy();Lsl=np.full(len(v),1e9);sgn=-1;K1=low['k'];A=low['a']
        else:
            E=np.array([-1,-.52,0.,.52,1])+np.r_[0,rng.normal(0,.03,3),0];v=clus(nu,E);ph=np.pi+v*(np.pi-phl);Lmax=upp['L'];hw=rt*(np.pi-phl);lobe=np.clip(np.searchsorted(E,v,'right')-1,0,3);mid=(E[1:]+E[:-1])/2;hf=(E[1:]-E[:-1])/2;q=(v-mid[lobe])/hf[lobe]
            S=np.r_[1.5,upp['slit'],1.5];ln=Lmax*np.r_[rng.uniform(.90,.97),rng.uniform(.96,1.03,2),rng.uniform(.90,.97)]   # side lobes a bit shorter
            Lsl=np.where(q<0,S[lobe],S[lobe+1]);Lsl=np.where((lobe==0)&(q<0),6.2,np.where((lobe==3)&(q>0),6.2,Lsl));base=np.where((lobe==0)&(q<0),7.4,np.where((lobe==3)&(q>0),7.4,Lsl));L=base+(ln[lobe]-base)*np.clip(1-np.abs(q)**2.2,0,1)**.5;sgn=1;K1=upp['k'];A=upp['a']
        t=np.linspace(0,1,nll+1)[1:];t=t+.75*np.sin(2*np.pi*t)/(2*np.pi)*(t>.5)*.9;t=np.maximum.accumulate(t);t=np.clip(t,0,1);S_=t[:,None]*L[None]                                      # how far out along the lip
        g=np.linspace(0,Lmax*1.06,260);dg=g[1]-g[0];qg=g/Lmax
        P=np.zeros(S_.shape+(3,));Nn=np.zeros_like(P)
        A0,A1=np.radians(A);Kt=1/rt;und=Waves(rng,3.5,12);fine_=Waves(rng,1.2,4)
        # the middle line of every column
        for j in range(len(v)):
            al=a0+A0*ss(0,.55,qg)+A1*ss(.3,1.05,qg)
            if kind=='upp':al=al+math.radians(upp['curl'][lobe[j]])*ss(Lsl[j]*.75,Lmax*1.02,g)*(1 if age<.8 else 1.6)
            y=np.concatenate([[0],np.cumsum(np.sin((al[1:]+al[:-1])/2)*dg)]);z=np.concatenate([[0],np.cumsum(np.cos((al[1:]+al[:-1])/2)*dg)]);s=S_[:,j];a=np.interp(s,g,al);yy=np.interp(s,g,y);zz=np.interp(s,g,z)
            T,N,O=Tt[-1],Nt[-1]*sgn,C[-1]+Nt[-1]*sgn*rt;ax=np.cos(a)[:,None]*T+np.sin(a)[:,None]*N;nr=-np.sin(a)[:,None]*T+np.cos(a)[:,None]*N
            e=np.clip((s-Lsl[j])/np.maximum(Lmax-Lsl[j],1e-3),0,1) if kind=='upp' else s/Lmax
            k=Kt+(K1-Kt)*ss(0,.62*Lmax,s) if kind=='upp' else Kt+(K1-Kt)*ss(0,.5*Lmax,s)
            if kind=='upp':u=v[j]*hw*(1+.16*ss(.1,.8,s/Lmax))+q[j]*.42*ss(0,.7,e)*hw*.25
            else:u=v[j]*hw*low['w']*(1-.10*np.sin(np.pi*np.clip(s/Lmax*1.35,0,1))+.10*ss(.5,.95,s/Lmax))*(1-(1-low['tip'])*ss(low['from'],1.02,s/Lmax))
            k=np.where(np.abs(k)<1e-4,1e-4,k);p=O+yy[:,None]*N+zz[:,None]*T+(np.sin(k*u)/k)[:,None]*X*1.+((np.cos(k*u)-1)/k)[:,None]*nr
            if kind=='upp':
                ro=np.array(upp['roll'])[lobe[j]];p=p-nr*(ro*q[j]*1.6*e**1.5)[:,None]-nr*((q[j]**2)*.9*e**1.6*(1+.5*age))[:,None]+nr*(.16*(1 if lobe[j]%2 else -1)*ss(0,.3,e))[:,None]
                p=p-nr*(.35*np.exp(-(np.minimum(np.abs(q[j]-1),np.abs(q[j]+1))/.16)**2)*ss(.12,.5,s/Lsl[j])*ss(0,.6,1.3-s/Lsl[j]))[:,None]*(lobe[j]*2+np.sign(q[j]) not in(-1,7))                                        # furrows below the splits
            else:
                tw=math.radians(low['twist'])*(s/Lmax)**low['tp'];p=p+(u*np.sin(tw))[:,None]*nr;p=p-nr*(.28*np.cos(np.pi*v[j])*ss(.05,.4,s/Lmax)*ss(1.05,.6,s/Lmax))[:,None]
            P[:,j]=p;Nn[:,j]=nr
        U=ph[None]*rt;edge=ss(1.8,0,0*S_);amp=(.10+.55*crumple)*ss(0,.45,t)[:,None]
        P=P+Nn*(und(U,S_)*amp+(.035+.22*crumple)*fine_(U,S_)*ss(0,.4,t)[:,None])[...,None]
        return v,ph,P,S_,L,hw,lobe
    out=[];ids=[];n0=0
    lv,lp,LP,LS,LL,lhw,_=lip('low');uv_,up,UP,US,UL,uhw,ul=lip('upp')
    wave=Waves(rng,3,9)
    ph_all=np.concatenate([lp[:-1],up[:-1]]);R=ring(ph_all);R=R+unit(R-C[:,None])*(wave(ph_all[None]*rt,st[:,None])*.05*(1+3*crumple)*ss(0,.3,st/Lt)[:,None])[...,None]*ss(1.,.9,st/Lt)[:,None,None]
    Rw=np.concatenate([R[:,-1:],R,R[:,:1]],1);Rn=grid_normals(Rw)[:,1:-1];Rn*=np.sign((Rn*(R-C[:,None])).sum(-1).mean())
    nL=len(lp);TL=np.concatenate([R[:,:nL-1],R[:,nL-1:nL]],1);TU=np.concatenate([R[:,nL-1:],R[:,:1]],1);NL=np.concatenate([Rn[:,:nL-1],Rn[:,nL-1:nL]],1);NU=np.concatenate([Rn[:,nL-1:],Rn[:,:1]],1)
    parts=[]
    for kind,T_,N_,LPx,S_,L,vv,ph,hw in(('low',TL,NL,LP,LS,LL,lv,lp,lhw),('upp',TU,NU,UP,US,UL,uv_,up,uhw)):
        P=np.concatenate([T_,LPx],0);n=grid_normals(P);n*=np.sign((n[:nt]*N_[:nt]).sum(-1).mean());w=ss(-6,0,np.arange(len(P))-nt)[:,None,None];w=np.where(np.arange(len(P))[:,None,None]<=nt,1-ss(nt-3,nt+1,np.arange(len(P)))[:,None,None]*0,0.);N=np.where(w>0,np.concatenate([N_,n[nt+1:]],0),n);
        for _ in range(1):N[nt]=unit(N[nt]+n[nt+1])
        s=np.concatenate([np.repeat(st[:,None],len(vv),1),Lt+S_],0);u=np.repeat((vv*hw)[None],len(P),0)
        # distance to the rim, measured on the flat petal
        rim=[np.stack([vv*hw,L],1)]
        for e in(0,-1):h=np.linspace(0,L[e],80);rim.append(np.stack([np.full(80,vv[e]*hw),h],1))
        d=np.full(s.shape,9.);k=cKDTree(np.concatenate([np.stack([np.interp(np.linspace(0,len(r)-1,len(r)*8),np.arange(len(r)),r[:,i]) for i in(0,1)],1) for r in rim]));d[nt+1:]=k.query(np.stack([u[nt+1:],S_],-1).reshape(-1,2))[0].reshape(S_.shape);d[-1]=0;d[nt+1:,0]=0;d[nt+1:,-1]=0
        th=thick*(1+.55*ss(.75*Lt,0,s)*0+.35*ss(Lt+6,Lt-4,s));e=thick*.55;h=th/2*np.sqrt(np.clip(1-(1-np.clip(d/e,0,1))**2,0,1))
        parts.append(dict(P=P,N=N,h=h,s=s,ph=np.repeat(ph[None],len(P),0),d=d,u=u,kind=kind))
    V=[];F=[];At={k:[] for k in('s','ph','d','inner','upper')};n0=0
    for p in parts:
        r,c=p['s'].shape
        for side in(1,-1):
            V.append((p['P']+side*p['N']*p['h'][...,None]).reshape(-1,3));F.append(grid_faces(r,c,n0,flip=side>0));n0+=r*c
            for k,q in(('s',p['s']),('ph',p['ph']),('d',p['d']),('inner',np.full((r,c),float(side<0))),('upper',np.full((r,c),float(p['kind']=='upp')))):At[k].append(q.reshape(-1))
    V=np.concatenate(V);F=np.concatenate(F);At={k:np.concatenate(q) for k,q in At.items()}
    key=np.round(V/2e-4).astype(np.int64);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1);F=inv[F];V=V[first];At={k:q[first] for k,q in At.items()}
    a,b,c,d=F.T;F=F[(a!=b)&(c!=d)&(a!=c)&(b!=d)|(a!=c)&(b!=d)];
    tipj=np.argmin(np.abs(lv));m=dict(v=V,f=F,**At);m['uv']=np.stack([(At['ph']+phl)/(2*np.pi),At['s']/32.],1)
    place=dict(throat=C[-1],T=Tt[-1],N=Nt[-1],rt=rt,tip=LP[-1,tipj],tipdir=unit(LP[-1,tipj]-LP[-8,tipj]),tipn=parts[0]['N'][-6,tipj],strap=LP[:,tipj],phl=phl,C=C,lipP=parts[0]['P'],liph=parts[0]['h'],lipN=parts[0]['N'])
    return m,place
def bud(rng,L=18.,r0=.75,r1=2.0,bend=.3,open_=0.,sides=60,rows=90):
    s=np.linspace(0,1,rows)**1.;s=1-(1-s)**1.35;a=bend*s**1.5;y=np.concatenate([[0],np.cumsum(np.sin((a[1:]+a[:-1])/2)*np.diff(s))])*L;z=np.concatenate([[0],np.cumsum(np.cos((a[1:]+a[:-1])/2)*np.diff(s))])*L
    r=r0+(r1-r0)*(.12*ss(0,.4,s)+.88*ss(.38,.80,s)**1.2);r=r+.35*np.exp(-((s*L-2.4)/1.4)**2)*.6;r=r*np.sqrt(np.clip(1-np.clip((s-.80)/.2,0,1)**2.4,0,1));r[-1]=.02
    seam=rng.uniform(0,2*np.pi);ribs=lambda ph,u:-.07*np.exp(-(((ph*5/(2*np.pi)+seam+.12*u)%1-.5)/.07)**2)*ss(.42,.75,u)+.02*np.sin(ph*2+seam)+.03*np.sin(3*ph+7*u)*ss(.4,.8,u)
    C=np.stack([.35*np.sin(3*s+seam)*s,y,z],1);m,_=tube_along(C,r,sides,False,up=(0,1,0),ribs=ribs);n=len(m['v']);ph=m['uv'][:,0]*2*np.pi;S=m['uv'][:,1]
    m.update(s=S*(Lref(L))/L if False else S,ph=ph,d=np.full(n,9.),inner=np.zeros(n),upper=np.zeros(n));m['uv']=np.stack([ph/(2*np.pi),S/32.],1);return m
Lref=lambda L:L
def anther(rng,L=3.4,w=.42,bend=.25,rows=44,sides=28,closed=0.):
    """two pollen sacks side by side, split open along the seam"""
    x=np.linspace(-1,1,rows);env=np.clip(1-np.abs(x)**3.2,0,1)**.5;a=np.linspace(0,2*np.pi,sides,endpoint=False)
    r=w*(.80+.34*np.abs(np.sin(a))**.8-.52*(1-closed)*np.exp(-((np.abs(((a-np.pi/2+np.pi)%(2*np.pi))-np.pi))/.30)**2)-.20*np.exp(-((np.abs(((a+np.pi/2+np.pi)%(2*np.pi))-np.pi))/.4)**2))
    W=Waves(rng,.35,1.4);P=np.zeros((rows,sides,3));R=r[None]*env[:,None]*(1+.13*W(a[None]*w,x[:,None]*L/2));P[...,0]=R*np.cos(a);P[...,1]=R*np.sin(a)*.8-bend*(x[:,None]**2)*L*.25;P[...,2]=x[:,None]*L/2
    P[...,0]+=.12*np.sin(2.2*x+rng.uniform(0,6))[:,None]
    v=P.reshape(-1,3);return dict(v=v,f=grid_faces(rows,sides,wrap=True),uv=np.stack([np.broadcast_to(a,(rows,sides)),np.broadcast_to(x[:,None]*L/2,(rows,sides))],-1).reshape(-1,2))
def bez(P,n=40):
    """a smooth line through the points"""
    P=np.asarray(P,float);d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.6)])
    from scipy.interpolate import CubicSpline
    return CubicSpline(d,P,axis=0)(np.linspace(0,d[-1],n))
def basis(z,y):
    """rotation that takes local z to z and local y close to y"""
    z=unit(z);y=np.asarray(y,float);y=unit(y-z*(y@z));return np.stack([np.cross(y,z),y,z],1)
# ---------------------------------------------------------------- pictures that go on the skins
def petal_map(rng,path,res=.012,Lt=16.,Lmax=32.,rt=2.2,phl=.7,age=.2):
    """R veins, G blotches, B wear. across = round the tube (strap first), up = along"""
    w=2*np.pi*rt;W_,H_=int(w/res),int(Lmax/res);V=np.zeros((H_,W_),np.float32);px=lambda u,s:np.stack([(np.asarray(u)+phl*rt)/res,np.asarray(s)/res],1)
    def vein(u0,s0,s1,wd,drift,depth,spread):
        n=max(12,int((s1-s0)/.35));s=np.linspace(s0,s1,n);u=u0+drift*(s-s0)+np.cumsum(rng.normal(0,.018,n))+.09*np.sin(s*.9+rng.uniform(0,6))-.09*0;p=px(u,s)
        for i in range(n-1):
            a,b=int(p[i+1][1]),int(p[i+1][0])
            if depth<2 and i>5 and 0<=a<H_ and 0<=b<W_ and V[a,b]>.2:n=max(i,8);break
            k=wd*(1-.6*i/n);cv2.line(V,tuple((p[i]*16).round().astype(int).tolist()),tuple((p[i+1]*16).round().astype(int).tolist()),float(min(1,.45+k/.12)),max(1,int(round(k/res))),cv2.LINE_AA,4)
        if depth>0:
            for _ in range(rng.integers(2,5)):
                j=rng.integers(int(n*.15),max(int(n*.15)+1,int(n*.85)));sg=rng.choice([-1,1]);vein(u[j],s[j],min(s[j]+rng.uniform(2.5,7),Lmax),wd*.62,drift+sg*rng.uniform(.07,.20)*spread,depth-1,spread)
    for i in range(5):
        c=i*2*np.pi/5
        for j in(-1,0,1):
            u=(c+j*.36+rng.normal(0,.03))*rt;vein(u,0,Lt+rng.uniform(8,11.5),.10 if j==0 else .08,j*.012,2,1.)
    V=cv2.GaussianBlur(V,(0,0),1.6);yy,xx=np.mgrid[0:H_,0:W_]*res;q=Waves(rng,.8,6,40);small=cv2.resize(q(xx[::8,::8],yy[::8,::8]).astype(np.float32),(W_,H_),interpolation=cv2.INTER_CUBIC);D=np.zeros((H_,W_),np.float32)
    for _ in range(int(6+30*age)):
        c=(rng.uniform(0,W_),rng.uniform(Lt*.9/res,H_));r=np.exp(rng.uniform(np.log(.05),np.log(.35)))/res;cv2.ellipse(D,(int(c[0]),int(c[1])),(int(r),int(r*rng.uniform(1,2.4))),0,0,360,float(rng.uniform(.3,1)),-1,cv2.LINE_AA)
    D=cv2.GaussianBlur(D,(0,0),5);cv2.imwrite(path,np.clip(np.stack([D,.5+.5*small,V],-1)[::-1]*255,0,255).astype(np.uint8));return path
# ---------------------------------------------------------------- leaves
def leaf_outline(kind,rng):
    """distance from the middle to the rim, by angle"""
    a=np.linspace(0,2*np.pi,2048,endpoint=False);w=Waves(rng,.25,2.4,30)
    if kind=='disc':                                                         # two leaves grown together round the stem
        r=1/(np.abs(np.cos(a)/37.5)**2.2+np.abs(np.sin(a)/31)**2.2)**(1/2.2);r*=1-.10*np.exp(-((np.abs(np.abs(a-np.pi)-np.pi/2))/.17)**2);r*=1+.045*np.exp(-(np.minimum(np.abs(a),np.minimum(np.abs(a-np.pi),2*np.pi-a))/.13)**2)
    r=r*(1+.013*(w(np.cos(a)*3,np.sin(a)*3)));return a,r
def leaf_map(path,rng,rim,mids,size=100.,res=4096,nsec=8,holes=()):
    """R main veins, G fine net, B wear, A distance to rim. rim: closed line (n,2) in mm. mids: list of (start, end) of midribs"""
    k=res/size;V=np.zeros((res,res),np.float32);to=lambda p:((np.asarray(p)+size/2)*k)
    def draw(p,w0,w1,val=1.):
        p=to(p);n=len(p)
        for i in range(n-1):cv2.line(V,tuple((p[i]*16).round().astype(int).tolist()),tuple((p[i+1]*16).round().astype(int).tolist()),val,max(1,int(round((w0+(w1-w0)*i/n)*k))),cv2.LINE_AA,4)
    M=np.zeros((res,res),np.uint8);cv2.fillPoly(M,[to(rim).round().astype(np.int32)],255);dist=cv2.distanceTransform(M,cv2.DIST_L2,5)/k
    inside=lambda p:(lambda q:0<=q[0]<res and 0<=q[1]<res and dist[int(q[1]),int(q[0])])(to(p))
    ends=[]
    for a,b in mids:
        a=np.array(a,float);b=np.array(b,float);L=np.linalg.norm(b-a);t=(b-a)/L;n=np.array([-t[1],t[0]]);x=np.linspace(0,L*.985,60);mid=a+x[:,None]*t+(np.sin(x/L*3+rng.uniform(0,6))*.5*(x/L))[:,None]*n;draw(mid,1.25,.28)
        for sd in(-1,1):
            for i in range(nsec):
                u=(i+.35+rng.uniform(-.18,.18))/nsec;p=mid[int(u*59)].copy();ang=sd*math.radians(rng.uniform(58,72)-22*u);P=[p.copy()];st=.6
                for j in range(140):
                    d=inside(p);qx=to(p).astype(int)
                    if not d or d<1.4 or(j>8 and V[qx[1],qx[0]]>.3):break
                    ang-=sd*(.010+.05*np.exp(-d/3.5));ang+=rng.normal(0,.02);p=p+st*(math.cos(ang)*t+math.sin(ang)*n);P.append(p.copy())
                P=np.array(P)
                if len(P)>4:
                    draw(P,.42,.12)
                    for _ in range(3):
                        j=rng.integers(len(P)//4,len(P)-1);q=P[j].copy();g=ang*0+math.atan2(*(P[j]-P[j-1])[::-1])+rng.choice([-1,1])*rng.uniform(.6,1.);Q=[q.copy()]
                        for _ in range(int(rng.uniform(8,26))):
                            d=inside(q);qx=to(q).astype(int)
                            if not d or d<.8 or(len(Q)>3 and V[qx[1],qx[0]]>.3):break
                            g+=rng.normal(0,.05);q=q+.5*np.array([math.cos(g),math.sin(g)]);Q.append(q.copy())
                        if len(Q)>3:draw(np.array(Q),.24,.08,.8)
    V=cv2.GaussianBlur(V,(0,0),.05*k)
    # the net between: cells of two sizes
    net=np.zeros((res//2,res//2),np.float32);yy,xx=np.mgrid[0:res//2,0:res//2]*(2/k)-size/2
    for cell,wd,val in((2.6,.13,.9),(.95,.06,.5)):
        n=int(size/cell);g=(np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)+rng.uniform(.12,.88,(n*n,2)))*cell-size/2;d,ix=cKDTree(g).query(np.stack([xx,yy],-1).reshape(-1,2),k=2,workers=2);e=((d[:,1]**2-d[:,0]**2)/(2*np.linalg.norm(g[ix[:,1]]-g[ix[:,0]],axis=1))).reshape(xx.shape);net=np.maximum(net,val*np.exp(-(e/wd)**2).astype(np.float32))
    net=cv2.resize(net,(res,res),interpolation=cv2.INTER_CUBIC);D=np.zeros((res,res),np.float32)
    for _ in range(46):
        c=rng.uniform(0,res,2);r=np.exp(rng.uniform(np.log(.12),np.log(.9)))*k;cv2.circle(D,(int(c[0]),int(c[1])),int(r),float(rng.uniform(.25,1)),-1,cv2.LINE_AA)
    D=cv2.GaussianBlur(D,(0,0),3);im=np.stack([D,net,V,np.clip(dist/4,0,1)],-1);cv2.imwrite(path,np.clip(im[::-1]*255,0,255).astype(np.uint8));return path
def leaf_skin(flat,z,frame,at,rim,size=100.,extra=None):
    """flat (rows,cols,2) positions on the flat leaf, heights z → a sheet in the world, with uv for its map"""
    E1,E2,N=frame;v=np.asarray(at)+flat[...,:1]*E1+flat[...,1:]*E2+z[...,None]*N;m=dict(v=v.reshape(-1,3),f=grid_faces(*z.shape,wrap=True),uv=flat.reshape(-1,2)/size+.5)
    a_,b_,c_=[m['v'][m['f'][len(m['f'])//2:,i]] for i in(0,1,2)];q=np.cross(b_-a_,c_-a_).sum(0)@N
    if q<0:m['f']=m['f'][:,::-1]
    r=v[-1];n=len(r);C=np.concatenate([r,r[:1]]);nn=grid_normals(np.concatenate([v,v[:,:1]],1))[-1,:n];edge=np.zeros((n,8,3));out=unit(v[-1]-v[-4]);a=np.linspace(0,2*np.pi,8,endpoint=False)
    edge=r[:,None]+.085*(np.cos(a)[None,:,None]*out[:,None]+np.sin(a)[None,:,None]*nn[:,None]);e=edge.reshape(-1,3);i=np.arange(n*8).reshape(n,8);j=np.roll(i,-1,0);k=np.roll(i,-1,1);l=np.roll(j,-1,1);rimm=dict(v=e,f=np.stack([i,j,l,k],-1).reshape(-1,4),uv=np.repeat(flat[-1],8,0)/size+.5)
    return m,rimm
def leaf_disc(rng,cup=.42,rows=150,cols=640):
    """the joined leaf below the flowers, a shallow boat. flat x is the long way"""
    a,r=leaf_outline('disc',rng);th=np.linspace(0,2*np.pi,cols,endpoint=False);R=np.interp(th,a,r,period=2*np.pi);t=np.linspace(0,1,rows)**.9;x=t[:,None]*R*np.cos(th);y=t[:,None]*R*np.sin(th);z=sheet(x,y,rng,cup);rim=np.stack([r*np.cos(a),r*np.sin(a)],1)
    return np.stack([x,y],-1),z,rim,[((0,0),(R[0]*.97,0)),((0,0),(-R[cols//2]*.97,0))]
def leaf_one(rng,L=52.,W=17.,fold=.35,droop=.012,rows=100,cols=460,tip=.35):
    """an ordinary leaf: x from the stalk to the tip"""
    a=np.linspace(0,2*np.pi,2048,endpoint=False);w=Waves(rng,.25,2.4,30);x=L*(.5-.5*np.cos(a));y=W*np.sin(a)*(1+.18*np.cos(a))*(1-.35*tip*ss(.75,1.,x/L));q=1+.03*w(np.cos(a)*3,np.sin(a)*3);c=np.array([.46*L,0]);rim=np.stack([c[0]+(x-c[0])*q,y*q],1)
    d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.vstack([rim,rim[:1]]),axis=0),axis=1))]);u=np.linspace(0,d[-1],cols,endpoint=False);R=np.stack([np.interp(u,d,np.r_[rim[:,i],rim[0,i]]) for i in(0,1)],1);t=np.linspace(0,1,rows)**.9;f=c+t[:,None,None]*(R-c);x,y=f[...,0],f[...,1]
    W1=Waves(rng,18,50);W2=Waves(rng,6,14);e=ss(0,.9,np.abs(y)/W);z=fold*np.sqrt(y*y+1.5)-.006*y*y-droop*np.maximum(x,0)**1.6*.35+W1(x,y)*1.6*e+W2(x,y)*.55*e-.4*np.exp(-(y/1.)**2);return f,z,rim,[((0,0),(L*.985,0))]
def sheet(x,y,rng,cup):
    q=np.sqrt(x*x+y*y);W=Waves(rng,22,60);w=Waves(rng,7,18);e=ss(8,40,q)
    z=cup*q*ss(0,14,q)-.0030*q*q;z=z+W(x,y)*1.25*e+w(x,y)*.16*e
    return z-.55*np.exp(-(y/1.1)**2)*ss(2,8,np.abs(x))
