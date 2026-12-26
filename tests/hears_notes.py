"""does the note listener hear the right notes? music is made here with every note written down, then it has to find them.
   python3 tests/hears_notes.py            right = found within 60 ms on the right key"""
import os;os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,math,tempfile,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../engine',H+'/../pieces']
from notes import Score
from scipy.io import wavfile
SR=44100
def tone(m,d,kind,r):
    f=440*2**((m-69)/12);n=int((d+.35)*SR);t=np.arange(n)/SR;x=np.zeros(n);k=int(min(14,9000/f))
    for h in range(1,k+1):
        if kind=='piano':a=h**-1.7*np.exp(-t*(.6+.5*h)*(f/260)**.4)
        elif kind=='harp':a=h**-1.4*np.exp(-t*(1.1+.6*h)*(f/330)**.5)
        elif kind=='organ':a=(1.,.5,.35,.3,.08,.12,.04,.12,.03,.03,.02,.02,.02,.02)[h-1]*np.ones(n)
        else:a=h**-1.05*np.ones(n)
        x+=a*np.sin(2*np.pi*f*h*t*(1+(.0025*np.sin(2*np.pi*5*t)*0 if kind!='strings' else 0))+r.uniform(0,6.28))
    at={'strings':.06,'organ':.015}.get(kind,.004);x*=np.minimum(t/at,1)*np.where(t<d,1,np.exp(-(t-d)*22));return x/np.sqrt((x[:int(.25*SR)]**2).mean()+1e-9)
def song(kind,seed,voices,step,n=48,drums=False):
    r=np.random.default_rng(seed);x=np.zeros(int((n*step+3)*SR));N=[];S=[0,2,4,5,7,9,11];root=48+int(r.integers(12));t=.5
    for i in range(n):
        ch=[root+12*(j//2)+S[(int(r.integers(7)) if j==voices-1 else (i//8*3+2*j)%7)] for j in range(voices)]
        if voices>1 and i%4 and kind!='organ':ch=ch[-1:]+([ch[i%voices]] if i%2 else [])
        for m in set(ch):v=r.uniform(.5,1.);d=step*(r.uniform(.9,2.2) if kind!='organ' else .82);y=tone(m+(12 if m==ch[-1] and voices>1 else 0),d,kind,r)*v;i0=int(t*SR);x[i0:i0+len(y)]+=y[:len(x)-i0];N.append((t,m+(12 if m==ch[-1] and voices>1 else 0)))
        if drums:
            q=np.arange(int(.25*SR))/SR;y=np.sin(2*np.pi*np.cumsum(50*(1+2*np.exp(-q*35)))/SR)*np.exp(-q*13)*4 if i%2==0 else r.standard_normal(len(q))*np.exp(-q*28)*1.6;i0=int(t*SR);x[i0:i0+len(y)]+=y
        t+=step*(1+.01*r.standard_normal())
    return x/np.abs(x).max()*.9,N
def grade(p,N):
    s=Score.open(p,again=True);got=[(n[0],n[2],n[3]) for n in s.notes];used=set();hit=0
    for t,m in N:
        c=[(abs(g[0]-t),i) for i,g in enumerate(got) if g[1]==m and abs(g[0]-t)<.06 and i not in used]
        if c:used.add(min(c)[1]);hit+=1
    oct_=sum(1 for i,g in enumerate(got) if i not in used and any(abs(g[0]-t)<.06 and (g[1]-m)%12==0 for t,m in N));return hit/len(N),hit/max(len(got),1),oct_,len(N),len(got)
CASES=(('one harp','harp',1,.25,0),('piano, two hands','piano',3,.30,0),('organ chords','organ',4,.5,0),('strings','strings',3,.5,0),('piano and drums','piano',3,.30,1),('fast harp','harp',1,.12,0))
def one(c):
    nm,k,v,st,dr=c;x,N=song(k,len(nm),v,st,drums=dr)
    with tempfile.TemporaryDirectory() as d:p=d+'/t.wav';wavfile.write(p,SR,(x*32767).astype(np.int16));return nm,grade(p,N)
if __name__=='__main__':
    import multiprocessing as mp;bad=0
    with mp.get_context('spawn').Pool(min(4,os.cpu_count() or 1)) as P:
        for nm,(a,b,o,n,g) in P.imap(one,CASES):bad+=a<.76 or b<.74;print(f'{nm:18s} {n:3d} notes: found {a*100:3.0f}%   of what it reported, right {b*100:3.0f}%  (octave ghosts {o})',flush=True)
    sys.exit(bad>0)
