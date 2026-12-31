"""python3 row.py name first last every cols scale : finished frames side by side"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop')
import film,cv2,numpy as np
n,a,b,e,c,s=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]);I=[]
for q in range(a,b+1,e):i=cv2.resize(film.read(film.path('P4',q)),None,fx=s,fy=s,interpolation=cv2.INTER_AREA);cv2.putText(i,f'{q/24:.2f}',(5,14),0,.42,(255,255,255),1);I.append(i)
I+=[I[0]*0]*((-len(I))%c);cv2.imwrite(f'/home/user/lantern-engine/one_drop/data/parts/P4/{n}.png',np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
