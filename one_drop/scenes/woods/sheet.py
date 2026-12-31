import cv2,numpy as np,sys
S='/tmp/claude-0/s/325160146313/scratchpad/v/';I=[cv2.imread(S+f'{n}.png') for n in sys.argv[2:]];c=int(sys.argv[1])
while len(I)%c:I.append(np.zeros_like(I[0]))
cv2.imwrite(S+'ms.png',np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
