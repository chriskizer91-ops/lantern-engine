from fstage import *
W,H,spp=map(int,sys.argv[1:4]);nf=int(sys.argv[4]) if len(sys.argv)>4 else 260
PIT=4.6;s=FStage('K',(0,0,8.5),(0,10,8.5+10*math.tan(math.radians(PIT))),62)
shore=lambda x:22.6+1.5*np.sin(np.asarray(x,float)/7.5+.6)+.9*np.sin(np.asarray(x,float)/3.1)+np.asarray(x,float)**2*.0035
FAR=lambda x:81+3.5*np.sin(np.asarray(x,float)/13+1)+np.abs(np.asarray(x,float))*.05
CAB=[(-21,91,40,0),(-33,95,62,1),(-12.5,101,20,2),(3.5,92,-14,3),(24,93,-46,1),(14,104,-20,0),(36,97,-64,2),(-26,109,35,3),(28,110,-36,1),(-45,102,70,0),(49,104,-72,3),(-3,113,4,2),(-60,96,66,1),(62,97,-70,0)]
Q=(-7.,88.);CHP=(12.5,96.)
CHP=(-17.5,118.)
def base(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);sh=shore(x);n=(fbm2(x/7+3,y/7,4,34)-.5)
    near=2.1*(1-ss(1,sh-3.,y))+.55*(1-ss(sh-3.5,sh+.6,y))+n*.8*(1-ss(sh-7,sh-1,y))+ss(12,26,np.abs(x))*2.6*(1-ss(sh-2,sh+5,y));near=near-1.2*ss(sh-.7,sh+1.8,y)
    f=FAR(x);far=-1.2*(1-ss(f-1.5,f+1.,y))+ss(f-.5,f+3,y)*.7+ss(f,f+44,y)*7.5+ss(f+30,f+140,y)*16+(fbm2(x/22,y/22,4,8)-.5)*4*ss(f+4,f+30,y)+ss(45,120,np.abs(x))*9*ss(f,f+60,y)
    return np.where(y<50,near,far)
s.ground=base;CZ=[float(base(c[0],c[1])) for c in CAB]
def pads(x,y):
    z=base(x,y)
    for (a,b,_,_),c in zip(CAB,CZ):q=1-ss(4.5,8,np.hypot(x-a,y-b));z=z*(1-q)+q*c
    q=1-ss(6,10,np.hypot(x-CHP[0],y-CHP[1]));return z*(1-q)+q*float(base(*CHP))
s.ground=pads
r0=np.random.default_rng(4);PTH=[np.array([(-4.5,2.),(-5.4,8),(-4.,14),(-1.5,20)],float),np.array([(5.5,3),(6.2,9),(4.4,15),(5.5,20.5)],float),np.array([(-1.5,19.5),(-7,20),(-13,20.4)],float),np.array([(-1.5,19.5),(4,20.2),(11,21)],float)]
PR=np.concatenate([prints(P+np.array([a,b]),.6,.13,i*7+j) for i,P in enumerate(PTH) for j,(a,b) in enumerate([(0,0),(.4,.15),(-.42,-.1)])])
def fine(x,y):
    r=np.hypot(x,y);n=1-ss(24,46,r);d=np.full(np.shape(x),1e9)
    for P in PTH:d=np.minimum(d,pd(x,y,P))
    t=(1-ss(.5,1.3,d))*n;wr=np.sin((y*1.1+fbm2(x/2.2,y/2.2,3,40)*7)*1.9+x*.5);z=pads(x,y)+n*((fbm2(x*1.2,y*1.2,4,30)-.5)*.13+wr*.010)-t*.10+(1-n)*(fbm2(x*.6,y*.6,4,31)-.5)*.3*ss(82,90,y);return stamp(z,x,y,PR)
q=max(.45,W/2560);polar(fine,(0,0),0,math.radians(47),2.2,46,int(2100*q),int(1300*q),MAT['snow']);polar(pads,(0,0),0,math.radians(47),70,330,int(1300*q),int(900*q),MAT['snow'])
# the lake: dark clear ice, long cracks, drifts of snow blown across it
m,t,o=nodes('lake');P=pos(t);p=princ(t,o,Specular_IOR_Level=.75);mp=N(t,'Mapping');mp.inputs['Scale'].default_value=(.055,.11,1);t.links.new(P,mp.inputs['Vector']);n=noise(t,1.,7,.62,mp.outputs[0],.6);sn=ramp(t,n,[(.565,(0,0,0)),(.64,(1,1,1))]);nn=N(t,'TexNoise');nn.inputs['Scale'].default_value=.25;nn.inputs['Detail'].default_value=5;sc=N(t,'VectorMath',operation='SCALE');t.links.new(P,nn.inputs['Vector']);t.links.new(nn.outputs[1],sc.inputs[0]);sc.inputs['Scale'].default_value=5.
nv=N(t,'VectorMath',operation='ADD');t.links.new(P,nv.inputs[0]);t.links.new(sc.outputs[0],nv.inputs[1]);cr=N(t,'TexVoronoi',feature='DISTANCE_TO_EDGE');cr.inputs['Scale'].default_value=.105;t.links.new(nv.outputs[0],cr.inputs['Vector']);ck=ramp(t,cr.outputs[0],[(0,(1,1,1)),(.0042,(0,0,0))]);c=ramp(t,noise(t,.3,6,.6,P),[(.3,(.006,.022,.036)),(.7,(.018,.052,.070))]);c=mixc(t,ck,c,(.22,.33,.38));c=mixc(t,sn,c,(.78,.85,.93));t.links.new(c,p.inputs['Base Color'])
t.links.new(math_(t,'ADD',math_(t,'MULTIPLY',sn,.6),math_(t,'ADD',.10,math_(t,'MULTIPLY',ck,.2))),p.inputs['Roughness']);t.links.new(bump(t,math_(t,'ADD',math_(t,'MULTIPLY',noise(t,.9,3,.5,P),.6),math_(t,'MULTIPLY',sn,1.5)),.10,.05),p.inputs['Normal'])
a=np.linspace(-1,1,140);yy=np.exp(np.linspace(math.log(18),math.log(100),200));A,Y=np.meshgrid(a,yy,indexing='ij');mesh('ice',np.stack([A*Y*1.15,Y,np.zeros(A.shape)],-1).reshape(-1,3),grid(140,200)[:,::-1],MAT['lake'])
s.firs();s.grp('village');proto=[cabin('p%d'%i,glow='P',lit=26,**kw) for i,kw in enumerate([dict(seed=12,door='red',cur='cloth'),dict(seed=14,cur='red',W=6.0),dict(seed=17,door='door',cur='blue',W=5.8,D=6.4),dict(seed=21,cur='red',W=6.8,D=7.8)])];CHM=[]
for i,(x,y,rot,k) in enumerate(CAB):
    e=clone(proto[k],'village','P');sc=1.15;e.location=(x,y,CZ[i]);e.scale=(sc,)*3;t_=math.radians(rot);e.rotation_euler=(0,0,t_);hw,D=[(3.2,7.2),(3.,7.2),(2.9,6.4),(3.4,7.8)][k];lx,ly=hw*.52*sc,D*.62*sc;CHM.append([x+lx*math.cos(t_)-ly*math.sin(t_),y+lx*math.sin(t_)+ly*math.cos(t_),CZ[i]+7.05*sc,'village'])
for p in proto:
    for c in list(p.children):bpy.data.objects.remove(c)
s.extra['chim']=CHM;chapel((CHP[0],CHP[1],float(pads(*CHP))),math.radians(12),'village',lit=26)
s.grp('tree');greattree(s,Q[0],Q[1],0,1.0,'tree')
for i,x in enumerate((-39,-28,-15,2,9.5,18,30,42)):s.lamp((x,float(FAR(x))+2.4),-1.57+.3*(i%3-1),'village',380,2.9,seed=i+3)
# our side: lamps on the shore, a fire, and little lanterns set out across the ice
s.lamp((-5.2,20.2),.2,'lamps',300,seed=6);s.lamp((9.4,20.4),math.pi-.2,'lamps',300,seed=7)
s.grp('fire');fx,fy=-10.4,18.3;fz=float(pads(fx,fy));firepit((fx,fy,fz),'fire',900,6,1.35);s.lamps.append(dict(g='fire',p=[fx,fy,fz+.95],post=[fx,fy,fz]));s.obs.append([fx,fy,1.3])
s.grp('lamps');ICE=[]
for k in range(9):
    for sx in(-1,1):x=sx*(2.6+.10*k)+.25*math.sin(k*2.1+sx);y=28+5.9*k;l=lantern('il%d%d'%(k,sx),'lamps',60,2.2);l.location=(x,y,.34);ICE.append([x,y,.36])
s.extra['icelan']=ICE
# the crates the comets fly from
b=B();LX=[-26,-19.5,-13,-6.8,0,6.8,13,19.5,26];LY=[60-.012*x*x for x in LX]
for i,(x,y) in enumerate(zip(LX,LY)):
    b.add(*box((x,y,.16),(1.5,.8,.32)),0)
    for q in(-.5,-.17,.17,.5):b.add(*tube([(x+q,y,.2),(x+q*1.12,y,.72)],.085,9),1)
b.obj('crates',[MAT['oldwood'],MAT['iron']]);s.extra['racks']=[[x,y,.75] for x,y in zip(LX,LY)]
snowman((7.6,15.2,float(pads(7.6,15.2))-.05),.5,1.05,5);snowman((8.7,16.1,float(pads(8.7,16.1))-.05),.2,.62,8);sled((-4.9,14.6,float(pads(-4.9,14.6))),.7);fence([(12.5,18.6),(15.5,20.4),(19,21.4),(24,21.8)],pads,2)
for x,y,k,sc in[(-13.7,15.4,0,.98),(-18.8,20.5,1,1.),(-21,15,2,1.),(-9.6,11.2,5,.55),(15.0,16.2,1,1.02),(19.5,20.5,0,1.),(24,22,2,.95),(10.6,11.6,4,.42),(-25,23.5,4,1.),(27.5,25,4,1.05),(-17.3,21.9,5,.8),(18.2,22.2,5,.9)]:s.tree(x,y,k,None,sc)
AV=lambda x,y:y<float(FAR(x))+5 or any(math.hypot(x-c[0],y-c[1])<8.5 for c in CAB) or math.hypot(x-Q[0],y-Q[1])<9 or math.hypot(x-CHP[0],y-CHP[1])<10
s.forest(34,(-70,70),(84,124),AV,5,(0,3,4,1),6,(.55,.95));s.forest(nf,(-190,190),(112,300),lambda x,y:AV(x,y) or abs(x)>y*.80+6,9,(0,1,2,3),4.8,(.7,1.15))
def valley(x,y,d):az=np.degrees(np.arctan2(x,y));return ss(300,2700,d)*(1-.84*np.exp(-((az-3)/15.)**2))*(.75+.25*ss(8,30,np.abs(az)))
mountains((0,0),23,270,7600,math.radians(48),0,1050,valley,1300,760,5200,(12,20),14,1.35)
s.sky(-62,40,.50)
for g,az,el in(('fwl',-34,22),('fwc',1,27),('fwr',36,22)):s.soft(az,el,(1.,1.,1.),1.,7,g)
if __name__=='__main__':s.render(W,H,spp)
