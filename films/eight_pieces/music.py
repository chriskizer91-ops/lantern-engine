"""the music of Eight Pieces: eight openings everybody knows, all long out of copyright, played by the engine's own instruments.
   python3 music.py out.wav       also writes out.json: every note, exactly, to test the listener with"""
import sys,os,json,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE+'/../../engine',HERE]
import numpy as np
from acts import ACTS,TOTAL,START
import sound;sound.start(TOTAL+1,60.,seed=5)
from sound import *
LOG=[]
def note(f,t,m,*a,d=1.,**k):LOG.append((round(float(t),4),int(m),round(float(d),3)));f(t,m,*a,**k)
def organ(t,m,d,v=.05,pan=0.,stops=(1,2,3,4,6,8),w=.75):
    """pipes: no attack to speak of, no fading, many octaves at once"""
    n=int((d+.22)*SR);tt=np.arange(n)/SR;x=np.zeros(n,np.float32);f=hz(m)
    for s,g in zip(stops,(1.,.55,.30,.34,.16,.14)):
        for h,q in((1,1.),(2,.30),(3,.12)):
            if f*s*h<11000:x+=(g*q*np.sin(2*np.pi*f*s*h*tt*(1+.0004*(s%3-1))+s*h)).astype(np.float32)
    chiff=noise(min(n,2600),1200,5200,1)*np.exp(-np.arange(min(n,2600))/500)*.12;x[:len(chiff)]+=chiff;x*=np.minimum(tt/.018,1)*np.where(tt<d,1,np.exp(-(tt-d)*26));put(x.astype(np.float32),t,v,pan,w,.6);LOG.append((round(t,4),m,round(d,3)))
def celesta(t,m,v=.09,pan=0.):
    f=hz(m);n=int(1.7*SR);tt=np.arange(n)/SR;x=np.sin(2*np.pi*f*tt)*np.exp(-tt*3.2)+.30*np.sin(2*np.pi*f*4.02*tt)*np.exp(-tt*13)+.10*np.sin(2*np.pi*f*2*tt)*np.exp(-tt*5);put((x*np.minimum(tt/.0015,1)).astype(np.float32),t,v,pan,.6,.8);LOG.append((round(t,4),m,.6))
def pizz(t,m,v=.12,pan=0.):note(pluck,t,m,v,pan,.35,.35,.8,d=.3)
def flute(t,m,d,v=.05,pan=0.):note(strings,t,m,d,v,pan,.05,.12,'flu',2,.6,d=d);n=int(d*SR);k=np.arange(n)/SR;put(noise(n,1800,6000,1)*np.minimum(k/.05,1).astype(np.float32)*np.minimum((d-k)/.05,1).astype(np.float32),t,v*.05,pan,.4,.6)
def bow(t,m,d,v=.05,pan=0.,a=.08,r=.3):note(strings,t,m,d,v,pan,a,r,d=d)
def horn(t,m,d,v=.05,pan=0.,a=.04,r=.25):note(brass,t,m,d,v,pan,a,r,d=d)
def timp(t,m,v=.35):drum(t,v,hz(m),0.,.6,1.3);LOG.append((round(t,4),m,.5))
# ── the window: Bach
t=START['window']+.55
def octs(t,m,d,v=.050):organ(t,m,d,v,-.15);organ(t,m-12,d,v*.8,.15)
for top,at in((81,0.),(69,3.95),(57,6.75)):
    for i,(m,d) in enumerate(((top,.10),(top-2,.10),(top,1.25 if top==81 else .85))):octs(t+at+(0,.11,.22)[i],m,d)
    q=t+at+(1.95 if top==81 else 1.45)
    if top==69:
        for i,m in enumerate((64,65,61,62)):octs(q+i*.24,m,.22 if i<3 else .75)
    else:
        for i,m in enumerate((top-2,top-4,top-5,top-7,top-8,top-7)):octs(q+i*.12,m,.12 if i<5 else (1.0 if top==81 else .8))
q=t+10.05;organ(q,38,4.5,.075,0.,(1,2,3,4,6,8));organ(q,26,4.5,.060,0.,(1,2,3,4,6,8))
for i,m in enumerate((49,52,55,58,61,64)):organ(q+.25+i*.21,m,1.95-i*.21,.034,-.5+i*.2)
for i,m in enumerate((50,54,57,62,66,69)):organ(q+2.25+(.0 if m!=54 else .22),m,2.2,.036,-.5+i*.2)
# ── the singing plate: Richard Strauss
t=START['sand']+.35;organ(t,36,12.9,.030,0.,(1,2,3,4,6,8));organ(t,24,12.9,.026,0.,(1,2,3,4,6,8))
def call(t,first,second):
    for at,m,d in((0,60,1.25),(1.25,67,1.25),(2.5,72,1.55)):
        horn(t+at,m,d,.085,0.);horn(t+at,m-12,d,.030,.2)
    for ch,at,d,v in((first,4.05,.22,.05),(second,4.32,1.5,.06)):
        for i,m in enumerate(ch):horn(t+at,m,d,v,(-.5,-.2,.1,.3,.5)[i]);bow(t+at,m+12,d,v*.4,(.5,.2,-.1,-.3,-.5)[i])
    drum(t+4.32,.6,60,0,.7,1.6);cymbal(t+4.32,.05,2.)
MA,MI=(48,55,64,67,72),(48,55,63,67,72);call(t+.5,MA,MI)
for i in range(7):timp(t+.5+5.25+i*.21,(36,43)[(i+1)%2],.42)
call(t+7.2,MI,MA)
# ── still water: Satie
t=START['water']+.35;bt=60/82.
for b,(ba,ch) in enumerate((((43,(59,62,66)),(38,(57,61,66)))*3)):
    note(piano,t+b*3*bt,ba,.20,-.2,d=2.);[note(piano,t+(b*3+1)*bt,m,.075,.0,d=1.4) for m in ch]
for q,m,d in((4,78,1),(5,81,1),(6,79,1),(7,78,1),(8,73,1),(9,71,1),(10,73,1),(11,74,1),(12,69,3),(15,66,3)):note(piano,t+q*bt,m,.21,.25,d=d*bt)
# ── ink: Beethoven
t=START['ink']+.3;bt=60/67.
for b,(ba,tr1,tr2) in enumerate(((37,(56,61,64),(56,61,64)),(35,(56,61,64),(56,61,64)),(33,(57,61,64),(57,62,66)),(32,(56,60,66),(56,61,64)))):
    for h in(0,2):bb=(30 if b==2 and h==2 else ba);note(piano,t+(b*4+h)*bt,bb,.20,-.25,d=1.8);note(piano,t+(b*4+h)*bt,bb+12,.13,-.2,d=1.8)
    for k in range(12):m=(tr1 if k<6 else tr2)[k%3];b*12+k<46 and note(piano,t+(b*4+k/3)*bt,m,.115+(.03 if k%3==0 else 0),-.1+.1*(k%3),d=.5)
for q,m,d in((8,73,2),(10,74,2),(12,72,1),(13,73,2)):bow(t+q*bt,m,d*bt,.030,.2,.25,.6)
# ── the song as a country: Grieg
t=START['land']+.35;e=.335
MOR=[(83,1),(80,1),(78,1),(76,1),(78,1),(80,1),(83,1),(80,1),(78,1),(76,1),(78,.5),(80,.5),(78,.5),(80,.5),(83,1),(80,1),(83,1),(85,1),(80,1),(85,1),(83,1),(80,1),(78,1),(76,3)]
q=0.
for m,d in MOR:flute(t+q*e,m,d*e*.97,.115,.2);q+=d
for i,ch in enumerate(((40,(64,68,71)),(40,(64,68,71)),(37,(64,68,73)),(40,(64,68,71)))):[bow(t+i*6*e,m,6*e*.98,.018,(-.4,0,.4)[j],.4,.6) for j,m in enumerate(ch[1])];bow(t+i*6*e,ch[0],6*e*.98,.035,0,.4,.6)
u=t+24*e;cymbal(u,.07,3.,1.3);[timp(u-1.0+i*.11,40,.05+.03*i) for i in range(9)];q=0.
for m,d in MOR[:10]+[(83,2),(88,6)]:
    [bow(u+q*e,m+o,d*e*.98,.060 if o==0 else .040,.3*(-1)**(o//12),.05,.3) for o in(0,-12)];horn(u+q*e,m-12,d*e*.98,.028,-.3);q+=d
for i,ch in enumerate(((40,(59,64,68,71)),(33,(61,64,69,73)),(35,(59,63,66,71)),(40,(59,64,68,71)))):
    if i*6<20:timp(u+i*6*e,ch[0],.38);[bow(u+i*6*e,m,6*e*.96,.034,(-.6,-.2,.2,.6)[j],.12,.6) for j,m in enumerate(ch[1])];bow(u+i*6*e,ch[0],6*e*.96,.070,0,.08,.5);bow(u+i*6*e,ch[0]-12,6*e*.96,.040,0,.08,.5)
# ── frost: Tchaikovsky
t=START['frost']+.3;s=.150
for k in range(20):
    at=t+k*4*s
    if k<19:pizz(at,(40,43)[k%2]+0,.17,-.3);pizz(at,(52,55)[k%2],.10,-.1);[pizz(at+2*s,m,.055,.2) for m in ((59,64,67) if k%2==0 else (59,64,67))]
SUG=[(0,91,1),(1,88,1),(2,91,2),(4,90,2),(6,87,2),(8,88,2),(10,86,1),(11,86,1),(12,86,2),(14,85,1),(15,85,1),(16,85,2),(18,84,1),(19,84,1),(20,84,2),(22,83,1),(23,88,1),(24,84,1),(25,88,1),(26,83,2)]
for r,(b0,up) in enumerate(((10,0),(42,0))):
    for a,m,d in SUG:celesta(t+(b0+a)*s,m+up,.115,.25);celesta(t+(b0+a)*s,m+up-12,.055,.1)
    for i,m in enumerate((74,73,72,71,70,69)[:6] if r==0 else ()):note(strings,t+(b0+27.2+i*.62)*s,m-24,.13,.10,-.4,.01,.05,'flu',2,.4,d=.13)
for i,m in enumerate((76,79,83,88,91,95,100)):celesta(t+(72+i*.75)*s,m,.10,-.4+.13*i)
# ── ten thousand birds: Johann Strauss
t=START['flock']+.4;q=.342
def blue(b,lo,hi1,hi2,ch,ba,v):
    p=t+(b*3+2)*q;L=[lo[0],lo[0],lo[1],lo[2]]
    for i,m in enumerate(L):[bow(p+i*q,m+o,q*(.96 if i<3 else 1),v,(-.3,.3)[o>0],.04,.18) for o in(0,12)];horn(p+i*q,m,q*.95,v*.5,-.2)
    [bow(p+4*q,lo[2]+o,q*2.4,v*1.1,(-.3,.3)[o>0],.03,.5) for o in(0,12)];horn(p+4*q,lo[2],q*2.2,v*.6,-.2)
    for at,m in((5,hi1),(6,hi1),(8,hi2),(9,hi2)):[celesta(p+at*q,m+o,.07,.3) for o in(0,12)];[pizz(p+at*q,x,.05,.1) for x in(m-5 if m-5 in ch else m,m)]
    for bar in range(4):
        w=t+(b+1+bar)*3*q;note(strings,w,ba[bar%2],q*.8,.085,0,.02,.15,d=q);drum(w,.20,55,0,.4,.6)
        [bow(w+k*q,m,q*.45,.020,(-.5,0,.5)[j],.02,.1) for k in(1,2) for j,m in enumerate(ch)]
D,A7=(62,66,69),(61,64,67);blue(0,(62,66,69),81,78,D,(38,45),.040);blue(4,(62,66,69),81,79,D,(38,45),.050);blue(8,(61,64,71),83,79,A7,(40,45),.062)
w=t+13*3*q;[bow(w,m,1.0,.045,.2,.03,.7) for m in(62,66,69,74,78)];drum(w,.35,50,0,.6,1.)
# ── midnight: Grieg, then the bell
t=START['clock']+.35;HALL=[47,49,50,52,54,50,54,None,53,49,53,None,52,48,52,None,47,49,50,52,54,50,54,59,57,54,50,54,57,None,None,None];at=t;st=.176
for r in range(3):
    for i,m in enumerate(HALL):
        if m is not None:
            pizz(at,m-12*(r==0),.20,-.25)
            if r>=1:bow(at,m+12,st*.6,.040+.012*r,.2,.012,.06);bow(at,m,st*.6,.050,-.2,.012,.06)
            if r==2:horn(at,m,st*.6,.050,0.,.012,.05);bow(at,m+24,st*.6,.034,.4,.012,.06)
        if i%4==0:note(strings,at,(35,42)[(i//4)%2],st*1.2,.05+.02*r,0,.012,.08,d=.2);r and drum(at,.16+.16*r,52,0,.4,.6)
        if r and i%4==2:[bow(at,x,st*.5,.018+.012*r,.3,.01,.05) for x in(59,62,66)];r==2 and shaker(at,.05)
        at+=st;st*=(.9945 if r<2 else .990)
END=at;[horn(at,m,.30,.075,p) for m,p in((47,-.4),(54,-.1),(59,.2),(62,.4),(66,.1))];drum(at,.95,46,0,.7,2.);cymbal(at,.16,3.)
STROKES=[]
while at+1.0<START['clock']+25.2 and len(STROKES)<12:
    at+=.96;STROKES.append(round(at,3));church(at,57,.30,0.,1.);len(STROKES)%2 and church(at+.02,45,.12,.2,1.2);LOG.append((round(at,4),57,2.))
if __name__=='__main__':
    o=sys.argv[1];finish(o,TOTAL,(3.0,3400),(2.4,2600),fade=1.2,knee=.12,power=.45);json.dump(dict(notes=sorted(LOG),strokes=STROKES,crash=round(END,3)),open(os.path.splitext(o)[0]+'.notes.json','w'));print(len(LOG),'notes; bell at',STROKES)
