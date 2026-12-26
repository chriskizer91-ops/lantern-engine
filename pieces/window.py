"""the window: a cathedral rose window that is secretly a keyboard.

twelve petals are the twelve notes, laid out by fifths like the hours on a clock (C on top, then G D A E B F# C# G# D# A# F),
so notes that belong together sit side by side.  seven rings are the seven octaves: high notes small, near the middle, deep notes huge, far out.

   you hear                                  you see
   a note                                    sunlight finds its own pane of glass, runs over it, and a shaft of that colour falls into the dark nave
   a chord                                   its shape: neighbours for a sweet one, scattered for a bitter one
   the same note in any octave               the small foil of that petal round the eye of the window: the chord in miniature
   how loud it all is                        the white eye in the middle
   the pedal, the deep notes, low drums      haze fills the nave, so the shafts grow thick
   snare and cymbals                         the dust glitters
   the harmony of the last bars              a low light stays in the petals that have been sounding, and they are the ones that fill when the sun comes
   the biggest moment                        the sun stands exactly behind the window and all of its glass is lit

the story: one pane so near that you cannot tell what it is.  the music pulls the camera back (further when it is strong) past rib after rib, the light of each
note throwing the stone round it into relief.  at the biggest moment the whole window is there, with the sun behind it.  then the sun climbs, and the window
lies down on the floor.  on a long song the camera goes visiting in between: down to the colours on the flagstones, and up close to the glass that is sounding.

wishes (s.how):  sun='#ffe2b8' the colour of the sun     haze=1. how thick the air is      close=1. how near it begins (2 = twice as near)
                 first=None    the note the first look rests on, 0..11 from C (else the one that sounds first)      dust=1."""
from kit import *
C_=fast('window');C_.threads(int(os.environ.get('LANTERN_THREADS','1')))
GROW=1.36;RB=[.046]+[GROW**-(7-i) for i in range(8)]+[1.10]          # where the rings begin: eye, octave 7 … octave 1, beads
L0=math.log(.018);NP=512;ST=math.pi/12/NP;NR=math.ceil((math.log(1.34)-L0)/ST/16)*16;RIB=.0135;SPREAD=math.pi/6
# ── drawing the window, once.  every shape gives: distance to its edge (below 0 inside), distance to the nearest lead, kind of glass, a number for each piece, paint
FIELD,BORDER,FLOWER,GEM,OTHER=range(5)
line=lambda d,w:np.clip(1.5-np.abs(d)/np.asarray(w),0,1)
def pick(o):
    """the nearest of several openings wins"""
    d=np.stack([q[0] for q in o]);i=d.argmin(0)[None];return [np.take_along_axis(np.stack([np.broadcast_to(np.asarray(q[k],np.float32),d.shape[1:]) for q in o]),i,0)[0] for k in range(5)]+[i[0]]
def diaper(x,y,s):
    """small painted rings side by side, the old way of filling a ground"""
    f=np.sin(x/s*math.pi)*np.sin(y/s*math.pi);return np.maximum(line(np.abs(f)-.42,.13),line(np.abs(f)-.98,.05))
def rosette(px,py,R,n=8,foils=0,turn=0.):
    """a round light with a flower in it"""
    q=np.hypot(px,py);th=np.arctan2(py,px)+turn;seg=lambda n,o=0.:((th/TAU*n+o)%1-.5)*TAU/n;num=lambda n,o=0.:np.floor((th/TAU*n+o)%n)
    if foils:a=seg(foils);d=np.minimum(np.hypot(q*np.cos(a)-.60*R,q*np.sin(a))-.40*R,q-.70*R)
    else:d=q-R
    e=.17*R;ins=d>-e;m=n*2;lead=np.minimum(np.abs(d+e),np.where(ins,np.abs(q*np.sin(seg(m))),9.));R1=R-e
    if foils:R1=.69*R;ins=q>R1;lead=np.minimum(np.abs(q-R1),np.where(ins,np.abs(q*np.sin(seg(foils,.5))),9.));m=foils
    a=seg(n);rp=.62*R1;pw=min(rp*math.sin(math.pi/n)*.98,.34*R1);dp=np.hypot(q*np.cos(a)-rp,q*np.sin(a))-pw;core=.27*R1
    lead=np.where(ins,lead,np.minimum.reduce([lead,np.abs(dp),np.abs(q-core),np.where((dp>0)&(q>core),np.abs(q*np.sin(seg(n,.5))),9.)]))
    c=np.where(ins,BORDER,np.where(q<core,GEM,np.where(dp<0,FLOWER,np.where(q<rp,OTHER,FIELD))));k=np.where(ins,num(m)+40,np.where(q<core,1,np.where(dp<0,num(n)+2,np.where(q<rp,num(n,.5)+20,num(n,.5)+30))))
    pearl=np.hypot((seg(m*3))*(R-e/2),d+e/2)-.27*e;pa=np.where(ins,np.clip(pearl/(.07*e)+.5,0,1)*.93,0.)
    if foils:b_=seg(foils);l_=np.hypot(q*np.cos(b_)-.80*R,q*np.sin(b_));pa=np.where(ins,np.maximum.reduce([line(d+.030*R,.010*R),line((-d/R*30)%1-.5,.16)*np.clip((.17*R+d)/(.06*R),0,1)*.7,line(q*np.sin(b_),.008*R)*(q>.74*R)*(q<.90*R),line(np.abs(q*np.sin(b_))-.10*R*np.sin(np.clip((q/R-.72)/.17,0,1)*math.pi),.009*R)*(q>.72*R)*(q<.89*R),.30*np.clip((l_-.06*R)/(.26*R),0,1)]),0.)
    r_=(q*np.cos(a)-rp)/pw;t_=np.abs(q*np.sin(a))/pw;leaf=t_-.62*(1-r_*r_).clip(0,1)*(1-.25*r_);vein=np.maximum.reduce([line(t_,.035)*(r_<.7),line(((r_-t_*.9)*4.2)%1-.5,.11)*(leaf<0)*.8,line(leaf,.045)]);wash=.38*np.clip(.5-r_*.6,0,1)
    pa=np.where((dp<0)&~ins&(q>core),np.clip(wash+vein*.85,0,.93),pa);pa=np.where(q<core,np.maximum.reduce([line(q-core*.80,.014*R),line(q-core*.34,.012*R),line(np.abs(q*np.sin(seg(6)))-.30*(q-core*.34)*(1-(q-core*.34)/(core*.46)),.010*R)*(q>core*.34)*(q<core*.8)])*.8,pa)
    pa=np.where((dp>0)&(q>core)&~ins,diaper(px,py,R*.085)*.62,pa);return [d,lead,c,k,pa]
def lancet(r,p,c,half,lo,hi,head='point',b=RIB):
    """a tall light with a pointed or three-leaved head, and a chain of small medallions in it"""
    x=r*np.cos(p-c);y=r*np.sin(p-c);w=lambda x:(x*math.sin(half)-b)/math.cos(half);top=hi-b*.9
    if head=='point':
        a=top
        for _ in range(6):W=w(a);a=top-W*math.sqrt(2*1.35-1)
        k=1.35*W;d=np.where(x>a,np.hypot(x-a,np.abs(y)+k-W)-k,np.maximum(np.abs(y)*math.cos(half)-x*math.sin(half)+b,lo+b-r))
    else:
        W=w(top-.05);a=top-1.62*W;d=np.minimum.reduce([np.maximum.reduce([np.abs(y)*math.cos(half)-x*math.sin(half)+b,lo+b-r,x-a]),np.hypot(x-(top-.60*W),y)-.60*W,np.hypot(x-(a+.10*W),np.abs(y)-.46*W)-.54*W])
    e=.21*W;ins=d>-e;wi=W-e;lb=lo+b+e;N=max(round((a-lb)/(1.95*wi)),1);P=(a-lb)/N;s=(x-lb)/P;cap=x>a;ins&=~cap;s=np.where(cap,N+.5+(x-(a+.50*W if head=='point' else top-.62*W))/P,s);i=np.where(cap,N,np.floor(s).clip(0,N-1));f=(s-i-.5)*P;q=np.hypot(f,y);Q_=np.where(cap,.42*W,.80*wi);dc=q-Q_;dd=np.abs(f)+np.abs(y)-.5*Q_;st=P/4-np.abs(((x-lb)/P*2)%1-.5)*P/2
    lead=np.where(ins,np.minimum(np.abs(d+e),st),np.minimum.reduce([np.where(cap,9.,np.abs(d+e)),np.abs(dc),np.where(dc>0,np.minimum(np.abs(x-a),np.where(i<N,P/2-np.abs(f),9.)),9.),np.where(dc<0,np.abs(dd)*.707,9.)]))
    c_=np.where(ins,BORDER,np.where(dd<0,GEM,np.where(dc<0,FLOWER,FIELD)));sd=y>0;k=np.where(ins,np.floor(s*2+.5)*2+sd+60,np.where(dc<0,i*3+(dd<0),np.floor(s+.5)*2+sd+30))
    pearl=np.hypot(((s*8)%1-.5)*P/8,d+e/2)-.24*e;pa=np.where(ins,np.clip(pearl/(.07*e)+.5,0,1)*.93,0.);an=np.arctan2(y,f);pr=((q-.5*Q_)/(.5*Q_)).clip(0,1);pt=np.abs(q*np.sin(((an/TAU*8)%1-.5)*TAU/8))/W;pet=np.maximum(line(pt-.20*np.sin(math.pi*pr),.012)*.8,.30*(1-pr))
    pa=np.where((dc<0)&(dd>0)&~ins,np.maximum(pet,line(dc+.10*wi,.022*W)*.6),pa);pa=np.where((dd<0)&~ins,np.maximum(line(q-.12*wi,.014*W),line(dd+.08*wi,.012*W))*.8,pa);pa=np.where((dc>0)&~ins,diaper(x+y,x-y,W*.17)*.62,pa);return [d,lead,c_,k,pa]
def gusset(r,p,lo,hi,R,xc,b=RIB,cut=None):
    """what is left of a cell beside a round light"""
    q=np.hypot(r*np.cos(p)-xc,r*np.sin(p));d=np.maximum.reduce([lo+b-r,r-hi+b,r*np.sin(p-math.pi/12)+b,R+2*b*.92-q]);mid=np.abs(r-(lo+hi)/2)*1.;e=.012;ins=d>-e;lead=np.minimum(np.abs(d+e),np.where(ins,9.,mid));up=r>(lo+hi)/2
    q2=np.hypot(r-(lo+hi)/2-np.where(up,1,-1)*(hi-lo)*.28,r*(p-math.pi/12)+.042)-.016;lead=np.minimum(lead,np.where(ins,9.,np.abs(q2)));return [d,lead,np.where(ins,BORDER,np.where(q2<0,FLOWER,OTHER)),np.where(ins,up+5,np.where(q2<0,up+1,up+3)),np.where(ins,.35,np.where(q2<0,line(q2+.006,.0012)*.8,diaper(r*np.cos(p-math.pi/12),r*np.sin(p-math.pi/12),.017)*.50+.30*np.clip(1+d/.045,0,1)))]
def ring(j,r,p):
    """one twelfth of one ring, folded in the middle.  r is measured so that the ring's own middle is 1, p is the angle from the petal's axis, 0..15 degrees"""
    lo,hi=GROW**-.5,GROW**.5;x=r*np.cos(p);y=r*np.sin(p);dg=math.pi/180
    if j==1:return pick([rosette(r*np.cos(p-7.5*dg)-1.035,r*np.sin(p-7.5*dg),.105,6),lancetless(r,p,lo)])
    if j==2:return pick([rosette(x-1.0,y,.140,8,foils=4,turn=math.pi/4),gusset(r,p,lo,hi,.128,1.0)])
    if j==3:return pick([lancet(r,p,0,5*dg,lo,hi),lancet(r,p,10*dg,5*dg,lo,hi)])
    if j==4:return pick([rosette(x-1.0,y,.140,12,foils=8),gusset(r,p,lo,hi,.140,1.0)])
    if j==5:return pick([lancet(r,p,3.75*dg,3.75*dg,lo,hi-.075,'leaf'),lancet(r,p,11.25*dg,3.75*dg,lo,hi-.075,'leaf'),rosette(r*np.cos(p-7.5*dg)-1.112,r*np.sin(p-7.5*dg),.043,5),rosette(x-1.135,y,.018,4),rosette(r*np.cos(p-15*dg)-1.135,r*np.sin(p-15*dg),.018,4)])
    if j==6:return pick([rosette(x-1.0,y,.141,12,foils=6,turn=math.pi/6),gusset(r,p,lo,hi,.136,1.0)])
    if j==7:return pick([lancet(r,p,k*3.75*dg,3.75*dg if k%4 else 3.75*dg,lo,hi-.02,'leaf') for k in(1,3)])
def lancetless(r,p,lo):
    """the little drops between the round lights of the smallest ring"""
    d0=math.pi/180;a=[]
    for c in(0,15*d0):x=r*np.cos(p-c);y=np.abs(r*np.sin(p-c));q=np.hypot(x-.915,y)-.026;a.append([q,np.minimum(np.abs(q+.007),9),np.where(q>-.007,BORDER,GEM),np.full(r.shape,c*10+3),np.where(q>-.007,.3,0.)])
    return [np.where(a[0][0]<a[1][0],u,v) for u,v in zip(*a)]
def bake():
    """-> distance to stone, lead, paint, and which piece of glass, on a sheet: rows = log of the distance from the middle, columns = angle from a petal's axis"""
    R=np.exp(L0+(np.arange(NR)+.5)*ST).astype(np.float32);p=((np.arange(NP)+.5)*ST).astype(np.float32);ds=np.ones((NR,NP),np.float32)*.3;F=np.zeros((NR,NP,3),np.float32);F[...,0]=.3;I=np.zeros((NR,NP),np.uint32)
    for j in range(0,10):
        a,b=(RB[j],RB[j+1]) if j<9 else (0.,RB[0]);i=np.where((R>=a)&(R<(b if j!=8 else 9)))[0];g=lambda r:np.meshgrid(r,p,indexing='ij')
        if j==9:m=1.;r,q=g(R[i]);o=rosette(r,np.float32(0)*q,.040,12);th=q;w=np.hypot(r*np.cos(q)-.0255,r*np.sin(q))-.0060;v=np.hypot(r*np.cos(q-math.pi/12)-.0165,r*np.sin(q-math.pi/12))-.0036;u=r-.0095;rim=r>.0345;o=pick([[r-.0405,np.minimum.reduce([np.abs(r-.0345),np.where(rim,np.abs(r*np.sin(np.abs(q-math.pi/24)-math.pi/24)),9.),np.where(rim,9.,np.abs(w)),np.where(rim,9.,np.abs(v)),np.abs(u),np.where((w>0)&(v>0)&(u>0)&~rim,r*np.sin(math.pi/12-q),9.)]),np.where(rim,BORDER,np.where(u<0,GEM,np.where(w<0,FLOWER,np.where(v<0,OTHER,FIELD)))),np.where(rim,1+(q>math.pi/12),np.where(u<0,3,np.where(w<0,4,5))),np.where(rim,np.clip((np.hypot(r-.0375,r*np.sin((q/(math.pi/36)%1-.5)*math.pi/36))-.0010)/.0004+.5,0,1)*.9,np.where(u<0,np.maximum(line(r-.0075,.0003),line(np.abs(r*np.sin((q/(math.pi/12)%1-.5)*math.pi/12))-.0004,.00025)*(r>.003)*(r<.0075))*.8,np.where(w<0,np.maximum(line(w+.0014,.00025),line(r*q,.0002))*.8,.25)))]])
        elif j==0:r,q=g(R[i]);m=1.;o=pick([rosette(r*np.cos(q)-.080,r*np.sin(q),.0185,6),[np.hypot(r*np.cos(q-math.pi/12)-.1035,r*np.sin(q-math.pi/12))-.0072,np.full(r.shape,.3,np.float32),GEM,1,0.]])
        elif j==8:m=1.;r,q=g(R[i]);k=np.floor(q/(math.pi/36));o=pick([rosette(r*np.cos(q-c)-1.05,r*np.sin(q-c),.034,6) for c in(math.pi/72,3*math.pi/72,5*math.pi/72)])
        else:m=math.sqrt(a*b);r,q=g(R[i]/m);o=ring(j,r,q);o[0]=np.minimum(o[0],RIB+np.minimum(r-GROW**-.5,GROW**.5-r))      # every ring ends in a rib of its own
        o=[np.asarray(v,np.float32) for v in o];lead=np.where(o[0]>0,np.abs(r*np.sin(math.pi/12-q)),o[1]);ds[i]=o[0]/r;F[i,:,0]=lead/r;F[i,:,1]=o[4];F[i,:,2]=np.where(o[2]==BORDER,.62,.16)
        I[i]=o[2].astype(np.uint32)|((15 if j==9 else j)<<4)|(((o[3]+7*o[5]).astype(np.int64)&255).astype(np.uint32)<<8)
    return ds,F,I
def noise(n,beta,lo,hi,aniso=1.,seed=0):
    """soft noise that fits onto itself on all sides"""
    r=np.random.default_rng(seed);f=np.fft.fftfreq(n)*n;x,y=np.meshgrid(f,f);k=np.hypot(x*aniso,y/aniso);a=np.where((k>=lo)&(k<=hi),np.maximum(k,1e-3)**-beta,0);z=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*a).real;return (z/z.std()).astype(np.float32)
def sheets(n=1024):
    """a sheet of old glass and a face of old stone"""
    r=np.random.default_rng(5);th=.62*noise(n,1.3,1,60,2.2,1)+.5*noise(n,1.6,1,200,1.,2)+.12*noise(n,.6,20,300,3.,3);bub=np.zeros((n,n),np.float32);scr=np.zeros((n,n),np.float32)
    for k in range(420):
        x,y=r.random(2)*n;a=(1.2+5.5*r.random()**5);b=a*(1.3+2.2*r.random()**2);w=int(b*2+4);yy,xx=np.mgrid[-w:w+1,-w:w+1];q=np.sqrt((xx/a)**2+(yy/b)**2);v=.45*np.exp(-((q-.35)/.45)**2)-.50*np.exp(-((q-1)/.24)**2);ix=(xx+int(x))%n;iy=(yy+int(y))%n;bub[iy,ix]+=v
    big=np.zeros((2*n,2*n),np.float32)
    for k in range(150):
        x,y=r.random(2)*n+n/2;a=r.normal(.5,.5)+(1.6 if k%4==0 else 0);l=n*(.03+.42*r.random()**3);b=r.normal(0,.35);t=np.linspace(0,1,24);px=x+np.cumsum(np.cos(a+b*t))*l/24;py=y+np.cumsum(np.sin(a+b*t))*l/24;cv2.polylines(big,[np.round(np.c_[px,py]*16).astype(np.int32)],False,float(.25+.75*r.random()**2),1,cv2.LINE_AA,4)
    scr=np.maximum.reduce([big[:n,:n],big[n:,:n],big[:n,n:],big[n:,n:]])
    grime=np.clip(.30+.28*noise(n,1.2,2,200,1.,7),0,1)*np.clip(.8+.3*noise(n,.4,60,500,1.,8),0,1.4);g=np.stack([np.clip(th*.8,-2,2),bub,scr,np.clip(grime,0,1)],-1).astype(np.float32)
    h=noise(n,1.5,2,400,1.,11)+.35*noise(n,.7,40,500,1.,12);pit=np.clip(noise(n,.9,30,400,1.,13)-1.7,0,1.5);h=h-1.2*pit;dx=(np.roll(h,-1,1)-np.roll(h,1,1));dy=-(np.roll(h,-1,0)-np.roll(h,1,0));k=.55/(dx.std()+1e-6);s=np.stack([-dx*k,-dy*k,np.clip(.7*noise(n,1.4,1,40,1.,14)+.4*noise(n,.5,60,500,1.,15),-2,2),np.clip(pit,0,1)],-1).astype(np.float32);return g,s
FLOOR=-1.50;C_dust=3+9+4+3+2+1+3+2+3+1+1+3+1
PIERS=f32([(sx*1.66+.092*math.cos(k*TAU/12),zz+.092*math.sin(k*TAU/12),.013 if k%3 else .024) if k<12 else (sx*1.66,zz,.085) for zz in(.34,1.10,1.86,2.62) for sx in(-1,1) for k in range(13)])
def rock(n=64):
    """a cube of stone, the same on opposite sides: slopes in three directions, and tone"""
    f=np.fft.fftfreq(n)*n;x,y,z=np.meshgrid(f,f,f,indexing='ij');k=np.sqrt(x*x+y*y+z*z);w=np.fft.fftn(np.random.default_rng(3).standard_normal((n,n,n)));b=lambda p,lo,hi:np.fft.ifftn(w*np.where((k>=lo)&(k<=hi),np.maximum(k,1)**-p,0)).real
    h=b(1.6,3,22);h/=h.std();h=h-.9*np.clip(-h-1.1,0,2);t=b(1.1,2,24);t/=t.std();g=[(np.roll(h,-1,a)-np.roll(h,1,a)) for a in(2,1,0)];q=g[0].std()+1e-6;return np.stack([-g[0]/q*.5,-g[1]/q*.5,-g[2]/q*.5,t*.6],-1).astype(np.float32)
_ready={}
def ready():
    """the drawing, the sheets and the small map are the same for every song: made once per worker"""
    if _ready:return _ready
    ds,F,I=bake();C_.drawing(P(np.ascontiguousarray(ds)),P(np.ascontiguousarray(F)),P(np.ascontiguousarray(I)),NR,NP,F_(L0),F_(ST));g,s=sheets();C_.sheet(0,P(np.ascontiguousarray(g)),1024);C_.sheet(1,P(np.ascontiguousarray(s)),1024);C_.rock(P(np.ascontiguousarray(rock())))
    # colours: what each kind of glass lets through, as logarithms, so thicker glass is deeper glass
    base=NOTE/NOTE.max(1,keepdims=True);blue=np.array([.016,.062,.62],np.float32);ruby=np.array([.95,.03,.03],np.float32);white=np.array([1.,.86,.62],np.float32);col=np.zeros((109,5,3),np.float32)
    for ring_ in range(9):
        for q in range(12):
            c=base[(q*7)%12];deep=c**2.2;deep=deep*(.17/lum(deep))**.38;deep=deep/max(deep.max(),1);cool=c[2]>c[0];oth=ruby if cool else blue
            col[ring_*12+q]=np.log(np.clip([deep,mix(deep,blue,.40)*.8,(c**1.5)*(.30/lum(c**1.5))**.30,mix(c**.9,white,.30)*.9,mix(deep,oth,.90)*.62],2e-3,1))
    col[96:108]=np.log(np.clip([[.10,.20,.62],[.2,.25,.5],[.12,.26,.75],[.8,.8,.7],[.3,.08,.3]],2e-3,1))
    col[108]=np.log(np.array([[.62,.07,.035],[.85,.40,.08],[1,.66,.22],[1,.90,.66],[.07,.16,.70]],np.float32))
    n=768*2;v=(np.arange(n)+.5)/n*2.28-1.14;x,y=np.meshgrid(v,-v);r=np.hypot(x,y)+1e-6;ph=np.arctan2(x,y);k=ph/SPREAD+.5;b=np.floor(k);pf=np.abs(ph-b*SPREAD);pt=b.astype(int)%12;iy=np.clip(((np.log(r)-L0)/ST).astype(int),0,NR-1);ix=np.clip((pf/ST).astype(int),0,NP-1);id_=I[iy,ix];cl=(id_&15).astype(int);rg=((id_>>4)&15).astype(int);key=np.where(rg==15,108,rg*12+pt);open_=((ds[iy,ix]<0)&(F[iy,ix,0]>.0035)).astype(np.float32)*(1-.8*F[iy,ix,2]);tint=np.exp(col[key,cl])*open_[...,None]
    m=n//2;tint=tint.reshape(m,2,m,2,3).mean((1,3)).astype(np.float32);key=key[::2,::2].astype(np.uint8);C_.mapof(P(np.ascontiguousarray(key)),P(np.ascontiguousarray(tint)));at=np.zeros((109,2),np.float32)
    for q in range(109):
        rr=0 if q==108 else .08 if q<12 else 1.05 if q>=96 else math.sqrt(RB[q//12]*RB[q//12+1]);an=(q%12)*SPREAD;at[q]=rr*math.sin(an),rr*math.cos(an)
    area=np.array([tint[key==q].sum(0) for q in range(109)])/m/m;_ready.update(col=col,at=at,area=area);return _ready
class Window(Piece):
    name='window';plain='a rose window that is a keyboard: every note is one pane of glass the sun can find'
    eye=dict(ex=1.,bloom=.16,sat=1.02,toe=.010,grain=.011,vig=.35)
    def begin(s):
        H=s.H;q=ready();s.col,s.at,s.area=q['col'],q['at'],q['area'];s.sun=rgb(s.how.get('sun','#ffe2b8'));s.sun=s.sun/s.sun.max();s.span=max(s.b-s.a,1.);s.seen={};s.dark={};s.deepest=[n for n in H.notes if n[2]<28]
        # the whole window is for late: a biggest moment that comes too early is passed over for the best one after it
        s.big=H.biggest();s.big=s.big if s.big>s.a+.40*s.span else H.part(s.a+.34*s.span,s.b-.06*s.span).biggest();s.bar_=H.one*H.M['meter'];s.motes=f32(s.R.random((9*420,6)));s.tile=s.R.random(3)*50
        # the way the camera has come: further when the music is strong
        n=600;t=np.linspace(s.a,s.b,n);v=np.array([.35+H.power(x)+.5*H.loud(x,1.) for x in t]);c=np.cumsum(v);s.way=(t,(c-c[0])/(c[-1]-c[0]));s.arrive=float(np.interp(s.big,*s.way))
        # how much is going on in the deep, swelling a little before it is heard and slow to go
        s.t50=np.arange(s.a-1,s.b+1,.04);v=np.array([min(float(np.sqrt((H.keys(x)[:46]**2).sum())),1.6) for x in s.t50]);n=np.arange(-6,64);w=np.where(n<0,np.exp(-.5*(n/2.2)**2),np.exp(-n/18.));w/=w[:40].sum();v=np.convolve(v,w)[6:6+len(v)];s.deep=np.minimum(v,1.6)
        # which of the twelve have been sounding lately: the harmony, not the single note
        from scipy.ndimage import gaussian_filter1d as gf
        s.t10=np.arange(s.a-1,s.b+1,.1);t=np.array([H.tones(x) for x in s.t10]).T;w=max(.25*s.bar_,.6)*10;t=gf(t,w,axis=1);s.har=(t/(gf(t.max(0),w)+.05)).clip(0,1)**1.6;m=gf(np.array([s.level(x)[:108] for x in s.t10]).T,w*.8,axis=1);s.mem=m/(gf(m.max(0),2*w)+.05)
        f=s.how.get('first');s.home=s.glass(s.pane(60+int(f)%12)) if f is not None else s.busiest(s.a-.5,s.a+max(.10*s.span,min(3.,.25*s.span)))
        s.side=.6 if .40<math.hypot(*s.home)<.52 else 1.                      # the lights of that ring are narrower than the stone is thick: from the side nothing of them would be seen
        # on a long song the camera also goes visiting: down to the light on the floor before anybody has seen the window whole, and to the floor and the glass again after
        g=s.big-s.a;rest=s.b-s.big;s.visits=[]
        if g>50:c=float(np.interp(.60*s.arrive,s.way[1],s.way[0]));d=min(max(.20*g,14.),34.);s.visits.append((c-d/2,c+d/2,'floor'))
        if rest>35:
            n=max(int(rest/36),1);q=rest*.80/n
            for i in range(n):a=s.big+rest*.10+i*q;s.visits.append((a+.04*q,a+.96*q,'glass' if i%2 else 'floor'))
    def busiest(s,t0,t1):
        """where the pane is that sounds most between two moments"""
        e=np.zeros(128)
        for a,d,k,v in s.H.between(t0,t1):
            if 40<=k<=88:e[k]+=v*min(d,2.)*(1.3 if a<t0+2 else 1)
        return s.glass(s.pane(int(e.argmax()) if e.any() else 69))
    def glass(s,q):
        """the middle of a pane for the eye.  three of the rings have a stone post there: then it is the light beside the post"""
        r,a={1:(1.035,7.5),5:(.97,3.75),7:(.98,3.75)}.get(q//12,(1.,0.));a=math.radians(a);x,y=s.at[q]*r;return np.array([x*math.cos(a)+y*math.sin(a),y*math.cos(a)-x*math.sin(a)])
    @staticmethod
    def pane(k):
        """which pane belongs to a key"""
        o=min(max(k//12-1,1),7);return (8-o)*12+(k%12*7)%12
    def level(s,T):
        """how much sun is on each of the 109 panes.  light starts to come a tenth of a second before the note and is there when it sounds; then it only sinks, so that
        the trembling of a real recording does not become a flicker on the glass"""
        H=s.H;K=np.array([H.keys(T+j/30,.30) for j in range(-9,5)]);k=np.zeros(128,np.float32)
        for c,w in((8,.25),(9,.5),(10,.25)):
            u=(K[c-8:c+1]*np.exp(-np.arange(8,-1,-1)/12.)[:,None]).max(0);k+=w*np.maximum(u,(K[c+1:c+4]*((1-np.arange(1,4)/3.6)**1.5)[:,None]).max(0))
        for a,d,q,v in s.deepest:
            if a-.12<T<a+d+2:m=q+12;z=k[m] if m<128 else v;o=float(z);k[q if q>=24 else 24+q%12]=max(k[q if q>=24 else 24+q%12],o*ss(a-.10,a,T)*(1-ss(a+d,a+d+1.2,T)))
        L=np.zeros(109,np.float32);t=np.zeros(12,np.float32)
        for q in range(24,108):
            if k[q]>0:i=s.pane(q);L[i]=max(L[i],k[q]);t[i%12]=max(t[i%12],k[q])
        L[:12]=t*.8;L=np.minimum(L,1.3)**1.35;return L
    def sunrise(s,T):
        """1 when the sun stands behind the window.  it comes up over some bars before the biggest moment and stays a while"""
        u=min(max(2.2*s.bar_,.10*s.span),12.);return ss(s.big-u,s.big,T)**1.6 if T<s.big else mix(1,min(.50+.45*s.H.power(T),1.),ss(0,min(max(s.b-s.big,1.),20.),T-s.big))
    @staticmethod
    def slant(T):return .22-.30*math.sin(T*.045)            # how far to the side the sun throws the window on the floor
    def shot(s,T):
        """where the camera is (C), its three directions (x y z), how long its lens is (f), and how far the story has come (x)"""
        w=float(np.interp(T,*s.way));x=min(w/max(s.arrive,1e-3),1.);after=ss(0,1,(T-s.big)/max(s.b-s.big,1.));tall=max(s.H_/s.W-1,0.)
        long=ss(35,110,s.span);near=.070/s.how.get('close',1.);x_=x*ss(-.12,.22,x);e=.10*x_+.90*(1-(1-x_)**mix(2.1,1.,long));V=math.exp(mix(math.log(near),math.log(1.27),e))*(1+.24*after);f=mix(2.5,1.6,ss(.35,1.,x));g=ss(.08,.40,x);h=ss(mix(.45,.62,long),1.,x);D=V*f
        o=long*.75*min(V,.5)*(1-h)*g;t=T*TAU/110;aim=np.array([s.home[0]*(1-g)+o*math.sin(t),s.home[1]*(1-g)+o*math.cos(t)-(.44+.40*min(tall,.8)+.34*after*(1-min(tall,.8)))*h,0.]);aim[:2]+=V*.16*np.array([math.sin(T*.11+1.),math.sin(T*.083+.4)])*(1-h*.8)
        yaw=mix(.62*s.side,-.10,ss(0,.75,x))+(.05+.22*long*(1-h))*math.sin(T*.07)-.10*after;pitch=mix(-.30*s.side,-.40,g);roll=mix(.42,0.,ss(0,.65,x))
        C=aim+D*np.array([math.sin(yaw)*math.cos(pitch),math.sin(pitch),math.cos(yaw)*math.cos(pitch)]);C[1]=mix(C[1],FLOOR+.30,h);down=0.
        for a,b,kind in s.visits:
            if a<T<b:
                q=.42*(b-a);u=ss(a,a+q,T)*(1-ss(b-q,b,T));w_=(T-a)/(b-a)-.5
                if kind=='floor':down=u;o_=.8*s.slant(T);c1=np.array([.55*w_-.25+o_,FLOOR+.80+.10*w_,2.05-.25*w_]);a1=np.array([.35*w_-.05+o_,FLOOR-.95-.25*min(tall,.8),0.]);r1=.05*w_;f1=1.75
                else:
                    k=(a,'at')
                    if k not in s.seen:s.seen[k]=s.busiest(a+.30*(b-a),b-.25*(b-a))
                    p=s.seen[k]*(1.+.12*w_);a1=np.array([p[0],p[1],0.]);D1=.18+.55*math.hypot(*p);c1=a1+D1*np.array([.55*math.cos(3*w_+a),-.42,.72]);r1=.25*math.sin(a);f1=2.2
                aim=mix(aim,a1,u);c1[2]=math.exp(mix(math.log(C[2]),math.log(c1[2]),u));C=np.array([*mix(C[:2],c1[:2],u),c1[2]]);roll=mix(roll,r1,u);f=mix(f,f1,u)
        C[1]=max(C[1],FLOOR+.12)
        z=aim-C;z/=np.linalg.norm(z);X=np.cross(z,[0,1.,0]);X/=np.linalg.norm(X);Y=np.cross(X,z);c,r=math.cos(roll),math.sin(roll);return C,X*c+Y*r,Y*c-X*r,z,f,x,down
    def light(s,T,small=0):
        """small: only a glance, so many pixels high"""
        k=small/s.H_ if small else 1.;W,H_=(max(round(s.W*k),8),small) if small else (s.W,s.H_);H=s.H;C,x,y,z,f,far,down=s.shot(T);L=s.level(T);rise=s.sunrise(T);loud=H.loud(T,.12);deep=float(np.interp(T,s.t50,s.deep));fog=.32+.50*H.power(T)+.9*deep+.5*H.swell('low',T,.35,.9);fog=1.7*(1-math.exp(-fog/1.5))*s.how.get('haze',1.)*(1-.35*down)
        har=np.array([np.interp(T,s.t10,s.har[q*7%12]) for q in range(12)]);har=np.tile(har,9)
        # the sun: high and to one side at first, exactly behind the middle at the biggest moment, then climbing again, so that the window comes to lie on the floor
        be=C[:2]/C[2]
        if T<s.big:sl=mix(np.array([mix(.75,.30,far),-1.25+.25*math.sin(far*5)]),be,ss(s.big-min(max(5*s.bar_,.25*s.span),40.),s.big,T))
        else:sl=mix(be,np.array([.16,-2.15]),ss(0,1,(T-s.big)/max((s.b-s.big)*1.2,4.))**1.7)
        sl=mix(sl,np.array([s.slant(T),-1.30]),down);E=C[:2]-C[2]*sl;lev=np.full(109,.0035,np.float32);mem=np.array([np.interp(T,s.t10,m) for m in s.mem]);lev[:108]+=2.2*L[:108]+mem*(.12+.55*rise)+har*rise*(.40+.35*loud)+.27*rise;lev[96:108]=.02+.30*rise*(.3+har[:12]);lev[108]=.03+.55*loud**1.5+1.3*rise;mean=(s.area*lev[:,None]).sum(0)*s.sun*14
        pane=(np.exp(s.col[:,0])*.7+np.exp(s.col[:,1])*.3)*(lev*.8)[:,None]*s.sun;lc=f32(np.r_[s.at.ravel(),pane.ravel()]);night=np.array([.010,.019,.040])
        cam=f32(np.r_[C,x,y,z,f,s.u*k,W/2,H_/2,s.sun*1.5,sl,fog*mix(1.15,.92,rise)*mix(1.7,1.,ss(.35,.9,far)),np.array([.0018,.0034,.0075])*(.5+fog),FLOOR,.085,night,2.2+6*rise,T-s.a,mean,rise,1.,.5])
        C_.through(P(f32(lev)),P(f32(s.sun)));C_.shafts(F_(E[0]),F_(E[1]),F_(.013))
        sw,sh=(W//16+2,H_//16+2);m=clouds(sw,sh,2.6,at=(s.tile[0]+.05*T,s.tile[1]-.03*T),z=T*.06,octaves=4);m=f32(np.clip(.85+.50*m,.12,2.))
        o=np.empty((H_,W,3),np.float32);C_.paint(P(o),W,H_,P(cam),P(f32(lev)),P(f32(s.col)),P(lc),len(PIERS),P(PIERS),P(m),sw,sh)
        if small:return o
        cam[C_dust]=(.55+1.3*H.swell('snap',T,.10,.30,.15)+.9*H.swell('high',T,.08,.20,.1))*fog*.9*s.how.get('dust',1.);C_.motes(P(o),s.W,s.H_,P(cam),420,P(s.motes),F_(.10),7);return o
    def eye_at(s,T):
        """the eye gets used to the dark: where little of the glass is lit for some seconds it opens, and it is as before when the sun comes"""
        e=s.look_(T);w=0.;v=0.
        for k in range(math.ceil(T-5),math.floor(T+5)+1):
            if k not in s.dark:t=min(max(k,s.a),s.b);s.dark[k]=float(np.sqrt(np.minimum(lum(Window.light(s,t,36))*s.look_(t)['ex'],1.)).mean())
            q=(1-((k-T)/5)**2)**2;w+=q;v+=q*s.dark[k]
        return {**e,'ex':e['ex']*min(max(.178*w/v,1.)**1.1,2.)}
    def look_(s,T):u=s.sunrise(T);down=max([ss(a,a+.42*(b-a),T)*(1-ss(b-.42*(b-a),b,T)) for a,b,k in s.visits if k=='floor' and a<T<b] or [0.]);e=1+down*mix(1.1,.45,u);return {**s.eye,'toe':mix(.010,.030,u) if T<s.big else mix(.03,.014,ss(0,1,(T-s.big)/max((s.b-s.big)*.8,3.))),'ex':e*(mix(1.25,1.08,u) if T<s.big else mix(1.08,1.45,ss(0,1,(T-s.big)/min(max((s.b-s.big)*.8,3.),30.))))}
PIECE=Window
