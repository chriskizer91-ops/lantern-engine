"""the calculated web of still 12 for a moving camera. everything in camera axes around the knot, Mpc.
   W=Web(scale); W.light(D,f,…) → linear light like look12c.py before its develop()"""
import os,sys,json,math,time,ctypes as C,numpy as np,cv2
from prep import _l,_p,CACHE,ONE,WD
from kit import kelvin
LU=np.array([.2126,.7152,.0722]);F0=960/math.tan(math.radians(25));D0=536.1267
V1=np.array([.17,.10,.95]);V2=np.array([.34,.16,.85]);R1=np.array([.80,.34,.52]);G1=np.array([1.,.56,.17]);G2=np.array([1.,.72,.38])
COL=np.stack([V1*0,V1*.1,V1*.9,V2,(.5*V2+.5*R1)*.9,G1*.35,G2*.2]);AMP=np.minimum(np.exp(math.log(.3)+1.1*np.arange(7)),110)**.36;BLUR=[0,3.,1.6,.8,0,0,0]
def fog(z,far,near):z=np.asarray(z,float);return np.exp(-np.maximum((z-1)/far,0)**1.5-np.maximum((1-z)/near,0)**1.6)
def dots(I,x,y,s,c):
    Q=np.stack([x,y,np.broadcast_to(s,np.shape(x))],1).astype(np.float32);c=np.ascontiguousarray(c,np.float32);_l.dots(_p(Q),_p(c),len(Q),I.shape[1],I.shape[0],_p(I));return I
def ovals(I,x,y,a,b,an,c):
    Q=np.stack([x,y,a,b,an],1).astype(np.float32);c=np.ascontiguousarray(c,np.float32);_l.ovals(_p(Q),_p(c),len(Q),I.shape[1],I.shape[0],_p(I));return I
def gas(X,B,D,f,W,H,far=.07,near=.075,fl=.04,nb=7,G=None,gs=16.,off=(0.,0.)):
    C.c_float.in_dll(_l,'CX').value,C.c_float.in_dll(_l,'CY').value=map(float,off)
    o=np.empty((H,W,nb),np.float32);G=None if G is None else np.ascontiguousarray(G,np.float32);_l.gas(_p(X),_p(B),len(X),D,f,W,H,far,near,fl,nb,_p(G),0 if G is None else G.shape[1],0 if G is None else G.shape[0],gs,_p(o));return o
def images(p,c,R,L,D=650.,mx=8.,z0=-130.,z1=170.):
    """all copies of the box's points inside the camera's cone, in camera axes. returns places and which one"""
    O=[];J=[]
    for i in range(-2,3):
        for j in range(-2,3):
            for k in range(-2,3):
                q=(p+np.array([i,j,k])*L-c)
                r=np.array([i+.5,j+.5,k+.5])*L-c;zz=R[2]@r
                if abs(zz)>L*.87+max(abs(z0),z1):continue
                z=q@R[2];m=(z>z0)&(z<z1);q=q[m];z=z[m];w=np.where(m)[0];x=q@R[0];y=q@R[1];m=(np.abs(x)<.4663*(z+D)+mx)&(np.abs(y)<.1953*(z+D)+mx);O.append(np.stack([x[m],y[m],z[m]],1));J.append(w[m])
    return np.concatenate(O).astype(np.float32),np.concatenate(J)
def tables():
    p=CACHE+'/web_parts.npz'
    if not os.path.exists(p):
        C=np.load(CACHE+'/cam12.npz');c,R=C['c'],C['R'];g=np.load(WD+'/web384_gals.npz');P,j=images(g['p'].astype(float),c,R,600.);l=g['L'][j].astype(float);red=g['red'][j].astype(float);G=kelvin(np.array([3900,4300,4900,5800,7200,9500.]));t=np.linspace(1,0,6);col=np.stack([np.interp(red,t[::-1],G[::-1,q]) for q in range(3)],1);col/=(col@LU)[:,None]
        s=np.load(WD+'/full12_s_1.3_0.08.npy');s99=np.percentile(s[...,1],99);g99=np.percentile(np.load(WD+'/r12_gas.npy')[...,1],99)
        out=dict(P=P,c=(col*(l**1.3)[:,None]/s99).astype(np.float32),s=np.clip(.5+.10*np.log10(np.maximum(l,.1)/.1),.5,.8).astype(np.float32),L=l.astype(np.float32),s99=s99,g99=g99)
        # the knots: the same dice as look12c.blobs(), written down as spots that belong to a place
        K=np.nan_to_num(np.load(WD+'/r12_knots.npy').astype(float),nan=1.);x,y,z,m,ba,an,_=K.T;r=np.random.default_rng(5);hf=.08;hp,sc,md,rs=1.4,.6,.65,.35;f0=F0
        w=fog(z,hf,hf*1.1)*(m/1e13)**hp/z**1.2;mid=np.hypot(x-960,y-402)<3;big=m>3e13;dice=np.exp(np.clip(r.normal(0,sc,len(w)),-1.3,.45));fac=np.where(mid,1,dice*np.where(big,md,1));w=w*fac;Rr=2.06*(m/1e15)**(1/3)*f0/(z*D0);Rr=Rr*np.where(mid,1,np.exp(r.normal(0,rs,len(Rr))))
        u=np.clip(np.log10(m/2e12)/2.2+r.normal(0,.18,len(m)),0,1);k=w>1e-3;ba=np.where(mid,1,np.clip(ba,.5,1)**.8);sh=np.stack([r.dirichlet([3.,3.,3.]) for _ in range(len(w))]);spots=[]
        def add(q,X,Y,Z,Rr_,ba_,an_,fx,sh_,mid_,r,lump=True):
            """spots of one knot: middle, offset and size in Mpc, light"""
            W=(.42,.33,.25) if mid_ else (.10+.5*sh_[0],.33,.07+.5*sh_[2]);t=sum(W);R=Rr_;ns=0 if mid_ or R<5. or not lump else int(r.integers(3,7));main=1 if ns==0 else r.uniform(.35,.65)
            for sg,wt,e in((.035,W[0],.5),(.13,W[1],1),(.42,W[2],1.15)):a=max(sg*R,.55);b=max(a*(1-(1-ba_)*min(e,1)),.5);spots.append((q,0,0,a*(1+(1-ba_)*.4*e),b,an_,wt/t*(main if sg<.4 else 1)))
            if ns:
                v=r.dirichlet(np.full(ns,.9))*(1-main)*(W[0]+W[1])/t;U=r.normal(0,.55*R,ns);V=r.normal(0,.55*R*ba_**1.5,ns);ca,sa=np.cos(an_),np.sin(an_)
                for i in range(ns):z_=max(.09*R*r.uniform(.6,1.5),.55);spots.append((q,U[i]*ca-V[i]*sa,U[i]*sa+V[i]*ca,z_*1.15,z_*r.uniform(.6,1),r.uniform(0,3.14),v[i]))
        idx=np.where(k)[0]
        for n,q in enumerate(idx):add(n,x[q],y[q],z[q],Rr[q],ba[q],an[q],None,sh[q],mid[q],r)
        HP=[np.stack([(x[idx]-960)/F0*z[idx]*D0,(402-y[idx])/F0*z[idx]*D0,(z[idx]-1)*D0],1)];HM=[m[idx]];HF=[fac[idx]];HU=[u[idx]];HZ=[z[idx]];HI=[mid[idx]];n0=len(idx)
        H=np.load(WD+'/web384_halos.npz');Q,j=images(H['p'].astype(float),c,R,600.,z0=-110.,z1=150.);M=H['M'][j].astype(float);r=np.random.default_rng(77)
        # those the still does not hold: outside its frame, or too far from its lit slice, but met later on the way out
        zr=1+Q[:,2]/D0;X_=960+Q[:,0]/(zr*D0)*F0;Y_=402-Q[:,1]/(zr*D0)*F0;W_=fog(1+Q[:,2]/640,hf,hf*1.1)*(M/1e13)**hp;have={(round(a,1),round(b,1)) for a,b in zip(x[idx],y[idx])};new=(W_>3e-3)&np.array([(round(a,1),round(b,1)) not in have for a,b in zip(X_,Y_)]);dup=((X_>-55)&(X_<1975)&(Y_>-55)&(Y_<859));
        from scipy.spatial import cKDTree
        d_,_=cKDTree(HP[0]).query(Q);new&=d_>.6;Q,M,zr=Q[new],M[new],zr[new];print('knots in the still',n0,'added',len(Q),'of them inside its frame',dup[new].sum());fa=np.exp(np.clip(r.normal(0,sc,len(M)),-1.3,.45))*np.where(M>3e13,md,1);uu=np.clip(np.log10(M/2e12)/2.2+r.normal(0,.18,len(M)),0,1);rr=2.06*(M/1e15)**(1/3)*F0/(zr*D0)*np.exp(r.normal(0,rs,len(M)))
        for i in range(len(Q)):add(n0+i,0,0,zr[i],rr[i],r.uniform(.5,1)**.8,r.uniform(0,np.pi),None,r.dirichlet([3.,3.,3.]),False,r)
        S=np.array(spots);HP=np.concatenate([HP[0],Q]);HM=np.r_[HM[0],M];HF=np.r_[HF[0],fa];HU=np.r_[HU[0],uu];HZ=np.r_[HZ[0],zr];HI=np.r_[HI[0],np.zeros(len(Q),bool)]
        cc=(1-HU)[:,None]*np.array([1.,.70,.52])+HU[:,None]*np.array([1.,.50,.12]);cc=np.where(HI[:,None],np.array([1.,.52,.13]),cc);cc/=(cc@LU)[:,None]
        out|=dict(hP=HP.astype(np.float32),hM=HM,hw=(HM/1e13)**hp*HF,hc=cc,hz=HZ,hmid=HI,S=S);np.savez(p,**out)
    z=np.load(p);return {k:z[k] for k in z}
SOFT=float(os.environ.get('SOFT','.80'))          # smallest point, in pixels of the 1920 picture: smaller ones sparkle when they move
class Web:
    def __init__(s,scale=1.):
        s.S=scale;s.w,s.h=round(1920*scale),round(804*scale);s.t=tables();s.thin(int(os.environ.get('WEB_THIN','1')));q=CACHE+'/web_T99.npy'
        s.T99=1.;s.mem=None;s.core=0.;s.warm=0.;s.hz=None;s.warp=None;s.off=(0.,0.)          # off: where the knot stands, pixels of the 1920 frame from the middle
        if not os.path.exists(q):
            sv=s.S,s.w,s.h;s.S,s.w,s.h=1.,1920,804;T=s.knots(D0,F0);np.save(q,np.percentile(T[...,1],99));s.S,s.w,s.h=sv
        s.T99=float(np.load(q));s.warp=None;s.t['T99_']=s.T99;s.mids=1.;s.midg=0.;s.MIDL=2600.
        import members;s.mem=members.Members(s)
        y,x=np.mgrid[:s.h,:s.w].astype(np.float32);s.x,s.y=(x+.5)/scale-960,(y+.5)/scale-402
    def thin(s,n):
        X=np.load(CACHE+'/web_X.npy',mmap_mode='r');B=np.load(CACHE+'/web_B.npy',mmap_mode='r');s.X=np.ascontiguousarray(X[::n]);s.B=np.ascontiguousarray(B[::n])
        if n>1:s.X[:,3]*=n
    def shift(s,x,y):
        """the slow bending of the picture during the change: a field of displacements, pixels of the 1920 frame, every 16 px"""
        if s.warp is None:return x,y
        G=s.warp.astype(np.float32);u=(x/16).astype(np.float32).reshape(-1,1);v=(y/16).astype(np.float32).reshape(-1,1);n=len(u);m=32000;o=np.concatenate([cv2.remap(G,u[i:i+m],v[i:i+m],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0] for i in range(0,n,m)]) if n else np.zeros((0,2));return x+o[:,0],y+o[:,1]
    def gas(s,D,f,gain=None):
        S=s.S;near=max(D0/D*f/F0-1,0.)          # closer than in still 12 the points of the gas lie further apart: softer by as much
        o=gas(s.X,s.B,D,f*S,s.w,s.h,G=None if s.warp is None else s.warp*S,gs=16*S,off=(s.off[0]*S,s.off[1]*S));I=np.zeros((s.h,s.w,3),np.float32);g=np.ones(7) if gain is None else gain
        for b in range(1,7):
            a=o[...,b];sg=max(BLUR[b]*(1+near),1.5*min(near,.6))*S
            if b>4 and s.core>0:a=a*(1-s.core*np.exp(-(((s.x-s.off[0])**2+(s.y-s.off[1])**2)/(95*(1+near))**2)**1.5)).astype(np.float32)          # the gold gas in the great knot steps back while its galaxies are to be seen
            if sg>.3:a=cv2.GaussianBlur(a,(0,0),sg)
            I+=a[...,None]*(COL[b]*AMP[b]*g[b]).astype(np.float32)
        return I*np.float32(D0/D/float(s.t['g99'])*(f/F0)**-2*(D/D0)**0/S**0)
    def project(s,P,D,f):z=P[:,2]+D;k=f/z;return s.shift(960+s.off[0]+P[:,0]*k,402+s.off[1]-P[:,1]*k)+(z/D,)
    def grains(s,D,f,gain=None,move=None,soft=None):
        t=s.t;I=np.zeros((s.h,s.w,3),np.float32);z=1+t['P'][:,2]/D;w=fog(z,.08,.092)/np.maximum(z,.25)**1.6
        if gain is not None:w=w*gain
        k=np.where(w*t['L']**1.3>2e-5)[0];x,y,_=s.project(t['P'][k],D,f)
        if move is not None:x=x+move[k,0];y=y+move[k,1]
        return dots(I,x*s.S,y*s.S,np.maximum(np.hypot(t['s'][k],0 if soft is None else soft[k]),SOFT)*s.S,s.golden(t['c'][k])*(w[k]*s.S**2)[:,None])
    def golden(s,c):
        """while the grains turn into the light of the fibres they take on its gold"""
        q=.85*s.warm;return c if q<=0 else (c*(1-q)+q*(c@LU)[:,None]*np.array([1.72,.84,.24])).astype(np.float32)
    def knots(s,D,f,gain=None,grow=1.5,move=None,soft=None):
        t=s.t;I=np.zeros((s.h,s.w,3),np.float32);P=t['hP'];z=1+P[:,2]/D;w=fog(z,.08,.088)*t['hw']/z**1.2*(D0/D)**grow
        if gain is not None:w=w*gain
        x,y,_=s.project(P,D,f)
        if move is not None:x=x+move[:,0];y=y+move[:,1]
        if s.mem is not None:          # single galaxies: members.py
            def xy(Q,k):
                u,v,_=s.project(Q,D,f);return (u,v) if move is None else (u+move[k,0],v+move[k,1])
            s.mem.gold=s.golden;s.mem.light(I,D,f,w,s.midg*s.MIDL*float(s.t['T99_'])*(1 if gain is None else gain[s.mem.mid]),xy,soft);w=w*(1-s.mem.share(D,f));w[s.mem.mid]*=s.mids
        q=t['S'];i=q[:,0].astype(int);k=(f/(z*D))/(F0/(t['hz']*D0));ok=w[i]*q[:,6]>2e-4;q=q[ok];i=i[ok];k=k[i];S=s.S;b=0 if soft is None else soft[i]
        return ovals(I,(x[i]+q[:,1]*k)*S,(y[i]+q[:,2]*k)*S,np.hypot(np.maximum(q[:,3]*k,.55),b)*S,np.hypot(np.maximum(q[:,4]*k,.5),b)*S,q[:,5],s.golden(t['hc'][i])*(w[i]*q[:,6]*S*S)[:,None])/np.float32(s.T99)
    def halo(s,D,f,k=1.,big=0.):
        """the weak wide glow around the middle knot. big: more of it, and wider, while the web opens"""
        q=D0/D*f/F0;r=np.hypot(s.x-s.off[0],s.y-s.off[1])/q;return ((1/(1+(r/26)**2)**1.35)[...,None]*np.array([1.,.58,.34],np.float32)+.4*(1/(1+(r/80)**2)**1.6)[...,None]*np.array([.62,.36,.85],np.float32))*np.float32(.012*k)+(0 if big<=0 else ((1.5/(1+(r/34)**2)**1.3)[...,None]*np.array([1.,.60,.36],np.float32)+(1/(1+(r/150)**2)**1.5)[...,None]*np.array([.60,.34,.95],np.float32))*np.float32(.012*big))
    def haze(s,D,f):
        """threads nearer than the lit slice, large and soft, as in still 12: a breath of violet"""
        q=CACHE+'/haze_n.npy'
        if s.hz is None:
            s.hz=(np.load(CACHE+'/haze_X.npy'),np.load(CACHE+'/haze_B.npy'))
            if not os.path.exists(q):np.save(q,[np.percentile(a,99) for a in s._haze(D0,F0)])
        n=np.load(q);A=s._haze(D,f);I=(np.maximum(A[0]/n[0],0)**.7+.5*np.maximum(A[1]/n[1],0)**.7)*.02;return cv2.resize(I,(s.w,s.h),interpolation=cv2.INTER_LINEAR)[...,None]*(.75*V2+.25*R1).astype(np.float32)
    def _haze(s,D,f):
        X,B=s.hz;z=1+X[:,2]/D;o=[];g=np.interp(np.arange(256)/32,[0,2.4,3,4,5,6,8],[0,0,1,1.7,1.6,1.2,1.2])
        for zm,h,bl in((.515,.075,5.3),(.63,.06,4.1)):
            w=np.exp(-((z-zm)/h)**4)*g[B];k=w>.01;Y=X[k].copy();Y[:,3]*=w[k];S=.25;a=gas(Y,np.zeros(len(Y),np.uint8),D,f*S,480,201,far=-1.,nb=2,off=(s.off[0]*S,s.off[1]*S))[...,0]*np.float32((D/D0)**2*(F0/f)**2);o.append(cv2.GaussianBlur(a,(0,0),bl*S*1.15))
        return o
    def dim(s):r=np.hypot(s.x,s.y*1.25)/960;return np.clip(1-.85*np.clip(r-.1,0,1.2)**1.2/1.1,.12,1)[...,None].astype(np.float32)
    def light(s,D,f,gasmap=None,gs=None,gh=None,ms=None,mh=None,soft=(None,None)):
        """gasmap (h,w): how much of the gas is there; gs, gh: how much light each grain and each knot has; ms, mh: how far each has moved"""
        g=s.gas(D,f)
        if gasmap is not None:g=g*gasmap[...,None].astype(np.float32)
        return g*np.float32(.2)+s.grains(D,f,gs,ms,soft[0])*np.float32(.3)+s.knots(D,f,gh,move=mh,soft=soft[1])*np.float32(.42)
def toe(I,k=.03):t=I.mean(-1,keepdims=True);return I*(t/(t+k+1e-9))
LOOK=dict(exposure=0.,contrast=1.18,colour=1.2,bloom=.08,vignette=.1)
if __name__=='__main__':
    import film;t=time.time();S=float((sys.argv+['1'])[1]);w=Web(S);print('load',time.time()-t,flush=True)
    for n in('gas','grains','knots'):t=time.time();c=time.process_time();a=getattr(w,n)(D0,F0);print(n,round(time.time()-t,2),'cpu',round(time.process_time()-c,2),np.percentile(a[...,1],[50,90,99,99.9]).round(3),flush=True)
    t=time.time();I=(toe(w.light(D0,F0))+w.halo(D0,F0))*w.dim();o=film.look(I,**LOOK);print('all',time.time()-t);o=cv2.resize(o,(960,402),interpolation=cv2.INTER_AREA)[...,::-1];q=film.still('12_cosmic_web');P='/tmp/claude-0/s/325160146313/scratchpad/P7/';cv2.imwrite(P+f'w12_{S:g}.png',np.vstack([o,q]));print('mean ours/still',o.reshape(-1,3).mean(0),q.reshape(-1,3).mean(0),'difference',np.abs(o.astype(float)-q).mean())
    g=np.load(WD+'/r12_gas.npy');print('gas orig',np.percentile(g[...,1]/w.t['g99'],[50,90,99,99.9]).round(3));g=np.load(WD+'/full12_s_1.3_0.08.npy');print('grains orig',np.percentile(g[...,1]/w.t['s99'],[50,90,99,99.9]).round(3))
    import resource;print('GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
