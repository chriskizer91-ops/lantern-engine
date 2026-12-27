"""d5: the blossom arch, light painter. Kore comes out of the light deep in the wood, time nearly stops while she is in the arch, petals lift in her wind, then it lets go and she is past the lens."""
import sys,os;H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,H_+'/lib')
from paintcli import *
from flightpaint import *
OUT=re.compile(r'example-life|/spark|Lantern bells',re.I)
GROWN=re.compile(r'/(shelf|ribbon|frog|pins|mat|arch|mist)\|')          # what the arch is made of or carries close to its bark
def kind(o):
    global NOW;NOW=o['name'].split(' < ')[0];k=kind_(NOW);return {**k,'drop':aside} if k and GROWN.search(NOW) else k
def kind_(n):
    if OUT.search(n):return None
    if n.startswith('Ground'):return dict(kind=PLAIN,rough=.92,spec=.02)
    if 'bark' in n:return dict(kind=PLAIN,cut=.5,rough=.85,spec=.02)
    if re.search(r'/stone|/schist|/cap|/shelf|Scree|Outcrop|Nurse|/stump|/steps',n):return dict(kind=PLAIN,cut=.5,rough=.7)
    if '/arch' in n:return dict(kind=LEAF,cut=.5,trans=.42,rough=.6)
    if 'silhouettes' in n:return dict(kind=PLAIN,cut=.5,rough=.8)
    if n.startswith('Grove') or n.startswith('Tree boughs') or n.startswith('?'):return dict(kind=LEAF,cut=.5,trans=.45,rough=.7,shade=.8)
    return dict(kind=LEAF,cut=.5,trans=.50,rough=.55)
CAP=H_+'/work/flight/cap/arch2';J_=json.load(open(CAP+'/scene.json'));J=J_['extra'];s_=J['s'];S_,C_=math.sin(s_['turn']),math.cos(s_['turn'])
AZ,EL=20.,10.5
AL=np.array([-40,-30,-20,-10,-5,0,3,6.]);GR=np.array(J['along'])-J['g']
def aside(P):          # her way is 1.9 m wide: the left side of the arch, bark, moss and shelves together, is pressed back to there instead of cut (load2 hands over the triangles themselves)
    x=P[...,0]+J_['eye'][0]-s_['x'];z=P[...,2]+J_['eye'][2]-s_['z'];a=x*S_+z*C_;r=x*C_-z*S_;h=P[...,1]+J_['eye'][1]-J['g']-np.interp(a,AL,GR);S3=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
    w=(r<0)*S3(.45,.95,h)*(1-S3(2.05,2.6,h))*(1-S3(1.2,1.8,np.abs(a)));m=(np.interp(-r,[0,.62,1.75],[0,.93,1.75])+r)*w;P[...,0]-=(m*C_).astype(np.float32);P[...,2]+=(m*S_).astype(np.float32);return np.zeros(len(P),bool)
def keep(c):          # her way through the arch is free: no stalk or flower stands in it
    x=c[:,0]+J_['eye'][0]-s_['x'];z=c[:,2]+J_['eye'][2]-s_['z'];a=x*S_+z*C_;r=x*C_-z*S_;h=c[:,1]+J_['eye'][1]-J['g']-np.interp(a,AL,GR)
    sl=np.array(sunvec(AZ,EL));q=np.stack([x,c[:,1]+J_['eye'][1]-J['g']-2.15,z],1);t=q@sl;far=np.linalg.norm(q-t[:,None]*sl,axis=1)          # and the last sun finds a way in: a gap in the leaves
    gap=(t>1.6)&(far<np.minimum(1.35+.035*t,4.))&(h>.9)
    lens=(np.sqrt((a-6.1)**2+(r-.35)**2+(h-1.1)**2)<1.25)&(h>.35)          # no leaf hangs before the lens when the shot begins
    return ~gap&~lens&~((np.abs(r)<.95)&(a>-22)&(a<5.0)&(h>.74)&(h<np.where(np.abs(a)<1.3,2.30,3.2))&((np.abs(a)>=1.3)|(not GROWN.search(NOW))&(np.abs(r/.95)**3+np.abs((h-1.52)/.78)**3<1)))
P=Place(CAP,kind,lift=8.,keep=keep);w=P.w
def Lo(a,r,h):return P.at((s_['x']+S_*a+C_*r,J['g']+h,s_['z']+C_*a-S_*r))          # a = metres out of the arch towards us, r = to our right, h = above its foot
SUN=sunvec(AZ,EL)
w.mood(dict(sun=SUN,sunc=(70.,29.5,19.5),sunr=.02,sky=(.80,.68,1.30),gnd=(.26,.17,.24),fogc=(.50,.25,.40),sig=.0015,fogh=.02,g=.45,skyglow=.03));w.S.spare[0]=.45;w.S.spare[1]=.5
P.light('d5e',8,2)
MIST=dict(y=7.9,h=1.5,k=.05,size=7.,sun=(1.1,.44,.42),amb=(.105,.050,.105),far=90.,deep=.008,reach=120.,v=(.4,.15))
kore=C.Cast(w,'kore_glide')
WARP=Clock(lambda s:1-.83*ease(.50,.88,s)+.95*ease(1.88,2.42,s));V_=17.;T0=WARP(1.34)
along=lambda t:(t-T0)*V_
def height(t):a=along(t);return float(np.interp(a,AL,cv2.GaussianBlur(GR.astype(np.float32).reshape(-1,1),(1,3),0).ravel()))*.92+1.52+.12*ease(WARP(1.5),WARP(2.4),t)
def body(t):return Lo(along(t),.0,height(t))
N_=760;A0=-12+17*Rn(N_,1);WHEN=A0/V_+T0
leafs=Flecks(w,(.95,.24,.40),n=N_,trans=.45)
def petals(t,eye):
    r=(Rn(N_,2)-.5)*(3.4+.25*np.abs(A0));H=4.2;u=np.mod(Rn(N_,3)*H-t*(.28+.3*Rn(N_,4)),H);h=u+.02;d=t-WHEN;q=np.maximum(d,0);k=np.where(d>0,np.exp(-((r*r+(h-1.65)**2)/1.9)),0);g=1-np.exp(-q*3)
    a=A0+k*(1-np.exp(-q*2.1))*(3.5+3.5*Rn(N_,9));r=r+.16*np.sin(t*1.7+Rn(N_,5)*9)+k*g*np.sign(r+1e-6)*(.25+.5*Rn(N_,6))+k*g*.35*np.sin(d*7+Rn(N_,8)*6);h=h+k*g*(.25+.55*(Rn(N_,7)-.35))+k*g*.3*np.cos(d*7+Rn(N_,8)*6)
    gr=np.interp(a,AL,GR);size=(.030+.022*Rn(N_,10))*np.minimum(1,(4.2-u)*2.5);size[h<.02]=0
    at=np.stack([s_['x']+S_*a+C_*r,J['g']+gr+h,s_['z']+C_*a-S_*r],1)+P.off;q=np.clip((np.linalg.norm(at-eye,axis=1)-.9)/1.1,0,1);size=size*q*q*(3-2*q);sp=1+5*k*g;ang=np.stack([Rn(N_,11)*6+t*(1.1+Rn(N_,12))+k*g*9,Rn(N_,13)*6+t*(Rn(N_,14)-.5)*3+k*g*4,Rn(N_,15)*6+t*(Rn(N_,16)-.5)*2.4],1);return leafs.put(at,size,ang)
def cam(s):
    d=6.3-1.6*ease(-.4,2.2,s);r=.35-.75*ease(.2,2.3,s);g=float(np.interp(d,AL,GR))
    return look(Lo(d,r,g+1.10+.12*ease(0,2.2,s)),Lo(-4.,0,1.95),hfov(50),roll=1.2*math.sin(s*2),near=.12,lens=.010,focus=float(np.interp(s,[.6,1.6,2.0],[6.2,4.6,4.6])))
SHUT=1/60
def paint(s,W,H,N):
    t,t1=WARP(s),WARP(s+SHUT);w.S.time=20+t;p0,p1=body(t),body(t1);yaw=math.pi-(180-s_['turn']/D2)*D2
    show=np.dot(p0-cam(s)[:3],cam(s)[9:12])>-1.2
    w.thing(0,*kore.at((t+1.15)*30,p0,yaw,pitch=.06,about=(0,0,0))) if show else w.thing(0)
    w.thing(1,*petals(t,cam(s)[:3]));c_=cam(s);w.lamps([(tuple(p0*.45+c_[:3]*.55+np.array([0,1.0,0])+c_[3:6]*-.7),.25,(4.6,3.0,3.8),0.)]);w.commit();c0=cam(s);x,z=P.pic(c0,W,H,N,2,2,1);z=crisp(P,z,c0);x=P.mist(x,z,c0,20+t,MIST);x=smear(P,x,z,c0,cam(s+SHUT),[(p0,(np.array([C_,0,-S_]),np.array([0,1.,0]),np.array([S_,0,C_])),(.92,.66,1.12),p1-p0)] if show else ())
    return grade2(x,1.0,sat=1.12,con=1.08,hi=(1.04,.95,1.04))
if __name__=='__main__':
    for k,s,file in frames('d5'):t=time.time();save(file,paint(s,W,H,N));print(k,'%.2f'%s,'%.1f s'%(time.time()-t),flush=True)
