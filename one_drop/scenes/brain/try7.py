from scene import *
sc=.5;zf=135.;cam=view(q,19,288,zf,52);ap=cam.f*13;C=Crowd();t=time.time();a=C.see(cam,zf,ap,12,520);L=pd.read_pickle(D+'/seen.pkl')
rg=np.random.default_rng(4);big=L[L.ty.str.fullmatch(BIG)&(L.b!=MAIN)].b.values;Z=[];print(len(big))
def add(c,h0,e0,k=1.):
    r=c['r'];h=np.clip(np.log(r/.1)/np.log(4/.1),0,1);c['heat']=(np.clip(h0+h*k,0,1)*255).astype(np.uint8);c['emi']=(e0*(.12+h)).astype(np.float32);Z.append(c)
add(skins(MAIN,.09),0.,1.2)
for b in big:add(skins(int(b),.14),-.25,.45)
ids,inv=np.unique(a['b'],return_inverse=True);B=np.exp(rg.normal(0,.8,len(ids)))*(rg.random(len(ids))<.02);B[np.isin(ids,np.r_[big,MAIN])]=0;s=np.where(B[inv]>0,np.clip(np.abs(a['blur'])/cam.f*a['z']/3,.08,1.2),0);print('fine cells',(B>0).sum())
X,N,A,J,R=tube(a['P'].astype(np.float64),a['r'].astype(np.float64),a['par'],s.astype(np.float64),1);c=dict(P=X,N=N,a=A,r=R);add(c,-.1,1.);c['emi']*=.4*B[inv[J]]
S=pack(Z);X=S['P'];print('patches',len(X)/1e6,time.time()-t)
i=rg.choice(len(X),min(400000,len(X)));G=lightgrid(X[i],PAL[S['heat'][i]]*(S['emi'][i]*S['a'][i])[:,None]*len(X)/len(i)*.02,q-150,q+150,5.)
I,al,n=look(cam,S,G,PAL,zf,ap,far=520,scale=sc,rim=.25,mu=.5,deep=90);print(time.time()-t,n,I.max(),np.percentile(I,[50,99]));develop(I,'t7',exposure=1,keep=False,folder=D+'/try')
