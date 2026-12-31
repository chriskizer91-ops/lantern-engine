"""true-scale check, by calculation from the downloaded map"""
from cam import *
import math
print('frame at the sharp plane: %.1f x %.1f µm; one pixel = %.4f µm; height fov %.1f deg'%(2*ZF*math.tan(math.radians(FOV/2)),2*ZF*math.tan(math.radians(FOV/2))*H/W,ZF/CAM.f,2*math.degrees(math.atan(H/2/CAM.f))))
print('camera to knot %.1f µm; eye (fly map µm) %s ; looks along %s'%(np.linalg.norm(HUB-CAM.eye),CAM.eye.round(1),CAM.R[2].round(3)))
print('blur radius px at +-1, +-5, +20, +100 µm',[round(abs(AP*(1/ZF-1/(ZF+d))),2) for d in(1,-1,5,-5,20,100)],'opening half width µm',AP/CAM.f)
c=skins(MAIN,.055);P=c['P'];S=swc(MAIN);t=pd.read_pickle(D+'/table.pkl').set_index('bodyId');so=np.array(t.somaLocation[MAIN])*.008
print('main cell',MAIN,t.type[MAIN],t.superclass[MAIN],t.somaSide[MAIN],'extent µm',(P.max(0)-P.min(0)).round(),'cable µm',np.linalg.norm(S[S[:,4]>=0,:3]-S[S[S[:,4]>=0,4].astype(int),:3],axis=1).sum().round(),'skin µm2',round(float(c['a'].sum())))
m=np.linalg.norm(P-so,axis=1)<9;q=P[m]@CAM.R.T;print('body of the main cell, width x height as seen µm',(np.percentile(q,99.5,axis=0)-np.percentile(q,.5,axis=0)).round(1),'at px',[float(np.ravel(v)[0].round(1)) for v in CAM.see(so[None])])
import knots as K
par=S[:,4].astype(int);P2=S[:,:3].astype(float);st,nb,el,dn,tot=K.prep(P2,par)
A=K.leave(P2,S[:,3].astype(float),par,st,nb,el,dn,tot,584,18.,45.)
print('arms at 18 µm from the knot: angle in picture, true thickness µm');[print('  %.0f deg  %.1f µm'%(np.degrees(np.arctan2(a[:3]@CAM.R[1],a[:3]@CAM.R[0]))%360,2*a[3])) for a in A]
z=np.load(OUTD+'/crowd.npz');rg=np.random.default_rng(4);n=len(z['ids']);rg.normal(-.2,.9,n);print('crowd lit',(rg.random(n)<.6).sum(),'of',n,'chosen; cells whose skeleton was fetched and lies in view',len(pd.read_pickle(SEEN)),'; cells of the whole map',len(t))
d=ann();P=np.stack(d[d.somaLocation.notna()].somaLocation.values)*.008;x,y,zz=CAM.see(P);print('cell bodies truly inside the view cone up to 400 µm deep:',((zz>10)&(zz<ZF+200)&(x>0)&(x<W)&(y>0)&(y<H)).sum())
