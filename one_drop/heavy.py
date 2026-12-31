"""a queue for big jobs, because everybody shares 4 processors and 15 GB.   python3 heavy.py GB CORES -- command …
waits for its turn (first come, first served; a job that fits beside the others may slip past, until the first in line has waited four minutes), then runs the command. GB = the most memory it will need, CORES = 1 to 4"""
import sys,os,json,time,fcntl,subprocess
D='/tmp/heavy_queue';os.makedirs(D,exist_ok=True);GB,CO=13.,4
def alive(p):
    try:os.kill(p,0);return True
    except OSError:return False
def turn(f):
    with open(D+'/lock','a+') as k:
        fcntl.flock(k,fcntl.LOCK_EX);p=D+'/state.json';s=json.load(open(p)) if os.path.exists(p) else [];s=[r for r in s if alive(r['pid'])];o=f(s);json.dump(s,open(p,'w'));return o
gb,co=min(float(sys.argv[1]),GB),min(int(sys.argv[2]),CO);cmd=sys.argv[sys.argv.index('--')+1:];me=os.getpid();t=time.time()
turn(lambda s:s.append(dict(pid=me,gb=gb,co=co,run=False,t=time.time(),cmd=' '.join(cmd)[:80])))
def go(s):
    m=next(r for r in s if r['pid']==me);run=[r for r in s if r['run']];first=next(r for r in s if not r['run']);sk=[r for r in run if r.get('sk')]
    if sum(r['gb'] for r in run)+gb>GB or sum(r['co'] for r in run)+co>CO:return False
    # slipping past is fine while the first in line is new, or when it could still start beside me as soon as the others are done
    if first is not m and time.time()-first.get('t',0)>=240 and not(sum(r['co'] for r in sk)+co+first['co']<=CO and sum(r['gb'] for r in sk)+gb+first['gb']<=GB):return False
    m['run']=True;m['sk']=first is not m;return True
while not turn(go):time.sleep(1.5)
w=time.time()-t;e=dict(os.environ,OMP_NUM_THREADS=str(co),NUMBA_NUM_THREADS=str(co),OPENBLAS_NUM_THREADS=str(co),HEAVY_CORES=str(co));c=subprocess.run(cmd,env=e).returncode;turn(lambda s:s.remove(next(r for r in s if r['pid']==me)));print(f'[waited {w:.0f}s, ran {time.time()-t-w:.0f}s]',file=sys.stderr);sys.exit(c)
