"""8-bit Evasion.   python3 film.py list · still name name:second,second … · go [names] · strip name [how many] · join out.mp4 · check
   the shots are in hide1.py … hide9.py ("You Can't See Me"). FILM=act: act1.py … act10.py, the first draft ("A Place to Sit"). pictures are drawn first (go), then the editing table puts in the punches (join)."""
import subprocess,importlib,fcntl,glob,gc,ctypes
LIBC=ctypes.CDLL('libc.so.6')
from kit8 import *
PART=os.environ.get('FILM','hide');ACTS=[f'{PART}{k}' for k in range(1,12) if os.path.exists(f'{HERE}/{PART}{k}.py')]
def shots(names=()):
    o=[]
    for m in ACTS:
        try:o+=importlib.import_module(m).ALL
        except Exception as e:
            print('!!',m,'does not load:',repr(e),flush=True)
    return sorted(o,key=lambda S:S.a)
def times(S,every=1):return [k/FPS for k in range(math.ceil(S.a*FPS-1e-6),math.ceil(S.b*FPS-1e-6))][::every]
def desk():
    """only a few drawings at a time: the machine has 4 processors. waits for a free desk"""
    n=int(os.environ.get('DESKS','4'))
    while True:
        for k in range(n):
            f=open(f'/tmp/desk{k}','w')
            try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);return f
            except OSError:f.close()
        time.sleep(.5)
def picture(sh,T,size=SIZE,spp=None,tell=False):
    w=sh.w;w.mood('morning',**w.q['sky']);w.S.void_=0.;[w.gain(k,v) for k,v in w.g0.items()];w.fr=w.fr0;w.gaps(GAPS.get((w.letter,w.now),[]));w.S.time=T      # every picture starts from the same wood, whatever was drawn before
    cam_=sh.draw(T);w=sh.w;w.S.time=T;x=w.shot(cam_,*size,spp or sh.spp or SPP,seed=1,lit=LIT if size[0]>1000 else None if size[0]<=520 else (size[0]*5//8,size[1]*5//8));im=grade(x,w.q['ex']*sh.ex,grain=0.);return (im,seen(w,cam_)) if tell else im
class Stages:
    def __init__(s,blocks=True):s.w={};s.blocks=blocks;s.sh={}
    def shot(s,S):
        if S.name in s.sh and s.sh[S.name].w.now==S.light:return s.sh[S.name]
        if S.wood not in s.w:s.w.clear();s.sh.clear();s.w[S.wood]=world(S.wood,S.light,s.blocks)
        w=s.w[S.wood];w.fr0=getattr(w,'fr0',w.fr);w.fr=w.fr0
        if w.now!=S.light:relight(w,S.light)
        if not hasattr(w,'g0'):w.g0={k:list(w.S.gain[k]) for k in range(8)}
        if S.name not in s.sh:
            w.mood('morning',**w.q['sky']);w.gaps(GAPS.get((w.letter,w.now),[]))          # the shot before may have moved the sun
            for k in range(4):w.thing(k)                  # an empty stage while the shot gets ready: some shots feel for the ground
            w.loose(None);w.crush([]);pit.holes([]);w.commit();s.sh[S.name]=S(w)
        return s.sh[S.name]
def order(L):return sorted(L,key=lambda S:(S.wood,S.light,S.a))
def go(names):
    every=int(os.environ.get('EVERY','1'));st=Stages();L=order([S for S in shots() if not names or S.name in names])
    for S in L:
        d=f'{OUT}/{S.name}';os.makedirs(d,exist_ok=True);t=time.time();n=0;Q=[T for T in times(S,every) if not os.path.exists(f'{d}/{round(T*FPS):05d}.jpg')]
        if not Q:continue
        for T in Q:
            f=f'{d}/{round(T*FPS):05d}.jpg'
            if os.path.exists(f):continue
            try:k=os.open(f+'.lock',os.O_CREAT|os.O_EXCL)                       # so that several workers can share one shot
            except FileExistsError:continue
            try:
                im,e=picture(st.shot(S),T,tell=True);save(f+'.part.jpg',im,96);os.rename(f+'.part.jpg',f);n+=1
                with open(f'{OUT}/eyes.txt','a') as g:g.write(f'{S.name} {T:.3f} {e[0]:.2f} {e[1]:.2f}\n')          # how much of his eyes can be seen, in every picture
            finally:os.close(k);os.remove(f+'.lock')
        st.sh.clear();gc.collect();LIBC.malloc_trim(0)          # a finished shot is let go, or four painters fill the machine
        print(S.name,n,f'drawn, {time.time()-t:.0f}s, {int(open("/proc/self/statm").read().split()[1])*4096/1e9:.1f} GB',flush=True)
def label(im,s):im=im.copy();cv2.putText(im,s,(8,im.shape[0]-9),0,.5,(0,0,0),3,16);cv2.putText(im,s,(8,im.shape[0]-9),0,.5,(255,255,255),1,16);return im
def sheet(I,f,cols):
    while len(I)%cols:I.append(np.zeros_like(I[0]))
    save(f,np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]),90)
def still(args,size=(800,450),spp=3,cols=2,out=None):
    ALL=shots(args);Q=[]
    for q in args:
        n,_,t=q.partition(':');S=[S for S in ALL if S.name==n]
        if not S:print('no shot called',n);continue
        S=S[0];Q+=[(S,float(x)) for x in t.split(',')] if t else [(S,S.a+(S.b-S.a)*f) for f in(.06,.35,.65,.94)]
    lock=desk();st=Stages();I=[]
    for S,T in Q:
        im,e=picture(st.shot(S),T,size,spp,True);bad=[x for x in e if 0<=x<.7];print(S.name,round(T,2),'eyes seen',tuple(round(x,2) for x in e),'   <-- SOMETHING COVERS HIS EYES' if bad else '',flush=True);I.append(label(im,f'{S.name} {T:.2f}'))
    f=out or f"{ROOT}/out/look/{'_'.join(sorted({S.name for S,_ in Q}))[:80]}.jpg";os.makedirs(os.path.dirname(f),exist_ok=True);sheet(I,f,cols);print('->',f)
def strip(name,n=15):
    """a shot's movement at a glance"""
    lock=desk();st=Stages()
    for S in order([S for S in shots() if S.name in name]):_strip(S,st,n)
def _strip(S,st,n):
    I=[];name=S.name
    for k in range(n):T=S.a+(S.b-S.a-.02)*k/(n-1);I.append(label(picture(st.shot(S),T,(400,225),2),f'{T:.2f}'))
    f=f'{ROOT}/out/look/strip_{name}.jpg';os.makedirs(os.path.dirname(f),exist_ok=True);sheet(I,f,5);print('->',f)
def check():
    L=shots();e=0
    for x,y in zip(L,L[1:]):
        if abs(x.b-y.a)>1e-3:print('hole or overlap:',x.name,x.b,y.name,y.a);e+=1
    print(len(L),'shots',L[0].a,'to',L[-1].b,'problems:',e)
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else 'list'
    if c=='list':
        for S in shots():print(f'{S.name:10s} {S.a:7.2f} – {S.b:7.2f}  {S.wood} {S.light:6s} {(S.__doc__ or "").strip()}')
    elif c=='go':go(sys.argv[2:])
    elif c=='still':still(sys.argv[2:])
    elif c=='strip':q=sys.argv[2:];n=[int(x) for x in q if x.isdigit()];strip([x for x in q if not x.isdigit()],n[0] if n else 15)
    elif c=='check':check()
    elif c=='join':from table import join_film;join_film(sys.argv[2])
