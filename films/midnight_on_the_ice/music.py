"""the music of Midnight on the Ice: the orchestra plays, the fireworks are the drums.   python3 music.py out.wav"""
import sys,os;sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','engine'),os.path.dirname(os.path.abspath(__file__))]
from cues import Q as CUES,TOTAL,COUNT,MID,CROWN,ELK
import sound;sound.start(TOTAL,120.)
from drums import *
G_=ELK;GATHER,WAKE,WALK,LOOK,GO=G_,G_+7.2,G_+12.,G_+28.,G_+32.4
CH['D']=(38,[57,62,66,69]);CH['D7']=(38,[57,60,66,69])
for c in('F','C7','Bb','C','Dm','F/A','F/C','Am'):CH[c+'+']=tr(c,2)
CHB=['Dm','Dm','Bb','C','F','Am','Bb','C','Dm','Bb','Gm','C','F','C','Dm','Bb','F','C','Bb','C','Bb','F/A','Gm','F','Bb','F/A','Gm','C','F','C','Dm','Bb','F','C','Bb','C','Dm','Dm/C','Bb','Gm','C','C','D','D7','D7','C+','C7+','Dm/C+','F/C+','C7+']+[c+'+' for c in('F','C7','F','Bb','F','C7','Dm','F','F','C7','F/A','Bb','F/C','C7','Dm','F')]+['F+','F+','Dm+','Bb+','F/A+','Gm+','C+','Bb+','C+','Dm+','Dm+','Bb+','Bb+','F+','F+','C+','C+','Bb+','C7+','F+','F+','F+']
for c in('Gm','Dm/C'):CH[c+'+']=tr(c,2)
assert len(CHB)==88,len(CHB)
AC2x={56:('Bb+','C7+'),64:('Bb+','C7+')}
THEME=[[(0,77,1.5),(1.5,76,.5),(2,77,1),(3,79,1)],[(0,79,3),(3,72,1)],[(0,81,1.5),(1.5,79,.5),(2,77,1),(3,76,1)],[(0,74,3),(3,72,.5),(3.5,74,.5)],[(0,77,1.5),(1.5,79,.5),(2,81,1),(3,84,1)],[(0,84,2),(2,79,2)],[(0,82,1),(1,81,1),(2,79,1),(3,77,1)],[(0,79,4)]]
SLOW=[[(0,74,3),(3,77,1)],[(0,72,4)],[(0,70,2),(2,74,2)],[(0,69,3),(3,72,1)],[(0,77,3),(3,81,1)],[(0,79,2),(2,77,2)],[(0,74,2),(2,82,2)],[(0,79,4)]]

def theme(b0,g,full,chor):
    for i in range(8):
        b=b0+i;pd_(b,CHB[b],.028*g,.022*g*chor,.062*g);chug(b,CHB[b],.052*g)
        if full:run16(b,CHB[b],.013*g,(0,2,4,5,6,5,4,2))
        i%2==0 and bell(B(b),CH[CHB[b]][1][3]+24,.026*g,.4)
    mel(b0,THEME,.060*g,0,('str','bra','bel') if full else ('str','bel'));mel(b0,THEME,.034*g,-12,('str','cho') if full else ('str',))
# I. a quiet lake
for b in range(4):pd_(b,CHB[b],.014+.003*b,.004*b,.034+.004*b,a=.5,r=.7)
mel(1,[[(2,65,1),(3,67,1)],[(0,69,1.5),(1.5,67,.5),(2,65,1),(3,64,1)],[(0,67,4)]],.070,0,('pno',))
# II. the comet piano
for i in range(8):
    b=4+i;pd_(b,CHB[b],.012 if i<4 else .020,.0 if i<4 else .010,.040)
    for q in(0,1.5,2,3.5):pluck(B(b,q),CH[CHB[b]][0]+12+(12 if q==1.5 else 0),.075,-.2,.7)
mel(8,[[(0,81,3),(3,79,1)],[(0,77,2),(2,74,2)],[(0,77,2),(2,82,2)],[(0,79,4)]],.042);cymbal(B(12),.05,3.,1.6)
# III. the tune
theme(12,.84,False,.6)
# IV. slow gold
for i in range(8):
    b=20+i;pd_(b,CHB[b],.025,.029,.054,a=.35,r=.7)
    for k in range(8):pluck(B(b,k*.5),(CH[CHB[b]][1]+[CH[CHB[b]][1][0]+12,CH[CHB[b]][1][1]+12])[(0,2,3,4,5,4,3,2)[k]]+(12 if i>5 else 0),.050,-.35+.1*k,1.1)
mel(20,SLOW,.058,0,('str',));mel(20,SLOW,.038,-12,('str','cho'));mel(24,SLOW[4:],.05,0,('pno',));cymbal(B(28),.07,3.,1.8)
# V. the tune, bigger
theme(28,1.02,True,1.);cymbal(B(32),.05,3.,.9)
for i in range(0,8,2):church(B(28+i),53 if CHB[28+i] in('F','Dm','Bb') else 48,.050,.12)
# VI. the climb
PT=[(0,1,2,3),(0,2,1,3),(0,2,4,3),(1,3,5,4),(2,4,5,6),(2,5,4,6),(3,5,6,7),(3,6,5,7)]
for i in range(9):
    b=36+i;g=.66+.055*i;last=i==8;pd_(b,CHB[b],.030*g,.028*g*(i>1),.070*g,d=2 if last else 4)
    if last:
        for k in range(8):strings(B(b,k*.25),[69,72,74,78,81,84,86,90][k],.11,.040,0,.012,.08,nv=3)
        chug(b,CHB[b],.075,.5,4)
    else:chug(b,CHB[b],.055+.004*i);run16(b,CHB[b],.016+.0028*i,PT[i],0 if i<2 else 12)
mel(36,[[(0,69,2),(2,74,2)],[(0,72,2),(2,77,2)],[(0,74,2),(2,77,2)],[(0,79,2),(2,82,2)],[(0,79,2),(2,84,2)],[(0,84,3),(3,83,1)],[(0,81,2),(2,86,2)],[(0,84,2),(2,90,2)],[(0,93,2)]],.052,0,('str','bra'));cymbal(B(44,2),.10,.5,5.)
# VII. ten … one
for n in range(5):
    b=COUNT+n;pd_(b,CHB[b],.018+.007*n,.008+.009*n,.050+.008*n);chug(b,'D',.040+.014*n)
    for k in range(16):strings(B(b,k*.25),(86 if n<3 else 86+(0,3)[k//4%2] if n==3 else 84+(k//4)%2*2)-(12 if n<2 else 0),.10,.008+.0055*n+.0004*k,(-.5,.5)[k%2],.012,.05,nv=2)
for n in range(10):m=[62,64,66,67,69,71,72,74,76,78][n];brass(B(COUNT,2*n),m,BEAT*1.6,.018+.0045*n);brass(B(COUNT,2*n),m-12,BEAT*1.6,.010+.004*n);bell(B(COUNT,2*n),m+12,.030+.003*n,(-.3,.3)[n%2]);church(B(COUNT,2*n),50,.035+.011*n,.1,.7)
cymbal(B(MID),.15,4.5,3.2);choir(B(MID-1,3),62,BEAT*.98,.085,-.1,.05,.3);choir(B(MID-1,3),74,BEAT*.95,.050,.1,.05,.3);strings(B(MID-1,3),62,BEAT*.95,.06,0,.04,.2);brass(B(MID-1,3),62,BEAT*.9,.05)
# VIII. midnight: the old song, with everything
AUx=[[(0,65,1.5),(1.5,65,.5),(2,65,1),(3,69,1)],[(0,67,1.5),(1.5,65,.5),(2,67,1),(3,69,1)],[(0,65,1.5),(1.5,65,.5),(2,69,1),(3,72,1)],[(0,74,3),(3,74,1)],[(0,72,1.5),(1.5,69,.5),(2,69,1),(3,65,1)],[(0,67,1.5),(1.5,65,.5),(2,67,1),(3,69,1)],[(0,65,1.5),(1.5,62,.5),(2,62,1),(3,60,1)],[(0,65,3),(3,74,1)],[(0,72,1.5),(1.5,69,.5),(2,69,1),(3,65,1)],[(0,67,1.5),(1.5,65,.5),(2,67,1),(3,74,1)],[(0,72,1.5),(1.5,69,.5),(2,69,1),(3,72,1)],[(0,74,3),(3,77,1)],[(0,72,1.5),(1.5,69,.5),(2,69,1),(3,65,1)],[(0,67,1.5),(1.5,65,.5),(2,67,1),(3,69,1)],[(0,65,1.5),(1.5,62,.5),(2,62,1),(3,60,1)],[(0,65,4)]]
for i in range(15):
    b=MID+i;hot=i>=4;fire=i>=8;g=1.06 if not hot else 1.2 if not fire else 1.34
    for c,o,l in([(AC2x[b][0],0,2),(AC2x[b][1],2,2)] if b in AC2x else [(CHB[b],0,4)]):pd_(b,c,.030*g,.036*g,.072*g,d=l,o=o,a=.05)
    chug(b,CHB[b],.052*g);run16(b,CHB[b],.013 if not hot else .017*g,(0,2,4,6,7,6,4,2))
    church(B(b),55 if CHB[b][0] in 'FB' else 50,.085*g,.12);hot and church(B(b,2),62,.058,-.12);fire and church(B(b,1),67,.035,.25)
    for q,m,d in AUx[i]:
        t=B(b,q);l=d*BEAT*.96;m+=2;strings(t,m,l,.070*g,.05,.04,.25);strings(t,m+12,l,(.034 if not hot else .052),.05,.04,.25);brass(t,m,l,.066*g,-.15);hot and brass(t,m+12,l,.030*g,.2);choir(t,m,l,.054*g,.05,.07,.4);choir(t,m+(0 if not hot else 12),l,.030*g,-.3,.07,.4);bell(t,m+12,.020*g,.35,.6)
    if i%4==0 and i or i in(10,14):cymbal(B(b),.09 if i%8==0 else .07,3.,1.2)
DESC=[[(0,86,2),(2,83,2)],[(0,84,2),(2,81,2)],[(0,83,2),(2,86,2)],[(0,88,2),(2,84,2)],[(0,86,2),(2,83,2)],[(0,84,2),(2,86,2)],[(0,88,1),(1,86,1),(2,84,1),(3,81,1)]];mel(MID+8,DESC,.044,0,('str',),-.4);mel(MID+8,DESC,.030,-12,('bra',),.35)
# IX. the crown, and it all falls quiet
pd_(CROWN,'F+',.050,.064,.105,d=9,a=.03,r=4.);pd_(CROWN,'F+',.022,.034,0,d=9,a=.03,r=4.,up=12);cymbal(B(CROWN),.18,6.,1.9)
for m in(79,83,86,91):strings(B(CROWN),m,9*BEAT,.034,(m-85)*.06,.03,3.5);brass(B(CROWN),m-12,5*BEAT,.040,(85-m)*.05,.03,1.8)
for k,(q,m) in enumerate([(0,55),(1.5,62),(3,59),(4,55),(5.5,64),(7,62),(8,55),(10,59),(12,55)]):church(B(CROWN,q),m,.13*(1-k*.09),(-.3,.25,0)[k%3],1.1)
# X. the sparks become stars
g_=np.random.default_rng(21);PEN=[79,81,83,86,88,91,93,95,98,100]
t=B(67.2)
while t<B(73.2):
    u=(t-B(67.2))/(B(73.2)-B(67.2));d_=.05+.42*abs(u-.52)**1.5*2.2;bell(t,PEN[int(g_.integers(10))]+(12 if g_.random()<.3 else 0),(.006+.010*g_.random())*(1-.35*u),g_.uniform(-.9,.9),.8+.8*g_.random());t+=d_*(.4+1.2*g_.random())
for b,c,vs,vc in((68,'Dm+',.012,.020),(69,'Bb+',.013,.024),(70,'F/A+',.015,.027),(71,'Gm+',.018,.031),(72,'C+',.022,.037)):pd_(b,c,vs,vc,.034,a=.7,r=1.3)
for k,m in enumerate((86,88,90,91,93)):strings(B(68+k),m,BAR*1.05,.011+.002*k,-.3+.15*k,.8,1.2)
cymbal(B(73),.035,2.6,3.6)
def bugle(t0,v,pan,k=1.):
    n=int(4.3*SR);tt=np.arange(n)/SR;f=np.interp(tt,[0,.35,.62,.80,1.25,1.42,2.6,3.0,3.5,4.3],[294,392,396,659,665,1040,1049,1046,784,400])*k;f=f*(1+.006*np.sin(2*np.pi*5.4*tt)*np.clip((tt-1.3)/.6,0,1));p=2*np.pi*np.cumsum(f)/SR;x=np.sin(p)+.30*np.sin(2*p+.4)+.10*np.sin(3*p)+.05*np.sin(4*p);e=np.interp(tt,[0,.18,.6,1.4,2.5,3.1,3.7,4.3],[0,.30,.45,1.,.95,.6,.18,0]);x=(x*.5+noise(n,900,2600,1)*.10)*e;x=sosfilt(butter(1,2600,'low',fs=SR,output='sos'),x).astype(np.float32)
    put(x,t0,v*.55,pan,1.5,.8)
    for d,g,pn in((.75,.34,.5),(1.5,.20,-.5),(2.25,.11,.35)):put(sosfilt(butter(1,1500,'low',fs=SR,output='sos'),x).astype(np.float32),t0+d,v*g*.55,pn,1.6,.6)
bugle(WAKE+.95,.105,-.35)
pd_(73,'Bb+',.026,.034,.055,a=.5,r=1.);pd_(74,'C+',.028,.037,.060,a=.4,r=1.)
# XI. it walks
W2=[[(0,71,3),(3,69,1),(4,67,2),(6,64,2)],[(0,67,4),(4,64,2),(6,62,2)],[(0,62,2),(2,67,2),(4,71,3),(7,69,1)],[(0,69,6)]]
for i,(b,c) in enumerate(((75,'Dm+'),(77,'Bb+'),(79,'F+'),(81,'C+'))):
    pd_(b,c,.030,.038,.066,d=8,a=.35,r=1.);pd_(b,c,.011,.016,0,d=8,a=.6,r=1.2,up=12)
    for k in range(16):pluck(B(b,k*.5),(CH[c][1]+[x+12 for x in CH[c][1]])[(0,2,4,5,6,5,4,2)[k%8]],.046,-.4+.1*(k%8),1.3,.7)
    for q,m,d in W2[i]:t=B(b,q);l=d*BEAT*.98;strings(t,m+12,l,.060,.05,.12,.6);choir(t,m+12,l,.046,-.1,.16,.8);strings(t,m,l,.040,-.2,.12,.6);bell(t,m+24,.018,.3,1.2)
for k in range(1,int(LOOK-WALK)+1):
    t=WALK+k;n=int(1.6*SR);tt=np.arange(n)/SR;x=np.sin(2*np.pi*np.cumsum(46*(1+.8*np.exp(-tt*22)))/SR)*np.exp(-tt*3.4);put((x*np.minimum(tt/.004,1)).astype(np.float32),t,.24,(-.4+.05*k),.7);bell(t,(79,86,83,91)[k%4],.040,-.4+.05*k,1.6);bell(t+.03,(74,79,79,86)[k%4],.022,-.3+.05*k,1.4)
# XII. it looks back, and goes
pd_(83,'Bb+',.028,.036,.060,a=.4,r=1.);pd_(84,'C7+',.026,.034,.058,a=.4,r=.9);pd_(85,'F+',.030,.040,.070,d=9,a=.5,r=2.4);pd_(85,'F+',.012,.018,0,d=9,a=.7,r=2.4,up=12)
for q,m,d in((0,76,3),(3,79,1),(4,81,2),(6,78,2)):strings(B(83,q),m,d*BEAT*.98,.052,.05,.12,.6);choir(B(83,q),m,d*BEAT*.98,.040,-.1,.16,.8);piano(B(83,q),m-12,.06)
strings(B(85),79,8*BEAT,.046,.05,.3,2.2);choir(B(85),79,8*BEAT,.036,-.1,.4,2.2)
for k,m in enumerate((67,71,74,79,83,86,91,95,98)):bell(B(85)+.28*k,m,.034*(1-k*.05),-.6+.15*k,1.6)
church(B(85),55,.075,0,1.2);bell(B(87),91,.04,0,1.6)

if __name__=='__main__':
    import sys
    music_done();n=fireworks(CUES,lambda t:CH[CHB[min(int(t/BAR+1e-6),87)]][0],B(4))
    cheer(B(MID)+.15,B(MID+3),.10,3);cheer(B(CROWN)+.7,B(CROWN+2.2),.085,4);cheer(B(20)-.5,B(21,2),.028,5);cheer(B(45,3),B(50),.040,6)
    put(crk(4.5,240),B(CROWN)+1.6,.13,-.3,.5);put(crk(4.5,160,9000),B(CROWN)+2.,.10,.35,.6);wind(0,B(8),.05);wind(B(66),TOTAL,.040);print('fireworks heard',n)
    finish(sys.argv[1],TOTAL,(2.9,3400),(2.3,2300),1.6,.21,.40,([B(x) for x in(0,12,20,28,36,44,45,49,50,64,65,68,70,74,76,88)],[.80,.84,.80,.94,.88,1.0,.84,.98,1.16,1.20,1.24,.95,.84,.92,.98,.90]),1.25)
