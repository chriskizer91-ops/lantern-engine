"""look at a source in (angle, ln r) to trace its arms: light above, dust below"""
import sys,numpy as np,cv2
DD='/home/user/lantern-engine/one_drop/data/galaxies/';P='/home/user/lantern-engine/one_drop/data/galaxies/work/'
def polar(o,px=.010,W=1800,H=520,r0=1.,r1=None,span=540):
    n=o.shape[0];th=np.linspace(0,span,W);lr=np.linspace(np.log(r1),np.log(r0),H);T,L=np.meshgrid(np.radians(th),lr);r=np.exp(L)/px;return cv2.remap(o,(n/2-.5+r*np.cos(T)).astype(np.float32),(n/2-.5+r*np.sin(T)).astype(np.float32),cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT)
def show(n,r0=1.):
    o=np.nan_to_num(np.load(DD+f'pair_{n}.npy').astype(np.float32));r1=o.shape[0]/2*.01*1.2;out=[]
    for c in (o[...,:3],o[...,3:]):
        p=polar(cv2.GaussianBlur(c,(0,0),2),r0=r0,r1=r1);m=cv2.GaussianBlur(p.mean(-1),(0,0),50)[...,None];p=p/(m+.05*m.max());p=np.clip(p/3,0,1)**.55;I=(p*255).astype(np.uint8).copy()
        for a in range(0,541,30):x=int(a/540*1799);cv2.line(I,(x,0),(x,519),(110,110,110),1);cv2.putText(I,str(a),(x+2,12),0,.4,(255,255,0),1)
        for r in [1,1.5,2,3,4,5,6,7,8,10,12,14,17]:
            if r<r1:y=int((np.log(r1)-np.log(r))/(np.log(r1/r0))*519);cv2.line(I,(0,y),(1799,y),(110,110,110),1);cv2.putText(I,str(r),(2,y-2),0,.4,(0,255,255),1)
        out.append(I)
    cv2.putText(out[0],n,(900,40),0,1,(255,0,0),2);cv2.imwrite(P+f'pol_{n}.png',np.vstack(out)[...,::-1])
if __name__=='__main__':
    for a in sys.argv[1:]:show(a)
