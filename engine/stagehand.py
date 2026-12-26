"""cameras, places and crowds: put shots together into a film"""
from fireworks import *
import fireworks as FWK
STAND=[(None,-1.9,16.1),(1,-1.0,16.4),(3,-3.2,16.7),(0,3.2,16.6),(7,4.05,16.9),(5,4.95,16.4),(2,-7.9,18.7),(4,-6.9,19.2),(6,-3.0,19.0),(8,-1.9,19.6),(3,.3,19.3),(0,1.35,19.8),(1,2.0,19.4),(5,5.3,19.6),(2,6.3,19.3),(7,6.95,19.7),(8,-9.0,20.3),(4,11.3,19.5),(6,12.1,19.2)]
def villagers(looks=None):
    """the village on the shore of the lake; looks = [(second, (x,y) they turn to)]"""
    W=[]
    for k,(i,x,y) in enumerate(STAND):
        a=math.sin(k*2.4)*7;L=[(-50,(x*.6+a,60.))]+[(t+.2*(k%6),(gx+x*.5+a*.4,gy)) for t,(gx,gy) in (looks or [])]
        W.append(Walk([(x,y),(x+.02,y+1)],0,0,look=L,size=1.04) if i is None else Walk([(x,y),(x+.02,y+1)],0,0,0,1.,COL[i],SIZ[i],1,L,0.,seed=k+1,frost=.35))
    return W
class Film:
    """a list of shots, a list of fireworks, and one question: what does it look like at second T?"""
    def __init__(s,cues,total,elk=None,fps=30,looks=None):s.SH=[];s.cues=cues;s.total=total;s.elk=elk;s.fps=fps;s.crowd=villagers(looks);s.words=[];load(cues,elk)
    def shot(s,n,a,b,f):s.SH.append(dict(n=n,a=a,b=b,f=f));s.SH.sort(key=lambda q:q['a'])
    def say(s,lines,y,a,b,cx=.5,i=1.2,o=1.2):s.words.append((lines,y,a,b,cx,i,o))
    # ── the frozen lake (K)
    def lake_light(s,f,sc,T,k=1.):
        f.people=s.crowd;f.I=dict(night=.55,aur=.8,village=.95,tree=.30,lamps=.8,fire=.55);f.aur=.16;f.star=.85;f.focus=1/42.;f.snow=420;f.snowscale=2.2;f.snowfocus=30;f.wind=(.5,.1);f.fwk=.062;f.skyk=1.;f.hero=.50;f.folk=.13;f.zen=(.0009,.0026,.0095);f.hor=(.0105,.0200,.040);f.haze=(.0085,.0155,.031)
        f.ex=7.6*k;f.spr=smoke([c for c in SMK(sc)],T,.55,.030,6,1.15,.030,7.,10.,.22)+flames(sc,'fire',.9,T,1.5,1.3)+embers(sc.lamps['fire']['p'],T,10,4,.35,4.5)
    def adapt(s,f,T):
        """the camera closes its eye a little when the sky is bright"""
        sh=showof(scene(f.p),f.p) if f.p in Show.AIM else None      # made here if need be: else the first picture of every worker is too bright
        if sh is None:return
        W=np.exp(-np.arange(16)/7.)*np.minimum((np.arange(16)+1)/4.,1);q=float(sum(w*sh.light(T-k*.06).sum() for k,w in enumerate(W))/W.sum());f.ex*=1/(1+.045*q)
    def lake(s,a,b,V,l0=-.3,l1=.3,extra=None):
        def g(f,sc,t,T):
            s.lake_light(f,sc,T);showof(sc,'K');f.view=lerpk(V,t);f.lean=(mix(l0,l1,t/(b-a)),0);s.adapt(f,T);extra and extra(f,sc,t,T)
        s.shot('K',a,b,g)
    # ── the square under the great tree (H)
    def square(s,a,b,V,extra=None):
        def g(f,sc,t,T):
            f.people=[Shifted(m,a) for m in crowd((-1.2,40.))];f.I=dict(night=.50,aur=.8,house=1.,chapel=1.,lamps=1.,tree=.60);f.star=.8;f.view=lerpk(V,t);f.lean=(mix(-.05,.05,t/(b-a)),0);f.focus=1/16.;f.snow=600;showof(sc,'H');f.fwk=.085;f.skyk=1.;f.ex=auto_ex(sc,dict(f.I),.84);s.adapt(f,T);extra and extra(f,sc,t,T)
        s.shot('H',a,b,g)
    # ── the whole valley from above (E)
    def valley(s,a,b,V,l0=-.5,l1=.4,extra=None):
        def g(f,sc,t,T):
            f.I=dict(night=.42,aur=.7,w1=1.,w2=1.,w3=1.,w4=1.,tree=.28,lamps=.8,fire=.5);f.star=.8;f.view=lerpk(V,t);f.focus=1/130.;f.snow=300;f.snowscale=4.;f.snowfocus=60;f.spr=smoke(SMK(sc),T,.8,.04,8,1.15,.030,7.,10.,.24);bc=sc.J['beacon'];f.spr.append([*bc,3.4,.5,.22,.06,0,0,1,0,0]);showof(sc,'E');f.fwk=.040;f.skyk=.8;f.ex=auto_ex(sc,f.I,.90);f.lean=(mix(l0,l1,t/(b-a)),0);s.adapt(f,T);extra and extra(f,sc,t,T)
        s.shot('E',a,b,g)
    # ── faces round the fire, lit by the sky (G)
    def faces(s,a,b,V=None,extra=None):
        def g(f,sc,t,T):
            fire_circle(f,sc,T,t+30);f.people=[Shifted(m,a) for m in f.people];sk=SHOWS.get('light') or SHOWS.setdefault('light',Show(Place('K'),'K',s.cues));f.fwL=sk.light(T);f.fwk=2.4;f.skyk=.5;f.I=dict(night=.34,aur=.8,fire=.085,lamps=.5);f.view=lerpk(V or [(0,(-.10,.02,.70)),(b-a,(.06,.03,.64))],t);f.lean=(mix(-.05,.05,t/(b-a)),0);f.ex=auto_ex(sc,f.I,.62);extra and extra(f,sc,t,T)
        s.shot('G',a,b,g)
    def picture(s,T):
        i=[k for k,q in enumerate(s.SH) if q['a']<=T+1e-6];q=s.SH[i[-1]];f=Frame(q['n'],T);sc=scene(q['n']);f.fwL=np.zeros((3,3));f.fwk=.1;f.skyk=1.;q['f'](f,sc,T-q['a'],T);sc.foot=None
        for lines,y,a,b,cx,i_,o in s.words:
            if a<T<b:f.text=list(f.text)+[words(lines,y,fadeio(T,a,b,i_,o),cx=cx)]
        return paint(f)
