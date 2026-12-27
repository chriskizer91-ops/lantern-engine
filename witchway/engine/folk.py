"""the villagers. Their shapes, bones and moves come from the game's own models; they are rounded off and painted finer
   h=Folk(moon,'hilde'); h.pose('talk',t); h.stand((x,y,z),yaw)"""
import os,numpy as np,cv2,game
from shapes import unit
from relief import blur,lum,slopes,pack,ss
import moon as M
E_=lambda c: np.array([int(c[i:i+2],16) for i in(0,2,4)],np.float32)/255.
def soften(a,s=1.):
    """the drawing's flat steps of colour melt into each other, its lines stay"""
    f=a.astype(np.float32); b=cv2.bilateralFilter(f,0,38,3.2*s); return cv2.GaussianBlur(b,(0,0),.9*s)
CLOSE=('hilde',)
def big(name,n=None):
    f=f'{game.B}/big/folk_{name}.npy'
    if os.path.exists(f): return np.load(f)
    J,acc,img=game.glb(f'{game.V3}/characters/models/{name}.glb'); a=img(0)[:,:,:3][:,:,::-1]
    if name not in CLOSE: return np.clip(cv2.resize(soften(a),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),0,255).astype(np.uint8)   # only ever seen from afar
    import enlarge; o,q=enlarge.enlarge(n or enlarge.net(),np.clip(soften(a),0,255),False); np.save(f,o); return o
class Folk:
    def __init__(s,m,name,parts,ghost=False,glow=(),faceless=False,rough=.68,col=(1,1,1),face=None):
        s.m=m; s.name=name; J,acc,img=game.glb(f'{game.V3}/characters/models/{name}.glb'); s.J=J; N=J['nodes']; sk=J['skins'][0]; s.joints=sk['joints']; s.ib=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); s.par={c:i for i,n in enumerate(N) for c in n.get('children',[])}
        s.rest=[(np.array(n.get('translation',[0,0,0]),float),np.array(n.get('rotation',[0,0,0,1]),float),np.array(n.get('scale',[1,1,1]),float)) for n in N]; s.clips={}
        for a in J['animations']:
            ch=[(c['target']['node'],c['target']['path'],acc(a['samplers'][c['sampler']]['input']),acc(a['samplers'][c['sampler']]['output'])) for c in a['channels']]; s.clips[a['name']]=(max(c[2][-1] for c in ch),ch)
        order=[]; [s._walk(i,order) for i in range(len(N)) if i not in s.par]; s.order=order; T=clean(big(name)) if name=='hilde' else big(name); m.tex(name,T,False); L=lum(T); h=blur(L,2.)*.010; gx,gy=slopes(h-blur(h,14.),len(T)/3.2,0); m.tex(name+'_n',pack(np.clip(gx,-.7,.7),np.clip(gy,-.7,.7),np.full(L.shape,.5,np.float32),np.zeros(L.shape,np.float32)),False)
        k=M.GHOST if ghost else M.PLAIN; m.mat(name,k,map=name,nrm=name+'_n',col=col,rough=rough,spec=.04,grain=.22,gscale=320.,bump=.8); m.mat(name+'_hair',k if ghost else M.HAIR,map=name,nrm=name+'_n',col=np.array(col)*1.15,rough=.42,spec=.045,grain=.10,gscale=500.,bump=1.4); m.mat(name+'_skin',k if ghost else M.SKIN,map=name,col=col,rough=.45,spec=.03,grain=.05,gscale=500.); m.mat(name+'_glow',M.GLOW if not ghost else k,map=None,em=(2.2,1.3,.45)); m.mat(name+'_steel',M.METAL,map=name,nrm=name+'_n',col=(1.1,1.05,1.1),rough=.34,spec=.5,grain=.14,gscale=130.)
        V=[]
        for i,me in enumerate(J['meshes']):
            if me['name'] not in parts: continue
            p=me['primitives'][0]; a=p['attributes']; P,Nn,U,Jn,W=[acc(a[q]).astype(float) for q in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]; F=acc(p['indices']).reshape(-1,3).astype(np.int64); W=W/np.maximum(W.sum(1,keepdims=True),1e-9)
            if name=='hilde' and 'face' in me['name']: P[:,2]+=(.013*np.exp(-((P[:,1]-1.3215)/.0045)**2)+.007*np.exp(-((P[:,1]-1.314)/.0045)**2))*np.exp(-(P[:,0]/.024)**2)   # under her nose: a slope, not a shelf that throws a moustache
            V.append((me['name'],)+s._rounder(P,unit(Nn),U,Jn.astype(int),W,F))
        n=0; out=[[] for _ in range(6)]; s.facev=None; mats=[]
        for nm,P,Nn,U,Jn,W,F in V:
            fc='face' in nm
            if fc: s.fuv=(U.min(0),U.max(0)); s.faceP=P
            mt=name+('_face' if fc and face else '_hair' if 'hair' in nm else '_skin' if fc else '_glow' if nm in glow else '_steel' if nm in('hammer','before_spade','cane') else ''); 
            if fc and face: x0,y0,x1,y1=face; U=(U*1024-[x0,y0])/[x1-x0,y1-y0]
            for l,v in zip(out,(P,Nn,U,Jn,W,F+n)): l.append(v)
            mats.append((mt,len(F))); n+=len(P)
        s.P,s.N,s.U,s.Jn,s.W,F=[np.concatenate(l) for l in out]
        if face: m.tex(name+'_face',np.zeros((8,8,4),np.uint8),False); m.mat(name+'_face',M.SKIN if not ghost else k,map=name+'_face',col=col,rough=.45,spec=.03,grain=.045,gscale=600.)
        # skin on hands and neck: wherever the paint is skin coloured
        fm=np.concatenate([np.full(k_,m.mid[a]) for a,k_ in mats]); body=fm==m.mid[name]
        if not ghost: c=T[np.clip((s.U[F].mean(1)[:,1]*len(T)).astype(int),0,len(T)-1),np.clip((s.U[F].mean(1)[:,0]*len(T)).astype(int),0,len(T)-1)]/255.; fm[body&(c[:,0]>.70)&(c[:,0]-c[:,2]>.22)&(c[:,1]<.72)&(c[:,1]>.28)&(c[:,2]>.20)]=m.mid[name+'_skin']
        s.mesh=m.mesh(s.P,s.N,s.U,None,F,fm,None,s.P,dyn=True); s.inst=m.put(s.mesh); s.X=np.eye(4)[:3]; s.F=F; s.lastface=None
    def _walk(s,i,o): o.append(i); [s._walk(c,o) for c in s.J['nodes'][i].get('children',[])]
    def _rounder(s,P,N,U,Jn,W,F,k=.62):
        """every triangle becomes four, and bulges to follow its own shading, so outlines are round"""
        _,w=np.unique(np.round(P*20000).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); A=np.zeros((w.max()+1,3)); np.add.at(A,w,N); Nv=unit(A)[w]; E=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); key=E[:,0]*len(P)+E[:,1]; u,ix,inv=np.unique(key,return_index=True,return_inverse=True); e=E[ix]; a,b=e[:,0],e[:,1]; m=(P[a]+P[b])/2; pa=m-Nv[a]*((m-P[a])*Nv[a]).sum(1,keepdims=True); pb=m-Nv[b]*((m-P[b])*Nv[b]).sum(1,keepdims=True); m2=m*(1-k)+(pa+pb)/2*k; q=inv.reshape(3,-1).T+len(P); F2=np.r_[np.c_[F[:,0],q[:,0],q[:,2]],np.c_[q[:,0],F[:,1],q[:,1]],np.c_[q[:,2],q[:,1],F[:,2]],q]
        jj=np.c_[Jn[a],Jn[b]]; ww=np.c_[W[a],W[b]]/2; o=np.argsort(-ww,1)[:,:4]; r=np.arange(len(o))[:,None]; j2,w2=jj[r,o],ww[r,o]; w2=w2/w2.sum(1,keepdims=True)
        # the same bone twice is fine: the shares still add up
        return np.r_[P,m2],np.r_[N,unit(N[a]+N[b])],np.r_[U,(U[a]+U[b])/2],np.r_[Jn,j2],np.r_[W,w2],F2
    def bones(s,clip,t):
        L,ch=s.clips[clip]; t=t%L; loc=[list(r) for r in s.rest]
        for n,pa,T,V in ch:
            if s.J['nodes'][n].get('name')=='jaw': continue   # her mouth is painted; the one in the model stays shut
            i=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-2)); f=np.clip((t-T[i])/(T[i+1]-T[i]+1e-9),0,1); a,b=V[i],V[i+1]
            if pa=='rotation': b=b if a@b>=0 else -b; q=a*(1-f)+b*f; loc[n][1]=q/np.linalg.norm(q)
            else: loc[n][0 if pa=='translation' else 2]=a*(1-f)+b*f
        return loc
    def pose(s,clip,t,clip2=None,t2=0.,k=0.,turn=None):
        """turn: {bone name: (yaw, pitch) in radians} on top of the move"""
        A=s.bones(clip,t)
        if clip2 and k>0:
            Bb=s.bones(clip2,t2)
            for i in range(len(A)): qa,qb=A[i][1],Bb[i][1]; qb=qb if qa@qb>=0 else -qb; q=qa*(1-k)+qb*k; A[i]=[A[i][0]*(1-k)+Bb[i][0]*k,q/np.linalg.norm(q),A[i][2]*(1-k)+Bb[i][2]*k]
        G={}
        for i in s.order:
            t_,q,sc=A[i]; x,y,z,w=q; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); X=np.eye(4); X[:3,:3]=R*sc; X[:3,3]=t_; g=G[s.par[i]]@X if i in s.par else X; nm=s.J['nodes'][i].get('name','')
            if turn and nm in turn: a,b=turn[nm]; Y=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); Z=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]); g=g.copy(); g[:3,:3]=Y@Z@g[:3,:3]
            G[i]=g
        J=np.stack([G[j]@s.ib[k_] for k_,j in enumerate(s.joints)])[:,:3]; T=np.einsum('vk,vkij->vij',s.W,J[s.Jn]); P=np.einsum('vij,vj->vi',T[:,:,:3],s.P)+T[:,:,3]; N=unit(np.einsum('vij,vj->vi',T[:,:,:3],s.N)); s.m.pose(s.mesh,P,N); s.now=P; s.G={s.J['nodes'][i].get('name',str(i)):G[i] for i in G}
    def stand(s,p,yaw,on=1,fade=1.,scale=1.): c,k=np.cos(yaw)*scale,np.sin(yaw)*scale; s.X=np.array([[c,0,k,p[0]],[0,scale,0,p[1]],[-k,0,c,p[2]]],float); s.m.move(s.inst,s.X,(1,1,1,fade),on)
    def at(s,bone,d=(0,0,0)): q=s.G[bone]@np.r_[np.asarray(d,float),1.]; return s.X[:,:3]@q[:3]+s.X[:,3]
def hilde(m): 
    h=Folk(m,'hilde',('body','before_face','hair','hammer','gloves'),face=(0,737,164,853)); a=game.glb(f'{game.V3}/characters/models/hilde.glb')[2](0)[:,:,:3][737:853,0:164,::-1].copy(); a[30:116,105:]=warm(a[30:116,105:]); h.skin=hildeskin(a); return h
def warm(q,blurry=2.):
    """yellow and green light that is painted on her skin goes back to skin"""
    f=q.astype(np.float32); R,G,B=f[...,0],f[...,1],f[...,2]; c=lambda x: np.clip(x,0,1); m=np.maximum(c((106-(R-G))/14)*c((G-100)/20),c((78-B)/20)*c((G-110)/15)).astype(np.float32); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),blurry)[...,None]; return np.clip(f*(1-m)+np.float32([245,133,99])*m,0,255).astype(np.uint8)
def clean(T):
    """light that is painted into her clothes (a blue stripe, yellow patches) is taken out: here the light is real"""
    T=np.array(T); k=len(T)//1024
    for x,y,w,h in((556,852,58,74),(670,850,50,68),(0,874,40,42),(76,872,40,66)):
        q=T[y*k:(y+h)*k,x*k:(x+w)*k]; R,G,B=[q[...,i].astype(int) for i in range(3)]; m=(((B>R+20)&(B>95))|((R>185)&(G>130)&(B<92))).astype(np.uint8); m=cv2.dilate(m,np.ones((12,12),np.uint8),iterations=2); q[:]=cv2.inpaint(q.copy(),m,12,cv2.INPAINT_TELEA)
    q=T[80*k:192*k,384*k:460*k]; q[:]=warm(q); return T
def hildeskin(a,K=9):
    """her skin without eyes and mouth: soft, freckled, with the soot across her nose"""
    f=a.astype(np.float32)/255; H,W=f.shape[:2]; m=np.zeros((H,W),np.float32); m[5:32,46:121]=1; m[30:64,58:110]=1; sk=E_('ef8461'); f=f*(1-m[...,None])+sk*m[...,None]; f=cv2.GaussianBlur(f,(0,0),3.2); g=cv2.resize(f,(W*K,H*K),interpolation=cv2.INTER_CUBIC); return g
def hildeface(skin,lid=0.,look=(0.,0.),smile=.5,talk=0.,brow=0.,K=9):
    S=skin.shape; y,x=np.mgrid[0:S[0],0:S[1]].astype(np.float32); x=(x+.5)/K; y=(y+.5)/K; px=1/K; C=(skin*np.array([1.02,1.13,1.24],np.float32)).clip(0,1).copy(); H=E_
    def over(c,a): a=np.clip(a,0,1)[...,None]; C[:]=C*(1-a)+np.asarray(c,np.float32)*a
    aa=lambda d,w=1.6: np.clip(.5-d/(px*w),0,1); cxm=83.
    over(H('f6a184'),.55*np.exp(-(((x-cxm)/22)**2+((y-756)*0+(y-20))**2/300))); [over(H('d9523f'),.42*np.exp(-(((x-cxm-d)/9)**2+((y-37)/5.5)**2))) for d in(-23,23)]; over(H('e2674c'),.30*np.exp(-(((x-cxm)/5)**2+((y-38)/3.5)**2)))
    r=np.random.default_rng(4); fx=cxm+r.normal(0,17,90); fy=34+r.normal(0,4.5,90)+np.abs(fx-cxm)*.05; fr=np.zeros_like(x)
    for a,b,q in zip(fx,fy,r.uniform(.25,.60,90)): i=np.s_[max(int((b-2)*K),0):int((b+2)*K),max(int((a-2)*K),0):int((a+2)*K)]; fr[i]=np.maximum(fr[i],aa(np.hypot(x[i]-a,y[i]-b)-q,3.)*.42)
    over(H('b04a2a'),fr); u=(x-88)*.90+(y-33.5)*.45; v=-(x-88)*.45+(y-33.5)*.90; nz=cv2.GaussianBlur(r.normal(0,1,S[:2]).astype(np.float32),(0,0),K*.55); nz/=nz.std(); over(H('4b3029'),np.clip(np.exp(-(u/9.5)**4-(v/2.0)**2)*(.62+.28*nz),0,.8))   # soot
    for cx,out in((cxm-14.2,-1),(cxm+14.2,1)):
        hw=7.3; u=(x-cx)/hw; yc=22.6-.9*u*out; e=np.clip(1-np.abs(u)**2.3,0,1); up=yc-(yc-17.9)*e; lo=yc+(27.0-yc)*np.clip(1-np.abs(u)**2.6,0,1)-smile*.7*e; sh=24.6+(1.6 if smile<.8 else -2.6)*(1-u*u); up_=up*(1-lid)+sh*lid; lo_=lo*(1-lid)+(sh+.15)*lid; ins=np.minimum(y-up_,lo_-y); eye=np.clip(ins/(px*1.4)+.5,0,1)*(np.abs(u)<1)
        over(H('c65a44'),np.exp(-((y-(up-1.4))/1.5)**2)*(np.abs(u)<1.1)*.45*(1+lid*.5)); over(H('7a2c1c'),aa(np.abs(y-(up-2.5+.7*np.abs(u)**3))-.20*(1-np.abs(u)**4),2.5)*(np.abs(u)<.95)*.7); w=np.stack([np.full_like(x,c) for c in H('f5ebe0')],-1); w*=(1-.42*ss(4.5,0.,y-up_)[...,None]*np.array([.7,.95,.85],np.float32)); ix,iy=cx-.25*out+look[0]*2.0,22.5+look[1]*1.2; r_=np.hypot(x-ix,(y-iy)*.95); R=4.0; an=np.arctan2(y-iy,x-ix); fib=.5+.5*np.sin(an*34+2*np.sin(an*5)); dn=ss(-2.5,3.5,y-iy)[...,None]; ir=(H('2c120a')*(1-dn)+H('7e4522')*dn)*(.8+.35*fib*ss(.25,.7,r_/R))[...,None]; ir=ir+(H('c98a45')*(.45*np.exp(-(((x-ix)/2.6)**2+((y-iy-2.1)/1.4)**2)))[...,None]); ir=ir*(1-.78*ss(.8,1.,r_/R))[...,None]*(1-.6*ss(4.,.3,y-up_))[...,None]; a=aa(r_-R,2.)[...,None]; w=w*(1-a)+ir*a; a=aa(r_-1.65,2.)[...,None]; w=w*(1-a)+H('080305')*a
        for dx,dy,rr,al in((-1.3,-1.5,.95,1.),(1.5,1.6,.5,.75)): a=(aa(np.hypot(x-ix-dx,y-iy-dy)-rr,2.)*al)[...,None]; w=w*(1-a)+H('fffaf2')*a
        over(w,eye); th=.62*np.clip(1-.5*np.abs(u-out*.3)**1.5,.2,1); over(H('1a0808'),aa(np.abs(y-up_+th*.3)-th,2.)*(np.abs(u)<1.04))
        for t0,l in((1.0,2.3),(.85,2.),(.68,1.6)): bx=cx+out*t0*hw; ub=t0; by=((22.6-.9*t0)-((22.6-.9*t0)-17.9)*max(1-t0**2.3,0))*(1-lid)+(24.6+(1.6 if smile<.8 else -2.6)*(1-t0*t0))*lid; dy=-1. if lid<.5 or smile>=.8 else .7; k=np.clip(((x-bx)*out*.75+(y-by)*dy*.6)/(l*.93),0,1); over(H('1a0808'),aa(np.hypot(x-bx-out*.75*l*k,y-by-dy*.6*l*k)-.30*(1-k)**.8,2.))
        by=12.4-1.3*np.cos(u*1.3)-brow*1.6+.7*u*out*(1 if brow<0 else .2); tb=.95*(1-ss(.5,1.15,u*out))*ss(-1.15,-.7,u*out)+.10; over(H('7a2a10'),aa(np.abs(y-by)-tb,3.)*(np.abs(u)<1.15)*.95)
    over(H('b5402e'),.65*np.exp(-(((x-cxm-2.5)/1.0)**2+((y-41.3)/.7)**2))); over(H('b5402e'),.65*np.exp(-(((x-cxm+2.5)/1.0)**2+((y-41.3)/.7)**2))); over(H('ffd0b0'),.5*np.exp(-(((x-cxm+.3)/1.5)**2+((y-37.)/1.5)**2)))
    mx,my,mw=cxm,52.6,9.2+3.*smile; u=(x-mx)/mw; cor=-smile*3.4*np.abs(u)**2.2+smile*1.2; op=talk*7.*np.clip(1-u*u,0,1)**.7; top=my+cor-1.25*(np.exp(-((u-.17)/.17)**2)+np.exp(-((u+.17)/.17)**2))-.7*(1-u*u); line=my+cor; bot=line+op+2.7*np.clip(1-(u*1.1)**2,0,1)**.8; inl=np.abs(u)<1; lc=np.stack([np.where(y<line,a,b) for a,b in zip(H('b5463c'),H('d8604c'))],-1)+(.18*np.exp(-(((x-mx+1.5)/3.)**2+((y-line-op-1.4)/.5)**2)))[...,None]; over(lc,np.clip(np.minimum(y-top,bot-y)/(px*2.5)+.5,0,1)*inl*ss(1.,.85,np.abs(u))*.92)
    if talk>.02: over(H('3a0c10'),np.clip(np.minimum(y-line,line+op-y)/(px*2)+.5,0,1)*inl*(op>.2)); over(H('f6eadd'),np.clip(np.minimum(y-line,line+np.minimum(op*.42,2.)-y)/(px*2)+.5,0,1)*(np.abs(u)<.80)*(op>.7)); over(H('c04a44'),np.clip(np.minimum(y-line-op*.62,line+op-y)/(px*4)+.5,0,1)*(np.abs(u)<.55)*(op>.8))
    over(H('3c100c'),aa(np.abs(y-line)-.24*(1-.6*u*u),2.)*inl*(1-min(talk*3,1))); [over(H('8a2e20'),.6*np.exp(-(((x-mx-sg*mw)/.9)**2+((y-my+smile*2.)/.9)**2))) for sg in(-1,1)]
    return np.dstack([np.clip(C*255+.5,0,255),np.full(S[:2],255.)]).astype(np.uint8)
if __name__=='__main__':
    import enlarge,time
    n=enlarge.net()
    for k in CLOSE: t=time.time(); big(k,n); print(k,round(time.time()-t),'s',flush=True)
