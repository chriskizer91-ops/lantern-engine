"""the wood of P1 at any moment, at full size: layers from woodkeys.py (what stands behind something is there too), each carried to the camera of the moment from the two nearest key pictures; fresh mist and beams (mix.py) laid in by distance; the blur of the open lens for every layer by itself; then laid over each other from far to near. the ivy and the wisteria move a little in the air"""
import sys,os,math,glob,numpy as np,cv2;H_='/home/user/lantern-engine/one_drop';sys.path[:0]=[H_+'/parts/P1',H_]
import path as WAY,mix,surf,place as P0
OUT=os.environ.get('ONEDROP_DATA',H_+'/data')+'/parts/P1/';WD=OUT+'f/'+os.environ.get('WOOD','wood')+'/';OVER=1.08;ss=WAY.ss
_T={};_K={};NEAR='FWTHI'                                                                                              # from far to near
def times(l,folder=None):
    f=folder or WD
    if (l,f) not in _T:_T[l,f]=sorted(int(os.path.basename(p)[1:-4])/1000 for p in glob.glob(f+l+'[0-9]*.exr'))
    return _T[l,f]
class Key:
    def __init__(s,l,T,folder=None):
        C,a,z,(x0,y0,W,H)=surf.load((folder or WD)+f'{l}{round(T*1000):05d}.exr');h,w=a.shape;s.l,s.T,s.c=l,T,WAY.at(T);s.x0,s.y0,s.W,s.H=x0,y0,W,H
        if l=='F':z=np.where((a<.5)|(z<=0),110.,z);z=mix.clean(z.astype(np.float32));a=np.ones_like(a)
        if l!='F':                                                                                                    # single rays that slipped past what stands in front are counted as cover although they saw nothing of this layer: they are far too far away
            far=z>s.c['d']+dict(T=2.6,I=3.2,W=9.,H=.7)[l];a=np.where(far,0,a);C=np.where(far[...,None],0,C);z=np.where(far,0,z)
            q=(a>.5).astype(np.uint8)
            a=np.where((a<.5)&(C.max(-1)<.0015*a),0,a)
            if l in 'IWH':a=np.where((a<.10)&(cv2.dilate(q,np.ones((5,5),np.uint8))==0)&(C.max(-1)<.02*np.maximum(a,1e-6)),0,a)
        if l=='T':                                                                                                    # a trunk has no holes: where single rays slipped through the moss the light around closes them
            b=cv2.morphologyEx(a,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));n_,lb,st,_=cv2.connectedComponentsWithStats((b<.6).astype(np.uint8));ok_=np.array([0<i and st[i,0]>0 and st[i,1]>0 and st[i,0]+st[i,2]<w and st[i,1]+st[i,3]<h and st[i,4]<900 for i in range(n_)]);b=np.where(ok_[lb],1.,b).astype(np.float32);b=np.maximum(b,cv2.GaussianBlur(np.where(ok_[lb],1.,0).astype(np.float32),(0,0),1.));m=b>a+.02;q=cv2.GaussianBlur(np.dstack([C,a]),(0,0),1.6)+.01*cv2.GaussianBlur(np.dstack([C,a]),(0,0),7.);C=np.where(m[...,None],C+q[...,:3]/np.maximum(q[...,3:],.002)*(b-a)[...,None],C);zf=cv2.GaussianBlur(np.where(a>.6,z,0).astype(np.float32),(0,0),2.)/np.maximum(cv2.GaussianBlur((a>.6).astype(np.float32),(0,0),2.),1e-3);z=np.where(m,zf,z);a=np.maximum(a,b)
        s.C=np.dstack([C,a]).astype(np.float32);ok=(a>.5)&(z>0);q=ok.astype(np.float32);L=np.where(ok,np.log(np.maximum(z,.05)),0).astype(np.float32);N=np.zeros((h,w),np.float32);M=N.copy();d=math.log(s.c['d']+(1. if l=='F' else 0))
        for sg,k in((1.6,1.),(6.,.02),(24.,5e-4),(100.,1e-5)):                                                        # a smooth sheet of distances that goes on beyond every edge
            r=max(1,int(sg/2.5));f=lambda A:cv2.resize(cv2.GaussianBlur(cv2.resize(A,(max(2,w//r),max(2,h//r)),interpolation=cv2.INTER_AREA) if r>1 else A,(0,0),sg/r),(w,h),interpolation=cv2.INTER_LINEAR);N+=k*f(L*q);M+=k*f(q)
        s.L=((N+1e-8*d)/(M+1e-8)).astype(np.float32)
        if l!='F':z0=np.exp(s.L);z0=np.where(ok,z,z0).astype(np.float32);zm=cv2.medianBlur(z0,5);L=np.where(np.abs(np.log(np.maximum(z0,.05)/np.maximum(zm,.05)))>.10,np.log(np.maximum(zm,.05)),np.log(np.maximum(z0,.05))).astype(np.float32);s.L=cv2.GaussianBlur(L,(0,0),1.3)
        s.R=np.where(ok,L,s.L).astype(np.float32) if l=='F' else s.L                        # L for moving, R as sharp as it was drawn, for the mist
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
        o=np.clip(np.hypot(x-TR[0],y-TR[1])-.86,0,.9);k=CALM(T)*(.0016+.030*o/(o+.35));g=.55+.45*math.sin(.42*T+.6);a=np.sin(1.35*T+x*3.1+z*2.3)*g+.55*np.sin(2.3*T+x*11+z*17+y*9)+.30*np.sin(3.7*T+x*23-z*29+y*19);b=np.sin(1.05*T+1.+y*4-z*3)*g+.6*np.sin(2.7*T+x*19-z*13);return np.stack([k*a,k*.4*b,k*.55*b],-1)
    if l=='W':o=np.clip(3.7-z,0,1.6);k=CALM(T)*.016*o;g=.6+.4*math.sin(.31*T+2);a=np.sin(1.0*T+x*1.7+y*1.1)*g+.35*np.sin(1.9*T+x*7+y*5);return np.stack([k*a,k*.3*a,.0*x],-1)
def carry(k,c,w,h,T):
    n=2;gw,gh=w//n+1,h//n+1;X,Y=np.meshgrid(((np.arange(gw)+.5)*n).astype(np.float32),((np.arange(gh)+.5)*n).astype(np.float32));x=(X/w-.5)*2*c['tan'];y=(.5*h/w-Y/w)*2*c['tan'];R=c['R'].astype(np.float32);ray=x[...,None]*R[0]+y[...,None]*R[1]+R[2];E=c['eye'].astype(np.float32);Rk=k.c['R'].astype(np.float32);f=k.W/2/(k.c['tan']*OVER);dz=float((c['eye']-k.c['eye'])@c['R'][2]);z=np.full((gh,gw),6.,np.float32);sw=k.l in'IW'
    for i in range(6):
        P=E+ray*z[...,None]
        if sw:P=P-(sway(k.l,P,T)-0)
        q=(P-k.c['eye'].astype(np.float32))@Rk.T;q2=np.maximum(q[...,2],.05);mx=k.W/2+q[...,0]/q2*f-k.x0-.5;my=k.H/2-q[...,1]/q2*f-k.y0-.5
        if i<5:z=np.maximum(np.exp(cv2.remap(k.L,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))-dz,.08).astype(np.float32)
    A=np.array([[1/n,0,(.5-.5*n)/n],[0,1/n,(.5-.5*n)/n]]);u=lambda M:cv2.warpAffine(M.astype(np.float32),A,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);mx,my=u(mx),u(my);hh,ww=k.R.shape
    o=cv2.remap(k.C,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT if k.l!='F' else cv2.BORDER_REPLICATE);r=np.maximum(np.exp(cv2.remap(k.R,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))-dz,.08);return o,np.clip(np.minimum(np.minimum(mx+.5,ww-.5-mx),np.minimum(my+.5,hh-.5-my))/6,0,1).astype(np.float32),r
def layer(l,c,w,h,T,folder=None):
    """→ light × cover and cover, distance; from the two keys around this moment"""
    Ts=times(l,folder)
    if not Ts:return None
    t=min(max(T,Ts[0]),Ts[-1]);i=max(0,min(int(np.searchsorted(Ts,t,'right'))-1,len(Ts)-1));a=Ts[i];b=Ts[min(i+1,len(Ts)-1)];la,lb,lt=[math.log(WAY.at(q)['d']) for q in(a,b,t)];u=float(np.clip((lt-la)/(lb-la),0,1)) if b>a else 0.;u=u*u*(3-2*u);O=0;Z=0;W=0
    for q,g in((a,1-u),(b,u)):
        if g<=1e-6:continue
        o,e,r=carry(key(l,q,folder),c,w,h,T);g=g*e+1e-6;O=O+g[...,None]*o;Z=Z+g*r;W=W+g
    O=O/W[...,None];O[...,3]=np.clip(O[...,3],0,1);O[...,:3]=np.maximum(O[...,:3],0);return O.astype(np.float32),(Z/W).astype(np.float32)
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
def wood(T,w,h,c=None,shaft=1.,layers=NEAR,folder=None,clear=False,fade={}):
    """→ the wood behind the flower as the lens sees it (light), distances of what is seen, the mist"""
    c=c or WAY.at(T);B=mix.beams(c,gx=320,nz=120,shaft=shaft);O=None;Zo=None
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
