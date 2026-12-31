from sheet import *
# cells with sharp fibres on the right side of the frame, away from the middle
par=a['par'];l=np.where(par>=0,np.linalg.norm(a['P']-a['P'][np.maximum(par,0)],axis=1),0);x,y,z=cam.see(a['P']);ids,inv=np.unique(a['b'],return_inverse=True)
r=np.bincount(inv,l*(np.abs(z-zf)<14)*(x>1050)*(x<1950)*(y>0)*(y<H));al=np.bincount(inv,l*(np.abs(z-zf)<14));o=np.argsort(-r)[:60];T=[]
for i in o:I=thumb(ids[i]);cv2.putText(I,f"{ids[i]} {C.t.type.get(ids[i])} {r[i]:.0f}",(4,14),0,.45,(0,255,255),1,cv2.LINE_AA);I[-1]=90;I[:,-1]=90;T.append(I)
cv2.imwrite(f'{D}/try/sheetR.jpg',np.vstack([np.hstack(T[i:i+5]) for i in range(0,60,5)]))
