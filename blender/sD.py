from stage import *
W,H,spp=map(int,sys.argv[1:4]);nf=int(sys.argv[4]) if len(sys.argv)>4 else 80
from sA_util import pd
s=Stage('D',(0,0,5.0),(0.,14,4.55),59)
S0=(2.2,17.5)
PATH=np.array([(-9.5,2.0),(-7.0,5.2),(-4.2,8.4),(-1.6,11.6),(.4,14.6),(1.4,16.0)],float);P2=np.array([(1.4,16),(-.8,19),(-4,20.5),(-8,20)],float)
def base(x,y):
    """a hilltop meadow that falls away to the valley"""
    x=np.asarray(x,float);y=np.asarray(y,float);r=np.hypot(x,y);z=(fbm2(x/9+33,y/9,3,34)-.5)*1.0+(fbm2(x/2.6,y/2.6,3,38)-.5)*.34+.95*np.exp(-(((x-S0[0])/6)**2+((y-S0[1])/5)**2))
    edge=25+3.5*np.sin(x*.16+1)+1.5*np.sin(x*.41);z=z+ss(12,30,-x)*1.8+ss(13,28,x)*2.2;z=z-np.clip(y-edge,0,None)**1.42*.32
    d=np.minimum(pd(x,y,PATH),pd(x,y,P2)+.1);k=1-ss(.45,1.35,d);z=z-k*.14+.14*np.exp(-((d-1.42)/.36)**2);return np.maximum(z,-118)
ground=base;s.ground=base
PR=np.concatenate([prints(P+np.array([a,b]),.6,.13,i*7+j) for i,P in enumerate((PATH,P2)) for j,(a,b) in enumerate([(0,0),(.3,.1),(-.28,.06)][:3-i])]+[prints(np.array([(9,12),(6,14.6),(4.2,19.5),(1,22)],float),.5,.05,20,.055)])
def fine(x,y):
    r=np.hypot(x,y);n=1-ss(18,40,r);wr=np.sin((y*1.5+fbm2(x/1.6,y/1.6,3,40)*7)*2.2+x*.6);return stamp(base(x,y)+n*((fbm2(x*1.4,y*1.4,4,30)-.5)*.11+(fbm2(x*7,y*7,3,31)-.5)*.02+wr*.009),x,y,PR)
q=max(.45,W/2560);polar(fine,(0,0),0,math.radians(54),1.6,60,int(1900*q),int(1450*q),MAT['snow'])
s.firs();s.grp('fire');z=float(base(*S0));sunstone((S0[0]+.25,S0[1]+1.7,z-.1),-.08,4.3,14,'fire',True);firepit((S0[0],S0[1],z+.02),'fire',760,6,1.25);s.lamps.append(dict(g='fire',p=[S0[0],S0[1],z+.9],post=[S0[0],S0[1],z],fire=1));s.obs+=[[S0[0],S0[1],1.4],[S0[0]+.3,S0[1]+1.8,1.]]
for i,a in enumerate((-2.25,-1.55,1.65,2.35)):  # smaller stones in a ring
    p=(S0[0]+math.sin(a*.8)*5.2,S0[1]+1.0+math.cos(a*.8)*2.6);sunstone((*p,float(base(*p))-.15),a*.3,1.7+.35*(i%2),20+i);s.obs.append([*p,.7])
s.lamp((-6.6,8.4),-.1,'L1',150,seed=9);s.lamp((-2.6,14.9),.0,'L2',150,seed=10)
# the valley: a village far below, all lit
VY=-118.
def valley(x,y,d):
    az=np.degrees(np.arctan2(x,y));return ss(1000,4200,d)*(1-.86*np.exp(-((az+9)/8.5)**2))*(.55+.45*ss(4,30,np.abs(az+9)))
h=mountains((0,0),21,46,7600,math.radians(56),0,1750,valley,1200,760,5200,(12,20),VY,1.45)
s.grp('village');b=B();sn=B();f=B();r=np.random.default_rng(5);C0=np.array([-70.,790.])
for i in range(46):
    a=r.random()*TAU;q=78*r.random()**.6;x=C0[0]+math.cos(a)*q*1.6;y=C0[1]+math.sin(a)*q*1.45;zz=float(h(np.array([x]),np.array([y]))[0]);R=rotz(r.random()*TAU);w,d,hh=9+4*r.random(),12+5*r.random(),4.4;V,F=box((0,0,hh/2-.6),(w,d,hh+1.2));b.add(V@R.T+np.array([x,y,zz]),F,0,.5)
    V=np.array([(-w/2-.5,-d/2-.4,hh-.2),(w/2+.5,-d/2-.4,hh-.2),(0,-d/2-.4,hh+5.2),(-w/2-.5,d/2+.4,hh-.2),(w/2+.5,d/2+.4,hh-.2),(0,d/2+.4,hh+5.2)]);F=np.array([[0,2,5,3],[1,4,5,2],[0,1,2,2],[3,5,4,4],[0,3,4,1]]);sn.add(V@R.T+np.array([x,y,zz]),F,0)
    for sx in(-1,1):
        for sy in(-1,1):
            for t in(-.25,.25):V,F=box((sx*(w/2+.03),t*d,2.4),(.05,2.0,1.8));f.add(V@R.T+np.array([x,y,zz]),F,0);V,F=box((t*w*.9,sy*(d/2+.03),2.4),(1.9,.05,1.8));f.add(V@R.T+np.array([x,y,zz]),F,0)
    l=light('POINT',(x+(R@np.array([w/2+3,0,0]))[0],y+(R@np.array([w/2+3,0,0]))[1],zz+3.),(1.,.55,.22),15000,1.6,'village');l.visible_camera=False
b.obj('vil',[MAT['oldwood']],False);sn.obj('vils',[MAT['snowt']],False);o=f.obj('vilg',[MAT['far']],False);o.lightgroup='village'
# lanterns strung along the road up from the village
f=B();Q=np.array([(-60,680),(40,720),(150,800),(230,930),(180,1080),(260,1240),(420,1330)],float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];t=np.arange(0,L[-1],24.)
for x,y in zip(np.interp(t,L,Q[:,0]),np.interp(t,L,Q[:,1])):
    zz=float(h(np.array([x]),np.array([y]))[0]);V,F=ico(1);f.add(V*.62+np.array([x,y,zz+2.4]),F,0);l=light('POINT',(x,y,zz+2.6),(1.,.55,.22),3200,.6,'village');l.visible_camera=False
for x,y,q in((-820,1900,2.6),(980,2250,3.),(-1350,3000,4.),(1750,3300,4.4)):  # fires on the far hills
    zz=float(h(np.array([x]),np.array([y]))[0]);V,F=ico(2);f.add(V*q*.8+np.array([x,y,zz+q]),F,0);l=light('POINT',(x,y,zz+q*3),(1.,.5,.18),150000,2.,'village');l.visible_camera=False
o=f.obj('road',[MAT['far']],False);o.lightgroup='village'
for x,y,k,sc in[(-10.6,7.4,0,.95),(-14,12.5,2,.95),(-12.0,18.5,1,1.),(-17,24,0,1.),(10.8,9.4,2,.9),(13.6,15.5,0,1.),(12.4,22,1,1.),(17.5,27,2,1.),(8.6,8.4,5,.7),(-8.6,13.6,5,.7),(9.6,25.5,4,.9),(-9.4,25.5,4,.9),(-6.5,6.0,5,.5)]:s.tree(x,y,k,None,sc)
s.forest(nf,(-50,50),(20,60),lambda x,y:abs(math.degrees(math.atan2(x,y)))<27 or y<abs(x)*.55,35,(0,1,2,3),3.4)
rocks([(-5.6,17.0,float(base(-5.6,17)),.55),(8.4,17.4,float(base(8.4,17.4)),.65),(7.4,13.0,float(base(7.4,13)),.42)])
s.sky(-50,40,.55)
# dawn
s.grp('dawn');a=math.radians(-9);e=math.radians(7.2);d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));o=light('SUN',(0,0,50),(1.,.52,.24),3.4,math.radians(1.0),'dawn');o.rotation_euler=d.to_track_quat('Z','Y').to_euler();s.extra['sun']=list(d)
for az,el,col,w in((-9,22,(1.,.50,.36),.38),(170,60,(.42,.50,.95),.34)):A=math.radians(az);E=math.radians(el);dd=Vector((math.sin(A)*math.cos(E),math.cos(A)*math.cos(E),math.sin(E)));o=light('SUN',(0,0,50),col,w,math.radians(85),'dawn');o.rotation_euler=dd.to_track_quat('Z','Y').to_euler()
s.extra['path']=PATH.tolist();s.extra['segs']=[[-14,23.5,14,23.5]]
if __name__=='__main__':s.render(W,H,spp)
