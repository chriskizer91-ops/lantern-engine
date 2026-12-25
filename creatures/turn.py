"""one slow turn round the living whale, its heart beating.  python3 creatures/turn.py test | frame | 0 254"""
import sys,time,os,subprocess;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE+'/../engine',HERE];WORK=HERE+'/../out/whale/turn';os.makedirs(WORK,exist_ok=True)
from whale_set import *
FPS=30;BEATS=10;NF=254;PER=NF/FPS/BEATS;W_,H_=1280,720;SP=3
W=Awake(ice=6.5);d=W.d;d.set(sig=(.075,.046,.032),scat=.011,up=(.42,1.10,1.55),amb=(.0008,.0030,.0055),amb_dn=.10,bed=0.,zc=6.5)
r=np.random.default_rng(21);PL=[];last=-1     # which string is plucked when: a slow figure in eighths, loops
for e in range(BEATS*2):
    for _ in range(2 if e%2==0 else 1):PL.append((e*PER/2,int(r.integers(0,47)),1. if e%2==0 else .7))
def strings_at(T):
    lv=np.full(47,.16);sh=np.zeros(47);TT=NF/FPS
    for t,k,a in PL:u=(T-t)%TT;v=a*math.exp(-u*1.9)*min(u/.02+.2,1);lv[k]=max(lv[k],.16+.95*v);sh[k]=max(sh[k],.075*a*math.exp(-u*2.4))
    return lv,sh
def frame(f,sp=SP,seed=None):
    T=f/FPS;a=math.radians(40)+math.tau*f/NF;c=np.array([-4.7,1.15,-.9+.95*math.cos(a)]);q=19.6+2.2*math.cos(a)-.5*math.cos(2*a);eye=c+[math.cos(a)*q,math.sin(a)*q,-1.2-3.4*math.cos(a-math.radians(40))];cam=look(eye,c,60);u=T%PER;beat=math.exp(-u*5.5)*min(u/.03,1.)+.45*math.exp(-abs(u-.26)*14);lv,sh=strings_at(T);W.lev=lv;d.set(time=3+.6*math.sin(math.tau*f/NF));Q=W.light(lv,power=2.3,vis=20,shake=sh,extra=W.own(beat=beat));M=motes(W.L,[(-14,-9,-7),(7,9,6)],n=2600,amt=.6)
    return grade(d.shot(cam,W_,H_,sp,1,threads=np.concatenate([Q,M,W.body(cam,beat=beat,glow=4.5,pulse=u)]),minpx=.55,clean=2,seed=seed if seed is not None else f+1),1.25,bl=.12,seed=f)
if __name__=='__main__':
    if sys.argv[1]=='frame':
        W_,H_=480,270;I=[frame(f,1) for f in range(0,254,21)][:12];save(WORK+'/turn.jpg',np.vstack([np.hstack(I[k:k+3]) for k in range(0,12,3)]))
    elif sys.argv[1]=='test':
        t=time.time();F=[0,40,85,127,170,212];I=[frame(f) for f in F];print('each',(time.time()-t)/6);save(WORK+'/turn.jpg',np.vstack([np.hstack(I[k:k+2]) for k in(0,2,4)]));a=frame(20,seed=5).astype(float);b=frame(20,seed=6).astype(float);x=np.abs(a-b).mean(2);print('grain that changes: mean',x.mean().round(2),'99th',np.percentile(x,99).round(1))
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]);o=f'{WORK}/{a:04d}.mp4'
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W_}x{H_}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',o[:-4]+'.tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b):p.stdin.write(frame(f).tobytes())
        p.stdin.close();p.wait()==0 and os.replace(o[:-4]+'.tmp.mp4',o)
