"""our Galaxy for a moving camera: the model of scenes/galaxies/milkyway.py (nothing in it is changed), made ready once and kept, then drawn many times.
   g=Galaxy(); light,through=g.light(cam); g.points(I,cam,…) puts the single stars, clusters and glowing clouds on top.   cam: galaxy frame, kpc (milkyway.view, or galcam(kit camera with its eye in kpc from the Sun, ICRS))
   near=(a,b): what stands nearer to the lens than a…b kpc fades out (the model has only 10 to 20 parsecs of detail)
   python3 galaxy.py   makes data/parts/P5/galaxy_<step>.npz"""
import sys,os,math;HOME='/home/user/lantern-engine/one_drop';sys.path[:0]=[HOME,HOME+'/scenes/galaxies']
from kit import *
import milkyway as MW
from milkyway import GAL,SUN,S,noise,view,icrs
from march import bil,sech2,old_light
from numba import njit,prange
KEEP=HOME+'/data/parts/P5/'
def galcam(c):
    """kit camera (eye in kpc from the Sun, ICRS axes) → galaxy frame"""
    k=Cam.__new__(Cam);k.eye=GAL@c.eye+SUN;k.R=c.R@GAL.T;k.w,k.h,k.fov,k.f=c.w,c.h,c.fov,c.f;return k
@njit(parallel=True,fastmath=True,cache=True)
def walk(eye,dirs,Y,T,Yb,Tb,Z0,W,Ag,px,p,cb,cd,cy,q,jit,n0,n1):
    """scenes/galaxies/march.march, with a soft beginning between n0 and n1 kpc from the lens. also gives the depth where the light comes from"""
    kr,kb,grey=q[8],q[9],p[30];n=len(dirs);L=np.zeros((n,3),np.float32);A=np.ones((n,3),np.float32);Dp=np.zeros((n,2),np.float32)
    for i in prange(n):
        d=dirs[i];ex,ey,ez=eye;ux,uy,uz=d[0],d[1],d[2];h0=jit[i%len(jit)]
        b=-(ex*ux+ey*uy+ez*uz);c2=ex*ex+ey*ey+ez*ez-b*b;Rm=26.
        if c2>Rm*Rm:continue
        g=math.sqrt(Rm*Rm-c2);t=max(b-g,n0);t1=b+g;l0=l1=l2=0.;tau=0.;o=np.zeros(2);first=True;dl=0.;dw=1e-12
        while t<t1:
            x=ex+ux*t;y=ey+uy*t;z=ez+uz*t;R2=x*x+y*y;w=bil(W,x,y,px*8) if R2<570 else 0.;zz=z-w;az=abs(zz);rc=math.sqrt(R2+z*z)
            if az<q[4]:ds=q[5]/max(abs(uz),.12)
            elif az<.42:ds=max(az-q[4],q[5]*2.5)*.35/max(abs(uz),.12)+q[5]
            else:ds=min((az-.42)/max(abs(uz),.05)*.5+q[5]*4,max(.06,rc*.10))
            if rc<.5:ds=min(ds,max(.012,rc*.1))
            if first:ds*=h0+.02;first=False
            xm=x+ux*ds*.5;ym=y+uy*ds*.5;zm=zz+uz*ds*.5;f=1.
            if t<n1:f=min(max((t+ds*.5-n0)/(n1-n0),0.),1.);f=f*f*(3-2*f)
            old_light(xm,ym,zm,p,o);e0=o[0]*cb[0]+o[1]*cd[0];e1=o[0]*cb[1]+o[1]*cd[1];e2=o[0]*cb[2]+o[1]*cd[2];k=0.;gr=min(1.,math.sqrt(xm*xm+ym*ym)/(p[18]*3.6))*grey;e0-=o[1]*cd[0]*.24*gr;e1+=o[1]*cd[1]*.02*gr;e2+=o[1]*cd[2]*.62*gr
            if abs(zm)<.7 and xm*xm+ym*ym<570:
                z0=bil(Z0,xm,ym,px*2);a=zm-z0*.7;s=bil(Yb,xm,ym,px*4)*q[7]*sech2(zm/q[6])/(2*q[6])
                if abs(a)<q[0]*6:s+=bil(Y,xm,ym,px)*(1-q[7])*sech2(a/q[0])/(2*q[0])
                if s>0:
                    ag=bil(Ag,xm,ym,px*4);e0+=s*cy[0]*(1+.26*ag);e1+=s*cy[1]*(1+.05*ag);e2+=s*cy[2]*(1-.19*ag)
                a=(zm-z0)/q[1];k=bil(Tb,xm,ym,px*4)*q[3]*sech2(zm/q[2])/(2*q[2])
                if abs(a)<4.5:k+=bil(T,xm,ym,px)*(1-q[3])*math.exp(-.5*a*a)/(2.5066*q[1])
            dt=k*ds*f;m=tau+dt*.5;ee=math.exp(-m)*f*ds;l0+=e0*f*ds*math.exp(-m*kr);l1+=e1*ee;l2+=e2*f*ds*math.exp(-m*kb);dl+=e1*ee/(t+ds*.5);dw+=e1*ee
            tau+=dt;t+=ds
            if tau>14:break
        L[i,0]=l0;L[i,1]=l1;L[i,2]=l2;A[i,0]=math.exp(-tau*kr);A[i,1]=math.exp(-tau);A[i,2]=math.exp(-tau*kb);Dp[i,0]=dw/dl if dl>0 else 1e9
    return L,A,Dp
@njit(parallel=True,fastmath=True,cache=True)
def veil(eye,P,T,Tb,Z0,W,px,q,n0,n1):
    """dust depth between the eye and each point, with the same soft beginning"""
    n=len(P);o=np.zeros(n,np.float32)
    for i in prange(n):
        dx,dy,dz=P[i,0]-eye[0],P[i,1]-eye[1],P[i,2]-eye[2];D=math.sqrt(dx*dx+dy*dy+dz*dz);ux,uy,uz=dx/D,dy/D,dz/D;t=D;tau=0.;ds=q[5]*.7/max(abs(uz),.12)
        while t>n0:
            x=eye[0]+ux*(t-ds*.5);y=eye[1]+uy*(t-ds*.5);z=eye[2]+uz*(t-ds*.5)-bil(W,x,y,px*8)
            if abs(z)>.45 and z*uz<0:break
            f=min(max((t-n0)/(n1-n0),0.),1.) if t<n1 else 1.
            a=(z-bil(Z0,x,y,px*2))/q[1];tau+=f*ds*bil(Tb,x,y,px*4)*q[3]*sech2(z/q[2])/(2*q[2])
            if abs(a)<4.5:tau+=f*ds*bil(T,x,y,px)*(1-q[3])*math.exp(-.5*a*a)/(2.5066*q[1])
            t-=ds
            if tau>14:break
        o[i]=tau
    return o
class Galaxy:
    def __init__(s,step=1):
        f=KEEP+f'galaxy_{step}.npz'
        if not os.path.exists(f):
            m=MW.mw(step);px=m['px'];n=m['T'].shape[0];Yl=m['Yl'];T=m['T'];q4=lambda a,k:cv2.resize(cv2.GaussianBlur(a,(0,0),k*.01/px),(n//4,n//4),interpolation=cv2.INTER_AREA);Ys=Yl*np.float32(S['share']);Yb=q4(Ys,14);Tb=q4(T,12)
            g=noise(n,.7*.01/px,40)*.65+noise(n,1.5*.01/px,41)*.55+noise(n,3.5*.01/px,42)*.5+noise(n,9*.01/px,43)*.35+noise(n,24*.01/px,44)*.30;Ys=(Ys*np.exp(S['mott']*g-.58*S['mott']**2)).astype(np.float32)
            h=sum(noise(n,s0*.01/px,30+i)*k for i,(s0,k) in enumerate(((.8,.5),(1.8,.6),(4,.6))));T=(T*np.exp(S['rough']*h-.5*S['rough']**2)).astype(np.float32)
            P,Q,C,Z=m['pts'];C=C/(C@[.2126,.7152,.0722])[:,None];os.makedirs(KEEP,exist_ok=True)
            np.savez(f,Y=Ys,T=T,Yb=Yb,Tb=Tb,Z0=m['Z0'],W=m['W'],Ag=m['Ag'],p=m['p'],px=px,P=P.astype(np.float32),Q=Q.astype(np.float32),C=C.astype(np.float32),Z=Z.astype(np.float32))
        z=np.load(f)
        for k in z.files:setattr(s,k,z[k])
        s.px=float(s.px);s.q=np.array([S['hy'],S['hd'],S['hdt'],S['thick'],.12,.009*(1.6 if s.px>.02 else 1),S['hyt'],S['ythick'],*S['ext']]);s.col=[np.array(S[k],np.float64)/(np.array(S[k])@[.2126,.7152,.0722]) for k in('cb','cd','cy')];s.jit=np.random.default_rng(3).random(65536)
        f=KEEP+'crowd.npz'
        if not os.path.exists(f):np.savez(f,**dict(zip('PQC',s.crowd())))
        z=np.load(f);s.P2,s.Q2,s.C2=z['P'],z['Q'],z['C']
    def crowd(s,k=1300000,reach=5.):
        """single giant stars within `reach` kpc of the Sun, for the flight through the disc: young ones where the young light is, old ones everywhere. invented places, true numbers (about one star of 50 Suns or more in 10 000 cubic parsecs)"""
        r=np.random.default_rng(55);n=s.Y.shape[0];t=(np.arange(n)+.5-n/2)*s.px;X,Y=np.meshgrid(t,t);R=np.hypot(X,Y);near=(np.hypot(X-SUN[0],Y)<reach);a=s.Y*near;b=np.exp(-R/3.)*near;W=[]
        for w,m,h,lo,hi in((a**.8*near,int(k*.55),.045,60,4000),(b,int(k*.45),.20,50,900)):
            c=np.cumsum(w.ravel(),dtype=np.float64);j=np.minimum(np.searchsorted(c,r.random(m)*c[-1]),n*n-1);x=(j%n+r.random(m)-n/2)*s.px;y=(j//n+r.random(m)-n/2)*s.px;z=r.laplace(0,h*.7,m)+MW.warp(x,y);T=r.choice([9000,11000,15000,20000],m)*r.uniform(.85,1.15,m) if h<.1 else r.uniform(3600,5600,m);C=kelvin(T);W.append((np.c_[x,y,z],MW.powerlaw(r,m,lo,hi,2.0)/1e9,C/(C@[.2126,.7152,.0722])[:,None]))
        return [np.concatenate(q).astype(np.float32) for q in zip(*W)]
    def light(s,cam,near=(0.,0.),rays=None):
        d=(cam.rays() if rays is None else rays);sh=d.shape;O,A,D=walk(np.asarray(cam.eye,float),d.reshape(-1,3),s.Y,s.T,s.Yb,s.Tb,s.Z0,s.W,s.Ag,s.px,s.p,*s.col,s.q,s.jit,near[0],near[1]+1e-9);return O.reshape(sh),A.reshape(sh),D[:,0].reshape(sh[:2])
    def dust(s,eye,P,near=(0.,0.)):return veil(np.asarray(eye,float),np.asarray(P,float),s.T,s.Tb,s.Z0,s.W,s.px,s.q,near[0],near[1]+1e-9)
if __name__=='__main__':
    import time;t=time.time();Galaxy(2);print(time.time()-t);Galaxy(1);print(time.time()-t)
