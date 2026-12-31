import sys,cv2,look11 as K,draw11 as d,numpy as np;from kit import develop
kw=dict(a.split('=') for a in sys.argv[2:]);cam=d.camera(1920);bg=np.load(d.D+'/../../out/11_superclusters.npy').astype(np.float32);old=None;d.fog=lambda z,far=.3,p=1.5:np.ones_like(z);o=[];import glob
z=np.load(sorted(glob.glob(d.D+'/f11_s_1.55_0.55_0.17*'))[0]);QQ=np.percentile(z['s'][...,1],99);k0=dict(fs='5');P0=lambda a,v:float(k0.get(a,v));BG=np.maximum(bg-d.paint(cam,K.foreground(cam,P0),pw=1.9,smin=2.,sharp=.5,seed=6)/QQ*.045,0)
for f in sys.argv[1].split(','):
    k=dict(kw,fs=f);P=lambda a,v:float(k.get(a,v));F=K.foreground(cam,P);n=d.paint(cam,F,pw=P('fw',1.9),smin=2.,sharp=.5,seed=int(f)+1);q=develop(BG+n/QQ*P('kn',.045),None,contrast=1.16,colour=1.2)[::2,::2,::-1].copy();cv2.putText(q,f,(8,24),0,.8,(0,255,0),1);o.append(q)
cv2.imwrite(d.D+'/ref/seeds.png',np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]))
