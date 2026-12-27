"""lays the pictures of out/look on one sheet.   python3 sheet.py [columns]"""
import cv2,glob,numpy as np,os,sys;from where import *
def sheet(cols=2,w=960):
    fs=sorted(glob.glob(LOOK+'f*.jpg'));I=[]
    for f in fs:i=cv2.imread(f);h=int(i.shape[0]*w/i.shape[1]);i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA);cv2.putText(i,os.path.basename(f)[1:-4],(14,h-14),0,.8,(255,255,255),2,cv2.LINE_AA);I.append(i)
    while len(I)%cols:I.append(np.zeros_like(I[0]))
    cv2.imwrite(LOOK+'sheet.jpg',np.vstack([np.hstack(I[j:j+cols]) for j in range(0,len(I),cols)]),[1,88]);print(LOOK+'sheet.jpg')
if __name__=='__main__':sheet(int(sys.argv[1]) if len(sys.argv)>1 else 2)
