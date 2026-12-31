"""the clock of part 7: how far away the camera stands at every moment, and when things happen.
   python3 clock.py   prints it"""
import os,sys,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');sys.path[:0]=[p for p in(HERE,ONE) if p not in sys.path];import film;from film import ss
MPC=3.0856775814913673e22;D11,D12=6.881e24/MPC,1.6542e25/MPC;T11,T12,T13=193.9,206.,219.8;F11,F12=960/math.tan(math.radians(22.5)),960/math.tan(math.radians(25))
_t=np.arange(192.,222.001,1/480)
def _ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def _rate(a):
    """share of the distance added per second: steady .09 at 11, a little more while the web opens, then slower and slower, almost floating at 208 to 213, and up again to the .06 of 13"""
    r=.09+(a-.09)*_ss(194.9,198.6,_t);r=r+(.02-r)*_ss(199.8,206.,_t);r=r+(.018-r)*_ss(206.,209.,_t);return r+(.06-r)*_ss(212.6,218.8,_t)
def _int(r,A,B):k=(_t>=A)&(_t<B);return r[k].sum()/480
lo,hi=.03,.3
for _ in range(50):
    a=(lo+hi)/2;v=_int(_rate(a),T11,T12);lo,hi=(a,hi) if v<math.log(D12/D11) else (lo,a)
RATE=_rate(a);_c=np.concatenate([[0],np.cumsum(.5*(RATE[1:]+RATE[:-1])/480)]);PEAK=a
_lg=lambda T,T0:float(np.interp(T,_t,_c)-np.interp(T0,_t,_c))
def D(T):return D12*math.exp(_lg(T,T12)) if T>195.5 else D11*math.exp(_lg(T,T11))      # Mpc: from home (which is where the knot will be)
def f(T):return math.exp(math.log(F11)+(math.log(F12)-math.log(F11))*ss(194.9,200.6,T))      # the lens opens from 45 to 50 degrees while the web opens
def _p8():
    """P8 picks up speed from 219.8 on. in the half second we share, we go exactly as it does"""
    try:import importlib.util as u;q=u.spec_from_file_location('p8path',ONE+'/parts/P8/path.py');m=u.module_from_spec(q);q.loader.exec_module(m);return lambda T:m.lh(T)-math.log(m.H13)
    except Exception as e:print('P8 path not readable:',e);return lambda T:.06*(T-T13)
_g8=None
def Lb(T):
    """micrometres from the middle of still 13"""
    global _g8
    if T<=T13:return 220.*math.exp(_lg(T,T13))
    _g8=_g8 or _p8();return 220.*math.exp(_g8(T))
rate=lambda T:float(np.interp(T,_t,RATE))
MIDS=lambda T:.05+.22*ss(197.3,198.7,T)+.73*ss(200.,205.4,T)          # the great knot: how much of it is soft light …
MIDG=lambda T:(1-.65*ss(200.,205.4,T))*(D12/D(T))**1.5                  # … and how bright its single galaxies are (members.py)
CORE=lambda T:.72*(1-ss(200.,205.4,T))                                  # the gold gas in the knot steps back for them
GLOW=lambda T:ss(197.35,198.25,T)*(1-ss(199.9,203.2,T))          # while the web opens: more light in its threads and round the knot
size12=lambda T:D12/D(T)*f(T)/F12        # how large things at the knot are, compared with still 12
size13=lambda T:220./Lb(T)               # the same for still 13
if __name__=='__main__':
    print('peak rate',PEAK)
    for T in np.arange(193.4,220.4,1.):print(f'{T:.1f} D {D(T):.1f} Mpc rate {rate(T):.4f} f {f(T):.0f} size12 {size12(T):.3f} brain {Lb(T):.1f} um size13 {size13(T):.3f}')
