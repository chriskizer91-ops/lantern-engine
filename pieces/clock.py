"""MIDNIGHT.  an astronomical clock, far too big to understand, driven by the song.

we begin deep inside, so near that only teeth, engraving and light go by, and are drawn back through ring after ring until midnight, when everything lines up.
then the eye sinks down between the rings while the machine comes to rest.  with more than 75 seconds left after midnight the works start again, we travel once or more round
the dial low over the brass, and everything stands at twelve a second time just before the end.  the last ring never fits in the picture.

what you hear              what you see
  a note                   a lamp behind the work at that note's hour (C at twelve, C sharp at one, … B at eleven): a ray through all the openwork, and the stone of that hour glows
                           deep notes are wide and ember red, high ones narrow and pale gold, so a tune can be followed round the dial
  the beat                 the small wheel in the middle turns once; its pin moves the twelve-slotted wheel on by one hour, and the long hand by one minute.  the pin slides in and out, so it swells and arrives and never snaps
  the bar                  the wheel with the big teeth turns once (a few teeth to a beat), and drives
  four bars                the wheel with four times its teeth
  the whole piece          the great wheel at the bottom turns once
  faster or slower         everything turns by the song's own beats, so the machine hurries when the music does
  louder                   more light behind the work
  cymbals, high hits       the gold stars in the blue enamel glint
  midnight                 both hands, the moon (full now), the zodiac and every ring stand exactly at twelve, and light pours through
  strong hits after it     one slow ring of light each, outward through the brass

wishes (how):  midnight=116.03   the second the hands meet.  left out: the biggest moment while the piece is on stage
               deep=.4           how near we begin: the half height of the first view.  (the hour ring has a radius of 5, the last ring of 22)
               moon=60.0         the second the moon begins to fill; it is full at midnight.  left out: when the piece begins
               strikes=0         how many strong hits after midnight send a ring; 0: all of them
               warm=1.           strength of the light behind the work        moonlight=1.   strength of the light on it

the wheels are true: wheels that touch have teeth of one size, stand at the right distance and turn as their numbers of teeth say.  the thin net of lines is a real astrolabe's, for 50 degrees north (Prague), and the
eccentric ring is where the sun's yearly path falls on it."""
from kit import *
C=fast('clock');C.threads(int(os.environ.get('LANTERN_THREADS','1')))
KEYS='kind x y z h a r0 r1 n1 n0 rh ns sw sb pk pn pa pb pw mat sty tx bl q0 q1 bev gain rmin rmax ca sa fog'.split();AT={k:i for i,k in enumerate(KEYS)}
WHEEL,DOME,HAND,STAR,CAM,WIRES=1,2,3,4,5,6;BRASS,SILVER,STEEL,LAPIS,PEARL,STONE,MOON,IRON=range(8);OR=3.68;rad=math.radians           # OR: how far out the moon goes round
def plate(kind,z,h=.06,**k):
    """one part of the clock as a row of numbers.  r0 r1 inner and outer radius, n1 n0 teeth outside and inside, rh ns sw sb hub and spokes (width, bend), pk pn pa pb pw openwork (which, how many, where, how high, how wide), sty engraving"""
    q=dict.fromkeys(KEYS,0.);q.update(kind=kind,z=z,h=h,gain=1.,bev=.012);q.update(k);t=1+2.4/q['n1'] if q['n1'] and kind==WHEEL else 1.
    if kind==WHEEL and q['pk']==2:q['q0'],q['q1']=math.cos(TAU/q['pn']),math.sin(TAU/q['pn'])
    q['rmax']=q['r1']*5. if q['mat']==MOON else q['r0']+q['r1'] if kind==DOME else max(q['r1'],q['r0'])*1.03 if kind==HAND else q['r1']*t
    q['rmin']=q['r0']-q['r1'] if kind==DOME else 0. if kind in(HAND,STAR,CAM) or q['rh'] else q['r0']*(1-2.4/q['n0'] if q['n0'] else 1);return q
def mesh(a1,n1,at,n2,inside=False):
    """the angle of the second wheel, so that its teeth stand in the gaps of the first.  at: the direction from the first middle to the second (inside: from the ring's middle to the wheel in it)"""
    k=(at-a1)*n1/TAU;return at-TAU/n2*(k+.5) if inside else at+math.pi-TAU/n2*(.5-k)
def glide(x,e=.22):
    """0..1 at an even speed, with a soft start and a soft stop"""
    x=min(max(x,0.),1.);return (x*x/(2*e) if x<e else x-e/2 if x<1-e else 1-e-(1-x)**2/(2*e))/(1-e)
def lettering(cells,font,size,h=144,ratio=40.,tilt=0.,spread=0.):
    """names on a strip that is bent round a ring: how far every spot is from the edge of a letter, and smaller and smaller copies for the distance"""
    from PIL import Image,ImageDraw,ImageFont
    w=int(round(h*ratio/32))*32;k=3;im=Image.new('L',(w*k,h*k),0);d=ImageDraw.Draw(im);f=ImageFont.truetype(f'{FONTS}/{font}.ttf',int(size*h*k));n=len(cells);cap=f.getbbox('H');cy=h*k/2-(cap[1]+cap[3])/2
    for i,c in enumerate(cells):
        W=[f.getlength(q) for q in c];sp=spread*size*h*k;tot=sum(W)+sp*(len(c)-1);x=i/n*w*k-tot/2
        for q,l in zip(c,W):
            for o in(0,w*k):d.text((x+o,cy),q,font=f,fill=255)
            x+=l+sp
    m=np.asarray(im);e=lambda a:cv2.distanceTransform(a,cv2.DIST_L2,5);pad=np.concatenate([m[:,-60:],m,m[:,:60]],1);b=(pad>127).astype(np.uint8);D=(e(1-b)-e(b))[:,60:-60];D=cv2.resize(D,(w,h),interpolation=cv2.INTER_AREA)/(k*h);c=cv2.resize(m.astype(np.float32)/255,(w,h),interpolation=cv2.INTER_AREA);P_=[c]
    for _ in range(5):c=cv2.resize(c,(c.shape[1]//2,c.shape[0]//2),interpolation=cv2.INTER_AREA);P_.append(c)
    return np.ascontiguousarray(D,np.float32),np.concatenate([q.ravel() for q in P_]).astype(np.float32),w,h
_kept={}
def once():
    """what never changes: the lettering and the tarnish"""
    if _kept:return _kept
    rom='XII I II III IIII V VI VII VIII IX X XI'.split();mon='IANVARIVS FEBRVARIVS MARTIVS APRILIS MAIVS IVNIVS IVLIVS AVGVSTVS SEPTEMBER OCTOBER NOVEMBER DECEMBER'.split();say='TEMPORA · MVTANTVR · NOS · ET · MVTAMVR · IN · ILLIS · '
    _kept['T']=[lettering(rom,'cg600',1.18,160,TAU*5.07/.806),lettering(mon,'marc',.66,144,TAU*8.24/.806,spread=.13),lettering('ARI TAV GEM CAN LEO VIR LIB SCO SAG CAP AQV PIS'.split(),'marc',.92,112,TAU*2.83/.341,spread=.42),lettering(list(say),'marc',.92,128,TAU*12.9/.924)]
    r=np.random.default_rng(12);f=np.hypot(*np.meshgrid(np.fft.fftfreq(512)*512,np.fft.fftfreq(512)*512));n=np.fft.ifft2(np.fft.fft2(r.standard_normal((512,512)))*(f>0)/np.maximum(f,1)**.95).real;n=(n/n.std()/1.9).astype(np.float32);L=[n]
    while L[-1].shape[0]>4:L.append(cv2.resize(L[-1],(L[-1].shape[0]//2,)*2,interpolation=cv2.INTER_AREA))
    _kept['N']=np.concatenate([q.ravel() for q in L]);C.noise_is(P(_kept['N']));return _kept
class Clock(Piece):
    name='clock';plain='inside an astronomical clock far too big to understand; the song turns the wheels, and at midnight everything lines up'
    eye=dict(ex=1.,bloom=.16,sat=1.02,toe=.010,vig=.30,grain=.010)
    def begin(s):
        q=once();H=s.H;s.T=q['T'];s.tm=float(s.how.get('midnight',H.biggest()));s.tm=min(max(s.tm,s.a+.3*min(s.b-s.a,4.)),s.b-.2);s.meter=int(H.M['meter']);one=H.one;s.tail=s.b-s.tm
        # the machine's own time.  far from midnight it is the song's; the big rings are braked so that they come to rest exactly at twelve
        t=np.arange(s.a-2.,s.b+2.,1/60);c=np.array([H.clock(x) for x in t]);c0=H.clock(s.tm);i=lambda x:np.interp(x,t,np.arange(len(t)));dc=np.diff(c,prepend=c[0]-(c[1]-c[0]));near=min(3.2*one*2,.4*(s.tm-s.a)+.3);s.t=t;bd=np.diff(H.beats[(H.beats>s.a-2)&(H.beats<s.b+2)]);s.teeth=min(max(int(7.4*(np.percentile(bd,10) if len(bd) else one)),2),6)          # teeth to a beat: as many as the eye can follow at thirty pictures a second
        slow=np.array([1-ss(s.tm-near,s.tm,x) for x in t]);s.long=s.tail>75
        if s.long:                                                                                    # a long way to go after midnight: the works start again, and stand at twelve once more at the end
            up,dn=s.tm+one*s.meter*6,s.b-one*s.meter*8;w=np.array([ss(up,up+one*s.meter*4,x)*(1-ss(dn-one*s.meter*4,dn,x)) for x in t]);n=float((dc*w).sum());w*=192*max(1,round(n*.8/192))/max(n,1e-6);slow=slow+w
        g=np.cumsum(dc*slow);s.G_=g-np.interp(s.tm,t,g);fast=np.array([1. if x<s.tm else max(1-.62*ss(0,2.5,x-s.tm),0)*(1-ss(max(s.b-9*one,s.tm+.5*s.tail),s.b-.4,x)) for x in t]) if not s.long else np.array([1-ss(s.b-8*one,s.b-.4,x) for x in t])
        f=np.cumsum(dc*fast);f=f-np.interp(s.tm,t,f);off=round(c0)-c0;s.C_=f+np.array([off*ss(s.tm-4*one,s.tm,x) for x in t])-off                        # whole beats before midnight stay on the beat
        s.beats_=max(c[-1]-c[0],1.);pw=np.array([H.power(x) for x in t[::15]]);pw=np.interp(t,t[::15],pw);d=np.where((t>=s.a)&(t<s.tm),.30+pw**2,0);d=np.cumsum(d);s.p_=d/max(d[-1],1e-9)
        # the strikes: strong hits from midnight on, at least a beat and a half apart
        h=np.concatenate([H.hits['low'],H.hits['snap']]);h=h[(h[:,0]>s.tm-.12)&(h[:,0]<s.b)];K=[]
        for x,v in sorted(h.tolist(),key=lambda e:-e[1]):
            if v>.45 and all(abs(x-y)>max(1.45*one,.62) for y,_ in K):K.append((x,min(v,1.1)))
        top=max([v for _,v in K] or [1]);K=sorted(e for e in K if e[1]>.62*top);n=int(s.how.get('strikes',0));s.K=K[:n] if n else K
        if not any(abs(x-s.tm)<.3 for x,_ in s.K):s.K=[(s.tm,1.)]+s.K
        s.tp=np.array([[D.ctypes.data,c.ctypes.data] for D,c,_,_ in s.T],np.uint64);s.tw=np.array([q[2] for q in s.T],np.int32);s.th=np.array([q[3] for q in s.T],np.int32)
    def at(s,L,T):return float(np.interp(T,s.t,L))
    # ── the machine at second T
    def tick(s,c):
        """what a pin does to a slotted wheel: nothing for most of a beat, then it slides in, carries it one step on and slides out, exactly on the beat"""
        k=math.floor(c+1e-7);psi=(c-k)*TAU+rad(75);psi=psi-TAU if psi>math.pi else psi;l=math.sin(rad(15));g=math.degrees(math.atan2(l*math.sin(psi),1-l*math.cos(psi)))/30 if abs(psi)<rad(75) else (.5 if psi>0 else -.5)
        return k-.5+g+(1 if c-k>.29 else 0),(c-k)*TAU+rad(75)
    def works(s,T):
        g=s.at(s.G_,T);c=s.at(s.C_,T);m=s.meter;turn=lambda n:TAU*n*g/192;st,psi=s.tick(c);bps=1/s.H.one*(1 if T<s.tm else .6);blur=TAU/30*bps*.5;L=[];A=L.append;far=s.at(np.r_[0,np.cumsum(np.diff(s.C_))]/max(s.C_[-1]-s.C_[0],1e-6),T)
        # ── the movement
        A(plate(WHEEL,0.,.10,r0=2.50,r1=2.90,rh=.36,ns=3,sw=.085,sb=.55,a=rad(100),sty=4,q1=120,pw=.034,bev=.02));A(plate(DOME,.02,0,r0=2.70,r1=.066,n1=12,a=rad(90),mat=STONE));A(plate(DOME,.015,0,r0=.265,r1=.030,n1=12,a=rad(90),mat=STONE))
        A(plate(DOME,.03,0,r0=0,r1=.105,n1=1,mat=IRON));A(plate(DOME,.012,0,r0=2.70,r1=.04,n1=12,a=rad(105),mat=STEEL,sty=1,ca=.8,sa=.6))
        d=.78;e=d*math.sin(rad(15));al=rad(-45);D=(d*math.cos(al),d*math.sin(al))                       # the pin and the twelve slots
        A(plate(STAR,-.30,.07,r1=d*math.cos(rad(15)),r0=d-e-.022,n1=12,sw=.0225,q0=d,q1=.150,rh=.07,a=al-rad(15)-rad(30)*st,mat=BRASS,pk=1,pn=6,pa=.33,pb=.085,pw=.62,ca=math.cos(rad(15)),sa=math.sin(rad(15)),bev=.007))
        w=al+math.pi+psi;A(plate(CAM,-.27,.05,x=D[0],y=D[1],a=w,r1=.143,q0=e+.03,q1=.125,mat=IRON,bev=.008));A(plate(DOME,-.25,0,x=D[0]+e*math.cos(w),y=D[1]+e*math.sin(w),r0=0,r1=.021,n1=1,mat=IRON));A(plate(DOME,-.255,0,x=D[0],y=D[1],r0=0,r1=.045,n1=1,mat=BRASS,sty=1,ca=math.cos(w),sa=math.sin(w)))
        A(plate(WHEEL,-.42,.05,x=D[0],y=D[1],a=w,r0=.225,r1=.290,rh=.075,ns=5,sw=.013,sb=.9,mat=BRASS,bl=blur,bev=.006))
        n=s.teeth;n1=n*m;n2=4*n1;mo=2.5/(n1+n2)*2;r1,r2=mo*n1/2,mo*n2/2;pc=(-.55,-.25);at=rad(35);b=(pc[0]+2.5*math.cos(at),pc[1]+2.5*math.sin(at));ab=-TAU*c/m;ap=mesh(ab,n1,at+math.pi,n2)
        A(plate(WHEEL,-.70,.14,x=b[0],y=b[1],a=ab,r0=r1*.60,r1=r1,n1=n1,rh=r1*.22,ns=4,sw=.030,sb=.35,mat=BRASS,bl=blur/m,bev=.012));A(plate(DOME,-.66,0,x=b[0],y=b[1],r0=0,r1=.05,n1=1,mat=STEEL,sty=1,ca=math.cos(ab),sa=math.sin(ab)))
        A(plate(WHEEL,-.74,.09,x=pc[0],y=pc[1],a=ap,r0=r2*.80,r1=r2,n1=n2,rh=.30,ns=6,sw=.055,sb=.6,mat=BRASS,bev=.012));A(plate(DOME,-.70,0,x=pc[0],y=pc[1],r0=.20,r1=.030,n1=6,a=ap,mat=STEEL,sty=1,ca=1,sa=0))
        gw=-TAU*far;gc=(.45,-.40);a3=rad(158);N,M=120,15;R=2.36;r=R*M/N;A(plate(WHEEL,-1.12,.10,x=gc[0],y=gc[1],a=gw,r0=R*.74,r1=R,n1=N,rh=.5,ns=8,sw=.06,sb=-.4,pk=4,pn=40,pa=R*.83,pb=.085,mat=SILVER,bev=.012,fog=.10))
        A(plate(WHEEL,-1.10,.16,x=gc[0]+(R+r)*math.cos(a3),y=gc[1]+(R+r)*math.sin(a3),a=mesh(gw,N,a3,M),r0=.07,r1=r,n1=M,rh=.12,mat=STEEL,bev=.012,q0=.03))
        A(plate(WHEEL,-1.62,.12,r0=0,r1=3.3,rh=.1,mat=PEARL,sty=5,pk=1,pn=7,pa=1.70,pb=.86,pw=.80,a=rad(10),bev=.02,fog=.12))
        # ── the sky
        A(plate(WHEEL,.10,.14,r0=2.95,r1=4.42,a=0,mat=LAPIS,sty=6,pw=1.,ca=math.cos(turn(-2)),sa=math.sin(turn(-2)),bev=.02));Re=4.42/math.tan(rad(45+23.44/2));A(plate(WIRES,.24,0.,r0=2.93,r1=4.44,sw=.0062,q1=Re,ca=math.cos(rad(50)),sa=math.sin(rad(50)),mat=BRASS))
        z=rad(90)+turn(3);A(plate(WHEEL,.60,.09,x=Re*math.tan(rad(23.44))*math.cos(z),y=Re*math.tan(rad(23.44))*math.sin(z),a=z-rad(90),r0=2.60,r1=Re/math.cos(rad(23.44)),mat=BRASS,sty=3,tx=2,bev=.018))
        mz=rad(90)+turn(-5);A(plate(HAND,.92,.03,a=mz,r1=OR-.40,r0=.7,sw=.016,rh=.10,sty=2,ca=math.cos(mz),sa=math.sin(mz),mat=STEEL,bev=.006));new=s.how.get('moon');ph=rad(180)*(ss(0,1,s.at(s.p_,T) if new is None else (T-float(new))/max(s.tm-float(new),1.))-1)*.97 if T<s.tm else 0.
        A(plate(DOME,.98,0.,x=OR*math.cos(mz),y=OR*math.sin(mz),r0=0,r1=.44,n1=1,mat=MOON,q0=ph,ca=math.cos(rad(-14)),sa=math.sin(rad(-14))))
        # ── the hours and the hands.  one beat is one minute
        A(plate(WHEEL,.42,.24,r0=4.46,r1=5.76,mat=SILVER,sty=1,tx=0,bev=.03));A(plate(WHEEL,.52,.2,r0=5.80,r1=6.16,mat=STEEL,sty=0,bev=.03));A(plate(DOME,.55,0,r0=5.98,r1=.105,n1=12,a=rad(90),mat=STONE));A(plate(DOME,.53,0,r0=5.98,r1=.045,n1=12,a=rad(105),mat=BRASS,sty=1,ca=.6,sa=.8))
        on=T<s.tm or s.long;ml=rad(90)-TAU*(st if on else 0)/60;hh=rad(90)-TAU*(c if on else 0)/720
        A(plate(HAND,1.30,.035,a=ml,r1=5.52,r0=1.35,sw=.050,rh=.17,sty=0,q0=OR,q1=.60,pw=.021,ca=math.cos(ml),sa=math.sin(ml),mat=IRON,bev=.008));A(plate(HAND,1.16,.035,a=hh,r1=4.40,r0=1.0,sw=.056,rh=.20,sty=1,q0=OR,q1=.50,pw=.028,ca=math.cos(hh),sa=math.sin(hh),mat=BRASS,bev=.008));A(plate(DOME,1.33,0,r0=0,r1=.10,n1=1,mat=BRASS))
        # ── the great rings
        A(plate(WHEEL,1.0,.24,r0=6.24,r1=7.62,a=turn(-2),pk=2,pn=36,pa=6.93,pb=.60,pw=.040,bev=.022));A(plate(WHEEL,1.5,.34,r0=7.70,r1=9.02,a=turn(1),mat=STEEL,sty=2,tx=1,bev=.035))
        A(plate(WHEEL,2.2,.50,r0=9.12,r1=11.60,a=turn(-1),pk=3,pn=36,pa=10.36,pb=.98,pw=.66,bev=.045));A(plate(WHEEL,2.6,.3,r0=11.66,r1=12.20,mat=STEEL,bev=.04));A(plate(DOME,2.64,0,r0=11.93,r1=.17,n1=12,a=rad(90),mat=STONE))
        A(plate(WHEEL,3.0,.4,r0=12.26,r1=13.66,a=turn(1),mat=SILVER,sty=7,tx=3,bev=.04));A(plate(WHEEL,4.0,.8,r0=13.9,r1=16.1,n1=168,a=turn(-1),pk=1,pn=84,pa=14.8,pb=.55,pw=.55,bev=.05));A(plate(WHEEL,5.4,.6,r0=17.2,r1=22.,a=0,mat=LAPIS,sty=6,pw=1.15,ca=math.cos(turn(1)),sa=math.sin(turn(1)),bev=.08))
        # ── what turns in the dark behind them: six wheels in a circle, each driving the next, and one that holds them all
        n1,n2=104,76;k=TAU*g/96;ang=k
        for i in range(6):
            q=rad(30+60*i);N,R=(n1,5.2) if i%2==0 else (n2,3.8);a=k if i%2==0 else 0
            if i%2:a=mesh(k,n1,rad(30+60*(i-1))+rad(120),n2)
            A(plate(WHEEL,-1.3,.35,x=9*math.cos(q),y=9*math.sin(q),a=a,r0=R*.80,r1=R,n1=N,rh=R*.16,ns=7 if i%2==0 else 5,sw=R*.042,sb=.5 if i%2==0 else -.5,mat=BRASS,bev=.03,fog=.34))
        A(plate(WHEEL,-3.4,.6,a=-gw*.5,r0=12.2,r1=14.6,n1=140,rh=5.0,q0=4.3,ns=10,sw=.34,mat=BRASS,bev=.05,fog=.55));A(plate(WHEEL,-3.1,.35,a=gw*2,r0=2.2,r1=2.95,n1=60,rh=.55,ns=5,sw=.13,sb=.5,mat=BRASS,bev=.03,fog=.45));return sorted(L,key=lambda q:-q['z'])
    # ── light
    def rays(s,T):
        """the sounding notes: light round the circle, and the glow of the twelve stones"""
        k=s.H.keys(T,.10);n=720;o=np.zeros((n,3),np.float32);J=np.zeros((12,3),np.float32);x=np.arange(n)/n*12
        for i in np.nonzero(k>.05)[0]:
            v=float(k[i])**1.25;h=min(max((i-36)/48,0),1);c=mix(rgb('#ff8232'),rgb('#ffdfae'),h)*np.array([1.,1.,1.],np.float32);w=mix(.36,.13,h);d=np.abs((x-i%12+6)%12-6);o+=(np.exp(-(d/w)**2)+.07*np.exp(-(d/(w*3.2))**2))[:,None]*c*v*1.7;J[i%12]=np.maximum(J[i%12],c*v*3.4)
        return o,J
    def pool(s,T):return rad(140)-1.1*s.H.far(T)
    def view(s,T):
        """where the eye is.  (middle, half height of the view, tilt, from which side, roll)"""
        V0,V1=float(s.how.get('deep',.4)),7.7;on=s.tm-s.a
        if T<=s.tm:
            p=s.at(s.p_,T);u=1-ss(0,1,p);V=math.exp(mix(math.log(V0),math.log(V1),.75*ss(0,1,p)+.25*(1-(1-p)**2)));k=V*(.42*u**.8+1.15*(1-ss(0,.24,p)));be=rad(-45)+max(1.9,on/70)*p
            return (k*math.cos(be),k*math.sin(be),mix(-.35,.3,p)),V,rad(44)*u**.8,rad(215)+max(2.4,on/45)*p,rad(-38)*u
        f=min((T-s.tm)/max(s.tail,1e-6),1);few=min(s.tail/9,1);e=ss(.10,1.,f)*few;V=V1*(1+few*(.27*math.sin(math.pi*ss(0,1,f)**.8)-.06*ss(.4,1,f)));tilt=rad(53 if s.W>=s.H_ else 43)*e;r=V*.50*e;z=.3+e;side=rad(-90)
        q=ss(.06,.32,f)*(1-ss(.70,.96,f)) if s.long else .62*few*ss(.25,1.,f)                              # down between the rings.  with time for it: once round or more, and out again
        if s.long:side+=TAU*max(1,round(s.tail/130))*glide((f-.05)/.9)
        V=math.exp(mix(math.log(V),math.log(2.9),q));tilt=mix(tilt,rad(51),q);r=mix(r,8.4+1.7*math.sin(TAU*2*f)*s.long,q);z=mix(z,1.5,q)
        return (r*math.cos(side),r*math.sin(side),z),V,tilt,side,math.atan2(-math.cos(side),-math.sin(side))
    def light(s,T):
        H=s.H;aft=T-s.tm;p=s.at(s.p_,T);g=np.zeros(80,np.float32);(tx,ty,tz),V,tilt,side,roll=s.view(T);f=.46;D=V/f;tg=np.array([tx,ty,tz]);to=np.array([math.sin(tilt)*math.cos(side),math.sin(tilt)*math.sin(side),math.cos(tilt)]);cam=tg+D*to;fw=-to;up=np.array([math.sin(roll),math.cos(roll),0.]);rt=np.cross(fw,up);rt/=np.linalg.norm(rt);up=np.cross(rt,fw)
        g[0:3]=cam;g[3:6]=rt;g[6:9]=up;g[9:12]=fw;loud=H.loud(T,.25);wa=float(s.how.get('warm',1.));open_=ss(-.9,0.05,aft)*(1-.80*ss(.3,5.,aft));unit=lambda *v:np.array(v)/np.linalg.norm(v);l1=unit(-.62+.25*p,.60,.80);l2=unit(.80,-.45,.42);g[12:14]=l1[:2]/l1[2]*.8;g[15:18]=l1;g[18:21]=l2;mo=float(s.how.get('moonlight',1.));dim=1-.72*ss(-.9,.05,aft)*(1-.28*ss(.5,6.,aft));g[21:24]=rgb('#d6e0ff')*1.9*mo*dim;g[24:27]=rgb('#7fa4ff')*.42*mo*dim;pc=tg[:2]+V*mix(.25,.42,p)*np.array([math.cos(s.pool(T)),math.sin(s.pool(T))]);g[51:53]=pc;g[53]=1/(V*mix(1.15,.95,min(p*3,1)));g[54]=.07
        warm=rgb('#ffbf74')*wa
        g[30:33]=rgb('#dfe8ff')*.85;g[33]=.06+.35*open_;g[34]=V*mix(.030,.012,p);g[35]=D;g[36]=min(H.high(T,.16),1);g[37]=.10*D;g[38]=-7.;g[39]=99;g[41]=1/V;g[42]=.03+.34*loud**2+3.6*open_;g[43]=1/(V*mix(.34,.44,open_));g[44]=.004+.010*loud+.035*open_;g[55]=.30/(1+3*open_);g[56]=1.;g[45:48]=warm;g[48:51]=rgb('#ffc070')*wa;g[60:64]=s.cx,s.cy,f/s.u,T*.004
        nr=512;R=np.linspace(0,26,nr);wv=np.zeros(nr);g[40]=(nr-1)/26
        for x,v in s.K:
            a=T-x
            if 0<=a<7:rr=.2+3.9*a**.92;x=R-rr;wv+=v*np.where(x>0,np.exp(-(x/(.10+.03*a))**2),.72*np.exp(-(x/(.12+.04*a))**2)+.28*np.exp(x/(.55+.15*a)))*3.4*ss(0,.10,a)*math.exp(-a/3.0)
        o,J=s.rays(T);PL=f32([[q[k] for k in KEYS] for q in s.works(T)]);L=np.empty((s.H_,s.W,3),np.float32);S=np.empty((s.H_,s.W,3),np.float32);wv=f32(wv);o=f32(o);J=f32(J)
        C.draw(P(L),P(S),s.W,s.H_,P(g),len(PL),P(PL),len(s.T),P(s.tp),P(s.tw),P(s.th),P(o),len(o),P(wv),nr,P(J))
        # the shafts: what came through goes on through the dust, away from a lamp far below the middle
        w,h=max(s.W//4,32),max(s.H_//4,32);A=f32(cv2.resize(S,(w,h),interpolation=cv2.INTER_AREA));B=np.empty_like(A);q=np.array([0,0,-6.])-cam;zz=max(float(q@fw),.1);x0=(s.cx+float(q@rt)/zz/f*s.u)/s.W*w;y0=(s.cy-float(q@up)/zz/f*s.u)/s.H_*h;C.shafts(P(A),P(B),w,h,F_(x0),F_(y0),F_(.62),F_(.93))
        return L+cv2.resize(A,(s.W,s.H_),interpolation=cv2.INTER_CUBIC).clip(0)*(.55+.5*open_)
PIECE=Clock
