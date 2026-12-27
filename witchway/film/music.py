"""the film's sound: Christopher's own song from the game, cut on its bars, with a few quiet sounds of the place under it
   python3 film/music.py out/film.wav        bars(): when each bar of the cut song starts, in film time"""
import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import SONG
SR=48000
# from, to (seconds of the song). The joins were chosen by comparing every pair of bars: chords and loudness match on both sides
CUT=[(0.,30.04),(42.04,54.04),(78.05,90.03),(111.79,129.)]
BARS=[.42,3.42,6.42,9.38,12.10,15.04,18.04,21.04,24.04,27.04,30.04,33.04,36.04,39.04,42.04,45.04,48.04,51.04,54.04,57.04,60.04,63.04,66.05,69.05,72.04,75.04,78.05,81.05,84.04,87.04,90.03,93.02,96.,98.98,102.2,105.4,108.6,111.79,114.80,117.79,120.79,123.79,126.78]
def film(t):
    o=0
    for a,b in CUT:
        if a-1e-6<=t<b-1e-6: return o+t-a
        o+=b-a
def bars(): return [q for q in map(film,BARS) if q is not None]
LONG=sum(b-a for a,b in CUT)
def song():
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',SONG,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2); n=int(LONG*SR)+SR; out=np.zeros((n,2)); f=int(.018*SR); o=0
    for k,(a,b) in enumerate(CUT):   # each piece fades over the next in 36 thousandths of a second, centred on the bar line
        i=int(a*SR)-(f if k else 0); j=min(int(b*SR)+f,len(x)); p=x[i:j].astype(float).copy(); r=np.sin(np.linspace(0,np.pi/2,2*f))[:,None]
        if k: p[:2*f]*=r
        if k<len(CUT)-1: p[-2*f:]*=r[::-1]
        s=int(o*SR)-(f if k else 0); p=p[:n-s]; out[s:s+len(p)]+=p; o+=b-a
    return out
rnd=np.random.default_rng(3)
def band(x,lo,hi): X=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(len(x),1/SR); g=1/(1+(lo/np.maximum(f,1))**4)*1/(1+(f/hi)**4); return np.fft.irfft(X*(g if x.ndim==1 else g[:,None]),len(x),axis=0)
def step(v=1.):
    """a boot heel on wet stone"""
    n=int(.22*SR); t=np.arange(n)/SR; x=band(rnd.normal(0,1,n),180,2600)*np.exp(-t*55)*.9+np.sin(6.283*(95*t-60*t*t))*np.exp(-t*42)*.55+band(rnd.normal(0,1,n),2500,7500)*np.exp(-((t-.012)/.010)**2)*.35+band(rnd.normal(0,1,n),900,5000)*np.exp(-np.maximum(t-.055,0)*40)*(t>.055)*.16; return x*v*rnd.uniform(.8,1.1)
def anvil(v=1.):
    n=int(2.2*SR); t=np.arange(n)/SR; x=sum(a*np.sin(6.283*f*t+p)*np.exp(-t*d) for f,a,d,p in((1180,.5,3.4,0),(2465,.42,4.6,1),(3712,.30,6.5,2),(5290,.22,9.,.5),(7410,.12,14.,3),(612,.25,7.,1.2))); return (x+band(rnd.normal(0,1,n),1500,9000)*np.exp(-t*120)*.9+np.sin(6.283*110*t)*np.exp(-t*38)*.7)*v
def chime(fs,gap=.09,v=1.):
    n=int(3.2*SR); o=np.zeros((n,2)); 
    for k,f in enumerate(fs):
        s=int(k*gap*SR); t=np.arange(n-s)/SR; x=(np.sin(6.283*f*t)*np.exp(-t*2.6)+.35*np.sin(6.283*f*2.756*t)*np.exp(-t*5.5)+.12*np.sin(6.283*f*5.4*t)*np.exp(-t*11))*(1-np.exp(-t*900)); p=.5+.35*np.sin(k*2.1); o[s:,0]+=x*(1-p); o[s:,1]+=x*p
    return o*v/len(fs)**.5
def crackle(d):
    n=int(d*SR); x=np.zeros(n); k=rnd.integers(0,n-2000,int(d*26))
    for i in k: m=int(rnd.uniform(40,500)); x[i:i+m]+=rnd.normal(0,1,m)*np.exp(-np.arange(m)/m*6)*rnd.uniform(.1,1)**2.5
    return band(x,700,8000)*1.1+band(rnd.normal(0,1,n),60,420)*.55*(1+.4*np.interp(np.arange(n),np.linspace(0,n,int(d*5)+2),rnd.uniform(-1,1,int(d*5)+2)))
def wind(d): n=int(d*SR); a=np.interp(np.arange(n),np.linspace(0,n,int(d/2.2)+3),rnd.uniform(.3,1,int(d/2.2)+3)); return np.stack([band(rnd.normal(0,1,n),140,900)*a for _ in 'lr'],1)
def crickets(d):
    n=int(d*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for f,r,p,ph in((4350,2.6,.25,0),(4720,2.1,.8,.7),(4080,1.7,.55,1.9)): e=np.clip(np.sin(6.283*(t*r+ph)),0,1)**3*(.5+.5*np.sign(np.sin(6.283*31*t))); x=np.sin(6.283*f*t)*e; o+=np.c_[x*(1-p),x*p]
    return o
def build(cues,out):
    """cues: [(time, kind, loudness, extra)]"""
    x=song(); n=len(x); y=np.zeros_like(x)
    def lay(s,t,p=.5,g=1.):
        s=s if s.ndim==2 else np.c_[s*np.sqrt(1-p),s*np.sqrt(p)]*1.2; i=int(t*SR)
        if i<0: s=s[-i:]; i=0
        s=s[:max(n-i,0)]; y[i:i+len(s)]+=s*g
    for t,k,g,e in cues:
        if k=='step': lay(step(),t,e if e is not None else .5,g)
        elif k=='anvil': lay(anvil(),t,.55,g)
        elif k=='chime': lay(chime(e or [1244.5,1568,1865,2489]),t,.5,g)
        else:
            d=e; s={'fire':crackle,'wind':wind,'crickets':crickets}[k](d); m=len(s); q=int(min(.8,d/3)*SR); w=np.ones(m); w[:q]=np.linspace(0,1,q)**2; w[-q:]=np.linspace(1,0,q)**2; lay(s*(w if s.ndim==1 else w[:,None]),t,.5,g)
    r=np.random.default_rng(1); m=int(1.3*SR); ir=np.stack([band(r.normal(0,1,m),300,5200)*np.exp(-np.arange(m)/SR*5.2) for _ in 'lr'],1); ir/=np.sqrt((ir**2).sum(0)); N=1<<int(np.ceil(np.log2(n+m))); wet=np.stack([np.fft.irfft(np.fft.rfft(y[:,i],N)*np.fft.rfft(ir[:,i],N),N)[:n] for i in(0,1)],1); z=x+y+wet*.45
    n2=int(LONG*SR); z=z[:n2]; f=int(1.2*SR); z[-f:]*=np.linspace(1,0,f)[:,None]**1.3; k=.97/max(np.abs(z).max(),.97); z*=k; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_s16le',out],input=z.astype(np.float32).tobytes(),check=True); print(out,round(len(z)/SR,2),'s, turned down to',round(k,2))
if __name__=='__main__': print([round(b,2) for b in bars()],LONG); build([],sys.argv[1] if len(sys.argv)>1 else 'out/film.wav')
