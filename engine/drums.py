"""fireworks as drums: every burst has a sound, tuned to the chord under it"""
import sound as _s
from sound import *
lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=SR,output='sos'),x).astype(np.float32)
def far(x,t,v,pan,w=.35):
    """the valley answers: a softer echo on the dotted eighth, and another after it"""
    put(x,t,v,pan,w);y=lp(x,900,1);put(y,t+.375,v*.20,-pan*.8+.1,w*1.2);put(y,t+.75,v*.11,pan*.5,w*1.3)
def thump(f,d,nz,br,dr=1.4,n=1.5):
    k=int(n*SR);tt=np.arange(k)/SR;x=np.sin(2*np.pi*np.cumsum(f*(1+dr*np.exp(-tt*26)))/SR)*np.exp(-tt/d)*1.;y=R.standard_normal(k);x+=lp(y*np.exp(-tt*16),br)*nz*2.2+lp(y*np.exp(-tt*2.6),170)*nz*2.6;return (np.tanh(x*1.3)*np.minimum(tt/.0025,1)).astype(np.float32)
def snap(d,lo,hi,body,n=.9):
    k=int(n*SR);tt=np.arange(k)/SR;x=noise(k,lo,hi,1)*(np.exp(-tt/d)+.10*np.exp(-tt*4.))+np.sin(2*np.pi*np.cumsum(body*(1+.7*np.exp(-tt*40)))/SR)*np.exp(-tt*13)*.55;return (np.tanh(x*1.2)*np.minimum(tt/.0015,1)).astype(np.float32)
KIK={f:[thump(f,.24,.5,1100) for _ in range(3)] for f in(36,38,41,43,45,34)};SNR=[snap(.075,420,5200,185) for _ in range(5)];CRK=[snap(.030,1300,8000,260,.6) for _ in range(5)];BIGS=[thump(39,.55,.8,1500,1.2,3.2) for _ in range(3)];HAT=[(noise(int(.16*SR),3200,10500,1)*np.exp(-np.arange(int(.16*SR))/SR*(34+8*k))).astype(np.float32) for k in range(5)]
def tube(f,d=.09):n=int(.3*SR);tt=np.arange(n)/SR;return ((np.sin(2*np.pi*f*tt*(1+.02*np.exp(-tt*60)))+.35*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*30))*np.exp(-tt/d)*np.minimum(tt/.001,1)).astype(np.float32)
def fwip(up=1.):
    n=int(.42*SR);tt=np.arange(n)/SR;y=R.standard_normal(n);o=np.zeros(n,np.float32);S=6
    for k in range(S):e=np.exp(-((tt-(k+.5)*.06)/.05)**2);f=500*(1+up*k*.75);o+=(noise(n,f,f*2.2,1)*e*(1-k/8)).astype(np.float32)
    return o
FW=[fwip(1+.1*k) for k in range(4)]
def crk(d,rate,hi=6500):n=int(d*SR);tt=np.arange(n)/SR;c=(R.random(n)<rate/SR)*R.standard_normal(n)*8;return (.8*np.tanh(sosfilt(butter(1,[1300,hi],'band',fs=SR,output='sos'),c)/.8)*np.minimum(tt/.2,1)*(1-tt/d)**.8).astype(np.float32)
CK=[crk(.9,150) for _ in range(3)]
def fireworks(cues,root_at,soft_until=0.):
    """play every cue that has a sound. root_at(second) = the bass note of the chord there"""
    cnt=0
    for q in cues:
        s=q['s'];t=q['t'];g=q['g'];pan=(q['u'] if q['w']=='sky' else (q['i']-4)/4.)*.62;cnt+=1;root=root_at(t);rf=min(KIK,key=lambda f:abs((12*math.log2(f/440)+69-root+6)%12-6)+abs(f-40)*.05)
        if s is None:
            if q['kind'] in('peony','chrys','crossette','kamuro') and q['r']>.8:put(CK[cnt%3],t+.35,.020,pan,.5)
            continue
        if s=='kick':far(KIK[rf][cnt%3],t,.62*g,pan*.6);put(CK[cnt%3],t+.35,.035*g,pan,.5)
        elif s in('snare','snare2'):far(SNR[cnt%5],t,(.34 if s=='snare' else .22)*g,pan)
        elif s=='tom':x=thump(hz(q['m'])*.5 if q['m']>50 else hz(q['m']),.20,.35,1700,.55,1.);far(x,t,.50*g,pan)
        elif s in('hat','roll'):put(HAT[cnt%5],t,(.085 if s=='hat' else .14)*g,pan,.3);put(tube(620+55*q['i'],.03),t,.05*g,pan,.3)
        elif s=='tick':put(tube((1180,890)[cnt%2],.045),t,.13*g,pan,.6);put(HAT[cnt%5],t+.01,.05*g,pan,.4);t<soft_until and put(lp(KIK[36][0],140),t,.16*g,0,.3)
        elif s=='note':pluck(t,q['m'],.150*g,pan*.8,.9);bell(t,q['m']+(12 if q['m']<80 else 0),.040*g,pan,.7);put(FW[cnt%4],t,.060*g,pan,.4);put(tube(hz(q['m'])*.5,.07),t,.09*g,pan,.35)
        elif s=='soft':far(lp(KIK[rf][cnt%3],420),t,.50*g,pan*.5)
        elif s=='count':far(BIGS[cnt%3],t,.50*g,0);put(SNR[cnt%5],t,.16*g,0,.6)
        elif s=='big':far(BIGS[cnt%3],t,.80*g,pan*.5,.5);far(SNR[cnt%5],t,.30*g,pan);put(CK[0],t+.4,.10*g,pan,.6)
        elif s=='salute':far(CRK[cnt%5],t,.40*g,pan);far(KIK[rf][cnt%3],t,.30*g,pan)
        elif s=='crack':far(CRK[cnt%5],t,.36*g,pan)
        elif s=='bell':bell(t,q['m'],.085*g,pan,1.3);bell(t+.02,q['m']+7,.030*g,-pan,1.);put(CK[cnt%3],t+.1,.05*g,pan,.6)
        elif s=='crackle':put(crk(3.4,260),t,.20*g,pan,.5);put(crk(3.4,120,9000),t+.2,.14*g,-pan,.6)
        elif s=='fount':n=int(q['dur']*SR);tt=np.arange(n)/SR;x=noise(n,1800,8200,1)*(.8+.2*np.sin(tt*23+2*np.sin(tt*7)))*np.minimum(tt/.25,1)*np.minimum((tt[-1]-tt)/.4,1);put(x.astype(np.float32),t,.042*g,-.35,.3);put(np.roll(x,4100).astype(np.float32),t,.042*g,.35,.3)
        elif s=='whistle':
            n=int(.99*SR);tt=np.arange(n)/SR;f=780+1500*(tt/tt[-1])**1.4+22*np.sin(2*np.pi*13*tt);x=(np.sin(2*np.pi*np.cumsum(f)/SR)*.6+noise(n,1500,6000,1)*.10)*np.minimum(tt/.12,1)*np.minimum((tt[-1]-tt)/.03,1);put(x.astype(np.float32),t-.99,.13*g,0,.6)
    return cnt
# the crowd, and the cold night air
def cheer(t0,t1,v,seed):
    _s.R=R=np.random.default_rng(seed);n=int((t1-t0)*SR);tt=np.arange(n)/SR;x=np.zeros(n,np.float32)
    for k in range(34):
        f=[190,220,260,310,420,370][k%6]*(1+.12*R.standard_normal());tb=table('cho',12*math.log2(f/440)+69);a=R.random()*(t1-t0)*.5;gl=1+.10*np.exp(-((tt-a-.4)/.5)**2);o=osc(tb,f,n,.03,2+R.random()*3,R.random());x+=(o*np.exp(-((tt-a-.6)/(.45+.6*R.random()))**2)).astype(np.float32)
    x+=noise(n,700,2600,1)*np.exp(-((tt-.9)/1.3)**2)*2.2;put(x/6,t0,v,-.25,.55,.5);put(np.roll(x,2300)/6,t0,v,.28,.55,.5)
def wind(t0,t1,v,lo=180,hi=700):
    n=int((t1-t0)*SR);x=noise(n,lo,hi,1);t=np.arange(n)/SR;m=.55+.25*np.sin(t*.41+t0)+.2*np.sin(t*.93+1);e=np.minimum(np.minimum(t/1.,1),np.minimum((t[-1]-t)/1.5,1));put((x*m*e).astype(np.float32),t0,v,-.2,.12);put(np.roll((x*m*e),9000).astype(np.float32),t0,v,.25,.12)
