"""does the listener hear right? songs are made here with beats written down exactly, then it has to find them.
   python3 tests/listener.py"""
import sys,os,math,json,tempfile,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../engine')
import song
from scipy.io import wavfile
SR=44100
class Tape:
    def __init__(s,sec,seed):s.x=np.zeros(int(sec*SR)+SR*2,np.float32);s.r=np.random.default_rng(seed)
    def put(s,t,y,v):i=int(t*SR);n=min(len(y),len(s.x)-i);n>0 and i>=0 and s.x.__setitem__(slice(i,i+n),s.x[i:i+n]+y[:n]*v)
    def kick(s,t,v=.8):n=int(.3*SR);k=np.arange(n)/SR;s.put(t,np.sin(2*np.pi*np.cumsum(50*(1+2.2*np.exp(-k*35)))/SR)*np.exp(-k*13),v)
    def snare(s,t,v=.5):n=int(.2*SR);k=np.arange(n)/SR;s.put(t,s.r.standard_normal(n)*np.exp(-k*24)*.6+np.sin(2*np.pi*190*k)*np.exp(-k*20)*.5,v)
    def hat(s,t,v=.12):n=int(.06*SR);k=np.arange(n)/SR;y=np.diff(s.r.standard_normal(n+1));s.put(t,y*np.exp(-k*70)*.5,v)
    def note(s,t,m,d,v=.12,soft=.006):n=int((d+.3)*SR);k=np.arange(n)/SR;f=440*2**((m-69)/12);y=sum(np.sin(2*np.pi*f*h*k+h)/h**1.5*np.exp(-k*(1.2+.8*h)) for h in range(1,7));s.put(t,y*np.minimum(k/soft,1)*np.minimum((k[-1]-k)/.1,1),v)
def clock(bpm,n,drift,wob,r):
    t=[.7]
    for i in range(n):t.append(t[-1]+60/(bpm*(1+drift*math.sin(i/n*9.4)+wob*r.standard_normal())))
    return np.array(t)
def make(kind,bpm,bars,drift=0.,wob=0.,seed=1):
    m=3 if kind=='waltz' else 4;r=np.random.default_rng(seed);T=clock(bpm,bars*m+m,drift,wob,r);tp=Tape(T[-1]+1,seed);at=lambda b:float(np.interp(b,np.arange(len(T)),T))+r.standard_normal()*.004;C=[(45,3),(41,4),(48,4),(43,4)];S=[0,3,5,7,10,12]
    for b in range(bars):
        q,th=C[(b//(2 if m==3 else 1))%4];loud=(.55,1.,.7,1.)[b*4//bars]
        if kind=='ballad':
            for i,k in enumerate((0,7,12,12+th,19,12+th,12,7)):tp.note(at(b*4+i*.5),q+k,1.2,.10+.05*(i==0))
            for h in(0,2):tp.note(at(b*4+h),q+24+S[r.integers(6)],1.,.13)
        elif kind=='waltz':
            tp.note(at(b*3),q-12+12,.6,.22);[tp.note(at(b*3+h),q+12+k,.3,.07) for h in(1,2) for k in(0,th,7)];tp.note(at(b*3),q+24+S[r.integers(6)],1.,.13)
        else:
            for h in range(4):
                h%2==0 and tp.kick(at(b*4+h),.8*loud);h%2 and tp.snare(at(b*4+h),.5*loud);[tp.hat(at(b*4+h+e),.14*loud) for e in(0,.5)];[tp.note(at(b*4+h+e),q-12+12,.22,.12*loud) for e in(0,.5)]
            [tp.note(at(b*4),q+12+k,1.4,.07*loud) for k in(0,th,7)]
            for h in range(4):r.random()<.6 and tp.note(at(b*4+h+.5*(r.random()<.4)),q+24+S[r.integers(6)],.4,.10)
    n=int((T[bars*m]+1.2)*SR);x=tp.x[:n];return x/np.abs(x).max()*.9,T[:bars*m+1],T[:bars*m+1:m],m
def match(a,b,w=.07):
    i=j=n=0;d=[]
    while i<len(a) and j<len(b):
        q=a[i]-b[j]
        if abs(q)<=w:n+=1;d.append(abs(q));i+=1;j+=1
        elif q<0:i+=1
        else:j+=1
    return 2*n/(len(a)+len(b)+1e-9),np.median(d)*1000 if d else 999
if __name__=='__main__':
    bad=0
    for name,a in {'steady rock, 128':('rock',128,40),'loose drummer, 97':('rock',97,36,.03,.012),'slow, 72':('rock',72,28,.01,.005),'fast, 174':('rock',174,56),'waltz, 142':('waltz',142,48,.02,.008),'piano ballad, 84':('ballad',84,28,.04,.015)}.items():
        x,T,D,m=make(*a);p=os.path.join(tempfile.mkdtemp(),'t.wav');wavfile.write(p,SR,(x*32767).astype(np.int16));M,_=song.listen(p,False);b=np.array(M['beats']);b=b[(b>T[0]-.2)&(b<T[-1]+.2)];R={'':match(b,T),' (counted double)':match(b,np.sort(np.r_[T,(T[1:]+T[:-1])/2])),' (counted half)':max(match(b,T[::2]),match(b,T[1::2]))};k=max(R,key=lambda k:R[k][0]-(.02 if k else 0));f,ms=R[k];bad+=f<.97
        print(f"{name:20s} heard {M['bpm']:6.1f}, {M['meter']} to a bar (true {m})   beats right {f*100:5.1f}%{k}   off by {ms:.0f} thousandths of a second")
    print('all good' if not bad else f'{bad} songs below 97%');sys.exit(bad>0)
