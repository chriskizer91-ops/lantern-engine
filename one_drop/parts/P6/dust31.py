"""Andromeda's dust laid flat anew, from the WISE and unWISE pictures alone (NASA; 12 and 3.4 thousandths of a millimetre). the older map also used a Herschel picture whose permission is not clear for a film that earns money: nothing of it is in here.
   the 12 µm light shows where dust is AND how strongly it is lit; g(R) takes the lighting out with a few round numbers. fine threads below the sharpness of WISE are invented.
   python3 dust31.py → data/parts/P6/m31_dust.npy (4000 x 4000, same places as data/galaxies/m31_maps.npy)"""
import os,sys,math;HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');sys.path[:0]=[p for p in(HERE,ONE,ONE+'/scenes/galaxies') if p not in sys.path];KEEP=ONE+'/data/parts/P6/'
import numpy as np,cv2
import m31_maps as M;from lg import INC;from milkyway import noise
OUT=KEEP+'m31_dust.npy'
def threads(X,Y,seed=60,k=.12):
    """thin crooked threads drawn out along the arms, 0…1"""
    R=np.hypot(X,Y);t=np.arctan2(Y,X);l=np.log(np.maximum(R,.3));o=0.
    for i,(a,b,w) in enumerate(((.055,.34,.8),(.026,.15,.62),(.013,.07,.45))):
        q=np.random.default_rng(seed+i).normal(0,1,(1024,1024)).astype(np.float32);q=cv2.GaussianBlur(np.pad(q,16,'wrap'),(0,0),2.2)[16:-16,16:-16];q/=q.std();n=0.
        for j in(0,1):
            th=(t+np.pi*j+np.pi)%(2*np.pi)+j*20;c=np.abs(np.sin(t/2)) if j else np.abs(np.cos(t/2));u=((l-k*th)/a*5.2)%1024;v=((th+k*l)/b*5.2)%1024;n=n+c*cv2.remap(np.pad(q,((0,2),(0,2)),'wrap'),v.astype(np.float32),u.astype(np.float32),cv2.INTER_LINEAR)
        o=np.maximum(o,w*np.exp(-np.abs(n)/.20))
    return o.astype(np.float32)
def sheet():
    """the 12 µm picture on the sky: stars in front taken out, starlight taken out"""
    w3,wf=M.sky('CDS/P/allWISE/W3');w1,_=M.sky('CDS/P/unWISE/W1');h,w=w3.shape;yy,xx=np.mgrid[:h,:w].astype(np.float32);x0,y0=[float(q) for q in wf.all_world2pix(10.6847,41.2687,0)];pc=3.9*3600/4680*3.7815e-3;u=(xx-x0)*pc;v=(yy-y0)*pc;R=np.hypot(u,v/np.cos(np.radians(INC)));rs=np.hypot(u,v)
    w3=np.nan_to_num(w3);w3=np.maximum(w3-np.percentile(w3[(R>23)&(R<30)],40),0);w1=np.maximum(np.nan_to_num(w1)-8,0)
    m=cv2.medianBlur(w3.astype(np.float32),5);m=cv2.GaussianBlur(m,(0,0),10);n=np.maximum(cv2.GaussianBlur(np.abs(w3-m),(0,0),10),1e-9);s=cv2.dilate(((w3-m)>7.*n).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))*(R>2.);s|=cv2.dilate(((w1>2500)&(R>6)).astype(np.uint8),np.ones((9,9)));s=s.astype(np.uint8)
    for rd,dd,r in((10.6743,40.8652,.55),(10.092,41.685,1.6)):x,y=wf.all_world2pix(rd,dd,0);cv2.circle(s,(int(x),int(y)),int(r/pc),1,-1)        # M32, NGC 205
    w3=np.maximum(w3-.0042*w1,0);return cv2.inpaint((np.clip(w3/160,0,1)*65535).astype(np.uint16),s,5,cv2.INPAINT_TELEA).astype(np.float32)/65535*160,wf,R,rs
def build(p=1.05,c=(5.,.7,.25,3.),fine=1.,th=.40,ped=.60):
    w3,wf,R,rs=sheet();U=1+c[0]*np.exp(-rs/c[1])+c[2]*np.exp(-R/c[3]);w=w3/U
    # an even glow lies under the arms (thin dust lit by old stars): most of it is taken away, ring by ring, so that lanes and gaps separate
    st=.35;k=np.minimum((R/st).astype(int),99);q=np.array([np.percentile(cv2.GaussianBlur(w,(0,0),2)[(k==i)][::3],22) if (k==i).sum()>60 else np.nan for i in range(100)]);g=np.isfinite(q);q=np.interp(np.arange(100),np.arange(100)[g],q[g]);q=np.convolve(np.pad(q,2,'edge'),np.ones(5)/5,'valid');base=np.interp(R/st-.5,np.arange(100),q).astype(np.float32)
    hi=np.maximum(w-ped*base,0);soft=cv2.GaussianBlur(hi,(0,0),1.1);D=(soft+.8*np.maximum(hi-cv2.GaussianBlur(hi,(0,0),2.4),-.6*soft))+.20*base;D=np.maximum(D,0)**p
    F=np.nan_to_num(M.flat(D.astype(np.float32),wf));N=M.N;t=(np.arange(N)+.5-N/2)*M.PX;X,Y=np.meshgrid(t.astype(np.float32),t.astype(np.float32));r=np.hypot(X,Y);F=np.maximum(F-np.median(F[(r>20)&(r<23)]),0)
    f=threads(X,Y);g=noise(N,1.6,70)*.35+noise(N,4,71)*.5+noise(N,9,72)*.45;o=F*np.exp(fine*(.34*g-.06))*(1-th*.35+th*f*1.5);return (o/np.percentile(o[r<16],99)).astype(np.float32),X,Y
if __name__=='__main__':
    import time;t=time.time();o,X,Y=build();np.save(OUT+f'.{os.getpid()}.npy',o);os.replace(OUT+f'.{os.getpid()}.npy',OUT);print(time.time()-t,'s',np.percentile(o,(50,90,99,99.9)));P='/tmp/claude-0/s/325160146313/scratchpad/P6/';a=np.load(M.DD+'m31_maps.npy',mmap_mode='r')[...,1];g=lambda a:(np.clip(cv2.resize(np.asarray(a),(1000,1000),interpolation=cv2.INTER_AREA)/np.percentile(a,99.),0,1)**.6*255).astype(np.uint8);cv2.imwrite(P+'dust.png',np.hstack([g(a),g(o)]))
