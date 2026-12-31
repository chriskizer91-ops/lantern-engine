"""the galaxies that pass us between Andromeda and still 11, and the river of galaxies itself, for a camera anywhere on the road.
   Stream: photographs hung in space. three kinds: real near neighbours at their true places and sizes ; invented ones between 185 and 191 s ; the near ones of still 11 (parts/P7/near.py: same places, same pace)
   River: the far galaxies of still 11 (parts/P7/real11.py: same points, same light), with a camera that may still be turning"""
import os,sys,math,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');P7=ONE+'/parts/P7';sys.path[:0]=[p for p in(HERE,ONE,ONE+'/scenes/galaxies') if p not in sys.path];sys.path.append(P7)
import near as N7;import path;from path import cam,D11,V,HOME0,E11,far as road;from film import ss;from sky import see,see3,gas,dots,radec,LU32
R11=cam(193.9).R;F11=960/math.tan(math.radians(22.5));SH=.5/24;LU=LU32
def put(I,a,x,y,w,ang,mir,gain,dx=0.,dy=0.):
    """photograph a, w pixels wide, moving dx,dy while the shutter is open"""
    n=a.shape[0];k=w/n;a=a[:,::-1] if mir else a;a=cv2.GaussianBlur(a,(0,0),max(.01,.30/k)) if k<1 else a;t=np.radians(ang);m=int(np.ceil(w*1.05+abs(dx)+abs(dy)))+8;c,q=k*np.cos(t),k*np.sin(t);X0,Y0=int(np.floor(x-m/2)),int(np.floor(y-m/2));xa,ya,xb,yb=max(X0,0),max(Y0,0),min(X0+m,I.shape[1]),min(Y0+m,I.shape[0])
    if xb<=xa or yb<=ya:return
    cc=(n-1)/2;s=min(int(max(abs(dx),abs(dy))/1.5)+1,24);M=np.array([[c,-q,0],[q,c,0]])
    for j in range(s):o=(j+.5)/s-.5;M[:,2]=[x+dx*o-xa-.5-(c-q)*cc,y+dy*o-ya-.5-(q+c)*cc];I[ya:yb,xa:xb]+=cv2.warpAffine(a,M,(xb-xa,yb-ya),flags=cv2.INTER_LINEAR)*np.float32(gain/s)
def pyramid(a):
    L=[a]
    while L[-1].shape[0]>12:b=cv2.GaussianBlur(L[-1],(0,0),.7);L.append(cv2.resize(b,(b.shape[0]//2,)*2,interpolation=cv2.INTER_AREA))
    return L
def shape(a):
    """how blue, how flat, how large in its picture is a photograph"""
    l=np.maximum(a@LU,0);n=len(l);y,x=np.mgrid[:n,:n]-(n-1)/2;w=np.minimum(l,np.percentile(l,99));s=w.sum();e=np.linalg.eigvalsh(np.array([[(w*x*x).sum(),(w*x*y).sum()],[(w*x*y).sum(),(w*y*y).sum()]])/s);m=(a*w[...,None]).sum((0,1));return m[2]/m[0],math.sqrt(max(e[0],.1)/e[1]),math.sqrt(e[1])/n
SHOW=[(185.15,(-.34,.07),19,200,.8,20),(185.95,(.37,-.07),8,270,.8,0),(186.7,(-.29,-.14),4,190,.75,30),(187.35,(.31,.13),16,240,.8,-20),(188.05,(-.40,.09),14,300,.7,0),(188.65,(.25,-.15),9,190,.8,10),(189.2,(-.24,.15),17,170,.75,0),(189.75,(.42,.10),22,230,.75,60),(190.2,(-.36,-.10),0,200,.75,-10)]
class Stream:
    def __init__(s,n=90,seed=12):
        s.N=N7.Near(1.);s.pyr=s.N.pyr;ax=R11;m31=V['m31'];it=[]
        for i in range(len(s.N.z)):                                              # the near ones of still 11
            x,y,w,ang,mir,g=s.N.rows[i];z=s.N.ze[i]*1000;it.append((E11+ax[2]*z+ax[0]*(x-960)/F11*z+ax[1]*(402-y)/F11*z,w/F11*z,i,ang,mir,g,0))
        q=np.array([shape(p[min(1,len(p)-1)]) for p in s.pyr]);s.q=q;r=np.random.default_rng(seed);big=np.array([p[0].shape[0] for p in s.pyr])
        # the ones that pass us before that, invented places, real photographs: T when it passes, how far to the side and up (share of the distance), which one, how wide (pixels)
        import pics;t=pics.table();n0=len(s.pyr);s.pyr=s.pyr+[pyramid(a) for a in t['A']];full=lambda k,v:v*512/(4.7*t['size'][k])
        good=[0,1,3,4,5,6,7,8,9,10,11,13,14,16,17,18,19,20,21,22,23,25];late=[]
        def one(T,v,k,wide,g=.75,ang=0.,mir=False):D=road(T)/1.9;it.append((HOME0+path.u11*D+(ax[0]*v[0]+ax[1]*v[1])*D,full(k,wide)/F11*D,n0+k,ang,mir,g,1));late.append((T,*v,wide))
        for q in SHOW:one(*q)
        T=184.4+6.2*((np.arange(n)+r.random(n))/n)**.62
        for T_ in T:
            wide=float(np.clip(30*r.lognormal(0,.5),12,95))
            for _ in range(400):
                a=r.uniform(0,2*np.pi);h=r.uniform(.17,.62);v=(math.cos(a)*h,math.sin(a)*h*.6)
                if np.hypot(*v)>.16 and all(np.hypot((v[0]-q[1])*(1 if abs(T_-q[0])<.8 else 3),(v[1]-q[2])*(1 if abs(T_-q[0])<.8 else 3))>(q[3]+wide)*.75/2600+.03 for q in late if abs(T_-q[0])<1.6):break
            one(T_,v,int(r.choice(good)),wide,r.uniform(.5,.8),r.uniform(0,360),r.random()<.5)
        # M33, the third galaxy of our group, at its true place and true size (18 kpc). the photograph is another galaxy of the same kind and tilt
        P3=radec(23.462,30.66,850.);it.append((P3,18.*512/(4.7*t['size'][13]),n0+13,60.,False,.7,2))
        s.it=it;s.P=np.array([i[0] for i in it]);s.w=np.array([i[1] for i in it]);s.k=np.array([i[2] for i in it]);s.a=np.array([i[3] for i in it]);s.m=np.array([bool(i[4]) for i in it]);s.g=np.array([i[5] for i in it]);s.kind=np.array([i[6] for i in it])
    def add(s,P,w,k,a,m,g,kind=2):
        for n,v in dict(P=P,w=w,k=k,a=a,m=m,g=g,kind=np.full(len(w),kind)).items():setattr(s,n,np.concatenate([getattr(s,n),v]))
    def light(s,T,c=None):
        c=c or cam(T);a,b=cam(T-SH/2),cam(T+SH/2);I=np.zeros((c.h,c.w,3),np.float32);x,y,z=see(c,s.P);xa,ya,_=see(a,s.P);xb,yb,_=see(b,s.P);w=s.w/np.maximum(z,1e-9)*c.f;e=c.R@R11[0];dt=math.degrees(math.atan2(-e[1],e[0]))
        g=s.g*np.where(s.kind==1,1.35*np.clip((w-3)/8,0,1)*(1-float(ss(190.3,193.,T))),1.);ok=(z>0)&(w>1.2)&(w<3000)&(np.abs(x-c.w/2)<c.w/2+w)&(np.abs(y-c.h/2)<c.h/2+w)&(g>.002);s.seen=int(ok.sum())
        for i in np.where(ok)[0][np.argsort(-z[ok])]:
            L=s.pyr[s.k[i]];l=0
            while l<len(L)-1 and L[l+1].shape[0]>=1.6*w[i]:l+=1
            put(I,L[l],x[i],y[i],w[i],s.a[i]+dt,s.m[i],g[i],*np.clip(np.nan_to_num([xb[i]-xa[i],yb[i]-ya[i]]),-160,160))
        N=I*.4;return np.maximum(N+.7*(N-cv2.GaussianBlur(N,(0,0),1.6)),0)
class River:
    def __init__(s):
        z=np.load(N7.CACHE+'/real.npz');s.t={k:z[k] for k in z.files};s.n=np.load(N7.CACHE+'/real_n.npy',allow_pickle=True).item();s.half=np.random.default_rng(4).random(len(s.t['BP']))<.5
        y,x=np.mgrid[:804,:1920].astype(np.float32);r=np.hypot(x+.5-960,(y+.5-402)*1.2)/960;s.dim=(1-.35*np.clip(r-.3,0,1)**1.3)[...,None].clip(.2,1).astype(np.float32)
    def light(s,T,wA=1.,wB=1.,c=None):
        """wA: the single bright galaxies. wB: the soft light of the many faint ones, the river's glow, the clusters, the violet"""
        c=c or cam(T);t=s.t;e=R11@c.eye/1000.;M=c.R@R11.T;ca,cb=cam(T-SH/2),cam(T+SH/2);new=lambda:np.zeros((804,1920,3),np.float32)
        def at(k,c=c):q=(t[k]-(R11@c.eye/1000.))@(c.R@R11.T).T;z=q[:,2];f=c.f/np.where(z>1.,z,np.nan);return 960+q[:,0]*f,402-q[:,1]*f,z
        x,y,z=at('AP');m=np.isfinite(x)&(np.abs(x-960)<1000)&(np.abs(y-402)<440);xa,ya,_=at('AP',ca);xb,yb,_=at('AP',cb);mv=np.nan_to_num(np.stack([xb-xa,yb-ya],1)[m]);I=dots(new(),x[m],y[m],np.maximum(t['As'][m],.4),t['Ac'][m],mv)*np.float32(.22/s.n['A']*wA)
        if wB<=0:return I
        N=lambda a:(np.array(a)/(np.array(a)@LU)).astype(np.float32);x,y,z=at('BP');m=np.isfinite(x)&(np.abs(x-960)<1000)&(np.abs(y-402)<440);B=new()
        for h,sg in((s.half,1.2),(~s.half,3.5)):k=m&h;B+=cv2.GaussianBlur(dots(new(),x[k],y[k],.55,t['Bc'][k]),(0,0),max(sg**2-.3,.05)**.5)
        B/=np.float32(s.n['B']);B=B*np.maximum(B@LU,0)[...,None]**.5;x,y,z=at('SP');m=np.isfinite(x)&(np.abs(x-960)<1000)&(np.abs(y-402)<440);S=cv2.GaussianBlur(dots(new(),x[m],y[m],.55,t['Sc'][m]),(0,0),4.)/np.float32(s.n['S']);S=.68*S+.32*cv2.GaussianBlur(S,(0,0),12);S=S*np.maximum(S@LU,1e-9)[...,None]**np.float32(-.18)
        x,y,z=at('CP');m=np.isfinite(x)&(np.abs(x-960)<1100)&(np.abs(y-402)<540);C=new();R=t['CR'][m]*c.f/z[m]
        for sg,wt in((.035,.07),(.13,.38),(.42,.55)):dots(C,x[m],y[m],np.clip(sg*R,.6,60),t['Cc'][m]*np.float32(wt))
        # the violet gas, at half size. what is close to the lens fades: up there it would be single specks
        V=(np.array([.17,.10,.95]),np.array([.34,.16,.85]),np.array([.80,.34,.52]),np.array([1.,.56,.17]));K=[0,V[0]*.05,V[0]*.7,V[1],(.6*V[1]+.4*V[2])*.6,(.5*V[2]+.5*V[3])*.15];G=np.zeros((402,960,3),np.float32)
        for zone,more in(((62.,105.),0.),((30.,62.,62.,105.),2.6),((9.,30.,30.,62.),6.)):          # the nearer, the softer
            q=gas(t['GX'],t['GB'],e,M,c.f/2,960,402,*zone)
            if more:q=q*np.float32(.6)
            for b in range(1,6):
                J=cv2.GaussianBlur(q[...,b],(0,0),max(math.hypot([0,4.5,2.8,1.7,1.2,1.0,1.0][b]*1.33*.5,more),.3))[...,None]*(K[b]*(.3*math.exp(1.1*b))**.4).astype(np.float32)
                G+=J
        G=cv2.resize(G,(1920,804),interpolation=cv2.INTER_CUBIC)
        s.last=dict(A=I,B=B*N([1.,.86,.62])*.12,S=S*N([1.,.78,.46])*.155,T=np.maximum(G,0)/np.float32(s.n['T'])*.0345,C=C/np.float32(s.n['C'])*.06);return I+np.float32(wB)*(s.last['B']+s.last['S']+s.last['T']+s.last['C'])
def toe(I,k=.012):t=I.mean(-1,keepdims=True);return I*t/(t+k)
def over(I,N,k=1.):
    """N laid over I. k=1: as river11.py and part 7 do it. k=0: a faint galaxy does not darken what shines brighter behind it"""
    l=np.clip(N.max(-1,keepdims=True)/.05,0,1)
    if k<1:b=I.max(-1,keepdims=True);n=N.max(-1,keepdims=True);l=l*(k+(1-k)*n/(n+b+1e-6))
    return I*(1-.75*l)+N
