"""Harp and Grime: the whale under the ice.  each shot answers one question: what does it look like at second T of the song?
   python3 shots.py swim sheet | swim 0 9999 (frames)        shots: swim drop under breach"""
import sys,os,time,subprocess,math;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=HERE+'/../..';sys.path[:0]=[ROOT+'/engine',ROOT+'/creatures']
W_,H_=1280,720;FPS=30
SONG=os.environ.get('SONG',ROOT+'/out/Harp and Grime.mp3');HEARD=os.environ.get('HEARD',ROOT+'/out/Harp and Grime/song.json');CLIPS=os.environ.get('CLIPS',ROOT+'/out/whale/clips')
if len(sys.argv)>1 and sys.argv[1]=='breach':os.environ['LANTERN_SIZE']=f'{W_}x{H_}'
from whale_motion import *;from song_drive import Drive
SEA=dict(sig=(.075,.046,.032),scat=.011,up=(.42,1.10,1.55),amb=(.0008,.0030,.0055),amb_dn=.10,bed=0.)
STROKE=K_*TAIL+math.pi     # so that the tail comes down on the one
def sparks_on(M,dr,t,seed=3):
    """hi-hats: a handful of the drifting motes flash with every one"""
    if not len(M):return M
    M=M.copy();n=len(M)
    for i,u,q in dr.hat(t):r=np.random.default_rng(seed*7919+i);k=r.integers(0,n,26);v=q*math.exp(-u*11)*min(max(u+.015,0)/.02,1);M[k,6:12]+=np.array([.75,.92,1.]*2)*30*v;M[k,12]=np.maximum(M[k,12],.0055*(1+.8*v))
    return M
mix=lambda a,b,k:a+(b-a)*k
def on_body(A,q):
    """a point inside the body, q metres back from the neck"""
    return np.array([np.interp(q,A.sv,A.P[:,k]) for k in range(3)])
class Shot:
    ice=6.;name='';lit=(960,540);spp=3
    def __init__(s,previz=False):s.dr=Drive(SONG,HEARD);s.previz=previz;s.W=None;s.setup()
    def setup(s):pass
    def build(s,P):s.W=Moving(P,ice=s.ice)
    def sheet(s,n=12,cols=4,size=(480,270)):
        import previz as pv
        A=None;I=[]
        for k in range(n):
            t=s.t0+(s.t1-s.t0)*(k+.0)/(n-1)-(1e-3 if k==n-1 else 0);P=s.pose(t)
            if A is None:A=Alive(P,n=90,m=200,wm=40,fm=40)
            A.move(P);cam=s.cam(t,A);im=pv.sketch(A,cam,*size,wake=wake(s.pose,t*FPS,key=s.name));im=im.copy();cv2.putText(im,f'{t:.2f}',(8,size[1]-10),0,.5,(255,255,255),1,16);I.append(im)
        os.makedirs(CLIPS,exist_ok=True);save(CLIPS+f'/{s.name} sheet.jpg',np.vstack([np.hstack(I[k:k+cols]) for k in range(0,n,cols)]))
class Swim(Shot):
    """past us, close"""
    name='swim';t0=67.2;t1=74.37;ice=6.5
    def setup(s):s.path=Path([(-46,-16,-6.0),(-30,-11,-4.2),(-14,-7.6,-2.2),(0,-6.2,-.4),(14,-7.2,1.1),(30,-12,2.0),(46,-20,2.4)]);s.cam_at=np.array([1.5,2.9,-3.5])
    def pose(s,t):
        bp=s.dr.barphase(t);u=t-67.6;d=33.5+3.75*u+.10*math.sin(2*TAU*bp+.8);turn=-.5+1.1*ss(66,74,t);return swim(s.path,d,TAU*bp+STROKE,amp=.92+.10*smooth_noise(t,9,.12),roll=math.degrees(.16*math.sin(.42*u+.3))+7*turn,t=t,breath=breath_of(t,7.4,66.),eye=blink(t,(69.55,)),seed=2)
    def cam(s,t,A):
        # the eye of a diver: it turns to follow, a little late, and is moved by the same water
        k=ss(67.4,74.6,t);look_s=mix(-2.6,11.4,k**1.35);q=on_body(A,look_s);eye=s.cam_at+np.array([.16*math.sin(t*.63),.12*math.sin(t*.47+1),.13*math.sin(t*.81+2)])+np.array([-1.2,0,.2])*k;return look(eye,q+np.array([0,0,mix(-.15,.1,k)]),mix(56,66,ss(67.6,71.,t)),roll=1.2*math.sin(t*.5),lens=.010,focus=np.linalg.norm(q-eye)*.92)
    def frame(s,f):
        t=s.t0+f/FPS;P=s.pose(t)
        if s.W is None:s.build(P)
        W=s.W;W.move(P);cam=s.cam(t,W.A);lv,sh=s.dr.strings(t,rest=.13);sub=s.dr.sub(t);W.lev=lv;u=s.dr.since_low(t);beat=min(.35*sub+math.exp(-u*5.)*.9,1.2);W.d.set(**SEA,zc=s.ice,time=t*.55);Q=W.light(lv,power=2.3*(1+.35*sub),vis=20,shake=sh,extra=W.own(k=1+.4*sub,beat=beat))
        c=s.cam_at;M=sparks_on(motes(W.L,[c-[14,14,6],c+[14,8,9]],n=3400,amt=.7,t=t*.25),s.dr,t);x=W.d.shot(cam,W_,H_,s.spp,1,threads=np.concatenate([Q,M,W.body(cam,beat=beat,glow=4.5,pulse=u if u<2 else None),wake(s.pose,t*FPS,key=s.name,amt=.9+.5*sub)]),minpx=.55,seed=int(f)+1,lit=s.lit);return grade(x,1.22,bl=.12,seed=int(f))
class Drop(Shot):
    """0:13.  inside the ribs, almost dark.  the bass lands, and it breathes in for the first time in a very long while"""
    name='drop';t0=11.0;t1=17.55;lit=(1120,630);spp=3;hit=13.50
    def setup(s):
        n=s.dr.notes;s.ribnotes=[(t,(k-18)/19.,q) for t,k,q in n];r=np.random.default_rng(5);s.r=r
    def pose(s,t):
        """a shudder when the bass lands, then a slow breath that lifts the back and opens the ribs"""
        u=t-s.hit;shake=math.exp(-max(u,0)*4.2)*math.sin(max(u,0)*27.)*ss(0,.14,u);air=(ss(.35,2.35,u)-ss(2.75,4.6,u)*.8);wake_=.5*(1-math.cos(min(max(u-.15,0)/2.4,1)*TAU))
        S=np.array(REST['spine'],float);k=np.arange(len(S));lift=np.interp(k,[0,1,3,5,7,10],[.02,.07,.15,.14,.05,0.]);S[:,2]+=lift*air+.018*shake*np.sin(k*1.7)+.05*wake_*np.interp(k,[0,4,7,10],[0,.3,1,.25])*math.sin(max(u-.15,0)*2.6);S[:,1]+=.05*wake_*np.sin(k*.8-max(u,0)*2.2)*np.interp(k,[0,3,10],[0,.4,1]);S[:,0]-=.03*air*np.interp(k,[0,10],[0,1])
        return dict(REST,spine=[tuple(p) for p in S],breath=1.55*air+.16*shake,head=(25.-2.2*air,-4.,3.),gape=4.+1.6*air)
    def strings(s,t):
        """here every note has its place along the ribs: low ones by the tail, high ones by the head"""
        S=s.W.S;lv=np.full(47,.0);sh=np.zeros(47);u=t-s.hit;low=.004+.040*ss(0,.8,u)+.17*s.dr.sub(t)*(u>0)
        pos=[(w[1]*2+(w[2]<0)) if w[0]=='rib' else None for _,_,w in S];order={p:i for i,p in enumerate(pos) if p is not None}
        for i,p in enumerate(pos):
            if p is None:lv[i]=low*.55
            else:
                run=u-.030*(13-p//2)            # the light runs from the tail to the head
                lv[i]=low+(.80*math.exp(-run*1.9)*min(run/.05,1) if run>0 else 0);sh[i]=.11*math.exp(-run*2.0) if run>0 else 0
        for a,x,q in s.ribnotes:
            d=t-a
            if -.01<=d<2.8:p=27-int(round(x*27));i=order[p];v=q*min(max(d+.012,0)/.02,1)*math.exp(-d*1.9);lv[i]=max(lv[i],1.15*v);sh[i]=max(sh[i],.075*v)
        return np.minimum(lv,1.35),sh
    def weave(s,t):
        """after the bass, the first fine threads find their way from rib to rib"""
        J=s.W.J;u=t-s.hit-.25;Q=[]
        if u<=0:return np.zeros((0,16),np.float32)
        r=np.random.default_rng(11)
        for j in range(13):
            for g in(1,-1):
                C=[]
                for i in(j,j+1):p,R=J['v'][NC+i];Rb,pb=rib_move(i,J['breath']);C.append(p+(rib_curve(i,60)@Rb.T+pb)*[1,g,1]@R.T)
                for m in range(9):
                    a=r.uniform(.10,.92);b=np.clip(a+r.normal()*.22,.08,.95);t0=r.uniform(0,3.2)*.8+.05*(13-j);k=ss(t0,t0+.9,u)
                    if k<=0:continue
                    A,B=C[0][int(a*59)],C[1][int(b*59)];x=np.linspace(0,k,18)[:,None];X=A+(B-A)*x;X=X+np.array([0,0,-.10])*np.sin(math.pi*x)*r.uniform(.2,1)+.012*np.sin(x*9+t*2+j)*np.sin(math.pi*x);c=(.85+3.6*np.exp(-((x-k)/.12)**2)*(k<1))*np.array([.78,.88,1.])*r.uniform(.5,1.2);Q.append(lines_(X[None],np.broadcast_to(c,X.shape)[None],.0020))
        return np.concatenate(Q).astype(np.float32) if Q else np.zeros((0,16),np.float32)
    def silt(s,t):
        """the bed jumps, hangs, and slowly comes down again; a little runs off the bones as they lift"""
        r=np.random.default_rng(31);u=t-s.hit;o=[]
        if u>0:
            n=6500;x=r.uniform(-9.5,1.5,n);y=r.normal(size=n)*1.5+.2;v=np.abs(r.normal(size=n))*1.05*np.exp(-((y-.2)/2.4)**2)+.12;k=r.uniform(1.1,2.4,n);up=v*1.9/k*(1-np.exp(-k*u))-.045*u*r.uniform(.3,1.6,n);a=r.uniform(0,TAU,n);w=.35*(1-np.exp(-u*1.2));X=np.stack([x+w*np.cos(a+up*2.2)*.6-.10*u,y+w*np.sin(a+up*1.9)*.6+(y-.2)*.10*(1-math.exp(-u*2)),.06+np.maximum(up,0)],1);m=up>0;o.append(lit_points(s.W.L,X[m],r,.0030,.26*min(u/.06,1)*(.35+.65*math.exp(-u*.28)),each=(r.uniform(.05,1.,n)**2*1.7)[m]*np.clip((np.linalg.norm(X[m]-s.cam(t)[:3],axis=1)-1.1)/1.6,0,1)))
            n=1500;j=r.integers(0,14,n);g=r.choice([-1,1],n);f=r.uniform(.12,.8,n);t0=r.uniform(.0,2.6,n);w=u-t0;P=[];E=[]
            for i in np.where((w>0)&(w<2.6))[0]:p,R=s.W.J['v'][NC+j[i]];q=p+(s.ribs[j[i]][int(f[i]*59)]*[1,g[i],1])@R.T;P.append(q+[.05*math.sin(i+w[i]*2),.05*math.cos(i*2+w[i]*1.7),-.03-.42*(w[i]-(1-math.exp(-w[i]*3))/3)]);E.append(math.sin(math.pi*min(w[i]/2.6,1))**.5)
            if P:o.append(lit_points(s.W.L,np.array(P),r,.0030,.42,each=np.array(E)))
        return np.concatenate(o) if o else np.zeros((0,16),np.float32)
    def cam(s,t,A=None):
        u=t-s.hit;k=ss(11,17.8,t);push=.34*(1-math.exp(-max(u,0)*9))*math.exp(-max(u,0)*1.1);eye=np.array([mix(-8.15,-6.75,k)-push,.36+.10*math.sin(t*.5),.93+.07*math.sin(t*.7+1)+.22*k]);jolt=.020*math.exp(-max(u,0)*6)*(u>0);return look(eye,(-2.2+.5*k,.20+.12*math.sin(t*.4)+jolt*math.sin(u*43),1.28+.10*k+jolt*math.cos(u*51)),mix(72,77,k),roll=1.1*math.sin(t*.43),lens=.006,focus=3.2,near=1.7)
    def frame(s,f):
        t=s.t0+f/FPS;P=s.pose(t)
        if s.W is None:s.W=Stirring(P);s.ribs=[rib_curve(j,60) for j in range(14)]
        W=s.W;W.pose(P);u=t-s.hit;lv,sh=s.strings(t);dust=math.exp(-max(u,0)*.75)*(u>0)*min(u/.10,1) if u>0 else 0.;sub=s.dr.sub(t)
        W.d.set(sig=(.100,.060,.040),scat=.013+.009*dust,up=tuple(np.array([.50,1.35,2.0])*(.34+.25*ss(0,2,u))),amb=(.0008,.0030,.0056),amb_dn=.12,bed=.8+3.2*dust,zc=10.,zb=0.,time=t*.6);Q=W.light(lv,power=1.35*(1+.25*sub*(u>0)),vis=20,shake=sh)
        M=sparks_on(motes(W.L,[(-13,-5,.05),(5,6,5)],n=2400,amt=.30,t=t*.4),s.dr,t);x=W.d.shot(s.cam(t),W_,H_,s.spp,1,threads=np.concatenate([Q,M,s.silt(t),s.weave(t)]),minpx=.55,seed=int(f)+1,lit=s.lit);# the eye closes a little when it gets bright, and takes a moment to do it
        br=np.mean([s.strings(t-q)[0].mean() for q in(.05,.15,.28,.42,.6)]);return grade(x,1.42/(1+1.15*br)*ss(-.1,.7,t-s.t0),bl=.11,seed=int(f))
def ease(u,K):
    """(time, value) pairs, joined smoothly"""
    from scipy.interpolate import PchipInterpolator as Pc
    x,y=zip(*K);return float(Pc(x,y)(min(max(u,x[0]),x[-1])))
HIT=121.672
def crack_map(seed=4,arms=13,R=15.):
    """how lake ice breaks from one blow: arms that wander and fork, and pieces of rings that join them.  (n, 7): from, to, when, width"""
    r=np.random.default_rng(seed);S=[]
    def walk(p,a,L,b0,w,dep):
        n=max(int(L/.55),2);q=np.array(p,float)
        for i in range(n):
            a+=r.normal()*.34;z=q+np.array([math.cos(a),math.sin(a)])*.55*r.uniform(.5,1.5);f=1-i/n;S.append([*q,*z,b0+np.linalg.norm(q),w*(.22+.78*f)]);q=z
            if dep<2 and r.random()<.20:walk(q,a+r.choice([-1,1])*r.uniform(.45,1.05),L*f*r.uniform(.25,.55),b0,w*.55,dep+1)
    for k in range(arms):a=k/arms*TAU+r.normal()*.14;walk([math.cos(a)*.3,math.sin(a)*.3],a,r.uniform(.45,1.)*R,0,1.,0)
    for rad in(2.4,5.2,9.):
        for k in range(16):
            if r.random()<.5:a=k/16*TAU+r.normal()*.08;q=np.array([math.cos(a),math.sin(a)])*rad*r.uniform(.85,1.15);walk(q,a+math.pi/2,rad*TAU/16*1.2,.4,.45,2)
    return np.array(S)
CR=None
def crack_lines(reach_,bright,tip=0.,z=0.,rad=.010,hole=0.,cold=(.62,.88,1.),hot=(1.,.80,.50)):
    global CR
    if CR is None:CR=crack_map()
    c=CR[(CR[:,4]<reach_)&(np.linalg.norm(CR[:,:2],axis=1)>hole)]
    if not len(c) or bright<=0:return np.zeros((0,16),np.float32)
    near=np.exp(-(reach_-c[:,4])/1.3)*tip;b=(bright*np.exp(-c[:,4]*.10)+near*bright*3)[:,None]*c[:,5:6];C=np.array(cold)*b+np.array(hot)*(near*bright)[:,None]*c[:,5:6];q=np.zeros((len(c),16),np.float32);q[:,0:2]=c[:,:2];q[:,3:5]=c[:,2:4];q[:,2]=q[:,5]=z;q[:,6:9]=q[:,9:12]=C;q[:,12]=rad*(.4+.8*c[:,5]);return q
class Under(Shot):
    """1:58.  the drums are gone.  it hangs under the ice, gathers itself, and goes"""
    name='under';t0=118.3;t1=HIT;ice=0.
    def setup(s):s.path=Path([(-46,5,-23.5),(-31,3.2,-21.8),(-21.5,2.,-19.4),(-14.4,1.1,-16.),(-9.2,.6,-12.4),(-4.6,.2,-7.6),(-1.5,0,-3.),(0,0,0),(3.5,0,8.5)]);k=int(np.argmax(s.path.C[:,2]>1.));s.L0=float(np.interp(0,s.path.C[:k,2],s.path.L[:k]))
    def tip(s,t):return ease(t,[(118.2,-9.4),(119.4,-8.95),(119.95,-8.75),(120.25,-7.95),(120.75,-6.35),(121.05,-4.9),(121.4,-2.2),(HIT,.05),(HIT+.3,2.7)])
    def pose(s,t):
        # wound up slowly, let go twice: the tail comes down with the bass at 120.0 and 120.9
        # (every bass hit is one stroke: down at 120.0, up at 120.9, down again as it strikes the ice)
        ph=ease(t,[(118.2,-1.02*math.pi),(118.9,-.84*math.pi),(119.45,-.55*math.pi),(119.78,-.24*math.pi),(120.02,.02*math.pi),(120.45,.52*math.pi),(120.89,1.02*math.pi),(121.30,1.53*math.pi),(HIT,2.0*math.pi),(HIT+.4,2.45*math.pi)]);amp=ease(t,[(118.2,.34),(118.9,.44),(119.5,.86),(120.0,1.06),(120.5,1.10),(120.9,1.14),(HIT,1.05),(HIT+.4,.9)]);pin=ss(120.7,121.5,t);sway=.12*math.sin(t*1.1)
        A=[dict(e=-.05-.30*pin+sway*g,e1=.42-.2*pin,w=.18+.85*pin,w1=.42+.35*pin,flap=1.-.6*pin) for g in(1,-1)];return swim(s.path,s.L0+s.tip(t)-4.86,ph+STROKE-math.pi*.0,amp=amp,roll=-12-8*ss(118.4,121.7,t)-16*pin,t=t,breath=ss(118.4,119.9,t)-.75*ss(120.0,121.6,t),gape=5.5-3.8*ss(119.6,120.8,t),eye=blink(t,(119.0,)),seed=5,arms=A)
    def cam(s,t,A=None):
        u=t-118.3;k=ss(119.9,HIT,t);tip=s.tip(t);eye=np.array([mix(-13.2,-8.2,k)+.12*math.sin(t*.9),-24.5+.55*u*.3+.10*math.sin(t*.7),mix(-16.8,-12.6,k)]);aim=np.array([mix(-15.4,-8.2,ss(118.6,121.9,t)),.5,mix(-12.6,-7.2,ss(118.6,121.9,t))])+np.array([-1.2,0,-2.7])*ss(119.6,120.4,t)*(1-.8*ss(121.0,121.65,t));jolt=.05*math.exp(-abs(t-120.93)*7);return look(eye,aim+np.array([jolt*math.sin(t*61),0,jolt*math.cos(t*53)]),mix(62,60,k)+11*ss(119.7,120.5,t)*(1-.75*ss(121.15,121.65,t)),roll=-3+2.*math.sin(t*.4),lens=.010,focus=24.)
    def frame(s,f):
        t=s.t0+f/FPS;P=s.pose(t)
        if s.W is None:s.build(P)
        W=s.W;W.move(P);cam=s.cam(t);quiet=1-ss(119.8,120.2,t);lv,sh=s.dr.strings(t,rest=.10);sub=s.dr.sub(t);W.lev=lv;near=ss(-3.5,0,s.tip(t));beat=.55*sub+.10+.45*ss(119.5,121.6,t);S=dict(SEA,sig=(.040,.026,.019),scat=.0085,up=(.46,1.20,1.75));W.d.set(**S,zc=0.,time=t*.5);Q=W.light(lv,power=2.2,vis=21,shake=sh,extra=W.own(k=.75+.5*sub+.5*near,beat=beat))
        M=sparks_on(motes(W.L,[(-13,-13,-30),(13,13,-.2)],n=3600,amt=.8,t=t*.12),s.dr,t);x=W.d.shot(cam,W_,H_,s.spp,1,threads=np.concatenate([Q,M,W.body(cam,beat=beat,glow=3.6,amt=.72+.28*(1-quiet)),wake(s.pose,t*FPS,key=s.name,amt=1.6),crack_lines(17*ss(121.33,HIT+.05,t)**1.4,6.*ss(121.30,HIT,t),1.,-.34,.017)]),minpx=.60,seed=int(f)+1,lit=s.lit);return grade(x,1.75+.5*ss(121.3,HIT,t),bl=.13,seed=int(f))
class Breach(Shot):
    """2:02.  the same second, seen from the shore: the lake opens, and it does not fall back"""
    name='breach';t0=HIT;t1=128.45;S=1.25;O=np.array([0.,41.,-1.2])
    def setup(s):
        s.path=Path([(0,.6,-44),(0,.3,-26),(0,0,-10),(0,0,0),(-.15,0,6.5),(-1.3,-.4,12.),(-4.9,-1.0,16.0),(-10.6,-1.2,18.0),(-18,-.4,18.0),(-28,1.5,16.8)]);k=int(np.argmax(s.path.C[:,2]>1.));s.L0=float(np.interp(0,s.path.C[:k,2],s.path.L[:k]));r=np.random.default_rng(2)
        import stagehand as SH,engine as En;s.SH=SH;s.En=En;s.F=SH.Film([dict(t=900.,w='sky',kind='pip',u=0,v=.5,c='gold',c2='gold',r=.1)],1000.,looks=[(HIT-2,(0,41))]);s.F.lake(0,1000,[(0,(0,0,.96)),(1,(0,0,.96))],extra=s.scene)
        s.P0=lb.floes();s.kick=[]
        for m,c in s.P0:
            q=np.linalg.norm(c[:2]);a=math.atan2(c[1],c[0])+r.normal()*.25;near=math.exp(-(q/2.6)**2);v=near*r.uniform(5.5,11.)+r.uniform(.2,1.4)*(q<4.2);o=near*r.uniform(1.6,4.2)+.5*(q<4.2)*r.random();ax=unit(np.array([-math.sin(a),math.cos(a),r.normal()*.35]));s.kick.append((np.array([math.cos(a)*o,math.sin(a)*o,v]),ax,r.uniform(.5,3.0)*(near+.12)*r.choice([1,1,1,-1]),q,r.uniform(.03,.30)))
        s.skins={}
    def d(s,t):
        u=t-HIT
        if u<0:return -4.81+10.8*u
        return 1.55*7.6*(1-math.exp(-u/1.55))+3.25*u-4.86+.05
    def pose(s,t):
        u=t-HIT
        ph=ease(u,[(-.4,1.55*math.pi),(0,2.0*math.pi),(.5,2.48*math.pi),(1.4,3.08*math.pi),(2.3,3.42*math.pi),(3.38,4.02*math.pi),(4.06,4.46*math.pi),(5.8,5.7*math.pi),(7,6.6*math.pi)])+STROKE;amp=ease(u,[(-.4,1.14),(0,1.05),(.6,.72),(1.6,.46),(2.6,.62),(3.4,.88),(6,.95)]);x=max(u-.18,0);o=1-math.exp(-1.7*x)*(math.cos(2.2*x)+1.7/2.2*math.sin(2.2*x))      # the wings open too far, and settle
        A=[dict(e=-.42+.62*o+.10*g*math.sin(u*.9),e1=.20+.34*o,w=1.05-.92*o,w1=.80-.34*o,flap=.35+.75*ss(1.6,3.2,u)) for g in(1,-1)];roll=ease(u,[(-.1,58),(.9,34),(2.2,6),(3.6,-14),(6,-20)]);return swim(s.path,s.L0+s.d(t),ph,amp=amp,roll=roll,t=t,breath=ss(.4,2.0,u)-.6*ss(2.6,4.6,u),gape=ease(u,[(-.1,1.7),(.8,3.),(1.9,8.6),(3.2,6.4),(6,6.2)]),eye=blink(t,(HIT+2.75,)),bend=ease(u,[(0,0),(1.2,.16),(2.6,.05),(6,0)]),up=(0,.94,.34),seed=5,arms=A)
    def view(s,t):
        u=t-HIT;j=math.exp(-u*4.2);cy=ease(u,[(0,-.34),(.35,-.31),(1.4,-.08),(2.6,.055),(6,.075)]);zm=ease(u,[(0,.60),(.3,.615),(1.6,.78),(3.0,.90),(6,.925)]);cx=ease(u,[(0,0),(1.6,-.02),(6,-.055)]);return (cx+.012*j*math.sin(u*63),cy+.016*j*math.cos(u*71),zm)
    def K(s,X):return np.asarray(X)*s.S+s.O
    def pieces(s,t):
        """where every broken piece of ice is now, in the whale's own metres"""
        u=max(t-HIT,0);G=[]
        for (m,c),(v,ax,w,q,t0) in zip(s.P0,s.kick):
            q_=max(u-(t0 if q>2.2 else 0)*.5,0);g=6.2;z=v[2]*q_-.5*g*q_*q_;T=2*v[2]/g;land=q_>T
            if land:q2=q_-T;hz=T+(1-math.exp(-q2*2.6))/2.6;z=max(.55*math.exp(-q2*3.2)*abs(math.sin(q2*5.2))*min(v[2]/6,1),0);turn=w*(T+(1-math.exp(-q2*4.))/4.)
            else:hz=q_;turn=w*q_
            a=turn;k=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);R=np.eye(3)+math.sin(a)*k+(1-math.cos(a))*k@k
            # pieces that stay lift their inner edge as the back goes past, then rock
            if q>1.7 and v[2]<3:n=np.array([-c[1],c[0],0])/max(q,.1);lift=.50*math.exp(-((q-2.)/1.5)**2)*(ss(.0,.35,u)*(1-.55*ss(.6,3.6,u)))+.06*math.exp(-u*.8)*math.sin(u*4.+q);k=np.array([[0,-n[2],n[1]],[n[2],0,-n[0]],[-n[1],n[0],0]]);R=(np.eye(3)-math.sin(lift)*k+(1-math.cos(lift))*k@k)@R;z+=lift*.5
            hole=max(np.linalg.norm((c+[v[0]*hz,v[1]*hz,0])[:2]),1e-3);p=c+np.array([v[0]*hz,v[1]*hz,z+.03+.06*(land and v[2]>3)]);
            if land and hole<2.3 and v[2]>2:p[2]=-.25-.20*math.sin(u+q)                                              # it came down in the water
            G.append((R,p))
        return G
    def skin_at(s,k):
        """a coarse body every tenth of a second, for the water that runs off it"""
        if k not in s.skins:
            if not hasattr(s,'low'):s.low=Alive(s.pose(HIT+.01),n=60,m=90,wm=16,fm=10)
            s.low.move(s.pose(HIT+k*.1));s.skins[k]=[X.astype(np.float32) for X,_,_,_ in s.low.L]
        return s.skins[k]
    def water(s,t,L):
        """spray from the blow, and water that lets go of its body all the way up"""
        u=t-HIT;r=np.random.default_rng(77);o=[];n=5200;a=r.uniform(0,TAU,n);q=np.abs(r.normal(size=n));v=r.uniform(2.,13.5,n)*np.exp(-q*.42);h=(1.0+2.4*q)*r.uniform(.5,1.3,n);k=r.uniform(.55,1.9,n);e=(1-np.exp(-k*u))/k;z=v*e-4.0*(u-e)/k*1.;X=np.stack([np.cos(a)*(1.2+h*e),np.sin(a)*(1.2+h*e),z],1);m=z>0;o.append(lit_points(L,X[m],r,.016,.50*math.exp(-u*.5),sky=(.12,.24,.30),each=r.uniform(.3,1.5,int(m.sum()))))
        n=4200;te=np.sort(r.uniform(.05,4.6,n));pick=r.random((n,3));w=u-te;P=[];E=[]
        for i in np.where((w>0)&(w<1.9))[0]:
            kk=int(te[i]*10);B=s.skin_at(kk);C=s.skin_at(kk+1);j=0 if pick[i,0]<.62 else 1 if pick[i,0]<.74 else 2 if pick[i,0]<.86 else 3;S_,S2=B[j],C[j];x=int(pick[i,1]*(S_.shape[0]-1));y=int(pick[i,2]*(S_.shape[1]-1));f_=te[i]*10-kk;p0=S_[x,y]*(1-f_)+S2[x,y]*f_;vel=(S2[x,y]-S_[x,y])*10*.55
            if p0[2]<.15:continue
            g=w[i];p1=p0+vel*g*math.exp(-g*.5)+np.array([0,0,-3.1*g*g]);
            if p1[2]>0:P.append(p1);E.append(math.exp(-te[i]*.45)*min(g/.05,1)*(1-g/1.9))
        if P:o.append(lit_points(L,np.array(P),r,.013,1.25,sky=(.10,.20,.25),each=np.array(E)*r.uniform(.4,1.6,len(E))))
        return np.concatenate(o)
    def scene(s,f,sc,t_,T):
        t=T;u=t-HIT;sub=s.dr.sub(t);pw=math.exp(-u*1.5);f.view=s.view(t);f.lean=(0,0);f.aur=.46+.50*ss(.5,3.6,u)+.24*sub;f.star=1.25;f.people=[];f.I['village']=np.array([.95,.95,.95])*(.36+.10*sub);f.I['tree']=.13;f.I['night']=.34;f.I['aur']=np.array([.30,.66,.95])*(.9+.6*ss(.5,3,u));f.I['fire']=.35;f.ex=6.6;f.snow=520;f.wind=(.5,.1)
        h=s.K(s.on)if hasattr(s,'on') else np.array([0,41,5.]);x=h[0]/31.;glow=(np.array([.34,.62,1.])*(.50+.35*sub)+np.array([1.,.52,.24])*.22)*(1+1.8*pw)*2.3;f.flash=np.stack([glow*(.35+max(-x,0)),glow*1.0,glow*(.35+max(x,0))]);f.hop=lambda i,t2:.30*max(0,math.sin(math.pi*min(max(u-.10-.02*(i%5),0)/.40,1)))*(.4+.6*((i*7)%5)/4)
        # a cloud of ice dust, thrown up and slowly carried off
        r=np.random.default_rng(9);D=[]
        for i in range(46):
            a=r.uniform(0,TAU);k=r.uniform(.8,1.7);e=(1-math.exp(-k*u))/k;w=r.uniform(1,3.4)*(.5+r.random());z=r.uniform(1.2,9.5)*math.exp(-w*.22);al=.42*min(u/.07,1)*math.exp(-u*r.uniform(.42,.80));
            if al>.004:D.append([math.cos(a)*(1.2+w*e*1.5)+.35*u,41+math.sin(a)*(1.2+w*e*1.2),-1.0+z*e*1.15,1.0+2.6*e*r.uniform(.6,1.3),.052,.070,.092,al,3,1,r.uniform(0,6)+u*.12,r.random()*9])
        f.spr=[q for q in f.spr]+D;f.deep=[s.hook(t)];f.gone=lambda x_,y_:math.hypot(x_,(y_-41))<7.6
    def hook(s,t):
        def go(sc,v,t2,out,zo,ice):
            W=s.W;OW,OH=W_,H_;hx=float(v[2]);S=s.S;cam=np.zeros(18,np.float32);cam[:3]=(np.array(sc.cam)-s.O)/S;R=np.array(sc.R);cam[3:6]=R[0];cam[6:9]=R[1];cam[9:12]=-R[2];cam[12]=hx*sc.tw;cam[13]=0;cam[14]=30.;cam[15]=0;cam[16]=float(v[0])*sc.tw;cam[17]=float(v[1])*sc.th;s.camera=cam
            yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32);vx=(2*(xx+.5)/OW-1)*cam[12]+cam[16];vy=(1-2*(yy+.5)/OH)*cam[12]*OH/OW+cam[17];ln=np.sqrt(1+vx*vx+vy*vy);u=t-HIT;G_=.150
            # the water in the hole: black, with the whale's light in it
            n=60;a=np.arange(n)/n*TAU;r=np.random.default_rng(5);rr=(1+.10*np.sin(a*3+1)+.07*np.sin(a*7+2)+r.normal(size=n)*.05)*2.45*ss(-.05,.25,u);H=np.c_[np.cos(a)*rr,np.sin(a)*rr,np.zeros(n)];q=(H-cam[:3])@np.stack([cam[3:6],cam[6:9],cam[9:12]],1);sx=((q[:,0]/q[:,2]-cam[16])/cam[12]*.5+.5)*OW;sy=(.5-(q[:,1]/q[:,2]-cam[17])/(cam[12]*OH/OW)*.5)*OH;m=np.zeros((OH,OW),np.uint8);cv2.fillPoly(m,[np.round(np.c_[sx,sy]*16).astype(np.int32)],255,cv2.LINE_AA,4);m=m.astype(np.float32)[...,None]/255
            cxy=np.array([sx.mean(),sy.mean()]);dd=np.exp(-(((xx-cxy[0])/(sx.max()-sx.min()+1)*2)**2+((yy-cxy[1])/(sy.max()-sy.min()+1)*2)**2)*1.5)[...,None];rho=np.sqrt(((xx-cxy[0])/(sx.max()-sx.min()+1)*2)**2+((yy-cxy[1])/(sy.max()-sy.min()+1)*2)**2);rip=(.5+.5*np.sin(rho*17-u*9+1.3*np.sin(np.arctan2((yy-cxy[1])*2.4,xx-cxy[0])*3+u)))[...,None]**3;rim=np.exp(-((rho-.97)/.10)**2)[...,None];col=np.array([.0006,.0018,.0028])+(dd*np.array([.0040,.0145,.0225])*(1.3*math.exp(-u*.7)+.35)+rip*np.array([.0025,.0085,.0125])*(.25+math.exp(-u*.35)))+rim*np.array([.010,.018,.023])*.8;out[...,:3]=out[...,:3]*(1-m)+col*m;ice*=1-m[...,0]*.8
            W.d.set(sig=(.0004,)*3,scat=0.,up=(0,0,0),amb=tuple(np.array([.012,.045,.060])*1.1),amb_dn=.55,bed=0.,zc=1e3,zb=-1e3);C_,A_=W.d.shot(cam,OW,OH,3,1,raw=True,seed=int(t*30)+1);cov=np.clip(np.linalg.norm(A_[...,3:6],axis=2),0,1);zk=A_[...,6]/ln*S;near=(zk<zo+.4)
            al=(cov*near)[...,None];out[...,:3]=out[...,:3]*(1-al)+C_*G_*al;zo[near&(cov>.5)]=zk[near&(cov>.5)]
            k_=8;mk=np.zeros((OH//k_,OW//k_),np.float32);B=np.stack([cam[3:6],cam[6:9],cam[9:12]],1)
            for X,_,kd,_ in W.A.L:
                Y=X[::3,::2].reshape(-1,3);Y=Y[Y[:,2]>0];
                if not len(Y):continue
                q=(Y-cam[:3])@B;px=(((q[:,0]/q[:,2]-cam[16])/cam[12]*.5+.5)*mk.shape[1]).astype(int);py=((.5-(q[:,1]/q[:,2]-cam[17])/(cam[12]*OH/OW)*.5)*mk.shape[0]).astype(int);g=(px>=0)&(py>=0)&(px<mk.shape[1])&(py<mk.shape[0]);mk[py[g],px[g]]=np.maximum(mk[py[g],px[g]],1. if kd=='body' else .6)
            mk=cv2.GaussianBlur(cv2.morphologyEx(mk,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),(0,0),.9);mk=cv2.resize(mk,(OW,OH),interpolation=cv2.INTER_CUBIC)[...,None];out[...,:3]*=1-.66*np.clip(mk,0,1)*(1-al)
            A2=np.zeros((OH,OW,7),np.float32);A2[...,6]=np.minimum(zo/S*ln,1e4);T_=s.T;b=np.zeros((OH,OW,3),np.float32);D.deep_threads(p(cam),OW,OH,len(T_),p(T_),p(f32((0,0,0))),p(A2),p(b),ct.c_float(.55));out[...,:3]+=b*G_
            # and all of it again, upside down in the ice
            M=T_.copy();M[:,2]*=-1;M[:,5]*=-1;keep=(T_[:,2]>0)&(T_[:,5]>0);M=np.ascontiguousarray(M[keep]);M[:,6:12]*=np.where(M[:,13:14]>0,.035,1.);M[:,12]*=1.6
            def refl(bf):
                h,w=bf.shape[:2];A3=np.zeros((h,w,7),np.float32);A3[...,6]=1e4;e=np.zeros((h,w,3),np.float32);D.deep_threads(p(cam),w,h,len(M),p(M),p(f32((0,0,0))),p(A3),p(e),ct.c_float(.6));bf+=e*G_*1.15
            return refl
        return go
    def frame(s,f):
        t=s.t0+f/FPS;P=s.pose(t)
        if s.W is None:
            def pieces(d):s.fl=[d.mesh(m,FLOE,i*.37) for i,(m,c) in enumerate(s.P0)];return []
            s.W=Moving(P,ice=None,extra=pieces);put=s.W.put
        W=s.W;W.A.move(P);W.P=P;W.S=strings(W.A.J);W.hp,W.hR=W.A.heartat;d=W.d;d.clear()
        for n,R,q in W.A.O:d.inst(W.id[n],R,q,d.BAKED)
        for i in(0,1):q,F=W.A.eyeframe(i);d.inst(W.em,F,q,(1,.62,0,0))
        for i,(R,q) in zip(s.fl,s.pieces(t)):d.inst(i,R,q,(1,0,0,0))
        d.commit();u=t-HIT;lv,sh=s.dr.strings(t,rest=.16);sub=s.dr.sub(t);W.lev=lv;beat=min(.5*sub+math.exp(-s.dr.since_low(t)*4.)*.7,1.2);Q=W.light(lv,power=2.5*(1+.3*sub),vis=21,shake=sh,extra=W.own(k=1.7+.5*sub,beat=beat));s.on=on_body(W.A,2.6);v=s.view(t);cam=np.zeros(18,np.float32);cam[:3]=(np.array([0,0,8.5])-s.O)/s.S
        pu=s.dr.since_low(t);B_=W.body(cam,beat=beat,glow=4.2,amt=1.0,pulse=pu if pu<2 else None);cold=B_[:,6]<B_[:,8]*1.02;B_[cold,6:12]*=np.array([.62,.92,1.16]*2,np.float32);T_=np.concatenate([Q,B_,wake(s.pose,t*FPS,key=s.name,amt=.9,colour=(.45,.8,1.)),s.water(t,W.L),crack_lines(5+22*(1-math.exp(-u*5.)),4.2*math.exp(-u*.55)+.5,math.exp(-u*4),.02,.022,hole=2.6)]);s.T=np.ascontiguousarray(T_,np.float32);return s.F.picture(t)
SHOTS=dict(swim=Swim,drop=Drop,under=Under,breach=Breach)
def run(name,a,b,step=60):
    s=SHOTS[name]();n=round((s.t1-s.t0)*FPS);b=min(b,n);o=f'{CLIPS}/{name}';os.makedirs(o,exist_ok=True)
    for i in range(a,b,step):
        f_=f'{o}/{i:05d}.mp4'
        if os.path.exists(f_):continue
        t=time.time();tmp=f_[:-4]+'.tmp.mp4';p_=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W_}x{H_}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
        for f in range(i,min(i+step,b)):p_.stdin.write(np.ascontiguousarray(s.frame(f)).tobytes())
        p_.stdin.close();p_.wait()==0 and os.replace(tmp,f_);print(name,i,round((time.time()-t)/(min(i+step,b)-i),1),'s each',flush=True)
def join(name,out,delay=0.):
    s=SHOTS[name];o=f'{CLIPS}/{name}';L=sorted(q for q in os.listdir(o) if q.endswith('.mp4') and 'tmp' not in q);open(o+'/list.txt','w').write(''.join(f"file '{o}/{q}'\n" for q in L));d=s.t1-s.t0
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',o+'/list.txt','-ss',f'{s.t0-delay:.3f}','-t',f'{d:.3f}','-i',SONG,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-af',f'afade=t=in:d=0.12,afade=t=out:st={d-.35:.3f}:d=0.35','-shortest','-movflags','+faststart',out],check=True)
if __name__=='__main__':
    n=sys.argv[1]
    if sys.argv[2]=='sheet':SHOTS[n](True).sheet()
    elif sys.argv[2]=='still':
        s=SHOTS[n]();I=[]
        for t in map(float,sys.argv[3:]):q=time.time();I.append(s.frame(round((t-s.t0)*FPS)).copy());print(t,round(time.time()-q,1),'s',flush=True)
        os.makedirs(CLIPS,exist_ok=True);c=1 if len(I)<3 else 2;I+=[np.zeros_like(I[0])]*(-len(I)%c);save(CLIPS+f'/{n} stills.jpg',np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]))
    elif sys.argv[2]=='join':join(n,sys.argv[3])
    else:run(n,int(sys.argv[2]),int(sys.argv[3]))
