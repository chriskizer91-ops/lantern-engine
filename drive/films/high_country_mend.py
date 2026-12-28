"""The last touches of HIGH COUNTRY, on finished pictures, in five minutes instead of drawing scenes again.
   python3 drive/films/high_country_mend.py out/high_country        writes out/high_country_m, then finish.py runs on that folder
The drawn pictures stay as they are: what is not touched is a hard link, what is touched is a new file.
Every part says what was wrong. calm(...) is of use anywhere: a small still patch that sparkles is averaged over its neighbours, moving along with the picture."""
import os,sys,shutil,numpy as np,cv2
from PIL import Image
from multiprocessing import Pool
A=(sys.argv[1] if len(sys.argv)>1 else 'out/high_country').rstrip('/');B=A+'_m/';A+='/'
cv2.setNumThreads(1)
def base():
    for d in('pictures','tails'):
        os.makedirs(B+d,exist_ok=True)
        for f in os.listdir(A+d):
            if f.endswith('.jpg') and not os.path.exists(B+d+'/'+f):os.link(A+d+'/'+f,B+d+'/'+f)
    for f in('show.json','eye.txt'):shutil.copy(A+f,B+f)
# scene -> (first, cut, last+1): pictures from cut on lie in tails
def where(n,cut,root=A):return root+('pictures' if n<cut else 'tails')+'/%05d.jpg'%n
def read(n,cut,root=B):return np.asarray(Image.open(where(n,cut,root)).convert('RGB'))
def write(n,cut,a):
    p=where(n,cut,B);Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8)).save(p+'.new',format='JPEG',quality=96,subsampling=0);os.replace(p+'.new',p)
def soft(box,edge,shape=(864,1920)):
    """1 inside the box, falling softly to 0 at its rim over `edge` dots"""
    x0,y0,x1,y1=box;Y,X=np.mgrid[0:shape[0],0:shape[1]].astype(np.float32);d=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y))/edge
    if y1>=shape[0]:d=np.minimum(np.minimum(X-x0,x1-X),Y-y0)/edge
    t=np.clip(d,0,1);return (t*t*(3-2*t))[...,None]
gray=lambda a:cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
F={}
def load(a,b,cut):
    for n in range(a,b+1):
        if n not in F:F[n]=read(n,cut,A)
def grid(M,x0,y0,w,h):
    """where a point of the box in picture n lies in picture m"""
    X,Y=np.meshgrid(np.arange(x0,x0+w,dtype=np.float32),np.arange(y0,y0+h,dtype=np.float32));q=M[0,0]*X+M[0,1]*Y+M[0,2],M[1,0]*X+M[1,1]*Y+M[1,2];z=M[2,0]*X+M[2,1]*Y+M[2,2]
    return (q[0]/z).astype(np.float32),(q[1]/z).astype(np.float32)
# ---- ring: the puddles in the ruts (they snapped to a new shape every few pictures) ----
RCUT,R0,R1=3145,2950,3177
KP=np.array([[2940,1313,715],[2960,1242,672],[2980,1186,616],[2990,1167,585],[3010,1130,513],[3040,1115,403],[3063,1126,325],[3080,1148,270],[3100,1184,216],[3120,1235,176],[3140,1293,144],[3170,1390,133],[3180,1424,130]],float)
pos=lambda n:np.array([np.interp(n,KP[:,0],KP[:,1]),np.interp(n,KP[:,0],KP[:,2])])
def ringone(n):
    k=14;src=F[n];g0=gray(src);Y,X=np.mgrid[0:864,0:1920].astype(np.float32);far=np.full((864,1920),1e9,np.float32)
    for m in range(max(R0,n-k-1),min(R1,n+k+1)+1,2):
        p=pos(m)
        for q in((0,0),(75,-25),(140,-50)):far=np.minimum(far,np.hypot(X-p[0]-q[0],Y-p[1]-q[1]))
    free=np.clip((far-118)/60,0,1);free=(free*free*(3-2*free))[...,None];o=src.astype(np.float32)
    mk=np.zeros_like(g0);mk[20:850,420:1900]=255;mk[far<150]=0
    pt=cv2.goodFeaturesToTrack(g0,700,.004,7,mask=mk);H={}
    for m in range(max(R0,n-k),min(R1,n+k)+1):
        if m==n:H[m]=np.eye(3);continue
        q,s,_=cv2.calcOpticalFlowPyrLK(g0,gray(F[m]),pt,None,winSize=(21,21));ok=s[:,0]==1;H[m],_=cv2.findHomography(pt[ok],q[ok],cv2.RANSAC,.6)
    for box in((1225,640,1640,815),(430,52,1760,222)):
        x0,y0,x1,y1=box;w,h=x1-x0,y1-y0;s=np.zeros((h,w,3),np.float32);t=0
        for m,M in H.items():
            c=1+np.cos(np.pi*(m-n)/(k+1));gx,gy=grid(M,x0,y0,w,h);s+=c*cv2.remap(F[m],gx,gy,cv2.INTER_CUBIC).astype(np.float32);t+=c
        mm=(soft(box,38)*free)[y0:y1,x0:x1];o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-mm)+s/t*mm
    write(n,RCUT,o);return n
def ring():
    load(R0,R1,RCUT)
    with Pool(4) as p:p.map(ringone,range(R0+6,R1+1),chunksize=6)
# ---- answer: the light on the far dune was a small square ----
def answer():
    cut=484;x,y=560.8,146.8;b=16;X0,Y0=int(x)-24,int(y)-24;Y,X=np.mgrid[Y0:Y0+48,X0:X0+48].astype(np.float32);r=np.hypot(X-x,Y-y);E={}
    N=range(335,571);P={}
    for n in N:
        a=read(n,cut,A).astype(np.float32);p=a[Y0:Y0+48,X0:X0+48].copy();rim=(np.maximum(abs(X-x),abs(Y-y))>10)&(np.maximum(abs(X-x),abs(Y-y))<20)
        G=np.stack([np.ones_like(X),X-x,Y-y,(X-x)*(Y-y),(Y-y)**2],2);bg=np.stack([(G@np.linalg.lstsq(G[rim],p[...,c][rim],rcond=None)[0]) for c in range(3)],2)
        P[n]=(a,p,bg);E[n]=max(0,float((p-bg)[r<9].sum()))
    e=np.array([E[n] for n in N]);k=np.hanning(15);e=np.convolve(np.pad(e,7,mode='edge'),k/k.sum(),'valid');e=np.clip(e/np.percentile(e,80),0,1.05);print('light',[round(float(v),2) for v in e[::12]])
    glow=230*np.exp(-r**2/2/1.75**2)+66*np.exp(-r**2/2/4.2**2)+20*np.exp(-r**2/2/9.5**2);col=np.array([1,.87,.66]);hole=np.clip((13-r)/3,0,1)[...,None]
    for i,n in enumerate(N):
        a,p,bg=P[n];v=e[i];q=p*(1-hole)+bg*hole
        if v<.004:continue
        q=q+(glow*(v**.8))[...,None]*col*(1-q/300);a[Y0:Y0+48,X0:X0+48]=q;write(n,cut,a)
# ---- calm(…): a small still patch is averaged over its neighbours, moving along with the picture ----
def calmone(q):
    n,a,b,cut,box,edge,k,blur,feat=q;x0,y0,x1,y1=box;w,h=x1-x0,y1-y0;g0=gray(F[n]);o=F[n].astype(np.float32);s=np.zeros((h,w,3),np.float32);t=0
    mk=np.zeros_like(g0);fx0,fy0,fx1,fy1=feat;mk[fy0:fy1,fx0:fx1]=255;pt=cv2.goodFeaturesToTrack(g0,250,.01,5,mask=mk)
    for m in range(max(a,n-k),min(b,n+k)+1):
        if m==n:d=np.zeros(2)
        else:
            z,st,_=cv2.calcOpticalFlowPyrLK(g0,gray(F[m]),pt,None,winSize=(21,21));d=np.median((z-pt)[st[:,0]==1].reshape(-1,2),0)
        c=1+np.cos(np.pi*(m-n)/(k+1));s+=c*cv2.warpAffine(F[m],np.float32([[1,0,x0+d[0]],[0,1,y0+d[1]]]),(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);t+=c
    s/=t
    if blur:s=cv2.GaussianBlur(s,(0,0),sigmaX=blur[0],sigmaY=blur[1])
    mm=soft(box,edge)[y0:y1,x0:x1];o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-mm)+s*mm;write(n,cut,o)
def calm(a,b,cut,box,edge,k,blur,feat):
    F.clear();load(a,b,cut)
    with Pool(4) as p:p.map(calmone,[(n,a,b,cut,box,edge,k,blur,feat) for n in range(a,b+1)],chunksize=6)
peat=lambda:calm(1653,1860,1828,(244,592,520,790),26,6,(.8,2.2),(280,520,520,600))
mirror=lambda:calm(2706,2914,2882,(1022,668,1148,712),12,4,None,(560,440,1400,600))
# ---- grip: a few clods hang in the air from one picture to the next at the join 3250 ----
def rowfill(a,x0,x1,y0,y1,f=5):
    """each line between x0 and x1 is drawn new from what stands left and right of it"""
    y0,y1=max(0,int(y0)),min(864,int(y1));x0,x1=int(x0),min(1919,int(x1));L=a[y0:y1,x0-4:x0].mean(1);R_=a[y0:y1,x1-3:x1+1].mean(1);L=cv2.GaussianBlur(L,(1,3),0);R_=cv2.GaussianBlur(R_,(1,3),0)
    t=np.linspace(0,1,x1-x0,dtype=np.float32)[None,:,None];n=L[:,None]*(1-t)+R_[:,None]*t;X=np.arange(x1-x0);w=np.clip(np.minimum(X+1,x1-x0-X)/f,0,1)[None,:,None]
    v=np.arange(y1-y0);u=np.clip(np.minimum(v+1,y1-y0-v)/f,0,1)[:,None,None];w=w*u;a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-w)+n*w
STONE=8
def grip():
    for n in range(3250,3266):
        a=read(n,3321,A).astype(np.float32);i=n-3250
        x=1868+3.35*i;rowfill(a,x-17,x+17,352,485)
        x=709+2.4*i;y=556+.02*i+.47*i*i
        if y<640:rowfill(a,x-11,x+20,y-20,y+13)
        x=1395+4*i;y=510+7*i+.37*i*i
        if i<STONE:rowfill(a,max(1380,x-27),x+27,y-15,y+14)
        write(n,3321,a)
# ---- rise: the mirror light on the truck switches on at 3756, and the body hops 1.7 dots at the join 3777 ----
def rise():
    cut=3848;Y0,Y1,X0,X1=230,680,530,1400;lin=lambda p:(p.astype(np.float32)/255)**2.2;N=range(3732,3881);G={n:read(n,cut,A) for n in N};crop=lambda n:G[n][Y0:Y1,X0:X1];w,h=X1-X0,Y1-Y0
    gr=lambda p:cv2.GaussianBlur(gray(p),(0,0),1.5);I=np.eye(2,3,dtype=np.float32)
    def body(poly,edge):
        m=np.zeros((h,w),np.float32);cv2.fillPoly(m,[np.array(poly)-[X0,Y0]],1);return cv2.GaussianBlur(m,(0,0),edge)
    tr=body([[575,365],[760,318],[925,262],[1110,232],[1270,268],[1300,520],[1260,640],[880,665],[590,640],[565,470]],1);tm=(tr>.5).astype(np.uint8)
    reg=lambda a,b:cv2.findTransformECC(gr(a),gr(b),I.copy(),cv2.MOTION_AFFINE,(3,60,1e-6),tm,5)[1]
    S3=lambda m:np.vstack([m,[0,0,1]]).astype(np.float64);wp=lambda p,m:cv2.warpAffine(p,m[:2].astype(np.float32),(w,h),flags=1|16,borderMode=1)
    # light
    Rf=crop(3756);post=sum(wp(lin(crop(n)),reg(Rf,crop(n))) for n in(3756,3757))/2;pre=sum(wp(lin(crop(n)),reg(Rf,crop(n))) for n in(3753,3754))/2
    D=np.stack([cv2.medianBlur((post-pre)[...,c],5) for c in range(3)],2);D*=body([[580,360],[770,310],[930,264],[1100,250],[1262,270],[1290,560],[1240,625],[600,640],[568,450]],4)[...,None]
    W={3756:np.eye(3)}
    for rng in(range(3757,3782),range(3755,3731,-1)):
        M=np.eye(3);p=Rf
        for n in rng:M=S3(reg(p,crop(n)))@M;W[n]=M;p=crop(n)
    # hop: what the truck does from 3776 to 3777 beyond what it did before and after
    J={n:S3(reg(crop(n),crop(n+1))) for n in range(3771,3783)};mean=np.mean([J[n] for n in J if n!=3776],0);E=J[3776]@np.linalg.inv(mean)          # E: smooth place -> hopped place
    for q in((700,350),(1000,300),(1200,280),(1200,500),(1010,560),(620,440)):
        v=np.array([q[0]-X0,q[1]-Y0,1.]);print(q,'hop',(E@v-v)[:2].round(2),'usual',(mean@v-v)[:2].round(2))
    mv=body([[575,365],[760,310],[925,250],[1110,215],[1290,250],[1330,520],[1290,650],[880,680],[590,660],[550,470]],22);Xg,Yg=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));T=S3(I)
    dx=(E[0,0]-1)*Xg+E[0,1]*Yg+E[0,2];dy=E[1,0]*Xg+(E[1,1]-1)*Yg+E[1,2];ss=lambda t:float(np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)))
    for n in N:
        a=G[n].astype(np.float32);c=a[Y0:Y1,X0:X1].copy()
        if n>=3777:
            k=1-ss((n-3777)/66)
            if k>0:c=cv2.remap(c,Xg+dx.astype(np.float32)*mv*k,Yg+dy.astype(np.float32)*mv*k,cv2.INTER_CUBIC,borderMode=1)
        if n<3782:
            g=ss((n-3732)/49)-(1 if n>=3756 else .22 if n==3755 else 0);M=W[n] if n<3777 else np.linalg.inv(E)@W[n]
            d=cv2.warpAffine(D,M[:2].astype(np.float32),(w,h),flags=1,borderMode=1);c=np.clip((np.clip(c,0,255)/255)**2.2+d*g,0,1)**(1/2.2)*255
        e=soft((X0,Y0,X1,Y1),8)[Y0:Y1,X0:X1];a[Y0:Y1,X0:X1]=a[Y0:Y1,X0:X1]*(1-e)+c*e;write(n,cut,a)
if __name__=='__main__':
    base()
    for f in(answer,peat,mirror,ring,grip,rise):print(f.__name__ if f.__name__!='<lambda>' else 'calm patch',flush=True);f()
