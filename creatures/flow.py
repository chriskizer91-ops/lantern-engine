"""the song as movement.  not a loop at the song's speed, but a body that answers it:
   - every bass hit is a stroke of the tail.  the hit is where the stroke lands, so the body winds up before it and is thrown forward by it
   - between the hits it glides and slows.  a crowded bar is a chase, an empty one a long coast
   - the harp melody lifts and drops it.  the lift starts at the nose and travels down the body, a little later at the tail
   - loud bars make bigger strokes than quiet ones"""
import numpy as np,math,json
from scipy.interpolate import PchipInterpolator as Pc
from scipy.ndimage import gaussian_filter1d as G1
class Flow:
    FR=240.
    def __init__(s,dr,gap=.92,rest=1.42):
        """gap: the shortest half stroke, in seconds.  rest: how long it may glide before it strokes by itself"""
        s.dr=dr;L=[(t,q) for t,q in dr.lows if q>=.34];n=int((dr.dur+3)*s.FR);s.t=np.arange(n)/s.FR;bars=dr.allbars;half=np.sort(np.r_[bars,(bars[1:]+bars[:-1])/2])
        # strokes: the strongest hits first, none closer together than a body this size can manage
        A=[]
        for t,q in sorted(L,key=lambda x:-x[1]):
            if all(abs(t-a)>=gap for a,_ in A):A.append((t,q))
        A.sort();o=[]
        for (a,q),(b,r) in zip([(-2.,.4)]+A,A+[(dr.dur+3,.4)]):
            o.append((a,q));m=max(int(round((b-a)/rest)),1)
            for k in range(1,m):
                t=a+(b-a)*k/m;h=half[np.argmin(np.abs(half-t))];t=h if abs(h-t)<.25 and h-a>gap and b-h>gap else t;o.append((t,.34))
        s.hits=np.array(o);T=s.hits[:,0];Q=s.hits[:,1];E=np.interp(s.t,dr.bars[:len(dr.M['energy'])],G1(np.array(dr.M['energy'],float),.5));s.energy=E
        # phase: half a stroke for each hit.  slow through the glide, fast into the blow
        X=[];Y=[]
        for k,(a,b) in enumerate(zip(T[:-1],T[1:])):
            g=b-a;c=min(.36,.30+.05*(g-gap));X+=[a,a+g*.55];Y+=[k*math.pi,(k+c)*math.pi]
        X.append(T[-1]);Y.append((len(T)-1)*math.pi);s.ph=G1(Pc(X,Y)(np.clip(s.t,X[0],X[-1])),.085*s.FR)
        w=np.clip(.46+.60*Q,.5,1.22);s.am=G1(Pc(T,w)(np.clip(s.t,T[0],T[-1])),.16*s.FR)*(.62+.45*E)
        # push: thrown forward by the stroke, slowed by the water
        v=np.zeros(n);p=np.zeros(n)
        for a,q in zip(T,Q):
            u=s.t-a+.14;m=u>0;v[m]+=1.25*q*(1-np.exp(-u[m]/.20))*np.exp(-u[m]/.62);p[m]+=q*(1-np.exp(-u[m]/.10))*np.exp(-u[m]/.45)
        s.thr=G1(np.clip(p,0,1.6),.09*s.FR);v=.50+1.15*G1(v,.05*s.FR);v/=G1(v,9*s.FR);s.v=v*(.72+.36*E);s.D_=np.cumsum(s.v)/s.FR
        # the melody, as a height
        N=np.array([(t,m,min(q,1.1)) for t,q,m in dr.M['hits']['tune']],float);a=np.zeros(n);b=np.zeros(n)+1e-4
        for t,m,q in N:
            i0,i1=max(int((t-.9)*s.FR),0),min(int((t+.9)*s.FR),n);w=q*np.exp(-.5*((s.t[i0:i1]-t-.06)/.26)**2);a[i0:i1]+=w*m;b[i0:i1]+=w
        a+=1e-4*67;m=a/b;s.mel_=G1(np.clip((m-G1(m,3.2*s.FR))/7.5,-1.25,1.25),.40*s.FR);s.dmel=np.gradient(s.mel_)*s.FR
    def _(s,a,t):return np.interp(np.asarray(t)*s.FR,np.arange(len(a)),a)
    def phase(s,t):return float(s._(s.ph,t))
    def amp(s,t):return float(s._(s.am,t))
    def D(s,t):return float(s._(s.D_,t))
    def push(s,t):
        """how hard it is being thrown forward right now, 0..1.6"""
        return float(s._(s.thr,t))
    def mel(s,t):return s._(s.mel_,t)
class Riding:
    """a path that the melody bends: whatever the nose does now, the tail does when it gets there"""
    def __init__(s,path,flow,t,d,speed,up=.9,side=.35):s.p,s.f,s.t,s.d,s.v,s.u,s.w=path,flow,t,d,max(speed*1.7,7.),up,side
    def at(s,q):
        q=np.asarray(q,float);p,T=s.p.at(q);tt=s.t-(s.d-q)/s.v;e=.06;m=s.f.mel(tt);dm=(s.f.mel(tt+e)-s.f.mel(tt-e))/(2*e)/s.v;y=np.stack([-T[...,1],T[...,0],np.zeros_like(T[...,0])],-1);l=s.f.mel(tt*.5+40.);dl=(s.f.mel((tt+e)*.5+40.)-s.f.mel((tt-e)*.5+40.))/(2*e)/s.v;z=np.array([0,0,1.])
        P=p+(m*s.u)[...,None]*z+(l*s.w)[...,None]*y;R=T+(dm*s.u)[...,None]*z+(dl*s.w)[...,None]*y;return P,R/np.linalg.norm(R,axis=-1,keepdims=True)
def ramp(K):
    """slow motion and fast motion: (film time, scene time) pairs, joined smoothly and never backwards"""
    x,y=zip(*K);f=Pc(x,y);return lambda t:float(f(t)) if x[0]<=t<=x[-1] else t+(y[0]-x[0] if t<x[0] else y[-1]-x[-1])
class Shift:
    """the same song, seen from a scene whose own clock runs differently"""
    def __init__(s,dr,off):s.__dict__.update(d=dr,o=off,notes=[(t-off,k,q) for t,k,q in dr.notes])
    def __getattr__(s,n):
        f=getattr(s.d,n)
        return (lambda t,*a,**k:f(t+s.o,*a,**k)) if n in('strings','sub','hat','since_low','barphase') else f
