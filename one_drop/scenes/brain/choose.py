"""which cells and cell bodies does the camera see, and which do we light"""
from cam import *;import em
C=Crowd();a=C.see(CAM,ZF,AP,12,ZF+400,30);ids,inv=np.unique(a['b'],return_inverse=True);par=a['par'];l=np.where(par>=0,np.linalg.norm(a['P']-a['P'][np.maximum(par,0)],axis=1),0);dz=a['z']-ZF
L=pd.DataFrame(dict(b=ids,ty=C.t.type.reindex(ids).fillna('').values,near=np.bincount(inv,l*(np.abs(dz)<12)),big=np.bincount(inv,l*(np.abs(dz)<25)*(a['r']>.7)),back=np.bincount(inv,l*(dz>25))));L.to_pickle(SEEN);C=a=None;say('cells in view',len(L))
if len(sys.argv)>1:sys.exit()
d=ann();d=d[d.somaLocation.notna()];P=np.stack(d.somaLocation.values)*.008;x,y,z=CAM.see(P);k=(z>60)&(z<420)&(x>-60)&(x<W+60)&(y>-60)&(y<H+60);d=d[k].assign(x=x[k].round(),y=y[k].round(),dz=(z[k]-ZF).round(1),loc=list(P[k]));t=pd.read_pickle(D+'/table.pkl').set_index('bodyId');d['mb']=d.bodyId.map(t.mesh)/1e6
a=d[(d.x>1080)&(d.x<1750)&(d.dz>-16)&(d.dz<45)&(d.mb<6)];far=d[(d.x>1500)&(d.dz>40)&(d.dz<200)&(d.mb<8)];f=d[(d.dz<-18)&(d.mb<5)];VSB=[537004,10112,11551,10403,10284,16606,15422]
print(len(a),len(far),len(f));s=pd.concat([a.sample(44,random_state=5),far.sample(20,random_state=5),f.sample(4,random_state=5),d[d.bodyId.isin(VSB)]]).drop_duplicates('bodyId');many(lambda b:(mesh(int(b)),swc(int(b))),s.bodyId.values,8);say('meshes',len(s));ok=[]
for r in s.itertuples():
    b=int(r.bodyId)
    try:skins(b,.12 if abs(r.dz)>12 else .06)
    except Exception as e:print(b,e);continue
    if abs(r.dz)<9:inside(b,r.loc-9,r.loc+9,rmin=.3,name=f'{b}_s')
    ok.append((b,r.x,r.y,r.dz))
    try:os.remove(f'{D}/mesh/{b}.ngmesh')
    except OSError:pass
np.save(D+'/somas.npy',np.array(ok));say('bodies',len(ok))
