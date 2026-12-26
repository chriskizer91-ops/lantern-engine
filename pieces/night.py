"""NIGHT.  any other piece, hanging in the sky over the frozen lake: behind the mountains, mirrored in the ice, and lighting the village with its own light.

   python3 lantern.py piece night song.mp3 --set what=clock

wishes:  what=window     which piece hangs there.  or several, one after another: a list of acts as in programme.py
         where=K         the place: K the frozen lake (with mirror), E the valley from above, H the square, or any other letter that is open
         size=1.0        how big: 1 reaches from one side of the view to the other
         high=1.0        how high it hangs: lower than 1 sinks behind the mountains
         rise=0          1: it comes up from behind the mountains like a moon
         glow=1.0        how strongly it shines on the snow
         fireworks=0     from this second on, the drums set off fireworks as well (1 or true: from the biggest moment).  or a list of fireworks, written out.  some seconds after the last one the northern lights come up
         people=1        0 leaves the village empty
         hush=[a,b]      from second a to second b the village goes dark and the snow hangs still; at b everything comes back at once
         gather=[a,b]    from second a to second b the lamps of the village grow half as bright again
         view=[[t,x,y,zoom],…]   where the eye looks at second t: x and y -1..1, zoom 1 the whole picture, .5 half of it
         dawn=[a,b]      until second a the sky is the deep blue behind a frosted window, by second b it is this night's own.  for coming in through join='late'
         lean=[-.3,.3]   over the lake the camera steps sideways by this much.  [0,0] when a tree at the edge of a wide picture frays
         …               every other wish is passed on to the piece in the sky (midnight=62.5 for the clock)

   what you hear -> what you see:  whatever the piece in the sky does with the song, and the whole valley answers in its colours; the great tree breathes on the beat"""
from kit import *
import importlib
MINE=('what','where','size','high','rise','glow','fireworks','people','canvas','soft','hush','gather','view','lean','dawn')
ROUND=('window','clock','sand')                                    # these are drawn on a square
DISC=('window','clock')                                            # and these are cut out round, like a moon, with a thin metal rim
def edge(name,W,H,f=None):
    """how a guest ends: round and soft, or a square that fades"""
    x,y=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32)*W/min(W,H),np.linspace(-1,1,H,dtype=np.float32)*H/min(W,H))
    if name in DISC:m=np.clip((.935-np.hypot(x,y))/(f or .02),0,1)
    else:g=f or (.16 if W==H else .34);e=lambda v,k:np.clip((k-np.abs(v))/(g*k),0,1);m=e(x,W/min(W,H))*e(y,H/min(W,H))
    return (m*m*(3-2*m))[...,None]
def rim(name,W,H):
    """a round guest is a thing that hangs there and not a hole in the sky: light on its brass rim, and a breath of light in the air around it"""
    if name not in DISC:return 0.
    x,y=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32)*W/min(W,H),np.linspace(-1,1,H,dtype=np.float32)*H/min(W,H));r=np.hypot(x,y);w=max(.0055,1.1/min(W,H));b=np.exp(-((r-.925)/w)**2)*(.40+.60*np.clip(-x*.6-y*.8,0,1))+.35*np.exp(-((r-.905)/(w*.6))**2);h=np.where(r>.93,np.clip((1-r)/.07,0,1)**2,0)*.10
    return b[...,None]*f32([1.,.72,.42])*.27+h[...,None]*f32([.55,.6,.8])*.5
AT=dict(K=(16.,15.),E=(17.,13.),H=(36.,17.),A=(24.,17.),B=(18.,16.),C=(27.,17.),D=(16.,16.))     # how high over the horizon the middle hangs, and half how high it is (degrees): a moon far too big, half behind the trees
VIEW=dict(K=[(0,-.40,.60),(0,-.05,.92),(0,.0,.985)],E=[(.04,.05,.70),(0,.16,.90),(0,.24,.98)],H=[(0,-.05,.70),(0,.16,.92),(0,.22,.98)])
def engine(W,H):
    """the old engine draws in one size only, chosen when it is loaded.  here it is told again"""
    import paths;paths.OW,paths.OH=W,H;import stagehand,fireworks,light;En=importlib.import_module('engine')
    for m in(paths,En,light,fireworks,stagehand):
        if getattr(m,'OW',0)!=W or getattr(m,'OH',0)!=H:m.OW,m.OH=W,H
    b=fireworks.BU.get('out')
    if b is not None and b.shape[:2]!=(H,W):fireworks.BU.clear();En.BUF.clear();light._T.clear()
    return stagehand,fireworks,En
class Night(Piece):
    name='night';plain='any other piece in the sky over the winter village, mirrored in the ice (what=window, clock, sand …)';eye=dict(ex=1.2,bloom=.45,sat=1.10,toe=.10,grain=.008,vig=.22)
    def begin(s):
        g=s.how.get;s.what=g('what','window');several=isinstance(s.what,(list,tuple));names=[q['piece'] for q in s.what] if several else [s.what];s.words_=names[-1]=='sparks';square=all(q in ROUND for q in names);s.n=str(g('where','K'));s.size=float(g('size',1.));s.shine=float(g('glow',1.))
        if 'night' in names:raise SystemExit('night cannot hang in its own sky')
        import paths
        if not os.path.exists(f'{paths.READY}/{s.n}_al.npy'):raise SystemExit(f'the place {s.n} is not open yet:  sh setup.sh {s.n}')
        # the picture that hangs in the sky is drawn on its own canvas
        a=(1.,1.) if g('canvas','square' if square or s.H_>s.W else 'wide')=='square' else (16/9,1.);side=int(min(max(s.W,s.H_),1.35*min(s.W,s.H_))*(.72 if a[0]==1 else .56)*min(s.size,1.4))//2*2;s.cw,s.ch=int(side*a[0])//2*2,side
        if several:
            from programme import Programme
            class Sky(Programme):                                                              # each guest is cut to its own shape before they are joined
                def act(q,i):
                    if i not in q.live:n=q.acts[i]['piece'];o=super().act(i);k=q.acts[i].get('gain',1.);m=edge(n,s.cw,s.ch,g('soft'))*k;add=rim(n,s.cw,s.ch)*k;f=o.light;o.light=lambda T:f(T)*m+add
                    return q.live[i]
                def cover(q,T):
                    """how much of the sky is hidden by round, solid guests"""
                    return sum(s.disc*(ss(k['a']-k['over']/2-.001,k['a']+k['over']/2,T) if i else 1.)*(1-(ss(q.acts[i+1]['a']-q.acts[i+1]['over']/2,q.acts[i+1]['a']+q.acts[i+1]['over']/2,T) if i+1<len(q.acts) else 0.)) for i,k in enumerate(q.acts) if k['piece'] in DISC)
            s.sky=Sky(s.H,[{'a':s.a,'b':s.b,**q} for q in s.what],s.cw,s.ch,s.seed);s.guest=None
        else:s.guest=make(s.what,s.H,s.cw,s.ch,s.a,s.b,s.seed,**{k:v for k,v in s.how.items() if k not in MINE});s.edge=edge(s.what,s.cw,s.ch,g('soft'));s.rim=rim(s.what,s.cw,s.ch)
        s.disc=edge('clock',s.cw,s.ch)*.93
        s.hush=[float(q) for q in g('hush')] if g('hush') else None;s.gather=[float(q) for q in g('gather')] if g('gather') else None
        S,F,En=engine(s.W,s.H_);M=dict(s.H.M);fw=g('fireworks',0);cue=[]
        if isinstance(fw,(list,tuple)):cue=sorted([dict(q) for q in fw],key=lambda q:q['t'])
        elif fw:
            import choreo;t0=s.H.biggest() if fw in(1,True) else float(fw);cue=[q for q in choreo.Show(M,s.seed).Q if q['t']>=t0-.02 and q['t']<s.b]
        s.cue=cue;s.calm=max([q['t'] for q in cue],default=1e9);s.shows={};s.film=S.Film(cue,s.b+1.,None,FPS);s.keep=None
        if not g('people',1):s.film.crowd=[]
        d=s.b-s.a;V=VIEW.get(s.n,[(0,0,.80),(0,.05,.92),(0,.08,.97)]);V=[(0,mix(V[2][1],V[0][1],.30),mix(V[2][2],V[0][2],.34)),*V[1:]] if s.words_ else V;t1=min(.30*d,9.);K=[(0,V[0]),(t1,V[1]),(d,V[2])] if not g('view') else [(float(q[0])-s.a,tuple(float(x) for x in q[1:4])) for q in g('view')];add=lambda f,sc,t,T:s.hang(f,sc,T)
        if s.n=='K':s.film.lake(s.a,s.b+1,K,*g('lean',(-.3,.3)),extra=add)
        elif s.n=='H':s.film.square(s.a,s.b+1,K,extra=add)
        elif s.n=='E':s.film.valley(s.a,s.b+1,K,extra=add)
        else:
            def g_(f,sc,t,T):f.I=dict(night=.5,aur=.7,L1=1.,L2=1.,L3=1.,lamps=1.,cabin=1.,cab2=1.,house=1.,chapel=1.,tree=.6,village=.9);f.view=S.lerpk(K,t);f.lean=(mix(-.05,.05,t/d),0);f.focus=1/14.;f.snow=600;f.ex=S.auto_ex(sc,f.I,.85);add(f,sc,t,T)
            s.film.shot(s.n,s.a,s.b+1,g_)
    def rehearse(s,until=None,say=None):
        if s.guest is not None:s.guest.rehearse(until,say)
        else:s.sky.rehearse()
    def hang(s,f,sc,T):
        """called while a place is being lit: put the guest behind everything, and let it shine"""
        s.keep=f;el,wide=AT.get(s.n,(22.,16.));el+=(3.6 if s.H_>s.W else -.4)*s.words_;wide*=.84 if s.words_ and s.W>s.H_ else 1.
        if s.guest is None:L,e=s.sky.light(T);L=np.minimum(L*(e['ex']*(1-.5*e['vig'])),6.)
        else:e=s.guest.eye_at(T);L=np.minimum(s.guest.light(T)*(e.get('ex',1.)*(1-.5*e.get('vig',0.))),6.)*s.edge+s.rim
        up=float(s.how.get('high',1.))*el;r=float(s.how.get('rise',0.))
        if r:up-=r*(el+14)*(1-ss(0,1,(T-s.a)/(.55*(s.b-s.a))))
        fw=-sc.R[2];h0=math.atan2(fw[0],fw[1]);D=6000.;er=math.radians(up);d=np.array([math.sin(h0)*math.cos(er),math.cos(h0)*math.cos(er),math.sin(er)]);rt=np.array([math.cos(h0),-math.sin(h0),0.]);u=np.cross(rt,d);hh=D*math.tan(math.radians(wide))*s.size;hw=hh*s.cw/s.ch;c=np.asarray(sc.cam,float)+d*D
        f.deep=list(getattr(f,'deep',[]))+[behind(np.dstack([L/max(f.ex,.1),np.broadcast_to(np.asarray(s.sky.cover(T) if s.guest is None else s.disc if s.what in DISC else 0.,np.float32),(*L.shape[:2],1))]),c,rt,u,hw,hh)]
        # three beams of light on the valley: from the left, the middle and the right of the picture
        q=cv2.resize(L,(24,12),interpolation=cv2.INTER_AREA);z=np.stack([q[:,:9].mean((0,1)),q[:,7:17].mean((0,1)),q[:,15:].mean((0,1))]);f.flash=np.asarray(z*np.array([1.,1.15,1.])[:,None]*11.*s.shine);f.aur*=mix(.35,1.7,ss(s.calm+2,s.calm+9,T));f.star*=.8
        if s.how.get('dawn'):p,q=s.how['dawn'];k=ss(p,q,T);f.flash=f.flash*k;f.aur*=k;f.fog*=k;f.zen,f.hor,f.haze=[np.asarray(z)*(np.array([.38,.61,.81])*(1-k)+k) for z in(f.zen,f.hor,f.haze)]
        i,p=s.H.beat(T)
        if 'tree' in f.I:f.I['tree']=np.asarray(f.I['tree'])*(1+.5*s.H.power(T)*math.exp(-p*s.H.one/.24))
        f.snowamb=tuple(np.asarray(f.snowamb)*.7)
        if s.gather:k=1+.5*ss(*s.gather,T);f.I={n:np.asarray(v)*(1. if n in('night','aur') else k) for n,v in f.I.items()};f.halo=k
        if s.hush:
            a,b=s.hush;w=ss(a-.02,a+.08,T)*(1-ss(b-.04,b+.05,T));u=min(max(T-a,0),b-a);f.snowt=T-max(u-.3,0)-min(u,.3)**2/.6                      # the snow slows down, hangs, and goes on from there
            if w>0:f.I={k:np.asarray(v)*(1-(.70 if k in('night','aur') else .985)*w) for k,v in f.I.items()};f.spr=[[*q[:4],*[c*(1-.97*w) for c in q[4:7]],*q[7:]] for q in f.spr];f.aur*=1-.9*w;f.star*=1-.35*w;f.halo=getattr(f,'halo',1.)*(1-.97*w);f.walkgain*=1-.85*w;f.snowamb=tuple(np.asarray(f.snowamb)*(1-.55*w));f.zen,f.hor,f.haze=[tuple(np.asarray(q)*(1-.62*w)) for q in(f.zen,f.hor,f.haze)]
    def light(s,T):
        S,F,En=engine(s.W,s.H_)
        if F.NOW.get('cues') is not s.cue:F.NOW.update(cues=s.cue,elk=None);F.SHOWS.clear();F.SHOWS.update(s.shows)
        s.film.picture(T);s.shows=dict(F.SHOWS);o=F.BU['out'];return np.maximum(np.nan_to_num(o[...,:3]),0)*np.float32(s.keep.ex*.62)
def behind(img,c,rt,up,hw,hh):
    """light on a flat sheet far away: covered by trees and peaks, and once more upside down in the ice"""
    K=np.array([c-rt*hw+up*hh,c+rt*hw+up*hh,c+rt*hw-up*hh,c-rt*hw-up*hh])
    def lay(sc,v,W,H,mirror):
        En=importlib.import_module('engine');X=K.copy()
        if mirror:X[:,2]=-X[:,2]
        import fireworks as F;u=np.zeros((4,4),np.float32);F.C.project(sc.h,P(v),W,H,4,P(f32(X)),P(u))
        if (u[:,2]<=0).any():return None
        h,w=img.shape[:2];return cv2.warpPerspective(img,cv2.getPerspectiveTransform(f32([[0,0],[w,0],[w,h],[0,h]])-.5,u[:,:2]-.5),(W,H),flags=cv2.INTER_LINEAR)
    def go(sc,v,t,out,zo,ice):
        H,W=out.shape[:2];L=lay(sc,v,W,H,False)
        if L is not None:open_=1-np.clip(out[...,3:4],0,1);out[...,:3]=out[...,:3]*(1-open_*np.maximum(np.clip(L[...,:3].max(-1,keepdims=True)*9,0,.75),L[...,3:4]))+L[...,:3]*open_
        if ice is None:return None
        def mirror(r):
            M=lay(sc,v,W//2,H//2,True)
            if M is not None:r+=M[...,:3]*.95
        return mirror
    return go
PIECE=Night
