"""fireworks: 27 kinds, the smoke they leave, the light they throw, and the ice that gives them back"""
import engine as En
from light import *
from paths import BUILD
from elk import Body
Y=ct.CDLL(BUILD+'/sky.so');X=ct.CDLL(BUILD+'/fw.so');NP=34
En.GAIN.update(fwl=1.,fwc=1.,fwr=1.,fire=.46,village=1.,tree=.5)
COLR=dict(gold=(1.,.50,.13),amber=(1.,.38,.075),red=(1.,.055,.035),orange=(1.,.23,.03),lime=(.50,1.,.10),green=(.07,1.,.20),teal=(.04,.78,.85),blue=(.10,.24,1.),violet=(.52,.12,1.),rose=(1.,.13,.34),white=(1.,.86,.68),silver=(.86,.90,1.),ice=(.45,.74,1.))
# kind: stars, drag, fall, life, trail seconds, trail pieces, width, bright, fade, strobe from, strobe, glitter, white, radius, light time
K=dict(peony=(250,2.7,5.,1.75,.10,3,1.35,2.3,1.1,.55,.8,0,.45,40,1.7),chrys=(190,2.3,5.,2.2,.46,9,1.2,2.1,1.1,.6,.7,.25,.40,44,1.4),willow=(130,1.5,8.,3.9,2.0,24,1.25,1.9,1.0,.8,.5,.55,.5,48,.8),kamuro=(180,1.35,6.5,4.8,2.3,28,1.15,1.9,.95,.7,.6,.85,.5,50,.62),crown=(260,1.15,5.6,7.0,3.2,36,1.15,1.9,.95,.7,.6,.85,.5,50,.42),
 ring=(66,2.8,5.,1.7,.12,3,1.5,2.5,1.,.6,.8,0,.40,38,1.9),palm=(15,1.5,9.,2.9,.95,17,2.6,2.6,1.,1.,0,.75,.5,46,1.),pip=(90,3.6,4.,1.15,.10,3,1.25,2.5,1.1,.7,.6,0,.7,26,2.4),salute=(70,5.,4.,.55,.05,2,1.2,3.2,1.6,.2,.9,0,.95,30,7.),strobe=(90,2.4,3.,3.2,.03,1,1.6,2.6,.7,.12,1.,0,.9,40,1.),crackle=(150,2.6,5.,2.6,.10,3,1.1,1.8,.9,.28,1.,0,.7,38,1.1),
 spider=(70,4.2,2.,1.7,.55,10,1.3,2.6,1.2,.8,.5,0,.7,50,1.5),crossette=(16,2.2,5.,.72,.22,6,2.2,2.8,.5,1.,0,.3,.6,44,2.),heart=(110,3.1,6.,3.2,.09,3,1.6,2.5,.8,.7,.8,0,.5,44,1.),sun=(150,3.1,6.,3.4,.09,3,1.6,2.5,.8,.7,.8,0,.5,48,1.),snow=(0,3.1,3.2,3.4,.07,2,1.35,2.2,.9,.45,.8,0,.6,34,1.2),text=(0,4.2,9.,1.,.05,2,1.5,2.5,.6,.93,.5,0,.5,50,1.),glimmer=(420,60.,2.4,3.0,.02,1,1.15,3.0,.6,.0,1.,0,.7,50,.9),
 comet=(1,1.25,8.,1.35,.50,14,1.9,2.6,.9,1.,0,.7,.7,22,3.),mine=(30,1.9,9.,1.25,.26,6,1.2,2.1,1.,.6,.6,.3,.7,24,3.),fan=(9,1.35,9.,1.6,.50,13,1.9,2.4,.9,1.,0,.7,.6,30,2.2),spray=(16,1.6,9.,1.3,.34,8,1.2,2.1,1.,.7,.5,.5,.7,26,3.),fount=(120,1.9,9.,.95,.16,4,1.0,1.6,.8,1.,0,.4,.6,15,1.))
K['saturn']=K['peony']
def pattern(kind,r,txt=None):
    if kind=='heart':t=np.linspace(0,TAU,r,endpoint=False);x=16*np.sin(t)**3;y=13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t);L=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))];u=np.linspace(0,L[-1],r);return np.c_[np.interp(u,L,x),np.interp(u,L,y)+2]/17.
    if kind=='snow':
        P=[]
        for a in range(6):
            c,s=math.cos(a*TAU/6+TAU/4),math.sin(a*TAU/6+TAU/4);R=lambda x,y:(x*c-y*s,x*s+y*c)
            for q in np.linspace(.14,1,11):P.append(R(q,0))
            for b,l in((.42,.26),(.68,.22)):
                for sg in(-1,1):
                    for q in np.linspace(.3,1,4):P.append(R(b+l*q*math.cos(1.05),sg*l*q*math.sin(1.05)))
        return np.array(P)
    if kind=='sun':
        P=[(math.cos(a)*.46,math.sin(a)*.46-.10) for a in np.linspace(0,math.pi,36)]+[(x,-.14) for x in np.linspace(-.95,.95,44)]
        for k in range(7):a=math.pi*(k+.5)/7;P+=[(math.cos(a)*q,math.sin(a)*q-.10) for q in np.linspace(.62,.96,7)]
        P+=[(x,-.34+.035*math.sin(x*16)) for x in np.linspace(-.55,.55,24)];return np.array(P)
    big=len(txt)>2;im=Image.new('L',(900,600),0);d=ImageDraw.Draw(im);sz=350 if big else 620;sz=min(sz,int(sz*850/max(font('cg600',sz).getlength(txt),1)))      # long words get smaller instead of losing their ends
    try:d.text((450,300),txt,font=font('cg600',sz),fill=255,anchor='mm',features=['lnum'])
    except Exception:d.text((450,300),txt,font=font('cg600',sz),fill=255,anchor='mm')
    a=cv2.dilate((np.asarray(im)>120).astype(np.uint8),np.ones((3,3) if big else (9,9),np.uint8));P=[];st=8.6 if big else 13.5;ed=cv2.erode(a,np.ones((3,3),np.uint8),iterations=2 if big else 3)
    for c in cv2.findContours(ed,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0]:
        c=c[:,0].astype(float);c=np.r_[c,c[:1]];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
        if L[-1]<20:continue
        for u in np.linspace(0,L[-1],max(int(L[-1]/st),3),endpoint=False):P.append([np.interp(u,L,c[:,0]),np.interp(u,L,c[:,1])])
    ys,xs=np.where(cv2.erode(ed,np.ones((3,3),np.uint8),iterations=3));g=np.random.default_rng(3)
    n=len(P);Q=np.empty((max(n,900)+1,2));Q[:n]=np.array(P).reshape(-1,2)      # one growing table: the same dots as before, much sooner
    for i in g.permutation(len(ys)):
        p=(float(xs[i]),float(ys[i]))
        if n==0 or np.hypot(Q[:n,0]-p[0],Q[:n,1]-p[1]).min()>st*1.02:Q[n]=p;n+=1
        if n>=900:break
    P=Q[:n];return np.c_[(P[:,0]-450)/450,-(P[:,1]-300)/450]
_PT={}
class Shell:
    __slots__=('p','a','b','light','pos','dur','big','lt','t0','kind','R','side')
class Show:
    """all the fireworks as they look from one place"""
    AIM=dict(K=dict(az=(0,27.),el=(8.,21.),d=230.,R=1.,occ=18.,rk=1.),H=dict(az=(3.,25.),el=(25.,14.),d=240.,R=.92,occ=0,rk=2.2),E=dict(az=(0,23.),el=(5.5,9.),d=430.,R=1.25,occ=0,rk=3.2))
    def __init__(s,sc,n,cues):
        A=s.AIM[n];s.n=n;s.stars=[];s.S=[];s.nst=0;f=-sc.R[2];h0=math.atan2(f[0],f[1]);cam=np.array(sc.cam,float);pxk=dict(K=1.,H=1.,E=.85)[n];s.zice=0. if n=='K' else None;racks=sc.J.get('racks') if n=='K' else None
        for ci,q in enumerate(cues):
            g=np.random.default_rng(1000+ci);kd=q['kind']
            if q['w']=='sky':
                h=h0+math.radians(A['az'][0]+q['u']*A['az'][1]);e=math.radians(A['el'][0]+q['v']*A['el'][1]);F=np.array([math.sin(h)*math.cos(e),math.cos(h)*math.cos(e),math.sin(e)]);dd=A['d']*(1+.10*(g.random()-.5));c=cam+dd*F;occ=A['occ'];rt=np.array([F[1],-F[0],0.]);rt/=np.linalg.norm(rt);up=np.cross(rt,F);sc_=A['R']*q['r'];lift=q.get('lift',1.0)
                if lift>0:s.rise(c,dd,lift,q,g,occ,pxk,kd)
                if kd=='none':continue
            else:
                if racks:c=np.array(racks[q['i']],float)
                else:
                    d=dict(H=95.,E=190.)[n];h=h0+math.radians(A['az'][0]+(q['i']-4)/4*A['az'][1]*1.05);e=math.radians(dict(H=5.,E=-3.)[n]);c=cam+d*np.array([math.sin(h)*math.cos(e),math.cos(h)*math.cos(e),math.sin(e)])
                rt=np.array([math.cos(h0),-math.sin(h0),0.]);up=np.array([0,0,1.]);F=np.cross(up,rt);occ=0.;sc_=q['r']*A['rk']**.75
            s.add(q,kd,c,sc_,rt,up,F,g,occ,pxk,n)
        s.stars=f32(np.concatenate(s.stars) if s.stars else np.zeros((0,10)));s.P=f32(np.array([x.p for x in s.S]));s.a=np.array([x.a for x in s.S]);s.b=np.array([x.b for x in s.S])
    def star(s,d,sp,o=None,dl=None,g=None):
        n=len(d);a=np.zeros((n,10));a[:,:3]=d;a[:,3]=sp;a[:,4:7]=0 if o is None else o;a[:,7]=0 if dl is None else dl;a[:,8:10]=g.random((n,2));i=s.nst;s.stars.append(a);s.nst+=n;return i,n
    def push(s,kd,c,R,t,st,c0,c1,g,occ,px,**k):
        n,kk,G,life,tau,ns,w,Br,pf,so,sa,gl,wh,R0,lt=K[kd];z=dict(k=kk,G=G,life=life,tau=tau,ns=ns,w=w,B=Br,pf=pf,so=so,sa=sa,gl=gl,wh=wh,hold=0.,tc=9.,loop=0.,cool=1. if kd in('willow','kamuro','crown','palm','comet','fan') else .4,refl=1.,wind=1.);z.update(k)
        x=Shell();x.p=[*c,R,z['k'],z['G'],z['hold'],0.,z['life'],z['tau'],z['ns'],z['w']*px,z['B'],*c0,*c1,z['tc'],z['pf'],z['so'],z['sa'],z['gl'],z['wh'],occ,z['refl'],z['loop'],st[0],st[1],float(g.integers(1,9000)),z['wind'],z['cool'],0.];x.a=t;x.b=t+(z['loop'] or 0)+z['life']*1.15+z['tau']*.7+(z.get('dl') or 0);x.kind=kd;x.R=R;x.pos=np.array(c);x.lt=lt;x.light=(np.array(c0)*.82+.18)*(1. if lt else 0);x.side=0;x.big=0;s.S.append(x);return x
    def rise(s,c,dd,lift,q,g,occ,px,kd):
        foot=c-np.array([dd*.07*(g.random()-.5),0,c[2]-2.]);d=c-foot;L=np.linalg.norm(d);st=s.star([d/L],[1.],g=g);lo=kd=='none';x=s.push('comet',foot,L/.918,q['t']-lift,st,COLR['amber'] if not lo else COLR['white'],COLR['amber'],g,occ,px,k=2.5/lift,G=0.,life=lift*1.02,tau=.26 if not lo else .6,ns=9 if not lo else 16,w=1.1 if not lo else 1.8,B=1.0 if not lo else 2.6,pf=.55,gl=.7,wind=0.,refl=.8);x.b=q['t']+.12;x.lt=0
    def add(s,q,kd,c,sc_,rt,up,F,g,occ,px,n):
        n0,kk,G,life,tau,ns,w,Br,pf,so,sa,gl,wh,R0,lt=K[kd];R=R0*sc_;c0=COLR[q['c']];c1=COLR[q['c2']];t=q['t'];u=q.get('u',(q.get('i',4)-4)/4.)
        def ball(m,sq=1.):
            i=np.arange(m)+.5;ph=np.arccos(1-2*i/m);th=np.pi*(1+5**.5)*i+g.random()*6;v=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]+g.normal(size=(m,3))*.045;return v/np.linalg.norm(v,axis=1)[:,None]
        def done(x):x.side=u;x.big=sc_;return x
        if kd in('peony','chrys','willow','kamuro','crown','pip','salute','strobe','crackle','spider'):
            m=int(n0*(.8+.2*min(sc_,1.6)));st=s.star(ball(m),.90+.13*g.random(m) if kd not in('strobe','salute') else .3+.75*g.random(m)**.5,g=g);x=done(s.push(kd,c,R,t,st,c0,c1,g,occ,px,tc=.75 if q['c2']!=q['c'] else 9.));x.lt=lt
            if kd=='peony' and sc_>.8:m=60;st=s.star(ball(m),.42+.06*g.random(m),g=g);s.push(kd,c,R,t,st,c1 if c1!=c0 else COLR['white'],c1,g,occ,px,life=life*.8).lt=0
            if kd=='crackle':x.p[13:16]=COLR['gold'];x.p[16:19]=COLR['white'];x.p[19]=.7
        elif kd in('ring','saturn'):
            a=np.linspace(0,TAU,66,endpoint=False);tl=g.random()*.9+.25;ro=(g.random()-.5)*1.4;p=np.cos(a);z=np.sin(a)*math.sin(tl);y=np.sin(a)*math.cos(tl);X_=p*math.cos(ro)-z*math.sin(ro);Z=p*math.sin(ro)+z*math.cos(ro);v=X_[:,None]*rt+Z[:,None]*up+y[:,None]*F;st=s.star(v,1.18+.02*g.random(66) if kd=='saturn' else .98+.02*g.random(66),g=g);R=38*sc_;x=done(s.push('ring',c,R,t,st,c1 if kd=='saturn' else c0,c1,g,occ,px))
            if kd=='saturn':x.lt=0;st=s.star(ball(170),.72+.08*g.random(170),g=g);done(s.push('peony',c,R,t,st,c0,c0,g,occ,px))
        elif kd in('heart','sun','snow','text'):
            P_=_PT.setdefault((kd,q.get('txt')),pattern(kd,n0,q.get('txt')));v=P_[:,:1]*rt+P_[:,1:]*up+g.normal(size=(len(P_),3))*.004;L=np.linalg.norm(v,axis=1);ho=q.get('hold',1.5);z=dict(hold=ho,life=q.get('life',life))
            if kd=='text':z.update(w=1.7 if len(q['txt'])<3 else 1.45,k=6.5 if ho<1 else 3.6,sa=.7,so=.86 if ho<1 else .60,wind=.2)
            st=s.star(v/L[:,None],L,g=g);x=done(s.push(kd,c,R,t,st,c0,c1,g,occ,px,**z))
            if kd=='text':x.lt=2.4 if ho<1 else .35
        elif kd in('palm','crossette'):
            m=n0;v=ball(m);v[:,2]=v[:,2]*.8+(.25 if kd=='palm' else 0);v/=np.linalg.norm(v,axis=1)[:,None];sp=.75+.3*g.random(m);st=s.star(v,sp,g=g);x=done(s.push(kd,c,R,t,st,c0,c0,g,occ,px))
            if kd=='crossette':
                T=.62;e=1-math.exp(-kk*T);wv=(T-(1-math.exp(-.9*T))/.9)*G/.9;o=v*(sp*R*e)[:,None]-np.array([0,0,wv]);D=[];O=[]
                for i in range(m):
                    a=np.cross(v[i],[.3,.5,.8]);a/=np.linalg.norm(a);b=np.cross(v[i],a)
                    for sg,ax in((1,a),(-1,a),(1,b),(-1,b)):D.append(ax*sg);O.append(o[i])
                st=s.star(np.array(D),.9+.1*g.random(len(D)),np.array(O),g=g);x=done(s.push('chrys',c,20*sc_,t+T,st,c1,c1,g,occ,px,k=3.2,life=1.25,w=1.5,B=2.8,tau=.30,ns=7));x.lt=2.2
        elif kd=='glimmer':
            v=ball(n0);sp=.35+.7*g.random(n0)**.6;v=v*np.array([1,1,.62])-np.array([0,0,.42]);st=s.star(v*0+[0,0,-.02],sp,o=v*(sp*R)[:,None],dl=g.random(n0)*2.2,g=g);x=done(s.push(kd,c,R,t,st,c0,COLR['white'],g,occ,px,k=1.,tc=.6,life=1.6,dl=2.2));x.light=x.light*.8
        elif kd=='comet':
            a=math.radians(q['tilt']+(q['i']-4)*(-1.2 if n=='K' else 0));fat=q.get('fat',0);st=s.star([rt*math.sin(a)+up*math.cos(a)],[1.],g=g);x=done(s.push(kd,c,R/.72,t,st,c0,c0,g,occ,px,**(dict(w=2.7,B=3.2,tau=.62,ns=17,life=1.55) if fat else {})))
            if sc_>.7:m=16 if fat else 8;v=rt*math.sin(a)+up*math.cos(a)+g.normal(size=(m,3))*.05;st=s.star(v,.35+.6*g.random(m),g=g);s.push('mine',c,R/.72,t,st,c0,c0,g,occ,px,k=1.25,w=.9,life=1.0,B=1.6).lt=0
        elif kd in('mine','fan','spray'):
            if kd=='fan':a=np.radians(np.linspace(-46,46,n0));sp=1.-.10*np.abs(np.linspace(-1,1,n0));v=np.sin(a)[:,None]*rt+np.cos(a)[:,None]*up
            else:
                m=n0;a=np.radians(g.normal(size=m)*(13 if kd=='mine' else 9)+q['tilt']);b=np.radians(g.normal(size=m)*13);v=np.sin(a)[:,None]*rt+np.sin(b)[:,None]*F+(np.cos(a)*np.cos(b))[:,None]*up;sp=.45+.6*g.random(m)
            st=s.star(v,sp,g=g);x=done(s.push(kd,c,R/.8,t,st,c0,c1,g,occ,px,tc=.5 if c1!=c0 else 9.))
        elif kd=='fount':
            m=n0;a=np.radians(g.normal(size=m)*7);b=np.radians(g.normal(size=m)*7);v=np.sin(a)[:,None]*rt+np.sin(b)[:,None]*F+(np.cos(a)*np.cos(b))[:,None]*up;st=s.star(v,.50+.5*g.random(m),dl=g.random(m)*life,g=g);x=done(s.push(kd,c,R/.8,t,st,c0,c0,g,occ,px,loop=q['dur']))
    def light(s,T):
        """left, middle, right: the colour the bursts throw on the ground"""
        o=np.zeros((3,3))
        for i in np.where((s.a<=T)&(s.b>T))[0]:
            x=s.S[i]
            if not x.lt:continue
            u=T-x.a;rackk=x.kind in('comet','mine','fan','spray','fount');loop=x.p[27];e=min(u/.045,1)*((1.+1.3*math.exp(-u*9))*math.exp(-x.lt*u) if not loop else ss(0,.3,u)*(1-ss(loop,loop+.8,u))*(.9+.1*math.sin(T*31+i)));w=x.light*e*(x.R/45.)**1.2*(.33 if rackk else 1.);r=min(max(x.side/.65,0),1);l=min(max(-x.side/.65,0),1);o[0]+=w*l;o[1]+=w*(1-r-l);o[2]+=w*r
        return o
    def table(s,T):
        i=np.where((s.a<T)&(s.b>T))[0]
        if not len(i):return None
        p=s.P[i].copy();p[:,7]=T-s.a[i];return np.ascontiguousarray(p)
    def puffs(s,T,L):
        """smoke left behind, lit by whatever is burning now, and the glow round each fire"""
        S=[];G=[];tot=L.sum(0)
        for i in np.where((s.a<=T)&(s.a>T-9.))[0]:
            x=s.S[i]
            if not x.lt or x.kind in('text','snow','comet','fount','glimmer'):continue
            u=T-x.a;rk=x.kind in('mine','fan','spray');g=np.random.default_rng(i)
            if u<8. and (not rk or i%2==0):
                for k in range(1 if rk or x.big<.75 else 3):
                    o=g.normal(size=3)*x.R*(.30 if not rk else .12);z=x.pos+o+np.array([u*2.6,0,-u*.5 if not rk else 5+u*1.2]);r=x.R*(.55+.20*u) if not rk else 5+u*2.4;own=x.light*math.exp(-u*2.6)*.22;a=(.24 if not rk else .15)*min(u/.4,1)*(1-u/8.)**1.3;q=np.array([.0035,.0050,.0085])+np.minimum(tot,9)*.0032+own*.22;S.append([*z,r,*q,a,1,0,g.random()*6+.03*u,g.random()])
        for i in np.where((s.a<=T)&(s.b>T))[0]:
            x=s.S[i]
            if not x.lt:continue
            u=T-x.a;lp=x.p[27];e=math.exp(-x.lt*u*.9)*min(u/.04,1) if not lp else .8*ss(0,.3,u)*(1-ss(lp,lp+.8,u));rk=x.kind in('comet','mine','fan','spray','fount');k=x.light*e
            if x.kind=='text':k=k*.6
            z=x.pos+np.array([0,0,(x.R*.35 if rk else -2.5*u*u*.3)]);G.append([*z,x.R*(1.9 if not rk else 1.1),*(k*(.020 if not rk else .012)),0,0,0,0,0])
            if u<.30 and not rk and x.kind!='text':f=(1-u/.30)**2;G.append([*x.pos,x.R*.5,*((k*.5+.5)*.22*f),0,0,0,0,0])
        return S,G
SHOWS={};NOW=dict(cues=[],elk=None)
def load(cues,elk=None):
    """choose what is in the sky; elk = the second at which the last sparks begin to gather"""
    global HERD,_HF
    NOW.update(cues=cues,elk=elk);SHOWS.clear();HERD=_HF=None
def showof(sc,n):
    if n not in SHOWS:SHOWS[n]=Show(sc,n,NOW['cues'])
    return SHOWS[n]
def icemask(sc):
    if hasattr(sc,'ice'):return sc.ice
    W,H=sc.W,sc.H;y,x=np.mgrid[0:H,0:W].astype(np.float32);px=(x+.5)/W*2-1;py=1-(y+.5)/H*2;z=np.minimum(np.asarray(sc.z),3000.);R=sc.R
    wz=sc.cam[2]+(R[0][2]*px*sc.tw+R[1][2]*py*sc.th-R[2][2])*z;wy=sc.cam[1]+(R[0][1]*px*sc.tw+R[1][1]*py*sc.th-R[2][1])*z
    l=np.asarray(sc.alb[1],np.float32);m=(np.abs(wz)<.10+.0012*z)&(wy>18)&(wy<100);dz=-(R[0][2]*px*sc.tw+R[1][2]*py*sc.th-R[2][2])/np.sqrt((px*sc.tw)**2+(py*sc.th)**2+1);F=.045+.955*(1-np.clip(dz,0,1))**5
    a=m*(1-np.clip((l-.22)/.38,0,1))*np.minimum(F*1.5,.85);sc.ice=cv2.GaussianBlur(a.astype(np.float32),(0,0),.8);return sc.ice
def person2(sc,m,t,I,lampI,lans,seed):
    r=person(sc,m,t,I,lampI,lans,seed)
    if 'fwc' not in sc.grid:return r
    p=m.state(t)[0];n=int(r[25]);DL=[(r[26+6*i:29+6*i].copy(),r[29+6*i:32+6*i].copy()) for i in range(n)]
    for g,az,el in(('fwl',-34,22),('fwc',1,27),('fwr',36,22)):
        if g in I and I[g].sum()>1e-4:E=sc.gE(g,p[0],p[1])*np.asarray(I[g]);r[20:23]+=E;r[17:20]+=E*.30;a,e=math.radians(az),math.radians(el);DL.append((np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)]),E*2.6))
    DL=sorted(DL,key=lambda q:-q[1].sum())[:6];tail=r[26+6*n:26+6*n+24].copy();r[26:86]=0;o=26
    for L,E in DL:r[o:o+3]=L;r[o+3:o+6]=E;o+=6
    r[25]=len(DL);r[o:o+24]=tail;return r
BU={}
def paint(f):
    sc=scene(f.p);t=f.t;cx,cy,zm=f.view;asp=OW/OH;pa=sc.tw/sc.th;hx=zm if asp>pa else zm*asp/pa;hy=hx*pa/asp;lim=lambda c,h:min(max(c,-(1-h-.004)),1-h-.004) if h<.996 else 0.;cx=lim(cx,hx);cy=lim(cy,hy);v=f32([cx,cy,hx,hy,f.lean[0],f.lean[1],f.focus]);K3='fwc' in sc.G
    sh=showof(sc,f.p) if f.p in Show.AIM else None;Ls=sh.light(t) if sh else f.fwL
    if K3 and elk_on(t):Ls=Ls+sky_light(t)
    if getattr(f,'flash',None) is not None:Ls=np.asarray(Ls)+f.flash
    # what the fireworks do to the light
    if K3:
        for g,l in zip(('fwl','fwc','fwr'),Ls):f.I[g]=2.6*(1-np.exp(-l/2.6))*f.fwk
    elif 'fw' in sc.G:f.I['fw']=np.minimum(Ls.sum(0),4.)*f.fwk
    m=4.*(1-np.exp(-Ls.sum(0)/4.));f.zen=np.array(f.zen)+m*.0008*f.skyk;f.hor=np.array(f.hor)+m*.0024*f.skyk;f.haze=np.array(f.haze)+m*.0016*f.skyk;f.snowamb=np.array(f.snowamb)+m*.012
    I={k:np.broadcast_to(np.asarray(q,float),(3,))*En.GAIN.get(k,1) for k,q in f.I.items() if k in sc.G};lampI={}
    keys=[k for k in sc.lamps if k in('L1','L2','L3','fire')][:3] if not K3 else []
    for j,g in enumerate(sc.lamps):
        if g in I and I[g].sum()>0:q=fl(t,j*2.3+ord(sc.n))*f.lampk.get(g,1);I[g]=I[g]*q;lampI[g]=float(I[g].mean())
    lp=np.zeros((4,3),np.float32);li=np.zeros(4,np.float32);mode=np.zeros(len(sc.G),np.int32);inten=np.zeros((len(sc.G),3),np.float32)
    if K3:
        for j,(g,az,el) in enumerate((('fwl',-34,22),('fwc',1,27),('fwr',36,22))):a,e=math.radians(az),math.radians(el);lp[j]=np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)])*300.;li[j]=1e-6 if I[g].sum()>1e-3 else 0
    for i,g in enumerate(sc.G):
        inten[i]=I.get(g,(0,0,0))
        if K3 and g in('fwl','fwc','fwr') and li[('fwl','fwc','fwr').index(g)]>0:mode[i]=1+('fwl','fwc','fwr').index(g)
        elif g in keys:mode[i]=1+keys.index(g)
        elif g in('night','dawn','day','sun'):mode[i]=4
    for j,g in enumerate(keys):
        lp[j]=sc.lamps[g]['p']
        if lampI.get(g,0)>0:li[j]=lampI[g]*min(sc.pow[g],sc.lp*(1.1 if g=='fire' else 1.3))
    lans=[]
    for i,m_ in enumerate(f.people):
        p,h,ph,bl,_=m_.state(t);z=sc.gz(*p);q=lantern_at(p,z,h,ph,bl,m_.k,m_.kind,t,m_.seed);k=sc.lp*(f.hero if m_.kind==0 else f.folk*(.7 if m_.k<.8 else 1))*fl(t,i*3.7+9)*f.walkgain;lans.append([*q,k,k*.50,k*.185])
    vis=f32([l for l in lans if l[3]>0] or np.zeros((0,6)))[:14];rows=[person2(sc,m_,t,I,lampI,lans,i) for i,m_ in enumerate(f.people)];PC=f32([[r[0],r[1],r[2],r[3]] for r in rows] or np.zeros((0,4)))
    x0=max(int(((cx-hx)*.5+.5)*sc.W)-46,0);x1=min(int(((cx+hx)*.5+.5)*sc.W)+46,sc.W);y0=max(int((.5-(cy+hy)*.5)*sc.H)-46,0);y1=min(int((.5-(cy-hy)*.5)*sc.H)+46,sc.H);x0&=~1;y0&=~1
    T0=time.thread_time();g=f.glow;C.sky(sc.h,512,384,F_(t),F_(f.aur),P(f32(f.zen)),P(f32(f.hor)),P(f32([*g[0],*g[1],g[2],g[3]])),F_(f.cloud),P(f32(f.cc)),30,P(sc.sky))
    if getattr(f,'skym',None) is not None:
        # the northern lights in another colour
        b0=np.empty_like(sc.sky);C.sky(sc.h,512,384,F_(t),F_(0.),P(f32(f.zen)),P(f32(f.hor)),P(f32([*g[0],*g[1],g[2],g[3]])),F_(f.cloud),P(f32(f.cc)),30,P(b0));d_=np.maximum(sc.sky-b0,0).reshape(-1,3);sc.sky[...]=(b0.reshape(-1,3)+d_@f32(f.skym)).reshape(sc.sky.shape)
    if BU.get('n',0)<sc.W*sc.H*4:BU['src']=np.empty(sc.W*sc.H*4,np.float32);BU['n']=sc.W*sc.H*4
    if 'out' not in BU:BU['out']=np.empty((OH,OW,4),np.float32);BU['zo']=np.empty((OH,OW),np.float32);BU['u8']=np.empty((OH,OW,3),np.uint8);BU['refl']=np.zeros((OH//2,OW//2,3),np.float32);BU['L']=np.zeros((OH//4,OW//4,4),np.float32)
    src,out,zo,u8=BU['src'],BU['out'],BU['zo'],BU['u8'];hz=f32([*f.haze,f.hazed,f.hazea,*(sc.sun or (0,1,0)),*f.hazesun]);n=x1-x0
    C.shade(sc.h,x0,y0,x1,y1,P(inten),P(mode),3,P(lp),P(li),len(vis),P(vis),len(PC),P(PC),P(f32(sc.moon)),F_(.018),F_(f.fog),P(f32([1,.50,.185])),None,P(sc.sky),512,384,P(hz),F_(16.),F_(0),P(src));T0=tick('shade',T0)
    if K3:q=src[:(y1-y0)*n*4].reshape(y1-y0,n,4);q[...,3]+=icemask(sc)[y0:y1,x0:x1]
    C.warp(sc.h,P(src),x0,y0,x1,y1,P(v),OW,OH,P(out),P(zo));T0=tick('warp',T0)
    if K3:im=np.ascontiguousarray(np.clip(out[...,3]-1.,0,1));np.minimum(out[...,3],1.,out=out[...,3])
    if f.star>0:C.stars(P(v),OW,OH,len(sc.st),P(sc.st),F_(t),F_(f.star*.13),P(out))
    deep=[h(sc,v,t,out,zo,im if K3 else None) for h in getattr(f,'deep',[])]
    if sh:
        ani=light_animal(sc,v,t,out,zo) if K3 and elk_on(t) else None;T0=tick('elk',T0)
        S,G=sh.puffs(t,Ls);L=BU['L'];L[:]=0;L[...,3]=1.;zq=np.ascontiguousarray(zo[2::4,2::4])
        if S:X.soft(sc.h,P(v),OW//4,OH//4,F_(t),len(S),P(f32(S)),P(L),P(zq),F_(0))
        if G:
            q_=sum(sum(x[4:7])*x[3] for x in G);k_=1/(1+q_/14.);G=[x[:4]+[x[4]*k_,x[5]*k_,x[6]*k_]+x[7:] for x in G]
            X.soft(sc.h,P(v),OW//4,OH//4,F_(t),len(G),P(f32(G)),P(L),P(zq),F_(0))
        up=cv2.resize(L,(OW,OH),interpolation=cv2.INTER_LINEAR);X.over(OW,OH,P(out),P(up));T0=tick('smoke',T0);refl=BU['refl'];refl[:]=0;tb=sh.table(t)
        if tb is not None:X.shells(sc.h,P(v),OW,OH,F_(t),len(tb),P(tb),P(sh.stars),P(out),P(zo),P(refl) if K3 else None,F_(0.),F_((1/zm)**.35*OW/1920));T0=tick('shells',T0)
        if K3:
            if G:
                L[:]=0;M_=[q[:9]+[1]+q[10:] for q in G];X.soft(sc.h,P(v),OW//4,OH//4,F_(t),len(M_),P(f32(M_)),P(L),None,F_(0.));refl+=cv2.resize(L[...,:3],(OW//2,OH//2),interpolation=cv2.INTER_LINEAR)*1.2
            if ani:ani(refl)
            for q in deep:q and q(refl)
            if f.aur>.16:                                                          # the northern lights on the ice: they come up with the lights themselves, never all at once
                q8=np.empty((OH//8,OW//8,3),np.float32);Y.icesky(sc.h,P(v),OW//8,OH//8,P(sc.sky),512,384,P(q8));q8=cv2.GaussianBlur(q8,(0,0),sigmaX=1.,sigmaY=5.);refl+=cv2.resize(q8,(OW//2,OH//2),interpolation=cv2.INTER_LINEAR)*(.42*min((f.aur-.16)/.10,1.))
            a=cv2.GaussianBlur(refl,(0,0),sigmaX=.9 if getattr(f,'crisp',0) else 1.1,sigmaY=1.5 if getattr(f,'crisp',0) else 4.2 if not elk_on(t-2) else 2.2);b=cv2.resize(refl,(OW//8,OH//8),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),sigmaX=1.6,sigmaY=15.);a=a*(.95 if getattr(f,'crisp',0) else .80)+cv2.resize(b,(OW//2,OH//2),interpolation=cv2.INTER_LINEAR)*(.24 if getattr(f,'crisp',0) else .80);a=np.ascontiguousarray(cv2.resize(a,(OW,OH),interpolation=cv2.INTER_LINEAR));X.addice(OW,OH,P(out),P(im),P(a),F_(1.6));T0=tick('ice',T0)
    if rows and getattr(f,'hop',None):
        for i,r in enumerate(rows):r[2]+=f.hop(i,t)
    if rows:R=f32(rows);C.people(sc.h,En.MAN.h,len(R),P(R),P(v),OW,OH,P(out),P(zo))
    T0=tick('people',T0)
    if len(sc.gl):C.glints(sc.h,P(v),OW,OH,len(sc.gl),P(sc.gl),F_(t),F_(.55),P(out),P(zo))
    S=[list(q) for q in f.spr]
    for g_,l in sc.lamps.items():
        gv=lampI.get(g_,0)
        if gv>0 and g_!='fire' and sc.n not in 'FEK':S.append([*l['p'],.55,.17*gv,.08*gv,.026*gv,0,0,1,0,0])
    if sc.n=='K':
        hk=getattr(f,'halo',1.)                                                     # 1 as ever, 0 the lamps on the ice and in the village are out
        for i,q in enumerate(sc.J['icelan']):getattr(f,'gone',None) and f.gone(q[0],q[1]) or S.append([q[0],q[1]-.2,q[2]+.1,.9,.11*hk,.052*hk,.017*hk,0,0,1,0,0])
        for l in sc.J['lamps']:
            if l['g'] in('lamps','village'):S.append([*l['p'],.8 if l['g']=='lamps' else 1.6,.11*hk,.052*hk,.017*hk,0,0,1,0,0])
    for i,l in enumerate(lans):
        if l[3]>0:q=(.10 if f.people[i].kind else .16)*f.walkgain;S.append([l[0],l[1],l[2],.34,q,q*.48,q*.15,0,0,1,0,0])
    if S:S=f32(S);C.sprites(sc.h,P(v),OW,OH,F_(t),len(S),P(S),P(out),P(zo),F_(.32))
    for h in getattr(f,'near',[]):h(sc,v,t,out,zo,None)
    st_=getattr(f,'snowt',None);st_=t if st_ is None else st_
    if f.snow>0:Lg=f32([l for l in lans if l[3]>0][:8] or np.zeros((0,6)));C.snow(sc.h,P(v),OW,OH,F_(st_),int(f.snow),P(f32(f.snowamb)),P(f32(f.wind)),len(Lg),P(Lg),F_(f.snowfocus),F_(f.snowscale),P(out),P(zo))
    T0=tick('sprites',T0);np.nan_to_num(out,copy=False);bl=bloom(out);T0=tick('bloom',T0);C.finish(P(out),P(np.ascontiguousarray(bl)),OW,OH,F_(f.ex),F_(f.bk),P(f32(f.fade)),int(t*3000)&0xffffff,F_(f.grain),F_(f.sat),P(u8));tick('finish',T0)
    for tx in f.text:tx(u8)
    return u8
tick=En.tick;PROF=En.PROF
# ═════ something more than fireworks
from scipy.interpolate import PchipInterpolator
_k=np.arange(0,29.);LANDP=[.3047,.5234,.7734,.9766]
_w=PchipInterpolator(_k,[(.9766-1.) if k==0 else LANDP[(int(k)-1)%4]+(int(k)-1)//4 for k in _k])
NW=16;DIST=240.;ZI=12.
# everything the elk does is counted from the second the stars begin to gather (NOW['elk'])
T_WAKE,T_WALK,T_LOOK,T_GO=7.2,12.,28.,32.4
elk_on=lambda t:NOW['elk'] is not None and t>NOW['elk']-6
E0=lambda d=0.:NOW['elk']+d
def wphase(t):
    """how far through its strides it is: a hoof comes down on every second"""
    u=t-E0(T_WALK)
    if u<=0:return float(_w(0.))
    n=float(NW);e=.9
    # ease in over the first step and out over the last
    if u<1:u=u*u*(2-u)
    if u>n:u=n
    return float(_w(u))
class Spirit:
    def __init__(s,role,S,x0,y,z,col,n,seed,off=0.,ph=0.):
        s.b=Body(role);s.S=S;s.x0=x0;s.y=y;s.z=z;s.col=f32(col);s.off=off;s.ph=ph;s.role=role;g=np.random.default_rng(seed);s.tri,s.B,s.rk,s.rnd=s.b.sample(n);s.n=n
        s.o=np.c_[-10+112*g.normal(size=n)*.62+60*g.uniform(-1,1,n),g.uniform(205,238,n),82+21*g.normal(size=n)-.0016*(112*g.normal(size=n)*.3)**2];s.dl=g.random(n);s.dur=2.0+1.5*g.random(n);s.ax=g.normal(size=(n,3));s.br=(.25+1.9*g.random(n)**5)*(1+.8*s.rk);s.hang=g.uniform(0,3.,n)
        r=s.b.rest;k=np.where(s.b.rack>.5)[0]
        if len(k):
            c=r[k].copy();burr=c[np.argmin(c[:,1])];pick=[];d=np.linalg.norm(c-burr,axis=1)
            for _ in range(11):i=int(np.argmax(d));pick.append(int(k[i]));d=np.minimum(d,np.linalg.norm(c-c[i],axis=1))
            s.tips=pick
        else:s.tips=[]
        # the line of the back and the throat, where the light smokes off
        q=[];zz=r[:,2]
        for z0 in np.linspace(-1.05,1.25,46):
            m=np.where((np.abs(zz-z0)<.05)&(s.b.rack<.5)&(np.abs(r[:,0])<.16))[0]
            if len(m):q.append(int(m[np.argmax(r[m,1])]))
        s.back=q;g2=np.random.default_rng(seed+9);s.bp=g2.random((len(q),3))
        hd=np.where((s.b.J[:,0]==29)&(s.b.W[:,0]>.99)&(s.b.rack<.5))[0];ez,ey=dict(bull=(.306,-.138),cow=(.318,.015),calf=(.229,.071))[role];e=np.array([-.19,ey,ez]);s.eye=int(hd[np.argmin(np.linalg.norm(s.b.P[hd]-e,axis=1))])
    def mix(s,t):
        if s.role!='bull':
            w=ss(E0(T_WALK)-.6,E0(T_WALK)+.5,t)*(1-ss(E0(T_LOOK)-.3,E0(T_LOOK)+.8,t));return [('walk',wphase(t)*s.ph+s.off,max(w,1e-3)),('idle',(t/6.+s.off)%1,1-w+1e-3)]
        w=ss(E0(T_WALK)-.5,E0(T_WALK)+.5,t)*(1-ss(E0(T_LOOK)-.5,E0(T_LOOK)+.6,t));k=min(max((t-E0(T_WAKE))/2.0,0),1);l=min(max((t-E0(T_LOOK)-.1)/1.9,0),1);rest=1-w;a=ss(E0(T_LOOK)-.6,E0(T_LOOK)+.2,t);return [('walk',wphase(t),w+1e-4),('wake',k,rest*(1-a)+1e-4),('look',l,rest*a+1e-4)]
    def place(s,t):return np.array([s.x0+s.S0*1.44*(wphase(t)-wphase(E0(T_WALK))),s.y-.10*s.S0*1.44*(wphase(t)-wphase(E0(T_WALK))),s.z+.9*math.sin(t*.7)*0])
    S0=20.
    def world(s,p,t,nrm=False):
        h=math.radians(96.);f=np.array([math.sin(h),math.cos(h),0]);u=np.array([0,0,1.]);x=np.cross(u,f);R=np.stack([x,u,f]);q=p@R
        return q if nrm else q*s.S+s.place(t)
def _herd():
    teal=(.05,.42,.62,.30,.42,1.,1.,.72,.34);pale=(.06,.30,.52,.26,.30,.80,1.,.8,.5);S=Spirit.S0
    H=[Spirit('bull',S,-64.,DIST,47.,teal,6200,1)];rs=lambda role:dict(cow=.556/.706,calf=.407/.706)[role]
    for role,dx,dy,sd,o in(('cow',-72,6,2,.31),('calf',-103,-9,3,.62),('cow',-146,8,4,.77),('cow',-200,2,5,.12)):
        k=S*rs(role)*1.02;h=Spirit(role,k,-64.+dx,DIST+dy,47.,pale,1500,sd,o,1.44*S/(Body_stride(role)*k));H.append(h)
    return H
def Body_stride(r):return dict(cow=1.56,calf=1.58)[r]
HERD=None
def herd():
    global HERD
    if HERD is None:HERD=_herd()
    return HERD
def reveal(s,y,rk,t):
    """light climbs from the hooves to the antlers"""
    if s.role=='bull':a=np.clip((t-(E0(2.8)+y*.62+rk*.5))/.9,0,1)
    else:a=np.clip((t-(E0(12.8)+(-s.x0-64)*.022+y*.45))/1.6,0,1)
    a=a*a*(3-2*a);g=np.clip((t-(E0(T_GO)+(3.8-y)*.55+(0 if s.role=='bull' else -2.6)))/1.5,0,1);return a*(1-g*g*(3-2*g))
def hoofs(t0,t1):
    """(time, place) of each step the great elk takes"""
    s=herd()[0];o=[]
    for k in range(1,NW+1):
        T=E0(T_WALK)+k
        if t0<=T<=t1:
            j=30+(k-1)%4;p,_=s.b.pose(s.mix(T));v=np.where((s.b.J[:,0]==j)&(s.b.W[:,0]>.9))[0];o.append((T,s.world(p[v].mean(0)[None],T)[0]*[1,1,0]+[0,0,s.z]))
    return o
_HF=None
def light_animal(sc,v,t,out,zo):
    global _HF
    H=herd();J=[];D=[];L=[];big=H[0]
    if _HF is None:_HF=hoofs(0,999)
    for s in H:
        if s.role!='bull' and t<E0(11.6):continue
        p,n=s.b.pose(s.mix(t));w=s.world(p,t);nw=s.world(n,t,True);rv=reveal(s,p[:,1],s.b.rack,t)
        if rv.max()>0:J.append((s,f32(w),f32(nw),f32(np.c_[s.b.P,s.b.rack,rv])))
        a,b,c=s.tri.T;tg=w[a]*s.B[:,:1]+w[b]*s.B[:,1:2]+w[c]*s.B[:,2:3];y=p[a,1];col=np.where(s.rk[:,None]>.5,[1.,.74,.38],np.array([.42,.80,1.])*(.7+.6*s.rnd[:,:1])+np.array([.25,.0,.25])*s.rnd[:,1:2]);fz=1-np.abs((nw[a]*(np.array(sc.cam)-w[a])).sum(1))/np.linalg.norm(np.array(sc.cam)-w[a],axis=1);form=.16+.84*np.clip(fz,0,1)**1.6;form=np.where(s.rk>.5,.34,form)*np.where(s.rnd[:,1]>.80,1.,.42)
        if s.role=='bull':
            # falling gold that slows, hangs, and turns into stars
            u=t-E0(-5.6);vf=lambda q:np.where(q<2.4,9.*q-9./(2*2.4)*q*q,9.*1.2);o=s.o+np.array([0,0,1.])*(10.8-vf(np.clip(u,0,2.4)))[...,None] if np.ndim(u) else s.o+np.array([0,0,10.8-float(vf(np.clip(u,0,2.4)))]);o=o+np.sin(t*.5+s.hang[:,None]*2+np.arange(3))*.8
            t1=E0()+s.dl*3.1+(y*.45);e=np.clip((t-t1)/s.dur,0,1);e=e*e*e*(e*(e*6-15)+10);arc=np.sin(e*np.pi)[:,None];mid=s.ax*np.array([13,5,9]);sw=np.c_[-(tg-o)[:,2],0*y,(tg-o)[:,0]]*.22;pos=o+(tg-o)*e[:,None]+(mid+sw)*arc
            fade=ss(E0(-5.6),E0(-2.8),t);gold=np.array([1.,.56,.17]);k=np.clip((t-E0(-1.6)-s.dl*1.2)/1.6,0,1)[:,None];white=np.array([.80,.90,1.]);c0=(gold*(1-k)+white*k)*(1-e[:,None])+col*e[:,None];b_=s.br*fade*(1.25*(1-e)+form*1.15*e);sz=(.95+.75*s.rnd[:,2]**3)*(1.15-.15*e)
        else:e=np.clip((t-(E0(12.4)+(-s.x0-64)*.022+s.dl*1.2+y*.35))/1.4,0,1);pos=tg+s.ax*((1-e)**2)[:,None]*16+np.array([0,0,1.])*((1-e)**2)[:,None]*30;c0=col*.85;b_=s.br*e*.75*form*1.2;sz=.85+.6*s.rnd[:,2]**3
        g=t-(E0(T_GO)+(3.8-y)*.55+s.dl*1.4+(0 if s.role=='bull' else -2.6));g=np.maximum(g,0);pos=pos+np.c_[s.ax[:,0]*3*g+2.2*g*g*.5,s.ax[:,1]*g,(3.+7*s.rnd[:,3])*g+1.6*g*g];b_=b_*(np.exp(-g*.42));D.append(np.c_[pos,c0*b_[:,None]*1.9,sz*OW/1920,s.rnd[:,0]])
        ev=float(rv[s.eye]);
        if ev>.05:D.append(np.array([[*(w[s.eye]+np.array([0,-2.,0])),2.6*ev,2.0*ev,1.1*ev,1.5 if s.role=='bull' else 1.05,.02]]))
        for bi,vi in enumerate(s.back):
            k=float(rv[vi])
            if k<=.03:continue
            q0,q1,q2=s.bp[bi];nz=max(0.,math.sin(t*(1.1+q0)+q1*6.28+bi*.35)*.5+.5)*(.4+.6*q2);f_=k*nz*.020*(1. if s.role=='bull' else .6);h=(3.5+7.*q0)*s.S/20.
            L.append([*w[vi],h,.10*f_*4,.75*f_*3,1.*f_*3,.40*f_*2.4,.20*f_*2.4,1.*f_*2.4])
        # hanging light from the antlers
        if s.tips:
            on=ss(E0(7.2),E0(12.0),t)*(1-ss(E0(T_GO)+.4,E0(T_GO)+2.6,t))
            if on>0:
                M=64;q=(np.arange(M)+.0)/M*8.5
                for ti,vi in enumerate(s.tips):
                    base=w[vi];ph=ti*1.7
                    for m in range(M):
                        a=float(q[m]);T=t-a
                        if T<E0(6.8):break
                        pt=s.place(T)-s.place(t);x=base+pt+np.array([-3.4*a-1.6*math.sin(a*.8+ph+t*.25)*a*.25,1.5*math.sin(a*.6+ph),1.0*a+1.9*math.sin(a*1.1+ph*2+t*.5)*min(a,2)*.5]);nz=.35+.65*abs(math.sin(a*2.3+ph*3.1+t*.35)*math.sin(a*5.1-ph+t*.21));f_=on*nz*(1-a/8.5)**1.2*min(a/.25,1)*.055;h=(5+2.6*a)*(.7+.6*nz);L.append([*x,h,.10*f_*3,1.*f_*2.0,.55*f_*2.0,.62*f_*1.6,.16*f_*1.6,.95*f_*1.6])
    D=f32(np.concatenate(D)) if D else None;L=f32(L) if L else None;RG=[]
    for T,c in _HF:
        u=t-T
        if 0<=u<2.6:
            for ring,(d,b0) in enumerate(((0.,1.),(.22,.55))):
                q=u-d
                if q<=0:continue
                r=3.+13.*(1-math.exp(-q*1.5));f_=b0*math.exp(-q*1.7)*min(q/.06,1);a=np.linspace(0,TAU,73);P0=np.c_[c[0]+np.cos(a)*r,c[1]+np.sin(a)*r,np.full(73,c[2])];cc=np.array([.35,.85,1.])*f_*1.5;RG.append(np.c_[P0[:-1],P0[1:],np.tile(cc,(72,1)),np.full(72,1.25)])
    RG=f32(np.concatenate(RG)) if RG else None;px=OW/1920.
    def go(buf,W,H_,z,mir,ch,k):
        zz=P(z) if z is not None else None
        if L is not None:Y.rays(sc.h,P(v),W,H_,len(L),P(L),P(buf),zz,mir,F_(ZI),ch,F_(6.5*W/1920))
        for s,w,nw,A in sorted(J,key=lambda q:-q[0].y):
            gn=(1. if s.role=='bull' else .66)*k*.50;Y.spirit(sc.h,P(v),W,H_,F_(t),len(w),P(w),P(nw),P(A),len(s.b.I),P(s.b.I),P(s.col),F_(gn),F_(.55),P(buf),zz if zz is not None else P(zo),mir,F_(ZI),ch)
        if D is not None:Y.dots(sc.h,P(v),W,H_,F_(t),len(D),P(D),P(buf),zz,mir,F_(ZI),ch,F_(k))
    go(out,OW,OH,zo,0,4,1.)
    if RG is not None:C.streaks(sc.h,P(v),OW,OH,len(RG),P(RG),P(out),P(zo))
    def refl(b):go(b,OW//2,OH//2,None,1,3,.40)
    return refl
def sky_light(t):
    """the elk throws its own light on the snow"""
    if t<E0(0.0):return np.zeros((3,3))
    s=herd()[0];x=s.place(t)[0]/110.;a=ss(E0(3.0),E0(10.0),t)*(1-ss(E0(T_GO)+.8,E0(T_GO)+3.2,t));k=a*(.62+.05*math.sin(t*1.3));c=np.array([.30,.85,1.05])*k;r=min(max(x,0),1);l=min(max(-x,0),1);o=np.stack([c*l,c*(1-r-l),c*r]);au=ss(E0(4.0),E0(14.0),t)*(1-.35*ss(E0(34.0),E0(38.0),t));o+=np.array([.05,.42,.26])*.55*au;return o
