"""listen to a song and write down what happens when.   python3 engine/listen.py song.mp3 [song.json]
   kick clap tick note: [second, strength] of every start of a sound; low mid high all: loudness, 30 values a second; bpm, beat (second of a beat), end.
   also draws out/look/what_I_heard.png: look at it before building on it, and ask the person who made the song whether the big moments are right"""
import sys,os,json,math,subprocess,numpy as np
from where import *
SR=44100;HOP=220;DT=HOP/SR
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True)
    if r.returncode or not r.stdout:raise SystemExit('could not read '+f+': '+r.stderr.decode()[-200:])
    return np.frombuffer(r.stdout,np.float32)
def spec(x,n=1024):
    x=np.pad(x,(n//2,n));w=np.hanning(n).astype(np.float32);k=(len(x)-n)//HOP;return np.stack([np.abs(np.fft.rfft(x[i*HOP:i*HOP+n]*w)) for i in range(k)]).astype(np.float32)
def smooth(v,s):k=int(s*4)|1;g=np.exp(-.5*((np.arange(k)-k//2)/s)**2);return np.convolve(v,g/g.sum(),'same')
def starts(E,gap,floor,keep):
    """peaks in how fast a band grows, compared with the four seconds round them"""
    L=np.log1p(E/(np.percentile(E,60)+1e-9)*2);d=np.maximum(L[3:]-L[:-3],0);d=np.r_[0,0,d,0] if d.ndim==1 else d;d=smooth(d[:len(E)],1.);loc=smooth(d,int(2/DT));p=d-1.25*loc;ref=np.percentile(p[p>0],keep) if (p>0).any() else 1
    o=[]
    for i in np.nonzero((p[1:-1]>=p[:-2])&(p[1:-1]>p[2:])&(p[1:-1]>floor*ref))[0]+1:
        if o and i-o[-1][0]<gap/DT:
            if p[i]>o[-1][1]:o[-1]=(i,p[i])
        else:o.append((i,p[i]))
    return [[round(float(i*DT),3),round(float(min(v/ref,2.)),2)] for i,v in o]
def listen(f):
    x=load(f);x=x/(np.abs(x).max()+1e-9);S=spec(x);fr=np.fft.rfftfreq(1024,1/SR);B=lambda a,b:(S[:,(fr>=a)&(fr<b)]**2).sum(1);low,mid,high=B(25,130),B(300,2500),B(6500,15000);D=dict(end=round(len(x)/SR,2))
    D['kick']=starts(low,.12,.55,97);D['clap']=starts(B(1200,5200),.16,.62,97);D['tick']=starts(high,.09,.50,97)
    # notes: the loudest single tone band that starts
    ed=np.geomspace(180,2600,36);Q=np.stack([S[:,(fr>=a)&(fr<max(b,a+44))].max(1) for a,b in zip(ed[:-1],ed[1:])],1);d=np.maximum(np.log1p(Q[4:]/(np.percentile(Q,70)+1e-9))-np.log1p(Q[:-4]/(np.percentile(Q,70)+1e-9)),0).max(1);d=np.r_[0,0,d,0,0];N=np.cumsum(smooth(d,1.));D['note']=starts(np.expm1(np.clip(smooth(d,1.),0,3)),.09,.45,96)
    # tempo: how well the song's starts line up with themselves
    on=np.zeros(len(S))
    for k,w in(('kick',1.),('clap',.8),('tick',.35),('note',.25)):
        for t,s in D[k]:on[min(int(t/DT),len(on)-1)]+=w*s
    v=smooth(on,2.5);v-=v.mean();n=1<<int(math.ceil(math.log2(2*len(v))));ac=np.fft.irfft(np.abs(np.fft.rfft(v,n))**2)[:int(4.5/DT)];best=(-1e9,120.)
    for bpm in np.arange(60,186,.05):
        L=60/bpm/DT;q=sum(w*np.interp(L*k,np.arange(len(ac)),ac) for k,w in((1,1.),(2,.8),(4,.7),(.5,.3)))*math.exp(-.5*(math.log2(bpm/118)/.55)**2)
        if q>best[0]:best=(q,bpm)
    bpm=best[1];L=60/bpm/DT;ph=max(np.arange(0,L,.5),key=lambda o:np.interp(np.arange(o,len(v)-1,L),np.arange(len(v)),smooth(on,2.)).sum());D['bpm']=round(float(bpm),2);D['beat']=round(float(ph*DT),3)
    for k,e in(('low',low),('mid',mid),('high',high),('all',(S**2).sum(1))):
        r=np.sqrt(smooth(e,6));m=int(D['end']*30)+1;y=np.interp(np.arange(m)/30,np.arange(len(r))*DT,r);D[k]=[round(float(a),4) for a in y/(np.percentile(y,98)+1e-9)]
    # where it is quiet, and where it lands
    a=np.array(D['all']);l=np.array(D['low']);s=smooth(a,15);h=[]
    for i in range(45,len(a)-30):
        j=l[i:i+15].mean()-l[i-45:i].mean()
        if j>.35 and l[i:i+4].mean()>.45:h.append((j+.4*(a[i:i+30].mean()-a[max(0,i-60):i].mean()),i))
    o=[]
    for q,i in sorted(h,reverse=True):
        if all(abs(i-b)>120 for _,b in o):o.append((q,i))
        if len(o)==8:break
    K=np.array(D['kick'] or [[0,0]]);D['drops']=[]
    for q,i in o:
        t=i/30;c=K[np.abs(K[:,0]-t)<.35];D['drops'].append([round(float(c[np.argmax(c[:,1]),0] if len(c) else t),3),round(float(q),2)])
    D['silences']=[];i=0;ql=.16*np.percentile(l,90)
    while i<len(l):
        j=i
        while j<len(l) and l[j]<ql:j+=1
        if j-i>45:D['silences'].append([round(i/30,2),round(j/30,2)])
        i=max(j,i+1)
    return D
def picture(D,f):
    import cv2
    W=2000;rows=int(D['end']//60)+1;I=np.full((rows*230,W,3),24,np.uint8);X=lambda t:int((t%60)/60*(W-20))+10;Y=lambda t,h:int(t//60)*230+h
    a=np.array(D['all']);l=np.array(D['low'])
    for i in range(len(a)):t=i/30;cv2.line(I,(X(t),Y(t,150)),(X(t),Y(t,150)-int(min(a[i],1.3)*70)),(120,90,70),2);cv2.line(I,(X(t),Y(t,150)),(X(t),Y(t,150)-int(min(l[i],1.3)*45)),(70,150,235),2)
    t=D['beat']
    while t<D['end']:cv2.line(I,(X(t),Y(t,152)),(X(t),Y(t,158)),(110,110,110),1);t+=60/D['bpm']
    for k,h,c in(('kick',168,(60,150,255)),('clap',180,(120,120,255)),('tick',192,(200,200,120)),('note',204,(140,230,140))):
        for t,s in D[k]:cv2.circle(I,(X(t),Y(t,h)),2+int(2.2*s),c,-1,cv2.LINE_AA)
    for t,q in D['drops']:cv2.line(I,(X(t),Y(t,20)),(X(t),Y(t,150)),(255,255,255),2);cv2.putText(I,f'{int(t//60)}:{t%60:05.2f}',(X(t)+5,Y(t,34)),0,.5,(255,255,255),1,cv2.LINE_AA)
    for m in range(rows):
        for s in range(0,60,10):cv2.putText(I,f'{m}:{s:02d}',(X(s),m*230+224),0,.42,(170,170,170),1,cv2.LINE_AA)
    cv2.imwrite(f,I)
if __name__=='__main__':
    f=sys.argv[1];o=sys.argv[2] if len(sys.argv)>2 else os.path.splitext(f)[0]+'.json';D=listen(f);json.dump(D,open(o,'w'));os.makedirs(LOOK,exist_ok=True);picture(D,LOOK+'what_I_heard.png');print(o,{k:len(D[k]) for k in('kick','clap','tick','note')});print('tempo',D['bpm'],' a beat at',D['beat'],' length',D['end']);print('it lands hardest at',[f'{int(t//60)}:{t%60:05.2f}' for t,_ in D['drops']]);print('no bass between',D['silences'])
