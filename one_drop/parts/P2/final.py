"""P2 final, 27.6 to 58.6 s at 1920 x 804: puts everything together.   picture(T) → the finished frame (8-bit RGB, no grain)
   28 to 38 s    the approved still 03 and the key pictures of the wood from further back (fkeys.py → data/parts/P2/fk), moved to where the camera is, leaves and water moving a little; my own trees and bushes in front (forest.py)
   36 to 48 s    my forest, up through the treetops          45 to 58.6 s   the land (fland.py)          over all of it the mist, worked out fresh
   python3 final.py test w T T …   single pictures → scratch folder          the frames: fmake.py"""
import sys,os,math,time,ctypes as C,numpy as np,cv2
os.environ.setdefault('FILM','final');HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,os.path.dirname(os.path.dirname(HERE))]
import film,way,wood as Wd,forest as Fo,kit
from film import ss
P,F32,F64=Wd.P,Wd.F32,Wd.F64;DK=os.environ.get('P2DATA',Wd.ROOT+'/data/parts/P2')+'/fk/';L_=Fo.L_;L_.carry2.argtypes=[C.c_void_p,C.c_void_p,C.c_double,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_float,C.c_float,C.c_void_p,C.c_void_p,C.c_double,C.c_int,C.c_int,C.c_float]+[C.c_void_p]*3
TK=[28.9,29.7,30.4,31.1,31.8,32.5,33.2,33.9,34.6,35.3,36.1,36.9,37.7,38.5]                                 # when the key pictures are taken (jobs.txt)
def keys():return [28.1]+[t for t in TK if os.path.exists(DK+f'{round(t*100)}.npz')]
Wd.VEIL=tuple((a,b*.55) for a,b in Wd.VEIL)                                                           # real trees stand there now: less mist needed in front of them
KEYS=keys();_kc={};GOLD=1.
def photo(T):
    """key picture T: camera, light and share of the mist already in front, distance, what sways"""
    if T not in _kc:
        K=way.at(T)
        if T==28.1:
            I=np.load(Wd.ROOT+'/out/03_woods.npy').astype(np.float32);z=Wd._still_z();b,w,col=Wd.cond(28.1);b.kap=0;Wd._l.set_fine(3);M=Wd.mist(K,b,w,col,480,201,130,8);m=Wd.lay(z,M);C4=np.concatenate([I-m[...,:3],m[...,3:]],-1);S=None
        else:q=np.load(DK+f'{round(T*100)}.npz');I,z,zf=[q[k].astype(np.float32) for k in('I','z','zf')];C4=np.concatenate([I,(zf-z)[...,None]],-1);S=np.ascontiguousarray(calm(q['s']))
        _kc[T]=(K,F32(C4),F32(z),S)
        for q in list(_kc):
            if q<T-3:del _kc[q]
    return _kc[T]
def calm(s):
    """what sways, without hard borders; water keeps its place"""
    w=cv2.erode((s==255).astype(np.uint8),np.ones((3,3),np.uint8));a=cv2.GaussianBlur(np.where(s==255,0,s).astype(np.float32),(0,0),1.6);return np.where(w>0,255,np.minimum(a,200)).astype(np.uint8)
def shot(k,K,T,M,w,h):
    k_,C4,z,S=photo(k);O=np.zeros((h,w,4),np.float32);Z=np.empty((h,w),np.float32);G=np.empty((h,w),np.float32);am=ss(28.9,31.,T)
    L_.carry2(P(F64(way.towood(k_['eye']))),P(F64(k_['R']@way.M.T)),k_['f'],z.shape[1],z.shape[0],P(z),P(C4),P(S) if S is not None else None,T,am,P(F64(way.towood(K['eye']))),P(F64(K['R']@way.M.T)),K['f'],w,h,.72,P(O),P(Z),P(G))
    if k==28.1:m=Wd.lay(Z,M);J=O[...,:3]*(m[...,3]/np.maximum(O[...,3],m[...,3]*.9))[...,None]+m[...,:3]
    else:m=Wd.lay(F32(np.where(G>0,np.maximum(Z+O[...,3],.5),1e8)),M);J=O[...,:3]*m[...,3:]+m[...,:3]
    return J,Z,G
def photos(T,M,w,h):
    """the key pictures on both sides of this moment, melted → light, distance, how sure, how much of them is still there"""
    K=way.at(T);i=min(int(np.searchsorted(KEYS,T)),len(KEYS)-1)
    if T<=KEYS[0]:J,Z,G=shot(KEYS[0],K,T,M,w,h);return F32(J),F32(Z),F32(G>0),fade(T,Z,K['L'],h,w)
    a,b=KEYS[i-1],KEYS[i]
    if T>=b:J,Z,G=shot(b,K,T,M,w,h);return F32(J),F32(Z),Wd.edge(G,2+w*.07*ss(b,b+.8,T)),fade(T,Z,K['L'],h,w)
    A,B=shot(a,K,T,M,w,h),shot(b,K,T,M,w,h);t=ss(a+.10*(b-a),b,T);ea=Wd.edge(A[2],2+w*.035*ss(a,a+.5,T));wa=(1-t)*ea*np.where(A[2]>.5,1,.03);wb=(t+(1-t)*(1-ea)+1e-3)*np.where(B[2]>.5,1,.03)*(B[2]>0);wa=wa*(1-pool(K,A[1],w,h)) if a==28.1 else wa;s=wa+wb+1e-9;wa=(wa/s).astype(np.float32);wb=(wb/s).astype(np.float32);Z=np.where(wa>wb,A[1],B[1])
    return F32(A[0]*wa[...,None]+B[0]*wb[...,None]),F32(Z),F32(np.maximum(ea*(A[2]>0),Wd.edge(B[2],w*.05)*(B[2]>0))),fade(T,Z,K['L'],h,w)
def pool(K,Z,w,h):
    """the pool above the step has stones in the final film, which still 03 lacks: there the first key picture counts, not the still"""
    x=(np.arange(w)+.5-w/2)/(K['f']*w);y=(h/2-np.arange(h)-.5)/(K['f']*w);X,Y=np.meshgrid(x,y);R=K['R']@way.M.T;e=way.towood(K['eye']);W=e+Z[...,None]*(X[...,None]*R[0]+Y[...,None]*R[1]+R[2]);sm=lambda a,b,q:(lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1));return (sm(6.2,6.9,W[...,1])*(1-sm(14.2,15.,W[...,1]))*(1-sm(1.0,1.5,np.abs(W[...,0]-Wd.P0.stream(np.clip(W[...,1],-14,40)))))*(1-sm(.25,.6,W[...,2]))*(Z<60)).astype(np.float32)
def fade(T,Z,L,h,w):
    """the photographed wood gives way to my forest: what is far goes first, deep in the mist, the real ground at our feet last"""
    x=np.clip(Z/L,0,1.3);d=np.clip((.75-x)/.45,0,1);t=(T-(35.5+1.5*d))/2.1;t=np.clip(t,0,1);return F32(1-t*t*(3-2*t))
FADED=39.3
def mist(T,K,b,wd,col):
    """the mist of the approved film (wood.mist), with grain down to a few points of the full picture. how thick it is: worked out finely; where the sun reaches it: as finely as before, which is what gives the soft gold edges"""
    if os.environ.get('COARSE'):return Wd.mist(K,b,wd,col,nm=8 if b.calm>0 else 4)                       # quick looks
    e=P(F64(way.towood(K['eye'])));R=P(F64(K['R']@way.M.T));asp=402/960;l=Wd._l;(gx,gy,nz)=(448,188,96) if T<43.2 or T>52.3 else (528,221,112);(cx,cy,cz)=(240,100,60);C_=C.addressof
    zc=Wd.zgrid(K['L'],cz);A=[np.empty((cy,cx,cz),np.float32) for _ in range(4)];l.set_fine(3);l.march(e,R,K['f'],asp,cx,cy,cz,P(zc),C_(wd),C_(b),8 if b.calm>0 else 4,*map(P,A));Vb=A[3]
    zn=Wd.zgrid(K['L'],nz);F=[np.empty((gy,gx,nz),np.float32) for _ in range(4)];ks=wd.ksh;wd.ksh=0.;l.set_fine(4);l.march(e,R,K['f'],asp,gx,gy,nz,P(zn),C_(wd),C_(b),4,*map(P,F));l.set_fine(3);wd.ksh=ks
    def blur(a,s):
        o=np.empty_like(a);n=a.shape[2]
        for q in range(0,n,4):o[...,q:q+4]=cv2.GaussianBlur(a[...,q:q+4].copy(),(0,0),s).reshape(a.shape[0],a.shape[1],-1)
        return o
    def up(a):
        """coarse to fine cells"""
        b_=np.stack([cv2.resize(a[...,q],(gx,gy),interpolation=cv2.INTER_LINEAR) for q in range(cz)],-1);i=1+(np.arange(nz)+.5-1)*(cz-1)/(nz-1)-.5;i=np.clip(i,0,cz-1.001);j=i.astype(int);f=(i-j).astype(np.float32);o=np.empty((gy,gx,nz),np.float32)
        for q in range(nz):o[...,q]=b_[...,j[q]]*(1-f[q])+b_[...,j[q]+1]*f[q]
        return o
    Vb=up(blur(Vb,.8));Sw,Vw,Sb=F[0],blur(F[1],.8),blur(F[2],.8);soft=up(blur(blur(A[1],.8),7.)) if wd.wk>.02 else Vw;Fo_=np.empty((gy,gx,nz,3),np.float32);To=np.empty((gy,gx,nz),np.float32);l.cumul(e,R,K['f'],asp,gx,gy,nz,P(zn),P(F64(Wd.SUN)),P(Sw),P(Vw),P(soft),P(Sb),P(Vb),P(F32(col)),Wd.K3['g'],.70,Wd.K3['scatter'],P(Fo_),P(To));return Fo_,To,zn
_mo={}
def moth(o,T,K,M,w,h):
    """the moth on the flower: P1's small clean picture of it, laid in at the flower's distance before the mist, smaller exactly as the flower is (parts/P1/FINAL.txt). it keeps the place it has beside the drop at 28.1 s"""
    import json
    if not _mo:
        q=Wd.ROOT+'/data/parts/P1/moth_small';j=json.load(open(q+'.json'));k=way.at(28.1);x,y,d=way.see(k,DROP(),1920,804);_mo.update(C=np.load(q+'.npy').astype(np.float32),j=j,off=(j['at_28_1']['drop_in_frame'][0]-float(np.ravel(x)[0]),j['at_28_1']['drop_in_frame'][1]-float(np.ravel(y)[0])),k=j['at_28_1']['scale']*k['L']/k['f'])
    C,j=_mo['C'],_mo['j'];x,y,_=way.see(K,DROP(),w,h);g=_mo['k']*K['f']/K['L']*w/1920;r=g/j['at_28_1']['scale'];X=float(np.ravel(x)[0])+_mo['off'][0]*r;Y=float(np.ravel(y)[0])+_mo['off'][1]*r                                   # g: points of this picture for one point of the small one
    x0=int(np.floor(X-j['drop_in_picture'][0]*g))-1;y0=int(np.floor(Y-j['drop_in_picture'][1]*g))-1;W=int(np.ceil(C.shape[1]*g))+3;H=int(np.ceil(C.shape[0]*g))+3;n=max(4,int(np.ceil(1.5/max(g,.02))));n=min(n,24)
    if x0<0 or y0<0 or x0+W>w or y0+H>h:return o
    u=(x0+(np.arange(W*n)+.5)/n-X)/g+j['drop_in_picture'][0]-.5;v=(y0+(np.arange(H*n)+.5)/n-Y)/g+j['drop_in_picture'][1]-.5;S=cv2.remap(C,*np.meshgrid(u.astype(np.float32),v.astype(np.float32)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);S=S.reshape(H,n,W,n,4).mean((1,3))
    m=Wd.lay(F32(np.full((h,w),K['L'])),M)[y0:y0+H,x0:x0+W];a=np.clip(S[...,3:],0,1)*Wd.SEEN;o=np.ascontiguousarray(o);q=o[y0:y0+H,x0:x0+W];q[:]=q*(1-a)+S[...,:3]*Wd.SEEN*m[...,3:]+a*m[...,:3];return o
def DROP():return way.wood(Wd.P0.FLOWER+np.array([.004,-.02,-.0185]))
def linear(T,w=1920,N=None,test=False,sway=1.):
    Fo.scene();h=round(w*804/1920);K=way.at(T);b,wd,col=Wd.cond(T);M=mist(T,K,b,wd,col);o=0;Wd.SEEN=1.;Wd.FARZ=None
    if T<Wd.NEAR[1]:
        o,Zm,seen=Fo.picture(T,w,M,N or (10 if T<34 else 14 if T<37 else 15 if T<43.5 else 12),(lambda t:photos(t,M,w,h)) if T<FADED and len(KEYS)>1 else None,sway=sway*ss(28.6,30.,T));Wd.SEEN=seen;Wd.FARZ=Zm if T>Wd.LAND[0] else None
    if T>Wd.LAND[0]:
        import fland as Al;I,z=Al.draw(T,w,4) if test else Al.steady(int(round(T*24)));x=(np.arange(w)+.5-w/2)/(K['f']*w);y=(h/2-np.arange(h)-.5)/(K['f']*w);za=np.where(z>50,z,1e8)/np.sqrt(1+x[None]**2+y[:,None]**2);m=Wd.lay(F32(za),M);g=Wd.share(T,K['L'],z);o=o*(1-g)+g*Wd.veil(T,Al.behind(Al.shown(I,z,None if test else T),Wd.LOOK03),z,m)
    if T<46:o=moth(o,T,K,M,w,h)
    if T<46:                                                                                             # the flower: one gold light, and the drop's spark
        x,y,_=way.see(K,way.wood(Wd.P0.FLOWER+np.array([0,0,.012])),w,h);gx,gy,_=way.see(K,way.wood(Wd.P0.FLOWER+np.array([.004,-.02,-.0185])),w,h);o=np.ascontiguousarray(o.astype(np.float64));s=w/1920;g=Wd.glow(T);g=(g[0]*Wd.SEEN,g[1]*Wd.SEEN,g[2])
        if g[0]>0:kit.splat(o,[gx],[gy],np.array([[1.,.86,.62]])*Wd.K3['glint']*s*s*g[0],.75*max(s,.5))
        for (sg,c) in((5.,(30.,15.,2.2)),(13.,(56.,28.,5.)),(38.,(92.,50.,16.))):kit.splat(o,[x],[y],np.array([c])*Wd.K3['halo']*s*s*g[1]*(1.6 if sg==5. else 1.),max(sg*s*g[2],.6))
    return o.astype(np.float32)
def picture(T,w=1920,test=False,**k):
    if T>=Wd.CLEAR:import fland as Al;I,z=Al.draw(T,w,4) if test else Al.steady(int(round(T*24)));return np.clip(Al.shown(I,z,None if test else T)*255+np.random.default_rng(int(T*24)).uniform(-.5,.5,I.shape[:2]+(1,)),0,255).round().astype(np.uint8)
    return Wd.quieten(T,film.look(linear(T,w,test=test,**k),frame=int(round(T*24)),**Wd.look_of(T)))
if __name__=='__main__':
    S='/tmp/claude-0/s/325160146313/scratchpad/p2f/';w=int(sys.argv[2]);N=next((int(q[2:]) for q in sys.argv if q[:2]=='N='),None)
    for T in map(float,[q for q in sys.argv[3:] if '=' not in q]):t=time.time();c=time.process_time();I=picture(T,w,test=True,N=N);print(T,f'{time.time()-t:.1f}s cpu {time.process_time()-c:.1f}',flush=True);cv2.imwrite(f'{S}g_{T:05.2f}.png',I[...,::-1])
