"""scenes/earth from any moment of path.py.   light(T,w,ss) → linear light of the Earth (h,w,3).   python3 earth3.py test w ss T T …"""
import sys,os,time;from path import *
os.environ.setdefault('NUMBA_CACHE_DIR',film.HERE+'/data/parts/P3/nb');sys.path.insert(0,film.HERE+'/scenes/earth')
import cv2,earth as EA;from geo import UP,NORTH,EAST
TMP='/tmp/claude-0/s/325160146313/scratchpad/P3';_tx={}
def tex(w):
    if w not in _tx:_tx[w]=EA.Tex(w)
    return _tx[w]
def crisp(I,a=.25,s=.9):r=np.sqrt(np.maximum(I,0));return np.maximum(r+a*(r-cv2.GaussianBlur(r,(0,0),s)),0)**2      # as scenes/earth/finish.py
def cam(T,w,h):
    q=earth_cam(T);p,t=math.radians(q['psi']),math.radians(q['tilt']);up=NORTH*math.cos(p)+EAST*math.sin(p);z=-UP*math.cos(t)+up*math.sin(t);e=UP*(6371+q['h']);return Cam(e,e+z*1e4,up,q['fov'],w,h)
def light(T,w=960,ss=2,strip=67):
    h=round(w*402/960);c=cam(T,w,h);D=np.linalg.norm(c.eye);cz=c.R@(-c.eye/D);a=math.asin(6471/D);km=(D-6371)/c.f/ss;tw=3600 if km>7.5 else 10800
    X=((np.arange(w*ss)+.5)/ss-w/2)/c.f;o=np.zeros((h,w,3),np.float32);C=np.zeros((h,w,3),np.float32)
    for y in range(0,h,strip):
        yb=min(h,y+strip);Y=(h/2-(np.arange(y*ss,yb*ss)+.5)/ss)/c.f;x,yy=np.meshgrid(X,Y);d=np.stack([x,yy,np.ones_like(x)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);m=(d@cz)>math.cos(a);I=np.zeros(m.shape+(3,),np.float32);J=np.zeros_like(I)
        if m.any():day,night,city,q=EA.picture(tex(tw),c.eye,(d[m]@c.R)[None],kmoon=.007,kcity=.08,wind=3.,gold=.4,N=24);I[m]=(day+night)[0];J[m]=city[0]
        o[y:yb]=I.reshape(yb-y,ss,w,ss,3).mean((1,3));C[y:yb]=J.reshape(yb-y,ss,w,ss,3).mean((1,3))
    k=w/960*8000/max(earth_cam(T)['h'],3000.);G_=lambda s_:cv2.GaussianBlur(C,(0,0),max(s_*k,.01)) if s_*k>.25 else C      # cities: a bright heart that falls off, not flat patches with an edge
    return o+.40*C+.42*G_(.8)+.30*G_(1.7)+.08*G_(8)
def shown(I,**k):return film.look(I,2.3,1.45,1.12,**k)
if __name__=='__main__':
    w,ss=int(sys.argv[2]),int(sys.argv[3])
    for T in map(float,sys.argv[4:]):
        t=time.time();c=time.process_time();I=light(T,w,ss);dt=time.time()-t;cv2.imwrite(f'{TMP}/e_{T:05.2f}.png',shown(crisp(I))[...,::-1]);print(T,round(dt,2),'s',round(time.process_time()-c,1),'cpu',flush=True)
