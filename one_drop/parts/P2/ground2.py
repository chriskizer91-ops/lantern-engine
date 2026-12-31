"""P2: the ground of the woods scene, carried on: the slope behind the old camera is made gentle (in 03 it is never seen), and far out it becomes the real hillside"""
import sys,os,numpy as np;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path[:0]=[HERE,ROOT+'/scenes/woods']
from place import land,stream,half,water,fbm,noise,smooth
def delta(y):
    """what is taken off the woods' own ground behind y = -5.5"""
    y=np.asarray(y,float);u=np.maximum(-5.5-y,0);old=.13*(np.maximum(-y-2.2,0)**1.15-3.3**1.15);new=.13*1.15*3.3**.15*2.2*(1-np.exp(-u/2.2))-.040*u*u/(u+6);return np.where(u>0,old-new,0)
def ground(x,y,fine=True):return land(x,y,fine)-delta(y)
