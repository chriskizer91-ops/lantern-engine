"""P2: the photographed wood from further back.   python3 ../../heavy.py 5 2 -- python3 keys.py W H PASSES SPP T1 T2 …
   opens the wood of still 03 (never saved back), plants the ground behind the old camera, and photographs it from way.at(T) → data/parts/P2/k_<T*10>/NNN.npz, the same layers as scenes/woods/shoot.py,
   so that mist.py's own steps can be used on them"""
import bpy,sys,os,math,time,numpy as np,mathutils
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path[:0]=[HERE,ROOT+'/scenes/woods']
import way,place as P0;from ground2 import ground as land,delta,stream,half,water,fbm;from place import normal
from grow import scatter,onto
D=ROOT+'/data/parts/P2/';DW=ROOT+'/data/woods/';T0=time.time();bpy.ops.wm.open_mainfile(filepath=DW+'woods_y.blend');S=bpy.context.scene;VL=bpy.context.view_layer;R=S.render;C=S.cycles;rng=np.random.default_rng;pi=math.pi
R.engine='CYCLES';R.threads_mode='FIXED';R.threads=int(os.environ.get('HEAVY_CORES',4))
C.use_denoising=False;C.use_adaptive_sampling=False;C.pixel_filter_type='BLACKMAN_HARRIS';C.filter_width=.01;R.use_persistent_data=True;C.max_bounces=3;C.diffuse_bounces=2;C.glossy_bounces=2;C.transmission_bounces=2;C.transparent_max_bounces=24;C.sample_clamp_indirect=2.5;C.sample_clamp_direct=0;C.caustics_reflective=False;C.caustics_refractive=False;C.use_light_tree=False
S.view_settings.view_transform='Standard';VL.use_pass_z=True;VL.use_pass_mist=True;VL.pass_alpha_threshold=.5;R.film_transparent=True
I_=R.image_settings;I_.media_type='MULTI_LAYER_IMAGE';I_.file_format='OPEN_EXR_MULTILAYER';I_.color_depth='32'
if S.world:m_=S.world.mist_settings;m_.start=0.;m_.depth=110.;m_.falloff='LINEAR'
# ---- the ground behind the old camera: ferns, herbs, leaves
for n_ in('land_near','land_far'):
    me=bpy.data.objects[n_].data;v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,2]-=delta(v[:,1]);me.vertices.foreach_set('co',v.ravel());me.update()
W_=bpy.data.collections['woods'];LIB={c.name[2:]:c for c in bpy.data.collections if c.name.startswith('P_')};ground=lambda x,y:np.stack([x,y,land(x,y)],-1)
def put(name,part,p,rot,s,i):scatter(name,LIB[part],p,rot,s,i,W_)
spin=lambda n,k,t:(lambda r:np.stack([r.normal(0,1,n)*t,r.normal(0,1,n)*t,r.uniform(0,2*pi,n)],1))(rng(k))
def spots(n,k,y0,y1,wide,cut,sc):
    r=rng(k);y=r.uniform(y0,y1,n);x=r.uniform(-1,1,n)*wide(y);q=(np.abs(x-stream(y))>half(y)*1.15)&(fbm(x*sc,y*sc,k,3)>cut);e=np.array([way.towood(way.at(t)['eye']) for t in np.arange(27.6,37,.5)]);h=e[:,2]-land(e[:,0],e[:,1]);d=np.min(np.hypot(x[:,None]-e[:,0],y[:,None]-e[:,1])/np.clip(h/1.2,.6,9)[None]*0+np.hypot(x[:,None]-e[:,0],y[:,None]-e[:,1])+3*np.clip(h-1.6,0,9)[None],1);q&=d>1.3;return x[q],y[q]
w=lambda y:7+.35*np.abs(y+6)
x,y=spots(900,501,-28.,-2.5,w,.0,.5);n=len(x);put('p2_ferns','fern',ground(x,y)-[0,0,.02],spin(n,1,.12),rng(2).uniform(.6,1.3,n),rng(3).integers(0,4,n))
x,y=spots(2600,502,-28.,-3.,w,.0,.8);n=len(x);put('p2_herbs','herb',ground(x,y)-[0,0,.01],spin(n,4,.15),rng(5).uniform(.6,1.4,n),rng(6).integers(0,len(LIB['herb'].objects),n))
r=rng(7);n=26000;y=r.uniform(-24,-4.5,n);x=r.uniform(-1,1,n)*w(y);k=np.abs(x-stream(y))>half(y);x,y=x[k],y[k];n=len(x);p=ground(x,y);p[:,2]+=r.uniform(.004,.03,n);put('p2_litter','litter',p,onto(normal(x,y)+r.normal(0,.22,(n,3)),r.uniform(0,6.28,n)),r.uniform(.7,1.3,n),r.integers(0,len(LIB['litter'].objects),n))
print('planted',f'{time.time()-T0:.0f}s',flush=True)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam;cam.data.sensor_width=36.;cam.data.sensor_fit='HORIZONTAL';cam.data.clip_start=.05;cam.data.clip_end=500
def channels(p):
    import OpenEXR;f=OpenEXR.File(p,separate_channels=True);return {k:v.pixels for q in f.parts for k,v in q.channels.items()}
def rgb(c,k):return np.stack([next(v for n,v in c.items() if n.endswith(k+'.'+q)) for q in('XYZ' if k.endswith('Normal') else 'RGB')],-1).astype(np.float32)
def halton(i,b):
    f=1.;r=0.
    while i>0:f/=b;r+=f*(i%b);i//=b
    return r
from statistics import NormalDist
w,h,n,spp=map(int,sys.argv[1:5]);VL.cycles.denoising_store_passes=True;R.resolution_x=w;R.resolution_y=h;C.samples=spp
for T in map(float,sys.argv[5:]):
    K=way.at(T);e0=way.towood(K['eye']);ro=K['R']@way.M.T;fp=K['f']*w;cam.data.lens=K['f']*36;AP=.044/2./2;foc=K['L'];F=D+f'k_{round(T*10)}/';os.makedirs(F,exist_ok=True)
    for k in range(n):
        f=F+f'{k:03d}.npz'
        if os.path.exists(f):continue
        i=k+1;a=math.sqrt(halton(i,2))*AP;q=2*pi*halton(i,3);lx,ly=a*math.cos(q),a*math.sin(q);nd=NormalDist(0,.42);jx,jy=nd.inv_cdf(min(max(halton(i,5),.004),.996)),nd.inv_cdf(min(max(halton(i,7),.004),.996))
        e=e0+ro[0]*lx+ro[1]*ly;M=np.stack([ro[0],ro[1],-ro[2]],1);cam.matrix_world=mathutils.Matrix(np.vstack([np.c_[M,e],[0,0,0,1]]).tolist());cam.data.shift_x=(jx-lx*fp/foc)/w;cam.data.shift_y=(jy-ly*fp/foc)/w;C.seed=k*7+1+int(T*10);p=D+f'tmp_{os.getpid()}';R.filepath=p;bpy.ops.render.render(write_still=True);c=channels(p+'.exr')
        z=next(v for kk,v in c.items() if kk.endswith(('ViewLayer.Depth.Z','ViewLayer.Depth.V')) or kk=='Z').astype(np.float32);sun=rgb(c,'Combined_sun');sky=rgb(c,'Combined_sky');allv=rgb(c,'Combined');fi=rgb(c,'Combined_fill');ri=rgb(c,'Combined_rim');mi=next(v for kk,v in c.items() if 'Mist' in kk).astype(np.float32);xx,yy=np.meshgrid((np.arange(w)+.5-w/2)/fp,(np.arange(h)+.5-h/2)/fp);cs=1/np.sqrt(1+xx*xx+yy*yy)
        np.savez(f,fill=fi.astype(np.float16),rim=ri.astype(np.float16),m=(mi*110*cs).astype(np.float16),sun=sun.astype(np.float16),sky=sky.astype(np.float16),air=np.maximum(allv-sun-sky-fi-ri,0).astype(np.float16),z=np.minimum(z,6e4).astype(np.float16),alb=(rgb(c,'Denoising Albedo')*255).clip(0,255).astype(np.uint8),nor=(rgb(c,'Denoising Normal')*127).clip(-127,127).astype(np.int8));print('key',T,k,f'{time.time()-T0:.0f}s',flush=True);os.remove(p+'.exr')
