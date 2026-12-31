"""superclusters. python3 draw11.py cube NAME [w] [smax]     → data/web/NAME_cube.npy (gas of the threads)
python3 draw11.py pic NAME [w] [out_name]                      → the picture"""
import sys,json,time,numpy as np,cv2;from lib import *;from kit import Cam,splat,develop,kelvin,unit
import local as LO
SIM='local384';DIST=223.;FOV=45.;ROLL=0.
ZED=np.array([.012,.05,.10,.17,.26,.36,.46,.56,.66,.76,.86,.95,1.03,1.12,1.24,1.4,1.62,1.95]);B0,DB,NB=np.log(.3),1.1,7
def camera(w=1920,dist=None,fov=None,roll=None):
    d=dist or DIST;f=fov or FOV;a=np.radians(ROLL if roll is None else roll);m=LO.e1;up0=unit(np.cross(np.cross(m,[0,0,1.]),m));side=np.cross(up0,m);up=LO.B@(up0*np.cos(a)+side*np.sin(a));c=Cam(LO.HOME+np.array([d,0,0]),LO.HOME,up,f,w,int(round(w*804/1920)));c.d=d;return c          # box axes
def cube(cam,px=1.2,smax=4,img=1):
    I=json.load(open(f'{D}/{SIM}.json'));x=np.load(f'{D}/{SIM}_pos.npy');r=np.log(np.maximum(np.load(f'{D}/{SIM}_rho.npy'),.02)).astype(np.float32);nl=len(ZED)-1;o=np.zeros((nl,NB,cam.h,cam.w),np.float32);t=time.time()
    W.sheet(x,r,I['N'],I['L'],np.r_[cam.eye,cam.R.ravel(),cam.f,cam.w,cam.h].astype(np.float64),nl,(ZED*cam.d).astype(np.float32),NB,B0,DB,px,smax,(I['L']/I['N'])**3,o,img,None);print('drawn',time.time()-t,flush=True);return o
def galaxies(seed=5,mlim=11.75):
    """every galaxy the survey could see is real and in its true place; the ones too faint for it, or hidden by the Milky Way, come from the simulation. p in box axes"""
    r=np.random.default_rng(seed);z=np.load(D+'/real.npz');p=z['p'].astype(float);MK=z['MK'].astype(float);d=np.linalg.norm(p,axis=1);k=(d>.8);L=10**(-.4*(MK+24.05));T=z['T'].astype(float);red=np.where(T<=0,.86,np.where(T<=3,.55,np.where(T<=9,.2,np.nan)));u=np.isnan(red)|(T>20);inG=z['gid']>0;red=np.where(u,np.clip(r.beta(2.2,2.2,len(T))*.8+.25*inG+.15*(L>1),0,1),np.clip(red+r.normal(0,.08,len(T)),0,1))
    R=dict(p=LO.tobox(p[k]),L=L[k],red=red[k],real=np.ones(k.sum(),bool),near=d[k])
    s=np.load(f'{D}/{SIM}_gals.npz');q=s['p'].astype(float);l=s['L'].astype(float);h=q-LO.HOME;dh=np.linalg.norm(h,axis=1);K=-24.05-2.5*np.log10(np.maximum(l,1e-6))+5*np.log10(np.maximum(dh,.5)*1e5);ic=h@LO.B;F=LO.F;gn,gc=np.array(F['galactic_north']),np.array(F['galactic_centre']);b=np.degrees(np.arcsin(np.clip(ic@gn/np.maximum(dh,.1),-1,1)));gl=np.abs(np.degrees(np.arctan2(ic@np.cross(gn,gc),ic@gc)));hid=np.abs(b)<np.where(gl<30,8,5);keep=(K>mlim)|hid
    S=dict(p=q[keep],L=l[keep],red=s['red'][keep].astype(float),real=np.zeros(keep.sum(),bool),near=dh[keep]);print('real',k.sum(),'from the simulation',keep.sum(),'left out because the survey would have seen them',(~keep).sum());return {a:np.concatenate([R[a],S[a]]) for a in R}
GOLD=np.array([1.,.64,.28],np.float32);VIOL=np.array([.36,.22,.70],np.float32);ROSE=np.array([.78,.42,.56],np.float32)
def fog(z,far=.55,p=1.5):z=np.asarray(z,float);return np.exp(-(np.maximum(z-1.02,0)/far)**p)
def gas(o,cam,alpha=.55,far=.45,ref=1920):
    nl,nb,h,w=o.shape;s=w/ref;I=np.zeros((h,w,3),np.float32);zm=.5*(ZED[1:]+ZED[:-1]);rb=np.exp(B0+DB*np.arange(nb));col=np.stack([VIOL,VIOL,VIOL,VIOL,.6*VIOL+.4*ROSE,.45*ROSE+.55*GOLD,GOLD]);amp=np.minimum(rb,60)**alpha*np.array([0,.03,.4,1,1,.9,.7])
    for l in range(nl):
        L_=np.zeros((h,w,3),np.float32)
        for b in range(1,nb):
            a=o[l,b].astype(np.float32);sg=[0,5,3.4,2.4,1.8,1.5,1.4][b]*s*(1/zm[l])**.8;L_+=cv2.GaussianBlur(a,(0,0),min(sg,40*s))[...,None]*(amp[b]*col[b])
        I+=L_*np.float32(fog(zm[l],far)*min(1,(zm[l]/.35)**1.5))
    return I
STAR=kelvin(np.array([9800,7600,6200,5200,4500,4000.]));STAR/=(STAR@np.array([.2126,.7152,.0722]))[:,None]
def tint(red):return np.stack([np.interp(red,np.linspace(0,1,6),STAR[:,q]) for q in range(3)],1)
def paint(cam,G,pw=1.15,far=.55,sharp=.56,smin=2.6,lift=1.,ref=1920,seed=9):
    """galaxies: grains far away, cut-outs of real galaxies (true size) where they are big enough to have a shape. light falls with distance as 1/z^pw instead of 1/z^2 (lifted)"""
    I=np.zeros((cam.h,cam.w,3));s=cam.w/ref;x,y,z=cam.see(G['p']);d=z/cam.d;r=np.random.default_rng(seed);S=np.load(D+'/sprites.npz');A=S['A'];ok=np.where(S['ok'])[0];sL=10**(-.4*(S['MK'].astype(float)+24.05));sT=S['T'].astype(float);sr=np.where(sT<=0,.86,np.where(sT<=3,.55,.2))
    u=r.random(len(x));m=(d>.004)&(d<ZED[-1]*1.15)&(np.abs(x-cam.w/2)<cam.w*.56)&(np.abs(y-cam.h/2)<cam.h*.6);x,y,z,d,L,red,u=x[m],y[m],z[m],d[m],G['L'][m],G['red'][m],u[m];real=G['real'][m];spr=G['spr'][m] if 'spr' in G else np.full(m.sum(),-1)
    kpc=36*np.maximum(L,1e-4)**.36;wide=kpc/1e3/z*cam.f;f=L**.9*fog(d,far)*(1/np.maximum(d,.02))**pw*lift*s*s;big=wide>smin*max(s,.5);c=tint(red)*f[:,None];q=~big;sg=np.clip(np.hypot(sharp,.22*wide[q]),.5,2.)*max(s,.85);splat(I,x[q],y[q],c[q],sg);n=0
    for i in np.where(big)[0][np.argsort(-z[big])]:
        k=int(spr[i]) if spr[i]>=0 else ok[np.argsort(np.abs(np.log(sL[ok]/L[i]))*.55+np.abs(sr[ok]-red[i])*2.2+r.random(len(ok))*.7)[0]];w=S['kpc'][k]*(L[i]/sL[k])**.36/1e3/z[i]*cam.f          # width of the whole cut-out in pixels
        a=A[k];m_=a.mean(-1,keepdims=True);a=np.maximum(m_+(a-m_)*(1.4 if red[i]>.5 else 2.),0);a=a[:,::-1] if r.random()<.5 else a;n_=int(np.ceil(w))+4;t=r.random()*2*np.pi;k_=w/128;src=cv2.GaussianBlur(a,(0,0),max(.01,.34/max(k_,1e-3))) if k_<.8 else a
        M=np.array([[k_*np.cos(t),-k_*np.sin(t),0],[k_*np.sin(t),k_*np.cos(t),0]]);x0,y0=x[i]-n_/2,y[i]-n_/2;X0,Y0=int(np.floor(x0)),int(np.floor(y0));cx,cy=x[i]-X0-.5,y[i]-Y0-.5;M[:,2]=[cx-(M[0,0]+M[0,1])*63.5,cy-(M[1,0]+M[1,1])*63.5];n1=n_+2
        P=cv2.warpAffine(src,M,(n1,n1),flags=cv2.INTER_LINEAR);t_=P.sum()
        if t_<=0:continue
        P=cv2.GaussianBlur(P,(0,0),(.38+max(0,.012-d[i])*40)*max(s,.7))/P.sum()*3;x1,y1=max(X0,0),max(Y0,0);x2,y2=min(X0+n1,cam.w),min(Y0+n1,cam.h)
        if x2<=x1 or y2<=y1:continue
        I[y1:y2,x1:x2]+=P[y1-Y0:y2-Y0,x1-X0:x2-X0]*f[i];n+=1
    print('grains',q.sum(),'with a shape',n,'widest px',np.sort(wide)[-12:].round(1),'real in frame',(real&(x>0)&(x<cam.w)&(y>0)&(y<cam.h)).sum());return I.astype(np.float32)
if __name__=='__main__':
    a=sys.argv
    if a[1]=='cube':cam=camera(int((a+[960])[3]) if len(a)>3 else 960);o=cube(cam,smax=int(a[4]) if len(a)>4 else 3);np.save(f'{D}/{a[2]}_cube.npy',o.astype(np.float16));print(o.shape,o.sum((2,3)).round(0)[:, ::2])
    if a[1]=='pic':
        o=np.load(f'{D}/{a[2]}_cube.npy',mmap_mode='r');cam=camera(o.shape[-1]);g=gas(o,cam);G=galaxies();s=paint(cam,G);print('gas',np.percentile(g[...,1],[1,50,90,99,99.9]),'galaxies',np.percentile(s[...,1],[1,50,90,99,99.9]));np.savez(f'{D}/{a[2]}_parts.npz',g=g,s=s);g/=np.percentile(g[...,1],99);s/=np.percentile(s[...,1],99)
        o=[develop(q,None)[...,::-1] for q in(g*.5,s*.8,g*.12+s*.8)];cv2.imwrite(f'{D}/ref/{a[2]}.png',np.vstack(o))
