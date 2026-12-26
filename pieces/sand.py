"""THE SINGING PLATE.  Ernst Chladni, 1787: strew sand on a metal plate and make it sound.  The sand flees from where the plate swings
and comes to rest where it stands still, so every note draws its own figure.  Nothing here is drawn by hand: the plate is held in the
middle and answers each key as a real one does, with the standing waves whose own pitch lies nearest.

   a key sounding          its own figure.  higher keys: finer figures.  a chord: the waves add up to one figure that no single note has
   a new note              the old figure dissolves, the grains run, the new one gathers
   how loud                how hard the grains are shaken.  silence: they lie still, and the last note stays written there
   deep drums, strokes     throw the sand up; it hops, catches the light, falls
   cymbals, brightness     single faces of quartz flash
   which note              a breath of its colour in the light on the metal, where the plate is swinging
   the story               first single grains, rolling; then further and further away; at the biggest moment exactly from above, whole

wishes (--set name=value):
   plate=square      or round (a bell-like plate, bowed at the rim: rays and rings)
   grains=800000     how many
   view=story        or above (always the whole plate from above) or near (always close, wandering)
   metal=blued       or brass, or steel
   colour=1          how much of the notes' colour is in the light; 0 none
   fine=1            1.5: finer figures for every key; .7: simpler ones"""
import os
from kit import *
C_=fast('sand');C_.threads(int(os.environ.get('LANTERN_THREADS','1')))
G=384;M=1024;LO,HI=28,100;GRAV=6.;Q=16
METAL=dict(blued=('#2f4358',.085),brass=('#8a6a3a',.04),steel=('#6d7276',.04))          # colour, how brightly it mirrors
class Sand(Remembers):
    name='sand';plain='sand on a singing metal plate: every note draws its own figure, every drum throws it up'
    eye=dict(ex=1.,bloom=.07,toe=.010,vig=.30,grain=.008);every=120
    def begin(s):
        h=s.how;s.N=int(h.get('grains',800000));s.Rg=.00100*math.sqrt(900000/s.N);s.round=float(h.get('plate','square')=='round');s.waves(float(h.get('fine',1)))
        # drums that throw: second, speed upwards, how many grains it catches
        q=[(t,v,1.) for t,v in s.H.hits['low']]+[(t,v*.8,.7) for t,v in s.H.hits['snap']];q.sort();o=[]
        for t,v,w in q:
            if o and t-o[-1][0]<.05:o[-1][1]=max(o[-1][1],v*w)
            else:o.append([t,v*w])
        s.path=s.camera();s.tx=s.brushed();wide=s.wide=lambda t:ss(.06,.40,s.looking(t)[1])                          # so close that single grains fill the picture, a few of them say enough
        s.throw=f32([(t,.95*min(v,1.2)**.8*mix(.62,1,wide(t)),min(.10+.62*v,.80)*mix(.30,1,wide(t))) for t,v in o if v>.25] or np.zeros((1,3))-9)
    # ── the plate
    def waves(s,fine):
        """for every key: how strongly it wakes each of the plate's own standing waves"""
        s.x=(np.arange(G)+.5)/G*2-1
        def wake(w,own):
            """a plate struck at pitch w moves in all its own waves, most in those that are nearest"""
            d=(w-own)/w;return np.where(np.abs(d)<1.2,np.exp(-(d/.35)**2)/(d+np.copysign(.05,d)),0)
        w=2.8*fine*2**(np.arange(HI-LO+1)/12)
        if s.round:                                      # five rays or ten or fifteen, and rings: whatever is added to whatever, it stays a rose
            from scipy.special import jv,jnp_zeros
            X,Y=np.meshgrid(s.x,s.x);r=np.minimum(np.hypot(X,Y),1);a=np.arctan2(X,Y);rr=np.linspace(0,1,4000);ms=[(m,z) for m in(0,5,10,15) for z in jnp_zeros(m,10) if z<44];s.B=np.empty((len(ms),G,G),np.float32)
            for i,(m,z) in enumerate(ms):j=jv(m,z*rr);s.B[i]=np.interp(r,rr,j/np.sqrt((j*j*rr).mean()*(1 if m else 2)))*np.cos(m*a)
            own=np.array([(z/math.pi)**2*1.15 for m,z in ms]);s.K=np.stack([wake(q,own)*np.array([.55 if m==0 else (-1)**i for i,(m,z) in enumerate(ms)]) for q in w]);s.K/=np.sqrt((s.K**2).sum(1,keepdims=True));return
        s.C=np.cos(np.arange(Q)[:,None]*math.pi*s.x[None]);a=np.arange(Q);own=a[:,None]**2+a[None]**2+0.;own[0,0]=1e9
        s.K=np.stack([wake(q,own)*(-1.)**(a[:,None]+a) for q in w]);s.K/=np.sqrt((s.K**2).sum((1,2),keepdims=True))
    def swing(s,c):
        """how far each point of the plate swings, for these keys"""
        if s.round:return np.tensordot(f32(c@s.K),s.B,1)
        return f32(s.C.T@np.tensordot(c,s.K,1)@s.C)
    # ── the sand
    def strewn(s):
        """thrown on by hand: thick here, thin there"""
        return np.exp(2.6*np.maximum(clouds(1024,1024,7.,(s.seed*3.7,1.),octaves=6,gain=.66),-1.))
    def first(s):
        """where to begin: on a line of the first figure to come, where there is hardly any sand yet"""
        q=dict(c=max((np.maximum(s.H.keys(s.a+t)[LO:HI+1],0)**1.5 for t in np.linspace(.3,min(3.,.25*(s.b-s.a)),12)),key=lambda c:c.sum()));F,_=s.field(q);g=s.strewn();g=cv2.resize(cv2.GaussianBlur(g/g.mean(),(0,0),16),(G,G),interpolation=cv2.INTER_AREA);X,Y=np.meshgrid(s.x,s.x);r=np.hypot(X,Y);d=np.abs(F[...,3]);c=np.abs(g-.30)+d*14+np.maximum(r-.62,0)*9+np.maximum(.2-r,0)*3;i=int(np.argmin(c));return float(X.flat[i]),float(Y.flat[i])
    def start(s):
        r=s.R=np.random.default_rng(s.seed);n=s.N;m2=1024;g=s.strewn().ravel();k=np.sort(np.searchsorted(np.cumsum(g)/g.sum(),r.random(n)));p=(np.stack([k%m2,k//m2],1)+r.random((n,2)))/m2   # strewn by hand: thick here, thin there
        if s.round:q=np.sqrt(r.random(n));a=np.sort(r.random(n))*TAU;p=np.stack([.5+.497*q*np.cos(a),.5+.497*q*np.sin(a)],1)
        return dict(p=(np.clip(p,.001,.999)*65535).astype(np.uint16),j=np.zeros(n,np.uint16),c=np.zeros(HI-LO+1,np.float32),e=np.zeros(HI-LO+1,np.float32),v=np.zeros(2,np.float32))
    def field(s,q):
        """where to run to, from everywhere on the plate"""
        k=q['c'].tobytes()
        if getattr(s,'_k',0)==k:return s._f
        W=s.swing(q['c'].astype(float)+1e-9*(np.arange(HI-LO+1)==20));F=np.empty((G,G,4),np.float32);o=np.array([s.N*4.9e-9*(s.Rg/.001)**3,0,0],np.float32);C_.field(P(W),G,P(F),P(o));s._k,s._f=k,(F,o);return F,o
    def step(s,q,T,dt):
        v=s.H.keys(T)[LO:HI+1].astype(float);t=v**1.5*(.35+.65*v/(v.max()+1e-6));tk,tv=s.H.tune(T);t*=1+.8*tv*np.exp(-.5*((np.arange(LO,HI+1)-tk)/.6)**2)
        pw=ss(.45,.95,s.H.power(T))*.55;t[12:]+=pw*t[:-12].copy();c,e=q['c'],q['e'];U=s.field(q)[0][...,3].copy()
        w=.05*mix(2.6,1.,s.wide(T));e+=(t-e)*np.where(t>e,1-math.exp(-dt/w),1-math.exp(-dt/w/2.8));c+=(e-c)*(1-math.exp(-dt/w))                    # the figure sets off softly and arrives softly.  close by, where a ridge fills the picture, it takes its time: a trill must not shake it
        a=float(np.sqrt((v*v).sum()));a=min(a/.5,1.)**.6*(.55+.6*min(s.H.loud(T),1.));q['v'][0]+=(a-q['v'][0])*(1-math.exp(-dt/.06));act=float(q['v'][0]);act=act if act>.02 else 0.
        F,o=s.field(q);h=s.throw;i0,i1=np.searchsorted(h[:,0],[T-dt,T],side='right');lam=1/max(float(o[2]),1.);k=mix(.72,1,s.wide(T))
        p=f32([dt,act,float(o[0]),7.5*k,1.86*lam*mix(.8,1,s.wide(T)),GRAV,(15*lam+.15)*k,s.round,1.8,.05,.55,.26]);D=np.empty((128,128,4),np.float32);C_.slope(s.N,P(q['p']),128,F_(4.9e-9*(s.Rg/.001)**3/(2/128)**2),P(D));C_.step(s.N,P(q['p']),P(q['j']),P(F),P(U),G,P(D),128,round((T-s.a)*FPS),ct.c_uint32(s.seed*7919),P(p),int(i0),int(i1),P(h),F_(T))
    # ── where we look from.  every row: second, half the width we see, how steep, turned how far, looking where
    def camera(s):
        a,b=s.a,s.b;B=min(max(s.H.biggest(),a+.12*(b-a)),b-.12*(b-a));bar=s.H.one*s.H.M['meter'];r=np.random.default_rng(s.seed+5);v=s.how.get('view','story');low=27. if s.W>=s.H_ else 36.
        spot=lambda k:((.30+.25*r.random())*math.cos(k*2.4+.6),(.30+.25*r.random())*math.sin(k*2.4+.6));K_=[]
        if v=='above':return np.array([[a,1.07,90,0,0,0],[b,1.07,90,0,0,0]],float)
        hold=min(2.2*bar,.22*(b-B));n=max(int(round((B-a)/(5*bar))),2);p=s.first();w0=float(np.interp(B-a,[4,10],[.062,.045]));K_+=[[a-1,w0,low,-24,*p],[a,w0,low,-24,*p],[a+min(.10*(B-a),bar),w0*1.05,low,-24,*p]]
        for i in range(1,n):
            u=i/n;w=.17*(1.0/.17)**((u-.5/n)**1.3) if n>2 else .27;w*=(1 if i%2 or n<=2 else .62);p=spot(i) if n>2 else (p[0]*.55,p[1]*.55);K_.append([a+(B-a)*(u if n>2 else .56),w,low+(62-low)*u**1.5*(.8 if n>2 else .5),(-1)**i*(26*(1-u))+0,*p])
        if v!='near':K_+=[[B,1.075,90,0,0,0],[B+hold,1.045,90,0,0,0]]
        n=max(int(round((b-B-hold)/(5*bar))),2)
        for i in range(1,n):u=i/n;p=spot(i+7);w=(.36 if i%2 else .62)*(1+.35*u);K_.append([B+hold+(b-B-hold)*(u if n>2 else .55),w,low+(6 if i%2 else 20)+6*u,(-1)**i*24,p[0]*.8,p[1]*.8])
        K_.append([b,1.0,60,-8,0,-.02]);K_=np.array(K_,float)
        if v=='near':K_[:,1]=np.clip(K_[:,1],0,.26);K_[:,2]=np.minimum(K_[:,2],46);K_[-1,4:]=.2
        return K_
    def looking(s,T):
        from scipy.interpolate import PchipInterpolator as I
        if not hasattr(s,'_p'):k=s.path.copy();k[:,1]=np.log(k[:,1]);s._p=I(k[:,0],k[:,1:],axis=0)
        w,e,z,x,y=s._p(min(max(T,s.a),s.b));w=math.exp(w);e=math.radians(e);z=math.radians(z);t=math.tan(math.radians(13.5));d=w/t;foc=s.u/t
        r=np.array([math.cos(z),math.sin(z),0]);g=np.array([-math.sin(z),math.cos(z),0]);f=g*math.cos(e)-np.array([0,0,math.sin(e)]);u=g*math.sin(e)+np.array([0,0,math.cos(e)]);return f32(np.r_[np.array([x,y,0])-f*d,r,u,f,foc,s.cx,s.cy]),w,e,z,d
    def brushed(s):
        """the marks of brushing, one tile that repeats"""
        r=np.random.default_rng(5);t=r.standard_normal((1024,1024));f=np.fft.fftfreq(1024)*1024;t=np.real(np.fft.ifft2(np.fft.fft2(t)*np.exp(-(f[None]/3.)**2)*np.exp(-(f[:,None]/330.)**2)*(1-np.exp(-(f[:,None]/16.)**2))));return f32(t/t.std())
    # ── the light
    def draw(s,q,T):
        W,Hh=s.W,s.H_;H=s.H;Tn=s.a+round((T-s.a)*FPS)/FPS;cam,w,e,z,d=s.looking(T);F,o=s.field(q);h=s.throw;act=float(q['v'][0]);far=H.far(T);R=s.Rg
        end=ss(.90,1.,far);el=math.radians(mix(16.5,9.,end)+3*math.cos(TAU*far*1.0)+7*(1-ss(.05,.5,w)));near=1-ss(.05,.5,w);az=z+math.radians(mix(-31+8*math.sin(TAU*far*1.3+.5),14,near));lx,ly=math.cos(az),math.sin(az);dim=mix(1.,.30,end)*mix(1.,.72,near)*mix(.7,1.,ss(0,min(.12,1.5/max(s.b-s.a,1)),far))
        key=np.array([1.50,1.20,.84])*dim*(1+.10*H.swell('low',T,.35,.5));fill=np.array([.060,.085,.135])*mix(1,.5,end)
        c=np.zeros(12);np.add.at(c,(np.arange(LO,HI+1))%12,q['c']**1.5);c/=c.sum()+1e-6;col=c@NOTE;col=col/(col.max()+1e-6);col=mix(np.full(3,.6),col,.55);tint=col*.017*act*float(s.how.get('colour',1))*dim
        hx=np.empty((M,M),np.float32);C_.heap(s.N,P(q['p']),P(q['j']),ct.c_uint32(s.seed*7919),M,F_(4.9e-9*(R/.001)**3/(2/M)**2),P(h),F_(Tn),F_(GRAV),2,P(hx))
        B=np.empty((Hh,W,8),np.float32);Z=np.empty((Hh,W),np.float32);A=np.empty((Hh,W,4),np.float32);S=np.empty((Hh,W),np.float32);open_=.020*d*mix(1.,.25,ss(.3,1.,w))
        p=f32([act,GRAV,Tn,open_*cam[12]/d,d,lx,ly,math.tan(el),.25+1.3*H.high(T,.15),7*R,1+1.6*H.high(T,.15),*key,*fill])
        C_.stones(s.N,P(q['p']),P(q['j']),ct.c_uint32(s.seed*7919),P(F),G,P(hx),M,P(cam),W,Hh,F_(R),P(p),P(h),P(B),P(Z),P(A),P(S))
        m,k=METAL[s.how.get('metal','blued')];steel=rgb(m)
        p=f32([lx,ly,math.sin(el),math.cos(el),R,s.round,0,.10,*key,*fill,*tint,-.075+.22*math.sin(z)+.05*math.sin(TAU*far*.8+2),.22,float(k)*14*mix(1,.4,end)*dim,*steel,1.,1.5])
        L=np.empty((Hh,W,3),np.float32);C_.shade(W,Hh,P(cam),P(B),P(S),P(hx),M,P(F),G,P(s.tx),P(p),P(L))
        v=(s.cy-np.arange(Hh)-.5)/cam[12];dz=cam[11]+v*cam[8];t=np.where(dz<-1e-4,-cam[2]/np.minimum(dz,-1e-4),1e4);sig=f32(np.minimum(open_*cam[12]/d*np.abs(t-d)/t*.55,.05*s.u));C_.lens(W,Hh,P(sig),P(A),P(L));C_.drag(W,Hh,P(cam),P(s.looking(T-.0085)[0]),P(s.looking(T+.0085)[0]),P(L));return L
PIECE=Sand
