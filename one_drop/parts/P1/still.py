"""the moth of P1: it sits on the flower, alive and quiet. plain arithmetic on places in film millimetres (x right, y away, z up, the drop at 0,0,0), used by Blender (flora.py) and by the painter of the frames (frame.py), so that both agree. the wings are still"""
import math,numpy as np
V=lambda *a:np.array(a,float);E=V(-6.9,-1.2,-.1)                                                                      # the middle of the near eye
osc=lambda t,f,ph=0.:math.sin(2*math.pi*f*t+ph)
FEEL=[(V(-4.95,-1.6,2.55),0.),(V(-3.6,1.4,3.1),1.7)]                                                                  # where the two feelers grow, near and far
def feelA(T,far):
    """two slow swings that never repeat, and now and then a small quick tremble"""
    ph=FEEL[far][1];a=.034*osc(T,.29,ph+.4)+.018*osc(T,.77,2*ph+1)+.007*osc(T,2.1,ph)*max(0,osc(T,.21,ph))**2;b=.030*osc(T,.25,ph+2)+.014*osc(T,.67,ph);return np.array([[0,0,a],[b,0,0],[-a,0,0]])
feelerD=lambda P,T,far:(P-FEEL[far][0])@feelA(T,far).T
def woolD(P,T):
    """a breath of air in the wool: a slow wave that runs through it"""
    x,y,z=P[...,0],P[...,1],P[...,2];u=.034*np.sin(1.9*x+1.1*z-2*math.pi*.42*T)+.022*np.sin(3.7*z-1.3*x+2*math.pi*.63*T);v=.026*np.sin(2.3*z+1.7*x-2*math.pi*.5*T+1);k=.55+.45*osc(T,.11);away=np.clip((np.hypot(np.hypot(x-E[0],y-E[1]),z-E[2])-1.75)/1.6,0,1);return np.stack([u*k*away,0*u,v*k*away],-1)
breathD=lambda T:V(.018*osc(T,.42),0,.040*osc(T,.42,.6))
def T4(d):M=np.eye(4);M[:3,3]=d;return M
def feelM(T,far):A=feelA(T,far);M=np.eye(4);M[:3,:3]+=A;M[:3,3]=-A@FEEL[far][0];return M
LOWER={3:V(-.12,0,-1.25),4:V(-.05,0,-1.0)}                                                                           # two feet hold the petal a millimetre lower than in still 14b, so that the dark round the drop stays free
def dress(T,c,g):
    """for Blender: the moth as it sits at this moment (the wave in the wool is only painted)"""
    B=T4(breathD(T));g['pose'](g['BODY'],B);[g['pose'](g['FEEL'][k],B@feelM(T,k)) for k in(0,1)];[g['pose'](g['LEG'][k],B@T4(LOWER[k])) for k in LOWER]
