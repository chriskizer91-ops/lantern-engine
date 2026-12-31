from lens import *;from cells import *;import time,knots as K;from try2 import view
from inside import inside
q=swc(10439)[19007,:3].astype(float);o=inside(10439,q-12,q+12,name='test');c=skin(10439,.08,box=(q-12,q+12))
pal=ramp([(0,(.10,.05,.28)),(.35,(.28,.12,.50)),(.6,(.85,.42,.25)),(.8,(1.2,.72,.22)),(1,(1.6,1.15,.5))])
e=o['e'].astype(np.float32);d=np.clip((215-e)/150,0,1);w=o['w']/255.
n=len(e);m=len(c['P'])
heat=np.clip(.62+.38*d**1.2,0,1)
S=dict(P=np.r_[o['P'],c['P']],N=np.r_[np.zeros((n,3),np.int8),c['N']],a=np.r_[np.full(n,.064**3,np.float32)*w,c['a']].astype(np.float32),r=np.r_[np.full(n,.55),np.full(m,.03)].astype(np.float32),heat=(np.r_[heat,np.full(m,.6)]*255).astype(np.uint8),emi=np.r_[.05+1.6*d**2.2,np.full(m,.5)].astype(np.float32))
i=np.random.default_rng(0).choice(n,100000);G=lightgrid(o['P'][i],pal[S['heat'][i]]*S['emi'][i,None]*.064**3*n/1e5*.05,q-14,q+14,1.)
O=[]
for dist,fov in((60,40),(180,55)):
    cam=view(q,24,288,dist,fov);t=time.time();I,al,_=look(cam,S,G,pal,dist-1,cam.f*dist*.1,rim=.25,mu=.35);print(time.time()-t,I.max(),np.percentile(I,[50,99]));O.append(develop(I,None,exposure=1))
cv2.imwrite(D+'/try/s.jpg',np.vstack(O)[...,::-1])
