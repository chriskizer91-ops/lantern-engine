"""P2: contact sheets of any moments, drawn small.   python3 sheet.py w T0 T1 step out.jpg [columns]"""
import sys,numpy as np,cv2,wood
w,a,b,st=int(sys.argv[1]),*map(float,sys.argv[2:5]);out=sys.argv[5];c=int(sys.argv[6]) if len(sys.argv)>6 else 4;I=[]
for T in np.arange(a,b+1e-6,st):
    i=wood.picture(float(T),w,spp=1,test=True)[...,::-1].copy();cv2.putText(i,f'{T:.1f}',(5,14),0,.42,(0,0,0),3);cv2.putText(i,f'{T:.1f}',(5,14),0,.42,(255,255,255),1);I.append(i)
while len(I)%c:I.append(np.zeros_like(I[0]))
cv2.imwrite(out,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
