from fstage import *
W,H,spp=map(int,sys.argv[1:4]);nf=int(sys.argv[4]) if len(sys.argv)>4 else 60
s=FStage('F',(0,0,1.80),(.36,2.2,1.93),30)
def base(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);r=np.hypot(x,y);f=1-ss(48,88,r);return ((fbm2(x/9+2,y/9,3,24)-.5)*.9+(fbm2(x/2.6,y/2.6,3,28)-.5)*.30+ss(10,34,np.abs(x))*1.2+ss(30,60,y)*1.5*(1-ss(62,88,r)))*f
s.ground=base;q=max(.45,W/2560);polar(lambda x,y:base(x,y)+(fbm2(x*1.4,y*1.4,4,30)-.5)*.11,(0,0),0,math.radians(50),1.2,90,int(1500*q),int(1100*q),MAT['snow'])
s.firs();p=(1.06,2.2)
# the post, with its arm across the picture
s.grp('L1');z=0.;b=B();log(b,(0,0,-.5),(0,0,2.62),.085,0,1,4,24);log(b,(.10,0,2.40),(-1.02,0,2.46),.050,0,1,5,18);log(b,(-.02,0,1.92),(-.44,0,2.42),.034,0,1,6,14);b.add(*tube([(-.70,0,2.44),(-.70,0,2.36),(-.70,.012,2.325),(-.70,0,2.30)],.007,10),2)
blob(b,(0,0,2.61),.16,.19,3,4,60,26);strip(b,[(.10,0,2.445),(-.5,0,2.475),(-1.02,0,2.50)],.125,.115,3,41,3,.35);icicles(b,(.0,0,2.36),(-1.0,0,2.415),15,4,5,.04,.20);icicles(b,(-.95,.01,2.41),(-1.02,.01,2.41),3,4,8,.05,.16)
o=b.obj('post',[MAT['oldwood'],MAT['endgrain'],MAT['iron'],MAT['snowt'],MAT['ice'] if 'ice' in MAT else MAT['icefall']]);o.location=(*p,z)
l=lantern('lan','L1',34,1.0);l.location=(p[0]-.70,p[1],z+1.965);l.rotation_euler=(0,0,.45);s.lamps.append(dict(g='L1',p=[p[0]-.70,p[1],z+1.955],post=[p[0],p[1],z]))
b=B();blob(b,(0,0,.165),.150,.165,0,5,80,40);blob(b,(.03,.0,.215),.10,.125,0,9,70,34)
for k in range(4):a=k/4*TAU+.78;blob(b,(math.cos(a)*.10,math.sin(a)*.10,-.128),.05,.025,0,k+3,20,8)
o=b.obj('lansnow',[MAT['snowt']]);o.location=l.location;o.rotation_euler=l.rotation_euler
s.grp('cabin');e=cabin('home',seed=12,glow='cabin',door='red',cur='red',lit=11);e.location=(-3.1,13.2,.05);e.rotation_euler=(0,0,math.radians(24))
s.grp('lamps');s.lamp((3.6,15.),math.pi,'lamps',150,seed=7);s.lamp((1.2,27.),math.pi,'lamps',170,seed=8)
for x,y,k,sc in[(5.6,10.5,1,.9),(-9,17,0,1.),(4.8,21,2,1.),(-1.,30,0,1.),(9,17,0,1.),(-5.4,27,2,1.),(2.6,9.4,5,.55)]:s.tree(x,y,k,None,sc)
s.forest(nf,(-40,40),(32,80),lambda x,y:abs(math.degrees(math.atan2(x-1.,y)))<5,25);mountains((0,0),11,86,5600,math.radians(56),0,760,na=700,nr=400,trees=900);s.sky(-58,34,.62)
_c=camera
def cam2(*a):
    c=_c(*a);c.data.dof.use_dof=True;c.data.dof.focus_distance=2.19;c.data.dof.aperture_fstop=.75;c.data.dof.aperture_blades=0;return c
import stage;stage.camera=cam2
if __name__=='__main__':s.render(W,H,spp)
