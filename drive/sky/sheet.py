"""Small views of a finished sky, as the game's camera would show them, over ground that mirrors: for judging a sky without opening the game.
python3 drive/sky/sheet.py dusk [yaw pitch fov]"""
import json,os,sys
import numpy as np
from PIL import Image
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'out','skies')
def aces(c):
    m1=np.array([[.59719,.35458,.04823],[.07600,.90834,.01566],[.02840,.13383,.83777]],np.float32);m2=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]],np.float32)
    v=c@m1.T;a=v*(v+.0245786)-.000090537;b=v*(.983729*v+.4329510)+.238081;return np.clip((a/b)@m2.T,0,1)
srgb=lambda c:np.where(c<.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def at(o,u,v):
    H,W=o.shape[:2];x=u*W-.5;y=np.clip(v*H-.5,0,H-1.001);i=np.floor(x).astype(int);j=y.astype(int);x=(x-i)[...,None];y=(y-j)[...,None];a=i%W;b=(i+1)%W
    return (o[j,a]*(1-x)+o[j,b]*x)*(1-y)+(o[j+1,a]*(1-x)+o[j+1,b]*x)*y
def view(o,J,yaw=0.,pitch=.05,fov=.8,w=1200,h=540,key=None,sun=True):
    """yaw 0 looks at the sun, + to the right (degrees)"""
    y,x=np.mgrid[0:h,0:w].astype(np.float32);t=np.tan(fov/2);X=(x+.5-w/2)/(h/2)*t;Y=(h/2-y-.5)/(h/2)*t;c,s=np.cos(pitch),np.sin(pitch);f=c-Y*s;up=Y*c+s;n=np.sqrt(f*f+up*up+X*X)
    az=np.arctan2(X,f)+np.radians(yaw)+np.pi;el=np.arcsin(up/n);r=at(o,az/(2*np.pi),np.sqrt(np.abs(el)/(np.pi/2)));A=r[...,3];r=r[...,:3]
    if sun and J.get('soft',1)<.1:
        e=J['sunEl'];d=np.hypot((az-np.pi)*np.cos(el),np.abs(el)-e);r=r+np.array(J['disc'],np.float32)*(A*(1-np.clip((d-.0075)/.0012+.5,0,1)))[...,None]
    F=.02+.98*(1-np.abs(np.sin(el)))**5;r=np.where((el<0)[...,None],r*F[...,None]*.95+.004*r.mean((0,1)),r);L=r@np.array([.2126,.7152,.0722]);q=(X/t/(w/h))**2/4+(Y/t)**2/4;cw=np.exp(-q*5);ex=np.clip((key or J['key'])/np.exp((np.log(np.maximum(L,1e-5))*cw).sum()/cw.sum()),*J.get('expoRange',(.01,99)));return srgb(aces(r*ex))
def save(a,f):Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f,quality=93)
def sheet(o,J,f):
    o=o.astype(np.float32);save(np.concatenate([np.concatenate([view(o,J,y,.10,.8,960,432) for y in r],1) for r in ((0,45),(90,135),(180,-135),(-90,-45))]),f)
def load(n):J=json.load(open(os.path.join(OUT,n+'.json')));return np.fromfile(os.path.join(OUT,n+'.bin'),np.float16).reshape(J['h'],J['w'],4).astype(np.float32),J
if __name__=='__main__':
    n,*q=sys.argv[1:];o,J=load(n);q=[float(x) for x in q]
    if q:save(view(o,J,*q,w=1920,h=864),os.path.join(OUT,n+'-view.jpg'))
    else:sheet(o,J,os.path.join(OUT,n+'.jpg'))
