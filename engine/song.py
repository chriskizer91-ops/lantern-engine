"""listen to a song: where the beats fall, which are the ones, what hits when, and where it is quiet or huge.
   python3 engine/song.py song.mp3        writes out/<name>/song.json and a picture of what it heard"""
import sys,os,json,math,subprocess,ctypes as ct,numpy as np
from paths import BUILD,OUT
from scipy.signal import stft,find_peaks
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mxf,minimum_filter1d as mnf,uniform_filter1d as uf
HALF=.40;DEBUG=bool(os.environ.get('LISTEN_DEBUG'));SR=22050;HOP=220;FR=SR/HOP   # just over 100 looks a second
def load(p,sr=SR):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True)
    if r.returncode or not r.stdout:raise SystemExit('could not read that audio file: '+r.stderr.decode()[-200:])
    return np.frombuffer(r.stdout,np.float32).copy()
def norm(x,p=99.):return x/(np.percentile(x,p)+1e-9)
def spectrum(x):
    f,t,Z=stft(x,SR,nperseg=1024,noverlap=1024-HOP,nfft=2048,boundary='zeros',padded=True);return f,np.abs(Z).astype(np.float32)*32
def bands(f,S,edges):
    return np.stack([S[(f>=a)&(f<b)].sum(0) if ((f>=a)&(f<b)).any() else np.zeros(S.shape[1]) for a,b in zip(edges[:-1],edges[1:])])
def flux(E,w=2):
    L=np.log1p(8*E);d=L-np.pad(mxf(L,3,axis=0),((0,0),(w,0)),mode='edge')[:,:L.shape[1]];return np.maximum(d,0)
def listen(path,verbose=True,meter=None,bpm=None):
    x=load(path);x=x/(np.abs(x).max()+1e-9);dur=len(x)/SR;f,S=spectrum(x);T=S.shape[1];tm=np.arange(T)/FR
    ed=np.r_[30,60,100,150,np.geomspace(200,10500,33)];E=bands(f,S,ed);E=E/(np.percentile(E.sum(0),98)+1e-9)*40;D=flux(E)
    low=D[:3].sum(0);mid=D[5:20].sum(0);high=D[26:].sum(0);on=low*1.5+D[3:].sum(0)*.55
    # what starts, compared with what is going on around it
    def sharp(v,s=.55):v=gf(v,.7);m=uf(v,int(s*FR)|1);v=np.maximum(v-m,0);sc=gf(mxf(v,int(3*FR)|1),FR);return v/(.6*sc+.4*np.percentile(v,99.5)+1e-6)
    act=np.clip(sharp(on)*1.05,0,1)
    # tempo: how well does the song line up with itself, one beat later, two, four
    a=act-act.mean();n=1<<int(np.ceil(np.log2(2*T)));ac=np.fft.irfft(np.abs(np.fft.rfft(a,n))**2)[:int(FR*6)]/(a@a+1e-9);lag=np.arange(len(ac));lo,hi=int(FR*60/210),int(FR*60/52);sc=np.zeros(hi+1)
    for L in range(lo,hi+1):
        q=lambda k:np.interp(L*k,lag,ac);sc[L]=q(1)+.6*q(2)+.45*q(4)+.25*q(3)-.35*q(.5)*0;sc[L]*=math.exp(-.5*(math.log2((60*FR/L)/112.)/.75)**2) if not bpm else math.exp(-.5*(math.log2((60*FR/L)/bpm)/.05)**2)
    best=int(np.argmax(sc))
    if best<lo or act.max()<1e-6:best=int(round(FR*60/(bpm or 100.)))    # silence, or one steady tone: no beat to find, so an ordinary one is assumed
    C=ct.CDLL(BUILD+'/listen.so');fp=lambda v:np.ascontiguousarray(v,np.float32).ctypes.data_as(ct.c_void_p)
    # walk through the song in thirds of a look, so that no tempo falls between two steps
    U=3 if best<45 else 2;lo2,hi2=int(best*U*.80),int(math.ceil(best*U*1.25));fa=np.interp(np.arange(T*U)/U,np.arange(T),act);pri=np.log(np.exp(-.5*((np.log2(np.arange(lo2,hi2+1)/(best*U)))/.13)**2)+1e-6);o=np.zeros(T*U,np.int32);k=C.beats(fp(fa),T*U,lo2,hi2,ct.c_float(200.),fp(pri),14,o.ctypes.data_as(ct.c_void_p));b=o[:k][::-1].astype(float)/U
    # settle each beat on the exact start of the sound, then smooth out the wobble
    fine=norm(gf(on,.6));p=[]
    for q in b:
        i0=max(int(q)-5,0);w=fine[i0:int(q)+7]
        if len(w) and w.max()>.12:j=i0+int(np.argmax(w));y=fine[max(j-1,0):j+2];d=0. if len(y)<3 else .5*(y[0]-y[2])/(y[0]-2*y[1]+y[2]-1e-9);p.append((j+float(np.clip(d,-.5,.5)),w.max()))
        else:p.append((q,.02))
    p=np.array(p);w=np.minimum(p[:,1],1.)
    if len(p)>8:
        i=np.arange(len(p));t=p[:,0].copy();
        for _ in range(2):
            y=np.empty_like(t)
            for c in i:
                s=slice(max(c-4,0),c+5);W=w[s]*np.exp(-.5*((i[s]-c)/2.)**2);A=np.polyfit(i[s]-c,p[s,0],1,w=np.sqrt(W)+1e-3);y[c]=A[1]
            t=np.where(np.abs(p[:,0]-y)<2.2,p[:,0]*.55+y*.45,y)
        b=t
    LAT=.0;beats=b/FR+LAT;keep=(beats>-.02)&(beats<dur+.02);beats=np.maximum(beats[keep],0)
    # a slow song with busy cymbals sounds like a fast one: if every other beat carries almost nothing, count half as many
    if len(beats)>16 and 60/np.median(np.diff(beats))>118 and not bpm:
        g=np.maximum(gf(low,1.),0);g=np.maximum(g-uf(g,int(.6*FR)),0);h=gf(D[9:22].sum(0),1.);h=np.maximum(h-uf(h,int(.6*FR)),0);j=np.clip((beats*FR).astype(int),0,T-1);v=lambda q:np.array([q[max(i-3,0):i+4].max() for i in j]);w=v(g)/(np.percentile(v(g),90)+1e-9)+v(h)/(np.percentile(v(h),90)+1e-9);w=np.minimum(w,1.6);k=len(w)//8*8
        pr=w[:k].reshape(-1,2);r=pr.mean(0);same=np.mean([(q.mean(0)[0]>q.mean(0)[1])==(r[0]>r[1]) for q in np.array_split(pr,4)])
        if min(r)/max(r)<HALF and same>=.75:beats=beats[int(r[1]>r[0])::2]
        if DEBUG:print('   every other beat:',r.round(2),round(min(r)/max(r),2))
    # notes: twelve of them, to feel the chords change
    fi=(f>55)&(f<2000);pc=np.round(12*np.log2(f[fi]/440.)).astype(int)%12;Ch=np.zeros((12,T))
    for c in range(12):Ch[c]=np.sqrt(S[fi][pc==c]).sum(0)
    bi=np.clip((beats*FR).astype(int),0,T-1);seg=[Ch[:,x0:max(x1,x0+1)].mean(1) for x0,x1 in zip(bi,np.r_[bi[1:],T])];seg=np.array(seg);seg/=np.linalg.norm(seg,axis=1,keepdims=True)+1e-9;chg=np.r_[1,1-(seg[1:]*seg[:-1]).sum(1)];chg=chg/(np.percentile(chg,95)+1e-9)
    at=lambda v,r=3:np.array([v[max(i-r,0):i+r+1].max() for i in bi]);lw,md=norm(at(sharp(low))),norm(at(sharp(mid)));bs=np.minimum(lw,1.2)*.8+np.minimum(chg,1.2)*1.0+.15*np.minimum(md,1.2);bs=bs-np.median(bs);cand=[]
    for m in ([meter] if meter else (4,3)):
        for ph in range(m):q=np.arange(ph,len(bs),m);r=np.setdiff1d(np.arange(len(bs)),q);cand.append(((bs[q].mean()-bs[r].mean())*(1. if m==4 else .82),m,ph))
    c0,m,ph=max(cand);bars=beats[ph::m]
    # single hits: low drums, sharp drums, small bright ones, and the tune
    def picks(v,th,gap):
        v=sharp(v,.35);i,_=find_peaks(v,height=th,distance=max(int(gap*FR),1));return i,np.clip(v[i],0,1.3)
    pan=None;H={}
    for name,v,th,gap in(('low',low,.34,.12),('snap',D[9:22].sum(0)+.5*high,.42,.14),('high',high,.30,.09)):
        i,s=picks(v,th,gap);H[name]=[[round(float(a/FR+LAT),4),round(float(b_),3)] for a,b_ in zip(i,s)]
    fr=np.geomspace(196,1568,37);ix=[np.searchsorted(f,fr*k) for k in(1,2,3)];sal=sum(np.sqrt(np.maximum(np.maximum(S[np.minimum(j,len(f)-1)],S[np.minimum(j+1,len(f)-1)]),0))*w_ for j,w_ in zip(ix,(1,.6,.35)));sal=gf(sal,1.2,axis=1);sal=sal-uf(sal,13,axis=0);i,s=picks(D[8:24].sum(0),.26,.13);mel=[]
    for a,b_ in zip(i,s):q=sal[:,min(a+2,T-1):min(a+12,T)].mean(1);k=int(np.argmax(q));mel.append([round(float(a/FR+LAT),4),round(float(b_),3),55+k])
    H['tune']=mel
    # loud and quiet, bar by bar
    rms=np.sqrt(np.maximum(uf(np.interp(np.arange(T)/FR,np.arange(len(x)//HOP)/FR,(x[:len(x)//HOP*HOP].reshape(-1,HOP)**2).mean(1)),int(.4*FR)),0));edges=np.r_[bars,dur] if len(bars)>1 else np.arange(0,dur+2,2.);nb=len(edges)-1;fe=np.zeros((nb,6));dens=np.zeros(nb)
    for k in range(nb):
        i0,i1=int(edges[k]*FR),max(int(edges[k+1]*FR),int(edges[k]*FR)+1);fe[k]=[np.sqrt((rms[i0:i1]**2).mean()) if i1<=T else 0,E[:3,i0:i1].mean(),E[8:20,i0:i1].mean(),E[26:,i0:i1].mean(),on[i0:i1].mean(),0];dens[k]=sum(edges[k]<=h[0]<edges[k+1] for h in H['low']+H['snap'])
    fe=np.nan_to_num(fe);pw=lambda v:np.clip(v/(np.percentile(v,96)+1e-9),0,1.1);en=.45*pw(fe[:,0])**.8+.2*pw(np.sqrt(fe[:,1]))+.15*pw(np.sqrt(fe[:,3]))+.2*pw(fe[:,4]);en=en/(en.max()+1e-9)
    bc=np.array([Ch[:,int(edges[k]*FR):max(int(edges[k+1]*FR),int(edges[k]*FR)+1)].mean(1) for k in range(nb)]);bc=np.nan_to_num(bc/(np.linalg.norm(bc,axis=1,keepdims=True)+1e-9));X=np.c_[np.stack([pw(np.sqrt(fe[:,j])) for j in range(5)],1)*1.4,bc*.8];nov=np.zeros(nb+1)
    for k in range(1,nb):
        for r,wg in((2,.5),(4,1.),(8,.8)):A,B_=X[max(k-r,0):k].mean(0),X[k:k+r].mean(0);nov[k]+=wg*np.linalg.norm(A-B_)
    cut=[0]
    for k in np.argsort(-nov):
        if nov[k]<max(np.percentile(nov[1:nb],70) if nb>4 else 0,.16):break
        if k>0 and all(abs(k-c)>=4 for c in cut) and nb-k>=2:cut.append(int(k))
    cut=sorted(cut)+[nb];sec=[]
    for a_,b_ in zip(cut[:-1],cut[1:]):sec.append(dict(start=round(float(edges[a_]) if a_ else 0.,3),end=round(float(edges[b_]),3),bar=a_,bars=b_-a_,energy=round(float(en[a_:b_].mean()),3)))
    # parts that sound alike get the same letter, so a chorus can come back in its own colours
    fm=[X[s['bar']:s['bar']+s['bars']].mean(0) for s in sec];names=[]
    for k,v in enumerate(fm):
        d_=[(np.linalg.norm(v-fm[j]),j) for j in range(k) if sec[j]['bars']>=2 and sec[k]['bars']>=2];d_=min(d_) if d_ else (9,0);names.append(names[d_[1]] if d_[0]<.30 else 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[len(set(names))%26]);sec[k]['like']=names[k]
    es=np.array([s['energy'] for s in sec]);lo_,hi_=es.min(),es.max()
    for s in sec:u=(s['energy']-lo_)/(hi_-lo_+1e-6) if hi_-lo_>.12 else .55;s['level']=0 if u<.28 and s['energy']<.62 else 1 if u<.55 else 2 if u<.84 else 3
    # the biggest stretch, nearest the end if there is a tie: that is the finale
    big=max(range(len(sec)),key=lambda k:sec[k]['energy']*min(1,(sec[k]['end']-sec[k]['start'])/8.)+.25*k/max(len(sec)-1,1));sec[big]['level']=3;sec[big]['finale']=True
    iv=np.diff(beats);tempo=60/np.median(iv) if len(iv) else 0.;major=_major(Ch.sum(1));q=rms>.012*rms.max();last=float(np.where(q)[0][-1]/FR) if q.any() else dur
    # holes: moments when the floor drops out of a heavy song. drops: the second it comes back
    x2=x-0;from scipy.signal import butter,sosfiltfilt;lo=sosfiltfilt(butter(4,[32,170],'band',fs=SR,output='sos'),x2);h_=int(.01*SR);w_=int(.012*SR)|1;be=np.sqrt(np.maximum(uf(lo.astype(np.float64)**2,w_),0))[::h_];be=mxf(be,7);ref=np.percentile(be,85);lowb=be<.16*ref;holes=[];i=0;heavy=float(np.mean(be>.35*ref))
    tk=h_/SR
    while i<len(lowb):
        if lowb[i]:
            j=i
            while j<len(lowb) and lowb[j]:j+=1
            if (j-i)*tk>=.09:holes.append([i*tk+(.03 if i else 0),min(j*tk+.03,dur)])
            i=j
        else:i+=1
    # the exact start of the sound that ends each hole, to a thousandth of a second; a drop is one that is really louder than what came before
    ee=np.sqrt(np.convolve(x.astype(np.float64)**2,np.ones(66)/66,'full')[:len(x)]);n1=SR//1000;ee=ee[::n1];te=n1/SR;drops=[]
    for q in holes:
        b_=q[1];l0=max(int((b_-.16)/te),30);l1=min(int((b_+.26)/te),len(ee)-40)
        if l1-l0<10 or b_<.1:continue
        # the biggest step up in the bass, then the sharpest edge next to it
        lb=lambda t0,t1:np.sqrt((lo[max(int(t0*SR),0):max(int(t1*SR),1)]**2).mean()+1e-12);st_=np.array([lb(k*te,k*te+.06)-lb(k*te-.06,k*te) for k in range(l0,l1,4)]);k0=l0+4*int(np.argmax(st_));c_=range(max(k0-32,30),min(k0+33,len(ee)-40));q[1]=(c_[0]+int(np.argmax([ee[k:k+22].max()/(ee[k-28:k].max()+2e-3) for k in c_])))*te
        if q[1]<.05 or q[1]>dur-.2:continue
        A_=np.sqrt((x[int(max(q[1]-.36,0)*SR):int(max(q[1]-.02,.01)*SR)]**2).mean()+1e-9);B_=np.sqrt((x[int(q[1]*SR):int((q[1]+.16)*SR)]**2).mean()+1e-9)
        if q[1]-q[0]>=.8 and q[1]<dur-.3 and B_/A_>1.12:drops.append(round(float(q[1]),3))
    holes=[[round(float(a_),3),round(float(b_),3)] for a_,b_ in holes]
    M=dict(file=os.path.basename(path),seconds=round(dur,3),bpm=round(float(tempo),2),slowest=round(float(60/np.percentile(iv,97)),1) if len(iv) else 0,fastest=round(float(60/np.percentile(iv,3)),1) if len(iv) else 0,meter=int(m),beats=[round(float(v),4) for v in beats],bars=[round(float(v),4) for v in bars],sections=sec,hits=H,mood='bright' if major else 'dark',holes=holes,drops=drops,heavy=round(heavy,2),music_ends=round(last,3),energy=[round(float(v),3) for v in en],confidence=round(float(act[np.clip(bi,0,T-1)].mean()/(act.mean()+1e-6)),2))
    if verbose:print(f"{M['file']}: {dur:.1f} s, {M['bpm']} beats a minute, {m} beats to a bar, {len(beats)} beats, {len(sec)} parts, {M['mood']}")
    return M,dict(rms=rms,act=act,tm=tm)
def _major(c):
    c=c/(c.sum()+1e-9);a=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]);b=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17]);r=lambda k:max(np.corrcoef(c,np.roll(k,i))[0,1] for i in range(12));return r(a)>=r(b)
def picture(M,X,out):
    """one picture of everything it heard"""
    from PIL import Image,ImageDraw,ImageFont
    from paths import FONTS
    W,H=1800,560;im=Image.new('RGB',(W,H),(13,17,30));d=ImageDraw.Draw(im);F=lambda s,n='cg600':ImageFont.truetype(f'{FONTS}/{n}.ttf',s);S=M['seconds'];X_=lambda t:60+t/S*(W-120);col=[(38,58,92),(46,92,120),(150,92,44),(196,60,72)];nm=['quiet','steady','strong','huge']
    for s in M['sections']:a,b=X_(s['start']),X_(s['end']);d.rectangle([a+1,120,b-1,400],fill=tuple(c//3 for c in col[s['level']]));d.rectangle([a+1,120,b-1,128],fill=col[s['level']]);(b-a)>70 and d.text((a+10,136),nm[s['level']]+(' · finale' if s.get('finale') else ''),font=F(26,'cg500i'),fill=(230,222,205))
    r=X['rms']/X['rms'].max()
    for x in range(60,W-60):i=int((x-60)/(W-120)*(len(r)-1));h=r[i]*105;d.line([x,280-h,x,280+h],fill=(236,206,142))
    for b in M['bars']:d.line([X_(b),408,X_(b),430],fill=(240,232,214),width=2)
    if len(M['beats'])<900:
        for b in M['beats']:d.line([X_(b),412,X_(b),421],fill=(150,160,190),width=1)
    for y,(k,c) in zip((452,478,504),(('low',(230,96,70)),('snap',(240,226,190)),('high',(110,196,220)))):
        for h in M['hits'][k]:x=X_(h[0]);q=1+2.6*min(h[1],1);d.ellipse([x-q,y-q,x+q,y+q],fill=c)
        d.text((8,y-13),dict(low='low',snap='snap',high='high')[k],font=F(22,'cg500i'),fill=c)
    d.text((60,26),f"{M['file']}",font=F(44),fill=(255,244,224));d.text((60,78),f"{M['bpm']:.1f} beats a minute   ·   {M['meter']} beats to a bar   ·   {len(M['beats'])} beats   ·   {sum(len(M['hits'][k]) for k in('low','snap','high'))} hits",font=F(28,'cg500i'),fill=(190,196,214))
    for t in range(0,int(S)+1,15 if S>60 else 5):d.text((X_(t)-12,526),f'{t//60}:{t%60:02d}',font=F(22,'cg500'),fill=(150,160,190))
    im.save(out)
if __name__=='__main__':
    p=sys.argv[1];n=os.path.splitext(os.path.basename(p))[0];o=os.path.join(OUT,n);os.makedirs(o,exist_ok=True);M,X=listen(p);json.dump(M,open(o+'/song.json','w'));picture(M,X,o+'/what I heard.png')
