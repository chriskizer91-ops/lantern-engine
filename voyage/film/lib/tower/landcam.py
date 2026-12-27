"""the camera of g2, turned into the measure of Aethermoor's own page, so that the page can draw the land behind the rail.  python3 lib/tower/landcam.py  -> lib/tower/g2cam.json, read by shots/g2.land.js"""
import sys,json,math;sys.path.insert(0,__file__.rsplit('/',1)[0])
import numpy as np,shots
TURN=22.   # where the ship's own compass (bow 180) reads more than the page's
sh=shots.G2();T=np.arange(-.1,5.4,1/96);R=[]
for t in T:
    c=np.asarray(sh.cam(t),float);e,x,y,z=c[:3],c[3:6],c[6:9],c[9:12];pitch=math.asin(z[1]);a=math.degrees(math.atan2(z[0],-z[2]))-TURN;r0=np.cross(z,(0,1,0));r0/=np.linalg.norm(r0);roll=math.atan2(np.dot(x,np.cross(r0,z)),np.dot(x,r0))
    k=math.radians(TURN);ex=e[0]*math.cos(k)+e[2]*math.sin(k);ez=-e[0]*math.sin(k)+e[2]*math.cos(k)
    R.append([ex,e[1],ez,-math.radians(a),pitch,roll,math.degrees(2*math.atan(c[12]*816/1920))])
json.dump(dict(t0=float(T[0]),dt=1/96,rows=np.round(R,6).tolist()),open(__file__.rsplit('/',1)[0]+'/g2cam.json','w'));print(len(R),R[10])
