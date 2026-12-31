"""python3 sheet.py name width cols fine T0 T1 step [x0 y0 x1 y1 zoom]"""
import sys;from draw import *
n,w,cols,fine,a,b,st=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),*map(float,sys.argv[4:8]);cr=list(map(int,sys.argv[8:13]));I=[];c0=time.process_time()
for T in np.arange(a,b+1e-6,st):
    i=frame(T,w,fine)[...,::-1].copy();i=cv2.resize(i[cr[1]:cr[3],cr[0]:cr[2]],None,fx=cr[4],fy=cr[4],interpolation=cv2.INTER_NEAREST) if cr else i;cv2.putText(i,f'{T:.2f}',(4,12),0,.4,(255,255,255),1);I.append(i)
I+=[np.zeros_like(I[0])]*((-len(I))%cols);cv2.imwrite(C+f'/{n}.png',np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]));import resource;print('cpu',round(time.process_time()-c0,1),'GB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2))
