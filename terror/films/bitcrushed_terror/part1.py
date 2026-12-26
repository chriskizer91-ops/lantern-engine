"""the first part, as he saw it in the first look: the flower, the Hollow, the eyes, the bite, the stutter, the one block, the roar, the broken flower."""
from kit import *;from kit import _dice
class Bloom(Shot):
    """the flower, so close you could smell it. each note lights one trumpet. then, for half a second, it is made of blocks"""
    name='bloom';a,b=0.,2.55;HIT=1.92
    def setup(s):
        P=s.w.P;i=[o for o in s.w.J['objs'] if o['id']==10][0];v=np.fromfile(f'{DATA}/m10.3p',np.float32).reshape(-1,3)+VINE;v=v[np.linalg.norm(v-BLOOM,axis=1)<.17];rng=np.random.default_rng(2);c=v[rng.choice(len(v),5,False)]
        for _ in range(30):k=np.linalg.norm(v[:,None]-c[None],axis=2).argmin(1);c=np.stack([v[k==j].mean(0) if (k==j).any() else c[j] for j in range(5)])
        s.t=c[np.argsort(c[:,0])];o=[o for o in s.w.J['objs'] if o['id']==13][0];s.up=np.array(o['mw']).reshape(4,4).T[:3,2]
    def step(s,T):return T if T<s.HIT else s.HIT+math.floor((T-s.HIT)*12)/12
    def draw(s,T):
        w=s.w;s.quiet();k=ss(-1.,3.2,T);L=[]
        for t,q,n in NOTES:
            if t<=T<t+.5 and T<s.HIT:L.append((tuple(s.t[(n*3+int(t*7))%5]+[0,.004,.012]),.006,tuple(np.array([.055,.030,.010])*min(q*5,1.3)*math.exp(-(T-t)/.16)),.0))
        w.lamps(L[-8:]);A=np.array([-.736,-.527,-.345]);at=np.array([-1.719,1.302,.985]);fl=.42+.30*math.sin(T*2.6)+(.35*math.sin(T*38) if 1.2<T<1.5 else 0)
        if T<s.HIT:w.thing(1,*w.moth.real(at,A,s.up,fl))
        else:w.loose(w.moth.blocks(at,A,s.up,.55,u=UNIT if T<s.HIT+.24 else UNIT*2))
        if T>=s.HIT:u=T-s.HIT;w.crush([(BLOOM,.42,0,0,.03),(BLOOM,1.15,.40,1,.05),(BLOOM,2.2,1.1,2,.1),(BLOOM,90,2.1,4,.2)] if u<.24 else [(BLOOM,1.15,0,1,.05),(BLOOM,2.2,1.1,2,.1),(BLOOM,90,2.1,4,.2)])
        w.commit();return look(BLOOM+mix([.075,.150,.42],[-.02,.115,.335],k),BLOOM+[.012,.006,0],66,lens=.0035,focus=.40-.07*k)
class Wide(Shot):
    """the whole Hollow. nothing is wrong. then three hits take bites out of it, and it heals"""
    name='wide';a,b=2.55,4.50;HITS=[3.70,3.97,4.24,4.38];R=[.55,1.05,1.75,2.9]
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS)
        if n:
            r=s.R[n-1];p=s.R[n-2] if n>1 else 0.;x=min(u/.13,1.);rr=mix(p,r,1-(1-x)**2);band=.30;c=CAPS;E=layers(c,1,max(rr-band,.02),gone=band);w.crush(E);w.loose(hopping(w,E,c,max(rr-band,.02),band,.16))
        w.commit();return WIDE(.0+.35*ss(2.,6.,T))
class Eyes(Shot):
    """in the dark under the big mushroom, something opens its eyes"""
    name='eyes';a,b=4.50,6.01;OPEN=[4.98,5.26]
    def draw(s,T):
        w=s.w;s.quiet();w.gain(2,.10);w.gain(0,.55);w.gain(1,.45);P=np.array([-.86,.075,1.66]);o=ss(5.12,5.26,T);o=o*(1-.9*(ss(5.53,5.58,T)-ss(5.60,5.67,T)));q=Tr.Pose(at=P,yaw=.62,squash=.80,open=max(o,.001),spike=.75,gaze=(.5*ss(5.67,5.75,T),0),size=.92,hands=[(-.09,.02,.10),(.09,.02,.10)]);w.loose(Tr.blocks(q,glow=.65*min(o*1.2,1)) if o>.01 else Tr.blocks(q,glow=0.));w.lamps(Tr.lamps(q,.22) if o>.01 else []);w.commit()
        k=ss(4.,6.4,T);return look(P+mix([.62,.10,.62],[.50,.09,.50],k),P+[0,.17,0],50,lens=.004,focus=mix(.82,.66,k))
class Bite(Shot):
    """it bites. the blocks run out over the whole forest, and every hit after that makes them bigger"""
    name='bite';a,b=6.01,8.77;HITS=[7.51,7.65,7.83,8.01,8.18,8.46,8.73]
    def step(s,T):
        t,u,n=last(T,s.HITS);f=30 if T<7.2 else 15 if n<3 else 10;return T if f==30 else math.floor((T-7.2)*f+1e-6)/f+7.2 if not n else t+math.floor(u*f+1e-6)/f
    def draw(s,T):
        w=s.w;s.quiet();u=T-6.01;c=CAPS;n=last(T,s.HITS)[2];cam=WIDE(.35-.35*ss(6.,7.4,T))
        if u<1.25:r=.25+5.2*(1-math.exp(-u*1.5))*min(u/.05,1)+max(u-.7,0)*22;b=.38+.5*u;E=layers(c,1,max(r-b,.02),gone=b);w.crush(E);w.loose(hopping(w,E,c,max(r-b,.02),b,.22+.15*u))
        else:
            k=min(1+(n+1)//2,4);w.crush(layers(c,k));t,v,_=last(T,s.HITS)
            if n and v<.5:r=.95+v*9.;b=.8;E=layers(c,k);w.crush(layers(c,k,r)+[[e[0],e[1],max(e[2],r+b),*e[3:]] for e in layers(c,k)][:5]);w.loose(hopping(w,E,c,r,b,.10+.05*k,spark=.02))
        w.commit();return cam
class Stutter(Shot):
    """nine hits. each one doubles the size of the blocks"""
    name='stutter';a,b=23.95,25.24;HITS=[24.15,24.28,24.42,24.55,24.69,24.83,24.97,25.10]
    def step(s,T):return max(last(T,s.HITS)[0] or s.a,s.a)
    def draw(s,T):
        w=s.w;s.quiet();n=last(T,s.HITS)[2];c=np.array([-.6,.3,1.6]);s.ex=.92 if n<6 else .74
        if n==0:w.crush([])
        elif n<=4:w.crush(layers(c,n-1))
        else:w.crush([(c,90,0,n-1,0)])
        w.commit();return look((.13,1.38,4.41),(-.48,.554,-.57),75)
VOID=dict(sun=(.55,.75,.45),sunc=(7.5,6.6,7.4),sunr=.10,sky=(.10,.085,.16),gnd=(.012,.008,.018),fogc=(0,0,0),sig=0.,fogh=.1,g=.5,skyglow=0.)
GONE=[((0,0,0),1e4,0,10,0)];ONE=np.array([-.36,.24+.12,1.68])      # where the one block hangs: middle of a 24 cm cell
class Fall(Shot):
    """everything there is falls into one block"""
    name='fall';a,b=25.24,26.20
    def setup(s):
        c=s.w.blk[4];d=np.linalg.norm(c[:,:3]-ONE,axis=1);far=s.w.blk[5];e=np.linalg.norm(far[:,:3]-ONE,axis=1);near=(d<3.4);f=(e>=3.4)&(e<12);r=np.random.default_rng(3);ff=np.nonzero(f)[0];ff=ff[r.random(len(ff))<.45];s.C=np.concatenate([np.c_[c[near],np.full(near.sum(),UNIT*16)],np.c_[far[ff],np.full(len(ff),UNIT*32)]]);s.q=r.random((len(s.C),8)).astype(np.float32);s.d=np.linalg.norm(s.C[:,:3]-ONE,axis=1)
    def step(s,T):return min(T,25.96)
    def draw(s,T):
        w=s.w;s.quiet();u=T-s.a;s.ex=.78+.14*ss(.0,.5,u);w.crush(GONE);k=ss(.40,.70,u);w.S.sig=.034*(1-ss(0,.5,u));w.gain(1,1-.93*k);w.gain(0,1-.70*k);o=[]
        t0=.02+.25*(s.d/s.d.max())**.8+.07*s.q[:,0];x=np.clip((u-t0)/.30,0,1);x=x*x*x;m=x<.97;C=s.C[m].copy();x=x[m];q=s.q[m];D=C[:,:3]-ONE;a=x*2.6*(1+q[:,1]);ca,sa=np.cos(a),np.sin(a);D=np.stack([D[:,0]*ca-D[:,2]*sa,D[:,1],D[:,0]*sa+D[:,2]*ca],1)*(1-x)[:,None];C[:,:3]=ONE+D
        if len(C):b=tumble(C[:,:10],np.clip(1-x*.8,0,1),q,1.,0.,.03);sc=(C[:,10]*(1-.80*x))[:,None];b[:,3:12]*=sc;o.append(b)
        g=ss(.10,.66,u)
        if g>.02:b=np.zeros((1,20),np.float32);b[0,:3]=ONE;h=.12*g*(1+.10*math.exp(-max(u-.66,0)/.06)*(u>.6));b[0,3]=b[0,7]=b[0,11]=h;b[0,12:15]=.018;b[0,18]=.16;o.append(b)
        if u>=.50:w.mood(VOID);w.gain(1,1.);w.gain(0,1.)
        e=ss(.0,.72,u);cam=look(mix((.13,1.38,4.41),ONE+[math.sin(-.55)*1.02,.16*1.02*1.2,math.cos(-.55)*1.02],e),mix((-.48,.554,-.57),ONE,ss(0,.6,u)),mix(75,44,e));c=np.concatenate(o);c=c[(np.linalg.norm(c[:,:3]-cam[:3],axis=1)>.55+c[:,3:6].max(1)*2.5)];w.loose(c);w.commit();return cam
class Born(Shot):
    """one block. each chord cuts it finer. what is left is him"""
    name='born';a,b=26.20,30.555;CUTS=[26.61,27.02,27.43,27.84,28.30];EYE=[29.20,29.47];TURN=29.88;MOUTH=30.29
    def pose(s,T):
        up=ss(28.6,29.5,T);o=(ss(29.18,29.26,T),ss(29.45,29.53,T));return Tr.Pose(at=ONE-[0,.12,0]+[0,.0,0],yaw=0.,size=.84,squash=mix(.72,1.,up)*1.,spike=mix(.35,.9,up),hands=[tuple(mix((-.075,.05,.085),(-.125,.035,.085),up)),tuple(mix((.075,.05,.085),(.125,.035,.085),up))],feet=[(-.07,0,.04),(.07,0,.04)],open=1.,gaze=(.8*(1-ss(29.84,29.94,T)),.35*(1-ss(29.84,29.94,T))),lean=mix(.18,0.,up)),o
    def step(s,T):return T
    def draw(s,T):
        w=s.w;s.quiet();w.mood(VOID);w.crush(GONE);P,o=s.pose(T);B=Tr.blocks(P,glow=1.)
        q=Tr.EYE;L=(B[:,:3]-P.at)@np.linalg.inv(P.R).T;isl=B[:,15:18].max(1)>1e-4;lid=np.array([.016,.014,.020])
        for side,k in((L[:,0]<0,o[0]),(L[:,0]>=0,o[1])):e=isl&side&(L[:,1]>.155*mix(.8,1.,ss(28.6,29.5,T)));B[e,15:18]*=k*.55;B[e,12:15]=B[e,12:15]*k+lid*(1-k)
        mo=isl&~(L[:,1]>.155*mix(.8,1.,ss(28.6,29.5,T)));k=ss(30.27,30.33,T);B[mo,15:18]*=k*.6;B[mo,12:15]=B[mo,12:15]*k+lid*(1-k)
        t,u,n=last(T,s.CUTS);lev=5-n;out=[]
        if n==0:b=np.zeros((1,20),np.float32);b[0,:3]=ONE;b[0,3]=b[0,7]=b[0,11]=.12;b[0,12:15]=.018;b[0,18]=.16;out.append(b)
        else:
            size=UNIT*2**lev;pop=1+.16*math.exp(-u/.10)+.008;I=np.floor((B[:,:3]-ONE+.12)/size+1e-4).astype(int);key,inv=np.unique(I,axis=0,return_inverse=True);inv=inv.ravel();N=len(key);cnt=np.bincount(inv,minlength=N);c=np.stack([np.bincount(inv,B[:,j],N)/cnt for j in range(12,19)],1);keep=cnt>=max(1,.10*(size/UNIT)**2*.6);b=np.zeros((N,20),np.float32);b[:,:3]=ONE+((key+.5)*size-.12)*pop;b[:,3]=b[:,7]=b[:,11]=size*.4975;b[:,12:19]=c;b[:,18]=np.where(c[:,3:6].max(1)>.02,.12,.24);out.append(b[keep])
            # what is not him falls off
            for kk in range(max(1,n-1),n+1):
                t1=s.CUTS[kk-1];v=T-t1
                if v>1.0:continue
                sz=UNIT*2**(5-kk);m=int(round(.24/sz));g=np.stack(np.meshgrid(*[np.arange(m)]*3,indexing='ij'),-1).reshape(-1,3);J=np.floor((B[:,:3]-ONE+.12)/sz+1e-4).astype(int);have=set(map(tuple,np.unique(J,axis=0)));par=set(map(tuple,np.unique(J//2,axis=0))) if kk>1 else None
                f=[p for p in map(tuple,g) if p not in have and (par is None or (p[0]//2,p[1]//2,p[2]//2) in par) and (min(p)==0 or max(p)==m-1 or kk>1)]
                if not f:continue
                lim=1700 if kk==5 else 5000
                if len(f)>lim:f=f[::len(f)//lim+1]
                f=np.array(f);r=_dice[(f[:,0]*7919+f[:,1]*104729+f[:,2]*1299709+kk*31)%200003];D0=(f+.5)*sz-.12;d=D0/(np.linalg.norm(D0,axis=1,keepdims=True)+1e-6);C=np.zeros((len(f),10),np.float32);C[:,:3]=ONE+D0+d*(v*(.25+.5*r[:,:1]))*(1-.35*v)+(r[:,1:4]-.5)*v*.15;C[:,1]-=.55*v*v;C[:,3:6]=.020;C[:,9]=.2;x=tumble(C,np.full(len(f),1.),r,sz,0.,.0);a=1-ss(.45,.95,v)
                y=tumble(C,np.full(len(f),max(1-v*1.2,0.)),r,sz,0.,.05);x[:,3:12]=y[:,3:12]*a;x[:,12:18]=y[:,12:18];out.append(x)
        w.loose(np.concatenate(out));w.lamps([l for l,k in zip(Tr.lamps(P,.05),o) if k>.05]);w.commit();k=ss(26.2,30.6,T);a=mix(-.55,.10,k);d=mix(1.02,.60,ss(27.6,30.4,T));return look(ONE+[math.sin(a)*d,mix(.16,.04,k)*d*1.2,math.cos(a)*d],ONE+[0,mix(0,-.005,k),0],44)
class Roar(Shot):
    """back in the Hollow. he roars, and the ground answers"""
    name='roar';a,b=30.555,32.05;HITS=[30.56,30.96,31.39,31.80]
    def draw(s,T):
        w=s.w;s.quiet();t,u,n=last(T,s.HITS);u0=T-30.555;h=kick(T,s.HITS,.16);nx=[x for x in s.HITS+[32.2] if x>T][0];sd=1 if n%2 else -1;lf=math.sin(math.pi*ss(.30,1.,u/(nx-t)))**1. if u/(nx-t)<.97 else 0.;wv=math.sin(T*7.5);P=Tr.Pose(feet=[(-.092,.075*lf*(sd>0),.05+.03*lf*(sd>0)),(.092,.075*lf*(sd<0),.05+.03*lf*(sd<0))],lift=.012*lf,at=M0,yaw=.18+.10*math.sin(T*9)*h,squash=1.02+.10*h-.10*math.exp(-u0/.05),jaw=.35+.65*h,spike=1.15+.65*h,wild=.35+.65*h,seed=int(T*15),hands=[(-.185-.02*wv,.225+.05*h+.045*wv,.06+.05*h),(.185-.02*wv,.235+.05*h-.045*wv,.06+.05*h)],lean=-.12-.10*h,tilt=-.13*lf*sd+.04*math.sin(T*11),open=1.,size=1.,smile=-.35)
        r=.22+2.1*(1-math.exp(-u0*2.6))+.55*u0;b=.34;E=layers(M0,1,max(r-b,.05),gone=b);c=hopping(w,E,M0,max(r-b,.05),b,.20)
        if n>1 and u<.45:   # a second ring runs through what is already blocks
            r2=.10+u*3.6;b2=.22;E2=layers(M0,1,max(min(r2,r-b),.03));w.crush(E2+[[M0,max(r-b,.05),min(r2+b2,r-b),1,UNIT*3,b]]);c=np.concatenate([c,hopping(w,[[M0,9,0,1,UNIT*3,0]],M0,r2,min(b2,max(r-b-r2,.01)),.10,.03)])
        else:w.crush(E)
        k=ss(30.5,32.2,T);cam=look(M0+mix([.05,.19,.94],[-.02,.29,1.22],k),M0+mix([.0,.185,0],[.0,.17,0],k),mix(50,54,k),roll=-3+4*k,near=.20)
        w.loose(np.concatenate([Tr.blocks(P,glow=.7),clear(c,cam,M0+[0,.185,.06],.12)]));w.lamps(Tr.lamps(P,.55+.5*h));w.commit();return cam
class Reach(Shot):
    """he sees the flower. he only wants to hold it"""
    name='reach';a,b=32.05,33.71;TOUCH=32.88;BREAK=[33.16,33.42]
    def draw(s,T):
        w=s.w;s.quiet();g=ss(32.15,32.86,T);n=last(T,s.BREAK)[2];h=kick(T,s.BREAK,.12);F=FL+[-.035,-.004,.045];R=Tr.rot(.50);tip=(F-M0)@R;hand=mix((.13,.06,.09),tip*np.array([.86,.92,.86]),g);P=Tr.Pose(at=M0+[.03*g,0,.02*g],yaw=.50,squash=mix(.95,1.03,g)-.05*h,spike=mix(1.,.55,g)+.6*h,wild=.5*h,seed=int(T*10) if n else 1,hands=[(-.115,.05+.012*math.sin(T*5),.085),tuple(hand+np.array([.004*math.sin(T*31),.004*math.sin(T*37),0])*g*(n==0))],feet=[(-.092,0,.050),(.092,.045*math.sin(math.pi*ss(32.12,32.62,T)),.050+.045*ss(32.12,32.62,T))],tilt=.07*math.sin((T-32)*3.1),gaze=(.35,.55),lean=.03+.05*g,jaw=0.,open=1.05)
        E=layers(M0,1,.24);f=FL+[0,.0,.02]
        if T>=33.16:rr=.05+.10*min((T-33.16)/.10,1)+(.16*min((T-33.42)/.12,1) if n>1 else 0);b=.05;E=[[M0,.24,0,1,UNIT*3,0.]]+[[f,rr,0,0,UNIT*2,b]];c=hopping(w,[[f,9,0,0,UNIT*2,0]],f,rr,b,.05,.12)
        else:c=np.zeros((0,20),np.float32);E=[[M0,.24,0,1,UNIT*3,0.]]
        w.crush(E);w.loose(np.concatenate([Tr.blocks(P,glow=.6),c]));w.lamps(Tr.lamps(P,.30));w.commit();k=ss(32.,33.9,T);return look(M0+mix([-.10,.27,1.10],[-.02,.30,.86],k),M0+mix([.07,.18,.02],[.12,.20,.05],k),mix(46,44,k),lens=.0030,focus=mix(1.02,.78,k))
class Sad(Shot):
    """it is broken. he looks at his hand"""
    name='sad';a,b=33.71,34.60;HITS=[33.71,34.19,34.38]
    def draw(s,T):
        w=s.w;s.quiet();u=T-s.a;P=Tr.Pose(at=M0,yaw=.30,squash=.92-.04*ss(0,.5,u),spike=.45+.25*kick(T,s.HITS,.1),hands=[(-.115,.05,.085),(.060,.115,.155)],gaze=(.15,-.9*ss(.05,.25,u)),lean=.10+.05*ss(0,.5,u),open=1-.35*ss(.1,.45,u),seed=1,smile=1-2*ss(.0,.22,u));f=FL+[0,.0,.02];w.crush([[M0,.24,0,1,UNIT*3,0.],[f,.30,0,0,UNIT*2,0.]])
        r=_dice[1000:1090];C=np.zeros((90,10),np.float32);v=u+.25*r[:,0];C[:,0]=M0[0]+.10+.16*r[:,1];C[:,2]=M0[2]+.08+.14*r[:,2];C[:,1]=M0[1]+.36+.10*r[:,3]-.32*v*(.5+r[:,4]*.6);C[:,3:6]=np.where(r[:,5:6]<.5,[[.95,.42,.10]],[[.95,.72,.42]]);C[:,9]=.4;c=tumble(C,np.clip(1-v,0,1),r,UNIT,0.,0.)
        w.loose(np.concatenate([Tr.blocks(P,glow=.55),c]));w.lamps(Tr.lamps(P,.22));w.commit();k=ss(33.5,34.8,T);return look(M0+mix([-.04,.245,.88],[-.02,.235,.74],k),M0+[.025,.155,.03],40,lens=.0032,focus=mix(.80,.66,k))
