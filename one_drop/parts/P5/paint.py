"""part P5, picture at time T.   python3 paint.py keys            traces the dust once for 70 places on the way → data/parts/P5/dust
   python3 paint.py film a:b[:step] [w]      frames a…b of the film → rough/P5 (carries on where it stopped; +force draws again; since=seconds: draws again what is older)
   python3 paint.py test w name T T T …      looks at single pictures → a contact sheet"""
import sys,os,math,time;HOME='/home/user/lantern-engine/one_drop';sys.path[:0]=[HOME,HOME+'/parts/P5']
import path as P;from path import camera,sm,PC,KP,FOV,M31,C9
from kit import *;import film
KEEP=HOME+'/data/parts/P5/';DUST=KEEP+'dust/'
BIG=film.FINAL                                                      # the final: everything at 1920 x 804, with its own dust keys
KT=np.unique(np.round(np.r_[np.arange(131.5,137.4,.5),np.arange(137.5,150.76,.25)],3));KW,KH=720,300      # the dust is traced at these times, with a wider lens, so that it can be slid
if BIG:DUST=KEEP+'dust_final/';KT=np.unique(np.round(np.r_[KT,np.arange(138.625,142.,.25),np.arange(146.125,149.5,.25)],3));KT=KT[~np.isin(KT,(143.25,143.75,144.25,144.75,145.25))]      # slow just there
def size(T):return (KW,KH) if not BIG else (960,402) if T<137.4 else (1440,603) if T<142 else (1760,737) if T<146.05 else (1600,670) if T<148.6 else (1280,536)
def wide(T):return 1.22 if not BIG else 1.22-.14*float(sm(140.5,141.8,T))
def scaled(c,u):
    k=Cam.__new__(Cam);k.__dict__.update(c.__dict__);k.eye=c.eye/u;return k
def keycam(T):c=scaled(camera(T,*size(T)),PC);c.f=c.f/wide(T);c.fov=2*math.degrees(math.atan(c.w/2/c.f));return c
CLAIM=KEEP+'claims/'
def claim(n):
    """several workers share one list: the first to ask gets it. a claim of a worker that no longer lives does not count"""
    os.makedirs(CLAIM,exist_ok=True);f=CLAIM+str(n)
    for _ in range(2):
        try:o=os.open(f,os.O_CREAT|os.O_EXCL|os.O_WRONLY);os.write(o,str(os.getpid()).encode());os.close(o);return True
        except FileExistsError:
            try:
                q=int(open(f).read() or 0)
                if q==os.getpid():return True
                if q:os.kill(q,0)
                return False
            except (OSError,ValueError):
                try:os.remove(f)
                except OSError:pass
    return False
def free(n):
    try:os.remove(CLAIM+str(n))
    except OSError:pass
# from FT0 on the whole disc is far away and turns slowly: its light is worked out every quarter of a second, a little larger than the film, and slid along the plane of the disc in between. the single stars and clouds are drawn new for every frame
FT0=156.5;FT=np.arange(FT0,162.76,.25);FW,FH=2304,965
farfile=lambda T:KEEP+f'far_{T:.2f}.npz'
def keyfile(T):return DUST+(f'{T:.3f}.npz' if BIG else f'{T:.2f}.npz')
# ---------------------------------------------------------------- how strong each part is
E7=2**(4.3-3.2)                                                    # the units of still 07 seen with the exposure of still 08
def eye(T):
    """the lens opens to the dark once the Sun no longer blinds it: share of still 08's starlight"""
    return math.exp(-6.2*(1-float(sm(130.6,138.4,T))))
GAL=lambda T:float(sm(145.0,150.0,T))                               # 0: the real map of the far Milky Way, 1: the model
BALL=lambda T:1-float(sm(147.6,150.7,T))                            # the measured dust round the Sun
def nearfade(T):
    """kpc from the lens where the model begins"""
    r=np.linalg.norm(P.where(T))/KP;a=float(sm(145.5,151.5,T));return (r+.45)*(1-a)+.12*a,(r+1.3)*(1-a)+.45*a
def begin(T):
    k=1-float(sm(152,153.5,T));return nearfade(T) if T<152 else (.12*k,.45*k)
def look(T):
    """the eye closes a little while we are in the bright disc of the Galaxy"""
    a=float(sm(147.,157.,T));d=float(sm(145.6,150.2,T)*(1-sm(151.8,158.5,T)));return dict(exposure=3.2+.2*a-.95*d,contrast=1.12+.10*a+.17*d,bloom=.05+.01*a,vignette=.12-.02*a)
class Painter:
    def __init__(s,w=960):s.w,s.h=w,round(w*402/960);s.N=s.S=s.G=s.B=None;s.K={};s.V={}
    # ---------- the dust
    def key(s,j):
        if j not in s.K:
            import near
            if not os.path.exists(keyfile(KT[j])):
                if BIG:raise SystemExit('the dust is not traced yet at %.3f'%KT[j])
                c=keycam(KT[j]);return dict(pic=np.zeros((KH,KW,4),np.float32),inv=np.full((KH,KW),.005,np.float32),S=np.zeros((2,KH,KW),np.float32),cam=c,lt0=2.,ilr=.2)      # not traced yet
            z=np.load(keyfile(KT[j]));k=dict(I=z['I'],S=z['S'].astype(np.float32),D=z['D'],**({'T':z['T']} if 'T' in z.files else {}));c=keycam(KT[j]);pic,inv=near.shade(k,c.f);s.K[j]=dict(pic=pic,inv=inv,S=k['S'],cam=c,lt0=math.log(float(z['t0'])),ilr=1/math.log(float(z['t1'])/float(z['t0'])))
            for a in list(s.K):
                if abs(a-j)>2:del s.K[a]
        return s.K[j]
    def two(s,T):i=int(np.clip(np.searchsorted(KT,T,'right')-1,0,len(KT)-2));return s.key(i),s.key(i+1),float(np.clip((T-KT[i])/(KT[i+1]-KT[i]),0,1))
    def near(s,T,c,c0,c1):
        """the stars and clouds round the Sun, in the light of still 08"""
        import near as N
        if s.N is None:s.N=the('n',N.Near)
        n=s.N;w,h=s.w,s.h;q=[scaled(a,PC) for a in(c,c0,c1)];A,B,g=s.two(T);p0,k0=N.slide(A['pic'],A['inv'],A['cam'],q[0]);p1,k1=N.slide(B['pic'],B['inv'],B['cam'],q[0]);a=k0*(1-g)+1e-4*(1-g);b=k1*g+1e-4*g;D=(p0*a[...,None]+p1*b[...,None])/(a+b)[...,None];D=np.maximum(D,0);ball=BALL(T);tau=D[...,3:]*ball
        if BIG and T>145.5:                                             # seen from far away and against the bright disc the thick clouds would be black soot: they stay brown and let some light through
            a=float(sm(145.5,147.4,T));lim=.42;tau=tau*(1-a)+a*lim*(1-np.exp(-tau/lim))
        att=np.exp(-tau*N.KRGB).astype(np.float32);real=1-GAL(T);I=np.zeros((h,w,3),np.float32)
        if real>0:
            mw,ha=n.far(q[0]);I+=(mw*.55+N.grain(n,*q))*att*real;I+=ha[...,None]*np.array([1.,.16,.22],np.float32)*np.exp(-tau*.7*N.KRGB[0]).astype(np.float32)*real
        x,y,_=c.see(np.zeros((1,3)));home=float(sm(136.5,143.,T)*(1-sm(144.6,148.5,T)));dust=D[...,:3]*ball
        if home>0:
            yy,xx=np.mgrid[0:h,0:w];rr=np.hypot(xx+.5-x[0],yy+.5-y[0])/(w/1920);hush=(1-.45*home*np.exp(-.5*(rr/200)**2))[...,None].astype(np.float32);I*=hush;dust=dust*hush
        st=N.stars08(n,q[1],q[2],dict(A,S=A['S']),dict(B,S=B['S']),g,1.,.66*home,(x[0],y[0]),lift=1.);return I+dust+st,att
    def sun08(s,c):
        """home as a star among the others (still 08): magnitude, softness and glow as there, fading with the distance"""
        import near as N;r=np.linalg.norm(c.eye)/PC;m=4.85+5*math.log10(max(r,1e-3)/10)-9.7;B=10**(-.4*(m-6));B=min(B,25.2*(1+math.log(max(B/25.2,1.)))**.5) if B>25.2 else B;k=s.w/1920;x,y,z=c.see(np.zeros((1,3)));I=np.zeros((s.h,s.w,3),np.float32);cl=np.array([1.,.715,.37]);g=cl.mean();cl=np.maximum(g+(cl-g)*(.72+.5*min(B/.5,1)),0);core=1.6*(1-math.exp(-B/1.6))+.12*math.log1p(B);so=.56+.10*np.clip(math.log10(B)+1,0,3)
        z0=np.zeros(1);N.streaks(I,x,y,x,y,cl[None]*min(B,core*3.2)*k*k,np.array([math.hypot(so*k,.46 if k<.8 else .33 if not BIG else .45)]))
        for sg,am,t in((2.4,.30,.6),(6.5,.16,3.),(17,.06,12.)):
            q=np.clip((B/t-.6)/.9,0,1);N.streaks(I,x,y,x,y,cl[None]*am*B**.8*3*k*k*q*q*(3-2*q),np.array([math.hypot(sg*k,.3)]))
        return I
    def galaxy(s,T,c,c0,c1):
        import galaxy as Q,near as N
        if s.G is None:s.G=the('g',lambda:Q.Galaxy(1))
        g=s.G;k,k0,k1=[Q.galcam(scaled(a,KP)) for a in(c,c0,c1)];n=begin(T);q=Cam.__new__(Cam);q.__dict__.update(k.__dict__);u=.667+.333*float(sm(151.3,154.6,T)) if not BIG else .8+.2*float(sm(151.3,154.6,T))      # inside the disc the model is soft anyway
        q.w,q.h=round(s.w*u),round(s.h*u);q.f=k.f*q.w/s.w;L,A=s.fardisc(T,k) if BIG and T>=FT0 and os.path.exists(farfile(FT[-1])) else g.light2(q,n,1-float(sm(153.,157.,T))) if BIG else g.light(q,n)[:2]
        if L.shape[1]<s.w:L,A=[np.maximum(cv2.resize(a,(s.w,s.h),interpolation=cv2.INTER_CUBIC),0) for a in(L,A)]
        J=np.zeros((s.h,s.w,3),np.float32)
        for P_,Q_,C_,Z_,far in((g.P,g.Q,g.C,g.Z,0),(g.P2,g.Q2,g.C2,None,1)):
            if far and T>157:continue
            i,X=N.pick(P_,k,k0,k1,max(n[0],.02));z,d=X[:,4],X[:,5];f=np.clip((d-n[0])/max(n[1]-n[0],1e-6),0,1);f=f*f*(3-2*f);F=Q_[i]*(k.f/z)**2
            if far:f=f/(1+(z/6.)**4)*(1-float(sm(153.,157.,T)))
            F=np.where(F>.25,.25*(1+np.log(np.maximum(F,.25)/.25)),F)*f      # a lens does not show a near star as a ball of light
            ok=F>1e-6;i,z,F,X=i[ok],z[ok],F[ok],X[ok]
            if not len(i):continue
            col=C_[i]*F[:,None]*np.exp(-np.outer(s.veil(T,i,far),[g.q[8],1,g.q[9]]));so=np.full(len(i),.56) if far else np.minimum(np.hypot(.5+.08*(1-float(sm(152.,161.,T))),Z_[i]/z*k.f*.5),9.)
            if BIG:
                k_=s.w/1920;big=so>1.6;q_=np.maximum(so,.76 if far else .74-.10*float(sm(156.,161.,T)));a=~big;N.trails(J,X[a,0],X[a,1],X[a,2],X[a,3],col[a].astype(np.float64),q_[a],k_)      # stars as discs, glowing clouds soft as they were
                if big.any():p0,p1,f_=N.tame(X[big,:2],X[big,2:4],k_);N.streaks(J,p0[:,0],p0[:,1],p1[:,0],p1[:,1],(col[big]*np.sqrt(f_)[:,None]).astype(np.float64),q_[big])
            else:N.streaks(J,X[:,0],X[:,1],X[:,2],X[:,3],col.astype(np.float64),so)
        return L+J,A
    def fardisc(s,T,k):
        import galaxy as Q
        i=int(np.clip((T-FT0)//.25,0,len(FT)-2));g=(T-FT[i])/.25;s.F={j:v for j,v in getattr(s,'F',{}).items() if j in(i,i+1)};o=[]
        for j in(i,i+1):
            if j not in s.F:z=np.load(farfile(FT[j]));s.F[j]=(z['L'].astype(np.float32),cv2.resize(z['A'].astype(np.float32),(FW,FH),interpolation=cv2.INTER_LINEAR))
            c=Q.galcam(scaled(camera(FT[j],FW,FH),KP));c.f*=.985;D=np.array([[1/k.f,0,0],[0,-1/k.f,0],[0,0,1.]])@np.array([[1,0,.5-k.w/2],[0,1,.5-k.h/2],[0,0,1.]]);D=k.R.T@D      # picture element → direction
            M=c.R@(np.outer(k.eye-c.eye,[0,0,1.])-k.eye[2]*np.eye(3))@D;M=np.array([[c.f,0,c.w/2-.5],[0,-c.f,c.h/2-.5],[0,0,1.]])@M      # through the plane of the disc into the key picture
            Y,X=np.mgrid[0:s.h,0:s.w].astype(np.float32);sg=np.sign(M[2]@[s.w/2,s.h/2,1]);w=(M[2,0]*X+M[2,1]*Y+M[2,2])*sg;ok=w>1e-9;w=np.where(ok,w,1.);x=((M[0,0]*X+M[0,1]*Y+M[0,2])*sg/w).astype(np.float32);y=((M[1,0]*X+M[1,1]*Y+M[1,2])*sg/w).astype(np.float32)
            L=np.maximum(cv2.remap(s.F[j][0],x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0)*ok[...,None];b=np.clip(np.minimum(np.minimum(x,FW-1-x),np.minimum(y,FH-1-y))/25.,0,1);A=np.clip(cv2.remap(s.F[j][1],x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),0,1);o.append((L,A,(b*(g if j>i else 1-g)+1e-4)[...,None].astype(np.float32)))
        (L0,A0,a),(L1,A1,b)=o;return [(p*a+q*b)/(a+b) for p,q in((L0,L1),(A0,A1))]
    def veil(s,T,i,far):
        """dust in front of each star of the model: worked out every third of a second and shared between"""
        a=math.floor(T*3)/3.;o=0.
        for t,w in((a,1-(T-a)*3),(a+1/3.,(T-a)*3)):
            t=round(t,4)
            if (t,far) not in s.V:
                import galaxy as Q,near as N;k=Q.galcam(scaled(camera(t,s.w,s.h),KP));g=s.G;P_=g.P2 if far else g.P;ok=N.pick(P_,k,k,k,.01,90)[0].copy();v=np.zeros(len(P_),np.float32);v[ok]=g.dust(k.eye,P_[ok],begin(t));s.V[t,far]=v
                for q in list(s.V):
                    if q[0]<a-.01:del s.V[q]
            o=o+w*s.V[t,far][i]
        return o
    def behind(s,T,c,A):
        """the real galaxies far behind, and lone stars of the halo: the same as in still 09 and in part P6 (its sky.py), so that nothing changes where the parts meet"""
        import sky6 as H
        if s.B is None:s.B=H.Sky();import milkyway as MW;s.H=H.halo_points(-MW.GAL.T@MW.SUN,3000)
        k=scaled(c,KP);B=np.zeros((s.h,s.w,3),np.float32);s.B.far(B,k,T,made=float(sm(155.5,161.,T)));I=B*A;x,y,z=k.see(s.H[0]);ok=z>2;q=np.zeros((s.h,s.w,3));splat(q,x[ok],y[ok],(s.H[1]*((k.f/np.maximum(z,1))**2)[:,None])[ok],.5);return I+q.astype(np.float32)
    def light(s,T):
        """linear light in the units of still 08"""
        c=camera(T,s.w,s.h);c0,c1=camera(T-1/144.,s.w,s.h),camera(T+1/144.,s.w,s.h);I=np.zeros((s.h,s.w,3),np.float32);r=np.linalg.norm(c.eye);lr=math.log10(r);x,y,_=c.see(np.zeros((1,3)))
        if T>130.6 and T<150.7:
            q,att=s.near(T,c,c0,c1);I+=q*eye(T)
        if T<139.4:
            import solar
            if BIG:c.boost=1+2.*float(sm(126.9,129.6,T))                    # the planets are points: at full size they need this to be as plain as in the approved rough film
            if s.S is None:s.S=solar.Solar()
            Sa,Th=s.S.saturn(c,line=float(sm(128.6,131.2,T)));shut=1-float(sm(1.2,4.6,lr));glare,xy=s.S.sun(c,shut);hid=cv2.GaussianBlur(Th,(0,0),.7)[int(np.clip(xy[1],0,s.h-1)),int(np.clip(xy[0],0,s.w-1))];st=np.zeros_like(I);dim=1-float(sm(130.6,135.5,T))
            if dim>0:starfield(st,scaled(c,PC),at_pc=c.eye/PC,zero=-3.1,limit=10.5,s=.62 if BIG else .42,cap=.035);st=(st*10*(s.w/1920)**2+milkyway(c.rays())*.0009)*dim
            glow=glare*hid*shut**.35;tint=np.array([1,.715,.37])/np.array([1,.93,.80]);v=float(sm(2.,5.2,lr));glow*=(tint**v).astype(np.float32);I=(I+(s.S.gold(c)+st)*E7)*Th[...,None]+(glow+Sa+s.S.spark(c))*E7
        if T>133:I+=s.sun08(c)*float(sm(1.6,5.2,lr))
        if T>=145.0:
            L,A=s.galaxy(T,c,c0,c1);g=GAL(T);I=I*(1-float(sm(149.,150.7,T)))+L*g*att if T<150.7 else L
            if T>150.:
                b=float(sm(150.,154.5,T));I=I+s.behind(T,c,A)*b
        return I
    def picture(s,T,frame=0):return film.look(s.light(T),grain=0. if BIG else .0035,frame=frame,**look(T))
_the={}
def the(k,make):
    """the big tables, once for each worker"""
    if k not in _the:_the[k]=make()
    return _the[k]
def onekey(T):
    """trace one dust key picture"""
    import near;n=the('n',near.Near);f=keyfile(T);t=time.process_time();c=keycam(T);z={}
    if BIG and T>137.4:k=n.key2(c,planes=T>146.05,foot=.6*float(sm(145.,147.,T)));z=dict(I=k['I'].astype(np.float16),T=k['T'].astype(np.float16))
    else:k=n.key(c,n=190,fine=6);z=dict(I=k['I'].astype(np.float16))
    t_=f+f'.{os.getpid()}.tmp.npz';np.savez(t_,S=k['S'].astype(np.float16),D=k['D'].astype(np.float16 if BIG else np.float32),t0=k['t0'],t1=k['t1'],**z);os.replace(t_,f);print('key',T,'%.0f s'%(time.process_time()-t),flush=True)
def onefar(T):
    """the light of the far disc for the last six seconds, see FT0"""
    import galaxy as Q;g=the('g',lambda:Q.Galaxy(1));f=farfile(T);t=time.process_time();c=Q.galcam(scaled(camera(T,FW,FH),KP));c.f*=.985;L,A=g.light2(c,begin(T),1-float(sm(153.,157.,T)));t_=f+f'.{os.getpid()}.tmp.npz';np.savez(t_,L=L.astype(np.float16),A=cv2.resize(A,(FW//2,FH//2),interpolation=cv2.INTER_AREA).astype(np.float16));os.replace(t_,f);print('far',T,'%.0f s'%(time.process_time()-t),flush=True)
def ready(n):
    """can frame n be drawn: are its key pictures there?"""
    T=film.at(n)
    if T>FT0-.01:i=int(np.clip((T-FT0)//.25,0,len(FT)-2));return all(os.path.exists(farfile(t)) for t in FT[i:i+2])
    if 130.6<T<150.7:i=int(np.clip(np.searchsorted(KT,T,'right')-1,0,len(KT)-2));return all(os.path.exists(keyfile(t)) for t in KT[i:i+2])
    return True
def work(order,frames=None,lim=9.):
    """what a worker of the final does until its nine minutes are over: the kinds of work in this order (k: dust keys, f: far disc, m: frames of the given range, a: all frames that can be drawn). several workers share the lists"""
    t0=time.time();left=lambda:lim*60-(time.time()-t0);os.makedirs(DUST,exist_ok=True);p=None;m=0
    while left()>0:
        did=False
        for w in order:
            if w=='k':
                for T in KT:
                    if left()<(230 if 142<T<146.05 else 100):continue
                    if not os.path.exists(keyfile(T)) and claim(f'k{T:.3f}'):
                        if not os.path.exists(keyfile(T)):onekey(T)
                        free(f'k{T:.3f}');did=True;break
            elif w=='f':
                for T in FT:
                    if left()<40:break
                    if not os.path.exists(farfile(T)) and claim(f'f{T:.2f}'):
                        if not os.path.exists(farfile(T)):onefar(T)
                        free(f'f{T:.2f}');did=True;break
            else:
                L=[n for n in (frames if w=='m' and frames else list(film.span('P5'))) if not film.have('P5',n)]
                for n in L:
                    if left()<=0:break
                    if film.have('P5',n) or not ready(n) or not claim(n):continue
                    p=p or Painter(film.W);film.save('P5',n,p.picture(film.at(n),n));free(n);m+=1;did=True
            if did:break
        if not did:break
    import resource;print(m,'frames, memory %.1f GB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),flush=True)
if __name__=='__main__':
    import time,resource;a=sys.argv[1:]
    if BIG and a[0] in('keys','far','all'):work(dict(keys='kfa',far='fka',all='akf')[a[0]])
    elif BIG and a[0]=='film' and '+force' not in a:
        r=[int(v) for v in a[1].split(':')];q=next((v[5:].split('/') for v in a if v.startswith('part=')),('0','1'));L=[n for n in range(r[0],r[1]) if n in film.span('P5')];i=len(L)*int(q[0])//int(q[1]);work('mkfa',L[i:]+L[:i])
    elif a[0]=='keys':
        os.makedirs(DUST,exist_ok=True)
        for T in KT:
            if not os.path.exists(keyfile(T)):onekey(T)
    elif a[0]=='film':
        r=[int(v) for v in a[1].split(':')];force='+force' in a;since=next((float(v[6:]) for v in a if v.startswith('since=')),0.);p=Painter(film.W);t=time.process_time();t0=time.time();m=0;lim=next((float(v[4:]) for v in a if v.startswith('min=')),9.)*60 if BIG else 1e9      # at full size a worker stops by itself after nine minutes: the same command carries on
        L=list(range(r[0],r[1],r[2] if len(r)>2 else 1));q=next((v[5:].split('/') for v in a if v.startswith('part=')),None)
        if q:L=[n for n in L if n in film.span('P5') and (force or not film.have('P5',n))];L=L[len(L)*int(q[0])//int(q[1]):]+L[:len(L)*int(q[0])//int(q[1])]
        for n in L:
            if n not in film.span('P5') or (film.have('P5',n) and not force and os.path.getmtime(film.path('P5',n))>=since):continue
            if time.time()-t0>lim:break
            if BIG and not claim(n):continue
            film.save('P5',n,p.picture(film.at(n),n));m+=1;free(n)
        print(m,'frames, cpu each',(time.process_time()-t)/max(m,1),'memory',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,flush=True)
    elif a[0]=='test':
        w=int(a[1]);p=Painter(w);o=[]
        for v in a[3:]:
            t=time.process_time();T=float(v);i=p.picture(T);o.append(i);print(v,'cpu %.1f'%(time.process_time()-t),i.mean((0,1)).round(1),flush=True);cv2.imwrite(f'{a[2]}_{T:.2f}.png',i[...,::-1])
        cols=1 if len(o)<2 else 2 if w>=640 else 4;b=[cv2.putText(i.copy(),v,(6,16),0,.45,(255,255,255),1) for i,v in zip(o,a[3:])]
        while len(b)%cols:b.append(b[0]*0)
        cv2.imwrite(a[2]+'.jpg',np.vstack([np.hstack(b[i:i+cols]) for i in range(0,len(b),cols)])[...,::-1],[1,92]);print('memory',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
