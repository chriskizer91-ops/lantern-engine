"""feelers (moth axes) and legs (any axes): tubes, combs and their scale-hairs. used by scene.py"""
import numpy as np,math
from body import unit,ss,Waves,PLUM,DARK
def bez(P,n):
    P=np.asarray(P,float);k=len(P)-1;t=np.linspace(0,1,n)[:,None];o=0
    for i,q in enumerate(P):o=o+math.comb(k,i)*(1-t)**(k-i)*t**i*q
    return o
def frame(C,up):
    T=unit(np.gradient(C,axis=0));N=np.zeros_like(C);u=np.array(up,float);N[0]=unit(u-T[0]*(u@T[0]))
    for i in range(1,len(C)):N[i]=unit(N[i-1]-T[i]*(N[i-1]@T[i]))
    return T,N,np.cross(T,N)
def tube(C,ra,rb,sides,up=(0,0,1)):
    """tube along C, half widths ra (along N) and rb"""
    T,N,B=frame(C,up);a=np.linspace(0,2*np.pi,sides,endpoint=False);n=len(C);ra=np.broadcast_to(ra,(n,));rb=np.broadcast_to(rb,(n,));v=C[:,None]+(ra[:,None]*np.cos(a))[...,None]*N[:,None]+(rb[:,None]*np.sin(a))[...,None]*B[:,None];i=np.arange(n*sides).reshape(n,sides);j=np.roll(i,-1,1);f=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
    v=np.concatenate([v.reshape(-1,3),C[:1],C[-1:]]);k=n*sides;f=np.concatenate([f,np.stack([j[0],i[0],np.full(sides,k),np.full(sides,k)],1),np.stack([i[-1],j[-1],np.full(sides,k+1),np.full(sides,k+1)],1)]);return v,f,(T,N,B)
def feeler(side,rng,long=10.8,hairs=True,comb=.70):
    """one feathered feeler of a male: a jointed shaft, two pairs of combs at every joint"""
    b=np.array([.62,side*.52,2.25]);d=unit([-.38,side*.76,.53]) if side>0 else unit([-.16,-.66,.73]);nrm=unit(np.array([1.,side*.25,.1])-d*(np.array([1.,side*.25,.1])@d));out=unit(np.cross(nrm,d));C=bez([b,b+(d+nrm*.30)*long*.30,b+(d+nrm*.10)*long*.68+out*.30,b+(d-nrm*.10)*long+out*.9],240);L=np.linspace(0,1,240);n=34
    w=np.interp(L,[0,.03,.07,.12,.5,1],[.20,.235,.185,.19,.145,.05]);j=(L*n)%1;w=w*(1+.07*np.exp(-((j-.92)/.10)**2)-.03*np.exp(-((j-.02)/.05)**2));V=[];F=[];DP=[];DR=[];o=0;v,f,(T,N,B)=tube(C,w,w*.82,20,out);SEG=[np.repeat(np.exp(-((j-.97)/.07)**2)+np.exp(-((j-.0)/.05)**2),20).tolist()+[0,0]];V.append(v);F.append(f);o+=len(v)
    # N points outward (the flat of the feather), B across it
    HX=[];HR=[];K=16;lens=np.interp(np.arange(n)/n,[0,.04,.10,.22,.45,.75,.92,1],[.0,.55,1.35,2.5,3.1,2.2,1.0,.4])*comb
    for i in range(1,n):
        for sg in(1,-1):
            for row in(0,1):
                q=(i+(.18 if row else .62)+rng.normal(0,.03))/n
                if q>=.995:continue
                k=int(q*239);le=lens[i]*rng.uniform(.95,1.05)*(1.08 if row else .92)
                if le<.1:continue
                fan=math.radians(24 if row else -10)+rng.normal(0,.03);s=np.linspace(0,1,K);side_=N[k]*sg;up=B[k]*(1 if True else 1);r0=side_*math.cos(fan)+up*math.sin(fan);lean=np.radians(38+rng.normal(0,2)+18*s**1.5);dr=np.cos(lean)[:,None]*r0+np.sin(lean)[:,None]*T[k];dr=dr+rng.normal(0,.025,3)*s[:,None];c=C[k]+r0*w[k]*.6+np.concatenate([np.zeros((1,3)),np.cumsum((dr[1:]+dr[:-1])/2/(K-1),0)])*le
                rr=np.interp(s,[0,.06,.2,.9,1],[.050,.040,.032,.024,.010])*(.75+.25*le/3);v,f,(t2,n2,b2)=tube(c,rr,rr,7,T[k]);V.append(v);F.append(f+o);o+=len(v);SEG.append((np.concatenate([np.repeat(np.exp(-s/.05)*.5-.6*s,7),[0,0]])).tolist())
                for _ in range(rng.poisson(.42*le)):
                    u=int(rng.uniform(.15,1.)*(K-1));z_=float(np.exp(rng.normal(math.log(.045),.5)).clip(.014,.13));DP.append(c[u]);DR.append(z_)
                if hairs and q<.75:                                                                                   # the fine smelling-hairs that make the comb look like a feather
                    m=int(le/.028);u=rng.random(m*2)*.97+.02;x=np.stack([np.interp(u,s,c[:,z]) for z in range(3)],1);tt=np.stack([np.interp(u,s,t2[:,z]) for z in range(3)],1);sd=np.where(rng.random(m*2)<.5,1,-1)[:,None];g=unit(np.cross(tt,r0)*sd*1.+tt*.7+rng.normal(0,.22,x.shape));l=rng.uniform(.06,.13,(m*2,1));HX.append(np.stack([x,x+g*l*.5,x+(g+tt*.25)*l],1));HR.append(np.repeat(np.array([[.0032,.0028,.001]]),m*2,0))
    return dict(v=np.concatenate(V),f=np.concatenate(F),seg=np.concatenate(SEG),dew=(np.array(DP),np.array(DR))),(np.concatenate(HX) if HX else None,np.concatenate(HR) if HR else None),(C,T,N,B,w)
def scales(rng,C,r,n,L,wide,lift,tone,K=6,fan=.12,ends=(0,1)):
    """scale-hairs lying along a limb C, away from its root. r half width at every point of C. tone(u,a,rng)→ colour"""
    T,N,B=frame(C,(0,0,1));m=len(C);s0=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]);s0/=s0[-1];pr=np.interp(np.linspace(0,1,400),s0,r);cdf=np.cumsum(pr);cdf/=cdf[-1];u=np.interp(rng.random(n),cdf,np.linspace(0,1,400));u=ends[0]+u*(ends[1]-ends[0]);a=rng.uniform(0,2*np.pi,n)
    I=lambda X:np.stack([np.interp(u,s0,X[:,z]) for z in range(3)],1);c,t,nn,b=I(C),unit(I(T)),unit(I(N)),unit(I(B));out=nn*np.cos(a)[:,None]+b*np.sin(a)[:,None];p=c+out*np.interp(u,s0,r)[:,None];tan=np.cross(t,out);l=L*rng.lognormal(0,.25,n);li=np.radians(np.clip(lift+rng.normal(0,8,n),2,75));s=np.linspace(0,1,K);sw=rng.normal(0,fan,n)
    an=li[:,None]*(1-.8*s[None]);d=np.cos(an)[...,None]*(t[:,None]+tan[:,None]*sw[:,None,None])+np.sin(an)[...,None]*out[:,None];X=np.concatenate([np.zeros((n,1,3)),np.cumsum((d[:,1:]+d[:,:-1])/2/(K-1),1)],1)*l[:,None,None]+p[:,None];R=wide*1e-3/2*rng.lognormal(0,.25,n)[:,None]*np.interp(s,[0,.2,.6,.88,1],[.5,.9,1.,.75,.15])[None];c=tone(u,a,rng);c=c[:,None]*(.60+.40*np.minimum(1,s*2.)+1.1*s**2.5)[None,:,None];return X,R,np.clip(np.broadcast_to(c,X.shape),0,.92)
