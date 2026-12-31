"""the river of still 11 becomes strands of the web (194.4 to 198.6 s). nothing is laid over anything else:
   - the camera turns slowly until the river's brightest cluster stands in the middle. the web's knot stands in that cluster from the beginning, and all other strands hang on it, so there is one movement only
   - the river bends onto the two threads that run through the knot (F), and every galaxy settles on a grain of the web of its own (go), its cream light turning into that grain's light on the way
   - the near spirals run away from us until they are points, and those points are knots of the web
   everything is measured from the cluster/knot, in pixels of the 1920 frame"""
import math,numpy as np,cv2
import clock as K,film,web12,real11,near
from clock import ss
from web12 import dots,fog
from river_line import RIVER
sv=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)).astype(np.float32)
def s5(a,b,x):x=min(max((x-a)/(b-a),0.),1.);return x*x*x*(x*(6*x-15)+10)
CL=np.array([(1370.6-960)/K.F11*.7453,(402-306.8)/K.F11*.7453,.7453-1])*K.D11          # the brightest cluster of the river, Mpc, camera axes, home = 0
TR=197.6;A0,A1=194.38,197.75          # the slow turn
def clump(T):z=CL[2]+K.D(T);return CL[0]/z*K.f(T),-CL[1]/z*K.f(T)
turned=lambda T:.45*s5(A0,A1,T)+.55*ss(A0,A1,T)
size=lambda T:K.f(T)/(CL[2]+K.D(T))          # pixels per Mpc at the cluster
# the web's threads through the knot as they stand at 197.5 (read off by eye, pixels)
LEFT=np.array([(960,402),(905,455),(845,515),(790,590),(729,664),(610,655),(520,645),(470,628)],float)-[960,402]
RIGHT=np.array([(960,402),(1020,345),(1085,300),(1130,262),(1180,220),(1236,186),(1290,165),(1370,146),(1410,135),(1500,105),(1560,90)],float)-[960,402]
def along(L,q):
    """places on a line, q = share of its length"""
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))];return np.stack([np.interp(np.asarray(q)*d[-1],d,L[:,i]) for i in(0,1)],1)
class Melt:
    def __init__(s,web,real,nr):
        s.W,s.R,s.N=web,real,nr;from scipy.interpolate import RBFInterpolator;from scipy.spatial import cKDTree;D,f=K.D(TR),K.f(TR);c=np.array(clump(TR))
        # ---- the river line at TR, seen from the cluster, and where it has to lie
        v=RIVER;q=np.stack([(v[:,0]-960)/K.F11*v[:,2]*223,(v[:,1]-402)/K.F11*v[:,2]*223,(v[:,2]-1)*223],1);z=q[:,2]+D;a=np.stack([q[:,0]/z*f,q[:,1]/z*f],1)-c;j=int(np.argmin(np.hypot(*a.T)));d=np.hypot(a[:,0],a[:,1]);l=a[a[:,0]<-25][::-1];r=a[a[:,0]>25];l=np.concatenate([[[0,0]],l]);r=np.concatenate([[[0,0]],r]);t=np.linspace(0,1,15);e=K.size12(TR)/K.size12(197.5)
        A=np.concatenate([along(l,t),along(r,t)[1:]]);B=np.concatenate([along(LEFT*e,t),along(RIGHT*e,np.minimum(t*np.hypot(*np.diff(r,axis=0).T).sum()/np.hypot(*np.diff(RIGHT,axis=0).T).sum()*1.25,1))[1:]]);s.line=B
        X=np.arange(-1700,1701,20.);Y=np.arange(-900,901,20.);gx,gy=np.meshgrid(X,Y);Q=np.stack([gx.ravel(),gy.ravel()],1);d=cKDTree(A).query(Q)[0];fr=np.array([(x,y) for x in range(-1700,1701,425) for y in(-900,900)]+[(x,y) for x in(-1700,1700) for y in range(-450,451,300)],float)
        g=RBFInterpolator(np.concatenate([A,fr]),np.concatenate([B-A,fr*0]),kernel='thin_plate_spline',smoothing=300)(Q);g*=np.exp(-(np.maximum(d-40,0)/230)**2)[:,None];g=cv2.GaussianBlur(g.reshape(gx.shape+(2,)).astype(np.float32),(0,0),1.8);s.F=g;s.g0=(X[0],Y[0],20.)
        ax,bx=np.gradient(g[...,0],20),np.gradient(g[...,1],20);print('river: least stretch',round(float(((1+ax[1])*(1+bx[0])-ax[0]*bx[1]).min()),2),'furthest way',round(float(np.hypot(g[...,0],g[...,1]).max())),flush=True)
        r=np.random.default_rng(21);n=len(real.t['SP']);s.pull=dict(SP=r.beta(1.3,1.1,n).astype(np.float32));h=np.exp(r.normal(0,1.15,n));s.heavy=(h/h.mean()).astype(np.float32);s.fat=np.clip(.55+.13*np.log(np.maximum(h,.2)/.2),.55,1.05).astype(np.float32);s.CROWD=.16
        # ---- every galaxy gets a grain
        t=web.t;P=t['P'];z=P[:,2]+D;gr=np.stack([P[:,0]/z*f,-P[:,1]/z*f],1);w=fog(z/D,.08,.092)/np.maximum(z/D,.25)**1.6;lum=w*t['c'].sum(1);ins=(np.abs(gr[:,0])<1250)&(np.abs(gr[:,1])<650);big=np.where(ins&(lum>np.quantile(lum[ins],.86)))[0];tree=cKDTree(gr[big])
        P=real.t['AP'];z=P[:,2]+D;ok=z>30;z=np.maximum(z,30);p=np.stack([P[:,0]/z*f,-P[:,1]/z*f],1)-c;s.d=s.field(p);y=p+s.d;ins=ok&(np.abs(y[:,0])<1250)&(np.abs(y[:,1])<640);s.i=i=np.where(ins)[0];r=np.random.default_rng(11);d,j=tree.query(y[i],k=28,workers=2);b=big[j];h=14+.5*d[:,:1];pr=lum[b]**.6*np.exp(-(d/h)**2/2)+1e-12;pr=np.cumsum(pr,1);k=(pr<(r.random(len(i))*pr[:,-1])[:,None]).sum(1);s.j=j=b[np.arange(len(i)),np.minimum(k,27)]
        lg=real.t['Ac'][i].sum(1)**.6+1e-9;s.share=(lg/np.bincount(j,lg,len(gr))[j]).astype(np.float32);s.has=np.zeros(len(gr),bool);s.has[j]=True;print('galaxies',len(i),'grains they become',s.has.sum(),'last way, px',np.quantile(np.hypot(*(gr[j]-y[i]).T),[.5,.9,.99]).round(),flush=True)
        # ---- when: outer ones first, neighbours together
        n=cv2.GaussianBlur(np.random.default_rng(3).normal(size=(91,171)).astype(np.float32),(0,0),6);n/=n.std();s.noise=np.stack([n,n],-1)
        def early(p):r=np.minimum(np.hypot(p[:,0],p[:,1]*1.2)/900,1.);return (-.75*r+.16*np.clip(s.field(p,s.noise)[:,0],-1.5,1.5)).astype(np.float32)
        s.early=early;s.e=early(p[i])+r.normal(0,.07,len(i)).astype(np.float32)
        # ---- how close every grain and knot of the web is to the threads the river becomes
        s.line_=np.concatenate([along(LEFT*e,np.linspace(0,1,60)),along(RIGHT*e,np.linspace(0,.8,60))]);s.tree=cKDTree(s.line_)
        # ---- the near spirals become knots
        P=t['hP'];z=P[:,2]+D;h=np.stack([P[:,0]/z*f,-P[:,1]/z*f],1);w=fog(z/D,.08,.088)*t['hw'];x,y,k=nr.place(D,f);q=np.stack([x-960,y-402],1)-c;c_=np.where((np.abs(h[:,0])<1000)&(np.abs(h[:,1])<440)&(np.hypot(*h.T)>70))[0];c_=c_[np.argsort(-w[c_])][:260];s.nk=np.zeros(len(x),int);free=np.ones(len(c_),bool)
        for n in np.argsort(-nr.rows[:,2]):dd=np.hypot(*(h[c_]-q[n]).T)-30*np.log(w[c_]/w[c_].max()+.02);dd[~free]=1e9;m=int(dd.argmin());free[m]=False;s.nk[n]=c_[m]
        s.star=np.zeros(len(P),bool);s.star[s.nk[:]]=True
    def field(s,p,F=None):
        F=s.F if F is None else F;u=((p[:,0]-s.g0[0])/s.g0[2]).astype(np.float32).reshape(-1,1);v=((p[:,1]-s.g0[1])/s.g0[2]).astype(np.float32).reshape(-1,1);m=32000;return np.concatenate([cv2.remap(F,u[i:i+m],v[i:i+m],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0] for i in range(0,len(u),m)])
    def off(s,T):
        """where the cluster (and with it the knot) stands, and how far the real map is moved by the turn"""
        c=clump(T);k=turned(T);return (c[0]*(1-k),c[1]*(1-k)),(-c[0]*k,-c[1]*k)
    # ------------------------------------------------ light of the web's things
    def lit(s,x,y,T,near_=None):
        """x, y from the knot. first dim and from the edges, then everything at 197.8, from the knot outwards"""
        r=np.minimum(np.hypot(x,y*1.2)/960,1.2).astype(np.float32);pre=.45*sv(195.95-1.4*r,197.95-1.15*r,T)
        if near_ is not None:pre=np.maximum(pre,near_)
        return pre+(1-pre)*sv(197.28+.35*r,197.92+.55*r,T)
    def draw(s,T):
        """linear light of the real map and of the web, each before the toe of its scene, and the near spirals"""
        W,R,N,t=s.W,s.R,s.N,s.W.t;D,f=K.D(T),K.f(T);o,sh=s.off(T);W.off=o;R.off=sh;W.warp=None;W.mids,W.midg,W.core=K.MIDS(T),K.MIDG(T),K.CORE(T);own_=ss(195.2,196.5,T);R.soft=.62+.16*ss(194.3,195.6,T);c=np.array(clump(T));kr=size(T)/size(TR);u1=s5(194.9,197.35,T)
        # ---- real map: glow and gas flow along with the galaxies, on their way they turn violet
        grid=None
        if u1>0:gy,gx=np.mgrid[0:52,0:122]*16.;q=np.stack([gx.ravel()-960-o[0],gy.ravel()-402-o[1]],1)/kr;grid=(s.field(q)*np.float32(kr*u1)).reshape(52,122,2)
        R.warp=grid
        def bend(k,x,y):
            if u1<=0 or k=='AP':return x,y
            m=np.isfinite(x);q=np.stack([x[m]-960-o[0],y[m]-402-o[1]],1)/kr;d=s.field(q)*(kr*u1)
            if k in('SP','CP') and T>195.8:p=q+s.field(q);r_,j_=s.tree.query(p);d+=(s.line_[j_]-p)*(np.exp(-(r_/75)**2)*(.62*s.pull[k][m] if k=='SP' else .7)*ss(195.8,197.3,T)*kr)[:,None]          # the glow draws together onto the threads
            x=x.copy();y=y.copy();x[m]+=d[:,0];y[m]+=d[:,1];return x,y
        R.bend=bend;gone={}
        def seen(k,x,y):
            q=np.stack([np.nan_to_num(np.ravel(x)-960-o[0]),np.nan_to_num(np.ravel(y)-402-o[1])],1)/kr;e=s.early(q).reshape(np.shape(x));a,b={'BP':(195.75,197.25),'SP':(196.2,197.6),'CP':(196.1,197.6),'GX':(196.0,197.7)}.get(k,(0,0))
            return 1-sv(a+e,b+e,T)
        # ---- the galaxies themselves. own: the grains take over from the galaxies that have arrived on them
        P=R.t['AP'];z=P[:,2]+D;q=np.where(z>1,f/np.maximum(z,1),np.nan);x=960+sh[0]+P[:,0]*q;y=402+sh[1]-P[:,1]*q;i=s.i;e=s.e;e1=np.minimum(e,0)*.6;u2=sv(195.75+e,197.5+e1,T);m=sv(196.0+e,197.5+e1,T);own=np.float32(ss(197.5,197.7,T));G=t['P'][s.j];zg=G[:,2]+D;gx=960+o[0]+G[:,0]/zg*f;gy=402+o[1]-G[:,1]/zg*f;b=s.d[i]*np.float32(kr*u1);px=x[i]+b[:,0];py=y[i]+b[:,1];px=px+(gx-px)*u2;py=py+(gy-py)*u2;x[i]=px;y[i]=py;keep=np.zeros(len(x),np.float32) if T>196.3 else np.full(len(x),1-ss(195.2,196.3,T),np.float32);keep[i]=1-m
        s.places=(x,y);see=R.see
        def see_(k,D_,f_):return (x,y,z) if k=='AP' else see(k,D_,f_)
        R.see=see_
        try:I=R.light(D,f,(lambda k,x_,y_:keep if k=='AP' else seen(k,x_,y_)*(1-.93*own_ if k=='SP' else 1-.6*own_ if k=='CP' else 1.)) if T>194.75 else None);I=real11.toe(I if own_<=0 else s.crowd(I,D,f,own_,seen))*R.dim()
        finally:R.see=see;R.warp=None;R.bend=None
        # ---- the web
        J=0.
        if T>194.75:
            P=t['P'];zz=P[:,2]+D;X=P[:,0]/zz*f;Y=-P[:,1]/zz*f;gs=s.lit(X,Y,T);ar=.85*ss(196.2,197.6,T);gs[s.has]=own          # these are brought by the galaxies
            Pk=t['hP'];zk=Pk[:,2]+D;X=Pk[:,0]/zk*f;Y=-Pk[:,1]/zk*f;close=lambda x,y,w:np.exp(-(s.tree.query(np.stack([x,y],1)/(K.size12(T)/K.size12(TR)),workers=2)[0]/w)**2).astype(np.float32)
            gh=s.lit(X,Y,T,ar*close(X,Y,45.));core=np.hypot(X,Y)<24;gh=np.where(core,sv(195.7,197.95,T)**1.6,gh);gh[s.star]=np.maximum(gh[s.star],.8*sv(196.3,197.25,T))
            gx,gy=W.x-o[0],W.y-o[1];sm=slice(None,None,4);cl=cv2.resize(close(gx[sm,sm].ravel(),gy[sm,sm].ravel(),38.).reshape(gx[sm,sm].shape),(W.w,W.h),interpolation=cv2.INTER_LINEAR);gm=s.lit(gx,gy,T,ar*.8*cl)*np.float32(1+1.0*K.GLOW(T))
            L=W.light(D,f,gm,gs,gh)
            if own<1:
                zr=zg/D;w=fog(zr,.08,.092)/np.maximum(zr,.25)**1.6*s.share*m*(1-own)*np.maximum(s.lit(G[:,0]/zg*f,G[:,1]/zg*f,T),.85+.15*ss(197.2,197.5,T));S=W.S;k=w>1e-5;L=L+dots(np.zeros_like(L),px[k]*S,py[k]*S,np.maximum((R.t['As'][i]+(t['s'][s.j]-R.t['As'][i])*m)[k],web12.SOFT)*S,t['c'][s.j][k]*(w[k]*S*S)[:,None])*np.float32(.3)
            J=web12.toe(L)+W.halo(D,f,ss(195.9,198.,T)**2,4.5*K.GLOW(T));J=J*W.dim()
        W.off=(0.,0.);R.off=(0.,0.)
        return I,J,s.spirals(T,D,f,sh,o)
    def crowd(s,I,D,f,q,seen):
        """what was the river's soft glow, as single small galaxies: the same places, the same light"""
        R=s.R;t=R.t;x,y,z=R.see('SP',D,f);m=np.isfinite(x);w=(seen('SP',x,y)*s.heavy)[m]*np.float32(q*s.CROWD/R.n['S']);S=R.S;L=np.array([1.,.80,.52],np.float32);L/=L@web12.LU.astype(np.float32);c=t['Sc'][m]*w[:,None]*L;return dots(I,x[m]*S,y[m]*S,np.maximum(s.fat[m],.72)*S,c*S*S)
    def spirals(s,T,D,f,sh,o):
        N=s.N;x,y,k=N.place(D,f);x=x+sh[0];y=y+sh[1];P=s.W.t['hP'][s.nk];z=P[:,2]+D;hx=960+o[0]+P[:,0]/z*f;hy=402+o[1]-P[:,1]/z*f;u=ss(194.9,197.1,T);w=1-ss(194.6,197.3,T);x=x+(hx-x)*u;y=y+(hy-y)*u;old=N.place
        if T>=197.3:return np.zeros((N.h if hasattr(N,'h') else round(804*N.s),round(1920*N.s),3),np.float32)
        N.place=lambda D_,f_=None:(x,y,k*w)
        try:return N.light(D,f)
        finally:N.place=old
