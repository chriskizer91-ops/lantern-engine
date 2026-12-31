"""quick look: python3 look2.py NAME [exposure= contrast= colour= …]  adds the sparks, turns the mirrored picture round and develops to scratch"""
import sys;sys.path[:0]=['/home/user/lantern-engine/one_drop'];from kit import *
SC='/tmp/claude-0/s/325160146313/scratchpad/moth2';n=sys.argv[1];k={x.split('=')[0]:float(x.split('=')[1]) for x in sys.argv[2:]};I=exr(f'{DATA}/moth/r/{n}.exr').copy();h,w=I.shape[:2];g=f'{DATA}/moth/r/{n}_glints.npy'
if os.path.exists(g) and k.pop('sparks',1.):I=I+cv2.resize(np.load(g),(w,h),interpolation=cv2.INTER_AREA)
I=I[:,::-1].copy();k.setdefault('exposure',.70);k.setdefault('contrast',1.42);k.setdefault('colour',1.25);print(np.percentile(I,[1,50,99]).round(4))
if w<1900:k.setdefault('bloom',.05);k.setdefault('grain',0.)
develop(I,n,folder=SC,keep=False,**k)
