import sys;sys.argv=['x']
from maps import *
V=np.load(D+'g19_vis.npy').astype(np.float32);la,lo=grid(0,H);S=np.stack([sample(v,la,lo,0*la,-75.)[0] for v in V]);n=ll(la,lo);mu=(n@SUN);vz=vza(la,lo,-75.);bm=np.load(mp('map_bm'));sea=(bm[...,2]>bm[...,0]*1.8)&(bm[...,0]<40)
for hz,alb in((.09,.25),(.04,.1),(.03,.05)):
    A=air.build([640.,470.,865.],haze=hz,alb=alb);h,w=360,720;l1=90-(np.arange(h)+.5)*.5;l2=-180+(np.arange(w)+.5)*.5;P,T=seen(ll(np.repeat(l1,w),np.tile(l2,h)),satpos(-75.),SUN,HS[:2],A);P=P.reshape(h,w,2,3)[:,:,0];T=T.reshape(h,w,2,3)[:,:,0];p=cv2.resize(P,(W,H));t=cv2.resize(T,(W,H));print('haze',hz,'alb',alb)
    for v0,v1 in((0,40),(40,60),(60,70),(70,76),(76,81)):
        for m0,m1 in((.02,.1),(.1,.3),(.3,.6),(.6,1)):
            k=sea&(vz>=v0)&(vz<v1)&(mu>=m0)&(mu<m1)
            if k.sum()>2000:print(v0,m0,k.sum(),'measured/air at the darkest 1%, 5%:',[tuple(np.percentile(S[c][k]/p[...,c][k],[1,5]).round(2)) for c in(1,0,2)],'air',[round(float(p[...,c][k].mean()),4) for c in(1,0,2)],'T',[round(float(t[...,c][k].mean()),2) for c in(1,0,2)])
