"""python3 draw12.py HALO VIEW ROLL NAME [width_px] [smax]   →  data/web/NAME_cube.npy: light split by depth and by density (graded afterwards by grade12.py)"""
import sys,json,time,numpy as np;from lib import *;from seek import views
from kit import Cam
NAME='web384'
def camera(h,v,roll,w=1920,D_=None,wide=500.,fov=50.,off=(0,0),name=NAME,nv=300):
    H=np.load(f'{D}/{name}_halos.npz');z,X,Y=views(nv);z,X,Y=z[v],X[v],Y[v];a=np.radians(roll);x=X*np.cos(a)-Y*np.sin(a);y=X*np.sin(a)+Y*np.cos(a);c=H['p'][h].astype(float);d=wide/2/np.tan(np.radians(fov)/2);cam=Cam(c-z*d,c,y,fov,w,int(round(w*804/1920)));cam.d=d;cam.c=c;return cam
ZED=np.array([.30,.45,.58,.68,.76,.83,.88,.92,.96,1.0,1.04,1.08,1.13,1.2,1.3,1.5,1.9])
B0,DB,NB=np.log(.3),1.1,7
def cube(cam,name=NAME,px=1.1,smax=3,zed=None,img=3):
    I=json.load(open(f'{D}/{name}.json'));x=np.load(f'{D}/{name}_pos.npy');r=np.log(np.maximum(np.load(f'{D}/{name}_rho.npy'),.02)).astype(np.float32);zed=(ZED*cam.d if zed is None else zed).astype(np.float32);nl=len(zed)-1;o=np.zeros((nl,NB,cam.h,cam.w),np.float32);C=np.r_[cam.eye,cam.R.ravel(),cam.f,cam.w,cam.h].astype(np.float64);t=time.time()
    W.sheet(x,r,I['N'],I['L'],C,nl,zed,NB,B0,DB,px,smax,(I['L']/I['N'])**3,o,img,None);print('drawn',time.time()-t,flush=True);return o      # Mpc of average-density depth
if __name__=='__main__':
    a=sys.argv;cam=camera(int(a[1]),int(a[2]),float(a[3]),int(a[5]) if len(a)>5 else 960,nv=int(a[7]) if len(a)>7 else 300);o=cube(cam,smax=int(a[6]) if len(a)>6 else 2);np.save(f'{D}/{a[4]}_cube.npy',o.astype(np.float16));print(o.shape,o.sum((2,3)).round(0))
