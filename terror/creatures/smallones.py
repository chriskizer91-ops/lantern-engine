"""the two small ones who play along: the BIRD (a brown dipper with a white bib) and the SNAIL. both can duck, peep and look.

   from smallones import *          (short names; if a scene has a hop or bow of its own: import smallones as Q)
   b=Bird();  v,f=b.pose(at,yaw,ground=w.y,**hide(T,12.4,13.5,16.))          for show(things=[(v,f)])
   s=Snail(); v,f=s.pose(at,yaw,ground=w.y,hand=-1,**shide(T,12.4,13.5,16.))
   every knob is written down at pose(). helpers are functions of time that give knobs; put several together with mixed(a,b,...).
   bird: fidget bob bow hop hops duck peep hide · snail: sfidget sduck speep shide crawl trail · glim: a small light for a dark wood
   on the stage: the bird is never seen flat from the front (yaw .25 to .6, home with the same sign). the snail looks away from the sun, or its eyes throw round shadows on its shell: 'late', 'moon' yaw .4 to 1.2 with hand=-1; 'fresh' yaw -.4 to -1.2 with hand=1. in a wide picture size 1.5 to 1.8 for the snail"""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../engine']
import numpy as np
from terror import _cones,_ball,rot
from things8 import join,moved
A=np.array
def _ss(a,b,x):k=np.clip((np.asarray(x,float)-a)/(b-a),0.,1.);return k*k*(3-2*k)
def _rng(n):return np.random.default_rng(int(n)%(1<<31))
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
NECK=A([0,.086,.022]);HEADC=A([0,.1015,.0405]);HIP=A([0,.047,-.004]);EYEB=A([.0187,.1064,.0571]);EYER=.0064;EYEX=A([.84,.10,.54]);GAPE=A([0,.0990,.0630]);TAILP=A([0,.0640,-.0440]);SHO=A([.0330,.0790,.0260]);UPN=A([0,.80,.60])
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
        s.sv,s.sf,s.sn=v,f,nm;c,_=s._cloth(v,nm);s.sc=c*(.75+.22*(1-_ss(.026,.040,np.linalg.norm(v-HEADC,axis=1))))[:,None]
        space=lambda p:(.00180+.00115*_ss(.030,.044,np.linalg.norm(p-HEADC,axis=1))+.0004*_ss(.0,-.04,p[:,2]))/fine
        P,N=_sow(v,f,nm,space,r);E=np.stack([EYEB*A([-1,1,1]),EYEB]);de=np.min([np.linalg.norm(P-e,axis=1) for e in E],0);bk=np.linalg.norm((P-GAPE-A([0,.0012,.0040]))/A([.0075,.0062,.0080]),axis=1);k=(de>EYER*1.28)&(bk>.50);rm=[]
        for e,sd in zip(E,(-1,1)):
            ax=_un(EYEX*A([sd,1,1]));x=_un(np.cross(A([0,1.,0]),ax));y=np.cross(ax,x)
            for q,m in((1.00,30),(1.17,32)):a=(np.arange(m)+r.random(m)*.5)/m*2*np.pi;rm.append(e+(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y)*EYER*q+ax*EYER*.30)
        rm=_lay(_bird_skin,np.concatenate(rm),0.);nk=k.sum();P=np.concatenate([P[k],rm]);N=np.concatenate([N[k],_grad(_bird_skin,rm)]);de=np.min([np.linalg.norm(P-e,axis=1) for e in E],0);bk=np.linalg.norm((P-GAPE-A([0,.0012,.0040]))/A([.0075,.0062,.0080]),axis=1);rim=np.arange(len(P))>=nk
        T=s._flow(P,N);S=np.cross(T,N);d=space(P);hd=1-_ss(.026,.040,np.linalg.norm(P-HEADC,axis=1));n=len(P);L=d*(3.5+.9*r.random(n))*(1+.25*hd);W=d*(.98-.20*hd)*(.9+.2*r.random(n))
        near=np.clip((de-EYER*1.1)/.006,0,1);s.nr=np.minimum(near,np.clip((bk-.45)/1.4,0,1));L*=.45+.55*near;L*=np.where(bk<1.7,.30+.70*np.clip(bk-.50,0,2)/1.20,1.);W*=np.where(bk<1.3,.62+.38*np.clip(bk-.50,0,2)/.80,1.);hid=_ss(.022,.029,np.abs(P[:,0]))*_ss(.040,.028,P[:,2])*_ss(.045,.052,P[:,1])*_ss(.092,.082,P[:,1]);u=s._under(P);L=L*(1-.38*np.maximum(hid,u));s.nr=s.nr*(1-.75*hid)*(1-u);L=np.where(rim,.0036*(.8+.4*r.random(n)),L);W=np.where(rim,.00095,W)
        U,V,F=_feather(r,n);s.nf=n;m=U.shape[1];jit=r.normal(size=n)*.10;ca,sa=np.cos(jit),np.sin(jit);T2=T*ca[:,None]+S*sa[:,None];S2=S*ca[:,None]-T*sa[:,None]
        x=P[:,None]+T2[:,None]*(U*L[:,None])[...,None]+S2[:,None]*(V*W[:,None])[...,None];hh=(-.00025+U*(.00135+.0006*r.random(n)[:,None])*(d/.0024)[:,None]-.00035*V**2*(1+U));x=_lay(_bird_skin,x.reshape(-1,3),hh.reshape(-1),3).reshape(n,m,3)-P[:,None];s.loc=np.stack([(x*S[:,None]).sum(-1),(x*T[:,None]).sum(-1),(x*N[:,None]).sum(-1)],-1).astype(np.float32)
        nn=np.stack([.55*V,-.10-.10*U,1.+0*U],-1);s.lon=_un(nn).astype(np.float32);C,W_=s._cloth(P+T*(L*.5)[:,None],N);C=C*(1+(.40-.22*hd)*(r.random(n)-.5))[:,None]*(1+(.05-.02*hd[:,None])*r.normal(size=(n,3)));fr=np.arange(m)>=15;dep=((.50+.26*hd)[:,None]+(.55-.27*hd)[:,None]*U)*np.where(fr,1.10,1.);s.ro=np.repeat((.55+.27*hd)[:,None],m,1).astype(np.float32);s.fc=np.clip(C[:,None]*dep[...,None],0,.86).astype(np.float32);s.fP,s.fT,s.fS,s.fN=P,T,S,N;s.fF=(F[None]+(np.arange(n)*m)[:,None,None]).reshape(-1,3);s.fm=m;s.jl=r.random(n);s.hd=hd
        # fine down between the feathers, so that no edge is hard
        k=r.choice(len(f),int(7000*fine));q=np.flatnonzero(np.linalg.norm(v[f[:,0]]-HEADC,axis=1)<.034);k=np.concatenate([k,r.choice(q,int(5200*fine))]);b=r.dirichlet([1,1,1],len(k));p=(v[f[k]]*b[:,:,None]).sum(1);q=_un((nm[f[k]]*b[:,:,None]).sum(1));ok=(np.min([np.linalg.norm(p-e,axis=1) for e in E],0)>EYER*1.05)&(np.linalg.norm((p-GAPE-A([0,.0012,.0040]))/A([.0075,.0062,.0080]),axis=1)>.52);p,q=p[ok],q[ok];t=s._flow(p,q);n=len(p);d=_un(t*.9+q*.42+r.normal(size=(n,3))*.22);sd=_un(np.cross(d,r.normal(size=(n,3))));c,_=s._cloth(p,q);hh=1-_ss(.026,.040,np.linalg.norm(p-HEADC,axis=1));o,g=_cones(p,d,sd,(.0052-.0012*hh)*(.7+.6*r.random(n))*(.55+.45*np.clip((np.min([np.linalg.norm(p-e,axis=1) for e in E],0)-EYER)/.005,0,1)),.00017+.00003*hh,t*.35-q*.35,c*.8,np.clip(c*1.45+.01,0,.88),.5,15,3,3);s.dv,s.dF=o,g;s.dP,s.dT,s.dN=p,t,q;s.dS=np.cross(t,q);k=len(o)//n;x=o[:,:3].reshape(n,k,3)-p[:,None];s.dl=np.stack([(x*a[:,None]).sum(-1) for a in(s.dS,s.dT,s.dN)],-1);x=o[:,3:6].reshape(n,k,3);s.dn=np.stack([(x*a[:,None]).sum(-1) for a in(s.dS,s.dT,s.dN)],-1)
        s._shawl(r);s._wing(r);s._tail(r);s._lids(r)
    # ---- colours and lie of the feathers
    def _cloth(s,p,n):
        """brown head, white bib, a rust band, dark belly and back"""
        x,y,z=np.abs(p[:,0]),p[:,1],p[:,2];r=np.random.default_rng(3);wob=(.0022*np.sin(x*520+z*340)+.0016*np.sin(y*700+x*300))*(1-_ss(.052,.062,z));brown=A([.082,.031,.021]);nape=A([.052,.027,.023]);white=A([.80,.77,.69]);rust=A([.29,.066,.018]);dark=A([.030,.022,.023]);back=A([.036,.031,.034])
        top=np.minimum(.0975-.62*(.058-z)-.10*np.maximum(x-.018,0),.0985)+wob;low=.0485+.16*np.maximum(.050-z,0)+wob;bib=(z>.0135)&(y<top)&(y>low);head=_ss(-.004,.022,(p-NECK)@UPN);c=back+(nape-back)*_ss(-.02,.02,z)[:,None];c=c+(brown-c)*head[:,None];k=_ss(-.018,.022,z)*(1-_ss(.050,.058,y));c=np.where((y<=low)[:,None]|((z<=.0135)&(y<.055))[:,None],dark+(rust-dark)*(k*_ss(.024,.036,y+.10*np.maximum(z,0)))[:,None],c);u=s._under(p);c=np.where(bib[:,None],white*(1-u[:,None])+(dark*.5+nape*.7)*u[:,None],c);return c,bib&(u<.5)
    def _under(s,p):
        """0..1: is this place of the body behind the front edge of the closed wing?"""
        if not hasattr(s,'uw'):
            from scipy.spatial import cKDTree
            a,q=np.meshgrid(np.linspace(-.030,.075,54),np.linspace(-.030,.030,31),indexing='ij');s.ua=(a.ravel(),q.ravel());s.uw=cKDTree(_lay(_bird_skin,s._wrap(a,q,0*a)[0].reshape(-1,3),0.))
        d,i=s.uw.query(p*A([0,1,1])+np.abs(p)*A([1,0,0]));a,q=s.ua[0][i],s.ua[1][i];return _ss(-.0135,-.0105,a+.10*np.abs(q))*(1-_ss(.0205,.0225,np.abs(q)))*(d<.006)
    def _flow(s,p,n):
        """which way they lie: away from the beak on the head, down the chest, back along the body, round the eye"""
        a=p-GAPE-A([0,.001,-.004]);w=(1-_ss(.022,.046,np.linalg.norm(p-HEADC,axis=1)))[:,None];g=_un(a)*w+(1-w)*_un(A([0,-.42,-1.]))
        for e in(EYEB*A([-1,1,1]),EYEB):d=p-e;l=np.linalg.norm(d,axis=1,keepdims=True);g=g+_un(d)*1.5*np.exp(-(l/.0085)**2)
        g=g-n*(g*n).sum(1,keepdims=True);return _un(g)
    def _shawl(s,r):
        """small feathers rooted on the breast and shoulder, in front of the wing; their tips lie over its front edge. they belong to the body, so the wing opens from under them"""
        p0,q0,L0,j0=[],[],[],[]
        for j,(p,L) in enumerate(((-.0150,.0135),(-.0112,.0135),(-.0070,.0130),(-.0025,.0120))):m=13-j%2;t=np.linspace(-1,1,m);q0.append(.0195*t+r.normal(size=m)*.0004);p0.append(p+.0045*t**2+r.normal(size=m)*.0005);L0.append(L*(.9+.2*r.random(m)));j0.append(np.full(m,j))
        p,q,L,j=map(np.concatenate,(p0,q0,L0,j0));a=_lay(_bird_skin,s._wrap(p,q,0*p)[0],-.0003);b=s._wrap(p+L,q*.95,.0056+.0004*j)[0];N=_grad(_bird_skin,a);T=b-a;Ln=np.linalg.norm(T,axis=1);T=_un(T);N=_un(N-T*(N*T).sum(1,keepdims=True));S=np.cross(T,N);n=len(a);U,V,F=_feather(r,n,8);x=T[:,None]*(U*Ln[:,None])[...,None]+S[:,None]*(V*.00215*(.9+.2*r.random(n))[:,None])[...,None]+N[:,None]*(.0016*np.sin(np.pi*np.clip(U,0,1))-.0008*V**2)[...,None]
        k=_ss(.066,.092,a[:,1])[:,None];C=(A([.050,.029,.023])*(1-k)+A([.074,.031,.022])*k)*(.82+.36*r.random(n))[:,None];C=np.clip(C[:,None]*(.62+.45*U)[...,None],0,1);nn=_un(np.stack([.5*V,-.15-.1*U,1.+0*U],-1));o=dict(P=[],T=[],S=[],N=[],l=[])
        for sd in(1,-1):
            m=A([sd,1,1]);P_,T_,N_=a*m,T*m,N*m;S_=np.cross(T_,N_);y=x*m;o['P'].append(P_);o['T'].append(T_);o['S'].append(S_);o['N'].append(N_);o['l'].append(np.stack([(y*S_[:,None]).sum(-1),(y*T_[:,None]).sum(-1),(y*N_[:,None]).sum(-1)],-1))
        c=np.concatenate;s.sw=dict(P=c(o['P']),T=c(o['T']),S=c(o['S']),N=c(o['N']),loc=c(o['l']).astype(np.float32),lon=c([nn,nn*A([-1,1,1])]).astype(np.float32),fc=c([C,C]).astype(np.float32),jl=r.random(2*n),F=(F[None]+(np.arange(2*n)*s.fm)[:,None,None]).reshape(-1,3))
    # ---- wings: laid out flat (p along, q across), then wrapped round the body
    def _wing(s,r):
        U,V,C,F,B,D,H,b=[],[],[],[],[],[],[],0;s.wA=[];grey=A([.034,.035,.041]);rows=(A([0.,.12,.45,.76,.90,.985]),A([.55,.9,1.,.88,.62,.20]))
        def lay(base,tip,wd,h,col,spread,rw=rows,fr=7,edge=1.,fray=.35,root=1.,tip_=.0010):
            nonlocal b
            n=len(base);u,v,f=_feather(r,n,fr,rw,fray,(-1.,-.78,-.12,0.,.12,.78,1.));d=tip-base;L=np.linalg.norm(d,axis=1);an=np.arctan2(d[:,1],d[:,0]);m=u.shape[1];U.append((u*L[:,None]).ravel());V.append((v*wd[:,None]).ravel());B.append(np.repeat(base,m,0));D.append(np.repeat(np.stack([an,spread],1),m,0));H.append((h[:,None]*(root+(1-root)*_ss(0,.5,u))+tip_*u-.0011*v**2*(.4+.6*u)).ravel());q=np.abs(v);wf=np.maximum(np.interp(u,rw[0],rw[1]),.2);e_=np.clip(np.maximum(q/wf-.78,(u-.93)*3)/.22,0,1);sh=(.60+.30*u)*(1-.30*np.exp(-(q/.09)**2));c=col[:,None]*sh[...,None]*(1+1.15*edge*e_[...,None]*(.4+.6*u[...,None]));C.append(c.reshape(-1,3));F.append((f[None]+(np.arange(n)*m)[:,None,None]).reshape(-1,3)+b);b+=n*m
        brn=A([.044,.027,.023]);n=10;t=np.linspace(0,1,n);j=r.normal(size=n);base=np.stack([.024+.006*t,-.0125+.0255*t],1);tip=np.stack([.1150-.050*t**.9+.0015*j,-.0015-.0060*np.sin(t*3.1)+.0170*t**1.4],1);lay(base,tip,.0043+.0014*t,.0004+.0030*t,grey*(.62+.22*r.random(n))[:,None],-(1-t)*.95+.15,edge=1.2,fray=.16)          # the long ones
        n=9;t=np.linspace(0,1,n);j=r.normal(size=(2,n));base=np.stack([.0150+.003*t,-.0155+.031*t],1);lay(base,base+np.stack([.0330-.007*t+.0012*j[0],.0055*(1-2*t)+.001],1),np.full(n,.0036),.0038+.0014*t+.0002*j[1],grey*(.72+.30*r.random(n))[:,None],-(1-t)*.55+.1,fray=.4,edge=1.)
        for k,(p0,L,w,n) in enumerate(((.0125,.0170,.0026,15),(.0070,.0150,.0024,16),(.0020,.0130,.0022,16),(-.0025,.0115,.0021,15),(-.0058,.0105,.0023,14),(-.0080,.0085,.0024,13))):          # small ones, row over row, browner toward the shoulder
            n+=4;t=np.linspace(-1,1,n);t=.5+.5*np.sign(t)*np.abs(t)**.72;j=r.normal(size=n);q=(-.0190+.038*t)*(1-.07*k-.06*(k==4)-.10*(k==5));pp=p0+.012*np.abs(2*t-1)**2.2+.0011*j;base=np.stack([pp,q],1);mx=min(.16*k,.8);lay(base,base+np.stack([L*(1+.15*r.normal(size=n)),-.16*q+.0008*r.normal(size=n)],1),w*(1+.40*np.abs(2*t-1)**2),np.full(n,.0043+.0005*min(k,3))+.0004*r.random(n),(grey*(1-mx)+brn*mx)*(.62+.55*r.random(n))[:,None],-(1-t)*.3,fr=8,fray=.9,edge=.5,root=(1,1,1,.7,.35,.05)[k],tip_=-.0008 if k==0 else .0006)
        s.wU,s.wV,s.wB,s.wD,s.wH=np.concatenate(U),np.concatenate(V),np.concatenate(B),np.concatenate(D),np.concatenate(H);s.wC=np.concatenate(C).astype(np.float32);s.wF=np.concatenate(F)
        # the hand underneath: a flat mitten, so that nothing shines through
        a=np.linspace(0,1,18);q=np.linspace(-1,1,13);pa=-.0070+.0685*a;hw=np.maximum(.0178*np.clip(np.minimum(a*12,1),0,1)**.5*(1-.62*a**1.5)*np.clip((1-a)*8,0,1)**.5,.0002);P=np.stack(np.broadcast_arrays(pa[:,None],q[None]*hw[:,None]+(.0050*a**1.5)[:,None]),-1);s.hP=P;s.cp=np.linspace(-.016,.112,14);s.cq=np.linspace(-.020,.020,5);a,q=np.meshgrid(s.cp,s.cq,indexing='ij');q=q*(1-.8*_ss(.045,.085,a));s.cx=_lay(_bird_skin,s._wrap(a,q,0*a)[0].reshape(-1,3),0.);s.cn=_grad(_bird_skin,s.cx)
    def _wrap(s,p,q,h):
        """from the flat wing to the closed wing on its right side (+x)"""
        k=np.clip(p/.108,-.1,1.05);a,b,c=A([.0325,.0735,.0390]),A([.0590,.0725,-.0060]),A([.0085,.0625,-.0830]);m=a*((1-k)**2)[...,None]+b*(2*k*(1-k))[...,None]+c*(k**2)[...,None];tg=_un(2*(1-k)[...,None]*(b-a)+2*k[...,None]*(c-b));up=A([-.20,.98,.08]);up=_un(up-tg*(tg@up)[...,None]);out=np.cross(up,tg);out=out*np.sign(out[...,:1]+1e-9);R=.034-.010*k;an=q/R;x=m+up*(np.sin(an)*R)[...,None]+out*((np.cos(an)-1)*R+h)[...,None];n=out*np.cos(an)[...,None]+up*np.sin(an)[...,None]
        d=_bird_skin(x.reshape(-1,3)).reshape(h.shape);e=.0030+h-d;f=1-_ss(-.004,.018,p);t=-.0040+.0070*_ss(-.008,.018,p)+h-d;x=x+n*((1-f)*.5*(e+np.sqrt(e*e+.0010**2))+f*t)[...,None]          # never into the body; only its front edge goes in under the feathers of the breast
        y=x.reshape(-1,3).copy();m=n.reshape(-1,3).copy();wt=((1-_ss(.050,.098,p))*np.ones(h.shape)).ravel();c=(-.0040+.0065*_ss(-.008,.018,p)+h-.0018*_ss(.012,.019,np.abs(q))).ravel()
        for _ in range(5):g=_grad(_bird_skin,y);over=np.maximum(_bird_skin(y)-c,0)*wt;y-=g*over[:,None]          # and it lies close, all along the back
        m=_un(m*(1-.8*wt)[:,None]+g*(.8*wt)[:,None]);return y.reshape(x.shape),m.reshape(n.shape),tg,up
    def _wings(s,lift,spread,flap,sag):
        """both wings, in the body's own space. sag: how the body under them has moved, at the places s.cp along the wing (one list for each side)"""
        key=round(float(spread),3);v,f,pp=s.wK[1] if getattr(s,'wK',(None,))[0]==key else s._laid(key);s.wK=(key,(v,f,pp));out=[]
        for side,li,fl,D in zip((-1,1),lift,flap,sag):
            D=(D*A([side,1,1])).reshape(len(s.cp),len(s.cq),3);u=np.clip((pp[:,0]-s.cp[0])/(s.cp[1]-s.cp[0]),0,len(s.cp)-1.001);w=np.clip((pp[:,1]-s.cq[0])/(s.cq[1]-s.cq[0]),0,len(s.cq)-1.001);i,j=u.astype(int),w.astype(int);u,w=(u-i)[:,None],(w-j)[:,None];dd=(D[i,j]*(1-w)+D[i,j+1]*w)*(1-u)+(D[i+1,j]*(1-w)+D[i+1,j+1]*w)*u;d0=D[2,2]*.9+D[3,2]*.1;k=1-float(_ss(0,.7,li));R=rot(-.42*li,.50*li,0)@rot(0,0,.80*li+fl);o=v.copy();x=v[:,:3]+(dd-d0)*k;o[:,:3]=(x-SHO)@R.T+SHO+A([.004*li,.004*li,0])+d0;o[:,3:6]=v[:,3:6]@R.T
            if side<0:o[:,[0,3]]*=-1
            out.append((o,f))
        return join(out)
    def _laid(s,spread):
        L=[];an=s.wD[:,0]+s.wD[:,1]*spread;c,q=np.cos(an),np.sin(an);k=1+.10*spread;p=s.wB[:,0]+c*s.wU*k-q*s.wV;w=s.wB[:,1]+q*s.wU*k+c*s.wV;x,n,tg,up=s._wrap(p,w,s.wH*(1-.80*_ss(.0095,.0185,np.abs(w))*(1-_ss(.045,.075,p))));cam=(s.wV/.0036)[:,None];n=_un(n+(-q[:,None]*tg+c[:,None]*up)*np.clip(cam,-1.2,1.2)*.30);o=np.zeros((len(x),12),np.float32);o[:,:3]=x;o[:,3:6]=n;o[:,6:9]=s.wC;o[:,9]=.55;o[:,11]=15;H=s.hP;L=[(o,s.wF)];pp=[np.stack([p,w],1)]+[H.reshape(-1,2)]*2
        for h,sg in((.0002,1),(-.0022,-1)):x,n,_,_=s._wrap(H[...,0],H[...,1],np.full(H.shape[:2],h)+(.0012*(1-_ss(.0,.022,H[...,0])) if sg>0 else 0.));L.append(_grid(x,n*sg,A([.050,.030,.024]) if sg>0 else A([.050,.042,.041]),.7,15))
        return (*join(L),np.concatenate(pp))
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
        pit=lean+.44*bow+.07*flat-.10*stretch+.08*puff;Bq=rot(0,pit,roll);sq=A([1+(1-squash)*.5,squash,1+(1-squash)*.5]);Rw=rot(yaw)*size
        # how far it can go down before the belly lies on the ground
        fl=1+.06*puff-.30*flat-.03*thin;q=(_BELLY-A([0,.060,0]))*A([1,fl,1])+A([0,.060-.0068*puff+.0012*thin,0]);bel=(((q-HIP)*sq)@Bq.T+HIP)[:,1].min();dn_=min(max(crouch,.98*flat,.80*puff)+.25*min(crouch,puff),1.);rise=dy+air/size-dn_*max(bel-.0012,0.)+.0030*bow*(1-dn_)
        def body(x):return ((x-HIP)*sq)@Bq.T+HIP+A([sway/size,rise,-.0065*bow*(1-dn_)])
        nod=nod+.30*bow-.16*flat+.05*puff;th=A([0,.0200*stretch-.0100*puff-.0290*flat,.0070*stretch-.0070*puff+.0120*flat]);Rh=rot(turn,nod,tilt)
        if look is not None:
            q=(A(look,float)-A(at,float))@Rw/size**2-A([sway/size,rise,0])-HIP;q=q@Bq/sq+HIP-(HEADC+th);y=math.atan2(q[0],q[2]);e=-math.atan2(q[1],math.hypot(q[0],q[2]));
            if side:y=y-side*.95
            y=float(np.clip(y,-1.9,1.9));Rh=rot(turn+y*much,nod*(1-much)+float(np.clip(e,-.9,.9))*much,tilt)
        th0=th-A([0,.0200,.0070])*.70*stretch;ax,an=_axis(Rh);k=max(Rh[1,2]*-1.,0.);th=th+Rh@A([0,.0060*k,0])+A([0,.0010*k,.0120*k])*(1-.4*puff)          # a nodding head slides forward, or it would sink into the chest
        tip=body((A([[0,.0990,.093],[0,.0800,.062]])-NECK)@Rh.T+NECK+th)[:,1].min();cl=.0035+.0085*bow*(1-dn_);rise+=.5*((cl-tip)+math.sqrt((cl-tip)**2+.0015**2))          # and the beak stays out of the ground
        def shape(x,n,hd=1.):
            e=(x-NECK)@UPN;w=_ss(-.006,.022,e);wt=_ss(-.030,.024,e);m=1-w;d=x-A([0,.060,-.002]);g=A([1+.13*puff-.13*thin+.07*flat,fl,1-.05*puff+.06*flat-.04*thin]);x=x+d*(g-1)*m[:,None]+n*((.0068*puff)*m+.0026*puff*w-.0016*thin*w+.0011*(breath-.5)*np.exp(-((x[:,2]-.028)/.032)**2)*m)[:,None]
            if stretch or thin:q=4*wt*(1-wt)*(.20*stretch+.10*thin)+wt*.04*stretch;c=NECK+((x-NECK)@UPN)[:,None]*UPN;x=x+(c-x)*q[:,None]
            R=_turn(ax,an*w*hd);return np.einsum('nij,nj->ni',R,x-NECK)+NECK+(th if hd else th0)*wt[:,None]
        out=[]
        def frames(P,T,S,N,e=.0006,hd=1.):
            full=lambda x,n:body(shape(x,n,hd));p=full(P,N);t=_un(full(P+T*e,N)-p);b=full(P+S*e,N)-p;b=_un(b-t*(b*t).sum(1,keepdims=True));n=np.cross(t,b);n*=np.sign((n*np.cross(full(P+T*e,N)-p,b)).sum(1,keepdims=True));return p,t,b,n
        flip=np.sign((np.cross(s.fT,s.fS)*s.fN).sum(1).mean())
        # skin, feathers, down
        p=body(shape(s.sv,s.sn));o,_=_grid(p.reshape(1,-1,3),np.zeros_like(p),0.,.8,15);f=s.sf;fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]);nn=np.stack([sum(np.bincount(f[:,q],fn[:,a],len(p)) for q in range(3)) for a in range(3)],1);c=p.mean(0);nn=_un(nn);nn*=np.sign((nn*(p-c)).sum(1).mean());o[:,3:6]=nn;o[:,6:9]=s.sc;out.append((o,f))
        p,t,b,n=frames(s.fP,s.fT,s.fS,s.fN);n=n*flip;up=.17*puff+.08*bow-.06*thin-.04*flat;up=up*(.6+.8*s.jl)*(1-.45*s.hd)*s.nr;ca,sa=np.cos(up),np.sin(up);t2=t*ca[:,None]+n*sa[:,None];n2=n*ca[:,None]-t*sa[:,None];l=s.loc*np.float32([1+.22*puff,1+.16*puff,1]);M=np.stack([b,t2,n2],1).astype(np.float32);x=np.einsum('nkj,nji->nki',l,M)+p[:,None].astype(np.float32);nr=np.einsum('nkj,nji->nki',s.lon,M);o=np.zeros((s.nf*s.fm,12),np.float32);o[:,:3]=x.reshape(-1,3);o[:,3:6]=nr.reshape(-1,3);o[:,6:9]=s.fc.reshape(-1,3);o[:,9]=s.ro.reshape(-1);o[:,11]=15;out.append((o,s.fF))
        z=s.sw;p,t,b,n=frames(z['P'],z['T'],z['S'],z['N'],hd=0.);n=n*flip;M=np.stack([b,t,n],1).astype(np.float32);o=np.zeros((len(p)*s.fm,12),np.float32);o[:,:3]=(np.einsum('nkj,nji->nki',z['loc'],M)+p[:,None].astype(np.float32)).reshape(-1,3);o[:,3:6]=np.einsum('nkj,nji->nki',z['lon'],M).reshape(-1,3);o[:,6:9]=z['fc'].reshape(-1,3);o[:,9]=.62;o[:,11]=15;out.append((o,z['F']))
        p,t,b,n=frames(s.dP,s.dT,s.dS,s.dN);n=n*flip;up=.45*puff-.05*thin;t2=t*math.cos(up)+n*math.sin(up);n2=n*math.cos(up)-t*math.sin(up);M=np.stack([b,t2,n2],1);o=s.dv.copy();o[:,:3]=(np.einsum('nkj,nji->nki',s.dl*(1+.25*puff),M)+p[:,None]).reshape(-1,3);o[:,3:6]=np.einsum('nkj,nji->nki',s.dn,M).reshape(-1,3);out.append((o,s.dF))
        # wings and tail go with the body
        def rigid(vf,x0,n0):v,f=vf;v=v.copy();d=shape(x0[None],n0[None])[0]-x0;v[:,:3]=body(v[:,:3]+d);v[:,3:6]=_un(v[:,3:6]/sq)@Bq.T;return v,f
        sag=[]
        for sd in(-1,1):x=s.cx*A([sd,1,1]);n_=s.cn*A([sd,1,1]);d=shape(x,n_,0.)-x;d[:,0]-=sd*min(puff,1.)*.0024*_ss(.012,.036,x[:,2]);sag.append(d)
        W,Wf=s._wings(wings,spread,flap,sag);W=W.copy();W[:,:3]=body(W[:,:3]);W[:,3:6]=_un(W[:,3:6]/sq)@Bq.T;out.append((W,Wf))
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
    def _lids(s,r):
        """small feathers for the lids, in the lid's own measure: a = how far behind its edge, b = from one corner to the other (both as angles on the eye)"""
        s.lid=[]
        for rows in((.15,.32,.50,.70,.92,1.16,1.42,1.70),(.10,.30,.52,.76)):
            a,b=[],[]
            for i,q in enumerate(rows):m=12-i%2;b.append(np.linspace(-1.32,1.32,m)+r.normal(size=m)*.07);a.append(np.full(m,q)+r.normal(size=m)*.055)
            a,b=np.concatenate(a),np.concatenate(b);n=len(a);u,v,f=_feather(r,n,7,fray=1.5);m=u.shape[1];s.lid.append((a[:,None],b[:,None],u,v,(f[None]+(np.arange(n)*m)[:,None,None]).reshape(-1,3),(.78+.44*r.random(n))[:,None]))
    def _eye(s,sd,head,hn,Bq,Rh,sh,blink,wide,puff=0.):
        """a round dark eye that lies in the feathers. shut: lids with feathers of their own in the colour of the head, a little flatter than the open eye, and one thick dark line like a sleeping smile"""
        k=float(np.clip(blink,0,1));ax=_un(EYEX*A([sd,1,1]));c=EYEB*A([sd,1,1])+ax*.0026*puff;r=EYER*(1+.14*wide);wu=A([0,1.,0])@Bq@Rh;up=_un(_un(A([0,1.,0])-ax*ax[1])*.18+_un(wu-ax*(wu@ax)+A([0,1e-3,0]))*.82);up=_un(up+_un(np.cross(up,ax))*sd*.17);x=np.cross(up,ax);M=np.stack([x,up,ax],1);hl=_un((sh@Bq@Rh)@M);hl=_un(hl+A([0,0,.55]));h2=_un(A([-hl[0]*.6,-.42,1.]));z0=.40;sq=1-.60*float(_ss(.35,1.,k))
        ck=c-ax*.0005*float(_ss(.35,1.,k))
        def lie(q):q=q.copy();q[...,2]=np.where(q[...,2]>z0,z0+(q[...,2]-z0)*sq,q[...,2]);return q@M.T*r+ck
        def out_(q):return _un(q*A([1,1,1/sq]))@M.T
        def col(p):
            q=np.arccos(np.clip(p[:,2],-1,1));k=np.zeros((len(p),3));k[:]=(.050,.019,.009);k+=np.clip(1-np.abs(q-.88)/.16,0,1)[:,None]*A([.060,.024,.007]);k*=(1-.9*_ss(1.02,1.16,q))[:,None];pu=1-_ss(.70,.76,q);k=k*(1-pu[:,None])+A([.0025,.002,.002])*pu[:,None];g=1-_ss(.23,.275,np.linalg.norm(p-hl,axis=1));k=k*(1-g[:,None])+A([.97,.97,.95])*g[:,None];g=.45*(1-_ss(.09,.15,np.linalg.norm(p-h2,axis=1)));return k*(1-g[:,None])+A([.8,.85,.9])*g[:,None]
        v,f=_ball(A([0,0,0.]),1.,col,.07,16,44);v=v.astype(float);v[:,:3]=lie(v[:,:3]*(1-.03*_ss(.5,1,k)));v[:,3:6]=v[:,3:6]@M.T;out=[(v.astype(np.float32),f)]
        # a thin dark rim
        n,m=48,8;a,b=np.meshgrid(np.linspace(0,2*np.pi,n,endpoint=False),np.linspace(0,2*np.pi,m,endpoint=False),indexing='ij');t=.075;Rr=.930;q=np.stack([(Rr+t*np.cos(b))*np.cos(a),(Rr+t*np.cos(b))*np.sin(a),.37-.22*float(_ss(.55,1.,k))+t*np.sin(b)],-1)@M.T*r+c;nr=np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],-1)@M.T;q=np.concatenate([q,q[:1]]);nr=np.concatenate([nr,nr[:1]]);out.append(_grid(q,nr,A([.105,.058,.038])*(1-.45*k),.6,15,True))
        if k>.01:
            brown=A([.086,.033,.022])
            for u,amt,(a0,b0,U,V,F,br) in zip((1,-1),(1.27,.70),s.lid):
                lim=np.pi*.5*(1-k*amt);sph=lambda a,b:np.stack([np.sin(b),u*np.sin(a)*np.cos(b),np.cos(a)*np.cos(b)],-1)
                th=lim+(np.pi*.64-lim)*np.linspace(0,1,12);be=np.linspace(-np.pi/2,np.pi/2,26);A_,B_=np.meshgrid(th,be,indexing='ij');p=sph(A_,B_);out.append(_grid(lie(p*1.012),out_(p),brown*.80,.85,15))
                a=lim+a0-u*U*.36+(.05 if u>0 else 0);b=b0*(1+.06*U)+V*.135;a=np.maximum(a,lim-.02) if u>0 else np.maximum(a,lim-.02);p=sph(a,np.clip(b,-1.5,1.5));nn=out_(p);e=np.stack([np.cos(b),0*b,0*b],-1)@M.T;g=np.stack([0*a,np.cos(a)*u,-np.sin(a)],-1)@M.T;ok=(a0[:,0]+lim<np.pi*.60);o,_=_grid(lie(p*1.004)+nn*(r*(.115*U*(1 if u>0 else .6)-.045*V**2))[...,None],_un(nn+e*.55*V[...,None]+g*(.12+.16*U)[...,None]),(brown*br[...,None]*(.78+.28*U)[...,None]).reshape(-1,3),.82,15);m=U.shape[1];out.append((o,F[np.repeat(ok,len(F)//len(ok))]))
            # the lash line: along the edge of the lid, and at its ends out over the feathers
            lim=np.pi*.5*(1-k*1.27);w=float(_ss(.45,1.,k));e=.30+.14*w;x_=np.linspace(-1,1,34)*(.88+(e+.06)*w);x_=np.where(x_*sd<0,x_*1.,x_*1.);i=np.abs(x_)<=.88;b=np.arcsin(np.clip(x_,-.88,.88));q=np.stack([x_,np.sin(lim)*np.cos(b),np.cos(lim)*np.cos(b)],-1);d=np.maximum(np.abs(x_)-.88,0);q[:,1]+=d*(.30*k-.1);q[:,2]-=d*.30;q=lie(q*np.where(i,1.045,1.)[:,None]);pf=ax*.0026*puff;d=_bird_skin(q-pf)-.0013
            if w>0:q=q-_grad(_bird_skin,q-pf)*(np.where(i,np.minimum(d,0),d)*w)[:,None]
            tp=np.clip(np.cos(np.linspace(-1,1,34)*np.pi/2),0,1)**.55;y_=_tube(q,r*(.026+.150*w)*(.10+.90*tp),A([.0025,.0016,.0016]),2.6,0,9);out.append(y_)          # a roughness above 1 has no shine at all: it stays black in the sun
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
        W=2.05;Rc,ro,rx=.0186,.0099,.0120;turns=3.7;m,n=420,64;ph=np.linspace(-2*np.pi*turns,0,m);g=np.exp(math.log(W)/(2*np.pi)*ph);end=math.radians(246);psi=end+ph;th=np.linspace(0,2*np.pi,n,endpoint=False);lip=np.exp(ph/.050);gg=g*(1+.045*lip);er=np.stack([0*psi,np.sin(psi),np.cos(psi)],1)
        wid=rx*gg**.62;dome=.0150*(1-g**.55)          # inner turns are narrower and stand further out on the side of the point: a small round dome, and a shallow hollow on the other side
        cx=dome;c=np.stack([cx,Rc*g*np.sin(psi),Rc*g*np.cos(psi)],1);ct,st=np.cos(th),np.sin(th);E=2.08;sup=(np.abs(ct)**E+np.abs(st)**E)**(-1/E)
        inn=np.clip(-ct,0,1)[None,:]*(1-.10*np.exp(ph/.5))[:,None];P=c[:,None]+er[:,None]*(ro*gg[:,None]*ct*sup*(1+.10*inn))[...,None]+A([1.,0,0])*(np.where(st>0,wid[:,None]*np.clip(g*9,0,1)[:,None]**.7,(dome+rx*(.56+.44*g**.6))[:,None])*st*sup)[...,None];rib=np.sin(ph*46+1.3*np.sin(ph*7))*.5+.5*np.sin(ph*113+2*np.sin(ph*11));P=P+(P-c[:,None])*(.0040*rib*np.clip(g*1.3,0,1))[:,None,None]
        tw=(th+np.pi)%(2*np.pi)-np.pi;bands=lambda a,w:1/(1+np.exp((np.abs(tw-a)-w)/.045));b=np.maximum.reduce([bands(.10,.115),bands(.72,.235),bands(-.52,.15),bands(-1.12,.20),bands(1.36,.12)]);r=np.random.default_rng(5);v=np.interp(ph,np.linspace(ph[0],0,60),r.random(60));wear=.86+.16*v+.05*rib;honey=A([.47,.235,.052])*(1-.35*(1-g))[:,None]+A([.09,.030,.012])*(1-g)[:,None];brown=A([.070,.020,.008]);col=(honey[:,None]*(1-b[None,:,None])+brown*b[None,:,None])*wear[:,None,None];su=np.exp(-((np.abs(tw)-np.pi)/.62)**2);col=col*(1-.55*su)[None,:,None];li=np.clip(np.exp(ph/.022),0,1)[:,None,None];col=col*(1-li)+A([.150,.062,.026])*li
        v,f=_grid(P,None,col,.20,0,True);nn=v[:,3:6];nn*=np.sign((nn*(P-c[:,None]).reshape(-1,3)).sum(1).mean())
        # the edge of the mouth: a thin rounded lip that runs out to nothing where it meets the turn before
        q=c[-1];rim=P[-1];w=.00055*(1-_ss(.45,.95,-ct));tg=A([0,math.cos(end),-math.sin(end)]);R_=_un(rim-q);an=np.linspace(-.6*np.pi,1.1*np.pi,8);L=rim[None]-R_[None]*w[None,:,None]+R_[None]*(np.cos(an)[:,None]*w[None])[...,None]+tg*(np.sin(an)[:,None]*w[None])[...,None];lv,lf=_grid(L,None,np.broadcast_to(A([.135,.056,.024]),(8*n,3)),.22,0,True);d=(lv[:,:3]-(rim-R_*w[:,None])[None].repeat(8,0).reshape(-1,3));lv[:,3:6]=_un(d+1e-9*tg)
        # inside of the mouth: a dark smooth throat, so that nobody looks through the skin
        k=m-46;I_=P[k:]-(P[k:]-c[k:,None])*.05;iv,if_=_grid(I_,None,np.broadcast_to(A([.120,.050,.024]),(46*n,3)),.35,0,True);iv[:,3:6]*=np.sign((iv[:,3:6]*(c[k:,None]-I_).reshape(-1,3)).sum(1).mean())
        s.sh=join([(v,f),(lv,lf),(iv,if_),_ball(c[0],.0012,honey[0]*.8,.25,0,10,(1.4,1,1))]);s.apc=c[-1]+0.;s.apt=tg          # the mouth of the shell: its middle, and which way it opens
        s.rest=SH_PIV-A([0,s.apc[1],s.apc[2]])-A([0,-.0040,.0015])
    # ---- the soft body, straight along z; it is bent along its way afterwards
    def _soft(s,q,pull,wave,head,hr,sh):
        k2=_ss(.50,1.,pull);Lf=.0385-.0300*pull-.0070*k2;Lb=.0430-.0290*pull-.0040*k2;x,y,z=q[:,0],q[:,1],q[:,2];t=np.clip((z+Lb)/(Lf+Lb),0,1);sq=np.sqrt(np.clip(1-np.clip((t-.80)/.20,0,1)**2,0,1))*np.clip(t/.62,0,1)**.52;w=np.sin(2*np.pi*(z/.0125)-wave);amp=(1-pull)*_ss(.02,.2,t)*(1-_ss(.90,1.,t));fat=(1-.10*pull)*(1-.55*k2)
        a=(.0110*fat*sq*(1+.10*w*amp)+.0004);h=.0046*sq*(1+.48*w*amp)+.0004;d=(np.sqrt((x/a)**2+(y/h)**2)-1)*np.minimum(a,h);d=np.maximum(d,np.maximum(-Lb-z,z-Lf))          # the foot, with a wave running through its hem
        a=.0076*fat*sq**1.15+.0003;h=(.0118+.0012*np.sin(t*5.))*(1-.35*k2)*sq**1.2+.0003;e=(np.sqrt((x/a)**2+(np.maximum(y,0)/h)**2)-1)*np.minimum(a,h);e=np.maximum(e,-y);d=_smin(d,e,.0032)          # the back
        sR,sd=sh;l=(q-SH_PIV-sd)@sR+SH_PIV-s.rest;ap=sR@(s.apc-s.apt*.0022+s.rest-SH_PIV)+SH_PIV+sd;d=_smin(d,_ell(l,s.apc-s.apt*.0022,(.0112,.0082,.0058),math.atan2(-s.apt[1],s.apt[2])),.0018);d=_smin(d,_cap(q,ap,(0,.0110-.0020*k2,.0060-.0080*k2),.0078,.0076-.0022*k2),.0030)          # it fills the mouth of the shell
        d=_smin(d,_cap(q,(0,.0105+.0045*k2,head[2]-.016+.010*pull),head-A([0,.0010,.0010]),.0074,.0078*hr),.0045);d=_smin(d,_ell(q,head,(.0089*hr,.0083*hr,.0094*hr)),.0030);d=_smin(d,_ell(q,head+A([0,-.0034,.0068])*hr,(.0066*hr,.0044*hr,.0046*hr)),.0024)          # neck, head, snout
        if pull>.50:u=float(_ss(.50,.90,pull));e=_ell(l,s.apc-s.apt*.0030,A([.0106,.0084,.0098])*(1+5.*(1-u)**2),math.atan2(-s.apt[1],s.apt[2]));d=-_smin(-d,-e,.0030)
        return np.maximum(d,-y-.0002)
    def pose(s,at,yaw=0.,pull=0.,stalks=1.,eyes=1.,feelers=1.,look=None,much=1.,bend=0.,sway=(0.,0.),turn=0.,nod=0.,rise=0.,wave=0.,tilt=0.,pitch=0.,lag=0.,shell=0.,smile=.7,mouth=1.,hand=1,way=None,s0=0.,ground=None,shine=(-.35,.62,.70),size=1.,breath=.5):
        """at, yaw: the ground under its shell and which way it faces.
        pull 0..1: how far it is gone into its shell (1: only the shell lies there) · stalks: how far the eye stalks are out, 0..1, one number or (its −x stalk, its +x stalk) · eyes: 0 the lid round the eye is shut, 1 open (one or two numbers) · feelers 0..1
        look: a point in the world the eyes turn to (much 0..1, or one for each eye) · sway: (sideways, forward) lean of both stalks, or ((..),(..)) one for each, about −1..1 · turn: head to its +x side (radians) · nod: head down + · rise 0..1: head and neck lifted off the ground
        wave: where the ripple in its foot is (radians, grows as it crawls) · tilt, pitch, lag: shell tips sideways, forward, turns behind (radians) · shell: metres it is lifted
        when it is all in, the shell tips over and lies there with its spiral up. hand: 1 the spiral is on its +x side (good for yaw from 0 to −1.6), −1 on the other (yaw 0 to 1.6): choose the side that faces the camera
        smile: how far the corners go up · mouth 0..1: how much of the mouth is there
        way: a function metres -> (place, yaw) and s0, how far along it is: the whole body lies along that way (see crawl) · bend: without a way, how much it curves · ground(x,z) heights · size"""
        two=lambda v:A(np.broadcast_to(v,(2,)),float);st,ey=two(stalks)*1.,two(eyes)*1.;pull=float(np.clip(pull,0,1));sw=np.broadcast_to(A(sway,float),(2,2)) if np.ndim(sway[0])==0 else A(sway,float);k2=float(_ss(.50,1.,pull));hr=(1-.20*pull)*(1-.30*k2)
        hz=.0325-.0270*pull;head=A([0,.0162+.0085*rise*(1-pull)-.0010*pull+.0004*breath,hz-.003*rise]);head=head*(1-k2)+A([0,.0168,-.0085])*k2;BR=1-pull
        sv=s.sh[0].copy();sv[:,[0,3]]*=hand;kd=float(_ss(.62,1.,pull));R=rot(lag-(.20+.34*kd)*hand,pitch+.34*pull+.25*kd,tilt+(.13+.05*pull+.36*kd)*hand);x=(sv[:,:3]+s.rest-SH_PIV)@R.T+SH_PIV;low=x[:,1].min();dy=shell+(-.0012-low)*float(_ss(0,1,pull))+max(.0004-low,0)*(1-float(_ss(0,1,pull)));x[:,1]+=dy;xs=x;sT=(R,A([0,dy,0]))
        Lf=max(.0405-.031*pull,hz+.0150);h=s.h;lo=A([-.0132,-.0003,-.0450+.028*pull-.0015]);hi=A([.0132,.0290+.009*rise,Lf+.002]);n=np.maximum(((hi-lo)/h).astype(int),8);G=np.stack(np.meshgrid(*[np.arange(k)*h for k in n],indexing='ij'),-1).reshape(-1,3)+lo;from skimage.measure import marching_cubes
        so=lambda q:s._soft(q,pull,wave,head,hr,sT);v,f,_,_=marching_cubes(np.pad(so(G).reshape(n),1,constant_values=.002).astype(np.float32),0.,spacing=(h,)*3);v=v+lo-h;v[:,1]=np.maximum(v[:,1],-.0004);f=f.astype(np.int64);N=_grad(so,v+A([0,.0006,0])*(v[:,1:2]<.0004),.0005)
        # skin: small wet pebbles, darker along the back, the hem pale
        u=v*A([1,1,1/(.35+.65*BR)])*A([980,980,560]);p1=_noise3(u+7);p2=_noise3(u*1.9+31);e=.18;g=np.stack([(_noise3(u+d+7)-p1)+.45*(_noise3(u*1.9+d*1.9+31)-p2) for d in np.eye(3)*e],1)/e;N=_un(N-(g-N*(g*N).sum(1,keepdims=True))*.085);up=np.clip(v[:,1]/.014,0,1);ln=np.exp(-((np.abs(v[:,0])-.0040-.0006*np.sin(v[:,2]*400))/.0012)**2)*_ss(.007,.012,v[:,1]);c=A([.175,.088,.042])*(1-up)[:,None]+A([.108,.047,.024])*up[:,None];c=c*(1.+.42*(p1-.5)+.25*(p2-.5))[:,None]*(1-.45*ln)[:,None];hem=np.exp(-(v[:,1]/.0026)**2)*_ss(.006,.009,np.abs(v[:,0]));c=c+A([.20,.125,.058])*hem[:,None]
        he=_ss(.012,.002,np.linalg.norm(v-head,axis=1)-.002);ck=np.exp(-((np.linalg.norm((v-head-A([0,-.0012,.0030]))*A([1,1,1])-A([.0072,0,0])*np.sign(v[:,:1]),axis=1))/.0028)**2);c=c*(1+.18*he)[:,None];c=c*(1-.55*ck)[:,None]+A([.30,.070,.036])*(.55*ck)[:,None]
        o=np.zeros((len(v),12),np.float32);o[:,:3]=v;o[:,3:6]=N;o[:,6:9]=c;o[:,9]=.115;o[:,11]=15;soft=[(o,f)]
        # the mouth: a small smile
        be=np.linspace(-1,1,21);m=head+np.stack([be*.0052*hr,-.0022*hr+.0023*smile*be**2*hr-.0008,.0105*hr+0*be],1);d=_un(np.stack([be*.75,0*be-.12,1+0*be],1));t=np.linspace(-.006,.004,60);Q=(m[:,None]+d[:,None]*t[None,:,None]).reshape(-1,3);S=so(Q).reshape(21,60);z=t[np.argmax(S>0,1)];m=m+d*(z-.00005)[:,None]
        mw=mouth*float(1-_ss(.30,.75,pull))
        if mw>.02:soft.append(_tube(m,.00048*np.clip(np.minimum(be+1,1-be)*6,.25,1)*mw,A([.040,.012,.010]),.25,0,7))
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
            if pull>.965:continue
            kk=float(np.clip(st[k],0,1));kk=kk*(1-_ss(.80,1.,pull))
            B=head+A([sd*.0044,.0058,.0010])*hr;x=A([B,B+_un(A([sd*.36,1.-.55*pull,.30+.85*pull]))*.001,B+A([0,0,.001])]);x,_=soften(x,x*0+A([0,1.,0]),0);x,_=lay(x,x*0+A([0,1.,0]));B=x[0];d0=_un(x[1]-x[0]);fw=_un(x[2]-x[0]);sx=_un(np.cross(A([0,1.,0]),fw));qq=float(_ss(.38,.70,pull));un=None
            if qq>0:y_,_=lay(A([[sd*.0060,.0085,.0285],[sd*.0115,.0470,.0370]]),A([[0,1.,0],[0,1.,0]]));un=(qq,y_[0],y_[1])          # half in: the stalks come out under the edge of the shell, and up in front of it
            out+=s._stalk(B,d0,fw,sx,sd,kk,float(np.clip(ey[k],0,1)),sw[k],look,float(two(much)[k]),size*(1-.12*pull)*(1-.9*float(_ss(.80,.97,pull))),shine,un)
        # the shell
        v,f=sv,s.sh[1]
        z0=way(s0) if way is not None else (A(at,float),yaw);g=z0[0][1] if ground is None or way is not None else ground(at[0],at[2]);a,b=(way(s0-.02*size)[0],way(s0+.02*size)[0]) if way is not None else ((None,None) if ground is None else [A([0,ground(at[0]+math.sin(yaw)*q,at[2]+math.cos(yaw)*q),0]) for q in(-.02*size,.02*size)]);sl=0. if a is None else -math.atan2(b[1]-a[1],.04*size);Rw=rot(z0[1],sl);Rs=sT[0];v[:,:3]=xs@Rw.T*size+A([z0[0][0],g,z0[0][2]]);v[:,3:6]=v[:,3:6]@Rs.T@Rw.T;out.append((v,f));return join(out)
    def _skin(s,t):return A([.120,.054,.028])*(.82+.40*np.asarray(t))[:,None]
    def _stalk(s,B,d0,fw,sx,sd,k,eye,sw,look,much,size,shine,un=None):
        """one eye stalk: a soft sleeve with a dark eye at its end. going in, the sleeve first rolls up round the eye like a sock, then slides into the head"""
        roll=1-_ss(.72,1.,k);L=.0345*size*(.02+.98*k**.9);sink=.0036*size*(1-_ss(0,.22,k));up=A([0,1.,0]);d1=_un(d0+up*.5+sx*(.55*sw[0])+fw*(.60*sw[1]));B=B-d0*(sink+.0008*size);tip=B+(d0*.42+d1*.58)*L
        if look is None:much=0.
        if look is not None:q=_un(A(look,float)-tip);d1=_un(d1+q*.35*much*k);tip=B+(d0*.42+d1*.58)*L
        ax=_un(d1*.40+_un(fw+sx*sd*(.86-.70*much)+up*.06)*.95)
        if much>0:ax=_un(ax*(1-.85*much)+_un(A(look,float)-tip)*(.90*much))
        ax=_un(ax*(1-roll)+(d1*.8+fw*.55)*roll);n=26;t=np.linspace(0,1,n);b1=B+d0*L*.45;c=B*((1-t)**2)[:,None]+b1*(2*t*(1-t))[:,None]+tip*(t**2)[:,None]
        if un is not None:w=un[2]+sx*.013*size*sw[0]+fw*.008*size*sw[1];u=t*(.02+.98*k);c2=B*((1-u)**3)[:,None]+un[1]*(3*u*(1-u)**2+1.2*u*u*(1-u))[:,None]+(un[1]+(w-un[1])*.45+fw*.003*size)*(1.8*u*u*(1-u))[:,None]+w*(u**3)[:,None];c=c*(1-un[0])+c2*un[0];tip=c[-1]
        rb=.00430*size*(1-.26*(1-_ss(0,.45,k)));fat=1+.45*(1-k);r=(.00265-.00110*t**.8)*size*fat+.00012*size*(1-k)*np.sin(t*42)*np.sin(t*np.pi);r=np.minimum(r,rb*.97)
        out=[_tube(c,r,s._skin(t*.8),.17,15,14,False)]
        # the sleeve round the eye, open toward ax
        open_=eye*(1-roll);al=.30+open_*1.24;x=_un(np.cross(ax,A([.13,.97,.2])));y=np.cross(ax,x);M=np.stack([x,y,ax],1);m=17;th=np.linspace(np.pi,al,m);prof=np.stack([np.sin(th),np.cos(th)],1)*rb;w=np.linspace(0,np.pi*.9,7)[1:];rr=.00062*size;e=A([math.sin(al),math.cos(al)]);tg=A([-math.cos(al),math.sin(al)]);ed=e*(rb-rr);prof=np.concatenate([prof,ed+rr*(np.cos(w)[:,None]*e+np.sin(w)[:,None]*tg)]);prof[:,0]=np.maximum(prof[:,0],0.);an=np.linspace(0,2*np.pi,26,endpoint=False);P=tip+((prof[:,None,0]*np.cos(an))[...,None]*x+(prof[:,None,0]*np.sin(an))[...,None]*y+(prof[:,None,1]*np.ones(26))[...,None]*ax);tt=np.linspace(.8,1.15,len(prof));co=np.repeat(s._skin(tt)*(1+1.1*_ss(.98,1.12,tt))[:,None],26,0);v,f=_grid(P,None,co,.17,15,True);v[:,3:6]*=np.sign((v[:,3:6]*(P.reshape(-1,3)-tip))[:26*m].sum());out.append((v,f))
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
            elif n in o and n in('stalks','eyes','feelers','mouth'):o[n]=tuple(np.broadcast_to(o[n],(2,))*np.broadcast_to(v,(2,))) if np.ndim(v) or np.ndim(o[n]) else o[n]*v
            elif n in o and n=='sway' and np.ndim(v)+np.ndim(o[n])>0:o[n]=np.broadcast_to(A(o[n],float),(2,2))+np.broadcast_to(A(v,float),(2,2))
            elif n in o and n in _ADD and v is not None and o[n] is not None:o[n]=(tuple(np.broadcast_to(o[n],(2,))+np.broadcast_to(v,(2,))) if np.ndim(v) or np.ndim(o[n]) else o[n]+v)
            else:o[n]=v
    for n in _LIM:
        if n in o:o[n]=float(np.clip(o[n],0,1))
    return o
def _blinks(T,seed,every=2.6,dur=.13):
    """a blink now and then: 0 open, 1 shut"""
    k=int((T+seed*7.3)//every);b=0.
    for j in(k-1,k,k+1):r=_rng(int(seed*101)+j*13+5).random(2);t=(j+.2+.6*r[0])*every-seed*7.3;b=max(b,math.exp(-((T-t)/(dur*.5))**4),math.exp(-((T-t-.24)/(dur*.5))**4)*(r[1]>.75))
    return b
def fidget(T,seed=0.,much=1.,look=1.,every=1.15,home=.42):
    """a bird that is only standing there: little darts of the head, a blink, a flick of the tail, breath. put it under everything else.
    home: where its head likes to rest, turned away from straight ahead (radians, + or -): so one eye always looks at us. now and then it looks over the other shoulder. home=0: round the middle.
    give home the same sign as the bird's yaw toward the lens (yaw −.4: home=−.42): straight from the front it has no face"""
    k=int((T+seed*3.1)//every);K=[]
    for j in range(k-1,k+2):r=_rng(int(seed*977)+j*31+9).random(6);sg=-1. if r[5]>.76 else 1.;K.append(((j+.10+.75*r[0])*every-seed*3.1,A([home*sg*min(much*1.7,1.)+(r[1]-.5)*.70*much,(r[2]-.45)*.34*much,(r[3]-.5)*.42*(r[4]>.35)*much])*look))
    v=quick(T,(-9e9,K[0][1]),*K[1:]) if T>=K[1][0]-.2 else quick(T,(-9e9,K[0][1]),K[1]);r=_rng(int(seed*977)+k*17+3).random(3);tf=(k+.3+.4*r[0])*every-seed*3.1;fl=math.exp(-((T-tf)/.055)**2)*.38*(r[1]>.55)-math.exp(-((T-tf-.12)/.06)**2)*.12*(r[1]>.55)
    return dict(turn=float(v[0]),nod=float(v[1]),tilt=float(v[2]),blink=_blinks(T,seed),flick=fl*much,breath=.5+.5*math.sin(2*math.pi*1.05*T+seed),dy=.0006*math.sin(2*math.pi*.52*T+seed*2)*much)
def _alive(T,seed=0.,fast=1.,much=1.):
    """what never stops, not even in hiding: quick breath, feathers that rise and sink with it, a tiny dart of the head about every second"""
    p=2*math.pi*(1.05+.9*fast)*T+seed;K=[(-9e9,np.zeros(3))];j0=int(T//.85)
    for j in range(j0-1,j0+2):r=_rng(int(seed*611)+j*37+77).random(4);K.append(((j+.15+.6*r[0])*.85,A([(r[1]-.5)*.22,(r[2]-.5)*.09,(r[3]-.5)*.13])*much))
    v=quick(T,(-9e9,K[1][1]),*K[2:],d=.09) if T>=K[2][0]-.12 else quick(T,(-9e9,K[1][1]),K[2],d=.09);b=math.sin(p);return dict(breath=.5+.5*b,puff=.022*b*fast*much,dy=.0004*b*much,turn=float(v[0]),nod=float(v[1]),tilt=float(v[2]))
def bob(T,t,n=1,every=.36,deep=.55):
    """the dipper's curtsy: knees bend, quick down and up, feet stay. n times from t on, lowest exactly at t, t+every ..."""
    k=0.
    for j in range(n):u=T-t-j*every;k+=float(_ss(-.10,0,u)*(1-_ss(.03,.20,u)))
    return dict(crouch=deep*k,lean=.10*k,flick=.30*k,nod=-.10*k)
def bow(T,t,hold=.45,deep=.9,down=.26,up=.34,seed=0.):
    """a real bow: a small breath in, down until t, stays for hold (feathers and tail settle, it breathes), comes up and shakes itself a little. eyes close at the bottom"""
    k=float(_ss(t-down,t,T)*(1-_ss(t+hold,t+hold+up,T)));u=T-t;s=float(_ss(-.03,.05,u));wob=s*math.exp(-max(u,0)/.16)*math.sin(2*math.pi*3.1*max(u,0));e=T-t-hold-up;end=float(_ss(-.04,.06,e))*math.exp(-max(e,0)/.12)*math.sin(2*math.pi*3.4*max(e,0));pre=float(_ss(t-down-.18,t-down-.02,T)*(1-_ss(t-down-.02,t-down+.12,T)));al=_alive(T,seed,.25,.55*k)
    return mixed(al,dict(bow=max(deep*k*(1+.075*wob),0.),stretch=.32*pre+.10*max(end,0),lean=-.05*pre+.05*end,flick=.28*k+.20*wob*k,fan=.25*k+.10*wob*k,puff=.16*s*math.exp(-max(u,0)/.30)*k,nod=.10*wob*k,blink=float(_ss(t-.07,t+.05,T)*(1-_ss(t+hold-.02,t+hold+.12,T)))))
def hop(T,t0,a,b,dur=.27,high=None,yaw=None,ready=.16):
    """one hop from place a to place b (x,y,z on the ground): both feet leave at t0 and land at t0+dur. yaw: which way it faces, or (before, after); None: where it is going. gives at, yaw and the knobs. high in metres"""
    a,b=A(a,float),A(b,float);L=math.hypot(*(b-a)[[0,2]]);high=.018+.30*L if high is None else high;t1=t0+dur;u=float(np.clip((T-t0)/dur,0,1))
    if yaw is None:yaw=math.atan2(*(b-a)[[0,2]]) if L>1e-6 else 0.
    if np.ndim(yaw):y0,y1=yaw;y1=y0+(y1-y0+math.pi)%(2*math.pi)-math.pi;yaw=y0+(y1-y0)*float(_ss(.0,.9,u))
    pre=float(_ss(t0-ready,t0-.035,T)*(1-_ss(t0-.035,t0+.045,T)));go=float(_ss(t0-.03,t0+.03,T)*(1-_ss(t0+.05,t0+.16,T)));s=T-t1;hit=float(_ss(-.015,.050,s))*math.exp(-max(s-.050,0)/.085);back=float(_ss(.08,.16,s)*(1-_ss(.16,.32,s)));fl=math.sin(math.pi*u) if 0<u<1 else 0.
    return dict(at=a+(b-a)*u,yaw=yaw,air=4*high*u*(1-u),tuck=fl,crouch=.55*pre+.55*hit,squash=(1-.07*pre)*(1+.09*go)*(1-.13*hit)*(1+.035*back),lean=.20*pre+.10*go-.10*fl+.16*hit-.05*back,nod=-.16*pre+.10*fl-.12*hit,flick=-.10*pre-.16*fl+.42*float(_ss(.02,.09,s)*(1-_ss(.10,.30,s))),fan=.45*fl,wings=.30*fl+.10*go)
def hops(T,t0,places,every=.42,yaw0=None,**k):
    """hop after hop through the places. it turns in the air, never on the ground. yaw0: where it faces before the first hop (None: already the way it will go)"""
    n=len(places)-1;i=int(np.clip((T-t0+.16)//every,0,n-1));Y=[math.atan2(*(A(b,float)-A(a,float))[[0,2]]) for a,b in zip(places,places[1:])];Y=[Y[0] if yaw0 is None else yaw0]+Y;return hop(T,t0+i*every,places[i],places[i+1],yaw=(Y[i],Y[i+1]),**k)
def _down(k,style):
    return dict(ball=dict(crouch=k,puff=.92*k,nod=.10*k,flick=.12*k),flat=dict(flat=k,thin=.7*k,crouch=k,nod=-.05*k,flick=-.12*k))[style]
def duck(T,t,style='ball',fright=1.,d=.12,seed=0.):
    """gets a fright and is down at t: first up on its toes with round eyes, then a ball of feathers (style 'ball') or pressed to the ground, flat and thin ('flat'). stays down, breathing fast"""
    u=T-t;k=float(_ss(-d*.72,d*.28,u));pre=fright*float(_ss(-d-.20,-d-.05,u)*(1-_ss(-d*.8,-d*.2,u)));over=float(_ss(0,.05,u))*math.exp(-max(u-.05,0)/.07);sh=float(_ss(.10,.2,u)*(1-_ss(.6,1.3,u)))*fright;q=_down(k,style)
    return mixed(q,_alive(T,seed,1.,k),dict(stretch=.55*pre,thin=.5*pre,wide=1.*pre+.6*float(_ss(.36,.52,u)),wings=.34*pre+.10*over,squash=1+.05*pre-.10*over,beak=.45*pre,blink=float(_ss(-.05,.03,u)*(1-_ss(.34,.44,u))),sway=.0007*sh*math.sin(2*math.pi*13*T)))
def peep(T,t_up,t_down,how=.85,style='ball',look=.55,fright=1.,seed=0.,home=0.):
    """is down, comes up to look over something, sees it, and is down again at t_down (stays down). how 0..1: how long the neck gets. if there is time it comes in two goes: first only the eyes. look: how far it looks left and right.
    it never stands still: after the first two looks it goes on looking about, every time a little different (seed). home: the side its head rests on, as in fidget()"""
    look=look*(-1 if home<0 else 1);n=t_down-t_up;two=n>1.35;a=float(_ss(0,.30,T-t_up));K=[(-9e9,0.),(t_up+.26,.50 if two else 1.)]+([(t_up+.26+min(.42*n,.75),1.)] if two else []);e=quick(T,*K,d=.24 if two else .26,over=.08);k=float(_ss(-.10,.03,T-t_down));over=float(_ss(0,.05,T-t_down))*math.exp(-max(T-t_down-.05,0)/.07);t2=K[-1][0]
    L=[(-9e9,A([0,0,0,0.])),(t_up+.42,A([look,0,.16,0]))];t=min(t2+.28,t_down-.25);L.append((t,A([-look*.8,0,-.16,0])));j=0;sg=1.
    while t<min(T+.5,t_down-.55):
        r=_rng(int(seed*431)+j*53+19).random(6);t+=.42+.62*r[0]
        if t>t_down-.22:break
        L.append((t,A([sg*look*(.55+.5*r[1]),(r[2]-.55)*.22,(r[3]-.5)*.5,(r[4]-.6)*.22])));sg=-sg if r[5]>.3 else sg;j+=1
    v=quick(T,*L,d=.11)*(1-k);u=e*(1-k);q=_down(1-u,style);w=.75*min(u*2,1.);bl=_blinks(T,seed+11,2.1)*float(_ss(t2+.8,t2+1.,T))*(1-k)
    return mixed(q,_alive(T,seed,1-.6*u),dict(stretch=max(how*max(u-.35,0)/.65*(1+v[3]),0.),crouch=0.,wide=max(w,.6*(1-u)),turn=home+float(v[0]),tilt=float(v[2])*min(u*2,1.),nod=.10*u+float(v[1]),squash=1-.10*over,thin=.35*u,blink=max(_pulse(T,t2+.18,.06),bl,float(_ss(-.05,.03,T-t_down)*(1-_ss(.25,.35,T-t_down)))),wings=.12*over))
def hide(T,t,t_up,t_down,style='flat',how=.9,look=.55,seed=2.,home=.42,**k):
    """the whole joke in one: stands there, ducks on the hit t, looks out again from t_up, is gone at t_down. nothing jumps in between. home: the side its head rests on (same sign as its yaw toward the lens)"""
    if T>=t_up:o=peep(T,t_up,t_down,how,style,look,seed=seed,home=home)
    else:a=float(_ss(t_up-.35,t_up,T));f=fidget(T,seed,.4,home=home);f={n:v if n=='breath' else v*(1-a)+(home*a if n=='turn' else 0.) for n,v in f.items()};o=mixed(f,duck(T,t,style,seed=seed))
    return {**o,**k}
def sfidget(T,seed=0.,much=1.,every=2.3,lean=(.58,.42)):
    """a snail that is only standing there: its stalks feel about, each for itself, one dips now and then, it breathes. lean: how far the stalks stand outward and forward; there their shadow falls beside the shell and not on it like a hole"""
    f=lambda a,b,c:.55*math.sin(a*T+c+seed*2)+.45*math.sin(b*T+c*1.7+seed);st=[.94,.94]
    for k in(0,1):
        j=int((T+seed*5+k*every*.5)//every);r=_rng(int(seed*71)+j*17+k*5).random(3);t=(j+.25+.45*r[0])*every-seed*5-k*every*.5;d=.42*float(_ss(-.10,.02,T-t)*(1-_ss(.12,.55,T-t)))*(r[1]>.45);st[k]-=d*much
    b=_blinks(T,seed+3,3.4,.16);return dict(stalks=tuple(st),eyes=1-b,sway=((-lean[0]+.30*much*f(.93,1.7,0.),lean[1]+.25*much*f(1.1,2.1,1.)),(lean[0]+.30*much*f(.81,1.5,2.),lean[1]+.25*much*f(.97,1.9,3.))),rise=.10*much*(1+f(.6,1.1,4.)),turn=.14*much*f(.5,.83,5.),breath=.5+.5*math.sin(2*math.pi*.6*T+seed))
def _salive(T,seed=0.,much=1.):
    """what never stops, even when only the shell is there: a slow breath that rocks it by a hair, and now and then a small nudge from inside"""
    j=int((T+seed*3)//1.9);r=_rng(int(seed*53)+j*29+3).random(3);u=T-(j+.2+.6*r[0])*1.9+seed*3;n=float(_ss(-.04,.05,u))*math.exp(-max(u,0)/.22)*math.sin(2*math.pi*2.6*max(u+.04,0))*(.5+r[1])*(1 if r[2]>.5 else -1);return dict(breath=.5+.5*math.sin(2*math.pi*.6*T+seed),tilt=much*(.012*math.sin(2*math.pi*.55*T+seed)+.045*n),pitch=much*(.008*math.sin(2*math.pi*.6*T+seed)+.018*n))
def sduck(T,t,fright=1.,late=0.,which=1,seed=0.):
    """the snail is gone into its shell at t: eyes, head and foot go in together, the shell drops on the beat, tips over and rocks. late: that many seconds one eye (which: 0 or 1; the one nearer to the lens is 0 when its yaw is +, 1 when it is −) stays outside and looks, then it zips in and the shell drops. put it AFTER sfidget or crawl in mixed()"""
    u=T-t;pre=fright*float(_ss(-.36,-.22,u)*(1-_ss(-.14,-.05,u)));q=lambda a,b:float(_ss(a,b,u));st=[(1+.06*pre)*(1-q(-.13,-.005))]*2;p=q(-.125,.04);l=1.
    if late>0:l=q(late-.03,late+.10);st[which]=(1+.06*pre)*(1-.10*q(-.06,.08)*(1-q(.10,.25)))*(1-q(late-.16,late-.01));p=p*(.74+.26*l)
    v=max(u-.01,0);rk=float(_ss(-.03,.05,u))*math.exp(-v/.20);v2=max(u-late-.04,0) if late>0 else 0.;rk2=float(_ss(0,.06,u-late))*math.exp(-v2/.16)*.5 if late>0 else 0.
    lk=.8*q(.16,.28)*(1-2*q(.5*late+.05,.5*late+.18)) if late>.3 else 0.
    return mixed(_salive(T,seed,q(.1,.5)),dict(pull=p,stalks=tuple(st),feelers=1-q(-.13,-.01),eyes=(1-q(-.08,-.02) if late<=0 or which!=0 else 1.,1-q(-.08,-.02) if late<=0 or which!=1 else 1.),mouth=1-q(-.13,-.04),rise=.5*pre,shell=.0035*pre+.0030*max(rk*math.sin(2*math.pi*3.4*v),0),tilt=.17*rk*math.sin(2*math.pi*3.4*v)+.12*rk2*math.sin(2*math.pi*4*v2),pitch=.10*rk*math.cos(2*math.pi*3.1*v)-.05*pre,sway=((-.45*pre+lk,-.2*pre),(.45*pre+lk,-.2*pre))))
def speep(T,t_up,t_down,how=.75,first=0,look=.9,seed=0.,lean=(.45,.40)):
    """the snail is in its shell, and from t_up on looks out: one eye comes first and feels round, then the other, then the head. gone again at t_down. how 0..1: how much of it comes out. it goes on feeling about as long as it is out"""
    n=t_down-t_up;s=min(n/1.9,1.);u=(T-t_up)/s;d=T-t_down;q=lambda a,b:float(_ss(a,b,u));g=float(_ss(-.13,-.005,d));gp=float(_ss(-.125,.04,d));a=.94*q(.12,.55);b=.94*q(.72,1.05);st=[0,0];st[first]=a*(1-g);st[1-first]=b*(1-g);p=1-.30*q(0,.30)-(how-.30)*q(.62,1.10) if how>.3 else 1-how*q(0,.30);p=p+(1-p)*gp;v=max(d-.01,0);rk=float(_ss(-.03,.05,d))*math.exp(-v/.20);sd=-1 if first==0 else 1;x=look*(sd*q(.40,.62)-1.7*sd*q(.80,1.0)+.7*sd*q(1.45,1.7));w0=math.sin(2*math.pi*2.4*max(u,0))*.05*q(0,.1)*(1-q(.2,.5))
    on=q(.5,1.2)*(1-g);f=lambda a,b,c:.55*math.sin(a*T+c+seed*2)+.45*math.sin(b*T+c*1.7+seed);L=0.;j=int((T-t_up)//1.05)
    for i in range(max(2,j-1),j+2):r=_rng(int(seed*311)+i*41+7).random(3);r0=_rng(int(seed*311)+(i-1)*41+7).random(3);a0=0. if i<=2 else (r0[1]-.5)*1.5*look;L=a0+((r[1]-.5)*1.5*look-a0)*float(_ss(0,.22,T-t_up-(i+.35*r[0])*1.05)) if T-t_up>=(i+.35*r[0])*1.05 or i==max(2,j-1) else L
    x=x*(1-.75*float(_ss(2.1,2.5,u)))+L
    for k in(0,1):
        i=int((T+seed*5+k*1.1)//2.2);r=_rng(int(seed*171)+i*17+k*5).random(3);t=(i+.25+.45*r[0])*2.2-seed*5-k*1.1;st[k]*=1-.40*float(_ss(-.10,.02,T-t)*(1-_ss(.12,.55,T-t)))*(r[1]>.40)*float(_ss(1.9,2.2,u))
    e=1-_blinks(T,seed+3,2.9,.16)*float(_ss(1.7,2.,u));ln=(lean[0]*.35+lean[0]*.65*q(.72,1.05),lean[1])
    return mixed(_salive(T,seed,1-.7*on),dict(pull=p,stalks=tuple(st),eyes=e*(1-float(_ss(-.10,-.03,d))),feelers=q(.8,1.2)*(1-g),mouth=q(.7,1.)*(1-float(_ss(-.13,-.04,d))),sway=((x*.55-ln[0]+.22*on*f(.93,1.7,0.),ln[1]+.22*on*f(1.1,2.1,1.)),(x*.55+ln[0]+.22*on*f(.81,1.5,2.),ln[1]+.22*on*f(.97,1.9,3.))),rise=(.35*q(.7,1.2)+.08*on*f(.6,1.1,4.))*(1-gp),turn=.25*x*(1-gp)*q(.8,1.1),tilt=.17*rk*math.sin(2*math.pi*3.4*v)+w0,pitch=.10*rk*math.cos(2*math.pi*3.1*v)-.03*w0))
def shide(T,t,t_up,t_down,late=0.,seed=2.,how=.85,which=1,**k):
    """the snail's side of the joke in one: stands there, is in its shell on the hit t (late: one eye stays outside that long), looks out again from t_up, is gone at t_down. nothing jumps in between"""
    o=mixed(sfidget(T,seed),sduck(T,t,late=late,which=which,seed=seed)) if T<(t+max(late,0)+t_up)/2+.1 and T<t_up-.02 else speep(T,t_up,t_down,how,seed=seed);return {**o,**k}
def _run(T,a,b,e=.45):
    """how long it has been going at full speed, when it starts gently at a and stops gently at b"""
    f=lambda x:0. if x<=0 else (e*((x/e)**3-.5*(x/e)**4) if x<e else x-.5*e)
    return f(T-a)-(f(T-b) if b is not None else 0.)
def crawl(T,path,t0=0.,t1=None,speed=.020,s0=.05,beat=.95,see=None,seed=0.):
    """glides along a path: a Path from kit8 (or any function metres -> (place, yaw)). starts at t0 from s0 metres, stops at t1. speed in metres a second. the ripple in its foot, the lagging shell and the nodding stalks go with it.
    see: a point in the world (the lens, his face): first one eye, then the other turns to it now and then, without stopping"""
    ex={}
    if see is not None:
        m=[0.,0.]
        for k in(0,1):
            i=int((T+seed*3-k*1.25)//2.5);r=_rng(int(seed*91)+i*19+k*7).random(2);u=T+seed*3-k*1.25-(i+.10+.12*r[0])*2.5;m[k]=float(_ss(0,.22,u)*(1-_ss(1.05,1.35,u)))
        ex=dict(look=see,much=tuple(m))
    way=path.at if hasattr(path,'at') else path;v=(_run(T+.05,t0,t1)-_run(T-.05,t0,t1))/.1;r=_run(T,t0,t1);surge=math.sin(2*math.pi*beat*T);d=s0+speed*(r+.10/beat*surge*v*.55);acc=((_run(T+.15,t0,t1)-_run(T+.05,t0,t1))-(_run(T-.05,t0,t1)-_run(T-.15,t0,t1)))/.02
    y=lambda q:way(q)[1];w=lambda x:(x+math.pi)%(2*math.pi)-math.pi;y0=y(d);bk=w(y(d-.022)-y0);fw=w(y(d+.03)-y0);return dict(at=way(d)[0],yaw=y0,way=way,s0=d,wave=r*2*math.pi*1.35,lag=1.15*bk,tilt=.22*bk+.030*v*math.sin(2*math.pi*beat*.5*T+.6),pitch=-.045*float(np.clip(acc,-1.5,1.5))-.030*v*math.sin(2*math.pi*beat*T-.9),turn=.75*fw,sway=((-.42+.8*fw-.08*v*surge,.16*v*math.sin(2*math.pi*beat*T+.7)),(.42+.8*fw+.08*v*surge,.16*v*math.sin(2*math.pi*beat*T+1.1))),rise=.12+.08*v*math.sin(2*math.pi*beat*T+.3),nod=.05*v*surge,**ex)
def _pulse(T,t,w):return math.exp(-((T-t)/w)**4)
def trail(T,path,t0=0.,t1=None,speed=.020,s0=.05,long=.30,wide=.013,size=1.,start=None,seed=0,**_):
    """the wet track behind a crawling snail, for show(things=[...]): give it the same path, t0, t1, speed, s0 as crawl(). long: how far back it is still wet (metres); start: metres along the path where the track begins (None: under its tail when it starts)"""
    way=path.at if hasattr(path,'at') else path;e=s0+speed*_run(T,t0,t1)-.026*size;a=max(e-long,(s0-.030*size) if start is None else start);n=max(int((e-a)/.0011),3);d=np.linspace(a,max(e,a+.004),n);W=[way(x) for x in d];C=A([w[0] for w in W],float);Y=A([w[1] for w in W]);S_=np.stack([np.cos(Y),0*Y,-np.sin(Y)],1);k=np.clip((d-a)/max(long*.6,1e-6),0,1) if a>(s0-.030*size)+1e-6 else np.ones(n);w=wide*.5*size*(.55+.45*k)*(1+.16*np.sin(d*510+seed)+.10*np.sin(d*1130+2*seed))*np.clip(np.minimum((d-a)/.006,1),.15,1);q=np.linspace(-1,1,11);P=C[:,None]+S_[:,None]*(q[None]*w[:,None])[...,None]+A([0,1.,0])*(.0010+.0005*(1-q**2))[None,:,None]
    N=_un(A([0,1.,0])+S_[:,None]*(q*.40)[None,:,None]+.16*np.stack([np.sin(d[:,None]*900+q*3),0*(d[:,None]+q),np.sin(d[:,None]*700+q*5+1)],-1));v,f=_grid(P,N,A([.150,.140,.122]),.09,0)
    # it is not a ribbon: the film has torn holes and a frayed edge
    m=P.reshape(-1,3)[f].mean(1);h=_noise3(np.stack([m[:,0]*420,0*m[:,0],m[:,2]*420],1)+seed)*.6+_noise3(np.stack([m[:,0]*1100,0*m[:,0]+5,m[:,2]*1100],1)+seed)*.4;qf=np.abs(np.tile(q,n))[f].mean(1);age=np.repeat(k,11)[f].mean(1);return v,f[h>.34+.24*qf**2+.16*(1-age)]
def glim(at,eye,k=1.,col=(1.,.96,.86)):
    """a small light of its own for one of them, for show(more=[glim(place,eye)]): from the side of the lens and above, so that brown does not drown in a dark wood. k about .6 in moonlight for the snail close by, 1.2 in a wide picture"""
    at,eye=A(at,float),A(eye,float);d=eye-at;d[1]=0;d=_un(d);s_=np.cross(A([0,1.,0]),d);return at+d*.17-s_*.13+A([0,.20,0]),.035,A(col,float)*.028*k,0.
