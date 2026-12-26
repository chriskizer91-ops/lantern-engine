"""act 9, wood C, full day. 143.95 to 159.95. the game of catch, and then he gives the present back."""
from kit8 import *
from kit8 import _h
from giant import Tower
from act6 import stones,fringe                    # the same tower as in act 6
F=(.55,2.62)                                    # where his friend is in the game; the tower grows here too
L0=(-.02,2.62)                                  # where he stands when he throws
FY=.12
UPV=A([0,1.,0])
DUCK={**CROUCH,'squash':.62,'spike':.10,'hands':A(_h(.088,.212,.030)),'feet':A(_h(.095,.0,.06)),'lean':.10,'gaze':A([0,.35]),'smile':.4,'open':.85}
HITS=[(143.95,1.),(144.15,.3),(145.45,1.),(146.45,.8),(146.65,.9),(147.95,1.),(148.15,.3),(149.302,.8),(150.45,1.),(150.65,.4),(151.95,1.25)]
def bits(w,T,c,r=.80,big=1.75,far=3.4):
    """everything is cubes: 3 cm near him, 6 cm further out, then 12. it jumps on every landing and heals when the floor goes (152.66)"""
    k4,k3,k2=1-ss(152.62,153.0,T),1-ss(152.75,153.25,T),1-ss(153.0,153.72,T)
    if k2<=.02:return []
    b=max(s*fall(T,t,.28)*min((T-t+.03)/.07,1) if T>=t else 0. for t,s in HITS);a=r+.22*b;o=big+.45*b;f=far+.8*b;f=o+(f-o)*k4;o,f=a+(o-a)*k3,a+(f-a)*min(k3,1);a,o,f=a*k2,o*k2,f*k2
    return [(c,a,0.,2,.05,.0)]+([(c,o,max(a-.08,0),3,.08,.0)] if o>a+.04 else [])+([(c,f,max(o-.12,0),4,.14,.05)] if f>o+.05 else [])
def arc(T,t0,t1,a,b,high):
    """thrown at t0 from a, down at t1 on b"""
    u=min(max((T-t0)/(t1-t0),0.),1.);q=mix(a,b,u);q[1]+=4*high*u*(1-u);return q,u
def tramp(T,N,H,press=.09):
    """his friend is a trampoline: landings N, how high between them H. gives height above the floor's rest, how hard he is pressed (0..1), index of the last landing, 0..1 through the flight"""
    i=sum(t<=T+1e-6 for t in N)-1
    if i<0:return 0.,0.,-1,0.
    p=fall(T,N[i],.07)
    if i>=len(N)-1 or T<N[i]+press:return 0.,p,i,0.
    u=(T-N[i]-press)/(N[i+1]-N[i]-press);return 4*H[i]*u*(1-u),p,i,u
def dip(T,N,deep=.075):
    """what the floor does under him: down on the landing, then it throws him"""
    y=0.
    for t in N:
        if T>=t:y=-deep*math.exp(-(T-t)/.10)*math.cos(2*math.pi*3.2*(T-t))
    return y
def burst(T,t,c,n=60,size=.045,speed=1.3,up=2.2,life=.9,seed=0,out=.16,**k):
    """cubes thrown up in a ring round him, never in front of his face"""
    o=crumbs(T,t,c,n,size,speed,up,.10,life,seed=seed,**k)
    if len(o):d=o[:,:3]-A(c);d[:,1]=0;l=np.linalg.norm(d,axis=1,keepdims=True)+1e-6;o[:,:3]+=d/l*out
    return o
class C9(Shot):
    wood,light='C','day';ex=.72;SUNNY=[((.32,2.75),0.,1.05)]
    def setup(s):
        w=s.w;s.f=A([F[0],w.y(*F),F[1]]);s.l=A([L0[0],w.y(*L0),L0[1]])
    def fr(s,at=F,**k):return dict(x=at[0],z=at[1],yaw=FY,cubes=.029,at=(1.62,-.30),**k)
    def put(s,T,P,**k):s.now=(T,P,k)
    def go(s,eye,to,fov,T,free=.135,lens=(.30,.55),**k):
        """the camera first, then everything goes in, and cubes that would fly between the lens and his face are left small"""
        C=cam(eye,to,fov,T,**k);T_,P,q=s.now;L=[l for l in q.pop('loose',()) if l is not None and len(l)]
        if L:
            o=np.concatenate(L).copy();e=C[:3].astype(float);v=P.out(P.body((0,.18,.05)))-e;D_=np.linalg.norm(v);v/=D_;d=o[:,:3]-e;a=d@v;off=np.linalg.norm(d-a[:,None]*v,axis=1);big=np.linalg.norm(o[:,3:6],axis=1);wide=free*(.45+.55*np.clip(a/D_,0,1))
            g=ss_(0.,1.,(off-big*1.5-wide*.75)/(wide*.5+.02));g=np.where(a>D_+.02,1.,g)*ss_(*lens,np.linalg.norm(d,axis=1));o[:,3:12]*=g[:,None];q['loose']=[o[g>.04]]
        show(s.w,T_,P,**q);return C
    def onhead(s,P):
        """the red cap sits on his head"""
        R=P.R@P.B;return s.w.things.cap(P.out(P.body((0,.222,-.006))),R=R/P.size)
    def inquills(s,P,T,tilt=.25):
        """the feather sticks up between his quills"""
        R=P.R@P.B@rot(0,-1.35,0)@rot(0,0,tilt);return s.w.things.feather(P.out(P.body((.055,.250,-.030)))+R@A([0,0,.095]),R=R,T=T,curl=.5)
# ---------------------------------------------------------------- the close one, twice: bump, duck, peep
class Ducks(C9):
    again=False
    def draw(s,T):
        w=s.w;t=s.a;d=T-t;h=w.fr.frame(*F,FY,deep=.15);fl=keys(d,(0.,-.03),(.07,-.115,'out'),(.20,-.095),(.38,-.095),(.52,-.06),(.70,-.065));o=s.again
        q=keys(d,(0.,{**STAND,'squash':.74,'spike':1.45,'hands':A(_h(.175,.200,.05)),'gaze':(.0,.0)}),(.07,{**STAND,'squash':.84,'spike':1.3,'hands':A(_h(.170,.170,.06)),'gaze':(.75 if o else 0,.0)}),(.20,{**DUCK,'gaze':(.5 if o else 0.,.35)},'hit'),(.37,{**DUCK,'squash':.60}),(.43,{**DUCK,'squash':.74,'spike':.25,'hands':A(_h(.180,.170,.00)),'gaze':(.5,.2)}),(.47,{**DUCK,'squash':.80,'spike':.33,'hands':A(_h(.195,.105,.02)),'gaze':(.65,.14),'yaw':.08}),(.52,{**CROUCH,'squash':.90,'spike':.45,'gaze':(.85,.05),'hands':A(_h(.180,.070,.06)),'yaw':.18}),(.70,{**STAND,'spike':1.0,'gaze':(.9,.10),'hands':A(_h(.160,.085,.07)),'yaw':.22,'squash':1.03}))
        if o:q['squash']*=1+.05*math.sin(2*math.pi*9*d)*ss(.44,.52,d);q['open']=min(q['open'],1-.45*ss(.46,.60,d))          # giggling
        dr=keys(d,(0.,.10),(.07,.25),(.20,1.,'hit'),(.36,1.),(.50,.10,'out'),(.70,.0));P=posed(alive(q,T,.4),h['c']+h['up']*(fl+.004),FY+q['yaw'])
        s.put(T,P,friend=s.fr(floor=fl,droop=[dr,min(dr*1.05,1),dr*.95],wag=.35*math.sin(d*40)*ss(.42,.5,d)*(1 if o else .6),look=P.out(P.body((0,.19,.06))) if d>.42 else None),crush=bits(w,T,s.f),loose=[burst(T,t,h['c'],55,.036,1.2,2.0),burst(T,t,h['c'],50,.014,1.2,1.8,seed=3)],key=.45,gaps=s.SUNNY)
        k=.014*settle(T,t);sg=-1 if o else 1;return s.go(s.f+mix((-.30,.60+k,1.26),(-.24,.55,1.14),d/.7),s.f+A([.055,.075+k,0]),36,T)
class catch(Ducks):
    """bump! it has caught him, everything is cubes. the blades duck and he ducks, in the same instant. both peep out"""
    name,a,b='catch',143.95,144.65
# ---------------------------------------------------------------- one on this side, one on that side
class catch91(C9):
    """he throws it his things: moss, cap, feather. a hop, and himself after them"""
    name,a,b='catch91',144.65,145.45
    def draw(s,T):
        w=s.w;h=w.fr.frame(*F,FY,deep=.17);y=.80;fl=-.50-.03*max(fall(T,t,.08) for t in(144.98,145.12,145.34))+.33*ss(145.2,145.42,T);lip=h['c']-h['x']*1.10+h['z']*.1+A([0,.03,0]);inn=h['c']+A([0,-.17,0])
        q=keys(T,(144.62,{**STAND,'squash':1.05,'hands':A(_h(.100,.285,.075)),'lean':-.08}),(144.69,{**STAND,'lean':.22,'hands':A(_h(.150,.135,.150)),'gaze':(.0,.1)},'out'),(144.76,{**CROUCH,'squash':.88,'lean':.10,'hands':[(-.165,.090,.05),(.165,.050,.095)],'gaze':(.3,-.2)}),(144.81,{**STAND,'lean':.08,'hands':[(-.170,.160,-.02),(.170,.200,.140)]},'hit'),(144.89,{**STAND,'lean':-.04,'hands':[(-.120,.290,-.05),(.160,.110,.140)],'gaze':(0,.1)}),(144.95,{**STAND,'lean':.20,'hands':[(-.155,.260,.10),(.150,.080,.09)],'gaze':(0,.1)},'hit'),(145.01,{**STAND,'lean':.22,'hands':[(-.165,.120,.13),(.150,.070,.07)],'gaze':(0,.1)},'out'),(145.08,{**CROUCH,'lean':.20,'squash':.72,'hands':A(_h(.150,.040,-.03))}),(145.17,{**UP,'lean':.16,'spike':1.1},'out'),(145.31,{**CROUCH,'squash':.86,'hands':A(_h(.170,.140,.0)),'gaze':(0,-.4)},'hit'),(145.38,{**UP,'gaze':(0,-.2)},'out'),(145.45,{**SIT,'hands':A(_h(.160,.270,.02)),'spike':1.3}))
        if T<145.13:at=s.l.copy()
        elif T<145.31:at,_=arc(T,145.13,145.31,s.l,lip,.085)
        else:at,_=arc(T,145.31,145.45,lip,inn,.055)
        yy=y+.0*T-(.55)*ss(145.31,145.45,T);P=posed(alive(q,T,.4),at,yy);th=w.things;X=[];mid=P.out((P.hands[0]+P.hands[1])*.5);r=P.out(P.hands[1]);l=P.out(P.hands[0])
        c0=s.l+A([.13,.27,.06]);p,u=arc(T,144.65,144.98,c0,inn+A([-.04,0,.02]),.17);X.append(th.cushion(p,R=rot(.4,-u*3.6,.3*u)))
        g=A([.165*math.cos(y)+.10*math.sin(y),.0,-.165*math.sin(y)+.10*math.cos(y)])+s.l;hold=ss(144.74,144.77,T);p0=mix(g,r+A([0,-.03,0]),hold);p,u=arc(T,144.81,145.12,p0 if T<144.81 else s.l+A([.20,.24,.02]),inn+A([.05,.05,-.03]),.15);X.append(th.cap(p,R=rot(.8,-u*6.3,.0)))
        p,u=arc(T,144.95,145.27,P.out(P.body((-.03,.33,-.05))) if T<144.95 else s.l+A([.02,.33,-.05]),inn+A([.06,.10,-.10]),.13);X.append(s.inquills(P,T,-.65) if T<144.90 else th.feather(p,R=rot(y+.3*math.sin(u*5),-.35+u*.9,.4*math.sin(u*6)),T=T))
        s.put(T,P,friend=s.fr(floor=fl,look=P.out((0,.2,0)),wag=.4*math.sin(T*23)),things=X,crush=bits(w,T,(s.f+s.l)/2),loose=[crumbs(T,145.13,s.l,14,.03,.6,.9,.06,.7),crumbs(T,145.31,lip,14,.03,.5,.9,.06,.7)]+[crumbs(T,t,inn,7,.022,.35,1.6,.1,.7,seed=j,ground=float(s.f[1])) for j,t in enumerate((144.98,145.12,145.34))],key=.45,gaps=s.SUNNY)
        m=(s.f+s.l)/2;u=(T-s.a)/.8;return s.go(m+mix((.10,.80,1.58),(.16,.76,1.48),u),m+A([.045,.125,0]),38,T)
# ---------------------------------------------------------------- the trampoline
class catch92(C9):
    """bump. it throws him up with all his things, bump, bump, and higher still, head over heels"""
    name,a,b='catch92',145.45,147.95
    N=(145.45,146.45,146.65,147.95);H=(.56,.055,.66)
    def draw(s,T):
        w=s.w;h=w.fr.frame(*F,FY,deep=.17);fl=-.02+dip(T,s.N,.05);y,p,i,u=tramp(T,s.N,s.H);dp=.30*ss(0,.25,u)*(1-ss(.72,.98,u))*(s.H[min(i,2)]>.2);at=h['c']+A([.05*math.sin(T*2.2),fl+y+.004,.03])
        q=keys(T,(145.45,{**SIT,'squash':.66,'spike':1.4,'hands':A(_h(.180,.160,.03))}),(145.56,{**CROUCH,'spike':1.1,'hands':A(_h(.170,.05,.03))}),(145.70,{**UP,'spike':1.35},'out'),(146.00,{**UP,'hands':A(_h(.215,.215,.03)),'feet':A(_h(.115,.0,.06)),'gaze':(-.5,.2)}),(146.30,{**FALL,'smile':1.,'gaze':(.4,-.2)}),(146.45,{**SIT,'squash':.70,'hands':A(_h(.170,.180,.03)),'spike':1.3},'hit'),(146.55,{**SIT,'hands':A(_h(.170,.200,.03)),'spike':1.1}),(146.65,{**CROUCH,'squash':.62,'hands':A(_h(.170,.050,.04)),'spike':1.2},'hit'),(146.74,{**CROUCH,'squash':.70,'hands':A(_h(.160,.04,.0))}),(146.88,{**UP,'spike':1.3},'out'),(147.05,{**BALL,'open':1.,'spike':1.}),(147.50,{**BALL,'open':1.,'spike':1.}),(147.66,{**UP,'hands':A(_h(.215,.215,.03)),'feet':A(_h(.115,.0,.06))},'out'),(147.95,{**STAND,'squash':1.06,'hands':A(_h(.180,.240,.05)),'spike':1.3}))
        pitch=2*math.pi*ss(146.98,147.60,T);q['pitch']=q['pitch']+pitch;P=posed(alive(q,T,.4,1.3),at,FY+.10*math.sin(T*3));th=w.things;X=[];b=h['c']+A([0,-.13,0])
        G=[h['c']+A(q_) for q_ in((-.31,.0,.10),(.20,.0,.29),(-.16,.02,-.27))];b=h['c']+A([0,-.05,0])
        for j,(t0,t1,t2,t3,hi,hj) in enumerate(((145.48,146.40,146.68,148.10,.46,.66),(145.50,146.44,146.70,148.14,.50,.52),(145.54,146.60,146.72,148.30,.72,.80))):
            if T<t2:pp,v=arc(T,t0,t1,b,G[j],hi);v=v if T<t1 else 1.
            else:pp,v=arc(T,t2,t3,G[j],b+A([(-.27,.30,.05)[j],.1,(-.02,.06,-.20)[j]]),hj)
            if t1<=T<t2:pp=pp+A([0,.035*math.sin(math.pi*min((T-t1)/.16,1)),0])
            sw=math.sin(math.pi*v)
            X.append(th.cushion(pp,R=rot(j,v*6.28,.6*sw)) if j==0 else th.cap(pp,R=rot(.5,-v*6.28,.5*sw)) if j==1 else th.feather(pp,R=rot(1.2+v*2,.5*sw*math.sin(v*9),.7*sw*math.sin(v*7)),T=T))
        s.put(T,P,friend=s.fr(floor=fl-dp,look=P.out((0,.15,0)),wag=.45*math.sin(T*19)*(1-p),droop=[.5*p]*3),things=X,crush=bits(w,T,s.f),loose=[burst(T,t,h['c'],46 if j!=1 else 26,.046,1.3,2.3,seed=j) for j,t in enumerate(s.N[:3])]+[burst(T,t,h['c'],40,.014,1.2,1.9,seed=j+5) for j,t in enumerate(s.N[:3])],key=.45,gaps=s.SUNNY)
        up=.74*max(y-.06,0);k=.016*sum(settle(T,t,z) for t,z in zip(s.N,(1,.6,1)) if T>=t);return s.go(s.f+A([.16,.68+k+up*.6,1.56]),s.f+A([.02,.16+k+up*1.0,0]),45,T)
class catchb(Ducks):
    """and again. they look at each other and duck, on purpose this time"""
    name,a,b='catchb',147.95,148.65;again=True
class catchb2(C9):
    """now it throws them back: moss, cap, feather. the cap lands on his head, the feather between his quills. he hops in"""
    name,a,b='catchb2',148.65,149.302
    def draw(s,T):
        w=s.w;h=w.fr.frame(*F,FY,deep=.17);y=.75;fl=-.15+.09*max((fall(T,t,.07)*min((T-t)/.03,1) if T>=t else swell(T,t,.05)*.3) for t in(148.65,148.81,148.95));lip=h['c']-h['x']*1.10+h['z']*.1+A([0,.03,0]);inn=h['c']+A([0,-.15,0])
        q=keys(T,(148.65,{**STAND,'hands':A(_h(.150,.200,.09)),'spike':1.1,'gaze':(.1,.3)}),(148.90,{**STAND,'hands':A(_h(.110,.115,.165)),'gaze':(0,.0),'lean':-.10}),(148.96,{**STAND,'squash':.90,'hands':A(_h(.088,.075,.150)),'lean':-.12,'spike':.8,'gaze':(.1,.7)},'hit'),(149.07,{**STAND,'hands':A(_h(.088,.075,.150)),'gaze':(.1,.6),'spike':.7}),(149.11,{**STAND,'squash':.80,'hands':A(_h(.092,.065,.145)),'gaze':(0,.2),'spike':.7},'hit'),(149.14,{**CROUCH,'hands':A(_h(.095,.070,.145)),'spike':.7}),(149.20,{**STAND,'squash':1.08,'hands':A(_h(.095,.090,.150)),'spike':.9,'lean':.1},'out'),(149.302,{**SIT,'hands':A(_h(.105,.100,.150)),'spike':1.1}))
        if T<149.14:at=s.l.copy()
        else:at,_=arc(T,149.14,149.302,s.l,inn,.17)
        P=posed(alive(q,T,.3),at,y-.5*ss(149.14,149.30,T));th=w.things;X=[];hug=P.out(P.body((0,.040,.135)))
        p,u=arc(T,148.65,148.94,inn+A([-.05,.05,.02]),hug,.24);X.append(th.cushion(p,R=rot(.4,(1-u)*4,.5*(1-u)),size=.86))
        if T<149.09:p,u=arc(T,148.81,149.09,inn+A([.03,.05,0]),P.out(P.body((0,.222,-.006))),.26);X.append(th.cap(p,R=rot(y,0,0)@rot(0,0,6.28*(1-u))))
        else:X.append(s.onhead(P))
        if T<149.16:p,u=arc(T,148.95,149.16,inn+A([.02,.08,0]),P.out(P.body((.075,.30,-.05))),.20);X.append(th.feather(p,R=rot(y+1.6*(1-u),-1.35*u-.4*(1-u),0)@rot(0,0,.5*u),T=T))
        else:X.append(s.inquills(P,T,.50))
        s.put(T,P,friend=s.fr(floor=fl,look=P.out((0,.2,0)),wag=.4*math.sin(T*23)),things=X,crush=bits(w,T,(s.f+s.l)/2),loose=[crumbs(T,t,inn+A([0,.05,0]),9,.024,.4,2.0,.1,.7,seed=j,ground=float(s.f[1])) for j,t in enumerate((148.65,148.81,148.95))]+[crumbs(T,149.14,s.l,14,.03,.6,.9,.06,.7)],key=.45,gaps=s.SUNNY)
        m=(s.f+s.l)/2;u=(T-s.a)/.65;v=.07*ss(149.10,149.24,T);return s.go(m+mix((.10,.80,1.58),(.16,.76,1.50),u)+A([0,v,.04]),m+A([.045,.155+v,0]),39,T)
class catchb3(C9):
    """up, up, with the cap on his head and the feather in his quills, over the whole sunny wood. the happiest second"""
    name,a,b='catchb3',149.302,150.45
    def draw(s,T):
        w=s.w;h=w.fr.frame(*F,FY,deep=.17);N=(149.302,150.45);fl=-.02+dip(T,N,.05);y,p,i,u=tramp(T,N,(.94,0),.07);dp=.30*ss(0,.25,u)*(1-ss(.72,.98,u));at=h['c']+A([-.05,fl+y+.004,.06+.15*math.sin(math.pi*u)])
        q=keys(T,(149.302,{**SIT,'squash':.70,'hands':A(_h(.120,.110,.14)),'spike':1.2}),(149.38,{**CROUCH,'hands':A(_h(.150,.05,.05))}),(149.52,{**UP,'spike':1.3},'out'),(149.80,{**UP,'hands':A(_h(.225,.200,.03)),'feet':A(_h(.115,.0,.07)),'open':.9,'tilt':.10}),(150.05,{**UP,'hands':A(_h(.225,.215,.03)),'feet':A(_h(.120,.01,.08)),'open':.55,'tilt':-.12}),(150.30,{**FALL,'smile':1.,'gaze':(0,-.2)}),(150.45,{**FALL,'smile':1.,'gaze':(0,-.1)}))
        P=posed(alive(q,T,.4,1.5),at,FY-.05+.35*math.sin(u*math.pi*2)*.5);th=w.things;v=min(max((T-149.40)/1.0,0),1);sw=math.sin(math.pi*v);X=[th.cushion(at*A([1,0,1])+A([-.27*sw,s.f[1]-.10+4*.80*v*(1-v),.02]),R=rot(1,v*6.28,.5*sw)),s.onhead(P),s.inquills(P,T,.40+.1*math.sin(T*9))]
        s.put(T,P,friend=s.fr(floor=fl-dp,look=P.out((0,.15,0)),wag=.45*math.sin(T*19)*(1-p)),things=X,crush=bits(w,T,s.f),loose=[burst(T,149.302,h['c'],40,.042,1.1,3.6,1.2),burst(T,149.302,h['c'],30,.014,1.0,3.2,1.2,seed=5)],key=.85,gaps=s.SUNNY+[((.5,2.7),.95,.8)])
        e=s.f+A([-.50,.44+.0*y,1.16]);t=s.f+A([.02,.23+.93*y,.08]);return s.go(e,t,43,T)
class catchb4(C9):
    """down again, and set down softly. then a wild one to the side: his friend races after him and is there, just in time"""
    name,a,b='catchb4',150.45,152.66
    def draw(s,T):
        w=s.w;G=(-.12,2.55);x=mix(G,F,keys(T,(151.02,0.),(151.40,.55),(151.88,1.,'out')));mv=ss(151.02,151.15,T)*(1-ss(151.75,151.9,T));N=(150.45,150.65,151.95);fl=-.02+(dip(T,(150.45,),.05) if T<150.65 else dip(150.65,(150.45,),.05)*math.exp(-(T-150.65)/.06)-.055*math.sin(math.pi*ss(150.65,151.0,T)) if T<151.9 else dip(T,(151.95,),.06));g0=A([G[0],w.y(*G),G[1]])
        if T<151.95:y,p,i,u=tramp(T,N,(.07,.50),.09 if T<150.65 else .30)
        else:v=min(max((T-152.06)/.60,0),1);y,p,i,u=.34*(1-(1-v)**2)*(v>0),fall(T,151.95,.08),2,v
        dp=.30*(ss(.05,.25,u)*(1-ss(.75,.98,u)) if i==1 else ss(152.1,152.5,T) if i==2 else 0.)
        c=mix(g0,s.f,ss(0,1,u) if i==1 else (0. if i<1 else 1.));at=A([c[0],w.y(c[0],c[2])+fl+y+.004,c[2]]);h=w.fr.frame(x[0],x[1],FY,deep=.17)
        q=keys(T,(150.45,{**SIT,'squash':.66,'spike':1.4,'hands':A(_h(.180,.170,.03))}),(150.57,{**SIT,'hands':A(_h(.175,.190,.03)),'spike':1.1}),(150.70,{**SIT,'squash':.92,'hands':A(_h(.150,.050,.05)),'spike':.8,'open':.7}),(150.86,{**SIT,'hands':A(_h(.150,.050,.05)),'open':.6,'tilt':.06}),(150.95,{**CROUCH,'squash':.74}),(151.10,{**UP,'tilt':-.25,'spike':1.2},'out'),(151.40,{**UP,'hands':A(_h(.225,.200,.03)),'feet':A(_h(.115,.0,.07)),'tilt':-.30,'gaze':(.3,-.4)}),(151.72,{**FALL,'smile':.6,'gaze':(.2,-.6),'tilt':-.1}),(151.95,{**SIT,'squash':.62,'spike':1.45,'hands':A(_h(.180,.170,.03))},'hit'),(152.06,{**CROUCH,'squash':.72,'hands':A(_h(.150,.060,.03))}),(152.22,{**UP,'spike':1.3},'out'),(152.66,{**UP,'hands':A(_h(.200,.235,.03)),'spike':1.1}))
        P=posed(alive(q,T,.4,1.5),at,FY+.1);th=w.things;X=[];b=h['c']+A([0,-.09-dp,0])
        for j,(xx,zz,hh) in enumerate(((-.26,.05,.40),(.28,.02,.46),(.10,-.16,.62))):
            K=((150.50,151.25),(151.99,152.80));v=0.;k=0
            for a0,a1 in K:
                if a0<=T:v=min((T-a0-.03*j)/(a1-a0),1);v=max(v,0)
            sw=math.sin(math.pi*v);pp=b+A([xx*sw+.05*(j-1),4*hh*v*(1-v)+.02*j,zz*sw])
            if T<151.5 and j:pp,v=arc(T,150.50,151.24+.03*j,g0+(A([.0,.17,-.01]) if j==1 else A([.05,.27,-.03])),b+A([.06*(j-1),.03,0]),.30+.10*j);pp=pp+A([.26*math.sin(math.pi*v)*(1 if j==1 else -.4),0,-.05*math.sin(math.pi*v)])          # they fly off his head
            if T<150.50 and j:X.append(s.onhead(P) if j==1 else s.inquills(P,T,.4));continue
            X.append(th.cushion(pp,R=rot(j,v*6.28,.6*sw)) if j==0 else th.cap(pp,R=rot(.5,(-v if T>151.5 else v)*6.28,.5*sw)) if j==1 else th.feather(pp,R=rot(1.2+v*2,.5*math.sin(v*9),.7*math.sin(v*7)),T=T))
        L=[burst(T,150.45,g0,50,.042,1.3,2.2),burst(T,151.95,s.f,80,.048,1.8,2.7,1.1),burst(T,151.95,s.f,60,.015,1.7,2.4,1.,seed=5)]+[crumbs(T,t,A([mix(G,F,z)[0],w.y(*mix(G,F,z)),mix(G,F,z)[1]]),9,.022,.5,.9,.16,.6,seed=int(t*50)) for t,z in zip((151.12,151.2,151.28,151.36,151.44,151.55,151.66,151.8),(.08,.2,.33,.48,.62,.78,.92,.99))]
        s.put(T,P,friend=dict(x=x[0],z=x[1],yaw=FY,floor=fl-dp,cubes=.029,at=(1.62,-.30),lean=mv,look=P.out((0,.15,0)),wag=.40*math.sin(T*19)*(1-p)-.5*mv,droop=[.35*mv]*3),things=X,crush=bits(w,T,mix(g0,s.f,.5),1.0,2.0),loose=L,key=.45,gaps=s.SUNNY)
        m=A([mix(c[0],x[0],.4),s.f[1],G[1]]);k=.02*settle(T,150.45)+.03*settle(T,151.95);yy=max(y-.05,0);return s.go(m+A([.22-.12*(T-s.a)/2.2,.72+k+.35*yy,1.74]),m+A([.03,.16+k+.52*yy,0]),45,T)
# ---------------------------------------------------------------- no, no, no
class nono(C9):
    """he hangs in the air. it looks at the sun, then at him. he knows this. last time it was gone afterwards. no, no, no"""
    name,a,b='nono',152.66,153.942
    def draw(s,T):
        w=s.w;h=w.fr.frame(*F,FY,deep=.8);y=.262+.018*math.sin((T-152.66)*4.2)-.06*ss(153.4,153.94,T);sunp=s.f+A(list(w.S.sun))*6;wv=ss(153.38,153.48,T);z=math.sin(2*math.pi*(T-153.40)/.30)*wv
        q=keys(T,(152.66,{**UP,'hands':A(_h(.200,.235,.03)),'spike':1.1}),(152.82,{**STAND,'hands':A(_h(.190,.170,.04)),'feet':A(_h(.085,-.02,.03)),'gaze':(.45,-.75)}),(153.02,{**STAND,'hands':A(_h(.185,.130,.05)),'feet':A(_h(.085,-.02,.03)),'gaze':(.45,-.8),'smile':.6}),(153.14,{**STAND,'hands':A(_h(.180,.110,.05)),'feet':A(_h(.085,-.02,.03)),'gaze':(.75,.95),'lean':-.12,'smile':.2}),(153.28,{**STAND,'hands':A(_h(.180,.110,.05)),'feet':A(_h(.085,-.02,.03)),'gaze':(.75,.95),'lean':-.12,'smile':-.3}),(153.40,{**STAND,'hands':A(_h(.150,.135,.15)),'feet':A(_h(.085,-.02,.03)),'gaze':(.35,-.6),'smile':-1.,'spike':1.25}),(153.94,{**STAND,'hands':A(_h(.150,.130,.15)),'feet':A(_h(.085,-.02,.03)),'gaze':(.35,-.6),'smile':-1.,'spike':1.15}))
        q['hands']=A(q['hands'])+A([[.050*z,.010*abs(z),0],[-.050*z,.010*abs(z),0]]);P=posed(alive(q,T,.6,1.2),h['c']+A([0,y,.02]),FY-.05+.24*math.sin(2*math.pi*(T-153.40)/.30+.8)*wv)
        lk=sunp if 152.86<T<153.22 else P.out(P.body((0,.19,.05)))
        s.put(T,P,friend=dict(x=F[0],z=F[1],yaw=FY,floor=-.8,at=(1.62,-.30),cubes=.029 if T<153.25 else .015 if T<153.6 else 0.,look=lk,wag=.05*math.sin(T*3)-.65*ss(152.84,152.96,T)*(1-ss(153.18,153.28,T))+.25*math.sin(T*24)*ss(153.2,153.3,T)*(1-ss(153.4,153.7,T))),crush=bits(w,T,s.f),key=.45,gaps=s.SUNNY)
        return s.go(s.f+mix((-.24,.74,1.44),(-.16,.70,1.30),(T-s.a)/1.28),s.f+A([.085,.272,0]),43,T)
class nono2(C9):
    """he tiptoes out of the way, on nothing. it slides under him. he tiptoes back. it slides back"""
    name,a,b='nono2',153.942,155.45
    def draw(s,T):
        w=s.w;X0,X1=F[0],F[0]-.52;hx=keys(T,(153.942,X0),(154.292,X0-.20),(154.642,X0-.42),(154.80,X1),(154.942,X1+.02),(155.302,X0-.10),(155.44,X0));fx=keys(T,(154.46,X0),(154.86,X1,'soft'),(155.06,X1),(155.42,X0));mv=min(ss(154.46,154.56,T)*(1-ss(154.78,154.88,T))+ss(155.06,155.14,T)*(1-ss(155.34,155.42,T)),1);dr=1 if T<154.95 else -1
        hop=max(math.sin(math.pi*min(max((T-a)/(b-a),0),1)) for a,b in((153.942,154.292),(154.292,154.642),(154.642,154.942),(154.942,155.302)));gy=w.y(hx,F[1]);y=.145+.045*hop;ph=limp(T)*2;st=math.sin(math.pi*ph)
        fd=mix(1.,0.,ss(155.30,155.42,T));look_=A([fx,w.y(fx,F[1]),F[1]+.05])
        q=keys(T,(153.942,{**TIPTOE,'smile':-1.,'tilt':-.10}),(154.62,{**TIPTOE,'smile':-1.,'tilt':-.08}),(154.80,{**TIPTOE,'smile':-.2,'tilt':.0,'spike':.9}),(154.93,{**TIPTOE,'smile':-1.,'spike':1.35,'hands':A(_h(.175,.220,.06))},'out'),(155.30,{**TIPTOE,'smile':-1.,'tilt':.10}),(155.45,{**OHNO,'gaze':(0,-.9),'spike':1.2}));q['feet']=A(q['feet'])+A([[0,.045*max(st,0)*fd,.0],[0,.045*max(-st,0)*fd,.0]]);q['hands']=A(q['hands'])+A([[0,.035*st*fd,0],[0,-.035*st*fd,0]])
        P=posed(alive(q,T,.4,2.4),A([hx,gy+y,F[1]+.02]),FY-.30*(1 if T<154.9 else -1)*fd*ss(153.94,154.1,T) if T<154.80 or T>155.0 else FY+mix(-.30,.30,ss(154.80,155.0,T))*fd,look=look_,much=.85)
        s.put(T,P,friend=dict(x=fx,z=F[1],yaw=FY,floor=-.8,at=(1.62,-.30),look=P.out((0,.18,.0)),lean=0.,wag=-.55*mv*dr*-1 if False else .55*mv*(1 if dr>0 else -1)+.08*math.sin(T*5),droop=[.3*mv]*3),loose=[crumbs(T,t,A([x_,w.y(x_,F[1]),F[1]]),7,.012,.4,.5,.17,.7,seed=int(t*40)) for t,x_ in((154.55,X0-.1),(154.62,X0-.2),(154.70,X0-.33),(154.78,X0-.45),(155.14,X1+.08),(155.21,X1+.2),(155.28,X1+.33),(155.36,X1+.46))],key=.45,gaps=s.SUNNY)
        m=A([F[0]-.24,s.f[1],F[1]]);return s.go(m+mix((-.10,.78,1.62),(.0,.74,1.52),(T-s.a)/1.5),m+A([.01,.185,0]),44,T)
# ---------------------------------------------------------------- the present, a second time
class Big(C9):
    ex=.80;LIT_=[((.55,2.6),3.05,1.5),((.32,2.75),0.,1.05),((-1.2,-1.2),0.,1.3),((2.4,-.6),0.,1.4),((.6,-3.2),0.,1.5),((3.2,2.4),0.,1.2)]
    def setup(s):super().setup();w=s.w;s.t=stones(Tower(w.y,.55,2.6,.25));s.c=s.t.c;s.grass=fringe(s.t)
    def solid(s,high,wag=0.):c,a=s.t.frames(high,wag)[0];return join([s.t.pose(high,wag,moves=[((0,0,0),np.eye(3))]*3),moved(s.grass,c,rot(a))])
class shove2(Big):
    """one, two, three: the ground comes up to him and carries him off, over the flowers"""
    name,a,b='shove2',155.45,155.95
    def draw(s,T):
        w=s.w;up=lambda T:keys(T,(155.45,.10),(155.52,.24,'out'),(155.57,.27),(155.65,.95,'hit'),(155.73,1.04,'out'),(155.81,1.95,'hit'),(155.87,2.03,'out'),(155.95,3.05,'hit'));hi=up(T);lag=A([0,-.055*math.tanh((hi-up(T-.05))/.25),0]);at=s.t.top(hi)+A([0,.0,.10]);k=max(fall(T,t,.06) for t in(155.45,155.65,155.81))
        q=keys(T,(155.45,{**SIT,'squash':.70,'spike':1.4,'smile':-1.,'hands':A(_h(.170,.180,.04)),'gaze':(0,-.5)}),(155.60,{**SIT,'smile':-1.,'spike':1.0,'hands':A(_h(.150,.040,.05)),'gaze':(0,-.6)}),(155.95,{**SIT,'smile':-1.,'spike':.75,'hands':A(_h(.150,.030,.05)),'gaze':(0,-.4)}));q['squash']*=1-.16*k
        P=posed(alive(q,T,.4),at,FY-.1);s.put(T,P,far=[s.solid(hi)],loose=[crumbs(T,t,s.c+A([0,x,0]),60,.045,1.6,1.8,.62,.9,seed=j,ground=float(s.c[1])) for j,(t,x) in enumerate(((155.45,.05),(155.65,.4),(155.81,1.2)))],crush=[(s.c,.95*ss(155.40,155.46,T),0,3,.1,0)],key=.45,gaps=s.LIT_)
        return s.go(at+lag+mix((-.36,.40,1.32),(-.50,.50,1.50),(T-s.a)/.5),at+lag+A([.03,.095,0]),43,T)
class tower2(Big):
    """the best seat in the world, and the whole wood in the sun"""
    name,a,b='tower2',155.95,156.70
    def draw(s,T):
        w=s.w;hi=3.05-.05*settle(T,155.95,1,3,.2);at=s.t.top(hi)+A([0,0,.10]);q=keys(T,(155.95,{**SIT,'squash':.70,'spike':1.3,'smile':-.6}),(156.12,{**SIT,'smile':-.6,'gaze':(0,-.3)}),(156.34,{**SIT,'smile':-.7,'gaze':(-.6,-.5),'tilt':.10,'yaw':-.22}),(156.62,{**SIT,'smile':-.7,'gaze':(.6,-.6),'tilt':-.10,'yaw':.22}),(156.70,{**SIT,'smile':-.7,'gaze':(.6,-.6),'tilt':-.10,'yaw':.22}));P=posed(alive(q,T),at,-.35+q['yaw'])
        s.put(T,P,far=[s.solid(hi)],loose=[crumbs(T,155.95,s.c+A([0,2.9,0]),70,.05,1.7,1.2,.62,1.6,ground=float(s.c[1]))],key=1.3,gaps=s.LIT_)
        u=(T-s.a)/.75;return s.go(mix((-1.50,3.65,5.9),(-1.22,3.92,5.05),1-(1-u)**2.2),mix((.62,3.00,2.6),(.62,3.14,2.6),1-(1-u)**2.2),44,T,near=.3)
class tower22(Big):
    """a little earth trickles off the side, and this time he hears it. a hand on the moss. he turns his back to the sun, and jumps as high as he can"""
    name,a,b='tower22',156.70,158.65
    def draw(s,T):
        w=s.w;hi=3.05;top=s.t.top(hi);seat=top+A([-.02,0,.16]);j=max(0,min((T-158.16)/.49,1));y=4*.44*j*(1-j)*(j>0)
        SUN=(.75,.95);pat=max(fall(T,157.36,.05),fall(T,157.56,.05));hd=lambda y_,x_=.185:[(-.098,.060,.100),(x_,y_,.095)]
        q=keys(T,(156.70,{**SIT,'smile':-.3,'gaze':(0,-.1)}),(156.80,{**SIT,'smile':-.3,'spike':1.15,'gaze':(.7,-.1),'yaw':.10},'out'),(157.02,{**SIT,'gaze':(.85,-.55),'lean':.16,'tilt':-.16,'smile':-.6,'yaw':.25}),(157.18,{**SIT,'gaze':(.85,-.55),'lean':.16,'tilt':-.17,'smile':-.6,'yaw':.25,'hands':hd(.075)}),(157.27,{**SIT,'gaze':(.75,-.58),'lean':.17,'tilt':-.18,'smile':-.5,'yaw':.25,'hands':hd(.130)}),(157.36,{**SIT,'gaze':(.75,-.58),'lean':.18,'tilt':-.18,'smile':-.2,'yaw':.25,'hands':hd(.045)},'hit'),(157.46,{**SIT,'gaze':(.75,-.58),'lean':.17,'tilt':-.17,'smile':.1,'yaw':.25,'hands':hd(.095)}),(157.56,{**SIT,'gaze':(.75,-.58),'lean':.17,'tilt':-.17,'smile':.3,'yaw':.25,'hands':hd(.045)},'hit'),(157.70,{**SIT,'gaze':(.70,-.5),'lean':.14,'tilt':-.14,'smile':.5,'open':.75,'yaw':.2,'hands':hd(.045)}),(157.82,{**SIT,'gaze':SUN,'lean':-.05,'open':.70,'smile':.4,'yaw':.12}),(157.94,{**SIT,'gaze':SUN,'lean':-.05,'open':.85,'smile':.5,'yaw':.08}),(158.06,{**STAND,'gaze':(-.2,.0),'yaw':-.45,'spike':1.0,'smile':1.}),(158.16,{**CROUCH,'squash':.62,'hands':A(_h(.150,.030,-.02)),'gaze':(0,.3),'yaw':-.45}),(158.24,{**UP,'spike':1.25,'yaw':-.40},'out'),(158.42,{**UP,'hands':A(_h(.190,.250,.02)),'feet':A(_h(.085,.0,.09)),'gaze':(0,-.2),'yaw':-.38}),(158.65,{**SIT,'squash':1.0,'hands':A(_h(.165,.240,.02)),'spike':1.4,'smile':.6,'gaze':(0,-.4),'yaw':-.35},'hit'))
        P=posed(alive(q,T,.6,1.2),seat+A([0,y+.008,0])+(top-seat)*ss(158.16,158.6,T)*A([1,0,1]),FY+q['yaw'])
        e=s.c+A([.25,3.06,.45]);L=[crumbs(T,t,e+A([.03*math.sin(n*2),0,-.03*math.cos(n*3)]),8,.026,.30,.75,.06,1.3,seed=n,ground=float(s.c[1])) for n,t in enumerate((156.70,156.75,156.80,156.87,156.95,157.05,157.20,157.42,157.75))]+[crumbs(T,t,P.out(A([.185,.0,.10])),6,.010,.35,.4,.03,.5,seed=n) for n,t in enumerate((157.36,157.56))]
        s.put(T,P,far=[s.solid(hi)],loose=L,key=.5,gaps=s.LIT_)
        u=ss(156.7,158.2,T);return s.go(top+mix((-.42,.44,1.36),(-.36,.36,1.52),u)+A([0,.35*y,0]),top+mix((.09,.09,.10),(.0,.17,.05),u)+A([0,.80*y,0]),42,T,free=.10)
class giveup(Big):
    """he drops his bottom right in the middle. the top gives way, and the present goes back into the ground, one, two, three, with him on it"""
    name,a,b='giveup',158.65,159.95
    def draw(s,T):
        w=s.w;hi=keys(T,(158.65,3.05),(158.70,2.90,'out'),(158.80,2.86),(158.942,1.96,'hit'),(159.03,1.90,'out'),(159.302,.86,'hit'),(159.38,.80,'out'),(159.652,-.02,'hit'),(159.95,-.10));f=T>=159.652;top=s.t.top(max(hi,-.02));at=top-A([0,.02,0]);k=max(fall(T,t,.09) for t in(158.65,158.942,159.302,159.652));gd_=float(w.y(.55,2.6));at[1]=max(at[1],gd_+.006)
        q=keys(T,(158.65,{**SIT,'squash':.66,'spike':1.45,'hands':A(_h(.170,.150,.04)),'smile':.3}),(158.85,{**SIT,'hands':A(_h(.160,.030,.06)),'spike':1.35,'smile':.2,'gaze':(0,-.3)}),(159.60,{**SIT,'hands':A(_h(.160,.030,.06)),'spike':1.35,'smile':.2,'gaze':(0,-.2)}),(159.70,{**SIT,'squash':.78,'hands':A(_h(.150,.040,.07)),'spike':1.1,'smile':.0}),(159.95,{**SIT,'spike':.8,'smile':.0,'gaze':(-.5,-.1)}));q['squash']*=1-.26*k;fr_=max(ss(158.80,158.90,T)*(1-ss(158.925,158.942,T)),ss(159.05,159.22,T)*(1-ss(159.28,159.302,T)),ss(159.40,159.56,T)*(1-ss(159.63,159.652,T)));q['squash']*=1+.10*fr_;q['spike']+=.35*fr_;q['hands']=A(q['hands'])+A([[-.02*fr_,.07*fr_,0],[.02*fr_,.07*fr_,0]]);q['lift']+=.030*fr_          # weightless on the way, pressed flat at every stop
        P=posed(alive(q,T,.4),at,FY-.35*(1-ss(158.7,159.4,T)));u=.125;kp=1-ss(159.60,159.92,T);L=[crumbs(T,t,s.c+A([0,max(z,.02),0]),n,.045,1.7,1.8 if t<159.6 else 1.0,.6,li,seed=j,ground=gd_) for j,(t,z,n,li) in enumerate(((158.65,3.0,40,.8),(158.942,.1,60,.6),(159.302,.1,60,.4),(159.652,.05,46,.06)))]+[crumbs(T,159.652,s.c,110,.013,1.8,.8,.6,.22,seed=9,ground=gd_)]+[crumbs(T,t,s.c+A([sx*.5,z,sz*.5]),7,.034,.5,.6,.12,.5,seed=j,ground=gd_) for j,(t,z,sx,sz) in enumerate([(158.66+.05*n,3.05-1.05*max(0,(.05*n-.12)/.33),(1,-1,-.6,.8,-1,.2)[n%6],(.9,.3,1,-.5,-.8,1)[n%6]) for n in range(12)])]
        hh=[(158.942,.8),(159.302,.9),(159.652,1.)];r=pulse(T,hh,.86,heal=.20,stay=.08);r3=pulse(T,hh,1.25,heal=.15,stay=.02);s.put(T,P,far=[s.solid(hi)] if hi>-.095 else [],loose=L,crush=([(s.c,r,0,2,.08,0)] if r>.03 else [])+([(s.c,r3,r-.08,3,.12,0)] if r3>r+.05 else []),key=.5,gaps=s.LIT_)
        v=ss(158.65,159.65,T);sh=.03*max(settle(T,t) for t in(158.65,158.942,159.302,159.652));return s.go(at+mix((-.42,.55+sh,1.62),(-.25,.58+sh,1.42),v),at+A([.02,.10+sh,0]),42,T,lens=(.5,.95))
ALL=[catch,catch91,catch92,catchb,catchb2,catchb3,catchb4,nono,nono2,shove2,tower2,tower22,giveup]
BLOW=[(143.95,.06,8),(145.45,.05,6),(147.95,.05,7),(150.45,.05,6),(151.95,.06,8),(155.95,.07,10),(158.65,.06,8),(159.652,.05,8)]
