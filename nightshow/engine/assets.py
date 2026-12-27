"""everything the lanterns and the ground are made of: the real moon of every night, rice paper, dried salt. made once."""
import numpy as np,cv2,math,datetime as dt,json
from where import *
from PIL import Image,ImageDraw,ImageFont
from scipy.spatial import cKDTree
R=np.random.default_rng(2026);TAU=2*np.pi
def field(n,lo,hi,beta=1.5,rng=R):
    k=np.fft.fftfreq(n)*n;kx,ky=np.meshgrid(k,k);r=np.hypot(kx,ky);r[0,0]=1;w=r**-beta*(r>=lo)*np.exp(-(r/hi)**4);w[0,0]=0
    a=np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*w).real.astype(np.float32);return a/a.std()
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---------- the moon of a night: Meeus, the large terms.  9 in the evening in Texas ----------
def elong(day):
    t=(dt.datetime(day.year,day.month,day.day,21)+dt.timedelta(hours=6)-dt.datetime(2000,1,1,12)).total_seconds()/86400+69/86400;T=t/36525;r=math.radians
    D=r(297.8501921+445267.1114034*T);M=r(357.5291092+35999.0502909*T);m=r(134.9633964+477198.8675055*T);F=r(93.272095+483202.0175233*T)
    lon=6.288774*math.sin(m)+1.274027*math.sin(2*D-m)+.658314*math.sin(2*D)+.213618*math.sin(2*m)-.185116*math.sin(M)-.114332*math.sin(2*F)+.058793*math.sin(2*D-2*m)+.057066*math.sin(2*D-M-m)+.053322*math.sin(2*D+m)+.045758*math.sin(2*D-M)
    sun=1.914602*math.sin(M)+.019993*math.sin(2*M);return (math.degrees(D)+lon-sun)%360
days=[dt.date(2026,1,1)+dt.timedelta(i) for i in range(730)];E=np.array([elong(d) for d in days]);ill=(1-np.cos(np.radians(E)))/2
# ---------- the face of the moon ----------
def face(n=512):
    y,x=np.mgrid[0:n,0:n].astype(np.float32);x=(x+.5)/n*2-1;y=1-(y+.5)/n*2;x/=.985;y/=.985;r2=x*x+y*y;z=np.sqrt(np.maximum(1-r2,0));lon=np.degrees(np.arctan2(x,z));lat=np.degrees(np.arcsin(np.clip(y,-1,1)))
    w1,w2,w3=field(n,3,40,1.4),field(n,3,40,1.4),field(n,12,160,1.1);P=lambda lo,la:(math.cos(math.radians(la))*math.sin(math.radians(lo)),math.sin(math.radians(la)),math.cos(math.radians(la))*math.cos(math.radians(lo)))
    def dist(lo,la,sx=1.,sy=1.,rot=0.,wob=2.2):
        dx=(lon+w1*wob-lo)*np.cos(np.radians(la));dy=lat+w2*wob-la;c,s=math.cos(rot),math.sin(rot);return np.hypot((dx*c+dy*s)/sx,(-dx*s+dy*c)/sy)
    mare=np.zeros((n,n),np.float32)
    for lo,la,sx,sy,k,*q in [(-16,33,18,17,1.),(18,27,10.5,10,1.),(30,9,13,10,1.05),(24,3,8,6,.95),(59,17,7.5,6,1.05),(51,-6,8,13,.9),(35,-15,6,6,.85),(-15,-20,12,9,.85),(-39,-24,6.5,6.5,1.),(-56,22,13,24,1.,.25),(-47,5,16,13,.95),(-31,7,10,8,.8),(-23,-10,7,6,.9),(4,13,5,4,.75),(-10,1,5,3,.5),(-2,56,34,3.2,.75),(-55,44,12,6,.7),(56,57,4,3,.4),(88,13,4,9,.5),(-68,-5,3,3.5,1.1),(-9,51.5,2,1.6,1.1),(-31,44,5,3.5,.9)]:
        mare=np.maximum(mare,k*(1-ss(.80,1.16,dist(lo,la,sx,sy,*(q or [0.])))))
    a=1.+.045*w3+.05*w1;a-=mare*(.40+.05*w3+.05*w2)
    for lo,la,r,k,ray in [(-11,-43,2.2,.30,1.),(-20,9.6,2.6,.34,.42),(-38,8,1.6,.34,.32),(-47.5,23.7,1.6,.55,.22),(47,16,1.2,.4,.16),(61,-9,3,.16,.14),(54,-32,1.5,.3,.22),(-3,-9,2.,.1,0),(26,-11,2.4,.12,0),(-26,-61,3,.05,.1),(32,42,1.6,.3,.16),(-10,20,1.,.3,.1),(4,34,.9,.3,.08),(17,-5,1.,.3,.1),(66,65,1.5,.3,.3)]:
        d=dist(lo,la,1,1,0,0);px,py,pz=P(lo,la);ang=np.arctan2(lat-la,(lon-lo)*np.cos(np.radians((lat+la)/2)));a+=k*np.exp(-(d/r)**2)*.8-.10*np.exp(-((d-r*1.1)/(r*.4))**2)*(k<.2)
        if ray:a+=ray*.16*np.exp(-d/(34*ray+6))*(.35+.65*np.clip(np.sin(ang*7+lo)+.7*np.sin(ang*13+la)+.5*np.sin(ang*23+2),0,1.6))*(d>r)
    bump=np.zeros((n,n),np.float32);rr=np.random.default_rng(5)                                    # small craters: seen only where the light is low
    for _ in range(520):
        lo=rr.uniform(-85,85);la=math.degrees(math.asin(rr.uniform(-.98,.98)));s=1.1+2.6*rr.random()**4
        if la>-5 and rr.random()<.6:continue
        px,py,pz=P(lo,la);d=np.degrees(np.sqrt((x-px)**2+(y-py)**2+(z-pz)**2))/s;bump+=s*(np.exp(-((d-1)/.28)**2)*.6-np.exp(-(d/.8)**4)*.8)
    return a,bump,x,y,z,r2
A,BU,mx,my,mz,mr=face()
gy,gx=np.gradient(cv2.GaussianBlur(BU+field(512,20,200,1.)*.25,(0,0),.8));edge=1-ss(.965,1.,np.sqrt(mr))
def moon(e):
    """how much light the paper lets through where the moon is painted: 1 is plain paper"""
    a=math.radians(e);sx,sz=math.sin(a),-math.cos(a);nx=mx-gx*.55;ny=my+gy*.55;l=nx*sx+mz*sz;lit=ss(-.02,.16,l)*(.72+.28*ss(0,.8,l));return .30+.10*A+lit*(1.62*A**1.25-.10)
F1=ImageFont.truetype(FONTS+'marc.ttf',54);F2=ImageFont.truetype(FONTS+'cg600.ttf',40);MON='JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER'.split()
def spaced(d,x,y,s,f,gap):
    w=sum(d.textlength(c,font=f) for c in s)+gap*(len(s)-1);x-=w/2
    for c in s:d.text((x,y),c,font=f,fill=255,anchor='ls');x+=d.textlength(c,font=f)+gap
def decal(i):
    """512 dots: the moon above, the day under it, brushed on paper"""
    n=512;o=np.ones((n,n),np.float32);m=moon(E[i]);k=330;m=cv2.resize(m,(k,k),interpolation=cv2.INTER_AREA);e=cv2.resize(edge,(k,k),interpolation=cv2.INTER_AREA);x0=(n-k)//2;y0=28;q=o[y0:y0+k,x0:x0+k];q[:]=q*(1-e)+m*e
    yy,xx=np.mgrid[0:n,0:n];r=np.hypot(xx-n/2+.5,yy-y0-k/2+.5);o*=1-.55*np.exp(-((r-k/2*.995)/2.1)**2);o*=1-.20*np.exp(-((r-k/2*1.075)/1.6)**2)
    im=Image.new('L',(n,n));d=ImageDraw.Draw(im);D=days[i];spaced(d,n/2,432,str(D.day),F1,2);spaced(d,n/2,474,MON[D.month-1]+' '+str(D.year),F2,5);t=np.asarray(im,np.float32)/255;o*=1-.72*t*(.86+.14*np.clip(WASH,-1,1));w=np.minimum(np.minimum(xx,n-1-xx),np.minimum(yy,n-1-yy))/40.;w=np.clip(w,0,1);return np.clip(1+(o*(1+.03*WASH)-1)*w*w*(3-2*w),0,2)
WASH=field(512,3,60,1.3)
if __name__=='__main__':
    D=np.lib.format.open_memmap(BUILD+'decals.npy','w+',np.uint8,(730,512,512))
    for i in range(730):D[i]=np.round(decal(i)*127.5)
    D.flush();json.dump(dict(E=E.tolist(),ill=ill.tolist(),day=[d.isoformat() for d in days]),open(BUILD+'days.json','w'))
    full=[days[i].isoformat() for i in range(1,729) if ill[i]>ill[i-1] and ill[i]>=ill[i+1]][:14];print('full moons',full)
    # ---------- rice paper: long fibres in a thin cloud, 1024 dots, repeats.  channels: light let through, crumple slopes x y, fibre
    import cairocffi as ca
    n=1024;s=ca.ImageSurface(ca.FORMAT_A8,n,n);c=ca.Context(s);c.set_line_cap(ca.LINE_CAP_ROUND)
    for _ in range(5200):
        x,y,a=R.uniform(0,n),R.uniform(0,n),R.uniform(0,TAU);L=R.gamma(2.2,26);b1,b2=R.normal(0,.5,2);w=R.uniform(.35,1.5)*(1.9 if R.random()<.04 else 1);al=R.uniform(.05,.34)
        for ox in(-n,0,n):
            for oy in(-n,0,n):
                X,Y=x+ox,y+oy
                if not(-200<X<n+200 and -200<Y<n+200):continue
                c.set_source_rgba(1,1,1,al);c.set_line_width(w);c.move_to(X,Y);c.curve_to(X+L*.33*math.cos(a+b1),Y+L*.33*math.sin(a+b1),X+L*.66*math.cos(a+b2),Y+L*.66*math.sin(a+b2),X+L*math.cos(a),Y+L*math.sin(a));c.stroke()
    s.flush();fib=np.frombuffer(s.get_data(),np.uint8).reshape(n,s.get_stride())[:,:n].astype(np.float32)/255
    cl=field(n,2,24,1.3);fine=field(n,60,420,.7);trans=1+.05*cl+.04*fine-.62*(fib-fib.mean())
    H=np.zeros((n,n),np.float32);yy,xx=np.mgrid[0:n,0:n].astype(np.float32)/n
    for k in range(46):                                                                          # crumple: sharp folds in every direction, on warped paper
        a,b=R.integers(-4,5),R.integers(-4,5)
        if a==0 and b==0:continue
        u=a*xx+b*yy+.030*field(n,1.5,9,1.6)+R.random();t=np.abs((u%1)-.5);H+=np.minimum(t,R.uniform(.12,.5))/math.hypot(a,b)*R.uniform(.4,1)
    H+=.0022*field(n,10,120,1.5);H=cv2.GaussianBlur(np.tile(H,(3,3))[n-32:2*n+32,n-32:2*n+32],(0,0),1.6)
    g1=(H[1:,:]-H[:-1,:])[31:31+n,32:32+n];g0=(H[:,1:]-H[:,:-1])[32:32+n,31:31+n];k=1/max(g0.std(),g1.std());np.save(BUILD+'paper.npy',np.stack([trans,g0*k,g1*k,fib],-1).astype(np.float32))
    # ---------- salt: plates that dried, with ridges pushed up between them.  20 m, repeats
    n=3072;S=20.;m=17;q=(np.stack(np.meshgrid(np.arange(m),np.arange(m)),-1).reshape(-1,2)+R.uniform(-.15,1.15,(m*m,2)))/m
    for _ in range(3):
        t=cKDTree(q%1.,boxsize=1.);d,i=t.query(q%1.,k=7);v=((q%1.)[:,None]-(q%1.)[i[:,1:]]+.5)%1.-.5;q=q+(v*np.maximum(1.02/m-d[:,1:],0)[...,None]/np.maximum(d[:,1:],1e-6)[...,None]).sum(1)*.3
    yy,xx=np.mgrid[0:n,0:n].astype(np.float32)/n;w=lambda:field(n,6,60,1.7)*.0040+field(n,60,600,1.2)*.0009;X=(xx+w())%1.;Y=(yy+w())%1.
    d,_=cKDTree(q%1.,boxsize=1.).query(np.stack([X,Y],-1).reshape(-1,2),k=2,workers=-1);d=d.reshape(n,n,2)*S;e=(d[...,1]-d[...,0]).astype(np.float32);th=.055*(1+.45*field(n,5,40,1.4)).clip(.35,2.2)
    rid=np.exp(-(e/th)**1.5);crust=field(n,60,1400,.75);lump=field(n,14,240,1.15);h=rid*(1+.22*lump+.16*crust)+.05*lump+.030*crust
    m2=7;q2=R.random((900,2));d2,_=cKDTree(q2,boxsize=1.).query(np.stack([X,Y],-1).reshape(-1,2),k=2,workers=-1);d2=d2.reshape(n,n,2)*S;e2=(d2[...,1]-d2[...,0]).astype(np.float32);h+=.20*np.exp(-(e2/.022)**1.4)*(.5+.5*np.tanh(lump))
    alb=np.clip(.50+.40*rid+.06*lump+.045*crust-.12*np.exp(-(np.maximum(e-.10,0)/.10)**2)*(1-rid),.12,1.);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*n/S/2*.035;dz=(np.roll(h,-1,0)-np.roll(h,1,0))*n/S/2*.035
    np.save(BUILD+'salt.npy',np.stack([alb,dx,dz,rid],-1).astype(np.float32));print('salt',alb.mean(),dx.std())
