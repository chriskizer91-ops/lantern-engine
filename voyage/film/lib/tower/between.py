"""land plates of g2: the page draws every third one (out/plates/g2.land), this makes the two between by following every point from one to the next (turn of the lens first, then what is left).  python3 lib/tower/between.py  -> out/plates/g2.full"""
import sys,os,json,math,glob;H_=os.path.dirname(os.path.abspath(__file__));P=H_+'/../../out/plates/'
import numpy as np,cv2
C=json.load(open(H_+'/g2cam.json'));A0=121.24
def cam(f):
    u=(f/24-A0-C['t0'])/C['dt'];i=int(max(0,min(len(C['rows'])-2,math.floor(u))));a,b=np.array(C['rows'][i]),np.array(C['rows'][i+1]);return a+(b-a)*(u-i)
def K(f,W,H):
    _,_,_,ya,pi,ro,fv=cam(f);g=H/2/math.tan(math.radians(fv)/2);cy,sy,cp,sp,cr,sr=math.cos(ya),math.sin(ya),math.cos(pi),math.sin(pi),math.cos(ro),math.sin(ro)
    R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]]);return np.array([[g,0,W/2],[0,-g,H/2],[0,0,1]])@np.diag([1,1,-1]),R      # three.js: looks along -z
def turn(a,f,W,H):
    """3x3: picture a's points as they lie in picture f, if everything were infinitely far"""
    Ka,Ra=K(a,W,H);Kf,Rf=K(f,W,H);return Kf@Rf.T@Ra@np.linalg.inv(Ka)
def flow(x,y):d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);return d.calc(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),cv2.cvtColor(y,cv2.COLOR_BGR2GRAY),None)
def between(a,b,fa,fb,f):
    H,W=a.shape[:2];k=(f-fa)/(fb-fa);o=dict(flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);A=cv2.warpPerspective(a,turn(fa,f,W,H),(W,H),**o);B=cv2.warpPerspective(b,turn(fb,f,W,H),(W,H),**o)
    u=cv2.GaussianBlur(flow(A,B),(0,0),3);v=cv2.GaussianBlur(flow(B,A),(0,0),3);g=np.stack(np.meshgrid(np.arange(W),np.arange(H)),-1).astype(np.float32)
    ma=(g-k*u).astype(np.float32);mb=(g-(1-k)*v).astype(np.float32);x=cv2.remap(A,ma,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);y=cv2.remap(B,mb,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);return np.uint8(np.clip(x*(1-k)+y*k+.5,0,255))
if __name__=='__main__':
    os.makedirs(P+'g2.full',exist_ok=True);F=sorted(int(f[-9:-4]) for f in glob.glob(P+'g2.land/*.jpg'));F=[f for f in F if (f-2910)%3==0 or f==3031];I={f:cv2.imread(P+f'g2.land/{f:05d}.jpg') for f in F}
    for a,b in zip(F,F[1:]):
        for f in range(a,b+(b==F[-1])):
            x=I[a] if f==a else I[b] if f==b else between(I[a],I[b],a,b,f);cv2.imwrite(P+f'g2.full/{f:05d}.jpg',x,[1,96])
    print(len(glob.glob(P+'g2.full/*.jpg')),'plates')
