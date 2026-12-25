from stage import *
W,H,spp=map(int,sys.argv[1:4]);nf=int(sys.argv[4]) if len(sys.argv)>4 else 120
s=Stage('B',(0,0,3.3),(0.3,12,3.15),57)
BR=np.array([(-20,40),(-13.5,31.5),(-8.6,24),(-4.6,18.6),(-1.4,14.0),(2.2,9.6),(5.6,5.4),(8.6,0),(11,-6)],float);U=np.array([.76,.65]);MID=np.array([-1.4,14.0]);A0=MID-U*3.1;A1=MID+U*3.1
PATH=np.array([(-9.5,1.5),(-7.6,5.0),(-5.4,9.4),tuple(A0),tuple(A1),(2.6,18.6),(4.2,22.5),(4.2,28),(1.8,35),(-1,44)],float)
from sA_util import pd
def base(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);r=np.hypot(x,y);f=1-ss(45,85,r);z=(fbm2(x/8+9,y/8,3,14)-.5)*1.5+(fbm2(x/2.4,y/2.4,3,18)-.5)*.36+ss(5,24,x)*1.1+ss(8,30,-x)*2.2+ss(26,60,y)*1.5*(1-ss(60,85,r));d=pd(x,y,PATH);k=1-ss(.45,1.35,d);z=z*(1-k*.7)-k*.14+.15*np.exp(-((d-1.42)/.36)**2)
    e=np.minimum(np.hypot(x-A0[0],y-A0[1]),np.hypot(x-A1[0],y-A1[1]));q=1-ss(1.2,3.4,e);z=z*(1-q)+q*.02;b=pd(x,y,BR);w=1.45+.35*(fbm2(x/2,y/2,2,50)-.5);c=1-ss(w,w+1.55,b);return (z*(1-c)+c*(-1.42))*f-(1-f)*0
ground=base;s.ground=base
PR=np.concatenate([prints(np.array([(-9.5,1.5),(-7.6,5.0),(-5.4,9.4),tuple(A0)])+np.array([a,b]),.6,.13,i) for i,(a,b) in enumerate([(0,0),(.27,.1),(-.26,0)])]+[prints(np.array([tuple(A1),(2.6,18.6),(4.2,22.5),(4.2,28),(1.8,35)])+np.array([a,b]),.6,.13,i+5) for i,(a,b) in enumerate([(0,0),(.27,.1)])]+[prints(np.array([(9,14),(6,17),(3.5,17.5)],float),.5,.05,20,.055)])
def fine(x,y):
    r=np.hypot(x,y);n=1-ss(16,40,r);b=pd(x,y,BR);n=n*ss(1.2,2.4,b);wr=np.sin((y*1.5+fbm2(x/1.6,y/1.6,3,40)*7)*2.2+x*.6);return stamp(base(x,y)+n*((fbm2(x*1.4,y*1.4,4,30)-.5)*.11+(fbm2(x*7,y*7,3,31)-.5)*.02+wr*.007),x,y,PR)
q=max(.45,W/2560);polar(fine,(0,0),0,math.radians(52),1.6,88,int(1900*q),int(1500*q),MAT['snow'])
# the frozen water
t=np.linspace(0,1,260);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(BR,axis=0),axis=1))];X=np.interp(t*L[-1],L,BR[:,0]);Y=np.interp(t*L[-1],L,BR[:,1]);dx=np.gradient(X);dy=np.gradient(Y);n=np.hypot(dx,dy);w=np.linspace(-2.6,2.6,30);V=np.stack([X[:,None]-dy[:,None]/n[:,None]*w,Y[:,None]+dx[:,None]/n[:,None]*w,np.full((260,30),-1.16)+(fbm2(X[:,None]*2+w,Y[:,None]*2,3,3)-.5)*.02],-1).reshape(-1,3);mesh('ice',V,grid(260,30),MAT['brook'])
s.firs();D=archbridge(A0,A1,2.35,.80,-1.22,1.78,3)
def walkz(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);a=(x-A0[0])*U[0]+(y-A0[1])*U[1];b=-(x-A0[0])*U[1]+(y-A0[1])*U[0];on=(a>-.8)&(a<7.0)&(np.abs(b)<1.25);return np.where(on,np.maximum(D['deck'](a)+.10,base(x,y)*0-9),base(x,y))
s.ground=base
V2=np.array([-U[1],U[0]]);q0=A0-U*.35+V2*-1.55;q1=A1+U*.35+V2*1.55
s.lamp((float(q0[0]),float(q0[1])),-.25,'L1',150,seed=4);s.lamp((float(q1[0]),float(q1[1])),math.atan2(-V2[1],-V2[0])+.3,'L2',150,seed=5)
s.grp('fire');f=(6.9,21.6);z=float(base(*f));sunstone((f[0]+.5,f[1]+1.35,z-.1),-.35,3.1,4,'fire',True);firepit((f[0],f[1],z+.02),'fire',520);s.lamps.append(dict(g='fire',p=[f[0],f[1],z+.7],post=[f[0],f[1],z],fire=1));s.obs+=[[f[0],f[1],1.15],[f[0]+.5,f[1]+1.4,.8]]
bigrocks([(-11.0,20.6,.7,2.7,2.1,2.2),(-13.6,25.4,1.8,3.4,2.8,3.2),(-6.2,25.6,.6,2.9,2.2,2.3),(-9.9,28.4,2.0,4.4,2.6,3.6),(-12.4,22.6,.4,1.6,1.3,1.5),(-7.6,22.6,-.4,1.3,1.1,1.1),(-4.0,24.6,.1,1.5,1.2,1.1),(-7.4,20.9,-.6,1.1,.9,.9),(-3.9,21.2,-.5,1.0,.9,.85),(9.9,24.4,.9,1.7,1.4,1.6),(4.7,9.4,-.75,.75,.65,.6),(.2,9.2,-.75,.8,.7,.62),(3.4,4.9,-.4,.9,.8,.7),(-4.3,15.4,-.8,.7,.6,.6)],9)
icefall((-9.1,24.6,-1.15),3.9,4.9,3,math.radians(28));icefall((-11.8,22.0,-.2),1.6,3.2,5,math.radians(45));icefall((-6.7,23.4,-1.1),1.3,2.5,6,math.radians(10))
wall([(-6.9,6.6),(-5.0,10.2),(-4.6,11.2)],base,.5,7);wall([(2.3,16.2),(4.0,18.6),(5.0,20)],base,.5,8)
for x,y,k,sc in[(-9.8,8.4,0,1.),(-13.5,12.5,2,1.),(-9.4,14.5,1,.95),(-15.5,19,0,1.1),(9.4,8.2,0,1.05),(8.4,13.0,3,.85),(13.0,14.0,2,1.),(12.6,20.5,1,1.),(16,27,2,1.),(9.6,29,0,1.),(13,34,0,1.),(-15,33,2,1.),(-9.5,35.5,0,1.),(-6.0,33.0,1,.9),(-3.2,27.2,5,1.),(.6,25.6,5,.9),(6.6,33.5,4,1.),(-6.9,16.2,5,.7),(8.0,15.6,5,.8),(-18,25,0,1.)]:s.tree(x,y,k,None,sc)
s.forest(nf,(-46,46),(32,80),lambda x,y:pd(np.array(x),np.array(y),PATH)<3.2 or abs(math.degrees(math.atan2(x-1.,y)))<11 or pd(np.array(x),np.array(y),BR)<4,15)
s.forest(24,(-22,22),(54,84),lambda x,y:abs(math.degrees(math.atan2(x-1.,y)))>14,18,(4,5,3),3.,(.7,1.1))
mountains((0,0),6,84,5600,math.radians(54),0,700,na=1100,nr=620,trees=2600);s.sky(48,38,.58)
s.ground=walkz;s.extra['path']=PATH.tolist();n=len(BR);s.extra['segs']=[[*(A0+V2*1.3).round(2).tolist(),*(A1+V2*1.3).round(2).tolist()],[*(A0-V2*1.3).round(2).tolist(),*(A1-V2*1.3).round(2).tolist()],[-6.9,6.6,-5,10.2],[2.3,16.2,5,20]];s.extra['water']=BR.tolist()
if __name__=='__main__':s.render(W,H,spp)
