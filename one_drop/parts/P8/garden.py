"""from the first lenses of the eye (227.6) to the end: the moth, the flower, the drop. picture(T) → linear light at 960 x 402"""
from sparks import *;import glob
TLIFT=248.10                                                                                                        # the moth leaves the flower
def osc(t,f,ph=0.):return math.sin(2*math.pi*f*t+ph)
# ---------------------------------------------------------------- what moves
def swing(T):
    """the flower after the moth has gone: it springs up, and comes to rest"""
    t=T-TLIFT;a=0. if t<=0 else .030*math.exp(-t/1.35)*math.sin(2*math.pi*1.02*t)*ss(0,.12,t);b=0. if t<=0 else .018*math.exp(-t/1.5)*math.sin(2*math.pi*.8*t+.4)*ss(0,.25,t);k=.0022*ss(TLIFT-.6,TLIFT-.15,T)*(1-ss(TLIFT,TLIFT+.15,T))*osc(T,6.);q=1-ss(255.,257.3,T);return (a+k)*q,b*q
def plantD(P,T):
    a,b=swing(T)
    if a==0 and b==0:return 0.
    A=V(100.,0,30.);q=P-A;w=(lambda x:x*x*(3-2*x))(np.clip((92.-P[...,0])/45.,0,1));return np.stack([(-a*q[...,2])*w*-1,(b*-q[...,0])*w,(-a*q[...,0])*w],-1)
def dropD(P,T):
    t=T-TLIFT
    if t<=0:return 0.
    q=(1-ss(255.4,257.5,T))*ss(0,.15,t);j=.34*math.exp(-t/3.)*osc(t,3.9)*q;s=.05*math.exp(-t/2.4)*osc(t,5.2,1.)*q;low=np.clip((2.1-P[...,2])/3.6,0,1.2);return np.stack([j*low**1.3,0*low,-s*low*3.6],-1)
FEEL=[(V(-4.95,-1.6,2.55),0.),(V(-3.6,1.4,3.1),1.7)]                                                                # where the two feelers grow, near and far
def feelerD(P,T,far):
    B,ph=FEEL[far];a=.030*osc(T,.31,ph)+.018*osc(T,.83,2*ph+1)+.010*osc(T,1.9,ph)*max(0,osc(T,.23,ph));b=.030*osc(T,.27,ph+2)+.014*osc(T,.71,ph);a*=1-ss(246.8,247.1,T);q=P-B;return np.stack([a*q[...,2],b*q[...,0],-a*q[...,0]],-1)
def woolD(P,T):
    """a breath of air in the wool: a slow wave that runs through it, and the moth breathing"""
    x,y,z=P[...,0],P[...,1],P[...,2];u=.034*np.sin(1.9*x+1.1*z-2*math.pi*.42*T)+.022*np.sin(3.7*z-1.3*x+2*math.pi*.63*T);v=.026*np.sin(2.3*z+1.7*x-2*math.pi*.5*T+1);k=(.55+.45*osc(T,.11))*ss(math.log(1.2),math.log(4.),lh(T));away=np.clip((np.hypot(np.hypot(x-E[0],y-E[1]),z-E[2])-1.75)/1.6,0,1);return np.stack([u*k*away,0*u,v*k*away],-1)
def breathD(T):return V(.02*osc(T,.55),0,.045*osc(T,.55,.6))*ss(math.log(1.8),math.log(7.),lh(T))*(1-ss(246.8,247.1,T))
def wingD(P,T):
    a=.010*osc(T,.37)+.006*osc(T,.9,1.)+.012*ss(246.2,246.9,T)*osc(T,8.7);q=P-V(-10.,0,0);return np.stack([0*q[...,0],a*np.hypot(q[...,0],q[...,2]),0*q[...,0]],-1)
class Rich(Key):
    """a key that knows which of its pixels belong to feelers, wool, flower …"""
    def __init__(s,*a,foot0=None,**k):
        super().__init__(*a,**k);X=s.X;b=lambda m:cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2);s.foot=foot(s.h) if foot0 is None and s.leg==1 else V(0,0,0);y=s.P[...,1];s.m={};K9=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11));shut=lambda m:cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,K9)>0
        for n,m in dict(near=shut((X==2)&(y<.4)),far=shut((X==2)&(y>=.4)),wool=np.isin(X,(1,6))&~shut(X==2),wing=X==3,step=X==7,plant=(X==10)|(X==11),drop=X==11,moth=np.isin(X,(1,2,3,4,5,6,7))).items():
            if m.any():s.m[n]=(m.astype(np.float32) if n in('plant','drop') else b(m))[...,None]
    def moved(s,T):
        D=np.zeros_like(s.P);m=s.m;P=s.P
        if 'near' in m:D+=m['near']*feelerD(P,T,0)
        if 'far' in m:D+=m['far']*feelerD(P,T,1)
        if 'wool' in m:D+=m['wool']*woolD(P,T)
        if 'wing' in m:D+=m['wing']*wingD(P,T)
        if 'moth' in m:D+=m['moth']*breathD(T)
        if 'step' in m:D+=m['step']*(foot(h(T))-s.foot)
        if 'plant' in m and T>TLIFT-.7:D+=m['plant']*plantD(P,T)
        if 'drop' in m and T>TLIFT:D+=m['drop']*dropD(P,T)
        return D
# ---------------------------------------------------------------- the keys
SPARK=V(1.40,-.9,-.387)                                                                                             # the sun in the drop
def nospark(I,c,r=9.):
    """takes the sun's spark out of the picture (it is drawn afresh, or it would flicker) → light taken, in this picture's pixels"""
    h_,w=I.shape[:2];R=frame_of(c);q=R@(SPARK-c['eye']);f=w/2/math.tan(math.radians(c['fov'])/2);x,y=w/2+q[0]/q[2]*f,h_/2-q[1]/q[2]*f;r=max(3.5,r*w/1920*8./c['h']) if c['h']<30 else 3.;m=int(r*2+4);x0,x1,y0,y1=int(x)-m,int(x)+m+1,int(y)-m,int(y)+m+1
    if x0<0 or y0<0 or x1>w or y1>h_:return I,0.,(x,y)
    b=I[y0:y1,x0:x1];l=b.mean(-1);med=cv2.medianBlur(l.astype(np.float32),5);med=cv2.GaussianBlur(np.minimum(l,cv2.medianBlur(np.minimum(l,med*1.3+.02).astype(np.float32),5)),(0,0),1.);Y,X=np.mgrid[y0:y1,x0:x1];g=(np.hypot(X+.5-x,Y+.5-y)<r*1.6)&(l>med*1.5+.05);k=np.where(g,med/np.maximum(l,1e-6),1.)[...,None];I=I.copy();I[y0:y1,x0:x1]=b*k;return I,(b*(1-k)).sum((0,1)),(x,y)
def _load():
    L={0:[],1:[],2:[]};npy=lambda n:np.load(OUTD+n+'.npy').astype(np.float32);g=lambda p:np.load(HERE+'/data/'+p)[:,::-1].astype(np.float32)
    def add(legs,run,h_,img=None,rank=0.,**k):
        f=f'{K_}{run}/{name(legs[0],h_)}'
        if not os.path.exists(f+'.npz'):MISS.append(f);return
        I=None if img is not None else kit.exr(f+'.exr')[:,::-1].copy();z=np.load(f+'.npz');P=(z['P'][:,::-1]*np.array([-1,1,1],np.float32)).copy();X=z['I'][:,::-1].copy();c=camh(legs[0],h_);J,e,xy=nospark(img if img is not None else I,c)
        for l in legs:L[l].append(Rich(legs[0],h_,P,X,J,rank=rank,**k));L[l][-1].took=e;L[l][-1].xy=xy
    for h_ in KEYS[0]:add([0],'K',h_)
    for h_ in KEYS[1]:add([1],'K',h_)
    for h_ in KEYS[2]:add([2],'K',h_)
    add([0,1],'P14',8.,np.maximum(npy('14_moth_eye')-g('moth/r/eye2_glints.npy'),0),1.);add([1],'P14b',120.,np.maximum(npy('14b_moth_on_flower')-g('moth/r/whole2_glints.npy'),0),1.);add([2],'P01',8.2,np.maximum(npy('01_drop')-g('flower/r/drop_glints.npy'),0),1.)
    k=next((q for q in L[1] if q.rank>0 and q.h>100),None)
    if k is not None:                                                                                                   # still 14b serves the flower without the moth too: everywhere but where the moth is
        import copy;n=copy.copy(k);m=np.isin(k.X[PAD:-PAD,PAD:-PAD],(1,2,3,4,5,6,7)).astype(np.uint8);m=cv2.GaussianBlur(cv2.dilate(m,np.ones((15,15),np.uint8)).astype(np.float32),(0,0),3.);n.only=1-m;n.m={a:b for a,b in k.m.items() if a in('plant','drop')};L[2].append(n)
    for l in L:L[l].sort(key=lambda k:k.l)
    _tiny_load(L[2]);return L
KEY=None;MISS=[]
def keys(leg):
    global KEY
    if KEY is None:KEY=_load()
    return KEY[leg]
def weights(L,l,reach=.42):
    """→ [(key, weight)] for the two keys on either side, and [(finished still, how much it lies over them)]"""
    N=[k for k in L if k.rank==0];S=[(k,1-ss(.04,reach,abs(l-k.l))) for k in L if k.rank>0];x=np.array([k.l for k in N]);o=[]
    if len(N)>1:i=int(np.clip(np.searchsorted(x,l)-1,0,len(x)-2));t=np.clip((l-x[i])/(x[i+1]-x[i]),0,1);t=t*t*(3-2*t);o=[(N[i],max(1-t,.004)),(N[i+1],max(t,.004))]
    elif len(N):o=[(N[0],1.)]
    return o,[(k,s) for k,s in S if s>.002]
def blend(L,w,c,T):
    under,over=w;o=np.zeros((H,W,3),np.float32);g=np.zeros((H,W),np.float32);far=np.zeros((H,W),np.float32);seen_=np.zeros((H,W),np.float32)
    if not(over and over[0][1]>=.9999 and c['h']<=over[0][0].h*1.0005 and not hasattr(over[0][0],'only')):
        for k,a in under:I,e,Q_,Z,(u,v)=carry(k,c,k.moved(T));q=a*e*Q_;seen_=np.maximum(seen_,Q_*((u>0)&(u<1)&(v>0)&(v<1)));o+=I*q[...,None];g+=q;far+=q*(Z>c['d']+300)
        o/=np.maximum(g,1e-12)[...,None];far/=np.maximum(g,1e-12)
    for k,s in over:
        I,e,Q_,Z,(u,v)=carry(k,c,k.moved(T));z=c['h']/k.h-1;m=float(np.clip(2.6*z,.003,.28));f=lambda q,m:np.clip(np.minimum(q,1-q)/m,0,1);b=np.minimum(f(u,m),f(v,min(.45,m*1.7)))*(e>0);b=(b*b*(3-2*b)).astype(np.float32)
        if hasattr(k,'only'):b=b*cv2.remap(k.only,(u*k.w-.5).astype(np.float32),(v*k.h_-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        q1=s*b*np.minimum(Q_*1.02,1);p=q1/(q1+(1-s*b)*np.minimum(g,1)*1.+(1-s*b)*2e-5+1e-9);o=o*(1-p)[...,None]+I*p[...,None];far=far*(1-p)+p*(Z>c['d']+300);seen_=np.maximum(seen_*(1-p),Q_*p)
    bad=np.clip((.06-seen_)/.05,0,1)                                                                                        # nobody has seen this place: the soft wood behind goes on
    if (bad>0).any():
        q=np.where(seen_>.06,seen_*(.0005+far),0).astype(np.float32);F=0;N=0
        for sg in(6,20,60):F=F+(6/sg)**4*cv2.GaussianBlur(o*q[...,None],(0,0),sg);N=N+(6/sg)**4*cv2.GaussianBlur(q,(0,0),sg)
        F=F/np.maximum(N,1e-20)[...,None];b=cv2.GaussianBlur(bad.astype(np.float32),(0,0),1.)[...,None];o=o*(1-b)+F*b;far=np.maximum(far,b[...,0])
    return o.astype(np.float32),far.astype(np.float32)
E01=None
def sunspark(I,c,T,k=1.):
    """the sun mirrored in the drop, small and very bright; from far away lifted, as in the stills"""
    global E01
    if E01 is None:E01=nospark(np.load(OUTD+'01_drop.npy').astype(np.float32),camh(2,8.2))[1]/4.                                                   # still 01 has 4 pixels for one of ours
    P=SPARK+plantD(SPARK,T)+dropD(SPARK,T);R=frame_of(c);q=R@(P-c['eye']);f=W/2/math.tan(math.radians(c['fov'])/2);x,y=W/2+q[0]/q[2]*f,H/2-q[1]/q[2]*f
    if not(-9<x<W+9 and -9<y<H+9):return I
    lift=(max(c['h'],8.2)/8.2)**.819;t=T-TLIFT;tw=1+(.45*math.exp(-t/2.5)*osc(t,5.1)*(1-ss(255.5,257.3,T))+.13*osc(T,.55)*osc(T,.23,1.)*(1-ss(257.6,258.7,T)) if t>0 else .06*osc(T,.9));e=np.asarray(E01)*(8.2/c['h'])**2*lift*k*tw;return kit.splat(I,[x],[y],e[None],.80)
# ---------------------------------------------------------------- the moth in the air, the falling dew, the tiny moth in the drop
SWAP=(247.08,247.36)
def flying(I,T,k=1.):
    """lays the moth (fly.py) over the picture"""
    f=f'{K_}fly/{round(T*24)}.npz'
    k*=1-ss(251.15,251.68,T)
    if k<=0 or not os.path.exists(f):return I
    z=np.load(f);c,a,o=z['c'].astype(np.float32),z['a'].astype(np.float32),z['o'];n,m=a.shape
    if n<4:return I
    if n*m>400:c=cv2.GaussianBlur(c,(0,0),.7);a=cv2.GaussianBlur(a,(0,0),.7)
    s=I[o[1]:o[1]+n,o[0]:o[0]+m];s[:]=s*(1-k*np.clip(a,0,1))[...,None]+k*c;return I
def _dew():
    r=np.random.default_rng(12);i=np.where((~MO)&(FARR==0)&(Q[:,0]<70)&(Q[:,0]>-25)&(Q[:,2]>-60)&(seen(1,math.log(120.))>.5))[0];i=r.choice(i,16,replace=False);return Q[i]-V(0,.5,.6),TLIFT+.05+np.sort(r.gamma(1.6,.28,16)),r.uniform(.45,1.1,16)
FALL=_dew()
def falling(I,c,T):
    """beads shaken off: they fall as water falls (9.8 m a second more every second), so each is a short bright line"""
    R=frame_of(c);f=W/2/math.tan(math.radians(c['fov'])/2)
    for p,t0,r in zip(*FALL):
        t=T-t0
        if t<-.02 or t>.35:continue
        u=np.clip(t+np.linspace(-.5,.5,60)*.5/24,0,None);X=p+plantD(p,t0)-np.stack([0*u,0*u,4905.*u*u],1);q=(X-c['eye'])@R.T;x=W/2+q[:,0]/q[:,2]*f;y=H/2-q[:,1]/q[:,2]*f;kit.splat(I,x,y,np.tile(np.array([1.,.72,.42])*r*r*10.*(120/c['h'])**1.2/60,(60,1)),.75)
    return I
TINY=None
P1F=None
def _p1():
    """part 1 draws the same moth through the same drop: its functions, with this part's flight"""
    global P1F
    if P1F is None:
        keep={k:sys.modules.pop(k) for k in('path','sparks','frame','mix') if k in sys.modules};old=list(sys.path);sys.path[:0]=[HERE+'/parts/P1']
        try:import frame as P1F_;P1F=P1F_
        finally:
            for k in('path','sparks','frame','mix'):sys.modules.pop(k,None)
            sys.modules.update(keep);sys.path[:]=old
        P1F.moth_at=mothmid;P1F.beat=mothbeat
    return P1F
_mm=None
def mothmid(T):
    """where the moth is, as part 1 counts (mirrored). Once it is out of the picture it turns about once on the left, still to be seen in the drop, and comes to its place in still 01"""
    global _mm;import fly
    if T<251.6:return (E+fly.where(T))*V(-1,1,1)
    if _mm is None:
        from scipy.interpolate import CubicSpline;t=[251.4,251.6,252.8,254.,255.2,256.4,257.4];p=[E+fly.where(251.4),E+fly.where(251.6),V(-205.,640.,74.),V(-262.,560.,26.),V(-182.,585.,-18.),V(-128.,715.,14.),V(-143.,800.,43.)];_mm=CubicSpline(t,np.array(p),bc_type=('not-a-knot',(1,np.zeros(3))))
    t=min(T,257.4);w=1-ss(256.,257.4,T);return (_mm(t)+w*ss(251.6,252.4,T)*V(3.*math.sin(T*2.3),0,4.5*math.sin(6.283*mothbeat(T)-.8)))*V(-1,1,1)
def mothbeat(T):
    """wing beats: they slow down and stop where still 01 has them (2.6 of 12)"""
    x=min(T,257.4)-257.4;return 2.6/12+3.*x-(1.9*x if x>-1 else 0) if x>-1 else 2.6/12+5.6*(x+1)-1.1
def tiny(I,c,T):
    """the moth upside down inside the drop. From 257.4 on it is the one of still 01 itself"""
    if T<248.5:return I
    P=_p1();q=ss(256.9,257.45,T) if TINY is not None else 0.;R=frame_of(c);f=W/2/math.tan(math.radians(c['fov'])/2)
    if q<1:
        O=P.moth_in_drop(T);_,_,x0,y0,kk=P._P['dr'];g=(R@(V(0,0,0)+plantD(V(0,0,0),T)-c['eye']));X0,Y0=W/2+g[0]/g[2]*f,H/2-g[1]/g[2]*f;s=8.2/c['h']/kk*(160/c['d'])/(160/c['d']);O=cv2.GaussianBlur(O,(0,0),max(.01,.42/s)) if s<.9 else O;M=np.float32([[s,0,X0+(x0-480*kk)*s-.5+.5*s],[0,s,Y0+(y0-201*kk)*s-.5+.5*s]]);j=dropD(V(0,0,0),T);j=np.zeros(3) if np.ndim(j)==0 else j;M[0,2]+=j[0]*f/c['d'];M[1,2]-=j[2]*f/c['d'];L=cv2.warpAffine(O,M,(W,H),flags=cv2.INTER_LINEAR);k=(1-q)*ss(248.5,249.6,T);I=I*(1-np.clip(L[...,3:],0,1)*k)+L[...,:3]*k
    if q>0:
        D=TINY;s=8.2/c['h']*.5;p=V((1014.-960)*8.2/804,0,-(437.5-402)*8.2/804);g=R@(p-c['eye']);x,y=W/2+g[0]/g[2]*f,H/2-g[1]/g[2]*f;n,m=D.shape[:2];w=cv2.warpAffine(cv2.GaussianBlur(D,(0,0),.8),np.float32([[s,0,x-.5*s-.5+.5*s-s*(m-1)/2.],[0,s,y-.5*s-.5+.5*s-s*(n-1)/2.]]),(W,H),flags=cv2.INTER_LINEAR);I=np.maximum(I+w*q,0)
    return I.astype(np.float32)
def _tiny_load(L):
    """takes the small moth out of still 01 (a picture without it lies in P01c) and keeps it as a loose piece"""
    global TINY
    f=f'{K_}P01c/{name(2,8.2)}.exr';k=next((q for q in L if q.rank>0 and abs(q.h-8.2)<.1),None)
    if k is None or not os.path.exists(f):return
    C=cv2.resize(kit.exr(f)[:,::-1].copy(),(1920,804),interpolation=cv2.INTER_CUBIC);x0,x1,y0,y1=973,1055,397,478;a=k.img[y0:y1,x0:x1].copy();c=C[y0:y1,x0:x1];Y,X=np.mgrid[y0:y1,x0:x1];m=(1-sm_((np.hypot((X-1014)/36.,(Y-437)/36.)-.62)/.38))[...,None].astype(np.float32);TINY=((a-c)*m).astype(np.float32);k.img[y0:y1,x0:x1]=a-TINY
sm_=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def flower(T,c):
    """the flower without the moth"""
    L=keys(2);return finish(*blend(L,weights(L,math.log(c['h'])),c,T),c,2,T,0.)
def finish(I,far,c,leg,T,moth=1.):
    G=np.zeros((H,W,3),np.float32);GF=G.copy();D=np.zeros_like(Q)
    if T>TLIFT-.7:D=np.where(MO[:,None]|(FARR[:,None]>0),0.,plantD(Q,T))
    t=T-TLIFT;tw=1+.12*np.sin(RND[:,0]*6.28+T*2*math.pi*(.3+.9*RND[:,1]));tw=tw*(1+(1.1*math.exp(-t/1.2)*np.sin(RND[:,2]*6.28+t*2*math.pi*(2+3*RND[:,3])) if t>0 else 0));tw=np.clip(tw,0,2.6);tw=1+(tw-1)*(1-ss(257.6,258.7,T));tw[FARR>0]=1.
    draw(G,c,leg,D,tw*(FARR==0),moth=moth);draw(GF,c,leg,D,(FARR>0)*1.);return I+G+GF*cv2.GaussianBlur(far,(0,0),.8)[...,None]
def picture(T):
    leg=legof(T);c=cam(T);x=ss(*SWAP,T)
    if x<1:
        L=[k for k in keys(1) if k.rank>0 and k.h>100] if leg==2 else keys(leg);I=finish(*blend(L,weights(L,math.log(c['h'])) if leg<2 else ([],[(L[0],1.)]),c,T),c,min(leg,1),T)
    if x>0:F=flying(flower(T,c),T);I=F if x>=1 else I*(1-x)+F*x
    I=falling(I,c,T);I=tiny(I,c,T);return sunspark(I,c,T)
if __name__=='__main__':
    for t in sys.argv[2:]:T=float(t);J=film.look(picture(T),**look(T));cv2.imwrite(f'{sys.argv[1]}/g_{T:.2f}.png',J[...,::-1])
