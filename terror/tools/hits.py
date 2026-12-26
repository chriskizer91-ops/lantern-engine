"""do the pictures land on the drums?   python3 tools/hits.py film.mp4 [film folder, bitcrushed_terror]
   for every hit a shot was built on: how long after the sound does the picture change most?"""
import subprocess,numpy as np,sys,os
HERE=os.path.dirname(os.path.abspath(__file__));f=sys.argv[1];sys.path.insert(0,f"{HERE}/../films/{sys.argv[2] if len(sys.argv)>2 else 'bitcrushed_terror'}")
from film import SHOTS,STRONG
rd=lambda *q:subprocess.run(['ffmpeg','-v','error','-i',f,*q,'-'],capture_output=True).stdout
a=np.frombuffer(rd('-ac','1','-ar','24000','-f','f32le'),np.float32);v=np.frombuffer(rd('-vf','scale=96:54','-pix_fmt','rgb24','-f','rawvideo'),np.uint8).reshape(-1,54,96,3).astype(float)
d=np.r_[0,np.abs(np.diff(v,axis=0)).mean((1,2,3))];song=np.array([t for t,s in STRONG if s>.6]);R=[]
for S in SHOTS:
    for t in sorted({round(x,2) for x in [S.a]+[t for k in('HITS','ON','BR') for t in getattr(S,k,[])]}):
        n=song[np.argmin(abs(song-t))]
        if not S.a-.01<=t<S.b or t<.5 or abs(n-t)>.06:continue
        i=int(n*24000);w=np.abs(a[i-1700:i+1700]);r=[w[k:k+150].mean()/(w[max(k-300,0):k].mean()+1e-3) for k in range(300,3200,24)];s=(i-1700+300+24*int(np.argmax(r)))/24000
        k0=max(round(t*30)-3,1);k=k0+int(np.argmax(d[k0:k0+7]))
        if d[k]/(np.median(d[max(k-8,0):k+9])+.3)>1.6:R.append((S.name,t,1000*(k/30-s)))
x=np.array([r[2] for r in R]);print('hits measured',len(x),' typical',round(float(np.median(x))),'ms  within 50 ms:',int((abs(x)<=50).sum()),' within 80 ms:',int((abs(x)<=80).sum()))
for n,t,q in R:
    if abs(q)>80:print('look at:',n,t,round(q),'ms   (it may have picked a second wave: see the pictures)')
