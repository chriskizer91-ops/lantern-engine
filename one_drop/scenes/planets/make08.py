"""08_nearby_stars: 300 parsecs (980 light years) from home on the line to Andromeda, looking back at the Sun. Parsecs; galactic axes inside (x to the galactic centre, z to the north galactic pole).
   python3 make08.py [scale]"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop');sys.path.insert(0,'/home/user/lantern-engine/one_drop/scenes/planets')
from kit import *
from dust import RB,NL,NB
import time
D=DATA+'/planets';G=np.stack([V['galactic_centre'],np.cross(V['galactic_north'],V['galactic_centre']),V['galactic_north']])      # ICRS → galactic: G @ v
ZERO=6.;SHOT=dict(far=300.,fov=70.,roll=24.,sun=(0,75))
QD=((np.arange(256)/255.)**2*.0384).astype(np.float32)
_g=lambda l,b,d:[d*math.cos(math.radians(b))*math.cos(math.radians(l)),d*math.cos(math.radians(b))*math.sin(math.radians(l)),d*math.sin(math.radians(b))]
# glowing hydrogen close to the Sun: place, radius (pc), strength. Sharpless 27 round zeta Ophiuchi, 7 round delta Scorpii, 1 round pi Scorpii, 9 beside sigma Scorpii
HAB=np.array([_g(6.3,23.6,135)+[11.,1.],_g(350.1,22.5,150)+[6.5,.7],_g(347.2,20.2,180)+[5.5,.5],_g(351.3,17.,170)+[3.,1.6]],np.float32)
KRGB=np.array([.80,1.,1.30])*3.1*.921                                      # optical depth in red, green, blue for each E(B−V)
PLE=np.array([math.cos(math.radians(-23.5))*math.cos(math.radians(166.6)),math.cos(math.radians(-23.5))*math.sin(math.radians(166.6)),math.sin(math.radians(-23.5))])*136.
# places where the stirring of the dust folds back on itself and is switched off, and so are the largest invented curls: x y z, reach (pc), and how much of the usual extra thickness the cloud there gets. it had torn a smooth hole into the Taurus cloud, and rolled the Pipe nebula into a ball twice too thick
CALM=np.array([[-158.,18.,-33.,13.,.85],[157.,5.,13.,13.,.45]],np.float32)
def camera(far,fov,roll,sun,k=1.):
    eye=V['m31']*far;z=-V['m31'];x=unit(np.cross(z,V['galactic_north']));y=np.cross(x,z);r=math.radians(roll);X=x*math.cos(r)+y*math.sin(r);Y=-x*math.sin(r)+y*math.cos(r);f=960/math.tan(math.radians(fov)/2);a=unit(z-X*sun[0]/f-Y*sun[1]/f);return Cam(eye,eye+a,Y,fov,round(W*k),round(H*k))
def noise(n=96,seed=3):
    """a block of smooth random numbers that repeats, mean 0, about −1…1"""
    r=np.random.default_rng(seed);a=r.normal(0,1,(n,n,n));f=np.fft.fftn(a);k=np.fft.fftfreq(n)*n;K=np.sqrt(k[:,None,None]**2+k[None,:,None]**2+k[None,None,:]**2);f*=np.exp(-.5*((K-n/6.)/(n/16.))**2);o=np.fft.ifftn(f).real;return (o/o.std()).astype(np.float32)
@njit(fastmath=True,cache=True)
def nz(N,x,y,z):
    n=N.shape[0];x*=6.;y*=6.;z*=6.;i=math.floor(x);j=math.floor(y);k=math.floor(z);a=x-i;b=y-j;c=z-k;i=int(i)%n;j=int(j)%n;k=int(k)%n;i1=(i+1)%n;j1=(j+1)%n;k1=(k+1)%n
    return ((N[i,j,k]*(1-c)+N[i,j,k1]*c)*(1-b)+(N[i,j1,k]*(1-c)+N[i,j1,k1]*c)*b)*(1-a)+((N[i1,j,k]*(1-c)+N[i1,j,k1]*c)*(1-b)+(N[i1,j1,k]*(1-c)+N[i1,j1,k1]*c)*b)*a
@njit(fastmath=True,cache=True)
def ball(Q,x,y,z,r0,lr):
    """the measured map at one place, E(B−V) per parsec"""
    r=math.sqrt(x*x+y*y+z*z)+1e-6;u=math.log(r/r0)/lr
    if u<0 or u>=Q.shape[2]-1:return 0.
    nb,nl=Q.shape[0],Q.shape[1];b=(math.asin(max(min(z/r,1.),-1.))/math.pi+.5)*nb-.5;l=(math.atan2(y,x)/(2*math.pi)%1.)*nl-.5;k=int(u);c=u-k;b=min(max(b,0.),nb-1.001);i=int(b);a=b-i;j0=math.floor(l);d=l-j0;j=int(j0)%nl;j1=(j+1)%nl;s=0.
    for kk,w in((k,1-c),(k+1,c)):s+=w*((QD[Q[i,j,kk]]*(1-d)+QD[Q[i,j1,kk]]*d)*(1-a)+(QD[Q[i+1,j,kk]]*(1-d)+QD[Q[i+1,j1,kk]]*d)*a)
    return s
@njit(fastmath=True,parallel=True,cache=True)
def base(w,h,f,R,eye,Q,N,r0,lr,t0,g,n,ple,gain,cx,cy,calm):
    """the measured dust on a coarse grid that fans out from the camera (every 4th picture element, n distances). gently stirred, so that the map's lines of sight do not show from the side"""
    B=np.zeros((h,w,n),np.float32)
    for iy in prange(h):
        for ix in range(w):
            a=(ix-cx)/f;b=(cy-iy)/f;dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2];q=1/math.sqrt(dx*dx+dy*dy+dz*dz)
            for s in range(n):
                t=t0*g**s*q;x=eye[0]+t*dx;y=eye[1]+t*dy;z=eye[2]+t*dz;pd=(x-ple[0])**2+(y-ple[1])**2+(z-ple[2])**2
                if pd>40 and ball(Q,x,y,z,r0,lr)<3e-5:continue
                wx=nz(N,x/38.,y/38.,z/38.);wy=nz(N,y/38.+.31,z/38.+.7,x/38.);wz=nz(N,z/38.+.55,x/38.,y/38.+.2);vx=nz(N,x/11.+.1,y/11.,z/11.);vy=nz(N,y/11.,z/11.+.4,x/11.);vz=nz(N,z/11.,x/11.,y/11.+.8)
                st=1.;th=1.
                for o in range(len(calm)):gs=math.exp(-.5*((x-calm[o,0])**2+(y-calm[o,1])**2+(z-calm[o,2])**2)/calm[o,3]**2);st*=1-gs;th*=1-(1-calm[o,4])*gs
                v=ball(Q,x+st*(4.*wx+1.6*vx),y+st*(4.*wy+1.6*vy),z+st*(4.*wz+1.6*vz),r0,lr)
                if pd<40:v+=.0035*math.exp(-pd/9.)
                B[iy,ix,s]=v*(v/.0022)**.28*gain*th if v>0 else 0.
    return B
@njit(fastmath=True,cache=True)
def curls(N,x,y,z,fine,st):
    """threads and sheets the map cannot see: creases where noise passes through zero, stirred by the larger ones, finer and finer. about 1 on average. st = how much of the largest size is let in"""
    a=1.;s=0.;L=13.;rd=0.;px=py=pz=0.
    for o in range(fine):
        v=nz(N,(x+px)/L+.13*o,(y+py)/L+.29*o,(z+pz)/L+.41*o);v=v*st if o==0 else v;s+=a*max(min(v,1.2),-1.1)*(.55 if o==0 else 1.);rd+=a*(1.-1.9*min(abs(v),1.)-(1-st)*1.4*(o==0))*(.4 if o==0 else 1.);px+=.16*L*v;py-=.13*L*v;pz+=.11*L*v;a*=.66;L*=.5
    return math.exp(max(min(.66*s+1.0*rd-1.05,3.4),-3.))
@njit(fastmath=True,parallel=True,cache=True)
def march(w,h,f,R,eye,B,bs,N,J,jo,jd,hot,hc,amb,K,t0,g,n,m,ns,fine,cx,cy,HA,calm):
    """light scattered by the dust on its way to the camera, and the thickness up to ns distances. m steps for every step of B"""
    I=np.zeros((h,w,10),np.float32);T=np.zeros((h,w),np.float32);S=np.zeros((ns,h,w),np.float32);nx,ny,nzz=J.shape[:3];BH,BW=B.shape[:2];gg=g**(1./m);tot=(n-1)*m
    for iy in prange(h):
        L=np.zeros(9)
        for ix in range(w):
            a=(ix+.5-cx)/f;b=(cy-iy-.5)/f;dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2];q=1/math.sqrt(dx*dx+dy*dy+dz*dz);dx*=q;dy*=q;dz*=q;tau=0.
            u=min(max((ix+.5)/bs,0.),BW-1.001);v=min(max((iy+.5)/bs,0.),BH-1.001);i=int(v);j=int(u);fv=v-i;fu=u-j;w00=(1-fv)*(1-fu);w01=(1-fv)*fu;w10=fv*(1-fu);w11=fv*fu;tt=t0
            for s in range(tot):
                k=s//m;c_=(s-k*m)/m;d0=B[i,j,k]*w00+B[i,j+1,k]*w01+B[i+1,j,k]*w10+B[i+1,j+1,k]*w11;d1=B[i,j,k+1]*w00+B[i,j+1,k+1]*w01+B[i+1,j,k+1]*w10+B[i+1,j+1,k+1]*w11;d_=d0*(1-c_)+d1*c_;ds=tt*(gg-1)
                if d_>5e-6:
                    x=eye[0]+tt*dx;y=eye[1]+tt*dy;z=eye[2]+tt*dz;e=d_*ds;cu_=1.
                    if d_>1e-4:
                        st=1.
                        for o in range(len(calm)):st*=1-math.exp(-.5*((x-calm[o,0])**2+(y-calm[o,1])**2+(z-calm[o,2])**2)/calm[o,3]**2)
                        cu_=curls(N,x,y,z,fine,st);e*=cu_
                    de=d_*(.35+.65*cu_)*2.6      # how deep inside a cloud: less light gets in, blue least
                    p=(x-jo[0])/jd;r=(y-jo[1])/jd;o_=(z-jo[2])/jd;ii=int(min(max(p,0.),nx-1.001));jj=int(min(max(r,0.),ny-1.001));kk=int(min(max(o_,0.),nzz-1.001));p=min(max(p-ii,0.),1.);r=min(max(r-jj,0.),1.);o_=min(max(o_-kk,0.),1.)
                    for c in range(3):L[c]=amb[c];L[6+c]=0.;L[3+c]=((J[ii,jj,kk,c]*(1-o_)+J[ii,jj,kk+1,c]*o_)*(1-r)+(J[ii,jj+1,kk,c]*(1-o_)+J[ii,jj+1,kk+1,c]*o_)*r)*(1-p)+((J[ii+1,jj,kk,c]*(1-o_)+J[ii+1,jj,kk+1,c]*o_)*(1-r)+(J[ii+1,jj+1,kk,c]*(1-o_)+J[ii+1,jj+1,kk+1,c]*o_)*r)*p
                    for o in range(len(hot)):
                        hx=x-hot[o,0];hy=y-hot[o,1];hz=z-hot[o,2];h2=hx*hx+hy*hy+hz*hz
                        if h2<900.:
                            sh=math.exp(-math.sqrt(h2)*.16)/(h2+.12)
                            for c in range(3):L[6+c]+=hc[o,c]*sh
                    for c in range(3):
                        kq=.62*math.exp(-K[c]*tau)*(1-math.exp(-K[c]*e))*(.06+.94*math.exp(-K[c]*de));I[iy,ix,c]+=L[c]*kq;I[iy,ix,3+c]+=L[3+c]*kq;I[iy,ix,6+c]+=L[6+c]*kq
                    tau+=e
                for o in range(len(HA)):
                    x=eye[0]+tt*dx-HA[o,0];y=eye[1]+tt*dy-HA[o,1];z=eye[2]+tt*dz-HA[o,2];h2=math.sqrt(x*x+y*y+z*z)/HA[o,3]
                    if h2<1.35:
                        h2+=.13*nz(N,x/9.,y/9.,z/9.)+.06*nz(N,x/4.,z/4.,y/4.);v_=min(max((1.-h2)/.22,0.),1.);I[iy,ix,9]+=HA[o,4]*v_*v_*(3-2*v_)*(.35+.65*h2*h2)*curls(N,x+3.,y,z,3,1.)*ds*math.exp(-K[0]*tau)
                tt*=gg
                if (s+1)*ns//tot>s*ns//tot:S[(s+1)*ns//tot-1,iy,ix]=tau
            T[iy,ix]=tau
    return I,T,S
def volume(c,m,n=230,sub=2,fine=6,bs=4,ns=40,t0=25.,t1=900.,hot=None,hc=None,win=None):
    """win = (x0,y0,w,h): only this part of the picture"""
    x0,y0,w,h=win or (0,0,c.w,c.h);Q=np.load(D+'/dustball8.npy',mmap_mode='r');N=noise();R=c.R@G.T;eye=G@c.eye;g=(t1/t0)**(1/(n-1));J,jo,jd=lamps();amb=np.array([1.,.86,.80],np.float32)*.0042;hot=np.zeros((0,3),np.float32) if hot is None else hot;hc=hot if hc is None else hc;t=time.time()
    B=base(w//bs+2,h//bs+2,c.f/bs,R,eye,np.asarray(Q),N,RB[0],math.log(RB[1]/RB[0]),t0,g,n,PLE,m['gain'],(c.w/2-x0)/bs,(c.h/2-y0)/bs,CALM);print('base',round(time.time()-t,1),flush=True)
    o=march(w,h,c.f,R,eye,B,bs,N,J,jo,jd,hot,hc,amb,KRGB,t0,g,n,sub,ns,fine,c.w/2-x0,c.h/2-y0,HAB,CALM);print('fine',round(time.time()-t,1),flush=True);return o
def lights(jd=6.,zero=ZERO,f=1371.):
    """the starlight that falls on the dust: every catalogued star shines on its surroundings. light per picture element and full circle"""
    p,M,c=stars();q=p@G.T;lo=np.array([-420.,-560.,-330.]);n=np.array([180,190,110]);ok=((q>lo)&(q<lo+jd*(n-1))).all(1)&(M<3);q=q[ok];L=10**(-.4*(np.clip(M[ok],-7,99)-zero))*100/(4*np.pi)/f**2;cc=c[ok]
    I=np.zeros((*n,3));k=np.round((q-lo)/jd).astype(int)
    for a in range(3):np.add.at(I[...,a],(k[:,0],k[:,1],k[:,2]),L*cc[:,a])
    from scipy.fft import rfftn,irfftn,next_fast_len
    s=[next_fast_len(int(a*2)) for a in n];g=[np.minimum(np.arange(a),a-np.arange(a))*jd for a in s];r2=g[0][:,None,None]**2+g[1][None,:,None]**2+g[2][None,None,:]**2;K=np.exp(-np.sqrt(r2)/55)/(r2+jd*jd*.35);Kf=rfftn(K,workers=2);o=np.stack([irfftn(rfftn(I[...,a],s,workers=2)*Kf,s,workers=2)[:n[0],:n[1],:n[2]] for a in range(3)],-1);return np.maximum(o,0).astype(np.float32),lo,jd
def lamps():
    f=D+'/light.npz'
    if not os.path.exists(f):J,jo,jd=lights();np.savez(f,J=J.astype(np.float32),jo=jo,jd=jd)
    z=np.load(f);return z['J'],z['jo'],float(z['jd'])
def halpha(cam):
    """the red light of glowing hydrogen far behind (Finkbeiner 2003, all-sky). the nebulae close to the Sun are taken out here: they do not stand there seen from this side. Rayleigh"""
    from astropy.io import fits
    a=fits.getdata(D+'/halpha.fits').astype(np.float32);a=cv2.medianBlur(np.nan_to_num(a),3);h,w=a.shape;l=(180-(np.arange(w)+.5)*360/w)%360;b=-90+(np.arange(h)+.5)*180/h;L_,B_=np.meshgrid(l,b)
    def sep(l0,b0):return np.degrees(np.arccos(np.clip(np.sin(np.radians(b0))*np.sin(np.radians(B_))+np.cos(np.radians(b0))*np.cos(np.radians(B_))*np.cos(np.radians(L_-l0)),-1,1)))
    keep=np.exp(-(np.abs(B_+1)/8.5)**3)
    for l0,b0,r in((258,-3,19),(6.3,23.6,7),(351,20,8),(195,-12,8)):keep=keep*(1-.95/(1+np.exp((sep(l0,b0)-r)/1.5)))
    a=np.maximum(a-6,0)*keep.astype(np.float32);d=cam.rays()@G.T;x=(((180-np.degrees(np.arctan2(d[...,1],d[...,0])))%360)*w/360-.5).astype(np.float32);y=((np.degrees(np.arcsin(np.clip(d[...,2],-1,1)))+90)*h/180-.5).astype(np.float32);return np.maximum(cv2.remap(a,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP),0)
def farglow(cam):
    """the Milky Way far behind (kit), with the nearby clouds taken out of it, because they are drawn here where they stand"""
    d=cam.rays();m=milkyway(d);g=d@G.T;E=np.asarray(np.load(D+'/dustcum.npy',mmap_mode='r')[...,51],np.float32);E=cv2.GaussianBlur(E,(0,0),2.5);b=((np.arcsin(np.clip(g[...,2],-1,1))/np.pi+.5)*NB-.5).astype(np.float32);l=((np.arctan2(g[...,1],g[...,0])/(2*np.pi)%1)*NL-.5).astype(np.float32);e=cv2.remap(E,l,b,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);return m*np.minimum(np.exp(e[...,None]*KRGB*.8),4).astype(np.float32),e
MIX=dict(gain=2.2,scat=1.,amb=1.25,near=80.,hot=60.,balls=.003,relief=2.4,thin=.7,mw=.85,ha=.00014,stars=1.,dustars=1.,sunlift=9.7,faint=.7,drop=.8,deep=.03,toe=.003,steep=2.,lift=1.65,t0=.21,t1=.47,warm=.35,floor=.22,gold=.95,burn=.45,shy=.66)
def make(k=1.,shot=SHOT,mix=None,n=230,fine=6,cache=None,only=False,vol=1.):
    m=dict(MIX);m.update(mix or {});c=camera(**shot,k=k);w,h=c.w,c.h;fs=c.f/1371.;Q=np.load(D+'/dustball8.npy');r0=RB[0];lr=math.log(RB[1]/RB[0]);eye=G@c.eye;t_=time.time()
    p,M,col=stars();p=p.copy();M=M.copy();r_=np.linalg.norm(p,axis=1)+1e-9
    # the Pleiades: their measured distances are uncertain by more than the cluster is deep, which would draw it out into a line. put its members back into a ball round 136 pc (as bright from the Sun as before)
    u_=PLE@G/136.;pl=np.where((p@u_/r_>math.cos(math.radians(2.6)))&(r_>112)&(r_<165))[0];rn=136+np.clip((r_[pl]-136)*.12,-3,3);M[pl]+=5*np.log10(r_[pl]/rn);p[pl]*=(rn/r_[pl])[:,None];q=p@G.T
    # stars that light a cloud right beside them (drawn finely)
    b=np.where((M<-.3)&(np.linalg.norm(q,axis=1)<600))[0];b=b[(q[b]@unit(-eye)>-290)];dn=np.array([ball(Q,*q[i],r0,lr) for i in b]);sc=10**(-.4*M[b])*(dn+2e-5);b=b[np.argsort(-sc)[:46]];b=np.union1d(b,np.where((np.linalg.norm(q-PLE,axis=1)<5)&(M<.5))[0])
    hot=q[b].astype(np.float32);hc=(col[b]*(10**(-.4*(M[b]-ZERO))*100/(4*np.pi)/1371.**2)[:,None]).astype(np.float32);ns=40;t0,t1=25.,900.
    if cache and os.path.exists(cache):zz=np.load(cache);I,T,S=[zz[a].astype(np.float32) for a in 'ITS']
    else:
        cv=camera(**shot,k=k*vol);I,T,S=volume(cv,m,n,2,fine,hot=hot,hc=hc)
        if cache:np.savez(cache,I=I.astype(np.float16),T=T.astype(np.float16),S=S.astype(np.float16))
    if I.shape[:2]!=(h,w):I=np.dstack([cv2.resize(I[...,a],(w,h),interpolation=cv2.INTER_CUBIC) for a in range(10)]);T=cv2.resize(T,(w,h),interpolation=cv2.INTER_CUBIC);I=np.maximum(I,0);T=np.maximum(T,0)
    if only:return I,T,S
    att=np.exp(-T[...,None]*KRGB).astype(np.float32);d=c.rays();mw,_=farglow(c);a_=cv2.GaussianBlur(mw,(0,0),1.3*k+.2);b_=cv2.GaussianBlur(mw,(0,0),7*k);u=np.clip((b_.mean(2,keepdims=True)-.012)/.02,0,1);mw=(b_*(1-u)+a_*u)*m['mw']/fs**2;L_=mw.mean(2,keepdims=True)*fs**2/m['mw'];q_=np.clip(L_/.030,0,1)*m['gold'];mw=mw*(np.array([1.06,.97,.86],np.float32)*(1-q_)+np.array([1.17,.92,.62],np.float32)*q_);mw=mw*(L_/(L_+m['deep']))**.9
    # part of the far glow is broken up into its stars: hundreds of thousands of faint ones
    rng=np.random.default_rng(7);g=mw.mean(2)/k**0;P=(g+.0006).ravel();P/=P.sum();nst=int(1.1e6*k*k);px=rng.choice(P.size,nst,p=P);fl=rng.pareto(1.9,nst)+.2;fl=np.minimum(fl,25);fl*=(g.sum()*.45)/fl.sum()*m['dustars'];cc=kelvin(np.clip(rng.normal(5200,1300,nst),3000,12000));loc=mw.reshape(-1,3)[px];loc=loc/np.maximum(loc.mean(1,keepdims=True),1e-9);A=np.zeros((h,w,3),np.float32);splat(A,px%w+rng.random(nst),px//w+rng.random(nst),fl[:,None]*(.5*cc/cc.mean(1,keepdims=True)+.5*loc),.56);sky=(mw*.55+A)*att
    # red hydrogen
    ha=halpha(c);ha=ha/(1+ha/160);sky+=ha[...,None]*np.array([1.,.16,.22],np.float32)*m['ha']*np.exp(-T[...,None]*.7*KRGB[0]).astype(np.float32)
    I_=(I[...,:3]*m['amb']+I[...,3:6]*m['near']+I[...,6:9]*m['hot'])*m['scat'];lt=np.log(T+.03);hp=lt-cv2.GaussianBlur(lt,(0,0),16*k)*.6-cv2.GaussianBlur(lt,(0,0),50*k)*.4;tk=cv2.GaussianBlur(T,(0,0),6*k);tk=np.clip((tk-m['t0'])/(m['t1']-m['t0']),0,1);tk=tk*tk*(3-2*tk)      # thin dust: more dust, more light. thick clouds: their inner threads are dark
    I_*=np.exp(np.clip(hp,-1.2,1.2)*(m['thin']*(1-tk)-m['relief']*tk))[...,None]*(np.array([.98,.94,1.15],np.float32)*(1-m['warm']*tk[...,None])+np.array([1.22,.96,.90],np.float32)*m['warm']*tk[...,None]);L_=I_.mean(2,keepdims=True);I_*=m['lift']*np.maximum((L_/(L_+m['toe']))**m['steep'],m['floor']*tk[...,None]);I_+=I[...,9:]*np.array([1.,.17,.26],np.float32)*m['balls']
    # home: the sky round the Sun is held back a little, as one would in a darkroom, and its near rivals with it
    yy,xx=np.mgrid[0:h,0:w];x,y,z=c.see(p[:1]);rr=np.hypot(xx+.5-x[0],yy+.5-y[0])/k;hush=(1-m['burn']*np.exp(-.5*(rr/200)**2))[...,None].astype(np.float32);sky*=hush;I_*=hush
    # the real stars, each behind just the dust that really stands before it. (first undo the dimming the same clouds cause as seen from the Sun)
    v=q-eye;dist=np.linalg.norm(v,axis=1);x,y,z=c.see(p);ok=(z>0)&(x>-60)&(x<w+60)&(y>-60)&(y<h+60);ok[0]=True;i=np.where(ok)[0];ex=np.zeros(len(i))
    rs=np.linalg.norm(q[i],axis=1);cumE=np.load(D+'/dustcum.npy',mmap_mode='r');u=np.clip(np.log(np.maximum(rs,1)/r0)/lr,0,len(RB)-1).astype(int);bb=((np.arcsin(np.clip(q[i,2]/np.maximum(rs,1e-9),-1,1))/np.pi+.5)*NB).astype(int).clip(0,NB-1);ll=((np.arctan2(q[i,1],q[i,0])/(2*np.pi)%1)*NL).astype(int).clip(0,NL-1);es=np.where(rs>RB[0],cumE[bb,ll,u].astype(float),0);es=np.minimum(es,.75);del cumE
    X=np.clip(x[i].astype(int),0,w-1);Y=np.clip(y[i].astype(int),0,h-1);lev=np.log(np.maximum(dist[i],t0)/t0)/math.log(t1/t0)*ns-1;a=np.clip(np.floor(lev).astype(int),-1,ns-1);fr=np.clip(lev-a,0,1);sy,sx=S.shape[1]/h,S.shape[2]/w;Ys=(Y*sy).astype(int).clip(0,S.shape[1]-1);Xs=(X*sx).astype(int).clip(0,S.shape[2]-1);St=lambda a:np.where(a<0,0,S[np.clip(a,0,ns-1),Ys,Xs]);tau=St(a)*(1-fr)+St(np.minimum(a+1,ns-1))*fr
    mg=M[i]+5*np.log10(np.maximum(dist[i],.01)/10);mg[0]-=m['sunlift'];F=(10**(-.4*(mg-ZERO)))[:,None]*col[i]*np.exp(es[:,None]*KRGB*.8-tau[:,None]*KRGB);F[0]=10**(-.4*(mg[0]-ZERO))*np.array([1.,.715,.37]);F[1:]*=((F[1:].max(1)/(F[1:].max(1)+m['faint']))**m['drop'])[:,None];F[1:]*=(1-m['shy']*np.exp(-.5*(np.hypot(x[i][1:]-x[0],y[i][1:]-y[0])/k/230)**2))[:,None];B=F.max(1);st=np.zeros((h,w,3),np.float32)
    # a star's picture: a tight core, and light that spreads further the brighter the star; close stars a little softer
    F/=k**-0;so=.56+.10*np.clip(np.log10(np.maximum(B,1e-3))+1,0,3)+.35*np.clip(1-dist[i]/90,0,1);core=1.6*(1-np.exp(-B/1.6))+.12*np.log1p(B);cl=F/np.maximum(B[:,None],1e-12);gray=cl.mean(1,keepdims=True);cl=np.maximum(gray+(cl-gray)*(.72+.5*np.clip(B/.5,0,1))[:,None],0);splat(st,x[i],y[i],cl*(np.minimum(B,core*3.2)*1.)[:,None],so)
    big=B>.6;W_=np.maximum(B[big]-.3,0)
    for sg,am in((2.4,.30),(6.5,.16),(17,.06)):
        kk=B[big]>{2.4:.6,6.5:3,17:12}[sg];j=np.where(big)[0][kk];splat(st,x[i][j],y[i][j],cl[j]*(am*B[j]**.80*3)[:,None],sg)
    out=dict(sky=sky,dust=I_,stars=st*m['stars'],T=T,ha=ha,mw=mw,pos=(x[0],y[0]));return out['sky']+out['dust']+out['stars'],c,out
if __name__=='__main__':
    # the dust is traced once at 85 % size and kept (vol08.npz, delete it after changing the camera or the dust); everything else is drawn new each time
    k=float(sys.argv[1]) if len(sys.argv)>1 else 1.;t=time.time();f=k==1;I,c,o=make(k,n=230 if f else 160,vol=.85 if f else 1.,cache=D+'/vol08.npz' if f else None);develop(I,'08_nearby_stars' if f else 'quick08',exposure=3.2,bloom=.05,vignette=.12,folder=None if f else DATA+'/planets');print(round(time.time()-t),'s',I.shape,'the Sun stands at',o['pos'])
