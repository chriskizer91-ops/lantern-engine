"""Places of Aethermoor in the light painter, for the wonders shots (d4, d6): the page's own things, lit by followed light, with mist that drifts and catches the sun between the trunks.
   P=Place(folder,kind,lift); P.at((x,y,z) in map metres) -> painter metres;  P.film(cam(s),cam(s+shutter),W,H,n,mist=…)"""
import sys,os,math,time,re,json,numpy as np,cv2
PT='/tmp/claude-0/s/342291951561/scratchpad/painter'
_a=sys.argv;sys.argv=['x'];sys.path[:0]=[PT,PT+'/terror/engine']
import aether as A_
from aether import *
sys.argv=_a
def hexnoise(n=512,seed=5,octaves=((64,1.),(26,.6),(11,.35),(5,.2))):
    r=np.random.default_rng(seed);o=np.zeros((n,n),np.float32)
    for s,a in octaves:
        q=r.random((n,n)).astype(np.float32);q=cv2.GaussianBlur(np.tile(q,(3,3)),(0,0),s/2.2)[n:2*n,n:2*n];q=(q-q.mean())/q.std();o+=a*q
    o=(o-o.mean())/o.std();return np.clip(.5+.22*o,0,1).astype(np.float32)
NOI=hexnoise()
def nz(x,z):
    """the drifting noise at metres x, z (one tile is 512 units)"""
    u=np.mod(x,512).astype(np.float32);v=np.mod(z,512).astype(np.float32);s=u.shape;return cv2.remap(NOI,u.reshape(s[0],-1),v.reshape(s[0],-1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).reshape(s)
def load2(d,kind,far=1600.,lift=20.,unit=.05,keep=None):
    """aether.load, but it takes only the triangles you keep(centres in metres from the capture eye) and only the pictures they use, and gives its memory back"""
    import gc
    t=time.time();J=json.load(open(d+'/scene.json'));w=Wood(unit);W_D.wood_far(w.w,A_.F(far));eye=np.array(J['eye']);w.eye=np.array([0,eye[1]-(J['ground'] or 0)+lift,0]);w.J=J;w.dir=d
    Ps,Us,Gs,Ks,Ns,mats=[],[],[],[],[],[]
    for o in J['objs']:
        k=kind(o)
        if k is None:continue
        k=dict(k);drop=k.pop('drop',None)
        P=np.fromfile(f"{d}/o{o['id']}.p",np.float32).reshape(-1,3,3)
        if len(P)==0:continue
        N=A_.smooth(P);U=np.fromfile(f"{d}/o{o['id']}.u",np.float32).reshape(-1,6);G=np.fromfile(f"{d}/o{o['id']}.g",np.uint16)
        if drop is not None:
            m=~drop(P);P,N,U,G=P[m],N[m],U[m],G[m]
            if len(P)==0:continue
        if keep is not None:
            m=keep(P.mean(1));P,N,U,G=P[m],N[m],U[m],G[m]
            if len(P)==0:continue
        Ps.append(P+w.eye.astype(np.float32));Us.append(U);Gs.append(G);Ns.append(N.astype(np.float32));Ks.append(np.full(len(P),len(mats),np.int32));mats.append((o,k))
    U=np.concatenate(Us);G=np.concatenate(Gs);K=np.concatenate(Ks);del Us,Gs,Ks
    noise=np.random.default_rng(3).random((256,256,4)).astype(np.float32);b=sum(cv2.GaussianBlur(np.tile(noise,(3,3,1)),(0,0),q)[256:512,256:512]*q for q in(2,4,8));b=(b-b.min((0,1)))/(b.max((0,1))-b.min((0,1)));b=np.ascontiguousarray((b*255).astype(np.uint8))
    for _ in range(11):W_D.wood_tex(w.w,256,256,p(b),0)
    used=np.unique(G);re_=np.zeros(J['pages'],np.int64);re_[used]=np.arange(len(used));PG=A_.PG
    for i,k in enumerate(used):
        a=np.fromfile(f'{d}/page{k}.rgba',np.uint8);m=G==k;u_=f32(U[m]);g_=np.ascontiguousarray(G[m]);W_D.wood_tex_cells(w.w,PG,PG,p(a),len(u_),p(u_),p(g_),int(k));del a
    np_=len(used);pair=K.astype(np.int64)*np_+re_[G];uq,fm=np.unique(pair,return_inverse=True);fm=fm.ravel();M=(A_.Mat*len(uq))();del pair,K,G
    base=dict(kind=0,map=0,nrm=-1,bump=-1,cut=0.,col=(1,1,1),em=(0,0,0),rough=.8,spec=.03,trans=0.,bk=0.,grp=-1,shade=1.);w.K=[]
    for i,q in enumerate(uq):
        o,k=mats[q//np_];z={**base,**k,'map':11+int(q%np_)};w.K.append(z)
        for a,v in z.items():
            if a in('col','em'):getattr(M[i],a)[:]=list(v)
            else:setattr(M[i],a,v)
    w.mats=[(mats[q//np_][0]['name'],int(q%np_)) for q in uq];W_D.wood_mats(w.w,len(uq),M);cut=np.array([M[i].cut>0 for i in range(len(uq))]);order=np.argsort(cut[fm],kind='stable');ns=int((~cut[fm]).sum())
    P=np.concatenate(Ps);del Ps;P=f32(P[order].reshape(-1,3));N=np.concatenate(Ns);del Ns;N=f32(N[order].reshape(-1,3));U=f32(U[order].reshape(-1,2)/PG);fm=np.ascontiguousarray(fm[order].astype(np.uint16));I=np.arange(len(P),dtype=np.uint32);C=np.ones_like(P);w.count=len(fm);w.P=np.broadcast_to(np.float32(0),(len(P),3));w.fm=None;gc.collect()
    W_D.wood_scene(w.w,len(P),p(P),p(N),p(C),p(U),len(fm),p(I),p(fm),ns);w.commit();print(f'{len(fm):,} triangles, {np_} pictures, {time.time()-t:.1f}s',flush=True);del P,N,C,U,I,fm;gc.collect();return w
W_D=A_.D
def clumps_near(P,c,r,h=9.,cell=2000):
    """P triangles; True for every whole blade or cap (triangles that hang together) that comes nearer than r to the upright line through c"""
    k=np.round(P*cell).astype(np.int64);k=(k[...,0]*73856093)^(k[...,1]*19349663)^(k[...,2]*83492791);n=len(P);_,v=np.unique(k,return_inverse=True);v=v.reshape(-1,3);lab=np.arange(v.max()+1)
    for _ in range(60):
        m=lab[v].min(1);new=lab.copy()
        for j in range(3):np.minimum.at(new,v[:,j],m)
        if (new==lab).all():break
        lab=new
    t=lab[v[:,0]];near=(np.hypot(P[...,0]-c[0],P[...,2]-c[2]).min(1)<r)&(np.abs(P[...,1].mean(1)-c[1])<h);return np.isin(t,np.unique(t[near]))
class Place:
    def __init__(s,folder,kind,lift=20.,far=1600.,keep=None):
        s.w=load2(folder,kind,far=far,lift=lift,keep=keep);s.J=s.w.J;s.off=s.w.eye-np.array(s.J['eye'],float);s.dir=folder
    def at(s,p):return np.array(p,float)+s.off
    def light(s,name,rays=16,rounds=2):light(s.w,name,rays,rounds)
    def pic(s,cam,W,H,n,lit=2,looks=2,seed=1):
        """the picture and how far each dot is"""
        w=s.w;lw,lh=W//lit,H//lit;lc,la=w.shot(cam,lw,lh,n,2,seed,raw=True)
        if lit==1:return lc,la[...,6]
        soft=f32(np.maximum(cv2.resize(lc,(W,H),interpolation=cv2.INTER_CUBIC),0));out=np.zeros((H,W,3),np.float32);W_D.wood_sharpen(w.w,p(cam),p(f32(lc)),p(f32(la)),lw,lh,p(soft),W,H,looks,p(out));return out,cv2.resize(la[...,6],(W,H),interpolation=cv2.INTER_NEAREST)
    def rays(s,cam,w,h):
        x,y=np.meshgrid((2*(np.arange(w)+.5)/w-1)*cam[12]+cam[16],(1-2*(np.arange(h)+.5)/h)*cam[12]*h/w+cam[17]);X,Y,Z=cam[3:6],cam[6:9],cam[9:12];d=Z+x[...,None]*X+y[...,None]*Y;return (d/np.linalg.norm(d,axis=-1,keepdims=True)).astype(np.float32)
    def mist(s,x,z,cam,t,m):
        """x picture, z distances. m: y (floor height), h (thickness of the layer), k (density), size (m of one bank), v (drift m/s), sun, amb (its colours), far, deep (a second, thin and even haze)"""
        H,W=z.shape;w=240;h=round(w*H/W);K=m.get('steps',18);far=m['far'];d=s.rays(cam,w,h);o=cam[:3];S=s.w.S;sun=np.array(S.sun[:]);e=far*(np.arange(K+1)/K)**1.8;e[0]=0;iy,ix=np.indices((h,w));jit=(52.9829189*((ix*.06711056+iy*.00583715)%1))%1
        acc=np.zeros((h,w,3),np.float32);T=np.ones((h,w),np.float32);A=[acc.copy()];TT=[T.copy()];mu=(d@sun).clip(0,1);ph=(.18+.55*mu**4+m.get('fwd',1.4)*mu**24)[...,None];tm=e[:-1][:,None,None]+(e[1:]-e[:-1])[:,None,None]*(.25+.5*jit)
        P=o+d[None]*tm[...,None];vis=np.ones(P.shape[:3],np.float32)
        Q=P.reshape(-1,3);B=Q+sun*m.get('reach',90.);s.w.put();q=f32(np.concatenate([Q,B],-1));o_=np.zeros(len(q),np.float32);W_D.wood_sees(s.w.w,len(q),p(q),p(o_));vis=(o_>.999).astype(np.float32).reshape(P.shape[:3]);vis=np.stack([cv2.GaussianBlur(v,(0,0),1.1) for v in vis])
        vx,vz=m.get('v',(.25,.1));sz=512/(m['size']*4);q=P;y=q[...,1]-m['y']
        for k in range(K):
            a=q[k,...,0]*sz-vx*t*sz;b=q[k,...,2]*sz-vz*t*sz;n=nz(a+y[k]*sz*.6,b)*.65+.35*nz(a*2.7+40-vx*t*sz*.8,b*2.7+90+y[k]*sz*1.6);den=m['k']*np.exp(-np.maximum(y[k],0)/m['h'])*(.10+2.2*np.clip((n-.36)/.40,0,1)**1.3)+m.get('deep',0.)
            f=1-np.exp(-den*(e[k+1]-e[k]));c=np.float32(m['amb'])+np.float32(m['sun'])*ph*vis[k][...,None];acc=acc+(T*f)[...,None]*c;T=T*(1-f);A.append(acc);TT.append(T)
        # how far along each full-size dot is, among the slices
        u=np.interp(np.minimum(z,far*.999),e,np.arange(K+1)).astype(np.float32);i0=np.floor(u).astype(np.int32).clip(0,K-1);fr=u-i0;out=np.zeros_like(x);Tr=np.zeros_like(z)
        up=lambda a:cv2.resize(cv2.GaussianBlur(a.astype(np.float32),(0,0),1.15),(W,H),interpolation=cv2.INTER_CUBIC);prev=(up(A[0]),up(TT[0]))
        for k in range(K):
            nx=(up(A[k+1]),up(TT[k+1]));M=i0==k
            if M.any():g=fr[M];out[M]=prev[0][M]*(1-g[:,None])+nx[0][M]*g[:,None];Tr[M]=prev[1][M]*(1-g)+nx[1][M]*g
            prev=nx
        return x*Tr[...,None].clip(0,1)+out.clip(0)
    def smear(s,x,z,c0,c1,n=9):
        """the picture as an open shutter sees it: every dot drawn out along its own way across the film"""
        H,W=z.shape;d=s.rays(c0,W,H);zz=cv2.erode(z.astype(np.float32),np.ones((3,3)));Q=d*np.minimum(zz,4000)[...,None]+c0[:3]-c1[:3];X,Y,Z=c1[3:6],c1[6:9],c1[9:12];f=np.maximum(Q@Z,.02);px=((Q@X)/f-c1[16])/c1[12];py=((Q@Y)/f-c1[17])/(c1[12]*H/W);gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));vx=((px+1)*.5*W-.5-gx).astype(np.float32);vy=((1-py)*.5*H-.5-gy).astype(np.float32);l=np.hypot(vx,vy);g=np.minimum(1,W*.045/np.maximum(l,1e-3));vx*=g;vy*=g
        if np.percentile(l,98)<.6:return x
        o=np.zeros_like(x)
        for k in range(n):q=(k+.5)/n-.5;o+=cv2.remap(x,gx-vx*q,gy-vy*q,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        return o/n
W_D=A_.D
def grade2(x,ex=1.,sat=1.,con=1.08,tint=(1,1,1),lo=(.94,.98,1.08),hi=(1.04,1.,.95)):
    """from light to a picture without bloom, grain or dark corners (the finisher adds those)"""
    x=np.maximum(x*ex*np.float32(tint),0);l=(x*np.float32([.25,.64,.11])).sum(2,keepdims=True);x=np.maximum(l+(x-l)*sat,0);k=np.clip((l-.02)/.5,0,1);x=x*(np.float32(lo)*(1-k)+np.float32(hi)*k);m=x.max(2,keepdims=True)+1e-9;b=np.clip((m-1.4)/12.,0,1)**.7*.6;x=x*(1-b)+l*1.1*b
    a,bb,c,d,e=2.51,.03,2.43,.59,.14;y=x*.62;y=np.clip((y*(a*y+bb))/(y*(c*y+d)+e),0,1);y=y**con;return (np.clip(y,0,1)**(1/2.2)*250+2.5).astype(np.uint8)
def draw(P,cam,s,W,H,N,mist=None,ex=1.,shutter=1/48,seed=1,t0=20.,lit=2,looks=2,**g):
    """one picture of a moving shot: cam(s) gives the painter camera"""
    c0=cam(s);P.w.S.time=t0+s;x,z=P.pic(c0,W,H,N,lit,looks,seed)
    if mist:x=P.mist(x,z,c0,t0+s,mist)
    x=P.smear(x,z,c0,cam(s+shutter));return grade2(x,ex,**g)
