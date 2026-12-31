from crowd import *;from crowd import _see,_tube;from try2 import view;import time,pickle
t=time.time();q=swc(10439)[19007,:3].astype(float);zf=130.;O=[];C=Crowd();pal=ramp([(0,(.06,.035,.22)),(.3,(.20,.10,.42)),(.55,(.75,.36,.25)),(.8,(1.2,.72,.22)),(1,(1.6,1.15,.5))])
c0=skin(10439,.1)
for frac,seed in ((.01,1),(.03,2),(.01,3)):
    cam=view(q,24,288,zf,50);ap=cam.f*13;a=C.see(cam,zf,ap,12,500)
    ids,inv=np.unique(a['b'],return_inverse=True);rg=np.random.default_rng(seed);B=np.exp(rg.normal(0,1.,len(ids)))*(rg.random(len(ids))<frac);B[ids==10439]=0;par=a['par']
    dz=a['z']-zf;keep=(B[inv]>0)&(dz>-60);s=np.where(keep,np.clip(np.abs(a['blur'])/cam.f*a['z']/3,.08,1.2),0)
    X,N,A,J,R=_tube(a['P'].astype(np.float64),a['r'].astype(np.float64),par,s.astype(np.float64),1);print('patches',len(X),(B>0).sum(),time.time()-t)
    r=np.r_[R,c0['r']];heat=np.clip(np.log(r/.1)/np.log(4/.1),0,1);e=np.r_[.25*B[inv[J]],np.full(len(c0['P']),1.2)]*(.25+heat)
    S=dict(P=np.r_[X,c0['P']],N=np.r_[N,c0['N']],a=np.r_[A,c0['a']],r=r,heat=(heat*255).astype(np.uint8),emi=e.astype(np.float32));X=S['P']
    i=rg.choice(len(X),min(300000,len(X)));lo,hi=q-150,q+150;G=lightgrid(X[i],pal[S['heat'][i]]*(S['emi'][i]*S['a'][i])[:,None]*len(X)/len(i)*.02,lo,hi,5.)
    I,al,n=look(cam,S,G,pal,zf,ap,far=600,scale=.5,rim=.25,mu=.5,deep=90);print(time.time()-t,n,I.max(),np.percentile(I,[50,99]));O.append(develop(I,None,exposure=1))
cv2.imwrite(D+'/try/s.jpg',np.vstack(O)[...,::-1])
