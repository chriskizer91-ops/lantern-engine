"""does every piece keep its promises?   python3 tests/pieces.py            all of them, side by side
                                       python3 tests/pieces.py sand ink   only these
wide, square and tall · the same picture whenever it is asked for · no broken numbers · something to see, and it moves · copes with silence and with a song without notes"""
import os;os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,time,tempfile,shutil,traceback,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../pieces',H+'/../engine']
SR=44100
def songs(d):
    """nine seconds of harp over a drum with a silence in the middle; and nine seconds of almost nothing"""
    from scipy.io import wavfile
    x=np.zeros(9*SR);r=np.random.default_rng(3)
    for i in range(32):
        t=.3+i*.25
        if 4.<t<5.6:continue
        f=440*2**(((0,4,7,12,16,12,7,4)[i%8]-9+(-5 if i//8%2 else 0))/12);k=np.arange(int(1.2*SR))/SR;y=sum(np.sin(TAU*f*h*k)*h**-1.4*np.exp(-k*(1.5+h)) for h in range(1,7))*.3
        if i%4==0:y+=np.sin(TAU*np.cumsum(50*(1+2*np.exp(-k*30)))/SR)*np.exp(-k*9)*.9
        a=int(t*SR);y=y[:len(x)-a];x[a:a+len(y)]+=y
    p=d+'/harp.wav';wavfile.write(p,SR,(x/np.abs(x).max()*30000).astype(np.int16));q=d+'/nothing.wav';wavfile.write(q,SR,(r.standard_normal(9*SR)*6).astype(np.int16));return p,q
TAU=2*np.pi
def try_(a):
    name,p,q=a;os.environ['LANTERN_THREADS']='1';out=[];t00=time.time()
    from kit import make,Score
    try:
        S=Score.open(p);ok=lambda c,m:out.append(m) if not c else None;ms=[]
        for W,Hh in((640,360),(400,400),(360,640)):
            f=make(name,S,W,Hh,0.,S.seconds,3);t=time.time();T=(.5,2.3,4.9,6.1,8.);I=[]
            for u in T:
                L=f.light(u);ok(L.shape==(Hh,W,3),f'{W}x{Hh}: wrong shape {L.shape}');ok(np.isfinite(L).all(),f'{W}x{Hh} at {u}: broken numbers');ok(L.min()>-1e-3,f'{W}x{Hh} at {u}: light below zero ({L.min():.3f})');I.append(f.picture(u).astype(int))
            ms.append((time.time()-t)/len(T)*1000);ok(max(i.mean() for i in I)>3,f'{W}x{Hh}: nothing to see');ok(min(np.abs(a-b).mean() for a,b in zip(I,I[1:]))>.15,f'{W}x{Hh}: it stands still')
            g=make(name,S,W,Hh,0.,S.seconds,3)
            if g.memory:g.shelf();shutil.rmtree(g.shelf(),ignore_errors=True)
            g.light(8.);J=g.picture(2.3).astype(int);d=np.abs(J-I[1]);ok(d.mean()<.02 and d.max()<=6,f'{W}x{Hh}: another picture when asked in another order (mean {d.mean():.3f}, worst {d.max()})')
        N=Score.open(q);f=make(name,N,320,180,0.,N.seconds,3);[f.picture(u) for u in(0.,3.,8.9)]
        f=make(name,S,320,180,5.,7.,3);[f.picture(u) for u in(5.,6.,6.97)]
    except BaseException as e:out.append(traceback.format_exc()[-900:]);ms=[0]
    return name,out,max(ms),time.time()-t00
if __name__=='__main__':
    import kit,multiprocessing as mp
    L=sys.argv[1:] or list(kit.pieces());bad=0
    with tempfile.TemporaryDirectory() as d:
        p,q=songs(d);kit.Score.open(p);kit.Score.open(q)
        with mp.get_context('spawn').Pool(min(4,os.cpu_count() or 1,len(L))) as P:
            for n,o,ms,t in P.imap_unordered(try_,[(n,p,q) for n in L]):bad+=bool(o);print(f"{n:12s} {'good' if not o else 'NOT GOOD'}   {ms:5.0f} ms a picture at 640x360   ({t:.0f} s)"+''.join('\n     '+m for m in o),flush=True)
    sys.exit(bad>0)
