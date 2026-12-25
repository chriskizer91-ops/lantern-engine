from fstage import *
W,H,spp=map(int,sys.argv[1:4]);nf=int(sys.argv[4]) if len(sys.argv)>4 else 300
s=FStage('E',(0,16,33),(0,110,22.5),56);s.HG=dict(x0=-60,y0=30,step=1.75,n=97)
Q=(0.,104.);K=np.array([84.,196.]);POND=(33.,86.)
PATH=np.array([(-20,34),(-13,52),(-5,72),(-1,90),(2,99),(10,112),(24,127),(43,142),(60,160),(74,180),(82,193)],float);P2=np.array([(-1,92),(-14,97),(-30,99),(-44,104)],float);P3=np.array([(1,99),(14,96),(26,103),(40,106)],float);P4=np.array([(0,108),(-6,122),(-3,140)],float);ALL=[PATH,P2,P3,P4]
CAB=[(-15,88,50,'w1'),(14,80,-45,'w1'),(-27,107,70,'w2'),(17,108,-72,'w2'),(-15,123,35,'w3'),(13,127,-28,'w3'),(-36,88,62,'w1'),(-42,113,75,'w3'),(32,118,-60,'w2'),(-31,132,40,'w2'),(36,139,-35,'w3'),(-21,70,58,'w2'),(19,62,-50,'w1'),(-52,99,80,'w1'),(50,108,-75,'w1'),(-8,146,10,'w3')]
def base(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);z=(fbm2(x/22+3,y/22,4,34)-.5)*4.2+(fbm2(x/6,y/6,3,38)-.5)*.7
    k=np.exp(-((x/52)**4+((y-104)/44)**4));z=z*(1-k*.8);z=z+15*(1-ss(14,52,y+np.abs(x)*.10))+ss(58,150,np.abs(x))*16*(fbm2(x/50+7,y/50,3,5)+.3);dk=np.hypot(x-K[0],y-K[1]);z=z+25*np.exp(-(dk/34)**2)*(1+0*x)
    e=np.hypot((x-POND[0])/14,(y-POND[1])/8.5);z=z*(1-(1-ss(.9,1.7,e)))+(1-ss(.9,1.7,e))*0.;z=z-(1-ss(.80,1.05,e))*1.0
    d=np.full(np.shape(x),1e9)
    for P in ALL:d=np.minimum(d,pd(x,y,P))
    k=1-ss(1.,2.6,d);return z-k*.35+.25*np.exp(-((d-2.6)/.7)**2)
ground=base;s.ground=base
CZ=[float(base(c[0],c[1])) for c in CAB]
def pads(x,y):
    z=base(x,y)
    for (a,b,_,_),c in zip(CAB,CZ):q=1-ss(4.5,8,np.hypot(x-a,y-b));z=z*(1-q)+q*c
    q=1-ss(8,13,np.hypot(x-2,y-158));return z*(1-q)+q*float(base(2,158))
s.ground=pads
def fine(x,y):
    r=np.hypot(x,y);wr=np.sin((y*.5+fbm2(x/5,y/5,3,40)*7)*1.6+x*.2);d=np.full(np.shape(x),1e9)
    for P in ALL:d=np.minimum(d,pd(x,y,P))
    t=(1-ss(.5,1.3,d));return pads(x,y)+(fbm2(x*.6,y*.6,4,30)-.5)*.34+wr*.035-t*(fbm2(x*2.4,y*2.4,3,9))*.18
q=max(.45,W/2560);polar(fine,(0,16),0,math.radians(47),14,440,int(2300*q),int(1700*q),MAT['snow'])
a=np.linspace(0,TAU,60);rr=np.linspace(0,1.12,12);A,R=np.meshgrid(a,rr,indexing='ij');mesh('ice',np.stack([POND[0]+np.cos(A)*R*14,POND[1]+np.sin(A)*R*8.5,np.full(A.shape,-.62)],-1).reshape(-1,3),grid(60,12),MAT['brook'])
s.firs();proto=[cabin('p%d'%i,glow='P',lit=26,**kw) for i,kw in enumerate([dict(seed=12,door='red',cur='cloth'),dict(seed=14,cur='red',W=6.0),dict(seed=17,door='door',cur='blue',W=5.8,D=6.4),dict(seed=21,cur='red',W=6.8,D=7.8)])]
CH=[]
for i,(x,y,rot,g) in enumerate(CAB):
    s.grp(g);e=clone(proto[i%4],g,'P');e.location=(x,y,CZ[i]);sc=1.12;e.scale=(sc,)*3;t=math.radians(rot);e.rotation_euler=(0,0,t);hw,D=[(3.2,7.2),(3.,7.2),(2.9,6.4),(3.4,7.8)][i%4];lx,ly=hw*.52*sc,D*.62*sc;CH.append([x+lx*math.cos(t)-ly*math.sin(t),y+lx*math.sin(t)+ly*math.cos(t),CZ[i]+7.05*sc,g])
for p in proto:
    for c in list(p.children):bpy.data.objects.remove(c)
s.extra['chim']=CH
s.grp('w4');chapel((2,153,float(pads(2.,158.))),math.radians(4),'w4',lit=26)
s.grp('tree');greattree(s,Q[0],Q[1]+1,0,.98,'tree')
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PATH,axis=0),axis=1))];at=lambda t:np.array([np.interp(t,L,PATH[:,0]),np.interp(t,L,PATH[:,1])])
for i,t in enumerate(np.arange(8,L[-1]-6,11.5)):
    p=at(t);u=at(t+1)-at(t-1);u/=np.linalg.norm(u);n=np.array([u[1],-u[0]])*(1 if i%2 else -1);p=p+n*2.1;s.lamp((float(p[0]),float(p[1])),math.atan2(-n[1],-n[0]),'lamps',330,2.9,seed=i+3)
for P in(P2,P3,P4):
    for f in(.35,.8):
        l2=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=f*l2[-1];s.lamp((float(np.interp(t,l2,P[:,0])+1.6),float(np.interp(t,l2,P[:,1])+1.6)),2.5,'lamps',330,2.9,seed=int(f*50))
s.grp('fire');z=float(pads(*K));sunstone((K[0]+.6,K[1]+3.,z-.2),-.35,8.0,14,'fire',True);firepit((K[0],K[1],z),'fire',5200,6,2.2);s.extra['beacon']=[float(K[0]),float(K[1]),z+1.6]
r=np.random.default_rng(8);AV=lambda x,y:min(float(pd(np.array(x),np.array(y),P)) for P in ALL)<4.5 or any(math.hypot(x-c[0],y-c[1])<8.5 for c in CAB) or math.hypot(x-Q[0],y-Q[1])<17 or math.hypot((x-POND[0])/1.5,y-POND[1])<13 or math.hypot(x-K[0],y-K[1])<17 or math.hypot(x-2,y-158)<12
s.forest(26,(-46,46),(62,140),AV,5,(0,3,4,1),6,(.6,1.))
s.forest(nf,(-190,190),(60,330),lambda x,y:AV(x,y) or (math.hypot(x/62,(y-106)/50)<1) or abs(x)>y*.78+6 or (y>112 and abs(math.degrees(math.atan2(x+4,y-100))+20)<10),9,(0,1,2,3),4.6,(.75,1.2))
for x,y,k,sc in[(-19,42,2,.95),(-26,50,0,1.),(-15.5,47,3,.8),(19.5,42,0,.95),(26,50,2,1.),(30,60,1,1.),(-34,62,1,1.),(15.6,47,4,1.)]:s.tree(x,y,k,None,sc)
def valley(x,y,d):
    az=np.degrees(np.arctan2(x,y-16));return ss(420,2600,d)*(1-.80*np.exp(-((az+20)/9)**2))
m,t,o=nodes('mount');p=princ(t,o,Roughness=.85,Specular_IOR_Level=.2);P_=pos(t);g=N(t,'NewGeometry');sx=N(t,'SeparateXYZ');t.links.new(g.outputs['Normal'],sx.inputs[0]);nn=noise(t,.022,9,.68,P_);k=math_(t,'ADD',sx.outputs[2],math_(t,'MULTIPLY',math_(t,'SUBTRACT',nn,.5),.70));f=ramp(t,k,[(.46,(0,0,0)),(.60,(1,1,1))]);rk=ramp(t,noise(t,.06,8,.7,P_),[(.3,(.05,.052,.06)),(.7,(.17,.17,.18))]);t.links.new(mixc(t,f,rk,(.80,.86,.94)),p.inputs['Base Color']);t.links.new(bump(t,noise(t,.09,8,.7,P_),.6,3.),p.inputs['Normal'])
mountains((0,16),17,430,7600,math.radians(50),0,760,valley,1300,760,5200,(12,20),0,1.25)
s.sky(-62,36,.55);s.extra['sun']=s.soft(-20,11.5,(1.,.47,.18),3.4,1.0,'sun');s.soft(-20,24,(1.,.46,.40),.34,80,'sun');s.soft(20,64,(.30,.46,1.),.55,120,'blue');s.soft(-100,24,(1.,.86,.66),2.6,1.2,'day');s.soft(6,42,(1.,1.,1.),1.,16,'fw')
s.extra['path']=PATH.tolist()
if __name__=='__main__':s.render(W,H,spp)
