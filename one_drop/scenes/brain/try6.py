from crowd import *;from crowd import _tube;from try2 import view;import time
MAIN=10206;q=swc(MAIN)[584,:3].astype(float);zf=135.;cam=view(q,19,288,zf,52);ap=cam.f*12;C=Crowd();t=time.time();a=C.see(cam,zf,ap,12,520);print(cam.R.round(2).tolist(),cam.eye)
ids,inv=np.unique(a['b'],return_inverse=True);ty=C.t.type.reindex(ids).fillna('').values;sc=C.t.superclass.reindex(ids).fillna('').values;par=a['par'];l=np.where(par>=0,np.linalg.norm(a['P']-a['P'][np.maximum(par,0)],axis=1),0);dz=a['z']-zf
near=np.bincount(inv,l*(np.abs(dz)<12));big=np.bincount(inv,l*(np.abs(dz)<25)*(a['r']>.7));back=np.bincount(inv,l*(dz>25));front=np.bincount(inv,l*(dz<-20));L=pd.DataFrame(dict(b=ids,ty=ty,sc=sc,near=near,big=big,back=back,front=front));L.to_pickle(D+'/seen.pkl')
print(L.nlargest(40,'big').round().to_string());print(L.nlargest(25,'near').round().to_string());print(L[L.near>30].ty.value_counts().head(30));print(L[L.back>100].ty.value_counts().head(30))
