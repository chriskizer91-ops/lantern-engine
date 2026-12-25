from light import *
from paths import BUILD
BPM=66.;BEAT=60/BPM;BAR=4*BEAT;B=lambda b,q=0:b*BAR+q*BEAT;TOTAL=B(118);FPS=30
EV=dict(total=TOTAL,ignite=[],steps=[],fire=[],wind=[],booms=[],owl=[],birds=[],cheer=[],tones=[69,72,74,77,79,81,84,77,81,84,86,89])
# ═════ fireworks
FCOL=dict(gold=(1.,.56,.17),red=(1.,.12,.07),green=(.18,1.,.36),blue=(.22,.42,1.),violet=(.68,.24,1.),white=(1.,.90,.78),rose=(1.,.30,.45),teal=(.12,.85,.90))
class FW:
    def __init__(s,sc,t,az,el,dist,R,kind,c,seed,lift=1.15):
        s.t=t;cam=sc.cam;f=-sc.R[2];h=math.atan2(f[0],f[1])+math.radians(az);e=math.radians(el);s.c=cam+dist*np.array([math.sin(h)*math.cos(e),math.cos(h)*math.cos(e),math.sin(e)]);s.dist=dist;s.R=R;s.k=kind;s.col=np.array(FCOL[c] if isinstance(c,str) else c);s.lift=lift;s.p0=s.c-np.array([R*.12*(-1)**seed,0,dist*math.sin(e)*.92]);r=np.random.default_rng(seed)
        n=dict(peony=230,willow=140,ring=64,crackle=190,palm=46,text=0)[kind];v=r.standard_normal((n,3));v/=np.linalg.norm(v,axis=1)[:,None]+1e-9;s.sp=(.86+.16*r.random(n)) if kind!='palm' else (.6+.5*r.random(n))
        if kind=='ring':a=np.linspace(0,TAU,n,endpoint=False);q=np.stack([np.cos(a),np.sin(a)*.35,np.sin(a)],1);v=q@np.array([[1,0,0],[0,1,0],[0,0,1]]);s.sp=.97+.06*r.random(n)
        s.v=v;s.r=r.random((n,3));s.life=dict(peony=1.9,willow=3.6,ring=1.9,crackle=2.3,palm=2.8,text=5.6)[kind]
        if kind=='text':
            im=Image.new('L',(900,300),0);ImageDraw.Draw(im).text((450,150),'2027',font=font('cg600',330),fill=255,anchor='mm');a=np.asarray(im)>120;ys,xs=np.where(a);r2=np.random.default_rng(3);P_=[]
            for i in r2.permutation(len(ys)):
                p=np.array([xs[i],ys[i]],float)
                if len(P_)==0 or np.min(np.hypot(*(np.array(P_)-p).T))>8.6:P_.append(p)
                if len(P_)>=620:break
            P_=np.array(P_);rt=np.array([f[1],-f[0],0.]);rt/=np.linalg.norm(rt);u=np.cross(rt,f)
            s.tg=((P_[:,0]-450)/450*R)[:,None]*rt+(-(P_[:,1]-150)/450*R)[:,None]*u;s.r=r.random((len(P_),3))
    def light(s,t):
        u=t-s.t
        if u<0:return np.zeros(3)
        if s.k=='text':return np.array(FCOL['gold'])*.75*ss(0,.3,u)*(1-ss(3.4,5.4,u))
        a=min(u/.05,1)*math.exp(-u*(1.05 if s.k=='willow' else 1.7));return (s.col*.8+.2)*a*(1.6*math.exp(-u*9)+1.)*(s.R/45.)
    def pos(s,u):
        if s.k=='text':e=1-np.exp(-u*3.2);dr=np.clip(u-3.4,0,9);return s.c+s.tg*e+np.stack([s.r[:,0]*0+(s.r[:,0]-.5)*dr*3,0*dr+s.r[:,1]*0,-(2.2*dr**2*(.5+s.r[:,2]))],1) if np.ndim(u)==0 else None
        k=dict(peony=2.4,willow=1.7,ring=2.4,crackle=2.4,palm=1.9)[s.k];g=dict(peony=2.6,willow=3.9,ring=2.2,crackle=2.6,palm=5.)[s.k]*s.R/45;return s.c+s.v*(s.sp*s.R*(1-math.exp(-k*u)))[:,None]-np.array([0,0,g*u*u*.9])
    def draw(s,t,px=1.):
        u=t-s.t;S=[];Q=[]
        if -s.lift<u<0:
            a=(u+s.lift)/s.lift;f=lambda q:s.p0+(s.c-s.p0)*(1-(1-q)**1.7);n=7
            for i in range(n):
                q0=a-(i+1)*.022;q1=a-i*.022
                if q0>0:S.append([*f(q0),*f(q1),*(np.array([1.,.62,.28])*2.2*(1-i/n)*(1-a*.5)),1.2*px])
        if 0<=u<s.life:
            tw=1.
            if s.k=='text':
                P1=s.pos(u);P0=s.pos(max(u-.05,0));b=ss(0,.12,u)*(1-ss(3.7,5.5,u));w=.72+.28*np.sin(t*9+s.r[:,0]*40);c=(np.array([1.,.66,.26])*(1-s.r[:,1:2]*.3)+np.array([.0,.12,.22])*s.r[:,1:2]);E_=c*(4.6*b*w)[:,None]*(1+2.5*math.exp(-u*3));S.append(np.c_[P0,P1,E_,np.full(len(P1),2.15*px)])
            else:
                segs=dict(peony=2,willow=7,ring=2,crackle=2,palm=6)[s.k];ds=dict(peony=.055,willow=.085,ring=.05,crackle=.05,palm=.07)[s.k];f=(1-u/s.life)**(1.3 if s.k!='willow' else .9)
                for i in range(segs):
                    u1=u-i*ds;u0=u1-ds
                    if u1<=0:break
                    P1=s.pos(u1);P0=s.pos(max(u0,0));w=np.ones(len(P1))
                    if u>s.life*.45:w=.45+.9*(np.sin(t*24+s.r[:,0]*90)>0)
                    c=s.col*(1-.55*math.exp(-u*5))+np.ones(3)*.55*math.exp(-u*5);E_=c[None]*(3.8*f*w*(1-i/segs)**1.4)[:,None];S.append(np.c_[P0,P1,E_,np.full(len(P1),1.45*px)])
                if s.k=='crackle' and .7<u<2.2:
                    P1=s.pos(u);m=np.sin(t*31+s.r[:,1]*300)>.86
                    for p in P1[m]:Q.append([*p,s.dist*.010,3.,2.6,2.0,0,2,1,0,0])
                if u<.35:q=(1-u/.35)**2;Q.append([*s.c,s.R*.62,*((s.col*.6+.4)*.13*q),0,0,1,0,0]);Q.append([*s.c,s.R*.16,*(np.array([1.,.9,.75])*.55*q),0,0,1,0,0])
                Q.append([*(s.c-np.array([0,0,u*u*1.5])),s.R*1.5*(1-math.exp(-2.4*u)+.1),*(s.col*.022*f),0,0,1,0,0])
        return [np.atleast_2d(np.array(q,np.float32)) for q in S],Q
def salvo(sc,t,L,px=1.):
    S=[];Q=[];c=np.zeros(3)
    for q in L:
        if -q.lift<t-q.t<q.life:a,b=q.draw(t,px);S+=a;Q+=b
        c+=q.light(t)
    return S,Q,c
_FW={}
def show(n):
    if n in _FW:return _FW[n]
    sc=scene(n);r=np.random.default_rng(21);L=[];C_=['gold','red','teal','violet','gold','green','rose','blue','white']
    def add(t,az,el,d,R,k,c):L.append(FW(sc,t,az,el,d,R,k,c,len(L)+1))
    if n=='H':
        add(B(93),4,31,240,62,'willow','gold');add(B(93)+.10,-16,27,240,44,'peony','red');add(B(93)+.2,23,27,240,44,'peony','teal')
        for i in range(2,24):
            t=B(93,i*.5)
            if B(95,2)<t<B(97,2.2):continue
            add(t+.02,(-26,17,-6,28,6,-18,22,-1,12)[i%9]+r.normal()*2,23+13*r.random(),240,34+16*r.random(),('peony','ring','crackle','peony','willow','palm','peony','crackle','ring')[i%9],C_[(i*4)%9])
        add(B(96),4.5,39.2,240,70,'text','gold');add(B(96)+.05,-25,27,240,32,'peony','rose');add(B(96)+.05,27,27,240,32,'peony','teal')
        for i in range(0,20):add(B(97,2+i*.5)+.02,(-24,20,-4,27,-14,10,-27,4,16)[i%9]+r.normal()*2,24+13*r.random(),240,38+18*r.random(),('peony','crackle','willow','peony','ring','palm')[i%6],C_[(i*5+2)%9])
        for i in range(9):add(B(99,2)+i*.09,-28+i*7,26+8*((i*3)%4)/3,240,50,'peony' if i%2 else 'willow',C_[i%9])
    if n=='E':
        for i in range(0,23):add(B(100,i*.75)+.05,(-24,14,-8,26,3,-16,20,-28,9)[i%9]+r.normal()*2,6.5+7*r.random(),430,52+22*r.random(),('willow','peony','crackle','peony','ring','willow','palm')[i%7],C_[(i*4+1)%9])
        for i in range(8):add(B(104)+i*.11,-27+i*7.6,8+6*((i*3)%4)/3,430,72,'willow' if i%2 else 'peony',C_[(i*2)%9])
    _FW[n]=L;return L
def glowcol(t,seed=4):
    """what the fireworks do to the light when we are looking at something else"""
    r=np.random.default_rng(seed);c=np.zeros(3);K=list(FCOL.values())
    for i in range(60):
        u=t-(B(100)+i*BEAT*.75);
        if 0<=u<4:c+=np.array(K[(i*3)%8])*min(u/.05,1)*math.exp(-u*1.8)*(.6+.8*r.random(60)[i])
    return c
# ═════ the shots:  (name, first bar, last bar, dissolve-in seconds, function(t in shot, t in film))
SH=[]
def shot(n,a,b,x=0.):
    def d(f):SH.append(dict(n=n,a=B(a),b=B(b),x=x,f=f,foot={},people=None));return f
    return d
def dusk(f,sc,k,t):
    """0 golden, 1 blue hour, 2 night"""
    u=ss(0,.95,k);w=ss(1.,1.95,k);el=mix(11.,2.6,min(k/.95,1.15));az=math.radians(-20);e=math.radians(el);sd=(math.sin(az)*math.cos(e),math.cos(az)*math.cos(e),math.sin(e));q=1-ss(.35,.98,k)
    f.I.update(sun=np.array([1.,mix(.95,.50,u),mix(.90,.24,u)])*.80*q,blue=np.array([mix(.9,.62,u),mix(.95,.80,u),1.])*mix(.40,.30,u)*(1-w)+0,night=1.*w,aur=1.*w)
    f.zen=np.array([.085,.16,.36])*(1-u)*(1-w)+np.array([.020,.043,.125])*u*(1-w)+np.array(SKYN['zen'])*w;f.hor=np.array([.62,.36,.22])*(1-u)*(1-w)+np.array([.26,.125,.125])*u*(1-w)+np.array(SKYN['hor'])*w
    f.glow=(sd,(1.25*(1-w),.52*(1-w),.16*(1-w)),mix(.75,.34,u)*(1-w),1-ss(.80,.99,k));f.cloud=.85*(1-w);f.cc=(*(np.array([1.10,.46,.24])*mix(.8,.34,u)*(1-w)),*(np.array([.42,.26,.34])*mix(.8,.45,u)*(1-w)));f.star=ss(1.25,2.,k)*1.1
    f.haze=np.array([.21,.13,.11])*mix(1.,.45,u)*(1-w)+np.array([.011,.021,.042])*w;f.hazesun=np.array([.55,.24,.075])*q;f.hazea=.62;f.hazed=1900;f.ex=mix(mix(2.25,4.1,u),8.,w);f.snowamb=np.array([.10,.075,.075])*(1-w)*mix(1,.5,u)+np.array([.012,.019,.034])*w
@shot('E',0,5)
def s01(f,sc,t,T):
    k=mix(0,1.02,(t/B(5))**.92);dusk(f,sc,k,T);f.view=lerpk([(0,(-.12,.23,.98)),(B(5),(-.05,.10,.80))],t);f.lean=(mix(-.5,.5,t/B(5)),0);f.focus=1/140.;f.snowscale=4.;f.snowfocus=60;f.snow=700;f.wind=(.4,.1);f.spr=smoke(SMK(sc),T,.75,mix(.30,.11,t/B(5)),9,1.15,.030,7.,10.,.30,(1.1,.86,.78));f.fade=(ss(0,2.6,t),)*3
    f.text=[words([('December 21','cg500',84,.03),('the shortest day of the year','cg500i',50,.012)],.80,fadeio(t,5.2,13.6))]
@shot('C',5,8,1.2)
def s02(f,sc,t,T):
    f.I=dict(night=.10,aur=np.array([0.88,0.38,0.92])*7.8);f.zen=(.008,.020,.064);f.hor=(.085,.056,.088);f.star=.25;f.ex=8.4;f.view=lerpk([(0,(-.30,-.02,.80)),(B(3),(.10,.02,.74))],t);f.lean=(mix(-.08,.08,t/B(3)),0);f.snow=1300;f.snowamb=(.03,.04,.075);f.haze=(.030,.034,.06)
@shot('E',8,12,1.2)
def s03(f,sc,t,T):
    dusk(f,sc,mix(1.12,2.,ss(0,B(3.2),t)),T);f.view=lerpk([(0,(.02,-.12,.74)),(B(4),(.02,.25,.90))],t);f.lean=(mix(.5,-.3,min(t/B(4),1)),0);f.focus=1/140.;f.snowscale=4.;f.snowfocus=60;f.snow=500;f.aur=.10*ss(B(1.5),B(4),t);f.spr=smoke(SMK(sc),T,.45,.045,9,1.15,.030,7.,10.,.26)
    f.text=[words([('The word solstice means','cg500i',56,.012),('the sun stands still.','cg500i',56,.012)],.80,fadeio(t,2.2,11.2))]
@shot('E',12,16)
def s04(f,sc,t,T):
    s03(f,sc,t+B(4),T);f.view=lerpk([(0,(.02,.25,.90)),(B(4),(.0,.25,1.))],t);f.lean=(mix(-.3,.3,t/B(4)),0);f.aur=mix(.10,.44,ss(0,B(2.6),t));f.star=1.35;f.ex*=mix(1.,.72,ss(0,B(3),t))
    a=fadeio(t,1.2,12.9,1.8,1.4);f.text=[words([('The Light Comes Back','cg600',142,.030)],.245,a),words([('a film for the winter solstice and the new year','cg500i',50,.014)],.325,a*ss(2.4,4.0,t))]
@shot('F',16,20,1.4)
def s05(f,sc,t,T):
    l=sc.lamps['L1']['p'];c=B(2);k=on(t,c,.7);f.I=dict(night=.85,aur=1.,L1=np.array([1,1,1])*.62*k);f.star=0;f.ex=mix(8.5,5.2,ss(c-.2,c+2.4,t));f.view=lerpk([(0,(-.10,.02,.98)),(B(4),(-.06,.05,.74))],t);f.lean=(mix(-.016,.016,t/B(4)),mix(.004,-.004,t/B(4)));f.focus=1/2.19;f.snow=1500;f.snowfocus=2.2;f.snowscale=.45
    f.spr=mote([l[0]+1.0,l[1]-.35,l[2]-.55],[l[0],l[1],l[2]+.02],t-(c-1.7),1.7,.17)+sparks([l[0],l[1],l[2]+.03],t,c,40,.16,5,.34)
    if k>0:h=.052*(1+.10*math.sin(T*9)+.07*math.sin(T*23));f.spr+=[[l[0]+.003*math.sin(T*7),l[1]-.02,l[2]+h*.55-.012,h,2.2*min(k,1.3),2.2*min(k,1.3),2.2*min(k,1.3),0,4,.42,.05*math.sin(T*5),0],[*l,.55,.13*min(k,1.5),.06*min(k,1.5),.019*min(k,1.5),0,0,1,0,0]]
    f.text=[words(L1('On the longest night, somebody lights the first one.'),.90,fadeio(t,B(2.2),B(3.9)))]
@shot('A',20,25,1.2)
def s06(f,sc,t,T):
    P_=sc.J['path'];hero=Walk(P_,7.3,13.0,1.8,1.05,look=[(B(3)-1.2,(2.4,11.7)),(B(4),(5.4,13.6))]);f.people=[hero];c=B(3);f.I=dict(night=.95,aur=1.,L1=1.,L2=on(t,c),cabin=wake(t,B(4)));f.aur=.30;f.view=lerpk([(0,(-.38,-.18,.56)),(B(1.2),(-.34,-.16,.60)),(B(3.4),(.02,-.10,.74)),(B(5),(.16,-.05,.80))],t);f.lean=(mix(-.09,.08,t/B(5)),0);f.focus=1/11.
    p,h,ph,bl,_=hero.state(t);q=lantern_at(p,sc.gz(*p),h,ph,bl,hero.k,0,T,0);f.spr=mote(q,sc.lamps['L2']['p'],t-(c-.95),.95)+sparks(sc.lamps['L2']['p'],t,c)+smoke([[10.27,18.37,7.2,'cabin']],T,f.I['cabin'])
@shot('A',25,29)
def s07(f,sc,t,T):
    P_=sc.J['path'];h=(1.05,12.55);f.people=[Walk([(.4,11.2),h],1.2,1.25,-9,1.,look=[(-9,(5.4,13.6))]),folk(0,[(5.3,14.6),(4.9,13.4),(3.9,13.2),(2.5,13.35)],.2,3.5,.5,1.05,[(4.,h)]),folk(1,[(5.6,14.7),(5.3,13.5),(4.3,13.4),(3.75,13.3)],-.6,2.75,1.2,1.05,[(5.,h)])]
    f.I=dict(night=.80,aur=1.,L1=1.,L2=1.,cabin=1.,cab2=wake(t,B(2.2)));f.aur=.32;f.view=lerpk([(0,(.40,-.16,.50)),(B(4),(.22,-.10,.58))],t);f.lean=(mix(.08,-.02,t/B(4)),0);f.focus=1/13.;f.spr=smoke([[10.27,18.37,7.2,'cabin']],T,1.)
    f.text=[words(L1('Then somebody else sees it.'),.90,fadeio(t,2.4,9.6))]
@shot('A',29,33,.9)
def s08(f,sc,t,T):
    P_=sc.J['path'];f.people=line(P_,[0,1],14.4,20.7,.2,1.30,look=[(6.,(-1.0,20.8))])+[folk(2,[(-9.6,22.5),(-7.6,20.9),(-4.6,19.6),(-1.6,18.6)],.3,7.2,.0,1.25,look=[(6.4,(.4,20.4))])];c=B(2);f.I=dict(night=.76,aur=1.,L1=1.,L2=1.,cabin=1.,cab2=1.,L3=on(t,c));f.aur=mix(.34,.5,ss(0,B(4),t));f.view=lerpk([(0,(-.02,-.02,.70)),(B(4),(-.02,.12,.98))],t);f.lean=(mix(-.06,.06,t/B(4)),0);f.focus=1/18.
    f.spr=sparks(sc.lamps['L3']['p'],t,c)+smoke([[10.27,18.37,7.2,'cabin'],[-12.12,28.02,6.75,'cab2']],T,1.)
@shot('B',33,37,1.3)
def s09(f,sc,t,T):
    P_=sc.J['path'];f.people=line(P_,[0,1,2],5.6,10.9,0,1.05,1.6,look=[(6.2,(-2.4,10.4))]);c=B(2);f.I=dict(night=.95,aur=1.,L1=on(t,c));f.aur=.34;f.view=lerpk([(0,(-.22,.12,.78)),(B(4),(-.26,-.12,.66))],t);f.lean=(mix(-.09,.05,t/B(4)),0);f.focus=1/12.;f.spr=sparks(sc.lamps['L1']['p'],t,c)
@shot('B',37,41)
def s10(f,sc,t,T):
    P_=sc.J['path'];f.people=line(P_,[0,1,2],11.9,19.6,0,.98,1.65,look=[(8.8,(.8,17.1))]);c=B(2.75);f.I=dict(night=.82,aur=1.,L1=1.,L2=on(t,c));f.aur=.36;f.view=lerpk([(0,(-.26,-.12,.52)),(B(4),(.04,-.06,.58))],t);f.lean=(mix(-.08,.09,t/B(4)),0);f.focus=1/14.;f.spr=sparks(sc.lamps['L2']['p'],t,c)
@shot('B',41,46,.8)
def s11(f,sc,t,T):
    P_=sc.J['path'];q=sc.lamps['fire']['p'];lk=(q[0],q[1]);f.people=[Walk(P_,22.3,24.5,-.2,1.2,look=[(1.6,lk)])]+[folk(0,P_,20.6,23.1,.2,1.1,[(2.6,lk)],.15),folk(1,P_,19.3,22.0,.5,1.1,[(3.4,lk)],.65),folk(2,P_,17.6,21.4,.6,1.15,[(4.4,lk)],-.35),folk(3,[(11.6,26.8),(10.2,25.2),(9.2,22.9)],.2,4.4,3.6,1.05,[(7.6,lk)]),folk(4,[(12.4,26.2),(10.9,24.4),(9.5,21.7)],.0,4.8,4.4,1.05,[(8.8,lk)])]
    c=B(1);k=on(t,c,.9);f.I=dict(night=mix(.8,.62,ss(c,c+3,t)),aur=1.,L1=1.,L2=1.,fire=k);f.aur=.40;f.view=lerpk([(0,(.40,-.04,.46)),(B(1.4),(.38,.0,.50)),(B(5),(.18,.08,.80))],t);f.lean=(mix(.09,-.05,t/B(5)),0);f.focus=1/20.
    if k>0:f.spr=flames(sc,'fire',min(k,1.6),T,1.12*min(1,.3+k*.7))+embers(q,T,14)+sparks(q,t,c,110,1.7,7,3.2)
    f.text=[words([('You can light a hundred lamps from one flame,','cg500i',54,.012),('and the flame is no smaller.','cg500i',54,.012)],.86,fadeio(t,6.4,16.6))]
CB=['L1','L2','L3']
@shot('C',46,50,1.2)
def s12(f,sc,t,T):
    P_=sc.J['path'];f.people=line(P_,[0,1,2,3,4],8.6,17.0,0,1.12,1.75)+[folk(5,[(7.6,14.2),(6.6,13.3),(4.7,13.5)],.2,2.8,B(2.6),1.05,[(B(2.6)+3,(1.2,15.))])];f.I=dict(night=.86,aur=1.,L1=on(t,B(.75)),house=wake(t,B(2)));f.aur=.40;f.view=lerpk([(0,(-.34,-.14,.66)),(B(4),(-.04,-.06,.84))],t);f.lean=(mix(-.1,.08,t/B(4)),0);f.focus=1/14.;f.spr=sparks(sc.lamps['L1']['p'],t,B(.75))+smoke([[13.3,16.4,7.15,'h'],[-12.5,21.8,7.15,'h'],[-10.8,36.2,7.15,'h']],T,f.I['house'])
@shot('C',50,55)
def s13(f,sc,t,T):
    P_=sc.J['path'];lk=(5.8,21.8);f.people=line(P_,[0,1,2,3,4],16.9,23.0,0,.95,1.5,look=[(6.6,lk)])+[folk(5,[(4.6,13.6),(4.05,12.9)],.0,.8,.2,.8,[(1.6,(4.6,11.3)),(6.8,(2.6,17.6))]),folk(6,[(-7.4,17.3),(-5.2,17.0),(-1.8,17.4),(1.0,18.2)],.2,8.0,1.4,1.2,[(9,lk)]),folk(7,[(-7.8,17.1),(-5.4,16.5),(-2.2,16.6),(.9,17.2)],-.8,7.2,1.6,1.2,[(9.4,lk)])];a,b=B(1),B(3);f.I=dict(night=.76,aur=1.,L1=1.,house=1.,L2=on(t,a),L3=on(t,b),chapel=wake(t,B(3.7)));f.aur=.42;f.view=lerpk([(0,(.30,-.16,.56)),(B(2),(.26,-.12,.58)),(B(5),(.24,.02,.80))],t);f.lean=(mix(.08,-.08,t/B(5)),0);f.focus=1/18.;f.spr=sparks(sc.lamps['L2']['p'],t,a)+sparks(sc.lamps['L3']['p'],t,b,46,1,9)
@shot('H',55,59)
def s14(f,sc,t,T):
    f.people=crowd((-1.2,24.));k=on(t,.02,1.1);f.I=dict(night=.70,aur=1.,house=1.,chapel=1.,lamps=1.,tree=.85*k);f.aur=.42;f.view=lerpk([(0,(-.16,-.54,.56)),(1.4,(-.16,-.50,.58)),(B(4),(-.05,-.17,1.))],t);f.lean=(mix(-.07,.07,t/B(4)),0);f.focus=1/16.;f.ex=auto_ex(sc,f.I,.92);f.spr=smoke([[13.3,16.4,7.15,'h'],[-12.5,21.8,7.15,'h']],T,1.)
def tinies(sc,s0,n,gap,t,v,T):
    P_=smoothpath(sc.J['path']);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))];S=[];G=[]
    for i in range(n):
        u=s0+v*t-i*gap*(1+.12*math.sin(i*2.1));
        if u<0:continue
        x,y=np.interp(u,L,P_[:,0]),np.interp(u,L,P_[:,1]);x+=.5*math.sin(i*1.9);z=sc.gz(x,y)+1.0;b=.8+.2*math.sin(T*5+i*3);S.append([x,y,z,.62,.55*b,.27*b,.085*b,0,0,1,0,0]);S.append([x,y,z,.18,2.4*b,1.2*b,.36*b,0,0,1,0,0]);G.append([x,y,z,.42*b*sc.lp,.21*b*sc.lp,.078*b*sc.lp])
    return S,G
@shot('E',59,63,1.2)
def s15(f,sc,t,T):
    g=lambda b:wake(t,B(b));f.I=dict(night=.52,aur=.7,w1=1.,w2=wake(t,B(.4)),w3=wake(t,B(1.)),w4=wake(t,B(1.6)),tree=.30,lamps=.8);f.aur=.46;f.view=lerpk([(0,(-.10,-.24,.62)),(B(4),(.16,.10,.90))],t);f.lean=(mix(-.8,.8,t/B(4)),0);f.focus=1/120.;f.snowscale=4.;f.snowfocus=60;f.snow=600;S,G=tinies(sc,128,30,3.0,t,2.2,T);f.spr=S+smoke(SMK(sc),T,{k:min(v,1) for k,v in f.I.items() if k[0]=='w'},.040,9,1.15,.030,7.,10.,.26);f.extra=G;f.ex=auto_ex(sc,f.I,.95)
@shot('D',63,68,1.2)
def s16(f,sc,t,T):
    P_=sc.J['path'];f.people=line(P_,[0,1,2,3,4,5,6,7,8],9.0,16.6,0,.56,1.35);a,b=B(1.),B(3.2);f.I=dict(night=.86,aur=1.,village=1.,L1=on(t,a),L2=on(t,b));f.aur=mix(.35,.55,t/B(5));f.view=lerpk([(0,(-.36,-.28,.56)),(B(5),(-.06,.0,.82))],t);f.lean=(mix(-.1,.08,t/B(5)),0);f.focus=1/13.;f.spr=sparks(sc.lamps['L1']['p'],t,a)+sparks(sc.lamps['L2']['p'],t,b)
def round_fire(sc,g,walk,t0=0.,R=(3.7,2.75)):
    c=sc.lamps[g]['p'];n=10;S=ring(c,n,R);me=2;W=[];o=[0]+[1,2,3,4,5,6,7,8,9];ids=[6,5,None,7,4,3,0,2,1,8]
    for k,(x,y) in enumerate(S):
        d=walk*(1+.12*((k*3)%4));vx,vy=x-c[0],y-c[1]-1.;q=math.hypot(vx,vy);p=[(x+vx/q*d*.55-.4*d*.3,y+vy/q*d*.8-.02),(x,y)];Lh=math.hypot(p[1][0]-p[0][0],p[1][1]-p[0][1]);kw=dict(look=[(t0+Lh/1.05+.7 if walk else -99,(c[0],c[1]))]);i=ids[k];W.append(Walk(p,0,Lh,t0+.12*k if walk else -99,1.05,**kw) if i is None else Walk(p,0,Lh,t0+.12*k if walk else -99,1.05,COL[i],SIZ[i],1,seed=i+1,frost=.3,**kw))
    return W
@shot('D',68,71)
def s17(f,sc,t,T):
    q=sc.lamps['fire']['p'];f.people=round_fire(sc,'fire',2.4,.2);k=on(t,.02,1.);f.I=dict(night=.72,aur=2.2,village=1.4,L1=1.,L2=1.,fire=k);f.aur=mix(.7,1.25,ss(0,3,t));f.view=lerpk([(0,(.08,-.12,.66)),(1.2,(.08,-.08,.68)),(B(3),(.02,.24,1.))],t);f.lean=(mix(-.05,.06,t/B(3)),0);f.focus=1/18.;f.spr=flames(sc,'fire',min(k,1.7),T,1.55*min(1,.4+k*.6),1.25)+embers(q,T,30,5,.45,6.)+sparks(q,t,.02,170,2.6,8,4.6);f.lampk=dict(fire=1.)
@shot('G',71,76,1.0)
def s18(f,sc,t,T):
    q=sc.lamps['fire']['p'];c=(q[0],q[1]);f.people=[]
    Z=[(-1.12,6.35,None,(-2.3,5.0)),(-.56,5.85,1,(-.7,4.3)),(-2.35,6.15,4,(-1.2,4.9)),(-1.86,7.0,3,(-1.5,5.0)),(1.02,6.5,6,(.2,4.4)),(1.55,6.0,7,(.7,4.6)),(2.35,6.75,0,(.8,4.6)),(.42,7.5,8,(.1,4.)),(-2.08,3.9,2,(-.5,4.7)),(2.12,4.05,5,(.5,4.8))]
    for x,y,i,L in Z:kw=dict(look=[(-99,L)]);ab=[(x,y+.01),(x,y)];f.people.append(Walk(ab,0,.01,-99,1.,**kw) if i is None else Walk(ab,0,.01,-99,1.,COL[i],SIZ[i],1,seed=i+1,frost=.35,**kw))
    f.fog=.0009;f.I=dict(night=.62,aur=1.4,fire=.62,lamps=.8);f.view=lerpk([(0,(.0,-.03,.96)),(B(5),(.0,-.02,.85))],t);f.lean=(mix(-.05,.05,t/B(5)),0);f.focus=1/6.4;f.snow=900;f.spr=flames(sc,'fire',1.,T,1.05,1.1)+embers(q,T,16,6,.4,3.2);f.folk=.05;f.hero=.16;f.ex=auto_ex(sc,f.I,.60)
    f.text=[words([('It was the longest night of the year,','cg500i',54,.012),('and nobody spent it alone.','cg500i',54,.012)],.13,fadeio(t,4.2,15.6))]
@shot('D',76,82,1.6)
def s19(f,sc,t,T):
    f.people=round_fire(sc,'fire',0);d=ss(1.0,B(4.6),t);nl=1-ss(0,.75,d);q=sc.lamps['fire']['p'];f.I=dict(night=.72*nl,aur=1.6*nl,village=mix(1.3,.35,d),L1=mix(1,.42,d),L2=mix(1,.42,d),fire=mix(1,.55,d),dawn=ss(.08,1,d))
    f.aur=.9*(1-ss(0,.6,d));s=np.array(sc.sun)+np.array([0,0,-.115*(1-ss(.2,1,d))]);s/=np.linalg.norm(s);u=ss(.05,.95,d);f.zen=np.array(SKYN['zen'])*(1-u)+np.array([.026,.052,.125])*u;f.hor=np.array(SKYN['hor'])*(1-u)+np.array([.150,.096,.092])*u;f.glow=(tuple(s),(.36,.145,.045),u,ss(.35,.75,d));f.cloud=u*.9;f.cc=(.40,.185,.125,.24,.155,.165);f.star=nl;f.haze=np.array([.011,.021,.042])*(1-u)+np.array([.085,.060,.062])*u;f.hazesun=np.array([.26,.112,.036])*u;f.hazea=mix(.55,.93,u)
    e0=auto_ex(sc,{k:v for k,v in f.I.items() if k!='dawn'},1.);f.ex=mix(e0,4.1,ss(0,1,d));f.view=lerpk([(0,(-.02,.0,.86)),(B(6),(-.10,.06,.82))],t);f.lean=(mix(-.08,.08,t/B(6)),0);f.focus=1/18.;f.spr=flames(sc,'fire',mix(1,.75,d),T,mix(1.5,1.15,d),1.25)+embers(q,T,20,5,.45,5.);f.snow=round(1100*(1-.7*d));f.snowamb=(.012+.2*d,.019+.14*d,.034+.12*d)
    f.text=[words(L1('And the sun came back.'),.955,fadeio(t,B(3.4),B(5.8)))]
@shot('E',82,87,1.0)
def s20(f,sc,t,T):
    c=t/(2*BEAT);n=min(int(c),9);u=c-n if c<10 else .999;u=(u+.08)%1 if False else u
    dl=.30+.006*n;d=ss(.28,.40,u)*(1-ss(.62,.74,u));s=ss(.58,.68,u)*(1-ss(.72,.82,u));m=ss(.22,.32,u)*(1-ss(.36,.46,u));nt=1-ss(.20,.34,u)*(1-ss(.70,.86,u))
    f.I=dict(day=np.array([1.,.94-.25*m,.88-.45*m])*.62*max(d,m*.6),blue=.34*max(d,s*.7,m*.6),sun=np.array([1.,.62,.32])*.62*s,night=.60*nt,aur=.7*nt,w1=nt,w2=nt,w3=nt,w4=nt,tree=.28*nt,lamps=.8*nt,fire=.5*nt)
    dy=max(d,0);w=max(s,m);f.zen=np.array(SKYN['zen'])*nt+np.array([.13,.26,.60])*dy*.8+np.array([.07,.10,.22])*w;f.hor=np.array(SKYN['hor'])*nt+np.array([.42,.52,.70])*dy*.8+np.array([.75,.34,.18])*w*.7;f.star=nt;f.aur=.35*nt;az=math.radians(-20);e=math.radians(4+8*(1-ss(.58,.78,u)));f.glow=((math.sin(az)*math.cos(e),math.cos(az)*math.cos(e),math.sin(e)),(1.2,.5,.16),.8*s,ss(.2,.6,s));f.cloud=.8*(1-nt);f.cc=(.9*w+.5*dy,.42*w+.52*dy,.3*w+.6*dy,.5*w+.4*dy,.35*w+.45*dy,.4*w+.55*dy);f.haze=np.array([.011,.021,.042])*nt+np.array([.20,.25,.34])*dy*.8+np.array([.24,.14,.12])*w*.8;f.ex=1/(nt/7.0+dy/1.75+w*.32+1e-3) if False else mix(mix(2.6,1.9,dy),6.8,nt)
    f.view=lerpk([(0,(.10,-.06,.86)),(B(5),(-.02,.02,.99))],t);f.lean=(mix(.7,-.7,t/B(5)),0);f.focus=1/130.;f.snow=0;f.spr=smoke(SMK(sc),T*2.2,.6,.035*nt+.30*dy+.2*w,8,1.15,.05,8.,10.,.26,(1.,1.,1.05));a=ss(.0,.10,u)*(1-ss(.90,1.,u)) if n<9 else ss(0,.1,u)*(1-ss(.8,1,u));a=.35+.65*a
    f.text=[words([(f'December {22+n}','cg500',72,.03)],.86,a*ss(0,.5,t)*(1-ss(B(4.7),B(5),t))),words([('a little more light every day','cg500i',46,.012)],.92,fadeio(t,2.2,B(4.9)))]
@shot('H',87,91,1.2)
def s21(f,sc,t,T):
    f.people=crowd((-1.2,24.),-2.2,3.4);f.I=dict(night=.72,aur=1.,house=1.,chapel=1.,lamps=1.,tree=.72);f.aur=.12;f.star=1.1;f.view=lerpk([(0,(-.02,-.22,1.)),(B(4),(-.04,-.38,.80))],t);f.lean=(mix(.07,-.07,t/B(4)),0);f.focus=1/16.;f.ex=auto_ex(sc,f.I,.92);f.snow=1700;f.spr=smoke([[13.3,16.4,7.15,'h'],[-12.5,21.8,7.15,'h']],T,1.)
    f.text=[words([('December 31','cg500',84,.03),('almost midnight','cg500i',50,.012)],.15,fadeio(t,1.6,11.4),cx=.17)]
@shot('H',91,93)
def s22(f,sc,t,T):
    f.people=crowd((8.,28.));f.I=dict(night=.72,aur=1.,house=1.,chapel=1.2,lamps=1.,tree=.72);f.aur=.12;f.star=1.1;f.view=lerpk([(0,(.36,.02,.50)),(B(2),(.32,.06,.56))],t);f.lean=(mix(-.05,.05,t/B(2)),0);f.focus=1/20.;f.ex=auto_ex(sc,f.I,.92);f.snow=1700;f.text=[]
    for i,c in enumerate('321'):
        a=t-B(1,1+i)
        if 0<=a<BEAT:f.text.append(words([(c,'cg600',300,0)],.42,ss(0,.08,a)*(1-ss(.62,.90,a))))
def fwscene(f,sc,T,n,k,sky=1.,px=1.):
    S,Q,c=salvo(sc,T,show(n),px);f.streak=S;f.spr=f.spr+Q;f.I['fw']=np.minimum(c,2.4)*k;m=np.minimum(c,2.2);f.zen=np.array(f.zen)+m*.0045*sky;f.hor=np.array(f.hor)+m*.011*sky;f.haze=np.array(f.haze)+m*.010;f.snowamb=np.array(f.snowamb)+m*.05;return c
@shot('H',93,100)
def s23(f,sc,t,T):
    f.people=crowd((-1.2,40.));f.I=dict(night=.60,aur=1.,house=1.,chapel=1.,lamps=1.,tree=.66);f.star=.9;f.view=lerpk([(0,(.0,-.14,.96)),(1.6,(.0,-.04,.98)),(7.5,(.0,.22,1.)),(B(6),(.0,.25,1.)),(B(7),(.0,-.02,1.))],t);f.lean=(mix(-.06,.06,t/B(7)),0);f.focus=1/16.;f.snow=700;fwscene(f,sc,T,'H',.115);f.ex=auto_ex(sc,{k:v for k,v in f.I.items() if k!='fw'},.86)
@shot('E',100,105,.7)
def s24(f,sc,t,T):
    f.I=dict(night=.46,aur=.8,w1=1.,w2=1.,w3=1.,w4=1.,tree=.28,lamps=.8,fire=.5);f.star=.8;f.view=lerpk([(0,(-.05,.25,.98)),(B(5),(.05,.22,.90))],t);f.lean=(mix(-.8,.8,t/B(5)),0);f.focus=1/130.;f.snow=300;f.snowscale=4.;f.snowfocus=60;f.spr=smoke(SMK(sc),T,.8,.04,8,1.15,.030,7.,10.,.24);fwscene(f,sc,T,'E',.038,.40);b=sc.J['beacon'];f.spr.append([*b,3.4,.5,.22,.06,0,0,1,0,0]);f.ex=auto_ex(sc,{k:v for k,v in f.I.items() if k!='fw'},.90);f.text=[words([('Happy New Year','cg600',120,.03)],.93,fadeio(t,3.2,B(4.4)))]
@shot('G',105,109)
def s25(f,sc,t,T):
    s18(f,sc,t+30,T);c=glowcol(T)*(1-.5*ss(B(2),B(4),t));f.I=dict(night=.46,aur=1.,fire=.46,lamps=.8,fw=np.minimum(c,2.2)*.15);f.text=[];f.view=lerpk([(0,(.16,.02,.60)),(B(4),(-.12,.03,.66))],t);f.lean=(mix(.07,-.07,t/B(4)),0);f.ex=auto_ex(sc,{k:v for k,v in f.I.items() if k!='fw'},.62);f.snowamb=np.array(f.snowamb)+c*.05
@shot('F',109,113,1.6)
def s26(f,sc,t,T):
    l=sc.lamps['L1']['p'];c=glowcol(T-2)*.5*(1-ss(0,B(2),t));f.I=dict(night=np.array([.6,.6,.6])+c*.10,aur=1.+c*3,L1=.62,cabin=.9,lamps=.8);f.star=0;f.ex=4.7;f.view=lerpk([(0,(-.02,.06,.72)),(B(4),(-.10,.02,.98))],t);f.lean=(mix(.016,-.016,t/B(4)),0);f.focus=1/2.19;f.snow=1500;f.snowfocus=2.2;f.snowscale=.45;h=.052*(1+.10*math.sin(T*9)+.07*math.sin(T*23));f.spr=[[l[0]+.003*math.sin(T*7),l[1]-.02,l[2]+h*.55-.012,h,2.2,2.2,2.2,0,4,.42,.05*math.sin(T*5),0],[*l,.55,.13,.06,.019,0,0,1,0,0]];f.text=[words(L1('Leave a light on for somebody.'),.90,fadeio(t,2.4,B(3.7)))]
@shot('E',113,118,2.0)
def s27(f,sc,t,T):
    u=ss(0,B(3.4),t);f.I=dict(day=np.array([1.,mix(.55,.80,u),mix(.28,.50,u)])*mix(.03,1.06,u),blue=np.array([.62,.82,1.])*mix(.22,.42,u),night=.35*(1-u),w1=.9*(1-u)+.3,w2=.9*(1-u)+.3,w3=.9*(1-u)+.3,w4=.5,tree=.2,lamps=.6*(1-u)+.15,fire=.3)
    f.zen=np.array([.022,.045,.12])*(1-u)+np.array([.07,.19,.46])*u;f.hor=np.array([.20,.12,.13])*(1-u)+np.array([.72,.44,.27])*u;f.cloud=.9;f.cc=(*(np.array([.70,.34,.24])*mix(.5,1.1,u)),*(np.array([.34,.24,.30])*mix(.5,1.1,u)));f.star=.5*(1-u);f.haze=np.array([.09,.075,.09])*(1-u)+np.array([.20,.175,.21])*u;f.glow=((-.8,.6,.15),(.8,.42,.2),.4*u,0);f.ex=mix(4.0,1.86,u);f.view=lerpk([(0,(-.10,-.20,.70)),(B(5),(-.02,.23,.98))],t);f.lean=(mix(.8,-.8,t/B(5)),0);f.focus=1/130.;f.snow=300;f.snowscale=4.;f.snowfocus=60;f.snowamb=(.10,.09,.10);f.spr=smoke(SMK(sc),T,.75,mix(.08,.26,u),9,1.15,.030,7.,10.,.30,(1.05,.95,.95))
    P_=[tuple(p) for p in sc.J['path'][3::-1]];f.people=[Walk(P_,2,40,0,1.0),folk(1,P_,.9,38.9,0,1.0,None,.5)];f.hero=.3
    f.text=[words([('For the winter solstice and the new year','cg500i',56,.012),('2026  –  2027','cg500',62,.06)],.40,fadeio(t,2.6,10.4)),words([('Noise Productions','cg500',58,.05)],.44,fadeio(t,10.8,17.2,1.,1.2))];f.fade=(1-ss(B(4.55),B(5)-.15,t),)*3
# ═════ running it
def frame(i,T):
    """the picture at film time T, seen by shot i"""
    s=SH[i];t=T-s['a'];f=Frame(s['n'],T);sc=scene(s['n']);f.ex=None;f.extra=[];s['f'](f,sc,t,T)
    if f.ex is None:f.ex=auto_ex(sc,f.I)
    f.lights=[l for l in f.extra][:6] if f.extra else f.lights;f.shot_t=t
    for m in f.people:m.shift=0
    return f,sc,s,t
def draw(i,T):
    f,sc,s,t=frame(i,T)
    # footprints only ever add up, so remember what is already pressed
    if f.people:
        if 'buf' not in s['foot']:s['foot']['buf']=np.zeros((sc.H,sc.W,3),np.float32);s['foot']['done']={}
        new=[]
        for k,m in enumerate(f.people):
            q=m.prints(t);dn=s['foot']['done'].setdefault(k,set())
            if f.p=='B':P_=sc.J['path']
            for p in q:
                if p[0] not in dn:
                    dn.add(p[0])
                    if f.p=='B' and 11.6<np.hypot(p[1]+5.4,p[2]-9.4)+8.9<18.6 and p[2]>11.9 and p[2]<16.2:continue
                    new.append([p[1],p[2],sc.gz(p[1],p[2]),p[3],p[4]])
        if new and f.p!='E':a=f32(new);C.footprint(sc.h,P(s['foot']['buf']),P(a),len(a))
        sc.foot=s['foot']['buf']
    else:sc.foot=None
    pp=f.people;f.people=[Shifted(m,s['a']) for m in pp];return paint(f)
class Shifted:
    """people live on the shot's clock, everything else on the film's"""
    def __init__(s,m,a):s.m=m;s.a=a;s.k=m.k;s.kind=m.kind;s.c=m.c;s.seed=m.seed;s.fr=m.fr
    def state(s,T):return s.m.state(T-s.a)
def picture(i,T):
    s=SH[i];u=draw(i,T)
    if s['x']>0 and T-s['a']<s['x'] and i>0:
        a=ss(0,s['x'],T-s['a']);u=u.copy();v=draw(i-1,T);u=cv2.addWeighted(u,a,v,1-a,0)
    return u
class Stub(Scene):
    """just the measurements of a place, no pictures"""
    def __init__(s,n):
        J=s.J=json.load(open(READY+f'/{n}.json'));s.n=n;s.W,s.H=J['W'],J['H'];s.G=[g for g in J['groups'] if g!='garl'];M=np.array(J['M']);s.cam=f32(M[:3,3]);s.R=f32(M[:3,:3].T.copy());s.th=math.tan(math.radians(J['fov'])/2);s.tw=s.th*s.W/s.H;h=J['hg'];s.hz=np.load(READY+f'/{n}_grid.npz')['hz'];s.hg=h;s.grid={g:np.ones((h['n'],h['n']),np.float32) for g in s.G};s.gc={g:[1,1,1] for g in s.G};s.moon=J['moon'];s.sun=J.get('sun');s.lamps={}
        for l in J['lamps']:s.lamps.setdefault(l['g'],l)
        s.lp=1.;s.pow={k:1. for k in s.lamps};s.foot=None
def events():
    global scene
    ST={};scene=lambda n:ST.setdefault(n,Stub(n))
    ig=[(B(18),0),(B(23),0),(B(31),0),(B(35),0),(B(39.75),0),(B(42),1),(B(46.75),0),(B(51),0),(B(53),0),(B(64),0),(B(66.2),0),(B(68),1)]
    EV['ignite']=[[t,b,k] for k,(t,b) in enumerate(ig)];EV['wind']=[[0,B(16.5),.10],[B(16),B(20),.05],[B(20),B(46),.045],[B(46),B(59),.03],[B(59),B(71),.07],[B(76),B(87),.05],[B(87),B(93),.035],[B(109),B(118),.045]];EV['fire']=[[B(42),B(46)+.6,.20],[B(68),B(71)+.5,.22],[B(71)-.3,B(76)+1,.30],[B(76),B(82),.14],[B(105),B(109)+1,.22]];EV['owl']=[B(9.3),B(14.4),B(34.4)];EV['birds']=[B(79.3),B(80.1),B(81.),B(114.4),B(115.2),B(115.9),B(116.6)];EV['cheer']=[[B(93)+.1,B(95),.10],[B(96)+.1,B(98),.06]]
    for i,s in enumerate(SH):
        if s['n'] in 'E':continue
        f,sc,_,_=frame(i,s['a']+.01);
        for k,m in enumerate(f.people[:4]):
            last=None
            for t in np.arange(0,s['b']-s['a'],1/60):
                p,h,ph,bl,v=m.state(t);q=(math.floor(ph-.24),math.floor(ph-.74))
                if last and q!=last and v>.25:x,y,z=sc.pic(p[0],p[1],sc.gz(*p));EV['steps'].append([float(s['a']+t),float((.5 if k else 1.)*min(1,7/max(z,4))),float(np.clip(x*.7,-.8,.8))])
                last=q
    for n,a,b in(('H',B(93)-.01,B(100)),('E',B(100),B(105))):
        for q in show(n):
            if a<=q.t<b:EV['booms'].append([float(q.t),float(q.dist)*.8,float(min(q.R/50,1.5)*(1.6 if q.k=='text' else 1)*(1 if n=='H' else .8)),int(q.k=='crackle'),float(q.t-q.lift) if n=='H' and q.k in('willow','text','palm') else 0])
    json.dump(EV,open(BUILD+'/events.json','w'));print('events',{k:len(v) if isinstance(v,list) else v for k,v in EV.items()})
_shot=picture
def picture(T):
    """what the film looks like at second T"""
    return _shot([k for k,s in enumerate(SH) if s['a']<=T+1e-6][-1],T)
class F:SH=SH;FPS=FPS;TOTAL=TOTAL;events=staticmethod(events);picture=staticmethod(picture)
