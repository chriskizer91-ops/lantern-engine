"""the square hole. it is a hole, and it is somebody: it follows, it stops when looked at, it is glad and it is sorry. you read it from three things: a tuft of grass at its back edge (a tail: up, wagging, or hanging down), its lip (it swells where it is going, and sinks), and its mouth (wide or small).
   import pit FIRST.   h=Hole(ground=y); v,f=h.pose(x,z,yaw,...)  then w.thing(k,v,f)"""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../engine']
import numpy as np,pit
A=np.array
class Hole:
    def __init__(s,ground,seed=5,soil=100,moss=104):
        s.y=ground;s.inside=pit.Inside(seed,soil=soil);s.soil=soil;r=np.random.default_rng(seed+9);s.n1=pit._noise(seed+4);s.n2=pit._noise(seed+6)
        s.blades=[(r.normal()*.010,r.normal()*.010,.075+.075*r.random(),.0026+.0016*r.random(),r.random()*6.283,.25+.55*r.random(),r.random(3)) for _ in range(46)]
    def up(s,x,z,e=.14):
        g=s.y;u=A([-(g(x+e,z)-g(x-e,z)),2*e,-(g(x,z+e)-g(x,z-e))]);return u/np.linalg.norm(u)
    def pose(s,x,z,yaw,half=.17,deep=.20,lean=0.,wag=0.,tail=1.,sorry=0.,lip=.016,up=None,sway=0.,tuft=True,extra=0.):
        """lean -1..1: the lip swells in front (it is going there) or behind · wag: the tail to the side · tail 1 up, 0 lies flat · sorry 0..1: two front corners sink, like ears"""
        g=s.y;u=s.up(x,z) if up is None else A(up,float);c=A([x,g(x,z)+extra,z]);h=pit.frame(c,yaw,half,deep,u);h['sway']=sway;h['top']=.05;pit.holes([h]);v,f=s.inside(h,lambda a,b:g(a,b)+s.rim(h,a,b,lean,sorry,lip,0.),lip=.0);V,F=[v],[f];b=len(v)
        # the lip: needles pushed up all round, highest where it is going
        n=30;rows=7;t=np.linspace(0,4,4*n+1);k=np.minimum(np.floor(t).astype(int),3);q=(t-k)*2-1;a0=np.where(k==0,q,np.where(k==1,1,np.where(k==2,-q,-1)));b0=np.where(k==0,-1,np.where(k==1,q,np.where(k==2,1,-q)));P=[]
        for j in range(rows):
            w=j/(rows-1);o=1+w*.42;rnd=w**.7;L=np.maximum(np.abs(a0),np.abs(b0));l2=np.hypot(a0,b0);m=o*((1-rnd*.75)+rnd*.75*(1.13*L/l2))
            p=c+(a0*m)[:,None]*h['x']+(b0*m)[:,None]*h['z'];yy=A([g(X,Z)+s.rim(h,X,Z,lean,sorry,lip,w) for X,Z in p[:,[0,2]]]);p[:,1]=yy+(.0015 if j<rows-1 else -.004);P.append(p)
        P=np.concatenate(P);m=4*n+1;i=(np.arange(rows-1)[:,None]*m+np.arange(m-1)[None]).ravel();fl=np.concatenate([np.stack([i,i+m,i+1],1),np.stack([i+1,i+m,i+m+1],1)]);fn=np.cross(P[fl[:,1]]-P[fl[:,0]],P[fl[:,2]]-P[fl[:,0]]);N=np.zeros_like(P);[np.add.at(N,fl[:,z_],fn) for z_ in range(3)];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;N*=np.sign(N[:,1:2].mean());o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=A([1.0,.92,.80])*(.62+.75*s.n1(P[:,0]*26,P[:,2]*26)[:,None]);o[:,9]=P[:,0]/1.1;o[:,10]=P[:,2]/1.1;o[:,11]=s.soil;V.append(o);F.append(fl+b);b+=len(o)
        if tuft:
            hx=h['x']/half;hz=h['z']/half;root=c-hz*half*1.13+hx*half*.0;root[1]=g(root[0],root[2])+s.rim(h,root[0],root[2],lean,sorry,lip,.3)-.004
            for dx,dz,L,rad,an,ln,cc in s.blades:
                p0=root+hx*dx+hz*dz;t=np.linspace(0,1,8);d0=hx*(math.cos(an)*ln*.45)+hz*(math.sin(an)*ln*.45);flat=1-tail;path=p0[None]+u*((t-.32*t*t)*L*(1-.93*flat)*1.)[:,None]+d0*(t**1.6*L)[:,None]+hx*(wag*t**1.35*L*.85)[:,None]-hz*(flat*t*L*.95)[:,None];side=hx*math.cos(an+1.5)+hz*math.sin(an+1.5);wd=rad*(1-t**2.2)*(1+.4*np.sin(t*3));o=np.zeros((16,12),np.float32);o[0::2,:3]=path-side*wd[:,None];o[1::2,:3]=path+side*wd[:,None];nn=np.cross(np.gradient(path,axis=0),side);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;o[0::2,3:6]=o[1::2,3:6]=nn;col=A([.10,.26,.035])*(1-t[:,None])+A([.42,.62,.10])*t[:,None];col=col*(.75+.5*cc[0]);o[0::2,6:9]=o[1::2,6:9]=col;o[:,9]=.45;o[:,11]=1;i=np.arange(7)*2;V.append(o);F.append(np.concatenate([np.stack([i,i+1,i+2],1),np.stack([i+1,i+3,i+2],1)])+b);b+=16
        s.h=h;return np.concatenate(V),np.concatenate(F).astype(np.uint32)
    def rim(s,h,X,Z,lean,sorry,lip,w):
        d=A([X,h['c'][1],Z])-h['c'];hf=h['half'];a=d@h['x']/hf/hf;b=d@h['z']/hf/hf;front=b/max(abs(a),abs(b),1e-6);k=(1+lean*front*1.1)*lip;prof=(1-w)**1.4*(1+1.1*w);bump=.6+.8*float(s.n2(A([X*60]),A([Z*60]))[0]);r=max(k,0)*prof*bump
        if sorry:
            for sx in(-1,1):e=math.exp(-(((a-sx*1.)/.42)**2+((b-1.)/.42)**2));r-=sorry*.075*e*(1-w)**1.2
        return r
