"""still water: black water at night, a mirror, perfectly still until the music.

every note is a drop.  you see it fall, and it arrives exactly when the note does.
   left … right      low … high key, across the song's own range
   ring              high keys: small quick rings, low keys: wide slow ones.  short ripples run ahead of long ones, rings pass through each other
   near … far        the tune falls in the middle, where the moon lies in the water; the chords fall softly farther out; loud is nearer
   deep bass         a long swell under everything: the whole surface breathes
   how high the rings are, how long they live     loudness, and how strong this stretch of the song is.  as the piece grows, loud notes also splash
                     (small drops, each with its own small ring) and rings come back from the banks on either side, so that they begin to weave
the story: at first the moon is too high to be seen in still water, only the rings can catch it.  it sinks, the eye lifts, the moon breaks into the picture in pieces;
at the biggest moment the rings weave the whole surface; then the water calms and the moon is whole again.  (if the biggest moment is almost at the end,
the weave comes a little before it, so that there is time for the calm.)  dense music gets shorter, lower rings, so that single notes can still be seen.

wishes:  above='night'   what the water reflects: the night sky, or the name of another piece ('window', 'ink' …), which then stands on the horizon:
                         first only its mirror image is seen, at the end both
         above_how={}    wishes for that piece
         moon=None       where the moon ends up, -1 left … 1 right.  None: where the tune is
         size=1.         of the moon
         cloud=1.        how much thin cloud
         rings=1.        how high the rings are          life=1.   how long they live
         swell=1.        how much the bass breathes
         drops=1.        how bright the falling drops are (0: only the rings)
         calm=1.         how still it is at the end (0: the rings go on as they are)"""
from kit import *
class Sky(ct.Structure):
    _fields_=[('nu',I_),('nv',I_),('nl',I_),('soft',ct.c_void_p*8),('u0',F_),('du',F_),('dv',F_),('ns',I_),('nsl',I_),('shore',ct.c_void_p),('su0',F_),('sdu',F_),('sc',ct.c_void_p),('mu',F_),('mv',F_),('mr',F_),('mc',ct.c_void_p),('chord',ct.c_void_p),('mtex',ct.c_void_p),('nw',I_),('lamps',ct.c_void_p),('pw',I_),('ph',I_),('pl',I_),('pic',ct.c_void_p),('poff',ct.c_void_p),('pf',F_),('pcx',F_)]
def moon_face():
    """the moon as it is: bright highlands, the dark seas where they really are, a few rayed craters.  128 x 128 and four softer ones"""
    n=128;x,y=np.meshgrid((np.arange(n)+.5)/n*2-1,(np.arange(n)+.5)/n*2-1);z=clouds(n,n,7,at=(3.,8.),octaves=5,gain=.6);X=x+.07*clouds(n,n,5,at=(1.,4.),octaves=4);Y=y+.07*clouds(n,n,5,at=(9.,2.),octaves=4);d=np.zeros((n,n))
    for a,b,r,q,k in((-.28,.52,.27,.25,1.),(.26,.42,.18,.17,1.),(.40,.16,.22,.18,1.),(.64,.27,.09,.11,.9),(.63,-.06,.12,.17,.75),(.43,-.24,.10,.10,.7),(-.64,.18,.20,.36,.9),(-.38,.04,.27,.22,.75),(-.20,-.28,.21,.17,.7),(-.52,-.38,.12,.11,.85),(.0,.72,.34,.05,.45),(.03,.20,.12,.10,.6)):
        d=d+k*np.exp(-(((X-a)/r)**2+((Y-b)/q)**2)**1.6*.75)
    d=1-np.exp(-1.7*d);t=1.0-.60*d*(1+.22*z)+.09*z
    for a,b,r in((-.12,-.68,.045),(-.32,.16,.03),(-.60,.12,.016),(.05,-.45,.014)):e=np.hypot(x-a,y-b);w=np.arctan2(y-b,x-a);t+=.22*np.exp(-(e/r)**2)+.07*np.exp(-e/(r*7))*(1+.8*np.sin(w*11+3*np.sin(w*3)))
    t*=.80+.20*np.sqrt(np.clip(1-x*x-y*y,0,1));I=[np.clip(t,.1,1.3)**1.7]
    for k in range(4):I.append(cv2.GaussianBlur(I[0],(0,0),1.4*2**k))
    return f32(np.stack(I))
def slices():
    """half the height of the moon's disc at each place across it, for an eye that blurs sideways: 32 blurs x 256 places.  only what is inside the disc is averaged; how much is inside, water.c knows"""
    o=np.zeros((32,256),np.float32);x=np.linspace(-1,1,1201);c=np.sqrt(np.clip(1-x*x,0,1));step=lambda v:1/(1+np.exp(np.clip(-1.702*v,-60,60)))
    for i in range(32):
        s=max(6*(i/31)**2,.004);v=np.arange(256)/255*(1+3*s);o[i]=(c[:,None]*np.exp(-.5*((x[:,None]-v)/s)**2)).sum(0)*(x[1]-x[0])/(s*math.sqrt(TAU))/np.maximum(step((1-v)/s)-step((-1-v)/s),1e-3)
    return o
class Water(Piece):
    name='water';plain='every note is a drop into black water, and the rings break the moon into light'
    eye=dict(ex=1.25,bloom=.16,toe=.006,vig=.30,grain=.010)
    def begin(s):
        s.C=fast('water');s.C.threads(int(os.environ.get('LANTERN_THREADS','1')));w=lambda k,d:s.how.get(k,d);H=s.H;s.f=3.2*s.u;s.half=s.cx/s.f;R=np.random.default_rng(s.seed)
        s.wish=dict(rings=float(w('rings',1.)),life=float(w('life',1.)),swell=float(w('swell',1.)),drops=float(w('drops',1.)),calm=float(w('calm',1.)),cloud=float(w('cloud',1.)),size=float(w('size',1.)))
        # the story hangs on the biggest moment.  if that is almost at the end, the calm still needs room: about five seconds, and the moon should hang still before the picture goes dark
        d=max(s.b-s.a,1e-3);s.top=min(max(H.far(H.biggest()),.35),.84);s.top=min(s.top,max(1-5/d,.45));s.end=1-max(min(1.6/d,.3*(1-s.top)),.08*(1-s.top))
        s.way=s.path();s.mx=0.;N=[n for n in H.notes if s.a-.02<=n[0]<s.b+1.];key=np.array([n[2] for n in N] or [48,72]);lo,hi=np.percentile(key,[2,98]);m=(lo+hi)/2;r=max((hi-lo)/2,10.);s.where=lambda k:min(max((k-m)/r,-1.12),1.12)
        s.D=s.drops(N,R);tune=[d['X'] for d in s.D if d['who']=='tune'];at=w('moon',None);s.mx=float(at) if at is not None else min(max(.62*float(np.median(tune) if tune else .3),-.40),.40)
        s.great(R);s.swells(N);s.night(R);s.other=None
        if w('above','night')!='night':
            s.ph=int(round(.62*s.H_));s.way=s.path(True);s.other=make(w('above','night'),H,s.W,s.ph,s.a,s.b,s.seed,**w('above_how',{}));s.off=np.zeros(64,np.int64);s.pic=np.empty(s.C.rip_size(s.W,s.ph,P(s.off)),np.float32)
    # ── the story
    def grown(s,T):return ss(-.08,1,s.H.far(T)/s.top)
    def stilled(s,T):return ss(s.top+.15*(1-s.top),s.end,s.H.far(T))
    def path(s,piece=False):
        """the way of the eye through the piece, as smooth curves: horizon (share of the height, from the top), height of the eye, the moon's height, how wide open the eye is"""
        from scipy.interpolate import PchipInterpolator as Way
        t=s.top;q=min(15/max(s.b-s.a,1e-3),.24*t);m=t+.3*(1-t);s.pace=Way([-1,0,q,t,m,2],[-1,0,.24*t,t,m,2])                               # however long the song, the moon does not stay out of sight for more than about a quarter of a minute
        left=ss(3,12,(1-t)*(s.b-s.a));tall=s.H_>s.W*1.2;f=[-.2,0,.5*t,t,s.end,1.3];hy=(-.11,-.10,-.05,.05,.37,.37) if tall else (-.31,-.30,-.22,-.03-.09*left,.335,.335);v0=s.H_*(1-hy[1])/s.f+.18;v1=s.H_*(.52-hy[3])/s.f
        if piece:hy=(.05,.05,.08,.16,.46,.46)                               # another piece stands there: first only its mirror image, at the end both
        return [Way(f,q) for q in(hy,(1.6,1.6,1.75,1.85,.95,.95),(v0+.05,v0,mix(v0,v1,.60),v1,.118,.118),(3.4,3.3,2.8,1.9,1.05,1.05) if piece else (6.6,6.5,4.9,2.4,1.05,1.05))]
    def eye_on(s,T):
        """horizon (pixels from the top), height of the eye, how far it has glided, the moon"""
        f=s.H.far(T);g=s.pace(f);hy,h,v=(float(w(g)) for w in s.way[:3]);return hy*s.H_,h,.035*(T-s.a),((s.mx-.22*np.sign(s.mx or 1)*(1-ss(0,1,f/s.top)))*s.half,v)
    def eye_at(s,T):
        if s.other is not None:e=s.other.eye_at(T);return {**s.eye,'toe':.006,**{k:e[k] for k in('sat','vig') if k in e},'ex':1.}
        return {**s.eye,'ex':float(s.way[3](s.pace(s.H.far(T)))),'bloom':mix(.26,.15,ss(s.top,1,s.H.far(T)))}
    # ── who falls where
    def drops(s,N,R):
        """every note, turned into a drop: where, how strong, how wide its rings are, how long they live"""
        o=[];i=0
        while i<len(N):
            j=i
            while j<len(N) and N[j][0]-N[i][0]<.06:j+=1
            G=sorted(N[i:j],key=lambda n:n[2]);t0=N[i][0];held=[n for n in N[max(i-12,0):i] if n[0]+n[1]>t0+.12]
            for k,(t,d,key,v) in enumerate(G):
                top=k==len(G)-1 and not any(n[2]>key and n[3]>.7*v for n in held) and (len(G)<3 or key-G[-2][2]>=5);who='bass' if key<50 and k==0 else 'tune' if top and key>=55 else 'chord'
                v=min(v,1.1)/.8;x=s.where(key);y={'tune':.56,'chord':.17+.13*(k%3),'bass':.42}[who]*mix(.72,1.,v)+.05*(R.random()-.5);hy,h,cam,_=s.eye_on(t);hy0=max(hy,0.);z=h*s.f/(hy0+(s.H_-hy0)*y-hy)
                p=min(max((key-36)/52,0.),1.);lam=.80*(.155/.80)**p*(z/4.2)**.6;speed=mix(.62,.80,p);k0=TAU/lam;w0=speed*k0/1.5;g=s.grown(t);still=s.stilled(t)
                crowd=len([n for n in N[max(i-40,0):i+40] if abs(n[0]-t)<2.]);thin=(1+max(crowd-10,0)/10)**-.5;thin=thin**dict(tune=.35,chord=.95,bass=.7)[who];L_=(1+max(crowd-14,0)/14)**-.6
                A=dict(tune=.25,chord=.19,bass=.26)[who]*v**1.3*mix(.62,1.6,g)*(1-.45*still*s.wish['calm'])*mix(.75,1.2,s.H.power(t))*thin*s.wish['rings'];L=mix(5.2,3.,p)*mix(.8,2.4,g)*(1-.5*still*s.wish['calm'])*s.wish['life']*L_
                x_=.80*x*s.half*z;o.append(dict(t=t,X=.80*x,x=x_,z=z+cam,A=A,L=L,k0=k0,w0=w0,crown=[(t+a,x_+r_*math.cos(b),r_*math.sin(b)) for a,b,r_ in ((.24+.34*R.random()**1.2,TAU*R.random(),.22+.75*R.random()) for _ in range(int(round(10*ss(.30,1.,g)*(1-still)*v*L_**2*(1. if who!='chord' else .45)))))],go=speed*2.6,least=.0015*(1+max(crowd-10,0)/7),bank=max(1.02*s.half*z,1.2),who=who,v=v,key=key))
            i=j
        return o
    def great(s,R):
        """the drop of the biggest moment itself.  in a real recording that is mostly a drum without a note, and nothing would fall there that is larger than the rest"""
        t=s.H.biggest();q=max([v for k in('low','snap') for a,v in s.H.hits[k] if abs(a-t)<.05] or [0.])
        if abs(s.H.far(t)-s.top)>.01 or q<.2:return
        hy,h,cam,m=s.eye_on(t);hy0=max(hy,0.);z=h*s.f/(hy0+(s.H_-hy0)*.56-hy);x=.8*m[0]*z;k0=TAU/(.52*(z/4.2)**.6);go=.80
        s.D.append(dict(t=t,X=x/s.half/z,x=x,z=z+cam,A=.55*mix(.5,1.,min(q,1.))*s.wish['rings'],L=8.*s.wish['life'],k0=k0,w0=go*k0/1.5,crown=[(t+a,x+r_*math.cos(b),r_*math.sin(b)) for a,b,r_ in ((.24+.34*R.random()**1.2,TAU*R.random(),.25+.9*R.random()) for _ in range(12))],go=go*2.6,least=.0015,bank=max(1.02*s.half*z,1.2),who='tune',v=1.3,key=48))
    def swells(s,N):
        """long waves: from every deep note, and from deep drums that have no note of their own"""
        q=[(d['t'],d['x'],d['z'],d['v']) for d in s.D if d['who']=='bass'];t=np.array([a[0] for a in q] or [-99.])
        for a,v in s.H.hits['low']:
            if s.a<=a<=s.b+.5 and v>=.35 and np.abs(t-a).min()>.25:q.append((a,0.,5.,.7*v))
        s.S=[]
        for a,x,z,v in sorted(q):n=sum(abs(b[0]-a)<2.5 for b in q);s.S.append((a,x,z,.040*v*mix(.6,1.2,s.H.power(a))*s.wish['swell']/math.sqrt(1+max(n-3,0)/2)))
    def rings(s,T):
        """what is alive now: every ring, its echo from the banks on either side once the surface has filled up, and the long swells"""
        o=[]
        for d in s.D:
            t=T-d['t'];n=t/d['L']
            if not 0<t<4.5*d['L']:continue
            A=d['A']*(1-math.exp(-t/.07))*(.8/(t+.8))**.85*(1-ss(3.,4.5,n));A*=ss(d['least'],4*d['least'],A)
            if A>1e-3:
                o.append((d['x'],d['z'],t+.02,A,d['k0'],d['w0'],n,0));e=.9*s.grown(d['t']);w=d['bank']
                if e>.05 and t*d['go']>w-abs(d['x']):o+=[(2*q*w-d['x'],d['z'],t+.02,A*e,d['k0'],d['w0'],n,0) for q in(-1,1)]
            for a,x,dz in d['crown']:
                t=T-a
                if 0<t<4:
                    A=.34*d['A']*(1-math.exp(-t/.05))*(.6/(t+.6))*(1-ss(2.4,4.,t));A*=ss(d['least'],4*d['least'],A)
                    if A>1e-3:o.append((x,d['z']+dz,t+.02,A,d['k0']*1.9+6,(d['k0']*1.9+6)*.85/1.5,t/1.5,0))
        for a,x,z,A in s.S:
            t=T-a
            if 0<t<16:o.append((x,z,t+.05,A*(1-math.exp(-(t/.9)**2))*math.exp(-t/5.5)*(1-ss(12,16,t)),2.0,2.35,.02,1))
        return f32(np.array(o or np.zeros((0,8))).reshape(-1,8))
    # ── the night
    def night(s,R):
        q=math.ceil(s.half*3.2*90+.42*3.2*90);s.nu=2*q;s.nv=416;s.du=1/(3.2*90);s.u0=-q*s.du;n=s.nv;s.lev=[]
        while n>=6 and len(s.lev)<7:s.lev.append(np.empty((n,s.nu,4),np.float32));n//=2
        s.chord=slices();s.face=moon_face();s.mc=rgb('#ffe6c4',3.4)
        s.sc=f32([rgb('#070b14'),rgb('#ffffff',1.),rgb('#010204'),rgb('#ffffff',.55)]);s.sky_c=f32([rgb('#04070f',.45),rgb('#2b4059',.80),rgb('#ffdcae',.55),rgb('#7a91b6',.24),rgb('#b9c3d6',.42)])
        # two outlines of a far shore: hills, and trees in front of them.  the same shore at every size
        du=1/(3.2*540);m=math.ceil((s.half+.5)/du);x=np.arange(-m,m)*du;nz=lambda f,o,oc,g=.5:s.wave(x,f,o,oc,g)
        hill=.017+.012*nz(2.6,3.1,4)+.010*np.exp(-((x-s.mx*s.half-.32)/.16)**2);tree=.0065+.0040*nz(5.,9.7,3)+.0022*np.abs(nz(70.,1.3,3,.6));dip=np.exp(-((x-s.mx*s.half)/.10)**2);tree=tree*(1-.62*dip);S=[]
        for h in(hill,tree):
            h=np.maximum(h,.0008).astype(np.float32);S.append(h)
            for _ in range(5):k=S[-1];k=np.pad(k,1,'edge');S.append((k[:-2]+2*k[1:-1]+k[2:])/4 if _<1 else cv2.GaussianBlur(S[-1][None],(0,0),2**(_-1)+.01)[0])
        s.shore=f32(np.stack(S));s.nsl=6;s.sx0=float(x[0]);s.sdu=du
        L=[];side=-np.sign(s.mx or 1)
        for g,n,wd in((side*.52,5,.10),(side*.86,2,.03),(-side*.80,2,.05)):
            for _ in range(n):L.append((g*s.half+(R.random()-.5)*2*wd,.0022+.0035*R.random(),.00062,*(rgb(['#ffb35c','#ff9a45','#ffc987'][int(R.integers(3))])*float(R.uniform(3,9)))))
        s.lamps=f32(L)
        # stars: many faint, few bright, thinner towards the horizon
        n=520;v=.03+1.0*R.random(n)**.8;x=(R.random(n)*2-1)*(s.half+.12);m=.05*(R.random(n)+.012)**-.62;m=np.minimum(m,1.2)*np.clip((v-.03)/.13,0,1);c=np.stack([rgb(['#cfdcff','#fff3e0','#ffe0bd','#dfe8ff'][k]) for k in R.integers(0,4,n)]);s.stars=np.c_[x,v,m[:,None]*c]
    @staticmethod
    def wave(x,f,o,oc,g):
        """a rough line, about -1..1: f lumps for each step sideways, oc finer and finer ones on top"""
        y=np.zeros_like(x);a=1.;t=0
        for k in range(oc):
            p=x*f*2**k+o*(k+1)*7.3;i=np.floor(p).astype(np.int64);u=p-i;u=u*u*(3-2*u);r=lambda j:(np.sin(j*127.1+o*311.7)*43758.5453)%1*2-1;y+=a*(r(i)*(1-u)+r(i+1)*u);t+=a;a*=g
        return y/t
    def sky(s,T,hy,moon):
        S=Sky();f=s.H.far(T);thin=s.wish['cloud']*mix(1.,.62,ss(.2,1,f))
        if s.other is None:
            full=ss(.45*s.top,s.top,f)*(1-ss(s.top,mix(s.top,s.end,.85),f));mk=mix(.5,1.,ss(0,s.top,f))+.6*full;c=s.sky_c.copy();c[3]*=1+2.1*full;c[4]*=1+1.4*full;s.C.soft(P(s.lev[0]),s.nu,s.nv,F_(s.u0),F_(s.du),F_(s.du),F_(moon[0]),F_(moon[1]),F_(mk),P(c),F_(thin),F_(3.7+.010*(T-s.a)+s.seed*1.7),F_(.012*(T-s.a)))
            for a,b in zip(s.lev,s.lev[1:]):s.C.halve(P(a),s.nu,a.shape[0],4,P(b))
        else:
            o=s.other;L=o.draw(o.reach(max(round((T-o.a)*FPS),0),keep=True),T) if o.memory else o.light(T);L=f32(L*o.eye_at(T).get('ex',1.));s.open=1+(float(s.way[3](s.pace(f)))-1)/(1+7*float(lum(L[::8,::8]).mean()));s.C.rip(P(L),s.W,s.ph,P(s.pic),P(s.off));S.pic=P(s.pic);S.poff=P(s.off)
        S.nu,S.nv,S.nl=s.nu,s.nv,len(s.lev);S.soft=(ct.c_void_p*8)(*[a.ctypes.data for a in s.lev]);S.u0,S.du,S.dv=s.u0,s.du,s.du;S.ns=s.shore.shape[1];S.nsl=s.nsl;S.shore=P(s.shore);S.su0=s.sx0;S.sdu=s.sdu;S.sc=P(s.sc);S.mu,S.mv=moon;S.mr=.115/3.2*s.wish['size'];s.shine=f32(s.mc*mix(1.8,1.,ss(s.top,mix(s.top,s.end,.7),f)));S.mc=P(s.shine);S.chord=P(s.chord);S.mtex=P(s.face);S.nw=len(s.lamps);S.lamps=P(s.lamps);S.pw,S.ph=s.W,getattr(s,'ph',0);S.pf=s.f;S.pcx=s.cx;return S
    # ── what falls
    G=5.2;V=5.6                                       # how it falls: from rest, faster and faster, V arms a second when it lands
    def fall(s,L,T,hy,h,cam,UV):
        """each drop on its way down, stretched by its own speed, and the same drop coming up in the mirror to meet it"""
        k=s.wish['drops']
        if k<=0:return
        rows=[];spots=[];u=s.u;c0=rgb('#ffeed8')
        for d in s.D:
            t=d['t']-T
            if t>1.05 or t<-.2:continue
            z=d['z']-cam
            if z<.4:continue
            q=s.f/z;x=s.cx+d['x']*q;b=k*mix(.5,1.,min(d['v'],1.2)/1.2)*(1.25 if d['who']=='tune' else .75)*(3.6/z)**.5;w=max(.0017*u*(3.6/z)**.6*(1.15 if d['who']!='chord' else 1.),.35)
            if t>0:
                y=lambda t:hy+(h-(s.V*t-.5*s.G*t*t))*q;t1=min(t+.030,s.V/s.G);y0,y1=y(t),y(t1);fade=1-ss(.6,1.05,t)
                if y0<-4:continue
                n=9;Y=np.linspace(y0,y1,n);e=(np.linspace(1,0,n)**1.6)[:,None]*c0*b*2.6*fade;X=np.full(n,x);rows.append((np.c_[X,Y],np.linspace(w,w*.3,n),e));spots.append((x,y0,w*1.25,*(e[0]*.9)))
                Y2=2*(hy+h*q)-Y;i=np.clip(Y2.astype(int),0,s.H_-1);j=min(max(int(x),0),s.W-1);g=UV[i,j];ok=(Y2>hy)&(Y2<s.H_);X2=np.full(n,x+(g[:,0].mean()-(x-s.cx)/s.f)*u*.3);F=(g[:,3]*ok*np.exp(-(g[:,2]/.05)**2-((g[:,0]-(x-s.cx)/s.f)/.06)**2))[:,None];rows.append((np.c_[X2,Y2],np.linspace(w,w*.3,n),e*F*1.3))
            else:
                t=-t;y=hy+h*q;spots.append((x,y,w*1.4*(1+t*6),*(c0*b*2.*(1-ss(0,.2,t))**3)))
        for xy,w,c in rows:curve(L,xy,w,c)
        dots(L,spots)
    def light(s,T):
        hy,h,cam,moon=s.eye_on(T);S=s.sky(T,hy,moon);R=s.rings(T);L=np.empty((s.H_,s.W,3),np.float32);UV=np.zeros((s.H_,s.W,4),np.float32)
        still=1-.95*s.stilled(T)*s.wish['calm'];body=f32(rgb('#0a1a26',.03));mist=f32([1.,1.,1.])
        s.C.water(P(L),s.W,s.H_,F_(s.f),F_(s.cx),F_(hy),F_(h),F_(cam),P(R),len(R),ct.byref(S),F_(.0035),F_(still),P(body),P(mist),F_(46. if s.other is None else 170.),F_(1/FPS),P(UV))
        if s.other is None:s.starlight(L,T,hy,moon,UV)
        s.fall(L,T,hy,h,cam,UV);return L if s.other is None else L*s.open
    def starlight(s,L,T,hy,moon,UV):
        x=s.cx+s.stars[:,0]*s.f;y=hy-s.stars[:,1]*s.f;on=(y>1)&(y<s.H_-1)&(x>1)&(x<s.W-1);x,y,c=x[on],y[on],s.stars[on,2:]
        if len(x):
            i=np.clip(((s.stars[on,0]-s.u0)/s.du).astype(int),0,s.nu-1);j=np.clip((s.stars[on,1]/s.du).astype(int),0,s.nv-1);tr=s.lev[0][j,i,3]**4;d=np.hypot(s.stars[on,0]-moon[0],s.stars[on,1]-moon[1]);tr=tr*np.clip((d-.04)/.25,0,1);dots(L,np.c_[x,y,np.full(len(x),.0016*s.u),c*tr[:,None]*1.1])
PIECE=Water
