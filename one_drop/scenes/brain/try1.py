from lens import *;from cells import *;import time
c=skin(10016,.1);P=c['P'];m=P.mean(0);r=c['r']
heat=np.clip(np.log(r/.15)/np.log(4/.15),0,1);S=dict(P=P,N=c['N'],a=c['a'],r=r,heat=(heat*255).astype(np.uint8),emi=(.05+.9*heat**2).astype(np.float32))
pal=ramp([(0,(.10,.05,.28)),(.35,(.28,.12,.50)),(.6,(.85,.42,.25)),(.8,(1.2,.72,.22)),(1,(1.6,1.15,.5))])
i=np.random.default_rng(0).choice(len(P),200000);G=lightgrid(P[i],pal[S['heat'][i]]*S['emi'][i,None]*c['a'][0]*len(P)/2e5*.02,P.min(0)-10,P.max(0)+10,3.)
u,s,vt=np.linalg.svd(P[::97]-m,full_matrices=False)
for k,(cen,dist,fov) in enumerate([(m,230,50),(P[r.argmax()],60,50)]):
    cam=Cam(cen+vt[2]*dist,cen,vt[1],fov);t=time.time();I,al,n=look(cam,S,G,pal,dist,1920/2/np.tan(np.radians(fov/2))*dist*.1,scale=1,rim=.25,mu=.35);print(time.time()-t,n,I.max(),np.percentile(I,99));develop(I,f't1_{k}',exposure=0.6,keep=False,folder=D+'/try')
