"""Pictures + sound -> the film.   python3 creek/finish.py out/creek/breath [--phone] [--dir pictures] [--every 1] [--part 20:27] [--out name.mp4]
The title, the breath of black at both ends, the credit, a little grain. The words are drawn here, so that changing them does not mean drawing the film again."""
import sys,os,json,subprocess,argparse
from multiprocessing import Pool
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=argparse.ArgumentParser();P.add_argument('dir');P.add_argument('--phone',action='store_true');P.add_argument('--part');P.add_argument('--every',type=int,default=1);P.add_argument('--sub',default='pictures');P.add_argument('--crf',type=int,default=17);P.add_argument('--out');P.add_argument('--stills',help='times, e.g. 5.5,120')
HERE=os.path.dirname(os.path.abspath(__file__));FPS=30;END=123.1;BLACK=118.62;W,H=1920,1080
F=lambda n,s:ImageFont.truetype(f'{HERE}/../data/fonts/{n}.ttf',int(s))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
# what is written, when: (text, font, size, spacing, height on the picture, from, fully there, starts to go, gone)
WORDS=[('BREATH OF THE SANDS','cg600',92,.26,.185,3.25,4.9,6.5,7.7),('the Philosopher King at the creek','cg500i',46,.05,.272,4.3,5.6,6.5,7.6),
       ('NOIZY STUDIO PRODUCTIONS','cg600',60,.26,.455,118.72,119.5,121.9,122.8),
       ('music  noiz     ·     voice  David','cg500i',36,.04,.545,119.2,120.0,121.8,122.7),
       ('words  Heraclitus, Marcus Aurelius, Thoreau, and the poems of What the Water Brings','cg500i',30,.03,.592,119.4,120.2,121.8,122.7)]
M={}
def word(i):
    if i in M:return M[i]
    t,f,s,sp,*_=WORDS[i];f=F(f,s);xs=[];x=0
    for c in t:xs.append(x);x+=f.getlength(c)+s*sp
    x-=s*sp;w=int(x)+200;im=Image.new('L',(w,int(s*2.2)));d=ImageDraw.Draw(im)
    for c,q in zip(t,xs):d.text((100+q,s*.5),c,font=f,fill=255)
    a=np.asarray(im,np.float32)/255;g=np.asarray(im.filter(ImageFilter.GaussianBlur(s*.16)),np.float32)/255;M[i]=(a,g);return M[i]
def words(a,T):
    for i,(t,f,s,sp,y,t0,t1,t2,t3) in enumerate(WORDS):
        k=ss(t0,t1,T)*(1-ss(t2,t3,T))
        if k<=.002:continue
        m,g=word(i);h,w=m.shape;x0=(W-w)//2;y0=int(H*y-h/2);c0=max(0,-x0);x0=max(0,x0);w=min(w-2*c0,W-x0);q=a[y0:y0+h,x0:x0+w];m=m[:,c0:c0+w,None];g=g[:,c0:c0+w,None]
        if T<100:q*=1-.50*k*np.clip(g*1.9,0,1)          # a breath of shade behind the letters, so they hold on a bright sky
        q+=(np.array([255,250,238],np.float32)-q)*(m*k*(.96 if s>50 else .86))
G={}
def setup(d,every):
    r=np.random.default_rng(5);g=r.normal(0,1,(H+256,W+256)).astype(np.float32);G.update(d=d,e=every,g=(g+np.roll(g,1,0)+np.roll(g,1,1)+np.roll(g,(1,1),(0,1)))/2)
def picture(i):
    T=i/FPS;b=1-ss(0,2.2,T)
    if T>=BLACK:a=np.zeros((H,W,3),np.float32)
    else:
        a=np.asarray(Image.open(f"{G['d']}/{i//G['e']*G['e'] if G['e']>1 else i:05d}.jpg").convert('RGB'),np.float32).copy()
        if b>0:a*=(1-b)**1.5
    r=np.random.default_rng(i);y,x=r.integers(0,256,2);l=a@np.array([.3,.6,.1],np.float32)
    words(a,T)
    if T<BLACK:a+=(G['g'][y:y+H,x:x+W]*(.25+.75*np.clip(l/70,0,1)*(1-l/330)))[...,None]
    return np.clip(a+.5,0,255).astype(np.uint8)
def raw(i):return picture(i).tobytes()
if __name__=='__main__':
    A=P.parse_args();d=f'{A.dir}/{A.sub}'
    if A.stills:
        setup(d,A.every)
        for t in A.stills.split(','):Image.fromarray(picture(round(float(t)*FPS))).save(f'{A.dir}/words {t}.jpg',quality=93)
        sys.exit()
    n0,n1=(round(float(x)*FPS) for x in A.part.split(':')) if A.part else (0,round(END*FPS))
    gone=[i for i in range(n0,min(n1,int(np.ceil(BLACK*FPS)))) if not os.path.exists(f'{d}/{i:05d}.jpg')] if A.every==1 else []
    if gone:sys.exit(f'{len(gone)} pictures are missing, the first is {gone[0]}')
    out=A.out or f'{A.dir}/Breath of the Sands.mp4'
    enc=['-c:v','libx264','-preset','medium' if A.every==1 else 'veryfast','-crf',str(A.crf),'-maxrate','28M','-bufsize','56M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60','-c:a','aac','-b:a','320k','-movflags','+faststart']
    f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(n0/FPS),'-t',str((n1-n0)/FPS),'-i',f'{A.dir}/sound.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv',*enc,out+'.new.mp4'],stdin=subprocess.PIPE)
    with Pool(max(2,os.cpu_count()-1),setup,(d,A.every)) as p:
        for k,b in enumerate(p.imap(raw,range(n0,n1),6)):
            f.stdin.write(b)
            if k%600==0:print(f'{k}/{n1-n0}',flush=True)
    f.stdin.close()
    if f.wait():sys.exit('the film did not come together')
    os.replace(out+'.new.mp4',out);print(out,round(os.path.getsize(out)/1e6,1),'MB')
    if A.phone:
        o=out.replace('.mp4',' (phone).mp4');subprocess.run(['ffmpeg','-v','error','-y','-i',out,'-vf','scale=1280:-2:flags=lanczos','-c:v','libx264','-preset','medium','-crf','23','-maxrate','5M','-bufsize','10M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',o],check=True);print(o,round(os.path.getsize(o)/1e6,1),'MB')
