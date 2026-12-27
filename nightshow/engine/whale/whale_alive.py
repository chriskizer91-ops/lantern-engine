"""what the whale becomes: a body woven from threads of light round its own bones, a heart, an eye, and flukes that were never bone at all"""
from whale import *
TAU=math.tau
g1=lambda v,s:__import__('scipy.ndimage',fromlist=['x']).gaussian_filter1d(v,s,axis=0,mode='nearest')
# the outline, from the tip of the nose (negative) to the root of the tail.   s, half width, top, widest level, bottom
OUT=np.array([(-4.86,.02,-.50,-.62,-.70),(-4.70,.20,-.22,-.60,-.98),(-4.3,.47,.12,-.56,-1.10),(-3.6,.90,.52,-.50,-1.22),(-2.8,1.26,.80,-.46,-1.36),(-2.0,1.52,.92,-.46,-1.50),(-1.2,1.66,.90,-.48,-1.68),(-.4,1.70,.84,-.56,-1.94),(.8,1.76,.80,-.70,-2.34),(2.2,1.88,.94,-.76,-2.62),(4.0,1.86,1.06,-.62,-2.50),(6.0,1.56,1.05,-.38,-1.82),(8.0,1.06,.97,-.16,-1.12),(9.4,.68,.82,-.06,-.78),(10.8,.38,.56,0.,-.55),(12.0,.22,.33,0.,-.36),(12.8,.165,.20,0.,-.21),(13.35,.11,.115,0.,-.12),(13.62,.07,.07,0.,-.07),(13.80,.012,.012,0.,-.012)])
def outline(s):
    from scipy.interpolate import PchipInterpolator as Pc
    return Pc(OUT[:,0],OUT[:,1:])(np.clip(s,OUT[0,0],OUT[-1,0]))
def frames(J,c,s):
    """places and directions along nose-to-tail, head and back joined smoothly.  s: rising array"""
    RS,ps=J['skull'];P=np.zeros((len(s),3));R=np.zeros((len(s),3,3))
    h=s<-.05;P[h]=ps+np.outer(-s[h]-.0,RS[:,0]);R[h]=RS;t=np.clip(s[~h],0,None);
    for k in range(3):P[~h,k]=np.interp(t,c.L,c.C[:,k])-np.clip(t-c.L[-1],0,None)*c.F[-1][k,0]
    for i in range(3):
        for j in range(3):R[~h,i,j]=np.interp(t,c.L,c.F[:,i,j])
    g=np.linspace(s[0],s[-1],400);u=lambda A:np.stack([np.interp(s,g,g1(np.stack([np.interp(g,s,A[:,k]) for k in range(A.shape[1])],1),.42/(g[1]-g[0]))[:,k]) for k in range(A.shape[1])],1);P=u(P);R=u(R.reshape(len(s),9)).reshape(-1,3,3);x=unit(R[:,:,0]);y=R[:,:,1];y=unit(y-x*(y*x).sum(1,keepdims=True));return P,np.stack([x,y,np.cross(x,y)],2)
_X=[1.05,1.35,1.8,2.3,2.8,3.3,3.75,4.1,4.32,4.45];_Y=np.array([.52,.50,.455,.395,.335,.265,.195,.130,.080,.040]);_A=np.array([.40,.42,.40,.355,.30,.235,.170,.110,.070,.030]);_D=np.array([.13,.13,.135,.13,.115,.10,.08,.05,.03,.01])
def lips(s,gape=0.):
    """the edge of the upper lip and of the lower one, seen from the front, along the head; they meet behind the eye.  (yu,zu,yl,zl)"""
    x=-s;o=outline(s).T;w,top,mid,bot=o;Jc=jaw_curve(120);yu=np.interp(x,_X,_Y+_A)+.10;zu=np.array([arch(min(q,4.5)) for q in x])-np.interp(x,_X,_D+_A*.42)-.02;yl=np.interp(x,Jc[:,0],Jc[:,1])+.20;zl=np.interp(x,Jc[:,0],Jc[:,2])+.13-math.sin(math.radians(gape))*x
    tip=np.clip((x-4.35)/.45,0,1);yu=yu*(1-tip**2.6)+.035;zu=zu-tip*.03;yl=yl*np.sqrt(np.clip(1-np.clip((x-4.2)/.66,0,1)**2,0,1))+.02;zl=zl-.02*tip
    k=np.clip((x-1.30)/1.0,0,1);k=k*k*(3-2*k);h=np.clip((x-.6)/1.,0,1);h=h*h*(3-2*h);yc=w;zc=mid+.10*h;return yc*(1-k)+yu*k,zc*(1-k)+zu*k,yc*(1-k)+yl*k,zc*(1-k)+zl*k
def skin(P,R,s,th,gape=0.,b=0.):
    """points on the body.  s: (n,), th: (m,n) angle round it, 0 along the back, the lips at the middle.  gives (m,n,3)"""
    w,top,mid,bot=outline(s).T;yu,zu,yl,zl=lips(s,gape);x=-s;top=np.array([arch(min(max(q,0),4.5)) for q in x])+.12+.05*np.exp(-((x-1.1)/.5)**2)-np.clip(x-4.45,0,1)*.35+.035*np.clip((x-3.9)/.4,0,1);j=np.clip((x-.35)/1.1,0,1);j=j*j*(3-2*j);top=outline(s).T[1]*(1-j)+top*j;tp=np.clip((x-4.44)/.42,0,1);top=zu+(top-zu)*np.sqrt(np.clip(1-tp*tp,0,1))+.0;bot=np.minimum(bot,zl-.30*np.clip((x-.2)/1.5,0,1)*np.clip((4.95-x)/.7,.10,1)-.16*np.clip((3.6-x)/2,0,1)*np.clip(x/1.,0,1))
    c,q=np.abs(np.cos(th)),np.abs(np.sin(th));up=np.cos(th)>0;sg=np.sign(np.sin(th)+1e-9);narrow=1-.42*np.clip((x-.9)/1.6,0,1)*c**1.6
    y=np.where(up,yu*q**.95*narrow,yl*q**.72);z=np.where(up,zu+(top-zu)*c**1.02,zl+(bot-zl)*c);y=y*sg
    under=np.where(up,0,c)**.8*np.clip((7.0-s)/2.5,0,1)*np.clip((s+4.7)/.8,0,1);pl=np.cos(th*30.)*.030*under;y=y*(1+pl/np.maximum(w,.2)*.6);z=z-pl*c
    f=np.exp(-((s-7.35)/.34)**2)*.24+np.exp(-((s-7.0)/.9)**2)*.09+np.exp(-((s-7.62)/.16)**2)*.16;z=z+f*np.exp(-(np.where(up,np.abs(np.sin(th)),9)/.16)**2)
    if b:g=b*np.exp(-((s-2.6)/2.9)**2);y=y*(1+.045*g);z=z-np.where(up,0,c)*.13*g
    return P[None]+y[...,None]*R[None,:,:,1]+z[...,None]*R[None,:,:,2]
def wing(cv,sgn,J,n=70,m=26,span=(-.05,5.15)):
    """a flipper: long, thin, knobbed along its front edge.  (m,n,3) lines running from shoulder to tip"""
    t=np.linspace(*span,n);k=t/span[1];lead=np.interp(k,[0,.12,.35,.6,.85,.96,1.],[.34,.46,.52,.47,.18,-.16,-.505])+.075*np.maximum(0,np.sin(k*TAU*4.6+.6))**1.3*(k>.14)*(k<.97);tail=np.interp(k,[0,.12,.35,.6,.85,.96,1.],[-.60,-.60,-.62,-.68,-.70,-.62,-.515]);lead=lead-.0;thk=np.interp(k,[0,.2,.38,.6,1.],[.34,.25,.20,.12,.015])
    e=np.zeros((n,3));F=np.zeros((n,3,3))
    for i,q in enumerate(t):e[i],F[i]=cv.at(q)
    p,Rv=J['v'][NC+2];out=-F[:,:,0];fr=F[:,:,1];fr=fr*np.sign(fr[2]@Rv[:,0]);up=np.cross(out,fr);a=np.linspace(0,TAU,m,endpoint=False);c,q=np.cos(a)[:,None],np.sin(a)[:,None];mid=(lead+tail)/2;hw=(lead-tail)/2;C=mid+hw*c;prof=np.sqrt(np.clip(1-c*c,0,1))*np.sign(q)*(.72+.28*c);return e[None]+C[...,None]*fr[None]+(prof*thk)[...,None]*up[None],C,k
def flukes(c,flex=0.,lift=0.,pitch=0.,n=90,m=120,span=2.75):
    """the tail: two great leaves of thread.  no whale has a bone in them; what runs through them is sinew, outward from the root, like the barbs of a feather.
       (4m, n, 3): right top, right under, left top, left under.  the first and last line of each are its edges"""
    from scipy.interpolate import PchipInterpolator as Pc
    p,F=c.at(13.22);F=F@rot('y',pitch);x,y,z=F[:,0],F[:,1],F[:,2];k=[0,.10,.30,.50,.70,.88,1.];le=Pc(k,[.72,.36,-.04,-.47,-1.00,-1.55,-2.02]);tr=Pc(k,[-.52,-.93,-1.24,-1.38,-1.52,-1.77,-2.04]);u=np.linspace(0,1,n);r=u**.92;a=np.linspace(0,1,m)**.96;L=[]
    A=a[:,None]+.05*np.sin(a[:,None]*9+r[None]*3)*a[:,None]*(1-a[:,None])*4*.5;lx=le(r)[None]*(1-A)+tr(r)[None]*A;lx=lx+(.022*np.sin(r*47)+.015*np.sin(r*83+1))[None]*np.clip((A-.75)*4,0,1)*np.clip(r*5,0,1)*(1-r)
    ey=span*(r+.035*np.sin(r*math.pi))[None]*np.ones_like(lx);Z=lift*r+flex*r**2*1.3+.06*np.sin(r*4.2);th=.150*(np.sqrt(np.clip(A,0,1))*(1-A)*2.4)*(1-r)[None]**1.1*(1-.3*r)[None]
    # at the root the threads leave the round tail and flatten into the leaf
    q=np.clip(1-r/.13,0,1)[None]**1.6;lx=lx*(1-q)+(.85-1.25*a[:,None])*q;ey=ey+.05*q
    for g in(1,-1):
        for side in(1,-1):t=th*(1-q)+.13*np.sin(np.clip(a[:,None],0,1)*math.pi)*q;L.append(p+lx[...,None]*x+g*ey[...,None]*y+(Z[None]+side*t+lift*0)[...,None]*z)
    return np.concatenate(L)
def normals(X):
    """directions of a sheet of lines"""
    a=np.gradient(X,axis=1);b=np.roll(X,-1,0)-np.roll(X,1,0);return unit(np.cross(a,b))
EYE_S,EYE_T=-1.04,math.pi/2-.215
def part(th,s):
    """threads go round the eye, each one keeping to its own side"""
    i=int(np.argmin(np.abs(s-EYE_S)))
    for g in(1,-1):u=th-g*EYE_T;q=(s[None]-EYE_S)/.30;side=np.sign(u[:,i:i+1]+1e-9);near=np.exp(-(u[:,i:i+1]/.16)**2);th=th+side*near*.115*np.exp(-q**2-(np.abs(q)**3)*.3)
    return th
ALIVE=dict(spine=[(0,0,0),(-.9,.0,.10),(-2.2,.0,.20),(-4.0,.02,.20),(-5.8,.10,-.05),(-7.6,.28,-.55),(-9.2,.55,-1.10),(-10.8,.92,-1.42),(-12.1,1.30,-1.32),(-12.9,1.55,-1.02)],head=(6.,-3.,-4.),gape=7.,fan=0.,
    arm=[[(0,0,0),(-.10,.70,-.22),(-.40,1.65,-.34),(-1.0,2.75,-.12),(-1.75,3.75,.42),(-2.6,4.55,1.10)],[(0,0,0),(-.12,.70,-.30),(-.50,1.62,-.62),(-1.2,2.65,-.70),(-2.05,3.60,-.42),(-3.0,4.35,.08)]])
def s_(w,sv):g=np.linspace(sv[0],sv[-1],170);return np.stack([np.interp(sv,g,q) for q in g1(np.stack([np.interp(g,sv,q) for q in w],1),6).T])
class Alive:
    """the body as threads.  .L: list of (points m n 3, directions, kind, along).  .move(pose) keeps every thread and moves it"""
    def __init__(s,P=ALIVE,n=170,m=1500,seed=3,wm=130,fm=120):
        r=np.random.default_rng(seed);sv=np.unique(np.r_[np.linspace(OUT[0,0],13.80,n),np.linspace(EYE_S-.75,EYE_S+.75,70),np.linspace(6.3,8.2,34)]);n=len(sv);s.sv=sv;s.wm=wm;s.fm=fm
        # threads run nose to tail, drifting a little round the body, closer together underneath in the grooves
        t=np.concatenate([r.uniform(-math.pi,math.pi,m),np.arange(-15,16)*TAU/30+math.pi]);t=(t+math.pi)%TAU-math.pi;m=len(t);wob=np.stack([np.interp(sv,np.linspace(-4.9,13.80,9),r.normal(size=9)) for _ in range(m)])*.075;wob[-31:]*=.05;th=part(t[:,None]+s_(wob,sv),sv);ht=np.pi/2
        # and never cross the mouth
        i=int(np.argmin(np.abs(sv+1.3)));low=np.abs(th[:,i:i+1])>ht;q=np.clip((sv[None]+1.25)/.8,0,1);q=q*q*.7;A=np.abs(th);A=np.where(low,np.maximum(A,ht+.012-q),np.minimum(A,ht-.012+q));s.th=A*np.where(th<0,-1.,1.);s.al=np.broadcast_to(sv,(m,n));s.move(P)
    def move(s,P):
        s.pose=P;s.O,s.J=place(P);s.c=P.get('curve') or Curve(P['spine'],roll=P.get('roll',0.));s.g=P['gape'];s.b=P.get('breath',0.);s.open=P.get('eye',1.);sv=s.sv;s.P,s.R=frames(s.J,s.c,sv);K=lambda e:skin(s.P,s.R,sv,s.th+e,s.g,s.b);X=K(0.);d=K(.004)-K(-.004);s.L=[(X,-unit(np.cross(np.gradient(X,sv,axis=1),d)),'body',s.al)]
        for cv,sg in s.J['arm']:Y,C,k=wing(cv,sg,s.J,m=s.wm);N=normals(Y);cen=Y.mean(0,keepdims=True);N=N*np.sign(((Y-cen)*N).sum(2,keepdims=True)+1e-9);s.L.append((Y,N,'wing',np.broadcast_to(k*5,Y.shape[:2])))
        F=flukes(s.c,P.get('flex',.35),P.get('lift',.10),P.get('pitch',0.),m=s.fm);q=len(F)//4;N=[];pz=s.c.at(13.22)[1][:,2]
        for i in range(4):Y=F[i*q:(i+1)*q];M=unit(np.cross(np.gradient(Y,axis=1),np.gradient(Y,axis=0)));N.append(M*np.sign((M@pz).mean())*(1 if i%2==0 else -1))
        s.L.append((F,np.concatenate(N),'fluke',13+np.broadcast_to(np.linspace(0,3,F.shape[1]),F.shape[:2])))
        s.eye=[];q=np.array([EYE_S-.02,EYE_S,EYE_S+.02]);j=np.searchsorted(sv,EYE_S);P3=np.stack([np.interp(q,sv,s.P[:,k]) for k in range(3)],1);R3=np.repeat(s.R[j:j+1],3,0);s.eyeR=R3[0]
        for g in(1,-1):Z=skin(P3,R3,q,np.array([[g*(EYE_T-.02)]*3,[g*EYE_T]*3,[g*(EYE_T+.02)]*3]),s.g,s.b);f=unit(np.cross(Z[1,2]-Z[1,0],Z[2,1]-Z[0,1]));f=f*np.sign(f@R3[0][:,1]*g);f=unit(f+.16*R3[0][:,0]+.03*R3[0][:,2]);s.eye.append((Z[1,1]-f*.060,f,g))
        p,R=s.J['v'][NC+4];s.heartat=(p+R@np.array([.05,0,-1.42]),R)
    def knobs(s):
        K=[];i=lambda q:int(np.argmin(abs(s.sv-q)))
        for q,t in [(-4.45,0),(-4.05,0),(-3.6,0),(-3.1,0),(-2.6,0)]+[(-4.4+.42*k,g*(.78+.05*k)) for k in range(6) for g in(1,-1)]+[(-4.45+.46*k,g*(1.95+.05*(k%2))) for k in range(6) for g in(1,-1)]:
            j=i(q);K.append(skin(s.P[j:j+1],s.R[j:j+1],s.sv[j:j+1],np.array([[t]]),s.g,s.b)[0,0])
        for (Y,N,k,_) in s.L:
            if k=='wing':K+=[Y[0,j] for j in range(12,68,6)]
        return np.array(K)
    def eyeframe(s,i):
        p,f,g=s.eye[i];z=s.eyeR[:,2]-f*(f@s.eyeR[:,2]);z=unit(z);return p,np.stack([f,np.cross(z,f),z],1)
    def lids(s,i,open_=None,n=13,q=60):
        """the folds round the eye: fine curved lines, tighter near the ball"""
        p,F=s.eyeframe(i);L=[];t=np.linspace(-1,1,q);open_=s.open if open_ is None else open_
        for k in range(n):
            e=k/(n-1);w=.112+.150*e**1.25;h=.054*(open_*(1-e)+e)+.105*e**1.2
            for up in(1,-1):y=w*t;z=up*h*(1-np.abs(t)**2.1)*(1. if up>0 else .82)+.012*t*F[0,0]*0;x=np.sqrt(np.clip(.106**2-np.clip(np.hypot(y,z),0,.104)**2,0,1))*(1-e)**2+.035*(1-e)+.052-.058*e;L.append(p+x[:,None]*F[:,0]+y[:,None]*F[:,1]+z[:,None]*F[:,2])
        return np.array(L),np.repeat(np.linspace(0,1,n),2)
    def mouth(s):
        """four bright lines: upper and lower lip, both sides"""
        q=np.linspace(-4.84,-.55,150);P=np.stack([np.interp(q,s.sv,s.P[:,k]) for k in range(3)],1);R=np.stack([[np.interp(q,s.sv,s.R[:,a,b]) for b in range(3)] for a in range(3)]).transpose(2,0,1);return skin(P,R,q,np.array([[g*(math.pi/2+e)] for g in(1,-1) for e in(-.004,.004)])*np.ones((1,150)),s.g,s.b)
def shade(X,N,cam,moon=(.10,.16,1.),warm=None,cool=(.50,.80,1.),rim=(.42,.78,1.),k_moon=1.,k_rim=1.,k_warm=1.,far=.16,seed=0,broken=.55):
    """how a thread takes the light: the moon from above, the strings from inside, and the edge where the body turns away.  like the lines of an engraving"""
    v=unit(cam[:3]-X);f=(N*v).sum(2);m,n=X.shape[:2];r=np.random.default_rng(seed);own=np.exp(r.normal(size=(m,1))*.75-.28);t=np.linspace(0,1,n)[None];br=np.clip(.5+.9*np.sin(t*r.uniform(6,26,(m,1))+r.uniform(0,TAU,(m,1)))*np.sin(t*r.uniform(3,15,(m,1))+r.uniform(0,TAU,(m,1))),0,1);br=(1-broken)+broken*1.7*br
    d=np.clip((N*unit(np.array(moon))).sum(2),0,1)**1.25*k_moon;e=(1-np.abs(f))**3.2*k_rim;C=d[...,None]*np.array(cool)+e[...,None]*np.array(rim)
    if isinstance(warm,np.ndarray):C=C+warm*k_warm
    elif warm is not None:
        W=np.zeros(X.shape)
        for p,c in warm:q=X-p;D=(q*q).sum(2)+.35;g=np.clip((q*N).sum(2)/np.sqrt(D),0,1)+.12;W+=(g/D**1.35)[...,None]*c
        C=C+W*k_warm
    return C*(own*br*np.where(f<0,far,1.))[...,None]
def reach(X,N,P):
    """how much of the light at each place P falls on each point: worked out once, then only colours change"""
    G=np.zeros((len(P),*X.shape[:2]),np.float32)
    for k,p in enumerate(P):q=X-p;D=(q*q).sum(2)+.35;G[k]=(np.clip((q*N).sum(2)/np.sqrt(D),0,1)+.12)/D**1.35
    return G
def lines(X,C,rad=.0022):
    """points (m n 3) and their colours, as painted lines"""
    C=C.astype(np.float32);q=np.zeros((X.shape[0],X.shape[1]-1,16),np.float32);q[...,0:3]=X[:,:-1];q[...,3:6]=X[:,1:];q[...,6:9]=C[:,:-1];q[...,9:12]=C[:,1:];q[...,12]=rad;q=q.reshape(-1,16);return q[np.maximum(q[:,6:9].max(1),q[:,9:12].max(1))>1.5e-3]
def segments(X,N,cam,col,lv,base=.10,rim=1.,pw=2.6,back=.30,rad=.0035):
    """threads to painted lines: bright where the body turns away from the eye, faint on the far side.  lv: brightness for every point, col: colour (…,3)"""
    v=unit(cam[:3]-X);f=(N*v).sum(2);b=(base+rim*(1-np.abs(f))**pw)*np.where(f<0,back,1.)*lv;C=(b[...,None]*col).astype(np.float32);q=np.zeros((X.shape[0],X.shape[1]-1,16),np.float32);q[...,0:3]=X[:,:-1];q[...,3:6]=X[:,1:];q[...,6:9]=C[:,:-1];q[...,9:12]=C[:,1:];q[...,12]=rad;q=q.reshape(-1,16);return q[np.maximum(q[:,6:9].max(1),q[:,9:12].max(1))>1e-3]
# ═════ the heart.  a whale's is as big as a small car, broad and flat, with two tips
def heart(h=.0075):
    c=Clay(seed=9,lump=.012,lumpf=3.,stri=.0045,strif=26,stril=2.,pit=0,chip=0,crack=0);R=lambda a:[(math.cos(a),0,-math.sin(a)),(0,1,0),(math.sin(a),0,math.cos(a))]
    # two chambers that twist round each other to two separate tips
    c.tube([(.02,.17,.30),(.03,.24,.10),(.02,.23,-.15),(-.02,.13,-.40),(-.05,.05,-.545)],[.25,.31,.28,.17,.06],[.26,.30,.265,.17,.06],up=(1,0,0),k=.05,cap=.05,m=40)
    c.tube([(.05,-.20,.28),(.07,-.27,.08),(.06,-.23,-.14),(.0,-.115,-.34),(-.04,-.075,-.46)],[.24,.28,.24,.145,.05],[.24,.265,.23,.145,.05],up=(1,0,0),k=.045,cap=.05,m=40)
    # the two ears above them
    c.tube([(-.05,.24,.42),(-.02,.40,.42),(.06,.50,.33),(.12,.50,.20)],[.17,.17,.12,.05],[.17,.15,.10,.04],k=.05,cap=.05);c.tube([(-.05,-.24,.40),(-.01,-.42,.40),(.07,-.52,.30),(.13,-.50,.17)],[.18,.18,.13,.05],[.17,.15,.10,.04],k=.05,cap=.05)
    # the great arch, with its three branches, and the lung vessel crossing in front
    A=[(.03,.02,.32),(.06,-.02,.55),(.05,-.01,.78),(-.05,.03,.95),(-.22,.07,.99),(-.38,.09,.86),(-.44,.10,.62),(-.45,.10,.30)];c.tube(A,[.135,.13,.125,.12,.115,.105,.095,.085],k=.05,up=(0,1,0),m=44)
    for x,y,dx,dy in((.0,-.02,.05,-.16),(-.10,.04,.0,.02),(-.22,.07,-.05,.17)):z=.98;c.tube([(x,y,z),(x+dx*.5,y+dy*.45,z+.17),(x+dx,y+dy,z+.36)],[.052,.045,.036],k=.04,up=(0,1,0),m=16)
    c.tube([(.13,-.10,.30),(.17,-.04,.50),(.12,.07,.68),(-.02,.16,.74)],[.115,.11,.10,.085],k=.04,up=(0,1,0),m=24);c.tube([(-.02,.16,.74),(-.13,.34,.74),(-.18,.52,.68)],[.075,.060,.04],k=.05,m=16);c.tube([(-.02,.14,.73),(-.18,-.10,.72),(-.22,-.36,.66)],[.075,.060,.04],k=.05,m=16)
    c.tube([(-.10,-.30,.44),(-.13,-.30,.72),(-.14,-.28,.98)],[.10,.095,.09],k=.05,up=(0,1,0),m=18)
    # vessels lying on it like rivers seen from the air
    r=np.random.default_rng(6)
    def onto(p):   # push a point out to the surface of the two chambers
        z=p[2];cy=.0;a=math.atan2(p[1]-cy,p[0]);w=np.interp(z,[-.54,-.40,-.15,.10,.32],[.10,.235,.42,.50,.40]);d=np.interp(z,[-.54,-.40,-.15,.10,.32],[.07,.17,.275,.31,.27]);return np.array([math.cos(a)*d*1.0+.03,math.sin(a)*w,z])
    def river(a,z,w,n,dep=0):
        P=[onto((math.cos(a),math.sin(a),z))]
        for k in range(n):
            a+=r.normal()*.20+(.07 if dep==0 else .16*np.sign(r.normal()));z-=.062;
            if z<-.47:break
            P.append(onto((math.cos(a),math.sin(a),z)))
            if dep<2 and r.random()<.55 and k>0:river(a+r.choice([-1,1])*.22,z,w*.62,int(n*.6),dep+1)
        if len(P)>2:c.tube(P,np.linspace(w,w*.35,len(P)),k=.018,up=(1,0,0),skin=.2,m=max(3*len(P),14))
    for a in(.10,1.2,2.2,3.2,4.1,5.2):river(a,.27,.019,12)
    c.tube([onto((math.cos(a),math.sin(a),.27)) for a in np.linspace(0,TAU,26)],.020,k=.03,m=60)
    return c.mesh(h)
def heart_wound(n=190,q=260):
    """the heart, wound from threads: muscle really is laid like this, in long bands that twist one way outside and the other way underneath.
       gives [(points, directions, there, layer)] in heart space; kept once made"""
    from deep import wrap
    f=f'{BUILD}/heart_threads.npz'
    if os.path.exists(f):z=np.load(f);return [(z[f'x{k}'],z[f'n{k}'],z[f'g{k}'],k) for k in range(3)]
    m=heart();L=[]
    for k,(m_,tw,z0,z1) in enumerate(((n,2.3,.40,-.60),(n*2//3,-1.7,.40,-.60),(n*2//3,.9,1.36,.30))):
        r=np.random.default_rng(k);a=np.sort(r.uniform(0,TAU,m_))[:,None];u=np.linspace(0,1,q)[None];z=np.broadcast_to(z0+(z1-z0)*u,(m_,q));t=a+tw*(u+.10*np.sin(u*5+a*2));d=np.stack([np.cos(t),np.sin(t),np.zeros_like(t)],2);c=np.stack([np.full_like(t,.02 if k<2 else -.10),np.zeros_like(t),z],2)
        if k<2:e=np.clip((z+.30)/-.30,0,1);d[...,2]=-e*1.6;c=c+np.array([-.03,0,.12])*e[...,None]     # come in from underneath near the tips
        d=unit(d);X,N,g=wrap(m,c+d*2.,-d);L.append((X,N,g))
    np.savez(f,**{f'{c}{k}':v for k,q_ in enumerate(L) for c,v in zip('xng',q_)});return [(*q_,k) for k,q_ in enumerate(L)]
def heart_lines(cam,R=np.eye(3),t=(0,0,0),beat=0.,glow=1.,seed=5):
    """beat 0..1: it squeezes and wrings itself, and the light runs down it"""
    out=[];r=np.random.default_rng(seed)
    for X,N,g,k in heart_wound():
        z=X[...,2];sq=1-.085*beat*np.clip(1-np.abs(z+.12)/.55,0,1);a=.16*beat*np.clip(.3-z,0,1);c,s=np.cos(a),np.sin(a);Y=np.stack([(X[...,0]*c-X[...,1]*s)*sq,(X[...,0]*s+X[...,1]*c)*sq,z*(1-.03*beat)],2)@np.asarray(R).T+np.asarray(t);M=N@unit(np.asarray(R)).T if False else N@(np.asarray(R)/np.linalg.norm(np.asarray(R)[:,0])).T
        m,n=z.shape;v=unit(cam[:3]-Y);f=(M*v).sum(2);own=np.exp(r.normal(size=(m,1))*.8-.3);u=np.linspace(0,1,n)[None];br=np.clip(.45+.9*np.sin(u*r.uniform(8,30,(m,1))+r.uniform(0,TAU,(m,1))),0,1);wave=1+2.2*beat*np.exp(-((u-(1-beat)*1.2)/.18)**2)
        b=np.where(f>0,.16+.95*(1-f)**2.0,.10+.16*(1+f))*own*(.35+.65*br)*wave*(1.,.45,.85)[k];hot=np.clip(.5+z*.35+.25*(1-np.abs(f)),0,1)[...,None];C=((1-hot)*np.array([1.,.13,.075])+hot*np.array([1.,.50,.20]))*b[...,None]*glow
        dY=np.linalg.norm(np.diff(Y,axis=1),axis=2);ok=g[:,1:]&g[:,:-1]&(dY<.045);q=lines_(Y,C,.0016);out.append(q[ok.reshape(-1)])
    return np.concatenate(out)
def lines_(X,C,rad):
    C=C.astype(np.float32);q=np.zeros((X.shape[0],X.shape[1]-1,16),np.float32);q[...,0:3]=X[:,:-1];q[...,3:6]=X[:,1:];q[...,6:9]=C[:,:-1];q[...,9:12]=C[:,1:];q[...,12]=rad;return q.reshape(-1,16)
def eyeball(r=.092,n=200):
    """a sphere, looking along x"""
    a=np.linspace(0,math.pi,n);b=np.linspace(0,TAU,2*n+1);A,B=np.meshgrid(a,b,indexing='ij');X=np.stack([np.cos(A),np.sin(A)*np.cos(B),np.sin(A)*np.sin(B)],2);bul=1+.10*np.clip((X[...,0]-.74)/.26,0,1)**1.0;V=np.zeros((X.shape[0]*X.shape[1],12),np.float32);V[:,:3]=(X*bul[...,None]).reshape(-1,3)*r;V[:,3:6]=X.reshape(-1,3);V[:,6]=1;V[:,7]=.5;i=np.arange(len(V)).reshape(X.shape[:2]);a,b,c,d=i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1];return Mesh(V,np.concatenate([np.stack([a,c,b],2).reshape(-1,3),np.stack([a,d,c],2).reshape(-1,3)]).astype(np.uint32))
