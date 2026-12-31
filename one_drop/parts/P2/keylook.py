"""P2: a key picture with the mist of its moment in front, to judge it.   python3 keylook.py out.jpg file.npz …"""
import sys,numpy as np,cv2;import wood,way,film
wood.start()
for f in sys.argv[2:]:
    T=float(f.split('/')[-1].split('_')[0].split('.')[0])/100;q=np.load(f);I,z,zf=[q[k].astype(np.float32) for k in('I','z','zf')];K=way.at(T);b,wd,col=wood.cond(T);M=wood.mist(K,b,wd,col)
    if 'crop' in q:
        x,y,W,H=q['crop'];h,w=z.shape;Z=np.full((H,W),50,np.float32);Z[y:y+h,x:x+w]=zf;m=wood.lay(Z,M)[y:y+h,x:x+w]
    else:m=wood.lay(np.maximum(zf,.5),M)
    J=I*m[...,3:]+m[...,:3];cv2.imwrite(f[:-4]+'.png',film.look(J,**wood.look_of(T))[...,::-1])
