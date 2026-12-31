"""the picture of the Earth from anywhere outside the air: real light leaving the ground and clouds + a computed air for this camera + sea glint + the moonlit night + city lights"""
import numpy as np,math,cv2
from numba import njit,prange
from geo import *
import air
LAM=np.array([440.,480,520,560,600,640,680]);RGB=air.to_rgb(LAM)
WB,WG,WR=[np.interp(LAM,[470,550,640],np.eye(3)[i]) for i in range(3)]
_A=None
def tables():
    global _A
    if _A is None:_A=air.build(LAM,haze=.04,alb=.1)
    return _A
class Tex:
    """map channels, 16 bit, value = (v/65535)^2 * 1.6 : 0-2 light leaving at 470 550 640 nm, 3 height (v/65535*17 km), 4-6 whiteness for moonlight at 470 550 640, 7 city lights, 8 open water without cloud (v/65535)"""
    def __init__(s,w=10800):s.t=np.load(D+f'tex_{w}.npy',mmap_mode='r')
@njit(cache=True,fastmath=True)
def look(t,x,y,z,o):
    r=math.sqrt(x*x+y*y+z*z);h,w,n=t.shape;v=(.5-math.asin(min(max(z/r,-1.),1.))/math.pi)*h-.5;u=(math.atan2(y,x)/(2*math.pi)+.5)*w-.5;v=min(max(v,0.),h-1.001);a=int(v);b=int(math.floor(u));p=v-a;q=u-b;b0=b%w;b1=(b+1)%w;w0=(1-q)*(1-p);w1=q*(1-p);w2=(1-q)*p;w3=q*p
    for c in range(n):
        f=(t[a,b0,c]*w0+t[a,b1,c]*w1+t[a+1,b0,c]*w2+t[a+1,b1,c]*w3)/65535.;o[c]=f*17. if c==3 else f if c==8 else f*f*1.6
@njit(cache=True,fastmath=True)
def height(t,x,y,z):
    r=math.sqrt(x*x+y*y+z*z);h,w=t.shape[:2];a=min(max(int((.5-math.asin(min(max(z/r,-1.),1.))/math.pi)*h),0),h-1);b=int((math.atan2(y,x)/(2*math.pi)+.5)*w)%w;return t[a,b,3]/65535.*17.
@njit(parallel=True,cache=True)
def render(t,eye,Dr,sun,moon,A,kmoon,kcity,wind,wb,wg,wr,N,gold):
    """rays (n,3) → light at each wavelength (n,l): day, moonlit night, cities apart; and how much gets through from behind"""
    n=len(Dr);L=len(wb);O=np.zeros((n,3,L),np.float32);Q=np.ones((n,L),np.float32);RE=6371.;m2=.003+.00512*wind
    for i in prange(n):
        d=Dr[i];l=np.empty(L);q=np.empty(L);l2=np.empty(L);q2=np.empty(L);v=np.empty(t.shape[2]);E=np.empty(L);b=eye[0]*d[0]+eye[1]*d[1]+eye[2]*d[2];e2=eye[0]**2+eye[1]**2+eye[2]**2;p2=e2-b*b
        if b>0 or p2>air.TOP**2:continue
        # find the top of the cloud or the ground: first guess on the sphere, then once more at that height. near the edge walk in small steps
        tt=-1.;h=0.
        if p2<(RE-30)**2:
            g=-b-math.sqrt(RE*RE-p2);h=height(t,eye[0]+d[0]*g,eye[1]+d[1]*g,eye[2]+d[2]*g)
            for _ in range(2):g=-b-math.sqrt((RE+h)**2-p2);h=height(t,eye[0]+d[0]*g,eye[1]+d[1]*g,eye[2]+d[2]*g)
            tt=g
        elif p2<(RE+15.)**2:
            g=-b-math.sqrt((RE+15.)**2-p2);e=-b-math.sqrt(RE*RE-p2) if p2<RE*RE else -b+math.sqrt((RE+15.)**2-p2);k=max(12,int((e-g)/12.));s=(e-g)/k
            for j in range(k+1):
                x=eye[0]+d[0]*(g+s*j);y=eye[1]+d[1]*(g+s*j);z=eye[2]+d[2]*(g+s*j);h=height(t,x,y,z)
                if math.sqrt(x*x+y*y+z*z)-RE<=h+.02:tt=g+s*j;break
            if tt<0 and p2<RE*RE:tt=e;h=0.
        rb=RE-60. if tt<=0 else math.sqrt((eye[0]+d[0]*tt)**2+(eye[1]+d[1]*tt)**2+(eye[2]+d[2]*tt)**2)
        g=air.march(eye,d,sun,rb,A,l,q,N)
        for c in range(L):O[i,0,c]=l[c];Q[i,c]=q[c]
        if tt<=0 and g<0:
            air.march(eye,d,moon,rb,A,l2,q2,N);x=eye[0]-d[0]*b;y=eye[1]-d[1]*b;z=eye[2]-d[2]*b;ms=(x*sun[0]+y*sun[1]+z*sun[2])/math.sqrt(p2);km=min(max((.12-ms)/.16,0.),1.);km=kmoon*km*km*(3-2*km)
            for c in range(L):O[i,1,c]=km*l2[c]
            continue
        g=tt if tt>0 else g
        x=eye[0]+d[0]*g;y=eye[1]+d[1]*g;z=eye[2]+d[2]*g;r=math.sqrt(x*x+y*y+z*z);ux,uy,uz=x/r,y/r,z/r;look(t,x,y,z,v);ms=ux*sun[0]+uy*sun[1]+uz*sun[2];mv=-(ux*d[0]+uy*d[1]+uz*d[2])
        if gold>0 and ms<.3:                                                  # a cheat, small: a little more of the low Sun's gold than the satellite saw
            k=gold*math.exp(-((ms-.05)/.09)**2);v[0]*=1-.55*k;v[1]*=1-.16*k;v[2]*=1+.22*k
        for c in range(L):O[i,0,c]+=q[c]*max(v[0]*wb[c]+v[1]*wg[c]+v[2]*wr[c],0.);Q[i,c]=0.
        if v[8]>.02 and ms>.01 and mv>.01:                                   # the Sun on the waves (Cox and Munk)
            hx=sun[0]-d[0];hy=sun[1]-d[1];hz=sun[2]-d[2];k=math.sqrt(hx*hx+hy*hy+hz*hz);cn=(hx*ux+hy*uy+hz*uz)/k;ci=(hx*sun[0]+hy*sun[1]+hz*sun[2])/k;tn=(1-cn*cn)/(cn*cn);pr=math.exp(-tn/m2)/(math.pi*m2*cn**4);F=.02+.98*(1-ci)**5;air.sunT(A[0],RE+.01,ms,E);w=math.pi*F*pr/(4*max(mv,.06))*v[8]*min(1.,ms/.15)
            for c in range(L):O[i,0,c]+=q[c]*w*E[c]
        if ms<.12:
            km=min(max((.12-ms)/.16,0.),1.);km=kmoon*km*km*(3-2*km)                  # the night is lifted, the day is not: slide between
            air.march(eye,d,moon,rb,A,l2,q2,N);mm=max(ux*moon[0]+uy*moon[1]+uz*moon[2],0.);air.sunT(A[0],r,mm,E)
            for c in range(L):O[i,1,c]=km*(l2[c]+q2[c]*(v[4]*wb[c]+v[5]*wg[c]+v[6]*wr[c])*mm*E[c])
            k=min(max((.02-ms)/.14,0.),1.);k=k*k*(3-2*k);dim=math.exp(-1.6*max(0.,(v[5]-.06))/.25)
            for c in range(L):O[i,2,c]=kcity*k*v[7]*dim*q[c]
    return O,Q
CITY=2.5*np.array([1.,.66,.33])                                                            # colour of sodium and warm LED light together, linear
def picture(tex,eye,rays,kmoon=.03,kcity=1.,wind=6.,N=32,gold=0.,chunk=400000):
    """rays (h,w,3) in Earth-fixed axes, eye km. → day, night, city (h,w,3) linear sRGB, and through (h,w)"""
    S=rays.shape[:2];r=rays.reshape(-1,3);A=tables();o=[];q=[]
    for i in range(0,len(r),chunk):
        O,Q=render(tex.t,np.asarray(eye,float),r[i:i+chunk].astype(float),SUN,MOON,A,kmoon,kcity,wind,WB,WG,WR,N,gold);o.append(np.stack([O[:,0]@RGB,(O[:,1]@RGB)*np.array([.84,.95,1.28]),O[:,2].mean(1)[:,None]*CITY],1).astype(np.float32));q.append(Q.mean(1))
    o=np.concatenate(o).reshape(S+(3,3));return o[:,:,0],o[:,:,1],o[:,:,2],np.concatenate(q).reshape(S)
