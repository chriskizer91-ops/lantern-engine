"""The place behind the great fall (d3): a wet cliff that bends round the pool, moss, ferns, grass and hanging ivy on its ledges, and a misty valley with firs towards the sun.
   All of it is modelled here, for the light painter. x = along the fall, y = up from the pool, z = out from the cliff towards us (metres).   w=build()  -> a Wood with everything in it"""
import sys,os,math,time,numpy as np,cv2
_H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_H)
import castpaint as C
from wood import Wood,Mat,D,p,f32,PLAIN,LEAF,WATER,ROCK
DIR=_H+'/../work/fall/set';os.makedirs(DIR,exist_ok=True)
import ctypes as ct
D.wood_far.argtypes=[ct.c_void_p,ct.c_float]
_L=np.random.default_rng(11).random((64,64,64)).astype(np.float32)*2-1
def noise(x,y,z=0.,k=0):
    """smooth noise -1..1 at any places"""
    x,y,z=np.broadcast_arrays(np.asarray(x,np.float32)+17.3*k,np.asarray(y,np.float32)+7.7*k,np.asarray(z,np.float32)+3.1*k);i=[np.floor(a).astype(np.int32) for a in(x,y,z)];f=[a-b for a,b in zip((x,y,z),i)];f=[a*a*(3-2*a) for a in f];i=[a&63 for a in i];j=[(a+1)&63 for a in i]
    a=_L[i[0],i[1],i[2]]*(1-f[0])+_L[j[0],i[1],i[2]]*f[0];b=_L[i[0],j[1],i[2]]*(1-f[0])+_L[j[0],j[1],i[2]]*f[0];c=_L[i[0],i[1],j[2]]*(1-f[0])+_L[j[0],i[1],j[2]]*f[0];d=_L[i[0],j[1],j[2]]*(1-f[0])+_L[j[0],j[1],j[2]]*f[0]
    a=a*(1-f[1])+b*f[1];c=c*(1-f[1])+d*f[1];return a*(1-f[2])+c*f[2]
def fbm(x,y,z=0.,o=4,k=0,g=.5):
    s=0;a=1.;n=0
    for i in range(o):s=s+a*noise(np.asarray(x)*2.03**i,np.asarray(y)*2.03**i,np.asarray(z)*2.03**i,k+i);n+=a;a*=g
    return s/n
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def hsh(i,k=0):x=np.sin(np.asarray(i,np.float64)*127.1+k*311.7+17.3)*43758.5453;return (x-np.floor(x)).astype(np.float32)
# ---- the line of the cliff seen from above. t = metres along it: t=0 where the fall's left edge meets the bend, t>0 comes round towards us on the left, t<0 runs behind the water to the right
R0=5.5;XC=-16.0;ZB=-2.3
def plan(t):
    t=np.asarray(t,np.float32);a=np.clip(t/R0,0,1.42);x=XC-R0*np.sin(a);z=ZB+R0*(1-np.cos(a));nx=np.sin(a);nz=np.cos(a);back=np.minimum(t,0);x=x-back;over=np.maximum(t-1.42*R0,0);x=x-over*math.cos(1.42);z=z+over*math.sin(1.42);return x,z,nx,nz
def facets(x,y,k,flat=0.):
    """broken stone: every cell of a crooked net is one face with its own tilt.  -> how far out, 0..1 distance from the nearest crack"""
    X,Y=np.floor(x),np.floor(y);f1=np.full(x.shape,9.,np.float32);f2=f1.copy();o=np.zeros_like(f1)
    for j in(-1,0,1):
        for i in(-1,0,1):
            cx,cy=X+i,Y+j;n=cx*57+cy*131+k*977;px=cx+.08+.84*hsh(n,1);py=cy+.08+.84*hsh(n,2);dx=x-px;dy=y-py;d=dx*dx+dy*dy+.12*hsh(n,3);h=(hsh(n,4)-.5)+(hsh(n,5)-.5)*1.1*dx+(hsh(n,6)-.5-flat)*1.1*dy;m=d<f1;f2=np.where(m,f1,np.minimum(f2,d));o=np.where(m,h,o);f1=np.where(m,d,f1)
    return o.astype(np.float32),np.sqrt(f2)-np.sqrt(f1)
def bulge(t,y):
    """how far the rock stands out, metres"""
    t=np.asarray(t,np.float32);y=np.asarray(y,np.float32);w=1.1*fbm(t*.16,y*.16,0,3,1);wx=.35*fbm(t*.7,y*.7,2.,3,3);wy=.30*fbm(t*.6,y*.8,6.,3,4)
    # a few long ledges, each hanging over the one below
    q=y*.36+.75*fbm(t*.11,y*.05,3.,2,5)+.35*np.floor(t*.21+.5*noise(t*.3,y*.2,0,6))*.37;u=q-np.floor(q);led=.95*(u**1.3)*(1-ss(.86,1.,u))*(.55+.7*hsh(np.floor(q),9))
    a,e1=facets((t+wx)*.40,(y+wy)*.62,1,.25);b,e2=facets((t+wx*1.5)*1.25,(y+wy*1.4)*1.7,2,.12);c,e3=facets((t+wx)*4.1,(y+wy)*5.6,3);chip=fbm(t*1.7,y*2.3,1.,4,20)
    return w+led+.85*a+.27*b+.060*c+.09*chip-.22*(1-ss(0,.13,e1))-.07*(1-ss(0,.12,e2))-.014*(1-ss(0,.12,e3))
def wall(t,y):
    """places on the cliff"""
    x,z,nx,nz=plan(t);b=bulge(t,y);lean=.05*(y-6);b=b+lean*0;return np.stack([x+nx*b,y+0*b,z+nz*b],-1)
def grid(ts,ys):
    T,Y=np.meshgrid(ts.astype(np.float32),ys.astype(np.float32));P=wall(T,Y);du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0);N=np.cross(du,dv);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9;x,z,nx,nz=plan(T)
    s=np.sign((N*np.stack([nx,0*nx,nz],-1)).sum(-1).mean());return T,Y,P,N*s
def tris(h,w,off=0):
    i=np.arange(h*w,dtype=np.uint32).reshape(h,w);a,b,c,d=i[:-1,:-1],i[:-1,1:],i[1:,:-1],i[1:,1:];return np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([b,d,c],-1).reshape(-1,3)])+np.uint32(off)
def mossy(T,Y,N):
    """0..1 how much moss lies here"""
    up=N[...,1];n=fbm(T*.45,Y*.45,2.,4,40);n2=fbm(T*3.1,Y*3.1,2.,3,44);wet=np.exp(-((T+0.)/2.2)**2);return ss(-.10,.30,up*1.15+.55*n+.22*n2-.20-.55*wet+.05*np.minimum(np.maximum(T,0),6))
def skin(ts,ys,W,H,seed=0):
    """colour and fine relief of a piece of the cliff, drawn at W x H"""
    t=np.linspace(ts[0],ts[-1],W,dtype=np.float32);y=np.linspace(ys[0],ys[-1],H,dtype=np.float32);A=np.zeros((H,W,4),np.uint8);Nm=np.zeros((H,W,4),np.uint8);sm=(max(2,W//10),max(2,H//10));_,_,P_,N_=grid(np.linspace(ts[0],ts[-1],sm[0]),np.linspace(ys[0],ys[-1],sm[1]));up=cv2.resize(N_[...,1].astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
    m=(t[-1]-t[0])/W
    for a in range(0,H,256):
        b=min(H,a+258);T,Y=np.meshgrid(t,y[a:b]);h1=fbm(T*7,Y*9,0,5,50);h2=fbm(T*38,Y*44,0,3,60);cr=np.abs(fbm(T*2.2+.3*h1,Y*1.1,3.,5,70));crack=np.exp(-(cr/.018)**2);grain=noise(T*170,Y*170,0,80);h=.030*h1+.0065*h2+.0022*grain-.012*crack
        N3=np.zeros(T.shape+(3,),np.float32);N3[...,1]=up[a:b];M=mossy(T,Y,N3);M=ss(.35,.65,M+.30*h2+.15*h1)
        f1=noise(T*95,Y*95,1.,81);f2=noise(T*260,Y*260,1.,82);h=h*(1-.7*M)+M*(.010+.010*noise(T*22,Y*22,2.,83)+.0042*f1+.0018*f2)
        k=.5+.5*fbm(T*.9,Y*1.6,7.,4,90);run=ss(.15,.65,noise(T*3.1,Y*.12,4.,91)*.6+.5*noise(T*9.,Y*.25,4.,92)+.35)
        rock=np.stack([.060+.055*k,.066+.052*k,.072+.045*k],-1)*(1+.45*h1+.35*h2)[...,None]*(1-.45*run)[...,None];lic=ss(.42,.62,fbm(T*5,Y*5,8.,3,95))*(1-run);rock=rock*(1-lic[...,None]*.6)+np.float32([.24,.235,.17])*(.6*lic)[...,None]*(1+.4*h2)[...,None];rock*=(1-.55*crack)[...,None]
        g=.5+.5*noise(T*1.3,Y*1.3,3.,96);tip=(.55+.55*f1+.35*f2);mo=(np.float32([.030,.075,.010])*(1-g[...,None])+np.float32([.085,.150,.018])*g[...,None])*np.clip(.45+tip,.15,1.7)[...,None]
        c=rock*(1-M[...,None])+mo*M[...,None];n=min(256,H-a);gx=np.gradient(h,axis=1)/m;gy=np.gradient(h,axis=0)/((y[-1]-y[0])/H);q=np.sqrt(1+gx*gx+gy*gy);A[a:a+n,:,:3]=(np.clip(c[:n],0,1)**(1/2.2)*255+.5).astype(np.uint8);A[a:a+n,:,3]=(M[:n]*255).astype(np.uint8);Nm[a:a+n,:,0]=np.clip(.5-.5*(gx/q)[:n],0,1)*255;Nm[a:a+n,:,1]=np.clip(.5-.5*(gy/q)[:n],0,1)*255;Nm[a:a+n,:,2]=255*np.clip(1/q[:n],0,1);Nm[a:a+n,:,3]=255
    return A,Nm
def pinna():
    """picture of one leaflet of a fern: a midrib with little lobes. RGBA"""
    W,H=256,96;y,x=np.mgrid[0:H,0:W].astype(np.float32);u=x/W;v=(y/H-.5)*2;env=.92*np.sin(np.pi*np.clip(.06+.94*u,0,1)**.62)**.8*(1-.15*u);ph=(u*13-np.abs(v)*.9);lob=.60+.40*np.abs(np.sin(np.pi*ph))**.6;a=(np.abs(v)<env*lob*(.35+.65*(1-u)**.35)+.02)&(u<.985);vein=np.exp(-(v/.035)**2)*.5+.22*np.exp(-((np.mod(ph,1)-.5)/.10)**2)*(np.abs(v)<env)
    c=np.stack([.115+.10*u+.10*vein,.260+.13*u+.13*vein,.030+.02*u+.03*vein],-1)*(.85+.3*np.cos(ph*2*np.pi)[...,None]*.5);o=np.zeros((H,W,4),np.uint8);o[...,:3]=np.clip(c,0,1)**(1/2.2)*255;o[...,3]=cv2.GaussianBlur((a*255).astype(np.uint8),(3,3),0);return o
def heart():
    """picture of an ivy leaf"""
    n=128;y,x=np.mgrid[0:n,0:n].astype(np.float32);x=(x/n-.5)*2;y=y/n;a=np.arctan2(x,y-.32);r=np.hypot(x,(y-.32)*1.45);R=.50+.24*np.cos(3*a)*np.exp(-np.abs(a)*.15)+.20*np.exp(-(a/.30)**2)-.12*np.exp(-((np.abs(a)-math.pi)/.3)**2);al=r<R;v=np.exp(-(x/.03)**2)+sum(np.exp(-((np.abs(x)-(y-.32)*k-.02)/.022)**2)*(y>.3) for k in(.75,))*.7;c=np.stack([.075+.07*v,.170+.10*v,.030+.03*v],-1)*(1-.25*r[...,None]);o=np.zeros((n,n,4),np.uint8);o[...,:3]=np.clip(c,0,1)**(1/2.2)*255;o[...,3]=al*255;return o
class Bag:
    """triangles that will stand in the place"""
    def __init__(s):s.P=[];s.N=[];s.C=[];s.U=[];s.F=[];s.M=[];s.n=0
    def add(s,P,N,U,F,m,col=None):
        P=np.asarray(P,np.float32).reshape(-1,3);k=len(P);s.P.append(P);s.N.append(np.asarray(N,np.float32).reshape(-1,3));s.U.append(np.asarray(U,np.float32).reshape(-1,2));col=np.float32([1,1,1]) if col is None else np.asarray(col,np.float32);s.C.append(np.broadcast_to(col if col.ndim<2 else col.reshape(-1,3),(k,3)));F=np.asarray(F,np.uint32).reshape(-1,3);s.F.append(F+np.uint32(s.n));s.M.append(np.broadcast_to(np.asarray(m,np.uint16),(len(F),)).copy());s.n+=k
def frame(d,up):
    """right, up from forward directions d (n,3)"""
    r=np.cross(d,up);r/=np.linalg.norm(r,axis=-1,keepdims=True)+1e-9;u=np.cross(r,d);return r,u
def ferns(bag,at,nr,size,m,mr,rng,fr=(7,12)):
    """fern plants: at (n,3) feet, nr (n,3) where the rock faces, size (n,)"""
    A=[];
    for q,n_,s in zip(at,nr,size):
        k=rng.integers(*fr);a0=rng.random()*6.3
        for i in range(k):
            a=a0+i*6.283/k+rng.normal()*.25;d=np.array([math.cos(a),0,math.sin(a)]);out=n_*np.array([1,.2,1]);d=d+out*(.9 if d@out<0 else .35);d/=np.linalg.norm(d);A.append((*q,*d,s*rng.uniform(.65,1.1),rng.uniform(.55,1.15),rng.uniform(1.4,2.5),rng.uniform(.75,1.3),rng.uniform(-.12,.12)))
    A=np.array(A,np.float32);n=len(A);K=20;Q=K*3;u=np.linspace(0,1,Q+1,dtype=np.float32);th=A[:,7:8]-A[:,8:9]*u**1.25;ds=A[:,6:7]/Q;h=np.cumsum(np.cos(th)*ds,1)-np.cos(th[:,:1])*ds;v=np.cumsum(np.sin(th)*ds,1)-np.sin(th[:,:1])*ds
    d=A[:,3:6];side=np.cross(d,[0,1,0]);side/=np.linalg.norm(side,axis=1,keepdims=True)+1e-9;d=d-np.array([0,1,0])*d[:,1:2];d/=np.linalg.norm(d,axis=1,keepdims=True)
    path=A[:,None,:3]+d[:,None]*h[...,None]+np.array([0,1,0])*v[...,None]+side[:,None]*(A[:,10:11]*A[:,6:7]*u**2)[...,None];tan=np.gradient(path,axis=1);tan/=np.linalg.norm(tan,axis=-1,keepdims=True)+1e-9;sd=np.broadcast_to(side[:,None],tan.shape);nm=np.cross(sd,tan);nm*=np.sign(nm[...,1:2]+1e-6)
    # stems: thin ribbons
    w=(.006*A[:,6:7]*(1.1-u))[...,None];P=np.stack([path-sd*w,path+sd*w],2);F=[];b=np.arange(n)[:,None]*(Q+1)*2+np.arange(Q)[None]*2;F=np.stack([b,b+1,b+2,b+1,b+3,b+2],-1);bag.add(P,np.repeat(nm[:,:,None],2,2),np.full((n*(Q+1)*2,2),.5),F,mr,np.repeat(np.float32([[.10,.085,.03]]),n*(Q+1)*2,0))
    # leaflets
    col=np.stack([A[:,9]*1.05,A[:,9],A[:,9]*.9],1)
    for sgn in(-1,1):
        i=np.arange(5,Q-1,2 if K>16 else 3);uu=u[i];l=(A[:,6:7]*.30*np.sin(np.pi*np.clip(.10+.90*uu,0,1)**.72)**.9)[...,None];o=path[:,i];t=tan[:,i];nn=nm[:,i];s_=sd[:,i]*sgn;dr=s_*.93+t*.36-np.array([0,1,0])*.10;dr/=np.linalg.norm(dr,axis=-1,keepdims=True);wd=np.cross(nn,dr);wd/=np.linalg.norm(wd,axis=-1,keepdims=True)+1e-9;hw=l*.125+.0035
        c0=o;c1=o+dr*l*.5+nn*l*.05;c2=o+dr*l-nn*l*.10;V=np.stack([c0-wd*hw,c0+wd*hw,c1-wd*hw,c1+wd*hw,c2-wd*hw,c2+wd*hw],2);U=np.broadcast_to(np.float32([[0,0],[0,1],[.5,0],[.5,1],[1,0],[1,1]]),V.shape[:3]+(2,));e=len(i);b=np.arange(n*e)[:,None]*6;F=b+np.array([[0,1,2,1,3,2,2,3,4,3,5,4]]);bag.add(V,np.repeat(nn[:,:,None],6,2),U,F,m,np.repeat(col,e*6,0))
def blades(bag,at,nr,L,m,rng,w0=.0035,droop=2.2,col=(.17,.26,.05)):
    """grass that grows out and hangs over. at (n,3)"""
    n=len(at);K=7;u=np.linspace(0,1,K+1,dtype=np.float32);a=rng.random(n)*6.283;d=np.stack([np.cos(a),0*a,np.sin(a)],1)*.7+nr*np.array([1,0,1])*.9;d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;th=(1.2-rng.random((n,1))*.8)-(droop+rng.random((n,1))*.9)*u**1.1;ds=L[:,None]/K;h=np.cumsum(np.cos(th)*ds,1)-np.cos(th[:,:1])*ds;v=np.cumsum(np.sin(th)*ds,1)-np.sin(th[:,:1])*ds;P=at[:,None]+d[:,None]*h[...,None]+np.array([0,1,0])*v[...,None];sd=np.cross(d,[0,1,0])[:,None];w=(w0*(1-u*.93)*(.7+.6*rng.random((n,1))))[...,None];V=np.stack([P-sd*w,P+sd*w],2);t=np.gradient(P,axis=1);N=np.cross(np.broadcast_to(sd,t.shape),t);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9;b=np.arange(n)[:,None]*(K+1)*2+np.arange(K)[None]*2;F=np.stack([b,b+1,b+2,b+1,b+3,b+2],-1);k=.6+.8*rng.random((n,1));cc=np.float32(col)*k*np.array([1,1,1])+np.float32([.05,.02,0])*rng.random((n,1));bag.add(V,np.repeat(N[:,:,None],2,2),np.full((n*(K+1)*2,2),.5),F,m,np.repeat(cc,(K+1)*2,0))
def ivy(bag,at,nr,L,m,mr,rng):
    """strands that hang down with leaves"""
    for q,n_,l in zip(at,nr,L):
        k=max(6,int(l/.035));u=np.linspace(0,1,k);ph=rng.random(3)*6.3;P=q+np.stack([.10*l*np.sin(u*4+ph[0])*u,-u*l,.05*l*np.sin(u*5+ph[1])*u],1)+n_*np.array([1,0,1])*(.10+.12*np.sin(u*3.1))[:,None];r=np.cross([0,1,0],n_);r/=np.linalg.norm(r)+1e-9
        w=.004;V=np.stack([P-r*w,P+r*w],1);b=np.arange(k-1)[:,None]*2;bag.add(V,np.broadcast_to(n_,(k,2,3)),np.full((k*2,2),.5),b+np.array([[0,1,2,1,3,2]]),mr,np.repeat(np.float32([[.09,.06,.035]]),k*2,0))
        s=(.045+.04*rng.random(k))*(1.15-.6*u);sg=np.where(np.arange(k)%2,1,-1)[:,None];ax=r*sg*(.5+.5*rng.random((k,1)))+n_*(.25+.35*rng.random((k,1)))-np.array([0,1,0])*(.55+.5*rng.random((k,1)));ax/=np.linalg.norm(ax,axis=1,keepdims=True);sd=np.cross(ax,n_+rng.normal(size=(k,3))*.35);sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-9;nn=np.cross(sd,ax);nn*=np.sign((nn*n_).sum(1,keepdims=True));s=s[:,None]
        V=np.stack([P-sd*s,P+sd*s,P-sd*s+ax*s*2+nn*s*.15,P+sd*s+ax*s*2+nn*s*.15],1);U=np.broadcast_to(np.float32([[0,0],[1,0],[0,1],[1,1]]),(k,4,2));b=np.arange(k)[:,None]*4;c=np.float32([1,1,1])*(.7+.7*rng.random((k,1)));bag.add(V,np.repeat(nn[:,None],4,1),U,b+np.array([[0,1,2,1,3,2]]),m,np.repeat(c,4,0))
def stars(bag,at,nr,m,rng):
    """small white flowers with a rosy heart"""
    n=len(at);d=nr*np.array([1,.3,1])+np.array([0,.55,0])+rng.normal(size=(n,3))*.25;d/=np.linalg.norm(d,axis=1,keepdims=True);r,u=frame(d,np.broadcast_to([0,1.,0],d.shape)+rng.normal(size=(n,3))*.2);s=(.016+.016*rng.random(n))[:,None]
    for j in range(5):
        a=j*1.2566+rng.random(n)[:,None]*.2;e=r*np.cos(a)+u*np.sin(a);f=-r*np.sin(a)+u*np.cos(a);o=at+d*.05;V=np.stack([o,o+e*s*.62-f*s*.36+d*s*.10,o+e*s*.62+f*s*.36+d*s*.10,o+e*s*1.12+d*s*.02],1);b=np.arange(n)[:,None]*4;c=np.stack([np.tile(np.float32([.62,.16,.26]),(n,1)),*[np.tile(np.float32([.86,.76,.80]),(n,1))]*3],1);bag.add(V,np.repeat(d[:,None],4,1),np.full((n*4,2),.5),b+np.array([[0,1,2,1,3,2]]),m,c)
def fir(rng,h):
    """one fir as triangles (n,3,3), foot at 0"""
    T=[];k=int(h*3.2)
    for i in range(k):
        f=(i+.5)/k;y=h*(.10+.90*f);r=h*.21*(1-f)**.85+.12;nb=int(6+5*(1-f))
        for a in np.arange(nb)*6.283/nb+rng.random()*6.3:
            e=np.array([math.cos(a),0,math.sin(a)]);q=r*rng.uniform(.7,1.15);s=np.array([-e[2],0,e[0]])*q*.24;b=np.array([0,y,0]);t=e*q+[0,y-q*rng.uniform(.25,.55),0];mid=e*q*.55+[0,y-q*.13,0];T+=[[b,mid-s,t],[b,t,mid+s]]
    w=.02*h;T+=[[[-w,0,0],[w,0,0],[0,h*.8,0]],[[0,0,-w],[0,0,w],[0,h*.8,0]]];return np.array(T,np.float32)
def build(detail=1.,verbose=True):
    t0=time.time();rng=np.random.default_rng(5);w=Wood(.05);D.wood_far(w.w,ct.c_float(700.));w.dir=DIR;blank=np.full((8,8,4),255,np.uint8);nz=np.random.default_rng(3).random((256,256,4)).astype(np.float32);b=sum(cv2.GaussianBlur(np.tile(nz,(3,3,1)),(0,0),q)[256:512,256:512]*q for q in(2,4,8));b=(b-b.min((0,1)))/(b.max((0,1))-b.min((0,1)));b=np.ascontiguousarray((b*255).astype(np.uint8))
    tex=lambda a,f=0:(D.wood_tex(w.w,a.shape[1],a.shape[0],p(np.ascontiguousarray(a)),f),C.ntex(w)-1)[1]
    for _ in range(11):tex(b)
    # the cliff in three pieces: the bend on the left (finest), behind the water, and the far right
    PC=[('bend',np.arange(-3.2,24.,.030/detail),np.arange(-1.,15.,.030/detail),.0045),('back',np.arange(-80.,-2.6,.065/detail),np.arange(-1.,15.,.065/detail),.015)];bag=Bag();M=[];base=dict(kind=PLAIN,map=-1,nrm=-1,bump=-1,cut=0.,col=(1,1,1),em=(0,0,0),rough=.8,spec=.04,trans=0.,bk=0.,grp=-1,shade=1.)
    def mat(**k):M.append({**base,**k});return len(M)-1
    for nm,ts,ys,px in PC:
        W_,H_=int((ts[-1]-ts[0])/px*min(1,detail)),int((ys[-1]-ys[0])/px*min(1,detail));f=f'{DIR}/{nm}_{W_}.npz'
        if os.path.exists(f):z=np.load(f);A,Nm=z['A'],z['N']
        else:A,Nm=skin(ts,ys,W_,H_);np.savez(f,A=A,N=Nm)
        a=tex(A);n=tex(Nm);rockm=mat(map=a,nrm=n,rough=.36 if nm=='bend' else .62,spec=.045 if nm=='bend' else .03,col=(1,1,1) if nm=='bend' else (.62,.66,.68));mossm=mat(map=a,nrm=n,rough=.92,spec=.015);T,Y,P,N=grid(ts,ys);U=np.stack([(T-ts[0])/(ts[-1]-ts[0]),(Y-ys[0])/(ys[-1]-ys[0])],-1);F=tris(*T.shape);mo=mossy(T,Y,N).ravel()[F[:,0]]>.5;bag.add(P,N,U,F,np.where(mo,mossm,rockm))
        if nm=='bend':keepT,keepY,keepP,keepN=T,Y,P,N
        if verbose:print(nm,A.shape,len(F),'%.1f s'%(time.time()-t0),flush=True)
    fm=mat(kind=LEAF,map=tex(pinna()),cut=.5,trans=.55,rough=.42,spec=.04);im=mat(kind=LEAF,map=tex(heart()),cut=.5,trans=.45,rough=.30,spec=.05);gm=mat(kind=LEAF,trans=.5,rough=.5);sm=mat(kind=LEAF,trans=.35,rough=.6);tr=mat(kind=PLAIN,rough=.9,spec=.02)
    # where things can grow: ledges on the bend
    up=keepN[...,1];y_=keepY;t_=keepT;ok=(up>.55)&(y_>1.0)&(t_>-1.5);I=np.flatnonzero(ok.ravel());PP=keepP.reshape(-1,3);NN=keepN.reshape(-1,3);x,z,nx,nz=plan(t_.ravel()[I]);out=np.stack([nx,0*nx,nz],1);dens=.35+.65*(fbm(t_.ravel()[I]*.5,y_.ravel()[I]*.5,0,2,120)>-.1)
    def pick(n,mind=None):
        c=I[rng.choice(len(I),size=min(n*4,len(I)),replace=False,p=dens/dens.sum())];q=PP[c];keep=[];
        if mind:
            from scipy.spatial import cKDTree;tr_=cKDTree(q);dead=np.zeros(len(q),bool)
            for i in range(len(q)):
                if dead[i]:continue
                keep.append(i);dead[tr_.query_ball_point(q[i],mind)]=True
                if len(keep)>=n:break
            c=c[keep]
        else:c=c[:n]
        x,z,nx,nz=plan(t_.ravel()[c]);return PP[c],np.stack([nx,0*nx,nz],1)
    a,o=pick(int(330*detail),.34);ferns(bag,a+[0,.01,0],o,.42+.62*rng.random(len(a))**1.6,fm,tr,rng);a,o=pick(int(420*detail),.16);ferns(bag,a,o,.16+.18*rng.random(len(a)),fm,tr,rng,(5,9))
    a,o=pick(260,.2);k=np.repeat(np.arange(len(a)),26);blades(bag,a[k]+rng.normal(size=(len(k),3))*.05*[1,.2,1],o[k],.16+.42*rng.random(len(k)),gm,rng)
    a,o=pick(150,.3);k=np.repeat(np.arange(len(a)),9);stars(bag,a[k]+rng.normal(size=(len(k),3))*.12*[1,.25,1]+[0,.03,0],o[k],sm,rng)
    e=np.flatnonzero((np.abs(up.ravel())<.35)&(y_.ravel()>5.)&(t_.ravel()>-.2));c=e[rng.choice(len(e),60,replace=False)];x,z,nx,nz=plan(t_.ravel()[c]);ivy(bag,PP[c],np.stack([nx,0*nx,nz],1),.7+2.4*rng.random(len(c)),im,tr,rng)
    # towards the sun: a valley full of mist, with firs standing on its sides
    gx=np.linspace(66,460,120,dtype=np.float32);gz=np.linspace(-140,220,120,dtype=np.float32);X,Z=np.meshgrid(gx,gz);
    def land(x,z):d=np.maximum(np.abs(z-24-.10*(x-24))-20-.05*(x-24),0);return -1.2+.33*d*(1+.35*noise(x*.03,z*.03,0,130))+1.5*noise(x*.05,z*.05,0,131)
    Yg=land(X,Z);G=np.stack([X,Yg,Z],-1);gn=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1));gn/=np.linalg.norm(gn,axis=-1,keepdims=True);gn*=np.sign(gn[...,1:2]);bag.add(G,gn,np.zeros(X.shape+(2,)),tris(*X.shape),tr,np.broadcast_to(np.float32([.035,.055,.02]),X.shape+(3,)).reshape(-1,3))
    K=[fir(rng,h) for h in(7,9,11,12,14,16,19)]
    for i in range(1500):
        x=130+rng.random()**1.3*300;z=-190+rng.random()*420;y=land(np.float32(x),np.float32(z))
        if y<.3 or noise(x*.035,z*.035,0,140)<-.12:continue
        q=K[rng.integers(7)]*rng.uniform(.8,1.25);a=rng.random()*6.3;c_,s_=math.cos(a),math.sin(a);q=q@np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]],np.float32)+np.float32([x,y-.3,z]);n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;n*=np.sign(n[:,1:2]+1e-6);bag.add(q,np.repeat(n[:,None],3,1),np.zeros((len(q)*3,2)),np.arange(len(q)*3),tr,np.float32([.018,.045,.030]))
    wm=mat(kind=WATER);X,Z=np.meshgrid(np.linspace(-60,120,60,dtype=np.float32),np.linspace(-8,90,40,dtype=np.float32));bag.add(np.stack([X,0*X+.0,Z],-1),np.broadcast_to(np.float32([0,1,0]),X.shape+(3,)),np.stack([X,Z],-1),tris(*X.shape),wm)
    P,N,Cc,U,F,fm_=[np.concatenate(a) for a in(bag.P,bag.N,bag.C,bag.U,bag.F,bag.M)];del bag;MM=(Mat*len(M))()
    for m_,q in zip(MM,M):
        for k,v in q.items():
            if k in('col','em'):getattr(m_,k)[:]=list(v)
            else:setattr(m_,k,v)
    D.wood_mats(w.w,len(M),MM);cut=np.array([q['cut']>0 for q in M]);o=np.argsort(cut[fm_],kind='stable');F=np.ascontiguousarray(F[o],np.uint32);fm_=np.ascontiguousarray(fm_[o],np.uint16);ns=int((~cut[fm_]).sum());w.count=len(F);w.P=np.broadcast_to(np.float32(0),(len(P),3))
    D.wood_scene(w.w,len(P),p(f32(P)),p(f32(N)),p(f32(Cc)),p(f32(U)),len(F),p(F),p(fm_),ns);w.commit()
    if verbose:print(f'{len(F):,} triangles  {time.time()-t0:.1f} s',flush=True)
    return w
