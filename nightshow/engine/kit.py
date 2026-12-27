"""THE KIT: everything that can stand in a night show.  import it, describe one moment as a dict, and the painter draws it.
   see GUIDE.md for what a moment may hold.   lengths are metres, x to the right, y up, z towards the viewer; the camera usually looks along -z"""
import sys,os,subprocess,time,json,math
from stage2 import *;from stage import lantern_rows
from PIL import Image,ImageDraw,ImageFont
import folk
FPS=30;TAU=2*math.pi
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))                # a soft step from 0 to 1 between a and b
mix=lambda a,b,t:a+(b-a)*t;V=lambda *a:np.array(a,float);hit=lambda t,T,dt:(t>=T)&(t<T+dt)
# ------------------------------------------------ the song
class Song:
    """what listen.py heard.  kick clap tick note: rows of (second, strength); low mid high all: loudness, 30 values a second"""
    def __init__(s,f):s.d=json.load(open(f));s.kick,s.clap,s.tick,s.note=[np.array(s.d[k],float).reshape(-1,2) for k in('kick','clap','tick','note')];s.lv={k:np.array(s.d[k]) for k in('low','mid','high','all')}
    def lvl(s,k,T):return float(np.interp(T*30,np.arange(len(s.lv[k])),s.lv[k]))
    def hitk(s,T,L=None,d=.22,a=0.,b=1e9):
        """how hard the last blows still ring: 1 on a blow, fading in d seconds.  for LIGHT"""
        L=s.kick if L is None else L;t=L[:,0];k=(t<=T)&(t>T-6*d)&(t>=a)&(t<b);return float((L[k,1]*np.exp(-(T-t[k])/d)).sum())
    def soft(s,T):
        """the same, but it swells: for anything solid, because nothing with a body may jump"""
        return sum(s.hitk(T+.05-.035*j,d=.30) for j in range(5))/5
    def ev(s,L,a,b):return [float(t) for t in L[:,0] if a<=t<b]
# ------------------------------------------------ the camera
def wob(T,s,f=1.):return sum(a*math.sin(T*w*f+s*q) for a,w,q in((.5,.83,1.),(.3,1.71,2.3),(.2,2.93,4.1),(.10,5.3,1.7)))
def cam_(eye,at,fov,T,hand=1.,roll=0.):
    """somebody's hands hold it"""
    eye,at=np.asarray(eye,float),np.asarray(at,float);d=np.linalg.norm(at-eye);j=.0042*hand*d;return (eye+V(.03*wob(T,3.,.6),.02*wob(T,5.),0)*hand,at+V(j*wob(T,1.,.8),j*.8*wob(T,7.,.9),0),fov,roll+math.radians(.4*hand*wob(T,11.,.7)))
BASE=dict(turn=.889,gsky=.62,gstar=1.,expo=6.2,satu=1.08,r0=.50,tl=4.,wl=11.,lampk=.085,amp=.0016,glow=.17,grain=2.8,vig=.36,floor=1.,lift=.0008)
# ------------------------------------------------ water that really moves
class Water:
    """a square of water that really moves.  events(T) pokes it"""
    def __init__(s,x0,z0,size,m,speed,t0,poke,damp=.9965,visc=.05):s.a=(x0,z0,size,m);s.h=np.zeros((m,m),np.float32);s.v=np.zeros((m,m),np.float32);s.T=t0;s.poke=poke;s.c=speed;s.d=damp;s.vi=visc;s.G=[np.zeros((m>>l,m>>l,3),np.float32) for l in range(7)];s.gp=(p*7)(*[g.ctypes.data for g in s.G])
    def drop(s,x,z,r,a):x0,z0,S,m=s.a;k=m/S;C.poke(P(s.h),m,(x-x0)*k,(z-z0)*k,max(r*k,1.2),a)
    def to(s,T):
        x0,z0,S,m=s.a;dt=1/FPS;st=max(1,int(math.ceil(s.c*dt*m/S/.62)))
        while s.T<T-1e-6:
            for q in range(st):s.poke(s,s.T+dt*q/st,dt/st);C.waves(P(s.h),P(s.v),m,s.c*dt*m/S/st,s.d**(1/st),1,s.vi)
            s.T+=dt
        C.slopes(P(s.h),m,S/m,s.gp,7);return dict(G=s.G,patch=s.a)
def both(A,d):return dict(A=A,Ad=d)
def mirror(rows):
    o=rows.copy();o[:,1]*=-1;o[:,[4,7,10]]*=-1;return o
def ring_glow(x,z,t,T,col,n=70,v=1.2):
    """light that runs out over the water with a ring"""
    u=T-t
    if not 0<u<3.2:return np.zeros((0,11))
    a=np.arange(n)/n*TAU;r=v*u;b=np.array(col)*math.exp(-u/.8);p=np.stack([x+r*np.cos(a),np.full(n,.015),z+r*np.sin(a)],1);q=np.roll(p,-1,0);return np.concatenate([p,q,np.full((n,1),.012+.006*u),np.tile(b,(n,1)),np.zeros((n,1))],1)
def fallen(T,ts,ps,col=(.34,.30,.24),h=7.):
    """stars that fall on the water at the times ts, places ps, and the rings they make"""
    o=[]
    for t,p_ in zip(ts,ps):
        u=T-t
        if -.42<u<0:y=h*(1-((u+.42)/.42)**1.6);y2=h*(1-max((u+.40)/.42,0)**1.6);o.append([[p_[0],max(y,.02),p_[2],p_[0],max(y2,.02)+.05,p_[2],.020,1.6,1.4,1.05,0]])
        o.append(ring_glow(p_[0],p_[2],t,T,col))
    o=[np.asarray(x,float).reshape(-1,11) for x in o];return np.concatenate(o) if o else np.zeros((0,11))
def splash(T,t,c,n,high,seed,col,up=0.,wide=1.,r=.05,gold=0.):
    """a crown of water.  up>0: part of it forgets to fall"""
    u=T-t
    if not 0<u<6:return np.zeros((0,11))
    g=np.random.default_rng(seed);a=g.uniform(0,TAU,n);v=g.random(n)**.7;lump=.62+.38*np.sin(a*3+seed)*np.sin(a*7+seed*2)+.25*np.sin(a*17+seed);t0=g.random(n)**2*.35;vy=math.sqrt(19.6*high)*(.20+.80*g.random(n)**.8)*(1-.55*v**2)*(.55+.45*lump);vr=(.6+5.6*v)*wide*math.sqrt(high/7.)*(.8+.2*lump);hang=(g.random(n)<up);jit=g.random(n)*1.2*wide
    def at_(w):w=np.maximum(w-t0,0);y=vy*w-4.9*w*w;yh=vy*1.25*(1-np.exp(-1.15*w))/1.15;q=jit+vr*(1-np.exp(-.8*w))/.8;return np.stack([c[0]+np.cos(a)*q,np.where(hang,yh,y)+c[1],c[2]+np.sin(a)*q],1)
    p1,p0=at_(u),at_(u-.022);k=(p1[:,1]>0)&(u>t0);c2=np.tile(np.asarray(col,float)*.30,(n,1));gd=g.random(n)<gold;c2[gd]=[.62,.34,.11];tw=.55+.45*np.sin(u*9+a*40);c2=np.where(hang[:,None],c2*(.9+.5*min(u,2))*tw[:,None],c2*math.exp(-u*.35));return np.concatenate([p1,p0,(r*(.30+.75*g.random(n)**3))[:,None],c2,np.where(hang,0,.35)[:,None]],1)[k]
def blow(T,t,at_,n=5200,h=9.,seed=5):
    u=T-t
    if not 0<u<3.6:return np.zeros((0,11)),[]
    g=np.random.default_rng(seed);t0=g.random(n)**1.2*.85;w=u-t0;v=math.sqrt(19.6*h)*(.18+.95*g.beta(2.1,1.7,n))*(1-.45*t0);gx,gz=g.normal(size=n),g.normal(size=n);sd=np.where(g.random(n)<.5,-1,1)
    def q(w_):w_=np.maximum(w_,0);y=v*(1-np.exp(-1.7*w_))/1.7-.55*w_**2;s=(.05+.085*y+.30*w_);return np.stack([at_[0]+gx*s+sd*.055*y+.75*w_,at_[1]+y,at_[2]+gz*s],1)
    k=(w>0)&(w<2.8);p1,p0=q(w)[k],q(w-.02)[k];f=np.exp(-w[k]/.62)*np.clip(w[k]/.05,0,1);c=np.where(g.random(n)[k][:,None]<.25,np.array([[1.2,.74,.34]]),np.array([[.42,.60,.92]]))*f[:,None];pf=[[at_[0]+.75*max(u-d,0)+s_*(.25+.5*(u-d)),at_[1]+h*y_*(1-math.exp(-(u-d)*2.4)),at_[2],(.5+1.7*y_)*(.6+1.1*(u-d)**.7),i*1.3+u*.12,i,.050,.068,.110,.50*math.exp(-(u-d)/1.0)*min(1,(u-d)/.12),0,0] for i,(d,y_,s_) in enumerate(((0.,.22,0.),(.05,.42,-1),(.10,.52,1),(.18,.66,-.6),(.26,.76,.8),(.34,.34,.2))) if u>d]
    return np.concatenate([p1,p0,(.018+.030*g.random(n)[k]**2)[:,None],c*.55,np.zeros((k.sum(),1))],1),pf
# ------------------------------------------------ paper lanterns
def lamp_of(p,c,w):return [[*p,*(np.asarray(c)*w)]]
def lanterns(pos,yaw,size,fire,T,k,**kw):A=lantern_rows(pos,yaw=yaw,size=size,fire=fire,flick=np.sin(T*9+k*1.7)*.6+np.sin(T*14.3+k)*.4,seed=k*.618%1,up=(.010,.009,.026),**kw);return A,mirror(A),(k*7+3).astype(int)%365
# ------------------------------------------------ birds
def birds(p,v,ph,size,col,T,dark=0.):
    """one row a bird: the painter gives it a body, wings and feathers.  p v (n,3), ph flap phase, col (n,3) or (3,)"""
    n=len(p);f=v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-6);return np.concatenate([p,p-f,np.broadcast_to(np.asarray(size,float),n)[:,None],np.broadcast_to(np.asarray(col,float),(n,3))*1.25,-(10+np.mod(np.broadcast_to(ph,n),TAU*400))[:,None]],1)
def shy(B,eye):
    """birds that come too close to the eye fade, so that they never cover the picture"""
    f=ss(5.,13.,np.linalg.norm(B[:,:3]-eye,axis=1))[:,None];B=B.copy();B[:,3:6]=B[:,:3]+(B[:,3:6]-B[:,:3])*f;return B[f[:,0]>.004]
def flow(p,T,s=.018):
    """a slow wind with whirls in it: neighbours move together, like birds"""
    x,y,z=p[:,0]*s,p[:,1]*s,p[:,2]*s;return np.stack([np.sin(y*1.7+T*1.1)+np.cos(z*1.3-T*.7)+.5*np.sin(y*3.9-x*1.3+T*1.9),np.sin(z*1.5+T*.9)+np.cos(x*1.9+T*.8)+.5*np.sin(x*4.1+z+T*1.6),np.sin(x*1.6-T)+np.cos(y*1.4+T*.6)],1)
class Flock:
    """a cloud of birds that turns as one.  way(T) its middle, size(T) half axes, and a wind"""
    def __init__(s,n,seed=3):g=np.random.default_rng(seed);s.n=n;q=g.normal(size=(n,3));q/=np.linalg.norm(q,axis=1)[:,None];s.o=q*(.30+.70*g.random(n)**.55)[:,None];s.ph=g.uniform(0,TAU,n);s.rt=g.uniform(.85,1.2,n)*TAU*2.3;s.k=g.random(n);s.w=g.uniform(.8,1.25,n)
    def at(s,T,way,size,spin=.7,wind=1.):
        a=T*spin+s.o[:,1]*1.6;c,q=np.cos(a),np.sin(a);o=np.stack([s.o[:,0]*c-s.o[:,2]*q,s.o[:,1]+.35*np.sin(s.o[:,0]*2.4+T*1.3),s.o[:,0]*q+s.o[:,2]*c],1)*np.asarray(size(T));return np.asarray(way(T))+o+flow(o+V(7,3,1)*T,T*.8,.055)*3.4*wind
    def fly(s,T,way,size,**k):p=s.at(T,way,size,**k);v=(p-s.at(T-.05,way,size,**k))/.05;return p,v,s.ph+s.rt*T*(.8+.2*np.sin(T*.6+s.ph))
# ------------------------------------------------ people
def people(B,c,T,where,lc,up,under=False,yaw=0.):
    """a family of five in winter clothes, from behind.  lc: colour of the light in front of them; up(q): arms 0..1.  use it in the hooks after / afterU"""
    folk.draw(B,c,T,where,lc,up,under,yaw)
# ------------------------------------------------ the whale
def whale(T,pts,d,scale,stroke,**k):
    """pts: her way through the world; d metres (hers) along it; stroke: phase"""
    kw=dict(gape=0.);kw.update({a:k.pop(a) for a in('amp','roll','breath','bend','coast','wings','gape','up') if a in k});pw=levi.Path(world2whale(pts,scale));pose=levi.swim(pw,d,stroke,t=T,**kw);Vx,St=whale_mesh(pose,scale);q=dict(V=Vx,scale=scale,S=St);q.update(k);return q
def nose(w,s_=-1.45):
    """where on her back (s_ metres along her) she is now"""
    Vx=w['V'];k=np.nonzero((np.abs(Vx[:,6]-s_)<.09)&(np.abs(Vx[:,7])<.09)&(Vx[:,8]<.5))[0];return Vx[k[0],:3] if len(k) else Vx[0,:3]
# ------------------------------------------------ northern lights
def curtain(T,z,x0,x1,foot,high,power,seed=0,n=2600,fold=1.,keys=None):
    x=np.linspace(x0,x1,n);a=seed*2.7;zz=z+fold*(40*np.sin(x*.0125+T*.22+a)+11*np.sin(x*.031-T*.35+a)+3*np.sin(x*.083+T*.8));xx=x+fold*(16*np.sin(x*.021+T*.27+a)+4*np.sin(x*.067-T*.6));f=(.45+.55*np.sin(x*.021+T*.5+a+1.6*np.sin(x*.009-T*.2)))**2*(.35+.65*np.sin(x*.23+T*1.7+2*np.sin(x*.04+T*.5))**2)*(.6+.4*np.sin(x*.9+T*3))
    if keys is not None:f=keys(x)
    e=ss(0,.22,(x-x0)/(x1-x0))*ss(1,.78,(x-x0)/(x1-x0));return np.stack([xx,foot+7*np.sin(x*.017+T*.3+a),zz,high*(.75+.35*np.sin(x*.013+a+T*.13)),power*f*e,.5+.5*np.sin(x*.0065+a+T*.1)],1)
# ------------------------------------------------ the truck and its spray
def tyres(path,yaw,t0,t1,rate,seed,up=1.):
    """drops off four wheels of a truck on any road.  path(t)->(n,2), yaw(t)"""
    r=np.random.default_rng(seed);o=[]
    for wx,ra,k in((-1.36,rate,1.),(1.53,rate*.38,.72)):
        for sd in(-1,1):
            m=int((t1-t0)*ra);t=np.sort(r.uniform(t0,t1,m));p_=path(t);p2=path(t+.02);v=(p2-p_)/.02;y=yaw(t);f=np.stack([np.cos(y),np.sin(y)],1);s=np.stack([-np.sin(y),np.cos(y)],1);z=sd*(.87+r.uniform(-.17,.17,m));b=p_+f*(wx-.42)[...,None] if 0 else p_+f*(wx-.42)+s*z[:,None];out=(.5+2.3*r.random(m)**1.3)*k;vv=v*.30-f*(r.uniform(-.2,3.4,m)*k)[:,None]+s*(sd*out)[:,None];o.append(np.stack([t,b[:,0],.10+.30*r.random(m),b[:,1],vv[:,0],(1.6+3.6*r.random(m)**.8)*k*up,vv[:,1],.0035+.010*r.random(m)**4,r.random(m),r.random(m)],1))
    return np.concatenate(o)
def spray(S_,T,gold=.2,sh=.014,rs=1.,life=1.25,warm=1e-3):
    """the drops of tyres() at time T.  gold: how many have turned to light"""
    u=T-S_[:,0];q=S_[(u>0)&(u<life)];u=T-q[:,0];g=lambda v:np.stack([q[:,1]+q[:,4]*v*np.exp(-.5*v),q[:,2]+q[:,5]*v-4.9*v*v,q[:,3]+q[:,6]*v*np.exp(-.5*v)],1);p1=g(u);p0=g(np.maximum(u-sh,0));ok=p1[:,1]>0;q,u,p0,p1=q[ok],u[ok],p0[ok],p1[ok];G=np.clip((gold-q[:,8])/warm+(warm<.01),0,1);G=G*G*(3-2*G);age=np.clip(u/.35,0,1);b_=np.clip((life-u)/.15,0,1);c=(np.array([1.7,.78,.22])*(.25+1.0*age)[:,None]*G[:,None]+np.array([.20,.155,.29])*(.35+1.1*q[:,9]**2)[:,None]*(1-G)[:,None])*b_[:,None];r=q[:,7]*(1.25-.30*G)*rs;return np.concatenate([p1,p0,r[:,None],c,((.55+.35*G)*b_)[:,None]],1)
def wake(path,yaw,S_=None,am=1.):
    """what the wheels do to the water: give it to a Water"""
    def poke(w,t,dt):
        p_=path(np.array([t]))[0];y=float(yaw(np.array([t]))[0]);c,s=math.cos(y),math.sin(y)
        for wx in(1.53,-1.36):
            for z in(-.87,.87):
                for dx,rr,a in((.30,.17,.0022),(-.35,.20,-.0018)):w.drop(p_[0]+c*(wx+dx)-s*z,p_[1]+s*(wx+dx)+c*z,rr,a*am)
        if S_ is not None:
            i=S_[:,0]+2*S_[:,5]/9.8;j=np.nonzero(hit(i,t,dt)&(S_[:,7]>.0085))[0]
            for q in j[:40]:v=2*S_[q,5]/9.8;k=v*math.exp(-.5*v);w.drop(S_[q,1]+S_[q,4]*k,S_[q,3]+S_[q,6]*k,.08,-.0028)
    return poke
tr=lambda path,yaw,T,**k:dict(dict(x=float(path(np.array([T]))[0,0]),z=float(path(np.array([T]))[0,1]),yaw=float(yaw(np.array([T]))[0]),steer=0.,lamps=1.,pitch=.006*math.sin(T*2.1)+.008,roll=.006*math.sin(T*1.7),heave=.008*math.sin(T*3.1),beam=.075),**k)
# ------------------------------------------------ fire and numbers made of points
def bursts(T,L,R_,n=230,col=((1.,.62,.26),(.42,.70,1.),(.95,.42,.75),(.45,1.,.66))):
    """small flowers of sparks: position, time"""
    o=[np.zeros((0,11))];lm=[]
    for i,(t,c) in enumerate(L):
        u=T-t
        if not 0<=u<2.2:continue
        g=np.random.default_rng(i+70);d=g.normal(size=(n,3));d/=np.linalg.norm(d,axis=1)[:,None];co=np.array(col[i%len(col)]);b=(1-u/2.2)**1.5*(1+3*math.exp(-u/.08));sp_=R_*(.8+.2*g.random(n))
        for j in range(4):
            q=lambda w:c+d*(sp_*(1-np.exp(-2.6*max(w,0))))[:,None]-V(0,1,0)*2.2*max(w,0)**1.6;o.append(np.concatenate([q(u-j*.05),q(u-j*.05-.05),np.full((n,1),.15),co[None]*(b*(1-j/4)*(.6+.8*g.random(n)))[:,None]*1.1,np.zeros((n,1))],1))
        lm.append([*c,*(co*b*R_*9.)])
    return np.concatenate(o),lm
def glyph(tx,m,h,w=None,bold=0,edge=.74,depth=6.,rng=None):
    """m points that together write a word or a number, h high; most of them lie on its edge"""
    rng=rng or np.random.default_rng(2027)
    F=ImageFont.truetype(FONTS+'Poppins-Regular.ttf',420);im=Image.new('L',(2600,640));d=ImageDraw.Draw(im);x=60
    for ch in tx:d.text((x,500),ch,font=F,fill=255,anchor='ls',stroke_width=bold);x+=d.textlength(ch,font=F)+34
    a=np.asarray(im).astype(np.float32)/255;e=np.abs(cv2.GaussianBlur(a,(0,0),1.2)-cv2.GaussianBlur(a,(0,0),2.6));o=[]
    for q,k in((e/e.sum(),int(m*edge)),(a/a.sum(),m-int(m*edge))):i=rng.choice(q.size,k,p=q.ravel()/q.sum());o.append(np.stack([i%q.shape[1]+rng.random(k),i//q.shape[1]+rng.random(k)],1))
    p=np.concatenate(o);ys,xs=np.nonzero(a>.5);cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2;s=h/(ys.max()-ys.min());q=np.stack([(p[:,0]-cx)*s,(cy-p[:,1])*s,rng.normal(0,depth,len(p))],1);return q[rng.permutation(len(q))]
def dots(p,p0,c,l,size=.0012,eye=(0,2.6,0)):
    """points of light as streaks: places now and a moment ago, colour (n,3), light (n,).  size: share of the distance, so far ones stay visible"""
    dz=np.linalg.norm(p-np.asarray(eye),axis=1);I=np.zeros((len(p),11));I[:,:3]=p;I[:,3:6]=np.where((np.abs(p-p0).max(1)<40)[:,None],p0,p);I[:,6]=size*dz;I[:,7:10]=c*np.asarray(l)[:,None];return I[l>.004]
def gather(p,B,x,C0,T,turns=.85,wide=1.25):
    """points fly from p to their place in a figure B (round C0), turning as they come.  x (n,) 0..1 for each; slow is beautiful: give them seconds"""
    x=np.clip(x,0,1);x=np.clip(x*x*x*(x*(x*6-15)+10),0,1);a=TAU*turns*(1-x)**1.5;r=1+wide*(1-x);c,s=np.cos(a),np.sin(a);w=np.stack([(B[:,0]*c-B[:,2]*s)*r,B[:,1]*(1+.5*(1-x)),(B[:,0]*s+B[:,2]*c)*r],1)+C0;return p*(1-x)[:,None]+w*x[:,None]+flow(p,T,.018)*np.sin(np.pi*x)[:,None]*13
# ------------------------------------------------ smoke and mist
def smoke_tex():
    f=BUILD+'smoke.npy'
    if not os.path.exists(f):
        from assets import field
        r=np.random.default_rng(3);y,x=np.mgrid[0:256,0:256].astype(np.float32)/127.5-1;o=[]
        for k in range(8):n=field(256,1.5,5,1.7,r)*.6+field(256,4,60,1.35,r)*.55;e=np.clip(1.08-np.hypot(x,y)*(1.08+.16*n),0,1);o.append(np.clip(e*e*(1.1+.75*n),0,2.))
        np.save(f,np.stack(o).astype(np.float32))
    return np.load(f)
