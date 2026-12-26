import json,numpy as np,collections,sys
d='/home/user/lantern-engine/terror/places/ready/tower/'
J=json.load(open(d+'scene.json'));G=collections.defaultdict(lambda:[0,0,0,np.full(3,1e9),np.full(3,-1e9)])
rows=[]
for o in J['objs']:
    v=np.fromfile(d+f"m{o['id']}.3p",np.float32).reshape(-1,3)
    mw=np.array(o['mw']).reshape(4,4).T
    if o['inst']:
        im=np.fromfile(d+f"m{o['id']}.im",np.float32).reshape(-1,4,4).transpose(0,2,1)
        lo,hi=v.min(0),v.max(0);c=np.array([[x,y,z,1] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])])
        P=np.einsum('ij,njk,mk->nmi',mw,im,c)[...,:3].reshape(-1,3)
    else:P=(np.c_[v,np.ones(len(v))]@mw.T)[:,:3]
    lo,hi=P.min(0),P.max(0);rows.append((o,lo,hi))
    k=o.get('path','').split('<')
    # group name: second from top
    top='/'.join(k[-3:][::-1][:3])
    g=G[top];g[0]+=1;g[1]+=o['tris']*(o['inst'] or 1);g[2]+=o['tris'];g[3]=np.minimum(g[3],lo);g[4]=np.maximum(g[4],hi)
for k,g in sorted(G.items(),key=lambda x:-x[1][1]):print(k,'| meshes',g[0],'tris drawn',g[1],'unique',g[2],'lo',g[3].round(1),'hi',g[4].round(1))
print('total',sum(g[0] for g in G.values()),sum(g[1] for g in G.values()),sum(g[2] for g in G.values()))
