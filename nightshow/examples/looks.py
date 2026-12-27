"""eight small scenes, five seconds each: one for every tool in the kit.   python3 examples/looks.py still 3 8 13 18 23 28 33 38   (or go / join, see engine/runner.py)
   copy the one you need and change it"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from runner import *
film=Film(end=40.,out=OUT+'looks');act=film.act;R=np.random.default_rng(7)

# 1  the mirror: stars fall on the water, and every one leaves a ring of light and a real wave
T1=np.arange(.5,5,.37);P1=np.stack([R.uniform(-2.5,2.5,len(T1)),0*T1,-R.uniform(1.5,9,len(T1))],1)
def drip(w,t,dt):
    for q,p in zip(T1,P1):
        if hit(q,t,dt):w.drop(p[0],p[2],.075,-.010)                # x, z, how wide, how deep
@act(0,5,((-9,-15,20,1536,.75),drip))
def mirror_(T):return dict(cam=cam_((0,1.2,5),(0,.5,-8),50,T,.7),parts=fallen(T,T1,P1),amp=.0008,expo=6.8,gstar=1.3)

# 2  lanterns: real paper, a real flame, the moon of one night on each
N=140;L0=np.stack([R.uniform(-26,26,N),R.uniform(-3,22,N),-R.uniform(3,60,N)],1);YA=R.uniform(-.4,.4,N)
def lamps(T,rise=.8):
    p=L0+np.stack([.3*np.sin(T*.4+np.arange(N)),rise*T+0*L0[:,0],0*L0[:,0]],1);k=np.nonzero(p[:,1]>.3)[0];A,U,d=lanterns(p[k],math.pi/2+YA[k]+.05*T,1.,1.,T,k);return dict(A=A,Ad=d,U=U,Ud=d)   # A above the water, U below it
@act(5,10)
def lantern_(T):return dict(cam=cam_((0,2.4,9),(0,6.5,-20),50,T,.8),focus=16.,K=22.,**lamps(T-5))

# 3  birds: a flock that turns as one
F=Flock(1500,4);COL=np.where(R.random(1500)[:,None]<.6,np.array([[.20,.112,.04]]),np.array([[.105,.10,.12]]))*(.5+1.2*R.random(1500)[:,None]**2)
@act(10,15)
def birds_(T):
    p,v,ph=F.fly(T,lambda t:V(-10+4*(t-10),19+3*math.sin(t),-46),lambda t:np.array([24.,9.,16.]),spin=.5);k=p[:,1]>.4
    return dict(cam=cam_((0,2.6,6),(0,12,-46),50,T,.9),parts=birds(p[k],v[k],ph[k],1.5,COL[k],T),lights=[[*p[i],7.,4.6,2.1] for i in range(0,1500,120)])

# 4  the whale: a way through the world, how far along it she is (in her own metres), the beat of her tail
WAY=[(-80,10,-70),(-40,15,-58),(0,19,-50),(40,22,-54),(80,24,-70)]
@act(15,20)
def whale_(T):
    w=whale(T,WAY,mix(24,46,(T-15)/5),2.1,TAU*T/4,amp=.9,roll=8,glow=1.3,wave=mix(-6,16,((T-15)%2)/2),lit=1.2)          # wave: where the light runs along her now, -6..16
    return dict(cam=cam_((0,1.8,4),(0,14,-50),56,T,.8),whales=[w],lights=[[0,8,-34,30.,22.,14.],[20,20,-30,24.,18.,12.]],wheel=.3,**lamps(T-15))

# 5  northern lights, and stars that turn
@act(20,25)
def aurora_(T):return dict(cam=cam_((0,2.2,6),(0,16,-60),58,T,.7),aurora=[curtain(T,-340,-420,420,46,190,.075,1),curtain(T+7,-430,-560,560,90,210,.04,4)],wheel=.5+.02*T,trail=(.16,36),gstar=1.6)

# 6  the truck: spray off four wheels, and drops that turn to light
road=lambda t:np.stack([9.*(np.asarray(t)-27.),0*np.asarray(t)-3.],1);yaw=lambda t:np.zeros(np.shape(t));SP=tyres(road,yaw,23.5,30.2,2400,22,1.1)
@act(25,30,((-40,-40,80,2048,1.2),wake(road,yaw,SP),1.))
def truck_(T):
    x=float(road(np.array([T]))[0,0]);return dict(cam=cam_((x+4.6,1.1,4.6),(x-1.6,1.2,-3.),46,T,.8),focus=8.5,K=26.,truck=tr(road,yaw,T,spin=x/.47),parts=spray(SP,T,.1+.7*float(ss(26,29,T)),warm=.25),tss=3)

# 7  a number that light writes slowly
M=9000;C0=V(0,46,-170);FIG=glyph('27',M,52);U1,U2=R.random(M),R.random(M);FROM=np.stack([R.uniform(-110,110,M),R.uniform(1,16,M),-R.uniform(90,240,M)],1);WARM=np.where(R.random(M)[:,None]<.7,np.array([[1.,.60,.20]]),np.array([[.95,.80,.62]]))
def number(T):x=(T-30.2-.9*U2)/2.7;return gather(FROM+flow(FROM,T,.02)*4,FIG,x,C0,T)
@act(30,35)
def number_(T):
    p,p0=number(T),number(T-1/130);tw=.7+.3*np.sin(T*7+U1*60);return dict(cam=cam_((0,2.6,0),(0,30,-170),44,T,.6),parts=dots(p,p0,WARM,tw*.42*(.4+U2)),lights=[[*C0,1.1e4,7e3,2.8e3]],wl=.003,tl=.0012,amp=.016,rough=.040,expo=5.2,famb=(.0018,.0016,.0044))

# 8  the family, and small flowers of fire
FIRES=[(35.3+.45*i,V((-1)**i*(26+9*(i%4)),30+7*(i%3),-110)) for i in range(10)]
@act(35,40)
def family_(T):
    P_,L_=bursts(T,FIRES,16.);g=sum(q[4] for q in L_)/900;lc=np.array([.05,.04,.06])+np.array([.10,.08,.09])*min(g,2.);up=lambda q:float(ss(36+q['late'],36.4+q['late'],T))
    return dict(cam=cam_((0,1.7,0),(1.2,6.5,-40),48,T,.7),parts=P_,lights=L_ or None,amp=.012,rough=.03,after=lambda B,c:people(B,c,T,(.2,0,-13),lc,up),afterU=lambda B,c:people(B,c,T,(.2,0,-13),lc,up,True),**lamps(T-30,.5))
if __name__=='__main__':film.main()
