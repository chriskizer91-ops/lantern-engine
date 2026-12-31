"""the cosmic web, finished, third version: the knots get their real shapes, sizes and very different brightnesses; the middle knot's light spills around it.
python3 look12c.py OUT key=value …      OUT starting with 12 writes the film still, anything else a test in data/web/ref. nothing moves: same camera, same threads as before (match.json stays true)"""
import sys,os,time;from look12 import *;import kit
DONE=dict(far=.07,near=.075,ff=.04,al=.36,b1=.1,b2=.9,b4=.9,b5=.35,b6=.2,kg=.2,ks=.3,kh=.42,hp=1.28,toe=.03,sat=1.2,dim=.85,nr=.004)|dict(hp=1.4,sp=.012,sc=.6,rs=.35,md=.65)
kw=dict(DONE,**dict(a.split('=') for a in sys.argv[2:]));P=lambda k,d:float(kw.get(k,d));out=sys.argv[1];n='full12';LU=np.array([.2126,.7152,.0722])
o=np.load(f'{D}/{n}_cube.npy',mmap_mode='r');M=json.load(open(HERE+'/match.json'))['view'];cam=camera(M['halo'],M['view'],M['roll'],1920,wide=M['wide_Mpc'],nv=M['nv']);zm=.5*(ZED[1:]+ZED[:-1])
def cached(name,f):
    p=f'{D}/r12_{name}.npy'
    if not os.path.exists(p):np.save(p,np.asarray(f(),np.float32))
    return np.load(p)
V1=np.array([.17,.10,.95]);V2=np.array([.34,.16,.85]);R1=np.array([.80,.34,.52]);G1=np.array([1.,.56,.17]);G2=np.array([1.,.72,.38])
C=np.stack([V1*0,V1*P('b1',.03),V1*P('b2',.35),V2,(.5*V2+.5*R1)*P('b4',1.),G1*P('b5',1.),G2*P('b6',1.)]);g=cached('gas',lambda:lay(o,rows(o,P('far',.07),P('near',.075),0,P('ff',.04)),P('al',.55),cols=C));s=np.load(f'{D}/{n}_s_1.3_0.08.npy')
def knots():
    """every heavy clump in the slice: place, depth, mass, and its real outline on the picture (long and short side, direction) measured from the matter around it"""
    HL=np.load(f'{D}/{NAME}_halos.npz');p=HL['p'].astype(float);m=HL['M'].astype(float);O=[];S={l:sum(o[l,b].astype(np.float32)*k for b,k in((4,.4),(5,1.),(6,2.))) for l in range(3,13)}
    for i in range(-2,3):
        for j in range(-2,3):
            for q in range(-2,3):
                x,y,z=cam.see(p+np.array([i,j,q])*600.);z=z/cam.d;k=(z>.7)&(z<1.35)&(x>-60)&(x<1980)&(y>-60)&(y<864)&(m>1e12)
                if k.any():O.append(np.stack([x[k],y[k],z[k],m[k]],1))
    O=np.concatenate(O);w=fog(O[:,2],.08,.088)*(O[:,3]/1e13)**1.;O=O[w>3e-3];E=np.zeros((len(O),3));E[:,0]=1
    for t,(x,y,z,mm) in enumerate(O):
        if mm<6e12 or not(20<x<1900 and 20<y<784):continue
        R=2.06*(mm/1e15)**(1/3)*cam.f/(z*cam.d);h=int(np.clip(2.6*R,5,60));l=int(np.clip(np.searchsorted(ZED,z)-1,3,12));a=S[l][max(0,int(y)-h):int(y)+h+1,max(0,int(x)-h):int(x)+h+1];Y,X=np.mgrid[max(0,int(y)-h):max(0,int(y)-h)+a.shape[0],max(0,int(x)-h):max(0,int(x)-h)+a.shape[1]];dx,dy=X+.5-x,Y+.5-y;ww=np.sqrt(a)*np.exp(-(dx*dx+dy*dy)/(2*(1.1*h)**2)*2)
        if ww.sum()<=0:continue
        cx,cy=(ww*dx).sum()/ww.sum(),(ww*dy).sum()/ww.sum();Q=np.array([[(ww*(dx-cx)**2).sum(),(ww*(dx-cx)*(dy-cy)).sum()],[0,(ww*(dy-cy)**2).sum()]])/ww.sum();Q[1,0]=Q[0,1];e,v=np.linalg.eigh(Q);E[t]=[np.clip((e[0]/e[1])**.75,.35,1),np.arctan2(v[1,1],v[0,1]),0]
    return np.concatenate([O,E],1)
K=np.nan_to_num(cached('knots',knots).astype(float),nan=1.)
def blobs():
    I=np.zeros((804,1920,3));r=np.random.default_rng(5);x,y,z,m,ba,an,_=K.T;w=fog(z,P('hf',.08),P('hf',.08)*1.1)*(m/1e13)**P('hp',1.28)/z**1.2;mid=np.hypot(x-960,y-402)<3;big=m>P('mc',3e13)
    w=w*np.where(mid,1,np.exp(np.clip(r.normal(0,P('sc',.55),len(w)),-1.3,.45))*np.where(big,P('md',.7),1));R=2.06*(m/1e15)**(1/3)*cam.f/(z*cam.d);R=R*np.where(mid,1,np.exp(r.normal(0,P('rs',.3),len(R))));u=np.clip(np.log10(m/2e12)/2.2+r.normal(0,.18,len(m)),0,1)[:,None]
    c=(1-u)*np.array([1.,.70,.52])+u*np.array([1.,.50,.12]);c=np.where(mid[:,None],np.array([1.,.52,.13]),c);c/=(c@LU)[:,None];k=w>1e-3;ba=np.where(mid,1,np.clip(ba,.5,1)**.8)
    sh=np.stack([r.dirichlet([3.,3.,3.]) for _ in range(len(w))])
    def blob(X0_,Y0_,a,b,an_,f):
        ca,sa=np.cos(an_),np.sin(an_);h=int(3.3*max(a,b)+2);x0,y0=int(X0_),int(Y0_);xa,xb,ya,yb=max(0,x0-h),min(1920,x0+h+1),max(0,y0-h),min(804,y0+h+1)
        if xa>=xb or ya>=yb:return
        Y,X=np.mgrid[ya:yb,xa:xb];dx,dy=X+.5-X0_,Y+.5-Y0_;U=dx*ca+dy*sa;V=-dx*sa+dy*ca;G=np.exp(-.5*((U/a)**2+(V/b)**2));I[ya:yb,xa:xb]+=G[...,None]*f*(1/(2*np.pi*a*b) if min(a,b)>.9 else 1/max(G.sum(),1e-6))
    for q in np.where(k)[0]:
        W=(.42,.33,.25) if mid[q] else (.10+.5*sh[q,0],.33,.07+.5*sh[q,2]);t=sum(W);ns=0 if mid[q] or R[q]<P('rm',5.) or not P('lump',1) else int(r.integers(3,7));main=1 if ns==0 else r.uniform(.35,.65)
        for sg,wt,e in((.035,W[0],.5),(.13,W[1],1),(.42,W[2],1.15)):
            a=max(sg*R[q],.55);b=max(a*(1-(1-ba[q])*min(e,1)),.5);blob(x[q],y[q],a*(1+(1-ba[q])*.4*e),b,an[q],c[q]*(wt/t*w[q]*(main if sg<.4 else 1)))
        if ns:         # a cluster is not one ball: smaller clumps are falling into it, mostly along the thread it sits on
            v=r.dirichlet(np.full(ns,.9))*(1-main)*(W[0]+W[1])/t*w[q];U=r.normal(0,.55*R[q],ns);V=r.normal(0,.55*R[q]*ba[q]**1.5,ns);ca,sa=np.cos(an[q]),np.sin(an[q])
            for i in range(ns):z_=max(.09*R[q]*r.uniform(.6,1.5),.55);blob(x[q]+U[i]*ca-V[i]*sa,y[q]+U[i]*sa+V[i]*ca,z_*1.15,z_*r.uniform(.6,1),r.uniform(0,3.14),c[q]*v[i])
    return I.astype(np.float32)
T=blobs();T/=np.load(f'{D}/r12_T99.npy') if os.path.exists(f'{D}/r12_T99.npy') else np.percentile(T[...,1],99)
g=g/np.percentile(g[...,1],99);s=s/np.percentile(s[...,1],99);I=g*P('kg',.45)+s*P('ks',.4)+T*P('kh',.5);t=I.mean(-1,keepdims=True);I=I*(t/(t+P('toe',.0)+1e-9))
y,x=np.mgrid[:804,:1920]
if P('sp',0)>0:               # the middle knot lights what is around it: a wide, weak glow that follows no edge
    r=np.hypot(x-960,y-402);G=(1/(1+(r/P('s1',26))**2)**1.35)[...,None]*np.array([1.,.58,.34])+.4*(1/(1+(r/P('s2',80))**2)**1.6)[...,None]*np.array([.62,.36,.85]);I=I+(G*P('sp',0)).astype(np.float32)
if P('nr',0)>0 or P('nq',0)>0:           # threads between us and the knot: larger, softer, out of focus
    N=np.zeros_like(I)
    for l,k,b in((1,1.,11*(1-zm[1])),(2,.5,11*(1-zm[2]))):a=sum(o[l,j].astype(np.float32)*q for j,q in((3,1.),(4,1.7),(5,1.6),(6,1.2)));a=cv2.GaussianBlur(a,(0,0),b);N+=((a/np.percentile(a,99))**.7*k*P('nr',0)/.2)[...,None]*(.75*V2+.25*R1).astype(np.float32)
    for l,k,b in((3,P('q3',.0),P('d3',4.5)),(4,P('q4',1.),P('d4',3.2)),(5,P('q5',.6),P('d5',2.))):
        a=sum(o[l,j].astype(np.float32)*q for j,q in((3,1.),(4,1.7),(5,1.6),(6,1.2)));a=cv2.GaussianBlur(a,(0,0),b);a=a/np.percentile(a,99.5);a=a**P('np',1.6);a=a/(1+a/2.5);N+=(a*k*P('nq',0))[...,None]*(.7*V2+.3*R1).astype(np.float32)
    I=I+N
r=np.hypot(x-960,(y-402)*1.25)/960;I=I*(1-P('dim',.6)*np.clip(r-.1,0,1.2)**1.2/1.1)[...,None].astype(np.float32).clip(.12,1)
final=out[:2]=='12';develop(I,out,exposure=P('ex',0),contrast=P('co',1.18),colour=P('sat',1.3),bloom=P('bl',.08),vignette=.1,folder=None if final else D+'/ref',keep=final);print(len(K),np.percentile(I.mean(-1),[1,25,50,75,90,99,99.9]).round(4))
import resource;print('time',round(time.process_time(),1),'s, memory',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB')
