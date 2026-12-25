from fstage import *
W,H,spp=map(int,sys.argv[1:4]);nf=int(sys.argv[4]) if len(sys.argv)>4 else 120
from sA_util import pd
s=FStage('H',(-1.4,4.4,1.72),(0.9,20,6.6),58)
TREE=(-1.2,24.0);CH=(9.6,31.5)
PATH=np.array([(-8.5,2.5),(-5.6,6.0),(-2.2,10.5),(.6,14.0),(2.6,18.2),(3.9,22.6),(6.2,26.6)],float);P2=np.array([(.6,14.),(-4.0,16.8),(-6.6,21),(-6,27),(-2,30.5),(3,29.5),(4.4,25)],float);P3=np.array([(1.4,15.6),(5.2,14.2),(8.4,15.2)],float);P4=np.array([(-4.,16.8),(-8,17.2),(-10.5,18.2)],float);ALL=[PATH,P2,P3,P4]
H1=(9.6,17.6);H2=(-12.0,19.6);H3=(-11.5,34.5)
def base(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);r=np.hypot(x,y);f=1-ss(48,88,r);z=(fbm2(x/9+21,y/9,3,24)-.5)*.9+(fbm2(x/2.6,y/2.6,3,28)-.5)*.30+ss(14,34,np.abs(x))*1.4+ss(34,64,y)*1.6*(1-ss(62,88,r))
    k=1-ss(8,13,np.hypot((x-TREE[0])*.9,y-TREE[1]+2));z=z*(1-k*.75)
    for cx,cy,q in((*H1,5.),(*H2,5.),(*H3,5.),(CH[0],CH[1]+4,7.)):k=1-ss(q,q+4,np.hypot(x-cx,y-cy));z=z*(1-k)+k*.35
    d=np.full(np.shape(x),1e9)
    for P in ALL:d=np.minimum(d,pd(x,y,P))
    k=1-ss(.55,1.6,d);z=z*(1-k*.6)-k*.15+.13*np.exp(-((d-1.7)/.40)**2)*(.6+.8*fbm2(x/1.1,y/1.1,3,14));return z*f
ground=base;s.ground=base
PR=np.concatenate([prints(P+np.array([a,b]),.6,.13,i*7+j) for i,P in enumerate(ALL) for j,(a,b) in enumerate([(0,0),(.32,.12),(-.30,.05),(.1,-.3)][:4 if i<2 else 2])])
def fine(x,y):
    r=np.hypot(x,y);n=1-ss(18,42,r);wr=np.sin((y*1.5+fbm2(x/1.6,y/1.6,3,40)*7)*2.2+x*.6);return stamp(base(x,y)+n*((fbm2(x*1.4,y*1.4,4,30)-.5)*.11+(fbm2(x*7,y*7,3,31)-.5)*.02+wr*.006),x,y,PR)
q=max(.45,W/2560);polar(fine,(-1.4,4.4),0,math.radians(56),1.2,90,int(1900*q),int(1500*q),MAT['snow'])
s.firs();s.grp('tree');greattree(s,*TREE,0,.86,'tree')
s.obs[-1]=[TREE[0],TREE[1],2.3]
s.lamp((-6.9,12.6),.05,'lamps',150,seed=6);s.lamp((5.0,11.4),math.pi-.1,'lamps',150,seed=7);s.lamp((6.4,22.0),math.pi+.3,'lamps',150,seed=8)
s.grp('house')
for i,(c,rot,kw) in enumerate([((H1[0]-.8,H1[1]-2.6),-52,dict(seed=12,door='red',cur='cloth')),((H2[0]+2.6,H2[1]-1.4),60,dict(seed=14,cur='red',W=6.0)),((H3[0]+2.8,H3[1]-2.),50,dict(seed=17,door='door',cur='blue',W=5.8,D=6.4))]):
    e=cabin('h%d'%i,glow='house',lit=11,**kw);e.location=(c[0],c[1],.05);e.rotation_euler=(0,0,math.radians(rot))
s.grp('chapel');chapel((CH[0],CH[1],.0),math.radians(-24),'chapel',lit=11)
s.grp('tree');garland((-5.55,10.45,2.62),(-9.4,16.2,2.9),.5,'tree',7,3);garland((4.35,11.35,2.6),(6.0,14.6,2.8),.35,'tree',5,4);garland((-9.6,18.6,3.0),(-2.2,22.4,3.6),.7,'tree',8,5);garland((6.0,16.8,3.0),(-.2,22.2,3.6),.7,'tree',8,6)
# a well in the square, a bench, a snowman with the children's sled
b=B()
for k in range(5):
    for i in range(13):a=(i+.5*(k%2))/13*TAU;V,F=stone(700+k*20+i,3,10,.8);b.add((V*np.array([.24,.17,.12]))@rotz(a+np.pi/2).T+np.array([math.cos(a)*.82,math.sin(a)*.82,.08+k*.175]),F,0,.4)
for i in range(13):a=i/13*TAU;blob(b,(math.cos(a)*.82,math.sin(a)*.82,.93),.25,.15,1,i,14,6)
for sx in(-1,1):log(b,(sx*.95,0,-.3),(sx*.95,0,2.15),.065,2,3,sx+9,10)
log(b,(-1.05,0,1.55),(1.05,0,1.55),.07,2,3,31,10)
for sx in(-1,1):
    V,F=box((0,0,0),(2.5,.98,.05));b.add(V@rotx(-sx*.72).T+np.array([0,sx*.36,2.32]),F,4,.4)
for sx in(-1,1):
    U,Vv=np.meshgrid(np.linspace(0,1,70),np.linspace(0,1,24),indexing='ij');e=np.sqrt(np.clip(1-(1-np.clip(np.minimum(U,1-U)/.09,0,1))**2,0,1))*np.sqrt(np.clip(1-(1-np.clip((1-Vv)/.25,0,1))**2,0,1));y=Vv*.80;b.add(np.stack([(U-.5)*2.6,sx*y,2.70-y*.80+.20*e*(.8+.5*fbm2(U*6,Vv*3+sx,3,5))],-1).reshape(-1,3),grid(70,24)[:,::sx],1)
o=b.obj('well',[MAT['stone'],MAT['snowt'],MAT['oldwood'],MAT['endgrain'],MAT['plank']]);w0=(-5.9,13.6);o.location=(w0[0],w0[1],float(base(*w0)));o.rotation_euler=(0,0,.5)
snowman((4.3,18.6,float(base(4.9,19.0))-.05),-.35,1.05,5);snowman((5.9,19.5,float(base(5.9,19.5))-.05),-.6,.62,8);sled((-3.4,13.2,float(base(-3.4,13.2))),.9);woodpile((12.9,13.3,float(base(12.9,13.3))),-.9,2.4,6,3)
fence([(6.6,8.8),(8.8,10.6),(11.6,11.2),(15,10.8)],base,2);wall([(-8.0,8.2),(-9.8,11.0),(-10.4,13.6)],base,.6,4)
for x,y,k,sc in[(-9.4,7.0,1,1.),(-13.5,11.5,0,1.05),(-17,17,2,1.),(-18,25,0,1.),(-6.4,38,0,.95),(-16,31,2,1.),(11.6,8.8,1,1.),(14.8,13.6,0,1.),(17,20,2,1.),(18.5,28,0,1.),(3.2,38,1,1.),(-2.2,41,4,1.),(-7.6,28.4,5,.9),(20,35,2,1.)]:s.tree(x,y,k,None,sc)
s.forest(nf,(-48,48),(38,82),lambda x,y:abs(math.degrees(math.atan2(x+2.5,y)))<8 or math.hypot(x-CH[0],y-CH[1]-4)<9 or math.hypot(x-H3[0],y-H3[1])<7,25)
s.forest(24,(-20,20),(56,86),lambda x,y:abs(math.degrees(math.atan2(x+2.5,y)))>12,28,(4,5,3),3.,(.7,1.1))
mountains((0,0),11,86,5600,math.radians(56),0,760,na=1100,nr=620,trees=2600);s.sky(-70,42,.50);s.soft(6,44,(1.,1.,1.),1.,16,'fw')
s.extra['path']=PATH.tolist()
s.obs+=[[w0[0],w0[1],1.25],[4.9,19,.7],[5.9,19.5,.5],[-3.4,13.2,.7],[12.9,13.3,1.4]]
s.extra['segs']=[[6.6,8.8,8.8,10.6],[8.8,10.6,15,10.8],[-8,8.2,-9.8,11],[-9.8,11,-10.4,13.6],[5.6,18.8,9.4,11.8],[-7.6,22.2,-10.2,14.4],[5.2,30.5,10.8,25.6],[-6.8,35,-10.4,29.6]]
if __name__=='__main__':s.render(W,H,spp)
