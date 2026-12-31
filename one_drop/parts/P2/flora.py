"""P2 final: the trees, bushes, ferns and blossoms of the forest we rise through, grown from numbers.   python3 flora.py → data/parts/P2/f/flora.npz
   A tree is a skeleton (trunk, limbs, branches: they compete for light in the crown, fork, thin out by the rule that a branch is as thick as all it carries) and a list of places where leafy twigs sit. Twigs are shared; each comes in four finenesses.
   leaf shapes are those of the wood's own leaves (scenes/woods/grow.py: wide)."""
import numpy as np,math,os,sys
from scipy.spatial import cKDTree as KD
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));D=ROOT+'/data/parts/P2/f/';pi=math.pi
AT=np.dtype([('n','i1',3),('kind','u1'),('c','u1',3),('ao','u1'),('uv','f4',2)])                          # direction, what it is, colour (root of the light share), open sky, place in the bark
BARK,LEAF,BLOOM,SOIL,NEEDLE,WOOD=0,1,2,3,4,5
U=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9);R_=np.random.default_rng
class Bag:
    def __init__(s):s.V=[];s.A=[];s.F=[];s.n=0
    def add(s,V,F,N,c,kind,ao=1.,uv=None):
        V=np.asarray(V,np.float32).reshape(-1,3);a=np.zeros(len(V),AT);a['c']=np.clip(np.sqrt(np.broadcast_to(c,(len(V),3)))*255+.5,0,255);a['ao']=np.clip(np.broadcast_to(ao,len(V))*255,0,255);a['n']=np.clip(U(np.asarray(N,float).reshape(-1,3))*127,-127,127);a['kind']=kind
        if uv is not None:a['uv']=uv
        s.V.append(V);s.A.append(a);s.F.append(np.asarray(F,np.int32).reshape(-1,3)+s.n);s.n+=len(V)
    def out(s):return np.concatenate(s.V),np.concatenate(s.A),np.concatenate(s.F)
# ------------------------------------------------------------------ one leaf
def wide(kind,t):
    s=np.sin
    if kind=='tulip':return np.interp(t,[0,.05,.16,.27,.36,.5,.62,.78,.9,1],[.10,.30,.42,.50,.36,.27,.26,.34,.40,.30])
    if kind=='maple':return np.interp(t,[0,.06,.16,.30,.42,.50,.62,.70,.85,1],[.08,.26,.34,.52,.34,.28,.33,.18,.08,.0])
    if kind=='oak':return .30*np.maximum(s(pi*t**.75),0)**.6*(1+.38*np.sign(s(2*pi*4*t+.6))*np.abs(s(2*pi*4*t+.6))**.6)
    if kind=='beech':return .31*np.maximum(s(pi*np.clip(t,0,1)**.82),0)**.85
    if kind=='round':return .46*np.maximum(s(pi*np.clip(t,0,1)**.9),0)**.62
    if kind=='long':return .15*np.maximum(s(pi*np.clip(t,0,1)**.8),0)**.75
ST=dict(tulip=[0,.05,.27,.50,.80,1.],maple=[0,.08,.30,.50,.64,1.],oak=[0,.12,.26,.42,.60,.84,1.],beech=[0,.15,.40,.70,1.],round=[0,.12,.40,.75,1.],long=[0,.18,.50,.82,1.])
def leaf(kind,fine,r):
    """a leaf of length 1 along +y, face +z → points, normals, triangles. fine: 0 its true outline, folded along the middle and curled · 1 four triangles · 2 two"""
    if fine==0:
        t=np.array(ST[kind]);w=np.maximum(wide(kind,t),.006)
        if kind=='tulip':yo=t+np.array([0,0,.02,0,.07,.04])*1.
        elif kind=='maple':yo=t+np.array([0,0,.13,0,.08,0])
        else:yo=t
    elif fine==1:t=np.array([0,.33,1.]);w=np.array([.01,{'tulip':.42,'maple':.40,'oak':.27,'beech':.31,'round':.44,'long':.15}[kind],.02]);yo=t+np.array([0,.06,0]);t=t+np.array([0,.0,0])
    else:t=np.array([0,1.]);m={'tulip':.40,'maple':.38,'oak':.26,'beech':.30,'round':.42,'long':.15}[kind];V=np.array([[0,0,0],[m,.45,.06],[0,1,-.06],[-m,.45,.06]]);return V,np.array([[-.1,0,1.],[-.25,0,1],[0,.1,1.],[.25,0,1]]),np.array([[0,1,2],[0,2,3]])
    fold,bend=r.uniform(.10,.35),r.uniform(-.1,.75);n=len(t);y=np.stack([t,yo,yo],1);x=np.stack([0*t,w,-w],1);z=np.abs(x)*fold*2;a=bend*y;V=np.stack([x,np.sin(a)/bend if abs(bend)>.02 else y,z-(1-np.cos(a))/bend if abs(bend)>.02 else z],-1)
    N=np.stack([np.stack([0*t,np.sin(a[:,0]),np.cos(a[:,0])],1),np.stack([0*t-fold*1.6,np.sin(a[:,1]),np.cos(a[:,1])],1),np.stack([0*t+fold*1.6,np.sin(a[:,2]),np.cos(a[:,2])],1)],1);F=[]
    for i in range(n-1):
        q,p=3*i,3*i+3
        F+=[[q,p,p+1]] if w[i]<.02 else [[q,q+1,p]] if w[i+1]<.021 else [[q,q+1,p+1],[q,p+1,p]];F+=[[q,p+2,p]] if w[i]<.02 else [[q,p,q+2]] if w[i+1]<.021 else [[q,p+2,q+2],[q,p,p+2]]
    return V.reshape(-1,3),N.reshape(-1,3),np.array(F)
def basis(z,y):
    """turn whose third column is z and whose second is near y"""
    z=U(z);y=y-z*(y*z).sum(-1,keepdims=True);y=U(y);return np.stack([np.cross(y,z),y,z],-1)
def thread(B,P,r0,r1,c,k=3,kind=WOOD,ao=.8):
    P=np.asarray(P,float);T=U(np.gradient(P,axis=0));a=np.array([.31,.17,.93]);x=U(np.cross(T,a));y=np.cross(T,x);f=np.linspace(0,2*pi,k,endpoint=False);d=np.cos(f)[None,:,None]*x[:,None]+np.sin(f)[None,:,None]*y[:,None];rr=np.linspace(r0,r1,len(P))[:,None,None];V=P[:,None]+d*rr;n=len(P);i=np.arange(n*k).reshape(n,k);j=np.roll(i,-1,1)
    B.add(V,np.concatenate([np.stack([i[:-1],i[1:],j[1:]],-1).reshape(-1,3),np.stack([i[:-1],j[1:],j[:-1]],-1).reshape(-1,3)]),d,c,kind,ao)
TWIG=np.array([.055,.042,.032])
# ------------------------------------------------------------------ twigs. every twig grows from the origin along +x, up is +z
SPEC=dict(tulip=dict(leaf='tulip',L=(.10,.155),n=20,l=.60,green=(.046,.088,.022),way='spiral'),maple=dict(leaf='maple',L=(.075,.115),n=26,l=.56,green=(.044,.080,.024),way='pairs'),oak=dict(leaf='oak',L=(.11,.17),n=21,l=.56,green=(.042,.080,.020),way='spiral'),beech=dict(leaf='beech',L=(.065,.10),n=32,l=.64,green=(.050,.096,.024),way='flat'))
def twig(kind,seed,fine):
    """a leafy twig. fine 0: true leaves; 1: simple leaves; 2: fewer, larger; 3: five clumps"""
    s=SPEC[kind];r=R_(seed*7+1);B=Bag();n=s['n'];L=s['l'];g=np.array(s['green']);bend=np.array([0,r.normal(0,.10),-.10+r.normal(0,.05)])
    ax=lambda t:np.stack([t*L,bend[1]*t*t*L*2,.06*t*L+bend[2]*t*t*L*1.6],-1);S=[]
    for k in range(3 if kind!='beech' else 4):                                                           # side shoots
        t0=.18+.62*(k+r.random())/4;a=(1 if k%2 else -1)*r.uniform(.6,1.0);S.append((t0,a,r.uniform(.45,.62)*(1-.5*t0)*L))
    P=[];Dn=[];Nn=[];Ln=[]
    def along(p,dr,l,m,c0):
        for i in range(m):
            t=(i+.65)/m;q=p(t);sd=1 if (i%2) else -1
            if s['way']=='flat':d=dr(t)*.55+np.array([0,sd*1.,0])@Rz(math.atan2(dr(t)[1],dr(t)[0])).T;nr=np.array([r.normal(0,.22),r.normal(0,.22),1.])
            elif s['way']=='pairs':d=dr(t)*.35+np.array([0,sd*1.,.15])@Rz(math.atan2(dr(t)[1],dr(t)[0])).T;nr=np.array([r.normal(0,.35),r.normal(0,.35),1.])
            else:f=i*2.4+c0;d=dr(t)*.5+np.array([0,math.cos(f),.45*math.sin(f)+.1]);nr=np.array([r.normal(0,.4),r.normal(0,.4),1.])
            if i==m-1:d=dr(1.)
            st=.18*r.uniform(.6,1.3) if kind!='beech' else .05;l_=r.uniform(*s['L'])*(1 if t<.85 else .8);d=U(d+r.normal(0,.18,3));P.append(q+d*l_*st+[0,0,-.05*l_]);Dn.append(d+[0,0,-.30]);Nn.append(nr+.35*d);Ln.append(l_)
    main=lambda t:ax(np.array(t));along(main,lambda t:U(np.array([1,bend[1]*t*4,.06+bend[2]*t*3.2])),L,max(4,int(n*.45)),0.)
    if fine<2:thread(B,ax(np.linspace(0,1,5 if fine==0 else 3)),.0042,.0014,TWIG,3)
    for t0,a,l in S:
        p0=main(t0);d0=np.array([math.cos(a),math.sin(a),.05+r.normal(0,.12)]);f=lambda t,p0=p0,d0=d0,l=l:p0+d0*l*t+np.array([0,0,-.12*l*t*t]);along(f,lambda t,d0=d0:U(d0+[0,0,-.24*t]),l,max(3,int(n*.55/len(S))),a*3)
        if fine==0:thread(B,np.array([f(0),f(.5),f(1)]),.0026,.001,TWIG,3)
    P,Dn,Nn,Ln=map(np.array,(P,Dn,Nn,Ln));m=len(P);col=g*np.exp(r.normal(0,.20,(m,1)))*(1+np.array([.16,.02,-.05])*r.normal(0,.55,(m,1)))
    if fine==2:k=np.arange(m)%2==0;P,Dn,Nn,Ln,col=P[k],Dn[k],Nn[k],Ln[k]*1.42,col[k]
    if fine==3:
        for i in range(5):a=i*2.4+r.random();q=np.array([L*(.25+.17*i),.16*math.cos(a)*L*1.4,.05*math.sin(a)]);N=U(np.array([r.normal(0,.35),r.normal(0,.35),1.]));s_=L*.30;M=basis(N,np.array([math.cos(a*2),math.sin(a*2),0.]));V=np.array([[0,-.7,0],[.62,0,.12],[0,.8,0],[-.62,0,.12]])*s_@M.T+q;B.add(V,[[0,1,2],[0,2,3]],np.array([[0,-.3,1],[-.35,0,1],[0,.3,1],[.35,0,1]])@M.T,g*math.exp(r.normal(0,.2)),LEAF)
        return B.out()
    M=basis(Nn,Dn)
    for i in range(len(P)):v,nn,f=leaf(s['leaf'],fine,r);B.add(v*Ln[i]@M[i].T+P[i],f,nn@M[i].T,col[i],LEAF)
    return B.out()
def Rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def spray(seed,fine):
    """a flat, drooping spray of hemlock, half a metre long"""
    r=R_(seed*11+3);B=Bag();L=.50;dr=.20;g=np.array([.021,.044,.022]);ax=lambda t:np.stack([t*L,0*t,-dr*t*t*L],-1)
    if fine==3:
        for i in range(3):
            t=.2+.3*i;w=L*.30*(1.1-t*.6);q=ax(np.array(t));B.add(q+np.array([[-.16*L,0,0],[.04*L,w,-.05*L],[.30*L,0,-.10*L],[.04*L,-w,-.05*L]]),[[0,1,2],[0,2,3]],[[0,0,1.],[0,.3,1],[.3,0,1],[0,-.3,1]],g*1.1*math.exp(r.normal(0,.2)),NEEDLE)
        return B.out()
    m=[22,13,8][fine];V=[];N=[];F=[];C=[];k=0
    if fine<2:thread(B,ax(np.linspace(0,1,4)),.0034,.0010,TWIG,3)
    for i in range(m):
        for s in(-1,1):
            if r.random()<.10:continue
            t=(i+.3+.4*r.random())/m;l=L*(.40*(1-t)**.8*min(1,t*5+.35)+.05)*r.uniform(.7,1.25);a=s*r.uniform(.70,.95);d=np.array([math.cos(a),math.sin(a),-.18-.25*t+r.normal(0,.10)]);p=ax(np.array(t));q=[2,1,1][fine];w=[.0085,.013,.024][fine]*r.uniform(.8,1.2)
            side=U(np.cross(d,[0,0,1.]));e=p+d*l;mid=(p+e)/2+[0,0,.03*l];c=g*math.exp(r.normal(0,.25))*(1+.5*np.array([0.,.5,1.]))[:,None]
            if fine==0:                                                                                 # the needles stand in two combs: teeth along both edges
                nt=5;z=np.linspace(0,1,nt+1)
                for j in range(nt):
                    a0=p+(e-p)*z[j];a1=p+(e-p)*z[j+1];ww=w*(1.25-.7*z[j]);tip=a0*.35+a1*.65+d*w*.7;V+=[a0,a0*.45+a1*.55,tip+side*ww*1.35,a0,a0*.45+a1*.55,tip-side*ww*1.35];F+=[[k,k+1,k+2],[k+3,k+4,k+5]];N+=[[0,0,1.]]*6;C+=[c[0]*(1+.5*z[j])]*6;k+=6
            else:V+=[p-d*.0+side*w*.5,p-side*w*.5,mid+side*w*1.2,mid-side*w*1.2,e];F+=[[k,k+1,k+2],[k+1,k+3,k+2],[k+2,k+3,k+4]];N+=[[0,0,1.]]*5;C+=[c[0]*1.,c[0]*1.,c[0]*1.2,c[0]*1.2,c[0]*1.5];k+=5
    N=np.array(N)+r.normal(0,.18,(len(N),3))*np.array([1,1,.2]);B.add(np.array(V),np.array(F),N,np.array(C),NEEDLE);return B.out()
def rosette(seed,fine):
    """great rhododendron: a ring of long leathery leaves at the end of a shoot"""
    r=R_(seed*13+5);B=Bag();n=[9,8,6,4][fine];g=np.array([.024,.052,.018]);
    if fine<2:thread(B,np.array([[-.10,0,-.04],[.0,0,0],[.05,0,.02]]),.005,.004,TWIG*1.2,3)
    for i in range(n):
        a=i*2*pi/n+r.normal(0,.2);dn=r.uniform(-.75,-.05);d=np.array([.25,math.cos(a),math.sin(a)]);d=U(d+[0,0,dn*.6]);u=U(np.array([1.,0,.45])+r.normal(0,.12,3));l=r.uniform(.11,.19)*(1.3 if fine==3 else 1);v,nn,f=leaf('long',min(fine,2),r);v=v*np.array([1.9 if fine>1 else 1.35,1,1]);M=basis(u,d);B.add(v*l@M.T+[.03,0,0]+d*.012,f,nn@M.T,g*math.exp(r.normal(0,.22)),LEAF)
    return B.out()
def raceme(seed,fine):
    """a hanging bunch of wisteria: from the origin down"""
    r=R_(seed*17+7);B=Bag();L=r.uniform(.26,.44);n=[74,40,16,6][fine];t=(np.arange(n)+.5)/n;t=t**.85;a=np.arange(n)*2.4+r.normal(0,.3,n);w=(.044*(1-t)**.7*np.minimum(1,.45+t*5)+.006);bx,by=r.normal(0,.06,2)
    if fine<2:thread(B,np.stack([bx*t[::4]*L,by*t[::4]*L,-t[::4]*L],-1),.0018,.0007,np.array([.09,.10,.05]),3)
    X=np.stack([np.cos(a)*w+bx*t*L,np.sin(a)*w+by*t*L,-t*L+r.normal(0,.004,n)],-1);out=np.stack([np.cos(a),np.sin(a),.25+0*a],-1);lo=np.array([.46,.335,.70]);hi=np.array([.24,.115,.46])
    for i in range(n):
        s=[.0125,.018,.034,.062][fine]*(1.12-.72*t[i])*r.uniform(.85,1.2);c=(lo*(1-t[i])+hi*t[i])*math.exp(r.normal(0,.20));M=basis(U(out[i]+r.normal(0,.3,3)),np.array([r.normal(0,.3),r.normal(0,.3),1.]))
        if fine==0:V=np.array([[0,-.35,.1],[.95,.35,.0],[.35,1.05,-.15],[-.35,1.05,-.15],[-.95,.35,0],[0,-.55,.75],[.42,-.25,.35],[-.42,-.25,.35]])*s;F=[[0,1,2],[0,2,3],[0,3,4],[5,6,7]];N=[[0,.2,1],[-.5,0,1],[-.2,-.3,1],[.2,-.3,1],[.5,0,1],[0,-.6,.8],[.3,-.5,.8],[-.3,-.5,.8]];cc=np.array([[1.25,1.2,1.0]]*1+[[1,1,1]]*4+[[.55,.45,.75]]*3)*c
        else:V=np.array([[0,-.9,.2],[.9,.1,0],[0,1.,0],[-.9,.1,0]])*s;F=[[0,1,2],[0,2,3]];N=[[0,-.5,1],[-.5,0,1],[0,.4,1],[.5,0,1]];cc=np.array([[.8,.75,.9],[1,1,1],[1.1,1.1,1.],[1,1,1]])*c
        B.add(V@M.T+X[i],F,np.array(N)@M.T,cc,BLOOM)
    return B.out()
def wisleaf(seed,fine):
    """the feathered leaf of wisteria: 11 leaflets"""
    r=R_(seed*19+9);B=Bag();L=.24;g=np.array([.050,.098,.026]);n=[11,11,7,3][fine];ax=lambda t:np.array([t*L,0,-.35*t*t*L])
    if fine<2:thread(B,np.array([ax(0),ax(.5),ax(1)]),.0014,.0007,g*1.2,3)
    for i in range(n):
        t=.28+.72*(i//2)/(n//2);s=1 if i%2 else -1;d=np.array([.45,s*1.,-.45]) if i<n-1 else np.array([1,0,-.6]);l=r.uniform(.050,.072)*(1 if fine<2 else 1.35 if fine==2 else 2.4);v,nn,f=leaf('beech',min(fine,2) if fine!=0 else (0 if seed%2 else 1),r);M=basis(U(np.array([.1,-s*.35,1.])+r.normal(0,.2,3)),U(d+r.normal(0,.15,3)));B.add(v*l@M.T+ax(t),f,nn@M.T,g*math.exp(r.normal(0,.18)),LEAF)
    return B.out()
def fern(seed,fine):
    r=R_(seed*23+11);B=Bag();g=np.array([.050,.098,.022]);n=[9,8,7,5][fine];V=[];F=[];N=[];C=[];k=0
    for i in range(n):
        a=i*2*pi/n+r.normal(0,.25);l=r.uniform(.45,.80);el=r.uniform(.75,1.2);m=[17,10,5,1][fine];d=np.array([math.cos(a),math.sin(a)]);sd=np.array([-d[1],d[0],0.]);p=lambda t:np.array([d[0]*l*(t*math.cos(el)+.55*t*t),d[1]*l*(t*math.cos(el)+.55*t*t),l*(math.sin(el)*t-.75*t*t)])
        if fine==3:w=.11;V+=[p(.05),p(.5)+sd*w,p(1.),p(.5)-sd*w];N+=[[d[0]*-.3,d[1]*-.3,1.]]*4;F+=[[k,k+1,k+2],[k,k+2,k+3]];C+=[g*math.exp(r.normal(0,.2))]*4;k+=4;continue
        c=g*math.exp(r.normal(0,.22))
        for j in range(m):
            t=(j+.6)/m;q=p(t);q1=p(min(t+.9/m,1.));w=l*.23*min(1,t*4+.25)*(1-t)**.75*r.uniform(.85,1.15)+.006;ah=(q1-q)
            for s in(-1,1):
                e=q+ah*.65+sd*s*w+[0,0,-.18*w];V+=[q-ah*.05,q+ah*.78,e];F+=[[k,k+1,k+2]];nn=U(np.array([-d[0]*.4+r.normal(0,.12),-d[1]*.4+r.normal(0,.12),1.])+sd*s*-.15);N+=[nn]*3;C+=[c*.8,c*.9,c*1.2];k+=3
    B.add(np.array(V),np.array(F),np.array(N),np.array(C),LEAF);return B.out()
# ------------------------------------------------------------------ skeletons
def grow(seed,H,Rc,base,shape,lean=0.,N=3600,step=.36,di=3.2,dk=.66,droop=0.):
    """space colonisation: points of light in the crown pull the branches towards them. → nodes, parents"""
    r=R_(seed);n=0;Q=[]
    while n<N:
        q=r.uniform(-1,1,(N*3,3));f=(q[:,2]+1)/2;w=shape(f);rho=np.hypot(q[:,0],q[:,1]);k=(rho<w)&(r.random(len(q))<.25+.75*(rho/np.maximum(w,1e-3))**1.2);Q.append(np.stack([q[k,0]*Rc,q[k,1]*Rc,(base+(1-base)*f[k])*H],1));n+=k.sum()
    A=np.concatenate(Q)[:N];lob=1+.16*np.sin(2*np.arctan2(A[:,1],A[:,0])+r.uniform(0,6))+.14*np.sin(3*np.arctan2(A[:,1],A[:,0])+A[:,2]*.35+r.uniform(0,6));A[:,:2]*=lob[:,None];sway=np.cumsum(np.cumsum(r.normal(0,.0016,(90,2)),0)+r.normal(0,.006,2),0)
    P=[np.zeros(3)];par=[-1];z=0.;i=0
    while z<H*(base+.10):z+=step;i+=1;P.append(np.array([*(sway[min(i,89)]),z]));par.append(len(P)-2)
    P=list(P);alive=np.ones(len(A),bool);kid={}
    for it in range(190):
        T=KD(np.array(P));d,j=T.query(A[alive],distance_upper_bound=di if it>4 else 9.);ok=np.isfinite(d)
        if not ok.any():break
        a=A[alive][ok];j=j[ok];pp=np.array(P);v=U(a-pp[j]);S=np.zeros((len(P),3));np.add.at(S,j,v);c=np.bincount(j,minlength=len(P));g=np.where(c>0)[0];new=0
        for q in g:
            dv=U(S[q]+np.array([0,0,.12-droop])+r.normal(0,.16,3));p=P[q]+dv*step*r.uniform(.8,1.1)
            if kid.get(q,0)>=3:continue
            if any(np.linalg.norm(P[m]-p)<step*.45 for m in kid.get((q,'l'),[])):continue
            P.append(p);par.append(q);kid[q]=kid.get(q,0)+1;kid.setdefault((q,'l'),[]).append(len(P)-1);new+=1
        T=KD(np.array(P[-new:])) if new else None
        if not new:break
        d,_=T.query(A[alive]);al=np.where(alive)[0];alive[al[d<dk]]=False
        if not alive.any():break
    return np.array(P),np.array(par)
def skeleton(P,par,r0,tip=.0045,ex=2.35):
    """how thick every node is, and the unbroken lines from fork to tip"""
    n=len(P);kids=[[] for _ in range(n)]
    for i in range(1,n):kids[par[i]].append(i)
    a=np.zeros(n);order=np.argsort(-np.arange(n))
    for i in order:
        a[i]=tip**ex if not kids[i] else sum(a[k] for k in kids[i])+(.0006**ex)
    rad=a**(1/ex)
    rad=tip*(rad/tip)**(math.log(r0/tip)/math.log(rad[0]/tip))
    L=[];st=[(0,-1)]
    while st:
        i,f=st.pop();c=[f] if f>=0 else [];q=i
        while True:
            c.append(q);ks=sorted(kids[q],key=lambda m:-rad[m])
            if not ks:break
            for m in ks[1:]:st.append((m,q))
            q=ks[0]
        L.append(np.array(c))
    return rad,L,kids
def smoothline(X,R,m):
    """a finer line through the nodes"""
    n=len(X);Q=np.vstack([2*X[0]-X[1],X,2*X[-1]-X[-2]]);t=np.linspace(0,n-1-1e-9,max(2,(n-1)*m+1));i=t.astype(int);f=(t-i)[:,None];a,b,c,d=Q[i],Q[i+1],Q[i+2],Q[i+3];return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3),np.interp(t,np.arange(n),R)
def limb(B,X,R,k,seed,flare=0.,bark=1.,tone=1.,stub=False):
    """a round, a little uneven limb with bark. uv in metres round and along"""
    r=R_(seed);T=U(np.gradient(X,axis=0));N=np.zeros_like(X);a=np.array([.83,.55,.02]);
    for i in range(len(X)):a=a-T[i]*(a@T[i]);a=a/(np.linalg.norm(a)+1e-9);N[i]=a
    M=np.cross(T,N);f=np.linspace(0,2*pi,k+1);s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]);Fm,Sm=np.meshgrid(f,s);w=1+.035*np.sin(2*Fm+r.uniform(0,6)+Sm*.25)+.03*np.sin(3*Fm+r.uniform(0,6)-Sm*.4)+.02*np.sin(5*Fm+Sm)
    if flare:
        z=np.maximum(Sm-.3,0);lo=np.zeros_like(Fm);nl=r.integers(5,8);aa=np.linspace(0,2*pi,nl,endpoint=False)+r.normal(0,.3,nl)
        for q in aa:lo=np.maximum(lo,r.uniform(.5,1.1)*np.exp(-(((Fm-q+pi)%(2*pi)-pi)/r.uniform(.20,.34))**2))
        w=w+flare*(np.exp(-z/.42)*(.15+.85*lo)+.16*np.exp(-z/1.4))
    Rr=R[:,None]*w;V=X[:,None]+np.cos(Fm)[...,None]*N[:,None]*Rr[...,None]+np.sin(Fm)[...,None]*M[:,None]*Rr[...,None];n=np.cos(Fm)[...,None]*N[:,None]+np.sin(Fm)[...,None]*M[:,None]
    m=len(X);i=np.arange(m*(k+1)).reshape(m,k+1);F=np.concatenate([np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:]],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,1:],i[1:,:-1]],-1).reshape(-1,3)]);uv=np.stack([Fm/(2*pi)*max(round(2*pi*R[0]/.5),1)*.5*bark if False else Fm*np.maximum(R[0],.02)*bark,Sm],-1)
    B.add(V,F,n,np.array([1.,1.,1.])*tone*.25,BARK,.75,uv.reshape(-1,2))
SH=dict(oval=lambda f:np.sqrt(np.maximum(1-((f-.46)/.56)**2,0)),tall=lambda f:np.sqrt(np.maximum(1-((f-.40)/.62)**2,0))*.95,broad=lambda f:np.minimum(1,(f*3.2+.25))*np.sqrt(np.maximum(1-np.maximum(f-.35,0)**2/.44,0)),egg=lambda f:np.sin(pi*np.clip(f*.86+.12,0,1))**.7)
def tree(seed,H,Rc,r0,base,shape,leafs,wist=0,vines=0,N=3600,dens=1.):
    """→ skeletons (three finenesses), twigs: kind, place, turn, size, open sky"""
    r=R_(seed+1000);P,par=grow(seed,H,Rc,base,SH[shape],N=N);rad,L,kids=skeleton(P,par,r0);S=[]
    for fine in range(3):
        B=Bag();cut=[.0,.016,.045][fine]
        for c in L:
            R=rad[c].copy()
            if len(c)>1 and c[0]!=0:R[0]=min(R[0],R[1]*1.25)                                             # a side branch does not start as thick as what it leaves
            if R.max()<cut or len(c)<2:continue
            k=np.argmax(R<cut) if fine and (R<cut).any() else len(R)
            if k<2:continue
            main=c[0]==0;X,Q=smoothline(P[c[:k]],R[:k],3 if (main and fine==0) else 2 if fine==0 else 1)
            if main and fine==0:Q=Q*(1+.02*np.sin(np.arange(len(Q))*1.3))
            limb(B,X,Q,(40 if main else int(np.clip(Q[0]*130,5,14))) if fine==0 else (14 if main else int(np.clip(Q[0]*60,3,8))) if fine==1 else (7 if main else 3),seed+int(c[-1]),flare=.60 if main else 0)
        S.append(B.out())
    HANG=[];nl=np.array([len(k) for k in kids]);ends=np.where((rad<.0115)&(np.arange(len(P))>8))[0];O=np.array([0,0,H*(base+(1-base)*.42)]);cr=np.array([Rc,Rc,H*(1-base)*.56]);TW=[]
    for i in ends:
        d=U(P[i]-P[par[i]]);dep=np.linalg.norm((P[i]-O)/cr);sky=np.clip(.10+.95*dep**2.4,.08,1)*np.clip(.62+.45*(P[i]-O)[2]/cr[2],.3,1.05)
        for j in range(3 if nl[i]==0 else 1+(r.random()<.55)):
            a=r.normal(0,.9)*(1 if nl[i]==0 else 1.6);e=U(Rz(a)@d+np.array([0,0,r.normal(.05,.25)])+.25*U((P[i]-O)/cr));up=U(np.array([0,0,1.])+.45*U((P[i]-O)/cr)*np.array([1,1,.4])+r.normal(0,.20,3));TW.append((0,r.integers(5),*P[i],*basis(up,e)[:,[1]].ravel(),*up,r.uniform(.82,1.25),sky))
    if wist:                                                                                             # wisteria that has climbed into the lower half: bunches of blossom under the branches, its own leaves among them
        lo=np.where((P[:,2]<H*(base+(1-base)*.66))&(rad<.05)&(np.hypot(P[:,0],P[:,1])>Rc*.30)&(np.arange(len(P))>8))[0];ce=r.integers(0,len(lo),14);w=np.min(np.linalg.norm(P[lo][:,None]-P[lo[ce]][None],axis=2),1);p=np.exp(-(w/1.6)**2)+.03;p/=p.sum()
        for i in lo[r.choice(len(lo),wist//6,p=p)]:                                                       # curtains: a thin vine hanging down, bunches all along it
            q=P[i]+r.normal(0,.12,3);l=r.uniform(.8,3.4)*r.random()**.4;dx=r.normal(0,.10,2);m=max(3,int(l/.17));t=np.linspace(0,1,7);HANG.append(np.stack([q[0]+dx[0]*t*l,q[1]+dx[1]*t*l,q[2]-t*l],1))
            for k in range(m):u=(k+r.random())/m;g=q+np.array([dx[0]*u*l,dx[1]*u*l,-u*l])+r.normal(0,.05,3)*[1,1,0];TW.append((1,r.integers(5),*g,1,0,0,r.normal(0,.10),r.normal(0,.10),1.,r.uniform(.8,1.7)*(1.1-.35*u),.95));a=r.uniform(0,6.28);(r.random()<.62) and TW.append((2,r.integers(4),*g,math.cos(a),math.sin(a),-.15,r.normal(0,.2),r.normal(0,.2),1.,r.uniform(.8,1.3),.75))
        for i in lo[r.choice(len(lo),int(wist*.5),p=p)]:q=P[i]+r.normal(0,.2,3);a=r.uniform(0,6.28);TW.append((2,r.integers(4),*q,math.cos(a),math.sin(a),-.1,r.normal(0,.2),r.normal(0,.2),1.,r.uniform(.9,1.5),.6))
        vines=max(vines,.6)
    if vines:                                                                                            # creeper on the trunk
        n=int(520*vines);z=r.uniform(.2,H*base*1.15,n)*r.random(n)**.35;a0=r.uniform(0,6.28);a=a0+.9*np.sin(z*.55+a0)+r.normal(0,.55,n);main=L[0];zz=P[main][:,2]
        for q,b in zip(z,a):c=np.array([np.interp(q,zz,P[main][:,0]),np.interp(q,zz,P[main][:,1]),q]);R=np.interp(q,zz,rad[main]);o=np.array([math.cos(b),math.sin(b),0]);TW.append((2 if wist else 3,r.integers(4),*(c+o*R*1.02),*U(o*.6+[r.normal(0,.5),r.normal(0,.5),-.35]),*U(o+[0,0,.5]),r.uniform(.45,.85),.55))
    if HANG:
        B=Bag();[limb(B,q,np.linspace(.006,.003,7),3,k) for k,q in enumerate(HANG)];V,A,F=B.out();s=S[0];S[0]=(np.concatenate([s[0],V]),np.concatenate([s[1],A]),np.concatenate([s[2],F+len(s[0])]))
    return S,np.array(TW,np.float32)
def hemlock(seed,H,Rc,r0,base=.14):
    r=R_(seed+2000);z=np.linspace(-.3,H,34);X=np.stack([np.cumsum(r.normal(0,.035,34)),np.cumsum(r.normal(0,.035,34)),z],1);X[:,:2]-=X[0,:2];Rr=r0*(1-np.clip(z/H,0,1))**.82+.012;S=[Bag(),Bag(),Bag()];[limb(b,*( (X,Rr) if i<2 else (X[::3],Rr[::3])),[30,12,6][i],seed,flare=[.45,.45,0][i]) for i,b in enumerate(S)];TW=[];n=int(H*4.6)
    for i in range(n):
        f=((i+.5)/n)**.94;h=H*(base+(1-base)*f);l=Rc*((1-f)**.80*r.uniform(.72,1.12)+.03);a=i*2.39996+r.normal(0,.35);d=np.array([math.cos(a),math.sin(a),0]);sd=np.array([-d[1],d[0],0]);o=np.array([np.interp(h,z,X[:,0]),np.interp(h,z,X[:,1]),h]);t=np.linspace(0,1,8);up=.20*(1-f)+.55*f**3;C=o+d*(t*l)[:,None]+np.array([0,0,1.])*((up*t-(.34+.12*(1-f))*t**2.1)*l)[:,None]+sd*(np.cumsum(r.normal(0,.018,8))*l)[:,None];br=np.linspace(.0085*l+.006,.0035,8)
        limb(S[0],C,br,5,seed*100+i);
        if l>1.2:limb(S[1],C[::2],br[::2],3,seed*100+i)
        m=max(2,int(l/.17))
        for j in range(m):
            t0=.16+.84*(j+r.random())/m;q=np.array([np.interp(t0,t,C[:,e]) for e in range(3)]);l2=l*.36*(1-t0*.72)*r.uniform(.6,1.2)+.12
            for s in(-1,1):
                b=s*r.uniform(.72,1.05);e=d*math.cos(b)+sd*math.sin(b);k=max(1,int(l2/.36+.5))
                for g in range(k):
                    p=q+e*(g/k)*l2+[0,0,-.22*((g/k)*l2)**1.3];TW.append((4,r.integers(5),*p,*U(e+d*.35*r.random()+[0,0,-.12-.32*g/k+r.normal(0,.08)]),*U(np.array([d[0]*.15,d[1]*.15,1.])+r.normal(0,.10,3)),r.uniform(.75,1.2),np.clip(.14+.86*t0**1.5,0,1)*(.55+.5*f)))
        TW.append((4,r.integers(5),*C[-2],*U(d+[0,0,-.4]),0,0,1,r.uniform(.7,1.),1.))
    return [b.out() for b in S],np.array(TW,np.float32)
def shrub(seed):
    r=R_(seed+3000);S=[Bag(),Bag(),Bag()];TW=[]
    for s in range(r.integers(8,12)):
        a=r.uniform(0,6.28);l=r.uniform(1.4,2.5);d=np.array([math.cos(a)*r.uniform(.25,.95),math.sin(a)*r.uniform(.25,.95),1.]);p=np.array([r.normal(0,.2),r.normal(0,.2),-.1]);X=[p];n=9
        for i in range(n):d=U(d+r.normal(0,.22,3)+[0,0,-.02]);X.append(X[-1]+d*l/n)
        X=np.array(X);limb(S[0],X,np.linspace(.024,.008,n+1),6,seed+s);limb(S[1],X[::3],np.linspace(.024,.008,n+1)[::3],3,seed+s)
        for j in range(r.integers(7,12)):
            i=r.integers(3,n+1);e=U(np.array([r.normal(0,1),r.normal(0,1),r.uniform(.1,.9)]));l2=r.uniform(.25,.75);Y=np.array([X[i],X[i]+e*l2*.55+[0,0,.03],X[i]+e*l2+[0,0,.10*l2]]);limb(S[0],Y,np.array([.010,.007,.005]),4,seed+s*9+j)
            for k in range(r.integers(3,6)):q=Y[2] if k==0 else Y[1]+(Y[2]-Y[1])*r.random()+r.normal(0,.10,3);u=U(e*.7+[0,0,.8]+r.normal(0,.45,3));TW.append((5,r.integers(5),*q,*u,*U(np.array([0,0,1.])+r.normal(0,.3,3)-u*.3),r.uniform(.8,1.3),np.clip(.25+.35*q[2]+.12*np.hypot(q[0],q[1]),.2,1)))
    S[2].add(np.zeros((3,3)),[[0,1,2]],np.ones((3,3)),.1,BARK);return [b.out() for b in S],np.array(TW,np.float32)
def farmesh(TW,sk,seed,H,Rc,base,green,kind=LEAF,n=230):
    """the whole tree for the distance: clumps where its twigs sit"""
    r=R_(seed);k=r.choice(len(TW),min(n,len(TW)),replace=False);T=TW[k];B=Bag();s=.72*math.sqrt(len(TW)/2600)*math.sqrt(230/n)*Rc/6
    for t in T:
        N=U(t[8:11]+r.normal(0,.35,3)+.35*U(t[2:5]-np.array([0,0,H*(base+(1-base)*.42)])));M=basis(N,r.normal(0,1,3));w=s*r.uniform(.7,1.35)*(.8 if kind==NEEDLE else 1);V=np.array([[0,-1,-.12],[.9,-.1,.10],[.2,1,-.12],[-.9,.25,.1]])*w@M.T+t[2:5];c=np.array(green)*math.exp(r.normal(0,.24));B.add(V,[[0,1,2],[0,2,3]],np.array([[0,-.45,1],[.45,0,1],[0,.45,1],[-.45,0,1]])@M.T,(np.array([.34,.23,.46])*.8 if t[0]==1 else c),BLOOM if t[0]==1 else kind,np.clip(t[12],.1,1))
    if sk is None:b=Bag();z=np.linspace(0,H*.86,5);limb(b,np.stack([0*z,0*z,z],1),np.linspace(.018,.004,5)*H,5,1);sk=b.out()
    V,A,F=sk;b=Bag();b.V=[V]+B.V;b.A=[A]+B.A;b.F=[F]+[f+len(V) for f in B.F];return b.out()
# ------------------------------------------------------------------ the whole nursery. the numbers of the old kinds (trees.py KIND) stay: 0-3 broad-leaved, 4 5 hemlock, 6 bush, 7 8 with wisteria. each comes three times
KIND=[dict(H=33.,Rc=6.2,r0=.62,base=.42,shape='tall',leafs='tulip'),dict(H=29.,Rc=6.8,r0=.50,base=.36,shape='broad',leafs='maple'),dict(H=36.,Rc=5.8,r0=.70,base=.50,shape='oval',leafs='oak'),dict(H=25.,Rc=5.4,r0=.36,base=.34,shape='egg',leafs='beech'),dict(fir=1,H=34.,Rc=4.3,r0=.42),dict(fir=1,H=27.,Rc=3.7,r0=.33),dict(shrub=1),dict(H=24.,Rc=6.6,r0=.45,base=.30,shape='broad',leafs='oak',wist=950),dict(H=30.,Rc=6.6,r0=.55,base=.34,shape='egg',leafs='tulip',wist=1050)]
FAM=['tulip','raceme','wisleaf','wisleaf','spray','rosette']                                             # what a twig entry's first number means (0: the tree's own leaves)
TW_MESH=[('twig',k,5) for k in('tulip','maple','oak','beech')]+[('raceme',None,5),('wisleaf',None,4),('spray',None,5),('rosette',None,5),('fern',None,5)]
def build():
    os.makedirs(D,exist_ok=True);o={};k=0;start={}
    for f,a,n in TW_MESH:
        start[(f,a)]=k
        for v in range(n):
            for l in range(4):V,A,F=(globals()[f](a,v,l) if a else globals()[f](v,l));o[f'V{k}_{l}'],o[f'A{k}_{l}'],o[f'F{k}_{l}']=V,A,F
            k+=1
        print(f,a,[len(o[f'F{k-1}_{l}']) for l in range(4)],flush=True)
    base={1:start[('raceme',None)],2:start[('wisleaf',None)],3:start[('wisleaf',None)],4:start[('spray',None)],5:start[('rosette',None)]};o['fern0']=np.array(start[('fern',None)])
    for i,q in enumerate(KIND):
        for v in range(3):
            q_={a:b for a,b in q.items() if a not in('fir','shrub')};r=R_(i*10+v);sd=100*i+17*v+5;t=dict(q_)
            if 'H' in t and v:t['Rc']*=r.uniform(.90,1.12);t['H']*=r.uniform(.95,1.05)
            if q.get('fir'):S,T=hemlock(sd,**t);g=(.024,.050,.024)
            elif q.get('shrub'):S,T=shrub(sd);g=(.030,.060,.018)
            else:S,T=tree(sd,**t,vines=[.0,.5,0][v]);g=SPEC[t['leafs']]['green']
            T=T.copy();m0=T[:,0]==0
            if q.get('leafs'):T[m0,1]+=start[('twig',q['leafs'])]
            for a,b in base.items():T[(T[:,0]==a),1]+=b
            H=t.get('H',2.4);kd=NEEDLE if q.get('fir') else LEAF;z_=q.get('shrub');far=[farmesh(T,None if not z_ else S[2],sd+k,H,t.get('Rc',1.6),t.get('base',.1),g,kd,n) for k,n in enumerate((120,40) if z_ else (1100,240))];j=i*3+v
            for l,(V,A,F) in enumerate(S+far):o[f'SV{j}_{l}'],o[f'SA{j}_{l}'],o[f'SF{j}_{l}']=V,A,F
            o[f'T{j}']=T.astype(np.float32);print('tree',i,v,'branches',[len(s[2]) for s in S],'twigs',len(T),'far',[len(m[2]) for m in far],flush=True)
    np.savez(D+'flora.npz',**o);print(round(os.path.getsize(D+'flora.npz')/1e6),'MB')
if __name__=='__main__':build()
