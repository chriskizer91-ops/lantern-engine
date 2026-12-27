"""the Honeysuckle Tower as a film set, in the light painter.  w=tset('gold'); x=w.shot(cam,W,H,spp,lit=(W//2,H//2)); picture=film(x,ex)
   metres; the Tower stands at 0,0,0, its gate looks to +z (the lantern road runs from z=48 to z=267); skull at y 141..246, z 40; star wheel y 140..258, z -10"""
import sys,os,json,re,math,time;L=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,L)
S='/tmp/claude-0/s/342291951561/scratchpad';PA=S+'/painter';F=os.path.realpath(L+'/../..');MY=F+'/work/tower'
from wood import *
from wood import D,p,f32,F as _f
import glb
FF=ct.c_float
TD=PA+'/terror/places/ready/tower'
def az(a,e):a,e=math.radians(a),math.radians(e);return (math.sin(a)*math.cos(e),math.sin(e),-math.cos(a)*math.cos(e))
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(max((x-a)/(b-a),0.),1.))
def tkinds(J):
    K=[]
    for i,m in enumerate(J['mats']):
        t=lambda k:int(m[k][1:]) if m.get(k) else -1
        n=m['name'];q=dict(kind=PLAIN,map=t('map'),nrm=t('normal'),bump=-1,cut=m.get('alphaTest') or 0.,col=(m.get('color') or [1,1,1])[:3],em=(0,0,0),rough=m.get('rough') or .8,spec=.03,trans=0.,bk=0.,grp=-1,shade=1.)
        if (m.get('metal') or 0)>.5:q.update(kind=METAL)
        elif q['cut']>0:q.update(kind=LEAF,trans=.5,rough=.7)
        elif 'foliage' in n or 'honey lips' in n or 'coral' in n or 'pollen' in n or 'petals' in n.lower():q.update(kind=LEAF,trans=.45,rough=.5)
        elif n=='bone':q.update(kind=BONE,rough=.6)
        elif n in('crystal','Lilac growth'):q.update(kind=CRYS,em=(.40,.12,.95),grp=2)
        elif n in('Amethyst heart','Star opal','amethyst','ice'):q.update(rough=.14,spec=.05,em=(.8,.25,1.7) if n!='Star opal' else (.12,1.3,1.0),grp=2)
        elif n in GLOW:
            q.update(em=GLOW[n],grp=2)
            if n in GCOL:q['col']=GCOL[n]
        if m.get('transparent') and q['kind']==PLAIN and q['grp']<0:q.update(kind=-1)
        lo=n.lower();c=next((v for k,v in DET if k in lo),0)
        if c and q['cut']==0 and q['kind']!=CRYS and q['grp']<0:q['bk']=float(c)
        if n in('mist',) or 'erMaterial'==n.strip():q.update(kind=-1)
        K.append(q)
    return K
DET=[('moss',104),('bone',105),('petals',106),('coral',106),('honey lips',106),('brass',103),('electrum',103),('gold',103),('metal',103),('verdigris',103),('copper',103),('bark',101),('wood',101),('timber',101),('buttress',101),('cambium',101),('vine',101),('masonry',102),('slate',102),('basalt',102),('granite',102),('obsidian',110),('schist',102),('matte',102),('marble',102),('tile',102),('rubble',102)]
WARM=(3.0,1.55,.50);GCOL={'Candle amber':(.9,.62,.30),'Amber vessel':(.60,.34,.13)};GLOW={'lamp':(4.,2.1,.7),'aura':WARM,'Candle amber':(3.6,2.6,1.7),'Amber vessel':(11.,9.5,6.5),'Lantern panes':(3.6,1.9,.62),'Violet panes':(1.5,.5,2.6),'pane':(3.4,4.2,13.),'Violet glass':(2.2,.8,4.2),'glowMush':(1.1,.35,1.9),'glowWitch':(1.1,.35,1.9),'runeWitch':(1.1,.35,1.9)}
def glasses(J):
    """32 of the 46 road lanterns have a lid floating over nothing: give each the glass and bars of a finished one"""
    im={o['id']:[np.array(o['mw']).reshape(4,4).T@a for a in np.fromfile(f"{TD}/m{o['id']}.im",np.float32).reshape(-1,4,4).transpose(0,2,1)] for o in J['objs'] if o['id'] in(87,91,94,95,96,97,98)};lid=np.array([a[:3,3] for a in im[91]]);have=np.array([a[:3,3] for a in im[87]]);out={k:[] for k in im}
    whole=[l for l in lid if np.hypot(*(have-l)[:,[0,2]].T).min()<.3];L=np.array([l for l in whole if l[1]<4.2][0])
    for l in lid:
        if np.hypot(*(have-l)[:,[0,2]].T).min()<.3:continue
        for k in(87,94,95,96,97,98):
            for a in im[k]:
                if np.hypot(a[0,3]-L[0],a[2,3]-L[2])<1.2:b=a.copy();b[:3,3]+=l-L;out[k].append(b)
    return out
def roots(v,f,K=(.62,)*10+(.64,.74,.90,.96)):
    """the crown's skull: the hidden roots of the two horns came out again through the brow on both sides of the seal. their first 14 rings are drawn together (K: how much), so that they stay inside the bone. gives the corners, those that moved, and those of the bone"""
    rings=len(K);from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    u,at=np.unique(np.round(v,3),axis=0,return_inverse=True);at=at.ravel();g=at[f.astype(np.int64)];e=np.sort(np.concatenate([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]),1);e,c=np.unique(e,axis=0,return_counts=True);A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(u),)*2);A=(A+A.T).tocsr();part=connected_components(A,False)[1];big=np.argsort(-np.bincount(part));o=v.copy();moved=[]
    for h in big[1:3]:
        d=np.full(len(u),rings);now=np.zeros(len(u));now[np.unique(e[c==1])]=1;now*=part==h;d[now>0]=0      # the ring number: how many edges from the open end
        for i in range(1,rings):n=(A@now>0)&(d==rings);d[n]=i;now=n.astype(float)
        for i in range(rings):m=np.where(d[at]==i)[0];q=v[m].mean(0);o[m]=q+(v[m]-q)*np.float32(K[i]);moved+=[m] if i<12 else []
    return o,np.concatenate(moved),np.where(part[at]==big[0])[0]
def brow(v,moved,bone):
    """the bone that lay under the roots kept their darkness in the bounced light: it takes the light of the open bone nearest to it. (corners, corners like them)"""
    from scipy.spatial import cKDTree
    q=cKDTree(v[moved]).query(v[bone])[0]*2.04;a=bone[q<1.6];b=bone[(q>2.2)&(q<9)];return a,b[cKDTree(v[b]).query(v[a])[1]]
def spike(side):
    """the crown's outermost spike and its opal were swallowed by the horn: the same two, leaned forward until they stand before it"""
    a=math.radians(22);b=np.array([side*11.27,193.06,22.05]);M=np.eye(4);M[:3,:3]=[[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]];M[:3,3]=b-M[:3,:3]@b+[0,0,1.];return M
SPIKES={161:{9:-1,19:1},162:{3:-1,7:1}}
def tload(drop=None,K=None,mend=False):
    """drop(name,(x,y,z)): True for a plant, stone … that shall not be there. mend: horn roots and outermost crown spikes put right (f3 and f4)"""
    J=json.load(open(TD+'/scene.json'));K=K or tkinds(J);w=Wood(.25);D.wood_far(w.w,FF(1600.));n=0
    while os.path.exists(f'{TD}/t{n}.png'):a=np.ascontiguousarray(cv2.cvtColor(cv2.imread(f'{TD}/t{n}.png',-1),cv2.COLOR_BGRA2RGBA if cv2.imread(f'{TD}/t{n}.png',-1).shape[2]==4 else cv2.COLOR_BGR2RGBA));D.wood_tex(w.w,a.shape[1],a.shape[0],p(a),0 if n in(0,7,8,9) else 1);n+=1
    M=(Mat*len(K))()
    for m,q in zip(M,K):
        for k,v in q.items():
            if k in('col','em'):getattr(m,k)[:]=list(v)
            else:setattr(m,k,max(v,0) if k=='kind' else v)
    D.wood_mats(w.w,len(K),M);P,N,C,U,I,mt=[],[],[],[],[],[];base=0
    more=glasses(J);w.like=[];green=np.fromfile(f'{TD}/m67.im',np.float32).reshape(-1,4,4)[:,3,[0,2]]      # where the far sequoias have needles: 3 of the 17 trunks have none and are shrunk to a point (not dropped, the baked light counts the vertices)
    for o in J['objs']:
        q=K[o['mat']];i=o['id']
        if q['kind']<0 or o['name'].startswith('Sky of'):continue
        rd=lambda e,k:np.fromfile(f"{TD}/m{i}.{e}",np.float32).reshape(-1,k);v=rd('3p',3);f=np.fromfile(f'{TD}/m{i}.i',np.uint32).reshape(-1,3);nn=rd('3n',3) if o['has']['n'] else np.zeros_like(v);c=rd('3c',3) if o['has']['c'] else np.ones_like(v);u=rd('2u',2) if o['has']['u'] else np.zeros((len(v),2),np.float32);X=np.array(o['mw']).reshape(4,4).T;XX=[X];tint=None
        if i==79:r=(np.arange(290,dtype=np.uint32)[:,None]*291+np.arange(290,dtype=np.uint32)).ravel();f=np.stack([r,r+291,r+1,r+291,r+292,r+1],1).reshape(-1,3)      # the ground: in the file 3360 of its 84100 squares are missing (holes) and as many are there twice
        if o['inst']:
            im=rd('im',16).reshape(-1,4,4).transpose(0,2,1);XX=[X@a for a in im]
            XX+=more.get(i,[])
            if o.get('ic') and os.path.exists(f'{TD}/m{i}.ic'):tint=rd('ic',3)
        if mend and i==116:q_=roots(v,f);w.like.append([a+base for a in brow(v,*q_[1:])]);v=q_[0]
        for j,A in enumerate(XX):
            if mend and j in SPIKES.get(i,()):A=spike(SPIKES[i][j])@A;w.like.append((np.arange(len(v))+base,np.arange(len(v))+base-len(v)))
            if drop and o['inst'] and drop(o['name'],A[:3,3]):continue
            try:R=np.linalg.inv(A[:3,:3]).T
            except np.linalg.LinAlgError:continue
            P.append(f32((v*0 if o['name']=='giant_sequoia_far' and not any(np.hypot(a-A[0,3],b-A[2,3])<1 for a,b in green) else v)@A[:3,:3].T+A[:3,3]));z=nn@R.T;N.append(f32(z/(np.linalg.norm(z,axis=1,keepdims=True)+1e-12)));C.append(c if tint is None or j>=len(tint) else c*tint[j]);U.append(u);I.append(f+np.uint32(base));mt.append(np.full(len(f),o['mat'],np.uint16));base+=len(v)
    P,N,C,U,I,mt=map(np.concatenate,(P,N,C,U,I,mt));cut=np.array([q['cut']>0 for q in K]);o=np.argsort(cut[mt],kind='stable');I,mt=I[o],mt[o];ns=int((~cut[mt]).sum());I=np.ascontiguousarray(I,np.uint32);w.count=len(I)
    D.wood_scene(w.w,len(P),p(f32(P)),p(f32(N)),p(f32(C)),p(f32(U)),len(I),p(I),p(np.ascontiguousarray(mt)),ns);w.commit();w.P=P[:,:1];w.nv=len(P);w.blk={};w.K=K;D.wood_nmats.argtypes=[ct.c_void_p];D.wood_ntex.argtypes=[ct.c_void_p];return w
# trees that would stand between the lens of the wide view and the Tower
GONE=[(199,286),(190,270),(181,367),(169,307),(166,237)]
def cleared(n,a):return n.startswith('giant_') and any(abs(a[0]-x)<4 and abs(a[2]-z)<4 for x,z in GONE)
def bake(w,name,rays=14,rounds=2):
    f=f'{MY}/light_{name}.npy';w.put()
    if os.path.exists(f):
        E=np.load(f)
        for a,b in getattr(w,'like',()):E[a]=E[b]
        D.wood_putE(w.w,p(f32(E)));return
    t=time.time();D.wood_bake(w.w,rays,rounds);E=np.zeros((w.nv,9),np.float32);D.wood_getE(w.w,p(E));np.save(f+'.tmp.npy',E);os.replace(f+'.tmp.npy',f);print(f'bounced light {name} {time.time()-t:.0f}s',flush=True)
def mist(sig=0.,y=0.,h=20.,torn=0.,size=60.,t=0.,wob=0.,haze=0.,hsize=120.):D.wood_mist(*[FF(v) for v in(sig,y,h,torn,size,t,wob,haze,hsize)])
def spot(c=None,d=(0,1,0),r=120.,soft=40.,base=0.):D.wood_spot(0 if c is None else 1,p(f32(c if c is not None else (0,0,0))),p(f32(d)),FF(r),FF(soft),FF(base))
def sunface(d=None,c=(0,0,0),deg=.6,halo=1.):D.wood_sunface(0 if d is None else 1,p(f32(d if d is not None else (0,1,0))),p(f32(c)),FF(math.cos(math.radians(deg))),FF(halo))
def front(on=0,y=0.,w=30.,dark=0.,light=1.):D.wood_front(int(on),*[FF(v) for v in(y,w,dark,light)])
def env(a=None,e0=-.3,e1=1.57,k=1.,kr=1.):
    D.wood_env2(0,0,None,FF(0),FF(0),FF(0),FF(0))      # the sharp piece belongs to one sky only
    if a is None:D.wood_env(0,0,None,FF(0),FF(0),FF(1),FF(1))
    else:a=f32(a);D.wood_env(a.shape[1],a.shape[0],p(a),FF(e0),FF(e1),FF(k),FF(kr))
def plate(a=None,k=1.):
    if a is None:D.wood_plate(0,0,None,FF(1))
    else:a=f32(a);D.wood_plate(a.shape[1],a.shape[0],p(a),FF(k))
def sunsees(w,P,d):P=f32(P).reshape(-1,3);o=np.zeros(len(P),np.float32);D.wood_sunsees(w.w,len(P),p(P),p(f32(d)),p(o));return o
def shotz(w,cam,W,H,spp,lit,looks=2):
    """picture and its depth (distance, how much is not sky, number of the moving thing + 1)"""
    z=np.zeros((H,W,3),np.float32);D.wood_zout(p(z));x=w.shot(cam,W,H,spp,lit=lit,looks=looks);D.wood_zout(None);return x,z
def smear(x,z,ca,cb,moved=None,taps=17):
    """moved: {thing number: 4x4 how it moved while the shutter was open}"""
    H,W=x.shape[:2];o=np.zeros_like(x);M=np.zeros((5,12),np.float32);M[:]=np.eye(4)[:3].ravel()
    for k,m in (moved or {}).items():M[k]=np.asarray(m)[:3].ravel()
    D.wood_smear(W,H,p(f32(x)),p(z),p(ca),p(cb),p(M),taps,p(o),os.cpu_count());return o
def film(x,ex=1.,sat=1.05,tint=(1,1,1),con=1.,toe=0.):
    """light to picture: soft shoulder, no bloom, no grain, no dark corners (the finisher does those)"""
    x=np.maximum(x*ex,0)*np.float32(tint);m=x.max(2,keepdims=True)+1e-9;l=(x*np.float32([.25,.62,.13])).sum(2,keepdims=True);k=np.clip((m-1.2)/14.,0,1)**.7*.72;x=x*(1-k)+l*1.12*k
    if con!=1.:x=.18*(x/.18)**con
    a,b,c,d,e=2.51,.03,2.43,.59,.14;y=x*.62;y=np.clip((y*(a*y+b))/(y*(c*y+d)+e),0,1);l=(y*np.float32([.25,.62,.13])).sum(2,keepdims=True);y=np.clip(l+(y-l)*sat,0,1)**(1/2.2)
    if toe:y=y*(1-toe)+toe*y*y*(3-2*y)
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def unfilm(rgb,ex=1.):
    """picture (0..255) back to light, for skies and backgrounds taken from the page: film(unfilm(x)) = x"""
    y=np.clip(np.asarray(rgb,np.float32)/255.,0,.985)**2.2;a,b,c,d,e=2.51,.03,2.43,.59,.14;A=a-y*c;B=b-y*d;C=-y*e;return (-B+np.sqrt(np.maximum(B*B-4*A*C,0)))/(2*A)/.62/ex
class Fly:
    """keys [t, x,y,z, tx,ty,tz, fov, roll] followed smoothly"""
    def __init__(s,K,soft=1.):
        from scipy.interpolate import PchipInterpolator,CubicSpline
        K=np.array(K,float);s.C=CubicSpline(K[:,0],K[:,1:],bc_type='natural') if len(K)>2 else (lambda t,a=K:a[0,1:]+(a[1,1:]-a[0,1:])*(t-a[0,0])/(a[1,0]-a[0,0]))
    def __call__(s,t,**k):q=s.C(t);return look(q[:3],q[3:6],q[6],roll=q[7],**k)
def addmats(w,A):
    M=(Mat*len(A))()
    for m,q in zip(M,A):
        for k,v in q.items():
            if k in('col','em'):getattr(m,k)[:]=list(v)
            else:setattr(m,k,v)
    D.wood_addmats.argtypes=[ct.c_void_p,ct.c_int,ct.c_void_p];return D.wood_addmats(w.w,len(A),M)
def turn(yaw=0.,pitch=0.,roll=0.):
    c,q=math.cos,math.sin;return np.array([[c(yaw),0,q(yaw)],[0,1,0],[-q(yaw),0,c(yaw)]])@np.array([[1,0,0],[0,c(pitch),-q(pitch)],[0,q(pitch),c(pitch)]])@np.array([[c(roll),-q(roll),0],[q(roll),c(roll),0],[0,0,1]])
def place(at,yaw=0.,pitch=0.,roll=0.,size=1.):M=np.eye(4);M[:3,:3]=turn(yaw,pitch,roll)*size;M[:3,3]=at;return M
def putthing(w,k,v,f,M):
    """a thing in its own space put into the world by M (4x4)"""
    v=v.copy();R=M[:3,:3];s=np.cbrt(np.linalg.det(R));v[:,3:6]=v[:,3:6]@(R/s).T;v[:,:3]=v[:,:3]@R.T+M[:3,3];w.thing(k,v,f);I=f32(np.linalg.inv(M)[:3]);D.wood_own(k,p(I))
class Ship:
    """the brig Tradewind (x to port, y up, z to the bow; deck at y 0, 25 m long). gems glow with w.gain(5,…)"""
    GEMS=[(0,3.7,-4.78),(0,3.7,3.31)]
    def __init__(s,w,file=PA+'/ship/brig-film.glb'):
        J,O,I=glb.read(file);b=dict(kind=PLAIN,map=-1,nrm=-1,bump=-1,cut=0.,col=(1,1,1),em=(0,0,0),rough=.8,spec=.04,trans=0.,bk=0.,grp=-1,shade=1.);base=D.wood_nmats(w.w);t0=D.wood_ntex(w.w);more=[]
        for x in I:a=np.ascontiguousarray(cv2.cvtColor(x,cv2.COLOR_BGRA2RGBA if x.shape[2]==4 else cv2.COLOR_BGR2RGBA));D.wood_tex(w.w,a.shape[1],a.shape[0],p(a),0)
        T=lambda i:t0+J['textures'][i]['source']
        for m in J['materials']:
            r=m['pbrMetallicRoughness'];n=m['name'];q=dict(b,rough=r.get('roughnessFactor',1.),col=tuple(r.get('baseColorFactor',(1,1,1,1))[:3]))
            if 'baseColorTexture' in r:q['map']=T(r['baseColorTexture']['index'])
            if 'normalTexture' in m:q['nrm']=T(m['normalTexture']['index'])
            if r.get('metallicFactor',1)>.5:q.update(kind=METAL,rough=min(q['rough'],.34),bk=108.)
            if m.get('alphaMode')=='MASK':q['cut']=m['alphaCutoff']
            if n in('canvas','flag'):q.update(kind=LEAF,trans=.42,bk=109.)
            if n in('hull','deck','wood'):q['bk']=107.
            if n in('hull','deck','wood','parts','band'):q['col']=tuple(np.array(q['col'])*np.array([.62,.60,.66]))
            if n=='gem':q.update(kind=CRYS,map=-1,col=(1.,.62,.20),em=(26.,10.5,2.4),grp=5,rough=.12,bk=4.5)
            more.append(q)
        assert addmats(w,more)==base;V,Fc,n=[],[],0
        for o in O:v=np.zeros((len(o['p']),12),np.float32);v[:,:3]=o['p'];v[:,3:6]=o['n'];v[:,6:9]=o['c'];v[:,9:11]=o['u'];v[:,11]=100+base+o['mat'];V.append(v);Fc.append(o['f']+n);n+=len(v)
        s_=V[11];assert len(O)==15 and s_[:,2].max()<-12.3;s_[:,11]=100+base+O[13]['mat'];s_[:,6:9]*=np.float32([.75,.6,.5]);s_[:,9]=s_[:,2]*.38;s_[:,10]=s_[:,1]*.38      # the rudder is a white metal plate in the file: the ship's dark planks instead
        from scipy.interpolate import PchipInterpolator as Q_      # the knobs on the rail posts have only 11 x 7 points: turned again, round, in the same outline
        for k0 in(*range(11568,12781,101),13511,13612,13713,13814,13957,14100):
            q=V[3][k0:k0+77].copy();x0,z0=(q[:,0].min()+q[:,0].max())/2,(q[:,2].min()+q[:,2].max())/2;g_=q[0:14:2];t_,u_=np.linspace(0,6,25),np.linspace(0,2*np.pi,49);R_,Y_=Q_(range(7),np.hypot(g_[:,0]-x0,g_[:,2]-z0)),Q_(range(7),g_[:,1]);T_,U_=[a.ravel() for a in np.meshgrid(t_,u_,indexing='ij')];r_,dr,dy=R_(T_),R_(T_,1),Y_(T_,1);v=np.repeat(q[:1],len(T_),0);v[:,:3]=np.stack([x0+r_*np.cos(U_),Y_(T_),z0+r_*np.sin(U_)],1);d_=np.stack([dy*np.cos(U_),-dr,dy*np.sin(U_)],1);v[:,3:6]=d_/(np.linalg.norm(d_,axis=1,keepdims=True)+1e-9)
            i_=(np.arange(24)[:,None]*49+np.arange(48)).ravel();V[3][k0:k0+77,:3]=q[0,:3];V.append(v);Fc.append(np.concatenate([np.stack([i_,i_+49,i_+1],1),np.stack([i_+1,i_+49,i_+50],1)])+n);n+=len(v)
        s.v=np.concatenate(V);s.f=np.concatenate(Fc).astype(np.uint32);s.O=O
    def put(s,w,k,M):putthing(w,k,s.v,s.f,M);s.M=M
    def lamps(s,k=1.,fog=0.,M=None):M=s.M if M is None else M;return [(tuple(M[:3,:3]@np.array(g)+M[:3,3]),.55,(34.*k,14.5*k,4.2*k),fog) for g in s.GEMS]
GOLD=dict(sun=az(208,9),sunc=(36.,16.,5.2),sunr=.010,sky=(.30,.40,1.02),gnd=(.20,.15,.26),fogc=(.25,.23,.47),sig=.0007,fogh=.009,g=.68,skyglow=.10)
class Petals:
    """blossom leaves in the wind: n of them in a box that repeats, so that it is full wherever the lens goes"""
    def __init__(s,n=700,box=(60,40,60),size=(.10,.24),seed=3,cols=((.95,.78,.45),(.95,.55,.55),(.80,.52,.95),(.96,.90,.80))):
        g=np.random.default_rng(seed);s.n=n;s.b=np.array(box,float);s.q=g.random((n,3))*s.b;s.sz=g.uniform(*size,n);s.ph=g.random((n,6))*2*np.pi;s.sp=g.uniform(.6,1.5,(n,3));s.c=np.array(cols)[g.integers(0,len(cols),n)]*g.uniform(.75,1.1,(n,1))
        u=np.linspace(-1,1,4);a,b=np.meshgrid(u,u,indexing='ij');wd=.62*np.sqrt(np.clip(1-a**2,0,1))+.06;s.P=np.stack([b*wd,.28*a*a+.22*b*b,a],-1).reshape(-1,3);k=[]
        for i in range(3):
            for j in range(3):p0=i*4+j;k+=[(p0,p0+1,p0+4),(p0+1,p0+5,p0+4)]
        s.f=np.array(k)
    def put(s,w,k,t,centre,wind=(2.2,-.5,1.1),clear=.8,seen=None,near=9.):
        """centre: the middle of the box (the lens, or a place). near: a leaf that would look bigger than this (its size over its distance) shrinks the closer it comes, so none is ever a big hard hexagon before the lens"""
        c=np.asarray(centre,float);P=s.q+np.asarray(wind)*t*s.sp.mean(1,keepdims=True)+np.stack([np.sin(t*1.3*s.sp[:,j]+s.ph[:,j]) for j in range(3)],1)*np.array([.7,.35,.7]);P=(P-c+s.b/2)%s.b-s.b/2+c
        A=np.stack([s.ph[:,3+j]+t*(1.2+1.6*s.sp[:,j]) for j in range(3)],1);cx,sx,cy,sy,cz,sz=np.cos(A[:,0]),np.sin(A[:,0]),np.cos(A[:,1]),np.sin(A[:,1]),np.cos(A[:,2]),np.sin(A[:,2])
        R=np.stack([np.stack([cy*cz,-cy*sz,sy],-1),np.stack([sx*sy*cz+cx*sz,-sx*sy*sz+cx*cz,-sx*cy],-1),np.stack([-cx*sy*cz+sx*sz,cx*sy*sz+sx*cz,cx*cy],-1)],1)
        e=np.linalg.norm(P-c,axis=1) if seen is None else np.linalg.norm(P-np.asarray(seen),axis=1);sc=s.sz*np.clip((e-clear)/clear,0,1)*np.clip(((s.b.min()/2)-np.abs(P-c).max(1)*s.b.min()/s.b[np.abs((P-c)/s.b).argmax(1)])/3,0,1);sc=np.where(e<clear,0,s.sz*np.minimum(near*np.maximum(e,.01)/s.sz,1)**2)
        X=np.einsum('nij,mj->nmi',R,s.P)*sc[:,None,None]+P[:,None];Nn=R[:,:,1][:,None].repeat(16,1);v=np.zeros((s.n,16,12),np.float32);v[...,:3]=X;v[...,3:6]=Nn;v[...,6:9]=s.c[:,None];v[...,9]=.5;v[...,11]=LEAF;f=(s.f[None]+(np.arange(s.n)*16)[:,None,None]).reshape(-1,3);keep=np.repeat(sc>0,len(s.f));w.thing(k,v.reshape(-1,12),f[keep]);D.wood_own(k,None)
GLASS=None
def roadlamps():
    """where the 46 lanterns of the road burn"""
    global GLASS
    if GLASS is None:J=json.load(open(TD+'/scene.json'));L=np.fromfile(f'{TD}/m91.im',np.float32).reshape(-1,4,4)[:,3,:3];GLASS=L-[0,.75,0]
    return GLASS
VOT=None
def votives():
    """where the 128 small lanterns hang on the branches"""
    global VOT
    if VOT is None:J=json.load(open(TD+'/scene.json'));o=next(o for o in J['objs'] if o['id']==286);X=np.array(o['mw']).reshape(4,4).T;VOT=np.array([(X@a)[:3,3] for a in np.fromfile(f'{TD}/m286.im',np.float32).reshape(-1,4,4).transpose(0,2,1)])
    return VOT
PANO=dict(gold=MY+'/pano_gold.npy',night=MY+'/pano_night.npy',first=MY+'/pano_first.npy')
_env=[None];LOW=dict(gold=(.145,.125,.28),night=(.020,.026,.065),first=(.20,.13,.20));SAT=dict(gold=1.45,night=1.25,first=1.3);CONT=dict(gold=.55,night=.35,first=.35)
def skygrade(a,e,name,ex,sat,tint,low):
    """the page's picture back to light, with this film's colour; e: height above the horizon of every row"""
    L=np.float32(unfilm(np.arange(256,dtype=np.float32),1.)/ex);x=L[np.asarray(a)];l=(x*np.float32([.25,.62,.13])).sum(2,keepdims=True);x=np.maximum(l+(x-l)*np.float32(sat),0)*np.clip(l/np.float32(.30/ex),.25,1.25)**np.float32(CONT.get(name,.25));e=e[:,None,None]
    b=np.clip((-.010-e)/.055,0,1);b=np.maximum(b*b*(3-2*b)*.95,low*np.clip((.052-e)/.035,0,1));return np.float32((x*(1-b)+b*np.float32(LOW.get(name,(.17,.13,.28)))*np.interp(-e,[.03,.08,.115],[1.,.62,.17])/ex)*np.float32(tint))
def peak(a,name):
    """the shadow on the twin-peaked mountain was cut along a level line, where two tiles of the page's far land meet; peak.png is the same piece (250 x 300, from 1450,860) with the shadow running on (how it was made: the page all lit and all shaded, put together along a new edge)"""
    if name!='gold':return a
    a=np.array(a);a[860:1160,1450:1700]=cv2.imread(L+'/peak.png')[...,::-1];return a
def sky(name,ex,k=1.,kr=None,sat=None,tint=(1,1,1),low=0.):
    """the page's sky and far land all round, as seen through film(…,ex)"""
    sat=sat or SAT.get(name,1.3)
    if _env[0]!=(name,ex,sat,tint,low):
        a=np.load(PANO[name],mmap_mode='r');env(skygrade(a,np.linspace(1.15,-.25,len(a)),name,ex,sat,tint,low),-.25,1.15,k,kr if kr is not None else k);h=PANO[name][:-4]+'_hi'
        if os.path.exists(h+'.json'):j=json.load(open(h+'.json'));a=peak(np.load(h+'.npy',mmap_mode='r'),name);x=skygrade(a,j['e1']-(np.arange(len(a))+.5)/len(a)*(j['e1']-j['e0']),name,ex,sat,tint,low);D.wood_env2(x.shape[1],x.shape[0],p(x),FF(math.radians(j['a0'])),FF(math.radians(j['a1'])),FF(j['e0']),FF(j['e1']))
        _env[0]=(name,ex,sat,tint,low)
    D.wood_envk(FF(k),FF(kr if kr is not None else k))
def eyes(rows=(),glints=(),crisp=0.):r=f32(rows).reshape(-1,16) if len(rows) else np.zeros((0,16),np.float32);g=f32(glints).reshape(-1,10) if len(glints) else np.zeros((0,10),np.float32);D.wood_eyes(len(r),p(r),len(g),p(g),FF(crisp))
def empty(unit=.0075,far=60.):
    """a set with nothing in it: only what is put there with thing(), before a sky or a plate"""
    w=Wood(unit);D.wood_far(w.w,FF(far));P=f32([[0,-900,0],[.01,-900,0],[0,-900,.01]]);N=f32([[0,1,0]]*3);M=(Mat*1)();D.wood_mats(w.w,1,M);D.wood_scene(w.w,3,p(P),p(N),p(N),p(np.zeros((3,2),np.float32)),1,p(np.array([[0,1,2]],np.uint32)),p(np.zeros(1,np.uint16)),1);w.commit();w.P=P;w.K=[];w.blk={};D.wood_nmats.argtypes=[ct.c_void_p];D.wood_ntex.argtypes=[ct.c_void_p];return w
class Him:
    """the creature, in fur (hairs=52000), after work/him/night.py. put() gives his triangles to thing k and sets his eyes"""
    def __init__(s,hairs=52000,near=None):import terror as Tr;s.T=Tr;s.real=Tr.Real(hairs=hairs,thin=.80,near=near);s.real.lids=1
    def tri(s,P,dew=0,glow=.05):return s.real.pose(P,glow=glow,dew=dew)
    def eyerows(s,P,pupil=1.,eyeglow=.25,wet=1.):
        rows=[]
        for E in s.T.EYE:M=(P.R/P.size)@P.B@s.T.rot(P.gaze[0]*.45,-P.gaze[1]*.40);rows.append([*P.out(P.body(E)),*M[:,0],*M[:,1],*M[:,2],s.T.ER*.985*P.size,pupil,eyeglow*min(P.open,1.),wet])
        return rows
