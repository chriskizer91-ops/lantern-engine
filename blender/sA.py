from stage import *
W,H,spp=map(int,sys.argv[1:4])
s=Stage('A',(0,0,3.0),(0.2,12,3.25),57)
PATH=np.array([(-7.5,2.2),(-5.2,5.0),(-2.8,7.6),(-.4,10.2),(1.4,13.2),(1.7,16.6),(.5,20.5),(-2.6,25),(-6.2,30),(-8,37),(-6,46)],float)
SPUR=np.array([(1.6,14.4),(3.4,15.3),(5.3,15.9)],float)
def pd(x,y,P):
    d=np.full(np.shape(x),1e9)
    for a,b in zip(P[:-1],P[1:]):
        v=b-a;t=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/(v@v),0,1);d=np.minimum(d,np.hypot(x-a[0]-v[0]*t,y-a[1]-v[1]*t))
    return d
CAB=(8.3,18.2);CAB2=(-12.5,26.5)
def base(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);r=np.hypot(x,y);f=1-ss(45,85,r);z=(fbm2(x/9+3,y/9,3,4)-.5)*1.3+(fbm2(x/2.6,y/2.6,3,8)-.5)*.34;z=z+ss(6,26,np.abs(x+1))*.9+ss(26,60,y)*1.2*(1-ss(60,85,r))
    for cx,cy,q in((*CAB,4.6),(*CAB2,4.6)):k=1-ss(q,q+4.5,np.hypot(x-cx,y-cy));z=z*(1-k)+k*.42
    d=np.minimum(pd(x,y,PATH),pd(x,y,SPUR)+.25);k=1-ss(.45,1.35,d);z=z*(1-k*.65)-k*.17+.16*np.exp(-((d-1.42)/.36)**2)*(.6+.8*fbm2(x/1.1,y/1.1,3,14))
    return z*f
PR=np.concatenate([prints(PATH+np.array([a,b]),.60,.13,i) for i,(a,b) in enumerate([(.0,0),(.28,.1),(-.27,.05)])]+[prints(SPUR+np.array([0,a]),.58,.13,9+i) for i,a in enumerate((0,.2))]+[prints(np.array([(-9,9),(-5,11.5),(-2,16),(-5,22)],float),.5,.05,20,.055)])
def ground(x,y):return base(x,y)
s.ground=ground
def fine(x,y):
    r=np.hypot(x,y);n=1-ss(16,40,r);wr=np.sin((y*1.5+fbm2(x/1.6,y/1.6,3,40)*7)*2.2+x*.6);return stamp(ground(x,y)+n*((fbm2(x*1.4,y*1.4,4,30)-.5)*.11+(fbm2(x*7,y*7,3,31)-.5)*.020+wr*.007*fbm2(x/3,y/3,2,41)),x,y,PR)
q=W/2560;polar(fine,(0,0),0,math.radians(52),1.6,88,int(1900*max(.45,q)),int(1500*max(.45,q)),MAT['snow'])
s.firs()
s.lamp((-4.35,8.3),.25,'L1',150,seed=1);s.lamp((3.05,11.6),math.pi-.2,'L2',150,seed=2);s.lamp((-1.35,20.6),.1,'L3',150,seed=3)
s.grp('cabin');e=cabin('home',seed=2,glow='cabin',lit=11);e.location=(CAB[0]-1.9,CAB[1]-2.6,.10);e.rotation_euler=(0,0,math.radians(-34))
s.grp('cab2');e=cabin('home2',W=5.6,D=6.2,Hw=2.4,rise=2.7,seed=5,glow='cab2',door='red',cur='blue',lit=11);e.location=(CAB2[0]+1.6,CAB2[1]-2.4,.10);e.rotation_euler=(0,0,math.radians(38))
fence([(4.6,9.6),(5.6,12.0),(8.2,13.0),(11.5,13.2),(15,12.6)],ground,2);fence([(-6.9,8.6),(-8.6,11.4),(-9.4,15.5),(-9.9,19)],ground,3);wall([(-3.4,12.6),(-4.4,15.5),(-4.9,18.6)],ground,.62,4)
woodpile((12.7,16.4,float(ground(12.7,16.4))),-.75,2.4,6,3)
rocks([(-6.6,6.3,float(ground(-6.6,6.3)),.62),(-7.3,7.0,float(ground(-7.3,7.0)),.38),(4.2,18.9,.1,.40),(5.9,8.2,float(ground(5.9,8.2)),.5)])
for x,y,k,sc in[(-8.6,6.4,0,1.),(-11.5,10.5,2,1.),(-7.7,13.6,4,.9),(-14.5,16,0,1.1),(9.6,9.4,1,1.),(13.6,13.5,2,1.),(15.5,20,0,1.05),(7.3,8.6,5,.62),(5.0,27.5,4,1.),(9.4,31,0,1.),(14,28.5,2,1.),(-5.6,21.8,5,1.),(-17,23,2,1.),(1.5,37,5,1.2),(4.6,41,4,1.),(-13,34,2,1.),(-8.4,14.6,5,.6)]:s.tree(x,y,k,None,sc)
s.forest(int(sys.argv[4]) if len(sys.argv)>4 else 110,(-46,46),(30,78),lambda x,y:pd(np.array(x),np.array(y),PATH)<3.4 or abs(math.degrees(math.atan2(x+1.5,y)))<13 or math.hypot(x-CAB2[0],y-CAB2[1])<8)
s.forest(26,(-22,22),(56,84),lambda x,y:abs(math.degrees(math.atan2(x+1.5,y)))>15,8,(4,5,3),3.,(.7,1.1))
mountains((0,0),3,84,5600,math.radians(54),0,640,na=1100,nr=620,trees=2600)
s.sky(-62,40,.62)
snowman((5.1,10.9,float(ground(5.1,10.9))-.05),-.5,1.,3);sled((-1.0,14.9,float(ground(-1.0,14.9))+.0),2.5,0.)
s.obs+=[[5.1,10.9,.65],[-1.,14.9,.7],[12.7,16.4,1.4],[-6.6,6.3,.7],[-7.3,7,.5],[5.9,8.2,.6],[4.2,18.9,.5]]
s.extra['segs']=[[4.6,9.6,5.6,12],[5.6,12,8.2,13],[8.2,13,11.5,13.2],[-6.9,8.6,-8.6,11.4],[-8.6,11.4,-9.4,15.5],[-9.4,15.5,-9.9,19],[-3.4,12.6,-4.4,15.5],[-4.4,15.5,-4.9,18.6],[1.9,17.7,9.1,12.9]]
s.extra['path']=PATH.tolist();s.extra['spur']=SPUR.tolist()
if __name__=='__main__':s.render(W,H,spp)
