"""stretch 3: 59.0 to 82.5 s.  (seconds, eye, looks at, lens angle, up, soft). the keys at the seams are in path.py
   to 70.4: in front of the big toadstool, then through between the two stems under the gills and out. from 71: one whole turn round the great tree, up and down again.
   the turn is written as (seconds, angle round the trunk, distance from its middle, height | looks at: angle, distance, height | lens) and laid out as keys every .4 s"""
import math,numpy as np
from scipy.interpolate import PchipInterpolator
Y=(0,1.,0)
KEYS=[
 (60.6,(-.44,.50,1.98),(-.96,.50,1.74),56),
 (62.4,(-.62,.43,2.20),(-1.0,.53,1.72),62),
 (64.6,(-.98,.39,2.18),(-1.03,.535,1.70),64),
 (66.6,(-1.15,.39,1.99),(-1.06,.54,1.60),66),
 (68.4,(-1.175,.38,1.78),(-1.08,.52,1.20),68,Y,.4),
 (69.8,(-1.165,.375,1.61),(-1.05,.60,.70),68,Y,.1),
 (70.33,(-1.08,.385,1.465),(-1.05,.72,.50),68,Y,.1),
 (70.72,(-.89,.44,1.35),(-1.1,.95,.45),68,Y,.1),
]
C=(-1.5,-.45)
TURN=[ # t, a, R, h, look a, look R, look h, lens
 (71.15,60,1.88,.63,48,.90,1.40,68),
 (71.8,40,1.85,.88,11,.90,1.62,68),
 (72.8,2,1.58,1.30,-46,.95,1.95,66),
 (73.9,-44,1.47,1.88,-102,.95,2.40,66),
 (75.0,-86,1.55,2.42,-143,.95,2.45,66),
 (75.9,-114,1.68,2.76,-157,.95,2.35,65),
 (77.3,-142,1.76,2.90,-174,.95,2.08,62),
 (78.6,-172,1.77,2.68,-198,.96,1.70,62),
 (79.8,-219,1.76,2.00,-260,1.08,1.05,63),
 (80.9,-265,1.86,1.24,-304,1.42,.48,61),
 (81.8,-297,2.02,.74,-312,1.60,.28,56),
]
_t=np.array([k[0] for k in TURN]);_f=PchipInterpolator(_t,np.array([k[1:] for k in TURN],float))
def _pol(a,r,h):q=math.radians(a);return (round(C[0]+r*math.cos(q),3),round(h,3),round(C[1]+r*math.sin(q),3))
_lean=PchipInterpolator([71.1,72.6,75.,76.6,78.6,80.,81.2,82.],[0,.075,.075,.02,.02,.08,.08,0])      # leans a little more into the great turn than the way does by itself
for t in list(np.arange(71.15,81.7,.4))+[81.8]:
    a,R,h,la,lR,lh,f=map(float,_f(t));e=_pol(a,R,h);l=_pol(la,lR,lh);dx,dz=l[0]-e[0],l[2]-e[2];n=math.hypot(dx,dz);k=float(_lean(t));KEYS.append((round(float(t),2),e,l,f,(dz/n*k,1.,-dx/n*k),.55))
WORDS=[(60.8,65.6,'A toadstool is only the fruit.\nThe rest lives underground.',('see',.0,-.109,.548),.0202,63.2,.25),(74.9,79.0,'An old trunk\nis mostly dead.\nIts life is skin-deep.',('see',-.530,.067,1.966),.0755,77.0,.85)]
