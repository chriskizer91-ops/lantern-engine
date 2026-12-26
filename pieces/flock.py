"""ten thousand birds: starlings at dusk over a winter lake, forty thousand of them, flying as one thing.

each bird is a real body with a place, a speed and a lean, and it remembers.  it keeps off its seven nearest and flies as they fly; under that lies a
bent sheet that pours along behind the leaders, folds over itself and is stirred by slow currents.  where the sheet is seen on edge it goes black.

what you hear, and what you see
   the tune          how high the flock flies.  it is lifted by a rising tune and let down again
   a phrase          one great sweep across the sky; where the phrase breathes, the flock turns, and closes up as it turns
   strong beats      a dark wave starts among the leaders on the beat and runs through to the last bird: each rolls over and shows its whole wing
   high calls        every note far above the tune is one small flight that leaves the edge, first to one side, then the other, and comes home
   loudness          loud is tight and quick, soft is wide and thin as smoke
   how strong it is  when the song grows, more keep streaming in from both sides and out of the distance
the story: a few birds in an empty sky, more and more, a hint or two of something larger, then at the biggest moment one form over half the sky;
it unwinds into the reeds, first ones first, and the first star is out.

wishes (--set name=value)
   birds=40000    how many in the end, 15000 to 60000            waves=1      how dark the waves are, 0 to 1.5
   sky=rose       rose, or cold (lemon and steel)                phrase=1     longer or shorter sweeps, .5 to 2
   side=1         -1 begins the other way round                  star=1       0 for none
   span=.54       size of a bird in metres (a real one is .38)"""
from kit import *
from scipy.ndimage import gaussian_filter1d as gf
C=fast('flock');C.threads(int(os.environ.get('LANTERN_THREADS','1')))
N0=1024;LV=8;_cloth={}
def cloth(kind,z):
    """a seamless cloth of cloud, small and smaller copies of it, with the light that falls on it from below and beyond"""
    if (kind,z) not in _cloth:
        d=np.empty((N0,N0),np.float32);C.cloth(P(d),N0,kind,F_(z));b=cv2.GaussianBlur(np.tile(d,(3,3))[N0-64:2*N0+64,N0-64:2*N0+64],(0,0),{0:5,1:7,2:9}[kind]);g=(np.roll(b,-6,0)-np.roll(b,6,0))[64:-64,64:-64];b=b[64:-64,64:-64]
        l=np.clip(.62*np.exp(-b*1.5)+.42/(1+np.exp(np.clip(g*{0:9,1:9,2:14}[kind],-30,30))),0,1);m=[np.stack([d,l.astype(np.float32)],-1)]
        for _ in range(LV-1):m.append(cv2.resize(m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        _cloth[kind,z]=[np.ascontiguousarray(q) for q in m]
    return _cloth[kind,z]
# the dusk, by height above the far shore: when the sun has just gone, and an hour later
SKY=dict(
 rose=dict(
  near=([(0,'#ffb95c'),(.05,'#ffaa58'),(.13,'#f8a068'),(.24,'#e3a585'),(.36,'#bfb09c'),(.48,'#9bada3'),(.64,'#7096a2'),(.90,'#3b6c93'),(1.3,'#1d4473'),(2.2,'#0f2750'),(3.2,'#091a3a')],
        [(0,'#ee7c34'),(.05,'#dc6a3a'),(.12,'#b75f4b'),(.22,'#8a6560'),(.34,'#626e76'),(.48,'#446475'),(.68,'#294c6c'),(.95,'#163358'),(1.4,'#0b1e3f'),(2.2,'#06122a'),(3.2,'#040c1e')]),
  away=([(0,'#e0a088'),(.05,'#d6968a'),(.14,'#c19492'),(.26,'#a39a9f'),(.38,'#8c9ca4'),(.52,'#6f90a1'),(.72,'#4d7894'),(1.0,'#2a5681'),(1.4,'#183a66'),(2.2,'#0d2347'),(3.2,'#081733')],
        [(0,'#7c5552'),(.05,'#6c505a'),(.14,'#555165'),(.26,'#424d67'),(.38,'#334965'),(.52,'#254060'),(.72,'#193152'),(1.0,'#102344'),(1.4,'#0a1833'),(2.2,'#061024'),(3.2,'#040a1a')]),
  lit=([(0,'#ffd28a'),(.10,'#ffb571'),(.28,'#fba283'),(.50,'#eca091'),(.80,'#cb9c9b'),(1.3,'#92909f'),(3.2,'#62728f')],[(0,'#f3893f'),(.10,'#d86f46'),(.28,'#a35a54'),(.50,'#6d5564'),(.80,'#45506d'),(1.3,'#28405f'),(3.2,'#172b47')]),
  shade=([(0,'#9c6456'),(.10,'#87605f'),(.28,'#716572'),(.50,'#59687f'),(.80,'#40597c'),(1.3,'#27436a'),(3.2,'#142a4b')],[(0,'#41303a'),(.10,'#383244'),(.28,'#2b334a'),(.50,'#1f2f4a'),(.80,'#152642'),(1.3,'#0d1d37'),(3.2,'#071327')])))
SKY['cold']=dict(
  near=([(0,'#ffe3a4'),(.05,'#fbd7a0'),(.13,'#eecba6'),(.24,'#d3bfb0'),(.36,'#b3b5b8'),(.48,'#95a8b6'),(.64,'#7395ab'),(.90,'#4b7396'),(1.3,'#284e78'),(2.2,'#142f56'),(3.2,'#0b1d3c')],
        [(0,'#e6a45c'),(.05,'#cf925f'),(.12,'#a88068'),(.22,'#7d7476'),(.34,'#5c6a7c'),(.48,'#435a76'),(.68,'#2b456a'),(.95,'#182f56'),(1.4,'#0c1c3c'),(2.2,'#061128'),(3.2,'#040b1b')]),
  away=([(0,'#d5bfb4'),(.05,'#cab7b4'),(.14,'#b5acb4'),(.26,'#9ba2b2'),(.38,'#8398ae'),(.52,'#6a89a6'),(.72,'#4e7396'),(1.0,'#325880'),(1.4,'#1d3d66'),(2.2,'#102648'),(3.2,'#091834')],
        [(0,'#6f6064'),(.05,'#625c68'),(.14,'#505770'),(.26,'#40506c'),(.38,'#334666'),(.52,'#273c5e'),(.72,'#1a2e50'),(1.0,'#112242'),(1.4,'#0a1731'),(2.2,'#060f23'),(3.2,'#040a19')]),
  lit=([(0,'#fff0cc'),(.10,'#ffe3bb'),(.28,'#f0cfbc'),(.50,'#d2bdc2'),(.80,'#aaaabd'),(1.3,'#8290ab'),(3.2,'#5c7090')],[(0,'#e9b070'),(.10,'#c8966c'),(.28,'#94797a'),(.50,'#676b84'),(.80,'#455577'),(1.3,'#2a4064'),(3.2,'#182b4a')]),
  shade=([(0,'#938482'),(.10,'#827e86'),(.28,'#6f7a8c'),(.50,'#5b6d86'),(.80,'#445e80'),(1.3,'#2b476c'),(3.2,'#152b4c')],[(0,'#3c363e'),(.10,'#343846'),(.28,'#29364c'),(.50,'#1f304a'),(.80,'#152642'),(1.3,'#0d1d37'),(3.2,'#071327')]))
TOP=3.2;NR=512
def scale(st):return ramp([(q[0]/TOP,q[1]) for q in st],NR)
class Flock(Remembers):
    name='flock';plain='ten thousand starlings at dusk fly as one: the tune lifts them, each phrase is one sweep, strong beats run through them as dark waves'
    every=150
    eye=dict(ex=1.12,bloom=.07,sat=.94,toe=.004,grain=.010,vig=.16)
    def begin(s):
        W,H,u=s.W,s.H_,s.u;h=s.how;s.wide=s.cx/u;s.tallness=s.cy/u
        s.hy=round(H*mix(.665,.70,ss(1,1.8,s.tallness)));s.f=2.2*u;s.D=95.;s.hc=1.7
        s.xs=s.cx-(.42*s.cx);s.pal={k:[scale(q) for q in v] for k,v in SKY[h.get('sky','rose')].items()}
        s.bank_x=(-1.55*min(s.wide/1.78,1)-.12,.10*s.wide/1.78+.12)
        s.tex=[cloth(0,s.seed*1.7),cloth(1,s.seed*2.3+5),cloth(2,s.seed*1.1+9)];s.mips=(ct.c_void_p*(LV*3))(*[P(m) for t in s.tex for m in t])
        s.land();s.hear();s.way();s.star=(s.cx+.50*s.cx,.20*s.hy);s.roost=(s.bank_x[0]*.45+s.bank_x[1]*.55)*s.D/2.2;s.calls()
    def land(s):
        """what stands still: the far shore, the bank of reeds where they sleep, and the reeds at our feet.  drawn large once, then made small"""
        W,H,u=s.W,s.H_,s.u;r=np.random.default_rng(s.seed+5);x=(np.arange(W)+.5-s.cx)/u;sc=900/u
        wav=lambda k,z:clouds(1024,8,k,at=(z,0),octaves=5,gain=.55)[4][np.clip(((x/3.2+1)/2*1023),0,1023).astype(int)]
        h=.010+.016*np.clip(wav(.045,s.seed*3.1)+.35,0,1)+.006*np.clip(wav(.35,7.7),-.6,1);y=np.arange(s.hy+1)+.5;s.far_=np.clip((h[None]*u-(s.hy-y[:,None]))+.5,0,1).astype(np.float32)[...,None];s.fy=int(s.hy-.06*u);s.far_=s.far_[s.fy:s.hy]
        # the bank where they sleep: thousands of thin stems on one waterline, thick below, feathery on top
        s.by=s.hy+s.f*s.hc/s.D;w,hh=round(W*sc),int(.22*900);I=np.zeros((hh,w),np.uint8);c0,c1=s.bank_x;sh=lambda q:(q*16).round().astype(np.int32)
        for lo,hi,tall,n in((c0,c1,.088,17000),(1.02,1.66,.046,4500),(-2.9,-1.70,.050,4500)):
            wob=lambda m:1+.06*np.sin(m*17+s.seed)+.045*np.sin(m*43+2*s.seed)+.03*np.sin(m*131);end=lambda m:np.clip(np.minimum(m*1.3,(1-m))*6.5,0,1)**.55
            for m in r.random(int(n*(hi-lo)/1.5)):
                g=tall*end(m)*wob(m)*(.62+.42*r.beta(2.2,2.6));x_=((lo+(hi-lo)*m)*u+s.cx)*sc;l=r.normal(.03,.07)*g*900;p=np.array([[x_,hh-1],[x_+l*.4,hh-1-g*450],[x_+l,hh-1-g*900]]);cv2.polylines(I,[sh(p)],False,int(r.uniform(170,255)),1,cv2.LINE_AA,4)
                if r.random()<.5:cv2.line(I,tuple(sh(p[2])),tuple(sh(p[2]+[r.uniform(1,4),r.uniform(3,9)*tall/.088])),int(r.uniform(90,200)),2,cv2.LINE_AA,4)
            m=np.linspace(0,1,300);x_=((lo+(hi-lo)*m)*u+s.cx)*sc;f=np.zeros_like(I)
            for j in range(24):q=1.02-.016*j;cv2.fillPoly(f,[sh(np.r_[np.c_[x_,hh-1-tall*q*end(m)*wob(m)*900],[[x_[-1],hh],[x_[0],hh]]])],int(255*((j+1)/24)**1.1),cv2.LINE_AA,4)
            I=255-((255-I.astype(np.uint16))*(255-f)//255).astype(np.uint8)
        n=round(hh/sc);k=cv2.resize(I,(W,n),interpolation=cv2.INTER_AREA).astype(np.float32)/255;s.bank=np.zeros((H,W),np.float32);y1=min(round(s.by),H);s.bank[max(y1-n,0):y1]=k[max(n-y1,0):]
        # the reeds at our feet: a stem, a few long leaves that all lean with the wind, a plume that lets a little light through
        s.y0=int(s.hy-.42*u);h0=H-s.y0;w,hh=round(W*sc),round(h0*sc);I=np.zeros((hh,w),np.uint8);G=np.zeros((hh,w),np.uint8);R=lambda a,b:r.uniform(a,b);F=900
        def blade(q,wd,v=255):t=np.gradient(q,axis=0);d=np.c_[-t[:,1],t[:,0]]/(np.hypot(*t.T)[:,None]+1e-6)*np.maximum(wd,.3)[:,None];cv2.fillPoly(I,[sh(np.r_[q+d,(q-d)[::-1]])],v,cv2.LINE_AA,4)
        side=s.cx/u;m=min(side,1.4);tall=min((H-s.hy)/u/.66,1.25);t=np.linspace(0,1,26);e=np.linspace(0,1,18);root=lambda X:(X*u+s.cx)*sc
        for X,tl,big in [(side+.02-abs(r.normal(0,.24*m)),R(.45,1.08),1) for _ in range(int(23*m))]+[(-side-.02+abs(r.normal(0,.17*m)),R(.30,.74),1) for _ in range(int(9*m))]:
            tl*=tall;q=np.c_[root(X)+(R(.03,.13)*tl*t**2.4+R(-.05,.05)*t)*F,hh+4-t*tl*F*.985];blade(q,np.interp(t,[0,1],[2.5,.9])*R(.75,1.15))
            for _ in range(int(R(3,7))):
                p=R(.10,.80);o=np.array([np.interp(p,t,q[:,0]),np.interp(p,t,q[:,1])]);sg=1 if r.random()<.72 else -1;ln=R(.13,.40)*min(tl,1)*F*(1.1-.5*p);an=R(.18,.75);dr=R(.05,1.05);an=an+dr*e**1.7*R(.8,2.);d=np.cumsum(np.c_[sg*np.sin(an),-np.cos(an)],0)/18*ln;blade(np.r_[o[None],o+d[:-1]],R(2.2,4.2)*(np.sin(np.pi*np.clip(e*.80+.13,0,1))**.8*(1-e)**.35))
            if r.random()<.9:
                L_=R(.09,.16)*F*min(tl+.25,1);o=q[-1];bow=R(.25,.8)
                for p in np.sort(r.random(230)):
                    c=o+np.array([bow*L_*.45*p*p,-L_*(p-.35*bow*p*p)]);ln=L_*(.36*(1-p)**.8+.05)*R(.3,1.);an=R(-.30,.75);br=c+ln*np.c_[np.sin(an)*e+.55*e*e,-np.cos(an)*e+.60*e*e];cv2.polylines(I,[sh(br)],False,int(R(90,220)),1,cv2.LINE_AA,4);cv2.polylines(G,[sh(br[6:])],False,int(R(60,150)),1,cv2.LINE_AA,4)
        for _ in range(int(150*side)):
            X=side*(1-2*r.random());k=.35+.65*(abs(X)/side)**2.5
            if r.random()>k+.12:continue
            tl=R(.05,.27)*k*tall+.02;an=R(-.12,.35)+R(-.2,1.0)*e**1.6;d=np.cumsum(np.c_[np.sin(an),-np.cos(an)],0)/18*tl*F;blade(np.array([[root(X),hh+3]])+d,R(1.6,3.6)*(1-e)**.6)
        A=np.stack([I,G],-1);A=cv2.resize(A,(W,h0),interpolation=cv2.INTER_AREA).astype(np.float32)/255;s.fore=np.ascontiguousarray(cv2.GaussianBlur(A,(0,0),max(.0015*u,.3)));s.fore[...,1]*=.30
    def heaven(s,L,T,late):
        c={k:(v[0]**.4545*(1-late)+v[1]**.4545*late)**2.2 for k,v in s.pal.items()};g=T-s.a;x0=(s.seed*.137)%1
        # across, away, shift x, shift z, thickness, turn, ceiling or wall, from, to, glow, which cloth
        Q=np.array([[.17,.17,x0,.1+g*.0012,.26,.22,0,.22,9,1.10,0,0],
                    [.50,.50,x0+.3+g*.0006,.4+g*.0022,.34,-.12,0,.10,1.5,1.05,1,0],
                    [.13,1.20,x0+.6+g*.0012,.2,.80,0,1,-.02,.50,1.0,2,0]],np.float32)
        K1=np.concatenate([c['lit'],c['lit']*np.array([.62,.60,.78],np.float32),c['shade'],c['shade']*np.array([.80,.88,1.05],np.float32)],1);K1=np.stack([K1]*len(Q))
        p=f32([s.cx,s.xs,s.u,s.f,TOP,.95,s.hy]);C.sky(P(L),s.W,s.hy,P(p),P(f32(c['near'])),P(f32(c['away'])),NR,len(Q),P(Q),s.mips,N0,LV,P(f32(K1)));return c
    def lake(s,L,t,T,c):
        p=f32([s.hy,s.u,s.f,2*s.f*s.hc/s.D,s.hy+s.f*s.hc/s.D,1.,s.cx]);C.lake(P(L),s.W,s.H_,P(t),P(s.bank),P(p),F_(T-s.a),P(f32(rgb('#060d18'))),P(f32(rgb('#0a0b12'))),P(f32(rgb('#0c0c10'))))
    # ── what the birds hear
    def hear(s):
        """the song turned into flying: the tune as height, where the phrases turn, the strong beats, the high calls, the biggest moment"""
        H=s.H;s.t0=s.a-9;s.g=np.arange(0,s.b-s.a+14,1/30)+s.t0;g=s.g;dur=s.b-s.a
        # the tune: the top note of every attack, unless it is only the chord under a note that still rings
        k=[];q=[n for n in H.notes if s.t0-3<n[0]<s.b+6 and n[3]>.2];i=0
        while i<len(q):
            j=i
            while j<len(q) and q[j][0]<q[i][0]+.05:j+=1
            top=max(q[i:j],key=lambda n:n[2]);t,key=top[0],top[2]
            if key>=52 and (not k or key>=k[-1][1]-4-14*(t-k[-1][0])):k.append((t,key))
            i=j
        s.tune=np.array(k or [(s.a,72.)],float);t,key=s.tune.T
        c=np.interp(g+.10,np.r_[t-1e-3,t].reshape(2,-1).T.ravel()[1:],np.r_[np.r_[key[0],key[:-1]],key].reshape(2,-1).T.ravel()[1:]) if len(t)>1 else np.full(len(g),72.)
        w=int(9*30);from scipy.ndimage import minimum_filter1d as mn,maximum_filter1d as mx
        lo=gf(mn(gf(c,5),w),60);hi=gf(mx(gf(c,5),w),60);m=(lo+hi)/2;r=np.maximum((hi-lo)/2,6.);s.mel=gf(np.clip(.5+.5*(c-m)/r,0,1),.24*30)
        # where it breathes: a rest, a leap back, a new part.  the best row of phrases of about four or five seconds
        gap=np.diff(t,prepend=t[0]-2);med=np.median(gap)+1e-6;leap=np.abs(np.diff(key,prepend=key[0]));sec=np.array([q['start'] for q in H.M['sections']]+[-99.]);C_=[(x,.9*min(a_/med,4)/4+.9*min(l/12,1.4)+.8*(np.abs(sec-x).min()<.4)) for x,a_,l in zip(t,gap,leap)]+[(x,.35) for x in H.bars if s.t0<x<s.b+5]+[(s.t0-1,0.),(s.b+5,0.)];C_.sort();n=len(C_);best=np.full(n,-1e9);back=np.zeros(n,int);best[0]=0;L0=4.4*s.how.get('phrase',1.)
        for j in range(1,n):
            for i in range(j-1,-1,-1):
                d=C_[j][0]-C_[i][0]
                if d>13*L0/4:break
                if d<1.6:continue
                v=best[i]+C_[j][1]-1.7*math.log(d/L0)**2
                if v>best[j]:best[j]=v;back[j]=i
        p=[n-1]
        while p[-1]>0 and back[p[-1]]!=p[-1]:p.append(back[p[-1]])
        s.phrase=np.array([C_[i][0] for i in p[::-1]])
        # strong beats and high calls
        def apart(h,d):
            o=[]
            for x in sorted(h,key=lambda q:-q[1]):
                if all(abs(x[0]-y[0])>d for y in o):o.append(x)
            return sorted(o)
        h=[(float(a_),float(b_)) for a_,b_ in H.hits['low'] if s.a-3<a_<s.b+1 and b_>.4]
        h+=[(x,.35) for x in H.bars if s.a-3<x<s.b+1 and H.loud(x+.1)>.12 and not any(abs(x-y[0])<1.2 for y in h)];s.beat=np.array(apart(h,.8) or [(-99.,0.)])
        far=np.array([np.median(key[np.abs(t-x)<6]) for x in t]);up=np.array([np.percentile(key[np.abs(t-x)<14],86) for x in t]);s.call=[(x,k_-f) for x,k_,f,u_ in zip(t,key,far,up) if k_>=max(f+6,u_-3) and k_>=70];s.call=[(x[0],x[1]) for x in apart(s.call,.28)]
        ld=np.array([H.loud(x,.5) for x in g[::6]]);pw=np.array([H.power(x) for x in g[::6]]);z=np.interp(g,g[::6],ld);q=np.percentile(z,(10,90));s.ld=gf(np.clip((z-q[0])/max(q[1]-q[0],.15),0,1),14);s.pw=gf(np.interp(g,g[::6],pw),20)
        # the biggest moment, but late enough to have been waited for and early enough to be followed by an end
        a_,b_=s.a+.35*dur,s.b-min(.24*dur,8.);x=H.biggest();h=[q for q in np.concatenate([H.hits['low'],H.hits['snap']]) if a_<=q[0]<=b_]
        s.peak=x if a_<=x<=b_ else max(h,key=lambda q:min(q[1],1.2)*.6+1.2*s.at(s.pw,q[0]+.5)+.5*s.at(s.mel,q[0]+.3)+.3*(q[0]-a_)/(b_-a_))[0] if len(h) else (a_+b_)/2
        # on a long stage it is half shown a few times before, never whole
        h=[(float(q[0]),float(min(q[1],1.2)*.6+1.2*s.at(s.pw,q[0]+.5)+.4*s.at(s.ld,q[0]+.3))) for q in H.hits['low'] if s.a+max(9.,.12*dur)<q[0]<s.peak-22];s.hint=np.array([(t_,.30+.22*(t_-s.a)/(s.peak-s.a)) for t_,_ in apart(h,24.)] or [(-99.,0.)])
        s.open_=min(max(.15*dur,1.9),10.);hold=min(max(.045*dur-1.05,-.4),11.,.35*(s.b-s.peak));rest=s.b-s.peak-hold;s.fall=min(max(.45*rest,1.8),6.);s.spread=min(max(rest-s.fall-min(.13*rest,4.),.5),20.);end=min(.13*rest,5.);s.pour=max(s.peak+hold,s.b-end-s.spread-s.fall);s.hold=hold
    def at(s,c,T):return np.interp(T,s.g,c)
    def grow(s,T):
        """how much of the flock is there, 0..1"""
        D=s.peak-s.a;t=T-s.a;r=t/D;return .003+.017*ss(-.05,.12,r)+.11*ss(.02*D,min(.34*D,16.),t)+.32*ss(.05,.48,r)+.55*ss(.36,.94,r)
    # ── the way they fly
    def way(s):
        """the leaders' way: across with every phrase, up and down with the tune, nearer one way and farther the other"""
        g=s.g;p=s.phrase;hw=s.wide*s.D/2.2;s.hw=hw;top=s.hy/s.f*s.D+s.hc;s.top=top;i=np.clip(np.searchsorted(p,g,side='right')-1,0,len(p)-2);u=np.clip((g-p[i])/(p[i+1]-p[i]),0,1);ln=np.diff(p);A=np.minimum(.40*hw,6.8*ln);E=np.r_[A[0],np.minimum(A[1:],A[:-1]) if len(A)>1 else [],A[-1]]
        kp=int(np.searchsorted(p,s.pour))-1;sg=(-1.)**(np.arange(len(p))-kp)*s.how.get('side',1);E=E*sg;x=E[i]+(E[i+1]-E[i])*(.5-.5*np.cos(np.pi*u));z=-13*sg[i]*np.sin(np.pi*u)
        gr=np.array([s.grow(T) for T in g]);gr=gf(gr,10);lo=.17*top+5*gr**.5;hi=.72*top-7*gr**.5;y=lo+(hi-lo)*s.mel
        s.path=np.stack([gf(x,9)*(.8+.3*s.ld)+.04*hw,y,s.D+gf(z,9)-16*(gf(s.pw,40)-.5)*min((s.b-s.a)/60,1)],1);s.gr=gr;w=.35+.5*s.pw+.35*s.ld;s.turn=np.cumsum(w)/30
        s.many=int(s.how.get('birds',40000));r=np.random.default_rng(s.seed+11)
        v=np.linspace(0,1,400);pr=s.prof(v);cd=np.cumsum(pr);cd/=cd[-1];l=np.interp(r.random(s.many),cd,v);a=r.uniform(-1,1,s.many);a=np.sign(a)*np.abs(a)**.85;b=np.clip(r.normal(0,.5,s.many),-1.2,1.2);st=r.random(s.many)<.025;a=np.where(st,a*r.uniform(1.05,1.5,s.many),a);b=np.where(st,b*3,b);s.M_=f32(np.c_[l,a,b,r.random(s.many)])
        # they come in small flights: from both sides, and out of the distance
        T=np.linspace(s.a-2.5,s.peak,600);n=np.maximum.accumulate([s.grow(t) for t in T])*s.many;n+=np.arange(600)*1e-6;s.joins=4.4;J=np.empty(s.many);S=np.empty((s.many,10));i=0;f=0
        while i<s.many:
            m=min(int(max(18,min(s.many/34,8+i*.16))*r.uniform(.6,1.4)),s.many-i);j=np.interp(i+m*.5,n,T)-s.joins*.92;k=slice(i,i+m);q=r.normal(size=(m,3));dist=r.random()<.45
            if f<3:dist=False
            if dist:o=np.array([r.uniform(-.75,.75)*hw*1.7,r.uniform(9,24),s.D+r.uniform(75,120)]);d=np.array([-o[0]*.12,r.uniform(0,2),-17.]);e=np.array([9,2.2,6])
            else:sd=r.choice([-1,1]);o=np.array([sd*(hw*1.12+r.uniform(6,20)),r.uniform(.2,.62)*top,s.D+r.uniform(-22,30)]);d=np.array([-sd*17.,r.uniform(-1,2),r.uniform(-3,3)]);e=np.array([7.,1.9,3.])
            u_=r.random(m);J[k]=j+.6*u_*min(1,m/200);S[k,6:9]=q*e*(.5+.5*min(m/500,1))+np.c_[q[:,0]*0,2*np.sin(q[:,0]*1.7),q[:,0]*0];S[k,:3]=o+S[k,6:9];S[k,3:6]=d;S[k,9]=r.uniform(.25,.8);i+=m;f+=1
        s.J=np.maximum(J,s.a-3.9);s.S=f32(S)
    @staticmethod
    def prof(l):return np.sin(np.pi*np.clip(l,0,1)**.82)**.55+.02
    NT=192
    def shape(s,T):
        """the flock as a bent sheet: 192 places from the leaders to the last, each with a middle, a wide way and a thin way"""
        l=np.linspace(0,1,s.NT);g=float(s.at(s.gr,T));ld=float(s.at(s.ld,T));tn=float(s.at(s.turn,T));pr=s.prof(l);e2=lambda a:np.stack([0*a,np.cos(a),np.sin(a)],1)
        lag=(.9+2.9*g**.5)*(1.18-.36*ld);t=T+.10+.32*lag-l*lag;c=np.stack([np.interp(t,s.g,s.path[:,0]),np.interp(T+.20+.08*lag-l*lag*.24,s.g,s.path[:,1]),np.interp(t,s.g,s.path[:,2])],1)
        k=(.17+1.0*g**.48)*(1.20-.36*ld);th=.9*np.sin(tn*1.1+l*2.4)+.8*np.sin(tn*.63+1.7-l*4.1)+.25;w=e2(th);w[:,0]=.28*np.sin(tn*.8+l*3);A=w*(15.5*k*pr*(1+.28*np.sin(l*9-tn*2.2+1)))[:,None];n=np.cross(np.array([1.,0,0]),w);B=n*(1.5*k*(.5+.5*pr))[:,None]
        warp=np.full(s.NT,5.0*k);po=np.zeros(s.NT);curl=2.1*np.sin(tn*.83+l*2.2+.6)+.8*np.sin(tn*1.7-l*5)
        # the one great form, all of the sky at once
        F=max(ss(s.peak-s.open_,s.peak+.05,T)*(1-ss(s.peak+s.hold,s.peak+s.hold+8,T) if s.pour>s.peak+s.hold+9 else 1),max(q*ss(t-3.2,t,T)*(1-ss(t+2.,t+7.,T)) for t,q in s.hint))
        if F>0:cf,Af,Bf=s.form(l,T,tn);c=c+(cf-c)*F;A=A+(Af-A)*F;B=B+(Bf-B)*F;warp=warp+(3.-warp)*F;curl=curl+(1.9*np.sin(l*6+tn*.6)-curl)*F
        # and down into the reeds, the first ones first
        v=np.clip((T-s.pour-l*s.spread)/s.fall,-1,1.35)
        if v.max()>0:
            v0=np.clip(v,0,None);w=np.array([ss(0,.55,q) for q in v0]);u=np.clip(v0,0,1);rx=s.roost;an=2.4+7.*u;ra=15*(1-u)**1.1+1.2;d=np.stack([rx+ra*np.cos(an)*1.2,1.0+(s.top*.62)*(1-np.array([ss(-.25,1.,q) for q in u]))/.84,s.D-1+ra*np.sin(an)*.8],1)
            fl=np.array([ss(.72,1.05,q) for q in v0]);Ad=np.stack([.5+0*u+fl*2.6,(1-fl)*1.2,.5*(1-fl)],1)*(1.6+4.2*(1-u)+4.5*fl)[:,None];Bd=np.stack([.3*(1-fl),0*u+.1,1.+0*u],1)*(1.5+1.5*(1-u))[:,None]
            w=w[:,None];c=c+(d-c)*w;A=A+(Ad-A)*w;B=B+(Bd-B)*w;warp=warp*(1-w[:,0]*.75);po=(v0>.5).astype(float);curl=curl*(1-w[:,0])
        return f32(np.c_[c,A,B,warp,po,curl,0*l])
    def form(s,l,T,tn):
        """a shell: every turn wider than the last, seen from below"""
        hw,top=s.hw,s.top;rx=min(.84*hw,70.);ry=min(.42*top,.72*hw);m=np.array([.06*hw,.54*top,s.D+4]);q=1-l;r=.10+.90*(1-l)**1.0;an=(l*2.05*TAU-tn*.75+1.2)*s.how.get('side',1);x=np.cos(an);y=np.sin(an);c=np.stack([m[0]+rx*r*x,m[1]+ry*r*y,m[2]+22*r*np.sin(an+.9)-14*(1-r)],1)
        tw=l*7.5+tn*.5;A=np.stack([x*np.cos(tw),y*np.cos(tw)*.8,np.sin(tw)+.2],1)*(.30*rx*(.25+.75*r)*s.prof(l*.94+.04))[:,None];B=np.stack([-x*np.sin(tw),-y*np.sin(tw),np.cos(tw)],1)*(1.0+1.6*r)[:,None];return c,A,B
    def calls(s):
        """every high note: which birds go, and where to.  one flight to this side, the next to the other, never the same birds twice in a row"""
        o=[];l=np.linspace(0,1,s.NT)
        for i,(t,h) in enumerate(s.call):
            if t>s.pour+s.spread*.3 or t<s.a-1:continue
            sd=-1 if i%2 else 1;A=s.shape(t);g=float(s.at(s.gr,t));j=slice(int(.09*s.NT),int(.80*s.NT),6);e=np.concatenate([np.c_[A[j,0]+q*A[j,3],A[j,1]+q*A[j,4],l[j],0*l[j]+q] for q in(-.80,.80)]);w=max(g,.15)**-.30;f=e[:,1]*.6+sd*e[:,0]
            for q in o[-5:]:
                if t-q[0]<3.5:f=np.where((e[:,3]*q[2]>0)&(np.abs(e[:,2]-q[1])<.135*w),-1e6,f)
            m=e[np.argmax(f)];k=(.55+.45*g**.4)*(.8+.3*min(h/14,1.3));o.append([t,m[2],m[3],.066*w,.21*w,np.clip(m[0]+sd*(17+4*(i%3))*k*min(1,s.hw/62),-.86*s.hw,.86*s.hw),min(max(m[1]+3+3*(i%3),.34*s.top),.78*s.top),sd])
        s.fl=np.array(o).reshape(-1,8)
    def flights(s,T):
        """out to a place of its own, one round there, and back"""
        o=[]
        for t,l,a,rl,ra,x,y,sd in s.fl[(s.fl[:,0]>T-2.5)&(s.fl[:,0]<T+1.4)]:th=2.3*sd*(T-t)+1.2;o.append([l,a,rl,ra,x+6*math.sin(th),y+3.5*math.cos(th),s.D-6+5*math.cos(th),ss(t-1.35,t-.25,T)*(1-ss(t+.45,t+2.3,T)),.95,0,0,0])
        return f32(o or np.zeros((1,12)))[-8:],min(len(o),8)
    def waves(s,T):
        o=[];F=ss(s.peak-s.open_,s.peak,T);d=1.0+.7*F
        for t,q in s.beat[(s.beat[:,0]>T-2.6)&(s.beat[:,0]<T+.2)]:o.append([(T-t)/d*1.25+.02,.115-.03*F,min(.45+.5*q,1.)*s.how.get('waves',1.),.10])
        return f32(o or [[-9,1,0,0]])
    def dusk(s,T):
        """the light goes slowly while they fly, and then for good"""
        return .22*ss(s.a,s.peak,T)+.68*ss(s.peak,s.b+.1*(s.b-s.a),T)
    def near(s,T):
        """a few strangers, close to us, at the turn of a phrase: place, speed, up, how much, character"""
        o=[]
        for i,t in enumerate(s.phrase):
            if t<s.a+.10*(s.b-s.a) or t>s.pour or abs(T-t)>4:continue
            r=np.random.default_rng(s.seed*97+i)
            for j in range(int(r.integers(1,4))):
                z=r.uniform(6.5,10.5);d=r.choice([-1,1]) if j==0 else d;v=r.uniform(8.5,11);y=r.uniform(1.2,3.6) if j==0 else y+r.uniform(-.5,.7);x=d*v*(T-t-.35*j-r.uniform(0,.3));w=s.wide*z/2.2
                if abs(x)<w+2:h=T-t+j;o.append([x,y+.3*math.sin(h*1.3+i),z,d*v,.39*math.cos(h*1.3+i),-.8,.15*d,.75,-.62-.30*math.sin(h*1.4+j),1.,.5,0,0,r.random()])
        return f32(o).reshape(-1,14)
    def start(s):
        n=s.many;q=dict(p=s.S[:,:3].copy(),v=s.S[:,3:6].copy(),up=f32(np.tile([0,1.,0],(n,1))),aim=s.S[:,:3].copy(),see=np.zeros(n,np.float32));W=120
        for k in range(W):s.move(q,s.a-(W-1-k)/FPS,1/FPS)
        return q
    def step(s,q,T,dt):s.move(q,T,dt)
    KS=dict(kp=3.2,kd=2.6,keep=10.,like=2.2,pull=36.,slow=6.,quick=28.,room=.55)
    def move(s,q,T,dt):
        k={**s.KS,**{a:s.how[a] for a in s.KS if a in s.how}};A=s.shape(T);E,ne=s.flights(T);w=s.waves(T);K_=f32([k['kp'],k['kd'],k['keep'],k['like'],k['pull'],k['slow'],k['quick']+8*ss(s.pour-.3,s.pour+.6,T),k['room'],1.5])
        C.step(s.many,P(q['p']),P(q['v']),P(q['up']),P(q['see']),P(s.M_),P(f32(s.J-T)),P(s.S),F_(s.joins),P(q['aim']),P(A),s.NT,ne,P(E),len(w),P(w),F_(T-s.a+20),F_(dt),P(K_),F_(1.5))
    def draw(s,q,T):
        L=np.empty((s.H_,s.W,3),np.float32);t=np.ones((s.H_,s.W),np.float32);late=s.how.get('late',s.dusk(T));c=s.heaven(L,T,late)
        d=(rgb('#7a5148' if s.how.get('sky','rose')=='rose' else '#6e6168')*(1-late)+rgb('#2a2230')*late);L[s.fy:s.hy]+=(L[s.fy:s.hy]*.18+d*.8-L[s.fy:s.hy])*s.far_
        w=s.waves(T);V=f32([s.cx,s.hy,s.f,s.hc,5,0,s.u,.32/FPS]);C.birds(P(t),s.W,s.H_,s.many,P(q['p']),P(q['v']),P(q['up']),P(q['see']),P(s.M_),F_(T-s.a+20),P(V),len(w),P(w),F_(s.how.get('span',.54)),F_(0.));s.shadow=t
        st=s.how.get('star',1.)*ss(s.pour+.50*(s.b-s.pour),s.b-min(.05*(s.b-s.a),.30*(s.b-s.pour)),T)
        if st>0:x,y=s.star;k=st*(1+.12*math.sin(T*2.1)+.08*math.sin(T*3.7+1));dots(L,[[x,y,.0026*s.u,2.6*k,2.5*k,2.3*k],[x,y,.011*s.u,.10*k,.10*k,.11*k],[x,y,.05*s.u,.012*k,.013*k,.016*k]])
        s.lake(L,t,T,c);ink=rgb('#0d0a0f')*(1-.5*late);L*=t[...,None];L+=ink*(1-t[...,None])
        # one or two that pass close by, too near to be sharp
        q=s.near(T)
        if len(q):m=len(q);n=np.ones((s.H_,s.W),np.float32);V[7]=.22/FPS;C.birds(P(n),s.W,s.H_,m,P(f32(q[:,:3])),P(f32(q[:,3:6])),P(f32(q[:,6:9])),P(f32(q[:,9])),P(f32(q[:,10:])),F_(T-s.a+20),P(V),1,P(f32([[-9,1,0,0]])),F_(.46),F_(.030));s.close=n
        k=s.bank[...,None];a,b=int(s.by-.2*s.u),int(s.by)+1;ink=rgb('#140f10');L[a:b]+=(ink-L[a:b])*k[a:b]
        C.reeds(P(L),s.W,s.H_,P(s.fore),len(s.fore),s.y0,P(f32([.010*s.u,2.2/s.u,s.H_,.9*s.u])),F_(T-s.a),P(f32(rgb('#0b090b'))),P(f32(np.array([.9,.55,.32])*(1-.6*late))))
        if len(q):L*=n[...,None];L+=rgb('#17131a')*(1-n[...,None])
        return L
PIECE=Flock
