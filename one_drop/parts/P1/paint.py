"""P1 at full size: one finished frame from the key pictures.   (FILM=final)
   python3 parts/P1/paint.py T [T …] [dir=look]            single pictures → data/parts/P1/<dir>/<T*1000>.png
   python3 parts/P1/paint.py all [from to] [again] [i/n]   the frames of the part that are missing → final/P1/ ; stops after nine and a half minutes, run again to go on
   far to near: the photographed wood of still 02 or the real wood · blurred things · flower and moth (flora.py) · sparks. the parts that are cheap and unchanged come from frame.py, the approved rough version"""
import sys,os,math,time,glob,numpy as np,cv2;os.environ.setdefault('FILM','final');H_='/home/user/lantern-engine/one_drop';sys.path[:0]=[H_+'/parts/P1',H_]
import frame as F0,film,path as WAY,still as ST,surf,sparks,kit,mix,place as P0
from film import ss
OUT=surf_dir=os.environ.get('ONEDROP_DATA',H_+'/data')+'/parts/P1/';FL=OUT+'f/'+os.environ.get('FLORA','flora')+'/';MI=F0.MI
FV=np.array([1.,1,1])
def rounds(I,c,far,drift=0):
    """sparks.rounds for any size: the soft edge of a light may be wider than three points"""
    h,w=I.shape[:2];eye=sparks.eye_mm(c);f=w/2/c['tan'];Rm=np.stack([-c['R'][0]*MI,c['R'][1]*MI,c['R'][2]*MI])
    for q,r,col,k,g in far:
        p=(q-eye)@Rm.T;z=p[2];X=w/2-p[0]/z*f;Y=h/2-p[1]/z*f;b=c['ap']*1000*abs(1/(c['foc']*1000)-1/z)*f;m=max(1.2,b);soft=max(1.2,1.5*r/z*f);R=m+soft*.55+2
        if not(-R<X<w+R and -R<Y<h+R) or g<=0:continue
        L=np.array(col)*k*math.pi*r*r*f*f/z/z*g;x0,x1,y0,y1=max(0,int(X-R)),min(w,int(X+R+1)),max(0,int(Y-R)),min(h,int(Y+R+1))
        if x1<=x0 or y1<=y0:continue
        yy,xx=np.mgrid[y0:y1,x0:x1];dx=(xx+.5-X)/m;dy=(yy+.5-Y)/m;q_=np.hypot(dx,dy);cx=(X-w/2)/(w/2)*.62;cy=(Y-h/2)/(w/2)*.62;s=lambda t:t*t*(3-2*t);D=s(np.clip((1-q_)*m/soft+.5,0,1))*(.86+.42*np.minimum(q_,1)**6)*np.clip((1.17-np.hypot(dx+cx,dy+cy))*m*.8*min(1.,2/soft)+.5,0,1);I[y0:y1,x0:x1]+=(D/(math.pi*m*m))[...,None]*L
    return I
sparks.rounds=rounds
# ---------------------------------------------------------------- flower and moth: pictures from flora.py carried to the camera of the moment
class Key:
    def __init__(s,l,T):
        C,a,z,(x0,y0,W,H)=surf.load(FL+f'{l}{round(T*1000):05d}.exr');h,w=a.shape;s.l,s.T=l,T;s.c=WAY.at(T);s.x0,s.y0,s.W,s.H=x0,y0,W,H;s.over=W/round(1920*W/1920) if 0 else None
        s.C=np.dstack([C,a]).astype(np.float32);ok=(a>.55)&(z>0);q=ok.astype(np.float32);N=np.zeros((h,w),np.float32);M=N.copy()                 # a smooth sheet of distances that goes on beyond every edge
        Zl=np.where(ok,np.log(np.maximum(z,1.)),0).astype(np.float32);d=math.log(s.c['d']*1000)
        for sg,k in((2.,1.),(8.,.03),(30.,1e-3),(110.,3e-5)):
            r=max(1,int(sg/2.5));f=lambda A:cv2.resize(cv2.GaussianBlur(cv2.resize(A,(max(2,w//r),max(2,h//r)),interpolation=cv2.INTER_AREA) if r>1 else A,(0,0),sg/r),(w,h),interpolation=cv2.INTER_LINEAR);N+=k*f(Zl*q);M+=k*f(q)
        s.Z=np.exp((N+1e-7*d)/(M+1e-7)).astype(np.float32)
_K={}
def key(l,T):
    k=(l,T)
    if k not in _K:
        for q in [q for q in _K if q[0]==l][:-3]:_K.pop(q)
        _K[k]=Key(l,T)
    return _K[k]
_T={}
def times(l):
    if l not in _T:_T[l]=sorted(t for t in (int(os.path.basename(f)[1:-4])/1000 for f in glob.glob(FL+l+'[0-9]*.exr')) if str(t) not in os.environ.get('SKIP','').split(','))          # SKIP: for tests, a key that is held back
    return _T[l]
OVER=1.08
def moved(l,P,T,Tk):
    """how far (mm) a thing at P has gone since the moment of the key"""
    if l=='P':return None
    D=np.zeros_like(P);dB=ST.breathD(T)-ST.breathD(Tk);D+=dB
    if l in 'NF':k='NF'.index(l);D+=ST.feelerD(P,T,k)-ST.feelerD(P,Tk,k)
    if l in 'BM':D+=ST.woolD(P,T)-0
    return D
def hang(P,c,k):
    """the long vine is lifted slowly towards the shoot of still 03 while it shrinks (vine.py): what lies near it has moved this far since the key"""
    import vine;from scipy.spatial import cKDTree;N=(vine.line(c['d'])-WAY.DROP)*1000;M=(vine.line(k.c['d'])-WAY.DROP)*1000;gh,gw=P.shape[:2];q=P[4::8,4::8];ds,ix=cKDTree(N).query(q);g=(np.exp(-(ds/38.)**2)*np.clip(np.minimum(ix/12.,(259-ix)/12.),0,1))[...,None];return cv2.resize((g*(N-M)[ix]).astype(np.float32),(gw,gh),interpolation=cv2.INTER_LINEAR)
def carry(k,c,w,h,sh,T):
    """the key as this camera sees it"""
    n=2;gw,gh=w//n+1,h//n+1;X=(np.arange(gw)*n+.5*n).astype(np.float32);Y=(np.arange(gh)*n+.5*n).astype(np.float32);X,Y=np.meshgrid(X,Y);sx,sy=sh(X,Y) if sh else (0,0);x=((X-sx)/w-.5)*2*c['tan'];y=(.5*h/w-(Y-sy)/w)*2*c['tan'];R=c['R'];ray=x[...,None]*R[0]+y[...,None]*R[1]+R[2];eye=(c['eye']-WAY.DROP)*1000;ek=(k.c['eye']-WAY.DROP)*1000;Rk=k.c['R'];f=k.W/2/(k.c['tan']*OVER);z=np.full((gh,gw),c['d']*1000,np.float64);dz=float((c['eye']-k.c['eye'])@R[2]*1000)
    D=None
    for i in range(5):
        P=eye+ray*z[...,None];D=moved(k.l,P,T,k.T) if k.l!='P' else D
        if k.l=='P' and i==2 and .8<c['d']<8:D=hang(P,c,k)
        q=((P if D is None else P-D)-ek)@Rk.T;mx=(k.W/2+q[...,0]/q[...,2]*f-k.x0-.5).astype(np.float32);my=(k.H/2-q[...,1]/q[...,2]*f-k.y0-.5).astype(np.float32)
        if i<4:z=cv2.remap(k.Z,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-dz
    A=np.array([[1/n,0,(.5-.5*n)/n],[0,1/n,(.5-.5*n)/n]]);u=lambda M:cv2.warpAffine(M.astype(np.float32),A,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);mx,my=u(mx),u(my)
    C=k.C;m=(w/c['w'])/(k.W/(k.c['w']*OVER))
    if m<.93:                                                                                                          # much smaller than it was drawn: first soften, or fine lines would flicker
        ys,xs=np.where(C[...,3]>.004);C=np.zeros_like(C);e=int(4/m);b=slice(max(0,ys.min()-e),ys.max()+e),slice(max(0,xs.min()-e),xs.max()+e);C[b]=cv2.GaussianBlur(k.C[b],(0,0),.44*math.sqrt(1/m/m-1))
    o=cv2.remap(C,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0);hh,ww=k.C.shape[:2];e=np.clip(np.minimum(np.minimum(mx+.5,ww-.5-mx),np.minimum(my+.5,hh-.5-my))/6,0,1);return o,e.astype(np.float32),u(z)
def layer(l,c,w,h,sh,T):
    """→ light and cover, distance: from the two keys around this moment"""
    Ts=times(l)
    if not Ts:return None
    t=min(max(T,Ts[0]),Ts[-1]);i=max(0,min(int(np.searchsorted(Ts,t,'right'))-1,len(Ts)-1));a=Ts[i];b=Ts[min(i+1,len(Ts)-1)];la,lb,l_=[WAY.at(q)['w'] for q in(a,b,t)];u=float(np.clip(math.log(l_/la)/math.log(lb/la),0,1)) if lb>la*1.0001 else float(np.clip((t-a)/max(b-a,1e-6),0,1));u=u*u*(3-2*u);O=0;Zo=0;W=0
    for q,g in((a,1-u),(b,u)):
        if g<=0 or(b==a and u>0 and g<1):continue
        o,e,z=carry(key(l,q),c,w,h,sh,T);g=g*e+1e-6;O=O+g[...,None]*o;Zo=Zo+g*z;W=W+g
    O=O/W[...,None];O[...,3]=np.clip(O[...,3],0,1);O[...,:3]=np.maximum(O[...,:3],0);return O,(Zo/W).astype(np.float32)
def flora(c,w,h,sh,T):
    """→ the flower alone and the moth alone (each light × cover, cover), what the moth's near side hides of the flower, distances"""
    P,zp=layer('P',c,w,h,sh,T);Z=[zp]
    if times('B') and (not times('M') or T<times('M')[0]-1e-3):
        B,zb=layer('B',c,w,h,sh,T);F,_=layer('F',c,w,h,sh,T);N,_=layer('N',c,w,h,sh,T);m=B+(1-B[...,3:])*F;pn=1-N[...,3:];P=P*pn;m=m*pn+N
    else:m,zb=layer('M',c,w,h,sh,T)
    return P,zp,m,zb
def moth_sparks(I,c,T,scale,sh):
    """dew on the moth that catches the sun"""
    if 'ms' not in F0._P:
        z=np.load(H_+'/data/parts/P8/sparks.npz') if not os.path.exists(OUT+'moth_sparks.npz') else np.load(OUT+'moth_sparks.npz');k=z['m'];F0._P['ms']=(z['q'][k].astype(float),z['s'][k].astype(float),np.maximum(z['v'][0][k],0)*.6+.4*np.maximum(z['v'][1][k],0));F0._P['mr']=np.random.default_rng(8).random((k.sum(),4))
        F0._P['mq']=[np.zeros(k.sum(),bool)]*2
        if times('N') and times('N')[0]<.01:                                                                          # which of them sit on the feelers: those move with them
            o=[]
            for l in 'NF':kk=key(l,times(l)[0]);p=(F0._P['ms'][0]-(kk.c['eye']-WAY.DROP)*1000)@kk.c['R'].T;f=kk.W/2/(kk.c['tan']*OVER);x=np.clip(kk.W/2+p[:,0]/p[:,2]*f-kk.x0,0,kk.C.shape[1]-1).astype(int);y=np.clip(kk.H/2-p[:,1]/p[:,2]*f-kk.y0,0,kk.C.shape[0]-1).astype(int);o.append(cv2.dilate(kk.C[...,3],np.ones((9,9),np.uint8))[y,x]>.4)
            F0._P['mq']=o
    Q,S,v=F0._P['ms'];r=F0._P['mr'];h,w=I.shape[:2];Q=Q+sum(F0._P['mq'][i][:,None]*ST.feelerD(Q,T,i) for i in(0,1));q=(Q+ST.breathD(T)-(c['eye']-WAY.DROP)*1000)@c['R'].T;f=w/2/c['tan'];x=w/2+q[:,0]/q[:,2]*f;y=h/2-q[:,1]/q[:,2]*f;tw=1+.35*np.sin(r[:,0]*6.28+T*6.28*(.2+.7*r[:,1]));L=S*(f*f/(q**2).sum(1)*v*tw)[:,None]*scale;b=c['ap']*1000*np.abs(1/(c['foc']*1000)-1/q[:,2])*f
    k=(x>-20)&(x<w+20)&(y>-20)&(y<h+20)&(v>.02);x,y,L,b=x[k],y[k],L[k],b[k]
    if sh:sx,sy=sh(x,y);x=x+sx;y=y+sy
    kit.splat(I,x,y,L,np.sqrt(.62**2+(b*.5)**2));return I
MOTHLAST=22.                                                                                                          # from here on the moth is the same picture, growing smaller
def far_moth(c,w,h,T):
    """the moth from far away: its last large picture, carried and softened. → light × cover, cover, distance"""
    t=[q for q in times('M') if q<=MOTHLAST+.6][-1];o,_,z=carry(key('M',t),c,w,h,None,T);o[...,3]=np.clip(o[...,3],0,1);o[...,:3]=np.maximum(o[...,:3],0);return o,z
def light(T,w=1920,h=804,parts=None):
    c=WAY.at(T);ev=2**F0.EV(T);k=float(ss(*F0.MELT,T));tone=float(ss(*F0.TONE,T));B=None;Zw=None;EVW=F0.EVW;dL=math.log(c['d'])
    if tone<1:A=F0.behind02(c,T,w,h)*ev
    if T>F0.MELT[0]:
        import weald;Q,Zw,B,_=weald.wood(T,w,h,c,shaft=float(ss(math.log(1.6),math.log(6.),dL)),layers='FWTIH' if T>25.3 else 'FWTI',fade=dict(H=float(ss(25.3,26.5,T))));Q=Q*EVW
        if tone<1:                                                                                                    # the new wood first borrows the broad light and colour of the photograph
            lp=lambda x:cv2.resize(cv2.GaussianBlur(cv2.resize(x.astype(np.float32),(240,100),interpolation=cv2.INTER_AREA),(0,0),13),(w,h),interpolation=cv2.INTER_CUBIC);q=((np.maximum(lp(A),0)+.004)/(np.maximum(lp(Q),0)+.004))**(1-tone);Q=Q*q
    I=(Q if k>=1 else A if k<=0 else A*(1-k)+Q*k).astype(np.float32)
    sh=F0.breath(T,c,w);X,Y=np.meshgrid(np.arange(w,dtype=np.float32)+.5,np.arange(h,dtype=np.float32)+.5);far=T>MOTHLAST+.3
    if far:P,zp=layer('P',c,w,h,sh,T);m,zm=far_moth(c,w,h,T)
    else:P,zp,m,zm=flora(c,w,h,sh,T)
    if T>2.6:import weald;P=weald.glide(P,zp/1000,c);m=weald.glide(m,zm/1000,c)
    C=P[...,:3]*ev;a=P[...,3:];mC=m[...,:3]*ev;ma=m[...,3:];kg=float(ss(17.5,25.5,T));gone=float(ss(26.2,27.4,T))
    if kg>0:                                                                                                          # with distance the flower takes on the light it has in still 03 (its petals get more sun there, a little yellower), and the leaves step back
        l=C.max(-1,keepdims=True)+1e-6;gold=mix.sm(.08,.40,(C[...,:1]-C[...,1:2])/l);C=C*(1+kg*(gold*np.array([1.35,1.75,1.5])-(1-gold)*.46)).astype(np.float32);mC=mC*(1+kg*np.array([.55,.62,.42],np.float32))
    if T>15:                                                                                                          # the vine is lost among the leaves on the great trunk
        x=((X/w-.5)*2*c['tan']);xw=(c['eye'][0]+zp/1000*(x*c['R'][0][0]+((.5*h/w-Y/w)*2*c['tan'])*c['R'][1][0]+c['R'][2][0]))[...,None];b=mix.sm(-.74,-.50,xw);a=a*b;C=C*b*(1-.40*(1-mix.sm(-.30,-.14,xw)))
    if B is not None:
        Fo,To=mix.lay(np.full((h,w),c['d'],np.float32),B);Fo=Fo*EVW;C=C*To[...,None]+Fo*a;mC=mC*To[...,None]+Fo*ma;g=mix.sm(.10,.30,zp/1000-Zw)[...,None];a=a*(1-g);C=C*(1-g)
    a=a*(1-gone);C=C*(1-gone)
    if far:a=a*(1-ma);C=C*(1-ma)                                                                                      # near by, flower and moth were cut out by each other; from far away the moth simply lies in front
    I=I*np.clip(1-a-ma,0,1)+C+mC;I=np.ascontiguousarray(I.astype(np.float64))
    if T<21:
        q=ev*(1-float(ss(17.,21.,T)));J=np.zeros_like(I);sparks.beads(J,c,T,q,sh);J*=1-np.clip(cv2.GaussianBlur(ma[...,0]*(zm<c['d']*1000-1.5),(0,0),1.)*1.6,0,1)[...,None];I+=J;moth_sparks(I,c,T,q,sh)
    # the spark on the drop: true light in 01, eighteen times lifted in 02, one point of light in 03
    q=(w/(c['w']*1000)/(1920/(8.2*1920/804)))**2;t=T;tr=1+float(ss(0,.8,T))*(.16*math.sin(5.1*T)+.12*math.sin(8.3*T+1)+.09*math.sin(13.7*T+2));lift=F0.loglerp(1.,18.,float(ss(3.,14.1,T)));kf=float(ss(17.,27.,T));px=w/(c['w']*1000)
    for i,(xm,ym,E) in enumerate(F0.spark01()):
        if i and T>12:continue
        L=np.array(E)*q*lift*ev;L=np.exp(np.log(L)*(1-kf)+np.log(np.array([1.,.86,.62])*10*EVW*(w/1920)**2)*kf) if i==0 else L*(1-float(ss(9,12,T)));x,y=w/2+xm*px,h/2+ym*px
        if T>14.1:x_,y_,_,_=F0.project([0,0,0],c,w,h);x,y=x_+xm*px,y_+ym*px
        s=sh(x,y);kit.splat(I,[x+s[0]],[y+s[1]],[L*(tr if gone==0 else 1+(tr-1)*(1-gone))],max(.62,.8*min(1.,px/98)+.25) if T<14 else .75)
    if T>18:                                                                                                          # the glow round the flower (halo of scenes/woods/mist.py)
        x,y,_,_=F0.project((P0.FLOWER+np.array([0,0,.012])-WAY.DROP)*1000*MI,c,w,h);hk=float(ss(18.5,26.,T))*mix.K['halo']*EVW*(w/1920)**2;s_=w/1920*(WAY.D3/c['d'])**.45;[kit.splat(I,[x],[y],np.array([c_])*hk*(WAY.D3/c['d'])**.45,q_*s_) for q_,c_ in((5.,(26.,16.5,4.2)),(13.,(52.,31.,9.)),(38.,(90.,52.,20.)))]
    return I,c
def small_moth():
    """the moth as a small clean picture for part 2 → data/parts/P1/moth_small.npy (light × cover and cover, in the units of still 03's own light, without mist), .png (to look at), .json (where it stands)"""
    import json;T=20.6;t=min(times('M'),key=lambda q:abs(q-T));k=key('M',t);C=np.clip(k.C,0,None);a=C[...,3];ys,xs=np.where(a>.02);x0,x1,y0,y1=xs.min()-6,xs.max()+7,ys.min()-6,ys.max()+7;f=k.W/2/(k.c['tan']*OVER);q=(WAY.DROP-k.c['eye'])@k.c['R'].T;X,Y=k.W/2+q[0]/q[2]*f-k.x0,k.H/2-q[1]/q[2]*f-k.y0;pxmm=f/q[2]/1000
    C=C[y0:y1,x0:x1].copy();C[...,:3]*=2**F0.EV(28.1)/F0.EVW*np.array([1.55,1.62,1.42],np.float32);np.save(OUT+'moth_small.npy',C.astype(np.float16));c=WAY.at(28.1);g=960/c['tan'];q=(WAY.DROP-c['eye'])@c['R'].T;u,v=960+q[0]/q[2]*g,402-q[1]/q[2]*g;p=g/q[2]/1000
    r=C[...,:3]/np.maximum(C[...,3:],1e-3);J=film.look(r*(C[...,3:]>.02),kit_ev:=.13,contrast=1.45,colour=1.27,bloom=0,vignette=0);cv2.imwrite(OUT+'moth_small.png',np.dstack([J[...,::-1],(np.clip(C[...,3],0,1)*255).round().astype(np.uint8)]))
    d=dict(size=[C.shape[1],C.shape[0]],drop_in_picture=[round(float(X-x0),2),round(float(Y-y0),2)],points_per_mm=round(float(pxmm),4),at_28_1=dict(drop_in_frame=[round(float(u),2),round(float(v),2)],points_per_mm=round(float(p),4),scale=round(float(p/pxmm),4),moth_points=[round(C.shape[1]*p/pxmm,1),round(C.shape[0]*p/pxmm,1)]));json.dump(d,open(OUT+'moth_small.json','w'),indent=1);print(d)
def picture(T,w=1920,h=804):I,c=light(T,w,h);return film.look(I,0.,**F0.LOOK(T))
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if '=' not in x];k=dict(x.split('=') for x in sys.argv[1:] if '=' in x);cv2.setNumThreads(int(os.environ.get('HEAVY_CORES',2)))
    if a[0]=='moth':small_moth();sys.exit()
    if a[0]=='all':
        lo,hi=(float(a[1]),float(a[2])) if len(a)>2 and '/' not in a[1] else(-1,99);i,n=map(int,a[-1].split('/')) if '/' in a[-1] else(0,1);F=[f for f in film.span('P1') if (f//12)%n==i and lo<=film.at(f)<hi and('again' in a or not film.have('P1',f))];t0=time.time()
        for f in F:
            film.save('P1',f,picture(film.at(f)))
            if time.time()-t0>570:print('time is up');break
        print(len(F),'asked',round(time.time()-t0),'s')
    else:
        d=OUT+k.get('dir','look')+'/';os.makedirs(d,exist_ok=True)
        for T in map(float,a):t=time.time();cv2.imwrite(f"{d}{k.get('pre','')}{round(T*1000):05d}.png",picture(T,int(k.get('w',1920)),round(int(k.get('w',1920))*804/1920))[...,::-1]);print(T,round(time.time()-t,2),'s',flush=True)
