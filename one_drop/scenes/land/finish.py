"""light → film. python3 finish.py light.npy [04_land]   takes off some of the air's own light (as 'dehaze' does), lets the shadows lean to violet and the lights to gold, then the common film look"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop')
from kit import *
Q=dict(veil=None,vc=(.71,1.0,1.46),wb=(.97,1.0,1.0),sh=(.96,.965,1.11),hi=(1.075,1.04,.79),mid=.011);E=dict(exposure=5.85,contrast=1.43,colour=1.10)
def tone(I,veil,vc,wb,sh,hi,mid):
    I=I.astype(np.float32)
    if veil is None:veil=.88*float(np.percentile(I[...,1],1))          # nine tenths of the darkest place: less air when the camera is nearer
    v=veil*np.array(vc,np.float32);J=I-v;s=v*.18;J=np.where(J>0,np.sqrt(np.maximum(J,0)**2+s*s),s*np.exp(np.minimum(J/s,0)));J=J*np.array(wb,np.float32)
    l=(J@np.array([.2126,.7152,.0722],np.float32))[...,None];w=l**1.3/(l**1.3+mid**1.3);return J*(np.array(sh,np.float32)*(1-w)+np.array(hi,np.float32)*w)
def finish(I,name=None,q={},e={},**k):return develop(tone(I,**{**Q,**q}),name,**{**E,**e},**k)
if __name__=='__main__':finish(np.load(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else 'g',folder=None if len(sys.argv)>2 else '/tmp/claude-0/s/325160146313/scratchpad/land',keep=len(sys.argv)>2)
