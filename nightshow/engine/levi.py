"""his whale, alive, as a skin that can be painted: body, two long fins, tail.  poses come from the engine's own swim()"""
import sys,os,math,numpy as np
W_=os.path.dirname(os.path.abspath(__file__))+'/whale/';sys.path.insert(0,W_)
import importlib.util as iu
_s=iu.spec_from_file_location('whale',W_+'whale.py');_m=iu.module_from_spec(_s);sys.modules['whale']=_m;_s.loader.exec_module(_m)      # the skeleton (this file has the same name)
import whale_alive as WA
_src=open(W_+'whale_motion.py').read();_src=_src[:_src.index('# ═════ the moving whale')];_g={'__name__':'motion'};exec(compile(_src,'motion','exec'),_g);swim=_g['swim'];Path=_g['Path'];TAU=math.tau
class Skin:
    """pose -> vertices (pos nrm | along, round, kind | 0 mat ao) and triangles; x forward y left z up, metres, 17 m long"""
    def __init__(s,n=230,m=132,wn=70,wm=40,fm=44):
        s.sv=np.unique(np.r_[np.linspace(WA.OUT[0,0],13.80,n),np.linspace(6.3,8.2,20)]);n=len(s.sv);s.th=np.linspace(-math.pi,math.pi,m+1)[:-1];s.m,s.n,s.wm,s.wn,s.fm=m,n,wm,wn,fm;I=[];o=0
        def grid(a,b,o,wrap):
            i,j=np.meshgrid(np.arange(a if wrap else a-1),np.arange(b-1),indexing='ij');p=o+i*b+j;q=o+((i+1)%a)*b+j;return np.stack([p,q,p+1,q,q+1,p+1],-1).reshape(-1,3)
        I.append(grid(m,n,o,True));o+=m*n
        for _ in(0,1):I.append(grid(wm,wn,o,True));o+=wm*wn
        for _ in range(4):I.append(grid(fm,90,o,False));o+=fm*90
        s.I=np.concatenate(I).astype(np.uint32).ravel();s.nv=o
    def __call__(s,P):
        O,J=WA.place(P);c=P.get('curve') or WA.Curve(P['spine'],roll=P.get('roll',0.));s.J=J;s.c=c;Q,Rm=WA.frames(J,c,s.sv);th=np.repeat(s.th[:,None],s.n,1);X=WA.skin(Q,Rm,s.sv,th,P['gape'],P.get('breath',0.));d=np.roll(X,-1,0)-np.roll(X,1,0);N=-WA.unit(np.cross(np.gradient(X,s.sv,axis=1),d));cen=X.mean(0,keepdims=True)
        if ((X-cen)*N).sum()<0:N=-N
        V=[np.concatenate([X,N,np.repeat(s.sv[None,:,None],s.m,0),th[...,None],np.zeros((s.m,s.n,1))],2).reshape(-1,9)]
        for cv,sg in J['arm']:
            Y,C_,k=WA.wing(cv,sg,J,n=s.wn,m=s.wm);M=WA.normals(Y);cc=Y.mean(0,keepdims=True);M=M*np.sign(((Y-cc)*M).sum(2,keepdims=True)+1e-9);V.append(np.concatenate([Y,M,np.repeat((k*5)[None,:,None],s.wm,0),np.repeat(np.linspace(0,1,s.wm)[:,None,None],s.wn,1),np.ones((s.wm,s.wn,1))],2).reshape(-1,9))
        F=WA.flukes(c,P.get('flex',.35),P.get('lift',.10),P.get('pitch',0.),m=s.fm);q=s.fm;pz=c.at(13.22)[1][:,2]
        for i in range(4):Y=F[i*q:(i+1)*q];M=WA.unit(np.cross(np.gradient(Y,axis=1),np.gradient(Y,axis=0)));M=M*np.sign((M@pz).mean())*(1 if i%2==0 else -1);V.append(np.concatenate([Y,M,np.repeat(np.linspace(0,3,90)[None,:,None],q,0),np.repeat(np.linspace(0,1,q)[:,None,None],90,1),np.full((q,90,1),2.)],2).reshape(-1,9))
        V=np.concatenate(V);s.S=WA.strings(J);s.heart=J['v'][WA.NC+4];s.gripes=X;return V
