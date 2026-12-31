"""the slow steps of the final film, for any number of workers at once: each takes the next piece nobody has.   FILM=final python3 work.py land | earth [minutes]"""
import sys,os,time;os.environ['FILM']='final';from path import *
def claim(f):
    """True if this piece is mine: a small file with my number stands beside it while I work. a file left by a worker that died is taken over"""
    if os.path.exists(f):return False
    l=f+'.lock'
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
def done(f):
    try:os.remove(f+'.lock')
    except FileNotFoundError:pass
def run(N,name,make,lim,all_=None):
    t=time.time();k=0
    for n in N:
        if time.time()-t>lim*60:break
        f=name(n)
        if not claim(f):continue
        try:make(n);k+=1
        finally:done(f)
    left=sum(not os.path.exists(name(n)) for n in (all_ or N));print('made',k,'left',left,round(time.time()-t),'s',round(time.process_time()),'cpu',flush=True);return left
if __name__=='__main__':
    import frame as FR;lim=float(sys.argv[2]) if len(sys.argv)>2 else 8.5
    if sys.argv[1]=='land':run(FR.KEYS,FR.landfile,lambda n:FR.paint(n,1920,9 if n<1504 else 4),lim)
    if sys.argv[1]=='earth':run(FR.EKEYS,lambda n:f'{FR.ED}{n:05d}.npy',lambda n:(FR.ekey(n,1920,2),FR._ek.clear()),lim)
