"""the song's own clock: when every kind of sound happens (seconds), and the limp that everybody walks in."""
import json,os,math,bisect
HERE=os.path.dirname(os.path.abspath(__file__));BAR=2.;ONE=-.058        # the first beat of bar b sounds at ONE + 2 b
bar=lambda b:ONE+BAR*b
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(max((x-a)/(b-a),0.),1.))
# inside every bar: long, long, short, long, long, short. a foot comes down on each of these
LIMP=(.0,.35,.70,1.00,1.36,1.71)
STEPS=[bar(b)+x for b in range(0,83) for x in LIMP]
KICK=[15.94,18.64,19.94,23.94,26.45,26.64,27.95,29.95,30.31,31.15,31.46,31.64,31.95,34.65,35.95,39.95,42.64,47.95,50.45,50.64,51.95,54.45,55.95,58.45,58.64,59.95,63.15,63.45,63.64,63.95,67.95,71.95,74.45,74.64,79.95,83.95,87.15,87.44,87.64,95.95,98.45,98.64,99.95,102.45,102.64,103.95,107.95,115.95,119.95,122.45,122.64,127.15,127.45,127.64,127.95,135.95,143.95,145.45,146.45,146.65,150.45,150.65,151.95,155.95]
KNOCK2=[(26.45,26.64),(50.45,50.64),(54.45,54.65),(58.45,58.64),(74.45,74.64),(98.45,98.64),(102.45,102.64),(122.45,122.64),(146.45,146.65),(150.45,150.65)]
TUMBLE=[(31.15,31.46,31.64,31.95),(63.15,63.45,63.64,63.95),(87.15,87.44,87.64,None),(127.15,127.45,127.64,127.95)]     # the third one never lands
SHOVE=[(107.45,107.64,107.80,107.95),(155.45,155.65,155.81,155.95)]
RUNUP=(6.67,6.83,6.99,7.18,7.48,7.68,7.82,7.99);RUNUP2=(118.65,118.80,118.97,119.17,119.45,119.64,119.80,119.95)
TUNE=(.52,.58,.71,.87,1.02,1.20,1.51,1.71,1.85);TUNE2=(112.46,112.51,112.65,112.81,112.96,113.14,113.45,113.65,113.81);TUNE3=(160.46,160.51,160.65,160.81,160.96,161.16,161.46,161.65,161.80)
CRY=(32.47,40.47,80.47,84.47,88.47);YELP=(48.15,52.15,56.15,96.15,100.15,144.15,148.15)
VOICE=(128.05,128.97,129.65,130.67,131.70);VOICE2=(136.05,136.97,137.65,138.67,139.65)
TAPS=(11.67,12.66);RATTLE=[16.94+4*k for k in range(36) if round(16.94+4*k,2) not in(88.94,112.94,116.94,136.94)]
HOLE=[(11.97,15.87),(43.93,47.15),(64.3,67.45),(75.94,79.94),(92.97,95.94),(104.08,107.44),(112.3,115.94),(136.65,143.94),(152.66,155.44),(159.95,162.3)]   # no ground
def limp(T,easy=.35):
    """how many whole strides he has walked since the start, so that a foot comes down on every step of the shuffle. easy: how much each step hangs before it falls"""
    i=bisect.bisect_right(STEPS,T)-1
    if i<0:return (T-STEPS[0])/.7*.5
    a=STEPS[i];b=STEPS[i+1] if i+1<len(STEPS) else a+.35;u=(T-a)/(b-a);u=u-easy*math.sin(2*math.pi*u)/(2*math.pi);return (i+u)*.5
def bob(T,deep=1.):
    """0 at each step's landing, up in between: the bounce of the limp"""
    i=bisect.bisect_right(STEPS,T)-1;a=STEPS[max(i,0)];b=STEPS[min(i+1,len(STEPS)-1)];u=min(max((T-a)/max(b-a,.01),0),1);return math.sin(math.pi*u)*deep*min((b-a)/.35,1.)
def near(T,L,up=.12,down=.25):
    """swells before each moment in L, is 1 on it, and falls away"""
    k=0.
    for t in L:
        d=T-t
        if -up<d<down*5:k=max(k,(1+d/up)**2 if d<0 else math.exp(-d/down))
    return k
