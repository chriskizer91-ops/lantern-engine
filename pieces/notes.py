"""every note at once.  engine/song.py hears beats, bars, parts and one line of tune; this hears the whole chord, note by note,
and answers the questions a picture asks:  what is sounding at second T?  how long since the last deep hit?  how near is the next one?

   H=Score.open('song.mp3')        listens once, remembers the answer next to the song's other notes
   H.keys(T)                       how loud each of the 128 keys is, 0..1
   H.notes                         [(start, length, key, loudness)]  one row for every note
   H.low(T) H.snap(T) H.high(T)    drums as light: up at once, then away       H.swell('low',T)  rises BEFORE the hit and arrives on it
   H.loud(T) H.power(T) H.far(T)   loudness now, strength of this stretch, how far through the piece (0..1)
   H.beat(T) H.bar(T)              which one, and how far into it"""
import sys,os,json,math,hashlib,numpy as np
from bisect import bisect_left
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[p for p in(HERE+'/../engine',) if p not in sys.path]
SR=22050;HOP=441;FR=SR/HOP;LOW,HIGH=28,100          # fifty looks a second; keys E1 to E7
VERSION=8
def ss(a,b,x):
    if a==b:return float(x>=a)
    t=min(1.,max(0.,(x-a)/(b-a)));return t*t*(3-2*t)
# ── hearing the notes
BIN=3                                               # three places to look per key, so a note a little out of tune is still that note
def tall(x):
    """the sound as a tall picture: three rows per key, long looks for deep notes, short looks for high ones"""
    n=(HIGH+31-LOW)*BIN;f0=440*2**((LOW-69-1/BIN)/12);f=f0*2**(np.arange(n)/(12*BIN));f=f[f<SR*.47];T=len(x)//HOP+1;out=np.zeros((len(f),T),np.float32);parts=[]
    for win,pad,lo,hi in((8192,16384,0,170),(4096,16384,130,620),(2048,8192,480,1e9)):
        w=np.hanning(win).astype(np.float32);w/=w.sum()*.5;X=np.pad(x,(win//2,win));S=np.empty((pad//2+1,T),np.float32)
        for k in range(0,T,256):
            q=np.arange(k,min(k+256,T));S[:,q]=np.abs(np.fft.rfft(X[q[:,None]*HOP+np.arange(win)]*w,pad)).T
        i=np.where((f>=lo)&(f<=hi))[0];p=f[i]*pad/SR;j=p.astype(int);u=(p-j)[:,None];v=np.maximum(S[j],S[j+1])*.5+.5*(S[j]*(1-u)+S[j+1]*u);g=np.ones(len(i));ov=lambda a,b,q:np.clip((np.log(q)-math.log(a))/(math.log(b)-math.log(a)),0,1)
        if lo:g*=ov(lo,170 if lo==130 else 620,f[i])
        if hi<1e8:g*=1-ov(130 if hi==170 else 480,hi,f[i])
        out[i]+=v*g[:,None]
    return f,out
def unmix(V,f,rounds=34):
    """which keys, pressed how hard, would make this picture?  every key is tried with a dull and a bright sound"""
    K=np.arange(LOW,HIGH+1);W=[]
    for tilt in(1.9,1.0,.45):
        for k in K:
            w=np.zeros(len(f))
            for h in range(1,13):
                q=440*2**((k-69)/12)*h
                if q>f[-1]:break
                w+=h**-tilt*np.exp(-.5*((np.log2(f/q)*12)/.42)**2)
            W.append(w/np.linalg.norm(w))
    # drums are wide smears, not keys: give them shapes of their own to go into, so they do not turn into notes
    q=np.log2(f/f[0])*12
    for c in np.arange(-2,q[-1]+3,5.):
        for wide in(3.2,8.):w=np.exp(-.5*((q-c)/wide)**2);W.append(w/np.linalg.norm(w))
    W=np.array(W,np.float32).T;V=np.maximum(V,1e-7);A=np.ones((W.shape[1],V.shape[1]),np.float32)*float(V.mean())*.1;WV=W.T@V;WW=W.T@W;lam=.012*float(np.percentile(WV,99.5))
    for _ in range(rounds):A*=WV/(WW@A+lam+1e-9)
    return A[:3*len(K)].reshape(3,len(K),-1).sum(0)
def find(A,x,hits):
    """single notes: where a key goes down, how long it rings.  the exact moment is borrowed from the drums-and-attacks listener"""
    from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mxf
    ref=np.percentile(A.max(0),96)+1e-9;A=A/ref;N=[];H=np.array(sorted(hits)) if len(hits) else np.array([-9.])
    B=gf(A,1.,axis=1);floor=.055+.10*gf(mxf(B.max(0),51),12)
    for k in range(len(A)):
        a=B[k];lag=5 if k+LOW<48 else 4;up=a-np.r_[np.full(lag,a[0]*0),a[:-lag]];i=1
        while i<len(a)-1:
            if up[i]>floor[i]*.62 and up[i]>=up[i-1] and up[i]>=up[i+1] and a[min(i+3,len(a)-1)]>floor[i]:
                pk=float(A[k,i:i+8].max());j=i+2;
                while j<len(a)-1 and a[j]>max(.22*pk,.035) and not (j>i+6 and up[j]>max(floor[j]*.62,.30*pk) and up[j]>=up[j-1] and up[j]>=up[j+1]):j+=1
                t=(i-lag*.5)/FR;q=H[np.argmin(np.abs(H-t))];t=float(q) if abs(q-t)<.075 else t
                if j-i>=4:N.append([max(t,0.),(j-i)/FR,k+LOW,min(pk,1.5)]);i=j-1 if j>i+2 else i
            i+=1
    # a ghost an octave, or an octave and a fifth, above a much louder note that starts with it is only its overtone
    # and a clump of neighbouring deep keys that start together and are gone at once is a drum
    N.sort();keep=[];S=[n[0] for n in N]
    for n in N:
        near=N[bisect_left(S,n[0]-.09):bisect_left(S,n[0]+.09)]
        if n[2]<47:
            by=[m for m in near if m is not n and abs(m[0]-n[0])<.07 and abs(m[2]-n[2])<=2]
            if by and (n[1]<.32 or max(m[3] for m in by)>n[3]):continue
        ghost=False
        for m in near:
            if m is not n and n[2]-m[2] in(12,19,24,28,31) and n[3]<(.42 if n[2]-m[2]==12 else .34)*m[3]:ghost=True;break
        if not ghost:keep.append(n)
    return keep,A
def even(A):
    """soft passages are quiet, not invisible: loudness is measured mostly against the seconds around it"""
    from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mxf
    l=gf(mxf(A.max(0),int(5*FR)|1),FR*1.5);return np.minimum((A/np.maximum(l**.7,.03))**.75,1.2).astype(np.float32)
# ── the written notes, when somebody has them: a MIDI file out of any music program, or a list
def midi(path):
    """[(start, length, key, loudness 0..1)] from a .mid file, tempo changes and all.  drums (channel 10) are left out"""
    b=open(path,'rb').read()
    if b[:4]!=b'MThd':raise SystemExit(f'{path} is not a MIDI file')
    u=lambda o,n:int.from_bytes(b[o:o+n],'big');div=u(12,2);o=8+u(4,4);ev=[]
    for tr in range(u(10,2)):
        while o+8<=len(b) and b[o:o+4]!=b'MTrk':o+=8+u(o+4,4)
        if o+8>len(b):break
        end=o+8+u(o+4,4);o+=8;t=0;st=0
        def num():
            nonlocal o
            v=0
            while True:
                c=b[o];o+=1;v=v<<7|c&127
                if c<128:return v
        while o<end:
            t+=num();c=b[o]
            if c&128:st=c;o+=1
            if st==255:
                k=b[o];o+=1;n=num()
                if k==0x51:ev.append((t,0,'tempo',u(o,3),0))
                o+=n;st=0
            elif st in(240,247):n=num();o+=n;st=0
            else:
                hi=st>>4;n=1 if hi in(12,13) else 2;x=b[o:o+n];o+=n
                if hi in(8,9) and (st&15)!=9:ev.append((t,2 if hi==9 and x[1] else 1,'on' if hi==9 and x[1] else 'off',(st&15,x[0],tr),x[1]))
        o=end
    ev.sort(key=lambda e:e[:2]);sec=0.;last=0;us=500000;down={};N=[];smpte=div&0x8000;per=1/((256-(div>>8))*(div&255)) if smpte else None
    for t,_,k,v,w in ev:
        sec+=(t-last)*(per if smpte else us/1e6/div);last=t
        if k=='tempo':us=v
        elif k=='on':down.setdefault(v,[]).append((sec,w))
        elif down.get(v):a,q=down[v].pop(0);N.append((a,max(sec-a,.03),v[1],q/127))
    return sorted(N)
def written(path,late=0.):
    """notes from a .mid file, or from a .json with "notes": [[start, key, length, loudness?], …]"""
    if path.lower().endswith(('.mid','.midi')):N=midi(path)
    else:N=[(q[0],q[2] if len(q)>2 else .3,int(q[1]),q[3] if len(q)>3 else .8) for q in json.load(open(path))['notes']]
    return [(max(a+late,0.),d,k,v) for a,d,k,v in N if 0<=k<128]
def ring(N,T,real):
    """how loud each key is, all the time, from written notes.  real: what was heard there, so a held note still swells and fades as it was played"""
    A=np.zeros((HIGH-LOW+1,T),np.float32);t=np.arange(T)/FR
    for a,d,k,v in N:
        while k<LOW:k+=12
        while k>HIGH:k-=12
        i,j=max(int(a*FR),0),min(int((a+d+.5)*FR)+1,T)
        if j<=i:continue
        u=t[i:j]-a;e=np.where(u<0,0,np.minimum(u/.02+.3,1))*np.exp(-np.clip(u,0,None)*(.45 if d>.8 else 1.1))*np.where(u<d,1,np.exp(-(u-d)*9));h=real[k-LOW,i:j];h=np.minimum(h/(h.max()+1e-6),1);A[k-LOW,i:j]=np.maximum(A[k-LOW,i:j],(.25+.75*v)*e*(.7+.3*h))
    return A
class Score:
    def __init__(s,M,N,A,lead,loud,a=0.,b=None):
        s.M=M;s.notes=N;s.A=A;s.lead=lead;s.loud_=loud;s.seconds=M['seconds'];s.beats=np.array(M['beats'] or [0.]);s.bars=np.array(M['bars'] or [0.]);s.bpm=max(M['bpm'],30.);s.one=60/s.bpm
        s.hits={k:np.array([[h[0],min(h[1],1.2)] for h in M['hits'][k]] or np.zeros((0,2))).reshape(-1,2) for k in('low','snap','high')};s.hits['note']=np.array([[n[0],min(n[3],1.)] for n in N] or np.zeros((0,2))).reshape(-1,2);s.span(a,b)
    @staticmethod
    def open(path,again=False,notes=None,late=0.,**how):
        """listen to a file (or take the answer from last time).  notes: a MIDI file of the same song, if there is one; late: seconds to shift it by.
        a file with the same name as the song (song.mid beside song.mp3) is found by itself"""
        import song;from paths import OUT
        base=os.path.splitext(path)[0];notes=notes or next((base+e for e in('.mid','.midi','.notes.json') if os.path.exists(base+e)),None);st=os.stat(path);sn=os.stat(notes) if notes else None
        key=hashlib.md5(f'{os.path.abspath(path)}{st.st_size}{int(st.st_mtime)}{VERSION}{sorted(how.items())}{(sn.st_size,int(sn.st_mtime),late) if notes else ""}'.encode()).hexdigest()[:12];d=OUT+'/heard';os.makedirs(d,exist_ok=True);p=f'{d}/{key}.npz'
        if not os.path.exists(p) or again:
            M,_=song.listen(path,verbose=False,**how);x=song.load(path);x=x/(np.abs(x).max()+1e-9);f,V=tall(x);A=unmix(V,f);N,A=find(A,x,[h[0] for k in('low','snap','high','tune') for h in M['hits'][k]])
            if notes:N=written(notes,late);A=ring(N,A.shape[1],A)
            else:A=even(A);N=[[a,d,k,float(min(A[k-LOW,int(a*FR):int(a*FR)+9].max(initial=0.),1.2))] for a,d,k,v in N]
            n=len(x)//HOP+1;r=np.sqrt(np.convolve((np.pad(x,(0,HOP))[:n*HOP].reshape(n,HOP)**2).mean(1),np.ones(3)/3,'same'));r=r/(np.percentile(r,98)+1e-9);t=p+f'.{os.getpid()}.npz';np.savez(t,M=json.dumps(M),N=np.array(N or np.zeros((0,4)),np.float32),A=np.minimum(A,2).astype(np.float16),L=np.array(line(A),np.float32),r=np.minimum(r,1.3).astype(np.float32));os.replace(t,p)
        z=np.load(p);H=Score(json.loads(str(z['M'])),[tuple(float(v) if i!=2 else int(v) for i,v in enumerate(n)) for n in z['N']],z['A'].astype(np.float32),z['L'],z['r']);H.path=os.path.abspath(path);H.kept=p;return H
    def span(s,a=0.,b=None):
        """a piece can be on stage for only part of the song: far(T) then runs 0..1 over that part"""
        s.a=float(a);s.b=float(b if b is not None else s.seconds);return s
    def part(s,a,b):
        import copy;return copy.copy(s).span(a,b)
    # ── what is sounding
    def keys(s,T,hold=0.):
        """loudness of all 128 keys at second T.  hold: seconds a key goes on glowing after it stops"""
        o=np.zeros(128,np.float32);n=s.A.shape[1];p=T*FR;i=int(p)
        if not 0<=i<n-1:return o
        v=s.A[:,i]*(1-p+i)+s.A[:,i+1]*(p-i)
        if hold>0:
            m=int(hold*FR*2.5);j=max(i-m,0);w=np.exp(-(i-np.arange(j,i+1))/(hold*FR));v=np.maximum(v,(s.A[:,j:i+1]*w).max(1))
        o[LOW:HIGH+1]=v;return o
    def tones(s,T,hold=0.):
        """the same, folded into the twelve notes C C# D … B"""
        k=s.keys(T,hold);o=np.zeros(12,np.float32);np.maximum.at(o,np.arange(128)%12,k);return o
    def between(s,t0,t1):
        """the notes that begin from t0 up to t1"""
        if not hasattr(s,'_t'):s._t=np.array([n[0] for n in s.notes])
        return s.notes[int(np.searchsorted(s._t,t0)):int(np.searchsorted(s._t,t1))]
    def tune(s,T):
        """the leading voice: (key, loudness), gliding"""
        i=min(max(T*FR,0),len(s.lead)-1.001);j=int(i);u=i-j;a,b=s.lead[j],s.lead[j+1];return float(a[0]*(1-u)+b[0]*u),float(a[1]*(1-u)+b[1]*u)
    # ── drums
    def _env(s,kind,T,fall):
        h=s.hits[kind];i=int(np.searchsorted(h[:,0],T,side='right'));j=max(i-24,0);u=T-h[j:i,0];return float(1-np.prod(1-np.clip(h[j:i,1],0,1)*np.exp(-u/fall))) if i>j else 0.
    def low(s,T,fall=.28):return s._env('low',T,fall)
    def snap(s,T,fall=.16):return s._env('snap',T,fall)
    def high(s,T,fall=.09):return s._env('high',T,fall)
    def any(s,T,fall=.2):return s._env('note',T,fall)
    def swell(s,kind,T,before=.30,after=.45,least=.25):
        """for solid things: begins to rise before the hit, is full exactly on it, then settles.  never jumps"""
        h=s.hits[kind];v=0.;i0=int(np.searchsorted(h[:,0],T-after*3));i1=int(np.searchsorted(h[:,0],T+before))
        for t,q in h[i0:i1]:
            if q>=least:u=T-t;v=max(v,min(q,1.)*(ss(-before,0,u) if u<0 else (1-ss(0,1,u/(after*2.2)))));
        return v
    def since(s,kind,T,least=0.):
        """(seconds since the last one, how strong it was)"""
        h=s.hits[kind];h=h[h[:,1]>=least];i=int(np.searchsorted(h[:,0],T,side='right'))-1;return (T-h[i,0],h[i,1]) if i>=0 else (99.,0.)
    def until(s,kind,T,least=0.):
        h=s.hits[kind];h=h[h[:,1]>=least];i=int(np.searchsorted(h[:,0],T,side='right'));return (h[i,0]-T,h[i,1]) if i<len(h) else (99.,0.)
    # ── time
    def _count(s,L,T,one):
        i=int(np.searchsorted(L,T+1e-6))-1
        if i<0:return -1,min(max(1-(L[0]-T)/one,0.),1.)
        d=L[i+1]-L[i] if i+1<len(L) else one;return i,min((T-L[i])/d,1.) if i+1<len(L) else ((T-L[i])/d)%1
    def beat(s,T):return s._count(s.beats,T,s.one)
    def bar(s,T):return s._count(s.bars,T,s.one*s.M['meter'])
    def clock(s,T):
        """beats counted without steps: 12.5 is half way from beat 12 to beat 13.  things that turn should turn by this"""
        b=s.beats
        if len(b)<2:return T/s.one
        if T<b[0]:return (T-b[0])/s.one
        if T>=b[-1]:return len(b)-1+(T-b[-1])/s.one
        i=int(np.searchsorted(b,T,side='right'))-1;return i+(T-b[i])/(b[i+1]-b[i])
    def loud(s,T,smooth=.12):
        r=s.loud_;i=T*FR;m=max(int(smooth*FR*2),1);j=np.arange(int(i)-m,int(i)+m+1);w=np.exp(-.5*((j-i)/(smooth*FR+1e-6))**2);k=np.clip(j,0,len(r)-1);return float((r[k]*w*((j>=0)&(j<len(r)))).sum()/w.sum())
    def power(s,T):
        """how strong this stretch of the song is, 0..1, changing slowly.  use it to decide HOW MUCH there is of something"""
        e=s.M['energy'] or [.5]
        if not hasattr(s,'_mid'):q=list(s.bars)+[s.bars[-1]+s.one*s.M['meter']];s._mid=np.array([(a+b)/2 for a,b in zip(q[:-1],q[1:])]);s._e=np.array((list(e)+[e[-1]]*len(s._mid))[:len(s._mid)])
        w=np.exp(-.5*((s._mid-T)/max(1.2*s.one*s.M['meter'],1.))**2)+1e-9;return float((s._e*w).sum()/w.sum())
    def far(s,T):return min(max((T-s.a)/max(s.b-s.a,1e-6),0.),1.)
    def biggest(s):
        """the second of the biggest moment while the piece is on stage: the strong hit with the most behind it"""
        h=np.concatenate([s.hits['low'],s.hits['snap']]);h=h[(h[:,0]>=s.a+.15*(s.b-s.a))&(h[:,0]<=s.b-.3)]
        return float(max(h,key=lambda q:q[1]*.6+s.power(q[0]+.6)+.5*(s.loud(q[0]+.15)-s.loud(q[0]-.25)))[0]) if len(h) else (s.a+s.b)/2
    def hole(s,T,ease=.25):
        """1 inside a silence, 0 outside, with soft edges that stay inside it"""
        return max([ss(a,a+ease,T)*(1-ss(b-min(.06,ease),b,T)) for a,b in s.M.get('holes',[]) if b-a>.5 and a<=T<=b] or [0.])
def line(A):
    """the leading voice: the path through the keys that is loud, high, and does not leap about"""
    T=A.shape[1];n=len(A);w=np.linspace(.55,1.25,n)[:,None];G=np.sqrt(np.minimum(A,1.2))*w;m=np.arange(n);pen=np.minimum(np.abs(m[:,None]-m[None])*.045,.55);c=G[:,0].copy();bk=np.zeros((T,n),np.int16)
    for t in range(1,T):q=c[None]-pen;b=q.argmax(1);bk[t]=b;c=q[m,b]+G[:,t]
    p=np.zeros(T,int);p[-1]=c.argmax()
    for t in range(T-1,0,-1):p[t-1]=bk[t,p[t]]
    from scipy.ndimage import gaussian_filter1d as gf
    v=A[p,np.arange(T)];return np.c_[gf((p+LOW).astype(float),2.),gf(np.minimum(v,1.2),2.)]
if __name__=='__main__':
    H=Score.open(sys.argv[1],again='--again' in sys.argv);print(len(H.notes),'notes,',round(H.seconds,1),'seconds');names='C C# D D# E F F# G G# A A# B'.split()
    for t,d,k,v in H.notes[:40]:print(f'  {t:7.3f}  {d:5.2f} s  {names[k%12]}{k//12-1:<2} {"#"*int(v*20)}')
