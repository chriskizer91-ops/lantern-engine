"""draws a stretch of finished full-size frames with every processor and packs them: python3 frames.py P6 3879 3930   → data/sent/P6_03879.tar
   python3 frames.py open        in the main session: puts packed frames that have arrived into final/ (only where there is none yet)
   python3 frames.py jobs P4 P6 P7   writes parts/PX/jobs.txt for all frames that are still missing here"""
import sys,os,subprocess,glob,tarfile,time
HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(HERE);os.environ['FILM']='final'
import film
t=lambda n:f'{n/24:.4f}'
# part → workers at the same time, command of worker k for frames a to b
HOW=dict(P4=(4,lambda k,a,b:f'cd parts/P4 && python3 full.py draw {t(a-.4)} {t(b+.4)} minutes=60'),
 P6=(4,lambda k,a,b:f'python3 parts/P6/final.py go {k} a={t(a-.4)} b={t(b+.4)} minutes=60'),
 P7=(3,lambda k,a,b:f'WEB_THIN=1 python3 parts/P7/draw.py all {k}/3 {t(a-.4)} {t(b+.4)}'),
 P5=(4,lambda k,a,b:f'python3 parts/P5/paint.py film {a}:{b+1} part={k}/4'))
have=lambda p,n:os.path.exists(f'final/{p}/{n:05d}.jpg')
def draw(p,a,b):
    N,c=HOW[p];e=dict(os.environ,HEAVY_CORES='1',NUMBA_NUM_THREADS='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    for r in range(8):
        miss=[n for n in range(a,b+1) if not have(p,n)]
        if not miss:break
        q=[subprocess.Popen(c(k,a,b),shell=True,env=e) for k in range(min(N,len(miss)))];[x.wait() for x in q]
    else:sys.exit(f'still missing {miss[:9]}')
    os.makedirs('data/sent',exist_ok=True);f=f'data/sent/{p}_{a:05d}.tar'
    with tarfile.open(f+'.part','w') as T:[T.add(f'final/{p}/{n:05d}.jpg',f'{p}/{n:05d}.jpg') for n in range(a,b+1)]
    os.replace(f+'.part',f);print(f,os.path.getsize(f)//2**20,'MB')
def unpack():
    k=0
    for f in sorted(glob.glob('data/sent/*.tar')):
        with tarfile.open(f) as T:
            for m in T:
                p,n=m.name.split('/')
                if p in HOW and n[:5].isdigit() and n.endswith('.jpg') and m.isfile() and not os.path.exists(f'final/{p}/{n}'):
                    os.makedirs(f'final/{p}',exist_ok=True);open(f'final/{p}/{n}.new','wb').write(T.extractfile(m).read());os.replace(f'final/{p}/{n}.new',f'final/{p}/{n}');k+=1
        open(f,'w').close()                                                                                          # the frames are out: keep only the name, the disk is small
    print(k,'frames put in place')
def jobs(P,size=48,keep=0):
    for p in P:
        F=[n for n in film.span(p) if not have(p,n)][keep:];o=[]
        while F:
            a=F[0];b=min(a+size-1,F[-1]);o.append((a,b));F=[n for n in F if n>b]
        open(f'parts/{p}/jobs.txt','w').write('# finished frames, drawn by helpers\n'+''.join(f'frames_{a:05d} | python3 frames.py {p} {a} {b} | 8 | 12 | sent/{p}_{a:05d}.tar\n' for a,b in o));print(p,len(o),'jobs')
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='open':unpack()
    elif a[0]=='jobs':jobs(a[1:])
    else:draw(a[0],int(a[1]),int(a[2]))
