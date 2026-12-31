"""follow the five threads out of the knot in the finished picture and add their paths to match.json (pixels of the 1920 x 804 frame)"""
import json,numpy as np,cv2;from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra
from lib import D,HERE
a=cv2.imread(HERE+'/../../out/12_cosmic_web.png').astype(np.float32).mean(-1);a=cv2.GaussianBlur(a,(0,0),5);q=4;s=a[::q,::q];h,w=s.shape;cy,cx=402//q,960//q;yy,xx=np.mgrid[:h,:w];R=np.hypot(xx-cx,yy-cy)*q;A=np.degrees(np.arctan2(cy-yy,xx-cx))%360
cost=1/(3+s)**1.6;id_=np.arange(h*w).reshape(h,w);I=[];J=[];V=[]
for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
    y0,y1=0,h-dy;x0,x1=max(0,-dx),w-max(0,dx);u=id_[y0:y1,x0:x1].ravel();v=id_[y0+dy:y1+dy,x0+dx:x1+dx].ravel();I.append(u);J.append(v);V.append((cost.ravel()[u]+cost.ravel()[v])/2*np.hypot(dx,dy))
G=coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(h*w,h*w)).tocsr();d,p=dijkstra(G,directed=False,indices=id_[cy,cx],return_predecessors=True);d=d.reshape(h,w)
M=json.load(open(HERE+'/match.json'));out=[];o=cv2.imread(HERE+'/../../out/12_cosmic_web.png')
for t in M['wanted_deg']:
    best=None
    for r0 in(300,):
        m=(R>r0-8)&(R<r0+8)&(np.abs((A-t+180)%360-180)<26)&(yy*q>6)&(yy*q<798);k=np.where(m.ravel())[0]
        if len(k):e=k[np.argmin(d.ravel()[k]+.0006*np.abs((A.ravel()[k]-t+180)%360-180))];best=e
    path=[];e=best
    while e>=0 and len(path)<2000:path.append(((e%w)*q,(e//w)*q));e=p[e]
    P=np.array(path[::-1],float);P=np.array([P[0]]+[P[min(len(P)-1,i)] for i in range(4,len(P),6)]+[P[-1]]);z=P-P[0];rr=np.hypot(*z.T);k=np.argmin(abs(rr-140));ang=float(np.degrees(np.arctan2(-z[k,1],z[k,0]))%360);end=float(np.degrees(np.arctan2(-z[-1,1],z[-1,0]))%360);out.append(dict(wanted=t,leaves_at_deg=round(ang,1),at_300px_deg=round(end,1),path_px=[[int(x),int(y)] for x,y in P]));cv2.polylines(o,[P.astype(np.int32)],False,(80,255,80),1);print(t,round(ang,1),round(end,1),len(P))
for k in('threads_strength','threads_length_px'):M.pop(k,None)
M['threads_deg']=[x['leaves_at_deg'] for x in out];M['threads']=out;M['note']='threads_deg measured 140 px from the knot; path_px follows the brightest line for 300 px. a second, smaller knot sits just above the first at (955,355) and the upward thread runs through it.';json.dump(M,open(HERE+'/match.json','w'),indent=1);cv2.imwrite(D+'/ref/trace.png',o[60:760,460:1460])
