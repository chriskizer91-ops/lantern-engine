"""words, lamps, sparks, smoke and people: the small things every film needs"""
from engine import *
from paths import FONTS
from PIL import Image,ImageDraw,ImageFont
import sys
# ═════ words
_T={}
def font(n,s):return ImageFont.truetype(f'{FONTS}/{n}.ttf',s)
def card(lines,y,gap=1.25,col=(255,244,224),cx=.5):
    """lines: (text,font,size,tracking)"""
    k=(tuple(lines),y,cx)
    if k in _T:return _T[k]
    im=Image.new('L',(OW,OH),0);d=ImageDraw.Draw(im);yy=y*OH
    for tx,fn,sz,tr in lines:
        sz=sz*OW/1920;f=font(fn,sz);w=[f.getlength(c)+tr*sz for c in tx];x=OW*cx-(sum(w)-tr*sz)/2
        for c,q in zip(tx,w):d.text((x,yy),c,font=f,fill=255,anchor='ls');x+=q
        yy+=sz*gap
    a=np.asarray(im,np.float32)/255;sh=np.clip(cv2.GaussianBlur(a,(0,0),20*OW/1920)*4.2,0,1)*.50+np.clip(cv2.GaussianBlur(a,(0,0),4*OW/1920)*2.4,0,1)*.42;m=np.maximum(a,sh)>.004;ys,xs=np.where(m);b=(ys.min(),ys.max()+1,xs.min(),xs.max()+1);_T[k]=(b,a[b[0]:b[1],b[2]:b[3],None],np.clip(sh,0,.86)[b[0]:b[1],b[2]:b[3],None],np.array(col,np.float32));return _T[k]
def words(lines,y,al,**kw):
    def go(u):
        if al<=.003:return
        b,a,s,c=card(lines,y,**kw);r=u[b[0]:b[1],b[2]:b[3]].astype(np.float32);r=r*(1-s*al);r+=(c-r)*a*al;u[b[0]:b[1],b[2]:b[3]]=np.clip(r+.5,0,255).astype(np.uint8)
    return go
def fadeio(t,a,b,i=1.2,o=1.2):return ss(a,a+i,t)*(1-ss(b-o,b,t))
L1=lambda s:[(s,'cg500i',58,.012)]
# ═════ light helpers
def auto_ex(sc,I,k=1.):
    gm=sc.__dict__.setdefault('gm',{g:float(v.mean()) for g,v in sc.grid.items()});n0=gm['night']*.60;e=sum(gm[g]*float(np.mean(v))*GAIN.get(g,1) for g,v in I.items() if g in gm);return k*8.6*(n0*1.1/(n0*.35+e*.75))**.47
def on(t,t0,rise=.45):
    """a flame catching: a flare, then steady"""
    if t<t0:return 0.
    u=t-t0;return (1-math.exp(-u/rise*2.2))*(1+1.3*math.exp(-u*2.2))
def wake(t,t0):return ss(t0,t0+.9,t)*(1+.25*math.exp(-max(t-t0-.4,0)*2)) if t>t0 else 0.
def smoke(ch,t,lit,g=.035,n=8,size=1.,spd=.052,drift=3.2,rise=5.2,al=.34,col=(1.05,1.02,1.15)):
    S=[]
    for c in ch:
        v=lit if not isinstance(lit,dict) else lit.get(c[3],0)
        if v<=.04:continue
        for q in range(n):u=(t*spd+q/n+c[0]*.1)%1;S.append([c[0]+u*u*drift+.25*math.sin(t*.5+q*2.3)*u,c[1]+.3*u,c[2]+u*rise,(.24+u*1.7)*size,g*col[0],g*col[1],g*col[2],al*v*(1-u)*ss(0,.12,u),3,1,q*1.7+t*.05,q*.37])
    return S
def mote(a,b,t,d,k0=1.):
    """a spark carried from one flame to the next"""
    if not 0<=t<=d:return []
    S=[]
    for k in range(9):
        u=(t-k*.035)/d
        if u<0:continue
        e=u*u*(3-2*u);p=np.array(a)*(1-e)+np.array(b)*e;p[2]+=math.sin(u*math.pi)*(.55 if k0==1 else .10);f=1-k/9;S.append([*p,(.05*f+.02)*k0,3*f,1.4*f,.35*f,0,0,1,0,0])
        if k==0:S.append([*p,.55*k0,.35,.17,.055,0,0,1,0,0]);S.append([*p,.30*k0,.7,.36,.12,0,2,1,0,0])
    return S
def sparks(p,t,t0,n=46,big=1.,seed=1,vz=2.0):
    u=t-t0
    if not 0<u<3:return []
    r=np.random.default_rng(seed);S=[]
    for k in range(n):
        a=r.random()*TAU;v=(.3+1.1*r.random())*big;life=(.7+1.3*r.random())*(1+.3*big);z=(.5+r.random())*vz
        if u<life:f=(1-u/life)**1.3;S.append([p[0]+math.cos(a)*v*.6*u,p[1]+math.sin(a)*v*.6*u,p[2]+z*u-.55*u*u*1.1*min(1,vz/2),(.020+.012*r.random())*(1 if vz>1 else .22),2.6*f,1.0*f,.22*f,0,0,1,0,0])
    return S
def embers(p,t,rate=16,seed=3,w=.35,h=4.):
    S=[];n=int(rate*3)
    for k in range(n):
        r=np.random.default_rng(seed*1000+k);life=1.6+2.*r.random();c=math.floor((t+r.random()*9)/life);r=np.random.default_rng(seed*1000+k+int(c)*977);u=((t+np.random.default_rng(seed*1000+k).random(2)[1]*0+0)-0)/life;u=(t/life+k*.618)%1;f=(1-u)**1.2*(.6+.8*r.random());S.append([p[0]+(r.random()-.5)*2*w+.35*math.sin(t*1.7+k)*u,p[1]+(r.random()-.5)*2*w,p[2]+.2+u*h*(.6+.6*r.random()),.018+.012*r.random(),2.4*f,.9*f,.18*f,0,0,1,0,0])
    return S
# ═════ who is who
def folk(i,path,s0,s1,t0=0,v=1.25,look=None,side=0.):return Walk(path,s0,s1,t0,v,COL[i],SIZ[i],1,look,side,seed=i+1,frost=.3)
def line(path,ids,s0,s1,t0=0,v=1.25,gap=1.55,look=None):
    W=[Walk(path,s0,s1,t0,v,look=look)]
    for k,i in enumerate(ids):d=gap*(k+1);W.append(folk(i,path,s0-d,s1-d*.92,t0+.12*(k+1),v,look,.16*(-1)**k))
    return W
def ring(c,n,R=(3.7,2.75),me=.22):return [(c[0]+math.cos(math.pi*(1+(k+.5)/n))*R[0],c[1]+.25+math.sin(math.pi*(1+(k+.5)/n))*R[1]) for k in range(n)]
SMK=lambda sc:sc.J.get('chim',[])
CROWD=[(-1.55,12.3),(-.55,13.1),(-1.05,11.4),(-3.0,12.9),(.75,12.6),(1.9,13.4),(2.9,12.2),(-4.1,12.0),(-2.35,11.2),(3.7,14.2)]
def crowd(look,t0=None,far=2.6):
    W=[]
    for k,(x,y) in enumerate(CROWD):
        d=.0 if t0 is None else far*(.7+.5*((k*7)%5)/5);a=math.atan2(x+.4,2.2);p=[(x+math.sin(a)*d-.01,y-d*.9-.01),(x,y)];Lh=math.hypot(p[1][0]-p[0][0],p[1][1]-p[0][1]);m=dict(look=[((t0 or 0)+ (d/1.0+1. if t0 is not None else -99),look)])
        W.append(Walk(p,0,Lh if t0 is not None else Lh,(t0+k*.33) if t0 is not None else -99,1.0,**m) if k==0 else Walk(p,0,Lh,(t0+k*.33) if t0 is not None else -99,1.0,COL[k-1],SIZ[k-1],1,seed=k,frost=.3,**m))
    return W
def fire_circle(f,sc,T,t=30.):
    """the family round the fire, close up (place G)"""
    q=sc.lamps['fire']['p'];c=(q[0],q[1]);f.people=[]
    Z=[(-1.12,6.35,None,(-2.3,5.0)),(-.56,5.85,1,(-.7,4.3)),(-2.35,6.15,4,(-1.2,4.9)),(-1.86,7.0,3,(-1.5,5.0)),(1.02,6.5,6,(.2,4.4)),(1.55,6.0,7,(.7,4.6)),(2.35,6.75,0,(.8,4.6)),(.42,7.5,8,(.1,4.)),(-2.08,3.9,2,(-.5,4.7)),(2.12,4.05,5,(.5,4.8))]
    for x,y,i,L in Z:kw=dict(look=[(-99,L)]);ab=[(x,y+.01),(x,y)];f.people.append(Walk(ab,0,.01,-99,1.,**kw) if i is None else Walk(ab,0,.01,-99,1.,COL[i],SIZ[i],1,seed=i+1,frost=.35,**kw))
    f.fog=.0009;f.I=dict(night=.62,aur=1.4,fire=.62,lamps=.8);f.focus=1/6.4;f.snow=900;f.spr=flames(sc,'fire',1.,T,1.05,1.1)+embers(q,T,16,6,.4,3.2);f.folk=.05;f.hero=.16;f.ex=auto_ex(sc,f.I,.60)
class Shifted:
    """people live on the shot's clock, everything else on the film's"""
    def __init__(s,m,a):s.m=m;s.a=a;s.k=m.k;s.kind=m.kind;s.c=m.c;s.seed=m.seed;s.fr=m.fr
    def state(s,T):return s.m.state(T-s.a)
class Place:
    """just where the camera stands, without loading the pictures"""
    def __init__(s,n):
        J=s.J=json.load(open(READY+f'/{n}.json'));s.n=n;M=np.array(J['M']);s.cam=f32(M[:3,3]);s.R=f32(M[:3,:3].T.copy());s.G=J['groups']
