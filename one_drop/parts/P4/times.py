import sys
from draw import *
for T in map(float,sys.argv[1:]):
    a=time.process_time();w=time.time();o=frame(T);cv2.imwrite(C+f'/f{T:.2f}.png',o[...,::-1]);b=time.process_time();o=frame(T+.02);print(T,'first',round(b-a,1),'then',round(time.process_time()-b,1),flush=True)
