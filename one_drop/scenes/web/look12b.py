import sys,time;from look12 import *
n=sys.argv[1];out=sys.argv[2];kw=dict(a.split('=') for a in sys.argv[3:]);P=lambda k,d:float(kw.get(k,d))
o=np.load(f'{D}/{n}_cube.npy',mmap_mode='r');M=json.load(open(HERE+'/match.json'))['view'];cam=camera(M['halo'],M['view'],M['roll'],o.shape[-1],wide=M['wide_Mpc'],nv=M['nv'])
V1=np.array([.17,.10,.95]);V2=np.array([.34,.16,.85]);R1=np.array([.80,.34,.52]);G1=np.array([1.,.56,.17]);G2=np.array([1.,.72,.38])
C=np.stack([V1*0,V1*P('b1',.03),V1*P('b2',.35),V2*P('b3',1.),(.5*V2+.5*R1)*P('b4',1.),G1*P('b5',1.),G2*P('b6',1.)])
f=rows(o,P('far',.07),P('near',.075),0,P('ff',.04));g=lay(o,f,P('al',.55),cols=C)
NEAR=0
if P('nr',0)>0:            # a few big soft threads close to the camera, out of focus
    zm=.5*(ZED[1:]+ZED[:-1]);h=np.zeros_like(g)
    for l,k in((1,P('n1',1.)),(2,P('n2',.6))):
        a=o[l,3].astype(np.float32)+1.7*o[l,4]+1.6*o[l,5].astype(np.float32)+1.2*o[l,6].astype(np.float32);a=cv2.GaussianBlur(a,(0,0),(1-zm[l])*P('nb',15));h+=((a/np.percentile(a,99))**P('np',1.)*k)[...,None]*(.75*V2+.25*R1).astype(np.float32)
    NEAR=h*P('nr',0)/.2
key=f"{n}_s_{P('pw',1.3)}_{P('gf',.08)}";import os
if os.path.exists(f'{D}/{key}.npy'):s=np.load(f'{D}/{key}.npy')
else:s=grains(cam,far=P('gf',.08),near=P('gf',.08)*1.15,power=P('pw',1.3));np.save(f'{D}/{key}.npy',s)
if P('kh',.5)>0:
    HL=np.load(f'{D}/{NAME}_halos.npz');Lb=600.;pH=HL['p'].astype(float);Mh=HL['M'].astype(float);T_=np.zeros((cam.h,cam.w,3));rg=np.random.default_rng(3)
    for i in range(-2,3):
        for j in range(-2,3):
            for m in range(-2,3):
                x,y,z=cam.see(pH+np.array([i,j,m])*Lb);z=z/cam.d;k=(z>.6)&(z<1.6)&(x>-60)&(x<cam.w+60)&(y>-60)&(y<cam.h+60)
                if not k.any():continue
                x,y,z,M_=x[k],y[k],z[k],Mh[k];w=fog(z,P('hf',.08),P('hf',.08)*1.1)*(M_/1e13)**P('hp',.95)/z**1.2;k=w>1e-3;x,y,z,M_,w=x[k],y[k],z[k],M_[k],w[k];R=2.06*(M_/1e15)**(1/3)*cam.f/(z*cam.d);u=np.clip(np.log10(M_/2e12)/2.2,0,1)[:,None];c=(1-u)*np.array([1.,.74,.62])+u*np.array([1.,.60,.20]);c/=(c@np.array([.2126,.7152,.0722]))[:,None]
                for sg,wt in((.035,.42),(.13,.33),(.42,.25)):kit.splat(T_,x,y,c*(w*wt)[:,None],np.maximum(sg*R,.55))
    T_=T_.astype(np.float32);T_/=np.percentile(T_[...,1],99);
else:T_=0
g/=np.percentile(g[...,1],99);s/=np.percentile(s[...,1],99);I=g*P('kg',.45)+s*P('ks',.4)+T_*P('kh',.5);t=I.mean(-1,keepdims=True);I=I*(t/(t+P('toe',.0)+1e-9))+NEAR
y,x=np.mgrid[:cam.h,:cam.w];r=np.hypot(x-cam.w/2,(y-cam.h/2)*1.25)/(cam.w/2);I*=(1-P('dim',.6)*np.clip(r-.1,0,1.2)**1.2/1.1)[...,None].astype(np.float32).clip(.12,1)
develop(I,out,exposure=P('ex',0),contrast=P('co',1.18),colour=P('sat',1.3),bloom=P('bl',.08),vignette=.1,folder=None if out[:2]=='12' else D+'/ref',keep=out[:2]=='12');print(np.percentile(I.mean(-1),[1,25,50,75,90,99,99.9]).round(4))
