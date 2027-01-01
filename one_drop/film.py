"""The clock of the rough film. Everything here is shared by the eight parts.
   python3 film.py            prints the plan
   python3 film.py join       puts the parts together with the song → rough/one_drop_rough.mp4 (missing parts are shown as their stills)
   python3 film.py strip P3   one picture of a whole part, two frames a second, to see movement at a glance → rough/strip_P3.jpg
   python3 film.py seams P3   finds jumps, stutters and flashes in a part"""
import os,sys,math,glob,subprocess,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);FINAL=os.environ.get('FILM')=='final'      # FILM=final: full size, into final/ (without it: the rough film)
R=os.environ.get('ROUGH',HERE+('/final' if FINAL else '/rough'));SONG=os.environ.get('SONG','/tmp/claude-0/s/325160146313/scratchpad/breath_of_the_sands.mp3')
FPS=24;LONG=258.84;N=round(LONG*FPS);W,H=(1920,804) if FINAL else (960,402)
# every stop: T seconds, name of the still, L the distance (metres) that sets the pace there and what it is measured to, rate: how fast L grows just there (share per second)
STOPS=[dict(T=0.,s='01_drop',L=.160,to='the drop',rate=.00),dict(T=14.1,s='02_flower',L=.600,to='the drop',rate=.13),dict(T=28.1,s='03_woods',L=8.74,to='the flower',rate=.12),dict(T=58.1,s='04_land',L=16960.,to='the flower',rate=.10),
 dict(T=86.1,s='05_earth',L=2.2371e7,to='the middle of the Earth',rate=.05),dict(T=108.1,s='06_moon',L=4.678e6,to='the middle of the Moon',rate=.08),dict(T=126.1,s='07_solar_system',L=2.77233e8,to='the middle of Saturn',rate=.08),dict(T=144.1,s='08_nearby_stars',L=9.257e18,to='the Sun',rate=.10),
 dict(T=162.1,s='09_milky_way',L=2.2e21,to='the middle of the Milky Way',rate=.04),dict(T=180.,s='10_local_group',L=2.345e21,to='the heart of Andromeda',rate=.10),dict(T=193.9,s='11_superclusters',L=6.881e24,to='the Sun',rate=.09),dict(T=206.,s='12_cosmic_web',L=1.6542e25,to='the knot',rate=.02),
 dict(T=219.8,s='13_brain_cells',L=2.2e-4,to='the knot',rate=.06),dict(T=236.,s='14_moth_eye',L=.124,to='the point the lens is aimed at',rate=.08),dict(T=246.,s='14b_moth_on_flower',L=.600,to='the drop',rate=.00),dict(T=257.5,s='01_drop',L=.160,to='the drop',rate=.00)]
# the eight parts. Each begins and ends at an approved still, so every change of scene is inside one part
PARTS=dict(P1=(0.,28.1),P2=(28.1,58.1),P3=(58.1,86.1),P4=(86.1,126.1),P5=(126.1,162.1),P6=(162.1,193.9),P7=(193.9,219.8),P8=(219.8,LONG))
# the song: what it does and when
SONGMAP=[(0.,'almost silent'),(3.32,'first low note'),(8.1,'the tune begins'),(18.1,'it opens a little'),(52.,'a low accent'),(70.1,'it holds its breath'),(76.84,'low note under the silence'),(78.1,'IT OPENS: the whole Earth is there'),(172.,'it falls quiet'),(189.9,'it builds'),(197.8,'THE BIGGEST MOMENT: the cosmic web'),(223.6,'hush'),(232.3,'low note'),(233.8,'the tune comes home'),(248.1,'it begins to fade'),(256.2,'last breath'),(258.2,'silence')]
stop=lambda s:next(q for q in STOPS if q['s']==s)
def pull(name,T,first=True):
    """how many times further away than in the still the camera is, close to that stop. Within one second of a part's first and last still use exactly this: same direction of view, same lens, same light as the still, only moved straight back along the line of sight so that L becomes L*pull"""
    q=[s for s in STOPS if s['s']==name][0 if first else -1];return math.exp(q['rate']*(T-q['T']))
def span(part,extra=.5):
    """the frame numbers of a part, with half a second more at each end, which is melted into the neighbour"""
    a,b=PARTS[part];return range(max(0,math.ceil((a-extra)*FPS)),min(N,math.floor((b+extra)*FPS)+1))
at=lambda n:n/FPS
def ss(a,b,x):x=min(max((x-a)/(b-a),0.),1.);return x*x*(3-2*x)
def look(I,exposure=0.,contrast=1.12,colour=1.18,bloom=.06,vignette=.10,grain=0.,frame=0):
    """kit.develop for any size: linear light (h,w,3) → 8-bit RGB. Glow is scaled to the size, so numbers taken from the stills give the look of the stills"""
    import kit;I=np.nan_to_num(np.asarray(I,np.float32)[...,:3]);h,w=I.shape[:2];k=w/1920;J=kit.glow(I,bloom,sizes=tuple(max(.6,s*k) for s in(3,9,28,85))) if bloom else I
    if vignette:X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h)*h/w);J=J*(1-vignette*(X*X+Y*Y))[...,None].astype(np.float32)
    y=kit.film(J,exposure,contrast,colour);r=np.random.default_rng(frame)
    if grain:y=y+(r.normal(0,1,(h,w))*grain)[...,None]
    return np.clip(y*255+r.uniform(-.5,.5,(h,w,1)),0,255).round().astype(np.uint8)
def path(part,n):return f'{R}/{part}/{n:05d}.jpg'
def save(part,n,rgb):
    """frame n of the film, 8-bit RGB, any size of the right shape"""
    p=path(part,n);os.makedirs(os.path.dirname(p),exist_ok=True);o=rgb if rgb.shape[:2]==(H,W) else cv2.resize(rgb,(W,H),interpolation=cv2.INTER_AREA if rgb.shape[1]>W else cv2.INTER_CUBIC);cv2.imwrite(p+'.tmp.jpg',o[...,::-1],[1,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444] if FINAL else [1,95]);os.replace(p+'.tmp.jpg',p)
have=lambda part,n:os.path.exists(path(part,n))
read=lambda p:cv2.imread(p) if os.path.exists(p) else None
def still(s):return cv2.resize(cv2.imread(f'{HERE}/out/{s}.png'),(W,H),interpolation=cv2.INTER_AREA)
def melt(t):
    """when two parts melt into each other: half a second on both sides; the opening into the woods only after 28.1 s, where the woods have begun"""
    return (t,t+.45) if FINAL and abs(t-28.1)<.06 else (t-.45,t+.45)
def frame(n):
    """a finished frame (BGR): the parts melted into each other over one second"""
    T=at(n);o=np.zeros((H,W,3),np.float32);g=0.
    for p,(a,b) in PARTS.items():
        k=(1. if a==0 else ss(*melt(a),T))*(1. if b>=LONG-.01 else 1-ss(*melt(b),T))
        if k<=0:continue
        i=read(path(p,n))
        if i is None:
            if ss(*melt(a),T)<1 or 1-ss(*melt(b),T)<1 or os.path.isdir(f'{R}/{p}'):
                c=[m for m in range(n-6,n+7) if have(p,m)];i=read(path(p,min(c,key=lambda m:abs(m-n)))) if c else None
            if i is None:i=still(min((q for q in STOPS if a<=q['T']<=b),key=lambda q:abs(q['T']-T))['s'])
        o+=k*i;g+=k
    return np.clip(o/max(g,1e-6),0,255).round().astype(np.uint8)
GRAIN=.0062
def grainy(f,n):
    """one film grain over the whole final film, new for every frame, strongest in the middle tones. the parts save their frames without any"""
    y=f.astype(np.float32)/255;m=y.mean(-1);g=np.random.default_rng(n).normal(0,1,m.shape).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.6)*1.9;return np.clip((y+(g*GRAIN*(.35+1.3*np.sqrt(m)*(1-m)))[...,None])*255+.5,0,255).astype(np.uint8)
def ending(last):
    """after the last picture, in silence: it fades away (1.2 s), a breath of black, then the card with the signature and the credits (9 s)"""
    import card,json;c=np.asarray(card.card(json.load(open(HERE+'/credits.json'))))[...,::-1].astype(np.float32);l=last.astype(np.float32);S=lambda a,b,t:(lambda x:x*x*(3-2*x))(np.clip((t-a)/(b-a),0,1))
    for i in range(round(12.4*FPS)):t=i/FPS;yield (l*(1-S(0,1.2,t))+c*S(1.7,2.7,t)*(1-S(11.4,12.3,t))).round().astype(np.uint8)
def join(out=None,a=0,b=N,card=False):
    """frames a to b with the sound of those seconds; card: the ending behind them"""
    a,b=int(a),int(b);out=out or R+('/one_drop.mp4' if FINAL else '/one_drop_rough.mp4');q=['-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-crf','16','-preset','slow','-tune','grain'] if FINAL else ['-crf','18','-preset','medium']
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',f'{at(a):.4f}','-i',SONG,'-map','0:v','-map','1:a','-c:v','libx264',*q,'-pix_fmt','yuv420p','-af','apad','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',f'{(b-a)/FPS+(12.4 if card else 0):.3f}',out],stdin=subprocess.PIPE)
    for n in range(a,b):f=frame(n);p.stdin.write((grainy(f,n) if FINAL else f).tobytes())
    for i,g in enumerate(ending(f) if card else []):p.stdin.write((grainy(g,b+i) if FINAL else g).tobytes())
    p.stdin.close();p.wait();print(out)
def strip(part,per=2,cols=8):
    F=[n for n in span(part) if n%(FPS//per)==0];I=[]
    for n in F:
        i=read(path(part,n));i=np.zeros((H,W,3),np.uint8) if i is None else i;i=cv2.resize(i,(320,134),interpolation=cv2.INTER_AREA);cv2.putText(i,f'{at(n):.1f}',(5,15),0,.45,(0,0,0),3);cv2.putText(i,f'{at(n):.1f}',(5,15),0,.45,(255,255,255),1);I.append(i)
    while len(I)%cols:I.append(np.zeros((134,320,3),np.uint8))
    p=f'{R}/strip_{part}.jpg';cv2.imwrite(p,np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]));return p
def seams(part):
    """compares each frame with the ones beside it, after following the movement, and names the moments that do not fit"""
    F=[n for n in span(part) if have(part,n)];g=[cv2.resize(cv2.imread(path(part,n)),(320,134),interpolation=cv2.INTER_AREA) for n in F];y=[cv2.cvtColor(i,cv2.COLOR_BGR2GRAY) for i in g];d=[];s=[]
    for a,b in zip(y,y[1:]):
        f=cv2.calcOpticalFlowFarneback(a,b,None,.5,3,21,3,5,1.1,0);X,Y=np.meshgrid(np.arange(320,dtype=np.float32),np.arange(134,dtype=np.float32));w=cv2.remap(b,X+f[...,0],Y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);d.append(float(np.abs(w.astype(float)-a).mean()));s.append(float(np.median(np.hypot(f[...,0],f[...,1]))))
    d=np.array(d);s=np.array(s);l=np.array([i.mean() for i in y]);m=np.array([np.median(d[max(0,i-12):i+13]) for i in range(len(d))]);v=np.array([np.median(s[max(0,i-6):i+7]) for i in range(len(s))]);miss=[n for n in span(part) if not have(part,n)]
    print(part,'frames',len(F),'missing',len(miss),miss[:6]);bad=[(round(at(F[i+1]),2),round(d[i],2),round(m[i],2)) for i in range(len(d)) if d[i]>2.2*m[i]+1.2];print('jumps (time, change, usual):',bad[:20]);print('stutter:',[(round(at(F[i+1]),2),round(s[i],2),round(v[i],2)) for i in range(len(s)) if abs(s[i]-v[i])>.6*v[i]+.6][:20])
    dl=np.diff(l);print('sudden light (time, change of 255):',[(round(at(F[i+1]),2),round(dl[i],1)) for i in range(len(dl)) if abs(dl[i])>5][:20])
if __name__=='__main__':
    a=sys.argv[1:]
    if not a:
        for q in STOPS:print(f"{int(q['T']//60)}:{q['T']%60:04.1f}  {q['s']:20s} {q['L']:.4g} m from {q['to']}, growing {q['rate']*100:.0f} % a second")
        [print(p,f'{x:.1f} to {y:.1f}',len(span(p)),'frames') for p,(x,y) in PARTS.items()]
    elif a[0]=='join':q=[x for x in a[1:] if x!='card'];join(*q,card='card' in a)      # join [file [first frame, last frame]] [card]
    elif a[0]=='strip':print(strip(a[1]))
    elif a[0]=='seams':[seams(p) for p in a[1:]]
