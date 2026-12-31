"""cleans the photographs of more_get.py the way scenes/web/heroes.py does, and shows them on a sheet.   python3 more.py → data/parts/P6/more.npz"""
import os,sys,numpy as np,cv2;HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');KEEP=ONE+'/data/parts/P6/';sys.path[:0]=[ONE+'/scenes/web',ONE,HERE]
import heroes as H;import film;from pics import photo
z=np.load(KEEP+'more_raw.npz');A=z['A'];O=[];N=[];S=[];B=[];I=[]
for i,a in enumerate(A):
    c=a[:,196:316,196:316];bad=float((c==0).mean())
    if bad>.02 or not np.isfinite(a).all():print('gaps',z['name'][i],round(bad,3),flush=True)
    try:o,s,ba,h=H.clean(a)
    except Exception as e:print(z['name'][i],e);continue
    o=o*np.array([1/1.33,1.,1/.68],np.float32);t=o.sum()
    if not t>0:print('empty',z['name'][i]);continue
    o*=3/t;p=photo(o);O.append(p.astype(np.float16));N.append(z['name'][i]);S.append(s);B.append(ba);q=film.look(cv2.resize(p,(256,256),interpolation=cv2.INTER_AREA)*.3,contrast=1.16,colour=1.2,vignette=0);cv2.putText(q,f"{len(O)-1} {N[-1]} s{s:.0f} {ba:.2f} {bad:.2f}",(4,12),0,.36,(90,220,90),1);I.append(q[...,::-1])
np.savez(KEEP+'more.npz',A=np.array(O),name=N,size=S,ba=B)
while len(I)%8:I.append(I[0]*0)
cv2.imwrite('/tmp/claude-0/s/325160146313/scratchpad/P6/more.jpg',np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)]),[1,92])
