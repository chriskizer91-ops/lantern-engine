"""the Earth of scenes/earth, same light and same maps, quicker: the air changes slowly across the disc, so away from the edge it is worked out once for each pixel, the ground and the clouds s x s times. near the edge everything is done s x s times, as before.
   picture(tex, eye, c, B, s, …) → light without the cities, the cities apart, what gets through (all at the size of the box B)"""
import numpy as np,math
from numba import njit,prange
import earth as EA,air
from geo import *
@njit(cache=True,fastmath=True,inline='always')
def _at(t,x,y,z):
    r=math.sqrt(x*x+y*y+z*z);h,w=t.shape[:2];v=(.5-math.asin(min(max(z/r,-1.),1.))/math.pi)*h-.5;u=(math.atan2(y,x)/(2*math.pi)+.5)*w-.5;return min(max(v,0.),h-1.001),u
@njit(parallel=True,cache=True)
def _render(t,eye,R,f,cw,ch,B,s,sun,moon,A,kmoon,kcity,wind,wb,wg,wr,N,gold,RGB,nightc):
    x0,x1,y0,y1=B;w=x1-x0;h=y1-y0;L=len(wb);O=np.zeros((h,w,3),np.float32);K=np.zeros((h,w),np.float32);Q=np.ones((h,w),np.float32);RE=6371.;m2=.003+.00512*wind;e2=eye[0]**2+eye[1]**2+eye[2]**2
    lim=(RE*.988)**2
    for iy in prange(h):
        l=np.empty(L);q=np.empty(L);l2=np.empty(L);q2=np.empty(L);v=np.empty(t.shape[2]);E=np.empty(L);d=np.empty(3);acc=np.empty(L);acn=np.empty(L)
        for ix in range(w):
            a=(x0+ix+.5-cw/2)/f;b=(ch/2-(y0+iy+.5))/f;k=1/math.sqrt(a*a+b*b+1)
            for c in range(3):d[c]=(a*R[0,c]+b*R[1,c]+R[2,c])*k
            bb=eye[0]*d[0]+eye[1]*d[1]+eye[2]*d[2];p2=e2-bb*bb;pxr=2.2*math.sqrt(e2)/f
            if bb>0 or math.sqrt(p2)>air.TOP+pxr:continue
            inner=p2<lim;acc[:]=0.;acn[:]=0.;city=0.;thr=0.;ns=s*s;night=False
            if inner:
                g=-bb-math.sqrt((RE+3.)**2-p2);x=eye[0]+d[0]*g;y=eye[1]+d[1]*g;z=eye[2]+d[2]*g;r=math.sqrt(x*x+y*y+z*z);msc=(x*sun[0]+y*sun[1]+z*sun[2])/r
                vv,uu=_at(t,x,y,z);hm=t[int(vv),int(uu)%t.shape[1],3]/65535.*17.;air.march(eye,d,sun,RE+hm,A,l,q,N);night=msc<.13
                if night:air.march(eye,d,moon,RE+hm,A,l2,q2,N)
            for j in range(ns):
                if s>1:
                    a=(x0+ix+((j%s)+.5)/s-cw/2)/f;b=(ch/2-(y0+iy+((j//s)+.5)/s))/f;k=1/math.sqrt(a*a+b*b+1)
                    for c in range(3):d[c]=(a*R[0,c]+b*R[1,c]+R[2,c])*k
                    bb=eye[0]*d[0]+eye[1]*d[1]+eye[2]*d[2];p2=e2-bb*bb
                if p2>air.TOP**2:thr+=1.;continue
                tt=-1.;hh=0.
                if p2<(RE-30)**2:
                    g=-bb-math.sqrt(RE*RE-p2)
                    for _ in range(3):
                        vv,uu=_at(t,eye[0]+d[0]*g,eye[1]+d[1]*g,eye[2]+d[2]*g);hh=t[int(vv+.5),int(math.floor(uu+.5))%t.shape[1],3]/65535.*17.;g=-bb-math.sqrt((RE+hh)**2-p2)
                    tt=g
                elif p2<(RE+15.)**2:
                    g=-bb-math.sqrt((RE+15.)**2-p2);e=-bb-math.sqrt(RE*RE-p2) if p2<RE*RE else -bb+math.sqrt((RE+15.)**2-p2);kk=max(12,int((e-g)/12.));st=(e-g)/kk
                    for i in range(kk+1):
                        x=eye[0]+d[0]*(g+st*i);y=eye[1]+d[1]*(g+st*i);z=eye[2]+d[2]*(g+st*i);hh=EA.height(t,x,y,z)
                        if math.sqrt(x*x+y*y+z*z)-RE<=hh+.02:tt=g+st*i;break
                    if tt<0 and p2<RE*RE:tt=e;hh=0.
                if not inner:
                    rb=RE-60. if tt<=0 else math.sqrt((eye[0]+d[0]*tt)**2+(eye[1]+d[1]*tt)**2+(eye[2]+d[2]*tt)**2);g=air.march(eye,d,sun,rb,A,l,q,N)
                    if tt<=0 and g<0:
                        air.march(eye,d,moon,rb,A,l2,q2,N);x=eye[0]-d[0]*bb;y=eye[1]-d[1]*bb;z=eye[2]-d[2]*bb;ms=(x*sun[0]+y*sun[1]+z*sun[2])/math.sqrt(p2);km=min(max((.12-ms)/.16,0.),1.);km=kmoon*km*km*(3-2*km);u=0.
                        for c in range(L):acc[c]+=l[c];acn[c]+=km*l2[c];u+=q[c]
                        thr+=u/L;continue
                    if tt<=0:tt=g
                g=tt;x=eye[0]+d[0]*g;y=eye[1]+d[1]*g;z=eye[2]+d[2]*g;r=math.sqrt(x*x+y*y+z*z);ux,uy,uz=x/r,y/r,z/r;EA.look(t,x,y,z,v);ms=ux*sun[0]+uy*sun[1]+uz*sun[2];mv=-(ux*d[0]+uy*d[1]+uz*d[2])
                if gold>0 and ms<.3:k=gold*math.exp(-((ms-.05)/.09)**2);v[0]*=1-.55*k;v[1]*=1-.16*k;v[2]*=1+.22*k
                for c in range(L):acc[c]+=l[c]+q[c]*max(v[0]*wb[c]+v[1]*wg[c]+v[2]*wr[c],0.)
                if v[8]>.02 and ms>.01 and mv>.01:
                    hx=sun[0]-d[0];hy=sun[1]-d[1];hz=sun[2]-d[2];k=math.sqrt(hx*hx+hy*hy+hz*hz);cn=(hx*ux+hy*uy+hz*uz)/k;ci=(hx*sun[0]+hy*sun[1]+hz*sun[2])/k;tn=(1-cn*cn)/(cn*cn);pr=math.exp(-tn/m2)/(math.pi*m2*cn**4)
                    if pr>1e-5:
                        F=.02+.98*(1-ci)**5;air.sunT(A[0],RE+.01,ms,E);o=math.pi*F*pr/(4*max(mv,.06))*v[8]*min(1.,ms/.15)
                        for c in range(L):acc[c]+=q[c]*o*E[c]
                if ms<.12:
                    km=min(max((.12-ms)/.16,0.),1.);km=kmoon*km*km*(3-2*km)
                    if not inner:air.march(eye,d,moon,rb,A,l2,q2,N)
                    mm=max(ux*moon[0]+uy*moon[1]+uz*moon[2],0.);air.sunT(A[0],r,mm,E)
                    for c in range(L):acn[c]+=km*(l2[c]+q2[c]*(v[4]*wb[c]+v[5]*wg[c]+v[6]*wr[c])*mm*E[c])
                    if v[7]>0:
                        k=min(max((.02-ms)/.14,0.),1.);k=k*k*(3-2*k);u=0.
                        for c in range(L):u+=q[c]
                        city+=kcity*k*v[7]*math.exp(-1.6*max(0.,(v[5]-.06))/.25)*u/L
            for c in range(3):
                o=0.;u=0.
                for i in range(L):o+=acc[i]*RGB[i,c];u+=acn[i]*RGB[i,c]
                O[iy,ix,c]=(o+u*nightc[c])/ns
            K[iy,ix]=city/ns;Q[iy,ix]=thr/ns
    return O,K,Q
def picture(tex,eye,R,f,cw,ch,B,s,kmoon,kcity,wind=3.,N=24,gold=.4):
    """R: camera axes in Earth-fixed axes (rows right, up, ahead); f pixels; B box x0,x1,y0,y1"""
    return _render(tex.t,np.asarray(eye,float),np.ascontiguousarray(R).astype(float),float(f),cw,ch,np.array(B),int(s),SUN,MOON,EA.tables(),kmoon,kcity,wind,EA.WB,EA.WG,EA.WR,N,gold,EA.RGB,np.array([.84,.95,1.28]))
