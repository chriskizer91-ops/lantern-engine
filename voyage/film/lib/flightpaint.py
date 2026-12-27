"""Kore in flight inside the light painter (d5, n4): the wood lifted out of the page, her cloth, petals, a big moon, and blur that knows she moves by herself.
   import sys; sys.path.insert(0,F+'/lib'); from flightpaint import *      (instead of castpaint + wpaint; paintcli as usual)"""
import sys,os,math,time,json,re
_H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_H)
import castpaint as C
from wpaint import *
import wpaint as WP
from wood import D as WD
D2=math.pi/180
def ease(a,b,x):t=min(1.,max(0.,(x-a)/(b-a)));return t*t*(3-2*t)
def R_(i,k=0):x=math.sin(i*127.1+k*311.7+17.3)*43758.5453;return x-math.floor(x)
def Rn(n,k):x=np.sin(np.arange(n)*127.1+k*311.7+17.3)*43758.5453;return x-np.floor(x)
def hfov(v,W=1920,H=816):return 2*math.degrees(math.atan(math.tan(v*D2/2)*W/H))
def sunvec(az,el):return (math.sin(az*D2)*math.cos(el*D2),math.sin(el*D2),-math.cos(az*D2)*math.cos(el*D2))
class Clock:
    """time that can slow down and catch up: Clock(rate) with rate(s) = how fast it runs at second s of the shot;  W(s) -> her own seconds"""
    def __init__(s,rate,a=-1.,b=4.):s.t=np.arange(a,b,1/400);r=np.array([rate(x) for x in s.t]);w=np.concatenate([[0],np.cumsum((r[1:]+r[:-1])*.5/400)]);s.w=w-np.interp(0,s.t,w)
    def __call__(s,x):return float(np.interp(x,s.t,s.w))
class Path:
    """like lib/flypath.js"""
    def __init__(s,x,z,at,az,v,y,a=-1.,b=5.):
        h=1/240;n=int(math.ceil((b-a)/h));q=[az(a+(i+.5)*h)*D2 for i in range(n)];r=[v(a+(i+.5)*h)*h for i in range(n)];s.T=a+np.arange(n+1)*h;s.X=np.concatenate([[0],np.cumsum(np.sin(q)*r)]);s.Z=np.concatenate([[0],np.cumsum(-np.cos(q)*r)]);s.X+=x-np.interp(at,s.T,s.X);s.Z+=z-np.interp(at,s.T,s.Z);s.y=y;s.az=az
    def pos(s,t):x=float(np.interp(t,s.T,s.X));z=float(np.interp(t,s.T,s.Z));return np.array([x,s.y(t,x,z),z])
    def __call__(s,t):
        p=s.pos(t);q=s.az(t)*D2;a,b=s.pos(t-.02),s.pos(t+.02);hv=max(.01,math.hypot(b[0]-a[0],b[2]-a[2])/.04);return dict(p=p,az=s.az(t),yaw=math.pi-q,pitch=-math.atan2((b[1]-a[1])/.04,hv),f=np.array([math.sin(q),0,-math.cos(q)]),r=np.array([math.cos(q),0,math.sin(q)]))
    def at(s,t,ruf):p=s(t);return p['p']+p['r']*ruf[0]+np.array([0,ruf[1],0])+p['f']*ruf[2]
def petal():
    """one petal: points (n,3), triangles"""
    V=[];nx,ny=4,5
    for j in range(ny+1):
        for i in range(nx+1):
            y=j/ny;x=i/nx-.5;w=math.sin(math.pi*min(1.,.12+y*.80))**.7;V.append((x*w,(y-.5)*1.35,.34*x*x+.22*(y-.5)**2))
    V=np.array(V);F_=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]+[(j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)];return V,np.array(F_,np.uint32)
class Flecks:
    """many little petals or drops as one thing: put(places (n,3), sizes, angles (n,3))"""
    def __init__(s,w,col,vary=.25,hue=.2,n=300,shape=None,**mat):
        s.V,s.F=petal() if shape is None else shape;s.n=n;m=len(s.V);s.id=100+C.nmats(w);C.addmats(w,[dict(C.BASE,**{**dict(kind=LEAF,trans=.6,rough=.6,col=(1,1,1),bk=0.),**mat})]);v=1+(Rn(n,91)-.5)*2*vary;h=(Rn(n,92)-.5)*hue;s.col=np.stack([col[0]*v*(1+h),col[1]*v,col[2]*v*(1-h)],1).astype(np.float32)
        s.f=(s.F[None]+np.arange(n,dtype=np.uint32)[:,None,None]*m).reshape(-1,3);e1=s.V[s.F[:,1]]-s.V[s.F[:,0]];e2=s.V[s.F[:,2]]-s.V[s.F[:,0]];fn=np.cross(e1,e2);N=np.zeros_like(s.V);[np.add.at(N,s.F[:,k],fn) for k in range(3)];s.N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9)
    def put(s,at,size,ang):
        cx,sx,cy,sy,cz,sz=[g(ang[:,k]) for k in range(3) for g in(np.cos,np.sin)];o=np.zeros(s.n);l=o+1;Ry=np.stack([cy,o,sy,o,l,o,-sy,o,cy],1).reshape(-1,3,3);Rx=np.stack([l,o,o,o,cx,-sx,o,sx,cx],1).reshape(-1,3,3);Rz=np.stack([cz,-sz,o,sz,cz,o,o,o,l],1).reshape(-1,3,3);M=Ry@Rx@Rz
        m=len(s.V);v=np.zeros((s.n,m,12),np.float32);v[...,:3]=np.einsum('nij,mj->nmi',M,s.V)*size[:,None,None]+at[:,None];v[...,3:6]=np.einsum('nij,mj->nmi',M,s.N);v[...,6:9]=s.col[:,None];v[...,11]=s.id;keep=size>1e-5;k=np.repeat(keep,len(s.F));return v.reshape(-1,12),(s.f[k] if k.any() else s.f[:1]*0)
def smear(P,x,z,c0,c1,bodies=(),n=11,cap=.09):
    """an open shutter. bodies: [(centre, (right, up, forward) unit directions, (half sizes along them), how far it moves while the shutter is open (3,))]: what stands inside such a box moves with it, all else stands still"""
    H,W=z.shape;d=P.rays(c0,W,H);near=cv2.erode(z.astype(np.float32),np.ones((3,3)));Q=d*np.minimum(near,4000)[...,None]+c0[:3]
    Q0=Q
    for c,ax,hs,m in bodies:
        k=np.ones((H,W),bool)
        for a_,h_ in zip(ax,hs):k&=np.abs((Q0-np.float32(c))@np.float32(a_))<h_
        Q=Q+k[...,None]*np.float32(m)
    Q=Q-c1[:3];X,Y,Z=c1[3:6],c1[6:9],c1[9:12];f=np.maximum(Q@Z,.02);px=((Q@X)/f-c1[16])/c1[12];py=((Q@Y)/f-c1[17])/(c1[12]*H/W);gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));vx=((px+1)*.5*W-.5-gx).astype(np.float32);vy=((1-py)*.5*H-.5-gy).astype(np.float32)
    l=np.hypot(vx,vy);g=np.minimum(1,W*cap/np.maximum(l,1e-3));vx*=g;vy*=g
    # what moves fast in front spreads a little over its neighbours, so that its edge is soft too
    s=max(3,int(W*.012))|1;l=np.hypot(vx,vy);big=cv2.dilate(l,np.ones((s,s)));m=(big>l*1.5+1)
    o=np.zeros_like(x);wt=np.zeros((H,W,1),np.float32);zz=near
    for k in range(n):
        q=(k+.5)/n-.5;a=cv2.remap(x,gx-vx*q,gy-vy*q,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);o+=a;wt+=1
    return o/wt
def moon(P,x,z,c0,az,el,r=.045,col=(1.0,1.08,1.25),k=1.,halo=.25):
    """a big moon where the light comes from, behind everything that stands in the way"""
    H,W=z.shape;d=P.rays(c0,W,H);S=np.float32(sunvec(az,el));mx=np.cross([0,1,0],S);mx/=np.linalg.norm(mx);my=np.cross(S,mx);u=d@np.float32(mx)/r;v=d@np.float32(my)/r;q=np.hypot(u,v);front=(d@S>0);sky=np.where(z>900,1.,0.).astype(np.float32);disc=np.clip((1-q)*r*W/(2*c0[12])*1.0+.5,0,1)*front;lim=np.sqrt(np.clip(1-q*q,0,1))
    a=nz(u*60+200,v*60+140).reshape(H,W);b=nz(u*170+20,v*170+90).reshape(H,W);sea=np.clip((a-.40)/.22,0,1);face=(.55+.45*sea)*(.80+.4*b)*(.6+.4*lim);c=np.float32(col)*k
    x=x*(1-(disc*sky)[...,None])+c*(face*disc*sky)[...,None];far=np.where(sky>0,np.maximum(0,q-1),np.hypot(q,1)-1)          # on what stands before the moon the glow has no rim, or a disc would show on her skirt
    return x+c*(halo*np.exp(-far*.9)*(1-disc*sky)*front*(.25+.75*sky))[...,None]

def mend(P,x,z,c0,up=1.4,far=40.):
    """small holes in the captured ground (a ray that goes down and meets nothing) take the colour of the ground round them"""
    H,W=z.shape;d=P.rays(c0,W,H);t=up/np.maximum(-d[...,1],1e-4);hole=(d[...,1]<-.13)&(z>t*2.5+5);hole=cv2.dilate(hole.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    if not hole.any():return x,z
    k=(~hole).astype(np.float32);o=x.copy();left=hole.copy()
    for s in(.004,.012,.04,.12):
        g=max(3,int(W*s*3))|1;a=cv2.GaussianBlur(x*k[...,None],(g,g),W*s);b=cv2.GaussianBlur(k,(g,g),W*s);m=left&(b>.08);o[m]=(a[m]/b[m][:,None]);left&=~m
    f=np.clip((-d[...,1]-.13)/.07,0,1);f=f*f*(3-2*f)          # just under the horizon the mended ground lies far off and goes into the mist, so that it ends in no line
    z=np.where(hole,np.minimum(z,t/np.maximum(f,.02)),z).astype(z.dtype);return o,z

def crisp(P,z,c0,threads=4):
    """the painter tells distances in steps of two dots; this asks for the edges again at every dot, so that mist and blur leave no stairs round dark shapes"""
    from concurrent.futures import ThreadPoolExecutor
    H,W=z.shape;w=P.w;d=np.ascontiguousarray(P.rays(c0,W,H),np.float32);o=np.float32(c0[:3]);t=np.zeros((H,W),np.float32);w.put()
    def part(a,b):
        q=np.empty(((b-a)*W,6),np.float32);q[:,:3]=o;q[:,3:]=d[a:b].reshape(-1,3);r=np.zeros((len(q),8),np.float32);W_D.wood_probe(w.w,len(q),p(q),p(r));t[a:b]=np.where(r[:,6]<0,1e4,r[:,6]).reshape(b-a,W)
    part(0,1);e=np.linspace(0,H,17).astype(int)
    with ThreadPoolExecutor(threads) as X:list(X.map(lambda k:part(e[k],e[k+1]),range(16)))
    lt=np.log(np.minimum(t,2000));best=np.full((H,W),1e9,np.float32);out=z.copy();b=np.pad(z,2,mode='edge')
    for y in(0,-1,1,-2,2):
        for x in(0,-1,1,-2,2):
            c=b[2+y:2+y+H,2+x:2+x+W];g=np.abs(np.log(np.clip(c,.02,2000))-lt)+.02*(abs(x)+abs(y));m=g<best;best[m]=g[m];out[m]=c[m]
    return out
