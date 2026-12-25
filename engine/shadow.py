"""light and shadow: no place and nobody in it. One lamp, haze, a wet concrete floor, and threads.
   Every plucked note is a string of light that swings its beam through the haze. A lamp can be pulled apart into three colours,
   and then every beam and every shadow is in colour. When the song is big, so is the harp: walls of strings, beams to the ceiling."""
import os,math,ctypes as ct,numpy as np,cv2
os.environ.setdefault('OPENBLAS_NUM_THREADS','1');cv2.setNumThreads(1)
from paths import BUILD,OUT,OW,OH
C=ct.CDLL(BUILD+'/shadow.so');F_=ct.c_float;TAU=2*math.pi
def f32(a):return np.ascontiguousarray(a,np.float32)
def P(a):return a.ctypes.data_as(ct.c_void_p)
def PP(L):return (ct.c_void_p*len(L))(*[a.ctypes.data for a in L])
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def mix(a,b,k):return a+(b-a)*k
def unit(v):v=np.asarray(v,float);return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
BONE=np.array([1.,.93,.80]);RED=np.array([1.,.10,.045]);BLUE=np.array([.10,.42,1.]);ICE=np.array([.62,.84,1.]);GOLD=np.array([1.,.66,.24]);EMBER=np.array([1.,.23,.05])
# ═════ the floor: poured concrete, wet in places, cracked
def _noise(n,oct,r,p=.55):
    o=np.zeros((n,n),np.float32);a=1.
    for k in oct:
        z=r.random((k,k)).astype(np.float32);z=np.pad(z,4,mode='wrap');s=n//k;z=cv2.resize(z,((k+8)*s,(k+8)*s),interpolation=cv2.INTER_CUBIC)[4*s:4*s+n,4*s:4*s+n];o+=a*(z-.5);a*=p
    return o
def ground(n=2048,TS=9.,seed=3):
    f=os.path.join(BUILD,f'ground{n}.npy')
    if not os.path.exists(f):
        r=np.random.default_rng(seed);h=_noise(n,(4,8,16,32,64,128,256,512),r,.62);h/=h.std();fine=_noise(n,(256,512,1024),r,.8);fine/=fine.std();pores=np.zeros((n,n),np.float32)
        for _ in range(5200):cv2.circle(pores,tuple(int(q) for q in r.integers(0,n,2)),int(r.choice([1,1,1,2,2,3])),float(r.uniform(.3,1)),-1,16)
        wetn=_noise(n,(4,8,16,32,64,128),r,.5);wetn/=wetn.std();wet=np.clip((wetn-.25-.16*h)*1.6+.5,0,1);col=np.clip(.20+.045*h+.03*fine-.06*pores,.05,.5)*(1-.45*wet)
        cr=np.zeros((n,n),np.float32);arr=np.ones((n,n),np.float32)*9;cx=np.array([0.,n*.76])
        def seg(p,q,w,a):
            for ox in(-n,0,n):
                for oy in(-n,0,n):
                    A=(int((p[0]+ox)*8),int((p[1]+oy)*8));B=(int((q[0]+ox)*8),int((q[1]+oy)*8));m=[min(A[0],B[0]),max(A[0],B[0]),min(A[1],B[1]),max(A[1],B[1])]
                    if m[1]<-80 or m[0]>n*8+80 or m[3]<-80 or m[2]>n*8+80:continue
                    cv2.line(cr,A,B,1.,max(int(round(w)),1),cv2.LINE_AA,3);cv2.line(arr,A,B,float(a),max(int(round(w))+6,3),8,3)
        def walk(p,a,L,w,t,dep):
            q=np.array(p,float);st=n/170.
            for i in range(int(L/st)):
                a+=r.normal()*.38;z=q+np.array([math.cos(a),math.sin(a)])*st*r.uniform(.5,1.5);f_=1-i*st/L;seg(q,z,w*(.35+.65*f_),t);t+=st/n*.9;q=z
                if dep<3 and r.random()<.105:walk(q,a+r.choice([-1,1])*r.uniform(.5,1.2),L*f_*r.uniform(.3,.6),w*.6,t,dep+1)
        for k in range(8):walk(cx+r.normal(size=2)*n*.02,-math.pi/2+(k-3.5)*.36+r.normal()*.12,n*r.uniform(.5,.85),4.2,.0,0)
        h2=h*.010*(1-.85*wet)+fine*.0011*(1-wet)-pores*.006*(1-wet)-cv2.GaussianBlur(cr,(0,0),1.4)*.016;px=TS/n;gx=(np.roll(h2,-1,1)-np.roll(h2,1,1))/(2*px);gy=(np.roll(h2,-1,0)-np.roll(h2,1,0))/(2*px);np.save(f+'.tmp.npy',np.stack([gx,gy,col,wet,np.clip(cv2.GaussianBlur(cr,(0,0),.8)*1.2,0,1),cv2.erode(arr,np.ones((5,5)))],2).astype(np.float32));os.replace(f+'.tmp.npy',f)
    t=np.load(f);L=[t]
    while len(L)<6:t=cv2.resize(t,(t.shape[1]//2,)*2,interpolation=cv2.INTER_AREA);L.append(f32(t))
    return L,TS
# ═════ the stage
class Stage:
    DG=2.2;R=1.6;GW,NF,M,A=(2048,1800,640,512) if OW>960 else (1024,900,360,300)
    def __init__(s):
        s.W,s.H=OW,OH;s.haze=1.;s.one=np.ones((s.GW,s.GW),np.float32);s.T_=np.zeros((s.GW,s.GW),np.float32);s.L=np.array([0.,2.0,0.]);s.size(1.6);s.tex,s.TS=ground();s.TW=np.array([t.shape[0] for t in s.tex],np.int32);r=np.random.default_rng(8);n=4200;s.dust=np.c_[r.uniform(-6.5,6.5,n),r.uniform(.05,6.,n),r.uniform(-13.,-1.,n),.0016+.0045*r.random(n)**3,r.random(n)];s.dv=np.c_[r.normal(size=(n,3))*[.05,.03,.04]+[.02,-.012,-.01]];s.kick=r.uniform(.4,1.6,n);s.seed=0
    def size(s,R):
        s.R=R;x=np.linspace(-R,R,s.GW,dtype=np.float32);s.U,s.V=x[None],x[::-1][:,None];s.rho=np.sqrt(s.U**2+s.V**2);s.ang=None
    def angle(s):
        if s.ang is None:s.ang=np.arctan2(s.V,s.U).astype(np.float32)
        return s.ang
    def uv(s,X):
        """world points -> where they stand in front of the lamp, in map pixels"""
        d=np.maximum(-(X[...,2]-s.L[2]),.05);u=(X[...,0]-s.L[0])/d;v=(X[...,1]-s.L[1])/d;k=(s.GW-1)/(2*s.R);return np.stack([(u+s.R)*k,(s.R-v)*k],-1)
    def px(s,X):
        q=X-s.cam[:3];z=np.maximum(q@s.cam[9:12],.05);return np.stack([s.cam[13]+s.cam[12]*(q@s.cam[3:6])/z,s.cam[14]-s.cam[12]*(q@s.cam[6:9])/z],-1),z
    def ray(s,b,mir=False):
        """searchlights in the room -> on the picture. o: where, d: which way, L: how far, w: how thick, wide: how fast it opens, c: colour"""
        O,D=np.asarray(b['o'],float),unit(b['d']);n=len(O);L=np.broadcast_to(np.asarray(b['L'],float),(n,));w=np.broadcast_to(np.asarray(b['w'],float),(n,));wd=np.broadcast_to(np.asarray(b['wide'],float),(n,));m=np.array([1.,-1.,1.]) if mir else np.ones(3);O,D=O*m,D*m
        z0=(O-s.cam[:3])@s.cam[9:12];dz=D@s.cam[9:12];L=np.where(z0+dz*L<.8,np.clip((.8-z0)/np.where(np.abs(dz)<1e-6,1e-6,dz),.01,None),L);p0,za=s.px(O);p1,zb=s.px(O+D*L[:,None]);F=s.cam[12];eye=unit(s.cam[:3]-(O+D*L[:,None]*.35));co=(eye*D).sum(1);ph=.35+.65*np.clip(co,0,1)**2;k=.5 if mir else 1.;w1=w+wd*L;c=np.asarray(b['c'],float)*ph[:,None]
        return f32(np.c_[p0*k,np.maximum(w*F/za*k,.7),p1*k,np.maximum(w1*F/zb*k,.7),np.ones(n),w/(w+wd*L*.55),c])
    def look(s,pos,at,fov,roll=0.):
        f=unit(np.array(at,float)-pos);r=unit(np.cross([0,1,0],f));u=np.cross(f,r);c,q=math.cos(roll),math.sin(roll);r,u=r*c+u*q,u*c-r*q;s.cam=f32(np.r_[pos,r,u,f,s.W*.5/math.tan(math.radians(fov)/2),s.W*.5,s.H*.5])
    def basis(s,pos,L):
        a=unit(L-pos);e1=unit(np.cross([0,1,0],a));e2=np.cross(a,e1);return f32(np.r_[a,e1,e2]),float(np.linalg.norm(L-pos))
    def kernel(s,D,hist,A,M,amax,pw,sg=.045):
        """how much each direction out of the lamp adds to each direction into the eye"""
        al=(amax*(np.linspace(0,1,A)**(1/pw)))[None].astype(np.float64);al=np.maximum(al,.004);be=np.linspace(.0,math.radians(66),M)[:,None]+1e-3;db=math.radians(66)/M;sb=np.sin(al+be);r=D*np.sin(al)/sb;t=D*np.sin(be)/sb;c=np.cos(al+be);g=.74;ph=(.62*(1-g*g)/(1+g*g-2*g*c)**1.5+.38*.30)*s.haze;near=ss(.25,1.6,t);k=ph*np.exp(-sg*(t+r))*near/(D*np.sin(al)+.10)*db*(al+be<3.0);z=r*np.cos(be);front=ss(s.DG*.93,s.DG*1.07,z);h=np.interp(r,np.arange(len(hist))*.06,hist);k2=k/ph*s.haze*(.40*(1-g*g)/(1+g*g-2*g*c)**1.5+.60*.62);return f32(k2*front),f32(k*front*h),f32(k*(1-front)*h),be[:,0]
    def draw(s,q):
        """q: everything about this moment"""
        W,H,GW=s.W,s.H,s.GW;px=W/1920;s.haze=q.get('haze',1.);q.get('R',1.6)!=s.R and s.size(q.get('R',1.6));s.look(*q['cam'][:3],q['cam'][3] if len(q['cam'])>3 else 0.);sub=s.GW/1536
        # what stands in front of the lamp
        tau=np.zeros((GW,GW),np.float32);S=np.zeros((GW,GW,3),np.float32) if q.get('slits') is not None else np.zeros((1,1,3),np.float32);kR=(GW-1)/(2*s.R)
        for fg in q.get('cloth',[]):A,B=s.uv(fg['A']),s.uv(fg['B']);v=fg['v'];v=np.broadcast_to(np.asarray(v,np.float32),(len(A)-1,));w3=np.linalg.norm(np.cross(fg['A'][1:]-fg['A'][:-1],fg['B'][:-1]-fg['A'][:-1]),axis=1);d2=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0];w2=np.abs(d2(A[1:]-A[:-1],B[:-1]-A[:-1]))/kR**2*s.DG**2;C.cloth(P(tau),GW,GW,len(A),P(f32(A)),P(f32(B)),P(f32(v*np.clip(w3/(w2+1e-4),1,7))))
        for a,b,hw,v in q.get('threads',[]):a_,b_=s.uv(a),s.uv(b);n=len(a_);C.lines(P(tau),GW,GW,1,n,P(f32(np.c_[a_,b_,np.full(n,hw*kR),np.broadcast_to(v,(n,))])),F_(.9))
        for p,v in q.get('plates',[]):p=f32(s.uv(p) if p.shape[1]==3 else np.c_[(p[:,0]+s.R)*kR,(s.R-p[:,1])*kR]);C.fillp(P(tau),GW,GW,len(p),P(p),F_(v))
        for fn in q.get('paint',[]):fn(tau,s)
        if q.get('soft',.8)>0:tau=cv2.GaussianBlur(tau,(0,0),q.get('soft',.8))
        ts=np.zeros((GW,GW),np.float32) if q.get('strings') else None
        for a,b,hw,v in q.get('strings',[]):a_,b_=s.uv(a),s.uv(b);n=len(a_);C.lines(P(ts),GW,GW,1,n,P(f32(np.c_[a_,b_,np.full(n,hw*kR),np.broadcast_to(v,(n,))])),F_(.9))
        TF,TS,TA=(np.empty((GW,GW),np.float32) for _ in range(3));C.gates(P(tau),P(ts) if ts is not None else None,GW,F_(s.R),F_(q.get('open',1.2)),q.get('edge',6),P(TF),P(TS),P(TA))
        slit=q.get('slits')
        if slit is not None:a_,b_=s.uv(slit['a']),s.uv(slit['b']);n=len(a_);C.lines(P(S),GW,GW,3,n,P(f32(np.c_[a_,b_,np.full(n,slit['hw']*kR),slit['c']])),F_(1.))
        o=np.zeros((H,W,3),np.float32);bk=np.zeros_like(o);hist=f32(q['hist']);lit=hist.max()>1e-4;sg=q.get('sgain',1.);pr=-1. if q.get('prism') else 1.;amax=math.radians(62);pw=.62;rf=np.zeros((H//2,W//2,3),np.float32);cm=np.array([*s.cam[:3]],float);c2=s.cam.copy();c2[12:]*=.5;hy=int(np.clip(s.cam[14]+s.cam[12]*s.cam[10]/max(math.hypot(s.cam[9],s.cam[11]),.1),0,H));lamps=[]
        for k,(dx,dy,col) in enumerate(q['lamps']):
            L=s.L+[dx,dy,0];sh=f32([dx/s.DG,dy/s.DG]);lamps+=[*L,*col,*sh]
            for mir in(0,1):
                NF,M,A=(s.NF,s.M,s.A) if not mir else (720,320,256);pos=cm*[1,-1,1] if mir else cm;g,D=s.basis(pos,L);K,Kh,K0,be=s.kernel(D,hist,A,M,amax,pw);useS=(k==0 or q.get('prism')) and slit is not None
                if not lit and not useS:continue
                maps=([TA] if lit else [])+([S[...,j]*TF if q.get('hide') else S[...,j] for j in range(3)] if useS else []);maps=[f32(m) for m in maps];Pm=[np.empty((NF,M),np.float32) for _ in maps];C.polar(len(maps),PP(maps),GW,GW,F_(s.R),P(g),NF,M,P(f32(be)),P(sh),F_(0.),PP(Pm));T=np.zeros((NF,A,3),np.float32);i=0
                if lit:l=Pm[0]@Kh;T+=l[...,None]*f32(col);i=1
                if useS:
                    for j in range(3):T[...,j]+=(Pm[i+j]@K)*sg*(col[j] if q.get('prism') else 1.)
                dst,cam,w,h=(o,s.cam,W,H) if not mir else (rf,c2,W//2,H//2)
                C.unpolar(P(dst),w,h,0 if not mir else hy//2,h,P(cam),P(g),NF,A,F_(amax),F_(pw),3,P(f32(T)),mir)
                if not mir and lit:b=K0.sum(0);C.unpolar(P(bk),W,H,0,H,P(s.cam),P(g),1,A,F_(amax),F_(pw),3,P(f32(np.repeat((b[:,None]*f32(col)[None])[None],1,0))),0)
        lamps=f32(lamps);nl=len(q['lamps'])
        # looking straight at the lamp, through whatever is there
        if lit:
            th=np.empty((H,W),np.float32);C.through(P(th),W,H,P(s.cam),P(f32(s.L)),F_(s.DG),P(TS),GW,F_(s.R),F_(0. if q.get('wall') else 1.));bk*=th[...,None];o+=bk
            for k,(dx,dy,col) in enumerate(q['lamps']):
                c,z=s.px(s.L+[dx,dy,0]);x,y=c;r=.075*s.cam[12]/z;i0,i1,j0,j1=[int(np.clip(v_,0,m)) for v_,m in((x-6*r,W),(x+6*r,W),(y-6*r,H),(y+6*r,H))]
                if i1>i0 and j1>j0:yy,xx=np.mgrid[j0:j1,i0:i1];dd=((xx-x)**2+(yy-y)**2)/(r*r);o[j0:j1,i0:i1]+=((14*np.exp(-dd*1.4)+1.1*np.exp(-dd*.16))*hist[0]*th[j0:j1,i0:i1])[...,None]*f32(col)
        # veils: where the shadows land
        gt=[f32(TA)]*nl;TB=f32(TF) if q.get("hide") else s.one;gx=S if slit is not None else np.zeros((1,1,3),np.float32)
        for z_,gain,soft in q.get('veils',[]):
            g_=gt if soft<=0 else [cv2.GaussianBlur(gt[0],(0,0),soft)]*nl;C.veil(P(o),W,H,P(s.cam),nl,P(lamps),PP(g_),GW,F_(s.R),P(hist),len(hist),F_(1/.06),F_(z_),F_(gain),P(gx),P(TB),F_(pr*sg*q.get('vs',.4) if slit is not None else 0.),P(f32([q.get('fold',.12),1.9,q['T']*.35+z_])))
        # threads catch the light as they turn
        for a,b,c,hw in q.get('glint',[]):
            pa,za=s.px(a);pb,zb=s.px(b);n=len(pa);C.lines(P(o),W,H,3,n,P(f32(np.c_[pa,pb,np.maximum(hw*s.cam[12]/za,.35*px),np.broadcast_to(c,(n,3))])),F_(max(.8*px,.55)))
        gt=PP(gt)
        if hy<H:
            fl_=np.array([1.,-1.,1.])
            for a,b,c,hw in q.get('light',[]):
                pa,za=s.px(a*fl_);pb,zb=s.px(b*fl_);n=len(pa);C.lines(P(rf),W//2,H//2,3,n,P(f32(np.c_[pa*.5,pb*.5,np.full(n,.8*px),np.broadcast_to(c,(n,3))*.55])),F_(.8*px))
            if q.get('beams') is not None:bm=s.ray(q['beams'],mir=True);C.beams(P(rf),W//2,H//2,len(bm),P(bm))
            rf=cv2.blur(rf,(max(int(5*px),1)|1,max(int(34*px),1)|1));tx=PP(s.tex);C.floor_(P(o),W,H,max(hy-1,0),P(s.cam),nl,P(lamps),gt,P(S),P(TB),GW,F_(s.R),P(hist),len(hist),F_(1/.06),tx,P(s.TW),len(s.tex),F_(s.TS),P(f32(rf)),W//2,H//2,F_(q.get('crack',0.)),P(f32(q.get('ember',np.zeros(3)))),F_(q.get('fgain',2.6)),F_(pr*q.get('fsgain',2.6)*sg if slit is not None else 0.),None)
        T=q['T'];d=s.dust;w=q.get('jump',0.);X=d[:,:3]+s.dv*T+np.c_[.10*np.sin(T*.31+d[:,4]*40),.08*np.sin(T*.23+d[:,4]*70),.10*np.sin(T*.27+d[:,4]*23)];X[:,1]+=w*s.kick;lo,hi=np.array([-6.5,.05,-13.]),np.array([6.5,6.,-1.]);X=(X-lo)%(hi-lo)+lo;C.motes(P(o),W,H,P(s.cam),len(X),P(f32(np.c_[X,d[:,3],d[:,4]])),nl,P(lamps),gt,P(S),P(TB),GW,F_(s.R),F_(s.DG),P(hist),len(hist),F_(1/.06),F_(q.get('focus',7.)),F_(.012),F_(q.get('dust',16.)),F_(pr*sg if slit is not None else 0.))
        for a,b,c,hw in q.get('light',[]):
            pa,za=s.px(a);pb,zb=s.px(b);n=len(pa);C.lines(P(o),W,H,3,n,P(f32(np.c_[pa,pb,np.maximum(hw*s.cam[12]/za,.45*px),np.broadcast_to(c,(n,3))])),F_(max(.75*px,.55)))
        if q.get('beams') is not None:bm=s.ray(q['beams']);C.beams(P(o),W,H,len(bm),P(bm))
        # the glow round bright things
        q4=cv2.resize(o,(W//4,H//4),interpolation=cv2.INTER_AREA);np.minimum(q4,40,out=q4);g1=cv2.GaussianBlur(q4,(0,0),2.2*px);g2=cv2.resize(q4,(W//16,H//16),interpolation=cv2.INTER_AREA);g3=cv2.GaussianBlur(g2,(0,0),9*px)*.5;g2=cv2.GaussianBlur(g2,(0,0),2.6*px);gl=g1*.16+cv2.resize(g2*.10+g3*.10,(W//4,H//4),interpolation=cv2.INTER_CUBIC);o*=.80;o+=cv2.resize(gl,(W,H),interpolation=cv2.INTER_LINEAR)*q.get('glow',1.)
        s.seed+=1;out=np.empty((H,W,3),np.uint8);C.develop(P(o),P(out),W,H,F_(q.get('ex',1.)*q.get('fade',1.)),P(f32(q.get('tint',(1,1,1)))),F_(.32),F_(.019),F_(q.get('toe',.35)),int(T*1000)*7+11);return out
# ═════ what the song says, moment by moment
class Heard:
    def __init__(s,M):
        E=M['ears'];s.M=M;s.pl=np.array(E['plucks'],float).reshape(-1,3);s.sl=np.array([k for k in E['slams']],float).reshape(-1,3);s.sl=s.sl[s.sl[:,1]>.70];s.v=np.array(E['voice']);s.vn=np.array(E['voice_note']);s.vt=E['voice_step'];s.ld=np.array(E['loud']);s.lt=E['loud_step'];s.sn=np.array([h[:2] for h in M['hits']['snap']],float).reshape(-1,2);s.hi=np.array([h[:2] for h in M['hits']['high']],float).reshape(-1,2);s.bars=np.array(M['bars']);s.beats=np.array(M['beats'])
        n=np.arange(1,int(.5/s.vt));k=np.hanning(2*int(.34/s.vt)+1);k/=k.sum();s.vns=np.convolve(np.pad(s.vn,len(k)//2,mode='edge'),k,'valid');k2=np.hanning(2*int(.5/s.vt)+1);k2/=k2.sum();s.vs=np.convolve(np.pad(s.v,len(k2)//2,mode='edge'),k2,'valid');g=np.hanning(2*int(.62/s.vt)+1);g/=g.sum();s.long=np.convolve(np.pad(s.vn,len(g)//2,mode='edge'),g,'valid');s.mid=float(np.percentile(s.vn[s.v>.5],30)) if (s.v>.5).any() else 68.;s.mid=float(np.clip(s.mid,64,74));s.turn=np.r_[0,np.cumsum(s.vs)*s.vt]
        # E minor or whatever it is: seven strings to the octave, C red and F blue as on a real harp
        s.scale=[0,2,4,5,7,9,11];lo,hi=np.percentile(s.pl[:,2],[2,98]) if len(s.pl) else (50,90);s.base=int(lo)//12*12
        s.si=np.array([s.string(m) for m in s.pl[:,2]]);a,b=(int(np.percentile(s.si,1.5)),int(np.percentile(s.si,98.5))) if len(s.si) else (0,27);s.n=max(b-a+1,18);s.lo=a;s.si=np.clip(s.si-a,0,s.n-1);s.kind=(np.arange(s.n)+a)%7
    def string(s,m):o,c=divmod(int(round(m)),12);return o*7+min(range(7),key=lambda k:(abs(s.scale[k]-c)+(.1 if s.scale[k]>c else 0)))
    def voice(s,T):return float(np.interp(T/s.vt,np.arange(len(s.vs)),s.vs))
    def note(s,T):return np.interp(np.asarray(T)/s.vt,np.arange(len(s.vns)),s.vns)
    def spun(s,T):return float(np.interp(T/s.vt,np.arange(len(s.turn)),s.turn))
    def hits(s,A,T,back):i=np.searchsorted(A[:,0],[T-back,T+1e-4]);return A[i[0]:i[1]]
    def pulse(s,T,k=7.,A=None):
        A=s.sl if A is None else A;h=s.hits(A,T,2.);v=max([min(q[1],1.)*math.exp(-(T-q[0])*k) for q in h] or [0.]);i=int(np.searchsorted(A[:,0],T+1e-4))
        # hits in a quick run hold the light up between them; it must never blink more than three times a second
        if 0<i<len(A) and A[i,0]-A[i-1,0]<.62:v=max(v,.84*min(A[i-1,1],A[i,1],1.))
        return float(v)
    def steps(s,T,A,ease=.075):
        """counts hits, and slides quickly from one count to the next"""
        i=int(np.searchsorted(A[:,0],T+1e-4));return 0. if i==0 else i-1+float(1-(1-min((T-A[i-1,0])/ease,1))**3)
COL=np.array([RED,BONE,BONE,BLUE,BONE,BONE,BONE])
class Harp:
    """strings of light. x left to right is low to high; every note bends its own string and lets its beam out"""
    def __init__(s,h,wide=3.05):
        s.h=h;n=s.n=h.n;q=s.q=np.linspace(0,1,n);x=mix(-wide,wide,q);d_=x[1]-x[0];x=x-x[int(np.argmin(np.abs(x)))]+d_/2;z=-2.2+.30*np.cos(q*math.pi);s.a=np.c_[x,.10+.62*q**1.7,z];s.b=np.c_[x,5.0-2.45*q+.34*np.sin(q*TAU*.92),z];s.col=COL[h.kind];s.K=36;s.fr={}
    def shape(s,i,u,A,f,p=.31):
        """the kink runs up and down the string, then it settles"""
        y=np.linspace(0,1,s.K+1);o=np.zeros_like(y)
        for k in range(1,7):o+=math.sin(k*math.pi*p)/k**1.7*np.sin(k*math.pi*y)*math.cos(TAU*k*f*u)*math.exp(-(1.1+.75*k)*u)
        return A*o
    def now(s,T,whip=0.,tail=1.,sub=3,shut=1/60.,amp=1.):
        h=s.h;P_=h.hits(np.c_[h.pl,h.si],T,2.6*tail);by={}
        for t,g,m,i in P_:by.setdefault(int(i),[]).append((t,g))
        A=[];B=[];CC=[];CL=[];y=np.linspace(0,1,s.K+1)
        for i,L in by.items():
            L=L[-3:];br=0.
            for j,(t,g) in enumerate(L):u=T-t;d=.42*tail*(1.25-.5*s.q[i]);br=max(br,(.45+.75*g)*(math.exp(-u/d)+.35*math.exp(-u/(d*2.6)))*min(1,(u+.034)/.034))
            if br<.012:continue
            t,g=L[-1];f=3.1+2.6*s.q[i];run=np.zeros(s.K)
            u=T-t;ym=(y[1:]+y[:-1])/2
            for sg in(-1,1):run+=2.2*g*np.exp(-((ym-.31-sg*u*2.3)/.07)**2)*math.exp(-u*3.4)
            for k in range(sub):
                w=max(T-t-shut*k/max(sub-1,1),0);dx=s.shape(i,w,.085*amp*(.5+.8*g)*(1.15-.5*s.q[i]),f)
                if whip:dx=dx+whip*np.sin(math.pi*y)*math.cos((T-shut*k/sub)*21+i*.7)*.16
                X=s.a[i]+(s.b[i]-s.a[i])*y[:,None];X=X+np.c_[dx,0*dx,dx*.35];A.append(X[:-1]);B.append(X[1:]);CC.append(s.col[i][None]*((br*(1+run))/sub)[:,None])
        return (np.concatenate(A),np.concatenate(B),np.concatenate(CC)) if A else None
    def place(s,i,y,e,sd,dx):
        """a point on string i of the e-th wall out from the middle (sd -1 left, 1 right). the walls bend round towards us, mirrored, taller and taller"""
        q=s.q[i];q=q if sd>0 else 1-q;th=.455+(e-1+ (q if e%2 else 1-q))*.395;Rr=7.2;x,z=sd*Rr*math.sin(th),-2.2-Rr*(1-math.cos(th));g=(th-.455)/.79;hi=(5.0+3.6*g**1.3) if sd<0 else (2.55+6.0*ss(0,1.05,g));lo=.10+.45*s.q[i]**1.7
        return np.c_[x+dx*math.cos(th),lo+(hi-lo)*y,z-sd*dx*math.sin(th)]
    def walls(s,T,n=1,lag=.085,whip=0.,amp=1.,fade=.80,tail=1.):
        """what the middle plays, the walls play a moment later: the light runs outwards"""
        h=s.h;A=[];B=[];CC=[];y=np.linspace(0,1,17);ym=(y[1:]+y[:-1])/2;K=s.K;s.K=16
        for e in range(1,n+1):
            P_=h.hits(np.c_[h.pl,h.si],T-lag*e,1.9*tail);last={}
            for t,g,m,i in P_:last[int(i)]=(t,g)
            for i,(t,g) in last.items():
                u=T-lag*e-t-lag*.7*(s.q[i] if e%2 else 1-s.q[i])
                if u<0:continue
                d=.40*tail;br=fade**e*(.45+.75*g)*(math.exp(-u/d)+.35*math.exp(-u/(d*2.6)))*min(1,(u+.034)/.034)
                if br<.015:continue
                f=3.1+2.6*s.q[i];run=sum(2.2*g*np.exp(-((ym-.31-sg*u*2.3)/.08)**2) for sg in(-1,1))*math.exp(-u*3.4);dx=s.shape(i,u,.10*amp*(.5+.8*g),f)
                if whip:dx=dx+whip*np.sin(math.pi*y)*math.cos(T*21+i*.7)*.2
                for sd in(-1,1):X=s.place(i,y,e,sd,dx);A.append(X[:-1]);B.append(X[1:]);CC.append(s.col[i][None]*(br*(1+run))[:,None])
        s.K=K;return (np.concatenate(A),np.concatenate(B),np.concatenate(CC)) if A else None
    def frame(s,n=1):
        """the quiet strings of the walls, and the curve they all hang from"""
        if n not in s.fr:
            y=np.array([0.,1.]);A=[];B=[];I=[];tops=[[],[]]
            for e in range(1,n+1):
                for i in (range(s.n) if e%2 else range(s.n)[::-1]):
                    for k,sd in enumerate((-1,1)):j=i if sd>0 else s.n-1-i;X=s.place(j,y,e,sd,0*y);A.append(X[0]);B.append(X[1]);I.append(j);tops[k].append(X[1])
            t=np.array(tops[0][::-1]+[p for p in s.b]+tops[1]);g=np.exp(-.5*(np.arange(-12,13)/4.)**2);g/=g.sum();t=np.stack([np.convolve(np.pad(t[:,j],12,mode='reflect',reflect_type='odd'),g,'valid') for j in range(3)],1);s.fr[n]=(np.array(A),np.array(B),s.col[I],t[:-1],t[1:])
        return s.fr[n]
    def rest(s,T,whip=0.):
        """all the strings, whether they sound or not"""
        if not whip:return s.a,s.b,s.col,np.arange(s.n)
        y=np.linspace(0,1,13);A=[];B=[];I=[]
        for i in range(s.n):dx=whip*np.sin(math.pi*y)*math.cos(T*21+i*.7)*.16;X=s.a[i]+(s.b[i]-s.a[i])*y[:,None]+np.c_[dx,0*dx,dx*.35];A.append(X[:-1]);B.append(X[1:]);I+=[i]*12
        return np.concatenate(A),np.concatenate(B),s.col[I],np.array(I)
# ═════ the film
SPLIT=[np.array([1.25,.24,.07]),np.array([.06,.62,.30]),np.array([.10,.17,1.35])]
class Film:
    def __init__(s,M,title=None,by=None,end=None,elk=None,seed=7,fps=30):
        s.M=M;s.fps=fps;s.h=Heard(M);s.total=round((M['seconds']+.3)*fps)/fps;s.st=None;s.lampF={};s.cuts={};s.harp=Harp(s.h);s.SH=[dict(a=0.,n='S')];s.title,s.by,s.end=title,by,end;s.words={};s.look=None;s.acts=s.plan();s.SH=[dict(a=float(a) if i else 0.,n='S') for i,(a,f) in enumerate(s.acts)]
    def plan(s):
        """reads the shape of the song and gives every stretch its scene. it starts small, gets big at the first storm, and colour waits for the long voice"""
        M,h=s.M,s.h;S=[dict(k) for k in M['sections']];big=[a for a,g,*_ in h.sl if g>.95];E=s.total;hot=[k['level']>=2 for k in S];n=len(S)
        def first(a,b,lo=-.35):c=[t for t in big if a+lo<=t<=b];return c[0] if c else None
        fin=max([i for i in range(n) if hot[i]],default=None);heavy=[i for i in range(n) if hot[i] and i!=fin]
        if fin is not None and not heavy and S[fin]['end']-S[fin]['start']<20:heavy,fin=[fin],None
        # storms begin on their first slam, not on the bar line
        for i in range(n):
            if hot[i] and i:t=first(S[i]['start'],S[i]['start']+2.4);t=t or S[i]['start'];S[i-1]['end']=S[i]['start']=t
        mean=lambda k:float(np.mean(h.vs[int(k['start']/h.vt):max(int(k['end']/h.vt),int(k['start']/h.vt)+1)] if k['start']/h.vt<len(h.vs) else [0]))
        t1=big[0] if big else 1e9;stop=S[fin]['end'] if fin is not None else E;mid=[i for i in range(n) if not hot[i] and S[i]['start']>t1 and S[i]['end']<=stop+.1 and S[i]['end']-S[i]['start']>=8 and any(hot[:i])];sing=max(mid,key=lambda i:mean(S[i]),default=None)
        last=[t for t in big if t>E-10];last=last[0] if last and (fin is None or last[0]>S[fin]['end']+4) else None;A=[];sd=1;nh=0
        def add(a,f,b,**k):A.append((max(a-.004,0),lambda T,f=f,a=a,b=b,k=k:f(T,a,b,**k)))
        for i,k in enumerate(S):
            a,b=k['start'],k['end'];z=first(a+.5,b)
            if last is not None and a>=last-1.:continue
            if i==fin:add(a,s.finale,b)
            elif hot[i]:
                if nh%2==0:
                    c=[t for t in big if a+.38*(b-a)<=t<=b-6];add(a,s.grand,c[0] if c and b-a>18 else b)
                    if c and b-a>18:add(c[0],s.peacock,b)
                else:
                    c=[t for t in M['drops'] if a+.3*(b-a)<=t<=b-4]
                    # the drop after the longest silence
                    c=max(c,key=lambda t:max([y-x for x,y in M['holes'] if abs(y-t)<.4 and x>a+1] or [0]),default=(a+b)/2);add(a,s.press,b,half=c)
                nh+=1
            elif i==sing:
                quiet=i>0 and not hot[i-1];a0=a-1.9 if quiet else a;c=[t for t in big if a+.45*(b-a)<=t<=b-3];c=c[0] if c else None;add(a0,s.prism,b)
                if c:add(c,s.corona,b)
            elif fin is not None and i>fin:
                if i==fin+1:add(a,s.home,last or b)
            elif not any(hot[:i]):
                if z and a>=0:
                    if z-a>5:add(a,s.alone,max(z,a+10)) if i==0 else None
                    if z-a<=5 or i:add(a,s.slam,b)
                else:add(a,s.alone,b)
            else:add(a,s.near,b,side=sd);sd=-sd
        if last is not None:add(last,s.out,E)
        A.sort(key=lambda q:q[0])
        if not A or A[0][0]>0:A.insert(0,(0.,lambda T:s.alone(T,0.,A[1][0])))
        s.cues=A;return A
    def act(s,T):return [f for a,f in s.acts if a<=T+1e-6][-1]
    def picture(s,T):
        if s.st is None:s.st=Stage()
        q=(s.look or s.act(T))(T);q['T']=T;im=s.st.draw(q);t1=s.acts[1][0] if len(s.acts)>1 else 8.
        if s.title:s.say(im,T,[s.title]+([s.by] if s.by else []),1.2,min(t1-.8,7.),.80)
        if s.end:s.say(im,T,[s.end],s.total-3.2,s.total-.5,.80)
        return im
    def say(s,im,T,L,a,b,y):
        """a few quiet words on the dark"""
        k=float(ss(a,a+.9,T)*(1-ss(b-.8,b,T)))
        if k<=.004:return
        key=tuple(L);H,W=im.shape[:2]
        if key not in s.words:
            from PIL import Image,ImageDraw,ImageFont;from paths import DATA;m=Image.new('L',(W,int(H*.16)));d=ImageDraw.Draw(m);yy=int(H*.01)
            for i,t in enumerate(L):f=ImageFont.truetype(DATA+'/fonts/marc.ttf',int(H*(.052 if i==0 else .028)));w=d.textlength(t,font=f);d.text(((W-w)/2,yy),t,font=f,fill=255);yy+=int(H*.075)
            s.words[key]=np.asarray(m,np.float32)[...,None]/255*np.array([255,244,222],np.float32)
        w=s.words[key]*k;j=int(H*y);z=im[j:j+len(w)];z[:]=np.clip(z*(1-w.max(2,keepdims=True)/255)+w,0,255).astype(np.uint8)
    def after(s,T,tau=.5,c=26.,floor=0.,A=None,cap=1.):
        """the lamp's light as it travels: each slam leaves it as a shell"""
        if tau not in s.lampF:
            g=np.arange(0,s.total+2,.004);o=np.zeros_like(g);H=s.h.sl
            for a,q,*_ in H:u=g-a;j=(u>=-.004)&(u<4);o[j]=np.maximum(o[j],min(q,cap)*np.clip((u[j]+.006)/.012,0,1)*(.80*np.exp(-np.maximum(u[j],0)/tau)+.20*np.exp(-np.maximum(u[j],0)/.09)))
            for (a,p,*_),(b,q,*_) in zip(H[:-1],H[1:]):
                if b-a<.62:j=(g>=a+.01)&(g<b);o[j]=np.maximum(o[j],.84*min(p,q,cap))
            s.lampF[tau]=(g,o)
        g,o=s.lampF[tau];return np.maximum(np.interp(T-np.arange(300)*.06/c,g,o,left=0),floor)
    # the harp by itself, in the dark
    def alone(s,T,t0=0.,t1=12.):
        k=ss(t0,t1+2,T);n=s.harp.now(T);cam=((mix(4.3,.3,k),mix(1.7,2.35,k),mix(-9.2,-11.,k)),(mix(.75,0,k),mix(1.55,1.62,k),-1.6),mix(47,51,k));z=np.zeros(300);a,b,c,_=s.harp.rest(T);q=dict(cam=cam,lamps=[(0,0,BONE)],hist=z,light=[(a,b,c*.012,.003)],haze=1.25,ex=.85,dust=26,fsgain=60.,focus=8.8,fade=float(ss(0,.12,T)))
        if n:A,B,C_=n;q['slits']=dict(a=A,b=B,hw=.0042,c=C_*5.);q['light'].append((A,B,C_*2.6,.0034))
        return q

    # a slam: something round drops in front of the lamp, the lamp goes off like a shell, the floor opens
    def slam(s,T,t0=12.,t1=28.):
        h=s.h;H=h.hits(h.sl,T,4.);a=H[-1] if len(H) else None;fl=s.after(T,.42,44.);k=h.pulse(T,3.2);k7=h.pulse(T,8.);nxt=h.sl[np.searchsorted(h.sl[:,0],T+1e-4):][:1];near=float(ss(.55,.02,nxt[0,0]-T)) if len(nxt) else 0.;ang=mix(-.2,-2.2,ss(t0,t1+4,T));w=1.*k
        cam=((ang+.05*k7*math.sin(T*63),2.35+.04*k7*math.cos(T*71),-11.+.65*k7+.35*near),(ang*.05,1.62,-1.6),51-4*near+4*k7);n=s.harp.now(T,whip=w,tail=1-.45*near,amp=1+1.3*k);z=s.harp.rest(T,w);la,lb,lc,_=z
        q=dict(cam=cam,roll=0,lamps=[(0,0,BONE)],hist=fl*2.3,light=[(la,lb,lc*(.012+.10*k),.003)],haze=1.2,ex=mix(.80,.66,min(k*2,1))*(1-.5*near),dust=26,fsgain=60.,focus=8.8,toe=.9,strings=[(la,lb,.0075,2.4)],fgain=6.,veils=[(-5.2,3.6,1.)] if fl.max()>.004 else [],open=1.25)
        if n:A,B,C_=n;q['slits']=dict(a=A,b=B,hw=.0042,c=C_*5.*(1-.6*near));q['light'].append((A,B,C_*2.6*(1-.5*near),.0034))
        if a is not None:
            u=T-a[0];r0=.10+.30*(1-math.exp(-u/.10))-.05*u;y0=.02-.30*u*u*1.6;q['crack']=float((1-math.exp(-u*7) if len(h.hits(h.sl,T,60.))<2 else 1.)*1.25);q['ember']=RED*(1.9*math.exp(-u/.75)+.22*math.exp(-u/3.))*min(a[1],1);q['jump']=.55*(1-math.exp(-u*6))*math.exp(-u*.5)
            w_=np.linspace(0,TAU,181);cir=np.c_[np.cos(w_)*r0*2.2,2+(y0+np.sin(w_)*r0)*2.2,np.full(181,-2.2)];lum=float(fl[30]);q['light'].append((cir[:-1],cir[1:],np.array([1.,.90,.74])*(1.5*lum+.10*math.exp(-u))*(.55+.45*np.sin(w_[1:]*3+T*2))[:,None],.0042))
            if r0>.02:q['paint']=[lambda tau,S:np.add(tau,7*np.clip((r0-np.hypot(S.U,S.V-y0))/.006+.5,0,1),out=tau)]
        return q
    # the long voice: the lamp is pulled apart into three colours
    def split(s,sep,up=0.):
        k=min(sep/.16,1);return [(-sep,-.16*sep+up,mix(BONE*.47,SPLIT[0],k)),(.02*sep,.50*sep+up,mix(BONE*.47,SPLIT[1],k)),(sep,-.16*sep+up,mix(BONE*.47,SPLIT[2],k))]
    def bow(s,T,t0,z=-2.5,half=4.7,n=170,k=1.,swing=1.):
        """the long voice is one more string, stretched right across the others. it bends to the note and trembles while it is sung"""
        h=s.h;m=np.linspace(-1,1,n);v=h.voice(T);nt=float(h.note(T));P_=[]
        for d in(0.,.013,.026):
            t=T-d;y=1.95+.95*swing*np.clip((np.interp(t-np.sqrt((m-.08)**2+.03)*.62,np.arange(len(h.vns))*h.vt,h.long)-s.h.mid)/7.,-1.1,1.6)*(1-m*m)**.8+.10*(1-m*m);y=y+.034*v*np.sin((m+1)*math.pi*2.5)*math.sin(t*TAU*5.6)*(1-m*m)**.6;P_.append(np.c_[m*half,y,np.full(n,z)])
        a=np.concatenate([p[:-1] for p in P_]);b=np.concatenate([p[1:] for p in P_]);w=np.tile(((1-m[1:]**2)**.35),3)/3
        return a,b,w*k*float(ss(t0,t0+2.2,T))*(.25+.95*min(v,1.1))
    # the long voice, first way: every string's beam comes apart into colours
    def prism(s,T,t0=104.4,t1=127.3):
        h=s.h;u=T-t0;v=h.voice(T);k=ss(0,t1-t0,u);sep=.46*float(ss(.4,5.5,u))*(.62+.45*v);ph=h.spun(T)-h.spun(t0)
        g=float(ss(4.5,11.5,u));cam=((mix(-3.4,1.6,k),mix(1.25,2.9,g)+.12*math.sin(ph*.5),mix(-9.4,-13.7,g)),(mix(-.5,0,k),mix(1.95,3.0,g),-1.6),mix(47,62,g));lam=s.split(sep,.10*math.sin(ph*.7));A2,B2,w=s.bow(T,t0,half=mix(5.,10.,g),n=260,swing=1+1.1*g);L,sl,_=s.hall(T,2,tail=1.25)
        L=[(a,b,c*(1. if j_ in(0,3) else g),z) for j_,(a,b,c,z) in enumerate(L)];A=[];B=[];CC=[]
        if sl is not None:m=np.abs(sl['a'][:,0])<3.2;A.append(sl['a']);B.append(sl['b']);CC.append((sl['c']*.55+sl['c'].max(1,keepdims=True)*.45)/5.*np.where(m,1.,g)[:,None])
        A.append(A2);B.append(B2);CC.append(np.ones(3)[None]*w[:,None]*.85);L.append((A2,B2,GOLD[None]*w[:,None]*4.2,.0052+.004*g))
        # more gold strings join it, above and below, like voices coming in
        for j_,(dy,sc,t_) in enumerate(((1.15,.85,7.),(-.95,.66,9.),(2.35,.72,11.),(3.6,.58,13.))):
            e=float(ss(t_,t_+1.6,u))
            if e>0:P2=np.array([0.,dy,-.25*j_]);mid=1.95;f_=lambda X:np.c_[X[:,0],mid+(X[:,1]-mid)*sc,X[:,2]]+P2;L.append((f_(A2),f_(B2),GOLD[None]*w[:,None]*2.6*e,.0070));A.append(f_(A2));B.append(f_(B2));CC.append(np.ones(3)[None]*w[:,None]*.30*e)
        q=dict(cam=cam,lamps=lam,prism=True,hist=np.zeros(300),light=L,haze=1.35+.75*g,ex=.85+.22*g,dust=28,fsgain=52.,focus=8.8,vs=.42,veils=[(-5.4,2.2,1.)],fold=.0,toe=.6,R=1.7)
        q['slits']=dict(a=np.concatenate(A),b=np.concatenate(B),hw=.0042,c=np.concatenate(CC)*5.2)
        if g>0:hue=np.linspace(0,1,h.n)[:,None];pal=np.where(hue<.5,mix(SPLIT[0],SPLIT[1]*1.5,hue*2),mix(SPLIT[1]*1.5,SPLIT[2],hue*2-1))*.75+BONE*.25;q['beams']=s.fan(T,.55+.45*math.sin(ph*.45-.6),base=.12+.55*v,cols=pal,tail=.7);q['beams']['c']=q['beams']['c']*.72*g
        return q
    # then a slam: the eclipse again, but its light has come apart, and the strings cut it into colours
    def corona(s,T,t0=120.29,t1=127.35):
        h=s.h;u=T-t0;v=h.voice(T);k=ss(0,t1-t0,u);ph=h.spun(T)-h.spun(t0);nt=float(np.clip((np.interp(T/h.vt,np.arange(len(h.long)),h.long)-s.h.mid)/7.,-1,1.4));fl=s.after(T,.9,44.);sep=(.16+.30*float(ss(.1,2.6,u)))*(.70+.42*v)*(1-.9*float(ss(t1-1.5,t1-.05,T)));lam=s.split(sep);pu=h.pulse(T,4.)
        R1=.40*(1-math.exp(-u/.13))+.05*v+.02*math.sin(ph*.8);cx,cy=.03*math.sin(ph*.9),.05*nt;R=[(R1,.0045+.012*v+.03*math.exp(-u/.25),1.)]
        for b in h.bars[(h.bars>t0+.4)&(h.bars<=T)]:
            w=T-b;e=min(w/.12,1)*math.exp(-w*.75)
            if e>.03:R.append((R1+.30*w**.85,.0035,e*.8))
        def paint(tau,S):
            g=f32(R).reshape(-1,3);C.wheel(P(tau),S.GW,F_(S.R),F_(cx),F_(cy),0,None,F_(0.),F_(0.),len(g),P(g),F_(3e-4))
        k7=h.pulse(T,8.);cam=((mix(1.7,-.6,k)+.05*k7*math.sin(T*63),1.95+.04*k7*math.cos(T*71),mix(-12.4,-13.6,k)+.7*k7),(0,2.95,-1.6),mix(61,62,k)+3*k7);LL,sl,_=s.hall(T,2,whip=.8*pu);a,b,c,_=s.harp.rest(T,.8*pu);A2,B2,w=s.bow(T,t0-2.2,half=10.,n=260,swing=2.1);L=np.maximum(fl*2.3,.62+.5*v)
        q=dict(cam=cam,lamps=lam,prism=True,hist=L,paint=[paint],wall=True,strings=[(a,b,.0085,3.)],light=LL+[(A2+[0,dy,0],B2+[0,dy,0],GOLD[None]*w[:,None]*gg,.0050) for dy,gg in((0,3.6),(1.15,1.7),(-.95,1.7),(2.35,1.5),(3.6,1.3))],haze=4.6,ex=1.0/(1+.35*float(fl[40])),dust=26,fgain=60.,fsgain=30.,focus=8.8,veils=[(-5.4,6.,.8)],fold=0.,vs=.10,R=1.3,open=1.25,edge=8,soft=.5,toe=1.1,crack=1.25*(1-math.exp(-u*7)),ember=RED*(1.5*math.exp(-u/.8)+.12),jump=.5*(1-math.exp(-u*6))*math.exp(-u*.5))
        if sl is not None:sl['c']=(sl['c']*.55+sl['c'].max(1,keepdims=True)*.45)*.26;q['slits']=sl
        hue=np.linspace(0,1,h.n)[:,None];pal=np.where(hue<.5,mix(SPLIT[0],SPLIT[1]*1.5,hue*2),mix(SPLIT[1]*1.5,SPLIT[2],hue*2-1))*.75+BONE*.25;q['beams']=s.fan(T,mix(.25,1.35,1-math.exp(-u/.3))-.55*float(ss(1.5,6.5,u)),base=2.0*k7+.5*pu+.14+.15*v,cols=pal,tail=.7);q['beams']['c']=q['beams']['c']*.80*(1-.85*float(ss(t1-1.2,t1-.05,T)))
        return q
    # ── everything at full size
    def cut(s,T,A,n):
        """which camera: changes on strong slams, never sooner than 1.6 s"""
        if not len(A):return int(T/7.),T%7.
        k=(round(A[0,0],2),len(A));C_=s.cuts.get(k)
        if C_ is None:
            C_=[A[0,0]]
            for a,g,*_ in A[1:]:
                if g>.95 and a-C_[-1]>1.6:C_.append(a)
            s.cuts[k]=C_
        i=int(np.searchsorted(C_,T+1e-4))-1;return max(i,0),T-C_[max(i,0)]
    def hall(s,T,n=2,amp=1.,whip=0.,tail=1.,white=1.):
        """the big harp: lit strings with their beams, and all the quiet ones"""
        a,b,c,_=s.harp.rest(T,whip);wa,wb,wc,ta,tb=s.harp.frame(n);k=.012+.09*whip;L=[(a,b,c*k,.003),(wa,wb,wc*k*.8,.004),(ta,tb,BONE*(.035+.25*whip),.012)];m=s.harp.now(T,whip=whip,tail=tail,amp=1+1.2*whip);w=s.harp.walls(T,n,whip=whip,tail=tail);A=[];B=[];CC=[]
        for z,g in((m,1.),(w,.9)):
            if z:L.append((z[0],z[1],z[2]*2.8*g,.0040));A.append(z[0]);B.append(z[1]);CC.append(z[2]*g)
        return L,(dict(a=np.concatenate(A),b=np.concatenate(B),hw=.0042,c=np.concatenate(CC)*5.*white) if A else None),[(a,b,.0085,2.6)]
    def fan(s,T,spread,lean=.18,n=None,base=0.,y0=.03,z0=.5,wide=4.6,L=15.,cols=None,tail=.55,w=.022,op=.009):
        """a beam for every string, from the floor to the ceiling and past it"""
        h=s.h;n=h.n;q=np.linspace(-1,1,n);br=np.full(n,base,float)
        for t,g,m,i in h.hits(np.c_[h.pl,h.si],T,2.):u=T-t;br[int(i)]=max(br[int(i)],(.4+.7*g)*min(1,(u+.034)/.034)*(math.exp(-u/tail)))
        a=q*spread;o=np.c_[q*wide,np.full(n,y0),np.full(n,z0)-1.2*(1-q*q)*0];d=np.c_[np.sin(a),np.cos(a),np.full(n,-lean)];c=s.harp.col if cols is None else cols;c=c*br[:,None];return dict(o=np.r_[o,o],d=np.r_[d,d],L=L,w=np.r_[np.full(n,w),np.full(n,w*2.6)],wide=np.r_[np.full(n,op),np.full(n,op*4)],c=np.r_[c,c*.30])
    def rays(s,T,o,rot=0.,hole=0.,ring=None):
        """the lamp behind a turning wheel of uneven slots. o 0 a few needles, 1 wide open"""
        def f(tau,S):
            g=f32([r for r in (ring or [])]).reshape(-1,3);C.wheel(P(tau),S.GW,F_(S.R),F_(0.),F_(0.),1,P(f32([7*rot+T*.31,11*rot-T*.23+1.,17*rot+T*.17+2.,29*rot-T*.4])),F_(.62-.95*o),F_(hole),len(g),P(g),F_(3e-4))
        return f
    # 1. it takes off: the harp turns out to be as big as a hall
    def grand(s,T,t0=28.46,t1=58.4):
        h=s.h;u=T-t0;k=h.pulse(T,3.2);k7=h.pulse(T,8.);fl=s.after(T,.42,44.);e=1-math.exp(-u/1.5);sw=math.sin(u*1.05);A=h.sl[(h.sl[:,0]>=t0-.05)&(h.sl[:,0]<t1)];ci,cu=s.cut(T,A,4)
        far=((2.6*math.sin(u*.16),mix(1.0,3.0,e),mix(-7.6,-13.6,e)),(0,mix(2.0,2.75,e),-2.),mix(66,60,e))
        cam=far if ci%4 in(0,3) else ((mix(-1.7,-.4,min(cu/3,1)),.45,-8.0-.5*min(cu,4)),(.3,3.5,-1.4),71) if ci%4==1 else ((mix(3.2,2.0,min(cu/3,1)),5.6,-11.2),(-.4,1.7,-2.),58)
        cam=((cam[0][0]+.05*k7*math.sin(T*63),cam[0][1]+.05*k7*math.cos(T*71),cam[0][2]+.7*k7),cam[1],cam[2]+4*k7);L,sl,st=s.hall(T,2,whip=.9*k)
        lx=.95*sw;q=dict(cam=cam,lamps=[(lx,.12*abs(math.cos(u*1.05)),BONE)],hist=np.maximum(fl*2.9,.42),light=L,slits=sl,strings=st,paint=[s.rays(T,.17+.30*k7+.14*k,sw*.5+h.steps(T,h.sn)*.10)],haze=1.9,ex=.84/(1+.55*float(fl[40])),dust=30,fgain=8.,fsgain=60.,focus=9.,veils=[(-5.6,3.4,1.)],open=1.45,R=1.75,vs=.35,fold=.05,toe=.8,crack=1.25,ember=RED*(1.5*k+.10),jump=.4*k)
        q['beams']=s.fan(T,.42+.10*math.sin(u*.7),base=1.0*k7+.12,tail=.8);q['beams']['c']=q['beams']['c']*(.22+.45*float(ss(2.5,9,u)));return q
    # 2. the great fan: beams to the ceiling, opening and closing on the bar, the eclipse behind them
    def peacock(s,T,t0=42.0,t1=58.4):
        h=s.h;u=T-t0;k=h.pulse(T,3.2);k7=h.pulse(T,8.);fl=s.after(T,.42,44.);b=h.bars;i=max(int(np.searchsorted(b,T+1e-3))-1,0);w=(T-b[i])/max((b[i+1] if i+1<len(b) else b[i]+1.8)-b[i],.1);S_=(1.05,.12,-.55,.75,1.35,-.20);e=1-(1-min(w*2.2,1))**3;sp=mix(S_[(i-1)%6],S_[i%6],e);H=h.hits(h.sl,T,4.);v=T-H[-1,0] if len(H) else 9.;r0=.10+.26*(1-math.exp(-v/.10))
        A=h.sl[(h.sl[:,0]>=t0-.05)&(h.sl[:,0]<t1)];A=A if len(A) else np.array([[t0,1.,0.]]);ci,cu=s.cut(T,A,3);cam=(((.0+.5*math.sin(u*.3)),1.25,-12.4),(0,3.3,-1.),62) if ci%3!=1 else ((1.5-.35*cu,.40,-8.2-.5*cu),(0,3.9,-1.),72);cam=((cam[0][0]+.05*k7*math.sin(T*63),cam[0][1]+.04*k7*math.cos(T*71),cam[0][2]+.6*k7),cam[1],cam[2]+4*k7)
        L,sl,st=s.hall(T,1,whip=.8*k);w_=np.linspace(0,TAU,181);cir=np.c_[np.cos(w_)*r0*2.2,2+np.sin(w_)*r0*2.2,np.full(181,-2.2)];lum=float(fl[30]);L.append((cir[:-1],cir[1:],np.array([1.,.90,.74])[None]*(1.8*lum+.05),.006))
        q=dict(cam=cam,lamps=[(0,0,BONE)],hist=np.maximum(fl*3.0,.34),light=L,slits=sl,strings=st,haze=1.9,ex=.88/(1+.55*float(fl[40])),dust=30,fgain=7.,fsgain=60.,focus=9.,veils=[(-5.4,2.6,1.)] if fl.max()>.004 else [],open=1.3,vs=.3,fold=.05,toe=.9,crack=1.25,ember=RED*(1.6*k+.12),jump=.4*k,paint=[s.rays(T,.17+.36*k7+.16*k,h.steps(T,h.sn)*.12),lambda tau,S:np.add(tau,7*np.clip((r0-S.rho)/.006+.5,0,1),out=tau)])
        q['beams']=s.fan(T,sp,base=1.2*k7+.35*k+.13,tail=.8);q['beams']['c']=q['beams']['c']*.95;return q
    # 3. very near the strings
    def near(s,T,t0=58.4,t1=70.4,side=1):
        u=T-t0;k=ss(0,t1-t0,u);L,sl,st=s.hall(T,1,amp=1.3,tail=1.3);q=dict(cam=((mix(-4.7,-3.4,k)*side,mix(1.0,1.9,k),mix(-4.6,-5.6,k)),(mix(1.6,.6,k)*side,mix(2.1,1.9,k),-2.3),mix(44,50,k)),lamps=[(.35*math.sin(u*.5),0,BONE)],hist=np.zeros(300),light=[(a,b,c,w*1.5) for a,b,c,w in L],slits=sl,haze=1.35,ex=.85,dust=44,fsgain=60.,focus=4.2,vs=.3);return q
    # 4. everything at once: walls, beams, colours, the eclipse, all of it cut on the bass and black in the gaps
    def finale(s,T,t0=127.35,t1=155.6):
        h=s.h;u=T-t0;k=h.pulse(T,3.2);k7=h.pulse(T,8.);fl=s.after(T,.42,44.);A=h.sl[(h.sl[:,0]>=t0-.05)&(h.sl[:,0]<t1)];ci,cu=s.cut(T,A,4);quiet=float(ss(.10,.30,np.interp(T/h.lt,np.arange(len(h.ld)),h.ld)));st_=h.steps(T,h.sn);v=h.voice(T);H=h.hits(h.sl,T,4.);w=T-H[-1,0] if len(H) else 9.;big=int(np.searchsorted(h.sl[:,0],T+1e-4))
        sep=(.30+.20*math.sin(u*.9)+.25*k7)*(.75+.25*quiet);lam=s.split(sep,.06*math.sin(u*.7));sp=(1.25,-.45,.85,.10,1.5,-.8)[big%6];sp0=(1.25,-.45,.85,.10,1.5,-.8)[(big-1)%6];sp=mix(sp0,sp,1-(1-min(w/.28,1))**3)+.12*math.sin(st_*1.7+T)
        # in a quick run the disc only flinches; if it shrank every time, the light behind it would blink
        gp=H[-1,0]-H[-2,0] if len(H)>1 else 9.;fr=.10+.90*float(ss(.45,.95,gp))
        r0=.06+.27*(1-fr*math.exp(-w/.10))+.02*math.sin(st_*1.3);R=[(r0,.006+.035*fr*math.exp(-w/.22),1.),(r0*1.0+.55*(1-math.exp(-w/.55)),.0045,math.exp(-w*1.3)),(r0+.85*(1-math.exp(-w/.42)),.0035,.8*math.exp(-w*1.8))]
        c4=(((1.0*math.sin(u*.4),1.35,-12.9),(0,3.25,-1.2),63),((-1.3+.35*cu,.38,-8.1-.5*cu),(0,3.8,-1.),73),((1.5-.4*cu,5.4,-12.6),(0,2.3,-2.),60),((.5-.2*cu,1.9,-9.6-.9*cu),(0,2.6,-1.6),66))[ci%4];cam=((c4[0][0]+.06*k7*math.sin(T*63),c4[0][1]+.05*k7*math.cos(T*71),c4[0][2]+.7*k7),c4[1],c4[2]+4*k7,.02*k7*math.sin(T*50))
        L,sl,st=s.hall(T,2,whip=.9*k,white=.50);A2,B2,wv=s.bow(T,t0-1,half=9.5,n=240);L.append((A2,B2,GOLD[None]*wv[:,None]*(2.6*quiet),.0055))
        q=dict(cam=cam,lamps=lam,prism=True,hist=np.maximum(fl*2.8,.95*quiet),paint=[s.rays(T,.17+.50*k7+.20*k,st_*.14+u*.05,r0,R)],wall=True,light=[(a,b,c*(.15+.85*quiet),z) for a,b,c,z in L],slits=sl,strings=st,haze=2.3,ex=.74/(1+1.15*float(fl[40])),dust=30,fgain=34.,fsgain=40.,focus=9.,veils=[(-5.4,4.6,.8)],fold=0.,vs=.16,R=1.5,open=1.4,edge=8,soft=.6,toe=1.0,crack=1.25,ember=RED*(1.6*k+.12*quiet),jump=.45*k)
        hue=np.linspace(0,1,h.n)[:,None];pal=np.where(hue<.5,mix(SPLIT[0],SPLIT[1]*1.5,hue*2),mix(SPLIT[1]*1.5,SPLIT[2],hue*2-1))*.75+BONE*.25;b1=s.fan(T,sp,base=1.25*k7+.40*k+.26*quiet,cols=pal,tail=.6);b2=s.fan(T,-.55*sp+.25,base=.9*k7+.30*k+.16*quiet,cols=pal[::-1],tail=.45,z0=1.6,wide=6.2);g_=1.15*(.12+.88*quiet);q['beams']=dict(o=np.r_[b1['o'],b2['o']],d=np.r_[b1['d'],b2['d']],L=15.,w=np.r_[b1['w'],b2['w']],wide=np.r_[b1['wide'],b2['wide']],c=np.r_[b1['c'],b2['c']*.7]*g_);return q
    # 5. the storm is over: colours run back into white, the walls go dark, the camera comes home to one harp
    def home(s,T,t0=155.55,t1=180.95):
        h=s.h;u=T-t0;k=ss(0,t1-t0-3,u);p=h.pulse(T,2.2);sep=.42*(1-float(ss(0,9,u)));L,sl,st=s.hall(T,2,tail=1.2);w=1-float(ss(1,13,u));L=[(a,b,c*(1. if j in(0,3) else w),z) for j,(a,b,c,z) in enumerate(L)]
        if sl is not None and w<1:m=np.abs((sl['a'][:,0]))<3.2;sl['c']=sl['c']*np.where(m,1.,w)[:,None]
        fl=s.after(T,1.1,30.,cap=.8);q=dict(cam=((mix(1.4,-.5,k)+.2*math.sin(u*.2),mix(3.3,1.9,k),mix(-13.8,-8.6,k)),(0,mix(2.8,1.75,k),-1.7),mix(60,48,k)),lamps=s.split(sep),prism=True,hist=fl*1.5,light=L,slits=sl,strings=st,haze=1.35,ex=.85,dust=28,fgain=6.,fsgain=55.,focus=8.5,vs=.35,fold=0.,veils=[(-5.4,2.4,1.)],open=1.3,toe=.6,crack=1.25,ember=RED*(1.2*p*(u>6)+.10*(1-float(ss(0,6,u)))),jump=.3*p)
        if u<=6:q['paint']=[s.rays(T,.16+.34*p,u*.06,.11,[(.11,.0045,1.)])];q['haze']=2.1
        if u>6 and p>.004:
            v=T-h.hits(h.sl,T,4.)[-1,0];r0=.10+.20*(1-math.exp(-v/.12));q['paint']=[s.rays(T,.15+.5*p,0.,r0,[(r0,.006,1.)])]
        return q
    # 6. the last slam: all of it at once, and then the light closes to a ring, to a point, to nothing
    def out(s,T,t0=180.95,t1=None):
        h=s.h;u=T-t0;end=s.total-t0;x=h.pulse(T,1.5);k7=h.pulse(T,8.);g=math.exp(-u/1.25);f=1-float(ss(1.2,3.4,u));r0=(.08+.34*(1-math.exp(-u/.16)))*(1-float(ss(1.6,end-.55,u)))+.0015;L,sl,st=s.hall(T,2,whip=1.1*x*f,tail=1.4,white=.8);n=h.n;hue=np.linspace(0,1,n)[:,None];pal=np.where(hue<.5,mix(SPLIT[0],SPLIT[1]*1.5,hue*2),mix(SPLIT[1]*1.5,SPLIT[2],hue*2-1))*.75+BONE*.25
        ho=np.maximum(np.interp(T-np.arange(300)*.06/44.,[t0-1,t0-.002,t0+.012,t0+.3,t0+1.2,t0+3.,t0+9],[0,0,1.,.80,.34,.12,.10]),0)*(1-.0*u);e=1-float(ss(end-.75,end-.35,u))
        q=dict(cam=((.05*k7*math.sin(T*63),1.7+.05*k7*math.cos(T*71),-13.2+.9*k7+.45*u),(0,mix(3.2,2.0,float(ss(.8,4.,u))),-1.4),63+4*k7-7*float(ss(.8,4.5,u))),lamps=s.split(.34*math.exp(-u/1.1)),prism=True,hist=ho*3.2*e,light=[(a,b,c*f,z) for a,b,c,z in L],slits=sl,sgain=max(f,1e-4),strings=[(a,b,w,v*f) for a,b,w,v in st],haze=2.2,ex=.80/(1+.7*float(ho[40])),dust=30,fgain=30.,fsgain=40.,focus=9.,veils=[(-5.4,3.6,.8)],fold=0.,vs=.16,R=1.5,open=1.4,edge=8,soft=.5,toe=.9,crack=1.3,ember=RED*(1.8*g)*f,jump=.6*(1-math.exp(-u*6))*math.exp(-u*.4),wall=True,paint=[s.rays(T,mix(-.6,.85,g**.8)-.5*float(ss(.9,2.2,u)),u*.12,r0,[(r0,.0045+.04*math.exp(-u/.2),1.),(r0+.75*(1-math.exp(-u/.5)),.004,math.exp(-u*1.5)),(r0+1.1*(1-math.exp(-u/.4)),.003,.8*math.exp(-u*2.))])])
        b1=s.fan(T,mix(.2,1.45,1-math.exp(-u/.25)),base=1.4*g,cols=pal,tail=1.);b2=s.fan(T,mix(1.2,-.7,1-math.exp(-u/.35)),base=1.0*g,cols=pal[::-1],tail=1.,z0=1.6,wide=6.2);q['beams']=dict(o=np.r_[b1['o'],b2['o']],d=np.r_[b1['d'],b2['d']],L=15.,w=np.r_[b1['w'],b2['w']],wide=np.r_[b1['wide'],b2['wide']],c=np.r_[b1['c'],b2['c']*.7]*1.15*f);return q
    # the heavy part: rings of blades turning against each other like a stack of records, and the bass blows them open
    def press(s,T,t0=70.6,t1=98.4,half=84.9):
        h=s.h;fl=s.after(T,.34,30.,0.);H=h.hits(h.sl,T,3.);u=T-H[-1,0] if len(H) else 9.;g=min(H[-1,1],1.) if len(H) else 0.;k=h.pulse(T,7.);bar=max(int(np.searchsorted(h.bars,T+1e-3))-1,0);st=h.steps(T,h.sn);big=int(np.searchsorted(h.sl[:,0],T+1e-4));r=np.random.default_rng(big*7+3);quiet=float(ss(.10,.28,np.interp(T/h.lt,np.arange(len(h.ld)),h.ld)))
        N=[(3,5,8,12),(4,7,9,16),(3,6,11,14),(5,8,12,18)][big%4];ed=[.0,.085,.20,.40,.74];hole=.020+.12*g*math.exp(-u/.16)+.04*g*math.exp(-u/.7)
        def paint(tau,S):
            B=[(ed[j]+hole*(1+.25*j),ed[j+1]+hole*(1+.25*(j+1)),N[j],((-1)**j*(st*(.36,.22,.15,.10)[j]+T*(.5,.3,.2,.12)[j]))*N[j]*1.5,(6,4,3,2)[j]*(1.6+math.sin(T*.7+j)),(.30,.26,.22,.20)[j]+.26*g*math.exp(-u/.22)) for j in range(4)];C.blades(P(tau),S.GW,F_(S.R),4,P(f32(B)),F_(ed[4]+hole*2))
        cx=((.25,1.35,-8.3),(-1.9,.75,-6.6),(1.5,2.5,-7.4),(-.5,.55,-9.2))[(bar//2)%4];cam=((cx[0]+.05*k*math.sin(T*67),cx[1]+.05*k*math.cos(T*73),cx[2]+.5*k),(0,1.98,0),(50,56,54,48)[(bar//2)%4]+3*k,(.0,.06,-.10,.03)[(bar//2)%4]+.02*k*math.sin(T*50))
        q=dict(cam=cam,lamps=[(0,0,BONE),(.12+.10*k,.06,np.array([1.5,.05,.02]))],hist=np.maximum(fl*1.15,.34*quiet),paint=[paint],wall=True,soft=1.1,haze=1.15,ex=.34,veils=[(-4.8,5.,1.2)],R=1.1,open=1.0,dust=30,fgain=9.,crack=1.25,ember=RED*(1.4*k+.12),jump=.35*(1-math.exp(-u*7))*math.exp(-u*.8),toe=1.1)
        if T>=half-.01:sp=(1.2,.15,-.6,.8,1.45)[big%5];cw=np.where((np.arange(h.n)%3==0)[:,None],RED*1.2,BONE*.8);q['beams']=s.fan(T,sp,base=1.1*k+.05*quiet,cols=cw,tail=.35);q['beams']['c']=q['beams']['c']*.55
        P_=h.hits(np.c_[h.pl,h.si],T,.9);A=[];B=[];CC=[]
        for t,g_,m,i in P_:
            w=T-t;b=(.4+.7*g_)*math.exp(-w/.16)*min(1,(w+.034)/.034)
            if b<.02:continue
            an=TAU*(i/h.n)*1.0+math.pi*.5+T*.25;d=np.array([math.cos(an),math.sin(an)]);f_=np.linspace(0,1,25);r_=(.05+hole+f_*(.55+w*1.2))*2.2;X=np.c_[d[0]*r_,2+d[1]*r_,np.full(25,-2.2)];A.append(X[:-1]);B.append(X[1:]);CC.append(COL[int(h.kind[int(i)])][None]*b*(np.sin(math.pi*(f_[1:]+f_[:-1])/2)**.8)[:,None])
        if A:A,B,CC=np.concatenate(A),np.concatenate(B),np.concatenate(CC);q['slits']=dict(a=A,b=B,hw=.0026,c=CC*11.);q['light']=[(A,B,CC*2.4,.0030)];q['fsgain']=60.
        return q
