"""NIGHT.  any other piece, hanging in the sky over the frozen lake: behind the mountains, mirrored in the ice, and lighting the village with its own light.

   python3 lantern.py piece night song.mp3 --set what=clock

wishes:  what=window     which piece hangs there
         where=K         the place: K the frozen lake (with mirror), E the valley from above, H the square, or any other letter that is open
         size=1.0        how big: 1 reaches from one side of the view to the other
         high=1.0        how high it hangs: lower than 1 sinks behind the mountains
         rise=0          1: it comes up from behind the mountains like a moon
         glow=1.0        how strongly it shines on the snow
         fireworks=0     from this second on, the drums set off fireworks as well (1 or true: from the biggest moment)
         people=1        0 leaves the village empty
         …               every other wish is passed on to the piece in the sky (midnight=62.5 for the clock)

   what you hear -> what you see:  whatever the piece in the sky does with the song, and the whole valley answers in its colours; the great tree breathes on the beat"""
from kit import *
import importlib
MINE=('what','where','size','high','rise','glow','fireworks','people','canvas','soft')
ROUND=('window','clock','sand')                                    # these are drawn on a square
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
    name='night';plain='any other piece in the sky over the winter village, mirrored in the ice (what=window, clock, sand …)';eye=dict(ex=1.2,bloom=.45,sat=1.10,toe=.055,grain=.008,vig=.22)
    def begin(s):
        g=s.how.get;s.what=g('what','window');s.n=str(g('where','K'));s.size=float(g('size',1.));s.shine=float(g('glow',1.))
        if s.what=='night':raise SystemExit('night cannot hang in its own sky')
        import paths
        if not os.path.exists(f'{paths.READY}/{s.n}_al.npy'):raise SystemExit(f'the place {s.n} is not open yet:  sh setup.sh {s.n}')
        # the picture that hangs in the sky is drawn on its own canvas
        a=(1.,1.) if g('canvas','square' if s.what in ROUND or s.H_>s.W else 'wide')=='square' else (16/9,1.);side=int(min(max(s.W,s.H_),1.35*min(s.W,s.H_))*(.72 if a[0]==1 else .56)*min(s.size,1.4))//2*2;s.cw,s.ch=int(side*a[0])//2*2,side
        s.guest=make(s.what,s.H,s.cw,s.ch,s.a,s.b,s.seed,**{k:v for k,v in s.how.items() if k not in MINE})
        x,y=np.meshgrid(np.linspace(-1,1,s.cw,dtype=np.float32),np.linspace(-1,1,s.ch,dtype=np.float32));f=float(g('soft',.16 if a[0]==1 else .34));e=lambda v:np.clip((1-np.abs(v))/f,0,1);m=e(x)*e(y);s.edge=(m*m*(3-2*m))[...,None]
        S,F,En=engine(s.W,s.H_);M=dict(s.H.M);fw=g('fireworks',0);cue=[]
        if fw:
            import choreo;t0=s.H.biggest() if fw in(1,True) else float(fw);cue=[q for q in choreo.Show(M,s.seed).Q if q['t']>=t0-.02 and q['t']<s.b]
        s.cue=cue;s.shows={};s.film=S.Film(cue,s.b+1.,None,FPS);s.keep=None
        if not g('people',1):s.film.crowd=[]
        d=s.b-s.a;V=VIEW.get(s.n,[(0,0,.80),(0,.05,.92),(0,.08,.97)]);V=[(0,mix(V[2][1],V[0][1],.30),mix(V[2][2],V[0][2],.34)),*V[1:]] if s.what=='sparks' else V;t1=min(.30*d,9.);K=[(0,V[0]),(t1,V[1]),(d,V[2])];add=lambda f,sc,t,T:s.hang(f,sc,T)
        if s.n=='K':s.film.lake(s.a,s.b+1,K,-.3,.3,extra=add)
        elif s.n=='H':s.film.square(s.a,s.b+1,K,extra=add)
        elif s.n=='E':s.film.valley(s.a,s.b+1,K,extra=add)
        else:
            def g_(f,sc,t,T):f.I=dict(night=.5,aur=.7,L1=1.,L2=1.,L3=1.,lamps=1.,cabin=1.,cab2=1.,house=1.,chapel=1.,tree=.6,village=.9);f.view=S.lerpk(K,t);f.lean=(mix(-.05,.05,t/d),0);f.focus=1/14.;f.snow=600;f.ex=S.auto_ex(sc,f.I,.85);add(f,sc,t,T)
            s.film.shot(s.n,s.a,s.b+1,g_)
    def hang(s,f,sc,T):
        """called while a place is being lit: put the guest behind everything, and let it shine"""
        s.keep=f;el,wide=AT.get(s.n,(22.,16.));words_=s.what=='sparks';el+=(3.6 if s.H_>s.W else -.4)*words_;wide*=.84 if words_ and s.W>s.H_ else 1.;e=s.guest.eye_at(T);L=np.minimum(s.guest.light(T)*(e.get('ex',1.)*(1-.5*e.get('vig',0.))),6.)*s.edge
        up=float(s.how.get('high',1.))*el;r=float(s.how.get('rise',0.))
        if r:up-=r*(el+14)*(1-ss(0,1,(T-s.a)/(.55*(s.b-s.a))))
        fw=-sc.R[2];h0=math.atan2(fw[0],fw[1]);D=6000.;er=math.radians(up);d=np.array([math.sin(h0)*math.cos(er),math.cos(h0)*math.cos(er),math.sin(er)]);rt=np.array([math.cos(h0),-math.sin(h0),0.]);u=np.cross(rt,d);hh=D*math.tan(math.radians(wide))*s.size;hw=hh*s.cw/s.ch;c=np.asarray(sc.cam,float)+d*D
        f.deep=list(getattr(f,'deep',[]))+[behind(L/max(f.ex,.1),c,rt,u,hw,hh)]
        # three beams of light on the valley: from the left, the middle and the right of the picture
        q=cv2.resize(L,(24,12),interpolation=cv2.INTER_AREA);z=np.stack([q[:,:9].mean((0,1)),q[:,7:17].mean((0,1)),q[:,15:].mean((0,1))]);f.flash=np.asarray(z*np.array([1.,1.15,1.])[:,None]*11.*s.shine);f.aur*=.35;f.star*=.8
        i,p=s.H.beat(T)
        if 'tree' in f.I:f.I['tree']=np.asarray(f.I['tree'])*(1+.5*s.H.power(T)*math.exp(-p*s.H.one/.24))
        f.snowamb=tuple(np.asarray(f.snowamb)*.7)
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
        if L is not None:open_=1-np.clip(out[...,3:4],0,1);out[...,:3]=out[...,:3]*(1-open_*np.clip(L.max(-1,keepdims=True)*9,0,.75))+L*open_
        if ice is None:return None
        def mirror(r):
            M=lay(sc,v,W//2,H//2,True)
            if M is not None:r+=M[...,:3]*.95
        return mirror
    return go
PIECE=Night
