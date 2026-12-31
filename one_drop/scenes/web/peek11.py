import sys,numpy as np,cv2;sys.path.insert(0,'../..');from kit import *
z=np.load('../../data/web/real.npz');p=z['p'].astype(float);m=unit(np.array(F['m31']));d=float(sys.argv[1]);fov=float(sys.argv[2]);W_,H_=1920,804
up0=unit(np.cross(np.cross(m,[0,0,1.]),m));side=np.cross(up0,m);out=[]
C=dict(Virgo=(187.7,12.4,16.5),Fornax=(54.6,-35.5,20),Centaurus=(192.2,-41.3,42),Perseus=(49.95,41.5,68.7),Coma=(194.95,27.98,95),Norma=(243.6,-60.9,62),Hydra=(159.2,-27.5,52),A262=(28.2,36.1,65.5),Hercules=(241.3,17.7,142),Shapley=(202,-31.5,195),Ophiuchus=(258.1,-23.4,115),A1367=(176.1,19.9,91),A2199=(247.2,39.5,126),Pegasus=(350.1,8.2,50),N507=(20.8,33.3,63),A2634=(354.6,27,123),PavoII=(281.5,-63,58),A194=(21.5,-1.4,70),A400=(44.4,6,96))
for roll in [float(a) for a in sys.argv[3:]]:
    up=up0*np.cos(np.radians(roll))+side*np.sin(np.radians(roll));cam=Cam(m*d,[0,0,0],up,fov);x,y,q=cam.see(p);k=(q>5)&z['main']&(z['MK']<-22.5);I=np.zeros((H,W,3));b=np.clip(10**(-.4*(z['MK'][k]+24.)),.1,4)*np.exp(-np.maximum(q[k]/d-1,0)**2/.8);splat(I,x[k],y[k],b[:,None]*np.array([1,.8,.55]),1.1);o=np.clip(255*(1-np.exp(-I*4)),0,255).astype(np.uint8)[...,::-1].copy()
    for n,(ra,de,dd) in C.items():
        v=dd*np.array([np.cos(np.radians(de))*np.cos(np.radians(ra)),np.cos(np.radians(de))*np.sin(np.radians(ra)),np.sin(np.radians(de))]);X,Y,Q=cam.see(v[None]);
        if Q[0]>0:cv2.putText(o,f'{n} {Q[0]:.0f}',(int(X[0])+8,int(Y[0])),0,.5,(0,255,120),1)
    cv2.circle(o,(960,402),9,(255,200,0),1);cv2.putText(o,f'roll {roll} width {2*d*np.tan(np.radians(fov/2))*3.2616:.0f} Mly',(10,25),0,.7,(255,255,255),1);out.append(o[::2,::2])
cv2.imwrite('../../data/web/ref/peek11.jpg',np.vstack([np.hstack(out[i:i+2]) for i in range(0,len(out)//2*2,2)]))
