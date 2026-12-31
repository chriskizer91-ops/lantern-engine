from scene import *
t=time.time();sc=1;zf=135.;cam=view(q,19,288,zf,52);ap=cam.f*13;o=inside(MAIN,q-90,q+90)
rg=np.random.default_rng(4);n=len(o['P']);e=o['e'].astype(np.float32);d=np.clip((212-e)/160,0,1);w=o['w']/255.
P=o['P']+(rg.random((n,3)).astype(np.float32)-.5)*.064
S0=swc(MAIN);ds,j=cKDTree(S0[:,:3]).query(P,workers=2);r=S0[j,3];heat=np.clip(np.log(np.maximum(r,.1)/.1)/np.log(4/.1),0,1)
print('e',np.percentile(e,[1,5,25,50,75,95]),time.time()-t)
I0=dict(P=P,N=np.zeros((n,3),np.int8),a=(.064**3*w).astype(np.float32),r=np.full(n,.55,np.float32),heat=((.25+.6*heat+.25*(d-.35)).clip(0,1)*255).astype(np.uint8),emi=((.05+2.2*d**2.4)*(.25+heat)).astype(np.float32))
c=skins(MAIN,.07);h=np.clip(np.log(c['r']/.1)/np.log(4/.1),0,1);thin=np.clip(1-(c['r']-.12)/.2,0,1);c['heat']=((.2+.55*h)*255).astype(np.uint8);c['emi']=(.25+.4*h).astype(np.float32);c['r']=np.minimum(c['r'],.25)*thin+.04*(1-thin)
S=pack([I0,c]);X=S['P'];i=rg.choice(len(X),300000);G=lightgrid(X[i],PAL[S['heat'][i]]*(S['emi'][i]*S['a'][i])[:,None]*len(X)/len(i)*.02,q-90,q+90,2.)
for k,(dd,f) in enumerate([(135,52),(50,52)]):
    cam=view(q,19,288,dd,f);I,al,_=look(cam,S,G,PAL,dd,cam.f*13*dd/135,far=520,scale=sc,rim=.3,mu=.5,deep=90,veil=.3);print(time.time()-t,I.max(),np.percentile(I,[50,99]));develop(I,f't8_{k}',exposure=.6,keep=False,folder=D+'/try')
