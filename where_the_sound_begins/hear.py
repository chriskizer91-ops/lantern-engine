"""Listens to the song once and keeps only what the film needs: python3 hear.py song.wav [voice.wav] [music.wav]
Loudness in bands and every semitone, 60 times a second; the four chords; and where each word is sung (words.json, made beforehand)."""
import numpy as np,sys,os,json,scipy.signal as ss
HERE=os.path.dirname(os.path.abspath(__file__))
def read(f):
    import soundfile as sf;x,sr=sf.read(f,dtype='float32',always_2d=True);return x.mean(1),sr
def env(x,sr,lo,hi,fps=60):
    y=ss.sosfiltfilt(ss.butter(3,[lo,min(hi,sr*.49)],'band',fs=sr,output='sos'),x).astype('f4');c=np.r_[0,np.cumsum(y.astype('f8')**2)];n=int(len(x)/sr*fps);t=np.arange(n)*sr/fps;w=sr/fps;a=np.clip(t-w,0,len(x)).astype(int);b=np.clip(t+w,0,len(x)).astype(int);return np.sqrt((c[b]-c[a])/np.maximum(b-a,1)).astype('f4')
def main(song,vox,rest,raw):
    x,sr=read(song);v,sv=read(vox);r,sq=read(rest);o={}
    for n,(q,s,lo,hi) in dict(low=(r,sq,30,140),mid=(r,sq,200,2500),high=(r,sq,4000,14000),voice=(v,sv,150,5000),all=(x,sr,30,14000)).items():e=env(q,s,lo,hi);o[n]=(e/np.percentile(e,99)).astype('f2')
    z=np.load(raw);N=z['rest_notes'].astype('f4');V=z['vox_notes'].astype('f4');o['notes']=(N/np.percentile(N,99.9)).astype('f2');o['voice_notes']=(V/np.percentile(V,99.9)).astype('f2')
    # which of the song's chords is sounding, bar by bar
    M=json.load(open(sys.argv[5]));bars=[b if not isinstance(b,(list,dict)) else (b['t'] if isinstance(b,dict) else b[0]) for b in M['bars']]+[M['seconds']];ch=np.zeros((len(N),12))
    for i in range(N.shape[1]):ch[:,(33+i)%12]+=N[:,i]*(1.6 if i<20 else 1)
    names=dict(Cs=(1,3),E=(4,4),A=(9,4),Fs=(6,3));P=[]
    for a,b in zip(bars[:-1],bars[1:]):
        c=ch[int(a*30):max(int(b*30),int(a*30)+1)].mean(0);c/=c.sum()+1e-9;P.append([c[q]*1.5+c[(q+k)%12]+c[(q+7)%12] for q,k in names.values()])
    P=np.array(P);n=len(P);T=np.full((4,4),-.10);np.fill_diagonal(T,0);D=np.zeros((n,4));K=np.zeros((n,4),int);D[0]=P[0]
    for i in range(1,n):q=D[i-1][:,None]+T;K[i]=q.argmax(0);D[i]=q.max(0)+P[i]
    k=D[-1].argmax();path=[k]
    for i in range(n-1,0,-1):k=K[i][k];path.append(k)
    path=path[::-1];L=[]
    for b,k in zip(bars,path):
        if not L or L[-1][1]!=int(k):L.append([round(float(b),3),int(k)])
    o['chords']=np.array(L,'f4');o['bars']=np.array(bars,'f4');np.savez_compressed(HERE+'/heard.npz',**o);print([(a,list(names)[k]) for a,k in L]);print(os.path.getsize(HERE+'/heard.npz')//1024,'KB')
if __name__=='__main__':main(*sys.argv[1:5])
