"""everything that grows in Wickhollow, built leaf by leaf after Christopher's drawings"""
import numpy as np
from shapes import *
LEAF_=[.0,.55,.9,1.,.82,.45,.0]; BLADE=[1.,.95,.8,.5,.0]; PETAL=[.18,.62,1.,.92,.5,.0]; STRAP=[.35,.9,1.,.98,.92,.72,.0]
def spruce(seed,H=6.3,Rm=1.6):
    r=np.random.default_rng(seed); h=Heap(); y=np.linspace(0,H,24); sway=np.c_[np.sin(y*.5+seed)*.04,y,np.cos(y*.4+seed)*.04]; rad=.115*(1-y/H)**.8+.010; tube(h,'bark',sway,rad,10,(1,1,1),vscale=.6); B,D,LN,AO,CO=[],[],[],[],[]; z=.55
    while z<H-.10:
        f=1-z/H; nb=int(6+3*f+r.integers(0,2)); a0=r.uniform(0,6.28)
        for b in range(nb):
            a=a0+b*6.283/nb+r.normal(0,.16); R=(Rm*f**.88*r.uniform(.74,1.12)+.07); out=np.array([np.cos(a),0,np.sin(a)]); sd=np.array([-np.sin(a),0,np.cos(a)]); m=max(int(R/.035),4); t=np.linspace(0,1,m); drop=(-.30*t-.16*t**2+.24*t**4)*R*(.55+.75*f)+ (1-f)*.30*R*t; x0=np.array([np.interp(z,y,sway[:,0]),z+r.normal(0,.03),np.interp(z,y,sway[:,2])]); bp=x0+out*(t*R)[:,None]+np.c_[np.zeros(m),drop,np.zeros(m)]; tube(h,'bark',bp[::max(m//7,1)],np.linspace(.016*f+.005,.002,len(bp[::max(m//7,1)])),4,(.8,.8,.8))
            for sg in(-1,1,0):
                k=np.arange(1,m); tl=(.30*np.sin(np.pi*np.clip(t[k]*.92+.10,0,1))**.7+.03)*min(R,1.)*r.uniform(.7,1.2,len(k))*(.55 if sg==0 else 1.); dr=unit(out*.62+sd*sg*.80+np.array([0,-.22 if sg else -.75,0])+r.normal(0,.13,(len(k),3))); q=np.maximum((tl/.0085).astype(int),3); i=np.repeat(np.arange(len(k)),q); u=np.concatenate([np.linspace(.02,1,c) for c in q]); p=bp[k][i]+dr[i]*(tl[i]*u)[:,None]+np.array([0,-1,0])*(tl[i]*u**2*.22)[:,None]
                sp=unit(r.normal(0,1,(len(i),3))); nd=unit(dr[i]*.85+sp*.75+np.array([0,.12,0])); B.append(p); D.append(nd); LN.append(r.uniform(.013,.023,len(i))*(1.15-.4*u)); AO.append(np.clip(.30+.75*t[k][i]*.8+.25*u,0,1)); CO.append(np.clip(.65+.6*u*t[k][i]+r.normal(0,.10,len(i)),.4,1.5))
        z+=(.105+.12*f)*r.uniform(.8,1.2)
    B,D,LN,AO,CO=map(np.concatenate,(B,D,LN,AO,CO)); needles(h,'needle',B,D,LN,.0021,np.c_[.026*CO,.050*CO,.060*CO],AO); return h.out()
def tuft(seed,n=70,H=.34,R=.13,c0=(.030,.050,.030),c1=(.12,.16,.07)):
    r=np.random.default_rng(seed); h=Heap(); a=r.uniform(0,6.28,n); q=np.sqrt(r.uniform(0,1,n))*R; out=np.c_[np.cos(a),np.zeros(n),np.sin(a)]; L=H*r.uniform(.45,1.15,n); d=unit(out*(q/R*.55+r.uniform(0,.25,n))[:,None]+[0,1,0]); k=r.uniform(.65,1.25,(n,1)); mix=r.uniform(0,1,(n,1)); leaves(h,'leaf',out*q[:,None],d,-out,L,r.uniform(.0022,.0042,n),BLADE,r.uniform(.3,1.5,n),.35,np.asarray(c0)*k,np.asarray(c1)*k*(.6+.6*mix),ao=.75); return h.out()
def blossoms(h,p,nr,R,col,r,petals=5,mat='petal',heart=(.75,.50,.10),point=1.,open_=1.0):
    """simple flowers, all at once"""
    n=len(p); s,u=frame(nr); s2=np.cross(nr,s); a=(np.arange(petals)*2*np.pi/petals)[None]+r.uniform(0,6.28,n)[:,None]; d=(s[:,None]*np.cos(a)[...,None]+s2[:,None]*np.sin(a)[...,None]).reshape(-1,3); nn=np.repeat(nr,petals,0); dd=unit(d*open_+nn*.55); up=unit(nn-d*.3); L=np.repeat(R,petals); c=np.repeat(col,petals,0)*r.uniform(.82,1.15,(n*petals,1)); sh=[.25,.75,1.,.8*(1-.45*(point-1)),.0] if point>1 else [.25,.75,1.,.95,.55]; leaves(h,mat,np.repeat(p,petals,0),dd,up,L,L*(.30 if point>1 else .42),sh,.9,.25,c*.75,c*1.15); 
    if heart is not None: needles(h,mat,np.repeat(p,6,0)+0,unit(np.repeat(nr,6,0)+r.normal(0,.35,(n*6,3))),np.repeat(R,6)*.55,np.repeat(R,6)*.05,np.tile(np.asarray(heart,float),(n*6,1)))
    return h
def bush(seed,W=1.5,H=1.0,D=.9,nf=520,nl=2300):
    r=np.random.default_rng(seed); h=Heap(); k=9; C=np.c_[r.uniform(-.36,.36,k)*W,r.uniform(.28,.66,k)*H,r.uniform(-.3,.3,k)*D]; S=np.c_[r.uniform(.20,.30,k)*W,r.uniform(.24,.36,k)*H,r.uniform(.26,.36,k)*D]
    def surf(n,lo,hi): i=r.integers(0,k,n*3); d=unit(r.normal(0,1,(n*3,3))+[0,.25,0]); p=C[i]+d*S[i]*r.uniform(lo,hi,n*3)[:,None]; q=((p[:,None]-C[None])/S[None]); ok=((q**2).sum(2)<.80).sum(1)==0; ok|=(np.arange(n*3)%5==0); ok&=p[:,1]>.03; return p[ok][:n],unit(d[ok][:n]/S[i][ok][:n])
    for j in range(k): tube(h,'bark',np.array([[C[j,0]*.15,0,C[j,2]*.15],[C[j,0]*.5,C[j,1]*.5,C[j,2]*.5],C[j]]),[.016,.011,.006],5)
    p,n_=surf(nl,.55,1.05); g=r.uniform(.6,1.3,(len(p),1)); leaves(h,'leaf',p,unit(n_+r.normal(0,.6,p.shape)),n_+[0,.6,0],r.uniform(.035,.065,len(p)),r.uniform(.012,.020,len(p)),LEAF_,.7,.35,np.array([.020,.042,.026])*g,np.array([.045,.075,.040])*g,ao=.7)
    p,n_=surf(nf,.98,1.12); w=r.uniform(0,1,(len(p),1)); c=np.array([.30,.012,.12])*(1-w)+np.array([.50,.03,.33])*w; blossoms(h,p,unit(n_+r.normal(0,.35,p.shape)),r.uniform(.026,.046,len(p)),c*r.uniform(.5,1.3,(len(p),1)),r,6,point=2.); return h.out()
IVY=np.array([(0,0),(.28,-.10),(.52,.10),(.36,.34),(.62,.58),(.26,.62),(0,1.05),(-.26,.62),(-.62,.58),(-.36,.34),(-.52,.10),(-.28,-.10)])
def ivy(seed,H=1.,W=.35,n=60):
    """hangs down from 0"""
    r=np.random.default_rng(seed); h=Heap(); y=np.linspace(0,-H,20)
    for q in range(3): 
        x0,z0=r.uniform(-.3,.3)*W,r.uniform(0,.05); m=int(20*(1 if q==0 else r.uniform(.4,.8))); m=max(m,6); pa=np.c_[x0+np.cumsum(r.normal(0,.012,m)),y[:m],z0+np.cumsum(r.normal(0,.006,m))]; tube(h,'bark',pa,.0035,5,(.6,.7,.5)); k=n//3; t=np.sort(r.uniform(0,1,k)); p=np.stack([np.interp(t*(m-1),np.arange(m),pa[:,i]) for i in range(3)],1); a=r.uniform(-1.4,1.4,k); d=unit(np.c_[np.sin(a),-np.cos(a)*.9-.25,r.uniform(.1,.7,k)]); g=r.uniform(.6,1.4,(k,1)); fans(h,'leaf',p+d*.012,d,np.c_[d[:,0]*.3,.45*np.ones(k),np.ones(k)],r.uniform(.045,.085,k)*(1.1-.5*t),IVY,np.array([.055,.085,.045])*g,np.array([.022,.045,.032])*g,.12)
    return h.out()
def fern(seed,L=.42,n=11,c=(.05,.12,.03)):
    r=np.random.default_rng(seed); h=Heap()
    for i in range(n):
        a=i*2.4+r.uniform(-.3,.3); out=np.array([np.cos(a),0,np.sin(a)]); l=L*r.uniform(.7,1.1); k=26; t=np.linspace(.05,1,k); arc=np.c_[np.zeros(k),l*(1.25*t-.95*t**2.2),np.zeros(k)]+out*(l*(.35*t+.55*t**2))[:,None]; tube(h,'leaf',arc,np.linspace(.0024,.0006,k),4,(.05,.05,.02)); tg=unit(np.gradient(arc,axis=0)); sd=np.cross(tg,np.cross(out,[0,1,0])*0+np.array([0,1,0])); sd=unit(np.cross(tg,[0,1,0])); up=unit(np.cross(sd,tg))
        for s in(-1,1): pl=l*.30*np.sin(np.pi*np.clip(t*.86+.12,0,1))**.8+.004; g=r.uniform(.7,1.25,(k,1)); leaves(h,'leaf',arc,unit(sd*s+tg*.35),up,pl,pl*.15+.002,[.6,1.,.95,.7,.35,0],.6,.1,np.asarray(c)*g*.8,np.asarray(c)*g*1.3)
    return h.out()
def hartstongue(seed,L=.36,n=10):
    r=np.random.default_rng(seed); h=Heap(); a=np.arange(n)*2.4+r.uniform(-.3,.3,n); out=np.c_[np.cos(a),np.zeros(n),np.sin(a)]; l=L*r.uniform(.65,1.1,n); leaves(h,'leaf',out*.02,unit(out*r.uniform(.3,.8,(n,1))+[0,1,0]),-out,l,l*.085,[.3,.75,.95,1.,1.,.97,.9,.75,.5,0],r.uniform(.9,1.9,n),.3,(.035,.10,.018),(.08,.20,.035),wave=.35); return h.out()
def mantle(seed,R=.26,n=16):
    """lady's mantle: round pleated leaves, small yellow stars above"""
    r=np.random.default_rng(seed); h=Heap(); a=np.arange(n)*2.4; q=np.sqrt(np.linspace(.03,1,n))*R; p=np.c_[np.cos(a)*q,.05+.12*(1-q/R)+r.uniform(0,.03,n),np.sin(a)*q]; th=np.linspace(-2.7,2.7,23); rr=1+.10*np.cos(th*9*.5*2); O=np.c_[np.sin(th)*rr*.55,.42+np.cos(th)*rr*.55]; out=np.c_[np.cos(a),np.full(n,.12),np.sin(a)]; fans(h,'leaf',p-out*.03,out,np.c_[out[:,0]*.4,np.ones(n),out[:,2]*.4],r.uniform(.07,.115,n),O,(.10,.13,.075),(.17,.21,.14),.16)
    for i in range(n): tube(h,'leaf',np.array([[0,0,0],p[i]*[.5,.8,.5],p[i]]),.0018,4,(.08,.10,.03))
    m=130; b=r.integers(0,6,m); aa=b*1.05; f=np.c_[np.cos(aa)*.10,.22+.05*np.sin(b*3.),np.sin(aa)*.10]+r.normal(0,.022,(m,3)); blossoms(h,f,unit(r.normal(0,.4,(m,3))+[0,1,0]),np.full(m,.0085),np.tile([.42,.40,.08],(m,1)),r,5,heart=None); return h.out()
def rose(seed):
    r=np.random.default_rng(seed); h=Heap()
    for j in range(3):
        a=j*2.1+r.uniform(-.4,.4); top=np.array([np.cos(a)*.11,.30+.09*r.uniform(-1,1),np.sin(a)*.11]); pa=np.array([[0,0,0],top*[.35,.5,.35],top]); tube(h,'leaf',pa,[.006,.005,.0045],6,(.05,.09,.04)); ax=unit(top+[0,.4,0]); s,_=frame(ax[None]); s=s[0]; s2=np.cross(ax,s); k=34; t=np.arange(k)/k; an=np.arange(k)*2.399; d=unit(s*np.cos(an)[:,None]+s2*np.sin(an)[:,None]); op=.15+1.25*t; dd=unit(ax*np.cos(op)[:,None]+d*np.sin(op)[:,None]); R=.022+.034*t; g=(1.1-.5*(1-t))[:,None]; leaves(h,'petal',top+d*(.004+.010*t)[:,None],dd,unit(ax*np.sin(op)[:,None]-d*np.cos(op)[:,None]),R,R*.62,[.45,.85,1.,1.,.75,.2],-.8+1.7*t,-.35,np.array([.20,.004,.03])*g,np.array([.55,.03,.12])*g)
        q=pa[1]+(top-pa[1])*np.array([[.1],[.45],[.75]]); an=r.uniform(0,6.28,3); leaves(h,'leaf',q,np.c_[np.cos(an),.35*np.ones(3),np.sin(an)],(0,1,0),.075,.026,LEAF_,.7,.3,(.025,.06,.03),(.05,.10,.05))
    return h.out()
def lavender(seed,n=26):
    r=np.random.default_rng(seed); h=Heap(); a=r.uniform(0,6.28,n); L=r.uniform(.22,.36,n); d=unit(np.c_[np.cos(a)*.42,np.ones(n),np.sin(a)*.42]*[r.uniform(.6,1.2),1,r.uniform(.6,1.2)])
    for i in range(n):
        t=np.linspace(0,1,7)[:,None]; pa=d[i]*L[i]*t+np.array([d[i][0],0,d[i][2]])*.10*t**2; tube(h,'leaf',pa,.0013,4,(.06,.09,.05)); k=42; u=np.repeat(np.linspace(.62,1.05,7),6); an=np.arange(k)*1.05; s,uu=frame(d[i:i+1]); b=pa[0]+(pa[-1]-pa[0])*u[:,None]; o=s[0]*np.cos(an)[:,None]+uu[0]*np.sin(an)[:,None]; leaves(h,'petal',b,unit(o+d[i]*.8),d[i],.013,.0045,PETAL,.6,.2,np.tile([.16,.07,.34],(k,1))*r.uniform(.6,1.3,(k,1)),(.36,.18,.62))
    m=60; a=r.uniform(0,6.28,m); o=np.c_[np.cos(a),r.uniform(.6,1.6,m),np.sin(a)]; leaves(h,'leaf',np.zeros((m,3)),o,-o*[1,0,1]+[0,.1,0],r.uniform(.07,.16,m),.0035,BLADE,.6,.3,(.07,.09,.06),(.14,.17,.12)); return h.out()
def trumpet(h,base,ax,L,R,open_,r,glow=1.,seedcol=(.80,.84,.95)):
    """one moonpetal flower: a white trumpet with five points and a blue star deep inside. open_: 0 a furled bud, 1 wide open"""
    s,_=frame(np.asarray(ax,float)[None]); s=s[0]; ax=unit(np.asarray(ax,float)); s2=np.cross(ax,s); m,k=26,60; t=np.linspace(0,1,m); a=np.arange(k)*2*np.pi/k; five=np.cos(a*5)
    tw=(1-open_)*2.6*t[:,None]+a[None]; rim=np.clip((t-.62)/.38,0,1); rad=(.055+.10*t**1.2+.10*np.sin(np.pi*np.clip(t*1.15,0,1))*(1-open_)*.7)+open_*(rim**1.7)*.90+open_*.16*t**3; rad=rad[:,None]*(1+(.10+.10*open_)*five[None]*rim[:,None]**1.5+(1-open_)*.35*np.abs(np.cos(a*2.5))[None]*t[:,None]*np.where(t[:,None]>.9,.3,1)); clo=(1-open_)*np.clip((t-.72)/.28,0,1)**1.4; rad=rad*(1-clo[:,None]*.93)
    z=t*(1-.18*open_*rim)-open_*rim**3*.20; z=z[:,None]+open_*.055*five[None]*rim[:,None]**2+.012*np.sin(a*15)[None]*rim[:,None]*open_; Q=base+ax*(z*L)[...,None]+(s*np.cos(tw)[...,None]+s2*np.sin(tw)[...,None])*(rad*R)[...,None]
    du=np.roll(Q,-1,1)-np.roll(Q,1,1); dv=np.gradient(Q,axis=0); N=unit(np.cross(du,dv)); star=np.clip(five,0,1)[None]**2*np.clip(1-np.abs(t-.70)*3.2,0,1)[:,None]+np.clip(1-t*1.5,0,1)[:,None]*.6; vein=np.clip(np.cos(a*5),0,1)[None]**14*t[:,None]; C=np.asarray(seedcol)*(1-.8*star[...,None])+np.array([.18,.38,.95])*(.8*star[...,None]); C=C*(1-.16*vein[...,None]); C=C*np.where((t<.16)[:,None,None],[.45,.75,.35],1.); i,j=np.meshgrid(np.arange(m-1),np.arange(k),indexing='ij'); q=(i*k+j).ravel(); q2=(i*k+(j+1)%k).ravel(); F=np.r_[np.c_[q,q2,q+k],np.c_[q2,q2+k,q+k]]; U=np.stack(np.broadcast_arrays(a[None]/6.2832,t[:,None]),-1); h.add(Q.reshape(-1,3),N.reshape(-1,3),F,'moonpetal',C.reshape(-1,3),U.reshape(-1,2))
    if open_>.25: needles(h,'glowbit',np.tile(base+ax*L*.25,(5,1)),unit(ax+(s*np.cos(np.arange(5)*1.257)[:,None]+s2*np.sin(np.arange(5)*1.257)[:,None])*.14),L*.62*open_,L*.012,np.tile([1.,.9,.55],(5,1)))
    leaves(h,'leaf',np.tile(base,(5,1)),unit(ax*1.+(s*np.cos(np.arange(5)*1.257)[:,None]+s2*np.sin(np.arange(5)*1.257)[:,None])*.35),(s*np.cos(np.arange(5)*1.257)[:,None]+s2*np.sin(np.arange(5)*1.257)[:,None]),L*.26,L*.05,LEAF_,.5,.2,(.05,.10,.04),(.09,.16,.07))
HEART=np.array([(0,0),(.16,-.10),(.38,-.04),(.50,.20),(.44,.48),(.26,.76),(0,1.05),(-.26,.76),(-.44,.48),(-.50,.20),(-.38,-.04),(-.16,-.10)])
FLOWERS=[((.015,.355,.03),(.10,.80,.62),1.,1.),((-.135,.250,.055),(-.62,.55,.62),.92,.86),((.150,.215,.045),(.70,.42,.62),.90,.92),((.090,.335,-.07),(.55,.75,-.45),.70,.55),((-.075,.150,.105),(-.35,.45,.85),.62,.40),((-.055,.335,-.075),(-.4,.8,-.5),.78,.7)]
def moonpetal(seed=1,open_=1.,scale=1.,skip=()):
    """the herb she comes for. open_ 0..1 lets it wake"""
    r=np.random.default_rng(seed); h=Heap()
    for j,(p,ax,sz,late) in enumerate(FLOWERS):
        p=np.array(p)*scale; m=9; t=np.linspace(0,1,m)[:,None]; side=np.array([p[0],0,p[2]]); pa=side*(1.5*t-.5*t**2)*t+np.array([0,p[1],0])*(1-(1-t)**1.35); pa,t,m=(pa[:6],t[:6],6) if j in skip else (pa,t,m); tube(h,'leaf',pa,np.linspace(.0052,.0030,m)*scale,7,(.055,.095,.045)); o=np.clip(open_*1.5-(1-late)*.7,0,1); o=o*o*(3-2*o)*(.45+.55*late)
        if j not in skip: trumpet(h,pa[-1],np.array(ax),.098*sz*scale,.066*sz*scale,o,r)
        k=4; q=np.array([.22,.42,.62,.80]); b=np.stack([np.interp(q,t[:,0],pa[:,i]) for i in range(3)],1); a=r.uniform(0,6.28,k); d=np.c_[np.cos(a),r.uniform(-.1,.5,k),np.sin(a)]; tube(h,'leaf',np.array([b[0],b[0]+d[0]*.02*scale]),.0015*scale,4,(.05,.09,.04)); g=r.uniform(.8,1.25,(k,1)); fans(h,'leaf',b,d,(0,1,0),r.uniform(.050,.082,k)*scale,HEART,np.array([.040,.085,.045])*g,np.array([.020,.050,.032])*g,.10)
    a=np.arange(9)*.7; fans(h,'leaf',np.c_[np.cos(a)*.02,np.full(9,.02),np.sin(a)*.02]*scale,np.c_[np.cos(a),np.full(9,.35),np.sin(a)],(0,1,0),r.uniform(.07,.11,9)*scale,HEART,(.036,.075,.040),(.018,.045,.028),.10); return h.out()
def sprig(seed=5,scale=1.):
    """one picked flower, its stem ending at 0,0,0"""
    r=np.random.default_rng(seed); h=Heap(); t=np.linspace(0,1,10)[:,None]; p=np.array([.012,.150,.018])*scale; pa=np.array([p[0],0,p[2]])*(1.5*t-.5*t*t)*t+np.array([0,p[1],0])*t; tube(h,'leaf',pa,np.linspace(.0042,.0030,10)*scale,8,(.055,.095,.045)); trumpet(h,pa[-1],np.array([.12,.86,.42]),.105*scale,.070*scale,1.,r)
    q=np.array([.30,.52,.74]); b=np.stack([np.interp(q,t[:,0],pa[:,i]) for i in range(3)],1); a=np.array([.6,2.9,4.6]); d=np.c_[np.cos(a),[.2,.3,.1],np.sin(a)]; fans(h,'leaf',b,d,(0,1,0),np.array([.058,.050,.040])*scale,HEART,(.040,.085,.045),(.020,.050,.032),.10); return h.out()
