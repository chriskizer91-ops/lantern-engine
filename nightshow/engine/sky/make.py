#!/usr/bin/env python3
"""Makes the skies of the driving films: real air, real clouds, worked out once and kept as a picture all round.

    python3 drive/sky/make.py                      all of them, into out/skies/  (about 67 MB each; never committed)
    python3 drive/sky/make.py dusk night           only those
    python3 drive/sky/make.py dusk --look          and a sheet of small views to judge it by (out/skies/dusk.jpg)
    python3 drive/sky/make.py dusk --small --look  quick and coarse, for trying things

name.bin   8192 x 1024 dots, half floats, red green blue and how much of what is behind the clouds lets through.
           across: atan(z,x)/2pi, the sun stands in the middle; up: the square root of the height, bottom row the horizon.
name.json  the light that belongs to it, in the game's units (see light() below).

A sky is a function further down: the sun's height, what is in the air, and which clouds stand where. air.c works out the
air, clouds.c the clouds, galaxy.c the Milky Way of the first five skies.
stars, moon, storm and stormlit are one tropical night in four lights: the same place to the dot (PLACE says what stands where).
milky.c is their Milky Way, as it stands over the tropics, range.c their islands. Bake one at a time: about a minute and 0.9 GB each.
day-10 day-7 day-4.5 day-2 day0.7 day4 day12 day35 day78 are the same place through one day (DAY): the number is the sun's height in degrees, the clouds stand still. Made only when named:
    python3 drive/sky/make.py day-10 day-7 day-4.5 day-2 day0.7 day4 day12 day35 day78 --small      four minutes; small is enough for them. The film SALT PAN slides through them.
day12plain day35plain day78plain: without the glow round the sun.  --game: for the game Salt Pan (see drive/salt-pan/pack.py)."""
import ctypes as ct,json,os,subprocess,sys,time
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));BUILD_=os.environ.get('NIGHTSHOW_BUILD',os.path.join(ROOT,'build'));OUT=os.path.join(BUILD_,'skies');TAU=2*np.pi
P=lambda a:a.ctypes.data_as(ct.c_void_p)
def build():
    os.makedirs(BUILD_,exist_ok=True);so=os.path.join(BUILD_,'clouds.so');src=[os.path.join(HERE,n) for n in ('air.c','clouds.c','galaxy.c','milky.c','range.c')]
    if not os.path.exists(so) or any(os.path.getmtime(f)>os.path.getmtime(so) for f in src if os.path.exists(f)):
        subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-w','-o',so+'.new',src[1],'-lm','-lmvec']);os.replace(so+'.new',so)
    C=ct.CDLL(so);f,i,p=ct.c_float,ct.c_int,ct.c_void_p
    C.heap_add.argtypes=[f,f,p,i]+[f]*7+[ct.c_uint];C.sheet_add.argtypes=[i,p,i]+[f]*6;C.sheet_tint.argtypes=[f]*3;C.picture.argtypes=[p,i,i,i,p,f];C.air_make.argtypes=[p,i];C.streaks.argtypes=[p,p,p,p,i,i,f];C.air_sun.argtypes=[f,p]
    C.milky.argtypes=[p,p,i,i,p];C.milky_axes.argtypes=[p,p];C.grain.argtypes=[p,i,i,p,ct.c_double]+[f]*4+[ct.c_uint];C.range_make.argtypes=[p,i,i,i,p,i,p];C.lamp_set.argtypes=[f,f,p,p,f,f];C.bolts_set.argtypes=[p,i];C.sheet_where.argtypes=[f]*4;C.phase_blunt.argtypes=[f]
    if hasattr(C,'galaxy'):C.galaxy.argtypes=[p,i,i,p];C.air_night.argtypes=[p]
    return C
C=None;KEEP=[]

# ---------- what clouds are made of ----------
def field(rng,n,lo,hi,beta=1.5,sx=1.):
    """soft random hills that repeat: waves between lo and hi to the picture, the long ones stronger; mean 0, spread 1"""
    k=np.fft.fftfreq(n)*n;kx,ky=np.meshgrid(k*sx,k);r=np.hypot(kx,ky);r[0,0]=1;w=r**-beta*(r>=lo)*np.exp(-(r/hi)**4);w[0,0]=0;a=np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*w).real.astype(np.float32);return a/a.std()
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def cirrus(seed,cover=.0,n=2048,wave=.26,tail=34.):
    """combed threads: seeds of ice drawn out along a wavy wind, thick here and there and gone elsewhere"""
    r=np.random.default_rng(seed);psi=field(r,n,1,4,2.6)+.22*field(r,n,4,14,2.);dy,dx=np.gradient(psi);s=n/40;vx=1.+wave*2*dy*s;vy=-wave*2*dx*s;l=np.hypot(vx,vy)+.25;vx,vy=[(a/l*3.).astype(np.float32) for a in (vx,vy)]
    def comb(a,f):o=np.zeros((n,n),np.float32);a=np.ascontiguousarray(a.astype(np.float32));C.streaks(P(o),P(a),P(vx),P(vy),n,int(np.ceil(np.log2(max(f*3.2,16)/16))),f);return o
    fine=comb(field(r,n,30,420,.35),tail);fine/=fine.std();mid=comb(field(r,n,6,60,1.),tail*.7);mid/=mid.std();heads=comb(np.maximum(field(r,n,14,160,.6)-1.9,0),tail*1.5);heads/=heads.std()
    tuft=field(r,n,8,90,1.3);big=comb(field(r,n,2,22,1.5),n*.10);big=.75*big/big.std()+.55*field(r,n,1.5,6,1.8);c=sm(-.7,1.9,big+cover+.45*mid+.30*tuft);a=c*(.30+.22*np.exp(.42*fine)+.20*np.maximum(heads,0)**.8)*np.exp(.35*mid+.12*tuft);a=np.maximum(a-.05,0)
    th=comb(field(r,n,10,900,.72),tail*2.6);th=th/th.std()+.55*field(r,n,5,300,1.25);th=np.exp(.60*th/th.std());return np.ascontiguousarray(np.stack([(lambda q:q/(1+q*.28)*1.28)(a/np.percentile(a,97)),(lambda q:q/(1+q*.15)*1.15)(th/th.mean())]).astype(np.float32))
def cells(seed,per=46,n=2048,cover=.2,roll=.0,turn=.6):
    """rows of small rounded lumps with blue gaps between them (altocumulus): how high each one bulges"""
    from scipy.spatial import cKDTree
    r=np.random.default_rng(seed);m=per*per;q=(np.stack(np.meshgrid(np.arange(per),np.arange(per)),-1).reshape(-1,2)+r.uniform(.12,.88,(m,2)))/per
    for _ in range(2):  # push neighbours apart, so that the lumps are of one family
        t=cKDTree(q%1.,boxsize=1.);d,i=t.query(q%1.,k=7);v=((q%1.)[:,None]-(q%1.)[i[:,1:]]+.5)%1.-.5;q=q+(v*np.maximum(1.05/per-d[:,1:],0)[...,None]/np.maximum(d[:,1:],1e-6)[...,None]).sum(1)*.35
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/n;w1,w2=field(r,n,2,7,1.9),field(r,n,2,7,1.9);s1_,s2_=field(r,n,30,120,1.2),field(r,n,30,120,1.2);X=(x+w1*.020+s1_*.0022)%1.;Y=(y+w2*.020+s2_*.0022)%1.
    t=cKDTree(q%1.,boxsize=1.);d,i=t.query(np.stack([X,Y],-1).reshape(-1,2),k=2,workers=-1);d=d.reshape(n,n,2)*per;size=r.uniform(.62,1.0,m)[i[:,0]].reshape(n,n)
    big=field(r,n,1.5,6,1.7);mid=field(r,n,6,26,1.2);c=big*.55+mid*.30+cover;k=np.clip(.62+.34*c,.0,1.05)*size;h=1-(d[...,0]/np.maximum(k*.80,.05))**2;e=np.clip((d[...,1]-d[...,0])*3.2,0,1);h=np.minimum(h,e*1.2-.12)
    a=np.maximum(h,0)**.75*sm(-1.1,.35,c);return np.ascontiguousarray(a.astype(np.float32))
def banks(seed,n=2048,cover=0.,waves=30,wide=5.,holes=.30):
    """long banks with a rippled underside, torn at the edges: how much each place sags"""
    r=np.random.default_rng(seed);b=field(r,n,2,14,1.7,sx=wide)+.42*field(r,n,8,60,1.4,sx=2.2);w=field(r,n,2,9,1.9);y,x=np.mgrid[0:n,0:n].astype(np.float32)/n
    rip=.5+.5*np.sin(TAU*(waves*x+int(waves*.35)*y)+2.3*w+.9*field(r,n,6,30,1.5));c=sm(-.25,1.5,b+cover);a=c*(.62+.46*rip*sm(-.6,.8,field(r,n,2,8,1.6)))-holes*np.maximum(field(r,n,16,140,1.1),0)*(1-.55*c);return np.ascontiguousarray(np.clip(a,0,1.15).astype(np.float32))
def heap(rng,w,h,base,turrets=8,gens=2,squash=1.,lean=0.,flare=0.,spread=.75):
    """a cumulus of balls, w wide and h high (km), standing on base: columns of balls, balls out of those, balls out of those"""
    B=[]
    def grow(b,g):
        if g==0:return
        for _ in range(rng.integers(5,9)):
            a=rng.uniform(0,TAU);c=rng.uniform(-.25,1);q=np.sqrt(1-c*c);r=b[3]*rng.uniform(.34,.58);k=b[3]*rng.uniform(.78,.98);p=[b[0]+k*q*np.cos(a),b[1]+k*c*b[4],b[2]+k*q*np.sin(a),r,1.]
            if p[1]>base-.2*r:B.append(p);grow(p,g-1)
    for i in range(turrets):
        a=rng.uniform(0,TAU);q=np.sqrt(rng.uniform(0,1));x=q*np.cos(a)*w*.5*.7;z=q*np.sin(a)*w*.5;H=h*(1-spread*q**1.2)*rng.uniform(.55,1.);r0=min(w*rng.uniform(.11,.18),h*.42)*(1-.25*q)
        if i==0:x=0;z=rng.uniform(-.2,.2)*w;H=h;r0=min(w*.17,h*.4)
        y=base+r0*.35
        while True:
            f=(y-base)/max(H,1e-3);r=r0*(1.08-.45*f+flare*max(0,f-.6))*rng.uniform(.82,1.12);b=[x+lean*(y-base)+rng.normal()*.12*r,y,z+rng.normal()*.15*r,r,squash]
            if y+r*.9>base+H:
                r=max(.45*r,min(r,base+H-y))
                if r>.25*r0:b[3]=r;B.append(b);grow(b,gens)
                break
            B.append(b);grow(b,gens);y+=r*rng.uniform(.65,.95)
    # a wide low foot, so that it stands on one flat floor
    for _ in range(int(6+w)):
        a=rng.uniform(0,TAU);q=np.sqrt(rng.uniform(0,1));r=min(w*.09,h*.22)*rng.uniform(.6,1.2);b=[q*np.cos(a)*w*.42,base+r*.4,q*np.sin(a)*w*.55,r,.8];B.append(b);grow(b,min(gens,1))
    return np.ascontiguousarray(np.array(B,np.float32))
def stand(rng,az,dist,w,h,base,fine=1.,**k):
    """put a heap at az degrees from the sun (+ to the right), dist km off."""
    a=float((np.pi+np.radians(az))%TAU);px=TAU/8192*dist;B=heap(rng,w,h,base,**k);C.heap_add(a,dist,P(B),len(B),float(max(max(w,h)/210,px*1.2)/fine),float(np.clip(w/9,.12,1.5)),.55,45. if w>1.5 else 30.,float(np.clip(px*1.1,.022,.09)),base,.35,int(rng.integers(1<<30)))
def sheet(kind,tex,size,h,thick,sig,turn,far=420.,tint=(1.,1.,1.)):KEEP.append(tex);C.sheet_add(kind,P(tex),tex.shape[-1],size,h,thick,sig,turn,far);C.sheet_tint(*tint)

# ---------- the five skies ----------
# air: the sun's height in degrees; haze: how much, and how high it reaches (km); dust: the thin veil 19 km up that turns twilights rose;
# ozone (x normal); warm: how much of the evening's yellow the film stock keeps out; teal: how far orange leans to coral and blue to teal; rich: how strong the colours are
def air(sun,haze=.06,high=1.4,dust=.01,ozone=1.2,ground=.35,thin=1.,warm=-.4,teal=.6,rich=1.2,g=(.72,.92,.2)):
    C.heaps_clear();C.sheets_clear();C.beams(0);C.bolts_set(None,0);C.phase_blunt(0);KEEP.clear();p=np.array([np.radians(sun),haze,high,g[0],g[1],g[2],dust,ozone,ground,thin,warm,teal,rich],np.float32);C.air_make(P(p),512);C.air_clear()
def line(r,n,near=95,far=175,w=(6,16),h=(1.4,4.6),base=1.5):
    """a broken line of far clouds along the edge of the world"""
    for i in range(n):stand(r,r.uniform(-180,180),r.uniform(near,far),r.uniform(*w),r.uniform(*h),base,turrets=7,gens=1)
def families(r,n,near=26,far=58,w=(1.,5.2),clear=6,flat=(.28,.5),base=1.45):
    """nearer ones, small and ragged, that stand together"""
    for i in range(n):
        a0=r.uniform(-180,180);d0=r.uniform(near,far)
        for j in range(r.integers(2,6)):
            az=a0+r.normal()*9;x=r.uniform(*w)
            if abs(az)>clear:stand(r,az,d0*r.uniform(.85,1.2),x,x*r.uniform(*flat),base,turrets=6)
def dusk():
    r=np.random.default_rng(21);air(1.7,haze=.045,high=1.5,dust=.03,ozone=1.4,warm=-.5,rich=1.15,teal=.72)
    for az,d,w,h in [(36,78,17,7.6),(-55,92,24,8.6),(-86,60,13,5.6),(101,96,22,8.4),(143,72,15,6.8),(-140,99,20,8.6),(172,86,19,7.4),(-22,124,16,6.2),(66,112,14,6.4),(-112,118,18,7.4)]:stand(r,az,d,w,h,1.5,turrets=11)  # the great ones, far off
    line(r,54);families(r,13);sheet(0,cirrus(4,cover=-.15,n=3072),98,11.6,.09,1.7,.5,tint=(1.42,.88,.60));C.beams(1);return dict(night=.3,level=.32,key=.15,stars=0,fogDen=.00035,cloud=.12,film=(.035,.035),veil=(.27,(1.,.58,.33),(.88,.56,.56),.045))
def ember():
    r=np.random.default_rng(8);air(-1.35,haze=.05,high=1.6,dust=.045,ozone=1.5,warm=-.45,rich=1.05,teal=.78)
    line(r,16,near=130,far=200,h=(.35,.9),w=(8,20),base=1.2);sheet(1,banks(5,cover=-.35),110,5.4,.30,7.,1.45);sheet(0,cirrus(11,cover=.0,n=3072),90,9.2,.08,1.7,1.0,tint=(1.2,.95,.75));return dict(night=.42,level=.22,key=.135,stars=.0,fogDen=.0003,cloud=.12,film=(.10,.055),veil=(.42,(1.,.44,.20),(.66,.42,.52),.05))
def blue():
    r=np.random.default_rng(3);air(-7.6,haze=.05,high=1.8,dust=.05,ozone=1.35,warm=-.4,rich=1.,teal=.7)
    line(r,14,near=130,far=200,h=(.35,.8),w=(8,20),base=1.2);sheet(1,banks(12,cover=-1.2,wide=7.),130,3.4,.16,9.,1.5);sheet(0,cirrus(17,cover=-1.,n=3072),90,8.6,.07,1.5,1.3);return dict(night=.72,level=.055,key=.115,stars=.32,fogDen=.0003,cloud=.12,film=(.17,.24),veil=(.16,(.95,.42,.46),(.30,.36,.55),.05))
def dawn():
    r=np.random.default_rng(14);air(3.1,haze=.018,high=1.2,dust=.008,ozone=1.25,warm=.75,rich=1.06,teal=.62)
    line(r,26,h=(.6,1.9),w=(4,12));sheet(1,cells(6,per=64,cover=-.62),26,4.9,.13,4.5,.9,150.,tint=(1.16,.93,.80));sheet(0,cirrus(23,cover=-.5,n=3072),80,9.0,.07,1.3,.2,tint=(1.15,.95,.78));return dict(night=.12,level=.6,key=.23,stars=0,fogDen=.00025,cloud=.12,film=(.06,.05),veil=(.62,(1.,.74,.42),(1.,.66,.64),.075))
def dust_of_stars(g,n,wide=.034,seed=5):
    """stars too many and too faint for the game to draw one by one, put into the picture itself: n of them, thicker where g (the Milky Way) is bright"""
    H,W=g.shape[:2];r=np.random.default_rng(seed);el=np.arcsin(r.uniform(.004,.93,n));az=r.uniform(0,TAU,n);x=az/TAU*W-.5;y=np.sqrt(el/(np.pi/2))*H-.5;i=np.rint(x).astype(int);j=np.rint(y).astype(int);k=(j>=0)&(j<H);x,y,i,j,el=[a[k] for a in (x,y,i,j,el)];n=len(x)
    lum=g[j,i%W].mean(-1);f=np.minimum(r.uniform(1e-4,1,n)**-.75,22.)*(.05+1.3*lum)*np.exp(-.13/(np.sin(el)+.03));t=r.uniform(0,1,n)[:,None];c=(np.array([.72,.86,1.12])*(1-t)+np.array([1.2,.95,.70])*t)*f[:,None]
    w=np.radians(wide)*max(1,8192/W);sx=w/np.cos(el)/(TAU/W);sy=w/(np.pi*(j+.5)/H/H);o=np.zeros((H*W,3),np.float32)
    for b in range(-4,5):
        for a in range(-4,5):
            q=np.exp(-.5*(((i+a-x)/sx)**2+((j+b-y)/sy)**2));m=(j+b>=0)&(j+b<H)&(q>.004);p=(j[m]+b)*W+(i[m]+a)%W
            for z in range(3):o[:,z]+=np.bincount(p,q[m]*c[m,z],H*W)
    return o.reshape(H,W,3)
def night():
    r=np.random.default_rng(31);air(-16,haze=.04,high=1.6,dust=.0,ozone=1.2);h,w=512,361;v=(np.arange(h)+.5)/h;el=v*v*np.pi/2;a=np.arange(w)/(w-1)*np.pi  # the air's own glow: a green-blue skin 95 km up, seen edge-on it is brighter, and the thick low air dims and warms it
    lay=1/np.sqrt(1-(6363.65/(6363.65+95)*np.cos(el))**2);dim=np.exp(-.13/(np.sin(el)+.035));up=np.array([.016,.056,.100]);glow=np.array([.020,.082,.086]);low=np.array([.060,.090,.115])
    c=(up*(.55+.45*np.sin(el))[:,None]+glow*(lay*dim*.36)[:,None]+low*(np.exp(-el*9)*.62)[:,None])[:,None,:]*(1+.22*np.cos(a)[None,:,None]*np.exp(-el*3)[:,None,None]);c=np.ascontiguousarray(np.broadcast_to(c,(h,w,3)).astype(np.float32));C.air_night(P(c))
    line(r,12,near=110,far=190,h=(.35,.9),w=(8,20),base=1.2);W,H=SIZE;g=np.zeros((H,W//2,3),np.float32);C.galaxy(P(g),W//2,H,P(np.array([.10,np.radians(15.),np.radians(66.)],np.float32)));g=np.repeat(g/np.percentile(g[...,1],99.3),2,1)
    g*=np.array([1.03,.96,1.02])*.80;g+=.075*dust_of_stars(g,620000)
    return dict(night=1.,level=.0075,key=.062,stars=1.6,fogDen=.0003,cloud=.12,expoRange=[3.,9.],back=np.ascontiguousarray(g.astype(np.float32)))

# ---------- the tropical night: 'stars', 'moon', 'storm' and 'stormlit' are one place, and everything that stands still in it is the same in all four ----------
# where things stand, in degrees from the middle of the picture (the last glow), + to the right
PLACE=dict(glow=0.,cone=-17.,milky=50.,storm=104.,moon=-124.,isles=-146.)
MW=[0.,10.5,52.]   # the bright middle of the Milky Way: its place (PLACE.milky), height, and how steeply the band climbs to the right (degrees)
rgb=lambda *a:np.array(a,np.float32)
def rows():W,H=SIZE;v=(np.arange(H)+.5)/H;return v*v*np.pi/2
def off(deg):W,H=SIZE;a=(np.arange(W)+.5)/W*TAU-np.pi-np.radians(deg);return np.abs((a+np.pi)%TAU-np.pi)   # how far round (radians) every column is from a place
def night_air(rose=1.,moon=0.,lift=1.):
    """the clear sky, painted by hand after photographs: indigo above, violet lower, over the sunset a thin band of rose. Light as it stands in the picture"""
    air(-16,haze=.05,high=1.1,dust=.0,ozone=1.2);h,w=512,361;v=(np.arange(h)+.5)/h;el=(v*v*np.pi/2)[:,None,None];a=(np.arange(w)/(w-1)*np.pi)[None,:,None];e=np.degrees(el)
    c=rgb(.00200,.00260,.0116)+rgb(.0032,.0021,.0105)*np.exp(-(e/24)**1.2)+rgb(.0068,.0034,.0105)*np.exp(-(e/7.)**1.15)     # indigo, blue-violet, violet
    s=np.exp(-(a/.72)**2);t=np.exp(-(a/1.65)**2)
    c=c*(1-min(rose,1)*.55*s*np.exp(-(e/3.2)**1.3)*rgb(.4,.8,1.))+rose*(t*rgb(.0052,.0008,.0050)*np.exp(-(e/9.)**1.3)+s*rgb(.0190,.0021,.0062)*np.exp(-(e/3.4)**1.35)+s*rgb(.056,.0110,.0070)*np.exp(-(e/1.35)**1.25)+.35*t*rgb(.016,.0026,.0062)*np.exp(-(e/1.5)**1.3))
    c=c*(1-.30*np.exp(-(e/.55)**1.4)*(1-.6*s))*lift   # the lowest air is thick and a little darker
    c=np.ascontiguousarray(np.broadcast_to(c,(h,w,3)).astype(np.float32));KEEP.append(c);C.air_night(P(c));return c
def grade(o):
    """as such pictures are developed: richer colours, the dark lanes a little deeper"""
    l=o@rgb(.25,.6,.15);l=l[...,None];o=np.maximum(l+(o-l)*1.9,0);return o*(l/(l+.012))**.85*1.75
def milky_way():
    """the Milky Way and the faint stars, without the air before them: kept in build/, because it takes a minute"""
    W,H=SIZE;par=rgb(np.pi+np.radians(PLACE['milky']+MW[0]),np.radians(MW[1]),np.radians(MW[2]));import hashlib;k=hashlib.md5(open(os.path.join(HERE,'milky.c'),'rb').read()+par.tobytes()+b'a').hexdigest()[:8];f=os.path.join(BUILD_,f'milky-{W}-{k}.npy')
    if os.path.exists(f):return np.load(f).astype(np.float32)
    o=np.zeros((H,W,3),np.float32);d=np.zeros((H,W),np.float32);C.milky(P(o),P(d),W,H,P(par));o=grade(o*.052)
    g=np.zeros((H,W,3),np.float32);C.grain(P(g),W,H,P(d),2.4e6,np.radians(.028),.0006,.80,34.,5);o+=g*.00045;np.save(f+'.new.npy',o.astype(np.float16));os.replace(f+'.new.npy',f)
    for n in os.listdir(os.path.dirname(f)):   # what an older milky.c left behind
        if n.startswith(f'milky-{W}-') and n!=os.path.basename(f):os.remove(os.path.join(os.path.dirname(f),n))
    return o
def behind(k=1.):
    """what stands behind the air: the thick low air dims it and warms it"""
    o=milky_way();s=np.sin(rows())[:,None,None];o*=k*np.exp(-.105/(s+.040))*np.exp(-rgb(0,.012,.042)/(s+.035));return o
def broken(seed,cover=0.,n=2048):
    """low cloud torn into rags and islands of every size, thick in the middle and thin at the edges"""
    r=np.random.default_rng(seed);f=field(r,n,2,8,1.6)*.58+field(r,n,8,44,1.0)*.62+field(r,n,30,200,1.05)*.30;return np.ascontiguousarray((sm(.10,2.7,f+cover)**.78*1.15).astype(np.float32))
GAME=False     # --game: skies for the game Salt Pan. No islands in them and no light round the moon, because there the sun, the moon and the land each stand where they want; they go to out/skies/game
def far_heaps(r,skip=()):
    """tropical cumulus along the edge of the world, 60 to 150 km off, some of them towering"""
    for az,d,w,h in [(-41,92,20,6.6),(-33,120,16,5.2),(21,112,18,5.4),(31,84,11,3.9),(83,104,21,6.8),(74,132,15,5.0),(136,96,18,6.2),(151,126,20,6.4),(-74,108,19,6.3),(-88,88,12,4.3),(-168,98,20,6.6),(172,124,15,5.2)]:
        if not any(abs(az-b)<c for b,c in skip):stand(r,az,d,w,h,.9,.72,turrets=10,spread=.62)
    for i in range(40):   # and low banks of small ones, long and flat-footed
        az=r.uniform(-180,180);d=r.uniform(84,170);w=r.uniform(9,24);h=r.uniform(.8,2.1)
        if not any(abs(az-b)<c for b,c in skip):stand(r,az,d,w,h,.9,.72,turrets=9,gens=2 if h>1.4 else 1,squash=.8,spread=.45)
# land: az, distance, half width, half depth, height (km), volcano or chain, roughness, number
def LAND():
    c=PLACE['cone'];i=PLACE['isles'];A=lambda a:float((np.pi+np.radians(a))%TAU)
    return np.array([[A(c),62,15.,14,3.7,1,1,3],[A(c-7.5),86,11,9,1.7,1,1,5],[A(c+8.5),64,7,4,.62,0,1.2,8],[A(c-14),98,13,5,1.0,0,1.,2],[A(c+16),110,9,5,.95,0,1.,12],
                     [A(i),58,8,4,.80,0,1.1,4],[A(i+11),92,13,10,2.3,1,1,9],[A(i-10),74,9,4,.85,0,1.,6],[A(i+25),120,14,6,1.25,0,1.,14],
                     [A(88),104,12,5,1.05,0,1.,7],[A(70),82,6,3,.55,0,1.3,16],[A(128),66,6,4,.72,0,1.1,11],[A(178),100,14,6,1.3,0,1.,13]],np.float32)
def isles(o,sky,moon=None,glow=0.,lamps=1.,body=(.055,.060,.052)):
    """the islands, over the finished picture. sky: the clear air (night_air); moon: (az, el, light); lamps of a few villages at their feet"""
    if GAME:return o
    W,H=SIZE;L=LAND();n=int(np.sqrt(5/90)*H);q=np.zeros((n,W,5),np.float32);az,el,li=moon or (np.pi,.3,rgb(0,0,0));d=rgb(np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az));C.range_make(P(q),W,H,n,P(np.ascontiguousarray(L)),len(L),P(d))
    k,t,nl,up,_=[q[...,i:i+1] for i in range(5)];e=rows()[:n][:,None,None];y=np.maximum(np.tan(e)*t+t*t/(2*7325),.01);hs=.75;tau=t/95*hs/y*(1-np.exp(-y/hs))+t/600;T=np.exp(-tau*rgb(.92,1.,1.12))   # the damp air lies low: their feet drown in it
    j=int(np.sqrt(.5/90)*512);a=off(0.)/np.pi*360;i=np.clip(a.astype(int),0,359);f=(a-i)[:,None];hz=(sky[j,i]*(1-f)+sky[j,i+1]*f)[None]   # the air's own light down there
    amb=sky[200:].mean((0,1))[None,None];body=rgb(*body)*(amb*up+li*nl/np.pi);c=body*T+hz*(1-T)*.86;o[:n,:,:3]=o[:n,:,:3]*(1-k)+c*k;o[:n,:,3:]*=1-k
    # villages: a handful of warm points at the water's edge, never in a row
    r=np.random.default_rng(6);b=np.zeros((n*W,3),np.float32)
    for m in (0,1,2,5,6,7,9,11):
        for g in range(r.integers(1,4)):
            u0=r.uniform(-.62,.62)
            for z in range(r.integers(1,5)):
                a_=L[m,0]+np.arctan(L[m,2]*(u0+r.normal()*.05)/L[m,1]);x=(a_%TAU)/TAU*W;h_=max(.012,abs(r.normal())*.05);el_=np.degrees(np.arctan2(h_+.02,L[m,1]*.93))+.03+r.uniform(0,.05);y_=np.sqrt(el_/90)*H;f=r.uniform(.35,1.)*(70/L[m,1])**2*.16;cc=[rgb(1.,.52,.20),rgb(1.,.66,.36),rgb(1.,.80,.60)][r.integers(3)]*f;sx=.62*W/8192 if W>=8192 else .5;sy=max(.62*TAU/W/(np.pi*(y_+.5)/H/H),.5)
                for J in range(max(0,int(y_-3*sy)),min(n,int(y_+3*sy)+2)):
                    for I in range(int(x)-3,int(x)+4):b[J*W+I%W]+=cc*np.exp(-.5*(((I+.5-x)/sx)**2+((J+.5-y_)/sy)**2))
    o[:n,:,:3]+=b.reshape(n,W,3)*lamps;return o
def stars():
    r=np.random.default_rng(12);c=night_air();lamp(*ROSE);C.phase_blunt(.5);far_heaps(r,[(PLACE['cone'],6)])
    return dict(NIGHT,back=behind(),after=lambda o:isles(o,c))
NIGHT=dict(fix=1,night=1.,level=.0075,key=.085,stars=1.5,starry=1,fogDen=.00022,cloud=.12,expoRange=[2.,14.],marks=PLACE)
ROSE=(np.pi,np.radians(1.2),rgb(.05,.010,.016),rgb(.44,.115,.150),.004,.032)
def lamp(az,el,lo,hi,a,b):C.lamp_set(float(az),float(el),P(lo),P(hi),a,b)
def ang(az,el):
    """the angle (radians) between every dot and one place in the sky"""
    e=rows()[:,None];return np.arccos(np.clip(np.sin(e)*np.sin(el)+np.cos(e)*np.cos(el)*np.cos(off(np.degrees(az-np.pi)))[None],-1,1))[...,None].astype(np.float32)
def gap(tex,size,turn,x,z,r0,r1):
    """slide a sheet so that a hole in it, r0 km wide with cloud round it out to r1, stands at x z"""
    n=tex.shape[0];s=n//256;q=tex.reshape(256,s,256,s).mean((1,3));k=(np.arange(256)+128)%256-128;a,b=np.meshgrid(k,k);r=np.hypot(a,b)*size/256;d=(r<r0)*1.;e=((r>r0*1.3)&(r<r1))*1.;f=np.fft.fft2(q);g=lambda m:np.fft.ifft2(f*np.conj(np.fft.fft2(m/m.sum()))).real
    v=g(e)-3.5*g(d);j,i=np.unravel_index(np.argmax(v),v.shape);u,w=(x*np.cos(turn)+z*np.sin(turn))/size%1*256,(-x*np.sin(turn)+z*np.cos(turn))/size%1*256;return np.ascontiguousarray(np.roll(tex,(int(round(w-j))*s,int(round(u-i))*s),(0,1)))
MOON=(np.radians(13.),rgb(.86,.93,1.12))
def moon():
    """an hour later: the last glow is gone, a big moon low over the islands, broken cloud round it"""
    r=np.random.default_rng(12);el,col=MOON;az=np.pi+np.radians(PLACE['moon']);c=night_air(rose=.13,lift=1.12);lamp(az,el,col*.07,col*.17,-.02,.03);C.phase_blunt(1.);far_heaps(r,[(PLACE['cone'],6)])
    def at(h):q=h/np.tan(el);return float(q*np.cos(az)),float(q*np.sin(az))
    x,z=at(3.3);sheet(1,gap(broken(9,-.35),38,.6,x,z,1.45,4.6),38,3.3,.50,8.5,.6,150.);C.sheet_where(x*1.3,z*1.3,9.,34.)
    x,z=at(9.);sheet(0,cirrus(23,cover=-.7,n=2048),70,9.,.07,.42,2.6,300.);C.sheet_where(x,z,14.,50.)
    a=np.degrees(ang(az,el));halo=lambda:(0 if GAME else 1)*(rgb(.0060,.0075,.0125)*np.exp(-a/16)+rgb(.022,.025,.033)*np.exp(-(a/5.)**.9))
    def after(o):
        # the corona: thin cloud before the moon rings it, white inside, then faint brown and blue
        T=o[...,3:];thin=np.clip(T*(1-T)*4,0,1);ring=rgb(.9,.95,1.)*np.exp(-(a/1.3)**2)+rgb(.75,.42,.22)*np.exp(-((a-1.9)/.55)**2)*.55+rgb(.25,.38,.60)*np.exp(-((a-2.9)/.6)**2)*.30;o[...,:3]+=(0 if GAME else 1)*thin*ring*.10+.35*halo()
        isles(o,c,(az,el,col*.55))
    return dict(NIGHT,key=.088,stars=.95,back=behind(.42)*(1-.75*np.exp(-a/28))+halo(),after=after,lim=.26,spp=5,lamp=dict(at=PLACE['moon'],el=float(el),sun=[float(v) for v in col*.30],soft=.003,disc=[.36,.342,.30]),sunSize=.0135,lunar=1)
def thunder(r):
    """the great cloud: towers that climb behind one another, a dome that breaks through, and the wide flat top the wind draws out"""
    az,d=PLACE['storm'],66.;a=float((np.pi+np.radians(az))%TAU);L=[]
    for z,x,w,h,n,f in [(0,0,12.,12.6,16,.35),(-5.5,-1.5,8.,11.2,9,.2),(5.,-1.,8.5,11.8,9,.25),(-11.,-1,7.,8.,8,0),(10.5,-2,7.,8.8,8,0),(-16.5,0,6.,4.8,6,0),(16.,-1,6.5,5.6,6,0),(-22.,1,6.,2.9,6,0),(22.,0,7.,3.3,6,0)]:
        b=heap(r,w,h,.5,turrets=n,gens=2,flare=f,spread=.30);b[:,2]+=z;b[:,0]+=x;L.append(b)
    for i in range(130):   # where the towers meet the roof of the weather they flow apart: the foot of the anvil, one with the body
        t=r.uniform(0,TAU);q=np.sqrt(r.uniform(0,1));z=1+q*np.cos(t)*9.5;x=q*np.sin(t)*6.5;y=12.7-2.6*q**.7*r.uniform(.2,1);L.append(np.array([[x,y,z,r.uniform(.8,1.9)*(1.15-.4*q),.55]],np.float32))
    for i in range(34):t=r.uniform(0,TAU);q=2.6*np.sqrt(r.uniform(0,1));L.append(np.array([[q*np.cos(t),13.1+1.3*(1-(q/2.6)**2),q*np.sin(t)-.8,r.uniform(.5,1.0),.9]],np.float32))   # the dome that breaks through
    B=np.concatenate(L).astype(np.float32);C.heap_add(a,d,P(np.ascontiguousarray(B)),len(B),.150,1.30,.60,40.,.085,.5,.35,41);Q=[]
    for i in range(420):   # the anvil: thin discs drawn out by the wind, far to the right, ragged at the rim
        t=r.uniform(0,TAU);q=np.sqrt(r.uniform(0,1));e=(1+.22*np.sin(3*t+1)+.14*np.sin(7*t+2.)+.10*np.sin(13*t));z=3.+q*e*np.cos(t)*(20. if np.cos(t)>0 else 11.5);x=q*e*np.sin(t)*9.;k=1-q;Q.append([x,12.85+r.normal()*.10-.25*q,z,(.55+2.0*k)*r.uniform(.7,1.3),.10+.20*k])
    Q=np.ascontiguousarray(np.array(Q,np.float32));C.heap_add(a,d+.5,P(Q),len(Q),.150,.75,.62,7.,.30,11.4,.9,43);return a,d
def spot(a,d,x,y,z):
    """a place in the great cloud (km: away from us, up, to the right) in the world"""
    f=d/6363.65;ca,sa,sf,cf=np.cos(a),np.sin(a),np.sin(f),np.cos(f);X=np.array([cf*ca,-sf,cf*sa]);Y=np.array([sf*ca,cf,sf*sa]);Z=np.array([-sa,0,ca]);return Y*6363.65-np.array([0,6363.65,0])+X*x+Y*y+Z*z
def storm(lit=0):
    r=np.random.default_rng(12);c=night_air();lamp(*ROSE[:2],ROSE[2]*.4,ROSE[3]*.27,*ROSE[4:]);far_heaps(r,[(PLACE['cone'],6),(PLACE['storm'],19)]);a,d=thunder(np.random.default_rng(5));az=np.pi+np.radians(PLACE['storm'])
    if lit:
        col=rgb(.62,.70,1.15);b=[[*spot(a,d,x,y,z),*(col*p*t),rc] for x,y,z,p,rc,t in [(-2.6,6.0,2.2,95,.9,rgb(1,1,1)),(-1.6,11.0,-2.4,60,.9,rgb(.95,.98,1)),(-2.6,3.4,-6.5,26,.7,rgb(1.12,.96,.95)),(-1.5,12.6,9.,22,.9,rgb(.95,1,1.05))]];b=np.ascontiguousarray(np.array(b,np.float32));C.bolts_set(P(b),len(b))
    def after(o):
        if lit:g=np.degrees(ang(az,np.radians(5.)));o[...,:3]+=(rgb(.0062,.0066,.0120)*np.exp(-g/15)+rgb(.012,.013,.022)*np.exp(-g/6))*(.35+.65*o[...,3:])   # the damp air round it lights up too
        isles(o,c)
    J=dict(NIGHT,back=behind(),after=after);J['lamp']=dict(at=PLACE['storm'],el=.12,sun=[.085,.095,.150] if lit else [.0012,.0012,.0020],soft=.18,disc=[0,0,0])
    if lit:J['level']=.010
    return J
def stormlit():return storm(1)

# ---------- one day at the same place: the sun climbs out of the middle of the picture, right over where the last glow stood ----------
# sun's height: brightness, night, key, how violet (the rose and purple before sunrise), high dust, haze
DAY={-10:(.024,.88,.100,1.,.05,.05),-7:(.060,.74,.112,1.,.06,.05),-4.5:(.125,.56,.125,.85,.06,.05),-2:(.21,.42,.138,.55,.05,.045),0.7:(.31,.30,.150,.28,.04,.04),4:(.60,.14,.20,.10,.02,.03),12:(1.2,.04,.27,.0,.01,.024),35:(2.1,.0,.33,.0,.0,.020),78:(2.8,.0,.35,.0,.0,.020)}
def kept(n,make):
    """the same clouds stand in all nine: worked out once, kept in build/ (delete the file after changing them)"""
    f=os.path.join(BUILD_,f'day-{n}.npy')
    if not os.path.exists(f):np.save(f+'.new.npy',make());os.replace(f+'.new.npy',f)
    return np.ascontiguousarray(np.load(f))
def day(e,plain=False):
    """plain: the same sky without the bright glow round the sun, for something that draws the sun itself and moves it (the game)"""
    level,night_,key,violet,dust,haze=DAY[e];r=np.random.default_rng(12);low=float(np.clip((12-e)/12,0,1))
    air(e,haze=haze,high=1.4,dust=dust,ozone=1.35,warm=-.45*low+.65*(1-low),rich=1.08+.20*(1-low),teal=.62*low+.22*(1-low),**(dict(g=(.25,.25,0.)) if plain else {}))
    far_heaps(r,[(PLACE['cone'],6)]);sheet(0,kept('threads',lambda:cirrus(4,cover=-.35,n=3072)) if e<8 else kept('wisps',lambda:cirrus(4,cover=-1.15,n=3072)),98,11.6,.09,1.5 if e<8 else 1.0,.5,tint=(1.12+.23*low,1.12-.22*low,1.12-.47*low))
    if e>8:families(np.random.default_rng(17),16,near=22,far=62,w=(1.6,6.),clear=4,flat=(.30,.55),base=.9)     # by day the trade wind's own clouds: small white heaps
    sheet(1,kept('lumps',lambda:cells(6,per=64,cover=-1.05)),30,5.2,.12,4.0,.9,150.,tint=(1+.2*low,1-.06*low,1-.18*low))
    c=np.zeros((512,361,3),np.float32);C.air_get(P(c));su=np.zeros(3,np.float32);C.air_sun(.01,P(su))
    def after(o,k):
        isles(o,c*k,(np.pi,np.radians(max(e,.5)),su*k),lamps=float(np.clip(-e/6,0,1))*.35,body=(.050,.072,.046) if e>8 else (.055,.060,.052))
        if violet:   # what is teal in clean air is violet in the tropics' damp one: a little red and blue in, green out, most where it is dark
            q=o[...,:3];l=q@rgb(.30,.59,.11);b=np.clip((q[...,2]-q[...,0])/(l+1e-6),0,1)[...,None]*violet;q*=(1+b*rgb(.62,-.34,.30))*(1+violet*rgb(.05,-.13,.05))
    return dict(night=night_,level=level,key=key,stars=0.,fogDen=.00026,cloud=.12,after=after,scaled=1,marks=PLACE,film=(.05+.05*float(np.clip((1.5-e)/5,0,1)),.08+.19*float(np.clip((2.5-e)/5,0,1)) if e<8 else .02))   # red leans to rose while the sun is under the edge

# ---------- the light that belongs to a sky ----------
def light(o,sun,scale,film=lambda c:c):
    """o: the picture. What lights the ground and the trucks under it, in the game's own units: radiance as it stands; ambUp is light
    from above over pi, ambDn from below; sunCol the sun on a plate held square to it, after all that air. With the sun gone, the
    bright side of the sky does the sun's work: as much light as comes more from there than from the other side."""
    H,W=o.shape[:2];s=max(1,W//1024);q=o.reshape(H//(s//2 or 1),s//2 or 1,W//s,s,4).mean((1,3))[...,:3].astype(np.float64) if s>1 else o[...,:3].astype(np.float64);h,w=q.shape[:2]
    v=(np.arange(h)+.5)/h;el=v*v*np.pi/2;dw=(np.cos(el)*v*np.pi/h*(TAU/w))[:,None,None];az=(np.arange(w)+.5)/w*TAU;up=(q*np.sin(el)[:,None,None]*dw).sum((0,1))
    d=np.stack([-np.cos(az)[None]*np.cos(el)[:,None],np.broadcast_to(np.sin(el)[:,None],(h,w)),-np.sin(az)[None]*np.cos(el)[:,None]],-1)  # x toward the sun
    su=np.zeros(3,np.float32);C.air_sun(.01,P(su));su=film(su*scale);el_=np.radians(sun);r=dict(sunEl=float(max(el_,0)),trueEl=float(el_),soft=.003);c=su/max(float(su.max()),1e-9);r['disc']=[round(float(x),4) for x in (c*.72+c.mean()*.28)*(0 if el_<=0 else 1)*max(float(o[...,:3].max()),1.)*3.]
    if su.max()*max(np.sin(el_),0)<.02*up.max():
        # no sun: a broad lamp where the sky is brightest
        side=np.maximum(d[...,0],0)[...,None];a=(q*side*dw).sum((0,1));b=(q*np.maximum(-d[...,0],0)[...,None]*dw).sum((0,1));k=np.maximum(a-b,0)*.85;m=(q*dw).sum(-1);e=np.arctan2((m*d[...,1]*(d[...,0]>.3)).sum(),(m*d[...,0]*(d[...,0]>.3)).sum());e=float(np.clip(e,.06,.5));r.update(sunEl=e,soft=.45);su=k;up=np.maximum(up-k*np.sin(e),up*.3)
    zen=(q*(el>1.0)[:,None,None]*dw).sum((0,1))/(((el>1.0)*dw[:,0,0]).sum()*w);b=(el<.14)&(el>.004);hor=np.median(q[b].mean(0),0);hs=q[b].mean(0);low=(el<.25)[:,None,None]*dw;fog=(q*low).sum((0,1))/(low.sum()*w)
    gnd=.35;dn=(up+su*max(np.sin(el_),0)*(r['soft']<.1))/np.pi*gnd*.5+hor*.18;mean=(q*dw).sum((0,1))/TAU
    r.update({k:[round(float(x),6) for x in a] for k,a in dict(sunCol=su,ambUp=up/np.pi,ambDn=dn,skyZen=zen,skyHor=hor,fogCol=fog*.8,fogAmb=(mean+dn)*.32,glow=hs[w//2-w//40:w//2+w//40].mean(0)).items()});return r
SKIES=dict(dusk=(dusk,1.7),ember=(ember,-1.35),blue=(blue,-7.6),night=(night,-16),dawn=(dawn,3.1),stars=(stars,-16),moon=(moon,-16),storm=(storm,-16),stormlit=(stormlit,-16));SKIES.update({f'day{e:g}':((lambda e=e:day(e)),e) for e in DAY});SKIES.update({f'day{e:g}plain':((lambda e=e:day(e,True)),e) for e in DAY if e>8});SIZE=(8192,1024)

def main():
    global C,SIZE,GAME,OUT
    a=sys.argv[1:];GAME='--game' in a;OUT=os.path.join(OUT,'game') if GAME else OUT;look='--look' in a;small='--small' in a;names=[n for n in a if n[:2]!='--'] or [n for n in SKIES if not n.startswith('day')];C=build();C.noise_make();os.makedirs(OUT,exist_ok=True)
    for n in names:
        t=time.time();f,sun=SKIES[n];W,H=SIZE=(4096,512) if small else (8192,1024);say=lambda s:print(f'{n}: {s} ({time.time()-t:.0f} s)',flush=True)
        t0=time.time();J=f();say(f'{C.heaps()} heaps of cloud');C.heaps_light();say('lit');o=np.zeros((H,W,4),np.float32);back=J.pop('back',None);C.picture(P(o),W,H,1 if small else J.get('spp',3),P(back) if back is not None else None,1e9);del back;C.heaps_clear();say('drawn')
        # brightness: the game wants a dusk of about .1 to 1 and a night of .005 to .05; the middle brightness of the lower sky is set to level
        L=o[...,:3]@np.array([.2126,.7152,.0722],np.float32);v=(np.arange(H)+.5)/H;b=v<.62;say(f"middle brightness {float(np.exp(np.log(np.maximum(L[b],1e-12)).mean())):.5f}");k=1. if J.pop('fix',0) else J['level']/float(np.exp(np.log(np.maximum(L[b],1e-12)).mean()));o[...,:3]*=k;m=o[...,:3].max(-1,keepdims=True);lim=J.pop('lim',60*.0075 if n.startswith('storm') else 60*J['level']);x=np.maximum(m/lim-1,0);o[...,:3]*=(1+x/(1+x))/(1+x)
        if 'after' in J:J.pop('after')(o,k) if J.pop('scaled',0) else J.pop('after')(o)
        J.pop('spp',0)
        # film: a very pure red leans to coral, as it does on film. veil: the last haze over the horizon, lit from all round
        kg,kb=J.pop('film',(0.,0.))
        def film(c):r,g,b=c[...,0].copy(),c[...,1].copy(),c[...,2].copy();c[...,1]=g+kg*np.maximum(r-g,0);c[...,2]=b+kb*np.maximum(r-b,0);return c
        film(o);q=J.pop('veil',None)
        if q:el=v*v*np.pi/2;az=(np.arange(W)+.5)/W*TAU;ta=(.5-.5*np.cos(az))[None,:,None];w=np.exp(-el/q[3])[:,None,None];o[...,:3]=(o[...,:3]+(np.array(q[2])*(1-ta)+np.array(q[1])*ta)*q[0]*J['level']*(1+1.2*ta**4)*w*(1-.55*w)*1.6).astype(np.float32);o[...,3]*=1-.35*w[...,0]
        J=dict(w=W,h=H,name=n,**{k_:v_ for k_,v_ in J.items()},**light(o,sun,k,film));J.setdefault('lunar',0);lamp_=J.pop('lamp',None)
        if lamp_:J.update(lampAt=round(float(np.radians(lamp_['at'])),5),sunEl=lamp_['el'],trueEl=lamp_['el'],soft=lamp_['soft'],disc=lamp_['disc'],sunCol=lamp_['sun'])   # a lamp of its own: the moon, a storm
        np.minimum(o,65000,out=o);o.astype(np.float16).tofile(os.path.join(OUT,n+'.bin'));json.dump(J,open(os.path.join(OUT,n+'.json'),'w'),indent=1);say('saved')
        if look:
            import sheet as S;S.sheet(o,J,os.path.join(OUT,n+'.jpg'));say('sheet')
if __name__=='__main__':main()
