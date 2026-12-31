"""the lie of the land in Honeysuckle Woods. x right, y away from the camera, z up, metres. The flower is at (0,0,1.5).
   used by build.py (Blender) and mist.py (the light in the air), so that both speak of the same place"""
import numpy as np,math
THETA=34.;ALT=8.44                                             # the sun stands this far left of straight ahead, this high (facts.json)
s_=math.radians(THETA);a_=math.radians(ALT);SUN=np.array([-math.sin(s_)*math.cos(a_),math.cos(s_)*math.cos(a_),math.sin(a_)])
FLOWER=np.array([0,0,1.50]);EYE=np.array([.30,-8.7,2.30]);LENS=44.;WIDE=36.;W,H=1920,804;FPX=LENS/WIDE*W;CENTRE=(.478,.515)  # where in the picture the flower sits
def smooth(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
_rng=np.random.default_rng(77);_T=_rng.random((256,256))
def noise(x,y,seed=0):
    x=np.asarray(x,float)+seed*17.31;y=np.asarray(y,float)+seed*9.77;i=np.floor(x).astype(int);j=np.floor(y).astype(int);f=x-i;g=y-j;f=f*f*f*(f*(f*6-15)+10);g=g*g*g*(g*(g*6-15)+10);t=lambda a,b:_T[a%256,b%256]
    return (t(i,j)*(1-f)+t(i+1,j)*f)*(1-g)+(t(i,j+1)*(1-f)+t(i+1,j+1)*f)*g-.5
def fbm(x,y,seed=0,o=5,gain=.5):
    r=0;a=1;k=1
    for q in range(o):r=r+a*noise(x*k,y*k,seed+q);a*=gain;k*=2.03
    return r
SY=np.array([-14,-8,-5,-2.5,0,2.2,5,8.5,13,18,26,40]);SX=np.array([5.6,4.4,3.3,2.35,1.75,1.55,2.05,2.6,2.1,2.9,4.8,8.]);SWI=np.array([.7,.7,.75,.7,.62,.70,.62,.75,.65,.8,.9,1.])
stream=lambda y:np.interp(y,SY,SX)+.16*np.sin(y*1.7)+.07*np.sin(y*4.1+1);half=lambda y:np.interp(y,SY,SWI)*(1+.35*noise(y*1.3,3.3,9))
def water(y):return np.where(np.asarray(y)<6.6,-.36,np.where(np.asarray(y)<14.5,-.17,.02))
def land(x,y,fine=True):
    x=np.asarray(x,float);y=np.asarray(y,float);xs=stream(y);d=x-xs;hw=half(y);w=water(y);e=np.abs(d)-hw
    left=.0+.050*np.maximum(-d-2,0)**1.0+.13*np.maximum(-y-2.2,0)**1.15+.012*np.maximum(y,0)
    right=.18+1.5*(1-np.exp(-np.maximum(d-1.2,0)*.115))+.035*np.maximum(d-9,0)+.05*np.maximum(-y-2.2,0)**1.1+.02*np.maximum(y,0)
    top=np.where(d<0,left,right)+.20*fbm(x*.42,y*.42,1,3)+.09*fbm(x*1.7,y*1.7,4,3)
    bank=smooth(-.05,.75+.22*np.maximum(y-12,0),e+.22*fbm(x*1.1,y*1.1,7,3));bed=w-.20+.05*fbm(x*3,y*3,11,3);low=w+.10*np.clip(e/.35,-2,1)
    z=np.where(e<0,np.maximum(bed,w+.55*np.maximum(e,-1)),low)*(1-bank)+bank*np.maximum(top,w+.08)
    if fine:z=z+.022*fbm(x*6,y*6,15,3)*bank
    return z
def normal(x,y,e=.05):
    gx=(land(x+e,y)-land(x-e,y))/(2*e);gy=(land(x,y+e)-land(x,y-e))/(2*e);n=np.stack([-gx,-gy,np.ones_like(gx)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
mossy=lambda x,y:smooth(-.12,.16,fbm(x*.62,y*.62,21,4,.6)+.10*smooth(2.2,.6,np.abs(x-stream(y))-half(y)))
# ------------------------------------------------------------------ the camera
def look():
    """R rows: right, up, ahead; so that the flower lands on CENTRE"""
    z=FLOWER-EYE;z/=np.linalg.norm(z)
    for _ in range(3):
        x=np.cross(z,[0,0,1.]);x/=np.linalg.norm(x);u=np.cross(x,z);q=np.array([(CENTRE[0]-.5)*W/FPX,(.5-CENTRE[1])*H/FPX,1.]);q/=np.linalg.norm(q);t=(FLOWER-EYE)/np.linalg.norm(FLOWER-EYE);z=z+(t-(q[0]*x+q[1]*u+q[2]*z));z/=np.linalg.norm(z)
    x=np.cross(z,[0,0,1.]);x/=np.linalg.norm(x);return np.stack([x,np.cross(x,z),z])
def see(P,R=None):
    R=look() if R is None else R;q=(np.asarray(P,float)-EYE)@R.T;return W/2+q[...,0]/q[...,2]*FPX,H/2-q[...,1]/q[...,2]*FPX,q[...,2]
if __name__=='__main__':
    print('sun',SUN,'pitch',math.degrees(math.asin(look()[2,2])),'flower',see(FLOWER),'ground at eye',land(EYE[0],EYE[1]))
    for n,p in dict(trunk_left=(-2.4,.2,1.5),trunk_right=(-.73,.2,1.5),base=(-1.55,-.7,0.)).items():print(n,see(np.array(p)))
    for y in(-5,-3,0,3,6,10,14,20):
        r=look();print(y,'stream',see(np.array([float(stream(y)),y,float(water(y))])),'top z',EYE[2]+(y-EYE[1])*math.tan(math.asin(r[2,2])+math.atan(H/2/FPX)),'bottom z',EYE[2]+(y-EYE[1])*math.tan(math.asin(r[2,2])-math.atan(H/2/FPX)),'land left',float(land(-2.,y)),'x range',(y-EYE[1])*W/2/FPX)
