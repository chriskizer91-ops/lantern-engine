"""stretch 3: 59.0 to 82.5 s.  (seconds, eye, looks at, lens angle, up, soft). the keys at the seams are in path.py
   to 70.4: in front of the big toadstool, then through between the two stems under the gills and out. from 71: one whole turn round the great tree, up and down again.
   the turn is written as (seconds, angle round the trunk, distance from its middle, height | looks at: angle, distance, height | lens) and laid out as keys every .4 s"""
import math,numpy as np
from scipy.interpolate import PchipInterpolator
Y=(0,1.,0)
KEYS=[
 (60.6,(-.44,.50,1.98),(-.96,.50,1.74),56),
 (62.4,(-.70,.42,2.14),(-1.0,.53,1.72),62),
 (65.2,(-.95,.40,2.15),(-1.03,.535,1.70),64),
 (67.4,(-1.13,.395,2.03),(-1.06,.54,1.64),66),
 (68.9,(-1.175,.38,1.80),(-1.08,.50,1.25),68,Y,.4),
 (69.8,(-1.165,.375,1.61),(-1.05,.60,.70),68,Y,.1),
 (70.33,(-1.08,.385,1.465),(-1.05,.72,.50),68,Y,.1),
 (70.72,(-.89,.44,1.35),(-1.1,.95,.45),68,Y,.1),
]
C=(-1.5,-.45)
TURN=[ # t, a, R, h, look a, look R, look h, lens
 (71.15, 60,1.88, .63,  48, .90,1.40,68),
 (71.8,  38,1.85, .90,   8, .90,1.62,68),
 (72.8,  -8,1.53,1.32, -58, .95,1.95,66),
 (73.9, -55,1.45,1.98,-114, .95,2.50,66),
 (75.0, -98,1.55,2.62,-154, .95,2.52,66),
 (75.9,-128,1.70,3.02,-166, .95,2.45,66),
 (77.4,-143,1.76,3.20,-172, .95,2.15,62),
 (78.9,-160,1.77,3.06,-184, .96,1.80,62),
 (79.9,-205,1.72,2.28,-252,1.03,1.15,64),
 (80.9,-261,1.84,1.28,-303,1.42, .48,62),
 (81.8,-297,2.02, .74,-312,1.60, .28,56),
]
_t=np.array([k[0] for k in TURN]);_f=PchipInterpolator(_t,np.array([k[1:] for k in TURN],float))
def _pol(a,r,h):q=math.radians(a);return (round(C[0]+r*math.cos(q),3),round(h,3),round(C[1]+r*math.sin(q),3))
_lean=PchipInterpolator([71.1,72.6,75.,76.6,78.6,80.,81.2,82.],[0,.075,.075,.02,.02,.08,.08,0])      # leans a little more into the great turn than the way does by itself
for t in list(np.arange(71.15,81.7,.4))+[81.8]:
    a,R,h,la,lR,lh,f=map(float,_f(t));e=_pol(a,R,h);l=_pol(la,lR,lh);dx,dz=l[0]-e[0],l[2]-e[2];n=math.hypot(dx,dz);k=float(_lean(t));KEYS.append((round(float(t),2),e,l,f,(dz/n*k,1.,-dx/n*k),.55))
WORDS=[(61.6,66.4,'A toadstool is only the fruit.\nThe rest lives underground.',('see',.0,-.075,.45),.019,64.0),(75.7,78.7,'An old trunk\nis mostly dead wood.\nIts life is skin-deep.',('see',-.15,.0,1.3),.058,77.4),]
