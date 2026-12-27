"""Things more than one part of the film has to agree on."""
import numpy as np
from scipy.interpolate import PchipInterpolator as PI
def key(*k):t,v=zip(*k);v=np.array(v,float);f=PI(np.array(t,float),v,axis=0);a,b=t[0],t[-1];return lambda T:f(np.clip(T,a,b))
_p=key((0,17),(196,17),(206,20.5),(216,21.5),(221,21.5),(236,28),(249.4,28),(249.6,3),(300,3));pool=lambda t:float(_p(t))
_d=key((0,1.),(188,1.),(202,1.3),(207,1.5),(217,1.62),(221,1.2),(250,1.05));deep=lambda t:float(_d(t))
