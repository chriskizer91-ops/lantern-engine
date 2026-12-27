"""act 9, wood C, full day. 143.95 to 159.95. the game of catch, and then he gives the present back."""
from kit8 import *
from kit8 import _h
from giant import Tower
from act6 import stones,fringe,laugh,awake,blocks,lawn,trim              # the same tower as in act 6, and his open laughing mouth
F=(.55,2.62)                                    # where his friend is in the game; the tower grows here too
L0=(.0,2.62)                                    # where he stands when he throws
LAY=dict(moss=(-.375,.205),cap=(-.325,-.125),feather=(-.555,.250))      # his things lie on the ground left of the hole: how far from its middle (right, front)
FY=.12
UPV=A([0,1.,0])
ROLL={**BALL,'open':1.,'hands':A(_h(.165,.075,.080)),'feet':A(_h(.095,.020,.095))}      # rolled up, claws beside him: under his mouth they look like fangs
DUCK={**CROUCH,'squash':.62,'spike':.10,'hands':A(_h(.088,.212,.030)),'feet':A(_h(.095,.0,.06)),'lean':.10,'gaze':A([0,.35]),'smile':.4,'open':.85}
HITS=[(143.95,1.),(144.15,.3),(145.45,1.),(146.45,.8),(146.65,.9),(147.95,1.),(148.15,.3),(149.302,.8),(150.45,1.),(150.65,.4),(151.95,1.25)]
def bits(w,T,c,r=.80,big=1.75,far=3.4):
    """everything is cubes: 3 cm near him, 6 cm further out, then 12. it jumps on every landing. when the floor goes (152.66) it heals, and the wood is itself again before the blades look at the sun (152.95)"""
    k4,k3,k2=1-ss(152.42,152.72,T),1-ss(152.50,152.84,T),1-ss(152.60,152.94,T)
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
        if P.jaw>.03:q['things']=[*q.get('things',()),laugh(P)]
        show(s.w,T_,P,**q);return C
    def lie(s,n,up=.0):
        """where one of his things lies on the ground, left of the hole"""
        x,z=F[0]+LAY[n][0],F[1]+LAY[n][1];return A([x,s.w.y(x,z)+.012+up,z])
    def lying(s,T,what=('moss','cap','feather')):
        """moss, cap and feather on the ground left of the hole, waiting for the game"""
        th=s.w.things;return [th.cushion(s.lie('moss'),.4)]*('moss' in what)+[th.cap(s.lie('cap'),R=rot(.8,.10,-.12))]*('cap' in what)+[th.feather(s.lie('feather',.016),R=rot(1.25,-.06,.05),T=T)]*('feather' in what)
    def inside(s,h,fl):
        """moss, cap and feather on the floor of the hole, as they lie there when he is not on them"""
        c=h['c']+h['up']*fl;return dict(moss=c+A([-.055,.0,.025]),cap=c+A([.050,.0,-.045]),feather=c+A([.03,.075,-.115]))
    def onhead(s,P):
        """the red cap sits on his head"""
        R=P.R@P.B;return s.w.things.cap(P.out(P.body((0,.222,-.006))),R=R/P.size)
    def inquills(s,P,T,tilt=.25):
        """the feather sticks up between his quills"""
        R=P.R@P.B@rot(0,-1.35,0)@rot(0,0,tilt);return s.w.things.feather(P.out(P.body((.055,.250,-.030)))+R@A([0,0,.095]),R=R,T=T,curl=.5)
# ---------------------------------------------------------------- the close one, twice: bump, duck, peep, and out to the left where his things are
FL=-.165                                        # how deep the floor of the hole lies while they play
def out_left(T,t0,t1,a,b,high=.10):
    """the hop out of the hole, to the left, to his things"""
    return arc(T,t0,t1,a,b,high)[0]
class catch(C9):
    """bump! it has caught him, everything is cubes. the blades duck and he ducks, in the same instant. both peep out. there on the left lie moss, cap and feather. he looks at them, and hops"""
    name,a,b='catch',143.95,144.65;sd=awake([(143.95,144.65)])
    def draw(s,T):
        w=s.w;t=s.a;d=T-t;h=w.fr.frame(*F,FY,deep=.15);fl=keys(d,(0.,-.03),(.11,-.110,'out'),(.20,-.095),(.34,-.095),(.44,-.055),(.70,-.12))
        q=keys(d,(0.,{**STAND,'squash':.74,'spike':1.45,'hands':A(_h(.175,.200,.05)),'gaze':(.0,.0)}),(.07,{**STAND,'squash':.84,'spike':1.3,'hands':A(_h(.170,.170,.06))}),(.20,{**DUCK,'gaze':(0.,.35)},'hit'),(.31,{**DUCK,'squash':.60}),(.36,{**DUCK,'squash':.76,'spike':.28,'hands':A(_h(.185,.150,.00)),'gaze':(.6,.2)}),(.39,{**CROUCH,'squash':.90,'spike':.6,'gaze':(.85,.08),'hands':A(_h(.180,.075,.05)),'yaw':.14}),(.43,{**STAND,'spike':.8,'gaze':(.85,.10),'hands':A(_h(.165,.080,.06)),'yaw':.14}),(.48,{**STAND,'spike':1.0,'gaze':(-1.,-.30),'yaw':-.30,'tilt':.06,'hands':A(_h(.170,.075,.05))}),(.54,{**CROUCH,'squash':.80,'spike':.9,'gaze':(-1.,-.35),'yaw':-.34,'tilt':.12,'hands':A(_h(.170,.060,.04))}),(.62,{**STAND,'squash':1.10,'spike':1.15,'gaze':(-.90,-.45),'yaw':-.34,'tilt':.24,'hands':[(-.205,.190,.06),(.150,.110,.03)],'feet':A(_h(.080,-.005,.02))},'out'),(.70,{**CROUCH,'squash':.84,'spike':1.1,'gaze':(-.2,-.5),'yaw':.25,'tilt':.0,'hands':A(_h(.150,.080,.10))}))
        dr=keys(d,(0.,.10),(.07,.25),(.20,1.,'hit'),(.33,1.),(.45,.10,'out'),(.70,.0));P0=h['c']+h['up']*(fl+.004);P=posed(alive(q,T,.4,s.sd),P0 if d<.54 else out_left(d,.54,.70,h['c']+h['up']*(-.075),s.l),FY+q['yaw'])
        s.put(T,P,friend=s.fr(floor=fl,droop=[dr,min(dr*1.05,1),dr*.95],wag=.35*math.sin(d*40)*ss(.36,.44,d)*(1-ss(.5,.6,d))*.6,look=P.out(P.body((0,.19,.06))) if d>.34 else None),things=s.lying(T),crush=bits(w,T,s.f),loose=[burst(T,t,h['c'],55,.036,1.2,2.0),burst(T,t,h['c'],50,.014,1.2,1.8,seed=3),crumbs(T,t+.56,h['c'],12,.024,.5,.8,.12,.6)],key=.45,gaps=s.SUNNY)
        k=.014*settle(T,t);p=A([-.17*ss(.50,.70,d),0,0]);return s.go(s.f+mix((-.39,.62+k,1.36),(-.34,.58,1.26),d/.7)+p,s.f+A([-.085,.075+k,0])+p,38,T)
class catchb(C9):
    """bump, and again. this time he knows: one eye on the blades, he is down before they are, and giggles. then out to the left once more"""
    name,a,b='catchb',147.95,148.65;sd=awake([(147.95,148.65)])
    def draw(s,T):
        w=s.w;t=s.a;d=T-t;h=w.fr.frame(*F,FY,deep=.17);k0=fall(T,t,.06);fl=FL-.035*k0+.02*settle(T,t+.05)
        q=keys(d,(0.,{**STAND,'squash':.72,'spike':1.45,'hands':A(_h(.175,.200,.05)),'gaze':(.4,.0)}),(.05,{**CROUCH,'squash':.84,'spike':1.0,'hands':A(_h(.185,.170,.04)),'gaze':(.95,.05),'yaw':.10,'smile':1.}),(.105,{**DUCK,'squash':.60,'gaze':(1.,.15),'yaw':.10,'smile':1.,'open':1.},'hit'),(.27,{**DUCK,'squash':.62,'gaze':(1.,.12),'yaw':.12,'smile':1.,'open':1.}),(.335,{**STAND,'squash':.96,'spike':.95,'gaze':(.95,-.05),'hands':A(_h(.170,.085,.06)),'yaw':.18,'jaw':.0},'out'),(.48,{**STAND,'squash':.96,'spike':.95,'gaze':(.95,-.05),'hands':A(_h(.170,.085,.06)),'yaw':.18}),(.520,{**CROUCH,'squash':.80,'spike':.9,'gaze':(-.95,-.10),'yaw':-.30,'tilt':.12,'hands':A(_h(.170,.060,.04))}),(.61,{**STAND,'squash':1.10,'spike':1.15,'gaze':(-.6,-.1),'yaw':-.20,'tilt':.22,'hands':[(-.205,.190,.06),(.150,.110,.03)],'feet':A(_h(.080,-.005,.02))},'out'),(.70,{**STAND,'hands':A(_h(.150,.200,.09)),'spike':1.1,'gaze':(.1,.3),'yaw':.55}))
        q['squash']*=1+.05*math.sin(2*math.pi*9*d)*ss(.31,.36,d)*(1-ss(.46,.50,d));q['open']=min(q['open'],1-.42*ss(.31,.40,d)*(1-ss(.47,.52,d)))          # giggling
        dr=keys(d,(0.,.10),(.07,.20),(.13,.10),(.20,1.,'hit'),(.36,1.),(.48,.08,'out'),(.70,.0));P0=h['c']+h['up']*keys(d,(0.,-.045),(.07,-.090,'out'),(.20,-.082),(.30,-.082),(.40,-.070),(.55,-.085));P=posed(alive(q,T,.4,s.sd),P0 if d<.52 else out_left(d,.52,.70,P0,s.l,.045),FY+q['yaw']);I=s.inside(h,fl);th=w.things
        s.put(T,P,friend=s.fr(floor=fl,droop=[dr,min(dr*1.05,1),dr*.95],wag=.35*math.sin(d*40)*ss(.40,.47,d)*(1-ss(.56,.66,d)),look=P.out(P.body((0,.19,.06)))),things=[th.cushion(I['moss'],.4),th.cap(I['cap'],R=rot(.6,.1,.12))]+([th.feather(I['feather'],R=rot(.75,-.5,.1),T=T)] if d>.56 else []),crush=bits(w,T,s.f),loose=[burst(T,t,h['c'],50,.036,1.2,2.0),burst(T,t,h['c'],50,.014,1.2,1.8,seed=3),crumbs(T,t+.55,h['c'],12,.024,.5,.8,.12,.6)],key=.45,gaps=s.SUNNY)
        k=.014*settle(T,t);z=ss(.48,.77,d);p=A([-.38*z,.03*z,.12*z]);return s.go(s.f+mix((.42,.53+k,1.06),(.39,.53,1.04),d/.7)+p,s.f+A([.045,.070+k,0])+p*A([1,1,0]),38,T)
# ---------------------------------------------------------------- one on this side, one on that side
class catch91(C9):
    """he throws it his things: moss, cap, feather. a hop, laughing, and himself after them"""
    name,a,b='catch91',144.65,145.45
    def him(s,T):
        w=s.w;h=w.fr.frame(*F,FY,deep=.17);y=.80;lip=h['c']-h['x']*1.10+h['z']*.1+A([0,.03,0]);inn=h['c']+A([0,-.17,0])
        q=keys(T,(144.65,{**CROUCH,'squash':.80,'lean':.24,'gaze':(.4,-.5),'hands':[(.030,.060,.165),(.175,.075,.110)]}),(144.70,{**STAND,'lean':.06,'hands':[(-.120,.165,.140),(.160,.215,.130)],'gaze':(.0,.1)},'out'),(144.76,{**CROUCH,'squash':.88,'lean':.10,'hands':[(-.165,.090,.05),(.205,.050,.085)],'gaze':(.4,-.3)}),(144.81,{**STAND,'lean':.08,'hands':[(-.170,.120,.03),(.170,.200,.140)]},'hit'),(144.875,{**CROUCH,'squash':.86,'lean':.12,'hands':[(-.185,.030,.130),(.160,.110,.120)],'gaze':(-.6,-.4)}),(144.915,{**STAND,'lean':-.04,'hands':[(-.185,.285,-.04),(.155,.090,.100)],'gaze':(0,.1)}),(144.95,{**STAND,'lean':.14,'hands':[(-.150,.310,.04),(.150,.080,.09)],'gaze':(0,.1)},'hit'),(145.01,{**STAND,'lean':.22,'hands':[(-.165,.120,.13),(.150,.070,.07)],'gaze':(0,.1)},'out'),(145.08,{**CROUCH,'lean':.20,'squash':.72,'hands':A(_h(.170,.040,-.02))}),(145.17,{**UP,'lean':.12,'spike':1.1,'jaw':1.},'out'),(145.31,{**CROUCH,'squash':.86,'hands':A(_h(.175,.140,.0)),'gaze':(0,-.2),'jaw':.75},'hit'),(145.38,{**UP,'gaze':(0,-.1),'jaw':1.},'out'),(145.45,{**SIT,'hands':A(_h(.170,.270,.02)),'spike':1.3,'jaw':.8}))
        if T<145.13:at=s.l.copy()
        elif T<145.31:at,_=arc(T,145.13,145.31,s.l,lip,.085)
        else:at,_=arc(T,145.31,145.45,lip,inn,.055)
        return posed(alive(q,T,.4),at,y-(.55)*ss(145.31,145.45,T)),h,lip,inn
    def draw(s,T):
        w=s.w;P,h,lip,inn=s.him(T);y=.80;fl=-.50-.03*max(fall(T,t,.08) for t in(144.98,145.12,145.34))+.33*ss(145.2,145.42,T);th=w.things;X=[]
        p,u=arc(T,144.65,144.98,s.lie('moss',.02),inn+A([-.04,0,.02]),.13);X.append(th.cushion(p,R=rot(.4,-u*3.6,.3*u)))
        hold=ss(144.735,144.775,T);hr=lambda Q:Q.out(Q.hands[1])+A([0,-.03,0]);p,u=arc(T,144.81,145.12,mix(s.lie('cap'),hr(P),hold) if T<144.81 else hr(s.him(144.81)[0]),inn+A([.05,.05,-.03]),.15);X.append(th.cap(p,R=rot(.8,.10*(1-hold)-u*6.3,-.12*(1-hold))))
        hold=ss(144.865,144.90,T);hl=lambda Q:Q.out(Q.hands[0])+A([.02,.05,-.02]);p,u=arc(T,144.95,145.27,mix(s.lie('feather',.016),hl(P),hold) if T<144.95 else hl(s.him(144.95)[0]),inn+A([.06,.10,-.10]),.22);X.append(th.feather(p,R=rot(mix(1.25,y+.3*math.sin(u*5),hold),mix(-.06,-.45,hold)+u*.9,.05*(1-hold)+.4*math.sin(u*6)),T=T))
        s.put(T,P,friend=s.fr(floor=fl,look=P.out((0,.2,0)),wag=.4*math.sin(T*23)),things=X,crush=bits(w,T,(s.f+s.l)/2),loose=[crumbs(T,144.65,s.l,12,.026,.5,.8,.08,.6),crumbs(T,145.13,s.l,14,.03,.6,.9,.06,.7),crumbs(T,145.31,lip,14,.03,.5,.9,.06,.7)]+[crumbs(T,t,inn,7,.022,.35,1.6,.1,.7,seed=j,ground=float(s.f[1])) for j,t in enumerate((144.98,145.12,145.34))],key=.45,gaps=s.SUNNY)
        m=(s.f+s.l)/2;u=(T-s.a)/.8;return s.go(m+mix((.10,.80,1.58),(.16,.76,1.48),u),m+A([.035,.125,0]),39,T)
# ---------------------------------------------------------------- the trampoline
class catch92(C9):
    """bump. it throws him up with all his things, bump, bump, and higher still, head over heels"""
    name,a,b='catch92',145.45,147.95
    N=(145.45,146.45,146.65,147.95);H=(.56,.055,.66)
    def draw(s,T):
        w=s.w;h=w.fr.frame(*F,FY,deep=.17);y,p,i,u=tramp(T,s.N,s.H);fl=-.02+dip(T,s.N[:3],.05)+(FL+.02)*ss(147.0,147.6,T);dp=.30*ss(0,.25,u)*(1-ss(.72,.98,u))*(s.H[min(i,2)]>.2);at=h['c']+A([.05*math.sin(T*2.2)*(1-ss(147.6,147.9,T)),fl+y+.004+.072*ss(147.0,147.6,T),.03*(1-ss(147.6,147.9,T))])
        q=keys(T,(145.45,{**SIT,'squash':.66,'spike':1.4,'hands':A(_h(.180,.160,.03)),'jaw':.8}),(145.56,{**CROUCH,'spike':1.1,'hands':A(_h(.170,.05,.03)),'jaw':.4}),(145.70,{**UP,'spike':1.35},'out'),(146.00,{**UP,'hands':A(_h(.215,.215,.03)),'feet':A(_h(.115,.0,.06)),'gaze':(-.5,.2)}),(146.30,{**FALL,'smile':1.,'gaze':(.4,-.2)}),(146.45,{**SIT,'squash':.70,'hands':A(_h(.170,.180,.03)),'spike':1.3},'hit'),(146.55,{**SIT,'hands':A(_h(.170,.200,.03)),'spike':1.1}),(146.65,{**CROUCH,'squash':.62,'hands':A(_h(.170,.050,.04)),'spike':1.2},'hit'),(146.74,{**CROUCH,'squash':.70,'hands':A(_h(.160,.04,.0))}),(146.88,{**UP,'spike':1.3},'out'),(147.05,{**ROLL,'spike':1.}),(147.50,{**ROLL,'spike':1.}),(147.66,{**UP,'hands':A(_h(.215,.215,.03)),'feet':A(_h(.115,.0,.06)),'gaze':(0,-.3)},'out'),(147.95,{**STAND,'squash':1.06,'hands':A(_h(.180,.240,.05)),'spike':1.3}))
        pitch=2*math.pi*ss(146.98,147.60,T);q['pitch']=q['pitch']+pitch;P=posed(alive(q,T,.4,1.3),at,FY+.10*math.sin(T*3));th=w.things;X=[]
        G=[A([F[0]+x,w.y(F[0]+x,F[1]+z)+.022,F[1]+z]) for x,z in((-.33,.12),(.30,.27),(-.20,-.30))];b0=h['c']+A([0,-.05,0]);I=s.inside(h,min(fl-dp,-.12));I=[I['moss'],I['cap'],I['feather']]
        for j,(t0,t1,t2,t3,hi,hj) in enumerate(((145.48,146.36,146.68,147.85,.46,.68),(145.50,146.42,146.70,147.88,.50,.66),(145.54,146.52,146.72,147.91,.66,.72))):
            if T<t2:pp,v=arc(T,t0,t1,b0,G[j],hi)
            else:pp,v=arc(T,t2,t3,G[j],I[j],hj)
            sw=math.sin(math.pi*v)*(T<t1 or T>t2)
            X.append(th.cushion(pp,R=rot(j,v*6.28,.6*sw)) if j==0 else th.cap(pp,R=rot(.5,-v*6.28,.5*sw)) if j==1 else th.feather(pp,R=rot(1.2+v*2,-.5*(v if T>t2 else 0)+.5*sw*math.sin(v*9),.7*sw*math.sin(v*7)),T=T))
        s.put(T,P,friend=s.fr(floor=min(fl-dp,-.02),look=P.out((0,.15,0)),wag=.45*math.sin(T*19)*(1-p),droop=[.5*p]*3),things=X,crush=bits(w,T,s.f),loose=[burst(T,t,h['c'],46 if j!=1 else 26,.046,1.3,2.3,seed=j) for j,t in enumerate(s.N[:3])]+[burst(T,t,h['c'],40,.014,1.2,1.9,seed=j+5) for j,t in enumerate(s.N[:3])]+[crumbs(T,t,h['c'],7,.020,.4,1.2,.12,.6,seed=j+9,ground=float(s.f[1])) for j,t in enumerate((147.82,147.85,147.88))],key=.45,gaps=s.SUNNY)
        up=.74*max(y-.06,0)*(1-.42*ss(147.36,147.70,T));k=.016*sum(settle(T,t,z) for t,z in zip(s.N,(1,.6,1)) if T>=t);return s.go(s.f+A([.16,.68+k+up*.6,1.56]),s.f+A([.02,.16+k+up*1.0,0]),45,T)
class catchb2(C9):
    """now it throws them back: moss, cap, feather. the cap lands on his head, the feather between his quills. he hops in"""
    name,a,b='catchb2',148.65,149.302
    def draw(s,T):
        w=s.w;h=w.fr.frame(*F,FY,deep=.17);y=.75;fl=FL+.09*max((fall(T,t,.07)*min((T-t)/.03,1) if T>=t else swell(T,t,.05)*.3) for t in(148.65,148.81,148.95));lip=h['c']-h['x']*1.10+h['z']*.1+A([0,.03,0]);inn=h['c']+A([0,-.15,0])
        q=keys(T,(148.65,{**STAND,'hands':A(_h(.150,.200,.09)),'spike':1.1,'gaze':(.1,.3)}),(148.90,{**STAND,'hands':A(_h(.110,.115,.165)),'gaze':(0,.0),'lean':-.10}),(148.96,{**STAND,'squash':.90,'hands':A(_h(.088,.075,.150)),'lean':-.12,'spike':.8,'gaze':(.1,.7)},'hit'),(149.07,{**STAND,'hands':A(_h(.088,.075,.150)),'gaze':(.1,.6),'spike':.7}),(149.11,{**STAND,'squash':.80,'hands':A(_h(.092,.065,.145)),'gaze':(0,.2),'spike':.7},'hit'),(149.14,{**CROUCH,'hands':A(_h(.095,.070,.145)),'spike':.7}),(149.20,{**STAND,'squash':1.08,'hands':A(_h(.095,.090,.150)),'spike':.9,'lean':.1},'out'),(149.302,{**SIT,'hands':A(_h(.105,.100,.150)),'spike':1.1}))
        if T<149.14:at=s.l.copy()
        else:at,_=arc(T,149.14,149.302,s.l,inn,.17)
        I=s.inside(h,FL);P=posed(alive(q,T,.3),at,y-.5*ss(149.14,149.30,T));th=w.things;X=[];hug=P.out(P.body((0,.040,.135)))
        p,u=arc(T,148.65,148.94,I['moss'],hug,.24);X.append(th.cushion(p,R=rot(.4,6.283-u*6.283,.5*math.sin(math.pi*u)),size=1-.14*u))
        if T<149.09:p,u=arc(T,148.81,149.09,I['cap'],P.out(P.body((0,.222,-.006))),.26);X.append(th.cap(p,R=rot(mix(.6,y,u),.1*(1-u),.12*(1-u))@rot(0,0,6.283*(1-u))))
        else:X.append(s.onhead(P))
        if T<149.16:p,u=arc(T,148.95,149.16,I['feather'],P.out(P.body((.075,.30,-.05))),.20);X.append(th.feather(p,R=rot(y+1.6*(1-u),-1.35*u-.4*(1-u),0)@rot(0,0,.5*u),T=T))
        else:X.append(s.inquills(P,T,.50))
        s.put(T,P,friend=s.fr(floor=fl,look=P.out((0,.2,0)),wag=.4*math.sin(T*23)),things=X,crush=bits(w,T,(s.f+s.l)/2),loose=[crumbs(T,t,inn+A([0,.05,0]),9,.024,.4,2.0,.1,.7,seed=j,ground=float(s.f[1])) for j,t in enumerate((148.65,148.81,148.95))]+[crumbs(T,149.14,s.l,14,.03,.6,.9,.06,.7)],key=.45,gaps=s.SUNNY)
        m=(s.f+s.l)/2;u=(T-s.a)/.65;v=.07*ss(149.10,149.24,T);return s.go(m+mix((.10,.80,1.58),(.16,.76,1.50),u)+A([0,v,.04]),m+A([.045,.155+v,0]),39,T)
class catchb3(C9):
    """up, up, with the cap on his head and the feather in his quills, over the whole sunny wood. the happiest second"""
    name,a,b='catchb3',149.302,150.45
    def draw(s,T):
        w=s.w;h=w.fr.frame(*F,FY,deep=.17);N=(149.302,150.45);fl=-.02+dip(T,N,.05);y,p,i,u=tramp(T,N,(.94,0),.07);dp=.30*ss(0,.25,u)*(1-ss(.72,.98,u));at=h['c']+A([-.05,fl+y+.004,.06+.15*math.sin(math.pi*u)])
        q=keys(T,(149.302,{**SIT,'squash':.70,'hands':A(_h(.120,.110,.14)),'spike':1.2}),(149.38,{**CROUCH,'hands':A(_h(.150,.05,.05))}),(149.52,{**UP,'spike':1.3,'jaw':.6},'out'),(149.72,{**UP,'hands':A(_h(.225,.200,.03)),'feet':A(_h(.115,.0,.07)),'open':.95,'tilt':.10,'jaw':1.}),(150.05,{**UP,'hands':A(_h(.225,.215,.03)),'feet':A(_h(.120,.01,.08)),'open':.60,'tilt':-.12,'jaw':1.}),(150.30,{**FALL,'smile':1.,'gaze':(0,-.2),'jaw':.7}),(150.45,{**FALL,'smile':1.,'gaze':(0,-.1),'jaw':.4}))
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
        dp=.30*(ss(.05,.25,u)*(1-ss(.75,.98,u)) if i==1 else 2.2*ss(152.05,152.40,T) if i==2 else 0.)
        c=mix(g0,s.f,ss(0,1,u) if i==1 else (0. if i<1 else 1.));at=A([c[0],w.y(c[0],c[2])+fl+y+.004,c[2]]);h=w.fr.frame(x[0],x[1],FY,deep=.17)
        q=keys(T,(150.45,{**SIT,'squash':.66,'spike':1.4,'hands':A(_h(.180,.170,.03))}),(150.57,{**SIT,'hands':A(_h(.175,.190,.03)),'spike':1.1}),(150.70,{**SIT,'squash':.92,'hands':A(_h(.150,.050,.05)),'spike':.8,'open':.7}),(150.86,{**SIT,'hands':A(_h(.150,.050,.05)),'open':.6,'tilt':.06}),(150.95,{**CROUCH,'squash':.74}),(151.10,{**UP,'tilt':-.25,'spike':1.2},'out'),(151.40,{**UP,'hands':A(_h(.225,.200,.03)),'feet':A(_h(.115,.0,.07)),'tilt':-.30,'gaze':(.3,-.4)}),(151.72,{**FALL,'smile':.6,'gaze':(.2,-.6),'tilt':-.1}),(151.95,{**SIT,'squash':.62,'spike':1.45,'hands':A(_h(.180,.170,.03))},'hit'),(152.06,{**CROUCH,'squash':.72,'hands':A(_h(.150,.060,.03))}),(152.22,{**UP,'spike':1.3},'out'),(152.66,{**UP,'hands':A(_h(.200,.235,.03)),'spike':1.1}))
        P=posed(alive(q,T,.4,1.5),at,FY+.1);th=w.things;X=[];b=h['c']+A([0,-.09-dp,0])
        for j,(xx,zz,hh) in enumerate(((-.25,.04,.36),(.27,.02,.40),(.10,-.15,.56))):
            K=((150.50,151.25),(151.99,152.44+.035*j));v=0.;k=0;off=0.
            for a0,a1 in K:
                if a0<=T:v=min((T-a0-.03*j)/(a1-a0),1);v=max(v,0)
            sw=math.sin(math.pi*v);off=(-.10,.15,.02)[j]*(1-v)**1.5*(T>151.95);pp=(b if T<151.95 else h['c']+A([0,-.06,0]))+A([xx*sw+.05*(j-1)+off,4*hh*v*(1-v)+.02*j,zz*sw])
            if T>K[1][1]+.03*j:e_=T-K[1][1]-.03*j;pp[1]-=2.2*e_+4.9*e_*e_                         # and on down, into the dark
            if T<151.5 and j:pp,v=arc(T,150.50,151.24+.03*j,g0+(A([.0,.17,-.01]) if j==1 else A([.05,.27,-.03])),b+A([.06*(j-1),.03,0]),.30+.10*j);pp=pp+A([.26*math.sin(math.pi*v)*(1 if j==1 else -.4),0,-.05*math.sin(math.pi*v)])          # they fly off his head
            if T<150.50 and j:X.append(s.onhead(P) if j==1 else s.inquills(P,T,.4));continue
            X.append(th.cushion(pp,R=rot(j,v*6.28,.6*sw)) if j==0 else th.cap(pp,R=rot(.5,(-v if T>151.5 else v)*6.28,.5*sw)) if j==1 else th.feather(pp,R=rot(1.2+v*2,.5*math.sin(v*9),.7*math.sin(v*7)),T=T))
        L=[burst(T,150.45,g0,50,.042,1.3,2.2),burst(T,151.95,s.f,80,.048,1.8,2.7,1.1),burst(T,151.95,s.f,60,.015,1.7,2.4,1.,seed=5)]+[crumbs(T,t,A([mix(G,F,z)[0],w.y(*mix(G,F,z)),mix(G,F,z)[1]]),9,.022,.5,.9,.16,.6,seed=int(t*50)) for t,z in zip((151.12,151.2,151.28,151.36,151.44,151.55,151.66,151.8),(.08,.2,.33,.48,.62,.78,.92,.99))]
        s.put(T,P,friend=dict(x=x[0],z=x[1],yaw=FY,floor=fl-dp,cubes=.029,at=(1.62,-.30),lean=mv,look=P.out((0,.15,0)),wag=.40*math.sin(T*19)*(1-p)-.5*mv,droop=[.35*mv]*3),things=X,crush=bits(w,T,mix(g0,s.f,.5),1.0,2.0),loose=L,key=.45,gaps=s.SUNNY)
        m=A([mix(c[0],x[0],.4),s.f[1],G[1]]);k=.02*settle(T,150.45)+.03*settle(T,151.95);yy=max(y-.05,0);return s.go(m+A([.22-.12*(T-s.a)/2.2,.72+k+.35*yy,1.74]),m+A([.03,.16+k+.52*yy,0]),45,T)
# ---------------------------------------------------------------- no, no, no
def motes_in(T,foot,d,k,n=150,r=.17,high=1.25):
    """golden dust that floats in a beam of sun: foot, where it comes from (d), how bright k"""
    if k<=0:return None
    q=np.random.default_rng(21).random((n,7));u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);v=np.cross(u,d);a=q[:,0]*6.283+T*(q[:,1]-.5)*.8;l=((q[:,2]-T*(.02+.05*q[:,3]))%1.)*high;x=A(foot)+d*l[:,None]+(u*np.cos(a)[:,None]+v*np.sin(a)[:,None])*(r*np.sqrt(q[:,4]))[:,None];s_=(.0030+.0060*q[:,5]**2)*k*np.minimum(1,np.minimum(l,high-l)*9);o=blocks(x,s_,q[:,1:4]*6+T,np.tile(A([.9,.65,.3]),(n,1)));o[:,15:18]=A([3.4,2.3,.95])*(.5+.5*np.random.default_rng(3).random((len(o),1)));return o
BEAM=A([.98,.30,-.62])                           # where the warm light falls in, upper right behind them, seen from his friend
class nono(C9):
    """he hangs in the air. on the upper right a warm beam falls into the wood. the blades look at it, then at him: up there? he knows this. last time it was gone afterwards. he shakes his head, eyes shut, stops, looks wide at them, and shakes it again: no, no. the blades hang their tips: oh. and the beam goes out again"""
    name,a,b='nono',152.66,153.942;sd=awake([(152.66,153.942)])
    def draw(s,T):
        w=s.w;h=w.fr.frame(*F,FY,deep=.8);y=.262+.018*math.sin((T-152.66)*4.2)-.06*ss(153.4,153.94,T);sunp=s.f+BEAM*1.4;k=ss(152.75,153.10,T)*(1-.72*ss(153.45,153.94,T));z,shut=0.,0.
        for t0,t1,e_ in((153.302,153.602,0.),(153.672,153.964,.022)):          # one shake to the left and to the right, twice, each on a step of the shuffle. between them he looks at the blades, wide
            if t0<T<t1:z=math.sin(2*math.pi*(T-t0)/(t1-t0))
            shut=max(shut,ss(t0-.02,t0+.055,T)*(1-ss(t1-e_-.055,t1-e_+.02,T)))
        f=A(_h(.085,-.02,.03));up=A(_h(.200,.190,.055))
        q=keys(T,(152.66,{**UP,'hands':A(_h(.200,.235,.03)),'spike':1.1}),(152.82,{**STAND,'hands':A(_h(.190,.170,.04)),'feet':f,'gaze':(.35,-.6)}),(152.96,{**STAND,'hands':A(_h(.185,.130,.05)),'feet':f,'gaze':(.45,-.7),'smile':.6}),(153.06,{**STAND,'hands':A(_h(.180,.110,.05)),'feet':f,'gaze':(.95,.55),'yaw':.30,'smile':.2}),(153.19,{**STAND,'hands':A(_h(.180,.110,.05)),'feet':f,'gaze':(.95,.55),'yaw':.30,'smile':-.3}),(153.27,{**STAND,'hands':A(_h(.180,.130,.06)),'feet':f,'gaze':(.45,-.65),'smile':-1.,'spike':1.3},'hit'),(153.38,{**STAND,'hands':up,'feet':f,'gaze':(.35,-.55),'smile':-1.,'spike':1.25}),(153.94,{**STAND,'hands':up,'feet':f,'gaze':(.20,-.35),'smile':-1.,'spike':1.15}))
        q['hands']=A(q['hands'])+A([[.028*z,.012*abs(z),0],[.028*z,.012*abs(z),0]]);q=alive(q,T,.6,s.sd);q['open']=q['open']*(1-.90*shut)
        P=posed(q,h['c']+A([0,y,.02]),FY-.05+q['yaw']-.66*z)
        kb=ss(152.92,153.02,T)*(1-ss(153.20,153.30,T));lk=sunp if 152.93<T<153.24 else P.out(P.body((0,.19,.05)));sn=w.S.sun;e=s.f+BEAM
        s.put(T,P,friend=dict(x=F[0],z=F[1],yaw=FY,floor=-.8,at=(1.62,-.30),cubes=.029 if T<152.78 else .015 if T<152.92 else 0.,look=lk,droop=[max(.34*kb,x*ss(153.38+d,153.70+d,T)) for x,d in((.52,.0),(.62,.05),(.56,.10))],wag=.05*math.sin(T*3)-.22*kb+.22*math.sin(T*24)*ss(153.20,153.27,T)*(1-ss(153.32,153.46,T))),crush=bits(w,T,s.f),key=.45,gaps=s.SUNNY+[((F[0]+BEAM[0]+.05,F[1]+BEAM[2]),.35,.02+.62*k)],more=[(e+A([.22,.36,-.05]),.22,A([3.2,2.2,1.0])*k*.42,1.)]*(k>0),loose=[motes_in(T,e+A([-.16,-.30,.05]),A(list(sn)),k)])
        return s.go(s.f+mix((-.24,.74,1.44),(-.16,.70,1.30),(T-s.a)/1.28),s.f+A([.085,.272,0]),43,T)
def into(c,x):
    """crumbs that lie where the hole now is, have fallen in"""
    if len(c)==0:return c
    a,b=c[:,0]-x,c[:,2]-F[1];k,m=math.cos(FY),math.sin(FY);return c[~((np.abs(a*k-b*m)<.185)&(np.abs(a*m+b*k)<.185))]
class nono2(C9):
    """he tiptoes out of the way, on nothing. it slides under him. he tiptoes back. it slides back"""
    name,a,b='nono2',153.942,155.45
    def draw(s,T):
        w=s.w;X0,X1=F[0],F[0]-.52;hx=keys(T,(153.942,X0),(154.292,X0-.20),(154.642,X0-.42),(154.80,X1),(154.942,X1+.02),(155.302,X0-.10),(155.44,X0));fx=keys(T,(154.46,X0),(154.86,X1,'soft'),(155.06,X1),(155.42,X0));mv=min(ss(154.46,154.56,T)*(1-ss(154.78,154.88,T))+ss(155.06,155.14,T)*(1-ss(155.34,155.42,T)),1);dr=1 if T<154.95 else -1
        hop=max(math.sin(math.pi*min(max((T-a)/(b-a),0),1)) for a,b in((153.942,154.292),(154.292,154.642),(154.642,154.942),(154.942,155.302)));gy=w.y(hx,F[1]);y=.145+.045*hop;ph=limp(T)*2;st=math.sin(math.pi*ph)
        fd=mix(1.,0.,ss(155.30,155.42,T));look_=A([fx,w.y(fx,F[1]),F[1]+.05])
        q=keys(T,(153.942,{**TIPTOE,'smile':-1.,'tilt':-.10}),(154.62,{**TIPTOE,'smile':-1.,'tilt':-.08}),(154.80,{**TIPTOE,'smile':-.2,'tilt':.0,'spike':.9}),(154.93,{**TIPTOE,'smile':-1.,'spike':1.35,'hands':A(_h(.175,.220,.06))},'out'),(155.30,{**TIPTOE,'smile':-1.,'tilt':.10}),(155.45,{**OHNO,'gaze':(0,-.9),'spike':1.2,'hands':A(_h(.165,.165,.07))}));q['feet']=A(q['feet'])+A([[0,.045*max(st,0)*fd,.0],[0,.045*max(-st,0)*fd,.0]]);q['hands']=A(q['hands'])+A([[0,.035*st*fd,0],[0,-.035*st*fd,0]])
        P=posed(alive(q,T,.4,2.4),A([hx,gy+y,F[1]+.02]),FY-.30*(1 if T<154.9 else -1)*fd*ss(153.94,154.1,T) if T<154.80 or T>155.0 else FY+mix(-.30,.30,ss(154.80,155.0,T))*fd,look=look_,much=.85)
        s.put(T,P,friend=dict(x=fx,z=F[1],yaw=FY,floor=-.8,at=(1.62,-.30),look=P.out((0,.18,.0)),lean=0.,wag=-.55*mv*dr*-1 if False else .55*mv*(1 if dr>0 else -1)+.08*math.sin(T*5),droop=[.3*mv]*3),loose=[into(crumbs(T,t,A([x_,w.y(x_,F[1]),F[1]]),7,.012,.4,.5,.17,.7,seed=int(t*40)),fx) for t,x_ in((154.55,X0-.1),(154.62,X0-.2),(154.70,X0-.33),(154.78,X0-.45),(155.14,X1+.08),(155.21,X1+.2),(155.28,X1+.33),(155.36,X1+.46))],key=.45,gaps=s.SUNNY)
        m=A([F[0]-.24,s.f[1],F[1]]);return s.go(m+mix((-.10,.93,1.56),(.0,.89,1.47),(T-s.a)/1.5),m+A([.01,.165,0]),44,T)
# ---------------------------------------------------------------- the present, a second time
def rooted(w,T,at,yaw,sink=(0,0,0),look=None,wag=0.,size=1.25,droop=(0,0,0)):
    """only the three blades, standing at a place (x,y,z), as on the first tower. sink: how far each one has gone down into the moss (metres)"""
    v,f,_=w.fr.pose(at[0],at[2],yaw,floor=0.,only=True,extra=float(at[1]-w.fr.y(at[0],at[2])),at=(0.,0.),size=size,look=look,wag=wag,droop=droop,T=T);v=v.copy();n=len(v)//3
    for j in range(3):v[j*n:(j+1)*n,1]-=sink[j]
    return v,f
def ring_out(T,t0,c,eye,n,r0,speed,size,seed=0,spin=5.):
    """a wide ring of big cubes thrown outward, all at once. those that fly toward the lens stay low, so that the ring opens round the tower and he on top stays free"""
    t=T-t0+1/45
    if t<=0:return None
    q=np.random.default_rng(seed).random((n,9));a=(np.arange(n)+.6*q[:,0])/n*6.283;d=np.stack([np.cos(a),0*a,np.sin(a)],1);v=A(eye,float)-c;v[1]=0;v/=np.linalg.norm(v);fr=d@v;go=r0+speed*(.80+.40*q[:,1])*(1-math.exp(-1.0*t));x=A(c,float)+d*go[:,None];x[:,1]+=(1.55+.35*q[:,2]-1.15*np.maximum(fr,0)-.25*np.minimum(fr,0))*t-3.0*t*t+(q[:,3]-.5)*.7*min(t*6,1);s_=size*(.55+.9*q[:,4]**1.6)*(1-.30*np.maximum(fr,0))*min(t/.06,1)
    w=(q[:,5:8]-.5)*spin*t+q[:,6:9]*3;c_,z=np.cos(w),np.sin(w);X=np.stack([c_[:,1]*c_[:,2],c_[:,1]*z[:,2],-z[:,1]],1);Y=np.stack([z[:,0]*z[:,1]*c_[:,2]-c_[:,0]*z[:,2],z[:,0]*z[:,1]*z[:,2]+c_[:,0]*c_[:,2],z[:,0]*c_[:,1]],1);Z=np.cross(X,Y);h=(s_*.5)[:,None];o=np.zeros((n,20),np.float32);o[:,:3]=x;o[:,3:6]=X*h;o[:,6:9]=Y*h;o[:,9:12]=Z*h;o[:,12:15]=np.where((q[:,8]<.45)[:,None],A([.13,.26,.03]),np.where((q[:,8]<.8)[:,None],A([.30,.17,.085]),A([.42,.27,.10])))*(.75+.5*q[:,5:6]);o[:,18]=.7;return o
BL=A([-.41,-.012,-.20])                         # where his friend's three blades stand on the tower: the same place as on the first one
class Big(C9):
    ex=.80;LIT_=[((.55,2.6),3.05,1.5),((.32,2.75),0.,1.05),((-1.2,-1.2),0.,1.3),((2.4,-.6),0.,1.4),((.6,-3.2),0.,1.5),((3.2,2.4),0.,1.2)]
    def setup(s):super().setup();w=s.w;s.t=trim(stones(Tower(w.y,.55,2.6,.25)));s.c=s.t.c;s.grass=join([fringe(s.t),fringe(s.t,34000,8,-.012,.022),lawn(s.t,0,52000)])
    def solid(s,high,wag=0.):c,a=s.t.frames(high,wag)[0];return join([s.t.pose(high,wag,moves=[((0,0,0),np.eye(3))]*3),moved(s.grass,c,rot(a))])
    def three(s,T,top,sink=(0,0,0),**k):return rooted(s.w,T,top+BL,.2,sink,**k)
class shove2(Big):
    """one, two, three: the ground comes up to him and carries him off, over the flowers"""
    name,a,b='shove2',155.45,155.95
    def draw(s,T):
        w=s.w;up=lambda T:keys(T,(155.45,.10),(155.52,.24,'out'),(155.57,.27),(155.65,.95,'hit'),(155.73,1.04,'out'),(155.81,1.95,'hit'),(155.87,2.03,'out'),(155.95,3.05,'hit'));hi=up(T);lag=A([0,-.055*math.tanh((hi-up(T-.05))/.25),0]);top=s.t.top(hi);at=top+A([0,.0,.10]);k=max(fall(T,t,.06) for t in(155.45,155.65,155.81))
        q=keys(T,(155.45,{**SIT,'squash':.70,'spike':1.4,'smile':-1.,'hands':A(_h(.170,.180,.04)),'gaze':(0,-.5)}),(155.60,{**SIT,'smile':-1.,'spike':1.0,'hands':A(_h(.150,.040,.05)),'gaze':(0,-.6)}),(155.95,{**SIT,'smile':-1.,'spike':.75,'hands':A(_h(.150,.030,.05)),'gaze':(0,-.4)}));q['squash']*=1-.16*k
        P=posed(alive(q,T,.4),at,FY-.1);s.put(T,P,far=[s.solid(hi),s.three(T,top,wag=.4*k)],loose=[crumbs(T,t,s.c+A([0,x,0]),60,.045,1.6,1.8,.62,.9,seed=j,ground=float(s.c[1])) for j,(t,x) in enumerate(((155.45,.05),(155.65,.4),(155.81,1.2)))],crush=[(s.c,.95*ss(155.40,155.46,T),0,3,.1,0)],key=.45,gaps=s.LIT_)
        return s.go(at+lag+mix((-.36,.40,1.32),(-.50,.50,1.50),(T-s.a)/.5),at+lag+A([.03,.095,0]),43,T)
class tower2(Big):
    """the loudest half second of the song: the whole tall tower in the whole sunny wood, from low and far, and a wide ring of big cubes flies out from it. on the first tower he sat. here he stands upright on the front edge, arms up, his face tipped down to us: no! then he lets himself down"""
    name,a,b='tower2',155.95,156.70;ex=1.06
    def draw(s,T):
        w=s.w;hi=3.05+.05*settle(T,155.95,1,3,.2);top=s.t.top(hi);d=T-155.95;q=w.q['sky'];w.mood('morning',**{**q,'sig':q['sig']*.5})          # half the haze: the picture gets its dark places back
        U={**UP,'lean':.40,'smile':-1.,'gaze':(0,-.35),'spike':1.2,'feet':A(_h(.085,.0,.05)),'lift':0.}
        q=keys(T,(155.95,{**U,'squash':.84,'hands':A(_h(.200,.200,.06))}),(156.06,{**U,'squash':1.10,'hands':A(_h(.170,.290,.05))},'out'),(156.20,{**U,'squash':1.03,'hands':A(_h(.180,.280,.05))}),(156.50,{**U,'squash':1.02,'hands':A(_h(.185,.270,.05))}),(156.70,{**CROUCH,'squash':.80,'lean':.30,'smile':-.7,'hands':A(_h(.165,.080,.08)),'gaze':(0,-.4)}));u=1-(1-min(d/.75,1))**2.2
        P=posed(alive(q,T,1.,awake([(155.95,156.70)])),top+A([.16,.03,.42]),.50);P.size=2.3;P.R=P.R*2.3
        e,to=mix((2.62,.98,6.22),(2.52,1.10,6.02),u),mix((.52,2.40,2.6),(.52,2.48,2.6),u);h_=P.at+A([0,.30,0]);b_=h_-A(e);b_/=np.linalg.norm(b_);hal=(h_+b_*2.6,.75,A([9.,6.2,3.2])*.10,1.);fa=P.out(P.body((0,.19,.06)));face=(fa-b_*.70+A([-.10,.08,0]),.05,A([1.9,1.85,1.75]),0.)          # a small light on nothing but his face
        bl=rooted(w,T,top+A([-.40,-.012,.47]),.2,size=2.7,wag=.35*settle(T,155.95,1,3,.25));bl[0][:,6:9]*=.6          # green, not white, against the leaves
        s.put(T,P,far=[s.solid(hi),bl],loose=[ring_out(T,155.95,s.c+A([0,1.9,0]),e,40,.62,4.6,.24)],key=1.2,eyes=.012,gaps=s.LIT_,more=[hal,face])
        return s.go(e,to,81,T,near=.3,free=.0)
class tower22(Big):
    """he feels the seat. a stone rolls over the edge. he turns round at once, and this time he sees it, and so do we: the first blade goes down into the moss before his eyes, in three tugs. no! he throws his arm round the other two, the next one slips through it, and then he jumps, as high as he can, to get them both down again"""
    name,a,b='tower22',156.70,158.65
    sd=awake([(156.70,157.95),(158.16,158.65)])                     # no blink while he understands
    S0,S1=A([.07,.0,.10]),A([-.175,.0,-.18])        # where he sits, and where he holds them
    def rolling(s,T,top):
        """a pale stone and a little earth roll from beside him over the right edge, and down out of the picture"""
        n=11;q=np.random.default_rng(12).random((n,8));q[0]=.5;t0=156.60+.018*np.arange(n)*(1+.6*q[:,0]);t0[0]=156.60;u=np.maximum(T-t0,0);k=np.minimum(u/.24,1);v=np.maximum(u-.24,0);x=.20+.355*k**1.25+(.95+.4*q[:,1])*v;y=.030+.045*np.abs(np.sin(k*6.283))*(1-k)-4.9*v*v*.85;z=.10+(q[:,2]-.5)*.17+.10*k*(q[:,3]-.3);sz=np.where(np.arange(n)==0,.070,.022+.026*q[:,4])*ss_(0,.05,u)*(1-ss_(.62,.70,v));w=(q[:,5:8]-.5)*4-A([[0,0,1.]])*u[:,None]*17;C=np.where((np.arange(n)==0)[:,None],A([.105,.098,.090]),np.where((q[:,6]<.4)[:,None],A([.13,.24,.03]),A([.20,.105,.05])))
        return blocks(A(top)+np.stack([x,y,z],1),sz,w,C)
    def sink(s,T):
        """the first one is gone, the second goes through his arms, the third begins"""
        return [keys(T,(157.05,0.),(157.16,.055,'out'),(157.22,.060),(157.33,.125,'out'),(157.40,.132),(157.58,.34)),.27*keys(T,(157.70,0.),(157.93,.42),(158.20,.92)),.27*keys(T,(157.98,0.),(158.45,.45))]
    def draw(s,T):
        w=s.w;hi=3.05;top=s.t.top(hi);sk=s.sink(T);k0=ss(0,1,(T-157.46)/.19);j=max(0,min((T-158.16)/.49,1));y=4*.50*j*(1-j)*(j>0);g=max(math.sin(math.pi*min(max((T-157.46)/.19,0),1)),0)*.07;at=top+mix(mix(s.S0,s.S1,k0),(0,0,0),ss(158.16,158.60,T))+A([0,y+g+.006,0])
        R=[(-.215,.082,.075),(.150,.040,.070)];q=keys(T,(156.70,{**SIT,'smile':-.3,'gaze':(.1,-.6),'hands':A(_h(.165,.035,.06))}),(156.78,{**SIT,'squash':.80,'smile':-.3,'gaze':(.3,-.7),'hands':A(_h(.170,.025,.07))}),(156.87,{**SIT,'spike':1.0,'gaze':(.75,-.75),'lean':.12,'yaw':.16,'smile':-.4,'hands':A(_h(.165,.035,.06))}),(156.955,{**SIT,'squash':1.04,'spike':1.4,'gaze':(-.7,-.1),'yaw':-.45,'smile':-.6,'hands':A(_h(.170,.060,.05))},'hit'),(157.03,{**SIT,'squash':.98,'spike':1.35,'gaze':(-.85,-.20),'yaw':-.80,'smile':-.8,'hands':A(_h(.170,.060,.05))},'out'),(157.17,{**STAND,'squash':1.06,'spike':1.55,'gaze':(-.90,-.30),'yaw':-.82,'smile':-1.,'hands':A(_h(.200,.200,.05))},'hit'),(157.36,{**STAND,'squash':1.0,'lean':.16,'spike':1.45,'gaze':(-.90,-.50),'yaw':-.84,'smile':-1.,'hands':A(_h(.200,.170,.07))}),(157.45,{**CROUCH,'squash':.82,'spike':1.4,'gaze':(-.85,-.55),'yaw':-.80,'smile':-1.,'hands':A(_h(.190,.130,.06))}),(157.53,{**UP,'spike':1.3,'gaze':(-.8,-.3),'yaw':-.55,'smile':-1.,'hands':[(-.230,.190,.04),(.180,.170,.04)]},'out'),(157.65,{**SIT,'squash':.90,'spike':1.0,'tilt':.17,'gaze':(-.9,-.15),'yaw':-.16,'smile':-1.,'hands':R}),(157.88,{**SIT,'squash':.95,'spike':.95,'tilt':.20,'gaze':(-.9,-.45),'yaw':-.18,'smile':-1.,'hands':R}),(157.97,{**SIT,'squash':1.02,'spike':1.25,'tilt':.02,'gaze':(.1,.05),'yaw':.0,'smile':-.4,'hands':[(-.215,.100,.050),(.160,.060,.060)]}),(158.12,{**CROUCH,'squash':.60,'hands':A(_h(.165,.030,-.01)),'gaze':(0,.3),'yaw':.0,'smile':-.2}),(158.23,{**UP,'spike':1.25,'smile':.2},'out'),(158.42,{**UP,'hands':A(_h(.190,.250,.02)),'feet':A(_h(.085,.0,.09)),'gaze':(0,-.2),'smile':.4}),(158.65,{**SIT,'squash':1.0,'hands':A(_h(.165,.240,.02)),'spike':1.4,'smile':.6,'gaze':(0,-.4)},'hit'))
        P=posed(alive(q,T,.5,s.sd),at,.04+q['yaw'])
        wg=.10*math.sin(T*2)+.10*math.sin(T*31)*ss(157.0,157.08,T)*(1-ss(158.2,158.4,T));bl=s.three(T,top,sk,wag=wg);n=len(bl[0])//3;bl[0][:n]=rooted(w,T,top+BL,.2,sk,size=1.65,wag=wg)[0][:n]          # the one that goes first is as tall as the middle one, so that everybody sees it go
        s.put(T,P,far=[s.solid(hi),bl],loose=[s.rolling(T,top)]+[crumbs(T,t,top+BL+A([x,.01,.01]),n,z,.35,.6,.03,.5,seed=3+j) for j,(t,x,n,z) in enumerate(((157.08,-.07,8,.017),(157.26,-.07,8,.017),(157.42,-.07,9,.017),(157.74,0.,6,.012),(158.0,.055,6,.012)))],key=.55,gaps=s.LIT_)
        u=ss(156.86,157.34,T);v=ss(157.99,158.36,T);return s.go(top+mix(mix((.66,.36,1.90),(.27,.27,1.26),u),(.30,.34,1.98),v)+A([0,.32*y,0]),top+mix(mix((.09,.085,.0),(-.17,.095,-.10),u),(0,.10,0),v)+A([0,.56*y,0]),43,T,free=.10)
class giveup(Big):
    """he drops his bottom right in the middle. the present goes back into the ground, one, two, three, with him on it. and at every step down one of the three blades comes up again beside him"""
    name,a,b='giveup',158.65,159.95
    def draw(s,T):
        w=s.w;H=lambda t:keys(t,(158.65,3.05),(158.69,2.99,'out'),(158.72,2.985),(158.942,2.04,'hit'),(159.06,2.02),(159.302,1.02,'hit'),(159.41,1.0),(159.80,.02),(159.95,-.075));hi=H(T);top=s.t.top(hi);gd=float(w.y(.55,2.6));at=top-A([0,.02,0]);at[1]=max(at[1],gd+.006);k=max(fall(T,t,.09)*z for t,z in((158.65,1),(158.942,1),(159.302,1),(159.78,.3)))
        q=keys(T,(158.65,{**SIT,'squash':.70,'spike':1.45,'hands':A(_h(.170,.150,.04)),'smile':.3}),(158.85,{**SIT,'hands':A(_h(.165,.030,.06)),'spike':1.2,'smile':.2,'gaze':(-.5,-.3)}),(159.05,{**SIT,'hands':A(_h(.165,.030,.06)),'spike':1.2,'smile':.6,'gaze':(-.8,-.1),'yaw':-.10}),(159.45,{**SIT,'hands':A(_h(.165,.030,.06)),'spike':1.0,'smile':1.,'gaze':(-.85,-.05),'yaw':-.18}),(159.95,{**SIT,'spike':.8,'smile':1.,'gaze':(-.7,-.05),'yaw':-.14}));q['squash']*=1-.26*k;fl=max(ss(158.74,158.86,T)*(1-ss(158.89,158.98,T)),ss(159.09,159.20,T)*(1-ss(159.25,159.34,T)),.4*ss(159.45,159.56,T)*(1-ss(159.66,159.80,T)));q['spike']+=.35*fl;q['hands']=A(q['hands'])+A([[-.02*fl,.09*fl,0],[.02*fl,.09*fl,0]]);q['lift']+=.030*fl          # weightless on the way, pressed flat at every stop
        P=posed(alive(q,T,.4),at,FY-.08+q['yaw']);up=lambda t:1-ss(t-.03,t+.12,T);sk=(.27*up(159.34),.23*up(158.97),.11*up(158.69));tb=top.copy();tb[1]=max(tb[1]-.06*ss(159.75,159.85,T),float(w.y(.55+BL[0],2.6+BL[2]))+.008)
        g=ss(159.42,159.54,T)*(T<159.94);far=[s.three(T,tb,sk,look=P.at+A([0,.16,0]),wag=.10*math.sin(T*2)+sum(.35*settle(T,t+.06) for t in(158.69,158.97,159.34)))]+([s.solid(hi)] if T<159.545 else []);L=[]
        if g>.01:          # the top goes to tiles while it still stands above the ground, and when it is level they sink into the ground, the rim first, those under him last: a sigh
            c=s.t.cubes(max(hi,.010)+.030*(1-ss(159.70,159.80,T)),1/12.,keep=1.02*g);a_=s.t.frames(hi)[0][1];d=c[:,:3]-s.c;m_,n_=np.floor((d[:,0]*math.cos(a_)-d[:,2]*math.sin(a_))*12),np.floor((d[:,0]*math.sin(a_)+d[:,2]*math.cos(a_))*12);t_=159.725+.125*(1-np.minimum(np.hypot(m_+.5,n_+.5)/8.,1))+.030*((m_*5+n_*3)%7)/6
            c[:,1]-=.15*ss_(0.,.095,T-t_);c=c[c[:,1]>s.c[1]-.06-.25*(T<159.7)];c[:,12:15]*=2.1;L.append(c)
        L+=[crumbs(T,158.65,s.c+A([0,3.0,0]),40,.040,1.7,1.6,.6,.8,seed=1,ground=gd)]+[crumbs(T,t,s.c+A([0,.05,0]),n,.045,1.7,up_,.65,l_,seed=j+2,ground=gd) for j,(t,n,up_,l_) in enumerate(((158.942,50,1.7,.42),(159.302,36,1.0,.10)))]+[crumbs(T,159.60,s.c+A([0,.03,0]),130,.009,1.3,.35,.62,.28,seed=9,ground=gd)]
        s.put(T,P,far=far,loose=L,key=.5,gaps=s.LIT_)          # nothing round about turns to cubes here: only the ground arrives
        lg=sum(H(T-.02*n) for n in range(13))/13-hi;lg=.24*math.tanh(lg/.24);v=ss(158.65,159.75,T);sh=.022*max(settle(T,t) for t in(158.65,158.942,159.302));c=at+A([-.13*(1-.3*v),lg+sh-.03*v,-.02]);return s.go(c+mix((-.10,.50,1.98),(-.06,.52,1.62),v),c+A([0,.085,0]),42,T,lens=(.5,.95))
ALL=[catch,catch91,catch92,catchb,catchb2,catchb3,catchb4,nono,nono2,shove2,tower2,tower22,giveup]
BLOW=[(143.95,.06,8),(145.45,.05,6),(147.95,.05,7),(150.45,.05,6),(151.95,.06,8),(155.95,.07,10),(158.65,.06,8),(158.942,.03,4)]
