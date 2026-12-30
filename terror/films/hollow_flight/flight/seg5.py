"""stretch 5: 102.0 to 120.1 s.  (seconds, eye, looks at, lens angle, up, soft). the keys at the seams are in path.py"""
X=(-1.,0,0);Y=(0,1.,0)
KEYS=[
 (103.8,(.90,.18,.10),(1.20,.30,-.95),56),
 (106.0,(.73,.092,-.08),(.86,.18,-1.1),56),
 (106.85,(.655,.060,-.20),(.54,.045,-.84),55),
 (107.45,(.63,.024,-.265),(.44,-.03,-.54),54,None,.4),
 (108.3,(.615,-.045,-.33),(.41,-.055,-.41),54),
 (110.6,(.610,-.045,-.42),(.41,-.055,-.45),54,None,.6),
 (111.15,(.620,-.022,-.44),(.34,-.005,-.44),55,None,.3),
 (111.75,(.66,.035,-.46),(-.70,.55,-.10),58,None,.4),
 (113.0,(.85,.62,-.20),(-.85,2.1,.05),62),
 (114.0,(1.20,1.95,.60),(-.20,5.4,.66),64),
 (115.0,(1.62,4.35,1.70),(.95,9.5,1.75),66),
 (116.0,(1.98,6.55,2.40),(1.50,13.,2.45),67),
 (117.4,(2.12,7.55,2.62),(1.62,15.,2.68),67),
 (120.1,(2.20,8.35,2.80),(1.74,16.5,2.86),66),
]
WORDS=[(107.8,111.3,'The shiners sleep\nwith their eyes open.',('see',-.022,.038,.22),.0071,109.6),(116.5,120.2,'NOIZY STUDIO PRODUCTIONS',('see',-.224,.202,3.4),.140,118.4,.6)]
# ---------------------------------------------------------------- the night of this stretch: stage.py's Stage is built on Night, rig.py opens the GAP
import math,numpy as np,cv2
A=np.array;ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
# the gap in the crown through which we see the stars: a widening shaft above (2.1,8,2.55), leaning a little to -x. (place, radius) where leaves are taken away
GAP=[((2.1-.18*(y-7.),float(y),2.55),float(.36+.52*(y-8.2))) for y in np.arange(8.2,14.1,.25)]
class Night:
    # ---- the night: four slow heartbeats, a moon that finds the leaves, stars
    def moonlamp(s,T):
        k=float(ss(106.7,107.9,T)*(1-ss(110.9,112.0,T)));return [((.62,.42,-.36),.05,tuple(k*A([.18,.28,.44])),0.)] if k>.004 else []
    def pin(s,T):
        """a smaller opening while the lens goes through the surface: near and far both stay clear"""
        return 1-.8*float(ss(106.2,106.9,T)*(1-ss(107.6,108.2,T))+ss(110.7,111.1,T)*(1-ss(111.6,112.2,T)))
    def wet(s,T):
        """the eye opens a little in the dark water and closes again before it comes out: no jump of brightness at the surface"""
        return 1+1.0*float(ss(107.42,107.95,T)*(1-ss(110.9,111.5,T)))
    def beat(s,T):
        return sum(.24*float(ss(b-.75,b+.15,T)*(1-ss(b+.15,b+2.6,T))) for b in(103.8,107.9,112.,116.))
    def night(s,T,n,ex):
        """after 104 the eye has got used to the dark: a bluer sky and a stronger moon, most of all up in the crown"""
        if T<102:return ex
        w=s.w;m=float(ss(102,106,T));up=float(ss(111.7,113.5,T));q=w.S
        q.sky[:]=[a*(1+.5*m*(1-up)+b*up) for a,b in zip(q.sky,(-.86,-.82,-.72))];q.fogc[:]=[a*(1+.4*m-1.12*up) for a in q.fogc];q.sig*=1-.94*up;q.skyglow*=1-.8*up;w.gain(0,[1-.45*n+.5*m+b*up for b in(-.30,.35,1.6)]);w.gain(2,[(.55+.35*n)*(1-.25*m)*(1+s.beat(T))*(1+b*up) for b in(-.28,0.,.15)]);return ex*(1+.12*m)
    def stars(s,x,cam_,T):
        """stars are places far away in the sky, so leaves pass in front of them"""
        k=float(ss(110,112,T))
        if k<=0:return x
        if not hasattr(s,'_st'):
            r=np.random.default_rng(4);n=9000;d=r.normal(size=(n,3));band=A([.55,.25,-.80]);band/=np.linalg.norm(band);d[4200:]-=np.outer((d[4200:]@band)*.86,band);d[:,1]=np.abs(d[:,1]);d/=np.linalg.norm(d,axis=1,keepdims=True);h=r.random((n,1));s._st=(d,np.clip(.10*(1-r.random(n))**-.62,0,5.)*np.where(np.arange(n)<4200,1,.55),A([.72,.84,1.])*(1-h)+A([1.,.84,.66])*h,r.random(n)*6.28)
        H,W=x.shape[:2];e,X,Y,Z=[A(cam_[i:i+3],float) for i in(0,3,6,9)];tw=float(cam_[12]);d,b,c,ph=s._st;z=d@Z;ok=z>.05;d,b,c,ph,z=d[ok],b[ok],c[ok],ph[ok],z[ok];px=(d@X/z/tw+1)*W/2;py=H/2-d@Y/z/tw*W/2;ok=(px>1)&(px<W-3)&(py>1)&(py<H-3);d,b,c,ph,px,py=d[ok],b[ok],c[ok],ph[ok],px[ok],py[ok]
        if not len(d):return x
        vis=s.w.sees(np.broadcast_to(e,d.shape),e+d*110)>.999;val=(b*vis*(1+.22*np.sin(T*(1.3+ph*.35)+ph*9))*k)[:,None]*c;im=np.zeros((H,W,3),np.float32);ix,iy=px.astype(int),py.astype(int);fx,fy=px-ix,py-iy
        for ox,oy,q in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):np.add.at(im,(iy+oy,ix+ox),(val*q[:,None]).astype(np.float32))
        # the milky way itself: a soft pale band, only where the sky is open
        gw,gh=W//4,H//4;yy,xx=np.mgrid[0:gh,0:gw];D_=Z+((xx[...,None]+.5)/gw*2-1)*tw*X+(1-(yy[...,None]+.5)/gh*2)*tw*H/W*Y;D_=(D_/np.linalg.norm(D_,axis=2,keepdims=True)).reshape(-1,3);band=A([.55,.25,-.80]);band/=np.linalg.norm(band);a=D_@band+.05*np.sin(D_@A([5.,2.,3.])*2.1);g=np.exp(-(a/.20)**2)*(.62+.38*np.sin(D_@A([9.,4.,7.])+2.5*np.sin(D_@A([3.,-11.,5.]))))-.45*np.exp(-((a-.02)/.05)**2)*(.5+.5*np.sin(D_@A([7.,3.,-6.])));o=s.w.sees(np.broadcast_to(e,D_.shape),e+D_*110)>.999;g=(np.clip(g,0,1)*o).astype(np.float32).reshape(gh,gw);g=cv2.resize(cv2.GaussianBlur(g,(0,0),1.),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*np.float32([.026,.025,.036])*k;x=x+g
        S1=W/1280;f=cv2.GaussianBlur(im,(0,0),max(.8*S1,.55));f*=1.35*(max(.8*S1,.55)/.8)**2*2.2;return x+f+cv2.GaussianBlur(im,(0,0),max(4.5*S1,1.5))*(max(4.5*S1,1.5)**2)*.10
    # ---- the shiners at night, a little further up the creek: they hang just above the pebbles, all heads against the stream
    ASLEEP=[(.41,-.066,-.41,176,9,.090),(.27,-.086,-.27,183,8,.080),(.30,-.060,-.66,171,11,.080),(.45,-.094,-.66,179,7,.072),(.17,-.080,-.50,186,12,.078),(.42,-.088,-.14,174,13,.076),(.22,-.066,-.86,178,10,.080)]
    def asleep(s,T):
        L=[]
        for i,(x,y,z,yaw,k,sz) in enumerate(s.ASLEEP):
            q=i*1.7;p_=A([x+.003*math.sin(T*.5+q),y+.0035*math.sin(T*.9+2*q),z+.008*math.sin(T*.33+q*2.1)]);L.append(s.F.at(k,p_,math.radians(yaw+1.5*math.sin(T*.35+q)),pitch=.03*math.sin(T*.5+q),size=sz,bend=.10*math.sin(T*1.5+q)))
        return s.F.put(L)
