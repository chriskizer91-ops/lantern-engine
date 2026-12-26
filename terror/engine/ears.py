"""closer listening, for the shadow look: every plucked note and how high it is, every bass slam and how far it slides,
   and the long voice (a violin, a singer) as one line that rises and falls."""
import numpy as np
from scipy.signal import stft,find_peaks,butter,sosfiltfilt
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mxf,uniform_filter1d as uf,median_filter
from song import load
SR=22050
def plucks(x):
    """[(second, strength 0..1, note number)]"""
    h=110;f,t,Z=stft(x,SR,nperseg=512,noverlap=512-h,nfft=1024);S=np.abs(Z).astype(np.float32);del Z;ed=np.geomspace(230,5200,26);E=np.stack([S[(f>=a)&(f<max(b,a+45))].sum(0) for a,b in zip(ed[:-1],ed[1:])]);E/=np.percentile(E.sum(0),98)
    L=np.log1p(60*E);d=np.maximum(L-np.pad(mxf(L,3,axis=0),((0,0),(3,0)),mode='edge')[:,:L.shape[1]],0).sum(0);d=gf(d,1.);d=d/(.5*gf(mxf(d,401),120)+.5*np.percentile(d,99));d=d-uf(d,61)
    i,p=find_peaks(d,height=.10,distance=13,prominence=.09)
    n=np.arange(50,96);fr=440*2**((n-69)/12);F=np.fft.rfftfreq(8192,1/SR);W=np.hanning(4096).astype(np.float32);X=np.pad(x,(8192,8192));ix=[(j,w,int(np.searchsorted(F,q*k*2**(-.35/12))),max(int(np.searchsorted(F,q*k*2**(.35/12))),int(np.searchsorted(F,q*k*2**(-.35/12)))+1)) for k,w in((1,1.),(2,.55),(3,.3)) for j,q in enumerate(fr*1.)]
    def tones(c):
        Y=np.abs(np.fft.rfft(X[int(c)+8192-2048:int(c)+8192+2048]*W,8192));g=np.zeros(len(n))
        for j,w,a,b in ix:
            if a<len(Y):g[j]+=w*np.sqrt(Y[a:b].max())
        return g
    o=[];tk=h/SR
    for q,s in zip(i,p['peak_heights']):
        a=tones((q-14)*h);b=tones((q+14)*h);g=b-a*.92;g=g-.45*np.r_[0,g[:-1]].clip(0)-.45*np.r_[g[1:],0].clip(0)
        g[12:]-=.35*g[:-12].clip(0);k=np.argsort(-g)[:2];o.append((round(q*tk,4),round(float(min(s,1.)),3),int(n[k[0]])))
        if g[k[1]]>.72*g[k[0]] and s>.35:o.append((round(q*tk,4),round(float(min(s,1.)*.7),3),int(n[k[1]])))
    return o
def slams(x):
    """[(second, strength 0..1, how long the bass rings, gap to the one before)]: deep hits, on the exact start of the sound"""
    lo=sosfiltfilt(butter(4,[30,120],'band',fs=SR,output='sos'),x);h=110;e=np.sqrt(np.maximum(uf(lo.astype(float)**2,441),0))[::h];tk=h/SR;ref=max(np.percentile(e,97),.004);le=np.log(e+.01*ref);d=le-np.r_[np.full(12,le[0]),le[:-12]];i,_=find_peaks(d,height=.5,distance=26);full=np.sqrt(np.maximum(uf(x.astype(float)**2,33),0))[::22];o=[]
    for q in i:
        pk=e[q:q+40].max()
        if pk<.24*ref:continue
        # the sharp edge of the hit is in the full sound, near the rise of the bass
        c=np.arange(max(int((q*tk-.09)/.000998),30),min(int((q*tk+.03)/.000998),len(full)-30));s=np.array([full[k:k+18].max()/(full[k-25:k].max()+1e-3) for k in c]);t=c[int(np.argmax(s))]*22/SR;j=q
        while j<len(e)-1 and e[j]>.30*pk and (j-q)*tk<3.5:j+=1
        o.append([round(float(t),4),round(float(min(pk/ref,1.2)),3),round((j-q)*tk,3)])
    r=[]
    for k in o:
        if r and k[0]-r[-1][0]<.16:
            if k[1]>r[-1][1]*1.25:r[-1]=k
        else:r.append(k)
    return r,[round(float(v),3) for v in np.minimum(gf(e,3)[::4]/ref,1.2)],4*tk
def voice(x,lo=300,hi=1500):
    """the long line: (loudness, note) fifty times a second"""
    h=441;f,t,Z=stft(x,SR,nperseg=2048,noverlap=2048-h,nfft=4096);S=np.abs(Z)[f<6500].astype(np.float32);del Z;f=f[f<6500];H=median_filter(S,size=(1,19));P=median_filter(S[::1,::1],size=(31,1));H=H*(H**2/(H**2+(1.0*P)**2+1e-12))
    n=np.arange(64,91,.25);fr=440*2**((n-69)/12);G=sum(w*np.stack([np.sqrt(H[min(int(q*k/f[1]+.5),len(H)-1)]) for q in fr]) for k,w in((1,1.),(2,.7),(3,.5),(4,.35)));G=np.nan_to_num(G);loud=np.sqrt((H[(f>lo)&(f<4500)]**2).sum(0));loud=gf(loud/np.percentile(loud,97),4);G=G/(G.max(0,keepdims=True)+1e-9);T=G.shape[1];c=G[:,0].copy();bk=np.zeros(G.shape,int);m=np.arange(len(n));pen=np.minimum(np.abs(m[:,None]-m[None])*.035,.6)
    for k in range(1,T):q=c[None]-pen;b=q.argmax(1);bk[:,k]=b;c=q[m,b]+G[:,k]
    p=np.zeros(T,int);p[-1]=c.argmax()
    for k in range(T-1,0,-1):p[k-1]=bk[p[k],k]
    return [round(float(v),3) for v in np.minimum(loud,1.2)],[round(float(v),2) for v in gf(n[p],1.5)],h/SR
def more(path):
    x=load(path);x=x/(np.abs(x).max()+1e-9);s,b,bt=slams(x);v,p,vt=voice(x);h=220;r=np.sqrt(np.maximum(uf(x.astype(float)**2,1103),0))[::h];r=gf(r/np.percentile(r,98),2)[::2]
    return dict(plucks=plucks(x),slams=s,bass=b,bass_step=bt,voice=v,voice_note=p,voice_step=vt,loud=[round(float(q),3) for q in r],loud_step=2*h/SR)
