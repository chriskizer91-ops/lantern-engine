"""how far it is from the knot to every place, going along the threads of the web (in empty space the way is slow). for the light that runs outward in every bar"""
import numpy as np,cv2,clock as K
STEP=6;NX,NY=400,170          # a map around the knot, pixels of still 12
def way(W,seconds=1.6):
    """→ map (NY,NX): seconds after the bar at which the light arrives"""
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra
    old=W.S,W.w,W.h,W.warp,W.off;k=960/(NX/2*STEP);W.S,W.w,W.h,W.warp,W.off=1/(STEP*k)*1.,NX,NY,None,(0.,0.)
    # the web as at 211 s, seen from further away, so that the map reaches beyond the edges
    from web12 import D0,F0
    import web12;W.S=NX/1920;keep=W.mem,W.core,web12.SOFT;W.mem,W.core,web12.SOFT=None,0.,.62/W.S;I=W.gas(D0,F0*k)*.6+W.grains(D0,F0*k)+W.knots(D0,F0*k)*.5;W.S,W.w,W.h,W.warp,W.off=old;W.mem,W.core,web12.SOFT=keep
    l=cv2.GaussianBlur(I.mean(-1),(0,0),1.3);l=l/np.maximum(cv2.GaussianBlur(l,(0,0),16),1e-6);l=np.clip((l-.55)/1.6,0,1);v=.16+.84*l*l*(3-2*l);c=1/v;n=np.arange(NX*NY).reshape(NY,NX);a=[];b=[];w=[]
    for dy,dx in((0,1),(1,0),(1,1),(1,-1),(1,2),(2,1),(1,-2),(2,-1)):
        A=n[:NY-dy,max(0,-dx):NX-max(0,dx)];B=n[dy:,max(0,dx):NX-max(0,-dx)];a.append(A.ravel());b.append(B.ravel());w.append(.5*(c.ravel()[A]+c.ravel()[B]).ravel()*np.hypot(dx,dy)*STEP)
    a,b,w=map(np.concatenate,(a,b,w));d=dijkstra(coo_matrix((w,(a,b)),shape=(n.size,)*2).tocsr(),directed=False,indices=int(n[NY//2,NX//2])).reshape(NY,NX);edge=np.quantile(d[(NY//2-60):(NY//2+60),[NX//2-150,NX//2+150]],.35);d=cv2.GaussianBlur(((d/edge)**.76*seconds).astype(np.float32),(0,0),1.6);return d
def at(d,x,y):return cv2.remap(d,(x/STEP+NX/2-.5).astype(np.float32),(y/STEP+NY/2-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
