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
sys.path.insert(0,HOME+'/parts/P5')
from make08nz import nz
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
@njit(fastmath=True,cache=True)
def grit(N,x,y,z,foot,o):
    """what the maps cannot hold (they have 13 parsecs of detail): threads in the dust o[0] and clumps in the starlight o[1], from 130 parsecs down to 2, only as fine as the picture can show (foot: a picture element, pc). places in kpc"""
    x*=1000.;y*=1000.;z*=1000.;L=130.;a=1.;r=0.;c=0.;px=py=pz=0.;m=.55+.55*min(max(.5+.9*nz(N,x/310.,y/310.,z/310.),0.),1.)      # m: some places are smooth, others torn
    for i in range(7):
        q=min(max((L/foot-1.8)/2.6,0.),1.)
        if q<=0:break
        v=nz(N,(x+px)/L+.13*i,(y+py)/L+.29*i,(z+pz)/L+.41*i);r+=q*a*(.55-1.35*min(abs(v),1.));c+=q*a*max(min(v,1.3),-1.3);px+=.085*L*v;py-=.07*L*v;pz+=.06*L*v;a*=.70;L*=.52
    r*=m;c*=m
    o[0]=r;o[1]=c
@njit(parallel=True,fastmath=True,cache=True)
def walk2(eye,dirs,Y,T,Yb,Tb,Z0,W,Ag,px,p,cb,cd,cy,q,jit,n0,n1,N,m_,ad,ay,f0,sp):
    """walk() for the final. two things are new: the steps through the disc lie on levels that stand still in space, so nothing shimmers; and near the lens the dust gets threads and the starlight clumps finer than the maps (ad, ay: how strong; f0: picture elements per radian). the texture sits on sheets that stand still in space, sp kpc apart across the line to Andromeda, and is read where the ray passes them"""
    kr,kb,grey=q[8],q[9],p[30];n=len(dirs);L=np.zeros((n,3),np.float32);A=np.ones((n,3),np.float32);dz=q[5];am=eye[0]*m_[0]+eye[1]*m_[1]+eye[2]*m_[2]
    for i in prange(n):
        d=dirs[i];ex,ey,ez=eye;ux,uy,uz=d[0],d[1],d[2];h0=jit[i%len(jit)];um=-(ux*m_[0]+uy*m_[1]+uz*m_[2]);tag0=-999999;g0=np.zeros(2);g1=np.zeros(2)
        b=-(ex*ux+ey*uy+ez*uz);c2=ex*ex+ey*ey+ez*ez-b*b;Rm=26.
        if c2>Rm*Rm:continue
        g=math.sqrt(Rm*Rm-c2);t=max(b-g,n0);t1=b+g;l0=l1=l2=0.;tau=0.;o=np.zeros(2);first=True;steep=abs(uz)>.10;hold=0;E0=E1=E2=w=z0=yb=tb=ag=0.;disc=False
        while t<t1:
            x=ex+ux*t;y=ey+uy*t;z=ez+uz*t;R2=x*x+y*y
            if hold==0:w=bil(W,x,y,px*8) if R2<570 else 0.
            zz=z-w;az=abs(zz);rc=math.sqrt(R2+z*z)
            if az<q[4]:
                dn=dz if t>5. else dz*.5 if t>2.6 or abs(uz)>.32 else dz*.25 if abs(uz)>.16 else dz*.125                                # near the lens the clumps are large in the picture: finer steps
                if steep:
                    v=z/dn;ds=((math.floor(v+1.001) if uz>0 else math.ceil(v-1.001))*dn-z)/uz
                    if ds<.05*dn:ds=dn/abs(uz)
                else:ds=dn/.10
            elif az<.42:ds=max(az-q[4],dz*2.5)*.45/max(abs(uz),.12)+dz
            else:ds=min((az-.42)/max(abs(uz),.05)*.6+dz*6,max(.12,rc*.17))
            if rc<.5:ds=min(ds,max(.012,rc*.1))
            if first:
                if not steep:ds*=h0+.02
                first=False
            tm=t+ds*.5;xm=x+ux*ds*.5;ym=y+uy*ds*.5;zm=zz+uz*ds*.5;f=1.
            if t<n1:f=min(max((tm-n0)/(n1-n0),0.),1.);f=f*f*(3-2*f)
            # what is smooth is looked up once for several steps through the disc, never more than 75 parsecs: the old stars, the warp, the broad share of dust and young light
            if hold==0:
                hold=min(max(int(.075/ds),1),6) if az<q[4] and rc>1.4 else 1;tq=ds*.5*hold;xq=x+ux*tq;yq=y+uy*tq;zq=zz+uz*tq;old_light(xq,yq,zq,p,o)
                rq=xq*xq+yq*yq;gr=min(1.,math.sqrt(rq)/(p[18]*3.6))*grey;E0=o[0]*cb[0]+o[1]*cd[0]*(1-.24*gr);E1=o[0]*cb[1]+o[1]*cd[1]*(1+.02*gr);E2=o[0]*cb[2]+o[1]*cd[2]*(1+.62*gr);disc=abs(zq)<.7 and rq<570
                if disc:z0=bil(Z0,xq,yq,px*2);yb=bil(Yb,xq,yq,px*4)*q[7]/(2*q[6]);tb=bil(Tb,xq,yq,px*4)*q[3]/(2*q[2]);ag=bil(Ag,xq,yq,px*4) if yb>0 else 0.
            hold-=1;e0=E0;e1=E1;e2=E2;k=0.
            if disc and f>0:
                a=zm-z0*.7;s=yb*sech2(zm/q[6]) if yb>0 else 0.
                if abs(a)<q[0]*6:s+=bil(Y,xm,ym,px)*(1-q[7])*sech2(a/q[0])/(2*q[0])
                a=(zm-z0)/q[1];k=tb*sech2(zm/q[2]) if tb>0 else 0.
                if abs(a)<4.5:k+=bil(T,xm,ym,px)*(1-q[3])*math.exp(-.5*a*a)/(2.5066*q[1])
                fd=ad*(1-min(max((tm-7.)/7.,0.),1.)) if ad>0 else 0.
                if fd>0 and um>.05 and abs(zm)<.26 and tau<3. and (s>0 or k>1e-3):
                    # the two sheets on either side of this step
                    v=(am-um*tm)/sp;j=int(math.floor(v));fr=v-j
                    if tag0!=j:
                        if tag0==j+1:g1[0]=g0[0];g1[1]=g0[1]
                        else:
                            tj=(am-(j+1)*sp)/um
                            if tj>0:grit(N,ex+ux*tj,ey+uy*tj,ez+uz*tj,tj*1000./f0,g1)
                            else:g1[0]=0.;g1[1]=0.
                        tag0=j;tj=(am-j*sp)/um;grit(N,ex+ux*tj,ey+uy*tj,ez+uz*tj,max(tj,.01)*1000./f0,g0)
                    r=g0[0]*(1-fr)+g1[0]*fr;c=g0[1]*(1-fr)+g1[1]*fr;k*=math.exp(max(min(fd*(1.1*r+.24),2.2),-2.2));s*=math.exp(max(min(fd*ay/ad*(.42*c-.12*r-.25),2.),-2.))
                if s>0:e0+=s*cy[0]*(1+.26*ag);e1+=s*cy[1]*(1+.05*ag);e2+=s*cy[2]*(1-.19*ag)
            dt=k*ds*f;m=tau+dt*.5;ee=math.exp(-m)*f*ds;l0+=e0*f*ds*math.exp(-m*kr);l1+=e1*ee;l2+=e2*f*ds*math.exp(-m*kb);tau+=dt;t+=ds
            if tau>9:break
        L[i,0]=l0;L[i,1]=l1;L[i,2]=l2;A[i,0]=math.exp(-tau*kr);A[i,1]=math.exp(-tau);A[i,2]=math.exp(-tau*kb)
    return L,A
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
    def light2(s,cam,near=(0.,0.),tex=0.,ay=1.):
        """light() for the final. tex: how strong the invented fine detail near the lens is"""
        import near as NE
        if not hasattr(s,'N'):s.N=NE.noise()
        d=cam.rays();sh=d.shape;O,A=walk2(np.asarray(cam.eye,float),d.reshape(-1,3),s.Y,s.T,s.Yb,s.Tb,s.Z0,s.W,s.Ag,s.px,s.p,*s.col,s.q,s.jit,near[0],near[1]+1e-9,s.N,GAL@V['m31'],float(tex),float(tex*ay),cam.f,.07);return O.reshape(sh),A.reshape(sh)
    def light(s,cam,near=(0.,0.),rays=None):
        d=(cam.rays() if rays is None else rays);sh=d.shape;O,A,D=walk(np.asarray(cam.eye,float),d.reshape(-1,3),s.Y,s.T,s.Yb,s.Tb,s.Z0,s.W,s.Ag,s.px,s.p,*s.col,s.q,s.jit,near[0],near[1]+1e-9);return O.reshape(sh),A.reshape(sh),D[:,0].reshape(sh[:2])
    def dust(s,eye,P,near=(0.,0.)):return veil(np.asarray(eye,float),np.asarray(P,float),s.T,s.Tb,s.Z0,s.W,s.px,s.q,near[0],near[1]+1e-9)
if __name__=='__main__':
    import time;t=time.time();Galaxy(2);print(time.time()-t);Galaxy(1);print(time.time()-t)
