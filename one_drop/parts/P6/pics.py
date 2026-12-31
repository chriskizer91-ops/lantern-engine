"""photographs for the galaxies that pass us between 184 and 191 s: the large ones of data/web/heroes.npz that still 11 does not use.  python3 pics.py   (12 s)"""
import os,sys,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');KEEP=ONE+'/data/parts/P6/';LUM=np.array([.2126,.7152,.0722]);USED=[15,8,5,2,23,25,10,18,20,6,12];TWICE=[27,28,29,30]
def photo(a,st=3.5,sat=1.6):
    """scenes/web/river11.photo"""
    l=np.maximum(a@LUM,0);top=np.percentile(l,99.7);l0=l/top;g=np.arcsinh(l0*st)/np.arcsinh(st)/np.maximum(l0,1e-6)/top*l0/(l0+.009);c=a*g[...,None];m=c@LUM;o=np.maximum(m[...,None]+(c-m[...,None])*sat,0)*(1+1.6*np.clip(l0,0,1.5)**1.2)[...,None];return o.astype(np.float32)
def table():
    f=KEEP+'pics.npz'
    if not os.path.exists(f):
        z=np.load(ONE+'/data/web/heroes.npz');k=[i for i in range(len(z['kpc'])) if i not in USED+TWICE];A=z['A'];np.savez(f,A=np.array([cv2.resize(photo(A[i]),(384,384),interpolation=cv2.INTER_AREA) for i in k]).astype(np.float16),i=k,kpc=z['kpc'][k],size=z['size'][k],name=z['name'][k],ba=z['ba'][k])
    z=np.load(f);return {q:(z[q].astype(np.float32) if q=='A' else z[q]) for q in z.files}
if __name__=='__main__':
    import film;t=table();O=[]
    for i,a in enumerate(t['A']):o=film.look(cv2.resize(a,(192,192),interpolation=cv2.INTER_AREA)*.25,contrast=1.16,colour=1.2,vignette=0);cv2.putText(o,f"{i} {t['name'][i]} {t['kpc'][i]:.0f} s{t['size'][i]:.0f} {t['ba'][i]:.2f}",(4,12),0,.36,(90,220,90),1);O.append(o[...,::-1])
    while len(O)%9:O.append(O[0]*0)
    cv2.imwrite('/tmp/claude-0/s/325160146313/scratchpad/P6/pics.jpg',np.vstack([np.hstack(O[i:i+9]) for i in range(0,len(O),9)]))
