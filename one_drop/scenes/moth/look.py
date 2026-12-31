import sys;sys.path[:0]=['/home/user/lantern-engine/one_drop'];from kit import *
SC='/tmp/claude-0/s/325160146313/scratchpad/moth'
n=sys.argv[1];k={x.split('=')[0]:float(x.split('=')[1]) for x in sys.argv[2:]};I=exr(f'{DATA}/moth/r/{n}.exr');h,w=I.shape[:2];print(I.mean(),np.percentile(I,[1,50,99]).round(3))
if w<1900:k.setdefault('bloom',0.);k.setdefault('grain',0.)
o=develop(I,n,folder=SC,keep=False,**k)
