exec(open('/tmp/claude-0/s/937269759220/scratchpad/quality/spore.py').read())
OUTP='/tmp/claude-0/s/937269759220/scratchpad/sketch/pic'
BALL=dict(squash=.80,lean=.24,lift=-.03,hands=[(-.060,.050,.128),(.060,.050,.128)],feet=[(-.070,.0,.075),(.070,.0,.075)],spike=.55)
clean();w.mood('morning',**{**MORN,'sunc':(70.,40.,14.),'fogc':(.42,.27,.23),'sig':.050,'g':.76});SUN=A(list(w.S.sun));SUN/=np.linalg.norm(SUN)
U_=np.cross(SUN,[0,1,0]);U_/=np.linalg.norm(U_);V_=np.cross(SUN,U_);rg=np.random.default_rng(11)
HOLES=[(rg.uniform(-3.2,3.2),rg.uniform(-3.2,3.2),rg.uniform(.07,.24)) for _ in range(46)]
def beams(Q):
    a,b=Q@U_,Q@V_;k=np.zeros(len(Q))
    for x,y,r in HOLES:k=np.maximum(k,np.clip(1.35-((a-x)**2+(b-y)**2)/r**2,0,1))
    return k
r=np.random.default_rng(5);N=1500000;Q=np.c_[r.uniform(-3,3.2,N),r.uniform(.02,2.7,N)**1.0,r.uniform(-3.4,3.2,N)];K=beams(Q);sw=.55+.45*np.sin(Q@A([5.1,3.3,4.7])+1.8*np.sin(Q@A([3.1,-6.9,2.2]))+2*np.sin(Q@A([-3.7,4.8,5.6])));K=K*sw**1.5;k=K>.02;Q,K=Q[k],K[k];print('specks in beams',len(Q))
def gold(x,cam,am):
    Hh,W=x.shape[:2];e,X,Y,Z=[A(cam[i:i+3],float) for i in(0,3,6,9)];tw=float(cam[12]);d=Q-e;z=d@Z;px=(d@X/z/tw+1)*W/2;py=Hh/2-d@Y/z/tw*W/2;ok=(z>.35)&(px>0)&(px<W-2)&(py>0)&(py<Hh-2);d_,z_,px,py,k_=d[ok],z[ok],px[ok],py[ok],K[ok];vis=w.sees(np.broadcast_to(e,d_.shape),e+d_)>.995;dh=d_/np.linalg.norm(d_,axis=1,keepdims=True);c=dh@SUN;g=.6;ph=(1-g*g)/(1+g*g-2*g*c)**1.5;val=k_*ph*vis/np.maximum(z_,1.9)**2;im=np.zeros((Hh,W),np.float32);np.add.at(im,(py.astype(int),px.astype(int)),val.astype(np.float32))
    fine=cv2.GaussianBlur(im,(0,0),.75);veil=cv2.GaussianBlur(im,(0,0),9);print('drawn',int(vis.sum()),fine.max(),veil.max());return x+(fine*.9+veil*2.6)[...,None]*np.float32((1.,.68,.27))*am
for n,e,t,f in(('peak_a',(.2,.50,3.6),(-.3,.95,-.6),66),('peak_b',(-.10,.42,1.75),(1.6,.75,-1.3),66)):
    cam=look(A(e),A(t),f,near=.25);w.commit();x=w.shot(cam,1280,720,3,lit=(640,360));np.save(f'/tmp/claude-0/s/937269759220/scratchpad/quality/{n}.npy',x)
    cv2.imwrite(f'{OUTP}/{n}.png',grade(gold(x,cam,float(sys.argv[1])),1.12,grain=0.)[...,::-1])
