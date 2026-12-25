"""turn what the listener heard into a show: every firework here is set off by a sound in the song.
   low drums   -> shells high over the lake         sharp drums -> bursts from the ice
   small bright sounds -> comets running along      the tune    -> little lights as high as the note
   quiet -> comets, snowflakes, slow gold           loud -> more, bigger, closer together
   the biggest part is one long take, and parts that sound alike come back in their own colours"""
import math,random,numpy as np
HUE=['red','orange','gold','lime','green','teal','blue','violet','rose']
PAL=[('gold','teal','rose','white'),('rose','violet','ice','gold'),('green','gold','red','white'),('blue','orange','silver','teal'),('teal','rose','gold','violet'),('violet','gold','ice','green'),('red','gold','white','blue')]
QUIET=[('ice','silver','gold','blue'),('gold','amber','white','rose'),('teal','ice','silver','violet')]
def merge(*L):
    """sounds closer than 45 ms are one sound"""
    E=sorted((t,s,k) for k,l in enumerate(L) for t,s,*_ in l);o=[]
    for t,s,k in E:
        if o and t-o[-1][0]<.045:
            if s*(1.25 if k==0 else 1.)>o[-1][1]*(1.25 if o[-1][2]==0 else 1.):o[-1]=[o[-1][0],s,k]
        else:o.append([t,s,k])
    return o
def thin(E,gap,near):
    """keep the strongest sounds, never closer together than gap; sounds on the beat count a little more"""
    keep=[];T=[]
    for e in sorted(E,key=lambda e:-(e[1]+near(e[0]))):
        if all(abs(e[0]-t)>=gap for t in T):keep.append(e);T.append(e[0])
    return sorted(keep,key=lambda e:e[0])
class Show:
    def __init__(s,M,seed=7):
        s.M=M;s.Q=[];s.R=random.Random(seed);s.last=[];s.run=0;s.dir=1;s.k=0;s.beats=np.array(M['beats'] or [0.]);s.bars=np.array(M['bars'] or [0.]);s.beat=60/max(M['bpm'],30.);tn=[h[2] for h in M['hits']['tune']] or [70];s.lo,s.hi=np.percentile(tn,4),max(np.percentile(tn,96),np.percentile(tn,4)+5)
        for i,p in enumerate(M['sections']):s.part(i,p)
        s.ending();s.Q=[q for q in s.Q if q['t']>=0];s.Q.sort(key=lambda q:q['t'])
    def sky(s,t,kind,u,v,c,r=1.,c2=None,**k):s.Q.append(dict(t=t,w='sky',kind=kind,u=u,v=v,c=c,c2=c2 or c,r=r,**k))
    def rack(s,t,kind,i,c,h=1.,tilt=0.,**k):s.Q.append(dict(t=t,w='rack',kind=kind,i=int(i),c=c,c2=k.pop('c2',c),r=h,tilt=tilt,**k))
    def near(s,t):
        d=np.abs(s.beats-t).min();b=np.abs(s.bars-t).min();return (.35 if d<.06 else 0)+(.45 if b<.06 else 0)
    def spot(s,t,v0=.36,v1=.76,wide=.86):
        """somewhere in the sky, as far as can be from the last few"""
        s.last=[q for q in s.last if t-q[2]<2.6][-6:];side=(-1)**s.k;s.k+=1;best=None
        for _ in range(14):
            u,v=side*s.R.uniform(.04,wide),s.R.uniform(v0,v1);d=min([math.hypot(u-a,(v-b)*1.1)+(t-q)*.12 for a,b,q in s.last] or [9])
            if best is None or d>best[0]:best=(d,u,v)
        s.last.append((best[1],best[2],t));return best[1],best[2]
    def pitch(s,m):return min(max((m-s.lo)/(s.hi-s.lo),0),1)
    def step(s,by=1):
        s.run+=s.dir*by
        if s.run>8:s.run=8-(s.run-8);s.dir=-1
        if s.run<0:s.run=-s.run;s.dir=1
        return min(max(s.run,0),8)
    def part(s,i,p):
        M=s.M;a,b,L=p['start'],p['end'],p['level'];inn=lambda H:[h for h in H if a-.03<=h[0]<b-.03];low,snap,high,tune=[inn(M['hits'][k]) for k in('low','snap','high','tune')];E=merge(low,snap);beats=[t for t in M['beats'] if a-.03<=t<b-.03];bars=[t for t in M['bars'] if a-.03<=t<b-.03];who=ord(p['like'])-65;P=(QUIET[who%3] if L==0 else PAL[(who+(3 if M['mood']=='dark' else 0))%7]);bl=M['meter']*s.beat;prev=M['sections'][i-1]['level'] if i else 0;fin=p.get('finale')
        kick=[e for e in E if e[2]==0];hit=[e for e in E if e[2]==1]
        # a part with no deep drums is carried by its first beats
        want=(.6,.9,1.6,2.)[L];fill=bars+([t for t in beats if min([abs(t-b-bl*.5) for b in bars] or [9])<.2*s.beat] if L>=2 else [])
        if len(kick)<max(len(bars),1)*want:kick+=[[t,.55,0] for t in fill if all(abs(t-k[0])>.30 for k in kick)]
        rise=L>prev and i>0
        if rise and L>=2:
            for j in range(0,9,1 if L==3 else 2):s.rack(a,'fan',j,(P[0],P[1])[j%2],1.2+.12*L)
            L==3 and s.sky(a,'salute',0,.52,'white',1.1)
        if L==0:
            style=('keys','snow','gold')[(who+i)%3] if len(tune)>1.2*(b-a)/bl else ('snow','gold')[(who+i)%2]
            if style=='keys':
                for t,q,m in thin(tune,.17,s.near):j=round(s.pitch(m)*8);s.rack(t,'comet',j,HUE[j],.85+.5*min(q,1),fat=1)
                for t in bars[1::2]:s.rack(t,'mine',4,'white',.5)
            elif style=='snow':
                for k,t in enumerate(thin([[t,.5] for t in (beats[::2] if s.beat<.62 else beats)],.8,s.near)):u,v=s.spot(t[0],.38,.88,.78);s.sky(t[0],'snow',u,v,('ice','white','ice','blue')[k%4],s.R.uniform(.62,1.1))
                for t,q,m in thin(tune,.3,s.near):j=round(s.pitch(m)*8);s.rack(t,'comet',j,'silver',.45+.35*min(q,1))
            else:
                for k,t in enumerate(bars):
                    if k%(1 if bl>2.2 else 2)==0:u,v=s.spot(t,.42,.72,.72);s.sky(t,'kamuro' if k%4<2 else 'willow',u,v,('gold','amber')[k%3==2],s.R.uniform(1.05,1.35))
                for t,q,m in thin(tune,.24,s.near):s.sky(t,'pip',(s.pitch(m)*2-1)*.8,.24+.55*s.pitch(m),P[k%4] if bars else 'gold',.42)
            return
        big=[.0,.86,1.0,1.18][L];kinds=[(),('peony','chrys','pip','peony','ring','chrys'),('peony','chrys','saturn','palm','peony','crossette','spider','chrys'),('chrys','peony','crossette','saturn','peony','spider','kamuro','chrys','palm','peony')][L]
        for k,(t,q,_) in enumerate(thin(kick,[0,.46,.36,.24][L],s.near)):
            one=np.abs(s.bars-t).min()<.07;u,v=s.spot(t,.34,.74 if L<3 else .80,.80 if L<3 else .92);kd=kinds[(k+i)%len(kinds)];c=P[(k+(0 if one else 1))%4] if not fin else HUE[(k*5+i)%9]
            s.sky(t,kd,u,v,'gold' if kd in('kamuro','palm') and k%2 else c,big*(.72+.34*min(q,1.1))*(1.16 if one else 1.),c2=P[(k+2)%4] if kd in('peony','saturn','crossette') else None)
            if L==3 and one:s.sky(t,('peony','chrys','ring')[k%3],-u,v*.86,c,big*.8,c2=P[(k+1)%4])
        for k,(t,q,_) in enumerate(thin(hit,[0,.40,.32,.24][L],s.near)):
            j=(1,3,2,0)[(k+i)%4];h=[0,.75,.98,1.15][L]*(.7+.4*min(q,1.1));s.rack(t,'mine',j,'white' if k%4<3 else P[1],h);s.rack(t,'mine',8-j,'white' if k%4<3 else P[1],h)
            if L>=2 and q>.6:u,v=s.spot(t,.46,.86,.8);s.sky(t,'salute' if L==2 else ('peony','salute','crackle')[k%3],u,v,'white' if L==2 or k%3==1 else P[k%4],.5 if L==2 else .74)
        for k,(t,q,_) in enumerate(thin([[*h[:2],0] for h in high],[0,.20,.16,.11][L],s.near)):
            j=s.step(1 if L<3 else 1+k%2);c=P[(k//8)%2*3 if L<3 else k%4];h=[0,.62,.84,1.25][L]*(.75+.35*min(q,1.));s.rack(t,'comet',j,c,h);L==3 and s.rack(t,'comet',8-j,c,h)
        for k,(t,q,m) in enumerate(thin(tune,[0,.22,.24,.30][L],s.near)):
            w=s.pitch(m);j=round(w*8)
            if L<3:s.sky(t,'pip',(w*2-1)*.84,.20+.52*w,HUE[j],.40+.12*min(q,1));L==1 and s.rack(t,'comet',j,HUE[j],.8)
        if L>=2:
            for k,t in enumerate(bars):
                if k%4==0 and k:
                    for j in ((1,4,7) if L==2 else range(0,9)):s.rack(t,'fan',j,(P[0],'gold')[j%2],1.05+.12*L)
        if L==3:
            n=max(1,round((b-a)/14.));d=(b-a)/n
            for k in range(n):
                for j in range(0,9,1 if fin else 2):s.rack(a+k*d+(.0 if k else .3),'fount',j,HUE[j] if fin else (P[k%4],'gold')[j%2],1.25,dur=d-.4)
        if fin:
            for k,t in enumerate(beats):
                if t>a+(b-a)*.45:u,v=s.spot(t+s.beat/2,.34,.86,.94);s.sky(t+s.beat/2,('peony','strobe','spider','crackle')[k%4],u,v,HUE[(k*4+1)%9],.80)
    def ending(s):
        """the last big sound gets the last big thing in the sky"""
        M=s.M;E=[h for h in merge(M['hits']['low'],M['hits']['snap']) if h[0]<=M['music_ends']+.05];s.last_hit=None
        if not E:return
        top=max(e[1] for e in E);C=[e for e in E if e[1]>.42*top and e[0]>M['music_ends']-7.];t=(max(C,key=lambda e:e[1]*(1+.06*(e[0]-M['music_ends']))) if C else E[-1])[0];lv=[p for p in M['sections'] if p['start']-.05<=t][-1];n=[p for p in M['sections'] if p.get('finale')][0];s.last_hit=t;soft=max(lv['level'],M['sections'][max(lv['bar'] and M['sections'].index(lv)-1,0)]['level'])<2
        for k,(u,v,r) in enumerate(((0,.66,1.7),(-.50,.52,1.4),(.50,.52,1.4),(-.86,.40,1.2),(.86,.40,1.2)) if not soft else ((0,.62,1.5),(-.46,.5,1.1),(.46,.5,1.1))):s.sky(t,'crown' if not soft else 'kamuro',u,v,'gold',r)
        for j in range(0,9,1 if not soft else 2):s.rack(t,'fan',j,'gold',1.5 if not soft else 1.);soft or s.rack(t,'mine',j,'white',1.2)
        # the finale's own last beat, when the song goes on after it
        e=[b for b in M['beats'] if b<n['end']+.06]
        if e and t-n['end']>5:
            q=min(M['bars'],key=lambda b:abs(b-n['end']))
            for u,v,r in((0,.68,1.75),(-.52,.54,1.4),(.52,.54,1.4)):s.sky(q,'crown',u,v,'gold',r)
def film(M,title=None,by=None,end=None,elk=None,seed=7,fps=30):
    """the whole film for one song: fireworks, cameras, words"""
    from stagehand import Film,ss,mix,np as _n
    S=Show(M,seed);bars=list(M['bars']) or [0.];last=S.last_hit or M['music_ends'];total=max(M['music_ends'],last)+4.6;total=max(total,min(M['seconds'],total+3));sec=M['sections'];hot=[p['start'] for p in sec if p['level']>=2]
    if elk is not None:
        fin=[p for p in sec if p.get('finale')][0];elk=float(elk) if elk is not True else max(fin['end'],0.);total=max(total,elk+26.)
    looks=[]
    for k,t in enumerate(hot[:6]):looks.append((t,((-14,14,0)[k%3],90)))
    F=Film(S.Q,round(total*fps)/fps,elk,fps,looks);T_=F.total;beats=_n.array(M['beats'] or [0.]);en=M['energy'] or [.5];mid=[(a+b)/2 for a,b in zip(bars,bars[1:]+[bars[-1]+2.])]
    lvl=[p['level'] for p in sec];st=[p['start'] for p in sec]
    def feel(f,sc,t,T):
        """the tree breathes on every beat, and the northern lights grow when the music is quiet"""
        i=int(_n.searchsorted(beats,T+1e-3))-1;L=lvl[max(sum(q<=T+1e-3 for q in st)-1,0)];e=float(_n.interp(T,mid,en[:len(mid)]+[en[-1]]*(len(mid)-len(en)))) if len(mid)>1 else .5
        if i>=0 and T<M['music_ends'] and 'tree' in f.I:f.I['tree']*=1+(.18,.34,.50,.60)[L]*math.exp(-(T-beats[i])/(.22*S.beat/.5))
        if f.p=='K':f.aur=mix(.55,.13,min(e/.8,1.))
        if elk is not None and f.p=='K':a=ss(elk+1,elk+14,T);n=ss(elk-3,elk+3,T);f.aur=mix(f.aur,1.05,a);f.star=mix(.85,1.55,n);f.snow=mix(420,300,n)
        f.fade=(ss(.05,min(1.4,max(.5,bars[0]+.4)),T)*(1-ss(T_-2.0,T_-.1,T)),)*3
    def face(f,sc,t,T):f.fwL=f.fwL/(1+.8*f.fwL);feel(f,sc,t,T)
    near=lambda t:min(bars,key=lambda b:abs(b-t))
    # where the camera is: cuts fall on the first beat of a bar
    KV=[((.0,.0,.965),(.0,-.03,.93)),((.12,.03,.86),(.04,.01,.93)),((-.12,.03,.86),(-.04,.01,.93)),((.0,-.13,.88),(.0,.0,.96)),((.0,.02,.95),(.0,-.05,.90))];HV=[((.0,.20,.94),(.0,.25,1.)),((.0,.16,.96),(.0,.22,1.))];EV=[((.05,.20,.86),(.0,.25,.94)),((-.04,.25,.96),(.02,.25,.92))]
    cuts=[];kn=hn=en_=0
    bl=float(_n.median(_n.diff(bars))) if len(bars)>2 else 2.;order=0
    for i,p in enumerate(sec):
        a=0. if i==0 else p['start'];b=T_ if i==len(sec)-1 else p['end']
        if p['level']==3 or elk is not None and b>elk-.1 and a>=0 and (a>=elk-.1):cuts.append([a,b,'K',p['level']]);continue
        want=(8.5,7.5,6.0)[p['level']];t=a;first=i==0
        while b-t>.2:
            q=near(t+want*(1.25 if first and t==a else 1.));q=q if t+2.4<q<b-2.4 and b-t>want*1.45 else b
            if elk is not None and t<elk<q:q=elk if elk-t>2.4 else q
            if first and t==a:w='K'
            elif p['level']==0:w='KGKE'[order%4]
            else:w='KHKEKG'[order%6]
            if cuts and w==cuts[-1][2]!='K':w='K'
            if w=='G' and q-t>6.5:w='H'
            if q>T_-.05:w='K'
            cuts.append([t,q,w,p['level']]);t=q;order+=1
    m=[]
    for c in cuts:    # neighbours in the same place become one long take
        if m and m[-1][2]==c[2]=='K' and (m[-1][3]==3 and c[3]==3 or m[-1][1]-m[-1][0]<3.):m[-1][1]=c[1];m[-1][3]=max(m[-1][3],c[3])
        else:m.append(list(c))
    for k,(a,b,w,L) in enumerate(m):
        d=b-a
        if w=='K':
            if k==0 and d>5.5:V=[(0,(.0,-.50,.50)),(min(d*.42,4.6),(.0,-.44,.58)),(min(d*.88,9.),(.0,-.08,.87)),(d,(.0,-.05,.90))] if title else [(0,(.0,-.42,.60)),(min(d*.7,7.),(.0,-.06,.90)),(d,(.0,-.03,.93))]
            elif elk is not None and b>elk:
                e=max(elk-a,0.);V=[(0,(.0,.0,.965)),(e+1.,(.0,.0,.965)),(e+8.,(.0,.16,.90)),(max(d,e+9.),(.0,.20,.90))]
            elif L==3 and d>9:V=[(0,(.0,-.03,.93)),(d*.35,(.0,-.10,.95)),(d*.75,(.0,-.02,.97)),(d,(.0,.0,.97))]
            elif b>T_-.05:V=[(0,(.0,.0,.95)),(d,(.0,.02,.97))]
            else:v0,v1=KV[kn%5];kn+=1;V=[(0,v0),(d,v1)]
            F.lake(a,b,V,(-.3,.3)[k%2],(.3,-.3)[k%2],extra=feel)
        elif w=='H':v0,v1=HV[hn%2];hn+=1;F.square(a,b,[(0,v0),(d,v1)],extra=feel)
        elif w=='E':v0,v1=EV[en_%2];en_+=1;F.valley(a,b,[(0,v0),(d,v1)],(-.5,.5)[en_%2],(.4,-.4)[en_%2],extra=feel)
        else:F.faces(a,b,extra=face)
    if title:
        z=min((m[0][1]-m[0][0])*.52,5.8);lines=[(title,'cg500',84 if len(title)<30 else 62,.03)]
        if by:lines.append((by,'cg500i',52,.012))
        F.say(lines,.40,.7,max(z,3.6),i=.8,o=.8)
    if end:F.say([(end,'cg500i',44,.012)],.84,T_-4.6,T_-.5,i=.8,o=.6)
    F.cuts=m;F.show=S;F.M=M;return F
