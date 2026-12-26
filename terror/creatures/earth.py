"""the earth cut open like a cake, so that we can look in from the side: stairs, a little room, a burrow under the wood. his friend, seen from inside.
   cut=Cut(ground,x,z,yaw); v,f=cut.open([(u0,u1,v0,v1),...]) ; cut.hole goes into pit.holes (it takes the ground away in front of the face).
   u: metres to the right, v: metres DOWN from the surface, d: metres from the cut face toward us (inside is negative). cut.at(u,v,d) is the place in the world."""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../engine']
import numpy as np,pit
from friend import DICE,NEEDLE,EARTH,MOSSY,grid
A=np.array
class Cut:
    def __init__(s,ground,x,z,yaw=0.,wide=2.6,high=2.1,front=1.25,step=.018,back=.40,seed=3,soil=100):
        """x,z: a place on the surface, exactly on the cut. yaw: which way the cut looks. back: how deep the rooms go into the hill"""
        s.X=A([math.cos(yaw),0,-math.sin(yaw)]);s.Z=A([math.sin(yaw),0,math.cos(yaw)]);s.Y=A([0,1.,0]);s.g=ground;s.y0=ground(x,z);s.o=A([x,s.y0,z]);s.wide,s.high,s.step,s.back,s.yaw,s.soil=wide,high,step,back,yaw,soil;s.nu=int(wide*2/step);s.nv=int(high/step);s.nd=max(int(back/.030),3)
        n=[pit._noise(seed+k) for k in range(6)];s.n=n;u=(np.arange(s.nu+1)*step-wide);s.top=A([ground(*(s.o+s.X*a)[[0,2]])-s.y0 for a in u]);s.key=None
        c=s.o+s.Z*(front*1.0);c=c-s.Y*.0;h=pit.frame(c,yaw,front,high*2.,(0,1,0));h['x']=s.X*wide*1.02;h['z']=s.Z*front;h['c']=s.o+s.Z*(front+.004);h['top']=.5;s.hole=h
        r=np.random.default_rng(seed+50);s.r=r;s.rocks=[(r.uniform(-wide,wide),r.random()**.8*high,r.uniform(.008,.045)*(1 if r.random()<.85 else 1.8),r.normal(size=3),r.random()) for _ in range(190)];s.roots=[(r.uniform(-wide,wide),r.uniform(.0,.10),r.uniform(.12,.55),r.uniform(.0012,.0038),r.normal(size=4)) for _ in range(70)]
    def at(s,u,v,d=0.):return s.o+s.X*u-s.Y*v+s.Z*d
    def open(s,rooms,stones=True):
        """rooms: squares cut into the face: (from u, to u, from v, to v) or with a fifth number: how far back this one goes. gives v,f"""
        k=tuple(tuple(round(float(x)/s.step) if i<4 else round(float(x),3) for i,x in enumerate(r)) for r in rooms)
        if s.key==k:return s.last
        nu,nv,nd,st=s.nu,s.nv,s.nd,s.step;D=np.zeros((nu,nv),int);w=round(s.wide/st)
        for r in k:
            dep=nd if len(r)<5 else min(max(int(round(r[4]/s.back*nd)),1),nd);a,b,c,d=max(r[0]+w,1),min(r[1]+w,nu-1),max(r[2],0),min(r[3],nv-1);D[a:b,c:d]=np.maximum(D[a:b,c:d],dep)
        idx=lambda i,j,l:(i*(nv+1)+j)*(nd+1)+l;Q=[]
        i,j=np.meshgrid(np.arange(nu),np.arange(nv),indexing='ij');l=D;Q.append(np.stack([idx(i,j,l),idx(i,j+1,l),idx(i+1,j+1,l),idx(i+1,j,l)],-1).reshape(-1,4))          # the face, and the back walls of the rooms
        def wall(di,dj):
            E=np.zeros((nu,nv),int);
            if di:E[:-1,:]=D[1:,:]
            else:E[:,:-1]=D[:,1:]
            for m in range(nd):
                a=(D>m)&(E<=m);b=(D<=m)&(E>m)
                if di:a[-1]=b[-1]=False
                else:a[:,-1]=b[:,-1]=False
                for q,fl in((a,0),(b,1)):
                    I,J=np.nonzero(q)
                    if not len(I):continue
                    p=[idx(I+1,J,m),idx(I+1,J+1,m),idx(I+1,J+1,m+1),idx(I+1,J,m+1)] if di else [idx(I,J+1,m),idx(I,J+1,m+1),idx(I+1,J+1,m+1),idx(I+1,J+1,m)]
                    Q.append(np.stack(p[::-1] if fl else p,1))
        wall(1,0);wall(0,1);Q=np.concatenate(Q);used,Q=np.unique(Q,return_inverse=True);Q=Q.reshape(-1,4);l=used%(nd+1);ij=used//(nd+1);jj=ij%(nv+1);ii=ij//(nv+1);u=ii*st-s.wide;v=jj*st;d=-l*s.back/nd;n=s.n
        big=lambda a,b:(n[0](a*3.1+9,b*3.3+4)-.5)*.030+(n[1](a*11+3,b*12+5)-.5)*.016+(n[2](a*37,b*39)-.5)*.007
        q=d*1.7;dz=big(u+q,v-q*.6);du=big(v+7+q,u*.6+q);dv=big(u*.8+3-q,v*.7+q+11);edge=np.clip(v/.06,0,1);top=np.interp(u,np.arange(nu+1)*st-s.wide,s.top)*np.exp(-v/.22)
        P=s.o+s.X*(u+du*.8)[:,None]+s.Y*(-v+dv*.8*edge+top)[:,None]+s.Z*(d+dz)[:,None];F=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);N=np.zeros_like(P)
        for a in range(3):np.add.at(N,F[:,a],fn)
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;band=n[3](u*.9+3,v*6.5+n[1](u*2,v*2)*1.4);gr=n[4](u*31,v*33+d*20);v2=v-.03*n[1](u*6,0*u+3)
        litter=np.clip(1-v2/.028,0,1)[:,None];hum=np.clip(1-(v2-.02)/.16,0,1)[:,None]**.7;deep=np.clip((v2-.35)/1.1,0,1)[:,None];sand=np.clip((band-.62)*4,0,1)[:,None]*np.clip((v2-.2)*5,0,1)[:,None]
        col=A([.64,.43,.27])*(1-deep)+A([.60,.33,.21])*deep;col=col*(1-hum)+A([.24,.165,.115])*hum;col=col*(1-sand*.6)+A([.86,.68,.46])*sand*.6;col=col*(1-litter)+A([.74,.40,.17])*litter;col=col*(.62+.5*band+.45*(gr-.3))[:,None]*(1-.25*np.clip(l/nd,0,1))[:,None]
        o=np.zeros((len(P),12),np.float32);o[:,:3]=P;o[:,3:6]=N;o[:,6:9]=col;o[:,9]=(u+d)/.8;o[:,10]=(v+d*.7)/.8;o[:,11]=s.soil;V=[o];FF=[F];b=len(o)
        # stones, roots and a few surprises, only where there is still earth
        from terror import _ball
        solid=lambda a,c,e=.03:all(D[min(max(int((a+x+s.wide)/st),0),nu-1),min(max(int((c+y)/st),0),nv-1)]==0 for x in(-e,0,e) for y in(-e,0,e))
        if stones:
            for a,c,r,j,t in s.rocks:
                if c<.05 or not solid(a,c,r*1.1):continue
                p=s.at(a,c,-r*.35);g,f=_ball(p,r,A([.21,.20,.19])*(.6+.8*t)*(A([1.25,1.05,.8]) if t>.7 else 1),.55,0,9);g=np.array(g,np.float32);q=g[:,:3]-p;g[:,:3]=p+(q*A([1+.3*j[0]%.4,.75,1]))*(1+.16*np.sin(q@(j/r*1.3)))[:,None];V.append(g);FF.append(np.asarray(f)+b);b+=len(g)
            for a,c,L,rad,j in s.roots:
                t=np.linspace(0,1,17);uu=a+.10*j[0]*t+.030*np.sin(t*9*(1+.3*j[1])+j[2])*t;vv=c+t*L;ok=[solid(x,y,.006) for x,y in zip(uu,vv)];m=ok.index(False) if False in ok else 17
                if m<12:continue
                t,uu,vv=np.linspace(0,1,m),uu[:m],vv[:m];line=s.o+s.X*uu[:,None]-s.Y*vv[:,None]+s.Z*(.006+.010*np.sin(t*7+j[3]))[:,None];tg=np.gradient(line,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;e1=np.cross(tg,s.Z);e1/=np.linalg.norm(e1,axis=1,keepdims=True)+1e-9;e2=np.cross(tg,e1);an=np.arange(6)/6*2*np.pi;rr=rad*(1-.92*t);nn=np.cos(an)[None,:,None]*e1[:,None]+np.sin(an)[None,:,None]*e2[:,None];g=np.zeros((m*6,12),np.float32);g[:,:3]=(line[:,None]+nn*rr[:,None,None]).reshape(-1,3);g[:,3:6]=nn.reshape(-1,3);g[:,6:9]=A([.42,.27,.16])*(.7+.3*abs(j[2]));g[:,9]=.75;i=(np.arange(m-1)[:,None]*6+np.arange(6)[None]).ravel();i2=(np.arange(m-1)[:,None]*6+(np.arange(6)[None]+1)%6).ravel();V.append(g);FF.append(np.concatenate([np.stack([i,i2,i+6],1),np.stack([i2,i2+6,i+6],1)])+b);b+=len(g)
        s.D=D;s.key=k;s.last=(np.concatenate(V),np.concatenate(FF).astype(np.uint32));return s.last
    def cubes(s,rooms,u,reach=1.,center=(0,.5)):
        """the same earth in cubes of size u, within reach metres of center (u,v): rows for w.loose. a real side-on game"""
        hit=lambda a,c:any(r[0]<a<r[1] and r[2]<c<r[3] for r in rooms);o,C=[],[]
        for i in range(int((center[0]-reach)/u),int((center[0]+reach)/u)+1):
            for j in range(0,int(min(center[1]+reach,s.high-.05)/u)+1):
                a=(i+.5)*u;c=(j+.5)*u;q=DICE[(i*41+j*1693+7)%4096]
                if math.hypot(a-center[0],c-center[1])>reach*(.86+.2*q[4]):continue
                if hit(a,c):o.append(s.at(a,c,-s.back-u*.3+u*.2*q[0]));C.append(EARTH*(.35+.5*q[1]))
                elif any(hit(a+x*u,c+y*u) for x,y in((1,0),(-1,0),(0,1),(0,-1))):          # the sides of the rooms
                    for k in range(int(s.back/u)+2):
                        p=DICE[(i*41+j*1693+k*311+7)%4096];o.append(s.at(a,c-u*.03*p[0],-(k+.36)*u+u*.42*q[0]*(q[5]>.35)));C.append((MOSSY if q[2]<.5 else NEEDLE)*(.7+.8*p[1]) if j==0 else EARTH*(.5+1.1*p[1])*(A([1.6,1.35,1.05]) if p[3]>.85 else 1))
                else:o.append(s.at(a,c+(-float(np.interp(a,np.arange(s.nu+1)*s.step-s.wide,s.top)) if j<2 else 0),u*(-.36+.42*q[0]*(q[5]>.35))));C.append((MOSSY if q[2]<.5 else NEEDLE)*(.7+.8*q[1]) if j==0 else EARTH*(.6+1.2*q[1])*(A([1.6,1.35,1.05]) if q[3]>.8 else 1))
        return grid(A(o),s.X,s.Y,s.Z,u,A(C)) if o else np.zeros((0,20),np.float32)
def stairs(k,u0,step=(.17,.17),wide=.36,room=(.52,.42),down0=.0,tall=.44,turn=1):
    """k steps going down to the right (turn=1) or left (−1) from the surface, ending in a little room. gives the squares for Cut.open and the places (u,v) where he sits on each step, the last is the floor of the room"""
    R,P=[],[];a=u0;v=down0
    for i in range(k):
        v+=step[1];R.append((a-wide/2,a+wide/2+(step[0] if i<k-1 else step[0]),max(v-tall,0) if i else 0,v));P.append((a,v));a+=step[0]*turn
        if i==0:R[0]=(P[0][0]-wide/2,P[0][0]+wide/2+(step[0] if turn>0 else 0),0,v)
    v+=step[1];w,h=room;c=a+(w/2-wide/2)*turn;R.append((c-w/2,c+w/2,v-h,v));P.append((c,v));return R,P
