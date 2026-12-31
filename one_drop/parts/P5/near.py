"""the stars and dust clouds around the Sun for a moving camera: scenes/planets/make08.py made ready once and kept, then drawn many times.
   places inside: parsecs from the Sun, galactic axes.   n=Near(); I=n.sky(cam)+n.dust(…)+n.stars(…)
   the dust is traced for key pictures (dustkey) and slid between them through its distances"""
import sys,os,math;HOME='/home/user/lantern-engine/one_drop';sys.path[:0]=[HOME,HOME+'/scenes/planets']
from kit import *
import make08 as A
from make08 import G,ball,nz,curls,noise,RB,NL,NB,KRGB,HAB,CALM,PLE,MIX,ZERO
from numba import njit,prange
KEEP=HOME+'/data/parts/P5/';LR=math.log(RB[1]/RB[0]);QD=A.QD
@njit(fastmath=True,parallel=True,cache=True)
def cloud(w,h,f,R,eye,Q,N,r0,lr,J,jo,jd,hot,hc,amb,K,t0,t1,n,m,ns,fine,HA,calm,ple,gain,bs,s0,s1,edge0,edge1):
    """base() and march() of make08 in one, for any place of the lens. soft beginning between s0 and s1 pc from the lens, soft end of the measured ball between edge0 and edge1 pc from the Sun.
       light in 10 parts, dust depth at ns distances, and how far away the light comes from"""
    BH,BW=h//bs+2,w//bs+2;B=np.zeros((BH,BW,n),np.float32);g=(t1/t0)**(1/(n-1));cx=w/2;cy=h/2
    for iy in prange(BH):
        for ix in range(BW):
            a=(ix*bs-cx)/f;b=(cy-iy*bs)/f;dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2];q=1/math.sqrt(dx*dx+dy*dy+dz*dz)
            for s in range(n):
                t=t0*g**s*q;x=eye[0]+t*dx;y=eye[1]+t*dy;z=eye[2]+t*dz;rr=math.sqrt(x*x+y*y+z*z)
                if rr>edge1 or rr<30:continue
                pd=(x-ple[0])**2+(y-ple[1])**2+(z-ple[2])**2
                if pd>40 and ball(Q,x,y,z,r0,lr)<3e-5:continue
                wx=nz(N,x/38.,y/38.,z/38.);wy=nz(N,y/38.+.31,z/38.+.7,x/38.);wz=nz(N,z/38.+.55,x/38.,y/38.+.2);vx=nz(N,x/11.+.1,y/11.,z/11.);vy=nz(N,y/11.,z/11.+.4,x/11.);vz=nz(N,z/11.,x/11.,y/11.+.8)
                st=1.;th=1.
                for o in range(len(calm)):gs=math.exp(-.5*((x-calm[o,0])**2+(y-calm[o,1])**2+(z-calm[o,2])**2)/calm[o,3]**2);st*=1-gs;th*=1-(1-calm[o,4])*gs
                v=ball(Q,x+st*(4.*wx+1.6*vx),y+st*(4.*wy+1.6*vy),z+st*(4.*wz+1.6*vz),r0,lr)
                if pd<40:v+=.0035*math.exp(-pd/9.)
                if v>0:
                    e=min(max((edge1-rr)/(edge1-edge0),0.),1.);td=t0*g**s;u=min(max((td-s0)/(s1-s0),0.),1.);B[iy,ix,s]=v*(v/.0022)**.28*gain*th*e*e*(3-2*e)*u*u*(3-2*u)
    I=np.zeros((h,w,10),np.float32);S=np.zeros((ns,h,w),np.float32);Dp=np.zeros((h,w),np.float32);nx,ny,nzz=J.shape[:3];gg=g**(1./m);tot=(n-1)*m
    for iy in prange(h):
        L=np.zeros(9)
        for ix in range(w):
            a=(ix+.5-cx)/f;b=(cy-iy-.5)/f;dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2];q=1/math.sqrt(dx*dx+dy*dy+dz*dz);dx*=q;dy*=q;dz*=q;tau=0.;dl=0.;dw=1e-9
            u=min(max((ix+.5)/bs,0.),BW-1.001);v=min(max((iy+.5)/bs,0.),BH-1.001);i=int(v);j=int(u);fv=v-i;fu=u-j;w00=(1-fv)*(1-fu);w01=(1-fv)*fu;w10=fv*(1-fu);w11=fv*fu;tt=t0
            for s in range(tot):
                k=s//m;c_=(s-k*m)/m;d0=B[i,j,k]*w00+B[i,j+1,k]*w01+B[i+1,j,k]*w10+B[i+1,j+1,k]*w11;d1=B[i,j,k+1]*w00+B[i,j+1,k+1]*w01+B[i+1,j,k+1]*w10+B[i+1,j+1,k+1]*w11;d_=d0*(1-c_)+d1*c_;ds=tt*(gg-1)
                if d_>5e-6:
                    x=eye[0]+tt*dx;y=eye[1]+tt*dy;z=eye[2]+tt*dz;e=d_*ds;cu_=1.
                    if d_>1e-4:
                        st=1.
                        for o in range(len(calm)):st*=1-math.exp(-.5*((x-calm[o,0])**2+(y-calm[o,1])**2+(z-calm[o,2])**2)/calm[o,3]**2)
                        cu_=curls(N,x,y,z,fine,st);e*=cu_
                    de=d_*(.35+.65*cu_)*2.6
                    p=(x-jo[0])/jd;r=(y-jo[1])/jd;o_=(z-jo[2])/jd;ii=int(min(max(p,0.),nx-1.001));jj=int(min(max(r,0.),ny-1.001));kk=int(min(max(o_,0.),nzz-1.001));p=min(max(p-ii,0.),1.);r=min(max(r-jj,0.),1.);o_=min(max(o_-kk,0.),1.)
                    for c in range(3):L[c]=amb[c];L[6+c]=0.;L[3+c]=((J[ii,jj,kk,c]*(1-o_)+J[ii,jj,kk+1,c]*o_)*(1-r)+(J[ii,jj+1,kk,c]*(1-o_)+J[ii,jj+1,kk+1,c]*o_)*r)*(1-p)+((J[ii+1,jj,kk,c]*(1-o_)+J[ii+1,jj,kk+1,c]*o_)*(1-r)+(J[ii+1,jj+1,kk,c]*(1-o_)+J[ii+1,jj+1,kk+1,c]*o_)*r)*p
                    for o in range(len(hot)):
                        hx=x-hot[o,0];hy=y-hot[o,1];hz=z-hot[o,2];h2=hx*hx+hy*hy+hz*hz
                        if h2<900.:
                            sh=math.exp(-math.sqrt(h2)*.16)/(h2+.12)
                            for c in range(3):L[6+c]+=hc[o,c]*sh
                    for c in range(3):
                        kq=.62*math.exp(-K[c]*tau)*(1-math.exp(-K[c]*e))*(.06+.94*math.exp(-K[c]*de));I[iy,ix,c]+=L[c]*kq;I[iy,ix,3+c]+=L[3+c]*kq;I[iy,ix,6+c]+=L[6+c]*kq
                    kq=math.exp(-K[1]*tau)*(1-math.exp(-K[1]*e));dl+=kq/tt;dw+=kq;tau+=e
                for o in range(len(HA)):
                    x=eye[0]+tt*dx-HA[o,0];y=eye[1]+tt*dy-HA[o,1];z=eye[2]+tt*dz-HA[o,2];h2=math.sqrt(x*x+y*y+z*z)/HA[o,3]
                    if h2<1.35:
                        h2+=.13*nz(N,x/9.,y/9.,z/9.)+.06*nz(N,x/4.,z/4.,y/4.);v_=min(max((1.-h2)/.22,0.),1.);I[iy,ix,9]+=HA[o,4]*v_*v_*(3-2*v_)*(.35+.65*h2*h2)*curls(N,x+3.,y,z,3,1.)*ds*math.exp(-K[0]*tau)
                tt*=gg
                if (s+1)*ns//tot>s*ns//tot:S[(s+1)*ns//tot-1,iy,ix]=tau
            Dp[iy,ix]=dw/dl if dl>0 else 0.
    return I,S,Dp
@njit(fastmath=True,cache=True)
def curls2(N,x,y,z,fine,st,foot):
    """make08.curls, without what is finer than the picture can show there (foot: size of a picture element, pc; 0: everything)"""
    a=1.;s=0.;L=13.;rd=0.;px=py=pz=0.;lost=0.
    for o in range(fine):
        q=1. if foot<=0 else min(max((L/foot-1.6)/2.4,0.),1.)
        if q<=0:break
        v=nz(N,(x+px)/L+.13*o,(y+py)/L+.29*o,(z+pz)/L+.41*o);v=v*st if o==0 else v;s+=q*a*max(min(v,1.2),-1.1)*(.55 if o==0 else 1.);rd+=q*a*(1.-1.9*min(abs(v),1.)-(1-st)*1.4*(o==0))*(.4 if o==0 else 1.);px+=.16*L*v;py-=.13*L*v;pz+=.11*L*v;a*=.66;L*=.5
    return math.exp(max(min(.66*s+1.0*rd-1.05,3.4),-3.))
@njit(fastmath=True,cache=True)
def _sheets(mode,E,c0,d,m_,step,lo,hi,rr2,t_,big):
    """where a ray passes the sheets that stand still in space. mode 0: balls round c0 (rr2: their radii, squared, rising), 1: planes across m_, step apart. fills t_ with rising distances, gives their number"""
    n=0
    if mode==1:
        u=-(d[0]*m_[0]+d[1]*m_[1]+d[2]*m_[2])
        if u<.05:return 0
        a0=E[0]*m_[0]+E[1]*m_[1]+E[2]*m_[2];k=math.floor((a0-4.)/step)
        if k>hi:k=hi
        while k>=lo:
            t_[n]=(a0-k*step)/u;n+=1;k-=1
        return n
    ax=E[0]-c0[0];ay=E[1]-c0[1];az=E[2]-c0[2];b=ax*d[0]+ay*d[1]+az*d[2];r2=ax*ax+ay*ay+az*az;p2=max(r2-b*b,0.)
    ns_=len(rr2);s0=np.searchsorted(rr2,p2);s1=np.searchsorted(rr2,r2)
    if b<0:                                                             # on the way towards c0 first
        for s in range(s1-1,s0-1,-1):t_[n]=-b-math.sqrt(rr2[s]-p2);n+=1
        first=s0
    else:first=s1
    for s in range(first,ns_):
        t=-b+math.sqrt(rr2[s]-p2)
        if t>big:break
        t_[n]=t;n+=1
    return n
@njit(fastmath=True,parallel=True,cache=True)
def cloud2(w,h,f,R,eye,mode,c0,m_,step,rr2,Q,N,r0,lr,J,jo,jd,hot,hc,amb,K,t0,t1,nb,ns,fine,HA,calm,ple,gain,bs,s0,s1,edge0,edge1,lit,foot):
    """cloud() for the final. the dust is sampled on sheets that stand still in space (up to 146 s the very sheets of still 08, balls round its lens; later planes across the line to Andromeda), not on shells that travel with the lens: so every key picture shows the same threads, those of the still, and they do not boil.
       light in 4 parts: the three lamps already mixed (lit: ambient, near, hot), and red hydrogen"""
    BH,BW=h//bs+2,w//bs+2;B=np.zeros((BH,BW,nb),np.float32);cx=w/2;cy=h/2;g=(t1/t0)**(1/(nb-1));sh_=np.array([t0*g**s for s in range(nb)])
    for iy in prange(BH):
        for ix in range(BW):
            a=(ix*bs-cx)/f;b=(cy-iy*bs)/f;dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2];q=1/math.sqrt(dx*dx+dy*dy+dz*dz)
            for s in range(nb):
                td=t0*g**s;t=td*q;x=eye[0]+t*dx;y=eye[1]+t*dy;z=eye[2]+t*dz;rr=math.sqrt(x*x+y*y+z*z)
                if rr>edge1 or rr<30:continue
                pd=(x-ple[0])**2+(y-ple[1])**2+(z-ple[2])**2
                if pd>40 and ball(Q,x,y,z,r0,lr)<3e-5:continue
                wx=nz(N,x/38.,y/38.,z/38.);wy=nz(N,y/38.+.31,z/38.+.7,x/38.);wz=nz(N,z/38.+.55,x/38.,y/38.+.2);vx=nz(N,x/11.+.1,y/11.,z/11.);vy=nz(N,y/11.,z/11.+.4,x/11.);vz=nz(N,z/11.,x/11.,y/11.+.8)
                st=1.;th=1.
                for o in range(len(calm)):gs=math.exp(-.5*((x-calm[o,0])**2+(y-calm[o,1])**2+(z-calm[o,2])**2)/calm[o,3]**2);st*=1-gs;th*=1-(1-calm[o,4])*gs
                v=ball(Q,x+st*(4.*wx+1.6*vx),y+st*(4.*wy+1.6*vy),z+st*(4.*wz+1.6*vz),r0,lr)
                if pd<40:v+=.0035*math.exp(-pd/9.)
                if v>0:
                    e=min(max((edge1-rr)/(edge1-edge0),0.),1.);u=min(max((td-s0)/(s1-s0),0.),1.);B[iy,ix,s]=v*(v/.0022)**.28*gain*th*e*e*(3-2*e)*u*u*(3-2*u)
    I=np.zeros((h,w,4),np.float32);S=np.zeros((ns,h//2,w//2),np.float32);Dp=np.zeros((h,w),np.float32);T=np.zeros((h,w),np.float32);nx,ny,nzz=J.shape[:3];lev=np.array([t0*(t1/t0)**((i+1)/ns) for i in range(ns)]);lo=-math.ceil(edge1/step);hi=math.ceil(edge1/step)
    for iy in prange(h):
        L=np.zeros(3);hm=lit[2];t_=np.zeros(4096);d=np.zeros(3)
        for ix in range(w):
            a=(ix+.5-cx)/f;b=(cy-iy-.5)/f;dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2];q=1/math.sqrt(dx*dx+dy*dy+dz*dz);dx*=q;dy*=q;dz*=q;tau=0.;dl=0.;dw=1e-9;lv=0;keep=(iy&1)==0 and (ix&1)==0 and iy//2<h//2 and ix//2<w//2
            d[0]=dx;d[1]=dy;d[2]=dz;n=_sheets(mode,eye,c0,d,m_,step,lo,hi,rr2,t_,t1*1.02);kb=0
            u=min(max((ix+.5)/bs,0.),BW-1.001);v=min(max((iy+.5)/bs,0.),BH-1.001);i=int(v);j=int(u);fv=v-i;fu=u-j;w00=(1-fv)*(1-fu);w01=(1-fv)*fu;w10=fv*(1-fu);w11=fv*fu
            for s in range(n-1):
                tt=t_[s];ds=t_[s+1]-tt
                while lv<ns and tt>lev[lv]:
                    if keep:S[lv,iy//2,ix//2]=tau
                    lv+=1
                if tt<s0 or tt<t0:continue
                while kb<nb-2 and tt>sh_[kb+1]:kb+=1
                k=kb;c_=min((tt-sh_[k])/(sh_[k+1]-sh_[k]),1.);d0=B[i,j,k]*w00+B[i,j+1,k]*w01+B[i+1,j,k]*w10+B[i+1,j+1,k]*w11;d1=B[i,j,k+1]*w00+B[i,j+1,k+1]*w01+B[i+1,j,k+1]*w10+B[i+1,j+1,k+1]*w11;d_=d0*(1-c_)+d1*c_
                x=eye[0]+tt*dx;y=eye[1]+tt*dy;z=eye[2]+tt*dz
                if d_>5e-6 and tau<9.:
                    e=d_*ds;cu_=1.
                    if d_>1e-4:
                        st=1.
                        for o in range(len(calm)):st*=1-math.exp(-.5*((x-calm[o,0])**2+(y-calm[o,1])**2+(z-calm[o,2])**2)/calm[o,3]**2)
                        cu_=curls2(N,x,y,z,fine,st,tt/f*foot);e*=cu_
                    de=d_*(.35+.65*cu_)*2.6
                    p=(x-jo[0])/jd;r=(y-jo[1])/jd;o_=(z-jo[2])/jd;ii=int(min(max(p,0.),nx-1.001));jj=int(min(max(r,0.),ny-1.001));kk=int(min(max(o_,0.),nzz-1.001));p=min(max(p-ii,0.),1.);r=min(max(r-jj,0.),1.);o_=min(max(o_-kk,0.),1.)
                    for c in range(3):L[c]=lit[0]*amb[c]+lit[1]*(((J[ii,jj,kk,c]*(1-o_)+J[ii,jj,kk+1,c]*o_)*(1-r)+(J[ii,jj+1,kk,c]*(1-o_)+J[ii,jj+1,kk+1,c]*o_)*r)*(1-p)+((J[ii+1,jj,kk,c]*(1-o_)+J[ii+1,jj,kk+1,c]*o_)*(1-r)+(J[ii+1,jj+1,kk,c]*(1-o_)+J[ii+1,jj+1,kk+1,c]*o_)*r)*p)
                    for o in range(len(hot)):
                        hx=x-hot[o,0];hy=y-hot[o,1];hz=z-hot[o,2];h2=hx*hx+hy*hy+hz*hz
                        if h2<900.:
                            sh=math.exp(-math.sqrt(h2)*.16)/(h2+.12)
                            for c in range(3):L[c]+=hm*hc[o,c]*sh
                    for c in range(3):I[iy,ix,c]+=L[c]*.62*math.exp(-K[c]*tau)*(1-math.exp(-K[c]*e))*(.06+.94*math.exp(-K[c]*de))
                    kq=math.exp(-K[1]*tau)*(1-math.exp(-K[1]*e));dl+=kq/tt;dw+=kq;tau+=e
                for o in range(len(HA)):
                    X=x-HA[o,0];Y=y-HA[o,1];Z=z-HA[o,2];h2=(X*X+Y*Y+Z*Z)/(HA[o,3]*HA[o,3])
                    if h2<1.8225:
                        h2=math.sqrt(h2)+.13*nz(N,X/9.,Y/9.,Z/9.)+.06*nz(N,X/4.,Z/4.,Y/4.);v_=min(max((1.-h2)/.22,0.),1.);I[iy,ix,3]+=HA[o,4]*v_*v_*(3-2*v_)*(.35+.65*h2*h2)*curls(N,X+3.,Y,Z,3,1.)*ds*math.exp(-K[0]*tau)
            if keep:
                while lv<ns:S[lv,iy//2,ix//2]=tau;lv+=1
            Dp[iy,ix]=dw/dl if dl>0 else 0.;T[iy,ix]=tau
    return I,T,S,Dp
@njit(fastmath=True,cache=True)
def streaks(I,x0,y0,x1,y1,c,s):
    """points of light that move from x0,y0 to x1,y1 while the shutter is open"""
    h,w=I.shape[:2];gx=np.zeros(132);gy=np.zeros(132)
    for i in range(len(x0)):
        L=math.hypot(x1[i]-x0[i],y1[i]-y0[i]);n=min(int(L/(.75*max(s[i],.6)))+1,260);r=max(1,int(3.*s[i]+1.));k=1/(2*s[i]*s[i])
        if r>64:r=64
        for q in range(n):
            a=(q+.5)/n;X=x0[i]+(x1[i]-x0[i])*a-.5;Y=y0[i]+(y1[i]-y0[i])*a-.5
            if not(X>-r and X<w+r and Y>-r and Y<h+r):continue
            u0=int(math.floor(X))-r+1;v0=int(math.floor(Y))-r+1;m=2*r;tx=0.;ty=0.
            for j in range(m):
                gx[j]=math.exp(-(u0+j-X)**2*k);gy[j]=math.exp(-(v0+j-Y)**2*k);tx+=gx[j];ty+=gy[j]
            t=1/(tx*ty*n)
            for j in range(m):
                v=v0+j
                if v<0 or v>=h:continue
                g=gy[j]*t
                for l in range(m):
                    u=u0+l
                    if 0<=u<w:
                        e=g*gx[l]
                        for b in range(3):I[v,u,b]+=c[i,b]*e
LMAX=24.                                                           # no star is drawn longer than this many of 1920 points
def _stamps():
    """a small round disc with a soft edge, exp(-(r/a)**3), for 40 softnesses and 16 x 16 places inside a picture element, made once: SA softness a, SO where it begins in SK, half its width"""
    A_=.74*1.36*1.045**np.arange(40);R=(1.75*A_+1.5).astype(int);O=np.concatenate([[0],np.cumsum(256*(2*R)**2)]);K=np.zeros(O[-1],np.float32)
    for q,(a,r) in enumerate(zip(A_,R)):
        g=np.arange(2*r)-r+1;ph=(np.arange(16)+.5)/16;d=g[None]-ph[:,None];r2=(d[:,None,:,None]**2+d[None,:,None,:]**2)/a**2;k=np.where(r2<4.6,np.exp(-r2**1.5),0);k/=k.sum((2,3),keepdims=True);K[O[q]:O[q+1]]=k.ravel()
    return A_,O[:-1].copy(),R.astype(np.int64),K
SA,SO,SR,SK=_stamps()
@njit(fastmath=True,cache=True)
def _trails(I,x0,y0,x1,y1,c,s,k,SA,SO,SR,SK,Lm):
    h,w=I.shape[:2];ls=1/math.log(1.045)
    for i in range(len(x0)):
        dx=x1[i]-x0[i];dy=y1[i]-y0[i];L=math.hypot(dx,dy);l=L/k;f=1/(1+(l/22.)**2)
        if f<.004:continue
        kl=int(min(max(math.log(s[i]*1.36/SA[0])*ls+.5,0.),39.));r=SR[kl];n=1;q=1.;m=2*r;o0=SO[kl]
        if L>.35:q=1/(1+(L/Lm)**3)**(1/3.);n=int(L*q/(.75*s[i]))+2
        mx=(x0[i]+x1[i])*.5-.5;my=(y0[i]+y1[i])*.5-.5;R=r+L*q*.5
        if not(mx>-R-1 and mx<w+R and my>-R-1 and my<h+R):continue
        tw=0.
        for j in range(n):v=(2*j+1.)/n-1;v=1-v*v;tw+=v*math.sqrt(v) if n>1 else 1.
        for j in range(n):
            v=(2*j+1.)/n-1;t=1-v*v;t=(t*math.sqrt(t) if n>1 else 1.)/tw*f;X=mx+dx*q*.5*v if n>1 else mx;Y=my+dy*q*.5*v if n>1 else my
            fx=math.floor(X);fy=math.floor(Y);u0=int(fx)-r+1;v0=int(fy)-r+1;o=o0+(int((Y-fy)*16)*16+int((X-fx)*16))*m*m;c0=c[i,0]*t;c1=c[i,1]*t;c2=c[i,2]*t
            if u0>=0 and v0>=0 and u0+m<=w and v0+m<=h:
                for b in range(m):
                    for e in range(m):z=SK[o+b*m+e];I[v0+b,u0+e,0]+=c0*z;I[v0+b,u0+e,1]+=c1*z;I[v0+b,u0+e,2]+=c2*z
            else:
                for b in range(m):
                    if not 0<=v0+b<h:continue
                    for e in range(m):
                        if 0<=u0+e<w:z=SK[o+b*m+e];I[v0+b,u0+e,0]+=c0*z;I[v0+b,u0+e,1]+=c1*z;I[v0+b,u0+e,2]+=c2*z
def trails(I,x0,y0,x1,y1,c,s,k):
    """streaks() for the final. every star is a small round disc with a soft edge, wider than a picture element, so that its light is shared between neighbours without jumping.
       a star that moves while the shutter is open: thin, pointed at both ends, never longer than LMAX; the faster it goes the fainter it is, so that near stars fade in as they fall behind. k: width of the picture / 1920"""
    _trails(I,x0,y0,x1,y1,c,s,k,SA,SO,SR,SK,LMAX*1.25*k)
def tame(P0,P1,k):
    """the wide glow of moving stars: its way while the shutter is open shortened as in trails(), and how much of it is left"""
    d=P1-P0;L=np.hypot(d[:,0],d[:,1])/k;q=1/(1+(L/LMAX)**3)**(1/3.);m=(P0+P1)*.5;d=d*(q*.7)[:,None]*.5;return m-d,m+d,1/(1+(L/22.)**2)/(1+(L/7.)**2)
BIG=os.environ.get('FILM')=='final';FINE=.50                      # FINE: how much softer than in the still the faintest stars are drawn, so that they do not sparkle when they move
class Near:
    KEYS=('q','M','c','hot','hc','mw','ha','gp','gc','gd')
    def __init__(s):
        f=KEEP+'near.npz'
        if not os.path.exists(f):s.build();np.savez(f,**{k:np.asarray(getattr(s,k),np.float32) for k in s.KEYS})
        else:
            z=np.load(f)
            for k in s.KEYS:setattr(s,k,z[k])
        if BIG:s.gp=(s.gp*5.+G@V['m31']*300.).astype(np.float32)      # the grain of the Milky Way belongs to the map behind it: at still 08 each star stands exactly on its own patch of light, and it drifts away from it by less than a degree
    def build(s):
        p,M,col=stars();p=p.copy();M=M.copy();r=np.linalg.norm(p,axis=1)+1e-9;u=PLE@G/136.;pl=np.where((p@u/r>math.cos(math.radians(2.6)))&(r>112)&(r<165))[0];rn=136+np.clip((r[pl]-136)*.12,-3,3);M[pl]+=5*np.log10(r[pl]/rn);p[pl]*=(rn/r[pl])[:,None]
        q=p@G.T;s.Q=np.load(A.D+'/dustball8.npy',mmap_mode='r');cum=np.load(A.D+'/dustcum.npy',mmap_mode='r')
        r=np.linalg.norm(q,axis=1);k=np.clip(np.log(np.maximum(r,1)/RB[0])/LR,0,len(RB)-1).astype(int);bb=((np.arcsin(np.clip(q[:,2]/np.maximum(r,1e-9),-1,1))/np.pi+.5)*NB).astype(int).clip(0,NB-1);ll=((np.arctan2(q[:,1],q[:,0])/(2*np.pi)%1)*NL).astype(int).clip(0,NL-1);es=np.where(r>RB[0],cum[bb,ll,k].astype(float),0)
        s.q,s.M,s.r=q,M,r;c=col*np.exp(np.minimum(es,.75)[:,None]*KRGB*.8);s.c=c.astype(np.float32)      # as if no dust stood before them
        e8=G@V['m31']*300.;b=np.where((M<-.3)&(r<600))[0];b=b[(q[b]@unit(-e8)>-290)];Qf=np.asarray(s.Q);dn=np.array([ball(Qf,*q[i],RB[0],LR) for i in b]);sc=10**(-.4*M[b])*(dn+2e-5);b=b[np.argsort(-sc)[:46]];b=np.union1d(b,np.where((np.linalg.norm(q-PLE,axis=1)<5)&(M<.5))[0]);s.hot=q[b].astype(np.float32);s.hc=(col[b]*(10**(-.4*(M[b]-ZERO))*100/(4*np.pi)/1371.**2)[:,None]).astype(np.float32)
        E=cv2.GaussianBlur(np.asarray(cum[...,51],np.float32),(0,0),2.5);s.maps(E)
    def maps(s,E):
        """the far Milky Way as one picture of the whole sky (galactic, 1/8 degree), with the near clouds taken out, sharp and soft, and red hydrogen; the look of make08 is already in it"""
        l=(np.arange(NL)+.5)*2*np.pi/NL;b=-np.pi/2+(np.arange(NB)+.5)*np.pi/NB;L_,B_=np.meshgrid(l,b);d=np.stack([np.cos(B_)*np.cos(L_),np.cos(B_)*np.sin(L_),np.sin(B_)],-1)
        mw=milkyway(d@G)*np.minimum(np.exp(E[...,None]*KRGB*.8),4).astype(np.float32);px=.125/math.degrees(1/1371.);pad=lambda a:np.concatenate([a[:,-60:],a,a[:,:60]],1);bl=lambda a,sg:cv2.GaussianBlur(pad(a),(0,0),sg/px)[:,60:-60]
        m=MIX;a_=bl(mw,1.5);b_=bl(mw,7);u=np.clip((b_.mean(2,keepdims=True)-.012)/.02,0,1);mw=(b_*(1-u)+a_*u)*m['mw'];L1=mw.mean(2,keepdims=True)/m['mw'];q=np.clip(L1/.030,0,1)*m['gold'];mw=mw*(np.array([1.06,.97,.86],np.float32)*(1-q)+np.array([1.17,.92,.62],np.float32)*q);s.mw=(mw*(L1/(L1+m['deep']))**.9).astype(np.float32)
        from astropy.io import fits
        a=np.nan_to_num(fits.getdata(A.D+'/halpha.fits').astype(np.float32));a=cv2.medianBlur(a,3);h,w=a.shape;la=(180-(np.arange(w)+.5)*360/w)%360;be=-90+(np.arange(h)+.5)*180/h;X,Y=np.meshgrid(la,be);sep=lambda l0,b0:np.degrees(np.arccos(np.clip(np.sin(np.radians(b0))*np.sin(np.radians(Y))+np.cos(np.radians(b0))*np.cos(np.radians(Y))*np.cos(np.radians(X-l0)),-1,1)))
        keep=np.exp(-(np.abs(Y+1)/8.5)**3)
        for l0,b0,r in((258,-3,19),(6.3,23.6,7),(351,20,8),(195,-12,8)):keep=keep*(1-.95/(1+np.exp((sep(l0,b0)-r)/1.5)))
        a=np.maximum(a-6,0)*keep.astype(np.float32);x=(((180-np.degrees(L_))%360)*w/360-.5).astype(np.float32);y=((np.degrees(B_)+90)*h/180-.5).astype(np.float32);a=np.maximum(cv2.remap(a,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP),0);s.ha=(a/(1+a/160)*m['ha']).astype(np.float32)
        # faint stars, so many that they are the grain of the Milky Way. each stands at one place in space, some 7 thousand parsecs away
        rng=np.random.default_rng(7);g=s.mw.mean(2);om=(np.pi/NB)*(2*np.pi/NL)*np.cos(B_);P=((g+.0006)*om).ravel();dr=d.reshape(-1,3);a_=unit(G@(AUPOS['sun']-AUPOS['saturn']));b_=-(G@V['m31']);v=np.max([dr@unit(a_*(1-t)+b_*t) for t in np.linspace(0,1,7)],0);lim=math.cos(math.radians(44));P[v<lim]=0;P/=P.sum();n=3300000;i=rng.choice(P.size,n,p=P);fl=np.minimum(rng.pareto(1.9,n)+.2,25);tot=(g*om).ravel()[v>=lim].sum()*1371.**2;fl*=tot*.45/fl.sum()      # light in elements of the still
        lo=(l[i%NL]+(rng.random(n)-.5)*2*np.pi/NL);ba=(b[i//NL]+(rng.random(n)-.5)*np.pi/NB);D=np.exp(rng.normal(math.log(7000),.3,n));sp=(g/(bl(g,40)+1e-5)).ravel()[i]>1.7;D[sp]=5400.;print('in star clusters',sp.mean());      # omega Centauri and the like are balls far away, not lines
        s.gp=(np.stack([np.cos(ba)*np.cos(lo),np.cos(ba)*np.sin(lo),np.sin(ba)],-1)*D[:,None]).astype(np.float32);cc=kelvin(np.clip(rng.normal(5200,1300,n),3000,12000));loc=s.mw.reshape(-1,3)[i];loc=loc/np.maximum(loc.mean(1,keepdims=True),1e-9);s.gc=(fl[:,None]*(.5*cc/cc.mean(1,keepdims=True)+.5*loc)).astype(np.float32);s.gd=D.astype(np.float32)
    def far(s,c):
        """light at infinity in the directions of the picture: Milky Way, red hydrogen (one number)"""
        d=c.rays()@G.T;x=((np.arctan2(d[...,1],d[...,0])/(2*np.pi)%1)*NL-.5).astype(np.float32);y=((np.arcsin(np.clip(d[...,2],-1,1))/np.pi+.5)*NB-.5).astype(np.float32);f=lambda a:cv2.remap(a,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);return f(s.mw),f(s.ha)
    def key(s,c,n=150,sub=2,fine=5,ns=24,soft=(8.,30.),edge=(620.,760.)):
        """trace the dust. c: kit camera, eye in parsecs from the Sun (ICRS)"""
        eye=G@c.eye;r=np.linalg.norm(eye);t0=max(6.,r-edge[1]);t1=max(r+edge[1]*.98,60.)
        # the far end only as far as the ball reaches in this field
        if not hasattr(s,'Qf'):s.Qf=np.load(A.D+'/dustball8.npy');s.N=noise();s.J,s.jo,s.jd=A.lamps()
        amb=np.array([1.,.86,.80],np.float32)*.0042;I,S,D=cloud(c.w,c.h,c.f,c.R@G.T,eye,s.Qf,s.N,RB[0],LR,s.J,s.jo,s.jd,s.hot,s.hc,amb,KRGB,t0,t1,n,sub,ns,fine,HAB,CALM,PLE,MIX['gain'],4,soft[0],soft[1],edge[0],edge[1]);return dict(I=I,S=S,D=D,t0=t0,t1=t1)

    def key2(s,c,planes=False,foot=0.,step=2.5,fine=6,ns=24,soft=(8.,30.),edge=(620.,760.),bs=5,nb=200):
        """key() for the final: sheets that stand still in space, lamps already mixed"""
        eye=G@c.eye;r=np.linalg.norm(eye);t0=max(6.,r-edge[1]);t1=max(r+edge[1]*.98,60.);m=MIX;gg=36.**(1/458.)
        if not hasattr(s,'Qf'):s.Qf=np.load(A.D+'/dustball8.npy');s.N=noise();s.J,s.jo,s.jd=A.lamps()
        k=350;amb=np.array([1.,.86,.80],np.float32)*.0042;I,T,S,D=cloud2(c.w,c.h,c.f,c.R@G.T,eye,int(planes),G@V['m31']*300.,G@V['m31'],step,(25*gg**np.arange(-k,518.))**2,s.Qf,s.N,RB[0],LR,s.J,s.jo,s.jd,s.hot,s.hc,amb,KRGB,t0,t1,nb,ns,fine,HAB,CALM,PLE,m['gain'],bs,soft[0],soft[1],edge[0],edge[1],np.array([m['amb'],m['near'],m['hot']])*m['scat'],float(foot));return dict(I=I,T=T,S=S,D=D,t0=t0,t1=t1)

# ---------------------------------------------------------------- a traced key picture, made ready to be slid
def shade(k,f,mix=MIX):
    """light and depth of the traced dust → colour (as make08 does it), total depth, distance. f: picture elements per radian"""
    m=mix;I,T,z=k['I'].astype(np.float32),(k['T'] if 'T' in k else k['S'][-1]).astype(np.float32),f/1371.;bl=lambda a,s:cv2.GaussianBlur(a,(0,0),max(s*z,.4),borderType=cv2.BORDER_REPLICATE)
    o=I[...,:3] if I.shape[2]==4 else (I[...,:3]*m['amb']+I[...,3:6]*m['near']+I[...,6:9]*m['hot'])*m['scat'];red=I[...,-1:];lt=np.log(T+.03);hp=lt-bl(lt,16)*.6-bl(lt,50)*.4;tk=np.clip((bl(T,6)-m['t0'])/(m['t1']-m['t0']),0,1);tk=tk*tk*(3-2*tk)
    o=o*np.exp(np.clip(hp,-1.2,1.2)*(m['thin']*(1-tk)-m['relief']*tk))[...,None]*(np.array([.98,.94,1.15],np.float32)*(1-m['warm']*tk[...,None])+np.array([1.22,.96,.90],np.float32)*m['warm']*tk[...,None]);L=o.mean(2,keepdims=True);o=o*m['lift']*np.maximum((L/(L+m['toe']))**m['steep'],m['floor']*tk[...,None])+red*np.array([1.,.17,.26],np.float32)*m['balls']
    D=k['D'].astype(np.float32);w=(T+1e-4)*(D>0);w=np.minimum(w,.5);q_=max(z/.307,1.);g=lambda s_:(lambda s:cv2.GaussianBlur(np.where(D>0,1/np.maximum(D,1e-3),0)*w,(0,0),s)/(cv2.GaussianBlur(w,(0,0),s)+1e-7))(s_*q_);a=g(3.);b=g(25.);c=cv2.GaussianBlur(w,(0,0),3.*q_);q=c/(c+.003);inv=a*q+b*(1-q);return np.dstack([o,T]).astype(np.float32),np.maximum(inv,1e-5).astype(np.float32)
def slide(pic,inv,kc,c):
    """a shaded key picture (camera kc) as seen from camera c, by its distances. returns the 4 channels and how much of it is known (0…1)"""
    d=c.rays();S=lambda X:(lambda q:((q[...,0]/np.maximum(q[...,2],1e-6)*kc.f+kc.w/2-.5).astype(np.float32),(kc.h/2-q[...,1]/np.maximum(q[...,2],1e-6)*kc.f-.5).astype(np.float32),q[...,2]))((X-kc.eye)@kc.R.T);far=S(c.eye+d*1e7);x,y=far[0],far[1]
    for _ in range(4):i=cv2.remap(inv,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);x,y,z=S(c.eye+d/i[...,None])
    m=np.minimum(np.minimum(x,kc.w-1-x),np.minimum(y,kc.h-1-y));k=np.clip(m/(.03*kc.w),0,1)*(z>0);return cv2.remap(pic,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),(k*k*(3-2*k)).astype(np.float32)
@njit(fastmath=True,cache=True)
def _four(S,k,i,j,fy,fx):return (S[k,i,j]*(1-fx)+S[k,i,j+1]*fx)*(1-fy)+(S[k,i+1,j]*(1-fx)+S[k,i+1,j+1]*fx)*fy
@njit(fastmath=True,cache=True)
def _tau(S,eye,R,f,lt0,ilr,x,y,z):
    ns,h,w=S.shape;a=x-eye[0];b=y-eye[1];c=z-eye[2];u=a*R[0,0]+b*R[0,1]+c*R[0,2];v=a*R[1,0]+b*R[1,1]+c*R[1,2];q=a*R[2,0]+b*R[2,1]+c*R[2,2]
    if q<=1e-3:return 0.
    yy=min(max(h*.5-v/q*f-.5,0.),h-1.001);xx=min(max(w*.5+u/q*f-.5,0.),w-1.001);i=int(yy);j=int(xx);fy=yy-i;fx=xx-j;d=math.sqrt(a*a+b*b+c*c);l=(math.log(max(d,1e-3))-lt0)*ilr*ns-1
    if l<=-1:return 0.
    if l>=ns-1:return _four(S,ns-1,i,j,fy,fx)
    k=int(math.floor(l));g=l-k;s0=_four(S,k,i,j,fy,fx) if k>=0 else 0.;return s0*(1-g)+_four(S,k+1,i,j,fy,fx)*g
@njit(fastmath=True,cache=True)
def _halo(t,B):t=min(max((B/t-.6)/.9,0.),1.);return t*t*(3-2*t)
@njit(fastmath=True,cache=True)
def _stars(q,M,col,e0,R0,e1,R1,f,w,h,k,gain,shy,sun,SA,eA,RA,fA,tA,lA,SB,eB,RB_,fB,tB,lB,wB,K,faint,drop,minb,O,P0,P1,Z):
    """which stars are in the picture and how bright: fills colour O, places at both ends of the shutter and softness. make08.make in short"""
    n=0;mx=w*.03+20;em=(e0+e1)*.5
    for i in range(1,len(q)):
        x,y,z=q[i,0],q[i,1],q[i,2];a=x-em[0];b=y-em[1];c=z-em[2];d2=a*a+b*b+c*c;m=M[i]+2.5*math.log10(max(d2,1e-12))-5
        if m>13.2:continue
        zz=a*R0[2,0]+b*R0[2,1]+c*R0[2,2]
        if zz<=0:continue
        a=x-e0[0];b=y-e0[1];c=z-e0[2];z0=a*R0[2,0]+b*R0[2,1]+c*R0[2,2]
        if z0<=1e-4:continue
        x0=w*.5+(a*R0[0,0]+b*R0[0,1]+c*R0[0,2])/z0*f;y0=h*.5-(a*R0[1,0]+b*R0[1,1]+c*R0[1,2])/z0*f
        a=x-e1[0];b=y-e1[1];c=z-e1[2];z1=a*R1[2,0]+b*R1[2,1]+c*R1[2,2]
        if z1<=1e-4:continue
        x1=w*.5+(a*R1[0,0]+b*R1[0,1]+c*R1[0,2])/z1*f;y1=h*.5-(a*R1[1,0]+b*R1[1,1]+c*R1[1,2])/z1*f
        if max(x0,x1)<-mx or min(x0,x1)>w+mx or max(y0,y1)<-mx or min(y0,y1)>h+mx:continue
        ta=_tau(SA,eA,RA,fA,tA,lA,x,y,z)*(1-wB)+(_tau(SB,eB,RB_,fB,tB,lB,x,y,z)*wB if wB>0 else 0.)
        F=math.exp(-.921034*(m-6.));r=F*col[i,0]*math.exp(-ta*K[0]);g=F*col[i,1]*math.exp(-ta*K[1]);b=F*col[i,2]*math.exp(-ta*K[2]);B=max(r,g,b);u=(B/(B+faint))**drop
        if shy>0:u*=1-shy*math.exp(-.5*(((x0-sun[0])**2+(y0-sun[1])**2)/(k*230)**2))
        B*=u;u*=1/math.sqrt(1+(B/150)**2);B/=math.sqrt(1+(B/150)**2)
        if B*gain<minb:continue
        dist=math.sqrt(d2);so=.56+.10*min(max(math.log10(max(B,1e-3))+1,0.),3.)+.35*min(max(1-dist/90,0.),1.);core=1.6*(1-math.exp(-B/1.6))+.12*math.log(1+B);r*=u/B;g*=u/B;b*=u/B;gy=(r+g+b)/3;s=.72+.5*min(max(B/.5,0.),1.)
        O[n,0]=max(gy+(r-gy)*s,0.);O[n,1]=max(gy+(g-gy)*s,0.);O[n,2]=max(gy+(b-gy)*s,0.);O[n,3]=min(B,core*3.2);O[n,4]=B;P0[n,0]=x0;P0[n,1]=y0;P1[n,0]=x1;P1[n,1]=y1;Z[n]=so;n+=1
    return n
def stars08(n,c0,c1,A_,B_,wB,gain=1.,shy=0.,sun=(0,0),lift=1.):
    """the real stars, moving while the shutter is open. c0,c1: cameras (parsecs, ICRS) when it opens and closes. A_,B_: the two traced keys (dict with S, cam, lt0, ilr), wB share of the second"""
    w,h=c0.w,c0.h;k=w/1920;I=np.zeros((h,w,3),np.float32);N=len(n.q)
    if not hasattr(n,'_o'):n._o=(np.zeros((N,5),np.float32),np.zeros((N,2)),np.zeros((N,2)),np.zeros(N))
    O,P0,P1,Z=n._o;U=lambda q:(q['S'],G@q['cam'].eye,q['cam'].R@G.T,q['cam'].f*q['S'].shape[2]/q['cam'].w,q['lt0'],q['ilr']);m=_stars(n.q,n.M,n.c,G@c0.eye,c0.R@G.T,G@c1.eye,c1.R@G.T,c0.f,w,h,k,gain,shy,np.array(sun,float),*U(A_),*U(B_),wB,KRGB,MIX['faint'],MIX['drop'],3e-4,O,P0,P1,Z)
    # stars are not drawn sharper than the picture elements, or they twinkle as they move
    O,P0,P1,Z=O[:m],P0[:m],P1[:m],Z[:m];a=gain*k*k*lift;B=O[:,4]
    if BIG:
        l=np.clip(np.hypot(*(P1-P0).T)/k/9.,0,1);l=l*l*(3-2*l);z=np.hypot(Z,FINE);trails(I,P0[:,0],P0[:,1],P1[:,0],P1[:,1],O[:,:3]*(O[:,3]*a)[:,None],np.maximum((z*(1-l)+.76*l)*k,.74),k)
        for sg,am,t in((2.4,.30,.6),(6.5,.16,3.),(17,.06,12.)):
            j=np.where(B>.6*t)[0];x=np.clip((B[j]/t-.6)/.9,0,1);p0,p1,q=tame(P0[j],P1[j],k);w_=q>.01;j=j[w_];x=x[w_];streaks(I,p0[w_,0],p0[w_,1],p1[w_,0],p1[w_,1],O[j,:3]*(am*B[j]**.8*3*a*x*x*(3-2*x)*q[w_])[:,None],np.full(len(j),math.hypot(sg*k,.3)))
        return I
    soft=lambda s:np.hypot(s*k,.46 if k<.8 else .33);streaks(I,P0[:,0],P0[:,1],P1[:,0],P1[:,1],O[:,:3]*(O[:,3]*a)[:,None],soft(Z))
    for sg,am,t in((2.4,.30,.6),(6.5,.16,3.),(17,.06,12.)):
        j=np.where(B>.6*t)[0];x=np.clip((B[j]/t-.6)/.9,0,1);streaks(I,P0[j,0],P0[j,1],P1[j,0],P1[j,1],O[j,:3]*(am*B[j]**.8*3*a*x*x*(3-2*x))[:,None],np.full(len(j),math.hypot(sg*k,.3)))
    return I
@njit(fastmath=True,cache=True)
def _pick(P,e,R,e0,R0,e1,R1,f,w,h,m,zmin,I,X):
    """which points stand in the picture (camera e,R), and where they are when the shutter opens and closes"""
    n=0;lim=min(max(P.shape[0],1),I.shape[0])
    for i in range(lim):
        a=P[i,0]-e[0];b=P[i,1]-e[1];c=P[i,2]-e[2];z=a*R[2,0]+b*R[2,1]+c*R[2,2]
        if z<=zmin:continue
        k=f/z;x=w*.5+(a*R[0,0]+b*R[0,1]+c*R[0,2])*k
        if x<-m or x>w+m:continue
        y=h*.5-(a*R[1,0]+b*R[1,1]+c*R[1,2])*k
        if y<-m or y>h+m:continue
        X[n,4]=z;X[n,5]=math.sqrt(a*a+b*b+c*c);a=P[i,0]-e0[0];b=P[i,1]-e0[1];c=P[i,2]-e0[2];z=max(a*R0[2,0]+b*R0[2,1]+c*R0[2,2],zmin*.3);k=f/z;X[n,0]=w*.5+(a*R0[0,0]+b*R0[0,1]+c*R0[0,2])*k;X[n,1]=h*.5-(a*R0[1,0]+b*R0[1,1]+c*R0[1,2])*k
        a=P[i,0]-e1[0];b=P[i,1]-e1[1];c=P[i,2]-e1[2];z=max(a*R1[2,0]+b*R1[2,1]+c*R1[2,2],zmin*.3);k=f/z;X[n,2]=w*.5+(a*R1[0,0]+b*R1[0,1]+c*R1[0,2])*k;X[n,3]=h*.5-(a*R1[1,0]+b*R1[1,1]+c*R1[1,2])*k;I[n]=i;n+=1
    return n
_buf={}
def pick(P,c,c0,c1,zmin,m=8,A=None):
    """numbers of the points in the picture; x0,y0,x1,y1,z,distance. A: turn from the cameras' axes to those of P"""
    n=len(P)
    if n not in _buf:_buf[n]=(np.zeros(n,np.int64),np.zeros((n,6)))
    I,X=_buf[n];E=(lambda q:q) if A is None else (lambda q:A@q);T=(lambda R:R) if A is None else (lambda R:R@A.T);k=_pick(P,E(c.eye),T(c.R),E(c0.eye),T(c0.R),E(c1.eye),T(c1.R),c.f,c.w,c.h,m,zmin,I,X);return I[:k],X[:k]
def grain(n,c,c0,c1,lift=1.):
    """the hundreds of thousands of faint stars of the Milky Way, each at its place in space"""
    k=c.w/1920;i,X=pick(n.gp,c,c0,c1,60.,3,G);I=np.zeros((c.h,c.w,3),np.float32);C=(n.gc[i]*np.float32(k*k*lift)).astype(np.float64)
    if BIG:trails(I,X[:,0],X[:,1],X[:,2],X[:,3],C,np.full(len(i),.76),k)
    else:streaks(I,X[:,0],X[:,1],X[:,2],X[:,3],C,np.full(len(i),.54))
    return I
