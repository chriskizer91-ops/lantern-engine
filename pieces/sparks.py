"""sixty thousand sparks that gather into anything you like: words, a countdown, a photo, a logo, the lyrics of the song.
with no wishes they build patterns that turn in space: twelve rings (one for each note), a knot, a spiral of stars, a sheet of waves, a ball.

wishes (--set name=value):
   say="HAPPY|NEW YEAR"      words, one after another, each arriving on a bar.  | parts them.  * alone is a pattern
   lyrics=song.lrc           a lyrics file with times ([01:12.30]the words): every line arrives when it is sung.  song.lrc beside the song is NOT taken by itself
   photo=me.jpg              a photo or logo (bright things on dark work best).  several: a.jpg|b.jpg.  shown after the words, or alone
   count=10 at=60 then=2027  a countdown that reaches zero at second 60, bursts, and becomes the last word.  without at: the biggest moment of the song
   shapes="rings,knot"       only these patterns: rings knot spiral waves ball ribbon (and stars: scattered over the whole sky)
   cues=[[t,"word","10"],…]   everything by hand: the second it is complete, what (word shape photo burst), which
   every=1.0                 seconds between the numbers (else the beats that come nearest to a second)
   colour="#ffd9a0"          one colour for the words (else warm white)
   gold=1                    the patterns in gold and ice instead of the colours of the notes
   n=60000                   how many sparks"""
from kit import *
import re
C=fast('sparks')
def smooth(u):u=np.clip(u,0,1);return u*u*u*(u*(u*6-15)+10)
BURST=3.4
# ── patterns.  each spark i of n gets a place (x right, y up, z away; 1 = the nearer edge) and a number 0..1 that decides which note lights it
def rings(n,R,ax,ay):
    k=np.arange(n)%12;a=R.random(n)*TAU;r=.16+.078*k+R.normal(0,.0042,n);return np.stack([r*np.cos(a),r*np.sin(a),.11*np.sin(a*3+k*.55)*(.3+r)],1),k/12
def knot(n,R,ax,ay,p=2,q=5):
    a=np.arange(n)/n*TAU*p;b=R.random(n)*TAU;w=.085;r=.52+.24*np.cos(q*a/p);c=np.stack([r*np.cos(a),r*np.sin(a),.30*np.sin(q*a/p)],1);t=np.roll(c,-1,0)-c;t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;u=np.cross(t,[0,0,1.]);u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;v=np.cross(t,u);b=np.round(b/TAU*14)/14*TAU+a*3;return c+(u*np.cos(b)[:,None]+v*np.sin(b)[:,None])*w,(np.arange(n)/n)
def spiral(n,R,ax,ay):
    u=R.random(n)**.62;arm=R.integers(0,5,n);a=arm/5*TAU-u*5.2+R.normal(0,.10+.05*(1-u),n);r=.05+u*1.15;return np.stack([r*np.cos(a),r*np.sin(a),R.normal(0,.035,n)*(1.2-u)],1),u
def waves(n,R,ax,ay):
    m=46;row=np.arange(n)%m;x=(np.arange(n)//m/(n//m+1)*2-1)*ax*1.08;v=row/m;z=v*2.2-.6;y=-.55*ay*.8+.30*np.sin(x*2.6+v*7)*np.cos(x*1.1-v*4)*(.4+v)+v*.5;return np.stack([x,y,z],1),np.clip((x/ax+1)/2,0,.999)
def ball(n,R,ax,ay):
    m=34;row=np.arange(n)%m;la=((row+.5)/m-.5)*math.pi;w=np.cos(la);keep=R.random(n);a=R.random(n)*TAU;bad=keep>w+.08;la=np.where(bad,la*.35,la);w=np.cos(la);r=.78;return np.stack([r*w*np.cos(a),r*np.sin(la),r*w*np.sin(a)],1),(la/math.pi+.5)*.999
def ribbon(n,R,ax,ay):
    u=np.arange(n)/n;k=np.arange(n)%9;a=u*TAU*2.0;x=(u*2-1)*ax*1.1;w=(k-4)*.045;return np.stack([x,.42*np.sin(a)+w*np.cos(a*1.5),.5*np.cos(a)+w*np.sin(a*1.5)],1)+R.normal(0,.0035,(n,3)),u
# how each turns: flat ones spin like a record and are seen from the side a little; the others swing
TURN=dict(rings=('spin',.62,32),spiral=('spin',.95,40),knot=('swing',.75,24),waves=('swing',.22,30),ball=('turn',.30,48),ribbon=('swing',.38,28),stars=('sway',0,0),flat=('sway',0,0))
def stars(n,R,ax,ay):return np.stack([R.uniform(-1.6,1.6,n)*ax,R.uniform(-1.5,1.5,n)*ay,R.uniform(-.9,1.6,n)],1),R.random(n)*.999
SHAPES=dict(stars=stars,rings=rings,knot=knot,spiral=spiral,waves=waves,ball=ball,ribbon=ribbon)
def lettering(text,W,H,wide=.80,high=.56,font='cg600'):
    """one line or several, whatever makes the words largest.  a sheet 0..1"""
    from PIL import Image,ImageDraw,ImageFont,features
    f_=dict(features=['lnum']) if features.check('raqm') else {}       # tall numerals: a 1 that cannot be taken for an I
    open_=lambda z:ImageFont.truetype(f'{FONTS}/{font}.ttf',z);F=open_(200);L=lambda q:F.getlength(q,**f_);w=text.split() or [' '];best=(0,[text])
    def broken(m):
        o=[w[0]]
        for q in w[1:]:
            if L(o[-1]+' '+q)>m:o.append(q)
            else:o[-1]+=' '+q
        return o
    for n in range(1,min(len(w),7)+1):
        lo,hi=max(L(q) for q in w)-1,L(text)+1                       # the narrowest column that still needs only n lines
        for _ in range(16):m=(lo+hi)/2;lo,hi=(lo,m) if len(broken(m))<=n else (m,hi)
        o=broken(hi);z=min(W*wide/max(L(q) for q in o),H*high/(200*(len(o)*.98-.30)))
        if z>best[0]*1.05:best=(z,o)
    f=open_(max(best[0]*200,8));o=best[1];gap=f.size*.98;im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);B=[d.textbbox((0,i*gap),q,font=f,**f_) for i,q in enumerate(o)];y=H/2-(min(q[1] for q in B)+max(q[3] for q in B))/2
    for i,q in enumerate(o):d.text((W/2-(B[i][0]+B[i][2])/2,y+i*gap),q,font=f,fill=255,**f_)
    return np.asarray(im,np.float32)/255
def lrc(p):
    o=[]
    for l in open(p,encoding='utf-8-sig',errors='replace'):
        t=re.findall(r'\[(\d+):(\d+(?:[.:]\d+)?)\]',l);x=re.sub(r'\[[^\]]*\]|<[^>]*>','',l).strip()
        for m,q in t:o.append((int(m)*60+float(q.replace(':','.')),x or '*'))
    return sorted(o)
def tidy(X,n):
    """put the sparks in an order that depends only on where they are, so that two pictures' sparks can be paired without tangling"""
    I=np.arange(len(X))[None];ax=0
    while I.shape[1]%2==0 and I.shape[1]>8:o=np.argsort(X[I,ax],axis=1,kind='stable');I=np.take_along_axis(I,o,1).reshape(I.shape[0]*2,-1);ax=1-ax
    return I.reshape(-1)
class Sparks(Piece):
    name='sparks';plain='sixty thousand sparks that gather into words, a countdown, a photo, a logo or the lyrics; with no wishes, into turning patterns'
    eye=dict(ex=1.,bloom=.22,sat=1.05,toe=.010,grain=.008,vig=.22)
    def begin(s):
        h=s.how;s.n=max(int(h.get('n',60000))//4096,1)*4096;s.ax,s.ay=s.W/2/s.u,s.H_/2/s.u;R=s.R;s.r=R.random((s.n,4)).astype(np.float32);s.kept={}
        g=R.normal(0,1,(s.n,3));s.out=(g/np.linalg.norm(g,axis=1)[:,None]*(R.random((s.n,1))**.5*.9+.25)).astype(np.float32);s.big=np.flatnonzero(s.r[:,3]<.012)
        g=np.searchsorted(np.cumsum([.26]+[.0925]*8),R.random(s.n)).clip(0,8);a=np.arange(9)*2.4;c=np.stack([np.cos(a)*s.ax*.62*np.sqrt(np.arange(9)/8),np.sin(a)*s.ay*.60*np.sqrt(np.arange(9)/8)+.06,R.uniform(-.2,.5,9)],1);d=s.out/np.linalg.norm(s.out,axis=1)[:,None]*(.92+.10*s.r[:,:1])
        s.shell=dict(at=c[g].astype(np.float32),when=np.r_[0.,.16+.085*np.arange(8)][g][:,None].astype(np.float32),way=(d*np.r_[.78,R.uniform(.36,.56,8)][g][:,None]).astype(np.float32),hue=(np.array([rgb('#ffc860'),*(NOTE[k] for k in(5,0,8,1,3,10,6,2))])*.9+.10)[g].astype(np.float32))
        s.white=rgb(h['colour']) if h.get('colour') else rgb('#ffe2b0');s.cues=s.plan()
    # ── what is shown when: rows of t (the second it is complete), kind, what
    def plan(s):
        h=s.how;H=s.H;a,b=s.a,s.b
        if h.get('cues'):o=sorted([(float(q[0]),str(q[1]),str(q[2])) for q in h['cues']],key=lambda q:q[0]);return o if o[0][0]<=a+.01 else [(a,*o[0][1:])]+o[1:]
        order=[q for q in str(h.get('shapes','rings,knot,spiral,waves,ball,ribbon')).split(',') if q in SHAPES] or list(SHAPES);o=[];k=s.seed%len(order) if 'shapes' not in h else 0
        def shape():nonlocal k;k+=1;return ('shape',order[(k-1)%len(order)])
        bars=[t for t in H.bars if a+1.2<t<b-1.];near=lambda t,r:min([x for x in bars if abs(x-t)<=r],key=lambda x:abs(x-t),default=t)
        def fill(t0,t1,step=8.):
            """patterns between t0 and t1, changing on a new part of the song, or on a bar"""
            n=max(round((t1-t0)/step),1);L=[t0]
            for i in range(1,n):
                t=t0+(t1-t0)*i/n;p=[q['start'] for q in H.M['sections'] if abs(q['start']-t)<step*.4];x=min(p,key=lambda x:abs(x-t)) if p else near(t,step*.3)
                if x>L[-1]+2.5 and x<t1-2:L.append(x)
            return [(t,*shape()) for t in L]
        words=[('word',q.strip()) if q.strip() not in('','*') else None for q in str(h['say']).split('|')] if h.get('say') else [];words+=[('photo',q) for q in str(h['photo']).split('|')] if h.get('photo') else []
        if h.get('lyrics'):
            L=[q for q in lrc(h['lyrics']) if a-.5<q[0]<b]
            if not L:raise SystemExit('no line in '+h['lyrics']+' falls inside the song')
            if L[0][0]>a+4:o+=fill(a,L[0][0]-1.5)
            for i,(t,x) in enumerate(L):
                o.append((t+.10,*(('word',x) if x!='*' else shape())));e=L[i+1][0] if i+1<len(L) else b
                if e-t>9 and x!='*':o+=fill(t+6.5,e-1.)
        elif h.get('count') is not None:
            n=max(int(h['count']),1);t=float(h['at']) if h.get('at') is not None else H.biggest();st=float(h.get('every',1.));t=max(t,a+1.2);B=np.array(H.beats);k=max(round(1/H.one),1)
            if h.get('every') is None and len(B)>4:                                  # a number is about a second.  if that is a whole number of beats, the numbers land on the beats
                i=int(np.argmin(np.abs(B-t)))
                if .72<k*H.one<1.38 and abs(B[i]-t)<.15 and i>=k*n and np.abs(np.diff(B[i-k*n:i+1])-H.one).max()<.25*H.one:st=(t-float(B[i-k*n]))/n
            n=min(n,int((t-a-.6)/st));f=t-n*st
            if f>a+3:o+=fill(a,f-1.6)
            o+=[(f+i*st,'word',str(n-i)) for i in range(n)];last=str(h.get('then','')).split('|');o.append((t,'burst',last[0] or '*'));e=max((b-t)/max(len(last),1),4.)
            for i,x in enumerate(last[1:],1):o.append((t+i*e+.8,'word',x))
            words=words[len(str(h.get('say','')).split('|')) if h.get('say') else 0:]
            for i,q in enumerate(words):o.append((t+(b-t)*(i+1)/(len(words)+1),*q))
        elif words:
            lead=min(max((b-a)*.12,2.2),10.);t0=near(a+lead,2.);d=(b-t0)/len(words)
            if t0>a+3:o+=fill(a,t0-.9)
            for i,q in enumerate(words):
                t=near(t0+i*d,min(d*.3,2.)) if i else t0;o.append((t,*(q or shape())))
                if d>11 and q:o+=fill(t+7.,t0+(i+1)*d-1.5) if i+1<len(words) else []
        else:o=fill(a,b)
        o=sorted(o,key=lambda q:q[0]);o=[q for i,q in enumerate(o) if i==0 or q[0]>o[i-1][0]+.2]
        return o if o[0][0]<=a+.01 else [(a,*shape())]+o
    def target(s,i):
        """where every spark belongs in picture i, its colour, which key lights it"""
        if i in s.kept:return s.kept[i]
        for k in [k for k in s.kept if abs(k-i)>2]:del s.kept[k]
        t,kind,v=s.cues[i];R=np.random.default_rng(s.seed*100+i);n=s.n;flat=0.
        if kind=='burst':kind,v=('shape','spiral') if v=='*' else ('word',v)
        if kind=='shape':
            X,p=SHAPES[v](n,R,s.ax,s.ay);X=X.astype(np.float32)
            if v=='rings':c=NOTE[(np.round(p*12).astype(int)*7)%12]*.8;key=-1-(np.round(p*12).astype(int)*7)%12         # rings listen to a note in every octave
            else:key=(33+p*60).astype(int);c=through(ramp([(0,'#ff7a30'),(.28,'#ffd27a'),(.55,'#cfe6ff'),(.8,'#5aa8ff'),(1,'#a070ff')]),p)*.75
            if s.how.get('gold'):c=through(ramp([(0,'#ffb04a'),(.45,'#ffe0a8'),(1,'#9fc6ff')]),p)*.85
            area=.95 if v!='stars' else .30;turn=v
        else:
            hw=960;w,h=(round(s.W*hw/max(s.W,s.H_)),round(s.H_*hw/max(s.W,s.H_)));k=min(w,h)/2;I=None
            if kind=='word':M=lettering(v,w,h);area=float(M.sum())/k**2
            else:
                I=cv2.imread(v,cv2.IMREAD_UNCHANGED)
                if I is None:raise SystemExit('cannot open the picture '+str(v))
                if I.ndim==2:I=np.repeat(I[...,None],3,2)
                I=I.astype(np.float32)/(65535 if I.dtype==np.uint16 else 255);al=I[...,3:4] if I.shape[2]==4 else np.ones((*I.shape[:2],1),np.float32);I=(np.where(I[...,:3]<=.04045,I[...,:3]/12.92,((I[...,:3]+.055)/1.055)**2.4)*al)[...,::-1]
                if np.mean(al)<.97 and lum(I).sum()/max(al.sum(),1)<.04:I=np.repeat(al,3,2)*.8          # a black logo on nothing: show it in light
                q=min(w*.86/I.shape[1],h*.86/I.shape[0]);I=np.clip(cv2.resize(I.astype(np.float32),(max(round(I.shape[1]*q),2),max(round(I.shape[0]*q),2)),interpolation=cv2.INTER_AREA if q<1 else cv2.INTER_CUBIC),0,None);J=np.zeros((h,w,3),np.float32);y0,x0=(h-I.shape[0])//2,(w-I.shape[1])//2;J[y0:y0+I.shape[0],x0:x0+I.shape[1]]=I
                l=lum(J);g=np.percentile(l[l>.002],97) if (l>.002).any() else 1.;J=J/max(g,.02)*.9;l=lum(J);M=l/(l+.18);I=J
                if M.sum()<20:raise SystemExit(f'{v} is almost black. sparks need something bright: try the picture with light and dark swapped')
                area=float(M.sum())/k**2
            up=min(max(math.sqrt(n/max(M.sum(),1)/.55),.35),8.);D=cv2.resize(M,(round(w*up),round(h*up)),interpolation=cv2.INTER_AREA if up<1 else cv2.INTER_LINEAR);o=np.empty((n+1,2),np.float32)
            for _ in range(4):                                                       # bring the number of points close to n
                E=f32(D*(n*.985/max(D.sum(),1)));E=np.minimum(E,1);m=C.stipple(P(E),E.shape[1],E.shape[0],n,P(o))
                if m>.94*n or up>8:break
                up*=1.12;D=cv2.resize(M,(round(w*up),round(h*up)),interpolation=cv2.INTER_LINEAR)
            m=max(m,1);j=np.concatenate([np.arange(m),R.integers(0,m,n-m)]) if m<n else np.arange(n);p=o[j]/up;X=np.stack([(p[:,0]-w/2)/k,-(p[:,1]-h/2)/k,R.normal(0,.012,n)],1).astype(np.float32);key=(33+np.clip((X[:,0]/s.ax/.86+1)/2,0,.999)*60).astype(int);turn='flat'
            if I is None:c=np.repeat(s.white[None],n,0)*1.15;area*=1.0
            else:q=I[np.clip(p[:,1].astype(int),0,h-1),np.clip(p[:,0].astype(int),0,w-1)];c=q/np.maximum(M[np.clip(p[:,1].astype(int),0,h-1),np.clip(p[:,0].astype(int),0,w-1)],.02)[:,None]
        if turn=='flat':q=R.random(n)<.045;m=int(q.sum());X[q]=np.stack([R.uniform(-1.25,1.25,m)*s.ax,R.uniform(-1.25,1.25,m)*s.ay,R.uniform(-.9,1.4,m)],1);c=c.copy();c[q]*=.5          # a few stay in the air as dust
        o=tidy(X,n);X,c,key=X[o],c[o].astype(np.float32),np.asarray(key)[o];s.kept[i]=(X,c,key,area,turn);return s.kept[i]
    def pose(s,X,turn,T):
        """patterns turn with the beat.  words only sway"""
        k,tilt,n=TURN[turn];q=s.H.clock(T)*TAU/max(n,1);x,y,z=X.T;rot=lambda p,r,w:(p*math.cos(w)-r*math.sin(w),p*math.sin(w)+r*math.cos(w))
        if k=='spin':x,y=rot(x,y,q);y,z=rot(y,z,tilt+.12*math.sin(q*1.3));x,y=rot(x,y,.20+.10*math.sin(q*.7))
        elif k=='swing':x,z=rot(x,z,tilt*math.sin(q));y,z=rot(y,z,.16*math.sin(q*.8+1))
        elif k=='turn':x,z=rot(x,z,q);y,z=rot(y,z,tilt)
        else:x,z=rot(x,z,.15*math.sin(T*.35));y,z=rot(y,z,.05*math.sin(T*.27+1))
        return np.stack([x,y,z],1)
    def places(s,T,K):
        """where all the sparks are at second T, and their light"""
        i=max(int(np.searchsorted([q[0] for q in s.cues],T,side='right'))-1,0);j=min(i+1,len(s.cues)-1);X,c,key,ar,tn=s.target(i);burst=s.cues[i][1]=='burst';r=s.r;D=np.concatenate([K,s.tone[::-1]]);v=D[key];A=s.pose(X,tn,T);kA=ar*c;fly=0.
        if burst and T<s.cues[i][0]+BURST and i:                     # zero: the last number goes up as nine fireworks, and they come down as the word
            X0,c0,key0,ar0,tn0=s.target(i-1);A0=s.pose(X0,tn0,T);u=T-s.cues[i][0];h=s.shell;w=h['when'];go=smooth(np.clip(u/np.maximum(w,.02)*1.9-r[:,2:3]*.9,0,1));t=np.maximum(u-w,0);q=A0*(1-go*(w>0))+h['at']*go*(w>0);q=q*(1-(w==0)*np.minimum(t*1.2,1))+h['way']*(1-np.exp(-3.4*t))*np.array([1,1,.8],np.float32)
            q[:,1:2]-=.10*t*t;e=smooth((u-BURST*(.42+.20*r[:,:1]))/(BURST*.38));f=smooth(t/.12);lit=(ar0*c0*(1-f)*(1+3*math.exp(-u*6))+(2.9*h['hue']*(np.exp(-t*.9)+1.2*np.exp(-t*8))*(.55+.45*np.sin(T*23*(.6+r[:,1:2])+r[:,2:3]*TAU)))*f);return q*(1-e)+A*e,lit*(1-e)+kA*e,v,1.
        if j>i:
            t1,kind,_=s.cues[j]
            if kind!='burst':
                gap=t1-s.cues[i][0];d=min(2.6,(.72 if gap>1.6 else .52)*gap);q=r[:,:1];s0=t1-d*(.98-.42*q);e=smooth((T-s0)/(d*(.50+.06*r[:,1:2])))
                if e.max()>0:
                    Y,c1,key1,ar1,tn1=s.target(j);B=s.pose(Y,tn1,T);m=np.sin(math.pi*e);z=(A+B)*.5;f=np.stack([np.sin(z[:,1]*3.1+T*.7+j)+np.cos(z[:,2]*2.3+z[:,1]*5.2),np.sin(z[:,0]*2.9-T*.6+j*2)+np.cos(z[:,2]*2.7-z[:,0]*4.7),np.sin(z[:,0]*2.1+z[:,1]*2.6+j)],1);k=min(gap/2.5,1.)*.30
                    q=A*(1-e)+B*e+(f*k+s.out*.16*k/.3)*m;ec=e;return q,kA*(1-ec)+ar1*c1*ec,v*(1-e[:,0])+D[key1]*e[:,0],float(m.mean())
        return A,kA,v,0.
    def light(s,T):
        H=s.H;L=blank(s.W,s.H_);K=sum(H.keys(T+q,.10) for q in(-.06,-.02,.02,.06))/4;s.tone=np.array([K[24:108].reshape(-1,12).max(0)[k] for k in range(12)],np.float32);sw=H.swell('low',T,.22,.5);lit=H.keys(T,.22);tone=lit[24:108].reshape(-1,12).max(0);pw=.75+.5*min(H.loud(T,.25),1.)
        n=s.n;S=3;gain=1.35/n*s.u*s.u/S;big=s.big
        for m in range(S):
            t=max(T-m/110,s.a);X,k,v,fl=s.places(t,K);w=v[:,None]*(.035+.05*s.r[:,2:3]);X=X*(1+.022*sw)+s.out*w+s.out*.006*np.sin(T*1.7+s.r[:,:1]*TAU);d=3.4/np.maximum(3.4+X[:,2],.5);xy=np.stack([s.cx+X[:,0]*d*s.u,s.cy-X[:,1]*d*s.u],1);b=k*((.62+2.4*np.minimum(v,1.2))*pw*np.clip(d,.3,2.2)**1.5)[:,None]*(.55+.9*s.r[:,1:2]);grains(L,xy,b,gain)
            if m==0:tw=(.35+.65*np.sin(T*(1.5+4*s.r[big,2])+s.r[big,0]*TAU)**2)*(.25+1.6*np.minimum(v[big],1.));c=b[big]/np.maximum(b[big].max(1,keepdims=True),1e-6);dots(L,np.concatenate([xy[big],np.full((len(big),1),max(s.u*.0021,.6)),c*(tw*1.5)[:,None]],1))
        return L
PIECE=Sparks
