"""light → film. python3 finish.py light.npy [04_land]   takes off some of the air's own light (as 'dehaze' does), lets the shadows lean to violet and the lights to gold, then the common film look"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop')
from kit import *
Q=dict(veil=.0052,vc=(.66,1.02,1.45),wb=(.97,1.0,1.0),sh=(.98,.98,1.08),hi=(1.05,1.02,.86),mid=.010);E=dict(exposure=5.95,contrast=1.38,colour=1.06)
def tone(I,veil,vc,wb,sh,hi,mid):
    I=I.astype(np.float32);v=veil*np.array(vc,np.float32);J=I-v;s=v*.18;J=np.where(J>0,np.sqrt(np.maximum(J,0)**2+s*s),s*np.exp(np.minimum(J/s,0)));J=J*np.array(wb,np.float32)
    l=(J@np.array([.2126,.7152,.0722],np.float32))[...,None];w=l**1.3/(l**1.3+mid**1.3);return J*(np.array(sh,np.float32)*(1-w)+np.array(hi,np.float32)*w)
def finish(I,name=None,q={},e={},**k):return develop(tone(I,**{**Q,**q}),name,**{**E,**e},**k)
if __name__=='__main__':finish(np.load(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else 'g',folder=None if len(sys.argv)>2 else '/tmp/claude-0/s/325160146313/scratchpad/land',keep=len(sys.argv)>2)
