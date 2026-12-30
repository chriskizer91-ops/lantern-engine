"""stretch 2: 39.0 to 59.0 s.  (seconds, eye, looks at, lens angle, up, soft). the keys at the seams are in path.py
   in at 40.2, a slow arc round the shoal, out at 48.2, up to the honeysuckle, a closing arc round the moth, and after it when it leaves at 56.5"""
import math
X=(-1.,0,0);Y=(0,1.,0)
def arc(c,yaw,r,up=0.,dy=0.):
    """a place on a circle round c from which one looks along yaw (degrees); looks at c + dy"""
    a=math.radians(yaw+180);return (c[0]+math.sin(a)*r,c[1]+up,c[2]+math.cos(a)*r),(c[0],c[1]+dy,c[2])
C=(.965,-.050,1.625);M=(-.115,.918,2.055)
def f(t,yaw,r,up=0.,dy=0.,lens=58,soft=1.,c=C):e,l=arc(c,yaw,r,up,dy);return (t,e,l,lens,Y,soft)
def g(t,yaw,r,up,side,lens=46,dy=-.004):
    """the moth: side = how far left of it the lens looks (the words have room there)"""
    e,l=arc(M,yaw,r,up,dy);a=math.radians(yaw);sx,sz=math.cos(a)*side,-math.sin(a)*side;return (t,(e[0]+sx,e[1],e[2]+sz),(l[0]+sx,l[1],l[2]+sz),lens,Y,1.)
KEYS=[
 (40.2,(1.195,.026,1.805),(.95,-.055,1.60),54,Y,.35),
 f(41.0,234,.250,-.012,.0,58,.5),
 f(42.8,251,.235,.0,.007),
 f(44.6,270,.215,.004,.009),
 f(46.3,291,.215,.006,.008),
 (47.25,(1.095,-.040,1.468),(.765,.142,1.703),62,Y,.45),
 (47.95,(1.020,-.028,1.445),(.570,.665,1.760),64,Y,.4),
 (48.55,(.900,.130,1.442),(.365,.66,1.70),63,Y,.4),
 (49.05,(.690,.42,1.460),(.01,.84,1.82),59,Y,.6),
 (49.9,(.46,.76,1.500),(-.17,.92,1.96),53),
 g(51.4,335,.50,.120,.068),
 g(52.4,343,.44,.112,.070),
 g(55.2,350,.34,.095,.070),
 g(56.4,350,.29,.085,.012,47,0.),
 (57.2,(-.005,.985,1.752),(-.175,.975,2.000),48),
 (58.2,(-.030,.905,1.690),(-.335,.850,1.890),50),
]
WORDS=[(41.5,46.1,'Shiners have no eyelids.\nThey never blink.',(.893,.0105,1.615),.0110,43.9),(51.9,56.5,'A grown moon moth\nnever eats.\nIt has about a week.',('see',-.615,.0,3.4),.0873,54.2,.85)]
