"""FROST.  we are inside, at night, close to a window pane.  outside, far out of focus, a warm village in the snow.  ice ferns grow on the glass, and the music grows them.

what you hear                     what you see
 the tune, note by note            each note starts a fern of its own, exactly on the note: from left to right as time goes, high notes high up.  if the tune rises next
                                   the fern stands up, if it falls it hangs down, and it leans towards the next note, so the roots of the ferns draw the line of the tune
 bass notes                        great plumes push up from the edges of the pane, one push for each note; each bass key has its own plume.  the lamps outside glow
 chords                            smaller ferns below the tune, one for each key
 a note long / short               the ice creeps on / darts and stops.  silence stops everything
 notes where there is ice already  a light runs through that fern, from the root out
 cymbals, bright sounds            sparks: crystals that send the moon to the eye
 single great hits                 the light behind the ice leaps up, and one plume grows at full force
 the biggest moment                the pane is full: white fire, with the light behind it

the story: dark glass with a few seeds · ferns race over it and stop where they meet · the whole pane alight · a warm breath melts a hole and we see the village, sharp, for the first time.
a long song has several nights: the pane thaws and freezes again, every time further.

wishes: place='E'      which village: E the valley, H the square, K the lake, 'none' a painted one
        nights=0       how many times it freezes; 0 = it decides (about one a minute)
        peak=0         the second when the pane is full; 0 = the biggest moment of the song
        breath=1       0 = no breath at the end, the pane stays frozen
        hole=.46       how big the breath is (1 = half the shorter side)
        away=[a,b]     (after the breath) from second a to second b the hole goes on melting until the whole pane is clear.  with join='late' the next picture can then simply be what is behind it
        near=1.0       how near the eye has come, by the end, to the place where the breath will be: 1.1 a tenth nearer
        fine=1         the ferns: 1.4 coarse and bold, .8 like lace
        moon='#a9c8ff' the colour of the cold light"""
from kit import *
C_=fast('frost');C_.threads(int(os.environ.get('LANTERN_THREADS','1')));C_.fr_full.restype=F_
SEG=np.dtype([(k,'f4') for k in('x0','y0','x1','y1','t0','t1','w','g')]+[('f','i4'),('lev','i4'),('r','f4'),('id','i4'),('s','f4')])
class HOW(ct.Structure):_fields_=[(k,F_) for k in 'now u bend bendw op moon lamp amb spec fresh fall glint gphi lx ly lz mr mg mb film R rim fog ox oy'.split()]
from paths import READY
READY+='/'
# which lamps of a place belong together: the cold light, two families of warm windows, and the tree.  then the part of the picture to show: middle x, middle y, height, and what the breath uncovers: x, y
VIEW=dict(E=(dict(night=.55,blue=.10,aur=.8),dict(w1=1.6,w3=2.,lamps=1.),dict(w2=1.7,w4=1.),dict(tree=1.8),(.5,.60,.66,.5,.617)),
          H=(dict(night=.7,aur=1.),dict(lamps=1.2,chapel=2.),dict(house=1.5),dict(tree=.6),(.5,.55,.80,.46,.62)),
          K=(dict(night=.7,aur=1.),dict(village=1.5),dict(lamps=1.2,fire=1.),dict(tree=1.2),(.5,.5,.7,.5,.5)))
def disc(r):
    """the shape a far lamp has when the eye looks at something near: a round spot, a little brighter at its rim"""
    n=int(math.ceil(r))+1;y,x=np.mgrid[-n:n+1,-n:n+1].astype(np.float32);d=np.sqrt(x*x+y*y);k=np.clip(r+.5-d,0,1)*(.80+.35*np.clip(d/max(r,1),0,1)**4);return k/k.sum()
class Frost(Piece):
    name='frost';plain='ice ferns grow on a night window, one for every note, until the whole pane is alight and a breath melts a hole to look through'
    eye=dict(ex=1.,bloom=.12,toe=.010,grain=.008,vig=.38)
    def begin(s):
        g=s.how.get;q=max(1.,min(410/s.u,4.));s.mw,s.mh=round(s.W*q),round(s.H_*q);s.mu=s.u*s.mh/s.H_;s.ax,s.ay=s.W/2/s.u,s.H_/2/s.u;s.mo=rgb(g('moon','#a9c8ff'));s.village(g('place','E'))
        w,h=max(s.W//16,24),max(s.H_//16,24);x,y=np.meshgrid((np.arange(w)+.5)/w*2*s.ax-s.ax-s.see[0],(np.arange(h)+.5)/h*2*s.ay-s.ay-s.see[1]);s.heart=f32(np.exp(-(x*x+y*y*1.4)/.30))[...,None]*rgb('#ffb866')      # the light at the heart of the village, seen only through the ice
        # how many nights, and when each is full (top) and thaws (m0, for m seconds)
        H=s.H;d=s.b-s.a;n=int(g('nights',0)) or max(1,round((d/42)**.75));C=[s.a];ps=[q['start'] for q in H.M['sections']];big=float(g('peak',0));big=big if s.a<big<s.b else H.biggest()
        for k in range(1,n):
            t=s.a+d*k/n;r=d/n*.35;c=[x for x in ps if abs(x-t)<r] or [x for x in H.bars if abs(x-t)<r] or [t];C.append(float(min(c,key=lambda x:abs(x-t))))
        C.append(s.b);s.nights=[];s.kept=(None,None);h=[(float(t),float(v)) for t,v in H.hits['low'] if v>=.8];s.great=[(t,min(v,1.3)/1.3) for i,(t,v) in enumerate(h) if s.a-1<t<s.b+1 and (i==0 or t-h[i-1][0]>1.1) and v>=.85]      # those that stand alone: a drum on every beat is not a great hit
        for k,(a,b) in enumerate(zip(C[:-1],C[1:])):
            last=k==n-1;m=min(max(.17*(b-a),2.6),8.) if last else min(2.4,.2*(b-a));m0=b-m;mine=a<=big<b
            if last:
                c=[x for x in H.bars if m0-1.2<=x<=m0+.35];m0=float(min(c,key=lambda x:abs(x-m0))) if c else m0
            p=H.part(a+(.40 if mine else .62)*(b-a),max(m0-.05*(b-a),a+.63*(b-a)));top=big if mine and big<=p.b and (p.a<=big or g('peak')) else min(max(p.biggest(),p.a),p.b)
            if last and not g('breath',1):m0,m=b+9,1.
            else:m=b-m0
            s.nights.append(dict(k=k,a=a,b=b,top=top,m0=m0,m=m,last=last,full=last or mine,cov=1. if last or mine else .45+.4*k/max(n-1,1),force=1. if mine or n==1 else .55 if last else .25+.3*k/n))
    def which(s,T):return max([i for i,N in enumerate(s.nights) if N['a']<=T+1e-6] or [0])
    def fire(s,T):
        """the light behind the ice, 0..1: it rises over a bar and a half, is full exactly on the biggest moment, and dies down"""
        N=s.nights[s.which(T)];bar=max(s.H.one*s.H.M['meter'],1.);u=T-N['top'];hit=max([.42*v*(ss(-.10,.02,T-t) if T<t+.02 else math.exp(-(T-t-.02)/.55)) for t,v in s.great if -.1<T-t<4] or [0.])*(1-.75*ss(N['m0']-.1*N['m'],N['m0']+.5*N['m'],T));return min(hit+N['force']*(ss(-min(1.6*bar,.35*(N['top']-N['a'])),0,u) if u<0 else .20+.80*math.exp(-u/(.8*bar)))**1.6*(1-.75*ss(N['m0']-.1*N['m'],N['m0']+.5*N['m'],T)),1.)
    def eye_at(s,T):f=s.fire(T);return {**s.eye,'bloom':.10+.16*f,'vig':.38-.15*f}
    # ── outside
    def village(s,pl):
        W,Hh=s.W,s.H_;w,h=max(W//2,64),max(Hh//2,36);G=[]
        have=[p for p in ([pl] if pl in VIEW else [])+['H','K','E'] if os.path.exists(f'{READY}{p}_lay.npy') and os.path.exists(f'{READY}{p}.json')] if pl!='none' else []
        if pl!='none' and have[:1]!=[pl]:print(f'frost: the place {pl} is not open; showing',have[0] if have else 'a painted village',f'(sh setup.sh {pl})',flush=True)
        if have:
            p=have[0];lay=np.load(f'{READY}{p}_lay.npy',mmap_mode='r');names=json.load(open(f'{READY}{p}.json'))['groups'];hh,ww=lay.shape[2:];cx,cy,sz,ix,iy=VIEW[p][4];c=min(hh*min(sz*(.65+.35*s.ay),.96),ww*Hh/W);x0=int(min(max(ww*cx-c*W/Hh/2,0),ww-c*W/Hh));y0=int(min(max(hh*cy-c/2,0),hh-c));x1,y1=int(x0+c*W/Hh),int(y0+c);s.see=((ww*ix-x0)/(c*W/Hh)*2-1)*s.ax,((hh*iy-y0)/c*2-1)*s.ay
            cut=lambda A:cv2.resize(np.asarray(A[...,y0:y1,x0:x1],np.float32).transpose(1,2,0) if A.ndim==3 else np.asarray(A[y0:y1,x0:x1],np.float32),(W,Hh),interpolation=cv2.INTER_AREA if c>Hh else cv2.INTER_CUBIC)
            for q in VIEW[p][:4]:G.append(np.maximum(sum(cut(lay[names.index(k)])*v for k,v in q.items() if k in names),0))
            sky=1-cut(np.load(f'{READY}{p}_al.npy',mmap_mode='r')) if os.path.exists(f'{READY}{p}_al.npy') else np.zeros((Hh,W),np.float32);G=[g*4. for g in G]
        else:G,sky=s.painted();s.see=(0.,.12*s.ay)
        y=np.linspace(0,1,Hh,dtype=np.float32)[:,None];G[0]=G[0]*(.45+.55*np.clip(y*2.2,0,1))[...,None]+np.clip(sky,0,1)[...,None]*(rgb('#1b3560')*(1-y)[...,None]+rgb('#3a63a0')*y[...,None])*.8
        r=np.random.default_rng(s.seed);n=int(260*s.ax*s.ay);sx,sy=r.random(n)*W,r.random(n)*Hh*.6;ok=sky[np.minimum(sy.astype(int),Hh-1),np.minimum(sx.astype(int),W-1)]>.9;st=np.zeros((Hh,W,3),np.float32);dots(st,np.c_[sx,sy,np.full(n,s.u*.0012),np.outer(r.random(n)**4*.8,[.8,.9,1.])][ok]);G[0]=(G[0]+st).astype(np.float32)
        s.sharp=np.stack(G).astype(np.float16);s.half=np.stack([cv2.resize(g.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA) for g in G])
        l=s.half.max(-1,keepdims=True);s.spark=s.half*np.clip(l-.5,0,None)/np.maximum(l,1e-6)*np.array([0,1.6,1.6,1.],np.float32)[:,None,None,None];s.spark=np.minimum(s.spark,9.)
        # far out of focus the tree is a handful of coloured lights, not a cone
        m=np.kron(r.random((h//3+1,w//3+1))<.07,np.ones((3,3)))[:h,:w].astype(np.float32);s.tree=np.minimum(s.half[3],1.)*.22;s.spark[3]=np.minimum(s.half[3],3.)*m[...,None]*4.5;s.r0=.085*s.u/2;k=disc(s.r0)
        s.far_=np.stack([cv2.filter2D((s.half[i] if i<3 else s.tree)+s.spark[i]*1.5,-1,k,borderType=cv2.BORDER_REFLECT) for i in range(4)])
    def painted(s):
        """no places on this computer: little houses on a snowy hill, drawn"""
        W,Hh=s.W,s.H_;r=np.random.default_rng(s.seed+5);G=[np.zeros((Hh,W,3),np.float32) for _ in range(4)];x=np.arange(W);hill=lambda d:Hh*(.52+.12*d)+s.u*.10*np.sin(x/s.u*(1.1+d)+d*5)+s.u*.04*np.sin(x/s.u*3.1+d*9);sky=np.ones((Hh,W),np.float32)
        for d in np.linspace(0,1,7):
            y=hill(d*2);m=(np.arange(Hh)[:,None]>y[None]);G[0][m]=rgb('#26406e')*(.5+.5*d);sky[m]=0
            for i in range(int(4*s.ax/(.6+d))+1):
                X=r.random()*W;z=s.u*(.03+.075*d);Y=float(np.interp(X,x,y))+z*.6;g=G[1+int(r.integers(0,2))];poly=lambda I,p,c:cv2.fillPoly(I,[np.int32(np.array(p)*16)],[float(v) for v in c],16,4)
                for I in G:poly(I,[(X-z,Y),(X+z,Y),(X+z,Y-z),(X,Y-z*1.9),(X-z,Y-z)],(0,0,0))
                poly(G[0],[(X-z*1.25,Y-z*.85),(X,Y-z*2.05),(X+z*1.25,Y-z*.85),(X,Y-z*1.75)],rgb('#5b7fb8'))
                for o in(-.5,.4):poly(g,[(X+z*(o-.17),Y-z*.3),(X+z*(o+.17),Y-z*.3),(X+z*(o+.17),Y-z*.7),(X+z*(o-.17),Y-z*.7)],rgb('#ffb45a',2.5))
                dots(g,[[X,Y+z*.3,z*1.5,.20,.10,.035]])
        return G,sky
    def behind(s,w,r,heart):
        """the village: how bright each family of lamps is, how far out of focus (0..1).  as the eye has it now, and very wide"""
        k=lambda A:np.tensordot(f32(w),A,1)
        if r>=.999:B=k(s.far_)
        else:
            rr=s.r0*r;h=k(s.half)+(s.tree-s.half[3])*w[3]*ss(0,.8,r);B=cv2.filter2D(h+k(s.spark)*1.5*r**1.5,-1,disc(rr),borderType=cv2.BORDER_REFLECT) if rr>.6 else h
        a=cv2.resize(B if r>=.999 else k(s.far_),(max(s.W//16,24),max(s.H_//16,24)),interpolation=cv2.INTER_AREA);a=cv2.GaussianBlur(a,(0,0),.20*s.u/16,borderType=cv2.BORDER_REFLECT);return f32(B),f32(a+s.heart*heart)
    # ── the growing.  worked out once for each night, in the order of the song
    def where(s,T,key):
        """a place on the pane for a note: time runs left to right, high notes are high"""
        u=((T-s.t0)/s.pas)%1;v=(min(max(key,s.k0),s.k1)-s.k0)/max(s.k1-s.k0,1);return s.ax*(-.88+1.76*u),s.ay*(.50-1.05*v)
    def grow(s,N):
        H=s.H;a,top,m0=N['a'],N['top'],N['m0'];R=np.random.default_rng([s.seed,N['k'],91]);al=H.between(s.a,s.b);hi=np.array([n[2] for n in al if n[2]>=55] or [60,84]);s.k0,s.k1=np.percentile(hi,[3,97]);s.k1=max(s.k1,s.k0+7);s.t0=next((n[0] for n in H.between(a,top) if n[2]>=55),a)-.1;d=max(top-s.t0,.5);s.pas=d/max(1,round(d/8.))
        t0=a-1.2*(N['k']==0);C_.fr_new(F_(s.ax),F_(s.ay),F_(t0),ct.c_uint32(s.seed*13+N['k']));area=4*s.ax*s.ay;fine=float(s.how.get('fine',1.))*(1.35-.35*N['k']/(len(s.nights)-1) if len(s.nights)>1 else 1.);ev=[];o=(F_*2)();Tn=np.array([n[0] for n in al]) if al else np.zeros(0)
        fx,fy=R.random(2)*50
        def flow(x,y):
            """which way the frost likes to grow here: slowly turning, so that neighbours lie alike, and on the whole upwards"""
            v=clouds(2,2,1,at=(fx+x*.8,fy+y*.8),octaves=1)[0,0];return -1.57+.75*x/s.ax+2.6*float(v)
        near=lambda a,b:(a-b+math.pi)%TAU-math.pi        # the short way round from b to a
        free=lambda x,y,r,room:(o[0],o[1]) if C_.fr_free(F_(x),F_(y),F_(r),F_(room),o) else None
        def fern(x,y,ang,L,turn,late,wide,t,amt,dur,bend=1.5,fi=1.):
            """a stem that sets out at an angle and curls, more and more towards its end"""
            n=max(int(L/.012),6);u=np.linspace(0,1,n);th=ang+turn*((1-late)*u+late*u**3)+.10*np.sin(u*5+x*9);d=L/(n-1);p=f32(np.c_[x+np.r_[0,np.cumsum(np.cos(th[:-1]))*d],y+np.r_[0,np.cumsum(np.sin(th[:-1]))*d]]);i=C_.fr_add(P(p),n,F_(wide),F_(fine*fi),F_(np.clip(-turn*.35,-.8,.8)),F_(bend));C_.fr_push(i,F_(t),F_(amt),F_(max(dur,.12)),0);return i
        cov=lambda t:N['cov']*min(max((t-a)/max(top-a,.1),0.),1.)**1.3*(1+.25*max(t-top,0)/max(m0-top,1.))        # how much of the pane should be white by now
        # what is there before the music: hoar in the corners, a few seeds
        for i in range(9):
            e=(i*.618+.1*R.random())%1*(2*s.ax+2*s.ay)-s.ay;x,y,an=(-s.ax+.03,-e,0.) if e<0 else (e-s.ax,s.ay-.03,-1.57) if e<2*s.ax else (s.ax-.03,s.ay-(e-2*s.ax),3.14);q=free(x,min(max(y,-s.ay+.04),s.ay-.04),.2,.03)
            if q:jj=fern(*q,an+R.uniform(-.7,.7),.26,R.uniform(-1.5,1.5),.4,.11,t0,.05+.05*R.random(),1.1);q and C_.fr_push(jj,F_(a),F_(.18),F_(max(top-a,1.)),0)
        G=[]                                         # notes that begin together
        for n in H.between(a,min(m0,N['b'])):
            if G and n[0]-G[-1][0][0]<.045:G[-1].append(n)
            else:G.append([n])
        for t,v in s.great:                          # a great hit without a low note of its own gets one: its plume
            if a<t<min(m0,N['b']) and not any(abs(g[0][0]-t)<.09 and min(n[2] for n in g)<55 for g in G):G.append([(t,1.2,30+int(t*7)%12,1.3*v)])
        G.sort(key=lambda g:g[0][0]);lead=[(g[0][0],max(n[2] for n in g)) for g in G if max(n[2] for n in g)>=57];bass={};own={};gold=R.random();side=1;full_=0.
        # the last rush, between the notes: what is still clear is closed from all sides, large ferns first, and is closed exactly on the biggest moment
        end=top-.02 if N['full'] else m0-.5;E=[(g[0][0],i,g) for i,g in enumerate(G) if g[0][0]<end]
        if N['full']:
            r=min(3.2,.30*(top-a));F=[(room,L) for room,L,w in((.13,.85,3.),(.09,.6,5.),(.06,.40,9.),(.036,.24,16.),(.022,.15,24.)) for _ in range(int(w*area))];E+=[(top-.10-r*(1-i/len(F))**.8,-1,f) for i,f in enumerate(F)];miss={}
        for t,gi,g in sorted(E,key=lambda e:e[:2]):
            C_.fr_run(F_(t))
            if gi<0:
                room,L=g;q=free(R.uniform(-s.ax,s.ax),R.uniform(-s.ay,s.ay),.6,room) if miss.get(room,0)<3 else None
                if q:l=L*R.uniform(.7,1.3);fern(*q,flow(*q)+R.uniform(-.6,.6)+(3.14 if R.random()<.25 else 0),l,R.uniform(-1.8,1.8),.5,l*.42,t,l,min(.35+.5*L,top-t+.12),R.uniform(.6,2.2),R.uniform(.8,1.15))
                else:miss[room]=miss.get(room,0)+1
                continue
            g=sorted(g,key=lambda n:n[2]);low=g[0] if g[0][2]<55 else None;g=[n for n in g if n is not low and not(low and n[2]<57 and (n[2]-low[2])%12==0)]
            if gi%3==0:full_=C_.fr_full()
            ahead=1.6;cnt=sum(1. for x in Tn[np.searchsorted(Tn,t-.01):np.searchsorted(Tn,t+ahead)])*.8+.5;need=max(area*(min(cov(t+ahead)*1.02,.98)-full_),area*.004);L0=min(math.sqrt(need/cnt/.11),1.1)
            if low:
                pc=low[2]%12;b=bass.get(pc);v=min(low[3],1.);amt=min(max(L0*1.6,.16),.62)*(.6+.4*v);dur=min(max(low[1]*1.1,.45),2.5)
                if b and not C_.fr_dead(b[0]) and b[1]>.05:C_.fr_push(b[0],F_(t),F_(min(amt,b[1])),F_(dur),0);b[1]-=amt;ev.append((t,b[0],.5*v))
                else:
                    for tr in range(8):
                        gold=(gold+.618034)%1;e=gold
                        if e<.62 or tr<3:x,y,an=s.ax*(-.95+1.9*((e/.62)%1)),s.ay-.035,-1.5708
                        elif e<.81:x,y,an=-s.ax+.035,s.ay*R.uniform(-.7,.6),0.
                        else:x,y,an=s.ax-.035,s.ay*R.uniform(-.7,.6),3.1416
                        q=free(x,y,.05,.05)
                        if q:break
                    if q:
                        to=-1. if q[0]>0 else 1.;L=min(max(amt*3.4,R.uniform(.9,1.5)),2.2);turn=near(flow(q[0]+.5*L*math.cos(an),q[1]+.5*L*math.sin(an)),an)*1.3+to*R.uniform(.2,1.2);i=fern(*q,an+(.25*to if an<-1 else -.5*to)-turn*.22,L,turn,.6,min(.20+.17*L,.46),t,amt,dur,R.uniform(1.,2.2),1.25);bass[pc]=[i,L-amt]
                    else:
                        i=C_.fr_who(F_(x),F_(y),F_(.4));i>=0 and ev.append((t,i,.6*v))
            for n in g:
                x,y=s.where(t,n[2]);top_=n is g[-1];v=min(n[3],1.);nx=next((q for q in lead if q[0]>t+.05),None);amt=min(max(L0*(1.15 if top_ else .8)*(.65+.35*v)*(.8+.5*R.random()),.05),1.);L=max(amt,R.uniform(.40,.95));dur=min(max(n[1],.30),2.2)*(1+.5*amt);b=own.get(n[2])
                if b and b[1]>.04 and not C_.fr_dead(b[0]):       # many notes, little room: one fern for several notes of the same key
                    C_.fr_push(b[0],F_(t),F_(min(amt,b[1])),F_(dur),0);b[1]-=amt;ev.append((t,b[0],(1. if top_ else .4)*(.4+.6*v)));continue
                q=free(x,y,.34 if top_ else .24,min(.05,L*.3))
                if q:
                    # it stands up from the line of the tune, or hangs down from it, and leans towards the next note: so neighbours nest like feathers and the line stays readable
                    side=-side;up=side;wide=L*R.uniform(.30,.48);lean=.35
                    if nx and nx[0]-t<1.5:X,Y=s.where(*nx);up=-1 if nx[1]>n[2] else 1 if nx[1]<n[2] else side;lean=R.uniform(.25,.7);wide=min(wide,max(1.5*abs(X-x),.10))
                    if not top_:up=-up
                    an=up*(math.pi/2-lean);turn=near(flow(*q),an)*R.uniform(.1,.35)*(up<0)-up*R.uniform(.4,1.7);i=fern(*q,an-turn*.12,L,turn,R.uniform(.2,.8),wide,t,amt,dur,R.uniform(.6,2.4),1.15-.35*min(max((n[2]-55)/40,0),1));ev.append((t,i,(1. if top_ else .4)*(.4+.6*v)));own[n[2]]=[i,L-amt];full_+=amt*amt*.2/area
                else:
                    i=C_.fr_who(F_(x),F_(y),F_(.3))
                    if i>=0:ev.append((t,i,(1. if top_ else .5)*(.4+.6*v)));C_.fr_dead(i) or C_.fr_push(i,F_(t),F_(.05),F_(.3),0)
        C_.fr_run(F_(max(top+1.2,end+.5)))
        for g in G:                                  # the pane is full: from now on the notes are light in the ice that is there
            if g[0][0]<end:continue
            for n in g:
                x,y=s.where(n[0],n[2]) if n[2]>=55 else (s.ax*(-.8+1.6*((n[2]%12)/11)),s.ay*.75);i=C_.fr_who(F_(x),F_(y),F_(.35));i>=0 and ev.append((n[0],i,(1. if n is max(g,key=lambda q:q[2]) else .5)*(.4+.6*min(n[3],1.))))
        n=C_.fr_count();S=np.zeros(max(n,1),SEG);n and C_.fr_get(P(S));S=S[:n];c=np.bincount(S['f'],minlength=1);return S[c[S['f']]>45],ev      # those that met another at once are left out
    def night(s,k):
        """the map of one night: when every point of the pane freezes, how the ice is shaped, and which notes run through which fern"""
        if s.kept[0]==k:return s.kept[1]
        N=s.nights[k];S,ev=s.grow(N);W,Hh,u=s.mw,s.mh,s.mu;M=dict(N);Tm=np.full((Hh,W),1e6,np.float32);h=np.zeros((Hh,W),np.float32);I=np.full((Hh,W),-1,np.int32);G=np.zeros((Hh,W),np.float32);Fc=np.full((Hh,W),.5,np.float32)
        C_.fr_map(P(S),len(S),P(Tm),P(h),P(I),P(G),P(Fc),W,Hh,F_(u),F_(W/2),F_(Hh/2),F_(.0085),F_(.03));bare=Tm>1e5
        if N['full'] and bare.any():                 # between the ferns: a breath of hoar
            d=cv2.distanceTransform(bare.astype(np.uint8),cv2.DIST_L2,5)/u;z=clouds(W,Hh,150,octaves=2,gain=.8,z=k*3.);z2=cv2.resize(clouds(W//2,Hh//2,14,octaves=3,gain=.6,z=k*3.+1),(W,Hh),interpolation=cv2.INTER_LINEAR);h2=(.12+.07*z+.05*z2)*np.clip((d-.0015)/.006,0,1);Tm[bare]=(N['top']-.8-.15*z-.7*z2)[bare];h[bare]=np.maximum(h2,.02)[bare]
        rough=clouds(W//2,Hh//2,34,octaves=4,gain=.6,z=k*5.+2);rough=cv2.resize(rough,(W,Hh),interpolation=cv2.INTER_LINEAR);h*=1+.30*rough
        f=cv2.GaussianBlur(h,(0,0),.0016*u);m=cv2.GaussianBlur(h,(0,0),.010*u);e=f*.0056+m*.034+rough*(h>0)*.0004
        nx=cv2.Sobel(e,-1,1,0,ksize=3)*u/8;ny=cv2.Sobel(e,-1,0,1,ksize=3)*u/8
        M.update(Tm=Tm,h=h,nx=nx,ny=ny,I=I,G=G,Fc=Fc,ev=sorted(ev),nf=max(int(S['f'].max())+1 if len(S) else 1,1))
        # where the breath melts it
        x,y=np.meshgrid((np.arange(W,dtype=np.float32)+.5)/u-s.ax,(np.arange(Hh,dtype=np.float32)+.5)/u-s.ay);z=cv2.resize(clouds(W//4,Hh//4,3.5,octaves=5,gain=.5,z=k*2.+9),(W,Hh),interpolation=cv2.INTER_CUBIC);X0,Y0=s.see;D=np.sqrt((x-X0)**2+(y-Y0)**2)*(1+.13*z);hole=float(s.how.get('hole',.46))
        if N['last']:                                # the water runs down in a few thin tracks and takes the frost with it
            r=np.random.default_rng(s.seed+3)
            for x0 in(-.21,.07,.27):x0+=X0+r.uniform(-.05,.05);y0=Y0+hole*.8;l=r.uniform(.25,.75);p=x0+.018*np.sin(y*r.uniform(5,8)+r.random()*6)+.008*np.sin(y*19+x0*9);D=np.minimum(D,hole*.95+.055*np.clip((y-y0)/l,-.3,3)+(np.abs(x-p)/.011)**2*.02+np.where(y<y0,(y0-y)*2,0))
        M['D']=f32(D);s.kept=(k,M);return M
    # ── one picture
    def light(s,T):
        H=s.H;N=s.night(s.which(T));u=s.mu;fire=s.fire(T)
        # the breath
        t=(T-N['m0'])/N['m'];hole=float(s.how.get('hole',.46))
        if N['last']:
            Rr=hole*(1-(1-min(max(t/.62,0),1))**2.4)+.03*max(t-.62,0) if t>0 else -1.;foc=ss(.10,.60,t);aw=s.how.get('away')
            if aw and T>aw[0]:u_=min((T-aw[0])/(aw[1]-aw[0]),1);Rr+=(math.hypot(s.ax,s.ay)*1.5+.4-hole)*(.35*u_*u_+.65*u_**3.2)
        else:Rr=(math.hypot(s.ax,s.ay)*1.45)*max(t,0)**1.5 if t>0 else -1.;foc=0.
        lo=lambda T,f:sum(H.low(T-d,f) for d in(0,.033,.067,.1))/4;low=lo(T,.55);w=[.26+.45*fire+.40*foc,.34+.50*low+1.0*fire+.4*foc,.34+.36*lo(T-.03,.9)+1.0*fire+.4*foc,.15+.12*H.any(T,.5)+.5*fire+.55*foc]
        B,Bw=s.behind(w,1-foc,(.10+.12*low+.30*fire)*(1-.6*foc))
        # lights running through the ferns
        Pu=np.zeros((N['nf'],4,2),np.float32);c={};i=np.searchsorted([e[0] for e in N['ev']],T,side='right')
        for tt,f,v in reversed(N['ev'][max(i-160,0):i]):
            d=T-tt
            if d>2.4:break
            j=c.get(f,0)
            if j<4 and f<N['nf']:Pu[f,j]=(.08+1.2*(1-math.exp(-d*3.)),(2.6+3*fire)*v*math.exp(-d/.45)*(1-ss(1.8,2.4,d)));c[f]=j+1
        ph=H.clock(T)*.11+s.seed;ox,oy=.045*math.sin(ph*1.9)*(1-foc),.016*math.sin(ph*1.3+1)*(1-foc);q=HOW(now=T,u=u,bend=.36,bendw=1.1,op=1.9,moon=.40+.30*H.power(T)+2.5*fire,lamp=1.9+8.5*fire,amb=.05,spec=.5+2.2*fire,fresh=1.5+1.2*H.power(T),fall=3.6,glint=(2.5+5*H.high(T,.35))*(.6+fire),gphi=ph*1.7,lx=-.62+.18*math.sin(ph*.7),ly=-.55+.12*math.cos(ph*.9),lz=.30,mr=s.mo[0],mg=s.mo[1],mb=s.mo[2],film=.055,R=Rr,rim=.05,fog=.62*ss(-.36,-.06,t)*(1-ss(.10,.55,t)),ox=ox,oy=oy)
        W,Hh=s.mw,s.mh;C=np.empty((Hh,W,4),np.float32)
        C_.fr_light(P(N['Tm']),P(N['D']) if t>-.36 else None,P(N['h']),P(N['nx']),P(N['ny']),P(N['I']),P(N['G']),P(N['Fc']),W,Hh,P(B),B.shape[1],B.shape[0],P(Bw),Bw.shape[1],Bw.shape[0],P(Pu),ct.byref(q),P(C))
        if foc>0:C=cv2.GaussianBlur(C,(0,0),max(.0045*u*foc,.3))
        if (Hh,W)!=(s.H_,s.W):C=cv2.resize(C,(s.W,s.H_),interpolation=cv2.INTER_AREA)
        if foc>=1:B=np.tensordot(f32(w),s.sharp.astype(np.float32),1)
        elif foc>.8:B=mix(cv2.resize(B,(s.W,s.H_),interpolation=cv2.INTER_LINEAR),np.tensordot(f32(w),s.sharp.astype(np.float32),1),ss(.8,1.,foc))
        L=np.empty((s.H_,s.W,3),np.float32);B=f32(B);C_.fr_over(P(C),s.W,s.H_,P(B),B.shape[1],B.shape[0],F_(ox*s.u/s.W),F_(oy*s.u/s.H_),P(L));z=mix(1.,float(s.how.get('near',1.)),ss(N['top'],s.b,T)) if N['last'] else 1.
        if z>1.0005:x,y=s.W/2+s.see[0]*s.u,s.H_/2+s.see[1]*s.u;L=cv2.warpAffine(L,np.float64([[z,0,x*(1-z)],[0,z,y*(1-z)]]),(s.W,s.H_),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);np.maximum(L,0,out=L)
        return L
PIECE=Frost
