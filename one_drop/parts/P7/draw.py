"""part 7 of the rough film: the river of galaxies → the cosmic web → nerve cells. 193.4 to 220.3 s.
   from nothing (each through heavy.py 3 2): prep.py web ; real11.py prep ; brain13.py prep 2 ; fixmid.py 2 ; then draw.py all 0/3, 1/3, 2/3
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
class Part:
    def __init__(s,scale=.5):s.S=scale;s.w,s.h=round(1920*scale),round(804*scale);s._r=s._w=s._b=None
    # ------------------------------------------------ first: the real map
    def real(s,T):
        if s._r is None:
            R=real11.Real(s.S);N=near.Near(s.S);l=R.t['Ac']@web12.LU;R.q=np.argsort(np.argsort(l)).astype(np.float32)/len(l);c=R.t['CP'];R.mid=(np.hypot(c[:,0],c[:,1])<6)&(np.abs(c[:,2])<70);s._r=(R,N,river())
        R,N,F=s._r;D,f=K.D(T),K.f(T);b=ss(195.0,198.3,T);kr=RK(T)/RK(TR)
        def seen(k,x,y):
            """melting: first what is far out and faint, last what is bright and near the middle"""
            r=np.minimum(np.hypot(x-960,(y-402)*1.3)/960,1.2)/1.2;q=R.q if k=='AP' else dict(BP=0.,SP=.0,CP=.3,GX=0.)[k];t=195.1+1.7*(1-np.nan_to_num(r))+.7*q;g=1-sv(t-.2,t+1.3,T)
            if k=='CP':g=np.where(R.mid,(1+.3*ss(195.0,196.6,T))*(1-ss(196.2,197.9,T)),g).astype(np.float32)
            return g
        R.bend=None if b<=0 else (lambda k,x,y:(lambda d,o:(x+d[...,0]*o,y+d[...,1]*o))(at(F,960+(np.nan_to_num(x)-960)/kr,402+(np.nan_to_num(y)-402)/kr),kr*b))          
        I=real11.toe(R.light(D,f,seen if T>194.75 else None))*R.dim();return I,N.light(D,f,None if T<195.4 else np.full(len(N.z),1-ss(195.4,197.6,T)))
    # ------------------------------------------------ then: the calculated web
    def web(s,T):
        if s._w is None:W=s._w=Web(s.S);W.rx=None
        W=s._w;D,f=K.D(T),K.f(T);W.warp=None;gs=gh=gm=ms=mh=None;hal=1.;t=W.t
        if T<199.2:                    # it lights up: faint and far out at first, then in all its threads at 197.8, from the knot outwards
            def lit(x,y,core=1.):r=np.minimum(np.hypot(x-960,(y-402)*1.2)/960,1.2).astype(np.float32);pre=np.maximum(.42*sv(196.4-1.6*r,198.-1.5*r,T),core*sv(195.2,197.3,T)*np.exp(-(r/.055)**2));return pre+(1-pre)*sv(197.22+.42*r,197.84+.6*r,T)
            P=t['P'];z=P[:,2]+D;gs=lit(960+P[:,0]/z*f,402-P[:,1]/z*f);P=t['hP'];z=P[:,2]+D;x,y=960+P[:,0]/z*f,402-P[:,1]/z*f;gh=np.where(np.hypot(x-960,y-402)<24,sv(195.4,198.0,T)**2,lit(x,y));gm=lit(W.x+960,W.y+402,.2);hal=ss(196.,198.,T)**2
        elif T>207.9:c=s.change();W.warp=c.web_warp(T);gs,ms=c.grains(T);gh,mh=c.knots(T);gm=c.gasmap(T);hal=1-ss(211.5,216.3,T)
        I=web12.toe(W.light(D,f,gm,gs,gh,ms,mh))+W.halo(D,f,hal);sw=1+.16*bump(T,198.05,.45,1.2)+.26*bump(T,199.95,1.3,2.4);return I*W.dim()*np.float32(sw)
    # ------------------------------------------------ last: the cells
    def brain(s,T):return s.change().cells(T)
    def change(s):
        if s._b is None:
            if s._w is None:s._w=Web(s.S)
            import turning;s._b=turning.Turning(s._w,s.S)
        return s._b
    def frame(s,T,parts=False):
        """8-bit RGB"""
        I=np.zeros((s.h,s.w,3),np.float32);A=real11.LOOK;B=web12.LOOK;import brain13 as BR;m1=ss(195.,198.,T);L={k:lerp(A[k],B[k],m1) for k in A}
        if T>194.85:
            if T<217.25:I=I+s.web(T)
            if T>208.4:J,al=s.brain(T);I=I*al[...,None]+J;m=ss(210.,218.,T);L={k:lerp(B[k],BR.LOOK[k],m) for k in B};L['exposure']+=.32*bump(T,214.4,2.2,2.)          # the eye opens a little while the light of the web has gone and that of the cells is still coming
        if T<199.:R,N=s.real(T);I=near.over(I+R,N)
        return film.look(I,**L,frame=int(round(T*24)))
# ---------------------------------------------------------------- the river of still 11 bends into two threads of the web
TR=197.8
RK=lambda T:K.f(T)/K.F11*(.73*223)/(.73*223+K.D(T)-223)          # how large the river (at .73 of the way home) is, compared with still 11
def river():
    from river_line import RIVER;from scipy.interpolate import RBFInterpolator;from scipy.spatial import cKDTree
    a=960+(RIVER[:,0]-960)*RK(TR),402+(RIVER[:,1]-402)*RK(TR);a=np.stack(a,1);e=K.size12(TR)/K.size12(197.5);m=lambda x,y:(960+(x-960)*e,402+(y-402)*e)
    # the same points on the web as it stands at that moment: thread to the lower left, the knot, thread to the upper right
    b=np.array([m(*q) for q in[(470,628),(520,645),(610,655),(729,664),(790,590),(845,515),(905,455),(975,385),(1020,345),(1085,300),(1130,262),(1180,220),(1236,186),(1290,165),(1370,146),(1410,135),(1500,105),(1560,90)]]);far_=np.array([(x,y) for x in(-300,240,960,1680,2220) for y in(-420,1240)]+[(-300,402),(2220,402)],float)
    Y,X=np.mgrid[-26:78,-20:142]*16.;Q=np.stack([X.ravel(),Y.ravel()],1);d=cKDTree(a).query(Q)[0];g=RBFInterpolator(np.concatenate([a,far_]),np.concatenate([b-a,far_*0]),kernel='thin_plate_spline',smoothing=400)(Q);g=(g*np.exp(-(np.maximum(d-30,0)/190)**2)[:,None]);r=np.hypot(Q[:,0]-960,Q[:,1]-402);g=g*(sv(0,230,r)*.85)[:,None];g=cv2.GaussianBlur(g.reshape(X.shape+(2,)).astype(np.float32),(0,0),2.2)          # the cluster in the middle stays where it is
    a,b=np.gradient(g[...,0],16),np.gradient(g[...,1],16);print('river: least stretch',round(float(((1+a[1])*(1+b[0])-a[0]*b[1]).min()),2),'(must stay above 0, or galaxies pile up in a line)');return g
def at(F,x,y):
    u=((np.asarray(x)+320)/16).astype(np.float32);v=((np.asarray(y)+416)/16).astype(np.float32);s=u.shape;u,v=u.reshape(-1,1),v.reshape(-1,1);m=32000;return np.concatenate([cv2.remap(F,u[i:i+m],v[i:i+m],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0] for i in range(0,len(u),m)]).reshape(s+(2,))
if __name__=='__main__':
    a=sys.argv[1:];o=dict(q.split('=') for q in a if '=' in q);a=[q for q in a if '=' not in q];w=int(o.get('w',960))
    if a[0]=='test':
        p=Part(w/1920)
        for q in a[1:]:
            t=time.time();c=time.process_time();T=float(q);I=p.frame(T);cv2.imwrite(f"{SCR}{o.get('name','t')}_{T:07.3f}.png",I[...,::-1]);print(T,'s',round(time.time()-t,2),'cpu',round(time.process_time()-c,2),'mean',I.mean().round(1),flush=True)
    if a[0]=='small':
        p=Part(w/1920);per=float(o.get('per',6));A,B=float(o.get('a',193.4)),float(o.get('b',220.3));F=[];TT=np.arange(math.ceil(A*per),B*per+1e-6)/per;t=time.time()
        for T in TT:F.append(p.frame(T))
        F=np.array(F);np.savez(SCR+o.get('name','small')+'.npz',F=F,T=TT);print(len(TT),'frames',round(time.time()-t),'s')
    if a[0]=='all':
        k,n=map(int,a[1].split('/'));A,B=(float(a[2]),float(a[3])) if len(a)>3 else (0,1e9);p=Part(w/1920);t=time.time();m=0;J=[q for q in film.span('P7') if A<=film.at(q)<=B];J=[q for i,q in enumerate(J) if i*n//len(J)==k and ('again' in o or not film.have('P7',q))]
        for q in J:
            film.save('P7',q,p.frame(film.at(q)));m+=1
            if time.time()-t>540:print('time is up');break
        import resource;print('drawn',m,'of',len(J),'cpu per frame',round(time.process_time()/max(m,1),2),'GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
