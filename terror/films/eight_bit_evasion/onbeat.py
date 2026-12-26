"""do the pictures land on the sounds?   python3 onbeat.py film.mp4
   for every cut, bump, shove and kick: when does the sound really start in the finished film, and when does the picture change most?"""
from film import *
f=sys.argv[1];rd=lambda *q:subprocess.run(['ffmpeg','-v','error','-i',f,*q,'-'],capture_output=True).stdout
a=np.frombuffer(rd('-ac','1','-ar','24000','-f','f32le'),np.float32);v=np.frombuffer(rd('-vf','scale=96:54','-pix_fmt','rgb24','-f','rawvideo'),np.uint8).reshape(-1,54,96,3).astype(np.float32)
d=np.r_[0,np.abs(np.diff(v,axis=0)).mean((1,2,3))];h=np.r_[0,np.maximum(np.diff(np.log(1e-4+np.abs(a[:len(a)//48*48].reshape(-1,48)).mean(1))),0)];e=np.convolve(np.abs(a[:len(a)//48*48].reshape(-1,48)).mean(1),np.ones(3)/3,'same')          # loudness every 2 ms
def onset(t):
    """the steepest rise of the loudness within 70 ms of t, and how much louder it gets"""
    i=round(t*500);best=(0,t)
    for k in range(max(i-35,8),min(i+36,len(e)-10)):
        r=math.log((e[k:k+8].mean()+2e-3)/(e[k-8:k].mean()+2e-3))
        if r>best[0]:best=(r,k/500)
    return best
L=shots();cuts={s.a:s.name for s in L[1:]};E=sorted({round(t,2) for t in list(cuts)+KICK+[t for q in KNOCK2+SHOVE for t in q]+[t for q in TUMBLE for t in q if t]+list(RUNUP)+list(RUNUP2) if .5<t<L[-1].b-1});R=[]
for t in E:
    r,s=onset(t)
    if r<.35:continue
    k0=max(round(s*FPS)-4,1);k=k0+int(np.argmax(d[k0:k0+9]));strong=d[k]/(np.median(d[max(k-9,0):k+10])+.3)
    R.append((t,s,r,k/FPS-s,strong,next((n for a_,n in cuts.items() if abs(a_-t)<.011),'')))
P=[r for r in R if r[4]>1.6 or r[5]];x=np.array([1000*r[3] for r in P]);print(f'{len(E)} places, {len(R)} with a clear sound, {len(P)} where the picture clearly changes too. picture after sound, typical: {np.median(x):.0f} ms   within 50 ms: {(abs(x)<=50).sum()}   within 80 ms: {(abs(x)<=80).sum()} of {len(x)}')
for t,s,r,o,q,n in P:
    if abs(o)>.080:print(f'look at {t:.2f} {n:10s} sound {s:.3f}, picture {1000*o:+.0f} ms, how clear {q:.1f}')
