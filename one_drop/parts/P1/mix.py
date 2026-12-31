"""the wood of P1 at any moment: light of the surfaces (from the key pictures) + fresh mist and beams + his Tower + the blur of the lens. numbers of the look: K of scenes/woods/mist.py, as in still 03"""
import sys,os,glob,math,numpy as np,cv2;H_='/home/user/lantern-engine/one_drop';sys.path[:0]=[H_+'/parts/P1',H_+'/scenes/woods',H_]
from numba import njit,prange;import path as WAY,place as P0,mist as M
K=dict(M.K);DW=M.DW;OUT=H_+'/data/parts/P1/';sm=M.sm_;SUN=P0.SUN
SC=np.array([K['sunr'],K['sung'],K['sunb']])*K['sun'];SK=np.array([K['sr'],K['sg'],K['sb']])*K['sky'];FLL=np.array([K['fr'],K['fg'],K['fb']])*K['fill'];EXT=math.exp(-K['att']*.045*30)
def points(dep,c):
    """picture + distances → places in the wood"""
    h,w=dep.shape;x=((np.arange(w)+.5)/w-.5)*2*c['tan'];y=(.5*h/w-(np.arange(h)+.5)/w)*2*c['tan'];X,Y=np.meshgrid(x.astype(np.float32),y.astype(np.float32));R=c['R'].astype(np.float32);return c['eye'].astype(np.float32)+dep[...,None]*(X[...,None]*R[0]+Y[...,None]*R[1]+R[2])
def in3(P):
    """where still 03 shows these places: x,y in its 1920 x 804 points, distance ahead"""
    q=(P-WAY.EYE3)@WAY.R3.T;z=np.maximum(q[...,2],.05);return 960+q[...,0]/z*P0.FPX,402-q[...,1]/z*P0.FPX,q[...,2]
def surface(L,dep,c,alb=None,nor=None):
    """the finishing touches of still 03 (one shaft on the flower, quiet wet leaves, a shaded corner …), told as places in the wood so that they stay where they are"""
    k=K;P=points(np.minimum(dep,95),c);al,rho=M.off_axis(P);px,py,z3=in3(P);u=(px-960)/1920;v=(402-py)/1920
    su=L['sun']*SC*EXT*M.shade(k,al,rho)[...,None]*(1-k['corner']*(1-sm(-.5+60/1920,-.5+230/1920,u))*(1-sm(-.12,-.05,v)))[...,None]
    hero=(np.linalg.norm(P-P0.FLOWER,axis=-1)<.09)[...,None];dF=np.hypot(px-.478*1920,py-.515*804)[...,None];cap=np.where(hero,12.,k['soft']+(6.-k['soft'])*sm(200,460,dF));su=np.where(hero,su*k['hero']*np.array([1.25,k['hg'],k['hb']]),su);lu=su.max(-1,keepdims=True);kn=cap*.5;su=su*(np.where(lu<kn,lu,kn+kn*(1-np.exp(-(lu-kn)/kn)))/np.maximum(lu,1e-6))
    q=su+L['sky']*SK+L['air']*(k['afar']+(k['air']-k['afar'])*(1-sm(13,30,z3)))[...,None]+L['fill']*FLL+L['rim']*SC*EXT*k['rim']
    if alb is not None:
        lum=q.mean(-1).astype(np.float32);med=cv2.medianBlur(lum,3);hot=lum>7*med+.8;q=np.where(hot[...,None],q*(med/np.maximum(lum,1e-6))[...,None],q);q=M.denoise(q,alb*np.where(dep>94,0,1)[...,None],nor)
    return q.astype(np.float32)
# ---------------------------------------------------------------- mist
@njit(parallel=True,cache=True,fastmath=True)
def _march(eye,Rr,tan,asp,gx,gy,zn,D,E,X,land,T,k,rnd,e3,z3,dr):
    """for every cell of the view: how much of it the sun reaches (V), how thick the mist is (S). dr: how far the mist has drifted"""
    nz=len(zn)-1;V=np.zeros((gy,gx,nz),np.float32);S=np.zeros((gy,gx,nz),np.float32);nm=D.shape[0];dh,dw=D.shape[1:];thick,low,hs,wisp,near=k
    for j in prange(gy):
        for i in range(gx):
            for q in range(nz):
                a0=zn[q];a1=zn[q+1];vs=0.;ss=0.
                for m in range(nm):
                    r0=rnd[(i*7+j*13+q*3+m*17)&4095];r1=rnd[(i*11+j*5+q*29+m*31+77)&4095];r2=rnd[(i*3+j*23+q*7+m*5+991)&4095];x=((i+r0)/gx-.5)*2*tan;y=(.5-(j+r1)/gy)*2*tan*asp;z=a0+(a1-a0)*r2;p0=eye[0]+z*(x*Rr[0,0]+y*Rr[1,0]+Rr[2,0]);p1=eye[1]+z*(x*Rr[0,1]+y*Rr[1,1]+Rr[2,1]);p2=eye[2]+z*(x*Rr[0,2]+y*Rr[1,2]+Rr[2,2])
                    a=p0-E[m,0];b=p1-E[m,1];c=p2-E[m,2];u=a*E[m,3]+b*E[m,4]+c*E[m,5];v=a*E[m,6]+b*E[m,7]+c*E[m,8];d=a*E[m,9]+b*E[m,10]+c*E[m,11];px=int(dw/2+u/X*dw);py=int(dh/2-v/X*dw);vs+=1. if(px<0 or px>=dw or py<0 or py>=dh) else(1. if d<D[m,py,px]+.04 else 0.)
                x=((i+.5)/gx-.5)*2*tan;y=(.5-(j+.5)/gy)*2*tan*asp
                for f in(.3,.7):
                    z=a0+(a1-a0)*f;p0=eye[0]+z*(x*Rr[0,0]+y*Rr[1,0]+Rr[2,0]);p1=eye[1]+z*(x*Rr[0,1]+y*Rr[1,1]+Rr[2,1]);p2=eye[2]+z*(x*Rr[0,2]+y*Rr[1,2]+Rr[2,2])
                    li=min(max(int((p0+60)/.25),0),land.shape[0]-1);lj=min(max(int((p1+12)/.25),0),land.shape[1]-1);h=max(p2-land[li,lj],0.);far=(p0-e3[0])*z3[0]+(p1-e3[1])*z3[1]+(p2-e3[2])*z3[2]
                    n0=p0+dr[0];n1=p1+dr[1];n2=p2+dr[2];n=M._n3(n0*.22,n1*.16,n2*.55,T)+.5*M._n3(n0*.55+3,n1*.4,n2*1.3,T)+.25*M._n3(n0*1.3,n1*.9+7,n2*3.1,T);t9=min(max((far-4.)/13.,0.),1.);t9=t9*t9*(3-2*t9);ss+=.5*max(0.,thick+low*math.exp(-h/hs))*math.exp(wisp*1.6*n)*(near+(1-near)*t9)
                V[j,i,q]=vs/nm;S[j,i,q]=ss
    return V,S
_G=None
def _ground():
    global _G
    if _G is None:
        s=np.load(DW+'sun_y.npz');x=np.arange(-60,60,.25);y=np.arange(-12,96,.25);La=P0.land(x[:,None],y[None],False).astype(np.float32);r=np.random.default_rng(4);T=r.random((64,64,64)).astype(np.float32);_G=(s['d'].astype(np.float32),s['e'],float(s['X']),La,T,r.random(4096))
    return _G
def drift(T):return np.array([.085,.03,-.035])*(WAY.T3-T)*(1-0*T)                     # metres: a slow breath of air from the left; nothing at 28.1 s, where the mist lies as in still 03
def beams(c,gx=224,nz=100,shaft=1.):
    """light the mist sends to the eye up to each depth (F) and how much of what lies behind gets through (Tr)"""
    k=K;D,E,X,La,Tn,rnd=_ground();asp=804/1920;gy=round(gx*asp);zn=np.concatenate([[0],np.geomspace(1.2,K['far'],nz)]);R=c['R'];V,S=_march(c['eye'],R,c['tan'],asp,gx,gy,zn,D,E,X,La,Tn,(k['thick'],k['low'],k['hs'],k['wisp'],k['near']),rnd,WAY.EYE3,WAY.R3[2],drift(c['T']))
    V=np.stack([cv2.GaussianBlur(V[...,q],(0,0),.7) for q in range(nz)],-1);x=((np.arange(gx)+.5)/gx-.5)*2*c['tan'];y=(.5-(np.arange(gy)+.5)/gy)*2*c['tan']*asp;Xg,Yg=np.meshgrid(x,y);d=Xg[...,None]*R[0]+Yg[...,None]*R[1]+R[2];ln=np.linalg.norm(d,axis=-1);d/=ln[...,None];co=d@SUN;hg=lambda g:(1-g*g)/(4*np.pi*(1+g*g-2*g*co)**1.5);ph=(.62*hg(k['g'])+.38*hg(.2))[...,None]
    dz=np.diff(zn)[None,None]*ln[...,None];zm=(zn[1:]+zn[:-1])/2;P=c['eye']+(d*ln[...,None])[...,None,:]*zm[None,None,:,None];at=np.exp(-k['att']*.045*np.clip(40-P@SUN,0,60)).astype(np.float32)
    n4=5;b4=0;sh4=0                                                                                                          # the shaft is thinner than a cell is deep: asked five times inside each
    for q in range(n4):zq=zn[:-1]+(q+.5)/n4*np.diff(zn);al,rho=M.off_axis(c['eye']+(d*ln[...,None])[...,None,:]*zq[None,None,:,None]);b4=b4+np.exp(-(rho/k['sw'])**2)*M.sm_(-2.6,-.3,al)*(1-M.sm_(4,9,al))*shaft/n4;sh4=sh4+M.shade(k,al,rho)/n4
    V=V*sh4;e4=k['shaft']*b4;V=(S*np.maximum(V,b4)+e4)/np.maximum(S+e4,1e-9);S=S+e4
    px,_,z3=in3(P);a=np.cross(SUN,[0,0,1.]);a/=np.linalg.norm(a);e=np.cross(a,SUN);n=P0.fbm(P@a*.28+3.1,P@e*.55+1.7,5,3);g=sm(k['gx0'],k['gx0']+70,px)*(1-sm(k['gx1']-60,k['gx1'],px))*sm(20,40,z3)*k['gap'];V=V*np.clip(1-g*(1.0+2.2*n),0,1)
    ex=S*dz;tau=np.cumsum(ex,-1);Tr=np.exp(-tau);Tm=np.exp(-(tau-ex*.5));w=Tm*(1-np.exp(-ex));V=(V*at).astype(np.float32);f=gx/480*WAY.TAN[2]/c['tan'];soft=np.stack([cv2.GaussianBlur(V[...,q],(0,0),max(1.*gx/480,f*26*1.6*6/(zm[q]+3))) for q in range(nz)],-1);soft=cv2.GaussianBlur(soft.reshape(gy*gx,nz),(0,0),sigmaX=5*nz/170,sigmaY=.01).reshape(gy,gx,nz)
    sun=SC;amb=np.array([k['ar'],k['ag'],k['ab']])*k['amb'];hgt=np.clip(P[...,2]/6,0,1);A=(w*V*ph)[...,None]*sun*k['beam']+(w*soft)[...,None]*sun*k['scatter']*.08+(w*(.75+.5*hgt))[...,None]*amb;return np.cumsum(A,2).astype(np.float32),Tr.astype(np.float32),zn
def lay(dep,B):F,Tr,zn=B;h,w=dep.shape;return M.lay(np.ascontiguousarray(dep.astype(np.float32)),F,Tr,math.log(zn[1]),math.log(zn[2]/zn[1]),zn[1],w,h)
_TW=None
def tower(c,w,h):
    """his Honeysuckle Tower, always in the same direction"""
    global _TW
    if _TW is None:z=np.load(DW+f"tower_{int(K['yaw'])}.npz");_TW=[cv2.resize(z[q].astype(np.float32),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for q in 'as']
    I,L=_TW;R=WAY.R3;pit=math.asin(R[2,2]);v=math.tan(math.radians(K['tx']))*R[0]+math.tan(math.radians(-K['ty'])-pit)*R[1]+R[2];q=c['R']@v;f=w/2/c['tan'];px,y0=w/2+q[0]/q[2]*f,h/2-q[1]/q[2]*f;sc=f/(K['km']*1000)/4.*2;MM=np.array([[sc,0,px-I.shape[1]/2*sc],[0,sc,y0-262*4*sc/2]]);g=lambda A:cv2.GaussianBlur(cv2.warpAffine(cv2.GaussianBlur(A,(0,0),.45/sc) if sc<.8 else A,MM,(w,h),flags=cv2.INTER_LINEAR),(0,0),.9*w/1920);return g(I),g(L)
# ---------------------------------------------------------------- between two key pictures
@njit(cache=True,fastmath=True)
def _throw(C,Z,ex,Ra,ta,Rb,eb,tb,w,h,O,Wt,Zb,bw,tol):
    """every point of key C goes to its place in the new view; what is behind something nearer is left out"""
    H,W=Z.shape;n=C.shape[2];fa=W/2/ta;fb=w/2/tb;X=np.empty((H,W,3),np.float32);D=np.full((h,w),1e9,np.float32)
    for y in range(H):
        for x in range(W):
            z=Z[y,x];u=(x+.5-W/2)/fa*z;v=(H/2-y-.5)/fa*z
            p0=ex[0]+u*Ra[0,0]+v*Ra[1,0]+z*Ra[2,0]-eb[0];p1=ex[1]+u*Ra[0,1]+v*Ra[1,1]+z*Ra[2,1]-eb[1];p2=ex[2]+u*Ra[0,2]+v*Ra[1,2]+z*Ra[2,2]-eb[2]
            a=p0*Rb[0,0]+p1*Rb[0,1]+p2*Rb[0,2];b=p0*Rb[1,0]+p1*Rb[1,1]+p2*Rb[1,2];c=p0*Rb[2,0]+p1*Rb[2,1]+p2*Rb[2,2]
            if c<.05:X[y,x,2]=-1;continue
            xx=w/2+a/c*fb-.5;yy=h/2-b/c*fb-.5;X[y,x,0]=xx;X[y,x,1]=yy;X[y,x,2]=c;i=int(math.floor(xx+.5));j=int(math.floor(yy+.5))
            if 0<=i<w and 0<=j<h and c<D[j,i]:D[j,i]=c
    for y in range(H):
        for x in range(W):
            c=X[y,x,2]
            if c<0:continue
            xx=X[y,x,0];yy=X[y,x,1];i0=int(math.floor(xx));j0=int(math.floor(yy));fx=xx-i0;fy=yy-j0
            for j in(j0,j0+1):
                for i in(i0,i0+1):
                    if 0<=i<w and 0<=j<h:
                        g=(fx if i>i0 else 1-fx)*(fy if j>j0 else 1-fy)
                        if g<.001 or c>D[j,i]*(1+tol)+.02:continue
                        g*=bw;Wt[j,i]+=g;Zb[j,i]+=g*c
                        for q in range(n):O[j,i,q]+=g*C[y,x,q]
def clean(D):
    """moss lets single rays slip through: their distances are wrong"""
    D=np.where(D<.05,cv2.medianBlur(D,5),D);m=cv2.medianBlur(D,5);o=(D>1.07*m)&(D<3.4*m)&(D<60);return np.where(o&(cv2.blur(o.astype(np.float32),(3,3))<.6),m,D).astype(np.float32)
def snap(D,n=3):
    """at an edge a point is either on the near thing or on the far one, never floating between them"""
    k=np.ones((n,n),np.uint8);a=np.log(np.maximum(cv2.erode(D,k),.05));b=np.log(np.maximum(cv2.dilate(D,k),.05));d=np.log(np.maximum(D,.05));return np.where(b-a>.16,np.exp(np.where(d-a<b-d,a,b)),D).astype(np.float32)
_RT=None
def like03(C,D,k):
    """the last key pictures and still 03 were not drawn with the same care: each place in the wood gets the light still 03 gives it, broadly"""
    global _RT
    if _RT is None:
        f=OUT+'like03.npy'
        if not os.path.exists(f):return C
        _RT=np.load(f)
    x,y,z=in3(points(np.minimum(D,95),k));g=cv2.remap(_RT,(x/4-.5).astype(np.float32),(y/4-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);return C*np.where((z>.5)[...,None],g,1.)
def pool(C,D,k):
    """the upper pool ends at a row of stones: near them the mirrored mist grows dim, or from close by it looks like a pale rock"""
    s=1-float(sm(24.6,27.4,k['T']))
    if s<=0:return C
    P=points(np.minimum(D,95),k);m=np.exp(-((P[...,2]+.17)/.16)**4)*sm(5.6,5.9,P[...,1])*(1-sm(10.5,13,P[...,1]))*sm(.8,1.3,P[...,0])*s;return C*(1-cv2.GaussianBlur((m*(.62+.26*(1-sm(7.2,8.8,P[...,1])))).astype(np.float32),(0,0),1.5))[...,None]
class Keys:
    """key pictures in a folder, two of them open at a time"""
    def __init__(s,folder,size=1530):s.f={int(os.path.basename(p)[:-4])/1000:p for p in glob.glob(OUT+folder+'/*.npz')};s.T=sorted(s.f);s.c={};s.size=size
    def get(s,T):
        if T not in s.c:
            if len(s.c)>3:s.c.pop(min(s.c))
            z=np.load(s.f[T]);C,D=z['c'].astype(np.float32),z['z'].astype(np.float32);D=np.minimum(D,400);h,w=D.shape;up=s.size/w;D=clean(D);C=np.asarray(like03(pool(C,D,WAY.at(T)),D,WAY.at(T)),np.float32);W,H=round(w*up),round(h*up);s.c[T]=(np.maximum(cv2.resize(C,(W,H),interpolation=cv2.INTER_CUBIC),0),snap(np.exp(cv2.resize(np.log(np.maximum(D,.05)),(W,H),interpolation=cv2.INTER_LINEAR)),3 if up<1.2 else 5 if up<2.2 else 7),WAY.at(T))
        return s.c[T]
    def view(s,c,w,h,tol=.06):
        T=min(max(c['T'],s.T[0]),s.T[-1]);i=max(0,min(np.searchsorted(s.T,T,'right')-1,len(s.T)-2));a,b=s.T[i],s.T[i+1];la,lb=WAY.at(a)['w'],WAY.at(b)['w'];u=np.clip(math.log(WAY.at(T)['w']/la)/math.log(lb/la),0,1);u=float(u*u*(3-2*u));O=np.zeros((h,w,3),np.float32);Wt=np.zeros((h,w),np.float32);Z=np.zeros((h,w),np.float32)
        L=[]
        for t,g in((a,1-u),(b,u)):
            C,D,k=s.get(t);o=np.zeros((h,w,3),np.float32);wt=np.zeros((h,w),np.float32);zb=np.zeros((h,w),np.float32);_throw(C,D,k['eye'],k['R'],k['tan'],c['R'],c['eye'],c['tan'],w,h,o,wt,zb,1.,tol);m=np.maximum(wt,1e-6);L.append((o/m[...,None],np.where(wt>0,zb/m,1e9),np.clip(wt/((s.size/w)**2*.40),0,1)**2,g))
        near=np.minimum(*[np.where(q[2]>.25,q[1],1e9) for q in L])                                                    # what stands nearer hides what the other key picture still sees behind it
        for o,z,full,g in L:g=((g+.004)*full+1e-5*(full>0))*np.where(z>near*1.10,.004,1.);O+=o*g[...,None];Z+=np.minimum(z,400)*g;Wt+=g
        hole=Wt<1e-7;O/=np.maximum(Wt,1e-9)[...,None];Z/=np.maximum(Wt,1e-9)
        if hole.any():m=(~hole).astype(np.float32);bl=lambda A:cv2.GaussianBlur(A,(0,0),4);wm=np.maximum(bl(m),1e-4);O=np.where(hole[...,None],bl(O*m[...,None])/wm[...,None],O);Z=np.where(hole,bl(Z*m)/wm,Z)
        return O,np.maximum(Z,.05)
# ---------------------------------------------------------------- the lens
def disc(r):
    n=int(math.ceil(r+.5));y,x=np.mgrid[-n:n+1,-n:n+1];k=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32);return k/k.sum()
def blurdisc(I,r):
    if r<.35:return I
    if r>11:
        s=2 if r<=22 else 4;h,w=I.shape[:2];q=cv2.resize(I,(math.ceil(w/s),math.ceil(h/s)),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.filter2D(q,-1,disc(r/s),borderType=cv2.BORDER_REPLICATE),(w,h),interpolation=cv2.INTER_CUBIC)
    return cv2.filter2D(I,-1,disc(r),borderType=cv2.BORDER_REPLICATE)
def lens(I,Z,c,less=None):
    """the blur of an open lens: the picture is cut into slices by how blurred they are, each slice is blurred, and they are laid over each other from the far one to the near one"""
    h,w=Z.shape;f=w/2/c['tan'];r=f*c['ap']*(1/c['foc']-1/np.maximum(Z,.05));rm=float(np.percentile(r,99.5));lo=float(np.percentile(r,.5))
    if less is not None:r=np.sign(r)*np.sqrt(np.maximum(r*r-less*less,0));rm=float(np.percentile(r,99.5));lo=float(np.percentile(r,.5))     # less: how blurred the picture is already
    if rm<.4 and lo>-.4:return I
    st=[q for q in(-40,-26,-17,-11,-7,-4.2,-2.4,-1.2,0,.9,1.8,3,4.6,6.8,9.6,13,17.5,23,30,40) if lo-3<q<rm*1.35+1.5];st=st or [0.];O=np.zeros_like(I);A=np.zeros((h,w,1),np.float32)
    for i in range(len(st)):                                                                                                    # near slices first: what they leave free is filled by the ones behind
        q=st[i];a=st[i-1] if i else -1e9;b=st[i+1] if i+1<len(st) else 1e9;m=np.where(r<q,np.clip((r-a)/(q-a),0,1) if i else 1.,np.clip((b-r)/(b-q),0,1) if i+1<len(st) else 1.).astype(np.float32)
        if m.max()<=0:continue
        B=blurdisc(np.dstack([I*m[...,None],m]),abs(q));al=B[...,3:];O+=(1-A)*B[...,:3];A+=(1-A)*np.clip(al,0,1)
    return O/np.maximum(A,.02)
def misty(O,Z,c,B,tow=1.):
    """surfaces → surfaces in the mist, his Tower far behind"""
    h,w=Z.shape;Fo,To=lay(Z,B);Q=O*To[...,None]+Fo
    if tow:a,l=tower(c,w,h);g=sm(80,93,Z)[...,None]*K['tower']*tow;Q=Q*(1-g*(a-.35*l)[...,None]*np.array([1.,.90,.72],np.float32))
    return Q.astype(np.float32)
_S3=None;SS=1.5                                                                                                                                # SS: the pictures are moved at this many times the size, so that edges stay smooth
def still03(c,w,h):
    """still 03 itself, its mist taken away with the mist of 28.1 s, so that with the same mist it is still 03 again to the last point. moved to this camera (only near 28 s); and how blurred it is already."""
    global _S3
    if _S3 is None:
        D=snap(clean(np.load(OUT+'still03.npz')['z']));Q=np.load(H_+'/out/03_woods.npy').astype(np.float32);k=dict(T=WAY.T3,eye=WAY.EYE3,R=WAY.R3,tan=WAY.TAN[2]);Fo,To=lay(D,beams(k));a,l=tower(k,1920,804);Q=Q/(1-sm(80,93,D)[...,None]*K['tower']*(a-.35*l)[...,None]*np.array([1.,.90,.72],np.float32));_S3=(np.maximum((Q-Fo)/np.maximum(To,.05)[...,None],-.08),D,k)
    C,D,k=_S3;o=np.zeros((h,w,3),np.float32);wt=np.zeros((h,w),np.float32);zb=np.zeros((h,w),np.float32);_throw(C,D,k['eye'],k['R'],k['tan'],c['R'],c['eye'],c['tan'],w,h,o,wt,zb,1.,.06);n=(C.shape[1]/w)**2;m=np.maximum(wt,1e-6);Z=np.where(wt>0,zb/m,1);r3=w/2/c['tan']*.011*(1/WAY.D3-1/np.maximum(Z+WAY.D3-c['d'],.05));
    f=np.clip(wt/(n*.30),0,1)**2;bl=lambda A:cv2.GaussianBlur(A,(0,0),2.2);g=np.maximum(bl(f),1e-4);o=o/m[...,None];O=np.where((f<1)[...,None],o*f[...,None]+(1-f[...,None])*bl(o*f[...,None])/g[...,None],o);Z=Z*f+(1-f)*bl(Z*f)/g;e=max(3,int(w/160));return O,Z.astype(np.float32),cv2.GaussianBlur(np.pad(cv2.erode((g>.5).astype(np.float32)[1:-1,1:-1],np.ones((e,e))),1,mode='edge'),(0,0),1.5) if c['d']>WAY.D3 else np.clip(g*1.5,0,1),r3
def learn03():
    """→ like03.npy: how much brighter still 03 is than the key pictures, broadly, place by place (python3 -c "import mix;mix.learn03()")"""
    c=WAY.at(WAY.T3);w,h=960,402;K_=Keys('woods');k,Z=K_.view(c,w,h);s,_,wt,_=still03(c,w,h);px,py=np.meshgrid((np.arange(w)+.5)*2,(np.arange(h)+.5)*2);ok=(np.hypot(px-918,py-412)>46).astype(np.float32)*(wt>.6)*(Z<60);b=lambda A:cv2.resize(cv2.GaussianBlur(np.dstack([A*ok[...,None],ok]).astype(np.float32),(0,0),9),(480,201),interpolation=cv2.INTER_AREA);a,d=b(np.clip(s,0,1.2)),b(np.clip(k,0,1.2));e=.004;r=np.clip((a[...,:3]+e*a[...,3:]+1e-4)/(d[...,:3]+e*d[...,3:]+1e-4),.55,2.2);n=np.clip(a[...,3:]*2,0,1);r=r*n+(1-n);np.save(OUT+'like03.npy',r.astype(np.float32));return r,s,k
def small(A,w,h):return cv2.resize(A,(w,h),interpolation=cv2.INTER_AREA)
def wood(T,keys,w=960,h=402,shaft=1.,tow=1.,end=(25.8,27.5)):
    """the wood as the open lens sees it. returns light (in still 03's units), distances, the mist (for laying in the flower), camera, share of still 03's own picture"""
    c=WAY.at(T);B=beams(c,shaft=shaft);u=max(float(sm(*end,T)),1e-4*(T>end[0]-.5)) if os.path.exists(OUT+'still03.npz') else 0.;Q=0;Z=0;W,H=round(w*SS),round(h*SS)
    if u<1 or c['d']>WAY.D3:Ok,Zk=keys.view(c,W,H);Z=small(Zk,w,h);Q=lens(small(misty(Ok,Zk,c,B,tow),w,h),Z,c) if u<1 else 0
    if u>0:
        O,Z3,wt,r3=still03(c,W,H);q=misty(O,Z3,c,B,tow)
        if u<1 or c['d']>WAY.D3:q=q*wt[...,None]+misty(Ok,Zk,c,B,tow)*(1-wt[...,None]);Z3=np.where(wt>.5,Z3,Zk)
        r3=small(r3.astype(np.float32),w,h)/SS;Z3=small(Z3.astype(np.float32),w,h);q=lens(small(q,w,h),Z3,c,r3)
        if u<1:                                                                                                                # the shoot with the flower comes over first, so that it is never half there twice
            o=(P0.FLOWER-c['eye'])@c['R'].T;f=w/2/c['tan'];s=(WAY.D3/c['d'])*w/1920;X,Y=np.meshgrid((np.arange(w)+.5-w/2-o[0]/o[2]*f)/s,(np.arange(h)+.5-h/2+o[1]/o[2]*f)/s);b=(sm(-165,-120,X)*(1-sm(14,34,X))*sm(-44,-20,Y)*(1-sm(80,125,Y)))[...,None].astype(np.float32);v=float(sm(end[0]-.5,end[0]+.7,T));uu=u+(max(u,v)-u)*b;Q=q*uu+Q*(1-uu)
        else:Q=q
        Z=Z3
    return np.maximum(Q,0).astype(np.float32),Z,B,c,u
