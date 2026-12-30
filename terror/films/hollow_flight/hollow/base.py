from kit import *
import terror as Tr
A=np.array
FISHMAT=42
def open_hollow():
    """the Hollow without blocks and with every fish taken out; the kept light fits because their rows are cut out of it"""
    D_=DATA;J=json.load(open(D_+'/scene.json'));K=kinds(J);sk=lambda n:n.startswith('Moon moth •') or n=='Nectar proboscis';keep=[];n=0;ex=range(5,11);fish=[]
    for o in J['objs']:
        if K[o['mat']]['kind']<0 or sk(o['name']):continue
        c=os.path.getsize(f"{D_}/m{o['id']}.3p")//12;c*=(os.path.getsize(f"{D_}/m{o['id']}.im")//64 if o['inst'] else 1)+(o['mat'] in ex)
        keep.append(np.full(c,o['mat']!=FISHMAT));n+=c
    keep=np.concatenate(keep);w=hollow(D_,unit=UNIT,skip=('Moon moth •','Nectar proboscis','Hollow shiner'),extra=[(ex,second_vine())],verbose=False);w.mood('morning',**MORN);w.blk={};w.unit=UNIT;w.reach=dict(REACH)
    E=np.load(D_+'/light_hollow.npy');print('light rows',len(E),'counted',n,'left',int(keep.sum()),'vertices',len(w.P));assert len(E)==n;D.wood_putE(w.w,p(f32(E[keep])));w.gain(2,.55);w.commit();return w
class Fish:
    """the page's own fish as moving things: 14 of them, kinds 51..64. x right, y up, z = head or tail"""
    def __init__(s):
        J=json.load(open(DATA+'/scene.json'));s.m=[];s.place=[]
        for i in range(51,65):
            o=[q for q in J['objs'] if q['id']==i][0];rd=lambda e,k:np.fromfile(f"{DATA}/m{i}.{e}",np.float32).reshape(-1,k);X=A(o['mw']).reshape(4,4).T;s.m.append((rd('3p',3),rd('3n',3),rd('3c',3),np.fromfile(f'{DATA}/m{i}.i',np.uint32).reshape(-1,3)));s.place.append(X)
    def put(s,L,bend=None):
        """L: [(which fish, 4x4 place, bend)]"""
        V,F,b=[],[],0
        for k,X,bd in L:
            v,n,c,f=s.m[k];v=v.copy();n=n.copy()
            if bd:   # swing the tail: sideways, more towards the tail
                z=v[:,2];t=np.clip((z.max()*0+.25-z*s.head)/1.,0,1.2);v[:,0]+=bd*np.sin(t*2.6)*t*.5
            R=X[:3,:3];o=np.zeros((len(v),12),np.float32);o[:,:3]=v@R.T+X[:3,3];m=n@np.linalg.inv(R);o[:,3:6]=m/(np.linalg.norm(m,axis=1,keepdims=True)+1e-9);o[:,6:9]=c;o[:,11]=100+FISHMAT;V.append(o);F.append(f+b);b+=len(v)
        return np.concatenate(V),np.concatenate(F).astype(np.uint32)
    head=1.
    def home(s):return s.put([(k,s.place[k],0) for k in range(7,14)])
    def at(s,k,at,yaw,pitch=0.,roll=0.,size=.09,bend=0.):X=np.eye(4);X[:3,:3]=Tr.rot(yaw,pitch,roll)*size;X[:3,3]=at;return (k,X,bend)
_t0=time.time();w=open_hollow();cast(w);F=Fish();print(f'{time.time()-_t0:.0f}s')
def clean():
    for k in range(4):w.thing(k)
    w.S.spare[3]=0;w.S.spare[4]=0;w.S.spare[1]=0;w.S.time=2.;w.mood('morning',**MORN);w.lamps([]);[w.gain(i,1.) for i in range(8)];w.gain(2,.55);w.thing(2,*F.home())
def him(P,dew=46,**k):w.thing(0,*w.real.pose(P,dew=dew,**k))
def pic(name,cam,ex=1.,spp=3,W=1280,H_=720,lit=(640,360),**k):
    w.commit();t=time.time();x=w.shot(cam,W,H_,spp,lit=lit);g=grade(x,ex,grain=0.,**k);save(f'{HH}/pics/{name}.jpg',g,90);print(name,f'{time.time()-t:.1f}s',flush=True);return g
def sheet(name,L,cols=3,wd=640):
    h=int(wd*9/16);r=int(math.ceil(len(L)/cols));o=np.zeros((r*h,cols*wd,3),np.uint8)
    for i,(t,g) in enumerate(L):q=cv2.resize(g,(wd,h),interpolation=cv2.INTER_AREA).copy();cv2.putText(q,str(t),(8,22),0,.6,(0,0,0),3,cv2.LINE_AA);cv2.putText(q,str(t),(8,22),0,.6,(255,255,255),1,cv2.LINE_AA);o[i//cols*h:i//cols*h+h,i%cols*wd:i%cols*wd+wd]=q
    save(f'{HH}/pics/{name}.jpg',o,88)
clean()
# ---- learned while scouting
_z=np.load(HH+'/fine.npz');gx,gz,HF,MF,BED=[_z[k] for k in('gx','gz','h','m','bed')];WY=.025
S1=A([.55,.111,1.70]);S2=A([.55,.124,2.35]);S3=A([1.08,.100,-.27])
def lev(x,z):
    i=int(round((x+.6)/.025));j=int(round((z+.6)/.025));return HF[max(i-1,0):i+2,max(j-1,0):j+2].mean() if 0<=i<len(gx) and 0<=j<len(gz) else np.nan
def fw(y):return A([math.sin(y),0,math.cos(y)])
def rt(y):return A([math.cos(y),0,-math.sin(y)])
def crouch(at,yaw,**k):q=dict(at=at,yaw=yaw,squash=.84,lean=.30,lift=-.012,hands=[(-.075,.0,.125),(.075,.0,.125)],feet=[(-.085,.0,.045),(.085,.0,.045)],open=1.08,spike=.6,smile=1.,gaze=(0,-.75));q.update(k);return Tr.Pose(**q)
def key(P,k=1.,side=.35,up=.45,d=.9,more=()):w.lamps([(tuple(P.at+fw(P.yaw)*d+rt(P.yaw)*side+A([0,up,0])),.10,tuple(k*A([.55,.50,.46])),0.)]+list(more))
def small(name,cam,ex=1.):w.commit();return (name,grade(w.shot(cam,640,360,2,lit=(320,180)),ex,grain=0.))
def school(t=0.):
    L=[]
    for i,(x,yy,z,yaw,k,sz) in enumerate([(.93,-.035,1.62,80,9,.095),(1.02,-.055,1.74,110,7,.085),(1.13,-.045,1.60,60,12,.09),(1.20,-.075,1.78,130,8,.08),(.98,-.09,1.88,40,11,.075),(1.28,-.05,1.52,95,13,.08)]):L.append(F.at(k,A([x,yy,z]),math.radians(yaw),pitch=.05*(i%3-1),size=sz,bend=(-1)**i*.35))
    return L
def water(calm=.55,inside=False,murk=1.):w.S.spare[3]=calm-1;w.S.spare[4]=-1 if inside else 0;w.S.spare[1]=murk
def beneath(calm=.30,fish=True):
    """he leans over the water, the camera is under it"""
    clean();water(calm,True,.8)
    if fish:w.thing(2,*F.put([F.at(9,(.885,-.035,1.725),math.radians(200),pitch=-.1,size=.075,bend=.4)]))
    P=crouch(A([.60,.105,1.69]),math.radians(92),lean=.62,hands=[(-.085,-.01,.115),(.085,-.01,.115)],spike=.7,open=1.12);P.gaze=(0,-.45);him(P);w.lamps([((1.05,.55,1.70),.10,(1.15,1.03,.92),0.),((.95,.12,1.55),.05,(.14,.14,.14),0.)]);return P,P.out(P.body((0,.19,.07)))
def _grid(P,C,rough,kind,flip=False):
    """a sheet of points (a,b,3) with colours to rows and faces"""
    a,b=P.shape[:2];du=np.gradient(P,axis=0);dv=np.gradient(P,axis=1);n=np.cross(du,dv);n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-12;n=-n if flip else n;o=np.zeros((a*b,12),np.float32);o[:,:3]=P.reshape(-1,3);o[:,3:6]=n.reshape(-1,3);o[:,6:9]=C.reshape(-1,3);o[:,9]=rough;o[:,11]=kind;i=(np.arange(a-1)[:,None]*b+np.arange(b-1)[None]).ravel();return o,np.concatenate([np.stack([i,i+1,i+b],1),np.stack([i+1,i+b+1,i+b],1)])
def velvet(at,out,R=.05,seed=1,tilt=.10,hairs=9000,wide=1.75):
    """a bracket fungus built from nothing: bands of colour, a pale wavy rim, pores below, and velvet on top. at: where it grows out of the bark, out: which way it points"""
    r=np.random.default_rng(seed);out=A(out,float);out[1]=0;out/=np.linalg.norm(out);sd=np.cross([0,1,0],out);na,nr=220,110;ph=np.linspace(-wide,wide,na)[:,None];q=np.linspace(0,1,nr)[None];p1,p2,p3=r.random(3)*6.28
    RR=R*(.72+.28*np.cos(ph*.62)**.7)*(1+.07*np.sin(ph*3+p1)+.045*np.sin(ph*7+p2)+.018*np.sin(ph*15+p3));wav=(.10*np.sin(ph*5+p2)+.07*np.sin(ph*9+p1))*R*q**3
    ring=q*(7.5+.6*np.sin(ph*4+p3)*.15)+.10*np.sin(ph*6+p1)*q;ht=R*(.34*(1-q**2.2)+.030*np.cos(ring*6.283)*np.clip(1.15-q,0,1)*np.clip(q*5,0,1)+.012*np.sin(ph*60+3*np.sin(ring*2))*q*(1-q))+wav
    PAL_=A([[.17,.055,.022],[.42,.17,.045],[.10,.040,.030],[.58,.31,.10],[.20,.085,.105],[.62,.40,.17],[.13,.055,.060],[.70,.52,.30],[.86,.78,.62]]);k=np.clip(q*8+.20*np.sin(ph*6+p1)+.10*np.sin(ph*17+p2),0,7.999);i=k.astype(int);t=k-i;t=np.clip((t-.32)/.36,0,1)[...,None];C=PAL_[i]*(1-t)+PAL_[i+1]*t;C=C*(.86+.28*r.random((na,nr,1)))
    def place(rad,y):return A(at)+(rad*np.cos(ph))[...,None]*out+(rad*np.sin(ph))[...,None]*sd+(y+rad*tilt)[...,None]*A([0,1.,0])
    top=place(RR*q-.012*(1-q),ht);thick=R*(.030+.34*(1-q)**1.1);por=r.random((na,nr));low=place(RR*q*.992-.012*(1-q),ht-thick-R*.012*(por>.72));Cl=np.where((por>.72)[...,None],A([.30,.18,.09]),A([.80,.66,.46]))*(.8+.2*q[...,None]);rim_t=np.linspace(0,1,9)[None];e0=top[:,-1:];e1=low[:,-1:];outw=(np.cos(ph)[...,None]*out+np.sin(ph)[...,None]*sd);rim=e0*(1-rim_t[...,None])+e1*rim_t[...,None]+outw*(np.sin(np.pi*rim_t)*R*.022)[...,None]
    V,Fc,b=[],[],0
    for o,f in(_grid(top,C,.75,0,True),_grid(low,Cl,.8,0),_grid(rim,np.broadcast_to(A([.90,.82,.66]),rim.shape),.7,0,True)):V.append(o);Fc.append(f+b);b+=len(o)
    if hairs:
        ia=r.integers(1,na-1,hairs);ib=(np.sqrt(r.random(hairs))*(nr-4)).astype(int)+2;ro=top[ia,ib];nn=V[0].reshape(na,nr,12)[ia,ib,3:6].astype(float);co=C[ia,ib];d=nn+r.normal(size=(hairs,3))*.35+outw[ia,0]*.5;d/=np.linalg.norm(d,axis=1,keepdims=True);s_=np.cross(d,r.normal(size=(hairs,3)));s_/=np.linalg.norm(s_,axis=1,keepdims=True);o,f=Tr._cones(ro,d,s_,R*(.022+.022*r.random(hairs)),np.full(hairs,R*.0016),r.normal(size=(hairs,3))*.2,co*.9,np.minimum(co*1.5+.08,.95),.5,15,3,3);V.append(o);Fc.append(f+b);b+=len(o)
    return np.concatenate(V),np.concatenate(Fc).astype(np.uint32)
def join(*L):
    V,Fc,b=[],[],0
    for v,f in L:V.append(v);Fc.append(np.asarray(f)+b);b+=len(v)
    return np.concatenate(V),np.concatenate(Fc).astype(np.uint32)
def bark(x,z,y,dx,dz):
    """the bark in front of you at height y, looking along (dx,dz): place and the way it faces"""
    d=A([dx,0,dz],float);d/=np.linalg.norm(d);o=w.probe([[x,y,z]],d)[0];return o[:3].astype(float),o[3:6].astype(float),int(o[7])
def fungus(slot=3):
    L=[]
    for y,z,R,sd in((.235,-.030,.062,1),(.300,.030,.052,2),(.345,-.045,.040,3),(.385,.012,.026,4)):
        c,n,_=bark(-.62,z,y,-1,0);L.append(velvet(c-n*.004,n,R,sd,hairs=12000 if R>.045 else 7000))
    w.thing(slot,*join(*L));return A([-.80,.30,.0])
