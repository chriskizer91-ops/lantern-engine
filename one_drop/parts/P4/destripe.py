"""the laser measured along north-south lines; neighbouring lines disagree by a metre or three, which low sunlight turns into scratches. what is narrow from east to west, long from north to south and only a few metres high is taken out. lola.npy → lola_d.npy"""
import numpy as np,math,os,sys,time
import scipy.fft as sf
from scipy.ndimage import gaussian_filter1d as G1
C='/home/user/lantern-engine/one_drop/data/parts/P4';A=np.load(C+'/lola.npy',mmap_mode='r');h,w=A.shape;R=46080;O=np.lib.format.open_memmap(C+'/lola_d.npy','w+',np.int16,(h,w));f=sf.rfftfreq(w).astype(np.float32);t0=time.time();nw=int(os.environ.get('HEAVY_CORES',1))
def low(F,rows,km):
    """east-west smoothing, sigma in km on the ground"""
    la=(rows+.5)*180/R;s=km/np.maximum(np.sin(np.radians(la))*2*math.pi*1737.4/w,1e-5);return sf.irfft(F*np.exp(-2*(np.pi*f[None]*np.minimum(s,2e4)[:,None])**2).astype(np.float32),w,axis=1,workers=nw)
P=60;tot=[]
for r in range(0,h,384):
    a,b=max(0,r-P),min(h,r+384+P);rows=np.arange(a,b);x=A[a:b].astype(np.float32)*.5;F=sf.rfft(x,axis=1,workers=nw);s=0
    for wide,cl,ns in((.45,9.,13.),(.30,6.,11.),(.16,3.5,7.)):      # km across, metres at most, points along
        d=x-low(F,rows,wide)if isinstance(s,int) else y-low(sf.rfft(y,axis=1,workers=nw),rows,wide);e=G1(cl*np.tanh(d/cl),ns,axis=0,mode='nearest')*1.15;e=e-low(sf.rfft(e,axis=1,workers=nw),rows,wide);s=s+e;y=x-s
    k=slice(r-a,min(r+384,h)-a);O[r:r+384]=np.clip(y[k]*2,-32768,32767).round();tot.append(float(np.abs(s[k]).mean()));print(r,round(tot[-1],2),'m taken out',round(time.time()-t0),'s',flush=True)
O.flush()
del A,O
if 'chain' in sys.argv or 1:os.chdir(os.path.dirname(os.path.abspath(__file__)));os.execvp('sh',['sh','-c','python3 bakemoon.py heights && python3 bakemoon.py craters && python3 bakemoon.py lightA && touch /tmp/claude-0/s/325160146313/scratchpad/p4/chainA'])
