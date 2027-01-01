"""the wood of P1 at any moment, at full size: layers from woodkeys.py (what stands behind something is there too), each carried to the camera of the moment from the two nearest key pictures; fresh mist and beams (mix.py) laid in by distance; the blur of the open lens for every layer by itself; then laid over each other from far to near. the ivy and the wisteria move a little in the air"""
import sys,os,math,glob,numpy as np,cv2;H_='/home/user/lantern-engine/one_drop';sys.path[:0]=[H_+'/parts/P1',H_]
from numba import njit;import path as WAY,mix,surf,place as P0
OUT=os.environ.get('ONEDROP_DATA',H_+'/data')+'/parts/P1/';WD=OUT+'f/'+os.environ.get('WOOD','wood')+'/';OVER=1.08;ss=WAY.ss
_T={};_K={};NEAR='FWTHI'                                                                                              # from far to near
def times(l,folder=None):
    f=folder or WD
    if (l,f) not in _T:_T[l,f]=sorted(t for t in (int(os.path.basename(p)[1:-4])/1000 for p in glob.glob(f+l+'[0-9]*.exr')) if str(t) not in os.environ.get('SKIP','').split(','))
    return _T[l,f]
JUMP=.035                                                                                                             # two neighbouring points further apart than this share of their distance belong to different things
class Key:
    def __init__(s,l,T,folder=None):
        C,a,z,(x0,y0,W,H)=surf.load((folder or WD)+f'{l}{round(T*1000):05d}.exr');h,w=a.shape;s.l,s.T,s.c=l,T,WAY.at(T);s.x0,s.y0,s.W,s.H=x0,y0,W,H
        if l=='F':
            z=np.where((a<.5)|(z<=0),110.,z);z=mix.clean(z.astype(np.float32));a=np.ones_like(a)
            if T<27.4:                                                                                                # from close by the mist mirrored in the pool is a little less bright than in still 03 (the approved rough film held it back far more)
                P=surf.points(np.minimum(z,95),dict(s.c,tan=s.c['tan']*OVER),(x0,y0,W,H));m=np.exp(-((P[...,2]+.17)/.16)**4)*mix.sm(5.6,5.9,P[...,1])*(1-mix.sm(10.5,13,P[...,1]))*mix.sm(.8,1.3,P[...,0])*(1-float(ss(24.6,27.4,T)));C=C*(1-cv2.GaussianBlur((m*.35).astype(np.float32),(0,0),1.5))[...,None]
        else:                                                                                                         # single rays that slipped past what stands in front are counted as cover although they saw nothing of this layer
            far=z>s.c['d']+dict(T=2.6,I=3.2,W=9.,H=.7)[l];a=np.where(far&(a<.5),0,a);a=np.where((a<.5)&(C.max(-1)<.0015*a),0,a);C=np.where(a[...,None]>0,C,0)
        if l=='T':                                                                                                    # a trunk has no holes: where single rays slipped through the moss the light around closes them
            b=cv2.morphologyEx(a,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));n_,lb,st,_=cv2.connectedComponentsWithStats((b<.6).astype(np.uint8));ok_=np.array([0<i and st[i,0]>0 and st[i,1]>0 and st[i,0]+st[i,2]<w and st[i,1]+st[i,3]<h and st[i,4]<900 for i in range(n_)]);b=np.where(ok_[lb],1.,b).astype(np.float32);b=np.maximum(b,cv2.GaussianBlur(np.where(ok_[lb],1.,0).astype(np.float32),(0,0),1.))
            m=b>a+.02;q=cv2.GaussianBlur(np.dstack([C,a]),(0,0),1.6)+.01*cv2.GaussianBlur(np.dstack([C,a]),(0,0),7.);C=np.where(m[...,None],C+q[...,:3]/np.maximum(q[...,3:],.002)*(b-a)[...,None],C);a=np.maximum(a,b);z=np.where(far|m,0,z)
        # distances: every point that shows something gets one; what only a few rays told (rims, single wrong rays) is asked from its neighbours; nothing is averaged across an edge
        if l=='T':                                                                                                    # patches of the bark where single rays told a wrong distance: what the bark around says
            lo=s.c['d']-1.6;q=np.where(z>0,np.clip((z-lo)/4.2*254+1,1,255),0).astype(np.uint8);md=cv2.medianBlur(q,31);rf=lo+(md.astype(np.float32)-1)/254*4.2;z=np.where((a>.9)&(md>0)&(np.abs(z-rf)>.22),rf,z).astype(np.float32)
        good=(a>.55)&(z>0)
        if l!='F':good&=z<s.c['d']+dict(T=2.6,I=3.2,W=9.,H=.7)[l]
        need=np.ones_like(good) if l=='F' else cv2.dilate((a>.004).astype(np.uint8),np.ones((5,5),np.uint8))>0;s.Z=_tidy(np.where(good,z,0).astype(np.float32),a.astype(np.float32),need,JUMP)
        s.C=np.dstack([C,a]).astype(np.float32);s.V=s.Z>0
@njit(cache=True)
def _tidy(z,a,need,jump):
    """z: 0 where nothing is known. lone wrong distances go; rims ask the neighbour that covers most; then the rim of a nearer thing, where both are mixed in one point, goes with the nearer thing"""
    H,W=z.shape;o=z.copy()
    for i in range(H):
        for j in range(W):
            if z[i,j]<=0:continue
            n=0
            for y in range(max(0,i-1),min(H,i+2)):
                for x in range(max(0,j-1),min(W,j+2)):
                    if (y!=i or x!=j) and z[y,x]>0 and abs(z[y,x]-z[i,j])<.6*jump*z[i,j]:n+=1
            if n<2:o[i,j]=0
    for k in range(6):
        p=o.copy();left=0
        for i in range(H):
            for j in range(W):
                if p[i,j]>0 or not need[i,j]:continue
                b=-1.;v=0.
                for y in range(max(0,i-1),min(H,i+2)):
                    for x in range(max(0,j-1),min(W,j+2)):
                        if p[y,x]>0:
                            g=a[y,x]+(.05 if y==i or x==j else 0.)
                            if g>b:b=g;v=p[y,x]
                if b>=0:o[i,j]=v
                else:left+=1
        if left==0:break
    p=o.copy()
    for i in range(H):
        for j in range(W):
            if p[i,j]<=0:continue
            m=p[i,j]
            for y in range(max(0,i-1),min(H,i+2)):
                for x in range(max(0,j-1),min(W,j+2)):
                    if p[y,x]>0 and p[y,x]<m*(1-jump) and a[y,x]>.5:m=p[y,x]
            o[i,j]=m
    return o
@njit(cache=True,fastmath=True)
def _net(X,Y,Z,A,w,h,Z1,U1,V1,Z2,U2,V2,R,UR,VR,jump):
    """a net over all points of a key, drawn into the new picture: which place of the key does every pixel show, on the nearest thing (1) and on the one behind it (2); R: places nobody saw, bridged from the farther side"""
    H,W=Z.shape
    for i in range(H-1):
        for j in range(W-1):
            for t in range(2):
                if t==0:ia,ja,ib,jb,ic,jc=i,j,i,j+1,i+1,j
                else:ia,ja,ib,jb,ic,jc=i+1,j+1,i+1,j,i,j+1
                za,zb,zc=Z[ia,ja],Z[ib,jb],Z[ic,jc]
                if za<=0 or zb<=0 or zc<=0:continue
                xa,ya,xb,yb,xc,yc=X[ia,ja],Y[ia,ja],X[ib,jb],Y[ib,jb],X[ic,jc],Y[ic,jc];x0=max(0,int(math.ceil(min(xa,xb,xc)-.5)));x1=min(w-1,int(math.floor(max(xa,xb,xc)-.5)))
                if x1<x0:continue
                y0=max(0,int(math.ceil(min(ya,yb,yc)-.5)));y1=min(h-1,int(math.floor(max(ya,yb,yc)-.5)))
                if y1<y0:continue
                d=(xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
                if abs(d)<1e-9:continue
                lo=min(za,zb,zc);hi=max(za,zb,zc);cut=hi-lo>jump*lo
                if cut and (d<0 or x1-x0>24 or y1-y0>24 or min(A[ia,ja],A[ib,jb],A[ic,jc])<.6):continue
                if za>=zb and za>=zc:fi,fj=ia,ja
                elif zb>=zc:fi,fj=ib,jb
                else:fi,fj=ic,jc
                for q in range(y0,y1+1):
                    for p in range(x0,x1+1):
                        x=p+.5;y=q+.5;l1=((x-xa)*(yc-ya)-(xc-xa)*(y-ya))/d;l2=((xb-xa)*(y-ya)-(x-xa)*(yb-ya))/d;l0=1-l1-l2
                        if l0<-1e-5 or l1<-1e-5 or l2<-1e-5:continue
                        if cut:
                            if hi>R[q,p]:R[q,p]=hi;UR[q,p]=fj;VR[q,p]=fi
                            continue
                        z=l0*za+l1*zb+l2*zc;u=l0*ja+l1*jb+l2*jc;v=l0*ia+l1*ib+l2*ic
                        if z<Z1[q,p]*(1-jump):
                            if Z1[q,p]<1e8:Z2[q,p]=Z1[q,p];U2[q,p]=U1[q,p];V2[q,p]=V1[q,p]
                            Z1[q,p]=z;U1[q,p]=u;V1[q,p]=v
                        elif z<Z1[q,p]:Z1[q,p]=z;U1[q,p]=u;V1[q,p]=v
                        elif z>Z1[q,p]*(1+jump) and z<Z2[q,p]:Z2[q,p]=z;U2[q,p]=u;V2[q,p]=v
def key(l,T,folder=None):
    k=(l,T,folder)
    if k not in _K:
        for q in [q for q in _K if q[0]==l][:-2]:_K.pop(q)
        _K[k]=Key(l,T,folder)
    return _K[k]
CALM=lambda T:1-float(ss(25.6,27.7,T))                                                                                # at the end everything stands where still 03 has it
TR=np.array([-1.55,.20])
def sway(l,P,T):
    """metres. ivy: leaves that stand out from the bark nod in a slow breath of air, every one a little differently. wisteria: the long bunches swing, most at their lower ends"""
    x,y,z=P[...,0],P[...,1],P[...,2]
    if l=='I':
        o=np.clip(np.hypot(x-TR[0],y-TR[1])-.86,0,.9);k=CALM(T)*(.0010+.026*o/(o+.35));g=.55+.45*math.sin(.42*T+.6);a=np.sin(1.35*T+x*2.1+z*1.7)*g+.40*np.sin(2.3*T+x*5+z*6+y*4)+.10*np.sin(3.7*T+x*11-z*13+y*9);b=np.sin(1.05*T+1.+y*3-z*2)*g+.40*np.sin(2.7*T+x*6-z*5);return np.stack([k*a,k*.4*b,k*.55*b],-1)
    if l=='W':o=np.clip(3.7-z,0,1.6);k=CALM(T)*.016*o;g=.6+.4*math.sin(.31*T+2);a=np.sin(1.0*T+x*1.7+y*1.1)*g+.35*np.sin(1.9*T+x*7+y*5);return np.stack([k*a,k*.3*a,.0*x],-1)
def carry(k,c,w,h,T):
    """the key as this camera sees it → light × cover and cover, how sure we are, distance"""
    H,W=k.Z.shape;f=k.W/2/(k.c['tan']*OVER);x=((np.arange(W)+k.x0+.5-k.W/2)/f).astype(np.float32);y=((k.H/2-(np.arange(H)+k.y0+.5))/f).astype(np.float32);z=np.where(k.V,k.Z,1.).astype(np.float32);Rk=k.c['R'].astype(np.float32);R=c['R'].astype(np.float32);X,Y=x[None]*z,y[:,None]*z
    if k.l in'IW' and CALM(T)>0:P=X[...,None]*Rk[0]+Y[...,None]*Rk[1]+z[...,None]*Rk[2]+k.c['eye'].astype(np.float32);q=(P+sway(k.l,P,T).astype(np.float32)-c['eye'].astype(np.float32))@R.T;xn,yn,zn=q[...,0],q[...,1],q[...,2]
    else:M=Rk@R.T;t=((k.c['eye']-c['eye'])@c['R'].T).astype(np.float32);xn,yn,zn=[X*M[0,i]+Y*M[1,i]+z*M[2,i]+t[i] for i in range(3)]
    fc=w/2/c['tan'];ok=k.V&(zn>.06);zi=np.where(ok,zn,1.);xs=(w/2+xn/zi*fc).astype(np.float32);ys=(h/2-yn/zi*fc).astype(np.float32);zn=np.where(ok,zn,0).astype(np.float32);N=lambda v:np.full((h,w),v,np.float32);Z1,U1,V1,Z2,U2,V2,B,UB,VB=N(1e9),N(-9),N(-9),N(1e9),N(-9),N(-9),N(0),N(-9),N(-9)
    _net(xs,ys,zn,k.C[...,3],w,h,Z1,U1,V1,Z2,U2,V2,B,UB,VB,JUMP);g=lambda U,V,m:cv2.remap(k.C,U,V,m,borderMode=cv2.BORDER_CONSTANT)
    a1=(Z1<1e8);O=np.maximum(g(U1,V1,cv2.INTER_CUBIC),0)*a1[...,None];O[...,3]=np.minimum(O[...,3],1);s2=(Z2<1e8)&(O[...,3]<.995)
    if s2.any():O=O+(1-O[...,3:])*np.clip(g(U2,V2,cv2.INTER_LINEAR),0,None)*s2[...,None]
    r=(B>0)&~a1&~(Z2<1e8)
    if r.any():O=np.where(r[...,None],g(UB,VB,cv2.INTER_NEAREST),O)
    Zo=np.where(a1,np.where((O[...,3]>.5)&(cv2.remap(k.C[...,3],U1,V1,cv2.INTER_LINEAR)<.3)&(Z2<1e8),Z2,Z1),np.where(B>0,B,1e3));e=np.where(r,.004,1.).astype(np.float32);hh,ww=k.Z.shape
    if k.l=='F':e=np.where(a1|r,e,1e-5)
    # near the edges of the key picture the other key takes over
    q=(np.stack(np.meshgrid((np.arange(w)+.5-w/2)/fc,(h/2-np.arange(h)-.5)/fc),-1)).astype(np.float32);zz=np.minimum(Zo,60.);t=((c['eye']-k.c['eye'])@k.c['R'].T).astype(np.float32);M=R@Rk.T;xk,yk,zk=[(q[...,0]*M[0,i]+q[...,1]*M[1,i]+M[2,i])*zz+t[i] for i in range(3)];zk=np.maximum(zk,.05);mx=k.W/2+xk/zk*f-k.x0;my=k.H/2-yk/zk*f-k.y0;e=e*np.clip(np.minimum(np.minimum(mx,ww-mx),np.minimum(my,hh-my))/8,1e-4,1);return O.astype(np.float32),e.astype(np.float32),np.minimum(Zo,110.).astype(np.float32)
def closed(O,Z):
    """the trunk again without holes, now that it has been carried: where deep furrows of the bark moved past each other, the bark around closes the gap"""
    h,w=Z.shape;n,lb,st,_=cv2.connectedComponentsWithStats((O[...,3]<.9).astype(np.uint8));k=np.array([0<i and st[i,0]>0 and st[i,1]>0 and st[i,0]+st[i,2]<w and st[i,1]+st[i,3]<h and st[i,4]<1200 for i in range(n)])
    if not k.any():return O,Z
    m=k[lb];q=np.dstack([O,Z*O[...,3]])*(O[...,3:]>.9);q=cv2.GaussianBlur(q,(0,0),1.6)+.01*cv2.GaussianBlur(q,(0,0),7.)+1e-4*cv2.GaussianBlur(q,(0,0),25.);a=np.maximum(q[...,3:4],1e-7)
    O=np.where(m[...,None],np.dstack([q[...,:3]/a,np.ones_like(Z)]),O).astype(np.float32);return O,np.where(m,q[...,4]/a[...,0],Z).astype(np.float32)
def layer(l,c,w,h,T,folder=None):
    """→ light × cover and cover, distance; from the two keys around this moment"""
    Ts=times(l,folder)
    if not Ts:return None
    t=min(max(T,Ts[0]),Ts[-1]);i=max(0,min(int(np.searchsorted(Ts,t,'right'))-1,len(Ts)-1));a=Ts[i];b=Ts[min(i+1,len(Ts)-1)];la,lb,lt=[math.log(WAY.at(q)['d']) for q in(a,b,t)];u=float(np.clip((lt-la)/(lb-la),0,1)) if b>a else 0.;u=u*u*(3-2*u);O=0;Z=0;W=0;WZ=0
    for q,g in((a,1-u),(b,u)):
        if g<=1e-6:continue
        o,e,r=carry(key(l,q,folder),c,w,h,T);g=g*e+1e-6;O=O+g[...,None]*o;q_=g*(o[...,3]+1e-4);Z=Z+q_*r;WZ=WZ+q_;W=W+g                         # the distance comes from the key that sees the thing: one that looks past it must not draw it into the bright mist far behind
    O=O/W[...,None];O[...,3]=np.clip(O[...,3],0,1);O[...,:3]=np.maximum(O[...,:3],0);Z=(Z/WZ).astype(np.float32);O=O.astype(np.float32);return closed(O,Z) if l=='T' else (O,Z)
SHUT=float(os.environ.get('SHUT',.42))/24                                                                             # how long the shutter is open: at 24 pictures a second thin things near the edge would jump instead of glide
def glide(Q,Z,c,centre=None):
    """the short streak that everything draws while the lens backs away: along the line to the middle, longer for near things. Z in metres (or one number)"""
    if SHUT<=0:return Q
    h,w=Q.shape[:2];T=c['T'];a,b=WAY.at(T-.02),WAY.at(T+.02);vd=(b['d']-a['d'])/.04;vt=math.log(b['tan']/a['tan'])/.04;e=(vd/np.maximum(Z,.12)+vt)*SHUT;m=float(np.max(e))*w/2
    if m<.35:return Q
    n=int(min(9,max(3,math.ceil(m/1.6))))|1;cx,cy=centre or(w/2,h/2);X,Y=np.meshgrid(np.arange(w,dtype=np.float32)+.5-cx,np.arange(h,dtype=np.float32)+.5-cy);O=0;e=np.float32(e) if np.ndim(e)==0 else cv2.GaussianBlur(e.astype(np.float32),(0,0),2.)
    for t in (np.arange(n)+.5)/n-.5:k=1+np.float32(t)*e;O=O+cv2.remap(Q,(X*k+cx-.5).astype(np.float32),(Y*k+cy-.5).astype(np.float32),cv2.INTER_LINEAR if abs(t)>1e-6 else cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
    return (O/n).astype(np.float32)
ST=(-46,-34,-25,-18,-13,-9.4,-6.6,-4.4,-2.7,-1.3,0,1.,2.,3.2,4.7,6.6,9.,12,16,21,27,35,46,60,78)
def lens(Q,Z,c,full=False):
    """Q light × cover, cover. cut into slices by how blurred they are, every slice blurred, laid over each other from near to far"""
    h,w=Z.shape;f=w/2/c['tan'];r=f*c['ap']*(1/c['foc']-1/np.maximum(Z,.05));m=Q[...,3]>.02
    if not m.any():return Q
    lo,hi=np.percentile(r[m][::7],(.3,99.7))
    if hi<.45 and lo>-.45:return Q
    st=[q for q in ST if lo-(4+abs(lo)*.35)<q<hi+4+hi*.35] or [0.];O=np.zeros_like(Q);S=np.zeros((h,w,1),np.float32);A=S.copy()
    for i,q in enumerate(st):
        a=st[i-1] if i else -1e9;b=st[i+1] if i+1<len(st) else 1e9;g=np.where(r<q,np.clip((r-a)/(q-a),0,1) if i else 1.,np.clip((b-r)/(b-q),0,1) if i+1<len(st) else 1.).astype(np.float32)
        if g.max()<=0:continue
        B=mix.blurdisc(np.dstack([Q[...,:3]*g[...,None],Q[...,3]*g]),abs(q));al=np.clip(B[...,3:],0,1);O[...,:3]+=(1-A)*B[...,:3];A+=(1-A)*al;S+=al
    S=np.ones_like(S) if full else np.clip(S,0,1);k=S/np.maximum(A,1e-3);O[...,:3]*=k;O[...,3:]=S;return O
_BM={}
SHAFT=lambda T:float(ss(math.log(1.6),math.log(6.),math.log(WAY.at(T)['d'])))
def beams(T,step=3/24):
    """the mist changes slowly: worked out every third frame, evenly between"""
    i=math.floor(T/step+1e-6);u=T/step-i;u=0. if u<1e-4 else u
    for j in (i,i+1)[:1 if u==0 else 2]:
        if j not in _BM:
            for q in [q for q in _BM if q not in(i,i+1)]:_BM.pop(q)
            _BM[j]=mix.beams(WAY.at(j*step),gx=320,nz=120,shaft=SHAFT(j*step))
    a=_BM[i]
    if u==0:return a
    b=_BM[i+1];return a[0]*np.float32(1-u)+b[0]*np.float32(u),a[1]*np.float32(1-u)+b[1]*np.float32(u),a[2]
def wood(T,w,h,c=None,shaft=1.,layers=NEAR,folder=None,clear=False,fade={}):
    """→ the wood behind the flower as the lens sees it (light), distances of what is seen, the mist"""
    c=c or WAY.at(T);B=beams(T);O=None;Zo=None
    for l in layers:
        q=layer(l,c,w,h,T,folder)
        if q is None:continue
        Q,Z=q
        if not clear:
            Fo,To=mix.lay(Z,B);Q=np.dstack([Q[...,:3]*To[...,None]+Fo*Q[...,3:],Q[...,3]])
            if l=='F':a,t=mix.tower(c,w,h);g=mix.sm(80,93,Z)[...,None]*mix.K['tower'];Q[...,:3]*=(1-g*(a-.35*t)[...,None]*np.array([1.,.90,.72],np.float32))
            Q=glide(lens(Q,Z,c,l=='F'),Z,c)
        if l in fade:Q=Q*fade[l]
        if O is None:O=Q[...,:3].copy();Zo=Z.copy()
        else:O=O*(1-Q[...,3:])+Q[...,:3];Zo=np.where(Q[...,3]>.5,Z,Zo)
    return O,Zo,B,c
if __name__=='__main__':
    import film,time;d=dict(x.split('=') for x in sys.argv[1:] if '=' in x);w=int(d.get('w',1920))
    for x in sys.argv[1:]:
        if '=' in x:continue
        t=time.time();T=float(x);O,Z,B,c=wood(T,w,round(w*804/1920),shaft=float(ss(math.log(1.6),math.log(6.),math.log(WAY.at(T)['d']))),layers=d.get('layers',NEAR),folder=OUT+'f/'+d['from']+'/' if 'from' in d else None,clear='clear' in d);J=film.look(O,.13,contrast=1.45,colour=1.27,bloom=.07,vignette=.14);cv2.imwrite(OUT+f"look/{d.get('pre','w')}{round(T*1000):05d}.png",J[...,::-1]);print(T,round(time.time()-t,1),'s')
