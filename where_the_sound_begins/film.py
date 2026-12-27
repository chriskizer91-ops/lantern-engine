#!/usr/bin/env python3
"""Where the Sound Begins, the film.
  python3 film.py still 24 47.5 131            pictures at those seconds → out/stills.jpg (add --big for one full picture each)
  python3 film.py go [--from 0 --to 277] [--size 1920x1080] [--out FOLDER] [--step 1] [--workers 4]     draws the film in pieces; carries on where it stopped
  python3 film.py join song.mp3 film.mp4 [--phone]                                 pieces + song"""
import sys,os,time,subprocess,argparse;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/engine']
import numpy as np,cv2,score as s,painter as p,lights,flock
from score import ss,key
from PIL import Image,ImageDraw,ImageFont
D=np.array([.35,1.0,-72.2]);RD=.011                        # the drop
DROP=key((41,np.log(9)),(45.8,np.log(26)),(47.7,np.log(36)),(50.4,np.log(82)),(53.2,np.log(210)),(55.7,np.log(520)),(57.4,np.log(1000)),(58.6,np.log(1350)),(64.3,np.log(2600)))   # its size on the screen
def swell(T):return 1+.012*np.sin(T*1.9)*(T<56)+.05*s.now(s.SOFT['voice'],T)*s.ss(45,50,T)*(1-s.ss(55,58,T))
# ---- lettering ----
_L={}
def letters(txt,px,W,H,track=.0,font='cg600'):
    k=(txt,px,W,track,font)
    if k not in _L:
        f=ImageFont.truetype(f'{HERE}/fonts/{font}.ttf',int(px*2));w=sum(f.getlength(c)+track*px*2 for c in txt)-track*px*2;im=Image.new('L',(int(w)+80,int(px*4)));d=ImageDraw.Draw(im);x=40
        for i,c in enumerate(txt):d.text((x,px*.7),c,font=f,fill=255);x+=f.getlength(txt[i:i+2])-f.getlength(txt[i+1:i+2])+track*px*2 if i+1<len(txt) else 0
        _L[k]=cv2.resize(np.array(im,'f4')/255,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    return _L[k]
def write(im,txt,px,y,a,col=(1.,.93,.84),track=.0,x=.5,font='cg600',gain=1.6):
    if a<=.002:return
    H,W=im.shape[:2];m=letters(txt,px*H/1080,W,H,track,font);h,w=m.shape;x0=int(W*x-w/2);y0=int(H*y-h*.45);b=im[y0:y0+h,x0:x0+w];q=m[:b.shape[0],:b.shape[1],None]*a;b+=(np.array(col,'f4')*gain-b)*q
# ---- light on the ground from the lights in the field ----
def lightmap(q,g):
    n=p.LMN;x=((q[:,0]/170+.5)*(n-1));y=((q[:,1]/170+.5)*(n-1));ok=(x>1)&(x<n-2)&(y>1)&(y<n-2);h=np.bincount((y[ok]+.5).astype(int)*n+(x[ok]+.5).astype(int),weights=q[ok,2],minlength=n*n).reshape(n,n).astype('f4');return (cv2.GaussianBlur(h,(0,0),2.2)*.9+cv2.GaussianBlur(h,(0,0),9)*.9)*g
_b=np.random.default_rng(3).uniform(0,1,(lights.N,3)).astype('f4')
def field_lights(T,v,alt):
    n=float(v['lights'])
    if n<1 or not lights.T0<T<lights.T1:return None,None
    m=min(lights.N,int(n)+1);q=lights.at(T,m);q[:,2]*=np.clip((n-np.arange(m))/max(40,n*.06),0,1);b=_b[:m];tw=.72+.28*np.sin(T*(1.2+2.6*b[:,1])+b[:,0]*40);near=ss(60,8,alt);low=s.now(s.SOFT['low'],T)
    # near the ground they breathe like fireflies; from above they are steady grains
    fl=np.clip(np.sin(T*(.5+.6*b[:,1])+b[:,0]*30)*1.6-.2,0,1)**1.5;br=q[:,2]*(tw*(1-near)+near*(.12+fl*1.5))*(.6+.8*b[:,2])*float(v['lightGain'])
    y=.35+1.05*b[:,2]+.18*np.sin(T*.7+b[:,0]*20);lm=lightmap(np.stack([q[:,0],q[:,1],br],1),(.026*(1-near)+.060*near));k=1.
    return np.stack([q[:,0],y,q[:,1],br*k*(1+.35*low*near+(-.25+.85*low)*(1-near))],1),lm
_w=np.random.default_rng(17).uniform(0,1,(900,6)).astype('f4')
def drifters(T):
    """a few hundred fireflies that belong to nobody's figure: they hang over the grass and the water in the two quiet places"""
    a=ss(97,104,T)*(1-ss(112,120,T))*.8+ss(172,178,T)*(1-ss(192.5,197,T))
    if a<=0:return None
    w=_w;r=46*np.sqrt(w[:,0]);th=w[:,1]*2*np.pi;x=r*np.cos(th)+1.3*np.sin(T*.21+w[:,2]*20)+.5*np.sin(T*.53+w[:,3]*30);z=r*np.sin(th)-4+1.3*np.cos(T*.17+w[:,4]*20)+.5*np.cos(T*.47+w[:,5]*30);y=.55+2.3*w[:,2]**1.6+.22*np.sin(T*.6+w[:,3]*25);fl=np.clip(np.sin(T*(.55+.5*w[:,4])+w[:,5]*40)*1.5+.1,0,1)**1.4;out=179.5+8.8*w[:,1]**.8;back=190.6+2.2*w[:,0];fl=fl*np.where(T<150,1,np.where(T<190,1-np.clip((T-out)/.9,0,1)*(w[:,3]<.985),np.clip((T-back)/.8,0,1)+(w[:,3]>=.985)*(T<back)));o=s.where(T)[:3];d=np.sqrt((x-o[0])**2+(y-o[1])**2+(z-o[2])**2);return np.stack([x,y,z,a*(2.0*fl)*(.5+.8*w[:,5])*np.clip((d-1.8)/4,0,1)],1)
def in_water(S,q):
    """the same lights again, standing on their heads in the pool"""
    def draw(im):
        o=np.array(S.o);t=o[1]/(o[1]+q[:,1]);x=o[0]+(q[:,0]-o[0])*t;z=o[2]+(q[:,2]-o[2])*t;ok=np.hypot(x,z)<S.Rp*.985
        if ok.any():m=q[ok].copy();m[:,1]*=-1;m[:,0]+=.05*np.sin(S.t*1.3+m[:,2]);p.sparks(S,im,np.c_[m,np.tile([1.,.70,.33],(len(m),1))],.014,.62)
    return draw
BIRD=dict(rise=(.85,1.),write=(.50,1.),lid=(2.3,.98))
FAR=np.random.default_rng(12)
_far=FAR.uniform(-1,1,(13,4))
def birds_in_water(S,T):
    def draw(im):
        col=np.array(p.lin((40,30,44)));o=np.array(S.o)
        for k,b in flock.at(T):
            t=o[1]/(o[1]+b[:,1]);ok=np.hypot(o[0]+(b[:,0]-o[0])*t,o[2]+(b[:,2]-o[2])*t)<S.Rp*.985
            if ok.any():m=b[ok].copy();m[:,1]*=-1;m[:,4]*=-1;n=len(m);p.birds(S,im,np.c_[m,np.full(n,BIRD[k][0]),np.clip((-m[:,1]-.4)/1.2,0,1)*.8],1.,col)
    return draw
def far_birds(T):
    """the first picture already holds a few: nothing in this film arrives from outside"""
    if not (12<T<44 or 253<T<268):return None
    u=T-12 if T<100 else T-253;q=_far;x=-62+u*3.4+q[:,0]*13;n=len(q);P=np.stack([x,19+q[:,1]*3.2+np.sin(T*.4+q[:,2]*3)*1.2,70+q[:,2]*8],1);V=np.tile([1.,.05,.12],(n,1));return np.c_[P,V,(T*(1.7+.3*q[:,3])+q[:,2])%1]
def crossing(T):
    """not the wings: one last skein passes between us and the water"""
    if not 158<T<169:return None
    g=np.random.default_rng(2);n=44;u=(T-163.6)*11;i=np.arange(n);w=(i-n/2);P=np.stack([u-np.abs(w)*1.05+g.normal(size=n)*.5,20+g.normal(size=n)*.7,w*1.15+g.normal(size=n)*.4-1],1);c,q=np.cos(-.5),np.sin(-.5);P=np.stack([P[:,0]*c-P[:,2]*q,P[:,1],P[:,0]*q+P[:,2]*c],1);return np.c_[P,np.tile([c,0,q],(n,1)),(T*2.1+g.uniform(0,.35,n))%1]
def all_birds(S,im,T):
    dusk=1-ss(105,135,T) if T<200 else 1.;col=np.array(p.lin((26,20,30)))*dusk+np.array(p.lin((8,10,17)))*(1-dusk)
    for k,b in flock.at(T):sz,a=BIRD[k];n=len(b);g=(.75+.5*((np.arange(n)*.618)%1))*sz;f=np.ones(n)*a;f*=ss(flock.PARTS[k][0],flock.PARTS[k][0]+.6,T) if k!='rise' else np.clip((b[:,1]-.4)/1.2,0,1);p.birds(S,im,np.c_[b,g,f],1.,col)
    for b,sz in((far_birds(T),1.1),(crossing(T),1.7)):
        if b is not None:a=ss(12,15,T)*(1-ss(40,44,T)) if T<100 else 1. if T<200 else ss(253,257,T)*.9;p.birds(S,im,np.c_[b,np.full(len(b),sz),np.full(len(b),a)],1.,col)
# ---- the string ----
_n=s.NOTES.shape[1];_sm=lambda a:s.gf(np.concatenate([a,np.zeros((400,_n),'f4')]),4.,axis=0,mode='nearest');_NS,_VS=_sm(s.NOTES),_sm(s.VN)
def string(im,T,a):
    """one line for the string at rest, and a fine strand for every note that sounds: it swings in as many loops as the note is high"""
    if a<=.002:return
    H,W=im.shape[:2];x=(np.arange(W)+.5)/W;sc=H/1080;fade=np.clip(np.minimum(x,1-x)*7,0,1)**1.2;cool=ss(200,216,T)*(1-ss(222,238,T));c=np.array([1.,.80,.60])*1.5*(1-cool)+np.array([1.,.9,.8])*cool;thin=np.full(W,.2*sc)
    q=min(T*30,len(_NS)-2);i=int(q);f=q-i;live=1-ss(268,269.5,T);N=(_NS[i]*(1-f)+_NS[i+1]*f)*live;V=(_VS[i]*(1-f)+_VS[i+1]*f)*live;N=np.maximum(N,V*.9*ss(244,246,T))
    m1=ss(246.4,248,T)*(1-ss(250.6,253.4,T));loud=(1+3*m1)*(2.6*(1-m1)+(.45+.75*s.now(s.SOFT['all'],T))*m1);loud=loud*(1-.6*cool)
    p.thread(im,np.full(W,H*.55),fade*a*(.30+.2*(1-live)),thin,c,core=1.0*sc,halo=11*sc,glow=.12)
    mx=float(N[3:].max())+.04
    for k in range(3,_n):
        g=float(np.clip((N[k]/mx-.30)/.45,0,1));g=g*g*(3-2*g);q=float(N[k])*g
        if q<.012:continue
        sh=np.sin(np.pi*(1+int(k/3.4))*x);w=2*np.pi*(1.05+.23*k%1.7)
        for j in range(4):p.thread(im,H*.55+sh*np.sin(w*T+k-j*.42)*(1-np.exp(-q*1.3))*15*loud*sc,fade*a*(.70,.38,.22,.12)[j]*min(1,q*4),thin,c,core=.9*sc,halo=8*sc,glow=.03)
def lids(W,H,o):
    """the horizon is where the two lids meet: o 0 closed … 1.7 wide open. Gives how much light gets through, everywhere"""
    x=np.abs((np.arange(W)+.5)/W*2-1);y=(np.arange(H)+.5)/H;cv=.95-.62*min(1.,o/1.1);up=o*.62*(1-cv*x**2.2);dn=o*.54*(1-cv*x**2.2);so=.010+.10*min(o,1);d=np.where(y[:,None]<.55,(up[None]-(.55-y[:,None]))/so,(dn[None]-(y[:,None]-.55))/so);m=np.clip(d*.5+.5*min(1,o*9),0,1);return (m*m*(3-2*m)*min(1,o*18)).astype('f4')
def dive(T,W,H):
    """seen from the lens: a dew drop hanging in the grass, and the whole field upside down inside it. Then through."""
    R=float(np.exp(DROP(T)))*swell(T)*H/1080;hyp=np.hypot(W,H)/2;inside=R>hyp*1.04;k=ss(57.6,63.4,T);S,v=s.state(T,None,W,H)
    sway=np.array([np.sin(T*.83)*.0035,np.sin(T*1.21)*.0018,0])*(1-ss(50,57,T))*2.2;cx,cy=W/2,H/2;eB=s.eye(T);eB.roll=0
    yy,xx=np.mgrid[0:H,0:W].astype('f4');dx,dy=xx+.5-cx,yy+.5-cy;im=None
    if not inside:
        fA=H/2/np.tan(np.radians(eB.fov)/2);dist=RD*fA/R;f0=ss(41,45.8,T);A=p.Eye((D-eB.d*dist+sway*min(1,dist*3))*f0+eB.at*(1-f0),yaw=s.where(T)[3],pitch=s.where(T)[4],fov=eB.fov);q=D-A.at;z=float(q@A.d);R=RD*fA/z*swell(T);cx=W/2+q@A.r*fA/z;cy=H/2+s.where(T)[7]*H-q@A.u*fA/z;A.shift=(0,s.where(T)[7]);dx,dy=xx+.5-cx,yy+.5-cy
        ap=(2.0*(1-f0)+40*z*f0)*H/1080;hb=ss(46.2,47.4,T)          # far out of focus, the grass behind may be drawn at half size
        def behind(m):
            SA,_=s.state(T,A,W//m,H//m);SA.set(aperture=ap/m,focus=z+(1.7-.54)*(1-f0));SA.spare[0:5]=[*(np.array(s.CLEAR)*(1-f0)+np.array([D[0]-eB.d[0]*1.2,D[2]-eB.d[2]*1.2,D[0]+eB.d[0]*.45,D[2]+eB.d[2]*.45])*f0),s.clear(T)[4]*(1-f0)+.10*f0];q,_=p.scene(SA,cs=3./m)
            if m>1:q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC);np.maximum(q,0,out=q)
            return q
        im=behind(1) if hb<1 else 0
        if hb>0:im=np.ascontiguousarray((im*(1-hb)+behind(2)*hb).astype('f4'))
        SA,_=s.state(T,A,W,H);SA.set(aperture=ap,focus=z)
        # the blade it hangs from
        t=(1-(1-np.linspace(0,1,90))**1.6)[:,None];root=D+np.array([-.34,-D[1],.10]);top=D+np.array([-.10,.105,.02]);tip=D+np.array([0,RD*.93,0]);c1=D+np.array([-.30,-.05,.09]);bz=root*(1-t)**3+3*c1*t*(1-t)**2+3*top*t*t*(1-t)*1.0+tip*t**3;wd=.0055*(1-.80*t**2.2);cb=np.array(SA.gAmb)*np.array([.10,.15,.055])*(.5+1.6*t)+np.array(SA.gBack)*np.array([.05,.06,.02])*t;p.ribbon(SA,im,np.c_[bz,wd,cb,np.ones(90)])
    r=np.sqrt(dx*dx+dy*dy)+1e-3;rho=r/R;rc=np.minimum(rho,.9995);ph=2*(np.arcsin(rc)-np.arcsin(rc*.75));fo=H/2/np.tan(np.radians(eB.fov)/2);ph2=np.arctan(r/fo);phi=ph*(1-k)+ph2*k;pm=float(phi[rho<1].max()) if (rho<1).any() else .9;pm=min(pm+.01,.98)
    if inside:Wb=Hb=int(np.hypot(W,H)*1.02)//2*2
    else:Wb=Hb=int(min(np.hypot(W,H)*1.02,max(.5*H,R*1.92)))//2*2
    fb=Wb/2/np.tan(pm);eB.fov=np.degrees(2*np.arctan(Hb/2/fb));Bz,_=s.state(T,eB,Wb,Hb);Bz.set(aperture=Bz.aperture*(.25+.75*k)*H/1080);Bz.spare[0:5]=s.clear(T);ib,_=p.scene(Bz)
    ro=np.pi*(1-ss(58.2,64.0,T));c,q=np.cos(ro),np.sin(ro);l=np.tan(np.minimum(phi,1.35))/r*fb;mx=(dx*c-dy*q)*l+Wb/2-.5;my=(dx*q+dy*c)*l+Hb/2-.5;inn=cv2.remap(ib,mx.astype('f4'),my.astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);np.maximum(inn,0,out=inn)
    if k<1:
        e=1-ss(900,2600,R/H*1080);rr=np.clip(rho,0,1);F=(.02+.98*np.clip(1-np.sqrt(1-rr**2),0,1)**4.2)*(1-k);sk=np.array(S.palA).reshape(12,3)[6]*.8;inn=inn*(1.10-(F*.85+.30*rr**9*(1-k))[...,None])+(sk[None,None]*F[...,None]*.75)
        def spot(ax,ay,sx,sy,a):u,w=dx/R-ax,dy/R-ay;return a*np.exp(-(u/sx)**2-(w/sy)**2)
        hi=(spot(-.42,-.55,.11,.07,1.5)+spot(-.36,-.50,.04,.03,2.)+spot(.38,.60,.20,.09,.35))*e;inn+=hi[...,None]*np.array([1.,.93,.86],'f4')
    if inside:return inn.astype('f4'),S,v
    soft=max(1.2,3.5*(1-ss(43,47,T))*4*H/1080);a=np.clip((R-r)/soft+.5,0,1);neck=np.exp(-((dx/(R*.20))**2))*np.clip(1-np.abs((dy+R*1.02)/(R*.16)),0,1);a=np.maximum(a,neck*.0)*ss(41,43.5,T);im+=(inn-im)*a[...,None].astype('f4');return im,S,v
def picture(T,W=1920,H=1080,raw=False):
    lid=float(s.K['lid'](T));gone=lid<=0
    if gone and not raw:im=np.zeros((H,W,3),'f4');S,v=None,{k:s.K[k](T) for k in('expo','bloom','thread')}
    elif 41.<=T<64.3:im,S,v=dive(T,W,H)
    else:
        S,v=s.state(T,None,W,H);q,lm=field_lights(T,v,S.o[1]);w=drifters(T)
        if w is not None:q=w if q is None else np.concatenate([q,w]);lm=(0 if lm is None else lm)+lightmap(w[:,[0,2,3]],.10)
        cs=3.1+1.1*ss(30,130,S.o[1]);im,_=p.scene(S,lm,q,cs=cs,s0=.028,far=150+1.4*S.o[1] if S.bankD>.12 else 520.,under=birds_in_water(S,T) if 74<T<96 else in_water(S,q) if q is not None and S.o[1]<60 else None);all_birds(S,im,T)
        if S.mirror>.5 or 239<T<248:inner_lights(S,im,T)
    if 131<T<147 and not gone:echo(im,T)
    vig=.34*(1-.4*ss(198,206,T)*(1-ss(238,242,T)));dev=lambda q:p.develop(q,seed=int(T*30+.5),expo=float(v['expo']),bloom=float(v['bloom']),vig=vig,grain=.020)
    whole=lid>=1.69 and float(v['thread'])<=.002;over=im if whole else np.zeros((H,W,3),'f4');string(over,T,float(v['thread']))
    write(over,'Where the Sound Begins',58,.40,ss(5.5,9,T)*(1-ss(20.5,24.5,T)),track=.055)
    c=1-ss(278,279.6,T);write(over,'NOIZY STUDIO PRODUCTIONS',50,.655,ss(271.8,273.4,T)*c,track=.26,gain=1.1);write(over,'words by Claude   ·   song by noiz   ·   pictures by Claude',50,.765,ss(272.8,274.4,T)*c,track=.03,gain=.8)
    if whole:return dev(im)
    a=dev(im).astype('f4')*(lids(W,H,lid)[...,None] if lid<1.69 else 1) if not gone else 0;b=dev(over).astype('f4');return np.clip(255-(255-a)*(255-b)/255,0,255).astype('u1')
_sp=np.random.default_rng(21);_su=_sp.uniform(-1,1,(5200,4)).astype('f4')
def inner_lights(S,im,T):
    """through the water: the lights, the birds and the stars are all the same small thing now"""
    a=ss(239.6,241.8,T)*(1-ss(244.6,246.6,T))
    if a<=0:return
    d=np.array(S.d);r=np.array(S.r);u=np.array(S.u);o=np.array(S.o);z=((_su[:,2]*.5+.5)*46-(T-239)*7.5-1.2*(T-239)**2*.5)%46+.35;R=.6+np.abs(_su[:,0])**.6*17;an=_su[:,1]*np.pi+.05*(T-239)*(1+4/R);k=ss(243.6,246.4,T);X=np.cos(an)*R;Y=np.sin(an)*R*(1-k)-.0532*z*k
    P=o+r*X[:,None]+u*Y[:,None]+d*z[:,None];b=a*np.clip((z-.8)/3,0,1)*np.clip((46-z)/10,0,1)*(.25+.75*(_su[:,3]*.5+.5)**3)*(1+.8*s.now(s.SOFT['voice'],T));S.set(aperture=15*im.shape[0]/1080,focus=8);p.sparks(S,im,np.c_[P,b*2.2,np.full(len(b),1.),np.full(len(b),.70),np.full(len(b),.36)],.022,1.15)
_said=[q['a'] for q in __import__('json').load(open(HERE+'/words.json')) if 130<q['a']<140]
def echo(im,T):
    """the space they echo in: every word leaves one ring in the fog, and a glow where it began"""
    H,W=im.shape[:2];y,x=np.mgrid[0:H,0:W].astype('f4');r=np.hypot(x-W/2,(y-H*.55)*1.25)/H;g=0
    for t in _said:
        u=T-t
        if 0<u<7:R=.03+.155*u;g=g+np.exp(-((r-R)/(.030+.018*u))**2)*min(1,u*3)*np.exp(-u*.55)*.46
    a=ss(131,134.5,T)*(1-ss(143,146.4,T));sw=.10+.34*s.now(s.SOFT['voice'],T);im*=(1+a*(g+sw*np.exp(-(r/.42)**2)))[...,None].astype('f4')
# ---- drawing and joining ----
def piece(a):
    i0,i1,W,H,out,step=a;f=f'{out}/{i0:06d}.mp4'
    if os.path.exists(f):return f
    t=time.time();e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(30/step),'-i','-','-c:v','libx264','-preset','veryfast','-crf','7','-pix_fmt','yuv444p','-g','30','-threads','1',f+'.part.mp4'],stdin=subprocess.PIPE)
    for i in range(i0,i1,step):e.stdin.write(picture(i/30.,W,H).tobytes())
    e.stdin.close()
    if e.wait():raise SystemExit('ffmpeg failed')
    os.replace(f+'.part.mp4',f);print(f'{i0/30:6.1f}s  {(time.time()-t)/len(range(i0,i1,step)):.2f} s a picture',flush=True);return f
def main():
    q=argparse.ArgumentParser();q.add_argument('what');q.add_argument('names',nargs='*');q.add_argument('--big',action='store_true');q.add_argument('--phone',action='store_true');q.add_argument('--from',dest='a',type=float,default=0);q.add_argument('--to',dest='b',type=float,default=s.END);q.add_argument('--size',default='1920x1080');q.add_argument('--out',default=HERE+'/out/film');q.add_argument('--step',type=int,default=1);q.add_argument('--workers',type=int,default=os.cpu_count());q.add_argument('--cols',type=int,default=3);a=q.parse_args();W,H=map(int,a.size.split('x'))
    from multiprocessing import Pool
    if a.what=='still':
        os.makedirs(HERE+'/out',exist_ok=True);T=[float(x) for x in a.names]
        with Pool(min(a.workers,len(T))) as P:I=P.starmap(picture,[(t,W,H) for t in T],chunksize=1)
        if a.big:
            for t,i in zip(T,I):cv2.imwrite(f'{HERE}/out/{t:06.2f}.jpg',i[...,::-1],[1,93]);print(f'{HERE}/out/{t:06.2f}.jpg')
        else:
            w=1920//a.cols;h=w*H//W;Q=[]
            for t,i in zip(T,I):b=cv2.resize(i,(w,h),interpolation=3)[...,::-1].copy();cv2.putText(b,f'{int(t)//60}:{t%60:04.1f}',(10,h-12),0,.6,(255,255,255),1,16);Q.append(b)
            Q+=[np.zeros_like(Q[0])]*(-len(Q)%a.cols);cv2.imwrite(HERE+'/out/stills.jpg',np.vstack([np.hstack(Q[k:k+a.cols]) for k in range(0,len(Q),a.cols)]),[1,90]);print(HERE+'/out/stills.jpg')
    elif a.what=='go':
        os.makedirs(a.out,exist_ok=True);n=60*a.step;J=[(i,min(i+n,int(a.b*30)),W,H,a.out,a.step) for i in range(int(a.a*30)//n*n,int(a.b*30),n)]
        with Pool(a.workers,maxtasksperchild=6) as P:
            for _ in P.imap_unordered(piece,J):pass
        print('all pieces drawn')
    elif a.what=='join':
        song,to=a.names;F=sorted(f for f in os.listdir(a.out) if f.endswith('.mp4') and 'part' not in f);l=a.out+'/list.txt';open(l,'w').write(''.join(f"file '{f}'\n" for f in F));st=int(F[0][:6])/30;n=len(F)*2;col=['-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-pix_fmt','yuv420p']
        src=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',l,'-ss',str(st),'-i',song];snd=['-map','0:v','-map','1:a','-af','apad','-t',str(n),'-c:a','aac','-movflags','+faststart','-metadata','title=Where the Sound Begins','-metadata','artist=noiz']
        if a.phone:   # 1280 x 720, about 100 MB, in two passes
            v=['-vf','scale=1280:720:flags=lanczos','-c:v','libx264','-preset','medium','-b:v','2800k','-maxrate','6000k','-bufsize','12000k',*col,'-passlogfile',a.out+'/pass'];subprocess.run(src+['-map','0:v',*v,'-pass','1','-an','-f','null','-'],check=True);subprocess.run(src+[*v,'-pass','2',*snd,'-b:a','192k',to],check=True)
        else:subprocess.run(src+['-c:v','libx264','-preset','medium','-crf','22.5','-maxrate','30000k','-bufsize','60000k',*col,*snd,'-b:a','320k',to],check=True)
        print(to)
if __name__=='__main__':main()
