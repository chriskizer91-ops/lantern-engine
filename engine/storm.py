"""the heavy style: the night something bigger comes over the mountains.
   holes in the song freeze the world; every drop breaks it open again.
   low drums chew: jaws of ice, the giant's head, the camera.   sharp drums strike lightning.   fast hits run along the ice.   chimes grow snowflakes of light"""
from stagehand import *
import ctypes as ct
S_=ct.CDLL(BUILD+'/storm.so');ICE=np.array([.30,.58,1.]);RED=np.array([1.,.085,.030]);HOT=np.array([1.,.33,.07])
lerp=lambda a,b,k:np.asarray(a)*(1-k)+np.asarray(b)*k
def norm3(v):return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
# ═════ the story, read from the song
class Story:
    def __init__(s,M):
        s.M=M;s.end=M['music_ends'];H=[];
        for a,b in sorted(M.get('holes',[])):
            if H and a-H[-1][1]<.24 and H[-1][1] not in M.get('drops',[]):H[-1][1]=b
            else:H.append([a,b])
        s.holes=[(a,b) for a,b in H if b-a>=.85];s.cuts=[(a,b) for a,b in H if b-a<.40 and a>.5]
        # where it is loud
        s.loud=[];t=0.
        for a,b in s.holes+[(s.end,s.end)]:
            if a-t>.3:s.loud.append((t,a))
            t=b
        fin=[p for p in M['sections'] if p.get('finale')][0];s.big=max(s.loud,key=lambda q:max(0,min(q[1],fin['end'])-max(q[0],fin['start'])));past=0.;s.acc=[];tot=sum(b-a for a,b in s.loud if a<=s.big[0]) or 1.
        for a,b in s.loud:s.acc.append((a,b,past/tot,min((past+b-a)/tot,1.)));past+=b-a
        low=[h for h in M['hits']['low'] if s.heat(h[0]+.02)>.4];top=np.percentile([h[1] for h in low],90) if low else 1.
        s.kicks=[];near=lambda t:min(abs(t-np.array(M['beats'])))
        for t,q in low:
            q=min(q/top,1.2)
            if s.kicks and t-s.kicks[-1][0]<.20:
                if q>s.kicks[-1][1]*1.3:s.kicks[-1]=(t,q)
            elif q>.35:s.kicks.append((t,q))
        for a,b in s.loud:
            if a>0 and not any(abs(k[0]-a)<.12 for k in s.kicks):s.kicks.append((a,1.2))
        s.kicks.sort();s.kt=np.array([k[0] for k in s.kicks] or [-9.]);s.kq=np.array([k[1] for k in s.kicks] or [0.])
        # the heavy ones, far enough apart to be blows: these move everything
        s.blows=[]
        for t,q in sorted(s.kicks,key=lambda k:-(k[1]+(.6 if any(abs(k[0]-a)<.12 for a,_ in s.loud) else 0)+(.25 if len(M['bars']) and min(abs(k[0]-np.array(M['bars'])))<.06 else 0)+(.15 if near(k[0])<.05 else 0))):
            if all(abs(t-u)>.40 for u in s.blows):s.blows.append(t)
        s.blows=np.array(sorted(s.blows) or [-9.]);s.bolts=[]
        for t in s.blows:
            if any(abs(t-a)<.12 for a,_ in s.loud) or (not s.bolts or t-s.bolts[-1]>1.75):
                if s.bolts and t-s.bolts[-1]<.5:continue
                s.bolts.append(float(t))
        # the snow's own clock: it runs in the storm and all but stops in the holes
        g=np.arange(0,s.end+12,.02);sp=np.array([.045+1.55*max(s.heat(u),0)**1.5 for u in g]);s.ck=np.r_[0,np.cumsum(sp)*.02];s.cg=np.r_[g,g[-1]+.02]
    def heat(s,T):
        """1 in the storm, 0 in the holes"""
        for a,b in s.loud:
            if a-.02<=T<b:return min(1.,(T-a+.02)/.05)
            if b<=T<b+1.1:
                if any(c-.02<=T for c,_ in s.loud if c>a):continue
                return (1-(T-b)/1.1)**2*.55 if b<s.end else (1-(T-b)/1.1)**2
        return 0.
    def snow(s,T):return float(np.interp(T,s.cg,s.ck))
    def punch(s,T,arr=None,k=7.):
        i=int(np.searchsorted(s.blows if arr is None else arr,T+1e-4))-1;return 0. if i<0 else math.exp(-(T-(s.blows if arr is None else arr)[i])*k)
    def kick(s,T,k=9.):
        i=int(np.searchsorted(s.kt,T+1e-4))-1;return 0. if i<0 else float(s.kq[i])*math.exp(-(T-s.kt[i])*k)
    def grow(s,T):
        """how far the story has come, 0..1, moving only on blows"""
        def raw(t):
            for a,b,p,q in s.acc:
                if t<a:return p
                if t<=b:return p+(q-p)*(t-a)/(b-a)
            return 1.
        i=int(np.searchsorted(s.blows,T+1e-4))-1
        if i<0:return 0.
        a=raw(s.blows[i]);b=raw(s.blows[i-1]) if i else 0.;return b+(a-b)*(1-math.exp(-(T-s.blows[i])*9.))
    def dim(s,T):
        """the last fade; only his eyes are left in it"""
        return ss(.0,.9,T)*(1-ss(s.end-1.5,s.end-.05,T))
    def finale(s,T):return ss(s.big[0]-.02,s.big[0]+.10,T)
# ═════ cracks in the ice
MAW=np.array([0.,41.]);MR=np.array([15.5,8.2])
def cracks(seed=4):
    r=np.random.default_rng(seed);S=[]
    def walk(p,a,L,b0,w,dep):
        n=int(L/1.7);q=p.copy()
        for i in range(n):
            a+=r.normal()*.42;st=1.7*r.uniform(.4,1.7);z=q+np.array([math.cos(a)*1.45,math.sin(a)*.70])*st
            if not(17.5<z[1]<82 and abs(z[0])<80):return
            d=np.linalg.norm((z-MAW)/np.array([1.45,.70]));e=np.linalg.norm((q-MAW)/np.array([1.45,.70]));f=1-i/n;S.append([*q,*z,b0+e*.020,b0+d*.020,w*(.25+.75*f),dep]);q=z
            if dep<2 and r.random()<.17:walk(q,a+r.choice([-1,1])*r.uniform(.5,1.1),L*f*r.uniform(.25,.55),b0+.02,w*.55,dep+1)
    for k in range(15):walk(MAW.copy(),k/15*TAU+r.normal()*.12,r.uniform(24,44),0,1.,0)
    # rings that join them
    for rad in(13.,24.):
        for k in range(22):
            if r.random()<.42:a=k/22*TAU+r.normal()*.06;q=MAW+np.array([math.cos(a)*1.45,math.sin(a)*.70])*rad*r.uniform(.85,1.15);walk(q,a+math.pi/2+r.normal()*.2,rad*TAU/22*1.15,.0,.45,2)
    return np.array(S)
CR=None
def crack_layer(st,T):
    global CR
    if CR is None:CR=cracks()
    g=st.grow(T);reach=ss(0,.55,g)*1.05+.02;h=st.heat(T);k=st.punch(T,k=3.2);fin=st.finale(T);c=CR;m=c[:,4]<reach
    if g<=0 or not m.any():return None
    q=c[m];end=np.clip((reach-q[:,4])/np.maximum(q[:,5]-q[:,4],1e-3),0,1);x1=q[:,:2]+(q[:,2:4]-q[:,:2])*end[:,None];tip=np.exp(-(reach-q[:,4])/.05)*k;hot=np.clip(1.15-q[:,4]*1.1,.15,1)
    cold=ICE*.045;warm=RED*.42+HOT*.10;col=(cold*(1-h)+warm*h)*(1+1.8*k*h)*(.40+.9*fin+.5*g);col=col[None]*hot[:,None]**1.4+tip[:,None]*np.array([.75,.42,.24]);w=(.022+.085*q[:,6]*(.35+1.1*g)*(1-.6*(q[:,7]>0)))
    S=np.zeros((len(q),12));S[:,0:2]=q[:,:2];S[:,3:5]=x1;S[:,2]=S[:,5]=.05;S[:,6:9]=col;S[:,9]=w;S[:,10]=w*.92;S[:,11]=1.2
    # light standing up out of the widest ones
    R=[]
    if h>.05 and g>.10:
        i=np.where((q[:,7]==0)&(q[:,4]<reach*.9))[0]
        for j in i[::1]:
            a=q[j];n=.55+.45*math.sin(j*2.1+T*2.3);z=(2.0+5.*g+6*fin)*hot[j]*n*(1+.6*k);b=.0042*h*(.6+1.2*g+1.4*fin)*hot[j]*(.5+k)
            for f in(.25,.75):p=a[:2]+(a[2:4]-a[:2])*f;R.append([*p,.05,z,*(HOT*b*2.2),*(RED*b*2.)])
    return f32(S),f32(R) if R else None
# ═════ the jaws
def shard(r,ht,n=6):
    """one tooth of ice, standing at 0,0, pointing up"""
    a=np.sort(r.random(n))*TAU/1.;a=np.linspace(0,TAU,n,endpoint=False)+r.normal(size=n)*.22;w=ht*r.uniform(.15,.21);V=[];lv=[(0-.35,1.),(.33,.86),(.70,.47)];tw=r.normal()*.5;bend=r.normal(size=2)*.06*ht
    for z,k in lv:
        for i in range(n):q=a[i]+tw*z*.5;rr=w*k*(1+.22*math.sin(i*2.4+tw*9));V.append([math.cos(q)*rr+bend[0]*z*z,math.sin(q)*rr*.8+bend[1]*z*z,z*ht])
    V.append([bend[0]*1.1,bend[1]*1.1,ht]);F=[]
    for l in range(2):
        for i in range(n):j=(i+1)%n;p,q=l*n,(l+1)*n;F+=[(p+i,p+j,q+j),(p+i,q+j,q+i)] if (i+l)%2 else [(p+i,p+j,q+i),(p+j,q+j,q+i)]
    for i in range(n):F.append((2*n+i,2*n+(i+1)%n,3*n))
    return np.array(V),np.array(F)
class Jaws:
    def __init__(s,seed=11,n=30):
        r=np.random.default_rng(seed);s.T=[]
        for k in range(n):
            a=k/n*TAU+r.normal()*.05;side=abs(math.cos(a));ht=r.uniform(4.2,6.0)*(1.+.42*(abs(side-.62)<.16))*(1. if math.sin(a)>0 else .74);V,F=shard(r,ht);p=MAW+np.array([math.cos(a),math.sin(a)])*MR*r.uniform(.97,1.12);s.T.append((a,p,V,F,r.uniform(0,1),ht))
            if r.random()<.6:V,F=shard(r,ht*r.uniform(.32,.5));a2=a+r.normal()*.08;s.T.append((a2,MAW+np.array([math.cos(a2),math.sin(a2)])*MR*r.uniform(1.12,1.32),V,F,r.uniform(0,1),ht*.4))
    def mesh(s,st,T,flash):
        g=st.grow(T);fin=st.finale(T);h=st.heat(T);up=ss(.42,.86,g);
        if up<=0:return None
        chew=st.punch(T,k=5.);th=mix(.10,.34,ss(.5,1,g))+(.62*chew*(1-math.exp(-0)))*(.35+.65*fin)*h;VV=[];CC=[];II=[];o=0;L=norm3(np.array([-.45,-.55,.70]));kb=st.punch(T,k=3.)
        for a,p,V,F,q,ht in s.T:
            e=np.clip(up*1.5-q*.5,0,1);e=e*e*(3-2*e)
            if e<=.01:continue
            z=V[:,2]-(1-e)*ht*1.15;d=-np.array([math.cos(a)*1.,math.sin(a)*.75]);d/=np.linalg.norm(d);c,s_=math.cos(th),math.sin(th);t=np.array([-d[1],d[0]]);u=V[:,0]*t[0]*0+V[:,0];w=V[:,1];X=p[0]+u*t[0]+(w*c+z*s_)*d[0];Y=p[1]+u*t[1]+(w*c+z*s_)*d[1];Z=z*c-w*s_;P_=np.stack([X,Y,Z],1);A,B,D=(P_[F[:,i]] for i in range(3));n=norm3(np.cross(B-A,D-A));cen=(A+B+D)/3;flip=((cen-np.array([p[0],p[1],ht*.3]))*n).sum(1)<0;n[flip]*=-1
            tm=np.array([MAW[0],MAW[1],-2.]);v=norm3(tm-cen);face=np.clip((n*v).sum(1),0,1);cam=norm3(np.array([0,0,8.5])-cen);rim=(1-np.abs((n*cam).sum(1)))**2.;spec=np.clip((n*norm3(L+cam)).sum(1),0,1)**22
            for i in range(3):
                zz=np.clip([A,B,D][i][:,2],0,None);fall=np.exp(-zz/3.2)
                c_=np.array([.010,.020,.036])*(.10+.35*np.clip(n[:,2:3],0,1))+ICE*(.005+.045*rim[:,None])*(1-.55*h)+np.clip((n*L).sum(1),0,1)[:,None]*ICE*.020*(1-.6*h)+(np.clip((n*L).sum(1),0,1)[:,None]*np.array([.62,.80,1.])*.085+spec[:,None]*.45)*flash+spec[:,None]*ICE*.22
                c_+=(RED*.15+HOT*.05)*((.10+1.7*face)*fall+.06*np.exp(-zz/7.)*(1-face))[:,None]*h*(.45+1.1*fin+1.1*kb)*(.4+.6*g)
                VV.append([A,B,D][i]);CC.append(c_)
            m=len(F);II.append(np.stack([o+np.arange(m),o+m+np.arange(m),o+2*m+np.arange(m)],1));o+=3*m
        if not VV:return None
        return f32(np.c_[np.concatenate(VV),np.concatenate(CC)]),np.ascontiguousarray(np.concatenate(II).astype(np.uint32))
JAWS=None
def pit(sc,v,st,T,out,zo,ice):
    """the hole itself"""
    g=st.grow(T);k=ss(.50,.80,g);h=st.heat(T)
    if k<=0 or ice is None:return
    r=np.random.default_rng(5);n=54;a=np.arange(n)/n*TAU;rr=(1+r.normal(size=n)*.075)*k*(.93+.10*st.finale(T));P3=f32(np.c_[MAW[0]+np.cos(a)*MR[0]*rr,MAW[1]+np.sin(a)*MR[1]*rr,np.full(n,.02)]);u=np.zeros((n,4),np.float32);C.project(sc.h,P(v),OW,OH,n,P(P3),P(u));q=u[:,:2]
    x0,x1=int(max(q[:,0].min()-2,0)),int(min(q[:,0].max()+3,OW));y0,y1=int(max(q[:,1].min()-2,0)),int(min(q[:,1].max()+3,OH))
    if x1-x0<4 or y1-y0<3:return
    m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(m,[np.round((q-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4);m=m.astype(np.float32)/255;top=np.argmax(m>.5,0).astype(np.float32);hh=np.maximum((m>.5).sum(0),1).astype(np.float32);yy=np.arange(y1-y0,dtype=np.float32)[:,None];d=np.clip((yy-top)/np.maximum(hh.max()*.95,1),0,1);X=np.linspace(0,1,x1-x0,dtype=np.float32)[None]
    if not hasattr(st,'noise'):z=np.random.default_rng(3).random((24,150)).astype(np.float32);st.noise=cv2.GaussianBlur(cv2.resize(z,(1024,512),interpolation=cv2.INTER_CUBIC),(0,0),1.2)
    nz=cv2.resize(st.noise,(x1-x0,y1-y0));fire=(.62+.55*nz)*(d**1.5)*(1+.9*st.punch(T,k=3.));c0=np.array([.004,.008,.015]);wall=(1-d)**2;kz=h*(.55+.9*st.finale(T))+.02
    col=wall[...,None]*c0*(1+nz[...,None])+fire[...,None]*(RED*.75+HOT*.42*(d**2.5)[...,None])*kz+(1-h)*ICE*.012*(d[...,None])
    dz=zo[y0:y1,x0:x1];M_=(m*((dz>u[:,2].min()-1.5)&(dz<u[:,2].max()+2.5)))[...,None];z_=out[y0:y1,x0:x1];z_[...,:3]=z_[...,:3]*(1-M_)+col*M_;ice[y0:y1,x0:x1]*=1-m
# ═════ lightning
def bolt(seed,A,B_,rough=.16,depth=7,branch=3):
    r=np.random.default_rng(seed);S=[]
    def go(a,b,w,dep,br):
        P_=[a,b]
        for _ in range(dep):
            Q_=[P_[0]]
            for p,q in zip(P_[:-1],P_[1:]):L=np.linalg.norm(q-p);Q_+=[(p+q)/2+r.normal(size=3)*L*rough*np.array([1,.3,.8]),q]
            P_=Q_
        P_=np.array(P_);n=len(P_)-1;f=np.linspace(1,.45,n+1)
        for i in range(n):S.append([*P_[i],*P_[i+1],w*f[i],i/n,br])
        if br:
            for _ in range(br):i=int(r.integers(n//6,n*3//4));d=b-a;L=np.linalg.norm(d)*r.uniform(.22,.48);u=norm3(d+r.normal(size=3)*np.linalg.norm(d)*.42*np.array([1,.3,.5]));go(P_[i].copy(),P_[i]+u*L,w*.45,max(dep-2,3),br//2)
    go(np.array(A,float),np.array(B_,float),1.,depth,branch);return np.array(S)
_B={}
def sky_at(sc,n,u,v_,d):
    A=Show.AIM[n];f=-np.asarray(sc.R)[2];h=math.atan2(f[0],f[1])+math.radians(A['az'][0]+u*A['az'][1]);e=math.radians(A['el'][0]+v_*A['el'][1]);return np.array(sc.cam,float)+d*np.array([math.sin(h)*math.cos(e),math.cos(h)*math.cos(e),math.sin(e)])
def strike(sc,st,T,n):
    """what the lightning looks like now, and the light it throws: (lines, 3x3 flash)"""
    i=int(np.searchsorted(st.bolts,T+1e-4))-1;fl=np.zeros((3,3))
    if i<0 or T-st.bolts[i]>.75:return None,fl,0.
    u=T-st.bolts[i];b=math.exp(-u/.055)+.42*math.exp(-max(u-.10,0)/.10)*(u>.10);amp=math.exp(-u/.16)
    if (n,i) not in _B:
        r=np.random.default_rng(i*31+7);d=dict(K=290.,H=330.,E=520.)[n];x=r.uniform(-.95,.95);L=[]
        for k in range(1+(any(abs(st.bolts[i]-a)<.12 for a,_ in st.loud))):
            x=x if k==0 else -x+r.normal()*.2;L.append(bolt(i*7+k,sky_at(sc,n,x+r.normal()*.12,1.35,d),sky_at(sc,n,x+r.normal()*.22,-.28,d)))
        _B[(n,i)]=(np.concatenate(L),x)
    q,x=_B[(n,i)];S=None
    if b>.02:S=np.zeros((len(q),12));S[:,:6]=q[:,:6];S[:,6:9]=np.array([.74,.86,1.])*(7.5*b*q[:,6:7]);S[:,9]=S[:,10]=.55*q[:,6]*(1.6 if n=='E' else 1.);S[:,11]=0;S=f32(S)
    c=np.array([.72,.86,1.08])*amp*.80;r=min(max(x/.65,0),1);l=min(max(-x/.65,0),1);fl=np.stack([c*(l+.25),c*(1-r-l+.35),c*(r+.25)]);return S,fl,amp
# ═════ the giant
class Giant:
    def __init__(s,S=48.,pos=(9.,262.),head=168.):
        b=s.b=Body('bull');s.S=S;s.pos=pos;s.h=math.radians(head);r=b.rest if hasattr(b,'rest') else b.P;k=np.where(b.rack>.5)[0];c=r[k];pick=[];d=np.linalg.norm(c-c[np.argmin(c[:,1])],axis=1)
        for _ in range(17):i=int(np.argmax(d));pick.append(int(k[i]));d=np.minimum(d,np.linalg.norm(c-c[i],axis=1))
        s.tips=pick;hd=np.where((b.J[:,0]==29)&(b.W[:,0]>.99)&(b.rack<.5))[0];s.eyes=[int(hd[np.argmin(np.linalg.norm(b.P[hd]-np.array([sg*.19,-.138,.306]),axis=1))]) for sg in(-1,1)];s.muz=int(hd[np.argmax(b.P[hd][:,2])]);g=np.random.default_rng(2);s.rn=g.random((400,4));y=b.P;s.fur=.5*g.random(len(b.P))+.5*(.5+.5*np.sin(y[:,2]*31+np.sin(y[:,1]*9)*3+y[:,0]*17));s.rk=k
    def world(s,p,z,nrm=False):
        f=np.array([math.sin(s.h),math.cos(s.h),0]);u=np.array([0,0,1.]);x=np.cross(f,u);q=p@np.stack([-x,u,f]);return q if nrm else q*s.S+np.array([*s.pos,z])
    def pose(s,st,T):
        h=st.heat(T);nod=st.punch(T,k=4.6) if h>.2 else 0.;k=mix(.45+.02*math.sin(T*1.3),.27,nod)
        # in the silences he turns to look at you
        q=[a for a,b in st.holes if a<=T<b+.05];lk=.02+.40*ss(.3,3.4,T-q[0]) if q else .40
        return s.b.pose([('wake',min(max(k,0),1),max(h,1e-3)),('look',lk,(1-h)*.85+1e-3),('idle',(T/7.)%1,(1-h)*.15+1e-3)])
    def draw(s,st,flash_amp):
        def go(sc,v,t,out,zo,ice):
            g=st.grow(t);rise=ss(.10,.46,g);h=st.heat(t);fin=st.finale(t)
            if rise<=0:return None
            z=mix(-176.,-55.+9.*h,rise)+2.2*math.sin(t*.5)-5.*st.punch(t,k=6.)*h;p,n=s.pose(st,t);w=s.world(p,z);nw=s.world(n,0,True);cam=norm3(np.array(sc.cam)-w);fz=np.clip(1-np.abs((nw*cam).sum(1)),0,1);rk=s.b.rack>.5;y=np.clip(p[:,1]/3.4,0,1);see=ss(.10,.40,g);kb=st.punch(t,k=3.2)
            glow=(ICE*(1-h)*.55+(RED*.85+HOT*.16)*h*(1+.9*kb))*.17;L=norm3(np.array([-.6,-.5,.62]));lit=np.clip((nw*L).sum(1),0,1)[:,None]*np.array([.42,.66,1.])*.050*flash_amp;und=np.clip(-(nw*np.array([0,.35,.93])).sum(1),0,1)[:,None]*(RED*.010+HOT*.003)*h*(.3+g+fin)*(1+kb)
            coat=(.62+.76*s.fur)[:,None];col=np.array([.0011,.0014,.0026])[None]+(fz**3.2)[:,None]*glow*(.16+.20*see+.25*fin)+lit*(.25+.75*fz[:,None])+und+np.clip((nw*L).sum(1),0,1)[:,None]**1.3*lerp(ICE*.013+.002,RED*.006+.0008,h)*(.4+.6*see)
            col=col*coat
            rc=(ICE*.9*(1-h)+(HOT*1.3+RED*1.1)*h*(1+1.0*kb))*(.14+.55*see+.5*fin)*.42;col=np.where(rk[:,None],col*.6+rc*(.10+.9*fz[:,None]**1.3)*(.35+.65*np.clip((p[:,1:2]-1.9)/1.6,0,1)),col)
            V=f32(np.c_[w,col]);S_.tris(sc.h,P(v),OW,OH,len(V),P(V),len(s.b.I),P(s.b.I),P(out),P(zo),0,F_(0),4,F_(1.));D=[];R=[]
            ek=ss(.24,.34,g)/max(st.dim(t),.02)*(1-ss(st.end+.55,st.end+.80,t))*(.55+.45*h+1.2*kb*h);ec=ICE*1.6*(1-h)+np.array([3.4,.75,.22])*h
            for e in s.eyes:
                q=w[e]+cam[e]*.8;D.append([*q,*(ec*ek),3.4*OW/1920,.02]);D.append([*q,*(ec*ek*.30),9.*OW/1920,.02])
            # fire off the antlers
            ap=.013*see*(.35+.65*h)*(1+1.3*kb*h)*(1+.8*fin)
            for ti,vi in enumerate(s.tips):
                b0=w[vi]
                for m in range(22):
                    a=m/22*3.2;x=b0+np.array([2.4*math.sin(a*1.7+ti*1.9+t*.9)*a*.5-1.2*a,0,3.0*a+1.2*math.sin(a*2.3+ti+t*1.3)]);f_=ap*(1-a/3.2)**1.3*(.4+.6*abs(math.sin(a*2.9+ti*2.2-t*1.6)));lo,hi=lerp(ICE*1.3,HOT*2.2+RED,h),lerp(ICE*.7,RED*1.8,h);R.append([*x,7.+3.*a+5*fin,*(lo*f_),*(hi*f_)])
            # sparks that leave it
            if h>.02 or True:
                N=int(150+250*h);q=s.rn[:N];ph=(t*(.10+.16*q[:,3])+q[:,0])%1;src=w[s.rk[(q[:,1]*len(s.rk)).astype(int)]];pos=src+np.c_[12*np.sin(ph*5+q[:,2]*6)*ph-8*ph,(q[:,2]-.5)*8*ph,46*ph];b=(np.minimum(ph/.08,1)*(1-ph)**1.5*see*(.25+1.1*h+1.5*kb*h))[:,None];c=lerp(ICE*1.3,HOT*1.7+RED*.6,h)[None]*b;D+=list(np.c_[pos,c,(.75+.75*q[:,2])*OW/1920,q[:,1]])
            D=f32(D);R=f32(R)
            def lights(buf,W,H_,zz,mir,ch,k):Y.rays(sc.h,P(v),W,H_,len(R),P(R),P(buf),zz,mir,F_(4.),ch,F_(8.*W/1920));Y.dots(sc.h,P(v),W,H_,F_(t),len(D),P(D),P(buf),zz,mir,F_(4.),ch,F_(k))
            lights(out,OW,OH,P(zo),0,4,1.)
            def refl(b):S_.tris(sc.h,P(v),OW//2,OH//2,len(V),P(V),len(s.b.I),P(s.b.I),P(b),None,1,F_(4.),3,F_(.8));lights(b,OW//2,OH//2,None,1,3,.6)
            return refl
        return go
GI=None
# ═════ the film
def flames_on_ice(st,sc,T,G):
    """jets of fire from the racks on the kicks"""
    S=[];r=sc.J.get('racks')
    if not r:return S
    for k in range(max(int(np.searchsorted(st.kt,T-.9)),0),int(np.searchsorted(st.kt,T+1e-4))):
        u=T-st.kt[k];q=min(st.kq[k],1.1);e=min(u/.05,1)*max(0,1-u/.72)**.8;big=st.finale(st.kt[k]) or any(abs(st.kt[k]-a)<.12 for a,_ in st.loud);who=range(9) if big else ((0,8),(1,7),(2,6),(3,5),(4,4))[(k*2)%5]
        for i in set(who):h=(5.2+3.2*G+3.5*bool(big))*q*(.35+.65*min(u/.12,1));S.append([r[i][0],r[i][1],r[i][2]+h*.46,h*.5,1.5*e,.85*e,.6*e,0,1,.34,0,(i*1.37+k*.71)%7])
    return S
def cues(st,seed=5):
    """what the small sounds set off"""
    import choreo
    M=st.M;Q=[];R=np.random.default_rng(seed);H=M['hits'];near=lambda t:.3*(min(abs(np.array(M['beats'])-t))<.05);lo,hi=np.percentile([h[2] for h in H['tune']],[5,95]) if H['tune'] else (60,72)
    rack=lambda t,k,i,c,r,**z:Q.append(dict(t=t,w='rack',kind=k,i=int(i),c=c,c2=z.pop('c2',c),r=r,tilt=z.pop('tilt',0.),**z));sky=lambda t,k,u,v,c,r,**z:Q.append(dict(t=t,w='sky',kind=k,u=u,v=v,c=c,c2=z.pop('c2',c),r=r,**z))
    run=0;hot=[h for h in H['high'] if st.heat(h[0]+.03)>.5]
    for k,(t,q,*_) in enumerate(choreo.thin([[*h[:2],0] for h in hot],.105,near)):
        g=st.grow(t);run=(run+1)%16;i=run if run<9 else 16-run;c='white' if k%3 else 'red';rack(t,'comet',i,c,(.55+.5*g)*(.7+.4*min(q,1.)));st.finale(t) and rack(t,'comet',8-i,'red',1.3)
    for k,(t,q,*_) in enumerate(choreo.thin([[*h[:2],0] for h in H['snap'] if st.heat(h[0]+.03)>.5],.30,near)):
        i=(1,3,2,0)[k%4];g=st.grow(t);h=(.75+.45*g)*(.7+.4*min(q,1.));rack(t,'mine',i,'ice' if k%2 else 'white',h);rack(t,'mine',8-i,'ice' if k%2 else 'white',h)
    for a,b in st.loud:
        g=st.grow(a+.1)
        if a>.5:
            for i in range(9):rack(a,'fan',i,'red' if i%2 else 'orange',1.1+.4*g+.3*st.finale(a+.2))
            if g>.05:[sky(a,'spider',u,.5,'red',1.15) for u in((-.62,.62) if g<.6 else (-.86,.86))]
    for k,t in enumerate(st.blows):
        if st.finale(t) and t<st.big[1]:u=(-1)**k*(.66+.26*R.random());sky(t,('spider','chrys','crossette')[k%3],u,R.uniform(.3,.7),('red','orange','red')[k%3],1.0)
    # chimes: snowflakes of light, one thing at a time
    n=0
    for a,b in st.holes:
        L=choreo.thin([[h[0],h[1],h[2]] for h in H['tune'] if a+(.12 if a else 0)<=h[0]<b-.25],.46 if b-a>3 else .62,near)
        if not L or L[0][0]-a>.5:L=[[a+.15 if a else .25,1.,(lo+hi)/2]]+list(L)
        for j,(t,q,m) in enumerate(L):
            w=min(max((m-lo)/(hi-lo+1e-6),0),1);u=(-1)**n*(.16+.62*((n*.618)%1));v=.30+.50*w;n+=1;sky(t,'snow',u if j else 0.,v if j else .62,('ice','white')[j%2],(.55+.45*((n*.37)%1)) if j else 1.25,lift=0,life=max(min(3.4,b-t+.02),.5),hold=min(1.5,max(b-t-.1,.1)))
    Q.sort(key=lambda q:q['t']);return Q
def film(M,title=None,by=None,end=None,elk=None,seed=7,fps=30):
    st=Story(M);global GI,JAWS
    if GI is None:GI=Giant();JAWS=Jaws()
    Q=cues(st);total=round((min(M['music_ends']+1.1,max(M['seconds'],M['music_ends'])+.8))*fps)/fps;F=Film(Q,total,None,fps,[(a+.1,((-10,10,0)[k%3],90)) for k,(a,b) in enumerate(st.loud)]);F.story=st;F.M=M;bars=np.array(M['bars'] or [0.])
    SKR=np.array([[.30,.02,.05],[1.35,.055,.05],[.55,.02,.10]]);SKI=np.array([[.10,.16,.30],[.10,.30,.52],[.10,.24,.60]])
    def common(f,sc,T,n):
        h=st.heat(T);g=st.grow(T);k=st.punch(T,k=6.);S,fl,amp=strike(sc,st,T,n);fin=st.finale(T);f.flash=fl;f.skym=lerp(SKI,SKR,h);f.aur=(.55*(1-h)+h*(.30+.34*g+.11*k+.16*fin))*(1. if n=='K' else .8);f.star=.9*(1-h)+.15;f.snowt=st.snow(T);f.wind=(3.4,.8);f.snow=int(mix(520,2600,h))*(1 if n!='E' else .6);f.snowamb=lerp((.020,.027,.042),(.020,.013,.018),h)*1.4;f.sat=mix(.80,1.05,h);f.zen=np.array([.0006,.0012,.0040])*(1-h)+np.array([.0016,.0007,.0014])*h;f.hor=np.array([.006,.011,.024])*(1-h)+np.array([.020,.0050,.0055])*h;f.haze=np.array([.0060,.0105,.021])*(1-h)+np.array([.0150,.0050,.0062])*h
        # the sky itself lights up behind the clouds
        f.zen=f.zen+amp*np.array([.008,.011,.018]);f.hor=f.hor+amp*np.array([.018,.024,.036]);f.haze=f.haze+amp*np.array([.006,.008,.012])
        if S is not None:f.deep=[lambda sc,v,t,out,zo,ice:(S_.segs(sc.h,P(v),OW,OH,len(S),P(S),P(out),P(zo),0,F_(0),4,F_(1.),F_(.9*OW/1920)),None)[1]]
        else:f.deep=[]
        # small silences: the light is simply gone
        for a,b in st.cuts:
            if a<=T<b:f.fade=(.10,)*3
        f.fade=tuple(np.array(f.fade)*max(st.dim(T),.012 if T>1 else 0.));return h,g,k,amp,fin
    def shake(f,T,V,a):
        u=st.punch(T,k=8.);q=st.kick(T,11.)*.35;x=a*(u+q);cx,cy,z=V;f.view=(cx+x*.010*math.sin(T*71.),cy+x*.013*math.cos(T*83.),z*(1-.030*x))
    def lake(a,b,V,amt=1.):
        def go(f,sc,t,T):
            F.lake_light(f,sc,T);h,g,k,amp,fin=common(f,sc,T,'K');f.fwk=.062;f.I=dict(night=.50+.0*h,aur=np.array(lerp([.35,.55,.95],[1.5,.10,.09],h))*(.8+.5*g*h),village=np.array(lerp([.80,.80,.80],[.30,.060,.030],h))*(1 if T<st.big[0] or h<.5 else .5),tree=np.array(lerp([.30,.30,.33],[.42,.03,.02],h))*(1+1.2*k*h),lamps=np.array(lerp([.7,.7,.7],[.5,.10,.05],h)),fire=np.array([.6,.45,.4])*(1+h));f.ex=mix(7.9,6.6,h);f.people=F.crowd
            # the red under the ice lights the snow
            f.flash=f.flash+np.array([[.20,.016,.008],[.55,.045,.018],[.20,.016,.008]])*h*(g**1.3)*(.55+.8*k+.5*fin)
            f.deep=[GI.draw(st,amp)]+f.deep;cl=crack_layer(st,T);jm=JAWS.mesh(st,T,amp)
            def ice(sc,v,t_,out,zo,im):
                if cl:
                    S,R=cl;S_.segs(sc.h,P(v),OW,OH,len(S),P(S),P(out),P(zo),0,F_(0),4,F_(1.),F_(.55*OW/1920))
                    if R is not None:Y.rays(sc.h,P(v),OW,OH,len(R),P(R),P(out),P(zo),0,F_(0),4,F_(12.*OW/1920))
                pit(sc,v,st,T,out,zo,im)
                if jm:
                    y0=int(OH*.25);z0=zo[y0:].copy();S_.tris(sc.h,P(v),OW,OH,len(jm[0]),P(jm[0]),len(jm[1]),P(jm[1]),P(out),P(zo),0,F_(0),4,F_(1.));im[y0:][zo[y0:]<z0-.01]=0   # no mirror on a tooth
                def refl(bf):
                    if jm:S_.tris(sc.h,P(v),OW//2,OH//2,len(jm[0]),P(jm[0]),len(jm[1]),P(jm[1]),P(bf),None,1,F_(0),3,F_(.8))
                return refl
            f.deep.append(ice);f.spr=[q for q in f.spr]+flames_on_ice(st,sc,T,g);f.gone=lambda x,y:ss(.50,.80,g)>0 and math.hypot((x-MAW[0])/MR[0],(y-MAW[1])/MR[1])<1.02*ss(.50,.80,g);f.hop=lambda i,t_:.42*h*max(0,math.sin(math.pi*min((T-(st.blows[max(int(np.searchsorted(st.blows,T-.02*(i%5)))-1,0)]+.02*(i%5)))/.34,1)))*(.5+.5*((i*7)%5)/4) if h>.3 and g>.30 else 0.
            shake(f,T,lerpk(V,t),amt*h);f.lean=(mix(-.3,.3,(t/(b-a))),0);F.adapt(f,T)
        F.shot('K',a,b,go)
    def square(a,b,V):
        def go(f,sc,t,T):
            h,g,k,amp,fin=common(f,sc,T,'H');f.people=[Shifted(m,a) for m in crowd((-1.2,40.))];f.I=dict(night=.46,aur=np.array(lerp([.5,.6,.9],[1.6,.10,.08],h)),house=np.array(lerp([1.,1.,1.],[.55,.10,.05],h)),chapel=np.array(lerp([1.,1.,1.],[1.1,.10,.05],h)),lamps=np.array(lerp([1.,1.,1.],[.75,.14,.06],h)),tree=np.array(lerp([.6,.6,.6],[1.2,.05,.03],h))*(.88+.5*k));f.fwk=.085;f.ex=7.6;f.focus=1/16.;f.hop=lambda i,t_:.10*h*max(0,math.sin(math.pi*min((T-st.blows[max(int(np.searchsorted(st.blows,T))-1,0)])/.34,1)));shake(f,T,lerpk(V,t),h);f.lean=(mix(-.05,.05,t/(b-a)),0);F.adapt(f,T)
        F.shot('H',a,b,go)
    def faces(a,b,V=None):
        def go(f,sc,t,T):
            fire_circle(f,sc,T,t+30);f.people=[Shifted(m,a) for m in f.people];h=st.heat(T);g=st.grow(T);k=st.punch(T,k=5.);fl=strike(Place('K'),st,T,'K')[1];f.fwL=fl*.9+np.array([.17,.012,.006])*h*(.8+2.6*k+g);f.fwk=2.0;f.skyk=.4;f.hero=.030;f.folk=.012;f.I=dict(night=.34,aur=np.array(lerp([.5,.6,.9],[1.3,.08,.06],h)),fire=np.array([.075,.020,.010])*(1+1.6*k*h),lamps=np.array([.10,.03,.02]));f.snowt=st.snow(T);f.wind=(3.,.6);f.snow=1100;f.sat=.95
            for q in f.spr:
                if q[8]==1:q[6+0]*=.7;q[5]*=.75;q[3]*=1+.55*k*h;q[2]+=.35*k*h
            f.ex=auto_ex(sc,dict(night=.34,aur=.8,fire=.085,lamps=.5),.62);shake(f,T,lerpk(V or [(0,(-.10,.02,.72)),(b-a,(.06,.03,.62))],t),h*.8);f.lean=(mix(-.05,.05,t/(b-a)),0)
        F.shot('G',a,b,go)
    def valley(a,b,V):
        def go(f,sc,t,T):
            h,g,k,amp,fin=common(f,sc,T,'E');w=np.array(lerp([1.,1.,1.],[.60,.10,.04],h));f.I=dict(night=.40,aur=np.array(lerp([.5,.6,.9],[1.5,.10,.08],h)),w1=w,w2=w,w3=w,w4=w,tree=np.array([.4,.05,.03]),lamps=w*.8,fire=np.array([.9,.35,.2]));f.focus=1/130.;f.snowscale=4.;f.snowfocus=60;f.fwk=.060;f.ex=7.4;bc=sc.J['beacon'];f.spr=[[*bc,3.4,.7,.12,.04,0,0,1,0,0]];shake(f,T,lerpk(V,t),h*.6);f.lean=(mix(-.4,.4,t/(b-a)),0);F.adapt(f,T)
        F.shot('E',a,b,go)
    F.kit=dict(lake=lake,square=square,faces=faces,valley=valley,story=st);plan(F,st,bars,total,title,by);F.cuts=[(q['a'],None,q['n']) for q in F.SH];return F
# where the camera stands: (x, y, how much of the picture)
WIDE=[((.0,.02,.965),(.0,.0,.93)),((.0,-.02,.94),(.0,.03,.965))];JAW=[((.0,-.46,.50),(.0,-.40,.56)),((-.12,-.44,.48),(.10,-.42,.50)),((.0,-.36,.62),(.0,-.44,.50))];BEAST=[((.02,.42,.52),(.04,.38,.58)),((-.06,.40,.55),(.06,.42,.50)),((.03,.36,.64),(.03,.42,.50))];SHORE=[((.0,-.30,.70),(.0,-.18,.80))]
def plan(F,st,bars,total,title,by):
    L,Q=F.kit['lake'],F.kit['square'];n=dict(w=0,j=0,b=0);bl=float(np.median(np.diff(bars))) if len(bars)>2 else 2.;seq=[]
    def view(kind,d):
        P_=dict(w=WIDE,j=JAW,b=BEAST)[kind];a,b=P_[n[kind]%len(P_)];n[kind]+=1;return [(0,a),(d,b)]
    ends=[(a,b,1) for a,b in st.loud]+[(a,b,0) for a,b in st.holes];ends.sort();o=0
    for i,(a,b,hot) in enumerate(ends):
        if hot and i==len(ends)-1 and b-a>2.4 and a>=st.big[1]:    # the end: wide for the last blows, then his face
            c=[q for q in st.blows if a+.9<q<b-1.6];c=c[0] if len(c) else a+1.2;L(a,c,[(0,(.0,.02,.965)),(c-a,(.0,.0,.93))],1.2);L(c,total,[(0,(.05,.40,.62)),(total-c,(.04,.38,.44))],1.);continue
        a=0. if i==0 else a;b=total if i==len(ends)-1 else ends[i+1][0];d=b-a
        if not hot:
            g=st.grow(a)
            if i==0:V=[(0,(.0,.06,.90)),(d,(.0,.02,.95))]
            elif g>.30 and d>3.5:V=[(0,(.02,.34,.66)),(d,(.0,.05,.93))]
            elif d<1.6 and g>.3:V=view('b',d)
            else:V=[(0,(.0,-.02,.95)),(d,(.0,.04,.90))]
            L(a,b,V,.0);continue
        if a>=st.big[0]-.01 and a<st.big[1]:    # the biggest one: one long take that falls into the jaws
            L(a,b,[(0,(.0,.02,.965)),(d*.30,(.0,.0,.95)),(d*.55,(.0,-.20,.76)),(d*.78,(.0,-.12,.84)),(d,(.0,.10,.88))],1.35);continue
        t=a
        while b-t>.05:
            g=st.grow(t+.05);want=(2 if d>9 else 1)*bl*(1. if bl>1.5 else 2.);c=[q for q in bars if t+want*.7<=q<=b-.9];e=min(c,key=lambda q:abs(q-t-want)) if c and b-t>want*1.35 else b;k='w' if t==a else ('hjbgwbjhe' if g>.45 else 'hbwgbhe' if g>.22 else 'hgwe')[o%(9 if g>.45 else 7 if g>.22 else 4)];o+=t>a;z=e-t
            if k in 'wjb':
                V=view(k,z)
                if k=='b' and g<.28:V=[(0,(.02,.02,.70)),(z,(.05,.20,.60))]   # only his antlers yet, burning behind the trees
                L(t,e,V,1.)
            elif k=='h':Q(t,e,[(0,(.0,.18,.92)),(z,(.0,.24,.98))] if o%2 else [(0,(.02,.02,.80)),(z,(.0,.10,.90))])
            elif k=='g':F.kit['faces'](t,e)
            else:F.kit['valley'](t,e,[(0,(.02,.22,.94)),(z,(.0,.25,.88))])
            t=e
    if title:
        z=st.holes[0][1] if st.holes and st.holes[0][0]<.5 and st.holes[0][1]>2.2 else 4.5;w=[(title.upper(),'marc',88 if len(title)<22 else 60,.16)]
        if by:w.append((by,'cg500i',40,.03))
        F.say(w,.44,.55,z,i=.9,o=.034)
