"""the Terror: the scribble from the cover of "Bitcrushed Terror". black spines, two ringed red eyes, a zigzag mouth.
   pose(...) says how it stands; blocks(pose) builds it from little cubes; real(pose) builds it from quills, claws and wet eyes.
   it is 27 cm tall, faces +z, and stands on y=0. all lengths in metres."""
import sys,os
import numpy as np,math
A=np.array
EYE=[A([-.040,.196,.060]),A([.040,.196,.060])];ER=.033
def rot(y=0,x=0,z=0):
    cy,sy,cx,sx,cz,sz=math.cos(y),math.sin(y),math.cos(x),math.sin(x),math.cos(z),math.sin(z)
    return A([[cy,0,sy],[0,1,0],[-sy,0,cy]])@A([[1,0,0],[0,cx,-sx],[0,sx,cx]])@A([[cz,-sz,0],[sz,cz,0],[0,0,1]])
class Pose:
    """at: where it stands · yaw: which way · lean/tilt: body · squash: 1 normal, less = crouched · hands, feet: places in its own space · open: eyes 0..1 · gaze: (x,y) −1..1 · jaw 0..1 · smile: 1 glad, −1 sad · spike: how far the spines stand out (1 normal) · wild: how much they shiver · size"""
    def __init__(s,at=(0,0,0),yaw=0.,lean=0.,tilt=0.,squash=1.,hands=None,feet=None,open=1.,gaze=(0,0),jaw=0.,spike=1.,wild=0.,size=1.,seed=0,lift=0.,smile=1.):
        s.at=A(at,float);s.yaw,s.lean,s.tilt,s.squash,s.open,s.gaze,s.jaw,s.spike,s.wild,s.size,s.seed,s.lift,s.smile=yaw,lean,tilt,squash,open,gaze,jaw,spike,wild,size,seed,lift,smile
        s.hands=[A(h,float) for h in(hands or [(-.125,.035,.085),(.125,.035,.085)])];s.feet=[A(h,float) for h in(feet or [(-.092,.0,.050),(.092,.0,.050)])]
        s.R=rot(yaw)*size;s.B=rot(0,lean,tilt)
    def body(s,p):
        """from the body's own space to where it leans"""
        p=np.asarray(p,float);q=p-A([0,.07,0]);q=q*A([1+(1-s.squash)*.5,s.squash,1+(1-s.squash)*.5]);return q@s.B.T+A([0,.07+s.lift,0])
    def out(s,p):return np.asarray(p)@s.R.T+s.at
def two(a,c,l1,l2,bend):
    """where the elbow is"""
    d=c-a;L=np.linalg.norm(d);L2=min(L,(l1+l2)*.999);u=d/(L+1e-9);x=(l1*l1-l2*l2+L2*L2)/(2*L2);h=math.sqrt(max(l1*l1-x*x,0));b=A(bend,float);b=b-u*b.dot(u);b/=np.linalg.norm(b)+1e-9;return a+u*x+b*h
def limbs(P):
    """[(points, radii)] arms and legs, in its own space"""
    o=[]
    for k,s in enumerate((-1,1)):
        a=P.body([s*.070,.155,.018]);h=P.hands[k];e=two(a,h,.085,.080,(s*1.,-.15,-.5));o.append(([a,e,h],[.015,.0115,.0095],'arm',s))
        a=P.body([s*.050,.072,-.005]);h=P.feet[k]+A([0,.016,0]);e=two(a,h,.062,.060,(s*.8,.5,.55));o.append(([a,e,h],[.021,.015,.012],'leg',s))
    return o
def claws(P):
    o=[]
    for p,r,w,s in limbs(P):
        d=p[2]-p[1];d/=np.linalg.norm(d)+1e-9;n=3
        for j in range(n):
            f=(j-1)*.62
            if w=='leg':u=A([math.sin(f)+s*.22,-.22,math.cos(f)]);L=.034
            else:x=np.cross(d,[0,1,0]);x/=np.linalg.norm(x)+1e-9;u=d*.9+x*f*.95+A([0,-.25,.25]);L=.042
            u/=np.linalg.norm(u);o.append((p[2],p[2]+u*L*.55+A([0,.006,0]),p[2]+u*L+A([0,-.012,0])))
    return o
_g=np.random.default_rng(5);_n=150;_k=np.arange(_n)+.5;_ph=np.arccos(1-2*_k/_n);_th=np.pi*(1+5**.5)*_k
SD=np.stack([np.cos(_th)*np.sin(_ph),np.cos(_ph),np.sin(_th)*np.sin(_ph)],1)+_g.normal(size=(_n,3))*.10;SD/=np.linalg.norm(SD,axis=1,keepdims=True)
SL=.030+.040*_g.random(_n)**1.4+.020*(SD[:,1]>.35)
RB=A([.082,.104,.074]);CB=A([0,.150,0])
def spines(P,t=0.):
    """[(root, tip)] the big ones"""
    r=np.random.default_rng(int(P.seed));keep=[];face=(SD[:,2]>.52)&(SD[:,1]<.72)&(SD[:,1]>-.75);d=SD[~face];l=SL[~face]*P.spike*(1+P.wild*(r.random((~face).sum())-.25)*1.1);d=d+r.normal(size=d.shape)*.16*P.wild+A([0,.18,-.10]);d/=np.linalg.norm(d,axis=1,keepdims=True)
    a=CB+SD[~face]*RB*.9;return P.body(a),P.body(a+d*(l[:,None]+.012))
def seg(X,a,b,ra,rb):
    ab=b-a;t=np.clip(((X-a)@ab)/(ab@ab+1e-12),0,1);return np.linalg.norm(X-a-t[:,None]*ab,axis=1)-(ra+(rb-ra)*t)
def blocks(P,u=.0075,beat=0.,glow=1.):
    """little cubes, lined up with the world, like a picture from an old game. gives rows for Wood.loose"""
    # points on everything, then snapped to the grid
    lo=P.at-A([.26,.02,.26])*P.size;hi=P.at+A([.26,.42,.26])*P.size;i0=np.floor(lo/u).astype(int);i1=np.ceil(hi/u).astype(int);G=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(i0,i1)],indexing='ij'),-1).reshape(-1,3);X=(G+.5)*u;L=(X-P.at)@np.linalg.inv(P.R).T    # in its own space
    uu=u/P.size;q=((L-A([0,.07+P.lift,0]))@P.B)/A([1+(1-P.squash)*.5,P.squash,1+(1-P.squash)*.5])+A([0,.07,0])                                        # in the body's space
    e=(q-CB)/RB;egg=(np.linalg.norm(e,axis=1)-1)*RB.min();egg=np.minimum(egg,(np.linalg.norm((q-A([0,.205,.010]))/A([.070,.052,.062]),axis=1)-1)*.052);s=egg.copy()
    for p,r,_,_ in limbs(P):s=np.minimum(s,np.minimum(seg(L,p[0],p[1],r[0],r[1]),seg(L,p[1],p[2],r[1],r[2])))
    for a,b,c in claws(P):s=np.minimum(s,np.minimum(seg(L,a,b,.007,.0055),seg(L,b,c,.0055,.004)))
    a,b=spines(P);near=s>0;Y=L[near];m=np.full(len(Y),9.)
    for x,y in zip(a,b):
        k=np.abs(Y-(x+y)/2).max(1)<np.abs(y-x).max()/2+uu;m[k]=np.minimum(m[k],seg(Y[k],x,y,uu*.62,uu*.45))
    s[near]=np.minimum(s[near],m)
    r=np.random.default_rng(3);h=np.sin(G@A([12.9898,78.233,37.719]))*43758.5453;h-=np.floor(h);inn=s<uu*.5;col=np.repeat((.010+.020*h)[:,None],3,1)*A([1.,.95,1.15]);em=np.zeros_like(col);ro=np.full(len(G),.30)
    # eyes: white, red ring, dark, and a hot centre, as on the drawing
    for k,E in enumerate(EYE):
        gx=A([P.gaze[0]*.008,P.gaze[1]*.007,0]);d=q-E;rr=np.linalg.norm(d[:,:2],axis=1);disc=(np.linalg.norm(d*A([1,1,.62]),axis=1)<ER+uu*.35);inn|=disc;f=disc&(d[:,2]>-.004);ri=np.linalg.norm((d-gx)[:,:2],axis=1);op=min(P.open,1.);lid=np.abs(d[:,1])>ER*1.05*P.open*(1-(1-op)*1.7*np.clip(d[:,0]/ER,-1,1)**2)
        if op<.05:lid[:]=True
        def put(mask,c,e):col[mask]=c;em[mask]=A(e)*glow
        put(f,(.80,.76,.70),(.10,.08,.07));put(f&(ri<ER*.80),(.75,.03,.03),(1.5,.05,.03));put(f&(ri<ER*.56),(.05,.01,.012),(.05,.0,.0));put(f&(ri<ER*.27),(1.,.12,.08),(3.2,.22,.10));put(f&lid,(.018,.016,.022),(0,0,0));ro[f]=.12
    # the mouth: a red zigzag, teeth either side of it
    x=q[:,0];zz=np.abs(((x+.056)/.0187)%2-1)*2-1;ym=.132+zz*.0105-P.smile*(.0125 if P.smile>0 else .0085)*(np.cos(x*40)-.2);w=uu*.62+.012*P.jaw;f=(np.abs(x)<.058)&(q[:,2]>.030)&(np.abs(q[:,1]-ym)<w)&(egg<uu*1.2)&(q[:,2]<.092);inn|=f;col[f]=(.8,.04,.03);em[f]=A([2.2,.10,.05])*glow
    # only what can be seen
    n=i1-i0;V=inn.reshape(n);pad=np.pad(V,1);hid=pad[:-2,1:-1,1:-1]&pad[2:,1:-1,1:-1]&pad[1:-1,:-2,1:-1]&pad[1:-1,2:,1:-1]&pad[1:-1,1:-1,:-2]&pad[1:-1,1:-1,2:];k=(V&~hid).ravel();N=int(k.sum());o=np.zeros((N,20),np.float32);o[:,:3]=X[k];hh=u*.4975;o[:,3]=hh;o[:,7]=hh;o[:,11]=hh;o[:,12:15]=col[k];o[:,15:18]=em[k];o[:,18]=ro[k];return o
def eyes(P):return [P.out(P.body(E+A([0,0,.045]))) for E in EYE]
def lamps(P,k=1.,fog=.0):
    """the light its eyes throw"""
    return [(tuple(e),.012,(1.10*k*P.open,.07*k*P.open,.035*k*P.open),fog) for e in eyes(P)]
# ------------------------------------------------------------------ the real one, for the very end: bristles, quills, claws, wet eyes, dew
def _smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def _flesh(P,L):
    """how far a point is from his skin"""
    q=((L-A([0,.07+P.lift,0]))@P.B)/A([1+(1-P.squash)*.5,P.squash,1+(1-P.squash)*.5])+A([0,.07,0]);s=(np.linalg.norm((q-CB)/(RB*.93),axis=1)-1)*RB.min();s=_smin(s,(np.linalg.norm((q-A([0,.205,.008]))/A([.070,.052,.060]),axis=1)-1)*.052,.03)
    for p,r,_,_ in limbs(P):s=_smin(s,np.minimum(seg(L,p[0],p[1],r[0],r[1]*.9),seg(L,p[1],p[2],r[1]*.9,r[2])),.016)
    for E in EYE:s=_smin(s,np.abs(np.linalg.norm(q-E,axis=1)-ER*1.02)-.0045+np.maximum(0,(q[:,2]-E[2]-.012))*1.2,.006);s=np.maximum(s,-(np.linalg.norm(q-E,axis=1)-ER*1.0))
    return s,q
def _cones(root,d,side,L,r,bend,col,tip,rough,kind,n=4,m=5):
    """many bent hairs at once"""
    N=len(root);t=np.linspace(0,1,m+1);b=np.cross(d,side);a=np.arange(n)/n*2*np.pi;V=[];Nn=[];C=[]
    for x in t:
        c=root+d*(L*x)[:,None]+bend*(L*x*x)[:,None];rr=(r*(1-x)**.8+r*.03)[:,None];co=col*(1-x**1.5)+tip*x**1.5
        for w in a:n_=side*math.cos(w)+b*math.sin(w);V.append(c+n_*rr);Nn.append(n_);C.append(co)
    V=np.stack(V,1);Nn=np.stack(Nn,1);C=np.stack(C,1);k=(m+1)*n;o=np.zeros((N*k,12),np.float32);o[:,:3]=V.reshape(-1,3);o[:,3:6]=Nn.reshape(-1,3);o[:,6:9]=C.reshape(-1,3);o[:,9]=rough;o[:,11]=kind
    f=[]
    for j in range(m):
        for w in range(n):p,q=j*n+w,j*n+(w+1)%n;f+=[(p,q,p+n),(q,q+n,p+n)]
    f=np.array(f);return o,(f[None]+(np.arange(N)*k)[:,None,None]).reshape(-1,3)
def _ball(c,r,col,rough,kind,n=40,sq=(1,1,1),R=np.eye(3)):
    u,v=np.meshgrid(np.linspace(0,2*np.pi,2*n+1),np.linspace(0,np.pi,n+1));p=np.stack([np.sin(v)*np.cos(u),np.sin(v)*np.sin(u),np.cos(v)],-1).reshape(-1,3);o=np.zeros((len(p),12),np.float32);o[:,:3]=(p*sq)@np.asarray(R).T*r+c;m=(p/sq)@np.asarray(R).T;o[:,3:6]=m/np.linalg.norm(m,axis=1,keepdims=True);o[:,6:9]=col(p) if callable(col) else col;o[:,9]=rough;o[:,11]=kind;w=2*n+1;i=np.arange(n*w).reshape(n,w)[:,:-1].ravel();return o,np.concatenate([np.stack([i,i+1,i+w],1),np.stack([i+1,i+w+1,i+w],1)])
def real(P,hairs=26000,dew=60,seed=4,glow=.35):
    """vertices and faces for Wood.thing"""
    from skimage.measure import marching_cubes
    FUR,EYEK,DROP,PLAIN=15,16,4,0;r=np.random.default_rng(seed);h=.0026;lo=A([-.20,-.01,-.12]);n=(A([.40,.33,.29])/h).astype(int);G=np.stack(np.meshgrid(*[np.arange(k)*h for k in n],indexing='ij'),-1).reshape(-1,3)+lo;s=np.concatenate([_flesh(P,g)[0] for g in np.array_split(G,12)]).reshape(n);v,f,nn,_=marching_cubes(s.astype(np.float32),0.,spacing=(h,)*3);v=v+lo;out=[];base=0
    def add(o,f):
        nonlocal base;out.append((o,np.asarray(f)+base));base+=len(o)
    q=((v-A([0,.07+P.lift,0]))@P.B)/A([1+(1-P.squash)*.5,P.squash,1+(1-P.squash)*.5])+A([0,.07,0]);e=.0016;g=np.stack([(_flesh(P,v+d)[0]-_flesh(P,v-d)[0]) for d in np.eye(3)*e],1);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9;o=np.zeros((len(v),12),np.float32);o[:,:3]=v;o[:,3:6]=g;o[:,6:9]=[.020,.013,.018];o[:,9]=.42;o[:,11]=FUR;add(o,f)
    # hair, everywhere but the eyes and the claws. short on the face, long and swept back on the head
    ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1);k=r.choice(len(f),hairs,p=ar/ar.sum());b=r.dirichlet([1,1,1],hairs);p=(v[f[k]]*b[:,:,None]).sum(1);nm=(g[f[k]]*b[:,:,None]).sum(1);nm/=np.linalg.norm(nm,axis=1,keepdims=True);qq=(q[f[k]]*b[:,:,None]).sum(1);de=np.min([np.linalg.norm(qq-E,axis=1) for E in EYE],axis=0);body=np.linalg.norm((qq-CB)/RB,axis=1)<1.35;face=body&(qq[:,2]>.030)&(np.abs(qq[:,0])<.075)&(qq[:,1]>.095);mouth=face&(np.abs(qq[:,1]-.130)<.017)&(np.abs(qq[:,0])<.062);keep=(de>ER*1.10)&~(mouth&(r.random(hairs)<.75));p,nm,qq,body,face=[a[keep] for a in(p,nm,qq,body,face)];N=len(p)
    L=np.where(body,.024+.016*r.random(N),.013+.008*r.random(N));L=np.where(face,.007+.005*r.random(N),L);L*=1+.55*np.clip((qq[:,1]-.19)/.06,0,1)*body*~face;sweep=A([0,-.35,-.45])+np.where((qq[:,1]>.2)[:,None],A([0,.75,-.10]),0.);d=nm+r.normal(size=(N,3))*.22+sweep*.55;d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,r.normal(size=(N,3)));sd/=np.linalg.norm(sd,axis=1,keepdims=True)
    warm=r.random(N)[:,None];col=np.broadcast_to(A([.016,.012,.018]),(N,3));tip=A([.060,.045,.075])*(1-warm)+A([.24,.12,.095])*warm*.8;o,ff=_cones(p,d,sd,L,.00052+.00030*r.random(N),r.normal(size=(N,3))*.18+A([0,-.22,0]),col,tip,.30,FUR);add(o,ff)
    # the big quills, dark with pale rings
    a,b=spines(P);N=len(a);d=b-a;L=np.linalg.norm(d,axis=1);d/=L[:,None];sd=np.cross(d,r.normal(size=(N,3)));sd/=np.linalg.norm(sd,axis=1,keepdims=True);o,ff=_cones(a,d,sd,L*1.05,np.full(N,.0030),r.normal(size=(N,3))*.10,np.broadcast_to(A([.016,.011,.016]),(N,3)),np.broadcast_to(A([.45,.30,.22]),(N,3)),.24,FUR,8,9);add(o,ff);tips=a+d*(L*1.02)[:,None]
    for x,y,z in claws(P):d=(z-x);l=np.linalg.norm(d);d=(d/l)[None];sd=np.cross(d,[[0,1,.1]]);sd/=np.linalg.norm(sd);o,ff=_cones(x[None],d,sd,A([l*1.15]),A([.0052]),A([[0,-.35,0]]),A([[.05,.035,.035]]),A([[.62,.50,.42]]),.18,FUR,10,9);add(o,ff)
    # eyes: white, a red ring with fibres, a dark well
    B=P.B
    for j,E in enumerate(EYE):
        gz=rot(P.gaze[0]*.45,-P.gaze[1]*.40)
        def paint(u):
            th=np.arctan2(np.hypot(u[:,0],u[:,1]),u[:,2]);an=np.arctan2(u[:,1],u[:,0]);fb=.5+.5*np.sin(an*47+3*np.sin(an*13))*np.sin(an*29+1.7);c=np.repeat(A([[.80,.74,.70]]),len(u),0);v_=np.clip(np.sin(an*17+5*np.sin(th*9)+j)*8-7,0,1)*np.clip((th-.75)*2,0,1);c=c*(1-v_[:,None]*A([0.1,.6,.6]));ir=np.clip((.80-th)/.03,0,1)[:,None];ci=A([.55,.020,.015])*(.55+.9*fb[:,None])+A([.35,.14,.02])*np.clip(1-np.abs(th-.46)/.07,0,1)[:,None];c=c*(1-ir)+ci*ir;rim=np.clip(1-np.abs(th-.80)/.05,0,1)[:,None];c=c*(1-.75*rim);pu=np.clip((.36-th)/.025,0,1)[:,None];c=c*(1-pu)+A([.006,.004,.005])*pu;return c
        c=P.body(E);o,ff=_ball(c,ER*.985,paint,.075,EYEK,64,(1,1,1),B@gz);add(o,ff)
        if P.open<.98:pass
    # his mouth: the zigzag, as a soft seam with a little light in it
    x=np.linspace(-.056,.056,140);zz=np.abs(((x+.056)/.0187)%2-1)*2-1;y=.132+zz*.0098-P.smile*(.0125 if P.smile>0 else .0085)*(np.cos(x*40)-.2);z=np.zeros_like(x)
    for i in range(len(x)):
        t=np.linspace(.02,.11,90);S=_flesh(P,P.body(np.stack([np.full(90,x[i]),np.full(90,y[i]),t],1)))[0];z[i]=t[np.argmin(np.abs(S))]
    c=P.body(np.stack([x,y,z+.0012],1));tg=np.gradient(c,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);u=np.cross(tg,A([0,0,1.])@B.T);u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(tg,u);an=np.arange(8)/8*2*np.pi;rr=.0021*np.clip(np.minimum(x+.058,.058-x)*120,.2,1);pts=np.stack([c+u*(np.cos(q_)*rr)[:,None]+w*(np.sin(q_)*rr)[:,None] for q_ in an],1).reshape(-1,3);nr=np.stack([u*np.cos(q_)+w*np.sin(q_) for q_ in an],1).reshape(-1,3);o=np.zeros((len(pts),12),np.float32);o[:,:3]=pts;o[:,3:6]=nr;o[:,6:9]=[.42,.022,.020];o[:,9]=.16;o[:,10]=glow;o[:,11]=FUR;i=np.arange(139)[:,None]*8+np.arange(8)[None];i2=np.arange(139)[:,None]*8+(np.arange(8)[None]+1)%8;add(o,np.concatenate([np.stack([i.ravel(),i2.ravel(),i.ravel()+8],1),np.stack([i2.ravel(),i2.ravel()+8,i.ravel()+8],1)]))
    # morning dew on the tips
    for j in r.choice(len(tips),min(dew,len(tips)),False):o,ff=_ball(tips[j]-A([0,.0012,0]),.0018+.0020*r.random(),A([.9,.95,1.]),.05,DROP,12);add(o,ff)
    V=np.concatenate([o for o,_ in out]);F=np.concatenate([f for _,f in out]);V[:,:3]=P.out(V[:,:3]);V[:,3:6]=V[:,3:6]@(P.R.T/P.size);return V,F.astype(np.uint32)
# ------------------------------------------------------------------ how he moves
def _step(p,duty,lift):
    p=p%1.
    if p<duty:return .5-p/duty,0.
    q=(p-duty)/(1-duty);s=q*q*(3-2*q);return -.5+s,math.sin(math.pi*q)*lift
def walk(ph,at,yaw,stride=.13,run=0.,**k):
    """one moment of a walk (run 0) or a gallop (run 1). ph counts whole strides; he gets forward stride/duty per stride"""
    d=.62-.20*run;L=.045+.05*run;f=[];h=[]
    for s,o in((-1,0.),(1,.5+.0*run)):x,y=_step(ph+o,d,L);f.append((s*.080,y,.030+stride*x));x,y=_step(ph+o+.5-.12*run,d,L*1.2);h.append((s*.125,.018+y,.095+stride*1.1*x))
    b=abs(math.sin(2*math.pi*(ph+.10)));q=dict(at=at,yaw=yaw,feet=f,hands=h,lift=(.006+.030*run)*b,squash=1-.05*(1-b)-.05*run*(1-b),lean=.05+.16*run,tilt=.06*math.sin(2*math.pi*ph)*(1-.4*run));q.update(k);return Pose(**q)
def gait(stride=.13,run=0.):return stride/(.62-.20*run)
def hop(u,at,yaw,high=.16,far=0.,**k):
    """u 0 crouch · .22 off the ground · .78 down again · 1 standing.  at is where he starts, far how far forward he lands"""
    a=A(at,float);fw=A([math.sin(yaw),0,math.cos(yaw)]);air=min(max((u-.22)/.56,0),1);y=4*high*air*(1-air);sq=1-.26*math.sin(math.pi*min(u/.22,1))**1. if u<.22 else 1.10-.10*air*2 if u<.5 else 1. if u<.78 else 1-.30*math.sin(math.pi*min((u-.78)/.22,1))
    up=math.sin(math.pi*air) if 0<air<1 else 0.;q=dict(at=a+fw*far*air+A([0,y,0]),yaw=yaw,squash=sq,feet=[(-.070,-.02*up,.02-.05*up),(.070,-.02*up,.02-.05*up)],hands=[(-.13-.05*up,.03+.20*up,.09-.03*up),(.13+.05*up,.03+.20*up,.09-.03*up)],spike=1+.35*up-.3*(sq<.9),lean=.10-.15*up);q.update(k);return Pose(**q)
def sit(at,yaw,**k):q=dict(at=at,yaw=yaw,squash=.86,lift=-.022,feet=[(-.075,.005,.115),(.075,.005,.115)],hands=[(-.095,.055,.105),(.095,.055,.105)],lean=.05,spike=.6);q.update(k);return Pose(**q)
# ------------------------------------------------------------------ the real one, able to move: every hair keeps its root
def _onto(a,b):
    a=a/(np.linalg.norm(a)+1e-12);b=b/(np.linalg.norm(b)+1e-12);v=np.cross(a,b);c=a@b
    if c<-.9999:return -np.eye(3)
    K=A([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
class Real:
    def __init__(s,hairs=30000,seed=4,fine=.0026,thin=1.,near=None):
        """near: for a close-up, the places the lens looks from, in his own body's space. then short dense fur grows right up to his mouth (never across it, seen from there) and the quills bend in one smooth curve. without it nothing changes"""
        s.near=near
        from skimage.measure import marching_cubes
        r=np.random.default_rng(seed);P=s.P0=Pose(spike=.85);h=fine;lo=A([-.20,-.01,-.12]);n=(A([.40,.33,.29])/h).astype(int);G=np.stack(np.meshgrid(*[np.arange(k)*h for k in n],indexing='ij'),-1).reshape(-1,3)+lo;sd_=np.concatenate([_flesh(P,g)[0] for g in np.array_split(G,12)]).reshape(n);v,f,_,_=marching_cubes(sd_.astype(np.float32),0.,spacing=(h,)*3);v=v+lo;e=.0016;g=np.stack([(_flesh(P,v+d)[0]-_flesh(P,v-d)[0]) for d in np.eye(3)*e],1);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
        s.V,s.F,s.root=[],[],[];s.b=0
        o=np.zeros((len(v),12),np.float32);o[:,:3]=v;o[:,3:6]=g;o[:,6:9]=[.024,.016,.022];o[:,9]=.95;o[:,11]=15;s._add(o,f,v)
        ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1);k=r.choice(len(f),hairs,p=ar/ar.sum());b=r.dirichlet([1,1,1],hairs);p=(v[f[k]]*b[:,:,None]).sum(1);nm=(g[f[k]]*b[:,:,None]).sum(1);nm/=np.linalg.norm(nm,axis=1,keepdims=True);de=np.min([np.linalg.norm(p-E,axis=1) for E in EYE],axis=0);body=np.linalg.norm((p-CB)/RB,axis=1)<1.35;face=body&(p[:,2]>.030)&(np.abs(p[:,0])<.075)&(p[:,1]>.095);mouth=face&(np.abs(p[:,1]-.130)<.019)&(np.abs(p[:,0])<.062);keep=(de>ER*1.10)&~(mouth&(r.random(hairs)<.75));p,nm,body,face=[a[keep] for a in(p,nm,body,face)];N=len(p)
        L=np.where(body,.024+.016*r.random(N),.013+.008*r.random(N));L=np.where(face,.007+.005*r.random(N),L);L*=1+.55*np.clip((p[:,1]-.19)/.06,0,1)*body*~face;sweep=A([0,-.35,-.45])+np.where((p[:,1]>.2)[:,None],A([0,.75,-.10]),0.);d=nm+r.normal(size=(N,3))*.22+sweep*.55;d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,r.normal(size=(N,3)));sd/=np.linalg.norm(sd,axis=1,keepdims=True);warm=r.random(N)[:,None];col=np.broadcast_to(A([.016,.012,.018]),(N,3));tip=A([.060,.045,.075])*(1-warm)+A([.24,.12,.095])*warm*.8
        o,ff=_cones(p,d,sd,L,(.00052+.00030*r.random(N))*thin,r.normal(size=(N,3))*.18+A([0,-.22,0]),col,tip,.30,15);s._add(o,ff,np.repeat(p,len(o)//N,0))
        a,b=spines(P);N=len(a);d=b-a;L=np.linalg.norm(d,axis=1);d/=L[:,None];sd=np.cross(d,r.normal(size=(N,3)));sd/=np.linalg.norm(sd,axis=1,keepdims=True);o,ff=_cones(a,d,sd,L*1.05,np.full(N,.0030),r.normal(size=(N,3))*.10,np.broadcast_to(A([.016,.011,.016]),(N,3)),np.broadcast_to(A([.45,.30,.22]),(N,3)),.24,15,8,9 if near is None else 36);s.quill=(s.b,len(o));s._add(o,ff,np.repeat(a,len(o)//N,0))
        i=np.arange(N)*(len(o)//N)+len(o)//N-1;s.tips=s.quill[0]+i
        for x,y,z in claws(P):d=(z-x);l=np.linalg.norm(d);d=(d/l)[None];sd=np.cross(d,[[0,1,.1]]);sd/=np.linalg.norm(sd);o,ff=_cones(x[None],d,sd,A([l*1.15]),A([.0052]),A([[0,-.35,0]]),A([[.05,.035,.035]]),A([[.62,.50,.42]]),.18,15,10,9);s._add(o,ff,np.repeat((x-d[0]*.004)[None],len(o),0))
        if near is not None:s._muzzle(v,f,g,ar,hairs*2/ar.sum(),thin)
        s.V=np.concatenate(s.V);s.F=np.concatenate(s.F).astype(np.uint32);s.root=np.concatenate(s.root)
        # which bones each root hangs on: the body, or one of eight pieces of limb
        R=s.root;q=(R-CB)/RB;D=[np.maximum(np.minimum((np.linalg.norm(q,axis=1)-1)*RB.min(),(np.linalg.norm((R-A([0,.205,.008]))/A([.070,.052,.060]),axis=1)-1)*.052),-.02)+.004]
        for p,rr,_,_ in limbs(P):D+=[seg(R,p[0],p[1],rr[0],rr[1]),seg(R,p[1],p[2],rr[1],rr[2])]
        D=np.stack(D,1);W=np.exp(-np.maximum(D-D.min(1,keepdims=True),0)/.0055);i=np.argsort(-W,1)[:,:3];w=np.take_along_axis(W,i,1);s.bi=i;s.bw=(w/w.sum(1,keepdims=True)).astype(np.float32);s.seed=seed;s.mz={}
    def _muzzle(s,v,f,g,ar,rho,thin):
        """the fur round the mouth that was left out above, by its own dice: as on the rest of the face at the rim (and a little more there, thinning out over the cheeks), shorter, finer and denser toward the red line, combed away from it"""
        from scipy.spatial import cKDTree
        r=np.random.default_rng(77);n=s._zig(1.);T=cKDTree(n);c=v[f].mean(1);ax,ay=np.abs(c[:,0]),np.abs(c[:,1]-.130);lin=lambda a,b,x:np.clip((b-x)/(b-a),0,1);out=(c[:,2]>.030)&(ay<.019)&(ax<.062);m=.75*out+.70*lin(.056,.080,ax)*lin(.018,.032,ay)*lin(.036,.020,c[:,2]);m*=(np.linalg.norm((c-CB)/RB,axis=1)<1.35)&(np.min([np.linalg.norm(c-E,axis=1) for E in EYE],axis=0)>ER*1.25);i=np.nonzero(m>0)[0]
        long=lambda d:np.clip(.0030+.62*(d-.0021),.0026,.0095)
        w=rho*ar[i]/2*m[i]*(.0095/long(T.query(c[i])[0]))**1.45;k=i[r.choice(len(i),int(w.sum()),p=w/w.sum())];N=len(k);b=r.dirichlet([1,1,1],N)[:,:,None];p=(v[f[k]]*b).sum(1);nm=(g[f[k]]*b).sum(1);nm/=np.linalg.norm(nm,axis=1,keepdims=True)
        d0,j=T.query(p);away=p-n[j];away-=nm*(away*nm).sum(1,keepdims=True);away/=np.linalg.norm(away,axis=1,keepdims=True)+1e-9;L=long(d0)*(.74+.52*r.random(N))
        d=nm+r.normal(size=(N,3))*.22+A([0,-.35,-.45])*.55;d/=np.linalg.norm(d,axis=1,keepdims=True);q=np.clip((.0085-d0)/.0060,0,1)[:,None];d=d*(1-.45*q)+(away*.75+nm*.35)*q;d/=np.linalg.norm(d,axis=1,keepdims=True);bend=r.normal(size=(N,3))*.18+A([0,-.22,0])*(1-q)
        # seen from the lens, none may lie across the red line: such a hair is cut shorter, or left out
        t=np.linspace(.15,1,7);gap=.0021+.0010*r.random(N)-.0002;ok=np.ones(N,bool)
        for C in s.near:
            C=A(C,float);Z=n.mean(0)-C;D=np.linalg.norm(Z);Z/=D;X=np.cross([0,1.,0],Z);X/=np.linalg.norm(X);Y=np.cross(Z,X);flat=lambda q:np.stack([(q-C)@X,(q-C)@Y],-1)/((q-C)@Z)[...,None]*D;K=cKDTree(flat(n));dn=(n-C)@Z
            for it in range(9):
                h=p[:,None]+d[:,None]*(L[:,None]*t)[...,None]+bend[:,None]*(L[:,None]*t*t)[...,None];a,j=K.query(flat(h));hit=((a<gap[:,None])&((h-C)@Z<dn[j]+.0015)).any(1)
                if it<8:L=np.where(hit,L*.82,L)
            ok&=~hit
        ok&=L>.0017;p,d,L,bend=p[ok],d[ok],L[ok],bend[ok];N=len(p);sd=np.cross(d,r.normal(size=(N,3)));sd/=np.linalg.norm(sd,axis=1,keepdims=True);warm=r.random(N)[:,None];tip=A([.060,.045,.075])*(1-warm)+A([.24,.12,.095])*warm*.8
        o,ff=_cones(p,d,sd,L,(.00052+.00030*r.random(N))*thin*np.clip(L/.0085,.55,1),bend,np.broadcast_to(A([.016,.012,.018]),(N,3)),tip,.30,15);s._add(o,ff,np.repeat(p,len(o)//N,0));s.fuzz=N
    def _zig(s,smile):
        """the red line on his skin, 140 places"""
        x=np.linspace(-.056,.056,140);zz=np.abs(((x+.056)/.0187)%2-1)*2-1;y=.132+zz*.0098-smile*.0125*(np.cos(x*40)-.2);t=np.linspace(.02,.11,90);z=t[np.abs(_flesh(s.P0,np.stack([np.repeat(x,90),np.repeat(y,90),np.tile(t,140)],1))[0]).reshape(140,90).argmin(1)];return np.stack([x,y,z+.0012],1)
    def _sway(s,a):
        """how far the wind carries each place of a quill (rows: quills): the same at the root and at the tip as for hair, but coming to rest slowly instead of at once, so that no corner is left"""
        g=lambda a:np.maximum(2.2-.35*np.logaddexp(0,(2.2-a/.03)/.35)+.35*np.logaddexp(0,2.2/.35)-2.2,0)**1.6;L=a[:,-8:].mean(1,keepdims=True);return g(a)*np.minimum(L/.03,2.2)**1.6/g(L)
    def _add(s,o,f,root):s.V.append(o);s.F.append(np.asarray(f)+s.b);s.root.append(root);s.b+=len(o)
    def alive(s,P,x,n,m,o):
        """quills rise and fall (P.rise 0 flat .. 1 as born .. 1.6 startled; P.ears (left,right) the same for the two tufts on his head), hair lags behind (P.drag, metres at 3 cm from the skin, in his own space), and he shivers a little"""
        if not hasattr(s,'lab'):   # which quill is which
            k,c=s.quill;q=s.root[k:k+c];nq=len(s.tips);per=c//nq;s.per=per;r=q[::per];s.qr=r;u=s.V[s.tips][:,:3]-r;s.ql=np.linalg.norm(u,axis=1);s.qu=u/s.ql[:,None]
            top=(r[:,1]>.205)&(r[:,2]>-.055);s.ear=[top&(r[:,0]<-.022),top&(r[:,0]>.022)];s.lab=1
            z=s.V[:,:3]-s.root;s.away=np.linalg.norm(z,axis=1).astype(np.float32)
        rt=np.einsum('nij,nj->ni',m,s.root.astype(np.float32))+o
        k,c=s.quill;per=s.per;nq=len(s.qr);rise=getattr(P,'rise',1.);ears=getattr(P,'ears',(1.,1.));w=np.full(nq,float(rise));w[s.ear[0]]*=ears[0];w[s.ear[1]]*=ears[1]
        R0=rt[k:k+c:per];tip=x[s.tips];d=tip-R0;L=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;u=d/L
        lay=np.array([0,-.10,-1.])@P.B.T;lay=lay-u*(u@lay)[:,None]*.0;f=np.clip((1-w)*.75,-.35,.85)[:,None];v=u*(1-np.maximum(f,0))+lay*np.maximum(f,0)
        out=R0-P.body((0,.13,-.01));out/=np.linalg.norm(out,axis=1,keepdims=True)+1e-9;up=out+np.array([0,.45,0]);up/=np.linalg.norm(up,axis=1,keepdims=True);g=np.maximum(-f,0);v=v*(1-g)+up*g;v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-9
        ax=np.cross(u,v);sn=np.linalg.norm(ax,axis=1);cs=(u*v).sum(1);ax/=sn[:,None]+1e-9;K=np.zeros((nq,3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-ax[:,2],ax[:,1],ax[:,2],-ax[:,0],-ax[:,1],ax[:,0]
        Q=np.eye(3)+sn[:,None,None]*K+(1-cs)[:,None,None]*(K@K);z=(x[k:k+c]-rt[k:k+c]).reshape(nq,per,3);sc=np.clip(.80+.20*w+.55*np.maximum(w-1,0),.7,1.35)[:,None,None];x=x.copy();x[k:k+c]=(np.einsum('qij,qpj->qpi',Q,z)*sc).reshape(-1,3)+rt[k:k+c];nn=n[k:k+c].reshape(nq,per,3);n=n.copy();n[k:k+c]=np.einsum('qij,qpj->qpi',Q,nn).reshape(-1,3)
        dr=np.asarray(getattr(P,'drag',(0,0,0)),float)
        if np.abs(dr).max()>1e-5:
            a=s.away;f=np.minimum(a/.03,2.2)**1.6
            if s.near is not None:f[k:k+c]=s._sway(a[k:k+c].reshape(nq,per)).ravel()
            x=x+f[:,None]*dr.astype(np.float32)[None]
        return x.astype(np.float32),n
    def pose(s,P,glow=.05,dew=46,keep=None,lid=None,gaze=None):
        """keep(points in the world) -> which roots are real (True) and which are still blocks"""
        X=s.V[:,:3].astype(np.float64);N=s.V[:,3:6];T=[]
        c0=A([0,.07,0]);S=np.diag([1+(1-P.squash)*.5,P.squash,1+(1-P.squash)*.5]);T.append((P.B@S,P.body(c0)-P.B@S@c0))
        for (p,_,_,_),(q,_,_,_) in zip(limbs(s.P0),limbs(P)):
            for a in(0,1):u=p[a+1]-p[a];v=q[a+1]-q[a];lu=np.linalg.norm(u);lv=np.linalg.norm(v);uh=u/lu;M=_onto(u,v)@(np.eye(3)+(lv/lu-1)*np.outer(uh,uh));T.append((M,q[a]-M@p[a]))
        M=np.stack([t[0] for t in T]).astype(np.float32);O=np.stack([t[1] for t in T]).astype(np.float32);m=(M[s.bi]*s.bw[:,:,None,None]).sum(1);o=(O[s.bi]*s.bw[:,:,None]).sum(1);x=np.einsum('nij,nj->ni',m,X.astype(np.float32))+o;n=np.einsum('nij,nj->ni',m,N);x,n=s.alive(P,x,n,m,o);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;V=s.V.copy();V[:,:3]=x@P.R.T.astype(np.float32)+P.at;V[:,3:6]=n@(P.R.T/P.size).astype(np.float32);F=s.F
        if keep is not None:rt=(np.einsum('nij,nj->ni',m,s.root.astype(np.float32))+o)@P.R.T.astype(np.float32)+P.at;k=keep(rt);F=F[k[F[:,0]]]
        vs,fs,b=[V],[F],len(V)
        def add(o,f):
            nonlocal b;o=o.astype(np.float32).copy();c=P.out(o[:,:3]);o[:,3:6]=o[:,3:6]@(P.R.T/P.size)
            o[:,:3]=c
            if keep is not None and not keep(c[:1]*0+c.mean(0))[0]:return
            vs.append(o);fs.append(np.asarray(f)+b);b+=len(o)
        gz=P.gaze if gaze is None else gaze;op=P.open if lid is None else lid
        for j,E in enumerate(EYE):
            o,f=_ball(P.body(E),ER*.985,_paint(j),.075,16,64,(1,1,1),P.B@rot(gz[0]*.45,-gz[1]*.40));add(o,f)
            # a soft rim where the eye meets the skin
            A_,B_=np.meshgrid(np.linspace(0,2*np.pi,72,endpoint=False),np.linspace(0,2*np.pi,14,endpoint=False),indexing='ij');wob=1+.05*np.sin(A_*3+j);Rr,rr_=.0305,.0040;pr=np.stack([(Rr+rr_*wob*np.cos(B_))*np.cos(A_),(Rr+rr_*wob*np.cos(B_))*np.sin(A_),.0165+rr_*np.sin(B_)],-1).reshape(-1,3);nr_=np.stack([np.cos(B_)*np.cos(A_),np.cos(B_)*np.sin(A_),np.sin(B_)],-1).reshape(-1,3);o=np.zeros((len(pr),12),np.float32);o[:,:3]=pr@P.B.T+P.body(E);o[:,3:6]=nr_@P.B.T;o[:,6:9]=[.034,.022,.029];o[:,9]=.34;o[:,11]=15;i=(np.arange(72)[:,None]*14+np.arange(14)[None]).ravel();i1=(np.arange(72)[:,None]*14+(np.arange(14)[None]+1)%14).ravel();k_=(i+14)%(72*14);k1=(i1+14)%(72*14);add(o,np.concatenate([np.stack([i,k_,i1],1),np.stack([i1,k_,k1],1)]))
            if op<.97 or getattr(s,'lids',0):   # two soft lids
                for up,a in((1,1.37),(-1,.70)):
                    sh=(1-op)*a;t0=np.linspace(-.35,1.,14)*np.pi*.5;ang=np.linspace(-np.pi/2,np.pi/2,26);lim=np.pi*.5-sh*np.pi*.5;th=lim+(np.pi*.62-lim)*np.linspace(0,1,12);A_,B_=np.meshgrid(th,ang,indexing='ij');p=np.stack([np.cos(A_)*0+np.sin(B_),up*np.sin(A_)*np.cos(B_),np.cos(A_)*np.cos(B_)],-1).reshape(-1,3);o=np.zeros((len(p),12),np.float32);o[:,:3]=p@P.B.T*ER*1.045+P.body(E);o[:,3:6]=p@P.B.T;o[:,6:9]=[.030,.019,.026];o[:,9]=.36;o[:,11]=15;w=26;i=np.arange(11*w).reshape(11,w)[:,:-1].ravel();add(o,np.concatenate([np.stack([i,i+1,i+w],1),np.stack([i+1,i+w+1,i+w],1)]))
                    if getattr(s,'lids',0):   # the lids are furry too, with a row of lashes at the edge
                        rg=np.random.default_rng(100+j*2+(up>0));nh,nl=(900,46) if up>0 else (420,0);ta=np.r_[rg.random(nh)*.92,np.full(nl,.004)];tb=np.r_[np.arcsin(np.clip((rg.random(nh)*2-1)*.985,-1,1)),np.linspace(-1.05,1.05,nl)] if nl else np.arcsin((rg.random(nh)*2-1)*.985)
                        Ah=lim+(np.pi*.62-lim)*ta;pt=np.stack([np.sin(tb),up*np.sin(Ah)*np.cos(tb),np.cos(Ah)*np.cos(tb)],-1);dA=np.stack([0*tb,up*np.cos(Ah)*np.cos(tb),-np.sin(Ah)*np.cos(tb)],-1);dA/=np.linalg.norm(dA,axis=1,keepdims=True)+1e-9
                        la=np.r_[np.zeros(nh,bool),np.ones(nl,bool)];dh=np.where(la[:,None],pt*1.0-dA*.75,pt*.50-dA*.62)+rg.normal(size=pt.shape)*.16;dh/=np.linalg.norm(dh,axis=1,keepdims=True);Lh=np.where(la,.0085+.003*rg.random(nh+nl),.0052+.0036*rg.random(nh+nl));rh=np.where(la,.00046,.00036+.00016*rg.random(nh+nl));sh_=np.cross(dh,rg.normal(size=pt.shape));sh_/=np.linalg.norm(sh_,axis=1,keepdims=True);wm=rg.random(nh+nl)[:,None];ct=(A([.070,.052,.085])*(1-wm)+A([.22,.12,.10])*wm*.8)*np.where(la,.25,1.)[:,None]
                        o2,f2=_cones((pt*ER*1.043)@P.B.T+P.body(E),dh@P.B.T,sh_@P.B.T,Lh,rh,(-dA*np.where(la,-.55,.10)[:,None])@P.B.T,np.broadcast_to(A([.018,.013,.020]),(nh+nl,3)),ct,.30,15,3,4);add(o2,f2)
        # the zigzag
        x_=np.linspace(-.056,.056,140);zz=np.abs(((x_+.056)/.0187)%2-1)*2-1;y=.132+zz*.0098-P.smile*(.0125 if P.smile>0 else .0085)*(np.cos(x_*40)-.2);key=round(P.smile,1)
        if key not in s.mz:
            t=np.linspace(.02,.11,90);Q=np.stack([np.repeat(x_,90),np.repeat(y,90),np.tile(t,140)],1);s.mz[key]=t[np.abs(_flesh(s.P0,Q)[0]).reshape(140,90).argmin(1)]
        c=P.body(np.stack([x_,y,s.mz[key]+.0012],1));tg=np.gradient(c,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);u=np.cross(tg,A([0,0,1.])@P.B.T);u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(tg,u);an=np.arange(8)/8*2*np.pi;rr=.0021*np.clip(np.minimum(x_+.058,.058-x_)*120,.2,1);o=np.zeros((1120,12),np.float32);o[:,:3]=np.stack([c+u*(np.cos(q_)*rr)[:,None]+w*(np.sin(q_)*rr)[:,None] for q_ in an],1).reshape(-1,3);o[:,3:6]=np.stack([u*np.cos(q_)+w*np.sin(q_) for q_ in an],1).reshape(-1,3);o[:,6:9]=[.42,.022,.020];o[:,9]=.16;o[:,10]=glow;o[:,11]=15;i=np.arange(139)[:,None]*8+np.arange(8)[None];i2=np.arange(139)[:,None]*8+(np.arange(8)[None]+1)%8;add(o,np.concatenate([np.stack([i.ravel(),i2.ravel(),i.ravel()+8],1),np.stack([i2.ravel(),i2.ravel()+8,i.ravel()+8],1)]))
        r=np.random.default_rng(s.seed)
        if dew:
            tp=x[s.tips]
            for j in r.choice(len(tp),min(dew,len(tp)),False):o,f=_ball(tp[j]-A([0,.0012,0]),.0018+.0020*r.random(),A([.9,.95,1.]),.05,4,12);add(o,f)
        return np.concatenate(vs),np.concatenate(fs).astype(np.uint32)
def _paint(j):
    def paint(u):
        th=np.arctan2(np.hypot(u[:,0],u[:,1]),u[:,2]);an=np.arctan2(u[:,1],u[:,0]);fb=.5+.5*np.sin(an*47+3*np.sin(an*13))*np.sin(an*29+1.7);c=np.repeat(A([[.80,.74,.70]]),len(u),0);v_=np.clip(np.sin(an*17+5*np.sin(th*9)+j)*8-7,0,1)*np.clip((th-.75)*2,0,1);c=c*(1-v_[:,None]*A([0.1,.6,.6]));ir=np.clip((.80-th)/.03,0,1)[:,None];ci=A([.55,.020,.015])*(.55+.9*fb[:,None])+A([.35,.14,.02])*np.clip(1-np.abs(th-.46)/.07,0,1)[:,None];c=c*(1-ir)+ci*ir;rim=np.clip(1-np.abs(th-.80)/.05,0,1)[:,None];c=c*(1-.75*rim);pu=np.clip((.36-th)/.025,0,1)[:,None];return c*(1-pu)+A([.006,.004,.005])*pu
    return paint
