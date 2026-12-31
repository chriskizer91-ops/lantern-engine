"""one picture of P1.   python3 frame.py T [T …]            → rough/P1/<frame>.jpg     python3 frame.py all [i/n]   every frame that is missing     python3 frame.py small   the whole part tiny
   Layers from far to near: the photographed wood of still 02 or the real wood of still 03 · blurred things · the moth · the plant · sparks. Each side is counted in the light of its own still, brought together on the screen's scale."""
import sys,os,math,time,json,numpy as np,cv2;H_='/home/user/lantern-engine/one_drop';sys.path[:0]=[H_+'/parts/P1',H_];OUT=H_+'/data/parts/P1/';ME=H_+'/parts/P1/'
import film,path as WAY,sparks,mix,kit,place as P0
from film import ss
PD=os.environ.get('PLANT','plant');MI=np.array([-1.,1,1]);lerp=lambda a,b,k:a+(b-a)*k;loglerp=lambda a,b,k:math.exp(lerp(math.log(a),math.log(b),k))
def curve(x,*P):
    """smooth line through (time, value) points"""
    t=[p[0] for p in P];return float(WAY.PI(t,[p[1] for p in P])(min(max(x,t[0]),t[-1])))
EV=lambda T:curve(T,(0,.98),(3.3,.98),(14.1,.80),(16.,.80),(23.,.80),(28.6,.80));LOOK=lambda T:dict(contrast=curve(T,(0,1.48),(3.3,1.48),(14.1,1.42),(28.1,1.45),(28.6,1.45)),colour=curve(T,(0,1.25),(14.1,1.25),(28.1,1.27),(28.6,1.27)),bloom=curve(T,(0,.06),(14.1,.06),(28.1,.07),(28.6,.07)),vignette=curve(T,(0,.10),(14.1,.10),(28.1,.14),(28.6,.14)))
EVW=2**.13
# ---------------------------------------------------------------- behind the flower: still 02's wood
_P={}
def photo(c,w,h):
    """a photograph at the end of the world, through the open lens"""
    if 'world' not in _P:_P['world']=kit.exr(H_+'/data/flower/maps/world.exr')
    I=_P['world'];hh,ww=I.shape[:2];r=c['ap']/c['foc']*(w/2/c['tan']);s=max(1.,r/13.);gw,gh=math.ceil(w/s),math.ceil(h/s);m=math.ceil(r/s)+2;x=((np.arange(-m,gw+m)+.5)*s/w-.5)*2*c['tan'];y=(.5*h/w-(np.arange(-m,gh+m)+.5)*s/w)*2*c['tan'];X,Y=np.meshgrid(x,y);R=c['R'];d=X[...,None]*R[0]+Y[...,None]*R[1]+R[2];d=d/np.linalg.norm(d,axis=-1,keepdims=True)*MI
    u=(.5-np.arctan2(d[...,1],d[...,0])/(2*math.pi))*ww-.5;v=(.5-np.arcsin(d[...,2])/math.pi)*hh-.5;Q=cv2.remap(I,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);Q=cv2.filter2D(Q,-1,mix.disc(r/s),borderType=cv2.BORDER_REPLICATE)
    A=np.array([[s,0,(-m+.5)*s-.5],[0,s,(-m+.5)*s-.5]]);return np.maximum(cv2.warpAffine(Q,A,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0)
def project(X,c,w,h):q=(np.asarray(X,float)*MI-(c['eye']-WAY.DROP)*1000)@c['R'].T;f=w/2/c['tan'];return w/2+q[0]/q[2]*f,h/2-q[1]/q[2]*f,q[2],f                       # X in mirrored millimetres of the plant
def lay_sprite(I,C,px,py,s,r,dim=1.,turn=0.):
    """lays the small picture C (premultiplied, 4 channels) so that its point (px,py) falls on the given place: see calls. s = picture points per sprite point, r = blur"""
    x,y,ax,ay=px;h,w=I.shape[:2];q=max(1.,r/9.);n=1/q;m=r+3;H,W=C.shape[:2];co,si=math.cos(turn)*s,math.sin(turn)*s;cor=np.array([[co*(u-ax)-si*(v-ay)+x,si*(u-ax)+co*(v-ay)+y] for u,v in((0,0),(W,0),(0,H),(W,H))]);x0,y0=np.floor(cor.min(0)-m);x1,y1=np.ceil(cor.max(0)+m)
    if x1<0 or y1<0 or x0>w or y0>h:return I
    gw,gh=max(2,math.ceil((x1-x0)*n)),max(2,math.ceil((y1-y0)*n))
    if gw*gh>4e6:return I
    A=np.array([[co*n,-si*n,(x-x0-co*ax+si*ay)*n-.5+.5*co*n-.5*si*n],[si*n,co*n,(y-y0-si*ax-co*ay)*n-.5+.5*si*n+.5*co*n]]);k=s*n;src=cv2.GaussianBlur(C,(0,0),.42/k) if k<.8 else C;L=cv2.warpAffine(src,A,(gw,gh),flags=cv2.INTER_LINEAR);L=mix.blurdisc(L,r*n)
    B=np.array([[q,0,x0+.5*q-.5],[0,q,y0+.5*q-.5]]);a,b,e,g=max(0,int(x0)),max(0,int(y0)),min(w,int(x1)+1),min(h,int(y1)+1)
    if e<=a or g<=b:return I
    B[0,2]-=a;B[1,2]-=b;L=np.clip(cv2.warpAffine(L,B,(e-a,g-b),flags=cv2.INTER_CUBIC if q>1 else cv2.INTER_LINEAR),0,None)*dim;I[b:g,a:e]=I[b:g,a:e]*(1-np.clip(L[...,3:],0,1))+L[...,:3];return I
def blur_at(c,z,f):return c['ap']*1000*abs(1/(c['foc']*1000)-1/z)*f
def far_things(I,c,g):
    if 'far' not in _P:z=np.load(OUT+'far.npz');_P['far']=[(z[f'c{i}'].astype(np.float32),z[f'o{i}'],z[f'p{i}']) for i in range(int(z['n']))]
    h,w=I.shape[:2];c2=WAY.at(WAY.T2)
    for C,o,P in sorted(_P['far'],key=lambda q:-q[2][1]):
        P=P*MI;x2,y2,z2,f2=project(P,c2,960,402);x,y,z,f=project(P,c,w,h)
        if z<30:continue
        I=lay_sprite(I,C,(x,y,x2-o[0],y2-o[1]),0,(f/z)/(f2/z2),blur_at(c,z,f),g)
    return I
def glints():
    if 'gl' not in _P:sys.path.append(H_+'/scenes/flower');import far;_P['gl']=far.glints();sys.path.pop()
    return _P['gl']
# ---------------------------------------------------------------- the moth
_mt=[(0,(143,800,43)),(1.7,(139,690,52)),(3.6,(112,455,50)),(5.6,(125,410,34)),(8,(165,540,50)),(11,(160,700,60)),(14.1,(143,800,43)),(16.4,(70,850,30)),(18.6,(-75,960,55)),(20.6,(-330,1350,150)),(22.6,(-820,2150,330)),(24.8,(-1650,3500,640)),(27,(-2500,5200,900))]
def moth_at(T):
    """millimetres, mirrored: it comes closer behind the drop, hangs in the air left of the flower in still 02, then crosses slowly behind it and away to the right, up to the wisteria"""
    from scipy.interpolate import CubicSpline
    if 'mt' not in _P:_P['mt']=CubicSpline([q[0] for q in _mt],np.array([q[1] for q in _mt],float))
    p=_P['mt'](min(T,27.));e=float(ss(.0,1.2,T));u=beat(T);return p+e*np.array([7*math.sin(T*2.1)+4*math.sin(T*3.7+1),0,9*math.sin(T*1.7+.5)-4*math.sin(.5)+3.*math.sin(6.283*u-.8)])
def beat(T):
    """how many wing beats so far: slow, with short glides; at the start the wings stand as in still 01"""
    if 'bt' not in _P:
        t=np.arange(0,30,.01);r=3.1*np.array([ss(.25,1.1,x) for x in t])*(.62+.38*np.sin(t*1.15+.4)+.25*np.sin(t*2.3+2));r=np.maximum(r,.35)*(t>.25)*(1-.85*np.exp(-((t-14.1)/.55)**2))*(1-.66*WAY.ss(7.5,9.3,t)*(1-WAY.ss(13.6,15.4,t)));i=1410;q=r[:i].sum()*.01;r=r*np.where(t<14.1,round(q)/q,1);_P['bt']=(t,2.6/12+np.concatenate([[0],np.cumsum(r[:-1])])*.01)       # a glide at 14.1 s, long slow beats while it is large in the picture, wings open as in still 02
    return float(np.interp(T,*_P['bt']))
def wings(T):
    if 'mo' not in _P:z=np.load(OUT+'moth.npz');_P['mo']=z['c'].astype(np.float32);_P['ms']=float(z['size'])
    C=_P['mo'];o=0
    for j in range(4):u=(beat(T+j/4*.5/24)%1)*12;i=int(u);k=u-i;o=o+(C[i]*(1-k)+C[(i+1)%12]*k)/4
    return o
TINT=np.array([.93,1.,.88],np.float32)
def moth_direct(I,c,T,dim=1.):
    h,w=I.shape[:2];P=moth_at(T);x,y,z,f=project(P,c,w,h)
    if z<60 or dim<=0:return I
    C=wings(T)*np.append(TINT,1).astype(np.float32);n=C.shape[0];return lay_sprite(I,C,(x,y,n/2,n/2),0,_P['ms']/n*f/z,blur_at(c,z,f),dim,.10*math.sin(T*.9)+.25*float(ss(16,21,T)))
def moth_in_drop(T):
    """the same moth seen through the drop: picture (premultiplied) in the drop's own fine grid"""
    if 'dr' not in _P:z=np.load(OUT+'dirs.npz');V=z['c'][...,:3]*2-1;ok=(z['c'][...,3]>.99)&(np.linalg.norm(V,axis=-1)>.9);_P['dr']=(V/np.maximum(np.linalg.norm(V,axis=-1,keepdims=True),1e-6),ok,float(z['x0']),float(z['y0']),float(z['k']))
    V,ok,*_=_P['dr'];P=moth_at(T);D=np.linalg.norm(P);m=P/D;k=V@m;t=D/np.maximum(k,.05);Q=V*t[...,None]-P;x=np.cross(m,[0,0,1.]);x/=np.linalg.norm(x);u=np.cross(x,m);C=wings(T);n=C.shape[0];s=n/_P['ms'];X=(n/2-(Q@x)*s-.5).astype(np.float32);Y=(n/2-(Q@u)*s-.5).astype(np.float32);C=C*np.append(TINT,1).astype(np.float32)
    O=cv2.remap(C,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);O[~ok|(k<.2)]=0;return O*.96
# ---------------------------------------------------------------- the plant
_K={}
def plant_key(T):
    if T not in _K:
        if len(_K)>3:_K.pop(min(_K))
        z=np.load(OUT+f'{PD}/{round(T*1000):05d}.npz');C=np.dstack([z['c'].astype(np.float32),z['a'].astype(np.float32)]);D=z['z'].astype(np.float32);a=np.clip((C[...,3]-.03)*1.03,0,1);N=np.zeros_like(D);Wt=np.zeros_like(D)
        for s in(1.2,4,14,50):g=.12**(math.log2(s+1));N+=g*cv2.GaussianBlur(D*a,(0,0),s);Wt+=g*cv2.GaussianBlur(a,(0,0),s)
        d=WAY.at(T)['d']*1000;Z=np.where(a>.6,D,(N+1e-7*d)/(Wt+1e-7));Z=cv2.GaussianBlur(Z,(0,0),1.5);_K[T]=(C,(Z/1000).astype(np.float32),WAY.at(T))
    return _K[T]
def plant_times():
    if 'pt' not in _P:_P['pt']=sorted(int(f[:-4])/1000 for f in os.listdir(OUT+PD) if f.endswith('.npz'))
    return _P['pt']
def plant(c,w,h,shift=None):
    """the plant with a clear background (premultiplied, 4 channels) and its distance, from the two key pictures around this moment"""
    Ts=plant_times();T=min(max(c['T'],Ts[0]),Ts[-1]);i=max(0,min(np.searchsorted(Ts,T,'right')-1,len(Ts)-2));a,b=Ts[i],Ts[i+1];la,lb=WAY.at(a)['w'],WAY.at(b)['w'];u=float(np.clip(math.log(WAY.at(T)['w']/la)/math.log(lb/la),0,1)) if lb>la*1.0001 else 0.;u=u*u*(3-2*u);O=0;Zo=0;Wt=0
    X,Y=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5);sx,sy=shift if shift is not None else (0,0);X=((X-sx)/w-.5)*2*c['tan'];Y=(.5*h/w-(Y-sy)/w)*2*c['tan'];ray=(X[...,None]*c['R'][0]+Y[...,None]*c['R'][1]+c['R'][2]);keys=[(a,1-u),(b,u)]
    if c['d']>.8 and c['d']<8:                                                                                                         # where the vine hangs now, and how far it hung from there in each key picture
        from scipy.spatial import cKDTree;import vine;N=vine.line(c['d']);Zq=cv2.resize(plant_key(keys[0][0])[1],(240,100),interpolation=cv2.INTER_AREA);Pq=c['eye']+cv2.resize(ray,(240,100),interpolation=cv2.INTER_AREA)*(Zq*c['d']/plant_key(keys[0][0])[2]['d'])[...,None];ds,ix=cKDTree(N).query(Pq);hang=(np.exp(-(ds/.035)**2)*np.clip(np.minimum(ix/12.,(259-ix)/12.),0,1))[...,None],ix
    else:hang=None
    for t,g in keys:
        C,Z,k=plant_key(t);mv=cv2.resize((hang[0]*(vine.line(k['d'])-N)[hang[1]]).astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR) if hang is not None else 0.;hh,ww=Z.shape;f=ww/2/k['tan'];z=np.full((h,w),c['d'],np.float32)
        for _ in range(4):
            P=c['eye']+ray*z[...,None]-k['eye']+mv;q=P@k['R'].T;mx=(ww/2+q[...,0]/q[...,2]*f-.5).astype(np.float32);my=(hh/2-q[...,1]/q[...,2]*f-.5).astype(np.float32);zk=cv2.remap(Z,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);z=(zk+(c['eye']-k['eye'])@k['R'][2]*-1.).astype(np.float32)
        g=(g+.002)*np.clip(np.minimum(np.minimum(mx+.5,ww-.5-mx),np.minimum(my+.5,hh-.5-my))/2,0,1)+1e-6+(.03*(1-float(ss(3.,4.3,T))) if t==a else 0);o=cv2.remap(C,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);O=O+g[...,None]*o;Zo=Zo+g*z;Wt=Wt+g          # what one key picture does not show comes from the other
    n=Wt;O=O/n[...,None];O[...,3]=np.clip(O[...,3],0,1);O[...,:3]=np.maximum(O[...,:3],0);return O,Zo/n
def breath(T,c,w):
    """a movement of air so light that only the nearest look shows it: how far each part of the plant moves, in points of the picture"""
    e=float(ss(.1,2.2,T))*w/960*curve(T,(0,5.2),(4,5.2),(8,3.),(14.1,1.1),(20,.5),(24,0),(29,0));mm=c['w']*1000/w
    def f(X,Y):x=(X-w/2)*mm;y=(Y-w*402/960/2)*mm;p=x*.16/(1+abs(mm)*6);return e*(.62*np.sin(.83*T+.2-p)+.38*np.sin(1.71*T+1.9-p*1.7)-.62*math.sin(.2)-.38*math.sin(1.9)),e*.42*(.6*np.sin(.97*T+2.1-p)+.4*np.sin(2.1*T+.4-p*1.5+y*.02)-.6*math.sin(2.1)-.4*math.sin(.4))
    return f
def spark01():
    """the two sparks of the sun on the drop, measured in still 01: place (mm from the middle), light"""
    if 'sp' not in _P:
        C=np.load(H_+'/data/flower/r/drop7.npy').astype(np.float32);o=[]
        for x0,x1,y0,y1 in((1060,1130,400,480),(815,860,330,385)):q=C[y0:y1,x0:x1].mean(-1);y,x=np.unravel_index(q.argmax(),q.shape);y+=y0;x+=x0;b=C[y-7:y+8,x-7:x+8];ring=np.median(np.concatenate([b[0],b[-1],b[:,0],b[:,-1]]),0);e=np.maximum(b-ring,0);o.append(((x+.5-960)*8.2/804,(y+.5-402)*8.2/804,e.sum((0,1))))
        _P['sp']=o
    return _P['sp']
# ---------------------------------------------------------------- everything together
MELT=(14.4,18.0);TONE=(16.6,23.6);WK=None
def woods(T,w,h):
    global WK
    if WK is None:WK=mix.Keys('woods')
    return mix.wood(T,WK,w,h,shaft=float(ss(math.log(1.6),math.log(6.),math.log(WAY.at(T)['d']))))
def behind02(c,T,w,h):
    I=photo(c,w,h);g=1-float(ss(14.8,17.6,T));I=far_things(I,c,g) if g>0 else I;r=np.random.default_rng(3);gl=[]
    for i,(q,rad,col,k) in enumerate(glints()):a=r.uniform(0,6.28);gl.append((q,rad,col,k,(1-float(ss(14.8+i*.35,17.6+i*.35,T)))*(1+.16*ss(0,1.5,T)*math.sin(T*r.uniform(.5,1.1)+a))))
    return sparks.rounds(I,c,gl)
def light(T,w=960,h=402,parts=None):
    c=WAY.at(T);ev=2**EV(T);k=float(ss(*MELT,T));tone=float(ss(*TONE,T));B=None;Zw=None;own=0.
    if tone<1:A=behind02(c,T,w,h)*ev
    if T>MELT[0]:
        Q,Zw,B,_,own=woods(T,w,h);Q=Q*EVW
        if tone<1:
            lp=lambda x:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(240,100),interpolation=cv2.INTER_AREA),(0,0),13),(w,h),interpolation=cv2.INTER_CUBIC);r=((np.maximum(lp(A),0)+.004)/(np.maximum(lp(Q),0)+.004))**(1-tone);Q=Q*r
    I=Q if k>=1 else A if k<=0 else A*(1-k)+Q*k
    md=1-float(ss(24.4,26.4,T));I=moth_direct(I.astype(np.float32).copy(),c,T,md) if md>0 else I
    f=breath(T,c,w);X,Y=np.meshgrid(np.arange(w,dtype=np.float32)+.5,np.arange(h,dtype=np.float32)+.5);sh=f(X,Y);p,zp=plant(c,w,h,sh)
    if T<10:                                                                                                                         # the moth in the drop
        V,ok,x0,y0,kk=(moth_in_drop(T),*_P['dr'][1:]);c0=WAY.at(0.);s=c0['w']/c['w']*(w/960)/kk;L=V if s*2>1 else cv2.GaussianBlur(V,(0,0),.42/s);M=np.array([[s,0,w/2+(x0-480*kk)*s-.5+.5*s],[0,s,h/2+(y0-201*kk)*s-.5+.5*s]]);L=cv2.warpAffine(L,M,(w,h),flags=cv2.INTER_LINEAR);L=cv2.remap(L,(X-.5-sh[0]).astype(np.float32),(Y-.5-sh[1]).astype(np.float32),cv2.INTER_LINEAR);p[...,:3]=p[...,:3]*(1-L[...,3:]*p[...,3:])+L[...,:3]
    a=np.clip(p[...,3:],0,1);C=np.maximum(p[...,:3],0)*ev;kg=float(ss(17.5,25.5,T))
    if kg>0:                                                                                                                          # with distance the flower takes on the light it has in still 03 (its petals get more sun there, a little yellower), and the leaves step back
        l=C.max(-1,keepdims=True)+1e-6;gold=mix.sm(.08,.40,(C[...,:1]-C[...,1:2])/l);C=C*(1+kg*(gold*np.array([1.35,1.75,1.5])-(1-gold)*.46)).astype(np.float32)
    if T>15:xw=mix.points(zp.astype(np.float32),c)[...,0][...,None];b=mix.sm(-.74,-.50,xw);a=a*b;C=C*b*(1-.40*(1-mix.sm(-.30,-.14,xw)))                          # the vine is lost among the leaves on the great trunk
    if B is not None:Fo,To=mix.lay(np.full((h,w),c['d'],np.float32),B);C=C*To[...,None]+Fo*a*EVW;g=mix.sm(.10,.30,zp-Zw)[...,None];a=a*(1-g);C=C*(1-g)
    gone=float(ss(26.2,27.4,T));a=a*(1-gone);C=C*(1-gone);I=I*(1-a)+C;I=np.ascontiguousarray(I.astype(np.float64))
    if T<21:sparks.beads(I,c,T,ev*(1-float(ss(17.,21.,T))),f)
    # the spark on the drop: true light in 01, eighteen times lifted in 02, one point of light in 03
    q=(w/(c['w']*1000)/(1920/(8.2*1920/804)))**2;t=T;tr=1+float(ss(0,.8,T))*(.16*math.sin(5.1*T)+.12*math.sin(8.3*T+1)+.09*math.sin(13.7*T+2));lift=loglerp(1.,18.,float(ss(3.,14.1,T)));kf=float(ss(17.,27.,T));px=w/(c['w']*1000)
    for i,(xm,ym,E) in enumerate(spark01()):
        if i and T>12:continue
        L=np.array(E)*q*lift*ev;L=np.exp(np.log(L)*(1-kf)+np.log(np.array([1.,.86,.62])*10*EVW*(w/1920)**2)*kf) if i==0 else L*(1-float(ss(9,12,T)));x,y=w/2+xm*px,h/2+ym*px
        if T>14.1:x_,y_,_,_=project([0,0,0],c,w,h);x,y=x_+xm*px,y_+ym*px
        s=f(x,y);L=L*(1-gone);kit.splat(I,[x+s[0]],[y+s[1]],[L*tr],max(.62,.8*min(1.,px/49)+.25)*w/960 if w>=960 else .6)
    if T>18 and gone<1:                                                                                                               # the glow round the flower (halo of scenes/woods/mist.py)
        x,y,_,_=project((P0.FLOWER+np.array([0,0,.012])-WAY.DROP)*1000*MI,c,w,h);hk=float(ss(18.5,26.,T))*(1-gone)*mix.K['halo']*EVW*(w/1920)**2;s_=w/1920*(WAY.D3/c['d'])**.45;[kit.splat(I,[x],[y],np.array([c_])*hk*(WAY.D3/c['d'])**.45,q_*s_) for q_,c_ in((5.,(26.,16.5,4.2)),(13.,(52.,31.,9.)),(38.,(90.,52.,20.)))]
    return I,c
def picture(T,w=960,h=402):
    I,c=light(T,w,h);return film.look(I,0.,**LOOK(T))
if __name__=='__main__':
    a=sys.argv[1:];cv2.setNumThreads(int(os.environ.get('HEAVY_CORES',2)))
    if a[0]=='all':                                                                                                                     # all [from to] [again] [i/n]: every frame that is missing (again: or older than the code); stops after nine and a half minutes, run again to go on
        lo,hi=(float(a[1]),float(a[2])) if len(a)>2 else(-1,99);i,n=map(int,a[-1].split('/')) if '/' in a[-1] else(0,1);F=[f for f in film.span('P1') if f%n==i and lo<=film.at(f)<hi and not(film.have('P1',f) and ('again' not in a or os.path.getmtime(film.path('P1',f))>max(map(os.path.getmtime,(ME+'frame.py',ME+'mix.py')))))];t0=time.time()
        for f in F:
            film.save('P1',f,picture(film.at(f)))
            if time.time()-t0>570:print('time is up');break
        print(len(F),'asked',round(time.time()-t0),'s')
    elif a[0]=='small':
        os.makedirs(OUT+'small',exist_ok=True)
        for T in np.arange(float(a[1]) if len(a)>1 else 0,float(a[2]) if len(a)>2 else 28.6,float(a[3]) if len(a)>3 else 1/6):cv2.imwrite(f'{OUT}small/{round(T*1000):05d}.jpg',picture(T,240,100)[...,::-1])
    else:
        os.makedirs(OUT+'look',exist_ok=True)
        for T in map(float,a):t=time.time();cv2.imwrite(f'{OUT}look/{round(T*1000):05d}.png',picture(T)[...,::-1]);print(T,round(time.time()-t,2),'s',flush=True)
