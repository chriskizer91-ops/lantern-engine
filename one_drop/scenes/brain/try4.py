from crowd import *;from crowd import _see,_tube;from try2 import view;import time
import sys
t=time.time();q=swc(10439)[19007,:3].astype(float);cam=view(q,24,288,130,50);zf=130.;ap=cam.f*13
C=Crowd();a=C.see(cam,zf,ap,12,600);print(len(a['P']),len(np.unique(a['b'])),time.time()-t)
# simple first look: everything, brightness by chance
ids,inv=np.unique(a['b'],return_inverse=True);rg=np.random.default_rng(5);B=np.exp(rg.normal(0,1.1,len(ids)))*(rg.random(len(ids))<.35);par=a['par'];l=np.where(par>=0,np.linalg.norm(a['P']-a['P'][np.maximum(par,0)],axis=1),0)
dz=a['z']-zf;keep=(B[inv]>0)&(dz>-15);s=np.where(keep,np.clip(np.abs(a['blur'])/cam.f*a['z']/3,.12,1.2),0)
X,N,A,J,R=_tube(a['P'].astype(np.float64),a['r'].astype(np.float64),par,s.astype(np.float64),1);print('patches',len(X),time.time()-t)
heat=np.clip(np.log(R/.1)/np.log(4/.1),0,1);pal=ramp([(0,(.10,.05,.28)),(.35,(.28,.12,.50)),(.6,(.85,.42,.25)),(.8,(1.2,.72,.22)),(1,(1.6,1.15,.5))])
S=dict(P=X,N=N,a=A,r=R,heat=(heat*255).astype(np.uint8),emi=(.1*B[inv[J]]*(.3+heat)).astype(np.float32))
i=rg.choice(len(X),min(300000,len(X)));lo,hi=X[i].min(0),X[i].max(0);print(lo,hi);G=lightgrid(X[i],pal[S['heat'][i]]*(S['emi'][i]*A[i])[:,None]*len(X)/len(i)*.02,lo,hi,5.)
I,al,n=look(cam,S,G,pal,zf,ap,far=600,scale=.5,rim=.25,mu=.5,deep=90);print(time.time()-t,n,I.max(),np.percentile(I,[50,99]));develop(I,'t4',exposure=1,keep=False,folder=D+'/try')
