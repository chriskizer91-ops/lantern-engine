"""the wings of the luna moth, traced from a photograph of a spread one (iNaturalist, only measured, nothing of the picture is used): outlines, veins, eye spots.
   every wing is a flat drawing first, in millimetres: b outwards from the root, a towards the head. The front edge of the fore wing is 50 mm long.
   python3 wings.py → data/moth/parts/{fore,hind}.png (skin, cover), _v.png (veins, window, powder), wings.npz (shapes, at rest: closed over the back, hind wing nearest to the lens)"""
import numpy as np,math,cv2,sys
from scipy.interpolate import splprep,splev
from body import unit,ss,Waves
D='/home/user/lantern-engine/one_drop/data/moth/parts/';FL=50.
# traced points in the photograph (x right, y down); K = its points for one millimetre
K=1168/FL;R0=(410.,160.);R1=(400.,300.);TILT=math.radians(14.)                                                          # roots of the two wings; the body in the photograph leans by TILT
FORE=[(405,170),(415,150),(500,138),(600,118),(700,98),(800,78),(900,64),(1000,57),(1100,57),(1200,70),(1300,98),(1400,142),(1480,190),(1530,235),(1560,272),(1571,298),(1560,320),(1520,350),(1460,392),(1380,440),(1300,500),(1220,558),(1150,625),(1108,668),(1050,697),(992,729),(940,722),(870,714),(810,708),(770,685),(700,635),(620,575),(560,520),(500,470),(440,380),(405,310),(390,240)]
HIND=[(400,270),(440,258),(500,264),(560,295),(620,350),(670,430),(715,530),(745,610),(775,690),(800,760),(830,850),(846,920),(838,955),(800,1010),(755,1055),(690,1060),(640,1070),(595,1086),(540,1073),(480,1070),(410,1076),(370,1045),(320,1015),(260,1008),(205,1015),(165,1040),(140,1080),(125,1130),(118,1190),(112,1260),(110,1340),(120,1390),(140,1450),(165,1530),(181,1600),(184,1660),(172,1712),(135,1745),(98,1745),(68,1715),(52,1650),(42,1560),(32,1470),(28,1390),(30,1310),(36,1240),(46,1170),(62,1090),(84,1000),(110,915),(138,830),(166,740),(196,650),(238,555),(284,455),(330,370),(365,310)]
VF=[[(405,170),(560,160),(750,150),(900,142),(1100,150),(1250,165),(1380,200),(1480,250)],[(405,175),(600,176),(800,160),(1000,150),(1100,170),(1200,195),(1300,232),(1420,295),(1510,352)],[(405,175),(600,176),(760,165),(890,165),(1000,180),(1100,215),(1200,255),(1300,310),(1398,410)],
    [(890,165),(905,205),(960,235),(1050,285),(1130,335),(1210,395),(1322,500)],[(905,205),(850,290),(800,285),(740,283)],[(800,285),(880,310),(960,345),(1050,400),(1120,455),(1205,560)],[(405,190),(500,200),(600,212),(650,240),(740,281),(830,370),(920,455),(1010,550),(1097,648)],[(650,240),(700,325),(780,445),(870,570),(968,706)],[(405,200),(470,255),(560,370),(660,480),(760,600),(860,712)],[(405,215),(450,300),(540,440),(650,570),(760,672)]]
VH=[[(400,300),(470,270),(560,310),(640,410),(700,530),(760,700),(810,860),(832,935)],[(400,300),(480,430),(520,470),(620,590),(700,740),(745,900),(800,1005)],[(480,430),(490,560),(530,680),(560,800),(590,960),(597,1078)],[(400,300),(450,410),(478,480),(476,580),(455,690),(440,800),(435,900),(412,1066)],[(476,580),(380,640),(325,690),(270,820),(215,915),(165,1005),(130,1110),(95,1260),(78,1400),(105,1560),(130,1735)],[(400,300),(345,420),(305,560),(325,690)],[(400,300),(320,450),(250,640),(180,800),(125,980),(88,1130),(62,1330),(62,1480),(80,1640),(100,1735)],[(400,300),(290,480),(205,690),(130,900)]]
EYEF=(845,238);EYEH=(388,730)
def flat(P,kind):
    """photograph → millimetres. b along the front edge of the fore wing (or square to the body for the hind wing)"""
    P=np.asarray(P,float)
    if kind=='fore':q=P-R0;c=math.atan2(300-160,1571-410);x=q[:,0]*math.cos(c)+q[:,1]*math.sin(c);y=-(-q[:,0]*math.sin(c)+q[:,1]*math.cos(c));return np.stack([x,y],1)/K
    q=P-R1;c=TILT*.0;return np.stack([q[:,0],-q[:,1]],1)/K
def outline(kind,n=1400):
    P=flat(FORE if kind=='fore' else HIND,kind);t,_=splprep(np.concatenate([P,P[:1]]).T,s=.35,per=1);return np.stack(splev(np.linspace(0,1,n,endpoint=False),t),1)
BOX=dict(fore=(-2.,53.,-24.,8.),hind=(-19.,22.,-65.,5.));PX=44.                                                            # b0 b1 a0 a1, points for one millimetre
def paint(kind,seed=1):
    b0,b1,a0,a1=BOX[kind];w=int((b1-b0)*PX);h=int((a1-a0)*PX);B,A=np.meshgrid(b0+(np.arange(w)+.5)/PX,a1-(np.arange(h)+.5)/PX);O=outline(kind);q=lambda X:np.stack([(X[:,0]-b0)*PX,(a1-X[:,1])*PX],1);rng=np.random.default_rng(seed)
    def noise(s,seed_=None):return cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(max(4,int(h/s/PX)),max(4,int(w/s/PX)))).astype(np.float32),(0,0),1.),(w,h),interpolation=cv2.INTER_CUBIC)*3.2          # s in millimetres, about -1…1
    big,mid,sm,fine=noise(6.),noise(1.6),noise(.45),noise(.13)
    M=np.zeros((h,w),np.uint8);cv2.fillPoly(M,[np.round(q(O)*16).astype(np.int32)],255,cv2.LINE_AA,4);d=cv2.distanceTransform((M>127).astype(np.uint8),cv2.DIST_L2,5)/PX                                  # millimetres from the rim
    root=(0,0) if kind=='fore' else (0.,0.);r=np.hypot(B-root[0],A-root[1]);an=np.arctan2(A-root[1]+0,B-root[0])
    # powder: scales lie in rows that run away from the root, so the grain is long that way
    P1=rng.normal(0,1,(2600,900)).astype(np.float32);P1=cv2.GaussianBlur(P1,(0,0),sigmaX=2.2,sigmaY=.8);P1/=P1.std();grain=cv2.remap(P1,(r/70*880).astype(np.float32),((an+np.pi)/(2*np.pi)*2590*1.).astype(np.float32),cv2.INTER_LINEAR);powder=.55*grain+.45*fine
    # veins: from the root outwards, every branch thinner
    V=np.zeros((h,w),np.float32);hollow=np.zeros((h,w),np.float32)
    for l in (VF if kind=='fore' else VH):
        L=flat(l,kind);t,_=splprep(L.T,s=.02,k=min(3,len(l)-1));c=q(np.stack(splev(np.linspace(0,1,260),t),1));rr=np.hypot(*(np.stack(splev(np.linspace(0,1,260),t),1)-np.array(root)).T);lay=np.zeros((h,w),np.uint8)
        for z in range(0,257,3):wd=float(np.interp(rr[z],[0,10,35,60],[.42,.30,.17,.10]));cv2.polylines(lay,[np.round(c[z:z+5]*16).astype(np.int32)],False,int(255*np.interp(rr[z],[0,15,40,60],[1,.95,.75,.45])),max(2,int(round(wd*PX))),cv2.LINE_AA,4)
        V=np.maximum(V,lay/255.)
    soft=cv2.GaussianBlur(V,(0,0),.10*PX);wide=cv2.GaussianBlur(V,(0,0),.8*PX);V=cv2.GaussianBlur(V,(0,0),.05*PX)
    # ---- colour of the powder, seen from below: mint, greener where the scales are thick near the root, greyer outside
    mint=np.array([.55,.67,.47]);green=np.array([.40,.60,.28]);grey=np.array([.60,.68,.55]);k=np.clip(.40+.30*big+.22*mid,0,1)[...,None];c=mint*(1-k)+green*k;k=(ss(16,46,r)*.55*np.clip(.8+.3*big,0,1))[...,None];c=c*(1-k)+grey*k
    lush=(ss(22,3,r)*np.clip(.55+.35*mid,0,1))[...,None];c=c*(1-lush*.55)+np.array([.44,.66,.22])*lush*.55;c=c*(1-.16*np.clip(wide*1.6,0,1))[...,None]                                               # a little greener in the troughs beside the veins
    rub=np.clip((mid+.7*big-1.05)*1.6,0,1)*ss(6,18,r);c=c*(1+.10*powder+.05*sm)[...,None]                                                                                                      # places where the powder is rubbed off
    c=c*(1-soft[...,None]*.62)+np.array([.80,.80,.60])*soft[...,None]*.62
    # a faint darker line across the outer third, as on every living one
    ln=(d-(4.6 if kind=='fore' else 5.6)-.55*np.sin(B*.9)-.5*big)/.34;out=ss(-3,-9,A) if kind=='fore' else ss(-22,-27,A)*ss(-1,3,B);k=(np.exp(-ln**2)*out*np.clip(.6+.5*mid,0,1)*.42)[...,None];c=c*(1-k)+np.array([.33,.42,.24])*k
    # rim: whitish, then a pale yellow fringe (the summer brood; the spring one is pink there)
    outer=(ss(.0,-2.5,A-0*B)*ss(12,20,B) if kind=='fore' else ss(-24,-28,A)*(ss(-13.6,-11.5,B)+ss(-34,-40,A)).clip(0,1));k=(ss(1.9,.3,d+.30*mid)*(.06+.46*outer))[...,None];c=c*(1-k)+np.array([.80,.83,.74])*k;k=(ss(.62,.22,d+.16*mid+.05*sm)*(.22+.52*outer))[...,None];c=c*(1-k)+np.array([.84,.76,.46])*k
    if kind=='fore':                                                                                                     # the plum front edge. below it is a narrow plum line, then rosy cream
        e=int(np.hypot(*(O-flat([(1571,298)],kind)[0]).T).argmin());s0=int(np.hypot(*(O-flat([(415,150)],kind)[0]).T).argmin());ed=np.full((h,w),255,np.uint8);idx=np.arange(s0,e) if e>s0 else np.concatenate([np.arange(s0,len(O)),np.arange(0,e)]);cv2.polylines(ed,[np.round(q(O[idx])).astype(np.int32)],False,0,1);dt=cv2.distanceTransform(ed,cv2.DIST_L2,5)/PX
        wd=np.interp(B,[0,8,25,40,50],[2.1,2.0,1.6,.95,.35]);k=ss(wd*1.45,wd*.75,dt+.08*sm+.10*mid)[...,None];rose=np.array([.47,.335,.315])*(1+.20*powder[...,None]);c=c*(1-k)+rose*k;k=ss(wd*.80,wd*.34,dt+.06*sm+.05*fine)[...,None];pl=np.array([.215,.090,.115])*(1+.22*np.clip(powder,-1.6,1.6))[...,None]+np.array([.12,.10,.10])*(np.clip(fine-.5,0,1))[...,None];c=c*(1-k)+pl*k
    # eye spots from below: a see-through slit in a pale oval, a dark brow, a thread of rose
    ex,ey=flat([EYEF if kind=='fore' else EYEH],kind)[0];g=math.radians(-62 if kind=='fore' else 8);u=(B-ex)*math.cos(g)+(A-ey)*math.sin(g);v=-(B-ex)*math.sin(g)+(A-ey)*math.cos(g);L_,W_=(1.55,.95) if kind=='fore' else (1.65,1.15);e=np.hypot(u/L_,v/W_)+.03*sm;bow=np.hypot(u/L_,(v-.02)/(W_*.42))
    put=lambda k,col:c*(1-k[...,None])+np.array(col)*k[...,None]
    c=put(ss(1.55,1.05,e)*.65,(.78,.76,.52));c=put(ss(1.10,.98,e)*ss(.78,.86,e)*.55,(.42,.30,.22));c=put(ss(.98,.90,e),(.80,.74,.50));c=put(ss(.99,.90,e)*ss(.62,.74,e)*ss(.05*W_,.32*W_,v),(.040,.028,.036));c=put(ss(.80,.70,e)*ss(.50,.60,e),(.66,.40,.38));c=put(ss(.62,.52,e),(.86,.86,.82));win=ss(1.06,.88,bow)
    if kind=='fore':t=np.clip((A-ey)/3.4,0,1);k=ss(.30,.16,np.abs(B-ex-.55*t*t-.25*np.sin(t*3)))*(A>ey+.9)*(dt>.5)*.35;c=put(k,(.36,.24,.24))
    # wear: bites out of the rim, scales missing along it, a cracked tail end
    edge=np.clip(d/.10+.35*sm,0,1);rag=ss(.0,.16,d+.05*fine+.015*sm-.02);cover=np.where(d>.4,1.,rag);O2=O
    T=(np.roll(O,-3,0)-np.roll(O,3,0));T/=np.linalg.norm(T,axis=1)[:,None]
    for i in range(20 if kind=='fore' else 26):                                                                         # small tears in the outer rim: narrow, ragged, running inwards
        j=int(rng.integers(len(O)));p=O[j]
        if (kind=='fore' and not(p[0]>16 and p[1]<-1.2)) or (kind=='hind' and not(p[1]<-25 and (p[0]>-13 or p[1]<-45))):continue
        wd,dp=rng.lognormal(math.log(.34),.55),rng.lognormal(math.log(.42),.65);t=T[j];x_=(B-p[0])*t[0]+(A-p[1])*t[1];y_=np.abs(-(B-p[0])*t[1]+(A-p[1])*t[0]+.25*x_);near=(np.abs(x_)<3)&(y_<4);e=np.where(near,np.abs(x_+.10*sm+.05*fine)/wd+y_/dp+.16*mid,9.);cover=cover*ss(.80,1.02,e)
    bare=np.clip(rub*.55+ss(1.7,.2,d+.6*mid)*np.clip(.15+.9*mid,0,1)*.8*outer,0,1);c=c*(1-.22*bare[...,None])+np.array([.36,.36,.30])*.22*bare[...,None]
    thin=np.clip(win*.92+bare*.38,0,1);cover=np.clip(cover,0,1)*(M/255.);return np.clip(c,.01,.92).astype(np.float32),cover.astype(np.float32),np.stack([np.clip(V,0,1),thin,np.clip(.5+.22*powder,0,1)],-1).astype(np.float32)
def grid(kind,s=.34):
    """a net of small triangles over the flat wing"""
    import scipy.spatial as sp;from skimage.measure import points_in_poly
    O=outline(kind,900);lo,hi=O.min(0),O.max(0);X,Y=np.meshgrid(np.arange(lo[0],hi[0],s),np.arange(lo[1],hi[1],s*.866));X[1::2]+=s/2;P=np.stack([X.ravel(),Y.ravel()],1);k=points_in_poly(P,O);t=sp.cKDTree(O);dd,_=t.query(P);P=np.concatenate([O,P[k&(dd>s*.6)]]);f=sp.Delaunay(P).simplices;f=f[points_in_poly(P[f].mean(1),O)];a=P[f];cr=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]);f=np.where(cr[:,None]<0,f[:,::-1],f);return P,f
# ---------------------------------------------------------------- at rest
AX=unit([-.46,0,-.89])                                                                                                   # down the abdomen
def shape(kind,side,open_=23.,costa=60.,hang=-8.,seed=2):
    """moth axes (f,l,d). the wing lies in a plane that holds the body axis and leans out by open_ degrees from straight back; costa: angle between front edge and body axis; hang: how far the tail leans from the body axis"""
    P,f=grid(kind);b,a=P[:,0],P[:,1];r=np.hypot(b,a);W=Waves(seed+(5 if side<0 else 0),24.,2,18);W2=Waves(seed+1,7.,1,18);p3=np.stack([b,a,0*a],1);n1=W(p3);z=.75*n1[:,0]*ss(3,20,r)+.16*W2(p3)[:,0]*ss(6,18,r);an=np.arctan2(a,b+1.)
    if kind=='fore':z=z+.13*np.cos(an*26)*ss(5,16,r)-.0042*b*b+.35*np.exp(-((a-0)/2.)**2)*ss(0,10,b)
    else:z=z+.15*np.cos(an*19)*ss(5,16,r)*ss(-40,-26,a)-.0016*r*r*ss(-42,-22,a)
    if kind=='hind':                                                                                                     # the tail: turns on its own axis, sways, its end curls
        t=ss(-27,-60,a);tl=np.clip((-a-27)/34,0,1);cx=np.interp(-a,[25,30,36,42,48,54,62],[-13.8,-12.6,-12.6,-13.6,-13.6,-12.9,-12.6]);u=b-cx;tw=t*math.radians(58 if side>0 else -48)+ss(.72,1.,tl)*math.radians(55 if side>0 else -70);w=ss(-26,-32,a);nar=1-.16*w;bb=cx+u*nar*np.cos(tw);zz=z*(1-w)+u*nar*np.sin(tw)*w+w*(1.1*np.sin(tl*4.2+(0 if side>0 else 1.3))+z*.2)
        b=b*(1-w)+bb*w+w*((1.6*np.sin(tl*3.0+.3)+1.2*tl) if side>0 else (-1.5*np.sin(tl*2.4)-3.4*tl));z=zz;a=a+.9*ss(.82,1.,tl)*2.0
    ph=math.radians(costa) if kind=='fore' else 0.
    # directions in the wing's plane: T down the body, O out over the back
    q=math.radians(open_ if side>0 else open_*.8);O_=unit(np.array([-.89,0,.46])*math.cos(q)+np.array([0,1.,0])*math.sin(q));N=unit(np.cross(AX,O_));N=N if N[1]>0 else -N                         # N towards the lens side
    if kind=='fore':g=ph;U=AX*math.cos(g)+O_*math.sin(g);A_=-(AX*math.sin(g)-O_*math.cos(g));A_=A_ if A_@AX<0 else -A_;root=np.array([-6.4,0,2.0])+np.array([0,1.75,0]);z=z-.55-ss(6,20,b)*.45
    else:g=math.radians(90-hang-(6 if side<0 else 0));U=AX*math.cos(g)+O_*math.sin(g);A_=-AX*math.sin(g)+O_*math.cos(g)*1.;root=np.array([-8.6,0,.2])+np.array([0,2.35,0])
    v=root+b[:,None]*U+a[:,None]*A_+z[:,None]*N;v=v*np.array([1,side,1]);b0,b1,a0,a1=BOX[kind];uv=np.stack([(P[:,0]-b0)/(b1-b0),(P[:,1]-a0)/(a1-a0)],1)
    e=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]).mean(0);f=f if e[1]*side>0 else f[:,::-1];return v,f,uv,r,P
if __name__=='__main__':
    if 'shape' not in sys.argv:
        for k in('fore','hind'):
            c,m,x=paint(k);cv2.imwrite(D+k+'.png',(np.dstack([c[...,::-1],m])*255).astype(np.uint8));cv2.imwrite(D+k+'_v.png',(x[...,::-1]*255).astype(np.uint8));print(k,c.shape)
    o={}
    for k in('fore','hind'):
        for sd in(1,-1):
            v,f,uv,r,P=shape(k,sd);o.update({f'{k}{sd}_{n}':x for n,x in dict(v=v.astype(np.float32),f=f.astype(np.int32),uv=uv.astype(np.float32),r=r.astype(np.float32),P=P.astype(np.float32)).items()});print(k,sd,v.min(0).round(1),v.max(0).round(1),len(f))
    np.savez(D+'wings.npz',**o)
