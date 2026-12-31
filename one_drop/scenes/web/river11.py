"""the finished superclusters picture, second version: one river of galaxies.   python3 river11.py OUT key=value …
the settings below are the finished ones. OUT starting with 11 writes the film still, anything else a test in data/web/ref"""
import sys,os,time;from look11 import *
LUM=np.array([.2126,.7152,.0722]);FF=960/np.tan(np.radians(22.5))
# the Perseus-Pisces chain of real galaxies: place in the picture and depth (1 = home), read off the survey itself. Perseus is the node at 1385, 299
RIVER=np.array([(290,768,.615),(362,708,.628),(511,645,.642),(700,688,.631),(830,671,.629),(898,616,.666),(961,592,.716),(1043,540,.72),(1083,515,.731),(1171,456,.735),(1236,398,.727),(1317,329,.739),(1385,299,.746),(1463,280,.748),(1569,281,.739),(1646,256,.748),(1830,180,.76),(1960,120,.77)],float)
to3=lambda x,y,d:np.stack([(x-960)/FF*d*DIST,(402-y)/FF*d*DIST,d*DIST],-1)
def off(q):
    """distance (Mpc) of points in space from the river's middle line"""
    A=to3(*RIVER.T);sh=q.shape[:-1];q=q.reshape(-1,3);o=np.full(len(q),1e9)
    for a,b in zip(A[:-1],A[1:]):v=b-a;t=np.clip((q-a)@v/(v@v),0,1);o=np.minimum(o,((q-a-t[:,None]*v)**2).sum(1))
    return np.sqrt(o).reshape(sh)
def light(x,y,d,P):
    """where the light is turned up: full along the river, less on other things at its depth, a little at home, almost nothing behind"""
    d=np.asarray(d,float);r=off(to3(*np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float),d)));s=np.exp(-(r/P('R',9.))**2);a=np.exp(-np.abs((d-.725)/np.where(d<.725,.15,.13))**2.5);b=np.exp(-np.abs((d-1.08)/.17)**2.5);h=np.exp(-(np.hypot(np.asarray(x)-960,np.asarray(y)-402)/P('hr',60))**2)
    return np.maximum(np.maximum(s,P('oth',.3)*a),P('hm',.18)*b*(1+P('hh',1.5)*h))+P('bk',.03)*np.exp(-np.maximum((d-1.)/.3,0)**1.4)*np.clip(d/.5,0,1)**1.6
def far(P):
    """distant galaxies: the bright ones stay points, the faint ones melt into soft light along the threads"""
    F=np.load(D+'/f11_list.npz');x,y,d,L,red,cr=[F[k].astype(float) for k in('x','y','d','L','red','crowd')]
    C=1/(1+(P('cc',7)/np.maximum(cr,.1))**P('cp',2.2));C=P('c0',.06)+(1-P('c0',.06))*C;f=light(x,y,d,P)*C/np.maximum(d,.3)**1.4;b=f*L**P('lp',1.35);f0=f*L**.9
    q=np.quantile(b,1-P('ns',5000)/len(b));sh=np.clip((np.log(np.maximum(b,1e-12)/q)+.9)/1.8,0,1);sh=sh*sh*(3-2*sh);c=tint(np.clip(red+P('rd',.12)*np.clip(cr/40,0,1),0,1));A=np.zeros((804,1920,3));B=np.zeros((804,1920,3));k=sh>0;top=P('cap',7)*q;b=top*(1-np.exp(-b/top));sg=np.clip(.44+.07*np.log(np.maximum(b[k]/q,.3)),.40,.72);splat(A,x[k],y[k],c[k]*(b*sh)[k,None]/q,sg);k=(sh<1)&(f0>1e-5);r=np.random.default_rng(4);splat(B,x[k],y[k],c[k]*(f0*(1-sh))[k,None]/q,np.where(r.random(k.sum())<.5,P('s1',2.2),P('s2',6.)));S=np.zeros((804,1920,3));k=(np.abs(d-.7)<.13)&(L>.02);w=np.exp(-(off(to3(x[k],y[k],d[k]))/P('R',9.))**2);splat(S,x[k],y[k],c[k]*(w*C[k]*L[k]**.9/q)[:,None],4.);print('points',(sh>.5).sum(),'melted',(sh<=.5).sum());return A,B,S
def glows(cam,P):
    """old gold light of the clusters: the real ones (Lambert 2020) at their true places, and clumps of the simulation where the survey is blind"""
    c,M=groups();H=np.load(f'{D}/{SIM}_halos.npz');q=H['p'].astype(float);dh=np.linalg.norm(q-LO.HOME,axis=1);k=(H['M']<np.where(dh<70,3e12,np.where(dh<130,1e13,np.where(dh<190,4e13,1e17))));p=np.concatenate([c,q[k]]);M=np.concatenate([M,H['M'][k].astype(float)]);x,y,zz=cam.see(p);d=zz/cam.d;k=(d>.03)&(d<1.7)&(x>-200)&(x<cam.w+200)&(y>-200)&(y<cam.h+200)&(M>3e12);x,y,zz,d,M=x[k],y[k],zz[k],d[k],M[k]
    w=light(x,y,d,P)*(M/1e13)**P('hp',1.1)/np.maximum(d,.3)**1.5;w=np.where(np.hypot(x-953,y-402)<5,w*P('cen',1.),w);R=2.06*(M/1e15)**(1/3)*cam.f/zz;t=np.clip(np.log10(M/1e12)/2.6,0,1)[:,None];c=(1-t)*np.array([1.,.74,.62])+t*np.array([1.,.60,.20]);c/=(c@LUM)[:,None];I=np.zeros((cam.h,cam.w,3))
    for sg,wt in((.035,.07),(.13,.38),(.42,.55)):splat(I,x,y,c*(w*wt)[:,None],np.clip(sg*R,.6,60))
    return I
def violet(cam,P):
    o=np.load(D+'/f11_cube.npy',mmap_mode='r');zm=.5*(ZED[1:]+ZED[:-1]);Y,X=np.mgrid[2:804:4,2:1920:4];I=np.zeros((804,1920,3),np.float32);V=(np.array([.17,.10,.95]),np.array([.34,.16,.85]),np.array([.80,.34,.52]),np.array([1.,.56,.17]));C=[0,V[0]*.05,V[0]*.7,V[1],(.6*V[1]+.4*V[2])*.6,(.5*V[2]+.5*V[3])*.15]
    for l in range(5,len(zm)):
        w=light(X,Y,np.full(X.shape,zm[l]),P);w=cv2.resize(w.astype(np.float32),(1920,804),interpolation=cv2.INTER_LINEAR);J=np.zeros_like(I)
        for b in range(1,6):J+=cv2.GaussianBlur(o[l,b].astype(np.float32),(0,0),[0,4.5,2.8,1.7,1.2,1.0][b]*(1/zm[l])**.9)[...,None]*(C[b]*np.exp(B0+DB*b)**.4).astype(np.float32)
        I+=J*w[...,None]
    return I
def cached(name,keys,P,f):
    key=f'{D}/r11_{name}_'+'_'.join(f'{P(k,v):g}' for k,v in keys.items())+'.npy'
    if not os.path.exists(key):np.save(key,np.asarray(f(),np.float32))
    return np.load(key)
Z0=dict(R=9,oth=.3,hm=.18,hh=1.5,hr=60,bk=.03)
# ---------------------------------------------------------------- the galaxies near the camera
HERO=dict(np.load(D+'/heroes.npz')) if os.path.exists(D+'/heroes.npz') else None
# x, y in the picture, visible long side in pixels, which photograph, turned by (degrees), mirrored, light, softness in pixels
STAND=[(566,222,124,15,20,0,.88,0),(1442,606,108,8,0,1,.92,0),(1016,704,90,5,35,0,.85,0),(286,556,74,2,-30,0,.7,.0),(1206,128,44,23,0,0,.7,0),(812,494,44,25,60,0,.6,0),(196,322,38,10,0,0,.6,0),(664,312,22,18,0,0,.6,0),(1606,650,26,20,40,0,.6,0),(1330,694,34,6,-65,0,.55,0),(352,452,30,12,15,0,.6,0)]
def lay(I,a,x,y,w,ang,mir,gain,soft):
    """a square photograph a, w pixels wide in the picture"""
    n=a.shape[0];k=w/n;a=a[:,::-1] if mir else a;a=cv2.GaussianBlur(a,(0,0),max(.01,.30/k)) if k<1 else a;t=np.radians(ang);m=int(np.ceil(w*1.05+8*soft))+6;X0,Y0=int(np.floor(x-m/2)),int(np.floor(y-m/2));M=np.array([[k*np.cos(t),-k*np.sin(t),0],[k*np.sin(t),k*np.cos(t),0]]);cc=(n-1)/2;M[:,2]=[x-X0-.5-(M[0,0]+M[0,1])*cc,y-Y0-.5-(M[1,0]+M[1,1])*cc];p=cv2.warpAffine(a,M,(m,m),flags=cv2.INTER_LINEAR)
    if soft>0:p=cv2.GaussianBlur(p,(0,0),soft)
    x1,y1,x2,y2=max(X0,0),max(Y0,0),min(X0+m,I.shape[1]),min(Y0+m,I.shape[0]);
    if x2>x1 and y2>y1:I[y1:y2,x1:x2]+=p[y1-Y0:y2-Y0,x1-X0:x2-X0]*gain
def photo(a,st=6.,sat=1.25):
    """a galaxy's light the way telescope pictures show it: the faint disc lifted against the bright middle, colours kept. bright middle = 1"""
    l=np.maximum(a@LUM,0);top=np.percentile(l,99.7);l0=l/top;g=np.arcsinh(l0*st)/np.arcsinh(st)/np.maximum(l0,1e-6)/top*l0/(l0+.009);c=a*g[...,None];m=c@LUM;o=np.maximum(m[...,None]+(c-m[...,None])*sat,0)*(1+1.6*np.clip(l0,0,1.5)**1.2)[...,None];return o.astype(np.float32)
def near(cam,P):
    """the galaxies around the camera. nobody has mapped this spot: they are real photographs, set up by hand at their true sizes"""
    I=np.zeros((cam.h,cam.w,3),np.float32);info=[]
    for x,y,w,k,ang,mir,g,soft in STAND:
        vis=2*2.35*HERO['size'][k];full=w*512/vis;lay(I,photo(HERO['A'][k],P('st',5.),P('ns_',1.3)),x,y,full,ang,mir,g,soft);z=HERO['kpc'][k]/1e3*FF/full;info.append((str(HERO['name'][k]),round(z,2),round(full)))
    print('near galaxies: photograph, distance in Mpc, pixels of the whole photograph',info);return I
def stream(cam,P):
    """smaller ones further off, thinning out towards the river: a loose string of groups that leads the eye to it"""
    S=np.load(D+'/sprites.npz');A=S['A'];ok=np.where(S['ok'])[0];r=np.random.default_rng(int(P('fs',3)));I=np.zeros((cam.h,cam.w,3),np.float32);n=int(P('nn',46));wd=np.sort(P('w0',7)*(1-r.random(n)*.985)**(-1/P('we',2.1)))[::-1].clip(6,P('w1',38));put=[(q[0],q[1],q[2]) for q in STAND]+[(a,b,20) for a,b in((761,640),(470,398),(410,346),(953,402),(1171,455),(1087,512),(1050,538),(1300,330),(1388,299),(1660,60),(1750,212),(510,643),(830,671))];zz=[]
    path=np.array([(150,470),(330,650),(470,700),(620,600),(760,610),(900,540)],float);s=np.linspace(0,1,len(path))
    for w in wd:
        for t in range(400):
            if r.random()<P('fr',.45):x,y=r.uniform(20,1900),r.uniform(20,784)
            else:u=r.random();x=np.interp(u,s,path[:,0])+r.normal(0,75);y=np.interp(u,s,path[:,1])+r.normal(0,60)
            if not(14<x<1906 and 14<y<790) or np.hypot(x-960,y-402)<P('clr',120):continue
            rr=np.hypot(np.interp(x,RIVER[:,0],RIVER[:,1])-y,0)
            if rr<34 and w>13 and x>640:continue
            if all(np.hypot(x-a,y-b)>.62*(w+c)+26 for a,b,c in put):break
        else:continue
        put.append((x,y,w));k=ok[r.integers(len(ok))]
        while S['ba'][k]>.8 and S['T'][k]<1 and r.random()<.6:k=ok[r.integers(len(ok))]
        vis=2*2.2*S['size'][k];full=w*128/vis;lay(I,photo(A[k],P('st',5.),1.3),x,y,full,r.random()*360,r.random()<.5,P('sg',.55)*(.5+.5*r.random())*min(1,(w/9)**.5),0.);zz.append(S['kpc'][k]/1e3*FF/full)
    print('smaller ones',len(zz),'at',np.percentile(zz,[0,50,100]).round(1),'Mpc');return I
def vignette(cam,P):y,x=np.mgrid[:cam.h,:cam.w];r=np.hypot(x-cam.w/2,(y-cam.h/2)*1.2)/(cam.w/2);return (1-P('dim',.35)*np.clip(r-.3,0,1)**1.3)[...,None].clip(.2,1).astype(np.float32)
DONE=dict(ns=16000,lp=1.5,cap=25,c0=.03,cc=9,bp=1.5,s1=1.2,s2=3.5,w0=5,oth=.14,hm=.16,R=7.5,bk=.02,kb=.12,ka=.17,kr=.155,rp=.82,kc=.06,kt=.028,kn=.4,st=3.5,ns_=1.6,fs=9,nn=130,we=1.6,w1=30,sg=.6)
if __name__=='__main__':
    kw=dict(DONE,**dict(a.split('=') for a in sys.argv[2:]));P=lambda k,v:float(kw.get(k,v));cam=camera(1920);out=sys.argv[1];n=lambda a,p=99.5:a/np.percentile(a@LUM,p)
    A,B,S=cached('far',dict(Z0,cc=7,cp=2.2,c0=.06,lp=1.35,ns=5000,s1=2.2,s2=6,cap=7,rd=.12),P,lambda:far(P));T=cached('violet',Z0,P,lambda:violet(cam,P));C=cached('glows',dict(Z0,hp=1.1,cen=1),P,lambda:glows(cam,P))
    g2=np.array([1.,P('g3',.78),P('g4',.46)]);g2=(g2/(g2@LUM)).astype(np.float32);B=n(B);R_=n(S);R_=.68*R_+.32*cv2.GaussianBlur(R_,(0,0),12);R_=R_*np.maximum(R_@LUM,0)[...,None]**(P('rp',1.4)-1);B=B*(np.maximum(B@LUM,0)[...,None]**(P('bp',1.4)-1));g=np.array([1.,P('g1',.86),P('g2',.62)]);g=(g/(g@LUM)).astype(np.float32)
    I=n(A)*P('ka',.22)+B*g*P('kb',.10)+R_*g2*P('kr',.0)+n(T)*P('kt',.025)+n(C)*P('kc',.08);t=I.mean(-1,keepdims=True);I=I*t/(t+P('toe',.012));I*=vignette(cam,P)
    N=near(cam,P)*P('kn',.42);N=np.maximum(N+P('us',.7)*(N-cv2.GaussianBlur(N,(0,0),1.6)),0)+stream(cam,P)*P('kn',.42);l=np.clip(N.max(-1,keepdims=True)/.05,0,1);I=I*(1-.75*l)+N
    final=out[:2]=='11';develop(I,out,exposure=P('ex',0),contrast=P('co',1.16),colour=P('sat',1.2),bloom=P('bl',.07),folder=None if final else D+'/ref',keep=final)
    if P('show',0):cv2.imwrite(f'{D}/ref/{out}_parts.png',np.vstack([np.hstack([develop(n(q)*g,None)[::2,::2,::-1] for q,g in r]) for r in(((A,.3),(B,.15)),((T,.05),(C,.2)))]))
    import resource;print('time',round(time.process_time(),1),'s, memory',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB')
