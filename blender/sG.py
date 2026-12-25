from fstage import *
W,H,spp=map(int,sys.argv[1:4]);nf=int(sys.argv[4]) if len(sys.argv)>4 else 90
s=FStage('G',(0,0,1.62),(0,6.4,1.60),38);S0=(0.,3.9)
def base(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);r=np.hypot(x,y);f=1-ss(48,88,r);k=1-ss(7,13,np.hypot(x,(y-5)*.9));z=(fbm2(x/9+12,y/9,3,24)-.5)*1.1+(fbm2(x/2.6,y/2.6,3,28)-.5)*.30+ss(8,30,np.abs(x))*2.+ss(14,40,y)*2.*(1-ss(62,88,r));return (z*(1-k)+k*(fbm2(x/2,y/2,3,8)-.5)*.10)*f
s.ground=base;PR=np.concatenate([prints(np.array([(math.cos(a)*q,5.9+math.sin(a)*q*.8) for a in np.linspace(0,6.2,40)]),.45,.12,i) for i,q in enumerate((1.6,2.7,3.6))])
q=max(.45,W/2560);polar(lambda x,y:stamp(base(x,y)+(fbm2(x*1.4,y*1.4,4,30)-.5)*.09+(fbm2(x*7,y*7,3,31)-.5)*.02,x,y,PR),(0,0),0,math.radians(50),1.4,90,int(1900*q),int(1400*q),MAT['snow'])
s.firs();s.grp('fire');z=float(base(*S0))-.35;firepit((S0[0],S0[1],z),'fire',760,6,1.15);s.lamps.append(dict(g='fire',p=[S0[0],S0[1],z+.95],post=[S0[0],S0[1],z],fire=1))
for i,(x,y,h) in enumerate([(-6.2,9.6,2.5),(6.4,10.4,2.9),(-3.2,13.5,2.2),(3.6,14.2,2.0)]):sunstone((x,y,float(base(x,y))-.15),x*.05,h,24+i)
s.lamp((4.6,8.2),2.9,'lamps',150,seed=9);s.lamp((-7.6,13.0),.1,'lamps',150,seed=10)
for x,y,k,sc in[(-7.4,12.6,0,.95),(8.6,12.8,2,.95),(-4.6,17.5,1,1.),(5.2,18.5,0,1.),(0.6,21,2,1.),(-11,17,2,1.),(12.5,18,1,1.),(-1.6,16.6,5,.9),(9.5,8.6,4,.9),(-9.6,8.8,4,.8)]:s.tree(x,y,k,None,sc)
s.forest(nf,(-42,42),(22,80),lambda x,y:abs(math.degrees(math.atan2(x-1.,y)))<7,25);mountains((0,0),21,86,5600,math.radians(56),0,900,na=1000,nr=600,trees=2200);s.sky(-64,40,.55);s.soft(4,46,(1.,1.,1.),1.,16,'fw')
if __name__=='__main__':s.render(W,H,spp)
