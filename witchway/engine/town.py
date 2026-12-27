"""Wickhollow, the village of the game, in film detail.   T=Town(moon)
   every wall, roof, lamp and plant stands where Christopher's game puts it; only how finely it is made is new"""
import numpy as np,cv2,os,time,game,plants,props
from scipy.spatial import cKDTree
from shapes import *
from relief import ss,blur,lum,wallpaper,sheet,WALL,R as RELIEF
from paths import B
import moon as M
V=game.village()['world']
def remap(a,x,y,how=cv2.INTER_LINEAR,**k):
    """cv2.remap for lists of any length"""
    x=np.asarray(x,np.float32); n=x.size
    if x.ndim==2 and max(x.shape)<30000: return cv2.remap(a,x,np.asarray(y,np.float32),how,**k)
    m=-(-n//30000)*30000; X,Y=np.zeros((2,m),np.float32); X[:n]=x.ravel(); Y[:n]=np.asarray(y,np.float32).ravel(); o=cv2.remap(a,X.reshape(-1,30000),Y.reshape(-1,30000),how,**k); return o.reshape((m,)+a.shape[2:])[:n].reshape(x.shape+a.shape[2:])
def noise2(x,z,s,seed=0,o=4):
    """soft uneven numbers over the ground, about -1..1"""
    r=np.random.default_rng(seed); g=r.normal(0,1,(256,256)).astype(np.float32); out=0; a=1.
    for i in range(o): out=out+a*remap(g,((x/s*2**i+17.3*i)%254).astype(np.float32).reshape(-1,1),((z/s*2**i+5.1*i)%254).astype(np.float32).reshape(-1,1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP).reshape(np.shape(x)); a*=.5
    return out/1.6
def sample(a,u,v,wrap=True):
    """picture a at 0..1 places"""
    h,w=a.shape[:2]; x=u*w-.5; y=v*h-.5
    if wrap: x=x%w; y=y%h
    n=x.size; k=int(np.ceil(n/30000)); m=np.zeros(k*30000,np.float32); X=m.copy(); X[:n]=x.ravel(); Y=m.copy(); Y[:n]=y.ravel(); q=remap(a.astype(np.float32),X.reshape(k,30000),Y.reshape(k,30000),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP if wrap else cv2.BORDER_REPLICATE); return q.reshape((k*30000,)+a.shape[2:])[:n].reshape(np.shape(x)+a.shape[2:])
def split(A,F,want,rounds=14):
    """cut triangles until no edge is longer than want(middle, direction it faces). A: P3 N3 U2 and more, side by side; neighbours stay joined"""
    for _ in range(rounds):
        E=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); key=E[:,0].astype(np.int64)*len(A)+E[:,1]; u,ix,inv=np.unique(key,return_index=True,return_inverse=True); e=E[ix]; a,b=A[e[:,0]],A[e[:,1]]; L=np.linalg.norm(a[:,:3]-b[:,:3],axis=1); cut=L>want((a[:,:3]+b[:,:3])/2,a[:,3:6]+b[:,3:6])*1.35
        if not cut.any(): break
        nid=np.full(len(u),-1,np.int64); nid[cut]=len(A)+np.arange(cut.sum()); A=np.r_[A,((a+b)*.5)[cut]]; m=nid[inv].reshape(3,-1).T; n=(m>=0).sum(1); out=[F[n==0]]
        f=F[n==3]; q=m[n==3]; out+=[np.c_[f[:,0],q[:,0],q[:,2]],np.c_[q[:,0],f[:,1],q[:,1]],np.c_[q[:,2],q[:,1],f[:,2]],q]
        for k in range(3):
            r=np.roll(np.arange(3),-k); s=(n==1)&(m[:,k]>=0); f=F[s][:,r]; p=m[s][:,k]; out+=[np.c_[f[:,0],p,f[:,2]],np.c_[p,f[:,1],f[:,2]]]
            s=(n==2)&(m[:,k]<0); f=F[s][:,r]; p=m[s][:,r]; out+=[np.c_[p[:,2],p[:,1],f[:,2]],np.c_[f[:,0],f[:,1],p[:,2]],np.c_[f[:,1],p[:,1],p[:,2]]]
        F=np.concatenate(out).astype(np.int64)
    return A,F
def rims(P,F,U,ang=.80):
    """points along every outer edge or corner: near them nothing is pushed in or out, so nothing tears"""
    _,w=np.unique(np.round(P*500).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); fn=unit(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])); E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; t=np.tile(np.arange(len(F)),3); W=np.sort(w[E],1); key=W[:,0]*(w.max()+1)+W[:,1]; o=np.argsort(key,kind='stable'); k=key[o]; first=np.r_[True,k[1:]!=k[:-1]]; g=np.cumsum(first)-1; cnt=np.bincount(g); st=np.where(first)[0]; bad=cnt!=2; two=np.where(cnt==2)[0]; a,b=o[st[two]],o[st[two]+1]; d=(fn[t[a]]*fn[t[b]]).sum(1); um=lambda i: U[E[i]][np.arange(len(i))[:,None],np.argsort(w[E[i]],1)]; duv=np.abs(um(a)-um(b)).max((1,2)); bad[two]=(d<ang)|(duv>.004); e=E[o[st[np.where(bad)[0]]]]; A,Bb=P[e[:,0]],P[e[:,1]]; L=np.linalg.norm(A-Bb,axis=1); n=np.maximum((L/.03).astype(int),1)+1; i=np.repeat(np.arange(len(e)),n); q=np.concatenate([np.linspace(0,1,j) for j in n]); return A[i]+(Bb[i]-A[i])*q[:,None]
def smoothnormals(P,F,N0,k=1.):
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P)
    for i in range(3):
        for j in range(3): N[:,j]+=np.bincount(F[:,i],fn[:,j],len(P))
    N=unit(N); s=(N*N0).sum(1)<0; N[s]*=-1; return unit(N*k+N0*(1-k)) if np.isscalar(k) else unit(N*k[:,None]+N0*(1-k[:,None]))
def shaped(P,N,U,F,H,wrap,want,fade=.10,lift=0.):
    """a flat piece of town, cut fine and pushed into relief"""
    rim=rims(P,F,U); A,F2=split(np.c_[P,N,U],F,want); p,n,u=A[:,:3],unit(A[:,3:6]),A[:,6:8]; k=ss(0,fade,cKDTree(rim).query(p,workers=4)[0]); h=sample(H,u[:,0],u[:,1],wrap); w=np.unique(np.round(p*500).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); d=np.stack([np.bincount(w,n[:,j])/np.bincount(w) for j in range(3)],1)[w]; d=np.where((d*n).sum(1,keepdims=True)>.8,unit(d),n)   # points on the same spot move together, or edges open
    p2=p+d*((h-lift)*k)[:,None]; return p2,smoothnormals(p2,F2,n,.25+.75*k),u,F2,h
CENTRE=np.array([0.,1.5,0.])
def want_(near,far=.16,reach=13.):
    def f(c,n):
        d=np.linalg.norm((c-CENTRE)[:,[0,2]],axis=1); t=near*(1+np.clip(d-reach,0,20)*.45); away=(unit(n[:,:3])*(c-CENTRE)).sum(1)>2.5; return np.where(away,far,np.minimum(t,far))
    return f
class Town:
    def __init__(s,m,fine=1.,say=False,far=True,clear=(),paths=()):
        s.clear=clear; s.paths=paths   # paths: where someone walks (x z, x z ...), no grass there
        s.m=m; s.t=time.time(); s.say=say; s.mats(); s.lamps=[]; s.flames=[]; s.log('paintings'); s.walls(fine); s.log('walls'); s.street(fine); s.log('street'); s.ironwork(); s.log('iron'); m.commit(); s.green(); s.log('green')
        if far: s.far(); s.log('far')
        m.commit()
    def log(s,k):
        if s.say: print(f'{k} {time.time()-s.t:.1f}s',flush=True)
    def mats(s):
        m=s.m
        for k in('path','roof','stone','rock','plank','bark','moss','grass'): m.tex(k,np.array(game.big(k))); m.tex(k+'_n',wallpaper(k)[0])
        c,n,s.sheeth=sheet(); m.tex('sheet',np.array(c),False); m.tex('sheet_n',np.array(n),False); t=m.mat
        t('street',map='path',nrm='path_n',col=(1.05,1.02,1.12),rough=.40,spec=.045,bump=1.1,grain=.10,gscale=90.); m.mats[m.mid['street']].flags=1
        t('earth',map='grass',nrm='grass_n',col=(.55,.58,.52),rough=.95,bump=1.,grain=.35,gscale=45.); t('roof',map='roof',nrm='roof_n',col=(1.7,1.5,1.75),rough=.42,spec=.05,bump=1.1,grain=.14,gscale=70.); t('stone',map='stone',nrm='stone_n',col=(1.15,1.12,1.22),rough=.62,bump=1.2,grain=.22,gscale=80.)
        t('rock',map='rock',nrm='rock_n',col=(1.15,1.1,1.2),rough=.62,bump=1.3,grain=.25,gscale=60.); t('plank',map='plank',nrm='plank_n',col=(1.0,.88,.80),rough=.60,bump=1.2,grain=.20,gscale=110.); t('bark',map='bark',nrm='bark_n',col=(.75,.68,.66),rough=.85,bump=1.4,grain=.30,gscale=60.)
        t('front',map='sheet',nrm='sheet_n',cut=.5,col=(1.12,1.08,1.10),rough=.62,bump=1.,self=.10,grain=.16,gscale=130.); m.mats[m.mid['front']].flags=2; t('iron',col=(.030,.026,.034),rough=.40,spec=.10,grain=.16,gscale=120.); t('steel',M.METAL,col=(.42,.40,.42),rough=.30,spec=.5,grain=.10,gscale=90.)
        t('leaf',M.LEAF,rough=.45,spec=.035,trans=.55); t('needle',M.LEAF,rough=.6,spec=.03,trans=.25); t('petal',M.LEAF,rough=.5,spec=.03,trans=.6); t('moonpetal',M.LEAF,rough=.42,spec=.03,trans=.75,em=(0,0,0),grain=.05,gscale=400.); t('glowbit',M.GLOW,em=(.8,.8,.8)); t('pane',M.GLOW,em=(3.4,3.4,3.4)); t('flat',rough=.8); t('gold',M.METAL,col=(.80,.52,.20),rough=.28,spec=.5,grain=.06,gscale=200.)
        t('castle',col=(.020,.018,.036),rough=.9); t('hill',col=(.020,.028,.028),rough=1.); t('window',M.GLOW,em=(2.2,1.15,.34)); t('water',M.WATER)
    def solids(s,H):
        """cut-out pictures (house fronts) on their own, so rays that hit anything else are quick"""
        P,N,U,C,F,Mt=H.out(); a=Mt.astype(str)=='front'
        for q in(a,~a): v,i=np.unique(F[q],return_inverse=True); s.m.put(s.solid((P[v],N[v],U[v],C[v],i.reshape(-1,3),Mt[q])))
    def trodden(s,x,z,r=.32):
        for L in s.paths:
            for a,b in zip(L[:-1],L[1:]):
                a,b,q=np.array(a),np.array(b),np.array([x,z]); t=np.clip((q-a)@(b-a)/max((b-a)@(b-a),1e-9),0,1)
                if np.hypot(*(q-a-(b-a)*t))<r: return True
        return False
    def clearing(s,o):
        """whole flowers and leaves that would stand in the camera's way (s.clear: x y z r) are left out"""
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        P,N,U,C,F,Mt=o; soft=np.isin(Mt.astype(str),('leaf','petal','moonpetal','grass')); near=np.zeros(len(P),bool)
        for x,y,z,r in s.clear: near|=((P-np.array([x,y,z]))**2).sum(1)<r*r
        if not (soft&near[F].any(1)).any(): return o
        E=F[soft]; g=connected_components(coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,2]])),(len(P),)*2),False)[1]; bad=np.zeros(g.max()+1,bool); bad[np.unique(g[E[near[E].any(1)]])]=1; k=~(soft&bad[g[F[:,0]]]); return P,N,U,C,F[k],Mt[k]
    def solid(s,o,dyn=False):
        """dyn: it moves in the film, so its light is made fresh for every picture and never remembered from where it was"""
        o=o if isinstance(o,tuple) else o.out(); o=s.clearing(o) if len(s.clear) else o
        P,N,U,C,F,Mt=o if isinstance(o,tuple) else o.out(); names,i=np.unique(Mt.astype(str),return_inverse=True); return s.m.mesh(P,N,U,C,F,np.array([s.m.mid[k] for k in names])[i],dyn=dyn)
    def walls(s,fine):
        W=game.walls(); P0,F0,k,N0=W['P'],W['F'],W['kind'],unit(W['N'].astype(float)); U0=W['UV'].astype(float); fk=k[F0[:,0]]; s.flowers=[]
        def part(sel): f=F0[sel]; v,i=np.unique(f,return_inverse=True); return P0[v].astype(float),N0[v],U0[v],i.reshape(-1,3)
        H=Heap(); d=lambda k: np.load(f'{RELIEF}/{k}_h.npy').astype(np.float32); col=lambda p,n,lo=.86,a=.16: 1+a*noise2(p[:,0]+p[:,1]*.7,p[:,2]+p[:,1]*.9,1.1,3)[:,None]*np.ones(3)
        # house fronts (not the painted forest at the edge: that grows for real now)
        P,N,U,F=part((fk==4)); U=U/62.5; keep=~((U[F][:,:,1].min(1)*2944>1586)&(U[F][:,:,1].max(1)*2944<2192)&(U[F][:,:,0].max(1)*2048<1300)); F=F[keep]; p,n,u,f,h=shaped(P,N,U,F,s.sheeth,False,want_(.024/fine)); H.add(p,n,f,'front',col(p,n,a=.07),u); s.flowerbeds(p,n,u,f)
        P,N,U,F=part(fk==5); p,n,u,f,h=shaped(P,N,U,F,d('roof'),True,want_(.036/fine)); H.add(p,n,f,'roof',col(p,n,a=.22),u)
        P,N,U,F=part((fk==6)|(fk==8)); p,n,u,f,h=shaped(P,N,U,F,d('stone'),True,want_(.026/fine),.05); moss=np.clip(noise2(p[:,0],p[:,2]+p[:,1],.7,9)*.6+n[:,1]*.55-.25+(h<.012)*.25,0,1)[:,None]; H.add(p,n,f,'stone',col(p,n)*(1-moss*.75)+np.array([.45,.70,.28])*moss*.75,u)
        P,N,U,F=part((fk==1)|(fk==10)); H.add(P,N,F,'plank',col(P,N,a=.15),U*[.55,1.1]); P,N,U,F=part(fk==0); H.add(P,N,F,'bark',(1,1,1),U); P,N,U,F=part(fk==7); H.add(P,N,F,'iron',(1,1,1),U)
        P,N,U,F=part(fk==3); 
        if len(F): H.add(P,N,F,'stone',(1,1,1),P[:,[0,2]]/2.6)
        # loose rock: painted from its three sides
        P,N,U,F=part(fk==2); A,F=split(np.c_[P,N],F,want_(.05/fine)); p=A[:,:3]; n=unit(A[:,3:6]); dn=.018*noise2(p[:,0]+p[:,1],p[:,2]-p[:,1],.22,5,5); p=p+n*dn[:,None]; n=smoothnormals(p,F,n,.7); q=p[F].reshape(-1,3); m=n[F].reshape(-1,3); fn=np.abs(m.reshape(-1,3,3).mean(1)); ax=np.repeat(fn.argmax(1),3); uv=np.where((ax==0)[:,None],q[:,[2,1]],np.where((ax==1)[:,None],q[:,[0,2]],q[:,[0,1]]))*.60; ms=np.clip(noise2(q[:,0],q[:,2],.6,12)*.7+m[:,1]*.5-.2,0,1)[:,None]; H.add(q,m,np.arange(len(q)).reshape(-1,3),'rock',col(q,m)*(1-.6*ms)+np.array([.5,.8,.3])*.6*ms,uv)
        f=F0[fk==9]; props.railings(H,P0,U0/62.5,f); s.solids(H)
    def flowerbeds(s,p,n,u,f):
        """wherever a wall painting shows purple flowers, real ones grow out of it"""
        r=np.random.default_rng(5); a=game.picture('sheet')[:,:,:3].astype(np.float32)/255; R,G,Bl=[cv2.GaussianBlur(a[:,:,i],(0,0),1.6) for i in range(3)]; mg=ss(.05,.16,np.minimum(R,Bl)-G); mg[1586:2192,:1300]=0; mg[2482:2775,1045:1530]=0; mg[:20]=0; w=cv2.GaussianBlur(mg,(0,0),3.); q=sample(w,u[:,0],u[:,1],False); see=((p-CENTRE)*n).sum(1)<0; roofy=sample((ss(.02,.10,R-G)*(1-ss(.18,.3,Bl))).astype(np.float32),u[:,0],u[:,1],False); area=np.bincount(f.ravel(),np.repeat(np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1)/6,3),len(p))
        ok=see&(np.abs(n[:,1])<.6)&(q>.30); den=np.where(ok,(q-.25)*620*area,0); k=r.poisson(np.clip(den,0,3)); i=np.repeat(np.arange(len(p)),k); s.beds=(p[i],n[i]); H=Heap(); c=sample(np.dstack([R,G,Bl]),u[i,0],u[i,1],False); b=p[i]+n[i]*(r.uniform(.0,.10,len(i))*q[i])[:,None]+r.normal(0,.014,(len(i),3)); w=r.uniform(0,1,(len(i),1)); co=(np.array([.34,.02,.22])*(1-w)+np.array([.50,.06,.52])*w)*r.uniform(.5,1.35,(len(i),1)); half=r.uniform(0,1,len(i))<.48; fl=np.where(half)[0]; plants.blossoms(H,b[fl]+n[i][fl]*.02,unit(n[i][fl]+r.normal(0,.45,(len(fl),3))+[0,.25,0]),r.uniform(.020,.036,len(fl)),co[fl],r,5); lf=np.where(~half)[0]; lf=np.r_[lf,lf]; g=r.uniform(.5,1.35,(len(lf),1)); leaves(H,'leaf',b[lf]-n[i][lf]*.01+r.normal(0,.012,(len(lf),3)),unit(n[i][lf]*.8+r.normal(0,.7,(len(lf),3))+[0,-.15,0]),n[i][lf]+[0,.5,0],r.uniform(.03,.06,len(lf)),r.uniform(.010,.017,len(lf)),plants.LEAF_,.7,.3,np.array([.022,.050,.026])*g,np.array([.050,.090,.040])*g,ao=.8)
        s.log(f'{len(fl)} wall flowers, {len(lf)} leaves'); s.m.put(s.solid(H))
    def ground(s,x,z): h=game.ground(); return remap(h.astype(np.float32),((np.asarray(x,np.float32)+20)/.2).reshape(-1,1),((np.asarray(z,np.float32)+20)/.2).reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(np.shape(x))
    def street(s,fine):
        mt=game.b64(V['mat'],np.uint8).reshape(512,512,4)[:,:,:3].astype(np.float32)/255; path=cv2.GaussianBlur(mt[:,:,0],(0,0),1.); ao=game.b64(V['ao'],np.uint8).reshape(400,400).astype(np.float32)/255; hp=np.load(RELIEF+'/path_h.npy').astype(np.float32); hg=np.load(RELIEF+'/grass_h.npy').astype(np.float32); at=lambda a,x,z: remap(a,((x+20)/40*a.shape[1]-.5).astype(np.float32),((z+20)/40*a.shape[0]-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); hh=cv2.GaussianBlur(game.ground().astype(np.float32),(0,0),.7); H=Heap()
        s.path=lambda x,z: at(path,np.asarray(x,np.float32).reshape(-1,1),np.asarray(z,np.float32).reshape(-1,1)).reshape(np.shape(x))
        for st,isfine in((.10,0),(.021/fine,1)):
            n=int(40/st)+1; x=np.linspace(-20,20,n).astype(np.float32); X,Z=np.meshgrid(x,x); pk=at(path,X,Z); wob=noise2(X,Z,.5,21,3).astype(np.float32); k=ss(.38,.60,pk+wob*.07); base=remap(hh,(X+20)/.2,(Z+20)/.2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); u=X/3.3; v=Z/3.3; h=sample(hp,u,v); sag=.012*noise2(X,Z,1.6,8,3); lump=.030*noise2(X,Z,.35,2,4)+sample(hg,X/2.7,Z/2.7)*1.2+.02; Y=base+(h-.012+sag)*k+lump*(1-k)-(0 if isfine else .018)
            gx=np.gradient(Y,st,axis=1); gz=np.gradient(Y,st,axis=0); N=np.dstack([-gx,np.ones_like(Y),-gz]); N/=np.linalg.norm(N,axis=2,keepdims=True); big=cv2.dilate((path>.10).astype(np.uint8),np.ones((9,9))).astype(np.float32); near=at(big,X,Z)>.5; q=near[:-1,:-1]
            q=q if isfine else ~cv2.erode(q.astype(np.uint8),np.ones((5,5))).astype(bool); a,b=np.where(q); i=a*n+b; F=np.r_[np.c_[i,i+n,i+1],np.c_[i+1,i+n,i+n+1]]; vi,F=np.unique(F,return_inverse=True); F=F.reshape(-1,3); X1,Z1,Y1,K1=[c.ravel()[vi] for c in(X,Z,Y,k)]; low=(h.ravel()[vi]<.009); ms=np.clip(noise2(X1,Z1,.9,33)*.8-.15,0,1)*np.where(low,1.,.12); ms=(ms*K1)[:,None]; tint=(1+.18*noise2(X1,Z1,1.7,6))[:,None]*np.ones(3); C=np.c_[tint*(1-ms*.8)+np.array([.38,.62,.22])*ms*.8,.45+.55*at(ao,X1[:,None],Z1[:,None]).ravel()]; mk=np.where(K1[F].mean(1)>.5,'street','earth'); U=np.where((K1>.5)[:,None],np.c_[X1,Z1]/3.3,np.c_[X1,Z1]/2.7); fe=K1[F]; mix=(fe.max(1)>.5)&(fe.min(1)<=.5)
            P1=np.c_[X1,Y1,Z1]; N1=N.reshape(-1,3)[vi]; # triangles on the border get corners of their own, so the wallpaper does not smear
            U=np.c_[X1,Z1]/3.3; ge=mk=='earth'; e=F[ge]; ev,ei=np.unique(e,return_inverse=True); H.add(P1,N1,F[~ge],'street',C,U); H.add(P1[ev],N1[ev],ei.reshape(-1,3),'earth',C[ev],np.c_[X1,Z1][ev]/2.7)
        s.m.put(s.solid(H)); w=V['water'][0]; hw=Heap(); quads(hw,'water',[[[8,-1.45,-20],[8,-1.45,0],[20,-1.45,0],[20,-1.45,-20]]]); s.m.put(s.solid(hw))
    def lamp(s,p,c,r=.05,fog=1.,flick=0.,kind='lamp'): s.lamps.append(dict(p=np.array(p,float),c=np.array(c,float),r=r,fog=fog,flick=flick,kind=kind))
    def ironwork(s):
        H=Heap(); pl=game.plants(); WARM=np.array([1.,.50,.16]); aim={(-7.1,1.35):(1,-.35),(6.9,-3.9):(-1,.1),(6.35,5.6):(-1,-.35),(9.75,-8.55):(-1,.35),(16.6,-10.95):(-1,0),(16.9,-15.4):(-1,.4)}
        for i,n in enumerate(pl['name']):
            p=pl['P'][i]; w,h=pl['S'][i]
            if n=='vlamp':
                d=aim.get((round(float(p[0]),2),round(float(p[2]),2)),(-1,0)); yaw=np.arctan2(-d[1],d[0]); o,q=props.lamppost(yaw,h); gy=s.ground(p[0],p[2]); H.put(o,place((p[0],gy-.02,p[2]))); q=q+[p[0],gy-.02,p[2]]; s.lamp(q,WARM*4.6,.06,1.,1.); s.flames.append((q-[0,.05,0],.11,'lamp'))
            elif n=='vlantern':
                c=np.array([p[0],p[1]+h*.42,p[2]]); o=min(V['lights'],key=lambda l: np.linalg.norm(np.array(l['p'])-c) if l['k']=='lantern' else 9e9)['p']; dirs={-9.51:(-.90,0,.43),.87:None,10.35:(1,0,.2),-9.31:None}; d=[v for k,v in dirs.items() if abs(k-p[0])<.05][0]
                if d is None: tp=props.lantern(H,c,.52,.12,chain=.55 if p[0]>0 else .30)
                else: props.bracket(H,c,d)
                s.lamp(c,WARM*(1.7 if p[0]!=.87 else 2.1),.045,.8,1.); s.flames.append((c-[0,.04,0],.085,'lamp'))
            elif n=='goldcross': X=place(p,0.); g=Heap(); box(g,'gold',(0,h/2,0),(.028,h/2,.028),bevel=.008); box(g,'gold',(0,h*.66,0),(w*.42,.028,.028),bevel=.008); [lathe(g,'gold',[(0,-.04),(.036,-.02),(.042,0),(.036,.02),(0,.04)],12,c=c) for c in((-w*.44,h*.66,0),(w*.44,h*.66,0),(0,h+.02,0))]; s.m.put(s.solid(g,True),X)   # on its own: against the sky, remembered light would smear behind it
            elif n=='anvil': H.put(props.anvil(),place((p[0]+.02,s.ground(p[0],p[2]),p[2]),-.55))
            elif n=='angel' or n.startswith('g_'):
                P,N,U,F=props.carved(n,w,h,.62 if n=='angel' else .30,.6 if n=='angel' else .55,.003 if n=='g_low' else .012); fl=-1 if pl['flip'][i] else 1; to=np.array([1.2,0,6.])-p; yaw=np.arctan2(to[0],to[2])*(.8 if n=='angel' else .55); g=Heap(); g.add(P*[fl,1,1],N*[fl,1,1],F if fl>0 else F[:,::-1],'carved',(1,1,1),U); gy=s.ground(p[0],p[2]); H.put(g,place((p[0],gy-.05,p[2]),yaw))
        s.m.tex('atlas',np.dstack([props.atlas()[1],np.full(props.atlas()[1].shape[:2],255,np.uint8)]),False); s.m.mat('carved',map='atlas',col=(1.5,1.5,1.6),rough=.75,grain=.30,gscale=70.)
        for c in V['candles']: lathe(H,'wax',[(0,0),(.028,0),(.030,.01),(.027,.02),(.026,.12),(.022,.128),(.010,.122),(0,.12)],16,(.85,.72,.52),c=(c[0],c[1]-.02,c[2])); s.lamp((c[0],c[1]+.20,c[2]),WARM*.55,.03,.7,1.); s.flames.append((np.array([c[0],c[1]+.115,c[2]]),.06,'candle'))
        s.m.mat('wax',M.SKIN,rough=.4,spec=.03,em=(.05,.02,.005)); s.m.put(s.solid(H))
        for l in V['lights']:
            c=np.array(l['c'])**1.8; c=c/c.max()
            if l['k']=='window': s.lamp(l['p'],WARM*[1,1.05,.95]*1.5*l['i'],.28,.35,0.,'window')
            elif l['k']=='wall': s.lamp(l['p'],WARM*1.5*l['i'],.06,.8,1.,'wall')
            elif l['k']=='forge': s.lamp(l['p'],np.array([1.,.27,.05])*4.2,.22,.9,2.,'forge')
            elif l['k']=='heat': s.lamp(l['p'],np.array([1.,.30,.07])*1.3,.30,.3,2.,'forge')
    def green(s):
        m=s.m; pl=game.plants(); r=np.random.default_rng(11); put=lambda k,p,yaw,sc,t=None: m.put(k,place(p,yaw,sc),(1,1,1,1) if t is None else (*t,1)); s.ids={}; s.bushes=[]
        sp=[s.solid(plants.spruce(i)) for i in range(4)]; tf=[s.solid(plants.tuft(i,H=.34 if i<5 else .46,n=70 if i<5 else 46,c0=[(.024,.044,.034),(.030,.050,.026),(.034,.046,.022)][i%3],c1=[(.075,.125,.085),(.11,.16,.06),(.15,.16,.07)][i%3])) for i in range(9)]; bs=[s.solid(plants.bush(i,*[(1.6,1.,.95),(1.35,1.1,.9),(1.5,.95,.9),(1.4,.95,.8)][i])) for i in range(4)]; iv=[s.solid(plants.ivy(i)) for i in range(4)]
        fe=[s.solid(plants.fern(i)) for i in range(3)]; hx=[s.solid(plants.hartstongue(i)) for i in range(3)]; mn=[s.solid(plants.mantle(i)) for i in range(2)]; lv=[s.solid(plants.lavender(i)) for i in range(2)]; ro=s.solid(plants.rose(1)); s.sp=sp; s.tf=tf; s.fe=fe
        dirs=np.stack([np.sin(np.arange(16)*np.pi/8),np.zeros(16),np.cos(np.arange(16)*np.pi/8)],1)
        def wallward(p): o=m.probe(np.tile(p,(16,1)),dirs); d=np.where(o[:,0]<0,9e9,o[:,0]); i=int(d.argmin()); return (d[i],o[i,4:7]) if d[i]<1.6 else (None,None)
        for i,n in enumerate(pl['name']):
            p=pl['P'][i].astype(float); w,h=pl['S'][i]; y=r.uniform(0,6.28)
            if n.startswith('spruce'):
                if np.hypot(p[0]-7,p[2]-19)<4.6 or np.hypot(p[0]-9.5,p[2]-12.4)<.8: continue
                put(sp[int(n[-1])],(p[0],s.ground(p[0],p[2])-.05,p[2]),y,(w/3.3,h/6.3,w/3.3),(1,1,1.08))
            elif n.startswith('tuft'):
                if s.trodden(p[0],p[2]): continue
                k=int(n[-1]); g=s.ground(p[0],p[2]); put(tf[k],(p[0],g-.01,p[2]),y,max(h/.36,.7)*r.uniform(.9,1.2))
            elif n.startswith('bush'):
                if np.hypot(p[0]-3.71,p[2]-12.)<.1: p=p-[.30,0,0]   # a step back from the gate, or her cloak goes through it
                s.bushes.append((p,put(bs[int(n[-1])],(p[0],s.ground(p[0],p[2])-.05,p[2]),r.choice([0,np.pi])+r.uniform(-.5,.5),(w/1.55,h/1.0,w/1.55))))
            elif n.startswith('ivy'):
                d,nn=wallward(p-[0,h*.3,0]); 
                if d is None: d,nn=0.,np.array([0,0,1.])
                q=p-(-nn)*0; put(iv[int(n[-1])],p+unit(nn*[1,0,1])*(.03 if d<.03 else 0),np.arctan2(nn[0],nn[2]),(w/.35,h,1.2))
            elif n=='maidenhair': put(fe[i%3],(p[0],s.ground(p[0],p[2]),p[2]),y,max(h/.30,.8))
            elif n=='harts_tongue': put(hx[i%3],(p[0],s.ground(p[0],p[2]),p[2]),y,max(h/.30,.8))
            elif n=='ladys_mantle': put(mn[i%2],(p[0],s.ground(p[0],p[2]),p[2]),y,max(h/.30,.8))
            elif n=='lavender': put(lv[i%2],(p[0],s.ground(p[0],p[2]),p[2]),y,1.35)
            elif n=='nightrose': put(ro,(p[0],s.ground(p[0],p[2]),p[2]),y,1.25)
            elif n=='flowers':
                d,nn=wallward(p); 
                if d is not None and d<1.6: hh=Heap(); k=int(w*h*260); a=unit(np.cross([0,1,0],nn)); q=np.c_[r.normal(0,.22,k)*w,r.normal(0,.20,k)*h]; b=p-nn*(-.0)+a*q[:,:1]+np.array([0,1,0])*q[:,1:]-nn*(d-.03)+nn*r.uniform(0,.13,(k,1)); nf=k//2; ww=r.uniform(0,1,(nf,1)); plants.blossoms(hh,b[:nf],unit(nn+r.normal(0,.45,(nf,3))),r.uniform(.022,.040,nf),(np.array([.34,.02,.20])*(1-ww)+np.array([.50,.05,.42])*ww)*r.uniform(.5,1.3,(nf,1)),r,5); g=r.uniform(.5,1.3,(k-nf,1)); leaves(hh,'leaf',b[nf:],unit(nn+r.normal(0,.8,(k-nf,3))),nn+[0,.5,0],.05,.015,plants.LEAF_,.7,.3,np.array([.022,.05,.026])*g,np.array([.05,.09,.04])*g); m.put(s.solid(hh))
        # more grass where the ground is bare earth, thickest along the edge of the stones
        k=26000; x=r.uniform(-19.8,19.8,k); z=r.uniform(-19.8,19.8,k); q=s.path(x,z); dens=np.where(q>.42,0,.30+.9*ss(.02,.25,q)); ok=r.uniform(0,1,k)<dens*(.55+.45*noise2(x,z,2.2,17)); x,z=x[ok],z[ok]; gy=s.ground(x,z); up=m.probe(np.c_[x,gy+.02,z],(0,1,0)); free=((up[:,0]<0)|(up[:,0]>1.2))&~np.array([bool(s.trodden(a,b)) for a,b in zip(x,z)]); lo=gy>-1.3
        for a,b,g in zip(x[free&lo],z[free&lo],gy[free&lo]): put(tf[r.integers(0,9)],(a,g-.012,b),r.uniform(0,6.28),r.uniform(.45,1.05))
        s.log(f'{(free&lo).sum()} more tufts'); s.herbs=[(e['n'],np.array([e['x'],s.ground(e['x'],e['z']),e['z']],float)) for e in V['herbs']]
    def far(s):
        """past the edge of the game's map: hills full of spruces, and the castle under the moon"""
        r=np.random.default_rng(2); n=260; x=np.linspace(-260,260,n); X,Z=np.meshgrid(x,x); d=np.hypot(X,Z); hh=ss(17,60,np.maximum(np.abs(X),np.abs(Z)))*(3+6*noise2(X,Z,60,4))+ss(60,240,d)*(16+20*noise2(X,Z,95,8)); a=np.arctan2(X,-Z); keep=np.exp(-((a+.24)/.16)**2)*np.exp(-((d-150)/42)**2); hh=hh+keep*34; inner=np.maximum(np.abs(X),np.abs(Z))<19.; hh=np.where(inner,-3.,hh-.25); s.hh=hh.astype(np.float32); gx=np.gradient(hh,x[1]-x[0],axis=1); gz=np.gradient(hh,x[1]-x[0],axis=0); N=unit(np.dstack([-gx,np.ones_like(hh),-gz])); i=np.arange(n*n).reshape(n,n); F=np.r_[np.c_[i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[:-1,1:].ravel()],np.c_[i[:-1,1:].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel()]]; H=Heap(); H.add(np.dstack([X,hh,Z]).reshape(-1,3),N.reshape(-1,3),F,'hill'); s.m.put(s.solid(H)); hill=lambda x_,z_: remap(s.hh,((x_+260)/520*(n-1)).astype(np.float32).reshape(-1,1),((z_+260)/520*(n-1)).astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR).ravel()
        k=5200; q=19.5+np.abs(r.uniform(0,1,k))**1.7*190; a=r.uniform(0,6.283,k); x_,z_=np.cos(a)*q*1.2,np.sin(a)*q*1.2; ok=(np.maximum(np.abs(x_),np.abs(z_))>20.4)&~((np.abs(x_-11)<3.2)&(z_>0)&(z_<60))&~((np.abs(x_+8)<2.2)&(z_>0)&(z_<40)); az=np.arctan2(x_,-z_); ok&=~((np.abs(az+.24)<.10)&(np.hypot(x_,z_)>128)); ok&=np.hypot(x_-7,z_-23.5)>8.5; ok&=~((x_>0)&(x_<9)&(z_>17)&(z_<34));   # the opening looks through here
        x_,z_=x_[ok],z_[ok]; g=hill(x_,z_)
        for a,b,c in zip(x_,z_,g): f=np.hypot(a,b); sc=r.uniform(.85,1.7)*(1+f/260); s.m.put(s.sp[r.integers(0,4)],place((a,c-.3,b),r.uniform(0,6.28),(sc*.95,sc*1.15,sc*.95)),(.8,.85,1.,1))
        s.castle(hill)
    def castle(s,hill):
        az,ds=-.24,150.; c=np.array([np.sin(az)*ds,0,-np.cos(az)*ds]); c[1]=float(hill(c[:1],c[2:])[0])-3; r=np.random.default_rng(7); H=Heap(); side=np.array([np.cos(az),0,np.sin(az)]); fw=np.array([-np.sin(az),0,np.cos(az)])
        def win(p,w,h): q=p+fw*.12; quads(H,'window',[[q-side*w,q+side*w,q+side*w+[0,h,0],q-side*w+[0,h,0]]],np.full(3,r.uniform(.35,1.)))
        def tower(x,z,R,h0,h1,roof): b=c+side*x-fw*z; lathe(H,'castle',[(R*1.12,h0-14),(R*1.05,h0),(R,h0+2),(R,h1-2.4),(R*1.22,h1-1.4),(R*1.24,h1),(R*1.10,h1)],16,c=b); lathe(H,'castle',[(R*1.32,h1-.1),(R*1.0,h1+roof*.22),(R*.45,h1+roof*.62),(.09,h1+roof),(.0,h1+roof+.1)],16,c=b); tube(H,'castle',[b+[0,h1+roof,0],b+[0,h1+roof+R*.9,0]],.07,5); [win(b+fw*R*1.0+side*r.uniform(-.35,.35)*R+[0,r.uniform(h0+3,h1-4),0],.16+.05*R,.75) for _ in range(int(1+R*.9)) if h1-h0>7]
        def hall(x,z,wx,wz,h,roof):
            b=c+side*x-fw*z; X=np.c_[side*wx,np.array([0,h/2+7,0]),-fw*wz,b+[0,h/2-7,0]]; g=Heap(); box(g,'castle',(0,0,0),(1,1,1)); H.put(g,X); p=[b+side*sx*wx*1.06-fw*sz*wz*1.06+[0,h,0] for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))]; t0,t1=b-side*wx*1.0+[0,h+roof,0],b+side*wx*1.0+[0,h+roof,0]; quads(H,'castle',[[p[0],p[1],t1,t0],[p[2],p[3],t0,t1],[p[1],p[2],t1,t1],[p[3],p[0],t0,t0]])
            for i in range(int(wx*.8)): win(b+fw*wz+side*r.uniform(-.8,.8)*wx+[0,r.uniform(2.5,h-2.5),0],.22,1.)
        hall(0,0,9,5,17,8); hall(-13,1,6,4,11,5); hall(14,2,7,4,12,6); tower(-8.5,-2,2.6,0,27,13); tower(8,-3,2.2,0,24,12); tower(1.5,3,3.4,0,36,17); tower(-19,0,2.4,0,18,10); tower(21,0,2.6,0,20,11); tower(-3.5,-5,1.3,0,21,9); tower(12.5,3,1.6,0,30,12); tower(-14,4,1.5,0,25,11); s.m.put(s.solid(H)); s.keep=c
