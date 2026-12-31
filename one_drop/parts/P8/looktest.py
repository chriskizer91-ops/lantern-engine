import sys,cv2;from keysread import *
run=sys.argv[1]
for t in sys.argv[2:]:
    leg,H=int(t.split(':')[0]),float(t.split(':')[1]);T=Tof(H,leg)
    I,P,X=key(run,leg,H);J=film.look(I,**look(T));cv2.imwrite(f'/tmp/claude-0/s/325160146313/scratchpad/p8/{run}_{t}.png',J[...,::-1]);print(T,I.max(),np.unique(X),P.reshape(-1,3).min(0),P.reshape(-1,3).max(0))
