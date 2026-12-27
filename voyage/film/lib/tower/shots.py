"""the shots at the Honeysuckle Tower. each: world() once, then scene(w,s,dt) sets everything for second s and gives (camera now, camera dt later, {moving thing: how it moved})"""
from tset import *
def arc(az_,r,y):a=math.radians(az_);return np.array([math.sin(a)*r,y,-math.cos(a)*r])
def key(K,s):
    """keys [t, a, b, c …] followed smoothly, through every key"""
    from scipy.interpolate import CubicSpline
    k=id(K)
    if k not in _C:q=np.array(K,float);_C[k]=CubicSpline(q[:,0],q[:,1:],bc_type='natural')
    return _C[k](s)
_C={}
class Base:
    ex=.80;look=dict(sat=1.06);blur=True;half=1.;mend=False   # half: how long the shutter is open for the ship, against the camera's. mend: see tload
    def world(s):
        w=tload(cleared,mend=s.mend);w.ship=Ship(w);s.light(w);w.commit();return w
    def move(s,w,t,dt,cam,ship=None,k=0):
        """puts the ship (ship(t) -> 4x4) and gives what scene() must give"""
        mv={}
        if ship:M=ship(t);w.ship.put(w,k,M);mv[k]=ship(t+dt*s.half)@np.linalg.inv(M)
        else:w.thing(k)
        return cam(t),cam(t+dt),mv
class Gold(Base):
    """first hard gold: sun low from the front left of the Tower through a gap in the clouds that lies on the Tower; the wood and the road in violet shade"""
    lamp=1.;ex=.86
    def light(s,w):
        w.mood(dict(GOLD,fogc=(.20,.235,.49)));w.S.spare[0]=.5;w.S.spare[1]=.42;w.gain(2,s.lamp);w.gain(5,.45);spot((0,150,0),GOLD['sun'],120,46,.07);bake(w,'gold4',8,2);front(0);s.air(w);sunface(GOLD['sun'],(26,13,5),.75,.9)
        if os.path.exists(PANO['gold']):sky('gold',s.ex,k=.80,kr=.9,tint=(.82,.95,1.15),low=.38)
    def air(s,w):mist(.0030,5.,12.,torn=.9,size=70.,wob=6.,haze=.25,hsize=160.)
class F1(Gold):
    """over the lantern road to the gate, low and fast, blossoms passing"""
    lamp=1.6;ex=.70;shut=1/96
    K=[[-.3,2.5,3.6,252,  0,16,60, 64,2.5],[0,2.2,3.3,238,  0,16,50, 64,2.],[1.27,-2.6,2.9,182,  .5,20,40, 64,-2.2],[2.54,1.6,3.6,124,  0,27,34, 65,1.6],[3.4,.3,5.2,84,  0,36,30, 67,0.],[3.9,0,7.6,64,  0,46,26, 68,0.]]
    def cam(s,t):q=key(s.K,t);b=-.10*sum(math.exp(-((t-h-.05)/.07)**2) for h in(.02,.64,1.27,1.91,2.54));return look(q[:3]+[0,b,0],q[3:6],q[6],roll=q[7],near=.3)
    def light(s,w):super().light(w);w.pet=Petals(900,(46,26,60),(.07,.16))
    def air(s,w):mist(.0040,2.,7.,torn=.95,size=36.,wob=3.,haze=.25)
    def scene(s,w,t,dt):c=s.cam(t);w.pet.put(w,1,t,c[:3]+c[9:12]*24+[0,6,0],wind=(3.5,-.7,2.),seen=c[:3],clear=3.2,near=.015);s.lanterns(w,c);return s.move(w,t,dt,s.cam)
    def lanterns(s,w,c,k=1.,ahead=26):
        """the sixteen nearest burn; the farthest of them fades to nothing, so that none is ever switched"""
        G=roadlamps();q=c[:3]+c[9:12]*[1,0,1]*ahead;d=np.hypot(G[:,0]-q[0],G[:,2]-q[2]);i=np.argsort(d)[:16];far=d[i[-1]];w.lamps([(tuple(G[j]),.42,tuple(np.array([15.,7.0,1.9])*k*ss(far,far-14,d[j])),.010) for j in i])
class F2(Gold):
    """climbing round the shaded side of the Tower, leaves and blossoms lit from behind, until the sun breaks round its edge"""
    lamp=1.0;ex=.95;shut=1/110
    def exat(s,t):return 1.05-.17*ss(1.6,3.6,t)
    def air(s,w):w.mood(dict(GOLD,sig=.00010,g=.60));mist(.00009,5.,12.,torn=.9,size=70.,wob=6.,haze=.25,hsize=160.)
    #    t   az   r   y   aim-az  aim-up  fov roll
    K=[[-.3,56,72,56,24,.16,56,3.],[0,57,72,60,24,.16,56,3.],[1.3,65,69,85,24,.16,56,1.],[2.6,74,64,111,26,.12,57,-2.],[3.9,80,60,136,25,.08,58,-4.]]
    def cam(s,t):
        a,r,y,da,up,fv,ro=key(s.K,t);e=arc(a,r,y);d=np.array(az(a+180-da,math.degrees(up)));return look(e,e+d*50,fv,roll=ro,near=.4)
    def light(s,w):super().light(w);w.pet=Petals(420,(50,50,50),(.07,.18));w.gain(1,2.0);sunface(GOLD['sun'],(26,13,5),.75,.45);sky('gold',s.ex,k=.27,kr=.9,sat=1.25)
    def lanterns(s,w,c):
        G=votives();q=c[:3]+c[9:12]*17;d=np.linalg.norm(G-q,axis=1);i=np.argsort(d)[:16];far=d[i[-1]];w.lamps([(tuple(G[j]),.45,tuple(np.array([120.,55.,16.])*ss(far,far*.55,d[j])),.004) for j in i])
    def scene(s,w,t,dt):c=s.cam(t);w.pet.put(w,1,t,c[:3]+c[9:12]*20,wind=(4.,-1.,2.),seen=c[:3],clear=2.2,near=.0145);s.lanterns(w,c);return s.move(w,t,dt,s.cam)
class F3(Gold):
    """the whole Tower"""
    lamp=1.3;mend=True
    def cam(s,t):k=t/5.06;a=157-10*k;return look(arc(a,640+95*k,112+42*k),(10,131+3*k,8),53)
    def ship(s,t):a=math.radians(226-8.*t);r=122;y=190+4*math.sin(t*.7);return place((math.sin(a)*r,y,-math.cos(a)*r),yaw=math.atan2(-math.cos(a),-math.sin(a)),roll=-.10,pitch=.02)
    def scene(s,w,t,dt):w.thing(1);return s.move(w,t,dt,s.cam,s.ship)
class F4(Gold):
    ex=.62;half=.4;shut=1/72;mend=True
    """past the horned skull and the star wheel, the ship crossing"""
    def cam(s,t):k=ss(-1.,6.,t);e=np.array([100,186,118])*(1-k)+np.array([22,200,158])*k;return look(e,np.array([-2,197,18])*(1-k)+np.array([4,201,10])*k,57)
    def ship(s,t):return place((-52+14.5*t,207+1.2*math.sin(t*.9),84+3*t),yaw=math.radians(82),roll=.05*math.sin(t*.8)-.05,pitch=.015*math.sin(t))
    def light(s,w):super().light(w);w.pet=Petals(350,(90,60,90),(.09,.22))
    def scene(s,w,t,dt):c=s.cam(t);w.pet.put(w,1,t,(20,205,95),wind=(3.,-.8,1.),seen=c[:3],clear=5,near=.0148);return s.move(w,t,dt,s.cam,s.ship)
SHOTS=dict(f1=F1,f2=F2,f3=F3,f4=F4)
# ------------------------------------------------------------------ f5: night, then every light
MOONAZ=float(os.environ.get('MOONAZ',118))
NIGHT=dict(sun=az(MOONAZ,34),sunc=(1.05,1.55,2.9),sunr=.012,sky=(.030,.048,.135),gnd=(.012,.012,.028),fogc=(.018,.026,.075),sig=.0010,fogh=.010,g=.62,skyglow=.05)
class F5(Base):
    """night, moon, no lamp lit. then the light climbs from the gate to the crown and everything is alight on the last boom (s 4.42)"""
    ex=1.0;look=dict(sat=1.10);moon=2.8
    # warm light in the galleries and at the gate: place, strength
    GAL=[((0,12,46),1.),((-14,30,34),.7),((15,44,33),.9),((-20,62,30),1.),((18,78,30),1.),((-10,96,32),1.),((22,112,26),.9),((-24,124,24),.9),((-52,60,14),.8),((52,60,14),.8),((-52,112,14),.7),((52,112,14),.7),((0,150,52),.6)]
    def light(s,w):
        spot();sunface();w.mood(NIGHT);w.S.spare[0]=.35;w.S.spare[1]=.42;w.gain(0,s.moon);w.gain(2,1.);bake(w,'night4',8,2);mist(.0045,4.,16.,torn=.9,size=80.,wob=5.,haze=.25,hsize=170.);w.thing(1)
        if os.path.exists(PANO['night']):sky('night',s.ex,k=.72,kr=.9)
    def cam(s,t):k=t/8.44;return look(arc(173-5*k,590+100*k,58+30*k),(-70-8*k,136+4*k,0),56)
    def ship(s,t):return place((-104,226+.6*math.sin(t*.6),52),yaw=math.radians(-64+1.2*t),roll=.02*math.sin(t*.5),pitch=.01*math.sin(t*.4+1))
    def scene(s,w,t,dt):
        a=ss(3.0,4.42,t);y=-25+330*a**1.5;hit=math.exp(-max(t-4.42,0)/.6)*ss(4.36,4.43,t);b=(1.5+1.5*ss(3.,4.42,t)+1.1*hit)*(1+.03*math.sin(t*2.3)+.02*math.sin(t*5.1+1))
        front(1,y,22.,.0,b);g=ss(4.2,4.42,t)*(1+.5*hit);w.gain(5,.02+1.1*g);r=s.move(w,t,dt,s.cam,s.ship);L=[(q,1.6,tuple(np.array([165.,76.,21.])*k*b*ss(-14,14,y-q[1])),.004) for q,k in s.GAL if y>q[1]-14]
        if g>0:L+=[(q,r_,tuple(np.array(c)*2.2*g),.02) for q,r_,c,f in w.ship.lamps(1.)]
        w.lamps(L[:16]);return r
# ------------------------------------------------------------------ g5: hush, mist, horns
MISTY=dict(sun=az(356,8.),sunc=(.17,.15,.22),sunr=.09,sky=(.10,.11,.22),gnd=(.05,.05,.09),fogc=(.062,.060,.125),sig=.0010,fogh=.004,g=.70,skyglow=.0)
class G5(Base):
    """grey violet mist, a pale sun behind it; two horns and a wheel only guessed at, dark against the glow"""
    ex=.80;look=dict(sat=1.15);S0=.0072;S1=.0034
    def light(s,w):
        spot();w.mood(MISTY);w.gain(2,.10);import tset;tset._env[0]=None;bake(w,'mist4',5,1);w.thing(0);w.thing(1);front(0);w.lamps([])
        e=np.linspace(1.15,-.25,240)[:,None];a=np.arange(720)[None]*2*np.pi/720;d=np.stack([np.sin(a)*np.cos(e),np.sin(e)+0*a,-np.cos(a)*np.cos(e)],-1);k=np.clip(d@np.array(MISTY['sun']),-1,1);t=np.arccos(k);E=np.exp(-(t/.17)**2)*1.5+.55*np.exp(-(t/.42)**2)
        env(np.float32([.10,.10,.19])*(1-.35*np.clip(e/1.1,0,1))[...,None]+E[...,None]*np.float32([1.0,.80,.92]),-.25,1.15,1.,1.)
    def cam(s,t):k=t/2.13;return look((22-9*k,178+3*k,322-44*k),(-2,206,30),52,roll=1.2)
    def scene(s,w,t,dt):k=ss(-.6,2.5,t);mist(s.S0+(s.S1-s.S0)*k,190.,130.,torn=.95,size=70.,t=t*1.6,wob=30.,haze=.5,hsize=80.);return s.move(w,t,dt,s.cam)
SHOTS.update(f5=F5,g5=G5)
# ------------------------------------------------------------------ g2, g3: the three at the rail. the world here is the ship's own: x to port, y up, z to the bow
FIRST=dict(sun=az(118,4.),sunc=(34.,12.5,3.6),sunr=.012,sky=(.25,.33,.86),gnd=(.20,.13,.17),fogc=(.3,.2,.3),sig=.0,fogh=.0,g=.6,skyglow=.06)
RAIL=(2.875,1.012);HIMZ=-.60
def onrail(t,z,yaw,crouch=0.,turn_=0.,gaze=(0,0),open_=1.,arms=0.,lean=.10,wind=1.):
    """him on the handrail, the wind in his quills. yaw 0: looks out to port"""
    import terror as Tr
    s=math.sin;b=s(t*2.6);gust=.5+.5*s(t*2.1+.6)*s(t*.83+1.9);a=arms*(1+.06*s(t*5.1))
    h=[(-.125-.055*a,.035+.13*a+.010*s(t*6.3),.075-.03*a),(.125+.055*a,.035+.13*a+.010*s(t*5.7+1),.075-.03*a)]
    P=Tr.Pose((RAIL[0],RAIL[1],z),yaw=math.pi/2+yaw,lean=lean+.03*s(t*1.7),tilt=.05*s(t*1.15+.4)+turn_*.25,squash=1.-.13*crouch+.018*b,lift=-.018*crouch,feet=[(-.060,0,.020),(.060,0,.020)],hands=h,open=open_,gaze=gaze,spike=1.,smile=1.)
    P.rise=1.12+.16*gust+.05*s(t*9.)*wind;P.ears=(1.1+.12*s(t*7.3),1.1+.12*s(t*6.7+2))
    d=np.array([-.45,.10,-1.0])*(.012+.012*gust)*wind+np.array([s(t*11.),s(t*13.+1),s(t*9.7+2)])*.0014*wind;P.drag=tuple(rotate(d,-yaw));return P
def rotate(d,a):c,s=math.cos(a),math.sin(a);return np.array([c*d[0]+s*d[2],d[1],-s*d[0]+c*d[2]])
class Rail(Base):
    ex=.85;glow=.25;look=dict(sat=1.07);people=(('kore','kore_rail',-1.62,.5),('io','io_rail',.52,.4))
    def world(s):
        w=empty(.0075,80.);w.ship=Ship(w);s.cast(w);s.light(w);w.commit();return w
    def cast(s,w):
        import castp as C;w.C=C;w.folk={}
        for n,f,z,o in s.people:
            if os.path.isdir(C.HERE+'/../cast/'+f):w.folk[n]=(C.Cast(w,f),z,o)
        w.him=Him(near=s.near())
    def light(s,w):
        plate(None);spot();sunface(FIRST['sun'],(30,12,4),.75,.9);w.mood(FIRST);w.S.spare[0]=.5;w.S.spare[1]=0.;w.gain(5,.5);w.gain(4,1.);mist(0);front(0);w.lamps(s.fill)
        if os.path.exists(PANO['first']):sky('first',s.ex,k=.9,kr=.9)
    fill=[((-1.6,2.6,-3.6),.5,(5.,4.6,9.5),0.)]
    def pose(s,t):return onrail(t,HIMZ,0.)
    def near(s):return None
    def glints(s,P):return []
    def puthim(s,w,t,dt,k=2):
        s.him=w.him;P=s.pose(t);v,f=w.him.tri(P);w.thing(k,v,f);D.wood_own(k,None);rows=w.him.eyerows(P,pupil=1.,eyeglow=s.glow,wet=1.3);eyes(rows,s.glints(P),1.)
        a=np.eye(4);a[:3,:3]=P.R@P.B;a[:3,3]=P.out(P.body((0,.13,0)));Q=s.pose(t+dt);b=np.eye(4);b[:3,:3]=Q.R@Q.B;b[:3,3]=Q.out(Q.body((0,.13,0)));return b@np.linalg.inv(a)
    def scene(s,w,t,dt):
        if not hasattr(w,'set'):w.ship.put(w,0,np.eye(4));w.set=1
        L=[c.at((t+o)*30,(2.47,-.035,z),math.pi/2,about='world') for c,z,o in w.folk.values()]
        if L:w.thing(1,*w.C.join(*L))
        D.wood_own(0,p(f32(np.eye(4)[:3])));D.wood_own(1,None);m=s.puthim(w,t,dt);return s.cam(t),s.cam(t+dt),{2:m}
class G2(Rail):
    """all three from behind; the land and the edge of the sun come toward them"""
    SUN=az(118,3.4);ex=.82;fill=[((-1.6,2.6,-3.6),.5,(8.,6.8,15.),0.),((0.,3.7,-4.78),.4,(17.,7.,2.),0.),((0.,3.7,3.31),.4,(17.,7.,2.),0.),((-.8,2.35,1.7),.4,(7.5,5.2,8.6),0.)]
    def light(s,w):super().light(w);w.mood(dict(FIRST,sun=s.SUN,sunc=(28.,9.6,2.6)));sunface()
    A=[-.45,1.10,-1.24];B=[.25,1.13,-1.98];TA=[2.87,1.25,-.50];FOV=52;FOC=3.35
    def cam(s,t):k=t/5.06;e=np.array(s.A)*(1-k)+np.array(s.B)*k+[0,.012*math.sin(t*1.9),0];return look(e,np.array(s.TA)+[0,-.02*k,0],s.FOV-2*k,lens=.006,focus=s.FOC-.75*k,roll=1.0*math.sin(t*.9+.3),near=.1)
    def pose(s,t):
        turn=ss(2.0,2.9,t)*(1-ss(4.2,5.2,t));return onrail(t,HIMZ,.15-1.05*turn,crouch=1-ss(.2,1.5,t),turn_=-turn*.6,gaze=(-.5*turn,.35*turn),arms=ss(.5,1.6,t)*(1-.6*turn))
    LAND=MY+'/../../out/plates/';A0=121.24
    def scene(s,w,t,dt):
        n=round((s.A0+t)*24);f=s.LAND+f'g2.full/{n:05d}.jpg'
        if not os.path.exists(f):import glob;G=glob.glob(s.LAND+'g2.land/*.jpg');f=min(G,key=lambda q:abs(int(q[-9:-4])-n)) if G else f      # only for trying things out: the nearest one there is
        m=cv2.imread(f) if os.path.exists(f) else None
        if m is not None:
            x=unfilm(cv2.GaussianBlur(m,(0,0),1.5*m.shape[1]/1600)[...,::-1],1.);l=(x*np.float32([.25,.62,.13])).sum(-1,keepdims=True);m=np.float32(np.maximum(l+(x-l)*1.10,0)*np.clip(l/.30,.05,3)**.22*.80)      # behind the three, out of focus and a little deeper
        plate(None if m is None else m/s.ex);return super().scene(w,t,dt)
    def after(s,w,x,z,t):
        """the sun itself, brighter than a picture can hold, wherever nothing stands before it"""
        H,W=x.shape[:2];c=np.asarray(s.cam(t),float);q=np.array(s.SUN);zc=q@c[9:12]
        if zc<=0:return x
        u=(q@c[3:6]/zc/c[12]+1)*W/2;v=(1-q@c[6:9]/zc/c[12]*W/H)*H/2;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r=np.hypot(xx+.5-u,yy+.5-v)/W;free=1-np.clip(z[...,1],0,1);free=cv2.GaussianBlur(free,(0,0),W*.0012)
        return x+(np.float32([8.5,2.5,.55])*(1-np.clip((r-.0095)/.0018,0,1))[...,None]+np.float32([1.5,.42,.10])*(np.exp(-(r/.022)**2)+.35*np.exp(-r/.06))[...,None])*free[...,None]
class G3(Rail):
    """him, close, from outside the rail"""
    ex=.76;look=dict(sat=1.07,con=1.12);fill=[((6.,2.0,-3.5),.6,(1.0,1.1,3.2),0.),((1.5,2.2,-1.7),.25,(2.6,3.2,8.6),0.)]
    def light(s,w):super().light(w);w.mood(dict(FIRST,sunc=(11.,3.7,1.0),sky=(.20,.27,.80)));w.gain(5,.28);sky('first',s.ex,k=.62,kr=.7)
    def near(s):
        """where the lens stands, in his own space, for the fur at his mouth (terror.py)"""
        o=[]
        for t in(.1,1.2,2.4):P=s.pose(t);S=np.array([1+(1-P.squash)*.5,P.squash,1+(1-P.squash)*.5]);c=(np.asarray(s.cam(t),float)[:3]-P.at)@np.linalg.inv(P.R).T-[0,.07+P.lift,0];o.append((c@P.B)/S+[0,.07,0])
        return o
    GL=None
    def glints(s,P):
        """the bright low sky and a piece of blue, set once where they show best in both his eyes"""
        if s.GL is None:
            E=s.him.eyerows(s.pose(1.5));c=np.asarray(s.cam(1.5),float);R,U=c[3:6],c[6:9];m=np.mean([q[:3] for q in E],0);s.GL=[]
            for a,b,r,col,kind in((-.30,.34,.62,(52.,36.,20.),0),(.34,-.40,1.1,(2.6,4.2,9.5),2)):
                d=np.zeros(3)
                for q in E:
                    v=c[:3]-np.array(q[:3]);v/=np.linalg.norm(v);n=np.array(q[9:12])+a*R+b*U;n/=np.linalg.norm(n);d+=2*(n@v)*n-v
                s.GL.append([*(m+d/np.linalg.norm(d)*6.),r,*col,kind,.7,0])
        return s.GL
    def cam(s,t):k=t/2.52;return look((3.66-.05*k,1.02+.03*k,-.07-.13*k),(2.86,1.180,-.585),38,lens=.007,focus=.93-.08*k,roll=-1.4+.8*k,near=.05)
    def pose(s,t):
        bl=lambda c:math.exp(-((t-c)/.055)**2);k=ss(.55,1.15,t);return onrail(t,HIMZ,.30*k-.05,crouch=.45,gaze=(.35-.55*k,.10+.30*k),open_=1-.96*bl(.42),arms=.25,lean=.07)
SHOTS.update(g2=G2,g3=G3)
