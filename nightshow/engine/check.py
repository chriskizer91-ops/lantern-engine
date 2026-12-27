"""watches a finished film with numbers.  every jump it names should be a cut or a beat; anything else is a mistake.   python3 check.py folder [pictures]"""
import cv2,numpy as np,os,sys
def look(D,N=None,cuts=(),n=40):
    last=None;T=[]
    for f in sorted(x for x in os.listdir(D) if x.endswith('.mp4') and 'part' not in x):
        a=int(f[:5]);c=cv2.VideoCapture(f'{D}/{f}');k=0
        while 1:
            ok,i=c.read()
            if not ok:break
            g=cv2.resize(i,(240,135),interpolation=cv2.INTER_AREA).astype(np.float32);T.append((a+k,g.mean(),np.abs(g-last).mean() if last is not None else 0));last=g;k+=1
        if k==0:print('empty piece',f)
    T=np.array(T);print('pictures',len(T),'missing',sorted(set(range(N or int(T[-1,0])+1))-set(T[:,0].astype(int)))[:10])
    d=T[:,2];m=np.array([np.median(d[max(0,i-8):i+9]) for i in range(len(d))]);r=d/(m+.35);o=[]
    for i in np.argsort(-r):
        if all(abs(i-j)>5 for j in o):o.append(i)
        if len(o)>=n:break
    print('biggest jumps against their neighbours:')
    for i in sorted(o):t=T[i,0]/30;print(f'{t:7.2f} s  change {d[i]:5.1f}  usual {m[i]:4.1f}  light {T[i-1,1]:5.1f} -> {T[i,1]:5.1f}'+('   a cut' if any(abs(t-c)<.06 for c in cuts) else ''))
    dark=[round(T[i,0]/30,2) for i in range(3,len(T)-3) if T[i,1]<.55*min(np.median(T[max(0,i-6):i,1]),np.median(T[i+1:i+7,1]))];print('single dark pictures (must be none):',dark[:10] or 'none')
if __name__=='__main__':look(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else None)
