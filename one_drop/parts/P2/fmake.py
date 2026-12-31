"""P2 final: draws everything that is not Blender. Any number of workers may run at once: each takes the next piece nobody has; run again until it says 0 left.
   python3 fmake.py land [min=9]                    the land's light, every third frame → data/parts/P2/f/land
   python3 fmake.py draw T0 T1 [min=9]              the frames → final/P2       (28 to about 39.3 s need the key pictures of jobs.txt in data/parts/P2/fk)
   python3 fmake.py clean                           takes away painted land whose frames are all drawn"""
import sys,os,time,resource;os.environ['FILM']='final';HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,os.path.dirname(os.path.dirname(HERE))];import film
def claim(f):
    """True if this piece is mine: a small file with my number stands beside it while I work; one left by a worker that died is taken over"""
    if os.path.exists(f):return False
    l=f+'.lock';os.makedirs(os.path.dirname(f),exist_ok=True)
    for _ in range(2):
        try:h=os.open(l,os.O_CREAT|os.O_EXCL|os.O_WRONLY);os.write(h,str(os.getpid()).encode());os.close(h);return True
        except FileExistsError:
            try:
                p=int(open(l).read() or 0)
                if p and p!=os.getpid() and os.path.exists(f'/proc/{p}') and b'python' in open(f'/proc/{p}/cmdline','rb').read():return False
                if not p and time.time()-os.path.getmtime(l)<20:return False
                os.remove(l)
            except (FileNotFoundError,ValueError):pass
    return False
def run(N,name,make,lim):
    t=time.time();k=0
    for n in N:
        if time.time()-t>lim*60:break
        f=name(n)
        if not claim(f):continue
        try:make(n);k+=1
        finally:
            try:os.remove(f+'.lock')
            except FileNotFoundError:pass
    left=sum(not os.path.exists(name(n)) for n in N);print('made',k,'left',left,round(time.time()-t),'s',round(time.process_time()),'cpu, memory',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB',flush=True)
if __name__=='__main__':
    a=[q for q in sys.argv[2:] if '=' not in q];lim=float(next((q[4:] for q in sys.argv if q[:4]=='min='),9))
    if sys.argv[1]=='land':import fland as A;N=[n for n in range(A.A0,A.A1+1) if A.painted(n)];run(N,lambda n:f'{A.D}{n:05d}.npz',lambda n:(A.raw(n),A._rc.clear()),lim)
    if sys.argv[1]=='draw':
        import final as F;b=list(map(float,a)) or [36.,99.];N=[n for n in film.span('P2') if b[0]-1e-6<=n/24<=b[1]+1e-6]
        run(N,lambda n:film.path('P2',n),lambda n:film.save('P2',n,F.picture(n/24)),lim)
    if sys.argv[1]=='clean':
        import fland as A
        for n in range(A.A0,A.A1+1):
            f=f'{A.D}{n:05d}.npz'
            if os.path.exists(f) and all(film.have('P2',m) for m in range(n-12,n+13) if m in film.span('P2') and m>=1085):os.remove(f)
