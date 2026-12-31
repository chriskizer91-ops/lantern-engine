"""P2: draws the part. Every step carries on where it stopped (run again until it says 'complete').
   python3 make.py land [minutes]              the land's light, frame by frame → data/parts/P2/land, then its veil curve
   python3 make.py draw [T0 T1] [again] [min=9]  the frames → rough/P2
   the photographs of the wood come first: keys.py (see there)"""
import sys,os,time,numpy as np;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))));import film
t0=time.time();a=[q for q in sys.argv[2:] if '=' not in q and q!='again'];lim=float(next((q[4:] for q in sys.argv if q[:4]=='min='),9))*60;c0=time.process_time()
if sys.argv[1]=='land':
    import aloft
    N=[n for n in range(aloft.A0,aloft.A1+1) if aloft.painted(n) and not os.path.exists(f'{aloft.D}{n:05d}.npz')];k=0
    for n in N:
        if time.time()-t0>lim:break
        aloft.raw(n);k+=1
    print('land',k,'of',len(N),'cpu',round(time.process_time()-c0))
    if k==len(N):aloft.measure();print('complete')
else:
    def due(n):
        """missing, or named in data/parts/P2/redo.txt (lines 'first last', frame numbers) and older than that file"""
        r=film.HERE+'/data/parts/P2/redo.txt'
        if not film.have('P2',n):return True
        return os.path.exists(r) and any(a<=n<=b for a,b in (map(int,l.split()) for l in open(r) if l.strip())) and os.path.getmtime(film.path('P2',n))<os.path.getmtime(r)
    import wood;b=list(map(float,a)) or [0,99];again='again' in sys.argv;N=[n for n in film.span('P2') if b[0]-1e-6<=n/24<=b[1]+1e-6 and (again or due(n))];k=0
    if len(sys.argv)>2 and 'back' in sys.argv:N=N[::-1]
    if N and N[-1]/24>45.1:
        import aloft
        if aloft.veil(50) is None:print('no veil curve yet: only up to 45 s');N=[n for n in N if n/24<45.1]
    for n in N:
        if time.time()-t0>lim:break
        film.save('P2',n,wood.picture(n/24));k+=1
    print('draw',k,'of',len(N),'cpu',round(time.process_time()-c0),'complete' if k==len(N) else '')
