"""the editing table: finished pictures + the song -> the film. small push-ins and shakes exactly on the landings (BLOW lists in the act files), and the signature. nothing here draws anything again."""
import subprocess
from film import *
SIGN=(165.9,168.35);TAIL=.5
def blows():
    B={t:(.010,2.2) for t in KICK} if PART=="act" else {}      # the first draft felt every falling kick; the hiding game keeps its cameras still and lets HIM do it
    for m in ACTS:
        try:
            for t,z,k in getattr(importlib.import_module(m),'BLOW',[]):B[t]=(z,k)
        except Exception as e:print('!!',m,repr(e))
    return dict(sorted(B.items()))
def softs():
    """SOFT lists in the shot files: (from, to, share): in these pictures some of the picture before is mixed in, like motion blur"""
    R=[]
    for m in ACTS:
        try:R+=list(getattr(importlib.import_module(m),'SOFT',[]))
        except Exception as e:print('!!',m,repr(e))
    return R
def soften(im,before,T,R):
    """before = the last finished picture of the same shot (not yet zoomed), or None"""
    q=max([c for a,b,c in R if a-1e-6<=T<=b+1e-6]+[0.])
    return cv2.addWeighted(im,1-q,before,q,0) if q>0 and before is not None and before.shape==im.shape else im
def join_film(out,crf=None):
    sys.path.insert(0,ROOT+'/engine');from edit import Edit;from sign import Sign
    W,H=SIZE;Z=Sign(W,H);E=Edit(W,H);B=blows();BT=sorted(B);L=shots();end=L[-1].b;SO=softs();pre=(None,None);every=int(os.environ.get('EVERY','1'));crf=crf or (17 if W>1300 else 20);miss=[]
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',SONG,'-filter_complex',f'[1:a]apad=pad_dur=6[o]','-map','0:v','-map','[o]','-c:v','libx264','-crf',str(crf),'-preset','slow' if W>1300 else 'medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',f'{end+TAIL:.3f}',out],stdin=subprocess.PIPE);old=np.zeros((H,W,3),np.uint8);nm='';n=int((end+TAIL)*FPS)
    for i in range(n):
        T=i/FPS;S=[S for S in L if S.a*FPS-1e-6<=i<S.b*FPS-1e-6];im=None
        if S:
            for j in range(i,i-every,-1):
                g=f'{OUT}/{S[0].name}/{j:05d}.jpg'
                if os.path.exists(g):im=cv2.cvtColor(cv2.imread(g),cv2.COLOR_BGR2RGB);break
            if im is None and nm==S[0].name:im=old
            if im is None:miss.append((S[0].name,i));im=np.zeros((H,W,3),np.uint8)
            q=soften(im,pre[1] if pre[0]==S[0].name else None,T,SO);pre=(S[0].name,im);im=q;nm=S[0].name
        else:im=old
        old=im;t,u=last(T,BT);z,k=B.get(t,(0,0));g=math.exp(-u/.085) if t is not None else 0.;j=np.random.default_rng(i).uniform(-1,1,2);im=E(im,dict(zoom=1+.006+z*g,shake=tuple(j*k*g*W/1280),split=55*z*g,at=(.5,.5)))
        out_=1-ss(end-.55,end+.1,T)
        if out_<1:im=(im*out_).astype(np.uint8)
        if W>1000:r=np.random.default_rng(i);gr=cv2.resize(r.integers(0,6,(H//2,W//2),dtype=np.uint8),(W,H),interpolation=cv2.INTER_LINEAR);im=cv2.subtract(cv2.add(im,cv2.merge([gr]*3)),(2,2,2,0))
        p.stdin.write(np.ascontiguousarray(Z.on(im,T,*SIGN,y=.80)).tobytes())
    p.stdin.close();p.wait();print('made',out,'pictures missing:',len(miss),sorted({a for a,_ in miss}))
