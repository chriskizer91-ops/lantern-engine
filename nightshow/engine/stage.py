"""draws one moment.  Stage(W,H).picture(scene) -> uint8 picture.  what a scene may hold is said in Stage.picture"""
import ctypes as ct,numpy as np,cv2,json,math,os
from where import *;H_=BUILD;C=ct.CDLL(H_+'p.so');f,i,p=ct.c_float,ct.c_int,ct.c_void_p;cv2.setNumThreads(1)
P=lambda a:a.ctypes.data_as(p)
class Cam(ct.Structure):_fields_=[(k,f) for k in 'px py pz rx ry rz ux uy uz fx fy fz f cx cy'.split()]
class Sky(ct.Structure):_fields_=[('p',p),('w',i),('h',i),('turn',f),('gain',f)]
class Lens(ct.Structure):_fields_=[('focus',f),('K',f),('maxc',f)]
class Wat(ct.Structure):_fields_=[(k,i if k=='n' else f) for k in 'x0 z0 size n amp t r0 floor ax ay az caus haze hr hg hb tx tz tc ts shade rough'.split()]
class Part(ct.Structure):_fields_=[('v',p),('i',p),('nt',i),('M',f*12)]
C.sky_fill.argtypes=[p,i,i,p,p,i,i,i];C.lanterns.argtypes=[p,p,i,i,p,p,p,i,p,p,i,p,i,i];C.stars.argtypes=[p,i,i,p,p,i,i,f];C.drops.argtypes=[p,i,i,p,p,i,p,i]
C.waves.argtypes=[p,p,i,f,f,i,f];C.poke.argtypes=[p,i,f,f,f,f];C.slopes.argtypes=[p,i,f,p,i];C.fill.argtypes=[p,i,f];C.smoke.argtypes=[p,i,i,p,p,i,p,i,i];C.ground_light.argtypes=[p,p,i,p,p,i]
C.water.argtypes=[p,i,i,i,i,p,p,p,p,i,i,i,i,p,i,p,i,i,p,i,i,f];C.truck.argtypes=[p,p,i,i,p,p,i,i,i,p,p,p,p,p,i,p,f,p,f,f,f,p];C.develop.argtypes=[p,i,i,i,i,p,i,i,p,f,f,f,f,ct.c_uint,f,f,f]
LAN='x y z m0 m1 m2 m3 m4 m5 m6 m7 m8 size fire flick seed tr tg tb dark side ar ag ab br bg bb wet moonk fade'.split();LI={k:n for n,k in enumerate(LAN)}
FIRE=np.array([1.,.50,.17],np.float32)
def camera(eye,at,fov,W,H,roll=0.):
    e=np.asarray(eye,float);F=np.asarray(at,float)-e;F/=np.linalg.norm(F);R=np.cross(F,[0,1,0]);R/=np.linalg.norm(R);U=np.cross(R,F);c,s=math.cos(roll),math.sin(roll);R,U=R*c+U*s,U*c-R*s
    return Cam(*e,*R,*U,*F,H/2/math.tan(math.radians(fov)/2),W/2,H/2)
def props(lamps=1.,brake=0.,cabin=0.):
    """the truck's materials, after the game's own list: metal rough clear clearR emission spec, and a colour of their own (or minus: times the model's)"""
    A=np.zeros((128,11),np.float32);A[:,1]=.6;A[:,3]=.08;A[:,7]=1;A[:,8:]=-1
    def s(k,metal=0,rough=.5,clr=0,cr=.08,em=(0,0,0),spec=1.,alb=None):A[k]=[metal,rough,clr,cr,*em,spec,*(alb or(-1,-1,-1))]
    s(1,0,.35,1.,.04,alb=(.62,.635,.66));s(0,0,.4,.6,.1);s(2,0,.03,1,.02,alb=(.012,.014,.018),spec=2.5);s(3,0,.03,1,.02,alb=(.03,.036,.042),spec=2.5);s(5,1,.16,alb=(.55,.56,.6));s(12,1,.28,alb=(.10,.10,.105));s(13,0,.5,alb=(.05,.05,.055));s(14,0,.8,alb=(.07,.07,.075));s(19,0,.25,.6,.06,alb=(.45,.02,.01))
    s(27,0,.7,spec=.4);s(70,0,.03,1,.02,alb=(.02,.02,.02),spec=1.6);s(108,0,.03,1,.02,alb=(.02,.02,.02),spec=1.6,em=np.array([1.,.93,.80])*.30*lamps);s(97,0,.03,1,.02,alb=(.02,)*3,em=np.array([1.,.93,.8])*.05*lamps)
    s(71,0,.2,alb=(.6,)*3,em=np.array([1.,.92,.78])*2.6*lamps);s(72,0,.14,1,.05);s(73,0,.65);s(74,0,.9);s(75,0,.8);s(76,0,.85,spec=.6);s(77,0,.8,spec=.6);s(78,1,.2);s(79,1,.08,alb=(.84,.85,.87));s(80,.85,.42);s(81,1,.05,alb=(.9,)*3)
    s(82,0,.05,1,.03,alb=(.6,.22,.02),em=np.array([1.,.42,.05])*.55*lamps);s(83,0,.05,1,.03,alb=(.45,.01,.006),em=np.array([1.,.035,.018])*(.42*lamps+1.6*brake));s(7,0,.1,1,.03,alb=(.25,.01,.01),em=np.array([1.,.035,.018])*(.42*lamps+1.6*brake))
    s(84,0,.85);s(85,0,.95);s(86,0,.35);s(87,.8,.36);s(88,1,.34);s(89,0,.8);s(90,1,.03,alb=(.9,)*3);s(91,0,.05,1,.02,alb=(.01,)*3);s(92,0,.38,.5,.08);s(93,.7,.5);s(94,0,.85);s(95,0,.72,alb=(.030,.030,.032));s(96,.5,.08,alb=(.85,.86,.88),em=np.array([1.,.93,.80])*3.6*lamps);s(98,0,.15,1,.03,alb=(.32,.004,.002));s(100,0,.9);s(101,0,.7);s(102,0,.95);s(103,0,.42,.6,.08);s(104,.6,.42);s(105,0,.62);s(106,0,.36,.8,.06);s(8,0,.1,em=np.array([1.,.93,.8])*2.6*lamps);s(9,0,.3,em=np.array([.85,.92,1.])*.9*lamps);s(10,0,.1,em=np.array([1.,.42,.05])*.4*lamps)
    return np.concatenate([A[:,:8].ravel(),A[:,8:].ravel()]).astype(np.float32)
class Stage:
    def __init__(s,W=1920,H=1080,best=2):
        s.W,s.H,s.best=W,H,best;b=np.memmap(os.environ.get('SKY',H_+'skies/stars.bin'),np.float16,'r',shape=(1024,8192,4));g=H_+'sky.npy'
        if not os.path.exists(g):np.save(H_+'sky.tmp.npy',np.asarray(b[...,:3],np.float32));os.replace(H_+'sky.tmp.npy',g)
        lo=cv2.resize(np.load(g),(512,64),interpolation=cv2.INTER_AREA);s.sky=np.load(H_+'sky4k.npy' if os.path.exists(H_+'sky4k.npy') else g,mmap_mode='r');pad=np.hstack([lo[:,-64:],lo,lo[:,:64]]);s.sk2=np.ascontiguousarray(cv2.GaussianBlur(pad,(0,0),4,borderType=cv2.BORDER_REPLICATE)[:,64:-64]);s.sk3=np.ascontiguousarray(cv2.GaussianBlur(pad,(0,0),14,borderType=cv2.BORDER_REPLICATE)[:,64:-64])
        s.paper=np.load(H_+'paper.npy');s.dec=np.load(H_+'decals.npy',mmap_mode='r');m=np.load(H_+'salt.npy');s.salt=[m]
        while s.salt[-1].shape[0]>6 and s.salt[-1].shape[0]%2==0:s.salt.append(cv2.resize(s.salt[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        s.saltp=(p*len(s.salt))(*[q.ctypes.data for q in s.salt]);s.sn=m.shape[0];s.mx,s.my=W//24,H//18
        r=np.random.default_rng(77);n=15000+90000;d=r.standard_normal((n,3));d/=np.linalg.norm(d,axis=1)[:,None];d[:,1]=np.abs(d[:,1]);mag=np.minimum((1-r.random(n))**(-1/1.35)*.10,14);mag[15000:]=.018+.075*r.random(n-15000)**2.5;t=r.random(n)[:,None];col=np.where(t<.5,np.array([1.,.80,.62])*(1-2*t)+np.array([1.,.97,.95])*2*t,np.array([1.,.97,.95])*(2-2*t)+np.array([.68,.80,1.])*(2*t-1));el=np.arcsin(d[:,1])/(math.pi/2)
        s.st=np.zeros((n,7),np.float32);s.st[:,:3]=d;s.st0=(col*mag[:,None]).astype(np.float32);s.stm=mag;s.gap=b;s.stw=r.uniform(2,7,n),r.random(n)*7;s.el=el;s.truck=None
    def load_truck(s):
        J=json.load(open(H_+'truck.json'));s.info=J['info'];s.truck={}
        for k in('body','bodyG','hood','wheel','brake'):s.truck[k]=(np.fromfile(H_+k+'.v',np.float32).reshape(-1,12),np.fromfile(H_+k+'.i',np.uint32))
    def star_list(s,turn,t,H):
        u=np.arctan2(s.st[:,2],s.st[:,0])/(2*math.pi)+turn;x=((u%1)*8192).astype(int)%8192;y=np.clip(np.sqrt(s.el)*1024,0,1023).astype(int);g=np.asarray(s.gap[y,x,3],np.float32);g=np.clip(g,0,1)**2;tw=1+.22*np.sin(t*s.stw[0]+s.stw[1])*(1-.6*s.el);ex=1-np.exp(-s.el*9.);s.st[:,3:6]=s.st0*(g*tw*ex)[:,None];s.st[:,6]=np.maximum(H/1080*.62*(1+.10*np.log1p(s.stm*2)),.5);return s.st
    def truck_parts(s,q):
        """q: x z yaw steer spin pitch roll heave"""
        if s.truck is None:s.load_truck()
        I=s.info;cy,sy=math.cos(q['yaw']),math.sin(q['yaw']);Y=np.array([[cy,0,-sy],[0,1,0],[sy,0,cy]]);Y=np.array([[cy,0,-sy],[0,1,0],[sy,0,cy]]);a,b=q.get('pitch',0.),q.get('roll',0.);B=Y@np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])@np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]]);o=np.array([q['x'],q.get('heave',0.),q['z']]);R=I['R'];piv=np.array([0,.8,0]);out=[]
        def add(k,M,t):v,ix=s.truck[k];m=np.hstack([M,np.asarray(t,float)[:,None]]).astype(np.float32).ravel();out.append(Part(v.ctypes.data,ix.ctypes.data,len(ix)//3,(f*12)(*m)))
        t=o+Y@piv-B@piv;add('body',B,t);add('bodyG',B,t)
        # the first two parts give the size of the picture; the hood is counted with them
        W=[]
        for fr in(1,0):
            for sd in(1,-1):
                x=I['fx'] if fr else I['fx']-I['wb'];z=sd*I['tw'];st=q.get('steer',0.) if fr else 0.;an=-q.get('spin',0.);S=np.array([[math.cos(st),0,-math.sin(st)],[0,1,0],[math.sin(st),0,math.cos(st)]]);side=np.diag([sd,1,sd]) if sd<0 else np.eye(3);Z=np.array([[math.cos(an),-math.sin(an),0],[math.sin(an),math.cos(an),0],[0,0,1]]);c=np.array([q['x'],0,q['z']])+Y@np.array([x,R,z]);W.append((Y@S@Z@side,Y@S@side,c))
        for M,M2,c in W:add('wheel',M,c);add('brake',M2,c)
        add('hood',B,t);return (Part*len(out))(*out),len(out)
    def picture(s,q,raw=False):
        """cam=(eye,at,fov[,roll]) focus=metres K=blur A=lanterns above (n,30) Ad=their moons U Ud=the ones below; truck={…}; G=slopes of the moving water (levels) patch=(x0,z0,size,n)
           turn=how the sky stands, expo, gsky, gstar, r0 floor amp caus haze lampk (light of lanterns on the ground) tl (on the truck)"""
        W,H=s.W,s.H;c=camera(q['cam'][0],q['cam'][1],q['cam'][2],W,H,q['cam'][3] if len(q['cam'])>3 else 0.);mx,my=s.mx,s.my;UW,UH=W+2*mx,H+2*my;cu=Cam.from_buffer_copy(c);cu.cx+=mx;cu.cy+=my;t=q.get('t',0.)
        S=Sky(s.sky.ctypes.data,8192,1024,q.get('turn',.5),q.get('gsky',1.));S2=Sky(s.sk2.ctypes.data,512,64,S.turn,S.gain);S3=Sky(s.sk3.ctypes.data,512,64,S.turn,S.gain);ln=Lens(q.get('focus',20.),q.get('K',0.)*H/1080,q.get('maxc',70.)*H/1080)
        B=np.zeros((H,W,3),np.float32);U=np.zeros((UH,UW,3),np.float32);D=np.full((UH,UW),3000.,np.float32);C.sky_fill(P(B),W,H,ct.byref(c),ct.byref(S),0,H,0);C.sky_fill(P(U),UW,UH,ct.byref(cu),ct.byref(S),0,UH,1)
        sb=min(max(ln.K*abs(1/3000-1/ln.focus),0),ln.maxc)
        st=s.star_list(S.turn,t,H).copy();st[:,6]=np.sqrt(st[:,6]**2+(sb*.5)**2);gs=q.get('gstar',1.)*.055*(H/1080)**2
        if gs>0:C.stars(P(B),W,H,ct.byref(c),P(st),len(st),0,gs);C.stars(P(U),UW,UH,ct.byref(cu),P(st),len(st),1,gs)
        if sb>1.2:B=cv2.GaussianBlur(B,(0,0),sb*.45);U=cv2.GaussianBlur(U,(0,0),sb*.45)
        A=np.asarray(q['A'],np.float32).reshape(-1,30);Ad=np.asarray(q['Ad'],np.int32);UL=np.asarray(q['U'],np.float32).reshape(-1,30);Ud=np.asarray(q['Ud'],np.int32);eye=np.array(q['cam'][0]);fw=np.array([c.fx,c.fy,c.fz])
        for tx,al,wd,yaw_,lift,und in q.get('words',[]):
            if al<=0:continue
            X,Y=(U,UH) if und else (B,H);cc=cu if und else c;d=np.array([math.cos(yaw_),0,math.sin(yaw_)]);z=d@fw
            if z<.2:continue
            sx=cc.cx+cc.f*(d@np.array([c.rx,c.ry,c.rz]))/z;sy=cc.cy-cc.f*(d@np.array([c.ux,c.uy,c.uz]))/z;m=words(tx,int(cc.f*wd));h,w=m.shape;m=m[::-1] if und else m;y0=int(sy+lift*cc.f) if und else int(sy-lift*cc.f)-h;x0=int(sx-w/2);a,b=max(0,y0),min(X.shape[0],y0+h);e,g_=max(0,x0),min(X.shape[1],x0+w)
            if b>a and g_>e:X[a:b,e:g_]+=(m[a-y0:b-y0,e-x0:g_-x0]*al)[...,None]*np.array(q.get('wcol',(.34,.25,.17)),np.float32)
        T=q.get('truck');lg=self_light(A,UL,q);lg=np.ascontiguousarray(np.concatenate([lg,np.asarray(q['lights'],np.float32)])) if q.get('lights') is not None and len(q['lights']) else lg;tl=lg.copy();tl[:,3:]*=q.get('tl',1.)
        if q.get('behind'):q['behind'](U,cu,1);q['behind'](B,c,0)
        def world(X,D_,w,h,cc,L,d,under):
            if len(L):z=(L[:,:3]-eye)@fw;o=np.argsort(-z,kind='stable');L,d,z=np.ascontiguousarray(L[o]),np.ascontiguousarray(d[o]),z[o]
            else:z=np.zeros(0)
            k=0
            if T is not None:
                pp,n=s.truck_parts(T);tz=(np.array([T['x'],0.9*(-1 if under else 1),T['z']])-eye)@fw;k=int((z>tz).sum())
            def go(a,b):
                if b>a:C.lanterns(P(X),P(D_) if D_ is not None else None,w,h,ct.byref(cc),P(L[a:b]),P(d[a:b]),b-a,ct.byref(ln),P(s.paper),s.paper.shape[0],P(s.dec),512,s.best)
            go(0,k)
            if T is not None:
                pr=props(T.get('lampsU',T.get('lamps',1.)) if under else T.get('lamps',1.),T.get('brake',0.));amb=np.array(q.get('tamb',[[.010,.008,.022],[.006,.005,.014],[.004,.0015,.003],[.0,.0,.0]]),np.float32).ravel()*q.get('tambk',1.);mud=np.array(T.get('mud',[.5,1.2]),np.float32)
                C.truck(P(X),P(D_) if D_ is not None else None,w,h,ct.byref(cc),pp,n,under,q.get('tss',2),P(pr),ct.byref(S),ct.byref(S2),ct.byref(S3),P(tl),len(tl),P(amb),.55,ct.byref(ln),T['x'],1.2,T['z'],P(mud))
            go(k,len(L))
        world(U,D,UW,UH,cu,UL,Ud,1)
        if 'drops' in q and len(q['drops']):C.drops(P(U),UW,UH,ct.byref(cu),P(q['dropsU']),len(q['dropsU']),ct.byref(ln),-1)
        if q.get('afterU'):q['afterU'](U,cu)
        # light on the salt, on a coarse net over the picture
        es=8.;EW,EH=int(W/es)+2,int(H/es)+2;X,Y=np.meshgrid((np.arange(EW)+.5)*es,(np.arange(EH)+.5)*es);a=(X-c.cx)/c.f;b=(c.cy-Y)/c.f;dy=c.fy+a*c.ry+b*c.uy;tt=np.where(dy<-1e-4,c.py/np.maximum(-dy,1e-4),1e4);tt=np.minimum(tt,1e4);px=(c.px+(c.fx+a*c.rx+b*c.ux)*tt).astype(np.float32).ravel();pz=(c.pz+(c.fz+a*c.rz+b*c.uz)*tt).astype(np.float32).ravel();E=np.zeros((5,EW*EH),np.float32);C.ground_light(P(px),P(pz),EW*EH,P(E),P(lg),len(lg))
        if T is not None and T.get('lamps',1.)>0:                                                # the headlights lie on the water in front of the truck
            cy,sy=math.cos(T['yaw']),math.sin(T['yaw']);u=(px-T['x'])*cy+(pz-T['z'])*sy-2.6;v=-(px-T['x'])*sy+(pz-T['z'])*cy
            for sd in(-.62,.62):
                d=np.hypot(u,v-sd)+.1;an=np.arctan2(v-sd,np.maximum(u,.01));g=np.exp(-(an/.30)**2)*(1-np.exp(-(np.maximum(u,0)/1.6)**2))/(1+(d/7.)**2)**1.0*(u>0)*T.get('beam',.05)*T.get('lamps',1.);E[0]+=g;E[1]+=g*.90;E[2]+=g*.72
        G=q.get('G');pt=q.get('patch',(0.,0.,1.,0));n0=pt[3]
        if G is None:G=[np.zeros((2,2,3),np.float32)];pt=(1e9,1e9,1.,2)
        Gp=(p*len(G))(*[g.ctypes.data for g in G]);hz=q.get('hazec',(.020,.010,.034));TT=T or dict(x=1e6,z=1e6,yaw=0.)
        w=Wat(pt[0],pt[1],pt[2],pt[3],q.get('amp',.0010),t,q.get('r0',.34),q.get('floor',1.),*q.get('famb',(.0035,.0030,.0085)),q.get('caus',.10),q.get('haze',.0010),*hz,TT['x'],TT['z'],math.cos(TT['yaw']),math.sin(TT['yaw']),.62,q.get('rough',0.))
        C.water(P(B),W,H,0,H,ct.byref(c),ct.byref(w),P(U),P(D),UW,UH,mx,my,Gp,len(G),s.saltp,s.sn,len(s.salt),P(E),EW,EH,es)
        world(B,None,W,H,c,A,Ad,0)
        if 'drops' in q and len(q['drops']):C.drops(P(B),W,H,ct.byref(c),P(q['drops']),len(q['drops']),ct.byref(ln),1)
        if q.get('after'):q['after'](B,c)
        if raw:return B
        return s.develop(B,q)
    def develop(s,B,q):
        W,H=s.W,s.H;m=cv2.resize(np.minimum(B,9.),(W//4,H//4),interpolation=cv2.INTER_AREA);g=lambda x,k:cv2.GaussianBlur(x,(0,0),k*H/1080);h2=cv2.resize(m,(W//16,H//16),interpolation=cv2.INTER_AREA);big=lambda x:cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_CUBIC)
        gl=.40*g(m,1.6)+.27*g(m,5.)+big(.20*g(h2,4.5)+.13*g(h2,14.));gl=np.ascontiguousarray(np.maximum(gl,0).astype(np.float32));o=np.empty((H,W,3),np.uint8)
        C.develop(P(B),W,H,0,H,P(gl),W//4,H//4,P(o),q.get('expo',9.),q.get('glow',.16),q.get('vig',.42),q.get('grain',2.2),int(q.get('t',0)*1000)+1,q.get('fade',1.),q.get('satu',1.05),q.get('lift',.0));return o
def self_light(A,U,q):
    """every fire as a lamp for ground and truck: place and power.  those below the water light the salt from beneath"""
    k=q.get('lampk',.055);L=[]
    for X,g in((A,1.),(U if q.get('under_light') else A[:0],q.get('under_light',0.))):
        if len(X):
            o=np.zeros((len(X),6),np.float32);o[:,:3]=X[:,:3];o[:,1]=np.abs(o[:,1])+.05;w=X[:,LI['fire']]*X[:,LI['fade']]*k*g*X[:,LI['size']]**2;o[:,3:]=np.stack([X[:,LI['tr']]*1.,X[:,LI['tg']]*.50,X[:,LI['tb']]*.17],1)*w[:,None];L.append(o[w>1e-6])
    o=np.concatenate(L) if L else np.zeros((0,6),np.float32);return np.ascontiguousarray(o if len(o) else np.zeros((1,6),np.float32))
DAYS=json.load(open(H_+'days.json'));ILL=np.array(DAYS['ill']);
def lantern_rows(pos,yaw=0.,tilt=None,size=1.,fire=1.,flick=0.,seed=None,tint=(1,1,1),side=0.,up=(.007,.0065,.020),dn=(.006,.005,.014),wet=0.,moonk=1.,fade=1.,mirror=False,turnover=None):
    """rows for the painter. yaw turns the moon; tilt=(ax,az) leans; turnover 0..1 swings it from upside down to upright"""
    pos=np.atleast_2d(np.asarray(pos,np.float32));n=len(pos);o=np.zeros((n,30),np.float32);o[:,:3]=pos;yaw=np.broadcast_to(yaw,n);ax,az=(np.zeros(n),np.zeros(n)) if tilt is None else (np.broadcast_to(tilt[0],n),np.broadcast_to(tilt[1],n));cy,sy=np.cos(yaw),np.sin(yaw)
    Y=np.stack([np.sin(ax),np.cos(ax)*np.cos(az),np.sin(az)],1);Y/=np.linalg.norm(Y,axis=1)[:,None];Zf=np.stack([cy,0*cy,sy],1);X=np.cross(Y,Zf);X/=np.linalg.norm(X,axis=1)[:,None];Z=np.cross(X,Y);
    if mirror:
        for v in(X,Y,Z):v[:,1]*=-1
        o[:,1]*=-1
    if turnover is not None:
        a=np.broadcast_to(np.asarray(turnover,float),n)*np.pi;c,s=np.cos(a)[:,None],np.sin(a)[:,None];Y,Z=Y*c+Z*s,Z*c-Y*s
    o[:,3:6]=X;o[:,6:9]=Y;o[:,9:12]=Z;S=lambda k,v:o.__setitem__((slice(None),LI[k]),v);S('size',size);S('fire',fire);S('flick',flick);S('seed',np.arange(n)*.618%1 if seed is None else seed);t=np.broadcast_to(np.asarray(tint,np.float32),(n,3));o[:,LI['tr']:LI['tb']+1]=t;S('side',side)
    o[:,LI['ar']:LI['ab']+1]=up;o[:,LI['br']:LI['bb']+1]=dn;S('wet',wet);S('moonk',moonk);S('fade',fade);return o

_W={}
def words(tx,w):
    """letters of light, w dots wide"""
    k=(tx,w)
    if k in _W:return _W[k]
    from PIL import Image,ImageDraw,ImageFont
    F=ImageFont.truetype(FONTS+'marc.ttf',300);gap=70;im=Image.new('L',(6000,460));d=ImageDraw.Draw(im);x=40
    for ch in tx:d.text((x,330),ch,font=F,fill=255,anchor='ls');x+=d.textlength(ch,font=F)+gap
    a=np.asarray(im)[:, :int(x-gap+40)];r=np.nonzero(a.max(1))[0];a=a[max(0,r[0]-6):r[-1]+7];_W.clear() if len(_W)>8 else None;_W[k]=cv2.resize(a,(w,max(2,int(a.shape[0]*w/a.shape[1]))),interpolation=cv2.INTER_AREA).astype(np.float32)/255;return _W[k]
