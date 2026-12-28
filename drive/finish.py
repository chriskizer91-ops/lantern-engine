"""Pictures + song -> film.   python3 drive/finish.py out/apesanteur song.mp3 [--phone] [--part 0:20]
Reads show.json (written by render.js from the film's own K.WORDS): the title, the credit, the silences.
In a silence the black bars close in; on the drop they are open again.
--key 300 --crf 19 for calm films: a whole new picture every ten seconds, not every two, or the still ones give a faint tick each time."""
import sys,os,json,subprocess,argparse
from multiprocessing import Pool
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=argparse.ArgumentParser();P.add_argument('dir');P.add_argument('song');P.add_argument('--phone',action='store_true');P.add_argument('--part');P.add_argument('--crf',type=int,default=22);P.add_argument('--key',type=int,default=60);P.add_argument('--name')
HERE=os.path.dirname(os.path.abspath(__file__));FPS=30
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def face(weight,size):
    """a broad modern letter if this machine has one, else Lantern's own"""
    for n in (f'/usr/share/fonts/opentype/inter/InterDisplay-{weight}.otf',f'/usr/share/fonts/truetype/inter/InterDisplay-{weight}.ttf'):
        if os.path.exists(n):return ImageFont.truetype(n,size)
    return ImageFont.truetype(f'{HERE}/../data/fonts/cg600.ttf',int(size*1.25))
G={}
def setup(d,show,W,H):
    G.update(d=d,show=show,W=W,H=H);r=np.random.default_rng(5);g=r.normal(0,1,(H+256,W+256)).astype(np.float32);g=(g+np.roll(g,1,0)+np.roll(g,1,1)+np.roll(g,(1,1),(0,1)))/2;G['grain']=g
    G['letters']={}
def letters(key,text,weight,size,track):
    """every letter as its own small picture, so that each can float by itself"""
    if key in G['letters']:return G['letters'][key]
    f=face(weight,size);x=0;o=[];pad=size//3
    for c in text:
        w=f.getlength(c)
        if c!=' ':
            im=Image.new('L',(int(w)+2*pad,int(size*1.4)+2*pad));ImageDraw.Draw(im).text((pad,pad),c,font=f,fill=255);o.append((x+w/2,im))
        x+=w+size*track
    x-=size*track;G['letters'][key]=(x,[(c-x/2,im) for c,im in o]);return G['letters'][key]
def put(a,im,cx,cy,k,turn=0,col=(1,1,1)):
    """light on the picture: letter im, middle at cx,cy (to a fraction of a dot), strength k"""
    w,h=im.size;x0=int(np.floor(cx-w/2));y0=int(np.floor(cy-h/2));fx=cx-w/2-x0;fy=cy-h/2-y0;c,s=np.cos(turn),np.sin(turn);mx,my=w/2,h/2
    m=np.asarray(im.transform((w+1,h+1),Image.AFFINE,(c,s,mx-c*(mx+fx)-s*(my+fy),-s,c,my+s*(mx+fx)-c*(my+fy)),Image.BICUBIC),np.float32)/255*k
    H,W=a.shape[:2];X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+w+1),min(H,y0+h+1)
    if X1<=X0 or Y1<=Y0:return
    m=m[Y0-y0:Y1-y0,X0-x0:X1-x0,None];a[Y0:Y1,X0:X1]+=(np.array(col,np.float32)*246-a[Y0:Y1,X0:X1])*m
def words(a,T):
    W,H=G['W'],G['H'];S=G['show'];q=S.get('title')
    if q and q['a']-.1<T<q['out']:
        w,L=letters('t',q['text'],'Black',int(H*.140),.42);n=len(L);k0=min(1,W*.80/w)
        for i,(x,im) in enumerate(L):
            u=ss(q['a']+.025*i,q['a']+.025*i+.28,T);s=T-q['a'];go=max(0,T-q['b']-.035*((i*7)%n));fade=1-ss(q['b']+.55,q['out']-.05,T)
            y=H*q.get('y',.80)+(1-u)*H*.05+H*.0055*np.sin(s*1.9+i*2.3)-H*.55*go*go;put(a,im,W/2+x*k0+go*(x/w)*W*.10,y,u*fade,.010*np.sin(s*1.3+i*1.7)*u+go*.25*np.sin(i*2.1))
    q=S.get('credit')
    if q and q['a']-.5<T:
        w,L=letters('c',q['text'],'SemiBold',int(H*.041),.40);k=ss(q['a'],q['a']+.7,T)*(1-ss(q['b']-.6,q['b'],T))
        d=ss(q['a']-.5,q['a']+.8,T)*(1-ss(q['b'],q['b']+.6,T))*q.get('dim',1);a[:]=255*np.clip(a/255,0,1)**(1+1.1*d)*(1-.14*d)      # the light goes down as the name comes up, shadows first, so the sun keeps its colour
        for x,im in L:put(a,im,W/2+x*(1+.02*(T-q['a'])),H*q.get('y',.5),k*.92)
def lines(a,T):
    """quiet words: S['lines']=[{text,y,size,track,a,b,in,out,col,k,serif}]. The letters light up one after the other, slowly, and go together"""
    W,H=G['W'],G['H']
    for n,q in enumerate(G['show'].get('lines',[])):
        if not q['a']<T<q['b']:continue
        key='l%d'%n
        if key not in G['letters']:
            f=ImageFont.truetype(f"{HERE}/../data/fonts/{q.get('font','cg600')}.ttf",int(H*q['size']));x=0;o=[];pad=int(H*q['size']*.5)
            for c in q['text']:
                w=f.getlength(c)
                if c!=' ':
                    im=Image.new('L',(int(w)+2*pad,int(H*q['size']*1.4)+2*pad));ImageDraw.Draw(im).text((pad,pad),c,font=f,fill=255);o.append((x+w/2,im))
                x+=w+H*q['size']*q.get('track',.3)
            x-=H*q['size']*q.get('track',.3);G['letters'][key]=(x,[(c-x/2,im) for c,im in o])
        w,L=G['letters'][key];m=len(L);i,o=q.get('in',1.6),q.get('out',1.6);gone=1-ss(q['b']-o,q['b'],T)
        if q.get('calm'):                                      # stars go out softly behind small words, or they read as accents on the letters
            s=H*q['size'];x0,x1,y0,y1=(int(max(0,v)) for v in(W/2-w/2-3*s,W/2+w/2+3*s,H*q['y']-1.6*s,H*q['y']+1.6*s));c=a[y0:y1,x0:x1];d=np.asarray(Image.fromarray(np.clip(c,0,255).astype(np.uint8)).filter(ImageFilter.MedianFilter(11)).filter(ImageFilter.GaussianBlur(3)),np.float32)
            Y,X=np.mgrid[0:y1-y0,0:x1-x0].astype(np.float32);e=np.clip(np.minimum(np.minimum(X,x1-x0-1-X)/(2*s),np.minimum(Y,y1-y0-1-Y)/(.8*s)),0,1);e=e*e*(3-2*e)*ss(q['a']-.8,q['a']+i,T)*gone*q['calm'];hot=np.maximum(c-d,0).max(2);c-=(np.maximum(c-d,0)*(e*np.clip(hot/14,0,1))[...,None])
        for j,(x,im) in enumerate(L):
            d=q.get('sweep',.9)*j/max(1,m-1);u=ss(q['a']+d,q['a']+d+i,T)
            if u*gone>.002:put(a,im,W/2+x*(1+q.get('grow',.004)*(T-q['a'])),H*q['y'],u*gone*q.get('k',.94),col=q.get('col',(1,.965,.90)))
def bars(T):
    for a,b in G['show'].get('silences',[]):
        if a-.05<T<b+.3:return ss(a-.05,min(a+1.1,b-.15),T)*(1-ss(b-.10,b+.02,T))
    return 0
def light(f):
    return ((np.asarray(Image.open(f).convert('RGB').reduce(4),np.float32)/255)**2.2).mean()
def joins(d,show):
    """a long scene is drawn in pieces, each with an eye that got used to the light by itself, up to 1 % brighter or darker than the piece before.
    eye.txt tells where: there the new piece begins exactly as bright as the old one ended, and finds its own light within two seconds"""
    eye={};out={}
    try:
        for l in open(f'{d}/../eye.txt'):
            k,v=l.split();eye[k]=float(v)
    except (OSError,ValueError):return out
    for q in show.get('shots',[]):
        a,c=(int(np.ceil(x*FPS-1e-6)) for x in q[1:3]);N=[(str(i),f'{d}/{i:05d}.jpg') for i in range(a,c)]+[('t%d'%i,f'{d}/../tails/{i:05d}.jpg') for i in range(c,c+round((q[3] if len(q)>3 else 0)*FPS))]
        e=[eye.get(k,0) for k,_ in N]
        if len(N)<8 or min(e)<=0:continue
        j=np.abs(np.diff(np.log(e)))
        for n in range(2,len(N)-2):
            if j[n-1]<.0025 or j[n-1]<4*np.median(j[max(0,n-9):n+8]):continue
            L=[light(N[n+k][1]) for k in (-2,-1,0,1)];g=L[1]/L[2]*((L[1]/L[0]*L[3]/L[2])**.5)
            if abs(g-1)<.0005 or abs(g-1)>.08:continue
            print(f'join in {q[0]} at {N[n][0]}: {100*(1/g-1):+.2f} % light, smoothed',flush=True)
            for k in range(n,min(len(N),n+60)):out[N[k][0]]=out.get(N[k][0],1)*(1+(g-1)*(1-ss(0,60,k-n)))
    return out
def pic(i,tail=False):
    a=np.asarray(Image.open(f"{G['d']}/../tails/{i:05d}.jpg" if tail else f"{G['d']}/{i:05d}.jpg").convert('RGB'),np.float32);g=G['show'].get('_joins',{}).get(('t' if tail else '')+str(i),1);return a.copy() if g==1 else a*g**(1/2.2)
def one(i):
    T=i/FPS;a=pic(i);H,W=a.shape[:2];S=G['show']
    for q in S.get('shots',[]):                                # one scene melts into the next, as light: the old one's last pictures lie in 'tails'
        n0=int(np.ceil(q[2]*FPS-1e-6));m=round((q[3] if len(q)>3 else 0)*FPS)
        if n0<=i<n0+m:
            k=ss(-.5,m-.5,i-n0);o=pic(i,True);a=((a/255)**2.2*k+(o/255)**2.2*(1-k))**(1/2.2)*255
    z=ss(S.get('start',0),S.get('start',0)+S.get('open',0),T) if S.get('open') else 1
    if S.get('close'):z*=1-ss(S['end']-S['close'],S['end']-.1,T)
    if z<1:a*=z**.8
    r=np.random.default_rng(i);y,x=r.integers(0,256,2);l=a@np.array([.3,.6,.1],np.float32);a+=(G['grain'][y:y+H,x:x+W]*(.6+1.0*np.clip(l/70,0,1)*(1-l/330)))[...,None]
    words(a,T);lines(a,T);b=bars(T)*H*G['show'].get('bar',.115)
    if b>.01:
        n=int(b);a[:n]=0;a[H-n:]=0;a[n]*=1-(b-n);a[H-1-n]*=1-(b-n)
    return np.clip(a+.5,0,255).astype(np.uint8).tobytes()
if __name__=='__main__':
    A=P.parse_args();show=json.load(open(f'{A.dir}/show.json'));d=f'{A.dir}/pictures';W,H=Image.open(f"{d}/{(round(float(A.part.split(':')[0])*FPS) if A.part else int(np.ceil(show.get('start',0)*FPS-1e-6))):05d}.jpg").size;n0,n1=int(np.ceil(show.get('start',0)*FPS-1e-6)),int(np.ceil(show['end']*FPS-1e-6)) if 'start' in show else round(show['end']*FPS)
    if A.part:n0,n1=(round(float(x)*FPS) for x in A.part.split(':'))
    gone=[i for i in range(n0,n1) if not os.path.exists(f'{d}/{i:05d}.jpg')]
    gone+=[i for q in show.get('shots',[]) for i in range(int(np.ceil(q[2]*FPS-1e-6)),int(np.ceil(q[2]*FPS-1e-6))+round((q[3] if len(q)>3 else 0)*FPS)) if n0<=i<n1 and not os.path.exists(f'{A.dir}/tails/{i:05d}.jpg')]
    if gone:sys.exit(f'{len(gone)} pictures are missing, the first is {gone[0]}')
    show['_joins']=joins(d,show)
    name=A.name or show['name']+(f" ({A.part.replace(':','-')})" if A.part else '');out=f'{A.dir}/{name}.mp4';wav=f'{A.dir}/song.wav'
    if not os.path.exists(wav):subprocess.run(['ffmpeg','-v','error','-y','-i',A.song,'-ar','48000','-ac','2',wav],check=True)
    x=['-c:v','libx264','-preset','medium','-crf',str(A.crf),'-maxrate','14M','-bufsize','28M','-tune','film','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g',str(A.key),'-c:a','aac','-b:a','256k','-movflags','+faststart']
    f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(n0/FPS),'-t',str((n1-n0)/FPS),'-i',wav,'-map','0:v','-map','1:a','-af',f'afade=t=in:d=0.05,afade=t=out:st={max(0,(n1-n0)/FPS-.4)}:d=0.4' if n0 or n1<round(show['end']*FPS) else f'afade=t=out:st={(n1-n0)/FPS-.25}:d=0.25','-vf','scale=out_color_matrix=bt709:out_range=tv',*x,out+'.new.mp4'],stdin=subprocess.PIPE)
    with Pool(os.cpu_count(),setup,(d,show,W,H)) as p:
        q=[];i=n0      # at most 48 finished pictures wait for the film: each is 5 MB, and the workers are quicker than ffmpeg
        for k in range(n1-n0):
            while i<n1 and len(q)<48:q.append(p.apply_async(one,(i,)));i+=1
            f.stdin.write(q.pop(0).get())
            if k%300==0:print(f'{k}/{n1-n0}',flush=True)
    f.stdin.close()
    if f.wait():sys.exit('the film did not come together')
    os.replace(out+'.new.mp4',out);print(out,round(os.path.getsize(out)/1e6,1),'MB')
    if A.phone:
        o=out.replace('.mp4',' (phone).mp4');subprocess.run(['ffmpeg','-v','error','-y','-i',out,'-vf','scale=1280:-2:flags=lanczos','-c:v','libx264','-preset','medium','-crf','23' if A.key>60 else '25','-maxrate','4M','-bufsize','8M','-aq-mode','3','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',o],check=True);print(o,round(os.path.getsize(o)/1e6,1),'MB')
