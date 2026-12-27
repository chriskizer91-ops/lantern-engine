"""The finishing desk: colour, glow, grain, the song's low-bit skin, title, credit, sound.
   python3 finish.py out/final film.mp4 [--W 1920] [--from 0 --to 163] [--bars 1] [--phone 1] [--stills 5.0,20.3]      pictures come from out/<dir>/<shot>/NNNNN.jpg; missing ones hold the last one before"""
import sys,os,json,math,glob,subprocess,bisect
import numpy as np,cv2
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE+'/lib');C=json.load(open(HERE+'/clock.json'));FPS=C['fps'];K=C['key'];SONG=HERE+'/song/bodily presence.wav'
a=sys.argv[1:];o=dict(W=1920,bars=1,phone=0,workers=3);src=a[0] if a else 'out/final';dst=a[1] if len(a)>1 else 'film.mp4'
for i in range(2,len(a),2):o[a[i].lstrip('-')]=a[i+1]
W=int(o['W']);H=round(W*816/1920/2)*2;cv2.setNumThreads(1);u=W/1920
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
L={}
for k in C['shots']:L[k['id']]=sorted(int(os.path.basename(f)[:5]) for f in glob.glob(f"{HERE}/{src}/{k['id']}/*.jpg"))
GRADE=json.load(open(HERE+'/grade.json')) if os.path.exists(HERE+'/grade.json') else {}
def load(f):
    k=next(k for k in C['shots'] if k['f0']<=f<k['f1']);l=L[k['id']]
    if not l:
        im=np.full((H,W,3),18,np.uint8);cv2.putText(im,k['id']+'  '+k['what'][:70],(int(60*u),H//2),cv2.FONT_HERSHEY_SIMPLEX,1.1*u,(120,120,120),max(1,int(2*u)),cv2.LINE_AA);return im[...,::-1],k
    i=l[max(0,bisect.bisect_right(l,f)-1)];im=cv2.imread(f"{HERE}/{src}/{k['id']}/{i:05d}.jpg")
    if im.shape[1]!=W:im=cv2.resize(im,(W,H),interpolation=cv2.INTER_NEAREST if k['id'] in('m0','z1') else cv2.INTER_AREA if im.shape[1]>W else cv2.INTER_CUBIC)
    return im[...,::-1],k
# ---- colour: one evening
LUM=np.array([.25,.65,.10],np.float32)
def grade(im,k):
    n=k['id'][0] in 'en';g={**dict(gain=1.03 if n else 1.01,gamma=.90 if n else .94,sat=1.,vib=.24,con=.8,clear=.30,cool=0.),**GRADE.get(k['id'],{})};x=im.astype(np.float32)/255;x=(x*g['gain']).clip(0,1.4);x=x**(1+(g['gamma']-1)*ss(.015,.16,x.max(2,keepdims=True)))       # the middle gets lighter, black stays black
    Y=(x@LUM)[...,None];s=cv2.resize(Y[...,0],(W//4,H//4),interpolation=cv2.INTER_AREA);d=Y[...,0]-cv2.resize(cv2.GaussianBlur(s,(0,0),max(1.,5*u)),(W,H));x=x+(np.clip(d,-.16,.16)*g['clear']*(1-abs(2*Y[...,0].clip(0,1)-1)**2))[...,None]      # clearer texture, never on pure black or white
    m=x.max(2,keepdims=True);sa=((m-x.min(2,keepdims=True))/(m+.02)).clip(0,1);Y=(x@LUM)[...,None];x=Y+(x-Y)*g['sat']*(1+g['vib']*(1-sa)**.7)                                                                                                    # richer colour where it is pale, strong colours stay as they are
    x=x.clip(0,1.4);x=x+(.10*g['con'])*(np.sin((x.clip(0,1)-.5)*np.pi)*.5+.5-x)          # a soft S
    t=(1-Y).clip(0,1)**3;x=x+t*np.array([-.006,.001,.012],np.float32)*(1+g['cool'])                                                                                    # night in the shadows
    s=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA);b=np.maximum(s-.66,0)*1.3;b=cv2.GaussianBlur(b,(0,0),5*u)*.55+cv2.GaussianBlur(b,(0,0),22*u)*.65;x=x+cv2.resize(b,(W,H))*np.array([1.,.86,.72],np.float32)*.55*(1-x.clip(0,1))**.8      # glow round the lights, never on top of them
    return np.where(x>.86,.86+.14*np.tanh((x-.86)/.14*.9),x)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VIG=(1-.15*np.clip(((xx/W-.5)**2*2.6+(yy/H-.5)**2*2.2),0,1)**1.2)[...,None]
# ---- the low-bit skin: 384 dots across, 32 steps of colour, a dither pattern
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],np.float32)/16-.47
def low(x,div):
    w,h=max(8,round(384/div)),max(4,round(384/div*H/W));s=cv2.resize(x,(w,h),interpolation=cv2.INTER_AREA);B=np.tile(BAY,(h//4+1,w//4+1))[:h,:w,None];s=np.floor(s*31+.5+B).clip(0,31)/31;return cv2.resize(s,(W,H),interpolation=cv2.INTER_NEAREST)
def noise(seed,w,h):return np.random.default_rng(seed).random((h,w)).astype(np.float32)
# (time, how much of the picture, how long it takes to heal, coarseness)
HITS=[(4.36,1.15,.70,1),(60.61,.42,.26,1),(80.82,.30,.26,1),(118.72,.38,.26,1),(141.45,.42,.28,1)]        # vivid detail is the look; this is only a blink on the five biggest booms
J=json.load(open(HERE+'/lib/song.json'));CUT=[k['a'] for k in C['shots']];BIG=[h[0] for h in HITS]
def drums():        # little bites on strong drums where the beat is heavy, never two within .6 s
    out=[];l=-9
    for t,v in sorted((h[0],h[1]) for h in J['hits']['low']):
        if v>1.05 and (20.3<t<58 or 61<t<78 or 81<t<93 or 119<t<131 or 142<t<151.4) and t-l>1.15 and all(abs(t-b)>.7 for b in BIG):out.append((t,.10+.05*(v-1),.17,1));l=t
    return out
def crush(x,T):
    m=0.;big=None
    for t,v,d,c in HITS:
        g=T-t
        if -.001<=g<d:
            e=(1-g/d)**1.6*v
            if e>m:m=e;big=(t,g,c)
    if T>159.35:                                                     # the end falls back into the map
        e=ss(159.35,159.98,T)*1.2
        if e>m and T<160.:m=e;big=(159.35,0,1)
    if m<=.004:return x
    s=int(big[0]*100);cw,ch=48,round(48*H/W);n=noise(s,cw,ch)*.55+cv2.resize(noise(s+1,12,5),(cw,ch),interpolation=cv2.INTER_CUBIC)*.45;Y=cv2.resize(x.mean(2),(cw,ch),interpolation=cv2.INTER_AREA);n=n-.10*(Y-Y.mean())/(Y.std()+.05)
    q=np.sort(n.ravel())[min(n.size-1,int(n.size*min(1,m*(.62+.36*ss(.5,1.,m)))))]
    M=(n<q).astype(np.float32);M=cv2.resize(M,(W,H),interpolation=cv2.INTER_NEAREST)[...,None];M2=cv2.resize((n<np.sort(n.ravel())[min(n.size-1,int(n.size*min(1,max(0,m-.28)*.45)))]).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)[...,None]
    y=low(x,1.6);z=low(x,8 if m>.5 else 5);y=y*(1-M2)+z*M2;return x*(1-M)+y*M
# ---- words
def font(z,n='cg600.ttf'):
    from PIL import ImageFont
    return ImageFont.truetype(HERE+'/fonts/'+n,int(z))
def letters(text,size,track,n='cg600.ttf'):
    from PIL import Image,ImageDraw
    f=font(size,n);w=[f.getlength(c) for c in text];tw=sum(w)+track*size*(len(text)-1);im=Image.new('L',(int(tw+size),int(size*1.6)));d=ImageDraw.Draw(im);x=size/2
    for c,q in zip(text,w):d.text((x,size*.1),c,font=f,fill=255);x+=q+track*size
    return np.asarray(im,np.float32)/255
TITLE=SUB=None
def lay(x,m,cy,v,col=(1.,.965,.90)):
    h,w=m.shape;x0=(W-w)//2;y0=int(cy*H-h/2);s=x[y0:y0+h,x0:x0+w];k=m[...,None]*v;s[:]=s*(1-k)+np.array(col,np.float32)*k
def words(x,T):
    global TITLE,SUB
    if 5.0<T<9.75:
        if TITLE is None:TITLE=letters('AETHERMOOR',150*u,.30);SUB=letters('NOIZ   ·   BODILY PRESENCE',27*u,.42,'inter.otf' if os.path.exists(HERE+'/fonts/inter.otf') else 'cg600.ttf')
        v=ss(5.05,5.6,T)*(1-ss(9.2,9.7,T));p=[(5.05,22),(5.52,13),(5.84,8),(6.15,5),(6.47,3),(6.79,1)];b=[q for t,q in p if T>=t][-1] if T>=5.05 else 22
        if T>9.2:b=[q for t,q in((9.2,1),(9.32,4),(9.44,9),(9.56,18)) if T>=t][-1]                # it comes in dots and goes in dots
        m=TITLE;b=max(1,round(b*u*1.0))
        if b>1:h,w=m.shape;m=cv2.resize(cv2.resize(m,(max(1,w//b),max(1,h//b)),interpolation=cv2.INTER_AREA),(w,h),interpolation=cv2.INTER_NEAREST)
        yb=np.arange(H,dtype=np.float32)/H;x*=(1-v*.50*ss(TY-.30,TY-.02,yb))[:,None,None].astype(np.float32)*(1-(1-np.array([.97,.86,1.],np.float32))*(v*ss(TY-.30,TY-.02,yb))[:,None,None].astype(np.float32));sh=cv2.GaussianBlur(TITLE,(0,0),16*u);h,w=sh.shape;x0=(W-w)//2;y0=int(TY*H-h/2);x[y0:y0+h,x0:x0+w]*=1-.45*(sh*v)[...,None];lay(x,m,TY,v*.95);lay(x,SUB,TY+.115,ss(6.79,7.4,T)*(1-ss(9.0,9.4,T))*.85)
    return x
TY=float(GRADE.get('title_y',.755))
SIGN=None
def picture(f):
    global SIGN
    T=f/FPS;im,k=load(f);raw=k['id'] in('m0','z1')
    if raw:x=im.astype(np.float32)/255;b=cv2.GaussianBlur(cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),6*u);x=x+cv2.resize(b,(W,H))*.55       # the glow of an old television
    else:
        x=grade(im,k)
        if .001<T-K['breath']<K['dive']-K['breath']:Y=x.mean(2,keepdims=True);e=ss(0,.35,T-K['breath'])*(1-ss(2.2,2.35,T-K['breath']))*.35;x=Y+(x-Y)*(1-e)     # the hush drains the colour
        x=crush(x,T)*VIG
    x=words(x,T);r=np.random.default_rng(f);g=cv2.resize(r.standard_normal((H//2,W//2)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    if not raw:x=x+g*(.009 if W>1200 else .006)*(1-.5*x.clip(0,1))
    fade=ss(0,.05,T)*(1-ss(162.55,162.9,T));y=(x.clip(0,1)*255*fade+.5).astype(np.uint8)
    if 155.8<T<160.0:
        import sign
        if SIGN is None:SIGN=sign.Sign(W,H,size=.040)
        q=round(W*GRADE.get('sign_x',.0)/2)*2;y=np.roll(SIGN.on(np.roll(y,q,1),T,156.75,159.75,GRADE.get('sign_y',.5)),-q,1)       # sign_x moves the name to the left by that part of the width
    if int(o['bars']):B=round(W*9/16/2)*2;p=(B-H)//2;y=cv2.copyMakeBorder(y,p,B-H-p,0,0,cv2.BORDER_CONSTANT)
    return y
if __name__=='__main__':
    if 'stills' in o:
        T=[float(t) for t in o['stills'].split(',')]
        for t in T:cv2.imwrite(f"{HERE}/out/finished_{t:06.2f}.jpg",picture(round(t*FPS))[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
        sys.exit()
    f0=round(float(o.get('from',0))*FPS);f1=min(C['shots'][-1]['f1'],round(float(o.get('to',1e4))*FPS));B=round(W*9/16/2)*2 if int(o['bars']) else H
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{B}','-r',str(FPS),'-i','-','-ss',str(f0/FPS),'-t',str((f1-f0)/FPS),'-i',SONG,'-c:v','libx264','-preset',o.get('preset','medium'),'-crf',str(o.get('crf',17)),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',dst],stdin=subprocess.PIPE)
    with Pool(int(o['workers'])) as P:
        for i,y in enumerate(P.imap(picture,range(f0,f1),chunksize=4)):
            p.stdin.write(y.tobytes())
            if i%240==0:print(i,'of',f1-f0,flush=True)
    p.stdin.close();p.wait();print('film',dst,os.path.getsize(dst)//1000,'kB')
