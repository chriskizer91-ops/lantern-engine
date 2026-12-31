"""the last step for both stills, from the light saved by the last full pic05.py / pic06.py (a touch of lens sharpness, then the film look).  python3 finish.py"""
import sys;sys.path[:0]=['/home/user/lantern-engine/one_drop']
from kit import *
def crisp(I,a,s=.9):r=np.sqrt(np.maximum(I,0));return np.maximum(r+a*(r-cv2.GaussianBlur(r,(0,0),s)),0)**2
pick=lambda n:np.load(next(p for p in(f'{DATA}/earthscene/last{n}.npz',f'{DATA}/earthscene/final{n}.npz') if os.path.exists(p)))      # last = drawn just now, final = the approved ones
z=pick('05');assert z['day'].shape==(H,W,3)
develop(crisp(z['day']+z['night']+z['city'],.25),'05_earth',2.3,1.45,1.12)
z=pick('06')['I'];assert z.shape==(H,W,3)
develop(crisp(z,.35),'06_moon',2.5,1.45,1.12)
