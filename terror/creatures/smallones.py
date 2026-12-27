"""the two small ones who play along: the BIRD (a brown dipper with a white bib) and the SNAIL. both can duck, peep and look.

   from smallones import *
   b=Bird();  v,f=b.pose(at,yaw, turn=.4, crouch=.3, **duck(T,12.4))          for show(things=[(v,f)])
   s=Snail(); v,f=s.pose(at,yaw, stalks=(1,.4), look=place, **sduck(T,12.4))
   every knob is written down at pose(). helpers (hop, peep, duck, bow, fidget, crawl ...) are functions of time that give knobs; put several together with mixed(a,b,...)."""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../engine']
import numpy as np
from terror import _cones,_ball,rot
from things8 import join,moved
A=np.array
def _ss(a,b,x):k=np.clip((np.asarray(x,float)-a)/(b-a),0.,1.);return k*k*(3-2*k)
def _un(v):v=np.asarray(v,float);return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def _smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def _ell(p,c,r,x=0.):
    q=(p-A(c,float))@rot(0,x,0);r=A(r,float);k0=np.linalg.norm(q/r,axis=1);k1=np.linalg.norm(q/(r*r),axis=1);return k0*(k0-1)/(k1+1e-9)
def _cap(p,a,b,ra,rb):
    a,b=A(a,float),A(b,float);ab=b-a;t=np.clip((p-a)@ab/(ab@ab),0,1);return np.linalg.norm(p-a-t[:,None]*ab,axis=1)-(ra+(rb-ra)*t)
def _turn(ax,an):
    """many small turns at once: axis (3) and angles (n) -> (n,3,3)"""
    ax=_un(ax);an=np.atleast_1d(an);K=A([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)[None]+np.sin(an)[:,None,None]*K+(1-np.cos(an))[:,None,None]*(K@K)
def _axis(R):
    """a turn as an axis and an angle"""
    c=np.clip((np.trace(R)-1)/2,-1,1);a=math.acos(c)
    if a<1e-6:return A([0,1.,0]),0.
    v=A([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*math.sin(a)+1e-12);return v,a
def _tube(c,r,col,rough,kind=0,n=10,cap=True):
    """a round rod along the points c, r wide at each"""
    c=np.asarray(c,float);m=len(c);r=np.broadcast_to(np.asarray(r,float),(m,));tg=_un(np.gradient(c,axis=0));u=np.cross(tg,A([.31,.17,.93]));u=_un(u);w=np.cross(tg,u);an=np.arange(n)/n*2*np.pi;nr=np.cos(an)[None,:,None]*u[:,None]+np.sin(an)[None,:,None]*w[:,None];o=np.zeros((m*n,12),np.float32);o[:,:3]=(c[:,None]+nr*r[:,None,None]).reshape(-1,3);o[:,3:6]=nr.reshape(-1,3);co=np.asarray(col,float);o[:,6:9]=np.repeat(np.broadcast_to(co,(m,3)),n,0);o[:,9]=rough;o[:,11]=kind;i=np.arange(m-1)[:,None]*n+np.arange(n)[None];j=np.arange(m-1)[:,None]*n+(np.arange(n)[None]+1)%n;f=np.concatenate([np.stack([i.ravel(),j.ravel(),i.ravel()+n],1),np.stack([j.ravel(),j.ravel()+n,i.ravel()+n],1)])
    if cap:
        e=np.zeros((2,12),np.float32);e[:,:3]=c[[0,-1]];e[:,3:6]=[-tg[0],tg[-1]];e[:,6:9]=np.broadcast_to(co,(m,3))[[0,-1]];e[:,9]=rough;e[:,11]=kind;k=np.arange(n);q=m*n;f=np.concatenate([f,np.stack([0*k+q,(k+1)%n,k],1),np.stack([0*k+q+1,(m-1)*n+k,(m-1)*n+(k+1)%n],1)]);o=np.concatenate([o,e])
    return o,f
def _grid(P,N,col,rough,kind=0,wrap=False):
    """a skin through a grid of points (m,n,3)"""
    m,n=P.shape[:2];o=np.zeros((m*n,12),np.float32);o[:,:3]=P.reshape(-1,3)
    j=np.arange(n if wrap else n-1);k=(j+1)%n;i=np.arange(m-1)[:,None]*n;a,b=(i+j[None]).ravel(),(i+k[None]).ravel();f=np.concatenate([np.stack([a,b,a+n],1),np.stack([b,b+n,a+n],1)])
    if N is None:
        Q=o[:,:3].astype(float);fn=np.cross(Q[f[:,1]]-Q[f[:,0]],Q[f[:,2]]-Q[f[:,0]]);N=np.zeros_like(Q)
        for q in range(3):
            for ax in range(3):N[:,ax]+=np.bincount(f[:,q],fn[:,ax],len(Q))
        N=_un(N)
    o[:,3:6]=np.asarray(N).reshape(-1,3);o[:,6:9]=np.asarray(col).reshape(-1,3) if np.ndim(col)>1 else col;o[:,9]=np.asarray(rough).reshape(-1) if np.ndim(rough) else rough;o[:,11]=kind;return o,f
# =================================================================== THE BIRD
NECK=A([0,.086,.022]);HEADC=A([0,.1015,.0405]);HIP=A([0,.047,-.004]);EYEB=A([.0201,.1066,.0565]);EYER=.0060;GAPE=A([0,.0990,.0630]);TAILP=A([0,.0640,-.0440]);SHO=A([.0330,.0790,.0260]);UPN=A([0,.80,.60])
def _bird_skin(p):
    s=_ell(p,(0,.0565,-.009),(.0366,.0300,.0500),-.10);s=_smin(s,_ell(p,(0,.0662,.0265),(.0358,.0352,.0365)),.011);s=_smin(s,_cap(p,(0,.0715,.003),(0,.0955,.037),.0215,.0235),.009);s=_smin(s,_cap(p,(0,.0575,-.030),(0,.0610,-.058),.0185,.0080),.010);return _smin(s,_ell(p,HEADC,(.0272,.0258,.0285)),.009)
_BELLY=A([[0,.0265,-.010],[0,.0290,.020],[0,.0270,.005],[0,.0310,-.030],[0,.0350,.035],[0,.0400,.046],[0,.0480,.056],[.018,.0300,.005],[-.018,.0300,.005],[.018,.031,-.015],[-.018,.031,-.015]])
def _grad(fn,p,e=.0004):return _un(np.stack([fn(p+d)-fn(p-d) for d in np.eye(3)*e],1))
def _lay(fn,p,h,n=4):
    """put points on the skin, h above it"""
    for _ in range(n):p=p-_grad(fn,p)*(fn(p)-h)[:,None]
    return p
def _sow(v,f,nm,space,r,tries=9):
    """places for feathers, evenly spread. space(points) = how far apart"""
    ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1);d0=space(v[f].mean(1));w=ar/d0**2;n=int(w.sum()*.5*tries);k=r.choice(len(f),n,p=w/w.sum());b=r.dirichlet([1,1,1],n);p=(v[f[k]]*b[:,:,None]).sum(1);q=_un((nm[f[k]]*b[:,:,None]).sum(1));d=space(p);h=d.max();G={};keep=[];C=np.floor(p/h).astype(int);pl=p.tolist();dl=d.tolist();cl=C.tolist()
    for i in range(n):
        x,y,z=pl[i];cx,cy,cz=cl[i];d2=dl[i]**2;ok=True
        for a in(cx-1,cx,cx+1):
            for b_ in(cy-1,cy,cy+1):
                for c in(cz-1,cz,cz+1):
                    for j in G.get((a,b_,c),()):
                        u=pl[j]
                        if (u[0]-x)**2+(u[1]-y)**2+(u[2]-z)**2<d2:ok=False;break
                    if not ok:break
                if not ok:break
            if not ok:break
        if ok:keep.append(i);G.setdefault((cx,cy,cz),[]).append(i)
    return p[keep],q[keep]
_FU=A([0.,.22,.48,.74,.93]);_FW=A([.50,.88,1.,.84,.46])
def _feather(r,n,fringe=8,rows=(_FU,_FW),fray=1.,cols=(-1.,0.,1.)):
    """one soft feather, n times: along 0..1, across -1..1 (times the width), and its triangles. the end is frayed"""
    U,W=rows;m,c=len(U),len(cols);u=np.repeat(U,c);v=np.tile(cols,m)*np.repeat(W,c);i=(np.arange(m-1)[:,None]*c+np.arange(c-1)[None]).ravel();f=[np.stack([i,i+1,i+c],1),np.stack([i+1,i+c+1,i+c],1)];ph=np.linspace(-1.25,1.25,fringe);bu=U[-1]-.16+.17*np.cos(ph);bv=W[-1]*1.35*np.sin(ph);u=np.tile(u,(n,1));v=np.tile(v,(n,1));q=r.random((n,fringe,2));L=(.13+.17*q[...,0])*fray;tu=bu+np.cos(ph*.7)*L;tv=bv+np.sin(ph*.7)*L*1.3+(q[...,1]-.5)*.12*fray;w=.10;px,py=np.cos(ph*.7)*w,-np.sin(ph*.7)*w
    b=c*m+np.arange(fringe)*3;f.append(np.stack([b,b+1,b+2],1));fu=np.stack([bu+py+0*tu,bu-py+0*tu,tu],-1).reshape(n,-1);fv=np.stack([bv-px+0*tu,bv+px+0*tu,tv],-1).reshape(n,-1);return np.concatenate([u,fu],1),np.concatenate([v,fv],1),np.concatenate(f)
class Bird:
    """a dipper, 13 cm tall and 18 long at size 1 (it is shown at 1.5: that is how big it is in "You Can't See Me"). faces +z"""
    def __init__(s,seed=7,fine=1.):
        from skimage.measure import marching_cubes
        r=np.random.default_rng(seed);s.r=r;h=.0019;lo=A([-.052,.012,-.085]);n=(A([.104,.130,.170])/h).astype(int);G=np.stack(np.meshgrid(*[np.arange(k)*h for k in n],indexing='ij'),-1).reshape(-1,3)+lo;v,f,_,_=marching_cubes(_bird_skin(G).reshape(n).astype(np.float32),0.,spacing=(h,)*3);v=v+lo;f=f.astype(np.int64);nm=_grad(_bird_skin,v)
        s.sv,s.sf,s.sn=v,f,nm;c,_=s._cloth(v,nm);s.sc=c*.75
        space=lambda p:(.00180+.00115*_ss(.030,.044,np.linalg.norm(p-HEADC,axis=1))+.0004*_ss(.0,-.04,p[:,2]))/fine
        P,N=_sow(v,f,nm,space,r);E=np.stack([EYEB*A([-1,1,1]),EYEB]);de=np.min([np.linalg.norm(P-e,axis=1) for e in E],0);bk=np.linalg.norm((P-GAPE-A([0,.0012,.0040]))/A([.0075,.0062,.0080]),axis=1);k=(de>EYER*1.12)&(bk>.62);P,N,de,bk=P[k],N[k],de[k],bk[k]
        T=s._flow(P,N);S=np.cross(T,N);d=space(P);hd=1-_ss(.026,.040,np.linalg.norm(P-HEADC,axis=1));n=len(P);L=d*(3.5+.9*r.random(n))*(1+.25*hd);W=d*(.98-.20*hd)*(.9+.2*r.random(n))
        near=np.clip((de-EYER*1.1)/.006,0,1);s.nr=np.minimum(near,np.clip((bk-.55)/1.3,0,1));L*=.45+.55*near;L*=np.where(bk<1.7,.36+.64*(bk-.62)/1.08,1.);W*=np.where(bk<1.3,.70+.30*(bk-.62)/.68,1.)
        U,V,F=_feather(r,n);s.nf=n;m=U.shape[1];jit=r.normal(size=n)*.10;ca,sa=np.cos(jit),np.sin(jit);T2=T*ca[:,None]+S*sa[:,None];S2=S*ca[:,None]-T*sa[:,None]
        x=P[:,None]+T2[:,None]*(U*L[:,None])[...,None]+S2[:,None]*(V*W[:,None])[...,None];hh=(-.00025+U*(.00135+.0006*r.random(n)[:,None])*(d/.0024)[:,None]-.00035*V**2*(1+U));x=_lay(_bird_skin,x.reshape(-1,3),hh.reshape(-1),3).reshape(n,m,3)-P[:,None];s.loc=np.stack([(x*S[:,None]).sum(-1),(x*T[:,None]).sum(-1),(x*N[:,None]).sum(-1)],-1).astype(np.float32)
        nn=np.stack([.55*V,-.10-.10*U,1.+0*U],-1);s.lon=_un(nn).astype(np.float32);C,W_=s._cloth(P+T*(L*.5)[:,None],N);C=C*(.80+.40*r.random(n))[:,None]*(1+.05*r.normal(size=(n,3)));fr=np.arange(m)>=15;dep=(.50+.55*U)*np.where(fr,1.10,1.);s.fc=np.clip(C[:,None]*dep[...,None],0,.86).astype(np.float32);s.fP,s.fT,s.fS,s.fN=P,T,S,N;s.fF=(F[None]+(np.arange(n)*m)[:,None,None]).reshape(-1,3);s.fm=m;s.jl=r.random(n);s.hd=hd
        # fine down between the feathers, so that no edge is hard
        k=r.choice(len(f),int(7000*fine));b=r.dirichlet([1,1,1],len(k));p=(v[f[k]]*b[:,:,None]).sum(1);q=_un((nm[f[k]]*b[:,:,None]).sum(1));ok=(np.min([np.linalg.norm(p-e,axis=1) for e in E],0)>EYER*1.25)&(np.linalg.norm((p-GAPE-A([0,.0012,.0040]))/A([.0075,.0062,.0080]),axis=1)>.70);p,q=p[ok],q[ok];t=s._flow(p,q);n=len(p);d=_un(t*.9+q*.42+r.normal(size=(n,3))*.22);sd=_un(np.cross(d,r.normal(size=(n,3))));c,_=s._cloth(p,q);hh=1-_ss(.026,.040,np.linalg.norm(p-HEADC,axis=1));o,g=_cones(p,d,sd,(.0052-.0014*hh)*(.7+.6*r.random(n)),np.full(n,.00017),t*.35-q*.35,c*.8,np.clip(c*1.45+.01,0,.88),.5,15,3,3);s.dv,s.dF=o,g;s.dP,s.dT,s.dN=p,t,q;s.dS=np.cross(t,q);k=len(o)//n;x=o[:,:3].reshape(n,k,3)-p[:,None];s.dl=np.stack([(x*a[:,None]).sum(-1) for a in(s.dS,s.dT,s.dN)],-1);x=o[:,3:6].reshape(n,k,3);s.dn=np.stack([(x*a[:,None]).sum(-1) for a in(s.dS,s.dT,s.dN)],-1)
        s._wing(r);s._tail(r)
    # ---- colours and lie of the feathers
    def _cloth(s,p,n):
        """brown head, white bib, a rust band, dark belly and back"""
        x,y,z=np.abs(p[:,0]),p[:,1],p[:,2];r=np.random.default_rng(3);wob=(.0022*np.sin(x*520+z*340)+.0016*np.sin(y*700+x*300))*(1-_ss(.052,.062,z));brown=A([.082,.031,.021]);nape=A([.052,.027,.023]);white=A([.80,.77,.69]);rust=A([.29,.066,.018]);dark=A([.030,.022,.023]);back=A([.036,.031,.034])
        top=np.minimum(.0975-.62*(.058-z)-.10*np.maximum(x-.018,0),.0985)+wob;low=.0485+.16*np.maximum(.050-z,0)+wob;bib=(z>.0135)&(y<top)&(y>low);head=_ss(-.004,.022,(p-NECK)@UPN);c=back+(nape-back)*_ss(-.02,.02,z)[:,None];c=c+(brown-c)*head[:,None];k=_ss(-.018,.022,z)*(1-_ss(.050,.058,y));c=np.where((y<=low)[:,None]|((z<=.0135)&(y<.055))[:,None],dark+(rust-dark)*(k*_ss(.024,.036,y+.10*np.maximum(z,0)))[:,None],c);c=np.where(bib[:,None],white,c);return c,bib
    def _flow(s,p,n):
        """which way they lie: away from the beak on the head, down the chest, back along the body, round the eye"""
        a=p-GAPE-A([0,.001,-.004]);w=(1-_ss(.022,.046,np.linalg.norm(p-HEADC,axis=1)))[:,None];g=_un(a)*w+(1-w)*_un(A([0,-.42,-1.]))
        for e in(EYEB*A([-1,1,1]),EYEB):d=p-e;l=np.linalg.norm(d,axis=1,keepdims=True);g=g+_un(d)*1.5*np.exp(-(l/.0085)**2)
        g=g-n*(g*n).sum(1,keepdims=True);return _un(g)
    # ---- wings: laid out flat (p along, q across), then wrapped round the body
    def _wing(s,r):
        U,V,C,F,B,D,H,b=[],[],[],[],[],[],[],0;s.wA=[];grey=A([.034,.035,.041]);rows=(A([0.,.12,.45,.76,.90,.985]),A([.55,.9,1.,.88,.62,.20]))
        def lay(base,tip,wd,h,col,spread,rw=rows,fr=7,edge=1.,fray=.35,root=1.):
            nonlocal b
            n=len(base);u,v,f=_feather(r,n,fr,rw,fray,(-1.,-.78,-.12,0.,.12,.78,1.));d=tip-base;L=np.linalg.norm(d,axis=1);an=np.arctan2(d[:,1],d[:,0]);m=u.shape[1];U.append((u*L[:,None]).ravel());V.append((v*wd[:,None]).ravel());B.append(np.repeat(base,m,0));D.append(np.repeat(np.stack([an,spread],1),m,0));H.append((h[:,None]*(root+(1-root)*_ss(0,.5,u))+.0010*u-.0011*v**2*(.4+.6*u)).ravel());q=np.abs(v);wf=np.maximum(np.interp(u,rw[0],rw[1]),.2);e_=np.clip(np.maximum(q/wf-.78,(u-.93)*3)/.22,0,1);sh=(.60+.30*u)*(1-.30*np.exp(-(q/.09)**2));c=col[:,None]*sh[...,None]*(1+1.15*edge*e_[...,None]*(.4+.6*u[...,None]));C.append(c.reshape(-1,3));F.append((f[None]+(np.arange(n)*m)[:,None,None]).reshape(-1,3)+b);b+=n*m
        brn=A([.044,.027,.023]);n=10;t=np.linspace(0,1,n);j=r.normal(size=n);base=np.stack([.024+.006*t,-.0125+.0255*t],1);tip=np.stack([.1150-.050*t**.9+.0015*j,-.0015-.0060*np.sin(t*3.1)+.0170*t**1.4],1);lay(base,tip,.0043+.0014*t,.0004+.0030*t,grey*(.62+.22*r.random(n))[:,None],-(1-t)*.95+.15,edge=1.2,fray=.16)          # the long ones
        n=9;t=np.linspace(0,1,n);j=r.normal(size=(2,n));base=np.stack([.0150+.003*t,-.0155+.031*t],1);lay(base,base+np.stack([.0330-.007*t+.0012*j[0],.0055*(1-2*t)+.001],1),np.full(n,.0036),.0038+.0014*t+.0002*j[1],grey*(.72+.30*r.random(n))[:,None],-(1-t)*.55+.1,fray=.4,edge=1.)
        for k,(p0,L,w,n) in enumerate(((.0125,.0170,.0026,15),(.0070,.0150,.0024,16),(.0020,.0130,.0022,16),(-.0025,.0115,.0021,15),(-.0058,.0105,.0023,14),(-.0080,.0085,.0024,13))):          # small ones, row over row, browner toward the shoulder
            n+=4;t=np.linspace(-1,1,n);t=.5+.5*np.sign(t)*np.abs(t)**.72;j=r.normal(size=n);q=(-.0190+.038*t)*(1-.07*k-.06*(k==4)-.10*(k==5));pp=p0+.012*np.abs(2*t-1)**2.2+.0011*j;base=np.stack([pp,q],1);mx=min(.16*k,.8);lay(base,base+np.stack([L*(1+.15*r.normal(size=n)),-.16*q+.0008*r.normal(size=n)],1),w*(1+.40*np.abs(2*t-1)**2),np.full(n,.0046+.0005*min(k,3))+.0004*r.random(n),(grey*(1-mx)+brn*mx)*(.62+.55*r.random(n))[:,None],-(1-t)*.3,fr=8,fray=.9,edge=.5,root=(1,1,1,.7,.35,.05)[k])
        s.wU,s.wV,s.wB,s.wD,s.wH=np.concatenate(U),np.concatenate(V),np.concatenate(B),np.concatenate(D),np.concatenate(H);s.wC=np.concatenate(C).astype(np.float32);s.wF=np.concatenate(F)
        # the hand underneath: a flat mitten, so that nothing shines through
        a=np.linspace(0,1,18);q=np.linspace(-1,1,13);pa=-.0050+.0665*a;hw=np.maximum(.0168*np.clip(np.minimum(a*6,1),0,1)**.5*(1-.62*a**1.5)*np.clip((1-a)*8,0,1)**.5,.0002);P=np.stack(np.broadcast_arrays(pa[:,None],q[None]*hw[:,None]+(.0050*a**1.5)[:,None]),-1);s.hP=P
    def _wrap(s,p,q,h):
        """from the flat wing to the closed wing on its right side (+x)"""
        k=np.clip(p/.108,-.1,1.05);a,b,c=A([.0325,.0735,.0390]),A([.0590,.0725,-.0060]),A([.0085,.0625,-.0830]);m=a*((1-k)**2)[...,None]+b*(2*k*(1-k))[...,None]+c*(k**2)[...,None];tg=_un(2*(1-k)[...,None]*(b-a)+2*k[...,None]*(c-b));up=A([-.20,.98,.08]);up=_un(up-tg*(tg@up)[...,None]);out=np.cross(up,tg);out=out*np.sign(out[...,:1]+1e-9);R=.034-.010*k;an=q/R;x=m+up*(np.sin(an)*R)[...,None]+out*((np.cos(an)-1)*R+h)[...,None];n=out*np.cos(an)[...,None]+up*np.sin(an)[...,None]
        e=.0030+h-_bird_skin(x.reshape(-1,3)).reshape(h.shape);return x+n*(.5*(e+np.sqrt(e*e+.0010**2)))[...,None],n,tg,up          # never into the body
    def _wings(s,lift,spread,flap):
        """both wings, in the body's own space"""
        L=[];an=s.wD[:,0]+s.wD[:,1]*spread;c,q=np.cos(an),np.sin(an);k=1+.10*spread;p=s.wB[:,0]+c*s.wU*k-q*s.wV;w=s.wB[:,1]+q*s.wU*k+c*s.wV;x,n,tg,up=s._wrap(p,w,s.wH);cam=(s.wV/.0036)[:,None];n=_un(n+(-q[:,None]*tg+c[:,None]*up)*np.clip(cam,-1.2,1.2)*.30);o=np.zeros((len(x),12),np.float32);o[:,:3]=x;o[:,3:6]=n;o[:,6:9]=s.wC;o[:,9]=.55;o[:,11]=15;H=s.hP;L=[(o,s.wF)]
        for h,sg in((.0002,1),(-.0022,-1)):x,n,_,_=s._wrap(H[...,0],H[...,1],np.full(H.shape[:2],h));L.append(_grid(x,n*sg,A([.034,.029,.029]) if sg>0 else A([.050,.042,.041]),.7,15))
        v,f=join(L);out=[]
        for side,(li,fl) in zip((-1,1),zip(lift,flap)):
            R=rot(-.42*li,.50*li,0)@rot(0,0,.80*li+fl);o=v.copy();o[:,:3]=(v[:,:3]-SHO)@R.T+SHO+A([.004*li,.004*li,0]);o[:,3:6]=v[:,3:6]@R.T
            if side<0:o[:,[0,3]]*=-1
            out.append((o,f))
        return join(out)
    def _tail(s,r):
        n=11;t=np.linspace(-1,1,n);u,v,f=_feather(r,n,7,(A([0.,.3,.65,.90,.98]),A([.60,.85,1.,.95,.72])),.12);m=u.shape[1];s.tu,s.tv,s.tt=u,v,t;s.tF=(f[None]+(np.arange(n)*m)[:,None,None]).reshape(-1,3);q=np.abs(v);c=A([.030,.031,.036])[None,None]*(.65+.5*u+.35*np.clip((q-.7)*3,0,1))[...,None]*(.8+.4*r.random(n))[:,None,None];s.tC=c.reshape(-1,3)
    def _tails(s,flick,fan):
        t=s.tt[:,None];a=t*(.17+.50*fan);L=.0560-.005*np.abs(t)**2;x=np.sin(a)*s.tu*L+np.cos(a)*s.tv*.0058*(1+.7*fan)+t*.0060;z=-np.cos(a)*s.tu*L+np.sin(a)*s.tv*.0058*(1+.7*fan);y=-.0026*np.abs(t)**1.5*(1+s.tu)+.0011*(1-np.abs(t))-.0006*s.tv**2+.0035*s.tu**2*(-.6);o=np.zeros((x.size,12),np.float32);P=np.stack([x,y,z],-1).reshape(-1,3);R=rot(0,flick,0);o[:,:3]=P@R.T+TAILP;n=np.stack([.25*s.tv+.30*t,1+0*t+0*x,0*x],-1).reshape(-1,3);o[:,3:6]=_un(n)@R.T;o[:,6:9]=s.tC;o[:,9]=.45;o[:,11]=15;return o,s.tF
    # ---- the pose
    def pose(s,at,yaw=0.,turn=0.,nod=0.,tilt=0.,bow=0.,lean=0.,roll=0.,crouch=0.,stretch=0.,puff=0.,flat=0.,thin=0.,flick=0.,fan=0.,wings=0.,spread=None,flap=0.,beak=0.,blink=0.,wide=0.,breath=.5,look=None,much=1.,side=0.,air=0.,tuck=None,squash=1.,sway=0.,feet=None,ground=None,shine=(-.35,.62,.70),size=1.5,dy=0.):
        """at, yaw: where its feet stand and which way it faces.
        turn: head, + toward its +x side (radians, up to about 1.6) · nod: beak down + · tilt: ear to shoulder · look: a point in the world it looks at (much 0..1; side 1 or −1: with only that eye, as birds do)
        bow 0..1 · lean: body forward + · roll · crouch 0..1 (belly on the ground) · stretch 0..1 long neck · puff 0..1 a ball of feathers · flat 0..1 pressed to the ground · thin 0..1 sleek and narrow with fright
        flick: tail up + (radians) · fan 0..1 · wings: lifted 0..1, or (its −x wing, its +x wing) · spread 0..1 long feathers fanned · flap: extra angle · beak 0..1 open · blink 1 shut · wide 0..1 eyes bigger · breath 0..1
        air: height above the ground, feet hang; tuck 0..1 how far they are pulled up · squash · sway: metres to the side, feet stay · feet: [(x,z),(x,z)] places in its own space · ground(x,z): height of the ground there, for uneven ground · size 1.5 as in the first picture"""
        wings=(wings,wings) if np.isscalar(wings) else wings;flap=(flap,flap) if np.isscalar(flap) else flap;spread=.35*max(wings) if spread is None else spread
        # ---- body: how it stands
        pit=lean+.60*bow+.07*flat-.10*stretch+.08*puff;Bq=rot(0,pit,roll);sq=A([1+(1-squash)*.5,squash,1+(1-squash)*.5]);Rw=rot(yaw)*size
        # how far it can go down before the belly lies on the ground
        fl=1+.06*puff-.30*flat-.03*thin;q=(_BELLY-A([0,.060,0]))*A([1,fl,1])+A([0,.060-.0068*puff+.0012*thin,0]);bel=(((q-HIP)*sq)@Bq.T+HIP)[:,1].min();dn_=min(max(crouch,.98*flat,.80*puff)+.25*min(crouch,puff),1.);rise=dy+air/size-dn_*max(bel-.0012,0.)-.006*bow*(1-dn_)
        def body(x):return ((x-HIP)*sq)@Bq.T+HIP+A([sway/size,rise,0])
        nod=nod+.30*bow-.16*flat+.05*puff;th=A([0,.0200*stretch-.0100*puff-.0290*flat,.0070*stretch-.0070*puff+.0120*flat]);Rh=rot(turn,nod,tilt)
        if look is not None:
            q=(A(look,float)-A(at,float))@Rw/size**2-A([sway/size,rise,0])-HIP;q=q@Bq/sq+HIP-(HEADC+th);y=math.atan2(q[0],q[2]);e=-math.atan2(q[1],math.hypot(q[0],q[2]));
            if side:y=y-side*.95
            y=float(np.clip(y,-1.9,1.9));Rh=rot(turn+y*much,nod*(1-much)+float(np.clip(e,-.9,.9))*much,tilt)
        ax,an=_axis(Rh);k=max(Rh[1,2]*-1.,0.);th=th+Rh@A([0,.0060*k,0])+A([0,.0010*k,.0120*k])*(1-.4*puff)          # a nodding head slides forward, or it would sink into the chest
        tip=body((A([[0,.0990,.093],[0,.0800,.062]])-NECK)@Rh.T+NECK+th)[:,1].min();rise+=.5*((.0035-tip)+math.sqrt((.0035-tip)**2+.0015**2))          # and the beak stays out of the ground
        def shape(x,n):
            e=(x-NECK)@UPN;w=_ss(-.006,.022,e);wt=_ss(-.030,.024,e);m=1-w;d=x-A([0,.060,-.002]);g=A([1+.13*puff-.13*thin+.07*flat,fl,1-.05*puff+.06*flat-.04*thin]);x=x+d*(g-1)*m[:,None]+n*((.0068*puff)*m+.0026*puff*w-.0016*thin*w+.0011*(breath-.5)*np.exp(-((x[:,2]-.028)/.032)**2)*m)[:,None]
            if stretch or thin:q=4*wt*(1-wt)*(.20*stretch+.10*thin)+wt*.04*stretch;c=NECK+((x-NECK)@UPN)[:,None]*UPN;x=x+(c-x)*q[:,None]
            R=_turn(ax,an*w);return np.einsum('nij,nj->ni',R,x-NECK)+NECK+th*wt[:,None]
        full=lambda x,n:body(shape(x,n));out=[]
        def frames(P,T,S,N,e=.0006):
            p=full(P,N);t=_un(full(P+T*e,N)-p);b=full(P+S*e,N)-p;b=_un(b-t*(b*t).sum(1,keepdims=True));n=np.cross(t,b);n*=np.sign((n*np.cross(full(P+T*e,N)-p,b)).sum(1,keepdims=True));return p,t,b,n
        flip=np.sign((np.cross(s.fT,s.fS)*s.fN).sum(1).mean())
        # skin, feathers, down
        p=full(s.sv,s.sn);o,_=_grid(p.reshape(1,-1,3),np.zeros_like(p),0.,.8,15);f=s.sf;fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]);nn=np.stack([sum(np.bincount(f[:,q],fn[:,a],len(p)) for q in range(3)) for a in range(3)],1);c=p.mean(0);nn=_un(nn);nn*=np.sign((nn*(p-c)).sum(1).mean());o[:,3:6]=nn;o[:,6:9]=s.sc;out.append((o,f))
        p,t,b,n=frames(s.fP,s.fT,s.fS,s.fN);n=n*flip;up=.17*puff+.08*bow-.06*thin-.04*flat;up=up*(.6+.8*s.jl)*(1-.45*s.hd)*s.nr;ca,sa=np.cos(up),np.sin(up);t2=t*ca[:,None]+n*sa[:,None];n2=n*ca[:,None]-t*sa[:,None];l=s.loc*np.float32([1+.22*puff,1+.16*puff,1]);M=np.stack([b,t2,n2],1).astype(np.float32);x=np.einsum('nkj,nji->nki',l,M)+p[:,None].astype(np.float32);nr=np.einsum('nkj,nji->nki',s.lon,M);o=np.zeros((s.nf*s.fm,12),np.float32);o[:,:3]=x.reshape(-1,3);o[:,3:6]=nr.reshape(-1,3);o[:,6:9]=s.fc.reshape(-1,3);o[:,9]=.55;o[:,11]=15;out.append((o,s.fF))
        p,t,b,n=frames(s.dP,s.dT,s.dS,s.dN);n=n*flip;up=.45*puff-.05*thin;t2=t*math.cos(up)+n*math.sin(up);n2=n*math.cos(up)-t*math.sin(up);M=np.stack([b,t2,n2],1);o=s.dv.copy();o[:,:3]=(np.einsum('nkj,nji->nki',s.dl*(1+.25*puff),M)+p[:,None]).reshape(-1,3);o[:,3:6]=np.einsum('nkj,nji->nki',s.dn,M).reshape(-1,3);out.append((o,s.dF))
        # wings and tail go with the body
        def rigid(vf,x0,n0):v,f=vf;v=v.copy();d=shape(x0[None],n0[None])[0]-x0;v[:,:3]=body(v[:,:3]+d);v[:,3:6]=_un(v[:,3:6]/sq)@Bq.T;return v,f
        W,Wf=s._wings(wings,spread,flap)
        for sd in(-1,1):
            m=np.arange(len(W))<len(W)//2;m=m if sd<0 else ~m;V=W[m].copy();k=SHO*A([sd,1,1])+A([sd*.006,-.006,-.028]);d=shape(k[None],_un(A([[sd,.2,0.]])))[0]-k;V[:,:3]+=d*A([1.,1.,1.]);V[:,3:6]=_un(V[:,3:6]/sq)@Bq.T;V[:,:3]=body(V[:,:3]);h=len(Wf)//2;out.append((V,(Wf[:h] if sd<0 else Wf[h:]-len(W)//2)))
        out.append(rigid(s._tails(-.16+flick-.55*puff*0+.10*flat-.012*breath,fan),TAILP,A([0,.2,-1.])))
        # head: beak, eyes, lids
        def head(x):return body((np.asarray(x,float)-NECK)@Rh.T+NECK+th)
        def hn(n):return _un(np.asarray(n,float)@Rh.T/sq)@Bq.T
        for v,f in s._beak(beak):v=v.copy();v[:,:3]=head(v[:,:3]);v[:,3:6]=hn(v[:,3:6]);out.append((v,f))
        sh=_un(A(shine,float))@rot(yaw)
        for sd in(-1,1):out+=s._eye(sd,head,hn,Bq,Rh,sh,blink,wide,puff)
        # legs
        g=(lambda x,z:0.) if ground is None else (lambda x,z:(ground(*(A([x,0,z])@Rw.T+A(at,float))[[0,2]])-at[1])/size)
        tk=1. if tuck is None else tuck;u=float(_ss(.002,.017,air/size))
        for k,sd in enumerate((-1,1)):
            fx,fz=(sd*.0135,.0035) if feet is None else feet[k];F=A([fx,g(fx,fz)+.0013,fz]);K=body(A([[sd*.0145,.0440,.0060]]))[0];F=F*(1-u)+(K+A([-sd*.0005,-.046+.026*tk,-.008+.006*tk]))*u;dn=1-u
            out+=s._leg(K,F,sd,dn)
        v,f=join(out);v[:,:3]=v[:,:3]@Rw.T+A(at,float);v[:,3:6]=v[:,3:6]@rot(yaw).T;return v,f
    def _beak(s,k):
        m,n=15,15;t=np.linspace(0,1,m);out=[];L=.0300;slate=A([.036,.042,.052]);mouth=A([.42,.085,.040])
        for up in(1,-1):
            w=.0060*(1-t)**.70+.00035;h=(.0046 if up>0 else .0030)*(1-t)**.80+.00045;an=np.linspace(0,np.pi,n);x=np.cos(an)[None]*w[:,None];y=up*np.sin(an)[None]**.85*h[:,None];z=np.broadcast_to((t*(L if up>0 else L*.955))[:,None],x.shape).copy();gp=.0017*(1-t)**3-(.0030*t**2.2 if up>0 else .0026*t**2.2);cr=.0010*(np.abs(np.cos(an))[None]**3)*np.exp(-(t/.30)**2)[:,None];y=y+gp[:,None]+cr*.8;R=rot(0,(-.16 if up>0 else .50)*k,0);P=np.stack([x,y,z-.0035],-1)
            c=np.broadcast_to(slate*(1.0 if up>0 else 1.25),(m,n,3))*(1+.25*np.sin(an)[None,:,None])*(.75+.5*(1-t))[:,None,None];ed=np.exp(-(np.minimum(an,np.pi-an)/.16)**2)[None]*np.exp(-(t/.30)**2)[:,None];c=c*(1-ed[...,None]*.8)+A([.30,.16,.075])*ed[...,None]*.8          # the soft pale corner of the mouth
            if up>0:nos=np.exp(-(((t[:,None]-.24)/.07)**2+((np.abs(an-np.pi/2)[None]-.75)/.18)**2));c=c*(1-.85*nos[...,None])
            v,f=_grid(P,None,c,.24);v[:,3:6]*=np.sign((v[:,3:6]*(v[:,:3]-A([0,gp.mean(),.01]))).sum(1).mean());pal=np.stack(np.broadcast_arrays(np.linspace(1,-1,7)[None]*w[:,None]*.96,(gp-up*.00005)[:,None]+up*.0011*(1-np.linspace(1,-1,7)[None]**2)*(1-t)[:,None]*(.6),z[:,:1]-.0035),-1);g,h_=_grid(pal,np.tile(A([0,-up,0.]),(m*7,1)),mouth*(.55+.45*np.tile(t[:,None],(1,7)).reshape(-1,1)),.30);L_=[(v,f),(g,h_)]
            if up<0 and k>.02:tt=np.linspace(0,1,8);L_.append(_tube(np.stack([0*tt,.0011+.0012*np.sin(tt*2.2),.002+.0125*tt],1),.0017*(1-tt**3)+.0002,A([.55,.12,.09]),.25))
            for v,f in L_:v=v.copy();v[:,:3]=v[:,:3]@R.T+GAPE;v[:,3:6]=v[:,3:6]@R.T;out.append((v,f))
        return out
    def _eye(s,sd,head,hn,Bq,Rh,sh,blink,wide,puff=0.):
        ax=_un(A([sd*.86,.10,.50]));c=EYEB*A([sd,1,1])+ax*.0026*puff;r=EYER*(1+.16*wide);up=_un(A([0,1.,0])-ax*ax[1]);x=np.cross(up,ax);M=np.stack([x,up,ax],1);hl=_un((sh@Bq@Rh)@M);hl=_un(hl+A([0,0,.55]));h2=_un(A([-hl[0]*.6,-.42,1.]))
        def col(p):
            q=np.arccos(np.clip(p[:,2],-1,1));k=np.zeros((len(p),3));k[:]=(.050,.019,.009);k+=np.clip(1-np.abs(q-.88)/.16,0,1)[:,None]*A([.060,.024,.007]);k*=(1-.9*_ss(1.02,1.16,q))[:,None];pu=1-_ss(.70,.76,q);k=k*(1-pu[:,None])+A([.0025,.002,.002])*pu[:,None];g=1-_ss(.23,.275,np.linalg.norm(p-hl,axis=1));k=k*(1-g[:,None])+A([.97,.97,.95])*g[:,None];g=.45*(1-_ss(.09,.15,np.linalg.norm(p-h2,axis=1)));return k*(1-g[:,None])+A([.8,.85,.9])*g[:,None]
        v,f=_ball(c,r,col,.07,16,44,(1,1,1),M);out=[(v.astype(np.float32),f)];n,m=48,10;a,b=np.meshgrid(np.linspace(0,2*np.pi,n,endpoint=False),np.linspace(0,2*np.pi,m,endpoint=False),indexing='ij');Rr=r*.955;t=.00072;q=np.stack([(Rr+t*np.cos(b))*np.cos(a),(Rr+t*np.cos(b))*np.sin(a),r*.34+t*.9*np.sin(b)],-1)@M.T+c;nr=np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],-1)@M.T;q=np.concatenate([q,q[:1]]);nr=np.concatenate([nr,nr[:1]]);out.append(_grid(q,nr,A([.25,.175,.125]),.55,15,True))
        k=float(np.clip(blink,0,1))
        if k>.01:
            for u,amt in((1,1.30),(-1,.62)):
                lim=np.pi*.5*(1-k*amt)+.0;th=lim+(np.pi*.64-lim)*np.linspace(0,1,14);be=np.linspace(-np.pi/2,np.pi/2,30);A_,B_=np.meshgrid(th,be,indexing='ij');p=np.stack([np.sin(B_),u*np.sin(A_)*np.cos(B_),np.cos(A_)*np.cos(B_)],-1);rr=1.045+.035*np.exp(-((A_-lim)/.10)**2);cc=A([.175,.108,.074])*(1-.10*np.sin(A_*19)**2)[...,None];out.append(_grid((p*rr[...,None])@M.T*r+c,p@M.T,cc,.6,15))
                if u>0:be=np.linspace(-1.25,1.25,26);q=np.stack([np.sin(be),np.sin(lim)*np.cos(be),np.cos(lim)*np.cos(be)],-1);out.append(_tube((q*1.075)@M.T*r+c,r*(.028+.075*_ss(.4,1,k)*np.cos(be*1.2)),A([.018,.010,.008]),.4,15,8))          # the lash line
        o=[]
        for v,f in out:v=v.copy();v[:,:3]=head(v[:,:3]);v[:,3:6]=hn(v[:,3:6]);o.append((v,f))
        return o
    def _leg(s,K,F,sd,down):
        """thigh in its feathers, a thin shin, three toes before and one behind"""
        l1,l2=.0300,.0290;top=F+A([0,.0016,0]);d=K-top;L=np.linalg.norm(d);u=d/(L+1e-9);D=min(L,(l1+l2)*.998);x=(l2*l2-l1*l1+D*D)/(2*D);h=math.sqrt(max(l2*l2-x*x,0));bd=A([sd*.10,0,-1.]);bd=_un(bd-u*(bd@u));N=top+u*x+bd*h;skin=A([.150,.085,.060]);out=[];t=np.linspace(0,1,12);sh=top+(N-top)*t[:,None]+bd*(.0012*np.sin(t*np.pi))[:,None];rr=.00155+.0008*np.abs(2*t-1)**4+.00012*np.sin(t*60);out.append(_tube(sh,rr,skin,.45));k=np.linspace(0,1,10);th=N+(K-N)*k[:,None];r_=np.random.default_rng(11 if sd<0 else 12);out.append(_tube(th,.0015+.0060*_ss(.10,.8,k),A([.030,.022,.022]),.8,15));n=170;q=r_.random(n)**.8;an=r_.random(n)*6.283;ax=_un(K-N);a=_un(np.cross(ax,A([.3,.2,.9])));b=np.cross(ax,a);nr=a*np.cos(an)[:,None]+b*np.sin(an)[:,None];p=N+(K-N)*(.16+.84*q)[:,None]+nr*(.0013+.0058*_ss(.10,.8,q))[:,None];dd=_un(-ax*1.+nr*.30+r_.normal(size=(n,3))*.12);g,f=_cones(p,dd,_un(np.cross(dd,nr)),.0060+.003*q,np.full(n,.00055),nr*-.3,np.tile(A([.032,.023,.022]),(n,1)),np.tile(A([.060,.042,.036]),(n,1)),.55,15,3,3);out.append((g,f))
        for a,Lt in((-.50,.0135),(.02,.0165),(.52,.0135),(math.pi+.1*sd,.0100)):
            a=a+sd*.12;fw=A([math.sin(a),0,math.cos(a)]);q=np.linspace(0,1,9);dr=(1-down);p=F+fw*(q*Lt*(1-.35*dr))[:,None]+A([0,1.,0])*(.0011*np.sin(np.minimum(q*3.2,np.pi))*down-.0070*dr*q**1.3-.0006*q)[:,None]+(top-F)*(1-q[:,None])**4;out.append(_tube(p,.00130*(1-.45*q)+.00022*np.sin(q*17)**2,skin,.45,0,8));c=p[-1];w=np.linspace(0,1,5);cl=c+fw*(w*.0038)[:,None]+A([0,1.,0])*(.0006*np.sin(w*3)-.0009*w**2-.002*dr*w)[:,None];out.append(_tube(cl,.00062*(1-w)+.00008,A([.030,.024,.022]),.3,0,7))
        return out

# =================================================================== THE SNAIL
SH_PIV=A([0,.0150,-.0050])          # where the shell sits on its back
def _hash(i,j,k):
    n=(i*374761393+j*668265263+k*2147483629)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return ((n^(n>>16))&0xffff)/65535.
def _noise3(p):
    i=np.floor(p).astype(np.int64);f=p-i;f=f*f*(3-2*f);o=0.
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+_hash(i[:,0]+a,i[:,1]+b,i[:,2]+c)*np.where(a,f[:,0],1-f[:,0])*np.where(b,f[:,1],1-f[:,1])*np.where(c,f[:,2],1-f[:,2])
    return o
class Snail:
    """a grove snail, honey yellow with brown bands: 8.5 cm long when it is all out, 6 cm tall, stalks up to 7. faces +z. size 1 is the size it is meant to have beside him"""
    def __init__(s,seed=4,fine=.00066):
        s.r=np.random.default_rng(seed);s.h=fine;s._shell()
    # ---- the shell: a tube that grows as it winds, in its own space (its middle is the origin, coil lies in the y-z plane, the point looks to +x)
    def _shell(s):
        W=2.05;Rc,ro,rx=.0186,.0092,.0126;turns=3.6;m,n=330,60;ph=np.linspace(-2*np.pi*turns,0,m);g=np.exp(math.log(W)/(2*np.pi)*ph);end=math.radians(246);psi=end+ph;th=np.linspace(0,2*np.pi,n,endpoint=False);lip=np.exp(ph/.055);gg=g*(1+.07*lip);er=np.stack([0*psi,np.sin(psi),np.cos(psi)],1);cx=.0016*(1-g);c=np.stack([cx,Rc*g*np.sin(psi),Rc*g*np.cos(psi)],1)
        ct,st=np.cos(th),np.sin(th);sup=(np.abs(ct)**2.3+np.abs(st)**2.3)**(-1/2.3);P=c[:,None]+er[:,None]*(ro*gg[:,None]*ct*sup)[...,None]+A([1.,0,0])*(rx*(gg**.30)[:,None]*np.clip(g*7,0,1)[:,None]**.7*st*sup)[...,None];rib=np.sin(ph*46+1.3*np.sin(ph*7))*.5+.5*np.sin(ph*113+2*np.sin(ph*11));P=P+(P-c[:,None])*(.0045*rib*np.clip(g*1.3,0,1))[:,None,None]
        tw=(th+np.pi)%(2*np.pi)-np.pi;bands=lambda a,w:1/(1+np.exp((np.abs(tw-a)-w)/.035));b=np.maximum.reduce([bands(.10,.115),bands(.72,.235),bands(-.52,.15),bands(-1.12,.20),bands(1.42,.10)]);r=np.random.default_rng(5);v=np.interp(ph,np.linspace(ph[0],0,60),r.random(60));wear=.86+.16*v+.05*rib;honey=A([.47,.235,.052])*(1-.35*(1-g))[:,None]+A([.09,.030,.012])*(1-g)[:,None];brown=A([.070,.020,.008]);col=(honey[:,None]*(1-b[None,:,None])+brown*b[None,:,None])*wear[:,None,None];su=np.exp(-((np.abs(tw)-np.pi)/.55)**2);col=col*(1-.45*su)[None,:,None];li=np.clip(lip*1.25,0,1)[:,None,None];col=col*(1-li)+A([.20,.095,.045])*li
        v,f=_grid(P,None,col,.20,0,True);nn=v[:,3:6];nn*=np.sign((nn*(P-c[:,None]).reshape(-1,3)).sum(1).mean());o=[(v,f)];rim=P[-1];rim=np.concatenate([rim,rim[:3]]);q=c[-1];o.append(_tube(rim+(rim-q)*.01,.00110,A([.150,.070,.034]),.26,0,8,False));o.append(_ball(c[0],.0016,honey[0],.25,0,10,(1.6,1,1)));s.sh=join(o);s.apc=c[-1]+0.;s.apt=A([0,math.cos(end),-math.sin(end)])          # the mouth of the shell: its middle, and which way it opens
        s.rest=SH_PIV-A([0,s.apc[1],s.apc[2]])-A([0,-.0040,.0015])
    # ---- the soft body, straight along z; it is bent along its way afterwards
    def _soft(s,q,pull,wave,head,hr,sh):
        k2=_ss(.50,1.,pull);Lf=.0385-.0300*pull-.0070*k2;Lb=.0430-.0290*pull-.0040*k2;x,y,z=q[:,0],q[:,1],q[:,2];t=np.clip((z+Lb)/(Lf+Lb),0,1);sq=np.sqrt(np.clip(1-np.clip((t-.80)/.20,0,1)**2,0,1))*np.clip(t/.62,0,1)**.52;w=np.sin(2*np.pi*(z/.0125)-wave);amp=(1-pull)*_ss(.02,.2,t)*(1-_ss(.90,1.,t));fat=(1-.10*pull)*(1-.55*k2)
        a=(.0110*fat*sq*(1+.055*w*amp)+.0004);h=.0046*sq*(1+.25*w*amp)+.0004;d=(np.sqrt((x/a)**2+(y/h)**2)-1)*np.minimum(a,h);d=np.maximum(d,np.maximum(-Lb-z,z-Lf))          # the foot, with a wave running through its hem
        a=.0076*fat*sq**1.15+.0003;h=(.0118+.0012*np.sin(t*5.))*(1-.35*k2)*sq**1.2+.0003;e=(np.sqrt((x/a)**2+(np.maximum(y,0)/h)**2)-1)*np.minimum(a,h);e=np.maximum(e,-y);d=_smin(d,e,.0032)          # the back
        sR,sd=sh;l=(q-SH_PIV-sd)@sR+SH_PIV-s.rest;ap=sR@(s.apc-s.apt*.0022+s.rest-SH_PIV)+SH_PIV+sd;d=_smin(d,_ell(l,s.apc-s.apt*.0022,(.0112,.0082,.0058),math.atan2(-s.apt[1],s.apt[2])),.0018);d=_smin(d,_cap(q,ap,(0,.0110-.0020*k2,.0060-.0080*k2),.0078,.0076-.0022*k2),.0030)          # it fills the mouth of the shell
        d=_smin(d,_cap(q,(0,.0105+.0045*k2,head[2]-.016+.010*pull),head-A([0,.0010,.0010]),.0074,.0078*hr),.0045);d=_smin(d,_ell(q,head,(.0089*hr,.0083*hr,.0094*hr)),.0030);d=_smin(d,_ell(q,head+A([0,-.0034,.0068])*hr,(.0066*hr,.0044*hr,.0046*hr)),.0024)          # neck, head, snout
        return np.maximum(d,-y-.0002)
    def pose(s,at,yaw=0.,pull=0.,stalks=1.,eyes=1.,feelers=1.,look=None,much=1.,bend=0.,sway=(0.,0.),turn=0.,nod=0.,rise=0.,wave=0.,tilt=0.,pitch=0.,lag=0.,shell=0.,smile=.7,way=None,s0=0.,ground=None,shine=(-.35,.62,.70),size=1.,breath=.5):
        """at, yaw: the ground under its shell and which way it faces.
        pull 0..1: how far it is gone into its shell (1: only the shell lies there) · stalks: how far the eye stalks are out, 0..1, one number or (its −x stalk, its +x stalk) · eyes: 0 the lid round the eye is shut, 1 open (one or two numbers) · feelers 0..1
        look: a point in the world the eyes turn to (much 0..1) · sway: (sideways, forward) lean of both stalks, or ((..),(..)) one for each, about −1..1 · turn: head to its +x side (radians) · nod: head down + · rise 0..1: head and neck lifted off the ground
        wave: where the ripple in its foot is (radians, grows as it crawls) · tilt, pitch, lag: shell tips sideways, forward, turns behind (radians) · shell: metres it is lifted
        way: a function metres -> (place, yaw) and s0, how far along it is: the whole body lies along that way (see crawl) · bend: without a way, how much it curves · ground(x,z) heights · size"""
        two=lambda v:A(np.broadcast_to(v,(2,)),float);st,ey=two(stalks)*1.,two(eyes)*1.;pull=float(np.clip(pull,0,1));sw=np.broadcast_to(A(sway,float),(2,2)) if np.ndim(sway[0])==0 else A(sway,float);k2=float(_ss(.50,1.,pull));hr=(1-.20*pull)*(1-.30*k2)
        hz=.0325-.0270*pull;head=A([0,.0162+.0085*rise*(1-pull)-.0010*pull+.0004*breath,hz-.003*rise]);head=head*(1-k2)+A([0,.0168,-.0085])*k2;BR=1-pull
        sv=s.sh[0].copy();R=rot(lag,pitch+.34*pull,tilt+.20*pull);x=(sv[:,:3]+s.rest-SH_PIV)@R.T+SH_PIV;low=x[:,1].min();dy=shell+(-.0012-low)*float(_ss(0,1,pull))+max(.0004-low,0)*(1-float(_ss(0,1,pull)));x[:,1]+=dy;xs=x;sT=(R,A([0,dy,0]))
        Lf=max(.0405-.031*pull,hz+.0150);h=s.h;lo=A([-.0132,-.0003,-.0450+.028*pull-.0015]);hi=A([.0132,.0290+.009*rise,Lf+.002]);n=np.maximum(((hi-lo)/h).astype(int),8);G=np.stack(np.meshgrid(*[np.arange(k)*h for k in n],indexing='ij'),-1).reshape(-1,3)+lo;from skimage.measure import marching_cubes
        so=lambda q:s._soft(q,pull,wave,head,hr,sT);v,f,_,_=marching_cubes(np.pad(so(G).reshape(n),1,constant_values=.002).astype(np.float32),0.,spacing=(h,)*3);v=v+lo-h;v[:,1]=np.maximum(v[:,1],-.0004);f=f.astype(np.int64);N=_grad(so,v+A([0,.0006,0])*(v[:,1:2]<.0004),.0005)
        # skin: small wet pebbles, darker along the back, the hem pale
        u=v*A([1,1,1/(.35+.65*BR)])*A([760,760,430]);p1=_noise3(u+7);p2=_noise3(u*1.9+31);e=.18;g=np.stack([(_noise3(u+d+7)-p1)+.45*(_noise3(u*1.9+d*1.9+31)-p2) for d in np.eye(3)*e],1)/e;N=_un(N-(g-N*(g*N).sum(1,keepdims=True))*.15);up=np.clip(v[:,1]/.014,0,1);ln=np.exp(-((np.abs(v[:,0])-.0040-.0006*np.sin(v[:,2]*400))/.0012)**2)*_ss(.007,.012,v[:,1]);c=A([.29,.170,.095])*(1-up)[:,None]+A([.190,.098,.056])*up[:,None];c=c*(1.+.20*(p1-.5)+.16*(p2-.5))[:,None]*(1-.45*ln)[:,None];hem=np.exp(-(v[:,1]/.0026)**2)*_ss(.006,.009,np.abs(v[:,0]));c=c+A([.16,.100,.045])*hem[:,None]
        he=_ss(.012,.002,np.linalg.norm(v-head,axis=1)-.002);ck=np.exp(-((np.linalg.norm((v-head-A([0,-.0012,.0030]))*A([1,1,1])-A([.0072,0,0])*np.sign(v[:,:1]),axis=1))/.0028)**2);c=c*(1+.18*he)[:,None];c=c*(1-.55*ck)[:,None]+A([.36,.095,.050])*(.55*ck)[:,None]
        o=np.zeros((len(v),12),np.float32);o[:,:3]=v;o[:,3:6]=N;o[:,6:9]=c;o[:,9]=.20;o[:,11]=15;soft=[(o,f)]
        # the mouth: a small smile
        be=np.linspace(-1,1,21);m=head+np.stack([be*.0052*hr,-.0022*hr+.0023*smile*be**2*hr-.0008,.0105*hr+0*be],1);d=_un(np.stack([be*.75,0*be-.12,1+0*be],1));t=np.linspace(-.006,.004,60);Q=(m[:,None]+d[:,None]*t[None,:,None]).reshape(-1,3);S=so(Q).reshape(21,60);z=t[np.argmax(S>0,1)];m=m+d*(z-.00005)[:,None]
        if pull<.75:soft.append(_tube(m,.00048*np.clip(np.minimum(be+1,1-be)*6,.25,1)*(1-pull),A([.040,.012,.010]),.25,0,7))
        # feelers and eye stalks
        fe=float(np.clip(feelers*(1-_ss(.45,.9,pull)),0,1));lk=None
        for k,sd in enumerate((-1,1)):
            if fe>.03:B=head+A([sd*.0048,-.0010,.0080])*hr;L=.0078*fe*hr;tt=np.linspace(0,1,11);dr=_un(A([sd*.42,-.30+.22*sw[k,1],1.]));p=B+dr*(tt*L)[:,None]+A([sd*.0004,-.0016,0])*(tt**2)[:,None]*fe+A([0,-.0010,0])*(tt*(1-tt))[:,None];r_=(.00125-.00035*tt+.00055*np.exp(-((tt-.93)/.13)**2))*np.sqrt(np.clip(1-((tt-.80)/.2005).clip(0)**2,0.02,1))*hr;soft.append(_tube(p,r_,s._skin(tt),.17,15,12))
        out=[];hd=[]
        ctr,pv=head-A([0,.004,.012]),A([0,.010,head[2]-.016])
        # head turns, nods; then everything soft is bent along the way
        def neck(x,nr=False):
            w=_ss(-.004,.014,x[:,2]-pv[2])*_ss(.0008,.0060,x[:,1])*BR if x is not None else None;R=_turn(A([0,1.,0]),turn*w)@_turn(A([1.,0,0]),nod*w);return R,w
        def soften(x,n,w0=None):
            R,w=neck(x)
            if w0 is not None:R=np.repeat(R[w0:w0+1],len(x),0)
            return np.einsum('nij,nj->ni',R,x-pv)+pv,np.einsum('nij,nj->ni',R,n)
        def lay(x,n):
            """from straight to its way over the ground, in the world"""
            z=x[:,2]*size;zz=np.linspace(-.05,.06,23)*size
            if way is not None:
                W=[way(s0+a) for a in zz];C=A([w_[0] for w_ in W],float);Y=np.unwrap([w_[1] for w_ in W])
            else:
                an=yaw+bend*zz/(.05*size);C=np.zeros((len(zz),3));dz=zz[1]-zz[0];cx=np.cumsum(np.sin(an))*dz;cz=np.cumsum(np.cos(an))*dz;i0=int(np.argmin(np.abs(zz)));C[:,0]=at[0]+cx-cx[i0];C[:,2]=at[2]+cz-cz[i0];C[:,1]=at[1];Y=an
                if ground is not None:C[:,1]=[ground(a,b) for a,b in C[:,[0,2]]]
            q=A([np.interp(z,zz,C[:,j]) for j in range(3)]).T;y=np.interp(z,zz,Y);sl=np.arctan(np.interp(z,zz,np.gradient(C[:,1],zz)));ca,sa=np.cos(y),np.sin(y);X=np.stack([ca,0*y,-sa],1);Fw=np.stack([sa,0*y,ca],1);U=A([0,1.,0]);p=q+X*(x[:,:1]*size)+U*(x[:,1:2]*size)
            nn=X*n[:,:1]+U*n[:,1:2]+Fw*n[:,2:3];nn=nn-Fw*(np.tan(sl)*n[:,1])[:,None]*.9;return p,_un(nn)
        V,F=join(soft);x,nr=soften(V[:,:3].astype(float),V[:,3:6].astype(float));V=V.copy();p,nr=lay(x,nr);V[:,:3]=p;V[:,3:6]=nr;out.append((V,F))
        # stalks are made in the world, so that they can look at things
        for k,sd in enumerate((-1,1)):
            kk=float(np.clip(st[k],0,1));kk=kk*(1-_ss(.80,1.,pull))
            B=head+A([sd*.0044,.0058,.0010])*hr;x=A([B,B+_un(A([sd*.36,1.-.55*pull,.30+.85*pull]))*.001,B+A([0,0,.001])]);x,_=soften(x,x*0+A([0,1.,0]),0);x,_=lay(x,x*0+A([0,1.,0]));B=x[0];d0=_un(x[1]-x[0]);fw=_un(x[2]-x[0]);sx=_un(np.cross(A([0,1.,0]),fw));qq=float(_ss(.38,.70,pull));un=None
            if qq>0:y_,_=lay(A([[sd*.0060,.0085,.0285],[sd*.0115,.0470,.0370]]),A([[0,1.,0],[0,1.,0]]));un=(qq,y_[0],y_[1])          # half in: the stalks come out under the edge of the shell, and up in front of it
            out+=s._stalk(B,d0,fw,sx,sd,kk,float(np.clip(ey[k],0,1)),sw[k],look,much,size*(1-.12*pull),shine,un)
        # the shell
        v,f=sv,s.sh[1]
        z0=way(s0) if way is not None else (A(at,float),yaw);g=z0[0][1] if ground is None or way is not None else ground(at[0],at[2]);a,b=(way(s0-.02*size)[0],way(s0+.02*size)[0]) if way is not None else ((None,None) if ground is None else [A([0,ground(at[0]+math.sin(yaw)*q,at[2]+math.cos(yaw)*q),0]) for q in(-.02*size,.02*size)]);sl=0. if a is None else -math.atan2(b[1]-a[1],.04*size);Rw=rot(z0[1],sl);Rs=sT[0];v[:,:3]=xs@Rw.T*size+A([z0[0][0],g,z0[0][2]]);v[:,3:6]=v[:,3:6]@Rs.T@Rw.T;out.append((v,f));return join(out)
    def _skin(s,t):return A([.210,.110,.064])*(.82+.40*np.asarray(t))[:,None]
    def _stalk(s,B,d0,fw,sx,sd,k,eye,sw,look,much,size,shine,un=None):
        """one eye stalk: a soft sleeve with a dark eye at its end. going in, the sleeve first rolls up round the eye like a sock, then slides into the head"""
        roll=1-_ss(.72,1.,k);L=.0345*size*(.02+.98*k**.9);sink=.0036*size*(1-_ss(0,.22,k));up=A([0,1.,0]);d1=_un(d0+up*.5+sx*(.55*sw[0])+fw*(.60*sw[1]));B=B-d0*(sink+.0008*size);tip=B+(d0*.42+d1*.58)*L
        if look is not None:q=_un(A(look,float)-tip);d1=_un(d1+q*.35*much*k);tip=B+(d0*.42+d1*.58)*L
        ax=_un(d1*.40+_un(fw+sx*sd*.16+up*.10)*.95)
        if look is not None:ax=_un(ax*(1-.85*much)+_un(A(look,float)-tip)*(.85*much+.05))
        ax=_un(ax*(1-roll)+(d1*.8+fw*.55)*roll);n=26;t=np.linspace(0,1,n);b1=B+d0*L*.45;c=B*((1-t)**2)[:,None]+b1*(2*t*(1-t))[:,None]+tip*(t**2)[:,None]
        if un is not None:w=un[2]+sx*.013*size*sw[0]+fw*.008*size*sw[1];u=t*(.02+.98*k);c2=B*((1-u)**3)[:,None]+un[1]*(3*u*(1-u)**2+1.2*u*u*(1-u))[:,None]+(un[1]+(w-un[1])*.45+fw*.003*size)*(1.8*u*u*(1-u))[:,None]+w*(u**3)[:,None];c=c*(1-un[0])+c2*un[0];tip=c[-1]
        rb=.00450*size*(1-.26*(1-_ss(0,.45,k)));fat=1+.45*(1-k);r=(.00265-.00110*t**.8)*size*fat+.00012*size*(1-k)*np.sin(t*42)*np.sin(t*np.pi);r=np.minimum(r,rb*.97)
        out=[_tube(c,r,s._skin(t*.8),.17,15,14,False)]
        # the sleeve round the eye, open toward ax
        open_=eye*(1-roll);al=.30+open_*.98;x=_un(np.cross(ax,A([.13,.97,.2])));y=np.cross(ax,x);M=np.stack([x,y,ax],1);m=17;th=np.linspace(np.pi,al,m);prof=np.stack([np.sin(th),np.cos(th)],1)*rb;w=np.linspace(0,np.pi*.9,7)[1:];rr=.00062*size;e=A([math.sin(al),math.cos(al)]);tg=A([-math.cos(al),math.sin(al)]);ed=e*(rb-rr);prof=np.concatenate([prof,ed+rr*(np.cos(w)[:,None]*e+np.sin(w)[:,None]*tg)]);prof[:,0]=np.maximum(prof[:,0],0.);an=np.linspace(0,2*np.pi,26,endpoint=False);P=tip+((prof[:,None,0]*np.cos(an))[...,None]*x+(prof[:,None,0]*np.sin(an))[...,None]*y+(prof[:,None,1]*np.ones(26))[...,None]*ax);co=np.repeat(s._skin(np.linspace(.8,1.15,len(prof))),26,0);v,f=_grid(P,None,co,.17,15,True);v[:,3:6]*=np.sign((v[:,3:6]*(P.reshape(-1,3)-tip))[:26*m].sum());out.append((v,f))
        sh=_un(_un(A(shine,float))+ax*.55)@M;h2=_un(A([-sh[0]*.7,-.45,1.]))
        def col(p):k_=np.zeros((len(p),3));k_[:]=(.010,.006,.006);q=np.arccos(np.clip(p[:,2],-1,1));k_+=np.clip(1-np.abs(q-1.0)/.30,0,1)[:,None]*A([.055,.022,.010]);g=1-_ss(.21,.26,np.linalg.norm(p-sh,axis=1));k_=k_*(1-g[:,None])+A([.96,.96,.94])*g[:,None];g=.4*(1-_ss(.10,.17,np.linalg.norm(p-h2,axis=1)));return k_*(1-g[:,None])+A([.8,.85,.9])*g[:,None]
        out.append((lambda o:(o[0].astype(np.float32),o[1]))(_ball(tip+ax*.00045*size*(1-roll)-ax*.0008*size*roll,rb*.86,col,.07,16,26,(1,1,1),M)));return out
# ------------------------------------------------------------------- how it moves: functions of time that give knobs for pose()
def quick(T,*K,d=.12,over=.10):
    """holds a value, then darts to the next: quick(T,(1.0,.4),(1.9,-.6),...). it arrives at the time given, overshoots a hair and settles. numbers or arrays"""
    v=np.asarray(K[0][1],float)
    for (_,a),(t,b) in zip(K,K[1:]):
        u=(T-t)/d+1;x=max(u-1,0.)/1.3;k=float(_ss(0,1,u))+(over*math.sin(math.pi*x)*(1-x) if 0<x<1 else 0.);v=v+(np.asarray(b,float)-np.asarray(a,float))*k
    return float(v) if v.ndim==0 else v
_ADD=('turn','nod','tilt','lean','roll','flick','flap','sway','dy','bow','crouch','stretch','puff','flat','thin','fan','wings','beak','blink','wide','air','rise','pitch','lag','shell','pull')
_LIM=('bow','crouch','stretch','puff','flat','thin','fan','beak','blink','wide','pull')
def mixed(*D,**k):
    """several sets of knobs at once: turns and lifts add up, squash, stalks, eyes multiply, for the rest the last word counts"""
    o={}
    for d in(*D,k):
        for n,v in d.items():
            if n in o and n=='squash':o[n]=o[n]*v
            elif n in o and n in('stalks','eyes','feelers'):o[n]=tuple(np.broadcast_to(o[n],(2,))*np.broadcast_to(v,(2,))) if np.ndim(v) or np.ndim(o[n]) else o[n]*v
            elif n in o and n=='sway' and np.ndim(v)+np.ndim(o[n])>0:o[n]=np.broadcast_to(A(o[n],float),(2,2))+np.broadcast_to(A(v,float),(2,2))
            elif n in o and n in _ADD and v is not None and o[n] is not None:o[n]=(tuple(np.broadcast_to(o[n],(2,))+np.broadcast_to(v,(2,))) if np.ndim(v) or np.ndim(o[n]) else o[n]+v)
            else:o[n]=v
    for n in _LIM:
        if n in o:o[n]=float(np.clip(o[n],0,1))
    return o
def _blinks(T,seed,every=2.6,dur=.13):
    """a blink now and then: 0 open, 1 shut"""
    k=int((T+seed*7.3)//every);b=0.
    for j in(k-1,k,k+1):r=np.random.default_rng(int(seed*101)+j*13+5).random(2);t=(j+.2+.6*r[0])*every-seed*7.3;b=max(b,math.exp(-((T-t)/(dur*.5))**4),math.exp(-((T-t-.24)/(dur*.5))**4)*(r[1]>.75))
    return b
def fidget(T,seed=0.,much=1.,look=1.,every=1.15):
    """a bird that is only standing there: little darts of the head, a blink, a flick of the tail, breath. put it under everything else"""
    k=int((T+seed*3.1)//every);v=np.zeros(3);K=[]
    for j in range(k-1,k+2):r=np.random.default_rng(int(seed*977)+j*31+9).random(5);K.append(((j+.10+.75*r[0])*every-seed*3.1,A([(r[1]-.5)*1.1,(r[2]-.45)*.34,(r[3]-.5)*.42*(r[4]>.35)])*much*look))
    v=quick(T,(-9e9,K[0][1]),*K[1:]) if T>=K[1][0]-.2 else quick(T,(-9e9,K[0][1]),K[1]);r=np.random.default_rng(int(seed*977)+k*17+3).random(3);tf=(k+.3+.4*r[0])*every-seed*3.1;fl=math.exp(-((T-tf)/.055)**2)*.38*(r[1]>.55)-math.exp(-((T-tf-.12)/.06)**2)*.12*(r[1]>.55)
    return dict(turn=float(v[0]),nod=float(v[1]),tilt=float(v[2]),blink=_blinks(T,seed),flick=fl*much,breath=.5+.5*math.sin(2*math.pi*1.05*T+seed),dy=.0006*math.sin(2*math.pi*.52*T+seed*2)*much)
def bob(T,t,n=1,every=.36,deep=.55):
    """the dipper's curtsy: knees bend, quick down and up, feet stay. n times from t on, lowest exactly at t, t+every ..."""
    k=0.
    for j in range(n):u=T-t-j*every;k+=float(_ss(-.10,0,u)*(1-_ss(.03,.20,u)))
    return dict(crouch=deep*k,lean=.10*k,flick=.30*k,nod=-.10*k)
def bow(T,t,hold=.45,deep=1.,down=.24,up=.32):
    """a real bow: down until t, stays for hold, comes up. eyes close at the bottom"""
    k=float(_ss(t-down,t,T)*(1-_ss(t+hold,t+hold+up,T)));o=.10*math.sin(math.pi*float(np.clip((T-t)/.22,0,1)))-.10*math.sin(math.pi*float(np.clip((T-t-hold-up*.85)/.28,0,1)));pre=float(_ss(t-down-.16,t-down,T)*(1-_ss(t-down,t-down+.10,T)));return dict(bow=max(deep*(k+o*.5),0.),stretch=.30*pre,flick=.28*k,fan=.25*k,blink=float(_ss(t-.06,t+.06,T)*(1-_ss(t+hold-.04,t+hold+.10,T))),lean=min(deep*(k+o*.5),0.)*.6)
def hop(T,t0,a,b,dur=.27,high=None,yaw=None,ready=.16):
    """one hop from place a to place b (x,y,z on the ground): both feet leave at t0 and land at t0+dur. yaw: which way it faces, or (before, after); None: where it is going. gives at, yaw and the knobs. high in metres"""
    a,b=A(a,float),A(b,float);L=math.hypot(*(b-a)[[0,2]]);high=.018+.30*L if high is None else high;t1=t0+dur;u=float(np.clip((T-t0)/dur,0,1))
    if yaw is None:yaw=math.atan2(*(b-a)[[0,2]]) if L>1e-6 else 0.
    if np.ndim(yaw):y0,y1=yaw;y1=y0+(y1-y0+math.pi)%(2*math.pi)-math.pi;yaw=y0+(y1-y0)*float(_ss(.0,.9,u))
    pre=float(_ss(t0-ready,t0-.035,T)*(1-_ss(t0-.035,t0+.045,T)));go=float(_ss(t0-.03,t0+.03,T)*(1-_ss(t0+.05,t0+.16,T)));s=T-t1;hit=float(_ss(-.015,.050,s))*math.exp(-max(s-.050,0)/.085);back=float(_ss(.08,.16,s)*(1-_ss(.16,.32,s)));fl=math.sin(math.pi*u) if 0<u<1 else 0.
    return dict(at=a+(b-a)*u,yaw=yaw,air=4*high*u*(1-u),tuck=fl,crouch=.55*pre+.55*hit,squash=(1-.07*pre)*(1+.09*go)*(1-.13*hit)*(1+.035*back),lean=.20*pre+.10*go-.10*fl+.16*hit-.05*back,nod=-.16*pre+.10*fl-.12*hit,flick=-.10*pre-.16*fl+.42*float(_ss(.02,.09,s)*(1-_ss(.10,.30,s))),fan=.45*fl,wings=.30*fl+.10*go)
def hops(T,t0,places,every=.42,**k):
    """hop after hop through the places"""
    n=len(places)-1;i=int(np.clip((T-t0+.16)//every,0,n-1));return hop(T,t0+i*every,places[i],places[i+1],**k)
def _down(k,style):
    return dict(ball=dict(crouch=k,puff=.92*k,nod=.10*k,flick=.12*k),flat=dict(flat=k,thin=.7*k,crouch=k,nod=-.05*k,flick=-.12*k))[style]
def duck(T,t,style='ball',fright=1.,d=.12):
    """gets a fright and is down at t: first up on its toes with round eyes, then a ball of feathers (style 'ball') or pressed to the ground, flat and thin ('flat'). stays down"""
    u=T-t;k=float(_ss(-d*.72,d*.28,u));pre=fright*float(_ss(-d-.20,-d-.05,u)*(1-_ss(-d*.8,-d*.2,u)));over=float(_ss(0,.05,u))*math.exp(-max(u-.05,0)/.07);sh=float(_ss(.10,.2,u)*(1-_ss(.6,1.3,u)))*fright;q=_down(k,style)
    return mixed(q,dict(stretch=.55*pre,thin=.5*pre,wide=1.*pre+.7*float(_ss(.45,.6,u)),wings=.34*pre+.10*over,squash=1+.05*pre-.10*over,beak=.45*pre,blink=float(_ss(-.05,.03,u)*(1-_ss(.34,.44,u))),sway=.0007*sh*math.sin(2*math.pi*13*T)))
def peep(T,t_up,t_down,how=.85,style='ball',look=.55,fright=1.):
    """is down, comes up to look over something, sees it, and is down again at t_down (stays down). how 0..1: how long the neck gets. if there is time it comes in two goes: first only the eyes. look: how far it looks left and right"""
    n=t_down-t_up;two=n>1.35;a=float(_ss(0,.30,T-t_up));K=[(-9e9,0.),(t_up+.26,.50 if two else 1.)]+([(t_up+.26+min(.42*n,.75),1.)] if two else []);e=quick(T,*K,d=.24 if two else .26,over=.08);k=float(_ss(-.10,.03,T-t_down));over=float(_ss(0,.05,T-t_down))*math.exp(-max(T-t_down-.05,0)/.07);u=e*(1-k);t2=K[-1][0]
    tr=quick(T,(-9e9,0.),(t_up+.42,look),(min(t2+.28,t_down-.25),-look*.8),d=.11)*(1-k);q=_down(1-u,style);w=.75*min(u*2,1.)
    return mixed(q,dict(stretch=how*max(u-.35,0)/.65,crouch=0.,wide=max(w,.5),turn=tr,tilt=.16*u*(1 if tr>=0 else -1)*min(abs(tr)*3,1),nod=.10*u,squash=1-.10*over,thin=.35*u,blink=max(_pulse(T,t2+.18,.06),float(_ss(-.05,.03,T-t_down)*(1-_ss(.25,.35,T-t_down)))),wings=.12*over))
def sfidget(T,seed=0.,much=1.,every=2.3):
    """a snail that is only standing there: its stalks feel about, each for itself, one dips now and then, it breathes"""
    f=lambda a,b,c:.55*math.sin(a*T+c+seed*2)+.45*math.sin(b*T+c*1.7+seed);st=[.94,.94];ey=[1.,1.]
    for k in(0,1):
        j=int((T+seed*5+k*every*.5)//every);r=np.random.default_rng(int(seed*71)+j*17+k*5).random(3);t=(j+.25+.45*r[0])*every-seed*5-k*every*.5;d=.42*float(_ss(-.10,.02,T-t)*(1-_ss(.12,.55,T-t)))*(r[1]>.45);st[k]-=d*much
    b=_blinks(T,seed+3,3.4,.16);return dict(stalks=tuple(st),eyes=1-b,sway=((-.30+.34*much*f(.93,1.7,0.),.25*much*f(1.1,2.1,1.)),(.30+.34*much*f(.81,1.5,2.),.25*much*f(.97,1.9,3.))),rise=.10*much*(1+f(.6,1.1,4.)),turn=.14*much*f(.5,.83,5.),breath=.5+.5*math.sin(2*math.pi*.6*T+seed))
def sduck(T,t,fright=1.,late=0.,which=1):
    """the snail is gone into its shell at t: eyes first, then head and foot, and the shell plops down and rocks. late: that many seconds one eye (which: 0 or 1) stays outside and looks, then it is gone too. put it AFTER sfidget or crawl in mixed()"""
    u=T-t;pre=fright*float(_ss(-.34,-.18,u)*(1-_ss(-.10,-.02,u)));q=lambda a,b:float(_ss(a,b,u));st=[(1+.06*pre)*(1-q(-.10,.03))]*2;p=q(-.05,.14);l=1.
    if late>0:l=q(late-.05,late+.08);st[which]=(1+.06*pre)*(1-.10*q(-.06,.08)*(1-q(.10,.25)))*(1-q(late-.07,late+.05));p=p*(.76+.24*l)
    v=max(u-.10,0);rk=float(_ss(.06,.13,u))*math.exp(-v/.20);v2=max(u-late-.04,0) if late>0 else 0.;rk2=float(_ss(0,.06,u-late))*math.exp(-v2/.16)*.5 if late>0 else 0.
    lk=.8*q(.16,.28)*(1-2*q(.5*late+.05,.5*late+.18)) if late>.3 else 0.
    return dict(pull=p,stalks=tuple(st),feelers=1-q(-.10,.02),eyes=(1-q(-.08,-.02) if late<=0 or which!=0 else 1.,1-q(-.08,-.02) if late<=0 or which!=1 else 1.),rise=.5*pre,tilt=.17*rk*math.sin(2*math.pi*3.4*v)+.12*rk2*math.sin(2*math.pi*4*v2),pitch=.10*rk*math.cos(2*math.pi*3.1*v)-.05*pre,shell=.0035*pre*0,sway=((-.45*pre+lk,-.2*pre),(.45*pre+lk,-.2*pre)))
def speep(T,t_up,t_down,how=.75,first=0,look=.9):
    """the snail is in its shell, and from t_up on looks out: one eye comes first and feels round, then the other, then the head. gone again at t_down. how 0..1: how much of it comes out"""
    n=t_down-t_up;s=min(n/1.9,1.);u=(T-t_up)/s;d=T-t_down;q=lambda a,b:float(_ss(a,b,u));g=float(_ss(-.10,.03,d));gp=float(_ss(-.05,.14,d));a=.94*q(.12,.55);b=.94*q(.72,1.05);st=[0,0];st[first]=a*(1-g);st[1-first]=b*(1-g);p=1-.30*q(0,.30)-(how-.30)*q(.62,1.10) if how>.3 else 1-how*q(0,.30);p=p+(1-p)*gp;v=max(d-.10,0);rk=float(_ss(.06,.13,d))*math.exp(-v/.20);sd=-1 if first==0 else 1;x=look*(sd*q(.40,.62)-1.7*sd*q(.80,1.0)+.7*sd*q(1.45,1.7));w0=math.sin(2*math.pi*2.4*max(u,0))*.05*q(0,.1)*(1-q(.2,.5))
    return dict(pull=p,stalks=tuple(st),eyes=1-float(_ss(-.08,-.02,d)),feelers=q(.8,1.2)*(1-g),sway=((x*.55-.15,.15),(x*.55+.15,.15)),rise=.35*q(.7,1.2)*(1-gp),turn=.25*x*(1-gp)*q(.8,1.1),tilt=.17*rk*math.sin(2*math.pi*3.4*v)+w0,pitch=.10*rk*math.cos(2*math.pi*3.1*v)-.03*w0)
def _run(T,a,b,e=.45):
    """how long it has been going at full speed, when it starts gently at a and stops gently at b"""
    f=lambda x:0. if x<=0 else (e*((x/e)**3-.5*(x/e)**4) if x<e else x-.5*e)
    return f(T-a)-(f(T-b) if b is not None else 0.)
def crawl(T,path,t0=0.,t1=None,speed=.020,s0=.05,beat=.95):
    """glides along a path: a Path from kit8 (or any function metres -> (place, yaw)). starts at t0 from s0 metres, stops at t1. speed in metres a second. the ripple in its foot, the lagging shell and the nodding stalks go with it"""
    way=path.at if hasattr(path,'at') else path;v=(_run(T+.05,t0,t1)-_run(T-.05,t0,t1))/.1;r=_run(T,t0,t1);surge=math.sin(2*math.pi*beat*T);d=s0+speed*(r+.10/beat*surge*v*.55);acc=((_run(T+.15,t0,t1)-_run(T+.05,t0,t1))-(_run(T-.05,t0,t1)-_run(T-.15,t0,t1)))/.02
    y=lambda q:way(q)[1];w=lambda x:(x+math.pi)%(2*math.pi)-math.pi;y0=y(d);bk=w(y(d-.022)-y0);fw=w(y(d+.03)-y0);return dict(at=way(d)[0],yaw=y0,way=way,s0=d,wave=r*2*math.pi*1.35,lag=1.15*bk,tilt=.22*bk+.030*v*math.sin(2*math.pi*beat*.5*T+.6),pitch=-.045*float(np.clip(acc,-1.5,1.5))-.030*v*math.sin(2*math.pi*beat*T-.9),turn=.75*fw,sway=((-.28+.8*fw-.08*v*surge,.16*v*math.sin(2*math.pi*beat*T+.7)),(.28+.8*fw+.08*v*surge,.16*v*math.sin(2*math.pi*beat*T+1.1))),rise=.12+.08*v*math.sin(2*math.pi*beat*T+.3),nod=.05*v*surge)
def _pulse(T,t,w):return math.exp(-((T-t)/w)**4)
