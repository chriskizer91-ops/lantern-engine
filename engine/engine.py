"""the film engine: python decides what happens, film.so paints it"""
import time,numpy as np,ctypes as ct,json,math,zlib,cv2,os
from paths import READY,DATA,BUILD,OW,OH
C=ct.CDLL(BUILD+'/paint.so');TAU=math.tau
fp=np.ctypeslib.ndpointer(np.float32,flags='C');P=lambda a:a.ctypes.data_as(ct.c_void_p)
C.scene_new.restype=ct.c_void_p;C.man_new.restype=ct.c_void_p
f32=lambda a:np.ascontiguousarray(np.asarray(a,np.float32));I_=ct.c_int;F_=ct.c_float
def ss(a,b,x):
    if a==b:return float(x>=a)
    t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
mix=lambda a,b,t:a+(b-a)*t
def lerpk(K,t):
    """smooth keyframes: [(time,value)…]"""
    if t<=K[0][0]:return np.asarray(K[0][1],float)
    for (a,u),(b,v) in zip(K[:-1],K[1:]):
        if t<=b:return np.asarray(u,float)+(np.asarray(v,float)-np.asarray(u,float))*ss(a,b,t)
    return np.asarray(K[-1][1],float)
# ── people
class Man:
    def __init__(s):
        E=DATA+'/';j=json.load(open(E+'walker.json'));u=np.frombuffer(zlib.decompress(open(E+'walker.bin','rb').read()),np.uint8);nv,nf,nt=j['nv'],j['nf'],j['nt'];n=nv*nf*3;q=(u[:n].astype(np.uint16)|(u[n:2*n].astype(np.uint16)<<8)).astype(np.int16).reshape(nf,3,nv);q=np.cumsum(q.astype(np.int32),0).astype(np.int16);s.pos=f32(q.transpose(0,2,1)*(2.4/32767));o=2*n;s.idx=np.frombuffer(u[o:o+nt*6].tobytes(),'<u2').reshape(nt,3).copy();o+=nt*6;s.col=f32((u[o:o+nv*3].reshape(nv,3)/255.)**2);o+=nv*3;s.mat=u[o:o+nv].copy()
        # tuck the tunic in so it never shows through the cloak, and mark what may be coloured
        near=lambda c,e=.012:np.abs(s.col-np.array(c)).max(1)<e
        tun=near([.085,.095,.125]);leg=near(np.array([.085,.095,.125])*.7,.008);hair=near([.10,.05,.028],.010);bodyz=s.pos[24,:,2];belt=(near([.085,.045,.026],.012)|near([.62,.42,.14],.06))&(np.abs(bodyz-.95)<.04)&(np.hypot(s.pos[24,:,0],s.pos[24,:,1])<.20)
        for w in(tun,leg,hair,belt):w[:72*36]=False
        q=np.where(tun|belt)[0]
        for f in range(nf):
            v=s.pos[f,q];lo=v[:,2]<1.12;cx=v[:,0].mean();cy=v[lo,1].mean();k=np.where(v[:,1]<cy+.03,.66,.90)*np.where(lo,1,1/.9);k=np.minimum(k,1);v[:,0]=cx+(v[:,0]-cx)*np.where(v[:,1]<cy+.03,.80,.90)*np.where(lo,1,1.08);v[:,1]=cy+(v[:,1]-cy)*k;s.pos[f,q]=v
            b=np.where(belt)[0];w=s.pos[f,b];s.pos[f,b]=np.c_[cx+(w[:,0]-cx)*.08,cy-.02+(w[:,1]-cy)*.08,w[:,2]]
        s.mat[(tun|leg)&(s.mat==2)]=3;s.mat[hair&(s.mat==2)]=4
        V=s.pos;F=s.idx;nn=np.cross(V[:,F[:,1]]-V[:,F[:,0]],V[:,F[:,2]]-V[:,F[:,0]]);N=np.zeros_like(V)
        for f in range(nf):
            for c in range(3):N[f,:,c]=sum(np.bincount(F[:,k],nn[f,:,c],nv) for k in range(3))
        N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9;cav=np.full((nf,nv),.5,np.float32);G=V[:,:72*36].reshape(nf,72,36,3);a=np.arange(72);b=np.arange(36);q=2;L=(G[:,a-np.minimum(a,q)]+G[:,a+np.minimum(71-a,q)]+G[:,:,b-np.minimum(b,q)]+G[:,:,b+np.minimum(35-b,q)])*.25-G;cav[:,:72*36]=np.clip((L.reshape(nf,-1,3)*N[:,:72*36]).sum(-1)*26*.5+.5,0,1);s.nor=f32(np.concatenate([N,cav[...,None]],-1));s.clips=j['clips'];s.lan=np.array(j['lan'],float);s.h=ct.c_void_p(C.man_new(P(s.pos),P(s.nor),P(s.col),P(s.mat),P(s.idx),nv,nt))
MAN=Man()
RED=(.39,.021,.017);COL=[(.040,.115,.075),(.36,.19,.030),(.030,.060,.170),(.115,.040,.125),(.33,.31,.27),(.24,.085,.025),(.022,.115,.130),(.30,.060,.100),(.115,.105,.095)];SIZ=[1.0,.66,1.05,.98,.94,1.02,.97,.63,1.03]
def smoothpath(P,k=3):
    P=np.asarray(P,float)
    for _ in range(k):Q=np.empty((2*len(P)-2,2));Q[0::2]=P[:-1]*.75+P[1:]*.25;Q[1::2]=P[:-1]*.25+P[1:]*.75;P=np.concatenate([P[:1],Q,P[-1:]])
    return P
class Walk:
    """someone following a path: stands, walks from s0 to s1, turns to look at something"""
    def __init__(s,path,s0,s1,t0=0,v=1.35,col=RED,size=1.04,kind=0,look=None,side=0.,seed=0,frost=.4,ease=.9):
        s.P=smoothpath(path);s.L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=0),axis=1))];s.s0=s0;s.s1=max(s1,s0);s.t0=t0;s.v=v;s.c=col;s.k=size;s.kind=kind;s.look=look;s.side=side;s.seed=seed;s.fr=frost;s.e=ease
        d=s.s1-s.s0;s.T=d/v+ease if d>v*ease else 2*math.sqrt(max(d,1e-9)*ease/v)
    def dist(s,t):
        t=t-s.t0;d=s.s1-s.s0
        if t<=0 or d<=1e-6:return 0.,0.
        if t>=s.T:return d,0.
        if d>s.v*s.e:
            if t<s.e:return .5*s.v/s.e*t*t,s.v*t/s.e
            if t<s.T-s.e:return s.v*(t-s.e/2),s.v
            q=s.T-t;return d-.5*s.v/s.e*q*q,s.v*q/s.e
        h=s.T/2;a=s.v/s.e
        return (.5*a*t*t,a*t) if t<h else (d-.5*a*(s.T-t)**2,a*(s.T-t))
    def at(s,u):
        u=min(max(u,-20),s.L[-1]);
        if u<0:q=s.P[1]-s.P[0];q/=np.linalg.norm(q);return s.P[0]+q*u,math.atan2(q[0],q[1])
        x=np.interp(u,s.L,s.P[:,0]);y=np.interp(u,s.L,s.P[:,1]);a=np.array([np.interp(u-.25,s.L,s.P[:,0]),np.interp(u-.25,s.L,s.P[:,1])]);b=np.array([np.interp(u+.25,s.L,s.P[:,0]),np.interp(u+.25,s.L,s.P[:,1])]);q=b-a;return np.array([x,y]),math.atan2(q[0],q[1]+1e-9)
    def state(s,t):
        d,v=s.dist(t);p,h=s.at(s.s0+d);p=p+np.array([math.cos(h),-math.sin(h)])*s.side;fw=ss(.1,1.,v)
        if s.look is not None:
            for t1,L in (s.look if isinstance(s.look,list) else [(s.t0+s.T-.3 if s.s1>s.s0 else -99,s.look)]):
                g=math.atan2(L[0]-p[0],L[1]-p[1]);w=ss(t1,t1+1.3,t)*(1-ss(.2,.8,v));dd=(g-h+math.pi)%TAU-math.pi;h=h+dd*w
        return p,h,(s.s0+d)/(1.42*s.k)+s.seed*.37,ss(0,1.,v),v
    def prints(s,t):
        d,_=s.dist(t);out=[];u0=(s.s0)/(1.42*s.k)+s.seed*.37;u1=(s.s0+d)/(1.42*s.k)+s.seed*.37
        for off,sd in((.24,1),(.74,-1)):
            for n in range(math.ceil(u0-off),math.floor(u1-off)+1):
                u=(n+off-s.seed*.37)*1.42*s.k;p,h=s.at(u);p=p+np.array([math.cos(h),-math.sin(h)])*(s.side+sd*.10*s.k)+np.array([math.sin(h),math.cos(h)])*.12;out.append((n+off,p[0],p[1],h+sd*.1,s.k))
        return out
def lantern_at(p,z,h,ph,bl,k,kind,t,seed):
    w=MAN.clips['walk'];d=MAN.clips['idle'];pf=(ph%1)*w[1];qf=((t/3+seed*.17)%1)*d[1];o=3 if kind else 0;g=lambda f,n,b:MAN.lan[b+int(f)%n][o:o+3]*(1-f%1)+MAN.lan[b+(int(f)+1)%n][o:o+3]*(f%1);q=(g(qf,d[1],d[0])*(1-bl)+g(pf,w[1],w[0])*bl)*k;s,c=math.sin(h),math.cos(h);return np.array([p[0]+c*q[0]+s*q[1],p[1]-s*q[0]+c*q[1],z+q[2]-.035])
fl=lambda t,s:1+.055*math.sin(t*11.3+s*7)+.045*math.sin(t*17.7+s*3)+.03*math.sin(t*29.1+s*11)+.05*math.sin(t*3.1+s)
# ── a place
CACHE={}
class Scene:
    def __init__(s,n):
        J=s.J=json.load(open(READY+f'/{n}.json'));s.n=n;s.W,s.H=J['W'],J['H'];s.G=J['groups'];L=lambda k:np.load(READY+f'/{n}_{k}.npy',mmap_mode='r');s.lay=L('lay');s.alb=L('alb');s.nrm=L('nrm');s.z=L('z');s.al=L('al');M=np.array(J['M']);s.cam=f32(M[:3,3]);s.R=f32(M[:3,:3].T.copy());s.th=math.tan(math.radians(J['fov'])/2);s.tw=s.th*s.W/s.H
        s.h=ct.c_void_p(C.scene_new(s.W,s.H,F_(s.tw),F_(s.th),P(s.cam),P(s.R),P(s.z),P(s.al),P(s.alb),P(s.nrm),len(s.G),P(s.lay)));g=np.load(READY+f'/{n}_grid.npz');s.grid=dict(zip(s.G,g['grid']));s.gc=dict(zip(s.G,J['gc']));s.hz=np.maximum(g['hz'],0) if n=='K' else g['hz'];s.hg=J['hg'];s.moon=J['moon'];s.sun=J.get('sun');s.lamps={}
        for l in J['lamps']:s.lamps.setdefault(l['g'],l)
        s.amb0=float(np.percentile(s.grid['night'],12))
        def power(l):
            X,Y=np.meshgrid(s.hg['x0']+np.arange(s.hg['n'])*s.hg['step'],s.hg['y0']+np.arange(s.hg['n'])*s.hg['step'],indexing='ij');dx=l['p'][0]-X;dy=l['p'][1]-Y;dz=l['p'][2]-s.hz;d=np.sqrt(dx*dx+dy*dy+dz*dz);E=s.grid[l['g']];m=(d>2.2)&(d<6)&(E>E.max()*.004);return float(np.percentile((E*d**3/np.maximum(dz,.3))[m],70)) if m.sum()>4 else .5
        s.pow={k:power(l) for k,l in s.lamps.items()};q=[v for k,v in s.pow.items()];s.lp=float(np.median(q)) if q else .5
        r=np.random.default_rng(5);ys,xs=np.where((s.al[::2,::2]>.98)&(s.z[::2,::2]<45)&(s.alb[0,::2,::2]>.6)&(s.alb[2,::2,::2]>.6));k=r.choice(len(ys),min(len(ys),4200),replace=False) if len(ys) else [];s.gl=f32(np.stack([(xs[k]*2+.5)/s.W*2-1,1-(ys[k]*2+.5)/s.H*2,s.z[ys[k]*2,xs[k]*2],r.random(len(k)),r.random(len(k))],1)) if len(k) else np.zeros((0,5),np.float32)
        n_=5200;b=r.random(n_)**7*1.5+.05*r.random(n_);st=np.zeros((n_,7),np.float32);st[:,0]=r.random(n_)*2-1;st[:,1]=r.random(n_)*2-1;st[:,2]=b;w=r.random(n_)<.25;st[:,3:6]=np.where(w[:,None],(1,.84,.68),(.76,.87,1.));st[:,6]=r.random(n_);s.st=st
        s.foot=None;s.sky=np.zeros((384,512,3),np.float32)
    def gz(s,x,y):
        h=s.hg;a=min(max((x-h['x0'])/h['step'],0),h['n']-1.01);b=min(max((y-h['y0'])/h['step'],0),h['n']-1.01);i,j=int(a),int(b);u,v=a-i,b-j;z=s.hz;return float((z[i,j]*(1-v)+z[i,j+1]*v)*(1-u)+(z[i+1,j]*(1-v)+z[i+1,j+1]*v)*u)
    def gE(s,g,x,y):
        h=s.hg;a=min(max((x-h['x0'])/h['step'],0),h['n']-1.01);b=min(max((y-h['y0'])/h['step'],0),h['n']-1.01);i,j=int(a),int(b);u,v=a-i,b-j;z=s.grid[g];return float((z[i,j]*(1-v)+z[i,j+1]*v)*(1-u)+(z[i+1,j]*(1-v)+z[i+1,j+1]*v)*u)
    def pic(s,x,y,z):
        d=np.array([x,y,z])-s.cam;c=s.R@d;return c[0]/(-c[2]*s.tw),c[1]/(-c[2]*s.th),-c[2]
def scene(n):
    if n not in CACHE:
        for k in list(CACHE):
            if len(CACHE)>1:C.scene_free(CACHE[k].h);del CACHE[k]
        CACHE[n]=Scene(n)
    return CACHE[n]
GAIN=dict(night=.60,aur=1,cabin=.85,cab2=.85,house=.8,chapel=.34,tree=.34,village=.15,fire=.46,dawn=1,lamps=1,w1=1,w2=1,w3=1,w4=.6,sun=1,blue=1,day=1,fw=1)
FAMB=dict(cabin=[5.2,14,1.9],cab2=[-9.6,22.6,1.9],house=[0,17,2],chapel=[8.6,29.4,3],tree=[-1.2,24,4],village=[0,60,-10])
TUNIC=[(1.7,1.25,.72),(1.25,1.15,1.),(2.6,1.9,1.1),(.8,.95,1.5),(1.9,.75,.55),(1.0,1.3,1.35),(1.5,1.45,1.2),(2.4,2.2,1.8),(1.3,.9,.8),(.95,1.2,.85)];HAIR=[(.10,.05,.028),(.035,.022,.016),(.20,.115,.045),(.17,.060,.022),(.30,.28,.25),(.06,.034,.020),(.26,.17,.075)]
seed_of=lambda m:int(m.seed)
def person(sc,m,t,I,lampI,lans,seed):
    """one row of numbers for the painter: where they stand, and every light that reaches them"""
    p,h,ph,bl,v=m.state(t);z=sc.gz(p[0],p[1]);w=MAN.clips['walk'];d=MAN.clips['idle'];pf=(ph%1)*w[1];qf=((t/3+m.seed*.17)%1)*d[1];r=np.zeros(100,np.float32);r[:14]=[p[0],p[1],z,m.k,math.sin(h),math.cos(h),m.kind,bl,w[0]+int(pf)%w[1],w[0]+(int(pf)+1)%w[1],pf%1,d[0]+int(qf)%d[1],d[0]+(int(qf)+1)%d[1],qf%1];r[14:17]=m.c;x,y=p;H=.95*m.k;sky=np.zeros(3);sn=np.zeros(3);DL=[]
    lumI=lambda g:np.asarray(I.get(g,(0,0,0)),float)
    if 'night' in sc.grid and lumI('night').sum()>0:
        n=lumI('night');En=sc.gE('night',x,y);a0=min(sc.amb0,En);mo=max(En-a0*.85,0)/max(sc.moon[2],.2);DL.append((sc.moon,np.array([.86,.98,1.18])*mo*n));sn+=En*np.array(sc.gc['night'])*n;sky+=a0*np.array([.62,.95,1.75])*n
    for g in('aur','blue'):
        if g in sc.grid and lumI(g).sum()>0:E=sc.gE(g,x,y)*np.array(sc.gc[g])*lumI(g);sky+=E;sn+=E
    if 'fw' in sc.grid and lumI('fw').sum()>0:E=sc.gE('fw',x,y)*np.array(sc.gc['fw'])*lumI('fw');sn+=E;sky+=E*.3;DL.append(([.1,.68,.72],E*1.2))
    for g in('dawn','sun','day'):
        if g in sc.grid and lumI(g).sum()>0:
            E=sc.gE(g,x,y);n=lumI(g);L=sc.sun if g!='day' else [-.9,.2,.4];sky+=E*np.array([.50,.46,.56])*n;sn+=E*np.array(sc.gc[g])*n;DL.append((L,E*np.array([2.1,1.05,.45] if g!='day' else [1.8,1.6,1.3])*n))
    for g,l in sc.lamps.items():
        k=lampI.get(g,0)
        if k<=0 or g not in sc.grid:continue
        E=sc.gE(g,x,y)*k;dx,dy,dg=l['p'][0]-x,l['p'][1]-y,l['p'][2]-z;dc=dg-H;dG=math.sqrt(dx*dx+dy*dy+dg*dg);dC=math.sqrt(dx*dx+dy*dy+dc*dc)+.12;c=np.array(sc.gc[g]);e=E/max(dg/dG,.16)*(dG*dG)/(dC*dC)
        if g!='lamps':e=min(e,sc.pow[g]*k/(dC*dC)*1.15)
        DL.append(([dx/dC,dy/dC,dc/dC],np.array([1.55,.80,.30])*e));sn+=E*c
    we=np.zeros(3);wd=np.zeros(3)
    for g in sc.G:
        if g in('night','aur','dawn','sun','day','blue','fw') or g in sc.lamps or lumI(g).sum()<=0:continue
        E=sc.gE(g,x,y)*float(lumI(g).mean());c=np.array(sc.gc[g]);q=np.array(sc.__dict__.get('pos',FAMB).get(g,[0,20,3]))-np.array([x,y,z+H]);we+=E*c;sn+=E*c;wd+=q/(np.linalg.norm(q)+.1)*E
    if we.sum()>1e-5:sky+=we*.35;DL.append((wd/(np.linalg.norm(wd)+1e-6),we*1.5))
    DL=sorted(DL,key=lambda q:-q[1].sum())[:6];r[17:20]=sky;r[20:23]=sn+.02*sc.lp;r[23]=fl(t,seed*3.7+9);r[24]=m.fr;r[25]=len(DL);o=26
    for L,E in DL:r[o:o+3]=L;r[o+3:o+6]=E;o+=6
    i=seed_of(m);r[90:93]=TUNIC[i%len(TUNIC)];r[93:96]=HAIR[(i*3)%len(HAIR)]
    near=sorted(lans,key=lambda q:(q[0]-x)**2+(q[1]-y)**2)[:4]
    for i,q in enumerate(near):
        dd=math.hypot(q[0]-x,q[1]-y)
        if dd<7:k=(.55 if m.kind else .30) if dd<.75*m.k+.1 else 1;r[o+6*i:o+6*i+6]=[q[0],q[1],q[2],q[3]*k,q[4]*k,q[5]*k]
    return r
def bloom(img):
    h=np.minimum(img[...,:3],9.);
    a=cv2.resize(h,(OW//2,OH//2),interpolation=cv2.INTER_AREA);l=a.max(-1,keepdims=True);a=a/(1+l*.16);ch=[a]
    for i in range(6):a=cv2.pyrDown(a);ch.append(a)
    for i in range(6,0,-1):ch[i-1]=ch[i-1]+cv2.GaussianBlur(cv2.resize(ch[i],(ch[i-1].shape[1],ch[i-1].shape[0]),interpolation=cv2.INTER_LINEAR),(3,3),0)*.92
    return cv2.resize(ch[0],(OW,OH),interpolation=cv2.INTER_LINEAR)
SKYN=dict(zen=(.0011,.0034,.0125),hor=(.015,.0285,.054))
class Frame:
    """everything one picture needs"""
    def __init__(f,place,t):
        f.p=place;f.t=t;f.I={};f.people=[];f.view=(0,0,1.);f.lean=(0,0);f.focus=1/13.;f.spr=[];f.streak=[];f.snow=1500;f.snowamb=(.012,.019,.034);f.wind=(.55,.12);f.aur=0.;f.zen=SKYN['zen'];f.hor=SKYN['hor'];f.glow=((0,1,0),(0,0,0),0.,0.);f.cloud=0;f.cc=(0,)*6;f.star=1.;f.haze=(.011,.021,.042);f.hazed=2600.;f.hazea=.55;f.hazesun=(0,0,0);f.ex=8.;f.fade=(1,1,1);f.fog=.0056;f.walkgain=1.;f.hero=.62;f.folk=.10;f.snowscale=1.;f.snowfocus=9.;f.text=[];f.lampk={};f.sundir=None;f.grain=.0055;f.sat=1.06;f.bk=.085;f.over=None;f.lights=[];f.post=None
BUF={}
PROF={}
def tick(k,t0):
    t=time.thread_time();PROF[k]=PROF.get(k,0)+t-t0;return t
def paint(f):
    sc=scene(f.p);t=f.t;cx,cy,zm=f.view
    asp=OW/OH;pa=sc.tw/sc.th
    hx=zm if asp>pa else zm*asp/pa;hy=hx*pa/asp;lim=lambda c,h:min(max(c,-(1-h-.004)),1-h-.004) if h<.996 else 0.;cx=lim(cx,hx);cy=lim(cy,hy);v=f32([cx,cy,hx,hy,f.lean[0],f.lean[1],f.focus])
    I={k:np.broadcast_to(np.asarray(q,float),(3,))*GAIN.get(k,1) for k,q in f.I.items() if k in sc.G};lampI={}
    keys=[k for k in sc.lamps if k in('L1','L2','L3','fire')][:3]
    for j,g in enumerate(sc.lamps):
        if g in I and I[g].sum()>0:q=fl(t,j*2.3+ord(sc.n))*f.lampk.get(g,1);I[g]=I[g]*q;lampI[g]=float(I[g].mean())
    lp=np.zeros((4,3),np.float32);li=np.zeros(4,np.float32);mode=np.zeros(len(sc.G),np.int32);inten=np.zeros((len(sc.G),3),np.float32)
    for i,g in enumerate(sc.G):
        inten[i]=I.get(g,(0,0,0))
        if g in keys:mode[i]=1+keys.index(g)
        elif g in('night','dawn','day','sun'):mode[i]=4
    for j,g in enumerate(keys):
        lp[j]=sc.lamps[g]['p']
        if lampI.get(g,0)>0:li[j]=lampI[g]*min(sc.pow[g],sc.lp*(1.1 if g=='fire' else 1.3))
    ps=[];lans=[]
    for i,m in enumerate(f.people):
        p,h,ph,bl,_=m.state(t);z=sc.gz(*p);q=lantern_at(p,z,h,ph,bl,m.k,m.kind,t,m.seed);k=sc.lp*(f.hero if m.kind==0 else f.folk*(.7 if m.k<.8 else 1))*fl(t,i*3.7+9)*f.walkgain;lans.append([*q,k,k*.50,k*.185])
    vis=f32([l for l in lans if l[3]>0] or np.zeros((0,6)))[:14]
    allL=[l for l in lans]
    rows=[person(sc,m,t,I,lampI,allL,i) for i,m in enumerate(f.people)]
    PC=f32([[r[0],r[1],r[2],r[3]] for r in rows] or np.zeros((0,4)))
    x0=max(int(((cx-hx)*.5+.5)*sc.W)-46,0);x1=min(int(((cx+hx)*.5+.5)*sc.W)+46,sc.W);y0=max(int((.5-(cy+hy)*.5)*sc.H)-46,0);y1=min(int((.5-(cy-hy)*.5)*sc.H)+46,sc.H);x0&=~1;y0&=~1
    T0=time.thread_time();g=f.glow;C.sky(sc.h,512,384,F_(t),F_(f.aur),P(f32(f.zen)),P(f32(f.hor)),P(f32([*g[0],*g[1],g[2],g[3]])),F_(f.cloud),P(f32(f.cc)),30,P(sc.sky))
    T0=tick('sky',T0)
    if 'src' not in BUF or BUF['src'].size<(y1-y0)*(x1-x0)*4:BUF['src']=np.empty(sc.W*max(sc.H,1920)*4,np.float32)
    if 'out' not in BUF:BUF['out']=np.empty((OH,OW,4),np.float32);BUF['zo']=np.empty((OH,OW),np.float32);BUF['u8']=np.empty((OH,OW,3),np.uint8)
    src,out,zo,u8=BUF['src'],BUF['out'],BUF['zo'],BUF['u8'];sd=f.sundir or (sc.sun if sc.sun and (I.get('dawn',np.zeros(3)).sum()+I.get('sun',np.zeros(3)).sum()>.3) else sc.moon)
    hz=f32([*f.haze,f.hazed,f.hazea,*(sc.sun or (0,1,0)),*f.hazesun]);foot=P(sc.foot) if sc.foot is not None else None
    C.shade(sc.h,x0,y0,x1,y1,P(inten),P(mode),3,P(lp),P(li),len(vis),P(vis),len(PC),P(PC),P(f32(sd)),F_(.018),F_(f.fog),P(f32([1,.50,.185])),foot,P(sc.sky),512,384,P(hz),F_(16.),F_(0),P(src))
    T0=tick('shade',T0);C.warp(sc.h,P(src),x0,y0,x1,y1,P(v),OW,OH,P(out),P(zo))
    T0=tick('warp',T0)
    if f.star>0:C.stars(P(v),OW,OH,len(sc.st),P(sc.st),F_(t),F_(f.star*.13),P(out))
    if f.streak:S=f32(np.concatenate(f.streak));C.streaks(sc.h,P(v),OW,OH,len(S),P(S),P(out),P(zo))
    if rows:R=f32(rows);C.people(sc.h,MAN.h,len(R),P(R),P(v),OW,OH,P(out),P(zo))
    T0=tick('people',T0)
    if len(sc.gl):C.glints(sc.h,P(v),OW,OH,len(sc.gl),P(sc.gl),F_(t),F_(.55),P(out),P(zo))
    S=[list(q) for q in f.spr]
    for g,l in sc.lamps.items():
        gv=lampI.get(g,0)
        if gv>0 and g!='fire' and sc.n not in 'FE':S.append([*l['p'],.55,.17*gv,.08*gv,.026*gv,0,0,1,0,0]);S.append([l['p'][0],l['p'][1],l['p'][2]-.02,.075,1.5*gv,.62*gv,.12*gv,0,0,.7,0,0])
    for i,l in enumerate(lans):
        if l[3]>0:q=(.10 if f.people[i].kind else .16)*f.walkgain;S.append([l[0],l[1],l[2],.34,q,q*.48,q*.15,0,0,1,0,0])
    if S:S=f32(S);C.sprites(sc.h,P(v),OW,OH,F_(t),len(S),P(S),P(out),P(zo),F_(.32))
    if f.snow>0:
        L=f32([[*lp[j],li[j],li[j]*.5,li[j]*.185] for j in range(3) if li[j]>0]+[l for l in lans if l[3]>0][:8]+f.lights or np.zeros((0,6)));C.snow(sc.h,P(v),OW,OH,F_(t),int(f.snow),P(f32(f.snowamb)),P(f32(f.wind)),len(L),P(L),F_(f.snowfocus),F_(f.snowscale),P(out),P(zo))
    T0=tick('sprites',T0);np.nan_to_num(out,copy=False);bl=bloom(out);T0=tick('bloom',T0);C.finish(P(out),P(np.ascontiguousarray(bl)),OW,OH,F_(f.ex),F_(f.bk),P(f32(f.fade)),int(t*3000)&0xffffff,F_(f.grain),F_(f.sat),P(u8))
    T0=tick('finish',T0)
    for tx in f.text:tx(u8)
    return u8
def flames(sc,g,v,t,H=1.12,B=1.):
    l=sc.lamps[g];F=.26*v;S=[]
    for q in range(6):
        a=q*1.257+t*.05;r=.19*B if q else 0;h=H*(.36+.10*math.sin(q*2.7)+.05*math.sin(t*3.1+q*2)) if q else H*(.80+.05*math.sin(t*2.3));S.append([l['p'][0]+math.cos(a)*r,l['p'][1]+math.sin(a)*r*.6-(.08 if q else 0),l['p'][2]-.38+h*.92,h,F,F,F,0,1,.80 if q else .62,.10*math.sin(t*1.7+q),q*1.37+1])
    return S
