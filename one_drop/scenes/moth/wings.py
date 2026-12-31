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
    P=np.array(P+[P[0]],float);t,_=splprep(P.T,s=.00025,per=1);return np.stack(splev(np.linspace(0,1,n,endpoint=False),t),1)
def paint(kind,px=2400,seed=1):
    """colour (light through and light on it), vein height and cover, on a square −.1…1.1 (b) × −1.4….2 (a)"""
    P=FORE if kind=='fore' else HIND;b0,b1,a0,a1=(-.05,1.05,-.52,.16) if kind=='fore' else (-.06,.62,-1.40,.05);w=px;h=int(px*(a1-a0)/(b1-b0));B,A=np.meshgrid(b0+(np.arange(w)+.5)/w*(b1-b0),a1-(np.arange(h)+.5)/h*(a1-a0));O=outline(P);q=lambda X:np.stack([(X[:,0]-b0)/(b1-b0)*w,(a1-X[:,1])/(a1-a0)*h],1)
    M=np.zeros((h,w),np.uint8);cv2.fillPoly(M,[np.round(q(O)*16).astype(np.int32)],255,cv2.LINE_AA,4);dist=cv2.distanceTransform((M>127).astype(np.uint8),cv2.DIST_L2,5)*(b1-b0)/w                        # in wing lengths
    rng=np.random.default_rng(seed);noise=lambda s:cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(max(4,int(h/s)),max(4,int(w/s)))).astype(np.float32),(0,0),1.2),(w,h),interpolation=cv2.INTER_CUBIC)*2.2
    V=np.zeros((h,w),np.float32);root=(0,0) if kind=='fore' else (.02,-.06)
    if kind=='fore':L=[[(0,0),(.35,.06),(.7,.03),(.95,-.13)],[(0,0),(.30,.02),(.55,-.02),(.97,-.18)],[(.42,.0),(.65,-.06),(.93,-.255)],[(.42,-.03),(.62,-.13),(.86,-.32)],[(.40,-.07),(.58,-.20),(.76,-.385)],[(.36,-.10),(.52,-.26),(.655,-.435)],[(.30,-.10),(.42,-.27),(.54,-.445)],[(0,-.01),(.18,-.09),(.32,-.20),(.44,-.42)],[(0,-.02),(.15,-.13),(.30,-.36)]]
    else:L=[[(.02,-.05),(.20,-.14),(.38,-.28),(.54,-.47)],[(.02,-.06),(.22,-.22),(.38,-.40),(.51,-.59)],[(.18,-.26),(.32,-.46),(.42,-.655)],[(.16,-.30),(.26,-.50),(.33,-.68)],[(.13,-.32),(.19,-.52),(.23,-.70)],[(.02,-.08),(.10,-.35),(.13,-.65),(.12,-.95),(.165,-1.30)],[(.015,-.10),(.06,-.45),(.09,-.75),(.10,-1.0),(.14,-1.25)],[(.01,-.10),(.03,-.40),(.04,-.65)]]
    for l in L:
        t,_=splprep(np.array(l,float).T,s=0,k=min(3,len(l)-1));c=q(np.stack(splev(np.linspace(0,1,200),t),1));
        for z in range(0,199,3):cv2.polylines(V,[np.round(c[z:z+4]*16).astype(np.int32)],False,float(1.-.45*z/199),max(1,int(round(w*.0042*(1.1/(b1-b0))*(1-.72*z/199)))),cv2.LINE_AA,4)
    V=cv2.GaussianBlur(V,(0,0),w*.0008)*1.;V=np.clip(V*1.3,0,1)
    r=np.hypot(B-root[0],A-root[1]);n1,n2,n3=noise(160),noise(40),noise(4)
    green=np.array([.46,.66,.33]);mint=np.array([.60,.76,.52]);lime=np.array([.42,.70,.18]);k=np.clip(.45+.30*n1+.12*n2,0,1)[...,None];c=green*(1-k)+mint*k;kr=(ss(.45,.05,r)*.55)[...,None];c=c*(1-kr)+lime*kr;c=c*(1+.06*n3)[...,None]
    c=c*(1-V[...,None]*.42)+np.array([.86,.86,.62])*V[...,None]*.42
    # rim: cream, then a thread of rose
    k=ss(.020,.006,dist+.004*n2)[...,None];c=c*(1-k)+np.array([.86,.78,.50])*k;k=ss(.0075,.002,dist+.002*n2)[...,None]*(ss(-.05,-.2,A)[...,None] if kind=='fore' else ss(-.40,-.60,A)[...,None]);c=c*(1-k*.7)+np.array([.62,.22,.30])*k*.7
    if kind=='fore':                                                                                                    # the plum front edge, grey-white scales strewn in it
        k0=int(np.argmax(O[:,0]));ed=np.zeros((h,w),np.uint8);cv2.polylines(ed,[np.round(q(O[:k0-4])).astype(np.int32)],False,255,1);dt=cv2.distanceTransform(255-ed,cv2.DIST_L2,5)*(b1-b0)/w
        wide=.040-.024*ss(.45,1.,B);k=ss(wide*1.15,wide*.75,dt+.0025*n3+.002*n2);g=np.clip(.25+.35*n3+.2*n2,0,1)[...,None];pl=np.array([.115,.040,.055])*(1-g)+np.array([.42,.34,.38])*g;c=c*(1-k[...,None])+pl*k[...,None]
    eye=(.475,-.030) if kind=='fore' else (.235,-.33);sz=.030 if kind=='fore' else .036;u=(B-eye[0]);v=(A-eye[1]);an=math.radians(-25 if kind=='fore' else -35);u,v=u*math.cos(an)-v*math.sin(an),u*math.sin(an)+v*math.cos(an);d=np.hypot(u/(1. if kind=='hind' else .85),v/(1. if kind=='hind' else 1.2))/sz
    for lo,hi,col,cond in((0,1.0,(.80,.72,.32),None),(0,.80,(.90,.88,.70),None),(0,.62,(.62,.30,.30),v>0),(0,.45,(.94,.93,.90),None),(.70,1.05,(.045,.03,.05),v>sz*.15)):
        k=ss(hi+.04,hi-.04,d)*(ss(lo-.04,lo+.04,d) if lo else 1.);k=k*(1. if cond is None else cv2.GaussianBlur(cond.astype(np.float32),(0,0),w*.001));c=c*(1-k[...,None])+np.array(col)*k[...,None]
    if kind=='fore':
        t=np.clip((A-eye[1])/.10,0,1);x=eye[0]+.0+.01*np.sin(t*3);k=ss(.0075,.004,np.abs(B-x-(.03*t*t)))*((A>eye[1]+sz*.8)&(dt>.02));c=c*(1-k[...,None])+np.array([.16,.05,.07])*k[...,None]
    return np.clip(c,0,.95).astype(np.float32),V,(M/255.).astype(np.float32),(b0,b1,a0,a1),dist
def grid(kind,nu=150,nv=170):
    """the flat wing as a net of points: from the middle line outwards to the rim. returns flat points (b,a) in wing lengths, faces"""
    from skimage.draw import polygon
    O=outline(FORE if kind=='fore' else HIND,400);import scipy.spatial as sp
    lo,hi=O.min(0),O.max(0);s=.0085;gx=np.arange(lo[0],hi[0],s);gy=np.arange(lo[1],hi[1],s*.866);X,Y=np.meshgrid(gx,gy);X[1::2]+=s/2;P=np.stack([X.ravel(),Y.ravel()],1)
    from skimage.measure import points_in_poly
    k=points_in_poly(P,O);t=sp.cKDTree(O);d,_=t.query(P);P=np.concatenate([O,P[k&(d>s*.6)]]);D=sp.Delaunay(P);f=D.simplices;c=P[f].mean(1);f=f[points_in_poly(c,O)];a=P[f];cr=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]);f[cr<0]=f[cr<0][:,::-1];return P,f

def shape(kind,side,seed=2):
    """the wing in the moth's own axes: mild camber, soft folds between the veins, the tail curls. returns v (f,l,d), f, uv"""
    P,f=grid(kind);b,a=P[:,0]*FL,P[:,1]*FL;W=Waves(seed,26.,2);W2=Waves(seed+1,9.,1);q=np.stack([b,a,0*a],1);z=1.1*W(q)[:,0]+.25*W2(q)[:,0]*ss(4,18,np.hypot(b,a));an=np.arctan2(-a,b+2.);z=z+.28*np.sin(an*21)*ss(3,14,np.hypot(b,a))+(-.0030*b*b if kind=='fore' else -.0020*b*b)
    if kind=='hind':t=ss(-36,-66,a);z=z+t*(3.0*np.sin((a+36)/11.)+.35*(b-5));b=b+t*2.2*np.sin((a+40)/13.)
    if kind=='fore':U=unit([-.93,.36,-.17]);up=np.array([.34,.16,.93]);root=np.array([-7.6,2.7,2.3])
    else:U=unit([-.86,.40,-.30]);up=np.array([.22,.10,.97]);root=np.array([-9.4,3.3,.4])
    A=unit(up-U*(up@U));N=np.cross(U,A);v=root+b[:,None]*U+a[:,None]*A+z[:,None]*N*(1 if N[1]>0 else -1)
    e=(-.05,1.05,-.52,.16) if kind=='fore' else (-.06,.62,-1.40,.05);uv=np.stack([(P[:,0]-e[0])/(e[1]-e[0]),(P[:,1]-e[2])/(e[3]-e[2])],1);r=np.hypot(P[:,0],P[:,1]);v=v*np.array([1,side,1]);return v,(f if side>0 else f[:,::-1]),uv,r,(U*[1,side,1],A*[1,side,1],N*[1,side,1])
if __name__=='__main__':
    import os;D='/home/user/lantern-engine/one_drop/data/moth/parts/'
    for k in('fore','hind'):
        c,V,m,e,d=paint(k,2400);cv2.imwrite(D+k+'.png',(np.dstack([np.clip(c,0,1)[...,::-1],m])*255).astype(np.uint8));cv2.imwrite(D+k+'_v.png',(V*255).astype(np.uint8))
        for sd in(1,-1):v,f,uv,r,_=shape(k,sd);np.savez(D+f'{k}{sd}.npz',v=v.astype(np.float32),f=f,uv=uv.astype(np.float32),r=r.astype(np.float32));print(k,sd,v.min(0).round(1),v.max(0).round(1),len(f))
