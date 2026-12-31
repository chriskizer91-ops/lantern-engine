"""python3 assemble.py REPO SKYDIR SONG.wav OUTDIR [check]    takes the finished pieces from the helpers' branches, looks whether every picture is there, and makes the film: sky, wood, words over the sky, song
   check: only says what is missing.   PART=1130:1410 makes only that stretch"""
import sys,os,subprocess,re,math,numpy as np,cv2
repo,sky,song,out=sys.argv[1:5];OUT_,SONG_=out,song;os.makedirs(out+'/pieces',exist_ok=True);FPS,W,H=24,1920,1080;R=lambda *a:subprocess.run(['git','-C',repo,*a],capture_output=True,check=True).stdout
P={}
for b in re.findall(r'origin/(helper-\d+)',R('branch','-r').decode()):
    for f in R('ls-tree','--name-only',f'origin/{b}','pieces/').decode().split():
        a,z=map(int,re.findall(r'p(\d+)_(\d+)',f)[0]);o=f'{out}/{f}';blob=R('rev-parse',f'origin/{b}:{f}').decode().strip();tag=o+'.'+blob[:10]
        if not os.path.exists(tag):open(o,'wb').write(R('show',f'origin/{b}:{f}'));open(tag,'w').write(b)
        n=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip().strip(',') or 0);P[a]=(z,o,b)
        if n!=z-a:print('WRONG LENGTH',o,n,'instead of',z-a)
need=430;gaps=[]
for a in sorted(P):
    if a>need:gaps.append((need,a))
    need=max(need,P[a][0])
if need<2880:gaps.append((need,2880))
ns=sum(os.path.exists(f'{sky}/f{i:05d}.jpg') for i in range(431));print(f'wood: {2450-sum(z-a for a,z in gaps)} of 2450 pictures; missing {gaps}; sky: {ns} of 431')
PART=[int(x) for x in os.environ.get('PART','0:2880').split(':')];ONE=PART!=[0,2880]
if 2050 not in P:print('the fungus words 2050 to 2098 are not there yet');gaps=gaps or [(2050,2098)]
if len(sys.argv)>5 or ((gaps or ns<431) and not ONE):sys.exit(0 if len(sys.argv)>5 else 'not everything is there yet')
def pieces():
    """picture after picture. where two pieces hold the same picture, the shorter one is the newer drawing"""
    C={}
    for i in range(max(PART[0],430),PART[1]):
        a=min((a for a in P if a<=i<P[a][0]),key=lambda a:P[a][0]-a);o=P[a][1]
        if o not in C or C[o][1]!=i-a:C[o]=[cv2.VideoCapture(o),i-a];C[o][0].set(1,i-a)
        ok,g=C[o][0].read();assert ok,(o,i);C[o][1]+=1;yield i,g
def one(i):
    a=min((a for a in P if a<=i<P[a][0]),key=lambda a:P[a][0]-a);C=cv2.VideoCapture(P[a][1]);C.set(1,i-a);return C.read()[1]
import importlib.util as U;sys.argv=['join',sky,'-',str(W),str(FPS),'-'];src=open(os.path.dirname(os.path.abspath(__file__))+'/join.py').read();cut=src.index('last=None;p=');exec(src[:cut]);PALE=(226,214,220)
import wave;d=wave.open(song).getnframes()/wave.open(song).getframerate();print('song',d)
enc=lambda size,crf,name:['-map','0:v','-map','1:a','-vf',f'scale={size}:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709','-c:v','libx264','-preset','slow','-aq-mode','3','-crf',str(crf-2 if PART[0]>2500 else crf),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-shortest','-movflags','+faststart',name]
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(PART[0]/FPS),'-i',SONG_,*enc('1920:1080',15,OUT_+('/part' if ONE else '/film')+' 1080p.mp4'),*enc('1280:720',21,OUT_+('/part' if ONE else '/film')+' 720p.mp4')],stdin=subprocess.PIPE);G=pieces();nxt=next(G,None);sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from flow import Flow;FL=Flow();from repairs import Repairs;RP=Repairs(FL);r=np.random.default_rng(3);noise=[cv2.GaussianBlur(r.normal(0,1.35,(H,W)).astype(np.float32),(0,0),.6) for _ in range(12)]
q=np.fft.fft2(np.random.default_rng(12).normal(size=(1024,1024)));f=np.hypot(*np.meshgrid(np.fft.fftfreq(1024)*1024,np.fft.fftfreq(1024)*1024));CL=np.fft.ifft2(q*np.where(f>2.5,1/np.maximum(f,1)**1.75,0)).real.astype(np.float32);CL/=CL.std()      # a pattern without edges
def fog(T):
    """inside the cloud: soft wisps that rush past the lens"""
    o=0;u=(T-17.)*1.5;hw,hh=W//4,H//4;yy,xx=np.mgrid[0:hh,0:hw].astype(np.float32);xx=(xx/hw-.5);yy=(yy/hh-.5)*H/W
    for k in(0.,.5):
        p=(u+k)%1;n=math.floor(u+k);z=3.4**(-p);a=.5-.5*math.cos(2*math.pi*p);cx,cy=(37*n*13+int(k*2)*331)%1024,(71*n*7+int(k*2)*577)%1024;o=o+a*cv2.remap(CL,(xx*z*560+cx)%1024,(yy*z*560+cy)%1024,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    o=cv2.resize(cv2.GaussianBlur(o,(0,0),6),(W,H),interpolation=cv2.INTER_LINEAR);return np.clip(np.float32(PALE)+np.float32([6.,8.,8.])*1.25*o[...,None],0,250)
while nxt and nxt[0]<PART[0]:nxt=next(G,None)
for i in range(*PART):
    T=i/FPS;w=ss(17.95,18.95,T)
    if i<430:
        x=rd(sky,i).astype(np.float32)
        if T>17.2:k=ss(17.2,17.86,T);x=x*(1-k)+fog(T)*k
    else:
        assert nxt[0]==i,(nxt[0],i);x=FL.close(RP.fix(i,nxt[1],one),T)[0].astype(np.float32)+1.1;nxt=next(G,None)
        if w<1:x=fog(T)*(1-w)+x*w
    if A0<=T<B0:
        k=ss(A0,A0+.9,T)*(1-ss(B0-.9,B0,T));z=1+.012*(T-A0);M=np.float32([[z,0,W*.075*(1-z)],[0,z,H*.80*(1-z)]]);t=cv2.warpAffine(B,M,(W,H));s1=W/1280;sh=np.clip(cv2.GaussianBlur(t,(0,0),11*s1)*1.7+cv2.GaussianBlur(t,(0,0),2.4*s1)*.7,0,.7)[...,None]*k;x=x*(1-sh);x=x*(1-t[...,None]*k)+t[...,None]*k*np.float32([228,243,250])
    if i>=2574:x=RP.calm(x)
    x=(x+noise[i%12][...,None]*(1.45 if i>=2574 else 1.))*ss(0,1.4,T)*(1-ss(119.2,119.95,T));p.stdin.write(np.clip(x+.5,0,255).astype(np.uint8).tobytes())      # a breath of grain, so that soft skies do not show steps
p.stdin.close();p.wait();print('film made')
