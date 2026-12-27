"""ironwork, lanterns, gravestones, the anvil: rebuilt as solid things after the game's drawings"""
import numpy as np,cv2,game,os
from shapes import *
from relief import ss,blur,lum,depth,R as RELIEF
IR=(1,1,1)
def lantern(h,c,H=.62,W=.17,chain=0.,sides=6,mat='iron',warm=(1.,.60,.20)):
    """a glass lantern, c is where its flame sits"""
    c=np.asarray(c,float); g=H*.5; ph=np.pi/sides; y0,y1=-g*.62,g*.62; r0,r1=W*.72,W
    lathe(h,mat,[(.0,y0-.13*H),(.012,y0-.12*H),(.02,y0-.09*H),(.010,y0-.07*H),(r0*.55,y0-.045*H),(r0*1.08,y0-.02*H),(r0*1.12,y0),(r0*.9,y0+.012)],sides,IR,True,c,ph)
    lathe(h,mat,[(r1*.9,y1-.012),(r1*1.22,y1),(r1*1.26,y1+.02),(r1*1.02,y1+.045),(r1*.62,y1+.17*H),(r1*.30,y1+.23*H),(r1*.34,y1+.25*H),(r1*.18,y1+.28*H),(r1*.20,y1+.31*H),(.012,y1+.36*H),(.0,y1+.37*H)],sides,IR,True,c,ph)
    a=ph+np.arange(sides)*2*np.pi/sides
    for i in range(sides):
        p0=c+[r0*np.cos(a[i]),y0,r0*np.sin(a[i])]; p1=c+[r1*np.cos(a[i]),y1,r1*np.sin(a[i])]; tube(h,mat,[p0,(p0+p1)/2,p1],.0085,6,IR); j=(i+1)%sides; q0=c+[r0*np.cos(a[j]),y0,r0*np.sin(a[j])]; q1=c+[r1*np.cos(a[j]),y1,r1*np.sin(a[j])]
        for t in(.33,.70): tube(h,mat,[p0+(p1-p0)*t,(p0+(p1-p0)*t+q0+(q1-q0)*t)/2,q0+(q1-q0)*t],.0038,5,IR)
        u,v=np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,13)); P=((p0+(q0-p0)*u[...,None])*(1-v[...,None])+(p1+(q1-p1)*u[...,None])*v[...,None]); mid=c-P; P=P+unit(mid*[1,0,1])*.004; f=np.exp(-((v-.40)/.26)**2-((u-.5)/.42)**2); st=.90+.10*np.sin(v*31+u*7+i); C=(np.array(warm)*(.16+1.5*f[...,None])+np.array([.35,.32,.22])*f[...,None]**3)*st[...,None]; k,l=np.meshgrid(np.arange(12),np.arange(6),indexing='ij'); q=(k*7+l).ravel(); n=np.broadcast_to(unit(-mid.mean((0,1))*[1,0,1]),P.shape); h.add(P.reshape(-1,3),n.reshape(-1,3),np.r_[np.c_[q,q+1,q+7],np.c_[q+1,q+8,q+7]],'pane',C.reshape(-1,3))
    tp=c+[0,y1+.37*H,0]; an=np.linspace(0,2*np.pi,13); tube(h,mat,np.c_[np.cos(an)*.022,np.sin(an)*.022+.018,np.zeros(13)]+tp,.0045,5,IR)
    n=int(chain/.036)
    for i in range(n): cc=tp+[0,.05+i*.036,0]; o=np.c_[np.cos(an)*.011,np.sin(an)*.022,np.zeros(13)]; o=o if i%2 else o[:,[2,1,0]]; tube(h,mat,o+cc,.0032,4,IR)
    return tp
def lamppost(yaw=0.,H=4.02):
    """stands on 0,0,0; its lantern hangs toward +x. -> heap, where the flame is"""
    h=Heap(); L=lambda pr,k=8,flat=True,m='iron': lathe(h,m,pr,k,IR,flat,phase=np.pi/8)
    L([(.0,.0),(.235,.0),(.24,.05),(.235,.09),(.215,.11),(.205,.12),(.175,.62),(.19,.64),(.20,.68),(.185,.72),(.15,.75),(.135,.80),(.128,1.10),(.14,1.12),(.145,1.16),(.11,1.20),(.09,1.24),(.082,1.28),(.074,1.85),(.092,1.87),(.096,1.92),(.075,1.96),(.060,2.0),(.052,3.36),(.075,3.38),(.082,3.44),(.06,3.49),(.05,3.54),(.055,3.60),(.075,3.64),(.05,3.70),(.026,3.76),(.032,3.80),(.018,3.86),(.006,4.02),(.0,4.03)])
    for a in np.arange(8)*np.pi/4+np.pi/8+np.pi/8: # sunk panels on the foot
        d=np.array([np.cos(a),0,np.sin(a)]); s=np.array([-d[2],0,d[0]]); R=.205*np.cos(np.pi/8); tube(h,'iron',np.array([d*(R+.004)+s*x+[0,y,0] for x,y in((-.05,.17),(-.045,.50),(0,.57),(.045,.50),(.05,.17),(-.05,.17))])*np.array([.97,1,.97]),.007,5,IR)
    t=np.linspace(0,1,34)
    for sg,ln in((1,.50),(-1,.34)):
        x=.05+ln*t; y=3.30+.20*np.sin(np.pi*t*.92)+.02*t; tube(h,'iron',np.c_[x*sg,y,0*x],np.linspace(.020,.013,34),8,IR)
        a=np.linspace(0,1.72*np.pi*1.5,46); r=.085*(1-a/a[-1]*.80); cx,cy=(.05+ln)*sg,y[-1]-.085; ex=cx+np.sin(a)*r*sg; ey=cy+np.cos(a)*r; tube(h,'iron',np.c_[ex,ey,0*ex],np.linspace(.013,.006,46),7,IR); lathe(h,'iron',[(0,-.02),(.016,-.012),(.02,0),(.016,.012),(0,.02)],10,IR,c=(ex[-1],ey[-1],0))
        a=np.linspace(-.4,1.15*np.pi,24); r=.10*(1-.35*a/a[-1]); tube(h,'iron',np.c_[(.13+np.cos(a)*r*.9)*sg,3.20+np.sin(a)*r,0*a],np.linspace(.010,.005,24),6,IR)
    c=np.array([.55,2.76,0]); tp=lantern(h,c,.70,.155); tube(h,'iron',[tp+[0,.03,0],[.55,3.36,0]],.006,6,IR); X=place((0,0,0),yaw); q=X[:,:3]@c; return h.out() if yaw==0 else Heap().put(h,X).out(),q
def bracket(h,c,wall):
    """a wall lantern on an iron arm. wall: direction from the lantern to the wall"""
    c=np.asarray(c,float); w=unit(np.asarray(wall,float)*[1,0,1]); tp=lantern(h,c,.60,.135); t=np.linspace(0,1,20); p=tp+[0,.05,0]; tube(h,'iron',p+w*(t*.42)[:,None]+np.c_[0*t,.10*np.sin(np.pi*t),0*t],.011,7,IR); a=np.linspace(0,4.6,24); r=.07*(1-.7*a/a[-1]); tube(h,'iron',p+w*(.34-np.cos(a)*r)[:,None]+np.c_[0*a,-.02-np.sin(a)*r,0*a],.007,6,IR); box(h,'iron',(0,0,0),(.05,.13,.012),np.c_[np.stack([np.cross([0,1,0],w),[0,1,0],w],1),p+w*.42+[0,-.03,0]],bevel=.006)
def railings(h,P,U,F):
    """the iron fence on the wall tops, bar by bar. The painting tells where every bar stands"""
    a=game.picture('sheet'); x0,x1,y0,y1=111,367,2720,2830; al=a[y0:y1,x0:x1,3]>110; m=al[45:75].mean(0); from_=[i for i in range(1,len(m)) if m[i]>.5 and m[i-1]<=.5]; to=[i for i in range(1,len(m)) if m[i]<=.5 and m[i-1]>.5]; bars=[(i+min([j for j in to if j>i] or [i+6]))/2 for i in from_]; rows=np.where(al.mean(1)>.8)[0]
    u=U*[2048,2944]
    for i in range(0,len(F),2):
        f=np.unique(F[i:i+2]); uv=u[f]; p=P[f]; A=np.c_[uv,np.ones(len(f))]; X,_,_,_=np.linalg.lstsq(A,p,rcond=None); at=lambda x,y: np.array([x,y,1.])@X; ua,ub=uv[:,0].min(),uv[:,0].max(); top,bot=uv[:,1].min(),uv[:,1].max()
        for b in bars:
            x=x0+b
            if x<ua+1 or x>ub-1: continue
            q0,q1=at(x,bot),at(x,top+9); tube(h,'iron',[q0,(q0+q1)/2,q1],.0125,7,IR); lathe(h,'iron',[(0,-.045),(.016,-.04),(.012,-.03),(.026,-.012),(.030,.004),(.024,.022),(.010,.036),(.006,.05),(0,.062)],10,IR,c=q1+[0,.01,0])
        for y in(top+24,bot-14): q0,q1=at(ua,y),at(ub,y); tube(h,'iron',[q0,(q0+q1)/2,q1],.013,6,IR)
def anvil():
    """on its stump, beak toward +x, 0,0,0 on the ground"""
    h=Heap(); r=np.random.default_rng(3); a=np.arange(29)*2*np.pi/28; n=.02*np.sin(a*5)+.012*np.sin(a*9+1); lathe(h,'bark',[(.0,0),(.27,0),(.25,.08),(.235,.25),(.24,.45),(.235,.47)],28,(.9,.75,.62)); lathe(h,'plank',[(.235,.47),(.225,.482),(0,.484)],28,(1.1,.85,.65)); lathe(h,'iron',[(.246,.36),(.251,.365),(.251,.41),(.246,.415)],28,IR); lathe(h,'iron',[(.253,.08),(.258,.085),(.258,.13),(.253,.135)],28,IR); y=.484
    S=[(-.17,.11,0),(-.17,.11,.03),(-.12,.075,.06),(-.085,.055,.10),(-.08,.052,.15),(-.12,.058,.19),(-.19,.062,.215),(-.20,.062,.225),(-.20,.062,.285),(-.197,.059,.288)]; Q=[]
    def ring(w,d,yy): c=min(w,d)*.22; return np.array([(-w,yy,-d+c),(-w+c,yy,-d),(w-c,yy,-d),(w,yy,-d+c),(w,yy,d-c),(w-c,yy,d),(-w+c,yy,d),(-w,yy,d-c)])
    rg=[ring(-x,d,y+yy) for x,d,yy in S]
    for A,Bb in zip(rg[:-1],rg[1:]): Q+=[[A[i],Bb[i],Bb[(i+1)%8],A[(i+1)%8]] for i in range(8)]
    Q+=[[rg[-1][0],rg[-1][7],rg[-1][2+2],rg[-1][3]],[rg[-1][0],rg[-1][3],rg[-1][2],rg[-1][1]],[rg[-1][7],rg[-1][6],rg[-1][5],rg[-1][4]]]; quads(h,'steel',np.array(Q),IR); t=np.linspace(0,1,14); tube(h,'steel',np.c_[.17+.26*t,y+.262-.028*(1-(1-t)**2)+.03*t**2,0*t],.052*(1-t)**.75+.003,14,IR); box(h,'steel',(-.235,y+.262,0),(.04,.020,.05),bevel=.006); return h.out()
_atl=None
def atlas():
    global _atl
    if _atl is None: _atl=(game.picture('atlas'),game.big('atlas'),game.bigalpha('atlas'),game.village()['atl']['r'])
    return _atl
def carved(name,w,h_,thick,back=.55,step=.012):
    """a drawing of something carved in stone becomes the stone: round at its edges, deep where the drawing is deep. Stands on 0. -> P N U F for the front and the back"""
    f=f'{RELIEF}/carved_{name}'+('' if step>.01 else '_fine')+'.npz'   # fine: for the one close to the lens
    if os.path.exists(f): z=np.load(f); return tuple(z[k] for k in 'PNUF')
    sm,_,_,r=atlas(); x,y,W,H=r[name]; c=sm[y:y+H,x:x+W]; al=c[:,:,3]; nx=int(w/step); ny=int(h_/step); pad=6; m=cv2.resize(al if step>.01 else cv2.GaussianBlur(np.array(atlas()[2][y*4:(y+H)*4,x*4:(x+W)*4]),(0,0),4.),(nx,ny),interpolation=cv2.INTER_AREA)>120; m=np.pad(m,pad); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))>0; k,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); m=l==1+np.argmax(st[1:,4]); m[-pad-1:]=m[-pad-2]&0>0
    dt=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)*step; rgb=c[:,:,:3].astype(np.float32); bg=np.where(al[...,None]>100,rgb,rgb[al>100].mean(0)*.5).astype(np.uint8); d=depth(bg); d=cv2.resize(d,(nx,ny),interpolation=cv2.INTER_AREA if step>.01 else cv2.INTER_CUBIC); d=np.pad(d,pad,mode='edge'); q=np.quantile(d[m],[.03,.97]); d=np.clip((d-q[0])/(q[1]-q[0]),0,1); edge=np.sqrt(np.clip(1-(1-np.clip(dt/(thick*.42),0,1))**2,0,1)); z=(thick*(.42+.58*d))*edge; z=cv2.GaussianBlur(z.astype(np.float32),(0,0),.012/step)*m
    yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]]; X=(xx-pad+.5)*step-w/2; Y=h_-(yy-pad+.5)*step; U=np.dstack([(x+(xx-pad+.5)/nx*W)/sm.shape[1],(y+(yy-pad+.5)/ny*H)/sm.shape[0]]); id_=-np.ones(m.shape,int); g=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))>0; id_[g]=np.arange(g.sum()); a,b,cc,dd=id_[:-1,:-1],id_[1:,:-1],id_[:-1,1:],id_[1:,1:]; ok=(a>=0)&(b>=0)&(cc>=0)&(dd>=0)&(m[:-1,:-1]|m[1:,:-1]|m[:-1,1:]|m[1:,1:]); F=np.r_[np.c_[a[ok],b[ok],cc[ok]],np.c_[cc[ok],b[ok],dd[ok]]]; gx,gy=np.gradient(z,step,axis=1),np.gradient(z,step,axis=0); N=unit(np.dstack([-gx,gy,np.ones_like(z)])); Pf=np.dstack([X,Y,z])[g]; Pb=np.dstack([X,Y,-z*back])[g]; Nb=N[g]*[1,1,-1]; n=len(Pf); P=np.r_[Pf,Pb]; NN=np.r_[N[g],Nb]; UU=np.r_[U[g],U[g]]; FF=np.r_[F,F[:,::-1]+n]
    np.savez(f,P=P,N=NN,U=UU,F=FF); return P,NN,UU,FF
