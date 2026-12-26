"""his things in "8-bit Evasion": a moss cushion, a red toadstool cap on a stub (a stool), one big soft feather. and a bed made of them.  each gives v,f for w.thing; join([...]) puts several together."""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../engine']
import numpy as np
from terror import _cones,_ball,rot
A=np.array
def join(L):
    V,F,b=[],[],0
    for v,f in L:
        if v is None or not len(v):continue
        V.append(np.asarray(v,np.float32));F.append(np.asarray(f).astype(np.int64)+b);b+=len(v)
    return (np.concatenate(V),np.concatenate(F).astype(np.uint32)) if V else (np.zeros((0,12),np.float32),np.zeros((0,3),np.uint32))
def moved(vf,at=(0,0,0),R=None,size=1.):
    v,f=vf;o=v.copy();R=np.eye(3) if R is None else np.asarray(R,float)
    o[:,:3]=(v[:,:3]*size)@R.T+A(at,float);n=v[:,3:6]@R.T;o[:,3:6]=n;return o,f
def _lathe(prof,n=56,wob=None):
    """a turned shape from (radius, height) pairs"""
    prof=A(prof,float);m=len(prof);an=np.linspace(0,2*np.pi,n+1);P=np.stack([prof[:,None,0]*np.cos(an)[None],np.repeat(prof[:,1:2],n+1,1),prof[:,None,0]*np.sin(an)[None]],-1)
    if wob is not None:P=wob(P)
    P=P.reshape(-1,3);i=(np.arange(m-1)[:,None]*(n+1)+np.arange(n)[None]).ravel();f=np.concatenate([np.stack([i,i+n+1,i+1],1),np.stack([i+1,i+n+1,i+n+2],1)]);N=np.zeros_like(P);fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);[np.add.at(N,f[:,k],fn) for k in range(3)]
    a=(np.arange(m)*(n+1));N[a]+=N[a+n];N[a+n]=N[a];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;return P,N,f
class Things:
    def __init__(s,seed=8):
        r=np.random.default_rng(seed)
        # the cushion: 19 cm wide, 7 high, soft moss all over
        w=lambda P:P*(1+.05*np.sin(np.arctan2(P[...,2],P[...,0])*3+1)+.035*np.sin(np.arctan2(P[...,2],P[...,0])*7))[...,None]*A([1,1,1])
        t=np.linspace(0,np.pi,26);prof=np.stack([.094*np.sin(t)**.62,.034+.036*np.cos(t)*np.where(np.cos(t)>0,1,.95)],1);P,N,f=_lathe(prof,60,w);N*=np.sign((N*(P-A([0,.034,0]))).sum(1).mean());o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=A([.045,.085,.012]);o[:,9]=.8;n=15000;ar=np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1);k=r.choice(len(f),n,p=ar/ar.sum());b=r.dirichlet([1,1,1],n);p=(P[f[k]]*b[:,:,None]).sum(1);q=(N[f[k]]*b[:,:,None]).sum(1);q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9;d=q+r.normal(size=(n,3))*.42+A([0,.25,0]);d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,r.normal(size=(n,3)));sd/=np.linalg.norm(sd,axis=1,keepdims=True);c=r.random(n)[:,None];col=A([.050,.115,.012])*(.7+.6*c);tip=A([.26,.42,.050])*(.6+.8*c);g,h=_cones(p,d,sd,.007+.007*r.random(n),.0007+.0004*r.random(n),r.normal(size=(n,3))*.2,col,tip,.5,1,3,3);s.cushion_=join([(o,f),(g,h)]);s.cp=None
        # the stool: a red cap with white warts, on a short fat stem. 17 cm wide, the top at 9 cm
        prof=[(.0001,.092),(.020,.0915),(.045,.087),(.066,.077),(.080,.062),(.086,.049),(.0845,.043),(.075,.0425),(.045,.046),(.018,.048),(.0001,.048)];q=A(prof);u=np.linspace(0,len(q)-1,46);prof=np.stack([np.interp(u,np.arange(len(q)),q[:,i]) for i in(0,1)],1);from scipy.ndimage import gaussian_filter1d as gf;prof=np.stack([gf(prof[:,i],1.1,mode='nearest') for i in(0,1)],1);prof[0,0]=prof[-1,0]=.0001;w=lambda P:P*(1+.018*np.sin(np.arctan2(P[...,2],P[...,0])*4+.5))[...,None]**A([1,0,1]);P,N,f=_lathe(prof,72,w);N*=np.sign((N*(P-A([0,.055,0]))).sum(1).mean());o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;un=P[:,1]<.0475;un|=(np.hypot(P[:,0],P[:,2])<.07)&(P[:,1]<.052);o[:,6:9]=np.where(un[:,None],A([.72,.62,.48]),A([.62,.030,.014]));o[:,9]=np.where(un,.7,.22);L=[(o,f)]
        prof=[(.0001,.0),(.030,.001),(.034,.008),(.027,.022),(.022,.038),(.021,.050)];q=A(prof);u=np.linspace(0,5,22);prof=np.stack([np.interp(u,np.arange(6),q[:,i]) for i in(0,1)],1);P,N,f=_lathe(prof,36);N*=np.sign((N*(P*A([1,0,1]))).sum(1).mean());o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=A([.72,.66,.54]);o[:,9]=.6;L.append((o,f))
        for i in range(34):
            a=r.random()*6.283;e=(r.random()**.6)*.078;y=float(np.interp(e,[.0,.020,.045,.066,.080],[.092,.0915,.087,.077,.062]));x=A([math.cos(a)*e,y,math.sin(a)*e]);rr=.0035+.0050*r.random();g,h=_ball(x,rr,A([.88,.82,.70]),.75,0,7);g=np.array(g,np.float32);d=g[:,:3]-x;nr=A([x[0]*9,1,x[2]*9]);nr/=np.linalg.norm(nr);g[:,:3]=x+d-nr*(d@nr)[:,None]*.55;L.append((g,h))
        s.cap_=join(L)
        s.fr=r.random((2,120,3))
    def cushion(s,at,yaw=0.,R=None,size=1.,squash=1.):v,f=moved(s.cushion_,(0,0,0),np.diag([1+(1-squash)*.45,squash,1+(1-squash)*.45]));return moved((v,f),at,rot(yaw) if R is None else R,size)
    def cap(s,at,yaw=0.,R=None,size=1.):return moved(s.cap_,at,rot(yaw) if R is None else R,size)
    def feather(s,at,yaw=0.,R=None,size=1.,curl=.35,T=0.,soft=.12):
        """24 cm long, lying along z with its face up, cream with brown bars, downy at the foot. curl: how much it bends up at the ends; T makes its hairs breathe"""
        n=118;t=np.linspace(0,1,n);L=.24;z=(t-.5)*L;y=curl*((t-.42)**2)*L*1.1+.004*np.sin(T*2.2+t*3)*soft*4;x=.012*np.sin(t*2.6-.4);mid=np.stack([x,y,z],1);V,F=[],[];b=0
        k=5;an=np.arange(k)/k*2*np.pi;rr=(.0019*(1-t)**.7+.0003);P=(mid[:,None]+np.stack([np.cos(an),np.sin(an),0*an],1)[None]*rr[:,None,None]).reshape(-1,3);o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=np.tile(np.stack([np.cos(an),np.sin(an),0*an],1),(n,1));o[:,6:9]=A([.78,.70,.55]);o[:,9]=.4;i=np.arange(n-1)[:,None]*k+np.arange(k)[None];j=np.arange(n-1)[:,None]*k+(np.arange(k)[None]+1)%k;V.append(o);F.append(np.concatenate([np.stack([i.ravel(),j.ravel(),i.ravel()+k],1),np.stack([j.ravel(),j.ravel()+k,i.ravel()+k],1)]));b+=len(o)
        for sd in(-1,1):
            q=s.fr[0 if sd<0 else 1][:n];w=(.034 if sd>0 else .027)*np.clip(np.sin(np.pi*np.clip((t-.07)/.95,0,1))**.55,0,1)*(1-.25*t);down=np.clip(1-(t-.05)/.24,0,1);w=np.where(t<.07,.0,w)+down*(t>.03)*.012;m=9;u=np.linspace(0,1,m);swp=.030+.018*t;gap=np.where(q[:,0]>.955,1,0)
            # every barb is a little ribbon, close together
            ang=(q[:,1]-.5)*.10+down*(q[:,2]-.5)*1.1;px=mid[:,None,0]+sd*w[:,None]*u[None]*np.cos(ang)[:,None];pz=mid[:,None,2]+swp[:,None]*u[None]**1.4*(1-down[:,None]*.7);py=mid[:,None,1]+(.010*np.sin(u*2.2)[None]-.012*u[None]**2)+w[:,None]*u[None]*np.sin(ang)[:,None]*(.4+down[:,None])+.003*np.sin(T*3+t*9)[:,None]*u[None]*soft*4;C=np.stack([px,py,pz],-1);hw=(.00135*(1-.35*u)[None]+0*px)*(1+.2*down[:,None]);o=np.zeros((n*m*2,12),np.float32);dz=np.zeros_like(C);dz[...,2]=hw;o[0::2,:3]=(C-dz).reshape(-1,3);o[1::2,:3]=(C+dz).reshape(-1,3);nn=A([-sd*.25,1,.05]);o[:,3:6]=nn/np.linalg.norm(nn);bar=.5+.5*np.sin((t[:,None]*7.2-u[None]*.75)*2*np.pi);bar=np.clip((bar-.55)*5,0,1)*(1-down[:,None])*(t[:,None]>.16);tipd=np.clip((t[:,None]-.90)*12,0,1);cr=A([.86,.78,.62]);br=A([.20,.105,.045]);cc=cr[None,None]*(1-bar[...,None]*.88)+br[None,None]*bar[...,None]*.88;cc=cc*(1-tipd[...,None]*.8)+br*tipd[...,None]*.8;o[:,6:9]=np.repeat(cc.reshape(-1,3),2,0);o[:,9]=.55;o[:,11]=1
            i=(np.arange(n)[:,None]*m+np.arange(m-1)[None])[(gap==0)&(w>.001)].ravel()*2;V.append(o);F.append(np.concatenate([np.stack([i,i+1,i+2],1),np.stack([i+1,i+3,i+2],1)])+b);b+=len(o)
        return moved((np.concatenate(V),np.concatenate(F).astype(np.uint32)),at,rot(yaw) if R is None else R,size)
def disc(at,to,r,col,glow,n=64):
    """a round light far away: the moon"""
    at=A(at,float);d=A(to,float)-at;d/=np.linalg.norm(d);u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);v=np.cross(u,d);an=np.linspace(0,2*np.pi,n,endpoint=False);P=np.concatenate([[at],at+r*(np.cos(an)[:,None]*u+np.sin(an)[:,None]*v)]);o=np.zeros((n+1,12),np.float32);o[:,:3]=P;o[:,3:6]=d;o[:,6:9]=col;o[:,9]=.9;o[:,10]=glow;i=np.arange(n);return o,np.stack([0*i,i+1,(i+1)%n+1],1).astype(np.uint32)
def ring(at,r,wide=.012,high=.004,n=72,col=(.5,.6,.7),fade=1.):
    """a ring running out over still water"""
    an=np.linspace(0,2*np.pi,n+1);m=9;w=np.linspace(-1,1,m);P=np.stack([(r+wide*w[None])*np.cos(an)[:,None],high*fade*np.cos(w*np.pi/2)[None]+0*an[:,None]-.0004,(r+wide*w[None])*np.sin(an)[:,None]],-1).reshape(-1,3);sl=(high*fade*np.pi/2/wide*np.sin(w*np.pi/2));N=np.stack([sl[None]*np.cos(an)[:,None],np.ones((n+1,m)),sl[None]*np.sin(an)[:,None]],-1).reshape(-1,3);N/=np.linalg.norm(N,axis=1,keepdims=True);o=np.zeros((len(P),12),np.float32);o[:,:3]=P+A(at,float);o[:,3:6]=N;o[:,6:9]=col;o[:,9]=.05;o[:,11]=2;i=(np.arange(n)[:,None]*m+np.arange(m-1)[None]).ravel();return o,np.concatenate([np.stack([i,i+1,i+m],1),np.stack([i+1,i+m+1,i+m],1)]).astype(np.uint32)
