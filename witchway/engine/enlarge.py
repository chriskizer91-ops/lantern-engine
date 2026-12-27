"""makes the game's own paintings four times larger, sharp instead of blurry (Real-ESRGAN x4plus, open source, on the processor)
    python3 enlarge.py            about 20 minutes, once. What is finished is kept."""
import os,sys,time,numpy as np,cv2,ncnn
import game
from paths import B
M=os.path.join(B,'enlarger','realesrgan-x4plus')
def net():
    n=ncnn.Net(); n.opt.num_threads=4; n.opt.use_vulkan_compute=False; n.load_param(M+'.param'); n.load_model(M+'.bin'); return n
def run(n,a):
    k=np.ascontiguousarray(a.transpose(2,0,1).astype(np.float32)); e=n.create_extractor(); e.input('data',ncnn.Mat(k).clone())   # k has to stay alive until it is copied, or the first corner fills with rubbish
    return np.array(e.extract('output')[1]).transpose(1,2,0)
def enlarge(n,a,wrap,use=None,T=192,O=14):
    """a: h w 3, 0..255. wrap: it repeats like wallpaper. use: where there is anything painted at all"""
    h,w=a.shape[:2]; p=np.pad(a,((O,O),(O,O),(0,0)),'wrap' if wrap else 'reflect')/255.; out=np.zeros((h*4,w*4,3),np.uint8); q=0
    for y in range(0,h,T):
        for x in range(0,w,T):
            y1,x1=min(y+T,h),min(x+T,w)
            if use is not None and not use[y:y1,x:x1].any(): continue
            o=run(n,p[y:y1+2*O,x:x1+2*O]); out[y*4:y1*4,x*4:x1*4]=np.clip(o[O*4:O*4+(y1-y)*4,O*4:O*4+(x1-x)*4]*255+.5,0,255); q+=1
    return out,q
def fill(rgb,al,n=24):
    """paint spreads out past the edge of a cut-out, so its edge does not go grey when it grows"""
    a=rgb.astype(np.float32); m=(al>90).astype(np.float32); o=a*m[...,None]; k=m.copy()
    for _ in range(n):
        s=cv2.blur(o,(3,3)); t=cv2.blur(k,(3,3)); new=(k==0)&(t>0); o[new]=s[new]/t[new][:,None]; k[new]=1
    return np.where(k[...,None]>0,o,a)
JOBS=[('path',1),('roof',1),('stone',1),('rock',1),('moss',1),('grass',1),('bark',1),('plank',1),('sheet',0),('atlas',0)]
if __name__=='__main__':
    n=net(); os.makedirs(f'{B}/big',exist_ok=True)
    for k,wrap in JOBS:
        f=f'{B}/big/{k}.npy'
        if os.path.exists(f): continue
        a=game.picture(k); t=time.time(); al=a[:,:,3] if a.shape[2]==4 else None; rgb=a[:,:,:3]
        if al is not None:
            use=al>10
            if k=='atlas':   # only what is not rebuilt as real shapes
                r=game.village()['atl']['r']; keep=np.zeros(al.shape,bool)
                for q in r:
                    if q.startswith(('g_','angel')): x,y,w,h=r[q]; keep[y:y+h,x:x+w]=1
                use&=keep
            rgb=fill(rgb,al)
        else: use=None
        o,q=enlarge(n,rgb,wrap,use); np.save(f+'.tmp.npy',o); os.replace(f+'.tmp.npy',f); print(k,o.shape,q,'tiles',round(time.time()-t),'s',flush=True)
        if al is not None: np.save(f'{B}/big/{k}_a.npy',np.clip(cv2.GaussianBlur(cv2.resize(al,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC),(0,0),2.2).astype(np.float32),0,255).astype(np.uint8))
