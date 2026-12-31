import sys;from finish import *
I=np.load(sys.argv[1]);print(np.percentile(I[I.shape[0]//2:],[.5,2,10,50,90,99],axis=(0,1)).round(4));o=[]
for q in eval(sys.argv[2]):e={k:q.pop(k) for k in list(q) if k in('exposure','contrast','colour')};o.append(finish(I,None,q,e)[...,::-1])
cv2.imwrite('/tmp/claude-0/s/325160146313/scratchpad/land/g.png',np.vstack(o))
