"""part P5, picture at time T.   python3 paint.py keys            traces the dust once for 70 places on the way → data/parts/P5/dust
   python3 paint.py film a:b[:step] [w]      frames a…b of the film → rough/P5 (carries on where it stopped; +force draws again; since=seconds: draws again what is older)
   python3 paint.py test w name T T T …      looks at single pictures → a contact sheet"""
import sys,os,math;HOME='/home/user/lantern-engine/one_drop';sys.path[:0]=[HOME,HOME+'/parts/P5']
import path as P;from path import camera,sm,PC,KP,FOV,M31,C9
from kit import *;import film
KEEP=HOME+'/data/parts/P5/';DUST=KEEP+'dust/'
BIG=film.FINAL                                                      # the final: everything at 1920 x 804, with its own dust keys
KT=np.unique(np.round(np.r_[np.arange(131.5,137.4,.5),np.arange(137.5,150.76,.25)],3));KW,KH=720,300      # the dust is traced at these times, with a wider lens, so that it can be slid
if BIG:DUST=KEEP+'dust_final/';KT=np.unique(np.round(np.r_[KT,np.arange(138.625,142.,.25),np.arange(146.125,149.5,.25)],3))
def size(T):return (KW,KH) if not BIG else (960,402) if T<137.4 else (1600,670)
def wide(T):return 1.22 if not BIG else 1.22-.12*float(sm(140.5,141.8,T))
def scaled(c,u):
    k=Cam.__new__(Cam);k.__dict__.update(c.__dict__);k.eye=c.eye/u;return k
def keycam(T):c=scaled(camera(T,*size(T)),PC);c.f=c.f/wide(T);c.fov=2*math.degrees(math.atan(c.w/2/c.f));return c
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
        if s.N is None:s.N=N.Near()
        n=s.N;w,h=s.w,s.h;q=[scaled(a,PC) for a in(c,c0,c1)];A,B,g=s.two(T);p0,k0=N.slide(A['pic'],A['inv'],A['cam'],q[0]);p1,k1=N.slide(B['pic'],B['inv'],B['cam'],q[0]);a=k0*(1-g)+1e-4*(1-g);b=k1*g+1e-4*g;D=(p0*a[...,None]+p1*b[...,None])/(a+b)[...,None];D=np.maximum(D,0);ball=BALL(T);tau=D[...,3:]*ball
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
        z0=np.zeros(1);N.streaks(I,x,y,x,y,cl[None]*min(B,core*3.2)*k*k,np.array([math.hypot(so*k,.46 if k<.8 else .33)]))
        for sg,am,t in((2.4,.30,.6),(6.5,.16,3.),(17,.06,12.)):
            q=np.clip((B/t-.6)/.9,0,1);N.streaks(I,x,y,x,y,cl[None]*am*B**.8*3*k*k*q*q*(3-2*q),np.array([math.hypot(sg*k,.3)]))
        return I
    def galaxy(s,T,c,c0,c1):
        import galaxy as Q,near as N
        if s.G is None:s.G=Q.Galaxy(1)
        g=s.G;k,k0,k1=[Q.galcam(scaled(a,KP)) for a in(c,c0,c1)];n=begin(T);q=Cam.__new__(Cam);q.__dict__.update(k.__dict__);u=.667+.333*float(sm(151.3,154.6,T))      # inside the disc the model is soft anyway
        q.w,q.h=round(s.w*u),round(s.h*u);q.f=k.f*u;L,A,D=g.light(q,n)
        if u<1:L,A=[np.maximum(cv2.resize(a,(s.w,s.h),interpolation=cv2.INTER_CUBIC),0) for a in(L,A)]
        J=np.zeros((s.h,s.w,3),np.float32)
        for P_,Q_,C_,Z_,far in((g.P,g.Q,g.C,g.Z,0),(g.P2,g.Q2,g.C2,None,1)):
            if far and T>157:continue
            i,X=N.pick(P_,k,k0,k1,max(n[0],.02));z,d=X[:,4],X[:,5];f=np.clip((d-n[0])/max(n[1]-n[0],1e-6),0,1);f=f*f*(3-2*f);F=Q_[i]*(k.f/z)**2
            if far:f=f/(1+(z/6.)**4)*(1-float(sm(153.,157.,T)))
            F=np.where(F>.25,.25*(1+np.log(np.maximum(F,.25)/.25)),F)*f      # a lens does not show a near star as a ball of light
            ok=F>1e-6;i,z,F,X=i[ok],z[ok],F[ok],X[ok]
            if not len(i):continue
            col=C_[i]*F[:,None]*np.exp(-np.outer(s.veil(T,i,far),[g.q[8],1,g.q[9]]));so=np.full(len(i),.56) if far else np.minimum(np.hypot(.5+.08*(1-float(sm(152.,161.,T))),Z_[i]/z*k.f*.5),9.);N.streaks(J,X[:,0],X[:,1],X[:,2],X[:,3],col.astype(np.float64),so)
        return L+J,A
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
        sys.path.insert(0,HOME+'/parts/P6');import sky as H
        if s.B is None:s.B=H.Sky();import milkyway as MW;s.H=H.halo_points(-MW.GAL.T@MW.SUN,3000)
        k=scaled(c,KP);B=np.zeros((s.h,s.w,3),np.float32);s.B.far(B,k,T,made=float(sm(155.5,161.,T)));I=B*A;x,y,z=k.see(s.H[0]);ok=z>2;q=np.zeros((s.h,s.w,3));splat(q,x[ok],y[ok],(s.H[1]*((k.f/np.maximum(z,1))**2)[:,None])[ok],.5);return I+q.astype(np.float32)
    def light(s,T):
        """linear light in the units of still 08"""
        c=camera(T,s.w,s.h);c0,c1=camera(T-1/144.,s.w,s.h),camera(T+1/144.,s.w,s.h);I=np.zeros((s.h,s.w,3),np.float32);r=np.linalg.norm(c.eye);lr=math.log10(r);x,y,_=c.see(np.zeros((1,3)))
        if T>130.6 and T<150.7:
            q,att=s.near(T,c,c0,c1);I+=q*eye(T)
        if T<139.4:
            import solar
            if s.S is None:s.S=solar.Solar()
            Sa,Th=s.S.saturn(c,line=float(sm(128.6,131.2,T)));shut=1-float(sm(1.2,4.6,lr));glare,xy=s.S.sun(c,shut);hid=cv2.GaussianBlur(Th,(0,0),.7)[int(np.clip(xy[1],0,s.h-1)),int(np.clip(xy[0],0,s.w-1))];st=np.zeros_like(I);dim=1-float(sm(130.6,135.5,T))
            if dim>0:starfield(st,scaled(c,PC),at_pc=c.eye/PC,zero=-3.1,limit=10.5,s=.42,cap=.035);st=(st*10*(s.w/1920)**2+milkyway(c.rays())*.0009)*dim
            glow=glare*hid*shut**.35;tint=np.array([1,.715,.37])/np.array([1,.93,.80]);v=float(sm(2.,5.2,lr));glow*=(tint**v).astype(np.float32);I=(I+(s.S.gold(c)+st)*E7)*Th[...,None]+(glow+Sa+s.S.spark(c))*E7
        if T>133:I+=s.sun08(c)*float(sm(1.6,5.2,lr))
        if T>=145.0:
            L,A=s.galaxy(T,c,c0,c1);g=GAL(T);I=I*(1-float(sm(149.,150.7,T)))+L*g*att if T<150.7 else L
            if T>150.:
                b=float(sm(150.,154.5,T));I=I+s.behind(T,c,A)*b
        return I
    def picture(s,T,frame=0):return film.look(s.light(T),grain=.0035,frame=frame,**look(T))
def keys():
    """keys [i/n] [T T …]: worker i of n"""
    import near,time;os.makedirs(DUST,exist_ok=True);n=None;q=sys.argv[2:];i,m=[int(v) for v in q.pop(0).split('/')] if q and '/' in q[0] else (0,1)
    for T in ([float(v) for v in q] or KT[i::m]):
        f=keyfile(T)
        if os.path.exists(f):continue
        n=n or near.Near();t=time.process_time();c=keycam(T);z={}
        if BIG and T>137.4:k=n.key2(c);z=dict(I=k['I'].astype(np.float16),T=k['T'].astype(np.float16))
        else:k=n.key(c,n=190,fine=6);z=dict(I=k['I'].astype(np.float16))
        t_=f+f'.{os.getpid()}.tmp.npz';np.savez(t_,S=k['S'].astype(np.float16),D=k['D'].astype(np.float16 if BIG else np.float32),t0=k['t0'],t1=k['t1'],**z);os.replace(t_,f);print(T,'%.0f s'%(time.process_time()-t),flush=True)
if __name__=='__main__':
    import time,resource;a=sys.argv[1:]
    if a[0]=='keys':keys()
    elif a[0]=='film':
        r=[int(v) for v in a[1].split(':')];force='+force' in a;since=next((float(v[6:]) for v in a if v.startswith('since=')),0.);p=Painter(960);t=time.process_time();m=0
        for n in range(r[0],r[1],r[2] if len(r)>2 else 1):
            if n not in film.span('P5') or (film.have('P5',n) and not force and os.path.getmtime(film.path('P5',n))>=since):continue
            film.save('P5',n,p.picture(film.at(n),n));m+=1
        print(m,'frames, cpu each',(time.process_time()-t)/max(m,1),'memory',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,flush=True)
    elif a[0]=='test':
        w=int(a[1]);p=Painter(w);o=[]
        for v in a[3:]:
            t=time.process_time();T=float(v);i=p.picture(T);o.append(i);print(v,'cpu %.1f'%(time.process_time()-t),i.mean((0,1)).round(1),flush=True);cv2.imwrite(f'{a[2]}_{T:.2f}.png',i[...,::-1])
        cols=1 if len(o)<2 else 2 if w>=640 else 4;b=[cv2.putText(i.copy(),v,(6,16),0,.45,(255,255,255),1) for i,v in zip(o,a[3:])]
        while len(b)%cols:b.append(b[0]*0)
        cv2.imwrite(a[2]+'.jpg',np.vstack([np.hstack(b[i:i+cols]) for i in range(0,len(b),cols)])[...,::-1],[1,92]);print('memory',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
