"""a piece of Aethermoor, taken out of the page by capture.js, in the light painter"""
import sys,os,time,json,re;S='/tmp/claude-0/s/342291951561/scratchpad/painter';sys.path.insert(0,S+'/terror/engine')
from wood import *
from wood import D,p,f32
PG=4096
D.wood_tex_cells.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int]
D.wood_far.argtypes=[ct.c_void_p,ct.c_float]
def smooth(P,crease=.55):
    """P (n,3,3) -> directions (n,3,3): neighbours that touch share one, sharp edges stay sharp"""
    e1=P[:,1]-P[:,0];e2=P[:,2]-P[:,0];fn=np.cross(e1,e2);A=np.linalg.norm(fn,axis=1,keepdims=True)+1e-20;u=fn/A;q=np.round(P.reshape(-1,3)*2000).astype(np.int64);key=q[:,0]*73856093^q[:,1]*19349663^q[:,2]*83492791;_,inv=np.unique(key,return_inverse=True);inv=inv.ravel();m=inv.max()+1;w=np.repeat(fn,3,0);N=np.stack([np.bincount(inv,w[:,k],m) for k in range(3)],1)[inv];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-20;U=np.repeat(u,3,0);bad=(N*U).sum(1)<crease;N[bad]=U[bad];return N.reshape(-1,3,3).astype(np.float32)
def load(d,kind,far=1600.,lift=20.,unit=.05,verbose=True,skip=lambda o:False,smoothit=lambda o:True):
    """kind(obj) -> dict of material settings, or None to leave it out. lift: how high the ground under the camera lies in the painter's metres (its own water tricks start below 0.1)"""
    t=time.time();J=json.load(open(d+'/scene.json'));np_=J['pages'];w=Wood(unit);D.wood_far(w.w,F(far));eye=np.array(J['eye']);w.eye=np.array([0,eye[1]-(J['ground'] or 0)+lift,0]);w.J=J;w.dir=d
    Ps,Us,Gs,Ks,Ns=[],[],[],[],[];mats=[];
    for o in J['objs']:
        k=kind(o)
        if k is None or skip(o):continue
        P=np.fromfile(f"{d}/o{o['id']}.p",np.float32).reshape(-1,3,3);U=np.fromfile(f"{d}/o{o['id']}.u",np.float32).reshape(-1,6);G=np.fromfile(f"{d}/o{o['id']}.g",np.uint16)
        if len(P)==0:continue
        N=smooth(P) if smoothit(o) else np.repeat((lambda c:c/(np.linalg.norm(c,axis=1,keepdims=True)+1e-20))(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))[:,None],3,1).astype(np.float32)
        Ps.append(P+w.eye.astype(np.float32));Us.append(U);Gs.append(G);Ns.append(N);Ks.append(np.full(len(P),len(mats),np.int32));mats.append((o,k))
    P=np.concatenate(Ps);U=np.concatenate(Us);G=np.concatenate(Gs);N=np.concatenate(Ns);K=np.concatenate(Ks)
    if verbose:print(f'{len(P):,} triangles read, {time.time()-t:.1f}s',flush=True)
    # some of the painter's own tricks read picture 1 (ripples) and 10: keep those numbers free
    noise=np.random.default_rng(3).random((256,256,4)).astype(np.float32);b=sum(cv2.GaussianBlur(np.tile(noise,(3,3,1)),(0,0),s)[256:512,256:512]*s for s in(2,4,8));b=(b-b.min((0,1)))/(b.max((0,1))-b.min((0,1)));b=np.ascontiguousarray((b*255).astype(np.uint8))
    for _ in range(11):D.wood_tex(w.w,256,256,p(b),0)
    for k in range(np_):
        a=np.fromfile(f'{d}/page{k}.rgba',np.uint8).reshape(PG,PG,4).copy();D.wood_tex_cells(w.w,PG,PG,p(a),len(U),p(U),p(G),k)
    # one material for each (thing, page)
    pair=K.astype(np.int64)*np_+G;uq,fm=np.unique(pair,return_inverse=True);fm=fm.ravel();M=(Mat*len(uq))()
    base=dict(kind=PLAIN,map=0,nrm=-1,bump=-1,cut=0.,col=(1,1,1),em=(0,0,0),rough=.8,spec=.03,trans=0.,bk=0.,grp=-1,shade=1.)
    w.K=[]
    for i,q in enumerate(uq):
        o,k=mats[q//np_];z={**base,**k,'map':11+int(q%np_)};w.K.append(z)
        for a,v in z.items():
            if a in('col','em'):getattr(M[i],a)[:]=list(v)
            else:setattr(M[i],a,v)
    w.mats=[(mats[q//np_][0]['name'],int(q%np_)) for q in uq]
    D.wood_mats(w.w,len(uq),M);cut=np.array([M[i].cut>0 for i in range(len(uq))]);order=np.argsort(cut[fm],kind='stable');ns=int((~cut[fm]).sum())
    P=P[order].reshape(-1,3);N=N[order].reshape(-1,3);U=(U[order].reshape(-1,2)/PG);fm=fm[order].astype(np.uint16);I=np.arange(len(P),dtype=np.uint32);C=np.ones_like(P);w.count=len(fm);w.P=P;w.fm=fm
    D.wood_scene(w.w,len(P),p(f32(P)),p(f32(N)),p(f32(C)),p(f32(U)),len(fm),p(I),p(fm),ns);w.commit()
    if verbose:print(f'{len(fm):,} triangles in the painter, {np_} pictures, {time.time()-t:.1f}s',flush=True)
    return w
def pagecam(w,fov=None,back=0.,**k):
    """the same eye as the page had"""
    q=np.array(w.J['q']);x,y,z,s=q;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*s),2*(x*z+y*s)],[2*(x*y+z*s),1-2*(x*x+z*z),2*(y*z-x*s)],[2*(x*z-y*s),2*(y*z+x*s),1-2*(x*x+y*y)]]);f=-R[:,2];vf=math.radians(fov or w.J['fov']);hf=2*math.degrees(math.atan(math.tan(vf/2)*w.J['aspect']));e=w.eye-f*back;return look(e,e+f*5,hf,up=R[:,1],**k)
