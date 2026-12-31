"""which places the sun reaches (a map of the ground from above, 5 cm a point) and what stands in its way.  python3 sunlit.py x y z …"""
import numpy as np,sys,cv2;import place as P0
s=np.load('/home/user/lantern-engine/one_drop/data/woods/'+__import__('os').environ.get('SUNF','sun.npz'));D=s['d'];E=s['e'];X=float(s['X'])
def vis(P):
    P=np.asarray(P,float);o=[];h=[]
    for m in range(len(D)):
        q=P-E[m,:3];u=q@E[m,3:6];v=q@E[m,6:9];d=q@E[m,9:12];dh,dw=D[m].shape;i=np.clip((dh/2-v/X*dw).astype(int),0,dh-1);j=np.clip((dw/2+u/X*dw).astype(int),0,dw-1);f=D[m][i,j];o.append(d<f+.04);h.append(d-f)
    return np.mean(o,0),np.array(h)
if __name__=='__main__':
    a=list(map(float,sys.argv[1:]))
    for k in range(0,len(a),3):p=np.array(a[k:k+3]);v,h=vis(p[None]);b=h[:,0];print(p,'lit',v[0],'first thing in the way is',b.round(2),'m before it, at',(p+P0.SUN*b.max()).round(2))
    x=np.arange(-9,9,.05);y=np.arange(-6,20,.05);XX,YY=np.meshgrid(x,y);I=[]
    for hgt in(.15,.9,1.6):v,_=vis(np.stack([XX,YY,P0.land(XX,YY)+hgt],-1));I.append(v)
    J=(np.stack(I[::-1],-1)*255).astype(np.uint8)[::-1];J=cv2.resize(J,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
    pt=lambda x,y:(int((x+9)/.05*2),int((20-y)/.05*2));cv2.circle(J,pt(0,0),7,(255,255,255),2);cv2.circle(J,pt(-1.55,.2),33,(90,90,90),1)
    for sg in(-1,1):cv2.line(J,pt(.3,-6),pt(.3+sg*(26/2240*960),20),(80,80,80),1)
    cv2.imwrite('/home/user/lantern-engine/one_drop/data/woods/sunlit.png',J)
