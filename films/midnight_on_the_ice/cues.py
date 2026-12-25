"""ninety seconds up to the countdown, midnight at 1:40, thirty seconds of everything, and then the sky"""
import math,random
BPM=120.;BEAT=60/BPM;BAR=4*BEAT;B=lambda b,q=0:b*BAR+q*BEAT;END=88;TOTAL=B(END);FPS=30
KEYS=[65,67,69,72,74,77,79,81,84];HUE=['red','orange','gold','lime','green','teal','blue','violet','rose']
Q=[];R=random.Random(7)
def sky(t,kind,u,v,c,r=1.,s='kick',g=.8,m=None,c2=None,**k):Q.append(dict(t=t,w='sky',kind=kind,u=u,v=v,c=c,c2=c2 or c,r=r,s=s,g=g,m=m,**k))
def rack(t,kind,i,c,h=1.,s='hat',g=.4,m=None,tilt=0.,**k):Q.append(dict(t=t,w='rack',kind=kind,i=i,c=c,c2=k.pop('c2',c),r=h,s=s,g=g,m=m,tilt=tilt,**k))
cx=lambda i:(i-4)/4.
COUNT,MID,CROWN=45,50,65          # 1:30, 1:40, 2:10
# I. 0–4: a clock of single sparks
for b in range(1,4):
    for q in range(4):n=(b-1)*4+q;i=[4,5,3,6,2,7,1,8,0,4,3,5][n];rack(B(b,q),'comet',i,'silver',.24+.03*n,'tick',.40+.03*n)
# II. 4–12: the comet piano
PA=[[0,2,3,5,4,3,2,3],[2,3,5,6,5,3,2,None],[1,3,4,6,5,4,3,4],[1,3,4,6,7,6,4,None]];PB=[[4,5,7,8,7,5,4,5],[3,5,7,8,7,5,3,None],[1,4,6,7,6,4,1,4],[3,4,6,7,8,7,6,8]]
for b in range(4):
    for k,i in enumerate(PA[b]):
        if i is not None:rack(B(4+b,k*.5),'comet',i,HUE[i],1.25,'note',.72 if k%2==0 else .56,m=KEYS[i],fat=1)
    if b>=2:
        for q in(0,2):rack(B(4+b,q),'mine',4,'white',.5,'soft',.55)
for b in range(4):
    for k,i in enumerate(PB[b]):
        if i is not None:sky(B(8+b,k*.5),'pip',cx(i)*.80,.22+.065*i,HUE[i],.46,'note',.72 if k%2==0 else .58,m=KEYS[i]+12);rack(B(8+b,k*.5),'comet',i,HUE[i],.7,None)
    for q in(0,2):sky(B(8+b,q),'chrys',(-.62,.62,.62,-.62)[(b*2+q//2)%4],.52,('gold','teal','violet','rose')[b],.80,'kick',.60)
    for q in(1,3):rack(B(8+b,q),'mine',(2,6)[q//2],'white',.8,'snare',.42)
# III. 12–20: the tune gets its drums
P1=['red','teal','gold','violet','green','rose','blue','orange']
def drive(b0,n,g=1.,hue=0,fill=True,kinds=('peony','chrys','saturn','peony','palm','chrys')):
    for b in range(n):
        a=b0+b
        for k,q in enumerate((0,2)):
            side=(-1)**(k+b);u=side*(.30+.42*((b*3+k)%3)/2);v=.42+.16*((b+k)%3)/2;kd=kinds[(b*2+k)%len(kinds)];sky(B(a,q),kd,u,v,P1[(b*2+k+hue)%8],.95,'kick',.80*g,c2=P1[(b*2+k+3+hue)%8] if kd=='peony' else None)
        for k,q in enumerate((1,3)):
            i=[1,7,2,6,0,8,3,5][(b*2+k)%8];rack(B(a,q),'mine',i,'white',1.0,'snare',.62*g);rack(B(a,q),'mine',8-i,'white',1.0,None)
            if b>2:sky(B(a,q),'salute',[.55,-.5,.2,-.25][(b+k)%4],.72,'white',.50,None)
        if b<n-1 or not fill:
            run=[0,2,4,6,8,6,4,2] if b%2==0 else [8,6,4,2,0,2,4,6]
            for k in range(8):rack(B(a,k*.5),'comet',run[k],'gold' if b%4<2 else 'teal',.80,'hat',(.32 if k%2==0 else .22)*g)
        else:
            for k in range(8):sky(B(a,2+k*.25),'peony',-.8+k*.23,.62-.02*k,HUE[k],.62,'tom',(.50+.04*k)*g,m=[57,55,53,50,48,45,43,41][k])
drive(12,8,.92)
# IV. 20–28: slow gold, faces, snowflakes
for b,L in((20,[(-.42,.62,1.25,'gold')]),(21,[(.50,.52,1.2,'gold')]),(22,[(0.,.74,1.4,'gold')]),(23,[(-.70,.45,1.1,'amber'),(.70,.45,1.1,'amber')])):
    for k,(u,v,r,c) in enumerate(L):sky(B(b),'kamuro',u,v,c,r,'big' if k==0 else None,.66)
    rack(B(b,2),'fan',4 if b%2 else 2,'gold',.8,'soft',.45);b%2==0 and rack(B(b,2),'fan',6,'gold',.8,None)
for b,u,v,c in((24,-.5,.5,'blue'),(24.5,.45,.6,'rose'),(25,0,.7,'violet'),(25.5,-.2,.45,'gold')):sky(B(b),'peony',u,v,c,1.1,'kick',.55)
for k,(q,u,v,r) in enumerate([(0,-.48,.56,1.0),(1,.46,.66,.80),(2,-.05,.80,1.15),(3,-.75,.80,.62),(4,.76,.42,.85),(5,.18,.40,.62),(6,-.32,.30,.72),(7,.56,.90,.6)]):sky(B(26,q),'snow',u,v,('ice','white','ice','blue')[k%4],r,'bell',.6,m=[77,84,81,89,79,88,82,91][k])
for b in(26,27):rack(B(b),'mine',4,'ice',.7,'soft',.5)
# V. 28–36: the tune comes back bigger
drive(28,8,1.,3,True,('saturn','chrys','palm','peony','spider','peony'))
sky(B(32),'heart',0,.60,'rose',1.05,None)
# VI. 36–45: the climb, then one dark second
D=['red','green','violet','gold','blue','orange','teal','rose']
for b in range(9):
    b0=36+b;last=b==8
    for q in range(4):
        if last and q>=2:break
        side=(-1)**q;kd=(['peony','chrys'],['crossette','peony'],['chrys','spider'],['crossette','saturn'],['chrys','crossette'])[b//2][q%2];sky(B(b0,q),kd,side*(.28+.13*((b+q)%4)),.36+.10*((b*2+q)%4),D[(b*2+q)%8],.82+.03*b,'kick' if q%2==0 else 'snare',.58+.04*b,c2=D[(b*2+q+4)%8])
    st=2 if b<2 else 4 if b<6 else 8
    for k in range(2*st if not last else st):
        q=k*2/st;i=(k*2 if b%2==0 else 8-k*2)%9 if st<8 else k%9;rack(B(b0,q),'comet',i,D[(k+b)%8] if b>3 else 'gold',.75+.07*b,'hat' if b<6 else 'roll',.24+.035*b)
    if b in(2,4):rack(B(b0),'fount',1,'silver',.8+.1*b,'fount',.35,dur=BAR*2);rack(B(b0),'fount',7,'silver',.8+.1*b,None,dur=BAR*2)
    if b==6:
        for i in(0,2,4,6,8):rack(B(b0),'fount',i,'gold',1.3,'fount' if i==4 else None,.50,dur=BAR*2.45)
    if b>=6:
        for k in range(8 if not last else 4):sky(B(b0,k*.5+.25),'salute',-.85+((k*5+b)%9)*.21,.45+.05*((k*3)%7),'white',.5,'crack',.32+.03*k)
# VII. 45–50: ten … one
CC=['gold','gold','gold','teal','teal','violet','rose','orange','red','white']
for n in range(10):
    t=B(COUNT,2*n);sky(t,'text',0,.31,CC[n],1.0,'count',.70+.04*n,m=n,txt=str(10-n),hold=.62,life=1.0,lift=1.0 if n else .45);j=n%5
    for i in(j,8-j):rack(t+BEAT,'mine',i,CC[n],.55+.06*n,'snare' if i==j else None,.36+.05*n)
    if n>=4:
        for k in(1,3):rack(t+k*BEAT/2,'comet',(n*3+k)%9,'silver',.6,'hat',.30+.03*n)
    if n>=6:
        for sg in(-1,1):sky(t+BEAT,'pip',sg*(.88-.07*(n-6)),.30+.05*(n-6),CC[n],.7,None)
    if n>=8:
        for k in range(8):i=k if n==8 else 8-k;rack(t+k*BEAT/4,'comet',i,'gold',.45+.07*k,'roll',.28+.06*k+.1*(n-8))
# VIII. 50–65: thirty seconds of everything
sky(B(MID),'text',0,.50,'gold',1.45,'big',1.,txt='2027',hold=3.0,life=5.0)
for u,v in((-.84,.34),(.84,.34)):sky(B(MID),'kamuro',u,v,'gold',1.2,None)
for i in range(9):rack(B(MID),'fan',i,('red','gold')[i%2],1.4,'big' if i==4 else None,.8);rack(B(MID),'mine',i,('gold','rose')[i%2],1.1,None)
sky(B(MID),'salute',0,.5,'white',1.2,'salute',.9)
G=['red','gold','teal','violet','green','rose','blue','orange','white'];gd='gold'
BIG=['none','chrys','saturn','willow','crossette','palm','kamuro','heart','sun','spider','saturn','kamuro','crossette','chrys','willow']
for b in range(15):
    b0=MID+b;c=G[(b*2)%9];d=G[(b*2+5)%9];hot=b>=4;fire=b>=8;end=b>=12;k0=BIG[b]
    if k0!='none':sky(B(b0),k0,*((0,.50) if k0 in('heart','sun') else {1:(-.74,.40),2:(.74,.42)}.get(b) or [(0,.56),(-.38,.52),(.38,.52),(0,.60)][b%4]),{'kamuro':gd,'willow':'amber','palm':gd,'heart':'rose','sun':gd}.get(k0,c),1.5 if k0 in('kamuro','willow') else 1.3,'big' if b%4==0 else 'kick',1. if b%4==0 else .9,c2=d)
    for q in(1,3):
        u=(.52 if b>1 else .72)+.16*((b+q)%3)*(1 if b>1 else .5);kd=('peony','chrys','ring')[(b+q)%3];sky(B(b0,q),kd,-u,.34+.05*(b%4),d if q==1 else c,.90,'snare',.82,c2=c);sky(B(b0,q),kd,u,.34+.05*(b%4),d if q==1 else c,.90,None,c2=c)
        rack(B(b0,q),'mine',(1,3,5,7)[(b+q)%4],'white',1.1,None);rack(B(b0,q),'mine',8-(1,3,5,7)[(b+q)%4],'white',1.1,None)
    if b>1:u=(-1)**b*.30;sky(B(b0,2),('chrys','peony','crossette','peony')[b%4],u,.62-.05*(b%3),G[(b*2+3)%9],1.08,'kick',.88,c2=G[(b*2+7)%9])
    if hot:
        for k in range(4):sky(B(b0,k+.5),('peony','strobe','pip','crackle')[(k+b)%4],(-.74,.62,-.22,.30)[k]+.05*((b*3)%4),.46+.08*((b+k)%4),G[(b*3+k)%9],.82,'tom',.52+.02*b,m=[43,47,50,55][(k+b)%4])
    for k in range(8):
        i=k if b%2==0 else 8-k;rack(B(b0,k*.5),'comet',i,(c,d)[k%2],1.2 if not hot else 1.5,'hat',.34 if k%2==0 else .26);hot and rack(B(b0,k*.5),'comet',8-i,(d,c)[k%2],1.5,None)
    if b in(2,4,6,8,10,12,14):
        for i in range(0,9,2 if b<4 else 1):rack(B(b0),'fan',i,(c,gd)[i%2],1.25+.03*b,None)
    if b==4:
        for i in range(9):rack(B(b0),'fount',i,HUE[i],1.4,'fount' if i==4 else None,.45,dur=BAR*11)
    if fire:
        for k in range(4):sky(B(b0,k+.25),'salute',-.8+((k*4+b*2)%9)*.2,.32+.05*((k*5+b)%9),'white',.55,'crack',.38);sky(B(b0,k),('spider','peony','chrys')[(k+b)%3],(.84,-.84)[k%2]*(1-.08*((b+k)%3)),.42+.10*((b*2+k)%4),G[(b*4+k*2+1)%9],.95,None,c2=G[(b+k)%9])
    if end:
        for k in range(8):sky(B(b0,k*.5+.25),'peony' if k%2 else 'strobe',-.9+((k*7+b*3)%10)*.2,.30+.07*((k*3+b)%7),G[(k+b)%9],.72,None)
for k in range(16):sky(B(64,k*.25),'peony' if k%2 else 'chrys',(-1)**k*(.12+.052*k),.32+.025*k,G[k%9],.80,'tom',.48+.035*k,m=43+k//2)
# IX. 65: the crown
for u,v,r in((0,.70,2.05),(-.46,.55,1.8),(.46,.55,1.8),(-.88,.42,1.55),(.88,.42,1.55)):sky(B(CROWN),'crown',u,v,'gold',r,'big' if u==0 else None,1.3)
for i in range(9):rack(B(CROWN),'fan',i,'gold',1.8,None);rack(B(CROWN),'mine',i,'white',1.5,None)
for k,(u,v) in enumerate(((-.6,.66),(.6,.66),(-.25,.46),(.25,.46),(0,.58),(-.8,.5),(.8,.5))):sky(B(CROWN)+.02+k*.07,'salute',u,v,'white',1.,'salute',.85-.05*k)
# X. the elk of light begins to gather
ELK=B(69)
Q.sort(key=lambda q:q['t'])
if __name__=='__main__':
    print(len(Q),'fireworks;',sum(q['s'] is not None for q in Q),'sounds');h=[0]*END
    for q in Q:h[int(q['t']/BAR+1e-6)]+=1
    print(h);print('countdown',B(COUNT),'midnight',B(MID),'crown',B(CROWN),'end',TOTAL)
