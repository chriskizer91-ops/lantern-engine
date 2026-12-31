# mark the cut-outs that still carry a foreground star, a stripe or a hole
import numpy as np,cv2,os
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../data/web');z=dict(np.load(D+'/sprites.npz'));A=z['A'];n=128;yy,xx=np.mgrid[:n,:n]-63.5;R=np.hypot(xx,yy);sc=[]
for a,s in zip(A,z['size']):
    t=a.sum(-1);m=cv2.medianBlur((t/t.max()).astype(np.float32),5)*t.max();e=t-m;o=R>5;hi=(e*o).max()/np.percentile(t[R<8],50);lo=-(e*o).min()/np.percentile(t[R<8],50);c=a/np.maximum(a.sum(-1,keepdims=True),1e-12);w=t>.02*t.max();j=np.where(w)[0].size;col=np.abs(c-np.median(c[w],0)).max(-1);sc.append((hi,lo,(col[w]>.18).mean()))
sc=np.array(sc);ok=(sc[:,0]<1.0)&(sc[:,1]<.8)&(sc[:,2]<.03)|(z["ba"]<.36)&(sc[:,0]<2.2)&(sc[:,2]<.03);print(ok.sum(),'good of',len(ok));z['ok']=ok;np.savez(D+'/sprites.npz',**z)
def sheet(I,f):
    o=[]
    for a in I:q=np.arcsinh(a/np.percentile(a,99.2)*2.5)/np.arcsinh(16);o.append(np.clip(q*255,0,255).astype(np.uint8)[...,::-1])
    while len(o)%18:o.append(np.zeros((128,128,3),np.uint8))
    cv2.imwrite(D+'/ref/'+f,np.vstack([np.hstack(o[i:i+18]) for i in range(0,len(o),18)]))
sheet(A[ok],'sprites_ok.jpg');sheet(A[~ok],'sprites_no.jpg')
