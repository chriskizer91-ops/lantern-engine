"""the two big things his friend can do in "8-bit Evasion".
   Tower: three mossy blocks of ground, a metre each, one on top of the other, that push up out of the wood and carry him.   t=Tower(ground,x,z,yaw); v,f=t.pose(high,...); t.top(high) is where he stands
   Chasm: the ground opens as wide as the clearing and there is no bottom.   c=Chasm(ground,x,z,yaw,half,deep); v,f=c.mesh; c.hole goes into friend=dict(cut=[c.hole]) or pit.holes([c.hole])"""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../engine']
import numpy as np,pit
from friend import DICE,NEEDLE,EARTH,MOSSY,grid
from things8 import join
from terror import _ball
A=np.array
def _norm(P,F):
    N=np.zeros_like(P);fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for a in range(3):np.add.at(N,F[:,a],fn)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def _sheet(n,m,off=0):i=(np.arange(m-1)[:,None]*n+np.arange(n-1)[None]).ravel()+off;return np.concatenate([np.stack([i,i+n,i+1],1),np.stack([i+1,i+n,i+n+1],1)])
class Tower:
    def __init__(s,ground,x,z,yaw=.2,size=1.0,seed=4,soil=100,moss=104):
        s.c=A([x,ground(x,z),z]);s.yaw=yaw;s.size=size;s.n=[pit._noise(seed+k) for k in range(5)];r=np.random.default_rng(seed);s.turn=[0.,.16,-.10];s.off=A([[0,0,0],[.05,0,-.04],[-.04,0,.03]]);s.wide=[1.,1.06,1.12];s.tall=[1.0,1.04,1.10];s.block=[s._block(k,r,soil,moss) for k in range(3)]
    def _block(s,k,r,soil,moss):
        """a cube of ground: earth sides with stones and roots, a thick cushion of moss and needles on top that hangs over the edge"""
        hw=s.size*.5*s.wide[k];H=s.size*s.tall[k];n=s.n;V,F,b=[],[],0
        def add(o,f):
            nonlocal b;V.append(o.astype(np.float32));F.append(np.asarray(f)+b);b+=len(o)
        m=46;q=np.linspace(-1,1,m);w=np.linspace(0,1,m)
        for sd in range(4):
            a=sd*np.pi/2;nr=A([math.sin(a),0,math.cos(a)]);tn=A([math.cos(a),0,-math.sin(a)]);W,U=np.meshgrid(w,q,indexing='ij');e=np.minimum(1,(1-np.abs(U))*9)*np.minimum(1,(1-W)*9);wob=(n[0]((U+sd*2.7+k*5)*3,W*6)-.5)*.10+(n[1]((U+sd*3.3+k*7)*9,W*17)-.5)*.035+(n[2]((U+sd)*30,W*50)-.5)*.010;rd=.055*(1-e)**2;P=nr*(hw+wob*e-rd)[...,None]+tn*(U*(hw-rd*.7))[...,None]-A([0,1,0])*(W*H)[...,None];P=P.reshape(-1,3);f=_sheet(m,m);N=_norm(P,f);N*=np.sign((N@nr).mean());band=n[3]((U+sd*3)*1.2+k*3,W*6+k).ravel()[:,None];gr=n[4](U*26+sd*30,W*28+k*9).ravel()[:,None];hum=np.clip(1-W.ravel()*H/.22,0,1)[:,None];col=A([.62,.41,.26])*(.6+.6*band)*(.75+.5*gr);col=col*(1-hum)+A([.26,.18,.12])*hum;o=np.zeros((len(P),12));o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=col;o[:,9]=(U.ravel()+sd*2)*hw/.8;o[:,10]=W.ravel()*H/.8;o[:,11]=soil;add(o,f)
            for _ in range(9):
                u,v,rr=r.uniform(-.85,.85),r.uniform(.2,.95),r.uniform(.02,.075);p=nr*(hw-.62*rr)+tn*u*hw-A([0,1,0])*v*H;g,h=_ball(p,rr,A([.115,.100,.082])*r.uniform(.6,1.4),.80,0,10);g=np.array(g);j=r.normal(size=3);g[:,:3]=p+(g[:,:3]-p)*(1+.16*np.sin((g[:,:3]-p)@(j/rr*1.4)))[:,None];add(g,h)
            for _ in range(13):
                u=r.uniform(-.92,.92);L=r.uniform(.15,.75);rad=r.uniform(.003,.011);t=np.linspace(0,1,12);line=nr*(hw+.02+.10*np.sin(t*2.4)*L)[:,None]+tn*(u*hw+.06*np.sin(t*5+u*9)*t)[:,None]-A([0,1,0])*(.03+t*L)[:,None];tg=np.gradient(line,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);e1=np.cross(tg,A([.3,.1,.9]));e1/=np.linalg.norm(e1,axis=1,keepdims=True);e2=np.cross(tg,e1);an=np.arange(6)/6*2*np.pi;nn=np.cos(an)[None,:,None]*e1[:,None]+np.sin(an)[None,:,None]*e2[:,None];o=np.zeros((72,12));o[:,:3]=(line[:,None]+nn*(rad*(1-.9*t))[:,None,None]).reshape(-1,3);o[:,3:6]=nn.reshape(-1,3);o[:,6:9]=A([.40,.26,.16])*r.uniform(.6,1.2);o[:,9]=.75;i=(np.arange(11)[:,None]*6+np.arange(6)[None]).ravel();i2=(np.arange(11)[:,None]*6+(np.arange(6)[None]+1)%6).ravel();add(o,np.concatenate([np.stack([i,i2,i+6],1),np.stack([i2,i2+6,i+6],1)]))
        m=70;q=np.linspace(-1.16,1.16,m);X,Z=np.meshgrid(q,q,indexing='ij');ax,az=np.clip(X,-1,1),np.clip(Z,-1,1);ov=np.maximum(np.maximum(np.abs(X),np.abs(Z))-1,0)/.16;fr=.10+.22*n[1](X*4+k*3,Z*4+9);y=(n[0](X*2.4+k*4+3,Z*2.4)-.35)*.09+(n[2](X*14,Z*14+k)-.5)*.022;y=np.where(ov>0,y*(1-ov)-ov*fr,y+.012);out=np.where(ov>0,.026+.020*np.sin(np.minimum(ov*2,1)*np.pi),0);d=np.stack([np.sign(X)*(np.abs(X)>=1),0*X,np.sign(Z)*(np.abs(Z)>=1)],-1);P=np.stack([ax*hw,y,az*hw],-1)+d*out[...,None];P=P.reshape(-1,3);f=_sheet(m,m)[:,::-1];N=_norm(P,f);N*=np.sign(N[:,1].mean());g=n[3](X*3+5,Z*3+k).ravel()[:,None];g2=n[4](X*20,Z*20).ravel()[:,None];col=(A([.055,.100,.014])*(g>.42)+A([.10,.062,.024])*(g<=.42))*(.6+.9*g2);o=np.zeros((len(P),12));o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=col;o[:,9]=.85;add(o,f)
        # tufts of moss, needles and a few blades of grass, so that it looks grown
        cnt=5200;x=r.uniform(-1.12,1.12,(cnt,2));cx=np.clip(x,-1,1);ovr=np.maximum(np.abs(x).max(1)-1,0)/.12;by=(n[0](x[:,0]*2.4+k*4+3,x[:,1]*2.4)-.35)*.09+.012;by=np.where(ovr>0,by*(1-ovr)-ovr*(.10+.22*n[1](x[:,0]*4+k*3,x[:,1]*4+9)),by);B=np.stack([cx[:,0]*hw,by,cx[:,1]*hw],1)+np.stack([np.sign(x[:,0])*(np.abs(x[:,0])>1),0*by,np.sign(x[:,1])*(np.abs(x[:,1])>1)],1)*.035;dr=r.normal(size=(cnt,3))*.55+A([0,1.,0]);out=(np.abs(x)>1).any(1);dr[out]=r.normal(size=(out.sum(),3))*.35+np.stack([np.sign(x[out,0])*(np.abs(x[out,0])>1)*.6,-.8+0*x[out,0],np.sign(x[out,1])*(np.abs(x[out,1])>1)*.6],1);dr/=np.linalg.norm(dr,axis=1,keepdims=True);L=r.uniform(.018,.050,cnt)*(1+2.2*(r.random(cnt)>.965));sdv=np.cross(dr,r.normal(size=(cnt,3)));sdv/=np.linalg.norm(sdv,axis=1,keepdims=True);wd=r.uniform(.0016,.0040,cnt)[:,None];gg=n[3](x[:,0]*3+5,x[:,1]*3+k)[:,None];nm=np.cross(sdv,dr);nm*=np.sign(nm[:,1:2]+1e-9);T=np.stack([B-sdv*wd,B+sdv*wd,B+dr*L[:,None]],1).reshape(-1,3);o=np.zeros((cnt*3,12));o[:,:3]=T;o[:,3:6]=np.repeat(nm*.5+A([0,.5,0]),3,0);o[:,3:6]/=np.linalg.norm(o[:,3:6],axis=1,keepdims=True)+1e-9;o[:,6:9]=np.repeat(np.where(gg>.42,A([.10,.21,.022]),A([.21,.105,.035]))*r.uniform(.5,1.5,(cnt,1)),3,0);o[:,9]=.6;o[:,11]=1;add(o,np.arange(cnt*3).reshape(-1,3))
        return np.concatenate(V),np.concatenate(F).astype(np.uint32)
    def frames(s,high,wag=0.):
        """for each block: the middle of its top, and which way it is turned"""
        o=[];y=high
        for k in range(3):
            a=s.yaw+s.turn[k]+wag*(3-k)*.02;o.append((s.c+A([math.sin(wag*2)*.012*(3-k),y,0])+s.off[k],a));y-=s.size*s.tall[k]
        return o
    def top(s,high,wag=0.):return s.frames(high,wag)[0][0]+A([0,.035,0])
    def pose(s,high,wag=0.,only=None,moves=None):
        """high: how far the top stands above the ground (0 … about 3.1). moves: [(offset, turn 3x3)] for each block, when it falls to bits"""
        L=[]
        for k,(c,a) in enumerate(s.frames(high,wag)):
            if c[1]<s.c[1]-.05 and moves is None:continue
            if only is not None and k not in only:continue
            R=A([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
            if moves is not None:c=c+A(moves[k][0]);R=A(moves[k][1])@R
            v,f=s.block[k];o=v.copy();o[:,:3]=v[:,:3]@R.T+c;o[:,3:6]=v[:,3:6]@R.T;L.append((o,f))
        return join(L)
    def cubes(s,high,u=.125,fly=0.,t=0.,ground=0.,wag=0.,keep=1.,seed=0):
        """the same tower in cubes. fly 0: they stand in place; fly>0: how many of them have let go, t: seconds since then (they tumble down onto height `ground` above its foot)"""
        o=[]
        for k,(c,a) in enumerate(s.frames(high,wag)):
            H=s.size*s.tall[k];hw=s.size*.5*s.wide[k];n=int(round(2*hw/u));m=int(round(H/u));X=A([math.cos(a),0,-math.sin(a)]);Z=A([math.sin(a),0,math.cos(a)]);i,j,l=np.meshgrid(np.arange(n),np.arange(m),np.arange(n),indexing='ij');sh=(i==0)|(i==n-1)|(l==0)|(l==n-1)|(j==0);i,j,l=i[sh],j[sh],l[sh];q=DICE[(i*41+j*1693+l*7+k*977+seed)%4096];P=c+X[None]*((i+.5)*u-hw)[:,None]+Z[None]*((l+.5)*u-hw)[:,None]-A([0,1,0])*((j+.5)*u)[:,None];C=np.where((j==0)[:,None],np.where((q[:,2]<.6)[:,None],MOSSY,NEEDLE),EARTH)*(.6+1.0*q[:,1:2]);g=q[:,3]<fly;P=P.copy();r=np.where(g,1.,0.)
            if fly>0:
                tt=np.maximum(t-q[:,4]*.35,0)*r;d=P-s.c;d[:,1]=0;d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;P+=d*(tt*(.4+1.1*q[:,5]))[:,None];P[:,1]=np.maximum(P[:,1]+tt*(.3+.9*q[:,0])-4.9*tt*tt,np.where(r>0,s.c[1]+ground+u*.4,-9))
            z=P[:,1]>s.c[1]-u if fly<=0 else np.ones(len(P),bool);o.append(grid(P[z],X,A([0,1.,0]),Z,u*keep,C[z]))
        return np.concatenate(o)
class Chasm:
    def __init__(s,ground,x,z,yaw=0.,half=1.7,deep=16.,seed=9,soil=100):
        up=A([0,1.,0]);h=pit.frame(A([x,ground(x,z),z]),yaw,half,deep,up);h['top']=.6;h['cubetop']=.8;s.hole=h;s.h=h;s.half=half;n=[pit._noise(seed+k) for k in range(5)];r=np.random.default_rng(seed);X,Z=h['x']/half,h['z']/half;c=h['c'];V=[]
        for sd in range(4):
            nr=(Z,X,-Z,-X)[sd];tn=(X,-Z,-X,Z)[sd];nu=90;nv=150;q=np.linspace(-1,1,nu);dv=np.linspace(0,1,nv)**2.2*deep;W,U=np.meshgrid(dv,q,indexing='ij');e=np.minimum(1,(1-np.abs(U))*8)*np.minimum(1,W/.10);wob=((n[0](U*2.2+sd*5,W*1.1)-.5)*.55+(n[1](U*7+sd*9,W*4)-.5)*.16+(n[2](U*24+sd*7,W*17)-.5)*.035)*e*(.35+.65*np.minimum(W/1.2,1));edge=A([[ground(*(c+nr*half+tn*u*half)[[0,2]])-c[1]] for u in q])[:,0];Y=-W+edge[None]*np.exp(-W/.35)
            P=(c+nr*(half+wob)[...,None]+tn*(U*half)[...,None]+up*Y[...,None]).reshape(-1,3);f=_sheet(nu,nv);N=_norm(P,f);N*=-np.sign((N@nr).mean());band=n[3](U*1.4+sd*3,W*3.1+n[1](U*2,W)*1.2).ravel()[:,None];gr=n[4](U*30+sd*30,W*25).ravel()[:,None];v=W.ravel()[:,None];hum=np.clip(1-v/.25,0,1);dp=np.clip(v/5,0,1);sand=np.clip((band-.62)*4,0,1);col=A([.64,.43,.27])*(1-dp)+A([.36,.30,.34])*dp;col=col*(1-hum)+A([.24,.165,.115])*hum;col=col*(1-sand*.5)+A([.86,.68,.46])*sand*.5;col=col*(.55+.6*band+.45*(gr-.3));o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=col;o[:,9]=(U.ravel()+sd*2)*half/.8;o[:,10]=W.ravel()/.8;o[:,11]=soil;V.append((o,f))
            for _ in range(20):
                u,v,rr=r.uniform(-.9,.9),r.random()**2*7+.25,r.uniform(.03,.17);p=c+nr*(half+.16+.45*rr)+tn*u*half-up*v;g,k=_ball(p,rr,A([.21,.20,.19])*r.uniform(.6,1.5),.55,0,12);g=np.array(g,np.float32);j=r.normal(size=3);g[:,:3]=p+(g[:,:3]-p)*(1+.18*np.sin((g[:,:3]-p)@(j/rr*1.4)))[:,None];V.append((g,k))
            for _ in range(22):
                u=r.uniform(-.96,.96);L=r.uniform(.12,1.)**2*1.7;rad=r.uniform(.003,.013);t=np.linspace(0,1,16);v0=r.random()**2*.8;j=r.normal(size=3);line=c+nr*(half+.05-.34*np.sin(t*2.6)*L*.5)[:,None]+tn*(u*half+.22*j[0]*t*L+.09*np.sin(t*(4+3*j[1])+u*9)*t)[:,None]-up*(.05+v0+t*L)[:,None];tg=np.gradient(line,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);e1=np.cross(tg,A([.3,.1,.9]));e1/=np.linalg.norm(e1,axis=1,keepdims=True);e2=np.cross(tg,e1);an=np.arange(6)/6*2*np.pi;nn=np.cos(an)[None,:,None]*e1[:,None]+np.sin(an)[None,:,None]*e2[:,None];o=np.zeros((96,12),np.float32);o[:,:3]=(line[:,None]+nn*(rad*(1-.9*t))[:,None,None]).reshape(-1,3);o[:,3:6]=nn.reshape(-1,3);o[:,6:9]=A([.40,.26,.16])*r.uniform(.6,1.2);o[:,9]=.75;i=(np.arange(15)[:,None]*6+np.arange(6)[None]).ravel();i2=(np.arange(15)[:,None]*6+(np.arange(6)[None]+1)%6).ravel();V.append((o,np.concatenate([np.stack([i,i2,i+6],1),np.stack([i2,i2+6,i+6],1)])))
        s.mesh=join(V)
