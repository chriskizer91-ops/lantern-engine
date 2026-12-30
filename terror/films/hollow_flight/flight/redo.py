"""python3 redo.py DIR W FPS a b [a b …]   draws the rough pictures of these seconds again"""
from fly import *
D_,W,fps=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);R=[float(x) for x in sys.argv[4:]];W_=way();S_=Stage(corridor(W_));n=0
for a,b in zip(R[::2],R[1::2]):
    for f in range(round(a*fps),round(b*fps)):cv2.imwrite(f'{D_}/f{f:05d}.jpg',S_.picture(W_,f/fps,W,W*9//16//2*2,1)[0][...,::-1],[1,93]);n+=1
print(n,'drawn')
