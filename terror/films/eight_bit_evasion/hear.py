"""a closer listen than tools/listen.py, bar by bar, for songs with an 808, a crushed drum break, mallets and long floats.
   python3 hear.py SONG.wav FOLDER [--bar 2.0 --one -0.068]     writes FOLDER/map.json and FOLDER/map.png. about 20 s
   --bar: how long a bar is, --one: where a bar starts. find them with the snares and the biggest kicks: the grid of tools/listen.py can sit between the beats"""
import sys,json,subprocess,argparse,numpy as np
from scipy.signal import butter,sosfiltfilt,find_peaks,stft,resample_poly
from scipy.ndimage import uniform_filter1d as uf,gaussian_filter1d as gf,median_filter,maximum_filter1d as mxf
SR=44100;H=44;tk=H/SR
def load(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
def env(x,lo,hi,w):y=sosfiltfilt(butter(4,[lo,hi],'band',fs=SR,output='sos'),x);return np.sqrt(np.maximum(uf(y**2,int(w*SR)|1),0))[::H]
def onsets(x,lo,hi,w=.004,th=.25,gap=.05):
    """[(second, loudness 0..1.2)] on the exact start of each sound"""
    e=env(x,lo,hi,w);l=np.log(e+.02*np.percentile(e,98));k=int(.012/tk);d=np.r_[l[k:],np.full(k,l[-1])]-np.r_[np.full(k,l[0]),l[:-k]];d=gf(np.maximum(d,0),2);d=d/np.percentile(d,99.7);i,p=find_peaks(d,height=th,distance=int(gap/tk));g=np.gradient(gf(e,1));r=np.percentile(e,99);o=[]
    for q in i:a=max(q-14,0);s=a+int(np.argmax(g[a:q+15]));o.append((round(s*tk,3),round(float(min(e[q:q+40].max()/r,1.2)),2)))
    return o
def boom(x):
    """every deep note: start, end, loudness, how high it starts and ends (a slide down is an 808 kick, a flat one is the sub bass)"""
    y=resample_poly(x,1,20);f,t,Z=stft(y.astype(np.float32),SR/20,nperseg=205,noverlap=205-11,nfft=819);S=np.abs(Z);k=(f>27)&(f<230);S=S[k];f=f[k];tt=220/SR;e=np.sqrt((S[f<115]**2).sum(0));r=np.percentile(e,96);on=e>.16*r;pk=f[(S*np.minimum(1,(60/f)**.5)[:,None]).argmax(0)];q=env(x,30,230,.010);q=q/np.percentile(q,97);l=np.log(q+.06);k=int(.02/tk);d=np.r_[l[k:],np.full(k,l[-1])]-np.r_[np.full(k,l[0]),l[:-k]];d=gf(np.maximum(d,0),4);i,_=find_peaks(d,height=.42,distance=int(.09/tk));o=[]
    hi=env(x,110,260,.006);hi=hi/np.percentile(hi,99)
    for n,j in enumerate(i):
        s=j*tk;nx=i[n+1]*tk if n+1<len(i) else len(x)/SR;c=int((s+.10)/tt)
        if c>=len(on) or not on[min(c,len(on)-1)]:continue
        c1=c
        while c1<min(int(nx/tt),len(on)-1) and on[c1]:c1+=1
        a=max(int(s/tk)-25,0);g=np.gradient(gf(hi,2))[a:int(s/tk)+45];s=(a+int(np.argmax(g)))*tk if len(g) and g.max()>.004 else s
        o.append(dict(t=round(s,3),end=round(c1*tt,3),loud=round(float(min(e[c:c1+1].max()/r,1.3)),2),punch=round(float(hi[int(s/tk):int(s/tk)+60].max()),2),low=round(float(np.median(pk[c:max(c1,c+1)])),1)))
    return o
def notes(x,crushes=None):
    """plucked, singing notes: [(second, strength, midi note, how fast it dies)]"""
    y=resample_poly(x,1,4);f,t,Z=stft(y.astype(np.float32),SR/4,nperseg=512,noverlap=512-55,nfft=2048);S=np.abs(Z);tt=220/SR;m=np.arange(57,97);ix=[int(round(440*2**((q-69)/12)/f[1])) for q in m];E=np.stack([S[max(i-2,0):i+3].max(0)+.5*S[2*i-2:2*i+3].max(0) for i in ix]);L=np.log(E+.05*np.percentile(E,99));k=5;D=np.maximum(L-np.pad(L,((0,0),(k,0)),mode='edge')[:,:L.shape[1]],0)*np.sqrt(E/np.percentile(E,99.5));o=[]
    for j in range(len(m)):
        i,p=find_peaks(D[j],height=.22,distance=int(.09/tt))
        for q,h in zip(i,p['peak_heights']):
            if (j and D[j-1][max(q-2,0):q+3].max()>h) or (j+1<len(m) and D[j+1][max(q-2,0):q+3].max()>h):continue
            if j>=12 and D[j-12][max(q-3,0):q+4].max()>.5*h:continue
            v=E[j];p0=v[q:q+10].max();dead=float(v[min(q+30,len(v)-1)]/(p0+1e-9));o.append((round((q-2)*tt,3),round(float(min(h,1.5)),2),int(m[j]),round(dead,2)))
    return sorted(o)
def crushed(x):
    """how much of the top end is made of straight whistling lines: that is what throwing away bits does to a sound"""
    f,t,Z=stft(x.astype(np.float32),SR,nperseg=4096,noverlap=4096-882,nfft=4096);S=np.abs(Z);k=(f>3000)&(f<12000);S=S[k];B=median_filter(S,size=(25,1));T=np.maximum(S-2.2*B,0);P=median_filter(T,size=(1,5));return P.sum(0)/(np.percentile(S.sum(0),95)+1e-9),882/SR
NAME='C C# D D# E F F# G G# A A# B'.split()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('song');p.add_argument('out');p.add_argument('--bar',type=float,default=2.);p.add_argument('--one',type=float,default=-.068);a=p.parse_args();X=load(a.song);x=X.mean(1);side=(X[:,0]-X[:,1])/2;dur=len(x)/SR
    from concurrent.futures import ThreadPoolExecutor as TP
    with TP(2) as q:
        J=dict(boom=q.submit(boom,x),snare=q.submit(onsets,x,1500,4000),hat=q.submit(onsets,x,8000,15000),notes=q.submit(notes,x),crush=q.submit(crushed,x),sub=q.submit(env,x,28,110,.03),mid=q.submit(env,x,250,1400,.03),top=q.submit(env,x,6000,15000,.01),snap=q.submit(env,x,1500,4000,.01),all=q.submit(env,x,30,15000,.05),side=q.submit(env,side,200,12000,.05));J={k:v.result() for k,v in J.items()}
    cr,ct=J['crush'];n=int(np.ceil((dur-a.one)/a.bar));B=[]
    def seg(e,t0,t1,t=tk):return e[max(int(t0/t),0):max(int(t1/t),1)]
    ref={k:np.percentile(J[k],97) for k in('sub','mid','top','snap','all','side')}
    for b in range(n):
        t0=a.one+b*a.bar;t1=min(t0+a.bar,dur);r=lambda k:round(float(np.sqrt((seg(J[k],t0,t1)**2).mean())/ref[k]),2) if t1>t0 else 0.;w=lambda L,m=.0:[q for q in L if t0-.03<=q[0]<t1-.03 and q[1]>=m];bo=[q for q in J['boom'] if t0-.03<=q['t']<t1-.03]
        B.append(dict(bar=b,t=round(t0,2),loud=r('all'),sub=r('sub'),mid=r('mid'),snare=r('snap'),hats=r('top'),wide=r('side'),crush=round(float(seg(cr,t0,t1,ct).mean()),3),booms=[(q['t'],q['punch'],q['low'],round(q['end']-q['t'],2)) for q in bo],snares=[q[0] for q in w(J['snare'],.5)],hat_n=len(w(J['hat'],.12)),notes=[(q[0],NAME[q[2]%12]+str(q[2]//12-1),q[1]) for q in J['notes'] if t0-.03<=q[0]<t1-.03 and q[1]>=.42]))
    json.dump(dict(seconds=dur,bar=a.bar,one=a.one,bars=B,boom=J['boom'],snare=J['snare'],hat=J['hat'],notes=J['notes'],crush=[round(float(v),4) for v in cr],crush_step=ct),open(a.out+'/map.json','w'))
    import cv2;W=2200;R=[('loud','all',(150,206,236)),('sub','sub',(70,96,230)),('mid','mid',(140,200,120)),('snare','snap',(190,226,240)),('hats','top',(220,196,110)),('wide','side',(200,120,200))];hh=88;im=np.full((hh*8+60,W,3),(24,16,12),np.uint8);X_=lambda t:int(70+t/dur*(W-90))
    for b in range(n):
        t=a.one+b*a.bar;cv2.line(im,(X_(t),0),(X_(t),im.shape[0]-40),(90,80,70) if b%4==0 else (44,36,30),1)
        if b%4==0:cv2.putText(im,f'{t+.07:.0f}',(X_(t)+3,im.shape[0]-44),0,.42,(200,200,200),1,16)
    for k,(nm,key,c) in enumerate(R):
        e=J[key]/np.percentile(J[key],99.5);y=(k+1)*hh
        for u in range(70,W-20):s=(u-70)/(W-90)*dur;v=min(float(seg(e,s,s+dur/W+.002).max()),1);cv2.line(im,(u,y),(u,int(y-v*(hh-8))),c,1)
        cv2.putText(im,nm,(4,y-6),0,.5,(255,255,255),1,16)
    y=7*hh;v0=np.percentile(cr,98)
    for u in range(70,W-20):s=(u-70)/(W-90)*dur;v=min(float(seg(cr,s,s+dur/W+.02,ct).max()/v0),1);cv2.line(im,(u,y),(u,int(y-v*(hh-8))),(120,90,255),1)
    cv2.putText(im,'crush',(4,y-6),0,.5,(255,255,255),1,16);y=8*hh
    for t,s,m,_ in J['notes']:
        if s>.4:cv2.circle(im,(X_(t),int(y-(m-57)/40*(hh-10))),2,(90,230,250),-1,16)
    cv2.putText(im,'notes',(4,y-6),0,.5,(255,255,255),1,16);cv2.imwrite(a.out+'/map.png',im)
    for b in B:print(f"{b['bar']:2d} {b['t']:6.2f} loud{b['loud']:.2f} sub{b['sub']:.2f} mid{b['mid']:.2f} sn{b['snare']:.2f} hat{b['hats']:.2f} wide{b['wide']:.2f} cr{b['crush']:.3f} boom {' '.join(f'{q[0]-b["t"]:.2f}/{q[1]:.1f}@{q[2]:.0f}' for q in b['booms'])}")
