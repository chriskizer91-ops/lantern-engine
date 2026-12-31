import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop/scenes/brain')
from get import *
A='https://storage.googleapis.com/storage/v1/b/flyem-male-cns/o'
def pages(pre):
    o=[];t=None
    while 1:
        q=dict(prefix=pre,maxResults=5000,fields='nextPageToken,items(name,size)');
        if t:q['pageToken']=t
        r=S.get(A,params=q,timeout=60).json();o+=[(i['name'],int(i['size'])) for i in r.get('items',[])];t=r.get('nextPageToken')
        if not t:return o
P='v0.9/segmentation/skeletons-malecns/skeletons-swc/';L=sum(many(pages,[P+str(k) for k in range(10,100)],24),[]);L+=[ (n,s) for k in range(1,10) for n,s in []]
s={int(n.split('/')[-1][:-4]):z for n,z in L if n.endswith('.swc')};print('swc',len(s),sum(s.values())/1e9)
P='v0.9/segmentation/meshes-malecns/single-res-meshes/';L=sum(many(pages,[P+str(k) for k in range(10,100)],24),[]);m={int(n.split('/')[-1][:-7]):z for n,z in L if n.endswith('.ngmesh')};print('mesh',len(m),sum(m.values())/1e9)
d=ann();d['swc']=d.bodyId.map(s);d['mesh']=d.bodyId.map(m);d=d[['bodyId','type','instance','superclass','class','somaSide','rootSide','somaLocation','swc','mesh']];d.to_pickle(D+'/table.pkl');print(d.swc.describe(),d.swc.isna().sum(),d.mesh.isna().sum())
x=d[d.somaLocation.notna()];p=np.stack(x.somaLocation.values)*.008;print(p.min(0),p.max(0))
for sc in ('ol_intrinsic','visual_projection','cb_intrinsic'):
    for sd in 'LR':q=p[(x.superclass==sc)&(x.somaSide==sd)];print(sc,sd,len(q),np.percentile(q,[2,50,98],axis=0).round())
