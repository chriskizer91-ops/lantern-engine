"""Io, at film size. Her sculpt, bones and colours are Christopher's; the painter only draws them finer.
   w=Witch(moon); w.pose(M 79x3x4); w.face(lid=0, look=(0,0), smile=.4, talk=0)"""
import json,numpy as np,cv2,game
from shapes import unit,Heap
import moon as M
ss=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
lin=lambda c: np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
KNIFE=[14,15]   # the dagger and its chain (23 is the fist around it)
def egg(n=14,m=9):
    """a unit ball"""
    a,b=np.meshgrid(np.linspace(0,np.pi,m),np.arange(n)*2*np.pi/n,indexing='ij'); P=np.stack([np.sin(a)*np.cos(b),np.cos(a),np.sin(a)*np.sin(b)],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(m-1),np.arange(n),indexing='ij'); i,j=i.ravel(),j.ravel(); q=lambda i,j: i*n+j%n; return P,np.r_[np.c_[q(i,j),q(i,j+1),q(i+1,j)],np.c_[q(i,j+1),q(i+1,j+1),q(i+1,j)]]
class Witch:
    def __init__(s,m):
        s.m=m; U=json.load(open(f'{game.G}/io.bin')); s.U=U; N=U['n2']; n=N['n']; b=game.b64(N['b'],np.uint8); o=0; A={}
        for k,t in (('position','<i2'),('nr','i1'),('nb','i1'),('at','u1'),('pv','u1'),('bi','u1'),('bw','u1')): z=np.dtype(t).itemsize*n*4; A[k]=b[o:o+z].copy().view(t).reshape(n,4); o+=z
        F=game.b64(N['i'],'<u4').reshape(-1,3)[:N['nh']//3]; part=A['at'][:,0]; F=F[~np.isin(part[F[:,2]],[17,22,26,18,19])]; mt=A['at'][:,1].astype(int); gr=A['pv'][:,2].astype(int); key=mt*256+gr
        # where two materials meet, a triangle belongs to one of them only
        fk=key[F[:,2]]; bad=(key[F]!=fk[:,None]); far=np.unique(np.c_[F[bad],np.broadcast_to(fk[:,None],F.shape)[bad]],axis=0); src=np.arange(n)
        if len(far): look={(a,k):n+i for i,(a,k) in enumerate(map(tuple,far))}; F=F.copy(); ii=np.argwhere(bad); F[bad]=[look[(F[i,j],fk[i])] for i,j in ii]; src=np.r_[src,far[:,0]]; key=np.r_[key,far[:,1]]
        used,F=np.unique(F,return_inverse=True); F=F.reshape(-1,3); src,key=src[used],key[used]; A={k:v[src] for k,v in A.items()}; s.part=A['at'][:,0]
        s.P=A['position'][:,:3]/16000.; s.N=unit(A['nr'][:,:3]/127.); s.bi=A['bi'].astype(int); s.bw=A['bw']/255.; s.bw/=s.bw.sum(1,keepdims=True); s.h=np.array([x['h'] for x in U['bones']]); s.id={x['n']:i for i,x in enumerate(U['bones'])}
        s.P[s.part==2,1]+=.026   # the shells on her hat sit in the brim, not through it
        i=(s.part==13)&(A['at'][:,1]==21)&(s.P[:,0]>.415)&(s.P[:,2]<.1); k=np.clip((.1-s.P[i,2])/.02,0,1); s.loose=np.flatnonzero(i),np.c_[-.022*k,0*k,.020*k]; s.grow=False   # grow: her left first finger is pushed into the palm. Only for the one shot that sees the gap: from above, its end would come out through the back of her hand
        a=np.c_[A['at'][:,2]/255.,A['nr'][:,3]/127.,A['at'][:,3]/16.,A['position'][:,3]/8.]; C=np.c_[key//256,key%256,s.jewels(N,U),np.ones(len(key))]
        w=np.where(s.bi==s.id['thR'],s.bw,0).sum(1); i=np.flatnonzero((s.part==11)&(w>.3)); s.thigh=i,s.N[i]*(.020*np.clip((w[i]-.3)/.4,0,1))[:,None]; s.slim=False   # slim: kneeling, her right thigh stays under the skirt
        pal=np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in U['pal']])/255.; r=game.b64(N['ramp'],np.uint8).reshape(-1,32); R=np.zeros((32,32,3),np.float32); R[:len(r)]=lin(pal[np.minimum(r,50)]); s.ramp=R; s.pal=pal
        # the heels are open just above the shoe: a small dark egg inside closes them
        E,FE=egg(); boot=np.where(s.part==12)[0]
        for l,x in(('L',.215),('R',-.215)):
            q=E*[.050,.062,.050]+[x,.102,.008]; i=boot[((s.P[boot]-q.mean(0))**2).sum(1).argmin()]; n=len(s.P); k=len(q); s.P=np.r_[s.P,q]; s.N=np.r_[s.N,E]; s.bi=np.r_[s.bi,np.full((k,4),s.id['ft'+l])]; s.bw=np.r_[s.bw,np.tile([1.,0,0,0],(k,1))]; a=np.r_[a,np.tile(a[i],(k,1))]; C=np.r_[C,np.tile(C[i],(k,1))]; s.part=np.r_[s.part,np.full(k,12)]; F=np.r_[F,FE+n]
        m.mat('io',M.IO); m.tex('face',np.zeros((1040,1040,4),np.uint8),False); m.tex('face2',np.zeros((8,8,4),np.uint8),False); M.D.moon_io(m.w,M.p(M.f32(R)),m.tid['face'],m.tid['face2'],M.F(0.)); s.last=None; s.face(); kn=np.isin(s.part[F[:,2]],KNIFE); s.F=F; s.mesh=m.mesh(s.P,s.N,None,C,F[~kn],'io',a,s.P,dyn=True); s.inst=m.put(s.mesh); s.blade=m.mesh(s.P,s.N,None,C,F[kn],'io',a,s.P,dyn=True); s.binst=m.put(s.blade); s.wt=None
        s.cloak=(s.part==8)|(s.part==27); s.tuck,s.hands=game.cloakrule()
    give=1.
    dry=False   # True: only answer where her hands are, leave the picture alone
    def pose(s,J):
        """J: 79 rows of 12 numbers, straight from the game's own rig"""
        J=np.asarray(J,float).reshape(-1,3,4); at=lambda b,d=0.: J[s.id[b],:,:3]@(s.h[s.id[b]]+d)+J[s.id[b],:,3]
        if s.dry: return at
        T=np.einsum('vk,vkij->vij',s.bw,J[s.bi]); R=s.P
        if s.grow: R=R.copy(); R[s.loose[0]]+=s.loose[1]
        if s.slim: R=R.copy(); R[s.thigh[0]]-=s.thigh[1]
        P=np.einsum('vij,vj->vi',T[:,:,:3],R)+T[:,:,3]; N=unit(np.einsum('vij,vj->vi',T[:,:,:3],s.N))
        # the cloak gives way to a lowered arm: the game's own rule, read from his game. In a walk it would pinch at every swing, so `give` turns it down
        q=P[s.cloak]
        if s.give>0:
            for l,h in s.hands.items(): q+=s.give*s.tuck(q,np.array([at('up'+l),at('fo'+l),at('ha'+l),at('ha'+l,h)]),at('hips'),at('neck'))
        P[s.cloak]=q; g=s.floor(P) if s.wt else None
        if g is not None: P[:,1]=np.maximum(P[:,1],g)
        s.m.pose(s.mesh,P,N); s.m.pose(s.blade,P,N); s.now=(P,N); return at
    def floor(s,P): return s.wt(P[:,0],P[:,2])+.004
    def show(s,on=1,knife=1): s.m.move(s.inst,on=on); s.m.move(s.binst,on=on and knife)
    def jewels(s,N,U):
        """the moon pendant and the clasp are only colour in the drawing: read off where they are gold"""
        S=game.b64(N['sheet'],np.uint8).reshape(256,1024,2); pal=np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in U['pal']],float)/255; ix=np.minimum(S[:250,:170,0],50); c=pal[ix]; g=((c[...,0]>.70)&(c[...,0]-c[...,2]>.16)&(c[...,1]>.50)).astype(np.float32); g[:110]=0; g[154:]=0; g[:,:72]=0; g[:,96:]=0; g=cv2.GaussianBlur(cv2.resize(g,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC),(0,0),1.6); P=s.P; kf=10/(10-P[:,2]); x=(188+142*P[:,0]*kf-100)*4-.5; y=(317-142*(.84+(P[:,1]-.84)*kf)-70)*4-.5; o=np.concatenate([cv2.remap(g,x[i:i+30000].astype(np.float32).reshape(-1,1),y[i:i+30000].astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR).ravel() for i in range(0,len(P),30000)]); return np.where((s.part==10)&(s.N[:,2]>.1),np.clip(o,0,1),0)
    def face(s,lid=0.,look=(0.,0.),smile=.45,talk=0.,brow=0.,nose=1.):
        k=(round(lid,2),round(look[0],2),round(look[1],2),round(smile,2),round(talk,2),round(brow,2),round(nose,2))
        if k==s.last: return
        s.last=k; s.m.retex('face',paintface(*k[:1],(k[1],k[2]),*k[3:]))
def paintface(*a,S=1040,n=8):
    """her face, painted in strips by several hands at once"""
    global HANDS
    if HANDS is None: from concurrent.futures import ThreadPoolExecutor; HANDS=ThreadPoolExecutor(4)
    return np.vstack(list(HANDS.map(lambda i: paintstrip(*a,S=S,rows=(i*S//n,(i+1)*S//n)),range(n))))
HANDS=None
def paintstrip(lid=0.,look=(0.,0.),smile=.45,talk=0.,brow=0.,nose=1.,S=1040,rows=None):
    """eyes, brows, nose and mouth, drawn fresh at 20 dots for every dot of her drawing. Places and colours are read off the drawing"""
    r0,r1=rows or (0,S); y,x=np.mgrid[r0:r1,0:S].astype(np.float32); x=(x+.5)*208/S; y=(y+.5)*208/S; px=208/S; C=np.zeros((r1-r0,S,3),np.float32); A=np.zeros((r1-r0,S),np.float32); H=lambda h: np.array([int(h[i:i+2],16) for i in(0,2,4)],np.float32)/255.
    def over(c,a): nonlocal C,A; a=np.clip(a,0,1); c=np.asarray(c,np.float32); na=a+A*(1-a); C[:]=np.where(na[...,None]>1e-4,(c*a[...,None]+C*(A*(1-a))[...,None])/np.maximum(na,1e-4)[...,None],C); A=na
    aa=lambda d,w=1.2: np.clip(.5-d/(px*w),0,1); soft=lambda d,w: 1-ss(-w,w,d)
    over(H('ef7d6a'),.30*np.exp(-(((x-47)/15)**2+((y-140)/8)**2))); over(H('ef7d6a'),.30*np.exp(-(((x-160)/11)**2+((y-140)/8)**2)))   # warm cheeks
    for cx,hw,out,iw in((65.,24.5,-1,1.),(149.5,20.,1,.84)):
        u=(x-cx)/hw; yc=107.-3.4*u*out; up=yc-(yc-94.6)*np.clip(1-np.abs(u)**2.3,0,1); lo=yc+(123.6-yc)*np.clip(1-np.abs(u)**2.5,0,1); shutline=117.+7.5*(1-u*u); up_=up*(1-lid)+shutline*lid; lo_=lo*(1-lid)+(shutline+.6)*lid; ins=np.minimum(y-up_,lo_-y); inx=1-np.abs(u); eye=np.clip(ins/(px*1.2)+.5,0,1)*(inx>0)
        lidc=soft(np.maximum(up-9.5-y,y-up_),2.5)*(np.abs(u)<1.12)*ss(1.12,.75,np.abs(u)); over(H('e08a6c'),lidc*(.35+.30*lid)); crease=np.abs(y-(up-7.5+2.2*np.abs(u)**3)); over(H('8a3a26'),aa(crease-.55*(1-np.abs(u)**4),2.5)*(np.abs(u)<.96)*.75)
        # white, with the shadow of the lashes on it
        w=np.stack([np.full_like(x,c) for c in H('f7efe6')],-1); shade=ss(14.,0.,y-up_); w=w*(1-.42*shade[...,None]*np.array([.75,.95,.85],np.float32)); w=w*(1-.18*ss(.55,1.,np.abs(u))[...,None])
        ix,iy=cx+1.5*(1 if out<0 else -1)+look[0]*7.*iw,109.+look[1]*4.; r=np.hypot((x-ix)/iw,(y-iy)*.94); R=13.4; an=np.arctan2(y-iy,(x-ix)/iw); fib=.5+.5*np.sin(an*38+3*np.sin(an*7))*np.sin(an*23+1.); q=np.clip(r/R,0,1); down=ss(-8,12,y-iy)
        iris=(H('3a170c')*(1-down[...,None])+H('b4541c')*down[...,None]); iris=iris*(.78+.40*fib*ss(.25,.7,q))[...,None]; iris=iris+H('f2a23c')*(.62*np.exp(-(((x-ix)/(8.5*iw))**2+((y-iy-7.)/4.6)**2)))[...,None]; iris=iris*(1-.80*ss(.80,1.,q))[...,None]; iris=iris*(1-.62*ss(13.,1.,y-up_))[...,None]; a=aa(r-R,2.)[...,None]; w=w*(1-a)+iris*a; a=aa(r-5.4,2.)[...,None]; w=w*(1-a)+H('0a0406')*a
        for dx,dy,rr,al in((-4.6,-5.0,3.3,1.),(4.9,5.2,1.7,.8),(-1.6,-9.,1.2,.55)): a=(aa(np.hypot(x-ix-dx*iw,y-iy-dy)-rr,2.)*al)[...,None]; w=w*(1-a)+H('fffaf2')*a
        over(w,eye); over(H('c96a55'),aa(np.abs(y-lo_-.3)-.55*(1-u*u),2.)*(np.abs(u)<.92)*.7*(1-lid)); ink=H('0a0407')
        th=(2.5*(1-.55*np.abs(u-out*.35)**1.6).clip(.15,1))*(1-.30*lid); over(ink,aa(np.abs(y-up_+th*.35)-th,2.)*(np.abs(u)<1.04))
        for t0,l,bend in((1.02,9.5,.9),(.90,8.,.75),(.76,6.5,.55),(.58,5.,.35)):   # lashes sweep outward
            bx=cx+out*t0*hw; ub=out*t0; ycc=107.-3.4*t0; by=(ycc-(ycc-94.6)*max(1-t0**2.3,0))*(1-lid)+(117+7.5*(1-min(t0,1)**2))*lid; dy=-1. if lid<.5 else .8; k=np.clip(((x-bx)*out*bend+(y-by)*dy*(1-.5*bend))/(l*(bend**2+(1-.5*bend)**2)),0,1); d=np.hypot(x-bx-out*bend*l*k,y-by-dy*(1-.5*bend)*l*k); over(ink,aa(d-1.15*(1-k)**.8,2.))
        for t0 in(.55,.75,.9): bx=cx+out*t0*hw; ycc=107.-3.4*t0; by=ycc+(123.6-ycc)*(1-t0**2.5); k=np.clip(((x-bx)*out*.6+(y-by)*.8)/4.,0,1); d=np.hypot(x-bx-out*.6*4*k,y-by-.8*4*k); over(ink,aa(d-.45*(1-k),2.)*(1-lid)*.8)
        b=np.abs(u)<1.12; by=78.-3.2*np.cos(u*1.5)+2.2*u*(-out)-brow*4.; tb=1.75*(1-ss(.55,1.12,u*out))*ss(-1.12,-.75,u*out)+.25; over(H('33201f'),aa(np.abs(y-by)-tb,3.)*b*.92)
    over(H('d8674a'),.75*nose*np.exp(-(((x-118.5)/3.2)**2+((y-139.5)/2.2)**2))); over(H('c04a38'),.65*nose*np.exp(-(((x-121.)/2.0)**2+((y-137.5)/3.4)**2))); over(H('ffe9cf'),.75*max(0,nose*2-1)*np.exp(-(((x-113.5)/2.0)**2+((y-133.)/3.)**2)))   # nose
    mx,my,mw=104.5,163.,15.5+2.2*smile; u=(x-mx)/mw; cor=-smile*4.4*np.abs(u)**2.3+(smile*1.6); top=my+cor-1.9*(np.exp(-((u-.17)/.16)**2)+np.exp(-((u+.17)/.16)**2))-1.0*(1-u*u); op=talk*7.5*np.clip(1-u*u,0,1)**.8; bot=my+cor+op+5.8*np.clip(1-(u*1.12)**2,0,1)**.8; line=my+cor+.25*np.cos(u*6); inl=(np.abs(u)<1)
    lip=np.clip(np.minimum(y-top,bot-y)/(px*2.2)+.5,0,1)*inl*ss(1.,.86,np.abs(u)); lc=np.stack([np.where(y<line,a,b) for a,b in zip(H('b23f3c'),H('dd6152'))],-1); lc=lc+(.22*np.exp(-(((x-mx+2.5)/5.)**2+((y-line-op-3.0)/1.1)**2)))[...,None]; over(lc,lip*.95)
    if talk>.02: over(H('3a0d10'),np.clip(np.minimum(y-line,line+op-y)/(px*2)+.5,0,1)*inl*(op>.3)); over(H('f4e7dc'),np.clip(np.minimum(y-line,line+op*.32-y)/(px*2)+.5,0,1)*(np.abs(u)<.62)*(op>1.2)); over(H('b8433f'),np.clip(np.minimum(y-line-op*.66,line+op-y)/(px*3)+.5,0,1)*(np.abs(u)<.55)*(op>1.2))
    over(H('35100f'),aa(np.abs(y-line)-.55*(1-.6*u*u),2.)*inl*(1-min(talk*3,1))); [over(H('35100f'),.8*np.exp(-(((x-mx-sg*mw)/1.8)**2+((y-my+smile*2.6)/1.2)**2))) for sg in(-1,1)]
    return np.dstack([np.clip(C*255+.5,0,255),np.clip(A*255+.5,0,255)]).astype(np.uint8)
CLOAK=(('neck',tuple(f'ck{a}_{i}' for a in('R1','R0','L1','L0','B0','B1','B2') for i in(1,2))),)
def calm(J,h,I,s=2.5,G=(('head',('pony_1','pony_2','pony_3')),('hatb',('hat_1','hat_2','hat_3')))):
    """her ponytail and the tip of her hat are springs in the game: a sudden change of pace crumples them for single pictures.
    Averaged over a few pictures, seen from her head, they only swing. J: pictures x 79 x 12"""
    J=J.reshape(-1,79,3,4).astype(float); g=np.exp(-.5*(np.arange(-8,9)/s)**2); g/=g.sum(); f=lambda a: np.stack([np.convolve(np.pad(v,8,'edge'),g,'valid') for v in a.T],1)
    for r,B in G:
        H=J[:,I[r],:,:3].copy(); o=J[:,I[r],:,3].copy()
        for k in(I[b] for b in B):
            u,_,v=np.linalg.svd(f((H.transpose(0,2,1)@J[:,k,:,:3]).reshape(-1,9)).reshape(-1,3,3)); q=f(np.einsum('tji,tj->ti',H,J[:,k,:,:3]@h[k]+J[:,k,:,3]-o)); R=H@(u@v); J[:,k,:,3]=np.einsum('tij,tj->ti',H,q)+o-R@h[k]; J[:,k,:,:3]=R
    return J.reshape(-1,79,12)
def bones(): return {x['n']:i for i,x in enumerate(json.load(open(f'{game.G}/io.bin'))['bones'])}
def record(takes,out=None):
    """walks her in the game's own code (see rig.mjs). -> {name: (pictures x 79 x 12, notes)}"""
    import os,subprocess,hashlib
    R=out or game.B+'/rig'; g=game.ground(); st=[]
    for t in takes:
        k=hashlib.md5(json.dumps(t,sort_keys=True).encode()).hexdigest()[:10]; t['name']=t['name'].split('@')[0]+'@'+k
        if not os.path.exists(f"{R}/{t['name']}.json"): st.append(t)
    if st:
        json.dump(dict(takes=st,ground=dict(n=len(g),h=np.round(g,5).ravel().tolist())),open(R+'/job.json','w')); q=subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'rig.mjs'),game.rigpage(),R+'/job.json',R],capture_output=True,text=True); print(q.stdout[-1500:],q.stderr[-1500:])
    return {t['name'].split('@')[0]:(np.fromfile(f"{R}/{t['name']}.bin",np.float32).reshape(-1,79,12),np.array(json.load(open(f"{R}/{t['name']}.json")),float)) for t in takes}
