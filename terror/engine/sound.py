"""instruments made from nothing but arithmetic: strings, choir, brass, piano, harp, bells, drums, wind.
   import sound; sound.start(seconds, bpm); from sound import *; … strings(B(bar,beat),midi,length,loudness,left/right) …"""
import numpy as np,math,json,sys
from scipy.signal import fftconvolve,oaconvolve,butter,sosfilt
import gc
SR=48000;BPM=66.;BEAT=60/BPM;BAR=4*BEAT;hz=lambda m:440*2**((m-69)/12);R=np.random.default_rng(12);N=0;dry=wet=None;KEEP=[];TAB={}
def start(total,bpm,meter=4,seed=12):
    """an empty tape of that many seconds"""
    global BPM,BEAT,BAR,N,dry,wet,R;BPM=float(bpm);BEAT=60/BPM;BAR=meter*BEAT;N=int(total*SR)+SR*3;dry=np.zeros((2,N),np.float32);wet=np.zeros((2,N),np.float32);R=np.random.default_rng(seed);TAB.clear();KEEP.clear()
def put(x,t,v=1.,pan=0.,w=.35,d=1.):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i)
    if n<=0:return
    a=(pan+1)*math.pi/4;L,Rr=math.cos(a)*1.414*v,math.sin(a)*1.414*v
    for c,g in((0,L),(1,Rr)):dry[c,i:i+n]+=x[:n]*g*d;wet[c,i:i+n]+=x[:n]*g*w
def table(kind,m):
    k=(kind,int(m)//3)
    if k in TAB:return TAB[k]
    if kind=='bra':
        f=hz(m);H=np.arange(1,max(2,int(9000/f)));q=H*f;a=H**-.55*np.exp(-q/1900.)*(1+.8*np.exp(-((q-1250)/500.)**2));t=np.arange(4096)/4096*2*np.pi;w=(a[:,None]*np.sin(H[:,None]*t)).sum(0);w/=np.sqrt((w**2).mean());TAB[k]=np.r_[w,w[0]].astype(np.float32);return TAB[k]
    f=hz(m);H=np.arange(1,max(2,int(min(15000,18000)/f)));
    if kind=='str':a=1/H**1.08*np.exp(-H*f/5200.)*(1+.5*np.exp(-((H*f-480)/220.)**2)+.35*np.exp(-((H*f-1500)/500.)**2))
    elif kind=='cho':
        q=H*f;a=1/H**.9*(.12+1.*np.exp(-((q-620)/170.)**2)+.62*np.exp(-((q-1080)/200.)**2)+.20*np.exp(-((q-2600)/320.)**2)+.10*np.exp(-((q-3300)/400.)**2))
    else:a=1/H**1.9
    t=np.arange(4096)/4096*2*np.pi;ph=R.random(len(H))*6.28 if kind!='flu' else H*0;w=(a[:,None]*np.sin(H[:,None]*t+ph[:,None]))
    w=w.sum(0) if len(H)<400 else sum(w);w/=np.sqrt((w**2).mean())+1e-9;TAB[k]=np.r_[w,w[0]].astype(np.float32);return TAB[k]
def osc(tab,f,n,vib=.0035,vr=5.,ph=0.,vd=.5):
    t=np.arange(n)/SR;F=f*(1+vib*np.clip((t-.25)/vd,0,1)*np.sin(2*np.pi*vr*t+ph*7));p=(np.cumsum(F)/SR+ph)%1*4096;i=p.astype(int);u=(p-i).astype(np.float32);return tab[i]*(1-u)+tab[i+1]*u
def env(n,a,r,s=1.):
    e=np.ones(n,np.float32);k=min(int(a*SR),n);e[:k]=np.sin(np.linspace(0,np.pi/2,k))**1.5;q=min(int(r*SR),n);e[n-q:]*=np.cos(np.linspace(0,np.pi/2,q))**1.6;return e
def strings(t,m,d,v=.05,pan=0.,a=.35,r=.6,kind='str',nv=4,w=.55):
    n=int((d+r)*SR);x=np.zeros(n,np.float32);tb=table(kind,m)
    for k in range(nv):x+=osc(tb,hz(m)*2**((R.random()-.5)*(.13 if kind=='str' else .10)/12*1.),n,.0032 if kind=='str' else .0055,4.7+R.random()*1.1,R.random())
    put(x*env(n,a,r)/nv**.5,t,v,pan,w,.7)
def choir(t,m,d,v=.05,pan=0.,a=.7,r=1.1):strings(t,m,d,v,pan,a,r,'cho',5,.85)
def pluck(t,m,v=.12,pan=0.,dec=1.,w=.45,br=1.):
    f=hz(m);n=int(min(4.5,2.2*dec*(440/f)**.35+1.)*SR);tt=np.arange(n)/SR;x=np.zeros(n,np.float32)
    for h in range(1,int(min(14,11000/f))+1):x+=(np.sin(2*np.pi*f*h*(1+.00018*h*h)*tt+R.random()*.4)*np.exp(-tt*(1.1+.62*h)*(f/330)**.5/dec)*(1/h**(1.35/br))*(1. if h%5 else .4)).astype(np.float32)
    x*=np.minimum(tt/.004,1);x[-2000:]*=np.linspace(1,0,2000);put(x,t,v,pan,w,.8)
def piano(t,m,v=.12,pan=0.,w=.42):
    f=hz(m);n=int(4.*SR);tt=np.arange(n)/SR;x=np.zeros(n,np.float32)
    for h in range(1,int(min(9,7000/f))+1):
        q=np.exp(-tt*(.55+.45*h)*(f/260)**.4)*.8+np.exp(-tt*4*h)*.5;x+=(np.sin(2*np.pi*f*h*math.sqrt(1+.0004*h*h)*tt+h)*q/h**1.75).astype(np.float32)
    k=(R.standard_normal(1400)*np.exp(-np.arange(1400)/260)*.02).astype(np.float32);x*=np.minimum(tt/.007,1);x[:1400]+=k;x[-3000:]*=np.linspace(1,0,3000);put(x,t,v,pan,w,.85)
def bell(t,m,v=.08,pan=0.,dec=1.,w=.8):
    f=hz(m);n=int(3.6*dec*SR);tt=np.arange(n)/SR;x=sum(a*np.sin(2*np.pi*f*r*tt)*np.exp(-tt*k/dec) for r,a,k in((1,1,1.5),(2.756,.32,3.6),(5.404,.10,7.),(2.0,.12,2.2)));x*=np.minimum(tt/.002,1);x[-3000:]*=np.linspace(1,0,3000);put(x.astype(np.float32),t,v,pan,w,.55)
def church(t,m=53,v=.2,pan=.1,dec=1.):
    f=hz(m);n=int(8*SR);tt=np.arange(n)/SR;x=sum(a*np.sin(2*np.pi*f*r*tt+r*3+.6*np.sin(2*np.pi*d*tt))*np.exp(-tt*k/dec) for r,a,k,d in((.5,.55,.28,.0),(1,.8,.42,.21),(1.19,.75,.55,.35),(1.5,.35,.8,.1),(2.,.9,.75,.3),(2.52,.30,1.5,0),(2.67,.28,1.6,0),(3.01,.34,2.,0),(4.16,.22,3.,0),(5.43,.14,4.4,0),(6.8,.08,6.,0)));x+=R.standard_normal(n)*np.exp(-tt*60)*.5;x[-9000:]*=np.linspace(1,0,9000);put((x*np.minimum(tt/.0015,1)).astype(np.float32),t,v,pan,1.0,.55)
def drum(t,v=.4,f0=52.,pan=0.,w=.5,d=.9):
    n=int(1.6*SR);tt=np.arange(n)/SR;f=f0*(1+.9*np.exp(-tt*28));x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*3.6/d);b=butter(2,900,'low',fs=SR,output='sos');x+=sosfilt(b,R.standard_normal(n)*np.exp(-tt*30))*.35;put((x*np.minimum(tt/.002,1)).astype(np.float32),t,v*.72,pan,w,1.)
def shaker(t,v=.03,pan=.2):
    n=int(.35*SR);tt=np.arange(n)/SR;x=sum(np.sin(2*np.pi*f*tt+f)*np.exp(-tt*(14+f/900)) for f in(5230,6410,7350,8810,9420,10650))*.2+R.standard_normal(n)*np.exp(-tt*42)*.25;put((x*np.minimum(tt/.003,1)).astype(np.float32),t,v,pan,.5,.7)
def cymbal(t,v=.1,d=3.,swell=0.):
    n=int((d+swell)*SR);tt=np.arange(n)/SR;x=R.standard_normal(n).astype(np.float32);x=sosfilt(butter(2,[3200,14000],'band',fs=SR,output='sos'),x);e=np.where(tt<swell,(tt/max(swell,1e-3))**2.6,np.exp(-(tt-swell)*2.2));put((x*e).astype(np.float32),t-swell,v,0,.6,.6)
def noise(n,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),R.standard_normal(n)).astype(np.float32)
B=lambda b,q=0:b*BAR+q*BEAT
# chords (bass, voices)
CH={'Dm':(38,[57,62,65,69]),'Dm9':(38,[57,60,64,65]),'Bb':(34,[58,62,65,69]),'F':(41,[57,60,65,69]),'C':(36,[55,60,64,67]),'Gm':(43,[58,62,67,70]),'Am':(45,[57,60,64,69]),'A':(45,[57,61,64,69]),'Csus':(36,[55,60,65,67]),'F/A':(45,[57,60,65,72]),'Bb6':(34,[58,62,67,70]),'C7':(36,[55,58,64,67]),'Db':(37,[56,61,65,68]),'F/C':(36,[57,60,65,69]),'Dm/C':(36,[57,62,65,69])}
def pad(b0,seq,vs=.030,vc=0.,vb=.045,per=1,up=0,a=.6):
    for i,c in enumerate(seq):
        ba,vo=CH[c];t=B(b0+i*per);d=BAR*per
        if vb:strings(t,ba,d*.98,vb,0,a*.8,.8,nv=3,w=.4);strings(t,ba+12,d*.98,vb*.45,-.1,a*.8,.8,nv=3,w=.4)
        for j,m in enumerate(vo):
            if vs:strings(t+R.random()*.03,m+up,d*.98,vs,(-.6,-.2,.2,.6)[j],a,.9)
            if vc:choir(t+R.random()*.05,m+up,d*.96,vc,(.5,.15,-.15,-.5)[j],a*1.3,1.2)
def arp(b0,seq,v=.075,pat=(0,1,2,3,2,1,2,1),up=0,inst=pluck,per=1,step=.5):
    for i,c in enumerate(seq):
        ba,vo=CH[c];L=[ba+12]+vo+[vo[0]+12,vo[1]+12]
        for k in range(int(4*per/step)):m=L[pat[k%len(pat)]+1] if k else L[0]+0;inst(B(b0+i*per,k*step)+R.normal()*.006,m+up,v*(1.15 if k%4==0 else .82+.12*R.random()),(-.35+.1*(k%8)),1.) if inst is pluck else inst(B(b0+i*per,k*step)+R.normal()*.006,m+up,v*(1.15 if k%4==0 else .85),-.3+.08*(k%8))
def tune(b0,T,inst,v,up=0,pan=0.,**k):
    for i,b in enumerate(T):
        for q,m,d in b:
            t=B(b0+i,q)
            if inst in(strings,choir):inst(t,m+up,d*BEAT*.98,v,pan,**({'a':.12,'r':.45}|k))
            else:inst(t+R.normal()*.005,m+up,v,pan,**k)
def brass(t,m,d,v=.05,pan=0.,a=.05,r=.22):strings(t,m,d,v,pan,a,r,'bra',3,.6)
def tr(c,u):b,v=CH[c];return b+u,[x+u for x in v]
def pd_(b,c,vs,vc,vb,d=4,o=0,a=.10,r=.35,up=0):
    ba,vo=CH[c];t=B(b,o);l=d*BEAT*.97
    if vb:strings(t,ba,l,vb,0,a*.6,r,nv=3,w=.35);strings(t,ba+12,l,vb*.5,-.1,a*.6,r,nv=3,w=.35)
    for j,m in enumerate(vo):
        if vs:strings(t,m+up,l,vs,(-.6,-.2,.2,.6)[j],a,r+.1)
        if vc:choir(t,m+up,l,vc,(.5,.15,-.15,-.5)[j],a*1.6,r+.35)
def chug(b,c,v,step=.5,n=8,oct=0):
    ba,_=CH[c]
    for k in range(n):strings(B(b,k*step),ba+12+oct,step*BEAT*.55,v*(1.25 if k%4==0 else .85),(-.12,.12)[k%2],.012,.07,nv=3,w=.28)
def run16(b,c,v,pat,up=12,step=.25,inst='str'):
    ba,vo=CH[c];L=vo+[x+12 for x in vo]
    for k in range(int(4/step)):strings(B(b,k*step),L[pat[k%len(pat)]]+up,step*BEAT*.6,v*(1.2 if k%4==0 else .8),-.4+.05*(k%16),.012,.06,nv=2,w=.35)
def mel(b0,T,v,up=0,insts=('str',),pan=0.,leg=.97):
    for i,b in enumerate(T):
        for q,m,d in b:
            for k in insts:
                t=B(b0+i,q);l=d*BEAT*leg
                if k=='str':strings(t,m+up,l,v,pan,.05,.25)
                elif k=='bra':brass(t,m+up,l,v*.8,-.15)
                elif k=='cho':choir(t,m+up,l,v*.55,.1,.09,.4)
                elif k=='pno':piano(t,m+up,v,pan)
                elif k=='bel':bell(t,m+up+12,v*.4,.3,.6)
# ── two layers: the music, then the effects on top of it
def music_done():
    """put the music aside; what comes after is mixed on top (drums, wind, voices)"""
    global dry,wet;KEEP[:]=[dry,wet];dry=np.zeros((2,N),np.float32);wet=np.zeros((2,N),np.float32);TAB.clear();gc.collect()
def ir(sec,dark,seed):
    r=np.random.default_rng(seed);n=int(sec*SR);t=np.arange(n)/SR;o=[]
    for c in range(2):
        x=r.standard_normal(n);a=sosfilt(butter(1,dark,'low',fs=SR,output='sos'),x)*np.exp(-t*6.9/sec)+sosfilt(butter(1,dark*3,'low',fs=SR,output='sos'),r.standard_normal(n))*np.exp(-t*14/sec)*.4;a*=np.minimum(t/.018,1)
        for q in(.013,.021,.034,.047):a[int((q+.004*c)*SR)]+=2.2
        o.append(a/np.sqrt((a**2).sum()))
    return o
def finish(path,total,room=(3.8,3000),room2=(2.6,2400),fade=2.5,knee=.13,power=.42,ride=None,effects=1.):
    """rooms, balance, loudness, and out to a wav file. ride=(times, levels) follows the music up and down"""
    from scipy.io import wavfile
    H1=ir(*room,1);H2=ir(*room2,2);out=np.zeros((2,N),np.float32);conv=lambda x,h:oaconvolve(x,h.astype(np.float32))[:N].astype(np.float32)
    if not KEEP:music_done()
    for c in range(2):
        m=KEEP[0][c]+conv(KEEP[1][c],H1[c]);out[c]=sosfilt(butter(1,28,'high',fs=SR,output='sos'),m).astype(np.float32)
        if ride:out[c]*=np.interp(np.arange(N)/SR,*ride).astype(np.float32)
        out[c]+=(dry[c]+conv(wet[c],H2[c])*.9)*effects;gc.collect()
    q=SR//100;p=(out**2).mean(0);p=p[:len(p)//q*q].reshape(-1,q).mean(1);k=np.ones(25)/25;e=np.sqrt(np.convolve(p,k,'same').clip(1e-12));T=knee;g=np.where(e>T,(T/e)**power,1.);h=np.hanning(33);g=np.convolve(np.pad(g,16,'edge'),h/h.sum(),'valid');g=np.interp(np.arange(N)/q-.5,np.arange(len(g)),g).astype(np.float32);out*=g;out*=.93/np.percentile(np.abs(out[:,::7]),99.97);out=np.tanh(out*1.02)*.97
    n=int(total*SR);out=out[:,:n];k=int(fade*SR);out[:,-k:]*=np.linspace(1,0,k)**1.5;wavfile.write(path,SR,(out.T*32767*.92).astype(np.int16));print('music written:',path,'loudest',round(float(np.abs(out).max()*.92),2))
