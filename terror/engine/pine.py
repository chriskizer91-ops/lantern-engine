"""the three pine woods (10 x 10 m each), from his own engine pieces.  w=pine('B')
   A the fallen giant: a hollow-looking old log with shelf mushrooms, a fox cub asleep.   B the spring among the boulders: a stream, a white-throated dipper on its stone.   C the sunlit gap: an ant hill, foxgloves, a dead tree.
   tools/pinewood.mjs writes the numbers, this gives every surface its picture and its stuff."""
import sys,os,subprocess,json;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from wood import *
KEEP=HERE+'/../places/pine/';READY=os.path.realpath(HERE+'/../places/ready')
DROP_Y=dict(A=-.40,B=.095,C=-.40)     # the painter thinks water stands at 2 cm and that everything below 10 cm is wet: the pool of the spring is let down to there, the dry woods are lifted clear of it
rgb=lambda f:np.ascontiguousarray(cv2.cvtColor(cv2.imread(f,-1),cv2.COLOR_BGRA2RGBA if cv2.imread(f,-1).shape[2]==4 else cv2.COLOR_BGR2RGBA))
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-9,None)**(1/2.4)-.055)
def relief(h,k):
    """how the light should catch it, from how high it is (wraps round)"""
    a=(np.roll(h,1,1)-np.roll(h,-1,1))*k;b=(np.roll(h,1,0)-np.roll(h,-1,0))*k;return np.stack([.5+a,.5+b,np.ones_like(a)],-1)
def cloth(n,seed,octaves):
    """soft random cloth that wraps round. octaves: [(cells across, cells down, how much)]"""
    r=np.random.default_rng(seed);o=np.zeros((n,n),np.float32)
    for a,b,w in octaves:
        g=r.random((b,a)).astype(np.float32);g=np.pad(g,2,mode='wrap');q=cv2.resize(g,((a+4)*(n//a) if n%a==0 else int((a+4)*n/a),(b+4)*(n//b) if n%b==0 else int((b+4)*n/b)),interpolation=cv2.INTER_CUBIC);y,x=int(2*n/b),int(2*n/a);o+=(q[y:y+n,x:x+n]-.5)*w
    return o
def pictures():
    """0 needle bed 1 ripples 2 bark 3 its relief 4 relief of the bed 5 stone 6 its relief 7 pine sprig 8 moss 9 its relief 10 grain 11 bare wood"""
    f=READY+'/pine_pictures.npz'
    if os.path.exists(f):z=np.load(f);return [z[k] for k in sorted(z.files)]
    u8=lambda a:np.concatenate([np.clip(a,0,1)*255,np.full(a.shape[:2]+(1,),255.)],-1).round().astype(np.uint8)
    duff=rgb(KEEP+'duff.webp');d=lin(duff[...,:3]/255.);bed=d*np.float32([.92,.98,1.05]);bed*=.11/(bed@np.float32([.25,.6,.15])).mean();g=(d@np.float32([.25,.6,.15])).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.8)
    rp=cloth(512,3,[(6,6,1.),(13,11,.55),(29,31,.28),(64,64,.12)]);rp=relief(cv2.GaussianBlur(rp,(0,0),1.5),9.);rp[...,:2]=.5+(rp[...,:2]-rp[...,:2].mean((0,1)))*1.0
    n=1024
    # bark: long plates down the trunk (down is down the picture), deep cracks between them, flakes on top
    pl=cloth(n,11,[(9,3,1.),(18,5,.6),(37,9,.3)]);cr=1-np.clip(np.abs(pl)/.06,0,1);fl=cloth(n,12,[(16,48,.7),(64,16,.6),(128,40,.5),(256,128,.4)]);h=np.clip(np.abs(pl)*3.2,0,.7)+fl*.35-cr*.25;b=np.clip(.55+h*.9,.12,1.9);bark=b[...,None]*(np.float32([1.,1.,1.])+cloth(n,13,[(7,5,1.),(20,16,.6)])[...,None]*np.float32([.35,.05,-.25]));bark*=.11/(bark@np.float32([.25,.6,.15])).mean()
    s=cloth(n,21,[(5,5,1.),(11,11,.7),(23,23,.5),(47,47,.4),(96,96,.35),(256,256,.45),(512,512,.3)]);stone=np.clip(.95+s*.8,.2,2)[...,None]*(1+cloth(n,22,[(6,6,1.),(14,14,.6)])[...,None]*np.float32([.18,.03,-.18]));stone*=.16/(stone@np.float32([.25,.6,.15])).mean()
    m=cloth(n,31,[(8,8,.6),(20,20,.6),(48,48,.6),(128,128,.8),(256,256,.9),(512,512,.6)]);moss=np.clip(.9+m*.9,.15,2.2)[...,None]*np.float32([.80,1.12,.52]);moss*=.16/(moss@np.float32([.25,.6,.15])).mean()
    w=cloth(n,41,[(20,3,1.),(60,5,.7),(170,8,.6),(512,24,.4)]);bare=np.clip(1+w*.55,.3,1.8)[...,None]*np.ones(3,np.float32);bare*=.11/bare.mean()
    sp=rgb(KEEP+'sprig.webp').copy();r=sp[...,:1]/255.;sp[...,:3]=np.clip(srgb(np.clip((.56+.92*r)*.55,0,1))*255,0,255).astype(np.uint8)
    a=sp[...,3]>40;q=np.where(a[...,None],sp[...,:3],0).astype(np.float32);wt=cv2.GaussianBlur(a.astype(np.float32),(0,0),3)+1e-3;sp[...,:3]=np.where(a[...,None],sp[...,:3],np.clip(cv2.GaussianBlur(q,(0,0),3)/wt[...,None],0,255)).astype(np.uint8)
    o=[u8(srgb(bed)),u8(rp),u8(srgb(bark)),u8(relief(cv2.GaussianBlur(h.astype(np.float32),(0,0),.8),2.0)),u8(relief(g,2.6)),u8(srgb(stone)),u8(relief(cv2.GaussianBlur(s,(0,0),1.),.9)),sp,u8(srgb(moss)),u8(relief(cv2.GaussianBlur(m,(0,0),.8),1.1)),rgb(KEEP+'grain.webp'),u8(srgb(bare))]
    np.savez(f,**{f'{k:02d}':v for k,v in enumerate(o)});return o
q_=lambda **k:{**dict(kind=PLAIN,map=-1,nrm=-1,bump=-1,cut=0.,col=(1,1,1),em=(0,0,0),rough=.7,spec=.035,trans=0.,bk=1.5,grp=-1,shade=1.),**k}
DUFF,BRK,WOD,STO,MOS,LEA,NEE,SPR,HIGH,FUN,FLO,CRE,WAT,DEW,AMB,HBARK,FARSPR,WNG=range(18)
STUFF=[q_(kind=SOIL,map=0,nrm=4,col=(1,1,1)),q_(kind=BARK,map=2,nrm=3,col=(8.3,8.3,8.3)),q_(kind=BARK,map=11,nrm=3,col=(8.8,8.8,8.8)),q_(kind=ROCK,map=5,nrm=6,col=(6.0,6.0,6.0)),q_(kind=ROCK,map=8,nrm=9,col=(5.6,4.7,6.6)),q_(kind=LEAF,trans=.5,rough=.45),q_(kind=LEAF,trans=.4,rough=.5),q_(kind=LEAF,trans=.45,rough=.55,map=7,cut=.39,col=(1.8,1.8,1.8)),q_(kind=LEAF,trans=.5,rough=.6,map=7,cut=.39,col=(1.8,1.8,1.8),shade=.42),q_(kind=PLAIN,rough=.42,spec=.045),q_(kind=LEAF,trans=.45,rough=.55),q_(kind=PLAIN,rough=.6),q_(kind=WATER),q_(kind=DROP),q_(kind=PLAIN,rough=.12,spec=.05),q_(kind=BARK,map=2,nrm=3,col=(8.3,8.3,8.3),shade=.5),q_(kind=LEAF,trans=.5,rough=.6,map=7,cut=.39,col=(1.8,1.8,1.8),shade=.35),q_(kind=WING,trans=.6,rough=.3)]
def raw(L):
    d=f'{READY}/pine_{L.lower()}/'
    if not os.path.exists(d+'wood.json'):subprocess.run(['node',HERE+'/../tools/pinewood.mjs',L],check=True)
    r=lambda f,t,k=0:(lambda a:a.reshape(-1,k) if k else a)(np.fromfile(d+f,t));return d,json.load(open(d+'wood.json')),r('p.f32',np.float32,3),r('n.f32',np.float32,3),r('c.f32',np.float32,3),r('u.f32',np.float32,2),r('role.u8',np.uint8),r('i.u32',np.uint32,3),r('piece.u16',np.uint16)
def pine(L='B',unit=.0075,leave=(),verbose=True,far=60.):
    """leave: pieces that stay out ('kit' is the fox cub, 'dipper' the bird, or a function of (piece, its place in the list))"""
    t0=time.time();L=L.upper();d,J,P,N,C,U,R,I,pc=raw(L);P=P.copy();lst=J['list'];w=Wood(unit);D.wood_far(w.w,F(far))
    for k,a in enumerate(pictures()):a=np.ascontiguousarray(a);D.wood_tex(w.w,a.shape[1],a.shape[0],p(a),0)
    out=leave if callable(leave) else (lambda q,i:q['piece'] in leave);gone=np.array([bool(out(q,i)) for i,q in enumerate(lst)]);k=~gone[pc];I,pc=I[k],pc[k]
    P[:,1]-=DROP_Y[L];ro=R[I[:,0]];C=C.copy();U=U.copy();name=np.array([q['piece'] for q in lst]);farp=np.array([q['far'] for q in lst],bool)
    cen=P[I].mean(1);mt=np.full(len(I),STO,np.uint16);pick=lambda r:ro==r
    hi=cen[:,1]>1.5;spr=pick(1)&(U[I[:,0],0]<-1.5)
    for r,m in((0,LEA),(1,NEE),(2,BRK),(3,WOD),(4,STO),(5,MOS),(6,FUN),(7,FLO),(8,DUFF),(9,DEW),(10,CRE)):mt[pick(r)]=m
    mt[spr]=SPR;mt[spr&hi]=HIGH;mt[(ro==2)&hi&(cen[:,1]>3)]=HBARK;mt[spr&farp[pc]]=FARSPR;mt[np.isin(pc,np.flatnonzero(name=='brook'))]=WAT;mt[(ro==9)&(U[I[:,0],0]>=11.5)]=AMB;mt[np.isin(pc,np.flatnonzero(name=='spume'))]=AMB
    U[:,0]=np.where((R==1)&(U[:,0]<-1.5),U[:,0]+3,U[:,0])
    # the picture is laid on: flat things from the side they face, trunks wrapped round their own axis. where two ways meet the corner is doubled
    nf=len(I);way=np.zeros(nf,np.int64);UU={}      # way 0 keeps its own
    fn=N[I].mean(1);tri=np.isin(ro,(4,5))|(mt==DUFF);ax=np.abs(fn).argmax(1);way[tri]=1+ax[tri]
    soil=mt==DUFF;isg=np.isin(pc,np.flatnonzero(name=='ground'));way[isg]=2
    cyl=np.zeros((len(P),2),np.float32);barky=np.isin(ro,(2,3))
    for i,q in enumerate(lst):
        if gone[i]:continue
        a,b=q['first'],q['first']+q['count'];m=np.isin(R[a:b],(2,3))
        if m.sum()<8:continue
        X=P[a:b][m]
        if q['piece'] in('pine','snag','sapling','stump','seedling'):o=np.array([q['x'],0,q['z']]);z=np.array([0,1.,0])
        else:o=X.mean(0);z=np.linalg.eigh(np.cov((X-o).T.astype(float)))[1][:,-1];z=z*np.sign(z[np.abs(z).argmax()])
        x=np.cross(z,[0,0,1.] if abs(z[2])<.9 else [1.,0,0]);x/=np.linalg.norm(x);y=np.cross(z,x);v=X-o;rr=np.hypot(v@x,v@y);r=max(float(np.median(rr)),.004);r=min(r,.9);c=np.zeros((b-a,2),np.float32);c[m,0]=np.arctan2(v@y,v@x)*r;c[m,1]=v@z;cyl[a:b]=c;q['girth']=r
    gi=np.array([q.get('girth',1.) for q in lst]);cu=cyl[I][...,0];sp=(cu.max(1)-cu.min(1))>np.pi*gi[pc];way[barky]=4;wrap=barky&sp
    # corners: (point, way) pairs; for a trunk's seam the low side moves once round
    w3=np.repeat(way[:,None],3,1);w3=np.where(wrap[:,None]&(cu<(0)),5,w3);key=I.astype(np.int64)*6+w3;uq,inv=np.unique(key.ravel(),return_inverse=True);vi,wa=uq//6,uq%6;Q=P[vi];uv=U[vi].copy();big=np.zeros(len(vi));gv=np.ones(len(P),np.float32)
    for i,q in enumerate(lst):gv[q['first']:q['first']+q['count']]=q.get('girth',1.)
    for a,(i,j) in((1,(2,1)),(2,(0,2)),(3,(0,1))):m=wa==a;uv[m]=Q[m][:,[i,j]]
    m=wa==4;uv[m]=cyl[vi[m]];m=wa==5;uv[m]=cyl[vi[m]];uv[m,0]+=2*np.pi*gv[vi[m]]
    I2=inv.reshape(-1,3);size=np.ones(len(vi),np.float32);vm=np.zeros(len(vi),np.int64);vm[I2.ravel()]=np.repeat(mt,3)
    for k,s in((DUFF,1/1.6),(BRK,1/.62),(HBARK,1/.62),(WOD,1/.5),(STO,1/.55),(MOS,1/.32)):size[vm==k]=s
    uv*=size[:,None];cc=C[vi].copy()
    # the needle bed: brighter and darker in big soft patches, mossy where the noise says so
    g=vm==DUFF;grain=pictures()[10];s=lambda x,z,k:grain[(z*k*512).astype(int)%512,(x*k*512).astype(int)%512]/255.
    if g.any():
        x,z=Q[g,0],Q[g,2];a=s(x+.212*z,z-.17*x,.47);b=s(x+.212*z,z-.17*x,4.08);mo=np.clip((a[:,0]*.72+b[:,0]*.32-.5)/.22,0,1);mo=(mo*mo*(3-2*mo))[:,None];cc[g]=((.62+.74*a[:,1:2])*(1-mo)+mo*(.5+b[:,1:2])*np.float32([1.0,1.45,.30]))*.95
        if J.get('stream'):
            uu=U[vi[g]];sh=1-np.clip((uu[:,1]-.05)/.36,0,1);wet=np.clip((uu[:,0]+.118)/.131,0,1)*sh;cc[g]=cc[g]*(1-wet[:,None])+wet[:,None]*np.float32([.85,.80,.55])*(.35+.8*b[:,:1])
    NN=N[vi];NN=NN/(np.linalg.norm(NN,axis=1,keepdims=True)+1e-12)
    M=(Mat*len(STUFF))()
    for m,q in zip(M,STUFF):
        for k,v in q.items():
            if k in('col','em'):getattr(m,k)[:]=list(v)
            else:setattr(m,k,v)
    D.wood_mats(w.w,len(STUFF),M);cut=np.array([q['cut']>0 for q in STUFF]);o=np.argsort(cut[mt],kind='stable');ns=int((~cut[mt]).sum());I3=np.ascontiguousarray(I2[o],np.uint32);mm=np.ascontiguousarray(mt[o],np.uint16)
    D.wood_scene(w.w,len(Q),p(f32(Q)),p(f32(NN)),p(f32(cc)),p(f32(uv)),len(I3),p(I3),p(mm),ns);w.commit();w.P=Q;w.J=J;w.dir=d;w.letter=L;w.count=len(I3);w.pieces=lst;w.raw=(P,N,C,U,R);w.facepiece=pc[o]
    if verbose:print(f'pine wood {L}: {len(I3):,} triangles, {len(Q):,} corners, {time.time()-t0:.1f}s',flush=True)
    return w
def piece(w,name,k=0):
    """one modelled thing taken out of the wood, to move by hand: corners, directions, colours, triangles"""
    q=[(i,q) for i,q in enumerate(w.pieces) if q['piece']==name and not q['far']][k];i,q=q;P,N,C,U,R=w.raw;a,b=q['first'],q['first']+q['count'];d=w.dir;I=np.fromfile(d+'i.u32',np.uint32).reshape(-1,3);pc=np.fromfile(d+'piece.u16',np.uint16);return P[a:b].copy(),N[a:b].copy(),C[a:b].copy(),U[a:b].copy(),(I[pc==i]-a).astype(np.uint32),q
