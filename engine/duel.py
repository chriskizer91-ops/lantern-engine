"""the two halves: a wheel of blades that fills the sky, and a mouth that is the whole lake.
   no faces, no bodies: only rings of blades, turning against each other.   quiet belongs to the sky, heavy belongs to the lake"""
from storm import *
D_=ct.CDLL(BUILD+'/duel.so');GOLD=np.array([1.,.60,.22]);PALE=np.array([1.,.94,.86])
def frame(ax,up=(0,0,1.)):
    ax=norm3(np.asarray(ax,float));e1=np.cross(up,ax)
    if np.linalg.norm(e1)<1e-3:e1=np.array([1.,0,0])
    e1=norm3(e1);return np.stack([e1,np.cross(ax,e1),ax])
# ═════ blades
class Blades:
    """a heap of blades. every one: middle of its ring, three directions, angle round the ring, then its shape"""
    KEY=('th','r','z','L','phi','kap','W','tau','heat','id')
    def __init__(s):s.L=[];s.G=[]
    def ring(s,c,B,th,r,L,phi,kap,W,tau=0.,z=0.,col=(1,1,1),heat=0.,ids=None):
        n=len(th);f=lambda x:np.broadcast_to(np.asarray(x,float),(n,));s.L.append(np.stack([f(th),f(r),f(z),f(L),f(phi),f(kap),f(W),f(tau),f(heat),f(ids if ids is not None else (np.arange(n)*.6180339)%1)],1));s.G.append(np.concatenate([np.broadcast_to(np.asarray(c,float),(n,3)),np.broadcast_to(np.asarray(B,float).reshape(-1,9),(n,9)),np.broadcast_to(np.asarray(col,float),(n,3))],1));return s
    def build(s,cam,lights,amb,prof,J=8):
        q=np.concatenate(s.L);G=np.concatenate(s.G);n=len(q);th,r,z,L,phi,kap,W,tau,heat,ids=(q[:,i][:,None] for i in range(10));c=G[:,:3];e1,e2,ax=G[:,3:6],G[:,6:9],G[:,9:12];col=G[:,12:15];u=np.linspace(0,1,J)[None];F_u=phi+kap*u;du=1./(J-1);co,si=np.cos(F_u),np.sin(F_u);cum=lambda a:np.concatenate([np.zeros((n,1)),np.cumsum((a[:,1:]+a[:,:-1])*.5*du,1)],1);rad=r+L*cum(co);h=z+L*cum(si)
        er=np.cos(th)*e1+np.sin(th)*e2;et=-np.sin(th)*e1+np.cos(th)*e2;X=lambda a,b:a[...,None]*b[:,None,:];P_=c[:,None]+X(rad,er)+X(h,ax);nr=X(-si,er)+X(co,ax);ct_,st_=np.cos(tau)[...,None],np.sin(tau)[...,None];wd=et[:,None]*ct_+nr*st_;sn=nr*ct_-et[:,None]*st_;w=(W*prof(u))[...,None];mid=P_+sn*w*.26;s.mid=mid
        pts=np.stack([P_-wd*w,mid,mid,P_+wd*w],2);nl=norm3(sn-wd*.45);nr_=norm3(sn+wd*.45);N=np.stack([nl,nl,nr_,nr_],2);V=norm3(np.asarray(cam)-pts);sg=np.sign((N*V).sum(-1,keepdims=True));N=N*np.where(sg==0,1,sg);C_=np.zeros_like(pts)+np.asarray(amb)*(1+.6*N[...,2:3])
        for kd,p,qc,fo in lights:
            qc=np.asarray(qc,float)
            if qc.max()<=1e-7:continue
            if kd=='dir':l=np.broadcast_to(np.asarray(p,float),pts.shape);at=1.
            else:l=np.asarray(p,float)-pts;d=np.linalg.norm(l,axis=-1,keepdims=True);l=l/(d+1e-6);at=1./(1.+(d/fo)**2)
            nl_=(N*l).sum(-1,keepdims=True);hv=norm3(l+V);C_=C_+qc*at*(np.clip(nl_,0,1)+.22*np.clip(-nl_,0,1)+1.6*np.clip((N*hv).sum(-1,keepdims=True),0,1)**24)
        fr=(1-np.abs((N*V).sum(-1,keepdims=True)))**3;C_=C_*col[:,None,None,:]*(1+1.6*fr);uu=np.broadcast_to(u[...,None],(n,J,4));vv=np.broadcast_to(np.array([-1.,0,0,1.]),(n,J,4));o=np.concatenate([pts,uu[...,None],vv[...,None],C_,np.broadcast_to(heat[:,None,:,None],(n,J,4,1)),np.broadcast_to(ids[:,None,:,None],(n,J,4,1))],-1)
        s.V=f32(o.reshape(-1,10));s.I=grid(n,J);return s
    def paint(s,sc,v,out,zo,kind,hot,mirror=0,k=1.):
        W,H,c=(OW//2,OH//2,3) if mirror else (OW,OH,4);D_.blades(sc.h,P(v),W,H,len(s.V),P(s.V),len(s.I),P(s.I),P(out),P(zo) if zo is not None else None,kind,mirror,F_(0),c,F_(k),P(f32(hot)))
_G={}
def grid(n,J):
    if (n,J) not in _G:
        b=np.arange(n*J*4).reshape(n,J,4);f=[]
        for a in(0,2):p,q,r,t=b[:,:-1,a],b[:,:-1,a+1],b[:,1:,a],b[:,1:,a+1];f+=[np.stack([p,q,t],-1),np.stack([p,t,r],-1)]
        _G[(n,J)]=np.ascontiguousarray(np.stack(f,2).reshape(-1,3).astype(np.uint32))
    return _G[(n,J)]
LEAF=lambda u:np.sin(np.pi*np.clip(u*.94+.035,0,1))**.62*(1-.55*u);FANG=lambda u:np.clip(1-u,0,1)**.72*(.72+.28*np.clip(u/.2,0,1))+.004
lobe=lambda th,p=1.5:np.abs(np.cos(3*th))**p
def circ(n,off=0.):return np.arange(n)/n*TAU+off
# ═════ the sky's half
class Wheel:
    def __init__(s,seed=3):
        r=np.random.default_rng(seed);s.r=[r.random(240) for _ in range(8)];z=r.random((64,64)).astype(np.float32);b=np.zeros((512,512),np.float32)
        for k,a in((1,.5),(2,.28),(4,.14),(8,.08)):m=8*k;c=512//m;q=np.pad(z[:m,:m],3,mode='wrap');b+=a*cv2.resize(q,((m+6)*c,(m+6)*c),interpolation=cv2.INTER_CUBIC)[3*c:3*c+512,3*c:3*c+512]
        s.nz=(b-b.min())/(b.max()-b.min());s.sp=r.random((600,5))
    def layers(s,Bl,c,B,R,tw,fold,wave,heat,bright,inner=1.,iris=.5):
        """fold 0: spread flat like a wheel. fold 1: every blade hangs forward like teeth"""
        cw=lerp(np.array([.66,.86,1.15]),np.array([1.18,.86,.58]),heat);cg=lerp(np.array([.85,.92,1.0]),np.array([1.25,.70,.34]),heat);f=lambda a:a*(1-fold)+fold*1.42
        t=circ(144,tw*.050);lo=lobe(t-tw*.050);w=wave(0.)+.5*wave(.12);Bl.ring(c,B,t,R*.33,R*.98*(.22+.78*lo)*(1-.10*fold),f(.10+.16*np.sin(t*9+tw*.7)-.30*w),.30+.25*np.sin(t*6-tw*.4),R*.026*(.7+.6*lo),.55+.25*np.sin(t*12+tw*.3),-.05*R,cw*bright,heat*.5)
        o=math.pi/6;t=circ(120,-tw*.074);lo=lobe(t+tw*.074+o);Bl.ring(c,B,t,R*.30,R*.60*(.28+.72*lo),f(.24+.12*np.sin(t*7-tw)-.35*wave(.08)),.42,R*.022,-.5+.2*np.sin(t*10),.0,lerp(cw,cg,.45)*bright,heat*.6)
        t=circ(96,tw*.11);Bl.ring(c,B,t,R*.60,R*.17,f(1.05+.25*np.sin(t*6+tw*1.1)-.3*wave(.16)),-1.1,R*.013,.2,R*.03,cg*bright*1.15,heat*.8)
        t=circ(180,-tw*.028);lo=lobe(t+tw*.028,3.);Bl.ring(c,B,t,R*.94,R*.62*(.08+.92*lo),f(.02-.12*w),.18,R*.0065,.8,-.08*R,cw*bright*.75,heat*.3)
        t=circ(72,-tw*.17);Bl.ring(c,B,t,R*.345,R*(.10+.13*(1-iris)),math.pi-.30-.25*wave(.04),-.45,R*.020,.35,R*.045,cg*bright*1.2,heat)      # the eyelid: it is made of teeth
        t=circ(48,tw*.23);Bl.ring(c,B,t,R*.40,R*.10,f(.9),-.8,R*.010,0,R*.06,cw*bright*1.2,heat*.6)
    def draw(s,c,ax,R,tw,heat,wave,fold=0.,bright=.11,opened=0.,veil=1.,look=(0.,0.),iris=.5,glow=1.,up=(0,0,1.),lightc=None):
        """veil: how much of it the clouds let through"""
        def go(sc,v,t,out,zo,ice):
            if veil<=.003:return None
            cam=np.array(sc.cam,float);c_=np.asarray(c,float);B=frame(ax,up);kb=wave(0.);Bl=Blades();s.layers(Bl,c_,B,R,tw,fold,wave,heat,bright*(1+.45*kb*heat),iris=iris);cg=lerp(np.array([.55,.78,1.15]),np.array([1.3,.55,.18]),heat);L=[('pt',c_+B[2]*R*.12,cg*1.15,R*.38),('dir',norm3(np.array([-.45,-.5,.62])),ICE*.30,0)];Bl.build(cam,L,(.34,.36,.40),LEAF)
            m=veil<.995;y1=OH;keep=out.copy() if m else None;Bl.paint(sc,v,out,zo,0,cg*.20*(1+kb))
            # its eye, and inside the eye another one
            W=lambda p:c_+R*(np.asarray(p)@B);E=[];ec=lerp(np.array([.30,.62,1.25]),np.array([1.5,.50,.12]),heat);E.append([*W([0,0,.05]),*(B[0]*R*.24),*(B[1]*R*.24),min(opened,1.),look[0]*.5,look[1]*.5,*ec,.36*glow*(1+.5*kb*heat),1.,.37])
            rb=Blades();a0=ss(.6,1.6,opened);cc=c_+B[2]*R*.08+(B[0]*look[0]+B[1]*look[1])*R*.03
            if a0>0:s.layers(rb,cc,B,R*.115*a0,-tw*1.7,0.,lambda d:wave(d+.1),heat,bright*.75,iris=.4);rb.build(cam,L,(.5,.5,.55),LEAF,6)
            mid=Bl.mid;n0=144
            for q in range(36):
                i=int((q*.6180339%1)*n0);op=np.clip(opened-1.-((q*7)%36)*.28,0,1)
                if op<=0:continue
                p=mid[i%n0,3];d=mid[i%n0,4]-mid[i%n0,2];ln=np.linalg.norm(d)+1e-6;d=d/ln;wd=norm3(np.cross(d,cam-p));k=R*(.016+.026*lobe(circ(n0)[i%n0]));p=p+norm3(cam-p)*R*.03;E.append([*p,*(d*k*1.5),*(wd*k*.62),op*(1. if math.sin(tw*.9+q*2.1)>-.985 else 0.),look[0]+.5*math.sin(q*2.2+tw*.35),look[1],*ec,.42*glow*(1+.6*kb*heat),.15,(q*.137)%1])
            for q in range(24):
                i=144+int((q*.6180339+.31)%1*120);op=np.clip(opened-2.5-((q*5)%24)*.40,0,1)
                if op<=0:continue
                p=mid[i,4];d=mid[i,5]-mid[i,3];d=d/(np.linalg.norm(d)+1e-6);wd=norm3(np.cross(d,cam-p));k=R*.020;p=p+norm3(cam-p)*R*.03;E.append([*p,*(d*k*1.5),*(wd*k*.6),op,look[0],look[1],*ec,.40*glow,.15,(q*.219)%1])
            E=f32(E);bias=F_(.06*R);D_.voids(sc.h,P(v),OW,OH,F_(tw),len(E),P(E),P(out),P(zo),0,F_(0),4,F_(1.),bias)
            if a0>0:rb.paint(sc,v,out,zo,0,cg*.3);e2=E[:1].copy();e2[0,:3]=cc+B[2]*R*.02;e2[0,3:9]*=.115*.95;e2[0,15]*=1.3;D_.voids(sc.h,P(v),OW,OH,F_(tw),1,P(e2),P(out),P(zo),0,F_(0),4,F_(1.),bias)
            # thin circles, and sparks
            S=[]
            for rr,bb in((.345,1.),(.60,.7),(.94,.55),(1.32,.22)):
                a=circ(97)*(97/96.);p=np.c_[np.cos(a)*rr,np.sin(a)*rr,np.full(97,.02+fold*.0)];p=W(p)
                for i in range(96):S.append([*p[i],*p[i+1],*(cg*.09*bb*glow*(1+.8*kb*heat)),R*.0035,R*.0035,.03*R])
            S=f32(S);D_.segs(sc.h,P(v),OW,OH,len(S),P(S),P(out),P(zo),0,F_(0),4,F_(1.),F_(.7*OW/1920));u=np.zeros((1,4),np.float32);C.project(sc.h,P(v),OW,OH,1,P(f32([c_])),P(u));rs=R*float(u[0,3]) if u[0,2]>0 else 0.
            if m:
                # clouds in front of it, lit from behind
                h,w=OH//4,OW//4;px=(v[0]+v[2]*((np.arange(w)+.5)/w*2-1))[None]*sc.tw+np.zeros((h,1));py=(v[1]+v[3]*(1-(np.arange(h)+.5)/h*2))[:,None]*sc.th+np.zeros((1,w));g=lambda k,a,b:cv2.remap(s.nz,((px*k+a)*512%512).astype(np.float32),((py*k*1.9+b)*512%512).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);n=.62*g(.55,tw*.0050,.3)+.38*g(1.5,-tw*.008,.7);cut=1.02-veil*1.05;a=np.clip((n-cut)/.22,0,1);a=a*a*(3-2*a);a=cv2.resize(a.astype(np.float32),(OW,OH),interpolation=cv2.INTER_LINEAR)[...,None];d=((np.arange(w)+.5)*4-u[0,0])[None]**2+((np.arange(h)+.5)*4-u[0,1])[:,None]**2;hz=np.exp(-d/(rs*rs*.55+1))*(.35+.9*n)*(1-np.clip((n-cut)/.22,0,1)*.7);hz=cv2.resize(hz.astype(np.float32),(OW,OH),interpolation=cv2.INTER_LINEAR);sky=(zo>c_[1]*.5)&(zo>150);out[...,:3]=keep[...,:3]*(1-a)+out[...,:3]*a+(hz*sky)[...,None]*f32(cg*.030*min(veil*1.6,1.)*glow)
            q=s.sp;ph=(tw*(.03+.05*q[:,3])+q[:,0])%1;a=q[:,1]*TAU+tw*.1*(q[:,2]-.5);rr=.35+1.25*ph;pt=np.c_[np.cos(a)*rr,np.sin(a)*rr,(q[:,4]-.2)*.8];D=f32(np.c_[W(pt),(np.minimum(ph/.1,1)*(1-ph))[:,None]*cg*.8*min(1,veil*1.2)*glow,(.7+.8*q[:,2])*OW/1920,q[:,3]]);Y.dots(sc.h,P(v),OW,OH,F_(t),len(D),P(D),P(out),P(zo),0,F_(0),4,F_(1.))
            def refl(b):
                k=min(veil*1.1,1.)*mix(1.,.58,heat);Bl.paint(sc,v,b,None,0,cg*.20*(1+kb),1,.55*k);D_.segs(sc.h,P(v),OW//2,OH//2,len(S),P(S),P(b),None,1,F_(0),3,F_(k),F_(.6*OW/1920));e=E.copy();D_.voids(sc.h,P(v),OW//2,OH//2,F_(tw),1,P(e),P(b),None,1,F_(0),3,F_(k*.35),F_(0))
            return refl
        return go
# ═════ the lake's half
LAKE=np.array([0.,47.,40.,27.])
class Mouth:
    def __init__(s,seed=8):
        r=np.random.default_rng(seed);s.r=r.random((4,400));s.D=[s.frost(k) for k in range(5)]
    def frost(s,seed):
        """half of a giant black snowflake standing in the ice: three arms, arms on the arms at sixty degrees, and arms on those"""
        r=np.random.default_rng(seed*7+1);S=[];pl=np.array([0,-1.,0]);env=[r.uniform(.55,1.) for _ in range(12)];env2=[r.uniform(.5,1.) for _ in range(12)]
        def arm(p,a,L,w,b,dep):
            d=np.array([math.sin(a),0,math.cos(a)]);m=(9,5,2)[dep];q=p.copy()
            for i in range(m):
                z=q+d*L/m;f0,f1=1-i/m,1-(i+1)/m;S.append([*q,*z,w*(.30+.70*f0),w*(.30+.70*f1)*(i<m-1)+.004,b+i*L/m*.036,b+(i+1)*L/m*.036,*pl,dep]);q=z
                if dep<2 and i<m-1:
                    for sg in(-1,1):arm(q.copy(),a+sg*math.pi/3,(L*.50*env[i]*math.sin(math.pi*min(1,.20+.80*(i+1)/m))**.8+.3) if dep==0 else L*.36*env2[i]*f1+.25,w*.60,b+(i+1)*L/m*.036+.01,dep+1)
        for a,L in((0,13.),(-math.pi/3,10.5),(math.pi/3,10.5)):arm(np.zeros(3),a+(seed%3-1)*.10,L*r.uniform(.85,1.05),.30,0.,0)
        S=np.array(S);a=r.uniform(-.55,.55);c,k=math.cos(a),math.sin(a);Q=np.array([[c,-k,0],[k,c,0],[0,0,1.]])
        for o in(0,3,10):S[:,o:o+3]=S[:,o:o+3]@Q.T
        return S
    def grow(s,Bl_V,k,p,ht,g,t,lean,lights,cam,amb,heat):
        """one growth at p, ht times its size, g of the way grown"""
        q=s.D[k%5];m=q[:,8]<g*.62
        if g<=0 or not m.any():return
        q=q[m];f=np.clip((g*.62-q[:,8])/(q[:,9]-q[:,8]+1e-6),0,1)[:,None];A=q[:,:3];B=A+(q[:,3:6]-A)*f;sw=lambda X:X*ht+np.stack([lean[0]*X[:,2]*.10*ht+.05*np.sin(t*.8+X[:,2]*.3+k)*X[:,2]*.10*ht,lean[1]*X[:,2]*.12*ht,X[:,2]*0],1)+np.asarray(p);A,B=sw(A),sw(B);d=norm3(B-A);pl=q[:,10:13];sd=norm3(np.cross(pl,d));up=np.cross(d,sd);w0,w1=q[:,6:7]*ht,q[:,7:8]*ht;ids=(np.arange(len(q))*.618)%1
        for a,b in((sd,up),(up,sd)):
            P0=np.stack([A-a*w0,A+b*w0*.4,A+b*w0*.4,A+a*w0],1);P1=np.stack([B-a*w1,B+b*w1*.4,B+b*w1*.4,B+a*w1],1);pts=np.stack([P0,P1],1);nl,nr=norm3(b-a*.45),norm3(b+a*.45);N=np.stack([nl,nl,nr,nr],1)[:,None].repeat(2,1);V=norm3(np.asarray(cam)-pts);sg=np.sign((N*V).sum(-1,keepdims=True));N=N*np.where(sg==0,1,sg);C_=np.zeros_like(pts)+np.asarray(amb)
            for kd,lp,qc,fo in lights:
                qc=np.asarray(qc,float)
                if kd=='dir':l=np.broadcast_to(np.asarray(lp,float),pts.shape);at=1.
                else:l=np.asarray(lp,float)-pts;D=np.linalg.norm(l,axis=-1,keepdims=True);l=l/(D+1e-6);at=1./(1.+(D/fo)**2)
                C_=C_+qc*at*(np.clip((N*l).sum(-1,keepdims=True),0,1)+2.*np.clip((N*norm3(l+V)).sum(-1,keepdims=True),0,1)**20)
            z=np.clip(1-pts[...,2:3]/(7.*ht),0,1);n=len(q);uu=np.broadcast_to(np.array([.25,.6])[None,:,None],(n,2,4))[...,None];vv=np.broadcast_to(np.array([-1.,0,0,1.]),(n,2,4))[...,None];o=np.concatenate([pts,uu,vv,C_*BLACK,(heat*(.25+1.2*z)),np.broadcast_to(ids[:,None,None,None],(n,2,4,1))],-1);Bl_V.append((f32(o.reshape(-1,10)),grid(n,2)))
    def mouth(s,c,ax,R,tw,wave,open_,heat,kb):
        """mouths inside mouths. open_ 0 shut .. 1 spread wide"""
        B=frame(ax,(0,0,1.));Bl=Blades();t=circ(66,tw*.06);lo=lobe(t-tw*.06,1.6);bite=wave(0.);Bl.ring(c,B,t,R*.92,R*.95*(.30+.70*lo),mix(1.75,.30,open_)-.55*bite*open_+.10*np.sin(t*6+tw),.55,R*.050*(.7+.5*lo),.25*np.sin(t*9),0.,BLACK*.75,heat*.10)
        t=circ(48,-tw*.09+.07);Bl.ring(c,B,t,R*.96,R*.46*(.4+.6*lobe(t+tw*.09-.07+math.pi/6)),mix(1.9,.75,open_)-.4*wave(.06),.5,R*.042,0.,-.04*R,BLACK*.8,heat*.12)
        r=R;z=0.;s.thr=[(R*1.0,0.)]
        for k in range(11):
            w=wave(.045*k);n=36 if k<4 else 30 if k<8 else 24;Bl.ring(c,B,circ(n,(-1)**k*tw*(.10+.035*k)+k*.21),r,r*(.40+.07*math.sin(k*1.9)+.26*w),math.pi-mix(.18,1.02,open_*(1-.80*w)),.50,r*.080,.10*(-1)**k,z,BLACK*(.85*.93**k),heat*(.05+.030*k*k)*(1+.8*w));r*=.80;z-=R*.155*.86**k;s.thr.append((r*1.03,z-.02*R))
        s.end=(np.asarray(c)+B[2]*(z-.02*R),r);return Bl,B
BLACK=np.array([.062,.088,.130])
RG=f32([[1.08,.17,30,0,1.,0],[.80,.13,24,0,.9,0],[.59,.095,24,0,1.,0],[.43,.07,18,0,.95,0],[.31,.05,18,0,1.,0],[.22,.037,12,0,1.,0],[.155,.026,12,0,1.1,0]])
def under(sc,v,out,im,tw,vis,heat,wave,bright=1.):
    """rings of teeth turning far below the ice"""
    if vis<=.004 or im is None:return
    g=RG.copy()
    for k in range(len(g)):w=wave(.05*k);g[k,3]=(-1)**k*tw*(.045+.018*k)+k*.4;g[k,1]*=.85+.45*w;g[k,4]*=.55+.9*w
    W,H=OW//4,OH//4;L=np.zeros((H,W,4),np.float32);hot=RED*.040*heat+HOT*.009*heat;D_.abyss(sc.h,P(v),W,H,P(f32(LAKE)),P(g),len(g),F_(tw),F_(vis),P(f32(hot*bright)),P(f32(ICE*.022*(1-heat*.7)*bright)),F_(0),P(L));U=cv2.resize(L,(OW,OH),interpolation=cv2.INTER_CUBIC);np.maximum(U,0,out=U);i=im[...,None];out[...,:3]=out[...,:3]*(1-np.minimum(U[...,:1]*1.15,1)*.90*i)*(1-.80*heat*i)+U[...,1:]*i

class Lake(Mouth):
    """everything that belongs to the lake, ready to paint"""
    HOTC=RED*.050+HOT*.016
    def lights(s,sky,skc,amp,h=0.):return [('dir',norm3(np.array([-.45,-.5,.62])),lerp(ICE,np.array([1.,.35,.22]),.8*h)*(mix(.10,.016,h)+.16*amp),0),('dir',norm3(np.asarray(sky,float)),np.asarray(skc,float),0)]
    def throat(s,c,B,ho,w):
        """the dark behind the teeth, red only at the very bottom"""
        n=48;a=circ(n);V=[];m=len(s.thr);c=np.asarray(c,float)
        for i,(r,z) in enumerate(s.thr+[(.01,s.thr[-1][1]-.3)]):
            f=min(i/(m-1.),1.);col=np.array([.0010,.0009,.0012])+(RED*.11*f**5+HOT*.16*f**11)*ho*(.7+.9*w);p=c+(np.cos(a)[:,None]*B[0]+np.sin(a)[:,None]*B[1])*r+B[2]*(z-.35);V.append(np.c_[p,np.tile(col,(n,1))])
        V=f32(np.concatenate(V));i=np.arange(n);j=(i+1)%n;I=np.ascontiguousarray(np.concatenate([np.concatenate([np.stack([k*n+i,k*n+j,(k+1)*n+j],1),np.stack([k*n+i,(k+1)*n+j,(k+1)*n+i],1)]) for k in range(m)]).astype(np.uint32))
        def go(sc,v,t,out,zo,ice):
            z0=zo[OH//4:].copy() if ice is not None else None;S_.tris(sc.h,P(v),OW,OH,len(V),P(V),len(I),P(I),P(out),P(zo),0,F_(0),4,F_(1.))
            if ice is not None:ice[OH//4:][zo[OH//4:]<z0-.01]=0
        return go
    def crystals(s,items,heat,kb,lights):
        """items: which, where, size, how far grown, lean"""
        def go(sc,v,t,out,zo,ice):
            cam=np.array(sc.cam);V=[];z0=zo[OH//4:].copy() if ice is not None else None
            for k,p,ht,g,lean in items:s.grow(V,k,p,ht,g,t,lean,lights,cam,(.016-.012*heat,.020-.017*heat,.028-.024*heat),heat*(.10+1.3*kb**2))
            if not V:return None
            o=0;A=[];I_=[]
            for a,i in V:A.append(a);I_.append(i+o);o+=len(a)
            A=f32(np.concatenate(A));I_=np.ascontiguousarray(np.concatenate(I_).astype(np.uint32));pa=lambda b,z,W,H,mir,ch,k:D_.blades(sc.h,P(v),W,H,len(A),P(A),len(I_),P(I_),P(b),z,1,mir,F_(0),ch,F_(k),P(f32(s.HOTC*1.4)));pa(out,P(zo),OW,OH,0,4,1.)
            if ice is not None:ice[OH//4:][zo[OH//4:]<z0-.01]=0
            return lambda b:pa(b,None,OW//2,OH//2,1,3,.8)
        return go
    def solid(s,Bl,lights,k=1.,J=8,amb=(.014,.018,.026),prof=FANG,hot=None):
        def go(sc,v,t,out,zo,ice):
            if not Bl.L:return None
            h=s.HOTC if hot is None else hot;Bl.build(np.array(sc.cam),lights,amb,prof,J);z0=zo[OH//4:].copy() if ice is not None else None;Bl.paint(sc,v,out,zo,1,h)
            if ice is not None:ice[OH//4:][zo[OH//4:]<z0-.01]=0
            return lambda b:Bl.paint(sc,v,b,None,1,h,1,.8*k)
        return go
def rows(q,heat,only=9,slim=1.):
    """the two rows of teeth, seen from inside. q: 1 wide open, 0 shut.   returns (lake teeth, sky teeth)"""
    lo,up=Blades(),Blades();B=np.eye(3)
    for i,(ro,W,n) in enumerate(((17.,1.02,19),(31.,1.85,19),(56.,3.3,19))):
        if i>=only:break
        e=ro/17.;j=np.arange(n);W0=W;a=math.pi/2-(j-(n-1)/2+(0.,.37,-.29)[i])*(2*W0*.84)/ro;W=W*slim;h=.93+.07*np.cos(j*2.3+i);h2=.93+.07*np.cos(j*1.7+i*2);L=14.5*e;lo.ring((0,0,0),B,a,ro,L*h,1.575,.10,W,.12*np.sin(j*1.9),8.5+5.6*e-L*h-q*9.*e,BLACK*2.,heat,(j*.381+i*.21)%1);up.ring((0,0,0),B,a+(W0*.84)/ro,ro+.4*e,L*h2,-1.575,-.10,W,.12*np.sin(j*2.7),8.5-3.4*e+L*h2+q*9.*e,np.array([.42,.47,.56]),heat*.5,(j*.618+i*.37)%1)
    return lo,up
class Clock:
    """a clock that can run fast, slow, or stop"""
    def __init__(s,end,rate):g=np.arange(0,end+14,.02);s.g=np.r_[g,g[-1]+.02];s.k=np.r_[0,np.cumsum([rate(t) for t in g])*.02]
    def __call__(s,T):return float(np.interp(T,s.g,s.k))
def film(M,title=None,by=None,end=None,elk=None,seed=7,fps=30):
    st=Story(M);import storm as _s;_s.MAW=np.array([0.,51.]);_s.MR=np.array([13.5,6.6]);wh,lk=Wheel(),Lake()
    # the long silences: one to reveal, one before the biggest blow, one to freeze it all
    big=st.big;long_=[h for h in st.holes if h[0]>.5];before=max([h for h in long_ if abs(h[1]-big[0])<.3] or [(big[0]-3.,big[0])],key=lambda h:h[1]-h[0]);after=([h for h in long_ if abs(h[0]-big[1])<.3] or [(big[1],big[1]+3.)])[0];rev=max([h for h in long_ if h[1]<before[0]-5 and h[0]>.3*before[0]] or [(before[0]*.55,before[0]*.55+4.)],key=lambda h:h[1]-h[0])
    shut=after[1];tail=[t for t in st.blows if shut+.3<t<shut+4.];t2=tail[0] if tail else shut+.9;t3=tail[1] if len(tail)>1 else t2+.7;total=round((max(M['music_ends'],t3+2.)+6.4)*fps)/fps
    # slow swells that arrive exactly on the big hits, never jerks
    sw=[]
    for t in st.blows:
        if any(abs(t-a)<.12 for a,_ in st.loud) or not sw or t-sw[-1]>1.0:
            if sw and t-sw[-1]<.7:sw.pop()
            sw.append(float(t))
    sw=np.array(sw)
    def swell(T):
        k=0.
        for t in sw[max(int(np.searchsorted(sw,T))-2,0):int(np.searchsorted(sw,T))+1]:u=T-t;k=max(k,ss(-.30,0,u) if u<0 else 1-ss(0,.95,u))
        return k
    def bite(T):
        """quicker than a swell: shuts on the hit, opens again at once"""
        k=0.
        for t in sw[max(int(np.searchsorted(sw,T))-2,0):int(np.searchsorted(sw,T))+1]:u=T-t;k=max(k,ss(-.24,0,u) if u<0 else 1-ss(.02,.46,u))
        return k
    frozen=lambda T:ss(after[0]-.02,after[0]+.7,T)*(T<shut)
    tw=Clock(total,lambda t:mix(.35,1.15,st.heat(t))*(1-.985*frozen(t)));sim=Clock(total,lambda t:1-.988*frozen(t));eyes_t=[h[0] for h in M['hits']['tune'] if rev[0]+.1<h[0]<rev[1]-.1] or list(np.linspace(*rev,6))
    chime=np.array([h[0] for h in M['hits']['tune']] or [0.])
    def opened(T):return 11.5*sum(ss(0,.45,T-t) for t in eyes_t)/len(eyes_t)
    prog=lambda T:min(max(T/rev[0],0),1)
    def veil(T,amp):
        if T>=rev[0]:return 1. if T>rev[0]+3.2 else mix(.40,1.,ss(0,3.2,T-rev[0]))
        h=st.heat(T);return min(mix(.36+.20*prog(T),.36+.17*prog(T),h)*ss(.3,14.,T)**.5+.30*amp*(.5+.5*prog(T)),.95)
    # frost crystals: where they stand, how big, which drop sets them off
    POS=[(0,(-21,53,0),1.05,(.30,-.25)),(2,(15.5,40,0),.78,(-.25,-.2)),(1,(-12,34.5,0),.50,(.2,-.2)),(3,(27,59,0),1.20,(-.35,-.25)),(4,(5.5,66,0),.70,(.12,-.2)),(1,(-31,64,0),1.25,(.3,-.2)),(0,(19,30.5,0),.42,(-.2,-.1)),(3,(-4,29,0),.36,(.1,-.1)),(2,(-15,68,0),.85,(.1,-.2)),(4,(36,49,0),1.0,(-.4,-.2))]
    starts=[a for a,_ in st.loud if a>10 and a<rev[0]] or [big[0]*.3];CRY=[(k,p,h,starts[min(i*len(starts)//len(POS),len(starts)-1)]+.09*(i%3),ln) for i,(k,p,h,ln) in enumerate(POS)]
    def crystals(T):
        o=[]
        for k,p,h,t0,ln in CRY:
            if T<t0:continue
            n=sum(ss(-.05,.60,T-t) for t in sw if t0<t<=T+.05);g=.50*ss(-.02,.50,T-t0)+.50*min(1,n/7.)
            if abs(p[0])<24 and big[0]>T-9:g*=1-ss(big[0]-.02,big[0]+.12,T)
            if g>.01:o.append((k,p,h,g,ln))
        return o
    # needles of light: from under the ice at first, later from the sky, one for every fast sound
    import choreo
    near=lambda t:.3*(min(abs(np.array(M['beats'])-t))<.05);ND=[]
    for k,(t,q,*_) in enumerate(choreo.thin([[*h[:2],0] for h in M['hits']['high']+M['hits']['snap'] if st.heat(h[0]+.03)>.5],.10,near)):
        a=(k*.0833*(1 if (k//24)%2 else -1)+.13)*TAU;down=t>rev[1] and k%2==0;r=.95 if k%4<2 else .62;ND.append((t,LAKE[0]+LAKE[2]*r*math.cos(a)*.88,LAKE[1]+LAKE[3]*r*math.sin(a),min(q,1.),down))
    NT=np.array([n[0] for n in ND] or [-9.])
    def needles(T):
        S=[];R_=[];hot=RED*.9+HOT*.5
        for i in range(max(int(np.searchsorted(NT,T-.75)),0),int(np.searchsorted(NT,T+.16))):
            t,x,y,q,down=ND[i];u=T-t
            if down:
                w=np.array([1.15,.92,.62])
                if u<0:f=1+u/.16;z1=70*(1-f);S.append([x,y,z1+26,x,y,z1,*(w*.55),.05,.10,.5])
                else:e=math.exp(-u*6.);S.append([x,y,18*e,x,y,0,*(w*.8*e),.03,.10,.5]);R_.append([x,y,.05,5+9*e,*(w*.035*e),*(w*.02*e)])
            elif u>=0:e=math.exp(-u*5.5);h=(7+10*q)*(1-math.exp(-u*14.));S.append([x,y,0,x,y,h,*(hot*.75*e),.09,.02,.5]);R_.append([x,y,.05,h*1.2,*(hot*.030*e),*(RED*.03*e)])
        return f32(S) if S else None,f32(R_) if R_ else None
    # what flies when the ice breaks
    r=np.random.default_rng(6);N=230;DB=dict(a=r.random(N)*TAU,s=r.uniform(5,17,N),z=r.uniform(12,31,N),L=r.uniform(.8,3.6,N),w=r.normal(size=(N,3)),sp=r.uniform(1.5,6.,N),k=np.arange(N)%5)
    pops=[big[0]]+[t for t in sw if big[0]+1.5<t<big[1]][-3:];M2=700;DU=dict(a=r.random(M2)*TAU,s=r.uniform(2,15,M2),z=r.uniform(5,34,M2),q=r.random((M2,2)))
    def debris(T):
        c=[];B=[];L=[];ids=[];D=[]
        for j,t0 in enumerate(pops):
            u=sim(T)-sim(t0)
            if T<t0 or u>5:continue
            m=np.ones(N,bool) if j==0 else DB['k']==j%5 if j<len(pops)-1 else DB['k']<3;a=DB['a'][m]+j;v=DB['s'][m];z=(DB['z'][m]*(1. if j==0 else .92))*u-8.2*u*u;x=np.cos(a)*(10+v*u);y=51+np.sin(a)*(5+v*u*.62);ok=z>-1.5
            for i in np.where(ok)[0]:w=norm3(DB['w'][m][i]);an=DB['sp'][m][i]*u+i;K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]);B.append(np.eye(3)+math.sin(an)*K+(1-math.cos(an))*(K@K));c.append((x[i],y[i],z[i]));L.append(DB['L'][m][i]);ids.append((i*.618+j*.3)%1)
            if j==0 or j==len(pops)-1:
                dr=(1-np.exp(-u*1.3))/1.3;e=min(u/.05,1)*math.exp(-u*.75);x=np.cos(DU['a'])*(9+DU['s']*dr);y=51+np.sin(DU['a'])*(4.5+DU['s']*dr*.6);z=DU['z']*dr-2.2*u*u*.5;ok=z>0;D.append(np.c_[x,y,z,np.tile(np.array([.30,.36,.46])*e,(M2,1)),(1.+2.6*DU['q'][:,0])*OW/1920,DU['q'][:,1]][ok])
        return c,B,L,ids,(f32(np.concatenate(D)) if D else None)
    F=Film([dict(t=-60.,w='sky',kind='pip',u=0.,v=.5,c='white',c2='white',r=.3)],total,None,fps,[(rev[0]+1.,(0,90)),(big[0],(0,60))]);F.story=st;F.M=M;bars=np.array(M['bars'] or [0.])
    SKR=np.array([[.30,.02,.05],[1.35,.055,.05],[.55,.02,.10]]);SKI=np.array([[.10,.16,.30],[.10,.30,.52],[.10,.24,.60]]);calm=lambda T:ss(t3+.25,t3+1.6,T)
    def common(f,sc,T,n):
        h=st.heat(T)*(1-(T>=t3));g=min(T/max(big[0],1.),1.);k=st.punch(T,k=6.);S,fl,amp=strike(sc,st,T,n)
        if T>shut-.05:S,amp=None,0.;fl=fl*0
        w=swell(T);f.flash=fl*.62;f.skym=lerp(SKI,SKR,h);f.aur=(.50*(1-h)+h*(.26+.26*g+.08*k))*(1. if n=='K' else .8);f.star=.9*(1-h)+.12;f.snowt=st.snow(T);f.wind=(3.4,.8);f.snow=int(mix(520,2600,h))*(1 if n!='E' else .6);f.snowamb=lerp((.020,.027,.042),(.018,.012,.016),h)*1.3;f.sat=mix(.80,1.05,h);f.zen=np.array([.0005,.0010,.0034])*(1-h)+np.array([.0009,.0003,.0006])*h+amp*np.array([.004,.006,.010]);f.hor=np.array([.005,.009,.021])*(1-h)+np.array([.012,.0026,.0028])*h+amp*np.array([.008,.010,.017]);f.haze=np.array([.0050,.0090,.018])*(1-h)+np.array([.0070,.0022,.0028])*h+amp*np.array([.003,.004,.007]);f.deep=[]
        if S is not None:f.deep=[lambda sc,v,t,out,zo,ice:(S_.segs(sc.h,P(v),OW,OH,len(S),P(S),P(out),P(zo),0,F_(0),4,F_(1.),F_(.9*OW/1920)),None)[1]]
        for a,b in st.cuts:
            if a<=T<b and T<after[0]:f.fade=(.10,)*3
        f.fade=tuple(np.array(f.fade)*ss(.0,.9,T)*(1-ss(total-1.5,total-.15,T)));return h,g,k,amp,w
    def wheel(T,h,amp,c,R,ax,up=(0,0,1.),bright=.10):
        ve=veil(T,amp)*(1-ss(shut-.02,shut+.02,T))
        b0=ss(before[0],before[0]+1.6,T);look=(.55*math.sin(T*.35)*ss(rev[0]+.5,rev[0]+3.,T)*(1-b0),mix(-.32,-.75,b0)*(1-ss(after[0],after[0]+1.6,T)))
        q=lambda d:swell(T-d)*h;close=ss(before[0]+1.,before[1],T)*(T<big[0]+.3);return wh.draw(c,ax,R*(1+.10*ss(rev[1],big[0],T)),tw(T),h,q,0.,bright*(1+.5*amp),opened(T) if T>rev[0] else (.9 if amp>.05 and prog(T)>.5 else 0.),ve,look,iris=mix(.35,.05,close)+.35*swell(T)*h,glow=1.,up=up)
    def drop(T):
        """it comes down from above"""
        return mix(mix(235.,192.,prog(T)),120.,ss(rev[0]-3.,rev[0]+3.6,T))-16.*ss(before[0],before[1],T)
    def skylight(T,h):
        k=ss(rev[0]+.4,rev[0]+3.4,T)*(1-(T>=shut));return np.outer((.35,1.,.35),lerp(np.array([.26,.34,.48]),np.array([.30,.17,.07]),h))*k*(1+.4*swell(T)*h)
    TST=[a for a,_ in st.loud if rev[1]-.1<a<big[0]-1.] or [rev[1]];TST=(TST*3)[:3] if len(TST)<3 else [TST[0],TST[1],TST[-1]];STG=(.34,.30,.36)
    def lake(a,b,V,amt=1.,lean=(-.3,.3)):
        def go(f,sc,t,T):
            F.lake_light(f,sc,T);h,g,k,amp,w=common(f,sc,T,'K');f.fwk=.062;cq=calm(T);f.I=dict(night=mix(.46,.26,h),aur=np.array(lerp([.35,.55,.95],[.72,.040,.034],h))*(.75+.4*g*h),village=np.array(lerp([.80,.80,.80],[.26,.052,.026],h)),tree=np.array(lerp([.30,.30,.33],[.42,.03,.02],h))*(1+.5*k*h),lamps=np.array(lerp([.7,.7,.7],[.42,.08,.04],h)),fire=np.array([.6,.45,.4])*(1+.4*h));f.ex=mix(7.9,6.6,h);f.people=F.crowd;f.crisp=1.
            f.flash=f.flash+skylight(T,h)+np.array([[.12,.010,.005],[.34,.028,.011],[.12,.010,.005]])*h*min(g*1.4,1.)*(.16+.55*w);cold=lk.lights((.05,.9,.35),lerp(np.array([.34,.42,.56]),np.array([.16,.070,.024]),h)*(.25+.75*ss(rev[0],rev[0]+3.,T)),amp,h)
            vis=min(ss(2.2,30.,T)*.55+.45*ss(30,rev[0],T),1.)*(T<shut);vis=min(vis*mix(.55,1.,h)+.60*w*h*ss(2.,4.,T)*(T<shut),1.)
            if T>total-3.2:vis=.55*ss(total-3.1,total-1.8,T)
            wv=lambda d:swell(T-d) if h>.1 else .35*max(0,1-(T-chime[max(int(np.searchsorted(chime,T))-1,0)])*1.6);f.deep=[wheel(T,h,amp,(0,430,drop(T)),150.,(0,-1,-.12-.10*ss(before[0],before[1],T)))]+f.deep if T<shut+.03 else []
            f.deep.append(lambda sc,v,t_,out,zo,ice:under(sc,v,out,ice,tw(T)*1.2,vis,h,wv))
            cr=crystals(T) if T<shut+.03 else [];cr and f.deep.append(lk.crystals(cr,h,w,cold))
            # a ring of teeth that rises and turns, after the sky has opened
            sg=sum(k_*ss(-.02,.9,T-t0) for k_,t0 in zip(STG,TST));sg*=1-.35*ss(before[0],before[0]+2.5,T)
            if sg>.01 and T<shut+.03:
                u=T-big[0];out_=ss(0,.5,u);Rg=Blades();Bz=np.eye(3)
                for n_,ra,rb,L0,sp,he in((40,17.5,10.4,11.5,.030,.16),(30,13.2,7.6,6.8,-.045,.30)):
                    aa=circ(n_,tw(T)*sp);er=ra*rb/np.sqrt((rb*np.cos(aa))**2+(ra*np.sin(aa))**2);L_=L0*(.62+.38*lobe(aa-tw(T)*sp))*(.80+.45*np.sin(aa)+.22*np.abs(np.cos(aa)));Rg.ring((0,51,0),Bz,aa,er,L_,mix(.98,1.34,swell(T)*h)*(1-.42*out_)+.09*np.sin(aa*5+tw(T)*.5),1.05,L_*.115,.30*np.sin(aa*7),-L_*(1.02-min(sg,1.)*.98),BLACK*.8,he*h*(.5+w))
                pk=type('K',(),dict(grow=lambda s,t:.50+.30*min(sg,1.),heat=lambda s,t:max(h,.12),finale=lambda s,t:.25,punch=lambda s,t,k=3.:w*.6))()
                if T<before[1]-3.2:f.deep.append(lambda sc,v,t_,out,zo,ice:pit(sc,v,pk,T,out,zo,ice))
                f.deep.append(lk.solid(Rg,cold+[('pt',(0,51,.5),(RED*.9+HOT*.25)*h*(.5+w),6.)]))
            # the thing in the middle
            if T>before[1]-3.4 and T<shut+.03:
                up_=ss(before[1]-3.2,before[1],T);u=T-big[0];rise=0. if u<0 else 1-math.exp(-u*8.)*math.cos(u*5.)*1.;op=0. if u<0 else ss(.02,.55,u);z=-17.+6.8*up_**2+(rise*21.5 if u>=0 else 0.);tilt=ss(.05,1.6,u);sy=sim(T)-sim(big[0]) if u>0 else 0.;axm=norm3(np.array([.30*math.sin(sy*.75)*tilt,mix(-.12,-.84,tilt),mix(1.,.40,tilt)+.10*math.sin(sy*1.1)]));fr=frozen(T);bw=lambda d:bite(T-d)*h*ss(.25,.62,u);Bl,B=lk.mouth((3.*math.sin(sy*.6)*tilt,52,z),axm,11.5,tw(T)*2.2,bw,op*(1-.25*fr*0),max(h,.0)*(1 if u>0 else .8)+.5*up_*(u<0),w);e,rr=lk.end;L=cold+[('pt',e+B[2]*2.4,(RED*.85+HOT*.28)*max(h,.6*up_*(u<0))*(1+.8*w),5.5)]
                if up_>.02:
                    fk=type('K',(),dict(grow=lambda s,t:.56+.44*max(up_**3*.55,float(u>0)),heat=lambda s,t:max(h,.75*up_ if u<0 else 0.),finale=lambda s,t:.4,punch=lambda s,t,k=3.:w*.6))()
                    f.deep.append(lambda sc,v,t_,out,zo,ice:pit(sc,v,fk,T,out,zo,ice))
                ho=max(h,.5*up_*(u<0));u>.05 and f.deep.append(lk.throat((3.*math.sin(sy*.6)*tilt,52,z),B,ho+.03,w))
                f.deep.append(lk.solid(Bl,L));gl=f32([[*(e+B[2]*.5),*(np.array([1.1,.22,.045])*ho*(.35+.6*w)),0,0.]])
                def core(sc,v,t_,out,zo,ice):
                    q=np.zeros((1,4),np.float32);C.project(sc.h,P(v),OW,OH,1,P(f32([e])),P(q));gl[0,6]=max(float(q[0,3])*rr*2.2,1.)
                    if float(q[0,2])>0:Y.dots(sc.h,P(v),OW,OH,F_(0.),1,P(gl),P(out),P(zo),0,F_(0),4,F_(1.))
                ho>.02 and f.deep.append(core)
                if u>=0:
                    c,B2,L2,ids,D=debris(T)
                    if c:
                        Db=Blades();n=len(c);Db.ring(np.array(c),np.stack(B2),np.arange(n)*2.399,0.,np.array(L2),.4,.3,np.array(L2)*.27,.2,0.,BLACK*1.8,h*.25,np.array(ids));f.deep.append(lk.solid(Db,cold,J=3,prof=lambda u:np.sin(np.pi*np.clip(u*.9+.06,0,1))**.5))
                    if D is not None:f.near=[lambda sc,v,t_,out,zo,x:Y.dots(sc.h,P(v),OW,OH,F_(0.),len(D),P(D),P(out),P(zo),0,F_(0),4,F_(1.))]
            S,R_=needles(T)
            if S is not None and T<shut:
                def nd(sc,v,t_,out,zo,ice):
                    S_.segs(sc.h,P(v),OW,OH,len(S),P(S),P(out),P(zo),0,F_(0),4,F_(1.),F_(.8*OW/1920));R_ is not None and Y.rays(sc.h,P(v),OW,OH,len(R_),P(R_),P(out),P(zo),0,F_(0),4,F_(16.*OW/1920))
                    return lambda b:S_.segs(sc.h,P(v),OW//2,OH//2,len(S),P(S),P(b),None,1,F_(0),3,F_(.8),F_(.6*OW/1920))
                f.deep.append(nd)
            # the teeth
            if T>after[0]+.5 and T<t3+.12:
                q=mix(1.75,.545,ss(after[0]+.6,shut-.35,T))+.012*math.sin(T*2.) if T<shut-.10 else .545*(1-ss(shut-.10,shut,T));q=q if T<t2 else .030+.035*math.exp(-(T-t2)*4.);lo,upp=rows(q,.5 if T>shut else 0.,1 if T>shut+.02 else 9,1. if T<t2 else .90);glow_=0. if T<shut else (0. if T<t2 else .22+1.5*math.exp(-(T-t2)*3.0))+(0. if T<t3 else 30.)
                def shutit(sc,v,t_,out,zo,ice):
                    cam=np.array(sc.cam)
                    if T>=shut-.001:
                        d=((np.arange(OW)+.5)/OW-.5)[None]**2*2.4+((np.arange(OH)+.5)/OH-.47)[:,None]**2*1.5;out[...,:3]=(np.exp(-d*5.)*glow_)[...,None]*f32([.95,1.0,1.12]);zo[:]=1e5
                        if ice is not None:ice[:]=0
                    lit=1. if T<shut else .10+.5*math.exp(-(T-shut)*4.);L=[('dir',norm3(np.array([-.45,-.5,.62])),ICE*.22*lit,0),('dir',norm3(np.array([.1,.9,.35])),np.array([.20,.26,.36])*lit*(T<shut),0)]
                    z0=zo[OH//4:].copy()
                    for Bl in(lo,upp):Bl.build(cam,L,np.array([.020,.026,.038])*lit,FANG);Bl.paint(sc,v,out,zo,1,(RED*.05+HOT*.02)*(T>=shut)*math.exp(-(T-shut)*1.2) if T>=shut else ICE*.0)
                    if ice is not None:ice[OH//4:][zo[OH//4:]<z0-.01]=0
                f.deep.append(shutit)
            if T>=t3:
                x=T-t3;wt=(1-ss(.10,2.1,x))
                def white(sc,v,t_,out,zo,im):out[...,:3]=out[...,:3]*(1-min(wt*1.2,1.))+f32([.90,.96,1.06])*wt*wt*1.4
                f.near=[white] if x>.10 else getattr(f,'near',[])
                if x>1.0:f.near.append(flake(T))
            sh=.5*st.punch(T,k=9.)*h*amt*(T<shut) if any(abs(T-t)<.5 and T>=t for t in sw) else 0.;cx,cy,zm=lerpk(V,t);f.view=(cx,cy,zm*(1-.020*sh));f.lean=(mix(*lean,ss(0,1,t/(b-a))),0);F.adapt(f,T)
        F.shot('K',a,b,go)
    def flake(T):
        """the one small thing that is left"""
        x=T-t3-1.0;D=(total-t3-1.0)
        def go(sc,v,t_,out,zo,im):
            land=min(x/(D-3.0),1.);e=land;p=np.array([1.1*math.sin(x*.7)*(1-e)+.15,13.5,mix(12.6,5.55,e**1.15)]);an=x*.35;R=.46;S=[];tl=.55+.45*math.cos(x*.9)*(1-e);k=min(x/.8,1)*(1-.65*ss(D-2.6,D-1.2,x))
            for a in range(6):
                t=an+a/6*TAU;d=np.array([math.cos(t),.25*math.sin(t*1.)*0,math.sin(t)*tl]);n_=np.array([-math.sin(t),0,math.cos(t)*tl]);S.append([*p,*(p+d*R),*(np.array([.75,.88,1.1])*.55*k),.012,.005,9.])
                for f0,l in((.38,.26),(.60,.30),(.80,.16)):
                    for sg in(-1,1):q=p+d*R*f0;S.append([*q,*(q+(d*.5+n_*sg*.866)*R*l),*(np.array([.75,.88,1.1])*.42*k),.007,.003,9.])
            S=f32(S);S_.segs(sc.h,P(v),OW,OH,len(S),P(S),P(out),P(zo),0,F_(0),4,F_(1.),F_(.8*OW/1920));G=f32([[*p,*(np.array([.5,.7,1.])*.10*k),26*OW/1920,0.]]);Y.dots(sc.h,P(v),OW,OH,F_(0.),1,P(G),P(out),P(zo),0,F_(0),4,F_(1.))
        return go
    def square(a,b,V):
        def go(f,sc,t,T):
            h,g,k,amp,w=common(f,sc,T,'H');f.people=[Shifted(m,a) for m in crowd((-1.2,40.))];f.I=dict(night=.44,aur=np.array(lerp([.5,.6,.9],[1.4,.09,.07],h)),house=np.array(lerp([1.,1.,1.],[.50,.09,.045],h)),chapel=np.array(lerp([1.,1.,1.],[1.0,.09,.045],h)),lamps=np.array(lerp([1.,1.,1.],[.7,.13,.055],h)),tree=np.array(lerp([.6,.6,.6],[1.1,.045,.028],h))*(.92+.25*k));f.fwk=.085;f.ex=7.4;f.focus=1/16.;f.flash=f.flash+skylight(T,h)*.8;f.deep=[wheel(T,h,amp,tuple(sky_at(sc,'H',.10,mix(1.05,.52,ss(rev[0]-4.,rev[0]+3.6,T)),420.)),150.,(np.array(sc.cam)-sky_at(sc,'H',.10,.52,420.)))]+f.deep;sh=.5*st.punch(T,k=9.)*h;cx,cy,zm=lerpk(V,t);f.view=(cx,cy,zm*(1-.016*sh));f.lean=(mix(-.05,.05,t/(b-a)),0);F.adapt(f,T)
        F.shot('H',a,b,go)
    def faces(a,b,V=None):
        def go(f,sc,t,T):
            fire_circle(f,sc,T,t+30);f.people=[Shifted(m,a) for m in f.people];h=st.heat(T);g=min(T/max(big[0],1.),1);k=st.punch(T,k=5.);fl=strike(Place('K'),st,T,'K')[1];f.fwL=fl*.9+np.array([.14,.010,.005])*h*(.8+1.6*k)+skylight(T,h)*.42;f.fwk=2.0;f.skyk=.4;f.hero=.022;f.folk=.008;f.I=dict(night=.30,aur=np.array(lerp([.5,.6,.9],[1.1,.07,.05],h)),fire=np.array([.045,.012,.007])*(1+.6*k*h),lamps=np.array([.06,.02,.013]));f.snowt=st.snow(T);f.wind=(3.,.6);f.snow=1100;f.sat=.85
            for q in f.spr:
                if q[8]==1:q[6]*=.6;q[5]*=.65;q[4]*=.8
            f.ex=auto_ex(sc,dict(night=.34,aur=.8,fire=.085,lamps=.5),.55);f.view=lerpk(V or [(0,(-.10,.02,.72)),(b-a,(.06,.03,.62))],t);f.lean=(mix(-.05,.05,t/(b-a)),0)
        F.shot('G',a,b,go)
    F.kit=dict(lake=lake,square=square,faces=faces)
    # ── the shots
    WD=[((.0,.02,.965),(.0,.03,.92)),((.0,.04,.93),(.0,.01,.965))];LK=[((.0,-.44,.52),(.0,-.36,.60)),((-.22,-.40,.46),(-.02,-.40,.52)),((.20,-.34,.54),(.05,-.42,.50))];SK=[((.0,.42,.50),(.0,.36,.58)),((-.10,.40,.46),(.05,.42,.52))];n=dict(w=0,j=0,b=0);bl=float(np.median(np.diff(bars))) if len(bars)>2 else 2.
    def view(kind,d):P_=dict(w=WD,j=LK,b=SK)[kind];q0,q1=P_[n[kind]%len(P_)];n[kind]+=1;return [(0,q0),(d,q1)]
    ends=[(a,b,1) for a,b in st.loud]+[(a,b,0) for a,b in st.holes];ends.sort();o=0
    for i,(a,b,hot) in enumerate(ends):
        a=0. if i==0 else a;b=ends[i+1][0] if i<len(ends)-1 else b
        if a>=big[0]-.05:break
        d=b-a
        if not hot:
            if i==0:V=[(0,(.0,.10,.86)),(d,(.0,.02,.95))]
            elif abs(a-rev[0])<.1:V=[(0,(.0,.0,.95)),(d*.55,(.0,.16,.80)),(d,(.0,.36,.60))]
            elif abs(a-before[0])<.1:V=[(0,(.0,.34,.62)),(d*.42,(.0,.10,.86)),(d*.8,(.0,-.24,.70)),(d,(.0,-.30,.64))]
            elif d<1.7 and a>rev[1]:V=view('b',d)
            else:V=[(0,(.0,.04,.95)),(d,(.0,.10,.88))] if n['w']%2 else [(0,(.0,-.20,.76)),(d,(.0,-.10,.86))]
            lake(a,b,V,.0);continue
        t=a
        while b-t>.05:
            want=(2 if d>9 else 1)*bl*(1. if bl>1.5 else 2.);c=[q for q in bars if t+want*.7<=q<=b-.9];e=min(c,key=lambda q:abs(q-t-want)) if c and b-t>want*1.35 else b;late=t>rev[1];k='w' if t==a else ('bjhjwbj' if late else 'jhwjhwj' if t<34 else 'jbhwbjw')[o%7];o+=t>a;z=e-t
            if k in 'wjb':lake(t,e,view(k,z),1.)
            elif k=='h':square(t,e,[(0,(.0,.16,.94)),(z,(.0,.25,.99))] if o%2 else [(0,(.02,.24,.80)),(z,(.0,.25,.88))])
            else:faces(t,e)
            t=e
    x=big[0];d=big[1]-x;lake(x,t3+.02,[(0,(.0,-.16,.80)),(.8,(.0,-.04,.90)),(d*.45,(.0,.0,.72)),(d*.72,(.0,.02,.66)),(d,(.0,.04,.84)),(d+2.2,(.0,.03,.93)),(t3-x,(.0,.02,.965))],1.,(-.35,.55));lake(t3+.02,total,[(0,(.0,.02,.965)),(total-t3,(.0,-.03,.93))],0.,(.0,.12))
    if title:
        z=st.holes[0][1] if st.holes and st.holes[0][0]<.5 and st.holes[0][1]>2.2 else 4.5;w=[(title.upper(),'marc',88 if len(title)<22 else 60,.16)];by and w.append((by,'cg500i',44,.03));F.say(w,.44,.55,z,i=.9,o=.034)
    if end:F.say([(end,'cg500i',44,.012)],.20,total-5.,total-1.2,i=.9,o=.6)
    F.cuts=[(q['a'],None,q['n']) for q in F.SH];F.marks=dict(reveal=rev,before=before,big=big,after=after,shut=shut,t2=t2,t3=t3,total=total);return F
