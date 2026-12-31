"""P2 final: the wood of still 03 made ready to be photographed from further back: opens data/woods/woods_y.blend, plants what still 03 never shows (ground behind the old camera, the bare bank at the right, old limbs with wisteria over the right-hand trunk),
   adds the land behind, marks what sways and what is water, packs every picture into one file.
   python3 ../../heavy.py 5 2 -- python3 fscene.py   → data/parts/P2/f/woods.blend   (all a helper needs)"""
import bpy,sys,os,math,time,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path[:0]=[HERE,ROOT+'/scenes/woods',ROOT]
import way,place as P0,wood;from ground2 import ground as land,delta,stream,half,water,fbm;from place import normal,smooth
from grow import scatter,onto,mesh,tube,curve,grid
T0=time.time();D=ROOT+'/data/parts/P2/f/';os.makedirs(D,exist_ok=True);bpy.ops.wm.open_mainfile(filepath=ROOT+'/data/woods/woods_y.blend');rng=np.random.default_rng;pi=math.pi
for n_ in('land_near','land_far'):
    me=bpy.data.objects[n_].data;v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,2]-=delta(v[:,1])
    if n_=='land_far':k=np.clip((v[:,1]+30)/9,0,1);k=k*k*(3-2*k);b=v[:,1]<-20.9;v[b,2]=v[b,2]*k[b]+wood.height(v[b,0],v[b,1])*(1-k[b])
    me.vertices.foreach_set('co',v.ravel());me.update()
W_=bpy.data.collections['woods'];LIB={c.name[2:]:c for c in bpy.data.collections if c.name.startswith('P_')}
def zed(x,y):
    """the ground as it now is"""
    x,y=np.asarray(x,float),np.asarray(y,float);k=np.clip((y+30)/9,0,1);k=k*k*(3-2*k);a=land(x,y);return np.where(y<-20.9,a*k+wood.height(x,y)*(1-k),a)
ground=lambda x,y:np.stack([x,y,zed(x,y)],-1)
x=np.arange(-60,60.1,.25);y=np.arange(-75,-29.99,.25);X,Y=np.meshgrid(x,y,indexing='ij');c=np.stack([P0.mossy(X,Y),0*X,0*X],-1);mesh('land_back',np.stack([X,Y,wood.height(X,Y)],-1).reshape(-1,3),grid(len(x),len(y))[:,::-1],None,c.reshape(-1,3),bpy.data.materials['ground'],link=W_)
def put(name,part,p,rot,s,i):o=scatter(name,LIB[part],p,rot,s,i,W_);print(name,len(p));return o
spin=lambda n,k,t:(lambda r:np.stack([r.normal(0,1,n)*t,r.normal(0,1,n)*t,r.uniform(0,2*pi,n)],1))(rng(k))
EY=np.array([way.towood(way.at(t)['eye']) for t in np.arange(27.6,39.2,.2)]);HE=EY[:,2]-zed(EY[:,0],EY[:,1])
def free(x,y,gap,low=1.6):
    """nothing in the camera's way: `gap` metres from the lens, more freely where the camera is high"""
    return np.min(np.hypot(x[:,None]-EY[:,0],y[:,None]-EY[:,1])+3*np.clip(HE-low,0,9)[None],1)>gap
def spots(n,k,y0,y1,wide,cut,sc,gap=1.3):
    r=rng(k);y=r.uniform(y0,y1,n);x=r.uniform(-1,1,n)*wide(y);q=(np.abs(x-stream(y))>half(y)*1.15)&(fbm(x*sc,y*sc,k,3)>cut)&free(x,y,gap);return x[q],y[q]
w=lambda y:7+.35*np.abs(y+6)
x,y=spots(900,501,-28.,-2.5,w,.0,.5);n=len(x);put('p2_ferns','fern',ground(x,y)-[0,0,.02],spin(n,1,.12),rng(2).uniform(.6,1.3,n),rng(3).integers(0,4,n))
x,y=spots(2600,502,-28.,-3.,w,.0,.8);n=len(x);put('p2_herbs','herb',ground(x,y)-[0,0,.01],spin(n,4,.15),rng(5).uniform(.6,1.4,n),rng(6).integers(0,len(LIB['herb'].objects),n))
def leaves(name,n,k,y0,y1,x0,x1,s=(.7,1.3),far=1.):
    r=rng(k);y=r.uniform(y0,y1,n);x=x0(y)+(x1(y)-x0(y))*r.random(n);q=(np.abs(x-stream(y))>half(y))|(y<-15.5);x,y=x[q],y[q];n=len(x);p=ground(x,y);p[:,2]+=r.uniform(.004,.03,n)*far;put(name,'litter',p,onto(normal(x,y)+r.normal(0,.22,(n,3)),r.uniform(0,6.28,n)),r.uniform(*s,n),r.integers(0,len(LIB['litter'].objects),n))
leaves('p2_litter',26000,7,-24,-4.5,lambda y:-w(y),w)
# further back, where only the last photographs look: bigger tufts, fewer of them
w2=lambda y:14+.30*np.abs(y+26)
x,y=spots(1500,511,-62.,-24,w2,-.05,.35,2.2);n=len(x);put('p2_ferns2','fern',ground(x,y)-[0,0,.02],spin(n,12,.12),rng(13).uniform(.8,1.6,n),rng(14).integers(0,4,n))
x,y=spots(3600,512,-62.,-24.,w2,-.05,.5,2.);n=len(x);put('p2_herbs2','herb',ground(x,y)-[0,0,.01],spin(n,15,.15),rng(16).uniform(.9,1.9,n),rng(17).integers(0,len(LIB['herb'].objects),n))
leaves('p2_litter2',30000,18,-60,-23,lambda y:-w2(y),w2,(1.1,2.0),2.)
# to the sides, where the last photographs see far: tufts, ferns and leaves among my own bushes
r=rng(521);n=6500;x=r.choice([-1,1],n)*(9+33*r.random(n)**.8);y=r.uniform(-34,26,n);q=(fbm(x*.33,y*.33,522,3)>-.10)&(np.abs(x-stream(y))>half(y)*1.6);x,y=x[q],y[q];n=len(x);put('p2_herbs5','herb',ground(x,y)-[0,0,.01],spin(n,523,.15),r.uniform(1.,2.3,n),r.integers(0,len(LIB['herb'].objects),n))
n=2200;x=r.choice([-1,1],n)*(8+34*r.random(n)**.8);y=r.uniform(-34,26,n);q=fbm(x*.27,y*.27,524,3)>-.08;x,y=x[q],y[q];n=len(x);put('p2_ferns5','fern',ground(x,y)-[0,0,.02],spin(n,525,.14),r.uniform(.8,1.8,n),r.integers(0,4,n))
# the brook ends behind the camera of 03: stones, leaves and ferns where its water stops
r=rng(514);n=46;y=r.uniform(-16.5,-10.5,n);y[:14]=-13.9+r.normal(0,.25,14);x=stream(y)+r.normal(0,.75,n);x[:14]=5.6+np.linspace(-1.5,1.5,14);z=r.lognormal(-1.0,.45,n).clip(.2,1.0);z[:14]=r.uniform(.5,.95,14);p=ground(x,y);p[:,2]=np.maximum(p[:,2],water(y)-.12)-z*.10;put('p2_stones','stone',p,spin(n,515,.3),np.stack([z*r.uniform(.8,1.3,n),z*r.uniform(.8,1.2,n),z*r.uniform(.55,.95,n)],1),r.integers(0,len(LIB['stone'].objects),n))
n=60;y=r.uniform(-18,-13.2,n);x=stream(y)+r.normal(0,1.1,n);p=ground(x,y);p[:,2]=np.maximum(p[:,2],water(y)-.02)-.02;put('p2_ferns4','fern',p,spin(n,516,.15),r.uniform(.7,1.4,n),r.integers(0,4,n))
sys.path.append(ROOT+'/parts/P1');from woodscene import brook;brook()                                       # P1's stones and leaves in the pool: the same brook on both sides of the handoff
# the bank at the right, which was bare smooth moss: sorrel, grass, moss, leaves, ferns, in patches
bx=lambda y:np.maximum(stream(y)+half(y)*1.3,2.);
def bank(n,k,cut,sc,y0=-16.,y1=6.,wide=15.,gap=1.3):
    r=rng(k);y=r.uniform(y0,y1,n);x=bx(y)+(wide-bx(y))*r.random(n);q=(fbm(x*sc,y*sc,k,4)>cut)&free(x,y,gap)&(np.hypot(x-4.55,y-4.6)>1.1);return x[q],y[q]
x,y=bank(5200,601,.02,.55);n=len(x);put('p2_sorrel','sorrel',ground(x,y)-[0,0,.006],spin(n,22,.12),rng(23).uniform(.8,1.7,n),rng(24).integers(0,len(LIB['sorrel'].objects),n))
x,y=bank(2600,602,.03,.7);n=len(x);put('p2_grass','grass',ground(x,y)-[0,0,.01],spin(n,25,.12),rng(26).uniform(.5,1.1,n),rng(27).integers(0,len(LIB['grass'].objects),n))
x,y=bank(1500,603,.05,.45);n=len(x);put('p2_herbs3','herb',ground(x,y)-[0,0,.01],spin(n,28,.15),rng(29).uniform(.5,1.2,n),rng(30).integers(0,len(LIB['herb'].objects),n))
x,y=bank(300,604,.0,.4);n=len(x);put('p2_ferns3','fern',ground(x,y)-[0,0,.02],spin(n,31,.12),rng(32).uniform(.5,1.2,n),rng(33).integers(0,4,n))
x,y=bank(7000,605,-.06,.6);n=len(x);put('p2_moss','moss',ground(x,y)-[0,0,.012],onto(normal(x,y),rng(34).uniform(0,6.28,n)),rng(35).uniform(.6,1.5,n),rng(36).integers(0,6,n))
leaves('p2_litter3',9000,37,-16,6,bx,lambda y:15+0*y)
x,y=bank(60,606,-.1,.5);n=len(x);put('p2_twigs','twig',ground(x,y)+[0,0,.01],spin(n,38,.08),rng(39).uniform(.5,1.,n),rng(40).integers(0,3,n))
# old limbs with wisteria over the right-hand trunk: from further back one sees that the ones of still 03 end in nothing
STEM=bpy.data.materials['stem'];A,B,C_,D_=[],[],[],[];a2,b2,c2,d2=[],[],[],[];VV=[];FF=[];nn=0
def add(v,f):
    global nn
    VV.append(v);FF.append(f+nn);nn+=len(v)
def drape(P,n,seed,drop,thick,leafs=.75):
    r=rng(seed);c=curve(P,60);c=c+np.cumsum(r.normal(0,.018,(60,3)),0);v,f,u=tube(c,thick*np.linspace(1,.12,60)**.8*(1+.10*np.sin(np.arange(60)*.6)),9);add(v,f)
    for k in range(3+len(P)*2):                                                                         # side branches, forking off and thinning out
        t=r.uniform(.25,.98);q=c[int(t*59)];a=r.uniform(0,6.28);l=r.uniform(.7,2.)*(1.1-t*.5);e=q+[math.cos(a)*l,math.sin(a)*l,r.uniform(-.35,.45)*l];s=curve([q,(q+e)/2+r.normal(0,.12,3)+[0,0,.10*l],e],22);v,f,u=tube(s,thick*.35*np.linspace(1,.12,22),6);add(v,f)
        m=int(n*.10)+2
        for _ in range(m):hang(s[r.integers(3,22)],r,drop,leafs)
        for _ in range(int(l*16)):leafy(s[r.integers(4,22)],r)
    for _ in range(n):hang(c[int(r.beta(1.6,1.)*59)],r,drop,leafs)
    for _ in range(n):leafy(c[int(r.beta(1.6,1.)*59)],r)
def leafy(q,r):a2.append(q+r.normal(0,.10,3));b2.append([r.normal(0,.35),r.uniform(-.7,.3),r.uniform(0,6.28)]);c2.append(r.uniform(.9,1.5));d2.append(r.integers(4))
def hang(q,r,drop,leafs):
    q=q+np.array([r.normal(0,.10),r.normal(0,.14),0]);l=r.uniform(*drop)*(.4+.8*r.random());m=max(5,int(l/.07));e=q+[r.normal(0,.10),r.normal(0,.10),-l];h=curve([q,(q+e)/2+[r.normal(0,.05),r.normal(0,.05),0],e],m);v,f,u=tube(h,np.linspace(.0035,.0012,m),4);add(v,f)
    for i in range(1,m):
        if r.random()<.50*(.45+i/m) or i==m-1:A.append(h[i]);B.append([r.normal(0,.16),r.normal(0,.16),r.uniform(0,6.28)]);C_.append(r.uniform(.75,1.25));D_.append(r.integers(6))
        if r.random()<leafs*(1.1-.8*i/m):a2.append(h[i]);b2.append([r.normal(0,.3),r.uniform(-.2,.7),r.uniform(0,6.28)]);c2.append(r.uniform(.8,1.3));d2.append(r.integers(4))
o_=np.array([4.68,4.6,0.])
for k,(z0,az,l,z1,n) in enumerate(((3.9,-165,3.6,4.15,24),(4.35,-60,3.0,4.9,26),(4.6,-125,2.6,5.3,26),(5.1,170,3.8,5.6,34),(5.4,-20,3.4,5.9,30),(5.9,-95,3.0,6.6,30),(6.5,150,3.2,7.2,30),(6.9,-40,3.2,7.6,28),(7.6,-150,2.8,8.5,26),(8.4,60,2.6,9.4,20),(8.9,-100,2.4,10.,20))):
    a=math.radians(az);d=np.array([math.cos(a),math.sin(a),0]);p0=o_+[.03*z0,0,z0]+d*.45;drape([p0,p0+d*l*.35+[0,0,(z1-z0)*.75],p0+d*l*.72+[0,0,(z1-z0)*1.0],p0+d*l+[0,0,(z1-z0)*.80-.15]],n,700+k,(.35,1.5),.055)
for k,(x0,y0,z0,az,l,z1,n) in enumerate(((-4.75,5.8,4.3,-120,2.4,4.9,9),(-4.8,5.8,5.4,-30,2.8,6.1,10),(-4.8,5.9,6.4,-150,2.6,7.0,9),(-.1,9.2,5.2,-80,2.6,5.7,14),(-.1,9.2,6.4,-160,2.6,7.1,14))):
    a=math.radians(az);d=np.array([math.cos(a),math.sin(a),0]);p0=np.array([x0,y0,z0])+d*.40;drape([p0,p0+d*l*.35+[0,0,(z1-z0)*.75],p0+d*l*.72+[0,0,(z1-z0)*1.0],p0+d*l+[0,0,(z1-z0)*.8-.12]],n,730+k,(.3,1.2),.042,.9)
new=[mesh('p2_limbs',np.concatenate(VV),np.concatenate(FF),np.zeros((nn,2)),np.tile([[.075,.060,.048]],(nn,1)),STEM,link=W_),put('p2_wist','wist',np.array(A),np.array(B),np.array(C_),np.array(D_)),put('p2_wistleaf','wistleaf',np.array(a2),np.array(b2),np.array(c2),np.array(d2))]
for o in new:o.visible_shadow=False                                                                      # the light in the wood stays that of still 03
# what sways (1: herbs and leaves, 2: hanging flowers) and what is water (9)
for m in bpy.data.materials:m.pass_index={**{k:1 for k in('fern','fir','rhodo','shrub1','shrub4','nettle','celandine','weed','sorrel','grass','wleaf','hleaf','honey','honey_hero')},'wist':2,'water':9}.get(m.name,0)
for o in bpy.data.objects:
    if o.type=='CAMERA':bpy.data.objects.remove(o)
bpy.context.view_layer.use_pass_material_index=True
bpy.ops.outliner.orphans_purge(do_recursive=True) if 0 else None
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0;f=D+'woods.blend';bpy.ops.wm.save_as_mainfile(filepath=f,compress=True);print('saved',os.path.getsize(f)/1e6,'MB',round(time.time()-T0,1),'s')
