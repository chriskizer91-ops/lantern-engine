"""draws the sparks of dew and the round far lights for one lens position (list from sparks_prep.py)"""
from warp import *
_z=np.load(HERE+'/data/parts/P8/sparks.npz');Q=_z['q'].astype(float);S=_z['s'].astype(float);FARR=_z['far'];MO=_z['m'];_v=_z['v'].copy();STAT=[tuple(s) for s in _z['stat']]
RND=np.random.default_rng(3).random((len(Q),4))
_ST={}
for g in(0,1,2):
    r=[(math.log(s[1]),_v[i]) for i,s in enumerate(STAT) if int(s[0])==g or(g==0 and i==0)];r.sort(key=lambda q:q[0]);A=np.array([q[1] for q in r]);
    for j in range(len(A)):                                                                                             # outside the frame there: take the nearest place that saw it
        o=sorted(range(len(A)),key=lambda i:abs(i-j))
        for i in o[1:]:A[j]=np.where(A[j]<0,np.where(A[i]>=0,A[i],A[j]),A[j])
    _ST[g]=(np.array([q[0] for q in r]),np.maximum(A,0))
def seen(leg,l):
    x,A=_ST[leg];i=int(np.clip(np.searchsorted(x,l)-1,0,len(x)-2));t=np.clip((l-x[i])/(x[i+1]-x[i]),0,1);return A[i]*(1-t)+A[i+1]*t
@njit(cache=True)
def _discs(I,x,y,b,c,rim,cx,cy,soft):
    h,w=I.shape[:2]
    for i in range(len(x)):
        R=b[i];e=soft[i];r=int(R+2.5*e+1.5);X=x[i]-.5;Y=y[i]-.5
        if not(X>-r-1 and X<w+r and Y>-r-1 and Y<h+r):continue
        a=int(np.floor(X));d=int(np.floor(Y));t=0.
        for ps in range(2):
            if ps==1 and t<=0:break
            for v in range(d-r,d+r+2):
                if ps==1 and(v<0 or v>=h):continue
                for u in range(a-r,a+r+2):
                    if ps==1 and(u<0 or u>=w):continue
                    dx=u-X;dy=v-Y;q=math.sqrt(dx*dx+dy*dy)
                    if R<.9:s2=.30+.35*R*R;g=math.exp(-q*q/(2*s2))
                    else:
                        g=min(max((R-q)/e*.5+.5,0.),1.);g=g*g*(3-2*g)
                        if g>0 and rim[i]>0:
                            k=q/R;g*=.86+.42*min(k,1.)**6;m=math.hypot(dx/R+cx[i],-dy/R+cy[i]);k=min(max((1.17-m)/(e/R)*.5+.5,0.),1.);g*=k
                    if g<=0:continue
                    if ps==0:t+=g
                    else:
                        for j in range(3):I[v,u,j]+=c[i,j]*g/t
def draw(I,c,leg,D=None,gain=None,plant=1.,moth=1.):
    """adds the sparks to the picture I. D: how far every spark has moved; gain: brightness of each"""
    h,w=I.shape[:2];P=Q if D is None else Q+D;R=frame_of(c);f=w/2/math.tan(math.radians(c['fov'])/2);q=(P-c['eye'])@R.T;z=q[:,2];k=np.where((z>1)&(np.abs(q[:,0])*f<z*(w/2+90))&(np.abs(q[:,1])*f<z*(h/2+90)))[0];vis=seen(leg,math.log(c['h']))[k]*np.where(MO[k],moth,plant)
    if gain is not None:vis=vis*gain[k]
    k,vis=k[vis>.01],vis[vis>.01];z=z[k];x=w/2+q[k,0]/z*f;y=h/2-q[k,1]/z*f;b=c['ap']*np.abs(z-c['foc'])/z*f/c['foc'];col=S[k]*(f*f/(q[k]**2).sum(1)*vis)[:,None];s=w/1920;fr=FARR[k]>0;soft=np.where(fr,3.2*s+.4,1.)
    _discs(I,x,y,b,col,np.where(fr,1.,0.),(x-w/2)/(w/2)*.62,-(y-h/2)/(w/2)*.62,soft);return I
