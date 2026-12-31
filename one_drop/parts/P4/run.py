"""draws the part, carries on where it stopped; two workers, one thread each; several orders may work on the same stretch.
   python3 ../../heavy.py 2.4 2 -- python3 run.py [from to] [minutes=9]
   python3 run.py redo from to     marks a stretch to be drawn again (data/parts/P4/redo.json), draws nothing"""
import sys,json,os,time,subprocess
a=[x for x in sys.argv[1:] if x.replace('.','').isdigit()];a0,a1=(float(a[0]),float(a[1])) if len(a)>1 else (0,999);mins=float(next((x.split('=')[1] for x in sys.argv if x.startswith('minutes=')),9));t0=time.time();J='/home/user/lantern-engine/one_drop/data/parts/P4/redo.json'
S=json.load(open(J)) if os.path.exists(J) else {}
if 'redo' in sys.argv:S[f'{a0}-{a1}']=time.time();json.dump(S,open(J,'w'));sys.exit()
if 'WORKER' not in os.environ:
    p=[subprocess.Popen([sys.executable]+sys.argv,env=dict(os.environ,WORKER=str(i),NUMBA_NUM_THREADS='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')) for i in range(2)];sys.exit(max(q.wait() for q in p))
from draw import *
cv2.setNumThreads(1);LK=C+'/lock';os.makedirs(LK,exist_ok=True)
def ok(n):
    if not film.have('P4',n):return False
    m=os.path.getmtime(film.path('P4',n));T=film.at(n);return all(m>v for k,v in S.items() if float(k.split('-')[0])<=T<=float(k.split('-')[1]))
def claim(n):
    f=f'{LK}/{n}'
    try:os.close(os.open(f,os.O_CREAT|os.O_EXCL));return True
    except FileExistsError:
        try:
            if time.time()-os.path.getmtime(f)>150:os.utime(f);return True
        except OSError:pass
        return False
F=[n for n in film.span('P4') if a0<=film.at(n)<=a1 and not ok(n)];F=[n for j in(0,4,2,6,1,3,5,7) for n in F if n%8==j];d=0;L=open(C+'/cost.txt','a',1);left=False
for n in F:
    if time.time()-t0>mins*60:left=True;break
    if ok(n) or not claim(n):continue
    c=time.process_time();film.save('P4',n,frame(film.at(n)));d+=1;L.write(f'{n} {time.process_time()-c:.2f}\n')
    try:os.remove(f'{LK}/{n}')
    except OSError:pass
print('drew',d,'of',len(F),'in',round(time.time()-t0),'s,',round(time.process_time()),'s of processor',round(__import__('resource').getrusage(0).ru_maxrss/1e6,2),'GB');sys.exit(3 if left else 0)
