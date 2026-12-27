"""a sleeping red fox, curled up, with real fur: skin from blended shapes, about half a million combed hairs, whiskers, a wet nose. metres; x to the right of the picture, y up, z towards the camera.
   F=Fox(); skin (v,f), hair batches; F.at(t) gives them breathing"""
import numpy as np,math,os
from scipy.spatial import cKDTree
A=np.array
def un(v):v=np.asarray(v,float);return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def seg(X,a,b,ra,rb):
    ab=b-a;t=np.clip(((X-a)@ab)/(ab@ab+1e-12),0,1);return np.linalg.norm(X-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t),t
def ell(X,c,r,R=None):
    q=X-c
    if R is not None:q=q@R
    r=A(r,float);k=np.linalg.norm(q/r,axis=-1);k2=np.linalg.norm(q/(r*r),axis=-1);return k*(k-1)/(k2+1e-9)
# ---------------------------------------------------------------- the pose
SP=[(-.118,.082,.040,.066),(-.138,.090,-.022,.076),(-.108,.099,-.090,.084),(-.030,.104,-.126,.088),(.058,.102,-.114,.087),(.125,.092,-.060,.083),(.155,.072,.008,.066)]      # shoulder to rump: x y z radius
TL=[(.128,.078,-.030,.030),(.166,.060,.018,.029),(.184,.044,.078,.030),(.160,.037,.138,.034),(.098,.034,.178,.037),(.020,.032,.194,.038),(-.058,.031,.184,.035),(-.120,.029,.150,.027),(-.162,.026,.106,.011)]
from scipy.interpolate import CubicSpline as _CS
TLF=[tuple(c) for c in _CS(np.linspace(0,1,len(TL)),np.array(TL))(np.linspace(0,1,33))]      # the same tail without corners
HC=A([-.056,.138,.072]);HF=un(A([.66,-.215,.72]));SC=1.10                       # the middle of the skull, where the nose points
_s=un(np.cross(HF,[0,1,0]));_u=np.cross(_s,HF);_r=math.radians(-9);HS=_s*math.cos(_r)+_u*math.sin(_r);HU=np.cross(HS,HF);HR=np.stack([HF,HU,HS],1)   # head space: forward, up, his side that is nearer to the right of the picture
def H(p):return np.asarray(p,float)@HR.T*SC+HC
def Hi(p):return (np.asarray(p,float)-HC)@HR/SC
NOSE=A([.1075,-.0120,0.])
EYE=[A([.0475,.0125,s*.0300]) for s in(-1,1)]
EAR=[]                                                                    # base, up, side (across), front (where the hollow looks)
for s in(-1,1):
    up=un(A([-.22,.90,s*.42]));fr=un(A([.62,.12,s*.62]));fr=un(fr-up*fr.dot(up));EAR.append((A([-.010,.030,s*.036]),up,np.cross(up,fr),fr,s))
EL,EW=.088,.030
def limbs():
    return dict(thigh=[(A([.108,.076,.040]),(.080,.068,.060))],hind=[(A([.135,.030,.085]),A([.030,.024,.118]),.024,.019)],fore=[(A([-.112,.060,.062]),A([-.060,.026,.125]),.030,.020),(A([-.060,.026,.125]),A([.020,.020,.140]),.019,.017)])
def parts(X):
    """how far each point is from every part, and which way the coat lies there (nose to tail tip)"""
    D={};G={};L=limbs()
    def chain(C,k):
        d=None;fl=np.zeros_like(X);tw=np.zeros(len(X));al=np.zeros(len(X));n=len(C)-1
        for i in range(n):
            a,b=A(C[i][:3]),A(C[i+1][:3]);q,t=seg(X,a,b,C[i][3],C[i+1][3]);w=np.exp(-np.maximum(q+.05,0)/.012);fl+=un(b-a)*w[:,None];al+=(i+t)/n*w;tw+=w;d=q if d is None else smin(d,q,k)
        al=al/(tw+1e-30);K=np.array([c[:3] for c in C],float);x=np.linspace(0,1,n+1);y=np.linspace(0,1,61);from scipy.interpolate import CubicSpline as CS;T=un(CS(x,K)(y,1));return d,un(np.stack([np.interp(al,y,T[:,j]) for j in range(3)],1)),al
    D['body'],G['body'],sb=chain(SP,.030);D['tail'],G['tail'],st=chain(TLF,1e-6)
    d=smin(ell(X,*L['thigh'][0]),seg(X,A([.108,.07,.03]),A([.15,.045,.075]),.05,.035)[0],.03);D['thigh']=d;G['thigh']=un(np.broadcast_to(A([.22,-.85,.10]),X.shape))
    a,b,ra,rb=L['hind'][0];D['hind']=seg(X,a,b,ra,rb)[0];G['hind']=np.broadcast_to(un(b-a),X.shape)
    q=[seg(X,*e)[0] for e in L['fore']];D['fore']=smin(q[0],q[1],.015);G['fore']=np.broadcast_to(un(A([1,-.3,.5])),X.shape)
    a,b=A([-.112,.098,.012]),HC-HF*.030-HU*.006;q,t=seg(X,a,b,.064,.050);D['neck']=q;G['neck']=np.broadcast_to(un(a-b),X.shape)
    h=Hi(X);d=ell(h,A([-.004,.000,0]),(.053,.044,.050))
    for s in(-1,1):d=smin(d,ell(h,A([.006,-.014,s*.030]),(.036,.030,.026)),.018)
    d=smin(d,ell(h,A([.034,.006,0]),(.032,.026,.032)),.016);d=smin(d,seg(h,A([.040,-.008,0]),A([.096,-.0145,0]),.0255,.0145)[0],.018);d=smin(d,seg(h,A([.015,-.030,0]),A([.083,-.0285,0]),.022,.0095)[0],.008)
    for e in EYE:d=smin(d,np.linalg.norm(h-e*A([.96,1,.80]),axis=1)-.0125,.010)
    D['head']=d*SC;v=h-A([.118,-.012,0]);G['head']=un(v*A([1,1.0,1.25])+A([-.012,0,0]))@HR.T
    return D,G,sb,st
def skin(X):
    D,G,_,_=parts(X);d=smin(D['body'],D['thigh'],.022);d=smin(d,D['neck'],.030);d=smin(d,D['head'],.010);d=smin(d,D['fore'],.012);d=smin(d,D['hind'],.008);return np.minimum(d,D['tail'])
def groundcut(d,X):return np.maximum(d,-X[:,1]+.002)
# ---------------------------------------------------------------- ears: a cupped leaf
def ear(e,nu=26,nv=30):
    """points over an ear: v 0 base .. 1 tip, u -1..1 across. gives place, way out of its back, u, v"""
    b,up,sd,fr,s=e;v,u=np.meshgrid(np.linspace(0,1,nv),np.linspace(-1,1,nu),indexing='ij');return earpt(e,u.ravel(),v.ravel())+(u.ravel(),v.ravel(),nu,nv)
def earpt(e,u,v):
    b,up,sd,fr,s=e;wd=EW*(np.clip(1-v,0,1)**.62)*(1+.30*np.sin(np.pi*np.clip(v*1.15,0,1)))*(1-.22*np.exp(-v*9))+.0006;cup=1.05*(1-.55*v);an=u*cup
    p=np.zeros((len(u),3))+b+up*(v*EL)[:,None]+sd*(np.sin(an)/np.sin(cup)*wd)[:,None]+fr*((np.cos(cup)-np.cos(an))*wd*1.05/np.sin(cup)+.010*v*v-.004)[:,None]+up*(-.010*u*u*(1-v))[:,None]
    n=-(fr*np.cos(an)[:,None]-sd*np.sin(an)[:,None]);return p,un(n+up*.15)
# ---------------------------------------------------------------- hairs
RUST,RUST2,GOLD,DEEP,CREAM,WARM,DARK,ROOT=[A(c) for c in((.50,.135,.026),(.42,.098,.020),(.66,.235,.060),(.20,.050,.016),(.80,.70,.55),(.74,.50,.29),(.022,.016,.014),(.115,.052,.028))]
def field(p,f,seed):
    """a soft random number that is alike for neighbours, about -1..1"""
    r=np.random.default_rng(seed);o=np.zeros(len(p))
    for k in range(5):w=r.normal(size=3);w*=f*(.6+.9*r.random())/np.linalg.norm(w);o+=np.sin(p@w*6.283+r.random()*6.283)
    return o/2.6
class Fox:
    def __init__(s,hairs=430000,seed=7,h=.0032,k=6,cache=None,verbose=True):
        from skimage.measure import marching_cubes
        s.k=k;r=np.random.default_rng(seed);lo=A([-.235,-.004,-.235]);n=(A([.49,.235,.49])/h).astype(int);ax=[np.arange(m)*h for m in n]
        f=cache and cache+'/foxskin_%d.npz'%abs(hash((h,str(SP),str(TL),str(HC),str(HF),str(HU),open(__file__).read().split('# ---')[1]+open(__file__).read().split('def limbs')[1].split('# ---')[0])) if False else 0)
        G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)+lo;D=np.concatenate([groundcut(skin(g),g) for g in np.array_split(G,24)]).reshape(n);v,f,_,_=marching_cubes(D.astype(np.float32),0.,spacing=(h,)*3);v=v+lo;e=.0015;g=un(np.stack([skin(v+d)-skin(v-d) for d in np.eye(3)*e],1));s.v,s.f,s.n=v,f[:,::-1].astype(np.uint32),g
        s.B=[]                                                             # hair batches: cv (n,k,4), at (n,16), root (n,3)
        s.coat(v,f,g,hairs,r);s.ears(r);s.face(r);s.nose()
        if verbose:print('fox: %d skin faces, %d hairs'%(len(f),sum(len(b[0]) for b in s.B)),flush=True)
    # ---- colours of the skin under the fur and of the coat
    def paint(s,p,n,D,sb,st):
        N=len(p);K=np.stack([D[q] for q in('body','tail','thigh','hind','fore','neck','head')],1);part=K.argmin(1);h=Hi(p);nz=field(p,22.,1);nz2=field(p,60.,2)
        c=np.repeat(RUST[None],N,0)*(1+.16*nz[:,None]);up=np.clip(n[:,1],-1,1)
        ridge=ss(.25,.95,up)*(part!=6)*(part!=1);c=c*(1-.36*ridge[:,None])+DEEP*(.36*ridge[:,None]);low=ss(.10,-.45,up)*((part==0)|(part==5)|(part==2))*ss(.09,.03,p[:,0]);c=c*(1-.55*low[:,None])+WARM*(.55*low[:,None])
        # head: white from the cheeks down, along the muzzle; a dark tear from the eye to the lip; light dots over the eyes
        q=part==6;hu,hv,hs=h.T;ah=np.abs(hs);lim=-.0075-.004*ss(.05,.10,hu)+.010*ss(.018,.046,ah)*ss(.060,.020,hu)-.018*ss(.01,-.05,hu);wh=ss(.0035,-.0035,hv-lim+.0022*nz2)*q;wh=np.maximum(wh,ss(.010,.004,ah)*0)
        fr=ss(-.03,.05,hu)*q;c=np.where(q[:,None],GOLD*.12+RUST*.88,c);c=c*(1+.10*nz2[:,None]);c=c*(1-wh[:,None])+CREAM*wh[:,None]
        for e in EYE:
            d=h-e;br=ss(.0095,.0045,np.linalg.norm(d-A([-.001,.0155,-.003*np.sign(e[2])]),axis=1))*q;c=c*(1-.32*br[:,None])+CREAM*(.32*br[:,None])
            t=np.clip((hu-e[0]-.004)/.036,0,1);ln=e+(A([.0905,-.0125,.0105*np.sign(e[2])])-e)*t[:,None];ln[:,1]-=.0045*np.sin(np.pi*t);w=np.linalg.norm(h-ln,axis=1);te=ss(.0062,.0020,w)*ss(1.,.55,t)*q*(hu>e[0]);c=c*(1-.62*te[:,None])+A([.10,.040,.020])*(.62*te[:,None])
            rim=ss(.0145,.0095,np.linalg.norm(d*A([.80,1.25,.6]),axis=1))*q;c=c*(1-.55*rim[:,None])+DEEP*(.55*rim[:,None])
        # chest and throat, tail tip, socks
        th=((part==5)|(part==0))&(p[:,2]>.02)&(p[:,0]<.02);w=ss(.105,.070,p[:,1])*th;c=c*(1-w[:,None])+CREAM*w[:,None]
        q=part==1;w=ss(.70,.80,st+.035*nz)*q;b=ss(.52,.70,st+.03*nz)*(1-w)*q*.55;c=c*(1-b[:,None])+DEEP*b[:,None];c=c*(1-w[:,None])+CREAM*w[:,None]
        q=(part==3)|(part==4);c=np.where(q[:,None],DARK*2.2,c);return np.clip(c,0,1),part,wh,ridge
    def coat(s,v,f,g,hairs,r):
        a=v[f[:,1]]-v[f[:,0]];b=v[f[:,2]]-v[f[:,0]];ar=np.linalg.norm(np.cross(a,b),axis=1);c=v[f].mean(1);hd=Hi(c);near=(np.linalg.norm(hd*A([.8,1,1]),axis=1)<.085)&(hd[:,0]>-.03)
        vis=np.where((g[f].mean(1)@un(A([0,.35,1.])))>-.35,1.,.22)*np.where(c[:,1]<.012,.15,1.);w=ar*vis*np.where(near,5.6,1.)*np.where(hd[:,0]>.03,1.4,1.);N=hairs;i=r.choice(len(f),N,p=w/w.sum());q=r.dirichlet([1,1,1],N);p=(v[f[i]]*q[:,:,None]).sum(1);n=un((g[f[i]]*q[:,:,None]).sum(1))
        D,G,sb,st=parts(p);col,part,wh,ridge=s.paint(p,n,D,sb,st);h=Hi(p);nt=A(['body','tail','thigh','hind','fore','neck','head']);W=np.exp(-np.maximum(np.stack([D[q_] for q_ in nt],1)-np.stack([D[q_] for q_ in nt],1).min(1,keepdims=True),0)/.010);W[:,1]*=(part==1);W[part==1]=np.eye(7)[1];kt=(ss(-.10,.62,n[:,1])*(1-W[:,1]))[:,None];G=dict(G);G['thigh']=un(G['thigh']*(1-kt)+un(G['body']*A([1,.6,1])+A([.55,-.25,.35]))*kt);fl=un(sum(W[:,j,None]*G[q_] for j,q_ in enumerate(nt)))
        fl=un(fl+A([0,-.42,0])*((part==0)|(part==2)|(part==5))[:,None]);fl=un(fl-n*(fl*n).sum(1,keepdims=True))
        # eyes, nose and mouth stay free
        de=np.min([np.linalg.norm(h-e,axis=1) for e in EYE],0);keep=(np.linalg.norm(h-NOSE,axis=1)>.0112)|(part!=6);keep&=p[:,1]>.004
        # how long, how flat
        L=np.choose(part,[.030,.046,.029,.012,.013,.036,.012]).astype(float);hu,hv,hs=h.T;fa=part==6;Lf=.0056+.0090*ss(.080,.010,hu)+.016*ss(.022,-.035,hu)*ss(.0,.040,np.abs(hs))+.004*ss(.02,-.02,hu);Lf=np.where(de<.016,np.minimum(Lf,.0042+.40*np.maximum(de-.011,0)),Lf);fw=np.min([np.linalg.norm((h-e-A([.009,-.004,0]))*A([.8,1.2,.7]),axis=1) for e in EYE],0);Lf=Lf*(1-.36*ss(.016,.008,fw));L=np.where(fa,Lf,L)
        L*=np.where(part==1,.62+.55*np.sin(np.pi*np.clip(st*.92+.06,0,1)),1.);nk=(part==5)|((part==0)&(sb<.18));L*=np.where(nk,1.15,1.);under=r.random(N)<.42;L*=np.where(under,.62,1.)*(.78+.40*r.random(N));L=np.where(p[:,1]<.03,np.minimum(L,.012+.6*p[:,1]),L)
        lift=np.choose(part,[.42,.62,.40,.25,.25,.52,.30]).astype(float)*np.where((part==1)&(st<.40),.62,1.)+np.where(fa,.18+.25*ss(.02,-.04,hu),0.);jit=r.normal(size=(N,3))*np.where(fa,.10,.13)[:,None]+.18*np.stack([field(p,30.,k_) for k_ in(11,12,13)],1);d=un(n*lift[:,None]+fl+jit)
        cv=s.grow(p,n,d,fl,L,r,np.where(fa,.000165,.00019)*np.where(under,.8,1.15),bend=np.where(part==1,.10,np.where(fa,.12,.22)))
        # tufts: neighbours lean together towards their ends
        cv=s.tuft(cv,p,r,n_c=int(N/34),pull=np.where(fa,.25,np.where(part==1,.42,.52)));cv=s.tuft(cv,p,r,n_c=int(N/260),pull=np.where(fa,.10,np.where(part==1,.20,.30)))
        # each hair: grey-brown at the skin, its colour, and a darker or a golden end
        k=r.random(N)[:,None];lum=np.where((wh>.5)|((part==1)&(st>.75)),1.,0.)[:,None];ro=ROOT*(1-lum)+CREAM*.55*lum;ro=ro*.45+col*.55;c=col*(.62+.72*r.random(N)[:,None])*(1+.10*r.normal(size=(N,3)));tip=c*.74+GOLD*.30*(1-lum)+CREAM*.40*lum;dk=(r.random(N)<.30*ridge+.05)&(lum[:,0]<.5)&~under&~fa;tip=np.where(dk[:,None],c*.22,tip);sil=(r.random(N)<.05*(part==2)+.035*ridge)&~fa;tip=np.where(sil[:,None],CREAM*.8,tip);soc=(part==3)|(part==4);tip=np.where(soc[:,None],DARK*3,tip);ro=np.where(soc[:,None],DARK,ro)
        s.put(cv,ro,np.clip(tip,0,.95),n,np.where(under,.42,.30),keep,p)
        cs,_,_,_=s.paint(s.v,s.n,*[parts(s.v)[q_] for q_ in(0,2,3)]);s.vc=cs*.34+A([.03,.014,.010]);dn=np.linalg.norm(Hi(s.v)-NOSE,axis=1);s.vc=np.where((dn<.0128)[:,None],A([.03,.022,.022]),s.vc)
    def grow(s,p,n,d,fl,L,r,rad,bend=.2):
        k=s.k;N=len(p);t=np.linspace(0,1,k);cv=np.zeros((N,k,4),np.float32);b=(fl*.9-n*.55+A([0,-.25,0]))*np.reshape(bend,(-1,1) if np.ndim(bend) else (1,1));side=np.cross(d,n);wob=r.normal(size=(N,1))*.10
        for j,x in enumerate(t):cv[:,j,:3]=p-n*.0010+(d*x+b*x*x+side*wob*x*x)*L[:,None];cv[:,j,3]=rad*(1-.86*x**1.6)
        return cv
    def tuft(s,cv,p,r,n_c,pull):
        c=r.choice(len(p),n_c,replace=False);_,i=cKDTree(p[c]).query(p,workers=2);T=cv[c[i],:,:3];off=np.linalg.norm(p-p[c[i]],axis=1);x=np.linspace(0,1,s.k)**1.35;k=(np.asarray(pull)*(.6+.8*r.random(len(c))[i])*(off<.02))[:,None]*x[None];cv[...,:3]+=(T-cv[...,:3])*k[...,None];return cv
    def put(s,cv,root,tip,n,rough,keep=None,p=None,glow=0.,plant=0.):
        N=len(cv);at=np.zeros((N,16),np.float32);at[:,:3]=root;at[:,3:6]=tip;at[:,6:9]=n;at[:,9]=rough;at[:,10]=plant;at[:,11]=glow
        if keep is not None:cv,at,p=cv[keep],at[keep],(p[keep] if p is not None else None)
        s.B.append((cv.astype(np.float32),at,cv[:,0,:3].astype(np.float32) if p is None else p.astype(np.float32)))
    def ears(s,r):
        s.em=[]
        for e in EAR:
            b,up,sd,fr,sg=e;p,n,u,v,nu,nv=ear(e);i=(np.arange(nv-1)[:,None]*nu+np.arange(nu-1)[None]).ravel();f=np.concatenate([np.stack([i,i+1,i+nu],1),np.stack([i+1,i+nu+1,i+nu],1)])
            P=np.concatenate([H(p),H(p-n*.0016)]);Nn=np.concatenate([n,-n])@HR.T;C=np.concatenate([np.repeat(A([[.05,.022,.016]]),len(p),0),np.repeat(A([[.42,.20,.14]]),len(p),0)]);s.em.append((P,Nn,C,np.concatenate([f,f[:,::-1]+len(p)])))
            # back of the ear: short, black with rust at the foot
            N=15000;u=r.uniform(-1,1,N);v=r.random(N)**.9;p,n=earpt(e,u,v);x=(1-ss(.10,.42,v+.10*r.random(N)))[:,None];d=un(n*.30+up*.95+r.normal(size=(N,3))*.13);c=DARK*1.4*(1-x)+RUST*x;L=(.0085-.0025*v)*(.7+.5*r.random(N));cv=s.grow(H(p),n@HR.T,d@HR.T,up@HR.T*np.ones((N,1)),L,r,np.full(N,.00013),bend=.10);cv=s.tuft(cv,H(p),r,N//24,.35);s.put(cv,c*.7,np.clip(c*1.25,0,.9),n@HR.T,.34)
            # its hollow: long pale hairs from the rims, across
            N=7000;u=np.sign(r.uniform(-1,1,N))*(1-.75*r.random(N)**1.6);v=.04+.86*r.random(N)**1.25;p,n=earpt(e,u,v);p=p-n*.002;d=un(-n*.55+up*.80-sd*(np.sign(u)*.55*np.abs(u))[:,None]+r.normal(size=(N,3))*.16);L=(.020*(1-.65*v)+.004)*(.6+.6*r.random(N));k=r.random(N)[:,None];c=CREAM*(.75+.3*k);cv=s.grow(H(p),-n@HR.T,d@HR.T,up@HR.T*np.ones((N,1)),L,r,np.full(N,.00012),bend=.15);cv=s.tuft(cv,H(p),r,N//40,.45);s.put(cv,c*.6+A([.12,.05,.03]),c,-n@HR.T,.36)
            # the rim: a pale fringe
            N=2600;sgn=np.sign(r.uniform(-1,1,N));u=sgn*(.96+.04*r.random(N));v=r.random(N)*.985;p,n=earpt(e,u,v);d=un(sd*(sgn*.55)[:,None]+up*.8-n*.1+r.normal(size=(N,3))*.12);L=.0055*(.6+.7*r.random(N));k=ss(.25,.6,v)[:,None];c=(WARM*(1-k)+DARK*2.5*k);cv=s.grow(H(p),n@HR.T,d@HR.T,up@HR.T*np.ones((N,1)),L,r,np.full(N,.00012),bend=.05);s.put(cv,c,c,n@HR.T,.36)
    def onhead(s,q,out):
        """a place in head space moved onto the skin along out"""
        t=np.linspace(-.02,.03,120);P=H(q+out*t[:,None]);d=skin(P);j=np.argmin(np.abs(d));return P[j]
    def face(s,r):
        k=s.k;s.slit=[]
        for e in EYE:
            sg=np.sign(e[2]);o=un(A([.30,.10,sg*1.]));t=np.linspace(0,1,40);Q=A([s.onhead(e+A([.0150-.0280*x,-.0036-.0062*math.sin(math.pi*x)+.0070*x,-sg*.0062*(1-x)*1.2+sg*.002*x]),o) for x in t]);nn=un(H(o)-HC);Q=Q+nn*.0016;s.slit.append(Q)
            # the closed lids: a dark soft line of short overlapping strokes, and lashes
            N=900;x=np.sort(r.random(N))*.96;a=np.stack([np.interp(x,t,Q[:,j]) for j in range(3)],1);b=np.stack([np.interp(np.minimum(x+.09,1),t,Q[:,j]) for j in range(3)],1);w=r.normal(size=(N,1))*.00036;U_=un(np.cross(b-a,nn));cv=np.zeros((N,k,4),np.float32)
            for j,y in enumerate(np.linspace(0,1,k)):cv[:,j,:3]=a+(b-a)*y+U_*w+nn*(.0004+.0005*math.sin(math.pi*y));cv[:,j,3]=.00030*(.45+.55*np.sin(np.pi*np.clip(x+.03,0,1))[:])
            s.put(cv,DARK,DARK,np.repeat(nn[None],N,0),.30)
            N=70;x=.12+.80*r.random(N);a=np.stack([np.interp(x,t,Q[:,j]) for j in range(3)],1);dn=un(-HU*.55-HF*.45*(x-.3)[:,None]*1.6+nn*.65+r.normal(size=(N,3))*.10);L=.0045+.0035*r.random(N);cv=s.grow(a,np.repeat(nn[None],N,0),dn,np.repeat((HU*.5)[None],N,0),L,r,np.full(N,.00011),bend=.5);s.put(cv,DARK,DARK,np.repeat(nn[None],N,0),.3)
        # the mouth: a dark line under the muzzle, turned up a little
        for sg in(-1,1):
            t=np.linspace(0,1,30);Q=A([s.onhead(A([.104-.060*x,-.0245-.0035*math.sin(math.pi*x*.9)+.0060*x**3,sg*(.0045+.012*x)]),un(A([.12,-.25,sg*1.]))) for x in t]);nn=un(HS*sg-HU*.25);N=500;x=np.sort(r.random(N))*.95;a=np.stack([np.interp(x,t,Q[:,j]) for j in range(3)],1);b=np.stack([np.interp(np.minimum(x+.08,1),t,Q[:,j]) for j in range(3)],1);cv=np.zeros((N,k,4),np.float32)
            for j,y in enumerate(np.linspace(0,1,k)):cv[:,j,:3]=a+(b-a)*y+nn*.0009+HU*(r.normal(size=(N,1))*.00012);cv[:,j,3]=.00022*(1-.6*x)
            s.put(cv,DARK,DARK,np.repeat(nn[None],N,0),.32)
        # whiskers
        W=[];C=[]
        for sg in(-1,1):
            for j in range(13):
                q=A([.088-.026*r.random(),-.0135-.0085*r.random(),sg*.0125]);a=s.onhead(q,un(A([.1,-.1,sg*1.])));d=un(HS*sg*(1.0+.2*r.normal())+HF*(.10+.35*r.normal()*.6)-HU*(.10+.28*r.random()));L=.040+.042*r.random();t=np.linspace(0,1,k);dr=-HU*.30-HF*.35;p=a+(d*t[:,None]+dr*(t[:,None]**2)*.55)*L;W.append(np.c_[p,.00019*(1-.9*t)]);C.append(DARK*4 if r.random()<.30 else CREAM*.8)
            for j in range(4):q=EYE[0]*A([1,1,-sg])*A([1,1,1])+A([-.004,.0155,0]);a=s.onhead(A([q[0],q[1],sg*.026]),un(A([.2,.5,sg*.8])));d=un(HU*.8+HS*sg*.6+HF*.2+r.normal(size=3)*.15);t=np.linspace(0,1,k);W.append(np.c_[a+(d*t[:,None]-HF*(t[:,None]**2)*.4)*(.020+.012*r.random()),.00018*(1-.9*t)]);C.append(DARK*2)
        s.wh=A(W);s.put(s.wh,A(C),A(C),np.repeat(HU[None],len(W),0),.22)
    def nose(s):
        n=36;u,v=np.meshgrid(np.linspace(0,2*np.pi,2*n+1),np.linspace(0,np.pi,n+1));p=np.stack([np.cos(v),np.sin(v)*np.cos(u),np.sin(v)*np.sin(u)],-1).reshape(-1,3);r=A([.0094,.0083,.0106]);q=p*r;q[:,1]-=.0022*np.clip(np.abs(p[:,2]),0,1)**2;q[:,1]+=.0012*(p[:,1]>0)*(1-np.abs(p[:,2]));
        for sg in(-1,1):d=np.linalg.norm((p-un(A([.80,-.18,sg*.56])))*A([1,1.5,1]),axis=1);q*=(1-.30*ss(.34,.10,d))[:,None]
        d=np.abs(p[:,2]);q*=(1-.07*ss(.10,.0,d)*(p[:,0]>0)*(p[:,1]<.35))[:,None];w=2*n+1;q=q*(1+.010*field(p,3.2,5)*1.)[:,None]*(1+.012*np.sin(p[:,1]*60+4*np.sin(p[:,2]*40))*np.sin(p[:,2]*55+3*np.sin(p[:,1]*30)))[:,None];i=np.arange(n*w).reshape(n,w)[:,:-1].ravel();f=np.concatenate([np.stack([i,i+1,i+w],1),np.stack([i+1,i+w+1,i+w],1)]);P=H(q+NOSE);a=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);nn=np.zeros_like(P);[np.add.at(nn,f[:,j],a) for j in range(3)];nn=un(nn);sgn=np.sign(((P-H(NOSE))*nn).sum(1).mean());s.no=(P,nn*sgn,np.repeat(A([[.020,.015,.017]]),len(P),0),f)
    # ---------------------------------------------------------------- breathing
    def move(s,p,b):
        """b -1..1: out, in. the ribs rise and widen, the flank follows, the head is carried a hair's breadth"""
        c=A([.012,.02,-.095]);d=(p-c)/A([.17,.16,.115]);w=np.exp(-(d*d).sum(-1)*1.15)*ss(0,.06,p[...,1]);q=p+(p-A([.01,.03,-.02]))*A([.26,.44,.30])*(w*b*.078)[...,None];hd=np.exp(-((p-HC)/A([.11,.09,.10])**1.)**2@np.ones(3));q[...,1]+=.0011*b*hd;return q
    def things(s,b=0.):
        """everything solid as rows for Wood.thing (12 numbers a corner), and its faces"""
        V,F,m=[],[],0
        def add(p,n,c,f,ro,kind):
            nonlocal m;o=np.zeros((len(p),12),np.float32);o[:,:3]=s.move(p,b);o[:,3:6]=n;o[:,6:9]=c;o[:,9]=ro;o[:,11]=kind;V.append(o);F.append(np.asarray(f)+m);m+=len(p)
        add(s.v,s.n,s.vc,s.f,.6,0)
        for P,N,C,f in s.em:add(P,N,C,f,.55,15)
        P,N,C,f=s.no;add(P,N,C,f,.20,0);return np.concatenate(V),np.concatenate(F).astype(np.uint32)
    def fur(s,b=0.):
        """all hairs as two arrays for wood_strands"""
        if not hasattr(s,'_cv'):s._cv=np.concatenate([q[0] for q in s.B]);s._at=np.concatenate([q[1] for q in s.B]);r=np.concatenate([q[2] for q in s.B]);s._rt=r
        cv=s._cv.copy();
        if b:cv[...,:3]+=(s.move(s._rt.astype(np.float64),b)-s._rt)[:,None,:].astype(np.float32)
        return cv,s._at
