"""the same Milky Way, painted again 8 times as fine, only where the film looks.  build/sky4k.npy, 16384 x 4096"""
import re,os,ctypes as ct,numpy as np,cv2,subprocess,time,math
from where import *;S=E_+'/sky/';os.makedirs(BUILD,exist_ok=True);os.chdir(BUILD);t0=time.time()
m=open(S+'milky.c').read();a="void milky(float*o,float*sd,int W,int H,const float*par){";assert a in m
m=m.replace(a,"void milky_part(float*o,int W,int H,int x0,int x1,int y0,int y1,const float*par){float*sd=0;");h="for(int j=0;j<H;j++)for(int i=0;i<W;i++){";i=m.index(h);m=m[:i]+"for(int j=y0;j<y1;j++)for(int i=x0;i<x1;i++){"+m[i+len(h):];m=m.replace("float*q=o+((size_t)j*W+i)*3;","float*q=o+((size_t)(j-y0)*(x1-x0)+(i-x0))*3;",1)
c=open(S+'clouds.c').read();assert '#include "milky.c"' in c
os.makedirs('sky4k',exist_ok=True)
for n in('air.c','galaxy.c','range.c'):open('sky4k/'+n,'w').write(open(S+n).read())
open('sky4k/milky.c','w').write(m);open('sky4k/clouds.c','w').write(c);subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-w','-o','sky4k/m.so','sky4k/clouds.c','-lm','-lmvec'])
C=ct.CDLL('./sky4k/m.so');P=lambda a:a.ctypes.data_as(ct.c_void_p);C.noise_make();C.milky_part.argtypes=[ct.c_void_p]+[ct.c_int]*6+[ct.c_void_p]
rgb=lambda *a:np.array(a,np.float32);par=rgb(np.pi+np.radians(50.),np.radians(10.5),np.radians(52.));W,H=16384,4096;W0,H0=8192,1024
b=np.memmap('skies/stars.bin',np.float16,'r',shape=(H0,W0,4));lo=np.asarray(b,np.float32)
def grade(o):l=(o@rgb(.25,.6,.15))[...,None];o=np.maximum(l+(o-l)*1.9,0);return o*(l/(l+.012))**.85*1.75
o=np.lib.format.open_memmap('sky4k.tmp.npy','w+',np.float32,(H,W,3));
# where the film looks: straight ahead is azimuth -90; the picture's x = azimuth/2pi + .889
az0,az1=-90-78,-90+78;x0,x1=[int(((a/360+.889)%1)*W)//64*64 for a in(az0,az1)];print('columns',x0,x1,flush=True)
el=lambda y,h:((y+.5)/h)**2*np.pi/2
rng=[(x0,x1)] if x1>x0 else [(x0,W),(0,x1)];fit=[];B=128;keep={}
for y0 in range(0,H,B):
    y1=y0+B;ya=max(y0//4-3,0);yb=min(y1//4+3,H0)
    full=np.empty((B,W,3),np.float32);Y=((np.arange(y0,y1)+.5)/4-.5).astype(np.float32);
    # the old picture, laid out finer
    pad=np.concatenate([lo[ya:yb,-4:],lo[ya:yb],lo[ya:yb,:4]],1);mx=np.broadcast_to(((np.arange(W)+.5)/2-.5+4).astype(np.float32)[None],(B,W));my=np.broadcast_to(np.clip(Y-ya,0,yb-ya-1).astype(np.float32)[:,None],(B,W));up=np.concatenate([cv2.remap(pad[:,k:k+8192],mx[:,q:q+8192]-k,my[:,q:q+8192],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for q,k in((0,0),(8192,0))],1);T=up[...,3:];full[:]=up[...,:3]
    if np.degrees(el(y0,H))<72:
        for a,e in rng:
            g=np.empty((B,e-a,3),np.float32);C.milky_part(P(g),W,H,a,e,y0,y1,P(par));s=np.sin(el(np.arange(y0,y1),H))[:,None,None];g=grade(g*.052)*np.exp(-.105/(s+.040))*np.exp(-rgb(0,.012,.042)/(s+.035))
            keep[(y0,a)]=g.astype(np.float16);keep[(y0,a,'T')]=T[:,a:e].astype(np.float16)
    o[y0:y1]=np.maximum(full,0);print(y0,round(time.time()-t0),end=' ',flush=True)
# what is finer than the old picture could hold
for a,e in rng:
    ys=sorted(k[0] for k in keep if len(k)==2 and k[1]==a);g=np.concatenate([keep[(y,a)] for y in ys]).astype(np.float32);T=np.concatenate([keep[(y,a,'T')] for y in ys]).astype(np.float32);h,w=g.shape[:2];small=cv2.resize(g,(w//2,h//4),interpolation=cv2.INTER_AREA)
    # how strong it stands in the old picture
    A=lo[ys[0]//4:ys[0]//4+h//4,a//2:e//2,:3];t=lo[ys[0]//4:ys[0]//4+h//4,a//2:e//2,3:];hp=lambda x:cv2.GaussianBlur(x,(0,0),2)-cv2.GaussianBlur(x,(0,0),8);m_=hp(small*t);n_=hp(A);K=np.array([(m_[...,k]*n_[...,k]).sum()/(m_[...,k]**2).sum() for k in range(3)]);r=[np.corrcoef(m_[...,k].ravel()[::7],n_[...,k].ravel()[::7])[0,1] for k in range(3)];print('\nstrength',K,'likeness',np.round(r,3),flush=True)
    d=g-cv2.resize(small,(w,h),interpolation=cv2.INTER_CUBIC);f=np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1])/400.,1)[None,:,None];o[ys[0]:ys[0]+h,a:e]=np.maximum(o[ys[0]:ys[0]+h,a:e]+d*T*K.astype(np.float32)*f*1.0,0)
o.flush();del o;os.replace('sky4k.tmp.npy','sky4k.npy');print('done',round(time.time()-t0))
