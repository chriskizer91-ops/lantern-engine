"""python3 draft.py worker n DIR W FPS [SPP]   draws the Hollow's pictures 17.8 to 120 s into DIR/f00000.jpg (number = time x fps), carries on where it stopped"""
from fly import *;import sys
i,n,D_,W,fps=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);spp=int(sys.argv[6]) if len(sys.argv)>6 else 1
os.makedirs(D_,exist_ok=True);W_=way();S_=Stage(corridor(W_));H=W*9//16//2*2;todo=list(range(math.ceil(17.8*fps),120*fps));B=24;t=time.time();k=0
for b in range(0,len(todo),B):
    if (b//B)%n!=i:continue
    for f in todo[b:b+B]:
        o=f'{D_}/f{f:05d}.jpg'
        if os.path.exists(o):continue
        g=S_.picture(W_,f/fps,W,H,spp)[0];cv2.imwrite(o+'.part.jpg',g[...,::-1],[1,93]);os.rename(o+'.part.jpg',o);k+=1
    print(b,k,f'{time.time()-t:.0f}s',flush=True)
print('done',k,flush=True)
