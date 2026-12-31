"""the finished superclusters picture. python3 look11.py CUBE OUT key=value …"""
import sys,os;from draw11 import *;import draw11 as d11;import kit
def window(z,near=.5,far=.28,c=1.06):
    """which depth carries the light: soft in, full in the middle, dissolving behind home"""
    z=np.asarray(z,float);return np.clip(z/near,0,1)**1.6*np.exp(-np.maximum((z-c)/far,0)**1.4)
def threads(o,cam,P,milk=0):
    nl,nb,h,w=o.shape;s=w/1920;zm=.5*(ZED[1:]+ZED[:-1]);rb=np.exp(B0+DB*np.arange(nb));V1=np.array([.17,.10,.95]);V2=np.array([.34,.16,.85]);R1=np.array([.80,.34,.52]);G1=np.array([1.,.56,.17]);C=np.stack([V1*0,V1*.05,V1*P('b2',.7),V2,(.6*V2+.4*R1)*P('b4',.8),(.5*R1+.5*G1)*P('b5',.3),G1*P('b6',.12)]);amp=np.minimum(rb,110)**P('al',.4);f=window(zm,P('gn',.6),P('gf',.24));I=np.zeros((h,w,3),np.float32)
    if milk:C=np.stack([V1*0,V1*0,np.array([.55,.5,.75])*.25,np.array([.75,.66,.8]),np.array([.95,.78,.74]),np.array([1.,.76,.55])*.32,np.array([1.,.72,.42])*.08])
    for l in range(nl):
        if f[l]<.01:continue
        for b in range(1,nb):sg=[0,4.5,2.8,1.7,1.2,1.0,.9][b]*s*(1/zm[l])**.9;I+=cv2.GaussianBlur(o[l,b].astype(np.float32),(0,0),sg)[...,None]*(C[b]*amp[b]*f[l]).astype(np.float32)
    return I
def groups():
    import pandas as pd;z=np.load(D+'/real.npz');g=z['gid'];T=pd.read_csv(D+'/gh/2MRS_GroupCatalog_Dash-master/Table1.csv',skipinitialspace=True).set_index('Group_ID');u=np.unique(g[g>0]);k=g>0;c=np.stack([np.bincount(g[k],z['p'][k,i]) for i in range(3)],1)[u]/np.bincount(g[k])[u][:,None];M=np.maximum(T['M200'].reindex(u).fillna(1).values,.4)*1e12;return LO.tobox(c),np.minimum(np.where(np.isfinite(M),M,1e12),1.5e15)
def swarm(P,seed=11):
    """the small galaxies of the real clusters: too faint for the survey, so their number and their crowding towards the middle come from what is known of clusters in general"""
    from gals import lum;r=np.random.default_rng(seed);c,M=groups();n=r.poisson(P('sw',70)*(M/1e14)**.85);i=np.repeat(np.arange(len(M)),n);x=np.geomspace(.01,1.6,300);m=np.log(1+5*x)-5*x/(1+5*x);rad=np.interp(r.random(len(i))*m[-1],m,x)*2.06*(M[i]/1e15)**(1/3);v=r.normal(size=(len(i),3));v/=np.linalg.norm(v,axis=1)[:,None];f=np.clip(np.log10(M[i]/3e12)/2,0,1);red=np.where(r.random(len(i))<.25+.65*f,r.beta(7,2,len(i)),r.beta(2,4,len(i)));print('small cluster galaxies added',len(i));return dict(p=c[i]+v*rad[:,None],L=lum(r,len(i),.02,.5,-1.2),red=red,real=np.zeros(len(i),bool),near=np.zeros(len(i)))
def clusters(cam,G,P):
    """old gold light of groups and clusters: the real ones (Lambert 2020) at their true places, and simulated halos where the survey is blind"""
    c,M=groups();p=[c];m=[M]
    H=np.load(f'{D}/{SIM}_halos.npz');q=H['p'].astype(float);dh=np.linalg.norm(q-LO.HOME,axis=1);k=(H['M']<np.where(dh<70,3e12,np.where(dh<130,1e13,np.where(dh<190,4e13,1e17))));p.append(q[k]);m.append(H['M'][k].astype(float));p=np.concatenate(p);M=np.concatenate(m)
    x,y,zz=cam.see(p);zr=zz/cam.d;k=(zr>.03)&(zr<1.7)&(x>-200)&(x<cam.w+200)&(y>-200)&(y<cam.h+200);x,y,zz,zr,M=x[k],y[k],zz[k],zr[k],M[k];w=window(zr,P('hn',.5),P('hf',.3))*(M/1e13)**P('hp',1.1)/np.maximum(zr,.3)**1.5;R=2.06*(M/1e15)**(1/3)*cam.f/zz;t=np.clip(np.log10(M/1e12)/2.6,0,1)[:,None];c=(1-t)*np.array([1.,.74,.62])+t*np.array([1.,.60,.20]);c/=(c@np.array([.2126,.7152,.0722]))[:,None];I=np.zeros((cam.h,cam.w,3))
    for sg,wt in((.03,.45),(.12,.35),(.4,.2)):splat(I,x,y,c*(w*wt)[:,None],np.clip(sg*R,.6,60))
    return I.astype(np.float32)
def foreground(cam,P):
    """galaxies close to the camera. nobody has mapped this spot well enough to know them: a chain of small groups with natural numbers, sizes and brightnesses, leading from near us towards Perseus-Pisces"""
    r=np.random.default_rng(int(P('fs',4)));from gals import lum;p=[];L=[];red=[]
    def add(c,n,R,rr,lo=.03):
        l=lum(r,n,lo,2.6,-1.1);l[0]=max(l.max(),1.6);a=r.random(n)**(1/1.1);rad=R*(a**1.6)*1.;v=r.normal(size=(n,3));v/=np.linalg.norm(v,axis=1)[:,None];rad[0]=.02*R;q=c+v*rad[:,None]*np.array([1.,.8,1.1]);p.append(q);L.append(l);red.append(np.clip(r.beta(5,2,n)*rr+(1-rr)*r.beta(2,4,n)+.2*(rad<.35*R),0,1))
    # the chain: where its middle runs in the picture (sideways and up, per unit of depth) at growing distance in Mpc
    zk=np.log([P('az',1.25),4.,12.,40.,130.]);xk=[P('x0',-.27),P('x1',-.25),P('x2',-.19),P('x3',-.15),-.10];yk=[P('y0',-.09),P('y1',-.05),P('y2',.0),P('y3',-.05),-.105]
    mid=lambda z:np.stack([np.interp(np.log(z),zk,xk)*z,np.interp(np.log(z),zk,yk)*z,z],-1)
    add(mid(np.array(P('az',1.25))),int(P('na',34)),P('ra',.5),P('rr',.75))
    n=int(P('fn',34));z=np.exp(zk[0]+.25+(zk[-1]-zk[0]-.25)*np.sort(r.random(n))**P('fe',.8))
    for u in z:c=mid(u)+r.normal(0,1,3)*(.12+.42*u**.5)*np.array([1,.8,1]);add(c,int(r.integers(3,14)*(1+u/50)),r.uniform(.3,.8),r.uniform(.2,P('rh',.85)))
    n=int(P('fd',330));z=np.exp(zk[0]-.3+(zk[-1]-zk[0]+.3)*r.random(n)**.8);p.append(mid(np.maximum(z,1.1))*1.+r.normal(0,1,(n,3))*(.12+.55*z**.55)[:,None]);L.append(lum(r,n,.02,2.,-1.15));red.append(r.beta(2,4,n))
    n=int(P('ff',70));z=60*r.random(n)**(1/3);q=np.stack([(r.random(n)-.5)*.86*z,(r.random(n)-.5)*.37*z,z],1);p.append(q);L.append(lum(r,n,.02,2.,-1.15));red.append(r.beta(2,3.5,n))
    # four spirals chosen by hand so that somebody near us has arms: (x, y in the picture, distance in Mpc, which photograph)
    S=np.load(D+'/sprites.npz');HERO=[(158,585,1.35,172),(588,432,2.1,193),(1428,640,1.25,175),(955,95,2.9,131)] if P('hero',1) else [];nq=sum(map(len,p))
    for hx,hy,hz,hk in HERO:u=cam.w/1920;p.append(np.array([[(hx*u-cam.w/2)/cam.f*hz,(cam.h/2-hy*u)/cam.f*hz,hz]]));L.append(np.array([10**(-.4*(S['MK'][hk]+24.05))]));red.append(np.array([.2]))
    q=np.concatenate(p)
    if HERO:                       # nothing else on the same spot
        sx,sy=q[:,0]/q[:,2]*cam.f,q[:,1]/q[:,2]*cam.f;far=np.ones(len(q),bool)
        for i in range(nq,len(q)):far[:nq]&=(np.hypot(sx[:nq]-sx[i],sy[:nq]-sy[i])>46*cam.w/1920)|(q[:nq,2]>14)
    else:far=np.ones(len(q),bool)
    sp=np.r_[np.full(nq,-1),[h[3] for h in HERO]].astype(int)[far];q=q[far];L=[np.concatenate(L)[far]];red=[np.concatenate(red)[far]];w=cam.eye+q[:,:1]*cam.R[0]+q[:,1:2]*cam.R[1]+q[:,2:]*cam.R[2];return dict(p=w,L=np.concatenate(L),red=np.concatenate(red),real=np.zeros(len(w),bool),spr=sp)
if __name__=='__main__':
    kw=dict(a.split('=') for a in sys.argv[3:]);P=lambda k,v:float(kw.get(k,v));o=np.load(f'{D}/{sys.argv[1]}_cube.npy',mmap_mode='r');cam=camera(o.shape[-1],P('dist',223),P('fov',45),P('roll',0));out=sys.argv[2]
    key=f"{D}/{sys.argv[1]}_t_{P('al',.4)}_{P('gf',.24)}_{P('gn',.6)}_{P('b2',.7)}_{P('b4',.8)}_{P('b5',.3)}_{P('b6',.12)}.npy"
    if os.path.exists(key):g=np.load(key)
    else:g=threads(o,cam,P);np.save(key,g)
    km=f"{D}/{sys.argv[1]}_mm_{P('al',.4)}_{P('gf',.24)}_{P('gn',.6)}.npy"
    if os.path.exists(km):mk=np.load(km)
    else:mk=threads(o,cam,P,1);np.save(km,mk)
    mk=mk/np.percentile(mk[...,1],99)
    k2=f"{D}/{sys.argv[1]}_s_{P('lp',1.15)}_{P('sn',.45)}_{P('sf',.26)}_{P('pw',1.4)}_{P('hp',1.1)}_{P('sw',70)}.npz"
    if os.path.exists(k2):z_=np.load(k2);s,h=z_['s'],z_['h']
    else:
        G=galaxies();Q=swarm(P);G={k:np.concatenate([G[k],Q[k]]) for k in G};d11.fog=lambda z,far=.3,p=1.5:window(z,P('sn',.45),P('sf',.26));G['L']=G['L']**P('lp',1.15);s=paint(cam,G,pw=P('pw',1.4),sharp=P('psf',.5));h=clusters(cam,G,P);np.savez(k2,s=s,h=h)
    d11.fog=lambda z,far=.3,p=1.5:np.ones_like(z);F=foreground(cam,P);n=paint(cam,F,pw=P('fw',1.45),smin=2.0,sharp=.5,seed=int(P('fs',4))+1)
    for k,v in dict(gas=g,grains=s,clusters=h,near=n).items():print(k,np.percentile(v[...,1],[50,90,99,99.9]).round(5))
    g=g/np.percentile(g[...,1],99);q=np.percentile(s[...,1],99);s=s/q;n=n/q;h=h/np.percentile(h[...,1],99);I=mk*P('km',.0)+g*P('kg',.2)+s*P('ks',.35)+h*P('kh',.2)+n*P('kn',.35)/1.;t=I.mean(-1,keepdims=True);I*=t/(t+P('toe',.02));y,x=np.mgrid[:cam.h,:cam.w];r=np.hypot(x-cam.w/2,(y-cam.h/2)*1.2)/(cam.w/2);I*=(1-P('dim',.35)*np.clip(r-.25,0,1)**1.3)[...,None].clip(.2,1).astype(np.float32)
    final=out[:2]=='11';develop(I,out,exposure=P('ex',0),contrast=P('co',1.16),colour=P('sat',1.2),bloom=P('bl',.07),folder=None if final else D+'/ref',keep=final);print(np.percentile(I.mean(-1),[1,25,50,75,90,99,99.9]).round(4))
