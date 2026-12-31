"""the Milky Way laid flat, seen from its south side (the Sun at +X, rotation anticlockwise): real arm positions, real detail from other galaxies.
   → data/galaxies/mw_maps.npy (3600,3600,4) blue light, dust, pink gas, arm-ness. 10 pc per pixel, row = +Y (towards l=90)"""
import sys,numpy as np,cv2
from strips import curve,DD,P
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
N=3600;PX=.010;R0=8.15
# (galactic azimuth β from the Sun line, positive the way the Galaxy turns; radius kpc). near the Sun: Reid et al. 2019 (their pitch angles and kinks); far side: carried on with the same winding, OSC arm at 15 kpc
ARMS={'sct':[(100,3.75),(60,4.25),(23,4.91),(0,5.43),(-40,6.45),(-90,7.8),(-135,9.3),(-180,11.2),(-225,13.6),(-262,15.2),(-300,16.6)],
 'sgr':[(205,4.5),(180,4.75),(150,5.2),(97,5.9),(60,5.97),(24,6.04),(0,6.87),(-15,7.4),(-45,8.4),(-90,10.1),(-135,12.2),(-180,14.4),(-215,16.)],
 'per':[(275,4.4),(240,4.9),(200,5.7),(150,6.6),(115,7.26),(75,8.12),(40,8.87),(0,10.07),(-23,10.83),(-60,12.1),(-100,13.6),(-140,15.3)],
 'out':[(385,4.3),(360,4.6),(330,4.75),(302,5.05),(270,5.6),(230,6.5),(180,7.9),(150,8.75),(110,9.75),(71,10.5),(18,12.24),(-16,12.6),(-50,13.6),(-95,15.6),(-120,16.8)],
 'loc':[(75,6.7),(34,7.56),(9,8.26),(-8,8.77),(-30,9.6)]}
WID=dict(sct=1.,sgr=1.,per=1.05,out=1.1,loc=.55)
# which real arm lies on which stretch: (strip, from kpc, to kpc, size factor)
A={'sct':[('N1566a',.3,13.5,1.0),('N4254a',1.,14.,1.15),('N1672b',2.,16.,1.1),('N1300a',12.,25.,1.0),('N1566b',5.,20.,1.1)],
 'sgr':[('N4254b',1.,13.,1.05),('N1566b',1.0,19.,1.1),('N1672a',5.,13.5,1.1),('N1300b',12.,23.,1.),('N4254a',1.,14.,1.2)],
 'per':[('N628b',1.,10.,1.25),('N1300a',.5,9.,1.0),('N1566a',1.5,16.,1.12),('N4535a',.5,9.,1.3),('N1300b',10.,22.,1.),('N4254b',1.,13.,1.2)],
 'out':[('N628a',.5,9.5,1.25),('N4535b',.5,10.5,1.2),('N1300b',.5,9.5,1.1),('N4254a',2.,14.,1.3),('N1566b',6.,20.,1.15),('N1672b',4.,17.,1.1),('N1566a',4.,16.,1.1)],
 'loc':[('N4254b',0.,14.,1.05)]}
B={'sct':[('N4254b',0.,13.,1.2),('N1566b',0.,19.,1.1),('N4254a',0.,14.,1.2),('N1566a',0.,16.,1.1)],
 'sgr':[('N1566a',0.,16.,1.),('N4254a',0.,14.,1.2),('N1566b',0.,20.,1.1),('N4254b',0.,13.,1.3)],
 'per':[('N4254a',0.,14.,1.1),('N1566b',0.,20.,1.),('N4254b',0.,13.,1.3),('N1566a',0.,16.,1.2)],
 'out':[('N1566b',0.,20.,1.),('N1566a',0.,16.,1.),('N4254b',0.,13.,1.2),('N1566b',0.,20.,1.2),('N4254a',0.,14.,1.4)],
 'loc':[('N1566a',2.,16.,.8)]}
C={'sct':[('M101a',1.,30.,1.),('M101c',1.,23.,1.1),('M101b',0.,20.,1.)],'sgr':[('M101d',0.,19.,1.),('M101b',1.,23.,1.),('M101a',0.,30.,1.)],'per':[('M101c',0.,24.,1.),('M101a',1.,30.,1.1),('M101d',0.,19.,1.)],'out':[('M101b',0.,23.,1.),('M101d',0.,19.,1.1),('M101c',0.,24.,1.),('M101a',0.,30.,1.)],'loc':[('M101b',3.,20.,.9)]}
rng=np.random.default_rng(11)
def noise(s,seed,n=N):
    """smooth noise, size s pixels"""
    k=max(1,int(s/4));m=n//k+8;a=np.random.default_rng(seed).normal(0,1,(m,m)).astype(np.float32);a=cv2.GaussianBlur(a,(0,0),s/k/2);a/=a.std();return cv2.resize(a,(m*k,m*k),interpolation=cv2.INTER_CUBIC)[2*k:2*k+n,2*k:2*k+n]
def pyr(a,L):
    o=[]
    a=a[...,0] if a.ndim==3 and a.shape[2]==1 else a
    for i in range(L):b=cv2.pyrDown(a);o.append(a-cv2.pyrUp(b,dstsize=(a.shape[1],a.shape[0])));a=b
    return o+[a]
def fill(a,v):
    """carry the picture on softly past its edge, so that the edge itself leaves no mark"""
    A=[a*v];Vv=[v.astype(np.float32)]
    for i in range(9):A.append(cv2.pyrDown(A[-1]));Vv.append(cv2.pyrDown(Vv[-1]))
    o=A[-1]/np.maximum(Vv[-1],1e-4)
    for i in range(8,-1,-1):o=cv2.pyrUp(o,dstsize=(A[i].shape[1],A[i].shape[0]));k=np.clip(Vv[i]*1.0,0,1);o=np.where(k>1e-3,A[i]+(1-k)*o,o)
    return np.where(v>.5,a,o).astype(np.float32)
class Blend:
    def __init__(s,L=8,ch=3):s.L=L;s.n=None;s.d=None
    def add(s,img,w):
        gw=[w]
        for i in range(s.L):gw.append(cv2.pyrDown(gw[-1]))
        p=pyr(img,s.L)
        p=[q if q.ndim==3 else q[...,None] for q in p]
        if s.n is None:s.n=[np.zeros_like(q) for q in p];s.d=[np.full_like(q,1e-7) for q in gw]
        for i in range(s.L+1):s.n[i]+=p[i]*gw[i][...,None];s.d[i]+=gw[i]
    def get(s):
        q=[(a/b[...,None])[...,0] for a,b in zip(s.n,s.d)];o=q[-1]
        for i in range(s.L-1,-1,-1):o=cv2.pyrUp(o,dstsize=(q[i].shape[1],q[i].shape[0]))+q[i]
        return o
def even(q):
    """the same brightness and dust all along the strip, seen over 3 kpc, so that strips from different galaxies fit together"""
    for j,v,lo,hi,goal in ((0,3,-.1,.9,2.6),(1,4,-.45,.45,1.9)):
        a=int((2.6-hi)/PX);b=int((2.6-lo)/PX);ok=q[a:b,:,v]>.97;l=np.minimum(q[a:b,:,j],8);m=(l*ok).sum(0);c=ok.sum(0).astype(float);g=lambda z:gaussian_filter1d(np.pad(z,400,'reflect') if len(z)>400 else z,130)[400:-400] if len(z)>400 else gaussian_filter1d(z,130);m=g(m)/np.maximum(g(c),1);m=np.where(g(c)>3,m,goal);q[...,j]*=np.clip(goal/np.maximum(m,.2),.35,2.8)[None]
    return q
t=(np.arange(N)+.5-N/2)*PX;X,Y=np.meshgrid(t.astype(np.float32),t.astype(np.float32));Rr=np.hypot(X,Y)
def arm_fields():
    n4=N//4;X4=cv2.resize(X,(n4,n4),interpolation=cv2.INTER_AREA)+.10*noise(60,1,n4)+.05*noise(22,2,n4);Y4=cv2.resize(Y,(n4,n4),interpolation=cv2.INTER_AREA)+.10*noise(60,3,n4)+.05*noise(22,4,n4);o={}
    for a,p in ARMS.items():
        x,y,nx,ny,S=curve(p,.02);T=cKDTree(np.c_[x,y]);d,i=T.query(np.c_[X4.ravel(),Y4.ravel()],distance_upper_bound=4.5,workers=1);bad=i>=len(x);i[bad]=0;dx=X4.ravel()-x[i];dy=Y4.ravel()-y[i];sd=dx*nx[i]+dy*ny[i];sd=np.where(np.abs(sd)>1e-6,np.sign(sd),1)*d;end=((i==0)|(i==len(x)-1))&~bad;sd[bad]=99;ss=S[i].copy();o[a]=(sd.reshape(n4,n4).astype(np.float32),ss.reshape(n4,n4).astype(np.float32),S[-1])
        # beyond the ends of an arm it no longer counts
        e=np.hypot(dx,dy);o[a]+=(end.reshape(n4,n4),);print(a,'length %.0f kpc'%S[-1],flush=True)
    return o
def build():
    F=arm_fields();n4=N//4;keys=list(ARMS);J=noise(18,5,n4)*.10+noise(60,6,n4)*.12;D=np.stack([np.where(F[k][0]>50,99,np.abs(F[k][0]-.15)/WID[k])+np.where(F[k][3],1.5,0) for k in keys]);D+=np.stack([J*0+noise(20,20+i,n4)*.08 for i in range(len(keys))]);lab=D.argmin(0);near=np.sort(D,0)
    up=lambda a,m=cv2.INTER_LINEAR:cv2.resize(a.astype(np.float32),(N,N),interpolation=m)
    BL=Blend(ch=1);cache={}
    # the middle: the bar, its dust lanes and the ring of NGC 1433 (Webb) turned to our bar
    cen=up((noise(16,40,n4)*.12+noise(50,41,n4)*.18)+cv2.resize(Rr,(n4,n4)));ang=np.arctan2(Y,X)-np.radians(28);br=np.hypot(X*np.cos(np.radians(28))+Y*np.sin(np.radians(28)),(-X*np.sin(np.radians(28))+Y*np.cos(np.radians(28)))*1.12);cw=((br+cen-Rr)<4.7).astype(np.float32)
    G=np.load(DD+'field_N1433.npy').astype(np.float32)
    k=1/.56;a=np.radians(101-28);c,s=np.cos(a),np.sin(a);u=(X*c-Y*s)*k;v=(X*s+Y*c)*k;H=G.shape[0];mp=((u/PX+H/2-.5).astype(np.float32),(v/PX+H/2-.5).astype(np.float32));g=np.stack([cv2.remap(G[...,j],*mp,cv2.INTER_LINEAR) for j in (0,1,2,4)],-1)
    g[...,1]+=.05;vd=cv2.erode((g[...,3]>.97).astype(np.uint8),np.ones((15,15)));BD=BL;BL=Blend(ch=1);BD.add(np.sqrt(np.maximum(g[...,1:2],0)).astype(np.float32),cw*(vd+1e-4));BL.add(np.zeros((N,N,1),np.float32)+np.float32(-.2),cw*.5)
    for pas,T,wt in ((0,A,1.),(1,B,.015),(2,C,.015)):
        for i,k in enumerate(keys):
            sd,ss,Lk,en=F[k];s0=0.;sj=noise(25,60+i,n4)*.25;m=(lab==i)&~en
            for (nm,a0,a1,gk) in T[k]:
                L=(a1-a0)*gk;last=(nm,a0,a1,gk)==T[k][-1];w=m&(ss+sj>=s0)&((ss+sj<s0+L)|last);s0s=s0;s0+=L
                if not w.any():continue
                if nm not in cache:cache[nm]=even(np.load(DD+f'strip_{nm}.npy').astype(np.float32))
                q=cache[nm];w=(cv2.resize(w.astype(np.uint8),(N,N),interpolation=cv2.INTER_NEAREST)*(1-cw)).astype(np.float32);bb=cv2.boundingRect((w>0).astype(np.uint8));z=80
                sf=up(np.where(sd>50,0,ss));df=up(np.where(sd>50,9,sd));mx=((sf-s0s)/gk+a0)/PX;my=(2.6-df/gk)/PX;mx=np.where(mx>q.shape[1]-2,2*q.shape[1]-4-mx,mx);mx=np.abs(mx)
                r=cv2.remap(q,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
                v=lambda j:cv2.erode(((r[...,j]>.97)&(np.abs(df/gk)<2.5)).astype(np.uint8),np.ones((15,15))).astype(np.float32)
                if pas<2:vd=v(4);BD.add(fill(np.sqrt(np.maximum(r[...,1],0)),vd)[...,None],w*wt*(vd+1e-4))
                if pas!=1:
                    vl=v(3);BL.add(fill(np.log(np.maximum(r[...,0],.2)),vl)[...,None],w*wt*(vl+1e-5))
                print(pas,k,nm,'%.0f–%.0f kpc'%(s0s,s0),'%.2f %.2f'%(v(3)[w>0].mean(),v(4)[w>0].mean()),flush=True)
                if last and s0<Lk-.5:print('  short: arm',Lk,'strips',s0)
    ss_=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));arm=up(np.max(np.stack([np.where(F[k][0]>50,0,np.exp(-(np.abs(F[k][0]-.2)/WID[k]/.55)**2))*ss_((F[k][2]-F[k][1])/(7. if k!='loc' else 3.))*np.where(F[k][3],0,1)*(1. if k!='loc' else .8) for k in keys]),0));e=lambda q:q[...,0] if q.ndim==3 else q
    return np.stack([np.exp(e(BL.get())),np.maximum(e(BD.get()),0)**2,cw,arm],-1)
if __name__=='__main__':
    o=build();np.save(DD+'mw_maps.npy',o.astype(np.float16));s=.45
    a=np.clip(o[...,0]/6,0,1)**.6;b=np.clip(o[...,1]/3,0,1)**.8;c=0*b;v=np.dstack([np.stack([np.clip(a+c,0,1),a,np.clip(a+c*.4,0,1)],-1)]);w=np.repeat(b[...,None],3,2);I=(np.hstack([v,w])*255).astype(np.uint8);I=cv2.resize(I,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).copy()
    for q in (0,N*s):cv2.circle(I,(int(q+N*s/2+R0/PX*s),int(N*s/2)),5,(255,255,0),1)
    cv2.imwrite(P+'mw_maps.jpg',I[...,::-1])
