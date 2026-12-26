"""what every piece is made with.

A PIECE is one way of seeing music.  It is one file in pieces/, with one class that can answer one question:
what light is there at second T?

    class Sand(Piece):
        name='sand'; plain='one sentence for people'
        def begin(s): …                      once: build what does not change
        def light(s,T): return L             light at second T: floats, height x width x 3, 0 = black, 1 = bright, more = dazzling

It is given s.H (the song, see notes.py), s.W s.H_ (size in pixels), s.a s.b (when it is on stage), s.seed, and s.how (wishes, as a dictionary).
It must work in any shape: wide, square, tall.  s.u is the length to measure with: half of the shorter side, in pixels.
The middle of the picture is s.cx, s.cy.  Nothing may depend on which picture was asked for before.

Things with MEMORY (sand, ink, birds) are made of steps, and use the class Remembers instead:
        def start(s): return dict(p=array, …)        how it all begins
        def step(s,q,T,dt): …                        move q on by one picture, in place
        def draw(s,q,T): return L                    what it looks like now
They are rehearsed once, and the kit keeps a snapshot every few seconds, so many workers can each start in the middle.

Light, not paint: pieces return light so they can be added to each other, reflected, blurred or laid over a place.  develop() comes last, once."""
import os,sys,math,json,hashlib,subprocess,time,numpy as np,cv2,ctypes as ct
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[p for p in(HERE,HERE+'/../engine') if p not in sys.path]
from paths import OW,OH,BUILD,FONTS,OUT
from notes import Score,ss
TAU=math.tau;FPS=30
mix=lambda a,b,t:a+(b-a)*t
P=lambda a:a.ctypes.data_as(ct.c_void_p);F_=ct.c_float;I_=ct.c_int
f32=lambda a:np.ascontiguousarray(np.asarray(a,np.float32))
def fast(n):
    """pieces/<n>.c, made ready the first time it is needed and whenever it has changed"""
    c=f'{HERE}/{n}.c';o=f'{BUILD}/piece_{n}.so';os.makedirs(BUILD,exist_ok=True)
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(c):
        t=f'{o}.{os.getpid()}';r=subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-w','-o',t,c,'-lm','-lmvec'],capture_output=True,text=True)
        if r.returncode:raise SystemExit(f'{c} does not compile:\n{r.stderr[-3000:]}')
        os.replace(t,o)
    return ct.CDLL(o)
K=fast('kit')
def threads(n):
    """how many processors one picture may use.  1 when many workers draw side by side"""
    K.threads(int(n));cv2.setNumThreads(int(n))
threads(int(os.environ.get('LANTERN_THREADS','1')))
# ── colour.  colours are typed as they look on screen and turned into light
def rgb(h,k=1.):
    """'#ffcc66' -> light"""
    v=np.array([int(h[i:i+2],16) for i in(1,3,5)],float)/255;return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4).astype(np.float32)*k
def lum(L):return L@np.array([.2126,.7152,.0722],np.float32)
# one colour for each note, the same in every piece.  neighbours in harmony (a fifth apart) are neighbours in colour, so chords that belong together look it
FIFTHS=['#ff4a38','#ff8a2a','#ffc83c','#b9e04a','#4fd88a','#35d6cf','#48a8ff','#5c6cff','#8f58ff','#c653f0','#f050b8','#ff4f7c']       # C G D A E B F# C# G# D# A# F
NOTE=np.array([rgb(FIFTHS[(k*7)%12]) for k in range(12)],np.float32)
def ramp(stops,n=1024):
    """a colour scale: [(0,'#000010'),(.5,'#..'),(1,'#..')] -> n x 3 light"""
    x=np.linspace(0,1,n);p=[q[0] for q in stops];c=np.array([rgb(q[1]) if isinstance(q[1],str) else q[1] for q in stops],float)**(1/2.2);return np.stack([np.interp(x,p,c[:,k]) for k in range(3)],1).astype(np.float32)**2.2
def through(R,v):
    """numbers 0..1 -> colours on the scale R, smooth in between"""
    p=np.clip(v,0,1)*(len(R)-1.001);i=p.astype(np.int32);u=(p-i)[...,None].astype(np.float32);return R[i]*(1-u)+R[i+1]*u
# ── light
def blank(W,H,c=0.):o=np.empty((H,W,3),np.float32);o[:]=c;return o
def dots(L,p):
    """soft round lights: rows of x, y, radius, r, g, b (pixels)"""
    p=f32(p)
    if len(p):K.dots(P(L),L.shape[1],L.shape[0],len(p),P(p))
    return L
def grains(L,xy,c,k=1.):
    """very many tiny grains: xy n x 2 pixels, c one colour or n x 3"""
    xy=f32(xy);c=f32(c);K.grains(P(L),L.shape[1],L.shape[0],len(xy),P(xy),P(c),int(c.ndim==1),F_(k));return L
def lines(L,s):
    """lines of light: rows of x0 y0 x1 y1 width0 width1 r0 g0 b0 r1 g1 b1"""
    s=f32(s)
    if len(s):K.lines(P(L),L.shape[1],L.shape[0],len(s),P(s))
    return L
def curve(L,xy,w,c):
    """one smooth line through many points.  w and c may change along it"""
    xy=f32(xy);n=len(xy);w=np.broadcast_to(np.asarray(w,np.float32),(n,));c=np.broadcast_to(np.asarray(c,np.float32),(n,3));return lines(L,np.concatenate([xy[:-1],xy[1:],w[:-1,None],w[1:,None],c[:-1],c[1:]],1))
def clouds(W,H,scale,at=(0.,0.),z=0.,octaves=4,gain=.5):
    """soft noise, about -1..1.  scale: how many lumps across the shorter side.  z moves it without sliding"""
    o=np.empty((H,W),np.float32);k=scale/min(W,H);K.clouds(P(o),W,H,F_(k),F_(k),F_(at[0]),F_(at[1]),F_(z),octaves,F_(gain));return o
def look(I,mx,my):
    """the picture I, looked at through bent glass: result(x,y) = I(mx,my), in pixels of I"""
    I=f32(I);c=1 if I.ndim==2 else I.shape[2];M=np.stack([mx,my],-1).astype(np.float32);o=np.empty((*mx.shape,c),np.float32);K.look(P(I),I.shape[1],I.shape[0],c,P(np.ascontiguousarray(M)),mx.size,P(o));return o[...,0] if I.ndim==2 else o
def glow(L):
    """light that spreads in the eye: near and far together"""
    H,W=L.shape[:2];a=cv2.resize(np.minimum(L,12.),(max(W//2,8),max(H//2,8)),interpolation=cv2.INTER_AREA);C=[a]
    while min(C[-1].shape[:2])>12 and len(C)<7:C.append(cv2.pyrDown(C[-1]))
    n=len(C)
    for i in range(n-1,0,-1):C[i-1]=C[i-1]+cv2.resize(C[i],(C[i-1].shape[1],C[i-1].shape[0]),interpolation=cv2.INTER_LINEAR)*.92
    return cv2.resize(C[0]/n,(W,H),interpolation=cv2.INTER_LINEAR)
def develop(L,ex=1.,bloom=.10,sat=1.,toe=.012,grain=.010,vig=.18,fade=1.,seed=0):
    """light -> a finished picture (bytes, red first).  the only place where brightness is squeezed into what a screen can show"""
    L=f32(L);H,W=L.shape[:2];o=np.empty((H,W,3),np.uint8);B=glow(L) if bloom>0 else None;K.develop(P(L),P(np.ascontiguousarray(B)) if B is not None else None,W,H,F_(ex),F_(bloom),F_(sat),F_(toe),F_(grain),F_(vig),P(f32(np.broadcast_to(fade,(3,)))),ct.c_uint32(int(seed)&0xffffffff),P(o));return o
def words(W,H,lines_,y,gap=1.25,cx=.5):
    """lettering as a sheet 0..1.  lines_: [(text, font, size, spacing)]; size in 1/1080 of the shorter side, made smaller if it would not fit.  fonts: cg500 cg500i cg600 marc"""
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);yy=y*H;k=min(W,H)/1080
    for tx,fn,sz,tr in lines_:
        sz=sz*k;w=0
        while True:
            f=ImageFont.truetype(f'{FONTS}/{fn}.ttf',max(sz,4));w=[f.getlength(c)+tr*sz for c in tx]
            if sum(w)<=W*.88 or sz<6:break
            sz*=.94
        x=W*cx-(sum(w)-tr*sz)/2
        for c,q in zip(tx,w):d.text((x,yy),c,font=f,fill=255,anchor='ls');x+=q
        yy+=sz*gap
    return np.asarray(im,np.float32)/255
# ── the contract
class Piece:
    name='piece';plain='';memory=False
    eye={}                                            # how develop() should look at it, e.g. dict(ex=1.2, bloom=.2)
    def __init__(s,H,W=OW,H_=OH,a=0.,b=None,seed=7,**how):
        s.H=H.part(a,b);s.W,s.H_=int(W),int(H_);s.a,s.b=s.H.a,s.H.b;s.seed=int(seed);s.how=how;s.cx,s.cy=W/2,H_/2;s.u=min(W,H_)/2;s.R=np.random.default_rng(seed);s.begin()
    def begin(s):pass
    def light(s,T):raise NotImplementedError
    def eye_at(s,T):return s.eye
    def rehearse(s,until=None,say=None):
        """pieces inside this piece (something reflected, something in the sky) may have a memory of their own"""
        for g in list(vars(s).values()):isinstance(g,Piece) and g.rehearse(until,say)
    def picture(s,T,**k):T=float(T);return develop(s.light(T),**{**s.eye_at(T),'seed':round(T*FPS),**k})
    def grid(s):
        """x and y of every pixel, 0 in the middle, 1 at the nearer edge, y up"""
        return np.meshgrid((np.arange(s.W,dtype=np.float32)+.5-s.cx)/s.u,-(np.arange(s.H_,dtype=np.float32)+.5-s.cy)/s.u)
class Remembers(Piece):
    """a piece that moves on from picture to picture.  .light(T) is still allowed for any T"""
    memory=True;every=60;version=1
    q=None;n=None
    def start(s):raise NotImplementedError
    def step(s,q,T,dt):raise NotImplementedError
    def draw(s,q,T):raise NotImplementedError
    def shelf(s):
        """where the snapshots of this very piece are kept (another song, a new mix under the old name, another speed, size, seed or changed code: another shelf)"""
        if not hasattr(s,'_shelf'):
            src=b''.join(open(f'{HERE}/{f}','rb').read() for f in sorted(os.listdir(HERE)) if f.split('.')[0]==type(s).__module__ and f.endswith(('.py','.c')));k=json.dumps([s.name,os.path.basename(getattr(s.H,'kept','')) or getattr(s.H,'path',''),s.H.seconds,s.W,s.H_,s.a,s.b,s.seed,{k:repr(v) for k,v in sorted(s.how.items())},s.version]).encode();s._shelf=f"{OUT}/rehearsed/{s.name}_{hashlib.md5(k+src).hexdigest()[:12]}"
        return s._shelf
    def _keep(s,n,q):os.makedirs(s.shelf(),exist_ok=True);t=f'{s.shelf()}/{n:06d}.{os.getpid()}.tmp.npz';np.savez(t,**q);os.replace(t,f'{s.shelf()}/{n:06d}.npz')
    def _kept(s):return sorted(int(f[:-4]) for f in (os.listdir(s.shelf()) if os.path.isdir(s.shelf()) else []) if f.endswith('.npz') and f[:-4].isdigit())
    def reach(s,n,keep=False):
        """bring the memory to picture n, from the nearest snapshot before it"""
        if s.n is None or s.n>n or n-s.n>s.every:
            c=[k for k in s._kept() if k<=n]
            if c and (s.n is None or s.n>n or c[-1]>s.n):z=np.load(f'{s.shelf()}/{c[-1]:06d}.npz');s.q={k:z[k].copy() for k in z.files};s.n=c[-1]
            elif s.n is None or s.n>n:s.q=s.start();s.n=0
        while s.n<n:
            if keep and s.n%s.every==0:s._keep(s.n,s.q)
            s.step(s.q,s.a+(s.n+1)/FPS,1/FPS);s.n+=1
        return s.q
    def rehearse(s,until=None,say=None):
        """walk through once and keep a snapshot every few seconds.  carries on where an earlier rehearsal stopped"""
        n=math.ceil(((until if until is not None else s.b)-s.a)*FPS);k=s._kept();t=time.time()
        if k and k[-1]>=n-s.every:return
        import glob,shutil
        for d in sorted(glob.glob(f'{OUT}/rehearsed/{s.name}_*'),key=os.path.getmtime)[:-6]:shutil.rmtree(d,ignore_errors=True)          # only the last few songs of every piece are remembered
        s.reach(n,keep=True);say and print(f'{s.name}: rehearsed {n} pictures in {time.time()-t:.0f} s',flush=True)
    def light(s,T):return s.draw(s.reach(max(round((T-s.a)*FPS),0)),T)
def pieces():
    """every piece there is: name -> file.  a file is a piece if it says  PIECE=TheClass"""
    o={}
    for f in sorted(os.listdir(HERE)):
        if f.endswith('.py'):
            for l in open(f'{HERE}/{f}'):
                if l.startswith('PIECE='):o[f[:-3]]=f;break
    return o
def make(name,*a,**k):
    import importlib
    if name not in pieces():raise SystemExit(f'there is no piece called {name}. there are: '+', '.join(pieces()))
    return importlib.import_module(name).PIECE(*a,**k)
def sheet(I,c=3,w=640):
    """many pictures (red first) side by side on one"""
    h=round(w*I[0].shape[0]/I[0].shape[1]);I=[cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA) for i in I];I+=[np.zeros_like(I[0])]*(-len(I)%c);return np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)])
def save(p,I):os.makedirs(os.path.dirname(os.path.abspath(p)),exist_ok=True);cv2.imwrite(p,I[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,92] if p.lower().endswith((".jpg",".jpeg")) else []);return p
