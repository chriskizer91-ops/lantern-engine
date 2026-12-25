"""the music and every sound of The Light Comes Back.   python3 music.py out.wav   (film.py writes events.json first)"""
import sys,os,json;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(H_,'..','..','engine'),H_]
import sound
from paths import BUILD
E=json.load(open(BUILD+'/events.json'));sound.start(E['total'],66.)
from sound import *
TUNE=[[(0,69,1.5),(1.5,67,.5),(2,65,1),(3,62,1)],[(0,65,2),(2,62,1),(3,60,1)],[(0,60,1),(1,65,1),(2,69,1.5),(3.5,67,.5)],[(0,67,3)],[(0,69,1.5),(1.5,70,.5),(2,72,1),(3,69,1)],[(0,70,1.5),(1.5,69,.5),(2,65,2)],[(0,60,1),(1,65,1),(2,67,1),(3,69,1)],[(0,64,3)]]
TCH=['Dm','Bb','F','C','F/A','Bb','F/C','C'];TUNE2=[[(0,72,1.5),(1.5,70,.5),(2,69,1),(3,65,1)],[(0,67,2),(2,64,1),(3,60,1)],[(0,62,1),(1,65,1),(2,70,1.5),(3.5,69,.5)],[(0,69,1),(1,67,1),(2,65,2)]];T2CH=['F','C','Bb','F']
# ── I. the shortest day
pad(.3,['Dm','Dm','Bb','Bb','F','C','Dm','Dm','Bb','Gm','A','A'],.017,0,.040,1,0,1.6);tune(1,TUNE[:3],piano,.060);tune(5,[TUNE[0],TUNE[1]],piano,.050);
for b,m in((8,74),(9,72),(10,69),(10.5,76),(11,73)):bell(B(b),m,.022,.3)
# title
pad(12,['Dm','Bb','F','C'],.022,.022,.050,1,0,1.2);tune(12,TUNE[:3],strings,.036,0,.1,a=.3,r=.8)
for b,m in((12,81),(13,77),(14,84),(15,79)):bell(B(b),m,.030,-.3);bell(B(b,2),m-5,.018,.4)
# ── II. one flame: almost nothing, then a chord
pad(16,['Dm','Dm'],.012,0,.026,1,0,1.5)
for q,m in((0,69),(2,65),(4,62),(6,64)):piano(B(16,q),m,.055)
pad(18,['F','C'],.026,.018,.05);arp(18,['F','C'],.055)
pad(20,TCH,.020,.006,.042);arp(20,TCH,.060);tune(20,TUNE,piano,.082,0,.05)
pad(28,['Dm','Bb','F','C','F'],.026,.014,.050);arp(28,['Dm','Bb','F','C','F'],.065,(0,2,4,3,2,4,3,2));tune(28,TUNE[4:8]+[[(0,65,4)]],strings,.045,0,.15)
# ── III. the bridge: a heartbeat under it
S3=['Dm','Bb','F','C','Dm','Bb','Gm','C','F','C','Bb','F','C'];pad(33,S3,.024,.010,.050);arp(33,S3[:8],.060,(0,1,3,2,4,2,3,1));arp(41,S3[8:],.075,(0,2,4,5,4,2,3,2))
for i in range(13):
    for q,v in((0,.26),(1.5,.12),(2,.20),(3.5,.10)):drum(B(33+i,q),v*(.55+.04*i),50)
tune(33,TUNE,strings,.040,-12,-.15);tune(33,TUNE,piano,.045,0,.2);tune(41,TUNE2+[[(0,67,3)]],strings,.058,0,.1);tune(41,TUNE2,choir,.030)
# ── IV. the square
S4=TCH+['F','C','Bb','F/A','Bb'];pad(46,S4,.026,.014,.052);arp(46,S4,.075,(0,2,3,4,3,2,4,2))
for i in range(13):
    for q in range(8):shaker(B(46+i,q*.5),(.030 if q%2==0 else .017)*(.6+.05*i),.35)
    for q,v in((0,.24),(2,.17),(3,.09)):drum(B(46+i,q),v,54)
tune(46,TUNE,strings,.050,0,.1);tune(46,TUNE,bell,.022,12,.3,dec=.6);tune(54,[[(0,72,4)]]+TUNE2[1:]+[[(0,74,2),(2,72,2)]],strings,.062,0,0);
for k in range(26):bell(B(55)+k*.085,[77,81,84,89,93,96][k%6]+(12 if k%7==5 else 0)-(12 if k%5==0 else 0),.030*(1-k/40),-.8+k*.062,.8)
pad(55,['Bb','F/A'],.018,.040,.05,1,12,.3);cymbal(B(55),.05,3.5,1.6)
# valley of lights
pad(59,['Bb','C','Dm','C'],.034,.030,.058);tune(59,[[(0,74,2),(2,77,2)],[(0,76,2),(2,72,2)],[(0,77,1.5),(1.5,76,.5),(2,74,2)],[(0,72,2),(2,76,2)]],strings,.072,0,.1);tune(59,[[(0,74,2),(2,77,2)],[(0,76,2),(2,72,2)],[(0,77,1.5),(1.5,76,.5),(2,74,2)],[(0,72,2),(2,76,2)]],strings,.034,-12,-.2);arp(59,['Bb','C','Dm','C'],.070,(0,2,4,5,4,3,2,4))
for i in range(4):
    for q,v in((0,.30),(1.5,.14),(2,.24),(3,.12),(3.5,.14)):drum(B(59+i,q),v,50)
# ── V. the hill
pad(63,['Dm','Bb','Gm','A','Bb'],.032,.024,.060);tune(63,[[(0,69,1.5),(1.5,70,.5),(2,72,1),(3,74,1)],[(0,74,2),(2,72,1),(3,70,1)],[(0,70,1),(1,72,1),(2,74,1),(3,75,1)],[(0,76,4)],[(0,77,2),(2,79,2)]],strings,.070,0,.05)
for i in range(5):
    for q in range(8):drum(B(63+i,q*.5),(.10+.045*i)*(1.5 if q in(0,3,6) else .8),48+q%3*4,(-.3,.3)[q%2])
cymbal(B(68),.10,4.,3.2);S5=['F','C','Dm'];pad(68,S5,.044,.050,.075,1,0,.12);pad(68,S5,.020,.022,0,1,12,.12);tune(68,[[(0,81,1.5),(1.5,79,.5),(2,77,1),(3,74,1)],[(0,79,2),(2,76,1),(3,72,1)],[(0,77,3)]],strings,.080,0,.0);tune(68,[[(0,69,1.5),(1.5,67,.5),(2,65,1),(3,62,1)],[(0,67,2),(2,64,1),(3,60,1)],[(0,65,3)]],strings,.050,0,-.2)
for i in range(3):
    for q,v in((0,.62),(1,.2),(1.5,.3),(2,.45),(3,.3),(3.5,.34)):drum(B(68+i,q),v*(1-.22*i),46)
for k,m in enumerate((77,81,84,89)):bell(B(68)+k*.09,m,.05,-.4+k*.25)
# faces at the fire: a small, close tune
pad(71,['Bb','F','C','Dm','C'],.014,.012,.034,1,0,1.);tune(71,TUNE[:4],piano,.090,0,.05);tune(71,TUNE[:4],bell,.012,12,.3,dec=.6);piano(B(75),64,.07);piano(B(75,2),67,.06)
for i,c in enumerate(['Bb','F','C','Dm','C']):
    for q in(0,2):pluck(B(71+i,q),CH[c][0]+12,.05,-.3);pluck(B(71+i,q+.5),CH[c][1][1],.034,-.1);pluck(B(71+i,q+1),CH[c][1][2],.034,.1)
# sunrise
S6=['F','C','Bb','F/A','Bb','C'];pad(76,S6,.034,.034,.062,1,0,1.);pad(78,S6[2:],.016,.020,0,1,12,1.);tune(76,[[(0,60,1),(1,65,1),(2,69,2)],[(0,67,2),(2,72,2)],[(0,74,1.5),(1.5,72,.5),(2,70,1),(3,74,1)],[(0,72,3),(3,69,1)],[(0,70,1),(1,72,1),(2,74,1),(3,77,1)],[(0,79,4)]],strings,.070,0,.05);arp(76,S6,.070,(0,2,3,4,5,4,3,2))
for i in range(6):drum(B(76+i),.20+.04*i,46)
cymbal(B(79),.07,3.5,3.)
# ── VI. ten days, one a beat or two: ticking plucks that climb
S7=['F','Gm','Am','Bb','C'];pad(82,S7,.020,.012,.045,1,0,.3)
for i,c in enumerate(S7):
    for k in range(16):m=CH[c][1][(0,2,1,3)[k%4]]+(12 if k%8>3 else 0);pluck(B(82+i,k*.25),m,.060*(1.2 if k%4==0 else .8),-.5+k*.065,.35,.35)
    for k in(0,2):bell(B(82+i,k),CH[c][1][3]+12+(k and 3),.024,.2,.6);drum(B(82+i,k),.16,60)
# ── VII. new year's eve: the old song from far off, then the bells
pad(87,['F','C7','F','Bb'],.014,.010,.034,1,0,1.)
AU=[[(0,65,1.5),(1.5,65,.5),(2,65,1),(3,69,1)],[(0,67,1.5),(1.5,65,.5),(2,67,1),(3,69,1)],[(0,65,1.5),(1.5,65,.5),(2,69,1),(3,72,1)],[(0,74,3),(3,74,1)],[(0,72,1.5),(1.5,69,.5),(2,69,1),(3,65,1)],[(0,67,1.5),(1.5,65,.5),(2,67,1),(3,69,1)],[(0,65,1.5),(1.5,62,.5),(2,62,1),(3,60,1)],[(0,65,3),(3,74,1)],[(0,72,1.5),(1.5,69,.5),(2,69,1),(3,65,1)],[(0,67,1.5),(1.5,65,.5),(2,67,1),(3,74,1)],[(0,72,1.5),(1.5,69,.5),(2,69,1),(3,72,1)],[(0,74,3),(3,77,1)],[(0,72,1.5),(1.5,69,.5),(2,69,1),(3,65,1)],[(0,67,1.5),(1.5,65,.5),(2,67,1),(3,69,1)],[(0,65,1.5),(1.5,62,.5),(2,62,1),(3,60,1)],[(0,65,4)]]
AC=['F','C7','F','Bb','F','C7','Dm','F','F','C7','F/A','Bb','F/C','C7','Dm','F'];AC2={6:('Bb','C7'),14:('Bb','C7')}
piano(B(86,3),60,.05);tune(87,AU[:4],bell,.030,12,.25,dec=.7);tune(87,AU[:4],piano,.040,0,.1)
for q in range(8):church(B(91,q),53,.15+.012*q,.12)
pad(91,['C','C7'],.020,.020,.055,1,0,.8);cymbal(B(93),.13,4.5,3.4)
for k in range(12):drum(B(92,2+k/6),.10+.03*k,60)
strings(B(92,3),60,BEAT,.07,0,a=.05,r=.2);choir(B(92,3),60,BEAT,.04)
def auld(b0,vs,vc,vb,vm,ups=(0,),pads=True):
    for i,c in enumerate(AC):
        for part,(cc,o,l) in enumerate([(AC2[i][0],0,2),(AC2[i][1],2,2)] if i in AC2 else [(c,0,4)]):
            ba,vo=CH[cc];t=B(b0+i,o);d=l*BEAT*.97;g=1. if i<8 else 1.25
            strings(t,ba,d,vb*g,0,.1,.5,nv=3,w=.35);strings(t,ba+12,d,vb*.5*g,-.1,.1,.5,nv=3,w=.35)
            for j,m in enumerate(vo):strings(t,m,d,vs*g,(-.6,-.2,.2,.6)[j],.18,.6);choir(t,m,d,vc*g,(.5,.15,-.15,-.5)[j],.3,.8)
    for i,b in enumerate(AU):
        g=1. if i<8 else 1.2
        for q,m,d in b:
            for u in ups+((12,) if i>=8 else ()):strings(B(b0+i,q),m+u,d*BEAT*.97,vm*g*(1 if u==0 else .6),.05,.07,.4)
            choir(B(b0+i,q),m,d*BEAT*.97,vm*.55*g,-.05,.12,.6);bell(B(b0+i,q),m+12,.020*g,.3,.6)
auld(93,.026,.026,.070,.068)
for i in range(16):
    s=(1.,.8)[i in(6,7)]*(1 if i<8 else 1.2)
    for q,v in((0,.42),(2,.30),(3,.16)):drum(B(93+i,q),v*s,48)
    for q in range(8):shaker(B(93+i,q*.5),(.034 if q%2==0 else .018)*s,.35)
    if i%4==0:cymbal(B(93+i),.06,3.)
arp(93,['F','C7','F','Bb','F','C7','Dm','F','F','C7','F/A','Bb','F/C','C7','Dm','F'],.060,(0,2,4,5,4,3,2,4))
for i in(0,1,2,3,4,8,9,10,11):church(B(93+i),53,.070,.12);church(B(93+i,2),60 if i%2 else 57,.048,-.1)
# ── epilogue
pad(109,['Bb','F/A','Gm','C','F','Bb6','F','F'],.016,.014,.036,1,0,1.4);tune(109,TUNE[:3],piano,.085);piano(B(112),67,.08);piano(B(112,2),64,.06);tune(113,[TUNE2[0],[(0,70,2),(2,67,2)],[(0,69,1),(1,67,1),(2,65,2)]],piano,.075);bell(B(113),77,.03,.3);bell(B(115),81,.03,-.3);piano(B(116),65,.07);piano(B(116),41,.07);piano(B(116,2),72,.05);bell(B(116,3),89,.022,.2,1.4)
H1=None
music_done()
# ═════ sounds
def wind(t0,t1,v,lo=180,hi=700):
    n=int((t1-t0)*SR);x=noise(n,lo,hi,1);t=np.arange(n)/SR;m=.55+.25*np.sin(t*.41+t0)+.2*np.sin(t*.93+1)+.12*np.sin(t*1.7);e=np.minimum(np.minimum(t/1.5,1),np.minimum((t[-1]-t)/1.5,1));put(x*(m*e).astype(np.float32),t0,v,-.3,.12);put(np.roll(x,9000)*(np.roll(m,30000)*e).astype(np.float32),t0,v,.3,.12)
for a,b,v in E['wind']:wind(a,b,v*.55)
STEP=[]
for k in range(10):
    n=int(.26*SR);t=np.arange(n)/SR;x=noise(n,900,6500,1)*np.exp(-((t-.045)/.05)**2)*.8+noise(n,300,1500,1)*np.exp(-((t-.03)/.035)**2);g=(R.random(n)<.004)*R.standard_normal(n)*3;x+=sosfilt(butter(1,[1500,9000],'band',fs=SR,output='sos'),g)*np.exp(-((t-.09)/.06)**2);STEP.append(x.astype(np.float32))
for t,v,p in E['steps']:put(STEP[R.integers(10)],t+R.normal()*.008,v*.19,p,.10)
def fire(t0,t1,v):
    n=int((t1-t0)*SR);t=np.arange(n)/SR;x=noise(n,60,420,1)*.55*(1+.4*np.sin(t*7+np.sin(t*2.3)*3));c=(R.random(n)<.00022)*R.random(n)**3*26;c=np.convolve(c,np.exp(-np.arange(500)/70)*R.standard_normal(500),'same');x=x+.85*np.tanh(sosfilt(butter(1,[700,4200],'band',fs=SR,output='sos'),c)/.85);e=np.minimum(np.minimum(t/.8,1),np.minimum((t[-1]-t)/1.,1));put((x*e).astype(np.float32),t0,v,.05,.10)
for a,b,v in E['fire']:fire(a,b,v*.21)
for q in E['ignite']:
    t,big=q[:2];n=int((1.6 if big else .8)*SR);tt=np.arange(n)/SR;x=noise(n,150,2600,1)*np.minimum(tt/.05,1)*np.exp(-tt*(2.4 if big else 5));put(x,t,.42 if big else .16,0,.35)
    if not big:bell(t+.02,E['tones'][int(q[2])%len(E['tones'])],.055,.1);bell(t+.10,E['tones'][int(q[2])%len(E['tones'])]+12,.022,.3)
    else:drum(t,.55,44)
def boom(t,dist,v,crk):
    td=t+dist/343*.55;n=int(2.6*SR);tt=np.arange(n)/SR;x=sosfilt(butter(2,240,'low',fs=SR,output='sos'),R.standard_normal(n)*np.exp(-tt*5))*3.2+np.sin(2*np.pi*np.cumsum(44+50*np.exp(-tt*20))/SR)*np.exp(-tt*5)*.6;x+=noise(n,400,3000,1)*np.exp(-tt*16)*.5;p=R.random()*1.2-.6;put((x*np.minimum(tt/.003,1)).astype(np.float32),td,v,p,.5)
    if crk:
        n=int(2.2*SR);tt=np.arange(n)/SR;c=(R.random(n)<.0011)*R.standard_normal(n)*8;x=.8*np.tanh(sosfilt(butter(1,[1500,6500],'band',fs=SR,output='sos'),c)/.8)*np.exp(-((tt-.8)/.55)**2);put(x.astype(np.float32),td+.25,v*.55,p,.35)
for t,dist,v,crk,lt in E['booms']:
    boom(t,dist,v*.35,crk)
    if lt:
        n=int((t-lt)*SR);tt=np.arange(n)/SR;f=1500+900*tt/tt[-1]+60*np.sin(tt*31);x=np.sin(2*np.pi*np.cumsum(f)/SR)*.25+noise(n,1200,5000,1)*.6;x*=np.minimum(tt/.1,1)*(1-tt/tt[-1])**.7;put(x.astype(np.float32),lt+dist/343*.3,.045*v,R.random()-.5,.4)
def owl(t,v=.05):
    for o,l in((0,.42),(.62,.16),(.86,.55)):n=int((l+.1)*SR);tt=np.arange(n)/SR;f=338*(1-.06*tt/l);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.clip(tt/l,0,1))**.7;put(x.astype(np.float32),t+o,v,-.55,1.1,.25)
for t in E['owl']:owl(t)
def bird(t,v=.02):
    for k in range(R.integers(3,7)):n=int(.09*SR);tt=np.arange(n)/SR;f=3100+R.random()*1500+900*np.sin(tt*60);put((np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*tt/.09)).astype(np.float32),t+k*.13,v,R.random()*1.6-.8,.8,.4)
for t in E['birds']:bird(t)
for t0,t1,v in E.get('cheer',[]):
    n=int((t1-t0)*SR);tt=np.arange(n)/SR;x=np.zeros(n,np.float32)
    for k in range(26):f=[190,220,260,310,420][k%5]*(1+.1*R.standard_normal());tb=table('cho',12*math.log2(f/440)+69);o=osc(tb,f,n,.03,2+R.random()*3,R.random());a=R.random()*(t1-t0)*.35;x+=(o*np.exp(-((tt-a-.7)/(.5+.6*R.random()))**2)).astype(np.float32)
    put(x/5,t0,v,0,.9,.5)

finish(sys.argv[1],E['total'])
