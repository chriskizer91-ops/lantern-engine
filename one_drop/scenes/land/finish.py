"""light → film. python3 finish.py light.npy [04_land]   takes off some of the air's own light (as 'dehaze' does), lets the shadows lean to violet and the lights to gold, then the common film look. light_z.npy (distances) is read from beside it"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop')
from kit import *
Q=dict(veil=1.0,vc=(.74,1.0,1.42),knee=.09,far=60.,wb=(.97,1.0,1.0),sh=(1.0,.96,1.08),hi=(1.15,1.0,.62),mid=.014,gold=(1.10,.94,.60),top=.0135,near=20.);E=dict(exposure=6.8,contrast=1.9,colour=1.08)
def tone(I,z,veil,vc,knee,far,wb,sh,hi,mid,gold,top,near):
    """z = distance in metres. veil = share of the darkest place's light that is taken off (all of it air, or nearly); knee = how softly it ends; far = km after which the haze is left alone"""
    I=I.astype(np.float32);v=veil*float(np.percentile(I[...,1],1))*np.array(vc,np.float32)
    if z is not None:zz=cv2.GaussianBlur(np.where(z>0,z,3e5).astype(np.float32),(0,0),I.shape[1]/480);v=v*(1-.35*np.clip((zz/1000-near)/far,0,1))[...,None]      # near land: real blacks. far land keeps some of its air
    J=I-v;s=v*knee;J=np.where(J>0,np.sqrt(np.maximum(J,0)**2+s*s),s*np.exp(np.minimum(J/s,0)));J=J*np.array(wb,np.float32)
    l=(J@np.array([.2126,.7152,.0722],np.float32))[...,None];w=l**1.3/(l**1.3+mid**1.3);J=J*(np.array(sh,np.float32)*(1-w)+np.array(hi,np.float32)*w);b=np.clip((J[...,2:]/np.maximum(J[...,1:2],1e-6)-.36)/.22,0,1);w=l**4/(l**4+top**4)*b;w=w if z is None else w*(1-.62*np.clip((zz/1000-20)/40,0,1))[...,None];return J*(1+(np.array(gold,np.float32)-1)*w)      # mist and haze in the sun (bright, and not green) are gold; less so far away, where the air has already coloured them
def finish(I,name=None,q={},e={},z=None,**k):return develop(tone(I,z,**{**Q,**q}),name,**{**E,**e},**k)
if __name__=='__main__':
    n=sys.argv[1];zf=n.replace('.npy','_z.npy');finish(np.load(n),sys.argv[2] if len(sys.argv)>2 else 'g',z=np.load(zf) if os.path.exists(zf) else None,folder=None if len(sys.argv)>2 else os.environ.get('LAND_TMP','/tmp/claude-0/s/325160146313/scratchpad/landfix'),keep=len(sys.argv)>2)
