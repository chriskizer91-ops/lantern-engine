"""the Moon's far north close by (film 98 to 109 s): every ray is walked down to the fine sheets of bakemoon.py and reads the light worked out there. the finer or the coarser sheet by the size of a pixel on the ground, sliding between them, so that nothing sparkles and nothing changes at once.
   units km, sheet axes (rows of AXES: across, ahead, up at the middle of the sheet)"""
import os,math,json,numpy as np
from numba import njit,prange
import bakemoon as BK
C=BK.C;RM=BK.RM;TOP=6.4;_m={}
def data():
    if not _m:
        ex,ey,s=BK.axes_();_m.update(AX=np.stack([ex,ey,BK.EZ]),h=[np.load(C+f'/{n}_h.npy',mmap_mode='r') for n in 'AB'],s=[np.load(C+f'/{n}_s.npy',mmap_mode='r') for n in 'ABCD'],top=np.load(C+'/B_top.npy'),col=np.load(C+'/sheet_col.npy',mmap_mode='r'),ba=np.array(BK.BOX['A']),bb=np.array(BK.BOX['B']))
    return _m
@njit(cache=True,fastmath=True,inline='always')
def ground(X,Y,A,ba,B,bb,la):
    if la:
        u=(X-ba[0])/.079-.5;v=(Y-ba[2])/.079-.5
        if u>=0 and v>=0 and u<A.shape[1]-1.01 and v<A.shape[0]-1.01:
            a=int(v);b=int(u);p=v-a;q=u-b;return ((A[a,b]*(1-q)+A[a,b+1]*q)*(1-p)+(A[a+1,b]*(1-q)+A[a+1,b+1]*q)*p)*.0003052-10,.079
    u=(X-bb[0])/.158-.5;v=(Y-bb[2])/.158-.5
    if u>=0 and v>=0 and u<B.shape[1]-1.01 and v<B.shape[0]-1.01:
        a=int(v);b=int(u);p=v-a;q=u-b;return ((B[a,b]*(1-q)+B[a,b+1]*q)*(1-p)+(B[a+1,b]*(1-q)+B[a+1,b+1]*q)*p)*.0003052-10,.158
    return -9.,2.
@njit(cache=True,fastmath=True,inline='always')
def fetch(S,x0,y0,q,X,Y,o,w):
    u=min(max((X-x0)/q-.5,0.),S.shape[1]-1.01);v=min(max((Y-y0)/q-.5,0.),S.shape[0]-1.01);a=int(v);b=int(u);p=v-a;t=u-b;w0=(1-t)*(1-p)*w;w1=t*(1-p)*w;w2=(1-t)*p*w;w3=t*p*w
    for c in range(3):o[c]+=S[a,b,c]*w0+S[a,b+1,c]*w1+S[a+1,b,c]*w2+S[a+1,b+1,c]*w3
@njit(parallel=True,cache=True,fastmath=True)
def _render(e,R,f,cw,ch,B,s,sy,sun,A,ba,Bh,bb,S0,S1,S2,S3,top,col,least,gain,keep):
    x0,x1,y0,y1=B;w=x1-x0;h=y1-y0;O=np.zeros((h,w,3),np.float32);V=np.zeros((h,w),np.float32);la=least<.5;e2=e[0]**2+e[1]**2+e[2]**2;qt=.158*16;n=s*sy
    for iy in prange(h):
        o=np.empty(3);c=np.empty(3)
        for ix in range(w):
            for j in range(n):
                a=(x0+ix+((j%s)+.5)/s-cw/2)/f;b=(ch/2-(y0+iy+((j//s)+.5)/sy))/f;dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2];k=1/math.sqrt(dx*dx+dy*dy+dz*dz);dx*=k;dy*=k;dz*=k
                m=e[0]*dx+e[1]*dy+e[2]*dz;q=m*m-e2+(RM+TOP)**2
                if q<=0:continue
                q=math.sqrt(q);t=-m-q;end=-m+q;pt=t;hit=-1.
                if t<0:continue
                while t<end:
                    x=e[0]+dx*t;y=e[1]+dy*t;z=e[2]+dz*t;r=math.sqrt(x*x+y*y+z*z);k=2*RM/(r+z);X=x*k;Y=y*k;al=r-RM;i0=int((Y-bb[2])/qt);i1=int((X-bb[0])/qt);tp=top[i0,i1] if i0>=0 and i1>=0 and i0<top.shape[0] and i1<top.shape[1] else -8.
                    if al-tp>.15:
                        v=-(x*dx+y*dy+z*dz)/r;pt=t;t+=min(2.4,(al-tp)/v) if v>1e-6 else 2.4;continue
                    g,q=ground(X,Y,A,ba,Bh,bb,la);g=al-g
                    if g<0:
                        lo,hi=pt,t
                        for _ in range(6):
                            m=.5*(lo+hi);x=e[0]+dx*m;y=e[1]+dy*m;z=e[2]+dz*m;r=math.sqrt(x*x+y*y+z*z);k=2*RM/(r+z);g,q=ground(x*k,y*k,A,ba,Bh,bb,la)
                            if r-RM-g<0:hi=m
                            else:lo=m
                        hit=.5*(lo+hi);break
                    v=-(x*dx+y*dy+z*dz)/r;pt=t;t+=max(q*.55,.95*g/(max(v,0.)+.66*math.sqrt(max(1-v*v,0.))))      # as far as ground no steeper than 33 degrees could not reach up
                if hit<0:continue
                V[iy,ix]+=1.;x=e[0]+dx*hit;y=e[1]+dy*hit;z=e[2]+dz*hit;r=math.sqrt(x*x+y*y+z*z);ux=x/r;uy=y/r;uz=z/r;k=2*RM/(r+z);X=x*k;Y=y*k;mv=max(-(ux*dx+uy*dy+uz*dz),.03)
                fp=hit/f/s*min(1/mv,9.)**.5;lv=max(math.log(max(fp/.079,1.))/.6931,least);ia=X>ba[0]+.2 and X<ba[1]-.2 and Y>ba[2]+.2 and Y<ba[3]-.2;lv=min(max(lv,0. if ia else 1.),2.999);i=int(lv);p=lv-i;o[:]=0.
                for g_ in range(2):
                    wt=p if g_ else 1-p;l=i+g_
                    if wt<=0:continue
                    if l==0:fetch(S0,ba[0],ba[2],.079,X,Y,o,wt)
                    elif l==1:fetch(S1,bb[0],bb[2],.158,X,Y,o,wt)
                    elif l==2:fetch(S2,bb[0],bb[2],.316,X,Y,o,wt)
                    else:fetch(S3,bb[0],bb[2],.632,X,Y,o,wt)
                if o[2]<=0:continue
                gx=(o[0]-32768)/8192;gy=(o[1]-32768)/8192;E=o[2]/40000;a_=X/(2*RM);b_=Y/(2*RM);nx=ux-(1-ux*a_)*gx+ux*b_*gy;ny=uy+uy*a_*gx-(1-uy*b_)*gy;nz=uz+(1+uz)*(a_*gx+b_*gy);k=1/math.sqrt(nx*nx+ny*ny+nz*nz);m0=max((nx*sun[0]+ny*sun[1]+nz*sun[2])*k,0.);mv=max(-(nx*dx+ny*dy+nz*dz)*k,.02)
                ca=-(dx*sun[0]+dy*sun[1]+dz*sun[2]);al=math.degrees(math.acos(min(max(ca,-1.),1.)));l_=min(max(1-.019*al+2.42e-4*al*al-1.46e-6*al**3,0.),1.);ph=math.exp(-al/62.)*.92+.35*math.exp(-al/4.)*.2;v=E*ph*(2*l_/(max(m0,.004)+mv)+(1-l_))
                c[:]=0.;fetch(col,bb[0],bb[2],.316,X,Y,c,1/65535.);yy=.2126*c[0]+.7152*c[1]+.0722*c[2];sk=keep
                c[0]=yy*(1.0450*(1-sk)+sk*c[0]/yy);c[1]=yy*(.9917*(1-sk)+sk*c[1]/yy);c[2]=yy*(.9493*(1-sk)+sk*c[2]/yy)
                for g_ in range(3):O[iy,ix,g_]+=gain*c[g_]*v
            for g_ in range(3):O[iy,ix,g_]/=n
            V[iy,ix]/=n
    return O,V
def render(eye,R,f,cw,ch,B,sun,s=3,sy=3,least=0.,gain=1.4,keep=.3):
    """eye, sun, R in Moon-fixed axes, km from the Moon's middle; → light and cover of the box B"""
    m=data();A=m['AX'];return _render(A@eye,np.ascontiguousarray(R@A.T),float(f),cw,ch,np.array(B),s,sy,A@sun,m['h'][0],m['ba'],m['h'][1],m['bb'],*m['s'],m['top'],m['col'],float(least),gain,keep)
