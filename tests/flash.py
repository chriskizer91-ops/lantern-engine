"""is it safe to look at? counts big changes of light in every second of a film.
   python3 tests/flash.py film.mp4       guideline: no more than 3 flashes in any one second, over a quarter of the picture"""
import sys,subprocess,numpy as np
W,H,G=64,36,(16,9)
def read(p,fps=30):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-an','-vf',f'scale={W}:{H}:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout;a=np.frombuffer(r,np.uint8).reshape(-1,H,W,3).astype(np.float32)/255;a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);return a
def flashes(x,step,dark):
    """turning points of one light curve that move by at least step"""
    o=[];hi=lo=x[0];d=0;t0=0
    for i,v in enumerate(x):
        if d>=0 and v>hi:hi=v
        if d<=0 and v<lo:lo=v
        if d>=0 and hi-v>=step and v<dark:o.append((i,-1));d=-1;lo=v
        elif d<=0 and v-lo>=step and lo<dark:o.append((i,1));d=1;hi=v
    return o
def speed(p):
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(',').split('/');return max(round(float(r[0])/float(r[1] if len(r)>1 else 1)),1) if r[0] else 30
def check(p,fps=None):
    fps=fps or speed(p);a=read(p);n=len(a);L=a@np.array([.2126,.7152,.0722]);red=np.maximum(a[...,0]-a[...,1]-a[...,2],0)*(a[...,0]/(a.sum(-1)+1e-6)>.8);bad=[];C=np.zeros((2,n))
    for q,(v,s,dk) in enumerate(((L,.10,.80),(red,.0625,9.))):
        E=np.zeros((n,H,W),np.int8)
        for y in range(H):
            for x in range(W):
                for i,_ in flashes(v[:,y,x],s,dk):E[i,y,x]=1
        for t in range(n):
            w=E[max(t-fps+1,0):t+1].sum(0)//2;C[q,t]=max((k for k in range(1,9) if (w>=k).mean()>=.25),default=0)
    return C
if __name__=='__main__':
    C=check(sys.argv[1]);t=np.arange(C.shape[1])/speed(sys.argv[1])
    for n,c in zip(('light','red'),C):print(f"{n:6s} most flashes in one second over a quarter of the picture: {int(c.max())}"+('' if c.max()<=3 else '   TOO MANY at '+', '.join(f'{int(v)//60}:{v%60:04.1f}' for v in sorted({round(q*2)/2 for q in t[c>3]})[:12])))
    sys.exit(int(C.max()>3))
