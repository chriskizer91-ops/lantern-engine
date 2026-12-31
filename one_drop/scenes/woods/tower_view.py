"""his Honeysuckle Tower seen from far away, turned a little and lit by the low sun → data/woods/tower_<turn>.npz   python3 tower_view.py TURN(degrees) …
   a = how much of each point it covers, s = how much sun falls there, d = how far behind the front (0…1). 4 points a metre, 262 m tall picture, foot 8 m above its lower edge"""
import json,numpy as np,cv2,sys,math
from numba import njit
D='/home/user/lantern-engine/terror/places/ready/tower/';O='/home/user/lantern-engine/one_drop/data/woods/';J=json.load(open(D+'scene.json'));S=4.;X0,X1,Y0,Y1=-125,125,-8,262
skip=('Moss','Sky','blight','giant','Lantern Road','Woodland','Dried','Geode','Road','Laurel','Forest schist','Old electrum sway')
@njit(cache=True)
def zb(P,F,Z,N,I,i0):
    h,w=Z.shape
    for q in range(len(F)):
        a,b,c=P[F[q,0]],P[F[q,1]],P[F[q,2]];x0=max(int(min(a[0],b[0],c[0])),0);x1=min(int(max(a[0],b[0],c[0]))+1,w-1);y0=max(int(min(a[1],b[1],c[1])),0);y1=min(int(max(a[1],b[1],c[1]))+1,h-1);d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9:continue
        u=b-a;v=c-a;n=np.array([u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]);n/=np.sqrt((n*n).sum())+1e-12
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                l=((b[1]-c[1])*(x+.5-c[0])+(c[0]-b[0])*(y+.5-c[1]))/d;m=((c[1]-a[1])*(x+.5-c[0])+(a[0]-c[0])*(y+.5-c[1]))/d
                if l<0 or m<0 or l+m>1:continue
                z=l*a[2]+m*b[2]+(1-l-m)*c[2]
                if z>Z[y,x]:Z[y,x]=z;N[y,x]=n;I[y,x]=i0
for t in [float(a) for a in sys.argv[1:]]:
    c,s=math.cos(math.radians(t)),math.sin(math.radians(t));h,w=int((Y1-Y0)*S),int((X1-X0)*S);Z=np.full((h,w),-1e9);N=np.zeros((h,w,3));I=np.zeros((h,w),np.int32);nm=[]
    for o in J['objs']:
        n=o['name']
        if n.startswith(skip) or not o['visible']:continue
        nm.append(n);i=o['id'];v=np.fromfile(f'{D}m{i}.3p',np.float32).reshape(-1,3);f=np.fromfile(f'{D}m{i}.i',np.uint32).reshape(-1,3).astype(np.int64);M=np.array(o['mw']).reshape(4,4).T
        for m in([np.eye(4)] if not o['inst'] else list(np.fromfile(f'{D}m{i}.im',np.float32).reshape(-1,4,4).transpose(0,2,1))):
            p=(np.c_[v,np.ones(len(v))]@(M@m).T)[:,:3]
            if np.abs(p[:,0]).max()>124 or np.abs(p[:,2]).max()>140:continue
            x=p[:,0]*c+p[:,2]*s;z=-p[:,0]*s+p[:,2]*c;zb(np.stack([(x-X0)*S,(Y1-p[:,1])*S,z*S],1),f,Z,N,I,len(nm))
    a=(Z>-1e8).astype(np.float32);N=np.where((N[...,2:]<0),-N,N);sd=np.array([-math.sin(math.radians(40.6)),0,-math.cos(math.radians(40.6))])*math.cos(math.radians(8.4));lit=np.clip(N[...,0]*sd[0]+N[...,1]*-math.sin(math.radians(8.4))+N[...,2]*sd[2],0,1)*a
    np.savez(O+f'tower_{int(t)}.npz',a=a.astype(np.float16),s=lit.astype(np.float16),n=N.astype(np.float16),i=I,names=np.array(nm));print(t,a.shape,len(nm),nm[:80])
    cv2.imwrite(f'/tmp/claude-0/s/325160146313/scratchpad/w/tw{int(t)}.png',cv2.resize((np.stack([lit*.9,.25*a+lit*.7*0+.25*a*N[...,1]*.5,a*.3+lit*.3],-1)*255).clip(0,255).astype(np.uint8),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
