"""one finished picture of P3 for the final film (1920 x 804). Same path, same moments, same light as frame.py; the cloud is drawn at full size (cloudf), with torn threads, light through them and one quiet sunbeam.
   FILM=final python3 framef.py draw [a b] [only] [minutes=8.5]   draws what is missing → final/P3 (any number of workers at once; carries on where it stopped)
   FILM=final python3 framef.py test T T …                         → the scratch folder"""
import sys,os,time;os.environ['FILM']='final';from path import *;from path import _r;import cv2,kit,film,frame as FR,cloudf as CF,cloud as CL,work
from frame import c1,lin,W,H
TMP='/tmp/claude-0/s/325160146313/scratchpad/P3f/';LAND_END,EARTH_ON=FR.LAND_END,FR.EARTH_ON
B=lambda q,s:cv2.GaussianBlur(q,(0,0),s) if s>.3 else q
def soft(q,s):
    """a wide blur, quickly: on a small copy"""
    d=max(1,int(s/3));h,w=q.shape[:2];return B(q,s) if d==1 else cv2.resize(B(cv2.resize(q,(w//d,h//d),interpolation=cv2.INTER_AREA),s/d),(w,h),interpolation=cv2.INTER_CUBIC)
def smear(q,T,a,n=15):
    """drawn out along the lines that lead away from where the stream comes from, by the share a. on a half-size copy: it is soft anyway"""
    if a<.004:return q
    h,w=q.shape[:2];q=cv2.resize(q,(w//2,h//2),interpolation=cv2.INTER_AREA);hh,ww=q.shape[:2];f=ww/2/math.tan(math.radians(at(FOV,T))/2);u,v=CL.AIM(T);cx,cy=ww/2+f*u-.5,hh/2-f*v-.5;X,Y=np.meshgrid(np.arange(ww,dtype=np.float32),np.arange(hh,dtype=np.float32));o=0
    for k in 1+a*(np.arange(n)/(n-1)-.5):o=o+cv2.remap(q,(cx+(X-cx)*k).astype(np.float32),(cy+(Y-cy)*k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.resize(o/n,(w,h),interpolation=cv2.INTER_CUBIC)
def shutter(q,T,open_=.36,far=11.):
    """a real camera's shutter stays open for a part of every frame: what streams past is drawn out a little along its way. worked out from how the camera moves through the cloud, for things about `far` km away"""
    v=np.array([np.interp(T+.02,CL._t,CL.POS[:,k])-np.interp(T-.02,CL._t,CL.POS[:,k]) for k in range(3)])/.04;v=_r(at(PSI,T),at(TH,T))@v;a=abs(v[2])/24*open_/far
    if a<.0012 or abs(v[2])<.4*np.hypot(v[0],v[1]):return q
    h,w=q.shape[:2];f=w/2/math.tan(math.radians(at(FOV,T))/2);cx,cy=w/2+f*v[0]/v[2]-.5,h/2-f*v[1]/v[2]-.5;n=int(np.clip(a*1000/3.5,2,8))+1;o=0
    for k in 1+a*(np.arange(n)/(n-1)-.5):M=np.array([[k,0,cx*(1-k)],[0,k,cy*(1-k)]],np.float32);o=o+cv2.warpAffine(q,M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    return o/n
def spill(q,cx,cy,n=36,reach=.75):
    """light that comes through a gap and is seen in the mist beside it: every bright place is drawn out, away from (cx,cy) in the small picture q"""
    h,w=q.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));o=0;g=0
    for i in range(n):k=1-reach*i/n;a=(1-i/n)**1.6;o=o+a*cv2.remap(q,cx+(X-cx)*k,cy+(Y-cy)*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);g+=a
    return o/g
def earth(T):
    """the Earth as it shows (linear 0…1): sharp, and a small copy for the light it throws on the cloud"""
    import earth3;n=T*24;I=FR.egather(int(round(n)),W) if abs(n-round(n))<1e-6 else earth3.light(T,W,2);y=lin(FR.shown(earth3.crisp(I,FR.CR),2.3+at(FR.LIFT,T),1.45,1.12));return y,cv2.resize(y,(W//8,H//8),interpolation=cv2.INTER_AREA)*np.array([.85,.97,1.13],np.float32)
RIM=c1([(56,.75),(88,.75)]);WARM=c1([(56,1),(68.5,1),(69.4,0),(88,0)]);PALE=c1([(56,0),(69.7,0),(70.2,1),(70.75,1),(71.3,0),(88,0)]);SHADE=c1([(56,0),(69.8,0),(70.8,1),(72.8,1),(74.2,0),(88,0)]);SPILL=c1([(56,0),(75.3,0),(76.,1.),(77.2,1.),(77.9,0),(88,0)],.15)
def big(q,w,h):return q if q[0].shape[1]==w else tuple(cv2.resize(x,(w,h),interpolation=cv2.INTER_CUBIC) for x in q)      # inside the cloud nothing is finer than three points: drawn 1440 wide there, full size from the tear on
def frame(T,L=None,E=None,Cq=None,parts=False):
    w,h=W,H;n=int(round(T*24));D=np.zeros((h,w,3),np.float32);small=None
    if T<LAND_END:
        I,z=L if L is not None else FR.gather(n,w);D=lin(FR.shown(FR.tone(FR.crisp(I,{0:.21,1:.28,2:.31,3:.28}[n%4]),cv2.resize(z,(w,h)),T),6.8,1.9,1.08))          # frames that lie between two painted ones are a trace softer: made equal, or the picture would breathe six times a second
        k=film.ss(69.5,70.25,T);D=D*(1-k)+k*D.mean((0,1))
    if T>EARTH_ON:D,small=E if E is not None else earth(T)
    if 64.6<T<78.7:
        o,tr,o1,t1=Cq if Cq is not None else big(CF.cloud(T,int(round((1440+480*film.ss(74.5,75.3,T))/16))*16),w,h);u=w/480;q=.75 if T<73 else .75;o,tr,o1,t1=B(o,q),B(tr,q),B(o1,q),B(t1,q);nb=at(FR.NB,T)
        if T>73 and nb>.003:s=q+u*5.5*nb;o1,t1=smear(soft(o1,s),T,.16*nb),smear(soft(t1,s),T,.16*nb)      # what is close to the lens: soft, and drawn out along its way past us
        o,tr=shutter(o,T),shutter(tr,T)
        o=o1+t1[...,None]*o;tr=t1*tr
        # the Sun's side of the mist is brighter and warmer
        s=land_cam(T,96,40).R@G.SUN;s=s[:2]/np.hypot(*s[:2]);X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(1,-1,h)*h/w);g=(X*s[0]+Y*s[1]).astype(np.float32)*at(FR.SIDE,T);o=o*np.stack([np.exp(k*g) for k in(.62,.46,.26)],-1)
        tr=np.clip(tr,0,1)[...,None];a=1-tr;o=np.maximum(o,0);c=(1-np.exp(-o/np.maximum(a,1e-4)))*(1-.085*at(PALE,T))
        if at(WARM,T)>.003:l=c.mean(-1,keepdims=True);k=np.clip((l-.18)/.4,0,1);c=c*(1-at(WARM,T)*k*k*(3-2*k)*np.array([-.02,.075,.215],np.float32))          # the first scraps stand in the same gold morning light as the fog below them (they looked green)
        if small is not None and at(FR.HALO,T)>.004:
            hw,hh=w//8,h//8;up=lambda q:cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC);H1=up(B(small,34*w/960/8));H2=up(B(small,9*w/960/8));e=4*tr*a          # thin cloud in front of the lit globe shines: the edges of the holes, threads
            hq=.55*H1+.45*H2;c=c+(1-c)*np.clip(hq*(.4*at(FR.HALO,T)*(1-e))+hq*at(RIM,T)*e,0,.92)
            if at(SPILL,T)>.004:
                seen=small*cv2.resize(tr[...,0],(hw,hh),interpolation=cv2.INTER_AREA)[...,None];m=seen.sum(-1);m=m*m;Y_,X_=np.mgrid[0:hh,0:hw];cx,cy=float((m*X_).sum()/(m.sum()+1e-6)),float((m*Y_).sum()/(m.sum()+1e-6));r=up(B(spill(seen,cx,cy),1.2));c=c+(1-c)*np.clip(r*.70*at(SPILL,T),0,.5)
        if LAND_END-.8<T<EARTH_ON+.2:k=film.ss(LAND_END-.8,LAND_END-.1,T)*(1-film.ss(EARTH_ON-.8,EARTH_ON,T));m=c.mean((0,1));D=D*(1-k)+k*m.mean()*.62*((1-.4*at(SHADE,T))*m/m.mean()+.4*at(SHADE,T)*np.array([.95,.88,1.17],np.float32))          # deep in the cloud a gap shows only more, dimmer cloud, never black
        D=D*tr+a*c
    y=np.clip(D,0,1)**(1/2.2);return np.clip(y*255+np.random.default_rng(n).uniform(-.5,.5,(h,w,1)),0,255).round().astype(np.uint8)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='test':
        for T in map(float,a[1:]):T=round(T*24)/24;c=time.process_time();o=frame(T);cv2.imwrite(f'{TMP}f_{T:06.2f}.png',o[...,::-1]);print(T,round(time.process_time()-c,1),'cpu',flush=True)
    if a[0]=='draw':
        lim=next((float(v[8:]) for v in a if v[:8]=='minutes='),8.5);q=[int(v) for v in a[1:] if v.isdigit()];F=[n for n in film.span('P3') if not film.have('P3',n)]
        if len(q)>1:F=[n for n in F if q[0]<=n<=q[1]] if 'only' in a else sorted(F,key=lambda n:not q[0]<=n<=q[1])
        def ready(n):
            if film.at(n)<LAND_END:return all(os.path.exists(FR.landfile(k)) for k in FR.KEYS if abs(k-n)<=6)
            if film.at(n)>EARTH_ON:b=n//4*4;return all(os.path.exists(f'{FR.ED}{k:05d}.npy') for k in((b,b+4) if n>b else (b-4,b+4)))
            return True
        os.makedirs(film.R+'/P3',exist_ok=True);work.run([n for n in F if ready(n)],lambda n:film.path('P3',n),lambda n:film.save('P3',n,frame(film.at(n))),lim,F)
