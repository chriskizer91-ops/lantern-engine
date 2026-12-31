"""what moves in P8, as plain arithmetic on places in film millimetres. used by Blender (full.py) and by the painter of the frames (weave.py), so that both agree"""
import math,numpy as np
from path import V,E,h,lh,foot,film,ss
TLIFT=248.10                                                                                                        # the moth leaves the flower
END=film.LONG;AIR=(255.3,257.4)
def osc(t,f,ph=0.):return math.sin(2*math.pi*f*t+ph)
def swing(T):
    """the flower after the moth has gone: it springs up, and comes to rest"""
    t=T-TLIFT;a=0. if t<=0 else .030*math.exp(-t/1.35)*math.sin(2*math.pi*1.02*t)*ss(0,.12,t);b=0. if t<=0 else .018*math.exp(-t/1.5)*math.sin(2*math.pi*.8*t+.4)*ss(0,.25,t);k=.0022*ss(TLIFT-.6,TLIFT-.15,T)*(1-ss(TLIFT,TLIFT+.15,T))*osc(T,6.);q=1-ss(255.,257.3,T);return (a+k)*q,b*q
def air(P,T):
    """a movement of air so light that only the nearest look shows it (parts/P1/frame.py: breath), counted back from the end, where it is nothing"""
    t=T-END;e=.056*ss(*AIR,T);p=P[...,0]*.16+P[...,2]*.03;g=lambda f,o,q:np.sin(f*t+o-p*q)-np.sin(o-p*q);return np.stack([e*(.62*g(.83,.2,1.)+.38*g(1.71,1.9,1.7)),0*p,-e*.42*(.6*g(.97,2.1,1.)+.4*g(2.1,.4,1.5))],-1)
PIV=V(100.,0,30.)
def _swung(P,T):
    a,b=swing(T)
    if a==0 and b==0:return np.zeros_like(P)
    q=P-PIV;w=(lambda x:x*x*(3-2*x))(np.clip((92.-P[...,0])/45.,0,1));return np.stack([(-a*q[...,2])*w*-1,(b*-q[...,0])*w,(-a*q[...,0])*w],-1)
def plantD(P,T):return _swung(P,T)+air(P,T) if T>AIR[0] else _swung(P,T)
def plantM(T):
    """the swing as one turn (true for everything left of x = 47 mm): 4 x 4, film axes"""
    a,b=swing(T);A=np.array([[0,0,a],[-b,0,0],[-a,0,0]]);M=np.eye(4);M[:3,:3]+=A;M[:3,3]=-A@PIV;return M
def dropD(P,T):
    t=T-TLIFT
    if t<=0:return np.zeros_like(P)
    q=(1-ss(255.4,257.5,T))*ss(0,.15,t);j=.34*math.exp(-t/3.)*osc(t,3.9)*q;s=.05*math.exp(-t/2.4)*osc(t,5.2,1.)*q;low=np.clip((2.1-P[...,2])/3.6,0,1.2);return np.stack([j*low**1.3,0*low,-s*low*3.6],-1)
FEEL=[(V(-4.95,-1.6,2.55),0.),(V(-3.6,1.4,3.1),1.7)]                                                                # where the two feelers grow, near and far
def feelA(T,far):
    ph=FEEL[far][1];a=.030*osc(T,.31,ph)+.018*osc(T,.83,2*ph+1)+.010*osc(T,1.9,ph)*max(0,osc(T,.23,ph));b=.030*osc(T,.27,ph+2)+.014*osc(T,.71,ph);k=1-ss(246.8,247.1,T);return np.array([[0,0,a*k],[b*k,0,0],[-a*k,0,0]])
def feelerD(P,T,far):return (P-FEEL[far][0])@feelA(T,far).T
def feelM(T,far):A=feelA(T,far);M=np.eye(4);M[:3,:3]+=A;M[:3,3]=-A@FEEL[far][0];return M
def woolD(P,T):
    """a breath of air in the wool: a slow wave that runs through it"""
    x,y,z=P[...,0],P[...,1],P[...,2];u=.034*np.sin(1.9*x+1.1*z-2*math.pi*.42*T)+.022*np.sin(3.7*z-1.3*x+2*math.pi*.63*T);v=.026*np.sin(2.3*z+1.7*x-2*math.pi*.5*T+1);k=(.55+.45*osc(T,.11))*ss(math.log(1.2),math.log(4.),lh(T))*(1-ss(246.7,247.1,T));away=np.clip((np.hypot(np.hypot(x-E[0],y-E[1]),z-E[2])-1.75)/1.6,0,1);return np.stack([u*k*away,0*u,v*k*away],-1)
def breathD(T):return V(.02*osc(T,.55),0,.045*osc(T,.55,.6))*ss(math.log(1.8),math.log(7.),lh(T))*(1-ss(246.8,247.1,T))
def wingD(P,T):
    a=(.010*osc(T,.37)+.006*osc(T,.9,1.)+.012*ss(246.2,246.9,T)*osc(T,8.7))*(1-ss(246.8,247.1,T));q=P-V(-10.,0,0);return np.stack([0*q[...,0],a*np.hypot(q[...,0],q[...,2]),0*q[...,0]],-1)
def T4(d):M=np.eye(4);M[:3,3]=d;return M
