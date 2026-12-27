"""a .glb (his airship) as a moving thing for the light painter, with its own pictures"""
import json,struct,numpy as np,cv2,math
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def read(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[20+n+8:]
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t=CT[a['componentType']];k=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0);it=np.dtype(t).itemsize*k
        if st and st!=it:x=np.stack([np.frombuffer(B,t,k,o+q*st) for q in range(a['count'])])
        else:x=np.frombuffer(B,t,a['count']*k,o).reshape(-1,k)
        if a.get('normalized'):x=x.astype(np.float32)/np.iinfo(t).max
        return x
    def M(n):
        if 'matrix' in n:return np.array(n['matrix']).reshape(4,4).T
        m=np.eye(4);x,y,z,w=n.get('rotation',(0,0,0,1));m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])@np.diag(n.get('scale',(1,1,1)));m[:3,3]=n.get('translation',(0,0,0));return m
    out=[]
    def go(i,W,path):
        n=J['nodes'][i];W=W@M(n);path=path+[n.get('name','')]
        if 'mesh' in n:
            for q in J['meshes'][n['mesh']]['primitives']:
                A=q['attributes'];p=acc(A['POSITION']).astype(np.float64);nn=acc(A['NORMAL']).astype(np.float64) if 'NORMAL' in A else np.zeros_like(p);u=acc(A['TEXCOORD_0']).astype(np.float32) if 'TEXCOORD_0' in A else np.zeros((len(p),2),np.float32);c=acc(A['COLOR_0'])[:,:3].astype(np.float32) if 'COLOR_0' in A else np.ones((len(p),3),np.float32);f=acc(q['indices']).astype(np.uint32).reshape(-1,3) if 'indices' in q else np.arange(len(p),dtype=np.uint32).reshape(-1,3)
                nn=nn@np.linalg.inv(W[:3,:3]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;out.append(dict(path='/'.join(path),mat=q.get('material',-1),p=p@W[:3,:3].T+W[:3,3],n=nn,u=u,c=c,f=f))
        for k in n.get('children',[]):go(k,W,path)
    for r in J['scenes'][J.get('scene',0)]['nodes']:go(r,np.eye(4),[])
    im=[]
    for x in J.get('images',[]):v=J['bufferViews'][x['bufferView']];im.append(cv2.imdecode(np.frombuffer(B,np.uint8,v['byteLength'],v.get('byteOffset',0)),-1))
    return J,out,im
if __name__=='__main__':
    import sys
    J,O,I=read(sys.argv[1]);print('ext',J.get('extensionsUsed'))
    for i,m in enumerate(J['materials']):print(i,json.dumps(m)[:330])
    for i,x in enumerate(I):print('image',i,x.shape)
    for o in O:print(o['path'][-60:],'mat',o['mat'],'v',len(o['p']),'t',len(o['f']),o['p'].min(0).round(1),o['p'].max(0).round(1),'col',o['c'].mean(0).round(2))
