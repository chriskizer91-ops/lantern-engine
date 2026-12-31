"""P4, the painter. light(T,w) → linear light, frame(T,w) → 8-bit picture. Uses the approved scenes (earth, moon, saturn, make07) as they are, and joins them into one sky.
   python3 draw.py 108.1 960 [name]   one picture → data/parts/P4/"""
import sys,time
from path import *
import earth as EA,moonfast as MO
from numba import njit,prange
C=HERE+'/data/parts/P4';ES=HERE+'/data/earthscene/'
_m={}
def once(k,f):
    if k not in _m:_m[k]=f()
    return _m[k]
# ---------------------------------------------------------------- maps, also in smaller copies, so that a small Earth or Moon does not sparkle
def _mip_earth():
    a=np.load(ES+'tex_3600.npy');o={};h,w,n=a.shape;x=a.astype(np.float32)/65535
    x[...,[0,1,2,4,5,6,7]]**=2
    for q in(2,4,8):y=x.reshape(h//q,q,w//q,q,n).mean((1,3));y[...,[0,1,2,4,5,6,7]]**=.5;o[3600//q]=(y*65535).round().astype(np.uint16)
    np.savez(C+'/earth_mips.npz',**{str(k):v for k,v in o.items()})
class T_:pass
def etex(w):
    if w>=3600:return EA.Tex(w)
    if not os.path.exists(C+'/earth_mips.npz'):_mip_earth()
    t=T_();t.t=np.load(C+'/earth_mips.npz')[str(w)];return t
def _mip_moon():
    for nm in('h','col'):
        a=np.load(ES+f'moon_{nm}.npy',mmap_mode='r');q=2
        while q<=16:
            h,w=a.shape[:2];o=np.empty((h//2,w//2)+a.shape[2:],a.dtype)
            for y in range(0,h//2,256):b=a[2*y:2*min(y+256,h//2)].astype(np.float32);b=b.reshape((b.shape[0]//2,2,w//2,2)+a.shape[2:]).mean((1,3));o[y:y+256]=b.round()
            if nm=='h' or q>=4:np.save(C+f'/moon_{nm}_{q}.npy',o)
            a=o;q*=2
def mmap(nm,q):
    if q==1 or(nm=='col' and q==2):return np.load(ES+f'moon_{nm}.npy',mmap_mode='r')
    f=C+f'/moon_{nm}_{q}.npy'
    if not os.path.exists(f):_mip_moon()
    return np.load(f,mmap_mode='r')
def moontop():
    f=C+'/moon_top.npy'
    if not os.path.exists(f):np.save(f,MO.limits(mmap('h',1)).astype(np.float32))
    return np.load(f)
# ---------------------------------------------------------------- Earth and Moon
def box(x,y,r,w,h,pad=3):
    a,b,c,d=max(0,int(x-r)-pad),min(w,int(x+r)+pad+2),max(0,int(y-r)-pad),min(h,int(y+r)+pad+2);return (a,b,c,d) if a<b and c<d else None
def rays(c,B,s,sx=None):
    x0,x1,y0,y1=B;sx=sx or s;X=((np.arange(x0*sx,x1*sx)+.5)/sx-c.w/2)/c.f;Y=(c.h/2-(np.arange(y0*s,y1*s)+.5)/s)/c.f;X,Y=np.meshgrid(X,Y);d=X[...,None]*c.R[0]+Y[...,None]*c.R[1]+c.R[2];return d/np.linalg.norm(d,axis=-1,keepdims=True)
def dot(eye):
    """true light of a tiny Earth: share of the disc's light, worked out from a small picture once in a while"""
def earth(c,fine=1.):
    """→ box, light, through"""
    x,y,_=c.see(np.zeros((1,3)));D=np.linalg.norm(c.eye);r=c.f*math.tan(math.asin(RE/D));B=box(x[0],y[0],r*6471/6371,c.w,c.h)
    s=int(np.clip(round(3*fine if r>60 else 180*fine/max(r,1)),2,12)) if fine>=1 else max(2,int(3*fine));km=RE/r/s;tw=next((t for t in(450,900,1800,3600) if 40030/t<km*1.25),10800 if fine>=1 and r>95 else 3600)
    d=rays(c,B,s);day,night,city,q=EA.picture(once(('E',tw),lambda:etex(tw)),FIXED.T@c.eye,d@FIXED,kmoon=.007+(.004-.007)*float(ss(88,106,c.T)),kcity=.08+(.04-.08)*float(ss(88,106,c.T)),wind=3.,gold=.4,N=24 if r>40 else 16)
    S=(B[1]-B[0],B[3]-B[2]);g=lambda v:cv2.resize(v,S,interpolation=cv2.INTER_AREA);return B,g(day+night+city),g(q)
def moon(c,fine=1.):
    """→ box, light, cover"""
    v=MP-c.eye;L=np.linalg.norm(v);x,y,z=c.see(MP[None]);a=math.asin((RM+11)/L)
    if z[0]<=0 and a<1.3:return None
    if z[0]<=0 or L<4e4:
        r=c.f*math.tan(min(a,1.5));B=(0,c.w,0,c.h)
        if L>9e3:B=box(x[0],y[0],r*1.03,c.w,c.h)
    else:B=box(x[0],y[0],c.f*math.tan(a),c.w,c.h)
    if B is None:return None
    near=max(L-RM,math.sqrt(max(L*L-RM*RM,0))*.8 if L<3000 else L-RM);r=c.f*math.tan(min(a,1.4));s=int(np.clip(round(3*fine if r>60 else 180*fine/max(r,1)),2,12)) if fine>=1 else max(1,int(3*fine));km=near/c.f/s;q=next((m for m in(16,8,4,2) if .474*m<km*1.1),1)
    # only rows and columns where the Moon can be: test on a coarse grid
    g=8;gx=np.arange(B[0],B[1]+g,g);gy=np.arange(B[2],B[3]+g,g);X,Y=np.meshgrid((gx-c.w/2)/c.f,(c.h/2-gy)/c.f);dd=X[...,None]*c.R[0]+Y[...,None]*c.R[1]+c.R[2];dd/=np.linalg.norm(dd,axis=-1,keepdims=True);k=np.arccos(np.clip(dd@(v/L),-1,1))<a+12/c.f
    if not k.any():return None
    B=(max(B[0],int(gx[k.any(0)].min())-g),min(B[1],int(gx[k.any(0)].max())+g),max(B[2],int(gy[k.any(1)].min())-g),min(B[3],int(gy[k.any(1)].max())+g))
    H_=once(('h',q),lambda:mmap('h',q));K=once(('c',q),lambda:mmap('col',max(q,2)));MF=MV.MF;S=(B[1]-B[0],B[3]-B[2]);sx=s;O=np.zeros((S[1]*s,S[0]*sx,3),np.float32);V_=np.zeros((S[1]*s,S[0]*sx),np.float32)
    for y0 in range(0,S[1],80):
        y1=min(y0+80,S[1]);d=rays(c,(B[0],B[1],B[2]+y0,B[2]+y1),s,sx);I,T,_=MO.render(H_,K,MF@(c.eye-MP),(d@MF.T).reshape(-1,3),MF@unit(SP-MP),MF@unit(-MP),0.,1.4,.474*q,1/255. if K.dtype==np.uint8 else 1/65535.,once('top',moontop));O[y0*s:y1*s]=I.reshape(d.shape);V_[y0*s:y1*s]=(T>0).reshape(d.shape[:2])
    f=lambda v:cv2.resize(v,S,interpolation=cv2.INTER_AREA);return B,f(O),f(V_)
# ---------------------------------------------------------------- the sky
def _stars():
    p,M,col=stars();d=np.linalg.norm(p,axis=1);d[d<1e-9]=1e-9;m=M+5*np.log10(d/10);k=(m<10.5);k[0]=False;return (p[k]/d[k][:,None]).astype(np.float64),10**(-.4*(m[k]+3.1)),col[k],m[k]
@njit(cache=True)
def _add(I,x,y,c,s):
    """points of light, any number; box-filtered little bells"""
    h,w=I.shape[:2];r=max(2,int(4*s+1.5))
    for i in range(len(x)):
        if not(x[i]>-r and x[i]<w+r and y[i]>-r and y[i]<h+r):continue
        a=int(math.floor(x[i]));b=int(math.floor(y[i]));q=s*1.41421356
        for v in range(max(0,b-r),min(h,b+r+1)):
            gy=.5*(math.erf((v+1-y[i])/q)-math.erf((v-y[i])/q))
            for u in range(max(0,a-r),min(w,a+r+1)):
                g=gy*.5*(math.erf((u+1-x[i])/q)-math.erf((u-x[i])/q))
                for j in range(3):I[v,u,j]+=c[i,j]*g
def add(I,x,y,c,s):x=np.atleast_1d(np.asarray(x,float));y=np.atleast_1d(np.asarray(y,float));c=np.atleast_2d(np.asarray(c,float));k=np.isfinite(x)&np.isfinite(y);_add(I,x[k],y[k],c[k],float(s))
@njit(parallel=True,cache=True)
def _zod(d,p0,N,top,n):
    """sunlight on the dust between the planets, from any place p0 (AU from the Sun). the formula of make07.zodiac"""
    o=np.zeros(len(d));r2=p0[0]**2+p0[1]**2+p0[2]**2
    for i in prange(len(d)):
        x,y,z=d[i];b=-(x*p0[0]+y*p0[1]+z*p0[2]);bm=math.sqrt(max(r2-b*b,0.));w0=.004+bm;A=math.asinh(top/w0);du=2./(n-1);s=0.
        for a in range(n):
            u=(-1+du*a)*A;t=b+math.sinh(u)*w0
            if t<=0:continue
            ds=math.cosh(u)*w0*A*du;X=p0[0]+t*x;Y=p0[1]+t*y;Z=p0[2]+t*z;r=math.sqrt(X*X+Y*Y+Z*Z);q=abs(X*N[0]+Y*N[1]+Z*N[2])/r;g=q*q/(2*.189) if q<.189 else q-.189/2;e=min(max((r-2.8)/2.2,0.),1.);e=1-e*e*(3-2*e)
            if e<=0:continue
            co=(X*x+Y*y+Z*z)/r;hg=lambda c,k:(1-k*k)/(1+k*k-2*k*c)**1.5
            s+=max(r,.02)**-1.34*math.exp(-4.14*g**.942)*e*(.665*hg(co,.70)+.33*hg(co,-.2)+.005*hg(co,-.81))/max(r,.02)**2*ds
        o[i]=s
    return o
ECL=np.array([0,-math.sin(math.radians(23.4393)),math.cos(math.radians(23.4393))])
def _N():i,O=np.radians([2.03,77.7]);e2=np.cross(ECL,[1,0,0]);return math.sin(i)*math.sin(O)*np.array([1,0,0])-math.sin(i)*math.cos(O)*e2+math.cos(i)*ECL
def zodiac(c,w=240):
    h=round(w*c.h/c.w);q=camera(dict(eye=c.eye,R=c.R,f=c.f/c.w,fov=c.fov),w,h);p=(c.eye-SP)/KM_AU;return _zod(q.rays().reshape(-1,3),p,_N(),6.+max(0.,np.linalg.norm(p)-9),220).reshape(h,w)
def _z7():c=camera(pose(126.1),960,402);return float(np.percentile(zodiac(c,480),99.5))
UPS=lambda a,w,h:cv2.resize(a.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
PLAN=dict(venus=(.2,[1,.95,.85]),mercury=(5.2,[1,.93,.85]),mars=(5.0,[1,.55,.3]),jupiter=(.4,[1,.9,.75]))
def ramps(T):
    """how the eye opens"""
    k=float(s5(109.5,119.5,T));return dict(ev=2.3+.2*float(ss(88,106,T))+1.8*k,contrast=1.45-.33*k,colour=1.12+.06*k,bloom=.06-.01*k,vignette=.10+.02*k,k=k)
DARK=36.                                                                                       # with nothing bright in the picture the eye opens further: stars come up, and sink again when the Sun arrives
eyeopen=lambda T:float(ss(112.2,114.5,T)*(1-ss(116.9,120.4,T)))
def starlight(I,c,p,quarter,blur):
    """the real stars, as short streaks when they move. their light grows with the lens (f squared), exactly right in 06 and in 07"""
    d,b,col,m=once('stars',_stars);up=float(ss(97.5,107.5,p['T']))
    if up<=0:return
    e=float(ss(107,118,p['T']));gain=10*(p['f']/F7)**2*(1+.164*(1-e));cc=.035;z=d@c.R[2];k=z>math.cos(math.atan(.56*math.hypot(1,.42)/p['f'])+.02)
    dk=eyeopen(p['T'])
    lim=9.+1.5*e;k&=m<lim+.3;b=b[k]*np.clip((lim+.3-m[k])/.6,0,1);b=cc*(1-np.exp(-b/cc)) if e>=1 else b*(1-e)+cc*(1-np.exp(-b/cc))*e;b=b*gain*up;b=b*(1+DARK*dk)/(1+b*dk*DARK/.9);l=col[k]*(b*quarter)[:,None];n=len(blur)
    for q in blur:
        v=d[k]@q.R.T;add(I,q.w/2+v[:,0]/v[:,2]*q.f,q.h/2-v[:,1]/v[:,2]*q.f,l/n,(.335+.10*dk)*q.w/960)
def sunglare(c,k):
    """the Sun as in 07; nearer to it a little larger. k = size of the picture against 1920"""
    x,y,z=c.see(SP[None]);h,w=c.h,c.w
    if z[0]<=0:return np.zeros((h,w,3),np.float32),x[0],y[0]
    big=(np.linalg.norm(P7-SP)/np.linalg.norm(c.eye-SP))**.55
    def gl(X,Y):rr=np.hypot(X-x[0],Y-y[0])/k/big;return 60*np.clip(1.45-rr,0,1)+1.1/(1+(rr/2.6)**2)**1.55+.014/(1+(rr/20)**2)**1.35+.0007/(1+(rr/120)**2)**1.5
    X,Y=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5);o=gl(X,Y).astype(np.float32);B=box(x[0],y[0],22*big*k+4,w,h)
    if B:s=8;X,Y=np.meshgrid((np.arange(B[0]*s,B[1]*s)+.5)/s,(np.arange(B[2]*s,B[3]*s)+.5)/s);o[B[2]:B[3],B[0]:B[1]]=cv2.resize(gl(X,Y).astype(np.float32),(B[1]-B[0],B[3]-B[2]),interpolation=cv2.INTER_AREA)
    return o[...,None]*np.array([1,.93,.80],np.float32),x[0],y[0]
def warmth(c):
    """the Sun's gold light in the lens, before the Sun itself is in the picture: announces it softly, gone when the dust light has taken over"""
    a=float(ss(113.2,115.3,c.T)*(1-ss(115.3,117.9,c.T)))
    if a<=0:return 0.
    x,y,z=c.see(SP[None]);X,Y=np.meshgrid(np.arange(c.w)+.5,np.arange(c.h)+.5);r=np.hypot(X-x[0],Y-y[0])/c.w*960;return (a*.0024/(1+(r/120)**2)**1.4).astype(np.float32)[...,None]*np.array([1,.70,.40],np.float32)
def asteroidlight(c,k):
    import make07 as M7;p,Hm=once('ast',M7.asteroids);rel=p-(c.eye-SP)/KM_AU;dist=np.linalg.norm(rel,axis=1);r=np.linalg.norm(p,axis=1);b=10**(-.4*(Hm+5*np.log10(r*dist)-20.5));b=2.2*(b/(1+b/4))**.55;x,y,z=c.see(rel,far=True);A=np.zeros((c.h,c.w,3),np.float32);ok=z>0;near=b>np.sort(b[ok])[-2500]
    col=b[:,None]*np.array([1,.8,.55]);j=ok&near;add(A,x[j],y[j],col[j],.6*k);j=ok&~near;add(A,x[j],y[j],col[j],2.6*k);return A*.00022*k*k
def farsky(c,p,k,blur):
    """everything beyond: stars, Milky Way, dust light, asteroids, planets (not the Sun's glare)"""
    T=p['T'];h,w=c.h,c.w;I=np.zeros((h,w,3),np.float32);starlight(I,c,p,k*k,blur);a=float(ss(110.5,118,T))
    if a>0:q=camera(p,w//3,h//3);I+=UPS(milkyway(q.rays()),w,h)*(.0009*a*(1+1.5*eyeopen(T)))
    a=float(ss(113.8,120.1,T))
    if a>0:z=UPS(np.log(np.maximum(zodiac(c)/once('z7',_z7),1e-9)),w,h);z=np.exp(z)**(.95+.5*(1-a));z=z/(1+z/.8);I+=z[...,None]*np.array([1,.745,.425],np.float32)*(.0128*a)
    a=float(ss(118.8,120.5,T))
    if a>0:I+=asteroidlight(c,k)*a
    a=float(ss(114.,117.5,T))
    if a>0:
        for n_,(mag,col) in PLAN.items():
            q=(AUPOS[n_]-AUPOS['earth'])*KM_AU;x,y,z=c.see(q[None])
            if z[0]<=0:continue
            m2=mag+5*math.log10(np.linalg.norm(q-c.eye)/np.linalg.norm(q-P7));b=.10*10**(-.4*.55*(m2-1.5))*a*k*k;add(I,x,y,np.array([col])*b*1.3,.36*2*k);add(I,x,y,np.array([col])*b*.5,1.1*2*k)
    return I
E7L=.0603*10*np.array([.36,.62,1.])                                                         # the blue point of 07, light in all at 1920
def smear(layer,cover,c,blur,centre,rad):
    """the layer as the open shutter sees it: moved and scaled as a whole for each neighbouring moment, then averaged. Fades in with the movement, so that nothing turns soft from one picture to the next"""
    ra=c.f*math.tan(math.asin(min(.999,rad/np.linalg.norm(c.eye-centre))));a=c.see(centre[None]);A=[];X=np.array([max(0,a[0][0]-ra),min(c.w,a[0][0]+ra)]);Y=np.array([max(0,a[1][0]-ra),min(c.h,a[1][0]+ra)]);mv=0.
    for q in blur:
        b=q.see(centre[None]);s=q.f*math.tan(math.asin(min(.999,rad/np.linalg.norm(q.eye-centre))))/ra;M=np.array([[s,0,b[0][0]-s*a[0][0]],[0,s,b[1][0]-s*a[1][0]]]);mv=max(mv,2*np.hypot(M[0,0]*X+M[0,2]-X,M[1,1]*Y+M[1,2]-Y).max());M[:,2]+=.5*(s-1);A.append(M.astype(np.float32))      # .5: pixel centres
    w=float(ss(1.9,3.9,mv))
    if w<=0:return layer,cover
    return tuple(v*(1-w)+w*np.mean([cv2.warpAffine(v,M,(c.w,c.h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for M in A],0) for v in(layer,cover))      # what leaves the picture is carried on past its edge
def light(T,w=960,fine=1.,shutter=.5,sub=5):
    """linear light of the moment T"""
    h=round(w*402/960);k=w/1920;p=pose(T);c=camera(p,w,h);u=camera(dict(p,eye=p['home']),w,h);c.T=u.T=T;ts=[T+shutter/24*((j+.5)/sub-.5) for j in range(sub)]
    fast=107<T<120.7;ps=[pose(t) for t in ts] if fast else [p];blur=[camera(q,w,h) for q in ps];ublur=[camera(dict(q,eye=q['home']),w,h) for q in ps]      # u = the same camera, where Earth and Moon are seen from
    if T>121.5:F_,S_=saturn_time(c,p,k,fine);return F_
    I=farsky(c,p,k,blur);g=np.mean([sunglare(q,k)[0] for q in blur],0) if 113.5<T<120.62 else sunglare(c,k)[0];I+=g+warmth(c);D=p['D'];r=c.f*RE/D
    # Earth: a disc while it is one, then a point with the same light
    if r>.35:
        B,e,q=earth(u,fine);tot=e.sum((0,1));E=np.zeros((h,w,3),np.float32);Q=np.ones((h,w),np.float32);E[B[2]:B[3],B[0]:B[1]]=e;Q[B[2]:B[3],B[0]:B[1]]=q
        if r>40 and T<112:E=crisp(E,.25 if T<95 else .35,.5*w/960)
        if fast and r>1:
            E,Q=smear(E,Q,u,ublur,np.zeros(3),RE)
        once(('tot',w),lambda:{}).update({round(T,3):(tot,r)})
        disc=float(ss(.9,2.2,r));I=I*np.where(disc>0,Q,1.)[...,None]*1.+E*disc if disc>=1 else I*(1-disc*(1-Q[...,None]))+E*disc
    else:disc=0.;tot=np.zeros(3)
    if disc<1:
        if r<=.35:e_=once(('small',w),lambda:small(w));tot=e_[0]*(r/e_[1])**2
        lead=float(ss(114.5,115.6,T)*(1-ss(117.4,121.5,T)));fin=E7L*k*k*(1+4.5*lead);t=(tot**2+fin**2*float(ss(112.5,115.5,T)))**.5;x,y,_=u.see(np.zeros((1,3)));add(I,x,y,t*(1-disc),(.36+.12*lead)*2*k);add(I,x,y,t*((.05+.09*lead)*(1-disc)),1.1*2*k)
    if p['L']<2e9:
        m=moon(u,fine) if c.f*RM/p['L']>.35 and T>97 else None;rm=c.f*RM/p['L']
        if m is not None:
            B,e,q=m;M=np.zeros((h,w,3),np.float32);V_=np.zeros((h,w),np.float32);M[B[2]:B[3],B[0]:B[1]]=e;V_[B[2]:B[3],B[0]:B[1]]=q
            if rm>40:M=crisp(M,.35,.5*w/960)
            tm=e.sum((0,1));dm=float(ss(.9,2.2,rm))
            if fast and rm>1:M,V_=smear(M,V_,u,ublur,MP,RM)
            I=I*(1-dm*V_[...,None])+M*dm
        elif T>109:e_=once(('smallm',w),lambda:smallm(w));tm=e_[0]*(rm/e_[1])**2;dm=0.
        if T>109 and dm<1:x,y,_=u.see(MP[None]);add(I,x,y,tm*(1-dm),.36*2*k)
    if T>119.4:
        S_,thr,hid=saturn_light(c,p,k,fine,T);a=float(ss(119.5,120.3,T));I=(I-g)*(1-a+a*thr[...,None])+g*(1-a+a*hid)+S_*a
    return I
def crisp(I,a,s):r=np.sqrt(np.maximum(I,0));return (np.maximum(r+a*(r-cv2.GaussianBlur(r,(0,0),s)),0)**2).astype(np.float32)
homecam=lambda t,w:(lambda p:camera(dict(p,eye=p['home']),w,round(w*402/960)))(pose(t))
def small(w):
    """light of the Earth just before it becomes a point, so that the point can take over"""
    q=lambda t:w*float(at(FL,t))*RE/pose(t)['D'];t=113.;
    while q(t)>1.:t+=1/96
    c=homecam(t,w);c.T=t;_,e,_=earth(c);return e.sum((0,1)),c.f*RE/np.linalg.norm(c.eye)
def smallm(w):
    q=lambda t:w*float(at(FL,t))*RM/pose(t)['L'];t=112.
    while q(t)>1.:t+=1/96
    c=homecam(t,w);c.T=t;_,e,_=moon(c);return e.sum((0,1)),c.f*RM/np.linalg.norm(c.eye-MP)
# ---------------------------------------------------------------- Saturn
def _norm():
    """the two numbers make07 took from its own picture, so that the haze keeps one brightness on the way"""
    import make07 as M7;c=M7.camera(**M7.SHOT,k=.25);E,G=M7._dust(c.rays()@M7.AX.T,M7.AX@c.eye,M7.S0,72);return float(np.percentile(E,99)),float(np.percentile(G,99.5))
def saturn_light(c,p,k,fine,T,times=9):
    """with an open shutter while the rings rush by, sharp as in the still at the end, and slowly from one to the other"""
    w=float(ss(122.9,125.2,T)) if fine>=1 else 1.
    if w<=0 or w>=1:return _saturn(c,p,k,fine,T,times,w<=0)
    a=_saturn(c,p,k,fine,T,times,True);b=_saturn(c,p,k,fine,T,times,False);return a[0]*(1-w)+b[0]*w,a[1]*(1-w)+b[1]*w,a[2]*(1-w)+b[2]*w
def _saturn(c,p,k,fine,T,times,fast):
    """→ light of globe, rings, haze, moons; what passes through; whether the Sun is free"""
    import make07 as M7;h,w=c.h,c.w;sh=.5*(1-float(ss(122.8,125.2,T)));ts=[T+sh/24*((j+.5)/times-.5) for j in range(times)] if fast else [T];o=0;th=0;n=len(ts);e9,g9=once('norm',_norm);hid=0
    for i,t in enumerate(ts):
        q=pose(t);v=camera(dict(q,eye=q['sat']/RS),w,h);jx,jy=((i*4%9+.5)/9-.5,(i+.5)/9-.5) if fast else (0.,0.);v.R=v.R.copy();v.R[2]=v.R[2]+v.R[0]*jx/v.f+v.R[1]*jy/v.f;L=M7.layers(v,1 if fast else max(1,round(3*min(fine,1.5))));tr=L['through'].astype(np.float32)
        if i%3==0:q2=pose(ts[min(i+1,n-1)]);v1=camera(dict(q2,eye=q2['sat']/RS),w,h);v2=camera(dict(q2,eye=q2['sat']/RS),w//3,h//3);E,_=M7._dust(v2.rays()@M7.AX.T,M7.AX@v2.eye,M7.S0,60);E=UPS(np.minimum(E/e9,6.),w,h);G_=cv2.resize(M7._dust(v1.rays(2)@M7.AX.T,M7.AX@v1.eye,M7.S0,0)[1],(w,h),interpolation=cv2.INTER_AREA);G_=np.minimum(G_/g9,6.)
        S_=E[...,None]*np.array([.50,.48,1.],np.float32)*(.0055*.13*float(ss(119.7,121.2,t)))*tr[...,None]+G_[...,None]*np.array([.62,.68,1.],np.float32)*(.004*.17)*tr[...,None]+L['crescent']*.055+L['shine']*.36+L['rings']*np.array([1.04,.985,.86],np.float32)*.062+L['ringshine']*.22
        if i==n//2:x,y,_=c.see(SP[None]);hid=float(tr[int(np.clip(y[0],0,h-1)),int(np.clip(x[0],0,w-1))]);mo=moonlets(v,k,tr)*.25
        o=o+S_/n;th=th+tr/n
    return o+mo,th,hid
def moonlets(v,k,tr):
    import make07 as M7;return M7.moons(v,k,tr)
def _still(w):
    c=camera(pose(126.1),w,round(w*402/960));c.T=126.1;return farsky(c,pose(126.1),w/1920,[c]),sunglare(c,w/1920)[0]
def saturn_time(c,p,k,fine):
    """beside Saturn nothing far away moves any more: the sky is drawn once"""
    I,g=once(('sky7',c.w),lambda:_still(c.w));fin=E7L*k*k;I=I.copy();x,y,_=c.see(np.zeros((1,3)));add(I,x,y,fin,.36*2*k);add(I,x,y,fin*.05,1.1*2*k)
    S_,thr,hid=saturn_light(c,p,k,fine,p['T']);return I*thr[...,None]+g*hid+S_,None
def _probe(T,w=960):
    h=round(w*402/960);c=camera(pose(T),w,h);x,y,_=c.see(np.zeros((1,3)));I=light(T,w)*2**ramps(T)['ev'];a,b=int(x[0]),int(y[0]);return I[b-7:b+8,a-7:a+8].sum((0,1)).round(2)
def early(T):
    """the Moon comes 2.4 s sooner than the path was first planned: the way out from the Earth is a little quicker, the way past the Moon slower. nothing changes before 87.8 s and from 06 (108.1 s) on"""
    return T+2.4*float(ss(87.8,98.6,T)*(1-ss(98.6,108.1,T)))
def frame(T,w=960,fine=1.,grain=None):
    n=round(T*24);T=early(T);q=ramps(T);grain=.0035*q['k'] if grain is None else grain;return film.look(light(T,w,fine),q['ev'],q['contrast'],q['colour'],q['bloom'],q['vignette'],grain,frame=n)
if __name__=='__main__':
    t=time.time();c0=time.process_time();T=float(sys.argv[1]);w=int(sys.argv[2]) if len(sys.argv)>2 else 960;o=frame(T,w);cv2.imwrite(C+'/'+(sys.argv[3] if len(sys.argv)>3 else f't{T:.2f}')+'.png',o[...,::-1]);print(T,round(time.time()-t,1),'s',round(time.process_time()-c0,1),'cpu s')
