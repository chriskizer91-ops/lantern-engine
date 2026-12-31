"""the change from web to cells: when every grain, knot, thread and branch does its share. see change.py for which belongs to which"""
import math,time,os,numpy as np,cv2
import clock as K,change as C
from clock import ss
from brain13 import Brain
from numba import njit,prange
sv=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)).astype(np.float32)
@njit(cache=True,parallel=True)
def _when(T,t0,dg,tk,dk,k0,lag,k,g):
    """light g and thickness k of every patch at the second T"""
    for i in prange(len(t0)):
        a=(T-t0[i])/dg[i];a=min(max(a,0.),1.);g[i]=a*a*(3-2*a);b=(T-tk[i])/dk[i];b=min(max(b,0.),1.);k[i]=k0[i]+(1-k0[i])*b*b*(3-2*b)
def th(T):
    """the clock of the change itself: one and a half seconds ahead of the film while it begins, together with it again from 217 s on"""
    return T+1.5*(1-ss(209.,217.,T))
class Turning:
    def __init__(s,web,scale):
        s.W=web;s.S=scale;B=s.B=Brain(scale);t=B.t;n=B.n;g=t['grp'];S=t['s'];bd=t['bead']/255.;r=np.random.default_rng(3)
        # ---- when each branch lights up (t0, over dg seconds) and swells (tk, over dk), and how thin it starts (k0)
        P=t['P'];R_=t['R'].astype(np.float32);q=(P-t['AIM'].astype(np.float32))@R_[:2].T;rad=np.hypot(q[:,0]-.5,q[:,1]);v=np.zeros(n,np.float32)
        for w,am in((2.1,.5),(3.4,.6),(7.,.5)):
            for _ in range(3):u=r.normal(size=3);u*=2*np.pi/w/np.linalg.norm(u);v+=np.float32(am)*np.sin(P@u.astype(np.float32)+np.float32(r.uniform(0,6.28)))
        v=np.clip(.5+.30*v,0,1)          # lumps along every branch: they light up first, like grains on a thread, and grow together afterwards
        late=1-v
        t0=np.select([g==0,g==1,g==2,g==3,g==4,g==5,g==6,g==7],[209.0+rad/28.+2.6*late+.012*np.maximum(S-60,0),210.6+rad/35.+2.*late,210.8+rad/35.+2.*late,213.6+S,np.full(n,215.2),np.where(bd>.02,211.2+2.6*S,213.8+S),np.where(S>1.5,215.2,np.where(bd>.02,211.4+2.4*np.minimum(S,1),213.8)),208.8+3.8*S+1.5*late*(1-bd)+.8*bd]).astype(np.float32);t0=np.minimum(t0,np.where(g==4,215.2,214.8)).astype(np.float32)
        dg=np.select([g==0,g==4,(g==6)&(S>1.5),g==7],[3.8,3.5,3.5,2.8],3.2).astype(np.float32);k0=np.select([g==4,(g==6)&(S>1.5),g==7,g>=5],[1.,1.,1-.45*bd,.14],.10+.06*v).astype(np.float32);tk=(t0-1.4*late*(g<3)+np.where(g==0,2.4,1.6)).astype(np.float32);dk=np.minimum(218.7-tk,6.2).astype(np.float32);dk*=np.where(g==0,1-.3*np.clip(1-rad/16,0,1),1).astype(np.float32)
# cell bodies start nearly as large as they will be, but dim, so that nothing grows while we back away; the far blurred branches begin before the last grains on the right are gone
        fat=np.linalg.norm(t['o'].astype(np.float32),axis=1);b1=(sv(3.5,7.,fat)*((g==1)|(g==2))).astype(np.float32);b2=(bd*(((g==5)|(g==6))&(S<=1.5))).astype(np.float32);t0+=(214.0-t0)*b1+(214.0+.7*np.minimum(S,1.5)-t0)*b2;dg+=(4.6-dg)*b1;dg+=(np.minimum(5.2,218.6-t0)-dg)*b2;k0+=(.86-k0)*np.maximum(b1,b2);k=g==4;t0[k]=213.9;dg[k]=4.7;s.solid=np.where(np.maximum(b1,b2)>.02)[0];s.solidity=np.maximum(b1,b2)[s.solid]
        s.when=(t0,dg,tk,dk,k0);s.crowd=(g==7);s.k=np.empty(n,np.float32);s.g=np.empty(n,np.float32);s.gh=np.ones(n,np.float32);s.beads=np.where((g==7)&(bd>.3))[0];s.beadn=(bd[s.beads]*(1-sv(.22,.42,fat[s.beads]))).astype(np.float32);s.coral=np.where((g==7)&(fat>.6))[0];s.coraln=sv(.6,1.3,fat[s.coral]);s.signals()
        s.match()
    # ------------------------------------------------ the web's side
    def match(s):
        """at 211.4 s: every grain near a fibre slides onto it, every gold knot goes to a bead or a cell body"""
        T=C.TM;W,B=s.W,s.B;D,f=K.D(T),K.f(T);t=B.t;I,_=B.light(K.Lb(T),k=np.where(t['grp']==7,1,.3).astype(np.float32),g=(~np.isin(t['grp'],(4,))&~((t['grp']==6)&(t['s']>1.5))).astype(np.float32),open_=0.,signals=0.);l=cv2.resize(I.max(-1),(1920,804),interpolation=cv2.INTER_LINEAR);l=cv2.GaussianBlur(l,(0,0),1.2);m=cv2.GaussianBlur(l,(0,0),14);on=(l>1.35*m)&(l>.012);nc,lab,st,_=cv2.connectedComponentsWithStats(on.astype(np.uint8),connectivity=8);on=np.isin(lab,np.where((np.maximum(st[:,2],st[:,3])>42))[0])&(lab>0);s.target=l;s.on=on
        from scipy.ndimage import distance_transform_edt as edt
        d,(iy,ix)=edt(~on,return_indices=True);r=np.random.default_rng(8);yy,xx=np.mgrid[:804,:1920];V=(np.stack([ix-xx,iy-yy],-1)*np.exp(-(d/62.)**4)[...,None]).astype(np.float32);V=cv2.GaussianBlur(V,(0,0),4.)          # the way to the nearest fibre, evened out so that no grain lines up with another
        def go(P):z=P[:,2]+D;x,y=960+P[:,0]/z*f,402-P[:,1]/z*f;e=C.look_up(C.FW,x,y);return x+e[:,0],y+e[:,1]
        x,y=go(W.t['P']);i,j=np.clip(x,0,1919).astype(int),np.clip(y,0,803).astype(int);q=d[j,i];v=V[j,i]*.92+r.normal(0,1.5,(len(x),2));k=1.-((x<0)|(x>1919)|(y<0)|(y>803));s.gm=(v*k[:,None]).astype(np.float32);n=len(x);s.ga=(208.6+3.4*r.random(n)).astype(np.float32)          # starts to slide
        L=W.t['L'];right=sv(1180,1700,x);u=r.random(n)**.85;s.go=(210.9+2.7*u+(.3+1.9*u+.9)*right).astype(np.float32);s.go+=np.where((q<14)&(l[j,i]>.05),.5,-1.7*sv(34.,70.,q)*(1-right)).astype(np.float32);s.go=np.minimum(s.go,213.7+1.7*right).astype(np.float32);s.right=right          # goes out
        # knots → beads: single places of gold light in the target
        t=B.t;b=(t['grp']==7)&(t['bead']>150)&(t['emi']>np.quantile(t['emi'][t['grp']==7],.6));P=t['P'][b];R_=t['R'].astype(float);q=(P-(t['AIM']-R_[2]*K.Lb(T)))@R_.T;kz=t['f']/q[:,2];X,Y=960+q[:,0]*kz,402-q[:,1]*kz;ok=(np.abs(q[:,2]-K.Lb(T))<45)&(X>0)&(X<1919)&(Y>0)&(Y<803);H=np.zeros((201,480),np.float32);np.add.at(H,((Y[ok]/4).astype(int),(X[ok]/4).astype(int)),1);H=cv2.GaussianBlur(H,(0,0),1.6);pk=(H==cv2.dilate(H,np.ones((7,7))))&(H>np.percentile(H[H>0],55));yy,xx=np.nonzero(pk);bead=np.stack([xx*4+2.,yy*4+2.],1);h=H[pk]
        so=t['SO'];q=(so[:,:3]-(t['AIM']-R_[2]*K.Lb(T)))@R_.T;kz=t['f']/q[:,2];sx=np.stack([960+q[:,0]*kz,402-q[:,1]*kz],1);ok=(so[:,3]>0)&(sx[:,0]>0)&(sx[:,0]<1919)&(sx[:,1]>0)&(sx[:,1]<803);s.body=sx[ok];E=np.concatenate([sx[ok],bead]);val=np.r_[np.full(ok.sum(),3.),h/h.max()]
        P=W.t['hP'];x,y=go(P);z=1+P[:,2]/D;w=C.fog(z,.08,.088)*W.t['hw'];from scipy.optimize import linear_sum_assignment as pair;c=np.where((w>np.quantile(w,.90))&(x>0)&(x<1919)&(y>0)&(y<803)&~W.t['hmid'])[0];c=c[np.argsort(-w[c])][:1400]
        dd=np.hypot(x[c][:,None]-E[None,:,0],y[c][:,None]-E[None,:,1]);cost=np.minimum(dd,150)/150+.25*np.abs((np.log(w[c])-np.log(w[c]).mean())[:,None]/3-(val-val.mean())[None])*.4;a,b_=pair(cost);good=dd[a,b_]<110;a,b_=c[a[good]],b_[good];n=len(x);s.hm=np.zeros((n,2),np.float32);s.hm[a]=np.stack([E[b_,0]-x[a],E[b_,1]-y[a]],1);print('beads',len(E),'cell bodies',ok.sum(),'knots that become one',len(a),'way',np.median(dd[dd.argmin(0),np.arange(len(E))]).round(1),'px',flush=True)
        i,j=np.clip(x,0,1919).astype(int),np.clip(y,0,803).astype(int);u=np.setdiff1d(np.arange(n),a);s.hm[u]=V[j,i][u];s.ha=(208.4+2.2*r.random(n)).astype(np.float32);s.hright=sv(1180,1700,x);s.ho=(211.3+2.4*r.random(n)+1.6*s.hright).astype(np.float32);s.ho[u]-=1.5*sv(34.,70.,d[j,i][u])*(1-s.hright[u]);s.ho[a]+=.5;s.ho=np.minimum(s.ho,214.+1.3*s.hright);s.hmid=W.t['hmid']
        r=np.random.default_rng(5);no=np.zeros((21,50),np.float32);no[:]=r.random((21,50));no=cv2.GaussianBlur(no,(0,0),1.6);no=(no-no.min())/(no.max()-no.min());no=cv2.resize(no,(s.W.w,s.W.h),interpolation=cv2.INTER_CUBIC);s.gt=(210.0+3.2*no+.4*sv(230,740,s.W.x)).astype(np.float32)
    def web_warp(s,T):return C.grid(C.FW,T,C.turn(th(T)))
    def grains(s,T):q=th(T);return (1-sv(s.go,s.go+1.4,q))*(1+1.2*s.right*ss(212.6,216.,T)),s.gm*(sv(s.ga,s.ga+3.2,q)*np.float32(C.E(T)))[:,None]
    def knots(s,T):q=th(T);return np.where(s.hmid,1-ss(212.2,216.5,q),1-sv(s.ho,s.ho+1.8,q)).astype(np.float32),s.hm*(sv(s.ha,s.ha+3.6,q)*np.float32(C.E(T)))[:,None]
    def soft(s,T):
        """on the right the lens opens first: grains and knots grow soft there (pixels of the 1920 frame) and hand over to the blurred branches"""
        q=ss(212.4,216.8,T);return (None,None) if q<=0 else (8.*q*s.right,9.*q*s.hright)
    def gasmap(s,T):return 1-sv(s.gt,s.gt+3.4,th(T))
    # ------------------------------------------------ the cells' side
    @staticmethod
    def way(S0,n):
        """the road through node n: to the root one way, along the longest branch the other (the same as parts/P8/brain.py, so that its signals and ours are one). → points, length along, where n is"""
        par=S0[:,4].astype(int);N=len(par);el=np.where(par>=0,np.linalg.norm(S0[:,:3]-S0[np.maximum(par,0),:3],axis=1),0.);deep=np.zeros(N);best=np.full(N,-1);order=[];kids=[[] for _ in range(N)]
        for i,p in enumerate(par):
            if p>=0:kids[p].append(i)
        st=[i for i in range(N) if par[i]<0]
        while st:i=st.pop();order.append(i);st+=kids[i]
        for i in order[::-1]:
            p=par[i]
            if p>=0 and deep[i]+el[i]>deep[p]:deep[p]=deep[i]+el[i];best[p]=i
        up=[n];dn=[];i=best[n]
        while par[up[-1]]>=0:up.append(par[up[-1]])
        while i>=0:dn.append(i);i=best[i]
        p=S0[(up[::-1]+dn),:3].astype(float);l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]);return p,l,float(l[len(up)-1])
    def signals(s):
        """the first signals: each runs along its fibre and is, at 219.8 s, exactly where still 13 shows it. pace and direction as in P8, which carries them on"""
        t=s.B.t;s.run=[];from scipy.spatial import cKDTree
        for n,(b,i,sg,amp) in enumerate(t['PU']):
            p,l,x0=s.way(t[f'swc{int(b)}'],int(i));v=(1 if n%3 else -1)*13.*(.8+.1*n%.5);m=(l>x0-48)&(l<x0+48);q=p[m];lo,hi=q.min(0)-2.5*sg,q.max(0)+2.5*sg;P=t['P'];k=np.where(((P>lo)&(P<hi)).all(1)&(t['grp']<3))[0];d=cKDTree(q).query(P[k])[0];s.run.append((p,l,x0,v,sg,amp,k[d<2.6*sg+1.]))
    def cells(s,T):
        if T>=218.75:k=g=None
        else:_when(th(T),*s.when,0.,s.k,s.g);k,g=s.k,s.g;g[s.crowd]*=np.float32(1+1.3*(1-ss(214.2,218.6,th(T))))          # while nothing else shines yet, the violet threads carry the light of the web's gas
        if g is not None:g[s.beads]*=1+s.beadn*np.float32(1.9*ss(211.2,213.6,th(T))*(1-ss(215.6,218.7,th(T))))
        if g is not None:g[s.coral]*=1-s.coraln*np.float32(.7*(1-ss(214.5,217.5,th(T))))          # the few great swellings stay back until the lens opens: sharp and alone they look like coral
        # the swellings on them take over from the grains of gold that go out
        on=ss(217.0,218.2,T)
        s.gh[:]=1;s.B.gh=None if g is None else s.gh
        def extra(P,e,h):
            if g is not None:          # a dim cell body lets the light behind it through, or it would stand there as a dark stone
                q=np.minimum(g[s.solid],1);s.gh[s.solid]=1-s.solidity*(1-q*q);e[s.solid]*=1+s.solidity*(q*(.4+.6*q)-1)
            if on<=0:return
            for p,l,x0,v,sg,amp,k_ in s.run:
                x=x0+v*(T-219.8)
                if not 0<=x<=l[-1]:continue
                c=np.array([np.interp(x,l,p[:,q]) for q in range(3)]);w=amp*on*np.exp(-((P[k_]-c)**2).sum(1)/sg**2);e[k_]*=(1+4*w).astype(np.float32);h[k_]=np.minimum(h[k_]+.45*255*w,255).astype(np.uint8)
        return s.B.light(K.Lb(T),k,g,open_=ss(213.6,218.7,T),signals=ss(217.0,218.8,T),warp=C.grid(C.FB,T,1-C.turn(th(T))),extra=extra,shine=ss(211.5,218.,th(T)))
