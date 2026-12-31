"""(a copy of scenes/planets/saturn.py for part P5; only the places of the looks inside a picture element are new) Saturn seen from behind, traced ray by ray. Lengths in Saturn radii (60268 km), light in I/F (1 = a white sheet facing the Sun at Saturn).
   frame: x = towards the Sun along the ring plane, z = Saturn's north pole. layers(cam) returns every kind of light as its own picture"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop');sys.path.insert(0,'/home/user/lantern-engine/one_drop/scenes/planets')
from kit import *
import rings as RG
RS=60268.;POL=54364/60268.;D=DATA+'/planets'
_ra,_de=np.radians([40.589,83.537]);POLE=np.array([math.cos(_de)*math.cos(_ra),math.cos(_de)*math.sin(_ra),math.sin(_de)])
SUN=unit(AUPOS['sun']-AUPOS['saturn']);EX=unit(SUN-(SUN@POLE)*POLE);EY=np.cross(POLE,EX);AX=np.stack([EX,EY,POLE])      # ICRS → Saturn frame: AX @ v
S0=AX@SUN;B0=abs(S0[2])                                                                                       # sine of the Sun's height over the rings
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ringprofile():
    """r (Saturn radii), unlit colour, lit colour, thickness"""
    f=D+'/rings.npz'
    if os.path.exists(f):z=np.load(f);return z['r'],z['U'],z['L'],z['t']
    r,L,U,rat,_=RG.build();l=L.mean(1);t=np.interp(rat,[-2.2,-1.7,-.9,-.6,-.14,.1,.4],[3.6,2.,1.05,.85,.3,.15,.08])
    tc=np.clip(.1*(l/.05)**1.25,0,.6);A=(r>122050);tA=np.where(rat<.15,np.interp(rat,[-1,.15],[.9,.48]),.48+.12*(np.clip(rat,.15,.7)-.15));w=ss(91700,92300,r);t=np.where(A,tA,tc*(1-w)+t*w);cd=(r>117570)&(r<122050);t=np.where(cd,np.clip(.12*(l/.06)**.9,0,.7),t)
    t*=ss(.002,.012,np.maximum(l,U.mean(1)));f_=(r>136800);t=np.where(f_,np.where(np.abs(r-140300)<250,.08,0.),t);t[r<74450]=0
    F0=np.exp(-.5*((r-140220)/70)**2)+.16*np.exp(-.5*((r-140060)/45)**2)+.10*np.exp(-.5*((r-140560)/110)**2)+.09*np.exp(-.5*((r-139820)/120)**2)      # the F ring: a bright core with fainter strands beside it
    U=np.where((r>138500)[:,None],F0[:,None]*np.array([.92,.90,.90]),U);U=U.copy();U[r<74450]=0;U=np.where((f_&(r<138500))[:,None],0,U);np.savez(f,r=r/RS,U=U,L=L,t=t);return r/RS,U,L,t
def cum(a):return np.concatenate([np.zeros((1,)+a.shape[1:]),np.cumsum(a,0)])
HG=lambda c,g:(1-g*g)/(1+g*g-2*g*c)**1.5
@njit(cache=True)
def _box(C,x,w,n):
    """mean of a profile (cumulative table C) over x±w, in samples"""
    a=x-w;b=x+w
    if b<=0 or a>=n:return 0.
    a=max(a,0.);b=min(b,float(n));i=int(a);j=int(b);ca=C[i]+(a-i)*(C[min(i+1,n)]-C[i]);cb=C[j]+(b-j)*(C[min(j+1,n)]-C[j]);return (cb-ca)/(2*w)
@njit(parallel=True,cache=True)
def _shine_globe(la,lo,rr,ph,Lf,Uf,lit,pol):
    """light the rings throw on the globe: la,lo grids; Lf,Uf brightness of the south / north face (nr,3); lit (nr,nph) sunlight reaching the ring"""
    o=np.zeros((len(la),len(lo),3));dp=ph[1]-ph[0]
    for i in prange(len(la)):
        for j in range(len(lo)):
            cl=math.cos(la[i]);x=cl*math.cos(lo[j]);y=cl*math.sin(lo[j]);z=pol*math.sin(la[i]);nx,ny,nz=x,y,z/(pol*pol);k=1/math.sqrt(nx*nx+ny*ny+nz*nz);nx*=k;ny*=k;nz*=k
            for a in range(len(rr)):
                dr=rr[1]-rr[0]
                for b in range(len(ph)):
                    if lit[a,b]<=0:continue
                    dx=rr[a]*math.cos(ph[b])-x;dy=rr[a]*math.sin(ph[b])-y;dz=-z;d2=dx*dx+dy*dy+dz*dz;d=math.sqrt(d2);c=(dx*nx+dy*ny+dz*nz)/d
                    if c<=0:continue
                    e=abs(dz)/d;w=c*e*rr[a]*dr*dp/d2/math.pi*lit[a,b]
                    for q in range(3):o[i,j,q]+=w*(Uf[a,q] if z>0 else Lf[a,q])
    return o
@njit(parallel=True,cache=True)
def _shine_ring(rr,ph,sx,sz,pol,alb):
    """light the sunny side of the globe throws on the north face of the rings"""
    o=np.zeros((len(rr),len(ph)));nl,no=72,144
    for a in prange(len(rr)):
        for b in range(len(ph)):
            X=rr[a]*math.cos(ph[b]);Y=rr[a]*math.sin(ph[b])
            for i in range(nl//2):
                t=(i+.5)*math.pi/nl;ct=math.cos(t);zz=math.sin(t)
                for j in range(no):
                    p=(j+.5)*2*math.pi/no;x=ct*math.cos(p);y=ct*math.sin(p);z=pol*zz;nx,ny,nz=x,y,z/(pol*pol);k=1/math.sqrt(nx*nx+ny*ny+nz*nz);nx*=k;ny*=k;nz*=k;m=nx*sx+nz*sz
                    if m<=0:continue
                    dx,dy,dz=X-x,Y-y,-z;d2=dx*dx+dy*dy+dz*dz;d=math.sqrt(d2);c=(dx*nx+dy*ny+dz*nz)/d
                    if c<=0:continue
                    o[a,b]+=alb*m*c*(z/d)/d2*(ct*pol/k*(math.pi/nl)*(2*math.pi/no))/math.pi
    return o
@njit(cache=True)
def _bil(T,u,v):
    """bilinear, second axis wraps"""
    n,m=T.shape[:2];u=min(max(u,0.),n-1.001);i=int(u);a=u-i;v=v%m;j=int(v);b=v-j;j1=(j+1)%m;return i,a,j,b,j1
@njit(parallel=True,fastmath=False,cache=True)
def _trace(w,h,ss_,f,R,eye,S,pol,r0,dr,n,CU,CT,CL,GS,RSh,rrs,sig,colr,cx,cy,ang,CM):
    """returns crescent, shine on globe, ring light, planetshine on rings, what passes (3 numbers: colour-free), and the haze round the limb"""
    cre=np.zeros((h,w,3),np.float32);shi=np.zeros((h,w,3),np.float32);rin=np.zeros((h,w,3),np.float32);rsh=np.zeros((h,w,3),np.float32);T=np.zeros((h,w),np.float32);s2=ss_*ss_;Bz=abs(S[2]);H=70/60268.
    for iy in prange(h):
        for ix in range(w):
            for k in range(s2):
                vd=0.;b_=.5;kk_=k
                while kk_:vd+=b_*(kk_&1);kk_>>=1;b_*=.5
                px=ix+(k+.5)/s2-cx;py=cy-(iy+vd+.5/s2)      # every look at a height of its own, so that the thin rings are smooth lines
                a=px/f;b=py/f;dx=a*R[0,0]+b*R[1,0]+R[2,0];dy=a*R[0,1]+b*R[1,1]+R[2,1];dz=a*R[0,2]+b*R[1,2]+R[2,2];q=1/math.sqrt(dx*dx+dy*dy+dz*dz);dx*=q;dy*=q;dz*=q
                # globe (stretch z so that it is a ball)
                ez,vz=eye[2]/pol,dz/pol;A=dx*dx+dy*dy+vz*vz;Bb=eye[0]*dx+eye[1]*dy+ez*vz;C=eye[0]**2+eye[1]**2+ez*ez-1;disc=Bb*Bb-A*C;tg=1e30
                if disc>0:
                    tg=(-Bb-math.sqrt(disc))/A
                    if tg<0:tg=1e30
                tr=-eye[2]/dz if dz!=0 else -1.
                rr=0.;thru=1.;ringhit=False
                if tr>0:
                    X=eye[0]+tr*dx;Y=eye[1]+tr*dy;rr=math.sqrt(X*X+Y*Y)
                    ringhit=(tr<tg) and rr<2.36 and rr>1.1
                if ringhit:
                    mu=abs(dz);foot=tr/f/ss_*.5            # half a sub-pixel seen on the ring plane, along the radius
                    rad=abs(dx*X+dy*Y)/rr;fr=foot*math.sqrt((rad/mu)**2+1.);u=(rr-r0)/dr;wf=max(fr/dr,.6)
                    t=_box(CT,u,wf,n);thru=math.exp(-t/mu)
                    # shadow of the globe on the rings: distance of the Sun's line from the globe, soft by the Sun's width
                    sz=S[2]/pol;A2=S[0]*S[0]+S[1]*S[1]+sz*sz;B2=X*S[0]+Y*S[1];ts=-B2/A2;lit=1.
                    if ts>0:
                        qx=X+ts*S[0];qy=Y+ts*S[1];qz=ts*sz;m=math.sqrt(qx*qx+qy*qy+qz*qz);lit=min(max((m-1)/(2*ts*ang)+.5,0.),1.);lit=lit*lit*(3-2*lit)
                    cosph=dx*S[0]+dy*S[1]+dz*S[2]      # 1 = looking straight at the Sun: small grains glow
                    fw=.72+.85*max(cosph,0.)**10
                    ge=0.
                    # transmitted light in our geometry against the one in the photograph
                    mp,mp0=.342,.225;Io=Bz/(mu-Bz+1e-6)*(math.exp(-t/mu)-math.exp(-t/Bz)) if abs(mu-Bz)>1e-4 else t/mu*math.exp(-t/mu);Ip=mp0/(mp-mp0)*(math.exp(-t/mp)-math.exp(-t/mp0));ge=min((Io+.004)/(Ip+.004),1.3)
                    i,aa,j,bb,j1=_bil(RSh,(rr-rrs[0])/(rrs[1]-rrs[0]),(math.atan2(Y,X)/(2*math.pi))*RSh.shape[1]);ps=(RSh[i,j]*(1-bb)+RSh[i,j1]*bb)*(1-aa)+(RSh[i+1,j]*(1-bb)+RSh[i+1,j1]*bb)*aa
                    for c in range(3):
                        rin[iy,ix,c]+=_box(CU[:,c],u,wf,n)*lit*ge*fw/s2;rsh[iy,ix,c]+=_box(CL[:,c],u,wf,n)*ps*colr[c]/s2
                if tg<1e29:
                    X=eye[0]+tg*dx;Y=eye[1]+tg*dy;Z=eye[2]+tg*dz;nx,ny,nz=X,Y,Z/(pol*pol);kk=1/math.sqrt(nx*nx+ny*ny+nz*nz);nx*=kk;ny*=kk;nz*=kk;m0=nx*S[0]+ny*S[1]+nz*S[2];m=-(nx*dx+ny*dy+nz*dz);m=max(m,1e-4)
                    e0=.022*math.log(1+math.exp(min(m0/.022,60.))) if m0>-.5 else 0.
                    sh=1.
                    if S[2]*Z<0 and m0>-.1:
                        ts=-Z/S[2];xx=X+ts*S[0];yy=Y+ts*S[1];r2=math.sqrt(xx*xx+yy*yy);sh=math.exp(-_box(CT,(r2-r0)/dr,max(ts*ang/Bz/dr,12.),n)/Bz)
                    la=math.asin(min(max(Z/pol,-1.),1.));cosph=dx*S[0]+dy*S[1]+dz*S[2]
                    P1=(1-.8**2)/(1+.8**2-2*.8*cosph)**1.5;P=.55*P1+.45*.6
                    i,aa,j,bb,j1=_bil(CM,(la/math.pi+.5)*(CM.shape[0]-1),(math.atan2(Y,X)/(2*math.pi)+1.)*CM.shape[1]);cm=(CM[i,j]*(1-bb)+CM[i,j1]*bb)*(1-aa)+(CM[i+1,j]*(1-bb)+CM[i+1,j1]*bb)*aa
                    hv=.5+.5*math.tanh((la-.42+.10*cm)/.22)      # 0 = the creamy middle, 1 = the blue-grey north
                    ux=(la/math.pi+.5)*(sig.shape[0]-1);li=int(ux);fa=ux-li;li1=min(li+1,sig.shape[0]-1)
                    i,aa,j,bb,j1=_bil(GS,(la/math.pi+.5)*(GS.shape[0]-1),(math.atan2(Y,X)/(2*math.pi))*GS.shape[1])
                    for c in range(3):
                        al=sig[li,c]*(1-fa)+sig[li1,c]*fa
                        tn=(1.06,1.,.84)[c]*(1-hv)+(.97,.975,1.01)[c]*hv      # cream to grey-blue, as in the Cassini pictures
                        v=(.25*P*colr[4+c]*e0/(m+e0)+.75*al*(c==0 and 1.15 or (c==1 and 1. or .8))*e0*(.6+.4*math.sqrt(m)))*sh*math.exp(.17*cm)*tn;cre[iy,ix,c]+=v*thru/s2
                        g=(GS[i,j,c]*(1-bb)+GS[i,j1,c]*bb)*(1-aa)+(GS[i+1,j,c]*(1-bb)+GS[i+1,j1,c]*bb)*aa;shi[iy,ix,c]+=al*g*thru*(.45+.55*m**.5)*math.exp((.20,.225,.26)[c]*cm)/s2
                else:
                    # haze just above the edge
                    tt=-Bb/A
                    if tt>0:
                        X=eye[0]+tt*dx;Y=eye[1]+tt*dy;Z=(ez+tt*vz);m=math.sqrt(X*X+Y*Y+Z*Z);hh=m-1
                        if hh<14*H:
                            m0=(X*S[0]+Y*S[1]+Z*S[2]*pol)/m;tl=6.*math.exp(-hh/H)+.05*math.exp(-hh/(3*H))
                            if m0<0:hg=m*math.sqrt(max(1-m0*m0,0.))-1;sv=math.exp(-4*(2-1/(1-60*m0))*math.exp(-max(hg,-5*H)/H)) if hg>-5*H else 0.
                            else:sv=math.exp(-4*math.exp(-hh/H)/(1+36*m0))
                            cosph=dx*S[0]+dy*S[1]+dz*S[2];P1=(1-.8**2)/(1+.8**2-2*.8*cosph)**1.5;sh=1.
                            if S[2]*Z<0:
                                ts=-Z*pol/S[2];xx=X+ts*S[0];yy=Y+ts*S[1];r2=math.sqrt(xx*xx+yy*yy);sh=math.exp(-_box(CT,(r2-r0)/dr,max(ts*ang/Bz/dr,12.),n)/Bz)
                            for c in range(3):cre[iy,ix,c]+=.25*(.55*P1+.27)*colr[4+c]*(1-math.exp(-tl*(1+.22*(c-1))))*sv*thru*sh/s2
                    T[iy,ix]+=thru/s2
    return cre,shi,rin,rsh,T
def bands():
    """colour of the clouds against latitude (−90…90): real, read off a Cassini picture of the whole globe would be nicer; here smooth known belts"""
    la=np.linspace(-90,90,361);c=np.array([.62,.52,.36])*np.ones((361,3));r=np.random.default_rng(4);w=np.zeros(361)
    for k,a in((9,.05),(4,.035),(2,.02),(1,.012)):n=cv2.GaussianBlur(r.normal(0,1,(1,361)),(0,0),k)[0];w+=a*n/n.std()
    b=np.exp(-(la/9)**2)*.10-np.exp(-((np.abs(la)-14)/5)**2)*.07-np.exp(-((la-78)/8)**2)*.12;c=c*(1+w+b)[:,None];c[:,2]*=1+.35*ss(35,80,la);c[:,0]*=1-.12*ss(40,80,la);return np.clip(c,.05,.95)
def clouds(n=1440,m=2880,seed=11):
    """uneven cloud bands (latitude x longitude), mean 0, about -1..1: belts of unequal width whose brightness wanders along them, drawn out into streaks by the winds, a few swells and small ovals. invented, in the manner of the Cassini pictures"""
    f=D+'/clouds.npy'
    if os.path.exists(f):return np.load(f)
    r=np.random.default_rng(seed);la=np.linspace(-90,90,n)
    def nz(sy,sx):      # noise with this softness in degrees of latitude and longitude, wrapping round
        a=r.normal(0,1,(n,m)).astype(np.float32);fy=np.fft.fftfreq(n,180/n)[:,None];fx=np.fft.rfftfreq(m,360/m)[None];b=np.fft.irfft2(np.fft.rfft2(a)*np.exp(-2*np.pi**2*((fy*sy)**2+(fx*sx)**2)),(n,m));return (b/b.std()).astype(np.float32)
    belt=.55*nz(2.6,400)+.42*nz(1.1,400)+.26*nz(.45,400);o=belt*(1+.38*nz(3.,28))+.34*nz(1.0,22)*(.5+.5*np.tanh(nz(5,40)))+.26*nz(.38,7)*np.clip(.5+.7*nz(4,30),0,1.6)+.10*nz(.22,1.6)
    wy=(.55*nz(3.5,17)+.18*nz(1.2,5))*n/180;wx=2.5*nz(2.,9)*m/360;X,Y=np.meshgrid(np.arange(m,dtype=np.float32),np.arange(n,dtype=np.float32));o=cv2.remap(np.concatenate([o,o[:,:1]],1).astype(np.float32),((X+wx)%m).astype(np.float32),np.clip(Y+wy,0,n-1).astype(np.float32),cv2.INTER_LINEAR)
    for k in range(26):      # small ovals
        a,b,q=r.uniform(-60,62),r.uniform(0,360),r.uniform(.5,1.4);dx=((np.arange(m)*360/m-b+180)%360-180)*math.cos(math.radians(a));o+=(r.choice([-1,1])*r.uniform(.25,.6)*np.exp(-.5*((la-a)/q)**2)[:,None]*np.exp(-.5*(dx/(q*1.9))**2)[None]).astype(np.float32)
    o=np.tanh(o/o.std()*.8);np.save(f,o.astype(np.float32));return o.astype(np.float32)
def light():
    """the soft light between rings and globe (kept on disk)"""
    f=D+'/shine.npz'
    if os.path.exists(f):z=np.load(f);return z['GS'],z['RSh'],z['rr']
    r,U,L,t=ringprofile();rr=np.linspace(1.2,2.34,58);ph=(np.arange(180)+.5)*2*np.pi/180;d=rr[1]-rr[0]
    av=lambda a:np.stack([a[(r>q-d/2)&(r<=q+d/2)].mean(0) for q in rr]);t_=av(t[:,None])[:,0];mu=.45
    lit=np.ones((len(rr),len(ph)));X=rr[:,None]*np.cos(ph);Y=rr[:,None]*np.sin(ph);sz=S0[2]/POL;ts=-(X*S0[0]+Y*S0[1])/(S0[0]**2+S0[1]**2+sz*sz);m=np.sqrt((X+ts*S0[0])**2+(Y+ts*S0[1])**2+(ts*sz)**2);lit[(ts>0)&(m<1)]=0
    refl=(.55*B0/(mu+B0)*(1-np.exp(-t_*(1/mu+1/B0))))[:,None]*np.array([1,.87,.70]);unl=(.55*B0/(mu-B0)*(np.exp(-t_/mu)-np.exp(-t_/B0)))[:,None]*np.array([1,.87,.70])
    la=np.linspace(-90,90,121);lo=np.arange(180)*2*np.pi/180;GS=_shine_globe(np.radians(la),lo,rr,ph,refl,unl,lit,POL)
    rs=np.linspace(1.2,2.36,60);RSh=_shine_ring(rs,np.arange(180)*2*np.pi/180,S0[0],S0[2],POL,.55);np.savez(f,GS=GS,RSh=RSh,rr=rs);return GS,RSh,rs
def layers(cam,ss_=4):
    """cam: kit camera whose eye is in Saturn radii from Saturn's centre, ICRS axes"""
    r,U,L,t=ringprofile();U=U*np.clip(U.mean(1,keepdims=True)/.35,.02,3)**.45*np.exp(-np.clip(t-.9,0,3)*.42)[:,None];GS,RSh,rrs=light();R=cam.R@AX.T;eye=AX@cam.eye;dr=r[1]-r[0]
    o=_trace(cam.w,cam.h,ss_,cam.f,R,eye,S0,POL,r[0]-dr/2,dr,len(r),cum(U),cum(t),cum(L),GS,RSh,rrs,bands(),np.array([1.,.86,.66,0.,1.,.86,.64]),cam.w/2,cam.h/2,.5*696340/(np.linalg.norm(AUPOS['sun']-AUPOS['saturn'])*KM_AU),clouds())
    return dict(zip(('crescent','shine','rings','ringshine','through'),o))
