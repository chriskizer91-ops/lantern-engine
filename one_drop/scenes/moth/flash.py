"""the sun's sparks in the dew, spread by the lens into soft discs"""
import numpy as np,sys;sys.path[:0]=['/home/user/lantern-engine/one_drop'];from kit import *
from scipy.special import expit
def add(I,f,gain=1.,seed=3):
    z=np.load(f);h,w=I.shape[:2];c=Cam(z['cam'],z['cam']+z['look'],(0,0,1),float(z['fov']),w,h);x,y,d=c.see(z['P']);px=d/c.f;F,ap=float(z['focus']),float(z['ap']);co=2*ap*np.abs(d-F)/F/px/2;r=np.random.default_rng(seed);keep=r.random(len(x))<.62;n=0;I0=z['I']*np.exp(r.normal(-.45,.75,len(x)))[:,None]
    for X,Y,q,rad,p in zip(x[keep],y[keep],I0[keep],co[keep],px[keep]):
        s=int(rad+4);a,b=int(X),int(Y)
        if not(-s<a<w+s and -s<b<h+s):continue
        yy,xx=np.mgrid[max(0,b-s):min(h,b+s+1),max(0,a-s):min(w,a+s+1)]
        if not xx.size:continue
        t=np.hypot(xx+.5-X,yy+.5-Y);k=expit((rad-t)*2.2)*(1+.35*np.clip(t/max(rad,1),0,1)**4) if rad>1.2 else np.exp(-t*t/(2*(.62+rad*.35)**2));yf,xf=np.mgrid[-s:s+1,-s:s+1];tf=np.hypot(xf,yf);kf=(expit((rad-tf)*2.2)*(1+.35*np.clip(tf/max(rad,1),0,1)**4) if rad>1.2 else np.exp(-tf*tf/(2*(.62+rad*.35)**2))).sum();I[yy,xx]+=(k/kf)[...,None]*(q*gain/p**2);n+=1
    print('sparks drawn',n,'blur radius px',np.percentile(co,[5,50,95]).round(1) if len(co) else '');return I
