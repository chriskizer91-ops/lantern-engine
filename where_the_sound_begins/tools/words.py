#!/usr/bin/env python3
"""When is every word sung?   python3 tools/words.py song.mp3 poem.txt OUTFOLDER
1. takes the voice out of the music (UVR MDX-Net)   2. listens to it with a speech model (NeMo Conformer CTC, English)
3. lines up the words you already know with what it hears   →   OUTFOLDER/voice.wav  music.wav  words.json
Both models are free; they are fetched once (0.7 GB) into build/models. Works for any English song: write the lyrics in the order they are sung,
one line per line, repeats written out. About three minutes for a five-minute song. Look at the last number of each word: below .2 it was guessing."""
import sys,os,subprocess,re,json,numpy as np
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));MD=HERE+'/build/models';URL='https://github.com/k2-fsa/sherpa-onnx/releases/download'
V=MD+'/UVR-MDX-NET-Voc_FT.onnx';A=MD+'/sherpa-onnx-nemo-ctc-en-conformer-large'
def fetch():
    os.makedirs(MD,exist_ok=True)
    try:import sherpa_onnx,onnxruntime,soundfile
    except ImportError:subprocess.run([sys.executable,'-m','pip','install','--break-system-packages','-q','sherpa-onnx','onnxruntime','soundfile'],check=True)
    if not os.path.exists(V):subprocess.run(['curl','-sSL','-o',V,f'{URL}/source-separation-models/{os.path.basename(V)}'],check=True)
    if not os.path.exists(A+'/model.onnx'):subprocess.run(f'curl -sSL {URL}/asr-models/{os.path.basename(A)}.tar.bz2 | tar xj -C {MD}',shell=True,check=True)
def separate(song,out):
    import sherpa_onnx as so,soundfile as sf
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',song,'-map','0:a','-ac','2','-ar','44100','-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2)
    c=so.OfflineSourceSeparationConfig(model=so.OfflineSourceSeparationModelConfig(uvr=so.OfflineSourceSeparationUvrModelConfig(model=V),num_threads=os.cpu_count(),debug=False,provider='cpu'));o=so.OfflineSourceSeparation(c).process(sample_rate=44100,samples=np.ascontiguousarray(x.T))
    for n,s in zip(('voice','music'),o.stems):sf.write(f'{out}/{n}.wav',np.array(s.data).T,o.sample_rate)
def feature(y,sr=16000):
    h2m=lambda f:np.where(f<1000,f*3/200,15+np.log(np.maximum(f,1)/1000)*27/np.log(6.4));m2h=lambda m:np.where(m<15,m*200/3,1000*np.exp((m-15)*np.log(6.4)/27));p=m2h(np.linspace(h2m(np.float64(0)),h2m(np.float64(8000)),82));f=np.arange(257)*sr/512
    B=np.stack([np.maximum(0,np.minimum((f-p[i])/(p[i+1]-p[i]),(p[i+2]-f)/(p[i+2]-p[i+1])))*2/(p[i+2]-p[i]) for i in range(80)])
    y=np.append(y[0],y[1:]-.97*y[:-1]);y=np.pad(y,256);n=(len(y)-512)//160+1;w=np.zeros(512);w[56:456]=np.hanning(400);m=np.log(np.abs(np.fft.rfft(y[np.arange(512)+160*np.arange(n)[:,None]]*w))**2@B.T+2**-24);return ((m-m.mean(0))/(m.std(0)+1e-5)).T.astype('f4')
def hear(wav):
    """how likely each piece of a word is, 25 times a second"""
    import onnxruntime as ort,soundfile as sf,scipy.signal as ss
    x,sr=sf.read(wav,dtype='float32',always_2d=True);x=ss.resample_poly(x.mean(1),160,441).astype('f4');s=ort.InferenceSession(A+'/model.onnx');hop=.04;N=int(np.ceil(len(x)/16000/hop));L=W=None
    for a in range(0,int(len(x)/16000),16):
        y=x[a*16000:(a+24)*16000]
        if len(y)<16000:break
        f=feature(y)[None];o=s.run(None,{s.get_inputs()[0].name:f,s.get_inputs()[1].name:np.array([f.shape[2]],'i8')})[0][0]
        if L is None:L=np.zeros((N+50,o.shape[1]));W=np.zeros(N+50)
        i=round(a/hop);w=np.minimum(np.arange(len(o))+1,np.arange(len(o))[::-1]+1).clip(0,100)/100.;L[i:i+len(o)]+=o*w[:,None];W[i:i+len(o)]+=w
    return L[:N]/np.maximum(W[:N,None],1e-9),hop
def align(L,hop,poem):
    tok=[l.rstrip('\n').rsplit(' ',1)[0] for l in open(A+'/tokens.txt',encoding='utf8')];blank=len(tok)-1;ix={t:i for i,t in enumerate(tok)}
    def pieces(w):
        s='▁'+w;B=[None]*(len(s)+1);B[0]=[]
        for i in range(1,len(s)+1):
            for j in range(max(0,i-12),i):
                if B[j] is not None and s[j:i] in ix and(B[i] is None or len(B[j])+1<len(B[i])):B[i]=B[j]+[ix[s[j:i]]]
        return B[-1]
    seq,own,W=[],[],[]
    for li,l in enumerate(poem):
        for w in re.findall(r"[a-z']+",l.lower().replace('’',"'")):
            for k in pieces(w) or []:seq.append(k);own.append(len(W))
            W.append((li,w))
    st=[blank]
    for k in seq:st+=[k,blank]
    st=np.array(st);M=len(st);N=len(L);E=L[:,st].copy();E[:,::2]=np.maximum(E[:,::2],-6);E[:,1::2]=np.maximum(E[:,1::2],-9);D=np.full(M,-1e9);D[:2]=E[0,:2];P=np.zeros((N,M),'i1');rep=np.zeros(M,bool);rep[3::2]=st[3::2]==st[1:-2:2]
    for t in range(1,N):
        c=np.r_[-1e9,-1e9,D[:-2]];c[::2]=-1e9;c[rep]=-1e9;Q=np.stack([D,np.r_[-1e9,D[:-1]],c]);k=Q.argmax(0);P[t]=k;D=Q[k,np.arange(M)]+E[t]
    m=M-1 if D[-1]>D[-2] else M-2;first,last,sc={},{},{}
    for t in range(N-1,-1,-1):
        if m%2:w=own[m//2];first[w]=t;last.setdefault(w,t);sc.setdefault(w,[]).append(E[t,m])
        m-=int(P[t,m])
    return [dict(line=l,word=w,a=round(first[i]*hop,2),b=round(last[i]*hop+hop,2),p=round(float(np.exp(np.mean(sc[i]))),2)) for i,(l,w) in enumerate(W) if i in first]
if __name__=='__main__':
    song,poem,out=sys.argv[1:4];os.makedirs(out,exist_ok=True);fetch()
    if not os.path.exists(out+'/voice.wav'):separate(song,out)
    poem=[l.strip() for l in open(poem) if l.strip()];R=align(*hear(out+'/voice.wav'),poem);json.dump(R,open(out+'/words.json','w'))
    for i,l in enumerate(poem):q=[r for r in R if r['line']==i];q and print(f"{int(q[0]['a'])//60}:{q[0]['a']%60:04.1f}  "+' '.join(f"{r['word']}({r['p']:.1f})" for r in q))
