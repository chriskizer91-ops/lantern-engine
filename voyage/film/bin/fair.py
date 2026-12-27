"""Fair turn for a server that keeps its scene loaded: the same tickets as slot.sh, first come, first served.
    import sys;sys.path.insert(0,'/tmp/claude-0/s/342291951561/scratchpad/bin');import fair
    f=fair.grab()        # waits for its turn; f=fair.grab(wait=False) gives None when others are waiting or both slots are taken
    …draw, at most about 270 s…
    fair.release(f)      # then queue again for the next turn"""
import fcntl,os,time
D=os.path.dirname(os.path.abspath(__file__));T=D+'/tickets'
def _alive(t):
    try:os.kill(int(t.rsplit('.',1)[1]),0);return True
    except PermissionError:return True
    except(OSError,ValueError,IndexError):return False
def _ahead(m):
    n=0
    for t in sorted(os.listdir(T)):
        if m and t>=m:break
        if _alive(t):n+=1
    return n
def _try():
    for n in(1,2):
        f=open(f'{D}/slot{n}.lock','a')
        try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);return f
        except OSError:f.close()
def grab(wait=True):
    os.makedirs(T,exist_ok=True)
    if not wait:return None if _ahead(None) else _try()
    m=f'{time.time_ns()}.{os.getpid()}';open(T+'/'+m,'w').close()
    try:
        while 1:
            if not _ahead(m):
                f=_try()
                if f:return f
            time.sleep(.5)
    finally:
        try:os.remove(T+'/'+m)
        except OSError:pass
def release(f):fcntl.flock(f,fcntl.LOCK_UN);f.close()
