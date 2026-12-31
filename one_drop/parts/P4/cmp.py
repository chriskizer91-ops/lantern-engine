import sys
from draw import *
for T,s in((86.1,'05_earth'),(108.1,'06_moon'),(126.1,'07_solar_system')):
    if len(sys.argv)>1 and s[:2] not in sys.argv[1:]:continue
    t=time.process_time();o=frame(T)[...,::-1];t=time.process_time()-t;b=film.still(s);cv2.imwrite(C+f'/c{s[:2]}.png',np.vstack([o,b]));d=o.astype(int)-b
    g=lambda i:cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32);sh,_=cv2.phaseCorrelate(g(o),g(b));print(s,'cpu',round(t,1),'mean diff',np.abs(d).mean().round(2),'bias',d.mean((0,1)).round(2),'p99',np.percentile(np.abs(d),99),'shift px',np.round(sh,2))
    # best size match
    e=[(np.abs(cv2.warpAffine(o,np.float32([[k,0,480*(1-k)],[0,k,201*(1-k)]]),(960,402)).astype(int)-b).mean().round(3),k) for k in(.99,.995,1,1.005,1.01)];print('  size',min(e))
