"""act 1, wood C, late afternoon gold. 0 to 23.94. he finds a patch of sun. it sinks. he sits on thin air. something follows him."""
from kit8 import *
SY=.12                                         # which way he and his friend face at the seat: nearly to the camera
TOP=(-.30,.60)                                 # on the ant hill, just below the top, on the side that leans toward us
class C1(Shot):
    wood,light='C','late'
    def setup(s):
        w=s.w;s.c=A([SEAT[0],w.y(*SEAT),SEAT[1]]);s.t=A([TOP[0],w.y(*TOP),TOP[1]]);s.sunny=dict(gaps=[(SEAT,0.,.36)],far=[roof(w,s.c+A([0,.06,0]),.23)])
class patch(C1):
    """a patch of gold sun. up on tiptoe in three, a wiggle down in six, and he sits. bliss"""
    name,a,b='patch',0.,2.35
    def draw(s,T):
        w,c=s.w,s.c;P=dance(T,TUNE,c+A([0,.004,0]),SY,sit=True) if T>.2 else posed(alive({**STAND,'open':.55,'gaze':(-.35,.55),'lean':-.06},T),c+A([0,.004,0]),SY)
        k=ss(1.85,2.2,T);P.open=min(P.open,1-.62*k);show(w,T,P,friend=dict(x=SEAT[0],z=SEAT[1],yaw=SY,floor=0.,wag=.10*math.sin(T*2.1)),key=.35,**s.sunny)
        u=T/2.35;return cam(c+mix((-.62,.50,2.05),(-.42,.44,1.70),u),c+A([.02,.13,-.05]),33,T)
class sinks(C1):
    """the ground sinks one step, and another. his toes tap on. he has not noticed. then he has"""
    name,a,b='sinks',2.35,6.67
    def draw(s,T):
        w,c=s.w,s.c;fl=keys(T,(2.35,-.0),(2.56,-.055,'out'),(2.69,-.055),(2.92,-.112,'out'),(5.70,-.112),(6.02,0.));h=w.fr.frame(*SEAT,SY,deep=.2)
        d=keys(T,(2.35,{**SIT,'open':.38}),(2.52,{**SIT,'open':.38,'squash':.94,'spike':.9}),(2.75,{**SIT,'open':.4}),(2.98,{**SIT,'open':.4,'squash':.95,'spike':.85}),(3.55,{**SIT,'open':.36,'tilt':.06}),(3.80,{**SIT,'open':.95}),(4.05,{**SIT,'gaze':(-.85,.05),'yaw':0.,'tilt':.03}),(4.38,{**SIT,'gaze':(.85,.05),'tilt':-.03}),(4.62,{**SIT,'gaze':(.1,-.9),'lean':.12}),(4.84,{**SIT,'open':1.,'spike':1.25,'squash':1.0}))
        base=c+A([0,fl,0]);claws=None
        if T<4.86:P=posed(alive(d,T,.6),base,SY)
        elif T<5.36:P=hanging(h,deep=.120-.02*ss(5.2,5.36,T));claws=tick(T,[4.92,4.99,5.05,5.16,5.23,5.31])
        else:
            u=min((T-5.36)/.34,1);a0=h['c']+fwd(h)*.05-A([0,.16,0]);a1=c+A([-.36,0,.10]);a1[1]=w.y(a1[0],a1[2]);at=mix(a0,a1,ss(0,1,u));at[1]=a0[1]+(a1[1]-a0[1])*u+.17*4*u*(1-u)*.8
            pat=max(fall(T,6.02,.09),fall(T,6.20,.09),fall(T,6.38,.09));lift=.075*(1-max(ss(5.95,6.02,T)*(1-ss(6.05,6.12,T)),ss(6.14,6.20,T)*(1-ss(6.23,6.30,T)),ss(6.32,6.38,T)))
            q=keys(T,(5.36,UP),(5.70,{**CROUCH,'yaw':1.0}),(5.86,{**CROUCH,'yaw':1.05,'gaze':(.2,-.5),'smile':.0}),(6.45,{**CROUCH,'yaw':1.0,'gaze':(.2,-.5),'smile':-.6}),(6.66,{**SHY,'yaw':.7}));q['hands']=A([q['hands'][0],mix(q['hands'][1],(.105,.028+lift,.205),ss(5.72,5.9,T)*(1-ss(6.42,6.55,T)))]);P=posed(alive(q,T,.6),at,SY+q['yaw']*ss(5.4,5.68,T),look=c if 5.7<T<6.5 else None)
        show(w,T,P,claws=claws,friend=dict(x=SEAT[0],z=SEAT[1],yaw=SY,floor=fl,wag=.10*math.sin(T*2.1)+.22*settle(T,2.35)+.22*settle(T,2.69),droop=[.55*ss(5.0,5.3,T)*(1-ss(6.45,6.66,T))*x for x in(1,.8,.6)]),loose=[crumbs(T,t,c,14,.007,.35,.5,.2,.7) for t in(2.36,2.70,6.02,6.20,6.38)],key=.35,**s.sunny)
        u=ss(5.2,6.0,T);return cam(c+mix((-.20,.40,1.26),(-.34,.46,1.42),u),c+mix((.0,.055,.0),(-.13,.09,.05),u),37,T)
class runup(C1):
    """the sun has moved to the top of the ant hill. eight heavy steps, one missing, a jump, bottom first"""
    name,a,b='runup',6.67,7.99
    N=(6.67,6.83,6.99,7.18,7.48,7.68,7.82,7.99)
    def draw(s,T):
        w=s.w;n=s.N;way=getattr(s,'way',None) or Path(w,[(1.02,1.62),(.62,1.38),(.20,1.08),(-.16,.76)]);s.way=way;i=sum(t<=T for t in n)-1;t0=n[max(i,0)];t1=n[min(i+1,7)];u=min(max((T-t0)/max(t1-t0,.01),0),1);k=min((i+u)/6.,1.)
        at,y=way.at(k*(way.L-.02));y+=.55;trip=ss(7.24,7.33,T)*(1-ss(7.42,7.48,T));P=walk((i+u-.25*math.sin(2*math.pi*u)/(2*math.pi))*.5,at,y,stride=.15,run=.75,spike=1.15);P.lift+=.03*math.sin(math.pi*u);P.lean+=.45*trip;P.B=rot(0,P.lean,P.tilt)
        if trip>.1:P.hands=[mix(h,(sx*.16,.02,.17),trip) for h,sx in zip(P.hands,(-1,1))]
        if T>7.82:
            j=(T-7.82)/.17;a0=way.at(way.L-.05)[0];h=w.fr.frame(*TOP,.12,deep=.5);a1=s.t+A([0,.13,0]);at=mix(a0,a1,ss(0,1,j));at[1]+=.16*math.sin(math.pi*j*.75);P=posed(keys(T,(7.82,{**CROUCH,'yaw':3.0}),(7.90,{**UP,'yaw':1.8}),(7.99,{**SIT,'yaw':0.,'hands':A(_h(.150,.200,.02))})),at,None);P=posed(keys(T,(7.82,CROUCH),(7.90,UP),(7.99,{**SIT,'hands':A(_h(.150,.200,.02))})),at,mix(y,.12+0*math.pi,ss(0,1,j)) if False else y+(.12+2*math.pi-y if y>math.pi/2 else .12-y)*ss(0,1,j))
        show(w,T,P,friend=dict(x=TOP[0],z=TOP[1],yaw=.12,floor=0.,blades=False),loose=[crumbs(T,t,way.at(min(j/6.,1)*(way.L-.02))[0],12,.006,.5,.8,.06,.6,seed=j) for j,t in enumerate(n)],key=((-.7,2.1,.9),1.6),gaps=[((-.28,.55),.0,.30)])
        e=A([-.92,1.40,2.05]);return cam(mix(e,e+A([.10,.16,-.10]),(T-6.67)/1.3),mix(P.at+A([0,.12,0]),(.0,1.0,.95),.30),42,T,near=.05)
class thinair(C1):
    """no landing. he sits on nothing, very pleased with his new seat. it lifts him a little. at the very top he looks down"""
    name,a,b='thinair',7.99,9.68
    def draw(s,T):
        w=s.w;up=keys(T,(7.99,.13),(8.12,.085,'out'),(8.45,.12),(9.05,.185),(9.24,.215,'out'),(9.44,.215),(9.68,.0,'hit'));at=s.t+A([0,up+.012*math.sin(T*5.),0])
        d=keys(T,(7.99,{**SIT,'hands':A(_h(.150,.200,.02)),'spike':1.1}),(8.18,{**SIT,'squash':.80,'spike':1.0}),(8.42,{**SIT,'open':.42,'tilt':.09}),(8.68,{**SIT,'open':.42,'tilt':-.09,'hands':A(_h(.125,.030,.040))}),(8.95,{**SIT,'open':.45,'tilt':.05,'spike':1.0}),(9.20,{**SIT,'open':.9}),(9.27,{**SIT,'gaze':(0,-1.),'lean':.22,'open':1.}),(9.42,{**SIT,'gaze':(0,-1.),'lean':.22,'spike':1.45,'smile':-1.}),(9.55,{**FALL,'gaze':(0,.1)}),(9.68,FALL))
        P=posed(alive(d,T,.4),at,.12);show(w,T,P,friend=dict(x=TOP[0],z=TOP[1],yaw=.12,floor=-.9,top=.14,lip=.02,wag=.25*math.sin(T*6)*(T<9.2)),key=.5,gaps=[((-.28,.55),.0,.30)])
        return cam(mix((-.62,1.62,2.05),(-.48,1.60,1.80),(T-7.99)/1.7),s.t+A([.02,.10+.4*up,0]),34,T)
class stairs(C1):
    """down the earth stairs on his bottom, five bumps, and he lies at the bottom"""
    name,a,b='stairs',9.68,11.67
    N=(9.68,9.84,9.99,10.17,10.33,10.67)
    def draw(s,T):
        w=s.w;h=w.fr.frame(*SEAT,SY,half=.20,deep=1.5);n=s.N;i=max(sum(t<=T for t in n)-1,0);dep=[.16,.36,.56,.76,.96,1.34];u=min((T-n[i])/max(n[min(i+1,5)]-n[i],.01),1) if i<5 else 1.;k=u*u;y=dep[i]+(dep[min(i+1,5)]-dep[i])*k-.05*math.sin(math.pi*u)*(i<5);sx=[-.07,.07,-.07,.07,-.07,0.];x=sx[i]+(sx[min(i+1,5)]-sx[i])*u;b=h['c']-h['up']*y+side(h)*x-fwd(h)*(.03)
        lie=ss(10.50,10.67,T);sq=.12*fall(T,n[i],.06);d=keys(T,(9.68,{**SIT,'hands':A(_h(.150,.200,.02)),'spike':1.3,'open':1.,'smile':-.6}),(10.40,{**SIT,'hands':A(_h(.150,.220,.02)),'spike':1.3,'smile':-.6}),(10.67,{**LIE,'spike':.8,'hands':A(_h(.150,.130,.02))},'hit'),(10.95,LIE),(11.67,{**LIE,'gaze':(.7,.1)}));d['squash']-=sq;P=posed(alive(d,T,.5),b+A([0,-.0,0])*lie,SY)
        ledges=[]
        for j in range(5):ledges.append(w.fr.column(pit.frame(h['c']-h['up']*(dep[j]+.10)+side(h)*sx[j]*1.35-fwd(h)*.05,SY,.085,.1),.09))
        e=h['c']-h['up']*mix(.92,1.02,ss(10.4,10.8,T))+fwd(h)*.150+side(h)*.03;to=P.at+A([0,.13,0]) if T<10.45 else mix(P.at+A([0,.13,0]),h['c']-h['up']*1.30-fwd(h)*.02,ss(10.45,10.75,T))
        show(w,T,P,friend=dict(x=SEAT[0],z=SEAT[1],yaw=SY,half=.20,floor=-1.5+.10,sway=.6*fall(T,10.67,.25)),things=ledges if T<10.6 else ledges[:3],loose=[crumbs(T,t,h['c']-h['up']*(dep[j]),10,.006,.25,.3,.08,.6,seed=j,ground=float((h['c']-h['up']*1.4)[1])) for j,t in enumerate(n)],key=(h['c']-h['up']*.55+fwd(h)*.12,1.5),more=[(h['c']-h['up']*.25,.10,(.30,.22,.12),0.)])
        return cam(e,to,72,T,near=.03,hand=.5)
class knock(C1):
    """he knocks on the wall, politely. one second later the wall knocks back"""
    name,a,b='knock',11.67,13.30
    K1=(11.67,11.72,11.77,11.83);K2=(12.66,12.71,12.76,12.82)
    def draw(s,T):
        w=s.w;h=w.fr.frame(*SEAT,SY,half=.20,deep=1.5);kn=max(ss(t-.05,t,T)*(1-ss(t,t+.035,T)) for t in s.K1);bk=max(fall(T,t,.10) for t in s.K2) if T>12.6 else 0.
        d=keys(T,(11.67,{**LIE,'gaze':(.75,.15)}),(12.0,{**LIE,'gaze':(.75,.15),'open':.8}),(12.40,{**LIE,'gaze':(0,.2),'open':.8}),(12.62,{**LIE,'gaze':(.1,.2)}),(12.70,{**LIE,'gaze':(.95,.1),'spike':1.35,'smile':-.7}),(12.95,{**LIE,'gaze':(.0,.2),'spike':1.35,'smile':-1.}),(13.06,{**CROUCH,'pitch':-.7,'spike':1.3}),(13.30,{**UP,'pitch':-.1},'hit'));hd=A(d['hands']).copy();r=ss(11.62,11.66,T)*(1-ss(11.95,12.2,T));hd[1]=mix(hd[1],(.150+.022*kn,.165,.045),r);d['hands']=hd
        y=1.34-keys(T,(13.04,0.),(13.30,1.35,'hit'));P=posed(alive(d,T,.5),h['c']-h['up']*y-fwd(h)*.03,SY)
        show(w,T,P,friend=dict(x=SEAT[0],z=SEAT[1],yaw=SY,half=.20,floor=-1.4,shake=1.2*bk,T=T) if False else dict(x=SEAT[0],z=SEAT[1],yaw=SY,half=.20,floor=-1.4,shake=1.3*bk,sway=.8*bk),loose=[crumbs(T,t,h['c']-h['up']*1.18+side(h)*.17,9,.008,.35,.25,.03,.7,seed=j,ground=float((h['c']-h['up']*1.39)[1])) for j,t in enumerate(s.K2)],key=(h['c']-h['up']*.62+fwd(h)*.12-side(h)*.1,1.6),more=[(h['c']-h['up']*.25,.10,(.30,.22,.12),0.)])
        return cam(h['c']-h['up']*.80+fwd(h)*.13+side(h)*.02,h['c']-h['up']*1.30-fwd(h)*.035,60,T,near=.03,hand=.5)
class tiptoe(C1):
    """he tiptoes away, long, long, short. behind him the piece of ground comes along with the same limp. we see it. he does not"""
    name,a,b='tiptoe',13.30,15.94
    def setup(s):super().setup();s.way=Path(s.w,[(-1.15,2.02),(-.45,2.22),(.15,2.52),(.62,2.95)]);s.d0=.42
    def draw(s,T):
        w=s.w;P,d=limping(T,13.30,s.way,length=.052,d0=s.d0,hands=_h(.150,.120,.035),spike=1.05);P.lift+=.018;P.gaze=(-.1+.25*math.sin(T*1.7),.05);T2=T-.17;_,d2=limping(T2,13.30-.17,s.way,length=.052,d0=s.d0-.50);x,y=s.way.at(d2);b=bob(T2);nod=.22*b
        cu=.0+.015*ss(14.0,15.9,T);show(w,T,P,friend=dict(x=x[0],z=x[2],yaw=y,floor=-.20,lean=.9,droop=[.18*b]*3,wag=.2*math.sin(math.pi*limp(T2)*2),cubes=.015 if T>14. else 0.),loose=[crumbs(T,t,x+A([0,.01,0]),5,.012,.35,.45,.18,.9,seed=int(t*10)) for t in STEPS if 14.2<t<=T and T-t<1.4],key=.5,gaps=[((-.2,2.4),0.,.55)])
        m=mix(P.at,x,.42);return cam(m+A([.20,.50,1.62]),m+A([.0,.07,0]),40,T)
class first(C1):
    """the first real fall: it is under him. down to the chin. a foot slaps too early, the floor drops away, and six claws catch the edge, one by one"""
    name,a,b='first',15.94,18.64
    def setup(s):super().setup();s.p=(.42,2.80);s.y=.25;s.g=A([s.p[0],s.w.y(*s.p),s.p[1]])
    def draw(s,T):
        w=s.w;h=w.fr.frame(*s.p,s.y,deep=.5);fl=keys(T,(15.94,-.0),(16.06,-.13,'out'),(16.48,-.13),(16.62,-.62,'out'));cl=None
        if T<16.50:
            y=keys(T,(15.94,.0),(16.06,-.125,'out'));d=keys(T,(15.94,{**STAND,'spike':1.1}),(16.04,{**STAND,'spike':1.35,'squash':1.05,'hands':A(_h(.160,.215,.05))}),(16.22,{**STAND,'hands':A(_h(.165,.150,.07)),'squash':.92}),(16.48,{**STAND,'hands':A(_h(.165,.150,.07)),'gaze':(.2,-.6)}));P=posed(alive(d,T,.4),h['c']+A([0,y,0]),s.y)
        else:
            dp=keys(T,(16.50,.10),(16.70,.225,'out'),(17.31,.215),(17.55,.112,'out'),(18.45,.108),(18.64,.07));cl=tick(T,[16.94,17.05,17.10,17.16,17.23,17.31]);q=keys(T,(16.5,{**HANG,'spike':1.35}),(17.4,HANG),(17.75,{**HANG,'gaze':(-.8,.1)}),(18.1,{**HANG,'gaze':(.8,.1)}),(18.3,{**HANG,'gaze':(0,.2)}));P=hanging(h,alive(q,T,.6),dp,sway=.05*math.sin(T*6)*fall(T,16.6,.5))
        r=pulse(T,[(15.94,1.)],.62);E=crushed(w,h['c'],r,1);show(w,T,P,claws=cl,friend=dict(x=s.p[0],z=s.p[1],yaw=s.y,floor=min(fl,-.005),wag=.5*settle(T,15.94),cubes=.015),crush=E,loose=[crumbs(T,15.94,h['c'],70,.017,1.0,1.7,.2,1.0),crumbs(T,16.52,h['c'],16,.012,.3,.4,.15,.7)],key=.6,gaps=[(s.p,0.,.42)])
        k=.012*settle(T,15.94);u=ss(16.4,17.3,T);return cam(s.g+mix((-.10,.42+k,1.35),(-.06,.36,1.02),u),s.g+mix((.0,.10+k,0),(.0,.035,.03),u),38,T)
class innocent(C1):
    """he limps on. a hiss: it slides after him. slap: he spins round. it is level and plays innocent, three blades of grass on plain ground"""
    name,a,b='innocent',18.64,20.94
    def setup(s):super().setup();s.way=Path(s.w,[(-1.0,2.10),(-.35,2.35),(.25,2.62),(.80,2.90)])
    def draw(s,T):
        w=s.w;go=keys(T,(18.64,.55),(18.90,.66),(19.45,.66),(19.60,.72),(19.94,.86),(20.30,.98),(20.60,1.06),(20.94,1.08));at,y=s.way.at(go);tr=ss(18.90,19.02,T)*(1-ss(19.40,19.62,T));walkk=1-tr;ph=limp(T);P=walk(ph,at,y,stride=.10*walkk+.001) if tr<.02 else posed(alive({**STAND,'lean':.10*tr,'spike':1+.3*fall(T,18.94,.3)},T),at,y-2.45*tr)
        d2=keys(T,(18.64,.04),(18.94,.24,'line'),(19.62,.24),(19.94,.44,'line'),(20.30,.70),(20.94,1.05));x,y2=s.way.at(d2);lv=max(ss(18.90,18.95,T)*(1-ss(19.55,19.70,T)),ss(20.55,20.80,T));fl=-.20*(1-lv);mv=(1-ss(18.9,18.94,T)) if T<19 else ss(19.62,19.75,T)*(1-ss(20.5,20.7,T))
        if tr>.5:P.gaze=gazeto(P,x+A([0,.12,0]))
        show(w,T,P,friend=dict(x=x[0],z=x[2],yaw=y2,floor=fl,lean=1.*mv,cubes=.015 if fl<-.02 else 0.,wag=.12*math.sin(T*2)*(1-mv)+.35*mv*math.sin(T*13),droop=[.35*mv]*3),loose=[crumbs(T,t,x,4,.010,.3,.35,.16,.8,seed=int(t*20)) for t in A([18.66,18.75,18.84,19.70,19.80,19.90,20.0,20.1,20.2,20.3])],key=.55,gaps=[((.05,2.5),0.,.60)])
        m=mix(P.at,x,.45);return cam(m+A([.30,.52,1.55]),m+A([.0,.08,0]),40,T)
class airwalk(C1):
    """he spins again, and now it is nowhere. it is under him. he walks a whole second on thin air, looking for it, and never finds out"""
    name,a,b='airwalk',20.94,23.94
    def setup(s):super().setup();s.p=(.60,2.86);s.g=A([s.p[0],s.w.y(*s.p),s.p[1]]);s.y=.35
    def draw(s,T):
        w=s.w;fl=keys(T,(20.94,-.02),(21.04,-.50,'out'),(21.80,-.50),(21.95,.0,'hit'));q=keys(T,(20.94,{**STAND,'yaw':0.}),(21.06,{**STAND,'yaw':-1.0,'gaze':(-.7,-.3)}),(21.36,{**STAND,'yaw':-1.1,'gaze':(-.9,-.3)}),(21.52,{**STAND,'yaw':.75,'gaze':(.8,-.3)}),(21.95,{**STAND,'yaw':.9,'gaze':(.6,-.4)}),(22.35,{**STAND,'yaw':.1,'gaze':(0,.1),'tilt':.12}),(22.75,{**STAND,'yaw':.0,'tilt':.12,'hands':[(-.125,.035,.085),(.070,.235,.120)]}),(23.35,{**STAND,'tilt':-.05}),(23.80,{**CROUCH,'squash':.86}),(23.94,STAND))
        P=posed(alive(q,T),s.g+A([0,.006+.010*bob(T)*(T<22),0]),s.y+q['yaw']);ph=limp(T)
        if T<22.0:W=walk(ph,s.g,0,stride=.07);P.feet=W.feet
        show(w,T,P,friend=dict(x=s.p[0],z=s.p[1],yaw=.12,floor=fl,cubes=.015 if fl<-.02 else 0.,wag=.12*math.sin(T*2.4)+.45*ss(22.0,22.2,T)*(1-ss(22.5,23.2,T))*math.sin(T*15)),loose=[crumbs(T,20.95,s.g,20,.014,.5,.7,.2,.8)],crush=[],key=.6,gaps=[(s.p,0.,.42)])
        return cam(s.g+mix((-.12,.62,1.42),(-.02,.44,1.22),ss(21.6,22.4,T)),s.g+A([0,.06+.03*ss(21.8,22.4,T),0]),38,T)
def _h(x,y,z):return [(-x,y,z),(x,y,z)]
ALL=[patch,sinks,runup,thinair,stairs,knock,tiptoe,first,innocent,airwalk]
