"""measure where the threads leave the knot in the picture and write match.json. python3 match.py HALO VIEW ROLL NV WIDE"""
import sys,json,numpy as np;from scipy.signal import find_peaks;from draw12 import *
h,v,roll,nv,wide=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]);fov=50.
cam=camera(h,v,roll,1920,wide=wide,fov=fov,nv=nv);I=json.load(open(f'{D}/{NAME}.json'));L=I['L'];x=np.load(f'{D}/{NAME}_pos.npy',mmap_mode='r');rho=np.load(f'{D}/{NAME}_rho.npy',mmap_mode='r');d=np.asarray(x[::2])-cam.c.astype(np.float32);d-=L*np.round(d/L);r=np.asarray(rho[::2]);k=(np.abs(d)<80).all(1)&(r>4);d,r=d[k],r[k];q=d@cam.R.T.astype(np.float32);R=np.hypot(q[:,0],q[:,1]);w=np.clip(r,0,60)**.5*np.exp(-.5*(q[:,2]/38)**2);A=np.degrees(np.arctan2(q[:,1],q[:,0]))%360
re=[6,12,20,31,45];P=np.zeros(120);n=0
for a,b in zip(re[:-1],re[1:]):
    m=(R>=a)&(R<b);p=np.bincount((A[m]/3).astype(int),w[m],120);p/=p.mean();P+=np.clip(p,0,4);n+=1
P/=n;g=np.exp(-.5*(np.arange(-6,7)/1.7)**2);g/=g.sum();S=np.convolve(np.r_[P[-6:],P,P[:6]],g,'valid');pk,pr=find_peaks(np.r_[S,S],prominence=.12);pk=np.unique(pk%120);o=pk[np.argsort(-S[pk])]
print([(int(a*3+1.5),round(float(S[a]),2)) for a in o[:10]]);W5=[20,95,160,235,310];T=[]
for t in W5:
    c=[(S[a]-.012*abs((a*3+1.5-t+180)%360-180),a) for a in pk if abs((a*3+1.5-t+180)%360-180)<32];T.append(None if not c else max(c)[1]*3+1.5)
print('threads',T)
def reach(t):
    """how far (pixels) the thread stays brighter than its surroundings"""
    dA=np.abs((A-t+180)%360-180);out=0
    for a in np.arange(6,90,4.):
        m=(R>=a)&(R<a+4);i=w[m&(dA<9)].sum()/18;e=w[m].sum()/360
        if i<1.15*e:break
        out=a+4
    return out
f=cam.f/cam.d;H=np.load(f'{D}/{NAME}_halos.npz')
json.dump(dict(what="12_cosmic_web: the bright knot and the threads that leave it. angles in degrees, anticlockwise from the right, as seen in the picture",picture_px=[1920,804],knot_px=[960.0,402.0],knot_radius_px=round(2.6*f,1),threads_deg=[None if t is None else float(t) for t in T],threads_strength=[None if t is None else round(float(S[int(t//3)]),2) for t in T],threads_length_px=[None if t is None else round(float(reach(t)*f)) for t in T],wanted_deg=W5,px_per_Mpc=round(f,3),frame_million_light_years=round(wide*3.26156),fov_deg=fov,view=dict(halo=h,view=v,roll=roll,nv=nv,wide_Mpc=wide),knot_mass_suns=float(H['M'][h])),open(HERE+'/match.json','w'),indent=1);print(open(HERE+'/match.json').read())
