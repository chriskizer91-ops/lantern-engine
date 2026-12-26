"""his friend in "8-bit Evasion": a square piece of ground a little wider than he is, with earth walls, roots, and three thick blades of grass at its edge. it has no face. you read it from its floor (down, level, up) and from the three blades (up, drooping one after another like ears, leaning to look).
   import pit FIRST.   fr=Friend(ground); v,f,cubes=fr.pose(x,z,yaw,floor=-.2,droop=(0,0,0),...)
   v,f go to w.thing, cubes (rows, or empty) to w.loose. it also cuts the hole in the wood."""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../engine']
import numpy as np,pit
A=np.array
_r=np.random.default_rng(77);DICE=_r.random((4096,6))
NEEDLE=A([.092,.047,.020]);EARTH=A([.050,.028,.015]);MOSSY=A([.040,.070,.008])
def grid(c,X,Y,Z,u,col,rough=.75,turn=None):
    """rows for loose blocks standing square to a frame. c (n,3)"""
    n=len(c);o=np.zeros((n,20),np.float32);h=np.broadcast_to(np.asarray(u,float)*.4975,(n,));o[:,:3]=c;o[:,3:6]=X*h[:,None];o[:,6:9]=Y*h[:,None];o[:,9:12]=Z*h[:,None];o[:,12:15]=col;o[:,18]=rough;return o
class Friend:
    shine=0.          # its three blades are its face: by night they give a breath of light, so that they are never lost in the dark (show() sets it)
    def __init__(s,ground,seed=5,soil=100,moss=104):
        s.y=ground;s.inside=pit.Inside(seed,soil=soil);s.soil=soil;s.moss=moss;s.n1=pit._noise(seed+4);s.n2=pit._noise(seed+6);s.h=None
    def up(s,x,z,e=.16):
        g=s.y;u=A([-(g(x+e,z)-g(x-e,z)),2*e,-(g(x,z+e)-g(x,z-e))]);return u/np.linalg.norm(u)
    def frame(s,x,z,yaw,half=.18,deep=.2,up=None,extra=0.):
        u=s.up(x,z) if up is None else A(up,float)/np.linalg.norm(up);return pit.frame(A([x,s.y(x,z)+extra,z]),yaw,half,deep,u)
    def pose(s,x,z,yaw,floor=-.2,half=.18,droop=(0,0,0),wag=0.,look=None,lean=0.,lip=.014,up=None,extra=0.,size=1.,at=(1.22,-.80),fall=None,cubes=0.,shake=0.,T=0.,sway=0.,blades=True,only=False,cut=(),top=.05):
        """floor: metres, below 0 a hole, 0 level (nothing to see but the blades), above 0 a block of ground standing up · droop: each blade 0 up … 1 hanging · wag: all three to the side −1..1 · look: a place in the world the blades bend toward · lean: the lip swells in front (1) or behind (−1) · cubes: 0 round earth, or how big its cubes are in metres (.015 .03 .06 .12) · at: where the blades stand, in half widths (right, front) · top: how far above the mouth small things are cut away (more on the rough ant hill: .14) · cut: more holes to keep open, from frame()"""
        g=s.y;yaw=yaw+shake*.05*math.sin(T*71);h=s.frame(x,z,yaw,half,max(-floor,.004),up,extra+shake*.004*math.sin(T*97));h['sway']=sway;h['top']=top;s.h=h;hx=h['x']/half;hz=h['z']/half;Y=h['up'];c=h['c'];V,F,L=[],[],[];b=0
        def add(v,f):
            nonlocal b;V.append(np.asarray(v,np.float32));F.append(np.asarray(f)+b);b+=len(v)
        op=min(max(-floor/.05,0),1);lp=lip*op
        if floor<-.004 and not only:
            pit.holes([h]+list(cut));hi=h if cubes<.012 else {**h,'x':h['x']*(1+.010/half),'z':h['z']*(1+.010/half),'deep':h['deep']+.014};v,f=s.inside(hi,lambda a,d:g(a,d)+extra+s.rim(h,a,d,lean,lp,0.),lip=.0);add(v,f)
            n=26;rows=6;t=np.linspace(0,4,4*n+1);k=np.minimum(np.floor(t).astype(int),3);q=(t-k)*2-1;a0=np.where(k==0,q,np.where(k==1,1,np.where(k==2,-q,-1)));b0=np.where(k==0,-1,np.where(k==1,q,np.where(k==2,1,-q)));P=[]
            for j in range(rows):
                w=j/(rows-1);o=1+w*.36;rnd=w*.55;l2=np.hypot(a0,b0);m=o*((1-rnd)+rnd*(1.15/l2));p=c+(a0*m)[:,None]*h['x']+(b0*m)[:,None]*h['z'];p[:,1]=A([g(X,Z)+extra+s.rim(h,X,Z,lean,lp,w) for X,Z in p[:,[0,2]]])+(.0015 if j<rows-1 else -.004);P.append(p)
            P=np.concatenate(P);m=4*n+1;i=(np.arange(rows-1)[:,None]*m+np.arange(m-1)[None]).ravel();fl=np.concatenate([np.stack([i,i+m,i+1],1),np.stack([i+1,i+m,i+m+1],1)]);fn=np.cross(P[fl[:,1]]-P[fl[:,0]],P[fl[:,2]]-P[fl[:,0]]);N=np.zeros_like(P);[np.add.at(N,fl[:,z_],fn) for z_ in range(3)];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;N*=np.sign(N[:,1:2].mean());o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=A([1.0,.90,.76])*(.55+.7*s.n1(P[:,0]*26,P[:,2]*26)[:,None]);o[:,9]=P[:,0]/1.1;o[:,10]=P[:,2]/1.1;o[:,11]=s.soil;add(o,fl)
        elif not only:
            pit.holes(list(cut))
            if floor>.004:v,f=s.column(h,floor);add(v,f)
        else:pit.holes(list(cut))
        if cubes and not only:L.append(s.cubes(h,floor,cubes))
        if blades:
            root=c+h['x']*at[0]+h['z']*at[1];root=A([root[0],(g(root[0],root[2])+extra+s.rim(h,root[0],root[2],lean,lp,.35 if op else 1.)) if floor<=.004 else c[1]+floor,root[2]])
            if floor>.004:root=c+h['x']*at[0]*.8+h['z']*max(min(at[1],.8),-.8)+Y*(floor+.0)
            fl=A(fall,float) if fall is not None else (hx*(.75 if at[0]>=0 else -.75)-hz*.35*(1 if at[1]<0 else -1));fl=fl-Y*(fl@Y);fl/=np.linalg.norm(fl)+1e-9;lk=np.zeros(3)
            if look is not None:lk=A(look,float)-root;lk=lk-Y*(lk@Y);lk/=np.linalg.norm(lk)+1e-9
            sd=np.cross(Y,fl)
            for j,(dx,ln,wd,az) in enumerate(((-1.,.165,.0125,-.25),(.0,.205,.0145,.05),(1.,.175,.0130,.30))):
                p0=root+hx*dx*.044*size-Y*.012+hz*.012*(j%2);t=np.linspace(0,1,15);d=float(droop[j]);wg=wag*(.8+.2*dx)+.045*math.sin(T*1.7+j*1.3);path=[p0];a0=.10+.05*j;st=ln*size/14
                for k in range(1,15):
                    q=t[k];bend=a0*q+d*(.35+2.35*q**.75);side=wg*(.25+1.0*q);see=(1-d)*(.62*q if look is not None else 0.);v=Y*math.cos(bend)+fl*math.sin(bend)+sd*math.sin(side)*.9+hx*math.sin(az*q)*.35+lk*math.sin(see)*1.1;v/=np.linalg.norm(v);path.append(path[-1]+v*st)
                path=A(path);tg=np.gradient(path,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);w0=np.cross(tg,fl+Y*.02);w0=hx*math.cos(az)+hz*math.sin(az);w0=w0-tg*(tg@w0)[:,None];w0/=np.linalg.norm(w0,axis=1,keepdims=True)+1e-9;nn=np.cross(w0,tg);hw=wd*size*(.62+.38*np.sin(np.pi*np.minimum(t*1.25+.12,1)))*np.clip((1.02-t)/.30,0.02,1)**.8
                if cubes>=.03:
                    u=.021*size;m=max(int(ln*size/u*1.02),4);q=np.linspace(0,1,m);C=np.stack([np.interp(q,t,path[:,i]) for i in range(3)],1);TG=np.stack([np.interp(q,t,tg[:,i]) for i in range(3)],1);TG/=np.linalg.norm(TG,axis=1,keepdims=True);W=np.stack([np.interp(q,t,w0[:,i]) for i in range(3)],1);W-=TG*(TG*W).sum(1)[:,None];W/=np.linalg.norm(W,axis=1,keepdims=True);col=A([.09,.24,.030])*(1-q[:,None])+A([.36,.56,.075])*q[:,None];L.append(grid(C,W,TG,np.cross(W,TG),u*(1.12-.30*q),col*(.85+.3*DICE[:m,j][:,None]),.45));L[-1][:,15:18]=col*(s.shine*(.35+.65*q))[:,None]*3.14;continue
                o=np.zeros((45,12),np.float32)
                for z_,(e,lift) in enumerate(((-1,0.),(0,-.30),(1,0.))):o[z_::3,:3]=path+w0*(e*hw)[:,None]+nn*(lift*hw)[:,None];nv=nn-w0*(e*.45);o[z_::3,3:6]=nv/np.linalg.norm(nv,axis=1,keepdims=True)
                col=A([.060,.185,.022])*(1-t[:,None])+A([.30,.50,.060])*t[:,None];o[:,6:9]=np.repeat(col,3,0);o[1::3,6:9]*=1.35;o[:,9]=.38;o[:,10]=s.shine*np.repeat(.35+.65*t,3);o[:,11]=1;i=np.arange(14)*3;add(o,np.concatenate([np.stack([i,i+1,i+3],1),np.stack([i+1,i+4,i+3],1),np.stack([i+1,i+2,i+4],1),np.stack([i+2,i+5,i+4],1)]))
            s.root=root;s.tip=path[-1]
        L=np.concatenate(L) if L else np.zeros((0,20),np.float32)
        if not V:return np.zeros((0,12),np.float32),np.zeros((0,3),np.uint32),L
        return np.concatenate(V),np.concatenate(F).astype(np.uint32),L
    def rim(s,h,X,Z,lean,lip,w):
        d=A([X,h['c'][1],Z])-h['c'];hf=h['half'];a=d@h['x']/hf/hf;b=d@h['z']/hf/hf;front=b/max(abs(a),abs(b),1e-6);k=(1+lean*front*1.1)*lip;return max(k,0)*(1-w)**1.4*(1+1.1*w)*(.6+.8*float(s.n2(A([X*60]),A([Z*60]))[0]))
    def column(s,h,high,top=True):
        """a square block of ground standing up out of the wood: earth sides, roots hanging out, needles or moss on top"""
        q=dict(h);q['deep']=high+.06;q['c']=h['c']+h['up']*high;q['up']=h['up'];q['x'],q['z']=h['x'],h['z'];I=s.inside;V,F=[],[];b=0;n=22;m=max(6,int(high/.02)+4);m=min(m,40);X,Z,Y=h['x'],h['z'],h['up'];hx=X/np.linalg.norm(X);hz=Z/np.linalg.norm(Z);c=q['c']
        for side,(nr,tn) in enumerate(((hz,hx),(hx,-hz),(-hz,-hx),(-hx,hz))):
            u=np.linspace(-1,1,n);w=np.linspace(0,1,m);W,U=np.meshgrid(w,u,indexing='ij');half=h['half'];wob=(I.a((U+side*2.3)*4+9,W*q['deep']*24)-.5)*.020+(I.b((U+side*3.1)*12,W*q['deep']*70)-.5)*.009;ed=np.minimum(1,(1-np.abs(U))*7);wob=wob*ed*np.minimum(1,W*q['deep']/.02);rd=.012*np.clip(1-W*q['deep']/.02,0,1)**2;P=c+nr*(half+wob-rd)[...,None]+tn*(U*(half-rd*.5))[...,None]-Y*(W*q['deep'])[...,None];P=P.reshape(-1,3);i=(np.arange(m-1)[:,None]*n+np.arange(n-1)[None]).ravel();f=np.concatenate([np.stack([i,i+n,i+1],1),np.stack([i+1,i+n,i+n+1],1)]);fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);N=np.zeros_like(P);[np.add.at(N,f[:,k],fn) for k in range(3)];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;N*=np.sign((N@nr).mean());dp=(W*q['deep']).ravel();gr=I.b(U*14+side*31+40,W*q['deep']*80).ravel();bd=I.a(U*1.6+side*7+20,W*q['deep']*20).ravel();hum=np.clip(1-dp/.035,0,1);col=A([.62,.44,.30])*(.55+.8*bd[:,None])*(.7+.6*gr[:,None]);col=col*(1-hum[:,None])+A([.62,.60,.36])*hum[:,None]*(.7+.6*gr[:,None]);o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=col;o[:,9]=(U.ravel()*half+side*.7)/.8;o[:,10]=dp/.8;o[:,11]=s.soil;V.append(o);F.append(f+b);b+=len(o)
        k=n;gq=np.linspace(-1,1,k);AA,BB=np.meshgrid(gq,gq,indexing='ij');a,d=AA.ravel(),BB.ravel();e=np.maximum(np.abs(a),np.abs(d));P=c+a[:,None]*X*.985+d[:,None]*Z*.985+Y*(((I.a(a*4+7,d*4+9)-.4)*.012*np.clip((1-e)*6,0,1)-.004*np.clip((e-.9)*10,0,1))[:,None]);i=(np.arange(k-1)[:,None]*k+np.arange(k-1)[None]).ravel();f=np.concatenate([np.stack([i,i+1,i+k],1),np.stack([i+1,i+k+1,i+k],1)]);o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=Y;o[:,6:9]=A([1.,.98,.82])*(.55+.8*I.b(a*20+3,d*20+8)[:,None]);o[:,9]=P[:,0]/1.1;o[:,10]=P[:,2]/1.1;o[:,11]=s.soil;V.append(o);F.append(f+b);return np.concatenate(V),np.concatenate(F)
    def cubes(s,h,floor,u):
        """the same hole (or block) in square: an edge of cubes, walls of cubes, a floor of cubes"""
        hf=h['half'];N=max(int(round(2*hf/u)),2);u=2*hf/N;hx,hz,Y=h['x']/hf,h['z']/hf,h['up'];c=h['c'];o=[];M=max(int(math.ceil(abs(floor)/u)),1);D=lambda *a:DICE[(sum(int(k)*p for k,p in zip(a,(1,41,1693))))%4096]
        P,C,S=[],[],[]
        for i in range(-2,N+2):
            for j in range(-2,N+2):
                r=max(-1-i if i<0 else i-N,-1-j if j<0 else j-N,-1)          # 0 the edge itself, 1 the ring outside, −1 inside
                q=D(i+9,j+9,1);a=(-hf+(i+.5)*u);b=(-hf+(j+.5)*u)
                if r<0:
                    if floor<0:P.append(c+hx*a+hz*b+Y*(floor-u*.5+u*.22*(q[0]-.5)));C.append(EARTH*(.7+.7*q[1]));S.append(u)
                    else:P.append(c+hx*a+hz*b+Y*(floor-u*.5+u*.10*(q[0]-.5)));C.append((MOSSY if q[2]<.45 else NEEDLE)*(.7+.7*q[1]));S.append(u)
                    continue
                if floor>.004 or (r==1 and q[0]>.42):continue
                p=c+hx*a+hz*b;y=s.y(p[0],p[2])+(c[1]-s.y(c[0],c[2]));top=u*(.10+.55*q[1]*(1 if r==0 else .6))*min(-floor/.05,1);P.append(A([p[0],y-u*.5+top,p[2]]));C.append((MOSSY if q[2]<.22 else NEEDLE)*(.65+.8*q[3]));S.append(u)
        for side in range(4):
            for i in range(N):
                for m in range(M):
                    q=D(i+side*17,m+5,7);a=-hf+(i+.5)*u;inn=u*(.02+.30*(q[0]>.55)+.18*(q[1]>.8));e=(hf+u*.5-inn) if floor<0 else (hf-u*.5+u*(.04+.16*(q[0]>.6)));w=((hz,hx),(hx,-hz),(-hz,-hx),(-hx,hz))[side];y=(-(m+.5)*u) if floor<0 else floor-(m+.5)*u-(u if m==0 else 0)*0
                    P.append(c+w[0]*e+w[1]*a+Y*y);C.append((EARTH*(.6+.9*q[2]) if m or floor<0 else MOSSY*(.8+.6*q[2]))*(1 if q[3]>.06 else 2.2));S.append(u)
        return grid(A(P),hx,Y,hz,A(S),A(C))
