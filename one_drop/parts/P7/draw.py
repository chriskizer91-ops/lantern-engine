"""part 7 of the rough film: the river of galaxies → the cosmic web → nerve cells. 193.4 to 220.3 s.
   from nothing (each through heavy.py 3 2): prep.py web ; real11.py prep ; brain13.py prep 2 ; fixmid.py 2 ; then draw.py all 0/3, 1/3, 2/3
   melt.py: the river becomes strands (194.4 to 198.7) ; way.py: the light that runs along the threads in every bar (203 to 214) ; turning.py: web to cells ; clock.py: camera, and GLOW, the extra light from 197.4 to 203.2
   to try a new version without touching the film: ROUGH=some/folder python3 draw.py all 0/1 from to
   python3 draw.py test T … [w=960] [name=…]      single moments → scratch picture
   python3 draw.py small [w=240] [per=6]          the whole part very small → data/parts/P7/small_*.npz + strip in scratch
   python3 draw.py all K/N [from to]              frames of the film that are still missing, share K of N (through heavy.py 2.8 2; add the word again=1 to draw over frames that exist)"""
import os,sys,math,time,numpy as np,cv2
import clock as K,film
from clock import ss
import web12,real11,near
from web12 import Web
SCR='/tmp/claude-0/s/325160146313/scratchpad/P7/'
sv=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)).astype(np.float32)         # ss for arrays; a, b may be arrays too
lerp=lambda a,b,t:a+(b-a)*t
def bump(T,c,rise,fall):return math.exp(-((T-c)/(rise if T<c else fall))**2)
BARS=[(203.7779,.75),(205.7602,.70),(207.7444,.75),(209.7257,.8),(211.7083,.8)]          # bar lines of the song: on each of them light runs out from the knot. the second (STILL) begins weak, because 206.0 is still 12
STILL=205.7602
def TH(T):import math;return T+1.5*(1-ss(209.,217.,T))          # the clock of the change, see turning.th
class Part:
    def __init__(s,scale=.5):s.S=scale;s.w,s.h=round(1920*scale),round(804*scale);s._r=s._w=s._b=s._m=s._d=None
    # ------------------------------------------------ first: the real map, and how it becomes the web
    def melt(s):
        if s._m is None:import melt;s._m=melt.Melt(s.w_(),real11.Real(s.S),near.Near(s.S))
        return s._m
    def real(s,T):return s.melt().draw(T)
    def w_(s):
        if s._w is None:s._w=Web(s.S)
        return s._w
    # ------------------------------------------------ then: the calculated web
    def web(s,T):
        W=s.w_();D,f=K.D(T),K.f(T);W.warp=None;W.mids,W.midg,W.core=K.MIDS(T),K.MIDG(T),K.CORE(T);W.warm=ss(210.3,213.,T);gs=gh=gm=ms=mh=None;hal=1.;soft=(None,None)
        if TH(T)>207.9:c=s.change();W.warp=c.web_warp(T);gs,ms=c.grains(T);gh,mh=c.knots(T);gm=c.gasmap(T);hal=1-ss(211.5,216.3,TH(T));soft=c.soft(T)
        if K.GLOW(T)>0:gm=np.full((s.h,s.w),1+1.0*K.GLOW(T),np.float32)
        hz=ss(201.,205.5,T)*(1-ss(208.5,212.5,T))
        w=s.wave(T)
        if w is not None:gm=(1 if gm is None else gm)*(1+1.2*w)
        return (web12.toe(W.light(D,f,gm,gs,gh,ms,mh,soft))+W.halo(D,f,hal,4.5*K.GLOW(T))+(W.haze(D,f)*np.float32(hz) if hz>0 else 0))*W.dim()
    def wave(s,T):
        """light that runs from the knot along the threads, once in every bar: 0…1 for each pixel, None when there is none. s.way: how long the way from the knot is, along the threads, in seconds"""
        if not BARS[0][0]-.8<T<BARS[-1][0]+3.2:return None
        if s._d is None:import way;s._d=way.way(s.w_())
        y,x=np.mgrid[2:s.h:4,2:s.w:4].astype(np.float32)/s.S;W=s.w_()
        if W.warp is not None:x,y=x-cv2.resize(W.warp[...,0],(122*16,52*16))[y.astype(int).clip(0,831),x.astype(int)],y-cv2.resize(W.warp[...,1],(122*16,52*16))[y.astype(int).clip(0,831),x.astype(int)]
        import way;d=way.at(s._d,(x-960)/K.size12(T),(y-402)/K.size12(T));o=np.zeros_like(d)
        for b,am in BARS:
            if b==STILL:am=am*(.2+.8*sv(.15,.8,d))
            q=T-b-d;o=np.maximum(o,am*np.exp(-(q/np.where(q<0,.30,.55))**2))
        o*=1-.3*np.clip(d/1.6,0,1);return cv2.resize(o,(s.w,s.h),interpolation=cv2.INTER_LINEAR)
    # ------------------------------------------------ last: the cells
    def brain(s,T):return s.change().cells(T)
    def change(s):
        if s._b is None:
            import turning;s._b=turning.Turning(s.w_(),s.S)
        return s._b
    def frame(s,T,parts=False):
        """8-bit RGB"""
        I=np.zeros((s.h,s.w,3),np.float32);A=real11.LOOK;B=web12.LOOK;import brain13 as BR;m1=ss(195.,198.,T);L={k:lerp(A[k],B[k],m1) for k in A}
        sw=np.float32(1+.16*bump(T,198.05,.45,1.2)+.26*bump(T,199.95,1.3,2.4)+.36*K.GLOW(T))
        if T<198.7:R,J,N=s.real(T);I=I+J*sw+R
        else:
            if T<217.6:I=I+s.web(T)*sw
            if TH(T)>208.4:J,al=s.brain(T);I=I*al[...,None]+J;m=ss(210.,218.,TH(T));L={k:lerp(B[k],BR.LOOK[k],m) for k in B};L['exposure']+=.32*bump(TH(T),214.4,2.2,2.)          # the eye opens a little while the light of the web has gone and that of the cells is still coming
        if T<198.7:I=near.over(I,N)
        w=s.wave(T)
        if w is not None:I=I*(1+w[...,None]*np.array([1.5,1.2,1.1],np.float32))
        return film.look(I,**L,frame=int(round(T*24)))
if __name__=='__main__':
    a=sys.argv[1:];o=dict(q.split('=') for q in a if '=' in q);a=[q for q in a if '=' not in q];w=int(o.get('w',film.W))
    if a[0]=='missing':k,n=map(int,a[1].split('/'));J=[q for q in film.span('P7') if float(a[2])<film.at(q)<=float(a[3])];print(sum(not film.have('P7',q) for i,q in enumerate(J) if i*n//len(J)==k))
    if a[0]=='test':
        p=Part(w/1920)
        for q in a[1:]:
            t=time.time();c=time.process_time();T=float(q);I=p.frame(T);cv2.imwrite(f"{SCR}{o.get('name','t')}_{T:07.3f}.png",I[...,::-1]);print(T,'s',round(time.time()-t,2),'cpu',round(time.process_time()-c,2),'mean',I.mean().round(1),flush=True)
    if a[0]=='small':
        p=Part(w/1920);per=float(o.get('per',6));A,B=float(o.get('a',193.4)),float(o.get('b',220.3));F=[];TT=np.arange(math.ceil(A*per),B*per+1e-6)/per;t=time.time()
        for T in TT:F.append(p.frame(T))
        F=np.array(F);np.savez(SCR+o.get('name','small')+'.npz',F=F,T=TT);print(len(TT),'frames',round(time.time()-t),'s')
    if a[0]=='all':
        k,n=map(int,a[1].split('/'));A,B=(float(a[2]),float(a[3])) if len(a)>3 else (0,1e9);p=Part(w/1920);t=time.time();m=0;J=[q for q in film.span('P7') if A<film.at(q)<=B];J=[q for i,q in enumerate(J) if i*n//len(J)==k and ('again' in o or not film.have('P7',q))]
        for q in J:
            film.save('P7',q,p.frame(film.at(q)));m+=1
            if time.time()-t>540:print('time is up');break
        import resource;print('drawn',m,'of',len(J),'cpu per frame',round(time.process_time()/max(m,1),2),'GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
