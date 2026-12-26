"""under the ice, shot by shot. glimpses first, the whole thing late"""
from kit import *
from times import *
from lake import cold,tubes
from bit import bit,lamp
Hx,Hz=-1.35,.75;HERE_=np.array([Hx,0.,Hz])
WALKING=1.75          # seconds he walks
def ball(c,r,col,glow):
    """a small shining ball"""
    a,b=np.meshgrid(np.linspace(0,np.pi,9),np.linspace(0,2*np.pi,17),indexing='ij');n=np.stack([np.sin(a)*np.cos(b),np.cos(a),np.sin(a)*np.sin(b)],-1).reshape(-1,3);v=np.zeros((len(n),12),np.float32);v[:,:3]=np.asarray(c)+n*np.asarray(r);v[:,3:6]=n;v[:,6:9]=col;v[:,9]=.5;v[:,10]=glow;i=np.arange(9*17).reshape(9,17);f=np.concatenate([np.stack([i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel()],1),np.stack([i[:-1,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel()],1)]);return v,f.astype(np.uint32)
class Ice(Shot):
    ex=1.55;whole_light=1      # thin strings and clear ice: no short cut with the light
    def setup(s):
        w=s.w;O=[[i for i,q in enumerate(w.which) if q in(f'rib{j}L',f'rib{j}R')] for j in range(13,-1,-1)];m=[i for i,q in enumerate(w.which) if q.startswith('mouth')];m.sort(key=lambda i:w.S47[i].mean(0)[0]);s.G=O+[m[:7],m[7:13],m[13:]]          # seventeen handfuls of strings, tail to mouth: one for each note
    def quiet(s,T):w=s.w;W[0]=w;cold(w);[w.gain(i,1.) for i in range(8)];w.S.time=T;w.crush([]);w.loose(None);w.lamps([]);w.thing(1);w.thing(2);w.thing(3,*w.star)
    def run(s,T,hold=2.2,floor=0.):
        """how bright each string is while the light runs along her"""
        lv=np.zeros(47)
        for k,g in enumerate(s.G):u=T-(RUN+k*RUNSTEP);lv[g]=0 if u<0 else (floor+(1-floor)*math.exp(-u/hold))*ss(0,.05,u)+.9*math.exp(-u/.14)
        return lv
    def tiny(s,P,p,k=1.,yaw=0.,**q):s.w.thing(0,*s.w.real.pose(P,dew=0));s.w.loose(bit(p,yaw,**q));return lamp(p,2.4*k)
def beats(T):return max([a*math.exp(-(T-t)/.16)*ss(0,.03,T-t) for t,a in((CALL,1.),(CALL+.36,.65),(CALL+1.9,.85),(CALL+2.26,.5)) if T>=t]+[0.])
class Out(Ice):
    """he walks out onto the ice with his block. the ice sings"""
    name='out';a,b=0.,2.95
    def draw(s,T):
        w=s.w;s.quiet(T);u=min(T,2.15);z0=HERE_+[0,0,-1.15];q=ss(-.4,2.3,u)*1.30-.05;stop=ss(2.10,2.24,T);h=math.exp(-max(T-2.1,0)/.18)*(T>2.1);at=z0+[0,.02*h*math.sin(min(max((T-2.1)/.2,0),1)*math.pi),q*1.0];P=Tr.walk(u/1.2+.05,at,.05,stride=.085,smile=mix(.7,-.6,stop),open=1.05+.25*h,spike=.6+.9*h);P.hands=[(-.056,.122,.150),(.056,.122,.150)];P.gaze=tuple(mix((.35*math.sin(T*2.2),.05),(0,-.95),ss(2.25,2.5,T)));P.lean=P.lean+.20*ss(2.3,2.7,T);p=P.out(np.array([0,.078,.172]))
        L=s.tiny(P,p,1.+.5*h,.05,open=1.,gaze=(.2*math.sin(T*1.7),.2),lean=.0);w.lamps([L,(tuple(at+[-.55,.50,.85]),.10,(.16,.24,.30),0.)]);w.commit();k=ss(0,2.95,T);return look(HERE_+mix([.42,.13,1.15],[.34,.16,1.02],k),HERE_+mix([-.02,.30,-.6],[.0,.20,-.1],k),mix(62,54,k),lens=.0015,near=.05,focus=mix(1.7,1.05,k))
class Down(Ice):
    """he looks down. bubbles, cracks, and something that is not a stone"""
    name='down';a,b=2.95,CALL
    def draw(s,T):
        w=s.w;s.quiet(T);j=math.exp(-abs(T-4.42)/.07);P=Tr.Pose(at=HERE_,yaw=.95,lean=.55,squash=.90,open=1.1,spike=.6+.5*j,smile=-.2,hands=[(-.075,.075,.175),(.13,.02,.15)]);P.gaze=(.0,-.6);k=ss(2.95,CALL,T);p=HERE_+np.array([math.sin(.95)*.27,.0,math.cos(.95)*.27]);L=s.tiny(P,p,2.2+.6*j,.95+1.2,open=1.,gaze=(0,-.8),lean=.12)
        w.lamps([L,(tuple(p+[.35,-.75,-.25]),.10,tuple(np.array([.02,.75,.70])*.13*(.7+.5*j)),0.),(tuple(HERE_+[-.6,.7,-.4]),.10,(.16,.22,.32),0.)]);w.commit();return look(HERE_+mix([-.40,1.20,.30],[-.15,1.45,.22],k),HERE_+mix([.28,-.2,.0],[.50,-.5,-.10],k),mix(50,54,k),lens=.0012,near=.05,focus=1.3)
class Below(Ice):
    """from below: two eyes against the ice. something down here has a heart"""
    name='below';a,b=CALL,RUN
    def draw(s,T):
        w=s.w;s.quiet(T);v=beats(T);ln=ss(CALL,CALL+.35,T);bl=max(ss(t,t+.06,T)*(1-ss(t+.10,t+.2,T)) for t in(5.55,7.55));g=(.30*math.sin((T-5)*1.3)*ss(5.6,6.2,T)*(1-ss(7.7,8.0,T)),.10+.25*math.sin(T*.9));P=Tr.Pose(at=HERE_+[0,.118,-.10],yaw=.0,lean=math.pi/2-.06,open=(1.05+.25*v)*(1-.98*bl),spike=.55+.5*v,smile=mix(-.3,.6,ss(6.6,7.6,T)),squash=.97,hands=[(-.135,.175+.01*math.sin(T*2),.100),(.135,.185,.100)],gaze=g);p=HERE_+[.25,.0,.04]
        L=s.tiny(P,p,1.3+.6*v,-1.2,open=1.,gaze=(-.3,-.6),lean=.9);hot=np.array([1.,.36,.12]);lv=np.zeros(47);w.thing(1,*ball(HERE_+[.6,-3.05,-.3],.10,hot,.0));w.lamps([L,(tuple(HERE_+[.10,-1.05,.25]),.16,tuple(hot*(1.05+2.8*v)+np.array([.10,.24,.28])),0.),(tuple(HERE_+[.5,-2.4,-.2]),.2,tuple(hot*(.6+5.*v)),0.)]);w.commit();k=ss(CALL,RUN,T)
        return look(HERE_+mix([.12,-.78,.26],[.05,-.56,.13],k),HERE_+mix([.05,.0,.055],[.035,.0,.060],k),mix(46,48,k),up=(0,0,1),lens=.0010,near=.02,focus=mix(.80,.58,k),roll=2.*math.sin(T*.5))
class Touch(Ice):
    """he puts one claw on the ice, and every rib is a string"""
    name='touch';a,b=RUN,WIDE
    def draw(s,T):
        w=s.w;s.quiet(T);u=T-RUN;h=math.exp(-u/.2);lv=s.run(T);rise=ss(.5,1.8,u);P=Tr.Pose(at=HERE_,yaw=1.45,lean=mix(.50,.05,rise),squash=mix(.88,1.02,rise),open=1.1+.2*h,spike=.6+1.*h,smile=mix(.1,1.,ss(.6,1.4,u)),hands=[(-.12,.07,.10),tuple(mix((.07,.012,.20),(.17,.16,.10),rise))]);w.play(lv);p=HERE_+[.12,.0,.26];L=s.tiny(P,p,1.6,1.5,open=1.1,squash=1+.12*math.sin(T*9)*rise);w.lamps((w.glow(lv,1.15)+[L,(tuple(HERE_+[-.9,.75,.25]),.12,(.85,1.10,1.45),0.)])[:16]);w.commit();k=ss(0,2.65,u)
        return look(HERE_+mix([-.62,.52,.66],[-1.25,1.30,1.05],k),HERE_+mix([.75,-.55,-.25],[2.6,-1.3,-.55],k),mix(56,62,k),lens=.0010,near=.05,focus=mix(1.,3.,k))
class Whole(Ice):
    """all of her"""
    name='whole';a,b=WIDE,ICE_END
    def draw(s,T):
        w=s.w;s.quiet(T);u=T-WIDE;q=60/71.;lv=s.run(T,2.8,.30);r=_L(47,3)
        for i in range(47):   # and she plays: each string has its own time in the harp phrase
            for n in range(3):t0=r[i]*3.38+n*1.69+.1;x=u-t0;lv[i]+=.75*math.exp(-x/.45)*ss(0,.03,x) if x>0 else 0
        lv+=.55*math.exp(-u/.5);o=ss(4.0,4.75,u)*(1-.9*ss(4.95,5.02,u)*(1-ss(5.05,5.16,u)));go=max(u-.7,0)*.62;hp=(u*1.18)%1;at=HERE_+np.array([.25+go,.13*4*hp*(1-hp)*(u>.7),.95+.95*ss(1.3,4.2,u)+.10*math.sin(go*2.)]);P=Tr.Pose(at=at,yaw=1.5,squash=1.0+.08*math.sin(2*math.pi*hp),open=1.2,spike=.7,smile=1.,hands=[(-.17,.20,.06),(.17,.20,.06)]);w.play(lv,.013)
        p=at+[.02,.36,0];K_=ss(0,5.0,u);L=s.tiny(P,p,2.+22*K_,1.5,open=1.,h=.0135+.030*K_);e=[w.eye(1),w.eye(-1)];am=np.array([1.,.62,.18]);A=[ball(c,(.115,.115*max(o,.02),.115),am,7.*o) for c in e] if o>.01 else []
        if A:v=np.concatenate([a for a,_ in A]);f=np.concatenate([A[0][1],A[1][1]+len(A[0][0])]);w.thing(2,v,f)
        w.lamps((w.glow(lv,1.35)[:12]+[L,(tuple(at+[-.5,1.3,-.6]),.15,tuple(np.array([.85,1.10,1.45])*(1.5+5*K_)),0.)]+([(tuple(c+[0,.25,.12*g]),.08,tuple(am*1.6*o),0.) for c,g in zip(e,(1,-1))] if o>.01 else []))[:16]);w.commit();k=ss(0,5.4,u)
        return look(mix([-1.6,3.2,2.6],[.15,12.6,3.4],k**.75),mix([.6,-1.6,.1],[.35,-1.4,-.05],k),mix(58,60,k),lens=0.,near=.05,roll=mix(-7,0,k))
def _L(n,seed):r=np.random.default_rng(seed).random(n);r[::5]*=.1;return r
ICE=[Out,Down,Below,Touch,Whole]
