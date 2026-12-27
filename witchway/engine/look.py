"""what a film camera does to the light: blur of movement, soft distance, glow, sparks and flames, colour, grain, words"""
import numpy as np,cv2,math,os,functools
from PIL import Image,ImageDraw,ImageFont
from paths import HERE,TITLES
ss=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x,np.float32)-a)/(b-a),0,1))
f32=lambda a: np.asarray(a,np.float32)
def rays(c,W,H):
    """direction of every dot (not unit: one step ahead)"""
    x=(np.arange(W,dtype=np.float32)+.5)/W*2-1; y=1-(np.arange(H,dtype=np.float32)+.5)/H*2; k=c[12]; return x[None,:,None]*(k*W/H)*c[3:6]+y[:,None,None]*k*c[6:9]+c[9:12]
def project(c,P,W,H):
    """places -> x, y on the picture, and how far ahead"""
    q=f32(P)-c[:3]; z=q@c[9:12]; zz=np.where(z>1e-3,z,1e-3); k=c[12]; return ((q@c[3:6])/zz/(k*W/H)+1)*.5*W,(1-(q@c[6:9])/zz/k)*.5*H,z
def ahead(c,dist,W,H):
    """distance along the ray -> distance straight ahead"""
    r=rays(c,W,H); return dist/np.sqrt((r*r).sum(2))
def moveblur(img,dist,c0,c1,n=9,keep=None):
    """the camera moves from c0 to c1 while the shutter is open"""
    H,W=dist.shape; mid=(c0+c1)/2; r=rays(mid,W,H); d=np.minimum(dist,3000.)/np.sqrt((r*r).sum(2)); P=mid[:3]+r*d[...,None]; a=project(c0,P,W,H); b=project(c1,P,W,H); vx,vy=f32(b[0]-a[0]),f32(b[1]-a[1])
    if keep is not None: vx=vx*(1-keep); vy=vy*(1-keep)
    m=np.hypot(vx,vy)
    if np.percentile(m,99)<.8: return img
    k=np.minimum(1,W*.045/np.maximum(m,1e-3)); vx*=k; vy*=k; vx=cv2.blur(vx,(5,5)); vy=cv2.blur(vy,(5,5)); X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); o=np.zeros_like(img)
    for i in range(n): t=(i+.5)/n-.5; o+=cv2.remap(img,X+vx*t,Y+vy*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o/n
@functools.lru_cache(64)
def disc(r):
    n=int(math.ceil(r))+1; y,x=np.mgrid[-n:n+1,-n:n+1]; k=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32); k*=1+.22*(np.hypot(x,y)/max(r,1))**4; return k/k.sum()
def coc(z,focus,ap,H): return ap*H*(1/focus-1/np.maximum(z,.05))   # size of the soft disc in dots: >0 behind the sharp place, <0 in front of it
def edges(x):
    """stair-steps along outlines are drawn out along the outline itself; everything else is left alone"""
    H,W=x.shape[:2]; m=1+x.max(-1,keepdims=True); t=(x/m).astype(np.float32); L=np.sqrt(np.maximum(t@np.array([.3,.6,.1],np.float32),0)); L=cv2.GaussianBlur(L,(0,0),.7); gx,gy=cv2.Sobel(L,cv2.CV_32F,1,0,scale=.25),cv2.Sobel(L,cv2.CV_32F,0,1,scale=.25)
    a,b,c=[cv2.GaussianBlur(q,(0,0),1.6) for q in(gx*gx,gx*gy,gy*gy)]; d=np.sqrt((a-c)**2+4*b*b); th=.5*np.arctan2(2*b,a-c)+np.pi/2; k=np.clip((np.sqrt(a+c)-.010)/.030,0,1)*np.clip((d/(a+c+1e-7)-.45)/.35,0,1); u,v=np.cos(th).astype(np.float32),np.sin(th).astype(np.float32); X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); o=t*.24
    for r,w in((1.,.21),(2.1,.115),(3.2,.055)):
        for g in(-r,r): o=o+cv2.remap(t,X+u*g,Y+v*g,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*w
    t=t+(o-t)*k[...,None].astype(np.float32); return t/np.maximum(1-t.max(-1,keepdims=True),1e-3)
def soften(img,z,focus,ap,most=.016,far=1e9):
    """a wide-open lens: sharp at `focus` metres, soft before and behind it. ap about .004 (wide shots) to .03 (close)"""
    H,W=z.shape; c=np.clip(coc(np.minimum(z,far),focus,ap,H),-most*W,most*W); L=[0,1.3,2.6,4.6,7.5,11.5,17.,24.,33.]; L=[l for l in L if l<most*W*1.3]; hi=np.minimum(img,24.); back=np.maximum(c,0); front=np.maximum(-c,0); lv=[img]; 
    big=back.max()
    for r in L[1:]:
        if r/1.6>big: lv.append(lv[-1]); continue
        w=ss(r*.30,r*.75,back)+1e-3; w=w*(c>-.6)+1e-4; k=disc(r); s=2 if r>7 else 1
        if s==2: a=cv2.resize(hi*w[...,None],(W//2,H//2),interpolation=cv2.INTER_AREA); b=cv2.resize(w,(W//2,H//2),interpolation=cv2.INTER_AREA); k=disc(r/2); q=cv2.filter2D(a,-1,k,borderType=cv2.BORDER_REPLICATE)/cv2.filter2D(b,-1,k,borderType=cv2.BORDER_REPLICATE)[...,None]; q=cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR)
        else: q=cv2.filter2D(hi*w[...,None],-1,k,borderType=cv2.BORDER_REPLICATE)/cv2.filter2D(w,-1,k,borderType=cv2.BORDER_REPLICATE)[...,None]
        lv.append(q)
    if big>4: q=ss(3.,5.,back); b=cv2.GaussianBlur(q,(0,0),7.); back=back+(cv2.GaussianBlur(back*q,(0,0),7.)/np.maximum(b,1e-3)-back)*q   # inside a soft place the softness itself has no edges
    o=np.zeros_like(img)
    for i,r in enumerate(L):
        lo=L[i-1] if i else -1; up=L[i+1] if i+1<len(L) else 1e9; w=np.where(back<=r,np.clip((back-lo)/max(r-lo,1e-6),0,1),np.clip((up-back)/(up-r),0,1))
        if i==0: w=np.where(back<=0,1.,np.clip((L[1]-back)/L[1],0,1))
        if w.max()>0: o+=lv[i]*w[...,None].astype(np.float32)
    # things nearer than the sharp place: taken out (what is behind them is guessed from around their outline), made soft, and laid back on top
    if front.max()>1.1:
        # `rel` tells what counts as behind: whatever is clearly less near than its surroundings
        h2,w2=H//2,W//2; half=lambda a: cv2.resize(a,(w2,h2),interpolation=cv2.INTER_AREA); full=lambda a: cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR); wide=cv2.dilate(front.astype(np.float32),np.ones((5,5),np.uint8)); wn=cv2.GaussianBlur((ss(1.1,2.6,front)*ss(.55,.80,front/np.maximum(wide,1e-3))).astype(np.float32),(0,0),.7)   # a dot on the outline is half this, half that: it belongs to neither side
        h=half(wide); box=np.ones((25,25),np.uint8); lo_=cv2.erode(h,box); span=cv2.dilate(h,box)-lo_; rel=(h-lo_)/np.maximum(span,1e-3); step=ss(.8,1.8,span); wb=(1-ss(.25,.45,rel)).astype(np.float32); dim=lambda a: a/(1+a); q=dim(half(np.maximum(o,0).astype(np.float32)))*wb[...,None]; fill=np.zeros_like(q); left=np.ones_like(wb)
        for sg in(.8,2.,6.,18.,54.):
            z=max(1,int(sg/4)); g=lambda a: cv2.resize(cv2.GaussianBlur(cv2.resize(a,(max(w2//z,2),max(h2//z,2)),interpolation=cv2.INTER_AREA),(0,0),sg/z),(w2,h2),interpolation=cv2.INTER_LINEAR); b=g(wb); k=left*ss(.004,.05,b); fill+=(g(q)/np.maximum(b,1e-4)[...,None])*k[...,None]; left=left*(1-k)
        fill=np.minimum(fill/np.maximum(1-left,1e-3)[...,None],.97); fill=fill/(1-fill); k=(cv2.GaussianBlur(ss(1.3,2.8,wide).astype(np.float32),(0,0),.7)*full(((1-left)*step*ss(.35,.55,rel)).astype(np.float32)))[...,None]; o=o*(1-k)+full(fill)*k; A=np.zeros((H,W),np.float32); C=np.zeros_like(o); R=(1.2,3.,6.5,13.,24.); R=[r for r in R if r<=most*W*1.4]
        for i,r in enumerate(R):
            lo=R[i-1] if i else 0.; fr=np.minimum(wide,front*1.3); w=np.clip((fr-lo)/(r-lo),0,1) if i else np.ones_like(front); w=np.where(fr>r,np.clip((R[i+1]-fr)/(R[i+1]-r),0,1) if i+1<len(R) else 1.,w); w=(w*wn).astype(np.float32)
            if w.max()<=.01: continue
            if r<5: k=disc(r); a=cv2.filter2D(hi*w[...,None],-1,k,borderType=cv2.BORDER_REPLICATE); b=cv2.filter2D(w,-1,k,borderType=cv2.BORDER_REPLICATE)
            else: k=disc(r/2); a=full(cv2.filter2D(half(hi*w[...,None]),-1,k,borderType=cv2.BORDER_REPLICATE)); b=full(cv2.filter2D(half(w),-1,k,borderType=cv2.BORDER_REPLICATE))
            A+=b; C+=a
        al=np.clip(A,0,1)[...,None]; o=o*(1-al)+C/np.maximum(A,1e-4)[...,None]*al
    return edges(o)   # the outlines of sharp things against soft ones
def glow(x,k=.10,s=1.):
    """bright things bleed a little, wide and soft"""
    H,W=x.shape[:2]; b=np.minimum(x,30.); b=b*ss(.35,1.6,b.max(2))[...,None]; o=np.zeros_like(x); q=cv2.resize(b,(W//2,H//2),interpolation=cv2.INTER_AREA)
    for sg,g in((2.2,.40),(5,.26),(12,.18)): o+=g*cv2.resize(cv2.GaussianBlur(q,(0,0),sg*s),(W,H))
    q=cv2.resize(q,(W//8,H//8),interpolation=cv2.INTER_AREA)
    for sg,g in((8,.13),(20,.07)): o+=g*cv2.resize(cv2.GaussianBlur(q,(0,0),sg*s),(W,H),interpolation=cv2.INTER_CUBIC)
    return x+o*k*3
class Dots:
    """little lights in the air: sparks, dust, wisps, petals of light. All drawn as what a lens makes of them"""
    def __init__(s): s.L=[]
    def add(s,P,r,col,streak=None): P=np.atleast_2d(np.asarray(P,float)); n=len(P); s.L.append((P,np.broadcast_to(np.asarray(r,float),(n,)),np.broadcast_to(np.asarray(col,float),(n,3)),None if streak is None else np.broadcast_to(np.asarray(streak,float),(n,3))))
    def paint(s,img,c,z,focus,ap,most=.016):
        H,W=z.shape
        for P,r,col,st in s.L:
            x,y,d=project(c,P,W,H); ok=(d>.06)&(x>-60)&(x<W+60)&(y>-60)&(y<H+60); px=H/2/c[12]
            if st is not None: x2,y2,_=project(c,P+st,W,H)
            for i in np.where(ok)[0]:
                xi,yi=int(np.clip(x[i],0,W-1)),int(np.clip(y[i],0,H-1)); vis=np.clip((z[yi,xi]-d[i])/.05+1,0,1)
                if vis<=0: continue
                b=min(abs(coc(d[i],focus,ap,H)),most*W); R0=r[i]/d[i]*px; R=math.hypot(max(R0,.55),b); e=col[i]*(vis*max(R0,.02)**2/(R*R))
                if e.max()<1e-4: continue
                if st is not None and math.hypot(x2[i]-x[i],y2[i]-y[i])>1.5: line(img,x[i],y[i],x2[i],y2[i],max(R,.7),e); continue
                n=int(R*(2.6 if b<R0 else 1.15))+2; x0,x1,y0,y1=max(int(x[i])-n,0),min(int(x[i])+n+2,W),max(int(y[i])-n,0),min(int(y[i])+n+2,H)
                if x1<=x0 or y1<=y0: continue
                Y,X=np.mgrid[y0:y1,x0:x1]; q=np.hypot(X-x[i],Y-y[i])/R; g=np.exp(-q*q*1.6) if b<R0 or R<1.6 else np.clip((1-q)*R/max(1.4,R*.35)+.5,0,1)*(.75+.35*np.minimum(q,1)**3); img[y0:y1,x0:x1]+=(g[...,None]*e).astype(np.float32)
def line(img,x0,y0,x1,y1,r,e):
    H,W=img.shape[:2]; n=int(r*2.6)+2; a,b,c,d=max(int(min(x0,x1))-n,0),min(int(max(x0,x1))+n+2,W),max(int(min(y0,y1))-n,0),min(int(max(y0,y1))+n+2,H)
    if b<=a or d<=c: return
    Y,X=np.mgrid[c:d,a:b]; dx,dy=x1-x0,y1-y0; t=np.clip(((X-x0)*dx+(Y-y0)*dy)/(dx*dx+dy*dy),0,1); q=np.hypot(X-x0-dx*t,Y-y0-dy*t)/r; img[c:d,a:b]+=((np.exp(-q*q*1.6)*(.25+.75*t))[...,None]*e).astype(np.float32)
_N=None
def nz(u,v):
    global _N
    if _N is None: r=np.random.default_rng(4); f=np.fft.fft2(r.normal(0,1,(512,512))); q=np.hypot(*np.meshgrid(np.fft.fftfreq(512)*512,np.fft.fftfreq(512)*512)); _N=np.real(np.fft.ifft2(f*np.where((q>1.5)&(q<26),1/np.maximum(q,1)**1.7,0))).astype(np.float32); _N/=_N.std()
    return cv2.remap(_N,((u%1)*511).astype(np.float32),((v%1)*511).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def flame(img,c,z,p,size,t,col=((1.,.30,.05),(1.,.62,.20),(1.,.92,.70)),power=2.4,seed=0,focus=3.,ap=.01,sway=1.,foot=.35):
    """one living flame standing on p. size: its height in metres. foot: how bright it is where it stands. col: rim, body, heart"""
    H,W=z.shape; x,y,d=project(c,np.asarray(p,float)[None],W,H); x,y,d=float(x[0]),float(y[0]),float(d[0])
    if d<.08: return
    h=size/d*H/2/c[12]; b=min(abs(coc(d,focus,ap,H)),.016*W)
    if h<1.2 or x<-h*2 or x>W+h*2 or y<-h or y>H+2*h: return
    n=int(h*.55+b)+2; x0,x1,y0,y1=int(x)-n,int(x)+n+1,int(y-h*1.35-b)-2,int(y+h*.25+b)+2; X0,X1,Y0,Y1=max(x0,0),min(x1,W),max(y0,0),min(y1,H)
    if X1<=X0 or Y1<=Y0: return
    k=max(1,int(160/max(h,1))) if h<60 else 1; k=min(k,4); Y,X=np.mgrid[y0:y1:1/k,x0:x1:1/k].astype(np.float32); u=(X-x)/h; v=(y-Y)/h   # v: 0 at the wick, 1 at the tip
    up=np.clip(v,0,1.4); u=u+sway*(nz(v*.22-t*.55+seed*.37,np.full_like(v,.13+seed*.71))*.030*up**1.4+.020*math.sin(t*5.1+seed)*up*up); u=u+nz(u*.5+seed*.3,v*.45-t*.9)*.010*up
    ht=1.+.10*math.sin(t*7.3+seed*2)+.06*math.sin(t*12.7+seed); vv=np.clip((v+.10)/(ht+.10),0,1); w=.205*np.clip(vv/.24,0,1)**.55*(1-vv)**.72*(1+.35*(1-vv))+1e-4; q=np.abs(u)/w; ins=(v>-.10)&(v<ht); body=np.clip(1-q,0,1)*ins; rim=ss(0,.35,body); heart=ss(.30,.85,body)*ss(.95,.25,vv); base=ss(.02,.22,vv)
    a=(np.array(col[0],np.float32)*(rim*.55)[...,None]+np.array(col[1],np.float32)*(ss(.10,.65,body)*.9)[...,None]+np.array(col[2],np.float32)*(heart*1.3)[...,None])*(foot+(1-foot)*(base if foot else ss(.06,.42,vv)))[...,None]*power
    if k>1: a=cv2.resize(a,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    if b>1.: a=cv2.filter2D(a,-1,disc(b),borderType=cv2.BORDER_CONSTANT)
    a=a[:y1-y0,:x1-x0]; zz=z[Y0:Y1,X0:X1]; vis=cv2.GaussianBlur(np.clip((zz-d)/.04+1,0,1).astype(np.float32),(0,0),.8)[...,None]; img[Y0:Y1,X0:X1]+=(a[Y0-y0:Y1-y0,X0-x0:X1-x0]*vis).astype(np.float32)
def tone(x):
    x=np.maximum(x,0); a,b,c,d,e=2.51,.03,2.43,.59,.14; return np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1)
def grade(x,k=1.,sat=1.06,vig=.24,t=0.,seed=0,grain=.012,lift=(.0030,.0022,.0062),tint=(1.02,1.,1.0)):
    """light to picture: soft shoulder, deep blue in the shadows, dark corners, a little grain"""
    H,W=x.shape[:2]; X,Y=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32),np.linspace(-1,1,H,dtype=np.float32)); v=1-vig*ss(.45,1.45,np.sqrt(X*X+Y*Y*.75)); x=x*(k*v)[...,None]*f32(tint)+f32(lift); L=(x@f32([.2126,.7152,.0722]))[...,None]; x=np.maximum(L+(x-L)*sat,0)
    y=tone(x*.92); y=np.where(y<=.0031308,y*12.92,1.055*np.power(np.maximum(y,1e-9),1/2.4)-.055).astype(np.float32); r=np.random.default_rng(seed); g=r.normal(0,1,(H,W)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.62)*1.6; m=(y@f32([.25,.6,.15])); y=y+(g*grain*(1.15-m)*np.sqrt(np.clip(m*4,.08,1)))[...,None]; return np.clip(y,0,1)
def font(k,s): return ImageFont.truetype({'words':os.path.join(HERE,'..','data','fonts','cg600.ttf'),'logo':os.path.join(HERE,'build','fonts','jacquard24.ttf')}[k],int(s))
@functools.lru_cache(64)
def words(text,size,W,track=.02,kind='words'):
    """a line of lettering as a soft mask, centred: (mask, its middle)"""
    f=font(kind,size*4); adv=[]; x=0
    for a,ch in enumerate(text): adv.append(x); x+=f.getlength(text[a:a+2])-(f.getlength(text[a+1:a+2]) if a+1<len(text) else 0)+track*size*4
    im=Image.new('L',(int(x)+size*8,size*8),0); d=ImageDraw.Draw(im); [d.text((size*4+q,size*1.4),ch,font=f,fill=255) for q,ch in zip(adv,text)]; a=np.asarray(im,np.float32)/255; return cv2.resize(a,(a.shape[1]//4,a.shape[0]//4),interpolation=cv2.INTER_AREA)
def say(y,text,size,cx,cy,a=1.,col=(1.,.955,.86),shade=.55):
    """words on the finished picture, with a soft shadow so they read on a phone. cx, cy: 0..1"""
    if a<=0: return
    H,W=y.shape[:2]; m=words(text,int(size),W); h,w=m.shape; x0,y0=int(cx*W-w/2),int(cy*H-h/2); X0,X1,Y0,Y1=max(x0,0),min(x0+w,W),max(y0,0),min(y0+h,H); q=m[Y0-y0:Y1-y0,X0-x0:X1-x0]; sh=np.clip(cv2.GaussianBlur(m,(0,0),size*.10)*1.6+cv2.GaussianBlur(m,(0,0),size*.35)*1.3,0,1)[Y0-y0:Y1-y0,X0-x0:X1-x0]; r=y[Y0:Y1,X0:X1]; r*=(1-sh*shade*a)[...,None]; r+=(f32(col)-r)*(q*a)[...,None]
