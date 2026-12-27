"""The map, as a PlayStation of 1995 would have drawn it: 384 x 163 dots, corners that snap to whole dots, 32 steps of colour, a dither pattern.
Every note of the tune lights one real place of Aethermoor (higher note, further north). m0 opens the film; z1 closes it with one point more: the Tower.   python3 shots/m0.py [z1] …"""
import sys,os,math,json
ID='z1' if len(sys.argv)>1 and sys.argv[1]=='z1' else 'm0'
if ID=='z1':sys.argv.pop(1)
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,HERE+'/lib')
import numpy as np,cv2
from paintcli import *
D=HERE+'/data/';LW,LH=384,163;NX,NZ=72,48
hm=np.fromfile(D+'height.f32',np.float32).reshape(341,512);km=np.fromfile(D+'kind.u8',np.uint8).reshape(341,512)
gx=np.linspace(0,46080,NX+1);gz=np.linspace(0,30720,NZ+1);X,Z=np.meshgrid(gx,gz)
Hs=cv2.GaussianBlur(np.maximum(hm,0),(0,0),2.2);at=lambda A,x,z:cv2.remap(A,(np.asarray(x,np.float32)/46080*512-.5),(np.asarray(z,np.float32)/30720*341-.5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
Y=at(Hs,X,Z)*2.6;land=at((hm>1).astype(np.float32),X,Z)
P=json.load(open(D+'places.json'));PL=sorted(P['places'],key=lambda p:-p['z']);TOWER=P['tower']
J=json.load(open(HERE+'/lib/song.json'));NOTES=[(t,v,m) for t,v,m in J['hits']['tune'] if t<4.3]
# every note takes the free place that lies nearest to where its height puts it; the same height comes back to the same place
lo,hi=min(n[2] for n in NOTES),max(n[2] for n in NOTES);free=list(PL);seen={};ROAD=[]
for t,v,m in NOTES:
    want=30000-(m-lo)/(hi-lo)*28000;last=ROAD[-1][1] if ROAD else None
    c=min(free,key=lambda p:abs(p['z']-want)+(.10*abs(p['x']-last['x']) if last else 0)) if free else min(PL,key=lambda p:abs(p['z']-want));c in free and free.remove(c);ROAD.append((t,c,v))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],np.float32)/16-.47
def view(e,a,fov):
    e,a=np.array(e,float),np.array(a,float);f=a-e;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);k=LH/2/math.tan(math.radians(fov)/2)
    def go(p):p=np.asarray(p,float)-e;z=p@f;z=np.where(z<200,200,z);return np.stack([LW/2+p@r/z*k,LH/2-p@u/z*k],-1),z
    return go
def picture(T,go,lit,road,point=None,dim=1.,seaglow=1.):
    """lit: how far the wire has been drawn at each corner of the net, 0…1"""
    im=np.zeros((LH,LW,3),np.float32);V=np.stack([X,Y,Z],-1).reshape(-1,3);q,z=go(V);q=np.round(q).astype(np.int32).reshape(NZ+1,NX+1,2);z=z.reshape(NZ+1,NX+1)
    m=lit[:-1,:-1]+lit[1:,1:];o=np.argsort(-z[:-1,:-1].ravel())
    for i in o:
        j,k=divmod(int(i),NX);l=(lit[j,k]+lit[j+1,k]+lit[j,k+1]+lit[j+1,k+1])/4
        if l<.02:continue
        a=np.array([q[j,k],q[j,k+1],q[j+1,k+1],q[j+1,k]])
        if a[:,0].max()<0 or a[:,0].min()>LW or a[:,1].max()<0 or a[:,1].min()>LH:continue
        L=(land[j,k]+land[j+1,k+1])/2;h=(Y[j,k]+Y[j+1,k+1])/2;sl=(Y[j,k]-Y[j,k+1])/900.;d=math.exp(-z[j,k]/52000.)
        if L>.5:
            c=np.array([.02,.07,.10])+np.array([.03,.10,.12])*np.clip(.4+sl,0,1.5);w=np.array([.10,.62,.60])*(.35+.65*min(1,h/3200.))+np.array([.45,.35,.42])*ss(3600,6500,h)
        else:c=np.array([.004,.012,.030]);w=np.array([.03,.10,.22])*seaglow
        cv2.fillConvexPoly(im,a,(c*l*d*dim*2).tolist())
        if l>.04:cv2.polylines(im,[a],True,(w*l*d*dim*1.5).tolist(),1)
    def beam(p,hgt,c,v):
        y=float(at(Hs,[[p['x']]],[[p['z']]])[0,0])*2.6;(a,b),_=go([[p['x'],y,p['z']],[p['x'],y+hgt,p['z']]]);a=np.round(a).astype(int);b=np.round(b).astype(int)
        if not(3<a[0]<LW-4 and 3<a[1]<LH-4):return a
        for r in(3,2,1):
            s=im[max(0,a[1]-r):a[1]+r+1,max(0,a[0]-r):a[0]+r+1]
            if s.size:s+=np.array(c)*v*(.16,.3,.9)[3-r]
        n=max(1,a[1]-b[1])
        for i in range(n):
            y_=a[1]-i
            if 0<=y_<LH and 0<=a[0]<LW:im[y_,a[0]]+=np.array(c)*v*(1-i/n)**1.5
        return a
    pts=[]
    for t,p,v in road:
        g=T-t
        if g<0:continue
        e=math.exp(-g*2.2);pts.append((g,beam(p,1500+5200*e,(1.,.55,.16),(.42+1.4*e)*dim)))
    for (g0,a),(g1,b) in zip(pts[:-1],pts[1:]):
        k=min(1,g1/.12+.0);c=a+(b-a)*k;e=math.exp(-g1*1.6);cv2.line(im,tuple(int(v) for v in a),tuple(int(v) for v in np.round(c)),((np.array([.95,.50,.15])*(.22+.9*e)*dim)).tolist(),1)
    if point:
        p,g,v=point;beam(p,9000*min(1,g*3)+600*math.sin(g*9),(.35,1.25,1.1),v)
    # 15-bit colour with the dither every PlayStation picture had
    B=np.tile(BAY,(LH//4+1,LW//4+1))[:LH,:LW,None];im=im.clip(0,1)**(1/1.9);im=(np.floor(im*31+.5+B).clip(0,31)/31*255).astype(np.uint8)
    return im
def big(im):
    s=W/LW;o=cv2.resize(im,(W,int(math.ceil(LH*s))),interpolation=cv2.INTER_NEAREST)[:H];return o if len(o)==H else cv2.copyMakeBorder(o,0,H-len(o),0,0,cv2.BORDER_REPLICATE)
def m0(s):
    lit=np.zeros_like(Y)
    for t,p,v in ROAD:
        g=s-t
        if g>0:r=np.hypot(X-p['x'],Z-p['z']);R=9500*(1-math.exp(-g*2.6))+(2500 if g>0 else 0);lit=np.maximum(lit,ss(R,R*.55,r)*(.38+.75*math.exp(-g*2.)+.5*np.exp(-((r-R*.8)/900)**2)*math.exp(-g*1.4)))
    e=ss(2.6,4.36,s);lit=np.maximum(lit,e*.55);k=ss(0,4.36,s)
    a=.62-.40*k;d=43000-9000*k-15000*ss(3.5,4.45,s)**2;c=np.array([22500-800*k,600,15800-1500*k]);el=.46+.12*k
    eye=c+d*np.array([math.sin(a)*math.cos(el),math.sin(el),math.cos(a)*math.cos(el)]);return picture(s,view(eye,c,44),lit,ROAD)
def z1(s):
    T=160+s;k=ss(0,2.6,s);t0=.57;g=s-t0;p=TOWER;end=1-ss(1.75,2.55,s);lit=np.full_like(Y,.42)
    if g>0:r=np.hypot(X-p['x'],Z-p['z']);R=16000*(1-math.exp(-g*1.7));lit=lit+1.1*np.exp(-((r-R)/1100)**2)*math.exp(-g*1.3)
    c=np.array([p['x']+1500*(1-k),500,p['z']+1500]);a=.35-.22*k;d=30000-9500*k;el=.42;eye=c+d*np.array([math.sin(a)*math.cos(el),math.sin(el),math.cos(a)*math.cos(el)])
    old=[(-9-i*.01,q,v) for i,(t,q,v) in enumerate(ROAD[:0])]+[(-9.,q,1.) for q in PL]
    im=picture(s,view(eye,c,44),lit*end*ss(0,.12,s),[],(p,g,(1.1 if g<1.4 else .75+.45*math.cos((g-1.4)*7))*(1-ss(2.45,2.8,s))) if g>0 else None,dim=1.)
    go=view(eye,c,44)
    for q in PL:
        y=float(at(Hs,[[q['x']]],[[q['z']]])[0,0])*2.6;(u,),_=go([[q['x'],y+200,q['z']]]);u=np.round(u).astype(int)
        if 1<=u[0]<LW-1 and 1<=u[1]<LH-1:im[u[1]-1:u[1]+1,u[0]-1:u[0]+1]=np.maximum(im[u[1]-1:u[1]+1,u[0]-1:u[0]+1],(np.array([230,140,50])*end).astype(np.uint8))
    return im
if __name__=='__main__':
    if ID=='m0':print([(round(t,2),p['n']) for t,p,v in ROAD])
    for k,s,f in frames(ID):save(f,big((m0 if ID=='m0' else z1)(s)))
