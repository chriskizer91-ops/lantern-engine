from prep import *
import glob
X,Y,R=[float(a) for a in sys.argv[1:4]]
for f in glob.glob(OUTD+'/*.npz'):
    z=np.load(f);P=z['P'];x,y,d=CAM.see(P);m=np.hypot(x-X,y-Y)<R
    if 'crowd' in f:
        for i in np.unique(z['cell'][m]):q=m&(z['cell']==i);print('crowd',i,z['ids'][i],q.sum(),d[q].mean().round(1),z['r'][q].mean().round(2),z['den'][q].max())
    elif m.any():print(os.path.basename(f),m.sum(),d[m].mean().round(1),z['r'][m].mean().round(2))
