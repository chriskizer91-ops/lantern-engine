"""the moving storyboard: still pictures with slow moves, the narrator's words and the song. a sketch, not the film.   python3 sketch.py out.mp4 [a b]"""
import sys,os,math,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/937269759220/scratchpad';W,H,FPS=1280,720,24
FT='/home/user/chriskizer91-ops/digital-studio-/terror/fonts/cg600.ttf'
sys.path.insert(0,'/home/user/chriskizer91-ops/digital-studio-/terror/engine')
P=f'{S}/sketch/pic/';HO=f'{S}/hollow/pics/';AE=f'{S}/aether/pic/'
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(max((x-a)/(b-a),0.),1.))
_c={}
def img(f):
    if f not in _c:
        g=cv2.imread(f);assert g is not None,f;h,w=g.shape[:2];r=W/H
        if w/h>r:x=int((w-h*r)/2);g=g[:,x:x+int(h*r)]
        _c[f]=g
    return _c[f]
def view(f,z,cx=.5,cy=.5):
    """a window into the picture: z how far in, cx cy where"""
    g=img(f);h,w=g.shape[:2];ww=w/z;hh=ww*H/W;x=min(max(cx*w-ww/2,0),w-ww);y=min(max(cy*h-hh/2,0),h-hh);k=W/ww;M=np.float32([[k,0,-x*k],[0,k,-y*k]]);return cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
mix=lambda a,b,k:cv2.addWeighted(a,1-k,b,k,0) if 0<k<1 else (a if k<=0 else b)
# number, from, to, picture(s), zoom from/to, centre from/to
def shot(T):
    u=lambda a,b:(T-a)/(b-a)
    def mv(f,a,b,z0,z1,c0=(.5,.5),c1=None):c1=c1 or c0;k=u(a,b);return view(f,z0*(z1/z0)**k,c0[0]+(c1[0]-c0[0])*k,c0[1]+(c1[1]-c0[1])*k)
    if T<10.7:return 1,mv(AE+'f1_36000.jpg',0,10.7,1.0,1.14,(.5,.5),(.46,.54))
    if T<16.4:
        k=ss(13.6,16.6,T);a=view(AE+'f2_9000.jpg',1.02+.05*u(10.7,14.1)+3.2*k**2.2,.5+.06*k,.5);b=view(AE+'f3_3000.jpg',1.0+.5*u(15.7,18.7)**2,.42,.5);return 2,mix(a,b,ss(15.6,16.4,T))
    if T<18.7:
        g=view(AE+'f3_3000.jpg',1.0+.5*u(15.7,18.7)**2+3*ss(16.6,18.7,T)**2,.42,.52);k=ss(17.6,18.6,T);return 3,cv2.convertScaleAbs(cv2.addWeighted(g,1-k,np.full_like(g,232),k,0))
    if T<22.3:
        a=mv(HO+'02a_through_leaves_12m.jpg',18.7,21.4,1.0,1.9,(.5,.5),(.52,.52));b=mv(HO+'02b_above_3m.jpg',20.4,22.3,1.0,1.25,(.5,.4),(.5,.33));k=ss(18.7,19.4,T);g=mix(a,b,ss(20.6,21.3,T));return 4,mix(np.full_like(g,232),g,k)
    if T<30.:return 5,mv(S+'/quality/hero.jpg',22.3,30,1.0,1.16,(.5,.5),(.45,.60))
    if T<37.:return 6,lids(mv(HO+'03a_fish_through_water.jpg',30,37,1.04,1.22,(.5,.5),(.55,.62)),T,30.,37.)
    if T<44.3:
        sh=max(bl(T,40.2),bl(T,44.25));g=mv(P+('from_fish_shut.png' if sh>.5 else 'from_fish.png'),37,44.3,1.0,1.18,(.5,.45),(.5,.40));return 7,g
    if T<48.2:
        a=mv(HO+'03b_beside_a_fish.jpg',44.3,48.2,1.0,1.07);b=mv(P+'creek_empty.png',44.3,48.2,1.0,1.07);g=mix(a,b,ss(45.9,46.4,T));k=.45*math.exp(-((T-45.8)/.55)**2);return 8,cv2.convertScaleAbs(g,alpha=1-k)
    if T<52.4:return 9,mv(P+'tipback.png',48.2,52.4,1.0,1.12,(.5,.5),(.55,.45))
    if T<60.4:return 10,mv(P+'moth.png',52.4,60.4,1.0,1.42,(.5,.5),(.52,.45))
    if T<64.5:return 11,mv(P+'toadstools.png',60.4,64.5,1.12,1.12,(.55,.55),(.46,.5))
    if T<67.6:return 12,lids(mv(HO+'03d_gills_from_below.jpg',64.5,67.6,1.0,1.15,(.5,.5),(.42,.4)),T,64.5,99)
    if T<70.6:return 13,mv(HO+'03h_web_and_spider.jpg',67.6,70.6,1.0,1.10,(.45,.5))
    if T<74.6:return 14,mv(P+'tree.png',70.6,74.6,1.25,1.0,(.5,.8),(.5,.5))
    if T<79.4:return 15,lids(mv(HO+'03c_fungus_macro.jpg',74.6,79.4,1.0,1.22,(.4,.5),(.55,.42)),T,74.6,99)
    if T<83.4:return 16,mv(HO+'04c_from_the_fungus.jpg',79.4,83.4,1.0,1.10,(.5,.4))
    if T<87.8:
        a,b,c=[mv(P+f'pov_{n}.png',83.4,87.8,1.0,1.12,(.5,.5)) for n in('shadow','half','lit')];return 17,mix(mix(a,b,ss(84.9,86.3,T)),c,ss(86.1,87.7,T))
    if T<93.:return 18,mv(P+'peak_a.png',87.8,93,1.16,1.0,(.45,.6),(.5,.5))
    if T<101.:
        a=mv(P+'dust.png',93,98,1.0,1.18,(.5,.5),(.7,.5));b=mv(P+'peak_b.png',96.4,101,1.0,1.10,(.5,.5),(.45,.6));return 19,mix(a,b,ss(96.6,98.2,T))
    if T<107.9:return 20,mv(P+'beside.png',101,107.9,1.0,1.14,(.5,.5),(.42,.45))
    if T<112.:return 21,mv(P+'fish_asleep.png',107.9,112,1.0,1.08,(.5,.5),(.55,.55))
    k=ss(115.9,117.0,T);g=mix(mv(P+'night_open.png',112,120,1.12,1.0,(.45,.6),(.5,.5)),mv(P+'night_shut.png',112,120,1.12,1.0,(.45,.6),(.5,.5)),k);return 22,cv2.convertScaleAbs(g,alpha=1-.75*ss(118.2,120,T))
def bl(T,t):return 1. if abs(T-t)<.13 else 0.
_r=np.random.default_rng(4);_f=cv2.GaussianBlur(_r.random((1,W)).astype(np.float32),(0,0),2.2).ravel();_f=(_f-_f.min())/(np.ptp(_f))
def lids(g,T,a,b):
    """his furry eyelids: open at a, close at b"""
    k=max(1-ss(a,a+.45,T),ss(b-.35,b,T))
    if k<=0:return g
    x=np.linspace(-1,1,W);bow=.30*x*x;m=(H*.62*k*(1+0*x)+H*bow*k*.55)+_f*46*k;Y=np.arange(H)[:,None];top=1/(1+np.exp((Y-m[None])/3.5));bot=1/(1+np.exp((H-Y-m[None]*.92)/3.5));q=1-np.maximum(top,bot);return (g*q[...,None]).astype(np.uint8)
WORDS=[(4.0,8.8,'Aethermoor. 166 islands.\nWe are looking for one stream.'),(19.5,22.2,'Honeysuckle Hollow. Early morning.'),(24.4,28.6,'This animal is not in any field guide.'),(30.7,34.3,'Known habits: one. He looks.'),(37.2,39.95,'Shiners have no eyelids. He cannot win.'),(53.4,58.0,'A grown moon moth never eats.\nIt lives about a week.'),(74.9,79.3,'One big bracket can drop\nthirty billion spores a day.'),(80.2,83.2,'He cannot see a single one.'),(94.3,99.2,'This goes on day and night,\nwhether anyone looks or not.'),(102.0,106.6,'Known habits: two.\nHe moves out of the way.'),(108.2,111.9,'The shiners are asleep now,\nwith their eyes open.'),(117.0,121.,'NOIZY STUDIO PRODUCTIONS')]
def card(t,size=50,sp=0):
    F=ImageFont.truetype(FT,size);im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);L=t.split('\n');lh=int(size*1.16);y=H-64-lh*len(L)
    for l in L:
        w=d.textlength(l,font=F)+sp*(len(l)-1);x=(W-w)/2
        if sp:
            for ch in l:d.text((x,y),ch,font=F,fill=255);x+=d.textlength(ch,font=F)+sp
        else:d.text((x,y),l,font=F,fill=255)
        y+=lh
    a=np.asarray(im).astype(np.float32)/255;s=np.clip(cv2.GaussianBlur(a,(0,0),9)*2.0+cv2.GaussianBlur(a,(0,0),2.5)*.9,0,.80);return a[...,None],s[...,None]
CARDS=[(a,b,*card(t,36 if t.startswith('NOIZY') else 56,5 if t.startswith('NOIZY') else 0)) for a,b,t in WORDS]
NF=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default(26)
def number(g,n):
    im=Image.fromarray(g);d=ImageDraw.Draw(im);d.text((26,16),str(n),font=NF,fill=(0,0,0),stroke_width=3,stroke_fill=(0,0,0));d.text((26,16),str(n),font=NF,fill=(235,235,235));return np.asarray(im)
def frame(T,num=True):
    n,g=shot(T);g=g.astype(np.float32)*ss(0,1.2,T)
    for a,b,A,Sh in CARDS:
        if a<=T<b:k=ss(a,a+.35,T)*(1-ss(b-.35,b,T));g=g*(1-Sh*k);g=g*(1-A*k)+A*k*np.float32([225,238,246])
    g=np.clip(g,0,255).astype(np.uint8);return n,(number(g,n) if num else g)
if __name__=='__main__':
    out=sys.argv[1];a,b=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,120)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(round(a*FPS),round(b*FPS)):p.stdin.write(frame(i/FPS)[1].tobytes())
    p.stdin.close();p.wait()
