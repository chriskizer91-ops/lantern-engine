"""everything that lives and changes in the flight: light from morning to night, fish, the moth, dust, words. seconds are film time."""
from rig import *
from PIL import Image,ImageDraw,ImageFont
import seg5
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def lerp(a,b,k):return tuple(np.asarray(a,float)*(1-k)+np.asarray(b,float)*k)
def along(T,keys):
    """numbers or places that change with time, softly: keys (t, value)"""
    t=[k[0] for k in keys];v=A([k[1] for k in keys],float);i=int(np.clip(np.searchsorted(t,T,side='right')-1,0,len(t)-2));k=float(ss(t[i],t[i+1],T));return v[i]*(1-k)+v[i+1]*k
class Stage(seg5.Night):
    def __init__(s,C=(),name='way'):
        s.G=G=open_place(C,name);s.w=w=G['w'];s.MORN=G['MORN'];s.F=G['F'];s.moth=w.moth;G['clean']();s.water=G['water'];s.grade=G['grade'];s.velvet=G['velvet'];s.join=G['join']
        s.c0=A([-.378,.245,.764]);s.n0=A([.068,0,.998]);s.n0/=np.linalg.norm(s.n0);s.s0=A([s.n0[2],0,-s.n0[0]]);s._stair();r=np.random.default_rng(5);s.r=r;s.motes=None
    # ---- the velvet fungus on the root, always there
    def _stair(s):
        w,c0,n0,s0=s.w,s.c0,s.n0,s.s0;L=[];s.shelf=[]
        for (dx,dy,R,sd) in((-.010,-.045,.064,1),(.030,.018,.058,2),(-.022,.075,.046,3),(.018,.118,.034,4)):
            at=c0+s0*dx+A([0,dy,0]);o=w.probe([at+n0*.16],-n0)[0];p_=o[:3].astype(float) if 0<o[6]<.3 else at;L.append(s.velvet(p_-n0*.006,n0,R*1.12,sd,hairs=9000));s.shelf.append((p_+n0*.004-A([0,.004,0]),R))
        s.stair=s.join(*L)
    # ---- light through the day. (sun colour, sky, ground, haze colour, haze, sun direction, gains sun sky glow, exposure)
    def light(s,T):
        w=s.w;M=s.MORN;N=WD.MOODS['night'];g=float(ss(86.6,88.6,T)*(1-ss(95.5,101,T)));sh=float(ss(82.4,84.4,T)*(1-ss(86.9,88.5,T)));n=float(ss(96,103,T))      # g: golden hour, sh: cool shade before the light comes, n: night
        sunc=lerp(lerp(M['sunc'],(44,26,9),g),N['sunc'],n);sky=lerp(M['sky'],N['sky'],n);gnd=lerp(M['gnd'],N['gnd'],n);fog=lerp(lerp(M['fogc'],(.42,.27,.23),g),N['fogc'],n);sig=M['sig']*(1-n)+N['sig']*n+.004*g
        d=lambda v:A(v,float)/np.linalg.norm(v);sun=d(M['sun'])*(1-n)+d(N['sun'])*n;w.mood('morning',**{**M,'sun':tuple(sun),'sunc':sunc,'sky':sky,'gnd':gnd,'fogc':fog,'sig':sig,'g':.60+.16*g+.1*n});w.gain(0,(1-.45*n)*(1-.55*sh));w.gain(1,1-.20*sh);w.gain(2,(.55+.35*n+.2*g)*(1-.3*sh)*(1+s.beat(T)+.35*s.swell(T,93.15,.8,2.4)))
        hi=float(ss(20.4,22.3,T)*(1-ss(24.8,29.0,T)));w.S.sig=sig*(1-.65*hi);ex=(1.2*(1-n)+2.3*n)*(1-.14*float(1-ss(20.4,21.8,T)))*(1+.35*hi)*(1+.55*float(ss(74.1,75.5,T)*(1-ss(78.6,80.4,T))))*(1+.08*max(s.swell(T,q,.6,1.8) for q in(44.3,52.5,64.6)))*(1-.22*float(ss(56.8,58.2,T)*(1-ss(60.6,63.,T))))      # looking down from the treetops; the back of the tree
        return s.night(T,n,ex)
    @staticmethod
    def swell(T,at,up,down):
        """rises softly before a moment, is 1 on it, sinks again"""
        return float(ss(at-up,at,T)*(1-ss(at,at+down,T)))
    def sun_on_fungus(s,T):
        """the low sun that reaches the shelves one after another at 85.2, 86.0, 86.8, 87.8 (a lamp far off, warm)"""
        a,e=math.radians(s.LA),math.radians(s.LE);v=s.n0*math.cos(a)*math.cos(e)-s.s0*math.sin(a)*math.cos(e)+A([0,math.sin(e),0]);LP=s.c0+A([0,.03,0])+v*1.2;k=float(ss(84.3,85.0,T)*(1-ss(92,96,T)));return LP,k
    SPO=.24
    LA,LE=-20,26
    CLIMB=[(84.5,.12),(85.25,.232),(85.5,.236),(86.05,.292),(86.3,.296),(86.85,.340),(87.1,.346),(87.9,.52)]
    def shade(s,T):
        """a dark card between lamp and stair whose lower edge rises: the light climbs shelf by shelf"""
        if not 84.<T<87.95:return None
        LP,_=s.sun_on_fungus(T);y=float(PchipInterpolator(*zip(*s.CLIMB))(np.clip(T,84.5,87.9)));m=s.c0+(LP-s.c0)*.42;f=.58;ax=np.cross([0,1.,0],LP-s.c0);ax/=np.linalg.norm(ax);n=81;x=np.linspace(-.40,.40,n);base=LP[1]+(y-LP[1])*f;ed=base+.006*np.sin(x*31+1)+.004*np.sin(x*83);P=np.concatenate([A([m[0],0,m[2]])+x[:,None]*ax+ed[:,None]*A([0,1.,0]),A([m[0],0,m[2]])+x[:,None]*ax+(base+.5)*A([[0,1.,0]])]);o=np.zeros((2*n,12),np.float32);d=(LP-s.c0)/np.linalg.norm(LP-s.c0);o[:,:3]=P;o[:,3:6]=d;o[:,6:9]=.004;o[:,9]=.95;i=np.arange(n-1);return o,np.concatenate([np.stack([i,i+1,i+n],1),np.stack([i+1,i+n+1,i+n],1)]).astype(np.uint32)
    # ---- fish: they hold their place against the stream and swim a little. asleep at night
    SCHOOL=[(.93,-.035,1.62,170,9,.095),(1.02,-.055,1.50,176,7,.085),(1.10,-.045,1.34,165,12,.09),(.90,-.075,1.28,182,8,.08),(.98,-.09,1.12,172,11,.075),(1.14,-.05,1.02,178,13,.08),(.86,-.05,.98,168,10,.085)]
    SHOAL=[(.965,-.048,1.650,-8,9,.092),(1.035,-.066,1.585,7,7,.074),(.915,-.062,1.590,10,12,.084),(.895,-.037,1.695,-9,8,.080),(.850,-.078,1.650,4,11,.074),(.950,-.092,1.530,-10,13,.068),(.995,-.030,1.765,8,10,.072),(.835,-.045,1.520,6,9,.078),(.955,-.104,1.735,-4,8,.064),(.880,-.055,1.800,3,7,.076),(.790,-.062,1.740,-6,12,.072)]
    def shoal(s,T):
        L=[];shy=float(ss(40.05,40.45,T)*(1-ss(40.9,43.4,T)));go=float(ss(47.2,48.5,T))**1.6
        for i,(x,y,z,yaw,k,sz) in enumerate(s.SHOAL):
            q=i*1.7;f=.75+.5*((i*7)%11)/11;v=1+1.1*shy+1.3*go;turn=along(T,[(40,-14.),(47.5,17.)])       # the whole shoal turns a little with us
            p_=A([x+.012*math.sin(T*.55*f+q)-.045*shy-.10*go,y+.006*math.sin(T*.8*f+2*q)-.012*shy,z+.028*math.sin(T*.37*f+q*2.1)+.05*shy*f+.38*go*f])
            L.append(s.F.at(k,p_,math.radians(yaw+turn+5*math.sin(T*.5*f+q)-16*shy),pitch=.05*math.sin(T*.7*f+q),size=sz,bend=.34*v**.5*math.sin(T*6.6*f+q+5*shy+9*go)))
        return s.F.put(L)
    def school(s,T):
        if T<60:return s.shoal(T)
        L=[];calm=float(ss(97,104,T))
        if T>98:return s.asleep(T)
        for i,(x,y,z,yaw,k,sz) in enumerate(s.SCHOOL):
            q=i*1.7;a=.035*(1-.8*calm);p_=A([x+a*math.sin(T*.7+q),y+.012*math.sin(T*.9+2*q)-.018*calm,z+a*1.3*math.sin(T*.43+q*2.1)]);L.append(s.F.at(k,p_,math.radians(yaw+9*math.sin(T*.6+q)*(1-calm)),pitch=.05*math.sin(T*.8+q),size=sz,bend=(.10+.42*(1-calm))*math.sin(T*(7.5-4*calm)+q)))
        return s.F.put(L)
    # ---- the moth: rests on the honeysuckle, then leads the way. keys (t, place); flap .1 open … 1.2 up
    PERCH=(-.115,.918,2.055)
    MOTH=[(46,PERCH),(56.5,PERCH),(57.4,(-.205,.932,1.985)),(58.3,(-.36,.775,1.86)),(59.1,(-.49,.630,1.83)),(60.0,(-.62,.535,1.875)),(61.0,(-.80,.49,1.90)),(63.2,(-1.20,.45,1.93)),(64.8,(-1.42,.47,1.95)),(66.4,(-1.68,.55,1.70)),(68.2,(-1.72,.74,1.22)),(69.7,(-1.35,.97,1.02)),(70.8,(-1.28,1.04,.90)),(71.7,(-.54,1.22,.29)),(72.6,(-.30,1.60,-.90)),(73.7,(-1.21,2.24,-1.66)),(75.,(-2.77,3.62,-.96)),(78.4,(-2.62,2.74,.70)),(79.3,(-2.65,2.17,.25)),(80.1,(-2.09,1.56,.96)),(80.9,(-.51,1.10,1.40)),(81.5,(1.03,1.,.95))]
    def moth_at(s,T):
        m=s.MOTH
        if not m[0][0]<=T<=m[-1][0]:return None
        f=PchipInterpolator([k[0] for k in m],A([k[1] for k in m]));p_=f(T);v=f(min(T+.08,m[-1][0]))-f(max(T-.08,m[0][0]));fly=min(np.linalg.norm(v)/.16/.12,1.)
        b=math.sin(T*2*math.pi*3.1);near=1-.62*float(1-ss(60,62,T));p_=p_+A([.02*math.sin(T*5.1),.028*b,.02*math.cos(T*4.3)])*fly*near
        if T<58:      # at rest: back to the lens, wings breathing; opened wide at 56.4, the first stroke lifts it at 56.5
            c0=A([.06,1.04,1.70]);z=A(s.PERCH)-c0;z/=np.linalg.norm(z);u0=A([0,.62,0])-z*.75;u0/=np.linalg.norm(u0);h0=z*.6+A([.04,.8,0]);h0-=u0*(h0@u0);h0/=np.linalg.norm(h0);k=float(ss(56.45,57.3,T));vn=v/(np.linalg.norm(v)+1e-9);hd=h0*(1-k)+(vn+A([0,.35,0]))*k;up=u0*(1-k)+A([0,1.,0])*k
            fl=.40+.07*math.sin(T*1.25);op=float(ss(55.4,56.4,T));fl=fl*(1-op)+.10*op;w1=float(ss(56.4,56.75,T));b1=math.sin((T-56.45)*2*math.pi*3.1);return s.moth.real(p_,hd,up,fl*(1-w1)+(.50+.62*b1)*w1,1.15)
        head=v/(np.linalg.norm(v)+1e-9);up=A([0,1.,0]);return s.moth.real(p_,head+A([0,.35,0])*fly,up,.45+.75*b if fly>.3 else .35+.04*math.sin(T*1.3),1.15)
    # ---- specks: dust in the air near the lens (always), spores from the shelves, gold in the beams
    def specks(s,T,cam_):
        out=[];e=A(cam_[:3],float);under=e[1]<.025;LP,k=s.sun_on_fungus(T)
        if s.motes is None:s.motes=s.r.random((9000,4))
        B=2.4;q=s.motes[:,:3]*B+(A([.05,-.03,.04]) if not under else A([.012,-.004,-.05]))*T+.05*np.sin(T*.5+s.motes[:,3:]*40);q=np.mod(q-e+B/2,B)-B/2+e;out.append((q,.035*(1-.6*float(ss(98,104,T)))*np.ones(len(q)),None if not under else 'water'))
        if k>.01 or 83<T<101:
            r=np.random.default_rng(3);n=260000;i=r.integers(0,4,n);a=(r.random(n)-.5)*2.6;P0=A([p_ for p_,_ in s.shelf])[i];R=A([b for _,b in s.shelf])[i];d=np.sqrt(.25+.75*r.random(n))*R*.95;u=(r.random(n)+(T-80)*.10)%1.;h=u**1.15*.30;kk=(h/.30)**1.15;w1=2*np.pi*(h/.16+i*.37-T*.22);st=.30+.70*np.clip(np.sin(a*5.2+1.1*i+1.6*np.sin(w1*.6+i))*.5+.5+.25*np.sin(a*11+T*.5),0,1)**1.6
            p_=P0+(d*np.cos(a))[:,None]*s.n0+(d*np.sin(a))[:,None]*s.s0+(np.sin(w1+a*1.3)*.045*kk+.07*kk)[:,None]*s.s0+((np.cos(w1*.8+a)*.040+.035)*kk)[:,None]*s.n0+(-h)[:,None]*A([0,1.,0])+r.normal(size=(n,3))*(.0012+.010*kk)[:,None];lit=s.w.sees(p_,np.broadcast_to(LP,p_.shape))>.999;out.append((p_[lit],s.SPO*k*st[lit]*np.minimum(1,u[lit]*12)*(1-u[lit])**.8,'spore'))
        g=s.golden(T)
        if g>.01:
            r=np.random.default_rng(5);n=400000;B=A([5.8,2.5,6.8]);lo=A([-2.6,.03,-3.2]);Q=r.random((n,3))*B;f=r.random((n,1))*6.28;Q=np.mod(Q+s.wind(T)+.03*np.concatenate([np.sin(T*.5+f),np.cos(T*.4+f*2),np.sin(T*.45+f*3)],1),B)+lo;K=s.sunny(Q)*r.random(n)**5;m=K>.02;out.append((Q[m],s.GOLD[0]*g*(1+1.6*float(ss(92.8,93.6,T)*(1-ss(94.5,97.5,T))))*K[m],'gold'))
        return out
    GOLD=[.30,4.4]
    def wind(s,T):
        """how far the air has drifted: a slow stir, then the breath of the blow at 93 that runs down the creek"""
        t=np.linspace(92.6,max(T,92.6),60);return A([-.02,.015,-.03])*(T-88)+A([.10,.03,-1.])*float(np.trapezoid(.85*ss(92.8,93.7,t)*(1-ss(94.2,98.5,t)),t))
    def golden(s,T):return float(ss(87.2,89.2,T)*(1-ss(95.,100.5,T)))
    def sunny(s,Q):
        """how much sun falls through the gaps in the leaves to a place in the air (0..1): parallel beams, each made of several soft gaps"""
        if not hasattr(s,'_g'):
            S=A(s.MORN['sun'],float);S/=np.linalg.norm(S);U=np.cross(S,[0,1,0]);U/=np.linalg.norm(U);V=np.cross(S,U);r=np.random.default_rng(11);n=512;y,x=np.meshgrid(*[(np.arange(n)+.5)/n*8-4]*2,indexing='ij');G=np.zeros((n,n))
            for _ in range(30):
                a,b,R=r.uniform(-3.6,3.6),r.uniform(-3.6,3.6),r.uniform(.10,.26);h=np.zeros((n,n));am=r.uniform(.45,1.)
                for _ in range(5):p_,q_,c=a+r.normal()*R*.55,b+r.normal()*R*.55,R*r.uniform(.25,.6);h=np.maximum(h,np.clip(1.5-((x-p_)**2+(y-q_)**2)/c**2,0,1))
                G=np.maximum(G,h*am)
            s._g=(cv2.GaussianBlur(G.astype(np.float32),(0,0),1.6),U,V)
        G,U,V=s._g;m=lambda a:((np.clip(a,-3.98,3.98)+4)/8*512-.5).astype(np.float32);q=cv2.remap(G,m(Q@U).reshape(1,-1) if len(Q)<32000 else m(Q@U).reshape(-1,s._w),m(Q@V).reshape(1,-1) if len(Q)<32000 else m(Q@V).reshape(-1,s._w),cv2.INTER_LINEAR);return q.ravel()
    _w=1000
    def beams(s,x,cam_,T):
        """the gold haze: walk along each line of sight and add up the sunny air"""
        g=s.golden(T)
        if g<.01:return x
        H,W=x.shape[:2];e,X,Y,Z=[A(cam_[i:i+3],float) for i in(0,3,6,9)];tw=float(cam_[12]);gw,gh,N=200,112,30;u,v=np.meshgrid((np.arange(gw)+.5)/gw*2-1,1-(np.arange(gh)+.5)/gh*2);D_=(Z+(u*tw)[...,None]*X+(v*tw*H/W)[...,None]*Y).reshape(-1,3);D_/=np.linalg.norm(D_,axis=1,keepdims=True);t=s.w.probe(np.broadcast_to(e,D_.shape),D_)[:,6];t=np.where(t>0,t,7.);t=np.minimum(t,7.);k=(np.arange(N)+.5)/N;k=k**1.5;dk=np.gradient(k);j=(np.random.default_rng(1).random(len(D_))-.5)*.9/N
        q=np.clip(k[None]+j[:,None],0,1)*t[:,None];Q=e+D_[:,None]*q[...,None];F_=s.sunny(Q.reshape(-1,3)).reshape(q.shape);R=Q-s.wind(T)*1.2;tex=.74+.26*np.sin(R@A([5.1,3.3,4.7])+1.8*np.sin(R@A([3.1,-6.9,2.2]))+2*np.sin(R@A([-3.7,4.8,5.6])));I=(F_*tex*np.exp(-.12*q)*dk[None]).sum(1)*t
        sun=A(s.MORN['sun'],float);sun/=np.linalg.norm(sun);c=D_@sun;ph=.35+.65*((1-.36)/(1.36-1.2*c)**1.5)/2.;im=cv2.GaussianBlur((I*ph).reshape(gh,gw).astype(np.float32),(0,0),.8);im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC);return x+np.maximum(im,0)[...,None]*np.float32((1.,.55,.17))*s.GOLD[1]*g*(1+.45*s.swell(T,93.15,.8,2.6))
        return out
    def add(s,x,cam_,T):
        H,W=x.shape[:2];e,X,Y,Z=[A(cam_[i:i+3],float) for i in(0,3,6,9)];tw=float(cam_[12]);sun=A(list(s.w.S.sun))
        for Q,B,kind in s.specks(T,cam_):
            d=Q-e;z=d@Z;px=(d@X/np.maximum(z,1e-6)/tw+1)*W/2;py=H/2-d@Y/np.maximum(z,1e-6)/tw*W/2;ok=(z>(.10 if kind is None else .04))&(px>1)&(px<W-3)&(py>1)&(py<H-3);d,z,px,py,B=d[ok],z[ok],px[ok],py[ok],np.broadcast_to(B,ok.shape)[ok]
            if not len(z):continue
            vis=s.w.sees(np.broadcast_to(e,d.shape),e+d)>.99;dn=d/np.linalg.norm(d,axis=1,keepdims=True);c=dn@sun;ph=.51/(1.49-1.4*c*.7)**1.5 if kind!='spore' else np.full(len(d),.6);col={None:(1.,.86,.62),'water':(.6,.95,.9),'spore':(1.,.62,.22),'gold':(1.,.62,.22)}[kind];near={None:.35,'water':.25,'spore':.16,'gold':1.9}[kind];val=(B*ph*vis*{None:1.,'water':1.3,'spore':1.,'gold':1.6}[kind]*(near/np.maximum(z,near))**2*(W/1280)**2*30).astype(np.float32);im=np.zeros((H,W),np.float32);ix,iy=px.astype(int),py.astype(int);fx,fy=px-ix,py-iy
            for ox,oy,q in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):np.add.at(im,(iy+oy,ix+ox),(val*q).astype(np.float32))
            fine=cv2.GaussianBlur(im,(0,0),max((.42 if kind in('gold','spore') else .75)*W/1280,.55));x=x+fine[...,None]*np.float32(col)*.6
            if kind in('spore','gold'):x=x+cv2.GaussianBlur(im,(0,0),8*W/1280)[...,None]*np.float32(col)*1.6
        return x
    def linear(s,way,T,W,H,spp=1,lit='half',looks=2,lens=None,seed=1,shift=(0.,0.)):
        """the light of one moment, before it becomes a picture. shift: parts of a pixel. gives light, exposure, camera"""
        w=s.w;ex=s.light(T);e,d,f,u,r,v=way.at(T);under=e[1]<.025;day=T<60;s.water(along(T,[(33.,.6),(36.6,.20),(40.2,.18),(41,.6)]),under,.40 if under and day else .7);w.S.time=T;w.S.sig=.02 if under and day else w.S.sig;foc=float(np.clip(np.linalg.norm(way.L[min(int((T-way.a)*way.hz),len(way.L)-1)]-e),.08,6));lens=min(.0035,foc*(.005 if under and day else .010))*s.pin(T) if lens is None else lens;c=cam(way,T,near=.0015 if abs(e[1]-.025)<.03 else .015,lens=lens,focus=foc);c[16]=shift[0]*2*c[12]/W;c[17]=shift[1]*2*c[12]/W
        w.thing(2,*s.school(T)) if (e[1]<1.2 and (30<T<52 or T>98)) else w.thing(2)
        w.thing(3,*s.stair);m=s.moth_at(T);w.thing(1,*m) if m else w.thing(1);LP,k=s.sun_on_fungus(T);sd=s.shade(T);w.thing(0,*sd) if sd else w.thing(0);w.lamps(([(tuple(LP),.03,tuple(k*A([9.,5.4,2.5])),0.)] if k>.004 else [])+s.moonlamp(T));w.commit()
        x=w.shot(c,W,H,spp,seed=seed,lit={'half':(W//2,H//2),'full':None}.get(lit,lit),looks=looks);x=s.stars(s.add(s.beams(x,c,T),c,T),c,T);return x,ex*(1.5 if under and T<98 else s.wet(T)),c
    def picture(s,way,T,W=480,H=270,spp=1,lit='half',looks=2,lens=None,soft=True,words=True):
        x,ex,c=s.linear(way,T,W,H,spp,lit,looks,lens);g=splash(s.grade(x,ex,grain=0.),T);return (put_words(g,c,T) if words else g),c
    def fine(s,way,T,W=1920,H=1080,moments=4,spp=2,lit='full',looks=1,shutter=.5/24,words=True,draw=None):
        """a finished picture out of several: each a little later (the shutter is open) and a part of a pixel aside (smooth edges), drawn at `draw` size and brought down"""
        Wd,Hd=draw or (W,H);acc=None
        for k in range(moments):
            t=min(T+shutter*((k+.5)/moments-.5),way.b-.001);q=((k*.7548777+.5)%1-.5,(k*.5698403+.5)%1-.5);x,ex,c=s.linear(way,t,Wd,Hd,spp,lit,looks,seed=1+k,shift=q);x=np.minimum(x*ex,60.)
            if (Wd,Hd)!=(W,H):x=cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA)
            acc=x if acc is None else acc+x
        g=splash(s.grade(acc/moments,1.,grain=0.),T)
        return (put_words(g,cam(way,T,near=.015),T) if words else g)
# ---------------------------------------------------------------- through the surface: in at 40.2, out at 48.2
CROSS=[40.3,48.1,107.4,111.6]      # when the lens really touches the surface: worked out from the way (fly.way)
def _soft(h,w,a,b,seed):r=np.random.default_rng(seed).random((b+3,a+3)).astype(np.float32);return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)-.5
def _bend(x,dx,dy):H,W=x.shape[:2];yy,xx=np.mgrid[0:H,0:W].astype(np.float32);return cv2.remap(x,np.float32(xx+dx),np.float32(yy+dy),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def splash(g,T):
    """the painter changes from above to under water in one picture: a bright soft veil hides it. going in: wobbling water and bubbles. coming out: a sheet of water that runs off the lens"""
    H,W=g.shape[:2];s1=W/1280;u,v=T-CROSS[0],T-CROSS[1]
    if -.30<u<2.6:
        x=g.astype(np.float32);wob=float(ss(-.25,0.,u))*math.exp(-max(u,0)/.42);veil=math.exp(-(u/.13)**2) if u<0 else math.exp(-u/.26)
        if wob>.02:i=math.floor(u*3);k=float(ss(0,1,u*3-i));N=lambda sd:_soft(H,W,9,5,sd+i)*(1-k)+_soft(H,W,9,5,sd+i+1)*k;x=_bend(x,N(100)*110*s1*wob,N(200)*110*s1*wob)
        i=math.floor(T*5);k=float(ss(0,1,T*5-i));foam=np.clip((_soft(H,W,7,4,i)*(1-k)+_soft(H,W,7,4,i+1)*k)*.5+.62+.35*(.5-np.linspace(0,1,H,dtype=np.float32)[:,None]),0,1)[...,None];y=cv2.GaussianBlur(x,(0,0),34*s1);k=min(veil,1.)*(.70+.24*foam);x=x*(1-k)+(y*.52+np.float32([140,176,168])*(.50+.42*foam))*k
        r=np.random.default_rng(77);n=95;bx=.5+r.normal(size=n)*.27;by=r.random(n)*1.2;rad=3+20*r.random(n)**2.6;life=.5+1.5*r.random(n);sp=.38+.35*r.random(n)+rad*.008;ph=r.random(n)*6.28;t=u
        for j in np.argsort(rad):
            a=float(ss(-.06,.05,t)*(1-ss(life[j]*.75,life[j]+.25,t)));R=rad[j]*s1*(1+.10*math.sin(t*11+ph[j]));cx=(bx[j]+.012*math.sin(t*7+ph[j])+(bx[j]-.5)*.25*(1-math.exp(-max(t,0)*3)))*W;cy=(by[j]+.12-sp[j]*(t+.25*(1-math.exp(-max(t,0)*5))))*H;m=int(R*1.35)+2;ix,iy=int(cx),int(cy)
            if a<.02 or ix-m<0 or iy-m<0 or ix+m>=W or iy+m>=H:continue
            Y,X=np.mgrid[iy-m:iy+m+1,ix-m:ix+m+1].astype(np.float32);X=(X-cx)/R;Y=(Y-cy)/(R*.93);d=np.sqrt(X*X+Y*Y);inn=np.clip((1-d)*R+.5,0,1);rim=np.clip(d,0,1)**5*inn;q=x[iy-m:iy+m+1,ix-m:ix+m+1].copy();hl=np.exp(-((X+.34)**2+(Y+.42)**2)/.030)+.45*np.exp(-((X-.36)**2+(Y-.46)**2)/.05);o=q[::-1,::-1]*.80*(1-rim[...,None]*.55)+np.float32([205,236,226])*(rim*.62)[...,None]+215*hl[...,None];k=(inn*a)[...,None];x[iy-m:iy+m+1,ix-m:ix+m+1]=q*(1-k)+o*k
        g=np.clip(x,0,255).astype(np.uint8)
    if -.22<v<1.2:
        x=g.astype(np.float32);veil=math.exp(-(v/.10)**2) if v<0 else math.exp(-v/.16);run=float(ss(-.12,.02,v)*(1-ss(.1,.95,v)))
        if run>.01:      # water on the glass: ripples that run down, thinning from the top
            o=int((1-math.exp(-max(v+.2,0)*1.1))*1.9*H);F_=_soft(H*3,W,13,13,301)+.35*_soft(H*3,W,30,24,302);f=cv2.GaussianBlur(F_[2*H-o:3*H-o],(0,0),9*s1);yy=np.mgrid[0:H,0:W][0].astype(np.float32)/H;wet=np.clip((yy+.55-1.7*float(ss(0,1.0,v))+f*.9)*2.,0,1)*run;gx=cv2.Sobel(f,cv2.CV_32F,1,0,ksize=3)/s1;gy=cv2.Sobel(f,cv2.CV_32F,0,1,ksize=3)/s1
            x=_bend(x,gx*75*s1*wet,gy*75*s1*wet);x=x*(1+np.clip(-gy*3.2-gx*1.6,-.35,.6)*wet)[...,None]
        foam=np.clip(_soft(H,W,6,4,50)*.6+.65,0,1)[...,None];y=cv2.GaussianBlur(x,(0,0),30*s1);k=min(veil,1.)*(.70+.24*foam);x=x*(1-k)+(y*.58+np.float32([160,172,162])*(.46+.36*foam))*k;g=np.clip(x,0,255).astype(np.uint8)
    for c,out in((CROSS[2],False),(CROSS[3],True)):      # at night: a soft dark sheet of water passes over the lens, and what lies behind comes up slowly
        v=T-c
        if -.30<v<.7:
            x=g.astype(np.float32);run=float(ss(-.28,-.02,v)*(1-ss(.05,.6,v)));k=float(ss(-.26,-.03,v)*(1-ss(.03,.42,v)));i=math.floor(T*3);q=float(ss(0,1,T*3-i));N=lambda sd:_soft(H,W,9,6,sd+i)*(1-q)+_soft(H,W,9,6,sd+i+1)*q;x=_bend(x,N(500)*95*s1*run,N(700)*95*s1*run);y=cv2.GaussianBlur(x,(0,0),(6+34*k)*s1);up=float(ss(-.02,.42,v)) if out else 1.;x=x*(1-k)+y*k
            dim=(.16+.84*up) if out and v>=0 else 1-.45*k;g=np.clip(x*dim+np.float32([7,17,27])*k,0,255).astype(np.uint8)
    return g
# ---------------------------------------------------------------- words that hang in the wood beside what they name
FT=TERROR+'/fonts/cg600.ttf'
WORDS=[]      # (from, to, text, place, height of a letter in metres, seconds at which it faces the camera squarely[, how much it drifts along with the camera: 0 stands still in the wood … 1 stays in the picture])
_tx={}
def _mask(text):
    if text not in _tx:
        F=ImageFont.truetype(FT,120);d=ImageDraw.Draw(Image.new('L',(8,8)));L=text.split('\n');wd=int(max(d.textlength(l,font=F) for l in L))+80;hh=136*len(L)+70;im=Image.new('L',(wd,hh),0);d=ImageDraw.Draw(im);[d.text((40,20+136*i),l,font=F,fill=255) for i,l in enumerate(L)];_tx[text]=np.asarray(im)
    return _tx[text]
SLIDE=[(82.8,87.5,62.,85.58,86.60,86.92,87.40)]      # (words from, to, how far they step to the left in pixels of 1920, begins, there, leaves, back): the fungus words came within 8 pixels of the edge
def put_words(g,c,T,W_=None):
    """draws the words of now into a finished picture (rgb)"""
    H,W=g.shape[:2];e,X,Y,Z=[A(c[i:i+3],float) for i in(0,3,6,9)];tw=float(c[12]);x=None
    for a,b,text,at,h,facing,*more in WORDS:
        if not a<=T<b:continue
        k=float(ss(a,a+.5,T)*(1-ss(b-.5,b,T)));m=_mask(text);mh,mw=m.shape;sc=h/72.;q=PLACE(at,facing+(T-facing)*(more[0] if more else 0.));P=[q[0]+q[1]*(u-mw/2)*sc-q[2]*(v-mh/2)*sc for u,v in((0,0),(mw,0),(mw,mh),(0,mh))];D_=[p_-e for p_ in P];z=[d@Z for d in D_]
        if min(z)<.02:continue
        dst=np.float32([[(d@X/zz/tw+1)*W/2,H/2-d@Y/zz/tw*W/2] for d,zz in zip(D_,z)]);dst[:,0]-=sum(px*float(ss(p0,p1,T)*(1-ss(p2,p3,T))) for a0,b0,px,p0,p1,p2,p3 in SLIDE if a0<=a and b<=b0)*W/1920;M=cv2.getPerspectiveTransform(np.float32([[0,0],[mw,0],[mw,mh],[0,mh]]),dst);t=cv2.warpPerspective(m,M,(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255;s1=W/1280;sh=np.clip(cv2.GaussianBlur(t,(0,0),9*s1)*1.7+cv2.GaussianBlur(t,(0,0),2.2*s1)*.7,0,.72)[...,None]*k;x=g.astype(np.float32) if x is None else x;x=x*(1-sh);x=x*(1-t[...,None]*k)+t[...,None]*k*np.float32([250,243,228])
    return g if x is None else np.clip(x,0,255).astype(np.uint8)
WAY=[None]
def PLACE(at,facing):
    """a board at a place, turned squarely to where the camera is at that second. at: a place, or (right, up, ahead) in metres as seen from that camera when given as ('see',r,u,a)"""
    e,d,f,u,r,v=WAY[0].at(facing);Z=d;X=np.cross(Z,u);X/=np.linalg.norm(X);Y=np.cross(X,Z)
    if at[0]=='see':return e+X*at[1]+Y*at[2]+Z*at[3],X,Y
    return A(at,float),X,Y
