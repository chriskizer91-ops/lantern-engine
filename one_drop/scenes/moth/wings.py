"""the wings of the luna moth: outlines from measured points, a thin double skin with folds, and pictures for their skins. Moth axes, millimetres, near side (l>0); mirror for the other
   fore wing: y along the front edge from the root, x across. A flat drawing first: (a along the body axis forward, b outwards), root of the fore wing at (0,0), in units of the fore wing length = 50 mm"""
import numpy as np,math,cv2
from scipy.interpolate import splprep,splev
from body import unit,ss,Waves
FL=50.
# outlines, clockwise from the root along the front edge. (b, a) as fractions of the fore wing length
FORE=[(0,0),(.15,.055),(.35,.095),(.55,.095),(.75,.05),(.90,-.04),(.975,-.12),(.985,-.175),(.94,-.25),(.84,-.33),(.72,-.40),(.62,-.445),(.52,-.445),(.40,-.41),(.27,-.34),(.13,-.20),(.03,-.07)]
HIND=[(.0,-.04),(.10,-.02),(.25,-.10),(.40,-.25),(.52,-.40),(.545,-.50),(.50,-.60),(.42,-.66),(.33,-.685),(.25,-.69),(.185,-.73),(.15,-.80),(.145,-.92),(.155,-1.04),(.185,-1.17),(.205,-1.28),(.19,-1.345),(.145,-1.33),(.10,-1.22),(.065,-1.08),(.045,-.92),(.025,-.70),(.01,-.45),(-.005,-.20)]
def outline(P,n=600):
    P=np.array(P+[P[0]],float);t,_=splprep(P.T,s=.00012,per=1);return np.stack(splev(np.linspace(0,1,n,endpoint=False),t),1)
def paint(kind,px=2400,seed=1):
    """colour (light through and light on it), vein height and cover, on a square −.1…1.1 (b) × −1.4….2 (a)"""
    P=FORE if kind=='fore' else HIND;b0,b1,a0,a1=(-.05,1.05,-.52,.16) if kind=='fore' else (-.06,.62,-1.40,.05);w=px;h=int(px*(a1-a0)/(b1-b0));B,A=np.meshgrid(b0+(np.arange(w)+.5)/w*(b1-b0),a1-(np.arange(h)+.5)/h*(a1-a0));O=outline(P);q=lambda X:np.stack([(X[:,0]-b0)/(b1-b0)*w,(a1-X[:,1])/(a1-a0)*h],1)
    M=np.zeros((h,w),np.uint8);cv2.fillPoly(M,[np.round(q(O)*16).astype(np.int32)],255,cv2.LINE_AA,4);dist=cv2.distanceTransform((M>127).astype(np.uint8),cv2.DIST_L2,5)*(b1-b0)/w                        # in wing lengths
    rng=np.random.default_rng(seed);noise=lambda s:cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(max(4,int(h/s)),max(4,int(w/s)))).astype(np.float32),(0,0),1.2),(w,h),interpolation=cv2.INTER_CUBIC)*2.2
    V=np.zeros((h,w),np.float32);root=(0,0) if kind=='fore' else (.02,-.06)
    if kind=='fore':L=[[(0,0),(.35,.06),(.7,.03),(.95,-.13)],[(0,0),(.30,.02),(.55,-.02),(.97,-.18)],[(.42,.0),(.65,-.06),(.93,-.255)],[(.42,-.03),(.62,-.13),(.86,-.32)],[(.40,-.07),(.58,-.20),(.76,-.385)],[(.36,-.10),(.52,-.26),(.655,-.435)],[(.30,-.10),(.42,-.27),(.54,-.445)],[(0,-.01),(.18,-.09),(.32,-.20),(.44,-.42)],[(0,-.02),(.15,-.13),(.30,-.36)]]
    else:L=[[(.02,-.05),(.20,-.14),(.38,-.28),(.54,-.47)],[(.02,-.06),(.22,-.22),(.38,-.40),(.51,-.59)],[(.18,-.26),(.32,-.46),(.42,-.655)],[(.16,-.30),(.26,-.50),(.33,-.68)],[(.13,-.32),(.19,-.52),(.23,-.70)],[(.02,-.08),(.10,-.35),(.13,-.65),(.12,-.95),(.165,-1.30)],[(.015,-.10),(.06,-.45),(.09,-.75),(.10,-1.0),(.14,-1.25)],[(.01,-.10),(.03,-.40),(.04,-.65)]]
    for l in L:
        t,_=splprep(np.array(l,float).T,s=0,k=min(3,len(l)-1));c=q(np.stack(splev(np.linspace(0,1,200),t),1));cv2.polylines(V,[np.round(c*16).astype(np.int32)],False,1.,max(1,int(w*.0035*(1.1/(b1-b0)))),cv2.LINE_AA,4)
    V=cv2.GaussianBlur(V,(0,0),w*.0012)*1.;V=np.clip(V*1.3,0,1)
    r=np.hypot(B-root[0],A-root[1]);n1,n2,n3=noise(160),noise(40),noise(5)
    green=np.array([.46,.66,.33]);mint=np.array([.60,.76,.52]);lime=np.array([.42,.70,.18]);k=np.clip(.45+.30*n1+.12*n2,0,1)[...,None];c=green*(1-k)+mint*k;kr=(ss(.45,.05,r)*.55)[...,None];c=c*(1-kr)+lime*kr;c=c*(1+.06*n3)[...,None]
    c=c*(1-V[...,None]*.55)+np.array([.86,.86,.62])*V[...,None]*.55
    if kind=='fore':line=np.abs(A-(-.30+.55*(B-.35))*1.)*0+np.abs((B-.78)*.80+(A+.16)*(-.55)*0+.35*(A+.10)+.0)-0;k=0
    # rim: cream, then a thread of rose
    k=ss(.020,.006,dist+.004*n2)[...,None];c=c*(1-k)+np.array([.86,.78,.50])*k;k=ss(.0075,.002,dist+.002*n2)[...,None]*(ss(-.05,-.2,A)[...,None] if kind=='fore' else ss(-.40,-.60,A)[...,None]);c=c*(1-k*.7)+np.array([.62,.22,.30])*k*.7
    if kind=='fore':                                                                                                    # the plum front edge, grey-white scales strewn in it
        top=O[(O[:,1]>-.10)|(O[:,0]<.02)];top=O[:240];from scipy.spatial import cKDTree
        e=np.interp(B[0],*[z[np.argsort(outline(P)[:330,0])] for z in(outline(P)[:330,0],outline(P)[:330,1])]);band=e[None]-A;wide=.040-.018*ss(.5,1.,B);k=ss(wide*1.15,wide*.75,band+.003*n3)*ss(1.0,.90,B);g=np.clip(.25+.35*n3+.2*n2,0,1)[...,None];pl=np.array([.115,.040,.055])*(1-g)+np.array([.42,.34,.38])*g;c=c*(1-k[...,None])+pl*k[...,None]
    eye=(.475,-.030) if kind=='fore' else (.235,-.33);sz=.030 if kind=='fore' else .036;u=(B-eye[0]);v=(A-eye[1]);an=math.radians(-25 if kind=='fore' else -35);u,v=u*math.cos(an)-v*math.sin(an),u*math.sin(an)+v*math.cos(an);d=np.hypot(u/(1. if kind=='hind' else .85),v/(1. if kind=='hind' else 1.2))/sz
    for lo,hi,col,cond in((0,1.0,(.80,.72,.32),None),(0,.80,(.90,.88,.70),None),(0,.62,(.62,.30,.30),v>0),(0,.45,(.94,.93,.90),None),(.70,1.05,(.045,.03,.05),v>sz*.15)):
        k=ss(hi+.04,hi-.04,d)*(ss(lo-.04,lo+.04,d) if lo else 1.);k=k*(1. if cond is None else cv2.GaussianBlur(cond.astype(np.float32),(0,0),w*.001));c=c*(1-k[...,None])+np.array(col)*k[...,None]
    if kind=='fore':
        t=np.clip((A-eye[1])/.10,0,1);x=eye[0]+.0+.01*np.sin(t*3);k=ss(.0075,.004,np.abs(B-x-(.03*t*t)))*((A>eye[1]+sz*.8)&(A<e[None]-.03));c=c*(1-k[...,None])+np.array([.16,.05,.07])*k[...,None]
    return np.clip(c,0,.95).astype(np.float32),V,(M/255.).astype(np.float32),(b0,b1,a0,a1),dist
def grid(kind,nu=150,nv=170):
    """the flat wing as a net of points: from the middle line outwards to the rim. returns flat points (b,a) in wing lengths, faces"""
    from skimage.draw import polygon
    O=outline(FORE if kind=='fore' else HIND,400);import scipy.spatial as sp
    lo,hi=O.min(0),O.max(0);s=.0085;gx=np.arange(lo[0],hi[0],s);gy=np.arange(lo[1],hi[1],s*.866);X,Y=np.meshgrid(gx,gy);X[1::2]+=s/2;P=np.stack([X.ravel(),Y.ravel()],1)
    from matplotlib.path import Path
    k=Path(O).contains_points(P);t=sp.cKDTree(O);d,_=t.query(P);P=np.concatenate([O,P[k&(d>s*.6)]]);D=sp.Delaunay(P);f=D.simplices;c=P[f].mean(1);f=f[Path(O).contains_points(c)];a=P[f];cr=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]);f[cr<0]=f[cr<0][:,::-1];return P,f
