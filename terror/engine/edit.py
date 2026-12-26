"""the editing table.  takes finished pictures and does to them what an editor would: punches in, shakes, splits the colours, sends shockwaves through them,
breaks them like ice, closes the frame, blinks.  everything here is quick (about 30 pictures a second), so it can be changed without drawing the film again.
   E=Edit(1280,720); out=E(picture, dict(zoom=1.05, split=4, rings=[...]))        pictures are uint8, any channel order (blue is where you say: E.blue)"""
import numpy as np,cv2,math
def hump(u,up,down):
    """0 before, up quickly, then away"""
    return 0. if u<0 else (1-math.exp(-u/up))*math.exp(-u/down)
class Cells:
    """a sheet of ice, broken from one point: small pieces near the blow, long ones further out"""
    def __init__(s,W,H,c=(.5,.5),n=64,seed=1,spread=.42):
        from scipy.spatial import Voronoi
        r=np.random.default_rng(seed);s.W,s.H=W,H;s.c=np.array([c[0]*W,c[1]*H]);q=np.abs(r.normal(size=n))**1.25*spread*W+W*.012;a=np.arange(n)*2.39996+r.uniform(-.4,.4,n);P=s.c+np.c_[np.cos(a)*q,np.sin(a)*q*.8];b=np.arange(12)/12*2*math.pi;V=Voronoi(np.r_[P,s.c+np.c_[np.cos(b),np.sin(b)]*W*3]);s.poly=[];lab=np.zeros((H,W),np.uint8)
        for i in range(n):
            g=V.regions[V.point_region[i]]
            if -1 in g or not g:continue
            C=V.vertices[g];m=C.mean(0);C=C[np.argsort(np.arctan2(*(C-m).T[::-1]))];C=np.clip(C,-3*W,4*W);cv2.fillConvexPoly(lab,np.round(C*16).astype(np.int32),len(s.poly),shift=4);s.poly.append(C)
        s.n=len(s.poly);s.lab=lab;s.mid=np.array([[np.clip(C[:,0],0,W).mean(),np.clip(C[:,1],0,H).mean()] for C in s.poly],np.float32);d=s.mid-s.c;s.out=(d/(np.linalg.norm(d,axis=1,keepdims=True)+1e-3)).astype(np.float32);s.dist=np.linalg.norm(d,axis=1)/W
        e=np.zeros((H,W),np.uint8)
        for C in s.poly:cv2.polylines(e,[np.round(C*16).astype(np.int32)],True,255,1,cv2.LINE_AA,4)
        s.edge=e;s.r=r.uniform(-1,1,(s.n,6)).astype(np.float32)
class Edit:
    def __init__(s,W,H):
        s.W,s.H=W,H;x,y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));s.X,s.Y=x,y;s.buf=None;s.blue=2;s.cells={}
    def ice(s,seed,c=(.5,.5),n=64,spread=.42):
        k=(seed,c,n,spread)
        if k not in s.cells:s.cells[k]=Cells(s.W,s.H,c,n,seed,spread)
        return s.cells[k]
    def __call__(s,im,q):
        """q may hold: zoom, at (where, 0..1), turn (degrees), shake (x,y in pixels), split (pixels), smear (0..1), rings [(x,y,radius,width,push,light)], shards (Cells, strength of each piece),
           gain, lift, sat, tint (r,g,b), bloom, echo (0..1), bars (fraction top and bottom), lids (0 shut .. 1 open)"""
        W,H=s.W,s.H;g=q.get;z=g('zoom',1.);sh=g('shake',(0,0));tn=g('turn',0.);at=g('at',(.5,.5));R=g('rings') or [];S=g('shards');move=abs(z-1)>1e-4 or abs(tn)>1e-3 or abs(sh[0])+abs(sh[1])>.02;add=None
        if R or S is not None:
            cx,cy=at[0]*W,at[1]*H;a=math.radians(tn);c_,s_=math.cos(a)/z,math.sin(a)/z;dx=s.X-cx-sh[0];dy=s.Y-cy-sh[1];mx=dx*c_+dy*s_+cx;my=-dx*s_+dy*c_+cy;gain=None
            if S is not None:
                C,h=S;h=np.asarray(h,np.float32);th=C.r[:,0]*.16*h;m=1/(1+.16*h*(.35+C.r[:,1]*.65));of=(C.out*(22+26*C.r[:,2:3])+C.r[:,3:5]*20)*h[:,None]*(W/1280);L=C.lab;ct,st=np.cos(th)*m,np.sin(th)*m;A=np.stack([ct,st,C.mid[:,0]-of[:,0],C.mid[:,1]-of[:,1],1+h*(.55*C.r[:,5]+.10)],1).astype(np.float32)[L];ux=mx-C.mid[:,0][L];uy=my-C.mid[:,1][L];mx=ux*A[...,0]+uy*A[...,1]+A[...,2];my=-ux*A[...,1]+uy*A[...,0]+A[...,3];gain=A[...,4];hm=h[L]
                e=C.edge.astype(np.float32)*(1/255.)*np.minimum(cv2.blur(hm,(5,5))*1.5,1.2);add=e[...,None]*np.array([.62,.86,1.] if s.blue==2 else [1.,.86,.62],np.float32)*150
            for x,y,r,w,p,l in R:
                x,y,r,w=x*W,y*H,r*W,max(w*W,2.);ex=s.X-x;ey=(s.Y-y)*1.;d=np.sqrt(ex*ex+ey*ey)+1e-3;k=(d-r)/w;b=np.exp(-k*k);f=(b*p*W/1280/d).astype(np.float32);mx=mx-ex*f;my=my-ey*f
                if l:v=(b*l)[...,None];gain=(1. if gain is None else gain)+b*l*.8;add=(0 if add is None else add)+v*np.array([10,26,42] if s.blue==2 else [42,26,10],np.float32)
            im=cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
        else:
            gain=None
            if move:M=cv2.getRotationMatrix2D((at[0]*W,at[1]*H),-tn,z);M[:,2]+=sh;im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR if z<1.3 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
        sm=g('smear',0.)
        if sm>.004:
            o=im.astype(np.uint8)
            for k in(1,2,4):M=cv2.getRotationMatrix2D((at[0]*W,at[1]*H),0,1+sm*k/7);o=cv2.addWeighted(o,.5,cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101),.5,0)
            im=cv2.addWeighted(im,.25,o,.75,0)
        sp=g('split',0.)*W/1280
        if sp>.15:
            c=[im[...,k] for k in range(3)];f=lambda ch,k:cv2.warpAffine(ch,cv2.getRotationMatrix2D((at[0]*W,at[1]*H),0,1+k/(W*.5)),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101);c[0]=f(c[0],sp);c[2]=f(c[2],-sp*.8 if sp<W else 0);im=cv2.merge(c)
        e=g('echo',0.)
        if e>.01:
            if s.buf is None:s.buf=im.copy()
            s.buf=cv2.max(im,cv2.subtract(cv2.convertScaleAbs(s.buf,alpha=.955),2));im=cv2.max(im,cv2.convertScaleAbs(s.buf,alpha=min(e,1.)))
        else:s.buf=None
        gn,bl,li,sa,ti=g('gain',1.),g('bloom',0.),g('lift',0.),g('sat',1.),g('tint')
        if gain is not None or add is not None:
            x=im.astype(np.float32)
            if gain is not None:x*=np.clip(gain,0,3)[...,None] if isinstance(gain,np.ndarray) else gain
            if add is not None:x+=add
            im=np.clip(x,0,255).astype(np.uint8)
        if sa!=1.:y=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY if s.blue==2 else cv2.COLOR_BGR2GRAY);im=cv2.addWeighted(im,sa,cv2.merge([y,y,y]),1-sa,0)
        if bl>.01:l=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);l=cv2.addWeighted(cv2.GaussianBlur(l,(0,0),W/160),.6,cv2.GaussianBlur(l,(0,0),W/45),.6,0);im=cv2.addWeighted(im,1.,cv2.resize(l,(W,H),interpolation=cv2.INTER_LINEAR),bl,0)
        if gn!=1. or li or ti is not None:
            v=np.arange(256)/255.;t=np.ones(3) if ti is None else np.array(ti,float)[::1 if s.blue==2 else -1];lut=np.stack([255*(1-(1-np.clip(v*k*min(gn,1.),0,1))**max(gn,1.)+li) for k in t],1);im=cv2.LUT(im,np.clip(lut,0,255).astype(np.uint8)[None])
        if g('hole') is not None:im=s.hole(im,*g('hole'))
        if g('lids') is not None:im=s.lids(im,g('lids'),g('lid_glow',1.))
        b=int(round(g('bars',0.)*H))
        if b>0:im=im.copy() if not im.flags.writeable else im;im[:b]=0;im[H-b:]=0
        return im
    def hole(s,im,cx,cy,r,fade=1.):
        """we look through a round hole in thick ice.  r in heights of the picture"""
        W,H=s.W,s.H
        if not hasattr(s,'rag'):
            q=np.random.default_rng(4);a=np.arctan2(s.Y-cy*H,s.X-cx*W);s.rag=sum(np.sin(a*k+q.uniform(0,6.28))*w for k,w in((2,.030),(3,.030),(5,.018),(9,.012),(17,.006),(31,.004)));n=lambda c:cv2.resize(q.normal(size=(int(c*H/W)+3,c+3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);s.icen=np.clip(.5+.22*n(9)+.14*n(34)+.10*n(120),0,1.4);s.ang=a
        d=np.hypot(s.X-cx*W,s.Y-cy*H)/(H*r)*(1+s.rag);w=.30;m=np.clip((1.-d)/.022,0,1);x=im.astype(np.float32);v=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(W//16,H//16),interpolation=cv2.INTER_AREA),(0,0),W/16*.10),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
        side=np.clip((d-1.)/w,0,1);k=(np.exp(-side*2.6)*(d>1.)*(.35+.65*np.clip(np.sin(s.ang*1.)*.5+.6,0,1)))[...,None]*s.icen[...,None];rim=(np.exp(-((d-1.012)/.012)**2)*np.clip(.55+.45*np.sin(s.ang*3+.7)+.25*np.sin(s.ang*11),.10,1.2))[...,None];c=np.array([15.,30.,42.] if s.blue==2 else [42.,30.,15.],np.float32);o=c*.80*np.exp(-np.maximum(d-1,0)*.9)[...,None]*s.icen[...,None]+k*(c*1.3+v*2.6)+rim*(c*2.6+v*3.);return np.clip((x*m[...,None]+o*(1-m[...,None]))*fade,0,255).astype(np.uint8)
    def lids(s,im,o,glow=1.):
        """seen from inside: two woven lids.  o: 0 shut, 1 wide open"""
        W,H=s.W,s.H;x=(s.X[0]/W*2-1);bow=np.clip(1-np.abs(x)**2.3,0,1);up=H*.50-H*(.02+.62*o)*bow*(o>0);dn=H*.50+H*(.015+.56*o)*bow*(o>0);soft=H*(.006+.05*o);m=np.clip((s.Y-up[None])/soft,0,1)*np.clip((dn[None]-s.Y)/soft,0,1);im=(im*(m*m*(3-2*m))[...,None]).astype(np.uint8);L=np.zeros((H//1,W,3),np.uint8);r=np.random.default_rng(5)
        for k in range(15):
            e=k/14.;c=np.array([205,225,255] if s.blue==2 else [255,225,205])*(math.exp(-e*2.4)*.85+.05)*glow
            for y,sg in((up,-1),(dn,1)):Y=y+sg*H*(.004+.34*e**1.2)*(.35+.65*bow);p=np.round(np.c_[s.X[0,::10],Y[::10]]*16).astype(np.int32);cv2.polylines(L,[p],False,tuple(float(v) for v in c),max(int(W/900),1),cv2.LINE_AA,4)
        return cv2.add(im,L)
    def burst(s,A,B,C,u,life=.85):
        """picture A was a window of ice; it is hit, and B is behind it"""
        W,H=s.W,s.H;out=B.copy();f=W/1280
        for i in np.argsort(-C.dist):
            d=C.dist[i];r=C.r[i];t0=.035+.10*d;w=u-t0
            if w>life:continue
            w=max(w,0);v=(900*math.exp(-d*2.2)+260)*f;z=1+w*(1.5+1.5*abs(r[1]))*math.exp(-d);p=C.out[i]*v*w*(1+.35*r[2])+np.array([r[3]*60*w,520*w*w])*f;a=r[0]*w*150;M=cv2.getRotationMatrix2D(tuple(float(x) for x in C.mid[i]),a,z);M[:,2]+=p;Q=C.poly[i]@M[:,:2].T+M[:,2];x0,y0=np.floor(np.clip(Q.min(0),0,[W,H])).astype(int);x1,y1=np.ceil(np.clip(Q.max(0),0,[W,H])).astype(int)
            if x1-x0<2 or y1-y0<2:continue
            N=M.copy();N[:,2]-=[x0,y0];k=max(1-w/life,0)**.6;t=cv2.warpAffine(A,N,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101);m=np.zeros((y1-y0,x1-x0),np.uint8);pp=np.round((Q-[x0,y0])*16).astype(np.int32);cv2.fillConvexPoly(m,pp,255,cv2.LINE_AA,4);t=cv2.convertScaleAbs(t,alpha=1+.9*r[5]*min(w*8,1)+.25);cv2.polylines(t,[pp],True,(235,248,255) if s.blue==2 else (255,248,235),max(int(2*f),1),cv2.LINE_AA,4);al=(m.astype(np.float32)*(k/255.))[...,None];R=out[y0:y1,x0:x1];out[y0:y1,x0:x1]=(R*(1-al)+t*al).astype(np.uint8)
        return out
