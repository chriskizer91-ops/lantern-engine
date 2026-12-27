"""the place where the fox sleeps: moss, needles, leaves and mushrooms under the end of a fallen giant pine. metres, the fox lies round (0,0,0), the camera is at +z"""
import sys,os;_h=os.path.dirname(os.path.abspath(__file__))
if _h not in sys.path:sys.path.insert(0,_h)
from fwood import *
from scipy.spatial import cKDTree
A=np.array;CACHE=os.path.join(_h,'data');os.makedirs(CACHE,exist_ok=True)
def un(v):v=np.asarray(v,float);return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
# ---------------------------------------------------------------- noise that repeats
def tile(n,f,seed,oct=5,g=.5,ax=1):
    """(n,n) fractal noise that repeats, f waves across; ax>1: stretched along the rows"""
    r=np.random.default_rng(seed);o=np.zeros((n,n),np.float32);a=1.;t=0
    for k in range(oct):
        q=max(int(f*2**k),1);h=max(int(round(f*2**k/ax)),1)
        if q>n//2:break
        z=r.normal(size=(h,q)).astype(np.float32);z=np.tile(z,(3,3));z=cv2.resize(z[h-2:2*h+2,q-2:2*q+2],None,fx=n/q,fy=n/h,interpolation=cv2.INTER_CUBIC) if False else cv2.resize(np.pad(r.normal(size=(h,q)).astype(np.float32),2,mode='wrap'),(int(round((q+4)*n/q)),int(round((h+4)*n/h))),interpolation=cv2.INTER_CUBIC);x0=int(round(2*n/q));y0=int(round(2*n/h));z=z[y0:y0+n,x0:x0+n];o+=a*z;t+=a*a;a*=g
    return o/math.sqrt(t)
def look2(a,x,y):
    """bilinear, repeating: a[y,x] at fractions 0..1"""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));n,m=a.shape[:2];u=(np.mod(x,1.)*m).astype(np.float32).ravel();v=(np.mod(y,1.)*n).astype(np.float32).ravel();k=len(u);W=4096;h=-(-k//W);pu=np.zeros(h*W,np.float32);pv=pu.copy();pu[:k]=u;pv[:k]=v;b=np.pad(a,((0,1),(0,1))+((0,0),)*(a.ndim-2),mode='wrap');o=np.concatenate([cv2.remap(b,pu.reshape(h,W)[q:q+8192],pv.reshape(h,W)[q:q+8192],cv2.INTER_LINEAR) for q in range(0,h,8192)]);return o.reshape((h*W,)+a.shape[2:])[:k].reshape(x.shape+a.shape[2:])
N1=tile(1024,6,1);N2=tile(1024,14,2);N3=tile(1024,5,3,4)
def srgb(x):x=np.clip(x,0,1);return (np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)*255+.5).astype(np.uint8)
def normalmap(h,px,k=1.):
    """h in metres, px metres a dot -> picture of directions in the painter's own code"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px);gy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*px);return np.dstack([np.clip(.5-gx*k/2.2,0,1),np.clip(.5-gy*k/2.2,0,1),np.ones_like(h)]).__mul__(255).astype(np.uint8)
def cached(name,f):
    q=f'{CACHE}/{name}.npz'
    if os.path.exists(q):z=np.load(q);return [z[k] for k in z.files]
    o=f();np.savez(q+'~.npz',*o);os.replace(q+'~.npz',q);return o
# ---------------------------------------------------------------- bark: 1.6 m x 1.6 m, repeats. rows run along the trunk
BS=1.6
def bark(n=3072):
    def f():
        m=n//2;r=np.random.default_rng(4);gx,gy=22,6;P=[]
        jx,jy=np.meshgrid(np.arange(gx),np.arange(gy));q=np.stack([(jx+.5*(jy%2)+r.uniform(-.42,.42,jx.shape))/gx,(jy+r.uniform(-.45,.45,jx.shape))/gy],-1).reshape(-1,2);T=np.concatenate([q+A([a,b]) for a in(-1,0,1) for b in(-1,0,1)]);sc=A([1.,gy/gx*1.05]);  # long plates
        y,x=np.mgrid[0:m,0:m]/m;wx=.011*tile(m,4,21,5,.6)+.0035*tile(m,40,22,3);wy=.035*tile(m,5,23,5,.6);X=np.stack([x+wx,y+wy],-1).reshape(-1,2).astype(np.float64)
        d,i=cKDTree(T*sc).query(X*sc,k=3,workers=4);e=((d[:,1]-d[:,0])*gx).reshape(m,m).astype(np.float32);idx=(i[:,0]%len(q)).reshape(m,m);lv=r.random(len(q)).astype(np.float32)
        plate=ss(.02,.46,e+.05*tile(m,60,33,3,.7,2.));h=plate**.7*(.55+.45*lv[idx])
        # flakes: each plate is a pile of thin scales
        fl=tile(m,9,24,6,.62,2.6)*.62+tile(m,34,25,4,.65,3.)*.26;st=(h*2.6+fl*.95)*2.6;fr=st-np.floor(st);h2=(np.floor(st)+ss(.80,1.,fr))/2.6/2.6;h=.30*h+.70*h2*plate;edge=(ss(.62,.80,fr)*ss(1.,.93,fr)*plate).astype(np.float32);layer=np.random.default_rng(9).random(64).astype(np.float32)[(np.floor(st).astype(int)+(lv[idx]*40).astype(int))%64]
        h=cv2.resize(np.pad(h,2,mode='wrap'),(n+8,n+8),interpolation=cv2.INTER_CUBIC)[4:4+n,4:4+n];pl=cv2.resize(plate,(n,n));fib=tile(n,150,26,3,.6,7.);gr=tile(n,300,27,3,.7);H=h*.021+(fib*.00050+gr*.00028)*(.35+.65*pl)
        edge=cv2.resize(edge,(n,n));lay=cv2.resize(layer,(n,n));c0=cv2.resize(lv[idx],(n,n));tone=(.42+.22*c0+.42*lay+.17*fib+.12*gr+.45*(h-.45))*(1-.72*edge);C=np.float32([.150,.082,.050])[None,None]*np.clip(tone,.12,1.8)[...,None];k=ss(.35,.95,h+.12*tile(n,8,28,4))[...,None];C=C*(1-.55*k)+np.float32([.235,.150,.105])*np.clip(tone,.3,1.6)[...,None]*(.55*k);pit=ss(.30,.02,pl)[...,None];C=C*(1-.86*pit)+np.float32([.012,.007,.005])*(.86*pit);red=np.maximum(ss(.2,1.3,tile(n,6,29,4)),ss(.72,.8,lay))[...,None]*(1-.5*k);C=C*(1-.4*red)+C*np.float32([1.5,.72,.42])*(.4*red)
        li=(ss(1.05,1.5,tile(n,10,30,5,.62)+.35*tile(n,70,31,2))*ss(.35,.6,h))[...,None];C=C*(1-.55*li)+np.float32([.25,.29,.20])*(.55*li)     # lichen
        return [H.astype(np.float32),srgb(C),normalmap(H,BS/n,1.)]
    return cached('bark%d'%n,f)
# ---------------------------------------------------------------- the end of the log: rings. a square 2R x 2R seen from outside
def rings(R,n=4096):
    def f():
        y,x=np.mgrid[0:n,0:n].astype(np.float32);px=2*R/n;x=(x+.5)*px-R;y=R-(y+.5)*px;cx,cy=.045,-.055;r0=np.hypot(x-cx,y-cy);th=np.arctan2(y-cy,x-cx);w1=tile(n,3,41,4,.5);w2=tile(n,12,42,4,.5);
        e=1+.045*np.sin(2*th+.6)+.028*np.sin(3*th+2.)+.016*np.sin(5*th+.4)+.010*np.sin(9*th+1.7);r=r0/e+.0052*w1+.0011*w2
        rg=np.random.default_rng(6);wd=np.concatenate([[.004],np.clip(.0056-.000028*np.arange(1,400),.0021,.0056)*rg.uniform(.45,1.6,399)]);B=np.cumsum(wd);i=np.searchsorted(B,r.ravel()).reshape(n,n);a=np.concatenate([[0],B])[i];u=((r-a)/np.maximum(np.concatenate([B,[B[-1]+.004]])[i]-a,1e-5)).clip(0,1);tone=rg.random(500).astype(np.float32)[i]
        late=ss(.50,.92,u)*(1-ss(.96,1.,u))*(.35+.85*tone);ray=tile(n,220,43,2);an=((th/(2*np.pi))%1);ry=look2(tile(1024,180,44,3,.7,1),an.reshape(n,n),(r0/ (R*8)).reshape(n,n))
        # cracks that run out from the heart
        ck=np.zeros((n,n),np.float32);
        for k in range(19):
            t0=rg.uniform(-np.pi,np.pi);r1=rg.uniform(.02,.30) if k>5 else .0;r2=r1+rg.uniform(.10,.45);wm=rg.uniform(.0014,.0055) if k>5 else rg.uniform(.004,.007)*ss(0,.10,r0);dt=(th-t0-.05*np.sin(r0*18+k)-.018*np.sin(r0*63+2*k)-.010*w2+np.pi)%(2*np.pi)-np.pi;d=np.abs(dt)*r0;pr=ss(r1,r1+.05,r0)*ss(r2,r2-.12,r0);ck=np.maximum(ck,ss(wm*pr*.62+.0004,wm*pr*.45,d)*(pr>.02))
        shake=ss(.0022,.0006,np.abs(r-.252))*ss(.2,.7,np.sin(th*1.+1.2))                                                  # one ring come loose
        ck=np.maximum(ck,shake*.9);saw=tile(n,60,45,3,.6)
        H=-.00034*late-.012*ck+.00022*ry+.00020*ray+.0010*w2+.0032*w1+.0005*saw
        hw=ss(.36,.30,r+.012*w1);sap=np.float32([.52,.315,.140]);hrt=np.float32([.40,.150,.052]);C=sap*(1-hw[...,None])+hrt*hw[...,None];C=C*(1-.74*late[...,None]*np.float32([.75,.95,1.1]))*(1+.11*ry+.06*ray)[...,None]
        gy=ss(-.4,1.4,w1+.5*w2)[...,None];C=C*(1-.42*gy)+(C.mean(-1,keepdims=True)*np.float32([.92,.90,.86]))*(.42*gy)      # greyed by weather
        st=ss(.35,1.5,look2(tile(1024,7,46,4),an.reshape(n,n),(r0*.7).reshape(n,n))+.4*w1)[...,None]*ss(.12,.42,r)[...,None];C=C*(1-.55*st)+np.float32([.060,.050,.055])*(.55*st)
        rot_=ss(.055,.010,r+.01*w2)[...,None];C=C*(1-.85*rot_)+np.float32([.030,.014,.008])*.85*rot_;H-=.020*rot_[...,0]
        alg=(ss(R*.66,R*.93,r0)*ss(-.6,.9,w1+.7*w2))[...,None];C=C*(1-.50*alg)+np.float32([.085,.125,.030])*(.50*alg);C=C*(1-.93*ck[...,None])+np.float32([.010,.006,.004])*(.93*ck[...,None])
        return [H.astype(np.float32),srgb(C),normalmap(H,px,.34)]
    return cached('rings%d'%n,f)
# ---------------------------------------------------------------- the ground
def nz(N,x,z,s):return look2(N,x/s+.37,z/s+.11)
def ground(x,z):
    h=.030*nz(N1,x,z,3.)+.010*nz(N2,x,z,1.6);r=np.hypot(x*.86,(z-.01)*1.0);h=h*ss(.10,.42,r)-.010*ss(.34,.16,r);h=h+.050*ss(-.35,-1.3,z)+.10*ss(-1.,-3.5,z)*(1+.6*nz(N3,x,z,9.));h=h-.050*ss(.45,1.3,z);h=h+.045*np.exp(-(((x+.62)/.22)**2+((z-.32)/.20)**2))+.055*np.exp(-(((x-.78)/.20)**2+((z-.05)/.22)**2));return h
SOIL='/tmp/claude-0/s/342291951561/scratchpad/painter/terror/places/ready/hollow/'
class Trunk:
    R=.60;E=A([-.36,.62,-.13]);d=un(A([.40,.020,-.917]))
    def __init__(s):s.x=un(np.cross([0,1,0],s.d));s.x=-s.x if s.x[2]<0 else s.x;s.y=un(np.cross(s.d,s.x));s.y=s.y if s.y[1]>0 else -s.y;s.H,s.C,s.Nm=bark()
    def rad(s,ph):return s.R*(1+.030*np.sin(2*ph+1.)+.020*np.sin(3*ph+.4)+.010*np.sin(7*ph))
    def uv(s,t,ph):return np.stack([ph*s.R/BS,t/BS+.10*np.sin(ph*1.3)],-1)
    def out(s,ph):return np.cos(ph)[...,None]*s.x+np.sin(ph)[...,None]*s.y      # ph: 0 = towards the camera's side, pi/2 up, -pi/2 down
    def at(s,t,ph,lift=0.):
        """a place on the bark: t metres along, ph round"""
        u=s.uv(t,ph);h=look2(s.H,u[...,0],u[...,1]);r=s.rad(ph)+h*1.7-.020+.018*look2(N3,ph*.35,t*.22);r=r+.10*ss(1.2,0,t)*0;return s.E+s.d*t[...,None]+s.out(ph)*(r+lift)[...,None]
# ---------------------------------------------------------------- small things, each as (points, faces, colours)
def sheet(P,nu,nv):return grid(nu,nv)
def leaf(r,L,W,col,vein,curl=.5,nu=9,nv=17,tooth=.0,point=1.):
    """a fallen leaf lying along +z, y up: bent, with veins"""
    v,u=np.meshgrid(np.linspace(0,1,nv),np.linspace(-1,1,nu),indexing='ij');u,v=u.ravel(),v.ravel();w=W*np.sin(np.pi*np.clip(v,0,1)**(.80))**.72*(1-.25*v*point);w=w*(1+tooth*np.sin(v*70)*np.abs(u)**3);x=u*w;z=(v-.5)*L;a=curl*r.uniform(.5,1.3);b=r.uniform(-1,1)*curl;y=a*x*x/W*.9+b*(z*z)/L*1.1+.10*W*np.sin(v*9+u*2.5+r.random()*6)*np.abs(u)+.05*W*np.sin(u*8+v*5)
    mid=np.exp(-(u/.07)**2);s=np.abs(((v*7.5-np.abs(u)*.85)%1)-.5)*2;sv=np.exp(-((1-s)/.16)**2);k=np.clip(mid*.9+.55*sv,0,1)[:,None];n_=(.75+.5*r.random(len(u)))[:,None];edge=(np.abs(u)**4)[:,None];c=A(col)*n_*(1-.45*edge*r.random());bl=ss(.4,.9,np.sin(x*r.uniform(200,420)+r.random()*6)*np.sin(z*r.uniform(160,330)+r.random()*6)+.25*r.normal(size=len(u)))[:,None];c=c*(1-.55*bl);c=c*(1-.6*k)+A(vein)*.6*k;y=y-.0009*k[:,0]
    return np.stack([x,y,z],1),grid(nu,nv),c
def place(P,at,n=(0,1,0),yaw=0.,s=1.):
    n=un(n);t=un(np.cross(n,[math.cos(yaw),0,math.sin(yaw)]));b=np.cross(t,n);return P[:,:1]*s*t+P[:,1:2]*s*n+P[:,2:3]*s*b+at
def lathe(prof,n,wob=0.,r=None):
    """prof (k,2): radius, height"""
    a=np.linspace(0,2*np.pi,n+1);k=len(prof);q=1+(wob*(np.sin(2*a+1)+.6*np.sin(3*a+2)+.3*np.sin(7*a)))[None];R=prof[:,:1]*q;return np.stack([R*np.cos(a),np.repeat(prof[:,1:2],n+1,1),R*np.sin(a)],-1).reshape(-1,3),grid(n+1,k)
def mushroom(r,h,R,col=(.62,.150,.022),bell=.6,n=72):
    """cap, gills, stem: [(points, faces, colours, what)]"""
    o=[];t=np.linspace(0,1,26);cr=R*np.sin(t*np.pi*.5)**.92;cy=R*bell*np.cos(t*np.pi*.5)**1.25;cy=cy-.10*R*np.exp(-(t/.16)**2)*.6;P,f=lathe(np.c_[cr,cy],n,.022);a=np.arctan2(P[:,2],P[:,0]);q=np.hypot(P[:,0],P[:,2])/R;sp=.5+.5*np.cos(a*46+2*np.sin(a*7));k=ss(.72,1.,q)*sp;c=A(col)*(1.05-.45*q[:,None])*(1+.10*np.sin(a*9+q*7))[:,None];mid=ss(.45,.0,q)[:,None];c=c*(1-.35*mid)+A(col)*A([.55,.42,.5])*.35*mid;pal=ss(.70,1.02,q)[:,None];c=c*(1-.55*pal)+A([.80,.42,.12])*.55*pal;c=c*(1-.38*k)[:,None];P[:,1]-=.0009*k*(R/.02);o.append((P,f[:,::-1],c,'cap'))
    m=64;V=[];F_=[];C=[]
    for j in range(m):
        an=j/m*2*np.pi;x=np.linspace(.12,.985,8);full=j%2==0;x=x if full else np.linspace(.5,.985,8);dx=np.interp(x,t,cy/R) if 0 else None;yt=np.interp(x*R,cr,cy)-.0006;dp=R*.17*np.sin(np.pi*np.clip(x*.93+.04,0,1))**.8+.0004;b=sum(len(q_) for q_ in V);d=A([math.cos(an),0,math.sin(an)]);V.append(np.concatenate([d*(x*R)[:,None]+A([0,1,0])*yt[:,None],d*(x*R)[:,None]+A([0,1,0])*(yt-dp)[:,None]]));i=np.arange(7);F_.append(np.concatenate([np.stack([i,i+1,i+8],1),np.stack([i+1,i+9,i+8],1)])+b);C.append(np.repeat(A([[.80,.50,.22]]),16,0)*np.r_[np.full(8,.6),np.full(8,1.)][:,None])
    o.append((np.concatenate(V),np.concatenate(F_),np.concatenate(C),'gill'))
    y=np.linspace(0,1,24);sr=R*(.135+.05*(1-y)**2+.06*np.exp(-((y-.02)/.10)**2)+.02*np.sin(y*9));bx=r.uniform(-.22,.22)*h;bz=r.uniform(-.22,.22)*h;ytop=cy.max()*.55;P,f=lathe(np.c_[sr,-h+(h+ytop*.6)*y],28,.03);yy=np.repeat(y,29);P[:,0]+=bx*(1-yy)**1.7;P[:,2]+=bz*(1-yy)**1.7;a=np.arctan2(P[:,2],P[:,0]);c=(A([.74,.52,.28])*(1-(1-yy)[:,None]*.55)+A([.20,.07,.02])*(1-yy)[:,None]*.45)*(1+.16*np.sin(np.tile(np.linspace(0,2*np.pi,29),24)*13+yy*5))[:,None];o.append((P,f,np.clip(c,0,1),'stem'));return o,A([bx,-h,bz])
def tufts(r,at,n,col0,col1,h=(.010,.020),leaves=15,lw=.00042,ll=.0042,spread=.55,lean=None):
    """moss: at (m,3) places, n way up. each sprig is a stem with little pointed leaves round it. returns hairs (3 points each)"""
    m=len(at);H=r.uniform(h[0],h[1],m)*(1+.3*r.normal(size=m)).clip(.5,1.6);d=un(n+r.normal(size=(m,3))*spread*.45+(0 if lean is None else lean));bd=r.normal(size=(m,3))*.35;L=leaves;t=(np.arange(L)+.6)/L;t=t[None]*np.ones((m,1));an=np.arange(L)*2.399+r.random((m,1))*6.28;sd=un(np.cross(d,A([.3,.1,1.])));s2=np.cross(d,sd);b=at[:,None]+(d[:,None]*t[...,None]+bd[:,None]*(t**2)[...,None]*.5)*H[:,None,None];o=sd[:,None]*np.cos(an)[...,None]+s2[:,None]*np.sin(an)[...,None];ax=un(d[:,None]+bd[:,None]*t[...,None]);k=(.45+.75*t)[...,None];dr=un(o*(1.05-.55*t)[...,None]+ax*k);l=(ll*(1.10-.55*t)*(.8+.4*r.random((m,L))))[...,None]
    cv=np.zeros((m,L,3,4),np.float32);cv[...,0,:3]=b;cv[...,1,:3]=b+dr*l*.5;cv[...,2,:3]=b+(dr*.92+ax*.10)*l;cv[...,0,3]=lw*.8;cv[...,1,3]=lw;cv[...,2,3]=lw*.12;tone=(.75+.5*r.random(m))[:,None,None];mx_=r.random(m)[:,None,None];c=(A(col0)*(1-t[...,None]**1.3)+A(col1)*t[...,None]**1.3*(1-.35*mx_))*tone;at_=np.zeros((m,L,16),np.float32);at_[...,:3]=c*.70;at_[...,3:6]=c*1.12;at_[...,6:9]=un(o*.6+n[:,None]);at_[...,9]=.55;at_[...,10]=1.
    st=np.zeros((m,3,4),np.float32);tt=np.linspace(0,1,3);
    for j,x in enumerate(tt):st[:,j,:3]=at+(d*x+bd*x*x*.5)*H[:,None];st[:,j,3]=.00030*(1-.4*x)
    sa=np.zeros((m,16),np.float32);sa[:,:3]=A(col0)*.6+A([.03,.012,.004]);sa[:,3:6]=A(col1)*.7;sa[:,6:9]=n;sa[:,9]=.6;sa[:,10]=1.
    return np.concatenate([cv.reshape(-1,3,4),st]),np.concatenate([at_.reshape(-1,16),sa]),at+d*H[:,None]
def ball(n=8):
    u,v=np.meshgrid(np.linspace(0,2*np.pi,2*n+1),np.linspace(0,np.pi,n+1));p=np.stack([np.sin(v)*np.cos(u),np.cos(v),np.sin(v)*np.sin(u)],-1).reshape(-1,3);return p,grid(2*n+1,n+1)[:,::-1]
def many(P,f,X,s,sq=None):
    """the same little thing at many places"""
    n,k=len(X),len(P);V=(P[None]*np.reshape(s,(-1,1,1))+X[:,None]).reshape(-1,3);return V,(f[None].astype(np.int64)+(np.arange(n)*k)[:,None,None]).reshape(-1,3).astype(np.uint32),np.tile(P/np.linalg.norm(P,axis=1,keepdims=True),(n,1))
def fern(r,L=.30,pairs=20,col=(.075,.17,.030),droop=.9,curl=0.,step=.0062):
    """a frond from (0,0,0) rising along +y and bending to +z"""
    n=60;t=np.linspace(0,1,n);an=.25+droop*t**1.4*1.5+curl*np.maximum(t-.72,0)**1.5*30;ds=L/(n-1);y=np.cumsum(np.cos(an))*ds;z=np.cumsum(np.sin(an))*ds;C=np.stack([0*t+.02*L*np.sin(t*5),y,z],1);T=un(np.gradient(C,axis=0));V,F_,Cc=[],[],[];b=0
    nl,nw=6,4;vv,uu=np.meshgrid(np.linspace(0,1,nl),np.linspace(-1,1,nw),indexing='ij');uu,vv=uu.ravel(),vv.ravel();g=grid(nw,nl);side=A([1.,0,0])
    for j in range(pairs):
        q=.14+.85*(j/(pairs-1));i=q*(n-1);p=A([np.interp(i,np.arange(n),C[:,k]) for k in range(3)]);tg=un(A([np.interp(i,np.arange(n),T[:,k]) for k in range(3)]));up=un(np.cross(side,tg));pl=L*.30*math.sin(math.pi*min(q*.90+.08,1))**.8*(1-.45*q)+.004
        for sg in(-1,1):
            ax=un(side*sg+tg*(.35+.3*q)-up*.18*r.uniform(.3,1.4));m=max(int(pl/step),3)
            for e in range(m):
                w=(e+.4)/m;pp=p+ax*pl*w-up*pl*.12*w*w;ll=(.0125*(1-.72*w)+.002)*(L/.3)**.5*(step/.0062)
                for s2 in(-1,1):
                    a2=un(tg*s2+ax*.55-up*.1);wd=ll*.36;P=pp+a2*(vv*ll)[:,None]+un(np.cross(a2,up))*(uu*wd*np.sin(np.pi*np.clip(vv*.86+.12,0,1)))[:,None]-up*(uu*uu*wd*.35+vv*vv*ll*.12)[:,None];V.append(P);F_.append(g+b);b+=len(P);Cc.append(A(col)*(.75+.5*r.random())*(1-.25*np.exp(-(uu/.25)**2))[:,None]*(1+.35*q))
    V,F_,Cc=np.concatenate(V),np.concatenate(F_),np.concatenate(Cc);return V,F_,Cc,C
def sorrel(r,s=.011,col=(.10,.24,.045)):
    """three folded heart leaves on a thread; the leaf plane at y 0"""
    V,F_,C=[],[],[];nu,nv=9,9;v,u=np.meshgrid(np.linspace(0,1,nv),np.linspace(-1,1,nu),indexing='ij');u,v=u.ravel(),v.ravel();w=.62*np.sin(np.pi*.5*np.clip(v*1.25,0,1))**.9*(1-.10*ss(.8,1.,v));le=v+.0-.16*ss(.72,1.,v)*np.exp(-(u/.35)**2)-.10*ss(.7,1.,v)*np.abs(u)**3;b=0
    for j in range(3):
        a=j*2.094+r.uniform(-.1,.1);d=A([math.cos(a),0,math.sin(a)]);t=A([-math.sin(a),0,math.cos(a)]);dr=r.uniform(.15,.55);P=(d*(le)[:,None]+t*(u*w)[:,None]*.92+A([0,1.,0])*(.30*np.abs(u)*w-dr*le*le)[:,None])*s;V.append(P);F_.append(grid(nu,nv)+b);b+=len(P);C.append(A(col)*(1+.35*np.exp(-(u/.10)**2)+.15*np.cos(u*14+v*9))[:,None]*r.uniform(.8,1.25))
    return np.concatenate(V),np.concatenate(F_),np.concatenate(C)
def cone(r,L=.055,R=.020,n=88):
    """a pine cone lying along +z"""
    V,F_,C=[],[],[];nu,nv=7,6;v,u=np.meshgrid(np.linspace(0,1,nv),np.linspace(-1,1,nu),indexing='ij');u,v=u.ravel(),v.ravel();b=0
    for j in range(n):
        q=(j+.5)/n;a=j*2.39996;z=(q-.5)*L;rr=R*math.sin(math.pi*min(q*.86+.10,1))**.75;d=A([math.cos(a),math.sin(a),0]);t=A([-math.sin(a),math.cos(a),0]);ax=A([0,0,1.]);op=.9-.5*q;o=un(d*op+ax*.75);w=R*.40*(1-.35*q);l=R*.62*(1-.3*q);nrm=un(np.cross(o,t));P=d*(rr*.45)+ax*z+o*(v*l)[:,None]+t*(u*w*(.45+.75*v-.35*v**4))[:,None]+nrm*((.16*(1-u*u)*l*(v>.0))*(ss(.55,.85,v)*.9+.1)-.05*l)[:,None];V.append(P);F_.append(grid(nu,nv)+b);b+=len(P);k=ss(.62,.8,v)[:,None];C.append((A([.075,.032,.016])*(1-k)+A([.26,.135,.070])*k)*r.uniform(.75,1.25))
    return np.concatenate(V),np.concatenate(F_),np.concatenate(C)
# ---------------------------------------------------------------- the whole place
class Place:
    """w (the painter), everything that stands still; .hair moss and needles; q: how fine (1 = film)"""
    def __init__(s,q=1.,seed=11,verbose=True,sun=None,hole=None):
        import time;t0=time.time();s.r=r=np.random.default_rng(seed);w=s.w=FW();s.q=q;s.T=T=Trunk();s.hr=[];s.dew=[]
        for a in range(11):w.tex(np.full((16,16,3),128,np.uint8))
        tb,tn=w.tex(T.C),w.tex(T.Nm);RH,RC,RN=rings(T.R);tr,trn=w.tex(RC),w.tex(RN)
        s.mBark=w.mat(map=tb,nrm=tn,rough=.82,spec=.03);s.mEnd=w.mat(map=tr,nrm=trn,rough=.70,spec=.035);tA=cv2.imread(SOIL+'t0.png')[...,::-1];tB=cv2.imread(SOIL+'t1.png')[...,::-1];s.mGr=w.mat(map=w.tex(tA.copy()),nrm=w.tex(tB.copy()),rough=.95,spec=.012);s.mLeaf=w.mat(kind=1,trans=.38,rough=.52,spec=.035);s.mGreen=w.mat(kind=1,trans=.50,rough=.46,spec=.04);s.mWood=w.mat(rough=.80,spec=.03);s.mCap=w.mat(kind=1,trans=.20,rough=.30,spec=.05);s.mGill=w.mat(kind=1,trans=.45,rough=.7);s.mStem=w.mat(kind=1,trans=.18,rough=.60);s.mDew=w.mat(kind=4);s.mBack=w.mat(rough=.9,spec=.01);s.mGlow=w.mat(rough=1.,spec=0.,em=(1,1,1),grp=2);s.mGob=w.mat(rough=1.,spec=0.,col=(.02,.03,.015))
        
        for g in('floor','moss','litter','shrooms','plants','cones','back','drops') if not s.trunk(RH) else ():
            a=len(w.Q);getattr(s,g)();s.n=getattr(s,'n',{});s.n[g]=sum(len(z[4]) for z in w.Q[a:])
        print(s.n) if verbose else 0
        if sun is not None:s.gobo(sun,**(hole or {}))
        w.build(verbose)
        cv=[a for a,b in s.hr];at=[b for a,b in s.hr];s.cv=np.concatenate(cv);s.at=np.concatenate(at)
        if verbose:print('place: %d strands  %.1f s'%(len(s.cv),time.time()-t0),flush=True)
    def trunk(s,RH):
        T,w,q=s.T,s.w,s.q;nu=int(680*q);nt1,nt2=int(420*q),int(240*q);ph=np.concatenate([np.linspace(-1.95,1.85,nu),np.linspace(1.85,2*np.pi-1.95,40)[1:]]);t=np.concatenate([np.linspace(0,1.25,nt1),1.25+2.75*np.linspace(0,1,nt2)[1:]**1.3]);nu=len(ph);s.t0=lambda p:.022*look2(N2,p*.5,p*.13)+.010*look2(N2,p*3.,p*.7);tt,pp=np.meshgrid(t,ph,indexing='ij');e=s.t0(ph);tt=tt+e[None]*np.exp(-tt/.12);P=T.at(tt,pp);w.mesh(P.reshape(-1,3),grid(nu,len(t)),s.mBark,U=T.uv(tt,pp).reshape(-1,2),C=np.repeat(np.repeat((1-.0*tt)[...,None],3,2).reshape(-1,3),1,0));N_=None
        # the end: wood, then the cut edge of the bark
        m=int(1100*q);ph=np.linspace(-np.pi,np.pi,m);e=s.t0(ph);B=T.at(e,ph);rb=np.linalg.norm((B-T.E)-((B-T.E)@T.d)[:,None]*T.d,axis=1);rw=np.minimum(T.rad(ph)-.036+.004*look2(N2,ph*2.,ph*.3),rb-.004);k=int(330*q);u=np.linspace(0,1,k)**.92;rr=u[:,None]*rw[None];X,Y=rr*np.cos(ph)[None],rr*np.sin(ph)[None];uv=np.stack([.5-X/(2*T.R),.5-Y/(2*T.R)],-1);h=look2(cv2.resize(cv2.GaussianBlur(np.maximum(RH,-.010),(0,0),7.),(1024,1024),interpolation=cv2.INTER_AREA),uv[...,0],uv[...,1]);P=T.E+T.x*X[...,None]+T.y*Y[...,None]-T.d*(h+.010*look2(N1,X*.8,Y*.8)-.016)[...,None];dk=1-.45*ss(.955,1.,u)[:,None]*np.ones((1,m));w.mesh(P.reshape(-1,3),grid(m,k)[:,::-1],s.mEnd,U=uv.reshape(-1,2),C=np.repeat(dk.reshape(-1,1),3,1))
        g=np.linspace(0,1,34)[:,None];inn=P[-1];R3=inn[None]*(1-g[...,None])+B[None]*g[...,None];lay=np.sin(g*38+2.2*look2(N1,ph*.6,ph*.2)[None]+1.6*look2(N2,ph*3.,ph)[None]);R3=R3-T.d*((.0016*lay+.0050*look2(N2,ph[None]*4.+g*.7,g*1.1+ph[None])+.0024*look2(N2,ph[None]*17.+g*3.,g*4.1+ph[None]))*np.sin(np.pi*g))[...,None];c=np.where((g<.14)[...,None],A([.050,.022,.012]),A([.150,.066,.034])*(1+.45*lay[...,None])*(.78+.34*look2(N2,ph[None]*5+g,g*2+ph[None])[...,None]+.22*look2(N2,ph[None]*23+g*2,g*7+ph[None])[...,None]));w.mesh(R3.reshape(-1,3),grid(m,34)[:,::-1],s.mWood,C=np.clip(c,.01,1).reshape(-1,3));s.rim=(ph,B)
    def floor(s):
        a=s.q;g=lambda n,p,lo,hi:lo+(hi-lo)*np.linspace(0,1,n)**p
        x=np.concatenate([-g(60,1.6,1.3,16)[::-1],np.linspace(-1.3,1.3,int(620*a))[1:-1],g(60,1.6,1.3,16)]);z=np.concatenate([-g(90,1.8,1.1,18)[::-1],np.linspace(-1.1,1.25,int(560*a))[1:],np.linspace(1.25,4,20)[1:]]);Z,X=np.meshgrid(z,x,indexing='ij');h=ground(X,Z);h=h+.0030*nz(N2,X,Z,.22)+.0016*nz(N2,X,Z,.07);P=np.stack([X,h,Z],-1);k=np.clip(.5+.5*nz(N2,X,Z,.30)+.4*nz(N2,X,Z,.08),0,1.4)[...,None];c=A([.022,.013,.008])*(1-k)+A([.072,.042,.022])*k;mm=s.mossy(X,Z)[...,None];c=c*(1-.8*mm)+A([.022,.036,.008])*.8*mm;s.w.mesh(P.reshape(-1,3),grid(len(x),len(z))[:,::-1],s.mGr,C=(c*A([13.,13.,17.])).reshape(-1,3),U=(P[...,[0,2]]*1.35+.2).reshape(-1,2))
    def mossy(s,x,z):
        """0..1 how much moss grows here"""
        m=ss(-.10,.55,nz(N1,x,z,1.05)+.45*nz(N2,x,z,.9)+.55*ss(.30,.95,np.hypot(x-.05,z-.1))-.1);bed=ss(.36,.24,np.hypot(x*.80,(z-.02)));t=(np.stack([x,0*x,z],-1)-s.T.E)@s.T.d;return np.clip(m*(1-bed),0,1)
    def gn(s,x,z,e=.006):
        return un(np.stack([-(ground(x+e,z)-ground(x-e,z))/(2*e),np.ones_like(x),-(ground(x,z+e)-ground(x,z-e))/(2*e)],-1))
    def view(s,p):
        """is it where the camera looks (with some room)?"""
        d=1.95-p[:,2];return (np.abs(p[:,0])<.50*d*.80+.10)&(d>.25)
    def moss(s):
        r,q=s.r,s.q;N=int(150000*q);x=r.uniform(-1.3,1.3,N);z=1.15-2.6*r.random(N)**1.15;k=(r.random(N)<s.mossy(x,z))&s.view(np.c_[x,0*x,z]);x,z=x[k],z[k];p=np.c_[x,ground(x,z)-.001,z];k=~s.inlog(p);p=p[k];n=s.gn(p[:,0],p[:,2]);kind=nz(N2,p[:,0],p[:,2],1.4)+.25*r.normal(size=len(p));far=ss(-.4,-1.2,p[:,2])
        a=kind>.35
        for m,c0,c1,h,l,ll in((~a,(.030,.050,.008),(.235,.335,.040),(.009,.019),13,.0040),(a,(.028,.048,.012),(.115,.225,.045),(.014,.032),17,.0058)):
            cv,at,tp=tufts(r,p[m],n[m],c0,c1,h,l,.00043,ll);s.hr.append((cv,at));s.dew.append(tp)
        # moss on the trunk: over its shoulder, in patches, thick by the rim
        T=s.T;N=int(120000*q);t=1.7*r.random(N)**1.25;ph=r.uniform(-1.5,1.75,N);up=np.sin(ph);u=look2(N1,ph*.33,t*.42)+.5*look2(N2,ph*.7,t*.9);pr=ss(.15,.75,u*.75+up*.95-.05)+.55*ss(-1.0,-1.35,ph)*ss(-.2,.5,u);hb=T.uv(t,ph);pr=pr*(.55+.45*ss(.010,.022,look2(T.H,hb[...,0],hb[...,1])));k=r.random(N)<pr;t,ph=t[k],ph[k];p=T.at(t,ph,-.001);k=s.view(p);t,ph,p=t[k],ph[k],p[k];n=T.out(ph);cv,at,tp=tufts(r,p,n,(.032,.052,.008),(.250,.330,.036),(.010,.024),13,.00045,.0046,lean=A([0,-.35,0]));s.hr.append((cv,at));s.dew.append(tp)
        N=int(26000*q);ph=r.uniform(-np.pi,np.pi,N);rr=T.R*(1-.62*r.random(N)**1.7);X,Y=rr*np.cos(ph),rr*np.sin(ph);k=r.random(N)<ss(.35,1.1,look2(N1,X*1.1+.3,Y*1.1)*.8+.6*look2(N2,X*1.2,Y*1.2)+.9*ss(.42,.58,rr)*ss(.1,-.5,Y)-.1);X,Y=X[k],Y[k];p=T.E+T.x*X[:,None]+T.y*Y[:,None]-T.d*(.010*look2(N1,X*.8,Y*.8)-.016)[:,None];k=s.view(p)&(rr[k]<T.R-.045);p=p[k];cv,at,tp=tufts(r,p,np.repeat(-T.d[None],len(p),0),(.030,.050,.008),(.215,.300,.036),(.005,.013),11,.00042,.0040,lean=A([0,.45,0]));s.hr.append((cv,at));s.dew.append(tp)
        # and long moss that hangs from the rim and the bark
        N=int(2600*q);ph=np.where(r.random(N)<.45,r.uniform(-.75,1.6,N),r.uniform(-.55,1.0,N));t=np.where(r.random(N)<.45,.012+.03*r.random(N),1.4*r.random(N)**1.3);k=look2(N1,ph*.5,t*.6+.3)+.4*r.normal(size=N)>.25;ph,t=ph[k],t[k];p=T.at(t,ph,.002);L=r.uniform(.02,.085,len(p))*(.5+.8*r.random(len(p)));kk=7;x=np.linspace(0,1,kk);o=T.out(ph);cv=np.zeros((len(p),kk,4),np.float32);sw=r.normal(size=(len(p),3))*.10
        for j,y in enumerate(x):cv[:,j,:3]=p+(o*(.25*y*(1-y))[...,None] if False else o*.22*y*(1-y))*L[:,None]+(A([0,-1.,0])*y+sw*y*y+r.normal(size=(len(p),3))*.012)*L[:,None];cv[:,j,3]=.00036*(1-.6*y)
        n=len(p);seg_=np.stack([cv[:,j:j+3] for j in(0,2,4)],1).reshape(-1,3,4);at=np.zeros((len(seg_),16),np.float32);c=(A([.075,.105,.022])*(.7+.7*r.random((n,1))))[:,None].repeat(3,1).reshape(-1,3);at[:,:3]=c;at[:,3:6]=c*1.2;at[:,6:9]=np.repeat(o,3,0);at[:,9]=.6;at[:,10]=1;s.hr.append((seg_,at));M=3 # little side leaves
        i=np.repeat(np.arange(n),16);y=r.random(len(i));j=np.minimum((y*(kk-1)).astype(int),kk-2);fr=(y*(kk-1)-j)[:,None];b=cv[i,j,:3]*(1-fr)+cv[i,j+1,:3]*fr;d=un(r.normal(size=(len(i),3))+A([0,-.8,0]));l=(.0022+.0022*r.random(len(i)))[:,None];c3=np.zeros((len(i),3,4),np.float32);c3[:,0,:3]=b;c3[:,1,:3]=b+d*l*.5;c3[:,2,:3]=b+d*l;c3[:,:,3]=A([.00028,.00034,.00005]);at=np.zeros((len(i),16),np.float32);c=A([.12,.165,.030])*(.7+.7*r.random((len(i),1)));at[:,:3]=c*.8;at[:,3:6]=c*1.3;at[:,6:9]=o[i];at[:,9]=.6;at[:,10]=1;s.hr.append((c3,at))
    def inlog(s,p,m=-.02):
        T=s.T;v=p-T.E;t=v@T.d;w=v-t[:,None]*T.d;return (t>-.004)&(np.linalg.norm(w,axis=1)<T.R+m)
    def spots(s,n,x0,x1,z0,z1,far=.0,free=.0,mi=None):
        """n places on the ground, not in the log and not under the fox"""
        r=s.r;x=r.uniform(x0,x1,n*4);z=r.uniform(z0,z1,n*4);p=np.c_[x,ground(x,z),z];k=~s.inlog(p,.03)&(((x/.262)**2+((z-.01)/.262)**2)>(1+free)**2);
        if mi is not None:k&=mi(x,z)
        return p[k][:n]
    def litter(s):
        r,q=s.r,s.q;N=int(15000*q)                                                     # needles, in pairs, brown and orange
        p=s.spots(N,-1.2,1.2,-1.1,1.1);k=(r.random(len(p))<1-.72*s.mossy(p[:,0],p[:,2]))&s.view(p);p=p[k];b=s.spots(int(2600*q),-.34,.36,-.30,.36,free=-.35);p=np.concatenate([p,b]);n=s.gn(p[:,0],p[:,2]);N=len(p);a=r.uniform(0,6.283,N);d=np.c_[np.cos(a),0*a,np.sin(a)];d=un(d-n*(d*n).sum(1,keepdims=True)+n*r.normal(size=(N,1))*.12);L=r.uniform(.035,.075,N);cv=[];at=[];k3=np.linspace(-.5,.5,3)
        for j in(0,1):
            e=un(d+np.cross(n,d)*(.10*(j*2-1)));c=np.zeros((N,3,4),np.float32);bd=r.normal(size=(N,1))*.05
            for i,x in enumerate(k3):c[:,i,:3]=p+n*(.0022+.004*r.random((N,1))*(1 if i==0 else 1))+e*(x*L)[:,None]+np.cross(n,e)*bd*(x*x*4)*L[:,None];c[:,i,3]=.00050*(1-.55*abs(x*2)**3)
            for i,x in enumerate(k3):g=ground(c[:,i,0].astype(float),c[:,i,2].astype(float));c[:,i,1]=np.maximum(c[:,i,1],g+.0012)
            h=r.random((N,1));z=(A([.30,.115,.030])*h+A([.13,.055,.022])*(1-h))*(.6+.7*r.random((N,1)));t=np.zeros((N,16),np.float32);t[:,:3]=z*.6;t[:,3:6]=z*1.15;t[:,6:9]=n;t[:,9]=.40;t[:,10]=.55;cv.append(c);at.append(t)
        s.hr.append((np.concatenate(cv),np.concatenate(at)))
        V=lambda *a:s.w.mesh(*a[:2],s.mLeaf,C=a[2]);pal=[(.62,.235,.030),(.50,.105,.020),(.30,.105,.035),(.70,.38,.060),(.20,.075,.032),(.42,.060,.022)]
        P=np.concatenate([s.spots(int(150*q)+20,-1.1,1.1,-.9,.95),s.spots(46,-.52,.55,-.05,.60)]);n=s.gn(P[:,0],P[:,2])
        for p_,n_ in zip(P,n):
            L=r.uniform(.026,.060);v,f,c=leaf(r,L,L*r.uniform(.24,.34),pal[int(r.integers(6))],(.50,.30,.12),.55,tooth=.10 if r.random()<.5 else 0);v=place(v,p_+A([0,.0035+.009*r.random()+.012*s.mossy(p_[0],p_[2]),0]),n_+r.normal(size=3)*.28,r.uniform(0,6.28));V(v,f,c)
        n=int(5200*q);x=r.uniform(-3.5,6.5,n);z=-.75-7.*r.random(n)**1.5;p=np.c_[x,ground(x,z)+.006,z];p=p[~s.inlog(p,.02)];n=len(p);v,f,c=leaf(r,1.,.30,(1,1,1),(1.3,1.2,1.),.6,5,7);nn=un(s.gn(p[:,0],p[:,2])+r.normal(size=(n,3))*.38);a=r.uniform(0,6.28,n);t=un(np.cross(nn,np.c_[np.cos(a),0*a,np.sin(a)]));b=np.cross(t,nn);L=r.uniform(.035,.085,n)*(1+.10*np.abs(p[:,2]));V=(p[:,None]+(t[:,None]*v[None,:,:1]+nn[:,None]*v[None,:,1:2]+b[:,None]*v[None,:,2:3])*L[:,None,None]).reshape(-1,3);k=len(v);F_=(f[None].astype(np.int64)+(np.arange(n)*k)[:,None,None]).reshape(-1,3);C=(A(pal)[r.integers(0,6,n)]*(.45+.75*r.random((n,1))))[:,None]*c[None];s.w.mesh(V,F_,s.mLeaf,C=C.reshape(-1,3))
        N=int(26000*q);x=r.uniform(-2.5,5.5,N);z=-.9-5.*r.random(N)**1.5;p=np.c_[x,ground(x,z),z];k=(nz(N1,x,z,2.1)+.5*nz(N2,x,z,2.)>.10)&~s.inlog(p);p=p[k];cv_,at_,_=tufts(r,p,s.gn(p[:,0],p[:,2]),(.030,.050,.008),(.20,.29,.036),(.020,.055),9,.0012,.014);s.hr.append((cv_,at_))
        # twigs
        for p_ in s.spots(26,-1.1,1.1,-.8,.9):
            a=r.uniform(0,6.28);L=r.uniform(.06,.20);k=9;x=np.linspace(-.5,.5,k);d=A([math.cos(a),0,math.sin(a)]);C=p_+d*(x*L)[:,None]+np.cross([0,1,0],d)*(np.cumsum(r.normal(size=k))*.0022)[:,None];C[:,1]=ground(C[:,0],C[:,2])+.0055+.004*r.random(k);R=r.uniform(.0016,.0036)*(1-.35*np.linspace(0,1,k))*(1+.12*r.normal(size=k));T=un(np.gradient(C,axis=0));sd=un(np.cross(T,[0,1,0]));u2=np.cross(sd,T);an=np.linspace(0,2*np.pi,9);P=(C[:,None]+(sd[:,None]*np.cos(an)[None,:,None]+u2[:,None]*np.sin(an)[None,:,None])*R[:,None,None]).reshape(-1,3);s.w.mesh(P,grid(9,k),s.mWood,C=(A([.115,.066,.040])*(1+.4*r.normal(size=(len(P),1)))).clip(.01,1))
    def shrooms(s):
        r=s.r;R_=[];mt=dict(cap=s.mCap,gill=s.mGill,stem=s.mStem)
        def put(p,h,R,col=(.62,.150,.022),tilt=.12,yaw=None,bell=.6,n=None):
            o,foot=mushroom(r,h,R,col,bell);n=un(A([0,1,0])+r.normal(size=3)*tilt if n is None else n);y=r.uniform(0,6.28)
            for v,f,c,k in o:s.w.mesh(place(v-foot,p,n,y),f,mt[k],C=c)
            R_.append(p+n*h)
        g=lambda x,z:A([x,float(ground(A([x]),A([z]))[0]),z])
        for x,z,h,R,b in((-.500,.235,.112,.046,.62),(-.565,.285,.078,.034,.75),(-.430,.268,.060,.027,.85),(-.602,.215,.050,.021,.9),(-.470,.325,.036,.0165,1.),(-.536,.345,.027,.012,1.1),(-.400,.215,.040,.0165,.9)):put(g(x,z),h,R,bell=b)
        for x,z,h,R in((.462,.255,.046,.0185),(.492,.225,.034,.0135),(.448,.215,.026,.0105),(.520,.262,.022,.0085),(-.215,.475,.024,.0090),(-.195,.492,.017,.0065)):put(g(x,z),h,R,(.70,.235,.030),bell=.85)
        for p in s.spots(16,-.95,.95,-.55,.75):put(p,r.uniform(.014,.032),r.uniform(.005,.012),(.72,.27,.045),bell=1.)
        # small bells that grow out of the bark, and shelves
        T=s.T
        for k in range(26):
            c=(.15,-.50) if k<9 else (.40,-.36) if k<17 else (.86,-.34);t=c[0]+r.normal()*.045;ph=c[1]+r.normal()*.055;p=T.at(A([t]),A([ph]),-.004)[0];o=T.out(A([ph]))[0];put(p,r.uniform(.016,.034),r.uniform(.0065,.0145),(.74,.26,.040),n=un(o*.55+A([0,1,0])+r.normal(size=3)*.12),bell=.8)
        for t,ph,R in((.36,.02,.075),(.43,-.12,.055),(.31,-.20,.040),(.80,-.04,.090),(.88,-.20,.060),(.74,.16,.050),(1.25,.05,.10),(.10,.10,.045),(.055,-.10,.032),(.095,-.35,.040),(.150,-.30,.030),(.27,-.50,.046),(.345,-.56,.030),(.56,-.40,.055),(.66,-.52,.036)):
            nu,nv=60,26;a=np.linspace(-1.75,1.75,nu);x=np.linspace(0,1,nv);o=T.out(A([ph]))[0];b=T.at(A([t]),A([ph]),-.012)[0];sd=un(np.cross([0,1,0],o));up=un(np.cross(o,sd));up=up if up[1]>0 else -up;ed=1+.07*np.sin(a*5+t*30)+.04*np.sin(a*11)
            for top in(1,0):
                X,A2=np.meshgrid(x,a,indexing='ij');rr=X*R*ed[None];rib=.028*np.sin(X*R/.0052*2)+.02*np.sin(X*31+t*9);yy=(R*.30*(1-X**2.2)*(1+rib*3)+R*.02) if top else (-R*.10*(1-X)+R*.02-.0008*np.cos(rr*2600)*0);P=b+o*(rr*np.cos(A2*.86))[...,None]+sd*(rr*np.sin(A2*.86))[...,None]*1.05+A([0,1,0])*yy[...,None]
                z=(X*R/.0088+.5*np.sin(A2*3+t*7)*.25);zz=.5+.5*np.sin(z*6.283*.5);ca=(A([.30,.085,.028])*(1-zz[...,None])+A([.115,.045,.022])*zz[...,None]);e=ss(.80,.95,X)[...,None];ca=ca*(1-e)+A([.78,.47,.20])*e if top else np.broadcast_to(A([.66,.47,.27]),P.shape)*(1-.25*(1-X[...,None]));s.w.mesh(P.reshape(-1,3),grid(nu,nv)[:,::-1] if top else grid(nu,nv),s.mStem,C=np.clip(ca,.004,1).reshape(-1,3))
        s.lampat=R_
    def plants(s):
        r=s.r;g=lambda x,z:A([x,float(ground(A([x]),A([z]))[0]),z])
        def put(p,yaw,tilt,L,**k):
            v,f,c,C=fern(r,L,**k);cy,sy=math.cos(yaw),math.sin(yaw);Rm=A([[cy,0,sy],[0,1,0],[-sy,0,cy]]);v=v@Rm.T+p;s.w.mesh(v,f,s.mGreen,C=c);C=C@Rm.T+p;n=len(C)-1;cv=np.zeros((n-1,3,4),np.float32)
            for j in range(3):cv[:,j,:3]=C[:n-1]+(C[1:n]-C[:n-1])*(j/2)
            cv[...,3]=.0010*(L/.3)*(1-.75*np.linspace(0,1,n-1))[:,None];at=np.zeros((n-1,16),np.float32);at[:,:3]=at[:,3:6]=A([.10,.075,.020]);at[:,7]=1;at[:,9]=.5;at[:,10]=.8;s.hr.append((cv,at))
        for (x,z),n,L in(((.80,-.22),7,.34),((1.02,.18),6,.30),((-.80,.02),6,.28),((.62,-.72),6,.42),((1.25,-.7),7,.46),((.20,-1.35),6,.46),((-.92,.62),5,.22),((.62,.93),6,.24),((-.60,.98),5,.20)):
            a0=r.random()*6.28
            for k in range(n):put(g(x,z)+A([r.normal()*.012,-.004,r.normal()*.012]),a0+k*6.283/n+r.normal()*.25,0,L*r.uniform(.70,1.1),droop=r.uniform(.6,1.15),pairs=17 if L<.3 else 21,curl=0. if r.random()<.8 else 1.1)
        T=s.T
        for t,ph,y in((.50,.62,.4),(.95,.42,-.3),(1.4,.55,.2)):                          # little ferns on the bark
            p=T.at(A([t]),A([ph]),-.004)[0]
            for k in range(4):put(p,math.atan2(T.x[0],T.x[2])+y+r.normal()*.8,0,r.uniform(.09,.15),droop=1.3,pairs=13)
        # wood sorrel: threads and clover leaves
        P=np.concatenate([s.spots(95,-.75,.80,.02,.70,free=.10,mi=lambda x,z:nz(N2,x,z,1.1)>.1),s.spots(60,-1.1,1.1,-.8,.0,free=.2)])
        for p in P:
            h=r.uniform(.022,.050);tp=p+A([r.normal()*.010,h,r.normal()*.010]);v,f,c=sorrel(r,r.uniform(.0085,.0135),(.105,.255,.040) if r.random()<.8 else (.14,.20,.05));n=un(A([r.normal()*.25,1,r.normal()*.25+.15]));s.w.mesh(place(v,tp,n,r.uniform(0,6.28)),f,s.mGreen,C=np.clip(c,0,1));cv=np.zeros((1,3,4),np.float32);cv[0,0,:3]=p;cv[0,1,:3]=(p+tp)/2+A([r.normal()*.003,0,r.normal()*.003]);cv[0,2,:3]=tp;cv[0,:,3]=.00050;at=np.zeros((1,16),np.float32);at[:,:3]=A([.18,.075,.035]);at[:,3:6]=A([.16,.20,.05]);at[:,7]=1;at[:,9]=.5;at[:,10]=.8;s.hr.append((cv,at));s.dew.append((tp+n*.0012)[None])
        # fine grass in a few places
        for (x,z),n in(((.58,.10),60),((-.70,.45),46),((.95,-.35),80),((-.98,.25),60),((.40,-.95),90)):
            b=np.c_[x+r.normal(size=n)*.035,0*np.zeros(n),z+r.normal(size=n)*.03];b[:,1]=ground(b[:,0],b[:,2]);k=~s.inlog(b,.02);b=b[k];n=len(b);L=r.uniform(.07,.20,n);d=un(np.c_[r.normal(size=n)*.35,np.ones(n),r.normal(size=n)*.35]);q=np.c_[r.normal(size=n),-.55*np.ones(n),r.normal(size=n)]*.45;cv=[];x_=np.linspace(0,1,9);Q=np.stack([b+(d*y+q*y*y)*L[:,None] for y in x_],1);w=.00075*(1-.9*x_**1.5);C=np.concatenate([Q,np.broadcast_to(w[None,:,None],(n,9,1))],-1).astype(np.float32);S=np.stack([C[:,j:j+3] for j in(0,2,4,6)],1).reshape(-1,3,4);at=np.zeros((len(S),16),np.float32);c=np.repeat(A([.085,.165,.035])*(.7+.7*r.random((n,1))),4,0)*np.tile(A([.7,.9,1.1,1.4]),n)[:,None];at[:,:3]=c;at[:,3:6]=c*1.15;at[:,7]=1;at[:,9]=.42;at[:,10]=1;s.hr.append((S,at));s.dew.append(Q[:,5])
    def cones(s):
        r=s.r
        for x,z,yaw,k in((.395,.470,.6,1.),(-.330,.560,2.2,.85),(.70,.36,1.4,.9),(-.86,.40,.2,1.)):
            v,f,c=cone(r);v=v*k;h=float(ground(A([x]),A([z]))[0]);cy,sy=math.cos(yaw),math.sin(yaw);v=v@A([[cy,0,sy],[0,1,0],[-sy,0,cy]]).T+A([x,h+.015*k,z]);s.w.mesh(v,f,s.mWood,C=np.clip(c,0,1))
    def back(s):
        """the wood behind: great trunks in the dusk, and the last light at the end of it"""
        r=s.r;T=s.T
        for x,z,R in((1.55,-2.7,.20),(2.9,-3.6,.34),(.55,-5.2,.30),(4.6,-5.6,.46),(2.0,-7.0,.36),(3.5,-9.,.40),(-2.6,-3.2,.42),(-3.9,-5.5,.5),(6.8,-7.5,.5),(.2,-9.5,.42),(5.4,-11.,.5),(1.3,-12.,.45),(-1.6,-8.,.4),(-1.9,-1.1,.16)):
            nu,nt=150,120;ph=np.linspace(0,2*np.pi,nu);y=np.linspace(-.4,7.,nt);Y,F_=np.meshgrid(y,ph,indexing='ij');u=F_*R/BS+x;v=Y/BS+z*.3;h=look2(T.H,u,v);rr=R*(1+.45*np.exp(-np.maximum(Y,0)/.35)*(1+.35*np.sin(F_*5+x)))+h*1.6;g=float(ground(A([x]),A([z]))[0]);P=np.stack([x+rr*np.cos(F_),Y+g,z+rr*np.sin(F_)],-1);s.w.mesh(P.reshape(-1,3),grid(nu,nt)[:,::-1],s.mBark,U=np.stack([u,v],-1).reshape(-1,2))
        X=np.linspace(-26,26,120);Y=np.linspace(-1.,16,60);YY,XX=np.meshgrid(Y,X,indexing='ij');Zz=-17.+0*XX;e=np.exp(-((YY-1.0)/1.5)**2);s1=.62+.38*nz(N1,XX,YY*2.,22.);warm=np.exp(-((XX-5.5)/8.)**2);c=A([.030,.040,.105])[None,None]*(.8+.4*nz(N1,XX,YY,30.))[...,None]+(A([1.55,.42,.085])*(e*s1.clip(.1,2)*(.25+.95*warm))[...,None])+A([.16,.09,.22])*np.exp(-((YY-3.4)/2.6)**2)[...,None];s.w.mesh(np.stack([XX,YY,Zz],-1).reshape(-1,3),grid(120,60),s.mGlow,C=np.clip(c,0,4).reshape(-1,3))
        for k in range(130):                                                            # low bushes, dark, out of focus
            x=r.uniform(-7,8);z=-r.uniform(2.4,10.);g=float(ground(A([x]),A([z]))[0]);L=r.uniform(.25,.8)
            if s.inlog(A([[x,g+.1,z]]),.15)[0]:continue
            v,f,c,_=fern(r,L*.7,9,(.045,.085,.028),r.uniform(.4,1.),step=.030);v=v*1.3;a=r.random()*6.28;cy,sy=math.cos(a),math.sin(a);s.w.mesh(v@A([[cy,0,sy],[0,1,0],[-sy,0,cy]]).T+A([x,g,z]),f,s.mGreen,C=c)
    def drops(s):
        """dew: small bright beads on the tips of moss and grass"""
        r=s.r;P=np.concatenate(s.dew);t=(P-s.T.E)@s.T.d;P=P[s.view(P)&(P[:,2]>-.45)&~((np.abs(t)<.05)&(P[:,1]>.07))];near=ss(1.,.1,np.abs(P[:,2]-.25));k=r.random(len(P))<(1000*s.q+100)*(.2+1.8*near)/len(P);X=P[k];n=len(X);R=.00030+.00056*r.random(n)**2.2
        cv=np.zeros((n,s.hr[0][0].shape[1],4),np.float32);m=cv.shape[1]
        for j in range(m):cv[:,j,:3]=X+A([0,1,0])*((j/(m-1)-.5)*R*.9)[:,None];cv[:,j,3]=R
        at=np.zeros((n,16),np.float32);at[:,:6]=.92;at[:,6:9]=A([.3,.8,.5]);at[:,9]=.12;at[:,10]=1.;s.hr.append((cv,at))
    def gobo(s,sun,at=(.10,.12,.05),dist=2.3,n=4300,seed=5,wide=1.9,holes=((.10,.12,.05,.36,.18),(-.50,.09,.27,.13,.10),(.14,.0,.44,.20,.055),(.26,.47,-.35,.15,.11),(.62,.22,-.55,.13,.09),(-.10,.70,-.13,.05,.04))):
        """leaves between the sun and the fox, with one gap: a single beam comes down. hole: half width and half height of the gap"""
        r=np.random.default_rng(seed);L=un(sun);c=A(at)+L*dist;a=un(np.cross(L,[0,1,0]));b=np.cross(a,L);V,F_=[],[];m=0
        for k in range(n):
            x,y=r.uniform(-wide,wide),r.uniform(-wide*.62,wide*.8);z=r.uniform(.05,.11);q=9.
            for i,h in enumerate(holes):
                e=A(h[:3])-A(at);u_,v_=(x-e@a)/h[3],(y-e@b)/h[4];q0=math.hypot(u_,v_);g_=math.atan2(v_,u_);q0*=1+.16*math.sin(3*g_+1+i)+.10*math.sin(7*g_+i);q=min(q,1+(q0-1)*h[3]/.36 if q0>1 else q0)
            if q<1+z*2.2+.22*r.random()**2:continue
            t=r.random()*6.28;u,w=math.cos(t),math.sin(t);n_=9;an=np.linspace(0,2*np.pi,n_,endpoint=False);lx=z*np.cos(an);ly=z*.45*np.sin(an);P=c+a*(x+lx*u-ly*w)[:,None]+b*(y+lx*w+ly*u)[:,None]+L*r.uniform(-.25,.25);V.append(P);F_.append(np.stack([np.zeros(n_-2,int),np.arange(1,n_-1),np.arange(2,n_)],1)+m);m+=n_
        s.w.mesh(np.concatenate(V),np.concatenate(F_),s.mGob)
    def motes(s,t,n=300,seed=2):
        """dust that floats in the light: very short hairs, drifting"""
        r=np.random.default_rng(seed);p=np.c_[r.uniform(-.75,.95,n),r.uniform(.02,.62,n),r.uniform(-.75,.42,n)];v=np.c_[r.normal(size=n)*.010-.012,r.normal(size=n)*.006+.004,r.normal(size=n)*.010];f=r.uniform(0,6.28,(n,3));q=p+v*t+.006*np.sin(f+t*A([.9,.7,1.1])*(.6+.8*r.random((n,1))));R=.00016+.00020*r.random(n)**2.5;d=un(r.normal(size=(n,3)));cv=np.zeros((n,3,4),np.float32)
        for j in range(3):cv[:,j,:3]=q+d*(R*1.2*(j-1))[:,None];cv[:,j,3]=R
        at=np.zeros((n,16),np.float32);at[:,:6]=.75;at[:,6:9]=A([0,0,1.]);at[:,9]=.6;at[:,10]=1.;return cv,at
