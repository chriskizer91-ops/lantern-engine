"""one finished picture of P3.   frame(T,w) → 8-bit RGB.
   python3 frame.py land [spp]         paints the land's light for every second frame that is not there yet → data/parts/P3/land/ (the slow step; carries on where it stopped)
   python3 frame.py draw [a b] puts land, cloud and Earth together → rough/P3 (carries on; frames a…b first; delete a frame to draw it anew)
   python3 frame.py test w T T …       tests, straight to the scratch folder"""
import sys,os,time;from path import *;import cv2,kit,film
from cloud import cloud
FI=film.FINAL;CA=film.HERE+'/data/parts/P3/';LD=CA+('land_f/' if FI else 'land/');os.makedirs(LD,exist_ok=True);TMP='/tmp/claude-0/s/325160146313/scratchpad/P3';W,H=film.W,film.H      # FILM=final: full size, own caches; framef.py puts the final frames together
LAND_END,EARTH_ON=70.3,75.2
c1=lambda pts,s=.3:smooth(curve(pts),s)
def shown(I,exposure,contrast,colour,bloom=.06,vignette=.10):
    """film.look, but the answer stays a fine number 0…1 (h,w,3)"""
    I=np.nan_to_num(np.asarray(I,np.float32));h,w=I.shape[:2];k=w/1920;J=kit.glow(I,bloom,sizes=tuple(max(.6,s*k) for s in(3,9,28,85)));X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h)*h/w);J=J*(1-vignette*(X*X+Y*Y))[...,None].astype(np.float32);return kit.film(J,exposure,contrast,colour)
lin=lambda y:np.clip(y,0,1).astype(np.float32)**2.2
# ------------------------------------------------ land
def landfile(n):return f'{LD}{n:05d}.npz'
KEYS=list(range(1376,1696,4));KW={0:.12,1:.43,2:.42,3:.42,4:.44,5:.15,6:.05}          # every fourth frame is painted; each film frame is the mean of the nearest few, moved to its place through their distances: calm trees at a quarter of the cost. The weights make every frame equally sharp, else it would flicker. spp must be 1, 4, 9 or 16
def paint(n,w=W,spp=4):
    import land3;I,z=land3.light(film.at(n),w,spp);p=landfile(n);z=cv2.resize(np.where(z>0,z,3e5).astype(np.float32),(480,201),interpolation=cv2.INTER_AREA);np.savez(p+'.tmp.npz',I=I.astype(np.float16),z=z);os.replace(p+'.tmp.npz',p)
_kc={}
def key(n):
    if n not in _kc:
        if len(_kc)>5:_kc.pop(min(_kc))
        q=np.load(landfile(n));_kc[n]=(q['I'].astype(np.float32),q['z'])
    return _kc[n]
def gather(n,w=W):
    """the land's light at film frame n (any whole number), and its distance (240 x 100)"""
    h=round(w*402/960);c=land_cam(film.at(n),w,h);d=c.rays().astype(np.float32);ks=[(k,KW[abs(k-n)]) for k in range(n-6,n+7) if k%4==0 and os.path.exists(landfile(k))];k0=min(ks,key=lambda q:abs(q[0]-n))[0];O=0;S=0
    def to(k,X):
        q=land_cam(film.at(k),w,h);x,y,_=q.see(X.reshape(-1,3));return q,x.reshape(h,w).astype(np.float32)-.5,y.reshape(h,w).astype(np.float32)-.5
    zk=cv2.resize(key(k0)[1],(w,h),interpolation=cv2.INTER_LINEAR);t=zk
    for _ in range(2 if k0!=n else 0):q,x,y=to(k0,c.eye+d*t[...,None]);zz=cv2.remap(zk,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);P=(np.stack([(x+.5-w/2)/q.f,(h/2-y-.5)/q.f,np.ones_like(x)],-1));P/=np.linalg.norm(P,axis=-1,keepdims=True);t=np.linalg.norm(q.eye+(P@q.R)*zz[...,None]-c.eye,axis=-1).astype(np.float32)
    for k,g in ks:
        I=key(k)[0]
        if I.shape[1]!=w:I=cv2.resize(I,(w,h),interpolation=cv2.INTER_AREA)
        if k==n:O=O+g*I;S=S+g;continue
        q,x,y=to(k,c.eye+d*t[...,None]);m=g*(cv2.remap(np.ones((h,w),np.float32),x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)>.99);O=O+m[...,None]*np.maximum(cv2.remap(I,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0);S=S+m
    bad=S<1e-3;S=np.where(bad,1,S)[...,None] if np.ndim(S) else S;O=O/S
    if np.any(bad):q,x,y=to(k0,c.eye+d*t[...,None]);O[bad]=cv2.remap(key(k0)[0],x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[bad]
    return O,cv2.resize(cv2.GaussianBlur(t,(0,0),max(.6,w/480)),(240,100),interpolation=cv2.INTER_AREA)
# the finish of scenes/land/finish.py, with one difference: the haze that it takes off (there: the light of the darkest places of the picture) is a curve in time, so that nothing flickers. measured by veil() on small pictures: red, green, blue of the darkest 1 %
def _veil():
    f=CA+'veil.npy';q=np.load(f) if os.path.exists(f) else np.array([[58.1,.00442,.00566,.00856],[62,.00501,.00661,.01106],[64,.00429,.00586,.01074],[66,.00355,.00493,.00961],[68,.00322,.00451,.00893]]);T=np.concatenate([[56,57.],q[:,0],[72,88]]);return [smooth(curve(np.stack([T,np.concatenate([[q[0,k]]*2,q[:,k],[q[-1,k]]*2])],1)),.5) for k in(1,2,3)]
VE=_veil();VK=[c1(p) for p in([(56,.955),(59.5,.955),(66,.97),(88,.97)],[(56,1.),(59.5,1.),(66,1.),(88,1.)],[(56,.94),(59.5,.94),(66,.985),(88,.985)])];NEAR=c1([(56,20),(59.5,20),(66,36),(70,55),(88,60)])
def tone(I,z,T):
    import finish as FN;Q=FN.Q;A=lambda v:np.array(v,np.float32);zz=z/1000;v=A([at(VE[k],T)*at(VK[k],T) for k in range(3)])*(1-.35*np.clip((zz-at(NEAR,T))/Q['far'],0,1))[...,None]
    J=I-v;s=v*Q['knee'];J=np.where(J>0,np.sqrt(np.maximum(J,0)**2+s*s),s*np.exp(np.minimum(J/s,0)));J=J*A(Q['wb']);l=(J@A([.2126,.7152,.0722]))[...,None];w=l**1.3/(l**1.3+Q['mid']**1.3);J=J*(A(Q['sh'])*(1-w)+A(Q['hi'])*w);b=np.clip((J[...,2:]/np.maximum(J[...,1:2],1e-6)-.36)/.22,0,1);w=l**4/(l**4+Q['top']**4)*b*(1-.62*np.clip((zz-at(NEAR,T))/40,0,1))[...,None];return J*(1+(A(Q['gold'])-1)*w)
def crisp(I,a,s=.9):r=np.sqrt(np.maximum(I,0));return np.maximum(r+a*(r-cv2.GaussianBlur(r,(0,0),s)),0)**2
def land(I,z,T):return shown(tone(crisp(I,.06) if I.shape[1]==W else I,z,T),6.8,1.9,1.08)
# ------------------------------------------------ Earth
RIM=.6
LIFT=c1([(56,.30),(77.8,.30),(79.5,.22),(83.5,0),(88,0)],.4);CLEAR=c1([(56,.0),(75.,.0),(75.2,1),(88,1)],.02);HALO=c1([(56,0),(75.3,0),(76.2,.10),(77.2,.30),(77.7,.15),(78.3,0),(88,0)],.15)      # CLEAR = share of the Earth's light that comes straight through the veil, the rest is spread softly; HALO = how much the veil glows with it
CR=.55;ED=CA+('earth_f/' if FI else 'earth/');os.makedirs(ED,exist_ok=True);EKEYS=list(range(1796,2084,4));_ek={}
def ekey(n,w=W,ss=2):
    """the Earth's light, painted for every fourth frame and kept"""
    f=f'{ED}{n:05d}.npy'
    if n not in _ek:
        if len(_ek)>3:_ek.pop(min(_ek))
        if os.path.exists(f):I=np.load(f)
        else:import earth3;I=earth3.light(film.at(n),w,ss);np.save(f+'.tmp.npy',I.astype(np.float16));os.replace(f+'.tmp.npy',f)
        _ek[n]=I.astype(np.float32)
    return _ek[n]
def egather(n,w=W):
    """the Earth at film frame n from the two painted ones beside it: every point of the ball is followed exactly (only the distance and the turn of the camera change), the rim by its height above the ground"""
    import earth3;a=n//4*4
    h=round(w*402/960);c=earth3.cam(film.at(n),w,h);R=6371.;U=c.eye/np.linalg.norm(c.eye);D=np.linalg.norm(c.eye)/R;d=c.rays();ca=d@-U;al=np.arccos(np.clip(ca,-1,1));e=d+U*ca[...,None];e/=np.maximum(np.linalg.norm(e,axis=-1,keepdims=True),1e-9);p=np.sin(al)*D;g=np.arcsin(np.clip(p,0,1))-al;k=np.clip((.992-p)/.05,0,1);k=k*k*(3-2*k);O=0;S=0
    for m,q in(((a,1-(n-a)/4),(a+4,(n-a)/4)) if n>a else ((a-4,.5),(a+4,.5))):                    # never one alone: its sharper look would flicker six times a second
        b=earth3.cam(film.at(m),w,h);Db=np.linalg.norm(b.eye)/R;a1=np.arctan2(np.sin(g),Db-np.cos(g));a2=np.arcsin(np.clip(p/Db,0,1));t=(k*a1+(1-k)*a2)[...,None];v=-U*np.cos(t)+e*np.sin(t);x,y,z=b.see(v.reshape(-1,3),far=True);x,y=(x.reshape(h,w)-.5).astype(np.float32),(y.reshape(h,w)-.5).astype(np.float32)
        q=(np.clip(np.minimum(np.minimum(x+.5,w-.5-x),np.minimum(y+.5,h-.5-y))/6,1e-4,1)*q)[...,None]                    # what lay outside the closer picture is taken from the farther one
        O=O+q*np.maximum(cv2.remap(ekey(m),x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0);S=S+q
    O=O/S
    return O
def earth(T,w,ss):
    import earth3;h=round(w*402/960);n=T*24;I=egather(int(round(n))) if w==W and abs(n-round(n))<1e-6 else earth3.light(T,w,ss);y=lin(shown(earth3.crisp(I,CR if w==W else .25),2.3+at(LIFT,T),1.45,1.12));k=at(CLEAR,T);q=cv2.resize(y,(w//4,h//4),interpolation=cv2.INTER_AREA) if k<.999 or at(HALO,T)>.004 else None;G_=lambda s_:cv2.resize(cv2.GaussianBlur(q,(0,0),s_*w/960/4),(w,h),interpolation=cv2.INTER_CUBIC)
    return y,(y*k+(1-k)*(.45*G_(9)+.55*G_(30)) if k<.999 else y),(cv2.GaussianBlur(q,(0,0),34*w/960/4) if at(HALO,T)>.004 else None)
NB=c1([(56,0),(73,0),(76,.6),(77,1),(88,1)])
def smear(q,T,a):
    """drawn out along the lines that lead away from where the stream comes from, by the share a"""
    if a<.004:return q
    from cloud import AIM
    h,w=q.shape[:2];f=w/2/math.tan(math.radians(at(FOV,T))/2);u,v=AIM(T);cx,cy=w/2+f*u-.5,h/2-f*v-.5;X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));return sum(cv2.remap(q,(cx+(X-cx)*k).astype(np.float32),(cy+(Y-cy)*k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for k in 1+a*(np.arange(7)/6-.5))/7
SIDE=c1([(56,1.),(75,1.),(77.5,.5),(88,.5)])
# soft beams of sunlight in the pale cloud (70 to 73 s): stripes that spread from the Sun's side and turn with it
BEAM=c1([(56,0),(69.9,0),(71.,1.),(72.2,1.),(73.6,0),(88,0)]);_bn=np.random.default_rng(5).random(64)
def beams(T,w,h,u):
    X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(1,-1,h)*h/w);x,y=u[0]*1.5-X,u[1]*1.5-Y;r=np.hypot(x,y);a=np.arctan2(x*u[1]-y*u[0],x*u[0]+y*u[1])
    def n(q):i=np.floor(q).astype(int);f=q-i;f=f*f*(3-2*f);return _bn[i%64]*(1-f)+_bn[(i+1)%64]*f
    b=.65*n(a*5.5+20+.10*(T-71))+.35*n(a*13+40-.16*(T-71));b=np.clip((b-.42)/.44,0,1);return (b*b*(3-2*b)*np.exp(-.75*np.maximum(r-.5,0))).astype(np.float32)
# ------------------------------------------------ all together
def frame(T,w=W,ss=2,cw=0,L=None,grain=.0035,seed=None):
    h=round(w*402/960);seed=int(round(T*24)) if seed is None else seed;D=np.zeros((h,w,3),np.float32);halo=None
    if T<LAND_END:I,z=L if L is not None else gather(int(round(T*24)),w);D=lin(land(I,cv2.resize(z,(I.shape[1],I.shape[0])),T));k=film.ss(69.5,70.25,T);D=D*(1-k)+k*D.mean((0,1))
    if T>EARTH_ON:
        y,b,halo=earth(T,w,ss);D=b
    if 64.6<T<78.7:
        cw=min(cw or round(480+120*film.ss(75,76.2,T)),w);s=1.0*cw/480;B=lambda q,s_:cv2.GaussianBlur(q,(0,0),max(s_,.5))
        if T>73:                                # what is close to the lens is a layer of its own: soft, and drawn out along its way past us
            o,tr,_,o1,t1=cloud(T,cw,seed=seed,layers=True);n=at(NB,T);o,tr=B(o,s),B(tr,s);o1,t1=smear(B(o1,s*(1+5*n)),T,.16*n),smear(B(t1,s*(1+5*n)),T,.16*n);o=o1+t1[...,None]*o;tr=t1*tr
        else:o,tr,_=cloud(T,cw,seed=seed);o,tr=B(o,s),B(tr,s)
        if cw!=w:o,tr=cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC),cv2.resize(tr,(w,h),interpolation=cv2.INTER_CUBIC)
        # the Sun's side of the mist is brighter and warmer: the light is seen to turn with us, from the left (04) over the top to the right (05)
        u=land_cam(T,96,40).R@G.SUN;u=u[:2]/np.hypot(*u[:2]);X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(1,-1,h)*h/w);g=(X*u[0]+Y*u[1]).astype(np.float32)*at(SIDE,T);o=o*np.stack([np.exp(k*g) for k in(.62,.46,.26)],-1)
        tr=np.clip(tr,0,1)[...,None];a=1-tr;o=np.maximum(o,0);c=1-np.exp(-o/np.maximum(a,1e-4))
        if at(BEAM,T)>.004:b=beams(T,w,h,u)[...,None]*at(BEAM,T);c=c*(1-.10*at(BEAM,T)+.02*b)+(1-c)*b*np.array([.30,.24,.16],np.float32)
        if halo is not None:                    # thin cloud in front of the lit globe shines: the edges of the holes
            q=cv2.resize(halo,(w,h),interpolation=cv2.INTER_CUBIC);e=(4*tr*a);c=c+(1-c)*np.clip(q*(.4*at(HALO,T)*(1-e)+RIM*e),0,.9)
        if LAND_END-.8<T<EARTH_ON+.2:           # deep in the cloud a gap shows only more, dimmer cloud, never black
            k=film.ss(LAND_END-.8,LAND_END-.1,T)*(1-film.ss(EARTH_ON-.8,EARTH_ON,T));D=D*(1-k)+k*c.mean((0,1))*.62
        D=D*tr+a*c
    y=np.clip(D,0,1)**(1/2.2);r=np.random.default_rng(seed);y=y+(r.normal(0,1,(h,w))*grain*np.clip(.25+y.mean(-1)*3,0,1))[...,None];return np.clip(y*255+r.uniform(-.5,.5,(h,w,1)),0,255).round().astype(np.uint8)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='test':
        w=int(a[1])
        for T in map(float,a[2:]):
            t=time.time();L=None;f=f'{TMP}/l_{T:05.1f}.npz'
            if T<LAND_END:q=np.load(f);h=round(w*402/960);L=(cv2.resize(q['I'],(w,h),interpolation=cv2.INTER_AREA),cv2.resize(cv2.GaussianBlur(np.where(q['z']>0,q['z'],3e5).astype(np.float32),(0,0),1),(240,100),interpolation=cv2.INTER_AREA))
            o=frame(T,w,1 if w<700 else 2,cw=min(w,640),L=L);cv2.imwrite(f'{TMP}/f_{T:05.2f}.png',o[...,::-1]);print(T,round(time.time()-t,2),flush=True)
    if a[0]=='land':
        spp=int(a[1]) if len(a)>1 else 4;t=time.time();lim=float(os.environ.get('MINUTES','9'))*60;k=0
        N=[n for n in KEYS if not os.path.exists(landfile(n))]
        for n in N:
            if time.time()-t>lim:break
            paint(n,spp=spp);k+=1
        print('painted',k,'left',len(N)-k,round(time.time()-t),'s',round(time.process_time()),'cpu')
    if a[0]=='draw':
        F=list(film.span('P3'));q=[int(v) for v in a[1:] if v.isdigit()];F=sorted(F,key=lambda n:0 if not q or q[0]<=n<=q[1] else 1);t=time.time();k=0;lim=float(os.environ.get('MINUTES','9'))*60;s=[v for v in a if '/' in v]
        if 'only' in a:F=[n for n in F if q[0]<=n<=q[1]]                    # draw a b only 0/2: just these frames, the first of two workers. ROUGH=folder draws them somewhere else first
        if s:F=F[int(s[0][0])::int(s[0][2])]
        for n in F:
            if time.time()-t>lim:break
            if film.have('P3',n) or (film.at(n)<LAND_END and not (any(os.path.exists(landfile(k)) for k in range(n-3,n+1)) and any(os.path.exists(landfile(k)) for k in range(n,n+4)))):continue
            film.save('P3',n,frame(film.at(n)));k+=1
        print('drawn',k,round(time.time()-t),'s',round(time.process_time()),'cpu')
