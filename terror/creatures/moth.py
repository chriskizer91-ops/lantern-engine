"""the moon moth of Honeysuckle Hollow, alive.  M=Moth(folder); v,f=M.real(at, forward, up, flap, size) for Wood.thing; M.blocks(...) the same in little cubes"""
import numpy as np,json,math,cv2
def frame(fw,up):
    y=np.asarray(fw,float);y=y/np.linalg.norm(y);z=np.asarray(up,float);z=z-y*(z@y);z/=np.linalg.norm(z)+1e-9;return np.stack([np.cross(y,z),y,z],1)     # columns: right, head, back
class Moth:
    def __init__(s,d):
        J=json.load(open(d+'/scene.json'));O={o['id']:o for o in J['objs']};s.part=[];lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
        for i,role in((13,'body'),(14,'body'),(16,'fl'),(17,'fr'),(18,'hl'),(19,'hr')):
            rd=lambda e,k:np.fromfile(f'{d}/m{i}.{e}',np.float32).reshape(-1,k);v,n,c,u=rd('3p',3),rd('3n',3),rd('3c',3),rd('2u',2);f=np.fromfile(f'{d}/m{i}.i',np.uint32).reshape(-1,3);s.part.append((role,v*.001,n,c,u,f,O[i]['mat']))
        # dots all over it, with their colours, for the version made of blocks
        r=np.random.default_rng(1);s.dots=[]
        for role,v,n,c,u,f,m in s.part:
            a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1);k=r.choice(len(f),5000,p=a/a.sum());b=r.dirichlet([1,1,1],5000)[:,:,None];p=(v[f[k]]*b).sum(1);q=(c[f[k]]*b).sum(1);t=J['mats'][m]['map']
            if t:im=cv2.imread(f'{d}/{t}.png')[...,::-1];w=(u[f[k]]*b).sum(1);h,W=im.shape[:2];q=q*lin(im[np.clip(((1-w[:,1]%1)*h).astype(int),0,h-1),np.clip((w[:,0]%1*W).astype(int),0,W-1)]/255.)
            s.dots.append((role,p,q))
    def _turn(s,role,flap):
        if role=='body':return np.eye(3)
        k=-1 if role[1]=='l' else 1;a=-k*(flap if role[0]=='f' else flap*.85-.10);c,q=math.cos(a),math.sin(a);return np.array([[c,0,q],[0,1,0],[-q,0,c]])
    def real(s,at,fw,up=(0,1,0),flap=.4,size=1.):
        R=frame(fw,up);V,F,b=[],[],0
        for role,v,n,c,u,f,m in s.part:
            A=R@s._turn(role,flap);o=np.zeros((len(v),12),np.float32);o[:,:3]=v@A.T*size+at;o[:,3:6]=n@A.T;o[:,6:9]=c;o[:,9:11]=u;o[:,11]=100+m;V.append(o);F.append(f+b);b+=len(v)
        return np.concatenate(V),np.concatenate(F).astype(np.uint32)
    def blocks(s,at,fw,up=(0,1,0),flap=.4,size=1.,u=.006,part=1.,glow=.0):
        """part: how much of it has turned to blocks already, from the feet up"""
        R=frame(fw,up);P=np.concatenate([p@(R@s._turn(r,flap)).T*size+at for r,p,_ in s.dots]);C=np.concatenate([c for *_,c in s.dots]);I=np.floor(P/u).astype(int);k,inv,n=np.unique(I,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel();o=np.zeros((len(k),20),np.float32);o[:,:3]=(k+.5)*u;o[:,3]=o[:,7]=o[:,11]=u*.4975
        for j in range(3):o[:,12+j]=np.bincount(inv,C[:,j],len(k))/n
        o[:,15:18]=o[:,12:15]*glow;o[:,18]=.4;return o[n>=max(2,len(P)/len(k)*.10)]
