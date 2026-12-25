import sys;sys.path.insert(0,'.')
from lib import *
import pickle
clip=sys.argv[1]  # walk / idle / reach
s=reset();FPS=24;s.render.fps=FPS
T=24 if clip=='walk' else 72;CY=5 if clip=='walk' else 2;NF=T*CY
S=lambda a:math.sin(a)
def pose(f):
    ph=f/24*TAU if clip=='walk' else 0;br=S(f/72*TAU);P={}
    w=1 if clip=='walk' else 0
    bob=w*.022*math.cos(ph*2)+(.004*br);sway=w*.018*S(ph);P['root']=np.array([sway,0,bob]);lean=.055*w
    hip=.80+bob;P['legs']=[]
    for sd,o in((1,0),(-1,math.pi)):
        a=.46*S(ph+o)*w;k=(.95*max(0,math.cos(ph+o))**1.3+.10)*w+.03;h=np.array([sd*.085+sway,0,hip]);kn=h+.40*np.array([0,S(a),-math.cos(a)]);an=kn+.37*np.array([0,S(a-k),-math.cos(a-k)]);P['legs'].append((h,kn,an,a-k*.55))
    sh=1.235+bob
    def arm(sd,hand,el):return(np.array([sd*.185+sway,lean*.5,sh]),el,hand)
    if clip=='reach':rh=np.array([.20,.50,1.50]);re=np.array([.27,.30,1.27])
    else:rh=np.array([.215+sway,.40+.025*w*S(ph),.99+bob+.012*w*S(ph*2+1)]);re=np.array([.285+sway,.12,.985+bob])
    lh=np.array([-.255+sway*.5,.33+.10*w*S(ph+math.pi*.0),1.02+bob*.5]);le=np.array([-.30+sway,.10,1.00+bob])
    P['arms']=[arm(1,rh,re),arm(-1,lh,le)];P['lean']=lean;P['head']=np.array([sway*1.1,.035+lean*.9,1.455+bob]);P['nod']=.05*w*S(ph*2)+.03*br;P['hands']=(rh,lh);return P
def capsule(name,r0,r1):
    V,F=ico(3);o=mesh(name,V,F,None);o.data.name=name;o['r']=(r0,r1);return o
def setcap(o,a,b,r0,r1,f):
    d=b-a;L=np.linalg.norm(d);z=d/(L+1e-9);x=np.cross([0,1,.01],z);x/=np.linalg.norm(x);y=np.cross(z,x);M=Matrix([[x[0],y[0],z[0],(a[0]+b[0])/2],[x[1],y[1],z[1],(a[1]+b[1])/2],[x[2],y[2],z[2],(a[2]+b[2])/2],[0,0,0,1]]);o.matrix_world=M@Matrix.Diagonal((r0,r0,L/2+r0*.8,1));o.rotation_mode='QUATERNION'
    for k in('location','rotation_quaternion','scale'):o.keyframe_insert(k,frame=f)
cols={}
for n in('torso','hips','ua0','fa0','ua1','fa1','th0','sh0','th1','sh1'):cols[n]=capsule(n,.1,.1)
for f in range(-10,NF+2):
    P=pose(f);r=P['root'];ln=P['lean'];b=np.array([r[0],0,r[2]])
    setcap(cols['torso'],b+np.array([0,.0,.92]),b+np.array([0,ln,1.20]),.150,.15,f);setcap(cols['hips'],b+np.array([0,0,.66]),b+np.array([0,0,.90]),.150,.15,f)
    for i,(h,kn,an,_) in enumerate(P['legs']):setcap(cols['th%d'%i],h,kn,.098,.09,f);setcap(cols['sh%d'%i],kn,an,.080,.07,f)
    for i,(a,e,h) in enumerate(P['arms']):setcap(cols['ua%d'%i],a,e,.070,.06,f);setcap(cols['fa%d'%i],e,h+(e-h)*.25,.058,.05,f)
for o in cols.values():m=o.modifiers.new('c','COLLISION');o.collision.thickness_outer=.012;o.collision.cloth_friction=8;o.collision.damping=.5
# the cloak: open at the front, cut wide so it falls into folds
NA,NZ=96,48;op=math.radians(27);th=np.linspace(op,TAU-op,NA);t=np.linspace(0,1,NZ);TH,TT=np.meshgrid(th,t,indexing='ij')
z=1.335-1.215*TT;R=np.interp(TT,[0,.05,.12,.30,1.],[.105,.165,.232,.300,.470]);fold=np.sin(TH*9+.6)*.55+np.sin(TH*14+2.1)*.45;R=R*(1+fold*.085*ss(.10,.55,TT));X=np.sin(TH)*R*1.04;Y=np.cos(TH)*R*np.interp(TT,[0,.2,1],[.86,.86,.95])-.01*TT
V=np.stack([X,Y,z],-1).reshape(-1,3);F=grid(NA,NZ);c=mesh('cloak',V,F,None);vg=c.vertex_groups.new(name='pin')
pin=np.clip(1-(TT-.055)/.05,0,1).reshape(-1)
for i,w in enumerate(pin):
    if w>0:vg.add([i],float(w),'REPLACE')
e=bpy.data.objects.new('e',None);s.collection.objects.link(e)
for f in range(-10,NF+2):r=pose(f)['root'];e.location=(r[0],pose(f)['lean']*.95,r[2]);e.keyframe_insert('location',frame=f)
h=c.modifiers.new('hook','HOOK');h.object=e;h.vertex_group='pin'
bpy.context.view_layer.update();h.matrix_inverse=Matrix.Identity(4)
m=c.modifiers.new('cloth','CLOTH');q=m.settings;q.quality=11;q.mass=.30;q.air_damping=2.4;q.tension_stiffness=40;q.compression_stiffness=30;q.shear_stiffness=14;q.bending_stiffness=4.;q.tension_damping=14;q.compression_damping=14;q.shear_damping=10;q.bending_damping=3.;q.vertex_group_mass='pin';q.pin_stiffness=1
m.collision_settings.collision_quality=4;m.collision_settings.distance_min=.010;m.collision_settings.use_self_collision=False;m.point_cache.frame_start=-10;m.point_cache.frame_end=NF+1
bpy.ops.object.effector_add(type='WIND',location=(0,3,.8),rotation=(math.radians(90),0,0));w=bpy.context.object;w.field.strength={'walk':105,'idle':26,'reach':20}[clip];w.field.flow=0;w.field.noise=0
if clip!='walk':
    for f in range(-10,NF+2,6):w.field.strength=22+16*S(f/72*TAU);w.field.keyframe_insert('strength',frame=f)
fr={};t0=time.time()
for f in range(-10,NF+1):
    s.frame_set(f);d=bpy.context.evaluated_depsgraph_get();me=c.evaluated_get(d).data
    if f>=NF-2*T:v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);fr[f-(NF-T)]=v.reshape(-1,3)
print(clip,'sim',round(time.time()-t0,1),'s',len(fr))
O=[]
for i in range(T):w=ss(.35,1.,np.array([i/T]))[0];O.append(fr[i]*(1-w)+fr[i-T]*w)
A=np.stack(O).reshape(T,NA,NZ,3)
def sm(A,k):  # gentle ironing, keeps the folds and the hem
    for _ in range(k):
        B_=A.copy();B_[:,1:-1]=A[:,1:-1]*.5+(A[:,:-2]+A[:,2:])*.25;C_=B_.copy();C_[:,:,2:-1]=B_[:,:,2:-1]*.5+(B_[:,:,1:-2]+B_[:,:,3:])*.25;A=C_
    return A
A=sm(A,3)
if clip=='walk':A=(np.roll(A,1,0)+np.roll(A,-1,0))*.12+A*.76
A=A.reshape(T,-1,3);pickle.dump(dict(A=A,F=F,NA=NA,NZ=NZ),open(f'cloak_{clip}.pkl','wb'));print('range',A.min((0,1)).round(2),A.max((0,1)).round(2),'step',round(float(np.abs(A[0]-A[-1]).max()),3),round(float(np.abs(A[5]-A[4]).max()),3))
