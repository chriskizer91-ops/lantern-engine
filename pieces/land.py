"""THE SONG AS A COUNTRY.  we fly slowly over a mountain land, and the land is the song.  what is still to come lies ahead, so the great moment stands on the horizon long before we hear it.

what you hear                  what you see
  what is still to come        the land ahead of us.  every note is a crest, and we come to it exactly when it sounds
  low and high                 left and right: the bass is the long broad ridge on the left, the tune is the chain of summits on the right, the chords lie between them
  loud and strong              high mountains, rock and snow, quicker flight       quiet: low hills, lakes, at last the open sea, and more mist
  a note sounding now          a warm light on its own crest.  it runs along the crest as long as the note is held and dies away behind it; the tune shines most
  a note played hard           the wind takes snow off that summit (only where the land is high enough for snow)
  deep drums                   a ring of light goes outward through the mist in the valley, one for each
  where the song opens up      the sun comes over the edge of the world
  the biggest moment           the highest range, and all of it in gold.  we have climbed to look over it
the story: blue hour, two or three lights in the dark · the shapes of a great land against the first light · sunrise · gold · and if there is time after the
biggest moment, evening (it begins to show with fifteen seconds left, and is a whole one, down to the dark, with forty five).  the camera keeps to the valley between the low and the high keys.

the land is made like a real one: crests are piled up where the notes are, then rain runs over it for a few thousand years, digs valleys and lets what is too steep slide down.  for a song of seven minutes
that takes about forty seconds, once; it is then kept in out/land and shared by everybody who draws.

wishes (--set name=value)
   speed=1        how fast we fly, .6 to 1.5; faster also pulls the mountains further apart          mist=1     how much mist lies in the valley, 0 to 2
   lamps=1        how bright the notes shine on the land; 0: only the land                           wind=1     snow blown off the summits; 0: none
   colour=.12     how much of its own colour each note has (0: all of them gold, 1: twelve colours)  rings=1    the drums' rings in the mist; 0: none
   fine=1.3       how much finer it draws than it shows, 1 is quicker, 1.6 for a very large picture"""
from kit import *
C=fast('land');C.threads(int(os.environ.get('LANTERN_THREADS','1')))
class Lv(ct.Structure):_fields_=[(k,I_) for k in('nx','lo','hi','mask')]+[('c',F_),('x0',F_),('ic',F_),('v',ct.c_void_p)]
class Pic(ct.Structure):_fields_=[(k,F_) for k in('cx','cy','cz','yaw','roll','f','hor','far_','tan_','wind')]+[(k,F_*3) for k in('sd','sun','zen','hz','hg','amb','beta')]+[(k,F_) for k in('mist','misth','snow','tree','cloud','lx0','lc','over','flat')]+[(k,I_) for k in('lnx','lnz','lj0','s1nx','s1nz','s1j0','s2nx','s2nz','s2j0')]+[(k,F_) for k in('s1x0','s1c','s2x0','s2c')]+[('nl',I_),('nr',I_),('ring',F_*4*8)]
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mxf
CELL=.12;WIDE=46.08;TILE=64
class Fine:
    """a fine map that is only ever drawn near us, tile by tile; the same place always gets the same tile"""
    def __init__(s,B,c,half,deep,oct,seed):
        s.B,s.c,s.oct,s.seed=B,c,oct,seed;s.nx=int(2*half/c)+1;s.x0=-half;n=TILE
        while n<deep/c+2*TILE:n*=2
        s.rows=n;s.v=np.zeros((n,s.nx,4),np.float32);s.have={};s.L=Lv(s.nx,0,0,n-1,c,s.x0,1/c,s.v.ctypes.data)
    def need(s,z0,z1):
        a,b=math.floor(z0/s.c/TILE),math.floor(z1/s.c/TILE)
        for t in range(a,b+1):
            k=t%(s.rows//TILE)
            if s.have.get(k)!=t:C.fine(ct.byref(s.B),ct.c_void_p(s.v[k*TILE:].ctypes.data),s.nx,F_(s.c),F_(s.x0),t*TILE,TILE,s.oct,F_(s.seed));s.have[k]=t
        s.L.lo,s.L.hi=a*TILE,(b+1)*TILE;return s.L
# the light of a day, by how high the sun stands: overhead, horizon away from the sun, horizon under the sun, the sun itself, how strong
DAY=[(-9,'#081230','#152a50','#2c4468','#000000'),(-6,'#0c1c48','#1f3c69','#71809a','#000000'),(-3,'#142e66','#345482','#dba078','#000000'),(0,'#22447f','#54709c','#ffa862','#a03810'),(2,'#2c5596','#7492ba','#ffbd72','#ff7a30'),(6,'#3062ac','#90adcd','#ffd597','#ffae5e'),(12,'#2c67b6','#9fbedd','#ffe2b0','#ffbe72'),(17,'#2a64b6','#a2c0de','#ffe0a8','#ffbc6a'),(24,'#2a65b9','#a9c7e3','#fff0d6','#ffe6c4')]
SUN=[0,0,0,.25,1.2,2.1,2.7,3.0,3.1]
class Land(Piece):
    name='land';plain='the song is a country: we fly over its mountains and see what is coming'
    eye=dict(ex=1.,bloom=.10,vig=.22,grain=.012)
    def begin(s):
        H=s.H;w=s.how;s.c=CELL;tall=max(1.,s.H_/s.W);wide=s.W/s.H_
        # the clock of the flight.  a place is a moment: Z(t) is where the second t lies.  strong music flies faster, and it is never even
        t=np.arange(-12,H.seconds+110,.1);p=np.array([H.power(x) if -2<x<H.seconds+2 else 0. for x in t]);inside=(t>=0)&(t<=H.seconds);q=p[inside];lo,hi=np.percentile(q,4),np.percentile(q,97);hi=max(hi,lo+.12);p=np.where(inside,np.clip((p-lo)/(hi-lo),0,1.1),0)
        s.big=H.biggest();one=H.one*H.M['meter'];p=p+.8*np.exp(-.5*((t-s.big-.5*one)/(1.3*one))**2)*inside;p=gf(p,.8/.1);s.t=t;s.p=p
        ons=np.unique(np.round([n[0] for n in H.notes],2)) if H.notes else np.zeros(1);gap=np.clip(np.median(np.diff(ons)[np.diff(ons)>.06]) if len(ons)>8 else .4,.22,.6)
        s.v=w.get('speed',1.)*np.clip(.5/gap,1.15,1.9);v=s.v*(.82+.36*np.clip(p,0,1)+.05*np.sin(t*.37)+.04*np.sin(t*.83+1));s.z=np.cumsum(v)*.1;s.z-=np.interp(s.a,t,s.z)
        # the sun comes up when the music opens: where the next bars hold most more than the last ones
        A=H.A.sum(0)*np.minimum(H.loud_[:H.A.shape[1]],1.) if H.A.shape[1]<=len(H.loud_) else H.A.sum(0);n=max(int(1.5*one*50),20);c=np.cumsum(np.pad(A,(n,n)));i=np.arange(len(A));g=(c[(i+2*n-1).clip(0,len(c)-1)]-2*c[i+n-1]+c[(i-1).clip(0)])/n;L=s.b-s.a;x=np.arange(len(g))/50;D=max(s.big-s.a,.1);m=(x>s.a+min(.22*L,.45*D))&(x<min(max(s.big-.12*L,s.a+.3*L),s.big-.15*D));s.rise=float(x[m][np.argmax(g[m]*(1-.3*np.abs(x[m]-s.a-.5*L)/L))]) if m.any() else s.a+.6*D
        s.noon=max(s.big,s.rise+min(.28*L,10.))                          # always after the sunrise, and never in a hurry, however early the biggest moment comes
        # which key lies where.  the valley runs between the low and the high ones
        k=np.array([n[2] for n in H.notes if H.a-4<n[0]<H.b+4] or [48,60,72],float);a,b=np.percentile(k,3),np.percentile(k,97);a,b=min(a,(a+b)/2-14),max(b,(a+b)/2+14);h=np.histogram(k,np.arange(20,110))[0].astype(float);h=gf(h,2.);c=np.arange(20,109)+.5;m=(c>a+.30*(b-a))&(c<a+.68*(b-a));s.kv=float(c[m][np.argmin(h[m]+1e-3*np.abs(c[m]-(a+b)/2))])
        s.D=5.6*tall**.35;s.f=s.u*(2.15 if tall==1 else 2.0);half=min(s.W/2/s.f,1.)*s.D;s.gap=min(.2*half,.62);s.kx=(1.42*half-2*s.gap)/(b-a);s.mid=((a+b)/2-s.kv)*s.kx
        s.half=s.W/2/s.f*1.06
        s.build()
    Z=lambda s,t:np.interp(t,s.t,s.z)                                    # where the second t lies
    def valley(s,z):return 1.15*np.sin(z*.21+s.seed)+.7*np.sin(z*.093+s.seed*1.7)+.35*np.sin(z*.47+2)
    def X(s,k,z):o=(k-s.kv)*s.kx;return s.valley(z)+o+s.gap*np.tanh(o/.35)
    def build(s):
        H=s.H;c=CELL;s.j0=int((s.Z(s.a)-14)/c);nz=int((s.Z(s.b)+140)/c)-s.j0;nx=int(2*WIDE/c);z=(s.j0+np.arange(nz))*c;t=np.interp(z,s.z,s.t);p=np.interp(t,s.t,s.p);M=.42+2.0*np.clip(p,0,1.6)**1.25;M=gf(M,8);G=gf(.05-.34*np.clip(1-p*1.3,0,1)**1.5,10);V=s.valley(z)
        N=[];last=None;s.part_=[];S=H.between(H.a-16,H.b+130);T0=np.array([n[0] for n in S]);s.crest=[]
        for i,(t,d,k,v) in enumerate(S):
            u=S[max(i-12,0):i+13];top=k>=max([n[2] for n in u if n[0]-.04<t<n[0]+max(n[1]*.8,.05)] or [k]);deep=k<=s.kv;m=float(np.interp(s.Z(t),z,M));amp=(.28+.72*m)*(.35+.65*min(v,1.1))*(.75+.45*H.loud(t+.1));g=(1.12 if top else .42) if not deep else .95;w=max(.42,1.05-.016*(k-60))*(.75+.25*min(m,2.))
            s.part_.append(1. if deep else 1.6 if top else .36);za,zb=float(s.Z(t)),float(s.Z(t+d*.9));q=(float(s.X(k,za)),za,amp*g*1.25,float(s.X(k,zb)),zb,amp*g*.95,w);N.append(q)
            if top and not deep:
                if last and za-last[4]<1.4:N.append((*last[3:6],q[0],q[1]+.01,q[2]*.88,w))
                last=q
        N=f32(N).reshape(-1,7);h=np.empty((nz,nx),np.float32);C.raise_(P(h),nx,nz,F_(c),F_(-WIDE),F_(s.j0*c),len(N),P(N),P(f32(M)),P(f32(G)),P(f32(V)),F_(s.seed*1.37%50))
        # rain for a few thousand years.  it takes a while for a long song, so the finished land is kept and shared by everybody who draws
        d=OUT+'/land';os.makedirs(d,exist_ok=True);f=f"{d}/{hashlib.md5(h[::3,::3].tobytes()+open(HERE+'/land.c','rb').read().split(b'/* gullies')[0]).hexdigest()[:14]}.npy"
        busy=f+'.busy';t0=time.time()
        while not os.path.exists(f) and os.path.exists(busy) and time.time()-os.path.getmtime(busy)<200 and time.time()-t0<200:time.sleep(.5)      # somebody else is at it
        if os.path.exists(f):h=np.load(f)
        else:
            open(busy,'w').close();up=f32(np.where(h>0,h*.9,0));h=f32(np.where(h>0,h*.1,h));C.erode(P(h),P(up),nx,nz,F_(c),30 if nz<3000 else 21,F_(1.1),F_(.45),F_(.02),F_(1.05))
            for g in sorted((d+'/'+g for g in os.listdir(d) if g.endswith('.npy')),key=os.path.getmtime)[:-24]:os.path.exists(g) and os.remove(g)
            t=f'{f}.{os.getpid()}.npy';np.save(t,h);os.replace(t,f);os.path.exists(busy) and os.remove(busy)
        s.h=h
        L=[];s.keep=[]
        for i in range(4):
            o=sum(np.clip((h-cv2.GaussianBlur(h,(0,0),r))/(r*c*2**i)*k,-1,1) for r,k in((1.2,1.6),(3.5,1.4),(9.,1.1)))/2;V=np.empty((*h.shape,4),np.float32);C.slopes(P(h),P(f32(np.clip(o,-1,1))),h.shape[1],h.shape[0],F_(c*2**i),P(V));s.keep.append(V);jo=s.j0/2**i;L.append(Lv(h.shape[1],int(jo),int(jo)+h.shape[0],-1,c*2**i,-WIDE+c*2**i*(.5-.5/2**i),1/(c*2**i),V.ctypes.data))
            h=h[:h.shape[0]//2*2,:h.shape[1]//2*2];h=f32(cv2.resize(h,(h.shape[1]//2,h.shape[0]//2),interpolation=cv2.INTER_AREA))
        s.base=L
        s.fine=[Fine(L[0],.015,s.half*12.2+2.6,12.2,4,s.seed),Fine(L[0],.03,s.half*24.3+2.6,24.3,3,s.seed),Fine(L[0],.06,s.half*48.5+2.6,48.5,2,s.seed)]
        R=np.zeros(4*sum((256>>k)**2 for k in range(9)),np.float32);C.rubble(P(R),F_(0));s.R_=R
        # the way we go: along the valley, high enough over what lies below, higher before the great moments
        zz=np.arange(s.Z(s.a)-10,s.Z(s.b)+4,.1);h=s.h;j=((zz/CELL)-s.j0).astype(int).clip(0,h.shape[0]-1);cx=gf(s.valley(zz),25)+s.mid*.42;i=((cx+WIDE)/CELL).astype(int);und=np.max([h[j,(i+q).clip(0,h.shape[1]-1)] for q in range(-7,8)],0);und=gf(mxf(und,45),22);tt=np.interp(zz+s.D,s.z,s.t);one=H.one*4;rise=np.exp(-.5*((tt-s.big)/(1.7*one))**2)*.95
        s.way=(zz,cx,np.maximum(gf(np.maximum(und+.95,1.45+.28*gf(np.interp(tt,s.t,s.p),30)),25)+rise,.9))
        s.S=[(n,s.track((*n,q))) for n,q in zip(S,s.part_) if s.a-7<n[0]<s.b+1]
    def track(s,n):
        """the crest a note really has after the rain: x, height and z at a few places along it"""
        t,d,k,v=n[:4];za,zb=s.Z(t),s.Z(t+d*.9);m=max(int((zb-za)/.12)+1,2);z=np.linspace(za,zb,m);x=s.X(k,z);h=s.h;j=((z/CELL)-s.j0).astype(int).clip(0,h.shape[0]-1);o=np.arange(-4,5);i=((x+WIDE)/CELL+.5).astype(int);W=h[j[:,None],(i[:,None]+o).clip(0,h.shape[1]-1)]-.006*o**2;x2=x+gf((o[W.argmax(1)]*CELL).astype(float),2.,mode='nearest');y=np.array([s.top(a,b) for a,b in zip(x2,z)])
        out=y-.5*np.array([s.top(a-.55,b)+s.top(a+.55,b) for a,b in zip(x2,z)]);return z,x2,y,n[4]*(.18+.82*ss(-.02,.14,float(out.mean())))     # a note halfway up a slope shines less than one on a crest
    # ── what the light is doing
    def sun(s,T):
        """(how high, which way) the sun stands, in degrees.  dawn at the start, gold at the biggest moment, evening if there is time for it"""
        B=s.noon;R=s.rise;rest=max(s.b-B,3.)
        if T<R:u=max(T-s.a,0)/max(R-s.a,.1);return .4-7.4*min((R-s.a)/3,1)*(1-u**1.15),-20-10*u
        if T<B:u=(T-R)/max(B-R,.1);return .4+16*(1-(1-u)**1.8),-30-46*ss(0,1,u)*.5-23*u
        late=min(max((rest-14)/30,0),1);u=(T-B)/max(rest,1e-3);return 16.4+(3*math.sin(math.pi*min(u*1.1,1))-19.5*ss(.25,1.,u))*late+3*(1-late)*u,-76+(6+50*late)*u
    def cam(s,T):
        z=float(s.Z(T))-s.D;q=lambda k,d=0:float(np.interp(z+d,s.way[0],s.way[k]));x=q(1);ahead=q(1,7.);roll=(q(1,2.5)-2*q(1,1.)+q(1,-.5));return x,q(2),z,.75*math.atan2(ahead-x,9.)+math.atan2(s.mid*.42,s.D+5),.045*math.tanh(roll*.55/.045)
    def light(s,T):
        W,Hh=s.W,s.H_;x,y,z,yaw,roll=s.cam(T);e,az=s.sun(T);el=[d[0] for d in DAY];col=[np.array([np.interp(e,el,[rgb(d[k])[c]**.4545 for d in DAY])**2.2 for c in range(3)]) for k in(1,2,3,4)];st=float(np.interp(e,el,SUN));er,ar=math.radians(e),math.radians(az)
        p=Pic();p.cx,p.cy,p.cz,p.yaw,p.roll,p.f=x,y,z,yaw,roll,s.f;tall=s.H_/s.W;p.hor=s.H_*(.145 if tall<.8 else .12 if tall<1.2 else .10);p.far_=125.;p.tan_=math.tan(max(er,.004));p.wind=T;p.sd[:]=(math.sin(ar)*math.cos(er),math.sin(er),math.cos(ar)*math.cos(er))
        zen,hz,hg,sc=col;dim=float(np.interp(e,[-9,-5,-1,3,12],[1.5,1.2,.95,.8,.75]));p.sun[:]=sc*st;p.zen[:]=zen*dim;p.hz[:]=hz*dim;p.hg[:]=hg*dim;p.amb[:]=(zen*.62+hz*.38)*dim*1.05;p.beta[:]=(.011,.016,.026)
        pw=float(np.interp(T,s.t,s.p));p.mist=s.how.get('mist',1.)*(1.9-1.0*min(pw,1))*float(np.interp(e,[-7,0,12],[1.,1.1,1.0]));p.misth=float(np.interp(e,[-7,0,8],[.30,.23,.19]));p.snow=.78;p.tree=.52;p.cloud=.25+.1*math.sin(T*.05);p.over=s.how.get('fine',1.3);p.flat=1.1
        L=(Lv*7)();lev=s.fine
        for i,(f,a,b) in enumerate(zip(lev,(.8,5.4,11.),(12.4,24.6,49.))):L[i]=f.need(z+a,z+b)
        for i in range(4):L[3+i]=s.base[i]
        # shade: near ground finely, far ground coarsely
        h=s.h;tn=F_(math.tan(max(er,.0005)));S2=s.keep[2][...,0];b2=s.base[2];j2=max(int(z/b2.c)-6,b2.lo);S2=np.ascontiguousarray(S2[j2-b2.lo:j2-b2.lo+300]).copy();C.shadow(P(S2),S2.shape[1],S2.shape[0],F_(b2.c),F_(p.sd[0]),F_(p.sd[2]),tn)
        j1=max(int(z/CELL)-10,s.j0);n1=430;S1=np.ascontiguousarray(h[j1-s.j0:j1-s.j0+n1]).copy()
        if st>0:
            zz=(j1+np.arange(S1.shape[0]))*CELL;xx=-WIDE+np.arange(S1.shape[1])*CELL
            for k in(0,-1):S1[:,k]=np.maximum(S1[:,k],np.interp(zz/b2.c-j2,np.arange(S2.shape[0]),S2[:,k]))
            S1[-1]=np.maximum(S1[-1],np.interp((xx-b2.x0)/b2.c,np.arange(S2.shape[1]),S2[min(int(zz[-1]/b2.c)-j2,S2.shape[0]-1)]));C.shadow(P(S1),S1.shape[1],S1.shape[0],F_(CELL),F_(p.sd[0]),F_(p.sd[2]),tn)
        p.s1nx,p.s1nz,p.s1j0,p.s1x0,p.s1c=S1.shape[1],S1.shape[0],j1,-WIDE,CELL;p.s2nx,p.s2nz,p.s2j0,p.s2x0,p.s2c=S2.shape[1],S2.shape[0],j2,b2.x0,b2.c
        # the notes that sound now, and those just gone
        A=s.lamps(T,e);lc=.03;lnx=int(2*(s.half*10+3)/lc);lnz=int(13/lc);lj=int((z+.6)/lc);lx=-lnx/2*lc;lm=np.empty((lnz,lnx,4),np.float32);C.lamps(P(lm),lnx,lnz,F_(lc),F_(lx),lj,ct.byref(s.fine[2].L),len(A),P(A));p.lx0,p.lc,p.lnx,p.lnz,p.lj0,p.nl=lx,lc,lnx,lnz,lj,1
        g=s.H.hits['low'];zn=float(s.Z(T));g=g[(g[:,0]<=T)&(g[:,0]>T-3)&(g[:,1]>=.3)][-8:];p.nr=len(g)
        for i,(t0,v) in enumerate(g):u=T-t0;p.ring[i][:]=(float(s.valley(zn)),float(s.Z(t0)),.2+4.2*u,s.how.get('rings',1.)*.85*min(v,1.)*ss(0,.12,u+.02)*math.exp(-u/.8)*ss(3,2,u))
        pl=s.plumes(T);o=np.empty((Hh,W,3),np.float32);C.fly(P(o),W,Hh,ct.byref(p),L,7,P(lm),P(S1),P(S2),P(s.R_),len(pl),P(pl));return o
    def lamps(s,T,e):
        """the light of the notes: pieces of line along their crests"""
        o=[];day=float(np.interp(e,[-4,1,6,14],[.55,1.0,2.0,2.7]))*s.how.get('lamps',1.);tint=s.how.get('colour',.12);gold=np.array([1.,np.interp(e,[-4,0,10],[.58,.51,.42]),np.interp(e,[-4,0,10],[.25,.20,.14])])
        for (t,d,k,v),(z,x,y,g) in s.S:
            u=T-t
            if not 0<u<5+d:continue
            c=(gold*(1-tint)+NOTE[k%12]*tint)*day*g*(.35+.75*min(v,1.1));on=min(u,d*.9);zn=float(s.Z(t+on));at=(zn-z[0])/max(z[-1]-z[0],1e-6)*(len(z)-1);xn,yn=float(np.interp(zn,z,x)),float(np.interp(zn,z,y))
            # the light itself, where the sound is now
            a=ss(0,.08,u+.02)*math.exp(-.5*on-(u-on)/.45)
            if a>.004:o.append((xn-.001,yn+.05,zn-.001,xn+.001,yn+.05,zn+.001,.14,2.2,*(c*a*3.2),*(c*a*3.2)))
            # and the crest it has run along, going out slowly
            m=min(int(at),len(z)-2);f=[math.exp(-max(u-(q-z[0])/max(z[-1]-z[0],1e-6)*d*.9,0)/1.2)*ss(0,.12,u)*.30 for q in (*z[:m+1],zn)]
            for i in range(m+1):
                x1,y1,z1=(x[i+1],y[i+1],z[i+1]) if i<m else (xn,yn,zn)
                if z1-z[i]>1e-4 and max(f[i],f[i+1])>.004:o.append((x[i],y[i]+.03,z[i],x1,y1+.03,z1,.06,-1.6,*(c*f[i]*3),*(c*f[i+1]*3)))
        return f32(o).reshape(-1,14)
    def plumes(s,T):
        """snow in the wind, off the summits that were played hard"""
        o=[];w=s.how.get('wind',1.)
        for (t,d,k,v),(z,x,y,g) in s.S:
            u=T-t
            if g<.85 or not 0<u<5 or y[0]<.62:continue
            a=w*min(v,1.1)*ss(.40,.95,float(np.interp(t,s.t,s.p)))*ss(0,.3,u)*math.exp(-u/1.5)*ss(5,3.5,u)*ss(.62,.85,y[0])*(1. if g>1.2 else .6)*ss(.30,.12,max(s.top(x[0]-.55,z[0]),s.top(x[0]+.55,z[0]))-y[0])     # only off summits, never from the middle of a slope
            if a>.01:o.append((x[0],y[0]+.01,z[0],1.05*(.7+.5*a),.24,a*1.25,u,(t*7.31+k*.17)%9))
        return f32(sorted(o,key=lambda q:-q[2])).reshape(-1,8)
    def top(s,x,z):
        j=z/CELL-s.j0;i=(x+WIDE)/CELL;a,b=int(j),int(i);u,v=j-a,i-b;h=s.h;a=min(max(a,0),h.shape[0]-2);b=min(max(b,0),h.shape[1]-2);return float((h[a,b]*(1-v)+h[a,b+1]*v)*(1-u)+(h[a+1,b]*(1-v)+h[a+1,b+1]*v)*u)
PIECE=Land
