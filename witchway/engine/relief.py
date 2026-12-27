"""paintings become surfaces: how high every dot stands (metres), which way it leans, how rough it is, and whether it glows
   the depth in the house paintings is read by Depth Anything V2 small (open source, Apache 2.0)"""
import os,numpy as np,cv2,game
from paths import B
R=os.path.join(B,'relief'); os.makedirs(R,exist_ok=True)
ss=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lum(a): return (a.astype(np.float32)@np.float32([.3,.55,.15]))/255.
def blur(a,s,wrap=False):
    """soften by s dots, quickly even when s is large"""
    k=max(1,int(s/3)); h,w=a.shape[:2]
    if wrap: m=int(min(s*3+8,h//2)); m-=m%k; a=np.pad(a,((m,m),(m,m))+((0,0),)*(a.ndim-2),'wrap')
    if k>1: b=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(max(a.shape[1]//k,2),max(a.shape[0]//k,2)),interpolation=cv2.INTER_AREA),(0,0),s/k),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)
    else: b=cv2.GaussianBlur(a,(0,0),s)
    return b[m:-m,m:-m] if wrap else b
def slopes(h,ppm,wrap):
    if wrap: gx=(np.roll(h,-1,1)-np.roll(h,1,1))*(.5*ppm); gy=(np.roll(h,-1,0)-np.roll(h,1,0))*(.5*ppm)
    else: gx=np.gradient(h,axis=1)*ppm; gy=np.gradient(h,axis=0)*ppm
    return gx,gy
def pack(gx,gy,rough,glow): f=lambda x: np.clip(x*255+.5,0,255).astype(np.uint8); return np.dstack([f(.50196-gx*.5),f(.50196-gy*.5),f(rough),f(glow)])
# wallpaper paintings: how many dots a metre, how high the stones stand, where the joints are dark
WALL=dict(path=(1760/3.3,.022,.035,.16),roof=(1728/2.4,.030,.018,.060),stone=(1728/2.6,.030,.03,.17),rock=(1024/1.7,.020,.02,.2),plank=(1024/1.,.004,.05,.35),bark=(1024/1.,.02,.02,.2),moss=(1536/2.4,.02,.02,.3),grass=(1536/2.7,.02,.02,.3))
def wallpaper(k):
    f=f'{R}/{k}'
    if os.path.exists(f+'_n.npy'): return np.load(f+'_n.npy'),np.load(f+'_h.npy')
    a=np.array(game.big(k)); ppm,H,lo,hi=WALL[k]; L=lum(a); s=ppm/533.
    J=ss(lo,hi,blur(L,1.5*s,1)); body=.35*blur(J,3*s,1)+.40*blur(J,8*s,1)+.25*blur(J,22*s,1); q=np.quantile(body,[.03,.97]); body=np.clip((body-q[0])/(q[1]-q[0]),0,1.1)
    det=np.clip(L-blur(L,7*s,1),-.05,.05)*.06; h=body*H+det
    hf=h-blur(h,.030*ppm/2,1)*.75; gx,gy=slopes(hf,ppm,1); rough=.5+.10*(1-ss(.2,.8,body))+np.clip(L-blur(L,20*s,1),-.1,.1)*.6
    n=pack(gx,gy,rough,ss(.0,1.,body)); np.save(f+'_n.npy',n); h2=cv2.resize(blur(h,1.2*s,1),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype(np.float16); np.save(f+'_h.npy',h2); return n,h2
# the house fronts on the big sheet: x0 x1 y0 y1 (in the game's own dots), and how deep they are in metres
FRONTS=dict(inn=(0,505,0,979,1.),door=(508,986,0,927,1.),chapel=(990,1711,0,811,1.),narrow=(989,1377,813,1584,1.),smith=(1381,1947,814,1519,1.),sign=(1381,1947,1520,2064,.8),window=(0,376,2193,2575,.8),lancet=(381,692,2193,2568,.8),forge=(697,1040,2193,2555,1.2),bell=(1289,1555,2068,2520,1.),tower=(1557,1945,2070,2482,.8),awning=(1050,1528,2522,2770,.5),fire=(1557,1984,2483,2757,1.6))
def depth(a):
    import onnxruntime as ort
    so=ort.SessionOptions(); so.intra_op_num_threads=4; S=ort.InferenceSession(B+'/enlarger/depth.onnx',so); h,w=a.shape[:2]; s=min(1.7,1500/max(h,w)); W,H=max(int(round(w*s/14)),10)*14,max(int(round(h*s/14)),10)*14
    q=((cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)/255.-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]; return cv2.resize(S.run(None,{'image':q})[0].squeeze(),(w,h),interpolation=cv2.INTER_CUBIC)
# the windows and lanterns painted on the big sheet, x0 y0 x1 y1 in the game's own dots
LIT=((200,285,297,447),(168,680,314,870),(668,243,782,402),(505,705,545,778),(803,690,864,808),(1265,200,1442,380),(1072,552,1134,660),(1528,548,1592,672),(1093,942,1190,1082),(1073,1247,1207,1408),(110,2242,222,2408),(510,2248,588,2505),(393,2260,432,2430),(722,2322,788,2440),(1668,2178,1768,2340),(1592,2510,1905,2658))
def glows(k,a,L,x0,y0):
    """which parts of a painting are lamplight"""
    r,g,b=[a[:,:,i].astype(np.float32)/255. for i in range(3)]; q=ss(.55,.85,r)*ss(.10 if k in('chapel','lancet') else .25,.55,g)*np.maximum(ss(.02,.14,r-b),ss(.62,.80,L)*ss(.70,.85,r))*ss(.30,.50,L)
    if k in('chapel','lancet'): q=np.maximum(q,ss(.55,.85,r)*ss(.15,.45,r-b)*(.45 if k=='chapel' else 1.))
    m=np.zeros_like(L)
    for i,j,i1,j1 in LIT: cv2.rectangle(m,((i-x0)*4,(j-y0)*4),((i1-x0)*4,(j1-y0)*4),1.,-1)
    return q*blur(m,4.)
def sheet():
    """-> colour (H W 4), leaning (H W 4), height in metres at half size"""
    f=R+('/sheet' if game.fine('sheet') else '/rough')
    if os.path.exists(f+'_n.npy'): return np.load(f+'_c.npy',mmap_mode='r'),np.load(f+'_n.npy',mmap_mode='r'),np.load(f+'_h.npy')
    small=game.picture('sheet'); al=small[:,:,3]; big=game.big('sheet'); A=game.bigalpha('sheet'); H,W=big.shape[:2]; ppm=128*4.; h_=np.zeros((H//2,W//2),np.float16); n=np.zeros((H,W,4),np.uint8); n[...]=(128,128,128,0)
    boxes=[(k,*v) for k,v in FRONTS.items()]; used=np.zeros(al.shape,bool)
    for k,x0,x1,y0,y1,_ in boxes: used[y0:y1,x0:x1]=1
    boxes+=[('rest%d'%y,0,al.shape[1],y,min(y+400,al.shape[0]),0.) for y in range(2560,al.shape[0],400)]
    for k,x0,x1,y0,y1,deep in boxes:
        s=np.s_[y0*4:y1*4,x0*4:x1*4]; a=np.array(big[s]); L=lum(a); m=A[s]/255.; h=np.zeros_like(L)
        if deep>0:
            d=depth(small[y0:y1,x0:x1,:3]); mk=(al[y0:y1,x0:x1]>100).astype(np.float32); sg=.20*(x1-x0); wide=blur(d*mk,sg)/(blur(mk,sg)+1e-3); d=(d-wide)*mk; d/=np.std(d[mk>0])+1e-6
            d=np.clip(d,-2.2,3.4); h=cv2.resize(np.where(d>0,.055*d,.075*d).astype(np.float32),(L.shape[1],L.shape[0]),interpolation=cv2.INTER_CUBIC)*deep
        glow=glows(k,a,L,x0,y0)
        soft=blur(L,2.); det=np.clip(soft-blur(L,16.),-.12,.12)*(1-ss(.0,.3,blur(glow,8.))); dark=ss(.10,.03,soft)*.008; h=h+det*.085-dark
        if deep==0: h=h+np.clip(blur(L,3.)-blur(L,30.),-.1,.1)*.15
        hf=h-blur(h,7.)*.85; gx,gy=slopes(hf,ppm,0); gx,gy=np.clip(gx,-1.2,1.2),np.clip(gy,-1.2,1.2)
        n0=pack(gx*.8,gy*.8,.5+np.clip(L-blur(L,30.),-.15,.15)*.5-.32*ss(.02,.4,glow),glow); hh=cv2.resize(blur(h*ss(.3,.7,m),1.5),((x1-x0)*2,(y1-y0)*2),interpolation=cv2.INTER_AREA)
        if deep>0: n[s]=n0; h_[y0*2:y1*2,x0*2:x1*2]=hh
        else: z=~used[y0:y1,x0:x1]; z4=np.repeat(np.repeat(z,4,0),4,1); n[s][z4]=n0[z4]; z2=np.repeat(np.repeat(z,2,0),2,1); h_[y0*2:y1*2,x0*2:x1*2][z2]=hh[z2]
        print(k,'height',np.round(np.quantile(hh,[.01,.5,.99]),3),flush=True)
    np.save(f+'_c.npy',np.dstack([big,A])); np.save(f+'_h.npy',h_); np.save(f+'_n.npy',n); return np.load(f+'_c.npy',mmap_mode='r'),n,h_
if __name__=='__main__':
    import sys
    for k in sys.argv[1:] or [*WALL,'sheet']: sheet() if k=='sheet' else wallpaper(k); print(k,flush=True)
