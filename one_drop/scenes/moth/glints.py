"""the flower builder's sparks (sun in every bead of dew, round lights of far wet leaves), worked out for the moth's lens, with the moth in the way and its own few beads added.
   python3 glints.py NAME [live] [moth=.35]   after shot.py has written data/moth/r/NAME_cam.pkl → data/moth/r/NAME_glints.npy (mirrored)"""
import sys,pickle,numpy as np;H='/home/user/lantern-engine/one_drop';SN=H+'/data/moth/snap';LIVE='live' in sys.argv;FL=H+'/scenes/flower' if LIVE else SN+'/code';FD=H+'/data/flower' if LIVE else SN;name=sys.argv[1];gain=float(dict(x.split('=') for x in sys.argv if '=' in x).get('moth',.35));R=H+'/data/moth/r/'
CAM=pickle.load(open(R+name+'_cam.pkl','rb'));src=open(FL+'/glints.py').read()
def patch(a,b):
    global src
    assert src.count(a)>=1,'the flower builder changed glints.py: '+a;src=src.replace(a,b,1)
src=src.replace("H+'/scenes/flower'",repr(FL)).replace("H+'/data/flower'",repr(FD))
patch("eye=-look*dist;","look=CAM['look'];dist,high,ap,foc=CAM['dist'],CAM['high'],CAM['ap'],CAM['foc'];eye=CAM['eye'];")
patch("tree=BVHTree","V=np.concatenate([V,CAM['V']]);T=np.concatenate([T,CAM['T']+n]);tree=BVHTree")
patch("X=np.array([1.,0,0])","X=CAM['right']")
r=np.random.default_rng(6);sp=CAM['spark'];sp=sp[r.random(len(sp))<gain].copy();sp[:,3]*=np.exp(r.normal(-.35,.35,len(sp)))
patch("c=SP[:,:3]+OFF;","SP=np.concatenate([SP,MS-np.concatenate([OFF,np.zeros(MS.shape[1]-3)])]);c=SP[:,:3]+OFF;")
patch("np.save(f'{D}/r/{what}_glints.npy'","np.save(OUTF")
import types,re;sys.argv=['glints.py','drop' if CAM['high']<20 else 'flower'];exec(compile(src,FL+'/glints.py','exec'),dict(__name__='glints',CAM=CAM,MS=sp,OUTF=R+name+'_glints.npy'))
