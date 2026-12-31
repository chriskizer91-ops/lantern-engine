"""P4 at full size. Same path, same light as draw.py; new here: the Moon's far north from finer measured heights with small invented ground below them (moonfine.py), neutral Moon colours, cities with a bright heart and a soft skirt, a quicker Earth (earthfast.py), rings whose movement runs together without combs (saturnfast.py), dark tones without steps.
   python3 full.py T [T …] [out=folder] [w=1920]      single pictures (png)
   python3 full.py draw [from to] [minutes=9]         draws what is missing into final/P4, one processor; as many at the same time as you like; carries on where it stopped
   python3 full.py redo from to                       marks a stretch to be drawn again"""
import os,sys
os.environ['FILM']='final'
for v in('NUMBA_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(v,os.environ.get('HEAVY_CORES','1'))
import json,draw as D,earthfast as EF,moonfine as MF_,saturnfast as SF,kit
from draw import *
C=D.C;cv2.setNumThreads(1)
def G(a,s):return cv2.GaussianBlur(a,(0,0),s,borderType=cv2.BORDER_CONSTANT) if s>.25 else a
def earth(c,fine=1.):
    """→ box, light, through"""
    x,y,_=c.see(np.zeros((1,3)));De=np.linalg.norm(c.eye);r=c.f*math.tan(math.asin(RE/De));B=box(x[0],y[0],r*6471/6371,c.w,c.h);s=int(np.clip(round(3 if r>60 else 180/max(r,1)),2,12));km=RE/r/s
    tw=next((t for t in(450,900,1800,3600) if 40030/t<km*1.25),10800 if r>95 else 3600);I,K,Q=EF.picture(once(('E',tw),lambda:etex(tw)),FIXED.T@c.eye,c.R@FIXED,c.f,c.w,c.h,B,s,.007+(.004-.007)*float(ss(88,106,c.T)),.08+(.04-.08)*float(ss(88,106,c.T)),N=24 if r>40 else 16)
    k=r/381;p=40;K=np.pad(K,p);K=(.40*K+.42*G(K,.8*k)+.30*G(K,1.7*k)+.08*G(K,8*k))[p:-p,p:-p]      # cities: the same shares as in P3
    return B,I+K[...,None]*EA.CITY.astype(np.float32),Q
HOME=np.array([1.0450,.9917,.9493],np.float32)
def neutral(I,keep=.3):
    """the map's colour differences mostly taken out: what is left is the warm grey of the soil"""
    y=(I@np.array([.2126,.7152,.0722],np.float32))[...,None];return y*HOME*(1-keep)+I*keep
FAR=(108.45,108.95)                                                                         # path time: the fine sheets hand over to the map of the whole Moon
def moon(c,fine=1.):
    """→ box, light, cover"""
    v=MP-c.eye;L=np.linalg.norm(v);x,y,z=c.see(MP[None]);a=math.asin((RM+11)/L);n=1-float(ss(*FAR,c.T))
    if n<=0:
        m=_old(c,fine);return None if m is None else (m[0],neutral(m[1]),m[2])
    if z[0]<=0 and a<1.3:return None
    B=(0,c.w,0,c.h)
    if L>9e3:B=box(x[0],y[0],c.f*math.tan(min(a,1.5))*1.03,c.w,c.h)
    if B is None:return None
    g=8;gx=np.arange(B[0],B[1]+g,g);gy=np.arange(B[2],B[3]+g,g);X,Y=np.meshgrid((gx-c.w/2)/c.f,(c.h/2-gy)/c.f);dd=X[...,None]*c.R[0]+Y[...,None]*c.R[1]+c.R[2];dd/=np.linalg.norm(dd,axis=-1,keepdims=True);k=np.arccos(np.clip(dd@(v/L),-1,1))<a+12/c.f
    if not k.any():return None
    B=(max(B[0],int(gx[k.any(0)].min())-g),min(B[1],int(gx[k.any(0)].max())+g),max(B[2],int(gy[k.any(1)].min())-g),min(B[3],int(gy[k.any(1)].max())+g));M=MV.MF
    I,V_=MF_.render(M@(c.eye-MP),c.R@M.T,c.f,c.w,c.h,B,M@unit(SP-MP),3,3,float(ss(104.25,104.9,c.T)))
    if n<1:
        b,i,q=_old(c,fine);O=np.zeros((c.h,c.w,3),np.float32);P_=np.zeros((c.h,c.w),np.float32);O[b[2]:b[3],b[0]:b[1]]=neutral(i);P_[b[2]:b[3],b[0]:b[1]]=q;k=(slice(B[2],B[3]),slice(B[0],B[1]));I=I*n+O[k]*(1-n);V_=V_*n+P_[k]*(1-n)
    return B,I,V_
_old=D.moon
def saturn(c,p,k,fine,T,**_):
    """→ light of globe, rings, haze, moons; what passes through; whether the Sun is free"""
    import make07 as M7;h,w=c.h,c.w;sh=.5*(1-float(ss(122.8,125.2,T)));N=9;t=lambda u:T+sh/24*(u-.5);cm=lambda u,W=w,H_=h:(lambda q:camera(dict(q,eye=q['sat']/RS),W,H_))(pose(t(u)));e9,g9=once('norm',D._norm)
    K=[[cm(i/N),cm((i+.5)/N),cm((i+1)/N)] for i in range(N)] if sh>0 else [[cm(.5)]*3]*N;L=SF.layers(K,3,1.2+1.5*sh/.5);tr=L['through'].astype(np.float32);us=(1/6,.5,5/6) if sh>.02 else (.5,);E=0;G_=0
    for u in us:v=cm(u,w//3,h//3);E=E+M7._dust(v.rays()@M7.AX.T,M7.AX@v.eye,M7.S0,72)[0]/len(us)
    v=cm(.5);G_=M7._dust(v.rays()@M7.AX.T,M7.AX@v.eye,M7.S0,0)[1];q=float(ss(.02,.12,sh))
    if q>0:
        us=[(i+.5)/7 for i in range(7)];g=0
        for u in us:v=cm(u,w//2,h//2);g=g+M7._dust(v.rays()@M7.AX.T,M7.AX@v.eye,M7.S0,0)[1]/len(us)
        G_=G_*(1-q)+UPS(g,w,h)*q
    E=UPS(np.minimum(E/e9,6.),w,h);G_=np.minimum(G_/g9,6.).astype(np.float32)
    S_=E[...,None]*np.array([.50,.48,1.],np.float32)*(.0055*.13*float(ss(119.7,121.2,T)))*tr[...,None]+G_[...,None]*np.array([.62,.68,1.],np.float32)*(.004*.17)*tr[...,None]+L['crescent']*.055+L['shine']*.36+L['rings']*np.array([1.04,.985,.86],np.float32)*.062+L['ringshine']*.22
    x,y,_=c.see(SP[None]);hid=float(tr[int(np.clip(y[0],0,h-1)),int(np.clip(x[0],0,w-1))]);return S_+M7.moons(cm(.5),k,tr)*.25,tr,hid
_sm=D.smear
def smear(layer,cover,c,blur,centre,rad):
    """the open shutter in as many steps as the movement has pixels, so that the copies run together"""
    ra=c.f*math.tan(math.asin(min(.999,rad/np.linalg.norm(c.eye-centre))));a=c.see(centre[None]);mv=0.
    for q in(blur[0],blur[-1]):
        b=q.see(centre[None]);z=q.f*math.tan(math.asin(min(.999,rad/np.linalg.norm(q.eye-centre))))/ra
        for sx in(-1,1):
            for sy in(-1,1):px=np.clip(a[0][0]+sx*ra,0,c.w);py=np.clip(a[1][0]+sy*ra,0,c.h);mv=max(mv,2*math.hypot(z*(px-a[0][0])+b[0][0]-px,z*(py-a[1][0])+b[1][0]-py))
    n=int(np.clip(math.ceil(mv/.7),5,25))
    if n>5:blur=[camera(dict(p,eye=p['home']),c.w,c.h) for p in(pose(c.T+.5/24*((j+.5)/n-.5)) for j in range(n))]
    return _sm(layer,cover,c,blur,centre,rad)
D.smear=smear
_z=D.zodiac
D.earth=earth;D.moon=moon;D.saturn_light=saturn;D.zodiac=lambda c,w=320:_z(c,w)
def asteroidlight(c,k):
    """as in draw.py; the hundreds of thousands that only make a glow are gathered on a third of the size, ten times quicker"""
    import make07 as M7;p,Hm=once('ast',M7.asteroids);rel=p-(c.eye-SP)/KM_AU;dist=np.linalg.norm(rel,axis=1);r=np.linalg.norm(p,axis=1);b=10**(-.4*(Hm+5*np.log10(r*dist)-20.5));b=2.2*(b/(1+b/4))**.55;x,y,z=c.see(rel,far=True);A=np.zeros((c.h,c.w,3),np.float32);ok=z>0;near=b>np.sort(b[ok])[-2500]
    col=b[:,None]*np.array([1,.8,.55]);j=ok&near;D.add(A,x[j],y[j],col[j],.6*k);j=ok&~near;h,w=c.h//3,c.w//3;g=np.zeros((h,w,3),np.float32);D.add(g,x[j]*w/c.w,y[j]*h/c.h,col[j]/9,2.45*k/3);return (A+UPS(g,c.w,c.h))*.00022*k*k
D.asteroidlight=asteroidlight
_cr=D.crisp
def crisp(I,a,s):
    """the Earth's share slides instead of jumping at 95 s; the fine Moon needs less than the soft one did"""
    T=crisp.T
    if crisp.k==0 and T<112:a=.25+.10*float(ss(92,98,T))
    elif T<109:a=.35+((.27+.11*float(ss(101.5,107,T)))-.35)*(1-float(ss(*FAR,T)))
    crisp.k+=1;return _cr(I,a,s*(.9 if T<112 else 1.))
D.crisp=crisp
def light(T,w=1920):crisp.T=T;crisp.k=0;return D.light(T,w)
def look(I,exposure,contrast,colour,bloom,vignette,n):
    """film.look, with a dither that leaves no steps in dark, slow gradients: triangular, for each colour apart"""
    I=np.nan_to_num(np.asarray(I,np.float32)[...,:3]);h,w=I.shape[:2];q=w/1920;J=kit.glow(I,bloom,sizes=tuple(max(.6,s*q) for s in(3,9,28,85)));X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h)*h/w);J=J*(1-vignette*(X*X+Y*Y))[...,None].astype(np.float32);y=kit.film(J,exposure,contrast,colour)*255
    r=np.random.default_rng(90000+n);return np.clip(y+(r.random(y.shape,np.float32)-r.random(y.shape,np.float32)),0,255).round().astype(np.uint8)
def save(n,rgb):
    """film.save, but where the picture is almost only dark glow (from 109.5 s) at the finest setting: the usual one swallows the dither and brings back coloured steps (measured: 1.2 steps of 255 off, .7 with this)"""
    if n<109.5*24:return film.save('P4',n,rgb)
    p=film.path('P4',n);os.makedirs(os.path.dirname(p),exist_ok=True);cv2.imwrite(p+'.tmp.jpg',rgb[...,::-1],[1,100,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]);os.replace(p+'.tmp.jpg',p)
def frame(T,w=1920):n=round(T*24);t=early(T);q=ramps(t);return look(light(t,w),q['ev'],q['contrast'],q['colour'],q['bloom'],q['vignette'],n)
if __name__=='__main__':
    a=sys.argv[1:];o=dict(x.split('=') for x in a if '=' in x);t0=time.time();num=[float(x) for x in a if x.replace('.','').isdigit()]
    if a[0]=='redo':
        J=C+'/redo_full.json';S=json.load(open(J)) if os.path.exists(J) else {};S[f'{num[0]}-{num[1]}']=time.time();json.dump(S,open(J,'w'))
    elif a[0]!='draw':
        f=o.get('out','/tmp/claude-0/s/325160146313/scratchpad/p4');os.makedirs(f,exist_ok=True)
        for T in num:t=time.time();c0=time.process_time();i=frame(T,int(o.get('w',1920)));cv2.imwrite(f"{f}/{o.get('tag','f')}{T:.2f}.png",i[...,::-1]);print(T,round(time.time()-t,1),'s',round(time.process_time()-c0,1),'cpu',round(__import__('resource').getrusage(0).ru_maxrss/1e6,2),'GB',flush=True)
    else:
        a0,a1=num[:2] if len(num)>1 else (0,999);mins=float(o.get('minutes',9));LK=C+'/lockf';os.makedirs(LK,exist_ok=True);J=C+'/redo_full.json'
        def ok(n):
            if not film.have('P4',n):return False
            S=json.load(open(J)) if os.path.exists(J) else {};m=os.path.getmtime(film.path('P4',n));T=film.at(n);return all(m>v for k,v in S.items() if float(k.split('-')[0])<=T<=float(k.split('-')[1]))
        def claim(n):
            f=f'{LK}/{n}'
            try:os.close(os.open(f,os.O_CREAT|os.O_EXCL));return True
            except FileExistsError:
                try:
                    if time.time()-os.path.getmtime(f)>400:os.utime(f);return True
                except OSError:pass
                return False
        F=[n for n in film.span('P4') if a0<=film.at(n)<=a1 and not ok(n)];F=[n for j in(0,4,2,6,1,3,5,7) for n in F if n%8==j];d=0;left=False
        with open(C+'/cost_full.txt','a',1) as L:
            for n in F:
                if time.time()-t0>mins*60:left=True;break
                if 97.<film.at(n)<109.2 and not os.path.exists(C+'/sheet_col.npy'):left=True;continue      # the Moon's ground is not baked yet
                if ok(n) or not claim(n):continue
                c=time.process_time();save(n,frame(film.at(n)));d+=1;L.write(f'{n} {time.process_time()-c:.2f}\n')
                try:os.remove(f'{LK}/{n}')
                except OSError:pass
        print('drew',d,'of',len(F),'in',round(time.time()-t0),'s',round(__import__('resource').getrusage(0).ru_maxrss/1e6,2),'GB');sys.exit(3 if left else 0)
