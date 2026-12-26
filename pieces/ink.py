"""ink: a tall glass tank of clear water with the light behind it, and coloured inks falling in.
the water is real water, worked out step by step, and it remembers: a note leaves something that goes on turning, sinking and thinning out long after it is gone.

what you hear -> what you see
   a note                     a drop falls and touches the water exactly on it.  low notes on the left, high ones on the right; loud ones are bigger
   how the note belongs       notes close to the home key are one ink, notes far from it another: a change of harmony is a change of colour
   deep notes                 a dark cloud of the first ink is pushed up from below, for as long as the note is held.  its place follows the bass
   a long high note           a fine glass tube is let down and draws one unbroken thread of the brightest ink; it glides when the tune moves
   strong hits                the skin of the water shakes
   strong moments             the water begins to turn before the hit and is turning fastest on it.  at the biggest one the whole tank turns over
   quiet                      the ink sinks, thins and is carried off, and the water clears
   how far into the piece     a pool of light, close by  ->  the whole tank, wide open, at the biggest moment  ->  evening

wishes (--set name=value)
   inks=indigo,viridian,ochre,vermilion    deep notes, home notes, far notes, the thread.  there are also sepia rose plum moss, or any '#rrggbb'
   much=1        how much ink                    calm=1      above 1 the water is slower
   clear=1       above 1 it clears sooner        turn=1      how hard the tank turns over; 0 never"""
import os,zipfile
from bisect import bisect_right
from kit import *
from scipy import fft as sf
C=fast('ink');C.threads(int(os.environ.get('LANTERN_THREADS','1')))
INKS=dict(indigo='#2d4b7b',viridian='#48897c',ochre='#c99c45',vermilion='#d83a24',sepia='#80553a',rose='#cf5478',plum='#7a3f78',moss='#7d8f3f')
BASS=48;FALL=.20                                       # below this key a note is deep; seconds a drop needs to go in
def sm(x,a,b):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
class Sheet:
    """one sheet of moving water.  there are two, one behind the other: the front one sharp, the back one coarse and out of focus.  n cells in one u, each with room for fine x fine grains of ink"""
    def __init__(s,n,wide,deep,fine):
        s.n=n;s.nx,s.nz=round(wide*n)*2,round(deep*n/2)*2;s.fine=fine
        # the shapes water can move in, as pure waves: walls at the sides, a skin on top, open below
        s.k=f32(np.arange(s.nx)*math.pi/s.nx)[None];s.l=f32((np.arange(s.nz)+.5)*math.pi/s.nz)[:,None];q=s.k**2+s.l**2;s.i2=1/q;s.thick=.35*q+1.2*q*q;s.small=q*q
    def settle(s,F,turns,dt,calm):
        """water cannot be squeezed: take out everything that would squeeze it.  the great slow turns are put in here too: (wave down, wave across, speed, how firmly).  calm: how much the smallest curls are held back"""
        thick=np.exp(-(s.thick+calm*s.small)*dt);o=dict(norm='ortho',overwrite_x=True,workers=1);u=sf.dct(sf.dst(F[...,0].astype(np.float32),2,axis=1,**o),4,axis=0,**o);v=sf.dst(sf.dct(F[...,1].astype(np.float32),2,axis=1,**o),4,axis=0,**o)
        U=np.zeros_like(u);U[:,1:]=u[:,:-1];q=(s.k*U+s.l*v)*s.i2;U=(U-s.k*q)*thick;v=(v-s.l*q)*thick
        for l,m,a,h in turns:a*=s.n*math.sqrt(s.nx*s.nz)/2/float(s.k[0,m]);h=min(h*dt,1);U[l,m]+=(a*float(s.l[l,0])-U[l,m])*h;v[l,m]+=(-a*float(s.k[0,m])-v[l,m])*h
        u[:,:-1]=U[:,1:];u[:,-1]=0;F[...,0]=sf.idst(sf.idct(u,4,axis=0,**o),2,axis=1,**o);F[...,1]=sf.idct(sf.idst(v,4,axis=0,**o),2,axis=1,**o)
class Ink(Remembers):
    name='ink';plain='Coloured inks fall into a tank of clear water, a drop for every note, and the water remembers them all.'
    eye=dict(ex=1.,bloom=.05,vig=.12,grain=.007,toe=.004);every=120
    def begin(s):
        w=s.how;s.much,s.calm,s.clear,s.turn=(float(w.get(k,1)) for k in('much','calm','clear','turn'));n=w.get('inks') or 'indigo,viridian,ochre,vermilion';n=(n.split(',') if isinstance(n,str) else list(n));n=(n+['indigo','viridian','ochre','vermilion'][len(n):])[:4]
        s.T=np.array([rgb(INKS.get(k,k)) for k in n]);s.A=f32(-np.log(np.maximum(s.T,.012)));s.S=f32(s.T**.8)
        # the tank, in u.  0 is the middle; depth is counted from the skin of the water
        s.wide=s.W/2/s.u;s.ay=s.H_/2/s.u;s.top=s.ay-.20;s.floor=s.top+s.ay;s.deep=s.floor+.30;s.tip=.115;s.tall=max(1.,s.floor/1.6)**.8
        s.front=Sheet(135,s.wide,s.deep,max(1,min(3,math.ceil(s.u/182))));s.back=Sheet(68,s.wide,s.deep,2);s.spare={}
        c=clouds(s.W,s.H_,2.2,at=(s.seed*3.1,1.7),octaves=5,gain=.55);s.sheet=f32(.045*c+.018*clouds(s.W,s.H_,60,at=(4.4,s.seed*1.3),octaves=3,gain=.7))      # the paper: soft clouds and a few fibres
        s.score()
    # ── what the song asks for
    def score(s):
        H=s.H;Q=sorted(H.between(s.a-.01,s.b));K=np.array([q[2] for q in Q if q[2]>=BASS] or [60]);lo,hi=np.percentile(K,[4,97]);m=(lo+hi)/2;r=max(hi-lo,16)/2;at=lambda k:float(np.clip((k-m)/r,-1.08,1.08))*.70*s.wide
        t=np.array([q[0] for q in Q] or [0.]);busy=lambda T:max((np.abs(t-T)<2).sum()/14.4,1.)**-.5                                     # many notes at once: smaller drops
        home=np.bincount([q[2]%12 for q in Q] or [0],[q[1]*q[3] for q in Q] or [1.],12);h=int(home.argmax())*7%12;away=lambda k:min((k*7-h)%12,(h-k*7)%12)       # steps in fifths from the home note
        med=float(np.median(K));ds=float(np.median([q[1] for q in Q] or [.3]));s.drops=[];s.deeps=[];s.thread=[]
        # the thread: high notes that nobody sings over, the longest of them, never more than one at a time
        c=[q for i,q in enumerate(Q) if q[1]>=.4 and q[2]>=med+3 and all(p[2]<=q[2] for p in Q[max(i-12,0):i+8] if p[0]<=q[0]+.1 and p[0]+p[1]>q[0]+.12)]
        if c:least=max(1.4*ds,sorted([q[1] for q in c],reverse=True)[min(len(Q)//9+2,len(c)-1)]);c=[q for q in c if q[1]>=least]
        z,c=c,[];[c.append(q) for q in z if not c or .8*(q[0]-c[-1][0])>=.6*abs(at(q[2])-at(c[-1][2]))]                                    # the tube is glass: it never leaps further than it can glide in time.  what it cannot reach falls as a drop
        long={(q[0],q[2]):(c[i+1][0]-.03 if i+1<len(c) else 1e9) for i,q in enumerate(c)}
        sway=lambda T,k:.10*s.wide*math.sin(sum(H.bar(T))*TAU/7.3+k*.9);B=[]
        for i,(a,d,k,v) in enumerate(Q):
            if k<BASS:B+=[(a,d,k,v)] if not B or a-B[-1][0]>.07 else [];continue
            if k<=52 and any(abs(q[0]-a)<.05 and q[2]==k-12 for q in Q[max(i-4,0):i+5]):continue                                          # only the octave of a deep note
            if (a,k) in long:s.thread.append((a,min(d,long[a,k]-a),at(k),.55+.45*min(v,1)));continue
            R=np.random.default_rng(i*37+s.seed);f=busy(a);v=min(v,1.);s.drops.append((a,at(k)+.6*sway(a,k)+R.uniform(-.03,.03),(.030+.034*v)*(.55+.45*f),(.5+.6*v)*f,1 if away(k)<=2 else 2,R.uniform(-.35,.35),float(R.uniform(.35,1.)),i*37+s.seed))
        if len(B)<(s.b-s.a)/8:B+=[(float(t),.5,36+i%8,float(q)*.7) for i,(t,q) in enumerate(H.hits['low']) if s.a<=t<s.b and q>.3 and all(abs(t-b[0])>.12 for b in B)];B.sort()       # nobody plays the bass: the drum does
        b0,b1=min([b[2] for b in B] or [30]),max([b[2] for b in B] or [40]);b0-=max(0,7-b1+b0)/2;t=np.array([b[0] for b in B] or [0.])
        for i,(a,d,k,v) in enumerate(B):f=max((np.abs(t-a)<2).sum()/6,1.)**-.6;v=min(v,1.);s.deeps.append((a,min(max(d,.35),3.5),(min((k-b0)/max(b1-b0,7),1)*2-1)*.60*s.wide+sway(a,k),(.22+.16*v)*(.6+.4*f)*(.75+.25*s.tall),v*f,i*37+s.seed+5))
        s.big=H.biggest();s._pen=[q[0] for q in s.thread];s.x0=float(np.clip(np.mean([d[1] for d in s.drops[:4]] or [0.]),-.8*s.wide,.8*s.wide))
        # the great turn at the biggest moment (it takes the thread with it, across the picture), and smaller ones at the other strong moments of a long song, this way and that way
        at=s.pen(s.big+.6);h=np.concatenate([H.hits['low'],H.hits['snap']]);h=h[(h[:,0]>s.a+4)&(h[:,0]<s.b-4)];L=[(s.big,1. if (-at[0] if at[1]>0 else s.x0)>=0 else -1.)]
        for t,v in sorted(((float(q[0]),float(q[1]*.5+H.power(q[0]+.6))) for q in h),key=lambda q:-q[1]):
            if len(L)<(s.b-s.a)/22 and all(abs(t-q[0])>11 for q in L):L.append((t,.5*min(v,1.2)))
        s.rolls=[(t,v if t==s.big else v*(-1)**i) for i,(t,v) in enumerate(sorted(L))];s.way=dict(s.rolls)[s.big]
    def pen(s,T):
        """the glass tube the thread comes out of: (place across, how much ink runs, how far it is let down).  it comes down before the note, glides to the next one, and arrives on it"""
        t=s.thread;i=bisect_right(s._pen,T)-1;w=dn=0.
        if not t:return 0.,w,dn
        for a,d,_,v in t[max(i-3,0):i+2]:w=max(w,v*ss(a-.02,a+.08,T)*(1-ss(a+d-.05,a+d+.30,T)));dn=max(dn,ss(a-.6,a-.02,T)*(1-ss(a+d+.4,a+d+1.3,T)))
        x=t[max(i,0)][2]
        if 0<=i<len(t)-1:a,_,q,_=t[i+1];x=mix(x,q,ss(a-min(max(.4,.6*abs(q-x)),.8*(a-t[i][0])),a,T))
        return x+.05*math.sin(T*.9),w,dn
    def turning(s,T):
        """0 still water, 1 the whole tank is on its way round"""
        return min(max([abs(v)*ss(-1.6,-.3,T-a)*(1-ss(1.2,3.2,T-a)) for a,v in s.rolls]+[0.])*s.turn,1.)
    def turns(s,T,back):
        g=s.tall**.6*(1.2 if back else 1.);o=[]
        for a,v in s.rolls:
            t=T-a
            if -1.6<t<2.2:k=ss(-1.6,-.05,t)*(1-ss(.5,2.2,t))*min(s.turn,1);v*=g*s.turn;o+=[(0,1,.93*v,5*k),(1,1,.93*v,5*k),(1,2,-.18*v,3*k)]
        z=s.H.clock(T)*.13+1.7*back;p=.35+s.H.power(T);return o+[(0,2,.067*p*math.sin(z),.5),(1,1,.08*p*math.sin(z*.73+1),.5),(1,3,.06*p*math.sin(z*1.31+2),.5),(2,2,.052*p*math.sin(z*.91+4),.5)]
    # ── the water
    def start(s):
        f=lambda S,k:np.zeros((S.nz*k,S.nx*k,4),np.float16);r=np.random.default_rng(s.seed+5);n=round(150*s.wide*s.deep/1.9);return dict(fa=f(s.front,1),fb=f(s.back,1),ia=f(s.front,s.front.fine),ib=f(s.back,s.back.fine),x=np.stack([r.uniform(-s.wide,s.wide,n),r.uniform(0,s.deep,n),r.uniform(0,1,n)],1))
    def step(s,q,T,dt):
        a=ss(.6,1,s.turning(T));k=1+math.ceil(s.turn)*(a>0)                                      # when the whole tank turns, the water goes so fast that one stride would tear it: then two short ones, and no curls too small to follow
        for j in range(k):s.stride(q,T-dt*(k-1-j)/k,dt/k,12*a*max(s.turn,1)**2)
    def stride(s,q,T,dt,calm):
        full=float(q['ib'][::4,::4].astype(np.float32).sum(-1).mean())/(.20*(.45+s.H.power(T)));fade=s.clear*(.05+.16*min(full,2.5)**2)/s.tall                    # the fuller the tank, the sooner it clears: never a brown soup
        ink,push,thread=s.sources(q,T,dt)
        for i,(f,k,S) in enumerate((('fa','ia',s.front),('fb','ib',s.back))):
            n,x,z,m=S.n,S.nx,S.nz,S.fine;D=np.empty((z,x,4),np.float32);g=s.other(q,f);h=s.other(q,k)
            C.trace(P(q[f]),x,z,F_(dt/s.calm),F_(.022*n),F_(fade),F_(.0045/s.tall),F_(s.floor/s.deep*.93),P(D));C.carry(P(q[f]),x,z,P(D),x,z,1,0,F_(0),P(g));C.carry(P(q[k]),x*m,z*m,P(D),x,z,m,1,F_(2e-4),P(h));g[...,2]*=np.float16(math.exp(-dt*(1/2.6/s.tall+2.5*s.turning(T))))
            s.pour(g,D,S,1,push[i],n);s.pour(h,D,S,m,ink[i],1)
            if not i:s.pour(h,np.zeros_like(D),S,m,thread,1)
            C.push(P(g),x,z,F_(dt),F_(.95*n),F_(.25),F_(.55/n/s.tall**.5),F_(s.floor/s.deep));S.settle(g,s.turns(T,i),dt,calm);s.spare[f],q[f]=q[f],g;s.spare[k],q[k]=q[k],h
        x=q['x'];v=s.flow(q,x[:,0],x[:,1]);x[:,0]=(x[:,0]+v[:,0]*dt+s.wide)%(2*s.wide)-s.wide;x[:,1]=(x[:,1]+(v[:,1]+.006)*dt)%s.deep                               # the motes drift along
    def other(s,q,k):o=s.spare.get(k);return o if o is not None and o is not q[k] else np.empty_like(q[k])
    def flow(s,q,x,z):
        """how fast the front water runs at these places, u a second"""
        S=s.front;F=q['fa'];a=np.clip((np.asarray(x)+s.wide)*S.n-.5,0,S.nx-1.001);b=np.clip(np.asarray(z)*S.n-.5,0,S.nz-1.001);i,j=a.astype(int),b.astype(int);f,g=(a-i)[...,None],(b-j)[...,None];v=lambda j,i:F[j,i,:2].astype(float);return((v(j,i)*(1-f)+v(j,i+1)*f)*(1-g)+(v(j+1,i)*(1-f)+v(j+1,i+1)*f)*g)/S.n
    def pour(s,o,D,S,m,rows,speed):
        if rows:r=np.array(rows,np.float32);r[:,0]+=s.wide;r[:,:3]*=S.n*m;r[:,8:10]*=speed;r=f32(r);C.pour(P(o),S.nx*m,S.nz*m,P(D),S.nx,m,len(r),P(r))
    def sources(s,q,T,dt):
        """everything that goes in during this step: ink for the front sheet and the back one, and how it pushes the water.  a row is  x, depth, radius, length, angle, hollow, rough, seed, four amounts, veins"""
        A=[];B=[];fa=[];fb=[];th=[];m=s.much;ink=lambda k,v:[v*(j==k) for j in range(4)];light=1-.92*s.turning(T)              # while the tank turns, the current carries the drops: with their own weight they would sink through it as little umbrellas
        for t,x,r,v,k,lean,near,sd in s.drops:
            if t-.001<=T<t+FALL+dt:
                u=(T-t)/FALL;p=v*(ss(0,1,u)-ss(0,1,u-dt/FALL));z=r*.6+(1-math.exp(-max(T-t,0)/.10))*(.10+.10*v);x+=lean*z
                A.append([x,z,r,1.15,lean,.85,.20,sd,*ink(k,3.6*m*p*near),.15]);B.append([x+.035*math.sin(sd),z*1.1,r*1.3,1.1,lean,.7,.25,sd+1,*ink(k,2.6*m*p*(1.25-near)),.2])
                y=1. if math.sin(sd*2.4)>0 else -1.;e=.55+.25*math.sin(sd*1.7)                 # a heavy side and a light one: it folds over and curls, it never opens like an umbrella
                for F,g in((fa,near),(fb,1.3-near)):
                    for o,w,c in((-.55*y,1+e,.25*y),(.75*y,1-e,.5*y)):F.append([x+o*r,z-.25*r*(w<1),r*.85,1.1,lean,0,.3,sd+(w<1),(lean*.45+c*.45)*p*w,.7*p*w*light,1.5*p*w*g**.25*light,0,.4])
        for t,d,x,r,v,sd in s.deeps:
            if t<=T<t+d+dt:
                u=(T-t)/d;p=v*dt/d*1.6*max(1-u,0)**.6;z=s.floor+.10-.10*u;y=.07*math.sin(u*3+sd)
                A.append([x-y,z+.03,r*(.6+.4*u),.7,-.2,.45,.5,sd+3,*ink(0,2.5*m*p),.9]);B.append([x+y,z,r*(.8+.5*u),.7,.2,.45,.55,sd,*ink(0,2.4*m*p),.85])
                for F,g in((fa,.8),(fb,1.)):F.append([x,z,r*(.8+.4*u),.8,.1,0,.5,sd+(F is fa)*3,0,-.5*p*g,-.9*p*g,0,.9])
        t=T-s.big+.12
        if 0<=t<1.5 and s.turn>0 and (s.drops or s.deeps):                                      # the biggest moment: a great mass goes down where the turning water goes down
            p=dt/1.5*1.7*(1-t/1.5)*ss(0,.15,t);x=-.42*s.wide*s.way+.10*math.sin(t*5);z=.10+.30*(1-math.exp(-t*2))
            for i,(k,a,r,ro) in enumerate(((0,3.2,.24,.5),(1,1.6,.15,.4),(3,1.1,.10,.4))):A.append([x+.16*i*s.way,z*(1-.2*i),r,.8,.3*i,.5,ro,s.seed+i,*ink(k,a*m*p),.8])
            B.append([x,z,.32,.8,0,.2,.4,s.seed+9,*ink(0,2.6*m*p),.6]);[F.append([x,z,.30,.9,0,0,.3,s.seed,0,.9*p,1.6*p,0,.5]) for F in(fa,fb)]
        x,w,_=s.pen(T)
        if w>0:                                                                                 # one line, from the tube to where the end of the last one has gone
            z=s.tip;n=s.front.n;x0=s.pen(T-dt)[0];v=s.flow(q,x0,z)*dt/2;v=s.flow(q,x0+v[0],z+v[1])*dt;ex,ez=v[0]+x0-x,v[1]+.022*dt;l=math.hypot(ex,ez)*n;k=int(l/.4)+1;r=.0066
            for f in(np.arange(k)+.5)/k:th.append([x+ex*f,z+ez*f,r,1,0,0,0,1,*ink(3,min(1.9*l/k/(r*n*1.7),1.)*w*m),0])
            k=min(int(l/2)+1,8);[fa.append([x+ex*f,z+.02+ez*f,.022,2.2,0,0,0,1,0,6.7*dt*w/k,6*dt*w/k,0,0]) for f in(np.arange(k)+.5)/k]
        return(A,B),(fa,fb),th
    def _keep(s,n,q):
        """a snapshot, folded small: clear water weighs nothing"""
        os.makedirs(s.shelf(),exist_ok=True);t=f'{s.shelf()}/{n:06d}.{os.getpid()}.tmp.npz'
        with zipfile.ZipFile(t,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as f:
            for k,v in q.items():
                with f.open(k+'.npy','w',force_zip64=True) as h:np.lib.format.write_array(h,v)
        os.replace(t,f'{s.shelf()}/{n:06d}.npz')
    # ── what one sees
    def open(s,T):
        """0 a glimpse, 1 the whole tank: the light and the distance grow together until the biggest moment"""
        e=s.a+max(s.big-s.a,.45*(s.b-s.a));return min(max((T-s.a)/(e-s.a),0),1)
    def camera(s,T):Z=1+.34*(1-ss(0,1,s.open(T)))+.08*ss(.75,1,s.H.far(T));return Z,s.x0*(1-1/Z),s.ay*(1-1/Z)
    def draw(s,q,T):
        W,h,u=s.W,s.H_,s.u;S,B=s.front,s.back;L=np.empty((h,W,3),np.float32);ib=cv2.GaussianBlur(q['ib'].astype(np.float32),(0,0),1.3)
        # right under its skin the water bends the light sideways: an ink front pressed against the skin must not look cut with a knife
        ia=q['ia'].copy();k=S.n*S.fine;n=round(.05*k);t=ia[:n].astype(np.float32);f=1-sm((np.arange(n)+.5)/k,.004,.05)[:,None,None];ia[:n]=t+f*(cv2.GaussianBlur(t,(2*round(.06*k)+1,1),.022*k)-t)
        # how thick the ink is, softly: for the roundness of the clouds, for the bending of the light and for shadows on the paper
        w2,h2=S.nx//2,S.nz//2;d=cv2.resize(q['ia'][::S.fine,::S.fine].astype(np.float32).sum(-1),(w2,h2),interpolation=cv2.INTER_AREA)+cv2.resize(ib.sum(-1),(w2,h2),interpolation=cv2.INTER_AREA);d2=cv2.GaussianBlur(d,(0,0),7.);d=cv2.GaussianBlur(d,(0,0),2.);M=f32(np.stack([d,cv2.Sobel(d,cv2.CV_32F,1,0,scale=S.n/16),cv2.Sobel(d,cv2.CV_32F,0,1,scale=S.n/16),d2],-1))
        Z,cx,cy=s.camera(T);px=lambda x:(x-cx)*u*Z+W/2;py=lambda z:(cy-s.top+z)*u*Z+h/2
        X=cx+(np.arange(W)+.5-W/2)/u/Z;eta=np.zeros(W);ga=np.zeros(W);hit=s.H.hits['snap'];hit=[(t,((i*.618)%1*2-1)*.8*s.wide,.05*k) for i,(t,k) in enumerate(hit) if T-2.6<t<=T]
        for t,x,k in[(a[0],a[1],a[2]*1.6) for a in s.drops if T-2.6<a[0]<=T]+[(a[0],a[2],.10) for a in s.deeps if T-2.6<a[0]<=T]+hit:                              # rings on the skin of the water
            g=T-t;r=np.abs(X-x)-.55*g;w=k*np.exp(-(r/(.05+.10*g))**2)*math.exp(-g*1.7)*ss(0,.08,g)*(1-ss(2.,2.6,g));eta+=.14*w*np.cos(r*42);ga+=1.6*w*np.sin(r*42)
        far=s.H.far(T);o=ss(-.05,1,s.open(T))*(1-.35*ss(.86,1,far));e=f32(np.concatenate([eta,np.clip(ga,-.12,.12)]))
        G=f32([u,Z,cx,cy,s.top,s.wide,s.deep, mix(s.x0*.8,0,o),mix(s.top-.55,.10,o),mix(.85,2.1,o)*max(1,s.wide*.62,s.ay*.62),mix(1.05,1.28,o),mix(.10,.34,o), .0035,.004,.035,.94,.032,.30])
        C.paint(P(L),W,h,P(ia),S.nx*S.fine,S.nz*S.fine,P(ib),ib.shape[1],ib.shape[0],P(M),w2,h2,P(s.sheet),P(e),P(s.A),P(s.S),P(G))
        b=[(px(x),py(-(.03+g*1.1+g*g*2.2)),r*u*Z*.62,1+.25*min(max(g,0)*2,1),*s.T[k],.8) for t,x,r,v,k,_,_,_ in s.drops for g in[t-T] if -.05<g<.45]                  # drops still in the air
        if b:b=f32(b);C.beads(P(L),W,h,len(b),P(b))
        x,w,dn=s.pen(T)
        if dn>0:C.tube(P(L),W,h,F_(px(x)),F_(py(mix(-.30,s.tip,dn))),F_(.012*u*Z),*(F_(v) for v in s.T[3]))
        x=q['x'];z=x[:,2];m=f32(np.stack([px(x[:,0]),py(x[:,1]),(.0016+.0075*z**6)*u*Z,(.34-.26*z**2)*(1.-2*(z>.8))*sm(x[:,1],0,.05)*sm(s.deep-x[:,1],0,.1)],1));C.motes(P(L),W,h,len(m),P(m));return L
PIECE=Ink
