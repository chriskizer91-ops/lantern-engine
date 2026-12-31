"""the galaxies of the web's clusters, one by one. from close by (196 to 204 s) a knot of the web is a swarm of single galaxies; far away it is the soft point of light of still 12.
   M=Members(web); M.light(D,f,gain) → linear light, to be added to web12's knots ; M.smooth(D,f) → how much of each knot is still drawn as soft light"""
import math,numpy as np
from web12 import ovals,fog,D0,F0,LU
from clock import ss
MID=1500          # galaxies of the great knot
class Members:
    def __init__(s,W):
        s.W=W;t=W.t;P=t['hP'];M=t['hM'].astype(float);q=t['S'];r=np.random.default_rng(1969);s.mid=int(np.argmax(np.where(t['hmid'],M,0)))
        first=np.full(len(P),-1);first[q[::-1,0].astype(int)]=np.arange(len(q))[::-1];ang=q[first,5]
        near=(np.abs(P[:,0])<330)&(np.abs(P[:,1])<150)&(np.abs(P[:,2])<110);big=np.where((M>2.5e13)&near&(np.arange(len(P))!=s.mid)&~t['hmid'])[0];n=np.clip(70*(M[big]/1e14)**.75,14,260).astype(int);k=np.concatenate([np.full(MID,s.mid),np.repeat(big,n)]);N=len(k);m=k==s.mid
        R=2.06*(M[k]/1e15)**(1/3);rs=np.where(m,1.2,.20*R);X=np.where(m,14.,2.8*R)/rs;d=rs*np.sqrt((1+X*X)**r.random(N)-1)
        for _ in range(6):j=r.random(N)>np.exp(-(d/np.where(m,9.,1.5*R))**2);d[j]=(rs*np.sqrt((1+X*X)**r.random(N)-1))[j]
        c=r.uniform(-1,1,N);ph=r.uniform(0,2*np.pi,N);ba=np.where(m,.66,r.uniform(.45,1,len(P))[k]);an=np.where(m,-.72,ang[k]);u,v=d*np.cos(ph),d*np.sin(ph)*ba;w=d*c
        s.k=k;s.o=np.stack([u*np.cos(an)-v*np.sin(an),u*np.sin(an)+v*np.cos(an),w],1).astype(np.float32)          # right, down, ahead: Mpc from the middle of the knot
        L=np.exp(r.uniform(math.log(.04),math.log(5.),N))*np.exp(-.35*np.minimum(d/(2*rs),2.))*np.where(d<.5*rs,1.4,1.)
        # the great ones in the middle of every cluster
        b=np.concatenate([np.arange(7),MID+np.r_[0,np.cumsum(n)[:-1]]]);L[b]=np.r_[26.,13.,10.,8.,8.,7.,7.,np.full(len(n),9.)];s.o[b[7:]]*=.05;s.o[0]=0;s.o[1:7]=np.array([(-1.5,.9),(1.2,-1.3),(2.6,.3),(-.5,-2.2),(-3.4,2.5),(.7,1.9)],np.float32).repeat(1,0) @ np.eye(2,3,dtype=np.float32)
        S=np.bincount(k,L,len(P));s.L=(L/S[k]).astype(np.float32)          # share of its cluster's light
        s.sg=np.clip(.50+.17*np.log(np.maximum(L,.1)/.1),.50,1.5).astype(np.float32);s.sg[0]=1.9;s.ba=r.uniform(.55,1,N).astype(np.float32);s.an=r.uniform(0,np.pi,N).astype(np.float32)
        old=r.random(N)<.80-.35*np.clip(d/(rs*X),0,1);t_=r.random(N)[:,None]*.5;c=np.where(old[:,None],np.array([1.,.66,.32])+t_*np.array([0,.16,.26]),np.array([1.,.78,.60])+t_*np.array([-.2,.1,.6]));c/=(c@LU)[:,None];c=.42*c+.58*t['hc'][k];s.c=(c/(c@LU)[:,None]).astype(np.float32);s.big=big;s.R=(2.06*(M/1e15)**(1/3)).astype(np.float32);print('cluster galaxies',N,'in',len(big)+1,'knots',flush=True)
    def share(s,D,f):
        """how much of each knot's light its single galaxies carry: from how large it looks"""
        px=s.R*f/D;h=np.zeros(len(px),np.float32);h[s.big]=.82*np.clip((px[s.big]-3.)/4.,0,1);return h
    def light(s,I,D,f,w,mid,xy,soft=None):
        """adds them to I. w: light of every knot as web12.knots has it, before T99 ; mid: light of the great knot's galaxies ; xy(P) → where a place stands in the picture"""
        W=s.W;S=W.S;t=W.t;h=s.share(D,f)*w;h[s.mid]=mid;L=h[s.k]*s.L;j=np.where(L>3e-3)[0];P=t['hP'][s.k[j]].copy();P[:,0]+=s.o[j,0];P[:,1]-=s.o[j,1];P[:,2]+=s.o[j,2];x,y=xy(P,s.k[j]);z=(f/(D+P[:,2]))/(F0/D0);g=np.clip(z/1.45,.8,1.6);a=s.sg[j]*g;a=a if soft is None else np.hypot(a,soft[s.k[j]]);c=s.gold(s.c[j])*L[j][:,None]*S*S
        ovals(I,x*S,y*S,np.maximum(a,.76)*S,np.maximum(a*s.ba[j],.70)*S,s.an[j],c*.72);b=np.where(L[j]>.12*np.maximum(h[s.k[j]],1e-9)*.2)[0]
        ovals(I,x[b]*S,y[b]*S,3.1*a[b]*S,3.1*a[b]*s.ba[j][b]*S,s.an[j][b],c[b]*.28);return I
