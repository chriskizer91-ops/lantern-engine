"""many small moments on one sheet, to judge movement:   python3 tools/strip.py FOLDER out.jpg STEP WIDTH shot shot ...     (COLS=7 how many side by side)
   FOLDER is where film.py put the pictures. a yellow frame marks where a shot starts"""
import sys,cv2,numpy as np,glob,os
d,o,st,W=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]);H=W*9//16;cols=int(os.environ.get('COLS','8'));R=[]
for n in sys.argv[5:]:
    I=[];l=-9
    for f in sorted(f for f in glob.glob(f'{d}/{n}/*.jpg') if '.part' not in f):
        t=int(os.path.basename(f)[:5])/30
        if t-l>=st-1e-3:l=t;im=cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_AREA);cv2.putText(im,f'{n} {t:.2f}',(4,H-5),0,.38,(255,255,255),1,16);I.append(im)
    if I:cv2.rectangle(I[0],(0,0),(W-1,H-1),(0,255,255),2);R+=I
while len(R)%cols:R.append(np.zeros((H,W,3),np.uint8))
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+cols]) for i in range(0,len(R),cols)]),[1,88])
