"""light through a galaxy. Everything in kiloparsecs in the galaxy's own frame: x,y in the disc, z out of it.
   maps: young light, dust depth (face-on), old-light modulation, all (n,n) on a grid of px kpc centred on the nucleus."""
import numpy as np,math
from numba import njit,prange
@njit(inline='always',fastmath=True)
def bil(M,x,y,px):
    n=M.shape[0];u=x/px+n*.5-.5;v=y/px+n*.5-.5
    if u<0 or v<0 or u>=n-1 or v>=n-1:return 0.
    i=int(u);j=int(v);a=u-i;b=v-j;return (M[j,i]*(1-a)+M[j,i+1]*a)*(1-b)+(M[j+1,i]*(1-a)+M[j+1,i+1]*a)*b
@njit(inline='always',fastmath=True)
def sech2(t):
    t=abs(t)
    if t>12:return 0.
    e=math.exp(-t);q=2*e/(1+e*e);return q*q
@njit(inline='always',fastmath=True)
def old_light(x,y,z,p,o):
    """gold stars: o[0] bar and bulge, o[1] disc"""
    R2=x*x+y*y;R=math.sqrt(R2);c=p[0];s=p[1];u=x*c+y*s;v=-x*s+y*c;az=abs(z);o[0]=0.;o[1]=0.
    if p[2]>0:                             # boxy bulge (three axes)
        q=(u/p[3])**2+(v/p[4])**2;w=(z/p[5])**2;rs2=math.sqrt(q*q+w*w)
        if rs2<160:o[0]+=p[2]*math.exp(-1.35*rs2**.5)
    if p[6]>0:                             # long thin bar
        a=abs(u)/p[7]
        if a<1.6:o[0]+=p[6]*math.exp(-a*a*a*a*a*a*.9)*math.exp(-(v/p[8])**2*.5)*sech2(z/p[9])*(.35+.65*math.exp(-(u/2.2)**2))
    if p[10]>0:                            # round bulge, r^1/4-like
        b=(math.sqrt(R2+(z/p[13])**2)+p[11])/p[12];o[0]+=p[10]*math.exp(-p[26]*(b**p[27]-1))*b**(-p[28])*math.exp(-(b*p[12]/p[29])**2)
    if p[14]>0:o[0]+=p[14]*math.exp(-R/p[15])*sech2(z/p[16])       # small disc round the centre
    h=p[18]
    if R<30:
        hole=1-p[21]*math.exp(-(R/p[22])**2);tr=1/(1+math.exp((R-p[23])/p[24]))
        fl=1+max(0.,R-10)*.06
        o[1]+=p[17]*math.exp(-R/h)*hole*tr*sech2(z/(p[19]*fl))/(2*p[19]*fl)
        o[1]+=p[17]*p[20]*math.exp(-R/(h*.95))*tr*math.exp(-az/.9)/1.8
    r=math.sqrt(R2+(z/.7)**2+.6);o[1]+=p[25]*r**-3.
@njit(parallel=True,fastmath=True)
def march(eye,dirs,Y,T,Yb,Tb,Z0,W,Ag,px,p,cb,cd,cy,q,seed,far=1e9):
    """dirs (n,3). returns light (n,3) and what is left of light from behind (n,3).
       Y young light per kpc^2, T dust depth, Z0 height of the dust layer (kpc), W height of the warp; q: 0 young height 1 dust height thin 2 dust height thick 3 share thick 4 top of the fine zone 5 fine step in z 6 thick young height 7 its share 8,9 how much dust dims red and blue (green 1)"""
    kr,kb,grey=q[8],q[9],p[30];n=len(dirs);L=np.zeros((n,3),np.float32);A=np.ones((n,3),np.float32)
    for i in prange(n):
        d=dirs[i];ex,ey,ez=eye;ux,uy,uz=d[0],d[1],d[2];h0=((i*1103515245+seed*12345)&0x7fffffff)/2147483647.;h0=(h0*7919.31)%1.
        b=-(ex*ux+ey*uy+ez*uz);c2=ex*ex+ey*ey+ez*ez-b*b;Rm=26.
        if c2>Rm*Rm:continue
        g=math.sqrt(Rm*Rm-c2);t=max(b-g,0.);t1=min(b+g,far);l0=l1=l2=0.;tau=0.;o=np.zeros(2);first=True
        while t<t1:
            x=ex+ux*t;y=ey+uy*t;z=ez+uz*t;R2=x*x+y*y;w=bil(W,x,y,px*8) if R2<570 else 0.;zz=z-w;az=abs(zz);R=math.sqrt(R2)
            rc=math.sqrt(R2+z*z)
            if az<q[4]:ds=q[5]/max(abs(uz),.12)
            elif az<.42:ds=max(az-q[4],q[5]*2.5)*.35/max(abs(uz),.12)+q[5]
            else:ds=min((az-.42)/max(abs(uz),.05)*.5+q[5]*4,max(.06,rc*.10))
            if rc<.5:ds=min(ds,max(.012,rc*.1))
            if first:ds*=h0+.02;first=False
            xm=x+ux*ds*.5;ym=y+uy*ds*.5;zm=zz+uz*ds*.5
            old_light(xm,ym,zm,p,o);e0=o[0]*cb[0]+o[1]*cd[0];e1=o[0]*cb[1]+o[1]*cd[1];e2=o[0]*cb[2]+o[1]*cd[2];k=0.;gr=min(1.,math.sqrt(xm*xm+ym*ym)/(p[18]*3.6))*grey;e0-=o[1]*cd[0]*.24*gr;e1+=o[1]*cd[1]*.02*gr;e2+=o[1]*cd[2]*.62*gr
            if abs(zm)<.7 and xm*xm+ym*ym<570:
                z0=bil(Z0,xm,ym,px*2);a=zm-z0*.7;s=bil(Yb,xm,ym,px*4)*q[7]*sech2(zm/q[6])/(2*q[6])
                if abs(a)<q[0]*6:s+=bil(Y,xm,ym,px)*(1-q[7])*sech2(a/q[0])/(2*q[0])
                if s>0:
                    ag=bil(Ag,xm,ym,px*4);e0+=s*cy[0]*(1+.26*ag);e1+=s*cy[1]*(1+.05*ag);e2+=s*cy[2]*(1-.19*ag)
                a=(zm-z0)/q[1];k=bil(Tb,xm,ym,px*4)*q[3]*sech2(zm/q[2])/(2*q[2])
                if abs(a)<4.5:k+=bil(T,xm,ym,px)*(1-q[3])*math.exp(-.5*a*a)/(2.5066*q[1])
            dt=k*ds;m=tau+dt*.5
            if m>0:l0+=e0*ds*math.exp(-m*kr);l1+=e1*ds*math.exp(-m);l2+=e2*ds*math.exp(-m*kb)
            else:l0+=e0*ds;l1+=e1*ds;l2+=e2*ds
            tau+=dt;t+=ds
            if tau>14:break
        L[i,0]=l0;L[i,1]=l1;L[i,2]=l2;A[i,0]=math.exp(-tau*kr);A[i,1]=math.exp(-tau);A[i,2]=math.exp(-tau*kb)
    return L,A
@njit(parallel=True,fastmath=True)
def dim(eye,P,T,Tb,Z0,W,px,q):
    """dust depth between the eye and each point P (n,3)"""
    n=len(P);o=np.zeros(n)
    for i in prange(n):
        dx,dy,dz=P[i,0]-eye[0],P[i,1]-eye[1],P[i,2]-eye[2];D=math.sqrt(dx*dx+dy*dy+dz*dz);ux,uy,uz=dx/D,dy/D,dz/D;t=D;tau=0.;x,y,z=P[i];ds=q[5]*.7/max(abs(uz),.12)
        while t>0:
            x=eye[0]+ux*(t-ds*.5);y=eye[1]+uy*(t-ds*.5);z=eye[2]+uz*(t-ds*.5)-bil(W,x,y,px*8)
            if abs(z)>.45 and z*uz<0:break
            a=(z-bil(Z0,x,y,px*2))/q[1];tau+=ds*bil(Tb,x,y,px*4)*q[3]*sech2(z/q[2])/(2*q[2])
            if abs(a)<4.5:tau+=ds*bil(T,x,y,px)*(1-q[3])*math.exp(-.5*a*a)/(2.5066*q[1])
            t-=ds
        o[i]=tau
    return o
