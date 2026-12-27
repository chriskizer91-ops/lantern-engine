"""the forest studio, from python.  w=Hollow(); img=w.shot(look(eye,to,fov),1280,720,spp=4)
   the Hollow is Honeysuckle Hollow (10 x 10 m) from Christopher's "Honeysuckle Wood - Underleaf" page: every plant, stone, crystal and mushroom with its own colours."""
import ctypes as ct,numpy as np,math,cv2,time,json,os
from paths import BUILD
D=ct.CDLL(BUILD+'/wood.so');D.wood_new.restype=ct.c_void_p
p=lambda a:a.ctypes.data_as(ct.c_void_p);f32=lambda a:np.ascontiguousarray(a,np.float32)
PLAIN,LEAF,WATER,GEM,DROP,SOIL,BARK,ROCK,CAP,FLESH,SILK,GILL,VEIN,WING,CUBE,FUR,EYE,METAL,BONE=range(19)
class Ev(ct.Structure):_fields_=[('c',ct.c_float*3),('r',ct.c_float),('r0',ct.c_float),('level',ct.c_int),('rag',ct.c_float),('spare',ct.c_float)]
class Lamp(ct.Structure):_fields_=[('p',ct.c_float*3),('r',ct.c_float),('c',ct.c_float*3),('fog',ct.c_float)]
F=ct.c_float
class Set(ct.Structure):_fields_=[('sun',F*3),('sunc',F*3),('sunr',F),('sky',F*3),('gnd',F*3),('fogc',F*3),('sig',F),('fogh',F),('g',F),('gain',(F*3)*8),('time',F),('clampv',F),('bounce',F),('nev',ct.c_int),('nl',ct.c_int),('gather',ct.c_int),('cube_gloss',F),('skyglow',F),('wet',F),('void_',F),('vc',F*3),('vr',F),('spare',F*5),('ev',Ev*32),('la',Lamp*16)]
class Mat(ct.Structure):_fields_=[('kind',ct.c_int),('map',ct.c_int),('nrm',ct.c_int),('bump',ct.c_int),('cut',F),('col',F*3),('em',F*3),('rough',F),('spec',F),('trans',F),('bk',F),('grp',ct.c_int),('shade',F)]
assert D.wood_setsize()==ct.sizeof(Set)
def look(eye,to,fov=50,up=(0,1,0),lens=0.,focus=None,roll=0.,near=0.,ox=0.,oy=0.):
    eye=np.array(eye,float);to=np.array(to,float);z=to-eye;L=np.linalg.norm(z);z/=L;x=np.cross(z,up);x/=np.linalg.norm(x);y=np.cross(x,z);r=math.radians(roll);x,y=x*math.cos(r)+y*math.sin(r),y*math.cos(r)-x*math.sin(r);return f32([*eye,*x,*y,*z,math.tan(math.radians(fov)/2),lens,focus or L,near,ox,oy])
MOODS=dict( # sun direction, sun colour, sun size, sky, ground, haze colour, haze thickness, haze falls with height, how much haze shines toward the sun
    morning=dict(sun=(3.45,6.1,-5.65),sunc=(13.,8.6,4.7),sunr=.012,sky=(.86,.80,1.15),gnd=(.30,.24,.30),fogc=(.30,.27,.46),sig=.050,fogh=.10,g=.72,skyglow=.10),
    dusk=dict(sun=(3.2,3.1,-6.2),sunc=(15.,6.0,2.1),sunr=.014,sky=(.42,.36,.80),gnd=(.20,.12,.20),fogc=(.20,.13,.30),sig=.055,fogh=.10,g=.74,skyglow=.12),
    night=dict(sun=(2.2,6.4,-4.2),sunc=(.50,.72,1.25),sunr=.012,sky=(.040,.055,.125),gnd=(.014,.012,.028),fogc=(.012,.016,.045),sig=.055,fogh=.10,g=.70,skyglow=.06))
class Wood:
    def __init__(s,unit=.015):
        s.w=ct.c_void_p(D.wood_new());s.S=Set();s.unit=unit;D.wood_unit(s.w,F(unit));q=s.S;q.clampv=8.;q.bounce=1.;q.nev=q.nl=0;q.wet=0.;q.void_=0.;q.vr=1.
        for i in range(8):q.gain[i][:]=(1,1,1)
        s.mood('morning')
    def mood(s,m,**k):
        d={**(MOODS[m] if isinstance(m,str) else m),**k};q=s.S;v=np.array(d['sun'],float);q.sun[:]=list(v/np.linalg.norm(v));[getattr(q,n).__setitem__(slice(None),list(d[n])) for n in('sunc','sky','gnd','fogc')];[setattr(q,n,d[n]) for n in('sunr','sig','fogh','g','skyglow')];return s
    def gain(s,i,v):s.S.gain[i][:]=[v]*3 if np.isscalar(v) else list(v)
    def lamps(s,L):
        """[(place, size, colour, how much it lights the haze)]"""
        s.S.nl=len(L)
        for k,(c,r,col,fog) in enumerate(L):q=s.S.la[k];q.p[:]=list(c);q.r=r;q.c[:]=list(col);q.fog=fog
    def crush(s,E):
        """[(centre, outer radius, inner radius, block size number, raggedness, how much further out the real thing is already gone)]"""
        s.S.nev=len(E)
        for k,(c,r,r0,L,rag,*more) in enumerate(E):q=s.S.ev[k];q.spare=more[0] if more else 0.;q.c[:]=list(c);q.r=r;q.r0=r0;q.level=L;q.rag=rag
    def put(s):D.wood_set(s.w,ct.byref(s.S))
    def commit(s):D.wood_commit(s.w)
    def thing(s,k,v=None,f=None):
        """something that moves: v (n,12) place direction colour roughness glow kind"""
        if v is None:D.wood_dyn(s.w,k,0,None,0,None)
        else:v=f32(v);f=np.ascontiguousarray(f,np.uint32);D.wood_dyn(s.w,k,len(v),p(v),len(f),p(f))
    def loose(s,c=None):
        if c is None or not len(c):D.wood_loose(s.w,0,None)
        else:c=f32(c);D.wood_loose(s.w,len(c),p(c))
    def voxels(s,level,lo,hi,keep=.3):
        lo,hi=f32(lo),f32(hi);h=F(s.unit*2**level);n=D.wood_voxels(s.w,h,p(lo),p(hi),F(keep),None,0);o=np.zeros((n,10),np.float32);D.wood_voxels(s.w,h,p(lo),p(hi),F(keep),p(o),n);return o
    def cubes(s,level,c):c=f32(c);D.wood_cubes(s.w,level,len(c),p(c))
    def bakecubes(s,level,rays=24,rounds=2):s.put();D.wood_bakecubes(s.w,level,rays,rounds)
    def probe(s,O,Dn):q=f32(np.concatenate([O,np.broadcast_to(Dn,np.shape(O))],-1)).reshape(-1,6);o=np.zeros((len(q),8),np.float32);D.wood_probe(s.w,len(q),p(q),p(o));return o
    def sees(s,A,B):s.put();q=f32(np.concatenate(np.broadcast_arrays(A,B),-1)).reshape(-1,6);o=np.zeros(len(q),np.float32);D.wood_sees(s.w,len(q),p(q),p(o));return o
    def ground(s,x,z,top=2.5):o=s.probe([[x,top,z]],(0,-1,0))[0];return o[:3],o[3:6]
    def shot(s,cam,W,H,spp=4,clean=2,seed=1,raw=False,verbose=False,lit=None,looks=2):
        """lit=(w,h): work the light out on a smaller picture, then draw every edge and colour at full size"""
        if lit:
            t=time.time();lc,la=s.shot(cam,*lit,spp,clean,seed,raw=True);t1=time.time();soft=f32(np.maximum(cv2.resize(lc,(W,H),interpolation=cv2.INTER_CUBIC),0));out=np.zeros((H,W,3),np.float32);D.wood_sharpen(s.w,p(cam),p(f32(lc)),p(f32(la)),lit[0],lit[1],p(soft),W,H,looks,p(out))
            if verbose:print(f'light {t1-t:.1f}s  sharpen {time.time()-t1:.1f}s')
            return out
        s.put();t=time.time();col=np.zeros((H,W,3),np.float32);aux=np.zeros((H,W,7),np.float32);D.wood_render(s.w,p(cam),W,H,spp,seed,p(col),p(aux));t1=time.time()
        if clean is not None:D.wood_clean(s.w,W,H,p(col),p(aux),clean)
        if verbose:print(f'light {t1-t:.1f}s  clean {time.time()-t1:.1f}s')
        return (col,aux) if raw else col
def bloom(x,amt=.10,s0=.0025):
    H,W=x.shape[:2];q=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA);o=np.zeros_like(q);tot=0
    for k,w in((1,.42),(2.6,.27),(6.5,.18),(17,.13)):o+=w*cv2.GaussianBlur(q,(0,0),max(s0*k*W/4*2,.6));tot+=w
    return x*(1-amt)+cv2.resize(o/tot,(W,H),interpolation=cv2.INTER_LINEAR)*amt
def grade(x,ex=1.,bl=.12,sat=1.05,vig=.30,grain=.008,seed=0,tint=(1,1,1),toe=0.):
    """from light to a picture: like film, bright colours melt to white and blacks stay soft"""
    x=bloom(np.maximum(x*ex,0),bl);H,W=x.shape[:2];x=x*np.float32(tint)
    if vig:yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r=((xx/W-.5)**2+((yy/H-.5)*H/W)**2)*4;x*=(1/(1+vig*r)**2)[...,None]
    m=x.max(2,keepdims=True)+1e-9;l=(x*np.float32([.25,.62,.13])).sum(2,keepdims=True);k=np.clip((m-1.2)/14.,0,1)**.7*.72;x=x*(1-k)+l*1.12*k
    a,b,c,d,e=2.51,.03,2.43,.59,.14;y=x*.62;y=np.clip((y*(a*y+b))/(y*(c*y+d)+e),0,1);l=(y*np.float32([.25,.62,.13])).sum(2,keepdims=True);y=l+(y-l)*sat
    y=np.clip(y,0,1)**(1/2.2)
    if toe:y=y*(1-toe)+toe*y*y*(3-2*y)
    if grain:y+=np.random.default_rng(seed).normal(size=(H,W,1)).astype(np.float32)*grain
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def save(f,im,q=94):cv2.imwrite(f,im[...,::-1],[1,q])
def jit(I,L):
    """the same roll of the dice as in wood.cpp: how ragged the edge is at each block"""
    u=np.uint32;x=(I[:,0]+77*L).astype(np.int64).astype(u);y=I[:,1].astype(np.int64).astype(u);z=I[:,2].astype(np.int64).astype(u)
    with np.errstate(over='ignore'):h=x*u(374761393)+y*u(668265263)+z*u(2147483647)*u(3);h=(h^(h>>u(13)))*u(1274126177);h^=h>>u(16);h=h*u(0x7feb352d);h^=h>>u(15)
    return (h&u(1023)).astype(np.float32)/1023.
# ------------------------------------------------------------------ the Hollow
def kinds(J):
    """what each of the page's materials is made of"""
    o=[]
    for m in J['mats']:
        t=lambda k:int(m[k][1:]) if m.get(k) else -1
        q=dict(kind=PLAIN,map=t('map'),nrm=t('normal'),bump=t('bump'),cut=m.get('alphaTest') or 0.,col=(m.get('color') or [1,1,1])[:3],em=(0,0,0),rough=m.get('rough') or .8,spec=.035,trans=0.,bk=1.5,grp=-1,shade=1.);n=m['name'];i=m['id'];key=m.get('key') or ''
        if n=='soil':q.update(kind=SOIL)
        elif n=='rock':q.update(kind=ROCK)
        elif 'field-bark' in key or q['map']==2:q.update(kind=BARK,shade=0. if n=='wood' else 1.)
        elif n in('canopy','lowleaf'):q.update(kind=LEAF,trans=.55,rough=.7,shade=.16)
        elif n=='leafy':q.update(kind=LEAF,trans=.55,rough=.42,bk=3.)
        elif n=='lowM':q.update(kind=LEAF,trans=.5,rough=.45,bk=2.)
        elif n in('flowerM','sepalM'):q.update(kind=LEAF,trans=.5,rough=.6)
        elif 'nectar' in key and 'Dew' not in key:q.update(kind=LEAF,trans=.55,rough=.38,bk=2.5)
        elif 'nectarDew' in key or 'woods-dew' in key:q.update(kind=DROP)
        elif n=='waterM':q.update(kind=WATER)
        elif n=='gemM':q.update(kind=GEM,em=(.20,.045,.42),grp=2)
        elif n=='veinM':q.update(kind=VEIN,em=(1.3,.22,1.9),grp=2)
        elif n=='gillM':q.update(kind=GILL,em=(1.2,.34,.12),grp=2,trans=.3)
        elif n=='silkMat':q.update(kind=SILK)
        elif 'woodland-mushrooms' in key:
            q.update(kind={.78:FLESH,.39:CAP}.get(m['rough'],PLAIN))
        elif i in(14,15,16,17):q.update(kind=WING,trans=.6)
        elif n=='matGarden':q.update(kind=LEAF,trans=.35,rough=.55)
        elif m['type']=='MeshBasicMaterial':q.update(kind=-1)   # the page's painted-on edges of the crystals: real light does this now
        elif i in(10,):q.update(kind=-1)
        elif m.get('transparent') and q['kind']==PLAIN:q.update(kind=DROP)
        o.append(q)
    return o
def arcs(P,N,C,U,I,mt,b,n,box=((-3.,-1.),(2.5,4.4)),least=30.,t=(0,.16,.31,.43,.54,.65,.77,.89)):
    """the grass: blades of six points (two at the root, three at the bend, the tip) that break at one sharp bend become soft arcs. root and tip stay where they were.
    the new points come after all the old ones, so every number stays valid. gives also which three old points each new one is mixed from, and how much: for the baked light"""
    v=P[b:b+n].reshape(-1,6,3);B=v[:,:2].mean(1);M=v[:,2:5].mean(1);T=v[:,5];a=M-B;c=T-M;co=(a*c).sum(1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(c,axis=1)+1e-12);tri=np.full(len(v),-1);o=np.nonzero((I[:,0]>=b)&(I[:,0]<b+n))[0];w=(I[o,0]-b)//6;tri[w[::-1]]=o[::-1]
    k=np.nonzero((co<math.cos(math.radians(least)))&(np.linalg.norm(c,axis=1)>.012)&(M[:,0]>box[0][0])&(M[:,2]>box[0][1])&(M[:,0]<box[1][0])&(M[:,2]<box[1][1])&(tri>=0))[0];k=k[I[tri[k],0]!=I[tri[k],1]];m=len(k);v,B,M,T=v[k],B[k],M[k],T[k];X=[];J=[];Q=[];G=[];root=(b+6*k)[:,None]
    for x in t:
        q=.80;e=B*(1-x)**3+(B+(M-B)*q)*3*x*(1-x)**2+(T+(M-T)*q)*3*x*x*(1-x)+T*x**3;g=(M-B)*q*(1-x)**2+((T+(M-T)*q)-(B+(M-B)*q))*2*x*(1-x)+(T-M)*q*x*x;h=min(x/.5,1.);z=max(x/.5-1,0.)
        for i,j,l in((0,0,2),(0,1,3),(1,1,4)):
            r=((v[:,i]+v[:,j])/2-B)*(1-h)+(v[:,l]-M)*h;X.append(e+r*(1-z**1.7));G.append(g);J.append(root+[[i,j,l]] if x<=.5 else root+[[l,l,5]]);Q.append([(1-h)/2,(1-h)/2,h] if x<=.5 else [(1-z)/2,(1-z)/2,z])
    X.append(T);G.append(T-M);J.append(root+[[5,5,5]]);Q.append([1/3.]*3);r=len(X);X=np.stack(X,1).reshape(-1,3);G=np.stack(G,1).reshape(-1,3);J=np.stack(J,1).reshape(-1,3);Q=np.tile(np.float32(Q),(m,1));mix=lambda A:(A[J]*Q[...,None]).sum(1)
    z=mix(N);G/=np.linalg.norm(G,axis=1,keepdims=True)+1e-12;z-=G*(z*G).sum(1,keepdims=True)*.9;z/=np.linalg.norm(z,axis=1,keepdims=True)+1e-12;y=[]
    for i in range(len(t)-1):y+=[(3*i+p,3*i+p+1,3*i+p+4) for p in(0,1)]+[(3*i+p,3*i+p+4,3*i+p+3) for p in(0,1)]
    y+=[(r-4,r-3,r-1),(r-3,r-2,r-1)];F_=(np.uint32(y)[None]+(len(P)+r*np.arange(m,dtype=np.uint32))[:,None,None]).reshape(-1,3);old=np.zeros(n//6,bool);old[k]=1;q=np.zeros(len(I),bool);q[o[old[w]]]=1;I=np.concatenate([I[~q],F_]);mt=np.concatenate([mt[~q],np.full(len(F_),mt[o[0]],np.uint16)])
    return np.concatenate([P,f32(X)]),np.concatenate([N,f32(z)]),np.concatenate([C,f32(mix(C))]),np.concatenate([U,f32(mix(U))]),I,mt,(J,Q)
# the four glowing roots (thing 33: 84 rings of 6 points each). the second one stands behind the bark here and there for every camera (all look north)
# and looked like loose dashes: how many mm each of its rings is lifted out, towards the south
LIFT=np.zeros((4,84,3),np.float32)
LIFT[1]=np.float32([0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,21,50,71,77,75,65,44,27,35,57,75,90,105,120,132,136,134,124,101,71,50,44,45,45,46,49,54,55,50,34,14,3,0,0,0,1,8,25,48,66,72,71,64,64,79,103,120,129,133,134,128,102,78,96,120,119,90,46])[:,None]*np.float32([.00010,-.00012,.00099])
def roots(v):
    """thing 33 again, with its rings lifted (LIFT) and laid out without a twist: where the old rings turned against each other the root was pinched off. gives places and directions"""
    q=v.reshape(4,84,6,3)+LIFT[:,:,None];C=q[:,:,:5].mean(2);r=np.linalg.norm(q[:,:,:5]-C[:,:,None],axis=3).mean(2);t=np.gradient(C,axis=1);t/=np.linalg.norm(t,axis=2,keepdims=True);a=np.arange(6)*2*np.pi/5;n=np.zeros_like(q)
    for k in range(4):
        u=np.array([1.,.1,.2])
        for j in range(84):u=u-t[k,j]*(u@t[k,j]);u/=np.linalg.norm(u);n[k,j]=np.cos(a)[:,None]*u+np.sin(a)[:,None]*np.cross(t[k,j],u)
    return f32(C[:,:,None]+n*r[:,:,None,None]).reshape(-1,3),f32(n).reshape(-1,3)
def load(d,K,unit=.015,far=60.,skip=lambda o:False,extra=(),flip=lambda k:1,verbose=True,hide=None,grass=None):
    """a place taken out of one of his pages (tools/hollow_from_page.mjs). K: what each material is made of"""
    t=time.time();J=json.load(open(d+'/scene.json'));w=Wood(unit);D.wood_far(w.w,F(far));n=0;blank=np.full((8,8,4),255,np.uint8)
    while os.path.exists(f'{d}/t{n}.png'):a=np.ascontiguousarray(cv2.cvtColor(cv2.imread(f'{d}/t{n}.png',-1),cv2.COLOR_BGRA2RGBA));D.wood_tex(w.w,a.shape[1],a.shape[0],p(a),flip(n));n+=1
    M=(Mat*len(K))()
    for m,q in zip(M,K):
        for k,v in q.items():
            if k in('col','em'):getattr(m,k)[:]=list(v)
            else:setattr(m,k,max(v,0) if k=='kind' else v)
    D.wood_mats(w.w,len(K),M);P,N,C,U,I,mt=[],[],[],[],[],[];base=0;gr=None;more=None
    for o in J['objs']:
        q=K[o['mat']];i=o['id']
        if q['kind']<0 or skip(o):continue
        rd=lambda e,k:np.fromfile(f"{d}/m{i}.{e}",np.float32).reshape(-1,k);v=rd('3p',3);f=np.fromfile(f'{d}/m{i}.i',np.uint32).reshape(-1,3);nn=rd('3n',3) if o['has']['n'] else np.zeros_like(v);c=rd('3c',3) if o['has']['c'] else np.ones_like(v);u=rd('2u',2) if o['has']['u'] else np.zeros((len(v),2),np.float32);X=np.array(o['mw']).reshape(4,4).T;XX=[X];tint=None
        if i==33:v,nn=roots(v)
        if o['inst']:
            im=rd('im',16).reshape(-1,4,4).transpose(0,2,1);XX=[X@a for a in im]
            if o.get('ic') and os.path.exists(f'{d}/m{i}.ic'):tint=rd('ic',3)
        if i==grass:gr=(base,len(v))
        XX+=[np.asarray(A)@X for pick,A in extra if o['mat'] in pick]    # more of the same plant, somewhere else
        for j,A in enumerate(XX):
            P.append(f32(v@A[:3,:3].T+A[:3,3]))
            try:R=np.linalg.inv(A[:3,:3]).T
            except np.linalg.LinAlgError:P.pop();continue
            z=nn@R.T;N.append(f32(z/(np.linalg.norm(z,axis=1,keepdims=True)+1e-12)));C.append(c if tint is None or j>=len(tint) else c*tint[j]);U.append(u);I.append(f+np.uint32(base));mt.append(np.full(len(f),o['mat'],np.uint16));base+=len(v)
    P,N,C,U,I,mt=map(np.concatenate,(P,N,C,U,I,mt))
    if hide is not None:q=np.isin(np.load(hide[0],mmap_mode='r')[I[:,0]],hide[1]);I[q,1]=I[q,0];I[q,2]=I[q,0]      # pieces left out: each of their triangles becomes a point, so every number and the baked light stay as they are
    if gr:P,N,C,U,I,mt,more=arcs(P,N,C,U,I,mt,*gr)
    cut=np.array([q['cut']>0 for q in K]);o=np.argsort(cut[mt],kind='stable');I,mt=I[o],mt[o];ns=int((~cut[mt]).sum());I=np.ascontiguousarray(I,np.uint32);w.count=len(I)
    D.wood_scene(w.w,len(P),p(f32(P)),p(f32(N)),p(f32(C)),p(f32(U)),len(I),p(I),p(np.ascontiguousarray(mt)),ns);w.commit();w.P=P;w.J=J;w.dir=d;w.more=more
    if verbose:print(f'{len(I):,} triangles  {time.time()-t:.1f}s')
    return w
def hollow(d,unit=.015,skip=(),extra=(),verbose=True,hide=None):
    """load Honeysuckle Hollow. hide=(file that says which piece each vertex belongs to, [pieces to leave out])"""
    return load(d,kinds(json.load(open(d+'/scene.json'))),unit,60.,lambda o:o['name'] in skip or any(o['name'].startswith(q) for q in skip if q.endswith('•')),extra,lambda k:0 if k==4 else 1,verbose,hide,22)
def light(w,name,rays=40,rounds=2):
    """how light bounces, for the mood that is set now; worked out once and kept"""
    f=f'{w.dir}/light_{name}.npy';w.put()
    m=getattr(w,'more',None);n0=len(w.P)-(len(m[0]) if m else 0)      # points added after the baking get the light of the points they were mixed from
    if os.path.exists(f):
        E=np.load(f)
        if m:E=np.concatenate([E,f32((E[m[0]]*m[1][...,None]).sum(1))])
        D.wood_putE(w.w,p(f32(E)));return
    t=time.time();D.wood_bake(w.w,rays,rounds);E=np.zeros((len(w.P),9),np.float32);D.wood_getE(w.w,p(E));np.save(f,E[:n0]);print(f'bounced light {time.time()-t:.0f}s')
