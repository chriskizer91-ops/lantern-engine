"""works out the bounced light of every hour of the day once, and cuts the woods into blocks (kept in places/ready).   python3 prepare.py [A|B|C ...]"""
from kit8 import *
for L in (sys.argv[1:] or 'ABC'):
    N=[n for (l,n) in LIGHT if l==L];t=time.time();w=world(L,N[0])
    for n in N:relight(w,n);print(L,n,f'{time.time()-t:.0f}s',flush=True)
