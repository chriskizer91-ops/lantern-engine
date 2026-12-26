"""his own instruments.  two sources: sounds cut out of his first song, and little square waves made from arithmetic.
   S=Cut('song.mp3'); S['boom'] a single hit as an array · crush(x,bits,hold) the bitcrusher · blip(t,m,…) one chip note · say(t,'happy') his voice · play(x,t,…) puts any sound on the tape
   everything goes onto the tape of sound.py, so both can be used together. the song itself is never kept here"""
import numpy as np,math,subprocess
import sound
from sound import SR,put,hz
def lp(x,f,o=2):from scipy.signal import butter,sosfilt;return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x).astype(np.float32)
def hp(x,f,o=2):from scipy.signal import butter,sosfilt;return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x).astype(np.float32)
class Cut:
    """single sounds from Bitcrushed Terror: name -> (second it starts, how long it stands alone)"""
    AT=dict(boom=(52.378,.40),hit=(105.584,.52),deep=(105.170,.40),thump=(8.735,.38),stab=(17.462,.40),drop=(30.556,1.25),stut=(24.150,1.10),hook=(70.255,2.12),snare=(60.560,.145),tick=(102.990,.24),lead=(76.800,.135))
    def __init__(s,path):
        s.x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).T;s.k={}
    def at(s,t,d,out=.03):
        x=s.x[:,int((t-.002)*SR):int((t+d)*SR)].mean(0).copy();n=int(out*SR);x[-n:]*=np.cos(np.linspace(0,np.pi/2,n));x[:60]*=np.linspace(0,1,60);return x/(np.abs(x).max()+1e-6)
    def __getitem__(s,n):
        if n not in s.k:s.k[n]=s.at(*s.AT[n])
        return s.k[n]
class Parts:
    """a song taken apart (Suno gives drums, bass, keyboard, synth … as separate files, "0 Drums.mp3" and so on). a folder with those files, and any whole song beside them.
       P=Parts('folder', harp='harp.mp3', bpm=dict(harp=71)); P.get('drums',t,d) stereo sound · P.bar('drums',7,bars=1,to=bpm) whole bars, any speed, same pitch · P.hit('kick') single sounds that stand alone"""
    HIT=dict(kick=('drums',74.22,.41),knock=('drums',85.68,.26),low=('drums',14.21,.26),clap=('drums',58.405,.15),snap=('drums',84.865,.09),snare=('drums',60.585,.16),hiss=('drums',55.135,.45),hat=('drums',36.04,.10),bass=('bass',55.27,.45),key=('keyboard',72.45,.26),high=('keyboard',95.50,.14),syn=('synth',101.10,.67))
    def __init__(s,folder,**songs):
        import glob,re,os
        s.f={re.sub(r'^\d+ ','',os.path.basename(p)).rsplit('.',1)[0].lower():p for p in glob.glob(folder+'/*.mp3')};s.f.update(songs);s.k={};s.bpm=dict(harp=71.)
    def x(s,n):
        if n not in s.k:s.k[n]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',s.f[n],'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).T
        return s.k[n]
    def get(s,n,t,d,a=.003,r=.02):
        y=s.x(n)[:,int(t*SR):int((t+d)*SR)].copy();i,o=int(a*SR)+1,int(r*SR)+1;y[:,:i]*=np.linspace(0,1,i);y[:,-o:]*=np.linspace(1,0,o);return y
    def bar(s,n,b,bars=1.,to=None,semi=0.):
        q=240/s.bpm.get(n,110.);y=s.get(n,b*q,bars*q,.002,.006);return stretch(y,(to or 0)/(240/q) if to else 1.,semi) if to or semi else y
    def hit(s,k):n,t,d=s.HIT[k];y=s.get(n,t-.002,d,.001,.03).mean(0);return y/(np.abs(y).max()+1e-6)
def stretch(y,speed=1.,semi=0.):
    """faster or slower without changing the notes, or the other way round"""
    c=f'rubberband=tempo={speed}:pitch={2**(semi/12)}:transients=crisp' if RUB else f'asetrate={SR}*{2**(semi/12)},aresample={SR},atempo={speed/2**(semi/12)}'
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',c,'-f','f32le','-'],input=y.T.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).reshape(-1,2).T.copy()
RUB='rubberband' in subprocess.run(['ffmpeg','-hide_banner','-filters'],capture_output=True,text=True).stdout
def wide(y,t,v=.3,w=.2,d=1.):
    """a stereo sound onto the tape"""
    put(y[0].astype(np.float32),t,v*.707,-1.,w,d);put(y[1].astype(np.float32),t,v*.707,1.,w,d)
def glitch(y,t,d,cut=.07,bits=4,hold=14,mix=1.,fall=0.):
    """the tape itself hiccups: the last little piece again and again, in fewer and fewer steps. y: finished stereo music, changed in place. fall: half steps it sinks"""
    a,n,c=int(t*SR),int(d*SR),int(cut*SR);src=y[:,a:a+c].copy();o=np.zeros((2,n),np.float32);k=0;i=0
    while k<n:
        z=pitch2(src,-fall*i*c/n);z[:,:48]*=np.linspace(0,1,48);z[:,-48:]*=np.linspace(1,0,48);m=min(z.shape[1],n-k);o[:,k:k+m]=z[:,:m]*(1-.55*k/n);k+=z.shape[1];i+=1
    o=np.stack([crush(o[0],bits,hold),crush(o[1],bits,hold)]);e=min(int(.02*SR),n);g=np.ones(n);g[-e:]=np.linspace(1,0,e);y[:,a:a+n]=y[:,a:a+n]*(1-g*mix)+o*g*mix
def pitch2(y,semi):return np.stack([pitch(y[0],semi),pitch(y[1],semi)]) if semi else y.copy()
def crush(x,bits=5,hold=6):
    """fewer steps up and down, fewer steps in time. this is his sound"""
    q=2.**(bits-1);n=len(x);y=x[(np.arange(n)//hold)*hold];return (np.round(y*q)/q).astype(np.float32)
def pitch(x,semi):
    """faster and higher, or slower and lower, like an old sampler"""
    r=2**(semi/12);n=int(len(x)/r);return np.interp(np.arange(n)*r,np.arange(len(x)),x).astype(np.float32)
def play(x,t,v=.3,pan=0.,w=.25,d=1.):put(np.asarray(x,np.float32),t,v,pan,w,d)
def square(f,n,duty=.5,ph=0.):
    """a square wave with soft enough corners not to whistle"""
    p=(np.cumsum(np.broadcast_to(f,(n,)))/SR+ph)%1;dt=np.broadcast_to(f,(n,))/SR
    def blep(q):
        y=np.zeros(n);a=q<dt;u=q[a]/dt[a];y[a]=2*u-u*u-1;b=q>1-dt;u=(q[b]-1)/dt[b];y[b]=u*u+2*u+1;return y
    return (np.where(p<duty,1.,-1.)+blep(p)-blep((p-duty)%1)-(2*duty-1)).astype(np.float32)
def blip(t,m,d=.10,v=.06,pan=0.,duty=.25,to=0.,vib=0.,w=.3,bits=5,a=.002,r=.03):
    """one chip note. to: how many half steps it slides, vib: a tremble at the end"""
    n=int((d+r)*SR);k=np.arange(n)/SR;f=hz(m+to*np.clip(k/d,0,1)**.7+vib*np.sin(2*np.pi*7*k)*np.clip((k-.12)/.1,0,1));e=np.minimum(k/a,1)*np.where(k<d,1-.35*k/d,.65*np.exp(-(k-d)*120));put(lp(crush(square(f,n,duty)*e.astype(np.float32),bits,3),9000),t,v,pan,w,.9)
TALK=dict(happy=((0,79,.07,4),(.10,84,.10,5)),what=((0,72,.09,1),(.14,75,.16,7)),oh=((0,79,.22,-7),),scared=tuple((i*.055,91-i%2*5,.04,2) for i in range(6)),sorry=((0,75,.16,-3),(.24,72,.30,-5)),hm=((0,67,.12,2),(.18,66,.10,0)),laugh=tuple((i*.085,84-i*2,.05,3) for i in range(5)),yes=((0,72,.06,0),(.08,79,.14,2)),whisper=((0,84,.05,0),(.09,86,.05,0),(.2,83,.08,-2)))
def say(t,what,v=.05,pan=0.,up=0,duty=.25,slow=1.,**k):
    """he never says words. these are the noises he makes"""
    for q,m,d,to in TALK[what]:blip(t+q*slow,m+up,d*slow,v,pan,duty,to,**k)
def box(t,m,v=.09,pan=0.,w=.7):
    """a music box: a bright tooth of metal and a little wood"""
    f=hz(m);n=int(2.2*SR);k=np.arange(n)/SR;x=np.sin(2*np.pi*f*k)*np.exp(-k*2.6)+.42*np.sin(2*np.pi*f*3.01*k)*np.exp(-k*7)+.16*np.sin(2*np.pi*f*6.2*k)*np.exp(-k*16);x[:900]+=sound.R.standard_normal(900)*np.exp(-np.arange(900)/140)*.10;x*=np.minimum(k/.001,1);put(x.astype(np.float32),t,v,pan,w,.9)
def sub(t,m,d,v=.2,to=0.,a=.01,r=.12,grit=.25):
    """the floor moving"""
    n=int((d+r)*SR);k=np.arange(n)/SR;p=2*np.pi*np.cumsum(hz(m+to*np.clip(k/max(d,.01),0,1)))/SR;x=np.tanh(1.6*np.sin(p))*.8+grit*crush(np.sin(p*2).astype(np.float32),3,10);x*=np.minimum(k/a,1)*np.where(k<d,1,np.exp(-(k-d)*6/r));put(lp(x,1800),t,v,0.,.08,1.)
def whale(t,m,d,v=.10,pan=0.,bend=(0,3,-2,0),w=1.1):
    """a very large voice, a long way down"""
    n=int(d*SR);k=np.linspace(0,1,n);q=m+np.interp(k,np.linspace(0,1,len(bend)),bend)+.12*np.sin(2*np.pi*4.3*k*d)*k;p=2*np.pi*np.cumsum(hz(q))/SR;x=sum(g*np.sin(p*h+h) for h,g in((1,1.),(2,.55),(3,.30),(4,.10),(5,.07)));e=np.sin(np.pi*np.clip(k,0,1))**.7;put(lp((x*e).astype(np.float32),1500),t,v,pan,w,.45)
