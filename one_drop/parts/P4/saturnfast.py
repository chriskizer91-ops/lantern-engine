"""Saturn as in scenes/planets/saturn.py, for an open shutter: nine looks at each pixel, each at its own moment and its own place inside the pixel (a 3 x 3 grid). While the camera moves, a look at the rings takes the mean of all the ring it sweeps over in its ninth of the time, so the grooves run together smoothly, without combs or moire. When the movement ends the nine looks are the sharp still"""
import sys;sys.path[:0]=[p for p in('/home/user/lantern-engine/one_drop','/home/user/lantern-engine/one_drop/scenes/planets') if p not in sys.path]
import saturn as SA,numpy as np,math
from saturn import _box,_bil,cum,ringprofile,light,bands,clouds,S0,POL,AX,KM_AU,AUPOS
from numba import njit,prange
@njit(cache=True)
def _rad(eye,R,a,b):
    """where this look meets the ring plane: distance from the middle, or -1"""
    dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2]
    if dz==0:return -1.
    t=-eye[2]/dz
    if t<=0:return -1.
    return math.sqrt((eye[0]+t*dx)**2+(eye[1]+t*dy)**2)
@njit(cache=True)
def _tri(C,CC,x,a,n):
    """mean of a profile round x, weighted like a tent as wide in effect as the box x±a: no hard ends, so fine grooves cannot beat against the pixels. C, CC: the profile added up once and twice"""
    w=a*1.41421356
    if w<1.2:return _box(C,x,a,n)
    o=0.
    for k in range(3):
        p=x+(k-1)*w;f=1. if k!=1 else -2.
        if p<=0:continue
        if p>=n:o+=f*(CC[n]+(p-n)*C[n]);continue
        i=int(p);q=p-i;o+=f*(CC[i]+C[i]*q+.5*(C[i+1]-C[i])*q*q)
    return o/(w*w)
@njit(cache=True)
def _shr(eye,R,f,px,py,pol,S):
    """a look at the globe: how far from the middle the sunlight that lights this place went through the rings, or -1 beside the globe"""
    a=px/f;b=py/f;dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2];q=1/math.sqrt(dx*dx+dy*dy+dz*dz);dx*=q;dy*=q;dz*=q;ez,vz=eye[2]/pol,dz/pol;A=dx*dx+dy*dy+vz*vz;B=eye[0]*dx+eye[1]*dy+ez*vz;C=eye[0]**2+eye[1]**2+ez*ez-1;d=B*B-A*C
    if d<=0:return -1.
    t=(-B-math.sqrt(d))/A;Z=eye[2]+t*dz;ts=-Z/S[2];return math.sqrt((eye[0]+t*dx+ts*S[0])**2+(eye[1]+t*dy+ts*S[1])**2)
@njit(parallel=True,cache=True)
def _trace(w,h,F,RR,EE,J,ns,wide,S,pol,r0,dr,n,CU,CT,CL,DU,DT,DL,GS,RSh,rrs,sig,colr,cx,cy,ang,CM):
    """F,RR,EE: lens, axes, place for start, middle and end of each look (looks,3,…); J places in the pixel"""
    cre=np.zeros((h,w,3),np.float32);shi=np.zeros((h,w,3),np.float32);rin=np.zeros((h,w,3),np.float32);rsh=np.zeros((h,w,3),np.float32);T=np.zeros((h,w),np.float32);s2=len(J);Bz=abs(S[2]);H=70/60268.
    for iy in prange(h):
        for ix in range(w):
            for k in range(s2):
                f=F[k,1];R=RR[k,1];eye=EE[k,1];px=ix+.5+J[k,0]-cx;py=cy-(iy+.5+J[k,1])
                a=px/f;b=py/f;dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2];q=1/math.sqrt(dx*dx+dy*dy+dz*dz);dx*=q;dy*=q;dz*=q
                ez,vz=eye[2]/pol,dz/pol;A=dx*dx+dy*dy+vz*vz;Bb=eye[0]*dx+eye[1]*dy+ez*vz;C=eye[0]**2+eye[1]**2+ez*ez-1;disc=Bb*Bb-A*C;tg=1e30
                if disc>0:
                    tg=(-Bb-math.sqrt(disc))/A
                    if tg<0:tg=1e30
                tr=-eye[2]/dz if dz!=0 else -1.
                rr=0.;thru=1.;ringhit=False
                if tr>0:
                    X=eye[0]+tr*dx;Y=eye[1]+tr*dy;rr=math.sqrt(X*X+Y*Y)
                    ringhit=(tr<tg) and rr<2.40 and rr>1.1
                if ringhit:
                    mu=abs(dz);foot=tr/f/ns*.5*wide
                    rad=abs(dx*X+dy*Y)/rr;fr=foot*math.sqrt((rad/mu)**2+1.);r1=_rad(EE[k,0],RR[k,0],px/F[k,0],py/F[k,0]);r2=_rad(EE[k,2],RR[k,2],px/F[k,2],py/F[k,2]);rc=rr
                    if r1>0 and r2>0:
                        rc=.5*(r1+r2) if abs(r1-r2)>.2*fr else rr;fr=math.sqrt(fr*fr+(1.05*(r1-r2))**2)
                    u=(rc-r0)/dr;wf=max(fr/dr,.6);t=_tri(CT,DT,u,wf,n);thru=math.exp(-t/mu)
                    sz=S[2]/pol;A2=S[0]*S[0]+S[1]*S[1]+sz*sz;B2=X*S[0]+Y*S[1];ts=-B2/A2;lit=1.
                    if ts>0:
                        qx=X+ts*S[0];qy=Y+ts*S[1];qz=ts*sz;m=math.sqrt(qx*qx+qy*qy+qz*qz);lit=min(max((m-1)/(2*ts*ang)+.5,0.),1.);lit=lit*lit*(3-2*lit)
                    cosph=dx*S[0]+dy*S[1]+dz*S[2];fw=.72+.85*max(cosph,0.)**10
                    mp,mp0=.342,.225;Io=Bz/(mu-Bz+1e-6)*(math.exp(-t/mu)-math.exp(-t/Bz)) if abs(mu-Bz)>1e-4 else t/mu*math.exp(-t/mu);Ip=mp0/(mp-mp0)*(math.exp(-t/mp)-math.exp(-t/mp0));ge=min((Io+.004)/(Ip+.004),1.3)
                    i,aa,j,bb,j1=_bil(RSh,(rr-rrs[0])/(rrs[1]-rrs[0]),(math.atan2(Y,X)/(2*math.pi))*RSh.shape[1]);ps=(RSh[i,j]*(1-bb)+RSh[i,j1]*bb)*(1-aa)+(RSh[i+1,j]*(1-bb)+RSh[i+1,j1]*bb)*aa
                    for c in range(3):
                        rin[iy,ix,c]+=_tri(CU[:,c],DU[:,c],u,wf,n)*lit*ge*fw/s2;rsh[iy,ix,c]+=_tri(CL[:,c],DL[:,c],u,wf,n)*ps*colr[c]/s2
                if tg<1e29:
                    X=eye[0]+tg*dx;Y=eye[1]+tg*dy;Z=eye[2]+tg*dz;nx,ny,nz=X,Y,Z/(pol*pol);kk=1/math.sqrt(nx*nx+ny*ny+nz*nz);nx*=kk;ny*=kk;nz*=kk;m0=nx*S[0]+ny*S[1]+nz*S[2];m=-(nx*dx+ny*dy+nz*dz);m=max(m,1e-4)
                    e0=.022*math.log(1+math.exp(min(m0/.022,60.))) if m0>-.5 else 0.
                    sh=1.
                    if S[2]*Z<0 and m0>-.1:
                        ts=-Z/S[2];xx=X+ts*S[0];yy=Y+ts*S[1];r2=math.sqrt(xx*xx+yy*yy);g=.6/ns;ra=_shr(eye,R,f,px+g,py,pol,S);rb=_shr(eye,R,f,px-g,py,pol,S);re=_shr(eye,R,f,px,py+g,pol,S);rf=_shr(eye,R,f,px,py-g,pol,S);u=max(abs(ra-r2) if ra>0 else 0.,abs(rb-r2) if rb>0 else 0.)+max(abs(re-r2) if re>0 else 0.,abs(rf-r2) if rf>0 else 0.)
                        if min(ra,rb,re,rf)<0:u=max(u,.03)      # at the very edge a look takes in a long stretch of the globe
                        sh=math.exp(-_box(CT,(r2-r0)/dr,max(max(ts*ang/Bz,min(u,.25))/dr,12.),n)/Bz)
                    la=math.asin(min(max(Z/pol,-1.),1.));cosph=dx*S[0]+dy*S[1]+dz*S[2]
                    P1=(1-.8**2)/(1+.8**2-2*.8*cosph)**1.5;P=.55*P1+.45*.6
                    i,aa,j,bb,j1=_bil(CM,(la/math.pi+.5)*(CM.shape[0]-1),(math.atan2(Y,X)/(2*math.pi)+1.)*CM.shape[1]);cm=(CM[i,j]*(1-bb)+CM[i,j1]*bb)*(1-aa)+(CM[i+1,j]*(1-bb)+CM[i+1,j1]*bb)*aa
                    hv=.5+.5*math.tanh((la-.42+.10*cm)/.22)
                    ux=(la/math.pi+.5)*(sig.shape[0]-1);li=int(ux);fa=ux-li;li1=min(li+1,sig.shape[0]-1)
                    i,aa,j,bb,j1=_bil(GS,(la/math.pi+.5)*(GS.shape[0]-1),(math.atan2(Y,X)/(2*math.pi))*GS.shape[1])
                    for c in range(3):
                        al=sig[li,c]*(1-fa)+sig[li1,c]*fa
                        tn=(1.06,1.,.84)[c]*(1-hv)+(.97,.975,1.01)[c]*hv
                        v=(.25*P*colr[4+c]*e0/(m+e0)+.75*al*(c==0 and 1.15 or (c==1 and 1. or .8))*e0*(.6+.4*math.sqrt(m)))*sh*math.exp(.17*cm)*tn;cre[iy,ix,c]+=v*thru/s2
                        g=(GS[i,j,c]*(1-bb)+GS[i,j1,c]*bb)*(1-aa)+(GS[i+1,j,c]*(1-bb)+GS[i+1,j1,c]*bb)*aa;shi[iy,ix,c]+=al*g*thru*(.45+.55*m**.5)*math.exp((.20,.225,.26)[c]*cm)/s2
                else:
                    tt=-Bb/A
                    if tt>0:
                        X=eye[0]+tt*dx;Y=eye[1]+tt*dy;Z=(ez+tt*vz);m=math.sqrt(X*X+Y*Y+Z*Z);hh=m-1
                        if hh<14*H:
                            m0=(X*S[0]+Y*S[1]+Z*S[2]*pol)/m;tl=6.*math.exp(-hh/H)+.05*math.exp(-hh/(3*H))
                            if m0<0:hg=m*math.sqrt(max(1-m0*m0,0.))-1;sv=math.exp(-4*(2-1/(1-60*m0))*math.exp(-max(hg,-5*H)/H)) if hg>-5*H else 0.
                            else:sv=math.exp(-4*math.exp(-hh/H)/(1+36*m0))
                            cosph=dx*S[0]+dy*S[1]+dz*S[2];P1=(1-.8**2)/(1+.8**2-2*.8*cosph)**1.5;sh=1.
                            if S[2]*Z<0:
                                ts=-Z*pol/S[2];xx=X+ts*S[0];yy=Y+ts*S[1];r2=math.sqrt(xx*xx+yy*yy);sh=math.exp(-_box(CT,(r2-r0)/dr,max(ts*ang/Bz/dr,260.),n)/Bz)
                            for c in range(3):cre[iy,ix,c]+=.25*(.55*P1+.27)*colr[4+c]*(1-math.exp(-tl*(1+.22*(c-1))))*sv*thru*sh/s2
                    T[iy,ix]+=thru/s2
    return cre,shi,rin,rsh,T
def twice(c):return np.concatenate([np.zeros((1,)+c.shape[1:]),np.cumsum((c[1:]+c[:-1])/2,0)])
_P=None
def tables():
    global _P
    if _P is None:r,U,L,t=ringprofile();U=U*np.clip(U.mean(1,keepdims=True)/.35,.02,3)**.45*np.exp(-np.clip(t-.9,0,3)*.42)[:,None];GS,RSh,rrs=light();dr=r[1]-r[0];_P=(S0,POL,r[0]-dr/2,dr,len(r),cum(U),cum(t),cum(L),twice(cum(U)),twice(cum(t)),twice(cum(L)),GS,RSh,rrs,bands(),np.array([1.,.86,.66,0.,1.,.86,.64]));tables.cl=clouds()
    return _P
def layers(cams,ns=3,wide=1.25):
    """cams: for each of the ns*ns looks three kit cameras (start, middle, end of its share of the time), eyes in Saturn radii. wide: how much ring one look takes in, 1 = its share of the pixel"""
    F=np.array([[c.f for c in q] for q in cams]);RR=np.array([[c.R@AX.T for c in q] for q in cams]);EE=np.array([[AX@c.eye for c in q] for q in cams]);n=ns*ns;o=[(i*4+(2 if n==9 else 0))%n for i in range(n)] if n>1 else [0];J=np.array([[((q%ns)+.5)/ns-.5,((q//ns)+.5)/ns-.5] for q in o]);c=cams[0][1]
    P=tables();o=_trace(c.w,c.h,F,RR,EE,J,ns,wide,*P,c.w/2,c.h/2,.5*696340/(np.linalg.norm(AUPOS['sun']-AUPOS['saturn'])*KM_AU),tables.cl);return dict(zip(('crescent','shine','rings','ringshine','through'),o))
