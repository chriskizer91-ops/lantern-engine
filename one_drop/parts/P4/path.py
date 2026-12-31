"""P4, the way of the camera from the Earth (05) past the Moon (06) to Saturn (07). pose(T) → everything a painter needs.
   One world: km from the middle of the Earth, ICRS axes, all bodies at their true places. Pictures are measured in fractions of the width, so any size works.
   T here is path time. In the film the way from 87.8 to 108.1 s is run a little differently: path time = draw.early(film time). Everywhere else they are the same.
   python3 path.py  prints the numbers and draws the curves"""
import os,sys,math,numpy as np
HERE='/home/user/lantern-engine/one_drop';sys.path[:0]=[p for p in(HERE,HERE+'/scenes/earth',HERE+'/scenes/planets') if p not in sys.path]
os.environ.setdefault('NUMBA_CACHE_DIR',HERE+'/data/parts/P4/nb')
from kit import *
import film,moonview as MV
from scipy.interpolate import PchipInterpolator as Pch
RE,RM,RS=6371.,1737.4,60268.
MP,SP=MV.MP,MV.SP                                          # Moon, Sun
SAT=(AUPOS['saturn']-AUPOS['earth'])*KM_AU
DM=np.linalg.norm(MP);d0=unit(MP);_s=unit(SP);r0=unit(_s-(_s@d0)*d0);n0=unit(np.cross(r0,d0));n0=n0 if n0[2]>0 else -n0      # along to the Moon; square to it: towards the Sun, and north
def ss(a,b,x):x=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return x*x*(3-2*x)
def s5(a,b,x):x=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return x**3*(10-15*x+6*x*x)
# ---------------------------------------------------------------- the three stills
UP0=V['up'];C5=Cam(UP0*22371.,(0,0,0),V['north'],75.)
C6=MV.view(4300,MV.off_for(4300,.45),8,15,(.015,.09),-1)
def _c7():
    import make07 as P7;return P7.camera(**P7.SHOT)
_f=HERE+'/data/parts/P4/c7.npz'
if not os.path.exists(_f):c=_c7();np.savez(_f,eye=c.eye,R=c.R,fov=c.fov)
_z=np.load(_f);E7=_z['eye']*RS;R7=_z['R'];FOV7=float(_z['fov']);P7=SAT+E7                    # camera of 07: km from Saturn, axes
F=lambda fov:.5/math.tan(math.radians(fov)/2)                                               # focal length in widths of the picture
F5,F6,F7=F(75),F(15),F(FOV7)
# ---------------------------------------------------------------- how the camera is turned: where the Earth stands in the picture, and how the light falls on the screen
def _tilt(a,b,f):
    """turning that brings straight ahead to the point (a,b) of the picture (fractions of the width; rows = camera axes)"""
    v=unit([a/f,b/f,1.]);c=v[2];k=np.array([[0,0,v[0]],[0,0,v[1]],[-v[0],-v[1],0]]);return np.eye(3)+k+k@k/(1+c)
def axes(eye,ex,ey,phi,f):
    """camera axes (rows right, up, ahead): the Earth at (ex,ey), the Sun's light coming in along the screen angle phi (0 = from the right, + = from above)"""
    e=unit(-eye);s=unit(SP-eye);x=unit(s-(s@e)*e);y=np.cross(x,e);c,q=math.cos(phi),math.sin(phi);B=np.stack([c*x-q*y,q*x+c*y,e]);return _tilt(ex,ey,f)@B
def read(eye,R,f):
    """the reverse of axes: → ex,ey,phi"""
    e=R@unit(-eye);a,b=e[0]/e[2]*f,e[1]/e[2]*f;B=_tilt(a,b,f).T@R;s=B@unit(SP-eye);return a,b,math.atan2(s[1],s[0])
K5=read(C5.eye,C5.R,F5);K6=read(C6.eye,C6.R,F6);K7=read(P7,R7,F7)
# ---------------------------------------------------------------- time curves, worked out once on a fine clock
T0,T1,DT=85.,127.5,1/240.;TT=np.arange(T0,T1,DT);G=lambda y:(lambda k:np.convolve(np.pad(y,len(k)//2,'edge'),k/k.sum(),'valid'))
def soft(y,s):
    n=int(3.5*s/DT);k=np.exp(-.5*(np.arange(-n,n+1)*DT/s)**2);y2=np.concatenate([y[0]+(np.arange(-n,0))*(y[1]-y[0]),y,y[-1]+(np.arange(1,n+1))*(y[-1]-y[-2])]);return np.convolve(y2,k/k.sum(),'valid')
def knots(p,s=.35):
    """a smooth curve through about these points [(T,value),…]"""
    a=np.array(p,float);q=Pch(a[:,0],a[:,1],extrapolate=True)(np.clip(TT,a[0,0],a[-1,0]));return soft(q,s)
cumint=lambda r:np.concatenate([[0],np.cumsum((r[1:]+r[:-1])/2*DT)])
at=lambda y,T:np.interp(T,TT,y)
RATE5,RATE6,RATE7=(film.stop(s)['rate'] for s in('05_earth','06_moon','07_solar_system'))
DT7=np.linalg.norm(P7)                                                                      # Earth to the camera of 07
# --- 1. away from the Earth: D, the distance to its middle
_r=knots([(85,RATE5),(86.9,RATE5),(90.5,.27),(93.5,.38),(96,.20),(98,.05),(99.5,.004),(128,.0004)],.5);_r=np.where(TT<86.65,RATE5,_r)
i6=int(round((108.1-T0)/DT));_l=cumint(_r);_l=_l-at(_l,86.1);_k=(math.log(DM/22371.)-RATE5*.55-0.0)/at(_l-RATE5*.55,99.6);LD=np.where(TT<86.65,RATE5*(TT-86.1),RATE5*.55+(_l-RATE5*.55)*_k)+math.log(22371.)
# --- 2. past the Moon: b, km behind its middle; its rate is a share of the distance to it. then the leap, one curve g=ln(gone/left) all the way to Saturn
b_near=knots([(98,900),(99.5,1080),(101,1330),(103,1780),(105,2460),(107,3560),(108.1,4300),(109,5080),(110,6350)],.5);b_near=b_near-(at(b_near,108.1)-4300)
km=lambda t,q:(t,math.log(q/(DT7-q)))
_g=[km(108.1,4300),km(109,5150),km(110,7000),km(111,12000),km(112,24500),km(113,52000),km(114,1.22e5),km(114.75,4.3e5),km(115.3,3.4e6),km(115.9,3.6e7),km(116.4,1.55e8),km(117.0,2.95e8),km(117.7,4.75e8),(118.7,.36),(119.0,.80),(119.3,1.40),(119.6,2.3),(119.8,3.2),(119.95,4.3),(120.2,6.5),(121,8.2)]
g=knots(_g,.28)
# --- 3. beside Saturn: lam, Saturn radii still to go along the last straight line; its speed v
_u=unit(E7);_c=-(R7[2]@_u);v7=RATE7*np.linalg.norm(E7)/RS/_c                                # speed straight back that makes the distance to Saturn grow by RATE7
v=knots([(119.3,14.),(119.8,5.4),(120.2,3.0),(120.7,2.0),(121.2,1.53),(122,1.1),(123,.78),(124,.60),(125,.49),(125.6,v7*1.01),(127.5,v7*1.0)],.22)
lam=cumint(v);lam=at(lam,126.1)-lam                                                         # RS
def straight(T):
    """exactly the rule for the last second: distance to Saturn = L * pull, moved along the line of sight. km"""
    L=np.linalg.norm(E7)*film.pull('07_solar_system',max(T,123.));B=E7@R7[2];return -B-math.sqrt(B*B-E7@E7+L*L)
# s = km along R7[2] from the place of 07 (negative = further back): |E7 + R7[2] s| = L, the solution near 0
_s7=np.array([straight(t) for t in TT])/RS
_w=ss(125.0,125.55,TT);lam=lam*(1-_w)+_s7*_w                                                # RS towards home (+) of the place of 07
# --- the Moon stays a little below the Earth: gap between their edges, in radii of the Earth's disc
gap=knots([(97,4.2),(98.6,3.9),(100,3.25),(102,2.05),(104,1.12),(106,.48),(107.3,.25),(108.1,.19),(109,.18),(110,.22),(112,.42),(114,.85),(115,1.2),(116,2.0),(117,3.0),(118,3.4)],.45)
_o6=1843.0085;_g6=(math.degrees(math.atan2(_o6,4300))-math.degrees(math.asin(RM/math.hypot(4300,_o6)))-math.degrees(math.asin(RE/math.hypot(DM+4300,_o6)))+math.degrees(math.atan2(_o6,DM+4300))*-1)/math.degrees(math.asin(RE/math.hypot(DM+4300,_o6)))
gap=gap-(at(gap,108.1)-_g6)
def off(b,gp):
    """km to the side of the Earth-Moon line, so that the edges are gp Earth radii apart"""
    lo=np.full_like(b,1000.);hi=np.full_like(b,1e8)
    for _ in range(70):
        m=(lo+hi)/2;L=np.hypot(b,m);D=np.hypot(DM+b,m);re=np.arcsin(RE/D);q=(np.arctan2(m,b)-np.arctan2(m,DM+b)-np.arcsin(np.minimum(RM/L,1))-re)/re;k=q<gp;lo=np.where(k,m,lo);hi=np.where(k,hi,m)
    return (lo+hi)/2
# after 06 the pair (Earth and Moon) goes by its own clock: rate = share per second by which the way to the Moon grows. Quick off the Moon, a rest with the whole pair, then slowly away
_r6=float((at(np.log(b_near),108.1)-at(np.log(b_near),108.0))/.1)
_rb=knots([(108.1,_r6),(108.8,.40),(109.6,.88),(110.3,1.02),(110.9,.90),(111.6,.60),(112.4,.42),(113.2,.40),(114.2,.56),(115.,.78),(116.,1.02),(117.,1.28),(118.,1.5),(119.,1.7),(121.,1.7)],.25);_rb=np.where(TT<108.1,_r6,_rb)
_lb=cumint(_rb);_lb=_lb-at(_lb,108.1)+math.log(4300.);b=np.exp(np.where(TT<108.1,np.log(np.maximum(b_near,1.)),_lb))
_bs=np.where(b<3e6,b,3e6);OFF=off(_bs,gap);TH=np.degrees(np.arctan2(OFF,DM+_bs))            # angle at the Earth between the camera and the Moon, near the Moon
# --- the lens
_rho=knots([(85,-.055),(87,-.056),(92,-.066),(98,-.063),(102,-.05),(105,-.036),(108.1,-.022),(110,-.02)],.6);_lr=cumint(_rho);size=lambda f,D:2*f*np.tan(np.arcsin(RE/D))
_a,_b=math.log(size(F5,22371*math.exp(RATE5*.55))),math.log(size(F6,np.linalg.norm(C6.eye)));_q=at(_lr,86.65);_k=(_b-_a)/(at(_lr,108.1)-_q);RHO=np.exp(_a+(_lr-_q)*_k)
def _dist():
    w=ss(98.2,99.6,TT);return np.exp(LD)*(1-w)+np.hypot(DM+b,OFF)*w
DIST=_dist();fA=np.where(TT<86.65,F5,RHO/(2*np.tan(np.arcsin(RE/DIST))))
_fr=(at(np.log(fA),108.1)-at(np.log(fA),107.9))/.2
_lf=knots([(108.1,math.log(F6)),(109,math.log(F6)+_fr),(110,math.log(F6)-.08),(111,math.log(F6)-.20),(112,math.log(F6)-.36),(113,math.log(F6)-.55),(114,math.log(F6)-.77),(115,math.log(F6)-.99),(116,math.log(F6)-1.18),(117,math.log(F6)-1.33),(118,math.log(F6)-1.435),(119,math.log(F6)-1.505),(120,math.log(F7)+.008),(120.6,math.log(F7)),(128,math.log(F7))],.3)
_w=ss(107.6,109.4,TT);LF=np.log(fA)*(1-_w)+_lf*_w;_w=ss(119.9,120.6,TT);LF=LF*(1-_w)+math.log(F7)*_w;FL=np.exp(LF)
# --- where the Earth stands, and the turn of the light
def go(a,b,t0,t1,t2,t3,c):return a+(b-a)*s5(t0,t1,TT)+(c-b)*s5(t2,t3,TT)
EX=go(K5[0],K6[0],88,107,109.,120.6,K7[0]);EY=go(K5[1],K6[1],88.5,107.5,109.,120.6,K7[1]);PH=go(K5[2],K6[2],87.5,106.,110.5,120.6,K7[2])
# --- the direction from the Earth: up from the flower → the Moon → Saturn
def ang(v):
    v=unit(v);t=math.degrees(math.acos(min(1,v@d0)));return t,math.degrees(math.atan2(v@r0,v@n0))
A5,A7=ang(UP0),ang(P7)
def direction(T):
    """unit vector from the Earth to the camera"""
    th=float(at(TH,T));k=float(ss(87.4,99.4,T));a=math.radians(8.);p=math.radians(th);m=math.cos(p)*d0+math.sin(p)*(math.cos(a)*n0+math.sin(a)*r0)
    if k<1:c=math.acos(np.clip(m@UP0,-1,1));return (math.sin((1-k)*c)*UP0+math.sin(k*c)*m)/math.sin(c)
    k=float(s5(114.8,120.6,T))
    if k>0:q=unit(P7);c=math.acos(np.clip(m@q,-1,1));return (math.sin((1-k)*c)*m+math.sin(k*c)*q)/math.sin(c)
    return m
_ra,_de=np.radians([40.589,83.537]);POLE=np.array([math.cos(_de)*math.cos(_ra),math.cos(_de)*math.sin(_ra),math.sin(_de)])
def _axes(T,d):
    """camera axes at the moment T, looking home from the direction d. They do not depend on how far away the camera is"""
    if T<86.65:return C5.R
    return R7 if T>120.6 else axes(d*1e6,*(float(at(q,T)) for q in(EX,EY,PH)),float(at(FL,T)))
def _saturn_side(T):
    """km from Saturn"""
    l=float(at(lam,T));m=float(ss(math.log(3.2),math.log(40),math.log(max(l,1e-3))));way=unit(R7[2]*(1-m)+unit(-P7)*m);bump=.11*max(l-.8,0)**1.6/(1+(max(l,0)/6.)**2.2);return E7+RS*(l*way+bump*POLE)
# --- the great leap, drawn from the Sun: where it stands in the picture sets how far the camera is from home. SX = widths of the picture to the right of its place in 07
TS0,TS1=113.,120.62
_vs=knots([(113.,.24),(114.5,.165),(115.3,.140),(116.,.132),(117.,.122),(118.,.098),(119.,.062),(120.,.022),(120.62,0.),(121.,0.)],.18);_vs=np.where(TT>TS1,0,_vs);_sx=cumint(_vs);SX=(at(_sx,TS1)-_sx)
def _leap():
    q=np.append(np.arange(TS0,TS1,1/48),TS1);De=np.linalg.norm(SAT+_saturn_side(TS1));o=[];k=(.985-_sunx(TS1,De))/at(SX,115.3)
    for t in q:
        lo,hi=math.log(4e5),math.log(De);w=_sunx(TS1,De)+k*at(SX,t)
        for _ in range(45):m=(lo+hi)/2;lo,hi=(m,hi) if _sunx(t,math.exp(m))>w else (lo,m)
        o.append((lo+hi)/2)
    o[-1]=math.log(De);return q,np.array(o)
def _sunx(T,D):d=direction(T);v=_axes(T,d)@(SP-d*D);return .5+float(at(FL,T))*v[0]/v[2] if v[2]>0 else 1e9
_ql,_dl=_leap()
def pose(T):
    """→ dict: eye (km from the Earth) for the Sun, planets, dust; home = the place from which Earth and Moon are seen; R (axes), f (focal length in widths), sat (km from Saturn), b, L…
    until 113 s and from 120.6 s eye and home are one place. Between, Earth and Moon are left more slowly than the Sun comes: both lie on one line of sight, so the picture stays whole"""
    T=float(T);f=float(at(FL,T));d=direction(T)
    if T<108.1:D=float(at(DIST,T))
    else:
        B=float(np.exp(at(np.log(b),T)));D=math.hypot(DM+B,float(at(OFF,T))) if B<3e6 else B+DM
    home=d*D
    if T>TS1:rel=_saturn_side(T);eye=SAT+rel;home=eye
    elif T>TS0:eye=d*math.exp(np.interp(T,_ql,_dl));rel=_saturn_side(T) if T>119.2 else eye-SAT
    else:eye=home;rel=eye-SAT
    return dict(T=T,eye=eye,home=home,R=_axes(T,d),f=f,sat=rel,D=np.linalg.norm(home),L=np.linalg.norm(home-MP),S=np.linalg.norm(rel),fov=2*math.degrees(math.atan(.5/f)))
def camera(p,w,h):
    c=Cam.__new__(Cam);c.eye=np.asarray(p['eye'],float);c.R=p['R'];c.w,c.h,c.f,c.fov=w,h,p['f']*w,p['fov'];return c
if __name__=='__main__':
    print('05',K5,'06',K6,'07',K7,'v7',v7,'gap6',_g6)
    for T in list(np.arange(85.6,126.7,1.)):
        p=pose(T);c=camera(p,960,402);s=c.see((SP-c.eye)[None],far=True);c=camera(dict(p,eye=p['home']),960,402);m=c.see((MP-c.eye)[None],far=True);e=c.see((-c.eye)[None],far=True);x=c.see((SAT-c.eye)[None],far=True)
        g_=lambda q:(round(float(q[0][0])),round(float(q[1][0]))) if q[2][0]>0 else None
        lx=(math.degrees(math.asin(min(1,RM/p['L']))));print(f"{T:.1f} D {p['D']:.4g} L {p['L']:.4g} S/RS {p['S']/RS:.4g} fov {p['fov']:.1f} Earth {g_(e)} r {c.f*math.tan(math.asin(RE/p['D'])):.1f} Moon {g_(m)} r {c.f*math.tan(math.radians(min(lx,80))):.1f} Sun {g_(s)}")
