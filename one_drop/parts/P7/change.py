"""how the web becomes the cells: which thread goes to which branch, which knot becomes which bead, and when each of them does it.
   All places are pixels of the 1920 frame as they would be at TM (211.4 s, the middle of the change); at any other moment they are only larger or smaller around the middle, because both cameras back away at the same pace."""
import os,sys,math,numpy as np,cv2
import clock as K
from clock import ss
from web12 import D0,F0,fog
TM=211.4;E=lambda T:K.D(TM)/K.D(T)*K.f(T)/K.F12;EB=K.size13(TM);EW=K.size12(TM);MID=np.array([960.,402.])
# web thread (as drawn at TM) → branch of the cell (as drawn at TM), from the middle outwards
PAIRS=[ # to the right, a little up
 ([(960,400),(1000,392),(1040,365),(1065,330),(1090,300),(1125,300),(1165,312),(1213,308),(1290,222)],[(962,393),(1015,394),(1046,373),(1082,352),(1116,336),(1150,316),(1190,302),(1236,291),(1318,280)]),
 # up
 ([(955,352),(950,310),(950,255),(953,228),(972,185),(971,130),(975,80),(983,30)],[(912,358),(896,325),(881,290),(872,235),(862,180),(855,125),(880,75),(893,20)]),
 # left
 ([(905,396),(835,387),(800,362),(770,343),(735,325),(705,318),(650,275)],[(905,345),(858,318),(805,325),(762,330),(712,332),(682,322),(655,314)]),
 # down left
 ([(935,430),(905,470),(880,497),(840,530),(800,545),(768,560),(718,597),(650,640)],[(905,410),(880,430),(845,452),(808,476),(784,518),(760,560),(728,625),(718,662)]),
 # down
 ([(985,440),(1000,480),(1001,530),(1006,580),(1015,640),(1022,690),(1030,760)],[(1022,420),(1039,465),(1041,520),(1041,590),(1046,650),(1049,700),(1018,770)]),
 # the strong violet neighbour, top left
 ([(425,30),(475,130),(530,190),(580,245)],[(505,30),(525,130),(542,190),(562,245)])]
def field():
    from scipy.interpolate import RBFInterpolator
    A=[];B=[]
    for w,b in PAIRS:
        w,b=MID+(np.array(w,float)-MID)*EW/.921,MID+(np.array(b,float)-MID)*EB/1.355          # the lists were read off when the two were that large
        for q,o in((w,A),(b,B)):t=np.linspace(0,len(q)-1,len(q)*2-1);o.append(np.stack([np.interp(t,np.arange(len(q)),q[:,i]) for i in(0,1)],1))
    A,B=np.concatenate(A),np.concatenate(B);b=[(x,y) for x in range(-300,2300,260) for y in(-420,1240)]+[(x,y) for x in(-300,40,1500,1760,2220) for y in range(-420,1300,200)];b=np.array(b,float)
    Y,X=np.mgrid[-26:78,-20:142]*16.;Q=np.stack([X.ravel(),Y.ravel()],1);o=[]
    from scipy.spatial import cKDTree
    for p,q in((A,B),(B,A)):f=RBFInterpolator(np.concatenate([p,b]),np.concatenate([q-p,b*0]),kernel='thin_plate_spline',smoothing=900)(Q);d=cKDTree(p).query(Q)[0];o.append((f*np.exp(-(np.maximum(d-25,0)/170)**2)[:,None]).reshape(X.shape+(2,)).astype(np.float32))      # only near the threads
    return o
FW,FB=field();X0,Y0=-20*16.,-26*16.
def look_up(F,x,y):
    """displacement field at places of the TM picture"""
    u=((np.asarray(x)-X0)/16).astype(np.float32);v=((np.asarray(y)-Y0)/16).astype(np.float32);s=u.shape;u,v=u.reshape(-1,1),v.reshape(-1,1);m=32000;return np.concatenate([cv2.remap(F,u[i:i+m],v[i:i+m],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0] for i in range(0,len(u),m)]).reshape(s+(2,))
_gy,_gx=np.mgrid[0:52,0:122]*16.
def grid(F,T,k):
    """the field for the picture at T, k = share of it"""
    if abs(k)<1e-4:return None
    e=E(T);return look_up(F,960+(_gx-960)/e,402+(_gy-402)/e)*np.float32(e*k)
turn=lambda T:ss(208.0,216.0,T)          # how far the threads have bent towards the branches. the branches come the rest of the way
at_TM=lambda x,y,T:(960+(x-960)/E(T),402+(y-402)/E(T))
if __name__=='__main__':
    P='/tmp/claude-0/s/325160146313/scratchpad/P7/';o=cv2.imread(P+'ov.jpg')
    for x in range(0,1920,40):
        for y in range(0,804,40):d=look_up(FW,np.array([x]),np.array([y]))[0];cv2.arrowedLine(o,(x,y),(int(x+d[0]),int(y+d[1])),(255,255,0),1,tipLength=.2)
    cv2.imwrite(P+'field.jpg',o);print(np.abs(FW).max(),np.abs(FB).max())
