import cv2,sys,numpy as np
S='/tmp/claude-0/s/325160146313/scratchpad/v/';a=cv2.imread(sys.argv[1] if '/' in sys.argv[1] else S+sys.argv[1]+'.png');I=[]
for q in sys.argv[2:]:
    x,y=map(int,q.split(','));x=min(max(x-320,0),a.shape[1]-640);y=min(max(y-240,0),a.shape[0]-480);I.append(a[y:y+480,x:x+640])
while len(I)%3:I.append(np.zeros_like(I[0]))
cv2.imwrite(S+'crop.png',np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]))
